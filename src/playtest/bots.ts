// Bot strategies that play full runs through the same action interface as the player.
import { dateOf, dayIndexOf, monthIndex, WAVE_DAY } from '../core/calendar';
import { content, enemyDef, facilityDef, itemDef, machineDef } from '../core/content';
import {
  contractPrice, dispatch, itemBuyPrice, itemSellPrice, machineUnlocked, newGame, orderETAs, orderPrice, ownedFacilities, score, shopPrice, type Game,
} from '../core/game';
import { candidateSpots } from '../core/placement';
import { makeRng, rand, type RngState } from '../core/rng';
import { itemMultiplier, machineStats } from '../core/stats';
import { eventDef } from '../core/content';
import type { FacilityState, ItemInstance, Machine, StatKey } from '../core/types';
import { enemyCost, waveBudget } from '../core/waves';

export interface BotConfig {
  name: string;
  expand: 'never' | 'early' | 'measured' | 'greedy';
  maxFacilities: number;
  sellItems: 'never' | 'weak' | 'most';
  buyItems: boolean;
  barricades: number; // share of spending on barricades
  randomness: number; // 0..1 chance of random choices
  shops: boolean;
  safety: number; // power/threat ratio wanted before expanding
}

export const BOTS: Record<string, BotConfig> = {
  balanced: { name: 'balanced', expand: 'measured', maxFacilities: 4, sellItems: 'weak', buyItems: true, barricades: 0.18, randomness: 0, shops: true, safety: 1.6 },
  expansion: { name: 'expansion', expand: 'greedy', maxFacilities: 10, sellItems: 'most', buyItems: false, barricades: 0.12, randomness: 0, shops: true, safety: 1.0 },
  turtle: { name: 'turtle', expand: 'never', maxFacilities: 1, sellItems: 'weak', buyItems: true, barricades: 0.25, randomness: 0, shops: true, safety: 99 },
  hoarder: { name: 'hoarder', expand: 'measured', maxFacilities: 3, sellItems: 'never', buyItems: false, barricades: 0.18, randomness: 0, shops: true, safety: 1.8 },
  random: { name: 'random', expand: 'measured', maxFacilities: 5, sellItems: 'weak', buyItems: true, barricades: 0.2, randomness: 0.6, shops: true, safety: 1.2 },
};

const STAT_W: Record<StatKey, number> = {
  damage: 1, fireRate: 1, range: 0.55, armorPiercing: 0.6, critChance: 0.6, splashRadius: 0.4, burnDamage: 0.45, chainTargets: 0.12,
  machineHp: 0.25, armor: 0.25, slow: 0.35, goldPerKill: 0.35, dropChance: 0.45, productionSpeed: 0.3,
};

/** How much an item is worth on a specific machine at a facility (bot heuristic). */
export function itemScore(g: Game, defId: string, m: Machine, facility: string): number {
  const it = itemDef(defId);
  const d = machineDef(m.defId);
  if (!d.slots.includes(it.slot)) return -1;
  const mult = itemMultiplier(it, facility, g.day);
  const isBar = d.behavior === 'barricade' || d.behavior === 'decoy';
  const dps = d.damage * d.fireRate;
  let s = 0;
  for (const [k, v] of Object.entries(it.stats) as [StatKey, number][]) {
    let w = STAT_W[k];
    if (isBar) w = k === 'machineHp' ? 1.2 : k === 'armor' ? 1 : 0.02;
    else {
      if ((k === 'damage' || k === 'fireRate' || k === 'critChance' || k === 'armorPiercing') && dps <= 0) w = 0.05;
      if (k === 'splashRadius' && d.splash) w = 0.9;
      if (k === 'slow' && d.family === 'frost') w = 1;
      if (k === 'critChance' && d.family === 'sniper') w = 1.1;
      if (k === 'chainTargets') w = d.family === 'arc' ? 0.25 : 0.15;
      if (k === 'fireRate' && (d.behavior === 'bell' || d.behavior === 'tar' || d.behavior === 'rot')) w = 0.7;
    }
    const val = k === 'chainTargets' ? v : v * mult;
    s += w * val * 100;
  }
  if (it.effect) s += 4 + (it.rarity === 'legendary' ? 8 : 3);
  // Value machines that matter: weight by their price.
  return s * (0.5 + d.cost / 120);
}

function currentItemScore(g: Game, m: Machine, slot: string, facility: string): number {
  const inst = m.items[slot as keyof Machine['items']];
  return inst ? itemScore(g, inst.defId, m, facility) : 0;
}

function bestHome(g: Game, inst: ItemInstance): { fac: string; m: Machine; gain: number } | null {
  let best: { fac: string; m: Machine; gain: number } | null = null;
  const slot = itemDef(inst.defId).slot;
  for (const fs of ownedFacilities(g)) {
    for (const m of fs.machines) {
      const sc = itemScore(g, inst.defId, m, fs.id);
      if (sc < 0) continue;
      const gain = sc - currentItemScore(g, m, slot, fs.id);
      if (!best || gain > best.gain) best = { fac: fs.id, m, gain };
    }
  }
  return best;
}

/** Rough defensive power of a facility: damage per second weighted by road coverage. */
export function facilityPower(g: Game, fs: FacilityState): number {
  let p = 0;
  for (const m of fs.machines) {
    if (!m.pos) continue;
    const d = machineDef(m.defId);
    const st = machineStats(m, fs.id, g.day);
    if (d.behavior === 'barricade' || d.behavior === 'decoy') p += m.hp * 0.04;
    else if (d.behavior === 'pulse') p += st.slow * 60 + st.damage * 3;
    else if (d.behavior === 'bell' || d.behavior === 'tar' || d.behavior === 'magnet') p += 18;
    else if (d.behavior === 'rot') p += 6;
    else p += st.damage * st.fireRate * (1 + st.crit * (st.critMult - 1)) * (1 + (st.splash > 0 ? 1.2 : 0) + st.chain * 0.4) * Math.min(1.6, st.range / 3.5);
  }
  return p;
}

export function facilityThreat(g: Game, fid: string): number {
  const plan = g.nextWaves[fid];
  if (!plan) return waveBudget(fid, monthIndex(dateOf(g.day)));
  let t = 0;
  for (const grp of plan.groups) t += enemyCost(enemyDef(grp.defId)) * grp.count * (enemyDef(grp.defId).boss ? 0.6 : 1);
  return t * plan.hpMult;
}

function needsAir(g: Game, fid: string): boolean {
  return !!g.nextWaves[fid]?.groups.some((x) => enemyDef(x.defId).flying);
}

function chooseMachine(g: Game, fid: string, cfg: BotConfig, rng: RngState, gold: number): string | null {
  const unlocked = content.machines.filter((m) => machineUnlocked(g, m.id) && orderPrice(g, m.id, fid) <= gold);
  if (!unlocked.length) return null;
  if (cfg.randomness > 0 && rand(rng) < cfg.randomness) return unlocked[Math.floor(rand(rng) * unlocked.length)].id;
  const fs = g.facilities[fid];
  const count = (pred: (id: string) => boolean) => fs.machines.filter((m) => pred(m.defId)).length;
  const fam = (id: string) => machineDef(id).family;
  const air = needsAir(g, fid);
  const airCount = count((id) => machineDef(id).targets !== 'ground' && machineDef(id).damage > 0 && machineDef(id).behavior !== 'pulse');
  const barCount = count((id) => machineDef(id).behavior === 'barricade');
  const total = fs.machines.length;
  const want: { id: string; w: number }[] = [];
  for (const m of unlocked) {
    let w = 1;
    const d = m;
    const dps = d.damage * d.fireRate;
    if (d.behavior === 'barricade') w = barCount < Math.max(1, total * cfg.barricades) ? 3 : 0.2;
    else if (d.behavior === 'decoy') w = 0.6;
    else if (d.targets === 'air') w = air ? (airCount < 2 + total / 6 ? 4 : 0.8) : 0.1;
    else if (d.behavior === 'pulse') w = count((id) => fam(id) === 'frost') < 1 + total / 8 ? 2.5 : 0.4;
    else if (d.behavior === 'bell') w = total > 6 && count((id) => fam(id) === 'bell') < 2 ? 1.6 : 0.2;
    else if (d.behavior === 'tar' || d.behavior === 'magnet') w = total > 5 && count((id) => fam(id) === d.family) < 2 ? 1.2 : 0.2;
    else if (d.behavior === 'rot') w = total > 8 && count((id) => fam(id) === 'catapult') < 1 ? 1 : 0.1;
    else if (d.behavior === 'mirror') w = total > 6 && count((id) => fam(id) === 'mirror') < 2 ? 1 : 0.2;
    else if (d.behavior === 'mines') w = count((id) => fam(id) === 'mines') < 2 ? 1.2 : 0.3;
    else w = 1.5 + (dps * (1 + (d.splash ?? 0) + (d.chain ?? 0) * 0.3)) / d.cost / 0.4;
    if (air && d.targets !== 'ground' && dps > 0) w *= 1.4;
    // Prefer newer, stronger variants a little.
    w *= 1 + d.unlockMonth * 0.02;
    want.push({ id: m.id, w });
  }
  want.sort((a, b) => b.w - a.w);
  // Weighted among the top few for variety
  const top = want.slice(0, 4);
  let tot = top.reduce((a, b) => a + b.w, 0);
  let x = rand(rng) * tot;
  for (const t of top) {
    x -= t.w;
    if (x <= 0) return t.id;
  }
  return top[0].id;
}

function waveDayIndex(g: Game): number {
  const d = dateOf(g.day);
  if (d.day <= WAVE_DAY) return dayIndexOf({ ...d, day: WAVE_DAY });
  const nm = d.month === 11 ? { year: d.year + 1, month: 0 } : { year: d.year, month: d.month + 1 };
  return dayIndexOf({ ...nm, day: WAVE_DAY });
}

function placeDepot(g: Game, rng: RngState, cfg: BotConfig): void {
  for (const fs of ownedFacilities(g)) {
    for (const m of fs.machines.filter((x) => !x.pos)) {
      const spots = candidateSpots(fs, m, g.day, 0.5);
      if (!spots.length) continue;
      const d = machineDef(m.defId);
      let pick = spots[0];
      if (d.placement === 'on') {
        // Barricades: spread along the road, preferring the last third, near existing gun coverage
        const sorted = spots.slice().sort((a, b) => scoreRoadSpot(g, fs, b) - scoreRoadSpot(g, fs, a));
        pick = sorted[Math.min(sorted.length - 1, Math.floor(rand(rng) * Math.min(3, sorted.length)))];
      } else {
        // Diversity: avoid stacking the exact best spot every time
        const top = spots.slice(0, Math.max(1, Math.min(spots.length, cfg.randomness > 0 ? 40 : 6)));
        pick = top[Math.floor(rand(rng) * top.length)];
      }
      dispatch(g, { type: 'place', facility: fs.id, machine: m.uid, x: pick.x, y: pick.y });
    }
  }
}

function scoreRoadSpot(g: Game, fs: FacilityState, spot: { x: number; y: number; pathS?: number; cover: number }): number {
  let guns = 0;
  for (const m of fs.machines) {
    if (!m.pos) continue;
    const d = machineDef(m.defId);
    if (d.placement === 'on') continue;
    const st = machineStats(m, fs.id, g.day);
    if (Math.hypot(m.pos.x - spot.x, m.pos.y - spot.y) <= st.range) guns += d.splash ? 2 : 1;
  }
  return guns + spot.cover * 2;
}

function manageItems(g: Game, cfg: BotConfig): void {
  for (const inst of g.inventory.slice()) {
    const home = bestHome(g, inst);
    const it = itemDef(inst.defId);
    const keepThreshold = cfg.sellItems === 'most' ? 25 : cfg.sellItems === 'weak' ? 4 : -1;
    if (home && home.gain > keepThreshold) {
      dispatch(g, { type: 'equip', facility: home.fac, machine: home.m.uid, item: inst.uid });
    } else if (cfg.sellItems !== 'never') {
      dispatch(g, { type: 'sellItem', item: inst.uid });
    }
    void it;
  }
  if (cfg.sellItems !== 'never') {
    // Sell displaced leftovers
    for (const inst of g.inventory.slice()) {
      const home = bestHome(g, inst);
      if (!home || home.gain <= 0) dispatch(g, { type: 'sellItem', item: inst.uid });
    }
  }
}

function buyFromItemShop(g: Game, cfg: BotConfig, reserve: number): void {
  if (!cfg.buyItems) return;
  g.itemShop.offer.forEach((id, idx) => {
    if (!id) return;
    const price = itemBuyPrice(g, id);
    if (g.gold - price < reserve) return;
    const home = bestHome(g, { uid: -1, defId: id });
    if (home && home.gain / price > 0.35) dispatch(g, { type: 'buyItem', index: idx });
  });
}

function spendOnMachines(g: Game, rng: RngState, cfg: BotConfig, reserve: number): void {
  const wave = waveDayIndex(g);
  let guard = 0;
  while (guard++ < 40) {
    // Weakest facility first
    const facs = ownedFacilities(g).map((fs) => ({ fs, ratio: facilityPower(g, fs) / Math.max(1, facilityThreat(g, fs.id)) })).sort((a, b) => a.ratio - b.ratio);
    if (!facs.length) return;
    const target = facs[0].fs;
    // Pick the shop that will finish soonest
    let bestShop = 0;
    let bestEta = Infinity;
    g.shops.forEach((s, i) => {
      const etas = orderETAs(g, i);
      const end = etas.length ? etas[etas.length - 1].day : g.day;
      if (end < bestEta) { bestEta = end; bestShop = i; }
    });
    const spare = g.gold - reserve;
    if (spare <= 0) return;
    const id = chooseMachine(g, target.id, cfg, rng, spare);
    if (!id) return;
    const d = machineDef(id);
    // Only order if it lands before the wave (or the wave is near anyway and nothing better to do)
    if (bestEta + Math.ceil(d.buildDays) > wave && dateOf(g.day).day < WAVE_DAY) {
      // Try cheaper/faster machine
      const fast = content.machines.filter((m) => machineUnlocked(g, m.id) && m.buildDays <= Math.max(0, wave - bestEta) && orderPrice(g, m.id, target.id) <= spare);
      if (!fast.length) return;
      fast.sort((a, b) => b.damage * b.fireRate + (b.behavior === 'barricade' ? 20 : 0) - (a.damage * a.fireRate + (a.behavior === 'barricade' ? 20 : 0)));
      const r = dispatch(g, { type: 'order', shop: bestShop, machine: fast[0].id, facility: target.id });
      if (!r.ok) return;
      continue;
    }
    const r = dispatch(g, { type: 'order', shop: bestShop, machine: id, facility: target.id });
    if (!r.ok) return;
  }
}

function considerExpansion(g: Game, cfg: BotConfig): void {
  if (cfg.expand === 'never') return;
  const owned = Object.values(g.facilities).filter((f) => f.owned).length;
  const alive = ownedFacilities(g);
  if (alive.length >= cfg.maxFacilities) return;
  const day = dateOf(g.day).day;
  if (day > 6) return; // only expand early in the month so the new site can be built up
  const ratios = alive.map((fs) => facilityPower(g, fs) / Math.max(1, facilityThreat(g, fs.id)));
  const minRatio = Math.min(...ratios);
  const candidates = content.facilities.filter((f) => !g.facilities[f.id].owned).sort((a, b) => contractPrice(g, a.id) - contractPrice(g, b.id));
  if (!candidates.length) return;
  const c = candidates[0];
  const price = contractPrice(g, c.id);
  const mult = cfg.expand === 'greedy' ? 1.1 : cfg.expand === 'early' ? 1.4 : 2.2;
  if (g.gold >= price * mult && minRatio >= cfg.safety && monthIndex(dateOf(g.day)) >= (cfg.expand === 'greedy' ? 1 : 3)) {
    dispatch(g, { type: 'buyContract', facility: c.id });
  }
  void owned;
}

function considerShop(g: Game, cfg: BotConfig): void {
  if (!cfg.shops) return;
  const p = shopPrice(g);
  if (p === null) return;
  const busy = g.shops.every((s, i) => {
    const e = orderETAs(g, i);
    return e.length > 0 && e[e.length - 1].day >= waveDayIndex(g) - 1;
  });
  const facs = ownedFacilities(g).length;
  if (g.gold >= p * 1.6 && (busy || g.shops.length < Math.ceil(facs / 2))) dispatch(g, { type: 'buyShop' });
}

function answerEvent(g: Game, rng: RngState, cfg: BotConfig): void {
  const pe = g.pendingEvent!;
  const e = eventDef(pe.defId);
  const affordable = e.options.map((o, i) => ({ o, i })).filter(({ o }) => !o.requiresGold || g.gold >= o.requiresGold);
  let choice = affordable[0]?.i ?? 0;
  if (cfg.randomness > 0 || rand(rng) < 0.5) choice = affordable[Math.floor(rand(rng) * affordable.length)]?.i ?? 0;
  const r = dispatch(g, { type: 'chooseEvent', option: choice });
  if (!r.ok) dispatch(g, { type: 'chooseEvent', option: e.options.length - 1 });
}

export interface RunResult {
  seed: number;
  bot: string;
  start: string;
  months: number;
  waves: number;
  facilitiesMax: number;
  goldTimeline: number[];
  stats: Game['stats'];
  placed: number;
  endGold: number;
  machinesAtEnd: number;
  shops: number;
  lostOrder: string[];
}

export function playRun(seed: number, start: string, cfgName: string, maxMonths = 48): RunResult {
  const cfg = BOTS[cfgName];
  const rng = makeRng(seed ^ 0x5bd1e995);
  const g = newGame(seed, start);
  let facMax = 1;
  const lostOrder: string[] = [];
  let guard = 0;
  while (g.phase !== 'gameover' && monthIndex(dateOf(g.day)) < maxMonths && guard++ < 20000) {
    if (g.pendingEvent) { answerEvent(g, rng, cfg); continue; }
    if (g.phase === 'battle') {
      const before = ownedFacilities(g).map((f) => f.id);
      dispatch(g, { type: 'finishBattle' });
      for (const id of before) if (!g.facilities[id].alive) lostOrder.push(id);
      continue;
    }
    manageItems(g, cfg);
    considerExpansion(g, cfg);
    considerShop(g, cfg);
    const reserve = 0;
    spendOnMachines(g, rng, cfg, reserve);
    buyFromItemShop(g, cfg, 60);
    placeDepot(g, rng, cfg);
    facMax = Math.max(facMax, ownedFacilities(g).length);
    const anyOrders = g.shops.some((s) => s.queue.length);
    const r = anyOrders ? dispatch(g, { type: 'advanceToDelivery' }) : dispatch(g, { type: 'advanceToWave' });
    if (!r.ok) dispatch(g, { type: 'advance' });
  }
  const sc = score(g);
  return {
    seed, bot: cfgName, start, months: g.phase === 'gameover' ? sc.months : maxMonths + 1, waves: sc.waves, facilitiesMax: facMax,
    goldTimeline: g.stats.goldTimeline, stats: g.stats, placed: g.stats.machinesPlaced, endGold: g.gold,
    machinesAtEnd: ownedFacilities(g).reduce((a, f) => a + f.machines.length, 0), shops: g.shops.length, lostOrder,
  };
}

export { facilityDef, itemSellPrice };

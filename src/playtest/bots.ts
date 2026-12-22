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
import { enemyCost, townWave, waveBudget } from '../core/waves';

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
  comfort: number; // stop buying machines once every facility is this safe
}

export const BOTS: Record<string, BotConfig> = {
  balanced: { name: 'balanced', expand: 'measured', maxFacilities: 4, sellItems: 'weak', buyItems: true, barricades: 0.18, randomness: 0, shops: true, comfort: 2.2, safety: 1.25 },
  expansion: { name: 'expansion', expand: 'greedy', maxFacilities: 10, sellItems: 'most', buyItems: false, barricades: 0.12, randomness: 0, shops: true, comfort: 1.5, safety: 0.95 },
  turtle: { name: 'turtle', expand: 'never', maxFacilities: 1, sellItems: 'weak', buyItems: true, barricades: 0.25, randomness: 0, shops: true, comfort: 99, safety: 99 },
  hoarder: { name: 'hoarder', expand: 'measured', maxFacilities: 3, sellItems: 'never', buyItems: false, barricades: 0.18, randomness: 0, shops: true, comfort: 2.4, safety: 1.35 },
  random: { name: 'random', expand: 'measured', maxFacilities: 5, sellItems: 'weak', buyItems: true, barricades: 0.2, randomness: 0.6, shops: true, comfort: 3, safety: 1.1 },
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
  if (!plan) return waveBudget(fid, townWave(g.day, g.facilities[fid].contractDay));
  let t = 0;
  for (const grp of plan.groups) {
    const d = enemyDef(grp.defId);
    t += enemyCost(d) * grp.count * (d.boss ? 0.8 * (plan.bossHp ?? d.hp) / d.hp : 1);
  }
  return t * plan.hpMult;
}


/** Expected effectiveness of a machine type against the scouted wave, per gold. */
export function machineValue(g: Game, fid: string, id: string): number {
  const d = machineDef(id);
  const plan = g.nextWaves[fid];
  if (!plan || d.damage <= 0) return 0;
  let tot = 0;
  let w = 0;
  for (const grp of plan.groups) {
    const e = enemyDef(grp.defId);
    const weight = grp.count * e.hp * (e.boss ? 0.7 : 1);
    w += weight;
    const canHit = d.targets === 'both' || (d.targets === 'air') === !!e.flying;
    if (!canHit) continue;
    const typeArmor = d.damageType === 'fire' || d.damageType === 'frost' ? 0.5 : d.damageType === 'electric' ? 0.75 : 1;
    const perHit = d.damage * (1 - (e.armor + plan.armorAdd) * typeArmor) + (d.burn ?? 0) * 3;
    let mult = 1 + (d.crit ?? 0) * ((d.critMult ?? 2) - 1);
    const pack = Math.min(e.group, 8);
    if (d.splash && pack >= 3) mult *= 1 + Math.min(pack - 1, d.splash * 3) * 0.45;
    if (d.chain && pack >= 2) mult *= 1 + Math.min(pack - 1, d.chain) * 0.55;
    if (d.params?.pierce) mult *= 1.6;
    tot += weight * Math.max(0, perHit) * d.fireRate * mult;
  }
  if (w <= 0) return 0;
  const range = Math.sqrt(d.range / 3.5);
  return (tot / w) * range / d.cost;
}

function chooseMachine(g: Game, fid: string, cfg: BotConfig, rng: RngState, gold: number): string | null {
  const unlocked = content.machines.filter((m) => machineUnlocked(g, m.id) && orderPrice(g, m.id, fid) <= gold);
  if (!unlocked.length) return null;
  if (cfg.randomness > 0 && rand(rng) < cfg.randomness) return unlocked[Math.floor(rand(rng) * unlocked.length)].id;
  const fs = g.facilities[fid];
  const fam = (id: string) => machineDef(id).family;
  const owned = [...fs.machines.map((m) => m.defId), ...g.shops.flatMap((sh) => sh.queue.filter((o) => o.facilityId === fid).map((o) => o.defId))];
  const count = (pred: (id: string) => boolean) => owned.filter((id) => pred(id)).length;
  const total = owned.length;
  const attackers = count((id) => machineDef(id).damage > 0 && machineDef(id).behavior !== 'barricade');
  // Support quotas
  const quota: [string, (id: string) => boolean, number][] = [
    ['barricade', (id) => machineDef(id).behavior === 'barricade', Math.max(1, Math.round(total * cfg.barricades))],
    ['frost', (id) => fam(id) === 'frost', Math.floor(attackers / 6)],
    ['bell', (id) => fam(id) === 'bell', Math.floor(attackers / 10)],
    ['tar', (id) => fam(id) === 'tar', Math.floor(attackers / 12)],
    ['magnet', (id) => fam(id) === 'magnet', Math.floor(attackers / 14)],
    ['catapult', (id) => fam(id) === 'catapult', Math.floor(attackers / 16)],
  ];
  for (const [, pred, n] of quota) {
    const have = count(pred);
    if (have < n) {
      const opts = unlocked.filter((m) => pred(m.id));
      if (opts.length) return opts.sort((a, b) => b.unlockMonth - a.unlockMonth)[Math.floor(rand(rng) * Math.min(2, opts.length))].id;
    }
  }
  // Mixed damage types beat reflectors and armour; a sensible player spreads out.
  const typeShare = (t: string) => (attackers ? count((id) => machineDef(id).damage > 0 && machineDef(id).behavior !== 'barricade' && machineDef(id).damageType === t) / attackers : 0);
  const famShare = (f: string) => (attackers ? count((id) => fam(id) === f) / attackers : 0);
  const scored = unlocked
    .filter((m) => m.damage > 0 && m.behavior !== 'barricade')
    .map((m) => ({ id: m.id, v: machineValue(g, fid, m.id) * (1.2 - 0.5 * typeShare(m.damageType)) * (1.1 - 0.4 * famShare(m.family)) * (0.85 + rand(rng) * 0.3) }));
  scored.sort((a, b) => b.v - a.v);
  return scored[0]?.id ?? unlocked[0].id;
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
        const guns = gunCover(g, fs);
        const sorted = spots.map((sp) => ({ sp, v: scoreRoadSpot(guns, sp) })).sort((a, b) => b.v - a.v).map((x) => x.sp);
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

/** Where the facility's guns reach, worked out once per placement instead of once per comparison. */
function gunCover(g: Game, fs: FacilityState): { x: number; y: number; r: number; w: number }[] {
  const out: { x: number; y: number; r: number; w: number }[] = [];
  for (const m of fs.machines) {
    if (!m.pos) continue;
    const d = machineDef(m.defId);
    if (d.placement === 'on') continue;
    out.push({ x: m.pos.x, y: m.pos.y, r: machineStats(m, fs.id, g.day).range, w: d.splash ? 2 : 1 });
  }
  return out;
}

function scoreRoadSpot(guns: { x: number; y: number; r: number; w: number }[], spot: { x: number; y: number; cover: number }): number {
  let v = 0;
  for (const gn of guns) if (Math.hypot(gn.x - spot.x, gn.y - spot.y) <= gn.r) v += gn.w;
  return v + spot.cover * 2;
}

function manageItems(g: Game, cfg: BotConfig): void {
  for (const inst of g.inventory.slice()) {
    const home = bestHome(g, inst);
    const keepThreshold = cfg.sellItems === 'most' ? 25 : cfg.sellItems === 'weak' ? 4 : -1;
    if (home && home.gain > keepThreshold) {
      dispatch(g, { type: 'equip', facility: home.fac, machine: home.m.uid, item: inst.uid });
    } else if (cfg.sellItems !== 'never') {
      dispatch(g, { type: 'sellItem', item: inst.uid });
    }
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
    if (facs[0].ratio >= cfg.comfort) return;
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

/** Weakest power-to-threat ratio across the sites the bot still holds. */
export function weakestRatio(g: Game): number {
  return Math.min(...ownedFacilities(g).map((fs) => facilityPower(g, fs) / Math.max(1, facilityThreat(g, fs.id))));
}

function cheapestOpenContract(g: Game): { id: string; price: number } | null {
  const open = content.facilities.filter((f) => !g.facilities[f.id].owned).map((f) => ({ id: f.id, price: contractPrice(g, f.id) }));
  open.sort((a, b) => a.price - b.price);
  return open[0] ?? null;
}

/** True when the bot's strategy allows another contract right now (ignoring gold). */
function wantsExpansion(g: Game, cfg: BotConfig): boolean {
  if (cfg.expand === 'never') return false;
  if (ownedFacilities(g).length >= cfg.maxFacilities) return false;
  if (monthIndex(dateOf(g.day)) < (cfg.expand === 'greedy' ? 1 : 3)) return false;
  return weakestRatio(g) >= cfg.safety;
}

function considerExpansion(g: Game, cfg: BotConfig): void {
  // Only expand early in the month so the new site can be built up before its first wave.
  if (dateOf(g.day).day > 6 || !wantsExpansion(g, cfg)) return;
  const c = cheapestOpenContract(g);
  if (c && g.gold >= c.price) dispatch(g, { type: 'buyContract', facility: c.id });
}

/** Gold to hold back for the next contract once every site is safe enough. */
function expansionReserve(g: Game, cfg: BotConfig): number {
  if (!wantsExpansion(g, cfg)) return 0;
  const c = cheapestOpenContract(g);
  // Only start saving once the contract is within reach, so savings are not dead gold for months.
  // A greedy expander saves from the start; the others wait until it is within reach.
  return c && (cfg.expand === 'greedy' || g.gold >= c.price * 0.5) ? c.price : 0;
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

export function playRun(seed: number, start: string, cfgName: string, maxMonths = 48, hooks: { beforeWave?: (g: Game) => void; afterWave?: (g: Game) => void } = {}): RunResult {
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
      hooks.beforeWave?.(g);
      dispatch(g, { type: 'finishBattle' });
      hooks.afterWave?.(g);
      for (const id of before) if (!g.facilities[id].alive) lostOrder.push(id);
      continue;
    }
    manageItems(g, cfg);
    considerExpansion(g, cfg);
    considerShop(g, cfg);
    const reserve = expansionReserve(g, cfg);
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

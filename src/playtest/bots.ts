// Bot strategies that play full runs through the same action interface as the player.
import { dateOf, dayIndexOf, monthIndex, WAVE_DAY } from '../core/calendar';
import { content, enemyDef, facilityDef, itemDef, machineDef } from '../core/content';
import {
  contractPrice, dispatch, itemBuyPrice, itemSellPrice, machineUnlocked, newGame, orderETAs, orderPrice, ownedFacilities, score, shopPrice, type Game,
} from '../core/game';
import { candidateSpots } from '../core/placement';
import { makeRng, rand, type RngState } from '../core/rng';
import { itemScore as scoreItem } from '../core/itemscore';
import { machineStats } from '../core/stats';
import { eventDef } from '../core/content';
import type { FacilityState, ItemInstance, Machine, MachineDef, TownBonus } from '../core/types';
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

/** How much an item is worth on a specific machine at a facility. */
export const itemScore = (g: Game, defId: string, m: Machine, facility: string): number => scoreItem(defId, m, g.facilities[facility], g.day);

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

/** What the buildings that need plans add besides damage, on the scale of facilityPower. */
const HELP: Record<string, number> = { gust: 16, fear: 18, mender: 10, toll: 0, execute: 14, swarm: 4 };

/** Damage per second of a building from plans against a crowd: most of them hit more than one enemy at a time. */
function crowdDps(d: MachineDef, damage: number, rate: number): number {
  const p = d.params ?? {};
  const dps = damage * rate;
  switch (d.behavior) {
    case 'flame': return (dps + (d.burn ?? 0) * 0.8) * (p.arc > 5 ? 3.2 : p.arc < 0.5 ? 1.8 : 2.3);
    case 'beam': return dps * (1 + p.rampMax * 0.5);
    case 'gust': return dps * 2.2;
    case 'roller': return dps * (p.burst ? 2.8 : 3.5);
    case 'saw': return dps * 2.2;
    case 'execute': return dps * 1.5;
    case 'cloud': return dps * p.gasTime * 1.9;
    case 'salvo': return dps * p.salvo * 1.3;
    case 'swarm': return dps * (p.sting ? p.sting * 0.8 : p.bomb ? 1.8 : 1);
    default: return dps;
  }
}

/** Rough defensive power of a facility: damage per second weighted by road coverage. */
export function facilityPower(g: Game, fs: FacilityState): number {
  let p = 0;
  for (const m of fs.machines) {
    if (!m.pos) continue;
    const d = machineDef(m.defId);
    const st = machineStats(m, fs, g.day);
    if (d.behavior === 'barricade' || d.behavior === 'decoy') p += m.hp * 0.04;
    else if (d.behavior === 'pulse') p += st.slow * 60 + st.damage * 3;
    else if (d.behavior === 'bell' || d.behavior === 'tar' || d.behavior === 'magnet') p += 18;
    else if (d.behavior === 'rot') p += 6;
    else if (d.plan) p += crowdDps(d, st.damage, st.fireRate) * (1 + st.crit * (st.critMult - 1)) * Math.min(1.6, st.range / 3.5) + (HELP[d.behavior] ?? 0);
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
    if (d.plan) {
      const armor = d.params?.pierceArmor ? 0 : (e.armor + plan.armorAdd) * typeArmor;
      tot += weight * (crowdDps(d, d.damage, d.fireRate) * (1 - armor) + (HELP[d.behavior] ?? 0)) * (e.group < 3 && !['beam', 'salvo', 'execute'].includes(d.behavior) ? 0.6 : 1);
      continue;
    }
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
    ['fear', (id) => machineDef(id).behavior === 'fear', Math.floor(attackers / 9)],
    ['mender', (id) => machineDef(id).behavior === 'mender', Math.floor(attackers / 12)],
    ['toll', (id) => machineDef(id).behavior === 'toll', Math.floor(attackers / 9)],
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
    out.push({ x: m.pos.x, y: m.pos.y, r: machineStats(m, fs, g.day).range, w: d.splash ? 2 : 1 });
  }
  return out;
}

function scoreRoadSpot(guns: { x: number; y: number; r: number; w: number }[], spot: { x: number; y: number; cover: number }): number {
  let v = 0;
  for (const gn of guns) if (Math.hypot(gn.x - spot.x, gn.y - spot.y) <= gn.r) v += gn.w;
  return v + spot.cover * 2;
}

/** What a relic is worth to a settlement: how much stronger it makes the machines there, plus what it pays. */
export function relicScore(g: Game, defId: string, fs: FacilityState): number {
  const it = itemDef(defId);
  const power = facilityPower(g, fs);
  let v = 0;
  for (const [k, x] of Object.entries(it.stats)) v += (RELIC_STAT[k] ?? 0.2) * x * power;
  for (const [k, x] of Object.entries(it.town ?? {}) as [keyof TownBonus, number][]) v += (RELIC_FLAT[k] ?? 0) + (RELIC_SHARE[k] ?? 0) * x * power;
  return v + (it.rarity === 'legendary' ? 6 : 3);
}
const RELIC_STAT: Record<string, number> = { damage: 1, fireRate: 1, range: 0.7, critChance: 0.8, armorPiercing: 0.3, splashRadius: 0.3, burnDamage: 0.1, machineHp: 0.15, armor: 0.2, slow: 0.4, dropChance: 0.4, goldPerKill: 0.4 };
/** Bonuses that scale with what already stands there, and those that are worth much the same everywhere. */
const RELIC_SHARE: Partial<Record<keyof TownBonus, number>> = { opening: 0.4, physical: 0.35, explosive: 0.25, electric: 0.2, fire: 0.15, frost: 0.1, air: 0.2, boss: 0.3, enemySlow: 0.9, armorStrip: 0.6, veteran: 5, blockerHp: 0.15, bounty: 0.5, highGround: 0.2 };
const RELIC_FLAT: Partial<Record<keyof TownBonus, number>> = { income: 10, interest: 10, incomePerWave: 12, discount: 14, repair: 6, regen: 6, plans: 12, tierUp: 12, secondChance: 25, revive: 12, storm: 20, stomp: 15, blockerRevive: 10, noSeason: 10, noBlind: 6, reveal: 8, affinity: 10, toll: 8 };

/** Set up the best relics in the settlements where they do most, strongest settlements first. */
function manageRelics(g: Game): void {
  for (const inst of g.inventory.filter((i) => itemDef(i.defId).slot === 'town')) {
    let best: { fac: string; place: number; gain: number } | null = null;
    for (const fs of ownedFacilities(g)) {
      if (fs.relics.some((r) => r?.defId === inst.defId)) continue;
      const v = relicScore(g, inst.defId, fs);
      fs.relics.forEach((r, place) => {
        const gain = v - (r ? relicScore(g, r.defId, fs) : 0);
        if (gain > 0 && (!best || gain > best.gain)) best = { fac: fs.id, place, gain };
      });
    }
    const b = best as { fac: string; place: number; gain: number } | null;
    if (b) dispatch(g, { type: 'setRelic', facility: b.fac, place: b.place, item: inst.uid });
  }
}

function manageItems(g: Game, cfg: BotConfig): void {
  manageRelics(g);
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
  /** The months in which building plans were found. */
  planMonths: number[];
}

export function playRun(seed: number, start: string, cfgName: string, maxMonths = 48, hooks: { beforeWave?: (g: Game) => void; afterWave?: (g: Game) => void } = {}): RunResult {
  const cfg = BOTS[cfgName];
  const rng = makeRng(seed ^ 0x5bd1e995);
  const g = newGame(seed, start);
  let facMax = 1;
  const lostOrder: string[] = [];
  const planMonths: number[] = [];
  let guard = 0;
  while (g.phase !== 'gameover' && monthIndex(dateOf(g.day)) < maxMonths && guard++ < 20000) {
    while (planMonths.length < g.stats.plansFound.length) planMonths.push(monthIndex(dateOf(g.day)) + 1);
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
    machinesAtEnd: ownedFacilities(g).reduce((a, f) => a + f.machines.length, 0), shops: g.shops.length, lostOrder, planMonths,
  };
}

export { facilityDef, itemSellPrice };

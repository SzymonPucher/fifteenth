// Bot strategies that play full runs through the same action interface as the player.
import { dateOf, dayIndexOf, monthIndex, WAVE_DAY } from '../core/calendar';
import { balance, content, enemyDef, facilityDef, itemDef, machineDef } from '../core/content';
import {
  contractPrice, dispatch, itemBuyPrice, itemSellPrice, machineUnlocked, newGame, orderETAs, orderPrice, ownedFacilities, score, shopPrice, transferCost, transferDays, type Game,
} from '../core/game';
import { createBattle, stepBattle } from '../core/battle';
import { candidateSpots } from '../core/placement';
import { makeRng, rand, type RngState } from '../core/rng';
import { itemScore as scoreItem } from '../core/itemscore';
import { machineStats } from '../core/stats';
import { eventDef } from '../core/content';
import { optionBlocked, optionOffered } from '../core/events';
import type { EnemyDef, FacilityState, ItemInstance, Machine, TownBonus } from '../core/types';
import { enemyCost, townWave, waveBudget } from '../core/waves';
import worth from './worth.json';

export interface BotConfig {
  name: string;
  /** 'flee' holds one town at a time and signs the next contract only when that one is lost. */
  expand: 'never' | 'flee' | 'measured' | 'greedy';
  maxFacilities: number;
  sellItems: 'never' | 'weak' | 'most';
  buyItems: boolean;
  barricades: number; // share of spending on barricades
  randomness: number; // 0..1 chance of random choices
  shops: boolean;
  safety: number; // it signs another contract once every town could hold a wave this many times tougher
  margin: number; // it saves up for a dearer machine while it could hold a wave this many times tougher
  settled?: boolean; // machines stay in the town they were bought for
  ceiling?: number; // never buys a machine dearer than this
}

export const BOTS: Record<string, BotConfig> = {
  balanced: { name: 'balanced', expand: 'measured', maxFacilities: 4, sellItems: 'weak', buyItems: true, barricades: 0.18, randomness: 0, shops: true, safety: 1.05, margin: 1.3 },
  expansion: { name: 'expansion', expand: 'greedy', maxFacilities: 10, sellItems: 'most', buyItems: false, barricades: 0.12, randomness: 0, shops: true, safety: 1, margin: 1.2 },
  turtle: { name: 'turtle', expand: 'never', maxFacilities: 1, sellItems: 'weak', buyItems: true, barricades: 0.25, randomness: 0, shops: true, safety: 99, margin: 1.15 },
  hoarder: { name: 'hoarder', expand: 'measured', maxFacilities: 3, sellItems: 'never', buyItems: false, barricades: 0.18, randomness: 0, shops: true, safety: 1.3, margin: 1.4 },
  random: { name: 'random', expand: 'measured', maxFacilities: 5, sellItems: 'weak', buyItems: true, barricades: 0.2, randomness: 0.6, shops: true, safety: 1.15, margin: 1.5 },
  // Balanced, but it never moves a machine, only sells it: what moving them is measured against.
  settler: { name: 'settler', expand: 'measured', maxFacilities: 4, sellItems: 'weak', buyItems: true, barricades: 0.18, randomness: 0, shops: true, safety: 1.05, margin: 1.3, settled: true },
  // One town at a time: when it is lost, everything worth moving goes to the next one.
  mover: { name: 'mover', expand: 'flee', maxFacilities: 1, sellItems: 'weak', buyItems: true, barricades: 0.18, randomness: 0, shops: true, safety: 1.05, margin: 1.3 },
  // Balanced, but it never upgrades: what saving up is measured against.
  thrifty: { name: 'thrifty', expand: 'measured', maxFacilities: 4, sellItems: 'weak', buyItems: true, barricades: 0.18, randomness: 0, shops: true, safety: 1.05, margin: 99, ceiling: 100 },
};

/** How much an item is worth on a specific machine at a facility. */
export const itemScore = (g: Game, defId: string, m: Machine, facility: string): number => scoreItem(defId, m, g.facilities[facility], g.day);

function currentItemScore(g: Game, m: Machine, slot: string, facility: string): number {
  const inst = m.items[slot as keyof Machine['items']];
  return inst ? itemScore(g, inst.defId, m, facility) : 0;
}

/** Towns the bot has given up on: whatever was worth moving is gone, and it spends nothing more there. */
const abandoned = new WeakMap<Game, Set<string>>();
const givenUp = (g: Game): Set<string> => {
  if (!abandoned.has(g)) abandoned.set(g, new Set());
  return abandoned.get(g)!;
};
/** The towns it still defends. */
const heldTowns = (g: Game): FacilityState[] => ownedFacilities(g).filter((fs) => !givenUp(g).has(fs.id));

function bestHome(g: Game, inst: ItemInstance): { fac: string; m: Machine; gain: number } | null {
  let best: { fac: string; m: Machine; gain: number } | null = null;
  const slot = itemDef(inst.defId).slot;
  for (const fs of heldTowns(g)) {
    for (const m of fs.machines) {
      const sc = itemScore(g, inst.defId, m, fs.id);
      if (sc < 0) continue;
      const gain = sc - currentItemScore(g, m, slot, fs.id);
      if (!best || gain > best.gain) best = { fac: fs.id, m, gain };
    }
  }
  return best;
}

/**
 * What every machine is worth against nine kinds of waves, as a share of its price in small guns: measured with
 * `npm run lab -- all --purpose`. Their tricks are too different for one formula.
 */
const WORTH = worth as Record<string, Record<string, number>>;
/** Which of the nine an enemy counts as: what it does decides first, then what it is. */
function kindOf(d: EnemyDef): string {
  const does = (...abs: string[]): boolean => abs.some((a) => d.abilities.includes(a));
  if (d.boss) return 'boss';
  if (d.flying) return 'fliers';
  if (does('choirHeal', 'mend', 'wardAura', 'veilAura', 'hasteAura')) return 'healers';
  if (does('shieldFirstHit', 'reflect', 'ward')) return 'shields';
  if (does('burrow', 'leechBite')) return 'diggers';
  if (d.hp >= 600) return 'giants';
  if (d.armor >= 0.35) return 'armor';
  return d.speed >= 2.6 ? 'fast' : 'swarm';
}
/** Its worth against any wave at all; money makers have none. */
const usual = (id: string): number => {
  const v = Object.values(WORTH[id] ?? {}).map((x) => Math.max(0, x));
  return v.length ? v.reduce((a, b) => a + b, 0) / v.length : 0;
};
/** The damage a second of one gun that would be worth as much. */
const asPower = (id: string): number => 25 * ((usual(id) * machineDef(id).cost) / 50) ** (2 / 3);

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
    else if (d.plan) p += asPower(d.id) * (d.damage ? (st.damage / d.damage) * (st.fireRate / d.fireRate) * (1 + st.crit * (st.critMult - 1)) : 1);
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


/** How badly a town needs help against each kind of attacker scouted: their share of the wave against what it has for them already. */
function needs(g: Game, fid: string, owned: string[]): Map<string, number> {
  const out = new Map<string, number>();
  for (const grp of g.nextWaves[fid]?.groups ?? []) {
    const kind = kindOf(enemyDef(grp.defId));
    out.set(kind, (out.get(kind) ?? 0) + enemyCost(enemyDef(grp.defId)) * grp.count);
  }
  let all = 0;
  for (const [kind, share] of out) {
    const has = owned.reduce((a, id) => a + machineDef(id).cost * Math.max(0, WORTH[id]?.[kind] ?? 0), 0);
    out.set(kind, share / (has + 60));
    all += out.get(kind)!;
  }
  for (const [kind, v] of out) out.set(kind, v / all);
  return out;
}

/** What a machine is worth for its price: in the long run, and against what the next wave asks for. */
function machineValue(id: string, need: Map<string, number>): number {
  let now = 0;
  for (const [kind, share] of need) now += share * Math.max(0, WORTH[id]?.[kind] ?? 0);
  return 0.4 * usual(id) + 0.6 * (need.size ? now : usual(id));
}

const townWorth = (fs: FacilityState): number => fs.machines.reduce((a, m) => a + machineDef(m.defId).cost, 0);

function chooseMachine(g: Game, fid: string, cfg: BotConfig, rng: RngState, gold: number): string | null {
  const unlocked = content.machines.filter((m) => machineUnlocked(g, m.id) && m.cost <= (cfg.ceiling ?? Infinity) && orderPrice(g, m.id, fid) <= gold);
  if (!unlocked.length) return null;
  if (cfg.randomness > 0 && rand(rng) < cfg.randomness) return unlocked[Math.floor(rand(rng) * unlocked.length)].id;
  const fs = g.facilities[fid];
  const fam = (id: string) => machineDef(id).family;
  const owned = [...fs.machines.map((m) => m.defId), ...g.shops.flatMap((sh) => sh.queue.filter((o) => o.facilityId === fid).map((o) => o.defId))];
  const count = (pred: (id: string) => boolean) => owned.filter((id) => pred(id)).length;
  const total = owned.length;
  // Walls and decoys only hold attackers up: useless without guns, whatever they are worth beside them.
  const stands = (id: string) => ['barricade', 'decoy'].includes(machineDef(id).behavior);
  const attackers = count((id) => machineDef(id).damage > 0 && !stands(id));
  const flyers = g.nextWaves[fid]?.groups.some((grp) => enemyDef(grp.defId).flying);
  const need = needs(g, fid, owned);
  const quota: [string, (id: string) => boolean, number][] = [
    ['air', (id) => machineDef(id).damage > 0 && machineDef(id).targets !== 'ground', flyers ? 1 + Math.floor(attackers / 10) : 0],
    ['barricade', stands, attackers < 3 ? 0 : Math.max(1, Math.round(total * cfg.barricades))],
    ['frost', (id) => fam(id) === 'frost', Math.floor(attackers / 6)],
    ['bell', (id) => fam(id) === 'bell', Math.floor(attackers / 10)],
    ['tar', (id) => fam(id) === 'tar', Math.floor(attackers / 12)],
    ['magnet', (id) => fam(id) === 'magnet', Math.floor(attackers / 14)],
    ['catapult', (id) => fam(id) === 'catapult', Math.floor(attackers / 16)],
    ['fear', (id) => machineDef(id).behavior === 'fear', Math.floor(attackers / 9)],
    ['mender', (id) => machineDef(id).behavior === 'mender', Math.floor(attackers / 12)],
    ...['toll_house', 'field_mint', 'salvage_yard'].map((t): [string, (id: string) => boolean, number] => [t, (id) => id === t, attackers >= 6 ? 1 : 0]),
  ];
  for (const [, pred, n] of quota) {
    const have = count(pred);
    if (have < n) {
      // Helpers and walls stay a modest part of what a town is worth.
      const opts = unlocked.filter((m) => pred(m.id) && m.cost <= Math.max(120, townWorth(fs) * 0.25));
      if (opts.length) return opts.map((m) => ({ id: m.id, v: machineValue(m.id, need) * (0.75 + rand(rng) * 0.5) })).sort((a, b) => b.v - a.v)[0].id;
    }
  }
  // Mixed damage types beat reflectors and armour; a sensible player spreads out.
  const typeShare = (t: string) => (attackers ? count((id) => machineDef(id).damage > 0 && !stands(id) && machineDef(id).damageType === t) / attackers : 0);
  const famShare = (f: string) => (attackers ? count((id) => fam(id) === f) / attackers : 0);
  const scored = unlocked
    // Cold slows them for the guns, so it takes guns first: four for every frost machine.
    .filter((m) => m.damage > 0 && !stands(m.id) && (m.behavior !== 'pulse' || count((id) => machineDef(id).behavior === 'pulse') < Math.floor(attackers / 5)))
    .map((m) => ({ id: m.id, v: machineValue(m.id, need) * (1.2 - 0.5 * typeShare(m.damageType)) * (1.1 - 0.4 * famShare(m.family)) * (0.75 + rand(rng) * 0.5) }));
  scored.sort((a, b) => b.v - a.v);
  return scored[0]?.id ?? unlocked[0].id;
}

function waveDayIndex(g: Game): number {
  const d = dateOf(g.day);
  if (d.day <= WAVE_DAY) return dayIndexOf({ ...d, day: WAVE_DAY });
  const nm = d.month === 11 ? { year: d.year + 1, month: 0 } : { year: d.year, month: d.month + 1 };
  return dayIndexOf({ ...nm, day: WAVE_DAY });
}

/** Price of the gun a mirror standing here would copy: the nearest one that attacks. */
export function copiedCost(machines: Machine[], p: { x: number; y: number }, reach: number): number {
  const guns = machines.filter((o) => o.pos && machineDef(o.defId).damage > 0 && machineDef(o.defId).behavior !== 'mirror');
  const far = (o: Machine) => Math.hypot(o.pos!.x - p.x, o.pos!.y - p.y);
  const near = guns.sort((a, b) => far(a) - far(b))[0];
  return near && far(near) <= reach ? machineDef(near.defId).cost : 0;
}

/** Machines that work through the ones beside them. */
const helps = (m: Machine): boolean => ['bell', 'mender', 'mirror', 'magnet', 'tar', 'fear'].includes(machineDef(m.defId).behavior);

/** What a helper does standing here, as the gold's worth of machines it helps: those another one like it reaches already do not count. */
export function helpedWorth(machines: Machine[], m: Machine, p: { x: number; y: number }): number {
  const d = machineDef(m.defId);
  if (d.behavior === 'mirror') return copiedCost(machines, p, d.params!.copyRange);
  const reach = (o: Machine, q: { x: number; y: number }, r: number) => !!o.pos && Math.hypot(o.pos.x - q.x, o.pos.y - q.y) <= r;
  const same = machines.filter((o) => o !== m && o.pos && machineDef(o.defId).behavior === d.behavior);
  let v = 0;
  for (const o of machines) {
    const od = machineDef(o.defId);
    if (o === m || !reach(o, p, d.range) || same.some((h) => reach(o, h.pos!, machineDef(h.defId).range))) continue;
    if (d.params?.mends) v += od.placement === 'on' ? od.hp : 0;
    else if (od.damage > 0) v += od.cost;
  }
  return v;
}

/** The dearest machine still waiting, guns before the helpers and walls that go by them. */
function nextToPlace(fs: FacilityState, skip: Set<number>): Machine | undefined {
  const gun = (m: Machine) => (helps(m) || machineDef(m.defId).placement === 'on' ? 0 : 1);
  return fs.machines.filter((m) => !m.pos && !skip.has(m.uid)).sort((a, b) => gun(b) - gun(a) || machineDef(b.defId).cost - machineDef(a.defId).cost)[0];
}

/** Take small guns off the best ground when a much dearer one arrives; they are put back wherever there is room. */
function makeRoom(g: Game, fs: FacilityState, m: Machine, skip: Set<number>): void {
  const d = machineDef(m.defId);
  if (d.placement === 'on' || helps(m) || d.cost < 130) return;
  const small = fs.machines.filter((o) => o.pos && machineDef(o.defId).placement === 'off' && machineDef(o.defId).cost < d.cost / 2.5);
  const at = small.map((o) => o.pos);
  const now = candidateSpots(fs, m, g.day, 0.5)[0]?.cover ?? 0;
  for (const o of small) o.pos = null;
  const best = candidateSpots(fs, m, g.day, 0.5)[0];
  small.forEach((o, i) => { o.pos = at[i]; });
  if (!best || best.cover < now * 1.15) return;
  for (const o of small) {
    const f = machineDef(o.defId).footprint;
    if (Math.abs(o.pos!.x - best.x) >= (f.w + d.footprint.w) / 2 || Math.abs(o.pos!.y - best.y) >= (f.h + d.footprint.h) / 2) continue;
    if (dispatch(g, { type: 'unplace', facility: fs.id, machine: o.uid }).ok) skip.delete(o.uid);
  }
}

function placeDepot(g: Game, rng: RngState, cfg: BotConfig): void {
  for (const fs of heldTowns(g)) {
    const skip = new Set<number>();
    // The dearest first, and they may push small guns off the best ground.
    let guard = 0;
    for (let m = nextToPlace(fs, skip); m && guard++ < 300; m = nextToPlace(fs, skip)) {
      skip.add(m.uid);
      makeRoom(g, fs, m, skip);
      const spots = candidateSpots(fs, m, g.day, 0.5);
      if (!spots.length) continue;
      const d = machineDef(m.defId);
      let pick = spots[0];
      if (d.placement === 'on') {
        // Barricades: spread along the road, preferring the last third, near existing gun coverage
        const guns = gunCover(g, fs);
        const sorted = spots.map((sp) => ({ sp, v: scoreRoadSpot(guns, sp) })).sort((a, b) => b.v - a.v).map((x) => x.sp);
        pick = sorted[Math.min(sorted.length - 1, Math.floor(rand(rng) * Math.min(3, sorted.length)))];
      } else if (helps(m)) {
        pick = spots.map((sp) => ({ sp, v: helpedWorth(fs.machines, m!, sp) })).sort((a, b) => b.v - a.v)[0].sp;
      } else {
        // Diversity: avoid stacking the exact best spot every time
        const top = spots.slice(0, Math.max(1, Math.min(spots.length, cfg.randomness > 0 ? 40 : d.cost >= 130 ? 1 : 6)));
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
    out.push({ x: m.pos.x, y: m.pos.y, r: machineStats(m, fs, g.day).range, w: (d.splash ? 2 : 1) * d.cost / 60 });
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
    for (const fs of heldTowns(g)) {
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

interface Trial { month: number; margin: number; worth: number }
const trials = new WeakMap<Game, Map<string, Trial>>();

/** Whether a town as it stands would hold the scouted wave if that were this many times tougher. */
function holds(g: Game, fs: FacilityState, tougher: number, machines = fs.machines): boolean {
  const plan = g.nextWaves[fs.id];
  const bt = createBattle(makeRng(g.day), fs.id, waveDayIndex(g), { ...plan, hpMult: plan.hpMult * tougher }, machines, { recordFx: false, site: fs, wavesHeld: fs.wavesSurvived });
  const rng = makeRng(g.day + 1);
  while (!bt.done && !bt.fell) stepBattle(bt, rng);
  return !bt.fell;
}

/** Roughly how much tougher the scouted wave could be before the town falls: below 1 it falls to the wave as it is. */
function tryOut(g: Game, fs: FacilityState, cfg: BotConfig): number {
  const spare = Math.min(1.5, cfg.margin);
  if (cfg.expand === 'never') return holds(g, fs, spare) ? spare : 1;
  if (holds(g, fs, Math.max(spare, cfg.safety))) return Math.max(spare, cfg.safety) * 1.2;
  if (cfg.safety > spare && holds(g, fs, spare)) return (spare + cfg.safety) / 2;
  return holds(g, fs, 1) ? 1 + (spare - 1) / 2 : holds(g, fs, 0.8) ? 0.9 : 0.6;
}

/** What stands in a town, waits in its depot and is on order for it, in gold. */
const plannedWorth = (g: Game, fs: FacilityState): number => townWorth(fs)
  + g.shops.reduce((a, sh) => a + sh.queue.filter((o) => o.facilityId === fs.id).reduce((b, o) => b + machineDef(o.defId).cost, 0), 0)
  + g.transits.filter((t) => t.to === fs.id).reduce((a, t) => a + machineDef(t.machine.defId).cost, 0);

/** The same, tried out in test battles once a month and scaled by what was bought since. */
function margin(g: Game, fs: FacilityState, cfg: BotConfig): number {
  const month = monthIndex(dateOf(waveDayIndex(g)));
  if (!trials.has(g)) trials.set(g, new Map());
  let t = trials.get(g)!.get(fs.id);
  if (t?.month !== month) {
    const worth = townWorth(fs);
    t = { month, worth, margin: worth < 150 ? 0 : tryOut(g, fs, cfg) };
    trials.get(g)!.set(fs.id, t);
  }
  return t.margin ? (t.margin * plannedWorth(g, fs)) / t.worth : plannedWorth(g, fs) / FIRST_GUNS;
}
/** Gold in machines that a new town needs for its first wave. */
const FIRST_GUNS = 380;

/** Whether every town would hold the scouted wave with enough to spare to save up for something better. */
const canWait = (g: Game, cfg: BotConfig): boolean => heldTowns(g).every((fs) => fs.machines.length >= 10 && margin(g, fs, cfg) >= cfg.margin);

/** Gold a month so far, mostly from selling what nobody needs. */
const monthlyIncome = (g: Game): number => (g.stats.goldEarned + g.stats.goldFromSales) / Math.max(1, g.stats.wavesSurvived);

function spendOnMachines(g: Game, rng: RngState, cfg: BotConfig, reserve: number): void {
  const wave = waveDayIndex(g);
  let guard = 0;
  while (guard++ < 40) {
    // Weakest facility first
    const towns = heldTowns(g);
    if (!towns.length) return;
    const target = towns.length === 1 ? towns[0] : towns.map((fs) => ({ fs, m: margin(g, fs, cfg) })).sort((a, b) => a.m - b.m)[0].fs;
    // Pick the shop that will finish soonest
    let bestShop = 0;
    let bestEta = Infinity;
    g.shops.forEach((_, i) => {
      const end = shopFree(g, i);
      if (end < bestEta) { bestEta = end; bestShop = i; }
    });
    const spare = g.gold - reserve;
    if (spare <= 0) return;
    // Safe enough for now? Then look at what a few months of saving would buy, and hold out for it if it is better.
    const reach = canWait(g, cfg) ? spare + monthlyIncome(g) * 5 : spare;
    let id = chooseMachine(g, target.id, cfg, rng, reach);
    if (id && orderPrice(g, id, target.id) > spare) return;
    if (!id) return;
    const d = machineDef(id);
    // Only order if it lands before the wave (or the wave is near anyway and nothing better to do)
    const arrives = (m: string): number => orderETAs(g, bestShop, { uid: -1, defId: m, facilityId: target.id, paid: 0 }).at(-1)?.day ?? Infinity;
    // A town that is safe for now can start on something that takes until after the wave.
    if (arrives(d.id) > wave && dateOf(g.day).day < WAVE_DAY && !canWait(g, cfg)) {
      // Try cheaper/faster machine
      const fast = content.machines.filter((m) => machineUnlocked(g, m.id) && m.cost <= (cfg.ceiling ?? Infinity) && orderPrice(g, m.id, target.id) <= spare && arrives(m.id) <= wave);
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

function cheapestOpenContract(g: Game): { id: string; price: number } | null {
  const open = content.facilities.filter((f) => !g.facilities[f.id].owned).map((f) => ({ id: f.id, price: contractPrice(g, f.id) }));
  open.sort((a, b) => a.price - b.price);
  return open[0] ?? null;
}

/** True when the bot's strategy allows another contract right now (ignoring gold). */
function wantsExpansion(g: Game, cfg: BotConfig): boolean {
  if (cfg.expand === 'never') return false;
  if (heldTowns(g).length >= cfg.maxFacilities) return false;
  if (monthIndex(dateOf(g.day)) < (cfg.expand === 'greedy' ? 1 : 3)) return false;
  return heldTowns(g).every((fs) => margin(g, fs, cfg) >= cfg.safety);
}

/** The day a shop is done with everything on order. */
const shopFree = (g: Game, shop: number): number => orderETAs(g, shop).at(-1)?.day ?? g.day;

function considerExpansion(g: Game, cfg: BotConfig): boolean {
  // Only while there is time to build the new town up before its first wave, and gold to do it with.
  if (waveDayIndex(g) - Math.min(...g.shops.map((_, i) => shopFree(g, i))) < 9 || !wantsExpansion(g, cfg)) return false;
  const c = cheapestOpenContract(g);
  return !!c && g.gold >= c.price + FIRST_GUNS && dispatch(g, { type: 'buyContract', facility: c.id }).ok;
}

/** Gold to hold back for the next contract once every site is safe enough. */
function expansionReserve(g: Game, cfg: BotConfig): number {
  if (!wantsExpansion(g, cfg)) return 0;
  const c = cheapestOpenContract(g);
  // Only start saving once the contract is within reach, so savings are not dead gold for months.
  // A greedy expander saves from the start; the others wait until it is within reach.
  return c && (cfg.expand === 'greedy' || g.gold >= c.price * 0.5) ? c.price + FIRST_GUNS : 0;
}

/** The longest transfer from any held town, so moves still finish with a day to spare before the wave. */
const maxTransferDays = (g: Game): number =>
  Math.max(
    balance().transferDays,
    ...heldTowns(g).flatMap((a) => Object.values(g.facilities).filter((b) => b.id !== a.id).map((b) => transferDays(a, b, g.pacts))),
  );
/** The last day on which a machine sent to another town still gets there with a day to spare before the wave. */
const lastMoveDay = (g: Game): number => waveDayIndex(g) - maxTransferDays(g) - 1;

const reinforced = new WeakMap<Game, number>();
/** Once a month: send what the safe towns can spare to the one the main force marches on, and to any other that would not hold. */
function reinforce(g: Game, cfg: BotConfig): void {
  const month = monthIndex(dateOf(waveDayIndex(g)));
  if (cfg.settled || reinforced.get(g) === month || g.day > lastMoveDay(g)) return;
  reinforced.set(g, month);
  const wanted = (fs: FacilityState) => (fs.id === g.target ? 2 : SPARED);
  const needy = heldTowns(g).filter((fs) => margin(g, fs, cfg) < wanted(fs)).sort((a, b) => margin(g, a, cfg) - margin(g, b, cfg));
  for (const to of needy) {
    for (const fs of heldTowns(g).filter((o) => !needy.includes(o)).sort((a, b) => townWorth(b) - townWorth(a))) {
      if (margin(g, to, cfg) >= wanted(to)) break;
      if (g.day + transferDays(fs, to, g.pacts) >= waveDayIndex(g)) continue;
      sendSpare(g, fs, to, month);
    }
  }
}

/** Send the dearest guns a town can do without. */
function sendSpare(g: Game, fs: FacilityState, to: FacilityState, month: number): void {
  const cost = (m: Machine) => machineDef(m.defId).cost;
  const dear = fs.machines.filter((m) => cost(m) >= 2.5 * transferCost(m, fs, to, g.pacts) && machineDef(m.defId).damage > 0 && machineDef(m.defId).placement === 'off' && !helps(m)).sort((a, b) => cost(b) - cost(a));
  let n = dear.length;
  const left = () => fs.machines.filter((m) => !dear.slice(0, n).includes(m));
  while (n > 0 && !holds(g, fs, SPARED, left())) n = Math.floor(n / 2);
  for (const m of dear.slice(0, n)) if (g.gold >= transferCost(m, fs, to, g.pacts)) dispatch(g, { type: 'transfer', from: fs.id, machine: m.uid, to: to.id });
  if (n) trials.get(g)?.set(fs.id, { month, margin: SPARED, worth: Math.max(1, townWorth(fs)) });
}
/** How much tougher than scouted a raid may be for the machines that stay behind. */
const SPARED = 1.3;

/**
 * A town that would fall to its next wave is given up: its dear machines move to the town with the longest future, a new one
 * if need be, and the rest is sold.
 */
function abandonLost(g: Game, cfg: BotConfig): void {
  if (cfg.expand === 'never' || g.day !== lastMoveDay(g)) return;
  for (const fs of heldTowns(g)) {
    // A new town is still being built up.
    if (g.nextWaves[fs.id].wave === 1) continue;
    const t = trials.get(g)?.get(fs.id);
    if ((t && t.margin >= Math.min(1.5, cfg.margin)) || holds(g, fs, 1)) continue;
    const sellWorst = (): boolean => {
      const m = fs.machines.slice().sort((a, b) => machineDef(a.defId).cost - machineDef(b.defId).cost)[0];
      return !!m && dispatch(g, { type: 'sellMachine', facility: fs.id, machine: m.uid }).ok;
    };
    // Another town takes its place if there is gold for it; the guns go to the youngest town.
    const others = heldTowns(g).filter((o) => o !== fs).sort((a, b) => (b.contractDay ?? 1) - (a.contractDay ?? 1));
    let to = others[0];
    const c = cheapestOpenContract(g);
    const spare = others.length ? 0.6 : 1;
    if (c && g.gold + townWorth(fs) * balance().machineSellRefund * spare >= c.price + FIRST_GUNS) {
      while (g.gold < c.price && sellWorst());
      if (dispatch(g, { type: 'buyContract', facility: c.id }).ok) to = g.facilities[c.id];
    }
    if (!to) continue;
    givenUp(g).add(fs.id);
    g.shops.forEach((sh, shop) => { for (const o of sh.queue.filter((x) => x.facilityId === fs.id)) dispatch(g, { type: 'cancelOrder', shop, order: o.uid }); });
    // The dearest first; small guns pay for the carts.
    if (!cfg.settled) for (const m of fs.machines.slice().sort((a, b) => machineDef(b.defId).cost - machineDef(a.defId).cost)) {
      const fare = transferCost(m, fs, to, g.pacts);
      if (!fs.machines.includes(m) || machineDef(m.defId).cost * (1 - balance().machineSellRefund) < fare) continue;
      while (g.gold < fare && fs.machines.length > 1 && sellWorst());
      dispatch(g, { type: 'transfer', from: fs.id, machine: m.uid, to: to.id });
    }
    while (sellWorst());
  }
}

function considerShop(g: Game, cfg: BotConfig): void {
  if (!cfg.shops) return;
  const p = shopPrice(g);
  if (p === null) return;
  const busy = g.shops.every((s, i) => {
    const e = orderETAs(g, i);
    return e.length > 0 && e[e.length - 1].day >= waveDayIndex(g) - 5;
  });
  const facs = heldTowns(g).length;
  const unarmed = heldTowns(g).some((fs) => plannedWorth(g, fs) < FIRST_GUNS) ? FIRST_GUNS : 0;
  if (g.gold >= p * 1.6 + unarmed && (busy || g.shops.length < Math.ceil(facs / 2))) dispatch(g, { type: 'buyShop' });
}

function answerEvent(g: Game, rng: RngState, cfg: BotConfig): void {
  const pe = g.pendingEvent!;
  const e = eventDef(pe.defId);
  const affordable = e.options.map((o, i) => ({ o, i })).filter(({ o }) => optionOffered(g, o) && !optionBlocked(g, o));
  let choice = affordable[0]?.i ?? 0;
  if (cfg.randomness > 0 || rand(rng) < 0.5) choice = affordable[Math.floor(rand(rng) * affordable.length)]?.i ?? 0;
  dispatch(g, { type: 'chooseEvent', option: choice });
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
      const before = heldTowns(g).map((f) => f.id);
      hooks.beforeWave?.(g);
      dispatch(g, { type: 'finishBattle' });
      hooks.afterWave?.(g);
      for (const id of before) if (!g.facilities[id].alive) lostOrder.push(id);
      continue;
    }
    manageItems(g, cfg);
    if (considerExpansion(g, cfg)) reinforced.delete(g);
    reinforce(g, cfg);
    considerShop(g, cfg);
    const reserve = expansionReserve(g, cfg);
    spendOnMachines(g, rng, cfg, reserve);
    buyFromItemShop(g, cfg, 60);
    placeDepot(g, rng, cfg);
    abandonLost(g, cfg);
    if (g.pendingEvent) continue;
    facMax = Math.max(facMax, heldTowns(g).length);
    // On to the next delivery, but not past the last day a lost town can be cleared out.
    const last = cfg.expand === 'never' ? 0 : lastMoveDay(g) - g.day;
    const delivery = Math.min(...g.shops.map((_, k) => orderETAs(g, k)[0]?.day ?? Infinity)) - g.day;
    const r = last > 0 && last < delivery ? dispatch(g, { type: 'advance', days: last })
      : delivery < Infinity ? dispatch(g, { type: 'advanceToDelivery' }) : dispatch(g, { type: 'advanceToWave' });
    if (!r.ok) dispatch(g, { type: 'advance' });
  }
  const sc = score(g);
  return {
    seed, bot: cfgName, start, months: g.phase === 'gameover' ? sc.months : maxMonths + 1, waves: sc.waves, facilitiesMax: facMax,
    goldTimeline: g.stats.goldTimeline, stats: g.stats, placed: g.stats.machinesPlaced, endGold: g.gold,
    machinesAtEnd: heldTowns(g).reduce((a, f) => a + f.machines.length, 0), shops: g.shops.length, lostOrder, planMonths,
  };
}

export { facilityDef, itemSellPrice };

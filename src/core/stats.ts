// Effective machine stats: base definition + equipped items (with biome and season modifiers) + terrain.
import { dateOf, seasonOf } from './calendar';
import { balance, biomeDef, facilityDef, itemDef, machineDef } from './content';
import { pointInPoly } from './path';
import { seasonEffects } from './season';
import type { DamageType, ItemDef, ItemEffect, Machine, StatKey, TargetKind } from './types';

export interface EffStats {
  damage: number;
  fireRate: number;
  range: number;
  minRange: number;
  armorPiercing: number;
  crit: number;
  critMult: number;
  splash: number;
  splashDamage: number; // fraction of hit damage dealt by splash
  burn: number; // burn dps applied per hit
  chain: number;
  chainRange: number;
  chainFalloff: number;
  hp: number;
  armor: number;
  slow: number;
  slowDuration: number;
  goldPerKill: number;
  dropChance: number;
  productionSpeed: number;
  damageType: DamageType;
  targets: TargetKind;
  effects: ItemEffect[];
  rangeBonusTerrain: number;
}

/** Multiplier on an item's stats at a facility on a day: biome affinity and seasonal heat/cold. */
export function itemMultiplier(item: ItemDef, facilityId: string, day: number): number {
  if (!item.affinity) return 1;
  const b = balance();
  const fac = facilityDef(facilityId);
  let m = 1;
  if (item.affinity === fac.biome) m += b.affinityBonus;
  else if (biomeDef(item.affinity).opposite === fac.biome) m -= b.oppositePenalty;
  const season = seasonOf(dateOf(day).month);
  if (item.affinity === 'ashlands' && season === 'summer') m += b.seasonItemBonus;
  if (item.affinity === 'frostmarch' && season === 'winter') m += b.seasonItemBonus;
  return m;
}

type ItemSum = { stats: Partial<Record<StatKey, number>>; effects: ItemEffect[] };
const sumCache = new WeakMap<Machine, { key: string; val: ItemSum }>();

/** Summed item stats on a machine; cached per machine until its items, site or day change. Treat the result as read-only. */
export function sumItemStats(m: Machine, facilityId: string, day: number): ItemSum {
  let key = facilityId + '|' + day;
  for (const inst of Object.values(m.items)) if (inst) key += '|' + inst.defId;
  const hit = sumCache.get(m);
  if (hit && hit.key === key) return hit.val;
  const val = computeItemStats(m, facilityId, day);
  sumCache.set(m, { key, val });
  return val;
}

function computeItemStats(m: Machine, facilityId: string, day: number): ItemSum {
  const stats: Partial<Record<StatKey, number>> = {};
  const effects: ItemEffect[] = [];
  for (const inst of Object.values(m.items)) {
    if (!inst) continue;
    const it = itemDef(inst.defId);
    const mult = itemMultiplier(it, facilityId, day);
    for (const [k, v] of Object.entries(it.stats) as [StatKey, number][]) {
      stats[k] = (stats[k] ?? 0) + (k === 'chainTargets' ? v : v * mult);
    }
    if (it.effect) effects.push(it.effect);
  }
  return { stats, effects };
}

export function terrainRangeBonus(facilityId: string, x: number, y: number): number {
  const fac = facilityDef(facilityId);
  let best = 0;
  for (const f of fac.map.features) {
    if (f.rangeBonus && pointInPoly(x, y, f.poly)) best = Math.max(best, f.rangeBonus);
  }
  return best * balance().highGroundRange;
}

export function machineStats(m: Machine, facilityId: string, day: number): EffStats {
  const b = balance();
  const d = machineDef(m.defId);
  const { stats: s, effects } = sumItemStats(m, facilityId, day);
  const se = seasonEffects(facilityId, day);
  const terrain = m.pos ? terrainRangeBonus(facilityId, m.pos.x, m.pos.y) : 0;
  const v = (k: StatKey) => s[k] ?? 0;

  let splash = d.splash ?? 0;
  let splashDamage = splash > 0 ? 1 : 0;
  if (v('splashRadius') > 0) {
    if (splash > 0) splash *= 1 + v('splashRadius');
    else {
      splash = v('splashRadius') * b.splashFromStat;
      splashDamage = b.splashFromStatDamage;
    }
  }
  let burn = d.burn ?? 0;
  if (v('burnDamage') > 0) {
    if (burn > 0) burn *= 1 + v('burnDamage');
    else burn = d.damage * v('burnDamage') * b.burnFromStat * Math.max(0.5, d.fireRate);
  }
  const baseChain = d.chain ?? 0;
  const chain = baseChain + Math.round(v('chainTargets'));
  let slow = d.slow ?? 0;
  let slowDuration = d.slowDuration ?? 0;
  if (v('slow') > 0) {
    slow = slow > 0 ? slow * (1 + v('slow')) : v('slow');
    if (!slowDuration) slowDuration = b.slowFromStatTime;
  }
  slow = Math.min(b.slowCap, slow);
  const fireRate = d.fireRate * Math.max(0.2, 1 + v('fireRate') + se.machineFireRate);
  return {
    damage: d.damage * (1 + v('damage')),
    fireRate,
    range: d.range * (1 + v('range') + (d.placement === 'off' ? terrain : 0)),
    minRange: d.minRange ?? 0,
    armorPiercing: Math.min(1, v('armorPiercing')),
    crit: Math.min(0.95, (d.crit ?? 0) + v('critChance')),
    critMult: d.critMult ?? b.critMultDefault,
    splash,
    splashDamage,
    burn,
    chain,
    chainRange: d.chainRange ?? 1.6,
    chainFalloff: baseChain > 0 ? b.chainFalloff : b.chainFromStatDamage,
    hp: Math.round(d.hp * (1 + v('machineHp'))),
    armor: Math.min(0.75, d.armor + v('armor')),
    slow,
    slowDuration,
    goldPerKill: v('goldPerKill'),
    dropChance: v('dropChance'),
    productionSpeed: v('productionSpeed'),
    damageType: d.damageType,
    targets: d.targets,
    effects,
    rangeBonusTerrain: terrain,
  };
}

export function hasEffect(st: EffStats, kind: string): ItemEffect | undefined {
  return st.effects.find((e) => e.kind === kind);
}

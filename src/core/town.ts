// Relics: the rare items that are set up in a settlement and work for every machine in it.
import { itemDef } from './content';
import type { FacilityState, ItemInstance, StatKey, TownBonus } from './types';

/** A settlement as far as its machines' stats care: which one it is, and the relics standing in it. */
export type Site = Pick<FacilityState, 'id'> & Partial<Pick<FacilityState, 'relics'>>;

export interface TownSum {
  /** Stats lent to every machine. */
  stats: Partial<Record<StatKey, number>>;
  bonus: TownBonus;
}

const NONE: TownSum = { stats: {}, bonus: {} };
const cache = new WeakMap<Site, { a: ItemInstance | null; b: ItemInstance | null; n: number; val: TownSum }>();

/** Everything a settlement's relics add up to. Treat the result as read-only. */
export function townSum(site: Site): TownSum {
  const relics = site.relics;
  if (!relics || !relics.some((r) => r)) return NONE;
  const hit = cache.get(site);
  if (hit && hit.a === relics[0] && hit.b === relics[1] && hit.n === relics.length) return hit.val;
  const val: TownSum = { stats: {}, bonus: {} };
  for (const r of relics) {
    if (!r) continue;
    const it = itemDef(r.defId);
    for (const [k, v] of Object.entries(it.stats) as [StatKey, number][]) val.stats[k] = (val.stats[k] ?? 0) + v;
    for (const [k, v] of Object.entries(it.town ?? {}) as [keyof TownBonus, number][]) val.bonus[k] = (val.bonus[k] ?? 0) + v;
  }
  cache.set(site, { a: relics[0], b: relics[1], n: relics.length, val });
  return val;
}

export const townBonus = (site: Site): TownBonus => townSum(site).bonus;

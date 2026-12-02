import { BALANCE } from '../data/balance';
import { SEASONS } from '../data/seasons';
import type { GameState } from './types';

/** Headcount -> effective workers, with diminishing returns past the per-task soft cap. */
export function effectiveHeadcount(n: number, cap = BALANCE.work.softCap): number {
  if (n <= cap) return Math.max(0, n);
  return cap + (n - cap) * BALANCE.work.overCapEfficiency;
}

/** Multiplier on all work today: season labour x starvation penalty. */
export function laborMultiplier(state: GameState): number {
  const season = SEASONS[state.calendar.season];
  const starving = state.population.starvingDays > 0 ? BALANCE.food.starvationWorkPenalty : 1;
  return season.labor * starving;
}

export function hungerMultiplier(state: GameState): number {
  return state.population.starvingDays > 0 ? BALANCE.food.starvationWorkPenalty : 1;
}

/** Outdoor on-site assembly pace: frost slows it. */
export function assemblyMultiplier(state: GameState): number {
  let f = SEASONS[state.calendar.season].assembly;
  if (state.relics?.includes('rime_heart')) f = Math.max(f, 0.85);
  return f * hungerMultiplier(state);
}

/** Clamp assignments to the actual headcount (call after any population change). */
export function normalizeAssignments(state: GameState): void {
  const p = state.population;
  const a = p.assign;
  for (const k of Object.keys(a) as (keyof typeof a)[]) a[k] = Math.max(0, Math.floor(a[k]));
  if (a.labor + a.salvage > p.fighters) {
    a.salvage = Math.min(a.salvage, p.fighters);
    a.labor = Math.max(0, p.fighters - a.salvage);
  }
  let over = a.research + a.workshop + a.field - p.engineers;
  for (const k of ['field', 'workshop', 'research'] as const) {
    if (over <= 0) break;
    const cut = Math.min(a[k], over);
    a[k] -= cut;
    over -= cut;
  }
}

export function farmers(state: GameState): number {
  const p = state.population;
  return Math.max(0, p.fighters - p.assign.labor - p.assign.salvage);
}

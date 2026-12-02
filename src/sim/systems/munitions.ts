import { BALANCE } from '../../data/balance';
import { AMMO_TYPES, type AmmoType } from '../../data/items';
import { SEASONS } from '../../data/seasons';
import { hasRelic, log } from '../state';
import type { GameState } from '../types';
import { vehicleMultiplier } from './transport';

/**
 * Munitions logistics. Bolts and shells are made at the depot, but machines can only
 * fire what the field crew has hauled out to the gun line before the 15th.
 */

/** Sustained-fire appetite of everything on the line (and on its way there), per minute. */
export function appetite(state: GameState): Record<AmmoType, number> {
  const out: Record<AmmoType, number> = { ammo: 0, shells: 0 };
  for (const m of state.machines) {
    out.ammo += m.stats.ammoPerMinute;
    out.shells += m.stats.shellsPerMinute ?? 0;
  }
  for (const o of state.productionOrders) {
    if (o.kind !== 'machine') continue;
    out.ammo += o.stats.ammoPerMinute;
    out.shells += o.stats.shellsPerMinute ?? 0;
  }
  return out;
}

export function ammoTargets(state: GameState): Record<AmmoType, number> {
  const plan = state.ammoPlan;
  if (!plan.auto) return { ammo: plan.ammo, shells: plan.shells };
  const a = appetite(state);
  const m = BALANCE.ammo.targetMinutes;
  return { ammo: Math.ceil(a.ammo * m), shells: Math.ceil(a.shells * m) };
}

/** Munitions one field engineer moves per day (best vehicle, season, research, relics). */
export function convoyRate(state: GameState): Record<AmmoType, number> {
  let f = state.vehicles.reduce((best, v) => Math.max(best, vehicleMultiplier(state, v)), SEASONS[state.calendar.season].transport);
  if (state.research.completed.includes('ammo_trains')) f *= 2;
  if (hasRelic(state, 'quartermasters_ledger')) f *= 1.5;
  return { ammo: BALANCE.ammo.boltsPerCrewDay * f, shells: BALANCE.ammo.shellsPerCrewDay * f };
}

/**
 * Spend up to `crew` field-crew-days hauling munitions to the front.
 * Returns the crew-days actually used.
 */
export function convoySystem(state: GameState, crew: number): number {
  if (crew <= 0) return 0;
  const target = ammoTargets(state);
  const rate = convoyRate(state);
  let used = 0;
  let moved = 0;
  for (const t of AMMO_TYPES) {
    const left = crew - used;
    if (left <= 0) break;
    const need = Math.min(target[t] - state.front[t], Math.floor(state.stock[t]));
    if (need <= 0) continue;
    const n = Math.min(need, Math.floor(left * rate[t]));
    if (n <= 0) continue;
    state.stock[t] -= n;
    state.front[t] += n;
    used += n / rate[t];
    moved += n;
  }
  return moved > 0 ? used : 0;
}

export function isWetSeason(state: GameState): boolean {
  const w = SEASONS[state.calendar.season].weather;
  return w === 'rain' || w === 'leaves';
}

/** Rain gets into uncovered powder and bolt crates. */
export function dampSystem(state: GameState): void {
  if (!isWetSeason(state) || state.research.completed.includes('oilcloth')) return;
  let lost = 0;
  for (const t of AMMO_TYPES) {
    const n = Math.floor(state.front[t] * BALANCE.ammo.dampPerDay);
    state.front[t] -= n;
    lost += n;
  }
  if (lost >= 10 && state.calendar.day % 5 === 0) log(state, `Damp got into the munitions at the front (−${lost} this day). Oilcloth tarps would stop it.`, 'warn');
}

/** Move munitions back from the front to the depot (e.g. before redesigning the line). */
export function recallMunitions(state: GameState): void {
  for (const t of AMMO_TYPES) {
    state.stock[t] += state.front[t];
    state.front[t] = 0;
  }
  log(state, 'Munitions carted back from the front to the depot.');
}

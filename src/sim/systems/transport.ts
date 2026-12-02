import { GEAR, VEHICLES } from '../../data/vehicles';
import { SEASONS } from '../../data/seasons';
import { log, newId } from '../state';
import type { GameState, Vehicle } from '../types';
import { canAfford, costLabel, pay, refund, type ActionResult } from './factory';
import { isResearched } from './research';

/** Haul speed multiplier for one vehicle in the current season (gear matters in winter/mud). */
export function vehicleMultiplier(state: GameState, v: Vehicle): number {
  const def = VEHICLES[v.type];
  const season = state.calendar.season;
  let f = SEASONS[season].transport;
  if (v.gear.includes('chains')) f = Math.min(1, f + 0.25);
  if (v.gear.includes('runners') && season === 'winter') f = 1;
  if (state.relics?.includes('rime_heart')) f = Math.max(f, 0.85);
  return def.speed * f;
}

/** Best vehicle (fastest) able to carry `weight`, skipping ones already busy today. */
export function bestVehicle(state: GameState, weight: number, busy: Set<number> = new Set()): Vehicle | null {
  let best: Vehicle | null = null;
  let bestM = -1;
  for (const v of state.vehicles) {
    if (busy.has(v.id)) continue;
    if (VEHICLES[v.type].capacity < weight) continue;
    const m = vehicleMultiplier(state, v);
    if (m > bestM) {
      best = v;
      bestM = m;
    }
  }
  return best;
}

export function maxCapacity(state: GameState): number {
  return state.vehicles.reduce((m, v) => Math.max(m, VEHICLES[v.type].capacity), 0);
}

export function buildVehicle(state: GameState, type: string): ActionResult {
  const def = VEHICLES[type];
  if (!def) return { ok: false, reason: 'Unknown vehicle' };
  if (!isResearched(state, def.research)) return { ok: false, reason: 'Not researched' };
  if (!canAfford(state, def.cost)) return { ok: false, reason: `Needs ${costLabel(def.cost)}` };
  pay(state, def.cost);
  state.vehicles.push({ id: newId(state), type, gear: [] });
  log(state, `The workshop rolled out a new ${def.name}.`);
  return { ok: true };
}

export function fitGear(state: GameState, vehicleId: number, gear: string): ActionResult {
  const v = state.vehicles.find((x) => x.id === vehicleId);
  const def = GEAR[gear];
  if (!v || !def) return { ok: false, reason: 'Unknown vehicle or gear' };
  if (v.gear.includes(gear)) return { ok: false, reason: 'Already fitted' };
  if (!isResearched(state, def.research)) return { ok: false, reason: 'Not researched' };
  if (!canAfford(state, def.cost)) return { ok: false, reason: `Needs ${costLabel(def.cost)}` };
  pay(state, def.cost);
  v.gear.push(gear);
  log(state, `${def.name} fitted to a ${VEHICLES[v.type].name}.`);
  return { ok: true };
}

export function scrapVehicle(state: GameState, vehicleId: number): ActionResult {
  const v = state.vehicles.find((x) => x.id === vehicleId);
  if (!v) return { ok: false, reason: 'No such vehicle' };
  state.vehicles = state.vehicles.filter((x) => x !== v);
  refund(state, VEHICLES[v.type].cost, 0.5);
  return { ok: true };
}

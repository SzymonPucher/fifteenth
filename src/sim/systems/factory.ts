import { BALANCE } from '../../data/balance';
import { BUILDINGS, type BuildingId } from '../../data/buildings';
import { ITEM_IDS, type ItemId, type Materials } from '../../data/items';
import { canPlaceBuilding, footprintTiles, idx, routeConveyor, setOccupancy } from '../grid';
import { addBuilding, log, newId } from '../state';
import type { Building, Conveyor, GameState, Vec2 } from '../types';
import { laborMultiplier } from '../work';
import { isResearched } from './research';

export function canAfford(state: GameState, cost: Materials): boolean {
  return (Object.entries(cost) as [ItemId, number][]).every(([k, v]) => (state.stock[k] ?? 0) >= v);
}

export function pay(state: GameState, cost: Materials): void {
  for (const [k, v] of Object.entries(cost) as [ItemId, number][]) state.stock[k] -= v;
}

export function refund(state: GameState, cost: Materials, fraction: number): void {
  for (const [k, v] of Object.entries(cost) as [ItemId, number][]) state.stock[k] += Math.floor(v * fraction);
}

export function costLabel(cost: Materials): string {
  const parts = (Object.entries(cost) as [ItemId, number][]).filter(([, v]) => v > 0).map(([k, v]) => `${v} ${k}`);
  return parts.length ? parts.join(', ') : 'free';
}

export type ActionResult = { ok: true } | { ok: false; reason: string };

export function placeBuilding(state: GameState, type: BuildingId, origin: Vec2): ActionResult {
  const def = BUILDINGS[type];
  if (!def.buildable) return { ok: false, reason: 'Not buildable' };
  if (!isResearched(state, def.research)) return { ok: false, reason: 'Not researched' };
  const can = canPlaceBuilding(state.grid, type, origin);
  if (!can.ok) return { ok: false, reason: can.reason! };
  if (!canAfford(state, def.cost)) return { ok: false, reason: `Needs ${costLabel(def.cost)}` };
  pay(state, def.cost);
  addBuilding(state, type, origin);
  log(state, `Built a ${def.name}.`);
  return { ok: true };
}

export function buildingAt(state: GameState, c: number, r: number): Building | undefined {
  const id = state.grid.occupancy[idx(state.grid, c, r)];
  return id ? state.factory.buildings.find((b) => b.id === id) : undefined;
}

export function buildingTiles(b: Building): Vec2[] {
  return footprintTiles(b.origin, BUILDINGS[b.type].footprint);
}

export function planConveyor(state: GameState, fromId: number, toId: number): { tiles: Vec2[] } | { error: string } {
  const from = state.factory.buildings.find((b) => b.id === fromId);
  const to = state.factory.buildings.find((b) => b.id === toId);
  if (!from || !to) return { error: 'Pick two buildings' };
  if (from.id === to.id) return { error: 'Pick a different destination' };
  if (to.type === 'workshop' || from.type === 'workshop') return { error: 'The workshop draws straight from the depot' };
  if (!BUILDINGS[to.type].recipe && to.type !== 'depot') return { error: 'That building takes no input' };
  if (state.factory.conveyors.some((c) => c.from === fromId && c.to === toId)) return { error: 'Already linked' };
  const tiles = routeConveyor(state.grid, buildingTiles(from), buildingTiles(to), new Set(state.factory.conveyors.map((c) => c.id)));
  if (!tiles) return { error: 'No free route for a belt' };
  return { tiles };
}

export function placeConveyor(state: GameState, fromId: number, toId: number): ActionResult {
  const plan = planConveyor(state, fromId, toId);
  if ('error' in plan) return { ok: false, reason: plan.error };
  // shared stretches of existing belt cost nothing
  const fresh = plan.tiles.filter(([c, r]) => state.grid.occupancy[idx(state.grid, c, r)] === 0).length;
  const cost: Materials = { wood: fresh * (BALANCE.conveyor.costPerTile.wood ?? 0) };
  if (!canAfford(state, cost)) return { ok: false, reason: `Needs ${costLabel(cost)}` };
  pay(state, cost);
  const conv: Conveyor = { id: newId(state), from: fromId, to: toId, tiles: plan.tiles, movedLastDay: 0 };
  state.factory.conveyors.push(conv);
  setOccupancy(state.grid, plan.tiles.filter(([c, r]) => state.grid.occupancy[idx(state.grid, c, r)] === 0), conv.id);
  log(state, `Laid a ${plan.tiles.length}-tile conveyor.`);
  return { ok: true };
}

export function demolishAt(state: GameState, c: number, r: number): ActionResult {
  const id = state.grid.occupancy[idx(state.grid, c, r)];
  if (!id) return { ok: false, reason: 'Nothing here' };
  const conv = state.factory.conveyors.find((x) => x.id === id);
  if (conv) {
    removeConveyor(state, conv);
    return { ok: true };
  }
  const b = state.factory.buildings.find((x) => x.id === id);
  if (b) {
    if (!BUILDINGS[b.type].buildable) return { ok: false, reason: 'Cannot demolish that' };
    for (const cv of state.factory.conveyors.filter((x) => x.from === b.id || x.to === b.id)) removeConveyor(state, cv);
    setOccupancy(state.grid, buildingTiles(b), 0);
    state.factory.buildings = state.factory.buildings.filter((x) => x !== b);
    refund(state, BUILDINGS[b.type].cost, 0.5);
    for (const it of ITEM_IDS) state.stock[it] += Math.floor((b.inBuf[it] ?? 0) + (b.outBuf[it] ?? 0));
    log(state, `Demolished the ${BUILDINGS[b.type].name}.`);
    return { ok: true };
  }
  return { ok: false, reason: 'Use the machine panel to dismantle machines' };
}

function removeConveyor(state: GameState, conv: Conveyor): void {
  setOccupancy(state.grid, conv.tiles.filter(([c, r]) => state.grid.occupancy[idx(state.grid, c, r)] === conv.id), 0);
  state.factory.conveyors = state.factory.conveyors.filter((x) => x !== conv);
  // shared tiles stay claimed by the belts that still use them
  for (const other of state.factory.conveyors) {
    setOccupancy(state.grid, other.tiles.filter(([c, r]) => state.grid.occupancy[idx(state.grid, c, r)] === 0), other.id);
  }
}

/** Daily factory tick: Fighters staff buildings, recipes run, conveyors move goods. */
export function factorySystem(state: GameState): void {
  const mult = laborMultiplier(state);
  let laborLeft = state.population.assign.labor;
  for (const b of state.factory.buildings) {
    const def = BUILDINGS[b.type];
    b.producedLastDay = {};
    if (!def.recipe) continue;
    if (b.paused) {
      b.staffing = 0;
      continue;
    }
    const take = Math.min(def.workers, laborLeft);
    laborLeft -= take;
    b.staffing = def.workers > 0 ? take / def.workers : 1;
    b.cycleCarry += def.recipe.cyclesPerDay * b.staffing * (def.workers > 0 ? mult : 1) * buildingSpeed(state, b.type);
    const yieldMult = outputBonus(state, b.type);
    while (b.cycleCarry >= 1) {
      const ins = Object.entries(def.recipe.inputs) as [ItemId, number][];
      if (!ins.every(([k, v]) => (b.inBuf[k] ?? 0) >= v)) {
        b.cycleCarry = Math.min(b.cycleCarry, 1); // idle: don't bank cycles
        break;
      }
      for (const [k, v] of ins) b.inBuf[k] = (b.inBuf[k] ?? 0) - v;
      for (const [k, v] of Object.entries(def.recipe.outputs) as [ItemId, number][]) {
        const n = v * yieldMult;
        b.outBuf[k] = (b.outBuf[k] ?? 0) + n;
        b.producedLastDay[k] = Math.round(((b.producedLastDay[k] ?? 0) + n) * 10) / 10;
      }
      b.cycleCarry -= 1;
    }
  }
  conveyorSystem(state);
}

/** Research speed-ups per building type (cycles per day). */
export function buildingSpeed(state: GameState, type: BuildingId): number {
  const done = state.research.completed;
  if ((type === 'smelter' || type === 'blast_furnace') && done.includes('smelting2')) return 1.5;
  return 1;
}

/** Research yield bonuses per building type (output per cycle). */
export function outputBonus(state: GameState, type: BuildingId): number {
  if ((type === 'mine' || type === 'drill') && state.research.completed.includes('deep_seams')) return 1.4;
  return 1;
}

export function countBuildings(state: GameState, type: BuildingId): number {
  return state.factory.buildings.filter((b) => b.type === type).length;
}

/** Share of yesterday's raw output (all items) that came from automated buildings. */
export function automationShare(state: GameState): number {
  let auto = 0;
  let total = 0;
  for (const b of state.factory.buildings) {
    const def = BUILDINGS[b.type];
    if (def.tier !== 'manual' && def.tier !== 'automated') continue;
    const n = Object.values(b.producedLastDay).reduce((a, v) => a + (v ?? 0), 0);
    total += n;
    if (def.tier === 'automated') auto += n;
  }
  return total > 0 ? auto / total : 0;
}

/** Fighters the factory would need to staff every manual building fully. */
export function laborDemand(state: GameState): number {
  return state.factory.buildings.reduce((n, b) => n + (b.paused ? 0 : BUILDINGS[b.type].workers), 0);
}

export function togglePause(state: GameState, buildingId: number): void {
  const b = state.factory.buildings.find((x) => x.id === buildingId);
  if (!b || !BUILDINGS[b.type].recipe) return;
  b.paused = !b.paused;
  log(state, `${BUILDINGS[b.type].name} ${b.paused ? 'stopped: its workers go back to the pool' : 'restarted'}.`);
}

export function conveyorSystem(state: GameState): void {
  const byId = new Map(state.factory.buildings.map((b) => [b.id, b]));
  for (const conv of state.factory.conveyors) {
    conv.movedLastDay = 0;
    const from = byId.get(conv.from);
    const to = byId.get(conv.to);
    if (!from || !to) continue;
    let cap = BALANCE.conveyor.throughputPerDay;
    const toRecipe = BUILDINGS[to.type].recipe;
    const wants = (item: ItemId) => to.type === 'depot' || (toRecipe && item in toRecipe.inputs);
    const destCap = (item: ItemId) => {
      if (to.type === 'depot') return Infinity;
      const need = (toRecipe!.inputs[item] ?? 0) * toRecipe!.cyclesPerDay * 2;
      return Math.max(0, need - (to.inBuf[item] ?? 0));
    };
    const source: Partial<Record<ItemId, number>> = from.type === 'depot' ? state.stock : from.outBuf;
    for (const item of ITEM_IDS) {
      if (cap <= 0) break;
      if (!wants(item)) continue;
      const avail = Math.floor(source[item] ?? 0) - (from.type === 'depot' ? BALANCE.conveyor.depotReserve : 0);
      const n = Math.min(avail, cap, destCap(item));
      if (n <= 0) continue;
      source[item] = (source[item] ?? 0) - n;
      if (to.type === 'depot') state.stock[item] += n;
      else to.inBuf[item] = (to.inBuf[item] ?? 0) + n;
      cap -= n;
      conv.movedLastDay += n;
    }
  }
}

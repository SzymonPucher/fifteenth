import { BALANCE } from '../../data/balance';
import { BLOCKADES, blockadeMaxHp } from '../../data/blockades';
import { COMPONENT_BY_ID } from '../../data/components';
import type { ItemId, Materials } from '../../data/items';
import { computeBlueprintStats } from '../blueprint';
import { dateLabel } from '../calendar';
import { idx, isPlot, setOccupancy, terrainAt } from '../grid';
import { hasRelic, log, newId } from '../state';
import { Terrain, type BlueprintCell, type DeployedMachine, type GameState, type ProductionOrder, type ScheduleItem, type Vec2 } from '../types';
import { assemblyMultiplier, effectiveHeadcount, hungerMultiplier, laborMultiplier } from '../work';
import { canAfford, costLabel, countBuildings, pay, refund, type ActionResult } from './factory';
import { ammoTargets, convoySystem } from './munitions';
import { isComponentUnlocked, isResearched } from './research';
import { bestVehicle, maxCapacity, vehicleMultiplier } from './transport';

const ASSEMBLY_CREW = 2;

export function plotReserved(state: GameState, c: number, r: number): boolean {
  return state.productionOrders.some((o) => o.plot[0] === c && o.plot[1] === r) || state.grid.occupancy[idx(state.grid, c, r)] !== 0;
}

export function saveBlueprint(state: GameState, id: number | null, name: string, cells: BlueprintCell[]): ActionResult & { id?: number } {
  for (const cell of cells) {
    if (!isComponentUnlocked(state, cell.component) && !(state.componentInventory[cell.component] > 0)) {
      return { ok: false, reason: `${COMPONENT_BY_ID[cell.component]?.name ?? cell.component} is not unlocked` };
    }
  }
  const stats = computeBlueprintStats(cells);
  const existing = id != null ? state.blueprints.find((b) => b.id === id) : undefined;
  if (existing) {
    existing.name = name || existing.name;
    existing.cells = cells.map((c) => ({ ...c }));
    existing.stats = stats;
    existing.version += 1;
    return { ok: true, id: existing.id };
  }
  const bp = { id: newId(state), name: name || `Design ${state.blueprints.length + 1}`, version: 1, cells: cells.map((c) => ({ ...c })), stats };
  state.blueprints.push(bp);
  log(state, `Engineers drew up a new blueprint: ${bp.name}.`);
  return { ok: true, id: bp.id };
}

export function deleteBlueprint(state: GameState, id: number): ActionResult {
  if (state.productionOrders.some((o) => o.blueprintId === id)) return { ok: false, reason: 'Blueprint has open orders' };
  state.blueprints = state.blueprints.filter((b) => b.id !== id);
  return { ok: true };
}

/** Bill of materials after spending matching salvaged components from inventory. */
export function effectiveBom(state: GameState, cells: { component: string }[]): { bom: Materials; salvaged: string[] } {
  const inv = { ...state.componentInventory };
  const bom: Partial<Record<ItemId, number>> = {};
  const salvaged: string[] = [];
  for (const cell of cells) {
    if ((inv[cell.component] ?? 0) > 0) {
      inv[cell.component] -= 1;
      salvaged.push(cell.component);
      continue;
    }
    for (const [k, v] of Object.entries(COMPONENT_BY_ID[cell.component].cost) as [ItemId, number][]) bom[k] = (bom[k] ?? 0) + v;
  }
  return { bom, salvaged };
}

function orderCost(state: GameState, o: ProductionOrder): { bom: Materials; salvaged: string[] } {
  if (o.kind === 'blockade') return { bom: BLOCKADES[o.blockade!].cost, salvaged: [] };
  return effectiveBom(state, o.cells);
}

export function createOrder(state: GameState, blueprintId: number, plot: Vec2): ActionResult {
  const bp = state.blueprints.find((b) => b.id === blueprintId);
  if (!bp) return { ok: false, reason: 'Unknown blueprint' };
  if (!bp.stats.valid) return { ok: false, reason: 'Blueprint is not valid yet' };
  if (!isPlot(state.grid, plot[0], plot[1])) return { ok: false, reason: 'Machines go on build plots beside the path' };
  if (plotReserved(state, plot[0], plot[1])) return { ok: false, reason: 'Plot already taken' };
  const order: ProductionOrder = {
    id: newId(state),
    kind: 'machine',
    blueprintId: bp.id,
    blueprintVersion: bp.version,
    name: bp.name,
    plot,
    stage: 'materials',
    remaining: 0,
    assemblyDays: bp.stats.assemblyDays,
    transportWork: bp.stats.transportWork,
    fabricateWork: bp.stats.fabricateWork,
    stats: structuredClone(bp.stats),
    cells: bp.cells.map((c) => ({ ...c })),
    createdOn: dateLabel(state.calendar),
    salvagedUsed: [],
  };
  state.productionOrders.push(order);
  tryStartWork(state, order);
  log(state, `Ordered a ${bp.name} for plot ${plot[0]},${plot[1]}.`);
  return { ok: true };
}

/** Blockades sit on the road itself, away from the Wilds edge and the gate. */
export function canPlaceBlockade(state: GameState, type: string, tile: Vec2): ActionResult {
  const def = BLOCKADES[type];
  if (!def) return { ok: false, reason: 'Unknown blockade' };
  if (!isResearched(state, def.research)) return { ok: false, reason: 'Not researched' };
  if (terrainAt(state.grid, tile[0], tile[1]) !== Terrain.Path) return { ok: false, reason: 'Blockades go on the road' };
  const i = state.grid.path.findIndex(([c, r]) => c === tile[0] && r === tile[1]);
  if (i < 3 || i > state.grid.path.length - 4) return { ok: false, reason: 'Too close to the Wilds edge or the gate' };
  if (plotReserved(state, tile[0], tile[1])) return { ok: false, reason: 'Something is already there' };
  if (blockadeMaxHp(def, state.calendar.season) <= 0) return { ok: false, reason: `${def.name} cannot hold this season` };
  return { ok: true };
}

export function createBlockadeOrder(state: GameState, type: string, tile: Vec2): ActionResult {
  const can = canPlaceBlockade(state, type, tile);
  if (!can.ok) return can;
  const def = BLOCKADES[type];
  const order: ProductionOrder = {
    id: newId(state),
    kind: 'blockade',
    blockade: type,
    blueprintId: 0,
    blueprintVersion: 0,
    name: def.name,
    plot: tile,
    stage: 'materials',
    remaining: 0,
    assemblyDays: def.buildDays,
    transportWork: 0,
    fabricateWork: 0,
    stats: computeBlueprintStats([]),
    cells: [],
    createdOn: dateLabel(state.calendar),
    salvagedUsed: [],
  };
  state.productionOrders.push(order);
  tryStartWork(state, order);
  log(state, `Ordered a ${def.name} on the road at ${tile[0]},${tile[1]} (${costLabel(def.cost)}).`);
  return { ok: true };
}

export function cancelOrder(state: GameState, orderId: number): ActionResult {
  const o = state.productionOrders.find((x) => x.id === orderId);
  if (!o) return { ok: false, reason: 'No such order' };
  if (o.stage !== 'materials') refund(state, o.kind === 'blockade' ? BLOCKADES[o.blockade!].cost : o.stats.bom, 0.5);
  state.productionOrders = state.productionOrders.filter((x) => x !== o);
  return { ok: true };
}

function tryStartWork(state: GameState, order: ProductionOrder): boolean {
  if (order.stage !== 'materials') return false;
  const { bom, salvaged } = orderCost(state, order);
  if (!canAfford(state, bom)) return false;
  pay(state, bom);
  if (order.kind === 'blockade') {
    order.stage = 'assemble';
    order.remaining = order.assemblyDays;
    return true;
  }
  for (const c of salvaged) state.componentInventory[c] -= 1;
  order.salvagedUsed = salvaged;
  order.stage = 'fabricate';
  // salvaged ready parts also save workshop time
  order.remaining = Math.max(0.5, order.fabricateWork * (1 - (salvaged.length / Math.max(1, order.cells.length)) * 0.5));
  return true;
}

function deploy(state: GameState, order: ProductionOrder): void {
  order.stage = 'done';
  if (order.kind === 'blockade') {
    const def = BLOCKADES[order.blockade!];
    const hp = blockadeHp(state, def.id);
    const b = { id: newId(state), type: def.id, tile: order.plot, hp, maxHp: hp, serviceRemaining: 0, servicePaid: true };
    state.blockades.push(b);
    setOccupancy(state.grid, [order.plot], b.id);
    log(state, `${def.name} raised across the road at ${order.plot[0]},${order.plot[1]}.`, 'good');
    return;
  }
  const m: DeployedMachine = {
    id: newId(state),
    blueprintId: order.blueprintId,
    name: order.name,
    origin: order.plot,
    z: order.stats.elevation,
    condition: 100,
    stats: order.stats,
    serviceRemaining: 0,
    servicePaid: true,
    battles: 0,
  };
  state.machines.push(m);
  setOccupancy(state.grid, [order.plot], m.id);
  log(state, `${order.name} assembled and battle-ready on plot ${order.plot[0]},${order.plot[1]}.`, 'good');
}

export function dismantleMachine(state: GameState, machineId: number): ActionResult {
  const m = state.machines.find((x) => x.id === machineId);
  if (m) {
    setOccupancy(state.grid, [m.origin], 0);
    state.machines = state.machines.filter((x) => x !== m);
    refund(state, m.stats.bom, 0.4);
    log(state, `Dismantled ${m.name}; some parts recovered.`);
    return { ok: true };
  }
  const b = state.blockades.find((x) => x.id === machineId);
  if (b) {
    setOccupancy(state.grid, [b.tile], 0);
    state.blockades = state.blockades.filter((x) => x !== b);
    refund(state, BLOCKADES[b.type].cost, 0.3);
    log(state, `Cleared the ${BLOCKADES[b.type].name} from the road.`);
    return { ok: true };
  }
  return { ok: false, reason: 'Nothing to dismantle' };
}

/** Engineers in the workshop fabricate; field engineers haul, assemble and service. */
export function ordersSystem(state: GameState): void {
  const day = state.calendar.day;
  const mult = laborMultiplier(state);
  const a = state.population.assign;

  for (const o of state.productionOrders) if (o.stage === 'materials') tryStartWork(state, o);

  // Workshop: work flows to the oldest order first. Assembly Halls add fixed capacity.
  let shop = workshopRate(state);
  for (const o of state.productionOrders) {
    if (shop <= 0) break;
    if (o.stage !== 'fabricate') continue;
    const used = Math.min(shop, o.remaining);
    o.remaining = round(o.remaining - used);
    shop -= used;
    if (o.remaining <= 0) {
      o.stage = 'transport';
      o.remaining = o.transportWork;
      log(state, `${o.name} fabricated; ready to haul to the front.`);
    }
  }

  // Field crew: assembly first (needs a fixed crew), then hauling, then service. Nobody works the field on the 15th.
  if (day === BALANCE.schedule.battleDay) return finish(state);
  let crew = a.field;
  const asm = assemblyMultiplier(state);
  for (const o of state.productionOrders) {
    if (crew <= 0) break;
    if (o.stage !== 'assemble') continue;
    const c = Math.min(ASSEMBLY_CREW, crew);
    crew -= c;
    o.remaining = round(o.remaining - (c / ASSEMBLY_CREW) * asm);
    if (o.remaining <= 0) deploy(state, o);
  }
  // Hauling: each order needs a vehicle able to carry it; gear decides the season penalty.
  const haulCap = effectiveHeadcount(crew) * hungerMultiplier(state);
  let haul = haulCap;
  const busy = new Set<number>();
  for (const o of state.productionOrders) {
    if (haul <= 0) break;
    if (o.stage !== 'transport') continue;
    const v = bestVehicle(state, o.stats.weight, busy);
    if (!v) continue;
    busy.add(v.id);
    const vm = vehicleMultiplier(state, v);
    const spend = Math.min(haul, o.remaining / vm);
    o.remaining = round(o.remaining - spend * vm);
    haul -= spend;
    if (o.remaining <= 0) {
      o.stage = 'assemble';
      o.remaining = o.assemblyDays;
      log(state, `${o.name} delivered to plot ${o.plot[0]},${o.plot[1]}.`);
    }
  }
  // Munition convoys to the front, then service with whatever crew time is left.
  haul -= convoySystem(state, haul);
  let svc = haulCap > 0 ? effectiveHeadcount(crew) * (Math.max(0, haul) / haulCap) * mult : 0;
  for (const m of state.machines) {
    if (svc <= 0) break;
    if (m.serviceRemaining <= 0) continue;
    if (!m.servicePaid) {
      const iron = serviceIron(state, m.stats.serviceIron);
      if (state.stock.iron < iron) continue;
      state.stock.iron -= iron;
      m.servicePaid = true;
    }
    const used = Math.min(svc, m.serviceRemaining);
    svc -= used;
    m.serviceRemaining = round(m.serviceRemaining - used);
    if (m.serviceRemaining <= 0) {
      m.condition = 100;
      log(state, `${m.name} serviced and back to full condition.`, 'good');
    }
  }
  for (const b of state.blockades) {
    if (svc <= 0) break;
    if (b.serviceRemaining <= 0) continue;
    if (!b.servicePaid) {
      const wood = repairWood(b.type, b.hp, b.maxHp);
      if (state.stock.wood < wood) continue;
      state.stock.wood -= wood;
      b.servicePaid = true;
    }
    const used = Math.min(svc, b.serviceRemaining);
    svc -= used;
    b.serviceRemaining = round(b.serviceRemaining - used);
    if (b.serviceRemaining <= 0) {
      b.hp = b.maxHp;
      log(state, `${BLOCKADES[b.type].name} repaired.`, 'good');
    }
  }
  finish(state);
}

/** Engineer-days of fabrication per day: workshop crew plus Assembly Halls. */
export function workshopRate(state: GameState): number {
  const halls = Math.min(BALANCE.factory.maxAssemblyHalls, countBuildings(state, 'assembly_hall'));
  return (effectiveHeadcount(state.population.assign.workshop) + halls * BALANCE.factory.assemblyHallEngineers) * laborMultiplier(state);
}

export function serviceIron(state: GameState, base: number): number {
  return countBuildings(state, 'welding_shop') > 0 ? Math.ceil(base * BALANCE.factory.weldingIron) : base;
}

export function serviceWorkFactor(state: GameState): number {
  return countBuildings(state, 'welding_shop') > 0 ? BALANCE.factory.weldingWork : 1;
}

/** A blockade's max HP for this town: season, Fortified Barricades, Wyrm Scale. */
export function blockadeHp(state: GameState, type: string): number {
  let f = 1;
  if (state.research.completed.includes('fortify')) f += 0.3;
  if (hasRelic(state, 'wyrm_scale')) f += 0.4;
  return Math.round(blockadeMaxHp(BLOCKADES[type], state.calendar.season) * f);
}

function finish(state: GameState): void {
  state.productionOrders = state.productionOrders.filter((o) => o.stage !== 'done');
}

export function repairWood(type: string, hp: number, maxHp: number): number {
  return Math.ceil((BLOCKADES[type].cost.wood ?? 0) * (1 - hp / Math.max(1, maxHp)) * 0.6);
}

/** Scheduler: projects each order's ready day against the day-14 deadline. */
export function scheduleSystem(state: GameState): void {
  const day = state.calendar.day;
  const a = state.population.assign;
  const shopRate = workshopRate(state);
  const asm = assemblyMultiplier(state);
  const ready = BALANCE.schedule.readyByDay;
  const items: ScheduleItem[] = [];
  const warnings: string[] = [];
  let shopQueue = 0;
  let haulQueue = 0;
  const cap = maxCapacity(state);
  for (const o of state.productionOrders) {
    let t = day - 1; // projected end-of-day when the current work completes
    let note = '';
    let blocked = false;
    if (o.stage === 'materials') {
      blocked = true;
      const need = orderCost(state, o).bom;
      const miss = (Object.entries(need) as [ItemId, number][]).filter(([k, v]) => state.stock[k] < v).map(([k, v]) => `${v - Math.floor(state.stock[k])} ${k}`);
      note = `Waiting for materials: ${miss.join(', ')}`;
    }
    if (o.kind === 'machine') {
      const fab = o.stage === 'materials' ? o.fabricateWork : o.stage === 'fabricate' ? o.remaining : 0;
      shopQueue += fab;
      if (fab > 0) t += shopRate > 0 ? Math.ceil(shopQueue / shopRate) : 99;
      const haul = o.stage === 'transport' ? o.remaining : ['materials', 'fabricate'].includes(o.stage) ? o.transportWork : 0;
      if (haul > 0) {
        const v = bestVehicle(state, o.stats.weight);
        if (!v) {
          blocked = true;
          note = `No vehicle can haul weight ${o.stats.weight} (largest carries ${cap}). Build a bigger one in Logistics.`;
          t += 99;
        } else {
          haulQueue += haul / vehicleMultiplier(state, v);
          const rate = effectiveHeadcount(Math.max(0, a.field - ASSEMBLY_CREW)) * hungerMultiplier(state) || effectiveHeadcount(a.field) * 0.5;
          t += rate > 0 ? Math.ceil(haulQueue / rate) : 99;
        }
      }
    }
    const asmLeft = o.stage === 'assemble' ? o.remaining : o.assemblyDays;
    const transportDeadline = ready - o.assemblyDays;
    const transportDoneBy = t;
    const asmRate = Math.min(1, a.field / ASSEMBLY_CREW) * asm;
    t += asmRate > 0 ? Math.ceil(asmLeft / asmRate) : 99;
    let status: ScheduleItem['status'];
    if (blocked) status = 'blocked';
    else if (day > BALANCE.schedule.battleDay) status = t < 99 ? 'on-track' : 'late';
    else if (t <= ready - 1) status = 'on-track';
    else if (t <= ready) status = 'at-risk';
    else status = 'late';
    if (o.kind === 'machine' && day <= ready && o.stage !== 'assemble' && transportDoneBy > transportDeadline && !blocked) {
      note = note || `Haul must finish by day ${transportDeadline} (assembly takes ${o.assemblyDays}d)`;
    }
    if (day <= BALANCE.schedule.battleDay && status === 'late') warnings.push(`${o.name} will NOT be ready for the 15th.`);
    if (day <= BALANCE.schedule.battleDay && status === 'blocked') warnings.push(`${o.name}: ${note}`);
    items.push({ orderId: o.id, name: o.name, stage: o.stage, transportDeadline, projectedReadyDay: Math.min(t, 99), status, note });
  }
  if (state.food.producedLastDay < state.food.consumedLastDay && state.food.stock < (state.food.consumedLastDay - state.food.producedLastDay) * 6) {
    warnings.push('Food will run out within days: move Fighters back to the fields.');
  }
  if (day <= BALANCE.schedule.battleDay && state.machines.length > 0) {
    const target = ammoTargets(state);
    if (state.front.ammo < target.ammo * 0.6) warnings.push(`Low bolts at the front: ${Math.floor(state.front.ammo)} of ~${target.ammo} the machines want (Haul tab).`);
    if (target.shells > 0 && state.front.shells < target.shells * 0.6) warnings.push(`Low shells at the front: ${Math.floor(state.front.shells)} of ~${target.shells}.`);
  }
  const unserviced = state.machines.filter((m) => m.serviceRemaining > 0).length + state.blockades.filter((b) => b.serviceRemaining > 0).length;
  if (unserviced > 0) warnings.push(`${unserviced} machine(s)/blockade(s) still need service.`);
  state.schedule = { items, warnings };
}

function round(n: number): number {
  return Math.round(n * 1000) / 1000;
}

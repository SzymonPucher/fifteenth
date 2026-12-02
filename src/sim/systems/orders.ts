import { BALANCE } from '../../data/balance';
import { COMPONENT_BY_ID } from '../../data/components';
import type { ItemId, Materials } from '../../data/items';
import { computeBlueprintStats } from '../blueprint';
import { dateLabel } from '../calendar';
import { idx, isPlot, setOccupancy } from '../grid';
import { log, newId } from '../state';
import type { BlueprintCell, DeployedMachine, GameState, ProductionOrder, ScheduleItem, Vec2 } from '../types';
import { effectiveHeadcount, laborMultiplier, transportMultiplier } from '../work';
import { canAfford, pay, refund, type ActionResult } from './factory';
import { isComponentUnlocked } from './research';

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

export function createOrder(state: GameState, blueprintId: number, plot: Vec2): ActionResult {
  const bp = state.blueprints.find((b) => b.id === blueprintId);
  if (!bp) return { ok: false, reason: 'Unknown blueprint' };
  if (!bp.stats.valid) return { ok: false, reason: 'Blueprint is not valid yet' };
  if (!isPlot(state.grid, plot[0], plot[1])) return { ok: false, reason: 'Machines go on build plots beside the path' };
  if (plotReserved(state, plot[0], plot[1])) return { ok: false, reason: 'Plot already taken' };
  const order: ProductionOrder = {
    id: newId(state),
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
  tryStartFabrication(state, order);
  log(state, `Ordered a ${bp.name} for plot ${plot[0]},${plot[1]}.`);
  return { ok: true };
}

export function cancelOrder(state: GameState, orderId: number): ActionResult {
  const o = state.productionOrders.find((x) => x.id === orderId);
  if (!o) return { ok: false, reason: 'No such order' };
  if (o.stage !== 'materials') {
    refund(state, o.stats.bom, 0.5);
  }
  state.productionOrders = state.productionOrders.filter((x) => x !== o);
  return { ok: true };
}

function tryStartFabrication(state: GameState, order: ProductionOrder): boolean {
  if (order.stage !== 'materials') return false;
  const { bom, salvaged } = effectiveBom(state, order.cells);
  if (!canAfford(state, bom)) return false;
  pay(state, bom);
  for (const c of salvaged) state.componentInventory[c] -= 1;
  order.salvagedUsed = salvaged;
  order.stage = 'fabricate';
  // salvaged ready parts also save workshop time
  order.remaining = Math.max(0.5, order.fabricateWork * (1 - salvaged.length / Math.max(1, order.cells.length) * 0.5));
  return true;
}

function deploy(state: GameState, order: ProductionOrder): void {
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
  order.stage = 'done';
  log(state, `${order.name} assembled and battle-ready on plot ${order.plot[0]},${order.plot[1]}.`, 'good');
}

export function dismantleMachine(state: GameState, machineId: number): ActionResult {
  const m = state.machines.find((x) => x.id === machineId);
  if (!m) return { ok: false, reason: 'No such machine' };
  setOccupancy(state.grid, [m.origin], 0);
  state.machines = state.machines.filter((x) => x !== m);
  refund(state, m.stats.bom, 0.4);
  log(state, `Dismantled ${m.name}; some parts recovered.`);
  return { ok: true };
}

/** Engineers in the workshop fabricate; field engineers haul, assemble and service. */
export function ordersSystem(state: GameState): void {
  const day = state.calendar.day;
  const mult = laborMultiplier(state);
  const a = state.population.assign;

  for (const o of state.productionOrders) if (o.stage === 'materials') tryStartFabrication(state, o);

  // Workshop: work flows to the oldest order first.
  let shop = effectiveHeadcount(a.workshop) * mult;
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

  // Field crew: assembly first (needs a fixed crew), then hauling, then service.
  // No field work on the battle day itself.
  let crew = day === BALANCE.schedule.battleDay ? 0 : a.field;
  if (day < BALANCE.schedule.battleDay || day > BALANCE.schedule.battleDay) {
    for (const o of state.productionOrders) {
      if (crew <= 0) break;
      if (o.stage !== 'assemble') continue;
      const c = Math.min(ASSEMBLY_CREW, crew);
      crew -= c;
      o.remaining = round(o.remaining - (c / ASSEMBLY_CREW) * mult);
      if (o.remaining <= 0) deploy(state, o);
    }
    const haulCap = effectiveHeadcount(crew) * transportMultiplier(state);
    let haul = haulCap;
    for (const o of state.productionOrders) {
      if (haul <= 0) break;
      if (o.stage !== 'transport') continue;
      const used = Math.min(haul, o.remaining);
      o.remaining = round(o.remaining - used);
      haul -= used;
      if (o.remaining <= 0) {
        o.stage = 'assemble';
        o.remaining = o.assemblyDays;
        log(state, `${o.name} delivered to plot ${o.plot[0]},${o.plot[1]}.`);
      }
    }
    // Service the machines that fought.
    let svc = haulCap > 0 ? effectiveHeadcount(crew) * (haul / haulCap) * mult : 0;
    for (const m of state.machines) {
      if (svc <= 0) break;
      if (m.serviceRemaining <= 0) continue;
      if (!m.servicePaid) {
        const iron = m.stats.serviceIron;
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
  }
  state.productionOrders = state.productionOrders.filter((o) => o.stage !== 'done');
}

/** Scheduler: projects each order's ready day against the day-14 deadline. */
export function scheduleSystem(state: GameState): void {
  const day = state.calendar.day;
  const a = state.population.assign;
  const mult = laborMultiplier(state);
  const shopRate = effectiveHeadcount(a.workshop) * mult;
  const fieldRate = effectiveHeadcount(a.field) * transportMultiplier(state);
  const ready = BALANCE.schedule.readyByDay;
  const items: ScheduleItem[] = [];
  const warnings: string[] = [];
  let shopQueue = 0;
  let haulQueue = 0;
  for (const o of state.productionOrders) {
    let t = day - 1; // projected day the current work completes (end of day)
    let note = '';
    let blocked = false;
    if (o.stage === 'materials') {
      blocked = true;
      const need = effectiveBom(state, o.cells).bom;
      const miss = (Object.entries(need) as [ItemId, number][]).filter(([k, v]) => state.stock[k] < v).map(([k, v]) => `${v - Math.floor(state.stock[k])} ${k}`);
      note = `Waiting for materials: ${miss.join(', ')}`;
    }
    const fab = o.stage === 'materials' ? o.fabricateWork : o.stage === 'fabricate' ? o.remaining : 0;
    shopQueue += fab;
    if (fab > 0) t += shopRate > 0 ? Math.ceil(shopQueue / shopRate) : 99;
    const haul = o.stage === 'transport' ? o.remaining : ['materials', 'fabricate'].includes(o.stage) ? o.transportWork : 0;
    haulQueue += haul;
    if (haul > 0) t += fieldRate > 0 ? Math.ceil(haulQueue / fieldRate) : 99;
    const asm = o.stage === 'assemble' ? o.remaining : o.assemblyDays;
    const transportDeadline = ready - o.assemblyDays;
    const transportDoneBy = t;
    t += Math.ceil(asm / Math.max(0.01, a.field >= 2 ? mult : (a.field / 2) * mult));
    let status: ScheduleItem['status'];
    if (blocked) status = 'blocked';
    else if (day > BALANCE.schedule.battleDay) status = t <= 99 ? 'on-track' : 'late';
    else if (t <= ready - 1) status = 'on-track';
    else if (t <= ready) status = 'at-risk';
    else status = 'late';
    if (day <= ready && o.stage !== 'assemble' && transportDoneBy > transportDeadline && !blocked) {
      note = note || `Haul must finish by day ${transportDeadline} (assembly takes ${o.assemblyDays}d)`;
    }
    if (day <= BALANCE.schedule.battleDay && status === 'late') warnings.push(`${o.name} will NOT be ready for the 15th.`);
    if (day <= BALANCE.schedule.battleDay && status === 'blocked') warnings.push(`${o.name} is waiting for materials.`);
    items.push({ orderId: o.id, name: o.name, stage: o.stage, transportDeadline, projectedReadyDay: Math.min(t, 99), status, note });
  }
  if (state.food.producedLastDay < state.food.consumedLastDay && state.food.stock < (state.food.consumedLastDay - state.food.producedLastDay) * 4) {
    warnings.push('Food will run out within days: move Fighters back to the fields.');
  }
  const ammoNeed = state.machines.reduce((s, m) => s + m.stats.ammoPerMinute, 0) * 1.2;
  if (day <= BALANCE.schedule.battleDay && state.machines.length > 0 && state.stock.ammo < ammoNeed) {
    warnings.push(`Low ammunition: ${Math.floor(state.stock.ammo)} in the depot, machines could fire ~${Math.ceil(ammoNeed)}.`);
  }
  const unserviced = state.machines.filter((m) => m.serviceRemaining > 0).length;
  if (unserviced > 0) warnings.push(`${unserviced} machine(s) still need service.`);
  state.schedule = { items, warnings };
}

function round(n: number): number {
  return Math.round(n * 1000) / 1000;
}

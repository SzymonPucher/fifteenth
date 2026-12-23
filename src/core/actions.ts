// Player actions: plain objects, validated and applied one at a time.
// Replaying the same seed and action log reproduces the run.
import { dateOf, MONTH_NAMES, nextWaveDay } from './calendar';
import { balance, facilityDef, itemDef, machineDef } from './content';
import { createBattle } from './battle';
import { applySpeedup, contractPrice, itemBuyPrice, itemSellPrice, machineUnlocked, orderPrice, shopPrice, transferCost, transferDays } from './economy';
import { applyEventOption, rollEvent } from './events';
import { processDay, stepBattles } from './flow';
import { checkPlacement } from './placement';
import { rand } from './rng';
import { fail, findMachine, isBlocker, log, OK, uid, type Game, type Result } from './state';
import { machineStats } from './stats';
import type { FacilityState, ItemInstance, Machine, Slot } from './types';
import { planWave } from './waves';

export type Action =
  | { type: 'advance'; days?: number }
  | { type: 'advanceToDelivery' }
  | { type: 'advanceToWave' }
  | { type: 'tick'; n: number }
  | { type: 'finishBattle' }
  | { type: 'order'; shop: number; machine: string; facility: string }
  | { type: 'cancelOrder'; shop: number; order: number }
  | { type: 'place'; facility: string; machine: number; x: number; y: number }
  | { type: 'unplace'; facility: string; machine: number }
  | { type: 'sellMachine'; facility: string; machine: number }
  | { type: 'equip'; facility: string; machine: number; item: number }
  | { type: 'unequip'; facility: string; machine: number; slot: Slot }
  | { type: 'setRelic'; facility: string; place: number; item: number }
  | { type: 'takeRelic'; facility: string; place: number }
  | { type: 'sellItem'; item: number }
  | { type: 'buyItem'; index: number }
  | { type: 'buyContract'; facility: string }
  | { type: 'buyShop' }
  | { type: 'transfer'; from: string; machine: number; to: string }
  | { type: 'chooseEvent'; option: number };

export function dispatch(g: Game, a: Action): Result {
  const r = apply(g, a);
  if (r.ok) {
    // Compress consecutive ticks in the log.
    const last = g.actions[g.actions.length - 1];
    if (a.type === 'tick' && last && last.type === 'tick') last.n += a.n;
    else g.actions.push(a.type === 'tick' ? { ...a } : a);
  }
  return r;
}

type ActionOf<T extends Action['type']> = Extract<Action, { type: T }>;
type Handler<T extends Action['type']> = (g: Game, a: ActionOf<T>) => Result;

function apply(g: Game, a: Action): Result {
  if (g.phase === 'gameover') return fail('The run is over');
  return (HANDLERS[a.type] as Handler<typeof a.type>)(g, a);
}

// ---------- Guards ----------

/** Time can only move between waves and with no event waiting. */
function timeBlocked(g: Game): Result | null {
  if (g.phase !== 'planning') return fail('A wave is in progress');
  if (g.pendingEvent) return fail('Answer the event first');
  return null;
}

function duringWave(g: Game): Result | null {
  return g.phase === 'planning' ? fail('No wave in progress') : null;
}

function betweenWaves(g: Game): Result | null {
  return g.phase === 'planning' ? null : fail('Not during a wave');
}

const queuedOrders = (g: Game): number => g.shops.reduce((n, s) => n + s.queue.length, 0);

/** Advance day by day until a wave starts, an event pops up, or `stop` says so. */
function advanceUntil(g: Game, maxDays: number, stop: () => boolean = () => false): void {
  g.outcome = null;
  for (let i = 0; i < maxDays; i++) {
    const onTheRoad = g.transits.length;
    if (processDay(g) || g.pendingEvent || stop() || g.transits.length < onTheRoad) break;
  }
}

// ---------- Handlers ----------

const HANDLERS: { [K in Action['type']]: Handler<K> } = {
  advance(g, a) {
    const blocked = timeBlocked(g);
    if (blocked) return blocked;
    advanceUntil(g, Math.max(1, a.days ?? 1));
    return OK;
  },

  advanceToDelivery(g) {
    const blocked = timeBlocked(g);
    if (blocked) return blocked;
    const before = queuedOrders(g);
    if (before === 0 && !g.transits.length) return fail('Nothing is on the way');
    advanceUntil(g, 40, () => queuedOrders(g) < before);
    return OK;
  },

  advanceToWave(g) {
    const blocked = timeBlocked(g);
    if (blocked) return blocked;
    advanceUntil(g, 40);
    return OK;
  },

  tick(g, a) {
    const blocked = duringWave(g);
    if (blocked) return blocked;
    stepBattles(g, a.n);
    return OK;
  },

  finishBattle(g) {
    const blocked = duringWave(g);
    if (blocked) return blocked;
    stepBattles(g, 1_000_000);
    return OK;
  },

  order(g, a) {
    const shop = g.shops[a.shop];
    if (!shop) return fail('No such shop');
    const fs = g.facilities[a.facility];
    if (!fs || !fs.owned || !fs.alive) return fail('Not your facility');
    if (!machineUnlocked(g, a.machine)) return fail('Not available yet');
    const price = orderPrice(g, a.machine, a.facility);
    if (g.gold < price) return fail('Not enough gold');
    g.gold -= price;
    shop.queue.push({ uid: uid(g), defId: a.machine, facilityId: a.facility, paid: price });
    if (shop.queue.length === 1) applySpeedup(g, shop, a.facility);
    g.stats.machinesOrdered++;
    return OK;
  },

  cancelOrder(g, a) {
    const shop = g.shops[a.shop];
    if (!shop) return fail('No such shop');
    const idx = shop.queue.findIndex((o) => o.uid === a.order);
    if (idx < 0) return fail('No such order');
    const o = shop.queue[idx];
    // An order already being built only returns half.
    const started = idx === 0 && shop.progress > 0;
    const refund = Math.round(o.paid * (started ? 0.5 : balance().orderCancelRefund));
    if (idx === 0) shop.progress = 0;
    shop.queue.splice(idx, 1);
    g.gold += refund;
    return OK;
  },

  place(g, a) {
    const fs = g.facilities[a.facility];
    const m = findMachine(g, a.facility, a.machine);
    if (!fs || !m || !fs.alive) return fail('No such machine');
    if (g.phase === 'battle' && m.pos) return fail('Machines cannot move during a wave');
    const c = checkPlacement(fs, m, a.x, a.y, g.day);
    if (!c.ok) return fail(c.reason ?? 'Cannot place here');
    if (!m.pos) g.stats.machinesPlaced++;
    m.pos = { x: c.x, y: c.y };
    m.pathS = c.pathS;
    if (g.phase === 'battle') joinRunningWave(g, a.facility, m);
    return OK;
  },

  unplace(g, a) {
    const blocked = betweenWaves(g);
    if (blocked) return blocked;
    const m = findMachine(g, a.facility, a.machine);
    if (!m) return fail('No such machine');
    m.pos = null;
    m.pathS = undefined;
    return OK;
  },

  sellMachine(g, a) {
    const blocked = betweenWaves(g);
    if (blocked) return blocked;
    const fs = g.facilities[a.facility];
    const m = findMachine(g, a.facility, a.machine);
    if (!fs || !m) return fail('No such machine');
    const d = machineDef(m.defId);
    // A battered barricade sells for its remaining share.
    const hpFrac = isBlocker(d) ? Math.max(0, m.hp / Math.max(1, machineStats(m, fs, g.day).hp)) : 1;
    g.gold += Math.round(d.cost * balance().machineSellRefund * hpFrac);
    returnItems(g, m);
    fs.machines.splice(fs.machines.indexOf(m), 1);
    return OK;
  },

  equip(g, a) {
    const blocked = betweenWaves(g);
    if (blocked) return blocked;
    const m = findMachine(g, a.facility, a.machine);
    const idx = g.inventory.findIndex((i) => i.uid === a.item);
    if (!m || idx < 0) return fail('No such machine or item');
    const it = g.inventory[idx];
    const slot = itemDef(it.defId).slot;
    if (slot === 'town') return fail('A relic is set up in a settlement, not on a machine');
    const d = machineDef(m.defId);
    if (!d.slots.includes(slot)) return fail(`${d.name} has no ${slot} slot`);
    const old = m.items[slot];
    const oldMax = machineStats(m, g.facilities[a.facility], g.day).hp;
    g.inventory.splice(idx, 1);
    if (old) g.inventory.push(old);
    m.items[slot] = it;
    keepHpFraction(g, m, a.facility, oldMax);
    return OK;
  },

  unequip(g, a) {
    const blocked = betweenWaves(g);
    if (blocked) return blocked;
    const m = findMachine(g, a.facility, a.machine);
    const it = m?.items[a.slot];
    if (!m || !it) return fail('Nothing equipped there');
    const oldMax = machineStats(m, g.facilities[a.facility], g.day).hp;
    g.inventory.push(it);
    delete m.items[a.slot];
    keepHpFraction(g, m, a.facility, oldMax);
    return OK;
  },

  setRelic(g, a) {
    const blocked = betweenWaves(g);
    if (blocked) return blocked;
    const fs = g.facilities[a.facility];
    if (!fs || !fs.owned || !fs.alive) return fail('Not your facility');
    if (!(a.place in fs.relics)) return fail('No such place');
    const idx = g.inventory.findIndex((i) => i.uid === a.item);
    if (idx < 0) return fail('No such item');
    const it = g.inventory[idx];
    if (itemDef(it.defId).slot !== 'town') return fail('Only relics can be set up in a settlement');
    if (fs.relics.some((r, i) => r?.defId === it.defId && i !== a.place)) return fail('One of these already stands here');
    g.inventory.splice(idx, 1);
    changeRelic(g, fs, a.place, it);
    return OK;
  },

  takeRelic(g, a) {
    const blocked = betweenWaves(g);
    if (blocked) return blocked;
    const fs = g.facilities[a.facility];
    if (!fs?.relics[a.place]) return fail('Nothing stands there');
    changeRelic(g, fs, a.place, null);
    return OK;
  },

  sellItem(g, a) {
    const idx = g.inventory.findIndex((i) => i.uid === a.item);
    if (idx < 0) return fail('No such item');
    const price = itemSellPrice(g.inventory[idx].defId);
    g.inventory.splice(idx, 1);
    g.gold += price;
    g.stats.goldFromSales += price;
    g.stats.itemsSold++;
    return OK;
  },

  buyItem(g, a) {
    const id = g.itemShop.offer[a.index];
    if (!id) return fail('Sold out');
    const price = itemBuyPrice(g, id);
    if (g.gold < price) return fail('Not enough gold');
    g.gold -= price;
    g.itemShop.offer[a.index] = null;
    g.inventory.push({ uid: uid(g), defId: id });
    g.stats.itemsBought++;
    return OK;
  },

  buyContract(g, a) {
    const blocked = betweenWaves(g);
    if (blocked) return blocked;
    const fs = g.facilities[a.facility];
    if (!fs) return fail('No such facility');
    if (fs.owned) return fail(fs.alive ? 'Already yours' : 'That contract is gone for this run');
    const price = contractPrice(g, a.facility);
    if (g.gold < price) return fail('Not enough gold');
    g.gold -= price;
    fs.owned = true;
    fs.alive = true;
    fs.contractDay = g.day;
    g.contractDiscount = 0;
    const firstWave = nextWaveDay(g.day);
    g.nextWaves[fs.id] = planWave(g.rng, fs.id, firstWave, fs.contractDay);
    log(g, `Contract signed: ${facilityDef(a.facility).name}. Its first wave, an easy wave 1, comes on ${MONTH_NAMES[dateOf(firstWave).month]} 15th.`, 'good');
    if (rand(g.rng) < balance().expansionEventChance) rollEvent(g, 'expansion', a.facility);
    return OK;
  },

  buyShop(g) {
    const price = shopPrice(g);
    if (price === null) return fail('No more shops to open');
    if (g.gold < price) return fail('Not enough gold');
    g.gold -= price;
    const n = g.shops.length;
    const name = balance().shopNames[n] ?? `Shop ${n + 1}`;
    g.shops.push({ id: n, name, queue: [], progress: 0, closedUntil: 0 });
    log(g, `${name} now takes your orders.`, 'good');
    return OK;
  },

  transfer(g, a) {
    const blocked = betweenWaves(g);
    if (blocked) return blocked;
    const from = g.facilities[a.from];
    const to = g.facilities[a.to];
    const m = findMachine(g, a.from, a.machine);
    if (!from || !to || !m) return fail('No such machine');
    if (!to.owned || !to.alive) return fail('Not your facility');
    if (a.from === a.to) return fail('Already there');
    const cost = transferCost(m, from, to);
    if (g.gold < cost) return fail('Not enough gold');
    g.gold -= cost;
    from.machines.splice(from.machines.indexOf(m), 1);
    if (m.pos) m.spots = { ...m.spots, [from.id]: m.pos };
    m.pos = null;
    m.pathS = undefined;
    g.transits.push({ machine: m, to: a.to, arriveDay: g.day + transferDays(from, to) });
    return OK;
  },

  chooseEvent(g, a) {
    if (!g.pendingEvent) return fail('No event');
    return applyEventOption(g, a.option);
  },
};

// ---------- Helpers ----------

/** A machine deployed from the depot mid-wave joins the fight at once. */
function joinRunningWave(g: Game, facility: string, m: Machine): void {
  const bt = g.battles[facility];
  if (!bt || bt.done) return;
  const fresh = createBattle(g.rng, facility, g.day, bt.plan, [m], { recordFx: bt.recordFx, site: g.facilities[facility], wavesHeld: bt.wavesHeld });
  bt.machines.push(...fresh.machines);
}

/** Put a relic in one of a settlement's places (or clear it). Barricades keep the share of HP they had. */
function changeRelic(g: Game, fs: FacilityState, place: number, it: ItemInstance | null): void {
  const old = fs.relics[place];
  const maxes = fs.machines.map((m) => machineStats(m, fs, g.day).hp);
  if (old) g.inventory.push(old);
  fs.relics[place] = it;
  fs.machines.forEach((m, i) => keepHpFraction(g, m, fs.id, maxes[i]));
}

function returnItems(g: Game, m: Machine): void {
  for (const it of Object.values(m.items)) if (it) g.inventory.push(it);
}

function keepHpFraction(g: Game, m: Machine, facility: string, oldMax: number): void {
  const newMax = machineStats(m, g.facilities[facility], g.day).hp;
  const d = machineDef(m.defId);
  if (isBlocker(d)) m.hp = Math.round((m.hp / Math.max(1, oldMax)) * newMax);
  else m.hp = newMax;
}

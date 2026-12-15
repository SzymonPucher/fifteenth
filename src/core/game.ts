// The game reducer: new runs, player actions, the day loop, waves and scoring.
// Every player action is a plain object. Replaying the same seed and action log reproduces the run.
import { dateOf, dayIndexOf, formatDate, monthIndex, MONTH_NAMES, WAVE_DAY } from './calendar';
import { balance, content, facilityDef, itemDef, machineDef } from './content';
import { createBattle, stepBattle } from './battle';
import { checkPlacement } from './placement';
import { makeRng, rand, weightedPick } from './rng';
import { seasonEffects } from './season';
import { machineStats, sumItemStats } from './stats';
import type { FacilityState, GameState, ItemInstance, Machine, Rarity, RunStats, Slot, WaveReport } from './types';
import { planWave, type WavePlan } from './waves';
import { rollEvent, applyEventOption, eventCanFire } from './events';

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
  | { type: 'sellItem'; item: number }
  | { type: 'buyItem'; index: number }
  | { type: 'buyContract'; facility: string }
  | { type: 'buyShop' }
  | { type: 'transfer'; from: string; machine: number; to: string }
  | { type: 'chooseEvent'; option: number };

export interface Result {
  ok: boolean;
  error?: string;
}

const OK: Result = { ok: true };
const fail = (error: string): Result => ({ ok: false, error });

export interface GameExtras {
  nextWaves: Record<string, WavePlan>;
  scheduled: { day: number; eventId: string }[];
  speedupMonth: Record<string, number>;
  wheelYear: Record<string, number>;
  recordFx: boolean;
  actions: Action[];
  dropMultNext: number;
  enemyHpNext: number;
  contractDiscount: number;
  itemShopDiscount: number;
}

export type Game = GameState & GameExtras;

function emptyStats(): RunStats {
  return {
    goldEarned: 0, goldFromSales: 0, itemsDropped: 0, itemsSold: 0, itemsBought: 0, machinesOrdered: 0, machinesPlaced: 0,
    kills: 0, leaks: 0, eventsSeen: 0, wavesSurvived: 0, bossesKilled: 0, goldTimeline: [], machineUse: {}, enemyLeaks: {},
    enemyKills: {}, enemySeen: {}, eventCounts: {},
  };
}

export function newGame(seed: number, startFacility: string, opts: { recordFx?: boolean } = {}): Game {
  const b = balance();
  const fdef = facilityDef(startFacility);
  if (fdef.tier !== 'starting') throw new Error('Start must be a starting facility');
  const facilities: Record<string, FacilityState> = {};
  for (const f of content.facilities) {
    facilities[f.id] = { id: f.id, owned: f.id === startFacility, alive: true, machines: [], wavesSurvived: 0, contractDay: f.id === startFacility ? 1 : undefined };
  }
  const g: Game = {
    version: 1, seed, rng: makeRng(seed), day: 1, gold: b.startingGold, nextUid: 1, inventory: [], facilities,
    shops: [{ id: 0, name: b.shopNames[0], queue: [], progress: 0, closedUntil: 0 }],
    transits: [], itemShop: { month: -1, offer: [] }, flags: [], modifiers: [], pendingEvent: null, lastEventDay: 1,
    phase: 'planning', battles: {}, log: [], stats: emptyStats(), startFacility, lastReports: [],
    nextWaves: {}, scheduled: [], speedupMonth: {}, wheelYear: {}, recordFx: !!opts.recordFx, actions: [],
    dropMultNext: 1, enemyHpNext: 1, contractDiscount: 0, itemShopDiscount: 0,
  };
  log(g, `You signed the contract for ${fdef.name}. The first wave comes on January 15th.`, 'info');
  startMonth(g);
  return g;
}

export function log(g: Game, text: string, tone: 'good' | 'bad' | 'info' = 'info'): void {
  g.log.push({ day: g.day, text, tone });
  if (g.log.length > 300) g.log.splice(0, g.log.length - 300);
}

export function uid(g: Game): number {
  return g.nextUid++;
}

export function ownedFacilities(g: Game): FacilityState[] {
  return Object.values(g.facilities).filter((f) => f.owned && f.alive);
}

export function findMachine(g: Game, facility: string, machineUid: number): Machine | undefined {
  return g.facilities[facility]?.machines.find((m) => m.uid === machineUid);
}

// ---------- Prices ----------

export function itemBuyPrice(g: Game, defId: string): number {
  const it = itemDef(defId);
  return Math.max(1, Math.round(it.baseValue * balance().itemBuyMult * (1 - g.itemShopDiscount)));
}

export function itemSellPrice(defId: string): number {
  return Math.max(1, Math.round(itemDef(defId).baseValue * balance().itemSellMult));
}

export function contractPrice(g: Game, facility: string): number {
  const b = balance();
  const owned = Object.values(g.facilities).filter((f) => f.owned).length;
  return Math.round(facilityDef(facility).contractCost * (1 + b.contractCostGrowth * (owned - 1)) * (1 - g.contractDiscount));
}

export function shopPrice(g: Game): number | null {
  const costs = balance().shopCosts;
  return g.shops.length < costs.length ? costs[g.shops.length] : null;
}

export function orderPrice(g: Game, machine: string, facility: string): number {
  const d = machineDef(machine);
  let price = d.cost;
  // Order discounts from items equipped at the destination
  const fs = g.facilities[facility];
  const queued = g.shops.reduce((a, s) => a + s.queue.filter((o) => o.facilityId === facility).length, 0) + 1;
  let disc = 0;
  for (const m of fs?.machines ?? []) {
    for (const ef of sumItemStats(m, facility, g.day).effects) {
      if (ef.kind === 'orderDiscount' && queued >= Number(ef.min)) disc = Math.max(disc, Number(ef.value));
    }
  }
  for (const mod of g.modifiers) if (mod.kind === 'machineDiscount' && mod.untilDay >= g.day) disc += mod.value;
  return Math.max(1, Math.round(price * (1 - Math.min(0.5, disc))));
}

export function transferCost(g: Game, machine: Machine): number {
  const b = balance();
  const d = machineDef(machine.defId);
  return Math.round(b.transferGoldPerMachine + d.footprint.w * d.footprint.h * b.transferGoldPerFootprint);
}

export function machineUnlocked(g: Game, machine: string): boolean {
  const d = machineDef(machine);
  const m = monthIndex(dateOf(g.day));
  if (d.unlockMonth <= m) return true;
  return g.flags.includes(`unlock:${machine}`);
}

// ---------- Production ----------

export function productionRate(g: Game, facility: string): number {
  const se = seasonEffects(facility, g.day);
  let prod = 0;
  for (const m of g.facilities[facility]?.machines ?? []) prod += sumItemStats(m, facility, g.day).stats.productionSpeed ?? 0;
  for (const mod of g.modifiers) if (mod.kind === 'production' && mod.untilDay >= g.day) prod += mod.value;
  return Math.max(0.2, (1 + Math.min(1.5, prod) + se.productionSpeed) / (1 + se.buildTime));
}

/** Predicted day each queued order completes, given current rates. */
export function orderETAs(g: Game, shopIdx: number): { uid: number; day: number }[] {
  const shop = g.shops[shopIdx];
  const out: { uid: number; day: number }[] = [];
  let day = g.day;
  let progress = shop.progress;
  let i = 0;
  let guard = 0;
  while (i < shop.queue.length && guard++ < 500) {
    if (day >= shop.closedUntil) progress += productionRate(g, shop.queue[i].facilityId);
    while (i < shop.queue.length && progress >= machineDef(shop.queue[i].defId).buildDays - 1e-9) {
      progress -= machineDef(shop.queue[i].defId).buildDays;
      out.push({ uid: shop.queue[i].uid, day });
      i++;
    }
    day++;
  }
  return out;
}

function runProduction(g: Game): void {
  for (const shop of g.shops) {
    if (shop.queue.length === 0) { shop.progress = 0; continue; }
    if (g.day < shop.closedUntil) continue;
    let budget = productionRate(g, shop.queue[0].facilityId);
    shop.progress += budget;
    while (shop.queue.length) {
      const head = shop.queue[0];
      const need = machineDef(head.defId).buildDays;
      if (shop.progress < need - 1e-9) break;
      shop.progress -= need;
      shop.queue.shift();
      deliver(g, head.defId, head.facilityId);
      const next = shop.queue[0];
      if (next) applySpeedup(g, shop, next.facilityId);
    }
    budget = 0;
    if (shop.queue.length === 0) shop.progress = 0;
  }
}

function applySpeedup(g: Game, shop: { progress: number }, facility: string): void {
  const mi = monthIndex(dateOf(g.day));
  if (g.speedupMonth[facility] === mi) return;
  for (const m of g.facilities[facility]?.machines ?? []) {
    for (const ef of sumItemStats(m, facility, g.day).effects) {
      if (ef.kind === 'orderSpeedup') {
        shop.progress += Number(ef.value);
        g.speedupMonth[facility] = mi;
        return;
      }
    }
  }
}

function deliver(g: Game, defId: string, facilityId: string): Machine | null {
  const fs = g.facilities[facilityId];
  const d = machineDef(defId);
  if (!fs || !fs.alive || !fs.owned) {
    // The facility fell while the order was in production: refund half.
    g.gold += Math.round(d.cost * 0.5);
    log(g, `${d.name} was finished, but its facility is gone. Half refunded.`, 'bad');
    return null;
  }
  const m: Machine = { uid: uid(g), defId, items: {}, hp: d.hp, pos: null, kills: 0, wavesFought: 0 };
  fs.machines.push(m);
  log(g, `${d.name} delivered to ${facilityDef(facilityId).name}.`, 'good');
  return m;
}

// ---------- Months and days ----------

function rollItemShop(g: Game): void {
  const b = balance();
  const mi = monthIndex(dateOf(g.day));
  if (g.itemShop.month === mi) return;
  const weights: Record<Rarity, number> = { common: 38, uncommon: 34, rare: 19, epic: 7, legendary: 2 };
  const offer: string[] = [];
  const used = new Set<string>();
  let guard = 0;
  while (offer.length < b.itemShopSize && guard++ < 500) {
    const r = weightedPick(g.rng, Object.keys(weights) as Rarity[], (k) => weights[k]);
    const pool = content.items.filter((i) => i.rarity === r);
    const it = pool[Math.floor(rand(g.rng) * pool.length)];
    if (used.has(it.id)) continue;
    used.add(it.id);
    offer.push(it.id);
  }
  // Show the offer cheapest first, grouped by rarity.
  offer.sort((a, c) => itemDef(a).baseValue - itemDef(c).baseValue);
  g.itemShop = { month: mi, offer };
  g.itemShopDiscount = 0;
}

function startMonth(g: Game): void {
  rollItemShop(g);
  const date = dateOf(g.day);
  const waveDay = dayIndexOf({ ...date, day: WAVE_DAY });
  for (const fs of ownedFacilities(g)) {
    if (!g.nextWaves[fs.id] || g.nextWaves[fs.id].month !== monthIndex(date)) {
      g.nextWaves[fs.id] = planWave(g.rng, fs.id, waveDay);
    }
  }
}

/** Process the current day. Returns true if a wave started. */
function processDay(g: Game): boolean {
  runProduction(g);
  // Transits
  for (const tr of g.transits.slice()) {
    if (tr.arriveDay <= g.day) {
      g.transits.splice(g.transits.indexOf(tr), 1);
      const fs = g.facilities[tr.to];
      if (fs && fs.owned && fs.alive) {
        tr.machine.pos = null;
        fs.machines.push(tr.machine);
        log(g, `${machineDef(tr.machine.defId).name} arrived at ${facilityDef(tr.to).name}.`, 'good');
      } else {
        for (const it of Object.values(tr.machine.items)) if (it) g.inventory.push(it);
        log(g, `A transfer had nowhere to go. Its items were returned.`, 'bad');
      }
    }
  }
  const date = dateOf(g.day);
  if (date.day === WAVE_DAY) {
    calendarWheel(g);
    startWaves(g);
    return true;
  }
  g.day++;
  if (dateOf(g.day).day === 1) startMonth(g);
  // Scheduled chain events
  const due = g.scheduled.find((s) => s.day <= g.day);
  if (due && !g.pendingEvent) {
    g.scheduled.splice(g.scheduled.indexOf(due), 1);
    g.pendingEvent = { defId: due.eventId };
    g.stats.eventsSeen++;
    g.stats.eventCounts[due.eventId] = (g.stats.eventCounts[due.eventId] ?? 0) + 1;
  } else if (!g.pendingEvent && g.day - g.lastEventDay >= balance().eventEveryDays && dateOf(g.day).day !== WAVE_DAY) {
    g.lastEventDay = g.day;
    if (rand(g.rng) < balance().eventChance) rollEvent(g, 'periodic');
  }
  return false;
}

function calendarWheel(g: Game): void {
  const year = dateOf(g.day).year;
  for (const fs of ownedFacilities(g)) {
    if (g.wheelYear[fs.id] === year) continue;
    const has = fs.machines.some((m) => sumItemStats(m, fs.id, g.day).effects.some((e) => e.kind === 'calendarWheel'));
    if (!has) continue;
    for (const shop of g.shops) {
      const o = shop.queue.find((x) => x.facilityId === fs.id);
      if (o) {
        shop.queue.splice(shop.queue.indexOf(o), 1);
        deliver(g, o.defId, o.facilityId);
        g.wheelYear[fs.id] = year;
        log(g, `The Orrery of the Calendar Wheel turned: an order arrived just in time.`, 'good');
        break;
      }
    }
  }
}

function startWaves(g: Game): void {
  g.phase = 'battle';
  g.battles = {};
  for (const fs of ownedFacilities(g)) {
    let plan = g.nextWaves[fs.id];
    if (!plan || plan.month !== monthIndex(dateOf(g.day))) plan = planWave(g.rng, fs.id, g.day);
    if (g.enemyHpNext !== 1) plan = { ...plan, hpMult: plan.hpMult * g.enemyHpNext };
    g.battles[fs.id] = createBattle(g.rng, fs.id, g.day, plan, fs.machines, { recordFx: g.recordFx, dropMult: g.dropMultNext });
    for (const grp of plan.groups) g.stats.enemySeen[grp.defId] = (g.stats.enemySeen[grp.defId] ?? 0) + grp.count;
  }
  g.dropMultNext = 1;
  g.enemyHpNext = 1;
  log(g, `The 15th: ${Object.keys(g.battles).length} wave${Object.keys(g.battles).length === 1 ? '' : 's'} incoming.`, 'bad');
}

function stepBattles(g: Game, n: number): void {
  for (let i = 0; i < n && g.phase === 'battle'; i++) {
    let allDone = true;
    for (const id of Object.keys(g.battles)) {
      const bt = g.battles[id];
      if (!bt.done) stepBattle(bt, g.rng);
      if (!bt.done) allDone = false;
    }
    if (allDone) resolveWaves(g);
  }
}

function resolveWaves(g: Game): void {
  const reports: WaveReport[] = [];
  for (const id of Object.keys(g.battles)) {
    const bt = g.battles[id];
    const fs = g.facilities[id];
    const rep: WaveReport = {
      day: g.day, facilityId: id, enemies: bt.total, kills: bt.kills, leaked: bt.leaked, fell: bt.fell,
      drops: bt.fell ? [] : bt.drops.slice(), gold: bt.fell ? 0 : Math.round(bt.gold), bossKilled: bt.bossKilled,
    };
    g.stats.kills += bt.kills;
    g.stats.leaks += bt.leaked;
    for (const e of bt.enemies) if (!e.alive && e.hp <= 0) g.stats.enemyKills[e.defId] = (g.stats.enemyKills[e.defId] ?? 0) + 1;
    for (const [k, v] of Object.entries(bt.leakedBy)) g.stats.enemyLeaks[k] = (g.stats.enemyLeaks[k] ?? 0) + v;
    if (bt.fell) {
      loseFacility(g, id);
    } else {
      fs.wavesSurvived++;
      g.stats.wavesSurvived++;
      for (const d of rep.drops) g.inventory.push({ uid: uid(g), defId: d });
      g.stats.itemsDropped += rep.drops.length;
      g.gold += rep.gold;
      g.stats.goldEarned += rep.gold;
      if (bt.bossKilled) { g.stats.bossesKilled++; g.flags.push(`boss:${bt.bossKilled}`); }
      // Machine upkeep: barricade damage persists; other machines are patched up.
      for (const bm of bt.machines) {
        const m = fs.machines.find((x) => x.uid === bm.uid);
        if (!m) continue;
        m.kills += bm.kills;
        m.wavesFought++;
        g.stats.machineUse[m.defId] = (g.stats.machineUse[m.defId] ?? 0) + 1;
        const d = machineDef(m.defId);
        if (d.behavior === 'barricade' || d.behavior === 'decoy') {
          m.hp = Math.max(0, bm.hp);
          if (m.hp <= 0) {
            fs.machines.splice(fs.machines.indexOf(m), 1);
            for (const it of Object.values(m.items)) if (it) g.inventory.push(it);
            log(g, `${d.name} at ${facilityDef(id).name} was smashed.`, 'bad');
          }
        } else {
          m.hp = machineStats(m, id, g.day).hp;
        }
      }
      log(g, `${facilityDef(id).name} held: ${bt.kills} kills, ${rep.drops.length} items, ${rep.gold} gold.`, 'good');
    }
    fs.lastWave = rep;
    reports.push(rep);
  }
  g.lastReports = reports;
  g.battles = {};
  g.stats.goldTimeline.push(g.gold);
  if (ownedFacilities(g).length === 0) {
    g.phase = 'gameover';
    g.endDay = g.day;
    log(g, `The last facility fell on ${formatDate(dateOf(g.day))}. Run over.`, 'bad');
    return;
  }
  g.phase = 'planning';
  g.day++;
  if (dateOf(g.day).day === 1) startMonth(g);
  // Plan next month's waves now so the player can scout them.
  const date = dateOf(g.day);
  const next = date.day > WAVE_DAY ? (date.month === 11 ? { year: date.year + 1, month: 0 } : { year: date.year, month: date.month + 1 }) : { year: date.year, month: date.month };
  const nd = dayIndexOf({ ...next, day: WAVE_DAY });
  for (const fs of ownedFacilities(g)) g.nextWaves[fs.id] = planWave(g.rng, fs.id, nd);
}

function loseFacility(g: Game, id: string): void {
  const fs = g.facilities[id];
  fs.alive = false;
  fs.lostDay = g.day;
  const n = fs.machines.length;
  fs.machines = [];
  for (const shop of g.shops) {
    const lost = shop.queue.filter((o) => o.facilityId === id);
    for (const o of lost) g.gold += Math.round(o.paid * 0.5);
    shop.queue = shop.queue.filter((o) => o.facilityId !== id);
  }
  delete g.nextWaves[id];
  log(g, `${facilityDef(id).name} has fallen. ${n} machines and their items are lost.`, 'bad');
}

// ---------- Scoring ----------

export function score(g: Game): { months: number; waves: number } {
  const end = g.endDay ?? g.day;
  return { months: monthIndex(dateOf(end)) + 1, waves: g.stats.wavesSurvived };
}

// ---------- Dispatch ----------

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

function apply(g: Game, a: Action): Result {
  if (g.phase === 'gameover') return fail('The run is over');
  const planning = g.phase === 'planning';
  switch (a.type) {
    case 'advance': {
      if (!planning) return fail('A wave is in progress');
      if (g.pendingEvent) return fail('Answer the event first');
      const n = Math.max(1, a.days ?? 1);
      for (let i = 0; i < n; i++) {
        if (processDay(g)) break;
        if (g.pendingEvent) break;
      }
      return OK;
    }
    case 'advanceToDelivery': {
      if (!planning) return fail('A wave is in progress');
      if (g.pendingEvent) return fail('Answer the event first');
      const before = g.shops.reduce((a2, s) => a2 + s.queue.length, 0);
      if (before === 0) return fail('Nothing is in production');
      for (let i = 0; i < 40; i++) {
        if (processDay(g)) break;
        if (g.pendingEvent) break;
        if (g.shops.reduce((a2, s) => a2 + s.queue.length, 0) < before) break;
      }
      return OK;
    }
    case 'advanceToWave': {
      if (!planning) return fail('A wave is in progress');
      if (g.pendingEvent) return fail('Answer the event first');
      for (let i = 0; i < 40; i++) {
        if (processDay(g)) break;
        if (g.pendingEvent) break;
      }
      return OK;
    }
    case 'tick': {
      if (g.phase !== 'battle') return fail('No wave in progress');
      stepBattles(g, a.n);
      return OK;
    }
    case 'finishBattle': {
      if (g.phase !== 'battle') return fail('No wave in progress');
      stepBattles(g, 1_000_000);
      return OK;
    }
    case 'order': {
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
    }
    case 'cancelOrder': {
      const shop = g.shops[a.shop];
      if (!shop) return fail('No such shop');
      const idx = shop.queue.findIndex((o) => o.uid === a.order);
      if (idx < 0) return fail('No such order');
      const o = shop.queue[idx];
      const refund = idx === 0 && shop.progress > 0 ? Math.round(o.paid * 0.5) : Math.round(o.paid * balance().orderCancelRefund);
      if (idx === 0) shop.progress = 0;
      shop.queue.splice(idx, 1);
      g.gold += refund;
      return OK;
    }
    case 'place': {
      const fs = g.facilities[a.facility];
      const m = findMachine(g, a.facility, a.machine);
      if (!fs || !m || !fs.alive) return fail('No such machine');
      if (g.phase === 'battle' && m.pos) return fail('Machines cannot move during a wave');
      const c = checkPlacement(fs, m, a.x, a.y, g.day);
      if (!c.ok) return fail(c.reason ?? 'Cannot place here');
      const wasPlaced = !!m.pos;
      m.pos = { x: c.x, y: c.y };
      m.pathS = c.pathS;
      if (!wasPlaced) g.stats.machinesPlaced++;
      if (g.phase === 'battle') {
        // Deploying from the depot mid-wave joins the fight.
        const bt = g.battles[a.facility];
        if (bt && !bt.done) {
          const nb = createBattle(g.rng, a.facility, g.day, bt.plan, [m], { recordFx: bt.recordFx });
          bt.machines.push(...nb.machines);
        }
      }
      return OK;
    }
    case 'unplace': {
      if (!planning) return fail('Not during a wave');
      const m = findMachine(g, a.facility, a.machine);
      if (!m) return fail('No such machine');
      m.pos = null;
      m.pathS = undefined;
      return OK;
    }
    case 'sellMachine': {
      if (!planning) return fail('Not during a wave');
      const fs = g.facilities[a.facility];
      const m = findMachine(g, a.facility, a.machine);
      if (!fs || !m) return fail('No such machine');
      const d = machineDef(m.defId);
      const hpFrac = d.behavior === 'barricade' || d.behavior === 'decoy' ? Math.max(0, m.hp / Math.max(1, machineStats(m, fs.id, g.day).hp)) : 1;
      const refund = Math.round(d.cost * balance().machineSellRefund * hpFrac);
      g.gold += refund;
      for (const it of Object.values(m.items)) if (it) g.inventory.push(it);
      fs.machines.splice(fs.machines.indexOf(m), 1);
      return OK;
    }
    case 'equip': {
      if (!planning) return fail('Not during a wave');
      const m = findMachine(g, a.facility, a.machine);
      const idx = g.inventory.findIndex((i) => i.uid === a.item);
      if (!m || idx < 0) return fail('No such machine or item');
      const it = g.inventory[idx];
      const slot = itemDef(it.defId).slot;
      if (!machineDef(m.defId).slots.includes(slot)) return fail(`${machineDef(m.defId).name} has no ${slot} slot`);
      const old = m.items[slot];
      const oldMax = machineStats(m, a.facility, g.day).hp;
      g.inventory.splice(idx, 1);
      if (old) g.inventory.push(old);
      m.items[slot] = it;
      keepHpFraction(g, m, a.facility, oldMax);
      return OK;
    }
    case 'unequip': {
      if (!planning) return fail('Not during a wave');
      const m = findMachine(g, a.facility, a.machine);
      if (!m || !m.items[a.slot]) return fail('Nothing equipped there');
      const oldMax = machineStats(m, a.facility, g.day).hp;
      g.inventory.push(m.items[a.slot]!);
      delete m.items[a.slot];
      keepHpFraction(g, m, a.facility, oldMax);
      return OK;
    }
    case 'sellItem': {
      const idx = g.inventory.findIndex((i) => i.uid === a.item);
      if (idx < 0) return fail('No such item');
      const it = g.inventory[idx];
      const p = itemSellPrice(it.defId);
      g.inventory.splice(idx, 1);
      g.gold += p;
      g.stats.goldFromSales += p;
      g.stats.itemsSold++;
      return OK;
    }
    case 'buyItem': {
      const id = g.itemShop.offer[a.index];
      if (!id) return fail('Sold out');
      const p = itemBuyPrice(g, id);
      if (g.gold < p) return fail('Not enough gold');
      g.gold -= p;
      g.itemShop.offer[a.index] = null;
      g.inventory.push({ uid: uid(g), defId: id });
      g.stats.itemsBought++;
      return OK;
    }
    case 'buyContract': {
      if (!planning) return fail('Not during a wave');
      const fs = g.facilities[a.facility];
      if (!fs) return fail('No such facility');
      if (fs.owned) return fail(fs.alive ? 'Already yours' : 'That contract is gone for this run');
      const p = contractPrice(g, a.facility);
      if (g.gold < p) return fail('Not enough gold');
      g.gold -= p;
      fs.owned = true;
      fs.alive = true;
      fs.contractDay = g.day;
      g.contractDiscount = 0;
      const date = dateOf(g.day);
      const next = date.day > WAVE_DAY ? (date.month === 11 ? { year: date.year + 1, month: 0 } : { year: date.year, month: date.month + 1 }) : { year: date.year, month: date.month };
      g.nextWaves[fs.id] = planWave(g.rng, fs.id, dayIndexOf({ ...next, day: WAVE_DAY }));
      log(g, `Contract signed: ${facilityDef(a.facility).name}. Its first wave comes on ${MONTH_NAMES[next.month]} 15th.`, 'good');
      if (rand(g.rng) < balance().expansionEventChance) rollEvent(g, 'expansion', a.facility);
      return OK;
    }
    case 'buyShop': {
      const p = shopPrice(g);
      if (p === null) return fail('No more shops to open');
      if (g.gold < p) return fail('Not enough gold');
      g.gold -= p;
      const b = balance();
      g.shops.push({ id: g.shops.length, name: b.shopNames[g.shops.length] ?? `Shop ${g.shops.length + 1}`, queue: [], progress: 0, closedUntil: 0 });
      log(g, `${g.shops[g.shops.length - 1].name} now takes your orders.`, 'good');
      return OK;
    }
    case 'transfer': {
      if (!planning) return fail('Not during a wave');
      const from = g.facilities[a.from];
      const to = g.facilities[a.to];
      const m = findMachine(g, a.from, a.machine);
      if (!from || !to || !m) return fail('No such machine');
      if (!to.owned || !to.alive) return fail('Not your facility');
      if (a.from === a.to) return fail('Already there');
      const cost = transferCost(g, m);
      if (g.gold < cost) return fail('Not enough gold');
      g.gold -= cost;
      from.machines.splice(from.machines.indexOf(m), 1);
      m.pos = null;
      m.pathS = undefined;
      g.transits.push({ machine: m, to: a.to, arriveDay: g.day + balance().transferDays });
      return OK;
    }
    case 'chooseEvent': {
      if (!g.pendingEvent) return fail('No event');
      return applyEventOption(g, a.option);
    }
  }
}

function keepHpFraction(g: Game, m: Machine, facility: string, oldMax: number): void {
  const newMax = machineStats(m, facility, g.day).hp;
  const d = machineDef(m.defId);
  if (d.behavior === 'barricade' || d.behavior === 'decoy') m.hp = Math.round((m.hp / Math.max(1, oldMax)) * newMax);
  else m.hp = newMax;
}

/** Run a complete wave headlessly (used by sims and the skip button). */
export function runToEnd(g: Game): void {
  if (g.phase === 'battle') dispatch(g, { type: 'finishBattle' });
}

export function inventoryItems(g: Game): ItemInstance[] {
  return g.inventory;
}

export { eventCanFire };

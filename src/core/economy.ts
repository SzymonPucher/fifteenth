// Prices, unlocks and shop production: everything that turns gold and days into machines.
import { L } from '../i18n';
import { sumPacts } from './battle/setup';
import { dateOf, monthIndex } from './calendar';
import { balance, biomeDef, content, facilityDef, itemDef, machineDef } from './content';
import { seasonEffects } from './season';
import { log, uid, type Game } from './state';
import { sumItemStats } from './stats';
import { townBonus, townSum } from './town';
import type { BiomeId, FacilityState, Machine, Order, Pact } from './types';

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
  // The longer the war lasts and the more towns are signed, the dearer the next one.
  const months = monthIndex(dateOf(g.day));
  return Math.round(facilityDef(facility).contractCost * b.contractPriceStart * b.contractCostGrowth ** (owned - 1) * b.contractMonthlyGrowth ** months * (1 - g.contractDiscount));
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
    for (const ef of sumItemStats(m, g.facilities[facility], g.day).effects) {
      if (ef.kind === 'orderDiscount' && queued >= Number(ef.min)) disc = Math.max(disc, Number(ef.value));
    }
  }
  if (fs) disc += townBonus(fs).discount ?? 0;
  disc += sumPacts(g.pacts).discount ?? 0;
  for (const mod of g.modifiers) if (mod.kind === 'machineDiscount' && mod.untilDay >= g.day) disc += mod.value;
  return Math.max(1, Math.round(price * (1 - Math.max(-0.5, Math.min(0.5, disc)))));
}

export interface TransferRoute {
  /** Straight-line distance between the two towns on the region map (0..~1.4). */
  distance: number;
  /** Average terrain travel difficulty along the route (1 = paved roads, higher = rougher terrain). */
  terrain: number;
  /** Proportionality multiplier applied to base transfer cost and days. */
  factor: number;
  /** Ordered biomes crossed from origin to destination. */
  biomes: BiomeId[];
}

const ROUTE_SAMPLES = 24;

function biomeAt(x: number, y: number): BiomeId {
  let best = content.facilities[0];
  let bestDist = Infinity;
  for (const f of content.facilities) {
    const d = Math.hypot(x - f.mapPos[0], y - f.mapPos[1]);
    if (d < bestDist) { bestDist = d; best = f; }
  }
  return best.biome;
}

/** Distance and terrain difficulty between two towns on the region map. Symmetric in `fromId` and `toId`. */
export function transferRoute(fromId: string, toId: string): TransferRoute {
  const from = facilityDef(fromId);
  const to = facilityDef(toId);
  const [x1, y1] = from.mapPos;
  const [x2, y2] = to.mapPos;
  const distance = Math.hypot(x2 - x1, y2 - y1);
  if (fromId === toId || distance === 0) {
    return { distance: 0, terrain: biomeDef(from.biome).travelCost, factor: 0, biomes: [from.biome] };
  }
  let terrainSum = 0;
  const biomes: BiomeId[] = [];
  for (let i = 0; i < ROUTE_SAMPLES; i++) {
    const t = (i + 0.5) / ROUTE_SAMPLES;
    const b = biomeAt(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t);
    terrainSum += biomeDef(b).travelCost;
    if (biomes[biomes.length - 1] !== b) biomes.push(b);
  }
  const terrain = terrainSum / ROUTE_SAMPLES;
  const factor = (distance * terrain) / balance().transferRefEffort;
  return { distance, terrain, factor, biomes };
}

const freeRoads = (a?: FacilityState, b?: FacilityState, pacts?: Pact[]): boolean =>
  [a, b].some((f) => f && townBonus(f).freeTransfer) || !!(pacts && (sumPacts(pacts).freeTransfer ?? 0) > 0);

export function transferDays(from?: FacilityState, to?: FacilityState, pacts?: Pact[]): number {
  if (freeRoads(from, to, pacts)) return 1;
  const base = balance().transferDays;
  if (!from || !to || from.id === to.id) return base;
  return Math.max(1, Math.round(base * transferRoute(from.id, to.id).factor));
}

export function transferCost(machine: Machine, from?: FacilityState, to?: FacilityState, pacts?: Pact[]): number {
  if (freeRoads(from, to, pacts)) return 0;
  const b = balance();
  const d = machineDef(machine.defId);
  const base = b.transferGoldPerMachine + d.footprint.w * d.footprint.h * b.transferGoldPerFootprint;
  const factor = from && to && from.id !== to.id ? transferRoute(from.id, to.id).factor : 1;
  return Math.max(1, Math.round(base * factor));
}

export function machineUnlocked(g: Game, machine: string): boolean {
  const d = machineDef(machine);
  const m = monthIndex(dateOf(g.day));
  if (d.unlockMonth <= m && !d.plan) return true;
  return g.flags.includes(`unlock:${machine}`);
}

// ---------- Production ----------

/** What the machines and relics of a town add to production; the same on every day until something changes there. */
function townProduction(g: Game, facility: string): { speed: number; noSeason: boolean } {
  const fs = g.facilities[facility];
  const town = fs ? townSum(fs) : null;
  let speed = town?.stats.productionSpeed ?? 0;
  for (const m of fs?.machines ?? []) speed += sumItemStats(m, fs, g.day).stats.productionSpeed ?? 0;
  return { speed, noSeason: !!(town?.bonus.noSeason || (sumPacts(g.pacts).noSeason ?? 0) > 0) };
}

/** Build days done per calendar day, today or on a later day (seasons and events change it). */
export function productionRate(g: Game, facility: string, day = g.day, town = townProduction(g, facility)): number {
  const se = seasonEffects(facility, day);
  let prod = town.speed;
  for (const mod of g.modifiers) if (mod.kind === 'production' && mod.untilDay >= day) prod += mod.value;
  return Math.max(0.2, (1 + Math.min(1.5, prod) + se.productionSpeed) / (1 + (town.noSeason ? Math.min(0, se.buildTime) : se.buildTime)));
}

/** Predicted day each queued order completes. `extra` is one more order at the end of the queue, to see when it would. */
export function orderETAs(g: Game, shopIdx: number, extra?: Order): { uid: number; day: number }[] {
  const shop = g.shops[shopIdx];
  const queue = extra ? [...shop.queue, extra] : shop.queue;
  const out: { uid: number; day: number }[] = [];
  const towns = new Map(queue.map((o) => [o.facilityId, townProduction(g, o.facilityId)]));
  let day = g.day;
  let progress = shop.progress;
  let i = 0;
  let guard = 0;
  while (i < queue.length && guard++ < 3000) {
    if (day >= shop.closedUntil) progress += productionRate(g, queue[i].facilityId, day, towns.get(queue[i].facilityId));
    while (i < queue.length && progress >= machineDef(queue[i].defId).buildDays - 1e-9) {
      progress -= machineDef(queue[i].defId).buildDays;
      out.push({ uid: queue[i].uid, day });
      i++;
    }
    day++;
  }
  return out;
}

export function runProduction(g: Game): void {
  for (const shop of g.shops) {
    if (shop.queue.length === 0) { shop.progress = 0; continue; }
    if (g.day < shop.closedUntil) continue;
    shop.progress += productionRate(g, shop.queue[0].facilityId);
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
    if (shop.queue.length === 0) shop.progress = 0;
  }
}

export function applySpeedup(g: Game, shop: { progress: number }, facility: string): void {
  const mi = monthIndex(dateOf(g.day));
  if (g.speedupMonth[facility] === mi) return;
  for (const m of g.facilities[facility]?.machines ?? []) {
    for (const ef of sumItemStats(m, g.facilities[facility], g.day).effects) {
      if (ef.kind === 'orderSpeedup') {
        shop.progress += Number(ef.value);
        g.speedupMonth[facility] = mi;
        return;
      }
    }
  }
}

export function deliver(g: Game, defId: string, facilityId: string): Machine | null {
  const fs = g.facilities[facilityId];
  const d = machineDef(defId);
  if (!fs || !fs.alive || !fs.owned) {
    // The facility fell while the order was in production: refund half.
    g.gold += Math.round(d.cost * 0.5);
    log(g, L(`${d.name} was finished, but its facility is gone. Half refunded.`, `${d.name}: budowa skończona, ale placówki już nie ma. Zwrócono połowę.`), 'bad');
    return null;
  }
  const m: Machine = { uid: uid(g), defId, items: {}, hp: d.hp, pos: null, kills: 0, wavesFought: 0 };
  fs.machines.push(m);
  log(g, L(`${d.name} delivered to ${facilityDef(facilityId).name}.`, `Dostawa: ${d.name} → ${facilityDef(facilityId).name}.`), 'good');
  return m;
}

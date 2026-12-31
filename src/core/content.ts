// Content registry. All game content comes from data/*.json; core code looks it up here.
import machinesJson from '../data/machines.json';
import enemiesJson from '../data/enemies.json';
import itemsJson from '../data/items.json';
import facilitiesJson from '../data/facilities.json';
import biomesJson from '../data/biomes.json';
import eventsJson from '../data/events.json';
import arrivalStories from '../data/stories/arrivals.json';
import beastStories from '../data/stories/beasts.json';
import machineStories from '../data/stories/machines.json';
import omenStories from '../data/stories/omens.json';
import placeStories from '../data/stories/places.json';
import roadStories from '../data/stories/road.json';
import seasonStories from '../data/stories/seasons.json';
import townStories from '../data/stories/town.json';
import tradeStories from '../data/stories/trade.json';
import balanceJson from '../data/balance.json';
import type { BiomeDef, EnemyDef, EventDef, FacilityDef, ItemDef, MachineDef } from './types';

export type Balance = typeof balanceJson;

const baseBalance: Balance = JSON.parse(JSON.stringify(balanceJson));

export const content = {
  machines: machinesJson as unknown as MachineDef[],
  enemies: enemiesJson as unknown as EnemyDef[],
  items: itemsJson as unknown as ItemDef[],
  facilities: facilitiesJson as unknown as FacilityDef[],
  biomes: biomesJson as unknown as BiomeDef[],
  events: [
    ...(eventsJson as unknown as EventDef[]).map((e) => ({ ...e, generic: true })),
    ...([arrivalStories, beastStories, machineStories, omenStories, placeStories, roadStories, seasonStories, townStories, tradeStories].flat() as unknown as EventDef[]),
  ],
  balance: JSON.parse(JSON.stringify(balanceJson)) as Balance,
};

const index = {
  machines: new Map<string, MachineDef>(),
  enemies: new Map<string, EnemyDef>(),
  items: new Map<string, ItemDef>(),
  facilities: new Map<string, FacilityDef>(),
  biomes: new Map<string, BiomeDef>(),
  events: new Map<string, EventDef>(),
};

export function reindex(): void {
  index.machines = new Map(content.machines.map((m) => [m.id, m]));
  index.enemies = new Map(content.enemies.map((m) => [m.id, m]));
  index.items = new Map(content.items.map((m) => [m.id, m]));
  index.facilities = new Map(content.facilities.map((m) => [m.id, m]));
  index.biomes = new Map(content.biomes.map((m) => [m.id, m]));
  index.events = new Map(content.events.map((m) => [m.id, m]));
}
reindex();

function must<T>(m: Map<string, T>, id: string, kind: string): T {
  const v = m.get(id);
  if (!v) throw new Error(`Unknown ${kind}: ${id}`);
  return v;
}

export const machineDef = (id: string) => must(index.machines, id, 'machine');
export const enemyDef = (id: string) => must(index.enemies, id, 'enemy');
export const itemDef = (id: string) => must(index.items, id, 'item');
export const facilityDef = (id: string) => must(index.facilities, id, 'facility');
export const biomeDef = (id: string) => must(index.biomes, id, 'biome');
export const eventDef = (id: string) => must(index.events, id, 'event');

/** Apply balance overrides (used by sweeps). Pass nothing to restore the file values. */
export function setBalance(overrides?: Partial<Balance>): void {
  content.balance = { ...JSON.parse(JSON.stringify(baseBalance)), ...(overrides ?? {}) };
}

export function balance(): Balance {
  return content.balance;
}

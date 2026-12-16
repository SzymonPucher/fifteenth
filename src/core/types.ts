import type { RngState } from './rng';
import type { Season } from './calendar';

export type { Season };

export type Slot = 'weapon' | 'core' | 'plating' | 'sensor' | 'power';
export const SLOTS: Slot[] = ['weapon', 'core', 'plating', 'sensor', 'power'];

export type Rarity = 'common' | 'uncommon' | 'rare' | 'epic' | 'legendary';
export const RARITIES: Rarity[] = ['common', 'uncommon', 'rare', 'epic', 'legendary'];

export type StatKey =
  | 'damage'
  | 'fireRate'
  | 'range'
  | 'armorPiercing'
  | 'critChance'
  | 'splashRadius'
  | 'burnDamage'
  | 'chainTargets'
  | 'machineHp'
  | 'armor'
  | 'slow'
  | 'goldPerKill'
  | 'dropChance'
  | 'productionSpeed';

export type BiomeId = 'frostmarch' | 'ashlands' | 'drowned' | 'deepwood' | 'clockwork' | 'gloam';
export type DamageType = 'physical' | 'explosive' | 'electric' | 'fire' | 'frost';
export type TargetKind = 'ground' | 'air' | 'both';

// ---------- Content definitions (data/) ----------

/** A special effect on a hand-written item, interpreted by core/itemEffects.ts. */
export interface ItemEffect {
  kind: string;
  [param: string]: number | string;
}

export interface ItemDef {
  id: string;
  name: string;
  rarity: Rarity;
  slot: Slot;
  stats: Partial<Record<StatKey, number>>; // fractions (0.05 = +5%), chainTargets as whole numbers
  special?: string;
  effect?: ItemEffect;
  baseValue: number;
  buy: number;
  sell: number;
  dropWeight: number;
  affinity?: BiomeId;
}

export interface MachineDef {
  id: string;
  name: string;
  family: string; // base type, e.g. 'cannon'
  behavior: string; // behavior module id
  placement: 'off' | 'on';
  footprint: { w: number; h: number };
  cost: number;
  buildDays: number;
  unlockMonth: number; // month index (0 = Jan Y1) from which it appears in shops
  hp: number;
  armor: number;
  damage: number;
  fireRate: number; // shots per second
  range: number; // tiles
  minRange?: number;
  damageType: DamageType;
  targets: TargetKind;
  splash?: number; // tiles
  chain?: number; // extra targets
  chainRange?: number;
  slow?: number; // fraction
  slowDuration?: number;
  crit?: number;
  critMult?: number;
  burn?: number; // burn dps applied on hit, for 3 s
  thorns?: number; // barricade contact dps
  params?: Record<string, number>;
  slots: Slot[];
  flavor: string;
}

export interface BossPhase {
  /** Behavior flags active in this phase. */
  abilities: string[];
  speedMult?: number;
  reflect?: DamageType;
}

export interface EnemyDef {
  id: string;
  name: string;
  hp: number;
  speed: number; // tiles per second
  armor: number; // fraction
  flying?: boolean;
  dropChance: number;
  dropTier: number; // 0 scrap, 1..3, 4 boss
  bounty: number; // gold reference value for gold-per-kill
  siege: number; // damage per second against barricades and decoys
  group: number; // spawned in groups of this many
  abilities: string[];
  params?: Record<string, number>;
  boss?: boolean;
  season?: Season;
  phases?: BossPhase[];
  size: number; // collision/visual radius in tiles
  flavor: string;
}

export interface MapFeature {
  kind:
    | 'highground' | 'rock' | 'water' | 'ridge' | 'canyon' | 'dune' | 'trees' | 'ice' | 'lava' | 'gears' | 'ruins' | 'crystal'
    | 'reeds' | 'snow' | 'scrap' | 'bones' | 'mushrooms' | 'fog';
  /** Polygon in tile coordinates. */
  poly: [number, number][];
  buildable: boolean;
  rangeBonus?: number;
}

export interface MapDef {
  width: number;
  height: number;
  path: [number, number][];
  features: MapFeature[];
}

export interface FacilityDef {
  id: string;
  name: string;
  tier: 'starting' | 'advanced';
  biome: BiomeId;
  enemies: string[];
  bosses: string[]; // boss enemy ids
  contractCost: number;
  difficulty: number; // threat multiplier
  map: MapDef;
  flavor: string;
  mapPos: [number, number]; // position on the region map (0..1)
}

export interface BiomeDef {
  id: BiomeId;
  name: string;
  position: string;
  opposite?: BiomeId;
  /** How strongly each season's effect applies here (1 = base). */
  seasonIntensity: Record<Season, number>;
  colors: { ground: string; ground2: string; path: string; accent: string };
  flavor: string;
}

export interface EventOption {
  label: string;
  effects: EventEffect[];
  requiresGold?: number;
}

export interface EventEffect {
  type: string;
  [k: string]: unknown;
}

export interface EventDef {
  id: string;
  title: string;
  text: string;
  kind: 'positive' | 'negative' | 'choice';
  trigger: 'periodic' | 'expansion' | 'chain';
  weight: number;
  minMonth?: number;
  requiresFlags?: string[];
  forbidsFlags?: string[];
  once?: boolean;
  options: EventOption[];
}

// ---------- Runtime state ----------

export interface ItemInstance {
  uid: number;
  defId: string;
}

export interface Machine {
  uid: number;
  defId: string;
  items: Partial<Record<Slot, ItemInstance>>;
  hp: number; // persists for barricades; others are restored after each wave
  /** Center in tile coordinates when placed, null when waiting in the depot. */
  pos: { x: number; y: number } | null;
  /** Distance along the path for on-path machines. */
  pathS?: number;
  kills: number;
  wavesFought: number;
  destroyed?: boolean;
}

export interface Order {
  uid: number;
  defId: string;
  facilityId: string;
  paid: number;
}

export interface ShopState {
  id: number;
  name: string;
  queue: Order[];
  progress: number; // build days done on the head of the queue
  closedUntil: number; // day index until which the shop is shut
}

export interface Transit {
  machine: Machine;
  to: string;
  arriveDay: number;
}

export interface FacilityState {
  id: string;
  owned: boolean;
  alive: boolean;
  machines: Machine[]; // placed or in the depot
  wavesSurvived: number;
  lostDay?: number;
  contractDay?: number;
  lastWave?: WaveReport;
}

export interface WaveReport {
  day: number;
  facilityId: string;
  enemies: number;
  kills: number;
  leaked: number;
  fell: boolean;
  drops: string[]; // item def ids
  gold: number;
  bossKilled?: string;
}

export interface PendingEvent {
  defId: string;
  facilityId?: string;
}

export interface Modifier {
  id: string;
  untilDay: number;
  /** Generic modifier payload, read by systems that care. */
  kind: string;
  value: number;
  target?: string;
}

export interface LogEntry {
  day: number;
  text: string;
  tone?: 'good' | 'bad' | 'info';
}

export interface RunStats {
  goldEarned: number;
  goldFromSales: number;
  itemsDropped: number;
  itemsSold: number;
  itemsBought: number;
  machinesOrdered: number;
  machinesPlaced: number;
  kills: number;
  leaks: number;
  eventsSeen: number;
  wavesSurvived: number;
  bossesKilled: number;
  goldTimeline: number[]; // gold at each wave day
  machineUse: Record<string, number>; // def id -> waves fought
  enemyLeaks: Record<string, number>;
  enemyKills: Record<string, number>;
  enemySeen: Record<string, number>;
  eventCounts: Record<string, number>;
}

export type Phase = 'planning' | 'battle' | 'gameover';

export interface GameState {
  version: number;
  seed: number;
  rng: RngState;
  day: number;
  gold: number;
  nextUid: number;
  inventory: ItemInstance[];
  facilities: Record<string, FacilityState>;
  shops: ShopState[];
  transits: Transit[];
  itemShop: { month: number; offer: (string | null)[] };
  flags: string[];
  modifiers: Modifier[];
  pendingEvent: PendingEvent | null;
  lastEventDay: number;
  phase: Phase;
  battles: Record<string, import('./battle').Battle>;
  log: LogEntry[];
  stats: RunStats;
  startFacility: string;
  endDay?: number;
  lastReports: WaveReport[];
}

import type { RngState } from './rng';
import type { Season } from './calendar';

export type { Season };

export type Slot = 'weapon' | 'core' | 'plating' | 'sensor' | 'power';
export const SLOTS: Slot[] = ['weapon', 'core', 'plating', 'sensor', 'power'];

/** Where an item goes: into a machine's slot, or, for a relic, into the settlement itself. */
export type ItemSlot = Slot | 'town';
/** Relics a settlement can hold at once. */
export const RELIC_SLOTS = 2;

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

/** What a relic does for the whole settlement besides the stats it lends every machine there. Relics add up. */
export interface TownBonus {
  /** Gold for every wave held, and more of it for each wave this settlement has held before. */
  income?: number;
  incomePerWave?: number;
  /** Share of your gold paid out after a wave held, at most interestMax. */
  interest?: number;
  interestMax?: number;
  /** Share of each enemy's worth paid when it dies. */
  bounty?: number;
  /** Share of their HP barricades and decoys get back after each wave. */
  repair?: number;
  blockerHp?: number;
  blockerArmor?: number;
  /** Smashed barricades that stand up again, each wave. */
  blockerRevive?: number;
  /** Damage per second to whoever is stopped at a barricade. */
  thorns?: number;
  /** Extra high-ground range, as a share of the normal bonus. */
  highGround?: number;
  enemySlow?: number;
  /** Share of armor enemies arrive without. */
  armorStrip?: number;
  /** Fire rate in the first 20 seconds of a wave. */
  opening?: number;
  /** Extra damage of machines that deal this kind. */
  physical?: number;
  explosive?: number;
  electric?: number;
  fire?: number;
  frost?: number;
  /** Extra damage to fliers and to bosses. */
  air?: number;
  boss?: number;
  /** Extra seconds every burn lasts. */
  burnTime?: number;
  /** Cheaper orders for this settlement. */
  discount?: number;
  /** 1: machines cannot be blinded; machines come and go free and in a day; seasons do not reach it; nothing hides; every affinity matches. */
  noBlind?: number;
  freeTransfer?: number;
  noSeason?: number;
  reveal?: number;
  affinity?: number;
  /** Lightning strikes on the strongest enemy, and cold tolls over the whole road, per minute. */
  storm?: number;
  toll?: number;
  /** Seconds every enemy is stunned the first time one gets near the gate. */
  stomp?: number;
  /** Extra chance of building plans. */
  plans?: number;
  /** Chance that a drop is one rarity better. */
  tierUp?: number;
  /** Enemies thrown back to the start of the road when they reach the gate, each wave. */
  secondChance?: number;
  /** Machines set up again when they are destroyed, each wave. */
  revive?: number;
  /** Share of its HP a machine regains per second. */
  regen?: number;
  /** Fire rate per wave the settlement has held, at most veteranMax. */
  veteran?: number;
  veteranMax?: number;
  /** Extra crit chance, damage, fire rate and range (used by pacts). */
  critChance?: number;
  damage?: number;
  fireRate?: number;
  range?: number;
}

/** Temporary combat modifier granted by events for the next wave. */
export interface WaveBoon {
  label?: string;
  critMult?: number;
  critChance?: number;
  armorStrip?: number;
  chainBonus?: number;
  burnTime?: number;
  splashMult?: number;
  opening?: number;
  bossDmg?: number;
  airDmg?: number;
  bounty?: number;
  tierUp?: number;
  fireRate?: number;
  range?: number;
  enemySlow?: number;
  repair?: number;
  reviveBlockers?: number;
  storm?: number;
  toll?: number;
  extraDrops?: number;
  extraPlans?: number;
  physical?: number;
  explosive?: number;
  electric?: number;
  fire?: number;
  frost?: number;
}

/** Permanent run-long blessing, curse, or double-edged trade-off. */
export interface Pact {
  id: string;
  label: string;
  desc: string;
  town: Partial<TownBonus>;
}

export interface ItemDef {
  id: string;
  name: string;
  rarity: Rarity;
  slot: ItemSlot;
  stats: Partial<Record<StatKey, number>>; // fractions (0.05 = +5%), chainTargets as whole numbers
  special?: string;
  effect?: ItemEffect;
  /** Relics only. Their stats go to every machine in the settlement. */
  town?: TownBonus;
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
  unlockMonth: number; // month index (0 = Jan Y1) from which it appears in shops, or from which its plan can drop
  /** Set for buildings that can only be ordered once their plan is found: how rare the plan is. */
  plan?: Rarity;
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
  /** How much of each kind of damage gets through, where it is not all of it: 1.5 hurts half as much again. */
  takes?: Partial<Record<DamageType, number>>;
  /** Whom it lets out when it dies (`spill`) or on the way (`brood`). */
  spawn?: string;
  /** What it is made of, for the colour of what it spits, trails and bursts into, and the shape of the pieces. */
  tone?: Tone;
  burst?: Burst;
  /** Leaves bits of itself in the air as it goes. */
  trail?: boolean;
  /** Floats along instead of stepping. */
  hover?: boolean;
}

export const TONES = ['water', 'ink', 'spore', 'frost', 'spark', 'fire', 'acid', 'gold', 'ghost', 'glass', 'leaf', 'steam', 'blood'] as const;
export type Tone = (typeof TONES)[number];
export const BURSTS = ['splash', 'feathers', 'bones', 'paper', 'coins', 'gears', 'shards', 'leaves', 'spores', 'embers', 'ghost', 'goo'] as const;
export type Burst = (typeof BURSTS)[number];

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
  /** What most attackers here have in common. */
  trait?: string;
  mapPos: [number, number]; // position on the region map (0..1)
}

export interface BiomeDef {
  id: BiomeId;
  name: string;
  position: string;
  opposite?: BiomeId;
  /** How strongly each season's effect applies here (1 = base). */
  seasonIntensity: Record<Season, number>;
  /** How hard it is to haul machines across this terrain (1 = paved roads, higher = rougher terrain). */
  travelCost: number;
  colors: { ground: string; ground2: string; path: string; accent: string };
  flavor: string;
}

export interface EventOption {
  label: string;
  /** Gold it costs in the first month; the price grows with the run, see core/events.ts. */
  cost?: number;
  /** An item handed over: the least valuable one you have of at least this rarity. */
  gives?: Rarity;
  /** Only offered to a player who has all of `requires` and none of `forbids` (flags set by earlier choices). */
  requires?: string[];
  forbids?: string[];
  /** What happens next, told once the option is picked. */
  outcome?: string;
  effects: EventEffect[];
}

export interface EventEffect {
  type: string;
  [k: string]: unknown;
}

export interface EventDef {
  id: string;
  title: string;
  /** Paragraphs are separated by a blank line. {facility} is the settlement it happens at. */
  text: string;
  kind?: 'positive' | 'negative' | 'choice';
  trigger: 'periodic' | 'expansion' | 'chain';
  weight?: number;
  minMonth?: number;
  maxMonth?: number;
  /** Calendar months (0 = January) and seasons it can happen in. */
  months?: number[];
  seasons?: Season[];
  /** Only at one of your settlements in these biomes, or at these settlements. */
  biomes?: BiomeId[];
  facilities?: string[];
  minFacilities?: number;
  requiresFlags?: string[];
  forbidsFlags?: string[];
  once?: boolean;
  /** Story arc id and chapter number when part of a multi-chapter arc. */
  arc?: string;
  chapter?: number;
  /** Marks the rare longer showcase events (>3 sentences). */
  long?: boolean;
  /** Set on load for data/events.json: short everyday events that may come again. All others are stories, told once per run. */
  generic?: boolean;
  options: EventOption[];
}

/** What came of an answered event, for the UI to show. */
export interface EventOutcome {
  title: string;
  text: string;
  lines: { text: string; tone: 'good' | 'bad' | 'info' }[];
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
  /** Where it last stood in each town it was sent away from: it goes back there by itself. */
  spots?: Record<string, { x: number; y: number }>;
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
  /** Relics set up in the settlement, by place; they work for every machine in it. */
  relics: (ItemInstance | null)[];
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
  plans: string[]; // machine def ids of the building plans found
  gold: number;
  bossKilled?: string;
}

export interface PendingEvent {
  defId: string;
  facilityId?: string;
  /** Title of the earlier event whose choice led to this one. */
  from?: string;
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
  plansFound: string[];
  relicsFound: string[];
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

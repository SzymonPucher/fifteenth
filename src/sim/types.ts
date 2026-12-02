import type { AmmoType, ItemId, Materials } from '../data/items';
import type { DamageType } from '../data/components';
import type { BuildingId } from '../data/buildings';
import type { Season } from '../data/seasons';

export const SAVE_VERSION = 3;

export type Vec2 = [number, number];

export enum Terrain {
  Grass = 0,
  Path = 1,
  Plot = 2,
  City = 3,
  Yard = 4,
  Ore = 5,
  Forest = 6,
  Wilds = 7,
}

export interface Calendar {
  day: number; // 1-based day of month being played
  month: number; // 0-based (0 = January)
  year: number;
  season: Season;
  /** Months elapsed since the start of the run (drives difficulty). */
  monthIndex: number;
}

export interface GridState {
  cols: number;
  rows: number;
  terrain: number[];
  elevation: number[];
  /** Entity id occupying each tile, 0 = free. */
  occupancy: number[];
  /** Ordered path tiles from the Wilds edge to the city gate. */
  path: Vec2[];
}

export interface Building {
  id: number;
  type: BuildingId;
  origin: Vec2;
  inBuf: Partial<Record<ItemId, number>>;
  outBuf: Partial<Record<ItemId, number>>;
  cycleCarry: number;
  staffing: number; // 0..1 last day
  /** Stopped by the player: takes no labour, runs no recipe. */
  paused?: boolean;
  producedLastDay: Partial<Record<ItemId, number>>;
}

export interface Conveyor {
  id: number;
  from: number; // building id
  to: number; // building id
  tiles: Vec2[];
  movedLastDay: number;
}

export interface FactoryState {
  buildings: Building[];
  conveyors: Conveyor[];
}

export interface BlueprintCell {
  x: number;
  y: number;
  layer: 'base' | 'top';
  component: string;
}

export interface WeaponStat {
  component: string;
  damage: number;
  rate: number; // effective shots/s
  range: number; // effective tiles
  elevation: number;
  ammoType?: AmmoType | 'none';
  damageType?: DamageType;
  splash?: number;
  minRange?: number;
  groundOnly?: boolean;
}

export interface BlueprintStats {
  valid: boolean;
  issues: string[];
  weight: number;
  dps: number;
  maxRange: number;
  elevation: number;
  powerSupply: number;
  powerDemand: number;
  feedRate: number;
  shotDemand: number;
  /** Bolts per minute of sustained fire. */
  ammoPerMinute: number;
  /** Shells per minute of sustained fire. */
  shellsPerMinute?: number;
  armor: number;
  weapons: WeaponStat[];
  bom: Partial<Record<ItemId, number>>;
  fabricateWork: number;
  transportWork: number;
  assemblyDays: number;
  serviceWork: number;
  serviceIron: number;
}

export interface Blueprint {
  id: number;
  name: string;
  version: number;
  cells: BlueprintCell[];
  stats: BlueprintStats;
}

export type OrderStage = 'materials' | 'fabricate' | 'transport' | 'assemble' | 'done';

export interface ProductionOrder {
  id: number;
  /** A machine (fabricate -> haul -> assemble) or a blockade (built in place). */
  kind: 'machine' | 'blockade';
  blockade?: string;
  blueprintId: number;
  blueprintVersion: number;
  name: string;
  plot: Vec2;
  stage: OrderStage;
  /** Remaining work in the current stage (engineer-days, or assembly-days for 'assemble'). */
  remaining: number;
  assemblyDays: number;
  transportWork: number;
  fabricateWork: number;
  /** Snapshot of stats at order time (the machine that will be deployed). */
  stats: BlueprintStats;
  cells: BlueprintCell[];
  createdOn: string;
  salvagedUsed: string[];
}

export interface DeployedMachine {
  id: number;
  blueprintId: number;
  name: string;
  origin: Vec2;
  z: number;
  condition: number; // 0..100
  stats: BlueprintStats;
  serviceRemaining: number; // engineer-days of service still owed
  servicePaid: boolean;
  battles: number;
}

export interface DeployedBlockade {
  id: number;
  type: string;
  tile: Vec2;
  hp: number;
  maxHp: number;
  serviceRemaining: number;
  servicePaid: boolean;
}

export interface Vehicle {
  id: number;
  type: string;
  gear: string[];
}

export interface ScheduleItem {
  orderId: number;
  name: string;
  stage: OrderStage;
  transportDeadline: number;
  projectedReadyDay: number;
  status: 'on-track' | 'at-risk' | 'late' | 'blocked' | 'ready';
  note: string;
}

export interface ScheduleState {
  items: ScheduleItem[];
  warnings: string[];
}

export interface PopulationState {
  fighters: number;
  engineers: number;
  scouts: number;
  assign: {
    labor: number; // fighters on factory manual labour
    salvage: number; // fighters searching the battlefield (days 16-17)
    research: number; // engineers
    workshop: number; // engineers
    field: number; // engineers (transport, assembly, service)
  };
  starvingDays: number;
  growthCounter: number;
  school: SchoolEntry[];
}

export type Role = 'fighters' | 'engineers' | 'scouts';

export interface SchoolEntry {
  id: number;
  from: Role;
  to: Role;
  count: number;
  daysLeft: number;
}

export interface FoodState {
  stock: number;
  producedLastDay: number;
  consumedLastDay: number;
}

export interface ResearchState {
  completed: string[];
  current: string | null;
  progress: Record<string, number>;
}

export interface Expedition {
  id: number;
  scouts: number;
  provisions: number;
  daysOut: number;
  duration: number;
  /** Months ahead (from departure) this expedition will reveal. */
  reach: number;
  departedMonthIndex: number;
  reported: boolean;
}

export interface ScoutState {
  /** Waves are known up to and including this month index. */
  revealedUntil: number;
  expeditions: Expedition[];
}

export interface WaveSummary {
  monthIndex: number;
  label: string;
  counts: Record<string, number>;
  total: number;
  elites?: number;
  boss?: string | null;
}

export type SalvageKind = 'component' | 'accelerant' | 'discovery' | 'materials' | 'relic';
export type SalvageFocus = 'parts' | 'knowledge' | 'scrap';

export interface SalvageItem {
  id: number;
  kind: SalvageKind;
  ref: string; // component id, research id or relic id
  label: string;
  materials?: Materials;
  foundOn: string;
}

export interface BattleReport {
  monthIndex: number;
  label: string;
  enemies: number;
  kills: number;
  leaked: number;
  hearthDamage: number;
  casualties: number;
  ammoUsed: number;
  shots: number;
  salvagePoints: number;
  durationSec: number;
  machinesFought: number;
  blockadesBroken: number;
  survived: boolean;
  shellsUsed?: number;
  boss?: string | null;
  bossKilled?: boolean;
  elites?: number;
  killed?: Record<string, number>;
}

export interface LogEntry {
  date: string;
  text: string;
  tone: 'info' | 'good' | 'warn' | 'bad';
}

export interface GameState {
  version: number;
  seed: string;
  calendar: Calendar;
  grid: GridState;
  factory: FactoryState;
  blueprints: Blueprint[];
  productionOrders: ProductionOrder[];
  schedule: ScheduleState;
  population: PopulationState;
  food: FoodState;
  research: ResearchState;
  scouts: ScoutState;
  revealedWaves: WaveSummary[];
  salvageInbox: SalvageItem[];
  rngState: number;
  // --- supporting state ---
  stock: Record<ItemId, number>;
  machines: DeployedMachine[];
  blockades: DeployedBlockade[];
  vehicles: Vehicle[];
  componentInventory: Record<string, number>;
  hearth: { integrity: number; max: number };
  salvage: { pool: number; killed: Record<string, number>; focus: SalvageFocus };
  /** Munitions stacked at the gun line: machines can only fire what has been hauled out. */
  front: Record<AmmoType, number>;
  /** How much the field crew keeps at the front. auto = sized to the machines' appetite. */
  ammoPlan: { auto: boolean; ammo: number; shells: number };
  relics: string[];
  lastBattle: BattleReport | null;
  log: LogEntry[];
  nextId: number;
  status: 'playing' | 'lost';
}

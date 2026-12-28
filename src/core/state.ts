// Game state shape and the small helpers every part of the reducer shares.
import type { EventOutcome, FacilityState, GameState, Machine, MachineDef, Pact, RunStats, WaveBoon } from './types';
import { rand, type RngState } from './rng';
import type { WavePlan } from './waves';
import type { Action } from './actions';

export const MAX_EVENTS_PER_CYCLE = 2;

export function rollCycleEventCap(rng: RngState): number {
  return rand(rng) < 0.55 ? 2 : 1;
}

export interface Result {
  ok: boolean;
  error?: string;
}

export const OK: Result = { ok: true };
export const fail = (error: string): Result => ({ ok: false, error });

export interface ScheduledEvent {
  day: number;
  eventId: string;
  facilityId?: string;
  from?: string;
}

export interface GameExtras {
  nextWaves: Record<string, WavePlan>;
  /** The town the main force marches on this month, if there are several to choose from. */
  target?: string;
  scheduled: ScheduledEvent[];
  /** Title of the event that set each story flag, and the day each event last came up. */
  flagFrom: Record<string, string>;
  eventDays: Record<string, number>;
  outcome: EventOutcome | null;
  speedupMonth: Record<string, number>;
  wheelYear: Record<string, number>;
  recordFx: boolean;
  actions: Action[];
  dropMultNext: number;
  enemyHpNext: number;
  enemySpeedNext: number;
  contractDiscount: number;
  itemShopDiscount: number;
  /** Months since the last plan and the last relic: the longer, the better the odds, so that luck evens out. */
  dry: { plan: number; relic: number };
  /** Wave-cycle pacing cap: 1 or 2 events between consecutive waves. */
  eventsThisCycle: number;
  cycleEventCap: number;
  /** Temporary battle modifiers for the next wave (cleared when the wave starts). */
  waveBoons: WaveBoon[];
  /** Permanent run-long blessings, curses, and trade-offs. */
  pacts: Pact[];
  /** Flat scaled gold bonus awarded when the next wave holds (cleared after resolution). */
  extraWaveGoldNext: number;
}

export type Game = GameState & GameExtras;

export function emptyStats(): RunStats {
  return {
    goldEarned: 0, goldFromSales: 0, itemsDropped: 0, itemsSold: 0, itemsBought: 0, machinesOrdered: 0, machinesPlaced: 0,
    kills: 0, leaks: 0, eventsSeen: 0, wavesSurvived: 0, bossesKilled: 0, plansFound: [], relicsFound: [], goldTimeline: [], machineUse: {}, enemyLeaks: {},
    enemyKills: {}, enemySeen: {}, eventCounts: {},
  };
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

/** Barricades and decoys stand on the road, keep their damage between waves and are smashed at 0 HP. */
export function isBlocker(d: MachineDef): boolean {
  return d.behavior === 'barricade' || d.behavior === 'decoy';
}

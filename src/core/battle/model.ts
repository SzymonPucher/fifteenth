// Battle state: the runtime shapes of enemies, machines, ground patches and visual events.
import { balance } from '../content';
import type { DamageType, Pact, Rarity, TownBonus, WaveBoon } from '../types';
import type { EffStats } from '../stats';
import type { WavePlan } from '../waves';
import type { Condition } from './specials';

export interface BEnemy {
  id: number;
  defId: string;
  hp: number;
  maxHp: number;
  s: number;
  x: number;
  y: number;
  speed: number;
  armor: number;
  flying: boolean;
  boss: boolean;
  escort: boolean;
  alive: boolean;
  slow: number;
  slowUntil: number;
  stunUntil: number;
  burnDps: number;
  burnUntil: number;
  burnSrc: number;
  rotUntil: number;
  rotDrop: number;
  markUntil: number;
  mark: number;
  shieldHit: number[];
  burrowUntil: number;
  nextBurrow: number;
  reflectType: DamageType | null;
  reflectUntil: number;
  phase: number;
  timers: Record<string, number>;
  bellHp: number;
  blocked: boolean;
  haste: number;
  lastHitBy: number;
  /** Walks back until then. */
  fearUntil: number;
  /** How often it was shoved, scared or held: each time works less well. */
  held: number;
  /** Seconds it has stood at a barricade: after a while it swings harder, so that no wall holds for ever. */
  stuck: number;
  /** A swarm on it: damage per second, until when, and whose. */
  sting: number;
  stingUntil: number;
  stingSrc: number;
  tolled: boolean;
  dropBonus: number;
  /** What machines did to it, see specials.ts; and how far its rot jumps when it dies. */
  on?: Partial<Record<Condition, { v: number; until: number; src: number }>>;
  rotJump?: number;
  /** What the odd ones are up to (oddities.ts): cover from others, worked out anew every tick; */
  guard?: number;
  veil?: number;
  /** what is left of its shell and what it was; whether it got up, dropped its armor, jumped; */
  ward?: number;
  wardMax?: number;
  risen?: boolean;
  /** lies on the ground until then, before it gets up: nothing can touch it and it does nothing; */
  downUntil?: number;
  molted?: boolean;
  vaulted?: number;
  hopUntil?: number;
  /** a sprint, a push from someone who died, meals eaten and little ones let out. */
  dashUntil?: number;
  surge?: number;
  surgeUntil?: number;
  grown?: number;
  brood?: number;
}

export interface BMachine {
  uid: number;
  defId: string;
  behavior: string;
  st: EffStats;
  x: number;
  y: number;
  s: number; // path distance for on-path machines, -1 otherwise
  onPath: boolean;
  hp: number;
  maxHp: number;
  cooldown: number;
  dead: boolean;
  stunUntil: number;
  blindUntil: number;
  machineSlow: number; // from enemy auras, recomputed every tick
  buff: number;
  buffUntil: number;
  dmgBuff: number;
  dmgBuffUntil: number;
  kills: number;
  shots: number;
  firing: number; // seconds of continuous firing (overheat)
  coolUntil: number;
  idle: number;
  charged: boolean;
  revived: boolean;
  shieldHits: number;
  lastShield: number;
  apStrips: number[]; // expiry times
  mines: number[]; // path positions
  lockTarget: number;
  /** Neighbours whose fire-rate aura reaches this machine (positions are fixed during a wave). */
  auraSrc: BMachine[];
  lockStacks: number;
  killCharge: number;
  critBoostUntil: number;
  critRangeUntil: number;
  killHaste: number;
  killRange: number;
  shotStacks: number[];
  firstKillDone: boolean;
  lastPull: number;
  mirrorOf: number;
  /** The enemy a beam rests on, and since when. */
  beamOn: number;
  beamSince: number;
  /** Where on the road it lets things roll from; -1 until worked out. */
  roadS: number;
  /** Kills of earlier waves, hits so far, and damage it gains from where it stands: kin, solitude, neighbours, the season. */
  killsBefore: number;
  hits: number;
  placeDamage: number;
  copied?: EffStats;
  /** Tricks other than its own (a perfect mirror), when its next one is due, and whether its last shot went up. */
  tricks?: Record<string, number>;
  nextTrick?: number;
  lastAir?: boolean;
}

export interface Patch {
  x: number;
  y: number;
  r: number;
  slow: number;
  until: number;
  oil: number;
  /** Damage per second to whoever stands in it, how much more they take from everyone, whether it reaches fliers, and whose it is. */
  gas?: number;
  mark?: number;
  air?: boolean;
  src?: number;
  /** Sets alight whoever stands in it, holds whoever steps in, keeps them from dodging and digging, and gas that the dying pass on. */
  fire?: number;
  /** Oil: how hot it burns once something burning walks into it. */
  blaze?: number;
  glue?: number;
  mire?: number;
  spread?: number;
}

/** Something rolling up the road: where it is, how far it still goes, and whom it has hit. */
export interface Roller {
  from: number;
  defId: string;
  s: number;
  left: number;
  speed: number;
  hits: number[];
}

export type Fx =
  | { k: 'shot'; from: number; x1: number; y1: number; x2: number; y2: number; type: DamageType; behavior: string; to: number; toDef: string }
  | { k: 'boom'; x: number; y: number; r: number; type: DamageType }
  | { k: 'chain'; pts: [number, number][]; from?: number }
  | { k: 'death'; x: number; y: number; defId: string }
  | { k: 'drop'; x: number; y: number; rarity: Rarity | 'scrap' | 'plan' }
  | { k: 'text'; x: number; y: number; text: string; tone: 'dmg' | 'crit' | 'heal' | 'gold' | 'info' }
  | { k: 'pulse'; x: number; y: number; r: number; type: DamageType | 'bell' | 'wind' }
  | { k: 'cone'; from: number; x: number; y: number; a: number; arc: number; r: number; type: 'fire' | 'wind' }
  | { k: 'beam'; from: number; x1: number; y1: number; x2: number; y2: number; to: number; toDef: string; type: DamageType; heat: number }
  | { k: 'bite'; from: number; pts: [number, number][]; type: DamageType }
  | { k: 'spit'; x1: number; y1: number; x2: number; y2: number; defId: string }
  | { k: 'breath'; x: number; y: number; a: number; r: number; defId: string }
  | { k: 'puff'; x: number; y: number; defId: string }
  | { k: 'hitMachine'; uid: number }
  | { k: 'leak'; x: number; y: number };

export interface Battle {
  facilityId: string;
  day: number;
  plan: WavePlan;
  t: number;
  tick: number;
  enemies: BEnemy[];
  machines: BMachine[];
  spawns: { at: number; defId: string; escort: boolean }[];
  patches: Patch[];
  rollers: Roller[];
  fx: Fx[];
  recordFx: boolean;
  done: boolean;
  fell: boolean;
  leaked: number;
  leakedBy: Record<string, number>;
  kills: number;
  spawned: number;
  total: number;
  drops: string[];
  gold: number;
  nextId: number;
  bossKilled?: string;
  bossId?: number;
  seasonDrop: number;
  /** How far along the road the foremost enemy is, 0 to 1. */
  danger: number;
  dropMult: number;
  /** What the settlement's relics (plus pacts and wave boons) do, how many waves it has held, and what remains in hand this wave. */
  town: TownBonus;
  pacts: Pact[];
  waveBoons: WaveBoon[];
  wavesHeld: number;
  secondChances: number;
  revives: number;
  blockerRevives: number;
  stomped: boolean;
  nextStorm: number;
  nextToll: number;
  /** Chance multiplier for building plans (0 when none are left to find), and how many were found. */
  planMult: number;
  relicMult: number;
  plans: number;
}

/** Seconds per simulation tick. */
export const DT = (): number => 1 / balance().tickRate;

export function fx(bt: Battle, f: Fx): void {
  if (bt.recordFx) bt.fx.push(f);
}

/** Down, and about to get up again. */
export const lying = (bt: Battle, e: BEnemy): boolean => (e.downUntil ?? 0) > bt.t;

export function nearestMachine(bt: Battle, x: number, y: number, r: number): BMachine | null {
  let best: BMachine | null = null;
  let bd = r;
  for (const m of bt.machines) {
    if (m.dead) continue;
    const d = Math.hypot(m.x - x, m.y - y);
    if (d <= bd) { bd = d; best = m; }
  }
  return best;
}

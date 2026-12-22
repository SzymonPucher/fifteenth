// Battle state: the runtime shapes of enemies, machines, ground patches and visual events.
import { balance } from '../content';
import type { DamageType, Rarity } from '../types';
import type { EffStats } from '../stats';
import type { WavePlan } from '../waves';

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
  copied?: EffStats;
}

export interface Patch {
  x: number;
  y: number;
  r: number;
  slow: number;
  until: number;
  oil: number;
}

export type Fx =
  | { k: 'shot'; from: number; x1: number; y1: number; x2: number; y2: number; type: DamageType; behavior: string; to: number; toDef: string }
  | { k: 'boom'; x: number; y: number; r: number; type: DamageType }
  | { k: 'chain'; pts: [number, number][]; from?: number }
  | { k: 'death'; x: number; y: number; defId: string }
  | { k: 'drop'; x: number; y: number; rarity: Rarity | 'scrap' }
  | { k: 'text'; x: number; y: number; text: string; tone: 'dmg' | 'crit' | 'heal' | 'gold' | 'info' }
  | { k: 'pulse'; x: number; y: number; r: number; type: DamageType | 'bell' }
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
  dropMult: number;
}

/** Seconds per simulation tick. */
export const DT = (): number => 1 / balance().tickRate;

export function fx(bt: Battle, f: Fx): void {
  if (bt.recordFx) bt.fx.push(f);
}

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

/**
 * Deterministic seeded RNG (mulberry32). The whole generator state is a single
 * 32-bit integer so it can live inside GameState and survive save/load exactly.
 */
export interface RngHolder {
  rngState: number;
}

export function hashSeed(seed: string | number): number {
  const s = String(seed);
  let h = 1779033703 ^ s.length;
  for (let i = 0; i < s.length; i++) {
    h = Math.imul(h ^ s.charCodeAt(i), 3432918353);
    h = (h << 13) | (h >>> 19);
  }
  h = Math.imul(h ^ (h >>> 16), 2246822507);
  h = Math.imul(h ^ (h >>> 13), 3266489909);
  return (h ^= h >>> 16) >>> 0;
}

/** Advance the holder's state and return a float in [0, 1). */
export function rand(holder: RngHolder): number {
  holder.rngState = (holder.rngState + 0x6d2b79f5) >>> 0;
  let t = holder.rngState;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}

export function randInt(holder: RngHolder, minInclusive: number, maxInclusive: number): number {
  return minInclusive + Math.floor(rand(holder) * (maxInclusive - minInclusive + 1));
}

export function chance(holder: RngHolder, p: number): boolean {
  return rand(holder) < p;
}

export function pick<T>(holder: RngHolder, items: readonly T[]): T {
  if (items.length === 0) throw new Error('pick() from empty list');
  return items[Math.floor(rand(holder) * items.length)];
}

export function weightedPick<T>(holder: RngHolder, items: readonly { item: T; weight: number }[]): T {
  const total = items.reduce((s, i) => s + i.weight, 0);
  let r = rand(holder) * total;
  for (const it of items) {
    r -= it.weight;
    if (r < 0) return it.item;
  }
  return items[items.length - 1].item;
}

/** A standalone RNG object (used by the battle sim, which owns its own stream). */
export class Rng implements RngHolder {
  rngState: number;
  constructor(seed: number) {
    this.rngState = seed >>> 0;
  }
  next(): number {
    return rand(this);
  }
  int(a: number, b: number): number {
    return randInt(this, a, b);
  }
}

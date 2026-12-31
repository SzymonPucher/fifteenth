// What the odd enemies leave in the air: what they spit and breathe, the puffs when they do something strange, the bits they
// trail, and what they fall apart into. Colours come from an enemy's `tone`, the shape of the pieces from its `burst`.
import Phaser from 'phaser';
import type { Fx } from '../core/battle';
import type { BEnemy } from '../core/battle/model';
import { enemyDef } from '../core/content';
import type { Burst, EnemyDef, Tone } from '../core/types';
import { PALETTE as P } from '../ui/palette';
import { hex } from './color';
import type { LiveFx } from './effects';
import { iso, TW } from './iso';

type G = Phaser.GameObjects.Graphics;
type Spot = { x: number; y: number };

/** Dark, main and bright. */
const TONES: Record<Tone, [string, string, string]> = {
  water: ['#3d6f78', '#7fb4b8', '#d5ecea'],
  ink: ['#17131f', '#3a2f4a', '#8d7aa8'],
  spore: ['#6b6a2e', '#a9a24a', '#e0d98a'],
  frost: ['#6f98a8', '#b7dbe2', '#f2fbff'],
  spark: ['#3f7f9e', '#8fd3ee', '#f4ffff'],
  fire: ['#a5512f', '#e8863a', '#ffe08a'],
  acid: ['#4f7a2a', '#9ccc3c', '#e2f79a'],
  gold: ['#8a6424', '#d8b25a', '#fbeab0'],
  ghost: ['#5f7f8a', '#a9d0cc', '#eefaf5'],
  glass: ['#5a7f86', '#a6d3d0', '#f3ffff'],
  leaf: ['#4a5c2c', '#7f9a4a', '#c3cf7e'],
  steam: ['#7d7a72', '#bdb8ab', '#f0ece0'],
  blood: ['#5c1f22', '#a03a34', '#d9776a'],
};
export const toneOf = (d: EnemyDef): [number, number, number] => (d.tone ? TONES[d.tone] : [P.umber700, P.paperDim, P.paper]).map(hex) as [number, number, number];

/** How the pieces of a burst fly: how many, how fast out and up, how they fall, for how long, how much they sway. */
interface Flying { n: number; out: number; up: number; g: number; ms: number; sway: number; r: number; draw: (g: G, x: number, y: number, r: number, turn: number, k: number) => void }

const poly = (g: G, x: number, y: number, turn: number, pts: [number, number][]): void => {
  const c = Math.cos(turn);
  const s = Math.sin(turn);
  g.fillPoints(pts.map(([u, v]) => new Phaser.Math.Vector2(x + u * c - v * s, y + u * s + v * c)), true);
};
const drop: Flying['draw'] = (g, x, y, r) => g.fillCircle(x, y, r);
const leaf: Flying['draw'] = (g, x, y, r, a) => poly(g, x, y, a, [[-r * 1.5, 0], [-r * 0.3, -r * 0.6], [r * 1.5, 0], [-r * 0.3, r * 0.6]]);

const BURSTS: Record<Burst, Flying> = {
  splash: { n: 14, out: 46, up: 74, g: 210, ms: 620, sway: 0, r: 2.6, draw: drop },
  goo: { n: 11, out: 34, up: 56, g: 230, ms: 900, sway: 0, r: 3.8, draw: drop },
  feathers: { n: 12, out: 34, up: 40, g: 34, ms: 1300, sway: 9, r: 3.4, draw: leaf },
  leaves: { n: 13, out: 36, up: 44, g: 42, ms: 1200, sway: 8, r: 3.2, draw: leaf },
  paper: { n: 10, out: 32, up: 46, g: 36, ms: 1400, sway: 11, r: 4, draw: (g, x, y, r, a) => poly(g, x, y, a * 0.6, [[-r, -r * 0.7], [r, -r * 0.7 * Math.cos(a)], [r, r * 0.7], [-r, r * 0.7 * Math.cos(a)]]) },
  bones: { n: 9, out: 38, up: 66, g: 220, ms: 800, sway: 0, r: 4.2, draw: (g, x, y, r, a) => {
    poly(g, x, y, a, [[-r, -r * 0.25], [r, -r * 0.25], [r, r * 0.25], [-r, r * 0.25]]);
    for (const e of [-r, r]) g.fillCircle(x + Math.cos(a) * e, y + Math.sin(a) * e, r * 0.42);
  } },
  coins: { n: 12, out: 36, up: 84, g: 230, ms: 850, sway: 0, r: 3.2, draw: (g, x, y, r, a) => g.fillEllipse(x, y, r * 2 * Math.max(0.2, Math.abs(Math.cos(a))), r * 2) },
  gears: { n: 9, out: 42, up: 70, g: 230, ms: 850, sway: 0, r: 3.8, draw: (g, x, y, r, a) => {
    poly(g, x, y, a, [[-r, -r * 0.35], [r, -r * 0.35], [r, r * 0.35], [-r, r * 0.35]]);
    poly(g, x, y, a + Math.PI / 2, [[-r, -r * 0.35], [r, -r * 0.35], [r, r * 0.35], [-r, r * 0.35]]);
    g.fillCircle(x, y, r * 0.72);
  } },
  shards: { n: 15, out: 62, up: 60, g: 200, ms: 620, sway: 0, r: 4.2, draw: (g, x, y, r, a) => poly(g, x, y, a, [[-r, r * 0.45], [r * 1.1, 0], [-r * 0.5, -r * 0.6]]) },
  spores: { n: 16, out: 30, up: 22, g: -8, ms: 1300, sway: 5, r: 3, draw: (g, x, y, r, _a, k) => g.fillCircle(x, y, r * (0.6 + 1.1 * k)) },
  embers: { n: 16, out: 34, up: 44, g: -26, ms: 950, sway: 4, r: 2.6, draw: (g, x, y, r, _a, k) => g.fillCircle(x, y, r * (1 - 0.6 * k)) },
  ghost: { n: 7, out: 14, up: 40, g: -10, ms: 1200, sway: 7, r: 5, draw: (g, x, y, r, _a, k) => { g.fillCircle(x, y, r * (1 - 0.4 * k)); g.fillTriangle(x - r * 0.8, y, x + r * 0.8, y, x, y + r * 2.4); } },
};

/** How far all of them fly: their speeds and their fall together, so the timing stays. */
const WIDE = 2.7;

function live(scene: Phaser.Scene, world: Phaser.GameObjects.Container, depth: number, now: number, ms: number, out: LiveFx[], draw: (g: G, k: number, t: number) => void): void {
  const g = scene.add.graphics().setDepth(depth);
  world.add(g);
  out.push({ g, until: now + ms, update: (t) => { g.clear(); draw(g, Phaser.Math.Clamp((t - now) / ms, 0, 1), t); } });
}

/** It falls apart into whatever it was made of. `high` is how far above the ground its middle was. */
export function burst(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Extract<Fx, { k: 'death' }>, high: number, now: number, out: LiveFx[]): void {
  const def = enemyDef(f.defId);
  const c = iso(f.x, f.y);
  const b = def.burst && BURSTS[def.burst];
  if (!b) return;
  const cols = toneOf(def);
  const big = Phaser.Math.Clamp(def.size / 0.35, 0.7, 2);
  // Fewer pieces when the screen is already busy, as at high speed
  const n = Math.round(b.n * Math.min(1.6, big) * (out.length > 60 ? 0.4 : 1));
  const s = b.ms / 1000;
  const bits = Array.from({ length: n }, (_, i) => {
    const a = ((i + Math.random()) / n) * Math.PI * 2;
    const v = (0.35 + 0.65 * Math.random()) * b.out * WIDE * Math.sqrt(big);
    return { vx: Math.cos(a) * v, vy: Math.sin(a) * v * 0.5, up: b.up * WIDE * (0.5 + 0.7 * Math.random()), r: b.r * (1.05 + 0.8 * Math.random()) * Math.sqrt(big), col: cols[i % 3], turn: Math.random() * 6, spin: (Math.random() - 0.5) * 14, late: Math.random() * 6 };
  });
  const wet = def.burst === 'splash' || def.burst === 'goo';
  // In front of whoever walks close behind it, or the pieces are lost in the crowd
  live(scene, world, c.y + 48 + (def.flying ? 3000 : 0), now, b.ms, out, (g, k) => {
    const t = k * s;
    if (wet) {
      g.fillStyle(cols[0], 0.4 * (1 - k));
      g.fillEllipse(c.x, c.y, (18 + 30 * Math.min(1, k * 3)) * big, (9 + 15 * Math.min(1, k * 3)) * big);
    }
    for (const q of bits) {
      const z = high + q.up * t - 0.5 * b.g * WIDE * t * t;
      const y = c.y + q.vy * t - Math.max(0, z);
      const x = c.x + q.vx * Math.min(t, z > 0 ? t : s) + Math.sin(t * 5 + q.late) * b.sway * k;
      g.fillStyle(q.col, Math.min(1, (1 - k) * 2.2));
      b.draw(g, x, y, q.r, z > 0 || b.g < 0 ? q.turn + q.spin * t : q.turn, k);
    }
  });
}

/** A gob on its way from whoever spat it to the machine it lands on. */
function spit(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Extract<Fx, { k: 'spit' }>, high: number, now: number, out: LiveFx[]): void {
  const def = enemyDef(f.defId);
  const cols = toneOf(def);
  const a = iso(f.x1, f.y1);
  const b = iso(f.x2, f.y2);
  const r = 5.6 + 4 * def.size;
  const at = (k: number): Spot => ({ x: a.x + (b.x - a.x) * k, y: a.y - high + (b.y - 16 - a.y + high) * k - Math.sin(k * Math.PI) * 34 });
  const drops = Array.from({ length: 8 }, (_, i) => ({ a: (i / 8) * Math.PI * 2 + Math.random(), v: 16 + Math.random() * 20 }));
  live(scene, world, 4300, now, 620, out, (g, k) => {
    const fly = Math.min(1, k / 0.55);
    if (fly < 1) {
      for (const back of [0.18, 0.1, 0]) {
        const p = at(Math.max(0, fly - back));
        g.fillStyle(back ? cols[1] : cols[0], back ? 0.45 : 1);
        g.fillCircle(p.x, p.y, r * (back ? 0.7 - back : 1.15));
      }
      const p = at(fly);
      g.fillStyle(cols[1], 1);
      g.fillCircle(p.x, p.y, r * 0.85);
      g.fillStyle(cols[2], 0.9);
      g.fillCircle(p.x - r * 0.25, p.y - r * 0.3, r * 0.3);
      return;
    }
    const q = (k - 0.55) / 0.45;
    const p = at(1);
    g.fillStyle(cols[1], 0.6 * (1 - q));
    g.fillEllipse(p.x, p.y + 8, 20 + 28 * q, 10 + 14 * q);
    g.fillStyle(cols[2], 1 - q);
    for (const d of drops) g.fillCircle(p.x + Math.cos(d.a) * d.v * q, p.y + Math.sin(d.a) * d.v * 0.6 * q - 14 * q * (1 - q) * 4, 3.6 * (1 - q));
  });
}

/** Fire, frost, ink or worse, fanned out over the machines in front of it. */
function breath(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Extract<Fx, { k: 'breath' }>, high: number, now: number, out: LiveFx[]): void {
  const def = enemyDef(f.defId);
  const cols = toneOf(def);
  const c = iso(f.x, f.y);
  const n = out.length > 60 ? 9 : 20;
  const bits = Array.from({ length: n }, (_, i) => ({ turn: ((i + Math.random()) / n - 0.5) * 1.2, far: f.r * (0.55 + 0.45 * Math.random()), late: Math.random() * 0.45, r: 5 + Math.random() * 6 }));
  live(scene, world, 4300, now, 640, out, (g, k) => {
    for (const b of bits) {
      const q = (k - b.late) / (1 - b.late);
      if (q <= 0) continue;
      const go = 1 - (1 - q) ** 1.7;
      const p = iso(f.x + Math.cos(f.a + b.turn * (0.3 + 0.7 * go)) * b.far * go, f.y + Math.sin(f.a + b.turn * (0.3 + 0.7 * go)) * b.far * go);
      g.fillStyle(cols[q < 0.35 ? 2 : q < 0.7 ? 1 : 0], 0.8 * (1 - q * q));
      g.fillCircle(p.x, p.y + (c.y - high - c.y) * (1 - go) - 12 * go - 6 * q, b.r * (0.5 + 1.3 * q));
    }
  });
}

/** Something odd just happened here: a small cloud in its own colour. */
function puff(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Extract<Fx, { k: 'puff' }>, high: number, now: number, out: LiveFx[]): void {
  const def = enemyDef(f.defId);
  const cols = toneOf(def);
  const c = iso(f.x, f.y);
  const big = 0.7 + def.size;
  const bits = Array.from({ length: 9 }, (_, i) => ({ a: (i / 9) * Math.PI * 2 + Math.random() * 0.5, v: 9 + Math.random() * 12, r: 4 + Math.random() * 4, col: cols[i % 3] }));
  live(scene, world, c.y + 8 + (def.flying ? 3000 : 0), now, 480, out, (g, k) => {
    const go = 1 - (1 - k) ** 2;
    for (const b of bits) {
      g.fillStyle(b.col, 0.6 * (1 - k));
      g.fillCircle(c.x + Math.cos(b.a) * b.v * go * big, c.y - high * 0.6 + Math.sin(b.a) * b.v * 0.6 * go * big - 8 * k, b.r * (0.6 + 0.8 * go) * big);
    }
  });
}

export function spawnOddFx(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Extract<Fx, { k: 'spit' | 'breath' | 'puff' }>, high: number, now: number, out: LiveFx[]): void {
  if (f.k === 'spit') spit(scene, world, f, high, now, out);
  else if (f.k === 'breath') breath(scene, world, f, high, now, out);
  else puff(scene, world, f, high, now, out);
}

/** Bits that hang in the air behind those who shed them. All on one layer: a flock would need hundreds otherwise. */
export class Trails {
  private g: G;
  private bits: { x: number; y: number; vx: number; vy: number; r: number; col: number; at: number; shape: Flying['draw'] }[] = [];
  private due = new Map<number, number>();
  private last = 0;

  constructor(scene: Phaser.Scene, world: Phaser.GameObjects.Container) {
    this.g = scene.add.graphics().setDepth(3600);
    world.add(this.g);
  }

  clear(): void {
    this.bits = [];
    this.due.clear();
    this.g.clear();
  }

  /** It is gone and sheds nothing more. */
  forget(id: number): void {
    this.due.delete(id);
  }

  /** `t` is battle time, so that a paused fight stands still. */
  shed(e: BEnemy, def: EnemyDef, t: number, high: number, often = 1): void {
    if (t < (this.due.get(e.id) ?? 0) || this.bits.length > 160) return;
    this.due.set(e.id, t + (0.13 + 0.12 * Math.random()) / often);
    const p = iso(e.x, e.y);
    const cols = toneOf(def);
    const wide = def.size * TW * 0.5;
    this.bits.push({
      x: p.x + (Math.random() - 0.5) * wide, y: p.y - high * (0.35 + 0.5 * Math.random()), vx: (Math.random() - 0.5) * 8,
      vy: def.tone === 'fire' || def.tone === 'steam' || def.tone === 'ghost' ? -16 : 11, r: 1.6 + Math.random() * 1.8, col: cols[1 + Math.floor(Math.random() * 2)], at: t,
      shape: def.burst === 'feathers' || def.burst === 'leaves' || def.burst === 'shards' ? leaf : drop,
    });
  }

  draw(t: number): void {
    if (t < this.last) this.clear(); // another fight, with its clock at the start and its numbers used again
    this.last = t;
    this.g.clear();
    this.bits = this.bits.filter((b) => t - b.at < 0.9 && t >= b.at);
    for (const b of this.bits) {
      const k = (t - b.at) / 0.9;
      this.g.fillStyle(b.col, 0.75 * (1 - k));
      b.shape(this.g, b.x + b.vx * k, b.y + b.vy * k, b.r * (1 - 0.3 * k), b.at * 9 + k * 3, k);
    }
  }
}

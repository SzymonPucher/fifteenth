// Short-lived battle effects (shots, blasts, pulses, chains, deaths, drops, floating text) drawn from core Fx events.
import Phaser from 'phaser';
import type { Fx } from '../core/battle';
import { DAMAGE_COLORS, PALETTE as P, RARITY_COLORS } from '../ui/palette';
import { hex } from './color';
import { iso, isoCircle } from './iso';
import { AIR, type Muzzle } from './machines';
import { addMover, moversReady, poseMover, sentBy } from './movers';

export interface LiveFx {
  g: Phaser.GameObjects.GameObject;
  until: number;
  update?: (t: number) => void;
}

/** What the drawing of an event needs from the scene. */
export interface FxLink {
  /** Muzzle of the machine that caused it. */
  from?: Muzzle | null;
  /** The shot it is, or for a blast the shot that causes it. */
  flight?: Flight | null;
}

/** A shot under way. In the battle it hits at once; on screen it flies, follows its target, and its blast waits for it. */
export interface Flight {
  /** Where it comes down, in tiles, and how high above the ground, in map pixels. */
  x: number;
  y: number;
  rise: number;
  ms: number;
  /** Milliseconds it waits before it leaves: rockets of one salvo go one after another. */
  wait: number;
  /** The target now, or undefined once it is gone. */
  target: () => { x: number; y: number } | undefined;
}

/** Families whose shots are lobbed in an arc, with the size of what they throw. */
const LOBBED: Record<string, number> = { mortar: 6, tar: 7, rot: 6, cloud: 6, salvo: 4 };
/** Colour of what is thrown, by family or machine, where the damage type doesn't tell. */
const GOO: Record<string, string> = { tar: P.umber700, glue_mortar: P.paper, rot: P.moss, gilded_rot: P.gold, cloud: '#9dbb52', choking_stack: '#7d7a5c' };
/** Families that fire one long flash instead of something that travels. */
const BEAMS = new Set(['sniper', 'mirror', 'chain']);
/** Powder smoke at the muzzle, by family; the machines listed after it burn none. */
const SMOKE: Record<string, number> = { cannon: 1, mortar: 1.15, sniper: 0.7, antiair: 0.6, scarecrow: 0.55, gatling: 0.45, salvo: 0.7 };
const SMOKELESS = new Set(['railgun', 'spotter_tower', 'skyhook']);

/** Milliseconds before a shot arrives; 0 for those that are there at once. */
export const flightTime = (behavior: string): number => (behavior === 'swarm' ? 420 : behavior === 'salvo' ? 380 : LOBBED[behavior] ? 300 : behavior === 'cannon' ? 130 : 0);

/** Grey puffs drifting out of a barrel. */
function smoke(scene: Phaser.Scene, world: Phaser.GameObjects.Container, m: Muzzle, size: number, now: number, out: LiveFx[]): void {
  const gr = scene.add.graphics().setDepth(4200);
  world.add(gr);
  const d = iso(Math.cos(m.angle), Math.sin(m.angle));
  const puffs = [0.35, 0.7, 1].map((far) => ({ far, dx: (Math.random() - 0.5) * 7, r: 4 + Math.random() * 3 }));
  const life = 520;
  out.push({
    g: gr, until: now + life, update: (t) => {
      const k = 1 - (now + life - t) / life;
      const go = 1 - (1 - k) ** 2;
      gr.clear();
      gr.fillStyle(hex(P.paperDim), 0.42 * (1 - k));
      for (const p of puffs) gr.fillCircle(m.x + (d.x * 0.45 * p.far * go + p.dx * go) * size, m.y + (d.y * 0.45 * p.far - 16 * k) * go * size, p.r * (0.5 + 1.1 * go) * size);
    },
  });
}

/** A shot on its way from the muzzle to its target. */
function shot(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Extract<Fx, { k: 'shot' }>, now: number, out: LiveFx[], from: Muzzle | null, fl: Flight): void {
  const a = from ?? { x: iso(f.x1, f.y1).x, y: iso(f.x1, f.y1).y - 22 };
  const lob = LOBBED[f.behavior];
  let b = a;
  const at = (k: number): { x: number; y: number } => ({ x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k - (lob ? Math.sin(k * Math.PI) * 60 : 0) });
  const col = hex(GOO[from?.id ?? ''] ?? GOO[f.behavior] ?? DAMAGE_COLORS[f.type] ?? P.paper);
  const heavy = from?.id === 'siege_bombard' || from?.id === 'heavy_mortar' || from?.id === 'plague_trebuchet' ? 1.45 : 1;
  const ball = lob ?? (f.behavior === 'cannon' ? 5 : 0);
  const iron = f.behavior !== 'tar' && f.behavior !== 'rot' && f.behavior !== 'cloud' && f.type !== 'fire' && f.type !== 'frost';
  const life = fl.ms || (f.behavior === 'sniper' ? 180 : 110);
  const gr = scene.add.graphics().setDepth(from?.depth ?? AIR);
  world.add(gr);
  const leaves = now + fl.wait;
  out.push({
    g: gr, until: leaves + life, update: (t) => {
      if (t < leaves) return;
      const k = Math.min(1, 1 - (leaves + life - t) / life);
      Object.assign(fl, fl.target());
      const to = iso(fl.x, fl.y);
      b = { x: to.x, y: to.y - (lob ? 4 : fl.rise) };
      gr.clear();
      if (ball) {
        const p = at(k);
        const q = at(Math.max(0, k - 0.22));
        const r = ball * heavy;
        gr.lineStyle(r * 1.1, col, 0.45);
        gr.lineBetween(q.x, q.y, p.x, p.y);
        gr.fillStyle(hex(P.ink), 1);
        gr.fillCircle(p.x, p.y, r + 1.4);
        gr.fillStyle(iron ? hex(P.slate600) : col, 1);
        gr.fillCircle(p.x, p.y, r);
        gr.fillStyle(hex(P.paper), 0.75);
        gr.fillCircle(p.x - r * 0.3, p.y - r * 0.4, r * 0.3);
      } else if (BEAMS.has(f.behavior)) {
        gr.lineStyle(f.behavior === 'sniper' ? 4 : 3, col, 1 - k);
        gr.lineBetween(a.x, a.y, b.x, b.y);
      } else {
        const p = at(Math.min(1, k * 1.3));
        const q = at(Math.max(0, k * 1.3 - 0.4));
        gr.lineStyle(1.5, col, 0.4 * (1 - k));
        gr.lineBetween(a.x, a.y, b.x, b.y);
        gr.lineStyle(3.5, hex(P.ochreLight), 1);
        gr.lineBetween(q.x, q.y, p.x, p.y);
      }
    },
  });
  const puff = SMOKE[f.behavior];
  // Not when the screen is already busy, as at high speed
  if (from && puff && out.length < 60 && !SMOKELESS.has(from.id) && (f.behavior !== 'gatling' || Math.random() < 0.3)) smoke(scene, world, from, puff * heavy, now, out);
}

/** Wasps, a pigeon or a hound on their way to an enemy. */
function send(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Extract<Fx, { k: 'shot' }>, now: number, out: LiveFx[], from: Muzzle | null, fl: Flight): void {
  if (!moversReady(scene)) return;
  const kind = sentBy(from?.id ?? '');
  const runs = kind === 'hound';
  const a = runs || !from ? { x: iso(f.x1, f.y1).x, y: iso(f.x1, f.y1).y - (runs ? 0 : 30) } : from;
  const high = runs ? 0 : 26;
  for (const [side, late] of kind === 'wasp' ? [[-9, 0], [0, 0.12], [9, 0.05]] : [[0, 0]]) {
    const img = addMover(scene, world, kind === 'wasp' ? 0.75 : 1);
    const stay = runs ? 700 : 0; // a hound holds on for a moment
    out.push({
      g: img, until: now + fl.ms + stay, update: (t) => {
        const k = Phaser.Math.Clamp((t - now) / fl.ms - late, 0, 1);
        Object.assign(fl, fl.target());
        const to = iso(fl.x, fl.y);
        const hop = runs ? Math.abs(Math.sin(k * 9)) * 7 : Math.sin(k * Math.PI) * 34;
        const y = a.y + (to.y - high - a.y) * k;
        img.setPosition(a.x + (to.x - a.x) * k + side * (1 - k), y - hop).setDepth(runs ? Math.max(y, to.y) + 2 : AIR);
        poseMover(img, kind, Math.atan2(fl.y - f.y1, fl.x - f.x1), t / (runs ? 90 : 45));
      },
    });
  }
}

/** A point `far` tiles out from where a cone starts, at `turn` radians from its middle, sinking from the muzzle to the ground. */
function inCone(f: Extract<Fx, { k: 'cone' }>, from: Muzzle | null, turn: number, far: number): { x: number; y: number } {
  const p = iso(f.x + Math.cos(f.a + turn) * far, f.y + Math.sin(f.a + turn) * far);
  const c = iso(f.x, f.y);
  const m = from ?? { x: c.x, y: c.y - 22 };
  const k = Math.min(1, far / f.r);
  return { x: p.x + (m.x - c.x) * (1 - k), y: p.y + (m.y - c.y) * (1 - k) - 10 * k };
}

const EMBERS = ['#ffe08a', P.ochreLight, '#f0903a', '#e0602c', P.rust].map(hex);

/** Tongues of fire over everything in the cone. */
function flames(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Extract<Fx, { k: 'cone' }>, now: number, out: LiveFx[], from: Muzzle | null): void {
  const gr = scene.add.graphics().setDepth(from?.depth ?? AIR);
  world.add(gr);
  const life = 420;
  const round = f.arc > 5;
  const n = Math.min(26, Math.round((round ? 20 : 12) * Math.min(1.4, f.r / 2.2)));
  const bits = Array.from({ length: n }, (_, i) => ({ turn: ((i + Math.random()) / n - 0.5) * f.arc, far: f.r * (0.6 + 0.4 * Math.random()), late: Math.random() * 0.35, r: 4 + Math.random() * 5 }));
  out.push({
    g: gr, until: now + life, update: (t) => {
      const k = 1 - (now + life - t) / life;
      gr.clear();
      for (const b of bits) {
        const q = (k - b.late) / (1 - b.late);
        if (q <= 0) continue;
        const go = 1 - (1 - q) ** 1.6;
        const p = inCone(f, from, b.turn * (0.35 + 0.65 * go), b.far * go);
        gr.fillStyle(EMBERS[Math.min(4, Math.floor(q * 5))], 0.85 * (1 - q * q));
        gr.fillCircle(p.x, p.y - 6 * q, b.r * (0.5 + 1.3 * q) * (1 - 0.45 * q * q));
      }
    },
  });
}

/** Curls of wind blowing out through the cone. */
function wind(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Extract<Fx, { k: 'cone' }>, now: number, out: LiveFx[], from: Muzzle | null): void {
  const gr = scene.add.graphics().setDepth(from?.depth ?? AIR);
  world.add(gr);
  const life = 480;
  const half = Math.min(f.arc, 6) / 2;
  const gusts = [0, 0.18, 0.36].map((late) => ({ late, tilt: (Math.random() - 0.5) * 0.2 }));
  out.push({
    g: gr, until: now + life, update: (t) => {
      const k = 1 - (now + life - t) / life;
      gr.clear();
      for (const w of gusts) {
        const q = (k - w.late) / (1 - w.late);
        if (q <= 0) continue;
        const pts = Array.from({ length: 13 }, (_, i) => {
          const u = i / 6 - 1;
          const p = inCone(f, from, (u + w.tilt) * half * 0.9, f.r * q * (1 - 0.12 * u * u));
          return new Phaser.Math.Vector2(p.x, p.y);
        });
        gr.lineStyle(5, hex(P.frost), 0.25 * (1 - q));
        gr.strokePoints(pts);
        gr.lineStyle(2, hex(P.paper), 0.85 * (1 - q));
        gr.strokePoints(pts);
      }
    },
  });
}

/** A steady ray that rests on one enemy, brighter the longer it does. */
function ray(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Extract<Fx, { k: 'beam' }>, now: number, out: LiveFx[], from: Muzzle | null, fl: Flight | null): void {
  const gr = scene.add.graphics().setDepth(from?.depth ?? AIR);
  world.add(gr);
  const c = iso(f.x1, f.y1);
  const a = from ?? { x: c.x, y: c.y - 30 };
  const col = hex(f.type === 'physical' ? '#a8f0c8' : f.type === 'fire' ? '#ffb14a' : DAMAGE_COLORS[f.type]);
  const life = 380;
  const at = fl ?? { x: f.x2, y: f.y2, rise: 14 };
  out.push({
    g: gr, until: now + life, update: (t) => {
      const k = 1 - (now + life - t) / life;
      if (fl) Object.assign(fl, fl.target());
      const to = iso(at.x, at.y);
      const y = to.y - at.rise;
      const on = Math.min(1, (1 - k) * 3) * (0.85 + 0.15 * Math.sin(t / 30));
      gr.clear();
      gr.lineStyle(6 + 7 * f.heat, col, 0.28 * on);
      gr.lineBetween(a.x, a.y, to.x, y);
      gr.lineStyle(2 + 2 * f.heat, hex(P.paper), 0.9 * on);
      gr.lineBetween(a.x, a.y, to.x, y);
      gr.fillStyle(col, 0.5 * on);
      gr.fillCircle(to.x, y, 5 + 6 * f.heat);
    },
  });
}

/** A blade going through: one long cut, or a small one with sparks for something that saws away. */
function slash(scene: Phaser.Scene, world: Phaser.GameObjects.Container, c: { x: number; y: number }, col: number, big: boolean, now: number, out: LiveFx[]): void {
  const gr = scene.add.graphics().setDepth(AIR);
  world.add(gr);
  const life = big ? 260 : 150;
  const a = (Math.random() - 0.5) * 1.2 + (big ? 0.9 : 0.3);
  const L = big ? 30 : 11;
  const at = big ? c : { x: c.x + (Math.random() - 0.5) * 10, y: c.y + (Math.random() - 0.5) * 8 };
  const sparks = Array.from({ length: big ? 7 : 3 }, () => ({ a: Math.random() * Math.PI * 2, v: 12 + Math.random() * 16 }));
  out.push({
    g: gr, until: now + life, update: (t) => {
      const k = 1 - (now + life - t) / life;
      const y = at.y - 14;
      const dx = Math.cos(a) * L;
      const dy = Math.sin(a) * L;
      gr.clear();
      gr.fillStyle(hex(P.paper), 0.9 * (1 - k));
      const w = (big ? 4.5 : 2) * (1 - k);
      gr.fillPoints([[-dx, -dy], [-dy / L * w, dx / L * w], [dx, dy], [dy / L * w * 0.3, -dx / L * w * 0.3]].map(([u, v]) => new Phaser.Math.Vector2(at.x + u, y + v)), true);
      gr.lineStyle(1.5, col, 1 - k);
      for (const s of sparks) {
        const r = s.v * k;
        gr.lineBetween(at.x + Math.cos(s.a) * r, y + Math.sin(s.a) * r * 0.7, at.x + Math.cos(s.a) * (r + 4), y + Math.sin(s.a) * (r + 4) * 0.7);
      }
    },
  });
}

/** A rolled-out building plan rising from whoever carried it. */
function blueprint(scene: Phaser.Scene, world: Phaser.GameObjects.Container, c: { x: number; y: number }, now: number, out: LiveFx[]): void {
  const gr = scene.add.graphics().setDepth(5600);
  world.add(gr);
  const life = 2200;
  out.push({
    g: gr, until: now + life, update: (t) => {
      const k = 1 - (now + life - t) / life;
      const open = Math.min(1, k * 5);
      const x = c.x;
      const y = c.y - 26 - 44 * (1 - (1 - k) ** 3);
      const w = 17 * open;
      const seen = Math.min(1, (1 - k) * 4);
      gr.clear();
      gr.fillStyle(hex(P.gold), 0.22 * seen * (0.7 + 0.3 * Math.sin(t / 90)));
      gr.fillCircle(x, y, 27);
      gr.fillStyle(hex(P.ink), seen);
      gr.fillRect(x - w - 5, y - 14, 2 * w + 10, 28);
      gr.fillStyle(hex('#3f6f9a'), seen);
      gr.fillRect(x - w, y - 11, 2 * w, 22);
      gr.fillStyle(hex(P.paper), seen);
      gr.fillRect(x - w - 4, y - 13, 4, 26);
      gr.fillRect(x + w, y - 13, 4, 26);
      if (open < 1) return;
      gr.lineStyle(1.5, hex(P.frost), seen);
      gr.strokePoints([[-10, 7], [-10, -1], [0, -8], [10, -1], [10, 7], [-10, 7]].map(([u, v]) => new Phaser.Math.Vector2(x + u, y + v)));
      gr.strokeRect(x - 3, y, 6, 7);
    },
  });
}

/** Create the visuals for one battle event and push them onto `out`. Events with no visual are ignored. */
export function spawnFx(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Fx, now: number, out: LiveFx[], { from = null, flight = null }: FxLink = {}): void {
  switch (f.k) {
    case 'shot':
      if (f.behavior === 'roller') break; // it is seen rolling: movers.ts
      if (flight && f.behavior === 'swarm') send(scene, world, f, now, out, from, flight);
      else if (flight) shot(scene, world, f, now, out, from, flight);
      break;
    case 'boom': {
      const gr = scene.add.graphics();
      world.add(gr);
      const col = hex(DAMAGE_COLORS[f.type] ?? P.ochre);
      const start = now + (flight ? flight.ms + flight.wait : 0);
      const c = flight ?? f;
      out.push({
        g: gr, until: start + 320, update: (t) => {
          if (t < start) return;
          const k = 1 - (start + 320 - t) / 320;
          gr.setDepth(iso(c.x, c.y).y + 5);
          gr.clear();
          gr.fillStyle(col, 0.45 * (1 - k));
          gr.fillPoints(isoCircle(c.x, c.y, f.r * (0.4 + 0.6 * k), 18).map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
        },
      });
      break;
    }
    case 'pulse': {
      const gr = scene.add.graphics().setDepth(-7000);
      world.add(gr);
      const col = hex(f.type === 'bell' ? P.gold : f.type === 'wind' ? P.paper : DAMAGE_COLORS[f.type] ?? P.frost);
      out.push({
        g: gr, until: now + 450, update: (t) => {
          const k = 1 - (now + 450 - t) / 450;
          gr.clear();
          const ring = isoCircle(f.x, f.y, f.r * k, 32).map((p) => new Phaser.Math.Vector2(p.x, p.y));
          gr.fillStyle(col, 0.16 * (1 - k));
          gr.fillPoints(ring, true);
          gr.lineStyle(4, col, 0.8 * (1 - k));
          gr.strokePoints(ring, true);
        },
      });
      break;
    }
    case 'cone':
      (f.type === 'fire' ? flames : wind)(scene, world, f, now, out, from);
      break;
    case 'beam':
      ray(scene, world, f, now, out, from, flight);
      break;
    case 'bite':
      for (const [x, y] of f.pts) slash(scene, world, iso(x, y), hex(DAMAGE_COLORS[f.type] ?? P.paper), f.pts.length === 1 && from?.id !== 'road_saw' && from?.id !== 'thresher', now, out);
      break;
    case 'chain': {
      const gr = scene.add.graphics().setDepth(from?.depth ?? AIR);
      world.add(gr);
      // The bolt's corners once, drawn twice: a wide faint glow and a bright core
      const pts = f.pts.map(([x, y], i) => (i === 0 && from ? from : { x: iso(x, y).x, y: iso(x, y).y - (i === 0 ? 30 : 14) }));
      const bolt = [pts[0]];
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1];
        const b = pts[i];
        for (const k of [0.33, 0.67]) bolt.push({ x: a.x + (b.x - a.x) * k + (Math.random() - 0.5) * 16, y: a.y + (b.y - a.y) * k + (Math.random() - 0.5) * 16 });
        bolt.push(b);
      }
      for (const [w, c, alpha] of [[8, P.teal, 0.35], [3, P.frost, 0.95]] as const) {
        gr.lineStyle(w, hex(c), alpha);
        gr.strokePoints(bolt.map((p) => new Phaser.Math.Vector2(p.x, p.y)));
      }
      out.push({ g: gr, until: now + 140 });
      break;
    }
    case 'death': {
      const c = iso(f.x, f.y);
      const gr = scene.add.graphics().setDepth(c.y);
      world.add(gr);
      out.push({
        g: gr, until: now + 420, update: (t) => {
          const k = 1 - (now + 420 - t) / 420;
          gr.clear();
          gr.fillStyle(hex(P.ink), 0.4 * (1 - k));
          gr.fillEllipse(c.x, c.y - 6 - k * 10, 26 + k * 26, 12 + k * 10);
        },
      });
      break;
    }
    case 'drop': {
      const c = iso(f.x, f.y);
      const gr = scene.add.graphics().setDepth(5500);
      world.add(gr);
      if (f.rarity === 'plan') { blueprint(scene, world, c, now, out); break; }
      const col = hex(RARITY_COLORS[f.rarity]);
      const big = f.rarity === 'epic' || f.rarity === 'legendary';
      out.push({
        g: gr, until: now + 1100, update: (t) => {
          const k = 1 - (now + 1100 - t) / 1100;
          gr.clear();
          const y = c.y - 20 - k * 40;
          const s = big ? 11 : 7;
          gr.fillStyle(col, 1 - k * 0.6);
          gr.lineStyle(2, hex(P.ink), 1 - k);
          gr.fillPoints([new Phaser.Math.Vector2(c.x, y - s), new Phaser.Math.Vector2(c.x + s, y), new Phaser.Math.Vector2(c.x, y + s), new Phaser.Math.Vector2(c.x - s, y)], true);
          gr.strokePoints([new Phaser.Math.Vector2(c.x, y - s), new Phaser.Math.Vector2(c.x + s, y), new Phaser.Math.Vector2(c.x, y + s), new Phaser.Math.Vector2(c.x - s, y)], true);
        },
      });
      break;
    }
    case 'text': {
      const c = iso(f.x, f.y);
      const col = f.tone === 'crit' ? P.ochreLight : f.tone === 'heal' ? P.good : f.tone === 'gold' ? P.gold : P.paper;
      const tx = scene.add.text(c.x, c.y - 40, f.text, { fontFamily: 'Georgia, serif', fontSize: f.tone === 'crit' ? '18px' : '14px', color: col, stroke: P.ink, strokeThickness: 4, resolution: 2 }).setOrigin(0.5).setDepth(7000);
      world.add(tx);
      out.push({ g: tx, until: now + 700, update: (t) => { const k = 1 - (now + 700 - t) / 700; tx.setY(c.y - 40 - k * 24).setAlpha(1 - k); } });
      break;
    }
    default:
      break;
  }
}

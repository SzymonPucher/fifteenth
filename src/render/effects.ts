// Short-lived battle effects (shots, blasts, pulses, chains, deaths, drops, floating text) drawn from core Fx events.
import Phaser from 'phaser';
import type { Fx } from '../core/battle';
import { DAMAGE_COLORS, PALETTE as P, RARITY_COLORS } from '../ui/palette';
import { hex } from './color';
import { iso, isoCircle } from './iso';
import { AIR, type Muzzle } from './machines';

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
  /** The target now, or undefined once it is gone. */
  target: () => { x: number; y: number } | undefined;
}

/** Families whose shots are lobbed in an arc, with the size of what they throw. */
const LOBBED: Record<string, number> = { mortar: 6, tar: 7, rot: 6 };
/** Colour of what is thrown, by family or machine, where the damage type doesn't tell. */
const GOO: Record<string, string> = { tar: P.umber700, glue_mortar: P.paper, rot: P.moss, gilded_rot: P.gold };
/** Families that fire one long flash instead of something that travels. */
const BEAMS = new Set(['sniper', 'mirror', 'chain']);
/** Powder smoke at the muzzle, by family; the machines listed after it burn none. */
const SMOKE: Record<string, number> = { cannon: 1, mortar: 1.15, sniper: 0.7, antiair: 0.6, scarecrow: 0.55, gatling: 0.45 };
const SMOKELESS = new Set(['railgun', 'spotter_tower', 'skyhook']);

/** Milliseconds before a shot arrives; 0 for those that are there at once. */
export const flightTime = (behavior: string): number => (LOBBED[behavior] ? 300 : behavior === 'cannon' ? 130 : 0);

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
  const iron = f.behavior !== 'tar' && f.behavior !== 'rot' && f.type !== 'fire' && f.type !== 'frost';
  const life = fl.ms || (f.behavior === 'sniper' ? 180 : 110);
  const gr = scene.add.graphics().setDepth(from?.depth ?? AIR);
  world.add(gr);
  out.push({
    g: gr, until: now + life, update: (t) => {
      const k = Math.min(1, 1 - (now + life - t) / life);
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

/** Create the visuals for one battle event and push them onto `out`. Events with no visual are ignored. */
export function spawnFx(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Fx, now: number, out: LiveFx[], { from = null, flight = null }: FxLink = {}): void {
  switch (f.k) {
    case 'shot':
      if (flight) shot(scene, world, f, now, out, from, flight);
      break;
    case 'boom': {
      const gr = scene.add.graphics();
      world.add(gr);
      const col = hex(DAMAGE_COLORS[f.type] ?? P.ochre);
      const start = now + (flight?.ms ?? 0);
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
      const col = hex(f.type === 'bell' ? P.gold : DAMAGE_COLORS[f.type] ?? P.frost);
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

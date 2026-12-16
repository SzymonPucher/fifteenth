// Painting a facility's ground: watercolour blooms, terrain features, scatter, the road and its entrance.
// Placeholder art drawn with vector graphics; final art can replace it without touching the scene.
import Phaser from 'phaser';
import { balance, biomeDef, facilityDef } from '../core/content';
import { distToPath, pathOf, pointAt, pointInPoly } from '../core/path';
import type { MapFeature } from '../core/types';
import { PALETTE as P } from '../ui/palette';
import { hex, shade } from './color';
import { iso, isoCircle } from './iso';

interface FeatureLook {
  color: string;
  /** Height of the raised edge in pixels (0 = flat). */
  lift: number;
  alpha?: number;
  /** Texture marks per square tile. */
  marks?: number;
}

const LOOKS: Record<MapFeature['kind'], FeatureLook> = {
  highground: { color: '#5f5a4c', lift: 10 },
  ridge: { color: '#7c9097', lift: 12 },
  canyon: { color: '#5b4d44', lift: 12 },
  dune: { color: '#7a604a', lift: 8 },
  ruins: { color: '#5a5650', lift: 8 },
  crystal: { color: '#5d5072', lift: 10 },
  rock: { color: '#2f2c2a', lift: 7 },
  trees: { color: '#2f3d2a', lift: 6, marks: 1.6 },
  mushrooms: { color: '#4a3550', lift: 4, marks: 1.8 },
  scrap: { color: '#4f4238', lift: 5, marks: 1.6 },
  water: { color: '#2f4a52', lift: 0, alpha: 0.88 },
  ice: { color: '#9fb6bb', lift: 0 },
  lava: { color: '#8a3a22', lift: 0 },
  gears: { color: '#4a4136', lift: 0 },
  reeds: { color: '#3f5446', lift: 0, alpha: 0.8, marks: 2.2 },
  snow: { color: '#c3cfd2', lift: 2, alpha: 0.9 },
  bones: { color: '#6b5f52', lift: 0, alpha: 0.75, marks: 1.6 },
  fog: { color: '#8c86a8', lift: 0, alpha: 0.28, marks: 0.4 },
};

/** Kinds the road crosses on a bridge. */
const BRIDGED = new Set<MapFeature['kind']>(['water', 'lava', 'ice']);

const v2 = (p: { x: number; y: number }) => new Phaser.Math.Vector2(p.x, p.y);

/** Paint the whole map for a facility onto `g` (cleared first). Deterministic per facility. */
export function paintTerrain(g: Phaser.GameObjects.Graphics, fid: string): void {
  const fac = facilityDef(fid);
  const biome = biomeDef(fac.biome);
  g.clear();
  const W = fac.map.width;
  const H = fac.map.height;
  // Ground slab with a dark rim
  const c = [iso(0, 0), iso(W, 0), iso(W, H), iso(0, H)];
  g.fillStyle(hex(P.ink), 1);
  g.fillPoints([c[0], c[1], { x: c[1].x, y: c[1].y + 18 }, { x: c[2].x, y: c[2].y + 18 }, { x: c[3].x, y: c[3].y + 18 }, c[3]].map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
  g.fillStyle(hex(biome.colors.ground), 1);
  g.fillPoints(c.map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
  // Watercolor blooms: many soft translucent blobs
  const rnd = new Phaser.Math.RandomDataGenerator([fid]);
  const area = (W * H) / 468; // scatter scales with map size
  for (let i = 0; i < 260 * area; i++) {
    const x = rnd.realInRange(0.5, W - 0.5);
    const y = rnd.realInRange(0.5, H - 0.5);
    const r = rnd.realInRange(0.4, 1.8);
    const col = rnd.pick([biome.colors.ground2, biome.colors.ground2, P.ink, biome.colors.accent]);
    g.fillStyle(hex(col), col === P.ink ? 0.05 : col === biome.colors.accent ? 0.04 : 0.18);
    const pts = isoCircle(x, y, Math.min(r, x, y, W - x, H - y), 14);
    g.fillPoints(pts.map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
  }
  // Terrain features
  for (const f of fac.map.features) drawFeature(g, f, rnd);
  // Ground scatter: grass tufts, pebbles and the odd shrub, kept off the road
  const path = pathOf(fac.map);
  for (let i = 0; i < 220 * area; i++) {
    const x = rnd.realInRange(0.4, W - 0.4);
    const y = rnd.realInRange(0.4, H - 0.4);
    if (distToPath(path, x, y) < balance().pathWidth * 0.75) continue;
    if (fac.map.features.some((f) => pointInPoly(x, y, f.poly))) continue;
    const q = iso(x, y);
    const kind = rnd.between(0, 9);
    if (kind < 6) {
      g.lineStyle(1.4, hex(shade(biome.colors.ground2, 0.75)), 0.8);
      for (let k = -1; k <= 1; k++) g.lineBetween(q.x + k * 2, q.y, q.x + k * 3.2, q.y - 5 - (k === 0 ? 2 : 0));
    } else if (kind < 9) {
      g.fillStyle(hex(P.ink), 0.25);
      g.fillEllipse(q.x + 1, q.y + 1, 6, 3);
      g.fillStyle(hex(shade(biome.colors.ground2, 1.25)), 0.9);
      g.fillEllipse(q.x, q.y, 5, 2.6);
    } else {
      g.fillStyle(hex(P.ink), 0.2);
      g.fillEllipse(q.x, q.y + 2, 12, 5);
      g.fillStyle(hex(shade(biome.colors.accent, 0.7)), 0.85);
      g.fillCircle(q.x - 2, q.y - 3, 4);
      g.fillCircle(q.x + 3, q.y - 2, 3.5);
      g.fillStyle(hex(biome.colors.accent), 0.7);
      g.fillCircle(q.x, q.y - 5, 3);
    }
  }
  // Road: quads per segment plus joints
  const half = balance().pathWidth / 2;
  for (const pass of [{ w: half + 0.12, col: P.ink, a: 0.5 }, { w: half, col: biome.colors.path, a: 1 }]) {
    g.fillStyle(hex(pass.col), pass.a);
    for (let i = 1; i < path.pts.length; i++) {
      const [ax, ay] = path.pts[i - 1];
      const [bx, by] = path.pts[i];
      const l = Math.hypot(bx - ax, by - ay) || 1;
      const nx = (-(by - ay) / l) * pass.w;
      const ny = ((bx - ax) / l) * pass.w;
      const quad = [iso(ax + nx, ay + ny), iso(bx + nx, by + ny), iso(bx - nx, by - ny), iso(ax - nx, ay - ny)];
      g.fillPoints(quad.map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
    }
    for (const [x, y] of path.pts) g.fillPoints(isoCircle(x, y, pass.w, 16).map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
  }
  // Ruts and stones along the road
  for (let s = 0.5; s < path.length; s += 0.9) {
    const p = pointAt(path, s);
    const off = rnd.realInRange(-half * 0.7, half * 0.7);
    const q = iso(p.x + off * 0.5, p.y - off * 0.5);
    g.fillStyle(hex(P.ink), 0.12);
    g.fillEllipse(q.x, q.y, rnd.realInRange(4, 9), rnd.realInRange(2, 4));
  }
  drawBridges(g, fac.map.features, path, half);
  // Entrance marker
  const s0 = iso(path.pts[0][0], path.pts[0][1]);
  g.fillStyle(hex(P.blood), 0.6);
  g.fillTriangle(s0.x - 10, s0.y - 6, s0.x + 10, s0.y - 6, s0.x, s0.y + 10);
}

function drawFeature(g: Phaser.GameObjects.Graphics, f: MapFeature, rnd: Phaser.Math.RandomDataGenerator): void {
  const look = LOOKS[f.kind];
  const col = look.color;
  const lift = look.lift;
  const pts = f.poly.map(([x, y]) => iso(x, y));
  if (lift) {
    g.fillStyle(hex(shade(col, 0.55)), 1);
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i];
      const b = pts[(i + 1) % pts.length];
      g.fillPoints([a, b, { x: b.x, y: b.y - lift }, { x: a.x, y: a.y - lift }].map(v2), true);
    }
  }
  const top = pts.map((p) => v2({ x: p.x, y: p.y - lift }));
  g.fillStyle(hex(col), look.alpha ?? 1);
  g.fillPoints(top, true);
  if (f.kind !== 'fog') {
    g.lineStyle(2, hex(P.ink), f.buildable ? 0.35 : 0.6);
    g.strokePoints(top, true);
  }
  // Texture marks
  const xs = f.poly.map((p) => p[0]);
  const ys = f.poly.map((p) => p[1]);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const n = Math.round((x1 - x0) * (y1 - y0) * (look.marks ?? 1.2));
  for (let i = 0; i < n; i++) {
    const x = rnd.realInRange(x0, x1);
    const y = rnd.realInRange(y0, y1);
    if (!pointInPoly(x, y, f.poly)) continue;
    const q = iso(x, y);
    q.y -= lift;
    drawMark(g, f.kind, col, q, rnd);
  }
}

function drawMark(g: Phaser.GameObjects.Graphics, kind: MapFeature['kind'], col: string, q: { x: number; y: number }, rnd: Phaser.Math.RandomDataGenerator): void {
  switch (kind) {
    case 'trees': {
      const h = rnd.realInRange(16, 26);
      g.fillStyle(hex(P.ink), 0.25);
      g.fillEllipse(q.x + 3, q.y + 1, 14, 5);
      g.fillStyle(hex(shade(col, rnd.realInRange(1.1, 1.5))), 0.95);
      g.fillTriangle(q.x - 7, q.y, q.x + 7, q.y, q.x, q.y - h);
      break;
    }
    case 'mushrooms': {
      g.fillStyle(hex('#d8cdb8'), 0.8);
      g.fillRect(q.x - 1, q.y - 6, 2, 6);
      g.fillStyle(hex(rnd.pick(['#9a5a8a', '#b0705a', '#7a6aa0'])), 0.95);
      g.fillEllipse(q.x, q.y - 7, rnd.realInRange(7, 12), 5);
      break;
    }
    case 'scrap':
      g.fillStyle(hex(rnd.pick(['#6b5a48', '#3d342c', '#7a6a50'])), 0.9);
      g.fillRect(q.x - 4, q.y - 5, rnd.realInRange(5, 10), rnd.realInRange(3, 6));
      break;
    case 'reeds':
      g.lineStyle(1.4, hex('#7f9a6a'), 0.85);
      for (let k = -1; k <= 1; k++) g.lineBetween(q.x + k * 2.5, q.y, q.x + k * 3.5, q.y - rnd.realInRange(8, 14));
      break;
    case 'bones':
      g.lineStyle(2, hex('#d9cdb2'), 0.8);
      g.lineBetween(q.x - 5, q.y - 2, q.x + 5, q.y + 2);
      g.fillStyle(hex('#d9cdb2'), 0.8);
      g.fillCircle(q.x - 5, q.y - 2, 1.8);
      g.fillCircle(q.x + 5, q.y + 2, 1.8);
      break;
    case 'fog':
      g.fillStyle(hex('#c8c2e0'), 0.1);
      g.fillEllipse(q.x, q.y, rnd.realInRange(30, 60), rnd.realInRange(12, 22));
      break;
    case 'snow':
      g.fillStyle(hex('#ffffff'), 0.5);
      g.fillCircle(q.x, q.y, 1.4);
      break;
    case 'water':
      g.lineStyle(1.5, hex(P.tealLight), 0.35);
      g.lineBetween(q.x - 8, q.y, q.x + 8, q.y);
      break;
    case 'lava':
      g.fillStyle(hex(P.ochre), 0.5);
      g.fillEllipse(q.x, q.y, 8, 4);
      break;
    case 'gears':
      g.lineStyle(2, hex(P.ochre), 0.4);
      g.strokeCircle(q.x, q.y, 6);
      break;
    case 'ice':
    case 'crystal':
      g.lineStyle(1.5, hex(P.frost), 0.5);
      g.lineBetween(q.x - 5, q.y - 3, q.x + 5, q.y + 3);
      break;
    default:
      g.fillStyle(hex(shade(col, 1.25)), 0.35);
      g.fillEllipse(q.x, q.y, 6, 3);
  }
}

/** Planks and rails where the road crosses water, lava or ice. */
function drawBridges(g: Phaser.GameObjects.Graphics, features: MapFeature[], path: ReturnType<typeof pathOf>, half: number): void {
  const rivers = features.filter((f) => BRIDGED.has(f.kind) && !f.buildable);
  for (let s = 0; s < path.length; s += 0.35) {
    const p = pointAt(path, s);
    if (!rivers.some((f) => pointInPoly(p.x, p.y, f.poly))) continue;
    const q = pointAt(path, Math.min(path.length, s + 0.01));
    const dx = q.x - p.x;
    const dy = q.y - p.y;
    const l = Math.hypot(dx, dy) || 1;
    const nx = (-dy / l) * (half + 0.15);
    const ny = (dx / l) * (half + 0.15);
    const a = iso(p.x + nx, p.y + ny);
    const b = iso(p.x - nx, p.y - ny);
    g.lineStyle(3, hex('#6b4f36'), 1);
    g.lineBetween(a.x, a.y, b.x, b.y);
    g.fillStyle(hex(P.ink), 0.8);
    g.fillCircle(a.x, a.y - 2, 2);
    g.fillCircle(b.x, b.y - 2, 2);
  }
}

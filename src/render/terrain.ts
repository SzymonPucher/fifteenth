// Painting a facility's ground: watercolour blooms, terrain features, scatter, the road and its entrance.
// Placeholder art drawn with vector graphics; final art can replace it without touching the scene.
import Phaser from 'phaser';
import { balance, biomeDef, facilityDef } from '../core/content';
import { distToPath, pathOf, pointAt, pointInPoly } from '../core/path';
import type { MapFeature } from '../core/types';
import { PALETTE as P } from '../ui/palette';
import { hex, shade } from './color';
import { iso, isoCircle } from './iso';

const FEATURE_COLORS: Record<MapFeature['kind'], string> = {
  highground: '#5f5a4c', rock: '#2f2c2a', water: '#2f4a52', ridge: '#7c9097', canyon: '#5b4d44', dune: '#7a604a',
  trees: '#2f3d2a', ice: '#9fb6bb', lava: '#8a3a22', gears: '#4a4136', ruins: '#5a5650', crystal: '#5d5072',
};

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
  for (let i = 0; i < 260; i++) {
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
  for (let i = 0; i < 170; i++) {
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
  // Entrance marker
  const s0 = iso(path.pts[0][0], path.pts[0][1]);
  g.fillStyle(hex(P.blood), 0.6);
  g.fillTriangle(s0.x - 10, s0.y - 6, s0.x + 10, s0.y - 6, s0.x, s0.y + 10);
}

function drawFeature(g: Phaser.GameObjects.Graphics, f: MapFeature, rnd: Phaser.Math.RandomDataGenerator): void {
  const col = FEATURE_COLORS[f.kind];
  const raised = f.kind === 'highground' || f.kind === 'ridge' || f.kind === 'canyon' || f.kind === 'dune' || f.kind === 'ruins' || f.kind === 'crystal';
  const lift = raised ? 10 : f.kind === 'rock' || f.kind === 'trees' ? 6 : 0;
  const pts = f.poly.map(([x, y]) => iso(x, y));
  if (lift) {
    g.fillStyle(hex(shade(col, 0.55)), 1);
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i];
      const b = pts[(i + 1) % pts.length];
      g.fillPoints([a, b, { x: b.x, y: b.y - lift }, { x: a.x, y: a.y - lift }].map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
    }
  }
  g.fillStyle(hex(col), f.kind === 'water' ? 0.85 : 1);
  g.fillPoints(pts.map((p) => new Phaser.Math.Vector2(p.x, p.y - lift)), true);
  g.lineStyle(2, hex(P.ink), 0.5);
  g.strokePoints(pts.map((p) => new Phaser.Math.Vector2(p.x, p.y - lift)), true);
  // Texture marks
  const xs = f.poly.map((p) => p[0]);
  const ys = f.poly.map((p) => p[1]);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const n = Math.round((x1 - x0) * (y1 - y0) * 1.2);
  for (let i = 0; i < n; i++) {
    const x = rnd.realInRange(x0, x1);
    const y = rnd.realInRange(y0, y1);
    if (!pointInPoly(x, y, f.poly)) continue;
    const q = iso(x, y);
    if (f.kind === 'trees') {
      g.fillStyle(hex(shade(col, 1.3)), 0.9);
      g.fillTriangle(q.x - 7, q.y - lift, q.x + 7, q.y - lift, q.x, q.y - lift - 22);
    } else if (f.kind === 'water') {
      g.lineStyle(1.5, hex(P.tealLight), 0.35);
      g.lineBetween(q.x - 8, q.y, q.x + 8, q.y);
    } else if (f.kind === 'lava') {
      g.fillStyle(hex(P.ochre), 0.5);
      g.fillEllipse(q.x, q.y, 8, 4);
    } else if (f.kind === 'gears') {
      g.lineStyle(2, hex(P.ochre), 0.4);
      g.strokeCircle(q.x, q.y - lift, 6);
    } else if (f.kind === 'ice' || f.kind === 'crystal') {
      g.lineStyle(1.5, hex(P.frost), 0.5);
      g.lineBetween(q.x - 5, q.y - lift - 3, q.x + 5, q.y - lift + 3);
    } else {
      g.fillStyle(hex(shade(col, 1.25)), 0.35);
      g.fillEllipse(q.x, q.y - lift, 6, 3);
    }
  }
}

// Path geometry: a polyline that enemies follow, measured by distance s from the start.
import type { MapDef } from './types';

export interface PathGeom {
  pts: [number, number][];
  cum: number[]; // cumulative length at each point
  length: number;
}

const cache = new WeakMap<MapDef, PathGeom>();

export function pathOf(map: MapDef): PathGeom {
  let g = cache.get(map);
  if (g) return g;
  const pts = map.path;
  const cum = [0];
  for (let i = 1; i < pts.length; i++) {
    cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  }
  g = { pts, cum, length: cum[cum.length - 1] };
  cache.set(map, g);
  return g;
}

export function pointAt(g: PathGeom, s: number): { x: number; y: number } {
  if (s <= 0) return { x: g.pts[0][0], y: g.pts[0][1] };
  if (s >= g.length) {
    const p = g.pts[g.pts.length - 1];
    return { x: p[0], y: p[1] };
  }
  // binary search the segment
  let lo = 0;
  let hi = g.cum.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (g.cum[mid] <= s) lo = mid;
    else hi = mid;
  }
  const t = (s - g.cum[lo]) / (g.cum[hi] - g.cum[lo] || 1);
  return {
    x: g.pts[lo][0] + (g.pts[hi][0] - g.pts[lo][0]) * t,
    y: g.pts[lo][1] + (g.pts[hi][1] - g.pts[lo][1]) * t,
  };
}

/** Direction of travel at s, as a unit vector. */
export function dirAt(g: PathGeom, s: number): { x: number; y: number } {
  let i = 1;
  while (i < g.cum.length - 1 && g.cum[i] < s) i++;
  const dx = g.pts[i][0] - g.pts[i - 1][0];
  const dy = g.pts[i][1] - g.pts[i - 1][1];
  const l = Math.hypot(dx, dy) || 1;
  return { x: dx / l, y: dy / l };
}

/** Closest point on the path to (x, y): distance to it and its s. */
export function nearestOnPath(g: PathGeom, x: number, y: number): { dist: number; s: number } {
  let best = Infinity;
  let bestS = 0;
  for (let i = 1; i < g.pts.length; i++) {
    const [ax, ay] = g.pts[i - 1];
    const [bx, by] = g.pts[i];
    const dx = bx - ax;
    const dy = by - ay;
    const l2 = dx * dx + dy * dy || 1;
    let t = ((x - ax) * dx + (y - ay) * dy) / l2;
    t = Math.max(0, Math.min(1, t));
    const px = ax + dx * t;
    const py = ay + dy * t;
    const d = Math.hypot(x - px, y - py);
    if (d < best) {
      best = d;
      bestS = g.cum[i - 1] + Math.sqrt(l2) * t;
    }
  }
  return { dist: best, s: bestS };
}

/** Distance from a point to the path, also used for footprint checks. */
export function distToPath(g: PathGeom, x: number, y: number): number {
  return nearestOnPath(g, x, y).dist;
}

const boxes = new WeakMap<[number, number][], [number, number, number, number]>();

function boxOf(poly: [number, number][]): [number, number, number, number] {
  let b = boxes.get(poly);
  if (!b) {
    b = [Infinity, Infinity, -Infinity, -Infinity];
    for (const [x, y] of poly) b = [Math.min(b[0], x), Math.min(b[1], y), Math.max(b[2], x), Math.max(b[3], y)];
    boxes.set(poly, b);
  }
  return b;
}

export function pointInPoly(x: number, y: number, poly: [number, number][]): boolean {
  const [x0, y0, x1, y1] = boxOf(poly);
  if (x < x0 || y < y0 || x > x1 || y > y1) return false;
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i];
    const [xj, yj] = poly[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi || 1e-9) + xi) inside = !inside;
  }
  return inside;
}

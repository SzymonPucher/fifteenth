// Free placement with footprints, the range rule, terrain and the path corridor.
import { balance, facilityDef, machineDef } from './content';
import { nearestOnPath, pathOf, pointAt, pointInPoly } from './path';
import { machineStats } from './stats';
import type { FacilityState, Machine } from './types';

export interface PlaceCheck {
  ok: boolean;
  reason?: string;
  x: number;
  y: number;
  pathS?: number;
}

export const ON_PATH_GAP = 0.9;

function rectOverlap(a: { x: number; y: number; w: number; h: number }, b: { x: number; y: number; w: number; h: number }): boolean {
  const eps = 1e-6;
  return Math.abs(a.x - b.x) * 2 < a.w + b.w - eps && Math.abs(a.y - b.y) * 2 < a.h + b.h - eps;
}

export function checkPlacement(fs: FacilityState, machine: Machine, x: number, y: number, day: number): PlaceCheck {
  const fac = facilityDef(fs.id);
  const map = fac.map;
  const g = pathOf(map);
  const d = machineDef(machine.defId);
  const b = balance();

  if (d.placement === 'on') {
    const near = nearestOnPath(g, x, y);
    if (near.dist > 1.2) return { ok: false, reason: 'Must be placed on the road', x, y };
    const s = near.s;
    if (s < 2) return { ok: false, reason: 'Too close to where enemies enter', x, y };
    if (s > g.length - 1.5) return { ok: false, reason: 'Too close to the base', x, y };
    const p = pointAt(g, s);
    if (p.x < 0.3 || p.y < 0.3 || p.x > map.width - 0.3 || p.y > map.height - 0.3) return { ok: false, reason: 'Off the map', x, y };
    for (const o of fs.machines) {
      if (o.uid === machine.uid || !o.pos) continue;
      if (machineDef(o.defId).placement !== 'on') continue;
      if (Math.abs((o.pathS ?? 0) - s) < ON_PATH_GAP) return { ok: false, reason: 'Too close to another road machine', x: p.x, y: p.y, pathS: s };
    }
    return { ok: true, x: p.x, y: p.y, pathS: s };
  }

  const w = d.footprint.w;
  const h = d.footprint.h;
  if (x - w / 2 < 0 || y - h / 2 < 0 || x + w / 2 > map.width || y + h / 2 > map.height) {
    return { ok: false, reason: 'Off the map', x, y };
  }
  // Sample the footprint: corners, edge midpoints and center.
  const samples: [number, number][] = [];
  for (const fx of [-0.5, 0, 0.5]) for (const fy of [-0.5, 0, 0.5]) samples.push([x + fx * w, y + fy * h]);
  const half = b.pathWidth / 2;
  for (const [sx, sy] of samples) {
    if (nearestOnPath(g, sx, sy).dist < half) return { ok: false, reason: 'Blocks the road (attack machines go beside it)', x, y };
  }
  const end = g.pts[g.pts.length - 1];
  if (Math.hypot(x - end[0], y - end[1]) < 1.6) return { ok: false, reason: 'Too close to the base', x, y };
  for (const f of map.features) {
    if (f.buildable) continue;
    for (const [sx, sy] of samples) {
      if (pointInPoly(sx, sy, f.poly)) return { ok: false, reason: `Can't build on ${f.kind}`, x, y };
    }
  }
  const me = { x, y, w, h };
  for (const o of fs.machines) {
    if (o.uid === machine.uid || !o.pos) continue;
    const od = machineDef(o.defId);
    if (od.placement !== 'off') continue;
    if (rectOverlap(me, { x: o.pos.x, y: o.pos.y, w: od.footprint.w, h: od.footprint.h })) return { ok: false, reason: 'Overlaps another machine', x, y };
  }
  // Range rule: the machine's range must reach the road.
  const st = machineStats({ ...machine, pos: { x, y } }, fs.id, day);
  if (nearestOnPath(g, x, y).dist > st.range) return { ok: false, reason: "Its range doesn't reach the road", x, y };
  return { ok: true, x, y };
}

/** Candidate spots for bots: a grid scan of valid positions for a machine, best coverage first. */
export function candidateSpots(fs: FacilityState, machine: Machine, day: number, step = 0.5): { x: number; y: number; pathS?: number; cover: number }[] {
  const fac = facilityDef(fs.id);
  const g = pathOf(fac.map);
  const d = machineDef(machine.defId);
  const out: { x: number; y: number; pathS?: number; cover: number }[] = [];
  if (d.placement === 'on') {
    for (let s = 2.5; s < g.length - 2; s += 0.5) {
      const p = pointAt(g, s);
      const c = checkPlacement(fs, machine, p.x, p.y, day);
      if (c.ok) out.push({ x: c.x, y: c.y, pathS: c.pathS, cover: s / g.length });
    }
    return out;
  }
  const st0 = machineStats({ ...machine, pos: null }, fs.id, day);
  for (let x = 0.5; x < fac.map.width; x += step) {
    for (let y = 0.5; y < fac.map.height; y += step) {
      const c = checkPlacement(fs, machine, x, y, day);
      if (!c.ok) continue;
      const st = machineStats({ ...machine, pos: { x, y } }, fs.id, day);
      out.push({ x, y, cover: pathCoverage(fs.id, x, y, st.range, st0.minRange ?? 0) });
    }
  }
  out.sort((a, b) => b.cover - a.cover);
  return out;
}

/** Length of road within range of a point. */
export function pathCoverage(facilityId: string, x: number, y: number, range: number, minRange = 0): number {
  const g = pathOf(facilityDef(facilityId).map);
  let n = 0;
  for (let s = 0; s < g.length; s += 0.25) {
    const p = pointAt(g, s);
    const d = Math.hypot(p.x - x, p.y - y);
    if (d <= range && d >= minRange) n += 0.25 * (0.6 + 0.4 * (s / g.length));
  }
  return n;
}

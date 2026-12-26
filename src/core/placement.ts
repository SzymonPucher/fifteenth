// Free placement with footprints, the range rule, terrain and the path corridor.
import { L } from '../i18n';
import { word } from '../i18n/words';
import { balance, facilityDef, machineDef } from './content';
import { nearestOnPath, pathOf, pointAt, pointInPoly } from './path';
import type { Battle } from './battle/model';
import { isBlocker } from './state';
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

/** During a wave, `bt` tells which road machines are smashed: another may take their place. */
export function checkPlacement(fs: FacilityState, machine: Machine, x: number, y: number, day: number, bt?: Battle): PlaceCheck {
  const fac = facilityDef(fs.id);
  const map = fac.map;
  const g = pathOf(map);
  const d = machineDef(machine.defId);

  if (d.placement === 'on') {
    const near = nearestOnPath(g, x, y);
    if (near.dist > 1.2) return { ok: false, reason: L('Must be placed on the road', 'Musi stać na drodze'), x, y };
    const s = near.s;
    if (s < 2) return { ok: false, reason: L('Too close to where enemies enter', 'Za blisko wejścia wrogów'), x, y };
    if (s > g.length - 1.5) return { ok: false, reason: L('Too close to the base', 'Za blisko bazy'), x, y };
    const p = pointAt(g, s);
    if (p.x < 0.3 || p.y < 0.3 || p.x > map.width - 0.3 || p.y > map.height - 0.3) return { ok: false, reason: L('Off the map', 'Poza mapą'), x, y };
    for (const o of fs.machines) {
      if (o.uid === machine.uid || !o.pos) continue;
      if (machineDef(o.defId).placement !== 'on') continue;
      if (isBlocker(machineDef(o.defId)) && bt?.machines.some((b) => b.uid === o.uid && b.dead)) continue;
      if (Math.abs((o.pathS ?? 0) - s) < ON_PATH_GAP) return { ok: false, reason: L('Too close to another road machine', 'Za blisko innej maszyny na drodze'), x: p.x, y: p.y, pathS: s };
    }
    return { ok: true, x: p.x, y: p.y, pathS: s };
  }

  const blocked = staticBlock(fs.id, d.footprint.w, d.footprint.h, x, y);
  if (blocked) return { ok: false, reason: blocked, x, y };
  return checkAgainstMachines(fs, machine, x, y, day);
}

/** Why a footprint can never go here on this map (edges, road, base, terrain), or null. Depends only on the map. */
function staticBlock(facilityId: string, w: number, h: number, x: number, y: number): string | null {
  const map = facilityDef(facilityId).map;
  const g = pathOf(map);
  const b = balance();
  if (x - w / 2 < 0 || y - h / 2 < 0 || x + w / 2 > map.width || y + h / 2 > map.height) {
    return L('Off the map', 'Poza mapą');
  }
  // Sample the footprint: corners, edge midpoints and center.
  const samples: [number, number][] = [];
  for (const fx of [-0.5, 0, 0.5]) for (const fy of [-0.5, 0, 0.5]) samples.push([x + fx * w, y + fy * h]);
  const half = b.pathWidth / 2;
  for (const [sx, sy] of samples) {
    if (nearestOnPath(g, sx, sy).dist < half) return L('Blocks the road (attack machines go beside it)', 'Blokuje drogę (maszyny bojowe stawia się obok)');
  }
  const end = g.pts[g.pts.length - 1];
  if (Math.hypot(x - end[0], y - end[1]) < 1.6) return L('Too close to the base', 'Za blisko bazy');
  for (const f of map.features) {
    if (f.buildable) continue;
    for (const [sx, sy] of samples) {
      if (pointInPoly(sx, sy, f.poly)) return L(`Can't build on ${f.kind}`, `Nie można budować na ${word(f.kind)}`);
    }
  }
  return null;
}

/** The parts of a placement check that depend on other machines and on the machine's own range. */
function checkAgainstMachines(fs: FacilityState, machine: Machine, x: number, y: number, day: number): PlaceCheck {
  const g = pathOf(facilityDef(fs.id).map);
  const d = machineDef(machine.defId);
  const w = d.footprint.w;
  const h = d.footprint.h;
  const me = { x, y, w, h };
  for (const o of fs.machines) {
    if (o.uid === machine.uid || !o.pos) continue;
    const od = machineDef(o.defId);
    if (od.placement !== 'off') continue;
    if (rectOverlap(me, { x: o.pos.x, y: o.pos.y, w: od.footprint.w, h: od.footprint.h })) return { ok: false, reason: L('Overlaps another machine', 'Nachodzi na inną maszynę'), x, y };
  }
  // Range rule: the machine's range must reach the road.
  const st = machineStats({ ...machine, pos: { x, y } }, fs, day);
  if (nearestOnPath(g, x, y).dist > st.range) return { ok: false, reason: L("Its range doesn't reach the road", 'Zasięg nie sięga drogi'), x, y };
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
  const st0 = machineStats({ ...machine, pos: null }, fs, day);
  // Cheap pre-filter: terrain can stretch range a little, never by half.
  const reach = st0.range * 1.5 + 1;
  for (const [x, y, dist] of freeGrid(fs.id, d.footprint.w, d.footprint.h, step)) {
    if (dist > reach) continue;
    const c = checkAgainstMachines(fs, machine, x, y, day);
    if (!c.ok) continue;
    const st = machineStats({ ...machine, pos: { x, y } }, fs, day);
    out.push({ x, y, cover: pathCoverage(fs.id, x, y, st.range, st0.minRange ?? 0) });
  }
  out.sort((a, b) => b.cover - a.cover);
  return out;
}

const gridCache = new Map<string, [number, number, number][]>();

/** Grid points where a footprint fits on the map itself, with each one's distance to the road. Cached per map and size. */
function freeGrid(facilityId: string, w: number, h: number, step: number): [number, number, number][] {
  const key = `${facilityId}|${w}|${h}|${step}`;
  let pts = gridCache.get(key);
  if (pts) return pts;
  const map = facilityDef(facilityId).map;
  const g = pathOf(map);
  pts = [];
  for (let x = 0.5; x < map.width; x += step) {
    for (let y = 0.5; y < map.height; y += step) {
      if (!staticBlock(facilityId, w, h, x, y)) pts.push([x, y, nearestOnPath(g, x, y).dist]);
    }
  }
  gridCache.set(key, pts);
  return pts;
}

/** Road length within range of a point, weighted towards the base end (later road matters more). */
export function pathCoverage(facilityId: string, x: number, y: number, range: number, minRange = 0): number {
  const g = pathOf(facilityDef(facilityId).map);
  // Weighted length of the stretch [t1, t2] of segment i, where s = cum[i] + t.
  const weighted = (s0: number, t1: number, t2: number) => 0.6 * (t2 - t1) + (0.4 / g.length) * (s0 * (t2 - t1) + (t2 * t2 - t1 * t1) / 2);
  let n = 0;
  for (let i = 1; i < g.pts.length; i++) {
    const [ax, ay] = g.pts[i - 1];
    const [bx, by] = g.pts[i];
    const len = g.cum[i] - g.cum[i - 1];
    if (len <= 0) continue;
    const ux = (bx - ax) / len;
    const uy = (by - ay) / len;
    const tc = (x - ax) * ux + (y - ay) * uy; // closest point along the segment
    const h2 = (x - ax - tc * ux) ** 2 + (y - ay - tc * uy) ** 2;
    if (h2 > range * range) continue;
    const span = (r: number) => Math.sqrt(Math.max(0, r * r - h2));
    const outer = span(range);
    const t1 = Math.max(0, tc - outer);
    const t2 = Math.min(len, tc + outer);
    if (t2 <= t1) continue;
    n += weighted(g.cum[i - 1], t1, t2);
    if (minRange > 0 && h2 < minRange * minRange) {
      const inner = span(minRange);
      const u1 = Math.max(0, tc - inner);
      const u2 = Math.min(len, tc + inner);
      if (u2 > u1) n -= weighted(g.cum[i - 1], u1, u2);
    }
  }
  return n;
}

// How machines turn and which picture of their sheet shows: the sums behind machines.ts, without any drawing.
import { facilityDef, machineDef } from '../core/content';
import { nearestOnPath, pathOf, pointAt } from '../core/path';
import type { MachineSheet } from './assets';

export const TAU = Math.PI * 2;
/** Seconds a fast gun keeps spinning after its last shot. */
const SPIN = 0.35;
const wrap = (a: number): number => a - TAU * Math.round(a / TAU);

/** Nearest of `n` evenly spaced pictures for an angle on the map (0 along +x, growing toward +y). */
export function facing(angle: number, n: number): number {
  return ((Math.round((angle / TAU) * n) % n) + n) % n;
}

/** Turn toward `aim` by the shorter way: quick over a wide angle, easing in at the end, never past it. */
export function turnToward(angle: number, aim: number, rate: number, dt: number): number {
  const d = wrap(aim - angle);
  const step = Math.min(rate, 1 + 7 * Math.abs(d)) * dt;
  return angle + (Math.abs(d) <= step ? d : Math.sign(d) * step);
}

/** Column of a sheet to show: the idle loop, or the firing frame for the time since the last shot. */
export function sheetColumn(sh: Pick<MachineSheet, 'idle' | 'idleTime' | 'fire' | 'end' | 'loop'>, since: number, clock: number): number {
  if (sh.fire.length && since < (sh.loop ? SPIN : sh.end)) {
    const t = sh.loop ? clock % sh.end : since;
    let i = 0;
    while (i + 1 < sh.fire.length && sh.fire[i + 1] <= t) i++;
    return sh.idle + i;
  }
  return sh.idle > 1 ? Math.floor(((clock / sh.idleTime) % 1) * sh.idle) : 0;
}

/** How much of a shot's jolt is left after `since` seconds: all of it at once, then easing back. */
export function recoil(since: number, seconds: number): number {
  return since < seconds ? (1 - since / seconds) ** 2 : 0;
}

/** Where a machine looks while it waits: down the road, at the first stretch the attackers cross within its reach. */
export function restAngle(fid: string, id: string, x: number, y: number): number {
  const path = pathOf(facilityDef(fid).map);
  const range = machineDef(id).range;
  let at = nearestOnPath(path, x, y).s;
  for (let s = 0; s < path.length; s += 0.5) {
    const p = pointAt(path, s);
    const d = Math.hypot(p.x - x, p.y - y);
    if (d <= range && d > 0.4) { at = s; break; }
  }
  const p = pointAt(path, at);
  return Math.atan2(p.y - y, p.x - x);
}

/** Slightly-isometric projection (2:1 diamonds). Tile (c, r) spans [c, c+1] x [r, r+1] in tile space. */
export const TILE_W = 72;
export const TILE_H = 36;
export const ELEV_PX = 16;

export interface Pt {
  x: number;
  y: number;
}

/** Tile-space point (u, v) at elevation z -> world pixels. */
export function project(u: number, v: number, z = 0): Pt {
  return { x: (u - v) * (TILE_W / 2), y: (u + v) * (TILE_H / 2) - z * ELEV_PX };
}

/** World pixels (ground plane) -> fractional tile-space coordinates. */
export function unproject(x: number, y: number): { u: number; v: number } {
  const a = x / (TILE_W / 2);
  const b = y / (TILE_H / 2);
  return { u: (a + b) / 2, v: (b - a) / 2 };
}

export function tileCenter(c: number, r: number, z = 0): Pt {
  return project(c + 0.5, r + 0.5, z);
}

/** Painter's-order depth key: bigger draws later (in front). */
export function depthKey(c: number, r: number, w = 1, h = 1, z = 0): number {
  return (c + w + r + h) * 100 + z;
}

/** Diamond outline of a footprint, flat array for Graphics.poly. */
export function footprintPoly(c: number, r: number, w = 1, h = 1, z = 0): number[] {
  const a = project(c, r, z), b = project(c + w, r, z), d = project(c + w, r + h, z), e = project(c, r + h, z);
  return [a.x, a.y, b.x, b.y, d.x, d.y, e.x, e.y];
}

/** Deterministic hash for per-tile painterly variation. */
export function hash2(a: number, b: number, s = 0): number {
  let h = (a * 374761393 + b * 668265263 + s * 2147483647) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

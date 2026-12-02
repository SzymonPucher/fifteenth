import { MAP } from '../data/map';
import { BUILDINGS, type BuildingId } from '../data/buildings';
import { Terrain, type GridState, type Vec2 } from './types';

export function idx(grid: GridState, c: number, r: number): number {
  return r * grid.cols + c;
}

export function inBounds(grid: GridState, c: number, r: number): boolean {
  return c >= 0 && r >= 0 && c < grid.cols && r < grid.rows;
}

export function terrainAt(grid: GridState, c: number, r: number): Terrain {
  return grid.terrain[idx(grid, c, r)] as Terrain;
}

function inRect(c: number, r: number, rect: readonly number[]): boolean {
  return c >= rect[0] && r >= rect[1] && c <= rect[2] && r <= rect[3];
}

export function expandPath(waypoints: Vec2[]): Vec2[] {
  const out: Vec2[] = [];
  for (let i = 0; i < waypoints.length - 1; i++) {
    const [c0, r0] = waypoints[i];
    const [c1, r1] = waypoints[i + 1];
    const steps = Math.max(Math.abs(c1 - c0), Math.abs(r1 - r0));
    const dc = Math.sign(c1 - c0);
    const dr = Math.sign(r1 - r0);
    for (let s = 0; s < steps; s++) out.push([c0 + dc * s, r0 + dr * s]);
  }
  out.push(waypoints[waypoints.length - 1]);
  return out;
}

export function createGrid(): GridState {
  const { cols, rows } = MAP;
  const n = cols * rows;
  const grid: GridState = {
    cols,
    rows,
    terrain: new Array(n).fill(Terrain.Grass),
    elevation: new Array(n).fill(0),
    occupancy: new Array(n).fill(0),
    path: expandPath(MAP.path),
  };
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const i = idx(grid, c, r);
      if (inRect(c, r, MAP.city)) grid.terrain[i] = Terrain.City;
      else if (inRect(c, r, MAP.factory)) grid.terrain[i] = Terrain.Yard;
      else if (inRect(c, r, MAP.wilds)) grid.terrain[i] = Terrain.Wilds;
      // gentle deterministic relief for the painterly look
      grid.elevation[i] = 0;
    }
  }
  for (const [c, r] of MAP.ore) grid.terrain[idx(grid, c, r)] = Terrain.Ore;
  for (const [c, r] of MAP.forest) grid.terrain[idx(grid, c, r)] = Terrain.Forest;
  for (const [c, r] of grid.path) grid.terrain[idx(grid, c, r)] = Terrain.Path;
  // plots along the corridor
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const i = idx(grid, c, r);
      if (grid.terrain[i] !== Terrain.Grass) continue;
      let near = Infinity;
      for (const [pc, pr] of grid.path) near = Math.min(near, Math.max(Math.abs(pc - c), Math.abs(pr - r)));
      if (near <= MAP.plotDistance) grid.terrain[i] = Terrain.Plot;
    }
  }
  return grid;
}

export function footprintTiles(origin: Vec2, fp: [number, number]): Vec2[] {
  const out: Vec2[] = [];
  for (let dr = 0; dr < fp[1]; dr++) for (let dc = 0; dc < fp[0]; dc++) out.push([origin[0] + dc, origin[1] + dr]);
  return out;
}

export function setOccupancy(grid: GridState, tiles: Vec2[], id: number): void {
  for (const [c, r] of tiles) grid.occupancy[idx(grid, c, r)] = id;
}

const BUILDABLE_TERRAIN = new Set([Terrain.Yard, Terrain.Ore, Terrain.Forest]);

export function canPlaceBuilding(grid: GridState, type: BuildingId, origin: Vec2): { ok: boolean; reason?: string } {
  const def = BUILDINGS[type];
  const tiles = footprintTiles(origin, def.footprint);
  let hasReq = !def.requiresTerrain;
  for (const [c, r] of tiles) {
    if (!inBounds(grid, c, r)) return { ok: false, reason: 'Out of bounds' };
    const t = terrainAt(grid, c, r);
    if (!BUILDABLE_TERRAIN.has(t)) return { ok: false, reason: 'Buildings go in the factory yard' };
    if (grid.occupancy[idx(grid, c, r)] !== 0) return { ok: false, reason: 'Tile occupied' };
    if (def.requiresTerrain === 'ore' && t === Terrain.Ore) hasReq = true;
    if (def.requiresTerrain === 'forest' && t === Terrain.Forest) hasReq = true;
  }
  if (!hasReq) return { ok: false, reason: def.requiresTerrain === 'ore' ? 'Needs an ore seam under it' : 'Needs woodland under it' };
  return { ok: true };
}

const CONVEYOR_TERRAIN = new Set([Terrain.Yard, Terrain.Ore, Terrain.Grass]);

/**
 * BFS a conveyor route between two footprints. Returns [] when they touch, null if no route.
 * Tiles occupied by an id in `passable` (existing belts) can be shared: belts join and cross.
 */
export function routeConveyor(grid: GridState, fromTiles: Vec2[], toTiles: Vec2[], passable: Set<number> = new Set()): Vec2[] | null {
  const free = (k: number) => grid.occupancy[k] === 0 || passable.has(grid.occupancy[k]);
  const key = (c: number, r: number) => r * grid.cols + c;
  const toSet = new Set(toTiles.map(([c, r]) => key(c, r)));
  const dirs: Vec2[] = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  // touching?
  for (const [c, r] of fromTiles) for (const [dc, dr] of dirs) if (toSet.has(key(c + dc, r + dr))) return [];
  const prev = new Map<number, number>();
  const queue: Vec2[] = [];
  const fromSet = new Set(fromTiles.map(([c, r]) => key(c, r)));
  for (const [c, r] of fromTiles) {
    for (const [dc, dr] of dirs) {
      const nc = c + dc, nr = r + dr;
      const k = key(nc, nr);
      if (!inBounds(grid, nc, nr) || fromSet.has(k) || prev.has(k)) continue;
      if (!CONVEYOR_TERRAIN.has(terrainAt(grid, nc, nr)) || !free(k)) continue;
      prev.set(k, -1);
      queue.push([nc, nr]);
    }
  }
  let head = 0;
  while (head < queue.length) {
    const [c, r] = queue[head++];
    const k = key(c, r);
    for (const [dc, dr] of dirs) {
      if (toSet.has(key(c + dc, r + dr))) {
        const out: Vec2[] = [];
        let cur = k;
        while (cur !== -1) {
          out.push([cur % grid.cols, Math.floor(cur / grid.cols)]);
          cur = prev.get(cur)!;
        }
        return out.reverse();
      }
    }
    for (const [dc, dr] of dirs) {
      const nc = c + dc, nr = r + dr;
      const nk = key(nc, nr);
      if (!inBounds(grid, nc, nr) || prev.has(nk) || fromSet.has(nk)) continue;
      if (!CONVEYOR_TERRAIN.has(terrainAt(grid, nc, nr)) || !free(nk)) continue;
      prev.set(nk, k);
      queue.push([nc, nr]);
    }
  }
  return null;
}

export function isPlot(grid: GridState, c: number, r: number): boolean {
  return inBounds(grid, c, r) && terrainAt(grid, c, r) === Terrain.Plot;
}

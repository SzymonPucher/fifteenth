// Generates every facility map (size, winding road and terrain) and writes them into src/data/facilities.json.
// Deterministic per facility id: run `npm run maps` after changing a style below, then check the maps in the game.
import { readFileSync, writeFileSync } from 'node:fs';
import { hashSeed, makeRng, rand, type RngState } from '../src/core/rng';
import { pointInPoly } from '../src/core/path';
import type { FacilityDef, MapDef, MapFeature } from '../src/core/types';

type Kind = MapFeature['kind'];
type Pt = [number, number];

interface TerrainKind {
  kind: Kind;
  weight: number;
  buildable: boolean;
  rangeBonus?: number;
  /** Radius range in tiles. */
  size: [number, number];
}

interface Style {
  width: number;
  height: number;
  /** Tiles between parallel road legs. */
  cell: number;
  /** 'spiral' winds inward to a base in the middle; 'wind' is a random self-avoiding walk. */
  road: 'spiral' | 'wind';
  /** Coarse grid cell for spirals (they need more room per ring). */
  spiralCell?: number;
  /** Share of the coarse grid the road should visit (wind only). */
  fill: [number, number];
  /** Chance to keep going straight at each step (wind only): high gives long switchbacks. */
  straight: number;
  entry: 'left' | 'top' | 'right';
  terrain: TerrainKind[];
  /** Features per 100 tiles of map area. */
  density: number;
  /** A river (water or lava) crossing the map, bridged where the road meets it. */
  river?: 'water' | 'lava';
  /** Strips of this kind along the bottom-left and top-right edges. */
  shore?: Kind;
}

const T = (kind: Kind, weight: number, buildable: boolean, size: [number, number], rangeBonus?: number): TerrainKind => ({ kind, weight, buildable, size, rangeBonus });

const BIOME_TERRAIN: Record<string, TerrainKind[]> = {
  drowned: [T('water', 3, false, [1.4, 2.8]), T('reeds', 4, true, [1.2, 2.4]), T('ruins', 2, true, [1.2, 2.0], 0.1), T('highground', 2, true, [1.3, 2.2], 0.15), T('rock', 2, false, [0.8, 1.4])],
  frostmarch: [T('ridge', 3, true, [1.4, 2.6], 0.15), T('ice', 3, false, [1.3, 2.6]), T('snow', 4, true, [1.4, 2.8]), T('rock', 2, false, [0.8, 1.5]), T('crystal', 1, true, [1.0, 1.6], 0.1)],
  clockwork: [T('gears', 3, false, [1.2, 2.2]), T('highground', 3, true, [1.3, 2.3], 0.15), T('scrap', 4, false, [0.9, 1.8]), T('ruins', 2, true, [1.2, 2.0], 0.1)],
  ashlands: [T('dune', 4, true, [1.5, 2.8], 0.15), T('lava', 2, false, [1.2, 2.2]), T('bones', 3, true, [1.0, 1.8]), T('rock', 2, false, [0.8, 1.5]), T('crystal', 1, true, [1.0, 1.6], 0.1)],
  deepwood: [T('trees', 5, false, [1.3, 2.8]), T('highground', 2, true, [1.3, 2.2], 0.15), T('mushrooms', 3, false, [0.9, 1.7]), T('water', 1, false, [1.2, 2.0]), T('ruins', 1, true, [1.0, 1.8], 0.1)],
  gloam: [T('canyon', 4, true, [1.5, 2.8], 0.15), T('rock', 3, false, [0.9, 1.6]), T('crystal', 2, true, [1.0, 1.8], 0.1), T('fog', 3, true, [1.6, 3.0]), T('water', 1, false, [1.2, 2.0])],
};

const START = { width: 45, height: 33, cell: 5 };
const ADV = { width: 52, height: 38, cell: 5 };

function style(f: FacilityDef): Style {
  const base = f.tier === 'starting' ? START : ADV;
  const s: Style = { ...base, road: 'wind', fill: [0.55, 0.65], straight: 0.35, entry: 'left', terrain: BIOME_TERRAIN[f.biome], density: 2.0 };
  switch (f.id) {
    case 'drowned_harbor': return { ...s, shore: 'water', river: 'water' };
    case 'frostbound_mine': return { ...s, entry: 'top', straight: 0.75, river: 'water' };
    case 'clockwork_foundry': return { ...s, road: 'spiral' };
    case 'ashfall_forge': return { ...s, straight: 0.6, river: 'lava' };
    case 'sporehollow_depot': return { ...s, straight: 0.2, density: 2.6 };
    case 'bellhollow_chapel': return { ...s, entry: 'top', straight: 0.5 };
    case 'glacier_citadel': return { ...s, entry: 'right', straight: 0.45, river: 'water' };
    case 'thornmantle_warren': return { ...s, straight: 0.1, fill: [0.62, 0.72], density: 2.8 };
    case 'sunken_reliquary': return { ...s, shore: 'water', river: 'water', straight: 0.3 };
    case 'obsidian_spire': return { ...s, road: 'spiral', river: 'lava' };
    default: return s;
  }
}

// ---------- Road ----------

const DIRS: Pt[] = [[1, 0], [0, 1], [-1, 0], [0, -1]];

/** Self-avoiding random walk over the coarse grid, from the entry edge, visiting a target number of cells. */
function windCells(rng: RngState, cols: number, rows: number, st: Style): Pt[] {
  const total = cols * rows;
  const minLen = Math.round(total * st.fill[0]);
  const maxLen = Math.round(total * st.fill[1]);
  for (let attempt = 0; attempt < 400; attempt++) {
    const start: Pt = st.entry === 'top' ? [Math.floor(rand(rng) * cols), 0] : st.entry === 'right' ? [cols - 1, Math.floor(rand(rng) * rows)] : [0, Math.floor(rand(rng) * rows)];
    const seen = new Set<number>([start[1] * cols + start[0]]);
    const walk: Pt[] = [start];
    let steps = 0;
    const dfs = (dir: number): boolean => {
      if (++steps > 4000) return false;
      const [x, y] = walk[walk.length - 1];
      // The base should sit away from the map edge so it can be defended from all sides.
      if (walk.length >= minLen && x > 0 && y > 0 && x < cols - 1 && y < rows - 1 && rand(rng) < 0.5) return true;
      if (walk.length >= maxLen) return false;
      const order = [0, 1, 2, 3].sort(() => rand(rng) - 0.5);
      if (dir >= 0 && rand(rng) < st.straight) order.unshift(dir);
      for (const d of new Set(order)) {
        const nx = x + DIRS[d][0];
        const ny = y + DIRS[d][1];
        if (nx < 0 || ny < 0 || nx >= cols || ny >= rows || seen.has(ny * cols + nx)) continue;
        seen.add(ny * cols + nx);
        walk.push([nx, ny]);
        if (dfs(d)) return true;
        walk.pop();
        seen.delete(ny * cols + nx);
      }
      return false;
    };
    if (dfs(-1)) return walk;
  }
  throw new Error('could not lay out a road');
}

/** A rectangular spiral from the outer edge inward, leaving the middle cell for the base. */
function spiralCells(cols: number, rows: number): Pt[] {
  const out: Pt[] = [];
  let [x0, y0, x1, y1] = [0, 0, cols - 1, rows - 1];
  // Spiral with a one-cell gap between rings so every leg has ground on both sides.
  while (x0 <= x1 && y0 <= y1) {
    for (let x = x0; x <= x1; x++) out.push([x, y0]);
    for (let y = y0 + 1; y <= y1; y++) out.push([x1, y]);
    if (y1 > y0) for (let x = x1 - 1; x >= x0; x--) out.push([x, y1]);
    if (x1 > x0) for (let y = y1 - 1; y >= y0 + 2; y--) out.push([x0, y]);
    x0 += 2; y0 += 2; x1 -= 2; y1 -= 2;
    if (x0 <= x1 && y0 <= y1) out.push([x0 - 1, y0]);
  }
  return out;
}

function roadFor(rng: RngState, st: Style): Pt[] {
  const cell = st.road === 'spiral' ? st.spiralCell ?? 4 : st.cell;
  const cols = Math.floor((st.width - 3) / cell);
  const rows = Math.floor((st.height - 3) / cell);
  const cells = st.road === 'spiral' ? spiralCells(cols, rows) : windCells(rng, cols, rows, st);
  // Shift each grid line a little so legs are not perfectly even.
  const jit = (n: number) => Array.from({ length: n }, () => Math.floor(rand(rng) * 3) - 1);
  const jx = jit(cols);
  const jy = jit(rows);
  const ox = (st.width - (cols - 1) * cell) / 2;
  const oy = (st.height - (rows - 1) * cell) / 2;
  const at = ([c, r]: Pt): Pt => [Math.round(ox + c * cell + jx[c]), Math.round(oy + r * cell + jy[r])];
  const pts = cells.map(at);
  // Lead in from just outside the map edge.
  const [fx, fy] = pts[0];
  const [c0, r0] = cells[0];
  const entry: Pt = st.road === 'spiral' || (st.entry === 'left' && c0 === 0) ? [-1, fy] : st.entry === 'top' && r0 === 0 ? [fx, -1] : st.entry === 'right' ? [st.width + 1, fy] : [-1, fy];
  return simplify([entry, ...pts]);
}

/** Drop points that sit in the middle of a straight run. */
function simplify(pts: Pt[]): Pt[] {
  const out: Pt[] = [pts[0]];
  for (let i = 1; i < pts.length - 1; i++) {
    const [ax, ay] = out[out.length - 1];
    const [bx, by] = pts[i];
    const [cx, cy] = pts[i + 1];
    if ((bx - ax) * (cy - by) - (by - ay) * (cx - bx) !== 0) out.push(pts[i]);
  }
  out.push(pts[pts.length - 1]);
  return out;
}

// ---------- Terrain ----------

function segDist(px: number, py: number, [ax, ay]: Pt, [bx, by]: Pt): number {
  const dx = bx - ax;
  const dy = by - ay;
  const l2 = dx * dx + dy * dy || 1;
  const t = Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / l2));
  return Math.hypot(px - ax - t * dx, py - ay - t * dy);
}

function roadDist(road: Pt[], x: number, y: number): number {
  let d = Infinity;
  for (let i = 1; i < road.length; i++) d = Math.min(d, segDist(x, y, road[i - 1], road[i]));
  return d;
}

const r1 = (v: number) => Math.round(v * 10) / 10;

function blob(rng: RngState, cx: number, cy: number, r: number): Pt[] {
  const n = 9 + Math.floor(rand(rng) * 5);
  const stretch = 0.75 + rand(rng) * 0.6;
  const rot = rand(rng) * Math.PI;
  const pts: Pt[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const rr = r * (0.72 + rand(rng) * 0.4);
    const lx = Math.cos(a) * rr * stretch;
    const ly = Math.sin(a) * rr / stretch;
    pts.push([r1(cx + lx * Math.cos(rot) - ly * Math.sin(rot)), r1(cy + lx * Math.sin(rot) + ly * Math.cos(rot))]);
  }
  return pts;
}

function pick<T extends { weight: number }>(rng: RngState, xs: T[]): T {
  let r = rand(rng) * xs.reduce((s, x) => s + x.weight, 0);
  for (const x of xs) if ((r -= x.weight) <= 0) return x;
  return xs[xs.length - 1];
}

/** A band of `kind` wandering across the map. */
function riverCandidate(rng: RngState, st: Style, kind: Kind): { f: MapFeature; bank: Pt[] } {
  const vertical = rand(rng) < 0.5;
  const len = vertical ? st.height : st.width;
  const across = vertical ? st.width : st.height;
  let pos = across * (0.25 + rand(rng) * 0.5);
  const line: Pt[] = [];
  for (let t = -0.5; t <= len + 0.5; t += 2) {
    pos += (rand(rng) - 0.5) * 1.8;
    line.push(vertical ? [pos, t] : [t, pos]);
  }
  const band = (w: number): Pt[] => [
    ...line.map(([x, y]): Pt => (vertical ? [r1(x - w), y] : [x, r1(y - w)])),
    ...line.map(([x, y]): Pt => (vertical ? [r1(x + w), y] : [x, r1(y + w)])).reverse(),
  ];
  const w = kind === 'lava' ? 0.6 : 0.85;
  // The bank is the band plus room for machines; the road may only pass through it to cross.
  return { f: { kind, poly: band(w), buildable: false }, bank: band(w + 1.8) };
}

/** Road length inside a polygon, and how many separate times the road enters it. */
function roadInside(road: Pt[], poly: Pt[]): { inside: number; crossings: number } {
  let inside = 0;
  let crossings = 0;
  let was = false;
  for (let i = 1; i < road.length; i++) {
    const [ax, ay] = road[i - 1];
    const [bx, by] = road[i];
    const l = Math.hypot(bx - ax, by - ay);
    for (let t = 0; t < l; t += 0.25) {
      const now = pointInPoly(ax + ((bx - ax) * t) / l, ay + ((by - ay) * t) / l, poly);
      if (now) inside += 0.25;
      if (now && !was) crossings++;
      was = now;
    }
  }
  return { inside, crossings };
}

/** A river the road crosses cleanly (bridges, never running along it). */
function river(rng: RngState, st: Style, kind: Kind, road: Pt[]): MapFeature | null {
  let best: { f: MapFeature; score: number } | null = null;
  for (let i = 0; i < 60; i++) {
    const { f, bank } = riverCandidate(rng, st, kind);
    const { inside, crossings } = roadInside(road, bank);
    if (crossings < 2 || inside > crossings * 6) continue;
    const score = crossings;
    if (!best || score > best.score) best = { f, score };
  }
  return best?.f ?? null;
}

function featuresFor(rng: RngState, st: Style, road: Pt[]): MapFeature[] {
  const out: MapFeature[] = [];
  const placed: { x: number; y: number; r: number }[] = [];
  const riv = st.river ? river(rng, st, st.river, road) : null;
  if (riv) out.push(riv);
  const clearOfRiver = (poly: Pt[]) => !riv || poly.every(([x, y]) => !pointInPoly(x, y, riv.poly));
  if (st.shore) {
    const { width: W, height: H } = st;
    // Bottom-left and top-right shorelines, kept clear of the road.
    for (const [x0, y0, x1, y1] of [[0, H - 2.2, W * 0.45, H], [W * 0.6, 0, W, 1.8]] as const) {
      const pts: Pt[] = [];
      for (let x = x0; x <= x1; x += 1.5) pts.push([r1(x), r1(y0 === 0 ? y1 + rand(rng) * 0.8 : y0 - rand(rng) * 0.8)]);
      const edge = y0 === 0 ? 0 : H;
      const poly: Pt[] = [...pts, [r1(x1), edge], [r1(x0), edge]];
      if (poly.every(([x, y]) => roadDist(road, x, y) > 1.4)) out.push({ kind: st.shore, poly, buildable: false });
    }
  }
  const target = Math.round((st.width * st.height * st.density) / 100);
  const maxTries = target * 60;
  const tryPlace = (tk: TerrainKind, x: number, y: number, r: number): boolean => {
    if (x < 0.5 || y < 0.5 || x > st.width - 0.5 || y > st.height - 0.5) return false;
    if (roadDist(road, x, y) < r * 0.8 + 1.0) return false;
    if (placed.some((p) => Math.hypot(p.x - x, p.y - y) < (p.r + r) * 0.85 + 0.3)) return false;
    const poly = blob(rng, x, y, r).map(([px, py]): Pt => [Math.max(0, Math.min(st.width, px)), Math.max(0, Math.min(st.height, py))]);
    if (poly.some(([px, py]) => roadDist(road, px, py) < 0.95) || !clearOfRiver(poly)) return false;
    placed.push({ x, y, r });
    out.push({ kind: tk.kind, poly, buildable: tk.buildable, ...(tk.rangeBonus ? { rangeBonus: tk.rangeBonus } : {}) });
    return true;
  };
  for (let tries = 0; tries < maxTries && placed.length < target; tries++) {
    const tk = pick(rng, st.terrain);
    // Big masses first, then fill the gaps with smaller pieces.
    const grow = 1.7 - 0.9 * (tries / maxTries) - 0.6 * (placed.length / target);
    const r = (tk.size[0] + rand(rng) * (tk.size[1] - tk.size[0])) * Math.max(0.7, grow);
    const x = 1 + rand(rng) * (st.width - 2);
    const y = 1 + rand(rng) * (st.height - 2);
    if (!tryPlace(tk, x, y, r)) continue;
    // Clusters: a grove, a field of stones, a chain of pools.
    const extra = Math.floor(rand(rng) * 3);
    for (let k = 0; k < extra; k++) {
      const a = rand(rng) * Math.PI * 2;
      const rr = r * (0.45 + rand(rng) * 0.35);
      tryPlace(tk, x + Math.cos(a) * (r + rr + 0.2), y + Math.sin(a) * (r + rr + 0.2), rr);
    }
  }
  return out;
}

export function generateMap(f: FacilityDef): MapDef {
  const st = style(f);
  const rng = makeRng(hashSeed('map', f.id));
  const path = roadFor(rng, st);
  return { width: st.width, height: st.height, path, features: featuresFor(rng, st, path) };
}

// ---------- Write ----------

function pathLength(p: Pt[]): number {
  let l = 0;
  for (let i = 1; i < p.length; i++) l += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
  return l;
}

function format(list: FacilityDef[]): string {
  const j = (v: unknown) => JSON.stringify(v);
  const fac = list.map((f) => {
    const { map, ...rest } = f;
    const head = Object.entries(rest).map(([k, v]) => `${j(k)}: ${j(v)}`).join(', ');
    const feats = map.features.map((x) => `        ${j(x)}`).join(',\n');
    return `  { ${head},\n    "map": { "width": ${map.width}, "height": ${map.height},\n      "path": ${j(map.path)},\n      "features": [\n${feats}\n      ] } }`;
  });
  return `[\n${fac.join(',\n')}\n]\n`;
}

const file = 'src/data/facilities.json';
const list = JSON.parse(readFileSync(file, 'utf8')) as FacilityDef[];
for (const f of list) {
  f.map = generateMap(f);
  console.log(`${f.id.padEnd(20)} ${f.map.width}x${f.map.height} road ${pathLength(f.map.path).toFixed(0)} tiles, ${f.map.path.length - 2} turns, ${f.map.features.length} features`);
}
writeFileSync(file, format(list));

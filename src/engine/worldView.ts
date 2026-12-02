import { Container, Graphics } from 'pixi.js';
import { BUILDINGS } from '../data/buildings';
import { COMPONENT_BY_ID } from '../data/components';
import type { BattleSim } from '../sim/systems/battle';
import { Terrain, type GameState, type DeployedMachine, type ProductionOrder, type DeployedBlockade } from '../sim/types';
import { SEASONS, type Season } from '../data/seasons';
import { TILE_H, TILE_W, depthKey, footprintPoly, hash2, project, tileCenter } from './iso';
import { mix, prism, roof, shade, softShadow } from './paint';
import type { AssetLibrary } from './assets';

const BLOCKADES_COL: Record<string, number> = { barricade: 0x8a5a30, tangle: 0x5a4028 };

const TERRAIN_COLOR: Record<Terrain, number> = {
  [Terrain.Grass]: 0x7f8a50,
  [Terrain.Path]: 0xb08a5a,
  [Terrain.Plot]: 0x8d8a58,
  [Terrain.City]: 0x8a7a62,
  [Terrain.Yard]: 0x86775e,
  [Terrain.Ore]: 0x6d6157,
  [Terrain.Forest]: 0x56693a,
  [Terrain.Wilds]: 0x3e4732,
};

export interface OverlayState {
  hover: { c: number; r: number } | null;
  ghost: { tiles: [number, number][]; ok: boolean } | null;
  highlightIds: number[];
  rangeAt: { c: number; r: number; range: number } | null;
  plotsVisible: boolean;
  roadVisible?: boolean;
}

export class WorldView {
  readonly root = new Container();
  private ground = new Container();
  private objects = new Container();
  private overlay = new Graphics();
  private battleLayer = new Container();
  private shotsG = new Graphics();
  private fxG = new Graphics();
  private enemyGfx = new Map<number, Graphics>();
  private machineGfx = new Map<number, Container>();
  private time = 0;
  private hearthGlow = new Graphics();

  constructor(readonly assets: AssetLibrary) {
    this.objects.sortableChildren = true;
    this.battleLayer.sortableChildren = true;
    this.root.addChild(this.ground, this.objects, this.overlay, this.battleLayer);
    this.battleLayer.addChild(this.shotsG, this.fxG);
    this.shotsG.zIndex = 1e9;
    this.fxG.zIndex = 1e9 + 1;
  }

  /** World bounds in pixels (for the camera). */
  bounds(state: GameState) {
    const g = state.grid;
    const left = project(0, g.rows).x, right = project(g.cols, 0).x;
    const top = project(0, 0).y, bottom = project(g.cols, g.rows).y;
    return { minX: left, maxX: right, minY: top, maxY: bottom };
  }

  center(state: GameState) {
    return project(state.grid.cols / 2, state.grid.rows / 2);
  }

  /** Ground plane + scenery: drawn once. */
  buildStatic(state: GameState): void {
    this.ground.removeChildren();
    const g = new Graphics();
    const grid = state.grid;
    // backdrop wash beyond the map edge
    const pad = 6;
    g.poly(footprintPoly(-pad, -pad, grid.cols + pad * 2, grid.rows + pad * 2)).fill({ color: 0x3a3a2a });
    for (let r = 0; r < grid.rows; r++) {
      for (let c = 0; c < grid.cols; c++) {
        const t = grid.terrain[r * grid.cols + c] as Terrain;
        const n = hash2(c, r);
        const base = shade(TERRAIN_COLOR[t], 0.92 + n * 0.16);
        g.poly(footprintPoly(c, r)).fill({ color: base });
        // brush strokes
        const ctr = tileCenter(c, r);
        for (let i = 0; i < 3; i++) {
          const h = hash2(c, r, i + 1);
          const x = ctr.x + (h - 0.5) * TILE_W * 0.6;
          const y = ctr.y + (hash2(c, r, i + 7) - 0.5) * TILE_H * 0.5;
          g.moveTo(x - 7, y + 1).lineTo(x + 7, y - 2).stroke({ width: 3, color: shade(base, h > 0.5 ? 1.12 : 0.86), alpha: 0.35 });
        }
        if (t === Terrain.Path) {
          g.poly(footprintPoly(c + 0.08, r + 0.08, 0.84, 0.84)).fill({ color: shade(base, 1.08), alpha: 0.55 });
          // wheel ruts and footprints of the Procession
          for (let i = 0; i < 3; i++) {
            const h = hash2(c, r, 90 + i);
            g.circle(ctr.x + (h - 0.5) * 30, ctr.y + (hash2(c, r, 95 + i) - 0.5) * 10, 2).fill({ color: 0x6a5238, alpha: 0.45 });
          }
        }
        if (t === Terrain.Plot) {
          g.poly(footprintPoly(c + 0.15, r + 0.15, 0.7, 0.7)).stroke({ width: 1, color: 0xf0e2b0, alpha: 0.28 });
        }
        if (t === Terrain.Ore) {
          for (let i = 0; i < 4; i++) {
            const h = hash2(c, r, 20 + i);
            g.circle(ctr.x + (h - 0.5) * 34, ctr.y + (hash2(c, r, 30 + i) - 0.5) * 14, 3 + h * 3).fill({ color: shade(0x8a7d70, 0.8 + h * 0.5) });
          }
        }
      }
    }
    this.ground.addChild(g);
    // winter ground cover: drawn once, shown only in winter
    const snow = new Graphics();
    for (let r = 0; r < grid.rows; r++) {
      for (let c = 0; c < grid.cols; c++) {
        const t = grid.terrain[r * grid.cols + c] as Terrain;
        const n = hash2(c, r, 77);
        const a = t === Terrain.Path ? 0.35 : t === Terrain.Yard || t === Terrain.City ? 0.55 : 0.75;
        snow.poly(footprintPoly(c, r)).fill({ color: 0xeef3f8, alpha: a * (0.8 + n * 0.2) });
        const ctr = tileCenter(c, r);
        if (n > 0.5) snow.ellipse(ctr.x + (n - 0.75) * 30, ctr.y, 14, 5).fill({ color: 0xffffff, alpha: 0.5 });
      }
    }
    snow.visible = this.season === 'winter';
    this.snowCover = snow;
    this.ground.addChild(snow);
    // scenery objects (trees, houses) live in the sorted object layer
    this.scenery = [];
    for (let r = 0; r < grid.rows; r++) {
      for (let c = 0; c < grid.cols; c++) {
        const t = grid.terrain[r * grid.cols + c] as Terrain;
        if (t === Terrain.Forest || (t === Terrain.Wilds && hash2(c, r, 9) > 0.35) || (t === Terrain.Grass && hash2(c, r, 11) > 0.9)) {
          this.scenery.push(this.tree(c, r, t === Terrain.Wilds));
        } else if (t === Terrain.City && hash2(c, r, 4) > 0.45 && !(c === 6 && r === 20)) {
          this.scenery.push(this.house(c, r));
        }
      }
    }
    // the hearth: a great forge at the gate
    const gate = state.grid.path[state.grid.path.length - 1];
    this.scenery.push(this.hearth(gate[0] - 3, gate[1] - 1));
  }

  private scenery: Container[] = [];
  private snowCover: Graphics | null = null;

  private tree(c: number, r: number, dark: boolean): Container {
    const ct = new Container();
    const g = new Graphics();
    const n = 1 + Math.floor(hash2(c, r, 2) * 2);
    for (let i = 0; i < n; i++) {
      const p = tileCenter(c + (hash2(c, r, i + 40) - 0.5) * 0.6, r + (hash2(c, r, i + 50) - 0.5) * 0.6);
      const s = 0.8 + hash2(c, r, i + 60) * 0.5;
      softShadow(g, p.x + 4, p.y + 2, 14 * s, 6 * s, 0.22);
      g.rect(p.x - 2, p.y - 12 * s, 4, 12 * s).fill({ color: 0x4a3524 });
      const col = dark ? 0x2f3a26 : mix(0x4d6a34, 0x6f7f3a, hash2(c, r, i + 70));
      g.circle(p.x, p.y - 22 * s, 13 * s).fill({ color: shade(col, 0.85) });
      g.circle(p.x - 5 * s, p.y - 27 * s, 9 * s).fill({ color: col });
      g.circle(p.x + 4 * s, p.y - 30 * s, 7 * s).fill({ color: shade(col, 1.18), alpha: 0.9 });
    }
    ct.addChild(g);
    ct.zIndex = depthKey(c, r);
    this.objects.addChild(ct);
    return ct;
  }

  private house(c: number, r: number): Container {
    const ct = new Container();
    const g = new Graphics();
    const wall = mix(0xb59a74, 0x8f7a62, hash2(c, r, 3));
    prism(g, c + 0.15, r + 0.15, 0.7, 0.7, 18, wall);
    roof(g, c + 0.15, r + 0.15, 0.7, 0.7, 18, 14, mix(0x8c3b2a, 0x5b4a3a, hash2(c, r, 5)));
    const w = tileCenter(c + 0.3, r + 0.5);
    g.rect(w.x - 2, w.y - 12, 4, 5).fill({ color: 0xffc66a, alpha: 0.85 });
    ct.addChild(g);
    ct.zIndex = depthKey(c, r);
    this.objects.addChild(ct);
    return ct;
  }

  private hearth(c: number, r: number): Container {
    const ct = new Container();
    const g = new Graphics();
    prism(g, c, r, 2, 2, 30, 0x6a5444);
    roof(g, c, r, 2, 2, 30, 24, 0x4a2e22);
    const chimney = project(c + 1.5, r + 0.5, 0);
    g.rect(chimney.x - 6, chimney.y - 78, 12, 34).fill({ color: 0x4e3a2e });
    ct.addChild(g);
    const p = tileCenter(c + 0.5, r + 1.5);
    this.hearthGlow.position.set(p.x, p.y - 8);
    ct.addChild(this.hearthGlow);
    ct.zIndex = depthKey(c, r, 2, 2);
    this.objects.addChild(ct);
    return ct;
  }

  private dynamic: Container[] = [];

  /** Rebuild factory, conveyors, machines and orders from state. */
  sync(state: GameState): void {
    for (const d of this.dynamic) d.destroy({ children: true });
    this.dynamic = [];
    this.machineGfx.clear();
    for (const conv of state.factory.conveyors) {
      const ct = new Container();
      const g = new Graphics();
      for (let i = 0; i < conv.tiles.length; i++) {
        const [c, r] = conv.tiles[i];
        g.poly(footprintPoly(c + 0.18, r + 0.18, 0.64, 0.64)).fill({ color: 0x3e352c });
        g.poly(footprintPoly(c + 0.26, r + 0.26, 0.48, 0.48)).fill({ color: 0x5a4c3c });
        const next = conv.tiles[i + 1];
        const a = tileCenter(c, r);
        if (next) {
          const b = tileCenter(next[0], next[1]);
          g.moveTo(a.x, a.y).lineTo(b.x, b.y).stroke({ width: 3, color: 0xc9a14a, alpha: 0.55 });
        }
        if (conv.movedLastDay > 0) g.circle(a.x, a.y, 3).fill({ color: 0xd9b25a });
      }
      ct.addChild(g);
      ct.zIndex = -1;
      this.objects.addChild(ct);
      this.dynamic.push(ct);
    }
    for (const b of state.factory.buildings) {
      const def = BUILDINGS[b.type];
      const [w, h] = def.footprint;
      const [c, r] = b.origin;
      const ct = new Container();
      const g = new Graphics();
      softShadow(g, tileCenter(c + w / 2, r + h / 2).x + 6, tileCenter(c + w / 2, r + h / 2).y + 4, 50, 20, 0.2);
      const height = b.type === 'depot' ? 26 : b.type === 'workshop' ? 28 : 22;
      prism(g, c + 0.12, r + 0.12, w - 0.24, h - 0.24, height, def.color);
      roof(g, c + 0.12, r + 0.12, w - 0.24, h - 0.24, height, 16, def.roof);
      if (def.chimney) {
        const ch = project(c + w - 0.5, r + 0.5);
        g.rect(ch.x - 5, ch.y - height - 40, 10, 30).fill({ color: 0x3e3029 });
        if (b.staffing > 0) {
          g.circle(ch.x, ch.y - height - 46, 6).fill({ color: 0xff9a40, alpha: 0.7 });
          g.circle(ch.x + 4, ch.y - height - 58, 9).fill({ color: 0x8a8070, alpha: 0.35 });
        }
      }
      if (b.type === 'mine') {
        const m = tileCenter(c + 0.6, r + h - 0.4);
        g.ellipse(m.x, m.y - 6, 9, 7).fill({ color: 0x1e1812 });
      }
      if (b.type === 'lumber') {
        const m = tileCenter(c + 1.4, r + 1.3);
        for (let i = 0; i < 3; i++) g.roundRect(m.x - 14, m.y - 4 - i * 5, 28, 5, 2).fill({ color: shade(0x9c6b3c, 0.9 + i * 0.08) });
      }
      // a little stock of what it holds
      const out = Object.values(b.outBuf).reduce((s, v) => s + (v ?? 0), 0);
      if (out > 0) {
        const p = tileCenter(c + w - 0.1, r + h - 0.1);
        for (let i = 0; i < Math.min(4, Math.ceil(out / 6)); i++) g.rect(p.x - 6 + i * 4, p.y - 6 - i * 2, 6, 6).fill({ color: 0xa08a60 });
      }
      ct.addChild(g);
      ct.zIndex = depthKey(c, r, w, h);
      this.objects.addChild(ct);
      this.dynamic.push(ct);
    }
    for (const o of state.productionOrders) this.dynamic.push(this.orderGhost(o));
    this.blockadeGfx.clear();
    for (const b of state.blockades) {
      const ct = this.blockade(b);
      this.blockadeGfx.set(b.id, ct);
      this.dynamic.push(ct);
    }
    for (const m of state.machines) {
      const ct = this.machine(m);
      this.machineGfx.set(m.id, ct);
      this.dynamic.push(ct);
    }
  }

  private blockadeGfx = new Map<number, Container>();

  private blockade(b: DeployedBlockade): Container {
    const ct = new Container();
    const g = new Graphics();
    const [c, r] = b.tile;
    const ctr = tileCenter(c, r);
    if (b.type === 'pit') {
      g.poly(footprintPoly(c + 0.15, r + 0.15, 0.7, 0.7)).fill({ color: 0x241a10 });
      for (let i = 0; i < 4; i++) g.moveTo(ctr.x - 12 + i * 8, ctr.y - 2).lineTo(ctr.x - 10 + i * 8, ctr.y - 12).stroke({ width: 2, color: 0x8a6a40 });
    } else if (b.type === 'ice_dam') {
      prism(g, c + 0.05, r + 0.05, 0.9, 0.9, 14, 0xb8d4e8, 0, 0xe4f0f8);
      g.alpha = 0.9;
    } else {
      const logs = b.type === 'tangle' ? 5 : 3;
      for (let i = 0; i < logs; i++) {
        const y = ctr.y - 4 - i * 6;
        const dx = b.type === 'tangle' ? (i % 2 ? 8 : -8) : 0;
        g.roundRect(ctr.x - 26 + dx, y - 5, 52, 9, 4).fill({ color: shade(BLOCKADES_COL[b.type] ?? 0x8a5a30, 0.85 + i * 0.07) });
        g.circle(ctr.x + 26 + dx, y - 0.5, 4.5).fill({ color: 0xc8a070 });
      }
      for (const sx of [-18, 18]) g.moveTo(ctr.x + sx, ctr.y + 2).lineTo(ctr.x + sx * 1.2, ctr.y - 26).stroke({ width: 3, color: 0x5a3a20 });
    }
    if (b.hp < b.maxHp) {
      g.rect(ctr.x - 16, ctr.y - 40, 32, 4).fill({ color: 0x2a1a10 });
      g.rect(ctr.x - 16, ctr.y - 40, (32 * b.hp) / b.maxHp, 4).fill({ color: 0xd8a040 });
    }
    ct.addChild(g);
    ct.zIndex = depthKey(c, r);
    this.objects.addChild(ct);
    return ct;
  }

  private orderGhost(o: ProductionOrder): Container {
    const ct = new Container();
    const g = new Graphics();
    const [c, r] = o.plot;
    g.poly(footprintPoly(c + 0.08, r + 0.08, 0.84, 0.84)).stroke({ width: 2, color: 0xf0d890, alpha: 0.65 });
    const ctr = tileCenter(c, r);
    if (o.stage === 'assemble') {
      // scaffold
      for (const [dx, dy] of [[-14, 0], [14, 0], [0, -7], [0, 7]]) g.rect(ctr.x + dx - 1.5, ctr.y + dy - 30, 3, 30).fill({ color: 0x9c7a4a });
      g.rect(ctr.x - 16, ctr.y - 22, 32, 3).fill({ color: 0x9c7a4a });
      const done = 1 - o.remaining / o.assemblyDays;
      prism(g, c + 0.25, r + 0.25, 0.5, 0.5, 4 + 12 * done, 0x8a5a30);
    } else {
      g.poly(footprintPoly(c + 0.3, r + 0.3, 0.4, 0.4)).fill({ color: 0xf0d890, alpha: 0.12 });
    }
    ct.addChild(g);
    ct.zIndex = depthKey(c, r);
    this.objects.addChild(ct);
    return ct;
  }

  private machine(m: DeployedMachine): Container {
    const ct = new Container();
    const g = new Graphics();
    const [c, r] = m.origin;
    const ctr = tileCenter(c, r);
    softShadow(g, ctr.x + 4, ctr.y + 3, 26, 11, 0.3);
    const worn = m.condition < 60;
    const baseCol = m.stats.armor > 0 ? 0x6f7880 : 0x8a5a30;
    prism(g, c + 0.18, r + 0.18, 0.64, 0.64, 10, worn ? shade(baseCol, 0.75) : baseCol);
    // wheels
    for (const [u, v] of [[0.2, 0.75], [0.75, 0.75]]) {
      const p = project(c + u, r + v);
      g.circle(p.x, p.y - 2, 5).fill({ color: 0x3a2a1c }).stroke({ width: 1.5, color: 0x6a5038 });
    }
    let lift = 10;
    if (m.z > 0) {
      const p = tileCenter(c, r);
      g.rect(p.x - 4, p.y - 10 - 24 * m.z, 8, 24 * m.z).fill({ color: 0x8c7a5a });
      g.rect(p.x - 2, p.y - 10 - 24 * m.z, 2, 24 * m.z).fill({ color: 0xc8b48a, alpha: 0.6 });
      lift += 24 * m.z;
      prism(g, c + 0.28, r + 0.28, 0.44, 0.44, 5, 0x7a5a3a, 0);
    }
    // weapons on top
    const top = tileCenter(c, r);
    const ws = m.stats.weapons;
    ws.forEach((w, i) => {
      const def = COMPONENT_BY_ID[w.component];
      const ox = (i - (ws.length - 1) / 2) * 12;
      const y = top.y - lift - 4;
      if (w.component === 'crossbow') {
        g.moveTo(top.x + ox - 10, y - 4).quadraticCurveTo(top.x + ox, y - 12, top.x + ox + 10, y - 4).stroke({ width: 2.5, color: 0x6a4424 });
        g.moveTo(top.x + ox, y + 2).lineTo(top.x + ox + 4, y - 14).stroke({ width: 2, color: 0x4a3020 });
      } else if (w.component === 'ballista') {
        g.moveTo(top.x + ox - 14, y - 2).quadraticCurveTo(top.x + ox, y - 16, top.x + ox + 14, y - 2).stroke({ width: 3.5, color: 0x5a3a20 });
        g.moveTo(top.x + ox - 2, y + 4).lineTo(top.x + ox + 8, y - 20).stroke({ width: 3, color: 0x3a2a1a });
      } else {
        g.roundRect(top.x + ox - 6, y - 10, 12, 10, 2).fill({ color: def?.color ?? 0x555555 });
        g.rect(top.x + ox + 2, y - 8, 12, 3).fill({ color: 0x2e3236 });
      }
    });
    if (m.serviceRemaining > 0) {
      g.circle(top.x + 18, top.y - lift - 22, 4).fill({ color: 0xd86a3a, alpha: 0.9 });
    }
    ct.addChild(g);
    ct.zIndex = depthKey(c, r, 1, 1, m.z);
    this.objects.addChild(ct);
    return ct;
  }

  drawOverlay(state: GameState, o: OverlayState): void {
    const g = this.overlay;
    g.clear();
    if (o.roadVisible) {
      for (let i = 3; i < state.grid.path.length - 3; i++) {
        const [c, r] = state.grid.path[i];
        if (state.grid.occupancy[r * state.grid.cols + c] === 0) g.poly(footprintPoly(c + 0.1, r + 0.1, 0.8, 0.8)).fill({ color: 0xf6e3a0, alpha: 0.18 });
      }
    }
    if (o.plotsVisible) {
      for (let r = 0; r < state.grid.rows; r++)
        for (let c = 0; c < state.grid.cols; c++) {
          const i = r * state.grid.cols + c;
          if (state.grid.terrain[i] === Terrain.Plot && state.grid.occupancy[i] === 0 && !state.productionOrders.some((p) => p.plot[0] === c && p.plot[1] === r))
            g.poly(footprintPoly(c + 0.1, r + 0.1, 0.8, 0.8)).fill({ color: 0xf6e3a0, alpha: 0.16 });
        }
    }
    for (const id of o.highlightIds) {
      const b = state.factory.buildings.find((x) => x.id === id);
      if (b) {
        const [w, h] = BUILDINGS[b.type].footprint;
        g.poly(footprintPoly(b.origin[0], b.origin[1], w, h)).stroke({ width: 3, color: 0xf6d36a, alpha: 0.9 });
      }
    }
    if (o.ghost) {
      for (const [c, r] of o.ghost.tiles) {
        g.poly(footprintPoly(c, r)).fill({ color: o.ghost.ok ? 0x9ad27a : 0xd8644a, alpha: 0.35 });
      }
    } else if (o.hover) {
      const { c, r } = o.hover;
      if (c >= 0 && r >= 0 && c < state.grid.cols && r < state.grid.rows) g.poly(footprintPoly(c, r)).stroke({ width: 2, color: 0xfff1c8, alpha: 0.7 });
    }
    if (o.rangeAt) {
      const p = tileCenter(o.rangeAt.c, o.rangeAt.r);
      g.ellipse(p.x, p.y, (o.rangeAt.range * TILE_W) / Math.SQRT2, (o.rangeAt.range * TILE_H) / Math.SQRT2)
        .fill({ color: 0xf6d36a, alpha: 0.08 })
        .stroke({ width: 2, color: 0xf6d36a, alpha: 0.5 });
    }
  }

  private weather = new Graphics();
  private particles: { x: number; y: number; vx: number; vy: number; s: number; ph: number }[] = [];
  private season: Season = 'summer';
  private viewRect = { x: 0, y: 0, w: 1600, h: 900 };

  /** Weather layer lives in screen space; call once when attaching to the stage. */
  get weatherLayer(): Graphics {
    return this.weather;
  }

  setSeason(season: Season): void {
    if (this.snowCover) this.snowCover.visible = season === 'winter';
    if (season === this.season && this.particles.length) return;
    this.season = season;
    const n = { snow: 220, rain: 260, leaves: 60, motes: 70 }[SEASONS[season].weather];
    this.particles = [];
    for (let i = 0; i < n; i++) this.particles.push(this.spawnParticle(true));
  }

  setViewport(w: number, h: number): void {
    this.viewRect = { x: 0, y: 0, w, h };
  }

  private spawnParticle(anywhere: boolean) {
    const { w, h } = this.viewRect;
    const weather = SEASONS[this.season].weather;
    const base = { snow: [8, 40], rain: [-60, 600], leaves: [30, 50], motes: [6, -4] }[weather];
    return {
      x: Math.random() * w,
      y: anywhere ? Math.random() * h : -10,
      vx: base[0] * (0.6 + Math.random() * 0.8),
      vy: base[1] * (0.6 + Math.random() * 0.8),
      s: 0.6 + Math.random() * 1.2,
      ph: Math.random() * 6.28,
    };
  }

  private drawWeather(dt: number): void {
    const g = this.weather;
    g.clear();
    const weather = SEASONS[this.season].weather;
    const { w, h } = this.viewRect;
    for (const p of this.particles) {
      p.ph += dt;
      p.x += (p.vx + (weather === 'snow' || weather === 'leaves' ? Math.sin(p.ph * 1.5) * 20 : 0)) * dt;
      p.y += p.vy * dt;
      if (weather === 'motes') p.y += Math.sin(p.ph) * 6 * dt;
      if (p.y > h + 10 || p.x > w + 20 || p.x < -20 || p.y < -20) Object.assign(p, this.spawnParticle(false), weather === 'motes' ? { y: Math.random() * h, x: -10 } : {});
      if (weather === 'snow') g.circle(p.x, p.y, 1.6 * p.s).fill({ color: 0xffffff, alpha: 0.75 });
      else if (weather === 'rain') g.moveTo(p.x, p.y).lineTo(p.x - 3, p.y + 12 * p.s).stroke({ width: 1, color: 0xc8d4e0, alpha: 0.35 });
      else if (weather === 'leaves') g.ellipse(p.x, p.y, 4 * p.s, 2 * p.s).fill({ color: p.s > 1.2 ? 0xb8642a : 0xd8a040, alpha: 0.8 });
      else g.circle(p.x, p.y, 1.4 * p.s).fill({ color: 0xfff0b0, alpha: 0.35 + 0.25 * Math.sin(p.ph * 2) });
    }
  }

  /** Per-frame ambient animation (hearth flicker, weather). */
  tick(dtSec: number): void {
    this.time += dtSec;
    this.drawWeather(dtSec);
    const f = 0.75 + Math.sin(this.time * 7) * 0.1 + Math.sin(this.time * 13.3) * 0.08;
    this.hearthGlow.clear();
    this.hearthGlow.circle(0, 0, 26 * f).fill({ color: 0xff9a3a, alpha: 0.18 });
    this.hearthGlow.circle(0, 0, 12 * f).fill({ color: 0xffc46a, alpha: 0.55 });
  }

  // ---------------- battle ----------------

  clearBattle(): void {
    for (const g of this.enemyGfx.values()) g.destroy();
    this.enemyGfx.clear();
    this.shotsG.clear();
    this.fxG.clear();
    this.tentsG?.destroy();
    this.tentsG = null;
    this.fx = [];
  }

  private tentsG: Graphics | null = null;
  private fx: { x: number; y: number; age: number; kind: string }[] = [];

  renderBattle(sim: BattleSim, dtSec: number): void {
    if (!this.tentsG) {
      this.tentsG = new Graphics();
      const archers = sim.shooters.find((s) => s.id === 0);
      if (archers) {
        for (let i = 0; i < 3; i++) {
          const p = project(archers.x - 0.4 + i * 0.4, archers.y + (i % 2) * 0.4);
          this.tentsG.poly([p.x - 10, p.y, p.x + 10, p.y, p.x, p.y - 16]).fill({ color: mix(0xc8b48a, 0x9a7a5a, i / 3) });
        }
      }
      this.tentsG.zIndex = depthKey(Math.floor(archers?.x ?? 0), Math.floor(archers?.y ?? 0));
      this.objects.addChild(this.tentsG);
    }
    // enemies
    const seen = new Set<number>();
    for (const e of sim.enemies) {
      if (!e.alive) continue;
      seen.add(e.id);
      let g = this.enemyGfx.get(e.id);
      if (!g) {
        g = new Graphics();
        this.drawEnemy(g, e.def.id, e.def.color, e.def.size);
        if (e.elite) g.ellipse(0, 2, e.def.size * 26, e.def.size * 10).stroke({ width: 2, color: 0xf0c040, alpha: 0.85 });
        if (e.ability?.kind === 'heal') g.circle(0, 0, (e.ability.radius ?? 2) * 30).fill({ color: 0x80d070, alpha: 0.08 });
        if (e.ability?.kind === 'chill') g.circle(0, 0, (e.ability.radius ?? 2) * 30).fill({ color: 0xa0d0ff, alpha: 0.1 });
        this.enemyGfx.set(e.id, g);
        this.battleLayer.addChild(g);
      }
      const p = project(e.x, e.y);
      const bob = Math.sin(this.time * 10 * e.def.speed + e.id) * (e.def.flies ? 5 : 1.5) - (e.def.flies ? 10 : 0);
      g.position.set(p.x, p.y + bob);
      g.zIndex = (e.x + e.y) * 100 + 50;
      g.tint = e.hitFlash > 0 ? 0xffd0a0 : 0xffffff;
      g.alpha = 0.6 + 0.4 * (e.hp / e.maxHp);
    }
    for (const [id, g] of this.enemyGfx) {
      if (!seen.has(id)) {
        const p = g.position;
        this.fx.push({ x: p.x, y: p.y, age: 0, kind: 'death' });
        g.destroy();
        this.enemyGfx.delete(id);
      }
    }
    // shots
    const sg = this.shotsG;
    sg.clear();
    for (const s of sim.shots) {
      const a = project(s.fromX, s.fromY, 0);
      const ay = a.y - 14 - s.fromZ * 24;
      const b = project(s.toX, s.toY, 0);
      const t = Math.min(1, s.age / 0.15);
      const hx = a.x + (b.x - a.x) * t, hy = ay + (b.y - 8 - ay) * t;
      const shell = s.kind === 'cannon' || s.kind === 'mortar';
      if (shell) {
        const lift = s.kind === 'mortar' ? Math.sin(t * Math.PI) * 60 : Math.sin(t * Math.PI) * 10;
        sg.circle(hx, hy - lift, 3.2).fill({ color: 0x2a2420 });
        if (s.age < 0.05) sg.circle(a.x, ay, 8).fill({ color: 0xffa040, alpha: 0.8 });
        if (t >= 1 && s.splash > 0) {
          const k = Math.min(1, (s.age - 0.15) / 0.1);
          sg.circle(b.x, b.y - 4, 8 + s.splash * 30 * k).fill({ color: 0xff9a40, alpha: 0.35 * (1 - k) });
        }
      } else if (s.kind === 'piledriver') {
        sg.circle(b.x, b.y - 4, 10 + s.age * 40).stroke({ width: 3, color: 0xe8d8b0, alpha: Math.max(0, 0.8 - s.age * 3) });
      } else {
        const col = s.kind === 'archers' ? 0xe8d8a8 : s.kind === 'autogun' ? 0xffd070 : 0xfff0c0;
        sg.moveTo(hx - (b.x - a.x) * 0.08, hy - (b.y - ay) * 0.08).lineTo(hx, hy).stroke({ width: s.kind === 'ballista' ? 3 : 1.6, color: col, alpha: 0.9 });
        if (s.age < 0.06 && s.kind !== 'archers') sg.circle(a.x, ay, 5).fill({ color: 0xffb050, alpha: 0.7 });
      }
    }
    // death puffs
    const fg = this.fxG;
    fg.clear();
    for (const f of this.fx) {
      f.age += dtSec;
      const k = f.age / 0.6;
      fg.circle(f.x, f.y - 6 - k * 10, 6 + k * 14).fill({ color: 0x5a4a3a, alpha: Math.max(0, 0.5 * (1 - k)) });
    }
    this.fx = this.fx.filter((f) => f.age < 0.6);
    for (const b of sim.blockades) {
      const ct = this.blockadeGfx.get(b.id);
      if (!ct) continue;
      if (b.broken && ct.visible) {
        ct.visible = false;
        const p = project(b.x, b.y);
        for (let i = 0; i < 5; i++) this.fx.push({ x: p.x + (i - 2) * 8, y: p.y, age: -i * 0.05, kind: 'death' });
      }
      ct.alpha = b.broken ? 0 : 0.55 + 0.45 * (b.hp / b.maxHp);
    }
    // machine damage tint
    for (const s of sim.shooters) {
      const ct = this.machineGfx.get(s.id);
      if (ct) ct.tint = s.condition <= 0 ? 0x605050 : s.condition < 40 ? 0xd8a090 : 0xffffff;
    }
  }

  private drawEnemy(g: Graphics, id: string, color: number, size: number): void {
    const s = size * 22;
    softShadow(g, 0, 2, s * 1.1, s * 0.45, 0.3);
    if (id === 'skitter') {
      for (let i = -1; i <= 1; i++) g.moveTo(i * s * 0.6, -s * 0.3).lineTo(i * s * 0.9, s * 0.2).stroke({ width: 1.5, color: 0x1e1812 });
      g.ellipse(0, -s * 0.5, s * 0.8, s * 0.5).fill({ color });
      g.circle(s * 0.5, -s * 0.6, 1.6).fill({ color: 0xffb060 });
    } else if (id === 'hound') {
      g.ellipse(0, -s * 0.7, s, s * 0.5).fill({ color });
      g.circle(s * 0.8, -s * 0.95, s * 0.38).fill({ color: shade(color, 1.1) });
      g.circle(s * 0.95, -s, 2).fill({ color: 0xffd070 });
      g.ellipse(-s * 0.4, -s * 0.95, s * 0.5, s * 0.18).fill({ color: 0xd8642a, alpha: 0.6 });
    } else if (id === 'wight') {
      g.poly([-s * 0.6, 0, s * 0.6, 0, s * 0.3, -s * 2.2, -s * 0.3, -s * 2.2]).fill({ color, alpha: 0.9 });
      g.circle(0, -s * 2.3, s * 0.4).fill({ color: 0xe8f0f6 });
      g.circle(-s * 0.12, -s * 2.35, 1.8).fill({ color: 0x60a0e0 });
      g.circle(s * 0.12, -s * 2.35, 1.8).fill({ color: 0x60a0e0 });
    } else if (id === 'crawler') {
      g.ellipse(0, -s * 0.35, s * 1.1, s * 0.4).fill({ color });
      for (let i = -2; i <= 2; i++) g.moveTo(i * s * 0.35, -s * 0.2).lineTo(i * s * 0.45, s * 0.15).stroke({ width: 1.5, color: shade(color, 0.6) });
      g.circle(s * 0.9, -s * 0.45, 2).fill({ color: 0xc8d060 });
    } else if (id === 'moth') {
      g.ellipse(-s * 0.5, -s * 1.6, s * 0.6, s * 0.35).fill({ color, alpha: 0.85 });
      g.ellipse(s * 0.5, -s * 1.6, s * 0.6, s * 0.35).fill({ color, alpha: 0.85 });
      g.ellipse(0, -s * 1.6, s * 0.15, s * 0.5).fill({ color: 0x4a3a20 });
      g.circle(0, -s * 1.6, s * 0.9).fill({ color: 0xffd880, alpha: 0.15 });
    } else if (id === 'antlered') {
      g.roundRect(-s * 0.6, -s * 2.1, s * 1.2, s * 2, s * 0.4).fill({ color });
      g.circle(0, -s * 2.3, s * 0.42).fill({ color: shade(color, 1.4) });
      for (const sx of [-1, 1]) {
        g.moveTo(sx * s * 0.2, -s * 2.6).lineTo(sx * s * 0.9, -s * 3.4).lineTo(sx * s * 1.3, -s * 3.3).stroke({ width: 3, color: 0xd8c8a8 });
        g.moveTo(sx * s * 0.6, -s * 3.0).lineTo(sx * s * 0.5, -s * 3.6).stroke({ width: 2.5, color: 0xd8c8a8 });
      }
      g.circle(-s * 0.15, -s * 2.3, 2.5).fill({ color: 0xff6a30 });
      g.circle(s * 0.15, -s * 2.3, 2.5).fill({ color: 0xff6a30 });
    } else if (id === 'shellback') {
      g.ellipse(0, -s * 0.7, s * 1.2, s * 0.8).fill({ color });
      for (let i = -1; i <= 1; i++) g.moveTo(i * s * 0.6, -s * 1.4).lineTo(i * s * 0.7, -s * 0.2).stroke({ width: 2, color: shade(color, 0.7) });
      g.circle(s * 1.1, -s * 0.5, s * 0.3).fill({ color: shade(color, 1.2) });
    } else if (id === 'gnawer') {
      g.ellipse(0, -s * 0.5, s * 0.9, s * 0.45).fill({ color });
      g.poly([s * 0.8, -s * 0.6, s * 1.3, -s * 0.4, s * 0.8, -s * 0.3]).fill({ color: 0xe8e0c8 });
      g.moveTo(-s * 0.9, -s * 0.5).lineTo(-s * 1.5, -s * 0.2).stroke({ width: 1.5, color: shade(color, 0.6) });
    } else if (id === 'kite') {
      g.poly([0, -s * 1.8, -s * 1.6, -s * 1.4, -s * 0.3, -s * 1.5]).fill({ color });
      g.poly([0, -s * 1.8, s * 1.6, -s * 1.4, s * 0.3, -s * 1.5]).fill({ color });
      g.ellipse(0, -s * 1.6, s * 0.25, s * 0.5).fill({ color: shade(color, 1.3) });
      g.circle(0, -s * 2.0, 1.8).fill({ color: 0xe04030 });
    } else if (id === 'thornback') {
      g.ellipse(0, -s * 0.8, s, s * 0.7).fill({ color });
      for (let i = 0; i < 6; i++) {
        const a = Math.PI + (i / 5) * Math.PI;
        g.moveTo(Math.cos(a) * s * 0.8, -s * 0.8 + Math.sin(a) * s * 0.6).lineTo(Math.cos(a) * s * 1.3, -s * 0.8 + Math.sin(a) * s * 1.0).stroke({ width: 2, color: 0x8a6a40 });
      }
      g.circle(0, -s * 0.8, s * 0.35).fill({ color: 0x9a5a3a, alpha: 0.7 });
    } else if (id === 'mirewitch') {
      g.poly([-s * 0.6, 0, s * 0.6, 0, s * 0.2, -s * 2, -s * 0.2, -s * 2]).fill({ color });
      g.circle(0, -s * 2.1, s * 0.35).fill({ color: shade(color, 1.3) });
      g.circle(s * 0.5, -s * 1.5, s * 0.25).fill({ color: 0xa0f080, alpha: 0.8 });
    } else if (id === 'broodmother') {
      g.ellipse(0, -s * 0.9, s * 1.3, s * 0.9).fill({ color });
      for (let i = 0; i < 5; i++) g.circle(-s * 0.8 + i * s * 0.4, -s * 1.1 - (i % 2) * s * 0.3, s * 0.22).fill({ color: 0xc8a060, alpha: 0.8 });
      g.circle(s * 1.1, -s * 1.0, s * 0.4).fill({ color: shade(color, 1.2) });
      g.circle(s * 1.2, -s * 1.05, 2.5).fill({ color: 0xffb060 });
    } else if (id === 'reeve') {
      g.roundRect(-s * 0.5, -s * 2.4, s, s * 2.3, s * 0.3).fill({ color });
      g.circle(0, -s * 2.6, s * 0.35).fill({ color: 0x1a140e });
      g.moveTo(s * 0.5, -s * 1.8).lineTo(s * 1.1, -s * 2.4).stroke({ width: 2, color: 0x6a5a40 });
      g.circle(s * 1.1, -s * 2.2, s * 0.28).fill({ color: 0xffd060 });
      g.circle(s * 1.1, -s * 2.2, s * 0.8).fill({ color: 0xffd060, alpha: 0.15 });
    } else if (id === 'colossus') {
      g.poly([-s * 0.9, 0, s * 0.9, 0, s * 0.7, -s * 2.2, -s * 0.7, -s * 2.2]).fill({ color });
      g.poly([-s * 0.5, -s * 2.2, s * 0.5, -s * 2.2, 0, -s * 2.9]).fill({ color: 0xe4f0f8 });
      g.circle(-s * 0.2, -s * 2.4, 2.2).fill({ color: 0x60c0ff });
      g.circle(s * 0.2, -s * 2.4, 2.2).fill({ color: 0x60c0ff });
    } else if (id === 'wyrm') {
      for (let i = 0; i < 6; i++) g.circle(-s * 1.2 + i * s * 0.45, -s * 0.5 - Math.sin(i) * s * 0.25, s * (0.35 + i * 0.04)).fill({ color: shade(color, 0.85 + i * 0.05) });
      g.circle(s * 1.3, -s * 0.8, 2.5).fill({ color: 0xa0ffe0 });
    } else {
      g.roundRect(-s * 0.7, -s * 2, s * 1.4, s * 1.9, s * 0.4).fill({ color });
      g.circle(0, -s * 2.1, s * 0.45).fill({ color: shade(color, 1.2) });
      g.moveTo(-s * 0.7, -s * 1.6).lineTo(-s * 1.2, -s * 0.6).stroke({ width: 4, color: shade(color, 0.8) });
      g.moveTo(s * 0.7, -s * 1.6).lineTo(s * 1.2, -s * 0.6).stroke({ width: 4, color: shade(color, 0.8) });
      g.circle(s * 0.15, -s * 2.15, 2.2).fill({ color: 0xffa040 });
    }
  }
}

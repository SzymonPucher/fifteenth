// Phaser scene that draws one facility's map, machines, enemies and effects from the core state.
// It reads state and sends player actions through the store; it never mutates the game directly.
import Phaser from 'phaser';
import { balance, biomeDef, enemyDef, facilityDef, machineDef } from '../core/content';
import { distToPath, pathOf, pointInPoly } from '../core/path';
import { checkPlacement } from '../core/placement';
import { machineStats } from '../core/stats';
import type { Battle, Fx } from '../core/battle';
import type { Machine, MapFeature } from '../core/types';
import { PALETTE as P, DAMAGE_COLORS, RARITY_COLORS } from '../ui/palette';
import { store } from '../ui/store';
import { iso, isoCircle, unIso, TW } from './iso';
import { assetUrl } from './assets';

const hex = (c: string) => Phaser.Display.Color.HexStringToColor(c).color;

const FEATURE_COLORS: Record<MapFeature['kind'], string> = {
  highground: '#5f5a4c', rock: '#2f2c2a', water: '#2f4a52', ridge: '#7c9097', canyon: '#5b4d44', dune: '#7a604a',
  trees: '#2f3d2a', ice: '#9fb6bb', lava: '#8a3a22', gears: '#4a4136', ruins: '#5a5650', crystal: '#5d5072',
};

interface LiveFx {
  g: Phaser.GameObjects.GameObject;
  until: number;
  update?: (t: number) => void;
}

export class MapScene extends Phaser.Scene {
  private terrain!: Phaser.GameObjects.Graphics;
  private overlay!: Phaser.GameObjects.Graphics;
  private bars!: Phaser.GameObjects.Graphics;
  private world!: Phaser.GameObjects.Container;
  private machineSprites = new Map<number, Phaser.GameObjects.Image>();
  private enemySprites = new Map<number, Phaser.GameObjects.Image>();
  private ghost: Phaser.GameObjects.Image | null = null;
  private drawnFacility = '';
  private fx: LiveFx[] = [];
  private tickAcc = 0;
  private pointerTile: { x: number; y: number } | null = null;
  private dragStart: { x: number; y: number; sx: number; sy: number; moved: boolean } | null = null;
  private userZoom = 1;
  private pan = { x: 0, y: 0 };
  private flash = new Map<number, number>();
  private baseImg: Phaser.GameObjects.Image | null = null;

  constructor() {
    super('map');
  }

  preload(): void {
    for (const k of (this.registry.get('assetKeys') as string[]) ?? []) {
      const url = assetUrl(k);
      if (url.endsWith('.svg')) this.load.svg(k, url, { width: 128, height: 128 });
      else this.load.image(k, url);
    }
  }

  create(): void {
    this.cameras.main.setBackgroundColor(P.slate900);
    this.world = this.add.container(0, 0);
    this.terrain = this.add.graphics();
    this.world.add(this.terrain);
    this.overlay = this.add.graphics();
    this.bars = this.add.graphics();
    this.overlay.setDepth(5000);
    this.bars.setDepth(6000);
    this.world.add([this.overlay, this.bars]);
    this.input.mouse?.disableContextMenu();
    this.input.on('pointermove', (p: Phaser.Input.Pointer) => this.onMove(p));
    this.input.on('pointerdown', (p: Phaser.Input.Pointer) => this.onDown(p));
    this.input.on('pointerup', (p: Phaser.Input.Pointer) => this.onUp(p));
    this.input.on('wheel', (_p: unknown, _o: unknown, _dx: number, dy: number) => {
      this.userZoom = Phaser.Math.Clamp(this.userZoom * (dy > 0 ? 0.9 : 1.1), 0.6, 2.5);
      this.layout();
    });
    this.scale.on('resize', () => this.layout());
    this.input.keyboard?.on('keydown-ESC', () => store.set({ placing: null, selected: null }));
    this.input.keyboard?.on('keydown-ZERO', () => { this.userZoom = 1; this.pan = { x: 0, y: 0 }; this.layout(); });
  }

  private layout(): void {
    const fac = store.view.facility ? facilityDef(store.view.facility) : null;
    if (!fac) return;
    const w = this.scale.width;
    const h = this.scale.height;
    const mw = (fac.map.width + fac.map.height) * (TW / 2);
    const mh = (fac.map.width + fac.map.height) * (TW / 4) + 60;
    const fit = Math.min(w / (mw + 40), h / (mh + 40));
    const z = fit * this.userZoom;
    this.world.setScale(z);
    const cx = ((fac.map.width - fac.map.height) * (TW / 2)) / 2;
    const cy = ((fac.map.width + fac.map.height) * (TW / 4)) / 2;
    this.world.setPosition(w / 2 - cx * z + this.pan.x, h / 2 - cy * z + this.pan.y + 10);
  }

  private tileAt(p: Phaser.Input.Pointer): { x: number; y: number } {
    const z = this.world.scaleX;
    const sx = (p.x - this.world.x) / z;
    const sy = (p.y - this.world.y) / z;
    return unIso(sx, sy);
  }

  private onMove(p: Phaser.Input.Pointer): void {
    this.pointerTile = this.tileAt(p);
    if (this.dragStart && p.isDown && !store.view.placing) {
      const dx = p.x - this.dragStart.x;
      const dy = p.y - this.dragStart.y;
      if (Math.hypot(dx, dy) > 8) {
        this.dragStart.moved = true;
        this.pan.x = this.dragStart.sx + dx;
        this.pan.y = this.dragStart.sy + dy;
        this.layout();
      }
    }
    this.updateHover();
  }

  private onDown(p: Phaser.Input.Pointer): void {
    this.pointerTile = this.tileAt(p);
    this.dragStart = { x: p.x, y: p.y, sx: this.pan.x, sy: this.pan.y, moved: false };
  }

  private onUp(p: Phaser.Input.Pointer): void {
    const g = store.game;
    const drag = this.dragStart;
    this.dragStart = null;
    if (!g || (drag && drag.moved)) return;
    const t = this.tileAt(p);
    this.pointerTile = t;
    if (p.rightButtonReleased()) {
      store.set({ placing: null, selected: null });
      return;
    }
    if (store.view.placing) {
      const ok = store.act({ type: 'place', facility: store.view.facility, machine: store.view.placing, x: round(t.x), y: round(t.y) });
      if (ok) {
        // Keep placing the next waiting machine of the same type for quick building.
        const fs = g.facilities[store.view.facility];
        const placed = fs.machines.find((m) => m.uid === store.view.placing);
        const next = fs.machines.find((m) => !m.pos && placed && m.defId === placed.defId);
        store.set({ placing: next ? next.uid : null, selected: next ? null : store.view.placing });
      }
      return;
    }
    // Select a machine under the pointer
    const fs = g.facilities[store.view.facility];
    let best: Machine | null = null;
    let bd = 1.0;
    for (const m of fs?.machines ?? []) {
      if (!m.pos) continue;
      const d = Math.hypot(m.pos.x - t.x, m.pos.y - t.y);
      const r = Math.max(0.6, machineDef(m.defId).footprint.w * 0.7);
      if (d < r && d < bd) { bd = d; best = m; }
    }
    store.set({ selected: best ? best.uid : null });
    this.updateHover();
  }

  private updateHover(): void {
    const g = store.game;
    const t = this.pointerTile;
    if (!g || !t) return;
    const bt = g.battles[store.view.facility];
    let hover: typeof store.view.hover = null;
    if (bt) {
      let bd = 0.7;
      for (const e of bt.enemies) {
        if (!e.alive) continue;
        const d = Math.hypot(e.x - t.x, e.y - t.y);
        if (d < bd) { bd = d; hover = { kind: 'enemy', id: e.id }; }
      }
    }
    const cur = store.view.hover;
    if (cur?.id !== hover?.id || cur?.kind !== hover?.kind) store.view.hover = hover;
  }

  update(_time: number, deltaMs: number): void {
    const g = store.game;
    if (!g) return;
    if (this.drawnFacility !== store.view.facility) this.drawTerrain();
    // Advance battles in real time
    if (g.phase === 'battle' && store.view.speed > 0) {
      this.tickAcc += (deltaMs / 1000) * store.view.speed * balance().tickRate;
      const n = Math.floor(this.tickAcc);
      if (n > 0) {
        this.tickAcc -= n;
        store.act({ type: 'tick', n: Math.min(n, 40) }, true);
      }
    } else this.tickAcc = 0;
    this.syncMachines();
    this.syncEnemies();
    this.consumeFx();
    this.drawOverlay();
    const now = this.time.now;
    this.fx = this.fx.filter((f) => {
      if (now > f.until) { f.g.destroy(); return false; }
      f.update?.(now);
      return true;
    });
  }

  private drawTerrain(): void {
    const fid = store.view.facility;
    this.drawnFacility = fid;
    for (const s of this.machineSprites.values()) s.destroy();
    for (const s of this.enemySprites.values()) s.destroy();
    this.machineSprites.clear();
    this.enemySprites.clear();
    for (const f of this.fx) f.g.destroy();
    this.fx = [];
    this.baseImg?.destroy();
    const fac = facilityDef(fid);
    const biome = biomeDef(fac.biome);
    const g = this.terrain;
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
    for (const f of fac.map.features) this.drawFeature(g, f, rnd);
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
      const p = pointOn(path, s);
      const off = rnd.realInRange(-half * 0.7, half * 0.7);
      const q = iso(p.x + off * 0.5, p.y - off * 0.5);
      g.fillStyle(hex(P.ink), 0.12);
      g.fillEllipse(q.x, q.y, rnd.realInRange(4, 9), rnd.realInRange(2, 4));
    }
    // Entrance marker
    const s0 = iso(path.pts[0][0], path.pts[0][1]);
    g.fillStyle(hex(P.blood), 0.6);
    g.fillTriangle(s0.x - 10, s0.y - 6, s0.x + 10, s0.y - 6, s0.x, s0.y + 10);
    // Base
    const end = path.pts[path.pts.length - 1];
    const be = iso(end[0], end[1]);
    this.baseImg = this.add.image(be.x, be.y, 'icon_base').setOrigin(0.5, 0.8).setDisplaySize(86, 86).setDepth(be.y);
    this.world.add(this.baseImg);
    this.layout();
  }

  private drawFeature(g: Phaser.GameObjects.Graphics, f: MapFeature, rnd: Phaser.Math.RandomDataGenerator): void {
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

  private syncMachines(): void {
    const g = store.game!;
    const fs = g.facilities[store.view.facility];
    const bt = g.battles[store.view.facility];
    const seen = new Set<number>();
    for (const m of fs?.machines ?? []) {
      if (!m.pos) continue;
      seen.add(m.uid);
      let s = this.machineSprites.get(m.uid);
      const d = machineDef(m.defId);
      if (!s) {
        s = this.add.image(0, 0, `machine_${m.defId}`).setOrigin(0.5, 0.82);
        const w = d.placement === 'on' ? 1.6 * (TW / 2) * 1.3 : Math.max(d.footprint.w, d.footprint.h) * TW * 1.05;
        s.setDisplaySize(w, w);
        this.world.add(s);
        this.machineSprites.set(m.uid, s);
      }
      const p = iso(m.pos.x, m.pos.y);
      s.setPosition(p.x, p.y + (d.placement === 'on' ? 0 : 6));
      s.setDepth(p.y + 1);
      const bm = bt?.machines.find((x) => x.uid === m.uid);
      const dead = bm?.dead ?? false;
      const fl = this.flash.get(m.uid) ?? 0;
      if (dead) s.setTint(0x333333).setAlpha(0.6);
      else if (fl > this.time.now) s.setTint(0xff8866).setAlpha(1);
      else if (bm && (bm.stunUntil > bt!.t || bm.blindUntil > bt!.t)) s.setTint(0x8899aa).setAlpha(1);
      else if (store.view.selected === m.uid) s.setTint(0xfff0c0).setAlpha(1);
      else s.clearTint().setAlpha(1);
    }
    for (const [uid, s] of this.machineSprites) {
      if (!seen.has(uid)) { s.destroy(); this.machineSprites.delete(uid); }
    }
    // Placement ghost
    const placing = store.view.placing ? fs?.machines.find((m) => m.uid === store.view.placing) : null;
    if (placing && this.pointerTile) {
      if (!this.ghost || this.ghost.texture.key !== `machine_${placing.defId}`) {
        this.ghost?.destroy();
        const d = machineDef(placing.defId);
        this.ghost = this.add.image(0, 0, `machine_${placing.defId}`).setOrigin(0.5, 0.82).setAlpha(0.65);
        const w = d.placement === 'on' ? 1.6 * (TW / 2) * 1.3 : Math.max(d.footprint.w, d.footprint.h) * TW * 1.05;
        this.ghost.setDisplaySize(w, w);
        this.world.add(this.ghost);
      }
      const c = checkPlacement(fs, placing, round(this.pointerTile.x), round(this.pointerTile.y), g.day);
      const p = iso(c.x, c.y);
      this.ghost.setPosition(p.x, p.y).setDepth(p.y + 2).setTint(c.ok ? 0xc8ffd0 : 0xff7766);
    } else if (this.ghost) {
      this.ghost.destroy();
      this.ghost = null;
    }
  }

  private syncEnemies(): void {
    const g = store.game!;
    const bt = g.battles[store.view.facility];
    const seen = new Set<number>();
    if (bt) {
      for (const e of bt.enemies) {
        if (!e.alive) continue;
        seen.add(e.id);
        let s = this.enemySprites.get(e.id);
        const def = enemyDef(e.defId);
        if (!s) {
          s = this.add.image(0, 0, `enemy_${e.defId}`).setOrigin(0.5, 0.9);
          const w = def.size * 2 * TW * (def.boss ? 1.5 : 1.15);
          s.setDisplaySize(w, w);
          this.world.add(s);
          this.enemySprites.set(e.id, s);
        }
        const p = iso(e.x, e.y);
        const bob = def.flying ? -26 + Math.sin(this.time.now / 180 + e.id) * 4 : Math.abs(Math.sin(this.time.now / 140 + e.id)) * -2;
        s.setPosition(p.x, p.y + bob);
        s.setDepth(p.y + (def.flying ? 3000 : 0));
        const burrowed = e.burrowUntil > bt.t;
        s.setAlpha(burrowed ? 0.25 : 1);
        if (e.stunUntil > bt.t) s.setTint(0x99aacc);
        else if (e.burnUntil > bt.t) s.setTint(0xffb080);
        else if (e.slowUntil > bt.t && e.slow > 0) s.setTint(0xb8e0ff);
        else if (e.rotUntil > bt.t) s.setTint(0xb0c080);
        else s.clearTint();
      }
    }
    for (const [id, s] of this.enemySprites) {
      if (!seen.has(id)) { s.destroy(); this.enemySprites.delete(id); }
    }
  }

  private consumeFx(): void {
    const g = store.game!;
    for (const [fid, bt] of Object.entries(g.battles)) {
      if (fid !== store.view.facility) { bt.fx.length = 0; continue; }
      const list = bt.fx.splice(0, bt.fx.length);
      // Avoid flooding at high speeds
      const max = 120;
      for (const f of list.slice(-max)) this.spawnFx(f, bt);
    }
  }

  private spawnFx(f: Fx, bt: Battle): void {
    const now = this.time.now;
    switch (f.k) {
      case 'shot': {
        const a = iso(f.x1, f.y1);
        const b = iso(f.x2, f.y2);
        const gr = this.add.graphics().setDepth(4000);
        const col = hex(f.behavior === 'tar' ? P.ink : f.behavior === 'rot' ? P.moss : DAMAGE_COLORS[f.type] ?? P.paper);
        const life = f.behavior === 'mortar' || f.behavior === 'tar' || f.behavior === 'rot' ? 380 : 110;
        this.world.add(gr);
        const arc = f.behavior === 'mortar' || f.behavior === 'tar' || f.behavior === 'rot' || f.behavior === 'catapult';
        this.fx.push({
          g: gr, until: now + life, update: (t) => {
            const k = 1 - (now + life - t) / life;
            gr.clear();
            if (arc) {
              const x = a.x + (b.x - a.x) * k;
              const y = a.y + (b.y - a.y) * k - Math.sin(k * Math.PI) * 60 - 20;
              gr.fillStyle(col, 1);
              gr.fillCircle(x, y, 5);
            } else {
              gr.lineStyle(f.behavior === 'sniper' ? 3 : 2, col, 1 - k);
              gr.lineBetween(a.x, a.y - 22, b.x, b.y - 10);
            }
          },
        });
        break;
      }
      case 'boom': {
        const c = iso(f.x, f.y);
        const gr = this.add.graphics().setDepth(c.y + 5);
        this.world.add(gr);
        const col = hex(DAMAGE_COLORS[f.type] ?? P.ochre);
        this.fx.push({
          g: gr, until: now + 320, update: (t) => {
            const k = 1 - (now + 320 - t) / 320;
            gr.clear();
            gr.fillStyle(col, 0.45 * (1 - k));
            gr.fillPoints(isoCircle(f.x, f.y, f.r * (0.4 + 0.6 * k), 18).map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
          },
        });
        break;
      }
      case 'pulse': {
        const gr = this.add.graphics().setDepth(10);
        this.world.add(gr);
        const col = hex(DAMAGE_COLORS[f.type] ?? P.frost);
        this.fx.push({
          g: gr, until: now + 450, update: (t) => {
            const k = 1 - (now + 450 - t) / 450;
            gr.clear();
            gr.lineStyle(3, col, 0.7 * (1 - k));
            gr.strokePoints(isoCircle(f.x, f.y, f.r * k, 32).map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
          },
        });
        break;
      }
      case 'chain': {
        const gr = this.add.graphics().setDepth(4500);
        this.world.add(gr);
        gr.lineStyle(3, hex(P.frost), 0.9);
        const pts = f.pts.map(([x, y]) => iso(x, y));
        gr.beginPath();
        gr.moveTo(pts[0].x, pts[0].y - 30);
        for (let i = 1; i < pts.length; i++) {
          const a = pts[i - 1];
          const b = pts[i];
          gr.lineTo((a.x + b.x) / 2 + (Math.random() - 0.5) * 14, (a.y + b.y) / 2 - 18 + (Math.random() - 0.5) * 14);
          gr.lineTo(b.x, b.y - 14);
        }
        gr.strokePath();
        this.fx.push({ g: gr, until: now + 140 });
        break;
      }
      case 'death': {
        const c = iso(f.x, f.y);
        const gr = this.add.graphics().setDepth(c.y);
        this.world.add(gr);
        this.fx.push({
          g: gr, until: now + 420, update: (t) => {
            const k = 1 - (now + 420 - t) / 420;
            gr.clear();
            gr.fillStyle(hex(P.ink), 0.4 * (1 - k));
            gr.fillEllipse(c.x, c.y - 6 - k * 10, 26 + k * 26, 12 + k * 10);
          },
        });
        break;
      }
      case 'drop': {
        const c = iso(f.x, f.y);
        const gr = this.add.graphics().setDepth(5500);
        this.world.add(gr);
        const col = hex(RARITY_COLORS[f.rarity]);
        const big = f.rarity === 'epic' || f.rarity === 'legendary';
        this.fx.push({
          g: gr, until: now + 1100, update: (t) => {
            const k = 1 - (now + 1100 - t) / 1100;
            gr.clear();
            const y = c.y - 20 - k * 40;
            const s = big ? 11 : 7;
            gr.fillStyle(col, 1 - k * 0.6);
            gr.lineStyle(2, hex(P.ink), 1 - k);
            gr.fillPoints([new Phaser.Math.Vector2(c.x, y - s), new Phaser.Math.Vector2(c.x + s, y), new Phaser.Math.Vector2(c.x, y + s), new Phaser.Math.Vector2(c.x - s, y)], true);
            gr.strokePoints([new Phaser.Math.Vector2(c.x, y - s), new Phaser.Math.Vector2(c.x + s, y), new Phaser.Math.Vector2(c.x, y + s), new Phaser.Math.Vector2(c.x - s, y)], true);
          },
        });
        break;
      }
      case 'text': {
        const c = iso(f.x, f.y);
        const col = f.tone === 'crit' ? P.ochreLight : f.tone === 'heal' ? P.good : f.tone === 'gold' ? P.gold : P.paper;
        const tx = this.add.text(c.x, c.y - 40, f.text, { fontFamily: 'Georgia, serif', fontSize: f.tone === 'crit' ? '18px' : '14px', color: col, stroke: P.ink, strokeThickness: 4 }).setOrigin(0.5).setDepth(7000);
        this.world.add(tx);
        this.fx.push({ g: tx, until: now + 700, update: (t) => { const k = 1 - (now + 700 - t) / 700; tx.setY(c.y - 40 - k * 24).setAlpha(1 - k); } });
        break;
      }
      case 'hitMachine':
        this.flash.set(f.uid, now + 120);
        break;
      case 'leak': {
        this.cameras.main.shake(300, 0.01);
        break;
      }
    }
    void bt;
  }

  private drawOverlay(): void {
    const g = store.game!;
    const o = this.overlay;
    const bars = this.bars;
    o.clear();
    bars.clear();
    const fs = g.facilities[store.view.facility];
    const bt = g.battles[store.view.facility];
    // Selected machine range
    const sel = store.view.selected ? fs?.machines.find((m) => m.uid === store.view.selected) : null;
    const placing = store.view.placing ? fs?.machines.find((m) => m.uid === store.view.placing) : null;
    const showRange = (m: Machine, x: number, y: number, ok: boolean) => {
      const st = machineStats({ ...m, pos: { x, y } }, fs.id, g.day);
      if (st.range <= 0) return;
      o.fillStyle(hex(ok ? P.teal : P.bad), 0.12);
      o.lineStyle(2, hex(ok ? P.tealLight : P.bad), 0.7);
      const pts = isoCircle(x, y, st.range, 48).map((p) => new Phaser.Math.Vector2(p.x, p.y));
      o.fillPoints(pts, true);
      o.strokePoints(pts, true);
      if (st.minRange > 0) o.strokePoints(isoCircle(x, y, st.minRange, 24).map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
      const d = machineDef(m.defId);
      if (d.placement === 'off') {
        const w = d.footprint.w / 2;
        const h = d.footprint.h / 2;
        o.lineStyle(2, hex(ok ? P.paper : P.bad), 0.8);
        o.strokePoints([iso(x - w, y - h), iso(x + w, y - h), iso(x + w, y + h), iso(x - w, y + h)].map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
      }
    };
    if (placing && this.pointerTile) {
      const c = checkPlacement(fs, placing, round(this.pointerTile.x), round(this.pointerTile.y), g.day);
      showRange(placing, c.x, c.y, c.ok);
      // Footprints of existing machines while placing
      for (const m of fs.machines) {
        if (!m.pos || machineDef(m.defId).placement !== 'off') continue;
        const d = machineDef(m.defId);
        const w = d.footprint.w / 2;
        const h = d.footprint.h / 2;
        o.lineStyle(1, hex(P.paperDim), 0.35);
        o.strokePoints([iso(m.pos.x - w, m.pos.y - h), iso(m.pos.x + w, m.pos.y - h), iso(m.pos.x + w, m.pos.y + h), iso(m.pos.x - w, m.pos.y + h)].map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
      }
    } else if (sel?.pos) {
      showRange(sel, sel.pos.x, sel.pos.y, true);
    }
    // Tar patches and mines
    if (bt) {
      for (const p of bt.patches) {
        o.fillStyle(hex(p.oil > 0 ? P.umber500 : P.ink), 0.45);
        o.fillPoints(isoCircle(p.x, p.y, p.r, 20).map((q) => new Phaser.Math.Vector2(q.x, q.y)), true);
      }
      const path = pathOf(facilityDef(fs.id).map);
      for (const m of bt.machines) {
        for (const ms of m.mines) {
          const p = pointOn(path, ms);
          const q = iso(p.x, p.y);
          o.fillStyle(hex(P.rust), 0.5);
          o.fillCircle(q.x, q.y, 4);
        }
      }
      // HP bars
      for (const e of bt.enemies) {
        if (!e.alive || e.hp >= e.maxHp) continue;
        const def = enemyDef(e.defId);
        const q = iso(e.x, e.y);
        const w = def.boss ? 70 : 30;
        const y = q.y - def.size * TW * 1.9 - (def.flying ? 26 : 0);
        bars.fillStyle(hex(P.ink), 0.8);
        bars.fillRect(q.x - w / 2 - 1, y - 1, w + 2, 6);
        bars.fillStyle(hex(def.boss ? P.ochre : P.bad), 1);
        bars.fillRect(q.x - w / 2, y, w * Math.max(0, e.hp / e.maxHp), 4);
        if (e.bellHp > 0) {
          bars.fillStyle(hex(P.gold), 1);
          bars.fillRect(q.x - w / 2, y - 6, w * Math.max(0, e.bellHp / ((def.params?.bellHp ?? 1) * bt.plan.hpMult)), 3);
        }
      }
      for (const m of bt.machines) {
        if (m.dead || m.hp >= m.maxHp) continue;
        const q = iso(m.x, m.y);
        bars.fillStyle(hex(P.ink), 0.8);
        bars.fillRect(q.x - 16, q.y + 8, 32, 5);
        bars.fillStyle(hex(P.good), 1);
        bars.fillRect(q.x - 15, q.y + 9, 30 * Math.max(0, m.hp / m.maxHp), 3);
      }
    } else {
      // Barricade wear between waves
      for (const m of fs?.machines ?? []) {
        if (!m.pos) continue;
        const d = machineDef(m.defId);
        if (d.behavior !== 'barricade' && d.behavior !== 'decoy') continue;
        const max = machineStats(m, fs.id, g.day).hp;
        if (m.hp >= max) continue;
        const q = iso(m.pos.x, m.pos.y);
        bars.fillStyle(hex(P.ink), 0.8);
        bars.fillRect(q.x - 16, q.y + 8, 32, 5);
        bars.fillStyle(hex(P.ochre), 1);
        bars.fillRect(q.x - 15, q.y + 9, 30 * Math.max(0, m.hp / max), 3);
      }
    }
  }
}

function round(v: number): number {
  return Math.round(v * 10) / 10;
}

function pointOn(path: ReturnType<typeof pathOf>, s: number): { x: number; y: number } {
  let i = 1;
  while (i < path.cum.length - 1 && path.cum[i] < s) i++;
  const t = (s - path.cum[i - 1]) / (path.cum[i] - path.cum[i - 1] || 1);
  return { x: path.pts[i - 1][0] + (path.pts[i][0] - path.pts[i - 1][0]) * t, y: path.pts[i - 1][1] + (path.pts[i][1] - path.pts[i - 1][1]) * t };
}

function shade(hexc: string, k: number): string {
  const n = parseInt(hexc.slice(1), 16);
  const r = Math.max(0, Math.min(255, Math.round(((n >> 16) & 255) * k)));
  const gg = Math.max(0, Math.min(255, Math.round(((n >> 8) & 255) * k)));
  const b = Math.max(0, Math.min(255, Math.round((n & 255) * k)));
  return `#${((r << 16) | (gg << 8) | b).toString(16).padStart(6, '0')}`;
}

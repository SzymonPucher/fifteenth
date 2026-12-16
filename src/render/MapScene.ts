// Phaser scene that draws one facility's map, machines, enemies and effects from the core state.
// It reads state and sends player actions through the store; it never mutates the game directly.
import Phaser from 'phaser';
import { balance, enemyDef, facilityDef, machineDef } from '../core/content';
import { pathOf, pointAt } from '../core/path';
import { checkPlacement } from '../core/placement';
import { machineStats } from '../core/stats';
import type { Fx } from '../core/battle';
import type { Machine } from '../core/types';
import { PALETTE as P } from '../ui/palette';
import { store } from '../ui/store';
import { iso, isoCircle, unIso, TW } from './iso';
import { assetUrl } from './assets';

import { hex } from './color';
import { paintTerrain } from './terrain';
import { spawnFx, type LiveFx } from './effects';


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
    this.input.addPointer(1);
    this.input.on('wheel', (p: Phaser.Input.Pointer, _o: unknown, _dx: number, dy: number) => this.zoomAt(p.x, p.y, dy > 0 ? 0.88 : 1.14));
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

  /** Zoom by `k` keeping the world point under (sx, sy) on screen still. */
  private zoomAt(sx: number, sy: number, k: number): void {
    const z0 = this.world.scaleX;
    const wx = (sx - this.world.x) / z0;
    const wy = (sy - this.world.y) / z0;
    this.userZoom = Phaser.Math.Clamp(this.userZoom * k, 0.8, 4);
    this.layout();
    const z1 = this.world.scaleX;
    this.pan.x += sx - wx * z1 - this.world.x;
    this.pan.y += sy - wy * z1 - this.world.y;
    this.layout();
  }

  private tileAt(p: Phaser.Input.Pointer): { x: number; y: number } {
    const z = this.world.scaleX;
    const sx = (p.x - this.world.x) / z;
    const sy = (p.y - this.world.y) / z;
    return unIso(sx, sy);
  }

  private onMove(p: Phaser.Input.Pointer): void {
    if (this.pinch()) return;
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

  private pinchDist = 0;

  /** Two-finger pinch zoom on touch screens. Returns true while pinching. */
  private pinch(): boolean {
    const a = this.input.pointer1;
    const b = this.input.pointer2;
    if (!a?.isDown || !b?.isDown) {
      this.pinchDist = 0;
      return false;
    }
    const d = Math.hypot(a.x - b.x, a.y - b.y);
    if (this.pinchDist > 0 && d > 0) this.zoomAt((a.x + b.x) / 2, (a.y + b.y) / 2, d / this.pinchDist);
    this.pinchDist = d;
    if (this.dragStart) this.dragStart.moved = true;
    return true;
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
    paintTerrain(this.terrain, fid);
    const path = pathOf(facilityDef(fid).map);
    // Base
    const end = path.pts[path.pts.length - 1];
    const be = iso(end[0], end[1]);
    this.baseImg = this.add.image(be.x, be.y, 'icon_base').setOrigin(0.5, 0.8).setDisplaySize(86, 86).setDepth(be.y);
    this.world.add(this.baseImg);
    this.layout();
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
        const w = d.placement === 'on' ? 1.6 * (TW / 2) * 1.3 : Math.max(d.footprint.w, d.footprint.h) * TW * 1.25;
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
        const w = d.placement === 'on' ? 1.6 * (TW / 2) * 1.3 : Math.max(d.footprint.w, d.footprint.h) * TW * 1.25;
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
          const w = def.size * 2 * TW * (def.boss ? 1.6 : 1.4);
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
      for (const f of list.slice(-max)) this.spawnFx(f);
    }
  }

  private spawnFx(f: Fx): void {
    const now = this.time.now;
    if (f.k === 'hitMachine') this.flash.set(f.uid, now + 120);
    else if (f.k === 'leak') this.cameras.main.shake(300, 0.01);
    else spawnFx(this, this.world, f, now, this.fx);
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
          const p = pointAt(path, ms);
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



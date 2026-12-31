// Phaser scene that draws one facility's map, machines, enemies and effects from the core state.
// It reads state and sends player actions through the store; it never mutates the game directly.
import Phaser from 'phaser';
import { balance, enemyDef, facilityDef, machineDef } from '../core/content';
import { pathOf, pointAt } from '../core/path';
import { machineStats } from '../core/stats';
import type { PlaceCheck } from '../core/placement';
import type { Battle, Fx } from '../core/battle';
import { lying, type Patch } from '../core/battle/model';
import type { Machine } from '../core/types';
import { PALETTE as P } from '../ui/palette';
import { checkAt, layArrows, nearArrows, placeHere, placingMachine, previewAt, reach, round, setStep } from '../ui/placing';
import { store } from '../ui/store';
import { iso, isoCircle, unIso, TW } from './iso';
import { allMapOverlays, assetUrl, mapBackground, mapOverlayDef } from './assets';
import { EnemySprites } from './enemies';
import { toneOf } from './oddfx';
import { Movers } from './movers';
import { MachineSprites } from './machines';
import { hex } from './color';
import { auraReach } from '../core/battle/oddities';
import { paintTerrain } from './terrain';
import { followGestures } from './gestures';
import { flightTime, spawnFx, type Flight, type LiveFx } from './effects';

/** Layout pixels per map pixel at which a machine is large enough to place by touch. */
const CLOSE = 0.8;

export class MapScene extends Phaser.Scene {
  private terrain!: Phaser.GameObjects.Graphics;
  private overlay!: Phaser.GameObjects.Graphics;
  private bars!: Phaser.GameObjects.Graphics;
  private fog!: Phaser.GameObjects.Graphics;
  private world!: Phaser.GameObjects.Container;
  private machines!: MachineSprites;
  private enemies!: EnemySprites;
  private movers!: Movers;
  private drawnFacility = '';
  private fx: LiveFx[] = [];
  private tickAcc = 0;
  private pointerTile: { x: number; y: number } | null = null;
  /** The last thing on the map was a finger, not the mouse. */
  private byTouch = false;
  private userZoom = 1;
  private pan = { x: 0, y: 0 };
  private baseImg: Phaser.GameObjects.Image | null = null;
  private mapBgImg: Phaser.GameObjects.Image | null = null;
  private mapOverlaySprite: Phaser.GameObjects.Sprite | null = null;
  /** Ground pictures that could not be loaded. */
  private missing = new Set<string>();

  constructor() {
    super('map');
  }

  preload(): void {
    for (const ov of allMapOverlays()) {
      this.load.spritesheet(ov.key, `assets/${ov.file}`, { frameWidth: ov.frameW, frameHeight: ov.frameH });
    }
    for (const k of (this.registry.get('assetKeys') as string[]) ?? []) {
      const url = assetUrl(k);
      if (url.endsWith('.svg')) this.load.svg(k, url, { width: 128, height: 128 });
      else this.load.image(k, url);
    }
  }

  create(): void {
    this.cameras.main.setBackgroundColor(P.slate900);
    // Everything on the map lives in `world`, sorted by depth every frame: the ground and its markings, then machines
    // and enemies from the back of the map to the front, then what flies, effects and health bars.
    this.world = this.add.container(0, 0);
    this.machines = new MachineSprites(this, this.world);
    this.enemies = new EnemySprites(this, this.world);
    this.movers = new Movers(this, this.world);
    this.terrain = this.add.graphics().setDepth(-10000);
    this.world.add(this.terrain);
    this.overlay = this.add.graphics().setDepth(-9000);
    this.bars = this.add.graphics().setDepth(6000);
    this.fog = this.add.graphics().setDepth(3900);
    this.world.add([this.overlay, this.fog, this.bars]);
    this.input.mouse?.disableContextMenu();
    followGestures(this.game.canvas, document.getElementById('stage')!, {
      hover: (x, y, touch) => {
        this.byTouch = touch;
        this.pointerTile = this.tileAt(x, y);
        this.updateHover();
      },
      canDrag: (touch) => touch || !store.view.placing,
      move: (from, to, zoom) => this.moveView(from.x * this.px, from.y * this.px, to.x * this.px, to.y * this.px, zoom),
      tap: (x, y, touch, button) => this.onTap(x, y, touch, button),
    });
    this.input.on('wheel', (p: Phaser.Input.Pointer, _o: unknown, _dx: number, dy: number) => this.zoomAt(p.x, p.y, dy > 0 ? 0.88 : 1.14));
    this.scale.on('resize', () => {
      this.layout();
      this.shownAt = null; // bring a machine being placed close again
    });
    this.load.on('filecomplete', (key: string) => { if (key === mapBackground(this.drawnFacility)?.key) this.drawGround(); });
    this.load.on('loaderror', (f: { key: string }) => {
      this.missing.add(f.key);
      if (f.key === mapBackground(this.drawnFacility)?.key) this.drawGround();
    });
    this.load.on('complete', () => this.fetchGround());
    this.input.keyboard?.on('keydown-ESC', () => store.set({ placing: null, selected: null }));
    this.input.keyboard?.on('keydown-ZERO', () => { this.userZoom = 1; this.pan = { x: 0, y: 0 }; this.layout(); });
  }

  /** Canvas pixels per layout pixel. */
  private get px(): number {
    return this.scale.displayScale.x || 1;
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
    // The map cannot be dragged out of sight: the middle of the view stays on its diamond, or just beside it.
    const farX = (mw / 2) * z + 0.15 * w;
    const farY = cy * z + 0.15 * h;
    const u = Math.abs(this.pan.x) / farX;
    const v = Math.abs(this.pan.y) / farY;
    if (u + v > 1) {
      // Back to the nearest point of the edge, so that a drag along it slides.
      const x = Phaser.Math.Clamp((u - v + 1) / 2, 0, 1);
      this.pan.x = Math.sign(this.pan.x) * x * farX;
      this.pan.y = Math.sign(this.pan.y) * (1 - x) * farY;
    }
    this.world.setPosition(w / 2 - cx * z + this.pan.x, h / 2 - cy * z + this.pan.y + 10 * this.px);
  }

  private wasFull = false;

  /** A wide map in a tall full-screen view would leave most of it empty, so it opens closer; dragging and pinching show the rest. */
  private followMapFull(): void {
    const full = store.view.mapFull;
    if (full === this.wasFull) return;
    this.wasFull = full;
    const stage = this.game.canvas.parentElement!;
    this.pan = { x: 0, y: 0 };
    this.userZoom = full ? Phaser.Math.Clamp(stage.clientHeight / stage.clientWidth, 1, 1.8) : 1;
    this.before = null;
    this.shownAt = null;
    this.layout();
  }

  /** Zoom by `k` keeping the world point under (sx, sy) on screen still. */
  private zoomAt(sx: number, sy: number, k: number): void {
    this.moveView(sx, sy, sx, sy, k);
  }

  /** Bring the world point under (sx, sy) on screen to (tx, ty), zoomed by `k`. */
  private moveView(sx: number, sy: number, tx: number, ty: number, k: number): void {
    const z0 = this.world.scaleX;
    const wx = (sx - this.world.x) / z0;
    const wy = (sy - this.world.y) / z0;
    this.userZoom = Phaser.Math.Clamp(this.userZoom * k, 0.8, 4);
    this.layout();
    const z1 = this.world.scaleX;
    this.pan.x += tx - wx * z1 - this.world.x;
    this.pan.y += ty - wy * z1 - this.world.y;
    this.layout();
  }

  /** The place on the map under a point of the canvas, in layout pixels. */
  private tileAt(x: number, y: number): { x: number; y: number } {
    const z = this.world.scaleX;
    return unIso((x * this.px - this.world.x) / z, (y * this.px - this.world.y) / z);
  }

  private onTap(x: number, y: number, touch: boolean, button: number): void {
    const g = store.game;
    if (!g) return;
    const t = this.tileAt(x, y);
    this.pointerTile = t;
    if (button === 2) {
      store.set({ placing: null, selected: null });
      return;
    }
    if (store.view.placing) {
      // A finger hides the spot it taps, so a tap only shows the machine there.
      if (touch || store.view.placeAt) {
        if (!nearArrows(x, y)) previewAt(t.x, t.y);
      } else placeHere(round(t.x), round(t.y));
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
    this.followMapFull();
    // Advance battles in real time
    if (g.phase === 'battle' && store.view.speed > 0) {
      this.tickAcc += (deltaMs / 1000) * store.view.speed * balance().tickRate;
      const n = Math.floor(this.tickAcc);
      if (n > 0) {
        this.tickAcc -= n;
        store.act({ type: 'tick', n: Math.min(n, 40) }, true);
      }
    } else this.tickAcc = 0;
    this.syncMachines((Math.min(deltaMs, 100) / 1000) * (g.phase === 'battle' ? store.view.speed : 1));
    this.enemies.expect(g.battles[store.view.facility]?.plan ?? g.nextWaves[store.view.facility]);
    this.enemies.sync(g.battles[store.view.facility], store.view.facility);
    this.movers.sync(g.battles[store.view.facility], store.view.facility);
    this.consumeFx();
    this.drawOverlay();
    this.syncArrows();
    const now = this.time.now;
    this.fx = this.fx.filter((f) => {
      if (now > f.until) { f.g.destroy(); return false; }
      f.update?.(now);
      return true;
    });
    this.world.sort('depth');
  }

  private drawTerrain(): void {
    const fid = store.view.facility;
    this.drawnFacility = fid;
    this.machines.enterFacility(fid, store.game?.facilities[fid]?.machines.map((m) => m.defId) ?? []);
    this.movers.want(store.game?.facilities[fid]?.machines.map((m) => m.defId) ?? []);
    const plan = store.game?.battles[fid]?.plan ?? store.game?.nextWaves[fid];
    this.enemies.enterFacility(plan);
    for (const f of this.fx) f.g.destroy();
    this.fx = [];
    this.missing.clear();
    this.drawGround();
    this.fetchGround();
    // Another town starts from its own whole view, not from a close-up of the last one.
    this.endCloseUp();
    this.shownAt = null;
    this.layout();
  }

  /** Load the next ground picture still to come: of the town on screen, then of the player's other towns, one by one. */
  private fetchGround(): void {
    const own = Object.values(store.game?.facilities ?? {}).filter((f) => f.owned && f.alive).map((f) => f.id);
    for (const fid of [this.drawnFacility, ...own]) {
      const bg = mapBackground(fid);
      if (!bg || this.missing.has(bg.key) || this.textures.exists(bg.key)) continue;
      this.load.image(bg.key, bg.url);
      if (!this.load.isLoading()) this.load.start();
      return;
    }
  }

  /** The town's painted ground once its picture is here; a drawn map for a town without one. */
  private drawGround(): void {
    this.baseImg?.destroy();
    this.baseImg = null;
    this.mapBgImg?.destroy();
    this.mapBgImg = null;
    this.terrain.clear();
    this.mapOverlaySprite?.destroy();
    this.mapOverlaySprite = null;

    const fid = this.drawnFacility;
    const fac = facilityDef(fid);
    const bg = mapBackground(fid);
    if (bg && this.textures.exists(bg.key)) {
      const W = fac.map.width;
      const H = fac.map.height;
      const diamondW = (W + H) * (TW / 2);
      const cx = ((W - H) * (TW / 2)) / 2;
      const cy = ((W + H) * (TW / 4)) / 2;
      const rectW = diamondW * 1.16;
      const rectH = rectW * (9 / 16);
      const rectX = cx - rectW / 2;
      const rectY = cy + 16 - rectH / 2;
      this.mapBgImg = this.add
        .image(rectX + rectW / 2, rectY + rectH / 2, bg.key)
        .setDisplaySize(rectW, rectH)
        .setDepth(-10000);
      this.world.add(this.mapBgImg);
      const ov = mapOverlayDef(fid);
      if (ov && this.textures.exists(ov.key)) {
        const animKey = `${ov.key}_loop`;
        if (!this.anims.exists(animKey)) {
          this.anims.create({
            key: animKey,
            frames: this.anims.generateFrameNumbers(ov.key, { start: 0, end: ov.frames - 1 }),
            frameRate: ov.fps,
            repeat: -1,
          });
        }
        this.mapOverlaySprite = this.add
          .sprite(rectX + rectW / 2, rectY + rectH / 2, ov.key, 0)
          .setDisplaySize(rectW, rectH)
          .setDepth(-9999)
          .play(animKey);
        this.world.add(this.mapOverlaySprite);
      }
    } else if (!bg || this.missing.has(bg.key)) {
      paintTerrain(this.terrain, fid);
      const path = pathOf(fac.map);
      // Base
      const end = path.pts[path.pts.length - 1];
      const be = iso(end[0], end[1]);
      this.baseImg = this.add.image(be.x, be.y, 'icon_base').setOrigin(0.5, 0.8).setDisplaySize(86, 86).setDepth(be.y);
      this.world.add(this.baseImg);
    }
  }

  /** Where the machine being placed is shown: the spot chosen by touch, or under the mouse. */
  private ghostSpot(): PlaceCheck | null {
    const at = store.view.placeAt;
    if (at) return checkAt(at.x, at.y);
    return this.pointerTile && !this.byTouch ? checkAt(round(this.pointerTile.x), round(this.pointerTile.y)) : null;
  }

  private shownAt: { x: number; y: number } | null = null;

  /** The view before a tap brought the map closer, and the zoom that tap chose. */
  private before: { zoom: number; pan: { x: number; y: number }; chosen: number } | null = null;

  /** A small map would show the machine too small to place well, so it comes closer until the machine is placed. */
  private closeUp(x: number, y: number): void {
    const z = this.world.scaleX / this.px;
    if (z >= CLOSE) return;
    const zoom = this.userZoom;
    const pan = { ...this.pan }; // zooming changes it in place
    const p = iso(x, y);
    this.zoomAt(this.world.x + p.x * this.world.scaleX, this.world.y + p.y * this.world.scaleX, CLOSE / z);
    this.before = { ...(this.before ?? { zoom, pan }), chosen: this.userZoom };
  }

  private endCloseUp(): void {
    const b = this.before;
    this.before = null;
    if (!b || this.userZoom !== b.chosen) return; // the player has zoomed since
    this.userZoom = b.zoom;
    this.pan = b.pan;
    this.layout();
  }

  /** Keep the arrows around the chosen spot, and move the map when the spot is too near its edge for them. */
  private syncArrows(): void {
    const at = store.view.placeAt;
    const m = placingMachine();
    const show = !!at && !!m && store.game!.phase !== 'gameover';
    if (show && !this.shownAt) this.closeUp(at.x, at.y);
    else if (!show) this.endCloseUp();
    const z = this.world.scaleX / this.px; // layout pixels per map pixel
    // One step is about 4 layout pixels long, so that it can be seen at any zoom.
    setStep(Phaser.Math.Clamp(Math.round(4 / (0.1 * Math.hypot(TW / 2, TW / 4) * z)), 1, 3) / 10);
    if (!show) {
      this.shownAt = null;
      layArrows(null);
      return;
    }
    const f = machineDef(m.defId).footprint;
    const size = Math.max(f.w, f.h) * z;
    const p = iso(at.x, at.y);
    const place = () => ({ x: this.world.x / this.px + p.x * z, y: this.world.y / this.px + p.y * z - 8 * size });
    let c = place();
    if (at !== this.shownAt) {
      this.shownAt = at;
      const stage = this.game.canvas.parentElement!;
      const bar = document.getElementById('placebar')!.getBoundingClientRect();
      const r = reach(size);
      const w = stage.clientWidth;
      const h = Math.min(stage.clientHeight, (bar.height ? bar.top : Infinity) - stage.getBoundingClientRect().top);
      const inside = (v: number, edge: number, full: number) => (full > 2 * edge ? Phaser.Math.Clamp(v, edge, full - edge) : full / 2);
      const dx = inside(c.x, r.x + 28, w) - c.x;
      const dy = inside(c.y, r.y + 28, h) - c.y;
      if (dx || dy) {
        this.pan.x += dx * this.px;
        this.pan.y += dy * this.px;
        this.layout();
        c = place();
      }
    }
    layArrows({ ...c, size });
  }

  private syncMachines(dt: number): void {
    const g = store.game!;
    const fs = g.facilities[store.view.facility];
    this.machines.sync(fs?.machines ?? [], g.battles[store.view.facility], dt, store.view.selected);
    const placing = placingMachine();
    const c = this.ghostSpot();
    if (placing && c) {
      this.machines.setGhost(placing.defId, c.x, c.y, c.ok, !!store.view.placeAt);
    } else this.machines.setGhost(null, 0, 0, true);
  }

  private consumeFx(): void {
    const g = store.game!;
    for (const [fid, bt] of Object.entries(g.battles)) {
      if (fid !== store.view.facility) { bt.fx.length = 0; continue; }
      const list = bt.fx.splice(0, bt.fx.length);
      // Avoid flooding at high speeds
      const max = 120;
      let last: { f: Extract<Fx, { k: 'shot' }>; flight: Flight } | null = null;
      const salvo = new Map<number, number>();
      for (const f of list.slice(-max)) {
        if (f.k === 'shot') {
          last = { f, flight: this.flight(f, bt) };
          if (f.behavior === 'salvo') {
            const n = salvo.get(f.from) ?? 0;
            last.flight.wait = (n * 70) / Math.sqrt(Math.max(1, store.view.speed));
            salvo.set(f.from, n + 1);
          }
        }
        // A blast right after a shot, at the same place, is that shot landing
        const lands = f.k === 'shot' || (f.k === 'boom' && last?.f.x2 === f.x && last.f.y2 === f.y);
        this.spawnFx(f, f.k === 'beam' ? this.flight(f, bt) : lands ? last!.flight : null);
      }
    }
  }

  private flight(f: Extract<Fx, { k: 'shot' | 'beam' }>, bt: Battle): Flight {
    return {
      x: f.x2,
      y: f.y2,
      rise: f.toDef ? this.enemies.height(f.toDef) * (enemyDef(f.toDef).flying ? 0.7 : 0.45) : 0,
      wait: 0,
      ms: flightTime(f.k === 'shot' ? f.behavior : 'beam') / Math.sqrt(Math.max(1, store.view.speed)),
      target: () => {
        const e = bt.enemies.find((o) => o.id === f.to && o.alive);
        return e && { x: e.x, y: e.y };
      },
    };
  }

  private spawnFx(f: Fx, flight: Flight | null): void {
    if (f.k === 'hitMachine') this.machines.hit(f.uid);
    else if (f.k === 'leak') this.cameras.main.shake(300, 0.01);
    else {
      const from = 'from' in f && f.from !== undefined ? this.machines.muzzle(f.from) : null;
      const high = 'defId' in f ? this.enemies.height(f.defId) * (enemyDef(f.defId).flying ? 0.75 : 0.45) : 0;
      spawnFx(this, this.world, f, this.time.now, this.fx, { from, flight, high });
    }
  }

  /** Burning ground: a scorched glow with small flames, each flickering in its own time. */
  private fire(p: Patch, t: number): void {
    const thin = Math.min(1, (p.until - t) / 1.2);
    if (thin <= 0) return;
    for (const [share, color, alpha] of [[1, p.oil > 0 ? P.umber500 : P.ink, 0.22], [0.86, P.rust, 0.14], [0.55, P.ochre, 0.14]] as [number, string, number][]) {
      this.overlay.fillStyle(hex(color), alpha * thin);
      this.overlay.fillPoints(isoCircle(p.x, p.y, p.r * share, 24).map((q) => new Phaser.Math.Vector2(q.x, q.y)), true);
    }
    const n = Math.round(9 + p.r * 6);
    for (let i = 0; i < n; i++) {
      const a = i * 2.4 + p.x;
      const d = p.r * 0.85 * Math.sqrt((i + 0.5) / n);
      const q = iso(p.x + Math.cos(a) * d, p.y + Math.sin(a) * d);
      const h = (9 + 5 * Math.sin(t * 8 + i * 1.9) + (i % 3) * 3) * (1 - 0.35 * (d / p.r)) * thin;
      const lean = 2 * Math.sin(t * 5 + i);
      for (const [w, tall, color, alpha] of [[4.2, h, P.rust, 0.7], [2.6, h * 0.68, P.ochre, 0.85], [1.3, h * 0.38, P.ochreLight, 0.95]] as [number, number, string, number][]) {
        this.overlay.fillStyle(hex(color), alpha * thin);
        this.overlay.fillEllipse(q.x, q.y - w * 0.4, w * 2, w * 1.4);
        this.overlay.fillTriangle(q.x - w, q.y - w * 0.4, q.x + w, q.y - w * 0.4, q.x + lean, q.y - tall);
      }
    }
  }

  /** A cloud lying on the road: slow puffs drifting round its middle, thinning out at the end. */
  private gas(p: Patch, t: number): void {
    const thin = Math.min(1, (p.until - t) / 1.2);
    if (thin <= 0) return;
    const [low, high] = p.slow > 0 ? ['#8f86b8', '#b9b0dc'] : p.mark ? ['#7d7a5c', '#a9a37c'] : ['#7f9a3e', '#b4cc6a'];
    this.overlay.fillStyle(hex(low), 0.3 * thin);
    this.overlay.fillPoints(isoCircle(p.x, p.y, p.r, 24).map((q) => new Phaser.Math.Vector2(q.x, q.y)), true);
    for (let i = 0; i < 9; i++) {
      const a = i * 2.4 + t * (i % 2 ? 0.35 : -0.25);
      const q = iso(p.x + Math.cos(a) * p.r * 0.72 * Math.sqrt((i + 0.5) / 9), p.y + Math.sin(a) * p.r * 0.72 * Math.sqrt((i + 0.5) / 9));
      this.fog.fillStyle(hex(i % 3 ? low : high), 0.26 * thin);
      this.fog.fillCircle(q.x, q.y - 8 - 5 * Math.sin(t * 1.3 + i), p.r * (11 + (i % 3) * 3));
    }
  }

  /** A machine's health, just below the front corner of its platform. */
  private machineBar(id: string, x: number, y: number, share: number, color: string): void {
    const q = iso(x, y);
    const f = machineDef(id).footprint;
    const top = q.y + (f.w + f.h) * (TW / 8) + 3;
    this.bars.fillStyle(hex(P.ink), 0.8);
    this.bars.fillRect(q.x - 16, top, 32, 5);
    this.bars.fillStyle(hex(color), 1);
    this.bars.fillRect(q.x - 15, top + 1, 30 * Math.max(0, share), 3);
  }

  private drawOverlay(): void {
    const g = store.game!;
    const o = this.overlay;
    const bars = this.bars;
    o.clear();
    bars.clear();
    this.fog.clear();
    const fs = g.facilities[store.view.facility];
    const bt = g.battles[store.view.facility];
    // Selected machine range
    const sel = store.view.selected ? fs?.machines.find((m) => m.uid === store.view.selected) : null;
    const placing = placingMachine();
    const spot = this.ghostSpot();
    const showRange = (m: Machine, x: number, y: number, ok: boolean) => {
      const st = machineStats({ ...m, pos: { x, y } }, fs, g.day);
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
    if (placing && spot) {
      showRange(placing, spot.x, spot.y, spot.ok);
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
    // Tar patches, gas and mines
    if (bt) {
      for (const p of bt.patches) {
        if (p.gas) { this.gas(p, bt.t); continue; }
        if (p.fire) { this.fire(p, bt.t); continue; }
        o.fillStyle(hex(p.glue ? P.paperDim : p.oil > 0 ? P.umber500 : P.ink), p.glue ? 0.3 : 0.45);
        o.fillPoints(isoCircle(p.x, p.y, p.r, 20).map((q) => new Phaser.Math.Vector2(q.x, q.y)), true);
      }
      // Those who cover, hide, hasten or heal others: how far that reaches is drawn on the ground around them
      for (const e of bt.enemies) {
        const reach = e.alive && !lying(bt, e) ? auraReach(enemyDef(e.defId)) : 0;
        if (!reach) continue;
        const [dark, main] = toneOf(enemyDef(e.defId));
        const pts = isoCircle(e.x, e.y, reach * (0.97 + 0.03 * Math.sin(bt.t * 3 + e.id)), 32).map((q) => new Phaser.Math.Vector2(q.x, q.y));
        o.fillStyle(dark, 0.1);
        o.fillPoints(pts, true);
        o.lineStyle(1.5, main, 0.45);
        o.strokePoints(pts, true);
      }
      const path = pathOf(facilityDef(fs.id).map);
      for (const m of bt.machines) {
        if (this.machines.hasLaid(m.defId)) continue;
        for (const ms of m.mines) {
          const p = pointAt(path, ms);
          const q = iso(p.x, p.y);
          o.fillStyle(hex(P.ink), 0.7);
          o.fillEllipse(q.x, q.y, 15, 9);
          o.fillStyle(hex(P.rust), 1);
          o.fillEllipse(q.x, q.y - 1.5, 10, 6.5);
          o.fillStyle(hex(P.ochreLight), 1);
          o.fillCircle(q.x, q.y - 3, 1.6);
        }
      }
      // HP bars
      for (const e of bt.enemies) {
        if (!e.alive || (e.hp >= e.maxHp && (!e.ward || e.ward <= 0 || e.ward >= (e.wardMax ?? 0)))) continue;
        const def = enemyDef(e.defId);
        const q = iso(e.x, e.y);
        const w = def.boss ? 70 : 30;
        const y = q.y - this.enemies.height(e.defId) - 7;
        bars.fillStyle(hex(P.ink), 0.8);
        bars.fillRect(q.x - w / 2 - 1, y - 1, w + 2, 6);
        bars.fillStyle(hex(def.boss ? P.ochre : P.bad), 1);
        bars.fillRect(q.x - w / 2, y, w * Math.max(0, e.hp / e.maxHp), 4);
        if (e.ward && e.ward > 0) {
          bars.fillStyle(hex(P.frost), 1);
          bars.fillRect(q.x - w / 2, y - 6, w * Math.min(1, e.ward / (e.wardMax ?? e.ward)), 3);
        }
        if (e.bellHp > 0) {
          bars.fillStyle(hex(P.gold), 1);
          bars.fillRect(q.x - w / 2, y - 6, w * Math.max(0, e.bellHp / ((def.params?.bellHp ?? 1) * bt.plan.hpMult)), 3);
        }
      }
      for (const m of bt.machines) {
        if (m.dead || m.hp >= m.maxHp) continue;
        this.machineBar(m.defId, m.x, m.y, m.hp / m.maxHp, P.good);
      }
    } else {
      // Barricade wear between waves
      for (const m of fs?.machines ?? []) {
        if (!m.pos) continue;
        const d = machineDef(m.defId);
        if (d.behavior !== 'barricade' && d.behavior !== 'decoy') continue;
        const max = machineStats(m, fs, g.day).hp;
        if (m.hp >= max) continue;
        this.machineBar(m.defId, m.pos.x, m.pos.y, m.hp / max, P.ochre);
      }
    }
  }
}



// Machine sprites. Each machine is drawn in two layers rendered from a Blender model (art/machines): a base that stands
// still, and a top that turns toward what the machine shoots at and plays its firing frames. Sheets are loaded when a
// town's machines need them, with the still portrait standing in until they arrive.
import Phaser from 'phaser';
import { aimTarget } from '../core/battle/machines';
import type { Battle, BMachine } from '../core/battle/model';
import { facilityDef, machineDef } from '../core/content';
import { dirAt, nearestOnPath, pathOf, pointAt } from '../core/path';
import type { Machine } from '../core/types';
import { facing, recoil, restAngle, sheetColumn, TAU, turnToward } from './aim';
import { machineSheet, machineSheetUrl, type MachineSheet } from './assets';
import { FLASH_ORIGIN, FLASH_UNIT, flashTexture } from './flash';
import { iso, TW } from './iso';

/** Map pixels per tile unit across the screen, and per unit of height. */
const UNIT = 32 * Math.SQRT2;
const RISE = UNIT * Math.sqrt(0.75);
/** Depth of shots in the air: over the machines and enemies. */
export const AIR = 4000;
/** Sheet pixels kept in memory: when a town needs more, the ones used longest ago that it doesn't need are dropped. */
const BUDGET = 14e6;
/** How far a mine layer stands behind the middle of the road, in map pixels. */
const FAR = 6;
/** Milliseconds a muzzle flash lasts. */
const FLASH = 80;
/** Seconds before a sheet that failed to load is asked for again. */
const RETRY = 6;

const sheetKey = (id: string): string => `machinesheet_${id}`;

interface Sprite {
  id: string;
  base: Phaser.GameObjects.Image;
  top: Phaser.GameObjects.Image;
  flash?: Phaser.GameObjects.Image;
  x: number;
  y: number;
  rest: number;
  angle: number;
  aim: number;
  /** Seconds until it looks for a new target. */
  look: number;
  target: number;
  shots: number;
  /** Seconds since its last shot. */
  since: number;
  clock: number;
  /** Scene time until which it glows from a blow. */
  hurt: number;
  /** Scene time of the muzzle flash's end, and a random number that makes each one a little different. */
  lit: number;
  wild: number;
}

export interface Muzzle {
  x: number;
  y: number;
  angle: number;
  id: string;
  /** Draw what leaves it at this depth: behind the machine when it flies up the screen, else over everything. */
  depth: number;
}

/** The angle of the picture shown, which is the nearest one drawn. */
const shownAngle = (s: Sprite, sh: MachineSheet): number => (sh.dirs > 1 ? (facing(s.angle, sh.dirs) / sh.dirs) * TAU : 0);

export class MachineSprites {
  private sprites = new Map<number, Sprite>();
  private ghost: Sprite | null = null;
  /** Pictures of the mines on the road, reused from frame to frame. */
  private mines: Phaser.GameObjects.Image[] = [];
  private loading = new Set<string>();
  private failed = new Map<string, number>();
  /** Loaded sheets, the ones used longest ago first. */
  private used = new Map<string, number>();
  private fid = '';

  constructor(private scene: Phaser.Scene, private world: Phaser.GameObjects.Container) {}

  /** Start on another map: drop the old sprites, fetch this town's sheets, and free old ones beyond the budget. */
  enterFacility(fid: string, ids: string[]): void {
    this.fid = fid;
    for (const s of this.sprites.values()) this.drop(s);
    this.sprites.clear();
    this.setGhost(null, 0, 0, true);
    const want = new Set(ids);
    // The sheets about to load count too, at about a million pixels each
    let total = [...this.used.values()].reduce((a, b) => a + b, 0) + [...want].filter((id) => !this.used.has(id)).length * 1e6;
    for (const [id, size] of [...this.used]) {
      if (total <= BUDGET) break;
      if (want.has(id)) continue;
      this.scene.textures.remove(sheetKey(id));
      this.used.delete(id);
      total -= size;
    }
    for (const id of want) this.request(id);
  }

  private drop(s: Sprite): void {
    s.base.destroy();
    s.top.destroy();
    s.flash?.destroy();
  }

  /** The machine's sheet once its picture is loaded; asks for it otherwise. */
  private sheet(id: string): MachineSheet | null {
    const sh = machineSheet(id);
    if (!sh) return null;
    if (this.used.has(id)) return sh;
    this.request(id);
    return null;
  }

  private request(id: string): void {
    const sh = machineSheet(id);
    const now = this.scene.time.now;
    if (!sh || this.loading.has(id) || now < (this.failed.get(id) ?? 0)) return;
    const size = this.used.get(id);
    if (size !== undefined) { // most recently used goes last
      this.used.delete(id);
      this.used.set(id, size);
      return;
    }
    const key = sheetKey(id);
    const load = this.scene.load;
    const done = `filecomplete-image-${key}`;
    const settle = (ok: boolean): void => {
      load.off(done, onDone);
      load.off('loaderror', onError);
      this.loading.delete(id);
      if (!ok) this.failed.set(id, this.scene.time.now + RETRY * 1000);
    };
    const onDone = (): void => { settle(true); this.addFrames(id, sh); };
    const onError = (file: { key: string }): void => { if (file.key === key) settle(false); };
    this.loading.add(id);
    load.on(done, onDone);
    load.on('loaderror', onError);
    load.image(key, machineSheetUrl(sh));
    if (!load.isLoading()) load.start();
  }

  private addFrames(id: string, sh: MachineSheet): void {
    const tex = this.scene.textures.get(sheetKey(id));
    const add = (prefix: string, r: number[]): void => {
      for (let i = 0; i * 6 < r.length; i++) {
        const [x, y, w, h, px, py] = r.slice(i * 6, i * 6 + 6);
        const f = tex.add(prefix + i, 0, x, y, w, h);
        if (!f) continue;
        f.customPivot = true;
        f.pivotX = px / w;
        f.pivotY = py / h;
      }
    };
    add('b', sh.base);
    add('l', sh.laid ?? []);
    add('t', sh.frames);
    const img = tex.source[0];
    this.used.set(id, img.width * img.height);
  }

  private make(id: string, x: number, y: number): Sprite {
    const base = this.scene.add.image(0, 0, `machine_${id}`);
    const top = this.scene.add.image(0, 0, `machine_${id}`).setVisible(false);
    this.world.add([base, top]);
    const s: Sprite = { id, base, top, x: NaN, y: NaN, rest: 0, angle: 0, aim: 0, look: 0, target: -1, shots: -1, since: 99, clock: Math.random() * 10, hurt: 0, lit: 0, wild: 0 };
    this.move(s, x, y);
    s.angle = s.rest;
    return s;
  }

  private move(s: Sprite, x: number, y: number): void {
    if (s.x === x && s.y === y) return;
    s.x = x;
    s.y = y;
    const sh = machineSheet(s.id);
    if (sh && sh.base.length > 6) { // road machines stand across the road
      const path = pathOf(facilityDef(this.fid).map);
      const d = dirAt(path, nearestOnPath(path, x, y).s);
      s.rest = s.angle = Math.atan2(d.y, d.x);
    } else if (machineDef(s.id).behavior === 'roller') { // towards the spot where it lets go
      const path = pathOf(facilityDef(this.fid).map);
      const p = pointAt(path, nearestOnPath(path, x, y).s);
      s.rest = Math.atan2(p.y - y, p.x - x);
    } else s.rest = restAngle(this.fid, s.id, x, y);
    s.aim = s.rest;
  }

  /** Draw a town's machines. `dt` is the time passed in the battle, or on the clock between battles. */
  sync(machines: Machine[], bt: Battle | undefined, dt: number, selected: number | null): void {
    // A gun points exactly where it shoots
    for (const f of bt?.fx ?? []) {
      if (f.k !== 'shot' && f.k !== 'beam' && f.k !== 'cone' && f.k !== 'bite') continue;
      const s = this.sprites.get(f.from);
      if (!s || (machineSheet(s.id)?.base.length ?? 0) > 6) continue; // a road machine stands as it stands
      s.angle = s.aim = f.k === 'cone' ? f.a : f.k === 'bite' ? Math.atan2(f.pts[0][1] - s.y, f.pts[0][0] - s.x) : Math.atan2(f.y2 - f.y1, f.x2 - f.x1);
    }
    const seen = new Set<number>();
    for (const m of machines) {
      if (!m.pos) { this.request(m.defId); continue; }
      seen.add(m.uid);
      let s = this.sprites.get(m.uid);
      if (!s) this.sprites.set(m.uid, (s = this.make(m.defId, m.pos.x, m.pos.y)));
      this.move(s, m.pos.x, m.pos.y);
      const bm = bt?.machines.find((o) => o.uid === m.uid);
      this.think(s, bt, bm, dt);
      const idle = !!bm && (bm.stunUntil > bt!.t || bm.blindUntil > bt!.t);
      const tint = bm?.dead ? 0x333333 : s.hurt > this.scene.time.now ? 0xff8866 : idle ? 0x8899aa : selected === m.uid ? 0xfff0c0 : null;
      this.draw(s, tint, bm?.dead ? 0.6 : 1, 1);
    }
    for (const [uid, s] of this.sprites) {
      if (!seen.has(uid)) { this.drop(s); this.sprites.delete(uid); }
    }
    this.drawMines(bt);
  }

  /** Whether what this machine leaves on the road has a picture by now. */
  hasLaid(id: string): boolean {
    return this.used.has(id) && !!machineSheet(id)?.laid;
  }

  private drawMines(bt: Battle | undefined): void {
    let n = 0;
    for (const m of bt?.machines ?? []) {
      if (!m.mines.length || !this.hasLaid(m.defId)) continue;
      const path = pathOf(facilityDef(this.fid).map);
      for (const s of m.mines) {
        const at = pointAt(path, s);
        const p = iso(at.x, at.y);
        if (n === this.mines.length) this.world.add((this.mines[n] = this.scene.add.image(0, 0, sheetKey(m.defId), 'l0')));
        this.mines[n++].setTexture(sheetKey(m.defId), 'l0').setScale(UNIT / machineSheet(m.defId)!.density).setPosition(p.x, p.y).setDepth(p.y).setVisible(true);
      }
    }
    for (; n < this.mines.length; n++) this.mines[n].setVisible(false);
  }

  /** Follow the target, count the time since the last shot. */
  private think(s: Sprite, bt: Battle | undefined, bm: BMachine | undefined, dt: number): void {
    s.clock += dt;
    s.since += dt;
    if (!bm) s.shots = -1;
    else {
      if (s.shots >= 0 && bm.shots > s.shots) {
        s.since = 0;
        s.lit = this.scene.time.now + FLASH;
        s.wild = Math.random();
      }
      s.shots = bm.shots;
    }
    const sh = machineSheet(s.id);
    if (!sh || sh.dirs < 2 || sh.base.length > 6) return;
    if (bt && bm) {
      if (bm.dead || bm.stunUntil > bt.t || bm.blindUntil > bt.t) return;
      if (bm.behavior === 'roller') { s.angle = turnToward(s.angle, s.rest, 5, dt); return; } // stands ready at the road
      s.look -= dt;
      let e = s.look > 0 ? bt.enemies.find((o) => o.id === s.target && o.alive) : undefined;
      if (!e && dt > 0) {
        e = aimTarget(bt, bm) ?? undefined;
        s.target = e?.id ?? -1;
        s.look = 0.12 + Math.random() * 0.06;
      }
      if (e) s.aim = Math.atan2(e.y - s.y, e.x - s.x);
    } else s.aim = s.rest;
    s.angle = turnToward(s.angle, s.aim, (bt ? 9 : 2.5) / Math.max(0.9, machineDef(s.id).footprint.w), dt);
  }

  private draw(s: Sprite, tint: number | null, alpha: number, lift: number): void {
    const { base, top } = s;
    const p = iso(s.x, s.y);
    // Mine layers stand at the far edge of the road, behind whoever walks past
    const depth = machineDef(s.id).behavior === 'mines' ? p.y - FAR : p.y + lift;
    const sh = this.sheet(s.id);
    if (sh) {
      const key = sheetKey(s.id);
      if (base.texture.key !== key) {
        base.setTexture(key, 'b0');
        if (sh.frames.length) top.setTexture(key, 't0').setVisible(true);
        base.setScale(UNIT / sh.baseDensity);
        top.setScale(UNIT / sh.density);
      }
      base.setFrame(`b${facing(s.angle, sh.base.length / 6)}`);
      if (sh.frames.length) top.setFrame(`t${facing(s.angle, sh.dirs) * (sh.idle + sh.fire.length) + sheetColumn(sh, s.since, s.clock)}`);
    } else {
      const [d, px, py] = machineSheet(s.id)?.portrait ?? [128 / (Math.max(machineDef(s.id).footprint.w, 0.9) * TW * 1.25) * UNIT, 64, 105];
      base.setScale(((UNIT / d) * 128) / base.width).setOrigin(px / 128, py / 128);
    }
    for (const o of [base, top]) {
      o.setPosition(p.x, p.y).setDepth(o === top ? depth + 0.01 : depth).setAlpha(alpha);
      if (tint === null) o.clearTint();
      else o.setTint(tint);
    }
    const [back, down, seconds] = sh?.kick ?? [0, 0, 0];
    const k = recoil(s.since, seconds);
    if (k) {
      const a = shownAngle(s, sh!);
      const d = iso(Math.cos(a) * back * k, Math.sin(a) * back * k);
      top.setPosition(p.x - d.x, p.y - d.y + down * k * RISE);
    }
    this.drawFlash(s, sh);
  }

  /** The burst of light at the muzzle just after a shot. */
  private drawFlash(s: Sprite, sh: MachineSheet | null): void {
    const left = (s.lit - this.scene.time.now) / FLASH;
    const [kind, size, tilt] = sh?.flash ?? ['', 0, 0];
    const key = left > 0 ? flashTexture(this.scene, kind) : undefined;
    if (!key) {
      s.flash?.setVisible(false);
      return;
    }
    if (!s.flash) this.world.add((s.flash = this.scene.add.image(0, 0, key).setOrigin(FLASH_ORIGIN, 0.5)));
    const m = this.muzzleOf(s);
    const d = iso(Math.cos(m.angle) * Math.cos(tilt), Math.sin(m.angle) * Math.cos(tilt));
    const y = d.y - Math.sin(tilt) * RISE;
    const long = Math.hypot(d.x, y) / UNIT; // shorter when it points at the viewer or away
    const scale = ((size * UNIT) / FLASH_UNIT) * (0.85 + 0.35 * s.wild) * (0.65 + 0.35 * left);
    s.flash.setTexture(key).setVisible(true).setPosition(m.x, m.y).setDepth(m.depth)
      .setRotation(Math.atan2(y, d.x) + (s.wild - 0.5) * 0.2)
      .setScale(scale * (0.6 + 0.4 * long), scale * (s.wild > 0.5 ? 1 : -1))
      .setAlpha(Math.min(1, left * 2));
  }

  /** The machine being placed, under the pointer or solid where a tap chose; null removes it. */
  setGhost(id: string | null, x: number, y: number, ok: boolean, solid = false): void {
    if (this.ghost && this.ghost.id !== id) {
      this.drop(this.ghost);
      this.ghost = null;
    }
    if (!id) return;
    const g = (this.ghost ??= this.make(id, x, y));
    this.move(g, x, y);
    g.angle = g.rest;
    this.draw(g, !ok ? 0xff7766 : solid ? 0xffffff : 0xc8ffd0, solid ? 1 : 0.65, 2);
  }

  /** A blow landed on a machine: it glows, and a barrier with an answer (spikes, floodgate, bell) plays it. */
  hit(uid: number): void {
    const s = this.sprites.get(uid);
    if (!s) return;
    s.hurt = this.scene.time.now + 120;
    const sh = machineSheet(s.id);
    if (sh && machineDef(s.id).behavior === 'barricade' && s.since >= sh.end) s.since = 0;
  }

  /** Where a machine's shots leave from, in map pixels. */
  muzzle(uid: number): Muzzle | null {
    const s = this.sprites.get(uid);
    return s ? this.muzzleOf(s) : null;
  }

  private muzzleOf(s: Sprite): Muzzle {
    const p = iso(s.x, s.y);
    const sh = machineSheet(s.id);
    if (!sh?.muzzles.length) return { x: p.x, y: p.y - 22, angle: s.angle, id: s.id, depth: AIR };
    const [f, q, h] = sh.muzzles[Math.max(0, s.shots) % sh.muzzles.length];
    const a = shownAngle(s, sh);
    const m = iso(s.x + f * Math.cos(a) - q * Math.sin(a), s.y + f * Math.sin(a) + q * Math.cos(a));
    return { x: m.x, y: m.y - h * RISE, angle: a, id: s.id, depth: Math.sin(a) + Math.cos(a) < 0 ? p.y + 1.005 : AIR };
  }
}

// Animated enemy sprites. The sheets are rendered from Blender models (art/enemies) in eight facings;
// each is loaded when a map that needs it is opened, with the still portrait standing in until it arrives.
import Phaser from 'phaser';
import type { Battle, BEnemy } from '../core/battle/model';
import { enemyDef, facilityDef } from '../core/content';
import { dirAt, pathOf } from '../core/path';
import { enemySheet, enemySheetUrl } from './assets';
import { iso, TW } from './iso';

const sheetKey = (id: string): string => `enemysheet_${id}`;
const FLY_HEIGHT = 26;
/** Hovering enemies animate on the clock; the rest step in time with the ground they cover. */
const HOVERS = new Set(['cinder_wisp', 'hollow_choir', 'pale_ferryman']);

/** Width in map pixels of an enemy's whole cell. */
function cellWidth(id: string): number {
  const d = enemyDef(id);
  const w = d.size * 2 * TW * (d.boss ? 1.6 : 1.4);
  const sh = enemySheet(id);
  return sh ? w * sh.scale * (d.boss ? 1.55 : 1.9) : w;
}

/** Walk cycles per second at normal speed: small quick things scurry, big ones plod. */
const cadence = (speed: number): number => 0.7 + 0.55 * speed;

export class EnemySprites {
  private sprites = new Map<number, Phaser.GameObjects.Image>();
  /** Sprites of fallen enemies, fading out. */
  private dying = new Set<Phaser.GameObjects.Image>();
  private loading = new Set<string>();

  constructor(private scene: Phaser.Scene, private world: Phaser.GameObjects.Container) {}

  /** Start on another map: drop the old sprites, free sheets the next wave here doesn't use, and fetch the ones it does. */
  enterFacility(fid: string, upcoming: string[]): void {
    for (const s of [...this.sprites.values(), ...this.dying]) {
      this.scene.tweens.killTweensOf(s);
      s.destroy();
    }
    this.sprites.clear();
    this.dying.clear();
    const want = new Set([...facilityDef(fid).enemies, ...upcoming]);
    for (const key of this.scene.textures.getTextureKeys()) {
      if (key.startsWith('enemysheet_') && !want.has(key.slice('enemysheet_'.length))) this.scene.textures.remove(key);
    }
    for (const id of want) this.request(id);
  }

  /** Height of the figure above its ground point, in map pixels. */
  height(id: string): number {
    const sh = enemySheet(id);
    const d = enemyDef(id);
    return sh ? cellWidth(id) * sh.top : d.size * TW * 1.9 + (d.flying ? FLY_HEIGHT : 0);
  }

  private request(id: string): void {
    const sh = enemySheet(id);
    const key = sheetKey(id);
    if (!sh || this.loading.has(id) || this.scene.textures.exists(key)) return;
    this.loading.add(id);
    const load = this.scene.load;
    load.once(`filecomplete-spritesheet-${key}`, () => this.loading.delete(id));
    load.spritesheet(key, enemySheetUrl(sh), { frameWidth: sh.cell, frameHeight: sh.cell });
    if (!load.isLoading()) load.start();
  }

  sync(bt: Battle | undefined, fid: string): void {
    const seen = new Set<number>();
    for (const e of bt?.enemies ?? []) {
      if (!e.alive) continue;
      seen.add(e.id);
      this.draw(bt!, e, fid);
    }
    for (const [id, s] of this.sprites) {
      if (seen.has(id)) continue;
      this.sprites.delete(id);
      this.dying.add(s);
      const done = (): void => {
        this.dying.delete(s);
        s.destroy();
      };
      this.scene.tweens.add({ targets: s, alpha: 0, scaleY: s.scaleY * 0.45, duration: 220, onComplete: done });
    }
  }

  private draw(bt: Battle, e: BEnemy, fid: string): void {
    const def = enemyDef(e.defId);
    const sh = enemySheet(e.defId);
    const key = sheetKey(e.defId);
    const animated = !!sh && this.scene.textures.exists(key);
    if (!animated) this.request(e.defId);
    const w = cellWidth(e.defId);
    let s = this.sprites.get(e.id);
    if (!s) {
      s = this.scene.add.image(0, 0, animated ? key : `enemy_${e.defId}`).setOrigin(0.5, sh?.originY ?? 0.9).setDisplaySize(w, w);
      this.world.add(s);
      this.sprites.set(e.id, s);
    } else if (animated && s.texture.key !== key) s.setTexture(key, 0).setDisplaySize(w, w);

    const stunned = e.stunUntil > bt.t;
    let lift = 0;
    if (animated) {
      if (!stunned) s.setFrame(this.frame(bt, e, sh, fid));
    } else if (!sh) {
      const now = this.scene.time.now;
      lift = def.flying ? FLY_HEIGHT - Math.sin(now / 180 + e.id) * 4 : Math.abs(Math.sin(now / 140 + e.id)) * 2;
    }
    const p = iso(e.x, e.y);
    s.setPosition(p.x, p.y - lift);
    s.setDepth(p.y + (def.flying ? 3000 : 0));
    s.setAlpha(e.burrowUntil > bt.t ? 0.25 : 1);
    if (stunned) s.setTint(0x99aacc);
    else if (e.burnUntil > bt.t) s.setTint(0xffb080);
    else if (e.slowUntil > bt.t && e.slow > 0) s.setTint(0xb8e0ff);
    else if (e.rotUntil > bt.t) s.setTint(0xb0c080);
    else s.clearTint();
  }

  private frame(bt: Battle, e: BEnemy, sh: NonNullable<ReturnType<typeof enemySheet>>, fid: string): number {
    const def = enemyDef(e.defId);
    const d = dirAt(pathOf(facilityDef(fid).map), e.s);
    const back = e.fearUntil > bt.t ? sh.dirs / 2 : 0; // runs the other way
    const turn = Math.round((Math.atan2(d.y, d.x) / (Math.PI * 2)) * sh.dirs + back);
    const row = ((turn % sh.dirs) + sh.dirs) % sh.dirs;
    const own = e.id * 0.37; // so a crowd doesn't march in lockstep
    const loop = (phase: number, n: number): number => Math.floor((phase - Math.floor(phase)) * n) % n;
    let col: number;
    if (e.blocked && sh.attack > 0) col = sh.walk + loop(bt.t * 1.5 + own, sh.attack);
    else if (def.flying || HOVERS.has(e.defId)) col = loop(bt.t * (def.flying ? 2 : 1.1) + own, sh.walk);
    else col = loop((e.s * cadence(def.speed)) / def.speed + own, sh.walk);
    return row * (sh.walk + sh.attack) + col;
  }
}

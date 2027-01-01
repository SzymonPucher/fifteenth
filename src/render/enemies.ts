// Animated enemy sprites. The sheets are rendered from Blender models (art/enemies) in eight facings;
// each is loaded when a map that needs it is opened, with the still portrait standing in until it arrives.
import Phaser from 'phaser';
import { lying, type Battle, type BEnemy } from '../core/battle/model';
import { oddNum } from '../core/battle/oddities';
import { enemyDef, facilityDef } from '../core/content';
import { dirAt, pathOf } from '../core/path';
import type { EnemyDef } from '../core/types';
import type { WavePlan } from '../core/waves';
import { assetUrl, enemySheet, enemySheetUrl } from './assets';
import { iso, TW } from './iso';
import { Trails } from './oddfx';

const sheetKey = (id: string): string => `enemysheet_${id}`;
const FLY_HEIGHT = 26;
/** Budget for decoded RGBA textures. A regular sheet uses 16 MiB, a boss uses 64 MiB. */
const SHEET_BUDGET = 192 * 1024 * 1024;
function sheetBytes(key: string): number {
  const sh = enemySheet(key.slice('enemysheet_'.length));
  return sh ? sh.cell ** 2 * sh.dirs * (sh.walk + sh.attack) * 4 : 0;
}
/** Hovering enemies animate on the clock; the rest step in time with the ground they cover. */
const HOVERS = new Set(['cinder_wisp', 'hollow_choir', 'pale_ferryman']);

/** Width in map pixels of its still portrait. */
const stillWidth = (d: EnemyDef): number => d.size * 2 * TW * (d.boss ? 1.6 : 1.4);
/** Width in map pixels of an enemy's whole cell. */
function cellWidth(id: string): number {
  const d = enemyDef(id);
  const w = stillWidth(d);
  const sh = enemySheet(id);
  return sh ? w * sh.scale * (d.boss ? 1.55 : 1.9) : w;
}

/** Everyone a wave can bring: those in it, those they let out, and those who come out of them. */
function cast(plan: WavePlan | undefined): Set<string> {
  const all = new Set<string>();
  const add = (id: string): void => {
    if (all.has(id)) return;
    all.add(id);
    const d = enemyDef(id);
    if (d.spawn) add(d.spawn);
    const does = [...d.abilities, ...(d.phases ?? []).flatMap((p) => p.abilities)];
    if (does.includes('spillCorpses')) add('corpse');
    if (does.includes('summon')) add('hollow_choir');
    if (does.includes('summonMites')) add('sporecap_mite');
  };
  for (const g of plan?.groups ?? []) add(g.defId);
  return all;
}

/** Walk cycles per second at normal speed: small quick things scurry, big ones plod. */
const cadence = (speed: number): number => 0.7 + 0.55 * speed;

export class EnemySprites {
  private sprites = new Map<number, Phaser.GameObjects.Image>();
  /** Sprites of fallen enemies, fading out. */
  private dying = new Set<Phaser.GameObjects.Image>();
  private loading = new Set<string>();
  private trails: Trails;
  /** Who was got ready last. */
  private ready = '';

  constructor(private scene: Phaser.Scene, private world: Phaser.GameObjects.Container) {
    this.trails = new Trails(scene, world);
  }

  /** Start on another map without the old sprites. */
  enterFacility(plan: WavePlan | undefined): void {
    for (const s of [...this.sprites.values(), ...this.dying]) {
      this.scene.tweens.killTweensOf(s);
      s.destroy();
    }
    this.sprites.clear();
    this.dying.clear();
    this.trails.clear();
    this.ready = '';
    this.expect(plan);
  }

  /** The wave to get ready for: fetch the sheets of those who come in it, and free the oldest of those who don't. */
  expect(plan: WavePlan | undefined): void {
    if (!plan) return;
    // A story can change who comes, so the plan itself does not tell whether it is a new one.
    const who = plan.groups.map((g) => g.defId).join();
    if (who === this.ready) return;
    this.ready = who;
    const want = cast(plan);
    const shown = new Set([...this.sprites.values(), ...this.dying].map((s) => s.texture.key));
    const needed = new Set([...want].map(sheetKey));
    const sheets = new Set([...this.scene.textures.getTextureKeys(), ...this.loading, ...needed].filter((k) => k.startsWith('enemysheet_')));
    let bytes = 0;
    for (const key of sheets) bytes += sheetBytes(key);
    for (const key of sheets) {
      if (bytes <= SHEET_BUDGET) break;
      if (needed.has(key) || shown.has(key) || this.loading.has(key)) continue;
      this.scene.textures.remove(key);
      bytes -= sheetBytes(key);
    }
    for (const id of want) this.request(id);
  }

  /** Height of the figure above its ground point, in map pixels. */
  height(id: string): number {
    const sh = enemySheet(id);
    const d = enemyDef(id);
    return sh ? cellWidth(id) * sh.top : d.size * TW * 1.9 + (d.flying ? FLY_HEIGHT : 0);
  }

  /** Its sheet, and the still portrait that stands in for it until it is there. */
  private request(id: string): void {
    const sh = enemySheet(id);
    const still = `enemy_${id}`;
    const url = assetUrl(still);
    if (url.endsWith('.svg')) this.fetch(still, 'svg', (load) => load.svg(still, url, { width: 128, height: 128 }));
    else this.fetch(still, 'image', (load) => load.image(still, url));
    if (sh) this.fetch(sheetKey(id), 'spritesheet', (load) => load.spritesheet(sheetKey(id), enemySheetUrl(sh), { frameWidth: sh.cell, frameHeight: sh.cell }));
  }

  /** One picture, unless it is here or on its way. One that failed is asked for again after a while. */
  private fetch(key: string, type: string, add: (load: Phaser.Loader.LoaderPlugin) => void): void {
    if (this.loading.has(key) || this.scene.textures.exists(key)) return;
    this.loading.add(key);
    const load = this.scene.load;
    const failed = (file: Phaser.Loader.File): void => {
      if (file.key !== key) return;
      load.off('loaderror', failed);
      this.scene.time.delayedCall(5000, () => this.loading.delete(key));
    };
    load.on('loaderror', failed);
    load.once(`filecomplete-${type}-${key}`, () => {
      load.off('loaderror', failed);
      this.loading.delete(key);
    });
    add(load);
    if (!load.isLoading()) load.start();
  }

  sync(bt: Battle | undefined, fid: string): void {
    const seen = new Set<number>();
    for (const e of bt?.enemies ?? []) {
      if (!e.alive) continue;
      seen.add(e.id);
      this.draw(bt!, e, fid);
    }
    this.trails.draw(bt?.t ?? 0);
    for (const [id, s] of this.sprites) {
      if (seen.has(id)) continue;
      this.sprites.delete(id);
      this.trails.forget(id);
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
    if (!animated && !this.scene.textures.exists(`enemy_${e.defId}`)) return; // still on its way
    // Those who feed on the fallen grow, and those who dropped their armor are thinner without it
    const w = (animated ? cellWidth(e.defId) : stillWidth(def)) * (1 + 0.07 * (e.grown ?? 0)) * (e.molted ? 0.88 : 1);
    let s = this.sprites.get(e.id);
    if (!s) {
      s = this.scene.add.image(0, 0, animated ? key : `enemy_${e.defId}`);
      this.world.add(s);
      this.sprites.set(e.id, s);
    } else if (animated && s.texture.key !== key) s.setTexture(key, 0);
    s.setOrigin(0.5, animated ? sh.originY : 0.9).setDisplaySize(w, w);

    const stunned = e.stunUntil > bt.t;
    let lift = 0;
    if (animated) {
      if (!stunned && !lying(bt, e)) s.setFrame(this.frame(bt, e, sh, fid));
    } else {
      const now = this.scene.time.now;
      lift = def.flying ? FLY_HEIGHT - Math.sin(now / 180 + e.id) * 4 : Math.abs(Math.sin(now / 140 + e.id)) * 2;
    }
    const p = iso(e.x, e.y);
    const hop = ((e.hopUntil ?? 0) - bt.t) / 0.45; // over a wall
    if (hop > 0) lift += Math.sin(Math.min(1, hop) * Math.PI) * 34;
    const down = lying(bt, e); // about to get up again
    if (down) s.scaleY *= 0.35;
    s.setPosition(p.x, p.y - lift);
    s.setDepth(p.y + (def.flying ? 3000 : 0));
    s.setAlpha(down ? 0.8 : e.burrowUntil > bt.t ? 0.25 : e.veil ? 0.55 : 1);
    const rushing = (e.dashUntil ?? 0) > bt.t || (e.surgeUntil ?? 0) > bt.t;
    if ((def.trail || rushing) && e.burrowUntil <= bt.t) this.trails.shed(e, def, bt.t, this.height(e.defId), rushing ? 2.5 : 1);
    const angry = def.abilities.includes('enrage') && e.hp < e.maxHp * oddNum(def, 'rageAt');
    if (stunned) s.setTint(0x99aacc);
    else if (e.burnUntil > bt.t) s.setTint(0xffb080);
    else if (e.slowUntil > bt.t && e.slow > 0) s.setTint(0xb8e0ff);
    else if (e.rotUntil > bt.t) s.setTint(0xb0c080);
    else if (angry) s.setTint(0xff8f80);
    else if (e.risen) s.setTint(0xb4d6cc);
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
    else if (def.flying || def.hover || HOVERS.has(e.defId)) col = loop(bt.t * (def.flying ? 2 : 1.1) + own, sh.walk);
    else col = loop((e.s * cadence(def.speed)) / def.speed + own, sh.walk);
    return row * (sh.walk + sh.attack) + col;
  }
}

// What buildings send down the road or into the air: boulders, barrels, clockwork rams, wasps, pigeons and hounds.
// One small sheet rendered by art/machines/movers.py, fetched when a town has a building that needs it.
import Phaser from 'phaser';
import type { Battle, BEnemy } from '../core/battle/model';
import { facilityDef } from '../core/content';
import { dirAt, pathOf, pointAt } from '../core/path';
import { facing, TAU } from './aim';
import { iso } from './iso';

const KEY = 'movers';
const CELL = 96;
const DIRS = 8;
/** Drawn at 104 pixels a tile, its ground point 60 pixels down. */
const SCALE = (32 * Math.SQRT2) / 104;
/** First row and number of rows of each thing. */
const ROWS = { boulder: [0, 4], barrel: [4, 4], ram: [8, 1], wasp: [9, 2], pigeon: [11, 2], hound: [13, 2] } as const;
export type Mover = keyof typeof ROWS;

const ROLLS: Record<string, Mover> = { boulder_chute: 'boulder', barrel_rack: 'barrel', clockwork_ram: 'ram' };
const SENDS: Record<string, Mover> = { wasp_hive: 'wasp', bomb_dovecote: 'pigeon', clockwork_kennel: 'hound' };
/** What a building of the swarm kind sends out. */
export const sentBy = (machine: string): Mover => SENDS[machine] ?? 'wasp';

export const moversReady = (scene: Phaser.Scene): boolean => scene.textures.exists(KEY);

/** Show `kind` heading along the map angle `a`; `step` counts its frames. */
export function poseMover(img: Phaser.GameObjects.Image, kind: Mover, a: number, step: number): void {
  const [row, n] = ROWS[kind];
  img.setFrame((row + (Math.floor(step) % n)) * DIRS + facing(a, DIRS));
}

export function addMover(scene: Phaser.Scene, world: Phaser.GameObjects.Container, size = 1): Phaser.GameObjects.Image {
  const img = scene.add.image(0, 0, KEY, 0).setOrigin(0.5, 60 / CELL).setScale(SCALE * size);
  world.add(img);
  return img;
}

/** Keeps the things that roll, and the swarms that sit on enemies, in step with the battle. */
export class Movers {
  private pool: Phaser.GameObjects.Image[] = [];
  private asked = -Infinity;

  constructor(private scene: Phaser.Scene, private world: Phaser.GameObjects.Container) {}

  /** Fetch the sheet if one of these machines needs it. Asks again after a while if that failed. */
  want(ids: string[]): void {
    const now = this.scene.time.now;
    if (moversReady(this.scene) || now < this.asked + 6000 || !ids.some((id) => ROLLS[id] || SENDS[id])) return;
    this.asked = now;
    this.scene.load.spritesheet(KEY, 'assets/movers.webp', { frameWidth: CELL, frameHeight: CELL });
    if (!this.scene.load.isLoading()) this.scene.load.start();
  }

  sync(bt: Battle | undefined, fid: string): void {
    let n = 0;
    if (bt && (bt.rollers.length || bt.enemies.some((e) => e.alive && e.stingUntil > bt.t))) {
      this.want(bt.machines.map((m) => m.defId));
      if (moversReady(this.scene)) {
        const next = (): Phaser.GameObjects.Image => (this.pool[n++] ??= addMover(this.scene, this.world)).setVisible(true);
        const path = pathOf(facilityDef(fid).map);
        for (const r of bt.rollers) {
          const s = Math.max(0, r.s);
          const at = pointAt(path, s);
          const d = dirAt(path, s);
          const p = iso(at.x, at.y);
          const img = next().setPosition(p.x, p.y).setDepth(p.y + 2).setScale(SCALE * (r.defId === 'barrel_rack' ? 1 : 1.15));
          const kind = ROLLS[r.defId] ?? 'boulder';
          // Against the attackers; the lower s, the further it has rolled
          poseMover(img, kind, Math.atan2(-d.y, -d.x), 1000 - (r.s / (TAU * 0.18)) * 4);
        }
        for (const e of bt.enemies) if (e.alive && e.stingUntil > bt.t) this.wasps(bt, e, next);
      }
    }
    for (; n < this.pool.length; n++) this.pool[n].setVisible(false);
  }

  /** Two wasps circling the enemy they sting. */
  private wasps(bt: Battle, e: BEnemy, next: () => Phaser.GameObjects.Image): void {
    const p = iso(e.x, e.y);
    for (const k of [0, 0.5]) {
      const a = (bt.t * 1.1 + k + e.id * 0.17) * TAU;
      const q = iso(Math.cos(a) * 0.38, Math.sin(a) * 0.38);
      const img = next().setScale(SCALE * 0.75);
      img.setPosition(p.x + q.x, p.y + q.y - 22 - 6 * Math.sin(a * 1.7)).setDepth(p.y + q.y + 3);
      poseMover(img, 'wasp', a + Math.PI / 2, bt.t * 24 + k);
    }
  }
}

import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { createBattle, stepBattle } from '../src/core/battle';
import { aimTarget } from '../src/core/battle/machines';
import type { BEnemy, Fx } from '../src/core/battle/model';
import { spawnEnemy } from '../src/core/battle/setup';
import { content, facilityDef, machineDef } from '../src/core/content';
import { dirAt, distToPath, pathOf, pointAt } from '../src/core/path';
import { makeRng } from '../src/core/rng';
import type { Machine, MachineDef } from '../src/core/types';
import { planWave } from '../src/core/waves';
import { facing, recoil, restAngle, sheetColumn, turnToward } from '../src/render/aim';
import type { MachineSheet } from '../src/render/assets';
import { canvasSize, density } from '../src/render/density';

const START = 'drowned_harbor';
const TAU = Math.PI * 2;
const path = pathOf(facilityDef(START).map);

/** One machine beside the road, or on it (with a gatling next to it for mirrors to copy), in a battle with no enemies yet. */
function battleWith(id: string) {
  const s = path.length / 2;
  const p = pointAt(path, s);
  const d = dirAt(path, s);
  const off = machineDef(id).placement === 'on' ? 0 : 1.5;
  const at = (uid: number, defId: string, along: number): Machine => ({
    uid, defId, items: {}, hp: machineDef(defId).hp, pathS: s, kills: 0, wavesFought: 0,
    pos: { x: p.x - d.y * off + d.x * along, y: p.y + d.x * off + d.y * along },
  });
  const machines = [at(1, id, 0)];
  if (machineDef(id).behavior === 'mirror') machines.push(at(2, 'gatling', 1));
  const rng = makeRng(1);
  const bt = createBattle(rng, START, 15, planWave(rng, START, 15), machines, { recordFx: true });
  bt.spawns.length = 0;
  const add = (defId: string, ahead: number): BEnemy => {
    const e = spawnEnemy(bt, rng, defId, s - ahead, false);
    e.hp = e.maxHp = 1e6;
    return e;
  };
  return { bt, rng, bm: bt.machines[0], add };
}

describe('turning', () => {
  it('picks the nearest facing', () => {
    expect(facing(0, 32)).toBe(0);
    expect(facing(-0.01, 32)).toBe(0);
    expect(facing(TAU - 0.01, 32)).toBe(0);
    expect(facing(TAU / 4, 32)).toBe(8);
    expect(facing(-TAU / 4, 32)).toBe(24);
    expect(facing(5, 1)).toBe(0);
  });

  it('turns the shorter way and stops on the target', () => {
    let a = 0.2;
    for (let i = 0; i < 60; i++) {
      const b = turnToward(a, TAU - 0.4, 9, 1 / 60);
      expect(b).toBeLessThanOrEqual(a);
      expect(b).toBeGreaterThanOrEqual(-0.4 - 1e-9);
      a = b;
    }
    expect(a).toBeCloseTo(-0.4);
  });

  it('stands still while the game is paused', () => {
    expect(turnToward(1, 3, 9, 0)).toBe(1);
  });
});

describe('firing pictures', () => {
  const gun = { idle: 2, idleTime: 1, fire: [0, 0.05, 0.12], end: 0.3, loop: false };
  it('plays once after a shot, then idles', () => {
    expect([0, 0.04, 0.05, 0.2, 0.29].map((t) => sheetColumn(gun, t, 0))).toEqual([2, 2, 3, 4, 4]);
    expect(sheetColumn(gun, 0.3, 0.2)).toBe(0);
    expect(sheetColumn(gun, 9, 0.7)).toBe(1);
  });
  it('keeps cycling on a fast gun until it stops shooting', () => {
    const fast = { idle: 1, idleTime: 0, fire: [0, 0.05], end: 0.1, loop: true };
    expect([0.01, 0.06, 0.11, 0.16].map((clock) => sheetColumn(fast, 0.1, clock))).toEqual([1, 2, 1, 2]);
    expect(sheetColumn(fast, 1, 0.06)).toBe(0);
  });
});

describe('where a waiting machine looks', () => {
  it('faces road within its reach', () => {
    for (const id of ['cannon', 'mortar', 'sniper', 'gatling']) {
      const { bm } = battleWith(id);
      const a = restAngle(START, id, bm.x, bm.y);
      let closest = Infinity;
      for (let r = 0.3; r <= machineDef(id).range + 0.5; r += 0.1) closest = Math.min(closest, distToPath(path, bm.x + r * Math.cos(a), bm.y + r * Math.sin(a)));
      expect(closest, id).toBeLessThan(0.3);
    }
  });
});

describe('what a machine aims at', () => {
  it('follows the enemy it would shoot, or else the nearest it could', () => {
    const { bt, bm, add } = battleWith('cannon');
    expect(aimTarget(bt, bm)).toBeNull();
    const gull = add('ticking_gull', 0); // a cannon cannot hit flyers
    expect(gull.flying).toBe(true);
    expect(aimTarget(bt, bm)).toBeNull();
    const far = add('orc_raider', 14);
    expect(Math.hypot(far.x - bm.x, far.y - bm.y)).toBeGreaterThan(bm.st.range + 0.2);
    expect(aimTarget(bt, bm)).toBe(far);
    const near = add('orc_raider', 0);
    expect(aimTarget(bt, bm)).toBe(near);
  });

  it('changes nothing in the battle', () => {
    for (const id of ['cannon', 'sniper', 'mirror', 'catapult', 'magnet']) {
      const { bt, bm, add } = battleWith(id);
      add('orc_raider', 0);
      add('orc_shield', 1);
      const before = JSON.stringify(bt);
      aimTarget(bt, bm);
      expect(JSON.stringify(bt), id).toBe(before);
    }
  });
});

describe('shots on screen', () => {
  it('every machine that acts counts its shots and says who fired', () => {
    for (const d of content.machines) {
      // Tolls only collect and menders wait for something to mend: tests/plans.test.ts has those
      if (['barricade', 'toll', 'mender'].includes(d.behavior)) continue;
      const { bt, rng, bm, add } = battleWith(d.id);
      bm.hp = bm.maxHp = 1e6;
      bm.cooldown = 0;
      for (const ahead of [1.2, 3]) {
        add('orc_raider', ahead);
        add('ticking_gull', ahead);
      }
      const mine: Fx[] = [];
      for (let i = 0; i < 400 && (bm.shots === 0 || i < 40); i++) {
        stepBattle(bt, rng);
        mine.push(...bt.fx.splice(0).filter((f) => (f.k === 'shot' || f.k === 'chain') && f.from === bm.uid));
      }
      expect(bm.shots, d.id).toBeGreaterThan(0);
      if (['projectile', 'chain', 'tar', 'rot', 'mirror', 'magnet'].includes(d.behavior)) expect(mine.length, d.id).toBeGreaterThan(0);
      for (const f of mine) if (f.k === 'shot' && f.to >= 0) expect(bt.enemies.find((e) => e.id === f.to)?.defId, d.id).toBe(f.toDef);
    }
  });
});

describe('machine art', () => {
  /** Rings, breathes gas or lets something loose: these have no side to turn to anyone. */
  const actsAllAround = (d: MachineDef) => ['pulse', 'bell', 'fear', 'cloud', 'swarm'].includes(d.behavior) || !!d.params?.all || (d.params?.arc ?? 0) > 6;
  const sheets = JSON.parse(readFileSync('public/assets/machines.json', 'utf8')) as Record<string, MachineSheet>;
  const art = (JSON.parse(readFileSync('public/assets/manifest.json', 'utf8')) as { final: Record<string, string> }).final;
  it('has a whole sheet and a portrait for every machine', () => {
    for (const d of content.machines) {
      const s = sheets[d.id];
      expect(s, d.id).toBeDefined();
      expect(existsSync(`public/assets/${s.file}`), s.file).toBe(true);
      expect(existsSync(`public/assets/${art[`machine_${d.id}`]}`), `portrait of ${d.id}`).toBe(true);
      expect([6, 24], d.id).toContain(s.base.length);
      if (s.frames.length) expect(s.frames.length, d.id).toBe(6 * s.dirs * (s.idle + s.fire.length));
      // A shot shows as pictures of its own, or as recoil with a flash
      if (!['barricade', 'toll'].includes(d.behavior) && !(s.kick?.[2] && s.flash?.[0])) expect(s.fire.length, d.id).toBeGreaterThan(0);
      if (s.kick?.[2]) expect(s.muzzles.length, d.id).toBeGreaterThan(0);
      if (d.damage > 0 && d.placement === 'off' && !actsAllAround(d)) expect(s.dirs, d.id).toBeGreaterThanOrEqual(16);
    }
  });
});

describe('recoil', () => {
  it('jolts at once and eases back to rest', () => {
    expect(recoil(0, 0.3)).toBe(1);
    let last = 1;
    for (let t = 0.02; t < 0.3; t += 0.02) {
      expect(recoil(t, 0.3)).toBeLessThan(last);
      last = recoil(t, 0.3);
    }
    expect(recoil(0.3, 0.3)).toBe(0);
    expect(recoil(99, 0.3)).toBe(0);
    expect(recoil(0, 0)).toBe(0);
  });
});

describe('canvas size', () => {
  it('draws one canvas pixel for each pixel of the screen', () => {
    expect(canvasSize(800, 600, 1)).toEqual({ width: 800, height: 600, zoom: 1 });
    expect(canvasSize(400, 380, 2)).toEqual({ width: 800, height: 760, zoom: 0.5 });
  });

  it('stays within what phones and large screens draw quickly', () => {
    expect(density(412, 385, 3.5)).toBe(2.5);
    const big = canvasSize(3840, 2160, 2);
    expect(big.width).toBe(3840);
    expect(density(1920, 1080, 2)).toBeLessThan(1.6);
    expect(density(1000, 700, 0.8)).toBe(1);
  });
});

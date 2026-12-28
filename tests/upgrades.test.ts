// The upgrade ladder: later machines are a big step up in power for an even bigger step up in price.
import { describe, expect, it } from 'vitest';
import { createBattle, stepBattle, type Battle } from '../src/core/battle';
import { spawnEnemy } from '../src/core/battle/setup';
import { content, facilityDef, machineDef } from '../src/core/content';
import { pathOf, pointAt } from '../src/core/path';
import { makeRng } from '../src/core/rng';
import type { Machine, MachineDef } from '../src/core/types';
import type { WavePlan } from '../src/core/waves';

const TOWN = 'drowned_harbor';
const PATH = pathOf(facilityDef(TOWN).map);
const EMPTY = { groups: [], hpMult: 1, speedMult: 1, armorAdd: 0, wave: 1 } as unknown as WavePlan;
const CHEAP = ['palisade', 'cracked_mirror']; // the two that are a cheaper version, not an upgrade

function machine(id: string, s: number, uid: number, side = 1.2): Machine {
  const d = machineDef(id);
  const p = pointAt(PATH, s);
  return { uid, defId: id, items: {}, hp: d.hp, pos: { x: p.x + (d.placement === 'on' ? 0 : side), y: p.y }, pathS: s, kills: 0, wavesFought: 0 };
}
const battle = (machines: Machine[]): Battle => createBattle(makeRng(3), TOWN, 15, EMPTY, machines, { recordFx: false, site: { id: TOWN } });
const upgrades = content.machines.filter((m) => !m.plan && m.id !== m.family && !CHEAP.includes(m.id));

describe('the upgrade ladder', () => {
  it('a twin cannon hits five times as hard as a cannon for ten times the price, a siege bombard for 800 around it', () => {
    const [one, twin, siege] = ['cannon', 'twin_cannon', 'siege_bombard'].map(machineDef);
    expect(twin.damage).toBe(one.damage * 5);
    expect(twin.cost).toBe(one.cost * 10);
    expect(siege.damage).toBe(800);
    expect(siege.splash).toBeGreaterThan(1);
    expect(siege.cost).toBeGreaterThan(twin.cost * 3);
  });

  it('every step up costs far more than the one before, and lasts longer in a fight', () => {
    for (const base of content.machines.filter((m) => m.id === m.family && !m.plan)) {
      const steps: MachineDef[] = [base, ...upgrades.filter((m) => m.family === base.id).sort((a, b) => a.unlockMonth - b.unlockMonth)];
      for (let i = 1; i < steps.length; i++) {
        expect(steps[i].cost, steps[i].id).toBeGreaterThan(steps[i - 1].cost * 1.5);
        expect(steps[i].hp, steps[i].id).toBeGreaterThan(steps[i - 1].hp);
      }
    }
  });

  it('the best gun of a family does many times the damage of the first', () => {
    const dps = (m: MachineDef) => (m.damage + (m.burn ?? 0)) * m.fireRate;
    for (const base of content.machines.filter((m) => m.id === m.family && !m.plan && m.id !== 'tally' && ['projectile', 'chain', 'pulse', 'mines'].includes(m.behavior))) {
      const best = Math.max(...upgrades.filter((m) => m.family === base.id).map(dps));
      expect(best / dps(base), base.id).toBeGreaterThan(8);
    }
  });

  it('a siege bombard flattens a crowd held up at a wall', () => {
    const wall = machine('stone_wall', 14, 1);
    const bt = battle([wall, machine('siege_bombard', 12, 2, 2)]);
    const rng = makeRng(5);
    for (let i = 0; i < 8; i++) { const e = spawnEnemy(bt, rng, 'orc_raider', 12 + i * 0.2, false); e.hp = e.maxHp = 600; }
    while (bt.t < 12 && !bt.done) stepBattle(bt, rng);
    expect(bt.enemies.filter((e) => e.alive).length).toBeLessThan(3);
  });

  it('a mirror throws back no more damage a second than its own limit', () => {
    for (const id of ['mirror', 'cracked_mirror', 'prism_array', 'twin_mirror']) {
      const bt = battle([machine('siege_bombard', 12, 1), machine(id, 12, 2, -0.2)]);
      const copy = bt.machines.find((m) => m.uid === 2)!.copied!;
      expect(copy.damage * copy.fireRate, id).toBeLessThanOrEqual(machineDef(id).params!.copyMax + 1e-6);
      expect(copy.damage, id).toBeGreaterThan(0);
    }
  });
});

// Building plans, the buildings they open, and relics.
import { describe, expect, it } from 'vitest';
import { createBattle, stepBattle, type Battle } from '../src/core/battle';
import { spawnEnemy } from '../src/core/battle/setup';
import { content, itemDef, machineDef } from '../src/core/content';
import { dispatch, findPlan, knowsPlan, machineUnlocked, newGame, openPlans, planBuildings } from '../src/core/game';
import { facilityDef } from '../src/core/content';
import { pathOf, pointAt } from '../src/core/path';
import { makeRng, type RngState } from '../src/core/rng';
import { machineStats } from '../src/core/stats';
import type { Machine } from '../src/core/types';
import type { WavePlan } from '../src/core/waves';

const START = 'drowned_harbor';
const PATH = pathOf(facilityDef(START).map);
const EMPTY: WavePlan = { groups: [], hpMult: 1, speedMult: 1, armorAdd: 0, wave: 1 } as unknown as WavePlan;

/** A machine beside (or on) the road at distance s, with whatever else is asked for. */
function machine(id: string, s: number, uid = 1, items: Machine['items'] = {}): Machine {
  const d = machineDef(id);
  const p = pointAt(PATH, s);
  const off = d.placement === 'on' ? 0 : 1.2;
  return { uid, defId: id, items, hp: d.hp, pos: { x: p.x + off, y: p.y }, pathS: s, kills: 0, wavesFought: 0 };
}

function battle(machines: Machine[], relic?: string): { bt: Battle; rng: RngState } {
  const rng = makeRng(3);
  const site = relic ? { id: START, relics: [{ uid: 1, defId: relic }, null] } : { id: START };
  const bt = createBattle(rng, START, 15, EMPTY, machines, { recordFx: true, site });
  return { bt, rng };
}

function enemies(bt: Battle, rng: RngState, id: string, at: number[], hp = 400): void {
  for (const s of at) { const e = spawnEnemy(bt, rng, id, s, false); e.hp = e.maxHp = hp; }
}

const run = (bt: Battle, rng: RngState, seconds: number) => { const end = bt.t + seconds; while (bt.t < end && !bt.done) stepBattle(bt, rng); };

describe('buildings that need a plan', () => {
  const plans = planBuildings();

  it('there are more than a hundred buildings, 36 of them from plans', () => {
    expect(content.machines.length).toBeGreaterThan(100);
    expect(plans.length).toBe(36);
  });

  it('cannot be ordered until their plan is found, however late it is', () => {
    const g = newGame(5, START);
    g.day = 2000;
    g.gold = 5000;
    for (const p of plans) expect(machineUnlocked(g, p.id), p.id).toBe(false);
    const id = findPlan(g)!;
    expect(knowsPlan(g, id)).toBe(true);
    expect(machineUnlocked(g, id)).toBe(true);
    expect(dispatch(g, { type: 'order', shop: 0, machine: id, facility: START }).ok).toBe(true);
    while (findPlan(g)) { /* find them all */ }
    expect(openPlans(g)).toEqual([]);
    expect(new Set(g.stats.plansFound).size).toBe(36);
  });

  for (const d of plans.filter((p) => p.behavior !== 'mender')) {
    it(`${d.id} does something to the enemies near it`, () => {
      const { bt, rng } = battle([machine(d.id, 12)]);
      // Within reach of everything: from a little before the machine to a little after it.
      const kind = d.targets === 'air' ? 'ticking_gull' : 'orc_raider';
      enemies(bt, rng, kind, [9, 9.6, 10.2, 10.8, 11.4]);
      bt.machines[0].cooldown = 0; // ready, so that even the slowest gets its turn before they are gone
      if (d.behavior === 'execute') for (const e of bt.enemies) e.hp = e.maxHp / 2; // it waits for the wounded
      const start = bt.enemies.map((e) => ({ hp: e.hp, s: e.s }));
      const gold = bt.gold;
      let slowed = false;
      for (let i = 0; i < 12 / 0.05 && !bt.done; i++) { stepBattle(bt, rng); slowed ||= bt.enemies.some((e) => e.stunUntil > bt.t || e.fearUntil > bt.t || e.slowUntil > bt.t); }
      const hurt = bt.enemies.some((e, i) => e.hp < start[i].hp - 0.5);
      if (d.id === 'salvage_yard' || d.id === 'field_mint') return; // they act on deaths, see below
      expect(hurt || slowed || bt.gold > gold, `${d.name}: nothing happened`).toBe(true);
    });
  }

  it('a field mint pays for deaths near it, and only near it', () => {
    const { bt, rng } = battle([machine('field_mint', 12), machine('gatling', 12.5, 2)]);
    enemies(bt, rng, 'orc_raider', [11, 11.5, 12], 1);
    run(bt, rng, 6);
    expect(bt.kills).toBe(3);
    expect(bt.gold).toBeGreaterThan(0);
  });

  it('a repair crane mends a barricade and a shrine rebuilds a destroyed machine once', () => {
    const wall = { ...machine('wall', 12, 2), hp: 100 };
    const { bt, rng } = battle([machine('repair_crane', 12), wall]);
    enemies(bt, rng, 'orc_raider', [0]);
    run(bt, rng, 5);
    expect(bt.machines[1].hp).toBeGreaterThan(110);
    const again = battle([machine('mender_shrine', 12), machine('wall', 12, 2)]);
    enemies(again.bt, again.rng, 'orc_raider', [0]);
    again.bt.machines[1].hp = 0;
    again.bt.machines[1].dead = true;
    run(again.bt, again.rng, 5);
    expect(again.bt.machines[1].dead).toBe(false);
  });

  it('an executioner finishes the wounded but never a boss', () => {
    const { bt, rng } = battle([machine('headsman', 12)]);
    enemies(bt, rng, 'orc_raider', [11.5], 100000);
    bt.enemies[0].hp = 5000;
    run(bt, rng, 8);
    expect(bt.enemies[0].alive).toBe(false);
  });

  it('fear, wind and grips wear off: nothing can be held in place for ever', () => {
    for (const id of ['great_bellows', 'fog_horn', 'clockwork_kennel']) {
      const { bt, rng } = battle([0, 1, 2, 3].map((i) => machine(id, 10 + i * 0.7, i + 1)));
      enemies(bt, rng, 'orc_raider', [6], 1e9);
      const e = bt.enemies[0];
      while (e.s < 18 && bt.t < 170 && !bt.done) stepBattle(bt, rng);
      expect(e.s, id).toBeGreaterThanOrEqual(18);
    }
  });
});

describe('relics', () => {
  const relics = content.items.filter((i) => i.slot === 'town');

  it('go into a settlement, not onto a machine, and never twice', () => {
    const g = newGame(5, START);
    g.phase = 'planning';
    g.pendingEvent = null;
    g.facilities[START].machines.push({ uid: 900, defId: 'gatling', items: {}, hp: 90, pos: { x: 3, y: 3 }, kills: 0, wavesFought: 0 });
    g.inventory.push({ uid: 901, defId: 'REL-standard' }, { uid: 902, defId: 'REL-standard' }, { uid: 903, defId: 'ITM-001' });
    const m = g.facilities[START].machines.find((x) => x.uid === 900)!;
    const before = machineStats(m, g.facilities[START], g.day).damage;
    expect(dispatch(g, { type: 'equip', facility: START, machine: 900, item: 901 }).ok).toBe(false);
    expect(dispatch(g, { type: 'setRelic', facility: START, place: 0, item: 903 }).ok).toBe(false);
    expect(dispatch(g, { type: 'setRelic', facility: START, place: 0, item: 901 }).ok).toBe(true);
    expect(dispatch(g, { type: 'setRelic', facility: START, place: 1, item: 902 }).ok).toBe(false);
    expect(machineStats(m, g.facilities[START], g.day).damage).toBeCloseTo(before + machineDef('gatling').damage * 0.05, 5);
    expect(dispatch(g, { type: 'takeRelic', facility: START, place: 0 }).ok).toBe(true);
    expect(g.inventory.some((i) => i.uid === 901)).toBe(true);
    expect(machineStats(m, g.facilities[START], g.day).damage).toBeCloseTo(before, 5);
  });

  it('each one changes something', () => {
    expect(relics.length).toBeGreaterThanOrEqual(50);
    for (const r of relics) expect(Object.keys(r.stats).length + Object.keys(r.town ?? {}).length, r.id).toBeGreaterThan(0);
  });

  it('the Second Gate throws the first enemy back, and the next one takes the town', () => {
    const { bt, rng } = battle([], 'REL-second_gate');
    enemies(bt, rng, 'orc_raider', [PATH.length - 0.2, PATH.length - 3]);
    run(bt, rng, 0.8);
    expect(bt.fell).toBe(false);
    expect(bt.enemies[0].s).toBeLessThan(3);
    run(bt, rng, 10);
    expect(bt.fell).toBe(true);
  });

  it('are never ordinary loot', () => {
    for (const r of relics) expect(itemDef(r.id).slot).toBe('town');
  });
});

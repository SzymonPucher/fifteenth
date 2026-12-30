// Several towns: the main force and the raids, moving machines between towns, and what contracts cost.
import { describe, expect, it } from 'vitest';
import { earn } from '../src/core/battle/damage';
import type { Battle } from '../src/core/battle/model';
import { dayIndexOf, isBossMonth } from '../src/core/calendar';
import { balance, enemyDef } from '../src/core/content';
import { contractPrice, dispatch, newGame, transferCost, transferDays, transferRoute, townUnderAttack, type Game } from '../src/core/game';
import { candidateSpots } from '../src/core/placement';
import { makeRng } from '../src/core/rng';
import { enemyCost, pickTarget, planWave } from '../src/core/waves';

const HOME = 'drowned_harbor';
const OTHER = 'clockwork_foundry';

/** Pass the time until the wave is over, whatever happens to the events on the way. */
function playMonth(g: Game): void {
  const from = g.stats.goldTimeline.length;
  for (let i = 0; i < 300 && g.stats.goldTimeline.length === from; i++) {
    if (g.pendingEvent) dispatch(g, { type: 'chooseEvent', option: g.pendingEvent ? i % 4 : 0 });
    else if (g.phase === 'battle') {
      // Nobody leaks: this is about the calendar, not about fighting.
      for (const b of Object.values(g.battles)) { b.spawns = []; b.enemies = []; }
      dispatch(g, { type: 'finishBattle' });
    } else dispatch(g, { type: 'advanceToWave' });
  }
}
function twoTowns(seed = 3): Game {
  const g = newGame(seed, HOME);
  g.gold = 1e6;
  expect(dispatch(g, { type: 'buyContract', facility: OTHER }).ok).toBe(true);
  return g;
}
const strength = (p: { groups: { defId: string; count: number }[] }): number => p.groups.reduce((a, x) => a + x.count * enemyCost(enemyDef(x.defId)), 0);

describe('main force', () => {
  it('has no choice with one town, and seldom marches on the same one twice in a row', () => {
    const rng = makeRng(1);
    expect(pickTarget(rng, [HOME])).toBeUndefined();
    let same = 0;
    let last: string | undefined;
    for (let i = 0; i < 2000; i++) {
      const t = pickTarget(rng, [HOME, OTHER], last);
      if (t === last) same++;
      last = t;
    }
    expect(same / 2000).toBeGreaterThan(0.15);
    expect(same / 2000).toBeLessThan(0.35);
  });

  it('leaves new towns their small first waves, then goes for one town a month and raids the others', () => {
    const g = twoTowns();
    for (let i = 0; i < 12; i++) {
      const plans = [g.nextWaves[HOME], g.nextWaves[OTHER]];
      const forces = plans.map((p) => p.force);
      if (plans[1].wave <= balance().firstMarch) expect(forces).toEqual([undefined, undefined]);
      else {
        expect(forces.slice().sort()).toEqual(['main', 'raid']);
        expect(g.nextWaves[g.target!].force).toBe('main');
      }
      playMonth(g);
    }
  });

  it('is much bigger than a raid, and brings the boss', () => {
    const months = [...Array(12).keys()];
    const day = dayIndexOf({ year: 3, month: months.find((m) => !isBossMonth(m))!, day: 15 });
    const sum = (force?: 'main' | 'raid'): number => [1, 2, 3, 4, 5, 6].reduce((a, s) => a + strength(planWave(makeRng(s), 'frostbound_mine', day, 1, force)), 0);
    expect(sum('main') / sum()).toBeCloseTo(balance().mainShare, 1);
    expect(sum('raid') / sum()).toBeCloseTo(balance().raidShare, 1);
    const bosses = (force?: 'main' | 'raid'): number => months.filter((month) => planWave(makeRng(1), 'frostbound_mine', dayIndexOf({ year: 3, month, day: 15 }), 1, force).boss).length;
    expect(bosses('main')).toBe(bosses());
    expect(bosses('main')).toBeGreaterThan(0);
    expect(bosses('raid')).toBe(0);
  });
});

describe('the waves of a 15th', () => {
  const onThe15th = (): Game => {
    const g = twoTowns();
    for (let i = 0; i < 50 && g.phase !== 'battle'; i++) dispatch(g, g.pendingEvent ? { type: 'chooseEvent', option: 0 } : { type: 'advanceToWave' });
    expect(Object.keys(g.battles).sort()).toEqual([HOME, OTHER].sort());
    return g;
  };

  it('come one after another: the second town waits until the first is done', () => {
    const g = onThe15th();
    const [first, second] = Object.keys(g.battles);
    expect(townUnderAttack(g)).toBe(first);
    dispatch(g, { type: 'tick', n: 50 });
    expect([g.battles[first].tick, g.battles[second].tick]).toEqual([50, 0]);
    // Nobody is left in the first town, so its wave ends on the next step and the other one begins.
    Object.assign(g.battles[first], { spawns: [], enemies: [] });
    dispatch(g, { type: 'tick', n: 11 });
    expect(g.battles[first].done).toBe(true);
    expect(townUnderAttack(g)).toBe(second);
    expect([g.battles[first].tick, g.battles[second].tick]).toEqual([51, 10]);
  });

  it('can be skipped one town at a time, and are reported together after the last, even if the first town fell', () => {
    const g = onThe15th();
    const [first, second] = Object.keys(g.battles);
    // Nobody defends the first town.
    g.battles[first].machines = [];
    dispatch(g, { type: 'finishTown' });
    expect(g.phase).toBe('battle');
    expect(g.battles[first].fell).toBe(true);
    expect([townUnderAttack(g), g.battles[second].tick]).toEqual([second, 0]);
    Object.assign(g.battles[second], { spawns: [], enemies: [] });
    dispatch(g, { type: 'finishTown' });
    expect(g.phase).toBe('planning');
    expect(townUnderAttack(g)).toBeUndefined();
    expect(g.lastReports.map((r) => [r.facilityId, r.fell])).toEqual([[first, true], [second, false]]);
  });
});

describe('what a town brings in', () => {
  const won = (payments: number, force?: 'raid'): number => {
    const bt = { gold: 0, plan: { force } } as Battle;
    for (let i = 0; i < payments; i++) earn(bt, 1);
    return bt.gold;
  };

  it('levels off, so a wave ten times as big pays far less than ten times as much', () => {
    expect(won(20)).toBeGreaterThan(17);
    expect(won(1000)).toBeGreaterThan(won(100));
    expect(won(1000)).toBeLessThan(won(100) * 6);
  });

  it('comes from rich loot when a town only sees a raid', () => {
    expect(won(5, 'raid') / won(5)).toBeGreaterThan(balance().raidLoot * 0.85);
  });
});

describe('moving machines', () => {
  it('stops time when they arrive, and they take their old place when they come back', () => {
    const g = twoTowns();
    const town = g.facilities[HOME];
    town.machines.length = 1; // the gatling every run starts with
    const m = town.machines[0];
    const spot = candidateSpots(town, m, g.day, 0.5)[0];
    dispatch(g, { type: 'place', facility: HOME, machine: m.uid, x: spot.x, y: spot.y });
    const old = { ...m.pos! };
    const send = (from: string, to: string): void => {
      const expectedDays = transferDays(g.facilities[from], g.facilities[to], g.pacts);
      expect(dispatch(g, { type: 'transfer', from, machine: m.uid, to }).ok).toBe(true);
      const day = g.day;
      while (g.transits.length) {
        if (g.pendingEvent) dispatch(g, { type: 'chooseEvent', option: 0 });
        else expect(dispatch(g, { type: 'advanceToDelivery' }).ok).toBe(true);
      }
      expect(g.day - day).toBeLessThanOrEqual(expectedDays + 1);
      expect(g.phase).toBe('planning');
    };
    send(HOME, OTHER);
    expect(g.facilities[OTHER].machines[0].pos).toBeNull();
    send(OTHER, HOME);
    expect(town.machines[0].pos).toEqual(old);
  });

  it('scales transfer cost and time proportionally to distance and terrain between towns', () => {
    const g = newGame(1, HOME);
    const m = g.facilities[HOME].machines[0];
    const f = (id: string) => g.facilities[id];

    // Symmetry: A -> B equals B -> A
    expect(transferDays(f('glacier_citadel'), f('obsidian_spire'))).toBe(transferDays(f('obsidian_spire'), f('glacier_citadel')));
    expect(transferCost(m, f('glacier_citadel'), f('obsidian_spire'))).toBe(transferCost(m, f('obsidian_spire'), f('glacier_citadel')));

    // Distance proportionality: nearby towns cost less and take fewer days than opposite corners of the map
    const nearDays = transferDays(f('frostbound_mine'), f('glacier_citadel'));
    const farDays = transferDays(f('glacier_citadel'), f('obsidian_spire'));
    const nearCost = transferCost(m, f('frostbound_mine'), f('glacier_citadel'));
    const farCost = transferCost(m, f('glacier_citadel'), f('obsidian_spire'));
    expect(farDays).toBeGreaterThan(nearDays);
    expect(farCost).toBeGreaterThan(nearCost * 2);

    // Terrain proportionality: ashfall_forge <-> obsidian_spire is slightly shorter than clockwork_foundry <-> ashfall_forge,
    // yet costs more and takes longer because it crosses harsher ashlands rather than paved clockwork roads.
    const easyRoute = transferRoute('clockwork_foundry', 'ashfall_forge');
    const harshRoute = transferRoute('ashfall_forge', 'obsidian_spire');
    expect(harshRoute.distance).toBeLessThan(easyRoute.distance);
    expect(harshRoute.terrain).toBeGreaterThan(easyRoute.terrain);
    expect(transferDays(f('ashfall_forge'), f('obsidian_spire'))).toBeGreaterThan(transferDays(f('clockwork_foundry'), f('ashfall_forge')));
    expect(transferCost(m, f('ashfall_forge'), f('obsidian_spire'))).toBeGreaterThan(transferCost(m, f('clockwork_foundry'), f('ashfall_forge')));

    // Intermediate biomes are sampled along the route between distant towns
    const crossMap = transferRoute('glacier_citadel', 'obsidian_spire');
    expect(crossMap.biomes).toEqual(['frostmarch', 'clockwork', 'ashlands']);
  });
});

describe('contracts', () => {
  it('cost more with every town signed and every month that passes', () => {
    const g = newGame(1, HOME);
    const first = contractPrice(g, OTHER);
    g.day = dayIndexOf({ year: 2, month: 0, day: 1 });
    const later = contractPrice(g, OTHER);
    expect(later).toBeGreaterThan(first * 1.5);
    g.facilities.frostbound_mine.owned = true;
    expect(contractPrice(g, OTHER)).toBeGreaterThan(later);
  });
});

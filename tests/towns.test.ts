// Several towns: the main force and the raids, moving machines between towns, and what contracts cost.
import { describe, expect, it } from 'vitest';
import { earn } from '../src/core/battle/damage';
import type { Battle } from '../src/core/battle/model';
import { dayIndexOf, isBossMonth } from '../src/core/calendar';
import { balance, enemyDef } from '../src/core/content';
import { contractPrice, dispatch, newGame, type Game } from '../src/core/game';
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
    dispatch(g, { type: 'order', shop: 0, machine: 'gatling', facility: HOME });
    while (!town.machines.length) { if (g.pendingEvent) dispatch(g, { type: 'chooseEvent', option: 0 }); else dispatch(g, { type: 'advanceToDelivery' }); }
    const m = town.machines[0];
    const spot = candidateSpots(town, m, g.day, 0.5)[0];
    dispatch(g, { type: 'place', facility: HOME, machine: m.uid, x: spot.x, y: spot.y });
    const old = { ...m.pos! };
    const send = (from: string, to: string): void => {
      expect(dispatch(g, { type: 'transfer', from, machine: m.uid, to }).ok).toBe(true);
      const day = g.day;
      while (g.transits.length) {
        if (g.pendingEvent) dispatch(g, { type: 'chooseEvent', option: 0 });
        else expect(dispatch(g, { type: 'advanceToDelivery' }).ok).toBe(true);
      }
      expect(g.day - day).toBeLessThanOrEqual(balance().transferDays + 1);
      expect(g.phase).toBe('planning');
    };
    send(HOME, OTHER);
    expect(g.facilities[OTHER].machines[0].pos).toBeNull();
    send(OTHER, HOME);
    expect(town.machines[0].pos).toEqual(old);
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

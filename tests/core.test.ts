import { describe, expect, it } from 'vitest';
import { dateOf, dayIndexOf, nextWaveDay, seasonOf } from '../src/core/calendar';
import { makeRng, rand } from '../src/core/rng';
import { dispatch, newGame, orderETAs, score, type Game } from '../src/core/game';
import { content, machineDef } from '../src/core/content';
import { checkPlacement } from '../src/core/placement';
import { playRun } from '../src/playtest/bots';

describe('rng', () => {
  it('is deterministic per seed', () => {
    const a = makeRng(42);
    const b = makeRng(42);
    const xs = Array.from({ length: 5 }, () => rand(a));
    const ys = Array.from({ length: 5 }, () => rand(b));
    expect(xs).toEqual(ys);
    expect(xs.every((x) => x >= 0 && x < 1)).toBe(true);
  });
});

describe('calendar', () => {
  it('maps day indexes to dates', () => {
    expect(dateOf(1)).toEqual({ year: 1, month: 0, day: 1 });
    expect(dateOf(15)).toEqual({ year: 1, month: 0, day: 15 });
    expect(dateOf(32)).toEqual({ year: 1, month: 1, day: 1 });
    expect(dateOf(366)).toEqual({ year: 2, month: 0, day: 1 });
    expect(dayIndexOf({ year: 2, month: 3, day: 15 })).toBe(365 + 31 + 28 + 31 + 15);
  });
  it('finds the next wave day', () => {
    expect(nextWaveDay(1)).toBe(15);
    expect(nextWaveDay(15)).toBe(15);
    expect(nextWaveDay(16)).toBe(31 + 15);
  });
  it('has seasons starting in winter', () => {
    expect(seasonOf(0)).toBe('winter');
    expect(seasonOf(2)).toBe('spring');
    expect(seasonOf(6)).toBe('summer');
    expect(seasonOf(9)).toBe('autumn');
    expect(seasonOf(11)).toBe('winter');
  });
});

describe('shops', () => {
  it('builds one machine at a time; five 3-day machines from Jan 1 are done by the 15th, a sixth is not', () => {
    const g = newGame(1, 'frostbound_mine');
    g.gold = 10000;
    for (let i = 0; i < 6; i++) expect(dispatch(g, { type: 'order', shop: 0, machine: 'cannon', facility: 'frostbound_mine' }).ok).toBe(true);
    // January is winter, no build-time penalty there.
    const etas = orderETAs(g, 0).map((e) => dateOf(e.day).day);
    expect(etas).toEqual([3, 6, 9, 12, 15, 18]);
  });
});

describe('placement', () => {
  it('refuses overlaps, the road, and out-of-range spots', () => {
    const g = newGame(1, 'frostbound_mine');
    const fs = g.facilities.frostbound_mine;
    const m = { uid: 99, defId: 'cannon', items: {}, hp: 100, pos: null, kills: 0, wavesFought: 0 };
    fs.machines.push(m);
    // On the road (path runs along y=9 at the start)
    expect(checkPlacement(fs, m, 2, 9, 1).ok).toBe(false);
    // Beside the road
    expect(checkPlacement(fs, m, 2, 10.5, 1).ok).toBe(true);
    // Far from the road: out of range
    expect(checkPlacement(fs, m, 23, 6, 1).ok).toBe(false);
    m.pos = { x: 2, y: 10.5 } as never;
    const m2 = { ...m, uid: 100, pos: null };
    fs.machines.push(m2);
    expect(checkPlacement(fs, m2, 2.5, 10.6, 1).ok).toBe(false);
    expect(checkPlacement(fs, m2, 2 + machineDef('cannon').footprint.w, 10.5, 1).ok).toBe(true);
  });
  it('puts barricades on the road', () => {
    const g = newGame(1, 'frostbound_mine');
    const fs = g.facilities.frostbound_mine;
    const w = { uid: 5, defId: 'wall', items: {}, hp: 320, pos: null, kills: 0, wavesFought: 0 };
    fs.machines.push(w);
    expect(checkPlacement(fs, w, 4.2, 6, 1).ok).toBe(true);
    expect(checkPlacement(fs, w, 7, 8, 1).ok).toBe(false);
  });
});

function replay(seed: number, actions: Game['actions']): Game {
  const g = newGame(seed, 'drowned_harbor');
  for (const a of actions) dispatch(g, a);
  return g;
}

describe('determinism', () => {
  it('replays the same run from seed and action log', () => {
    const g = newGame(7, 'drowned_harbor');
    dispatch(g, { type: 'order', shop: 0, machine: 'gatling', facility: 'drowned_harbor' });
    dispatch(g, { type: 'order', shop: 0, machine: 'cannon', facility: 'drowned_harbor' });
    dispatch(g, { type: 'advance', days: 5 });
    for (const m of g.facilities.drowned_harbor.machines) {
      dispatch(g, { type: 'place', facility: 'drowned_harbor', machine: m.uid, x: 6.6, y: 6 + m.uid });
    }
    dispatch(g, { type: 'advanceToWave' });
    if (g.pendingEvent) dispatch(g, { type: 'chooseEvent', option: 0 });
    dispatch(g, { type: 'advanceToWave' });
    dispatch(g, { type: 'tick', n: 50 });
    dispatch(g, { type: 'tick', n: 50 });
    dispatch(g, { type: 'finishBattle' });
    const r = replay(7, g.actions);
    expect(r.gold).toBe(g.gold);
    expect(r.day).toBe(g.day);
    expect(r.inventory.map((i) => i.defId)).toEqual(g.inventory.map((i) => i.defId));
    expect(score(r)).toEqual(score(g));
  });
  it('bot runs are reproducible', () => {
    const a = playRun(3, 'clockwork_foundry', 'balanced', 6);
    const b = playRun(3, 'clockwork_foundry', 'balanced', 6);
    expect(a.months).toBe(b.months);
    expect(a.stats.kills).toBe(b.stats.kills);
    expect(a.endGold).toBe(b.endGold);
  });
});

describe('content', () => {
  it('has the planned amounts', () => {
    expect(content.items.length).toBe(500);
    expect(content.facilities.length).toBe(10);
    expect(content.enemies.filter((e) => e.boss).length).toBe(4);
    expect(new Set(content.machines.map((m) => m.family)).size).toBe(17);
  });
});

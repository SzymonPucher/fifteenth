// Build times: the shops limit what gets built, and the dates they promise hold.
import { describe, expect, it } from 'vitest';
import { balance, machineDef } from '../src/core/content';
import { dispatch, newGame, orderETAs, productionRate, type Game } from '../src/core/game';
import { runProduction } from '../src/core/economy';

const START = 'drowned_harbor';
const order = (g: Game, machine: string) => expect(dispatch(g, { type: 'order', shop: 0, machine, facility: START }).ok).toBe(true);

/** Runs only the shops, day by day, and tells on which day each machine came. */
function deliveries(g: Game, days: number): number[] {
  const out: number[] = [];
  for (let i = 0; i < days; i++) {
    const before = g.facilities[START].machines.length;
    runProduction(g);
    for (let k = before; k < g.facilities[START].machines.length; k++) out.push(g.day);
    g.day++;
  }
  return out;
}

describe('production', () => {
  it('starts a run with a gatling, a cannon and a palisade to place, for free', () => {
    const g = newGame(1, START);
    expect(g.facilities[START].machines.map((m) => [m.defId, m.pos])).toEqual([['gatling', null], ['cannon', null], ['palisade', null]]);
    expect(g.gold).toBe(balance().startingGold);
  });

  it('delivers on the promised days, from winter into spring and summer', () => {
    const g = newGame(1, START);
    g.gold = 1e6;
    g.day = 10;
    for (const m of ['cannon', 'gatling', 'cannon', 'cannon', 'gatling', 'cannon', 'cannon', 'cannon']) order(g, m);
    const promised = orderETAs(g, 0).map((e) => e.day);
    expect(promised.at(-1)).toBeGreaterThan(60);
    expect(deliveries(g, 200)).toEqual(promised);
  });

  it('tells when one more order would arrive without placing it', () => {
    const g = newGame(1, START);
    order(g, 'gatling');
    const asked = orderETAs(g, 0, { uid: -1, defId: 'cannon', facilityId: START, paid: 0 }).at(-1)!.day;
    expect(g.shops[0].queue).toHaveLength(1);
    order(g, 'cannon');
    expect(orderETAs(g, 0).at(-1)!.day).toBe(asked);
  });

  it('keeps one shop from building more than two small guns a month', () => {
    const g = newGame(1, START);
    expect(30 / (machineDef('cannon').buildDays / productionRate(g, START, 40))).toBeLessThan(2.5);
  });
});

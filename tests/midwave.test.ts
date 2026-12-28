// Machines placed while a wave is running.
import { describe, expect, it } from 'vitest';
import { itemDef, machineDef, content } from '../src/core/content';
import { dispatch, newGame, type Game } from '../src/core/game';
import { candidateSpots } from '../src/core/placement';
import type { Machine } from '../src/core/types';

const START = 'drowned_harbor';

function inWave(place: string[] = [], waiting: string[] = []): { g: Game; ms: Machine[]; rest: Machine[] } {
  const g = newGame(1, START);
  const fs = g.facilities[START];
  const make = (defId: string): Machine => ({ uid: g.nextUid++, defId, items: {}, hp: machineDef(defId).hp, pos: null, kills: 0, wavesFought: 0 });
  const ms = place.map(make);
  fs.machines = ms.slice();
  for (const m of ms) put(g, m);
  const rest = waiting.map(make);
  fs.machines.push(...rest);
  while (g.phase !== 'battle') dispatch(g, g.pendingEvent ? { type: 'chooseEvent', option: 0 } : { type: 'advanceToWave' });
  // What the days before the wave brought is not part of these tests.
  fs.machines = [...ms, ...rest];
  return { g, ms, rest };
}
function put(g: Game, m: Machine, at = 0): boolean {
  const s = candidateSpots(g.facilities[START], m, g.day, 0.5)[at];
  return dispatch(g, { type: 'place', facility: START, machine: m.uid, x: s.x, y: s.y }).ok;
}
const live = (g: Game, m: Machine) => g.battles[START].machines.find((b) => b.uid === m.uid)!;

describe('placing during a wave', () => {
  it('puts a waiting machine into the fight at once', () => {
    const { g, rest } = inWave([], ['gatling']);
    dispatch(g, { type: 'tick', n: 60 });
    expect(put(g, rest[0])).toBe(true);
    for (let i = 0; i < 100 && g.phase === 'battle' && !live(g, rest[0]).shots; i++) dispatch(g, { type: 'tick', n: 10 });
    expect(live(g, rest[0]).shots).toBeGreaterThan(0);
  });

  it('cannot move one that already stands', () => {
    const { g, ms } = inWave(['gatling']);
    expect(put(g, ms[0], 5)).toBe(false);
  });

  it('lets a mirror copy the gun it is placed next to', () => {
    const { g, ms, rest } = inWave(['cannon'], ['mirror']);
    const p = ms[0].pos!;
    const spots = candidateSpots(g.facilities[START], rest[0], g.day, 0.5).sort((a, b) => Math.hypot(a.x - p.x, a.y - p.y) - Math.hypot(b.x - p.x, b.y - p.y));
    expect(dispatch(g, { type: 'place', facility: START, machine: rest[0].uid, x: spots[0].x, y: spots[0].y }).ok).toBe(true);
    expect(live(g, rest[0]).mirrorOf).toBe(ms[0].uid);
  });

  it('shares auras both ways and leaves health and shots of the others alone', () => {
    const { g, ms, rest } = inWave(['cannon'], ['gatling']);
    const aura = content.items.find((i) => i.effect?.kind === 'auraDamage' && itemDef(i.id).slot !== 'town')!;
    rest[0].items = { [aura.slot]: { uid: g.nextUid++, defId: aura.id } };
    const old = live(g, ms[0]);
    old.shots = 7;
    old.hp = 50;
    const p = ms[0].pos!;
    const s = candidateSpots(g.facilities[START], rest[0], g.day, 0.1).sort((a, b) => Math.hypot(a.x - p.x, a.y - p.y) - Math.hypot(b.x - p.x, b.y - p.y))[0];
    expect(dispatch(g, { type: 'place', facility: START, machine: rest[0].uid, x: s.x, y: s.y }).ok).toBe(true);
    expect(live(g, ms[0])).toBe(old);
    expect(old.placeDamage).toBeCloseTo(Number(aura.effect!.value));
    expect([old.shots, old.hp]).toEqual([7, 50]);
  });

  it('lets a road machine take the place of a smashed one, not of one that stands', () => {
    const { g, ms, rest } = inWave(['palisade'], ['palisade']);
    const at = { x: ms[0].pos!.x, y: ms[0].pos!.y };
    const place = () => dispatch(g, { type: 'place', facility: START, machine: rest[0].uid, ...at }).ok;
    expect(place()).toBe(false);
    Object.assign(live(g, ms[0]), { hp: 0, dead: true });
    expect(place()).toBe(true);
    expect(live(g, rest[0]).dead).toBe(false);
  });
});

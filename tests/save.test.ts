import { describe, expect, it } from 'vitest';
import { content } from '../src/core/content';
import { dispatch, newGame, type Game } from '../src/core/game';
import { candidateSpots } from '../src/core/placement';
import { loadGame, saveGame } from '../src/core/save';

const again = (g: Game): Game => {
  const back = loadGame(saveGame(g));
  expect(back).not.toBeNull();
  return back!;
};

/** Everything but the action log, which a save leaves out. */
const state = (g: Game): string => saveGame(g);

const START = content.facilities.find((f) => f.tier === 'starting')!.id;

/** A run on the 15th with every kind of machine a field has room for, items and relics included. */
function busyWave(day = 349): Game {
  const g = newGame(11, START, { recordFx: true });
  g.day = day;
  g.nextWaves = {};
  const fs = g.facilities[START];
  const bySlot = (slot: string) => content.items.filter((i) => i.slot === slot && i.rarity === 'legendary');
  fs.relics = content.items.filter((i) => i.slot === 'town').slice(0, 2).map((i) => ({ uid: g.nextUid++, defId: i.id }));
  content.machines.forEach((d, n) => {
    const m = { uid: g.nextUid++, defId: d.id, items: {} as Record<string, unknown>, hp: d.hp, pos: null, kills: 0, wavesFought: 0 };
    for (const s of d.slots) m.items[s] = { uid: g.nextUid++, defId: bySlot(s)[n % bySlot(s).length].id };
    fs.machines.push(m as never);
    const spot = candidateSpots(fs, m as never, g.day, 0.5)[0];
    if (spot) dispatch(g, { type: 'place', facility: START, machine: m.uid, x: spot.x, y: spot.y });
  });
  for (let i = 0; i < 30 && g.phase !== 'battle'; i++) dispatch(g, g.pendingEvent ? { type: 'chooseEvent', option: 0 } : { type: 'advanceToWave' });
  expect(g.phase).toBe('battle');
  return g;
}

describe('saving a run', () => {
  it('goes on between waves as if it had never stopped', () => {
    const g = newGame(7, START);
    dispatch(g, { type: 'order', shop: 0, machine: 'gatling', facility: START });
    dispatch(g, { type: 'advance', days: 3 });
    const b = again(g);
    for (const x of [g, b]) for (let i = 0; i < 40; i++) dispatch(x, x.phase === 'battle' ? { type: 'finishBattle' } : x.pendingEvent ? { type: 'chooseEvent', option: 0 } : { type: 'advance', days: 2 });
    expect(state(b)).toBe(state(g));
  });

  it('goes on in the middle of a wave as if it had never stopped', () => {
    const g = busyWave();
    dispatch(g, { type: 'tick', n: 400 });
    expect(g.phase).toBe('battle');
    const bt = g.battles[START];
    expect(bt.machines.some((m) => m.auraSrc.length)).toBe(true);
    let b = again(g);
    // Saved over and over, as it is while a wave runs.
    for (let i = 0; i < 20; i++) {
      dispatch(g, { type: 'tick', n: 100 });
      dispatch(b, { type: 'tick', n: 100 });
      b = again(b);
      expect(state(b)).toBe(state(g));
    }
    dispatch(g, { type: 'finishBattle' });
    dispatch(b, { type: 'finishBattle' });
    expect(state(b)).toBe(state(g));
  });

  it('gives an older save the towns and fields added since', () => {
    const g = newGame(7, START);
    const old = JSON.parse(saveGame(g));
    const gone = content.facilities.find((f) => f.id !== START)!.id;
    delete old.game.facilities[gone];
    delete old.game.contractDiscount;
    const b = loadGame(JSON.stringify(old))!;
    expect(b.facilities[gone].alive).toBe(true);
    expect(b.contractDiscount).toBe(0);
  });

  it('turns down what it cannot go on with', () => {
    const g = newGame(7, START);
    const broken = (change: (s: any) => void) => { const s = JSON.parse(saveGame(g)); change(s); return loadGame(JSON.stringify(s)); };
    expect(loadGame('')).toBeNull();
    expect(loadGame('{"version":1')).toBeNull();
    expect(broken((s) => { s.version = 0; })).toBeNull();
    expect(broken((s) => { s.game.inventory.push({ uid: 1, defId: 'no_such_item' }); })).toBeNull();
    expect(broken((s) => { s.game.itemShop.offer[0] = 'no_such_item'; })).toBeNull();
  });

  it('stays small enough for a browser to keep', () => {
    const g = busyWave();
    for (let i = 0; i < 3000; i++) g.inventory.push({ uid: g.nextUid++, defId: content.items[i % content.items.length].id });
    dispatch(g, { type: 'tick', n: 600 });
    expect(saveGame(g).length).toBeLessThan(2_000_000);
  });
});

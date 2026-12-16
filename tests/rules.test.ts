import { describe, expect, it } from 'vitest';
import { createBattle, damageMachine, stepBattle } from '../src/core/battle';
import { dispatch, newGame } from '../src/core/game';
import { content } from '../src/core/content';
import { makeRng } from '../src/core/rng';
import { planWave } from '../src/core/waves';
import type { Machine } from '../src/core/types';

const START = 'drowned_harbor';

describe('actions', () => {
  it('only lets time move between waves and with no event waiting', () => {
    const g = newGame(5, START);
    expect(dispatch(g, { type: 'advanceToWave' }).ok).toBe(true);
    if (g.pendingEvent) {
      expect(dispatch(g, { type: 'advance' }).error).toBe('Answer the event first');
      dispatch(g, { type: 'chooseEvent', option: 0 });
    }
    while (g.phase !== 'battle') {
      if (g.pendingEvent) dispatch(g, { type: 'chooseEvent', option: 0 });
      else dispatch(g, { type: 'advanceToWave' });
    }
    expect(dispatch(g, { type: 'advance' }).error).toBe('A wave is in progress');
    expect(dispatch(g, { type: 'finishBattle' }).ok).toBe(true);
    expect(dispatch(g, { type: 'tick', n: 1 }).ok).toBe(false);
  });

  it('refuses orders the player cannot pay for and refunds cancelled ones in full', () => {
    const g = newGame(5, START);
    g.gold = 50;
    expect(dispatch(g, { type: 'order', shop: 0, machine: 'cannon', facility: START }).error).toBe('Not enough gold');
    expect(dispatch(g, { type: 'order', shop: 0, machine: 'gatling', facility: START }).ok).toBe(true);
    expect(g.gold).toBe(5);
    const order = g.shops[0].queue[0];
    expect(dispatch(g, { type: 'cancelOrder', shop: 0, order: order.uid }).ok).toBe(true);
    expect(g.gold).toBe(50);
  });

  it('only equips items into slots the machine has', () => {
    const g = newGame(5, START);
    const wall: Machine = { uid: 900, defId: 'wall', items: {}, hp: 320, pos: null, kills: 0, wavesFought: 0 };
    g.facilities[START].machines.push(wall);
    const weapon = content.items.find((i) => i.slot === 'weapon')!;
    g.inventory.push({ uid: 901, defId: weapon.id });
    const r = dispatch(g, { type: 'equip', facility: START, machine: 900, item: 901 });
    expect(r.ok).toBe(false);
    expect(g.inventory.some((i) => i.uid === 901)).toBe(true);
  });
});

describe('battle', () => {
  function battleWith(itemId: string) {
    const m: Machine = { uid: 1, defId: 'gatling', items: { plating: { uid: 2, defId: itemId } }, hp: 90, pos: { x: 3, y: 3 }, kills: 0, wavesFought: 0 };
    const rng = makeRng(1);
    const plan = planWave(rng, START, 15);
    return { bt: createBattle(rng, START, 15, plan, [m], { recordFx: false }), rng };
  }

  it('a once-per-wave shield ignores exactly the first hit', () => {
    const { bt, rng } = battleWith('ITM-407');
    const bm = bt.machines[0];
    stepBattle(bt, rng);
    const hp = bm.hp;
    damageMachine(bt, rng, bm, 20, null);
    expect(bm.hp).toBe(hp);
    damageMachine(bt, rng, bm, 20, null);
    expect(bm.hp).toBeLessThan(hp);
  });
});

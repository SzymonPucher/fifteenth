import { describe, expect, it } from 'vitest';
import { advanceDay, advanceToBattle, resolveBattleDay } from '../src/sim/day';
import { createInitialState } from '../src/sim/state';
import { createBattle, runBattleToEnd, battleSignature } from '../src/sim/systems/battle';
import { createOrder, scheduleSystem } from '../src/sim/systems/orders';
import { placeBuilding, placeConveyor } from '../src/sim/systems/factory';
import { dailyFoodConsumption, dailyFoodProduction } from '../src/sim/systems/population';
import { daysInMonth } from '../src/sim/calendar';
import { serializeState } from '../src/save/serialize';
import type { GameState, Vec2 } from '../src/sim/types';
import { Terrain } from '../src/sim/types';

function firstPlot(state: GameState, skip = 0): Vec2 {
  let n = 0;
  for (let r = 0; r < state.grid.rows; r++)
    for (let c = 0; c < state.grid.cols; c++)
      if (state.grid.terrain[r * state.grid.cols + c] === Terrain.Plot && n++ === skip) return [c, r];
  throw new Error('no plot');
}

describe('calendar', () => {
  it('uses real month lengths with leap years', () => {
    expect(daysInMonth(1, 4)).toBe(29);
    expect(daysInMonth(1, 1)).toBe(28);
    expect(daysInMonth(5, 1)).toBe(30);
  });
});

describe('food balance', () => {
  it('fighters in the fields feed the town; pulling them to labour costs food', () => {
    const s = createInitialState('food');
    const base = dailyFoodProduction(s);
    s.population.assign.labor = s.population.fighters;
    expect(dailyFoodProduction(s)).toBe(0);
    expect(base).toBeGreaterThan(dailyFoodConsumption(s) * 0.5);
    for (let i = 0; i < 12; i++) advanceDay(s);
    expect(s.population.starvingDays).toBeGreaterThan(0);
  });
});

describe('schedule gates', () => {
  it('transport deadline is day 14 minus assembly days', () => {
    const s = createInitialState('sched');
    expect(createOrder(s, s.blueprints[0].id, firstPlot(s))).toEqual({ ok: true });
    scheduleSystem(s);
    const item = s.schedule.items[0];
    expect(item.transportDeadline).toBe(14 - s.productionOrders[0].assemblyDays);
    expect(['on-track', 'at-risk']).toContain(item.status);
  });

  it('an order with no engineers is flagged late for the 15th', () => {
    const s = createInitialState('late');
    createOrder(s, s.blueprints[0].id, firstPlot(s));
    s.population.assign.workshop = 0;
    s.population.assign.field = 0;
    scheduleSystem(s);
    expect(s.schedule.items[0].status).toBe('late');
    expect(s.schedule.warnings.join(' ')).toMatch(/NOT be ready/);
  });

  it('a machine ordered on day 1 is deployed before the 15th', () => {
    const s = createInitialState('deploy');
    createOrder(s, s.blueprints[0].id, firstPlot(s));
    advanceToBattle(s);
    expect(s.calendar.day).toBe(15);
    expect(s.machines.length).toBe(1);
    expect(s.productionOrders.length).toBe(0);
  });
});

describe('factory', () => {
  it('mine -> conveyor -> smelter -> conveyor -> depot produces iron', () => {
    const s = createInitialState('factory');
    s.stock.wood = 100;
    expect(placeBuilding(s, 'mine', [3, 2])).toEqual({ ok: true });
    expect(placeBuilding(s, 'smelter', [3, 5])).toEqual({ ok: true });
    const mine = s.factory.buildings.find((b) => b.type === 'mine')!;
    const smelter = s.factory.buildings.find((b) => b.type === 'smelter')!;
    const depot = s.factory.buildings.find((b) => b.type === 'depot')!;
    expect(placeConveyor(s, mine.id, smelter.id)).toEqual({ ok: true });
    expect(placeConveyor(s, smelter.id, depot.id)).toEqual({ ok: true });
    const iron0 = s.stock.iron;
    for (let i = 0; i < 5; i++) advanceDay(s);
    expect(s.stock.iron).toBeGreaterThan(iron0);
  });

  it('rejects a mine off the ore seam', () => {
    const s = createInitialState('ore');
    expect(placeBuilding(s, 'mine', [6, 3]).ok).toBe(false);
  });
});

describe('battle', () => {
  it('is deterministic: same state => identical outcome', () => {
    const s = createInitialState('battle');
    createOrder(s, s.blueprints[0].id, firstPlot(s, 40));
    advanceToBattle(s);
    const a = createBattle(structuredClone(s));
    const b = createBattle(structuredClone(s));
    runBattleToEnd(a);
    runBattleToEnd(b);
    expect(a.done).toBe(true);
    expect(battleSignature(a)).toBe(battleSignature(b));
  });

  it('a full month runs end to end: produce, deploy, battle, service, salvage, next month', () => {
    const s = createInitialState('month');
    createOrder(s, s.blueprints[0].id, firstPlot(s, 40));
    advanceToBattle(s);
    const sim = resolveBattleDay(s);
    expect(s.calendar.day).toBe(16);
    expect(s.lastBattle).not.toBeNull();
    expect(sim.kills).toBeGreaterThan(0);
    expect(s.machines[0].battles).toBe(1);
    expect(s.machines[0].serviceRemaining).toBeGreaterThan(0);
    s.population.assign.salvage = 6;
    const month = s.calendar.month;
    for (let i = 0; i < 20 && s.calendar.month === month; i++) advanceDay(s);
    expect(s.calendar.day).toBe(1);
    expect(s.calendar.monthIndex).toBe(1);
    expect(s.machines[0].condition).toBe(100);
    expect(s.revealedWaves[0].monthIndex).toBe(1);
    expect(s.status).toBe('playing');
  });

  it('the whole month replays identically from the same seed', () => {
    const run = () => {
      const s = createInitialState('replay');
      createOrder(s, s.blueprints[0].id, firstPlot(s, 40));
      s.population.assign.salvage = 5;
      for (let i = 0; i < 35; i++) advanceDay(s);
      return serializeState(s);
    };
    expect(run()).toBe(run());
  });
});

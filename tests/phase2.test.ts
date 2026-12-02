import { describe, expect, it } from 'vitest';
import { advanceDay, advanceToBattle } from '../src/sim/day';
import { createInitialState } from '../src/sim/state';
import { createBattle, runBattleToEnd, applyBattleOutcome, stepBattle } from '../src/sim/systems/battle';
import { createBlockadeOrder, createOrder, saveBlueprint, scheduleSystem } from '../src/sim/systems/orders';
import { buildVehicle, fitGear, vehicleMultiplier } from '../src/sim/systems/transport';
import { generateWave, isBossMonth } from '../src/sim/waves';
import { STARTER_BLUEPRINT } from '../src/sim/blueprint';
import { MONTH_SEASON } from '../src/data/seasons';
import { Terrain, type GameState, type Vec2 } from '../src/sim/types';

function plot(state: GameState, skip = 40): Vec2 {
  let n = 0;
  for (let r = 0; r < state.grid.rows; r++)
    for (let c = 0; c < state.grid.cols; c++)
      if (state.grid.terrain[r * state.grid.cols + c] === Terrain.Plot && n++ === skip) return [c, r];
  throw new Error('no plot');
}

function setMonth(s: GameState, month: number): void {
  s.calendar.month = month;
  s.calendar.season = MONTH_SEASON[month];
}

describe('seasons', () => {
  it('each season has its own Procession', () => {
    const kinds = (m: number) => new Set(generateWave('x', 1, m).map((sp) => sp.enemy));
    expect(kinds(0).has('wight')).toBe(true); // January
    expect(kinds(3).has('moth')).toBe(true); // April
    expect(kinds(6).has('skitter')).toBe(true); // July
    expect(kinds(9).has('crawler')).toBe(true); // October
  });

  it('a boss leads every third month', () => {
    expect(isBossMonth(5)).toBe(true);
    expect(isBossMonth(6)).toBe(false);
    expect(generateWave("x", 8, 6).some((sp) => sp.enemy === 'antlered')).toBe(true);
  });

  it('winter enemies are tougher and slower', () => {
    const s = createInitialState('winter');
    setMonth(s, 0);
    s.calendar.day = 15;
    const sim = createBattle(s);
    expect(sim.mods.speed).toBeLessThan(1);
    expect(sim.mods.hp).toBeGreaterThan(1);
  });
});

describe('transport & winter gear', () => {
  it('winter halves hauling; runners restore it', () => {
    const s = createInitialState('haul');
    const cart = s.vehicles[0];
    expect(vehicleMultiplier(s, cart)).toBe(1);
    setMonth(s, 0);
    expect(vehicleMultiplier(s, cart)).toBeLessThan(0.6);
    s.research.completed.push('wagons', 'runners');
    s.stock.wood = 100;
    expect(fitGear(s, cart.id, 'runners')).toEqual({ ok: true });
    expect(vehicleMultiplier(s, cart)).toBe(1);
  });

  it('a machine heavier than any vehicle is blocked until a wagon exists', () => {
    const s = createInitialState('heavy');
    s.stock.wood = 200;
    s.stock.iron = 200;
    const heavy = [...STARTER_BLUEPRINT, { x: 1, y: 3, layer: 'base' as const, component: 'plate_iron' }, { x: 2, y: 3, layer: 'base' as const, component: 'plate_iron' }];
    const res = saveBlueprint(s, null, 'Heavy', heavy);
    const bp = s.blueprints.find((b) => b.id === res.id)!;
    expect(bp.stats.weight).toBeGreaterThan(18);
    createOrder(s, bp.id, plot(s));
    for (let i = 0; i < 8; i++) advanceDay(s);
    expect(s.productionOrders[0].stage).toBe('transport');
    scheduleSystem(s);
    expect(s.schedule.items[0].status).toBe('blocked');
    s.research.completed.push('wagons');
    expect(buildVehicle(s, 'wagon')).toEqual({ ok: true });
    advanceToBattle(s);
    expect(s.machines.length).toBe(1);
  });
});

describe('blockades', () => {
  it('a barricade stalls the Procession and takes the beating', () => {
    const base = createInitialState('block');
    base.stock.wood = 100;
    const tile = base.grid.path[10];
    expect(createBlockadeOrder(base, 'barricade', tile)).toEqual({ ok: true });
    advanceToBattle(base);
    expect(base.blockades.length).toBe(1);
    const without = structuredClone(base);
    without.blockades = [];
    const a = createBattle(base);
    const b = createBattle(without);
    for (let i = 0; i < 400; i++) {
      stepBattle(a);
      stepBattle(b);
    }
    const front = (sim: typeof a) => Math.max(0, ...sim.enemies.filter((e) => e.alive).map((e) => e.dist));
    expect(front(a)).toBeLessThanOrEqual(a.blockades[0].dist);
    expect(front(b)).toBeGreaterThan(a.blockades[0].dist);
    expect(a.enemies.some((e) => e.blocked)).toBe(true);
    runBattleToEnd(a);
    expect(a.blockades[0].hp).toBeLessThan(a.blockades[0].maxHp);
    applyBattleOutcome(base, a);
    if (a.blockades[0].broken) expect(base.blockades.length).toBe(0);
    else expect(base.blockades[0].serviceRemaining).toBeGreaterThan(0);
  });

  it('blockades only go on the road, and ice dams only in winter', () => {
    const s = createInitialState('ice');
    s.stock.wood = 100;
    s.research.completed.push('icedams');
    expect(createBlockadeOrder(s, 'barricade', plot(s)).ok).toBe(false);
    expect(createBlockadeOrder(s, 'ice_dam', s.grid.path[10]).ok).toBe(false);
    setMonth(s, 0);
    expect(createBlockadeOrder(s, 'ice_dam', s.grid.path[10])).toEqual({ ok: true });
  });

  it('an ice dam melts when spring comes', () => {
    const s = createInitialState('melt');
    setMonth(s, 1); // February
    s.calendar.day = 28;
    s.stock.wood = 50;
    s.research.completed.push('icedams');
    s.blockades.push({ id: 999, type: 'ice_dam', tile: s.grid.path[10], hp: 480, maxHp: 480, serviceRemaining: 0, servicePaid: true });
    advanceDay(s); // -> 1 March
    expect(s.calendar.season).toBe('spring');
    expect(s.blockades.length).toBe(0);
  });
});

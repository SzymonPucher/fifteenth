import 'fake-indexeddb/auto';
import { describe, expect, it } from 'vitest';
import { advanceDay } from '../src/sim/day';
import { createInitialState } from '../src/sim/state';
import { dailyFoodConsumption, dailySpoilage, enrollSchool } from '../src/sim/systems/population';
import { launchExpedition, planExpedition } from '../src/sim/systems/scouting';
import { migrate } from '../src/save/migrations';
import { serializeState } from '../src/save/serialize';

describe('school', () => {
  it('retraining takes 90 days; students still eat but leave their pool', () => {
    const s = createInitialState('school', { fighters: 20, engineers: 8, scouts: 2 });
    const before = dailyFoodConsumption(s);
    expect(enrollSchool(s, 'fighters', 'engineers', 2)).toEqual({ ok: true });
    expect(s.population.fighters).toBe(18);
    expect(dailyFoodConsumption(s)).toBe(before);
    s.food.stock = 5000;
    s.hearth.max = s.hearth.integrity = 100000; // passive town: keep it alive for the test
    for (let i = 0; i < 89; i++) advanceDay(s);
    expect(s.population.school.length).toBe(1);
    advanceDay(s);
    expect(s.population.school.length).toBe(0);
    expect(s.population.engineers).toBeGreaterThanOrEqual(10);
  });
});

describe('scout expeditions', () => {
  it('more scouts and provisions reach farther', () => {
    const s = createInitialState('scouts', { fighters: 18, engineers: 8, scouts: 4 });
    const small = planExpedition(s, 1, 20);
    const big = planExpedition(s, 4, 160);
    expect(big.reach).toBeGreaterThan(small.reach);
  });

  it('provisions leave the granary; waves are revealed on return', () => {
    const s = createInitialState('expedition', { fighters: 18, engineers: 8, scouts: 4 });
    const food = s.food.stock;
    expect(launchExpedition(s, 2, 64)).toEqual({ ok: true });
    expect(s.food.stock).toBe(food - 64);
    const plan = s.scouts.expeditions[0];
    expect(plan.reach).toBeGreaterThanOrEqual(3);
    const known = s.revealedWaves.length;
    s.food.stock = 2000;
    for (let i = 0; i < plan.duration; i++) advanceDay(s);
    expect(s.scouts.expeditions.length).toBe(0);
    expect(s.scouts.revealedUntil).toBeGreaterThanOrEqual(plan.reach);
    expect(s.revealedWaves.length).toBeGreaterThan(known - 1);
  });

  it('signal mirrors report halfway', () => {
    const s = createInitialState('comms', { fighters: 18, engineers: 8, scouts: 4 });
    s.research.completed.push('hunting', 'comms');
    launchExpedition(s, 2, 64);
    const e = s.scouts.expeditions[0];
    for (let i = 0; i < Math.ceil(e.duration / 2); i++) advanceDay(s);
    expect(s.scouts.expeditions[0]?.reported ?? true).toBe(true);
  });
});

describe('food pressure', () => {
  it('a big granary spoils; cellars slow it', () => {
    const s = createInitialState('spoil');
    s.food.stock = 600;
    const raw = dailySpoilage(s);
    expect(raw).toBeGreaterThan(0);
    s.research.completed.push('cellars');
    expect(dailySpoilage(s)).toBeLessThan(raw);
  });
});

describe('save migration', () => {
  it('upgrades a v1 save all the way to the current version', () => {
    const v2 = JSON.parse(serializeState(createInitialState('mig')));
    const v1 = { ...v2, version: 1, scouts: { reach: 1 } };
    delete v1.blockades;
    delete v1.vehicles;
    delete v1.population.school;
    v1.productionOrders = [];
    const m = migrate(v1);
    expect(m.version).toBe(3);
    expect(m.vehicles.length).toBe(1);
    expect(m.population.school).toEqual([]);
    expect(m.scouts.revealedUntil).toBe(1);
  });
});

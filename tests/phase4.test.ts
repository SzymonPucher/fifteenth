import { describe, expect, it } from 'vitest';
import { advanceDay, advanceToBattle } from '../src/sim/day';
import { createInitialState } from '../src/sim/state';
import { createBattle, runBattleToEnd } from '../src/sim/systems/battle';
import { computeBlueprintStats } from '../src/sim/blueprint';
import { laborDemand, placeBuilding, placeConveyor, togglePause } from '../src/sim/systems/factory';
import { createOrder, saveBlueprint, serviceIron, workshopRate } from '../src/sim/systems/orders';
import { ammoTargets, convoySystem, dampSystem } from '../src/sim/systems/munitions';
import { MONTH_SEASON } from '../src/data/seasons';
import { migrate } from '../src/save/migrations';
import { serializeState } from '../src/save/serialize';
import type { BlueprintCell, GameState, Vec2 } from '../src/sim/types';
import { Terrain } from '../src/sim/types';

const c = (x: number, y: number, layer: 'base' | 'top', component: string): BlueprintCell => ({ x, y, layer, component });

function plot(state: GameState, skip = 40): Vec2 {
  let n = 0;
  for (let r = 0; r < state.grid.rows; r++)
    for (let col = 0; col < state.grid.cols; col++)
      if (state.grid.terrain[r * state.grid.cols + col] === Terrain.Plot && n++ === skip) return [col, r];
  throw new Error('no plot');
}

function rich(seed: string): GameState {
  const s = createInitialState(seed);
  for (const k of Object.keys(s.stock) as (keyof typeof s.stock)[]) s.stock[k] = 400;
  return s;
}

const depotOf = (s: GameState) => s.factory.buildings.find((b) => b.type === 'depot')!;

describe('production chain', () => {
  it('kiln makes charcoal and the steelworks turns iron + charcoal into steel', () => {
    const s = rich('steel');
    s.research.completed.push('smelting2', 'steel');
    expect(placeBuilding(s, 'kiln', [3, 5])).toEqual({ ok: true });
    expect(placeBuilding(s, 'steelworks', [9, 5])).toEqual({ ok: true });
    const kiln = s.factory.buildings.find((b) => b.type === 'kiln')!;
    const works = s.factory.buildings.find((b) => b.type === 'steelworks')!;
    expect(placeConveyor(s, depotOf(s).id, kiln.id).ok).toBe(true);
    expect(placeConveyor(s, kiln.id, works.id).ok).toBe(true);
    expect(placeConveyor(s, depotOf(s).id, works.id).ok).toBe(true);
    expect(placeConveyor(s, works.id, depotOf(s).id).ok).toBe(true);
    s.population.assign.labor = 2;
    const steel0 = s.stock.steel;
    for (let i = 0; i < 6; i++) advanceDay(s);
    expect(s.stock.steel).toBeGreaterThan(steel0);
  });

  it('automated buildings run with no Fighters at all', () => {
    const s = rich('auto');
    s.research.completed.push('smelting2', 'gearbox', 'automation');
    expect(placeBuilding(s, 'drill', [3, 2])).toEqual({ ok: true });
    const drill = s.factory.buildings.find((b) => b.type === 'drill')!;
    expect(placeConveyor(s, drill.id, depotOf(s).id).ok).toBe(true);
    s.population.assign.labor = 0;
    const ore0 = s.stock.ore;
    advanceDay(s);
    expect(drill.staffing).toBe(1);
    expect(s.stock.ore).toBeGreaterThan(ore0);
    expect(laborDemand(s)).toBe(0);
  });

  it('a stopped building frees its workers', () => {
    const s = rich('pause');
    placeBuilding(s, 'mine', [3, 2]);
    const mine = s.factory.buildings.find((b) => b.type === 'mine')!;
    expect(laborDemand(s)).toBe(2);
    togglePause(s, mine.id);
    expect(laborDemand(s)).toBe(0);
    advanceDay(s);
    expect(mine.producedLastDay).toEqual({});
  });

  it('belts can share tiles, and the shared stretch is free', () => {
    const s = rich('belts');
    placeBuilding(s, 'mine', [3, 2]);
    placeBuilding(s, 'smelter', [9, 3]);
    const mine = s.factory.buildings.find((b) => b.type === 'mine')!;
    const smelter = s.factory.buildings.find((b) => b.type === 'smelter')!;
    expect(placeConveyor(s, mine.id, depotOf(s).id).ok).toBe(true);
    expect(placeConveyor(s, mine.id, smelter.id).ok).toBe(true);
    expect(placeConveyor(s, smelter.id, depotOf(s).id).ok).toBe(true);
    expect(s.factory.conveyors.length).toBe(3);
  });

  it('assembly halls speed the workshop; a welding shop halves service iron', () => {
    const s = rich('support');
    s.research.completed.push('machining', 'assembly_line', 'smelting2', 'steel', 'welding');
    const before = workshopRate(s);
    expect(placeBuilding(s, 'assembly_hall', [3, 5])).toEqual({ ok: true });
    expect(workshopRate(s)).toBeGreaterThan(before);
    expect(serviceIron(s, 10)).toBe(10);
    expect(placeBuilding(s, 'welding_shop', [9, 5])).toEqual({ ok: true });
    expect(serviceIron(s, 10)).toBe(5);
  });
});

describe('new components', () => {
  it('cannons burn shells, pile drivers need no ammunition, range-finders reach further', () => {
    const cannon = computeBlueprintStats([
      c(1, 1, 'base', 'plate_steel'), c(2, 1, 'base', 'frame_wood'), c(1, 2, 'base', 'frame_wood'),
      c(1, 1, 'top', 'cannon'), c(2, 1, 'top', 'magazine'), c(1, 2, 'top', 'gearbox'),
    ]);
    expect(cannon.valid).toBe(true);
    expect(cannon.shellsPerMinute).toBeGreaterThan(0);
    expect(cannon.ammoPerMinute).toBe(0);
    expect(cannon.weapons[0].splash).toBeGreaterThan(0);

    const ram = computeBlueprintStats([c(1, 1, 'base', 'frame_wood'), c(2, 1, 'base', 'frame_wood'), c(1, 1, 'top', 'piledriver'), c(2, 1, 'top', 'gearbox')]);
    expect(ram.issues).toEqual([]);
    expect(ram.weapons[0].rate).toBeGreaterThan(0);

    const base = [c(1, 1, 'base', 'frame_wood'), c(2, 1, 'base', 'frame_wood'), c(1, 2, 'base', 'frame_wood'), c(1, 1, 'top', 'crossbow'), c(2, 1, 'top', 'magazine'), c(1, 2, 'top', 'crank')];
    const plain = computeBlueprintStats(base);
    const spotted = computeBlueprintStats([...base, c(0, 1, 'base', 'frame_wood'), c(0, 1, 'top', 'rangefinder')]);
    expect(spotted.maxRange).toBeCloseTo(plain.maxRange + 1);
  });
});

describe('munitions logistics', () => {
  it('machines only fire what has been carted to the front', () => {
    const s = createInitialState('front');
    createOrder(s, s.blueprints[0].id, plot(s));
    advanceToBattle(s);
    const dry = structuredClone(s);
    dry.front.ammo = 0;
    dry.stock.ammo = 5000;
    const a = createBattle(dry);
    runBattleToEnd(a);
    expect(a.shooters.filter((x) => x.usesAmmo).reduce((n, x) => n + x.shots, 0)).toBe(0);
    const b = createBattle(s);
    runBattleToEnd(b);
    expect(b.shooters.filter((x) => x.usesAmmo).reduce((n, x) => n + x.shots, 0)).toBeGreaterThan(0);
  });

  it('field crews cart bolts out towards the target', () => {
    const s = createInitialState('convoy');
    createOrder(s, s.blueprints[0].id, plot(s));
    s.stock.ammo = 500;
    s.front.ammo = 0;
    const used = convoySystem(s, 2);
    expect(used).toBeGreaterThan(0);
    expect(s.front.ammo).toBeGreaterThan(0);
    expect(s.front.ammo).toBeLessThanOrEqual(ammoTargets(s).ammo);
  });

  it('rain spoils uncovered munitions at the front; oilcloth stops it', () => {
    const s = createInitialState('damp');
    s.calendar.month = 3;
    s.calendar.season = MONTH_SEASON[3];
    s.front.ammo = 1000;
    dampSystem(s);
    expect(s.front.ammo).toBeLessThan(1000);
    s.research.completed.push('oilcloth');
    const left = s.front.ammo;
    dampSystem(s);
    expect(s.front.ammo).toBe(left);
  });

  it('a v2 save moves its depot ammunition to the front', () => {
    const v3 = JSON.parse(serializeState(createInitialState('mig3')));
    const v2 = { ...v3, version: 2 };
    delete v2.front;
    delete v2.ammoPlan;
    delete v2.relics;
    v2.stock = { wood: 1, iron: 2, ore: 3, ammo: 77 };
    v2.salvage = { pool: 4 };
    const m = migrate(v2);
    expect(m.version).toBe(3);
    expect(m.front.ammo).toBe(77);
    expect(m.stock.ammo).toBe(0);
    expect(m.stock.steel).toBe(0);
    expect(m.salvage.focus).toBe('parts');
    expect(m.relics).toEqual([]);
  });

  it('saving a cannon blueprint needs the research (or a salvaged cannon)', () => {
    const s = createInitialState('locked');
    const cells = [c(1, 1, 'base', 'frame_wood'), c(2, 1, 'base', 'frame_wood'), c(1, 1, 'top', 'cannon'), c(2, 1, 'top', 'magazine')];
    expect(saveBlueprint(s, null, 'gun', cells).ok).toBe(false);
    s.componentInventory.cannon = 1;
    expect(saveBlueprint(s, null, 'gun', cells).ok).toBe(true);
  });
});

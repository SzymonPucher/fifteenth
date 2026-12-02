import { describe, expect, it } from 'vitest';
import { STARTER_BLUEPRINT, computeBlueprintStats } from '../src/sim/blueprint';
import type { BlueprintCell } from '../src/sim/types';

describe('machine creator validation', () => {
  it('the starter design is valid with sensible stats', () => {
    const s = computeBlueprintStats(STARTER_BLUEPRINT);
    expect(s.issues).toEqual([]);
    expect(s.valid).toBe(true);
    expect(s.dps).toBeGreaterThan(10);
    expect(s.bom.wood).toBeGreaterThan(0);
    expect(s.assemblyDays).toBeGreaterThanOrEqual(1);
  });

  it('flags floating parts, missing ammo and power', () => {
    const cells: BlueprintCell[] = [
      { x: 0, y: 0, layer: 'base', component: 'frame_wood' },
      { x: 0, y: 0, layer: 'top', component: 'crossbow' },
      { x: 3, y: 3, layer: 'top', component: 'magazine' },
    ];
    const s = computeBlueprintStats(cells);
    expect(s.valid).toBe(false);
    expect(s.issues.join(' ')).toMatch(/floating/);
    expect(s.issues.join(' ')).toMatch(/No power/);
    expect(s.issues.join(' ')).toMatch(/ammo path/);
  });

  it('detects disconnected structure', () => {
    const s = computeBlueprintStats([
      { x: 0, y: 0, layer: 'base', component: 'frame_wood' },
      { x: 2, y: 0, layer: 'base', component: 'frame_wood' },
    ]);
    expect(s.issues.join(' ')).toMatch(/not connected/);
  });

  it('pistons raise weapons for more range', () => {
    const flat = computeBlueprintStats(STARTER_BLUEPRINT);
    const raised = computeBlueprintStats(STARTER_BLUEPRINT.map((c) => (c.layer === 'base' && c.x === 3 ? { ...c, component: 'piston' } : c)));
    expect(raised.elevation).toBe(1);
    expect(raised.maxRange).toBeGreaterThan(flat.maxRange);
    expect(raised.weight).toBeGreaterThan(flat.weight);
  });
});

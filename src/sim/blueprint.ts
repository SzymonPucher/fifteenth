import { BALANCE } from '../data/balance';
import { COMPONENT_BY_ID } from '../data/components';
import type { ItemId } from '../data/items';
import type { BlueprintCell, BlueprintStats, WeaponStat } from './types';

export const CREATOR_SIZE = 5;

const key = (x: number, y: number) => `${x},${y}`;
const N4: [number, number][] = [[1, 0], [-1, 0], [0, 1], [0, -1]];

/** Pure: compute validity + all derived stats for a set of construction-grid cells. */
export function computeBlueprintStats(cells: BlueprintCell[]): BlueprintStats {
  const issues: string[] = [];
  const base = new Map<string, BlueprintCell>();
  const top = new Map<string, BlueprintCell>();
  for (const cell of cells) (cell.layer === 'base' ? base : top).set(key(cell.x, cell.y), cell);

  let weight = 0;
  let armor = 0;
  const bom: Partial<Record<ItemId, number>> = {};
  for (const cell of cells) {
    const def = COMPONENT_BY_ID[cell.component];
    if (!def) continue;
    weight += def.weight;
    armor += def.armor ?? 0;
    for (const [item, n] of Object.entries(def.cost) as [ItemId, number][]) bom[item] = (bom[item] ?? 0) + n;
  }

  if (cells.length === 0) issues.push('Empty blueprint.');

  // Structural: base cells form one connected group; every top piece sits on a base piece.
  if (base.size === 0 && cells.length > 0) issues.push('No structure: place frames or plating first.');
  if (base.size > 0) {
    const seen = new Set<string>();
    const first = base.keys().next().value as string;
    const stack = [first];
    seen.add(first);
    while (stack.length) {
      const [x, y] = stack.pop()!.split(',').map(Number);
      for (const [dx, dy] of N4) {
        const k = key(x + dx, y + dy);
        if (base.has(k) && !seen.has(k)) {
          seen.add(k);
          stack.push(k);
        }
      }
    }
    if (seen.size !== base.size) issues.push('Structure is not connected: all base pieces must touch.');
  }
  for (const [k, cell] of top) {
    if (!base.has(k)) issues.push(`${COMPONENT_BY_ID[cell.component]?.name ?? cell.component} is floating (needs a base piece under it).`);
  }

  // Power
  let powerSupply = 0;
  let powerDemand = 0;
  let shotDemand = 0;
  const weaponsCells: BlueprintCell[] = [];
  for (const cell of top.values()) {
    const def = COMPONENT_BY_ID[cell.component];
    if (!def) continue;
    powerSupply += def.power ?? 0;
    if (def.kind === 'weapon') {
      powerDemand += def.powerDraw ?? 0;
      if ((def.ammoType ?? 'ammo') !== 'none') shotDemand += def.fireRate ?? 0;
      weaponsCells.push(cell);
    }
  }
  if (weaponsCells.length === 0 && cells.length > 0) issues.push('No weapon.');
  if (weaponsCells.length > 0 && powerSupply === 0) issues.push('No power: add a hand crank.');

  // Ammo path: ammo components connected (4-neighbour, top layer) to a magazine form a feed network.
  const isAmmo = (c?: BlueprintCell) => !!c && COMPONENT_BY_ID[c.component]?.kind === 'ammo';
  const fed = new Set<string>();
  let feedRate = 0;
  {
    const visited = new Set<string>();
    for (const [k, cell] of top) {
      if (visited.has(k) || cell.component !== 'magazine') continue;
      // flood through ammo pieces from this magazine
      const stack = [k];
      visited.add(k);
      while (stack.length) {
        const cur = stack.pop()!;
        const c = top.get(cur)!;
        feedRate += COMPONENT_BY_ID[c.component].feedRate ?? 0;
        const [x, y] = cur.split(',').map(Number);
        for (const [dx, dy] of N4) {
          const nk = key(x + dx, y + dy);
          const n = top.get(nk);
          if (!n) continue;
          if (COMPONENT_BY_ID[n.component]?.kind === 'weapon') fed.add(nk);
          else if (isAmmo(n) && !visited.has(nk)) {
            visited.add(nk);
            stack.push(nk);
          }
        }
      }
    }
    // feeders not connected to any magazine contribute nothing
  }
  const needsAmmo = (w: BlueprintCell) => (COMPONENT_BY_ID[w.component].ammoType ?? 'ammo') !== 'none';
  for (const w of weaponsCells) {
    if (needsAmmo(w) && !fed.has(key(w.x, w.y))) issues.push(`${COMPONENT_BY_ID[w.component].name} has no ammo path (touch a magazine or feeder chain).`);
  }

  const powerFactor = powerDemand > 0 ? Math.min(1, powerSupply / powerDemand) : 1;
  const fedDemand = weaponsCells.filter((w) => needsAmmo(w) && fed.has(key(w.x, w.y))).reduce((s, w) => s + (COMPONENT_BY_ID[w.component].fireRate ?? 0), 0);
  const feedFactor = fedDemand > 0 ? Math.min(1, feedRate / fedDemand) : 0;

  const weapons: WeaponStat[] = [];
  let elevation = 0;
  for (const cell of base.values()) elevation = Math.max(elevation, COMPONENT_BY_ID[cell.component]?.lift ?? 0);
  for (const w of weaponsCells) {
    const def = COMPONENT_BY_ID[w.component];
    const under = base.get(key(w.x, w.y));
    const elev = under ? (COMPONENT_BY_ID[under.component]?.lift ?? 0) : 0;
    const ammoType = def.ammoType ?? 'ammo';
    const fedOk = ammoType === 'none' || fed.has(key(w.x, w.y));
    let bonus = 0;
    for (const [dx, dy] of N4) {
      const n = top.get(key(w.x + dx, w.y + dy));
      if (n) bonus += COMPONENT_BY_ID[n.component]?.rangeBonus ?? 0;
    }
    weapons.push({
      component: def.id,
      damage: def.damage! * (1 + elev * BALANCE.battle.elevationDamageBonus),
      rate: fedOk ? def.fireRate! * powerFactor * (ammoType === 'none' ? 1 : feedFactor) : 0,
      range: def.range! + elev * BALANCE.battle.elevationRangeBonus + Math.min(1, bonus),
      elevation: elev,
      ammoType,
      damageType: def.damageType ?? 'pierce',
      splash: def.splash ?? 0,
      minRange: def.minRange ?? 0,
      groundOnly: !!def.groundOnly,
    });
  }
  const dps = weapons.reduce((s, w) => s + w.damage * w.rate, 0);
  const maxRange = weapons.reduce((m, w) => Math.max(m, w.range), 0);
  const ammoPerMinute = weapons.filter((w) => w.ammoType === 'ammo').reduce((s, w) => s + w.rate * 60, 0);
  const shellsPerMinute = weapons.filter((w) => w.ammoType === 'shells').reduce((s, w) => s + w.rate * 60, 0);

  const valid = issues.length === 0;
  return {
    valid,
    issues,
    weight,
    dps: round2(dps),
    maxRange: round2(maxRange),
    elevation,
    powerSupply,
    powerDemand,
    feedRate,
    shotDemand,
    ammoPerMinute: Math.round(ammoPerMinute),
    shellsPerMinute: Math.round(shellsPerMinute),
    armor,
    weapons,
    bom,
    fabricateWork: round2(2 + weight * 0.25),
    transportWork: round2(Math.max(0.5, weight * 0.2)),
    assemblyDays: Math.min(3, Math.max(1, Math.ceil(weight / 14))),
    serviceWork: round2(weight * BALANCE.service.workPerWeight),
    serviceIron: Math.ceil(weight * BALANCE.service.ironPerWeight),
  };
}

function round2(n: number): number {
  return Math.round(n * 100) / 100;
}

/** A starter design the town already knows. */
export const STARTER_BLUEPRINT: BlueprintCell[] = [
  { x: 1, y: 2, layer: 'base', component: 'frame_wood' },
  { x: 2, y: 2, layer: 'base', component: 'frame_wood' },
  { x: 3, y: 2, layer: 'base', component: 'frame_wood' },
  { x: 2, y: 1, layer: 'base', component: 'frame_wood' },
  { x: 1, y: 2, layer: 'top', component: 'crank' },
  { x: 2, y: 2, layer: 'top', component: 'magazine' },
  { x: 3, y: 2, layer: 'top', component: 'crossbow' },
  { x: 2, y: 1, layer: 'top', component: 'crossbow' },
];

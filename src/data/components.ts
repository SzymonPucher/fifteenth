import type { Materials } from './items';

export type ComponentLayer = 'base' | 'top';
export type ComponentKind = 'structure' | 'elevation' | 'weapon' | 'ammo' | 'power' | 'mobility';

export interface ComponentDef {
  id: string;
  name: string;
  kind: ComponentKind;
  layer: ComponentLayer;
  weight: number;
  cost: Materials;
  /** Research id that unlocks it (undefined = unlocked from the start). */
  research?: string;
  color: number;
  // weapon
  damage?: number;
  fireRate?: number; // shots per second
  range?: number; // tiles
  powerDraw?: number;
  // power
  power?: number;
  // ammo handling
  feedRate?: number; // shots per second it can supply
  // elevation
  lift?: number;
  // durability
  armor?: number;
  description: string;
}

export const COMPONENTS: ComponentDef[] = [
  { id: 'frame_wood', name: 'Timber Frame', kind: 'structure', layer: 'base', weight: 2, cost: { wood: 2 }, color: 0x8a5a30, description: 'Cheap structural base. Everything stands on frames.' },
  { id: 'plate_iron', name: 'Iron Plating', kind: 'structure', layer: 'base', weight: 4, cost: { iron: 2 }, armor: 1, color: 0x6f7880, description: 'Heavy plated base; the machine wears slower.' },
  { id: 'piston', name: 'Piston Jack', kind: 'elevation', layer: 'base', weight: 5, cost: { iron: 3, wood: 1 }, lift: 1, research: 'pistons', color: 0x8c7a5a, description: 'Raises whatever sits on it one level: more range, fires over the line.' },
  { id: 'crossbow', name: 'Crossbow', kind: 'weapon', layer: 'top', weight: 3, cost: { wood: 2, iron: 1 }, damage: 7, fireRate: 1.0, range: 3.5, powerDraw: 1, color: 0xa0703a, description: 'Reliable bolt thrower.' },
  { id: 'ballista', name: 'Ballista', kind: 'weapon', layer: 'top', weight: 7, cost: { wood: 4, iron: 3 }, damage: 26, fireRate: 0.4, range: 5, powerDraw: 2, research: 'ballista', color: 0x7d5532, description: 'Slow, heavy, long reach. Good against brutes.' },
  { id: 'autogun', name: 'Rattle-gun', kind: 'weapon', layer: 'top', weight: 6, cost: { iron: 6 }, damage: 4, fireRate: 4, range: 3, powerDraw: 3, research: 'autogun', color: 0x50585f, description: 'Hand-cranked repeater. Eats ammunition.' },
  { id: 'crank', name: 'Hand Crank', kind: 'power', layer: 'top', weight: 1, cost: { wood: 1 }, power: 2, color: 0xb08850, description: 'An operator turns it. Powers 2.' },
  { id: 'gearbox', name: 'Flywheel Gearbox', kind: 'power', layer: 'top', weight: 4, cost: { iron: 3 }, power: 6, research: 'gearbox', color: 0x7a7f86, description: 'Stores momentum. Powers 6.' },
  { id: 'magazine', name: 'Magazine', kind: 'ammo', layer: 'top', weight: 1, cost: { wood: 1, iron: 1 }, feedRate: 2, color: 0xc9a14a, description: 'Must touch a weapon (or a feeder that does). Feeds 2 shots/s.' },
  { id: 'feeder', name: 'Belt Feeder', kind: 'ammo', layer: 'top', weight: 2, cost: { iron: 2 }, feedRate: 6, research: 'feeder', color: 0xd8b860, description: 'Chains ammo between neighbours. Feeds 6 shots/s.' },
];

export const COMPONENT_BY_ID: Record<string, ComponentDef> = Object.fromEntries(COMPONENTS.map((c) => [c.id, c]));

import type { AmmoType, Materials } from './items';

export type ComponentLayer = 'base' | 'top';
export type ComponentKind = 'structure' | 'elevation' | 'weapon' | 'ammo' | 'power' | 'utility' | 'mobility';
export type DamageType = 'pierce' | 'blunt' | 'blast';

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
  /** Mortars cannot drop shells closer than this. */
  minRange?: number;
  /** Blast radius in tiles (0 = single target). */
  splash?: number;
  powerDraw?: number;
  /** What the weapon fires. 'none' = melee, needs no ammunition path. */
  ammoType?: AmmoType | 'none';
  damageType?: DamageType;
  /** Cannot hit flyers (arcing shells, rams). */
  groundOnly?: boolean;
  // power
  power?: number;
  // ammo handling
  feedRate?: number; // shots per second it can supply
  // utility
  /** Extra range for weapons on the four neighbouring cells. */
  rangeBonus?: number;
  // elevation
  lift?: number;
  // durability
  armor?: number;
  description: string;
}

export const COMPONENTS: ComponentDef[] = [
  // base
  { id: 'frame_wood', name: 'Timber Frame', kind: 'structure', layer: 'base', weight: 2, cost: { wood: 2 }, color: 0x8a5a30, description: 'Cheap structural base. Everything stands on frames.' },
  { id: 'plate_iron', name: 'Iron Plating', kind: 'structure', layer: 'base', weight: 4, cost: { iron: 2 }, armor: 1, color: 0x6f7880, description: 'Heavy plated base; the machine wears slower.' },
  { id: 'plate_steel', name: 'Steel Plating', kind: 'structure', layer: 'base', weight: 5, cost: { steel: 2 }, armor: 3, research: 'steel', color: 0x5a6e7c, description: 'Rolled steel. Brutes and hounds barely dent it.' },
  { id: 'piston', name: 'Piston Jack', kind: 'elevation', layer: 'base', weight: 5, cost: { iron: 3, wood: 1 }, lift: 1, research: 'pistons', color: 0x8c7a5a, description: 'Raises whatever sits on it one level: more range, fires over the line.' },
  // weapons
  { id: 'crossbow', name: 'Crossbow', kind: 'weapon', layer: 'top', weight: 3, cost: { wood: 2, iron: 1 }, damage: 7, fireRate: 1.0, range: 3.5, powerDraw: 1, ammoType: 'ammo', damageType: 'pierce', color: 0xa0703a, description: 'Reliable bolt thrower. Pierce.' },
  { id: 'ballista', name: 'Ballista', kind: 'weapon', layer: 'top', weight: 7, cost: { wood: 4, iron: 3 }, damage: 26, fireRate: 0.4, range: 5, powerDraw: 2, ammoType: 'ammo', damageType: 'pierce', research: 'ballista', color: 0x7d5532, description: 'Slow, heavy, long reach. Pierce.' },
  { id: 'autogun', name: 'Rattle-gun', kind: 'weapon', layer: 'top', weight: 6, cost: { iron: 6 }, damage: 4, fireRate: 4, range: 3, powerDraw: 3, ammoType: 'ammo', damageType: 'pierce', research: 'autogun', color: 0x50585f, description: 'Hand-cranked repeater. Eats bolts. Pierce.' },
  { id: 'piledriver', name: 'Pile Driver', kind: 'weapon', layer: 'top', weight: 7, cost: { iron: 4, wood: 2 }, damage: 30, fireRate: 0.6, range: 1.6, powerDraw: 4, ammoType: 'none', damageType: 'blunt', groundOnly: true, research: 'piledriver', color: 0x6a5a48, description: 'A steam ram that slams whatever walks past. Needs no ammunition, only power and a plot right by the road. Blunt: armour counts half.' },
  { id: 'cannon', name: 'Field Cannon', kind: 'weapon', layer: 'top', weight: 9, cost: { steel: 3, parts: 2 }, damage: 34, fireRate: 0.5, range: 4.5, splash: 0.9, powerDraw: 3, ammoType: 'shells', damageType: 'blast', research: 'cannon', color: 0x3e464c, description: 'Fires shells that burst among the crowd. Blast: shrugs off armour.' },
  { id: 'mortar', name: 'Mortar', kind: 'weapon', layer: 'top', weight: 8, cost: { steel: 2, parts: 2, wood: 2 }, damage: 26, fireRate: 0.35, range: 7, minRange: 2, splash: 1.4, powerDraw: 2, ammoType: 'shells', damageType: 'blast', groundOnly: true, research: 'mortar', color: 0x4a4038, description: 'Lobs shells far down the road. Wide blast, cannot hit anything closer than 2 tiles or in the air.' },
  // power
  { id: 'crank', name: 'Hand Crank', kind: 'power', layer: 'top', weight: 1, cost: { wood: 1 }, power: 2, color: 0xb08850, description: 'An operator turns it. Powers 2.' },
  { id: 'gearbox', name: 'Flywheel Gearbox', kind: 'power', layer: 'top', weight: 4, cost: { iron: 3 }, power: 6, research: 'gearbox', color: 0x7a7f86, description: 'Stores momentum. Powers 6.' },
  { id: 'boiler', name: 'Steam Boiler', kind: 'power', layer: 'top', weight: 6, cost: { steel: 2, parts: 1 }, power: 12, research: 'boiler', color: 0x8a4a32, description: 'Coal-fired pressure. Powers 12.' },
  // ammo handling
  { id: 'magazine', name: 'Magazine', kind: 'ammo', layer: 'top', weight: 1, cost: { wood: 1, iron: 1 }, feedRate: 2, color: 0xc9a14a, description: 'Must touch a weapon (or a feeder that does). Feeds 2 shots/s.' },
  { id: 'feeder', name: 'Belt Feeder', kind: 'ammo', layer: 'top', weight: 2, cost: { iron: 2 }, feedRate: 6, research: 'feeder', color: 0xd8b860, description: 'Chains ammo between neighbours. Feeds 6 shots/s.' },
  { id: 'hoist', name: 'Shell Hoist', kind: 'ammo', layer: 'top', weight: 3, cost: { iron: 1, parts: 2 }, feedRate: 3, research: 'cannon', color: 0x9a6a3a, description: 'Chain hoist between neighbours. Feeds 3 shots/s and lets heavy guns sit further from the magazine.' },
  // utility
  { id: 'rangefinder', name: 'Range-finder', kind: 'utility', layer: 'top', weight: 1, cost: { iron: 1, parts: 1 }, rangeBonus: 1, research: 'optics', color: 0xb8c0a0, description: 'Brass optics: weapons on the four neighbouring cells reach 1 tile further.' },
];

export const COMPONENT_BY_ID: Record<string, ComponentDef> = Object.fromEntries(COMPONENTS.map((c) => [c.id, c]));

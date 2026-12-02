import type { DamageType } from './components';
import type { Season } from './seasons';

export interface EnemyAbility {
  /** spawn: births `count` of `enemy` every `every` s. heal: mends allies within `radius`.
   *  chill: machines within `radius` fire at half rate. split: bursts into `count` of `enemy` on death.
   *  regen: mends itself. */
  kind: 'spawn' | 'heal' | 'chill' | 'split' | 'regen';
  every?: number;
  count?: number;
  enemy?: string;
  radius?: number;
  amount?: number; // hp/s for heal & regen
}

export interface SeasonalShift {
  hp?: number; // multiplier
  speed?: number; // multiplier
  armor?: number; // additive
  resist?: Partial<Record<DamageType, number>>;
  ability?: EnemyAbility;
  note: string;
}

export interface EnemyDef {
  id: string;
  name: string;
  hp: number;
  speed: number; // tiles per second
  armor: number; // flat damage reduction per hit
  hearthDamage: number;
  salvage: number; // salvage points left behind
  size: number;
  color: number;
  /** Damage per second dealt to machines it walks past (within ~1 tile). */
  machineDps: number;
  /** Damage per second dealt to a blockade it is stuck behind. */
  breakDps: number;
  /** Flyers pass over blockades and pits. */
  flies?: boolean;
  boss?: 'major' | 'lesser';
  /** Damage multiplier per damage type (missing = 1). */
  resist?: Partial<Record<DamageType, number>>;
  ability?: EnemyAbility;
  /** Behaviour that only shows in some seasons. */
  seasonal?: Partial<Record<Season, SeasonalShift>>;
  /** Components the search party is more likely to find among its remains. */
  drops?: string[];
  /** Relic a boss leaves behind. */
  relic?: string;
  description: string;
}

export const ENEMIES: Record<string, EnemyDef> = {
  skitter: { id: 'skitter', name: 'Skitterling', hp: 14, speed: 1.7, armor: 0, hearthDamage: 1, salvage: 1, size: 0.5, color: 0x3b3328, machineDps: 0, breakDps: 2, drops: ['magazine', 'crank'],
    seasonal: { summer: { speed: 1.15, note: 'Summer heat: 15% faster.' } },
    description: 'Fast swarming vermin. Summer brings them in floods.' },
  hound: { id: 'hound', name: 'Ember-hound', hp: 42, speed: 1.15, armor: 1, hearthDamage: 3, salvage: 3, size: 0.75, color: 0x6b2e1e, machineDps: 0.5, breakDps: 5, drops: ['crossbow', 'feeder'],
    seasonal: { winter: { speed: 0.85, note: 'Its embers gutter in the snow: slower.' }, summer: { hp: 1.1, note: 'Blazing: 10% tougher.' } },
    description: 'Smouldering pack hunter.' },
  brute: { id: 'brute', name: 'Bark-brute', hp: 170, speed: 0.6, armor: 3, hearthDamage: 9, salvage: 8, size: 1.15, color: 0x3d2f26, machineDps: 2, breakDps: 22, drops: ['plate_iron', 'piston', 'gearbox'],
    resist: { blunt: 0.8 },
    description: 'Slow, armoured, tears through barricades.' },
  wight: { id: 'wight', name: 'Frost-wight', hp: 75, speed: 0.7, armor: 3, hearthDamage: 4, salvage: 5, size: 0.9, color: 0xb8c8d4, machineDps: 1, breakDps: 6, drops: ['ballista', 'plate_iron'],
    resist: { pierce: 0.85 },
    seasonal: { winter: { ability: { kind: 'regen', amount: 1.5 }, note: 'Winter: the cold knits it back together (regenerates).' } },
    description: 'Winter’s walking cold. Heavily armoured: light bolts glance off.' },
  crawler: { id: 'crawler', name: 'Mire-crawler', hp: 34, speed: 0.95, armor: 2, hearthDamage: 2, salvage: 2, size: 0.7, color: 0x4a5a3a, machineDps: 0.8, breakDps: 8, drops: ['frame_wood', 'magazine'],
    seasonal: { autumn: { armor: 1, note: 'Mud-caked: +1 armour.' }, spring: { armor: 1, note: 'Mud-caked: +1 armour.' } },
    description: 'Autumn and spring mud-things that gnaw at wood.' },
  moth: { id: 'moth', name: 'Lantern-moth', hp: 18, speed: 1.4, armor: 0, hearthDamage: 2, salvage: 1, size: 0.6, color: 0xd8c890, machineDps: 0, breakDps: 0, flies: true, drops: ['rangefinder'],
    seasonal: { spring: { resist: { blast: 0.5 }, note: 'Spring swarms scatter from blasts (half blast damage).' } },
    description: 'Drawn to the forge-light. Flies over blockades.' },
  shellback: { id: 'shellback', name: 'Shellback', hp: 120, speed: 0.55, armor: 5, hearthDamage: 6, salvage: 6, size: 1.05, color: 0x5a5448, machineDps: 1, breakDps: 14, drops: ['plate_steel', 'plate_iron'],
    resist: { pierce: 0.6, blast: 1.4 },
    seasonal: { winter: { armor: 1, note: 'Frozen shell: +1 armour.' } },
    description: 'A walking carapace. Bolts skid off; shells crack it open.' },
  gnawer: { id: 'gnawer', name: 'Gnawer', hp: 30, speed: 1.3, armor: 0, hearthDamage: 2, salvage: 2, size: 0.6, color: 0x6a5a3a, machineDps: 1.5, breakDps: 40, drops: ['feeder', 'hoist'],
    description: 'Sapper vermin that chew through blockades and machine legs alike.' },
  kite: { id: 'kite', name: 'Carrion Kite', hp: 45, speed: 1.2, armor: 1, hearthDamage: 3, salvage: 3, size: 0.75, color: 0x3a3030, machineDps: 0, breakDps: 0, flies: true, drops: ['rangefinder', 'crossbow'],
    resist: { blast: 0.7 },
    description: 'Big-winged scavenger. Flies over blockades; mortars cannot touch it.' },
  thornback: { id: 'thornback', name: 'Thornback', hp: 90, speed: 0.75, armor: 2, hearthDamage: 5, salvage: 5, size: 1.0, color: 0x4a3a2a, machineDps: 1, breakDps: 12, drops: ['autogun', 'gearbox'],
    ability: { kind: 'split', count: 4, enemy: 'skitter' },
    description: 'A brood-sack on legs: bursts into four skitterlings when it dies.' },
  mirewitch: { id: 'mirewitch', name: 'Mire-witch', hp: 60, speed: 0.7, armor: 1, hearthDamage: 4, salvage: 6, size: 0.85, color: 0x5a6a4a, machineDps: 0, breakDps: 6, drops: ['boiler', 'magazine'],
    ability: { kind: 'heal', radius: 2, amount: 4 },
    description: 'Walks among the Procession and mends their wounds. Kill her first.' },

  // --- bosses ---
  antlered: { id: 'antlered', name: 'The Antlered One', hp: 900, speed: 0.42, armor: 6, hearthDamage: 30, salvage: 40, size: 1.9, color: 0x2a221c, machineDps: 6, breakDps: 60, boss: 'major', relic: 'antler_crown', drops: ['ballista', 'piston', 'cannon'],
    description: 'Every third month (from the sixth) something old walks at the head of the Procession.' },
  broodmother: { id: 'broodmother', name: 'The Brood-Mother', hp: 380, speed: 0.5, armor: 2, hearthDamage: 15, salvage: 20, size: 1.6, color: 0x4a3828, machineDps: 3, breakDps: 30, boss: 'lesser', relic: 'brood_sac',
    ability: { kind: 'spawn', every: 7, count: 3, enemy: 'skitter' }, drops: ['autogun', 'feeder'],
    description: 'Summer’s boss: births skitterlings as she walks.' },
  reeve: { id: 'reeve', name: 'The Hollow Reeve', hp: 420, speed: 0.55, armor: 3, hearthDamage: 15, salvage: 20, size: 1.5, color: 0x5a4a32, machineDps: 2, breakDps: 30, boss: 'lesser', relic: 'reeve_lantern',
    resist: { pierce: 0.8 }, ability: { kind: 'heal', radius: 2.5, amount: 6 }, drops: ['rangefinder', 'boiler'],
    description: 'Autumn’s boss: a lantern-bearer that mends everything near it.' },
  colossus: { id: 'colossus', name: 'Rime Colossus', hp: 600, speed: 0.35, armor: 7, hearthDamage: 20, salvage: 24, size: 1.8, color: 0xa8bccc, machineDps: 4, breakDps: 45, boss: 'lesser', relic: 'rime_heart',
    resist: { pierce: 0.6, blast: 1.3 }, ability: { kind: 'chill', radius: 2.2 }, drops: ['plate_steel', 'cannon'],
    description: 'Winter’s boss: machines near it freeze up and fire at half pace. Shells crack it.' },
  wyrm: { id: 'wyrm', name: 'Flood-Wyrm', hp: 360, speed: 0.9, armor: 2, hearthDamage: 15, salvage: 20, size: 1.6, color: 0x3a5a5a, machineDps: 3, breakDps: 120, boss: 'lesser', relic: 'wyrm_scale',
    resist: { blunt: 0.5 }, drops: ['mortar', 'hoist'],
    description: 'Spring’s boss: fast, and it bursts barricades like a flood.' },
};

export interface WaveGroup {
  enemy: string;
  base: number;
  perMonth: number;
  /** Spawn window, seconds from battle start. */
  from: number;
  to: number;
  /** Months survived before this group appears. */
  minMonth?: number;
}

export const WAVE_TEMPLATES: Record<string, WaveGroup[]> = {
  summer: [
    { enemy: 'skitter', base: 12, perMonth: 5, from: 2, to: 50 },
    { enemy: 'hound', base: 3, perMonth: 2.5, from: 15, to: 70 },
    { enemy: 'brute', base: 0, perMonth: 0.75, from: 40, to: 90, minMonth: 1 },
    { enemy: 'thornback', base: -1, perMonth: 0.4, from: 30, to: 95, minMonth: 4 },
    { enemy: 'skitter', base: 6, perMonth: 4, from: 80, to: 110 },
  ],
  autumn: [
    { enemy: 'crawler', base: 6, perMonth: 2.5, from: 2, to: 60 },
    { enemy: 'hound', base: 4, perMonth: 2, from: 10, to: 70 },
    { enemy: 'kite', base: -1, perMonth: 0.6, from: 20, to: 80, minMonth: 3 },
    { enemy: 'skitter', base: 6, perMonth: 2.5, from: 30, to: 90 },
    { enemy: 'gnawer', base: 0, perMonth: 0.5, from: 15, to: 70, minMonth: 2 },
    { enemy: 'shellback', base: -1, perMonth: 0.35, from: 40, to: 100, minMonth: 3 },
    { enemy: 'brute', base: 0, perMonth: 0.8, from: 50, to: 100, minMonth: 1 },
  ],
  winter: [
    { enemy: 'wight', base: 4, perMonth: 2.2, from: 2, to: 80 },
    { enemy: 'brute', base: 1, perMonth: 0.8, from: 30, to: 110 },
    { enemy: 'shellback', base: -1, perMonth: 0.4, from: 20, to: 100, minMonth: 3 },
    { enemy: 'kite', base: -1, perMonth: 0.4, from: 30, to: 90, minMonth: 4 },
    { enemy: 'hound', base: 2, perMonth: 1.5, from: 20, to: 90 },
    { enemy: 'skitter', base: 0, perMonth: 2, from: 40, to: 100, minMonth: 3 },
  ],
  spring: [
    { enemy: 'moth', base: 6, perMonth: 2.5, from: 5, to: 60 },
    { enemy: 'crawler', base: 4, perMonth: 2, from: 2, to: 70 },
    { enemy: 'gnawer', base: 0, perMonth: 0.6, from: 10, to: 60, minMonth: 2 },
    { enemy: 'mirewitch', base: -1, perMonth: 0.35, from: 25, to: 90, minMonth: 3 },
    { enemy: 'skitter', base: 8, perMonth: 3, from: 20, to: 90 },
    { enemy: 'hound', base: 1, perMonth: 1.5, from: 40, to: 100 },
  ],
};

/** The major boss leads the Procession every third month (from the sixth). */
export const BOSS = { enemy: 'antlered', everyMonths: 3, firstMonthIndex: 5, hpPerMonth: 0.06, at: 45 };

/** In the other months (from the third), the season's own lesser boss walks. */
export const LESSER_BOSS = { firstMonthIndex: 3, hpPerMonth: 0.05, at: 55, bySeason: { summer: 'broodmother', autumn: 'reeve', winter: 'colossus', spring: 'wyrm' } as Record<Season, string> };

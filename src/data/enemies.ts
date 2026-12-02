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
  boss?: boolean;
  description: string;
}

export const ENEMIES: Record<string, EnemyDef> = {
  skitter: { id: 'skitter', name: 'Skitterling', hp: 14, speed: 1.7, armor: 0, hearthDamage: 1, salvage: 1, size: 0.5, color: 0x3b3328, machineDps: 0, breakDps: 2, description: 'Fast swarming vermin. Summer brings them in floods.' },
  hound: { id: 'hound', name: 'Ember-hound', hp: 42, speed: 1.15, armor: 1, hearthDamage: 3, salvage: 3, size: 0.75, color: 0x6b2e1e, machineDps: 0.5, breakDps: 5, description: 'Smouldering pack hunter.' },
  brute: { id: 'brute', name: 'Bark-brute', hp: 170, speed: 0.6, armor: 3, hearthDamage: 9, salvage: 8, size: 1.15, color: 0x3d2f26, machineDps: 2, breakDps: 22, description: 'Slow, armoured, tears through barricades.' },
  wight: { id: 'wight', name: 'Frost-wight', hp: 75, speed: 0.7, armor: 3, hearthDamage: 4, salvage: 5, size: 0.9, color: 0xb8c8d4, machineDps: 1, breakDps: 6, description: 'Winter’s walking cold. Heavily armoured: light bolts glance off.' },
  crawler: { id: 'crawler', name: 'Mire-crawler', hp: 34, speed: 0.95, armor: 2, hearthDamage: 2, salvage: 2, size: 0.7, color: 0x4a5a3a, machineDps: 0.8, breakDps: 8, description: 'Autumn and spring mud-things that gnaw at wood.' },
  moth: { id: 'moth', name: 'Lantern-moth', hp: 18, speed: 1.4, armor: 0, hearthDamage: 2, salvage: 1, size: 0.6, color: 0xd8c890, machineDps: 0, breakDps: 0, flies: true, description: 'Drawn to the forge-light. Flies over blockades.' },
  antlered: { id: 'antlered', name: 'The Antlered One', hp: 900, speed: 0.42, armor: 6, hearthDamage: 30, salvage: 40, size: 1.9, color: 0x2a221c, machineDps: 6, breakDps: 60, boss: true, description: 'Every third month (from the sixth) something old walks at the head of the Procession.' },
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
    { enemy: 'skitter', base: 6, perMonth: 4, from: 80, to: 110 },
  ],
  autumn: [
    { enemy: 'crawler', base: 6, perMonth: 2.5, from: 2, to: 60 },
    { enemy: 'hound', base: 4, perMonth: 2, from: 10, to: 70 },
    { enemy: 'skitter', base: 6, perMonth: 2.5, from: 30, to: 90 },
    { enemy: 'brute', base: 0, perMonth: 0.8, from: 50, to: 100, minMonth: 1 },
  ],
  winter: [
    { enemy: 'wight', base: 4, perMonth: 1.6, from: 2, to: 80 },
    { enemy: 'brute', base: 1, perMonth: 0.6, from: 30, to: 110 },
    { enemy: 'hound', base: 2, perMonth: 1, from: 20, to: 90 },
  ],
  spring: [
    { enemy: 'moth', base: 6, perMonth: 2.5, from: 5, to: 60 },
    { enemy: 'crawler', base: 4, perMonth: 2, from: 2, to: 70 },
    { enemy: 'skitter', base: 8, perMonth: 3, from: 20, to: 90 },
    { enemy: 'hound', base: 1, perMonth: 1.5, from: 40, to: 100 },
  ],
};

/** A boss leads the Procession every third month (from the third month on). */
export const BOSS = { enemy: 'antlered', everyMonths: 3, firstMonthIndex: 5, hpPerMonth: 0.06, at: 45 };

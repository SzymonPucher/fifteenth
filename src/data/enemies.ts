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
  /** Damage per second dealt to machines it walks past (within 1 tile). */
  machineDps: number;
}

export const ENEMIES: Record<string, EnemyDef> = {
  skitter: { id: 'skitter', name: 'Skitterling', hp: 14, speed: 1.7, armor: 0, hearthDamage: 1, salvage: 1, size: 0.5, color: 0x3b3328, machineDps: 0 },
  hound: { id: 'hound', name: 'Ember-hound', hp: 42, speed: 1.15, armor: 1, hearthDamage: 3, salvage: 3, size: 0.75, color: 0x6b2e1e, machineDps: 0.5 },
  brute: { id: 'brute', name: 'Bark-brute', hp: 170, speed: 0.6, armor: 3, hearthDamage: 9, salvage: 8, size: 1.15, color: 0x3d2f26, machineDps: 2 },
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
};

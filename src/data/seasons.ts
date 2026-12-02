export type Season = 'winter' | 'spring' | 'summer' | 'autumn';
export type Weather = 'snow' | 'rain' | 'leaves' | 'motes';

export interface SeasonDef {
  name: string;
  /** Multiplier on manual & engineering work (research, factory labour, workshop, service). */
  labor: number;
  /** Multiplier on outdoor on-site assembly (frost slows it). */
  assembly: number;
  /** Multiplier on hauling (snow and mud choke heavy transport). */
  transport: number;
  /** Multiplier on farm output. */
  farming: number;
  /** Enemy wave template key. */
  waveTemplate: string;
  /** Seasonal shift applied to every enemy in the Procession. */
  enemy: { hp: number; speed: number; armor: number };
  weather: Weather;
  /** Colour grade applied to the world (tint). */
  tint: number;
  sky: number;
}

/** Month index (0 = Jan) -> season. */
export const MONTH_SEASON: Season[] = [
  'winter', 'winter', 'spring', 'spring', 'spring', 'summer',
  'summer', 'summer', 'autumn', 'autumn', 'autumn', 'winter',
];

export const MONTH_NAMES = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
];

export const SEASONS: Record<Season, SeasonDef> = {
  winter: {
    name: 'Winter', labor: 0.8, assembly: 0.6, transport: 0.55, farming: 0.25, waveTemplate: 'winter',
    enemy: { hp: 1.2, speed: 0.8, armor: 1 }, weather: 'snow', tint: 0xdfe8f2, sky: 0x9aa8b8,
  },
  spring: {
    name: 'Spring', labor: 0.95, assembly: 0.9, transport: 0.75, farming: 0.9, waveTemplate: 'spring',
    enemy: { hp: 1.0, speed: 1.0, armor: 0 }, weather: 'rain', tint: 0xe6f0da, sky: 0xb5c4a0,
  },
  summer: {
    name: 'Summer', labor: 1.0, assembly: 1.0, transport: 1.0, farming: 1.2, waveTemplate: 'summer',
    enemy: { hp: 1.0, speed: 1.15, armor: 0 }, weather: 'motes', tint: 0xfff2d8, sky: 0xd9c9a3,
  },
  autumn: {
    name: 'Autumn', labor: 0.95, assembly: 0.85, transport: 0.8, farming: 1.0, waveTemplate: 'autumn',
    enemy: { hp: 1.1, speed: 1.0, armor: 0 }, weather: 'leaves', tint: 0xf6dcbc, sky: 0xbf9f7a,
  },
};

export type Season = 'winter' | 'spring' | 'summer' | 'autumn';

export interface SeasonDef {
  name: string;
  /** Multiplier on all manual & engineering work (research, production, assembly, service). */
  labor: number;
  /** Multiplier on transport work speed (winter hauling is hard). */
  transport: number;
  /** Multiplier on farm output. */
  farming: number;
  /** Enemy wave template key. */
  waveTemplate: string;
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

// MVP: only summer is tuned; the others use summer enemies with labor tweaks.
export const SEASONS: Record<Season, SeasonDef> = {
  summer: { name: 'Summer', labor: 1.0, transport: 1.0, farming: 1.2, waveTemplate: 'summer', tint: 0xfff2d8, sky: 0xd9c9a3 },
  autumn: { name: 'Autumn', labor: 0.95, transport: 0.9, farming: 0.9, waveTemplate: 'summer', tint: 0xf4dcc0, sky: 0xbf9f7a },
  winter: { name: 'Winter', labor: 0.75, transport: 0.6, farming: 0.3, waveTemplate: 'summer', tint: 0xdde6f0, sky: 0x9aa8b8 },
  spring: { name: 'Spring', labor: 0.95, transport: 0.85, farming: 1.0, waveTemplate: 'summer', tint: 0xe8f0dc, sky: 0xb5c4a0 },
};

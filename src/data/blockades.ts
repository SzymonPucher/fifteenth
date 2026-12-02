import type { Materials } from './items';
import type { Season } from './seasons';

export interface BlockadeDef {
  id: string;
  name: string;
  cost: Materials;
  buildDays: number;
  hp: number;
  /** true: enemies stop and must break it. false: a trap they wade through slowly. */
  blocks: boolean;
  /** Speed multiplier for enemies inside a trap. */
  slow?: number;
  /** Max-HP multiplier per season (0 = cannot exist that season). */
  seasonHp?: Partial<Record<Season, number>>;
  research?: string;
  color: number;
  description: string;
}

export const BLOCKADES: Record<string, BlockadeDef> = {
  barricade: { id: 'barricade', name: 'Timber Barricade', cost: { wood: 10 }, buildDays: 1, hp: 160, blocks: true, color: 0x8a5a30, description: 'Stops the march until it is broken. Buys dwell time inside your firing arcs.' },
  tangle: { id: 'tangle', name: 'Felled-log Tangle', cost: { wood: 18 }, buildDays: 2, hp: 320, blocks: true, seasonHp: { autumn: 1.25, spring: 1.15 }, color: 0x5a4028, description: 'Heavier. Wet seasons swell the logs (stronger in autumn/spring).' },
  pit: { id: 'pit', name: 'Pit Trap', cost: { wood: 3, iron: 2 }, buildDays: 1, hp: 240, blocks: false, slow: 0.35, color: 0x3a2a1a, description: 'Does not stop them, but they wade through at a third of their pace.' },
  ice_dam: { id: 'ice_dam', name: 'Ice Dam', cost: { wood: 4 }, buildDays: 1, hp: 480, blocks: true, seasonHp: { winter: 1, spring: 0, summer: 0, autumn: 0 }, research: 'icedams', color: 0xb8d4e8, description: 'Flood the road and let it freeze. Very strong, winter only: melts in spring.' },
};

export function blockadeMaxHp(def: BlockadeDef, season: Season): number {
  const m = def.seasonHp?.[season] ?? 1;
  return Math.round(def.hp * m);
}

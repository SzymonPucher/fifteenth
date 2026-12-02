import type { ItemId, Materials } from './items';

export type BuildingId = 'depot' | 'workshop' | 'mine' | 'lumber' | 'smelter' | 'ammo_press' | 'drill' | 'sawmill';

export interface RecipeDef {
  inputs: Partial<Record<ItemId, number>>;
  outputs: Partial<Record<ItemId, number>>;
  /** How many times the recipe can run per day at full staffing. */
  cyclesPerDay: number;
}

export interface BuildingDef {
  id: BuildingId;
  name: string;
  footprint: [number, number];
  cost: Materials;
  /** Fighters (manual labour) needed for full speed. 0 = no staffing. */
  workers: number;
  recipe?: RecipeDef;
  /** Terrain that must lie under at least one footprint tile. */
  requiresTerrain?: 'ore' | 'forest';
  buildable: boolean;
  research?: string;
  color: number;
  roof: number;
  description: string;
}

export const BUILDINGS: Record<BuildingId, BuildingDef> = {
  depot: { id: 'depot', name: 'Depot', footprint: [2, 2], cost: {}, workers: 0, buildable: false, color: 0x6b5a48, roof: 0x8c3b2a, description: 'Town stockpile. Conveyors deliver into it and pull from it.' },
  workshop: { id: 'workshop', name: 'Engineers’ Workshop', footprint: [2, 2], cost: {}, workers: 0, buildable: false, color: 0x5e5448, roof: 0x3f5a6b, description: 'Engineers fabricate machine orders here from depot materials.' },
  mine: { id: 'mine', name: 'Hand Mine', footprint: [2, 2], cost: { wood: 6 }, workers: 2, requiresTerrain: 'ore', buildable: true, recipe: { inputs: {}, outputs: { ore: 2 }, cyclesPerDay: 4 }, color: 0x5a4c40, roof: 0x4a3a30, description: 'Fighters dig ore by hand. Must sit on an ore seam.' },
  lumber: { id: 'lumber', name: 'Lumber Camp', footprint: [2, 2], cost: { wood: 2 }, workers: 2, requiresTerrain: 'forest', buildable: true, recipe: { inputs: {}, outputs: { wood: 2 }, cyclesPerDay: 4 }, color: 0x6a5230, roof: 0x4f6b38, description: 'Fells timber. Must touch the woods.' },
  smelter: { id: 'smelter', name: 'Bloomery Smelter', footprint: [2, 2], cost: { wood: 8 }, workers: 1, buildable: true, recipe: { inputs: { ore: 2 }, outputs: { iron: 1 }, cyclesPerDay: 5 }, color: 0x6e4a3a, roof: 0x3a2e2a, description: '2 ore → 1 iron.' },
  drill: { id: 'drill', name: 'Steam Drill', footprint: [2, 2], cost: { wood: 6, iron: 18 }, workers: 0, requiresTerrain: 'ore', research: 'automation', buildable: true, recipe: { inputs: {}, outputs: { ore: 3 }, cyclesPerDay: 5 }, color: 0x4f4a48, roof: 0x5a5f66, description: 'Automated ore extraction. Needs no Fighters. Must sit on an ore seam.' },
  sawmill: { id: 'sawmill', name: 'Saw Mill', footprint: [2, 2], cost: { wood: 8, iron: 12 }, workers: 0, requiresTerrain: 'forest', research: 'automation', buildable: true, recipe: { inputs: {}, outputs: { wood: 3 }, cyclesPerDay: 5 }, color: 0x6a5230, roof: 0x5a5f66, description: 'Automated timber. Needs no Fighters. Must touch the woods.' },
  ammo_press: { id: 'ammo_press', name: 'Ammunition Press', footprint: [2, 2], cost: { wood: 4, iron: 6 }, workers: 1, buildable: true, recipe: { inputs: { iron: 1 }, outputs: { ammo: 6 }, cyclesPerDay: 5 }, color: 0x5c5650, roof: 0x7a5a2a, description: '1 iron → 6 ammunition.' },
};

export const BUILDABLE: BuildingDef[] = Object.values(BUILDINGS).filter((b) => b.buildable);

import type { ItemId, Materials } from './items';

export type BuildingId =
  | 'depot' | 'workshop'
  | 'mine' | 'lumber' | 'kiln' | 'smelter' | 'ammo_press'
  | 'machine_shop' | 'steelworks' | 'shell_foundry'
  | 'drill' | 'sawmill' | 'blast_furnace' | 'cartridge_works'
  | 'assembly_hall' | 'welding_shop';

export interface RecipeDef {
  inputs: Partial<Record<ItemId, number>>;
  outputs: Partial<Record<ItemId, number>>;
  /** How many times the recipe can run per day at full staffing. */
  cyclesPerDay: number;
}

export type BuildingTier = 'core' | 'manual' | 'automated' | 'support';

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
  /** Manual buildings eat Fighter labour; automated ones replace it. */
  tier: BuildingTier;
  /** The manual building this one automates (for the factory panel). */
  replaces?: BuildingId;
  /** Smoke stack drawn on the roof. */
  chimney?: boolean;
  color: number;
  roof: number;
  description: string;
}

const B = (d: BuildingDef) => d;

export const BUILDINGS: Record<BuildingId, BuildingDef> = {
  depot: B({ id: 'depot', name: 'Depot', footprint: [2, 2], cost: {}, workers: 0, buildable: false, tier: 'core', color: 0x6b5a48, roof: 0x8c3b2a, description: 'Town stockpile. Conveyors deliver into it and pull from it.' }),
  workshop: B({ id: 'workshop', name: 'Engineers’ Workshop', footprint: [2, 2], cost: {}, workers: 0, buildable: false, tier: 'core', color: 0x5e5448, roof: 0x3f5a6b, description: 'Engineers fabricate machine orders here from depot materials.' }),

  // --- manual (Fighters' labour) ---
  mine: B({ id: 'mine', name: 'Hand Mine', footprint: [2, 2], cost: { wood: 6 }, workers: 2, requiresTerrain: 'ore', buildable: true, tier: 'manual', recipe: { inputs: {}, outputs: { ore: 2 }, cyclesPerDay: 4 }, color: 0x5a4c40, roof: 0x4a3a30, description: 'Fighters dig ore by hand. Must sit on an ore seam.' }),
  lumber: B({ id: 'lumber', name: 'Lumber Camp', footprint: [2, 2], cost: { wood: 2 }, workers: 2, requiresTerrain: 'forest', buildable: true, tier: 'manual', recipe: { inputs: {}, outputs: { wood: 2 }, cyclesPerDay: 4 }, color: 0x6a5230, roof: 0x4f6b38, description: 'Fells timber. Must touch the woods.' }),
  kiln: B({ id: 'kiln', name: 'Charcoal Kiln', footprint: [2, 2], cost: { wood: 6 }, workers: 1, buildable: true, tier: 'manual', chimney: true, recipe: { inputs: { wood: 2 }, outputs: { coal: 1 }, cyclesPerDay: 5 }, color: 0x5a4a3e, roof: 0x2e2a28, description: '2 timber → 1 charcoal. Fuel for steel and shells.' }),
  smelter: B({ id: 'smelter', name: 'Bloomery Smelter', footprint: [2, 2], cost: { wood: 8 }, workers: 1, buildable: true, tier: 'manual', chimney: true, recipe: { inputs: { ore: 2 }, outputs: { iron: 1 }, cyclesPerDay: 5 }, color: 0x6e4a3a, roof: 0x3a2e2a, description: '2 ore → 1 iron.' }),
  ammo_press: B({ id: 'ammo_press', name: 'Bolt Press', footprint: [2, 2], cost: { wood: 4, iron: 6 }, workers: 1, buildable: true, tier: 'manual', chimney: true, recipe: { inputs: { iron: 1 }, outputs: { ammo: 6 }, cyclesPerDay: 5 }, color: 0x5c5650, roof: 0x7a5a2a, description: '1 iron → 6 bolts (crossbows, ballistae, rattle-guns).' }),
  machine_shop: B({ id: 'machine_shop', name: 'Machine Shop', footprint: [2, 2], cost: { wood: 6, iron: 6 }, workers: 1, buildable: true, research: 'machining', tier: 'manual', recipe: { inputs: { iron: 1, wood: 1 }, outputs: { parts: 2 }, cyclesPerDay: 4 }, color: 0x5a5650, roof: 0x4a5a5a, description: 'Lathes and files: 1 iron + 1 timber → 2 parts.' }),
  steelworks: B({ id: 'steelworks', name: 'Crucible Steelworks', footprint: [2, 2], cost: { wood: 6, iron: 10 }, workers: 1, buildable: true, research: 'steel', tier: 'manual', chimney: true, recipe: { inputs: { iron: 2, coal: 1 }, outputs: { steel: 1 }, cyclesPerDay: 4 }, color: 0x4e4a4a, roof: 0x5e3a2a, description: '2 iron + 1 charcoal → 1 steel.' }),
  shell_foundry: B({ id: 'shell_foundry', name: 'Shell Foundry', footprint: [2, 2], cost: { wood: 4, iron: 8 }, workers: 1, buildable: true, research: 'cannon', tier: 'manual', chimney: true, recipe: { inputs: { steel: 1, coal: 1 }, outputs: { shells: 4 }, cyclesPerDay: 4 }, color: 0x5a4636, roof: 0x6a3a26, description: '1 steel + 1 charcoal → 4 shells (cannons, mortars).' }),

  // --- automated (no labour) ---
  drill: B({ id: 'drill', name: 'Steam Drill', footprint: [2, 2], cost: { wood: 6, iron: 18 }, workers: 0, requiresTerrain: 'ore', research: 'automation', buildable: true, tier: 'automated', replaces: 'mine', recipe: { inputs: {}, outputs: { ore: 3 }, cyclesPerDay: 5 }, color: 0x4f4a48, roof: 0x5a5f66, description: 'Automated ore extraction. Needs no Fighters. Must sit on an ore seam.' }),
  sawmill: B({ id: 'sawmill', name: 'Saw Mill', footprint: [2, 2], cost: { wood: 8, iron: 12 }, workers: 0, requiresTerrain: 'forest', research: 'automation', buildable: true, tier: 'automated', replaces: 'lumber', recipe: { inputs: {}, outputs: { wood: 3 }, cyclesPerDay: 5 }, color: 0x6a5230, roof: 0x5a5f66, description: 'Automated timber. Needs no Fighters. Must touch the woods.' }),
  blast_furnace: B({ id: 'blast_furnace', name: 'Blast Furnace', footprint: [2, 2], cost: { iron: 16, steel: 6, parts: 4 }, workers: 0, research: 'blastfurnace', buildable: true, tier: 'automated', replaces: 'smelter', chimney: true, recipe: { inputs: { ore: 2, coal: 1 }, outputs: { iron: 2 }, cyclesPerDay: 5 }, color: 0x5a4038, roof: 0x3a3436, description: 'Coal-fired and self-feeding: 2 ore + 1 charcoal → 2 iron. No Fighters.' }),
  cartridge_works: B({ id: 'cartridge_works', name: 'Cartridge Works', footprint: [2, 2], cost: { iron: 12, parts: 6 }, workers: 0, research: 'cartridges', buildable: true, tier: 'automated', replaces: 'ammo_press', chimney: true, recipe: { inputs: { iron: 1, parts: 1 }, outputs: { ammo: 14 }, cyclesPerDay: 4 }, color: 0x56524a, roof: 0x8a6a2a, description: 'Steam presses: 1 iron + 1 part → 14 bolts. No Fighters.' }),

  // --- support (passive) ---
  assembly_hall: B({ id: 'assembly_hall', name: 'Assembly Hall', footprint: [2, 2], cost: { wood: 10, iron: 10, parts: 6 }, workers: 0, research: 'assembly_line', buildable: true, tier: 'support', color: 0x5e5448, roof: 0x4a6a7a, description: 'Jigs and gantries: the workshop fabricates as if it had 3 more engineers (per hall, up to 2).' }),
  welding_shop: B({ id: 'welding_shop', name: 'Welding Shop', footprint: [2, 2], cost: { iron: 8, steel: 4 }, workers: 0, research: 'welding', buildable: true, tier: 'support', color: 0x4e5458, roof: 0x6a4a3a, description: 'Servicing machines needs half the iron and 30% less work.' }),
};

export const BUILDABLE: BuildingDef[] = Object.values(BUILDINGS).filter((b) => b.buildable);

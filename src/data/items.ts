export type ItemId = 'ore' | 'wood' | 'coal' | 'iron' | 'steel' | 'parts' | 'ammo' | 'shells';

export const ITEMS: Record<ItemId, { name: string; color: number }> = {
  ore: { name: 'Ore', color: 0x7a6a5c },
  wood: { name: 'Timber', color: 0x9c6b3c },
  coal: { name: 'Charcoal', color: 0x2e2a28 },
  iron: { name: 'Iron', color: 0x9aa3ad },
  steel: { name: 'Steel', color: 0x6f8494 },
  parts: { name: 'Parts', color: 0xb89a6a },
  ammo: { name: 'Bolts', color: 0xc9a14a },
  shells: { name: 'Shells', color: 0x8a5a3a },
};

export const ITEM_IDS = Object.keys(ITEMS) as ItemId[];

/** Items shown in the top bar from the start; the rest appear once the town has any. */
export const BASIC_ITEMS: ItemId[] = ['wood', 'ore', 'iron', 'ammo'];

export type Materials = Partial<Record<ItemId, number>>;

/** Munitions machines burn in battle. 'none' = melee/no ammunition. */
export type AmmoType = 'ammo' | 'shells';
export const AMMO_TYPES: AmmoType[] = ['ammo', 'shells'];

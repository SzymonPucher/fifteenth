export type ItemId = 'ore' | 'wood' | 'iron' | 'ammo';

export const ITEMS: Record<ItemId, { name: string; color: number }> = {
  ore: { name: 'Ore', color: 0x7a6a5c },
  wood: { name: 'Timber', color: 0x9c6b3c },
  iron: { name: 'Iron', color: 0x9aa3ad },
  ammo: { name: 'Ammunition', color: 0xc9a14a },
};

export const ITEM_IDS = Object.keys(ITEMS) as ItemId[];

export type Materials = Partial<Record<ItemId, number>>;

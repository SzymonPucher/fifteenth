import { SAVE_VERSION, type GameState } from '../sim/types';

type Raw = Record<string, unknown> & { version: number };

/**
 * Ordered migrations: MIGRATIONS[n] upgrades a version-n save to n+1.
 * Add an entry whenever GameState changes shape and bump SAVE_VERSION.
 */
export const MIGRATIONS: Record<number, (s: Raw) => Raw> = {
  // 0 -> 1: pre-release saves had no component inventory or log.
  0: (s) => ({ ...s, componentInventory: s.componentInventory ?? {}, log: s.log ?? [], version: 1 }),
  // 1 -> 2: Phase 2/3 — blockades, vehicles, school, scout expeditions.
  1: (s) => {
    const cal = s.calendar as { monthIndex: number };
    const scouts = (s.scouts ?? {}) as { reach?: number };
    let nextId = s.nextId as number;
    const pop = s.population as Record<string, unknown>;
    return {
      ...s,
      productionOrders: ((s.productionOrders as Record<string, unknown>[]) ?? []).map((o) => ({ kind: 'machine', ...o })),
      blockades: [],
      vehicles: [{ id: nextId++, type: 'cart', gear: [] }],
      population: { ...pop, school: [] },
      scouts: { revealedUntil: cal.monthIndex + (scouts.reach ?? 1), expeditions: [] },
      nextId,
      version: 2,
    };
  },
  // 2 -> 3: Phase 4/5 — new materials, munitions at the front, salvage focus, relics.
  2: (s) => {
    const stock: Record<string, number> = { coal: 0, steel: 0, parts: 0, shells: 0, ...(s.stock as Record<string, number>) };
    const front = { ammo: stock.ammo ?? 0, shells: 0 };
    stock.ammo = 0;
    const salvage = (s.salvage ?? {}) as Record<string, unknown>;
    return {
      ...s,
      stock,
      front,
      ammoPlan: { auto: true, ammo: 0, shells: 0 },
      salvage: { pool: 0, ...salvage, killed: {}, focus: 'parts' },
      relics: [],
      version: 3,
    };
  },
};

export function migrate(raw: Raw): GameState {
  let s = raw;
  if (s.version > SAVE_VERSION) throw new Error(`Save is from a newer version (${s.version})`);
  while (s.version < SAVE_VERSION) {
    const m = MIGRATIONS[s.version];
    if (!m) throw new Error(`No migration from save version ${s.version}`);
    s = m(s);
  }
  return s as unknown as GameState;
}

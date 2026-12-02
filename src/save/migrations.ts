import { SAVE_VERSION, type GameState } from '../sim/types';

type Raw = Record<string, unknown> & { version: number };

/**
 * Ordered migrations: MIGRATIONS[n] upgrades a version-n save to n+1.
 * Add an entry whenever GameState changes shape and bump SAVE_VERSION.
 */
export const MIGRATIONS: Record<number, (s: Raw) => Raw> = {
  // 0 -> 1: pre-release saves had no component inventory or log.
  0: (s) => ({ ...s, componentInventory: s.componentInventory ?? {}, log: s.log ?? [], version: 1 }),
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

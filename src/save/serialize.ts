import { SAVE_VERSION, type GameState } from '../sim/types';
import { migrate } from './migrations';

/** Deterministic JSON: object keys sorted so equal states give byte-identical saves. */
export function stableStringify(value: unknown): string {
  return JSON.stringify(sortKeys(value));
}

function sortKeys(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(sortKeys);
  if (v && typeof v === 'object') {
    const out: Record<string, unknown> = {};
    for (const k of Object.keys(v as object).sort()) {
      const val = (v as Record<string, unknown>)[k];
      if (val === undefined) continue;
      out[k] = sortKeys(val);
    }
    return out;
  }
  if (typeof v === 'number' && !Number.isFinite(v)) return null;
  return v;
}

export function serializeState(state: GameState): string {
  return stableStringify({ ...state, version: SAVE_VERSION });
}

export function deserializeState(json: string): GameState {
  const raw = JSON.parse(json) as { version?: number };
  if (!raw || typeof raw !== 'object' || typeof raw.version !== 'number') throw new Error('Not a Fifteenth save');
  return migrate(raw as Record<string, unknown> & { version: number });
}

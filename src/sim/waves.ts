import { ENEMIES, WAVE_TEMPLATES } from '../data/enemies';
import { SEASONS, MONTH_SEASON } from '../data/seasons';
import { monthAfter, monthLabel } from './calendar';
import { Rng, hashSeed } from './rng';
import type { GameState, WaveSummary } from './types';

export interface Spawn {
  enemy: string;
  time: number; // seconds from battle start
}

/**
 * The wave for a given month is a pure function of (seed, monthIndex, season), so what
 * scouts reveal is exactly what arrives, and battles replay identically.
 */
export function generateWave(seed: string, monthIndex: number, month: number): Spawn[] {
  const season = MONTH_SEASON[month];
  const template = WAVE_TEMPLATES[SEASONS[season].waveTemplate];
  const rng = new Rng(hashSeed(`${seed}:wave:${monthIndex}`));
  const spawns: Spawn[] = [];
  for (const g of template) {
    if ((g.minMonth ?? 0) > monthIndex) continue;
    const count = Math.floor(g.base + g.perMonth * monthIndex);
    for (let i = 0; i < count; i++) {
      const t = g.from + ((g.to - g.from) * (i + rng.next() * 0.8)) / Math.max(1, count);
      spawns.push({ enemy: g.enemy, time: Math.round(t * 20) / 20 });
    }
  }
  spawns.sort((a, b) => a.time - b.time || a.enemy.localeCompare(b.enemy));
  return spawns;
}

export function summarizeWave(spawns: Spawn[], monthIndex: number, label: string): WaveSummary {
  const counts: Record<string, number> = {};
  for (const s of spawns) counts[s.enemy] = (counts[s.enemy] ?? 0) + 1;
  return { monthIndex, label, counts, total: spawns.length };
}

/** Scouts reveal this month's wave plus `reach` months ahead. */
export function revealWaves(state: GameState): void {
  const out: WaveSummary[] = [];
  for (let off = 0; off <= state.scouts.reach; off++) {
    const { month, year } = monthAfter(state.calendar, off);
    const mi = state.calendar.monthIndex + off;
    out.push(summarizeWave(generateWave(state.seed, mi, month), mi, monthLabel(month, year)));
  }
  state.revealedWaves = out;
}

export function waveThreat(summary: WaveSummary): number {
  let hp = 0;
  for (const [id, n] of Object.entries(summary.counts)) hp += (ENEMIES[id]?.hp ?? 0) * n;
  return hp;
}

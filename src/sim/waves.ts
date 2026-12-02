import { BALANCE } from '../data/balance';
import { BOSS, ENEMIES, LESSER_BOSS, WAVE_TEMPLATES } from '../data/enemies';
import { SEASONS, MONTH_SEASON } from '../data/seasons';
import { monthAfter, monthLabel } from './calendar';
import { Rng, hashSeed } from './rng';
import type { GameState, WaveSummary } from './types';

export interface Spawn {
  enemy: string;
  time: number; // seconds from battle start
  /** Elite: tougher, armoured, richer salvage (long runs only). */
  elite?: boolean;
}

/** Chance that an ordinary spawn is an elite this month. */
export function eliteChance(monthIndex: number): number {
  const S = BALANCE.scaling;
  if (monthIndex < S.eliteFromMonth) return 0;
  return Math.min(S.eliteMax, S.eliteChance + S.elitePerMonth * (monthIndex - S.eliteFromMonth));
}

/** Long-run HP multiplier on the whole Procession. */
export function processionHpScale(monthIndex: number): number {
  const S = BALANCE.scaling;
  const m = Math.max(0, monthIndex - S.hpFromMonth);
  return 1 + S.hpPerMonth * m + S.hpPerMonthSq * m * m;
}

/** Which boss (if any) leads this month's Procession. */
export function bossFor(monthIndex: number, month: number): string | null {
  if (isBossMonth(monthIndex)) return BOSS.enemy;
  if (monthIndex >= LESSER_BOSS.firstMonthIndex) return LESSER_BOSS.bySeason[MONTH_SEASON[month]];
  return null;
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
  const elite = eliteChance(monthIndex);
  for (const g of template) {
    if ((g.minMonth ?? 0) > monthIndex) continue;
    const count = Math.floor(g.base + g.perMonth * monthIndex);
    for (let i = 0; i < count; i++) {
      const t = g.from + ((g.to - g.from) * (i + rng.next() * 0.8)) / Math.max(1, count);
      const sp: Spawn = { enemy: g.enemy, time: Math.round(t * 20) / 20 };
      if (rng.next() < elite) sp.elite = true;
      spawns.push(sp);
    }
  }
  const boss = bossFor(monthIndex, month);
  if (boss) spawns.push({ enemy: boss, time: boss === BOSS.enemy ? BOSS.at : LESSER_BOSS.at });
  spawns.sort((a, b) => a.time - b.time || a.enemy.localeCompare(b.enemy));
  return spawns;
}

export function isBossMonth(monthIndex: number): boolean {
  return monthIndex >= BOSS.firstMonthIndex && (monthIndex - BOSS.firstMonthIndex) % BOSS.everyMonths === 0;
}

export function summarizeWave(spawns: Spawn[], monthIndex: number, label: string): WaveSummary {
  const counts: Record<string, number> = {};
  let elites = 0;
  let boss: string | null = null;
  for (const s of spawns) {
    counts[s.enemy] = (counts[s.enemy] ?? 0) + 1;
    if (s.elite) elites++;
    if (ENEMIES[s.enemy]?.boss) boss = s.enemy;
  }
  return { monthIndex, label, counts, total: spawns.length, elites, boss };
}

/** The ridge watch always sees this month's gathering; scouts reveal up to `revealedUntil`. */
export function revealWaves(state: GameState): void {
  const out: WaveSummary[] = [];
  const ahead = Math.max(0, state.scouts.revealedUntil - state.calendar.monthIndex);
  for (let off = 0; off <= ahead; off++) {
    const { month, year } = monthAfter(state.calendar, off);
    const mi = state.calendar.monthIndex + off;
    out.push(summarizeWave(generateWave(state.seed, mi, month), mi, `${monthLabel(month, year)} \u00b7 ${SEASONS[MONTH_SEASON[month]].name}`));
  }
  state.revealedWaves = out;
}

/** Rough total HP of a month's Procession (season, scaling and elites included). */
export function waveThreat(summary: WaveSummary): number {
  let hp = 0;
  for (const [id, n] of Object.entries(summary.counts)) {
    const def = ENEMIES[id];
    if (!def) continue;
    const bossScale = def.boss === 'major' ? 1 + BOSS.hpPerMonth * summary.monthIndex : def.boss === 'lesser' ? 1 + LESSER_BOSS.hpPerMonth * summary.monthIndex : 1;
    hp += def.hp * n * bossScale;
  }
  const avg = summary.total > 0 ? hp / summary.total : 0;
  hp += (summary.elites ?? 0) * avg * (BALANCE.scaling.eliteHp - 1);
  return Math.round(hp * processionHpScale(summary.monthIndex));
}

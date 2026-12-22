// Sweeps: many seeded runs per bot and start, summarized into metrics and flags.
import { content } from '../core/content';
import { playRun, type RunResult } from './bots';

export interface SweepConfig {
  bots: string[];
  starts: string[];
  seeds: number;
  maxMonths: number;
  seedOffset?: number;
}

export interface Metrics {
  runs: number;
  byBot: Record<string, { median: number; p25: number; p75: number; min: number; max: number; capped: number; meanFacilities: number }>;
  byStart: Record<string, { median: number }>;
  winShare: Record<string, number>; // share of seeds where this bot scored best
  machineUse: Record<string, number>; // share of runs that used each machine family at least once in a wave
  machineVariantUse: Record<string, number>;
  enemyLeakRate: Record<string, number>; // leaks per spawned enemy
  enemyKillShare: Record<string, number>;
  enemySeen: Record<string, number>;
  eventFreq: Record<string, number>; // events per run
  goldCurve: number[]; // median gold at wave n
  deathMonths: Record<number, number>;
  medianMonths: number;
  itemsPerRun: number;
  relicsPerRun: number;
  plansPerRun: number;
  /** Median month of the first, second, ... plan, over the runs that found that many. */
  planPace: number[];
}

export interface Flag {
  id: string;
  text: string;
}

const med = (xs: number[]) => {
  if (!xs.length) return 0;
  const s = xs.slice().sort((a, b) => a - b);
  return s[Math.floor(s.length / 2)];
};
const pct = (xs: number[], p: number) => {
  if (!xs.length) return 0;
  const s = xs.slice().sort((a, b) => a - b);
  return s[Math.min(s.length - 1, Math.floor(s.length * p))];
};

export function runSweep(cfg: SweepConfig): { results: RunResult[]; metrics: Metrics } {
  const results: RunResult[] = [];
  for (const start of cfg.starts) {
    for (const bot of cfg.bots) {
      for (let s = 1; s <= cfg.seeds; s++) results.push(playRun(s + (cfg.seedOffset ?? 0), start, bot, cfg.maxMonths));
    }
  }
  return { results, metrics: computeMetrics(results, cfg) };
}

export function computeMetrics(results: RunResult[], cfg: SweepConfig): Metrics {
  const byBot: Metrics['byBot'] = {};
  for (const bot of cfg.bots) {
    const rs = results.filter((r) => r.bot === bot);
    const ms = rs.map((r) => r.months);
    byBot[bot] = {
      median: med(ms), p25: pct(ms, 0.25), p75: pct(ms, 0.75), min: Math.min(...ms), max: Math.max(...ms),
      capped: rs.filter((r) => r.months > cfg.maxMonths).length / Math.max(1, rs.length),
      meanFacilities: rs.reduce((a, r) => a + r.facilitiesMax, 0) / Math.max(1, rs.length),
    };
  }
  const byStart: Metrics['byStart'] = {};
  for (const st of cfg.starts) byStart[st] = { median: med(results.filter((r) => r.start === st).map((r) => r.months)) };

  const winShare: Record<string, number> = Object.fromEntries(cfg.bots.map((b) => [b, 0]));
  const groups = new Map<string, RunResult[]>();
  for (const r of results) {
    const k = `${r.start}:${r.seed}`;
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k)!.push(r);
  }
  for (const rs of groups.values()) {
    const best = Math.max(...rs.map((r) => r.months));
    const winners = rs.filter((r) => r.months === best);
    for (const w of winners) winShare[w.bot] += 1 / winners.length / groups.size;
  }

  const famUse: Record<string, number> = {};
  const varUse: Record<string, number> = {};
  for (const m of content.machines) { famUse[m.family] = 0; varUse[m.id] = 0; }
  for (const r of results) {
    const fams = new Set<string>();
    for (const [id, n] of Object.entries(r.stats.machineUse)) {
      if (n > 0) {
        varUse[id] += 1 / results.length;
        fams.add(content.machines.find((m) => m.id === id)!.family);
      }
    }
    for (const f of fams) famUse[f] += 1 / results.length;
  }

  const seen: Record<string, number> = {};
  const leaks: Record<string, number> = {};
  const kills: Record<string, number> = {};
  for (const r of results) {
    for (const [k, v] of Object.entries(r.stats.enemySeen)) seen[k] = (seen[k] ?? 0) + v;
    for (const [k, v] of Object.entries(r.stats.enemyLeaks)) leaks[k] = (leaks[k] ?? 0) + v;
    for (const [k, v] of Object.entries(r.stats.enemyKills)) kills[k] = (kills[k] ?? 0) + v;
  }
  const enemyLeakRate: Record<string, number> = {};
  const totalLeaks = Object.values(leaks).reduce((a, b) => a + b, 0) || 1;
  const enemyKillShare: Record<string, number> = {};
  for (const e of content.enemies) {
    enemyLeakRate[e.id] = (leaks[e.id] ?? 0) / totalLeaks;
    enemyKillShare[e.id] = kills[e.id] ?? 0;
  }

  const eventFreq: Record<string, number> = {};
  for (const r of results) for (const [k, v] of Object.entries(r.stats.eventCounts)) eventFreq[k] = (eventFreq[k] ?? 0) + v / results.length;

  const goldCurve: number[] = [];
  for (let i = 0; i < 48; i++) {
    const xs = results.map((r) => r.goldTimeline[i]).filter((x) => x !== undefined);
    if (xs.length < results.length / 3) break;
    goldCurve.push(med(xs));
  }
  const deathMonths: Record<number, number> = {};
  for (const r of results) if (r.months <= cfg.maxMonths) deathMonths[r.months] = (deathMonths[r.months] ?? 0) + 1;

  return {
    runs: results.length, byBot, byStart, winShare, machineUse: famUse, machineVariantUse: varUse, enemyLeakRate, enemyKillShare,
    enemySeen: seen, eventFreq, goldCurve, deathMonths, medianMonths: med(results.map((r) => r.months)),
    itemsPerRun: results.reduce((a, r) => a + r.stats.itemsDropped, 0) / Math.max(1, results.length),
    relicsPerRun: results.reduce((a, r) => a + r.stats.relicsFound.length, 0) / Math.max(1, results.length),
    plansPerRun: results.reduce((a, r) => a + r.stats.plansFound.length, 0) / Math.max(1, results.length),
    planPace: Array.from({ length: 12 }, (_, i) => results.map((r) => r.planMonths[i]).filter((x) => x !== undefined)).filter((xs) => xs.length >= results.length / 4).map(med),
  };
}

/** Flags from the plan: a dominant strategy, unused machines, harmless enemies, a score curve that flattens too early. */
export function computeFlags(m: Metrics, cfg: SweepConfig): Flag[] {
  const flags: Flag[] = [];
  const realBots = cfg.bots.filter((b) => b !== 'random');
  for (const b of realBots) {
    if (m.winShare[b] > 0.6) flags.push({ id: `dominant:${b}`, text: `Strategy "${b}" wins ${(m.winShare[b] * 100).toFixed(0)}% of seeds` });
  }
  for (const [fam, share] of Object.entries(m.machineUse)) {
    if (share < 0.05) flags.push({ id: `unused:${fam}`, text: `Machine family "${fam}" fought in only ${(share * 100).toFixed(0)}% of runs` });
  }
  for (const [e, n] of Object.entries(m.enemySeen)) {
    const def = content.enemies.find((x) => x.id === e)!;
    if (def.boss || e === 'corpse') continue;
    if (n > 200 && (m.enemyLeakRate[e] ?? 0) === 0 && (m.deathMonths && Object.keys(m.deathMonths).length > 0)) {
      flags.push({ id: `harmless:${e}`, text: `Enemy "${e}" never caused a fall across ${n} spawns` });
    }
  }
  if (m.medianMonths < 8) flags.push({ id: 'too-hard', text: `Median run ends after ${m.medianMonths} months (target 12 to 30)` });
  if (m.medianMonths > 36) flags.push({ id: 'too-easy', text: `Median run lasts ${m.medianMonths} months (target 12 to 30)` });
  // Score curve flattening: most deaths bunched in one month
  const deaths = Object.entries(m.deathMonths).map(([k, v]) => [Number(k), v] as [number, number]);
  const total = deaths.reduce((a, [, v]) => a + v, 0);
  const peak = deaths.sort((a, b) => b[1] - a[1])[0];
  if (peak && total > 10 && peak[1] / total > 0.4) flags.push({ id: `wall:${peak[0]}`, text: `${((peak[1] / total) * 100).toFixed(0)}% of runs end in month ${peak[0]}: a difficulty wall` });
  const spread = Object.values(m.byBot).map((b) => b.median);
  if (realBots.length > 2 && Math.max(...spread) - Math.min(...spread) < 1) flags.push({ id: 'no-strategy-difference', text: 'All strategies score the same: choices do not matter' });
  return flags;
}

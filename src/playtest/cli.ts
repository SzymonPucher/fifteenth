// Playtest sweep CLI: runs bots over many seeds, prints metrics and flags, writes a report.
// Usage: npm run playtest -- [--seeds 8] [--months 48] [--bots balanced,turtle] [--starts all] [--label name] [--set key=value]
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { cpus } from 'node:os';
import { content, setBalance, type Balance } from '../core/content';
import type { RunResult } from './bots';
import { computeFlags, computeMetrics } from './sweep';

const args = process.argv.slice(2);
const opt = (k: string, d: string) => {
  const i = args.indexOf(`--${k}`);
  return i >= 0 ? args[i + 1] : d;
};

const overrides: Record<string, unknown> = {};
args.forEach((a, i) => {
  if (a === '--set') {
    const [k, v] = args[i + 1].split('=');
    overrides[k] = JSON.parse(v);
  }
});
if (Object.keys(overrides).length) setBalance(overrides as Partial<Balance>);

const startsArg = opt('starts', 'all');
const cfg = {
  bots: opt('bots', 'balanced,expansion,turtle,hoarder,random').split(','),
  starts: startsArg === 'all' ? content.facilities.filter((f) => f.tier === 'starting').map((f) => f.id) : startsArg.split(','),
  seeds: Number(opt('seeds', '6')),
  maxMonths: Number(opt('months', '48')),
  seedOffset: Number(opt('offset', '0')),
};
const workers = Math.max(1, Number(opt('workers', String(Math.max(1, cpus().length - 1)))));

function runWorker(jobs: { start: string; bot: string; seed: number }[]): Promise<RunResult[]> {
  return new Promise((resolve, reject) => {
    const child = spawn(process.execPath, ['--import', 'tsx', 'src/playtest/worker.ts', JSON.stringify({ jobs, maxMonths: cfg.maxMonths, overrides })], { stdio: ['ignore', 'pipe', 'inherit'] });
    let buf = '';
    child.stdout.on('data', (d) => (buf += d));
    child.on('close', (code) => (code === 0 ? resolve(JSON.parse(buf) as RunResult[]) : reject(new Error(`worker exited ${code}`))));
  });
}

const t0 = Date.now();
const jobs = cfg.starts.flatMap((start) => cfg.bots.flatMap((bot) => Array.from({ length: cfg.seeds }, (_, i) => ({ start, bot, seed: i + 1 + cfg.seedOffset }))));
// Long runs first spread best; round-robin keeps each worker's mix similar.
const chunks: (typeof jobs)[] = Array.from({ length: Math.min(workers, jobs.length) }, () => []);
jobs.forEach((j, i) => chunks[i % chunks.length].push(j));
const results = (await Promise.all(chunks.map(runWorker))).flat();
const metrics = computeMetrics(results, cfg);
const flags = computeFlags(metrics, cfg);
const secs = ((Date.now() - t0) / 1000).toFixed(1);

const lines: string[] = [];
lines.push(`# Playtest report: ${opt('label', 'sweep')}`);
lines.push(`${metrics.runs} runs (${cfg.seeds} seeds x ${cfg.bots.length} bots x ${cfg.starts.length} starts), cap ${cfg.maxMonths} months, ${secs}s`);
if (Object.keys(overrides).length) lines.push(`Overrides: ${JSON.stringify(overrides)}`);
lines.push('', '## Months survived by strategy', '| Bot | median | p25 | p75 | min | max | capped | facilities | win share |', '|---|---|---|---|---|---|---|---|---|');
for (const [b, s] of Object.entries(metrics.byBot)) {
  lines.push(`| ${b} | ${s.median} | ${s.p25} | ${s.p75} | ${s.min} | ${s.max} | ${(s.capped * 100).toFixed(0)}% | ${s.meanFacilities.toFixed(1)} | ${(metrics.winShare[b] * 100).toFixed(0)}% |`);
}
lines.push('', '## By start', ...Object.entries(metrics.byStart).map(([k, v]) => `- ${k}: median ${v.median}`));
lines.push('', `## Deaths by month`, Object.entries(metrics.deathMonths).map(([k, v]) => `${k}:${v}`).join('  '));
lines.push('', '## Machine families used (share of runs)', Object.entries(metrics.machineUse).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${(v * 100).toFixed(0)}%`).join(', '));
const unusedVariants = Object.entries(metrics.machineVariantUse).filter(([, v]) => v === 0).map(([k]) => k);
lines.push('', `Variants never fielded: ${unusedVariants.join(', ') || 'none'}`);
lines.push('', '## Enemy leak share (which enemies cause falls)', Object.entries(metrics.enemyLeakRate).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${(v * 100).toFixed(0)}%`).join(', '));
lines.push('', `Median gold at each wave: ${metrics.goldCurve.join(', ')}`);
lines.push(`Items dropped per run: ${metrics.itemsPerRun.toFixed(0)}, relics ${metrics.relicsPerRun.toFixed(1)}, building plans ${metrics.plansPerRun.toFixed(1)}`);
lines.push(`Median month of the 1st, 2nd, ... plan: ${metrics.planPace.join(', ')}`);
lines.push('', '## Events per run', Object.entries(metrics.eventFreq).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v.toFixed(2)}`).join(', '));
lines.push('', '## Flags', ...(flags.length ? flags.map((f) => `- ${f.text}`) : ['- none']));

const report = lines.join('\n');
console.log(report);
mkdirSync('playtest-out', { recursive: true });
const label = opt('label', `sweep-${Date.now()}`);
writeFileSync(`playtest-out/${label}.md`, report);
writeFileSync(`playtest-out/${label}.json`, JSON.stringify({ cfg, metrics, flags, runs: results.map((r) => ({ seed: r.seed, bot: r.bot, start: r.start, months: r.months, fac: r.facilitiesMax })) }, null, 1));

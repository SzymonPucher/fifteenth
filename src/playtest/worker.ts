// Sweep worker: runs a list of (start, bot, seed) jobs and prints the results as JSON.
// Spawned by the playtest CLI so sweeps use every core.
import { setBalance, type Balance } from '../core/content';
import { playRun } from './bots';

const input = JSON.parse(process.argv[2]) as { jobs: { start: string; bot: string; seed: number }[]; maxMonths: number; overrides: Partial<Balance> };
if (Object.keys(input.overrides).length) setBalance(input.overrides);
const out = input.jobs.map((j) => {
  const t = Date.now();
  const r = playRun(j.seed, j.start, j.bot, input.maxMonths);
  // Progress goes to stderr so a slow or stuck run can be found while a sweep is going.
  process.stderr.write(`${j.start} ${j.bot} seed ${j.seed}: ${r.months} months in ${((Date.now() - t) / 1000).toFixed(1)}s\n`);
  return r;
});
process.stdout.write(JSON.stringify(out));

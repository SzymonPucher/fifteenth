// Sweep worker: runs a list of (start, bot, seed) jobs and prints the results as JSON.
// Spawned by the playtest CLI so sweeps use every core.
import { setBalance, type Balance } from '../core/content';
import { playRun } from './bots';

const input = JSON.parse(process.argv[2]) as { jobs: { start: string; bot: string; seed: number }[]; maxMonths: number; overrides: Partial<Balance> };
if (Object.keys(input.overrides).length) setBalance(input.overrides);
const out = input.jobs.map((j) => playRun(j.seed, j.start, j.bot, input.maxMonths));
process.stdout.write(JSON.stringify(out));

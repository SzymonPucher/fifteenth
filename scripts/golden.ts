// Regression fingerprint: short bot runs whose exact outcomes must not change during refactors.
// Usage: npx tsx scripts/golden.ts > before.txt  (refactor)  npx tsx scripts/golden.ts | diff before.txt -
import { playRun } from '../src/playtest/bots';

const cases: [number, string, string][] = [
  [1, 'drowned_harbor', 'balanced'],
  [2, 'frostbound_mine', 'expansion'],
  [3, 'clockwork_foundry', 'random'],
  [4, 'clockwork_foundry', 'turtle'],
];
for (const [seed, start, bot] of cases) {
  const r = playRun(seed, start, bot, 14);
  console.log(JSON.stringify({ seed, start, bot, months: r.months, stats: r.stats, gold: r.endGold, machines: r.machinesAtEnd, lost: r.lostOrder }));
}

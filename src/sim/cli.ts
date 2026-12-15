// Headless runner: plays full runs from the command line.
// Usage: npm run sim -- [--bot balanced] [--seeds 5] [--start frostbound_mine] [--months 48] [--days N]
import { dateOf, formatDate } from '../core/calendar';
import { dispatch, newGame, score } from '../core/game';
import { playRun } from '../playtest/bots';

const args = process.argv.slice(2);
const opt = (k: string, d: string) => {
  const i = args.indexOf(`--${k}`);
  return i >= 0 ? args[i + 1] : d;
};

if (args.includes('--days')) {
  // M0 mode: advance dates with no player actions.
  const g = newGame(Number(opt('seed', '1')), opt('start', 'frostbound_mine'));
  const days = Number(opt('days', '60'));
  for (let i = 0; i < days && g.phase !== 'gameover'; i++) {
    if (g.pendingEvent) dispatch(g, { type: 'chooseEvent', option: 0 });
    if (g.phase === 'battle') dispatch(g, { type: 'finishBattle' });
    else dispatch(g, { type: 'advance' });
  }
  console.log(`Day ${g.day}: ${formatDate(dateOf(g.day))}, phase ${g.phase}, score`, score(g));
  for (const l of g.log.slice(-8)) console.log(' ', formatDate(dateOf(l.day)), l.text);
} else {
  const bot = opt('bot', 'balanced');
  const seeds = Number(opt('seeds', '5'));
  const start = opt('start', 'frostbound_mine');
  const months = Number(opt('months', '48'));
  const t0 = Date.now();
  for (let s = 1; s <= seeds; s++) {
    const r = playRun(s, start, bot, months);
    console.log(`seed ${s} ${bot}@${start}: ${r.months} months, ${r.waves} waves, max facilities ${r.facilitiesMax}, machines ${r.machinesAtEnd}, gold ${r.endGold}, kills ${r.stats.kills}, items ${r.stats.itemsDropped}, lost ${r.lostOrder.join('>')}`);
  }
  console.log(`${((Date.now() - t0) / 1000).toFixed(1)}s`);
}

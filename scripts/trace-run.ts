// Debug: trace one bot run wave by wave. Usage: npx tsx scripts/trace-run.ts [start] [bot] [seed] [months]
import { dateOf, formatDate } from '../src/core/calendar';
import { enemyDef, machineDef } from '../src/core/content';
import { playRun, facilityPower, facilityThreat } from '../src/playtest/bots';

const [start = 'drowned_harbor', bot = 'balanced', seed = '1', months = '24'] = process.argv.slice(2);
const r = playRun(Number(seed), start, bot, Number(months), {
  beforeWave: (g) => {
    for (const [fid, bt] of Object.entries(g.battles)) {
      const counts: Record<string, number> = {};
      for (const x of bt.plan.groups) counts[enemyDef(x.defId).id] = (counts[enemyDef(x.defId).id] ?? 0) + x.count;
      const fams: Record<string, number> = {};
      for (const m of g.facilities[fid].machines) if (m.pos) fams[machineDef(m.defId).family] = (fams[machineDef(m.defId).family] ?? 0) + 1;
      console.log(`${formatDate(dateOf(g.day))} ${fid} hp x${bt.plan.hpMult.toFixed(2)} ${JSON.stringify(counts)} power ${facilityPower(g, g.facilities[fid]).toFixed(0)} threat ${facilityThreat(g, fid).toFixed(0)}\n    machines ${JSON.stringify(fams)}`);
    }
  },
  afterWave: (g) => {
    for (const rep of g.lastReports) console.log(`    -> ${rep.fell ? 'FELL' : 'held'} ${rep.kills}/${rep.enemies} drops ${rep.drops.length} gold now ${Math.round(g.gold)} inv ${g.inventory.length}`);
  },
});
console.log(r.months, 'months');

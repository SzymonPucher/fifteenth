/** Balance run: `npx vite-node scripts/balance.ts [months] [seeds...]` */
import { createInitialState } from '../src/sim/state';
import { AutoPlayer } from '../tests/support/autoplayer';

const months = Number(process.argv[2] ?? 18);
const seeds = process.argv.slice(3).length ? process.argv.slice(3) : ['alpha', 'bravo', 'charlie', 'delta'];
for (const seed of seeds) {
  const ap = new AutoPlayer(createInitialState(seed));
  const res = ap.play(months);
  console.log(`\n== seed ${seed}: survived ${res.filter((r) => r.hearth > 0).length} battle(s), status ${ap.s.status}`);
  for (const r of res) console.log(`m${String(r.monthIndex).padStart(2)} ${r.season.padEnd(6)} enemies ${String(r.enemies).padStart(3)} kills ${String(r.kills).padStart(3)} leaked ${String(r.leaked).padStart(3)} hearth ${String(r.hearth).padStart(3)} machines ${String(r.machines).padStart(2)} F ${r.fighters} boss ${r.boss ?? '-'}${r.boss ? (r.bossKilled ? ' (slain)' : ' (survived)') : ''} bolts@front ${r.front} research ${r.research}`);
  const st = ap.s;
  console.log(`   stock ${JSON.stringify(Object.fromEntries(Object.entries(st.stock).map(([k, v]) => [k, Math.floor(v)])))} relics ${st.relics.join(',')} buildings ${st.factory.buildings.length}`);
}

// How much stronger a machine makes a town for its price. A mixed town meets the same wave with and without some
// extra machines of one kind; the measure is how much tougher the wave can get before the town falls.
// Usage: npm run lab -- [ids|plans|old] [--towns a,b] [--months 5,10] [--seeds 1] [--gold 300]
import { createBattle, stepBattle } from '../core/battle';
import { dayIndexOf, WAVE_DAY } from '../core/calendar';
import { content, machineDef } from '../core/content';
import { newGame } from '../core/game';
import { candidateSpots } from '../core/placement';
import { makeRng } from '../core/rng';
import type { FacilityState, Machine } from '../core/types';
import { planWave } from '../core/waves';

const args = process.argv.slice(2);
const opt = (k: string, d: string) => (args.includes(`--${k}`) ? args[args.indexOf(`--${k}`) + 1] : d);
const which = args[0] && !args[0].startsWith('--') ? args[0] : 'plans';
const blocks = (id: string) => ['barricade', 'decoy'].includes(machineDef(id).behavior);
const ids = which === 'plans' || which === 'old'
  ? content.machines.filter((m) => !!m.plan === (which === 'plans') && !blocks(m.id)).map((m) => m.id)
  : which.split(',');
const towns = opt('towns', 'drowned_harbor,frostbound_mine,clockwork_foundry').split(',');
const months = opt('months', '5,10').split(',').map(Number);
const seeds = Number(opt('seeds', '1'));
const gold = Number(opt('gold', '300'));

const TOWN = ['gatling', 'cannon', 'frost', 'antiair', 'gatling', 'mortar', 'cannon', 'arc', 'gatling', 'sniper', 'wall', 'wall'];
let uid = 1;

/** Put a machine where a player might: guns by the road, walls where most guns reach, helpers where most machines stand. */
function add(fs: FacilityState, id: string, day: number, nth: number): void {
  const d = machineDef(id);
  const m = { uid: uid++, defId: id, items: {}, hp: d.hp, pos: null, kills: 0, wavesFought: 0 } as unknown as Machine;
  fs.machines.push(m);
  const spots = candidateSpots(fs, m, day, 0.5);
  if (!spots.length) { fs.machines.pop(); return; }
  const others = fs.machines.filter((o) => o !== m && o.pos && o.defId !== id);
  const within = (p: { x: number; y: number }, reach: (o: Machine) => number) => others.reduce((a, o) => a + (Math.hypot(o.pos!.x - p.x, o.pos!.y - p.y) <= reach(o) ? 1 : 0), 0);
  const best = (value: (p: { x: number; y: number }) => number, skip: number) => spots.map((p) => ({ p, v: value(p) })).sort((a, b) => b.v - a.v)[Math.min(skip, spots.length - 1)].p;
  const s = d.behavior === 'bell' || d.behavior === 'mender' ? best((p) => within(p, () => d.range), 0)
    : blocks(id) ? best((p) => within(p, (o) => machineDef(o.defId).range), nth * 6)
    : d.placement === 'on' ? spots[Math.floor(spots.length * (0.45 + 0.1 * nth)) % spots.length]
    : spots[Math.min(nth, spots.length - 1)];
  m.pos = { x: s.x, y: s.y };
  m.pathS = (s as { pathS?: number }).pathS;
}

function town(id: string, day: number, extra: string[]): FacilityState {
  const fs = newGame(1, id).facilities[id];
  fs.machines = [];
  TOWN.forEach((m, i) => add(fs, m, day, i % 3));
  extra.forEach((m, i) => add(fs, m, day, i));
  return fs;
}

function holds(fs: FacilityState, day: number, seed: number, tougher: number): boolean {
  const plan = planWave(makeRng(seed * 7919), fs.id, day, 1);
  const machines = fs.machines.map((m) => ({ ...m, hp: machineDef(m.defId).hp }));
  const bt = createBattle(makeRng(seed * 104729), fs.id, day, { ...plan, hpMult: plan.hpMult * tougher }, machines, { recordFx: false, site: fs });
  const rng = makeRng(seed * 31337);
  while (!bt.done) stepBattle(bt, rng);
  return !bt.fell;
}

/** Log of how many times tougher than scouted a wave can be before the town falls. */
function strength(fs: FacilityState, day: number, seed: number): number {
  let lo = Math.log(0.15);
  let hi = Math.log(12);
  for (let i = 0; i < 7; i++) {
    const mid = (lo + hi) / 2;
    if (holds(fs, day, seed, Math.exp(mid))) lo = mid;
    else hi = mid;
  }
  return (lo + hi) / 2;
}

const cases = towns.flatMap((t) => months.flatMap((m) => Array.from({ length: seeds }, (_, s) => ({ t, seed: s + 1, day: dayIndexOf({ year: Math.floor(m / 12) + 1, month: m % 12, day: WAVE_DAY }) }))));
const base = cases.map((c) => strength(town(c.t, c.day, []), c.day, c.seed));
const pct = (x: number) => (Math.exp(x) - 1) * 100;
console.log(`Without: ${cases.map((c, i) => `${c.t} day ${c.day} holds ${Math.exp(base[i]).toFixed(2)}`).join(', ')}`);
for (const id of ids) {
  const { cost, plan } = machineDef(id);
  const n = Math.max(1, Math.round(gold / cost));
  const gains = cases.map((c, i) => (strength(town(c.t, c.day, Array(n).fill(id)), c.day, c.seed) - base[i]) / (n * cost) * 100);
  console.log(`${id.padEnd(18)} ${(plan ?? '').padEnd(9)} ${n} x ${cost}g: +${pct(gains.reduce((a, b) => a + b, 0) / gains.length).toFixed(1)}% per 100g  [${gains.map((x) => pct(x).toFixed(0)).join(' ')}]`);
}

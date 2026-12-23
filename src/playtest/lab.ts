// What a machine is worth in play. A town of small guns, fitted with the items it would have found by then, meets a wave
// with one more machine; the measure is how much tougher the wave can get before the town falls, told as the gold it would
// take to get there with more small guns instead. A machine worth more than its price is a reason to save up for it.
// Usage: npm run lab -- [ids|plans|shop] [--towns a,b] [--seeds 1] [--stage 0..2]
//        npm run lab -- [ids|plans|shop] --purpose [--in swarm,armor]   what each machine is for: its worth against nine kinds of waves
import { createBattle, stepBattle } from '../core/battle';
import { dayIndexOf, WAVE_DAY } from '../core/calendar';
import { balance, content, enemyDef, itemDef, machineDef } from '../core/content';
import { newGame } from '../core/game';
import { itemScore } from '../core/itemscore';
import { candidateSpots } from '../core/placement';
import { makeRng, rand, weightedPick } from '../core/rng';
import { RARITIES, type FacilityState, type Machine, type Rarity } from '../core/types';
import { enemyCost, planWave, waveBudget, type WavePlan } from '../core/waves';
import { copiedCost } from './bots';

const args = process.argv.slice(2);
const opt = (k: string, d: string) => (args.includes(`--${k}`) ? args[args.indexOf(`--${k}`) + 1] : d);
const which = args[0] && !args[0].startsWith('--') ? args[0] : 'plans';
const ids = ['plans', 'shop', 'all'].includes(which) ? content.machines.filter((m) => which === 'all' || !!m.plan === (which === 'plans')).map((m) => m.id) : which.split(',');
const towns = opt('towns', args.includes('--purpose') ? 'drowned_harbor,frostbound_mine' : 'drowned_harbor,frostbound_mine,clockwork_foundry').split(',');
const seeds = Number(opt('seeds', '1'));
const purpose = args.includes('--purpose');

/** Three moments in a run: the month, what the town's machines are worth by then, and how many items it kept. */
const STAGES = [{ month: 6, worth: 600, items: 30 }, { month: 13, worth: 1500, items: 80 }, { month: 21, worth: 3200, items: 150 }];
const stageOf = (cost: number) => (args.includes('--stage') ? Number(opt('stage', '0')) : cost < 230 ? 0 : cost < 800 ? 1 : 2);
/** The small guns a town is made of, over and over. */
const SMALL = ['gatling', 'cannon', 'frost', 'antiair', 'gatling', 'mortar', 'cannon', 'arc', 'gatling', 'sniper', 'wall', 'wall'];
const DROPS: Record<Rarity, number> = { common: 60, uncommon: 28, rare: 9, epic: 2.5, legendary: 0.5 };

/** Machines that make the guns around them count for more: measured in a town that already has a strong gun or two. */
const SUPPORT = new Set(['bell', 'mender', 'mirror', 'tar', 'magnet', 'fear', 'gust']);
const STRONG = [['rotary_gun'], ['heavy_gatling', 'twin_cannon'], ['siege_bombard']];

// Coarser steps: the comparison is what counts here.
if (purpose) balance().tickRate = 12;

let uid = 1;
const cost = (m: Machine) => machineDef(m.defId).cost;

function smallGuns(gold: number): string[] {
  const out: string[] = [];
  for (let i = 0, left = gold; ; i++) {
    const id = SMALL[i % SMALL.length];
    left -= machineDef(id).cost;
    if (left < 0) return out;
    out.push(id);
  }
}

/** Put a machine where a player might: guns by the road, walls where most guns reach, helpers among the dearest machines. */
function place(fs: FacilityState, id: string, day: number, nth: number): void {
  const d = machineDef(id);
  const m = { uid: uid++, defId: id, items: {}, hp: d.hp, pos: null, kills: 0, wavesFought: 0 } as unknown as Machine;
  const others = fs.machines.filter((o) => o.pos);
  fs.machines.push(m);
  const spots = candidateSpots(fs, m, day, 0.5);
  if (!spots.length) { fs.machines.pop(); return; }
  const around = (reach: (o: Machine) => number) => (p: { x: number; y: number }) => others.reduce((a, o) => a + (Math.hypot(o.pos!.x - p.x, o.pos!.y - p.y) <= reach(o) ? cost(o) : 0), 0);
  const best = (value: (p: { x: number; y: number }) => number, skip = 0) => spots.map((p) => ({ p, v: value(p) })).sort((a, b) => b.v - a.v)[Math.min(skip, spots.length - 1)].p;
  const blocks = d.behavior === 'barricade' || d.behavior === 'decoy';
  const s = d.behavior === 'bell' || d.behavior === 'mender' ? best(around(() => d.range))
    : d.behavior === 'mirror' ? best((p) => copiedCost(others, p, d.params!.copyRange))
    : d.placement === 'on' ? best(around((o) => (machineDef(o.defId).placement === 'off' ? machineDef(o.defId).range : 0)), blocks ? (nth % 4) * 5 : 0)
    : spots[0];
  m.pos = { x: s.x, y: s.y };
  m.pathS = (s as { pathS?: number }).pathS;
}

const HELPS = new Set(['bell', 'mender', 'mirror']);
/** The dearest machines get the best spots; helpers and whatever stands on the road follow the guns they work with. */
const built = new Map<string, FacilityState>();
function town(id: string, day: number, machines: string[], items: string[]): FacilityState {
  // The same town meets every kind of wave: finding good spots takes as long as the battles do.
  const key = [id, day, machines, items].join('|');
  if (!built.has(key)) built.set(key, build(id, day, machines, items));
  return built.get(key)!;
}
function build(id: string, day: number, machines: string[], items: string[]): FacilityState {
  const fs = newGame(1, id).facilities[id];
  fs.machines = [];
  const guns = (m: string) => { const d = machineDef(m); return HELPS.has(d.behavior) || d.placement === 'on' ? 0 : d.targets === 'air' || !d.damage ? 1 : 2; };
  machines.slice().sort((a, b) => guns(b) - guns(a) || machineDef(b).cost - machineDef(a).cost).forEach((m, i) => place(fs, m, day, i));
  // Every item goes where it does most, as in the bots and the "best fit" button.
  for (const defId of items) {
    const slot = itemDef(defId).slot;
    let to: Machine | null = null;
    let gain = 0;
    for (const m of fs.machines) {
      const worn = m.items[slot as keyof Machine['items']];
      const v = itemScore(defId, m, fs, day) - (worn ? itemScore(worn.defId, m, fs, day) : 0);
      if (v > gain) { gain = v; to = m; }
    }
    if (to) to.items[slot as keyof Machine['items']] = { uid: uid++, defId };
  }
  return fs;
}

function pool(seed: number, n: number): string[] {
  const rng = makeRng(seed * 97 + 5);
  return Array.from({ length: n }, () => {
    const r = weightedPick(rng, RARITIES, (x) => DROPS[x]);
    const of = content.items.filter((i) => i.rarity === r && i.slot !== 'town');
    return of[Math.floor(rand(rng) * of.length)].id;
  }).sort((a, b) => itemDef(b).baseValue - itemDef(a).baseValue);
}

/** Kinds of waves a player meets, each mostly one trouble: which attackers, and their shares of the wave. */
const SITUATIONS: Record<string, Record<string, number>> = {
  swarm: { orc_raider: 0.7, corpse: 0.3 },
  armor: { iron_sentinel: 1 },
  fast: { elf_skirmisher: 0.8, cinder_wisp: 0.2 },
  fliers: { ticking_gull: 0.5, gasmoth_shepherd: 0.3, orc_raider: 0.2 },
  healers: { hollow_choir: 0.6, orc_shield: 0.4 },
  shields: { orc_shield: 0.6, crab_hermit: 0.4 },
  diggers: { sporecap_mite: 0.7, rust_leech: 0.3 },
  giants: { mossback_stagbeast: 0.6, pale_ferryman: 0.4 },
  boss: { glasshorn_serpent: 1, orc_raider: 0.3 },
};
const CROWD = 120;
let situation = '';

function wave(seed: number, town: string, day: number): WavePlan {
  const plan = planWave(makeRng(seed * 7919), town, day, 1);
  if (!situation) return plan;
  // The month's own strength and size, but the attackers of this kind of trouble; the boss comes with a small escort.
  const budget = waveBudget(town, plan.wave - 1);
  const groups = Object.entries(SITUATIONS[situation]).filter(([id]) => !enemyDef(id).boss).map(([defId, share]) => ({ defId, count: Math.max(1, Math.round((budget * share) / enemyCost(enemyDef(defId)))) }));
  const boss = Object.keys(SITUATIONS[situation]).find((id) => enemyDef(id).boss);
  const b = boss ? enemyDef(boss) : null;
  // Hundreds of attackers take too long to play out: at most CROWD of them, each as much tougher.
  const n = groups.reduce((a, g) => a + g.count, 0);
  const fewer = Math.min(1, CROWD / n);
  for (const g of groups) g.count = Math.max(1, Math.round(g.count * fewer));
  return { ...plan, hpMult: plan.hpMult / fewer, groups, boss, bossHp: b ? Math.round((b.hp * budget * 0.8) / enemyCost(b)) : undefined, elite: false };
}

/** Who broke through, over all towns and tries. */
const culprits: Record<string, number> = {};

function holds(fs: FacilityState, day: number, seed: number, tougher: number): boolean {
  const plan = wave(seed, fs.id, day);
  const bt = createBattle(makeRng(seed * 104729), fs.id, day, { ...plan, hpMult: plan.hpMult * tougher }, fs.machines, { recordFx: false, site: fs });
  const rng = makeRng(seed * 31337);
  while (!bt.done) {
    stepBattle(bt, rng);
    if (bt.tick % 100 === 0) bt.enemies = bt.enemies.filter((e) => e.alive);
  }
  if (args.includes('--times')) console.log(situation, tougher.toFixed(2), bt.total, 'attackers', Math.round(bt.t), 's', bt.fell ? 'fell' : 'held');
  for (const k of Object.keys(bt.leakedBy)) culprits[k] = (culprits[k] ?? 0) + 1;
  return !bt.fell;
}

/** Log of how many times tougher than scouted a wave can be before the town falls. */
function strength(fs: FacilityState, day: number, seed: number): number {
  let lo = Math.log(0.1);
  let hi = Math.log(30);
  for (let i = 0; i < (purpose ? 6 : 7); i++) {
    const mid = (lo + hi) / 2;
    if (holds(fs, day, seed, Math.exp(mid))) lo = mid;
    else hi = mid;
  }
  return (lo + hi) / 2;
}

interface Case { t: string; seed: number; day: number; worth: number; items: string[] }
const casesAt = STAGES.map((st) => towns.flatMap((t) => Array.from({ length: seeds }, (_, s): Case => (
  { t, seed: s + 1, day: dayIndexOf({ year: Math.floor(st.month / 12) + 1, month: st.month % 12, day: WAVE_DAY }), worth: st.worth, items: pool(s + 1, st.items) }))));

const MORE = purpose ? [0, 0.4, 0.8, 1.6] : [0, 0.35, 0.8, 1.6];
const curves = new Map<string, number[]>();
/** The town a machine is added to: small guns, with some of the gold in strong ones where support is measured. */
function guns(stage: number, support: boolean, worth: number): string[] {
  const strong = support ? STRONG[stage] : [];
  return [...smallGuns(worth - strong.reduce((a, id) => a + machineDef(id).cost, 0)), ...strong];
}
/** Average strength of a stage's towns with ever more gold in small guns. */
function curve(stage: number, support: boolean): number[] {
  const key = `${stage}${situation && ` ${situation}`}${support ? ' with strong guns' : ''}`;
  if (!curves.has(key)) {
    let top = 0;
    curves.set(key, MORE.map((k) => (top = Math.max(purpose ? -9 : top, average(stage, (c) => guns(stage, support, c.worth * (1 + k)))))));
  }
  return curves.get(key)!;
}
const average = (stage: number, machines: (c: Case) => string[]) => casesAt[stage].reduce((a, c) => a + strength(town(c.t, c.day, machines(c), c.items), c.day, c.seed), 0) / casesAt[stage].length;

/** Gold's worth of small guns that one of these is worth, as a share of its price. */
function measure(id: string): { worth: number; line: string } {
  const d = machineDef(id);
  const stage = stageOf(d.cost);
  const st = STAGES[stage];
  const support = SUPPORT.has(d.behavior);
  const c = curve(stage, support);
  const n = Math.max(1, Math.round((st.worth * 0.35) / d.cost));
  const s = average(stage, (k) => [...guns(stage, support, k.worth), ...Array(n).fill(id)]);
  // Where that strength sits on the curve of small guns, going on in a straight line past its end.
  let i = 1;
  while (i < MORE.length - 1 && c[i] < s) i++;
  // Against one kind of wave the curve is bumpy: a straight line through all of it tells more than its nearest piece.
  const mid = (v: number[]) => v.reduce((a, b) => a + b, 0) / v.length;
  const slope = MORE.reduce((a, x, j) => a + (x - mid(MORE)) * (c[j] - mid(c)), 0) / MORE.reduce((a, x) => a + (x - mid(MORE)) ** 2, 0);
  const k = purpose ? mid(MORE) + (s - mid(c)) / Math.max(0.15, slope) : MORE[i - 1] + ((s - c[i - 1]) / Math.max(0.05, c[i] - c[i - 1])) * (MORE[i] - MORE[i - 1]);
  const worth = (k * st.worth) / n;
  return { worth: worth / d.cost, line: `${id.padEnd(18)} ${(d.plan ?? '').padEnd(9)} month ${st.month} ${n} x ${String(d.cost).padStart(4)}g is worth ${String(Math.round(worth)).padStart(5)}g each, ${(worth / d.cost).toFixed(2)} of its price  (x${Math.exp(s - c[0]).toFixed(2)} strength)` };
}
for (const id of ids) {
  if (!purpose) { console.log(measure(id).line); continue; }
  const out: string[] = [];
  for (situation of opt('in', Object.keys(SITUATIONS).join(',')).split(',')) out.push(`${situation} ${measure(id).worth.toFixed(2)}`);
  built.clear();
  console.log(`${id.padEnd(18)} ${String(machineDef(id).cost).padStart(4)}g  ${out.join('  ')}`);
}
console.log(`broken through by: ${Object.entries(culprits).sort((a, b) => b[1] - a[1]).map(([k, n]) => `${k} ${n}`).join(', ')}`);
for (const [key, c] of curves) console.log(`small guns, stage ${key}: ${c.map((x, i) => `${Math.round(STAGES[Number(key[0])].worth * (1 + MORE[i]))}g holds ${Math.exp(x).toFixed(2)}`).join(', ')}`);

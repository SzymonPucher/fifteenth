// Writes the second half of src/data/items.json (everything after the 500 items of the design CSV, which
// scripts/import-items.ts imports) and art/items/specs.json, the list art/items draws the pictures from.
// Usage: npx tsx scripts/gen-items.ts
import { readFileSync, writeFileSync } from 'node:fs';
import type { BiomeId, ItemDef, Rarity, Slot, StatKey } from '../src/core/types';
import { SLOTS } from '../src/core/types';
import { hashSeed, makeRng, rand, shuffle } from '../src/core/rng';
import { ADJECTIVES, EPICS, FX_TEXT, LEGENDARIES, NOUNS, RARE_FX, RELICS, effect, type Named } from './item-lists';

const path = new URL('../src/data/items.json', import.meta.url);
const base = (JSON.parse(readFileSync(path, 'utf8')) as ItemDef[]).filter((i) => /^ITM-\d+$/.test(i.id) && Number(i.id.slice(4)) <= 500);
if (base.length !== 500) throw new Error(`expected the 500 items of the design list, found ${base.length}; run import-items.ts first`);

interface Spec { id: string; slot: string; noun: string; adj: string; mk: number; rarity: Rarity; ornament?: string; paint?: string; affinity?: string }
const specs: Spec[] = [];
const items: ItemDef[] = base.slice();
const names = new Set(base.map((i) => i.name));

const RANGE: Record<'common' | 'uncommon' | 'rare', [number, number]> = { common: [0.02, 0.05], uncommon: [0.05, 0.1], rare: [0.05, 0.15] };
const VALUE: Record<Rarity, number> = { common: 10, uncommon: 46, rare: 160, epic: 400, legendary: 1120 };
const WEIGHT: Record<Rarity, number> = { common: 50, uncommon: 28, rare: 14, epic: 6, legendary: 2 };
/** Some stats are worth less per point, so items carry more of them. */
const SIZE: Partial<Record<StatKey, number>> = { machineHp: 1.5, armor: 0.7, goldPerKill: 1.1, dropChance: 1, critChance: 0.8 };
const BIOME: Partial<Record<string, BiomeId>> = { Rimebound: 'frostmarch', Ashen: 'ashlands', Tidewashed: 'drowned', Rootbound: 'deepwood', "Clockmaker's": 'clockwork', Gloaming: 'gloam' };
const PAINT_BIOME: Partial<Record<string, BiomeId>> = { ice: 'frostmarch', red: 'ashlands', sea: 'drowned', teal: 'drowned', green: 'deepwood', wood: 'deepwood', brass: 'clockwork', steel: 'clockwork', violet: 'gloam', black: 'gloam' };
const SEASON: Partial<Record<BiomeId, string>> = { frostmarch: 'winter', ashlands: 'summer', deepwood: 'spring', gloam: 'autumn' };

let next = 501;
function add(d: Omit<ItemDef, 'id' | 'buy' | 'sell' | 'dropWeight'>, spec: Omit<Spec, 'id' | 'slot' | 'rarity' | 'affinity'>): void {
  if (names.has(d.name)) throw new Error(`two items called ${d.name}`);
  names.add(d.name);
  const id = `ITM-${next++}`;
  items.push({ id, ...d, buy: Math.round(d.baseValue * 1.5), sell: Math.round(d.baseValue * 0.6), dropWeight: WEIGHT[d.rarity] } as ItemDef);
  specs.push({ id, slot: d.slot, rarity: d.rarity, ...(d.affinity ? { affinity: d.affinity } : {}), ...spec });
}

/** Pairs of adjective and part that no item uses yet, new kinds of part first, spread evenly over the parts. */
function pairs(rarity: 'common' | 'uncommon' | 'rare', slot: Slot, count: number): [string, string][] {
  const rng = makeRng(hashSeed('items', rarity, slot));
  const out: [string, string][] = [];
  const nouns = Object.keys(NOUNS).filter((k) => NOUNS[k].slot === slot);
  const order = [...shuffle(rng, nouns.filter((k) => NOUNS[k].fresh)), ...shuffle(rng, nouns.filter((k) => !NOUNS[k].fresh))];
  const adjs = ADJECTIVES[rarity];
  for (let round = 0; out.length < count; round++) {
    if (round > adjs.length) throw new Error(`not enough names for ${count} ${rarity} ${slot} items`);
    order.forEach((noun, i) => {
      // The old kinds of part already have many items: they join in from the third round.
      if (out.length >= count || (!NOUNS[noun].fresh && round < 2)) return;
      const adj = adjs[(round * 3 + i) % adjs.length];
      if (!out.some(([a, b]) => a === adj && b === noun) && !names.has(`${adj} ${NOUNS[noun].word}`)) out.push([adj, noun]);
    });
  }
  return out;
}

const COUNTS: ['common' | 'uncommon' | 'rare', number][] = [['common', 25], ['uncommon', 30], ['rare', 27]];
for (const [rarity, count] of COUNTS) {
  for (const slot of SLOTS) {
    const fxs = RARE_FX[slot];
    pairs(rarity, slot, count).forEach(([adj, noun], i) => {
      const rng = makeRng(hashSeed('item', rarity, adj, noun));
      const pool = NOUNS[noun].stats;
      const [lo, hi] = RANGE[rarity];
      const stats: Partial<Record<StatKey, number>> = {};
      const main = pool[rarity === 'common' ? Math.floor(rand(rng) * 2) : rand(rng) < 0.75 ? 0 : 1];
      const picks = [main];
      if (rarity !== 'common' && (rarity === 'rare' || rand(rng) < 0.5)) picks.push(pool.filter((s) => s !== main)[Math.floor(rand(rng) * (pool.length - 1))]);
      let worth = 0;
      picks.forEach((s, k) => {
        const share = k ? 0.7 : 1;
        const roll = lo + rand(rng) * (hi - lo);
        const v = Math.round(roll * share * (SIZE[s] ?? 1) * (rarity === 'uncommon' && picks.length > 1 ? 0.8 : 1) * 100) / 100;
        stats[s] = Math.max(0.01, v);
        worth += (stats[s]! / (SIZE[s] ?? 1)) / ((lo + hi) / 2);
      });
      const affinity = BIOME[adj];
      let fx: (typeof fxs)[number] | undefined;
      if (rarity === 'rare' && i % 4 !== 3) {
        fx = fxs[i % fxs.length];
        // A part from a biome with a season of its own sometimes thrives in that season instead.
        if (affinity && SEASON[affinity] && slot !== 'plating' && slot !== 'sensor' && i % 7 === 2) fx = ['seasonDamage', SEASON[affinity]!, 0.15];
      }
      const e = fx && effect(fx);
      const parts = rarity === 'rare' ? 1.7 : picks.length > 1 ? 1.36 : 1;
      const baseValue = Math.max(4, Math.round(VALUE[rarity] * (0.5 + 0.5 * (worth / parts)) * (e ? 1.08 : rarity === 'rare' ? 0.85 : 1)));
      add({ name: `${adj} ${NOUNS[noun].word}`, rarity, slot, stats, baseValue, ...(affinity ? { affinity } : {}), ...(e ? { special: FX_TEXT[e.kind](e), effect: e } : {}) }, { noun, adj, mk: 1 });
    });
  }
}

function named(list: Named[], rarity: 'epic' | 'legendary'): void {
  for (const it of list) {
    const e = effect(it.fx);
    const worth = Object.entries(it.stats).reduce((a, [k, v]) => a + (k === 'chainTargets' ? v * 0.14 : v / (SIZE[k as StatKey] ?? 1)), 0) / (rarity === 'epic' ? 0.25 : 0.6);
    const affinity = PAINT_BIOME[it.paint];
    add({
      name: it.name, rarity, slot: NOUNS[it.noun].slot, stats: it.stats, baseValue: Math.round(VALUE[rarity] * (0.5 + 0.5 * worth)),
      ...(affinity ? { affinity } : {}), special: FX_TEXT[e.kind](e), effect: e,
    }, { noun: it.noun, adj: '', mk: 1, ornament: it.ornament, paint: it.paint });
  }
}
named(EPICS, 'epic');
named(LEGENDARIES, 'legendary');

for (const x of RELICS) {
  const id = `REL-${x.id}`;
  items.push({ id, name: x.name, rarity: x.rarity, slot: 'town', stats: x.stats, baseValue: x.value, buy: Math.round(x.value * 1.5), sell: Math.round(x.value * 0.6), dropWeight: WEIGHT[x.rarity], special: x.special, town: x.town } as ItemDef);
  specs.push({ id, slot: 'town', noun: x.id, adj: '', mk: 1, rarity: x.rarity });
}

// The first 500: which part, in which finish, is in the name; the named ones get their finish and ornament here.
const OLD: Record<string, [noun: string, ornament: string, paint: string]> = {
  'Hookjaw Ballista': ['crossbow', 'horns', 'iron'], 'Wyrmscale Flamer': ['flamer', 'flames', 'green'], 'Starforged Coilgun': ['coilgun', 'star', 'violet'],
  'Moonlit Crossbow': ['crossbow', 'moon', 'silver'], 'Obsidian Mortar': ['mortar', 'crystals', 'black'], 'Runed Arc Emitter': ['arcemitter', 'eye', 'sea'],
  'Ancient Sling': ['sling', 'leaf', 'stone'], 'Tuned Cannon of the Last Bell': ['cannon', 'bells', 'bronze'], 'Ember Reactor': ['reactor', 'flames', 'red'],
  'Stormfed Boiler': ['boiler', 'star', 'sea'], 'Deep-forged Gearbox': ['gearbox', 'gears', 'steel'], 'Quickened Chronometer': ['chronometer', 'wings', 'brass'],
  'Runed Capacitor': ['capacitor', 'eye', 'violet'], 'Wyrmfed Engine': ['engine', 'flames', 'green'], 'Carapace of the Hollow Choir': ['carapace', 'bells', 'white'],
  'Mesh of Woven Ash': ['mesh', 'flames', 'stone'], 'Bulkhead of Silvered Iron': ['bulkhead', 'halo', 'silver'], 'Glasshorn Ward': ['ward', 'horns', 'ice'],
  'Shell of the Sunken Lantern': ['shell', 'tentacle', 'teal'], 'Plate of the Frostbound': ['plate', 'frost', 'ice'], 'Prism of Seven Tides': ['prism', 'tentacle', 'sea'],
  'Lens of the Ticking Gull': ['lens', 'gears', 'white'], 'Beacon of the Sleepless': ['beacon', 'eye', 'red'], 'Antenna of the Orrery': ['antenna', 'star', 'gold'],
  'Scanner of the Gasmoth': ['scanner', 'wings', 'green'], 'Tracker of the Rust-Tongue': ['tracker', 'tentacle', 'rust'], 'Spool of Hollow Bells': ['spool', 'bells', 'black'],
  'Battery of the Stagbeast': ['battery', 'antlers', 'green'], 'Cell of Quiet Thunder': ['cell', 'halo', 'sea'], 'Coil of the Octopus-Bear': ['coil', 'tentacle', 'violet'],
  'Ember Heart of the Wisps': ['ember', 'halo', 'gold'], 'Mothwing Ledger': ['ledger', 'wings', 'violet'], 'Orrery of the Calendar Wheel': ['orrery', 'star', 'gold'],
  'Thornbrand Cannon Core': ['cannon', 'thorns', 'green'], 'Sunmaw Tooth': ['tooth', 'flames', 'gold'], 'Tidewright Shell': ['shell', 'crown', 'sea'],
  'Stagbeast Antler Coil': ['coil', 'antlers', 'wood'], 'Gull Chronometer': ['chronometer', 'wings', 'white'], "Oktal's Stolen Arm": ['arm', 'tentacle', 'rust'], 'Frostbell Lens': ['lens', 'bells', 'ice'],
};
const WORDS: [string, string][] = [['Battery Pack', 'batterypack'], ['Arc Emitter', 'arcemitter'], ['Flamethrower', 'flamer'], ['Chronograph', 'chronometer'], ...Object.entries(NOUNS).filter(([, v]) => !v.fresh).map(([k, v]): [string, string] => [v.word, k])];
const old = base.map((it): Spec => {
  const extra = { slot: it.slot, rarity: it.rarity, ...(it.affinity ? { affinity: it.affinity } : {}) };
  const o = OLD[it.name];
  if (o) return { id: it.id, ...extra, noun: o[0], adj: '', mk: 1, ornament: o[1], paint: o[2] };
  if (it.rarity === 'epic' || it.rarity === 'legendary') throw new Error(`no look for ${it.name} (${it.slot})`);
  const mk = / Mk (I+V?|V)$/.exec(it.name);
  const bare = it.name.replace(/ Mk [IV]+$/, '');
  const w = WORDS.find(([word]) => bare.endsWith(word));
  if (!w) throw new Error(`no part in the name of ${it.name}`);
  return { id: it.id, ...extra, noun: w[1], adj: bare.slice(0, -w[0].length).trim(), mk: mk ? ['I', 'II', 'III', 'IV', 'V'].indexOf(mk[1]) + 1 : 1 };
});

writeFileSync(path, JSON.stringify(items, null, 0).replace(/\},\{"id"/g, '},\n{"id"') + '\n');
writeFileSync(new URL('../art/items/specs.json', import.meta.url), '[\n' + [...old, ...specs].map((s) => JSON.stringify(s)).join(',\n') + '\n]\n');
const by = (r: Rarity) => items.filter((i) => i.rarity === r).length;
console.log(`${items.length} items: ${(['common', 'uncommon', 'rare', 'epic', 'legendary'] as Rarity[]).map((r) => `${by(r)} ${r}`).join(', ')}; ${items.filter((i) => i.slot === 'town').length} relics`);

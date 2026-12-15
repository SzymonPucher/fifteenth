// Imports the 500-item design CSV into src/data/items.json.
// Usage: npx tsx scripts/import-items.ts [path/to/fifteenth_items_v3.csv]
// Adds a biome affinity per item and a machine-readable effect for hand-written specials.
import { readFileSync, writeFileSync } from 'node:fs';
import type { BiomeId, ItemDef, ItemEffect, Rarity, Slot, StatKey } from '../src/core/types';
import { ITEM_EFFECTS } from './item-effects';

const csvPath = process.argv[2] ?? new URL('../src/data/source/fifteenth_items_v3.csv', import.meta.url);
const text = readFileSync(csvPath, 'utf8').replace(/^﻿/, '');

function parseCsv(src: string): string[][] {
  const rows: string[][] = [];
  let row: string[] = [];
  let cell = '';
  let q = false;
  for (let i = 0; i < src.length; i++) {
    const c = src[i];
    if (q) {
      if (c === '"' && src[i + 1] === '"') { cell += '"'; i++; }
      else if (c === '"') q = false;
      else cell += c;
    } else if (c === '"') q = true;
    else if (c === ',') { row.push(cell); cell = ''; }
    else if (c === '\n' || c === '\r') {
      if (c === '\r' && src[i + 1] === '\n') i++;
      row.push(cell); cell = '';
      if (row.some((x) => x !== '')) rows.push(row);
      row = [];
    } else cell += c;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  return rows;
}

const STAT_MAP: Record<string, StatKey> = {
  'Damage': 'damage', 'Fire rate': 'fireRate', 'Range': 'range', 'Armor-piercing': 'armorPiercing',
  'Critical chance': 'critChance', 'Splash radius': 'splashRadius', 'Burn damage': 'burnDamage',
  'Chain targets': 'chainTargets', 'Machine HP': 'machineHp', 'Armor': 'armor', 'Slow': 'slow',
  'Gold per kill': 'goldPerKill', 'Drop chance': 'dropChance', 'Production speed': 'productionSpeed',
};

// Plan: frost/slow/armor -> Frostmarch; burn/splash/fire rate -> Ashlands; chain/HP/drop -> Deepwood;
// AP/damage/production -> Clockwork; crit/range/drop -> Gloam. Gold per kill -> Drowned Coast (salvage).
const STAT_BIOME: Record<StatKey, BiomeId> = {
  slow: 'frostmarch', armor: 'frostmarch',
  burnDamage: 'ashlands', splashRadius: 'ashlands', fireRate: 'ashlands',
  chainTargets: 'deepwood', machineHp: 'deepwood', dropChance: 'deepwood',
  armorPiercing: 'clockwork', damage: 'clockwork', productionSpeed: 'clockwork',
  critChance: 'gloam', range: 'gloam',
  goldPerKill: 'drowned',
};

const NAME_BIOME: [RegExp, BiomeId][] = [
  [/frost|ice|glacier|rime|winter|cold/i, 'frostmarch'],
  [/ember|cinder|ash|flame|sunmaw|wyrm|obsidian|magma/i, 'ashlands'],
  [/tide|sunken|gull|harbor|salt|drowned|shell/i, 'drowned'],
  [/moss|stag|spore|oktal|octopus|thorn|root/i, 'deepwood'],
  [/clock|gear|coil|orrery|chrono|boiler|rust/i, 'clockwork'],
  [/hollow|bell|moon|gloam|choir|lantern|moth|sleepless/i, 'gloam'],
];

const rows = parseCsv(text);
const header = rows.shift()!;
const col = (name: string) => header.indexOf(name);

const items: ItemDef[] = rows.map((r, idx) => {
  const rarity = r[col('rarity')].toLowerCase() as Rarity;
  const stats: Partial<Record<StatKey, number>> = {};
  const order: StatKey[] = [];
  for (let i = 1; i <= 3; i++) {
    const s = r[col(`stat_${i}`)];
    const v = r[col(`value_${i}`)];
    if (!s) continue;
    const key = STAT_MAP[s];
    if (!key) throw new Error(`Unknown stat ${s} on row ${idx + 2}`);
    const n = parseFloat(v.replace('+', '').replace('%', ''));
    stats[key] = (stats[key] ?? 0) + (v.includes('%') ? n / 100 : n);
    order.push(key);
  }
  const id = r[col('id')];
  const name = r[col('name')];
  let affinity: BiomeId | undefined;
  if (rarity !== 'common') {
    affinity = NAME_BIOME.find(([re]) => re.test(name))?.[1] ?? STAT_BIOME[order[0]];
  }
  const special = r[col('special')] || undefined;
  const effect: ItemEffect | undefined = ITEM_EFFECTS[id];
  const def: ItemDef = {
    id, name, rarity, slot: r[col('slot')].toLowerCase() as Slot, stats,
    baseValue: Number(r[col('base_value')]), buy: Number(r[col('shop_buy')]), sell: Number(r[col('shop_sell')]),
    dropWeight: Number(r[col('drop_weight')]),
  };
  if (affinity) def.affinity = affinity;
  if (special) def.special = special;
  if (effect) def.effect = effect;
  return def;
});

writeFileSync(new URL('../src/data/items.json', import.meta.url), JSON.stringify(items));
const withFx = items.filter((i) => i.effect).length;
const special = items.filter((i) => i.special).length;
console.log(`wrote ${items.length} items, ${special} with specials, ${withFx} with mechanical effects`);

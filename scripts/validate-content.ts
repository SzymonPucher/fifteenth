// Content validation: checks every data file for broken references, duplicate ids/names,
// out-of-range numbers and maps that cannot be played. Run with `npm run validate`.
import { existsSync, readFileSync } from 'node:fs';
import { content } from '../src/core/content';
import icons from '../src/data/item-icons.json';
import { pathOf, pointAt, pointInPoly } from '../src/core/path';
import { RARITIES, SLOTS } from '../src/core/types';
import { enemyCost } from '../src/core/waves';

const errors: string[] = [];
const warnings: string[] = [];
const err = (m: string) => errors.push(m);
const warn = (m: string) => warnings.push(m);

function dupes(kind: string, list: { id: string; name?: string }[]) {
  const ids = new Set<string>();
  const names = new Map<string, string>();
  for (const x of list) {
    if (ids.has(x.id)) err(`${kind}: duplicate id ${x.id}`);
    ids.add(x.id);
    if (x.name) {
      const k = x.name.toLowerCase();
      if (names.has(k)) warn(`${kind}: duplicate name "${x.name}" (${names.get(k)} and ${x.id})`);
      names.set(k, x.id);
    }
  }
}

const biomeIds = new Set(content.biomes.map((b) => b.id));
const enemyIds = new Set(content.enemies.map((e) => e.id));
const itemIds = new Set(content.items.map((i) => i.id));
const machineIds = new Set(content.machines.map((m) => m.id));
const facilityIds = new Set(content.facilities.map((f) => f.id));

// Items
dupes('item', content.items);
let flavorOnly = 0;
const valueByRarity: Record<string, number[]> = {};
for (const it of content.items) {
  if (!RARITIES.includes(it.rarity)) err(`item ${it.id}: bad rarity ${it.rarity}`);
  if (it.slot !== 'town' && !SLOTS.includes(it.slot)) err(`item ${it.id}: bad slot ${it.slot}`);
  if (!(it.baseValue > 0)) err(`item ${it.id}: baseValue must be positive`);
  if (it.affinity && !biomeIds.has(it.affinity)) err(`item ${it.id}: unknown affinity ${it.affinity}`);
  for (const [k, v] of Object.entries(it.stats)) {
    if (typeof v !== 'number' || !Number.isFinite(v)) err(`item ${it.id}: stat ${k} is not a number`);
    else if (k !== 'chainTargets' && Math.abs(v) > 1.5) warn(`item ${it.id}: stat ${k}=${v} looks too large`);
  }
  if (it.slot === 'town' && !Object.keys(it.town ?? {}).length && !Object.keys(it.stats).length) err(`item ${it.id}: a relic that does nothing`);
  if (it.special && !it.effect && it.slot !== 'town') flavorOnly++;
  (valueByRarity[it.rarity] ??= []).push(it.baseValue);
}
if (content.items.length < 1000) err(`items: only ${content.items.length}, expected at least 1000`);
const drawn = new Set<string>();
for (const [slot, ids] of Object.entries(icons.slots)) {
  if (!existsSync(new URL(`../public/assets/items_${slot}.webp`, import.meta.url))) err(`items: the icon sheet of ${slot} is missing`);
  for (const id of ids) {
    if (drawn.has(id)) err(`item ${id}: two icons`);
    drawn.add(id);
    if (!itemIds.has(id) || content.items.find((i) => i.id === id)!.slot !== slot) err(`item icon ${id}: not an item for ${slot}`);
  }
}
for (const it of content.items) if (!drawn.has(it.id)) err(`item ${it.id}: no icon`);
for (let i = 1; i < RARITIES.length; i++) {
  const lo = valueByRarity[RARITIES[i - 1]] ?? [];
  const hi = valueByRarity[RARITIES[i]] ?? [];
  const avg = (a: number[]) => a.reduce((s, c) => s + c, 0) / Math.max(1, a.length);
  if (avg(hi) <= avg(lo)) err(`items: average value of ${RARITIES[i]} is not above ${RARITIES[i - 1]}`);
}
for (const s of SLOTS) for (const r of RARITIES) if (!content.items.some((i) => i.slot === s && i.rarity === r)) warn(`items: no ${r} ${s}`);

// Machines
dupes('machine', content.machines);
const families = new Set(content.machines.map((m) => m.family));
if (content.machines.length <= 100) err(`machines: only ${content.machines.length}, expected more than 100`);
const PUBLIC = new URL('../public/assets/', import.meta.url);
const sheets = JSON.parse(readFileSync(new URL('machines.json', PUBLIC), 'utf8')) as Record<string, { file: string }>;
for (const m of content.machines) {
  if (!sheets[m.id]) err(`machine ${m.id}: no sprite sheet`);
  else if (!existsSync(new URL(sheets[m.id].file, PUBLIC))) err(`machine ${m.id}: ${sheets[m.id].file} is missing`);
  if (!existsSync(new URL(`machine_${m.id}.webp`, PUBLIC))) err(`machine ${m.id}: no portrait`);
  if (m.plan && !['rare', 'epic', 'legendary'].includes(m.plan)) err(`machine ${m.id}: bad plan rarity ${m.plan}`);
}
for (const m of content.machines) {
  if (!(m.cost > 0)) err(`machine ${m.id}: cost must be positive`);
  if (!(m.buildDays >= 1)) err(`machine ${m.id}: buildDays must be at least 1`);
  if (!(m.hp > 0)) err(`machine ${m.id}: hp must be positive`);
  if (m.footprint.w <= 0 || m.footprint.h <= 0) err(`machine ${m.id}: bad footprint`);
  if (m.behavior === 'barricade' && m.slots.some((s) => s !== 'plating' && s !== 'core')) err(`machine ${m.id}: barricades take only plating and core`);
  if (m.placement === 'off' && m.behavior !== 'barricade' && m.slots.length !== 5) err(`machine ${m.id}: attack machines need all five slots`);
  if (m.damage > 0 && !(m.range > 0)) err(`machine ${m.id}: damage but no range`);
  if (!m.flavor) warn(`machine ${m.id}: no flavor text`);
}
for (const f of families) {
  const n = content.machines.filter((m) => m.family === f).length;
  if (n < 3) warn(`machines: family ${f} has only ${n} variants`);
}

// Enemies
dupes('enemy', content.enemies);
for (const e of content.enemies) {
  if (!(e.hp > 0) || !(e.speed > 0)) err(`enemy ${e.id}: hp and speed must be positive`);
  if (e.armor < 0 || e.armor > 0.6) err(`enemy ${e.id}: armor ${e.armor} outside 0..0.6`);
  if (e.dropChance < 0 || e.dropChance > 1) err(`enemy ${e.id}: dropChance outside 0..1`);
  if (e.boss && (!e.season || !e.phases || e.phases.length !== 3)) err(`boss ${e.id}: needs a season and three phases`);
  if (!Number.isFinite(enemyCost(e))) err(`enemy ${e.id}: cost is not finite`);
}
const seasonsWithBoss = new Set(content.enemies.filter((e) => e.boss).map((e) => e.season));
for (const s of ['winter', 'spring', 'summer', 'autumn']) if (!seasonsWithBoss.has(s as never)) err(`bosses: none for ${s}`);

// Facilities and maps
dupes('facility', content.facilities);
for (const f of content.facilities) {
  if (!biomeIds.has(f.biome)) err(`facility ${f.id}: unknown biome ${f.biome}`);
  for (const e of f.enemies) if (!enemyIds.has(e)) err(`facility ${f.id}: unknown enemy ${e}`);
  for (const b of f.bosses) if (!enemyIds.has(b) || !content.enemies.find((x) => x.id === b)?.boss) err(`facility ${f.id}: ${b} is not a boss`);
  const { width, height, path, features } = f.map;
  if (path.length < 2) err(`facility ${f.id}: path needs at least two points`);
  for (const [x, y] of path) if (x < -1 || y < -1 || x > width + 1 || y > height + 1) err(`facility ${f.id}: path point ${x},${y} is off the map`);
  const g = pathOf(f.map);
  if (g.length < 20) warn(`facility ${f.id}: path is short (${g.length.toFixed(1)} tiles)`);
  // The road may only pass through water, lava or ice (on bridges), never through rocks, trees and the like.
  for (let s = 0; s < g.length; s += 0.5) {
    const p = pointAt(g, s);
    const hit = features.find((ft) => !ft.buildable && !['water', 'lava', 'ice'].includes(ft.kind) && pointInPoly(p.x, p.y, ft.poly));
    if (hit) { err(`facility ${f.id}: the road runs through ${hit.kind} at ${p.x.toFixed(1)},${p.y.toFixed(1)}`); break; }
  }
  const [bx, by] = path[path.length - 1];
  if (bx < 1 || by < 1 || bx > width - 1 || by > height - 1) err(`facility ${f.id}: the base sits on the map edge`);
  // Count free buildable tiles near the road.
  let free = 0;
  for (let x = 0.5; x < width; x++)
    for (let y = 0.5; y < height; y++) {
      if (features.some((ft) => !ft.buildable && pointInPoly(x, y, ft.poly))) continue;
      free++;
    }
  if (free < width * height * 0.4) warn(`facility ${f.id}: only ${free} buildable tiles`);
  if (f.tier === 'starting' && f.contractCost > 400) warn(`facility ${f.id}: starting facility is expensive`);
}
const starters = content.facilities.filter((f) => f.tier === 'starting');
if (starters.length !== 3) err(`facilities: expected three starting facilities, found ${starters.length}`);

// Events
dupes('event', content.events);
const KNOWN = new Set(['gold', 'goldRange', 'item', 'loseItem', 'shopClosed', 'modifier', 'nextWaveDrops', 'nextWaveHp', 'contractDiscount', 'itemShopDiscount', 'flag', 'unflag', 'schedule', 'machine', 'unlock', 'damageBarricades', 'repairBarricades', 'speedOrders', 'log', 'plan', 'relic']);
const setFlags = new Set<string>();
const eventIds = new Set(content.events.map((e) => e.id));
for (const ev of content.events) for (const o of ev.options) for (const ef of o.effects) if (ef.type === 'flag') setFlags.add(String(ef.flag));
for (const ev of content.events) {
  if (!ev.options.length) err(`event ${ev.id}: no options`);
  for (const fl of ev.requiresFlags ?? []) if (!setFlags.has(fl)) err(`event ${ev.id}: requires flag ${fl} that nothing sets`);
  for (const o of ev.options)
    for (const ef of o.effects) {
      if (!KNOWN.has(ef.type)) err(`event ${ev.id}: unknown effect ${ef.type}`);
      if (ef.type === 'schedule' && !eventIds.has(String(ef.event))) err(`event ${ev.id}: schedules unknown event ${String(ef.event)}`);
      if (ef.type === 'machine' && ef.id && !machineIds.has(String(ef.id))) err(`event ${ev.id}: unknown machine ${String(ef.id)}`);
      if (ef.type === 'item' && ef.id && !itemIds.has(String(ef.id))) err(`event ${ev.id}: unknown item ${String(ef.id)}`);
    }
  if (ev.trigger === 'chain' && !content.events.some((x) => x.options.some((o) => o.effects.some((ef) => ef.type === 'schedule' && ef.event === ev.id)))) warn(`event ${ev.id}: chain event that nothing schedules`);
}
void facilityIds;

console.log(`Content: ${content.items.length} items, ${content.machines.length} machines (${families.size} families), ${content.enemies.length} enemies, ${content.facilities.length} facilities, ${content.events.length} events.`);
console.log(`${flavorOnly} item specials are flavor text only.`);
for (const w of warnings) console.log('warn  ' + w);
for (const e of errors) console.log('ERROR ' + e);
console.log(`${errors.length} errors, ${warnings.length} warnings`);
process.exit(errors.length ? 1 : 0);

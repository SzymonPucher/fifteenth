// Content validation: checks every data file for broken references, duplicate ids/names,
// out-of-range numbers, event invariants, sentence lengths, numeric contracts, and maps.
// Run with `npm run validate`.
import { existsSync, readFileSync } from 'node:fs';
import { content } from '../src/core/content';
import icons from '../src/data/item-icons.json';
import { pathOf, pointAt, pointInPoly } from '../src/core/path';
import { optionEffects } from '../src/core/events';
import { BURSTS, RARITIES, SLOTS, TONES, type EventDef, type EventEffect, type EventOption } from '../src/core/types';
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

/** Count sentences cleanly, ignoring ellipses, common abbreviations, initials, and decimals. */
export function countSentences(raw: string): number {
  let s = raw.replace(/\r/g, '').trim();
  if (!s) return 0;
  // Normalize paragraph breaks so each paragraph terminator counts.
  s = s.replace(/\n+/g, ' ');
  // Remove ellipses (both ASCII and Unicode).
  s = s.replace(/\.{3,}|…/g, '');
  // Remove decimals like 3.5 or 1.25.
  s = s.replace(/(\d)\.(\d)/g, '$1$2');
  // Protect common abbreviations (case-insensitive).
  s = s.replace(/\b(Mr|Mrs|Ms|Dr|St|Jr|Sr|Prof|Capt|Lt|Sgt|Col|Gen|Rev|No|Ch|vs|etc|e\.g|i\.e|p\.m|a\.m)\./gi, '$1');
  // Protect single-letter initials followed by a space and capitalized word, e.g. "A. Marchetti".
  s = s.replace(/\b([A-Z])\.\s+(?=[A-Z])/g, '$1 ');
  // Protect initials like "U.S." / "B.C."
  s = s.replace(/\b([A-Z])\.([A-Z])\./g, '$1$2');
  // Count sentence-ending punctuation runs, allowing closing quotes/brackets after terminator.
  const matches = s.match(/[.!?]+(?:["'”’)\]]+)?(?=\s|$)/g);
  return matches ? matches.length : 1;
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
  if (n < 3 && f !== 'tally') warn(`machines: family ${f} has only ${n} variants`);
}

// Enemies
dupes('enemy', content.enemies);
const DAMAGE_TYPES = ['physical', 'explosive', 'electric', 'fire', 'frost'] as const;
const enemyArt = JSON.parse(readFileSync(new URL('manifest.json', PUBLIC), 'utf8')) as { final: Record<string, string>; sheets: Record<string, { file: string }> };
for (const e of content.enemies) {
  if (!(e.hp > 0) || !(e.speed > 0)) err(`enemy ${e.id}: hp and speed must be positive`);
  if (e.armor < 0 || e.armor > 0.6) err(`enemy ${e.id}: armor ${e.armor} outside 0..0.6`);
  if (e.dropChance < 0 || e.dropChance > 1) err(`enemy ${e.id}: dropChance outside 0..1`);
  if (e.boss && (!e.season || !e.phases || e.phases.length !== 3)) err(`boss ${e.id}: needs a season and three phases`);
  if (!Number.isFinite(enemyCost(e))) err(`enemy ${e.id}: cost is not finite`);
  if (!e.flavor) err(`enemy ${e.id}: no flavor text`);
  if (e.tone && !TONES.includes(e.tone)) err(`enemy ${e.id}: unknown tone ${e.tone}`);
  if (e.burst && !BURSTS.includes(e.burst)) err(`enemy ${e.id}: unknown burst ${e.burst}`);
  for (const [k, v] of Object.entries(e.takes ?? {})) if (!DAMAGE_TYPES.includes(k as never) || !(v >= 0.25 && v <= 2.5)) err(`enemy ${e.id}: takes ${k} ${v}`);
  const lets = e.abilities.includes('spill') || e.abilities.includes('brood');
  if (lets !== !!e.spawn) err(`enemy ${e.id}: ${lets ? 'lets out nobody' : 'names somebody it never lets out'}`);
  // Whoever comes out of it may let out others, but never itself again
  const line = [e.id];
  for (let s = e.spawn; s; s = content.enemies.find((x) => x.id === s)?.spawn) {
    if (!enemyIds.has(s)) { err(`enemy ${e.id}: lets out unknown ${s}`); break; }
    if (line.includes(s) || line.length > 3) { err(`enemy ${e.id}: ${[...line, s].join(' > ')} has no end`); break; }
    line.push(s);
  }
  const sheet = enemyArt.sheets[e.id];
  if (!sheet || !existsSync(new URL(sheet.file, PUBLIC))) err(`enemy ${e.id}: no sprite sheet`);
  if (!enemyArt.final[`enemy_${e.id}`] || !existsSync(new URL(enemyArt.final[`enemy_${e.id}`], PUBLIC))) err(`enemy ${e.id}: no portrait`);
}
const comesTo = new Map<string, number>();
// The twelve oldest enemies used to be everywhere
const OLDEST = content.enemies.slice(0, 12).map((e) => e.id);
for (const f of content.facilities) for (const id of new Set(f.enemies)) comesTo.set(id, (comesTo.get(id) ?? 0) + 1);
for (const id of OLDEST) if ((comesTo.get(id) ?? 0) > 3) err(`enemy ${id}: comes to ${comesTo.get(id)} towns, at most 3`);
for (const f of content.facilities) {
  const kinds = new Set(f.enemies);
  const shared = [...kinds].filter((id) => comesTo.get(id)! > 1);
  if (kinds.size < 27 || kinds.size > 30) err(`facility ${f.id}: ${kinds.size} kinds of enemies, expected 27 to 30`);
  if (shared.length > 7) err(`facility ${f.id}: shares ${shared.length} enemies with other towns, at most 7`);
  if (!f.trait) err(`facility ${f.id}: nothing said about what its attackers have in common`);
  if (!existsSync(new URL(`maps/${f.id}_small.webp`, PUBLIC))) err(`facility ${f.id}: no small picture, run art/maps/previews.py`);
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
  for (let s = 0; s < g.length; s += 0.5) {
    const p = pointAt(g, s);
    const hit = features.find((ft) => !ft.buildable && !['water', 'lava', 'ice'].includes(ft.kind) && pointInPoly(p.x, p.y, ft.poly));
    if (hit) { err(`facility ${f.id}: the road runs through ${hit.kind} at ${p.x.toFixed(1)},${p.y.toFixed(1)}`); break; }
  }
  const [bx, by] = path[path.length - 1];
  if (bx < 1 || by < 1 || bx > width - 1 || by > height - 1) err(`facility ${f.id}: the base sits on the map edge`);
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
const EVENT_FILES = [
  'events.json',
  'stories/arrivals.json',
  'stories/beasts.json',
  'stories/machines.json',
  'stories/omens.json',
  'stories/places.json',
  'stories/road.json',
  'stories/seasons.json',
  'stories/town.json',
  'stories/trade.json',
];
const fileOfEvent = new Map<string, string>();
const fileEvents = new Map<string, EventDef[]>();
for (const rel of EVENT_FILES) {
  const raw = JSON.parse(readFileSync(new URL(`../src/data/${rel}`, import.meta.url), 'utf8')) as EventDef[];
  fileEvents.set(rel, raw);
  for (const ev of raw) {
    if (fileOfEvent.has(ev.id)) err(`event: duplicate id ${ev.id} (${fileOfEvent.get(ev.id)} and ${rel})`);
    fileOfEvent.set(ev.id, rel);
  }
}

dupes('event', content.events);
const NEW_FX = new Set(['waveBoon', 'pact', 'upgradeItem', 'duplicateItem', 'finishOrder', 'swapEnemy', 'repairAllBarricades', 'extraWaveGold']);
const KNOWN = new Set([
  'gold', 'goldRange', 'item', 'loseItem', 'roll', 'shopClosed', 'modifier',
  'nextWaveDrops', 'nextWaveHp', 'nextWaveSpeed', 'joinWave', 'cutWave',
  'contractDiscount', 'itemShopDiscount', 'flag', 'unflag', 'schedule',
  'machine', 'unlock', 'damageBarricades', 'repairBarricades', 'speedOrders',
  'plan', 'relic',
  ...NEW_FX,
]);
const WAVE_BOON_KEYS = new Set([
  'label', 'critMult', 'critChance', 'armorStrip', 'chainBonus', 'burnTime', 'splashMult', 'opening',
  'bossDmg', 'airDmg', 'bounty', 'tierUp', 'fireRate', 'range', 'enemySlow', 'repair',
  'reviveBlockers', 'storm', 'toll', 'extraDrops', 'extraPlans',
  'physical', 'explosive', 'electric', 'fire', 'frost',
]);
const WAVE_BOON_FRACTION_KEYS = new Set([
  'critChance', 'armorStrip', 'splashMult', 'opening', 'bossDmg', 'airDmg', 'bounty', 'tierUp',
  'fireRate', 'range', 'enemySlow', 'repair', 'extraDrops', 'extraPlans',
  'physical', 'explosive', 'electric', 'fire', 'frost',
]);
const TOWN_BONUS_KEYS = new Set([
  'income', 'incomePerWave', 'interest', 'interestMax', 'bounty', 'repair', 'blockerHp',
  'blockerArmor', 'blockerRevive', 'thorns', 'highGround', 'enemySlow', 'armorStrip', 'opening',
  'physical', 'explosive', 'electric', 'fire', 'frost', 'air', 'boss', 'burnTime', 'discount',
  'noBlind', 'freeTransfer', 'noSeason', 'reveal', 'affinity', 'storm', 'toll', 'stomp',
  'plans', 'tierUp', 'secondChance', 'revive', 'regen', 'veteran', 'veteranMax',
  'critChance', 'damage', 'fireRate', 'range',
]);

function checkPlaceholders(text: string, where: string) {
  const matches = text.match(/\{[^}]*\}/g) ?? [];
  for (const m of matches) {
    if (m !== '{facility}') err(`${where}: invalid placeholder ${m}`);
  }
  if ((text.match(/\{/g) ?? []).length !== (text.match(/\}/g) ?? []).length) {
    err(`${where}: unmatched brace in text`);
  }
}

function effectPolarity(fx: EventEffect): { pos: boolean; neg: boolean } {
  let pos = false;
  let neg = false;
  const n = (k: string) => (typeof fx[k] === 'number' ? (fx[k] as number) : 0);
  switch (fx.type) {
    case 'gold': case 'extraWaveGold': if (n('amount') > 0) pos = true; if (n('amount') < 0) neg = true; break;
    case 'goldRange': if (n('max') > 0) pos = true; if (n('min') < 0) neg = true; break;
    case 'item': case 'relic': case 'plan': case 'machine': case 'unlock':
    case 'upgradeItem': case 'duplicateItem': case 'finishOrder':
    case 'contractDiscount': case 'itemShopDiscount': case 'speedOrders': case 'cutWave':
      pos = true; break;
    case 'loseItem': case 'shopClosed': case 'joinWave': case 'damageBarricades':
      neg = true; break;
    case 'repairBarricades': case 'repairAllBarricades':
      if (n('frac') > 0) pos = true; if (n('frac') < 0) neg = true; break;
    case 'modifier':
      if (n('value') > 0) pos = true; if (n('value') < 0) neg = true; break;
    case 'nextWaveHp': case 'nextWaveSpeed':
      if (n('mult') < 1) pos = true; if (n('mult') > 1) neg = true; break;
    case 'nextWaveDrops':
      if (n('mult') > 1) pos = true; if (n('mult') < 1) neg = true; break;
    case 'waveBoon':
      for (const [k, v] of Object.entries(fx)) {
        if (k === 'type' || k === 'label') continue;
        if (typeof v === 'number') { if (v > 0) pos = true; if (v < 0) neg = true; }
      }
      break;
    case 'pact': {
      const town = fx.town as Record<string, unknown> | undefined;
      if (town) for (const v of Object.values(town)) if (typeof v === 'number') { if (v > 0) pos = true; if (v < 0) neg = true; }
      break;
    }
  }
  return { pos, neg };
}

function optionIsDoubleEdged(o: EventOption): boolean {
  let pos = false;
  let neg = false;
  for (const fx of optionEffects(o)) {
    const p = effectPolarity(fx);
    if (p.pos) pos = true;
    if (p.neg) neg = true;
  }
  return pos && neg;
}

const eventIds = new Set(content.events.map((e) => e.id));
const eventEffects = content.events.flatMap((ev) => ev.options.flatMap(optionEffects));
const setFlags = new Set(eventEffects.filter((ef) => ef.type === 'flag').map((ef) => String(ef.flag)));
for (const e of content.enemies) setFlags.add(`boss:${e.id}`);
const scheduled = new Set(eventEffects.filter((ef) => ef.type === 'schedule').map((ef) => String(ef.event)));
const usedFlags = new Set(content.events.flatMap((ev) => [...(ev.requiresFlags ?? []), ...(ev.forbidsFlags ?? []), ...ev.options.flatMap((o) => [...(o.requires ?? []), ...(o.forbids ?? [])])]));

// Flag -> set of arcs that set it
const flagArcs = new Map<string, Set<string>>();
for (const ev of content.events) {
  if (!ev.arc) continue;
  for (const o of ev.options) {
    for (const fx of optionEffects(o)) {
      if (fx.type === 'flag') {
        const fl = String(fx.flag);
        if (!flagArcs.has(fl)) flagArcs.set(fl, new Set());
        flagArcs.get(fl)!.add(ev.arc);
      }
    }
  }
}

// Reachability of all chain events from non-chain events
const reachable = new Set(content.events.filter((e) => e.trigger !== 'chain').map((e) => e.id));
const byId = new Map(content.events.map((e) => [e.id, e]));
for (let grew = true; grew; ) {
  grew = false;
  for (const id of [...reachable]) {
    const ev = byId.get(id);
    if (!ev) continue;
    for (const o of ev.options) {
      for (const fx of optionEffects(o)) {
        if (fx.type === 'schedule') {
          const target = String(fx.event);
          if (eventIds.has(target) && !reachable.has(target)) {
            reachable.add(target);
            grew = true;
          }
        }
      }
    }
  }
}

// Stats accumulators
let le3Total = 0;
let longCount = 0;
let doubleEdgedEvents = 0;
let newFxEvents = 0;
const fxCounts: Record<string, number> = {};
for (const k of NEW_FX) fxCounts[k] = 0;
const arcStats = new Map<string, { count: number; chapters: Set<number> }>();
let crossArcLinks = 0;
const crossArcPairs = new Set<string>();

for (const ev of content.events) {
  const file = fileOfEvent.get(ev.id) ?? '?';
  const bad = (m: string) => err(`event ${ev.id} (${file}): ${m}`);
  if (!ev.options.length) bad('no options');
  checkPlaceholders(ev.title, `event ${ev.id} (${file}) title`);
  checkPlaceholders(ev.text, `event ${ev.id} (${file}) text`);
  const sents = countSentences(ev.text);
  if (sents <= 3) le3Total++;
  else if (!ev.long) bad(`text has ${sents} sentences (>3) but lacks "long": true`);
  if (ev.long) {
    longCount++;
    if (sents <= 3) warn(`event ${ev.id} (${file}): marked "long": true but has only ${sents} sentence(s)`);
  }

  for (const id of ev.facilities ?? []) if (!facilityIds.has(id)) bad(`unknown facility ${id}`);
  for (const id of ev.biomes ?? []) if (!biomeIds.has(id)) bad(`unknown biome ${id}`);
  for (const fl of ev.requiresFlags ?? []) {
    if (!setFlags.has(fl)) bad(`requires flag ${fl} that nothing sets`);
    if (ev.arc) {
      for (const srcArc of flagArcs.get(fl) ?? []) {
        if (srcArc !== ev.arc) { crossArcLinks++; crossArcPairs.add(`${srcArc} -> ${ev.arc} (${fl})`); }
      }
    }
  }
  if (!ev.options.some((o) => !o.cost && !o.gives && !o.requires && !o.forbids)) bad('has no option that is always open (broke-player safe)');
  if (ev.options.filter((o) => !o.requires).length > 3) bad('more than three un-gated options');
  if (ev.trigger === 'chain' && !scheduled.has(ev.id)) bad('chain event that nothing schedules');
  if (ev.trigger === 'chain' && !reachable.has(ev.id)) bad('chain event is orphaned (unreachable from any non-chain event)');
  if (ev.trigger !== 'chain' && scheduled.has(ev.id)) bad('is scheduled, but not a chain event');
  if (!ev.generic) {
    if (ev.text.length < 100) warn(`event ${ev.id} (${file}): short for a story (${ev.text.length} chars)`);
    for (const o of ev.options) if (!o.outcome && !o.effects.some((ef) => ef.type === 'roll')) bad(`option "${o.label}" does not say what happens`);
  }
  if (ev.arc) {
    const a = arcStats.get(ev.arc) ?? { count: 0, chapters: new Set<number>() };
    a.count++;
    if (typeof ev.chapter === 'number') a.chapters.add(ev.chapter);
    arcStats.set(ev.arc, a);
  }

  let hasDouble = false;
  let hasNewFx = false;
  for (const o of ev.options) {
    checkPlaceholders(o.label, `event ${ev.id} (${file}) option "${o.label}" label`);
    if (o.outcome) checkPlaceholders(o.outcome, `event ${ev.id} (${file}) option "${o.label}" outcome`);
    if (optionIsDoubleEdged(o)) hasDouble = true;
    for (const fl of o.requires ?? []) {
      if (!setFlags.has(fl)) bad(`option requires flag ${fl} that nothing sets`);
      if (ev.arc) {
        for (const srcArc of flagArcs.get(fl) ?? []) {
          if (srcArc !== ev.arc) { crossArcLinks++; crossArcPairs.add(`${srcArc} -> ${ev.arc} (${fl})`); }
        }
      }
    }
    for (const ef of optionEffects(o)) {
      if (!KNOWN.has(ef.type)) bad(`unknown effect ${ef.type}`);
      if (NEW_FX.has(ef.type)) { hasNewFx = true; fxCounts[ef.type] = (fxCounts[ef.type] ?? 0) + 1; }
      if (ef.type === 'roll') {
        for (const ro of (ef.outcomes as { text: string }[])) {
          checkPlaceholders(ro.text, `event ${ev.id} (${file}) roll text`);
        }
      }
      if (ef.type === 'schedule' && !eventIds.has(String(ef.event))) bad(`schedules unknown event ${String(ef.event)}`);
      if ((ef.type === 'machine' || ef.type === 'unlock') && !machineIds.has(String(ef.machine))) bad(`unknown machine ${String(ef.machine)}`);
      if ((ef.type === 'item' || ef.type === 'relic') && ef.id && !itemIds.has(String(ef.id))) bad(`unknown item ${String(ef.id)}`);
      if (ef.type === 'item' && !ef.id && ![...RARITIES, 'find', 'treasure'].includes(String(ef.rarity))) bad(`unknown rarity ${String(ef.rarity)}`);
      if ((ef.type === 'joinWave' || ef.type === 'cutWave') && ef.enemy && !enemyIds.has(String(ef.enemy))) bad(`unknown enemy ${String(ef.enemy)}`);
      if (ef.type === 'flag' && !usedFlags.has(String(ef.flag))) warn(`event ${ev.id} (${file}): flag ${String(ef.flag)} is never looked at`);
      if (ef.type === 'waveBoon') {
        let numericKeys = 0;
        for (const [k, v] of Object.entries(ef)) {
          if (k === 'type') continue;
          if (!WAVE_BOON_KEYS.has(k)) bad(`waveBoon has unknown key "${k}"`);
          else if (k === 'label') { if (typeof v !== 'string') bad(`waveBoon.label must be string`); }
          else if (typeof v !== 'number' || !Number.isFinite(v)) bad(`waveBoon.${k} must be a finite number`);
          else {
            numericKeys++;
            if (k === 'splashMult' && v >= 1) warn(`event ${ev.id} (${file}): waveBoon.splashMult=${v} looks like a multiplier instead of additive fraction (e.g. 0.35)`);
            if (WAVE_BOON_FRACTION_KEYS.has(k) && Math.abs(v) > 1.0) warn(`event ${ev.id} (${file}): waveBoon.${k}=${v} looks unusually large for an additive fraction`);
            if (k === 'extraDrops' && v >= 1) warn(`event ${ev.id} (${file}): waveBoon.extraDrops=${v} looks like a count instead of a fraction (e.g. 0.4)`);
            if (k === 'extraPlans' && v >= 1) warn(`event ${ev.id} (${file}): waveBoon.extraPlans=${v} looks like a count instead of a fraction (e.g. 0.5)`);
            if (k === 'critMult' && Math.abs(v) >= 2) warn(`event ${ev.id} (${file}): waveBoon.critMult=${v} looks like a total mult instead of additive bonus (e.g. 0.5)`);
            if (k === 'chainBonus' && !Number.isInteger(v)) warn(`event ${ev.id} (${file}): waveBoon.chainBonus=${v} should be an integer`);
            if (k === 'reviveBlockers' && !Number.isInteger(v)) warn(`event ${ev.id} (${file}): waveBoon.reviveBlockers=${v} should be an integer`);
          }
        }
        if (numericKeys === 0) bad(`waveBoon has no numeric modifiers`);
      }
      if (ef.type === 'pact') {
        if (!ef.id || typeof ef.id !== 'string') bad(`pact missing string id`);
        if (!ef.label || typeof ef.label !== 'string') bad(`pact missing string label`);
        const town = ef.town as Record<string, unknown> | undefined;
        if (!town || typeof town !== 'object' || !Object.keys(town).length) bad(`pact "${String(ef.id)}" missing non-empty town object`);
        else {
          for (const [k, v] of Object.entries(town)) {
            if (!TOWN_BONUS_KEYS.has(k)) bad(`pact "${String(ef.id)}" has unknown town key "${k}"`);
            if (typeof v !== 'number' || !Number.isFinite(v)) bad(`pact "${String(ef.id)}".town.${k} must be a finite number`);
          }
        }
      }
      if (ef.type === 'upgradeItem' && ef.minRarity !== undefined && !RARITIES.includes(String(ef.minRarity) as never)) {
        bad(`upgradeItem has invalid minRarity "${String(ef.minRarity)}"`);
      }
      if (ef.type === 'swapEnemy') {
        if (!ef.to || !enemyIds.has(String(ef.to))) bad(`swapEnemy unknown "to" enemy "${String(ef.to)}"`);
        if (ef.from && !enemyIds.has(String(ef.from))) bad(`swapEnemy unknown "from" enemy "${String(ef.from)}"`);
      }
      if (ef.type === 'repairAllBarricades' && (typeof ef.frac !== 'number' || !Number.isFinite(ef.frac))) {
        bad(`repairAllBarricades requires finite numeric frac`);
      }
      if (ef.type === 'extraWaveGold' && (typeof ef.amount !== 'number' || !Number.isFinite(ef.amount) || ef.amount === 0)) {
        bad(`extraWaveGold requires non-zero finite numeric amount`);
      }
    }
  }
  if (hasDouble) doubleEdgedEvents++;
  if (hasNewFx) newFxEvents++;
  if (ev.arc && (ev.chapter ?? 0) >= 2 && ev.trigger !== 'chain' && !(ev.requiresFlags && ev.requiresFlags.length)) {
    bad(`has chapter ${ev.chapter} on ${ev.trigger} event without requiresFlags (can fire before Ch. 1)`);
  }
}

// Per-file and global sentence-length check (>=90% <= 3 sentences)
const totalEvents = content.events.length;
const globalLe3Pct = (le3Total / Math.max(1, totalEvents)) * 100;
if (globalLe3Pct < 90) err(`events: only ${globalLe3Pct.toFixed(1)}% (${le3Total}/${totalEvents}) have <=3 sentences (need >=90%)`);
const perFileReport: string[] = [];
for (const [rel, list] of fileEvents) {
  const le3 = list.filter((ev) => countSentences(ev.text) <= 3).length;
  const pct = (le3 / Math.max(1, list.length)) * 100;
  perFileReport.push(`  ${rel}: ${list.length} events | <=3 sent: ${le3}/${list.length} (${pct.toFixed(1)}%)`);
  if (pct < 90) err(`event file ${rel}: only ${pct.toFixed(1)}% (${le3}/${list.length}) have <=3 sentences (need >=90%)`);
}

console.log(`Content: ${content.items.length} items, ${content.machines.length} machines (${families.size} families), ${content.enemies.length} enemies, ${content.facilities.length} facilities, ${totalEvents} events.`);
console.log(`${flavorOnly} item specials are flavor text only.`);
console.log(`Event length: ${le3Total}/${totalEvents} (${globalLe3Pct.toFixed(1)}%) <=3 sentences, ${longCount} marked long:true.`);
for (const line of perFileReport) console.log(line);
console.log(`Event mechanics: ${newFxEvents}/${totalEvents} (${((newFxEvents / Math.max(1, totalEvents)) * 100).toFixed(1)}%) use new effects; ${doubleEdgedEvents}/${totalEvents} (${((doubleEdgedEvents / Math.max(1, totalEvents)) * 100).toFixed(1)}%) have double-edged options.`);
console.log(`New effect counts: ${Object.entries(fxCounts).map(([k, v]) => `${k}=${v}`).join(', ')}`);
console.log(`Arc coverage (${arcStats.size} arcs):`);
for (const [arc, st] of [...arcStats.entries()].sort()) {
  console.log(`  ${arc}: ${st.count} events, chapters [${[...st.chapters].sort((a, b) => a - b).join(', ')}]`);
}
console.log(`Cross-arc flag links: ${crossArcLinks} (${crossArcPairs.size} distinct): ${[...crossArcPairs].sort().slice(0, 12).join('; ')}${crossArcPairs.size > 12 ? '; ...' : ''}`);
for (const w of warnings) console.log('warn  ' + w);
for (const e of errors) console.log('ERROR ' + e);
console.log(`${errors.length} errors, ${warnings.length} warnings`);
process.exit(errors.length ? 1 : 0);

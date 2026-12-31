// Events: everyday ones that may come again, stories told once per run, and what earlier choices set in motion.
import { L, count } from '../i18n';
import { boonLabel, pactText } from '../i18n/effects';
import { dateOf, monthIndex, nextWaveDay, seasonOf } from './calendar';
import { balance, content, enemyDef, eventDef, facilityDef, itemDef, machineDef } from './content';
import { applySpeedup, deliver } from './economy';
import { rand, weightedPick } from './rng';
import { RARITIES, type EnemyDef, type EventDef, type EventEffect, type EventOption, type FacilityState, type ItemInstance, type Pact, type Rarity, type TownBonus, type WaveBoon } from './types';
import type { Game, Result } from './game';
import { isBlocker, log, ownedFacilities, uid } from './game';
import { MAX_EVENTS_PER_CYCLE } from './state';
import { itemsByRarity, randomRelic } from './battle';
import { findPlan, learnPlan } from './plans';
import { enemyCost, limitKinds } from './waves';

type Tone = 'good' | 'bad' | 'info';

const DEFAULT_WEIGHT = 5;

const WAVE_BOON_KEYS: (keyof WaveBoon)[] = [
  'critMult', 'critChance', 'armorStrip', 'chainBonus', 'burnTime', 'splashMult', 'opening',
  'bossDmg', 'airDmg', 'bounty', 'tierUp', 'fireRate', 'range', 'enemySlow', 'repair',
  'reviveBlockers', 'storm', 'toll', 'extraDrops', 'extraPlans',
  'physical', 'explosive', 'electric', 'fire', 'frost',
];

const BOON_LABELS: Record<Exclude<keyof WaveBoon, 'label'>, [string, string, 'pct' | 'int' | 'sec' | 'mult' | 'pm']> = {
  critMult: ['crit damage', 'obrażeń kryt.', 'mult'],
  critChance: ['crit chance', 'szansy na kryt.', 'pct'],
  armorStrip: ['enemy armor stripped', 'zdjętego pancerza wrogów', 'pct'],
  chainBonus: ['chain targets', 'celów łańcucha', 'int'],
  burnTime: ['burn duration', 'czasu podpalenia', 'sec'],
  splashMult: ['splash radius', 'promienia rozprysku', 'pct'],
  opening: ['opening fire rate', 'szybkostrzelności na start', 'pct'],
  bossDmg: ['boss damage', 'obrażeń w bossów', 'pct'],
  airDmg: ['anti-air damage', 'obrażeń przeciwlotniczych', 'pct'],
  bounty: ['enemy bounty', 'nagrody za wrogów', 'pct'],
  tierUp: ['drop tier upgrade', 'szansy na lepszy łup', 'pct'],
  fireRate: ['fire rate', 'szybkostrzelności', 'pct'],
  range: ['range', 'zasięgu', 'pct'],
  enemySlow: ['enemy slow', 'spowolnienia wrogów', 'pct'],
  repair: ['post-wave repair', 'naprawy po fali', 'pct'],
  reviveBlockers: ['barricade revives', 'wskrzeszeń barykad', 'int'],
  storm: ['lightning strikes', 'uderzeń piorunów', 'pm'],
  toll: ['frost tolls', 'fal mrozu', 'pm'],
  extraDrops: ['wave drops', 'łupów z fali', 'pct'],
  extraPlans: ['plan chance', 'szansy na plany', 'pct'],
  physical: ['physical damage', 'obrażeń fizycznych', 'pct'],
  explosive: ['explosive damage', 'obrażeń wybuchowych', 'pct'],
  electric: ['electric damage', 'obrażeń elektrycznych', 'pct'],
  fire: ['fire damage', 'obrażeń od ognia', 'pct'],
  frost: ['frost damage', 'obrażeń od mrozu', 'pct'],
};

function fmtBoonPart(k: Exclude<keyof WaveBoon, 'label'>, v: number): string {
  const [en, pl, unit] = BOON_LABELS[k];
  const name = L(en, pl);
  const sign = v >= 0 ? '+' : '';
  if (unit === 'pct') return `${sign}${Math.round(v * 100)}% ${name}`;
  if (unit === 'int') return `${sign}${Math.round(v)} ${name}`;
  if (unit === 'sec') return `${sign}${v}s ${name}`;
  if (unit === 'mult') return `${sign}${v.toFixed(1).replace(/\.0$/, '')}x ${name}`;
  return `${sign}${v}/min ${name}`;
}

/** Human-readable parts of a queued wave boon (used by outcome log and HUD tooltips). */
export function formatWaveBoon(boon: WaveBoon): string[] {
  const parts: string[] = [];
  for (const k of WAVE_BOON_KEYS) {
    if (k === 'label') continue;
    const v = boon[k];
    if (typeof v === 'number' && v !== 0 && Number.isFinite(v)) parts.push(fmtBoonPart(k, v));
  }
  return parts;
}

/** True if another event may fire in the current wave cycle (hard cap: 1 or 2, never > 2). */
export const canFireEvent = (g: Game): boolean => !g.pendingEvent && g.eventsThisCycle < Math.min(MAX_EVENTS_PER_CYCLE, g.cycleEventCap);

// ---------- Which event comes up ----------

const fitsPlace = (e: EventDef, id: string): boolean => (!e.facilities || e.facilities.includes(id)) && (!e.biomes || e.biomes.includes(facilityDef(id).biome));

/** The settlements an event could happen at. */
function placesFor(g: Game, e: EventDef): FacilityState[] {
  return ownedFacilities(g).filter((f) => fitsPlace(e, f.id));
}

/** Whether an answer could weaken the defence. The first wave is met with a few machines, and one lost order can decide it. */
const isRisky = (e: EventDef): boolean => e.options.some((o) => optionEffects(o).some((fx) => {
  const n = (k: string) => Number(fx[k] ?? 0);
  switch (fx.type) {
    case 'shopClosed': case 'joinWave': case 'damageBarricades': case 'loseItem': case 'swapEnemy': return true;
    case 'nextWaveHp': case 'nextWaveSpeed': return n('mult') > 1;
    case 'nextWaveDrops': return n('mult') < 1;
    case 'modifier': return n('value') < 0;
    case 'gold': case 'extraWaveGold': return n('amount') < 0;
    case 'goldRange': return n('min') < 0;
    case 'repairAllBarricades': return n('frac') < 0;
    case 'waveBoon':
      return WAVE_BOON_KEYS.some((k) => k !== 'label' && typeof fx[k] === 'number' && (fx[k] as number) < 0);
    case 'pact': {
      const town = fx.town as Record<string, unknown> | undefined;
      return !!town && Object.values(town).some((v) => typeof v === 'number' && v < 0);
    }
    default: return false;
  }
}));

export function eventCanFire(g: Game, e: EventDef, trigger: EventDef['trigger'], facilityId?: string): boolean {
  if (e.trigger !== trigger) return false;
  const date = dateOf(g.day);
  const m = monthIndex(date);
  if (m === 0 && trigger === 'periodic' && isRisky(e)) return false;
  if (e.minMonth !== undefined && m < e.minMonth) return false;
  if (e.maxMonth !== undefined && m > e.maxMonth) return false;
  if (e.months && !e.months.includes(date.month)) return false;
  if (e.seasons && !e.seasons.includes(seasonOf(date.month))) return false;
  if (e.minFacilities && ownedFacilities(g).length < e.minFacilities) return false;
  if (e.requiresFlags?.some((f) => !g.flags.includes(f))) return false;
  if (e.forbidsFlags?.some((f) => g.flags.includes(f))) return false;
  if ((e.once || !e.generic) && g.flags.includes(`seen:${e.id}`)) return false;
  return facilityId ? fitsPlace(e, facilityId) : placesFor(g, e).length > 0;
}

export function rollEvent(g: Game, trigger: 'periodic' | 'expansion', facilityId?: string): void {
  if (!canFireEvent(g)) return;
  const pool = content.events.filter((e) => eventCanFire(g, e, trigger, facilityId));
  const stories = pool.filter((e) => !e.generic);
  let everyday = pool.filter((e) => e.generic);
  // The same everyday event does not come back for some months, as long as there is another.
  const rested = everyday.filter((e) => g.day - (g.eventDays[e.id] ?? -Infinity) >= balance().genericEventRest);
  if (rested.length) everyday = rested;
  const useEveryday = !stories.length || (everyday.length > 0 && rand(g.rng) < balance().genericEventShare);
  const from = useEveryday ? everyday : stories;
  if (from.length === 0) return;
  const e = weightedPick(g.rng, from, (x) => x.weight ?? DEFAULT_WEIGHT);
  const flag = e.requiresFlags?.find((f) => g.flagFrom[f]);
  openEvent(g, e, facilityId, flag && g.flagFrom[flag]);
}

/** Bring up the next event an earlier choice has set in motion, if its day has come and the cycle cap allows. */
export function nextScheduled(g: Game): boolean {
  if (!canFireEvent(g)) return false;
  while (true) {
    const i = g.scheduled.findIndex((s) => s.day <= g.day);
    if (i < 0) return false;
    const [due] = g.scheduled.splice(i, 1);
    const e = eventDef(due.eventId);
    if ((e.once || !e.generic) && g.flags.includes(`seen:${e.id}`)) continue;
    openEvent(g, e, due.facilityId, due.from);
    return true;
  }
}

function openEvent(g: Game, e: EventDef, facilityId?: string, from?: string): void {
  const own = placesFor(g, e);
  const places = own.length ? own : ownedFacilities(g);
  const stays = facilityId && g.facilities[facilityId]?.owned && g.facilities[facilityId].alive;
  g.pendingEvent = { defId: e.id, facilityId: stays ? facilityId : places[Math.floor(rand(g.rng) * places.length)]?.id, from };
  g.outcome = null;
  g.lastEventDay = g.day;
  g.eventsThisCycle++;
  g.eventDays[e.id] = g.day;
  g.stats.eventsSeen++;
  g.stats.eventCounts[e.id] = (g.stats.eventCounts[e.id] ?? 0) + 1;
}

// ---------- Prices and options ----------

/** Event prices and rewards are written for the first month and grow with the run, so that they keep mattering. */
export function eventGold(g: Game, amount: number): number {
  const b = balance();
  const v = amount * Math.min(b.eventGoldCap, Math.pow(b.eventGoldGrowth, monthIndex(dateOf(g.day))));
  return Math.abs(v) < 20 ? Math.round(v) : Math.round(v / 5) * 5;
}

/** Some options exist only because of an earlier choice. */
export const optionOffered = (g: Game, o: EventOption): boolean =>
  !o.requires?.some((f) => !g.flags.includes(f)) && !o.forbids?.some((f) => g.flags.includes(f));

/** The item an option would take: the least valuable one of at least the asked rarity, never a relic. */
export function itemToGive(g: Game, min: Rarity): ItemInstance | undefined {
  return g.inventory
    .filter((i) => itemDef(i.defId).slot !== 'town' && RARITIES.indexOf(itemDef(i.defId).rarity) >= RARITIES.indexOf(min))
    .sort((a, b) => itemDef(a.defId).baseValue - itemDef(b.defId).baseValue)[0];
}

/** Why an offered option cannot be picked right now, or null. */
export function optionBlocked(g: Game, o: EventOption): string | null {
  if (o.cost && g.gold < eventGold(g, o.cost)) return L('Not enough gold', 'Za mało złota');
  if (o.gives && !itemToGive(g, o.gives)) return L('You have no such item to spare', 'Nie masz takiego zbędnego przedmiotu');
  return null;
}

/** Text with {facility} filled in. */
export function eventText(facilityId: string | undefined, s: string): string {
  return s.replace(/\{facility\}/g, facilityId ? facilityDef(facilityId).name : L('your settlement', 'twoja osada'));
}

// ---------- Answering ----------

export function applyEventOption(g: Game, option: number): Result {
  const pe = g.pendingEvent!;
  const e = eventDef(pe.defId);
  const opt = e.options[option];
  if (!opt || !optionOffered(g, opt)) return { ok: false, error: L('No such option', 'Nie ma takiej opcji') };
  const blocked = optionBlocked(g, opt);
  if (blocked) return { ok: false, error: blocked };
  addFlag(g, `seen:${e.id}`);
  const told = [opt.outcome ?? ''];
  const title = eventText(pe.facilityId, e.title);
  g.outcome = { title, text: '', lines: [] };
  if (opt.cost) {
    const price = eventGold(g, opt.cost);
    g.gold -= price;
    note(g, L(`Paid ${price} gold.`, `Zapłacono ${price} złota.`), 'info');
  }
  if (opt.gives) {
    const it = itemToGive(g, opt.gives)!;
    g.inventory.splice(g.inventory.indexOf(it), 1);
    note(g, L(`Gave away ${itemDef(it.defId).name}.`, `Oddano: ${itemDef(it.defId).name}.`), 'info');
  }
  applyEffects(g, opt.effects, { facilityId: pe.facilityId, title, told });
  g.outcome.text = eventText(pe.facilityId, told.filter((t) => t).join('\n\n'));
  g.pendingEvent = null;
  return { ok: true };
}

/** Every effect an option can have, those of its lucky and unlucky outcomes included. */
export const optionEffects = (o: EventOption): EventEffect[] => flat(o.effects);
const flat = (list: EventEffect[]): EventEffect[] =>
  list.flatMap((fx) => (fx.type === 'roll' ? [fx, ...(fx.outcomes as { effects: EventEffect[] }[]).flatMap((x) => flat(x.effects))] : [fx]));

interface Telling {
  facilityId?: string;
  title: string;
  /** Paragraphs of what happened. */
  told: string[];
}

export function applyEffects(g: Game, effects: EventEffect[], t: Telling): void {
  for (const fx of effects) applyEffect(g, fx, t);
}

/** One line for the log and for the outcome the player reads. */
function note(g: Game, text: string, tone: Tone): void {
  log(g, text, tone);
  g.outcome?.lines.push({ text, tone });
}

function addFlag(g: Game, flag: string): void {
  if (!g.flags.includes(flag)) g.flags.push(flag);
}

const percent = (mult: number): string => `${Math.round(Math.abs(mult - 1) * 100)}%`;

/** What stories give grows with the run: a `find` is uncommon at first and rare later, a `treasure` rare and then epic. */
function randomItem(g: Game, wanted: Rarity | 'find' | 'treasure'): string {
  const month = monthIndex(dateOf(g.day));
  const rarity = wanted === 'find' ? (month < balance().findMonth ? 'uncommon' : 'rare')
    : wanted === 'treasure' ? (month < balance().treasureMonth ? 'rare' : 'epic') : wanted;
  const pool = itemsByRarity(rarity);
  return pool[Math.floor(rand(g.rng) * pool.length)].id;
}

function changeGold(g: Game, v: number): void {
  const before = g.gold;
  g.gold = Math.max(0, g.gold + v);
  if (v > 0) g.stats.goldEarned += v;
  const real = g.gold - before;
  if (real) note(g, `${real > 0 ? '+' : ''}${real} ${L('gold', 'złota')}.`, real > 0 ? 'good' : 'bad');
}

/** Threat of a settlement's next wave without its boss, and its groups. */
function coming(g: Game, facilityId: string) {
  const plan = g.nextWaves[facilityId];
  if (!plan) return null;
  const groups = plan.groups.filter((x) => !enemyDef(x.defId).boss);
  return { plan, groups, threat: groups.reduce((a, x) => a + x.count * enemyCost(enemyDef(x.defId)), 0) };
}

/** Where nothing flies, nothing flies in either: whoever walks there and is worth about as much comes instead. */
function localFor(facilityId: string, enemy: string): string {
  const d = enemyDef(enemy);
  const here = facilityDef(facilityId).enemies.map(enemyDef);
  if (!d.flying || here.some((x) => x.flying)) return enemy;
  const far = (x: EnemyDef): number => Math.abs(enemyCost(x) - enemyCost(d));
  return here.reduce((a, b) => (far(b) < far(a) ? b : a)).id;
}

/** More enemies of one kind in the next wave, worth a share of its threat. */
function joinWave(g: Game, facilityId: string, enemy: string, share: number): void {
  const c = coming(g, facilityId);
  if (!c) return;
  enemy = localFor(facilityId, enemy);
  const d = enemyDef(enemy);
  const count = Math.max(1, Math.round((c.threat * share) / enemyCost(d)));
  for (let left = count; left > 0; left -= d.group) c.plan.groups.push({ defId: enemy, count: Math.min(d.group, left) });
  limitKinds(c.plan, enemy);
  note(g, L(`${count} more will join the next wave at ${facilityDef(facilityId).name}: ${d.name}.`, `Następna fala (${facilityDef(facilityId).name}) będzie większa o ${count}: ${d.name}.`), 'bad');
}

/** Fewer enemies in the next wave, by a share of its threat; those of `enemy` stay away first. Someone always comes. */
function cutWave(g: Game, facilityId: string, share: number, enemy?: string): void {
  const c = coming(g, facilityId);
  if (!c) return;
  let left = c.threat * share;
  let gone = 0;
  const order = [...c.groups].sort((a, b) => Number(b.defId === enemy) - Number(a.defId === enemy));
  let total = c.groups.reduce((a, x) => a + x.count, 0);
  for (const grp of order) {
    const cost = enemyCost(enemyDef(grp.defId));
    while (grp.count > 0 && total > 1 && left >= cost / 2) {
      grp.count--; total--; gone++;
      left -= cost;
    }
    // The next kind is only touched once this one is gone.
    if (grp.count > 0) break;
  }
  c.plan.groups = c.plan.groups.filter((x) => x.count > 0);
  if (gone) note(g, L(`${gone} fewer enemies in the next wave at ${facilityDef(facilityId).name}.`, `Następna fala (${facilityDef(facilityId).name}) będzie mniejsza o ${gone}.`), 'good');
}

function applyEffect(g: Game, fx: EventEffect, t: Telling): void {
  const num = (k: string, d = 0) => (typeof fx[k] === 'number' ? (fx[k] as number) : d);
  const str = (k: string) => (typeof fx[k] === 'string' ? (fx[k] as string) : '');
  const fid = t.facilityId && g.facilities[t.facilityId]?.alive ? t.facilityId : ownedFacilities(g)[0]?.id;
  switch (fx.type) {
    case 'gold':
      changeGold(g, eventGold(g, num('amount')));
      break;
    case 'goldRange':
      changeGold(g, eventGold(g, num('min') + rand(g.rng) * (num('max') - num('min'))));
      break;
    case 'item':
      for (let i = 0; i < num('count', 1); i++) {
        const id = str('id') || randomItem(g, str('rarity') as Rarity | 'find' | 'treasure');
        g.inventory.push({ uid: uid(g), defId: id });
        note(g, L(`Received an item: ${itemDef(id).name}.`, `Otrzymano przedmiot: ${itemDef(id).name}.`), 'good');
      }
      break;
    case 'loseItem': {
      // Whoever helps themselves to your stores misses the relics; those are too heavy.
      const loose = g.inventory.filter((i) => itemDef(i.defId).slot !== 'town');
      if (!loose.length) break;
      const it = loose[Math.floor(rand(g.rng) * loose.length)];
      g.inventory.splice(g.inventory.indexOf(it), 1);
      note(g, L(`Lost ${itemDef(it.defId).name}.`, `Utracono: ${itemDef(it.defId).name}.`), 'bad');
      break;
    }
    case 'roll': {
      // Luck decides: one of several outcomes, each with its own telling.
      const o = weightedPick(g.rng, fx.outcomes as { weight: number; text: string; effects: EventEffect[] }[], (x) => x.weight);
      t.told.push(o.text);
      applyEffects(g, o.effects, t);
      break;
    }
    case 'shopClosed': {
      const shop = g.shops[Math.floor(rand(g.rng) * g.shops.length)];
      shop.closedUntil = Math.max(shop.closedUntil, g.day + num('days', 2));
      note(g, L(`${shop.name} is shut for ${num('days', 2)} days. Its orders are delayed.`, `${shop.name}: zamknięte na ${count(num('days', 2), 'day', 'days', 'dzień', 'dni', 'dni')}. Zamówienia się opóźnią.`), 'bad');
      break;
    }
    case 'modifier': {
      const v = num('value');
      const days = num('days', 30);
      g.modifiers.push({ id: `m${uid(g)}`, kind: str('kind'), value: v, untilDay: g.day + days });
      if (str('kind') === 'production') note(g, L(`Production ${v > 0 ? '+' : ''}${Math.round(v * 100)}% for ${days} days.`, `Produkcja ${v > 0 ? '+' : ''}${Math.round(v * 100)}% przez ${days} dni.`), v > 0 ? 'good' : 'bad');
      else note(g, L(`Machine orders cost ${Math.round(Math.abs(v) * 100)}% ${v > 0 ? 'less' : 'more'} for ${days} days.`, `Maszyny są ${v > 0 ? 'tańsze' : 'droższe'} o ${Math.round(Math.abs(v) * 100)}% przez ${days} dni.`), v > 0 ? 'good' : 'bad');
      break;
    }
    case 'nextWaveDrops':
      g.dropMultNext *= num('mult', 1);
      note(g, `${L('Drops from the next wave', 'Łupy z następnej fali')}: ${num('mult') > 1 ? '+' : '-'}${percent(num('mult', 1))}.`, num('mult') > 1 ? 'good' : 'bad');
      break;
    case 'nextWaveHp':
      g.enemyHpNext *= num('mult', 1);
      note(g, L(`Enemies of the next wave have ${percent(num('mult', 1))} ${num('mult') > 1 ? 'more' : 'less'} HP.`, `Wrogowie z następnej fali mają o ${percent(num('mult', 1))} ${num('mult') > 1 ? 'więcej' : 'mniej'} HP.`), num('mult') > 1 ? 'bad' : 'good');
      break;
    case 'nextWaveSpeed':
      g.enemySpeedNext *= num('mult', 1);
      note(g, L(`Enemies of the next wave are ${percent(num('mult', 1))} ${num('mult') > 1 ? 'faster' : 'slower'}.`, `Wrogowie z następnej fali są o ${percent(num('mult', 1))} ${num('mult') > 1 ? 'szybsi' : 'wolniejsi'}.`), num('mult') > 1 ? 'bad' : 'good');
      break;
    case 'joinWave':
      if (fid) joinWave(g, fid, str('enemy'), num('share', 0.1));
      break;
    case 'cutWave':
      if (fid) cutWave(g, fid, num('share', 0.1), str('enemy'));
      break;
    case 'contractDiscount':
      g.contractDiscount = Math.max(g.contractDiscount, num('value'));
      note(g, L(`Your next contract costs ${Math.round(num('value') * 100)}% less.`, `Następny kontrakt będzie tańszy o ${Math.round(num('value') * 100)}%.`), 'good');
      break;
    case 'itemShopDiscount':
      g.itemShopDiscount = Math.max(g.itemShopDiscount, num('value'));
      note(g, L(`Everything in the item market is ${Math.round(num('value') * 100)}% cheaper this month.`, `W tym miesiącu wszystko na targu przedmiotów jest tańsze o ${Math.round(num('value') * 100)}%.`), 'good');
      break;
    case 'flag':
      addFlag(g, str('flag'));
      g.flagFrom[str('flag')] = t.title;
      break;
    case 'unflag':
      g.flags = g.flags.filter((f) => f !== str('flag'));
      break;
    case 'schedule': {
      // `afterWaves: 1` waits for the next wave to pass before the days are counted.
      const eventId = str('event');
      const target = eventDef(eventId);
      if ((target.once || !target.generic) && (g.flags.includes(`seen:${eventId}`) || g.scheduled.some((s) => s.eventId === eventId))) break;
      let start = g.day;
      for (let i = 0; i < num('afterWaves'); i++) start = nextWaveDay(start) + 1;
      const days = Math.round(num('days', num('afterWaves') ? 2 : 10) + rand(g.rng) * num('spread'));
      g.scheduled.push({ day: start + days, eventId, facilityId: t.facilityId, from: t.title });
      break;
    }
    case 'machine': {
      if (!fid) break;
      const d = machineDef(str('machine'));
      for (let i = 0; i < num('count', 1); i++) g.facilities[fid].machines.push({ uid: uid(g), defId: d.id, items: {}, hp: d.hp, pos: null, kills: 0, wavesFought: 0 });
      note(g, `${L('In the depot at', 'W składzie placówki')} ${facilityDef(fid).name}: ${num('count', 1) > 1 ? `${num('count')} × ` : ''}${d.name}.`, 'good');
      break;
    }
    case 'plan':
      // A plan someone brings along. With none left to find, its worth in gold.
      for (let i = 0; i < num('count', 1); i++) {
        const p = findPlan(g);
        if (p) g.outcome?.lines.push({ text: L(`Found the plans for a building: ${machineDef(p).name}. It can now be ordered.`, `Znaleziono plany budowli: ${machineDef(p).name}. Można ją teraz zamawiać.`), tone: 'good' });
        else {
          note(g, L('The plans were for something you already build. You sold them on.', 'Plany dotyczyły czegoś, co już budujesz. Sprzedano je dalej.'), 'info');
          changeGold(g, eventGold(g, 80));
        }
      }
      break;
    case 'relic': {
      const id = str('id') || randomRelic(g.rng);
      g.inventory.push({ uid: uid(g), defId: id });
      g.stats.relicsFound.push(id);
      note(g, L(`A relic for a settlement: ${itemDef(id).name}.`, `Relikwia dla osady: ${itemDef(id).name}.`), 'good');
      break;
    }
    case 'unlock':
      if (g.flags.includes(`unlock:${str('machine')}`)) break;
      learnPlan(g, str('machine'));
      note(g, L(`${machineDef(str('machine')).name} can now be ordered.`, `Można teraz zamawiać: ${machineDef(str('machine')).name}.`), 'good');
      break;
    case 'damageBarricades':
    case 'repairBarricades': {
      if (!fid) break;
      const harm = fx.type === 'damageBarricades';
      let n = 0;
      for (const m of g.facilities[fid].machines) {
        const d = machineDef(m.defId);
        if (!isBlocker(d)) continue;
        n++;
        if (harm) m.hp = Math.max(1, Math.round(m.hp * (1 - num('frac', 0.25))));
        else m.hp = Math.max(m.hp, Math.min(d.hp, Math.round(m.hp + d.hp * num('frac', 0.3))));
      }
      if (n) note(g, L(`Barricades at ${facilityDef(fid).name} were ${harm ? 'damaged' : 'patched'}.`, `${facilityDef(fid).name}: barykady ${harm ? 'uszkodzone' : 'załatane'}.`), harm ? 'bad' : 'good');
      break;
    }
    case 'speedOrders':
      for (const s of g.shops) if (s.queue.length) s.progress += num('days', 1);
      note(g, g.shops.some((s) => s.queue.length) ? L(`Every shop jumps ahead ${num('days', 1)} day(s).`, `Każdy warsztat zyskuje ${count(num('days', 1), 'day', 'days', 'dzień', 'dni', 'dni')}.`) : L('The shops had no orders to hurry along.', 'Warsztaty nie miały zamówień do przyspieszenia.'), 'good');
      break;
    case 'waveBoon': {
      const boon: WaveBoon = {};
      if (str('label')) boon.label = str('label');
      const goodParts: string[] = [];
      const badParts: string[] = [];
      for (const k of WAVE_BOON_KEYS) {
        if (k === 'label') continue;
        const v = fx[k];
        if (typeof v === 'number' && v !== 0 && Number.isFinite(v)) {
          boon[k] = v;
          const part = fmtBoonPart(k, v);
          if (v > 0) goodParts.push(part);
          else badParts.push(part);
        }
      }
      g.waveBoons.push(boon);
      const lbl = boon.label ? boonLabel(boon.label) : '';
      const prefix = lbl ? L(`Next wave — ${lbl}: `, `Następna fala — ${lbl}: `) : L('Next wave: ', 'Następna fala: ');
      if (goodParts.length) note(g, `${prefix}${goodParts.join(', ')}.`, 'good');
      if (badParts.length) note(g, `${goodParts.length ? L('Drawback: ', 'Koszt: ') : prefix}${badParts.join(', ')}.`, 'bad');
      break;
    }
    case 'pact': {
      const id = str('id');
      const label = str('label') || id;
      const desc = str('desc');
      const rawTown = (fx.town ?? {}) as Record<string, unknown>;
      const town: Partial<TownBonus> = {};
      let pos = 0;
      let neg = 0;
      for (const [k, v] of Object.entries(rawTown)) {
        if (typeof v === 'number' && Number.isFinite(v)) {
          (town as Record<string, number>)[k] = v;
          if (v > 0) pos++;
          else if (v < 0) neg++;
        }
      }
      const pact: Pact = { id, label, desc, town };
      const idx = g.pacts.findIndex((p) => p.id === id);
      if (idx >= 0) g.pacts[idx] = pact;
      else g.pacts.push(pact);
      const tone: Tone = pos > 0 && neg > 0 ? 'info' : neg > 0 ? 'bad' : 'good';
      const pt = pactText(pact);
      note(g, `${L('Pact sealed', 'Zawarto pakt')}: ${pt.label}${pt.desc ? ` — ${pt.desc}` : ''}`, tone);
      break;
    }
    case 'upgradeItem': {
      const minR = str('minRarity') as Rarity | '';
      const minIdx = minR ? RARITIES.indexOf(minR) : 0;
      const eligible = g.inventory.filter((it) => {
        const d = itemDef(it.defId);
        if (d.slot === 'town') return false;
        const ri = RARITIES.indexOf(d.rarity);
        return ri >= minIdx && ri < RARITIES.length - 1;
      });
      if (!eligible.length) {
        const id = randomItem(g, 'uncommon');
        g.inventory.push({ uid: uid(g), defId: id });
        note(g, L(`Nothing to upgrade; received ${itemDef(id).name}.`, `Nie ma czego ulepszyć; otrzymano ${itemDef(id).name}.`), 'good');
        break;
      }
      const pick = eligible[Math.floor(rand(g.rng) * eligible.length)];
      const oldDef = itemDef(pick.defId);
      const nextRarity = RARITIES[RARITIES.indexOf(oldDef.rarity) + 1];
      const nextPool = itemsByRarity(nextRarity);
      const sameSlot = nextPool.filter((x) => x.slot === oldDef.slot);
      const choices = sameSlot.length ? sameSlot : nextPool;
      const nextDef = choices[Math.floor(rand(g.rng) * choices.length)];
      pick.defId = nextDef.id;
      note(g, L(`Upgraded ${oldDef.name} -> ${nextDef.name}.`, `Ulepszono: ${oldDef.name} -> ${nextDef.name}.`), 'good');
      break;
    }
    case 'duplicateItem': {
      const loose = g.inventory.filter((it) => itemDef(it.defId).slot !== 'town');
      if (!loose.length) {
        const id = randomItem(g, 'uncommon');
        g.inventory.push({ uid: uid(g), defId: id });
        note(g, L(`Nothing to copy; received ${itemDef(id).name}.`, `Nie ma czego skopiować; otrzymano ${itemDef(id).name}.`), 'good');
        break;
      }
      const pick = loose[Math.floor(rand(g.rng) * loose.length)];
      g.inventory.push({ uid: uid(g), defId: pick.defId });
      note(g, L(`Duplicated ${itemDef(pick.defId).name}.`, `Skopiowano: ${itemDef(pick.defId).name}.`), 'good');
      break;
    }
    case 'finishOrder': {
      const busy = g.shops.find((s) => s.queue.length > 0);
      if (!busy) {
        note(g, L('No orders queued to finish.', 'Brak zamówień do przyspieszenia.'), 'info');
        changeGold(g, eventGold(g, 40));
        break;
      }
      const head = busy.queue.shift()!;
      busy.progress = 0;
      const delivered = deliver(g, head.defId, head.facilityId);
      if (busy.queue.length) applySpeedup(g, busy, busy.queue[0].facilityId);
      if (delivered) note(g, L(`Finished order early: ${machineDef(head.defId).name} delivered to ${facilityDef(head.facilityId).name}.`, `Zamówienie ukończone przed czasem: ${machineDef(head.defId).name} trafiło do ${facilityDef(head.facilityId).name}.`), 'good');
      break;
    }
    case 'swapEnemy': {
      if (!fid) break;
      const plan = g.nextWaves[fid];
      if (!plan) break;
      const fromId = str('from');
      const toId = str('to');
      if (!toId) break;
      const toDef = enemyDef(toId);
      const limit = Math.max(1, Math.round(num('count', 1)));
      let swapped = 0;
      let oldName = '';
      for (const grp of plan.groups) {
        if (swapped >= limit) break;
        const gd = enemyDef(grp.defId);
        if (gd.boss || grp.defId === toId) continue;
        if (fromId && grp.defId !== fromId) continue;
        oldName = gd.name;
        grp.defId = toId;
        swapped++;
      }
      if (swapped > 0) {
        limitKinds(plan, toId);
        const label = swapped === 1 ? L(`A group of ${oldName}`, `Oddział (${oldName})`) : L(`${swapped} groups`, `${swapped} oddziały`);
        note(g, L(`${label} in the next wave at ${facilityDef(fid).name} shifted into ${toDef.name}.`, `${label} w następnej fali pod ${facilityDef(fid).name} zmienił się w: ${toDef.name}.`), 'info');
      }
      break;
    }
    case 'repairAllBarricades': {
      const frac = num('frac', 0.3);
      let n = 0;
      let sites = 0;
      for (const fs of ownedFacilities(g)) {
        let hit = false;
        for (const m of fs.machines) {
          const d = machineDef(m.defId);
          if (!isBlocker(d)) continue;
          n++;
          hit = true;
          if (frac >= 0) m.hp = Math.max(m.hp, Math.min(d.hp, Math.round(m.hp + d.hp * frac)));
          else m.hp = Math.max(1, Math.round(m.hp * (1 + frac)));
        }
        if (hit) sites++;
      }
      if (n > 0) {
        note(g, L(`All barricades (${n} across ${sites} settlement${sites === 1 ? '' : 's'}) were ${frac >= 0 ? 'repaired' : 'damaged'}.`, `Wszystkie barykady (${n} w ${sites} placówkach) zostały ${frac >= 0 ? 'naprawione' : 'uszkodzone'}.`), frac >= 0 ? 'good' : 'bad');
      }
      break;
    }
    case 'extraWaveGold': {
      const amt = eventGold(g, num('amount'));
      if (!amt) break;
      g.extraWaveGoldNext += amt;
      note(g, L(`${amt > 0 ? '+' : ''}${amt} gold tied to holding the next wave.`, `${amt > 0 ? '+' : ''}${amt} złota za utrzymanie następnej fali.`), amt > 0 ? 'good' : 'bad');
      break;
    }
  }
}

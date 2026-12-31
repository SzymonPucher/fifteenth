// What the knowledge base can be narrowed down by. No page here, so the tests can run it.
import { L, lang } from '../i18n';
import { Word, word } from '../i18n/words';
import { biomeDef, content, enemyDef, facilityDef } from '../core/content';
import { RARITIES, type DamageType, type EnemyDef, type FacilityDef, type ItemDef, type MachineDef, type StatKey } from '../core/types';
import { KINDS, abilitiesOf, abilityName, enemyTricks } from './enemies';
import { STAT_NAMES, machineLine, machineTrick } from './html';
import { itemCard, machineCard, mapCard, monsterCard, townsOf, type Tab } from './knowledge-cards';

export interface Choice { v: string; label: string; }
export interface Group<T> {
  id: string;
  label: string;
  choices: Choice[];
  /** A long list to pick one from instead of buttons to press several of. */
  list?: boolean;
  has(d: T, v: string): boolean;
}
export interface Order<T> { v: string; label: string; by?(a: T, b: T): number; }
export interface Section<T> {
  all(): T[];
  groups(): Group<T>[];
  /** The first is the usual one. */
  orders(p: Picked): Order<T>[];
  /** What the search looks through, besides the name. */
  text(d: T): string;
  card(d: T): string;
}
/** What is picked in a tab. Within a group any of the choices will do; between groups all have to fit. */
export interface Picked { q: string; on: Record<string, string[]>; order: string; }
export const nothing = (): Picked => ({ q: '', on: {}, order: '' });
export const picks = (p: Picked): number => Object.values(p.on).reduce((n, l) => n + l.length, 0);

const DAMAGE = Object.keys(KINDS) as DamageType[];
const takes = (d: EnemyDef, v: string): number => d.takes?.[v as DamageType] ?? 1;
/** The kinds of damage worth asking about: nobody, for one, is weak to plain shots. */
const kinds = (some: (v: DamageType) => boolean): Choice[] => DAMAGE.filter(some).map((v) => ({ v, label: capital(L(...KINDS[v])) }));
const capital = (s: string): string => s.charAt(0).toUpperCase() + s.slice(1);
const sorted = (c: Choice[]): Choice[] => c.sort((a, b) => a.label.localeCompare(b.label, lang));
const biomes = (): Choice[] => content.biomes.map((b) => ({ v: b.id, label: b.name }));
const names = <T extends { name: string }>(): Order<T> => ({ v: 'name', label: L('Name', 'Nazwa'), by: (a, b) => a.name.localeCompare(b.name, lang) });

const monsters: Section<EnemyDef> = {
  all: () => content.enemies,
  groups: () => [
    { id: 'town', label: L('Town', 'Placówka'), list: true, choices: content.facilities.map((f) => ({ v: f.id, label: f.name })), has: (d, v) => townsOf(d.id).some((f) => f.id === v) },
    { id: 'does', label: L('What it does', 'Co robi'), list: true, choices: sorted([...new Set(content.enemies.flatMap(abilitiesOf))].map((v) => ({ v, label: abilityName(v) }))), has: (d, v) => abilitiesOf(d).includes(v) },
    { id: 'kind', label: L('Kind', 'Rodzaj'), choices: [{ v: 'ground', label: L('Walks', 'Naziemny') }, { v: 'air', label: L('Flies', 'Latający') }, { v: 'boss', label: 'Boss' }], has: (d, v) => (v === 'boss' ? !!d.boss : (v === 'air') === !!d.flying) },
    { id: 'weak', label: L('Weak to', 'Słaby na'), choices: kinds((v) => content.enemies.some((d) => takes(d, v) > 1)), has: (d, v) => takes(d, v) > 1 },
    { id: 'hard', label: L('Resists', 'Odporny na'), choices: kinds((v) => content.enemies.some((d) => takes(d, v) < 1)), has: (d, v) => takes(d, v) < 1 },
  ],
  // Those of one town in the order they turn up there, its bosses last
  orders: ({ on: { town } }) => [
    { v: '', label: L('As in the game', 'Kolejność w grze'), by: town?.length ? (a, b) => arrival(town[0], a) - arrival(town[0], b) : undefined }, names(),
    { v: 'hp', label: L('Most health', 'Najwięcej HP'), by: (a, b) => b.hp - a.hp },
    { v: 'speed', label: L('Fastest', 'Najszybsze'), by: (a, b) => b.speed - a.speed },
    { v: 'armor', label: L('Most armor', 'Najwięcej pancerza'), by: (a, b) => b.armor - a.armor },
  ],
  text: (d) => [d.flavor, enemyTricks(d), ...abilitiesOf(d).map(abilityName), ...townsOf(d.id).map((f) => f.name), d.flying ? L('flying', 'lata') : '', d.boss ? 'boss' : ''].join(' '),
  card: monsterCard,
};

const arrival = (town: string, d: EnemyDef): number => [...facilityDef(town).enemies, ...facilityDef(town).bosses].indexOf(d.id);

const maps: Section<FacilityDef> = {
  all: () => content.facilities,
  groups: () => [
    { id: 'biome', label: L('Land', 'Kraina'), choices: biomes(), has: (d, v) => d.biome === v },
    { id: 'tier', label: L('Start', 'Początek'), choices: [{ v: 'starting', label: L('A run can start here', 'Można tu zacząć') }, { v: 'advanced', label: L('By contract only', 'Tylko z kontraktu') }], has: (d, v) => d.tier === v },
    { id: 'boss', label: 'Boss', choices: [...content.enemies.filter((e) => e.boss).map((e) => ({ v: e.id, label: e.name })), { v: 'none', label: L('No boss', 'Bez bossa') }], has: (d, v) => (v === 'none' ? !d.bosses.length : d.bosses.includes(v)) },
  ],
  orders: () => [
    { v: '', label: L('As in the game', 'Kolejność w grze') }, names(),
    { v: 'easy', label: L('Easiest first', 'Od najłatwiejszej'), by: (a, b) => a.difficulty - b.difficulty },
    { v: 'price', label: L('Cheapest contract', 'Najtańszy kontrakt'), by: (a, b) => a.contractCost - b.contractCost },
  ],
  text: (d) => [d.flavor, d.trait ?? '', biomeDef(d.biome).name, biomeDef(d.biome).flavor, ...[...d.enemies, ...d.bosses].map((e) => enemyDef(e).name)].join(' '),
  card: mapCard,
};

const NO_TARGET = ['barricade', 'toll', 'mender', 'bell'];
/** What a machine is good for. Most do more than one thing. */
const JOBS: Record<string, { label: () => string; has(d: MachineDef): boolean }> = {
  shoot: { label: () => L('Hurts', 'Rani'), has: (d) => d.damage > 0 || !!d.thorns || !!d.burn || ['mirror', 'execute'].includes(d.behavior) },
  area: { label: () => L('Hits many', 'Bije wielu'), has: (d) => !!d.splash || !!d.chain || !!d.params?.pierce || ['flame', 'pulse', 'cloud', 'saw', 'roller'].includes(d.behavior) },
  slow: { label: () => L('Slows or pushes back', 'Spowalnia lub odrzuca'), has: (d) => !!d.slow || ['tar', 'gust', 'magnet', 'fear', 'pulse'].includes(d.behavior) || ['siegeSlow', 'trailSlow', 'crater', 'wings', 'reel', 'freezeTime', 'stun', 'hold', 'knock', 'shove', 'sick'].some((k) => d.params?.[k]) },
  block: { label: () => L('Stands in the way', 'Zagradza drogę'), has: (d) => ['barricade', 'decoy'].includes(d.behavior) },
  help: { label: () => L('Helps machines', 'Wspiera maszyny'), has: (d) => ['bell', 'mender'].includes(d.behavior) || ['alarm', 'mends', 'mark', 'gasMark'].some((k) => d.params?.[k]) },
  loot: { label: () => L('More loot or gold', 'Więcej łupów lub złota'), has: (d) => ['toll', 'rot'].includes(d.behavior) || !!d.params?.dropBonus },
};

const machines: Section<MachineDef> = {
  all: () => content.machines,
  groups: () => [
    { id: 'family', label: L('Family', 'Rodzina'), list: true, choices: sorted([...new Set(content.machines.map((m) => m.family))].map((v) => ({ v, label: content.machines.find((m) => m.family === v)!.name }))), has: (d, v) => d.family === v },
    { id: 'job', label: L('What for', 'Do czego'), choices: Object.entries(JOBS).map(([v, j]) => ({ v, label: j.label() })), has: (d, v) => JOBS[v].has(d) },
    { id: 'damage', label: L('Damage', 'Obrażenia'), choices: kinds(() => true), has: (d, v) => (d.damageType === v && (d.damage > 0 || !!d.thorns)) || (v === 'fire' && !!d.burn) },
    { id: 'aim', label: L('Reaches', 'Sięga'), choices: [{ v: 'ground', label: L('Those on the ground', 'Naziemnych') }, { v: 'air', label: L('Fliers', 'Latających') }], has: (d, v) => !NO_TARGET.includes(d.behavior) && (d.targets === 'both' || d.targets === v) },
    { id: 'place', label: L('Stands', 'Stoi'), choices: [{ v: 'off', label: L('Beside the road', 'Obok drogi') }, { v: 'on', label: L('On the road', 'Na drodze') }], has: (d, v) => d.placement === v },
    { id: 'from', label: L('To be had', 'Skąd'), choices: [{ v: 'shop', label: L('In shops', 'Z warsztatu') }, ...RARITIES.filter((r) => content.machines.some((m) => m.plan === r)).map((r) => ({ v: r, label: L(`${Word(r)} plan`, `Plan ${word(r)}`) }))], has: (d, v) => (d.plan ?? 'shop') === v },
  ],
  orders: () => [
    { v: '', label: L('By family', 'Rodzinami'), by: (a, b) => familyAt(a) - familyAt(b) }, names(),
    { v: 'cheap', label: L('Cheapest', 'Najtańsze'), by: (a, b) => a.cost - b.cost },
    { v: 'dear', label: L('Dearest', 'Najdroższe'), by: (a, b) => b.cost - a.cost },
    { v: 'soon', label: L('Available soonest', 'Najwcześniej dostępne'), by: (a, b) => a.unlockMonth - b.unlockMonth },
  ],
  text: (d) => [d.flavor, machineLine(d), machineTrick(d), content.machines.find((m) => m.family === d.family)!.name].join(' '),
  card: machineCard,
};
const familyAt = (d: MachineDef): number => content.machines.findIndex((m) => m.family === d.family);

const SLOTS = ['weapon', 'core', 'plating', 'sensor', 'power', 'town'] as const;
const items: Section<ItemDef> = {
  all: () => content.items,
  groups: () => [
    { id: 'stat', label: L('Improves', 'Poprawia'), list: true, choices: sorted((Object.keys(STAT_NAMES) as StatKey[]).filter((k) => content.items.some((i) => i.stats[k])).map((v) => ({ v, label: L(...STAT_NAMES[v]) }))), has: (d, v) => !!d.stats[v as StatKey] },
    { id: 'slot', label: L('Slot', 'Miejsce'), choices: SLOTS.map((v) => ({ v, label: Word(v) })), has: (d, v) => d.slot === v },
    { id: 'rarity', label: L('Rarity', 'Rzadkość'), choices: RARITIES.map((v) => ({ v, label: Word(v) })), has: (d, v) => d.rarity === v },
    { id: 'affinity', label: L('Affinity', 'Więź'), choices: [...biomes(), { v: 'none', label: L('None', 'Brak') }], has: (d, v) => (d.affinity ?? 'none') === v },
    { id: 'effect', label: L('Effect', 'Efekt'), choices: [{ v: 'special', label: L('Does something special', 'Ma efekt specjalny') }, { v: 'plain', label: L('Numbers only', 'Same liczby') }], has: (d, v) => (!!d.effect || !!d.town) === (v === 'special') },
  ],
  orders: () => [
    { v: '', label: L('Most valuable', 'Najcenniejsze'), by: (a, b) => b.baseValue - a.baseValue },
    { v: 'cheap', label: L('Least valuable', 'Najtańsze'), by: (a, b) => a.baseValue - b.baseValue }, names(),
  ],
  text: (d) => [d.special ?? '', word(d.slot), word(d.rarity), d.affinity ? biomeDef(d.affinity).name : '', ...Object.keys(d.stats).map((k) => L(...STAT_NAMES[k as StatKey]))].join(' '),
  card: itemCard,
};

export type Entry = { id: string; name: string };
/** A tab's section, for code that treats all four alike. */
export const sectionOf = (tab: Tab): Section<Entry> => ({ monsters, maps, machines, items })[tab] as unknown as Section<Entry>;

/** Letters without their marks, so that "zolw" finds "żółw". */
export const plain = (s: string): string => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ł/g, 'l');

let read: { lang: string; texts: Map<Entry, [name: string, all: string]> } | null = null;
/** Written out once for each language: a search goes through more than a thousand of them at every key. */
function words(tab: Tab, d: Entry): [string, string] {
  if (read?.lang !== lang) read = { lang, texts: new Map() };
  let w = read.texts.get(d);
  if (!w) {
    const name = plain(d.name);
    read.texts.set(d, (w = [name, `${name} ${plain(sectionOf(tab).text(d))}`]));
  }
  return w;
}

/** Everything in a tab that fits, in order. Those with the words in their name come first. */
export function find(tab: Tab, p: Picked): Entry[] {
  const s = sectionOf(tab);
  const sought = plain(p.q).split(/\s+/).filter(Boolean);
  const groups = s.groups().filter((g) => p.on[g.id]?.length);
  const out = s.all().filter((d) => sought.every((w) => words(tab, d)[1].includes(w)) && groups.every((g) => p.on[g.id].some((v) => g.has(d, v))));
  const by = (s.orders(p).find((o) => o.v === p.order) ?? s.orders(p)[0]).by;
  const named = (d: Entry): number => (sought.length && sought.every((w) => words(tab, d)[0].includes(w)) ? 0 : 1);
  return out.sort((a, b) => named(a) - named(b) || (by?.(a, b) ?? 0));
}

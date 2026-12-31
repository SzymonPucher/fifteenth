// Small HTML helpers and shared view fragments used by every panel.
import { L } from '../i18n';
import { word } from '../i18n/words';
import { biomeDef, itemDef } from '../core/content';
import { itemSellPrice } from '../core/game';
import icons from '../data/item-icons.json';
import { itemMultiplier } from '../core/stats';
import type { Site } from '../core/town';
import { type ItemInstance, type ItemSlot, type MachineDef, type StatKey } from '../core/types';
import { assetUrl } from '../render/assets';

export const $ = (id: string): HTMLElement => document.getElementById(id)!;

const written = new WeakMap<HTMLElement, string>();
/** Write an element's content if it changed. A wave renders all the time, and a button replaced under the mouse loses its click. */
export function put(el: HTMLElement, html: string): boolean {
  if (written.get(el) === html) return false;
  written.set(el, html);
  el.innerHTML = html;
  return true;
}
export const esc = (s: string): string => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
export const pct = (v: number): string => `${v >= 0 ? '+' : ''}${Math.round(v * 100)}%`;
export const img = (key: string, cls = ''): string => `<img class="${cls}" src="${assetUrl(key)}" alt="" draggable="false"/>`;

/** Item cells drawn at a time; the rest wait behind a button. */
export const PAGE = 120;

/** Selection state that lives only in the UI (not part of the game state). */
export const sel: {
  item: number | null;
  market: number | null;
  site: string | null;
  /** Items picked in multi-select mode (null when the mode is off). */
  many: Set<number> | null;
  /** Machines picked to be sent to another town (null when not picking), and where to. */
  send: Set<number> | null;
  sendTo: string | null;
  /** Which items the inventory shows, in what order, and how many cells of them. */
  slot: ItemSlot | 'all';
  sort: 'value' | 'fit' | 'new';
  shown: number;
} = { item: null, market: null, site: null, many: null, send: null, sendTo: null, slot: 'all', sort: 'value', shown: PAGE };

export const STAT_NAMES: Record<StatKey, [string, string]> = {
  damage: ['Damage', 'Obrażenia'], fireRate: ['Fire rate', 'Szybkostrzelność'], range: ['Range', 'Zasięg'], armorPiercing: ['Armor-piercing', 'Przebicie pancerza'],
  critChance: ['Critical chance', 'Szansa na krytyk'], splashRadius: ['Splash radius', 'Promień wybuchu'], burnDamage: ['Burn damage', 'Obrażenia od ognia'],
  chainTargets: ['Chain targets', 'Cele łańcucha'], machineHp: ['Machine HP', 'HP maszyny'], armor: ['Armor', 'Pancerz'], slow: ['Slow', 'Spowolnienie'],
  goldPerKill: ['Gold per kill', 'Złoto za zabicie'], dropChance: ['Drop chance', 'Szansa na łup'], productionSpeed: ['Production speed', 'Tempo produkcji'],
};
export const BIOME_COLORS: Record<string, string> = { frostmarch: '#9fc4c9', ashlands: '#c9803f', drowned: '#6c9a92', deepwood: '#8aa05a', clockwork: '#c4a464', gloam: '#9c86b8' };

const share = (v: number): string => `${Math.round(v * 100)}%`;
/** What a machine does besides shooting, in a few words. */
const ABOUT: Record<string, (p: Record<string, number>) => string> = {
  bell: (p) => L(`machines around it fire ${share(p.buff)} faster for ${p.buffTime} s`, `maszyny wokół strzelają o ${share(p.buff)} szybciej przez ${p.buffTime} s`),
  magnet: (p) => L(`drags the biggest attacker ${p.pull} tiles back`, `odciąga największego napastnika o ${p.pull} pól`),
  mirror: (p) => L(`copies the nearest gun at ${share(p.copyPower)}, up to ${p.copyMax} dmg/s`, `kopiuje najbliższe działo w ${share(p.copyPower)}, do ${p.copyMax} obr./s`),
  mines: (p) => L(`up to ${p.maxMines} mines on the road`, `do ${p.maxMines} min na drodze`),
  tar: () => L('puddles on the road, on top of other slowing', 'kałuże na drodze, dodatkowo do innych spowolnień'),
  rot: (p) => L(`rot for ${p.rotTime} s: ${share(p.rotDrop)} more drops`, `zgnilizna na ${p.rotTime} s: o ${share(p.rotDrop)} więcej łupów`),
  decoy: () => L('draws attackers to itself', 'ściąga napastników na siebie'),
  flame: (p) => L((p.arc > 5 ? 'burns everything around it' : p.arc < 0.5 ? 'burns everything in a long jet' : 'burns everything in front of it'), (p.arc > 5 ? 'pali wszystko dookoła' : p.arc < 0.5 ? 'pali wszystko długim strumieniem' : 'pali wszystko przed sobą')),
  beam: (p) => L(`steady beam, up to ${share(p.rampMax)} stronger on one target${p.pierceArmor ? ', ignores armor' : ''}`, `ciągły promień, do ${share(p.rampMax)} mocniejszy na jednym celu${p.pierceArmor ? ', omija pancerz' : ''}`),
  gust: (p) => L(`blows attackers ${p.push} tiles back${p.arc > 5 ? ', all around' : ''}`, `odrzuca napastników o ${p.push} pól${p.arc > 5 ? ', dookoła' : ''}`),
  roller: (p) => L(`rolls ${p.roll} tiles up the road${p.burst ? ', bursts on the first it meets' : ', hits everyone on the way'}${p.shove ? ', shoves them back' : ''}`, `toczy się ${p.roll} pól w górę drogi${p.burst ? ', wybucha na pierwszym napotkanym' : ', trafia wszystkich po drodze'}${p.shove ? ', spycha ich w tył' : ''}`),
  saw: (p) => L(`hits everything beside it${p.stun ? `, stuns ${p.stun} s` : ''}${p.wounded ? `, ${share(p.wounded)} more to the wounded` : ''}`, `trafia wszystko obok${p.stun ? `, ogłusza na ${p.stun} s` : ''}${p.wounded ? `, rannym o ${share(p.wounded)} więcej` : ''}`),
  execute: (p) => L(`kills ${p.all ? 'everyone' : 'one attacker'} below ${share(p.threshold)} HP${p.dropBonus ? `, ${share(p.dropBonus)} more drops` : ''} (not bosses)`, `zabija ${p.all ? 'wszystkich' : 'jednego napastnika'} poniżej ${share(p.threshold)} HP${p.dropBonus ? `, o ${share(p.dropBonus)} więcej łupów` : ''} (nie bossów)`),
  toll: (p) => L((p.toll ? `attackers pay ${share(p.toll)} of their worth to pass` : p.salvage ? `${share(p.salvage)} more drops from deaths nearby` : `${share(p.bounty)} more gold from deaths nearby`), (p.toll ? `napastnicy płacą za przejście ${share(p.toll)} swojej wartości` : p.salvage ? `o ${share(p.salvage)} więcej łupów z poległych w pobliżu` : `o ${share(p.bounty)} więcej złota za poległych w pobliżu`)),
  mender: (p) => L(`repairs ${p.one ? 'the worst-hit machine' : 'machines around it'}, ${p.heal} HP + ${share(p.healShare)}${p.dmgBuff ? `, ${share(p.dmgBuff)} more damage for them` : ''}${p.wake ? ', wakes the stunned' : ''}${p.revive ? ', rebuilds one wreck a wave' : ''}`, `naprawia ${p.one ? 'najbardziej uszkodzoną maszynę' : 'maszyny wokół'}, ${p.heal} HP + ${share(p.healShare)}${p.dmgBuff ? `, daje im o ${share(p.dmgBuff)} więcej obrażeń` : ''}${p.wake ? ', budzi ogłuszone' : ''}${p.revive ? ', odbudowuje jeden wrak na falę' : ''}`),
  fear: (p) => L(`sends ${p.one ? 'the strongest attacker' : 'attackers'} running back for ${p.fear} s${p.mark ? `, they take ${share(p.mark)} more` : ''}`, `${p.one ? 'najsilniejszy napastnik ucieka' : 'napastnicy uciekają'} w tył przez ${p.fear} s${p.mark ? ` i ${p.one ? 'obrywa' : 'obrywają'} o ${share(p.mark)} mocniej` : ''}`),
  cloud: (p) => L(`gas that stays ${p.gasTime} s${p.gasMark ? `, those in it take ${share(p.gasMark)} more` : ''}`, `gaz utrzymuje się ${p.gasTime} s${p.gasMark ? `, objęci nim obrywają o ${share(p.gasMark)} mocniej` : ''}`),
  salvo: (p) => L((p.biggest ? 'aims at the strongest' : 'spreads over the attackers'), (p.biggest ? 'celuje w najsilniejszego' : 'rozkłada ogień na napastników')),
  swarm: (p) => L((p.sting ? `wasps sting for ${p.sting} s, then fly on` : p.hold ? `hounds hold one attacker for ${p.hold} s` : 'pigeons drop bombs far away'), (p.sting ? `osy żądlą przez ${p.sting} s i lecą dalej` : p.hold ? `ogary trzymają napastnika przez ${p.hold} s` : 'gołębie zrzucają bomby daleko stąd')),
};

/** The trick that sets a machine apart, by the number in its params that drives it. Shown on a line of its own in the shop. */
const TRICKS: Record<string, (p: Record<string, number>) => string> = {
  breach: () => L('Shields do not stop it.', 'Tarcze go nie zatrzymują.'),
  far: (p) => L(`Hits harder the farther they are, up to ${share(p.far)} more.`, `Im dalej cel, tym mocniej bije, do ${share(p.far)} więcej.`),
  both: () => L('Every third shot fires both barrels, the second at somebody else.', 'Co trzeci strzał idzie z obu luf, drugi w kogoś innego.'),
  held: (p) => L(`Hits ${share(p.held)} harder on attackers held up at a wall.`, `Bije o ${share(p.held)} mocniej w zatrzymanych pod murem.`),
  sure: () => L('Nobody dodges it.', 'Nikt się przed nim nie uchyli.'),
  spin: (p) => L(`Spins up: ${share(p.spin)} faster after ${p.spinTime} s of firing.`, `Rozkręca się: po ${p.spinTime} s ognia strzela o ${share(p.spin)} szybciej.`),
  wings: (p) => L(`Shreds wings: fliers it hits slow down by ${share(p.wings)}.`, `Szarpie skrzydła: trafieni latający zwalniają o ${share(p.wings)}.`),
  deep: () => L('Its blast reaches those who have dug in.', 'Wybuch dosięga też okopanych.'),
  crater: (p) => L(`Each shell leaves a crater that slows by ${share(p.crater)}.`, `Każdy pocisk zostawia lej, który spowalnia o ${share(p.crater)}.`),
  shells: (p) => L((p.copyRange ? 'Splits what it copies between two attackers.' : `Each volley is ${p.shells} shells for ${p.shells} attackers.`), (p.copyRange ? 'Dzieli to, co kopiuje, na dwóch napastników.' : `Każda salwa to ${p.shells} pociski dla ${p.shells} napastników.`)),
  pyre: (p) => L(`Sets the road on fire for ${p.pyreTime} s.`, `Podpala drogę na ${p.pyreTime} s.`),
  conduct: (p) => L(`Hits ${share(p.conduct)} harder on heavy armor.`, `Bije o ${share(p.conduct)} mocniej w ciężki pancerz.`),
  surge: (p) => L(`Every leap hits ${share(p.surge)} harder than the last.`, `Każdy przeskok bije o ${share(p.surge)} mocniej niż poprzedni.`),
  charge: (p) => L(`Charges up while idle: after ${p.chargeTime} s the next bolt hits ${p.charge} times as hard.`, `Ładuje się w bezczynności: po ${p.chargeTime} s następny piorun bije ${p.charge} razy mocniej.`),
  mute: (p) => L(`For ${p.mute} s its victims cannot heal, hasten, dodge, dig or bite.`, `Przez ${p.mute} s trafieni nie mogą się leczyć, przyspieszać, uchylać, kopać ani gryźć.`),
  chill: () => L('Nobody in its cold can be healed.', 'Nikogo w tym mrozie nie da się uleczyć.'),
  freeze: (p) => L(`Every fifth pulse freezes them solid for ${p.freezeTime} s.`, `Co piąty impuls zamraża ich na ${p.freezeTime} s.`),
  numb: (p) => L(`Those in its cold hit walls and machines ${share(p.numb)} weaker.`, `Zmarznięci biją w mury i maszyny o ${share(p.numb)} słabiej.`),
  brittle: (p) => L(`Those who die in its cold burst for ${share(p.brittle)} of their HP.`, `Kto zginie w tym mrozie, pęka, zadając ${share(p.brittle)} swojego HP.`),
  crack: (p) => L(`Every hit takes ${share(p.crack)} armor off for good.`, `Każde trafienie na dobre zdejmuje ${share(p.crack)} pancerza.`),
  prey: (p) => L(`Picks off healers, leeches and other helpers first, ${share(p.prey)} harder.`, `Najpierw zdejmuje uzdrowicieli, pijawki i innych pomocników, o ${share(p.prey)} mocniej.`),
  pierce: (p) => L(`Goes through ${p.pierce} attackers in a row.`, `Przechodzi przez ${p.pierce} napastników z rzędu.`),
  mark: (p) => L(p.fear ? '' : `Whoever it hits takes ${share(p.mark)} more from everyone for ${p.markTime} s.`, p.fear ? '' : `Trafiony przez ${p.markTime} s obrywa od wszystkich o ${share(p.mark)} mocniej.`),
  reel: (p) => L(`Reels fliers in: ${p.reel} tiles back with every hit.`, `Ściąga latających: każde trafienie to ${p.reel} pola w tył.`),
  crash: (p) => L(`Fliers it brings down crash for ${p.crash} on those below.`, `Strącone latające spadają i zadają ${p.crash} tym pod spodem.`),
  swap: (p) => L(`Turns between sky and ground, and every turn hits ${share(p.swap)} harder.`, `Przerzuca ogień między niebo a ziemię i po każdej zmianie bije o ${share(p.swap)} mocniej.`),
  deathBlast: (p) => L((p.deathBlast < 200 ? `Bursts into splinters for ${p.deathBlast} when it falls.` : `Blows up for ${p.deathBlast} when it falls.`), (p.deathBlast < 200 ? `Padając, rozpryskuje drzazgi za ${p.deathBlast}.` : `Padając, wybucha za ${p.deathBlast}.`)),
  mends: () => L('After each wave it mends every wall in its reach.', 'Po każdej fali naprawia wszystkie mury w zasięgu.'),
  masons: (p) => L(`Masons mend ${share(p.masons)} of its damage after each wave.`, `Murarze po każdej fali naprawiają ${share(p.masons)} jego uszkodzeń.`),
  plated: (p) => L(`All but the heaviest attackers do ${share(p.plated)} less to it.`, `Wszyscy poza najcięższymi napastnikami ranią go o ${share(p.plated)} słabiej.`),
  bleed: (p) => L(`Whoever it cuts bleeds for ${p.bleed}/s.`, `Zraniony krwawi: ${p.bleed}/s.`),
  trailSlow: (p) => L(`Those who pass it limp, ${share(p.trailSlow)} slower.`, `Kto go minie, kuleje: o ${share(p.trailSlow)} wolniej.`),
  sweep: () => L('Its blades reach everyone near it, not just those who push.', 'Ostrza sięgają wszystkich w pobliżu, nie tylko tych, którzy napierają.'),
  slam: (p) => L(`Slams shut every ${p.slamEvery} s and stuns those at it for ${p.slam} s.`, `Zatrzaskuje się co ${p.slamEvery} s i ogłusza tych przy nim na ${p.slam} s.`),
  wash: (p) => L(`Every ${p.washEvery} s its flood washes them ${p.wash} tiles back.`, `Co ${p.washEvery} s fala zmywa ich o ${p.wash} pól w tył.`),
  alarm: (p) => L(`Rings when hit: machines nearby fire ${share(p.alarm)} faster.`, `Dzwoni po trafieniu: pobliskie maszyny strzelają o ${share(p.alarm)} szybciej.`),
  rises: () => L('Gets up again once a wave with half its HP.', 'Raz na falę wstaje z połową HP.'),
  laugh: (p) => L(`Every ${p.laughEvery} s its laugh sends those near it running.`, `Co ${p.laughEvery} s jego śmiech przegania tych w pobliżu.`),
  mire: () => L('Nobody stuck in it can dodge or dig.', 'Kto w tym ugrzązł, nie uchyli się ani nie okopie.'),
  oil: (p) => L(`Burns hurt ${share(p.oil)} more in it, and anything burning sets it alight.`, `Ogień rani w tym o ${share(p.oil)} mocniej, a byle płomień to zapala.`),
  glue: (p) => L(`Whoever steps in it sticks for ${p.glue} s.`, `Kto w to wdepnie, przykleja się na ${p.glue} s.`),
  rip: (p) => L(`Tears off ${share(p.rip)} armor with every pull.`, `Każde szarpnięcie zdziera ${share(p.rip)} pancerza.`),
  haul: () => L('Everyone close to its catch comes along.', 'Wszyscy blisko złapanego idą razem z nim.'),
  squeeze: (p) => L(`Swings its catch into those around it and crushes it for another ${share(p.squeeze)} of its full HP.`, `Ciska złapanym w otoczenie i zgniata go za kolejne ${share(p.squeeze)} jego pełnego HP.`),
  rouse: () => L('Its song wakes stunned and blinded machines.', 'Jego pieśń budzi ogłuszone i oślepione maszyny.'),
  dmgBuff: (p) => L((p.heal ? '' : `Machines around it hit ${share(p.dmgBuff)} harder too.`), (p.heal ? '' : `Maszyny wokół biją też o ${share(p.dmgBuff)} mocniej.`)),
  reload: () => L('Each ring puts half a shot into the guns around it: best for slow ones.', 'Każde uderzenie dokłada pół strzału działom wokół: najlepsze dla powolnych.'),
  knock: (p) => L(`The bang throws them ${p.knock} tiles back.`, `Huk odrzuca ich o ${p.knock} pól w tył.`),
  freezeTime: (p) => L((p.freeze ? '' : `Freezes whoever it catches for ${p.freezeTime} s.`), (p.freeze ? '' : `Zamraża złapanych na ${p.freezeTime} s.`)),
  rumble: () => L('One going off sets off all those near it.', 'Jeden wybuch odpala wszystkie w pobliżu.'),
  whole: () => L("Copies the gun's tricks and item effects too.", 'Kopiuje też sztuczki działa i efekty przedmiotów.'),
  glint: () => L('One shot in five comes back three times as strong.', 'Co piąty strzał wraca trzy razy silniejszy.'),
  tally: (p) => L(`Every attacker it kills makes it hit ${share(p.tally)} harder until the wave ends.`, `Każdy napastnik, którego zabije, wzmacnia ciosy o ${share(p.tally)} do końca fali.`),
  sick: (p) => L(`The rotten walk ${share(p.sick)} slower.`, `Zgnili chodzą o ${share(p.sick)} wolniej.`),
  rotJump: () => L('The rot jumps to others when its victim dies.', 'Gdy ofiara ginie, zgnilizna przeskakuje na innych.'),
  rotGold: (p) => L(`Every rotten one that dies pays ${p.rotGold} gold.`, `Każdy zgniły, który padnie, płaci ${p.rotGold} złota.`),
  again: () => L('After every head it takes, the blade is up again at once.', 'Po każdej ściętej głowie ostrze od razu idzie znów w górę.'),
  spread: () => L('Those who die in its gas leave more of it.', 'Kto zginie w tym gazie, zostawia go więcej.'),
};
export const machineTrick = (d: MachineDef): string => Object.keys(d.params ?? {}).map((k) => TRICKS[k]?.(d.params!) ?? '').filter(Boolean).join(' ');

export const trickLine = (d: MachineDef): string => (machineTrick(d) ? `<div class="trick">${esc(machineTrick(d))}</div>` : '');

export function machineLine(d: MachineDef): string {
  const parts: string[] = [];
  if (d.behavior === 'barricade') parts.push(L(`${d.hp} HP wall${d.thorns ? `, ${d.thorns} thorns` : ''}${d.params?.siegeSlow ? ', slows attackers' : ''}`, `mur ${d.hp} HP${d.thorns ? `, kolce ${d.thorns}` : ''}${d.params?.siegeSlow ? ', spowalnia napastników' : ''}`));
  else if (d.damage > 0) parts.push(`${d.damage} ${L('dmg', 'obr.')}${d.behavior === 'cloud' || d.params?.sting ? '/s' : ''}${d.params?.salvo ? ` × ${d.params.salvo}` : ''} × ${d.fireRate}/s`);
  if (d.armor >= 0.2 && (d.behavior === 'barricade' || d.behavior === 'decoy')) parts.push(L(`${share(d.armor)} armor`, `pancerz ${share(d.armor)}`));
  if (d.range && d.behavior !== 'barricade') parts.push(`${L('range', 'zasięg')} ${d.range}`);
  if (d.splash) parts.push(`${L('splash', 'wybuch')} ${d.splash}`);
  if (d.chain) parts.push(`${L('chains', 'łańcuch')} ${d.chain}`);
  if (d.slow) parts.push(`${L('slow', 'spowolnienie')} ${Math.round(d.slow * 100)}%`);
  if (d.burn) parts.push(`${L('burn', 'ogień')} ${d.burn}/s`);
  if (d.crit && d.damage > 0) parts.push(`${L('crit', 'kryt.')} ${Math.round(d.crit * 100)}%`);
  const p = d.params ?? {};
  const about = ABOUT[d.behavior]?.(p);
  if (about) parts.push(about);
  if (d.behavior === 'toll' || d.behavior === 'mender') return parts.join(' · ');
  if (d.behavior !== 'barricade') parts.push(d.targets === 'air' ? L('air only', 'tylko latające') : d.targets === 'ground' ? L('ground only', 'tylko naziemne') : L('ground & air', 'naziemne i latające'));
  return parts.join(' · ');
}

/** Where each item's icon sits in the sheet of its slot. */
const ICON_AT = new Map<string, [slot: string, n: number]>();
const ICON_ROWS: Record<string, number> = {};
for (const [slot, ids] of Object.entries(icons.slots)) {
  ICON_ROWS[slot] = Math.ceil(ids.length / icons.cols);
  ids.forEach((id, n) => ICON_AT.set(id, [slot, n]));
}

/** An item's own picture. */
export function itemIcon(defId: string): string {
  const at = ICON_AT.get(defId);
  if (!at) return img(`slot_${itemDef(defId).slot}`, 'slot');
  const [slot, n] = at;
  const rows = ICON_ROWS[slot];
  const x = ((n % icons.cols) / (icons.cols - 1)) * 100;
  const y = rows > 1 ? (Math.floor(n / icons.cols) / (rows - 1)) * 100 : 0;
  return `<i class="icon" style="background-image:url(assets/items_${slot}.webp);background-size:${icons.cols * 100}% ${rows * 100}%;background-position:${x.toFixed(3)}% ${y.toFixed(3)}%"></i>`;
}

/** One item as a tile: its icon on its rarity's colour, with a dot for its biome. `n` is how many there are; `data` adds attributes. */
export function itemCell(inst: ItemInstance | { uid: number; defId: string }, sel: boolean, act: string, site?: Site, day?: number, n = 1, data = ''): string {
  const it = itemDef(inst.defId);
  const mult = site && day ? itemMultiplier(it, site, day) : 1;
  const affColor = it.affinity ? BIOME_COLORS[it.affinity] : '';
  return `<div class="item q-${it.rarity} ${it.slot === 'town' ? 'relic' : ''} ${sel ? 'sel' : ''}" data-act="${act}" data-id="${inst.uid}" data-tip="item:${it.id}" ${data}>${itemIcon(it.id)}${n > 1 ? `<span class="count">${n}</span>` : ''}${affColor ? `<span class="aff" style="background:${affColor};${mult > 1 ? 'box-shadow:0 0 6px ' + affColor : mult < 1 ? 'opacity:.4' : ''}"></span>` : ''}</div>`;
}

export function itemDetail(defId: string, site?: Site, day?: number): string {
  const it = itemDef(defId);
  const mult = site && day ? itemMultiplier(it, site, day) : 1;
  const stats = itemStats(defId, mult || 1);
  const kind = it.slot === 'town' ? L(`${it.rarity} relic · works for the whole settlement`, `relikwia (${word(it.rarity)}) · działa na całą osadę`) : L(`${it.rarity} ${it.slot}`, `${word(it.slot)} · ${word(it.rarity)}`);
  return `<div class="row" style="align-items:flex-start"><div class="item big q-${it.rarity}">${itemIcon(defId)}</div><div class="grow"><div class="name r-${it.rarity}">${esc(it.name)}</div><div class="muted">${kind}${it.affinity ? ` · ${L(`${biomeDef(it.affinity).name} affinity`, `więź: ${biomeDef(it.affinity).name}`)}${mult !== 1 ? ` (${pct(mult - 1)} ${L('here', 'tutaj')})` : ''}` : ''}</div>
    ${stats ? `<div>${esc(stats)}${it.slot === 'town' ? L(' on every machine', ' na każdej maszynie') : ''}</div>` : ''}${it.special ? `<div class="muted" style="font-style:italic">${esc(it.special)}${it.effect || it.slot === 'town' ? '' : L(' (flavor)', ' (dla klimatu)')}</div>` : ''}<div class="muted">${L(`Sells for ${itemSellPrice(defId)}g · base value ${it.baseValue}g`, `Sprzedaż: ${itemSellPrice(defId)} zł · wartość ${it.baseValue} zł`)}</div></div></div>`;
}

/** The numbers of an item in one line. */
export const itemStats = (defId: string, mult = 1): string =>
  Object.entries(itemDef(defId).stats).map(([k, v]) => `${L(...STAT_NAMES[k as StatKey])} ${k === 'chainTargets' ? `+${v}` : pct(v * mult)}`).join(', ');

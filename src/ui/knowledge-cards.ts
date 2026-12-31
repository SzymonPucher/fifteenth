// The knowledge base's cards: everything there is to know about one monster, map, machine or item.
import { L, count } from '../i18n';
import { coin, word } from '../i18n/words';
import { WAVE_DAY, dayIndexOf, isBossMonth, monthName, seasonOf, yearName } from '../core/calendar';
import { balance, biomeDef, content, enemyDef } from '../core/content';
import { pathOf } from '../core/path';
import { describeSeason, seasonEffects } from '../core/season';
import type { EnemyDef, FacilityDef, ItemDef, MachineDef } from '../core/types';
import { firstWave } from '../core/waves';
import { enemyAbout, enemyNumbers } from './enemies';
import { esc, img, itemDetail, machineLine, trickLine } from './html';

export const TABS = ['monsters', 'maps', 'machines', 'items'] as const;
export type Tab = (typeof TABS)[number];

/** The address of a tab, or of one card in it. */
export const addressOf = (tab: Tab, id = ''): string => `#knowledge/${tab}${id ? `/${id}` : ''}`;

const lazy = (html: string): string => html.replace('<img ', '<img loading="lazy" ');
const link = (tab: Tab, id: string, html: string, more = ''): string => `<a href="${addressOf(tab, id)}" data-act="kbgo" data-tab="${tab}" data-id="${id}" ${more}>${html}</a>`;
const card = (id: string, html: string, cls = ''): string => `<article class="kbcard ${cls}" data-card="${id}" tabindex="-1">${html}</article>`;
const line = (name: string, html: string): string => (html ? `<div class="kbline"><b>${name}:</b> ${html}</div>` : '');

const BOSS_MONTHS = Array.from({ length: 12 }, (_, m) => m).filter(isBossMonth);
const bossMonth = (d: EnemyDef): string => monthName(BOSS_MONTHS.find((m) => seasonOf(m) === d.season)!);

/** The towns an enemy comes to by itself. */
export const townsOf = (id: string): FacilityDef[] => content.facilities.filter((f) => f.enemies.includes(id) || f.bosses.includes(id));

/** Whom it brings along: named in its description, linked here. */
function kinOf(d: EnemyDef): string[] {
  const called = (d.phases ?? []).flatMap((p) => p.abilities).flatMap((a) => (a === 'summon' ? ['hollow_choir'] : a === 'summonMites' ? ['sporecap_mite'] : []));
  if (d.abilities.includes('spillCorpses')) called.push('corpse');
  return [...new Set([...(d.spawn && d.spawn !== d.id ? [d.spawn] : []), ...called])];
}

const LOOT = (): string[] => [
  L('scrap', 'złom'), L('plain things', 'zwykłe rzeczy'), L('better things', 'lepsze rzeczy'), L('fine things', 'świetne rzeczy'), L('the best things', 'najlepsze rzeczy'),
];

export function monsterCard(d: EnemyDef): string {
  const towns = townsOf(d.id).map((f) => link('maps', f.id, esc(f.name)) + (d.boss ? '' : ` <span class="muted">(${L('from wave', 'od fali')} ${firstWave(f.id, d.id)})</span>`)).join(', ');
  return card(d.id, `<div class="kbhead">${lazy(img(`enemy_${d.id}`, 'kbface'))}<div class="grow">
      <h3 class="name">${esc(d.name)}${d.boss ? ` <span class="tag">${L('boss', 'boss')} · ${bossMonth(d)}</span>` : ''}</h3>
      <div class="stats">${enemyNumbers(d)}${enemyAbout(d)}</div></div></div>
    ${line(L('Comes to', 'Atakuje'), towns)}
    ${line(L('Lets out', 'Wypuszcza'), kinOf(d).map((k) => link('monsters', k, esc(enemyDef(k).name))).join(', '))}
    ${line(L('Against walls', 'Przeciw murom'), `${d.siege}/s`)}
    ${line(L('Loot', 'Łup'), `${LOOT()[d.dropTier]}, ${L('chance', 'szansa')} ${Math.round(d.boss ? 100 : Math.min(0.98, d.dropChance * balance().dropChanceMult) * 100)}%`)}`);
}

/** A wave day in the middle of each season, for what the season does to a town. */
const SEASON_DAYS = [1, 4, 7, 10].map((month) => dayIndexOf({ year: 1, month, day: WAVE_DAY }));

export function mapCard(f: FacilityDef): string {
  const b = biomeDef(f.biome);
  const seasons = SEASON_DAYS.map((day) => {
    const e = seasonEffects(f.id, day);
    const does = describeSeason(e);
    return does.length ? `${word(e.season)}: ${does.join(', ')}` : '';
  }).filter(Boolean);
  const high = f.map.features.filter((x) => x.buildable && x.rangeBonus);
  const blocked = [...new Set(f.map.features.filter((x) => !x.buildable).map((x) => word(x.kind)))];
  const bosses = f.bosses.map((id) => `${link('monsters', id, esc(enemyDef(id).name))} <span class="muted">(${bossMonth(enemyDef(id))})</span>`).join(', ');
  return card(f.id, `<img class="kbmap" loading="lazy" src="assets/maps/${f.id}_small.webp" alt="" draggable="false"/>
    <h3 class="name">${esc(f.name)}</h3>
    <div class="muted">${esc(b.name)} · ${esc(b.position)} · ${f.tier === 'starting' ? L('a run can start here', 'można tu zacząć grę') : L('by contract only', 'tylko z kontraktu')}</div>
    <p>${esc(f.flavor)}</p>
    ${f.trait ? `<p class="trait">${esc(f.trait)}</p>` : ''}
    <p class="muted">${esc(b.flavor)}</p>
    ${line(L('Seasons', 'Pory roku'), seasons.map((s) => `<span class="kbseason">${esc(s)}</span>`).join(''))}
    ${line(L('Road', 'Droga'), count(Math.round(pathOf(f.map).length), 'tile', 'tiles', 'pole', 'pola', 'pól'))}
    ${line(L('High ground', 'Wzniesienia'), high.length ? `${high.length} · ${L('range', 'zasięg')} +${Math.round(high[0].rangeBonus! * 100)}%` : '')}
    ${line(L('No building on', 'Nie da się budować na'), blocked.join(', '))}
    ${line(L('Contract', 'Kontrakt'), `${L('from', 'od')} ${Math.round(f.contractCost * balance().contractPriceStart)}${coin()}, ${L('dearer every month', 'co miesiąc drożej')}`)}
    ${line(L('Waves', 'Fale'), f.difficulty === 1 ? L('ordinary strength', 'zwykłej siły') : L(`${Math.round((f.difficulty - 1) * 100)}% stronger`, `o ${Math.round((f.difficulty - 1) * 100)}% silniejsze`))}
    ${line(L('Boss', 'Boss'), bosses || L('none, elite waves instead', 'brak, zamiast niego elitarne fale'))}
    <div class="faces">${f.enemies.map((e) => link('monsters', e, lazy(img(`enemy_${e}`)), `class="face" title="${esc(enemyDef(e).name)}" aria-label="${esc(enemyDef(e).name)}"`)).join('')}</div>
    <button class="btn small" data-act="kbtown" data-id="${f.id}">${L('All its monsters, described', 'Wszystkie tutejsze potwory z opisami')}</button>`, 'wide');
}

/** When a machine can be had, and how. */
export function supply(d: MachineDef): string {
  const when = d.unlockMonth ? `${monthName(d.unlockMonth % 12)} ${yearName(Math.floor(d.unlockMonth / 12) + 1)}` : '';
  if (d.plan) return `<span class="r-${d.plan}">${L(`needs a plan (${word(d.plan)})`, `wymaga planu (${word(d.plan)})`)}</span>${when ? L(`, dropped from ${when}`, `, wypada od: ${when}`) : ''}`;
  return when ? L(`in shops from ${when}`, `w warsztatach od: ${when}`) : L('in shops from the start', 'w warsztatach od początku');
}

export function machineCard(d: MachineDef): string {
  return card(d.id, `<div class="kbhead">${lazy(img(`machine_${d.id}`, 'kbface'))}<div class="grow">
      <h3 class="name ${d.plan ? `r-${d.plan}` : ''}">${esc(d.name)}</h3>
      <div class="stats">${esc(machineLine(d))}</div>${trickLine(d)}<div class="muted">${esc(d.flavor)}</div></div></div>
    ${line(L('Price', 'Cena'), `${d.cost}${coin()} · ${count(d.buildDays, 'day', 'days', 'dzień', 'dni', 'dni')} ${L('to build', 'budowy')}`)}
    ${line(L('To be had', 'Skąd'), supply(d))}
    ${line(L('Stands', 'Stoi'), `${d.placement === 'on' ? L('on the road', 'na drodze') : L('beside the road', 'obok drogi')} · ${d.footprint.w}×${d.footprint.h}`)}
    ${line(L('Holds out', 'Wytrzymałość'), `${d.hp} HP${d.armor ? ` · ${L('armor', 'pancerz')} ${Math.round(d.armor * 100)}%` : ''}`)}
    ${line(L('Cannot hit closer than', 'Nie trafia bliżej niż'), d.minRange ? `${d.minRange}` : '')}
    ${line(L('Holds', 'Mieści'), d.slots.map(word).join(', '))}`);
}

export const itemCard = (d: ItemDef): string => card(d.id, itemDetail(d.id));

export const NOTES: Record<Tab, () => string> = {
  monsters: () => L('Health is what they have in a town\'s first wave; it grows every month. ×1.5 means that kind of damage hurts half as much again, ×0.5 that half of it gets through.', 'HP to stan z pierwszej fali w placówce; rośnie co miesiąc. ×1.5 znaczy, że takie obrażenia bolą o połowę mocniej, a ×0.5, że przechodzi ich połowa.'),
  maps: () => L('Bosses never come with a town\'s first wave.', 'Boss nigdy nie przychodzi z pierwszą falą w placówce.'),
  machines: () => L('Numbers are those of a machine without items.', 'Liczby dotyczą maszyny bez założonych rzeczy.'),
  items: () => {
    const b = balance();
    const p = (v: number): string => `${Math.round(v * 100)}%`;
    const [hot, cold] = [biomeDef('ashlands').name, biomeDef('frostmarch').name];
    return L(`An item with an affinity is ${p(b.affinityBonus)} stronger in its own land and ${p(b.oppositePenalty)} weaker in the opposite one. ${hot} items gain ${p(b.seasonItemBonus)} in summer, ${cold} items in winter.`, `Rzecz z więzią jest o ${p(b.affinityBonus)} silniejsza w swojej krainie i o ${p(b.oppositePenalty)} słabsza w przeciwnej. Rzeczy z więzią „${hot}” są o ${p(b.seasonItemBonus)} silniejsze latem, a z więzią „${cold}” zimą.`);
  },
};
export const NAMES: Record<Tab, () => string> = {
  monsters: () => L('Monsters', 'Potwory'), maps: () => L('Maps', 'Mapy'), machines: () => L('Machines', 'Maszyny'), items: () => L('Items', 'Rzeczy'),
};

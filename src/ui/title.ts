// Title screen: pick a starting contract and seed.
import { L, count } from '../i18n';
import { languageButtons } from './language';
import { biomeDef, content, enemyDef, facilityDef } from '../core/content';
import { introducedTypes } from '../core/waves';
import { fullscreenButton } from './fullscreen';
import { dateOf, formatDate } from '../core/calendar';
import { ownedFacilities } from '../core/game';
import { readRun } from './saves';
import { store } from './store';
import { esc, img } from './html';
import { knowledgeButton } from './knowledge';

const howTo = (): string => L(`      <b>How it plays.</b> The run starts on January 1st. Every 15th, a wave walks the road at each facility you defend. If a single enemy reaches the base, that facility falls, with every machine and item in it.<br>
      <b>Between waves</b> you order machines from your shops. Each shop builds one machine at a time, so an order only helps if it lands before the 15th. Time moves only when you say so.<br>
      <b>There is no income.</b> Enemies drop items. Equip them on machines for power, or sell them for gold to buy more machines, shops and contracts.<br>
      <b>Contracts</b> add towns: more waves, more drops, more risk. No town holds forever, so you need the next one before the first is lost. The score is the number of months you survive.<br>
      <b>The main force</b> marches on one of your towns each month, and the others only see a small raid with rich loot. One town alone won't hold for long. The scouts say where a month ahead: send your best machines there, and they take their old places when they come back.<br>
      <b>Keys:</b> Space next delivery / pause · Enter skip to the 15th · N one day · P place next machine · Q/E switch facility · 1-4 battle speed · Esc cancel · Del sell machine.`,
  `<b>Zasady.</b> Gra zaczyna się 1 stycznia. Każdego piętnastego drogą ku każdej bronionej placówce rusza fala. Jeśli do bazy dotrze choć jeden wróg, placówka pada razem ze wszystkimi maszynami i przedmiotami.<br>
<b>Między falami</b> zamawiasz maszyny w warsztatach. Każdy warsztat buduje po jednej naraz, więc zamówienie pomaga tylko wtedy, gdy dotrze przed piętnastym. Czas płynie tylko wtedy, gdy o tym zdecydujesz.<br>
<b>Nie ma dochodu.</b> Z wrogów wypadają przedmioty. Zakładaj je na maszyny, by je wzmocnić, albo sprzedawaj za złoto na kolejne maszyny, warsztaty i kontrakty.<br>
<b>Kontrakty</b> dodają miasta: więcej fal, więcej łupów, większe ryzyko. Żadne miasto nie wytrzyma wiecznie, więc następne musisz mieć, zanim padnie pierwsze. Wynik to liczba przetrwanych miesięcy.<br>
<b>Główne siły</b> co miesiąc idą na jedno z twoich miast, a na pozostałe tylko mały najazd z bogatym łupem. Jedno miasto długo się nie utrzyma. Zwiadowcy mówią, gdzie uderzą, z miesięcznym wyprzedzeniem: poślij tam najlepsze maszyny, a po powrocie zajmą dawne miejsca.<br>
<b>Klawisze:</b> Spacja: następna dostawa lub pauza · Enter: do piętnastego · N: jeden dzień · P: postaw następną maszynę · Q/E: zmiana placówki · 1-4: prędkość walki · Esc: anuluj · Del: sprzedaj maszynę.`);

/** The way back into the saved run, if there is one. */
function savedRun(): string {
  const saved = readRun();
  if (!saved) return '';
  if (saved === 'unreadable') return `<div class="detail">${L('Your saved run comes from another version of the game and cannot be continued.', 'Zapisana gra pochodzi z innej wersji i nie da się jej kontynuować.')}</div>`;
  const g = saved.game;
  const towns = ownedFacilities(g).map((f) => facilityDef(f.id).name).join(', ');
  return `<button class="btn primary resume" data-act="continue"><b>${L('Continue your run', 'Kontynuuj grę')}</b><span>${formatDate(dateOf(g.day))} · ${esc(towns)} · ${Math.floor(g.gold)} ${L('gold', 'zł')}${g.phase === 'battle' ? L(' · wave in progress', ' · trwa fala') : ''}</span></button>`;
}

/** Write the title screen again, after the language changes. The seed being typed stays. */
export function redrawTitle(): void {
  const seed = (document.getElementById('seed') as HTMLInputElement | null)?.value;
  document.querySelector('.title')?.remove();
  renderTitle();
  if (seed !== undefined) (document.getElementById('seed') as HTMLInputElement).value = seed;
}

export function renderTitle(): void {
  const shown = document.querySelector('.title');
  if (shown) {
    // Only the full screen button changes while the title is up; the seed being typed stays.
    const fs = shown.querySelector('.fsbtn');
    if (fs) fs.outerHTML = fullscreenButton(true);
    return;
  }
  const hs = store.highScore();
  const saved = savedRun();
  const starts = content.facilities.filter((f) => f.tier === 'starting');
  const el = document.createElement('div');
  el.className = 'title';
  el.innerHTML = `<div class="title-inner">
    <h1>FIFTEENTH</h1>
    ${languageButtons()}
    <div class="tagline">${L('They come on the fifteenth of every month. You are the contractor who makes sure the facilities are still standing on the sixteenth.', 'Przychodzą piętnastego każdego miesiąca. Twój kontrakt: placówki mają jeszcze stać szesnastego.')}</div>
    ${hs ? `<div class="detail">${L('Best run', 'Najlepsza gra')}: <b>${count(hs.months, 'month', 'months', 'miesiąc', 'miesiące', 'miesięcy')}</b> ${L('survived', 'przetrwania')}, ${count(hs.waves, 'waves', 'waves', 'fala', 'fale', 'fal')}, ${L('starting at', 'pierwsza placówka:')} ${esc(facilityDef(hs.facility).name)} (${hs.date}).</div>` : ''}
    ${saved}
    <div class="row titlebtns">${knowledgeButton()}${fullscreenButton(true)}</div>
    <h3>${L('Choose your first contract', 'Wybierz pierwszy kontrakt')}</h3>
    <div class="starts">${starts.map((f) => {
      const b = biomeDef(f.biome);
      const enemies = [...new Set([...introducedTypes(f.id, 6)])].slice(0, 6);
      return `<button class="start" data-act="start" data-id="${f.id}">
        <h3>${esc(f.name)}</h3>
        <div class="muted">${esc(b.name)} · ${esc(b.position)}</div>
        <p style="font-size:13px">${esc(f.flavor)}</p>
        ${f.trait ? `<p class="trait">${esc(f.trait)}</p>` : ''}
        <div class="row" style="flex-wrap:wrap;gap:4px">${enemies.map((e) => `<span class="enemy-chip">${img(`enemy_${e}`)}${esc(enemyDef(e).name)}</span>`).join('')}</div>
        <p class="muted">${f.bosses.length ? `${L('Seasonal boss', 'Sezonowy boss')}: ${esc(f.bosses.map((x) => enemyDef(x).name).join(', '))}` : L('No seasonal boss here; its boss months bring elite waves instead.', 'Nie ma tu sezonowego bossa; w miesiącach bossów nadchodzą elitarne fale.')}<br>${esc(b.flavor)}</p>
      </button>`;
    }).join('')}</div>
    <div class="row" style="margin-top:12px"><span class="muted">${L('Seed', 'Ziarno losu')}</span><input id="seed" value="${Math.floor(Math.random() * 1e6)}" style="width:110px;background:var(--s800);color:var(--paper);border:1px solid var(--ink);border-radius:6px;padding:6px"/></div>
    <div class="how">${howTo()}
    </div>
  </div>`;
  document.body.appendChild(el);
}

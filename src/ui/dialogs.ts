// Modal dialogs (events, wave reports, game over), toasts and tooltips.
import { dateOf, formatDate } from '../core/calendar';
import { enemyDef, eventDef, facilityDef, itemDef, machineDef } from '../core/content';
import { score, type Game } from '../core/game';
import { eventGold, eventText, itemToGive, optionBlocked, optionOffered } from '../core/events';
import type { EventOption, EventOutcome, PendingEvent } from '../core/types';
import { store } from './store';
import { $, esc, img, itemCell, itemDetail, machineLine, trickLine } from './html';

/** Drops shown in a wave report; a big wave leaves far more. */
const SHOWN = 36;

/** The best drops of a wave, equal ones together. */
function dropGrid(drops: string[]): string {
  const n = new Map<string, number>();
  for (const d of drops) n.set(d, (n.get(d) ?? 0) + 1);
  const best = [...n].sort((a, b) => itemDef(b[0]).baseValue - itemDef(a[0]).baseValue).slice(0, SHOWN);
  return `<div class="items-grid" style="margin-top:4px">${best.map(([d, k], i) => itemCell({ uid: -i - 1, defId: d }, false, 'none', undefined, undefined, k)).join('')}</div>`;
}

function planFound(id: string): string {
  const d = machineDef(id);
  return `<div class="plan q-${d.plan ?? 'rare'}">${img(`machine_${id}`, 'thumb')}<div class="grow"><div class="muted">Plans found! You can now build:</div><div class="name r-${d.plan ?? 'rare'}">${esc(d.name)}</div><div class="stats">${esc(machineLine(d))}</div>${trickLine(d)}</div></div>`;
}

const paragraphs = (text: string): string => text.split('\n\n').map((p) => `<p>${esc(p)}</p>`).join('');

/** What an option asks for, on its button. */
function optionPrice(g: Game, o: EventOption): string {
  const parts: string[] = [];
  if (o.cost) parts.push(`${eventGold(g, o.cost)} gold`);
  if (o.gives) {
    const it = itemToGive(g, o.gives);
    parts.push(it ? `gives away ${itemDef(it.defId).name}` : `needs ${o.gives === 'uncommon' ? 'an' : 'a'} ${o.gives} item`);
  }
  return parts.length ? `<span class="price">${esc(parts.join(', '))}</span>` : '';
}

function eventDialog(g: Game, pe: PendingEvent): string {
  const e = eventDef(pe.defId);
  const kind = !e.generic ? '' : e.kind === 'positive' ? 'Good news' : e.kind === 'negative' ? 'Trouble' : 'A choice';
  const place = pe.facilityId ? facilityDef(pe.facilityId).name : '';
  const buttons = e.options.map((o, i) => (optionOffered(g, o) ? `<button class="btn" data-act="event" data-i="${i}" ${optionBlocked(g, o) ? 'disabled' : ''}><span class="grow">${esc(eventText(pe.facilityId, o.label))}</span>${optionPrice(g, o)}</button>` : '')).join('');
  return `<div class="dialog event"><div class="tale"><h2>${esc(eventText(pe.facilityId, e.title))}</h2><div class="muted">${[kind, esc(place), formatDate(dateOf(g.day))].filter((x) => x).join(' · ')}</div>
    ${pe.from ? `<div class="follows">Follows from “${esc(pe.from)}”</div>` : ''}<div class="story">${paragraphs(eventText(pe.facilityId, e.text))}</div></div><div class="opts">${buttons}</div></div>`;
}

function outcomeDialog(o: EventOutcome): string {
  return `<div class="dialog event"><div class="tale"><h2>${esc(o.title)}</h2><div class="story">${paragraphs(o.text)}</div>
    ${o.lines.length ? `<div class="came">${o.lines.map((l) => `<div class="${l.tone === 'info' ? 'muted' : l.tone}">${esc(l.text)}</div>`).join('')}</div>` : ''}</div>
    <div class="opts"><button class="btn primary" data-act="closeoutcome">Carry on</button></div></div>`;
}

export function renderModal(g: Game): void {
  const el = $('modal');
  let html = '';
  if (g.pendingEvent && g.phase === 'planning') {
    html = eventDialog(g, g.pendingEvent);
  } else if (g.outcome && store.view.showOutcome && g.phase === 'planning') {
    html = outcomeDialog(g.outcome);
  } else if (store.view.showReport && g.lastReports.length) {
    const over = g.phase === 'gameover';
    const sc = score(g);
    const hs = store.highScore();
    html = `<div class="dialog"><h2>${over ? 'The last facility has fallen' : `Wave report · ${formatDate(dateOf(g.lastReports[0].day))}`}</h2>
      ${g.lastReports.map((r) => `<div class="detail"><div class="row"><b class="grow">${esc(facilityDef(r.facilityId).name)}</b>${r.fell ? '<span class="tag warn">FELL</span>' : '<span class="tag ok">HELD</span>'}</div>
        <div class="muted">${r.kills} of ${r.enemies} killed${r.leaked ? ` · ${r.leaked} reached the base` : ''}${r.bossKilled ? ` · <b class="good">${esc(enemyDef(r.bossKilled).name)} slain</b>` : ''}</div>
        ${r.fell ? '<div class="bad">Every machine and item there is lost.</div>' : `${r.plans.map(planFound).join('')}<div>${r.gold ? `+${r.gold} gold · ` : ''}${r.drops.length} items${r.drops.length > SHOWN ? `, the best ${SHOWN} of them:` : ''}</div>${dropGrid(r.drops)}`}</div>`).join('')}
      ${over ? `<p>You survived <b>${sc.months} months</b> and ${sc.waves} waves${g.stats.plansFound.length ? `, and found the plans of ${g.stats.plansFound.length} building${g.stats.plansFound.length === 1 ? '' : 's'}` : ''}.${hs && hs.months <= sc.months ? ' <b class="good">A new best!</b>' : hs ? ` Best: ${hs.months} months.` : ''}</p><div class="opts"><button class="btn primary" data-act="newrun">New run</button></div>`
        : `<div class="opts"><button class="btn primary" data-act="closereport">Back to work</button></div>`}</div>`;
  }
  el.innerHTML = html;
  el.classList.toggle('on', !!html);
}

let toastTimer = 0;
export function renderToast(): void {
  const t = store.view.toast;
  const el = $('toast');
  if (!t) { el.innerHTML = ''; return; }
  el.innerHTML = `<div class="${t.tone === 'bad' ? 'bad' : t.tone === 'good' ? 'good' : ''}">${esc(t.text)}</div>`;
  clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => { store.view.toast = null; el.innerHTML = ''; }, 2200);
}

// ---------- Tooltips ----------

export function onTipMove(ev: MouseEvent): void {
  const tip = $('tip');
  const t = (ev.target as HTMLElement).closest('[data-tip]') as HTMLElement | null;
  // A tap makes a mouse move too: there, only what does nothing else on a tap explains itself
  const tapped = !matchMedia('(hover: hover)').matches && !!t?.dataset.act && t.dataset.act !== 'none';
  if (!t || !store.game || tapped) { tip.style.display = 'none'; return; }
  const [kind, id] = t.dataset.tip!.split(':');
  let html = '';
  if (kind === 'item') html = itemDetail(id, store.game.facilities[store.view.facility], store.game.day);
  else if (kind === 'enemy') { const d = enemyDef(id); html = `<b>${esc(d.name)}</b><br>${d.hp} HP · speed ${d.speed} · armor ${Math.round(d.armor * 100)}%${d.flying ? ' · flying' : ''}<br><span class="muted">${esc(d.flavor)}</span>`; }
  else if (kind === 'machine') { const d = machineDef(id); html = `<b>${esc(d.name)}</b><br>${esc(machineLine(d))}${trickLine(d)}Footprint ${d.footprint.w}×${d.footprint.h} · ${d.hp} HP<br><span class="muted">${esc(d.flavor)}</span>`; }
  tip.innerHTML = `<div class="hoverbox">${html}</div>`;
  tip.style.display = 'block';
  const x = Math.min(window.innerWidth - 310, ev.clientX + 14);
  const y = Math.min(window.innerHeight - 140, ev.clientY + 14);
  tip.style.left = `${x}px`;
  tip.style.top = `${y}px`;
}

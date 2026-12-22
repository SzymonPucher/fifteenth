// Modal dialogs (events, wave reports, game over), toasts and tooltips.
import { dateOf, formatDate } from '../core/calendar';
import { enemyDef, eventDef, facilityDef, machineDef } from '../core/content';
import { score, type Game } from '../core/game';
import { eventText } from '../core/events';
import { store } from './store';
import { $, esc, itemCell, itemDetail, machineLine } from './html';

export function renderModal(g: Game): void {
  const el = $('modal');
  let html = '';
  if (g.pendingEvent && g.phase === 'planning') {
    const e = eventDef(g.pendingEvent.defId);
    html = `<div class="dialog"><h2>${esc(e.title)}</h2><div class="muted">${e.kind === 'positive' ? 'Good news' : e.kind === 'negative' ? 'Trouble' : 'A choice'} · ${formatDate(dateOf(g.day))}</div><p>${esc(eventText(g, e.text))}</p>
      <div class="opts">${e.options.map((o, i) => `<button class="btn ${i === 0 ? 'primary' : ''}" data-act="event" data-i="${i}" ${o.requiresGold && g.gold < o.requiresGold ? 'disabled' : ''}>${esc(o.label)}</button>`).join('')}</div></div>`;
  } else if (store.view.showReport && g.lastReports.length) {
    const over = g.phase === 'gameover';
    const sc = score(g);
    const hs = store.highScore();
    html = `<div class="dialog"><h2>${over ? 'The last facility has fallen' : `Wave report · ${formatDate(dateOf(g.lastReports[0].day))}`}</h2>
      ${g.lastReports.map((r) => `<div class="detail"><div class="row"><b class="grow">${esc(facilityDef(r.facilityId).name)}</b>${r.fell ? '<span class="tag warn">FELL</span>' : '<span class="tag ok">HELD</span>'}</div>
        <div class="muted">${r.kills} of ${r.enemies} killed${r.leaked ? ` · ${r.leaked} reached the base` : ''}${r.bossKilled ? ` · <b class="good">${esc(enemyDef(r.bossKilled).name)} slain</b>` : ''}</div>
        ${r.fell ? '<div class="bad">Every machine and item there is lost.</div>' : `<div>${r.gold ? `+${r.gold} gold · ` : ''}${r.drops.length} items</div><div class="items-grid" style="margin-top:4px">${r.drops.slice(0, 40).map((d, i) => itemCell({ uid: -i - 1, defId: d }, false, 'none')).join('')}</div>`}</div>`).join('')}
      ${over ? `<p>You survived <b>${sc.months} months</b> and ${sc.waves} waves.${hs && hs.months <= sc.months ? ' <b class="good">A new best!</b>' : hs ? ` Best: ${hs.months} months.` : ''}</p><div class="opts"><button class="btn primary" data-act="newrun">New run</button></div>`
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
  if (!t || !store.game) { tip.style.display = 'none'; return; }
  const [kind, id] = t.dataset.tip!.split(':');
  let html = '';
  if (kind === 'item') html = itemDetail(id, store.game.facilities[store.view.facility], store.game.day);
  else if (kind === 'enemy') { const d = enemyDef(id); html = `<b>${esc(d.name)}</b><br>${d.hp} HP · speed ${d.speed} · armor ${Math.round(d.armor * 100)}%${d.flying ? ' · flying' : ''}<br><span class="muted">${esc(d.flavor)}</span>`; }
  else if (kind === 'machine') { const d = machineDef(id); html = `<b>${esc(d.name)}</b><br>${esc(machineLine(d))}<br>Footprint ${d.footprint.w}×${d.footprint.h} · ${d.hp} HP<br><span class="muted">${esc(d.flavor)}</span>`; }
  tip.innerHTML = `<div class="hoverbox">${html}</div>`;
  tip.style.display = 'block';
  const x = Math.min(window.innerWidth - 310, ev.clientX + 14);
  const y = Math.min(window.innerHeight - 140, ev.clientY + 14);
  tip.style.left = `${x}px`;
  tip.style.top = `${y}px`;
}

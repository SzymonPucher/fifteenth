// Side panel tabs (build, machines, items, market, map, log) and the machine inspector.
import { L, count, forms } from '../i18n';
import { Word, coin, word } from '../i18n/words';
import { dateOf, formatDate, monthIndex, monthName, nextWaveDay, yearName } from '../core/calendar';
import { biomeDef, content, enemyDef, facilityDef, itemDef, machineDef } from '../core/content';
import { contractPrice, itemBuyPrice, itemSellPrice, knowsPlan, machineUnlocked, orderETAs, orderPrice, ownedFacilities, planBuildings, productionRate, score, shopPrice, transferCost, transferDays, transferRoute, type Game } from '../core/game';
import { describeSeason, seasonEffects } from '../core/season';
import { machineStats } from '../core/stats';
import { tallied } from '../core/battle/specials';
import { bestFits, itemScore } from '../core/itemscore';
import { SLOTS, type FacilityState, type ItemInstance, type ItemSlot, type Machine, type MachineDef, type Slot } from '../core/types';
import { store } from './store';
import { $, BIOME_COLORS, esc, img, itemCell, itemDetail, itemStats, machineLine, trickLine, PAGE, pct, put, sel } from './html';

export function renderPanel(g: Game): void {
  const v = store.view;
  const fs = g.facilities[v.facility];
  const sc = score(g);
  const waiting = fs?.machines.filter((m) => !m.pos).length ?? 0;
  const tab = (id: typeof v.tab, label: string, badge?: number) => `<button class="${v.tab === id ? 'on' : ''}" data-act="tab" data-v="${id}">${label}${badge ? `<span class="badge">${badge}</span>` : ''}</button>`;
  let body = '';
  switch (v.tab) {
    case 'build': body = buildTab(g); break;
    case 'depot': body = depotTab(g); break;
    case 'items': body = itemsTab(g); break;
    case 'market': body = marketTab(g); break;
    case 'contracts': body = contractsTab(g); break;
    case 'log': body = `<h3>${L('Score', 'Wynik')}: ${count(sc.months, 'month', 'months', 'miesiąc', 'miesiące', 'miesięcy')} · ${count(sc.waves, 'waves', 'waves', 'fala', 'fale', 'fal')}</h3><div class="loglist">${g.log.slice().reverse().slice(0, 120).map((l) => `<div class="${l.tone === 'good' ? 'good' : l.tone === 'bad' ? 'bad' : ''}"><span class="muted">${formatDate(dateOf(l.day))}</span> ${esc(l.text)}</div>`).join('')}</div>`; break;
  }
  const scroll = document.querySelector('#panel .pbody')?.scrollTop ?? 0;
  const queueScroll = [...document.querySelectorAll<HTMLElement>('#panel .queue')].map((q) => [q.dataset.shop, q.scrollTop] as const);
  const changed = put($('panel'), `<div class="tabs">${tab('build', L('Build', 'Budowa'))}${tab('depot', L('Machines', 'Maszyny'), waiting)}${tab('items', L('Items', 'Rzeczy'), g.inventory.length)}${tab('market', L('Market', 'Targ'))}${tab('contracts', L('Map', 'Mapa'))}${tab('log', L('Log', 'Dziennik'))}<button class="fullbtn" data-act="panelfull" title="${v.panelFull ? L('Back to the map', 'Wróć do mapy') : L('Full screen', 'Pełny ekran')}" aria-label="${v.panelFull ? L('Back to the map', 'Wróć do mapy') : L('Full screen', 'Pełny ekran')}">${v.panelFull ? '✕' : '⤢'}</button></div>
    <div class="pbody">${body}</div>${inspector(g)}`);
  if (!changed) return;
  const pb = document.querySelector('#panel .pbody');
  if (pb) pb.scrollTop = scroll;
  for (const [shop, top] of queueScroll) {
    const q = document.querySelector<HTMLElement>(`#panel .queue[data-shop="${shop}"]`);
    if (q) q.scrollTop = top;
  }
}

/** A date without its year, for the narrow lists. */
const shortDate = (day: number): string => formatDate(dateOf(day)).replace(/, [YR]\d+$/, '');

function buildTab(g: Game): string {
  const fid = store.view.facility;
  const wd = nextWaveDay(g.day);
  let html = '';
  const rate = productionRate(g, fid);
  html += `<h3>${L('Shops', 'Warsztaty')}</h3>`;
  g.shops.forEach((s, i) => {
    const etas = orderETAs(g, i);
    const closed = s.closedUntil > g.day;
    html += `<div class="card" style="display:block"><div class="row"><b class="grow">${esc(s.name)}</b>${closed ? `<span class="tag warn">${L('shut until', 'zamknięte do')} ${formatDate(dateOf(s.closedUntil))}</span>` : ''}<span class="muted">${s.queue.length ? L(`${s.queue.length} queued`, `w kolejce: ${s.queue.length}`) : L('idle', 'bezczynny')}</span></div>
      <div class="queue" data-shop="${i}">${s.queue.map((o, k) => {
        const eta = etas.find((e) => e.uid === o.uid)?.day ?? g.day;
        const late = eta > wd;
        const d = machineDef(o.defId);
        const prog = k === 0 ? Math.min(1, s.progress / d.buildDays) : 0;
        return `<div class="qitem ${late ? 'late' : ''}"><span class="qname">${esc(d.name)} <span class="muted">→ ${esc(facilityDef(o.facilityId).name)}</span></span><span class="qwhen">${late ? '⚠ ' : ''}${shortDate(eta)} <button class="btn small" data-act="cancel" data-shop="${i}" data-id="${o.uid}">✕</button></span>${k === 0 ? `<div class="progress"><div style="width:${prog * 100}%"></div></div>` : ''}</div>`;
      }).join('') || `<div class="qempty muted">${L('Nothing queued', 'Kolejka pusta')}</div>`}</div></div>`;
  });
  const sp = shopPrice(g);
  if (sp !== null) html += `<button class="btn small" data-act="buyshop" ${g.gold < sp ? 'disabled' : ''}>${L(`Open another shop (${sp} gold): builds in parallel`, `Otwórz kolejny warsztat (${sp} zł): buduje równolegle`)}</button>`;
  html += `<h3>${L('Order for', 'Zamówienie dla:')} ${esc(facilityDef(fid).name)}</h3><div class="muted">${L(`Production speed here ${pct(rate - 1)}. Orders go to the shop that will finish first. ⚠ marks an order that lands after the 15th.`, `Tempo produkcji tutaj ${pct(rate - 1)}. Zamówienie trafia do warsztatu, który skończy najwcześniej. ⚠ oznacza dostawę po piętnastym.`)}</div>`;
  // Soonest shop
  let best = 0;
  let bestEnd = Infinity;
  g.shops.forEach((s, i) => {
    const e = orderETAs(g, i);
    const end = e.length ? e[e.length - 1].day : g.day - 1;
    const free = Math.max(end, s.closedUntil - 1);
    if (free < bestEnd) { bestEnd = free; best = i; }
  });
  const families = new Map<string, MachineDef[]>();
  for (const m of content.machines) {
    if (!families.has(m.family)) families.set(m.family, []);
    families.get(m.family)!.push(m);
  }
  const mi = monthIndex(dateOf(g.day));
  const plans = planBuildings();
  const known = plans.filter((m) => knowsPlan(g, m.id)).length;
  let planned = false;
  for (const [, list] of families) {
    if (list[0].plan && !planned) {
      planned = true;
      html += `<h3>${L(`From plans (${known} of ${plans.length} found)`, `Z planów (znalezione: ${known} z ${plans.length})`)}</h3>${known ? '' : `<div class="muted">${L('Enemies sometimes carry plans for buildings nobody else can make. Strong ones carry them more often, bosses very often.', 'Wrogowie miewają przy sobie plany budowli, których nikt inny nie potrafi postawić. Silni częściej, a bossowie bardzo często.')}</div>`}`;
    }
    const open = list.filter((m) => machineUnlocked(g, m.id));
    const locked = list.filter((m) => !machineUnlocked(g, m.id));
    for (const d of open) {
      const price = orderPrice(g, d.id, fid);
      const arrive = orderETAs(g, best, { uid: -1, defId: d.id, facilityId: fid, paid: 0 }).at(-1)?.day ?? Infinity;
      const late = arrive > wd;
      html += `<div class="card click ${g.gold < price ? 'dim' : ''}" data-act="order" data-id="${d.id}" data-shop="${best}" data-tip="machine:${d.id}">
        ${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name ${d.plan ? `r-${d.plan}` : ''}">${esc(d.name)} ${d.placement === 'on' ? `<span class="tag">${L('road', 'na drodze')}</span>` : ''}</div><div class="stats">${esc(machineLine(d))}</div>${trickLine(d)}
        <div class="stats">${count(d.buildDays, 'day', 'days', 'dzień', 'dni', 'dni')} · ${late ? `<span class="bad">${L('arrives after the wave', 'dotrze po fali')}</span>` : `${L('arrives', 'dotrze')} ${shortDate(arrive)}`}</div></div><div class="price">${price}${coin()}</div></div>`;
    }
    if (locked.length && open.length && !list[0].plan) {
      const next = locked.filter((m) => m.unlockMonth > mi).sort((a, b) => a.unlockMonth - b.unlockMonth)[0];
      if (next) html += `<div class="muted" style="margin:-2px 0 6px 8px">${L(`+${locked.length} more ${esc(list[0].name)} variant${locked.length > 1 ? 's' : ''}; next in`, `${esc(list[0].name)}: jeszcze ${locked.length} ${forms(locked.length, 'odmiana', 'odmiany', 'odmian')}; następna:`)} ${monthName(next.unlockMonth % 12)} ${yearName(Math.floor(next.unlockMonth / 12) + 1)}</div>`;
    }
  }
  const lockedFams = [...families.values()].filter((l) => !l[0].plan && !l.some((m) => machineUnlocked(g, m.id)));
  if (lockedFams.length) html += `<div class="muted" style="margin-top:8px">${L('Not yet available', 'Jeszcze niedostępne')}: ${lockedFams.map((l) => `${esc(l[0].name)} (${monthName(l[0].unlockMonth % 12)})`).join(', ')}.</div>`;
  return html;
}

function depotTab(g: Game): string {
  const fid = store.view.facility;
  const fs = g.facilities[fid];
  if (!fs) return '';
  const waiting = fs.machines.filter((m) => !m.pos);
  const placed = fs.machines.filter((m) => m.pos);
  const picked = (m: Machine): boolean => (sel.send ? sel.send.has(m.uid) : store.view.selected === m.uid);
  let html = sendBar(g, fs) + `<h3>${L('Waiting in the depot', 'Czekają w składzie')} (${waiting.length})</h3>`;
  if (!waiting.length) html += `<div class="muted">${L('Nothing waiting. Ordered machines appear here when they arrive.', 'Nic nie czeka. Zamówione maszyny pojawią się tu po dostawie.')}</div>`;
  for (const m of waiting) {
    const d = machineDef(m.defId);
    html += `<div class="card click ${picked(m) ? 'sel' : ''}" data-act="${sel.send ? 'picksend' : 'select'}" data-id="${m.uid}">${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name">${esc(d.name)}</div><div class="stats">${esc(machineLine(d))}</div>${trickLine(d)}</div>${sel.send ? '' : `<button class="btn small primary" data-act="place" data-id="${m.uid}">${L('Place', 'Postaw')}</button>`}</div>`;
  }
  const transit = g.transits.filter((t) => t.to === fid);
  if (transit.length) html += `<div class="muted">${L(`${transit.length} machine(s) in transit, arriving`, `Maszyny w drodze: ${transit.length}, przybycie`)} ${transit.map((t) => formatDate(dateOf(t.arriveDay))).join(', ')}.</div>`;
  html += `<h3>${L('On the map', 'Na mapie')} (${placed.length})</h3>`;
  for (const m of placed) {
    const d = machineDef(m.defId);
    const st = machineStats(m, g.facilities[fid], g.day);
    const items = SLOTS.filter((s) => m.items[s]).length;
    const isBar = d.behavior === 'barricade' || d.behavior === 'decoy';
    html += `<div class="card click ${picked(m) ? 'sel' : ''}" data-act="${sel.send ? 'picksend' : 'select'}" data-id="${m.uid}">${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name">${esc(d.name)}</div>
      <div class="stats">${isBar ? `${Math.round(m.hp)}/${st.hp} HP` : `${L('Kills', 'Zabici')}: ${m.kills}`} · ${L('items', 'rzeczy')} ${items}/${d.slots.length}${st.rangeBonusTerrain ? L(' · high ground', ' · wzniesienie') : ''}</div></div></div>`;
  }
  return html;
}

/** Sending several machines to another town at once. */
function sendBar(g: Game, fs: FacilityState): string {
  const others = ownedFacilities(g).filter((f) => f.id !== fs.id);
  if (!others.length || g.phase !== 'planning' || !fs.machines.length) { sel.send = null; return ''; }
  if (!sel.send) return `<button class="btn small" data-act="sendmode">${L('Send machines to another town…', 'Wyślij maszyny do innego miasta…')}</button>`;
  const to = others.find((f) => f.id === sel.sendTo) ?? others.find((f) => f.id === g.target) ?? others[0];
  sel.sendTo = to.id;
  const chosen = fs.machines.filter((m) => sel.send!.has(m.uid));
  const cost = chosen.reduce((a, m) => a + transferCost(m, fs, to, g.pacts), 0);
  const days = transferDays(fs, to, g.pacts);
  const there = g.day + days + 1;
  const late = there > nextWaveDay(g.day);
  const routeText = transferRoute(fs.id, to.id).biomes.map((b) => biomeDef(b).name).join(' → ');
  return `<div class="sellbar sendbar"><span class="grow">${L(`Tap machines to pick them · ${chosen.length} picked`, `Stukaj w maszyny · wybrane: ${chosen.length}`)}</span>
    <button class="btn small" data-act="sendall">${chosen.length === fs.machines.length ? L('None', 'Żadne') : L('All', 'Wszystkie')}</button>
    <select id="sendTo" class="btn small">${others.map((f) => `<option value="${f.id}" ${f === to ? 'selected' : ''}>${L('to', 'do:')} ${esc(facilityDef(f.id).name)} (${count(transferDays(fs, f, g.pacts), 'day', 'days', 'dzień', 'dni', 'dni')})${f.id === g.target ? ' ⚔' : ''}</option>`).join('')}</select>
    <button class="btn small primary" data-act="send" ${chosen.length && cost <= g.gold ? '' : 'disabled'}>${L('Send', 'Wyślij')} ${chosen.length} (${cost}${coin()})</button>
    <button class="btn small" data-act="sendmode">${L('Done', 'Gotowe')}</button></div>
    <div class="${late ? 'bad' : 'muted'}">${late ? L('⚠ They would come too late for the 15th.', '⚠ Nie zdążą na piętnastego.') : L(`There by ${formatDate(dateOf(there))}.`, `Dotrą: ${formatDate(dateOf(there))}.`)} ${L('Route', 'Trasa')}: ${esc(routeText)}. ${L('A machine that comes back takes its old place again.', 'Maszyna, która wraca, zajmuje swoje dawne miejsce.')}</div>`;
}

/** The two places a settlement has for relics. */
function relicPlaces(g: Game, fs: FacilityState): string {
  if (!fs.relics.some((r) => r) && !g.inventory.some((i) => itemDef(i.defId).slot === 'town')) return ''; // none seen yet
  const picked = sel.item !== null ? g.inventory.find((i) => i.uid === sel.item) : undefined;
  const ready = picked && itemDef(picked.defId).slot === 'town' && g.phase === 'planning';
  const spare = g.inventory.filter((i) => itemDef(i.defId).slot === 'town').length;
  return `<h3>${L('Relics of', 'Relikwie:')} ${esc(facilityDef(fs.id).name)}</h3><div class="relics">${fs.relics.map((r, i) => r
    ? `<div class="row">${itemCell(r, false, 'takerelic', fs, g.day, 1, `data-place="${i}"`)}<div class="grow stats"><b class="r-${itemDef(r.defId).rarity}">${esc(itemDef(r.defId).name)}</b><br>${esc([itemStats(r.defId), itemDef(r.defId).special].filter(Boolean).join('. '))}</div></div>`
    : `<div class="row"><div class="item empty relic ${ready ? 'ready' : ''}" data-act="${ready ? 'setrelic' : 'showslot'}" data-v="town" data-place="${i}">${ready ? '+' : ''}</div><div class="grow stats">${ready ? L('Tap to set it up here', 'Stuknij, by ją tu ustawić') : spare ? L(`Empty: ${spare} relic${spare === 1 ? '' : 's'} in your items`, `Puste. Relikwie w twoich rzeczach: ${spare}`) : L('Empty', 'Puste')}</div></div>`).join('')}</div>`;
}

/** The inventory as the filter and sorting have it, equal items together. */
function listed(g: Game, fs: FacilityState, target: Machine | null | undefined): { i: ItemInstance; n: number }[] {
  const list = g.inventory.filter((i) => sel.slot === 'all' || itemDef(i.defId).slot === sel.slot);
  const worth = new Map<string, number>();
  const rate = (id: string): number => {
    if (!worth.has(id)) worth.set(id, sel.sort === 'fit' && target ? itemScore(id, target, fs, g.day) : itemDef(id).baseValue);
    return worth.get(id)!;
  };
  if (sel.sort === 'new') list.sort((a, b) => b.uid - a.uid);
  else list.sort((a, b) => rate(b.defId) - rate(a.defId) || itemDef(b.defId).baseValue - itemDef(a.defId).baseValue || (a.defId < b.defId ? -1 : a.defId > b.defId ? 1 : a.uid - b.uid));
  if (sel.many) return list.map((i) => ({ i, n: 1 }));
  const out = new Map<string, { i: ItemInstance; n: number }>();
  for (const i of list) {
    const e = out.get(i.defId);
    if (!e) out.set(i.defId, { i, n: 1 });
    else {
      e.n++;
      if (i.uid === sel.item) e.i = i;
    }
  }
  return [...out.values()];
}

function itemsTab(g: Game): string {
  const fid = store.view.facility;
  const fs = g.facilities[fid];
  if (!fs) return '';
  const inv = g.inventory;
  if (sel.item !== null && !inv.some((i) => i.uid === sel.item)) sel.item = null;
  if (sel.many) for (const uid of sel.many) if (!inv.some((i) => i.uid === uid)) sel.many.delete(uid);
  const target = store.view.selected ? fs.machines.find((m) => m.uid === store.view.selected) : null;
  if (!target && sel.sort === 'fit') sel.sort = 'value';
  let html = relicPlaces(g, fs);
  html += `<h3>${L('Items', 'Rzeczy')} (${inv.length})</h3>`;
  if (!inv.length) return `${html}<div class="muted">${L('No items yet. Enemies drop them; stronger enemies drop more often. Fit them to machines or sell them.', 'Nie masz jeszcze żadnych rzeczy. Wypadają z wrogów, z silniejszych częściej. Można je zakładać na maszyny albo sprzedawać.')}</div>`;
  const counts = new Map<string, number>();
  for (const i of inv) counts.set(itemDef(i.defId).slot, (counts.get(itemDef(i.defId).slot) ?? 0) + 1);
  const chip = (id: ItemSlot | 'all', label: string, n: number) => `<button class="chip ${sel.slot === id ? 'on' : ''}" data-act="showslot" data-v="${id}">${id === 'all' ? label : `${id === 'town' ? '✦' : img(`slot_${id}`)}<span class="lbl">${label}</span>`} <span class="muted">${n}</span></button>`;
  html += `<div class="chips">${chip('all', L('All', 'Wszystkie'), inv.length)}${[...SLOTS, 'town' as const].map((s) => chip(s, s === 'town' ? L('Relics', 'Relikwie') : Word(s), counts.get(s) ?? 0)).join('')}</div>`;
  const order = (id: typeof sel.sort, label: string) => `<button class="chip ${sel.sort === id ? 'on' : ''}" data-act="sortitems" data-v="${id}">${label}</button>`;
  html += `<div class="chips">${order('value', L('Valuable first', 'Najcenniejsze'))}${order('new', L('Newest', 'Najnowsze'))}${target ? order('fit', `${L('Best for', 'Najlepsze dla:')} ${esc(machineDef(target.defId).name)}`) : ''}${sel.many ? '' : '<button class="chip" data-act="pickmode">☑ ' + L('Select', 'Zaznacz') + '</button>'}</div>`;
  const list = listed(g, fs, target);
  const shown = sel.slot === 'all' ? inv : inv.filter((i) => itemDef(i.defId).slot === sel.slot);
  if (sel.many) html += pickBar(shown);
  if (sel.item !== null && !sel.many) html += itemActions(g, fs, inv.find((i) => i.uid === sel.item)!, target);
  const picked = (uid: number) => (sel.many ? sel.many.has(uid) : uid === sel.item);
  html += `<div class="items-grid ${sel.many ? 'picking' : ''}">${list.slice(0, sel.shown).map(({ i, n }) => itemCell(i, picked(i.uid), 'selitem', fs, g.day, n)).join('')}</div>`;
  if (list.length > sel.shown) html += `<button class="btn more" data-act="moreitems">${L(`Show ${Math.min(PAGE, list.length - sel.shown)} more of ${list.length - sel.shown}`, `Pokaż jeszcze ${Math.min(PAGE, list.length - sel.shown)} z ${list.length - sel.shown}`)}</button>`;
  if (shown.length && !sel.many) html += `<button class="btn small danger" style="margin-top:8px" data-act="sellall">${L('Sell all', 'Sprzedaj wszystko:')} ${shown.length}${sel.slot === 'all' ? '' : L(` ${sel.slot === 'town' ? 'relics' : `${sel.slot} items`}`, ` (${sel.slot === 'town' ? 'relikwie' : word(sel.slot)})`)} (${shown.reduce((a, i) => a + itemSellPrice(i.defId), 0)}${coin()})</button>`;
  html += `<div class="muted" style="margin-top:8px">${L('Items are shared by all your facilities. A coloured dot marks a biome affinity: glowing means stronger here, faded means weaker.', 'Rzeczy są wspólne dla wszystkich placówek. Kolorowa kropka to więź z biomem: świecąca oznacza, że tutaj działa mocniej, przygaszona, że słabiej.')}</div>`;
  return html;
}

/** What can be done with the picked item. */
function itemActions(g: Game, fs: FacilityState, inst: ItemInstance, target: Machine | null | undefined): string {
  const it = itemDef(inst.defId);
  const planning = g.phase === 'planning';
  let use: string;
  if (it.slot === 'town') {
    const free = fs.relics.findIndex((r) => !r);
    const twice = fs.relics.some((r) => r?.defId === it.id);
    use = twice ? `<span class="muted">${L('One of these already stands here.', 'Taka już tu stoi.')}</span>`
      : free >= 0 ? `<button class="btn small primary" data-act="setrelic" data-place="${free}" ${planning ? '' : 'disabled'}>${L('Set up in', 'Ustaw:')} ${esc(facilityDef(fs.id).name)}</button>`
        : fs.relics.map((r, i) => `<button class="btn small" data-act="setrelic" data-place="${i}" ${planning ? '' : 'disabled'}>${L('Swap for', 'Zamień za:')} ${esc(itemDef(r!.defId).name)}</button>`).join('');
  } else if (target) {
    const fits = machineDef(target.defId).slots.includes(it.slot);
    const worn = target.items[it.slot];
    use = `<button class="btn small primary" data-act="equip" data-id="${inst.uid}" ${fits && planning ? '' : 'disabled'}>${worn && fits ? `${L('Swap for', 'Zamień za:')} ${esc(itemDef(worn.defId).name)}` : `${L('Fit to', 'Załóż na:')} ${esc(machineDef(target.defId).name)}`}${fits ? '' : L(` (no ${it.slot} slot)`, ` (brak gniazda: ${word(it.slot)})`)}</button>`;
  } else use = `<span class="muted">${L('Select a machine on the map to fit it.', 'Wybierz maszynę na mapie, by to założyć.')}</span>`;
  return `<div class="detail">${itemDetail(inst.defId, fs, g.day)}<div class="row" style="margin-top:6px;flex-wrap:wrap">${use}
    <button class="btn small danger" data-act="sellitem" data-id="${inst.uid}">${L('Sell', 'Sprzedaj')} ${itemSellPrice(inst.defId)}${coin()}</button></div></div>`;
}

/** What is picked and what to do with it, while picking several. Everything here is unassigned: fitted items live on their machines. */
function pickBar(inv: ItemInstance[]): string {
  const chosen = inv.filter((i) => sel.many!.has(i.uid));
  const gold = chosen.reduce((a, i) => a + itemSellPrice(i.defId), 0);
  const pick = (r: string, label: string) => (inv.some((i) => itemDef(i.defId).rarity === r) ? `<button class="btn small" data-act="pickrarity" data-v="${r}">${label}</button>` : '');
  return `<div class="sellbar"><span class="grow">${L(`Tap items to pick them · ${chosen.length} picked`, `Stukaj w rzeczy · wybrane: ${chosen.length}`)}</span>${pick('common', L('Commons', 'Pospolite'))}${pick('uncommon', L('+ Uncommons', '+ Niepospolite'))}
    <button class="btn small" data-act="pickall">${chosen.length === inv.length ? L('None', 'Żadne') : L('All', 'Wszystkie')}</button>
    <button class="btn small danger" data-act="sellpicked" ${chosen.length ? '' : 'disabled'}>${L('Sell', 'Sprzedaj')} ${chosen.length} (${gold}${coin()})</button>
    <button class="btn small" data-act="pickmode">${L('Done', 'Gotowe')}</button></div>`;
}

function marketTab(g: Game): string {
  const fid = store.view.facility;
  const offer = g.itemShop.offer;
  let html = `<h3>${L('Item market', 'Targ rzeczy')} · ${monthName(dateOf(g.day).month)}</h3><div class="muted">${L("Fifteen items, new stock every month. Buying costs 1.5× an item's value; selling pays 0.6×.", 'Piętnaście rzeczy, co miesiąc nowy towar. Kupno kosztuje 1,5× wartości, sprzedaż daje 0,6×.')}${g.itemShopDiscount ? ` <b class="good">${L(`${Math.round(g.itemShopDiscount * 100)}% off this month.`, `W tym miesiącu ${Math.round(g.itemShopDiscount * 100)}% taniej.`)}</b>` : ''}</div>`;
  if (sel.market !== null && offer[sel.market]) {
    const id = offer[sel.market]!;
    const p = itemBuyPrice(g, id);
    html += `<div class="detail">${itemDetail(id, g.facilities[fid], g.day)}<button class="btn small primary" style="margin-top:6px" data-act="buyitem" data-i="${sel.market}" ${g.gold < p ? 'disabled' : ''}>${L('Buy for', 'Kup za')} ${p}${coin()}</button></div>`;
  }
  html += offer.map((id, i) => id ? `<div class="card click" data-act="selmarket" data-i="${i}">${itemCell({ uid: i, defId: id }, i === sel.market, 'selmarket-x', g.facilities[fid], g.day)}<div class="grow"><div class="name r-${itemDef(id).rarity}">${esc(itemDef(id).name)}</div><div class="stats">${esc(itemDef(id).slot === 'town' ? `${L('Relic', 'Relikwia')}. ${itemDef(id).special ?? itemStats(id)}` : itemStats(id))}</div></div><div class="price">${itemBuyPrice(g, id)}${coin()}</div></div>` : `<div class="card dim"><div class="muted">${L('Sold', 'Sprzedane')}</div></div>`).join('');
  return html;
}

function contractsTab(g: Game): string {
  const sid = sel.site ?? store.view.facility;
  const hub = facilityDef('clockwork_foundry');
  const [hx, hy] = [hub.mapPos[0] * 100, hub.mapPos[1] * 100];

  const routePaths = content.facilities
    .filter((fac) => fac.id !== hub.id)
    .map((fac, idx) => {
      const fState = g.facilities[fac.id];
      const [fx, fy] = [fac.mapPos[0] * 100, fac.mapPos[1] * 100];
      const dx = fx - hx;
      const dy = fy - hy;
      const len = Math.hypot(dx, dy) || 1;
      const bend = (idx % 2 === 0 ? 1 : -1) * Math.min(7, len * 0.14);
      const cx = (hx + fx) / 2 - (dy / len) * bend;
      const cy = (hy + fy) / 2 + (dx / len) * bend;
      const d = `M${hx.toFixed(1)} ${hy.toFixed(1)} Q${cx.toFixed(1)} ${cy.toFixed(1)} ${fx.toFixed(1)} ${fy.toFixed(1)}`;
      const isOwned = fState.owned && fState.alive;
      const isFallen = fState.owned && !fState.alive;
      const isSel = sid === fac.id;
      const cls = `route ${isOwned ? 'owned' : isFallen ? 'fallen' : 'avail'} ${isSel ? 'sel' : ''}`;
      return `${isOwned ? `<path class="route-glow" d="${d}"/>` : ''}<path class="${cls}" d="${d}"/>`;
    })
    .join('');

  const reach = L('The Greywater Reach', 'Rubieże Szarowodzia');
  let html = `<h3>${reach}</h3><div class="region">
    <img class="region-bg" src="assets/region_map.png" alt="${L('Map of The Greywater Reach', 'Mapa Rubieży Szarowodzia')}" draggable="false"/>
    <div class="region-vignette" aria-hidden="true"></div>
    <svg class="region-lines" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
      <circle class="route-hub-ring" cx="${hx}" cy="${hy}" r="5.5"/>
      <circle class="route-outer-ring" cx="${hx}" cy="${hy}" r="39"/>
      ${routePaths}
    </svg>`;
  const biomePos: Record<string, [number, number]> = {
    frostmarch: [0.42, 0.23],
    ashlands: [0.81, 0.57],
    drowned: [0.16, 0.64],
    deepwood: [0.49, 0.74],
    clockwork: [0.5, 0.39],
    gloam: [0.79, 0.06],
  };
  for (const [b, [x, y]] of Object.entries(biomePos)) {
    html += `<div class="biome" style="left:${x * 100}%;top:${y * 100}%">${esc(biomeDef(b as never).name)}</div>`;
  }
  for (const f of content.facilities) {
    const fs = g.facilities[f.id];
    const isOwned = fs.owned && fs.alive;
    const isFallen = fs.owned && !fs.alive;
    const isSel = sid === f.id;
    const hasBoss = f.bosses.length > 0;
    const col = BIOME_COLORS[f.biome];
    const alignCls = f.mapPos[0] < 0.2 ? 'align-left' : f.mapPos[0] > 0.82 ? 'align-right' : '';
    const stateCls = isOwned ? 'owned' : isFallen ? 'fallen' : 'avail';
    html += `<button type="button" class="site ${stateCls} ${isSel ? 'sel' : ''} ${alignCls}" data-act="site" data-id="${f.id}" style="left:${f.mapPos[0] * 100}%;top:${f.mapPos[1] * 100}%;--pin-col:${col}">
      <span class="pin-wrap">
        ${isOwned ? '<span class="pin-pulse" aria-hidden="true"></span>' : ''}
        <span class="pin">${isFallen ? '<span class="pin-cross" aria-hidden="true">✕</span>' : isOwned ? '<span class="pin-core" aria-hidden="true"></span>' : '<span class="pin-dot" aria-hidden="true"></span>'}</span>
        ${hasBoss && !isFallen ? '<span class="pin-boss" aria-hidden="true">☠</span>' : ''}
      </span>
      <span class="site-lbl">${esc(f.name)}${isFallen ? ' ✝' : g.target === f.id ? ' ⚔' : ''}</span>
    </button>`;
  }
  html += `</div>
  <div class="region-legend" aria-hidden="true">
    <span><i class="lg-dot lg-owned"></i>${L('Owned', 'Twoje')}</span>
    <span><i class="lg-dot lg-avail"></i>${L('Contract', 'Kontrakt')}</span>
    <span><i class="lg-dot lg-boss">☠</i>Boss</span>
    <span><i class="lg-dot lg-fallen">✕</i>${L('Fallen', 'Upadłe')}</span>
  </div>`;
  const f = facilityDef(sid);
  const fs = g.facilities[sid];
  const b = biomeDef(f.biome);
  const price = contractPrice(g, f.id);
  const ses = describeSeason(seasonEffects(f.id, g.day));
  html += `<div class="detail"><div class="name">${esc(f.name)} <span class="muted">· ${esc(b.name)} · ${word(f.tier)}</span></div><p style="margin:4px 0">${esc(f.flavor)}</p>
    <div class="row" style="flex-wrap:wrap;gap:4px">${[...new Set(f.enemies)].map((e) => `<span class="enemy-chip">${img(`enemy_${e}`)}${esc(enemyDef(e).name)}</span>`).join('')}</div>
    <div class="muted">${f.bosses.length ? `${L('Bosses', 'Bossowie')}: ${f.bosses.map((x) => `${enemyDef(x).name} (${word(enemyDef(x).season!)})`).join(', ')}` : L('No seasonal boss: elite waves in boss months.', 'Bez sezonowego bossa: w miesiącach bossów elitarne fale.')} · ${L('Threat', 'Zagrożenie')} ×${f.difficulty}</div>
    <div class="muted">${L('Season now', 'Pora roku')}: ${ses.length ? esc(ses.join(', ')) : L('no effect', 'bez wpływu')}</div>
    ${fs.owned ? (fs.alive ? `<div class="good">${L('Yours since', 'Twoja od')} ${formatDate(dateOf(fs.contractDay ?? 1))} · ${L('waves held', 'odparte fale')}: ${fs.wavesSurvived} · ${L('machines', 'maszyny')}: ${fs.machines.length}</div><button class="btn small" data-act="fac" data-id="${f.id}">${L('View', 'Pokaż')}</button>` : `<div class="bad">${L(`Fell on ${formatDate(dateOf(fs.lostDay ?? 1))}. The contract is gone for this run.`, `Upadła ${formatDate(dateOf(fs.lostDay ?? 1))}. Ten kontrakt przepadł w tej rozgrywce.`)}</div>`)
      : `<button class="btn primary" data-act="contract" data-id="${f.id}" ${g.gold < price || g.phase !== 'planning' ? 'disabled' : ''}>${L(`Sign contract: ${price} gold`, `Podpisz kontrakt: ${price} zł`)}</button><div class="muted">${L('Its waves start on the next 15th, from wave 1. Contracts get dearer with every month and every town. With several towns the main force marches on one of them each month; the others only see a small raid with rich loot.', 'Fale zaczną się najbliższego piętnastego, od fali 1. Kontrakty drożeją z każdym miesiącem i każdym miastem. Gdy miast jest kilka, główne siły co miesiąc idą na jedno z nich, a na pozostałe tylko mały najazd z bogatym łupem.')}</div>`}</div>`;
  return html;
}

function inspector(g: Game): string {
  const fid = store.view.facility;
  const m = store.view.selected ? g.facilities[fid]?.machines.find((x) => x.uid === store.view.selected) : null;
  if (!m) return '';
  const d = machineDef(m.defId);
  const st = machineStats(m, g.facilities[fid], g.day);
  const bt = g.battles[fid];
  const bm = bt?.machines.find((x) => x.uid === m.uid);
  const isBar = d.behavior === 'barricade' || d.behavior === 'decoy';
  const hp = bm ? Math.round(bm.hp) : isBar ? Math.round(m.hp) : st.hp;
  const lines: string[] = [];
  if (st.damage > 0) lines.push(`${L('Damage', 'Obrażenia')} ${st.damage.toFixed(1)} × ${st.fireRate.toFixed(2)}/s`);
  if (d.params?.tally && bm) lines.push(`${L('From kills this wave', 'Za zabitych w tej fali')} ${pct(tallied(bm))}`);
  if (st.range > 0 && !isBar) lines.push(`${L('Range', 'Zasięg')} ${st.range.toFixed(1)}${st.rangeBonusTerrain ? ` (${L('high ground', 'wzniesienie')} ${pct(st.rangeBonusTerrain)})` : ''}`);
  if (st.crit > 0) lines.push(`${L('Crit', 'Kryt.')} ${Math.round(st.crit * 100)}% ×${st.critMult}`);
  if (st.splash > 0) lines.push(`${L('Splash', 'Wybuch')} ${st.splash.toFixed(1)}`);
  if (st.chain > 0) lines.push(`${L('Chains', 'Łańcuch')} ${st.chain}`);
  if (st.burn > 0) lines.push(`${L('Burn', 'Ogień')} ${st.burn.toFixed(1)}/s`);
  if (st.slow > 0) lines.push(`${L('Slow', 'Spowolnienie')} ${Math.round(st.slow * 100)}%`);
  if (st.armorPiercing > 0) lines.push(`${L('Armor-piercing', 'Przebicie pancerza')} ${Math.round(st.armorPiercing * 100)}%`);
  if (st.goldPerKill > 0) lines.push(`${L('Gold per kill', 'Złoto za zabicie')} ${pct(st.goldPerKill)}`);
  if (st.dropChance > 0) lines.push(`${L('Drop chance', 'Szansa na łup')} ${pct(st.dropChance)}`);
  if (st.productionSpeed > 0) lines.push(`${L('Production', 'Produkcja')} ${pct(st.productionSpeed)}`);
  const fits = g.phase === 'planning' ? bestFits(m, g.facilities[fid], g.day, g.inventory).length : 0;
  const others = ownedFacilities(g).filter((f) => f.id !== fid);
  const selInv = sel.item !== null ? g.inventory.find((i) => i.uid === sel.item) : null;
  return `<div class="inspector ${store.view.tab === 'items' ? 'brief' : ''}"><div class="row">${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name">${esc(d.name)}</div><div class="muted flavor">${esc(d.flavor)}</div>${trickLine(d)}</div>${fits ? `<button class="btn small primary" data-act="fitbest" data-id="${m.uid}">${L('Fit best items', 'Załóż najlepsze')} (${fits})</button>` : ''}<button class="btn small" data-act="deselect">✕</button></div>
    <div class="stats" style="font-size:12px">HP ${hp}/${st.hp} · ${L('armor', 'pancerz')} ${Math.round(st.armor * 100)}% · ${L('kills', 'zabici')}: ${m.kills} · ${L('waves', 'fale')}: ${m.wavesFought}<br>${lines.join(' · ')}</div>
    <div class="slotrow">${d.slots.map((s: Slot) => {
      const it = m.items[s];
      return `<div class="slotbox">${it ? itemCell(it, false, 'unequip', g.facilities[fid], g.day, 1, `data-slot="${s}"`) : `<div class="item empty" ${selInv && itemDef(selInv.defId).slot === s ? 'style="outline:2px dashed var(--ochre)" data-act="equip" data-id="' + selInv.uid + '"' : `data-act="showslot" data-v="${s}"`}>${img(`slot_${s}`, 'slot')}</div>`}${word(s)}</div>`;
    }).join('')}</div>
    <div class="muted flavor">${g.phase === 'planning' ? L('Tap a fitted item to take it off, or an empty slot to see what fits.', 'Stuknij założoną rzecz, by ją zdjąć, albo puste gniazdo, by zobaczyć, co pasuje.') : L('Items can be changed between waves.', 'Rzeczy można zmieniać między falami.')}</div>
    ${g.phase === 'planning' ? `<div class="row orders" style="flex-wrap:wrap;margin-top:6px">
      ${m.pos ? `<button class="btn small" data-act="move" data-id="${m.uid}">${L('Move', 'Przestaw')}</button>` : `<button class="btn small primary" data-act="place" data-id="${m.uid}">${L('Place', 'Postaw')}</button>`}
      <button class="btn small danger" data-act="sellmachine" data-id="${m.uid}">${L('Sell', 'Sprzedaj')}</button>
      ${others.length ? `<select id="xferTo" class="btn small">${others.map((f) => `<option value="${f.id}">${esc(facilityDef(f.id).name)} (${transferCost(m, g.facilities[fid], f, g.pacts)}${coin()}, ${count(transferDays(g.facilities[fid], f, g.pacts), 'day', 'days', 'dzień', 'dni', 'dni')})</option>`).join('')}</select><button class="btn small" data-act="transfer" data-id="${m.uid}">${L('Transfer', 'Przenieś')}</button>` : ''}
    </div>` : g.phase === 'battle' && !m.pos ? `<div class="row orders" style="margin-top:6px"><button class="btn small primary" data-act="place" data-id="${m.uid}">${L('Place', 'Postaw')}</button></div>` : ''}</div>`;
}

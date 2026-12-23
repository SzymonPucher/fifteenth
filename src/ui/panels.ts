// Side panel tabs (build, machines, items, market, map, log) and the machine inspector.
import { dateOf, formatDate, MONTH_NAMES, monthIndex, nextWaveDay } from '../core/calendar';
import { biomeDef, content, enemyDef, facilityDef, itemDef, machineDef } from '../core/content';
import { contractPrice, itemBuyPrice, itemSellPrice, knowsPlan, machineUnlocked, orderETAs, orderPrice, ownedFacilities, planBuildings, productionRate, score, shopPrice, transferCost, transferDays, type Game } from '../core/game';
import { describeSeason, seasonEffects } from '../core/season';
import { machineStats } from '../core/stats';
import { bestFits, itemScore } from '../core/itemscore';
import { SLOTS, type FacilityState, type ItemInstance, type ItemSlot, type Machine, type MachineDef, type Slot } from '../core/types';
import { store } from './store';
import { $, BIOME_COLORS, esc, img, itemCell, itemDetail, itemStats, machineLine, trickLine, PAGE, pct, sel } from './html';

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
    case 'log': body = `<h3>Score: ${sc.months} month${sc.months === 1 ? '' : 's'} · ${sc.waves} waves</h3><div class="loglist">${g.log.slice().reverse().slice(0, 120).map((l) => `<div class="${l.tone === 'good' ? 'good' : l.tone === 'bad' ? 'bad' : ''}"><span class="muted">${formatDate(dateOf(l.day))}</span> ${esc(l.text)}</div>`).join('')}</div>`; break;
  }
  const scroll = document.querySelector('#panel .pbody')?.scrollTop ?? 0;
  const queueScroll = [...document.querySelectorAll<HTMLElement>('#panel .queue')].map((q) => [q.dataset.shop, q.scrollTop] as const);
  $('panel').innerHTML = `<div class="tabs">${tab('build', 'Build')}${tab('depot', 'Machines', waiting)}${tab('items', 'Items', g.inventory.length)}${tab('market', 'Market')}${tab('contracts', 'Map')}${tab('log', 'Log')}<button class="fullbtn" data-act="panelfull" title="${v.panelFull ? 'Back to the map' : 'Full screen'}" aria-label="${v.panelFull ? 'Back to the map' : 'Full screen'}">${v.panelFull ? '✕' : '⤢'}</button></div>
    <div class="pbody">${body}</div>${inspector(g)}`;
  const pb = document.querySelector('#panel .pbody');
  if (pb) pb.scrollTop = scroll;
  for (const [shop, top] of queueScroll) {
    const q = document.querySelector<HTMLElement>(`#panel .queue[data-shop="${shop}"]`);
    if (q) q.scrollTop = top;
  }
}

function buildTab(g: Game): string {
  const fid = store.view.facility;
  const wd = nextWaveDay(g.day);
  let html = '';
  const rate = productionRate(g, fid);
  html += `<h3>Shops</h3>`;
  g.shops.forEach((s, i) => {
    const etas = orderETAs(g, i);
    const closed = s.closedUntil > g.day;
    html += `<div class="card" style="display:block"><div class="row"><b class="grow">${esc(s.name)}</b>${closed ? `<span class="tag warn">shut until ${formatDate(dateOf(s.closedUntil))}</span>` : ''}<span class="muted">${s.queue.length ? `${s.queue.length} queued` : 'idle'}</span></div>
      <div class="queue" data-shop="${i}">${s.queue.map((o, k) => {
        const eta = etas.find((e) => e.uid === o.uid)?.day ?? g.day;
        const late = eta > wd;
        const d = machineDef(o.defId);
        const prog = k === 0 ? Math.min(1, s.progress / d.buildDays) : 0;
        return `<div class="qitem ${late ? 'late' : ''}"><span class="qname">${esc(d.name)} <span class="muted">→ ${esc(facilityDef(o.facilityId).name)}</span></span><span class="qwhen">${late ? '⚠ ' : ''}${formatDate(dateOf(eta)).replace(/, Y\d+/, '')} <button class="btn small" data-act="cancel" data-shop="${i}" data-id="${o.uid}">✕</button></span>${k === 0 ? `<div class="progress"><div style="width:${prog * 100}%"></div></div>` : ''}</div>`;
      }).join('') || '<div class="qempty muted">Nothing queued</div>'}</div></div>`;
  });
  const sp = shopPrice(g);
  if (sp !== null) html += `<button class="btn small" data-act="buyshop" ${g.gold < sp ? 'disabled' : ''}>Open another shop (${sp} gold): builds in parallel</button>`;
  html += `<h3>Order for ${esc(facilityDef(fid).name)}</h3><div class="muted">Production speed here ${pct(rate - 1)}. Orders go to the shop that will finish first. ⚠ marks an order that lands after the 15th.</div>`;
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
      html += `<h3>From plans (${known} of ${plans.length} found)</h3>${known ? '' : '<div class="muted">Enemies sometimes carry plans for buildings nobody else can make. Strong ones carry them more often, bosses very often.</div>'}`;
    }
    const open = list.filter((m) => machineUnlocked(g, m.id));
    const locked = list.filter((m) => !machineUnlocked(g, m.id));
    for (const d of open) {
      const price = orderPrice(g, d.id, fid);
      const arrive = Math.max(g.day, bestEnd + 1) + Math.ceil(d.buildDays / rate) - 1;
      const late = arrive > wd;
      html += `<div class="card click ${g.gold < price ? 'dim' : ''}" data-act="order" data-id="${d.id}" data-shop="${best}" data-tip="machine:${d.id}">
        ${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name ${d.plan ? `r-${d.plan}` : ''}">${esc(d.name)} ${d.placement === 'on' ? '<span class="tag">road</span>' : ''}</div><div class="stats">${esc(machineLine(d))}</div>${trickLine(d)}
        <div class="stats">${d.buildDays} days · ${late ? `<span class="bad">arrives after the wave</span>` : `arrives ${formatDate(dateOf(arrive)).replace(/, Y\d+/, '')}`}</div></div><div class="price">${price}g</div></div>`;
    }
    if (locked.length && open.length && !list[0].plan) {
      const next = locked.filter((m) => m.unlockMonth > mi).sort((a, b) => a.unlockMonth - b.unlockMonth)[0];
      if (next) html += `<div class="muted" style="margin:-2px 0 6px 8px">+${locked.length} more ${esc(list[0].name)} variant${locked.length > 1 ? 's' : ''}; next in ${MONTH_NAMES[next.unlockMonth % 12]} Y${Math.floor(next.unlockMonth / 12) + 1}</div>`;
    }
  }
  const lockedFams = [...families.values()].filter((l) => !l[0].plan && !l.some((m) => machineUnlocked(g, m.id)));
  if (lockedFams.length) html += `<div class="muted" style="margin-top:8px">Not yet available: ${lockedFams.map((l) => `${esc(l[0].name)} (${MONTH_NAMES[l[0].unlockMonth % 12]})`).join(', ')}.</div>`;
  return html;
}

function depotTab(g: Game): string {
  const fid = store.view.facility;
  const fs = g.facilities[fid];
  if (!fs) return '';
  const waiting = fs.machines.filter((m) => !m.pos);
  const placed = fs.machines.filter((m) => m.pos);
  const picked = (m: Machine): boolean => (sel.send ? sel.send.has(m.uid) : store.view.selected === m.uid);
  let html = sendBar(g, fs) + `<h3>Waiting in the depot (${waiting.length})</h3>`;
  if (!waiting.length) html += `<div class="muted">Nothing waiting. Ordered machines appear here when they arrive.</div>`;
  for (const m of waiting) {
    const d = machineDef(m.defId);
    html += `<div class="card click ${picked(m) ? 'sel' : ''}" data-act="${sel.send ? 'picksend' : 'select'}" data-id="${m.uid}">${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name">${esc(d.name)}</div><div class="stats">${esc(machineLine(d))}</div>${trickLine(d)}</div>${sel.send ? '' : `<button class="btn small primary" data-act="place" data-id="${m.uid}">Place</button>`}</div>`;
  }
  const transit = g.transits.filter((t) => t.to === fid);
  if (transit.length) html += `<div class="muted">${transit.length} machine(s) in transit, arriving ${transit.map((t) => formatDate(dateOf(t.arriveDay))).join(', ')}.</div>`;
  html += `<h3>On the map (${placed.length})</h3>`;
  for (const m of placed) {
    const d = machineDef(m.defId);
    const st = machineStats(m, g.facilities[fid], g.day);
    const items = SLOTS.filter((s) => m.items[s]).length;
    const isBar = d.behavior === 'barricade' || d.behavior === 'decoy';
    html += `<div class="card click ${picked(m) ? 'sel' : ''}" data-act="${sel.send ? 'picksend' : 'select'}" data-id="${m.uid}">${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name">${esc(d.name)}</div>
      <div class="stats">${isBar ? `${Math.round(m.hp)}/${st.hp} HP` : `${m.kills} kills`} · ${items}/${d.slots.length} items${st.rangeBonusTerrain ? ' · high ground' : ''}</div></div></div>`;
  }
  return html;
}

/** Sending several machines to another town at once. */
function sendBar(g: Game, fs: FacilityState): string {
  const others = ownedFacilities(g).filter((f) => f.id !== fs.id);
  if (!others.length || g.phase !== 'planning' || !fs.machines.length) { sel.send = null; return ''; }
  if (!sel.send) return `<button class="btn small" data-act="sendmode">Send machines to another town…</button>`;
  const to = others.find((f) => f.id === sel.sendTo) ?? others.find((f) => f.id === g.target) ?? others[0];
  sel.sendTo = to.id;
  const chosen = fs.machines.filter((m) => sel.send!.has(m.uid));
  const cost = chosen.reduce((a, m) => a + transferCost(m, fs, to), 0);
  const there = g.day + transferDays(fs, to) + 1;
  const late = there > nextWaveDay(g.day);
  return `<div class="sellbar sendbar"><span class="grow">Tap machines to pick them · ${chosen.length} picked</span>
    <button class="btn small" data-act="sendall">${chosen.length === fs.machines.length ? 'None' : 'All'}</button>
    <select id="sendTo" class="btn small">${others.map((f) => `<option value="${f.id}" ${f === to ? 'selected' : ''}>to ${esc(facilityDef(f.id).name)}${f.id === g.target ? ' ⚔' : ''}</option>`).join('')}</select>
    <button class="btn small primary" data-act="send" ${chosen.length && cost <= g.gold ? '' : 'disabled'}>Send ${chosen.length} (${cost}g)</button>
    <button class="btn small" data-act="sendmode">Done</button></div>
    <div class="${late ? 'bad' : 'muted'}">${late ? '⚠ They would come too late for the 15th.' : `There by ${formatDate(dateOf(there))}.`} A machine that comes back takes its old place again.</div>`;
}

/** The two places a settlement has for relics. */
function relicPlaces(g: Game, fs: FacilityState): string {
  if (!fs.relics.some((r) => r) && !g.inventory.some((i) => itemDef(i.defId).slot === 'town')) return ''; // none seen yet
  const picked = sel.item !== null ? g.inventory.find((i) => i.uid === sel.item) : undefined;
  const ready = picked && itemDef(picked.defId).slot === 'town' && g.phase === 'planning';
  const spare = g.inventory.filter((i) => itemDef(i.defId).slot === 'town').length;
  return `<h3>Relics of ${esc(facilityDef(fs.id).name)}</h3><div class="relics">${fs.relics.map((r, i) => r
    ? `<div class="row">${itemCell(r, false, 'takerelic', fs, g.day, 1, `data-place="${i}"`)}<div class="grow stats"><b class="r-${itemDef(r.defId).rarity}">${esc(itemDef(r.defId).name)}</b><br>${esc([itemStats(r.defId), itemDef(r.defId).special].filter(Boolean).join('. '))}</div></div>`
    : `<div class="row"><div class="item empty relic ${ready ? 'ready' : ''}" data-act="${ready ? 'setrelic' : 'showslot'}" data-v="town" data-place="${i}">${ready ? '+' : ''}</div><div class="grow stats">${ready ? 'Tap to set it up here' : spare ? `Empty: ${spare} relic${spare === 1 ? '' : 's'} in your items` : 'Empty'}</div></div>`).join('')}</div>`;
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
  html += `<h3>Items (${inv.length})</h3>`;
  if (!inv.length) return `${html}<div class="muted">No items yet. Enemies drop them; stronger enemies drop more often. Fit them to machines or sell them.</div>`;
  const counts = new Map<string, number>();
  for (const i of inv) counts.set(itemDef(i.defId).slot, (counts.get(itemDef(i.defId).slot) ?? 0) + 1);
  const chip = (id: ItemSlot | 'all', label: string, n: number) => `<button class="chip ${sel.slot === id ? 'on' : ''}" data-act="showslot" data-v="${id}">${id === 'all' ? label : `${id === 'town' ? '✦' : img(`slot_${id}`)}<span class="lbl">${label}</span>`} <span class="muted">${n}</span></button>`;
  html += `<div class="chips">${chip('all', 'All', inv.length)}${[...SLOTS, 'town' as const].map((s) => chip(s, s === 'town' ? 'Relics' : s[0].toUpperCase() + s.slice(1), counts.get(s) ?? 0)).join('')}</div>`;
  const order = (id: typeof sel.sort, label: string) => `<button class="chip ${sel.sort === id ? 'on' : ''}" data-act="sortitems" data-v="${id}">${label}</button>`;
  html += `<div class="chips">${order('value', 'Valuable first')}${order('new', 'Newest')}${target ? order('fit', `Best for ${esc(machineDef(target.defId).name)}`) : ''}${sel.many ? '' : '<button class="chip" data-act="pickmode">☑ Select</button>'}</div>`;
  const list = listed(g, fs, target);
  const shown = sel.slot === 'all' ? inv : inv.filter((i) => itemDef(i.defId).slot === sel.slot);
  if (sel.many) html += pickBar(shown);
  if (sel.item !== null && !sel.many) html += itemActions(g, fs, inv.find((i) => i.uid === sel.item)!, target);
  const picked = (uid: number) => (sel.many ? sel.many.has(uid) : uid === sel.item);
  html += `<div class="items-grid ${sel.many ? 'picking' : ''}">${list.slice(0, sel.shown).map(({ i, n }) => itemCell(i, picked(i.uid), 'selitem', fs, g.day, n)).join('')}</div>`;
  if (list.length > sel.shown) html += `<button class="btn more" data-act="moreitems">Show ${Math.min(PAGE, list.length - sel.shown)} more of ${list.length - sel.shown}</button>`;
  if (shown.length && !sel.many) html += `<button class="btn small danger" style="margin-top:8px" data-act="sellall">Sell all ${shown.length}${sel.slot === 'all' ? '' : ` ${sel.slot === 'town' ? 'relics' : `${sel.slot} items`}`} (${shown.reduce((a, i) => a + itemSellPrice(i.defId), 0)}g)</button>`;
  html += `<div class="muted" style="margin-top:8px">Items are shared by all your facilities. A coloured dot marks a biome affinity: glowing means stronger here, faded means weaker.</div>`;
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
    use = twice ? '<span class="muted">One of these already stands here.</span>'
      : free >= 0 ? `<button class="btn small primary" data-act="setrelic" data-place="${free}" ${planning ? '' : 'disabled'}>Set up in ${esc(facilityDef(fs.id).name)}</button>`
        : fs.relics.map((r, i) => `<button class="btn small" data-act="setrelic" data-place="${i}" ${planning ? '' : 'disabled'}>Swap for ${esc(itemDef(r!.defId).name)}</button>`).join('');
  } else if (target) {
    const fits = machineDef(target.defId).slots.includes(it.slot);
    const worn = target.items[it.slot];
    use = `<button class="btn small primary" data-act="equip" data-id="${inst.uid}" ${fits && planning ? '' : 'disabled'}>${worn && fits ? `Swap for ${esc(itemDef(worn.defId).name)}` : `Fit to ${esc(machineDef(target.defId).name)}`}${fits ? '' : ` (no ${it.slot} slot)`}</button>`;
  } else use = '<span class="muted">Select a machine on the map to fit it.</span>';
  return `<div class="detail">${itemDetail(inst.defId, fs, g.day)}<div class="row" style="margin-top:6px;flex-wrap:wrap">${use}
    <button class="btn small danger" data-act="sellitem" data-id="${inst.uid}">Sell ${itemSellPrice(inst.defId)}g</button></div></div>`;
}

/** What is picked and what to do with it, while picking several. Everything here is unassigned: fitted items live on their machines. */
function pickBar(inv: ItemInstance[]): string {
  const chosen = inv.filter((i) => sel.many!.has(i.uid));
  const gold = chosen.reduce((a, i) => a + itemSellPrice(i.defId), 0);
  const pick = (r: string, label: string) => (inv.some((i) => itemDef(i.defId).rarity === r) ? `<button class="btn small" data-act="pickrarity" data-v="${r}">${label}</button>` : '');
  return `<div class="sellbar"><span class="grow">Tap items to pick them · ${chosen.length} picked</span>${pick('common', 'Commons')}${pick('uncommon', '+ Uncommons')}
    <button class="btn small" data-act="pickall">${chosen.length === inv.length ? 'None' : 'All'}</button>
    <button class="btn small danger" data-act="sellpicked" ${chosen.length ? '' : 'disabled'}>Sell ${chosen.length} (${gold}g)</button>
    <button class="btn small" data-act="pickmode">Done</button></div>`;
}

function marketTab(g: Game): string {
  const fid = store.view.facility;
  const offer = g.itemShop.offer;
  let html = `<h3>Item market · ${MONTH_NAMES[dateOf(g.day).month]}</h3><div class="muted">Fifteen items, new stock every month. Buying costs 1.5× an item's value; selling pays 0.6×.${g.itemShopDiscount ? ` <b class="good">${Math.round(g.itemShopDiscount * 100)}% off this month.</b>` : ''}</div>`;
  if (sel.market !== null && offer[sel.market]) {
    const id = offer[sel.market]!;
    const p = itemBuyPrice(g, id);
    html += `<div class="detail">${itemDetail(id, g.facilities[fid], g.day)}<button class="btn small primary" style="margin-top:6px" data-act="buyitem" data-i="${sel.market}" ${g.gold < p ? 'disabled' : ''}>Buy for ${p}g</button></div>`;
  }
  html += offer.map((id, i) => id ? `<div class="card click" data-act="selmarket" data-i="${i}">${itemCell({ uid: i, defId: id }, i === sel.market, 'selmarket-x', g.facilities[fid], g.day)}<div class="grow"><div class="name r-${itemDef(id).rarity}">${esc(itemDef(id).name)}</div><div class="stats">${esc(itemDef(id).slot === 'town' ? `Relic. ${itemDef(id).special ?? itemStats(id)}` : itemStats(id))}</div></div><div class="price">${itemBuyPrice(g, id)}g</div></div>` : `<div class="card dim"><div class="muted">Sold</div></div>`).join('');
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

  let html = `<h3>The Greywater Reach</h3><div class="region">
    <img class="region-bg" src="assets/region_map.png" alt="Map of The Greywater Reach" draggable="false"/>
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
    <span><i class="lg-dot lg-owned"></i>Owned</span>
    <span><i class="lg-dot lg-avail"></i>Contract</span>
    <span><i class="lg-dot lg-boss">☠</i>Boss</span>
    <span><i class="lg-dot lg-fallen">✕</i>Fallen</span>
  </div>`;
  const f = facilityDef(sid);
  const fs = g.facilities[sid];
  const b = biomeDef(f.biome);
  const price = contractPrice(g, f.id);
  const ses = describeSeason(seasonEffects(f.id, g.day));
  html += `<div class="detail"><div class="name">${esc(f.name)} <span class="muted">· ${esc(b.name)} · ${f.tier}</span></div><p style="margin:4px 0">${esc(f.flavor)}</p>
    <div class="row" style="flex-wrap:wrap;gap:4px">${[...new Set(f.enemies)].map((e) => `<span class="enemy-chip">${img(`enemy_${e}`)}${esc(enemyDef(e).name)}</span>`).join('')}</div>
    <div class="muted">${f.bosses.length ? `Bosses: ${f.bosses.map((x) => `${enemyDef(x).name} (${enemyDef(x).season})`).join(', ')}` : 'No seasonal boss: elite waves in boss months.'} · Threat ×${f.difficulty}</div>
    <div class="muted">Season now: ${ses.length ? esc(ses.join(', ')) : 'no effect'}</div>
    ${fs.owned ? (fs.alive ? `<div class="good">Yours since ${formatDate(dateOf(fs.contractDay ?? 1))} · ${fs.wavesSurvived} waves held · ${fs.machines.length} machines</div><button class="btn small" data-act="fac" data-id="${f.id}">View</button>` : `<div class="bad">Fell on ${formatDate(dateOf(fs.lostDay ?? 1))}. The contract is gone for this run.</div>`)
      : `<button class="btn primary" data-act="contract" data-id="${f.id}" ${g.gold < price || g.phase !== 'planning' ? 'disabled' : ''}>Sign contract: ${price} gold</button><div class="muted">Its waves start on the next 15th, from wave 1. Contracts get dearer with every month and every town. With several towns the main force marches on one of them each month; the others only see a small raid with rich loot.</div>`}</div>`;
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
  if (st.damage > 0) lines.push(`Damage ${st.damage.toFixed(1)} × ${st.fireRate.toFixed(2)}/s`);
  if (st.range > 0 && !isBar) lines.push(`Range ${st.range.toFixed(1)}${st.rangeBonusTerrain ? ` (high ground ${pct(st.rangeBonusTerrain)})` : ''}`);
  if (st.crit > 0) lines.push(`Crit ${Math.round(st.crit * 100)}% ×${st.critMult}`);
  if (st.splash > 0) lines.push(`Splash ${st.splash.toFixed(1)}`);
  if (st.chain > 0) lines.push(`Chains ${st.chain}`);
  if (st.burn > 0) lines.push(`Burn ${st.burn.toFixed(1)}/s`);
  if (st.slow > 0) lines.push(`Slow ${Math.round(st.slow * 100)}%`);
  if (st.armorPiercing > 0) lines.push(`Armor-piercing ${Math.round(st.armorPiercing * 100)}%`);
  if (st.goldPerKill > 0) lines.push(`Gold per kill ${pct(st.goldPerKill)}`);
  if (st.dropChance > 0) lines.push(`Drop chance ${pct(st.dropChance)}`);
  if (st.productionSpeed > 0) lines.push(`Production ${pct(st.productionSpeed)}`);
  const fits = g.phase === 'planning' ? bestFits(m, g.facilities[fid], g.day, g.inventory).length : 0;
  const others = ownedFacilities(g).filter((f) => f.id !== fid);
  const selInv = sel.item !== null ? g.inventory.find((i) => i.uid === sel.item) : null;
  return `<div class="inspector ${store.view.tab === 'items' ? 'brief' : ''}"><div class="row">${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name">${esc(d.name)}</div><div class="muted flavor">${esc(d.flavor)}</div>${trickLine(d)}</div>${fits ? `<button class="btn small primary" data-act="fitbest" data-id="${m.uid}">Fit best items (${fits})</button>` : ''}<button class="btn small" data-act="deselect">✕</button></div>
    <div class="stats" style="font-size:12px">HP ${hp}/${st.hp} · armor ${Math.round(st.armor * 100)}% · ${m.kills} kills · ${m.wavesFought} waves<br>${lines.join(' · ')}</div>
    <div class="slotrow">${d.slots.map((s: Slot) => {
      const it = m.items[s];
      return `<div class="slotbox">${it ? itemCell(it, false, 'unequip', g.facilities[fid], g.day, 1, `data-slot="${s}"`) : `<div class="item empty" ${selInv && itemDef(selInv.defId).slot === s ? 'style="outline:2px dashed var(--ochre)" data-act="equip" data-id="' + selInv.uid + '"' : `data-act="showslot" data-v="${s}"`}>${img(`slot_${s}`, 'slot')}</div>`}${s}</div>`;
    }).join('')}</div>
    <div class="muted flavor">${g.phase === 'planning' ? 'Tap a fitted item to take it off, or an empty slot to see what fits.' : 'Items can be changed between waves.'}</div>
    ${g.phase === 'planning' ? `<div class="row orders" style="flex-wrap:wrap;margin-top:6px">
      ${m.pos ? `<button class="btn small" data-act="move" data-id="${m.uid}">Move</button>` : `<button class="btn small primary" data-act="place" data-id="${m.uid}">Place</button>`}
      <button class="btn small danger" data-act="sellmachine" data-id="${m.uid}">Sell</button>
      ${others.length ? `<select id="xferTo" class="btn small">${others.map((f) => `<option value="${f.id}">${esc(facilityDef(f.id).name)} (${transferCost(m, g.facilities[fid], f)}g, ${transferDays(g.facilities[fid], f)} day${transferDays(g.facilities[fid], f) === 1 ? '' : 's'})</option>`).join('')}</select><button class="btn small" data-act="transfer" data-id="${m.uid}">Transfer</button>` : ''}
    </div>` : ''}</div>`;
}

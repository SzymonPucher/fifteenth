// DOM user interface: HUD, facility tabs, side panels, machine inspector, dialogs and the title screen.
import { dateOf, dayIndexOf, formatDate, MONTH_NAMES, monthIndex, seasonOf, WAVE_DAY } from '../core/calendar';
import { biomeDef, content, enemyDef, eventDef, facilityDef, itemDef, machineDef } from '../core/content';
import {
  contractPrice, itemBuyPrice, itemSellPrice, machineUnlocked, orderETAs, orderPrice, ownedFacilities, productionRate, score, shopPrice, transferCost,
  type Game,
} from '../core/game';
import { eventText } from '../core/events';
import { describeSeason, seasonEffects } from '../core/season';
import { itemMultiplier, machineStats } from '../core/stats';
import { SLOTS, type ItemInstance, type Machine, type MachineDef, type Slot, type StatKey } from '../core/types';
import { introducedTypes } from '../core/waves';
import { assetUrl } from '../render/assets';
import { store } from './store';

const $ = (id: string) => document.getElementById(id)!;
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
const pct = (v: number) => `${v >= 0 ? '+' : ''}${Math.round(v * 100)}%`;
const img = (key: string, cls = '') => `<img class="${cls}" src="${assetUrl(key)}" alt="" draggable="false"/>`;

const STAT_NAMES: Record<StatKey, string> = {
  damage: 'Damage', fireRate: 'Fire rate', range: 'Range', armorPiercing: 'Armor-piercing', critChance: 'Critical chance', splashRadius: 'Splash radius',
  burnDamage: 'Burn damage', chainTargets: 'Chain targets', machineHp: 'Machine HP', armor: 'Armor', slow: 'Slow', goldPerKill: 'Gold per kill',
  dropChance: 'Drop chance', productionSpeed: 'Production speed',
};
const BIOME_COLORS: Record<string, string> = { frostmarch: '#9fc4c9', ashlands: '#c9803f', drowned: '#6c9a92', deepwood: '#8aa05a', clockwork: '#c4a464', gloam: '#9c86b8' };

let selectedItem: number | null = null; // inventory uid
let selectedMarket: number | null = null;
let selectedSite: string | null = null;
let lastPanelRender = 0;
let renderQueued = false;

// ---------- Entry ----------

export function mountUI(): void {
  store.subscribe(queueRender);
  document.addEventListener('click', onClick);
  document.addEventListener('keydown', onKey);
  document.addEventListener('mousemove', onTipMove);
  renderAll();
}

function queueRender(): void {
  if (renderQueued) return;
  renderQueued = true;
  requestAnimationFrame(() => {
    renderQueued = false;
    renderAll();
  });
}

function renderAll(): void {
  const g = store.game;
  if (!g) {
    renderTitle();
    return;
  }
  document.querySelector('.title')?.remove();
  renderHud(g);
  renderFacTabs(g);
  renderStageHud(g);
  const now = performance.now();
  if (g.phase !== 'battle' || now - lastPanelRender > 250) {
    lastPanelRender = now;
    renderPanel(g);
  }
  renderModal(g);
  renderToast();
}

// ---------- Title ----------

function renderTitle(): void {
  if (document.querySelector('.title')) return;
  const hs = store.highScore();
  const starts = content.facilities.filter((f) => f.tier === 'starting');
  const el = document.createElement('div');
  el.className = 'title';
  el.innerHTML = `<div class="title-inner">
    <h1>FIFTEENTH</h1>
    <div class="tagline">They come on the fifteenth of every month. You are the contractor who makes sure the facilities are still standing on the sixteenth.</div>
    ${hs ? `<div class="detail">Best run: <b>${hs.months} months</b> survived, ${hs.waves} waves, starting at ${esc(facilityDef(hs.facility).name)} (${hs.date}).</div>` : ''}
    <h3>Choose your first contract</h3>
    <div class="starts">${starts.map((f) => {
      const b = biomeDef(f.biome);
      const enemies = [...new Set([...introducedTypes(f.id, 6)])].slice(0, 6);
      return `<button class="start" data-act="start" data-id="${f.id}">
        <h3>${esc(f.name)}</h3>
        <div class="muted">${esc(b.name)} · ${esc(b.position)}</div>
        <p style="font-size:13px">${esc(f.flavor)}</p>
        <div class="row" style="flex-wrap:wrap;gap:4px">${enemies.map((e) => `<span class="enemy-chip">${img(`enemy_${e}`)}${esc(enemyDef(e).name)}</span>`).join('')}</div>
        <p class="muted">${f.bosses.length ? `Seasonal boss: ${esc(f.bosses.map((x) => enemyDef(x).name).join(', '))}` : 'No seasonal boss here; its boss months bring elite waves instead.'}<br>${esc(b.flavor)}</p>
      </button>`;
    }).join('')}</div>
    <div class="row" style="margin-top:12px"><span class="muted">Seed</span><input id="seed" value="${Math.floor(Math.random() * 1e6)}" style="width:110px;background:var(--s800);color:var(--paper);border:1px solid var(--ink);border-radius:6px;padding:6px"/></div>
    <div class="how">
      <b>How it plays.</b> The run starts on January 1st. Every 15th, a wave walks the road at each facility you defend. If a single enemy reaches the base, that facility falls, with every machine and item in it.<br>
      <b>Between waves</b> you order machines from your shops. Each shop builds one machine at a time, so an order only helps if it lands before the 15th. Time moves only when you say so.<br>
      <b>There is no income.</b> Enemies drop items. Equip them on machines for power, or sell them for gold to buy more machines, shops and contracts.<br>
      <b>Contracts</b> add facilities: more waves, more drops, more risk. The score is the number of months you survive.<br>
      <b>Keys:</b> Space next delivery / pause · Enter skip to the 15th · N one day · P place next machine · Q/E switch facility · 1-4 battle speed · Esc cancel · Del sell machine.
    </div>
  </div>`;
  document.body.appendChild(el);
}

// ---------- HUD ----------

function renderHud(g: Game): void {
  const date = dateOf(g.day);
  const season = seasonOf(date.month);
  const wave = waveDay(g);
  const daysTo = wave - g.day;
  const sc = score(g);
  const battle = g.phase === 'battle';
  const v = store.view;
  const speedBtn = (s: number, l: string, k: string) => `<button class="btn small ${v.speed === s ? 'active' : ''}" data-act="speed" data-v="${s}">${l}<span class="kbd">${k}</span></button>`;
  $('hud').innerHTML = `
    <div class="hud-block">${img(`icon_${season}`)}<div><div class="hud-date">${formatDate(date)}</div><div class="hud-sub">${season[0].toUpperCase() + season.slice(1)} · ${battle ? 'WAVE IN PROGRESS' : daysTo === 0 ? 'Wave today' : `Wave in ${daysTo} day${daysTo === 1 ? '' : 's'}`}</div></div></div>
    <div class="hud-block">${img('icon_gold')}<span class="hud-gold">${Math.floor(g.gold)}</span></div>
    <div class="hud-block" title="Score: months survived"><span class="hud-sub">Score</span><b>${sc.months}</b><span class="hud-sub">months · ${sc.waves} waves</span></div>
    <div class="hud-spacer"></div>
    ${g.phase === 'gameover' ? `<button class="btn primary" data-act="newrun">New run</button>` : battle ? `
      ${speedBtn(0, '❚❚', '0')}${speedBtn(1, '1×', '1')}${speedBtn(2, '2×', '2')}${speedBtn(4, '4×', '3')}${speedBtn(8, '8×', '4')}
      <button class="btn small" data-act="skip">Skip ⏭</button>` : `
      <button class="btn small" data-act="day">+1 day<span class="kbd">N</span></button>
      <button class="btn small" data-act="delivery" ${g.shops.some((s) => s.queue.length) ? '' : 'disabled'}>Next delivery<span class="kbd">␣</span></button>
      <button class="btn primary small" data-act="towave">To the 15th ⚔<span class="kbd">↵</span></button>`}
    <button class="btn small" data-act="menu" title="Menu">☰</button>`;
}

function waveDay(g: Game): number {
  const d = dateOf(g.day);
  if (d.day <= WAVE_DAY) return dayIndexOf({ ...d, day: WAVE_DAY });
  const nm = d.month === 11 ? { year: d.year + 1, month: 0 } : { year: d.year, month: d.month + 1 };
  return dayIndexOf({ ...nm, day: WAVE_DAY });
}

function renderFacTabs(g: Game): void {
  const list = Object.values(g.facilities).filter((f) => f.owned);
  $('factabs').innerHTML = list.map((fs) => {
    const bt = g.battles[fs.id];
    const left = bt ? bt.enemies.filter((e) => e.alive).length + bt.spawns.length : 0;
    const waiting = fs.machines.filter((m) => !m.pos).length;
    return `<button class="ftab ${store.view.facility === fs.id ? 'on' : ''}" data-act="fac" data-id="${fs.id}" ${fs.alive ? '' : 'disabled style="opacity:.4;text-decoration:line-through"'}>
      <span class="dot ${bt && !bt.done ? 'war' : ''}" style="${fs.alive ? '' : 'background:#555'}"></span>${esc(facilityDef(fs.id).name)}
      ${bt && !bt.done ? `<span class="hud-sub">${left} left</span>` : ''}${waiting ? `<span class="tag warn">${waiting} to place</span>` : ''}</button>`;
  }).join('') + `<button class="ftab" data-act="tab" data-v="contracts">+ Contract</button>`;
}

function renderStageHud(g: Game): void {
  const fid = store.view.facility;
  const bt = g.battles[fid];
  let html = '';
  if (bt) {
    const alive = bt.enemies.filter((e) => e.alive);
    const counts = new Map<string, number>();
    for (const e of alive) counts.set(e.defId, (counts.get(e.defId) ?? 0) + 1);
    for (const s of bt.spawns) counts.set(s.defId, (counts.get(s.defId) ?? 0) + 1);
    const boss = bt.enemies.find((e) => e.boss && e.alive);
    html += `<div class="wavebar"><span class="lbl">${bt.done ? 'Wave over' : `Wave: ${alive.length + bt.spawns.length} remaining · ${bt.kills} killed · ${bt.drops.length} drops`}</span>
      ${[...counts].map(([id, n]) => `<span class="enemy-chip">${img(`enemy_${id}`)}${n}</span>`).join('')}
      ${boss ? `<span class="tag warn">${esc(enemyDef(boss.defId).name)} ${Math.ceil((boss.hp / boss.maxHp) * 100)}% · phase ${boss.phase + 1}${boss.bellHp > 0 ? ' · bell intact' : ''}</span>` : ''}</div>`;
    const h = store.view.hover;
    if (h?.kind === 'enemy') {
      const e = bt.enemies.find((x) => x.id === h.id && x.alive);
      if (e) {
        const d = enemyDef(e.defId);
        html += `<div class="hoverbox"><b>${esc(d.name)}</b> · ${Math.ceil(e.hp)}/${e.maxHp} HP · armor ${Math.round(e.armor * 100)}% · speed ${e.speed.toFixed(1)}${d.flying ? ' · flying' : ''}<br><span class="muted">${esc(d.flavor)}</span></div>`;
      }
    }
  } else if (g.phase === 'planning') {
    const plan = g.nextWaves[fid];
    if (plan) {
      const counts = new Map<string, number>();
      for (const grp of plan.groups) counts.set(grp.defId, (counts.get(grp.defId) ?? 0) + grp.count);
      const wd = waveDay(g);
      const se = describeSeason(seasonEffects(fid, wd));
      html += `<div class="wavebar"><span class="lbl">Scouts report for ${MONTH_NAMES[dateOf(wd).month]} 15th${plan.boss ? ': <b class="bad">BOSS</b>' : plan.elite ? ': <b class="bad">elite wave</b>' : ''}</span>
        ${[...counts].map(([id, n]) => `<span class="enemy-chip" data-tip="enemy:${id}">${img(`enemy_${id}`)}${n}</span>`).join('')}
        ${se.length ? `<span class="muted">${esc(se.join(' · '))}</span>` : ''}</div>`;
    }
    const fs = g.facilities[fid];
    const waiting = fs?.machines.filter((m) => !m.pos) ?? [];
    if (waiting.length && !store.view.placing) html += `<button class="btn primary" data-act="placenext">Place ${esc(machineDef(waiting[0].defId).name)} (${waiting.length} waiting)<span class="kbd">P</span></button>`;
    if (store.view.placing) html += `<div class="hoverbox">Tap the map to place. Machines must reach the road with their range; barricades go on the road. <button class="btn small" data-act="cancelplace">Cancel</button></div>`;
  }
  $('stagehud').innerHTML = html;
}

// ---------- Panel ----------

function renderPanel(g: Game): void {
  const v = store.view;
  const fs = g.facilities[v.facility];
  const waiting = fs?.machines.filter((m) => !m.pos).length ?? 0;
  const tab = (id: typeof v.tab, label: string, badge?: number) => `<button class="${v.tab === id ? 'on' : ''}" data-act="tab" data-v="${id}">${label}${badge ? `<span class="badge">${badge}</span>` : ''}</button>`;
  let body = '';
  switch (v.tab) {
    case 'build': body = buildTab(g); break;
    case 'depot': body = depotTab(g); break;
    case 'items': body = itemsTab(g); break;
    case 'market': body = marketTab(g); break;
    case 'contracts': body = contractsTab(g); break;
    case 'log': body = `<div class="loglist">${g.log.slice().reverse().slice(0, 120).map((l) => `<div class="${l.tone === 'good' ? 'good' : l.tone === 'bad' ? 'bad' : ''}"><span class="muted">${formatDate(dateOf(l.day))}</span> ${esc(l.text)}</div>`).join('')}</div>`; break;
  }
  const scroll = document.querySelector('#panel .pbody')?.scrollTop ?? 0;
  $('panel').innerHTML = `<div class="tabs">${tab('build', 'Build')}${tab('depot', 'Machines', waiting)}${tab('items', 'Items', g.inventory.length)}${tab('market', 'Market')}${tab('contracts', 'Map')}${tab('log', 'Log')}</div>
    <div class="pbody">${body}</div>${inspector(g)}`;
  const pb = document.querySelector('#panel .pbody');
  if (pb) pb.scrollTop = scroll;
}

function machineLine(d: MachineDef): string {
  const parts: string[] = [];
  if (d.behavior === 'barricade') parts.push(`${d.hp} HP wall${d.thorns ? `, ${d.thorns} thorns` : ''}${d.params?.siegeSlow ? ', slows attackers' : ''}`);
  else if (d.damage > 0) parts.push(`${d.damage} dmg × ${d.fireRate}/s`);
  if (d.range && d.behavior !== 'barricade') parts.push(`range ${d.range}`);
  if (d.splash) parts.push(`splash ${d.splash}`);
  if (d.chain) parts.push(`chains ${d.chain}`);
  if (d.slow) parts.push(`slow ${Math.round(d.slow * 100)}%`);
  if (d.burn) parts.push(`burn ${d.burn}/s`);
  if (d.crit) parts.push(`crit ${Math.round(d.crit * 100)}%`);
  parts.push(d.targets === 'air' ? 'air only' : d.targets === 'ground' ? 'ground only' : 'ground & air');
  return parts.join(' · ');
}

function buildTab(g: Game): string {
  const fid = store.view.facility;
  const wd = waveDay(g);
  let html = '';
  const rate = productionRate(g, fid);
  html += `<h3>Shops</h3>`;
  g.shops.forEach((s, i) => {
    const etas = orderETAs(g, i);
    const closed = s.closedUntil > g.day;
    html += `<div class="card" style="display:block"><div class="row"><b class="grow">${esc(s.name)}</b>${closed ? `<span class="tag warn">shut until ${formatDate(dateOf(s.closedUntil))}</span>` : ''}<span class="muted">${s.queue.length ? `${s.queue.length} queued` : 'idle'}</span></div>
      <div class="queue">${s.queue.map((o, k) => {
        const eta = etas.find((e) => e.uid === o.uid)?.day ?? g.day;
        const late = eta > wd;
        const d = machineDef(o.defId);
        const prog = k === 0 ? Math.min(1, s.progress / d.buildDays) : 0;
        return `<div class="qitem ${late ? 'late' : ''}"><span>${esc(d.name)} <span class="muted">→ ${esc(facilityDef(o.facilityId).name)}</span></span><span>${late ? '⚠ ' : ''}${formatDate(dateOf(eta)).replace(/, Y\d+/, '')} <button class="btn small" data-act="cancel" data-shop="${i}" data-id="${o.uid}">✕</button></span></div>${k === 0 ? `<div class="progress"><div style="width:${prog * 100}%"></div></div>` : ''}`;
      }).join('')}</div></div>`;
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
  for (const [, list] of families) {
    const open = list.filter((m) => machineUnlocked(g, m.id));
    const locked = list.filter((m) => !machineUnlocked(g, m.id));
    for (const d of open) {
      const price = orderPrice(g, d.id, fid);
      const arrive = Math.max(g.day, bestEnd + 1) + Math.ceil(d.buildDays / rate) - 1;
      const late = arrive > wd;
      html += `<div class="card click ${g.gold < price ? 'dim' : ''}" data-act="order" data-id="${d.id}" data-shop="${best}" data-tip="machine:${d.id}">
        ${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name">${esc(d.name)} ${d.placement === 'on' ? '<span class="tag">road</span>' : ''}</div><div class="stats">${esc(machineLine(d))}</div>
        <div class="stats">${d.buildDays} days · ${late ? `<span class="bad">arrives after the wave</span>` : `arrives ${formatDate(dateOf(arrive)).replace(/, Y\d+/, '')}`}</div></div><div class="price">${price}g</div></div>`;
    }
    if (locked.length && open.length) {
      const next = locked.filter((m) => m.unlockMonth > mi).sort((a, b) => a.unlockMonth - b.unlockMonth)[0];
      if (next) html += `<div class="muted" style="margin:-2px 0 6px 8px">+${locked.length} more ${esc(list[0].name)} variant${locked.length > 1 ? 's' : ''}; next in ${MONTH_NAMES[next.unlockMonth % 12]} Y${Math.floor(next.unlockMonth / 12) + 1}</div>`;
    }
  }
  const lockedFams = [...families.values()].filter((l) => !l.some((m) => machineUnlocked(g, m.id)));
  if (lockedFams.length) html += `<div class="muted" style="margin-top:8px">Not yet available: ${lockedFams.map((l) => `${esc(l[0].name)} (${MONTH_NAMES[l[0].unlockMonth % 12]})`).join(', ')}.</div>`;
  return html;
}

function depotTab(g: Game): string {
  const fid = store.view.facility;
  const fs = g.facilities[fid];
  if (!fs) return '';
  const waiting = fs.machines.filter((m) => !m.pos);
  const placed = fs.machines.filter((m) => m.pos);
  let html = `<h3>Waiting in the depot (${waiting.length})</h3>`;
  if (!waiting.length) html += `<div class="muted">Nothing waiting. Ordered machines appear here when they arrive.</div>`;
  for (const m of waiting) {
    const d = machineDef(m.defId);
    html += `<div class="card click" data-act="place" data-id="${m.uid}">${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name">${esc(d.name)}</div><div class="stats">${esc(machineLine(d))}</div></div><button class="btn small primary">Place</button></div>`;
  }
  const transit = g.transits.filter((t) => t.to === fid);
  if (transit.length) html += `<div class="muted">${transit.length} machine(s) in transit, arriving ${transit.map((t) => formatDate(dateOf(t.arriveDay))).join(', ')}.</div>`;
  html += `<h3>On the map (${placed.length})</h3>`;
  for (const m of placed) {
    const d = machineDef(m.defId);
    const st = machineStats(m, fid, g.day);
    const items = SLOTS.filter((s) => m.items[s]).length;
    const isBar = d.behavior === 'barricade' || d.behavior === 'decoy';
    html += `<div class="card click ${store.view.selected === m.uid ? 'sel' : ''}" data-act="select" data-id="${m.uid}">${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name">${esc(d.name)}</div>
      <div class="stats">${isBar ? `${Math.round(m.hp)}/${st.hp} HP` : `${m.kills} kills`} · ${items}/${d.slots.length} items${st.rangeBonusTerrain ? ' · high ground' : ''}</div></div></div>`;
  }
  return html;
}

function itemCell(inst: ItemInstance | { uid: number; defId: string }, sel: boolean, act: string, facility?: string, day?: number): string {
  const it = itemDef(inst.defId);
  const mult = facility && day ? itemMultiplier(it, facility, day) : 1;
  const affColor = it.affinity ? BIOME_COLORS[it.affinity] : '';
  return `<div class="item ${sel ? 'sel' : ''}" data-act="${act}" data-id="${inst.uid}" data-tip="item:${it.id}">${img(`slot_${it.slot}`, 'slot')}${img(`frame_${it.rarity}`, 'frame')}${affColor ? `<span class="aff" style="background:${affColor};${mult > 1 ? 'box-shadow:0 0 6px ' + affColor : mult < 1 ? 'opacity:.4' : ''}"></span>` : ''}</div>`;
}

export function itemDetail(defId: string, facility?: string, day?: number): string {
  const it = itemDef(defId);
  const mult = facility && day ? itemMultiplier(it, facility, day) : 1;
  const stats = Object.entries(it.stats).map(([k, v]) => `${STAT_NAMES[k as StatKey]} ${k === 'chainTargets' ? `+${v}` : pct(v * (mult || 1))}`).join(', ');
  return `<div class="name r-${it.rarity}">${esc(it.name)}</div><div class="muted">${it.rarity} ${it.slot}${it.affinity ? ` · ${biomeDef(it.affinity).name} affinity${mult !== 1 ? ` (${pct(mult - 1)} here)` : ''}` : ''}</div>
    <div>${esc(stats)}</div>${it.special ? `<div class="muted" style="font-style:italic">${esc(it.special)}${it.effect ? '' : ' (flavor)'}</div>` : ''}<div class="muted">Sells for ${itemSellPrice(defId)}g · base value ${it.baseValue}g</div>`;
}

function itemsTab(g: Game): string {
  const fid = store.view.facility;
  const inv = g.inventory.slice().sort((a, b) => itemDef(b.defId).baseValue - itemDef(a.defId).baseValue);
  let html = `<h3>Inventory (${inv.length})</h3><div class="muted">Equip items on a selected machine for their bonus, or sell them for gold. Items are shared across all facilities. The colored dot marks a biome affinity: glowing = stronger here.</div>`;
  if (selectedItem !== null && !inv.some((i) => i.uid === selectedItem)) selectedItem = null;
  if (selectedItem !== null) {
    const inst = inv.find((i) => i.uid === selectedItem)!;
    const sel = store.view.selected ? g.facilities[fid]?.machines.find((m) => m.uid === store.view.selected) : null;
    const it = itemDef(inst.defId);
    const fits = sel && machineDef(sel.defId).slots.includes(it.slot);
    html += `<div class="detail">${itemDetail(inst.defId, fid, g.day)}<div class="row" style="margin-top:6px;flex-wrap:wrap">
      ${sel ? `<button class="btn small primary" data-act="equip" data-id="${inst.uid}" ${fits && g.phase === 'planning' ? '' : 'disabled'}>Equip on ${esc(machineDef(sel.defId).name)}${fits ? '' : ` (no ${it.slot} slot)`}</button>` : `<span class="muted">Select a machine on the map to equip.</span>`}
      <button class="btn small danger" data-act="sellitem" data-id="${inst.uid}">Sell ${itemSellPrice(inst.defId)}g</button></div></div>`;
  }
  if (!inv.length) html += `<div class="muted" style="margin-top:8px">No items yet. Enemies drop them; stronger enemies drop more often.</div>`;
  html += `<div class="items-grid">${inv.map((i) => itemCell(i, i.uid === selectedItem, 'selitem', fid, g.day)).join('')}</div>`;
  if (inv.length) {
    const commons = inv.filter((i) => itemDef(i.defId).rarity === 'common');
    if (commons.length > 1) html += `<button class="btn small" style="margin-top:8px" data-act="sellcommons">Sell all ${commons.length} commons (${commons.reduce((a, i) => a + itemSellPrice(i.defId), 0)}g)</button>`;
  }
  return html;
}

function marketTab(g: Game): string {
  const fid = store.view.facility;
  const offer = g.itemShop.offer;
  let html = `<h3>Item market · ${MONTH_NAMES[dateOf(g.day).month]}</h3><div class="muted">Fifteen items, new stock every month. Buying costs 1.5× an item's value; selling pays 0.6×.${g.itemShopDiscount ? ` <b class="good">${Math.round(g.itemShopDiscount * 100)}% off this month.</b>` : ''}</div>`;
  if (selectedMarket !== null && offer[selectedMarket]) {
    const id = offer[selectedMarket]!;
    const p = itemBuyPrice(g, id);
    html += `<div class="detail">${itemDetail(id, fid, g.day)}<button class="btn small primary" style="margin-top:6px" data-act="buyitem" data-i="${selectedMarket}" ${g.gold < p ? 'disabled' : ''}>Buy for ${p}g</button></div>`;
  }
  html += offer.map((id, i) => id ? `<div class="card click" data-act="selmarket" data-i="${i}">${itemCell({ uid: i, defId: id }, i === selectedMarket, 'selmarket-x', fid, g.day)}<div class="grow"><div class="name r-${itemDef(id).rarity}">${esc(itemDef(id).name)}</div><div class="stats">${esc(Object.entries(itemDef(id).stats).map(([k, v]) => `${STAT_NAMES[k as StatKey]} ${k === 'chainTargets' ? `+${v}` : pct(v)}`).join(', '))}</div></div><div class="price">${itemBuyPrice(g, id)}g</div></div>` : `<div class="card dim"><div class="muted">Sold</div></div>`).join('');
  return html;
}

function contractsTab(g: Game): string {
  let html = `<h3>The Greywater Reach</h3><div class="region">`;
  const biomePos: Record<string, [number, number]> = { frostmarch: [0.4, 0.05], ashlands: [0.88, 0.55], drowned: [0.08, 0.64], deepwood: [0.5, 0.95], clockwork: [0.5, 0.38], gloam: [0.8, 0.05] };
  for (const [b, [x, y]] of Object.entries(biomePos)) html += `<div class="biome" style="left:${x * 100}%;top:${y * 100}%">${esc(biomeDef(b as never).name)}</div>`;
  for (const f of content.facilities) {
    const fs = g.facilities[f.id];
    const col = !fs.owned ? '#555' : fs.alive ? BIOME_COLORS[f.biome] : '#2a2a2a';
    html += `<div class="site ${selectedSite === f.id ? 'sel' : ''}" data-act="site" data-id="${f.id}" style="left:${f.mapPos[0] * 100}%;top:${f.mapPos[1] * 100}%"><div class="pin" style="background:${col}"></div>${esc(f.name)}${fs.owned && !fs.alive ? ' ✝' : ''}</div>`;
  }
  html += `</div>`;
  const sid = selectedSite ?? store.view.facility;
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
      : `<button class="btn primary" data-act="contract" data-id="${f.id}" ${g.gold < price || g.phase !== 'planning' ? 'disabled' : ''}>Sign contract: ${price} gold</button><div class="muted">Its waves start on the next 15th. More facilities mean more drops, and more ways to lose.</div>`}</div>`;
  return html;
}

function inspector(g: Game): string {
  const fid = store.view.facility;
  const m = store.view.selected ? g.facilities[fid]?.machines.find((x) => x.uid === store.view.selected) : null;
  if (!m) return '';
  const d = machineDef(m.defId);
  const st = machineStats(m, fid, g.day);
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
  const others = ownedFacilities(g).filter((f) => f.id !== fid);
  const selInv = selectedItem !== null ? g.inventory.find((i) => i.uid === selectedItem) : null;
  return `<div class="inspector"><div class="row">${img(`machine_${d.id}`, 'thumb')}<div class="grow"><div class="name">${esc(d.name)}</div><div class="muted">${esc(d.flavor)}</div></div><button class="btn small" data-act="deselect">✕</button></div>
    <div class="stats" style="font-size:12px">HP ${hp}/${st.hp} · armor ${Math.round(st.armor * 100)}% · ${m.kills} kills · ${m.wavesFought} waves<br>${lines.join(' · ')}</div>
    <div class="slotrow">${d.slots.map((s: Slot) => {
      const it = m.items[s];
      return `<div class="slotbox">${it ? itemCell(it, false, 'unequip', fid, g.day).replace('data-act="unequip"', `data-act="unequip" data-slot="${s}"`) : `<div class="item empty" ${selInv && itemDef(selInv.defId).slot === s ? 'style="outline:2px dashed var(--ochre)" data-act="equip" data-id="' + selInv.uid + '"' : ''}>${img(`slot_${s}`, 'slot')}</div>`}${s}</div>`;
    }).join('')}</div>
    <div class="muted">${g.phase === 'planning' ? 'Tap an equipped item to take it off. Pick an item in the Items tab, then tap a slot to equip.' : 'Items can be changed between waves.'}</div>
    ${g.phase === 'planning' ? `<div class="row" style="flex-wrap:wrap;margin-top:6px">
      <button class="btn small" data-act="move" data-id="${m.uid}">Move</button>
      <button class="btn small danger" data-act="sellmachine" data-id="${m.uid}">Sell</button>
      ${others.length ? `<select id="xferTo" class="btn small">${others.map((f) => `<option value="${f.id}">${esc(facilityDef(f.id).name)}</option>`).join('')}</select><button class="btn small" data-act="transfer" data-id="${m.uid}">Transfer (${transferCost(m)}g, 4 days)</button>` : ''}
    </div>` : ''}</div>`;
}

// ---------- Dialogs ----------

function renderModal(g: Game): void {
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
function renderToast(): void {
  const t = store.view.toast;
  const el = $('toast');
  if (!t) { el.innerHTML = ''; return; }
  el.innerHTML = `<div class="${t.tone === 'bad' ? 'bad' : t.tone === 'good' ? 'good' : ''}">${esc(t.text)}</div>`;
  clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => { store.view.toast = null; el.innerHTML = ''; }, 2200);
}

// ---------- Tooltips ----------

function onTipMove(ev: MouseEvent): void {
  const tip = $('tip');
  const t = (ev.target as HTMLElement).closest('[data-tip]') as HTMLElement | null;
  if (!t || !store.game) { tip.style.display = 'none'; return; }
  const [kind, id] = t.dataset.tip!.split(':');
  let html = '';
  if (kind === 'item') html = itemDetail(id, store.view.facility, store.game.day);
  else if (kind === 'enemy') { const d = enemyDef(id); html = `<b>${esc(d.name)}</b><br>${d.hp} HP · speed ${d.speed} · armor ${Math.round(d.armor * 100)}%${d.flying ? ' · flying' : ''}<br><span class="muted">${esc(d.flavor)}</span>`; }
  else if (kind === 'machine') { const d = machineDef(id); html = `<b>${esc(d.name)}</b><br>${esc(machineLine(d))}<br>Footprint ${d.footprint.w}×${d.footprint.h} · ${d.hp} HP<br><span class="muted">${esc(d.flavor)}</span>`; }
  tip.innerHTML = `<div class="hoverbox">${html}</div>`;
  tip.style.display = 'block';
  const x = Math.min(window.innerWidth - 310, ev.clientX + 14);
  const y = Math.min(window.innerHeight - 140, ev.clientY + 14);
  tip.style.left = `${x}px`;
  tip.style.top = `${y}px`;
}

// ---------- Input ----------

function onClick(ev: MouseEvent): void {
  const t = (ev.target as HTMLElement).closest('[data-act]') as HTMLElement | null;
  if (!t) return;
  const act = t.dataset.act!;
  const id = t.dataset.id;
  const g = store.game;
  const fid = store.view.facility;
  switch (act) {
    case 'start': {
      const seed = Number((document.getElementById('seed') as HTMLInputElement)?.value) || Date.now() % 1e6;
      store.start(seed, id!);
      return;
    }
    case 'newrun':
      store.game = null;
      $('modal').classList.remove('on');
      $('modal').innerHTML = '';
      store.changed();
      return;
    case 'menu':
      if (confirm('Abandon this run and return to the title screen?')) { store.saveHighScore(); store.game = null; store.changed(); }
      return;
  }
  if (!g) return;
  switch (act) {
    case 'speed': store.set({ speed: Number(t.dataset.v) }); break;
    case 'skip': store.act({ type: 'finishBattle' }); break;
    case 'day': store.act({ type: 'advance', days: 1 }); break;
    case 'delivery': store.act({ type: 'advanceToDelivery' }); break;
    case 'towave': toWave(); break;
    case 'fac': store.set({ facility: id!, selected: null, placing: null }); break;
    case 'tab': store.set({ tab: t.dataset.v as never }); break;
    case 'order': {
      const ok = store.act({ type: 'order', shop: Number(t.dataset.shop), machine: id!, facility: fid });
      if (ok) store.toast(`Ordered ${machineDef(id!).name}.`, 'good');
      break;
    }
    case 'cancel': store.act({ type: 'cancelOrder', shop: Number(t.dataset.shop), order: Number(id) }); break;
    case 'buyshop': store.act({ type: 'buyShop' }); break;
    case 'place': store.set({ placing: Number(id), selected: null }); break;
    case 'placenext': placeNext(); break;
    case 'cancelplace': store.set({ placing: null }); break;
    case 'select': store.set({ selected: Number(id) }); break;
    case 'deselect': store.set({ selected: null }); break;
    case 'move': store.act({ type: 'unplace', facility: fid, machine: Number(id) }) && store.set({ placing: Number(id), selected: null }); break;
    case 'sellmachine': store.act({ type: 'sellMachine', facility: fid, machine: Number(id) }) && store.set({ selected: null }); break;
    case 'transfer': {
      const to = (document.getElementById('xferTo') as HTMLSelectElement).value;
      if (store.act({ type: 'transfer', from: fid, machine: Number(id), to })) { store.toast(`On its way to ${facilityDef(to).name}.`, 'good'); store.set({ selected: null }); }
      break;
    }
    case 'selitem': selectedItem = selectedItem === Number(id) ? null : Number(id); store.changed(); break;
    case 'equip': {
      const uid = Number(id);
      if (store.view.selected && store.act({ type: 'equip', facility: fid, machine: store.view.selected, item: uid })) selectedItem = null;
      store.changed();
      break;
    }
    case 'unequip': if (store.view.selected) store.act({ type: 'unequip', facility: fid, machine: store.view.selected, slot: t.dataset.slot as Slot }); break;
    case 'sellitem': store.act({ type: 'sellItem', item: Number(id) }); selectedItem = null; store.changed(); break;
    case 'sellcommons':
      for (const i of g.inventory.filter((x) => itemDef(x.defId).rarity === 'common')) store.act({ type: 'sellItem', item: i.uid }, true);
      break;
    case 'selmarket': selectedMarket = Number(t.dataset.i); store.changed(); break;
    case 'buyitem': if (store.act({ type: 'buyItem', index: Number(t.dataset.i) })) { selectedMarket = null; store.toast('Bought. It waits in your items.', 'good'); } break;
    case 'site': selectedSite = id!; store.changed(); break;
    case 'contract': if (store.act({ type: 'buyContract', facility: id! })) store.set({ facility: id!, tab: 'build' }); break;
    case 'event': store.act({ type: 'chooseEvent', option: Number(t.dataset.i) }); break;
    case 'closereport': store.set({ showReport: false }); break;
  }
}

function toWave(): void {
  const g = store.game!;
  const unplaced = ownedFacilities(g).reduce((a, f) => a + f.machines.filter((m) => !m.pos).length, 0);
  if (unplaced && !confirm(`${unplaced} machine(s) are still waiting in a depot. Skip to the 15th anyway?`)) return;
  store.act({ type: 'advanceToWave' });
}

function placeNext(): void {
  const g = store.game!;
  const fs = g.facilities[store.view.facility];
  const m = fs?.machines.find((x) => !x.pos);
  if (m) store.set({ placing: m.uid, selected: null });
  else store.toast('Nothing waiting to be placed here.', 'info');
}

function onKey(ev: KeyboardEvent): void {
  const g = store.game;
  if (!g || (ev.target as HTMLElement).tagName === 'INPUT') return;
  if (g.pendingEvent && /^[1-3]$/.test(ev.key) && g.phase === 'planning') { store.act({ type: 'chooseEvent', option: Number(ev.key) - 1 }); return; }
  const battle = g.phase === 'battle';
  switch (ev.key) {
    case ' ':
      ev.preventDefault();
      if (battle) store.set({ speed: store.view.speed === 0 ? 1 : 0 });
      else if (store.view.showReport) store.set({ showReport: false });
      else store.act({ type: 'advanceToDelivery' });
      break;
    case 'Enter': if (!battle && !store.view.showReport) toWave(); else if (store.view.showReport && g.phase !== 'gameover') store.set({ showReport: false }); break;
    case 'n': case 'N': if (!battle) store.act({ type: 'advance', days: 1 }); break;
    case 'p': case 'P': placeNext(); break;
    case 'Escape': store.set({ placing: null, selected: null }); break;
    case 'Delete': if (store.view.selected && !battle) store.act({ type: 'sellMachine', facility: store.view.facility, machine: store.view.selected }) && store.set({ selected: null }); break;
    case '0': case '1': case '2': case '3': case '4': if (battle) store.set({ speed: [0, 1, 2, 4, 8][Number(ev.key)] }); break;
    case 'q': case 'Q': case 'e': case 'E': {
      const list = ownedFacilities(g).map((f) => f.id);
      const i = list.indexOf(store.view.facility);
      const ni = (i + (ev.key.toLowerCase() === 'e' ? 1 : list.length - 1)) % list.length;
      store.set({ facility: list[ni], selected: null, placing: null });
      break;
    }
  }
}

export type { Machine };

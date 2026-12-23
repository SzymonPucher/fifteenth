// Title screen: pick a starting contract and seed.
import { biomeDef, content, enemyDef, facilityDef } from '../core/content';
import { introducedTypes } from '../core/waves';
import { fullscreenButton } from './fullscreen';
import { store } from './store';
import { esc, img } from './html';

export function renderTitle(): void {
  const shown = document.querySelector('.title');
  if (shown) {
    // Only the full screen button changes while the title is up; the seed being typed stays.
    const fs = shown.querySelector('.fsbtn');
    if (fs) fs.outerHTML = fullscreenButton(true);
    return;
  }
  const hs = store.highScore();
  const starts = content.facilities.filter((f) => f.tier === 'starting');
  const el = document.createElement('div');
  el.className = 'title';
  el.innerHTML = `<div class="title-inner">
    <h1>FIFTEENTH</h1>
    <div class="tagline">They come on the fifteenth of every month. You are the contractor who makes sure the facilities are still standing on the sixteenth.</div>
    ${hs ? `<div class="detail">Best run: <b>${hs.months} months</b> survived, ${hs.waves} waves, starting at ${esc(facilityDef(hs.facility).name)} (${hs.date}).</div>` : ''}
    ${fullscreenButton(true)}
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
      <b>Contracts</b> add towns: more waves, more drops, more risk. No town holds forever, so you need the next one before the first is lost. The score is the number of months you survive.<br>
      <b>The main force</b> marches on one of your towns each month, and the others only see a small raid with rich loot. One town alone won't hold for long. The scouts say where a month ahead: send your best machines there, and they take their old places when they come back.<br>
      <b>Keys:</b> Space next delivery / pause · Enter skip to the 15th · N one day · P place next machine · Q/E switch facility · 1-4 battle speed · Esc cancel · Del sell machine.
    </div>
  </div>`;
  document.body.appendChild(el);
}

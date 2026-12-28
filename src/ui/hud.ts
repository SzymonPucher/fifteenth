// Top bar, facility tabs and the overlay on the map (scouting report, wave progress, hover info).
import { dateOf, formatDate, MONTH_NAMES, nextWaveDay, seasonOf } from '../core/calendar';
import { enemyDef, facilityDef, machineDef } from '../core/content';
import { score, type Game } from '../core/game';
import { describeSeason, seasonEffects } from '../core/season';
import { fullscreenButton } from './fullscreen';
import { store } from './store';
import { $, esc, img } from './html';

export function renderHud(g: Game): void {
  const date = dateOf(g.day);
  const season = seasonOf(date.month);
  const wave = nextWaveDay(g.day);
  const daysTo = wave - g.day;
  const sc = score(g);
  const battle = g.phase === 'battle';
  const v = store.view;
  // Buttons marked `extra` leave the bar when it is folded on a phone; in a battle, pause or resume stays.
  const speedBtn = (s: number, l: string, k: string) => `<button class="btn small ${v.speed === s ? 'active' : ''} ${s === (v.speed === 0 ? 1 : 0) ? '' : 'extra'}" data-act="speed" data-v="${s}">${l}<span class="kbd">${k}</span></button>`;
  const fold = v.barFolded ? 'Show the whole top bar' : 'Fold the top bar';
  $('hud').innerHTML = `
    <div class="hud-block">${img(`icon_${season}`)}<div><div class="hud-date">${formatDate(date)}</div><div class="hud-sub"><span class="hud-season">${season[0].toUpperCase() + season.slice(1)} · </span>${battle ? 'Wave now' : daysTo === 0 ? 'Wave today' : `Wave in ${daysTo} day${daysTo === 1 ? '' : 's'}`}</div></div></div>
    <div class="hud-block">${img('icon_gold')}<span class="hud-gold">${Math.floor(g.gold)}</span></div>
    <div class="hud-block hud-score" title="Score: months survived"><span class="hud-sub">Score</span><b>${sc.months}</b><span class="hud-sub">months · ${sc.waves} waves</span></div>
    <div class="hud-spacer"></div>
    <div class="hud-actions">${g.phase === 'gameover' ? `<button class="btn primary small" data-act="newrun">New run</button>` : battle ? `
      ${speedBtn(0, '❚❚', '0')}${speedBtn(1, '1×', '1')}${speedBtn(2, '2×', '2')}${speedBtn(4, '4×', '3')}${speedBtn(8, '8×', '4')}
      <button class="btn small extra" data-act="skip">Skip ⏭</button>` : `
      <button class="btn small extra" data-act="day">+1 day<span class="kbd">N</span></button>
      <button class="btn small extra" data-act="delivery" ${g.shops.some((s) => s.queue.length) ? '' : 'disabled'}>Next delivery<span class="kbd">␣</span></button>
      <button class="btn primary small" data-act="towave" aria-label="To the 15th"><span class="extra">To the 15th </span>⚔<span class="kbd">↵</span></button>`}</div>
    <div class="hud-tools">${fullscreenButton()}<button class="btn small extra" data-act="menu" title="Menu">☰</button><button class="btn small foldbtn" data-act="foldbar" aria-expanded="${!v.barFolded}" aria-label="${fold}" title="${fold}">${v.barFolded ? '▾' : '▴'}</button></div>`;
}

export function renderFacTabs(g: Game): void {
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

export function renderStageHud(g: Game): void {
  const fid = store.view.facility;
  const bt = g.battles[fid];
  let html = '';
  if (bt) {
    const alive = bt.enemies.filter((e) => e.alive);
    const counts = new Map<string, number>();
    for (const e of alive) counts.set(e.defId, (counts.get(e.defId) ?? 0) + 1);
    for (const s of bt.spawns) counts.set(s.defId, (counts.get(s.defId) ?? 0) + 1);
    const boss = bt.enemies.find((e) => e.boss && e.alive);
    const activeTags = [
      bt.pacts.length ? `<span class="tag pact-chip" data-tip="pacts:all">${bt.pacts.length} pact${bt.pacts.length === 1 ? '' : 's'}</span>` : '',
      bt.waveBoons.length ? `<span class="tag boon-chip" data-tip="boons:battle">${bt.waveBoons.length} wave effect${bt.waveBoons.length === 1 ? '' : 's'}</span>` : '',
    ].filter(Boolean).join('');
    html += `<div class="wavebar"><span class="lbl">${bt.done ? 'Wave over' : `Wave: ${alive.length + bt.spawns.length} remaining · ${bt.kills} killed · ${bt.drops.length} drops`}</span>
      ${[...counts].map(([id, n]) => `<span class="enemy-chip">${img(`enemy_${id}`)}${n}</span>`).join('')}
      ${boss ? `<span class="tag warn">${esc(enemyDef(boss.defId).name)} ${Math.ceil((boss.hp / boss.maxHp) * 100)}% · phase ${boss.phase + 1}${boss.bellHp > 0 ? ' · bell intact' : ''}</span>` : ''}${activeTags}</div>`;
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
      const wd = nextWaveDay(g.day);
      const se = describeSeason(seasonEffects(fid, wd));
      const boonCount = g.waveBoons.length + (g.extraWaveGoldNext !== 0 ? 1 : 0);
      const planTags = [
        g.pacts.length ? `<span class="tag pact-chip" data-tip="pacts:all">${g.pacts.length} pact${g.pacts.length === 1 ? '' : 's'}</span>` : '',
        boonCount ? `<span class="tag boon-chip" data-tip="boons:all">${boonCount} wave effect${boonCount === 1 ? '' : 's'}</span>` : '',
      ].filter(Boolean).join('');
      html += `<div class="wavebar"><span class="lbl">Scouts report for ${MONTH_NAMES[dateOf(wd).month]} 15th · wave ${plan.wave}${plan.boss ? ': <b class="bad">BOSS</b>' : plan.elite ? ': <b class="bad">elite wave</b>' : ''}</span>
        ${[...counts].map(([id, n]) => `<span class="enemy-chip" data-tip="enemy:${id}">${img(`enemy_${id}`)}${n}</span>`).join('')}
        ${planTags}${se.length ? `<span class="muted">${esc(se.join(' · '))}</span>` : ''}</div>`;
    }
    const fs = g.facilities[fid];
    const waiting = fs?.machines.filter((m) => !m.pos) ?? [];
    if (waiting.length && !store.view.placing) html += `<button class="btn primary" data-act="placenext">Place ${esc(machineDef(waiting[0].defId).name)} (${waiting.length} waiting)<span class="kbd">P</span></button>`;
    if (store.view.placing) html += `<div class="hoverbox">Tap the map to place. Machines must reach the road with their range; barricades go on the road. <button class="btn small" data-act="cancelplace">Cancel</button></div>`;
  }
  $('stagehud').innerHTML = html;
}

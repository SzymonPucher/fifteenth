// Top bar, facility tabs and the overlay on the map (scouting report, wave progress, hover info).
import { L, count } from '../i18n';
import { Word } from '../i18n/words';
import { dateOf, fifteenth, formatDate, nextWaveDay, seasonOf } from '../core/calendar';
import { enemyAbout } from './enemies';
import { enemyDef, facilityDef, machineDef } from '../core/content';
import { score, townUnderAttack, type Game } from '../core/game';
import { describeSeason, seasonEffects } from '../core/season';
import { fullscreenButton } from './fullscreen';
import { placingMachine, renderPlaceBar, touchOnly } from './placing';
import { store } from './store';
import { $, esc, img, put } from './html';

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
  const fold = v.barFolded ? L('Show the whole top bar', 'Pokaż cały górny pasek') : L('Fold the top bar', 'Zwiń górny pasek');
  put($('hud'), `
    <div class="hud-block">${img(`icon_${season}`)}<div><div class="hud-date">${formatDate(date)}</div><div class="hud-sub"><span class="hud-season">${Word(season)} · </span>${battle ? L('Wave now', 'Trwa fala') : daysTo === 0 ? L('Wave today', 'Fala dzisiaj') : L(`Wave in ${daysTo} day${daysTo === 1 ? '' : 's'}`, `Fala za ${count(daysTo, 'day', 'days', 'dzień', 'dni', 'dni')}`)}</div></div></div>
    <div class="hud-block">${img('icon_gold')}<span class="hud-gold">${Math.floor(g.gold)}</span></div>
    <div class="hud-block hud-score" title="${L('Score: months survived', 'Wynik: przetrwane miesiące')}"><span class="hud-sub">${L('Score', 'Wynik')}</span><b>${sc.months}</b><span class="hud-sub">${L('months', 'mies.')} · ${count(sc.waves, 'waves', 'waves', 'fala', 'fale', 'fal')}</span></div>
    <div class="hud-spacer"></div>
    <div class="hud-actions">${g.phase === 'gameover' ? `<button class="btn primary small" data-act="newrun">${L('New run', 'Nowa gra')}</button>` : battle ? `
      ${speedBtn(0, '❚❚', '0')}${speedBtn(1, '1×', '1')}${speedBtn(2, '2×', '2')}${speedBtn(4, '4×', '3')}${speedBtn(8, '8×', '4')}
      <button class="btn small extra" data-act="skip">${L('Skip', 'Pomiń')} ⏭</button>` : `
      <button class="btn small extra" data-act="day">${L('+1 day', '+1 dzień')}<span class="kbd">N</span></button>
      <button class="btn small extra" data-act="delivery" ${g.transits.length || g.shops.some((s) => s.queue.length) ? '' : 'disabled'}>${L('Next delivery', 'Dostawa')}<span class="kbd">␣</span></button>
      <button class="btn primary small" data-act="towave" aria-label="${L('To the 15th', 'Do piętnastego')}"><span class="extra">${L('To the 15th', 'Do 15.')} </span>⚔<span class="kbd">↵</span></button>`}</div>
    <div class="hud-tools">${fullscreenButton()}<button class="btn small extra" data-act="menu" title="${L('Save and go to the title', 'Zapisz i wróć na początek')}" aria-label="Menu">☰</button><button class="btn small foldbtn" data-act="foldbar" aria-expanded="${!v.barFolded}" aria-label="${fold}" title="${fold}">${v.barFolded ? '▾' : '▴'}</button></div>`);
}

export function renderFacTabs(g: Game): void {
  const list = Object.values(g.facilities).filter((f) => f.owned);
  const front = townUnderAttack(g);
  put($('factabs'), list.map((fs) => {
    const bt = g.battles[fs.id];
    const left = bt ? bt.enemies.filter((e) => e.alive).length + bt.spawns.length : 0;
    const waiting = fs.machines.filter((m) => !m.pos).length;
    return `<button class="ftab ${store.view.facility === fs.id ? 'on' : ''}" data-act="fac" data-id="${fs.id}" ${!fs.alive ? 'disabled style="opacity:.4;text-decoration:line-through"' : front && fs.id !== front ? 'disabled style="opacity:.6"' : ''}>
      <span class="dot ${fs.id === front ? 'war' : ''}" style="${fs.alive && !bt?.fell ? '' : 'background:#555'}"></span>${esc(facilityDef(fs.id).name)}
      ${bt ? `<span class="hud-sub">${fs.id === front ? L(`${left} left`, `zostało ${left}`) : bt.fell ? L('fell', 'upadła') : bt.done ? L('held', 'obroniona') : L(`${left} to come`, `nadejdzie ${left}`)}</span>` : ''}${!bt && fs.alive && g.target === fs.id ? `<span class="tag warn" title="${L('The main force marches here this month', 'W tym miesiącu idą tu główne siły')}">⚔ ${L('main force', 'główne siły')}</span>` : ''}${waiting ? `<span class="tag warn">${L(`${waiting} to place`, `do postawienia: ${waiting}`)}</span>` : ''}</button>`;
  }).join('') + `<button class="ftab" data-act="tab" data-v="contracts">+ ${L('Contract', 'Kontrakt')}</button>`);
}

export function renderStageHud(g: Game): void {
  const fid = store.view.facility;
  const bt = g.battles[fid];
  let html = '';
  renderPlaceBar();
  // By touch the map needs the room for the machine and its arrows.
  const byTouch = !!placingMachine() && (!!store.view.placeAt || touchOnly());
  if (bt && !byTouch) {
    const alive = bt.enemies.filter((e) => e.alive);
    const counts = new Map<string, number>();
    for (const e of alive) counts.set(e.defId, (counts.get(e.defId) ?? 0) + 1);
    for (const s of bt.spawns) counts.set(s.defId, (counts.get(s.defId) ?? 0) + 1);
    const boss = bt.enemies.find((e) => e.boss && e.alive);
    const activeTags = [
      bt.pacts.length ? `<span class="tag pact-chip" data-tip="pacts:all">${count(bt.pacts.length, 'pact', 'pacts', 'pakt', 'pakty', 'paktów')}</span>` : '',
      bt.waveBoons.length ? `<span class="tag boon-chip" data-tip="boons:battle">${count(bt.waveBoons.length, 'wave effect', 'wave effects', 'efekt fali', 'efekty fali', 'efektów fali')}</span>` : '',
    ].filter(Boolean).join('');
    html += `<div class="wavebar"><span class="lbl">${bt.done ? L('Wave over', 'Koniec fali') : L(`Wave: ${alive.length + bt.spawns.length} remaining · ${bt.kills} killed · ${bt.drops.length} drops`, `Fala: zostało ${alive.length + bt.spawns.length} · zabici ${bt.kills} · łupy ${bt.drops.length}`)}</span>
      ${[...counts].map(([id, n]) => `<span class="enemy-chip" data-tip="enemy:${id}">${img(`enemy_${id}`)}${n}</span>`).join('')}
      ${boss ? `<span class="tag warn">${esc(enemyDef(boss.defId).name)} ${Math.ceil((boss.hp / boss.maxHp) * 100)}% · ${L('phase', 'faza')} ${boss.phase + 1}${boss.bellHp > 0 ? L(' · bell intact', ' · dzwon cały') : ''}</span>` : ''}${activeTags}</div>`;
    const h = store.view.hover;
    if (h?.kind === 'enemy') {
      const e = bt.enemies.find((x) => x.id === h.id && x.alive);
      if (e) {
        const d = enemyDef(e.defId);
        html += `<div class="hoverbox"><b>${esc(d.name)}</b> · ${Math.ceil(e.hp)}/${e.maxHp} HP · ${L('armor', 'pancerz')} ${Math.round(e.armor * 100)}% · ${L('speed', 'prędkość')} ${e.speed.toFixed(1)}${d.flying ? L(' · flying', ' · lata') : ''}${enemyAbout(d)}</div>`;
      }
    }
  } else if (g.phase === 'planning') {
    const plan = g.nextWaves[fid];
    if (plan && !byTouch) {
      const counts = new Map<string, number>();
      for (const grp of plan.groups) counts.set(grp.defId, (counts.get(grp.defId) ?? 0) + grp.count);
      const wd = nextWaveDay(g.day);
      const se = describeSeason(seasonEffects(fid, wd));
      const boonCount = g.waveBoons.length + (g.extraWaveGoldNext !== 0 ? 1 : 0);
      const planTags = [
        g.pacts.length ? `<span class="tag pact-chip" data-tip="pacts:all">${count(g.pacts.length, 'pact', 'pacts', 'pakt', 'pakty', 'paktów')}</span>` : '',
        boonCount ? `<span class="tag boon-chip" data-tip="boons:all">${count(boonCount, 'wave effect', 'wave effects', 'efekt fali', 'efekty fali', 'efektów fali')}</span>` : '',
      ].filter(Boolean).join('');
      html += `<div class="wavebar"><span class="lbl">${L('Scouts report for', 'Zwiad na')} ${fifteenth(dateOf(wd).month)} · ${L('wave', 'fala')} ${plan.wave}${plan.boss ? ': <b class="bad">BOSS</b>' : plan.elite ? `: <b class="bad">${L('elite wave', 'elitarna')}</b>` : ''}${plan.force === 'main' ? ` · <b class="bad">${L('the main force comes here', 'idą tu główne siły')}</b>` : plan.force === 'raid' ? ` · <b class="good">${L('a raid with rich loot', 'najazd z bogatym łupem')}</b>` : ''}</span>
        ${[...counts].map(([id, n]) => `<span class="enemy-chip" data-tip="enemy:${id}">${img(`enemy_${id}`)}${n}</span>`).join('')}
        ${planTags}${se.length ? `<span class="muted">${esc(se.join(' · '))}</span>` : ''}</div>`;
    }
  }
  // Machines can be placed during a wave as well as before it.
  let actions = '';
  const fs = g.facilities[fid];
  const waiting = fs?.machines.filter((m) => !m.pos) ?? [];
  if (g.phase !== 'gameover' && fs?.alive && waiting.length && !placingMachine()) actions += `<button class="btn primary" data-act="placenext">${L('Place', 'Postaw:')} ${esc(machineDef(waiting[0].defId).name)} (${L(`${waiting.length} waiting`, `czeka ${waiting.length}`)})<span class="kbd">P</span></button>`;
  if (placingMachine() && !byTouch) actions += `<div class="hoverbox">${L('Click the map to place. Machines must reach the road with their range; barricades go on the road.', 'Kliknij mapę, by postawić. Zasięg maszyny musi sięgać drogi; barykady stawia się na drodze.')} <button class="btn small" data-act="cancelplace">${L('Cancel', 'Anuluj')}</button></div>`;
  put($('stageinfo'), html);
  put($('stageacts'), actions);
}

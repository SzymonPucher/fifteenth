import type { BattleReport } from '../sim/types';
import { el, esc, onAct } from './dom';

function modal(html: string, onAction: (act: string, arg: string, close: () => void) => void, cls = ''): () => void {
  const back = el('div', 'modal-back');
  back.innerHTML = `<div class="modal panel ${cls}">${html}</div>`;
  document.getElementById('ui')!.appendChild(back);
  const close = () => back.remove();
  onAct(back, (a, b) => onAction(a, b, close));
  return close;
}

export function showTitle(opts: { continueLabel: string | null }, on: (act: 'continue' | 'new' | 'import') => void): () => void {
  return modal(
    `<h1>The Fifteenth</h1>
     <div class="sub">Hearthfall is the last lit town at the mouth of the Wilds. Every month, on the 15th, the Procession comes down the valley.</div>
     ${opts.continueLabel ? `<button class="primary" data-act="continue">Continue · ${esc(opts.continueLabel)}</button>` : ''}
     <button class="${opts.continueLabel ? '' : 'primary'}" data-act="new">New game</button>
     <button data-act="import">Import save file…</button>
     <div class="small muted" style="margin-top:16px">Design machines · build a factory to make them · haul them to the road by day 11 · assemble by day 14 · watch the 15th.</div>`,
    (act, _a, close) => {
      close();
      on(act as 'continue' | 'new' | 'import');
    },
    'title-screen',
  );
}

export function showReport(r: BattleReport, on: () => void): void {
  modal(
    `<div class="report"><h2>The Fifteenth · ${esc(r.label)}</h2>
      <div class="big ${r.survived ? (r.leaked ? 'warn' : 'good') : 'bad'}">${r.survived ? (r.leaked === 0 ? 'The line held.' : 'Hearthfall stands, bloodied.') : 'The hearth went dark.'}</div>
      <div class="statgrid">
        <span>Procession felled</span><b>${r.kills} / ${r.enemies}</b>
        <span>Reached the gate</span><b class="${r.leaked ? 'bad' : ''}">${r.leaked}</b>
        <span>Hearth damage</span><b>${r.hearthDamage}</b>
        <span>Fighters lost</span><b>${r.casualties}</b>
        <span>Machines fought</span><b>${r.machinesFought}</b>
        <span>Shots / ammunition spent</span><b>${r.shots} / ${r.ammoUsed}</b>
        <span>Salvage left on the field</span><b>${r.salvagePoints}</b>
        <span>Battle length</span><b>${Math.floor(r.durationSec / 60)}m ${r.durationSec % 60}s</b>
      </div>
      <p class="small muted">${r.survived ? 'Engineers will service the machines in the coming days. Assign Fighters to search the battlefield (days 16–17) for salvage.' : ''}</p>
      <button class="primary" data-act="ok" style="width:100%">${r.survived ? 'To the aftermath' : 'Continue'}</button></div>`,
    (_a, _b, close) => {
      close();
      on();
    },
  );
}

export function showGameOver(months: number, on: () => void): void {
  modal(
    `<div class="report"><h2>The hearth went dark</h2><div class="big bad">Hearthfall held for ${months} month(s).</div>
     <p class="small muted">Every run is a new valley: the seed changes the Procession and the salvage.</p>
     <button class="primary" data-act="new" style="width:100%">Begin again</button></div>`,
    (_a, _b, close) => {
      close();
      on();
    },
  );
}

export function showHelp(): void {
  modal(
    `<div style="width:560px"><h2>How Hearthfall survives</h2>
     <ol class="small" style="line-height:1.6;padding-left:18px">
      <li><b>Feed the town.</b> Fighters farm unless you pull them into factory labour. Watch the food balance on the People tab.</li>
      <li><b>Build a factory.</b> Lumber Camp on the woods, Hand Mine on an ore seam, Smelter for iron, Ammunition Press for ammo. Link them with conveyors (source, then destination). Finished goods must reach the Depot.</li>
      <li><b>Design machines</b> in the Machine Creator: frames carry weapons; every weapon needs power (a crank) and must touch a magazine. Pistons lift weapons for range.</li>
      <li><b>Order</b> a blueprint onto a plot beside the road. Workshop engineers fabricate it, field engineers haul it and assemble it on site. Haul must finish by day <b>14 − assembly days</b>; it must be ready by day 14.</li>
      <li><b>The 15th</b> plays itself. Your Fighters man the archer camp at the gate; machines fire while they have ammunition.</li>
      <li><b>Aftermath.</b> Machines need service (iron + field engineers). Send Fighters to search the field on days 16–17 for parts and research finds.</li>
     </ol>
     <p class="small muted">Camera: drag to pan, wheel to zoom, WASD/arrows. Right-click or Esc cancels a tool.</p>
     <button class="primary" data-act="ok" style="width:100%">Back to work</button></div>`,
    (_a, _b, close) => close(),
  );
}

import type { BattleReport } from '../sim/types';
import { ENEMIES } from '../data/enemies';
import type { RunRecord } from '../save/records';
import { el, esc, onAct } from './dom';

function modal(html: string, onAction: (act: string, arg: string, close: () => void) => void, cls = ''): () => void {
  const back = el('div', 'modal-back');
  back.innerHTML = `<div class="modal panel ${cls}">${html}</div>`;
  document.getElementById('ui')!.appendChild(back);
  const close = () => back.remove();
  onAct(back, (a, b) => onAction(a, b, close));
  return close;
}

export function showTitle(opts: { continueLabel: string | null; best?: number | null }, on: (act: 'continue' | 'new' | 'import') => void): () => void {
  return modal(
    `<h1>The Fifteenth</h1>
     <div class="sub">Hearthfall is the last lit town at the mouth of the Wilds. Every month, on the 15th, the Procession comes down the valley.</div>
     ${opts.continueLabel ? `<button class="primary" data-act="continue">Continue · ${esc(opts.continueLabel)}</button>` : ''}
     <button class="${opts.continueLabel ? '' : 'primary'}" data-act="new">New game</button>
     <button data-act="import">Import save file…</button>
     ${opts.best ? `<div class="small" style="margin-top:12px">Longest vigil so far: <b>${opts.best} month(s)</b></div>` : ''}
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
        <span>Shots / bolts${r.shellsUsed ? ' / shells' : ''} spent</span><b>${r.shots} / ${r.ammoUsed}${r.shellsUsed ? ` / ${r.shellsUsed}` : ''}</b>
        ${r.boss ? `<span>${esc(ENEMIES[r.boss]?.name ?? r.boss)}</span><b class="${r.bossKilled ? 'good' : 'bad'}">${r.bossKilled ? 'slain: a relic lies on the road' : 'walked away'}</b>` : ''}
        ${r.elites ? `<span>Elites in the Procession</span><b>${r.elites}</b>` : ''}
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

export function showGameOver(months: number, records: RunRecord[], on: () => void): void {
  modal(
    `<div class="report"><h2>The hearth went dark</h2><div class="big bad">Hearthfall held for ${months} month(s).</div>
     ${records.length ? `<h3>Longest vigils</h3><div class="statgrid">${records.map((r) => `<span>${esc(r.date)} \u00b7 ${r.relics} relic(s), ${r.bosses} boss(es) slain</span><b>${r.months} month(s)</b>`).join('')}</div>` : ''}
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
      <li><b>Build a factory.</b> Lumber Camp on the woods, Hand Mine on an ore seam, Smelter for iron, Bolt Press for bolts. Link them with conveyors (source, then destination; belts may join). Finished goods must reach the Depot. Research opens charcoal, steel, parts and shells, then automated buildings that free your Fighters.</li>
      <li><b>Design machines</b> in the Machine Creator: frames carry weapons; every weapon needs power (a crank) and must touch a magazine. Pistons lift weapons for range.</li>
      <li><b>Order</b> a blueprint onto a plot beside the road. Workshop engineers fabricate it, field engineers haul it and assemble it on site. Haul must finish by day <b>14 − assembly days</b>; it must be ready by day 14.</li>
      <li><b>Munitions.</b> Machines fire only what field engineers have carted to the front (Haul tab). Bolts feed crossbows, ballistae and rattle-guns; shells feed cannons and mortars.</li>
      <li><b>The 15th</b> plays itself. Your Fighters man the archer camp at the gate. From the fourth month a boss walks with every Procession; long runs bring elites and tougher hides. Pierce, blunt and blast damage meet different armour and resistances: hover an enemy in a scout report to see them.</li>
      <li><b>Aftermath.</b> Machines need service (iron + field engineers). Send Fighters to search the field on days 16–17 for parts, scrap and research finds; pick a search focus on the Salvage tab. Slain bosses leave relics.</li>
     </ol>
     <p class="small muted">Camera: drag to pan, wheel to zoom, WASD/arrows. Right-click or Esc cancels a tool.</p>
     <button class="primary" data-act="ok" style="width:100%">Back to work</button></div>`,
    (_a, _b, close) => close(),
  );
}

export function showRoleSetup(total: number, minF: number, minE: number, on: (r: { fighters: number; engineers: number; scouts: number }) => void): void {
  const r = { fighters: 20, engineers: 8, scouts: 2 };
  const back = el('div', 'modal-back');
  document.getElementById('ui')!.appendChild(back);
  const render = () => {
    const row = (k: keyof typeof r, label: string, hint: string, min: number) => `
      <div class="row"><span><b>${label}</b><br><span class="small muted">${hint}</span></span>
      <span class="stepper"><button data-act="d" data-arg="${k}:-1" ${r[k] > min ? '' : 'disabled'}>−</button><b>${r[k]}</b><button data-act="d" data-arg="${k}:1">+</button></span></div>`;
    back.innerHTML = `<div class="modal panel" style="width:480px"><h2>Who will hold Hearthfall?</h2>
      <p class="small muted">${total} residents. Assign them now; changing a role later means three months at school.</p>
      ${row('fighters', 'Fighters', 'Farm, man the factory by hand, defend on the 15th, search the battlefield.', minF)}
      ${row('engineers', 'Engineers', 'Research, fabricate, haul, assemble and service machines.', minE)}
      ${row('scouts', 'Scouts', 'Carry provisions into the Wilds to reveal future waves.', 0)}
      <p class="small muted">A balanced start: about 20 / 8 / 2.</p>
      <button class="primary" data-act="go" style="width:100%">Begin · 1 June, Year 1</button></div>`;
  };
  onAct(back, (act, arg) => {
    if (act === 'go') {
      back.remove();
      on(r);
      return;
    }
    const [k, d] = arg.split(':') as [keyof typeof r, string];
    const delta = Number(d);
    // keep the total fixed: take from / give to the largest other pool
    const others = (Object.keys(r) as (keyof typeof r)[]).filter((x) => x !== k).sort((a, b) => r[b] - r[a]);
    const mins = { fighters: minF, engineers: minE, scouts: 0 };
    if (delta > 0) {
      const donor = others.find((o) => r[o] > mins[o]);
      if (!donor) return;
      r[donor] -= 1;
      r[k] += 1;
    } else {
      if (r[k] <= mins[k]) return;
      r[k] -= 1;
      r[k === 'fighters' ? 'engineers' : 'fighters'] += 1;
    }
    render();
  });
  render();
}

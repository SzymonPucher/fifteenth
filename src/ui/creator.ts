import { COMPONENTS, COMPONENT_BY_ID } from '../data/components';
import { CREATOR_SIZE, computeBlueprintStats } from '../sim/blueprint';
import { isComponentUnlocked } from '../sim/systems/research';
import { costLabel } from '../sim/systems/factory';
import type { BlueprintCell, GameState } from '../sim/types';
import { el, esc, fmt, onAct } from './dom';

export interface CreatorResult {
  id: number | null;
  name: string;
  cells: BlueprintCell[];
}

/**
 * Machine Creator: a 5x5 construction grid with two layers. Base pieces (frames,
 * plating, pistons) carry top pieces (weapons, power, ammo handling). Stats and
 * validity update live as you edit.
 */
export class MachineCreator {
  private back: HTMLDivElement;
  private cells: BlueprintCell[];
  private layer: 'base' | 'top' = 'base';
  private selected = 'frame_wood';
  private name: string;

  constructor(
    private state: GameState,
    private blueprintId: number | null,
    private onSave: (r: CreatorResult) => string | null,
    private onClose: () => void,
  ) {
    const bp = blueprintId != null ? state.blueprints.find((b) => b.id === blueprintId) : undefined;
    this.cells = bp ? bp.cells.map((c) => ({ ...c })) : [];
    this.name = bp?.name ?? `Design ${state.blueprints.length + 1}`;
    this.back = el('div', 'modal-back');
    this.back.addEventListener('contextmenu', (e) => e.preventDefault());
    document.getElementById('ui')!.appendChild(this.back);
    onAct(this.back, (act, arg, e) => this.act(act, arg, e));
    this.back.addEventListener('contextmenu', (e) => {
      const cell = (e.target as HTMLElement).closest<HTMLElement>('.cell');
      if (cell) this.remove(Number(cell.dataset.x), Number(cell.dataset.y));
    });
    this.render();
  }

  private usable(id: string): boolean {
    return isComponentUnlocked(this.state, id) || (this.state.componentInventory[id] ?? 0) > 0;
  }

  private act(act: string, arg: string, _e: MouseEvent): void {
    if (act === 'pick') {
      this.selected = arg;
      this.layer = COMPONENT_BY_ID[arg].layer;
    } else if (act === 'layer') this.layer = arg as 'base' | 'top';
    else if (act === 'cell') {
      const [x, y] = arg.split(',').map(Number);
      this.place(x, y);
    } else if (act === 'clear') this.cells = [];
    else if (act === 'close') return this.close();
    else if (act === 'save' || act === 'save-new') {
      const input = this.back.querySelector<HTMLInputElement>('input[name=bpname]');
      this.name = input?.value.trim() || this.name;
      const err = this.onSave({ id: act === 'save' ? this.blueprintId : null, name: this.name, cells: this.cells });
      if (err) {
        this.error = err;
        this.render();
        return;
      }
      return this.close();
    }
    this.error = '';
    this.render();
  }

  private error = '';

  private place(x: number, y: number): void {
    const def = COMPONENT_BY_ID[this.selected];
    if (!def || def.layer !== this.layer) {
      // clicking with a piece from the other layer: switch layer automatically
      if (def) this.layer = def.layer;
    }
    this.cells = this.cells.filter((c) => !(c.x === x && c.y === y && c.layer === def.layer));
    this.cells.push({ x, y, layer: def.layer, component: def.id });
  }

  private remove(x: number, y: number): void {
    // remove the top piece first, then the base
    const top = this.cells.find((c) => c.x === x && c.y === y && c.layer === 'top');
    const target = top ?? this.cells.find((c) => c.x === x && c.y === y && c.layer === 'base');
    if (target) this.cells = this.cells.filter((c) => c !== target);
    this.render();
  }

  private close(): void {
    this.back.remove();
    this.onClose();
  }

  private render(): void {
    const st = computeBlueprintStats(this.cells);
    const palette = (['base', 'top'] as const)
      .map((layer) => `<h3>${layer === 'base' ? 'Base layer' : 'Top layer'}</h3>` +
        COMPONENTS.filter((c) => c.layer === layer).map((c) => {
          const ok = this.usable(c.id);
          const inv = this.state.componentInventory[c.id] ?? 0;
          return `<button class="${this.selected === c.id ? 'active' : ''}" data-act="pick" data-arg="${c.id}" ${ok ? '' : 'disabled'} title="${esc(c.description)} · ${esc(costLabel(c.cost))}">
            <span class="sw" style="background:#${c.color.toString(16).padStart(6, '0')}"></span>${esc(c.name)}${ok ? '' : ' 🔒'}${inv ? ` <small>(${inv} salvaged)</small>` : ''}</button>`;
        }).join(''))
      .join('');
    const cellHtml: string[] = [];
    for (let y = 0; y < CREATOR_SIZE; y++)
      for (let x = 0; x < CREATOR_SIZE; x++) {
        const b = this.cells.find((c) => c.x === x && c.y === y && c.layer === 'base');
        const t = this.cells.find((c) => c.x === x && c.y === y && c.layer === 'top');
        const color = (id: string) => `#${COMPONENT_BY_ID[id].color.toString(16).padStart(6, '0')}`;
        cellHtml.push(`<div class="cell" data-act="cell" data-arg="${x},${y}" data-x="${x}" data-y="${y}">
          ${b ? `<div class="b" style="background:${color(b.component)};${this.layer === 'top' ? 'opacity:.75' : ''}">${t ? '' : esc(COMPONENT_BY_ID[b.component].name)}</div>` : ''}
          ${t ? `<div class="t" style="background:${color(t.component)};${this.layer === 'base' ? 'opacity:.6' : ''}">${esc(COMPONENT_BY_ID[t.component].name)}</div>` : ''}</div>`);
      }
    const sel = COMPONENT_BY_ID[this.selected];
    this.back.innerHTML = `<div class="modal panel"><div class="row"><h2>Machine Creator</h2><button data-act="close">Close</button></div>
      <div class="creator">
        <div class="palette">${palette}</div>
        <div>
          <input type="text" name="bpname" value="${esc(this.name)}" maxlength="40" />
          <div class="small muted" style="margin:6px 0">Selected: <b>${esc(sel.name)}</b>. ${esc(sel.description)} Click a cell to place, right-click to remove.</div>
          <div class="cgrid">${cellHtml.join('')}</div>
          <div class="layer-switch"><span class="small muted">Editing layer:</span>
            <button class="${this.layer === 'base' ? 'active' : ''}" data-act="layer" data-arg="base">Base</button>
            <button class="${this.layer === 'top' ? 'active' : ''}" data-act="layer" data-arg="top">Top</button>
            <button data-act="clear">Clear</button></div>
        </div>
        <div>
          <h3 style="margin-top:0">${st.valid ? '<span class="good">Valid design</span>' : '<span class="bad">Not buildable yet</span>'}</h3>
          ${st.issues.length ? `<ul class="issues">${st.issues.map((i) => `<li>${esc(i)}</li>`).join('')}</ul>` : ''}
          <h3>Combat</h3>
          <div class="statgrid">
            <span>Damage / sec</span><b>${fmt(st.dps, 1)}</b>
            <span>Max range (tiles)</span><b>${fmt(st.maxRange, 1)}</b>
            <span>Elevation</span><b>${st.elevation}</b>
            <span>Power supply / draw</span><b class="${st.powerSupply < st.powerDemand ? 'warn' : ''}">${st.powerSupply} / ${st.powerDemand}</b>
            <span>Ammo feed / demand</span><b class="${st.feedRate < st.shotDemand ? 'warn' : ''}">${fmt(st.feedRate, 1)} / ${fmt(st.shotDemand, 1)} shots/s</b>
            <span>Armour</span><b>${st.armor}</b>
          </div>
          ${st.weapons.length ? `<div class="small muted" style="margin-top:4px">${st.weapons.map((w) => `${esc(COMPONENT_BY_ID[w.component].name)}: ${w.damageType ?? 'pierce'}${w.splash ? `, blast ${w.splash}` : ''}${w.groundOnly ? ', ground only' : ''}${w.ammoType === 'none' ? ', no ammo' : w.ammoType === 'shells' ? ', shells' : ''}, range ${fmt(w.range, 1)}`).join(' · ')}</div>` : ''}
          <h3>Logistics</h3>
          <div class="statgrid">
            <span>Weight</span><b>${st.weight}</b>
            <span>Materials</span><b>${esc(costLabel(st.bom))}</b>
            <span>Workshop time</span><b>${st.fabricateWork} eng-days</b>
            <span>Haul effort</span><b>${st.transportWork} eng-days</b>
            <span>On-site assembly</span><b>${st.assemblyDays} day(s)</b>
            <span>→ Haul deadline</span><b>day ${14 - st.assemblyDays}</b>
            <span>Bolts / minute</span><b>${st.ammoPerMinute}</b>
            ${st.shellsPerMinute ? `<span>Shells / minute</span><b>${st.shellsPerMinute}</b>` : ''}
            <span>Service / battle</span><b>~${st.serviceWork}d, ${st.serviceIron} iron</b>
          </div>
          ${this.error ? `<div class="bad small" style="margin-top:8px">${esc(this.error)}</div>` : ''}
          <div style="display:flex;gap:6px;margin-top:14px">
            ${this.blueprintId != null ? `<button class="primary" data-act="save">Save v+1</button><button data-act="save-new">Save as new</button>` : `<button class="primary" data-act="save-new">Save blueprint</button>`}
          </div>
        </div>
      </div></div>`;
  }
}

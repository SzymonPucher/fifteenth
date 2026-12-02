import { BALANCE } from '../data/balance';
import { BUILDABLE, BUILDINGS, type BuildingId } from '../data/buildings';
import { BASIC_ITEMS, ITEMS, ITEM_IDS } from '../data/items';
import { SEASONS } from '../data/seasons';
import { PHASE_LABEL, dateLabel, dayPhase } from '../sim/calendar';
import { costLabel } from '../sim/systems/factory';
import { dailyFoodConsumption, dailyFoodProduction } from '../sim/systems/population';
import type { GameState } from '../sim/types';
import { el, esc, fmt, onAct } from './dom';
import { TABS, renderTab, tabBadge, type Tab, type UiDraft } from './panels';
import { BLOCKADES, blockadeMaxHp } from '../data/blockades';
import { isResearched } from '../sim/systems/research';

export type Tool =
  | { kind: 'inspect' }
  | { kind: 'build'; building: BuildingId }
  | { kind: 'conveyor'; from: number | null }
  | { kind: 'demolish' }
  | { kind: 'order'; blueprintId: number }
  | { kind: 'blockade'; type: string };

export interface HudController {
  tool: Tool;
  draft: UiDraft;
  setTool(t: Tool): void;
  act(act: string, arg: string): void;
}

/** The planning-mode DOM overlay: top bar, tools, side panel, day controls. */
export class Hud {
  readonly root = el('div');
  private top = el('div', 'topbar panel');
  private tools = el('div', 'toolbar panel');
  private side = el('div', 'side panel');
  private tabsEl = el('div', 'tabs');
  private body = el('div', 'side-body');
  private actions = el('div', 'actions panel');
  private menu = el('div', 'menu panel');
  private hint = el('div', 'toolhint panel');
  readonly tooltip = el('div', 'tooltip panel');
  tab: Tab = 'month';

  constructor(private ctl: HudController) {
    this.side.append(this.tabsEl, this.body);
    this.root.append(this.top, this.tools, this.side, this.actions, this.menu, this.hint, this.tooltip);
    this.tooltip.style.display = 'none';
    for (const part of [this.top, this.tools, this.side, this.actions, this.menu]) {
      onAct(part, (act, arg) => {
        if (act === 'tab') {
          this.tab = arg as Tab;
          this.body.scrollTop = 0;
          this.ctl.act('refresh', '');
          return;
        }
        this.ctl.act(act, arg);
      });
    }
    this.menu.innerHTML = `<button data-act="save">Save</button><button data-act="load">Load</button><button data-act="export">Export</button><button data-act="import">Import</button><button data-act="newgame">New game</button><button data-act="help">Help</button>`;
  }

  mount(): void {
    document.getElementById('ui')!.appendChild(this.root);
  }

  unmount(): void {
    this.root.remove();
  }

  render(s: GameState): void {
    const cal = s.calendar;
    const season = SEASONS[cal.season];
    const prod = dailyFoodProduction(s);
    const cons = dailyFoodConsumption(s);
    const toBattle = BALANCE.schedule.battleDay - cal.day;
    this.top.innerHTML = `
      <div class="title">The Fifteenth</div>
      <div class="stat"><span class="date">${esc(dateLabel(cal))}</span><span class="phase">${season.name} · ${esc(PHASE_LABEL[dayPhase(cal.day)])}</span></div>
      ${toBattle > 0 ? `<div class="countdown">${toBattle} day${toBattle === 1 ? '' : 's'} to the 15th</div>` : toBattle === 0 ? '<div class="countdown" style="background:var(--accent)">Battle today</div>' : ''}
      <div class="spacer"></div>
      <div class="stat"><b>${fmt(s.hearth.integrity)}/${s.hearth.max}</b><span>Hearth</span><div class="bar"><i style="width:${(s.hearth.integrity / s.hearth.max) * 100}%"></i></div></div>
      <div class="stat"><b class="${prod < cons ? 'bad' : ''}">${fmt(s.food.stock)} <small>(${prod - cons >= 0 ? '+' : ''}${fmt(prod - cons, 1)})</small></b><span>Food</span></div>
      ${ITEM_IDS.filter((it) => BASIC_ITEMS.includes(it) || s.stock[it] >= 1).map((it) => `<div class="stat"><b>${fmt(s.stock[it])}</b><span>${ITEMS[it].name}</span></div>`).join('')}
      <div class="stat" title="Munitions hauled out to the gun line"><b>${fmt(s.front.ammo)}${s.front.shells >= 1 ? ` · ${fmt(s.front.shells)}` : ''}</b><span>At the front</span></div>
      <div class="stat"><b>${s.population.fighters} · ${s.population.engineers} · ${s.population.scouts}</b><span>Fight · Eng · Scout</span></div>`;

    const t = this.ctl.tool;
    const isTool = (k: string, b?: string) => t.kind === k && (!b || (t.kind === 'build' && t.building === b));
    this.tools.innerHTML = `<h3 style="margin:2px 0 4px">Tools</h3>
      <button class="${isTool('inspect') ? 'active' : ''}" data-act="tool" data-arg="inspect">Inspect <small>Esc</small></button>
      <h3 style="margin:8px 0 4px">Factory</h3>
      ${BUILDABLE.filter((b) => isResearched(s, b.research)).map((b) => `<button class="${isTool('build', b.id) ? 'active' : ''} tier-${b.tier}" data-act="tool" data-arg="build:${b.id}" title="${esc(b.description)}">${esc(b.name)} <small>${esc(costLabel(b.cost))}</small></button>`).join('')}
      <button class="${isTool('conveyor') ? 'active' : ''}" data-act="tool" data-arg="conveyor" title="Click a source building, then a destination">Conveyor <small>1 wood/tile</small></button>
      <button class="${isTool('demolish') ? 'active' : ''}" data-act="tool" data-arg="demolish">Demolish</button>
      <h3 style="margin:8px 0 4px">Defence</h3>
      <button data-act="creator" data-arg="">Machine Creator</button>
      <button data-act="tab" data-arg="machines">Order machines…</button>
      <h3 style="margin:8px 0 4px">Road blockades</h3>
      ${Object.values(BLOCKADES).map((b) => {
        const ok = isResearched(s, b.research) && blockadeMaxHp(b, s.calendar.season) > 0;
        const active = t.kind === 'blockade' && t.type === b.id;
        return `<button class="${active ? 'active' : ''}" data-act="tool" data-arg="blockade:${b.id}" ${ok ? '' : 'disabled'} title="${esc(b.description)}">${esc(b.name)} <small>${ok ? esc(costLabel(b.cost)) : isResearched(s, b.research) ? 'not this season' : 'locked'}</small></button>`;
      }).join('')}`;

    this.tabsEl.innerHTML = TABS.map((tb) => {
      const n = tabBadge(s, tb.id);
      return `<button class="${this.tab === tb.id ? 'active' : ''}" data-act="tab" data-arg="${tb.id}">${tb.label}${n ? `<span class="badge">${n}</span>` : ''}</button>`;
    }).join('');
    const scroll = this.body.scrollTop;
    this.body.innerHTML = renderTab(s, this.tab, this.ctl.draft);
    this.body.scrollTop = scroll;

    const lost = s.status === 'lost';
    this.actions.innerHTML = cal.day === BALANCE.schedule.battleDay
      ? `<button class="primary" data-act="battle" ${lost ? 'disabled' : ''}>Face the Fifteenth ⚔</button>`
      : `<button class="primary" data-act="endday" ${lost ? 'disabled' : ''}>End day ▸</button>
         <button data-act="week" ${lost ? 'disabled' : ''}>+5 days ▸▸</button>
         ${cal.day < BALANCE.schedule.battleDay ? `<button data-act="skip15" ${lost ? 'disabled' : ''} title="Debug fast-forward">Skip to the 15th ⏭</button>` : ''}`;

    let hint = '';
    if (t.kind === 'build') hint = `Place ${BUILDINGS[t.building].name} (${costLabel(BUILDINGS[t.building].cost)}). ${BUILDINGS[t.building].requiresTerrain ? `Must cover ${BUILDINGS[t.building].requiresTerrain === 'ore' ? 'an ore seam' : 'woodland'}. ` : ''}Right-click or Esc to stop.`;
    else if (t.kind === 'conveyor') hint = t.from == null ? 'Conveyor: click the SOURCE building.' : 'Conveyor: now click the DESTINATION building (Depot, Smelter, Press…).';
    else if (t.kind === 'demolish') hint = 'Demolish: click a building or belt (half the cost back).';
    else if (t.kind === 'blockade') hint = `${BLOCKADES[t.type].name}: click a road tile (${costLabel(BLOCKADES[t.type].cost)}, ${BLOCKADES[t.type].buildDays} day(s) for field engineers). ${BLOCKADES[t.type].description}`;
    else if (t.kind === 'order') hint = 'Choose a highlighted build plot beside the road for this machine.';
    this.hint.style.display = hint ? '' : 'none';
    this.hint.textContent = hint;
  }

  showTooltip(html: string | null, x: number, y: number): void {
    if (!html) {
      this.tooltip.style.display = 'none';
      return;
    }
    this.tooltip.style.display = '';
    this.tooltip.innerHTML = html;
    this.tooltip.style.left = `${x + 16}px`;
    this.tooltip.style.top = `${y + 12}px`;
  }
}

import { BALANCE } from '../data/balance';
import { BUILDINGS, type BuildingId } from '../data/buildings';
import { ITEMS, type ItemId } from '../data/items';
import { Terrain, type GameState, type Vec2 } from '../sim/types';
import { advanceDay, isBattleDay } from '../sim/day';
import { canPlaceBuilding, footprintTiles, idx, inBounds, isPlot, terrainAt } from '../sim/grid';
import { buildingAt, buildingTiles, demolishAt, placeBuilding, placeConveyor, planConveyor, togglePause } from '../sim/systems/factory';
import { ammoTargets, recallMunitions } from '../sim/systems/munitions';
import { cancelOrder, createOrder, deleteBlueprint, dismantleMachine, plotReserved, saveBlueprint } from '../sim/systems/orders';
import { claimSalvage, discardSalvage, setSalvageFocus } from '../sim/systems/salvage';
import { normalizeAssignments } from '../sim/work';
import { MachineCreator } from '../ui/creator';
import { esc, toast } from '../ui/dom';
import { Hud, type HudController, type Tool } from '../ui/hud';
import type { UiDraft } from '../ui/panels';
import { canPlaceBlockade, createBlockadeOrder } from '../sim/systems/orders';
import { enrollSchool, homeScouts } from '../sim/systems/population';
import { launchExpedition } from '../sim/systems/scouting';
import { buildVehicle, fitGear, scrapVehicle } from '../sim/systems/transport';
import { BLOCKADES } from '../data/blockades';
import type { Role, SalvageFocus } from '../sim/types';
import { showHelp } from '../ui/menus';
import type { Game } from '../game';

const TERRAIN_NAME: Record<Terrain, string> = {
  [Terrain.Grass]: 'Meadow',
  [Terrain.Path]: 'The valley road',
  [Terrain.Plot]: 'Build plot (machines)',
  [Terrain.City]: 'Hearthfall',
  [Terrain.Yard]: 'Factory yard',
  [Terrain.Ore]: 'Ore seam',
  [Terrain.Forest]: 'Woodland',
  [Terrain.Wilds]: 'The Wilds',
};

export class PlanningScene implements HudController {
  tool: Tool = { kind: 'inspect' };
  draft: UiDraft = { expScouts: 2, expFood: 40 };
  readonly hud: Hud;
  private hover: { c: number; r: number } | null = null;
  private focusMachine: number | null = null;
  private unsub: (() => void) | null = null;
  private creatorOpen = false;

  constructor(private game: Game) {
    this.hud = new Hud(this);
  }

  get state(): GameState {
    return this.game.store.state;
  }

  enter(): void {
    const { input, camera, view, store } = this.game;
    input.freeLook = true;
    input.enabled = true;
    camera.smoothing = 0;
    view.sync(this.state);
    this.hud.mount();
    this.unsub = store.subscribe(() => this.refresh());
    input.onTileClick = (e) => this.click(e.c, e.r);
    input.onTileHover = (c, r) => {
      this.hover = { c, r };
      this.drawOverlay();
    };
    input.onCancel = () => this.setTool({ kind: 'inspect' });
    this.game.canvas.addEventListener('pointermove', this.onMove);
    this.game.canvas.addEventListener('pointerleave', this.onLeave);
    this.refresh();
  }

  exit(): void {
    this.unsub?.();
    this.hud.unmount();
    this.game.canvas.removeEventListener('pointermove', this.onMove);
    this.game.canvas.removeEventListener('pointerleave', this.onLeave);
    this.game.view.drawOverlay(this.state, { hover: null, ghost: null, highlightIds: [], rangeAt: null, plotsVisible: false });
  }

  private onMove = (e: PointerEvent) => {
    const html = this.hover ? this.describeTile(this.hover.c, this.hover.r) : null;
    this.hud.showTooltip(html, e.clientX, e.clientY);
  };
  private onLeave = () => this.hud.showTooltip(null, 0, 0);

  refresh(): void {
    this.game.applySeason();
    this.game.view.sync(this.state);
    this.hud.render(this.state);
    this.drawOverlay();
  }

  setTool(t: Tool): void {
    this.tool = t;
    this.focusMachine = null;
    this.hud.render(this.state);
    this.drawOverlay();
  }

  private drawOverlay(): void {
    const s = this.state;
    const t = this.tool;
    let ghost: { tiles: [number, number][]; ok: boolean } | null = null;
    let rangeAt: { c: number; r: number; range: number } | null = null;
    const highlightIds: number[] = [];
    const h = this.hover;
    if (h && t.kind === 'build') {
      const fp = BUILDINGS[t.building].footprint;
      ghost = { tiles: footprintTiles([h.c, h.r], fp), ok: canPlaceBuilding(s.grid, t.building, [h.c, h.r]).ok };
    }
    if (t.kind === 'conveyor') {
      if (t.from != null) highlightIds.push(t.from);
      if (h) {
        const b = buildingAt(s, h.c, h.r);
        if (b) highlightIds.push(b.id);
        if (t.from != null && b && b.id !== t.from) {
          const plan = planConveyor(s, t.from, b.id);
          ghost = 'error' in plan ? { tiles: buildingTiles(b), ok: false } : { tiles: plan.tiles.length ? plan.tiles : buildingTiles(b), ok: true };
        }
      }
    }
    if (h && t.kind === 'order') {
      const bp = s.blueprints.find((b) => b.id === t.blueprintId);
      const ok = isPlot(s.grid, h.c, h.r) && !plotReserved(s, h.c, h.r);
      ghost = { tiles: [[h.c, h.r]], ok };
      if (bp && ok) rangeAt = { c: h.c, r: h.r, range: bp.stats.maxRange };
    }
    if (h && t.kind === 'blockade') {
      ghost = { tiles: [[h.c, h.r]], ok: canPlaceBlockade(s, t.type, [h.c, h.r]).ok };
    }
    if (h && t.kind === 'inspect' && inBounds(s.grid, h.c, h.r)) {
      const id = s.grid.occupancy[idx(s.grid, h.c, h.r)];
      const m = s.machines.find((x) => x.id === id);
      if (m) rangeAt = { c: m.origin[0], r: m.origin[1], range: m.stats.maxRange };
      const b = buildingAt(s, h.c, h.r);
      if (b) highlightIds.push(b.id);
    }
    if (this.focusMachine != null) {
      const m = s.machines.find((x) => x.id === this.focusMachine);
      if (m) rangeAt = { c: m.origin[0], r: m.origin[1], range: m.stats.maxRange };
    }
    this.game.view.drawOverlay(s, { hover: h, ghost, highlightIds, rangeAt, plotsVisible: t.kind === 'order', roadVisible: t.kind === 'blockade' });
  }

  private describeTile(c: number, r: number): string | null {
    const s = this.state;
    if (!inBounds(s.grid, c, r)) return null;
    const t = terrainAt(s.grid, c, r);
    const parts = [`<b>${TERRAIN_NAME[t]}</b> <span class="muted">(${c},${r})</span>`];
    const b = buildingAt(s, c, r);
    if (b) {
      const def = BUILDINGS[b.type];
      parts.push(`<b>${esc(def.name)}</b>`);
      if (b.type === 'depot') parts.push((Object.keys(ITEMS) as ItemId[]).map((k) => `${Math.floor(s.stock[k])} ${k}`).join(', '));
      if (def.recipe) {
        parts.push(`Staffed ${Math.round(b.staffing * 100)}% · made ${Object.entries(b.producedLastDay).map(([k, v]) => `${v} ${k}`).join(', ') || 'nothing'}`);
        const inb = Object.entries(b.inBuf).filter(([, v]) => (v ?? 0) > 0).map(([k, v]) => `${v} ${k}`).join(', ');
        const outb = Object.entries(b.outBuf).filter(([, v]) => (v ?? 0) > 0).map(([k, v]) => `${v} ${k}`).join(', ');
        if (inb) parts.push(`In: ${inb}`);
        if (outb) parts.push(`Waiting to ship: ${outb}`);
      }
    }
    const id = s.grid.occupancy[idx(s.grid, c, r)];
    const m = s.machines.find((x) => x.id === id);
    if (m) parts.push(`<b>${esc(m.name)}</b><br>${Math.round(m.condition)}% condition · ${m.stats.dps} dps · range ${m.stats.maxRange}`);
    const conv = s.factory.conveyors.find((x) => x.id === id);
    if (conv) parts.push(`Conveyor · moved ${conv.movedLastDay} yesterday`);
    const bl = s.blockades.find((x) => x.id === id);
    if (bl) parts.push(`<b>${esc(BLOCKADES[bl.type].name)}</b><br>${Math.round(bl.hp)}/${bl.maxHp} hp`);
    const o = s.productionOrders.find((x) => x.plot[0] === c && x.plot[1] === r);
    if (o) parts.push(`Reserved for <b>${esc(o.name)}</b> (${o.stage})`);
    return parts.join('<br>');
  }

  private click(c: number, r: number): void {
    const s = this.state;
    const t = this.tool;
    const store = this.game.store;
    if (!inBounds(s.grid, c, r)) return;
    if (t.kind === 'build') {
      const res = store.update((st) => placeBuilding(st, t.building, [c, r] as Vec2));
      if (!res.ok) toast(res.reason, 'bad');
    } else if (t.kind === 'conveyor') {
      const b = buildingAt(s, c, r);
      if (!b) return toast('Click a building', 'bad');
      if (t.from == null) this.setTool({ kind: 'conveyor', from: b.id });
      else {
        const res = store.update((st) => placeConveyor(st, t.from!, b.id));
        if (!res.ok) toast(res.reason, 'bad');
        this.setTool({ kind: 'conveyor', from: null });
      }
    } else if (t.kind === 'blockade') {
      const res = store.update((st) => createBlockadeOrder(st, t.type, [c, r]));
      if (!res.ok) toast(res.reason, 'bad');
      else toast(`${BLOCKADES[t.type].name} ordered. Field engineers will raise it.`);
    } else if (t.kind === 'demolish') {
      const res = store.update((st) => demolishAt(st, c, r));
      if (!res.ok) toast(res.reason, 'bad');
    } else if (t.kind === 'order') {
      const res = store.update((st) => createOrder(st, t.blueprintId, [c, r]));
      if (!res.ok) toast(res.reason, 'bad');
      else {
        toast('Order placed. Track it on the Month tab.');
        this.hud.tab = 'month';
        this.setTool({ kind: 'inspect' });
      }
    } else {
      const id = s.grid.occupancy[idx(s.grid, c, r)];
      if (s.machines.some((m) => m.id === id)) {
        this.focusMachine = id;
        this.hud.tab = 'machines';
        this.refresh();
      } else if (buildingAt(s, c, r)) {
        this.hud.tab = 'factory';
        this.refresh();
      }
    }
  }

  act(act: string, arg: string): void {
    const store = this.game.store;
    switch (act) {
      case 'refresh':
        return this.refresh();
      case 'tool': {
        if (arg === 'inspect') return this.setTool({ kind: 'inspect' });
        if (arg === 'conveyor') return this.setTool({ kind: 'conveyor', from: null });
        if (arg === 'demolish') return this.setTool({ kind: 'demolish' });
        if (arg.startsWith('blockade:')) return this.setTool({ kind: 'blockade', type: arg.slice(9) });
        if (arg.startsWith('build:')) return this.setTool({ kind: 'build', building: arg.slice(6) as BuildingId });
        return;
      }
      case 'assign': {
        const [key, d] = arg.split(':');
        store.update((st) => {
          const a = st.population.assign as Record<string, number>;
          a[key] = Math.max(0, a[key] + Number(d));
          normalizeAssignments(st);
        });
        return;
      }
      case 'endday':
        return this.advance(1);
      case 'week':
        return this.advance(5);
      case 'skip15':
        return this.advance(BALANCE.schedule.battleDay - this.state.calendar.day);
      case 'battle':
        void this.game.startBattle();
        return;
      case 'creator':
        return this.openCreator(arg ? Number(arg) : null);
      case 'order':
        this.setTool({ kind: 'order', blueprintId: Number(arg) });
        toast('Click a highlighted plot beside the road.');
        return;
      case 'delete-bp': {
        const res = store.update((st) => deleteBlueprint(st, Number(arg)));
        if (!res.ok) toast(res.reason, 'bad');
        return;
      }
      case 'cancel-order':
        store.update((st) => cancelOrder(st, Number(arg)));
        return;
      case 'dismantle':
        store.update((st) => dismantleMachine(st, Number(arg)));
        return;
      case 'focus-machine': {
        this.focusMachine = Number(arg);
        const m = this.state.machines.find((x) => x.id === this.focusMachine);
        if (m) this.game.focusTile(m.origin[0], m.origin[1]);
        this.drawOverlay();
        return;
      }
      case 'school': {
        const [from, to] = arg.split(':') as [Role, Role];
        const res = store.update((st) => enrollSchool(st, from, to, 1));
        if (!res.ok) toast(res.reason, 'bad');
        return;
      }
      case 'exp': {
        const [k, d] = arg.split(':');
        if (k === 'scouts') this.draft.expScouts = Math.max(1, Math.min(Math.max(1, homeScouts(this.state)), this.draft.expScouts + Number(d)));
        else this.draft.expFood = Math.max(0, this.draft.expFood + Number(d));
        return this.refresh();
      }
      case 'launch': {
        const res = store.update((st) => launchExpedition(st, this.draft.expScouts, this.draft.expFood));
        if (!res.ok) toast(res.reason, 'bad');
        else toast('The scouts set out into the Wilds.');
        return;
      }
      case 'vehicle': {
        const res = store.update((st) => buildVehicle(st, arg));
        if (!res.ok) toast(res.reason, 'bad');
        return;
      }
      case 'gear': {
        const [vid, g] = arg.split(':');
        const res = store.update((st) => fitGear(st, Number(vid), g));
        if (!res.ok) toast(res.reason, 'bad');
        return;
      }
      case 'scrap':
        if (this.state.vehicles.length <= 1) return toast('Keep at least one vehicle', 'bad');
        store.update((st) => scrapVehicle(st, Number(arg)));
        return;
      case 'research':
        store.update((st) => (st.research.current = arg));
        return;
      case 'pause':
        store.update((st) => togglePause(st, Number(arg)));
        return;
      case 'focus':
        store.update((st) => setSalvageFocus(st, arg as SalvageFocus));
        return;
      case 'ammo-auto':
        store.update((st) => {
          if (arg === '0' && st.ammoPlan.auto) {
            const t = ammoTargets(st);
            st.ammoPlan.ammo = t.ammo;
            st.ammoPlan.shells = t.shells;
          }
          st.ammoPlan.auto = arg === '1';
        });
        return;
      case 'ammo-target': {
        const [k, d] = arg.split(':') as ['ammo' | 'shells', string];
        store.update((st) => (st.ammoPlan[k] = Math.max(0, st.ammoPlan[k] + Number(d))));
        return;
      }
      case 'recall':
        store.update((st) => {
          st.ammoPlan.auto = false;
          st.ammoPlan.ammo = 0;
          st.ammoPlan.shells = 0;
          recallMunitions(st);
        });
        return;
      case 'claim':
        store.update((st) => claimSalvage(st, Number(arg)));
        return;
      case 'discard':
        store.update((st) => discardSalvage(st, Number(arg)));
        return;
      case 'save':
        this.game.save('manual').then(() => toast('Saved.'));
        return;
      case 'load':
        void this.game.loadManual();
        return;
      case 'export':
        return this.game.exportSave();
      case 'import':
        void this.game.importSave();
        return;
      case 'newgame':
        if (confirm('Abandon this run and start a new game?')) this.game.newGame();
        return;
      case 'help':
        return showHelp();
    }
  }

  /** Advance N planning days, stopping at the 15th. Autosaves at each day boundary. */
  private advance(days: number): void {
    if (this.creatorOpen) return;
    const store = this.game.store;
    store.update((st) => {
      for (let i = 0; i < days && st.status === 'playing' && !isBattleDay(st); i++) advanceDay(st);
    });
    this.game.save('autosave');
    if (isBattleDay(this.state)) toast('The 15th has come. Face the Procession when ready.');
  }

  private openCreator(id: number | null): void {
    this.creatorOpen = true;
    this.game.input.enabled = false;
    new MachineCreator(
      this.state,
      id,
      (r) => {
        if (r.cells.length === 0) return 'Place some components first.';
        const res = this.game.store.update((st) => saveBlueprint(st, r.id, r.name, r.cells));
        if (!res.ok) return res.reason;
        this.hud.tab = 'machines';
        this.refresh();
        return null;
      },
      () => {
        this.creatorOpen = false;
        this.game.input.enabled = true;
      },
    );
  }
}

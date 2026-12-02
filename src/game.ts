import type { Application } from 'pixi.js';
import { AssetLibrary } from './engine/assets';
import { Camera } from './engine/camera';
import { Input } from './engine/input';
import { project, tileCenter } from './engine/iso';
import { SeasonGrade } from './engine/shaders';
import { WorldView } from './engine/worldView';
import { SaveManager } from './save/saveManager';
import { BattleScene } from './scenes/battleScene';
import { PlanningScene } from './scenes/planningScene';
import { dateLabel } from './sim/calendar';
import { createInitialState } from './sim/state';
import { Store } from './sim/store';
import type { GameState } from './sim/types';
import { toast } from './ui/dom';
import { showGameOver, showRoleSetup, showTitle } from './ui/menus';
import { bestMonths, recordRun } from './save/records';
import { RELICS } from './data/relics';
import { BALANCE } from './data/balance';

type Mode = 'title' | 'planning' | 'battle';

export class Game {
  readonly store: Store;
  readonly saves: SaveManager;
  readonly view: WorldView;
  readonly camera: Camera;
  readonly input: Input;
  readonly grade = new SeasonGrade();
  private planning: PlanningScene;
  private battle: BattleScene | null = null;
  private mode: Mode = 'title';

  constructor(
    readonly app: Application,
    readonly assets: AssetLibrary,
  ) {
    this.store = new Store(createInitialState('title'));
    this.saves = new SaveManager(document);
    this.view = new WorldView(assets);
    app.stage.addChild(this.view.root, this.view.weatherLayer);
    this.view.setViewport(app.screen.width, app.screen.height);
    app.renderer.on('resize', (w: number, h: number) => this.view.setViewport(w, h));
    this.camera = new Camera(this.view.root, () => ({ w: app.screen.width, h: app.screen.height }));
    this.input = new Input(app.canvas, this.camera);
    this.planning = new PlanningScene(this);
    app.ticker.add((t) => this.tick(Math.min(0.1, t.deltaMS / 1000)));
  }

  get canvas(): HTMLCanvasElement {
    return this.app.canvas;
  }

  private tick(dt: number): void {
    this.input.update(dt);
    if (this.mode === 'battle') this.battle?.update(dt);
    this.camera.update(dt);
    this.view.tick(dt);
  }

  /** Show the world behind the title screen, then offer Continue / New. */
  async boot(): Promise<void> {
    this.loadIntoView(this.store.state);
    this.camera.jumpTo(this.view.center(this.store.state).x, this.view.center(this.store.state).y, 0.8);
    const info = this.saves.continueInfo();
    let label: string | null = null;
    if (info?.hasSave) {
      try {
        const st = await this.saves.load(info.slot);
        if (st) label = dateLabel(st.calendar);
      } catch {
        label = null;
      }
    }
    showTitle({ continueLabel: label, best: bestMonths() }, async (act) => {
      if (act === 'continue') {
        const st = await this.saves.loadContinue().catch(() => null);
        if (st) this.start(st);
        else this.newGame();
      } else if (act === 'import') {
        const ok = await this.importSave();
        if (!ok) this.newGame();
      } else this.newGame();
    });
  }

  newGame(): void {
    const R = BALANCE.roles;
    showRoleSetup(R.total, R.minFighters, R.minEngineers, (roles) => {
      this.start(createInitialState(`hearthfall-${Date.now().toString(36)}`, roles));
      this.save('autosave');
      toast('A new run begins. Open Help (bottom left) for the basics.');
    });
  }

  start(state: GameState): void {
    if (this.mode === 'planning') this.planning.exit();
    if (this.mode === 'battle') this.battle?.exit();
    this.store.replace(state);
    this.loadIntoView(state);
    const gate = state.grid.path[state.grid.path.length - 1];
    const mid = tileCenter(Math.floor((gate[0] + 8) / 2), Math.floor((gate[1] + 6) / 2));
    this.camera.jumpTo(mid.x, mid.y, 0.85);
    this.toPlanning();
  }

  private loadIntoView(state: GameState): void {
    this.view.buildStatic(state);
    this.view.sync(state);
    this.camera.bounds = this.view.bounds(state);
    this.grade.apply(this.view.root, state.calendar.season);
    this.view.setSeason(state.calendar.season);
  }

  toPlanning(): void {
    this.mode = 'planning';
    this.gradedSeason = '';
    this.applySeason();
    this.planning.enter();
  }

  async startBattle(): Promise<void> {
    if (this.mode !== 'planning') return;
    this.planning.exit();
    this.mode = 'battle';
    this.grade.apply(this.view.root, this.store.state.calendar.season, 0.35);
    this.gradedSeason = '';
    this.battle = new BattleScene(this);
    await this.battle.enter();
  }

  private gradedSeason = '';
  /** Re-grade the world and switch weather when the season turns. */
  applySeason(): void {
    const season = this.store.state.calendar.season;
    if (season === this.gradedSeason) return;
    this.gradedSeason = season;
    this.grade.apply(this.view.root, season);
    this.view.setSeason(season);
  }

  gameOver(): void {
    this.toPlanning();
    const st = this.store.state;
    const records = recordRun({ months: st.calendar.monthIndex, seed: st.seed, date: new Date().toISOString().slice(0, 10), relics: st.relics.length, bosses: st.relics.filter((r) => RELICS[r]?.source === 'boss').length });
    showGameOver(st.calendar.monthIndex, records, () => this.newGame());
  }

  focusTile(c: number, r: number): void {
    const p = tileCenter(c, r);
    this.camera.jumpTo(p.x, p.y, Math.max(this.camera.zoom, 1));
  }

  focusWorld(u: number, v: number, zoom: number, snap = false): void {
    const p = project(u, v);
    if (snap) this.camera.jumpTo(p.x, p.y, zoom);
    else this.camera.moveTo(p.x, p.y, zoom);
  }

  async save(slot: 'autosave' | 'manual'): Promise<void> {
    try {
      await this.saves.save(this.store.state, slot);
    } catch (e) {
      console.error(e);
      toast('Saving failed (is storage blocked in this browser?)', 'bad');
    }
  }

  async loadManual(): Promise<void> {
    const st = (await this.saves.load('manual').catch(() => null)) ?? (await this.saves.load('autosave').catch(() => null));
    if (!st) return toast('No save found', 'bad');
    this.start(st);
    toast(`Loaded ${dateLabel(st.calendar)}`);
  }

  exportSave(): void {
    const blob = this.saves.exportBlob(this.store.state);
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    const c = this.store.state.calendar;
    a.download = `fifteenth-y${c.year}-m${c.month + 1}-d${c.day}.f15`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  importSave(): Promise<boolean> {
    return new Promise((resolve) => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = '.f15,application/octet-stream';
      input.onchange = async () => {
        const file = input.files?.[0];
        if (!file) return resolve(false);
        try {
          const st = await this.saves.importBytes(new Uint8Array(await file.arrayBuffer()));
          this.start(st);
          this.save('autosave');
          toast(`Imported ${dateLabel(st.calendar)}`);
          resolve(true);
        } catch (e) {
          toast(`Import failed: ${(e as Error).message}`, 'bad');
          resolve(false);
        }
      };
      input.oncancel = () => resolve(false);
      input.click();
    });
  }
}

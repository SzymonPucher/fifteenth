// UI store: holds the current run and view state, routes player actions to core, notifies views.
import { L } from '../i18n';
import { facilityDef } from '../core/content';
import { dispatch, newGame, ownedFacilities, townUnderAttack, type Action, type Game } from '../core/game';
import { score } from '../core/game';
import { forgetRun, readRun, writeRun } from './saves';

export interface ViewState {
  facility: string;
  selected: number | null; // machine uid
  placing: number | null; // machine uid being placed
  placeAt: { x: number; y: number } | null; // where it is shown before it is confirmed (touch)
  speed: number; // battle speed multiplier, 0 = paused
  tab: 'build' | 'depot' | 'items' | 'market' | 'contracts' | 'log';
  toast: { text: string; tone: 'good' | 'bad' | 'info'; at: number } | null;
  showReport: boolean;
  /** What came of the last event is on screen. */
  showOutcome: boolean;
  hover: { kind: 'enemy' | 'machine'; id: number } | null;
  /** The side panel covers the whole screen (handy on phones). */
  panelFull: boolean;
  /** The map covers everything below the top bar. */
  mapFull: boolean;
  /** Phones: the top bar is folded to one line. */
  barFolded: boolean;
}

type Listener = () => void;

const HS_KEY = 'fifteenth.highscore';
const BAR_KEY = 'fifteenth.barFolded';
/** How long changes may wait before the run is saved, in ms: longer while a wave runs, since then it changes all the time. */
const SAVE_AFTER = 300;
const SAVE_AFTER_IN_WAVE = 5000;

function barWasFolded(): boolean {
  try {
    return localStorage.getItem(BAR_KEY) === '1';
  } catch {
    return false;
  }
}

export interface HighScore {
  months: number;
  waves: number;
  facility: string;
  date: string;
}

export class Store {
  game: Game | null = null;
  view: ViewState = { facility: '', selected: null, placing: null, placeAt: null, speed: 1, tab: 'build', toast: null, showReport: false, showOutcome: false, hover: null, panelFull: false, mapFull: false, barFolded: barWasFolded() };
  private listeners: Listener[] = [];
  private pending = false;
  version = 0;
  private saveTimer = 0;
  private warned = false;

  start(seed: number, facility: string): void {
    this.game = newGame(seed, facility, { recordFx: true });
    this.view = { ...this.view, facility, selected: null, placing: null, placeAt: null, speed: 1, tab: 'build', showReport: false, showOutcome: false, panelFull: false, mapFull: false };
    this.changed();
    this.saveSoon();
  }

  /** Go on with the saved run. */
  resume(): boolean {
    const saved = readRun();
    if (!saved || saved === 'unreadable') return false;
    const { game, view } = saved;
    this.game = game;
    const facility = view.facility ?? (ownedFacilities(game)[0]?.id || game.startFacility);
    this.view = { ...this.view, speed: 1, tab: 'build', showReport: false, showOutcome: false, ...view, facility, selected: null, placing: null, placeAt: null, hover: null, panelFull: false, mapFull: false };
    this.followWave();
    this.changed();
    return true;
  }

  /** Back to the title. The run stays saved; false, and nothing happens, if this browser cannot keep it. */
  leave(): boolean {
    if (!this.saveNow()) return false;
    this.game = null;
    this.changed();
    return true;
  }

  /** Save the run now. A finished one is not kept. Returns false if this browser does not keep it. */
  saveNow(): boolean {
    clearTimeout(this.saveTimer);
    this.saveTimer = 0;
    if (!this.game) return true;
    if (this.game.phase === 'gameover') {
      forgetRun();
      return true;
    }
    return writeRun(this.game, this.view);
  }

  /** Save if something changed since the last time; for when the page is about to go away. */
  flush(): void {
    if (this.saveTimer) this.saveNow();
  }

  private saveSoon(): void {
    if (this.saveTimer || !this.game) return;
    this.saveTimer = window.setTimeout(() => {
      if (this.saveNow() || this.warned) return;
      this.warned = true;
      this.toast(L('This browser does not keep saved games: the run is lost when you close it', 'Ta przeglądarka nie zachowuje zapisów: gra przepadnie po zamknięciu'), 'bad');
    }, this.game.phase === 'battle' ? SAVE_AFTER_IN_WAVE : SAVE_AFTER);
  }

  /** During a wave the view stays on the town it has come to. */
  private followWave(): void {
    const facility = townUnderAttack(this.game!);
    if (facility && facility !== this.view.facility) Object.assign(this.view, { facility, selected: null, placing: null, placeAt: null, hover: null });
  }

  act(a: Action, quiet = false): boolean {
    if (!this.game) return false;
    const townBefore = townUnderAttack(this.game);
    const phaseBefore = this.game.phase;
    const r = dispatch(this.game, a);
    if (r.ok) this.saveSoon();
    if (!r.ok && !quiet) this.toast(r.error ?? L('Not possible', 'Nie da się'), 'bad');
    if (this.game.phase !== phaseBefore && phaseBefore === 'battle') {
      this.view.showReport = true;
      this.view.speed = Math.max(1, this.view.speed);
      if (this.game.phase === 'gameover') this.saveHighScore();
      this.saveNow(); // a wave's end is not left to the slow timer
    }
    if (a.type === 'chooseEvent' && r.ok) {
      // A story tells what happened; an everyday event only says what it brought.
      const o = this.game.outcome;
      this.view.showOutcome = !!o?.text;
      if (o && !o.text && o.lines.length) this.toast(o.lines.map((l) => l.text).join(' '), o.lines.some((l) => l.tone === 'bad') ? 'bad' : 'good');
    }
    // Keep the view on a living facility
    if (this.game.facilities[this.view.facility] && !this.game.facilities[this.view.facility].alive) {
      const alive = ownedFacilities(this.game);
      if (alive.length) Object.assign(this.view, { facility: alive[0].id, selected: null, placing: null, placeAt: null });
    }
    this.followWave();
    const town = townUnderAttack(this.game);
    if (town && townBefore && town !== townBefore) {
      const [was, next] = [facilityDef(townBefore).name, facilityDef(town).name];
      if (this.game.battles[townBefore].fell) this.toast(L(`${was} fell. The next wave comes to ${next}.`, `${was}: placówka upadła. Następna fala: ${next}.`), 'bad');
      else this.toast(L(`${was} held. The next wave comes to ${next}.`, `${was}: obrona udana. Następna fala: ${next}.`), 'good');
    }
    if (a.type !== 'tick') this.changed();
    else this.changedSoon();
    return r.ok;
  }

  toast(text: string, tone: 'good' | 'bad' | 'info' = 'info'): void {
    this.view.toast = { text, tone, at: performance.now() };
    this.changed();
  }

  set(v: Partial<ViewState>): void {
    const town = this.game && townUnderAttack(this.game);
    if (town && v.facility && v.facility !== town) {
      this.toast(L(`The view stays on ${facilityDef(town).name} until its wave is over`, `Widok zostaje do końca fali tutaj: ${facilityDef(town).name}`));
      return;
    }
    // Placing a machine happens on the map, so a full-screen panel steps aside.
    if (v.placing != null) v = { ...v, panelFull: false };
    // Another machine, or none, starts without a chosen spot.
    if ('placing' in v && !v.placeAt) v = { ...v, placeAt: null };
    // The map and the panel cannot both be full screen, and opening a tab brings the panel back.
    if (v.panelFull || v.tab) v = { ...v, mapFull: false };
    else if (v.mapFull) v = { ...v, panelFull: false };
    Object.assign(this.view, v);
    this.changed();
    this.saveSoon();
  }

  foldBar(folded: boolean): void {
    try {
      localStorage.setItem(BAR_KEY, folded ? '1' : '0');
    } catch {
      /* storage unavailable */
    }
    this.set({ barFolded: folded });
  }

  subscribe(l: Listener): () => void {
    this.listeners.push(l);
    return () => (this.listeners = this.listeners.filter((x) => x !== l));
  }

  changed(): void {
    this.version++;
    for (const l of this.listeners) l();
  }

  /** Coalesce frequent updates (battle ticks) into one per frame. */
  changedSoon(): void {
    if (this.pending) return;
    this.pending = true;
    requestAnimationFrame(() => {
      this.pending = false;
      this.changed();
    });
  }

  highScore(): HighScore | null {
    try {
      const raw = localStorage.getItem(HS_KEY);
      return raw ? (JSON.parse(raw) as HighScore) : null;
    } catch {
      return null;
    }
  }

  saveHighScore(g = this.game): void {
    if (!g) return;
    const s = score(g);
    const prev = this.highScore();
    if (!prev || s.months > prev.months || (s.months === prev.months && s.waves > prev.waves)) {
      try {
        localStorage.setItem(HS_KEY, JSON.stringify({ months: s.months, waves: s.waves, facility: g.startFacility, date: new Date().toISOString().slice(0, 10) }));
      } catch {
        /* storage unavailable */
      }
    }
  }
}

export const store = new Store();

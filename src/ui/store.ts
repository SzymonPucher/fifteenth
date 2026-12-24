// UI store: holds the current run and view state, routes player actions to core, notifies views.
import { L } from '../i18n';
import { dispatch, newGame, ownedFacilities, type Action, type Game } from '../core/game';
import { score } from '../core/game';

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

  start(seed: number, facility: string): void {
    this.game = newGame(seed, facility, { recordFx: true });
    this.view = { ...this.view, facility, selected: null, placing: null, placeAt: null, speed: 1, tab: 'build', showReport: false, showOutcome: false, panelFull: false, mapFull: false };
    this.changed();
  }

  act(a: Action, quiet = false): boolean {
    if (!this.game) return false;
    const phaseBefore = this.game.phase;
    const r = dispatch(this.game, a);
    if (!r.ok && !quiet) this.toast(r.error ?? L('Not possible', 'Nie da się'), 'bad');
    if (this.game.phase !== phaseBefore && phaseBefore === 'battle') {
      this.view.showReport = true;
      this.view.speed = Math.max(1, this.view.speed);
      if (this.game.phase === 'gameover') this.saveHighScore();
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
      if (alive.length) this.view.facility = alive[0].id;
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
    // Placing a machine happens on the map, so a full-screen panel steps aside.
    if (v.placing != null) v = { ...v, panelFull: false };
    // Another machine, or none, starts without a chosen spot.
    if ('placing' in v && !v.placeAt) v = { ...v, placeAt: null };
    // The map and the panel cannot both be full screen, and opening a tab brings the panel back.
    if (v.panelFull || v.tab) v = { ...v, mapFull: false };
    else if (v.mapFull) v = { ...v, panelFull: false };
    Object.assign(this.view, v);
    this.changed();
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

  saveHighScore(): void {
    if (!this.game) return;
    const s = score(this.game);
    const prev = this.highScore();
    if (!prev || s.months > prev.months || (s.months === prev.months && s.waves > prev.waves)) {
      try {
        localStorage.setItem(HS_KEY, JSON.stringify({ months: s.months, waves: s.waves, facility: this.game.startFacility, date: new Date().toISOString().slice(0, 10) }));
      } catch {
        /* storage unavailable */
      }
    }
  }
}

export const store = new Store();

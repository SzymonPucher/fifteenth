// The current run, kept in this browser: written shortly after every change and when the page is left.
import { loadGame, saveGame } from '../core/save';
import type { Game } from '../core/game';
import type { ViewState } from './store';

const RUN_KEY = 'fifteenth.run';
const VIEW_KEY = 'fifteenth.run.view';

/** What was on screen, so that a report or a story that was not read yet is still there. */
export type SavedView = Pick<ViewState, 'facility' | 'speed' | 'tab' | 'showReport' | 'showOutcome'>;

/** Returns false if this browser does not keep it. */
export function writeRun(g: Game, v: ViewState): boolean {
  try {
    const view: SavedView = { facility: v.facility, speed: v.speed, tab: v.tab, showReport: v.showReport, showOutcome: v.showOutcome };
    localStorage.setItem(RUN_KEY, saveGame(g));
    localStorage.setItem(VIEW_KEY, JSON.stringify(view));
    return true;
  } catch {
    return false;
  }
}

/** The saved run; 'unreadable' if there is one that this version of the game cannot go on with. */
export function readRun(): { game: Game; view: Partial<SavedView> } | 'unreadable' | null {
  try {
    const text = localStorage.getItem(RUN_KEY);
    if (!text) return null;
    const game = loadGame(text);
    if (!game) return 'unreadable';
    const view = JSON.parse(localStorage.getItem(VIEW_KEY) ?? '{}') as Partial<SavedView>;
    return { game, view: view.facility && game.facilities[view.facility]?.owned ? view : {} };
  } catch {
    return null;
  }
}

export function forgetRun(): void {
  try {
    localStorage.removeItem(RUN_KEY);
    localStorage.removeItem(VIEW_KEY);
  } catch {
    /* storage unavailable */
  }
}

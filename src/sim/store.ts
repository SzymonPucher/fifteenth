import type { GameState } from './types';

type Listener = (state: GameState) => void;

/**
 * Minimal observable store. The GameState is plain serializable data; UI and
 * scenes subscribe, actions mutate through `update` which then notifies.
 */
export class Store {
  private listeners = new Set<Listener>();
  constructor(private _state: GameState) {}

  get state(): GameState {
    return this._state;
  }

  replace(state: GameState): void {
    this._state = state;
    this.emit();
  }

  update<T>(fn: (state: GameState) => T): T {
    const r = fn(this._state);
    this.emit();
    return r;
  }

  subscribe(fn: Listener): () => void {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }

  emit(): void {
    for (const l of this.listeners) l(this._state);
  }
}

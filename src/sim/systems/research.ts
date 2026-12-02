import { RESEARCH, RESEARCH_BY_ID } from '../../data/research';
import { COMPONENTS } from '../../data/components';
import { BUILDINGS } from '../../data/buildings';
import { BLOCKADES } from '../../data/blockades';
import { GEAR, VEHICLES } from '../../data/vehicles';
import { log } from '../state';
import type { GameState } from '../types';
import { effectiveHeadcount, laborMultiplier } from '../work';

export function isResearched(state: GameState, id: string | undefined): boolean {
  return !id || state.research.completed.includes(id);
}

export function availableResearch(state: GameState): string[] {
  return RESEARCH.filter((r) => !state.research.completed.includes(r.id) && r.requires.every((q) => state.research.completed.includes(q))).map((r) => r.id);
}

export function isComponentUnlocked(state: GameState, componentId: string): boolean {
  const def = COMPONENTS.find((c) => c.id === componentId);
  return !!def && isResearched(state, def.research);
}

export function completeResearch(state: GameState, id: string, how: string): void {
  if (state.research.completed.includes(id)) return;
  state.research.completed.push(id);
  if (state.research.current === id) state.research.current = availableResearch(state)[0] ?? null;
  const unlocked = [
    ...COMPONENTS.filter((c) => c.research === id).map((c) => c.name),
    ...Object.values(BUILDINGS).filter((b) => b.research === id).map((b) => b.name),
  ];
  log(state, `${how}: ${RESEARCH_BY_ID[id].name}${unlocked.length ? ` (unlocks ${unlocked.join(', ')})` : ''}.`, 'good');
}

/** What a project unlocks, by name. */
export function researchUnlocks(id: string): string[] {
  return [
    ...COMPONENTS.filter((c) => c.research === id).map((c) => c.name),
    ...Object.values(BUILDINGS).filter((b) => b.research === id).map((b) => b.name),
    ...Object.values(VEHICLES).filter((v) => v.research === id).map((v) => v.name),
    ...Object.values(GEAR).filter((g) => g.research === id).map((g) => g.name),
    ...Object.values(BLOCKADES).filter((b) => b.research === id).map((b) => b.name),
  ];
}

export function addResearchWork(state: GameState, id: string, work: number): void {
  const r = state.research;
  r.progress[id] = Math.round(((r.progress[id] ?? 0) + work) * 100) / 100;
  if (r.progress[id] >= RESEARCH_BY_ID[id].work) completeResearch(state, id, 'Research complete');
}

export function researchSystem(state: GameState): void {
  const r = state.research;
  if (!r.current || r.completed.includes(r.current)) r.current = availableResearch(state)[0] ?? null;
  if (!r.current) return;
  const work = effectiveHeadcount(state.population.assign.research) * laborMultiplier(state) * (state.relics.includes('reeve_lantern') ? 1.2 : 1);
  if (work > 0) addResearchWork(state, r.current, work);
}

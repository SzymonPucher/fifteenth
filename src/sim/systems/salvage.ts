import { BALANCE } from '../../data/balance';
import { COMPONENTS, COMPONENT_BY_ID } from '../../data/components';
import { RESEARCH_BY_ID } from '../../data/research';
import { dateLabel } from '../calendar';
import { chance, pick, weightedPick } from '../rng';
import { log, newId } from '../state';
import type { GameState, SalvageItem, SalvageKind } from '../types';
import { addResearchWork, availableResearch, completeResearch } from './research';
import { isSalvageDay } from './population';

/** Days 16-17: Fighters comb the battlefield. Each searcher may turn something up. */
export function salvageSystem(state: GameState): void {
  if (!isSalvageDay(state)) return;
  const searchers = Math.min(state.population.assign.salvage, state.population.fighters);
  let found = 0;
  for (let i = 0; i < searchers; i++) {
    if (state.salvage.pool < BALANCE.salvage.pointsPerItem / 2) break;
    if (!chance(state, BALANCE.salvage.findChancePerSearcher)) continue;
    state.salvage.pool = Math.max(0, state.salvage.pool - BALANCE.salvage.pointsPerItem);
    const item = rollItem(state);
    if (item) {
      state.salvageInbox.push(item);
      found++;
    }
  }
  if (searchers > 0) log(state, found ? `The search party brought back ${found} find(s).` : 'The search party found only splinters today.', found ? 'good' : 'info');
}

function rollItem(state: GameState): SalvageItem | null {
  const avail = availableResearch(state);
  const kind = weightedPick<SalvageKind>(state, [
    { item: 'component', weight: 6 },
    { item: 'accelerant', weight: avail.length ? 3 : 0 },
    { item: 'discovery', weight: avail.length ? 1 : 0 },
  ]);
  const foundOn = dateLabel(state.calendar);
  if (kind === 'component') {
    const c = pick(state, COMPONENTS);
    return { id: newId(state), kind, ref: c.id, label: `Intact ${c.name}`, foundOn };
  }
  const r = pick(state, avail);
  if (kind === 'accelerant') return { id: newId(state), kind, ref: r, label: `Notes towards ${RESEARCH_BY_ID[r].name}`, foundOn };
  return { id: newId(state), kind, ref: r, label: `Strange mechanism (reveals ${RESEARCH_BY_ID[r].name})`, foundOn };
}

export function claimSalvage(state: GameState, itemId: number): void {
  const item = state.salvageInbox.find((i) => i.id === itemId);
  if (!item) return;
  state.salvageInbox = state.salvageInbox.filter((i) => i !== item);
  if (item.kind === 'component') {
    state.componentInventory[item.ref] = (state.componentInventory[item.ref] ?? 0) + 1;
    log(state, `${COMPONENT_BY_ID[item.ref].name} added to the parts store (usable in any blueprint, saves materials).`, 'good');
  } else if (item.kind === 'accelerant') {
    if (!state.research.completed.includes(item.ref)) addResearchWork(state, item.ref, BALANCE.salvage.accelerantWork);
    log(state, `Engineers study the notes: +${BALANCE.salvage.accelerantWork} progress on ${RESEARCH_BY_ID[item.ref].name}.`, 'good');
  } else {
    completeResearch(state, item.ref, 'Disassembled a find');
  }
}

export function discardSalvage(state: GameState, itemId: number): void {
  state.salvageInbox = state.salvageInbox.filter((i) => i.id !== itemId);
}

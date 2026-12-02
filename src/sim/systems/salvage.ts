import { BALANCE } from '../../data/balance';
import { COMPONENTS, COMPONENT_BY_ID } from '../../data/components';
import { ENEMIES } from '../../data/enemies';
import type { ItemId, Materials } from '../../data/items';
import { RELICS, SEARCH_RELICS } from '../../data/relics';
import { RESEARCH_BY_ID } from '../../data/research';
import { dateLabel } from '../calendar';
import { chance, pick, weightedPick } from '../rng';
import { log, newId } from '../state';
import type { GameState, SalvageFocus, SalvageItem, SalvageKind } from '../types';
import { addResearchWork, availableResearch, completeResearch } from './research';
import { isSalvageDay } from './population';
import { costLabel } from './factory';

/** How a search focus tilts what the party brings home. */
export const FOCUS: Record<SalvageFocus, { name: string; description: string; weights: Record<'component' | 'accelerant' | 'discovery' | 'materials', number> }> = {
  parts: { name: 'Machine parts', description: 'Comb the wreckage for intact components.', weights: { component: 8, accelerant: 2, discovery: 0.6, materials: 2 } },
  knowledge: { name: 'Knowledge', description: 'Study the dead: notes and strange mechanisms that push research.', weights: { component: 2, accelerant: 7, discovery: 2, materials: 1 } },
  scrap: { name: 'Scrap', description: 'Strip everything for raw iron, steel and parts.', weights: { component: 2, accelerant: 1, discovery: 0.3, materials: 8 } },
};

export function findChance(state: GameState): number {
  return BALANCE.salvage.findChancePerSearcher * (state.research.completed.includes('salvage_rigs') ? 1.5 : 1);
}

export function accelerantWork(state: GameState): number {
  return BALANCE.salvage.accelerantWork * (state.research.completed.includes('field_lab') ? 2 : 1);
}

/** Days 16-17: Fighters comb the battlefield. Each searcher may turn something up. */
export function salvageSystem(state: GameState): void {
  if (!isSalvageDay(state)) return;
  const searchers = Math.min(state.population.assign.salvage, state.population.fighters);
  let found = 0;
  for (let i = 0; i < searchers; i++) {
    if (state.salvage.pool < BALANCE.salvage.pointsPerItem / 2) break;
    if (!chance(state, findChance(state))) continue;
    state.salvage.pool = Math.max(0, state.salvage.pool - BALANCE.salvage.pointsPerItem);
    const item = rollItem(state);
    if (item) {
      state.salvageInbox.push(item);
      found++;
    }
  }
  if (searchers > 0) log(state, found ? `The search party brought back ${found} find(s).` : 'The search party found only splinters today.', found ? 'good' : 'info');
}

/** A component, biased towards what the killed creatures carried. */
function rollComponent(state: GameState): string {
  const killed = Object.entries(state.salvage.killed ?? {}).filter(([id]) => ENEMIES[id]?.drops?.length);
  if (killed.length && chance(state, BALANCE.salvage.dropBias)) {
    const enemy = weightedPick(state, killed.map(([id, n]) => ({ item: id, weight: n * (ENEMIES[id].salvage || 1) })));
    return pick(state, ENEMIES[enemy].drops!);
  }
  return pick(state, COMPONENTS).id;
}

function rollMaterials(state: GameState): Materials {
  const m = state.calendar.monthIndex;
  const mats: Materials = { iron: 4 + Math.floor(m * 0.8) + (chance(state, 0.5) ? 3 : 0) };
  if (m >= 2 || chance(state, 0.3)) mats.parts = 1 + Math.floor(m / 3) + (chance(state, 0.5) ? 1 : 0);
  if (m >= 4 && chance(state, 0.6)) mats.steel = 1 + Math.floor(m / 4);
  if (chance(state, 0.3)) mats.wood = 6 + m;
  return mats;
}

function rollItem(state: GameState): SalvageItem | null {
  const avail = availableResearch(state);
  const foundOn = dateLabel(state.calendar);
  const owned = new Set(state.relics);
  const relicsLeft = SEARCH_RELICS.filter((r) => !owned.has(r) && !state.salvageInbox.some((i) => i.kind === 'relic' && i.ref === r));
  if (state.calendar.monthIndex >= 3 && relicsLeft.length && chance(state, BALANCE.salvage.relicChance)) {
    const id = pick(state, relicsLeft);
    return { id: newId(state), kind: 'relic', ref: id, label: RELICS[id].name, foundOn };
  }
  const w = FOCUS[state.salvage.focus ?? 'parts'].weights;
  const discoveryBoost = state.research.completed.includes('field_lab') ? 1.5 : 1;
  const kind = weightedPick<SalvageKind>(state, [
    { item: 'component', weight: w.component },
    { item: 'accelerant', weight: avail.length ? w.accelerant : 0 },
    { item: 'discovery', weight: avail.length ? w.discovery * discoveryBoost : 0 },
    { item: 'materials', weight: w.materials },
  ]);
  if (kind === 'component') {
    const id = rollComponent(state);
    return { id: newId(state), kind, ref: id, label: `Intact ${COMPONENT_BY_ID[id].name}`, foundOn };
  }
  if (kind === 'materials') {
    const materials = rollMaterials(state);
    return { id: newId(state), kind, ref: 'scrap', label: `Scrap cache (${costLabel(materials)})`, materials, foundOn };
  }
  const r = pick(state, avail);
  if (kind === 'accelerant') return { id: newId(state), kind, ref: r, label: `Notes towards ${RESEARCH_BY_ID[r].name}`, foundOn };
  return { id: newId(state), kind, ref: r, label: `Strange mechanism (reveals ${RESEARCH_BY_ID[r].name})`, foundOn };
}

/** A fallen boss always leaves its relic (or, if the town has it already, a rich cache). */
export function bossTrophy(state: GameState, bossId: string): void {
  const def = ENEMIES[bossId];
  const foundOn = dateLabel(state.calendar);
  if (def?.relic && !state.relics.includes(def.relic) && !state.salvageInbox.some((i) => i.ref === def.relic)) {
    state.salvageInbox.push({ id: newId(state), kind: 'relic', ref: def.relic, label: RELICS[def.relic].name, foundOn });
    log(state, `${def.name} fell. Its ${RELICS[def.relic].name} lies on the road (Salvage tab).`, 'good');
    return;
  }
  const m = state.calendar.monthIndex;
  const materials: Materials = { iron: 12 + m * 2, steel: 2 + Math.floor(m / 2), parts: 3 + Math.floor(m / 2) };
  state.salvageInbox.push({ id: newId(state), kind: 'materials', ref: 'trophy', label: `${def?.name ?? 'Boss'}’s hoard (${costLabel(materials)})`, materials, foundOn });
  log(state, `${def?.name ?? 'The boss'} fell, leaving a hoard of metal (Salvage tab).`, 'good');
}

export function claimSalvage(state: GameState, itemId: number): void {
  const item = state.salvageInbox.find((i) => i.id === itemId);
  if (!item) return;
  state.salvageInbox = state.salvageInbox.filter((i) => i !== item);
  if (item.kind === 'component') {
    state.componentInventory[item.ref] = (state.componentInventory[item.ref] ?? 0) + 1;
    log(state, `${COMPONENT_BY_ID[item.ref].name} added to the parts store (usable in any blueprint, saves materials).`, 'good');
  } else if (item.kind === 'accelerant') {
    const work = accelerantWork(state);
    if (!state.research.completed.includes(item.ref)) addResearchWork(state, item.ref, work);
    log(state, `Engineers study the notes: +${work} progress on ${RESEARCH_BY_ID[item.ref].name}.`, 'good');
  } else if (item.kind === 'discovery') {
    completeResearch(state, item.ref, 'Disassembled a find');
  } else if (item.kind === 'materials') {
    for (const [k, v] of Object.entries(item.materials ?? {}) as [ItemId, number][]) state.stock[k] = (state.stock[k] ?? 0) + v;
    log(state, `Hauled the scrap to the depot: ${costLabel(item.materials ?? {})}.`, 'good');
  } else if (item.kind === 'relic') {
    gainRelic(state, item.ref);
  }
}

export function gainRelic(state: GameState, id: string): void {
  if (state.relics.includes(id)) return;
  state.relics.push(id);
  if (id === 'antler_crown') {
    state.hearth.max += 25;
    state.hearth.integrity = state.hearth.max;
  }
  log(state, `Relic: ${RELICS[id].name}. ${RELICS[id].description}`, 'good');
}

export function discardSalvage(state: GameState, itemId: number): void {
  state.salvageInbox = state.salvageInbox.filter((i) => i.id !== itemId);
}

export function setSalvageFocus(state: GameState, focus: SalvageFocus): void {
  state.salvage.focus = focus;
}

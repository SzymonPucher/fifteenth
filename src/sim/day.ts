import { BALANCE } from '../data/balance';
import { SEASONS } from '../data/seasons';
import { dateLabel, nextDay } from './calendar';
import { log } from './state';
import { applyBattleOutcome, createBattle, runBattleToEnd, type BattleSim } from './systems/battle';
import { factorySystem } from './systems/factory';
import { blockadeHp, ordersSystem, scheduleSystem } from './systems/orders';
import { dampSystem } from './systems/munitions';
import { foodSystem, schoolSystem } from './systems/population';
import { scoutingSystem } from './systems/scouting';
import { BLOCKADES } from '../data/blockades';
import { setOccupancy } from './grid';
import { researchSystem } from './systems/research';
import { salvageSystem } from './systems/salvage';
import type { GameState } from './types';
import { normalizeAssignments } from './work';
import { revealWaves } from './waves';

export function isBattleDay(state: GameState): boolean {
  return state.calendar.day === BALANCE.schedule.battleDay;
}

/**
 * Resolve one planning day in place. Systems run in a fixed order so the result
 * is a pure function of the state (all randomness comes from state.rngState).
 * On the 15th the battle must be resolved instead (see resolveBattleDay).
 */
export function advanceDay(state: GameState): void {
  if (state.status !== 'playing') return;
  if (isBattleDay(state)) {
    resolveBattleDay(state);
    return;
  }
  normalizeAssignments(state);
  foodSystem(state, false);
  factorySystem(state);
  researchSystem(state);
  ordersSystem(state);
  dampSystem(state);
  salvageSystem(state);
  schoolSystem(state);
  scoutingSystem(state);
  state.hearth.integrity = Math.min(state.hearth.max, state.hearth.integrity + 1);
  endOfDay(state);
}

/** Day 15: engineers rest, fighters defend, the battle plays out. */
export function beginBattle(state: GameState): BattleSim {
  return createBattle(state);
}

export function finishBattleDay(state: GameState, sim: BattleSim): void {
  normalizeAssignments(state);
  foodSystem(state, true);
  schoolSystem(state);
  scoutingSystem(state);
  applyBattleOutcome(state, sim);
  if (state.status === 'playing') {
    if (state.salvage.pool > 0) log(state, `The field is strewn with remains (${state.salvage.pool} salvage). Assign Fighters to search on days 16–17.`, 'info');
    scheduleSystem(state);
  }
}

export function resolveBattleDay(state: GameState): BattleSim {
  const sim = beginBattle(state);
  runBattleToEnd(sim);
  finishBattleDay(state, sim);
  return sim;
}

function endOfDay(state: GameState): void {
  const prevDay = state.calendar.day;
  const newMonth = nextDay(state.calendar);
  const day = state.calendar.day;
  if (newMonth) {
    state.salvage.pool = 0;
    seasonalBlockades(state);
    revealWaves(state);
    const w = state.revealedWaves[0];
    log(state, `${dateLabel(state.calendar)}. ${SEASONS[state.calendar.season].name}. Scouts report ${w.total} of the Procession gathering for the 15th.`, 'info');
  }
  if (prevDay === 10) log(state, 'Day 11: heavy transport deadline for 3-day assemblies.', 'warn');
  if (day === 14) log(state, 'Eve of the battle: engineers will hand over to the Fighters tonight.', 'warn');
  if (day === BALANCE.schedule.battleDay) log(state, 'The Fifteenth. The Procession is coming down the valley.', 'bad');
  scheduleSystem(state);
}

/** Season change: ice melts, wet logs swell. Max HP follows the season. */
function seasonalBlockades(state: GameState): void {
  for (const b of state.blockades) {
    const max = blockadeHp(state, b.type);
    if (max <= 0) {
      setOccupancy(state.grid, [b.tile], 0);
      log(state, `The ${BLOCKADES[b.type].name} melted away.`, 'warn');
      b.hp = 0;
      continue;
    }
    const frac = b.hp / Math.max(1, b.maxHp);
    b.maxHp = max;
    b.hp = Math.round(max * frac);
  }
  state.blockades = state.blockades.filter((b) => b.hp > 0);
}

/** Advance until the battle day (does not start the battle). */
export function advanceToBattle(state: GameState, maxDays = 40): void {
  for (let i = 0; i < maxDays && state.status === 'playing' && !isBattleDay(state); i++) advanceDay(state);
}

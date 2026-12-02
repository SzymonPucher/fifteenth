import { BALANCE } from '../../data/balance';
import { RESEARCH_BY_ID } from '../../data/research';
import { SEASONS } from '../../data/seasons';
import { log } from '../state';
import type { GameState } from '../types';
import { normalizeAssignments } from '../work';

export function isSalvageDay(state: GameState): boolean {
  return BALANCE.schedule.salvageDays.includes(state.calendar.day) && state.salvage.pool > 0;
}

export function farmersToday(state: GameState, battleDay: boolean): number {
  if (battleDay) return 0; // everyone defends on the 15th
  const p = state.population;
  const salvage = isSalvageDay(state) ? p.assign.salvage : 0;
  return Math.max(0, p.fighters - p.assign.labor - salvage);
}

export function dailyFoodProduction(state: GameState, battleDay = false): number {
  const mult = SEASONS[state.calendar.season].farming * (state.research.completed.includes('farming2') ? 1.25 : 1);
  return Math.round(farmersToday(state, battleDay) * BALANCE.food.perFarmer * mult * 10) / 10;
}

export function dailyFoodConsumption(state: GameState): number {
  const p = state.population;
  const people = p.fighters + p.engineers + p.scouts;
  return people * BALANCE.food.perPerson + p.scouts * BALANCE.food.scoutProvision;
}

/** Food system: farming vs. mouths + scout provisions. Shortfall -> starvation -> losses. */
export function foodSystem(state: GameState, battleDay: boolean): void {
  const produced = dailyFoodProduction(state, battleDay);
  const consumed = dailyFoodConsumption(state);
  const f = state.food;
  f.producedLastDay = produced;
  f.consumedLastDay = consumed;
  f.stock = Math.round((f.stock + produced - consumed) * 10) / 10;
  const p = state.population;
  if (f.stock < 0) {
    f.stock = 0;
    p.starvingDays += 1;
    log(state, `Food ran out. Work slows to half pace (day ${p.starvingDays} of hunger).`, 'bad');
    if (p.starvingDays >= BALANCE.food.starvationDaysBeforeLoss) {
      // lose a person from the largest pool
      const pools = (['fighters', 'engineers', 'scouts'] as const).slice().sort((a, b) => p[b] - p[a]);
      const pool = pools[0];
      if (p[pool] > 0) {
        p[pool] -= 1;
        log(state, `A ${pool.slice(0, -1)} succumbed to hunger.`, 'bad');
        normalizeAssignments(state);
      }
    }
  } else {
    if (p.starvingDays > 0) log(state, 'The granary holds again. Hunger eases.', 'good');
    p.starvingDays = 0;
  }
  // Slow growth when well fed
  if (f.stock >= BALANCE.food.growthSurplusThreshold && produced > consumed) {
    p.growthCounter += 1;
    if (p.growthCounter >= BALANCE.food.growthEveryDays) {
      p.growthCounter = 0;
      p.fighters += 1;
      log(state, 'A newcomer walks in from the valley road and joins the Fighters.', 'good');
    }
  }
}

export function researchUnlocks(id: string): string {
  return RESEARCH_BY_ID[id]?.name ?? id;
}

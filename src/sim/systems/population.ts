import { BALANCE } from '../../data/balance';
import { RESEARCH_BY_ID } from '../../data/research';
import { SEASONS } from '../../data/seasons';
import { log, newId } from '../state';
import type { ActionResult } from './factory';
import type { GameState, Role } from '../types';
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

/** Everyone at home eats from the granary: the three pools plus residents at school. Scouts in the field live on their provisions. */
export function dailyFoodConsumption(state: GameState): number {
  const p = state.population;
  const students = p.school.reduce((n, e) => n + e.count, 0);
  const people = p.fighters + p.engineers + homeScouts(state) + students;
  return people * BALANCE.food.perPerson;
}

export function scoutsAway(state: GameState): number {
  return state.scouts.expeditions.reduce((n, e) => n + e.scouts, 0);
}

export function homeScouts(state: GameState): number {
  return Math.max(0, state.population.scouts - scoutsAway(state));
}

export function dailySpoilage(state: GameState): number {
  const over = state.food.stock - BALANCE.food.spoilageSafe;
  if (over <= 0) return 0;
  const rate = BALANCE.food.spoilagePerDay * (state.research.completed.includes('cellars') ? 1 / 3 : 1);
  return Math.round(over * rate * 10) / 10;
}

/** Food system: farming vs. mouths + scout provisions. Shortfall -> starvation -> losses. */
export function foodSystem(state: GameState, battleDay: boolean): void {
  const produced = dailyFoodProduction(state, battleDay);
  const consumed = dailyFoodConsumption(state);
  const f = state.food;
  f.producedLastDay = produced;
  f.consumedLastDay = consumed;
  const spoiled = dailySpoilage(state);
  f.stock = Math.round((f.stock + produced - consumed - spoiled) * 10) / 10;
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

/** Reskilling: residents leave their pool for 3 months, then join the new one. */
export function enrollSchool(state: GameState, from: Role, to: Role, count: number): ActionResult {
  const p = state.population;
  if (from === to) return { ok: false, reason: 'Pick a different role' };
  const available = from === 'scouts' ? homeScouts(state) : p[from];
  if (count < 1 || count > available) return { ok: false, reason: `Only ${available} available` };
  if (from === 'fighters' && p.fighters - count < 1) return { ok: false, reason: 'Keep at least one Fighter' };
  p[from] -= count;
  p.school.push({ id: newId(state), from, to, count, daysLeft: BALANCE.school.days });
  normalizeAssignments(state);
  log(state, `${count} ${from} went to school to become ${to} (${BALANCE.school.days} days).`);
  return { ok: true };
}

export function schoolSystem(state: GameState): void {
  const p = state.population;
  for (const e of p.school) {
    e.daysLeft -= 1;
    if (e.daysLeft <= 0) {
      p[e.to] += e.count;
      log(state, `${e.count} graduate(s) joined the ${e.to}.`, 'good');
    }
  }
  p.school = p.school.filter((e) => e.daysLeft > 0);
}

export function researchUnlocks(id: string): string {
  return RESEARCH_BY_ID[id]?.name ?? id;
}

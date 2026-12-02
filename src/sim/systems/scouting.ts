import { BALANCE } from '../../data/balance';
import { hasRelic, log, newId } from '../state';
import { chance } from '../rng';
import type { GameState } from '../types';
import { revealWaves } from '../waves';
import type { ActionResult } from './factory';
import { homeScouts } from './population';

const S = BALANCE.scouting;

export function provisionPerDay(state: GameState): number {
  return S.perScoutPerDay * (state.research.completed.includes('hunting') ? 0.5 : 1);
}

/** Days out and months revealed for an expedition of `scouts` carrying `provisions` food. */
export function planExpedition(state: GameState, scouts: number, provisions: number): { duration: number; reach: number } {
  if (scouts <= 0) return { duration: 0, reach: 0 };
  const duration = Math.floor(provisions / (scouts * provisionPerDay(state)));
  let reach = Math.floor((duration / S.daysPerMonthOfReach) * (1 + S.extraScoutReach * (scouts - 1)));
  if (reach >= 1 && hasRelic(state, 'surveyors_chain')) reach += 1;
  return { duration, reach: Math.min(S.maxReach, reach) };
}

export function launchExpedition(state: GameState, scouts: number, provisions: number): ActionResult {
  if (scouts < 1 || scouts > homeScouts(state)) return { ok: false, reason: `Only ${homeScouts(state)} scouts at home` };
  if (provisions > state.food.stock) return { ok: false, reason: 'Not enough food in the granary' };
  const plan = planExpedition(state, scouts, provisions);
  if (plan.duration < S.minDays) return { ok: false, reason: `Too few provisions: at least ${Math.ceil(S.minDays * scouts * provisionPerDay(state))} food` };
  if (plan.reach < 1) return { ok: false, reason: 'Too short to see past this month: add provisions' };
  state.food.stock = Math.round((state.food.stock - provisions) * 10) / 10;
  state.scouts.expeditions.push({
    id: newId(state), scouts, provisions, daysOut: 0, duration: plan.duration, reach: plan.reach,
    departedMonthIndex: state.calendar.monthIndex, reported: false,
  });
  log(state, `${scouts} scout(s) left for the Wilds with ${provisions} food: ${plan.duration} days out, aiming to see ${plan.reach} month(s) ahead.`);
  return { ok: true };
}

function report(state: GameState, e: GameState['scouts']['expeditions'][number]): void {
  if (e.reported) return;
  e.reported = true;
  const until = e.departedMonthIndex + e.reach;
  if (until > state.scouts.revealedUntil) {
    state.scouts.revealedUntil = until;
    revealWaves(state);
  }
  log(state, `Scout report: the Procession is mapped ${e.reach} month(s) out from their departure.`, 'good');
}

export function scoutingSystem(state: GameState): void {
  const comms = state.research.completed.includes('comms');
  for (const e of state.scouts.expeditions) {
    e.daysOut += 1;
    if (comms && e.daysOut >= Math.ceil(e.duration / 2)) report(state, e);
    // long journeys are dangerous
    if (e.daysOut > 20 && e.daysOut % 10 === 0) {
      let lost = 0;
      for (let i = 0; i < e.scouts; i++) if (chance(state, S.lossChancePer10Days)) lost++;
      if (lost > 0) {
        e.scouts -= lost;
        state.population.scouts -= lost;
        log(state, `${lost} scout(s) did not come back from the deep Wilds.`, 'bad');
      }
    }
  }
  for (const e of state.scouts.expeditions) {
    if (e.daysOut >= e.duration || e.scouts <= 0) {
      if (e.scouts > 0) {
        report(state, e);
        log(state, `${e.scouts} scout(s) returned to Hearthfall.`, 'info');
      }
    }
  }
  state.scouts.expeditions = state.scouts.expeditions.filter((e) => e.daysOut < e.duration && e.scouts > 0);
}

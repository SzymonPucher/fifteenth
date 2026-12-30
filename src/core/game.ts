// The game: starting a run, scoring it, and the public API the UI, bots and tools use.
// The reducer is split by concern: state, economy (prices and production), flow (days and waves) and actions.
import { L } from '../i18n';
import { dateOf, monthIndex } from './calendar';
import { balance, content, facilityDef } from './content';
import { deliver } from './economy';
import { startMonth } from './flow';
import { makeRng } from './rng';
import { emptyStats, log, rollCycleEventCap, type Game } from './state';
import { RELIC_SLOTS, type FacilityState } from './types';

export type { Action } from './actions';
export { dispatch } from './actions';
export { townUnderAttack } from './flow';
export { contractPrice, itemBuyPrice, itemSellPrice, machineUnlocked, orderETAs, orderPrice, productionRate, shopPrice, transferCost, transferDays, transferRoute, type TransferRoute } from './economy';
export { findPlan, knowsPlan, openPlans, planBuildings } from './plans';
export { findMachine, isBlocker, log, ownedFacilities, uid, type Game, type GameExtras, type Result } from './state';

export function newGame(seed: number, startFacility: string, opts: { recordFx?: boolean } = {}): Game {
  const b = balance();
  const fdef = facilityDef(startFacility);
  if (fdef.tier !== 'starting') throw new Error('Start must be a starting facility');
  const facilities: Record<string, FacilityState> = {};
  for (const f of content.facilities) {
    facilities[f.id] = { id: f.id, owned: f.id === startFacility, alive: true, machines: [], relics: Array.from({ length: RELIC_SLOTS }, () => null), wavesSurvived: 0, contractDay: f.id === startFacility ? 1 : undefined };
  }
  const rng = makeRng(seed);
  const g: Game = {
    version: 1, seed, rng, day: 1, gold: b.startingGold, nextUid: 1, inventory: [], facilities,
    shops: [{ id: 0, name: b.shopNames[0], queue: [], progress: 0, closedUntil: 0 }],
    transits: [], itemShop: { month: -1, offer: [] }, flags: [], modifiers: [], pendingEvent: null, lastEventDay: 1,
    phase: 'planning', battles: {}, log: [], stats: emptyStats(), startFacility, lastReports: [],
    nextWaves: {}, scheduled: [], flagFrom: {}, eventDays: {}, outcome: null, speedupMonth: {}, wheelYear: {}, dry: { plan: 0, relic: 0 }, recordFx: !!opts.recordFx, actions: [],
    dropMultNext: 1, enemyHpNext: 1, enemySpeedNext: 1, contractDiscount: 0, itemShopDiscount: 0,
    eventsThisCycle: 0, cycleEventCap: rollCycleEventCap(rng),
    waveBoons: [], pacts: [], extraWaveGoldNext: 0,
  };
  log(g, L(`You signed the contract for ${fdef.name}. The first wave comes on January 15th.`, `Podpisano kontrakt: ${fdef.name}. Pierwsza fala nadejdzie 15 stycznia.`), 'info');
  // What the shops can build before the first wave would not hold it, so some machines come with the contract.
  for (const m of b.startingMachines) deliver(g, m, startFacility);
  startMonth(g);
  return g;
}

// ---------- Scoring ----------

export function score(g: Game): { months: number; waves: number } {
  const end = g.endDay ?? g.day;
  return { months: monthIndex(dateOf(end)) + 1, waves: g.stats.wavesSurvived };
}

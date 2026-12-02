import { BALANCE } from '../data/balance';
import { BUILDINGS, type BuildingId } from '../data/buildings';
import { MAP } from '../data/map';
import { SEASONS } from '../data/seasons';
import { STARTER_BLUEPRINT, computeBlueprintStats } from './blueprint';
import { createCalendar, dateLabel } from './calendar';
import { createGrid, footprintTiles, setOccupancy } from './grid';
import { hashSeed } from './rng';
import { SAVE_VERSION, type Building, type GameState, type LogEntry, type Vec2 } from './types';
import { revealWaves } from './waves';

export function newId(state: GameState): number {
  return state.nextId++;
}

export function log(state: GameState, text: string, tone: LogEntry['tone'] = 'info'): void {
  state.log.unshift({ date: dateLabel(state.calendar), text, tone });
  if (state.log.length > 120) state.log.length = 120;
}

export function addBuilding(state: GameState, type: BuildingId, origin: Vec2): Building {
  const b: Building = {
    id: newId(state),
    type,
    origin,
    inBuf: {},
    outBuf: {},
    cycleCarry: 0,
    staffing: 0,
    producedLastDay: {},
  };
  state.factory.buildings.push(b);
  setOccupancy(state.grid, footprintTiles(origin, BUILDINGS[type].footprint), b.id);
  return b;
}

export function createInitialState(seed: string = String(Date.now())): GameState {
  const s = BALANCE.start;
  const calendar = createCalendar(s.month, s.year);
  const state: GameState = {
    version: SAVE_VERSION,
    seed,
    calendar,
    grid: createGrid(),
    factory: { buildings: [], conveyors: [] },
    blueprints: [],
    productionOrders: [],
    schedule: { items: [], warnings: [] },
    population: {
      fighters: s.fighters,
      engineers: s.engineers,
      scouts: s.scouts,
      assign: { labor: 5, salvage: 0, research: 2, workshop: 3, field: 3 },
      starvingDays: 0,
      growthCounter: 0,
    },
    food: { stock: s.food, producedLastDay: 0, consumedLastDay: 0 },
    research: { completed: [], current: 'pistons', progress: {} },
    scouts: { reach: 1 },
    revealedWaves: [],
    salvageInbox: [],
    rngState: hashSeed(seed),
    stock: { ...s.stock },
    machines: [],
    componentInventory: {},
    hearth: { integrity: s.hearth, max: s.hearth },
    salvage: { pool: 0 },
    lastBattle: null,
    log: [],
    nextId: 1,
    status: 'playing',
  };
  addBuilding(state, 'depot', MAP.depot);
  addBuilding(state, 'workshop', MAP.workshop);
  state.blueprints.push({
    id: newId(state),
    name: 'Twin Crossbow Cart',
    version: 1,
    cells: STARTER_BLUEPRINT.map((c) => ({ ...c })),
    stats: computeBlueprintStats(STARTER_BLUEPRINT),
  });
  revealWaves(state);
  log(state, `Hearthfall wakes into ${SEASONS[calendar.season].name.toLowerCase()}. The Procession will crest on the 15th.`, 'info');
  return state;
}

export function cloneState(state: GameState): GameState {
  return structuredClone(state);
}

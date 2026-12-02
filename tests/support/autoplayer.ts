/**
 * A heuristic "competent player" used for balance runs and long-run regression tests.
 * It only uses the same public actions the UI uses.
 */
import { BALANCE } from '../../src/data/balance';
import { BUILDINGS, type BuildingId } from '../../src/data/buildings';
import { SEASONS } from '../../src/data/seasons';
import { VEHICLES } from '../../src/data/vehicles';
import { advanceDay, isBattleDay, resolveBattleDay } from '../../src/sim/day';
import { canPlaceBuilding, isPlot } from '../../src/sim/grid';
import { RESEARCH } from '../../src/data/research';
import { availableResearch, isResearched } from '../../src/sim/systems/research';
import { canAfford, laborDemand, placeBuilding, placeConveyor } from '../../src/sim/systems/factory';
import { createBlockadeOrder, createOrder, effectiveBom, plotReserved, saveBlueprint } from '../../src/sim/systems/orders';
import { dailyFoodConsumption } from '../../src/sim/systems/population';
import { claimSalvage } from '../../src/sim/systems/salvage';
import { buildVehicle, fitGear } from '../../src/sim/systems/transport';
import type { BlueprintCell, GameState, Vec2 } from '../../src/sim/types';
import { normalizeAssignments } from '../../src/sim/work';

const RESEARCH_ORDER = ['pistons', 'ballista', 'machining', 'feeder', 'smelting2', 'gearbox', 'wagons', 'cellars', 'steel', 'farming2', 'fortify', 'cannon', 'automation', 'optics', 'runners', 'salvage_rigs', 'boiler', 'mortar', 'cartridges', 'blastfurnace', 'assembly_line', 'welding', 'deep_seams', 'ammo_trains', 'chains', 'icedams', 'piledriver', 'autogun', 'traction'];

const c = (x: number, y: number, layer: 'base' | 'top', component: string): BlueprintCell => ({ x, y, layer, component });

const DESIGNS: { name: string; needs: string[]; cells: BlueprintCell[] }[] = [
  {
    name: 'Mortar battery', needs: ['mortar', 'cannon', 'boiler', 'steel', 'pistons', 'feeder'], cells: [
      c(2, 2, 'base', 'piston'), c(3, 2, 'base', 'plate_steel'), c(2, 1, 'base', 'frame_wood'), c(3, 1, 'base', 'frame_wood'), c(1, 2, 'base', 'frame_wood'),
      c(2, 2, 'top', 'mortar'), c(3, 2, 'top', 'cannon'), c(2, 1, 'top', 'magazine'), c(3, 1, 'top', 'feeder'), c(1, 2, 'top', 'boiler'),
    ],
  },
  {
    name: 'Field gun', needs: ['cannon', 'gearbox', 'steel'], cells: [
      c(1, 2, 'base', 'plate_steel'), c(2, 2, 'base', 'plate_steel'), c(3, 2, 'base', 'frame_wood'), c(1, 1, 'base', 'frame_wood'),
      c(2, 2, 'top', 'cannon'), c(1, 2, 'top', 'magazine'), c(3, 2, 'top', 'gearbox'), c(1, 1, 'top', 'crossbow'),
    ],
  },
  {
    name: 'Raised ballista', needs: ['ballista', 'pistons'], cells: [
      c(2, 2, 'base', 'piston'), c(1, 2, 'base', 'frame_wood'), c(3, 2, 'base', 'frame_wood'), c(1, 1, 'base', 'frame_wood'), c(2, 3, 'base', 'frame_wood'),
      c(2, 2, 'top', 'ballista'), c(1, 2, 'top', 'magazine'), c(1, 1, 'top', 'crossbow'), c(3, 2, 'top', 'crank'), c(2, 3, 'top', 'crank'),
    ],
  },
];

const FACTORY_PLAN: { type: BuildingId; count: number }[] = [
  { type: 'lumber', count: 2 }, { type: 'mine', count: 2 }, { type: 'smelter', count: 2 }, { type: 'ammo_press', count: 1 }, { type: 'kiln', count: 1 },
  { type: 'machine_shop', count: 1 }, { type: 'steelworks', count: 1 }, { type: 'shell_foundry', count: 1 },
  { type: 'drill', count: 2 }, { type: 'sawmill', count: 1 }, { type: 'blast_furnace', count: 1 }, { type: 'cartridge_works', count: 1 },
  { type: 'assembly_hall', count: 1 }, { type: 'welding_shop', count: 1 }, { type: 'kiln', count: 2 },
];

export interface MonthResult {
  monthIndex: number;
  season: string;
  enemies: number;
  kills: number;
  leaked: number;
  hearth: number;
  machines: number;
  fighters: number;
  boss: string | null;
  bossKilled: boolean;
  front: number;
  research: number;
}

export class AutoPlayer {
  results: MonthResult[] = [];
  private plotCache: Vec2[] | null = null;

  constructor(public s: GameState) {}

  /** Play until the town falls or `months` battles have been fought. */
  play(months: number): MonthResult[] {
    let guard = 0;
    while (this.s.status === 'playing' && this.results.length < months && guard++ < months * 40) this.day();
    return this.results;
  }

  day(): void {
    const s = this.s;
    if (isBattleDay(s)) {
      resolveBattleDay(s);
      const b = s.lastBattle!;
      this.results.push({
        monthIndex: b.monthIndex, season: s.calendar.season, enemies: b.enemies, kills: b.kills, leaked: b.leaked, hearth: s.hearth.integrity,
        machines: b.machinesFought, fighters: s.population.fighters, boss: b.boss ?? null, bossKilled: !!b.bossKilled, front: Math.floor(s.front.ammo), research: s.research.completed.length,
      });
      return;
    }
    this.research();
    this.factory();
    this.people();
    this.designs();
    this.orders();
    this.vehicles();
    for (const it of [...s.salvageInbox]) claimSalvage(s, it.id);
    advanceDay(s);
  }

  private research(): void {
    const s = this.s;
    const avail = availableResearch(s);
    const next = RESEARCH_ORDER.find((r) => avail.includes(r)) ?? avail[0] ?? null;
    if (next) s.research.current = next;
  }

  private count(type: BuildingId): number {
    return this.s.factory.buildings.filter((b) => b.type === type).length;
  }

  private factory(): void {
    const s = this.s;
    const seen: Record<string, number> = {};
    for (const step of FACTORY_PLAN) {
      seen[step.type] = Math.max(seen[step.type] ?? 0, step.count);
      if (this.count(step.type) >= seen[step.type]) continue;
      const def = BUILDINGS[step.type];
      if (!isResearched(s, def.research) || !canAfford(s, def.cost)) continue;
      const spot = this.findSpot(step.type);
      if (!spot) continue;
      this.build(s, step.type, spot);
      break; // one building per day
    }
  }

  /** Place a building and belt it to the depot. */
  private build(s: GameState, type: BuildingId, spot: Vec2): boolean {
    if (!placeBuilding(s, type, spot).ok) return false;
    const def = BUILDINGS[type];
    const b = s.factory.buildings[s.factory.buildings.length - 1];
    const depot = s.factory.buildings.find((x) => x.type === 'depot')!;
    let ok = true;
    if (def.recipe) {
      if (Object.keys(def.recipe.inputs).length) ok = placeConveyor(s, depot.id, b.id).ok && ok;
      ok = placeConveyor(s, b.id, depot.id).ok && ok;
    }
    return ok;
  }

  /** Nearest spot to the depot where the building and its belts all fit (tried on a copy first). */
  private findSpot(type: BuildingId): Vec2 | null {
    const s = this.s;
    const depot = s.factory.buildings.find((x) => x.type === 'depot')!;
    const cands: { p: Vec2; d: number }[] = [];
    for (let r = 0; r < s.grid.rows; r++)
      for (let col = 0; col < s.grid.cols; col++) {
        if (!canPlaceBuilding(s.grid, type, [col, r]).ok) continue;
        cands.push({ p: [col, r], d: Math.abs(col - depot.origin[0]) + Math.abs(r - depot.origin[1]) });
      }
    cands.sort((a, b) => a.d - b.d);
    for (const c of cands.slice(0, 40)) {
      const trial = structuredClone(s);
      if (this.build(trial, type, c.p)) return c.p;
    }
    return null;
  }

  /** Stop what is overstocked so the scarce labour flows to what is short. */
  private balanceLine(): void {
    const s = this.s;
    const want: Partial<Record<BuildingId, boolean>> = {
      lumber: s.stock.wood < 120,
      mine: s.stock.ore < 50,
      smelter: s.stock.ore >= 2,
      kiln: s.stock.coal < 30 && s.stock.wood > 40,
      ammo_press: s.stock.ammo < 300 && s.stock.iron > 25,
      machine_shop: s.stock.parts < 40 && s.stock.iron > 20,
      steelworks: s.stock.steel < 40 && s.stock.coal >= 1,
      shell_foundry: s.stock.shells < 200 && s.stock.steel > 6,
    };
    for (const b of s.factory.buildings) {
      const w = want[b.type];
      if (w === undefined) continue;
      b.paused = !w;
    }
  }

  private people(): void {
    const s = this.s;
    this.balanceLine();
    const p = s.population;
    const season = SEASONS[s.calendar.season];
    const perFarmer = BALANCE.food.perFarmer * season.farming * (s.research.completed.includes('farming2') ? 1.25 : 1);
    let farmersNeeded = Math.ceil((dailyFoodConsumption(s) * 1.05) / perFarmer);
    if (s.food.stock > 160) farmersNeeded -= Math.floor((s.food.stock - 160) / 25);
    if (s.food.stock < 60) farmersNeeded += 4;
    farmersNeeded = Math.max(0, farmersNeeded);
    const day = s.calendar.day;
    const searching = (day === 16 || day === 17) && s.salvage.pool > 0;
    p.assign.salvage = searching ? Math.min(4, p.fighters) : 0;
    p.assign.labor = Math.max(0, Math.min(laborDemand(s), p.fighters - p.assign.salvage - farmersNeeded));
    const fabricating = s.productionOrders.some((o) => o.stage === 'fabricate' || o.stage === 'materials');
    const e = p.engineers;
    p.assign.research = Math.max(1, Math.round(e * (fabricating ? 0.3 : 0.5)));
    p.assign.workshop = fabricating ? Math.round(e * 0.35) : 1;
    p.assign.field = Math.max(0, e - p.assign.research - p.assign.workshop);
    normalizeAssignments(s);
  }

  private designs(): void {
    const s = this.s;
    for (const d of DESIGNS) {
      if (s.blueprints.some((b) => b.name === d.name)) continue;
      if (!d.needs.every((r) => isResearched(s, r))) continue;
      saveBlueprint(s, null, d.name, d.cells);
    }
  }

  private bestBlueprint() {
    const s = this.s;
    for (const d of DESIGNS) {
      const bp = s.blueprints.find((b) => b.name === d.name);
      if (bp && bp.stats.valid && VEHICLES_CAN(s, bp.stats.weight)) return bp;
    }
    return s.blueprints[0];
  }

  private plots(): Vec2[] {
    if (this.plotCache) return this.plotCache;
    const s = this.s;
    const path = s.grid.path;
    const scored: { p: Vec2; score: number }[] = [];
    for (let r = 0; r < s.grid.rows; r++)
      for (let col = 0; col < s.grid.cols; col++) {
        if (!isPlot(s.grid, col, r)) continue;
        let score = 0;
        for (let i = 0; i < path.length; i++) {
          const d = Math.hypot(path[i][0] - col, path[i][1] - r);
          if (d <= 4) score += 1 + i / path.length; // closer to the gate is worth more
        }
        scored.push({ p: [col, r], score });
      }
    scored.sort((a, b) => b.score - a.score);
    this.plotCache = scored.map((x) => x.p);
    return this.plotCache;
  }

  private orders(): void {
    const s = this.s;
    const day = s.calendar.day;
    const mi = s.calendar.monthIndex;
    if (day > 9 && day < 16) return;
    const target = Math.min(16, 2 + Math.floor(mi * 1.2));
    const have = s.machines.length + s.productionOrders.filter((o) => o.kind === 'machine').length;
    if (have < target) {
      const bp = this.bestBlueprint();
      if (bp && canAfford(s, effectiveBom(s, bp.cells).bom)) {
        const plot = this.plots().find((p) => !plotReserved(s, p[0], p[1]));
        if (plot) createOrder(s, bp.id, plot);
      }
    }
    // blockades: two across the middle of the road from the second month
    if (mi >= 1) {
      const path = s.grid.path;
      const spots = [Math.floor(path.length * 0.55), Math.floor(path.length * 0.7)];
      for (const i of spots) {
        const tile = path[i];
        if (plotReserved(s, tile[0], tile[1])) continue;
        const type = s.calendar.season === 'winter' && isResearched(s, 'icedams') ? 'ice_dam' : s.stock.wood > 60 ? 'tangle' : 'barricade';
        createBlockadeOrder(s, type, tile);
      }
    }
  }

  private vehicles(): void {
    const s = this.s;
    if (isResearched(s, 'wagons') && !s.vehicles.some((v) => v.type === 'wagon')) buildVehicle(s, 'wagon');
    if (isResearched(s, 'runners')) for (const v of s.vehicles) if (!v.gear.includes('runners')) fitGear(s, v.id, 'runners');
  }
}

function VEHICLES_CAN(s: GameState, weight: number): boolean {
  return s.vehicles.some((v) => VEHICLES[v.type].capacity >= weight);
}

export function researchCount(): number {
  return RESEARCH.length;
}

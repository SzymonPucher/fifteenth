/** Global tuning knobs. Everything gameplay-numeric that is not per-def lives here. */
export const BALANCE = {
  start: {
    year: 1,
    month: 5, // June (0-based) — the MVP slice plays in summer
    fighters: 20,
    engineers: 8,
    scouts: 2,
    food: 120,
    stock: { wood: 40, iron: 16, ore: 0, ammo: 60 },
    hearth: 100,
  },
  food: {
    perPerson: 1,
    scoutProvision: 0.5, // extra per scout carried into the Wilds
    perFarmer: 1.8,
    starvationWorkPenalty: 0.5,
    starvationDaysBeforeLoss: 3,
    growthSurplusThreshold: 80,
    growthEveryDays: 10,
  },
  work: {
    /** Per-task headcount above which extra workers give diminishing returns. */
    softCap: 6,
    overCapEfficiency: 0.25,
  },
  schedule: {
    battleDay: 15,
    readyByDay: 14,
    salvageDays: [16, 17],
  },
  conveyor: {
    throughputPerDay: 24,
    costPerTile: { wood: 1 },
  },
  battle: {
    maxSeconds: 240,
    archerDpsPerFighter: 0.55,
    archerRange: 3.2,
    elevationRangeBonus: 0.75,
    elevationDamageBonus: 0.1,
    wearPerShot: 0.15, // condition points
  },
  service: {
    workPerWeight: 0.08,
    ironPerWeight: 0.06,
    minConditionToFight: 15,
  },
  salvage: {
    findChancePerSearcher: 0.18,
    pointsPerItem: 6,
    accelerantWork: 5,
  },
};

/** Global tuning knobs. Everything gameplay-numeric that is not per-def lives here. */
export const BALANCE = {
  start: {
    year: 1,
    month: 5, // June (0-based) — the MVP slice plays in summer
    fighters: 20,
    engineers: 8,
    scouts: 2,
    food: 120,
    stock: { wood: 40, iron: 16, ore: 0, coal: 0, steel: 0, parts: 0, ammo: 20, shells: 0 },
    front: { ammo: 60, shells: 0 },
    hearth: 100,
  },
  roles: { total: 30, minFighters: 8, minEngineers: 3 },
  school: { days: 90 },
  scouting: {
    perScoutPerDay: 1, // provisions eaten in the field
    minDays: 4,
    daysPerMonthOfReach: 8,
    extraScoutReach: 0.15,
    maxReach: 12,
    lossChancePer10Days: 0.03, // per scout, beyond the first 20 days out
  },
  food: {
    spoilagePerDay: 0.004, // fraction of the stock above the safe amount
    spoilageSafe: 100,
    perPerson: 1,
    perFarmer: 2.0,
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
    /** Belts leaving the depot keep this much of each item back for the workshop. */
    depotReserve: 20,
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
    /** Chance a find is a minor relic (from month 3). */
    relicChance: 0.05,
    /** Share of component finds drawn from what was actually killed. */
    dropBias: 0.6,
  },
  /** Munitions logistics: depot -> front by the field crew. */
  ammo: {
    boltsPerCrewDay: 60,
    shellsPerCrewDay: 20,
    /** Wet seasons: unprotected munitions at the front spoil this fraction per day. */
    dampPerDay: 0.02,
    /** Auto target = this many minutes of every machine's sustained fire. */
    targetMinutes: 1.25,
  },
  /** Damage-type vs armour: share of armour that counts. */
  armorFactor: { pierce: 1, blunt: 0.5, blast: 0.25 },
  /** Long-run scaling of the Procession. */
  scaling: {
    hpFromMonth: 4,
    hpPerMonth: 0.06,
    /** Quadratic term: the Procession keeps accelerating in long runs. */
    hpPerMonthSq: 0.004,
    eliteFromMonth: 7,
    eliteChance: 0.05,
    elitePerMonth: 0.012,
    eliteMax: 0.3,
    eliteHp: 1.8,
    eliteArmor: 1,
    eliteSalvage: 2,
  },
  factory: {
    assemblyHallEngineers: 3,
    maxAssemblyHalls: 2,
    weldingIron: 0.5,
    weldingWork: 0.7,
  },
};

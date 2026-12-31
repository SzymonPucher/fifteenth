// Wave generation: each facility gets its own wave on the 15th of every month, built from
// its enemy mix, its own wave count (waves since its contract), the season and its seasonal boss.
import { dateOf, isBossMonth, monthIndex, nextWaveDay, seasonOf } from './calendar';
import { balance, enemyDef, facilityDef } from './content';
import { pick, rand, randInt, shuffle, type RngState } from './rng';
import { isFireEnemy, seasonEffects } from './season';
import { oddNum } from './battle/oddities';
import type { DamageType, EnemyDef } from './types';

export interface WaveGroup {
  defId: string;
  count: number;
  escort?: boolean;
}

/** The most kinds of enemies in one wave of a town, its boss included. Those that others carry or call for do not count. */
export const MAX_KINDS = 5;

export interface WavePlan {
  facilityId: string;
  month: number; // calendar month index the wave falls in
  /** The town's own wave number, 1 for the first wave after its contract. */
  wave: number;
  groups: WaveGroup[];
  boss?: string;
  /** Boss HP before the wave HP multiplier; scales with the facility's wave budget. */
  bossHp?: number;
  elite?: boolean;
  /** Where the enemy sends most of what it has this month, and the towns that only get a small part of it. */
  force?: 'main' | 'raid';
  hpMult: number;
  speedMult: number;
  armorAdd: number;
  label: string;
}

/** Threat cost of one enemy in budget units (before HP scaling). A slow one costs less: the guns have longer to shoot at it.
 * `reward` gives what it is worth in gold and loot instead: that stayed as it was when the budgets of the waves were tuned. */
export function enemyCost(def: EnemyDef, reward = false): number {
  let c = (def.hp * (1 + def.armor) * (reward ? 0.55 + 0.22 * def.speed : 0.35 + 0.31 * def.speed)) / 10;
  if (def.flying) c *= 1.3;
  if (def.abilities.includes('spillCorpses')) c += 20;
  if (def.abilities.includes('choirHeal')) c *= 1.3;
  if (def.abilities.includes('dodge')) c *= 1.15;
  if (def.abilities.includes('hasteAura')) c *= 1.4;
  for (const a of def.abilities) c *= (ODD_COST[a]?.(def) ?? 1) ** (reward ? 1 : ODD_WEIGHT);
  if (def.takes) c /= DAMAGE_MIX.reduce((sum, [type, share]) => sum + share * (def.takes![type] ?? 1), 0);
  // Whoever it carries has to be fought as well.
  if (def.spawn && def.spawn !== def.id) {
    const one = enemyCost(enemyDef(def.spawn), reward);
    if (def.abilities.includes('spill')) c += one * oddNum(def, 'count') * 0.9;
    if (def.abilities.includes('brood')) c += one * oddNum(def, 'broodMax') * 0.6;
  }
  return c;
}

/** What the odd abilities add to a threat, as a factor. */
const ODD_COST: Record<string, (d: EnemyDef) => number> = {
  spit: () => 1.12, breath: () => 1.15, charge: () => 1.2, vault: () => 1.15, blink: () => 1.2, wind: () => 1.05,
  enrage: (d) => 1 + oddNum(d, 'rage') * 0.3, molt: () => 1.15, regen: (d) => 1 + oddNum(d, 'regen') * 10,
  ward: (d) => 1 + oddNum(d, 'ward'), rise: (d) => 1 + oddNum(d, 'rise') * 0.85,
  wardAura: () => 1.35, veilAura: () => 1.3, mend: () => 1.3, rally: () => 1.1, scavenge: () => 1.2, taunt: () => 1.2, bomb: () => 1.2,
};
/** How much of that counts. In full, the waves came out lighter than their budget and test runs lasted longer than before. */
const ODD_WEIGHT = 0.6;
/** What a mixed town shoots with, roughly. */
const DAMAGE_MIX: [DamageType, number][] = [['physical', 0.46], ['explosive', 0.17], ['electric', 0.14], ['fire', 0.12], ['frost', 0.11]];

/** The month in which a town meets the enemy at this place of its list: one new kind in each of the first three, then two. */
const introMonth = (i: number): number => (i < 3 ? i : 3 + Math.floor((i - 3) / 2));

/** Enemy types a facility has introduced by a given month, in the order of its list. Everyone has turned up by month 16. */
export function introducedTypes(facilityId: string, month: number): string[] {
  return facilityDef(facilityId).enemies.filter((_, i) => introMonth(i) <= month);
}

/** Which of a town's waves is the first that may have this enemy in it, 1 for the one after its contract; 0 if it never comes on its own. */
export const firstWave = (facilityId: string, enemy: string): number => {
  const i = facilityDef(facilityId).enemies.indexOf(enemy);
  return i < 0 ? 0 : introMonth(i) + 1;
};

/** Those who come for the first time this month. */
export function newTypes(facilityId: string, month: number): string[] {
  return facilityDef(facilityId).enemies.filter((_, i) => introMonth(i) === month);
}

export function waveBudget(facilityId: string, month: number): number {
  const b = balance();
  const fac = facilityDef(facilityId);
  return (b.waveBudgetBase + b.waveBudgetPerMonth * month) * Math.pow(b.waveBudgetGrowth, month / 12) * fac.difficulty;
}

/**
 * A town's own progress counter: 0 for the first wave after its contract is signed.
 * Every town starts from the easy early waves however late in the run it is bought.
 */
export function townWave(day: number, contractDay = 1): number {
  return Math.max(0, monthIndex(dateOf(day)) - monthIndex(dateOf(nextWaveDay(contractDay))));
}

/**
 * The town the main force marches on this month, when there is a choice: any town past its first few waves, and seldom
 * the same one twice in a row.
 */
export function pickTarget(rng: RngState, towns: string[], last?: string): string | undefined {
  if (towns.length < 2) return undefined;
  const weight = (id: string): number => (id === last ? balance().sameTargetChance : 1);
  let roll = rand(rng) * towns.reduce((a, id) => a + weight(id), 0);
  return towns.find((id) => (roll -= weight(id)) < 0) ?? towns[0];
}

/** A value set for the start of each year, growing by the same share every month in between, and by 40% a year after the last. */
function climb(years: number[], month: number): number {
  const at = (y: number): number => years[Math.min(y, years.length - 1)] * Math.pow(1.4, Math.max(0, y - years.length + 1));
  const y = Math.floor(month / 12);
  return at(y) * (at(y + 1) / at(y)) ** ((month % 12) / 12);
}

/** Raiders are few but carry more, so a town that is only raided still brings in about as much as one that fights. */
export const loot = (plan: WavePlan): number => (plan.force === 'raid' ? balance().raidLoot : 1);

export function planWave(rng: RngState, facilityId: string, day: number, contractDay = 1, force?: WavePlan['force']): WavePlan {
  const b = balance();
  const date = dateOf(day);
  const fac = facilityDef(facilityId);
  const season = seasonOf(date.month);
  const se = seasonEffects(facilityId, day);
  // Difficulty follows the town's own wave count; seasons and boss months follow the calendar.
  const month = townWave(day, contractDay);
  const year = Math.floor(month / 12) + 1;
  // Enemy HP climbs smoothly through each year towards the next year's value, so there is no cliff in January.
  const hpMult = climb(b.yearHpMult, month);
  const speedMult = b.enemySpeedMult * (1 + b.speedPerYear * (year - 1)) * (1 + se.enemySpeed);
  const armorAdd = 0.03 * (year - 1);

  let budget = waveBudget(facilityId, month);
  const plan: WavePlan = { facilityId, month: monthIndex(date), wave: month + 1, groups: [], hpMult, speedMult, armorAdd, label: '' };

  if (force) plan.force = force;
  if (force) budget *= force === 'raid' ? b.raidShare : b.mainShare;

  // Bosses march with the main force.
  if (isBossMonth(date.month) && month > 0 && force !== 'raid') {
    const boss = fac.bosses.find((id) => enemyDef(id).season === season);
    if (boss) {
      plan.boss = boss;
      const bd = enemyDef(boss);
      // Splash and gas reach a whole crowd, but a boss has to be shot down alone: its health climbs on a slower curve of its own.
      plan.bossHp = Math.round((bd.hp * climb(b.yearBossHp, month) * fac.difficulty) / hpMult);
      budget *= b.bossEscortBudget;
    } else {
      plan.elite = true;
      // Year-one elite waves are a warning shot; later ones are the real thing.
      budget *= year === 1 ? 1 + (b.eliteMonthBudget - 1) * 0.5 : b.eliteMonthBudget;
    }
  }

  const pool = introducedTypes(facilityId, month);
  const fresh = newTypes(facilityId, month);
  // How many kinds come at once. A boss is one of them.
  const n = Math.min(pool.length, MAX_KINDS - (plan.boss ? 1 : 0), month === 0 ? 1 : month < 3 ? 2 : year === 1 ? 3 : year === 2 ? randInt(rng, 3, 4) : randInt(rng, 4, 5));
  const rest = shuffle(rng, pool.filter((e) => !fresh.includes(e)));
  const types = [...fresh, ...rest].slice(0, n);

  // Split the budget across the chosen types; the new ones get a fair share so they are noticed.
  const shares = types.map(() => 0.6 + rand(rng));
  // A single brand-new enemy type never makes up more than half of a wave.
  if (fresh.length === 1 && types.length > 1) shares[0] = Math.min(shares[0], shares.slice(1).reduce((a, c) => a + c, 0));
  const total = shares.reduce((a, c) => a + c, 0);
  types.forEach((id, i) => {
    const def = enemyDef(id);
    let cost = enemyCost(def);
    if (isFireEnemy(id)) cost *= 1 + se.fireEnemyPower;
    const count = Math.max(1, Math.round((budget * shares[i]) / total / cost));
    plan.groups.push({ defId: id, count, escort: !!plan.boss });
  });

  // Interleave groups so a wave reads as a sequence of packs rather than one long line.
  const packs: WaveGroup[] = [];
  for (const g of plan.groups) {
    const gs = enemyDef(g.defId).group;
    let left = g.count;
    while (left > 0) {
      const c = Math.min(gs, left);
      packs.push({ defId: g.defId, count: c, escort: g.escort });
      left -= c;
    }
  }
  plan.groups = shuffle(rng, packs);
  if (plan.boss) {
    // The boss walks in the middle of its escort.
    const mid = Math.floor(plan.groups.length / 2);
    plan.groups.splice(mid, 0, { defId: plan.boss, count: 1 });
  }
  const names = [...new Set(plan.groups.map((g) => enemyDef(g.defId).name))];
  plan.label = (plan.boss ? 'BOSS ' : plan.elite ? 'Elite: ' : '') + names.join(', ');
  return plan;
}

/** Keep a wave that was changed to MAX_KINDS: the kinds that threaten least give way to `into`, or to the next weakest, worth as much. */
export function limitKinds(plan: WavePlan, into?: string): void {
  for (;;) {
    if (new Set(plan.groups.map((x) => x.defId)).size <= MAX_KINDS) return;
    const threat = new Map<string, number>();
    for (const x of plan.groups) {
      const d = enemyDef(x.defId);
      if (!d.boss) threat.set(x.defId, (threat.get(x.defId) ?? 0) + x.count * enemyCost(d));
    }
    const weakest = [...threat.keys()].filter((id) => id !== into).sort((a, b) => threat.get(a)! - threat.get(b)!);
    const out = weakest[0];
    const to = enemyDef(into ?? weakest[1]);
    const escort = plan.groups.find((x) => x.defId === out)!.escort;
    plan.groups = plan.groups.filter((x) => x.defId !== out);
    for (let left = Math.max(1, Math.round(threat.get(out)! / enemyCost(to))); left > 0; left -= to.group) {
      plan.groups.push({ defId: to.id, count: Math.min(to.group, left), escort });
    }
  }
}

/** Rough threat preview for the UI, without consuming the game RNG. */
export function previewThreat(facilityId: string, month: number): { types: string[]; budget: number } {
  return { types: introducedTypes(facilityId, month), budget: waveBudget(facilityId, month) };
}

export { pick };

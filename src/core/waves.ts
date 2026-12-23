// Wave generation: each facility gets its own wave on the 15th of every month, built from
// its enemy mix, its own wave count (waves since its contract), the season and its seasonal boss.
import { dateOf, isBossMonth, monthIndex, nextWaveDay, seasonOf } from './calendar';
import { balance, enemyDef, facilityDef } from './content';
import { pick, rand, randInt, shuffle, type RngState } from './rng';
import { isFireEnemy, seasonEffects } from './season';
import type { EnemyDef } from './types';

export interface WaveGroup {
  defId: string;
  count: number;
  escort?: boolean;
}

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

const GENERIC_INTRO: [string, number][] = [
  ['orc_raider', 0],
  ['elf_skirmisher', 2],
  ['orc_shield', 4],
  ['iron_sentinel', 7],
  ['cinder_wisp', 9],
];

/** Threat cost of one enemy in budget units (before HP scaling). */
export function enemyCost(def: EnemyDef): number {
  let c = (def.hp * (1 + def.armor) * (0.55 + 0.22 * def.speed)) / 10;
  if (def.flying) c *= 1.3;
  if (def.abilities.includes('spillCorpses')) c += 20;
  if (def.abilities.includes('choirHeal')) c *= 1.3;
  if (def.abilities.includes('dodge')) c *= 1.15;
  if (def.abilities.includes('hasteAura')) c *= 1.4;
  return c;
}

/** Enemy types a facility has introduced by a given month, in introduction order. */
export function introducedTypes(facilityId: string, month: number): string[] {
  const fac = facilityDef(facilityId);
  const intro: [string, number][] = [];
  // Facility-specific enemies arrive early and in order, one new type per wave at most in year 1.
  const specific = fac.enemies.filter((e) => !enemyDef(e).boss);
  const slots = [1, 3, 5, 6, 8, 10, 11, 12, 13, 14, 15, 16, 17];
  specific.forEach((e, i) => intro.push([e, slots[i] ?? 12 + i]));
  for (const [e, m] of GENERIC_INTRO) {
    if (!intro.some(([x]) => x === e)) intro.push([e, m]);
  }
  // Avoid two new types in the same month during year 1.
  intro.sort((a, b) => a[1] - b[1]);
  // A town's first wave always has someone to send, even when its own list starts with a generic enemy.
  if (intro.length && intro[0][1] > 0) intro[0][1] = 0;
  let last = -1;
  for (const it of intro) {
    if (it[1] < 12 && it[1] <= last) it[1] = last + 1;
    last = Math.max(last, it[1]);
  }
  return intro.filter(([, m]) => m <= month).map(([e]) => e);
}

export function newestType(facilityId: string, month: number): string | undefined {
  const now = introducedTypes(facilityId, month);
  const before = introducedTypes(facilityId, month - 1);
  return now.find((e) => !before.includes(e));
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
  const monthOfYear = month % 12;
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
  const newest = newestType(facilityId, month);
  let types: string[];
  if (monthOfYear === 11 && year >= 3) {
    types = pool.slice(); // the year-end full mix
  } else {
    const n = Math.min(pool.length, year === 1 ? (month === 0 ? 1 : 2) : year === 2 ? randInt(rng, 2, 3) : randInt(rng, 3, 4));
    const rest = shuffle(rng, pool.filter((e) => e !== newest));
    types = newest ? [newest, ...rest.slice(0, n - 1)] : rest.slice(0, n);
    if (types.length === 0) types = [pool[0]];
  }

  // Split the budget across the chosen types; the newest gets a fair share so it is noticed.
  const shares = types.map(() => 0.6 + rand(rng));
  // A brand-new enemy type never makes up more than half of a wave.
  if (newest && types.length > 1) shares[0] = Math.min(shares[0], shares.slice(1).reduce((a, c) => a + c, 0));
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

/** Rough threat preview for the UI, without consuming the game RNG. */
export function previewThreat(facilityId: string, month: number): { types: string[]; budget: number } {
  return { types: introducedTypes(facilityId, month), budget: waveBudget(facilityId, month) };
}

export { pick };

// Seasonal rules, scaled by each facility's biome.
import { L } from '../i18n';
import { dateOf, seasonOf, type Season } from './calendar';
import { balance, biomeDef, enemyDef, facilityDef } from './content';

export interface SeasonEffects {
  season: Season;
  machineFireRate: number; // additive fraction, e.g. -0.12
  buildTime: number; // additive fraction to build days
  productionSpeed: number;
  enemySpeed: number;
  frostEnemyHp: number; // HP bonus for enemies at frost-biome facilities
  fireEnemyPower: number; // HP bonus for fire enemies
  dropChance: number;
}

const FIRE_ENEMIES = new Set(['cinder_wisp', 'glasshorn_serpent']);
export const isFireEnemy = (id: string) => FIRE_ENEMIES.has(id) || enemyDef(id).tone === 'fire';

export function seasonEffects(facilityId: string, day: number): SeasonEffects {
  const b = balance();
  const date = dateOf(day);
  const season = seasonOf(date.month);
  const fac = facilityDef(facilityId);
  const biome = biomeDef(fac.biome);
  const k = biome.seasonIntensity[season];
  const e: SeasonEffects = {
    season, machineFireRate: 0, buildTime: 0, productionSpeed: 0, enemySpeed: 0, frostEnemyHp: 0, fireEnemyPower: 0, dropChance: 0,
  };
  if (season === 'winter') {
    const jan = date.month === 0 ? 1 + b.season.winter.januaryExtra : 1;
    e.machineFireRate = b.season.winter.machineFireRate * k * jan;
    if (fac.biome === 'frostmarch') e.frostEnemyHp = b.season.winter.frostEnemyHp * k * jan;
  } else if (season === 'spring') {
    e.buildTime = b.season.spring.buildTime * k;
    e.enemySpeed = b.season.spring.enemySpeed * k;
  } else if (season === 'summer') {
    e.productionSpeed = b.season.summer.productionSpeed * k;
    e.fireEnemyPower = b.season.summer.fireEnemyPower * k;
  } else {
    e.dropChance = b.season.autumn.dropChance * k;
  }
  // Frostmarch is cold all year: machines there always feel part of the winter penalty.
  if (fac.biome === 'frostmarch' && season !== 'winter') {
    e.machineFireRate += b.season.winter.machineFireRate * b.frostmarchAmbientCold;
  }
  return e;
}

export function describeSeason(e: SeasonEffects): string[] {
  const out: string[] = [];
  const pct = (v: number) => `${v > 0 ? '+' : ''}${Math.round(v * 100)}%`;
  if (e.machineFireRate) out.push(`${L('Machine fire rate', 'Szybkostrzelność maszyn')} ${pct(e.machineFireRate)}`);
  if (e.buildTime) out.push(`${L('Build times', 'Czas budowy')} ${pct(e.buildTime)}`);
  if (e.productionSpeed) out.push(`${L('Production', 'Produkcja')} ${pct(e.productionSpeed)}`);
  if (e.enemySpeed) out.push(`${L('Enemy speed', 'Prędkość wrogów')} ${pct(e.enemySpeed)}`);
  if (e.frostEnemyHp) out.push(L(`Enemy HP ${pct(e.frostEnemyHp)} in the cold`, `HP wrogów na mrozie ${pct(e.frostEnemyHp)}`));
  if (e.fireEnemyPower) out.push(`${L('Fire enemies', 'Ogniści wrogowie')} ${pct(e.fireEnemyPower)}`);
  if (e.dropChance) out.push(`${L('Drop chance', 'Szansa na łup')} ${pct(e.dropChance)}`);
  return out;
}

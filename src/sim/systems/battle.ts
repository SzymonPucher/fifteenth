import { BALANCE } from '../../data/balance';
import { BOSS, ENEMIES, LESSER_BOSS, type EnemyAbility, type EnemyDef } from '../../data/enemies';
import type { DamageType } from '../../data/components';
import type { AmmoType } from '../../data/items';
import type { Season } from '../../data/seasons';
import { BLOCKADES } from '../../data/blockades';
import { SEASONS } from '../../data/seasons';
import { BATTLE_DT } from '../clock';
import { monthLabel } from '../calendar';
import { Rng, hashSeed } from '../rng';
import { log } from '../state';
import type { BattleReport, GameState } from '../types';
import { normalizeAssignments } from '../work';
import { bossFor, generateWave, processionHpScale, type Spawn } from '../waves';
import { serviceWorkFactor } from './orders';
import { bossTrophy } from './salvage';

export interface BEnemy {
  id: number;
  def: EnemyDef;
  hp: number;
  maxHp: number;
  dist: number;
  lane: number;
  x: number;
  y: number;
  alive: boolean;
  leaked: boolean;
  hitFlash: number;
  speed: number;
  armor: number;
  /** Stuck behind a blockade this tick. */
  blocked: boolean;
  elite: boolean;
  resist: Partial<Record<DamageType, number>>;
  ability: EnemyAbility | null;
  abilityTimer: number;
}

export interface BBlockade {
  id: number;
  type: string;
  dist: number;
  x: number;
  y: number;
  hp: number;
  maxHp: number;
  blocks: boolean;
  slow: number;
  broken: boolean;
}

export interface BWeapon {
  damage: number;
  rate: number;
  range: number;
  cooldown: number;
  elevation: number;
  component: string;
  ammoType: AmmoType | 'none';
  damageType: DamageType;
  splash: number;
  minRange: number;
  groundOnly: boolean;
}

export interface BShooter {
  id: number; // machine id, or 0 for the archers
  name: string;
  x: number;
  y: number;
  z: number;
  weapons: BWeapon[];
  ammo: Record<AmmoType, number>;
  ammoGiven: Record<AmmoType, number>;
  condition: number;
  armor: number;
  shots: number;
  /** true for machines (they wear, need ammunition); false for the archer camp. */
  usesAmmo: boolean;
  /** 1 normally, 0.5 when a chill aura is near. */
  chill: number;
}

export interface BShot {
  fromX: number;
  fromY: number;
  fromZ: number;
  toX: number;
  toY: number;
  kind: string;
  age: number;
  splash: number;
}

export interface BEvent {
  t: number;
  kind: 'kill' | 'leak' | 'fire' | 'arrive' | 'breach' | 'brute' | 'boss' | 'block' | 'blockbreak' | 'blast' | 'split' | 'bossdown' | 'elite';
  x: number;
  y: number;
  weight: number;
}

export interface BattleSim {
  tick: number;
  time: number;
  rng: Rng;
  path: { x: number; y: number; d: number }[];
  pathLength: number;
  spawns: Spawn[];
  spawnIndex: number;
  enemies: BEnemy[];
  shooters: BShooter[];
  shots: BShot[];
  events: BEvent[];
  kills: number;
  leaked: number;
  hearthDamage: number;
  salvage: number;
  done: boolean;
  nextEnemyId: number;
  label: string;
  monthIndex: number;
  blockades: BBlockade[];
  mods: { hp: number; speed: number; armor: number };
  season: Season;
  /** Salvage per kill bonus (relics). */
  salvageBonus: number;
  killed: Record<string, number>;
  boss: string | null;
  bossKilled: boolean;
  elites: number;
}

export function createBattle(state: GameState): BattleSim {
  const cal = state.calendar;
  const path = state.grid.path.map(([c, r]) => ({ x: c + 0.5, y: r + 0.5, d: 0 }));
  for (let i = 1; i < path.length; i++) path[i].d = path[i - 1].d + Math.hypot(path[i].x - path[i - 1].x, path[i].y - path[i - 1].y);
  const spawns = generateWave(state.seed, cal.monthIndex, cal.month);

  const shooters: BShooter[] = [];
  const gate = path[path.length - 1];
  const fighters = state.population.fighters;
  const archerDps = fighters * BALANCE.battle.archerDpsPerFighter;
  if (fighters > 0) {
    shooters.push({
      id: 0, name: 'Archer camp', x: gate.x - 1, y: gate.y + 0.6, z: 0,
      weapons: [{ damage: archerDps / 2, rate: 2, range: BALANCE.battle.archerRange, cooldown: 0, elevation: 0, component: 'archers', ammoType: 'none', damageType: 'pierce', splash: 0, minRange: 0, groundOnly: false }],
      ammo: { ammo: 0, shells: 0 }, ammoGiven: { ammo: 0, shells: 0 }, condition: 100, armor: 0, shots: 0, usesAmmo: false, chill: 1,
    });
  }
  // Munitions at the front are shared out by each machine's appetite, per type.
  const fighting = state.machines.filter((m) => m.condition >= BALANCE.service.minConditionToFight && m.stats.weapons.length > 0);
  const appetite = (m: (typeof fighting)[number], t: AmmoType) => (t === 'ammo' ? m.stats.ammoPerMinute : m.stats.shellsPerMinute ?? 0);
  const totals = { ammo: 0, shells: 0 } as Record<AmmoType, number>;
  for (const m of fighting) for (const t of ['ammo', 'shells'] as AmmoType[]) totals[t] += appetite(m, t);
  const rateBonus = state.relics.includes('gunners_charm') ? 1.1 : 1;
  for (const m of fighting) {
    const share = { ammo: 0, shells: 0 } as Record<AmmoType, number>;
    for (const t of ['ammo', 'shells'] as AmmoType[]) share[t] = totals[t] > 0 ? Math.floor((Math.floor(state.front[t]) * appetite(m, t)) / totals[t]) : 0;
    const condFactor = m.condition >= 50 ? 1 : 0.5 + m.condition / 100;
    shooters.push({
      id: m.id, name: m.name, x: m.origin[0] + 0.5, y: m.origin[1] + 0.5, z: m.z,
      weapons: m.stats.weapons.map((w) => ({
        ...w, rate: w.rate * condFactor * rateBonus, cooldown: 0,
        ammoType: w.ammoType ?? 'ammo', damageType: w.damageType ?? 'pierce', splash: w.splash ?? 0, minRange: w.minRange ?? 0, groundOnly: !!w.groundOnly,
      })),
      ammo: { ...share }, ammoGiven: { ...share }, condition: m.condition, armor: m.stats.armor, shots: 0, usesAmmo: true, chill: 1,
    });
  }
  const blockades: BBlockade[] = [];
  for (const b of state.blockades) {
    const i = path.findIndex((p) => Math.floor(p.x) === b.tile[0] && Math.floor(p.y) === b.tile[1]);
    if (i < 0 || b.hp <= 0) continue;
    const def = BLOCKADES[b.type];
    blockades.push({ id: b.id, type: b.type, dist: path[i].d, x: path[i].x, y: path[i].y, hp: b.hp, maxHp: b.maxHp, blocks: def.blocks, slow: def.slow ?? 1, broken: false });
  }
  blockades.sort((a, b) => a.dist - b.dist);
  const mods = { ...SEASONS[cal.season].enemy };
  mods.hp *= processionHpScale(cal.monthIndex);
  return {
    blockades,
    mods,
    season: cal.season,
    salvageBonus: state.relics.includes('brood_sac') ? 1 : 0,
    killed: {},
    boss: bossFor(cal.monthIndex, cal.month),
    bossKilled: false,
    elites: spawns.filter((sp) => sp.elite).length,
    tick: 0, time: 0,
    rng: new Rng(hashSeed(`${state.seed}:battle:${cal.monthIndex}`)),
    path, pathLength: path[path.length - 1].d,
    spawns, spawnIndex: 0, enemies: [], shooters, shots: [], events: [],
    kills: 0, leaked: 0, hearthDamage: 0, salvage: 0, done: false, nextEnemyId: 1,
    label: monthLabel(cal.month, cal.year), monthIndex: cal.monthIndex,
  };
}

function positionAt(sim: BattleSim, dist: number, lane: number): { x: number; y: number } {
  const p = sim.path;
  let i = 1;
  while (i < p.length - 1 && p[i].d < dist) i++;
  const a = p[i - 1], b = p[i];
  const seg = b.d - a.d || 1;
  const t = Math.min(1, Math.max(0, (dist - a.d) / seg));
  const dx = (b.x - a.x) / seg, dy = (b.y - a.y) / seg;
  return { x: a.x + (b.x - a.x) * t - dy * lane, y: a.y + (b.y - a.y) * t + dx * lane };
}

/** One fixed 20 Hz step. Pure function of the sim's prior state. */
export function stepBattle(sim: BattleSim): void {
  if (sim.done) return;
  const dt = BATTLE_DT;
  sim.tick += 1;
  sim.time = sim.tick * dt;

  // spawn
  while (sim.spawnIndex < sim.spawns.length && sim.spawns[sim.spawnIndex].time <= sim.time) {
    const sp = sim.spawns[sim.spawnIndex++];
    const e = spawnEnemy(sim, sp.enemy, 0, (sim.rng.next() - 0.5) * 0.6, !!sp.elite);
    if (e.def.boss) sim.events.push({ t: sim.time, kind: 'boss', x: e.x, y: e.y, weight: 14 });
    else if (e.def.id === 'brute' || e.def.id === 'shellback') sim.events.push({ t: sim.time, kind: 'brute', x: e.x, y: e.y, weight: 6 });
    else if (e.elite) sim.events.push({ t: sim.time, kind: 'elite', x: e.x, y: e.y, weight: 5 });
    else if (sim.spawnIndex === 1) sim.events.push({ t: sim.time, kind: 'arrive', x: e.x, y: e.y, weight: 4 });
  }

  // abilities & auras
  for (const s of sim.shooters) s.chill = 1;
  for (const e of sim.enemies) {
    if (!e.alive || !e.ability) continue;
    const ab = e.ability;
    if (ab.kind === 'regen') e.hp = Math.min(e.maxHp, e.hp + (ab.amount ?? 0) * dt);
    else if (ab.kind === 'heal') {
      for (const o of sim.enemies) {
        if (!o.alive || o === e) continue;
        if (Math.hypot(o.x - e.x, o.y - e.y) <= (ab.radius ?? 2)) o.hp = Math.min(o.maxHp, o.hp + (ab.amount ?? 0) * dt);
      }
    } else if (ab.kind === 'chill') {
      for (const s of sim.shooters) if (s.usesAmmo && Math.hypot(s.x - e.x, s.y - e.y) <= (ab.radius ?? 2)) s.chill = 0.5;
    } else if (ab.kind === 'spawn') {
      e.abilityTimer -= dt;
      if (e.abilityTimer <= 0) {
        e.abilityTimer += ab.every ?? 8;
        for (let i = 0; i < (ab.count ?? 1); i++) spawnEnemy(sim, ab.enemy ?? 'skitter', Math.max(0, e.dist - 0.3), e.lane + (sim.rng.next() - 0.5) * 0.4, false);
        sim.events.push({ t: sim.time, kind: 'split', x: e.x, y: e.y, weight: 3 });
      }
    }
  }

  // move
  for (const e of sim.enemies) {
    if (!e.alive) continue;
    e.hitFlash = Math.max(0, e.hitFlash - dt);
    let speed = e.speed;
    e.blocked = false;
    if (!e.def.flies) {
      for (const b of sim.blockades) {
        if (b.broken) continue;
        if (b.blocks) {
          const stop = b.dist - 0.45 - Math.abs(e.lane) * 0.3;
          if (e.dist <= stop && e.dist + speed * dt >= stop) {
            // stuck: batter the blockade
            e.dist = stop;
            speed = 0;
            e.blocked = true;
            b.hp -= e.def.breakDps * dt;
            if (b.hp <= 0) {
              b.broken = true;
              sim.events.push({ t: sim.time, kind: 'blockbreak', x: b.x, y: b.y, weight: 8 });
            } else if (sim.tick % 40 === 0) sim.events.push({ t: sim.time, kind: 'block', x: b.x, y: b.y, weight: 2 });
            break;
          }
        } else if (Math.abs(e.dist - b.dist) < 0.5) {
          speed *= b.slow;
          b.hp -= e.def.breakDps * 0.25 * dt;
          if (b.hp <= 0) b.broken = true;
        }
      }
    }
    e.dist += speed * dt;
    if (e.dist >= sim.pathLength) {
      e.alive = false;
      e.leaked = true;
      sim.leaked += 1;
      sim.hearthDamage += e.def.hearthDamage * (e.elite ? 2 : 1);
      const g = sim.path[sim.path.length - 1];
      sim.events.push({ t: sim.time, kind: 'breach', x: g.x, y: g.y, weight: 3 + e.def.hearthDamage });
      continue;
    }
    const pos = positionAt(sim, e.dist, e.lane);
    e.x = pos.x;
    e.y = pos.y;
    // brutes & hounds batter machines they pass
    if (e.def.machineDps > 0) {
      for (const s of sim.shooters) {
        if (!s.usesAmmo || s.condition <= 0) continue;
        if (Math.hypot(s.x - e.x, s.y - e.y) <= 1.25) {
          s.condition = Math.max(0, s.condition - e.def.machineDps * dt * Math.max(0.3, 1 - s.armor * 0.15) * 4);
        }
      }
    }
  }

  // fire
  for (const s of sim.shooters) {
    if (s.condition <= 0) continue;
    for (const w of s.weapons) {
      if (w.rate <= 0) continue;
      w.cooldown -= dt;
      if (w.cooldown > 0) continue;
      if (w.ammoType !== 'none' && s.ammo[w.ammoType] < 1) {
        w.cooldown = 0;
        continue;
      }
      // target: the enemy in range closest to the city
      let best: BEnemy | null = null;
      for (const e of sim.enemies) {
        if (!e.alive) continue;
        if (w.groundOnly && e.def.flies) continue;
        const d = Math.hypot(e.x - s.x, e.y - s.y);
        if (d > w.range || d < w.minRange) continue;
        if (!best || e.dist > best.dist) best = e;
      }
      if (!best) {
        w.cooldown = 0;
        continue;
      }
      w.cooldown += 1 / (w.rate * s.chill);
      if (w.cooldown < 0) w.cooldown = 0;
      if (s.usesAmmo) {
        if (w.ammoType !== 'none') s.ammo[w.ammoType] -= 1;
        s.condition = Math.max(1, s.condition - BALANCE.battle.wearPerShot);
      }
      s.shots += 1;
      hit(sim, best, w, 1);
      if (w.splash > 0) {
        for (const o of sim.enemies) {
          if (!o.alive || o === best) continue;
          if (w.groundOnly && o.def.flies) continue;
          if (Math.hypot(o.x - best.x, o.y - best.y) <= w.splash) hit(sim, o, w, 0.6);
        }
        if (sim.rng.next() < 0.3) sim.events.push({ t: sim.time, kind: 'blast', x: best.x, y: best.y, weight: 2 });
      }
      sim.shots.push({ fromX: s.x, fromY: s.y, fromZ: s.z, toX: best.x, toY: best.y, kind: w.component, age: 0, splash: w.splash });
      if (s.usesAmmo && sim.rng.next() < 0.05) sim.events.push({ t: sim.time, kind: 'fire', x: s.x, y: s.y, weight: 1 });
    }
  }

  // age visual shots (kept tiny; renderer reads them)
  for (const sh of sim.shots) sh.age += dt;
  if (sim.shots.length > 0 && sim.shots[0].age > 0.25) sim.shots = sim.shots.filter((sh) => sh.age <= 0.25);
  if (sim.events.length > 200) sim.events.splice(0, sim.events.length - 200);

  const allSpawned = sim.spawnIndex >= sim.spawns.length;
  const anyAlive = sim.enemies.some((e) => e.alive);
  if ((allSpawned && !anyAlive) || sim.time >= BALANCE.battle.maxSeconds) {
    // whatever is still on the field at the horn storms the gate
    for (const e of sim.enemies) {
      if (!e.alive) continue;
      e.alive = false;
      e.leaked = true;
      sim.leaked += 1;
      sim.hearthDamage += e.def.hearthDamage;
    }
    sim.done = true;
  }
  if (sim.enemies.length > 400) sim.enemies = sim.enemies.filter((e) => e.alive);
}

/** Armour and resistances decide what a hit does. */
export function hitDamage(e: BEnemy, w: Pick<BWeapon, 'damage' | 'damageType' | 'component'>): number {
  const af = w.component === 'archers' ? 0.5 : BALANCE.armorFactor[w.damageType];
  return Math.max(1, w.damage - e.armor * af) * (e.resist[w.damageType] ?? 1);
}

function hit(sim: BattleSim, e: BEnemy, w: BWeapon, share: number): void {
  e.hp -= hitDamage(e, w) * share;
  e.hitFlash = 0.12;
  if (e.hp <= 0) kill(sim, e);
}

function kill(sim: BattleSim, e: BEnemy): void {
  e.alive = false;
  sim.kills += 1;
  sim.killed[e.def.id] = (sim.killed[e.def.id] ?? 0) + 1;
  const salvage = (e.def.salvage + sim.salvageBonus) * (e.elite ? BALANCE.scaling.eliteSalvage : 1);
  sim.salvage += salvage;
  if (e.def.boss) {
    sim.bossKilled = true;
    sim.events.push({ t: sim.time, kind: 'bossdown', x: e.x, y: e.y, weight: 16 });
  } else sim.events.push({ t: sim.time, kind: 'kill', x: e.x, y: e.y, weight: 1 + salvage * 0.5 });
  if (e.ability?.kind === 'split') {
    for (let i = 0; i < (e.ability.count ?? 2); i++) spawnEnemy(sim, e.ability.enemy ?? 'skitter', Math.max(0, e.dist - 0.2 * i), e.lane + (i - 1.5) * 0.15, false);
    sim.events.push({ t: sim.time, kind: 'split', x: e.x, y: e.y, weight: 4 });
  }
}

/** Put one creature on the road, with season, scaling and elite modifiers applied. */
export function spawnEnemy(sim: BattleSim, id: string, dist: number, lane: number, elite: boolean): BEnemy {
  const def = ENEMIES[id];
  const shift = def.seasonal?.[sim.season];
  const pos = positionAt(sim, dist, lane);
  const bossScale = def.boss === 'major' ? 1 + BOSS.hpPerMonth * sim.monthIndex : def.boss === 'lesser' ? 1 + LESSER_BOSS.hpPerMonth * sim.monthIndex : 1;
  const hp = Math.round(def.hp * sim.mods.hp * bossScale * (shift?.hp ?? 1) * (elite ? BALANCE.scaling.eliteHp : 1));
  const e: BEnemy = {
    id: sim.nextEnemyId++, def, hp, maxHp: hp, dist, lane, x: pos.x, y: pos.y, alive: true, leaked: false, hitFlash: 0,
    speed: def.speed * sim.mods.speed * (shift?.speed ?? 1),
    armor: def.armor + sim.mods.armor + (shift?.armor ?? 0) + (elite ? BALANCE.scaling.eliteArmor : 0),
    blocked: false, elite,
    resist: { ...def.resist, ...shift?.resist },
    ability: shift?.ability ?? def.ability ?? null,
    abilityTimer: (shift?.ability ?? def.ability)?.every ?? 0,
  };
  sim.enemies.push(e);
  return e;
}

export function runBattleToEnd(sim: BattleSim): void {
  let guard = 0;
  while (!sim.done && guard++ < 100000) stepBattle(sim);
}

/** Fold a finished battle back into the game state. Moves the calendar to day 16. */
export function applyBattleOutcome(state: GameState, sim: BattleSim): BattleReport {
  let ammoUsed = 0;
  let shellsUsed = 0;
  let shots = 0;
  let fought = 0;
  const svcFactor = serviceWorkFactor(state);
  for (const s of sim.shooters) {
    shots += s.shots;
    if (!s.usesAmmo) continue;
    fought += 1;
    ammoUsed += s.ammoGiven.ammo - s.ammo.ammo;
    shellsUsed += s.ammoGiven.shells - s.ammo.shells;
    const m = state.machines.find((x) => x.id === s.id);
    if (m) {
      m.condition = Math.round(s.condition * 10) / 10;
      m.battles += 1;
      const wear = 1 - m.condition / 100;
      m.serviceRemaining = Math.round(m.stats.serviceWork * (0.5 + wear * 2) * svcFactor * 100) / 100;
      m.servicePaid = false;
    }
  }
  state.front.ammo = Math.max(0, state.front.ammo - ammoUsed);
  state.front.shells = Math.max(0, state.front.shells - shellsUsed);
  state.hearth.integrity = Math.max(0, state.hearth.integrity - sim.hearthDamage);
  const casualties = Math.min(state.population.fighters, Math.floor(sim.hearthDamage / 6));
  state.population.fighters -= casualties;
  normalizeAssignments(state);
  state.salvage.pool = sim.salvage;
  state.salvage.killed = { ...sim.killed };
  // blockades: broken ones are gone, damaged ones need repair
  for (const bb of sim.blockades) {
    const b = state.blockades.find((x) => x.id === bb.id);
    if (!b) continue;
    if (bb.broken) {
      state.grid.occupancy[b.tile[1] * state.grid.cols + b.tile[0]] = 0;
      b.hp = 0;
    } else {
      b.hp = Math.max(1, Math.round(bb.hp));
      if (b.hp < b.maxHp) {
        b.serviceRemaining = Math.round((1 - b.hp / b.maxHp) * BLOCKADES[b.type].buildDays * 100) / 100;
        b.servicePaid = false;
      }
    }
  }
  const brokenCount = sim.blockades.filter((b) => b.broken).length;
  state.blockades = state.blockades.filter((b) => b.hp > 0);
  const survived = state.hearth.integrity > 0;
  const report: BattleReport = {
    monthIndex: sim.monthIndex,
    label: sim.label,
    enemies: sim.spawns.length,
    kills: sim.kills,
    leaked: sim.leaked,
    hearthDamage: sim.hearthDamage,
    casualties,
    ammoUsed,
    shots,
    salvagePoints: sim.salvage,
    durationSec: Math.round(sim.time),
    machinesFought: fought,
    blockadesBroken: brokenCount,
    survived,
    shellsUsed,
    boss: sim.boss,
    bossKilled: sim.bossKilled,
    elites: sim.elites,
    killed: { ...sim.killed },
  };
  state.lastBattle = report;
  if (survived && sim.boss && sim.bossKilled) bossTrophy(state, sim.boss);
  if (survived) {
    log(state, `The Fifteenth: ${sim.kills}/${sim.spawns.length} of the Procession fell. ${sim.leaked} reached the gate (−${sim.hearthDamage} hearth${casualties ? `, ${casualties} Fighters lost` : ''}).${brokenCount ? ` ${brokenCount} blockade(s) broken.` : ''}`, sim.leaked === 0 ? 'good' : 'warn');
  } else {
    state.status = 'lost';
    log(state, `The hearth went dark. Hearthfall held for ${state.calendar.monthIndex} month(s).`, 'bad');
  }
  state.calendar.day = BALANCE.schedule.battleDay + 1;
  return report;
}

export function battleSignature(sim: BattleSim): string {
  return `${sim.tick}|${sim.blockades.map((b) => b.hp.toFixed(2)).join(',')}|${sim.kills}|${sim.leaked}|${sim.hearthDamage}|${sim.shooters.map((s) => `${s.id}:${s.shots}:${s.ammo.ammo}/${s.ammo.shells}:${s.condition.toFixed(3)}`).join(',')}`;
}

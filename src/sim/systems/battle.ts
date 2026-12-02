import { BALANCE } from '../../data/balance';
import { ENEMIES, type EnemyDef } from '../../data/enemies';
import { BATTLE_DT } from '../clock';
import { monthLabel } from '../calendar';
import { Rng, hashSeed } from '../rng';
import { log } from '../state';
import type { BattleReport, GameState } from '../types';
import { normalizeAssignments } from '../work';
import { generateWave, type Spawn } from '../waves';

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
}

export interface BWeapon {
  damage: number;
  rate: number;
  range: number;
  cooldown: number;
  elevation: number;
  component: string;
}

export interface BShooter {
  id: number; // machine id, or 0 for the archers
  name: string;
  x: number;
  y: number;
  z: number;
  weapons: BWeapon[];
  ammo: number; // Infinity for archers
  ammoGiven: number;
  condition: number;
  armor: number;
  shots: number;
  usesAmmo: boolean;
}

export interface BShot {
  fromX: number;
  fromY: number;
  fromZ: number;
  toX: number;
  toY: number;
  kind: string;
  age: number;
}

export interface BEvent {
  t: number;
  kind: 'kill' | 'leak' | 'fire' | 'arrive' | 'breach' | 'brute';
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
      weapons: [{ damage: archerDps / 2, rate: 2, range: BALANCE.battle.archerRange, cooldown: 0, elevation: 0, component: 'archers' }],
      ammo: Infinity, ammoGiven: 0, condition: 100, armor: 0, shots: 0, usesAmmo: false,
    });
  }
  // Ammo from the depot is shared out by each machine's appetite.
  const fighting = state.machines.filter((m) => m.condition >= BALANCE.service.minConditionToFight && m.stats.weapons.length > 0);
  const totalAppetite = fighting.reduce((s, m) => s + m.stats.ammoPerMinute, 0);
  const pool = Math.floor(state.stock.ammo);
  for (const m of fighting) {
    const share = totalAppetite > 0 ? Math.floor((pool * m.stats.ammoPerMinute) / totalAppetite) : 0;
    const condFactor = m.condition >= 50 ? 1 : 0.5 + m.condition / 100;
    shooters.push({
      id: m.id, name: m.name, x: m.origin[0] + 0.5, y: m.origin[1] + 0.5, z: m.z,
      weapons: m.stats.weapons.map((w) => ({ ...w, rate: w.rate * condFactor, cooldown: 0 })),
      ammo: share, ammoGiven: share, condition: m.condition, armor: m.stats.armor, shots: 0, usesAmmo: true,
    });
  }
  return {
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
    const def = ENEMIES[sp.enemy];
    const lane = (sim.rng.next() - 0.5) * 0.6;
    const pos = positionAt(sim, 0, lane);
    sim.enemies.push({ id: sim.nextEnemyId++, def, hp: def.hp, maxHp: def.hp, dist: 0, lane, x: pos.x, y: pos.y, alive: true, leaked: false, hitFlash: 0 });
    if (def.id === 'brute') sim.events.push({ t: sim.time, kind: 'brute', x: pos.x, y: pos.y, weight: 6 });
    else if (sim.spawnIndex === 1) sim.events.push({ t: sim.time, kind: 'arrive', x: pos.x, y: pos.y, weight: 4 });
  }

  // move
  for (const e of sim.enemies) {
    if (!e.alive) continue;
    e.hitFlash = Math.max(0, e.hitFlash - dt);
    e.dist += e.def.speed * dt;
    if (e.dist >= sim.pathLength) {
      e.alive = false;
      e.leaked = true;
      sim.leaked += 1;
      sim.hearthDamage += e.def.hearthDamage;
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
      if (s.usesAmmo && s.ammo < 1) {
        w.cooldown = 0;
        continue;
      }
      // target: the enemy in range closest to the city
      let best: BEnemy | null = null;
      for (const e of sim.enemies) {
        if (!e.alive) continue;
        if (Math.hypot(e.x - s.x, e.y - s.y) > w.range) continue;
        if (!best || e.dist > best.dist) best = e;
      }
      if (!best) {
        w.cooldown = 0;
        continue;
      }
      w.cooldown += 1 / w.rate;
      if (w.cooldown < 0) w.cooldown = 0;
      if (s.usesAmmo) {
        s.ammo -= 1;
        s.condition = Math.max(1, s.condition - BALANCE.battle.wearPerShot);
      }
      s.shots += 1;
      const dmg = Math.max(1, w.damage - best.def.armor);
      best.hp -= dmg;
      best.hitFlash = 0.12;
      sim.shots.push({ fromX: s.x, fromY: s.y, fromZ: s.z, toX: best.x, toY: best.y, kind: w.component, age: 0 });
      if (s.usesAmmo && sim.rng.next() < 0.05) sim.events.push({ t: sim.time, kind: 'fire', x: s.x, y: s.y, weight: 1 });
      if (best.hp <= 0) {
        best.alive = false;
        sim.kills += 1;
        sim.salvage += best.def.salvage;
        sim.events.push({ t: sim.time, kind: 'kill', x: best.x, y: best.y, weight: 1 + best.def.salvage * 0.5 });
      }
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

export function runBattleToEnd(sim: BattleSim): void {
  let guard = 0;
  while (!sim.done && guard++ < 100000) stepBattle(sim);
}

/** Fold a finished battle back into the game state. Moves the calendar to day 16. */
export function applyBattleOutcome(state: GameState, sim: BattleSim): BattleReport {
  let ammoUsed = 0;
  let shots = 0;
  let fought = 0;
  for (const s of sim.shooters) {
    shots += s.shots;
    if (!s.usesAmmo) continue;
    fought += 1;
    ammoUsed += s.ammoGiven - s.ammo;
    const m = state.machines.find((x) => x.id === s.id);
    if (m) {
      m.condition = Math.round(s.condition * 10) / 10;
      m.battles += 1;
      const wear = 1 - m.condition / 100;
      m.serviceRemaining = Math.round(m.stats.serviceWork * (0.5 + wear * 2) * 100) / 100;
      m.servicePaid = false;
    }
  }
  state.stock.ammo = Math.max(0, state.stock.ammo - ammoUsed);
  state.hearth.integrity = Math.max(0, state.hearth.integrity - sim.hearthDamage);
  const casualties = Math.min(state.population.fighters, Math.floor(sim.hearthDamage / 6));
  state.population.fighters -= casualties;
  normalizeAssignments(state);
  state.salvage.pool = sim.salvage;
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
    survived,
  };
  state.lastBattle = report;
  if (survived) {
    log(state, `The Fifteenth: ${sim.kills}/${sim.spawns.length} of the Procession fell. ${sim.leaked} reached the gate (−${sim.hearthDamage} hearth${casualties ? `, ${casualties} Fighters lost` : ''}).`, sim.leaked === 0 ? 'good' : 'warn');
  } else {
    state.status = 'lost';
    log(state, `The hearth went dark. Hearthfall held for ${state.calendar.monthIndex} month(s).`, 'bad');
  }
  state.calendar.day = BALANCE.schedule.battleDay + 1;
  return report;
}

export function battleSignature(sim: BattleSim): string {
  return `${sim.tick}|${sim.kills}|${sim.leaked}|${sim.hearthDamage}|${sim.shooters.map((s) => `${s.id}:${s.shots}:${s.ammo}:${s.condition.toFixed(3)}`).join(',')}`;
}

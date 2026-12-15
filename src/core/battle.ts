// Real-time wave simulation for one facility. Pure logic, fixed time step, seeded randomness.
import { balance, enemyDef, facilityDef, itemDef, machineDef } from './content';
import { dirAt, nearestOnPath, pathOf, pointAt, type PathGeom } from './path';
import { chance, rand, weightedPick, type RngState } from './rng';
import { isFireEnemy, seasonEffects } from './season';
import { hasEffect, machineStats, type EffStats } from './stats';
import type { DamageType, EnemyDef, ItemDef, Machine, Rarity } from './types';
import type { WavePlan } from './waves';
import { content } from './content';

export interface BEnemy {
  id: number;
  defId: string;
  hp: number;
  maxHp: number;
  s: number;
  x: number;
  y: number;
  speed: number;
  armor: number;
  flying: boolean;
  boss: boolean;
  escort: boolean;
  alive: boolean;
  slow: number;
  slowUntil: number;
  stunUntil: number;
  burnDps: number;
  burnUntil: number;
  burnSrc: number;
  rotUntil: number;
  rotDrop: number;
  markUntil: number;
  mark: number;
  shieldHit: number[];
  burrowUntil: number;
  nextBurrow: number;
  reflectType: DamageType | null;
  reflectUntil: number;
  phase: number;
  timers: Record<string, number>;
  bellHp: number;
  blocked: boolean;
  haste: number;
  lastHitBy: number;
}

export interface BMachine {
  uid: number;
  defId: string;
  behavior: string;
  st: EffStats;
  x: number;
  y: number;
  s: number; // path distance for on-path machines, -1 otherwise
  onPath: boolean;
  hp: number;
  maxHp: number;
  cooldown: number;
  dead: boolean;
  stunUntil: number;
  blindUntil: number;
  machineSlow: number; // from enemy auras, recomputed every tick
  buff: number;
  buffUntil: number;
  dmgBuff: number;
  dmgBuffUntil: number;
  kills: number;
  shots: number;
  firing: number; // seconds of continuous firing (overheat)
  coolUntil: number;
  idle: number;
  charged: boolean;
  revived: boolean;
  shieldHits: number;
  lastShield: number;
  apStrips: number[]; // expiry times
  mines: number[]; // path positions
  lockTarget: number;
  /** Neighbours whose fire-rate aura reaches this machine (positions are fixed during a wave). */
  auraSrc: BMachine[];
  lockStacks: number;
  killCharge: number;
  critBoostUntil: number;
  critRangeUntil: number;
  killHaste: number;
  killRange: number;
  shotStacks: number[];
  firstKillDone: boolean;
  lastPull: number;
  mirrorOf: number;
  copied?: EffStats;
}

export interface Patch {
  x: number;
  y: number;
  r: number;
  slow: number;
  until: number;
  oil: number;
}

export type Fx =
  | { k: 'shot'; from: number; x1: number; y1: number; x2: number; y2: number; type: DamageType; behavior: string }
  | { k: 'boom'; x: number; y: number; r: number; type: DamageType }
  | { k: 'chain'; pts: [number, number][] }
  | { k: 'death'; x: number; y: number; defId: string }
  | { k: 'drop'; x: number; y: number; rarity: Rarity | 'scrap' }
  | { k: 'text'; x: number; y: number; text: string; tone: 'dmg' | 'crit' | 'heal' | 'gold' | 'info' }
  | { k: 'pulse'; x: number; y: number; r: number; type: DamageType | 'bell' }
  | { k: 'hitMachine'; uid: number }
  | { k: 'leak'; x: number; y: number };

export interface Battle {
  facilityId: string;
  day: number;
  plan: WavePlan;
  t: number;
  tick: number;
  enemies: BEnemy[];
  machines: BMachine[];
  spawns: { at: number; defId: string; escort: boolean }[];
  patches: Patch[];
  fx: Fx[];
  recordFx: boolean;
  done: boolean;
  fell: boolean;
  leaked: number;
  leakedBy: Record<string, number>;
  kills: number;
  spawned: number;
  total: number;
  drops: string[];
  gold: number;
  nextId: number;
  bossKilled?: string;
  bossId?: number;
  seasonDrop: number;
  dropMult: number;
}

const DT = () => 1 / balance().tickRate;
const SIZE_BIG = 0.45;

// ---------- Setup ----------

export function createBattle(rng: RngState, facilityId: string, day: number, plan: WavePlan, machines: Machine[], opts: { recordFx: boolean; dropMult?: number }): Battle {
  const b = balance();
  const g = pathOf(facilityDef(facilityId).map);
  const bms: BMachine[] = [];
  for (const m of machines) {
    if (!m.pos || m.destroyed) continue;
    const d = machineDef(m.defId);
    const st = machineStats(m, facilityId, day);
    const isBarricade = d.behavior === 'barricade' || d.behavior === 'decoy';
    const maxHp = st.hp;
    const hp = isBarricade ? Math.min(m.hp, maxHp) : maxHp;
    bms.push({
      uid: m.uid, defId: m.defId, behavior: d.behavior, st, x: m.pos.x, y: m.pos.y,
      s: d.placement === 'on' ? (m.pathS ?? nearestOnPath(g, m.pos.x, m.pos.y).s) : -1,
      onPath: d.placement === 'on', hp, maxHp, cooldown: rand(rng) * 0.4, dead: hp <= 0,
      stunUntil: 0, blindUntil: 0, machineSlow: 0, buff: 0, buffUntil: 0, dmgBuff: 0, dmgBuffUntil: 0,
      kills: 0, shots: 0, firing: 0, coolUntil: 0, idle: 0, charged: false, revived: false, shieldHits: 0, lastShield: -99,
      apStrips: [], mines: [], lockTarget: -1, lockStacks: 0, killCharge: 0, critBoostUntil: 0, critRangeUntil: 0,
      killHaste: 0, killRange: 0, shotStacks: [], firstKillDone: false, lastPull: 0, mirrorOf: -1, auraSrc: [],
    });
  }
  for (const o of bms) {
    const af = hasEffect(o.st, 'auraFireRate');
    if (!af) continue;
    for (const m of bms) if (m !== o && Math.hypot(o.x - m.x, o.y - m.y) <= Number(af.radius)) m.auraSrc.push(o);
  }
  // Mirrors copy their nearest attacking neighbour.
  for (const mm of bms) {
    if (mm.behavior !== 'mirror') continue;
    const d = machineDef(mm.defId);
    const cr = d.params?.copyRange ?? 1.8;
    let best: BMachine | null = null;
    let bd = Infinity;
    for (const o of bms) {
      if (o === mm || o.behavior === 'mirror' || o.st.damage <= 0) continue;
      const dist = Math.hypot(o.x - mm.x, o.y - mm.y);
      if (dist <= cr && dist < bd) { bd = dist; best = o; }
    }
    if (best) {
      const p = d.params?.copyPower ?? 0.7;
      mm.mirrorOf = best.uid;
      mm.copied = { ...best.st, damage: best.st.damage * p * (mm.st.damage / d.damage), burn: best.st.burn * p, fireRate: best.st.fireRate * (d.fireRate / 1.0), range: Math.max(mm.st.range, best.st.range * 0.9), effects: mm.st.effects, hp: mm.st.hp, armor: mm.st.armor };
    }
  }

  const spawns: Battle['spawns'] = [];
  let t = 1;
  for (const grp of plan.groups) {
    for (let i = 0; i < grp.count; i++) {
      spawns.push({ at: t, defId: grp.defId, escort: !!grp.escort });
      t += b.spawnSpacing * (enemyDef(grp.defId).group >= 8 ? 0.45 : 1);
    }
    t += b.groupSpacing;
  }
  const se = seasonEffects(facilityId, day);
  return {
    facilityId, day, plan, t: 0, tick: 0, enemies: [], machines: bms, spawns, patches: [], fx: [], recordFx: opts.recordFx,
    done: false, fell: false, leaked: 0, leakedBy: {}, kills: 0, spawned: 0, total: spawns.length + extraSpawnEstimate(plan),
    drops: [], gold: 0, nextId: 1, seasonDrop: se.dropChance, dropMult: opts.dropMult ?? 1,
  };
}

function extraSpawnEstimate(plan: WavePlan): number {
  let n = 0;
  for (const g of plan.groups) if (g.defId === 'pale_ferryman') n += 4 * g.count;
  return n;
}

function spawnEnemy(bt: Battle, rng: RngState, defId: string, s: number, escort: boolean): BEnemy {
  const def = enemyDef(defId);
  const plan = bt.plan;
  const se = seasonEffects(bt.facilityId, bt.day);
  // Bosses are already sized to the wave; the winter HP bonus applies to the rank and file only.
  let hpMult = plan.hpMult * (def.boss ? 1 : 1 + se.frostEnemyHp);
  if (isFireEnemy(defId)) hpMult *= 1 + se.fireEnemyPower;
  const hp = Math.round((def.boss && plan.bossHp ? plan.bossHp : def.hp) * hpMult);
  const g = pathOf(facilityDef(bt.facilityId).map);
  const p = pointAt(g, s);
  const e: BEnemy = {
    id: bt.nextId++, defId, hp, maxHp: hp, s, x: p.x, y: p.y,
    speed: def.speed * plan.speedMult, armor: Math.min(balance().armorCap, def.armor + (def.armor > 0 ? plan.armorAdd : 0)),
    flying: !!def.flying, boss: !!def.boss, escort, alive: true, slow: 0, slowUntil: 0, stunUntil: 0,
    burnDps: 0, burnUntil: 0, burnSrc: -1, rotUntil: 0, rotDrop: 0, markUntil: 0, mark: 0, shieldHit: [],
    burrowUntil: 0, nextBurrow: def.abilities.includes('burrow') ? 1 + rand(rng) * (def.params?.burrowEvery ?? 7) : Infinity,
    reflectType: null, reflectUntil: 0, phase: 0, timers: {}, bellHp: def.params?.bellHp ? def.params.bellHp * plan.hpMult : 0,
    blocked: false, haste: 0, lastHitBy: -1,
  };
  bt.enemies.push(e);
  if (def.boss) bt.bossId = e.id;
  return e;
}

// ---------- Main step ----------

export function stepBattle(bt: Battle, rng: RngState): void {
  if (bt.done) return;
  const b = balance();
  const dt = DT();
  const fac = facilityDef(bt.facilityId);
  const g = pathOf(fac.map);
  bt.t += dt;
  bt.tick++;

  while (bt.spawns.length && bt.spawns[0].at <= bt.t) {
    const sp = bt.spawns.shift()!;
    spawnEnemy(bt, rng, sp.defId, 0, sp.escort);
    bt.spawned++;
  }

  // Auras from enemies onto machines
  for (const m of bt.machines) m.machineSlow = 0;
  for (const e of bt.enemies) {
    if (!e.alive) continue;
    e.haste = 0;
  }
  for (const e of bt.enemies) {
    if (!e.alive) continue;
    enemyAbilities(bt, rng, e, dt, g);
  }

  moveEnemies(bt, rng, dt, g);
  if (bt.done) return;

  for (const m of bt.machines) {
    if (m.dead) continue;
    machineTick(bt, rng, m, dt, g);
  }

  // Burn ticks
  for (const e of bt.enemies) {
    if (!e.alive || e.burnUntil <= bt.t || e.burnDps <= 0) continue;
    const src = bt.machines.find((m) => m.uid === e.burnSrc);
    let dmg = e.burnDps * dt;
    if (enemyDef(e.defId).abilities.includes('burnImmune')) continue;
    const inOil = bt.patches.some((p) => p.oil > 0 && p.until > bt.t && Math.hypot(p.x - e.x, p.y - e.y) <= p.r);
    if (inOil) dmg *= 1.5;
    applyDamage(bt, rng, e, dmg, 'fire', src ?? null, { direct: false, isBurn: true });
  }

  bt.patches = bt.patches.filter((p) => p.until > bt.t);

  const remaining = bt.enemies.some((e) => e.alive) || bt.spawns.length > 0;
  if (!remaining) bt.done = true;
  if (bt.t > b.maxBattleSeconds) {
    for (const e of bt.enemies) if (e.alive) { e.alive = false; bt.leaked++; }
    bt.fell = bt.leaked >= b.facilityIntegrity;
    bt.done = true;
  }
  if (bt.enemies.length > 400) bt.enemies = bt.enemies.filter((e) => e.alive);
}

function enemyAbilities(bt: Battle, rng: RngState, e: BEnemy, dt: number, g: PathGeom): void {
  const def = enemyDef(e.defId);
  const P = def.params ?? {};
  const abilities = def.phases ? def.phases[e.phase].abilities : def.abilities;
  const t = bt.t;
  const timer = (k: string, every: number) => {
    const v = (e.timers[k] ?? every * 0.6) - dt;
    if (v <= 0) { e.timers[k] = every; return true; }
    e.timers[k] = v;
    return false;
  };
  for (const ab of abilities) {
    switch (ab) {
      case 'burnAura':
        for (const m of bt.machines) if (!m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.auraRange ?? 1)) damageMachine(bt, rng, m, (P.auraDps ?? 6) * dt, e);
        break;
      case 'mossAura':
      case 'freezeAura':
        for (const m of bt.machines) if (!m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.auraRange ?? 2)) m.machineSlow = Math.max(m.machineSlow, P.machineSlow ?? 0.2);
        break;
      case 'hasteAura':
        for (const o of bt.enemies) if (o.alive && o !== e && Math.hypot(o.x - e.x, o.y - e.y) <= (P.auraRange ?? 3)) o.haste = Math.max(o.haste, P.haste ?? 0.25);
        break;
      case 'choirHeal':
        if (timer('heal', P.every ?? 3)) {
          for (const o of bt.enemies) {
            if (o.alive && o !== e && o.defId === e.defId && Math.hypot(o.x - e.x, o.y - e.y) <= (P.healRange ?? 3) && o.hp < o.maxHp) {
              o.hp = Math.min(o.maxHp, o.hp + (P.heal ?? 10) * bt.plan.hpMult);
              fx(bt, { k: 'text', x: o.x, y: o.y, text: '+', tone: 'heal' });
            }
          }
        }
        break;
      case 'burrow':
        if (t >= e.nextBurrow) {
          e.burrowUntil = t + (P.burrowTime ?? 3);
          e.nextBurrow = t + (P.burrowEvery ?? 7);
        }
        break;
      case 'leechBite':
        if (timer('bite', P.biteEvery ?? 1.5)) {
          const m = nearestMachine(bt, e.x, e.y, P.biteRange ?? 1.3);
          if (m) {
            damageMachine(bt, rng, m, P.biteDamage ?? 8, e);
            m.apStrips = m.apStrips.filter((x) => x > t);
            if (m.apStrips.length < (P.maxStacks ?? 3)) m.apStrips.push(t + (P.stackTime ?? 10));
          }
        }
        break;
      case 'grab':
        if (timer('grab', P.grabEvery ?? 8)) {
          const m = nearestMachine(bt, e.x, e.y, P.grabRange ?? 3);
          if (m) {
            m.stunUntil = t + (P.grabStun ?? 2.5);
            damageMachine(bt, rng, m, P.grabDamage ?? 30, e);
            fx(bt, { k: 'chain', pts: [[e.x, e.y], [m.x, m.y]] });
          }
        }
        break;
      case 'spores':
        if (timer('spores', P.sporeEvery ?? 5)) {
          const cands = bt.machines.filter((m) => !m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.sporeRange ?? 4));
          if (cands.length) {
            const m = cands[Math.floor(rand(rng) * cands.length)];
            for (const o of bt.machines) if (!o.dead && Math.hypot(o.x - m.x, o.y - m.y) <= 1) damageMachine(bt, rng, o, P.sporeDamage ?? 25, e);
            fx(bt, { k: 'boom', x: m.x, y: m.y, r: 1, type: 'explosive' });
          }
        }
        break;
      case 'shards':
        if (timer('shards', P.shardEvery ?? 4)) {
          for (const m of bt.machines) if (!m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.shardRange ?? 2.2)) damageMachine(bt, rng, m, P.shardDamage ?? 18, e);
          fx(bt, { k: 'pulse', x: e.x, y: e.y, r: P.shardRange ?? 2.2, type: 'physical' });
        }
        break;
      case 'summon':
        if (e.bellHp > 0 && timer('summon', P.summonEvery ?? 10)) {
          for (let i = 0; i < (P.summonCount ?? 2); i++) spawnEnemy(bt, rng, 'hollow_choir', Math.max(0, e.s - 0.4 - i * 0.3), true);
        }
        break;
      case 'summonMites':
        if (e.hp / e.maxHp < 0.5 && timer('mites', P.miteEvery ?? 6)) {
          for (let i = 0; i < (P.miteCount ?? 4); i++) spawnEnemy(bt, rng, 'sporecap_mite', Math.max(0, e.s - 0.3 - i * 0.2), true);
        }
        break;
    }
  }
}

function moveEnemies(bt: Battle, rng: RngState, dt: number, g: PathGeom): void {
  const b = balance();
  const t = bt.t;
  // On-path blockers, sorted by s
  const blockers = bt.machines.filter((m) => m.onPath && !m.dead && (m.behavior === 'barricade' || m.behavior === 'decoy'));
  for (const e of bt.enemies) {
    if (!e.alive) continue;
    const def = enemyDef(e.defId);
    if (e.stunUntil > t) continue;
    let slow = e.slowUntil > t ? e.slow : 0;
    for (const p of bt.patches) if (p.until > t && !e.flying && Math.hypot(p.x - e.x, p.y - e.y) <= p.r) slow = Math.max(slow, p.slow);
    for (const m of bt.machines) {
      if (m.dead) continue;
      const sf = hasEffect(m.st, 'slowField');
      if (sf && Math.hypot(m.x - e.x, m.y - e.y) <= Number(sf.radius ?? 1)) slow = Math.max(slow, Number(sf.value));
    }
    if (e.boss) slow *= 0.5;
    slow = Math.min(b.slowCap, slow);
    const phaseMult = def.phases?.[e.phase]?.speedMult ?? 1;
    let v = e.speed * (1 - slow) * (1 + e.haste) * phaseMult;
    if (e.burrowUntil > t) v *= 1.1;
    let ns = e.s + v * dt;
    e.blocked = false;
    if (!e.flying) {
      for (const m of blockers) {
        if (m.dead) continue;
        if (m.s > e.s - 0.05 && m.s < ns + 0.35) {
          ns = Math.min(ns, m.s - 0.35);
          if (ns < e.s) ns = e.s;
          e.blocked = true;
          // Attack the blocker
          const siegeSlow = machineDef(m.defId).params?.siegeSlow ?? 0;
          const flood = machineDef(m.defId).params?.flood ?? 0;
          damageMachine(bt, rng, m, def.siege * bt.plan.hpMult ** 0.5 * (1 - siegeSlow - flood * 0.5) * dt, e, true);
          if (m.st.effects.some((x) => x.kind === 'thornSlow')) { e.slow = Math.max(e.slow, 0.1); e.slowUntil = t + 2; }
          const thorns = machineDef(m.defId).thorns ?? 0;
          if (thorns > 0) applyDamage(bt, rng, e, thorns * (1 + (m.st.damage > 0 ? 0 : 0)) * dt, 'physical', m, { direct: false });
          const trail = machineDef(m.defId).params?.trailSlow;
          if (trail) { e.slow = Math.max(e.slow, trail); e.slowUntil = t + 2; }
          const alarm = machineDef(m.defId).params?.alarm;
          if (alarm) for (const o of bt.machines) if (!o.dead && Math.hypot(o.x - m.x, o.y - m.y) <= 3) { o.buff = Math.max(o.buff, alarm); o.buffUntil = t + 0.5; }
          break;
        }
      }
    }
    e.s = ns;
    const p = pointAt(g, e.s);
    e.x = p.x;
    e.y = p.y;
    if (e.flying) {
      // Fliers drift a little off the road so they read as airborne.
      const d = dirAt(g, e.s);
      const off = Math.sin(e.id * 1.7 + t * 1.3) * 0.25;
      e.x += -d.y * off;
      e.y += d.x * off;
    }
    // Mines
    if (!e.flying) {
      for (const m of bt.machines) {
        if (m.dead || m.behavior !== 'mines' || m.mines.length === 0) continue;
        const idx = m.mines.findIndex((ms) => Math.abs(ms - e.s) < 0.35);
        if (idx >= 0) {
          const ms = m.mines.splice(idx, 1)[0];
          const mp = pointAt(g, ms);
          const st = m.st;
          const r = Math.max(0.6, st.splash || 0.9);
          for (const o of bt.enemies) {
            if (o.alive && !o.flying && Math.hypot(o.x - mp.x, o.y - mp.y) <= r) {
              applyDamage(bt, rng, o, st.damage * damageMult(bt, m), st.damageType, m, { direct: false });
              if (st.slow > 0) { o.slow = Math.max(o.slow, st.slow); o.slowUntil = t + st.slowDuration; }
            }
          }
          fx(bt, { k: 'boom', x: mp.x, y: mp.y, r, type: st.damageType });
        }
      }
    }
    if (e.alive && e.s >= g.length) {
      e.alive = false;
      bt.leaked++;
      bt.leakedBy[e.defId] = (bt.leakedBy[e.defId] ?? 0) + 1;
      fx(bt, { k: 'leak', x: e.x, y: e.y });
      if (bt.leaked >= b.facilityIntegrity) {
        bt.fell = true;
        bt.done = true;
        return;
      }
    }
  }
}

// ---------- Machines ----------

function damageMult(bt: Battle, m: BMachine): number {
  const t = bt.t;
  let mult = 1 + (m.dmgBuffUntil > t ? m.dmgBuff : 0);
  for (const ef of m.st.effects) {
    switch (ef.kind) {
      case 'waveStartBonus': if (t < Number(ef.time)) mult += Number(ef.value); break;
      case 'idleDamage': mult += Math.min(Number(ef.max), Number(ef.value) * m.idle); break;
      case 'veteran': break;
    }
  }
  return mult;
}

function fireRateMult(bt: Battle, m: BMachine): number {
  const t = bt.t;
  let mult = 1 + (m.buffUntil > t ? m.buff : 0) - m.machineSlow;
  if (m.critBoostUntil > t) mult += Number(hasEffect(m.st, 'critHaste')?.value ?? 0);
  mult += m.killHaste;
  m.shotStacks = m.shotStacks.filter((x) => x > t);
  const ss = hasEffect(m.st, 'shotStack');
  if (ss) mult += Number(ss.value) * m.shotStacks.length;
  const su = hasEffect(m.st, 'spinUp');
  if (su) mult += Number(su.value) * Math.min(1, m.firing / Number(su.time));
  const vet = hasEffect(m.st, 'veteran');
  if (vet) mult += 0; // applied at wave level through wavesFought
  // Neighbour auras
  for (const o of m.auraSrc) if (!o.dead) mult += Number(hasEffect(o.st, 'auraFireRate')?.value ?? 0);
  return Math.max(0.15, mult);
}

function targetable(m: BMachine, st: EffStats, e: BEnemy, t: number): boolean {
  if (!e.alive) return false;
  if (e.burrowUntil > t && !hasEffect(st, 'revealHidden')) return false;
  if (st.targets === 'ground' && e.flying) return false;
  if (st.targets === 'air' && !e.flying) return false;
  return true;
}

function effRange(bt: Battle, m: BMachine, st: EffStats): number {
  let r = st.range * (1 + m.killRange);
  if (m.critRangeUntil > bt.t) r += Number(hasEffect(st, 'critRange')?.value ?? 0);
  return r;
}

function inRange(m: BMachine, st: EffStats, e: BEnemy, range: number): boolean {
  const d = Math.hypot(e.x - m.x, e.y - m.y);
  return d <= range + 0.15 && d >= st.minRange;
}

function pickTarget(bt: Battle, m: BMachine, st: EffStats): BEnemy | null {
  const range = effRange(bt, m, st);
  const fam = machineDef(m.defId).family;
  let best: BEnemy | null = null;
  let bestScore = -Infinity;
  const weakest = !!hasEffect(st, 'targetWeakest');
  const biggest = m.behavior === 'magnet' || fam === 'sniper' || (hasEffect(st, 'nthBiggest') && m.shots % Number(hasEffect(st, 'nthBiggest')!.n) === 0);
  for (const e of bt.enemies) {
    if (!targetable(m, st, e, bt.t) || !inRange(m, st, e, range)) continue;
    let score: number;
    if (m.lockTarget === e.id && hasEffect(st, 'lockOn')) score = 1e9;
    else if (m.behavior === 'rot') score = e.rotUntil > bt.t ? e.s - 1000 : e.s;
    else if (biggest) score = e.hp + (e.boss ? 1e6 : 0);
    else if (weakest) score = -e.hp;
    else score = e.s;
    if (score > bestScore) { bestScore = score; best = e; }
  }
  return best;
}

function machineTick(bt: Battle, rng: RngState, m: BMachine, dt: number, g: PathGeom): void {
  const t = bt.t;
  const st = m.copied ?? m.st;
  // Passive item effects
  const regen = hasEffect(st, 'regen');
  if (regen && m.hp < m.maxHp) m.hp = Math.min(m.maxHp, m.hp + Number(regen.value) * dt);
  const fa = hasEffect(st, 'frostAura');
  if (fa) {
    for (const e of bt.enemies) if (e.alive && !e.flying && Math.hypot(e.x - m.x, e.y - m.y) <= Number(fa.radius)) applyDamage(bt, rng, e, Number(fa.dps) * dt, 'frost', m, { direct: false });
  }
  if (m.behavior === 'barricade') return;
  if (m.stunUntil > t || m.blindUntil > t) return;
  const oh = hasEffect(st, 'overheat');
  if (oh && m.coolUntil > t) return;

  const rate = st.fireRate * fireRateMult(bt, m) * (1 + m.killHaste);
  if (rate <= 0) return;
  m.cooldown -= dt * rate;
  if (m.cooldown > 0) {
    return;
  }

  const behavior = m.copied ? machineDef(bt.machines.find((o) => o.uid === m.mirrorOf)!.defId).behavior : m.behavior;
  let fired = false;
  switch (behavior) {
    case 'projectile':
    case 'decoy':
    case 'chain': {
      const target = pickTarget(bt, m, st);
      if (target) {
        fired = true;
        fireAt(bt, rng, m, st, target, behavior === 'chain');
      }
      break;
    }
    case 'pulse': {
      const range = effRange(bt, m, st);
      const hits = bt.enemies.filter((e) => targetable(m, st, e, t) && inRange(m, st, e, range));
      if (hits.length) {
        fired = true;
        for (const e of hits) {
          applyDamage(bt, rng, e, st.damage * damageMult(bt, m), st.damageType, m, { direct: false });
          applySlow(bt, m, st, e);
        }
        fx(bt, { k: 'pulse', x: m.x, y: m.y, r: range, type: st.damageType });
      }
      break;
    }
    case 'tar': {
      const target = pickTarget(bt, m, st);
      if (target) {
        fired = true;
        const d = machineDef(m.defId);
        bt.patches.push({ x: target.x, y: target.y, r: st.splash || 1.2, slow: st.slow || 0.4, until: t + (d.slowDuration ?? 5), oil: d.params?.oil ?? 0 });
        fx(bt, { k: 'shot', from: m.uid, x1: m.x, y1: m.y, x2: target.x, y2: target.y, type: 'physical', behavior: 'tar' });
      }
      break;
    }
    case 'magnet': {
      const target = pickTarget(bt, m, st);
      if (target) {
        fired = true;
        const pull = (machineDef(m.defId).params?.pull ?? 2.5) * (target.boss ? 0.4 : 1);
        target.s = Math.max(0, target.s - pull);
        const p = pointAt(g, target.s);
        fx(bt, { k: 'chain', pts: [[m.x, m.y], [target.x, target.y], [p.x, p.y]] });
        target.x = p.x; target.y = p.y;
        if (st.damage > 0) applyDamage(bt, rng, target, st.damage * damageMult(bt, m), 'physical', m, { direct: true });
      }
      break;
    }
    case 'bell': {
      const d = machineDef(m.defId);
      const buff = d.params?.buff ?? 0.35;
      const time = d.params?.buffTime ?? 2.5;
      const dmgBuff = d.params?.dmgBuff ?? 0;
      const range = effRange(bt, m, st);
      const anyEnemy = bt.enemies.some((e) => e.alive);
      if (anyEnemy) {
        fired = true;
        for (const o of bt.machines) {
          if (o === m || o.dead || Math.hypot(o.x - m.x, o.y - m.y) > range) continue;
          o.buff = Math.max(o.buffUntil > t ? o.buff : 0, buff);
          o.buffUntil = t + time;
          if (dmgBuff) { o.dmgBuff = dmgBuff; o.dmgBuffUntil = t + time; }
        }
        fx(bt, { k: 'pulse', x: m.x, y: m.y, r: range, type: 'bell' });
      }
      break;
    }
    case 'mines': {
      const d = machineDef(m.defId);
      const max = d.params?.maxMines ?? 5;
      if (m.mines.length < max) {
        // Lay a mine at a random road spot within range, ahead of the layer.
        const range = effRange(bt, m, st);
        const cands: number[] = [];
        for (let s = Math.max(0, m.s - range); s <= Math.min(g.length - 1, m.s + range); s += 0.5) {
          const p = pointAt(g, s);
          if (Math.hypot(p.x - m.x, p.y - m.y) <= range && !m.mines.some((x) => Math.abs(x - s) < 0.6)) cands.push(s);
        }
        if (cands.length) {
          fired = true;
          m.mines.push(cands[Math.floor(rand(rng) * cands.length)]);
        }
      }
      break;
    }
    case 'rot': {
      const target = pickTarget(bt, m, st);
      if (target) {
        fired = true;
        const d = machineDef(m.defId);
        const r = st.splash || 1.2;
        for (const e of bt.enemies) {
          if (e.alive && !e.flying && Math.hypot(e.x - target.x, e.y - target.y) <= r) {
            e.rotUntil = t + (d.params?.rotTime ?? 8);
            e.rotDrop = Math.max(e.rotDrop, d.params?.rotDrop ?? 0.6);
            if (d.params?.rotGold) e.timers.rotGold = d.params.rotGold;
          }
        }
        fx(bt, { k: 'shot', from: m.uid, x1: m.x, y1: m.y, x2: target.x, y2: target.y, type: 'physical', behavior: 'rot' });
        fx(bt, { k: 'boom', x: target.x, y: target.y, r, type: 'frost' });
      }
      break;
    }
    default:
      break;
  }
  if (fired) {
    m.cooldown += 1;
    if (m.cooldown < 0) m.cooldown = 0;
    m.shots++;
    m.firing += 1 / Math.max(0.1, rate);
    m.idle = 0;
    if (hasEffect(st, 'shotStack')) m.shotStacks.push(t + Number(hasEffect(st, 'shotStack')!.time));
    if (oh && m.firing >= Number(oh.after)) { m.coolUntil = t + Number(oh.cool); m.firing = 0; }
  } else {
    m.cooldown = 0;
    m.idle += dt;
    m.firing = Math.max(0, m.firing - dt * 2);
    const ri = hasEffect(st, 'regenIdle');
    if (ri && m.hp < m.maxHp) m.hp = Math.min(m.maxHp, m.hp + Number(ri.value) * dt);
    const sc = hasEffect(st, 'storeCharge');
    if (sc && m.idle >= Number(sc.after)) m.charged = true;
  }
}

function fireAt(bt: Battle, rng: RngState, m: BMachine, st: EffStats, target: BEnemy, isChain: boolean): void {
  const t = bt.t;
  let dmg = st.damage * damageMult(bt, m);
  // Crit
  let crit = chance(rng, st.crit + (m.critBoostUntil > t ? 0 : 0));
  const nc = hasEffect(st, 'nthCrit');
  if (nc && (m.shots + 1) % Number(nc.n) === 0) crit = true;
  if (crit) dmg *= st.critMult;
  if (m.charged) {
    dmg *= Number(hasEffect(st, 'storeCharge')?.mult ?? 2);
    m.charged = false;
  }
  const kcd = hasEffect(st, 'killChargeDouble');
  if (kcd && m.killCharge >= Number(kcd.n)) { dmg *= 2; m.killCharge = 0; }
  const burst = hasEffect(st, 'burst');
  if (burst && m.shots % 3 === 0) dmg *= 1 + Number(burst.value);
  if (hasEffect(st, 'critCharge') && m.critBoostUntil > t) dmg *= 1 + Number(hasEffect(st, 'critCharge')!.value);
  const lock = hasEffect(st, 'lockOn');
  if (lock) {
    if (m.lockTarget === target.id) m.lockStacks++;
    else { m.lockTarget = target.id; m.lockStacks = 0; }
    dmg *= 1 + Math.min(Number(lock.max), Number(lock.value) * m.lockStacks);
  }
  const behavior = m.behavior;
  fx(bt, { k: 'shot', from: m.uid, x1: m.x, y1: m.y, x2: target.x, y2: target.y, type: st.damageType, behavior: isChain ? 'chain' : machineDef(m.defId).family });
  if (crit) fx(bt, { k: 'text', x: target.x, y: target.y, text: 'CRIT', tone: 'crit' });

  const hit = applyDamage(bt, rng, target, dmg, st.damageType, m, { direct: true, crit });
  if (hit) onHitEffects(bt, rng, m, st, target, crit);
  if (crit) {
    if (hasEffect(st, 'critHaste') || hasEffect(st, 'critCharge')) m.critBoostUntil = t + Number(hasEffect(st, 'critHaste')?.time ?? 2);
    if (hasEffect(st, 'critRange')) m.critRangeUntil = t + Number(hasEffect(st, 'critRange')!.time);
    const cm = hasEffect(st, 'critMark');
    if (cm) { target.mark = Math.max(target.mark, Number(cm.value)); target.markUntil = t + 3; }
    const cs = hasEffect(st, 'critSlow');
    if (cs) { target.slow = Math.max(target.slow, Number(cs.value)); target.slowUntil = t + Number(cs.time); }
  }
  // Spotter marks
  const mark = machineDef(m.defId).params?.mark;
  if (mark) { target.mark = Math.max(target.mark, mark); target.markUntil = t + (machineDef(m.defId).params?.markTime ?? 4); }

  // Splash
  let splash = st.splash;
  const ns = hasEffect(st, 'nthSplash');
  if (ns && m.shots % Number(ns.n) === 0) splash = Math.max(splash, Number(ns.radius));
  if (splash > 0) {
    for (const e of bt.enemies) {
      if (e === target || !targetable(m, { ...st, targets: st.targets === 'air' ? 'air' : st.targets }, e, t)) continue;
      if (Math.hypot(e.x - target.x, e.y - target.y) <= splash) applyDamage(bt, rng, e, dmg * (st.splashDamage || 0.5), st.damageType, m, { direct: false });
    }
    fx(bt, { k: 'boom', x: target.x, y: target.y, r: splash, type: st.damageType });
  }
  // Pierce (railgun, Thornbrand)
  let pierce = machineDef(m.defId).params?.pierce ?? 0;
  const np = hasEffect(st, 'nthPierce');
  if (np && m.shots % Number(np.n) === 0) pierce = Math.max(pierce, Number(np.value));
  if (pierce > 0) {
    const behind = bt.enemies
      .filter((e) => e !== target && targetable(m, st, e, t) && Math.hypot(e.x - target.x, e.y - target.y) <= 1.6)
      .sort((a, b2) => Math.hypot(a.x - target.x, a.y - target.y) - Math.hypot(b2.x - target.x, b2.y - target.y))
      .slice(0, pierce - 1);
    for (const e of behind) applyDamage(bt, rng, e, dmg * 0.8, st.damageType, m, { direct: true });
  }
  // Chains: arc towers chain natively; other machines chain from the Chain targets stat.
  let chainN = st.chain;
  if (hasEffect(st, 'seasonChain') && seasonEffects(bt.facilityId, bt.day).season === hasEffect(st, 'seasonChain')!.season) chainN += 1;
  if (hasEffect(st, 'veteranChain')) chainN += 1;
  const ec = hasEffect(st, 'extraChain');
  if (ec) chainN += Number(ec.value);
  if (chainN > 0) {
    let falloff = st.chainFalloff;
    const cf = hasEffect(st, 'chainFalloff');
    if (cf) falloff = Number(cf.value);
    const hitIds = new Set([target.id]);
    let cur = target;
    let cd = dmg;
    const pts: [number, number][] = [[cur.x, cur.y]];
    for (let i = 0; i < chainN; i++) {
      let next: BEnemy | null = null;
      let nd = Infinity;
      for (const e of bt.enemies) {
        if (hitIds.has(e.id) || !targetable(m, st, e, t)) continue;
        const d = Math.hypot(e.x - cur.x, e.y - cur.y);
        if (d <= st.chainRange && d < nd) { nd = d; next = e; }
      }
      if (!next) break;
      if (!(i === 0 && hasEffect(st, 'firstChainFull'))) cd *= 1 - falloff;
      hitIds.add(next.id);
      applyDamage(bt, rng, next, cd, st.damageType, m, { direct: false });
      const stun = hasEffect(st, 'chainStun');
      if (stun) next.stunUntil = Math.max(next.stunUntil, t + Number(stun.value));
      if (st.slow > 0 && behavior === 'chain') applySlow(bt, m, st, next);
      pts.push([next.x, next.y]);
      cur = next;
    }
    if (pts.length > 1 || isChain) fx(bt, { k: 'chain', pts: [[m.x, m.y], ...pts] });
  }
  // Periodic pulls from items
  const pb = hasEffect(st, 'pullBack');
  if (pb && t - m.lastPull >= Number(pb.every) && target.alive) {
    m.lastPull = t;
    target.s = Math.max(0, target.s - Number(pb.dist) * (target.boss ? 0.4 : 1));
  }
}

function onHitEffects(bt: Battle, rng: RngState, m: BMachine, st: EffStats, e: BEnemy, crit: boolean): void {
  const t = bt.t;
  if (st.burn > 0 && e.alive) {
    let burn = st.burn;
    const bb = hasEffect(st, 'bossBurn');
    if (bb && bt.plan.boss) burn *= 1 + Number(bb.value);
    e.burnDps = Math.max(e.burnUntil > t ? e.burnDps : 0, burn);
    e.burnUntil = t + balance().burnDuration;
    e.burnSrc = m.uid;
  }
  const hb = hasEffect(st, 'hitBurn');
  if (hb && e.alive) { e.burnDps = Math.max(e.burnUntil > t ? e.burnDps : 0, Number(hb.value)); e.burnUntil = t + 3; e.burnSrc = m.uid; }
  if (st.slow > 0) applySlow(bt, m, st, e);
  const hs = hasEffect(st, 'hitSlow');
  if (hs) { e.slow = Math.max(e.slow, Number(hs.value)); e.slowUntil = Math.max(e.slowUntil, t + Number(hs.time)); }
  const sf = hasEffect(st, 'slowFast');
  if (sf && e.speed > 2.2) { e.slow = Math.max(e.slow, Number(sf.value)); e.slowUntil = t + 1.5; }
  if (hasEffect(st, 'burnSpread') && e.burnUntil > t) {
    const n = bt.enemies.find((o) => o.alive && o !== e && o.burnUntil <= t && Math.hypot(o.x - e.x, o.y - e.y) < 1.2);
    if (n) { n.burnDps = e.burnDps; n.burnUntil = t + 3; n.burnSrc = m.uid; }
  }
  void rng; void crit;
}

function applySlow(bt: Battle, m: BMachine, st: EffStats, e: BEnemy): void {
  if (st.slow <= 0) return;
  let slow = st.slow;
  const ss = hasEffect(st, 'seasonSlow');
  if (ss && seasonEffects(bt.facilityId, bt.day).season === ss.season) slow += Number(ss.value);
  e.slow = Math.max(e.slowUntil > bt.t ? e.slow : 0, slow);
  e.slowUntil = bt.t + (st.slowDuration || 1.2);
  if (hasEffect(st, 'burnSlow') && e.burnUntil > bt.t) e.slow = Math.min(balance().slowCap, e.slow + 0.1);
  void m;
}

// ---------- Damage ----------

export function applyDamage(
  bt: Battle, rng: RngState, e: BEnemy, amount: number, type: DamageType, src: BMachine | null,
  opts: { direct: boolean; crit?: boolean; isBurn?: boolean },
): boolean {
  if (!e.alive || amount <= 0) return false;
  const t = bt.t;
  const def = enemyDef(e.defId);
  const st = src ? (src.copied ?? src.st) : null;
  if (e.burrowUntil > t && !(st && hasEffect(st, 'revealHidden')) && !opts.isBurn) return false;
  if (opts.direct && def.abilities.includes('dodge') && chance(rng, def.params?.dodge ?? 0.2)) {
    fx(bt, { k: 'text', x: e.x, y: e.y, text: 'dodge', tone: 'info' });
    return false;
  }
  if (src && opts.direct && def.abilities.includes('shieldFirstHit') && !e.shieldHit.includes(src.uid)) {
    if (!(opts.crit && st && hasEffect(st, 'critPierceShield'))) {
      e.shieldHit.push(src.uid);
      fx(bt, { k: 'text', x: e.x, y: e.y, text: 'block', tone: 'info' });
      return false;
    }
  }
  // Reflection (crab-hermit cycles; Glasshorn reflects one type per phase)
  let reflectFrac = 0;
  if (def.abilities.includes('reflect') && !opts.isBurn) {
    if (!e.reflectType || e.reflectUntil <= t) { e.reflectType = type; e.reflectUntil = t + (def.params?.cycle ?? 2); }
    if (e.reflectType === type) reflectFrac = def.params?.reflect ?? 0.3;
  }
  if (def.phases) {
    const ph = def.phases[e.phase];
    if (ph.reflect && ph.reflect === type) reflectFrac = 0.75;
  }
  if (reflectFrac > 0 && src) {
    // The reflected share bounces back at a third of its strength: a warning, not a machine shredder.
    damageMachine(bt, rng, src, amount * reflectFrac * 0.35, e);
    amount *= 1 - reflectFrac;
  }
  // Armor
  if (!opts.isBurn) {
    let ap = st ? st.armorPiercing : 0;
    if (src) ap -= src.apStrips.filter((x) => x > t).length * 0.05;
    for (const ef of st?.effects ?? []) if (ef.kind === 'ignoreArmor') ap += Number(ef.value);
    if (st && hasEffect(st, 'leechStrip') && e.defId === 'rust_leech') ap += 0.15;
    const armor = Math.max(0, e.armor * (1 - Math.max(0, Math.min(1, ap))));
    const typeArmor = type === 'fire' || type === 'frost' ? 0.5 : type === 'electric' ? 0.75 : 1;
    amount *= 1 - armor * typeArmor;
  }
  if (e.markUntil > t) amount *= 1 + e.mark;
  if (st) {
    const sb = hasEffect(st, 'slowedBonus');
    if (sb && e.slowUntil > t) amount *= 1 + Number(sb.value);
    const fb = hasEffect(st, 'flyingBonus');
    if (fb && e.flying) amount *= 1 + Number(fb.value);
  }
  if (e.bellHp > 0) {
    const share = def.params?.bellShare ?? 0.3;
    e.bellHp -= amount * share;
    if (e.bellHp <= 0) fx(bt, { k: 'text', x: e.x, y: e.y, text: 'Bell broken!', tone: 'crit' });
  }
  e.hp -= amount;
  e.lastHitBy = src?.uid ?? e.lastHitBy;
  if (def.phases) {
    const frac = e.hp / e.maxHp;
    const np = frac > 0.66 ? 0 : frac > 0.33 ? 1 : 2;
    if (np !== e.phase) {
      e.phase = np;
      fx(bt, { k: 'text', x: e.x, y: e.y, text: `Phase ${np + 1}`, tone: 'crit' });
    }
  }
  if (e.hp <= 0) killEnemy(bt, rng, e, src);
  return true;
}

function killEnemy(bt: Battle, rng: RngState, e: BEnemy, src: BMachine | null): void {
  const b = balance();
  const def = enemyDef(e.defId);
  const t = bt.t;
  e.alive = false;
  bt.kills++;
  fx(bt, { k: 'death', x: e.x, y: e.y, defId: e.defId });
  const st = src ? (src.copied ?? src.st) : null;
  if (src) {
    src.kills++;
    src.killCharge++;
    const kc = st && hasEffect(st, 'killCooldown');
    if (kc) src.cooldown = Math.max(0, src.cooldown - Number(kc.value) * (src.st.fireRate || 1));
    const kh = st && hasEffect(st, 'killHaste');
    if (kh) src.killHaste = Math.min(0.25, src.killHaste + Number(kh.value));
    const kr = st && hasEffect(st, 'killRange');
    if (kr) src.killRange = Math.min(Number(kr.max), src.killRange + Number(kr.value));
    const kp = st && hasEffect(st, 'killPushback');
    if (kp) {
      const o = bt.enemies.filter((x) => x.alive && !x.boss).sort((a, c) => c.s - a.s)[0];
      if (o) o.s = Math.max(0, o.s - Number(kp.value));
    }
    const fk = st && hasEffect(st, 'firstKillGold');
    if (fk && !src.firstKillDone) { src.firstKillDone = true; bt.gold += Number(fk.value); fx(bt, { k: 'text', x: e.x, y: e.y, text: `+${fk.value}g`, tone: 'gold' }); }
    const eg = st && hasEffect(st, 'escortKillGold');
    if (eg && e.escort) bt.gold += Number(eg.value);
  }
  // Gold per kill
  if (st && st.goldPerKill > 0) bt.gold += def.bounty * st.goldPerKill;
  if (e.rotUntil > t && e.timers.rotGold) bt.gold += e.timers.rotGold;

  // Drops
  let p = def.dropChance * b.dropChanceMult * (1 + (st?.dropChance ?? 0)) * (1 + bt.seasonDrop) * bt.dropMult;
  let tier = def.dropTier;
  const rotten = e.rotUntil > t;
  if (rotten) { p *= 1 + e.rotDrop; tier = Math.min(4, tier + 1); }
  if (st) {
    const cdb = hasEffect(st, 'critDropBoost');
    if (cdb) p += Number(cdb.value);
  }
  let rolls = 1;
  if (st && hasEffect(st, 'extraDropRoll') && chance(rng, Number(hasEffect(st, 'extraDropRoll')!.value))) rolls++;
  if (def.boss) rolls += b.bossExtraDrops + (st && hasEffect(st, 'bossExtraDrop') ? 1 : 0);
  for (let r = 0; r < rolls; r++) {
    if (!def.boss && !chance(rng, Math.min(0.98, p))) continue;
    dropLoot(bt, rng, tier, e.x, e.y);
  }
  if (def.boss) {
    bt.bossKilled = e.defId;
  }

  // Death abilities
  const P = def.params ?? {};
  if (def.abilities.includes('deathBlast')) {
    for (const m of bt.machines) if (!m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.blastRange ?? 1.2)) damageMachine(bt, rng, m, P.blast ?? 15, null);
    fx(bt, { k: 'boom', x: e.x, y: e.y, r: P.blastRange ?? 1.2, type: 'fire' });
  }
  if (def.abilities.includes('blindOnDeath')) {
    for (const m of bt.machines) if (!m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.blindRange ?? 1.2)) m.blindUntil = t + (P.blindTime ?? 2);
  }
  if (def.abilities.includes('timerReset')) {
    for (const m of bt.machines) if (!m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.resetRange ?? 2)) m.cooldown += (P.resetTime ?? 2) * (m.st.fireRate || 1);
  }
  if (def.abilities.includes('spillCorpses')) {
    for (let i = 0; i < (P.corpses ?? 4); i++) spawnEnemy(bt, rng, 'corpse', Math.max(0, e.s - i * 0.25), e.escort);
  }
  // Burning enemies explode (Sunmaw Tooth)
  if (e.burnUntil > t) {
    const burner = bt.machines.find((m) => m.uid === e.burnSrc);
    const be = burner && hasEffect(burner.st, 'burnExplode');
    if (be) for (const o of bt.enemies) if (o.alive && Math.hypot(o.x - e.x, o.y - e.y) <= 1) applyDamage(bt, rng, o, Number(be.value), 'fire', burner!, { direct: false });
  }
}

function dropLoot(bt: Battle, rng: RngState, tier: number, x: number, y: number): void {
  const b = balance();
  if (tier <= 0) {
    bt.gold += b.scrapGold;
    fx(bt, { k: 'drop', x, y, rarity: 'scrap' });
    return;
  }
  const weights = (b.dropTierWeights as Record<string, Record<Rarity, number>>)[String(Math.min(4, tier))];
  const rarity = weightedPick(rng, ['common', 'uncommon', 'rare', 'epic', 'legendary'] as Rarity[], (r) => weights[r]);
  const pool = itemsByRarity(rarity);
  const item = pool[Math.floor(rand(rng) * pool.length)];
  bt.drops.push(item.id);
  fx(bt, { k: 'drop', x, y, rarity });
}

let rarityCache: Map<Rarity, ItemDef[]> | null = null;
let rarityCacheSrc: ItemDef[] | null = null;
export function itemsByRarity(r: Rarity): ItemDef[] {
  if (!rarityCache || rarityCacheSrc !== content.items) {
    rarityCache = new Map();
    rarityCacheSrc = content.items;
    for (const it of content.items) {
      if (!rarityCache.has(it.rarity)) rarityCache.set(it.rarity, []);
      rarityCache.get(it.rarity)!.push(it);
    }
  }
  return rarityCache.get(r) ?? [];
}

export function damageMachine(bt: Battle, rng: RngState, m: BMachine, amount: number, from: BEnemy | null, siege = false): void {
  if (m.dead || amount <= 0) return;
  const t = bt.t;
  const st = m.st;
  const ws = hasEffect(st, 'waveStartShield');
  if (ws && t < Number(ws.time)) return;
  const sh = hasEffect(st, 'shieldHits');
  if (sh && !siege && t - m.lastShield >= Number(sh.every) && amount > 2) {
    m.lastShield = t;
    if (Number(sh.every) >= 999 && m.shieldHits > 0) { /* once per wave used */ }
    else { m.shieldHits++; return; }
  }
  let dmg = amount * (1 - st.armor);
  for (const ef of st.effects) if (ef.kind === 'damageReduction') dmg *= 1 - Number(ef.value);
  m.hp -= dmg;
  const rd = hasEffect(st, 'reflectDamage');
  if (rd && from && from.alive) applyDamage(bt, rng, from, dmg * Number(rd.value), 'physical', m, { direct: false });
  const gh = hasEffect(st, 'goldOnHitTaken');
  if (gh && !siege) bt.gold += Number(gh.value) * 0.2;
  if (!siege) fx(bt, { k: 'hitMachine', uid: m.uid });
  if (m.hp <= 0) {
    if (hasEffect(st, 'reviveOnce') && !m.revived) {
      m.revived = true;
      m.hp = m.maxHp * 0.5;
      fx(bt, { k: 'text', x: m.x, y: m.y, text: 'Restart!', tone: 'heal' });
      return;
    }
    m.hp = 0;
    m.dead = true;
    fx(bt, { k: 'boom', x: m.x, y: m.y, r: 0.8, type: 'explosive' });
    const blast = machineDef(m.defId).params?.deathBlast;
    if (blast) {
      for (const e of bt.enemies) if (e.alive && Math.hypot(e.x - m.x, e.y - m.y) <= 1.3) applyDamage(bt, rng, e, blast, 'explosive', m, { direct: false });
      fx(bt, { k: 'boom', x: m.x, y: m.y, r: 1.3, type: 'fire' });
    }
    if (hasEffect(st, 'deathDropRoll')) dropLoot(bt, rng, 2, m.x, m.y);
  }
}

function nearestMachine(bt: Battle, x: number, y: number, r: number): BMachine | null {
  let best: BMachine | null = null;
  let bd = r;
  for (const m of bt.machines) {
    if (m.dead) continue;
    const d = Math.hypot(m.x - x, m.y - y);
    if (d <= bd) { bd = d; best = m; }
  }
  return best;
}

function fx(bt: Battle, f: Fx): void {
  if (bt.recordFx) bt.fx.push(f);
}

export function enemySizeOf(def: EnemyDef): number {
  return def.size ?? SIZE_BIG;
}

export { itemDef };

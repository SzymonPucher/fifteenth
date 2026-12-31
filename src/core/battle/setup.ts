// Building a battle from a wave plan and the facility's placed machines, and spawning enemies.
import { dateOf, seasonOf } from '../calendar';
import { balance, enemyDef, facilityDef, machineDef } from '../content';
import { nearestOnPath, pathOf, pointAt } from '../path';
import { rand, type RngState } from '../rng';
import { isFireEnemy, seasonEffects } from '../season';
import { hasEffect, machineStats } from '../stats';
import { townBonus, type Site } from '../town';
import type { Machine, Pact, TownBonus, WaveBoon } from '../types';
import { loot, type WavePlan } from '../waves';
import type { BEnemy, BMachine, Battle } from './model';
import { oddNum } from './oddities';

export interface BattleOptions {
  recordFx: boolean;
  dropMult?: number;
  /** The settlement with its relics; without it, just the bare site. */
  site?: Site;
  wavesHeld?: number;
  planMult?: number;
  relicMult?: number;
  pacts?: Pact[];
  waveBoons?: WaveBoon[];
}

export function sumPacts(pacts: Pact[]): Partial<TownBonus> {
  const out: Partial<TownBonus> = {};
  for (const p of pacts) {
    for (const [k, v] of Object.entries(p.town ?? {}) as [keyof TownBonus, number | undefined][]) {
      if (typeof v === 'number' && Number.isFinite(v)) out[k] = (out[k] ?? 0) + v;
    }
  }
  return out;
}

export function sumWaveBoons(boons: WaveBoon[]): WaveBoon {
  const out: WaveBoon = {};
  for (const b of boons) {
    for (const [k, v] of Object.entries(b) as [keyof WaveBoon, unknown][]) {
      if (k === 'label') continue;
      if (typeof v === 'number' && Number.isFinite(v)) {
        (out as Record<string, number>)[k] = ((out as Record<string, number>)[k] ?? 0) + v;
      }
    }
  }
  return out;
}

function addTown(target: TownBonus, key: keyof TownBonus, val: number | undefined): void {
  if (typeof val === 'number' && val !== 0 && Number.isFinite(val)) {
    target[key] = (target[key] ?? 0) + val;
  }
}

/** The placed machines as they stand at the start of a fight, with what they do for each other. */
function fieldMachines(rng: RngState, site: Site, day: number, machines: Machine[], pactTown: Partial<TownBonus> = {}, boonSum: Partial<WaveBoon> = {}): BMachine[] {
  const g = pathOf(facilityDef(site.id).map);
  const bms: BMachine[] = [];
  for (const m of machines) {
    if (!m.pos || m.destroyed) continue;
    const d = machineDef(m.defId);
    const st = { ...machineStats(m, site, day) };
    const isBarricade = d.behavior === 'barricade' || d.behavior === 'decoy';
    // Apply pact & waveBoon machine modifiers (damageType adds on top of base machineStats which only included relic townBonus).
    const dmgAdd = (pactTown.damage ?? 0) + (pactTown[d.damageType] ?? 0) + (boonSum[d.damageType] ?? 0);
    if (dmgAdd) st.damage = Math.max(0, st.damage * Math.max(0.2, 1 + dmgAdd));
    const rateAdd = (pactTown.fireRate ?? 0) + (boonSum.fireRate ?? 0);
    if (rateAdd) st.fireRate = Math.max(0.15, st.fireRate * Math.max(0.2, 1 + rateAdd));
    const rangeAdd = (pactTown.range ?? 0) + (boonSum.range ?? 0);
    if (rangeAdd) st.range = Math.max(0.5, st.range * Math.max(0.4, 1 + rangeAdd));
    const critAdd = (pactTown.critChance ?? 0) + (boonSum.critChance ?? 0);
    if (critAdd) st.crit = Math.max(0, Math.min(0.95, st.crit + critAdd));
    if (boonSum.critMult) st.critMult = Math.max(1, st.critMult + boonSum.critMult);
    if (boonSum.chainBonus && (st.damage > 0 || st.chain > 0)) st.chain = Math.max(0, st.chain + Math.round(boonSum.chainBonus));
    if (boonSum.splashMult && st.splash > 0) st.splash = Math.max(0, st.splash * Math.max(0.2, 1 + boonSum.splashMult));
    let maxHp = st.hp;
    if (isBarricade) {
      if (pactTown.blockerHp) maxHp = Math.max(1, Math.round(maxHp * Math.max(0.25, 1 + pactTown.blockerHp)));
      if (pactTown.blockerArmor) st.armor = Math.max(0, Math.min(0.75, st.armor + pactTown.blockerArmor));
      st.hp = maxHp;
    }
    const hp = isBarricade ? Math.min(m.hp, maxHp) : maxHp;
    bms.push({
      uid: m.uid, defId: m.defId, behavior: d.behavior, st, x: m.pos.x, y: m.pos.y,
      s: d.placement === 'on' ? (m.pathS ?? nearestOnPath(g, m.pos.x, m.pos.y).s) : -1,
      onPath: d.placement === 'on', hp, maxHp, cooldown: rand(rng) * 0.4, dead: hp <= 0,
      stunUntil: 0, blindUntil: 0, machineSlow: 0, buff: 0, buffUntil: 0, dmgBuff: 0, dmgBuffUntil: 0,
      kills: 0, shots: 0, firing: 0, coolUntil: 0, idle: 0, charged: false, revived: false, shieldHits: 0, lastShield: -99,
      apStrips: [], mines: [], lockTarget: -1, lockStacks: 0, killCharge: 0, critBoostUntil: 0, critRangeUntil: 0,
      killHaste: 0, killRange: 0, shotStacks: [], firstKillDone: false, lastPull: 0, mirrorOf: -1, auraSrc: [],
      beamOn: -1, beamSince: 0, roadS: -1, killsBefore: m.kills, hits: 0, placeDamage: 0,
    });
  }
  for (const o of bms) {
    const af = hasEffect(o.st, 'auraFireRate');
    if (!af) continue;
    for (const m of bms) if (m !== o && Math.hypot(o.x - m.x, o.y - m.y) <= Number(af.radius)) m.auraSrc.push(o);
  }
  placeEffects(bms, day);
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
      // A small pane cannot throw back a big gun whole: copyMax caps the damage a second it shows.
      const rate = best.st.fireRate * (d.fireRate / 1.0);
      const p = Math.min(d.params?.copyPower ?? 0.7, (d.params?.copyMax ?? Infinity) / Math.max(1, best.st.damage * rate));
      mm.mirrorOf = best.uid;
      mm.copied = { ...best.st, damage: best.st.damage * p * (mm.st.damage / d.damage), burn: best.st.burn * p, fireRate: rate, range: Math.max(mm.st.range, best.st.range * 0.9), effects: d.params?.whole ? [...mm.st.effects, ...best.st.effects] : mm.st.effects, hp: mm.st.hp, armor: mm.st.armor };
      if (d.params?.whole) mm.tricks = { ...machineDef(best.defId).params, ...d.params };
    }
  }
  return bms;
}

/**
 * A machine placed during a wave joins the fight at once. What machines do for their neighbours is worked out anew for all
 * that still stand; their health, cooldowns and kills go on as they were.
 */
export function joinBattle(rng: RngState, bt: Battle, site: Site, machines: Machine[], uid: number): void {
  const live = new Map(bt.machines.map((m) => [m.uid, m]));
  const fresh = fieldMachines(rng, site, bt.day, machines.filter((m) => m.uid === uid || (live.has(m.uid) && !live.get(m.uid)!.dead)), sumPacts(bt.pacts), sumWaveBoons(bt.waveBoons));
  const joined = fresh.find((m) => m.uid === uid);
  if (!joined) return;
  live.set(uid, joined);
  bt.machines.push(joined);
  for (const f of fresh) {
    const { st, placeDamage, mirrorOf, copied, tricks } = f;
    Object.assign(live.get(f.uid)!, { st, placeDamage, mirrorOf, copied, tricks, auraSrc: f.auraSrc.map((o) => live.get(o.uid)!) });
  }
}

export function createBattle(rng: RngState, facilityId: string, day: number, plan: WavePlan, machines: Machine[], opts: BattleOptions): Battle {
  const site = opts.site ?? { id: facilityId };
  const pacts = opts.pacts ?? [];
  const waveBoons = opts.waveBoons ?? [];
  const pactTown = sumPacts(pacts);
  const boonSum = sumWaveBoons(waveBoons);
  const town: TownBonus = { ...townBonus(site) };
  for (const [k, v] of Object.entries(pactTown) as [keyof TownBonus, number | undefined][]) addTown(town, k, v);
  addTown(town, 'armorStrip', boonSum.armorStrip);
  addTown(town, 'burnTime', boonSum.burnTime);
  addTown(town, 'opening', boonSum.opening);
  addTown(town, 'boss', boonSum.bossDmg);
  addTown(town, 'air', boonSum.airDmg);
  addTown(town, 'bounty', boonSum.bounty);
  addTown(town, 'tierUp', boonSum.tierUp);
  addTown(town, 'enemySlow', boonSum.enemySlow);
  addTown(town, 'repair', boonSum.repair);
  addTown(town, 'blockerRevive', boonSum.reviveBlockers);
  addTown(town, 'storm', boonSum.storm);
  addTown(town, 'toll', boonSum.toll);
  addTown(town, 'physical', boonSum.physical);
  addTown(town, 'explosive', boonSum.explosive);
  addTown(town, 'electric', boonSum.electric);
  addTown(town, 'fire', boonSum.fire);
  addTown(town, 'frost', boonSum.frost);
  addTown(town, 'plans', boonSum.extraPlans);

  const b = balance();
  if (town.burnTime !== undefined) town.burnTime = Math.max(-b.burnDuration + 0.5, town.burnTime);
  if (town.enemySlow !== undefined) town.enemySlow = Math.max(-0.5, Math.min(0.5, town.enemySlow));
  if (town.blockerRevive !== undefined) town.blockerRevive = Math.max(0, town.blockerRevive);
  if (town.storm !== undefined) town.storm = Math.max(0, town.storm);
  if (town.toll !== undefined) town.toll = Math.max(0, town.toll);

  const bms = fieldMachines(rng, site, day, machines, pactTown, boonSum);
  const spawns: Battle['spawns'] = [];
  let t = 1;
  for (const grp of plan.groups) {
    for (let i = 0; i < grp.count; i++) {
      spawns.push({ at: t, defId: grp.defId, escort: !!grp.escort });
      t += b.spawnSpacing * (enemyDef(grp.defId).group >= 8 ? 0.45 : 1);
    }
    t += b.groupSpacing;
  }
  // Big late waves arrive faster rather than trickling in for minutes: squeeze spawns into the window.
  const window = b.maxSpawnWindow;
  if (t > window) for (const sp of spawns) sp.at = 1 + ((sp.at - 1) * (window - 1)) / (t - 1);
  const se = seasonEffects(facilityId, day);
  return {
    facilityId, day, plan, t: 0, tick: 0, enemies: [], machines: bms, spawns, patches: [], rollers: [], fx: [], recordFx: opts.recordFx,
    done: false, fell: false, leaked: 0, leakedBy: {}, kills: 0, spawned: 0, total: spawns.length + extraSpawnEstimate(plan),
    drops: [], gold: bms.reduce((a, m) => a + Number(hasEffect(m.st, 'waveGold')?.value ?? 0), 0), nextId: 1, danger: 0, seasonDrop: se.dropChance, dropMult: Math.max(0.1, (opts.dropMult ?? 1) + (boonSum.extraDrops ?? 0)) * loot(plan),
    town, pacts, waveBoons, wavesHeld: opts.wavesHeld ?? 0, secondChances: Math.max(0, town.secondChance ?? 0), revives: Math.max(0, town.revive ?? 0), blockerRevives: Math.max(0, Math.round(town.blockerRevive ?? 0)),
    stomped: false, nextStorm: town.storm && town.storm > 0 ? 60 / town.storm : Infinity, nextToll: town.toll && town.toll > 0 ? 30 / town.toll : Infinity,
    planMult: (opts.planMult ?? 0) * Math.max(0.1, 1 + (town.plans ?? 0)), plans: 0, relicMult: opts.relicMult ?? 1,
  };
}

/** Item effects that depend on where a machine stands and when: neighbours, kin, solitude, the season. */
function placeEffects(bms: BMachine[], day: number): void {
  const near = (a: BMachine, b: BMachine, r: number) => a !== b && Math.hypot(a.x - b.x, a.y - b.y) <= r;
  const season = seasonOf(dateOf(day).month);
  for (const o of bms) {
    for (const ef of o.st.effects) {
      const v = Number(ef.value);
      switch (ef.kind) {
        case 'auraDamage': for (const m of bms) if (near(o, m, Number(ef.radius))) m.placeDamage += v; break;
        case 'auraArmor': for (const m of bms) if (near(o, m, Number(ef.radius))) m.st.armor = Math.min(0.75, m.st.armor + v); break;
        case 'auraRange': for (const m of bms) if (near(o, m, Number(ef.radius))) m.st.range *= 1 + v; break;
        case 'seasonDamage': if (ef.season === season) o.placeDamage += v; break;
        case 'lonely': if (!bms.some((m) => m.behavior !== 'barricade' && near(o, m, 2))) o.placeDamage += v; break;
        case 'kinship': {
          const fam = machineDef(o.defId).family;
          o.placeDamage += Math.min(Number(ef.max), v * bms.filter((m) => near(o, m, 3) && machineDef(m.defId).family === fam).length);
          break;
        }
      }
    }
  }
}

/** How many come out of one of these when it dies, and out of those in turn. */
function carried(defId: string): number {
  const d = enemyDef(defId);
  if (d.abilities.includes('spillCorpses')) return d.params?.corpses ?? 4;
  if (!d.spawn || !d.abilities.includes('spill')) return 0;
  return oddNum(d, 'count') * (1 + carried(d.spawn));
}

function extraSpawnEstimate(plan: WavePlan): number {
  let n = 0;
  for (const g of plan.groups) n += carried(g.defId) * g.count;
  return n;
}

export function spawnEnemy(bt: Battle, rng: RngState, defId: string, s: number, escort: boolean): BEnemy {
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
    speed: def.speed * plan.speedMult, armor: Math.max(0, Math.min(balance().armorCap, Math.min(balance().armorCap, def.armor + (def.armor > 0 ? plan.armorAdd : 0)) * (1 - (bt.town.armorStrip ?? 0)))),
    flying: !!def.flying, boss: !!def.boss, escort, alive: true, slow: 0, slowUntil: 0, stunUntil: 0,
    burnDps: 0, burnUntil: 0, burnSrc: -1, rotUntil: 0, rotDrop: 0, markUntil: 0, mark: 0, shieldHit: [],
    burrowUntil: 0, nextBurrow: def.abilities.includes('burrow') ? 1 + rand(rng) * (def.params?.burrowEvery ?? 7) : Infinity,
    reflectType: null, reflectUntil: 0, phase: 0, timers: {}, bellHp: def.params?.bellHp ? def.params.bellHp * plan.hpMult : 0,
    blocked: false, haste: 0, lastHitBy: -1,
    fearUntil: 0, held: 0, stuck: 0, sting: 0, stingUntil: 0, stingSrc: -1, tolled: false, dropBonus: 0,
  };
  if (def.abilities.includes('ward')) e.ward = e.wardMax = hp * oddNum(def, 'ward');
  bt.enemies.push(e);
  if (def.boss) bt.bossId = e.id;
  return e;
}

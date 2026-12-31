// How the buildings that need a plan fight: flame, beams, wind, things that roll, saws, executioners, tolls, menders,
// horns, gas, rockets and swarms. Called from machineTick when such a machine is ready to act.
import { L } from '../../i18n';
import { coin } from '../../i18n/words';
import { enemyDef, machineDef } from '../content';
import { nearestOnPath, pointAt, type PathGeom } from '../path';
import { chance, type RngState } from '../rng';
import type { EffStats } from '../stats';
import type { MachineDef } from '../types';
import { applyDamage, earn } from './damage';
import { damageMult, effRange, fireAt, heed, inRange, onHitEffects, pickTarget, targetable, taunts } from './machines';
import { fx, lying, type BEnemy, type BMachine, type Battle, type Roller } from './model';
import { afterHit, put, under } from './specials';

/** What holding an enemy back is worth the next time: every shove, scare or grip tires the trick out a little. */
export function grip(e: BEnemy, tire = 1): number {
  const k = 1 / (1 + 0.3 * e.held);
  e.held += tire;
  return k;
}

/** Enemies a machine can hit, inside a cone towards its target when `arc` is less than a full turn. */
function inCone(bt: Battle, m: BMachine, st: EffStats, arc: number): { a: number; r: number; hits: BEnemy[] } | null {
  const target = pickTarget(bt, m, st);
  if (!target) return null;
  const r = effRange(bt, m, st);
  const a = Math.atan2(target.y - m.y, target.x - m.x);
  const half = arc / 2;
  const hits = bt.enemies.filter((e) => {
    if (!targetable(bt, st, e) || !inRange(m, st, e, r)) return false;
    if (e === target || half >= Math.PI) return true;
    let d = Math.abs(Math.atan2(e.y - m.y, e.x - m.x) - a);
    if (d > Math.PI) d = 2 * Math.PI - d;
    return d <= half;
  });
  return { a, r, hits };
}

function hit(bt: Battle, rng: RngState, m: BMachine, st: EffStats, e: BEnemy, amount: number, opts: { direct?: boolean; crit?: boolean; pure?: boolean } = {}): void {
  if (applyDamage(bt, rng, e, amount, st.damageType, m, { direct: false, ...opts }) && e.alive) onHitEffects(bt, m, st, e);
}

/** One damage roll for everything a swing hits. */
function swing(bt: Battle, rng: RngState, m: BMachine, st: EffStats): { dmg: number; crit: boolean } {
  const crit = chance(rng, st.crit);
  return { dmg: st.damage * damageMult(bt, m) * (crit ? st.critMult : 1), crit };
}

const DOES: Record<string, (bt: Battle, rng: RngState, m: BMachine, st: EffStats, d: MachineDef, g: PathGeom) => boolean> = {
  flame(bt, rng, m, st, d) {
    const P = d.params!;
    const c = inCone(bt, m, st, P.arc);
    if (!c) return false;
    const { dmg, crit } = swing(bt, rng, m, st);
    for (const e of c.hits) hit(bt, rng, m, st, e, dmg, { crit });
    fx(bt, { k: 'cone', from: m.uid, x: m.x, y: m.y, a: c.a, arc: P.arc, r: c.r, type: 'fire' });
    return true;
  },

  beam(bt, rng, m, st, d) {
    const P = d.params!;
    const r = effRange(bt, m, st);
    let e = bt.enemies.find((x) => x.id === m.beamOn);
    if (!e || !targetable(bt, st, e) || !inRange(m, st, e, r)) {
      e = pickTarget(bt, m, st) ?? undefined;
      m.beamSince = bt.t;
    } else if (!taunts(e)) {
      const loud = pickTarget(bt, m, st);
      if (loud && taunts(loud)) { e = loud; m.beamSince = bt.t; }
    }
    m.beamOn = e?.id ?? -1;
    if (!e) return false;
    const { dmg, crit } = swing(bt, rng, m, st);
    hit(bt, rng, m, st, e, dmg * (1 + Math.min(P.rampMax, P.ramp * (bt.t - m.beamSince))), { crit, pure: !!P.pierceArmor });
    fx(bt, { k: 'beam', from: m.uid, x1: m.x, y1: m.y, to: e.id, toDef: e.defId, x2: e.x, y2: e.y, type: st.damageType, heat: Math.min(1, (P.ramp * (bt.t - m.beamSince)) / P.rampMax) });
    return true;
  },

  gust(bt, rng, m, st, d, g) {
    const P = d.params!;
    const c = inCone(bt, m, st, P.arc);
    if (!c) return false;
    const { dmg, crit } = swing(bt, rng, m, st);
    for (const e of c.hits) {
      hit(bt, rng, m, st, e, dmg * (e.flying ? 2 : 1), { crit });
      afterHit(bt, m, e, g);
      if (e.alive) push(e, P.push * (e.flying ? 2 : 1) * (e.boss ? 0.25 : 1 - e.armor * 0.5) * grip(e, P.push), g);
    }
    fx(bt, { k: 'cone', from: m.uid, x: m.x, y: m.y, a: c.a, arc: P.arc, r: c.r, type: 'wind' });
    return true;
  },

  roller(bt, _rng, m, st, d, g) {
    const P = d.params!;
    if (m.roadS < 0) m.roadS = nearestOnPath(g, m.x, m.y).s;
    const from = m.roadS;
    if (!bt.enemies.some((e) => targetable(bt, st, e) && e.s < from + 0.3 && from - e.s < P.roll * 0.8)) return false;
    bt.rollers.push({ from: m.uid, defId: d.id, s: from, left: P.roll * (1 + st.itemRange), speed: P.speed, hits: [] });
    const p = pointAt(g, from);
    fx(bt, { k: 'shot', from: m.uid, x1: m.x, y1: m.y, x2: p.x, y2: p.y, type: st.damageType, behavior: 'roller', to: -1, toDef: '' });
    return true;
  },

  saw(bt, rng, m, st, d) {
    const P = d.params!;
    const r = effRange(bt, m, st);
    const hits = bt.enemies.filter((e) => targetable(bt, st, e) && inRange(m, st, e, r));
    if (!hits.length) return false;
    const { dmg, crit } = swing(bt, rng, m, st);
    for (const e of hits) {
      hit(bt, rng, m, st, e, dmg * (P.wounded && e.hp < e.maxHp / 2 ? 1 + P.wounded : 1), { crit });
      if (P.bleed && e.alive) put(bt, e, 'bleed', P.bleed, 3, m.uid);
      if (P.stun && e.alive && !e.boss) e.stunUntil = Math.max(e.stunUntil, bt.t + P.stun * grip(e, 0.5));
    }
    fx(bt, { k: 'bite', from: m.uid, pts: hits.slice(0, 6).map((e) => [e.x, e.y]), type: st.damageType });
    return true;
  },

  execute(bt, rng, m, st, d) {
    const P = d.params!;
    const r = effRange(bt, m, st);
    const all = bt.enemies.filter((e) => targetable(bt, st, e) && inRange(m, st, e, r));
    if (!all.length) return false;
    const near = P.all ? all : heed(all);
    const doomed = near.filter((e) => !e.boss && e.hp <= e.maxHp * P.threshold).sort((a, b) => b.hp - a.hp);
    if (doomed.length) {
      for (const e of P.all ? doomed : doomed.slice(0, 1)) {
        if (P.dropBonus) e.dropBonus = Math.max(e.dropBonus, P.dropBonus);
        fx(bt, { k: 'text', x: e.x, y: e.y, text: '†', tone: 'crit' });
        applyDamage(bt, rng, e, e.hp + 1, st.damageType, m, { direct: false, pure: true, beheads: true, crit: true });
      }
    }
    const { dmg, crit } = swing(bt, rng, m, st);
    if (P.all) for (const e of near) { if (e.alive) hit(bt, rng, m, st, e, dmg, { crit }); }
    else if (!doomed.length) {
      const e = near.reduce((a, b) => (b.hp > a.hp ? b : a));
      hit(bt, rng, m, st, e, dmg * (e.boss ? 1.5 : 1), { crit });
    }
    // One clean cut, and the blade is up again.
    if (P.again && doomed.length) m.cooldown -= P.again;
    fx(bt, P.all ? { k: 'pulse', x: m.x, y: m.y, r, type: 'bell' } : { k: 'bite', from: m.uid, pts: [[(doomed[0] ?? near[0]).x, (doomed[0] ?? near[0]).y]], type: st.damageType });
    return true;
  },

  mender(bt, _rng, m, st, d) {
    const P = d.params!;
    const r = effRange(bt, m, st);
    const near = bt.machines.filter((o) => o !== m && Math.hypot(o.x - m.x, o.y - m.y) <= r);
    let did = false;
    if (P.revive && !m.revived) {
      const o = near.find((x) => x.dead && x.hp <= 0);
      if (o) {
        m.revived = did = true;
        o.dead = false;
        o.hp = o.maxHp * 0.5;
        fx(bt, { k: 'text', x: o.x, y: o.y, text: L('Rebuilt!', 'Odbudowana!'), tone: 'heal' });
      }
    }
    const full = 1 + (P.over ?? 0); // a crane bolts spare plates on top of a sound wall
    let hurt = near.filter((o) => !o.dead && o.hp < o.maxHp * (o.onPath ? full : 1));
    if (P.one) hurt = hurt.sort((a, b) => a.hp / a.maxHp - b.hp / b.maxHp).slice(0, 1);
    for (const o of hurt) {
      o.hp = Math.min(o.maxHp * (o.onPath ? full : 1), o.hp + P.heal + P.healShare * o.maxHp);
      did = true;
      fx(bt, { k: 'text', x: o.x, y: o.y, text: '+', tone: 'heal' });
    }
    if (P.wake) for (const o of near) if (o.stunUntil > bt.t || o.blindUntil > bt.t) { o.stunUntil = o.blindUntil = 0; did = true; }
    if (P.dmgBuff && bt.enemies.some((e) => e.alive)) {
      for (const o of near) if (!o.dead) { o.dmgBuff = Math.max(o.dmgBuffUntil > bt.t ? o.dmgBuff : 0, P.dmgBuff); o.dmgBuffUntil = bt.t + P.buffTime; }
      did = true;
    }
    if (did) fx(bt, { k: 'pulse', x: m.x, y: m.y, r, type: 'bell' });
    return did;
  },

  fear(bt, rng, m, st, d) {
    const P = d.params!;
    const r = effRange(bt, m, st);
    let near = bt.enemies.filter((e) => targetable(bt, st, e) && inRange(m, st, e, r) && (!e.boss || st.damage > 0 || !!P.mark));
    if (P.one) near = heed(near.filter((e) => e.fearUntil <= bt.t)).sort((a, b) => b.hp - a.hp).slice(0, 1);
    if (!near.length) return false;
    const dmg = st.damage * damageMult(bt, m);
    for (const e of near) {
      if (dmg > 0) hit(bt, rng, m, st, e, dmg);
      else if (st.burn > 0 || st.slow > 0) onHitEffects(bt, m, st, e);
      if (!e.alive) continue;
      if (P.mark) { e.mark = Math.max(e.markUntil > bt.t ? e.mark : 0, P.mark); e.markUntil = bt.t + P.markTime; }
      if (!e.boss) e.fearUntil = Math.max(e.fearUntil, bt.t + P.fear * grip(e));
    }
    fx(bt, P.one ? { k: 'chain', from: m.uid, pts: [[m.x, m.y], [near[0].x, near[0].y]] } : { k: 'pulse', x: m.x, y: m.y, r, type: 'wind' });
    return true;
  },

  cloud(bt, _rng, m, st, d) {
    const e = pickTarget(bt, m, st);
    if (!e) return false;
    const P = d.params!;
    bt.patches.push({ x: e.x, y: e.y, r: st.splash || 1.2, slow: st.slow, until: bt.t + P.gasTime, oil: 0, gas: st.damage * damageMult(bt, m), mark: P.gasMark ?? 0, air: st.targets === 'both', src: m.uid, spread: P.spread });
    fx(bt, { k: 'shot', from: m.uid, x1: m.x, y1: m.y, x2: e.x, y2: e.y, type: 'physical', behavior: 'cloud', to: e.id, toDef: e.defId });
    return true;
  },

  salvo(bt, rng, m, st, d) {
    const P = d.params!;
    const r = effRange(bt, m, st);
    const near = bt.enemies.filter((e) => targetable(bt, st, e) && inRange(m, st, e, r));
    if (!near.length) return false;
    near.sort(P.biggest ? (a, b) => b.hp - a.hp : (a, b) => b.s - a.s);
    for (let i = 0; i < P.salvo; i++) {
      const left = heed(near.filter((e) => e.alive));
      if (!left.length) break;
      fireAt(bt, rng, m, st, left[i % left.length], false);
    }
    return true;
  },

  swarm(bt, rng, m, st, d) {
    const P = d.params!;
    const r = effRange(bt, m, st);
    if (P.bomb) {
      const e = pickTarget(bt, m, st);
      if (!e) return false;
      fireAt(bt, rng, m, st, e, false);
      return true;
    }
    const free = bt.enemies.filter((e) => targetable(bt, st, e) && inRange(m, st, e, r) && (P.hold ? !e.boss && e.stunUntil <= bt.t : e.stingUntil <= bt.t));
    if (!free.length) return false;
    const e = heed(free).reduce((a, b) => (b.hp > a.hp ? b : a));
    fx(bt, { k: 'shot', from: m.uid, x1: m.x, y1: m.y, x2: e.x, y2: e.y, type: st.damageType, behavior: 'swarm', to: e.id, toDef: e.defId });
    if (P.hold) {
      const { dmg, crit } = swing(bt, rng, m, st);
      hit(bt, rng, m, st, e, dmg, { crit });
      if (e.alive) e.stunUntil = bt.t + P.hold * grip(e);
    } else {
      e.sting = st.damage * damageMult(bt, m);
      e.stingUntil = bt.t + P.sting;
      e.stingSrc = m.uid;
      onHitEffects(bt, m, st, e);
    }
    return true;
  },

  toll: () => false, // see tollGate and the kill code: it works without firing
};

export const isPlanBehavior = (behavior: string): boolean => behavior in DOES;

/** Let a building of one of these kinds act. Returns whether it did something. */
export function planMachine(bt: Battle, rng: RngState, m: BMachine, st: EffStats, behavior: string, g: PathGeom): boolean {
  const d = m.copied ? machineDef(bt.machines.find((o) => o.uid === m.mirrorOf)!.defId) : machineDef(m.defId);
  return DOES[behavior](bt, rng, m, st, d, g);
}

function push(e: BEnemy, dist: number, g: PathGeom): void {
  e.s = Math.max(0, e.s - dist);
  const p = pointAt(g, e.s);
  e.x = p.x;
  e.y = p.y;
}

/** Everyone who walks through a toll house pays, once. */
export function tollGates(bt: Battle): void {
  for (const m of bt.machines) {
    if (m.dead || m.behavior !== 'toll' || !m.onPath) continue;
    const toll = machineDef(m.defId).params?.toll ?? 0;
    for (const e of bt.enemies) {
      if (!e.alive || e.flying || e.tolled || Math.abs(e.s - m.s) > 0.35) continue;
      e.tolled = true;
      const pay = Math.max(1, enemyDef(e.defId).bounty * toll * (1 + m.st.goldPerKill));
      earn(bt, pay);
      fx(bt, { k: 'text', x: e.x, y: e.y, text: `+${Math.round(pay)}${coin()}`, tone: 'gold' });
    }
  }
}

/** What rolls up the road, and whom it meets there. */
export function moveRollers(bt: Battle, rng: RngState, dt: number, g: PathGeom): void {
  if (!bt.rollers.length) return;
  bt.rollers = bt.rollers.filter((r) => rollOn(bt, rng, r, dt, g));
}

function rollOn(bt: Battle, rng: RngState, r: Roller, dt: number, g: PathGeom): boolean {
  const m = bt.machines.find((o) => o.uid === r.from);
  if (!m) return false;
  const st = m.copied ?? m.st;
  const P = machineDef(r.defId).params!;
  const step = r.speed * dt;
  r.s -= step;
  r.left -= step;
  const p = pointAt(g, Math.max(0, r.s));
  for (const e of bt.enemies) {
    if (!e.alive || e.flying || e.burrowUntil > bt.t || lying(bt, e) || Math.abs(e.s - r.s) > 0.45 || r.hits.includes(e.id)) continue;
    r.hits.push(e.id);
    const { dmg, crit } = swing(bt, rng, m, st);
    if (P.burst) {
      const reach = Math.max(0.8, st.splash);
      for (const o of bt.enemies) if (o.alive && !o.flying && Math.hypot(o.x - p.x, o.y - p.y) <= reach) hit(bt, rng, m, st, o, dmg, { crit });
      fx(bt, { k: 'boom', x: p.x, y: p.y, r: reach, type: st.damageType });
      return false;
    }
    hit(bt, rng, m, st, e, dmg, { crit });
    if (P.shove && e.alive) push(e, P.shove * (e.boss ? 0.25 : 1) * grip(e), g);
  }
  return r.left > 0 && r.s > 0;
}

/** Gas and stings eat at whoever is in them. */
export function gasAndStings(bt: Battle, rng: RngState, dt: number): void {
  const clouds = bt.patches.filter((p) => p.gas && p.until > bt.t);
  for (const e of bt.enemies) {
    if (!e.alive) continue;
    if (clouds.length) {
      const inside = clouds.filter((c) => (c.air || !e.flying) && Math.hypot(c.x - e.x, c.y - e.y) <= c.r).sort((a, b) => b.gas! - a.gas!);
      let share = 1;
      for (const c of inside) {
        if (c.mark) { e.mark = Math.max(e.markUntil > bt.t ? e.mark : 0, c.mark); e.markUntil = Math.max(e.markUntil, bt.t + 0.5); }
        // Every further cloud in the same spot adds half as much as the one before.
        applyDamage(bt, rng, e, c.gas! * share * dt, 'physical', bt.machines.find((o) => o.uid === c.src) ?? null, { direct: false, isBurn: true });
        share /= 2;
        if (!e.alive) break;
      }
    }
    const bleed = under(bt, e, 'bleed');
    if (bleed) applyDamage(bt, rng, e, bleed * dt, 'physical', bt.machines.find((o) => o.uid === e.on!.bleed!.src) ?? null, { direct: false, isBurn: true });
    if (e.alive && e.stingUntil > bt.t) applyDamage(bt, rng, e, e.sting * dt, 'physical', bt.machines.find((o) => o.uid === e.stingSrc) ?? null, { direct: false, isBurn: true });
  }
}

/** The swarm on a dead enemy looks for the next one close by. */
export function swarmOn(bt: Battle, e: BEnemy): void {
  if (e.stingUntil <= bt.t) return;
  let best: BEnemy | null = null;
  let bd = 2.6;
  for (const o of bt.enemies) {
    if (!o.alive || o.stingUntil > bt.t) continue;
    const d = Math.hypot(o.x - e.x, o.y - e.y);
    if (d < bd) { bd = d; best = o; }
  }
  if (!best) return;
  best.sting = e.sting;
  best.stingUntil = e.stingUntil + 0.5;
  best.stingSrc = e.stingSrc;
}

/** What salvage yards and mints near a death add: a share more drop chance, and a share of the enemy's worth in gold. */
export function tollOnDeath(bt: Battle, e: BEnemy): { salvage: number; bounty: number } {
  let salvage = 0;
  let bounty = 0;
  for (const m of bt.machines) {
    if (m.dead || m.behavior !== 'toll' || m.onPath || m.stunUntil > bt.t || Math.hypot(m.x - e.x, m.y - e.y) > m.st.range) continue;
    const P = machineDef(m.defId).params!;
    salvage = Math.max(salvage, (P.salvage ?? 0) * (1 + m.st.dropChance));
    bounty = Math.max(bounty, (P.bounty ?? 0) * (1 + m.st.goldPerKill));
  }
  return { salvage, bounty };
}

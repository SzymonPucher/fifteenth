// Machine behaviour: targeting, firing, the strange machines, and on-hit item effects.
import { L } from '../../i18n';
import { balance, enemyDef, facilityDef, machineDef } from '../content';
import { pathOf, pointAt, type PathGeom } from '../path';
import { chance, rand, type RngState } from '../rng';
import { seasonEffects } from '../season';
import { hasEffect, type EffStats } from '../stats';
import { applyDamage } from './damage';
import { fx, lying, type BEnemy, type BMachine, type Battle } from './model';
import { grip, isPlanBehavior, planMachine } from './plans';
import { afterHit, chillWith, afterShot, preference, put, shotBonus, shove, spin, standing, tallied, tricks, volley } from './specials';

export function damageMult(bt: Battle, m: BMachine): number {
  const t = bt.t;
  let mult = 1 + (m.dmgBuffUntil > t ? m.dmgBuff : 0);
  for (const ef of m.st.effects) {
    switch (ef.kind) {
      case 'waveStartBonus': if (t < Number(ef.time)) mult += Number(ef.value); break;
      case 'idleDamage': mult += Math.min(Number(ef.max), Number(ef.value) * m.idle); break;
      case 'veteranKills': mult += Math.min(Number(ef.max), Number(ef.value) * (m.killsBefore + m.kills)); break;
      case 'crowd': {
        let n = 0;
        for (const e of bt.enemies) if (e.alive && inRange(m, m.st, e, m.st.range)) n++;
        mult += Math.min(Number(ef.max), Number(ef.value) * n);
        break;
      }
    }
  }
  mult += m.placeDamage + tallied(m);
  return mult;
}

function fireRateMult(bt: Battle, m: BMachine): number {
  const t = bt.t;
  let mult = 1 + (m.buffUntil > t ? m.buff : 0) - m.machineSlow;
  if (m.critBoostUntil > t) mult += Number(hasEffect(m.st, 'critHaste')?.value ?? 0);
  mult += m.killHaste + spin(m);
  if (bt.town.opening && t < 20) mult += bt.town.opening;
  if (bt.town.veteran) mult += Math.min(bt.town.veteranMax ?? 0.2, bt.town.veteran * bt.wavesHeld);
  m.shotStacks = m.shotStacks.filter((x) => x > t);
  const ss = hasEffect(m.st, 'shotStack');
  if (ss) mult += Number(ss.value) * m.shotStacks.length;
  const su = hasEffect(m.st, 'spinUp');
  if (su) mult += Number(su.value) * Math.min(1, m.firing / Number(su.time));
  const ls = hasEffect(m.st, 'lastStand');
  if (ls && bt.danger > 0.75) mult += Number(ls.value);
  // Neighbour auras
  for (const o of m.auraSrc) if (!o.dead) mult += Number(hasEffect(o.st, 'auraFireRate')?.value ?? 0);
  return Math.max(0.15, mult);
}

export function targetable(bt: Battle, st: EffStats, e: BEnemy): boolean {
  if (!e.alive) return false;
  if (lying(bt, e) || (e.burrowUntil > bt.t && !bt.town.reveal && !hasEffect(st, 'revealHidden'))) return false;
  if (st.targets === 'ground' && e.flying) return false;
  if (st.targets === 'air' && !e.flying) return false;
  return true;
}

export function effRange(bt: Battle, m: BMachine, st: EffStats): number {
  let r = st.range * (1 + m.killRange);
  if (m.critRangeUntil > bt.t) r += Number(hasEffect(st, 'critRange')?.value ?? 0);
  return r;
}

export function inRange(m: BMachine, st: EffStats, e: BEnemy, range: number): boolean {
  const dx = e.x - m.x;
  const dy = e.y - m.y;
  const d2 = dx * dx + dy * dy;
  return d2 <= (range + 0.15) ** 2 && d2 >= st.minRange ** 2;
}

/** Nobody can look away from these. */
export const taunts = (e: BEnemy): boolean => enemyDef(e.defId).abilities.includes('taunt');
/** Whoever may be picked: only those who taunt, when there are any. */
export function heed(near: BEnemy[]): BEnemy[] {
  const loud = near.filter(taunts);
  return loud.length ? loud : near;
}

export function pickTarget(bt: Battle, m: BMachine, st: EffStats): BEnemy | null {
  const range = effRange(bt, m, st);
  const fam = machineDef(m.defId).family;
  let best: BEnemy | null = null;
  let bestScore = -Infinity;
  let bestLoud = false;
  const weakest = !!hasEffect(st, 'targetWeakest');
  const biggest = m.behavior === 'magnet' || fam === 'sniper' || (hasEffect(st, 'nthBiggest') && m.shots % Number(hasEffect(st, 'nthBiggest')!.n) === 0);
  for (const e of bt.enemies) {
    if (!targetable(bt, st, e) || !inRange(m, st, e, range)) continue;
    let score: number;
    if (m.lockTarget === e.id && hasEffect(st, 'lockOn')) score = 1e9;
    else if (m.behavior === 'rot') score = e.rotUntil > bt.t ? e.s - 1000 : e.s;
    else if (biggest) score = e.hp + (e.boss ? 1e6 : 0);
    else if (weakest) score = -e.hp;
    else score = e.s;
    score += preference(m, e);
    const loud = taunts(e);
    if (loud === bestLoud ? score > bestScore : loud) { bestScore = score; best = e; bestLoud = loud; }
  }
  return best;
}

/** The enemy a machine would shoot next, or else the nearest one it could ever hit. Changes nothing: it is for drawing. */
export function aimTarget(bt: Battle, m: BMachine): BEnemy | null {
  const st = m.copied ?? m.st;
  let best = pickTarget(bt, m, st);
  if (best) return best;
  let bd = Infinity;
  for (const e of bt.enemies) {
    if (!targetable(bt, st, e)) continue;
    const d = Math.hypot(e.x - m.x, e.y - m.y);
    if (d < bd) { bd = d; best = e; }
  }
  return best;
}

export function machineTick(bt: Battle, rng: RngState, m: BMachine, dt: number, g: PathGeom): void {
  const t = bt.t;
  const st = m.copied ?? m.st;
  // Passive item effects
  const regen = hasEffect(st, 'regen');
  if (regen && m.hp < m.maxHp) m.hp = Math.min(m.maxHp, m.hp + Number(regen.value) * dt);
  if (bt.town.regen && m.hp < m.maxHp) m.hp = Math.min(m.maxHp, m.hp + bt.town.regen * m.maxHp * dt);
  const fa = hasEffect(st, 'frostAura');
  if (fa) {
    for (const e of bt.enemies) if (e.alive && !e.flying && Math.hypot(e.x - m.x, e.y - m.y) <= Number(fa.radius)) applyDamage(bt, rng, e, Number(fa.dps) * dt, 'frost', m, { direct: false });
  }
  if (m.behavior === 'barricade' || m.behavior === 'decoy') standing(bt, rng, m, dt);
  if (m.behavior === 'barricade') return;
  if (m.stunUntil > t || m.blindUntil > t) return;
  const oh = hasEffect(st, 'overheat');
  if (oh && m.coolUntil > t) return;

  const rate = st.fireRate * fireRateMult(bt, m);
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
        const more = volley(bt, m, st, target, effRange(bt, m, st));
        fireAt(bt, rng, m, st, target, behavior === 'chain');
        for (const e of more) if (e.alive) fireAt(bt, rng, m, st, e, behavior === 'chain');
        const nd = hasEffect(st, 'nthDouble');
        const again = nd && (m.shots + 1) % Number(nd.n) === 0 ? pickTarget(bt, m, st) : null;
        if (again) fireAt(bt, rng, m, st, again, behavior === 'chain');
      }
      break;
    }
    case 'pulse': {
      const range = effRange(bt, m, st);
      const hits = bt.enemies.filter((e) => targetable(bt, st, e) && inRange(m, st, e, range));
      if (hits.length) {
        fired = true;
        for (const e of hits) {
          chillWith(bt, m, e);
          applyDamage(bt, rng, e, st.damage * damageMult(bt, m), st.damageType, m, { direct: false });
          applySlow(bt, st, e);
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
        bt.patches.push({ x: target.x, y: target.y, r: st.splash || 1.2, slow: st.slow || 0.4, until: t + (d.slowDuration ?? 5), oil: d.params?.oil ?? 0, blaze: d.params?.blaze, mire: d.params?.mire, glue: d.params?.glue });
        fx(bt, { k: 'shot', from: m.uid, x1: m.x, y1: m.y, x2: target.x, y2: target.y, type: 'physical', behavior: 'tar', to: target.id, toDef: target.defId });
      }
      break;
    }
    case 'magnet': {
      const target = pickTarget(bt, m, st);
      if (target) {
        fired = true;
        const P = tricks(m);
        const pull = (P.pull ?? 2.5) * (target.boss ? 0.4 : 1);
        if (P.haul) for (const e of bt.enemies) if (e !== target && e.alive && e.flying === target.flying && Math.hypot(e.x - target.x, e.y - target.y) <= P.haul) shove(bt, e, pull, g);
        target.s = Math.max(0, target.s - pull);
        const p = pointAt(g, target.s);
        fx(bt, { k: 'chain', from: m.uid, pts: [[m.x, m.y], [target.x, target.y], [p.x, p.y]] });
        target.x = p.x; target.y = p.y;
        if (P.rip) target.armor = Math.max(0, target.armor - P.rip);
        const squeeze = P.squeeze ? P.squeeze * target.maxHp * (target.boss ? 0.3 : 1) : 0;
        // A crusher swings its catch into those around it.
        if (st.damage > 0 && st.splash > 0) for (const e of bt.enemies) {
          if (e !== target && targetable(bt, st, e) && Math.hypot(e.x - target.x, e.y - target.y) <= st.splash) applyDamage(bt, rng, e, st.damage * damageMult(bt, m) * 0.75, 'physical', m, { direct: false });
        }
        if (st.damage > 0) applyDamage(bt, rng, target, st.damage * damageMult(bt, m) + squeeze, 'physical', m, { direct: true });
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
          if (d.params?.rouse) { o.stunUntil = 0; o.blindUntil = 0; }
          if (d.params?.reload) o.cooldown = Math.max(0, o.cooldown - d.params.reload);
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
            if (d.params?.rotJump) e.rotJump = d.params.rotJump;
            if (d.params?.sick) put(bt, e, 'sick', d.params.sick, d.params.rotTime);
          }
        }
        fx(bt, { k: 'shot', from: m.uid, x1: m.x, y1: m.y, x2: target.x, y2: target.y, type: 'physical', behavior: 'rot', to: target.id, toDef: target.defId });
        fx(bt, { k: 'boom', x: target.x, y: target.y, r, type: 'frost' });
      }
      break;
    }
    default:
      if (isPlanBehavior(behavior)) fired = planMachine(bt, rng, m, st, behavior, g);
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

export function fireAt(bt: Battle, rng: RngState, m: BMachine, st: EffStats, target: BEnemy, isChain: boolean): void {
  const t = bt.t;
  let dmg = st.damage * damageMult(bt, m);
  // Crit
  let crit = chance(rng, st.crit);
  const nc = hasEffect(st, 'nthCrit');
  if (nc && (m.shots + 1) % Number(nc.n) === 0) crit = true;
  if (crit) dmg *= st.critMult;
  dmg *= shotBonus(bt, rng, m, target);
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
  fx(bt, { k: 'shot', from: m.uid, x1: m.x, y1: m.y, x2: target.x, y2: target.y, type: st.damageType, behavior: isChain ? 'chain' : machineDef(m.defId).family, to: target.id, toDef: target.defId });
  if (crit) fx(bt, { k: 'text', x: target.x, y: target.y, text: L('CRIT', 'KRYT'), tone: 'crit' });

  const hit = applyDamage(bt, rng, target, dmg, st.damageType, m, { direct: true, crit });
  const g = pathOf(facilityDef(bt.facilityId).map);
  if (hit) { onHitEffects(bt, m, st, target); afterHit(bt, m, target, g); }
  afterShot(bt, m, st, target);
  if (crit) {
    if (hasEffect(st, 'critHaste') || hasEffect(st, 'critCharge')) m.critBoostUntil = t + Number(hasEffect(st, 'critHaste')?.time ?? 2);
    if (hasEffect(st, 'critRange')) m.critRangeUntil = t + Number(hasEffect(st, 'critRange')!.time);
    const cm = hasEffect(st, 'critMark');
    if (cm) { target.mark = Math.max(target.mark, Number(cm.value)); target.markUntil = t + 3; }
    const cf = hasEffect(st, 'critFear');
    if (cf && !target.boss) target.fearUntil = Math.max(target.fearUntil, t + Number(cf.time) * grip(target));
    const cs = hasEffect(st, 'critSlow');
    if (cs) { target.slow = Math.max(target.slow, Number(cs.value)); target.slowUntil = t + Number(cs.time); }
  }
  // Spotter marks
  const P = tricks(m);
  if (P.mark) { target.mark = Math.max(target.mark, P.mark); target.markUntil = t + (P.markTime ?? 4); }

  // Splash
  let splash = st.splash;
  const ns = hasEffect(st, 'nthSplash');
  if (ns && m.shots % Number(ns.n) === 0) splash = Math.max(splash, Number(ns.radius));
  if (splash > 0) {
    for (const e of bt.enemies) {
      // A mortar's shock reaches those who have dug in.
      if (e === target || !(targetable(bt, st, e) || (P.deep && e.alive && !e.flying))) continue;
      if (Math.hypot(e.x - target.x, e.y - target.y) > splash) continue;
      applyDamage(bt, rng, e, dmg * (st.splashDamage || 0.5), st.damageType, m, { direct: false });
      afterHit(bt, m, e, g);
    }
    fx(bt, { k: 'boom', x: target.x, y: target.y, r: splash, type: st.damageType });
  }
  // Pierce (railgun, Thornbrand)
  let pierce = P.pierce ?? 0;
  const np = hasEffect(st, 'nthPierce');
  if (np && m.shots % Number(np.n) === 0) pierce = Math.max(pierce, Number(np.value));
  if (pierce > 0) {
    const behind = bt.enemies
      .filter((e) => e !== target && targetable(bt, st, e) && Math.hypot(e.x - target.x, e.y - target.y) <= 1.6)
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
    let falloff = P.surge ? -P.surge : st.chainFalloff;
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
        if (hitIds.has(e.id) || !targetable(bt, st, e)) continue;
        const d = Math.hypot(e.x - cur.x, e.y - cur.y);
        if (d <= st.chainRange && d < nd) { nd = d; next = e; }
      }
      if (!next) break;
      if (!(i === 0 && hasEffect(st, 'firstChainFull'))) cd *= 1 - falloff;
      hitIds.add(next.id);
      applyDamage(bt, rng, next, cd, st.damageType, m, { direct: false });
      afterHit(bt, m, next, g);
      const stun = hasEffect(st, 'chainStun');
      if (stun) next.stunUntil = Math.max(next.stunUntil, t + Number(stun.value));
      if (st.slow > 0 && behavior === 'chain') applySlow(bt, st, next);
      pts.push([next.x, next.y]);
      cur = next;
    }
    if (pts.length > 1 || isChain) fx(bt, { k: 'chain', from: m.uid, pts: [[m.x, m.y], ...pts] });
  }
  // Periodic pulls from items
  const pb = hasEffect(st, 'pullBack');
  if (pb && t - m.lastPull >= Number(pb.every) && target.alive) {
    m.lastPull = t;
    target.s = Math.max(0, target.s - Number(pb.dist) * (target.boss ? 0.4 : 1));
  }
}

export function onHitEffects(bt: Battle, m: BMachine, st: EffStats, e: BEnemy): void {
  const t = bt.t;
  if (st.burn > 0 && e.alive) {
    let burn = st.burn;
    const bb = hasEffect(st, 'bossBurn');
    if (bb && bt.plan.boss) burn *= 1 + Number(bb.value);
    e.burnDps = Math.max(e.burnUntil > t ? e.burnDps : 0, burn);
    e.burnUntil = t + balance().burnDuration + (bt.town.burnTime ?? 0);
    e.burnSrc = m.uid;
  }
  const hb = hasEffect(st, 'hitBurn');
  if (hb && e.alive) { e.burnDps = Math.max(e.burnUntil > t ? e.burnDps : 0, Number(hb.value)); e.burnUntil = t + 3; e.burnSrc = m.uid; }
  if (st.slow > 0) applySlow(bt, st, e);
  const nf = hasEffect(st, 'nthFreeze');
  if (nf && ++m.hits % Number(nf.n) === 0 && !e.boss) e.stunUntil = Math.max(e.stunUntil, t + Number(nf.time) * grip(e, 0.5));
  const hs = hasEffect(st, 'hitSlow');
  if (hs) { e.slow = Math.max(e.slow, Number(hs.value)); e.slowUntil = Math.max(e.slowUntil, t + Number(hs.time)); }
  const sf = hasEffect(st, 'slowFast');
  if (sf && e.speed > 2.2) { e.slow = Math.max(e.slow, Number(sf.value)); e.slowUntil = t + 1.5; }
  if (hasEffect(st, 'burnSpread') && e.burnUntil > t) {
    const n = bt.enemies.find((o) => o.alive && o !== e && o.burnUntil <= t && Math.hypot(o.x - e.x, o.y - e.y) < 1.2);
    if (n) { n.burnDps = e.burnDps; n.burnUntil = t + 3; n.burnSrc = m.uid; }
  }
}

export function applySlow(bt: Battle, st: EffStats, e: BEnemy): void {
  if (st.slow <= 0) return;
  let slow = st.slow;
  const ss = hasEffect(st, 'seasonSlow');
  if (ss && seasonEffects(bt.facilityId, bt.day).season === ss.season) slow += Number(ss.value);
  e.slow = Math.max(e.slowUntil > bt.t ? e.slow : 0, slow);
  e.slowUntil = bt.t + (st.slowDuration || 1.2);
  if (hasEffect(st, 'burnSlow') && e.burnUntil > bt.t) e.slow = Math.min(balance().slowCap, e.slow + 0.1);
}

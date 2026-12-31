// What sets each machine apart: the tricks of the shop machines, told by the numbers in `params` of machines.json.
// Every trick is a small answer to some kind of attacker. The buildings from plans have behaviours of their own in plans.ts.
import { L } from '../../i18n';
import { enemyDef, machineDef } from '../content';
import { pointAt, type PathGeom } from '../path';
import { chance, type RngState } from '../rng';
import type { EffStats } from '../stats';
import { applyDamage } from './damage';
import { inRange, targetable } from './machines';
import { fx, type BEnemy, type BMachine, type Battle, type Patch } from './model';
import { grip } from './plans';

/** Things that can be wrong with an attacker for a while. Each has a strength, an end, and the machine behind it. */
export type Condition =
  | 'mute' // cannot heal, haste, dodge, dig, bite or scorch
  | 'mired' // cannot dodge or dig
  | 'chill' // cannot be healed
  | 'numb' // hits walls and machines this much weaker
  | 'brittle' // bursts for this share of its HP when it dies
  | 'bleed' // loses this much HP a second
  | 'sick' // walks this much slower
  | 'glued'; // has stood in glue already: it does not hold a second time for a while

export function put(bt: Battle, e: BEnemy, c: Condition, v: number, time: number, src = -1): void {
  const on = (e.on ??= {});
  const old = on[c];
  on[c] = { v: Math.max(old && old.until > bt.t ? old.v : 0, v), until: bt.t + time, src };
}

/** How strong a condition is on this attacker now; 0 when it is not. */
export function under(bt: Battle, e: BEnemy, c: Condition): number {
  const o = e.on?.[c];
  return o && o.until > bt.t ? o.v : 0;
}

const NONE: Record<string, number> = {};
/** The tricks a machine acts with: its own, or for a perfect mirror also those of the gun it copies. */
export const tricks = (m: BMachine): Record<string, number> => m.tricks ?? machineDef(m.defId).params ?? NONE;

const say = (bt: Battle, at: { x: number; y: number }, text: string, tone: 'info' | 'crit' | 'heal' = 'info') => fx(bt, { k: 'text', x: at.x, y: at.y, text, tone });

/** Attackers that make the others stronger or wear machines down. */
const PREY = new Set(['choirHeal', 'hasteAura', 'leechBite', 'burnAura', 'mossAura', 'reflect', 'mend', 'wardAura', 'veilAura', 'brood', 'spit']);
export const isPrey = (e: BEnemy): boolean => enemyDef(e.defId).abilities.some((a) => PREY.has(a));

/** Extra damage against this very attacker, as a share: how far, how armored, how stuck, and what it is. */
export function hitBonus(bt: Battle, m: BMachine, st: EffStats, e: BEnemy): number {
  const P = tricks(m);
  let add = 0;
  if (P.far) add += P.far * Math.min(1, Math.hypot(e.x - m.x, e.y - m.y) / Math.max(1, st.range));
  if (P.held && e.blocked) add += P.held;
  if (P.conduct && e.armor >= 0.3) add += P.conduct;
  if (P.prey && isPrey(e)) add += P.prey;
  return add;
}

/** Aiming: who a machine would rather shoot than the attacker furthest along. */
export function preference(m: BMachine, e: BEnemy): number {
  const P = tricks(m);
  if (P.prey && isPrey(e)) return 1e5;
  // A crusher finishes the giant it started on.
  if (P.squeeze) return e.maxHp * 1e3 - e.hp * 2;
  if (P.swap && m.lastAir !== undefined && m.lastAir !== e.flying) return 1e5;
  return 0;
}

/** How much harder this one shot hits, and what it says about it. */
export function shotBonus(bt: Battle, rng: RngState, m: BMachine, target: BEnemy): number {
  const P = tricks(m);
  let mult = 1;
  if (P.charge && m.idle >= P.chargeTime) { mult *= P.charge; say(bt, target, L('Full charge!', 'Pełny ładunek!'), 'crit'); }
  if (P.swap) {
    if (m.lastAir !== undefined && m.lastAir !== target.flying) mult *= 1 + P.swap;
    m.lastAir = target.flying;
  }
  if (P.glint && chance(rng, P.glint)) { mult *= 3; say(bt, target, L('Glint!', 'Błysk!'), 'crit'); }
  return mult;
}

/** Fire rate from the machine's own trick: barrels that spin up the longer they fire. */
export function spin(m: BMachine): number {
  const P = tricks(m);
  return P.spin ? P.spin * Math.min(1, m.firing / P.spinTime) : 0;
}

/** Damage a counting gun has gained from its own kills this wave; the count starts again with the next one. */
export const tallied = (m: BMachine): number => (tricks(m).tally ?? 0) * m.kills;

/** Whom else a volley is aimed at, besides the first target. */
export function volley(bt: Battle, m: BMachine, st: EffStats, first: BEnemy, range: number): BEnemy[] {
  const P = tricks(m);
  const more = P.shells ? P.shells - 1 : P.both && (m.shots + 1) % P.both === 0 ? 1 : 0;
  if (!more) return [];
  const others = bt.enemies.filter((e) => e !== first && targetable(bt, st, e) && inRange(m, st, e, range)).sort((a, b) => b.s - a.s).slice(0, more);
  // A second barrel with nobody else to aim at goes for the same one.
  if (P.both && !others.length) others.push(first);
  return others;
}

/** What a hit leaves behind on whoever took it. */
export function afterHit(bt: Battle, m: BMachine, e: BEnemy, g: PathGeom): void {
  if (!e.alive) return;
  const P = tricks(m);
  if (P.crack) e.armor = Math.max(0, e.armor - P.crack);
  if (P.wings && e.flying) { e.slow = Math.max(e.slowUntil > bt.t ? e.slow : 0, P.wings); e.slowUntil = bt.t + 1.5; }
  if (P.reel && e.flying) shove(bt, e, P.reel, g);
  if (P.mute && !e.boss) { put(bt, e, 'mute', 1, P.mute); e.burrowUntil = 0; }
}

/** Back down the road, less each time, and hardly at all for a boss. */
export function shove(bt: Battle, e: BEnemy, tiles: number, g: PathGeom): void {
  e.s = Math.max(0, e.s - tiles * grip(e) * (e.boss ? 0.3 : 1));
  const p = pointAt(g, e.s);
  e.x = p.x;
  e.y = p.y;
}

/** What a shell leaves on the road where it lands. */
export function afterShot(bt: Battle, m: BMachine, st: EffStats, target: BEnemy): void {
  const P = tricks(m);
  const at = { x: target.x, y: target.y, r: Math.max(0.9, st.splash), until: 0, slow: 0, oil: 0, src: m.uid };
  if (P.crater) bt.patches.push({ ...at, slow: P.crater, until: bt.t + P.craterTime });
  if (P.pyre) bt.patches.push({ ...at, fire: P.pyre * (st.damage / machineDef(m.defId).damage), until: bt.t + P.pyreTime });
}

/** An attacker on the ground sets foot in a puddle. */
export function wade(bt: Battle, e: BEnemy, p: Patch): void {
  if (p.mire) { put(bt, e, 'mired', 1, 0.3); e.burrowUntil = 0; }
  if (p.glue && !under(bt, e, 'glued')) {
    put(bt, e, 'glued', 1, 6);
    e.stunUntil = Math.max(e.stunUntil, bt.t + p.glue * grip(e) * (e.boss ? 0.3 : 1));
  }
  // Whoever comes in burning sets the oil alight.
  if (p.blaze && !p.fire && e.burnUntil > bt.t) p.fire = p.blaze;
  if (p.fire) {
    e.burnDps = Math.max(e.burnUntil > bt.t ? e.burnDps : 0, p.fire);
    e.burnUntil = Math.max(e.burnUntil, bt.t + 0.6);
    e.burnSrc = p.src ?? -1;
  }
}

/** Each frost machine's cold does something of its own besides slowing; it takes hold before the pulse hurts. */
export function chillWith(bt: Battle, m: BMachine, e: BEnemy): void {
  const P = tricks(m);
  if (P.chill) put(bt, e, 'chill', 1, 1.5);
  if (P.numb) put(bt, e, 'numb', P.numb, 1.5);
  if (P.brittle) put(bt, e, 'brittle', P.brittle, 1.5, m.uid);
  if (P.crack) e.armor = Math.max(0, e.armor - P.crack);
  if (P.freeze && (m.shots + 1) % P.freeze === 0 && !e.boss) e.stunUntil = Math.max(e.stunUntil, bt.t + P.freezeTime * grip(e, 0.5));
}

/** Everyone on the ground within r of a spot on the road. */
const around = (bt: Battle, at: { x: number; y: number }, r: number): BEnemy[] => bt.enemies.filter((e) => e.alive && !e.flying && Math.hypot(e.x - at.x, e.y - at.y) <= r);

/** An attacker hammers on a wall: returns how hard it still hits. */
export function atWall(bt: Battle, m: BMachine, e: BEnemy, g: PathGeom): number {
  const P = tricks(m);
  if (P.bleed) put(bt, e, 'bleed', P.bleed, 4, m.uid);
  if (P.slam && bt.t >= (m.nextTrick ?? 0)) {
    m.nextTrick = bt.t + P.slamEvery;
    for (const o of around(bt, m, 1.2)) o.stunUntil = Math.max(o.stunUntil, bt.t + P.slam * grip(o) * (o.boss ? 0.3 : 1));
    say(bt, m, L('Slam!', 'Trzask!'), 'crit');
    fx(bt, { k: 'pulse', x: m.x, y: m.y, r: 1.2, type: 'physical' });
  }
  if (P.wash && bt.t >= (m.nextTrick ?? 0)) {
    m.nextTrick = bt.t + P.washEvery;
    for (const o of around(bt, m, 1.2)) shove(bt, o, P.wash, g);
    fx(bt, { k: 'pulse', x: m.x, y: m.y, r: 1.6, type: 'frost' });
  }
  return P.plated && enemyDef(e.defId).siege < 20 ? 1 - P.plated : 1;
}

/** Walls and decoys that act on their own. */
export function standing(bt: Battle, rng: RngState, m: BMachine, dt: number): void {
  const P = tricks(m);
  if (P.sweep) for (const e of around(bt, m, P.sweep)) applyDamage(bt, rng, e, (machineDef(m.defId).thorns ?? 0) * dt, 'physical', m, { direct: false });
  if (P.laugh && bt.t >= (m.nextTrick ?? 0)) {
    const near = around(bt, m, m.st.range).filter((e) => !e.boss);
    if (!near.length) return;
    m.nextTrick = bt.t + P.laughEvery;
    for (const e of near) e.fearUntil = Math.max(e.fearUntil, bt.t + P.laugh * grip(e));
    say(bt, m, L('Ha ha!', 'Ha, ha!'), 'crit');
    fx(bt, { k: 'pulse', x: m.x, y: m.y, r: m.st.range, type: 'bell' });
  }
}

/** A mine went off under this attacker. */
export function mined(bt: Battle, m: BMachine, e: BEnemy, g: PathGeom): void {
  const P = tricks(m);
  if (!e.alive) return;
  if (P.knock) shove(bt, e, P.knock, g);
  if (P.freezeTime && !e.boss) e.stunUntil = Math.max(e.stunUntil, bt.t + P.freezeTime * grip(e, 0.5));
}

/** The last thing a dying attacker does to those around it. */
export function lastBreath(bt: Battle, rng: RngState, e: BEnemy, src: BMachine | null): void {
  const near = (r: number) => bt.enemies.filter((o) => o.alive && Math.hypot(o.x - e.x, o.y - e.y) <= r);
  const by = (uid: number) => bt.machines.find((m) => m.uid === uid) ?? null;
  const brittle = under(bt, e, 'brittle');
  if (brittle) {
    fx(bt, { k: 'boom', x: e.x, y: e.y, r: 1.1, type: 'frost' });
    const m = by(e.on!.brittle!.src);
    for (const o of near(1.1)) applyDamage(bt, rng, o, e.maxHp * brittle * (e.boss ? 0.2 : 1), 'frost', m, { direct: false });
  }
  const P = src ? tricks(src) : NONE;
  // Every tenth kill it says how far it has come.
  if (src && P.tally && src.kills % 10 === 0) say(bt, src, L(`Damage +${Math.round(tallied(src) * 100)}%`, `Obrażenia +${Math.round(tallied(src) * 100)}%`), 'crit');
  if (P.crash && e.flying) {
    fx(bt, { k: 'boom', x: e.x, y: e.y, r: 1.2, type: 'fire' });
    for (const o of near(1.2)) if (!o.flying) applyDamage(bt, rng, o, P.crash, 'physical', src, { direct: false });
  }
  if (e.rotUntil > bt.t && e.rotJump) {
    for (const o of near(e.rotJump)) {
      if (o.flying || o.rotUntil > bt.t) continue;
      o.rotUntil = e.rotUntil + 4;
      o.rotDrop = Math.max(o.rotDrop, e.rotDrop);
      o.rotJump = e.rotJump;
    }
  }
  const cloud = bt.patches.find((p) => p.gas && p.spread && p.until > bt.t && Math.hypot(p.x - e.x, p.y - e.y) <= p.r);
  if (cloud) bt.patches.push({ ...cloud, x: e.x, y: e.y, r: cloud.r * 0.8, until: bt.t + cloud.spread!, spread: undefined });
}

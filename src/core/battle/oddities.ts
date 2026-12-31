// What the odd ones do: the abilities of the enemies in scripts/bestiary. Every number is in `params` of enemies.json, or in
// ODD when an enemy does not say otherwise. The first eighteen enemies have theirs in enemies.ts and damage.ts.
import { L } from '../../i18n';
import { coin } from '../../i18n/words';
import { enemyDef } from '../content';
import { pointAt, type PathGeom } from '../path';
import type { RngState } from '../rng';
import type { DamageType, EnemyDef } from '../types';
import { damageMachine, earn } from './damage';
import { fx, type BEnemy, type BMachine, type Battle } from './model';
import { spawnEnemy } from './setup';
import { under } from './specials';

/** The numbers of an ability unless an enemy has its own. */
export const ODD: Record<string, number> = {
  spitEvery: 5, spitRange: 3.5, spit: 8, jam: 0, blind: 0,
  breathEvery: 4, breathRange: 2.4, breath: 14,
  broodEvery: 6, broodCount: 1, broodMax: 6, count: 3,
  rageAt: 0.5, rage: 0.6,
  chargeEvery: 5, chargeTime: 1.2, chargeMult: 2.4,
  windFast: 1.45, windSlow: 0.7,
  regen: 0.02, moltAt: 0.5, moltSpeed: 1.7, ward: 0.4,
  auraRange: 2.5, guard: 0.25, veil: 0.25,
  mendEvery: 4, mendRange: 2.5, mend: 0.08,
  rallyRange: 3, rallyTime: 4, rally: 0.5,
  scavRange: 2.5, scav: 0.15, scavMax: 6,
  rise: 0.4, riseTime: 1.5,
  bomb: 60, bombRange: 1, vaults: 1,
  blinkEvery: 5, blink: 1.6, purse: 8,
};
export const oddNum = (def: EnemyDef, k: string): number => def.params?.[k] ?? ODD[k];

/** How far it covers, hides, hastens or heals the others, for the ring on the map; 0 for those who keep to themselves. */
export function auraReach(def: EnemyDef): number {
  if (def.abilities.includes('hasteAura')) return def.params?.auraRange ?? 3;
  if (def.abilities.includes('wardAura') || def.abilities.includes('veilAura')) return oddNum(def, 'auraRange');
  return def.abilities.includes('mend') ? oddNum(def, 'mendRange') : 0;
}

const has = (def: EnemyDef, ab: string): boolean => def.abilities.includes(ab);
const walls = (m: BMachine): boolean => m.behavior === 'barricade' || m.behavior === 'decoy';
const dist = (a: { x: number; y: number }, b: { x: number; y: number }): number => Math.hypot(a.x - b.x, a.y - b.y);
const puff = (bt: Battle, e: BEnemy): void => fx(bt, { k: 'puff', x: e.x, y: e.y, defId: e.defId });

/** The nearest gun or helper; those who spit and breathe leave walls to the others. */
function mark(bt: Battle, e: BEnemy, r: number): BMachine | null {
  let best: BMachine | null = null;
  let near = r;
  for (const m of bt.machines) {
    if (m.dead || walls(m)) continue;
    const d = dist(m, e);
    if (d <= near) { near = d; best = m; }
  }
  return best;
}

const ACTS = new Set(['spit', 'breath', 'brood', 'charge', 'blink', 'mend']);

/** Whether the next of something is due. The first comes a little early. */
export function due(e: BEnemy, dt: number, k: string, every: number): boolean {
  const v = (e.timers[k] ?? every * 0.6) - dt;
  e.timers[k] = v <= 0 ? every : v;
  return v <= 0;
}

/** One ability, each tick. */
export function odd(bt: Battle, rng: RngState, e: BEnemy, ab: string, def: EnemyDef, dt: number, g: PathGeom): void {
  const t = bt.t;
  // Held fast or underground it does nothing by itself; what surrounds it goes on.
  if (ACTS.has(ab) && (e.stunUntil > t || e.burrowUntil > t)) return;
  switch (ab) {
    case 'spit':
      if (due(e, dt, 'spit', oddNum(def, 'spitEvery'))) {
        const m = mark(bt, e, oddNum(def, 'spitRange'));
        if (!m) { e.timers.spit = 0.4; break; } // nobody in reach: it looks again soon
        damageMachine(bt, rng, m, oddNum(def, 'spit'), e);
        if (oddNum(def, 'jam')) m.stunUntil = Math.max(m.stunUntil, t + oddNum(def, 'jam'));
        if (oddNum(def, 'blind') && !bt.town.noBlind) m.blindUntil = Math.max(m.blindUntil, t + oddNum(def, 'blind'));
        fx(bt, { k: 'spit', x1: e.x, y1: e.y, x2: m.x, y2: m.y, defId: e.defId });
      }
      break;
    case 'breath':
      if (due(e, dt, 'breath', oddNum(def, 'breathEvery'))) {
        const first = mark(bt, e, oddNum(def, 'breathRange'));
        if (!first) { e.timers.breath = 0.4; break; }
        const a = Math.atan2(first.y - e.y, first.x - e.x);
        for (const m of bt.machines) {
          if (m.dead || dist(m, e) > oddNum(def, 'breathRange')) continue;
          const off = Math.atan2(m.y - e.y, m.x - e.x) - a;
          if (Math.cos(off) >= Math.cos(0.6)) damageMachine(bt, rng, m, oddNum(def, 'breath'), e);
        }
        fx(bt, { k: 'breath', x: e.x, y: e.y, a, r: oddNum(def, 'breathRange'), defId: e.defId });
      }
      break;
    case 'brood':
      if (def.spawn && (e.brood ?? 0) < oddNum(def, 'broodMax') && due(e, dt, 'brood', oddNum(def, 'broodEvery'))) {
        for (let i = 0; i < oddNum(def, 'broodCount') && (e.brood ?? 0) < oddNum(def, 'broodMax'); i++) {
          e.brood = (e.brood ?? 0) + 1;
          spawnEnemy(bt, rng, def.spawn, Math.max(0, e.s - 0.3 - i * 0.25), e.escort);
        }
        puff(bt, e);
      }
      break;
    case 'charge':
      if (due(e, dt, 'charge', oddNum(def, 'chargeEvery'))) { e.dashUntil = t + oddNum(def, 'chargeTime'); puff(bt, e); }
      break;
    case 'blink':
      if (e.fearUntil <= t && due(e, dt, 'blink', oddNum(def, 'blinkEvery'))) {
        // As far as the next wall, and never through the gate.
        let to = Math.min(g.length - 0.5, e.s + oddNum(def, 'blink'));
        if (!e.flying) for (const m of bt.machines) if (m.onPath && !m.dead && walls(m) && m.s > e.s - 0.05) to = Math.min(to, m.s - 0.36);
        if (to < e.s + 0.3) break;
        puff(bt, e);
        e.s = to;
        const p = pointAt(g, to);
        e.x = p.x;
        e.y = p.y;
        puff(bt, e);
      }
      break;
    case 'regen':
      if (e.hp < e.maxHp && e.burnUntil <= t && e.stunUntil <= t && !under(bt, e, 'chill')) e.hp = Math.min(e.maxHp, e.hp + e.maxHp * oddNum(def, 'regen') * dt);
      break;
    case 'mend':
      if (due(e, dt, 'mend', oddNum(def, 'mendEvery'))) {
        let any = false;
        for (const o of bt.enemies) {
          if (!o.alive || o === e || o.boss || o.hp >= o.maxHp || dist(o, e) > oddNum(def, 'mendRange') || under(bt, o, 'chill')) continue;
          // A small healer cannot put a giant back together.
          o.hp = Math.min(o.maxHp, o.hp + Math.min(o.maxHp, e.maxHp * 2.5) * oddNum(def, 'mend'));
          fx(bt, { k: 'text', x: o.x, y: o.y, text: '+', tone: 'heal' });
          any = true;
        }
        if (any) puff(bt, e);
      }
      break;
    case 'wardAura':
      for (const o of bt.enemies) if (o.alive && o !== e && !o.boss && dist(o, e) <= oddNum(def, 'auraRange')) o.guard = Math.max(o.guard ?? 0, oddNum(def, 'guard'));
      break;
    case 'veilAura':
      for (const o of bt.enemies) if (o.alive && !o.boss && dist(o, e) <= oddNum(def, 'auraRange')) o.veil = Math.max(o.veil ?? 0, oddNum(def, 'veil'));
      break;
  }
}

/** How much faster or slower its nature makes it just now. */
export function pace(bt: Battle, e: BEnemy, def: EnemyDef, g: PathGeom): number {
  let v = 1;
  if (has(def, 'wind')) v *= oddNum(def, 'windFast') + (oddNum(def, 'windSlow') - oddNum(def, 'windFast')) * Math.min(1, e.s / g.length);
  if (e.molted) v *= oddNum(def, 'moltSpeed');
  if (e.grown) v *= 1 + 0.04 * e.grown;
  if (has(def, 'enrage') && e.hp < e.maxHp * oddNum(def, 'rageAt')) v *= 1 + oddNum(def, 'rage');
  if ((e.dashUntil ?? 0) > bt.t) v *= oddNum(def, 'chargeMult');
  if ((e.surgeUntil ?? 0) > bt.t) v *= 1 + (e.surge ?? 0);
  return Math.min(3.2, v);
}

/** What is left of a blow after its hide, whoever covers it, and its shell. */
export function soften(bt: Battle, e: BEnemy, def: EnemyDef, amount: number, type: DamageType): number {
  amount *= (def.takes?.[type] ?? 1) * (1 - (e.guard ?? 0));
  if (e.ward && e.ward > 0) {
    const held = Math.min(e.ward, amount);
    e.ward -= held;
    amount -= held;
    if (e.ward <= 0) puff(bt, e);
  }
  return amount;
}

/** Once it is hurt enough its armor drops off and it runs. */
export function shed(bt: Battle, e: BEnemy, def: EnemyDef): void {
  if (e.molted || !has(def, 'molt') || e.hp > e.maxHp * oddNum(def, 'moltAt')) return;
  e.molted = true;
  e.armor = 0;
  puff(bt, e);
}

/** The dead who get back up, once, unless they were blown apart or burned. */
export function getsUp(bt: Battle, e: BEnemy, def: EnemyDef, type: DamageType): boolean {
  if (e.risen || !has(def, 'rise') || type === 'explosive' || type === 'fire' || under(bt, e, 'mute')) return false;
  const down = oddNum(def, 'riseTime');
  e.risen = true;
  e.hp = e.maxHp * oddNum(def, 'rise');
  e.burnUntil = e.stingUntil = e.burrowUntil = 0;
  if (e.on) delete e.on.bleed;
  e.downUntil = bt.t + down; // nobody shoots at what lies on the ground
  puff(bt, e);
  return true;
}

/** What its death sets off among the others. */
export function lastWill(bt: Battle, rng: RngState, e: BEnemy, def: EnemyDef): void {
  if (has(def, 'spill') && def.spawn) {
    for (let i = 0; i < oddNum(def, 'count'); i++) spawnEnemy(bt, rng, def.spawn, Math.max(0, e.s - i * 0.25), e.escort);
  }
  if (has(def, 'rally')) {
    for (const o of bt.enemies) {
      if (!o.alive || o.boss || dist(o, e) > oddNum(def, 'rallyRange')) continue;
      o.surge = Math.max((o.surgeUntil ?? 0) > bt.t ? o.surge ?? 0 : 0, oddNum(def, 'rally'));
      o.surgeUntil = bt.t + oddNum(def, 'rallyTime');
    }
    fx(bt, { k: 'pulse', x: e.x, y: e.y, r: oddNum(def, 'rallyRange'), type: 'bell' });
  }
  if (has(def, 'purse')) {
    earn(bt, oddNum(def, 'purse'));
    fx(bt, { k: 'text', x: e.x, y: e.y, text: `+${oddNum(def, 'purse')}${coin()}`, tone: 'gold' });
  }
  for (const o of bt.enemies) {
    if (!o.alive || o === e) continue;
    const od = enemyDef(o.defId);
    if (!has(od, 'scavenge') || (o.grown ?? 0) >= oddNum(od, 'scavMax') || dist(o, e) > oddNum(od, 'scavRange')) continue;
    // Every meal adds the same share of what it had at first.
    const meal = (o.maxHp / (1 + oddNum(od, 'scav') * (o.grown ?? 0))) * oddNum(od, 'scav');
    o.grown = (o.grown ?? 0) + 1;
    o.maxHp += meal;
    o.hp += meal;
    puff(bt, o);
  }
}

/** It comes to a wall. Some jump over it, some blow up at it: true when the wall does not stop it. */
export function meetsWall(bt: Battle, e: BEnemy, def: EnemyDef, m: BMachine): 'over' | 'boom' | null {
  if (under(bt, e, 'mute')) return null;
  if (has(def, 'vault') && (e.vaulted ?? 0) < oddNum(def, 'vaults') && !under(bt, e, 'mired')) {
    e.vaulted = (e.vaulted ?? 0) + 1;
    e.hopUntil = bt.t + 0.45;
    fx(bt, { k: 'text', x: m.x, y: m.y, text: L('Hop!', 'Hop!'), tone: 'info' });
    return 'over';
  }
  return has(def, 'bomb') ? 'boom' : null;
}

/** It goes off at a wall and takes a bite out of everything around it. */
export function goOff(bt: Battle, rng: RngState, e: BEnemy, def: EnemyDef): void {
  const r = oddNum(def, 'bombRange');
  for (const m of bt.machines) if (!m.dead && dist(m, e) <= r) {
    // Walls grow with the waves, guns do not.
    damageMachine(bt, rng, m, oddNum(def, 'bomb') * (walls(m) ? bt.plan.hpMult ** 0.5 : 1), null, walls(m));
  }
  fx(bt, { k: 'boom', x: e.x, y: e.y, r, type: 'explosive' });
}

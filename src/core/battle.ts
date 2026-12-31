// Real-time wave simulation for one facility. Pure logic, fixed time step, seeded randomness.
// The pieces live in ./battle/: model (state shapes), setup, enemies, machines and damage.
import { balance, enemyDef, facilityDef } from './content';
import { pathOf } from './path';
import type { RngState } from './rng';
import { applyDamage } from './battle/damage';
import { enemyAbilities, moveEnemies } from './battle/enemies';
import { machineTick } from './battle/machines';
import { gasAndStings, moveRollers, tollGates } from './battle/plans';
import { DT, fx, lying, type Battle } from './battle/model';
import { spawnEnemy } from './battle/setup';

export type { BEnemy, BMachine, Battle, Fx, Patch, Roller } from './battle/model';
export { createBattle } from './battle/setup';
export { applyDamage, damageMachine, itemsByRarity, randomRelic } from './battle/damage';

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
  for (const e of bt.enemies) if (e.alive) e.haste = e.guard = e.veil = 0;
  for (const e of bt.enemies) {
    if (!e.alive) continue;
    enemyAbilities(bt, rng, e, dt, g);
  }

  moveEnemies(bt, rng, dt, g);
  if (bt.done) return;
  tollGates(bt);
  moveRollers(bt, rng, dt, g);
  relicWeather(bt, rng);

  for (const m of bt.machines) {
    if (m.dead) continue;
    machineTick(bt, rng, m, dt, g);
  }

  // Burn ticks
  for (const e of bt.enemies) {
    if (!e.alive || e.burnUntil <= bt.t || e.burnDps <= 0) continue;
    if (enemyDef(e.defId).abilities.includes('burnImmune')) continue;
    const src = bt.machines.find((m) => m.uid === e.burnSrc);
    let dmg = e.burnDps * dt;
    let oil = 0;
    for (const p of bt.patches) if (p.oil > oil && p.until > bt.t && Math.hypot(p.x - e.x, p.y - e.y) <= p.r) oil = p.oil;
    dmg *= 1 + oil;
    applyDamage(bt, rng, e, dmg, 'fire', src ?? null, { direct: false, isBurn: true });
  }

  gasAndStings(bt, rng, dt);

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

/** Relics that act on their own: lightning on the strongest enemy, and a toll that chills the whole road. */
function relicWeather(bt: Battle, rng: RngState): void {
  if (bt.t >= bt.nextStorm) {
    bt.nextStorm = bt.t + 60 / bt.town.storm!;
    const alive = bt.enemies.filter((e) => e.alive && e.burrowUntil <= bt.t && !lying(bt, e));
    if (alive.length) {
      const e = alive.reduce((a, b) => (b.hp > a.hp ? b : a));
      fx(bt, { k: 'chain', pts: [[e.x - 2.5, e.y - 2.5], [e.x, e.y]] });
      applyDamage(bt, rng, e, balance().relicStormDamage * bt.plan.hpMult, 'electric', null, { direct: false });
    }
  }
  if (bt.t >= bt.nextToll) {
    bt.nextToll = bt.t + 60 / bt.town.toll!;
    for (const e of bt.enemies) if (e.alive) { e.slow = Math.max(e.slowUntil > bt.t ? e.slow : 0, 0.35); e.slowUntil = Math.max(e.slowUntil, bt.t + 3); }
  }
}

// Real-time wave simulation for one facility. Pure logic, fixed time step, seeded randomness.
// The pieces live in ./battle/: model (state shapes), setup, enemies, machines and damage.
import { balance, enemyDef, facilityDef } from './content';
import { pathOf } from './path';
import type { RngState } from './rng';
import { applyDamage } from './battle/damage';
import { enemyAbilities, moveEnemies } from './battle/enemies';
import { machineTick } from './battle/machines';
import { DT, type Battle } from './battle/model';
import { spawnEnemy } from './battle/setup';

export type { BEnemy, BMachine, Battle, Fx, Patch } from './battle/model';
export { createBattle } from './battle/setup';
export { applyDamage, damageMachine, itemsByRarity } from './battle/damage';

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
  for (const e of bt.enemies) if (e.alive) e.haste = 0;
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
    if (enemyDef(e.defId).abilities.includes('burnImmune')) continue;
    const src = bt.machines.find((m) => m.uid === e.burnSrc);
    let dmg = e.burnDps * dt;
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

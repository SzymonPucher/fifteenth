// Enemy behaviour: abilities and auras, walking the road, barricade sieges, mines and leaks.
import { L } from '../../i18n';
import { balance, enemyDef, machineDef } from '../content';
import { dirAt, pointAt, type PathGeom } from '../path';
import { rand, type RngState } from '../rng';
import { hasEffect } from '../stats';
import { applyDamage, damageMachine, killEnemy } from './damage';
import { damageMult } from './machines';
import { fx, lying, nearestMachine, type BEnemy, type Battle } from './model';
import { spawnEnemy } from './setup';
import { due, goOff, meetsWall, odd, pace } from './oddities';
import { atWall, mined, tricks, under, wade } from './specials';

export function enemyAbilities(bt: Battle, rng: RngState, e: BEnemy, dt: number, g: PathGeom): void {
  const def = enemyDef(e.defId);
  const P = def.params ?? {};
  const abilities = def.phases ? def.phases[e.phase].abilities : def.abilities;
  const t = bt.t;
  if (under(bt, e, 'mute') || lying(bt, e)) return;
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
        if (due(e, dt, 'heal', P.every ?? 3)) {
          for (const o of bt.enemies) {
            if (o.alive && o !== e && o.defId === e.defId && !under(bt, o, 'chill') && Math.hypot(o.x - e.x, o.y - e.y) <= (P.healRange ?? 3) && o.hp < o.maxHp) {
              o.hp = Math.min(o.maxHp, o.hp + (P.heal ?? 10) * bt.plan.hpMult);
              fx(bt, { k: 'text', x: o.x, y: o.y, text: '+', tone: 'heal' });
            }
          }
        }
        break;
      case 'burrow':
        if (t >= e.nextBurrow && !under(bt, e, 'mired')) {
          e.burrowUntil = t + (P.burrowTime ?? 3);
          e.nextBurrow = t + (P.burrowEvery ?? 7);
        }
        break;
      case 'leechBite':
        if (due(e, dt, 'bite', P.biteEvery ?? 1.5)) {
          const m = nearestMachine(bt, e.x, e.y, P.biteRange ?? 1.3);
          if (m) {
            damageMachine(bt, rng, m, P.biteDamage ?? 8, e);
            m.apStrips = m.apStrips.filter((x) => x > t);
            if (m.apStrips.length < (P.maxStacks ?? 3)) m.apStrips.push(t + (P.stackTime ?? 10));
          }
        }
        break;
      case 'grab':
        if (due(e, dt, 'grab', P.grabEvery ?? 8)) {
          const m = nearestMachine(bt, e.x, e.y, P.grabRange ?? 3);
          if (m) {
            m.stunUntil = t + (P.grabStun ?? 2.5);
            damageMachine(bt, rng, m, P.grabDamage ?? 30, e);
            fx(bt, { k: 'chain', pts: [[e.x, e.y], [m.x, m.y]] });
          }
        }
        break;
      case 'spores':
        if (due(e, dt, 'spores', P.sporeEvery ?? 5)) {
          const cands = bt.machines.filter((m) => !m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.sporeRange ?? 4));
          if (cands.length) {
            const m = cands[Math.floor(rand(rng) * cands.length)];
            for (const o of bt.machines) if (!o.dead && Math.hypot(o.x - m.x, o.y - m.y) <= 1) damageMachine(bt, rng, o, P.sporeDamage ?? 25, e);
            fx(bt, { k: 'boom', x: m.x, y: m.y, r: 1, type: 'explosive' });
          }
        }
        break;
      case 'shards':
        if (due(e, dt, 'shards', P.shardEvery ?? 4)) {
          for (const m of bt.machines) if (!m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.shardRange ?? 2.2)) damageMachine(bt, rng, m, P.shardDamage ?? 18, e);
          fx(bt, { k: 'pulse', x: e.x, y: e.y, r: P.shardRange ?? 2.2, type: 'physical' });
        }
        break;
      case 'summon':
        if (e.bellHp > 0 && due(e, dt, 'summon', P.summonEvery ?? 10)) {
          for (let i = 0; i < (P.summonCount ?? 2); i++) spawnEnemy(bt, rng, 'hollow_choir', Math.max(0, e.s - 0.4 - i * 0.3), true);
        }
        break;
      case 'summonMites':
        if (e.hp / e.maxHp < 0.5 && due(e, dt, 'mites', P.miteEvery ?? 6)) {
          for (let i = 0; i < (P.miteCount ?? 4); i++) spawnEnemy(bt, rng, 'sporecap_mite', Math.max(0, e.s - 0.3 - i * 0.2), true);
        }
        break;
      default:
        odd(bt, rng, e, ab, def, dt, g);
    }
  }
}

export function moveEnemies(bt: Battle, rng: RngState, dt: number, g: PathGeom): void {
  const b = balance();
  const t = bt.t;
  // On-path blockers, in the order they are met
  const blockers = bt.machines.filter((m) => m.onPath && !m.dead && (m.behavior === 'barricade' || m.behavior === 'decoy')).sort((a, b) => a.s - b.s);
  const fields = bt.machines.filter((m) => !m.dead && hasEffect(m.st, 'slowField'));
  const layers = bt.machines.filter((m) => m.behavior === 'mines');
  let front = 0;
  for (const e of bt.enemies) {
    if (!e.alive) continue;
    if (e.s > front) front = e.s;
    const def = enemyDef(e.defId);
    if (e.stunUntil > t || lying(bt, e)) continue;
    let slow = e.slowUntil > t ? e.slow : 0;
    let mud = 0;
    for (const p of bt.patches) if (p.until > t && !e.flying && Math.hypot(p.x - e.x, p.y - e.y) <= p.r) { mud = Math.max(mud, p.slow); wade(bt, e, p); }
    slow = Math.max(slow, under(bt, e, 'sick'));
    // What lies on the road slows on top of cold and shocks.
    slow = 1 - (1 - slow) * (1 - mud);
    for (const m of fields) {
      const sf = hasEffect(m.st, 'slowField')!;
      if (Math.hypot(m.x - e.x, m.y - e.y) <= Number(sf.radius ?? 1)) slow = Math.max(slow, Number(sf.value));
    }
    if (e.boss) slow *= 0.5;
    slow = Math.min(b.slowCap, slow);
    const phaseMult = def.phases?.[e.phase]?.speedMult ?? 1;
    let v = e.speed * (1 - slow) * (1 + e.haste) * phaseMult * pace(bt, e, def, g) * (1 - (bt.town.enemySlow ?? 0));
    if (e.burrowUntil > t) v *= 1.1;
    const scared = e.fearUntil > t;
    let ns = scared ? Math.max(0, e.s - v * dt) : e.s + v * dt;
    e.blocked = false;
    if (!e.flying && !scared) {
      for (const m of blockers) {
        if (m.dead) continue;
        if (m.s > e.s - 0.05 && m.s < ns + 0.35) {
          const met = meetsWall(bt, e, def, m);
          if (met === 'over') { e.s = ns = m.s + 0.36; continue; } // the next wall may be right behind this one
          if (met === 'boom') { goOff(bt, rng, e, def); killEnemy(bt, rng, e, null); break; }
          ns = Math.min(ns, m.s - 0.35);
          if (ns < e.s) ns = e.s;
          e.blocked = true;
          e.stuck += dt;
          // Attack the blocker
          const siegeSlow = machineDef(m.defId).params?.siegeSlow ?? 0;
          const flood = machineDef(m.defId).params?.flood ?? 0;
          const force = atWall(bt, m, e, g);
          ns = Math.min(ns, e.s); // thrown back: it does not step forward again at once
          damageMachine(bt, rng, m, force * def.siege * bt.plan.hpMult ** 0.5 * (1 + Math.max(0, e.stuck - 20) / 20) * (1 - siegeSlow - flood * 0.5) * dt, e, true);
          const ts = hasEffect(m.st, 'thornSlow');
          if (ts) { e.slow = Math.max(e.slow, Number(ts.value)); e.slowUntil = t + Number(ts.time); }
          const thorns = (machineDef(m.defId).thorns ?? 0) + (bt.town.thorns ?? 0);
          if (thorns > 0 && !tricks(m).sweep) applyDamage(bt, rng, e, thorns * dt, 'physical', m, { direct: false });
          const trail = machineDef(m.defId).params?.trailSlow;
          if (trail) { e.slow = Math.max(e.slow, trail); e.slowUntil = t + 2; }
          const alarm = machineDef(m.defId).params?.alarm;
          if (alarm) for (const o of bt.machines) if (!o.dead && Math.hypot(o.x - m.x, o.y - m.y) <= 3) { o.buff = Math.max(o.buff, alarm); o.buffUntil = t + 0.5; }
          break;
        }
      }
    }
    if (!e.alive) continue; // blew up at the wall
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
      for (const m of layers) {
        if (m.dead || m.mines.length === 0) continue;
        const idx = m.mines.findIndex((ms) => Math.abs(ms - e.s) < 0.35);
        if (idx >= 0) {
          // One mine, or with the right layer every other one close by too.
          const first = m.mines[idx];
          const set = tricks(m).rumble ? m.mines.filter((ms) => Math.abs(ms - first) <= tricks(m).rumble) : [first];
          m.mines = m.mines.filter((ms) => !set.includes(ms));
          const st = m.st;
          const r = Math.max(0.6, st.splash || 0.9);
          for (const ms of set) {
            const mp = pointAt(g, ms);
            for (const o of bt.enemies.slice()) {
              if (!o.alive || o.flying || Math.hypot(o.x - mp.x, o.y - mp.y) > r) continue;
              applyDamage(bt, rng, o, st.damage * damageMult(bt, m), st.damageType, m, { direct: false });
              if (st.slow > 0) { o.slow = Math.max(o.slow, st.slow); o.slowUntil = t + st.slowDuration; }
              mined(bt, m, o, g);
            }
            fx(bt, { k: 'boom', x: mp.x, y: mp.y, r, type: st.damageType });
          }
        }
      }
    }
    if (e.alive && !bt.stomped && bt.town.stomp && e.s > g.length * 0.85) {
      bt.stomped = true;
      for (const o of bt.enemies) if (o.alive && !o.flying) o.stunUntil = Math.max(o.stunUntil, t + bt.town.stomp * (o.boss ? 0.4 : 1));
      fx(bt, { k: 'pulse', x: e.x, y: e.y, r: 6, type: 'bell' });
    }
    if (e.alive && e.s >= g.length && bt.secondChances > 0) {
      bt.secondChances--;
      fx(bt, { k: 'text', x: e.x, y: e.y, text: L('Thrown back!', 'Odrzucony!'), tone: 'crit' });
      e.s = 0;
      continue;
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
  bt.danger = front / g.length;
}

import type { BattleSim } from '../sim/systems/battle';
import type { Camera } from './camera';
import { project } from './iso';

/**
 * Battle "cinematographer": scores what is happening and steers the camera to the
 * best beat. Read-only over the sim, so it can never affect the outcome.
 */
export class Cinematographer {
  private hold = 0;
  private evalTimer = 0;
  private current: { x: number; y: number; zoom: number; score: number } | null = null;
  caption = '';

  constructor(private camera: Camera) {}

  update(sim: BattleSim, dtSec: number): void {
    this.hold -= dtSec;
    this.evalTimer -= dtSec;
    if (this.evalTimer > 0) return;
    this.evalTimer = 0.4;

    const now = sim.time;
    const recent = sim.events.filter((e) => now - e.t < 1.6);
    let best: { x: number; y: number; zoom: number; score: number; caption: string } | null = null;
    for (const e of recent) {
      let score = 0;
      for (const o of recent) if (Math.hypot(o.x - e.x, o.y - e.y) < 2.5) score += o.weight * (1 - (now - o.t) / 1.6);
      const zoom = e.kind === 'boss' || e.kind === 'bossdown' ? 1.1 : e.kind === 'brute' ? 1.45 : e.kind === 'breach' ? 1.25 : 1.3;
      const caption = {
        boss: 'Something old walks at the head of the Procession',
        brute: 'Something heavy crests the ridge',
        elite: 'An elite marches with the Procession',
        breach: 'They reach the gate!',
        arrive: 'The Procession arrives',
        block: 'They pile up against the barricade',
        blockbreak: 'The blockade gives way!',
        kill: 'The line holds',
        fire: 'The machines open fire',
        leak: 'They reach the gate!',
        blast: 'Shells burst among them',
        split: 'The brood spills out',
        bossdown: 'It falls. Something old is dead.',
      }[e.kind];
      if (!best || score > best.score) best = { x: e.x, y: e.y, zoom, score, caption };
    }
    // fallback: the vanguard, framed with the pack behind it
    const alive = sim.enemies.filter((e) => e.alive);
    if (alive.length > 0) {
      const front = alive.reduce((a, b) => (b.dist > a.dist ? b : a));
      const pack = alive.filter((e) => front.dist - e.dist < 6);
      const cx = pack.reduce((s, e) => s + e.x, 0) / pack.length;
      const cy = pack.reduce((s, e) => s + e.y, 0) / pack.length;
      const spread = Math.max(...pack.map((e) => Math.hypot(e.x - cx, e.y - cy)), 1);
      const fallback = { x: (cx + front.x) / 2, y: (cy + front.y) / 2, zoom: Math.max(0.75, Math.min(1.35, 4 / spread)), score: 2.5, caption: `${alive.length} on the road` };
      if (!best || best.score < fallback.score) best = fallback;
    }
    const boss = sim.enemies.find((e) => e.alive && e.def.boss);
    if (boss && (!best || best.score < 10)) best = { x: boss.x, y: boss.y, zoom: 1.05, score: 10, caption: `${boss.def.name} \u00b7 ${Math.max(0, Math.round(boss.hp))} / ${boss.maxHp}` };
    if (!best) return;
    const switching = !this.current || Math.hypot(best.x - this.current.x, best.y - this.current.y) > 1.5;
    if (switching && this.hold > 0 && best.score < (this.current?.score ?? 0) * 2) return;
    if (switching) this.hold = 2.2;
    this.current = best;
    this.caption = best.caption;
    const p = project(best.x, best.y);
    this.camera.moveTo(p.x, p.y - 20, best.zoom);
  }
}

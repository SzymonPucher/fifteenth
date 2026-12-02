import type { BattleSim } from '../sim/systems/battle';
import { el, esc, onAct } from './dom';

export class BattleHud {
  private root = el('div');
  private top = el('div', 'battle-top panel');
  private ctrl = el('div', 'battle-ctrl panel');
  private ctrlKey = '';

  constructor(on: (act: string, arg: string) => void) {
    this.root.append(this.top, this.ctrl);
    onAct(this.ctrl, on);
    document.getElementById('ui')!.appendChild(this.root);
  }

  render(sim: BattleSim, caption: string, speed: number, freeLook: boolean, hearth: number): void {
    const alive = sim.enemies.filter((e) => e.alive).length;
    const remaining = sim.spawns.length - sim.spawnIndex + alive;
    const bolts = sim.shooters.filter((s) => s.usesAmmo).reduce((a, s) => a + s.ammo.ammo, 0);
    const shells = sim.shooters.filter((s) => s.usesAmmo).reduce((a, s) => a + s.ammo.shells, 0);
    const given = sim.shooters.reduce((a, s) => a + s.ammoGiven.shells, 0);
    const boss = sim.enemies.find((e) => e.alive && e.def.boss);
    const t = Math.floor(sim.time);
    this.top.innerHTML = `<div class="small muted">THE FIFTEENTH · ${esc(sim.label)} · ${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}</div>
      <div class="caption">${esc(caption)}</div>
      <div class="small">Felled <b>${sim.kills}</b> · still coming <b>${remaining}</b> · at the gate <b class="${sim.leaked ? 'bad' : ''}">${sim.leaked}</b> · hearth <b>${Math.max(0, hearth - sim.hearthDamage)}</b> · bolts <b class="${bolts < 10 && sim.shooters.some((s) => s.usesAmmo) ? 'warn' : ''}">${bolts}</b>${given > 0 ? ` · shells <b>${shells}</b>` : ''}${sim.elites ? ` · ${sim.elites} elite` : ''}</div>
      ${boss ? `<div class="bossbar"><span>${esc(boss.def.name)}</span><div class="bar"><i style="width:${Math.max(0, (boss.hp / boss.maxHp) * 100)}%"></i></div></div>` : ''}`;
    const key = `${speed}|${freeLook}`;
    if (key === this.ctrlKey) return;
    this.ctrlKey = key;
    const sp = (v: number, label: string) => `<button class="${speed === v ? 'active' : ''}" data-act="speed" data-arg="${v}">${label}</button>`;
    this.ctrl.innerHTML = `${sp(0.4, 'Slow')}${sp(1, '1×')}${sp(2, '2×')}${sp(4, '4×')}
      <button class="${freeLook ? 'active' : ''}" data-act="freelook">Free look</button>
      <button class="primary" data-act="skip">Skip to result</button>`;
  }

  destroy(): void {
    this.root.remove();
  }
}

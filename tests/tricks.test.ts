// Every machine has a purpose: its trick works in battle and the shop says so.
import { describe, expect, it } from 'vitest';
import { createBattle, stepBattle, type Battle, type BEnemy } from '../src/core/battle';
import { spawnEnemy } from '../src/core/battle/setup';
import { damageMult } from '../src/core/battle/machines';
import { under } from '../src/core/battle/specials';
import { content, facilityDef, machineDef } from '../src/core/content';
import { pathOf, pointAt } from '../src/core/path';
import { makeRng, type RngState } from '../src/core/rng';
import { dispatch, newGame } from '../src/core/game';
import type { Machine } from '../src/core/types';
import type { WavePlan } from '../src/core/waves';
import { machineLine, machineTrick } from '../src/ui/html';

const TOWN = 'drowned_harbor';
const PATH = pathOf(facilityDef(TOWN).map);
const EMPTY = { groups: [], hpMult: 1, speedMult: 1, armorAdd: 0, wave: 1 } as unknown as WavePlan;

function machine(id: string, s: number, uid = 1, side = 1.2): Machine {
  const d = machineDef(id);
  const p = pointAt(PATH, s);
  return { uid, defId: id, items: {}, hp: d.hp, pos: { x: p.x + (d.placement === 'on' ? 0 : side), y: p.y }, pathS: s, kills: 0, wavesFought: 0 };
}
class Fight {
  bt: Battle;
  rng: RngState = makeRng(4);
  constructor(...machines: Machine[]) { this.bt = createBattle(makeRng(4), TOWN, 15, EMPTY, machines, { recordFx: true, site: { id: TOWN } }); }
  add(id: string, s: number, hp = 1e5): BEnemy { const e = spawnEnemy(this.bt, this.rng, id, s, false); e.hp = e.maxHp = hp; return e; }
  run(seconds: number): this { const end = this.bt.t + seconds; while (this.bt.t < end && !this.bt.done) stepBattle(this.bt, this.rng); return this; }
  said(text: string): boolean { return this.bt.fx.some((f) => f.k === 'text' && f.text === text); }
}
const lost = (e: BEnemy) => e.maxHp - e.hp;

describe('machine tricks', () => {
  it('the shop tells every machine apart by more than its numbers', () => {
    const seen = new Map<string, string>();
    for (const d of content.machines) {
      const says = `${d.family}: ${machineLine(d)} ${machineTrick(d)}`.replace(/[\d.]+/g, '#');
      expect(seen.get(says), `${d.id} reads like ${seen.get(says)}`).toBeUndefined();
      seen.set(says, d.id);
      if (!d.plan && d.id !== d.family) expect(machineTrick(d), d.id).not.toBe('');
      expect(says, d.id).not.toMatch(/undefined|NaN/);
    }
  });

  it('cannons go through shields, gatlings hit dodgers, mortars reach the dug in', () => {
    const f = new Fight(machine('cannon', 12));
    const orc = f.add('orc_shield', 11);
    f.run(1);
    expect(orc.shieldHit).toEqual([]);
    expect(lost(orc)).toBeGreaterThan(0);
    const g = new Fight(machine('gatling', 12));
    g.add('elf_skirmisher', 11);
    expect(g.run(3).said('dodge')).toBe(false);
    const h = new Fight(machine('mortar', 12, 1, 2));
    h.add('orc_raider', 11.5);
    const mite = h.add('sporecap_mite', 11.5);
    mite.burrowUntil = 99;
    mite.nextBurrow = Infinity;
    h.run(2);
    expect(lost(mite)).toBeGreaterThan(0);
  });

  it('a tally gun hits harder for each of its own kills, until the wave ends', () => {
    const own = machine('tally', 12);
    const f = new Fight(own, machine('gatling', 40, 2));
    const [gun, other] = f.bt.machines;
    expect(damageMult(f.bt, gun)).toBe(1);
    f.add('iron_sentinel', 1); // the wave goes on until it is through
    for (let i = 0; i < 10; i++) { f.add('orc_raider', 11, 1); f.run(0.8); }
    expect(gun.kills).toBe(10);
    expect(damageMult(f.bt, gun)).toBeCloseTo(2);
    expect(f.said('Damage +100%')).toBe(true);
    other.kills = 5;
    expect(damageMult(f.bt, gun)).toBeCloseTo(2);
    expect(damageMult(f.bt, other)).toBe(1);
    // Kills of earlier waves do not count.
    own.kills = 10;
    expect(damageMult(new Fight(own).bt, new Fight(own).bt.machines[0])).toBe(1);
  });

  it('a siege bombard hits harder on attackers held at a wall', () => {
    const at = (wall: boolean) => {
      const f = new Fight(machine('siege_bombard', 12, 1, 2), ...(wall ? [machine('iron_bulwark', 12.4, 2)] : []));
      const e = f.add('mossback_stagbeast', 12);
      if (wall) f.run(0.2);
      f.run(1.5);
      return lost(e);
    };
    expect(at(true)).toBeGreaterThan(at(false) * 1.4);
  });

  it('cold and shocks keep healers from healing', () => {
    for (const id of ['frost', 'static_net']) {
      const f = new Fight(machine(id, 12));
      f.add('hollow_choir', 11.8);
      const b = f.add('hollow_choir', 11.9);
      f.run(1.3);
      expect(under(f.bt, b, id === 'frost' ? 'chill' : 'mute'), id).toBe(1);
    }
  });

  it('those who die in the shattering cold burst over their neighbours', () => {
    const f = new Fight(machine('shatter_emitter', 12));
    f.add('orc_raider', 11.8, 50);
    const big = f.add('orc_raider', 11.6);
    f.bt.enemies[0].maxHp = 4000;
    f.run(1.2);
    expect(lost(big)).toBeGreaterThan(700);
  });

  it('a shot-down flier crashes on those below, and a skyhook reels fliers back', () => {
    const f = new Fight(machine('flak_battery', 12));
    f.add('ticking_gull', 11.6, 20);
    const below = f.add('orc_raider', 11.6);
    f.run(1);
    expect(lost(below)).toBeGreaterThan(150);
    const g = new Fight(machine('skyhook', 12));
    const gull = g.add('ticking_gull', 11);
    const s = gull.s;
    g.run(0.6);
    expect(gull.s).toBeLessThan(s + 0.5);
  });

  it('gates slam and wash, blades reach the whole crowd, and small fry barely scratch a bulwark', () => {
    const f = new Fight(machine('portcullis', 12));
    const e = f.add('orc_raider', 11.9);
    expect(f.run(1).said('Slam!')).toBe(true);
    expect(e.held).toBeGreaterThan(0);
    const g = new Fight(machine('sluice_gate', 12));
    const w = g.add('orc_raider', 11.6);
    g.run(0.3);
    expect(w.s).toBeLessThan(10.5);
    const h = new Fight(machine('blade_wheel', 12));
    h.add('orc_raider', 11.9);
    const second = h.add('mossback_stagbeast', 11.1);
    h.run(0.6);
    expect(lost(second)).toBeGreaterThan(20);
    const hurt = (id: string, by: string) => { const k = new Fight(machine(id, 12)); k.add(by, 11.9); k.run(3); const m = k.bt.machines[0]; return (m.maxHp - m.hp) / (1 - m.st.armor) / 3; };
    expect(hurt('iron_bulwark', 'orc_raider')).toBeLessThan(hurt('wall', 'orc_raider') * 0.5);
    expect(hurt('iron_bulwark', 'mossback_stagbeast')).toBeGreaterThan(hurt('wall', 'mossback_stagbeast') * 0.9);
  });

  it('a straw knight gets up once, and a jester sends them running', () => {
    const f = new Fight(machine('straw_knight', 12));
    f.bt.machines[0].hp = 1;
    f.add('orc_raider', 11.9);
    f.run(1);
    expect(f.said('Up again!')).toBe(true);
    expect(f.bt.machines[0].dead).toBe(false);
    const g = new Fight(machine('hanged_jester', 12));
    const e = g.add('orc_raider', 11.5);
    g.run(1);
    expect(e.fearUntil).toBeGreaterThan(0);
  });

  it('glue holds, but nobody for ever', () => {
    const f = new Fight(machine('glue_mortar', 12, 1, 2.2));
    const e = f.add('orc_raider', 8);
    f.run(4);
    expect(under(f.bt, e, 'glued')).toBe(1);
    const s = e.s;
    f.run(12);
    expect(e.s).toBeGreaterThan(s + 2);
  });

  it('anything burning sets oil alight, and tar slows on top of cold', () => {
    const f = new Fight(machine('oil_sprayer', 12, 1, 2.2));
    const e = f.add('orc_raider', 9);
    f.run(0.3);
    expect(f.bt.patches.some((p) => p.fire)).toBe(false);
    e.burnDps = 1; e.burnUntil = f.bt.t + 5;
    f.run(1);
    expect(f.bt.patches.some((p) => p.fire)).toBe(true);
    const pace = (...ids: string[]) => { const g = new Fight(...ids.map((id, i) => machine(id, 12, i + 1, i ? -1.2 : 2))); const o = g.add('orc_raider', 11.5); g.run(1.2); const s = o.s; g.run(1); return o.s - s; };
    expect(pace('tar', 'frost')).toBeLessThan(pace('frost') * 0.85);
  });

  it('a crusher finishes the giant it started on', () => {
    const f = new Fight(machine('crusher_crane', 12));
    const a = f.add('mossback_stagbeast', 11.8);
    const b = f.add('mossback_stagbeast', 11.5);
    f.run(9);
    expect(Math.min(lost(a), lost(b))).toBe(0);
  });

  it('a repair crane mends the walls near it after the wave', () => {
    const left = (crane: boolean) => {
      const g = newGame(3, TOWN);
      const fs = g.facilities[TOWN];
      fs.machines = [{ ...machine('stone_wall', 12), hp: 300 }, ...(crane ? [machine('repair_crane', 12, 2, 1.8)] : [])];
      while (g.phase !== 'battle') dispatch(g, g.pendingEvent ? { type: 'chooseEvent', option: 0 } : { type: 'advanceToWave' });
      g.battles[TOWN].spawns = []; // nobody comes: the wave is won at once
      dispatch(g, { type: 'finishBattle' });
      return g.facilities[TOWN].machines.find((m) => m.uid === 1)!.hp;
    };
    expect(left(true)).toBeGreaterThan(left(false) + 400);
  });

  it('mines set each other off, and a perfect mirror copies the trick with the gun', () => {
    const f = new Fight(machine('tremor_layer', 12));
    f.bt.machines[0].mines = [11, 12, 13];
    f.bt.machines[0].cooldown = 99;
    f.add('orc_raider', 10.7);
    f.run(0.5);
    expect(f.bt.machines[0].mines.length).toBe(0);
    const g = new Fight(machine('siege_bombard', 12, 1, 2), machine('twin_mirror', 12, 2, 0.6));
    expect(g.bt.machines[1].tricks?.held).toBe(machineDef('siege_bombard').params!.held);
  });

  it('a chime loads slow guns, and rot jumps from the dead', () => {
    const shots = (chime: boolean) => { const f = new Fight(machine('siege_bombard', 12, 1, 2), ...(chime ? [machine('chime_of_haste', 12, 2, 3.5)] : [])); f.add('mossback_stagbeast', 11.9); f.run(12); return f.bt.machines[0].shots; };
    expect(shots(true)).toBeGreaterThan(shots(false) * 1.5);
    const f = new Fight(machine('plague_trebuchet', 12, 1, 2), machine('gatling', 12, 2, -1.2));
    f.add('orc_raider', 11.9, 40);
    f.run(0.1);
    const e = f.bt.enemies[0];
    e.rotUntil = 99; e.rotJump = 1.5; e.rotDrop = 1;
    const o = f.add('orc_raider', e.s - 0.4);
    f.run(2);
    expect(e.alive).toBe(false);
    expect(o.rotUntil).toBeGreaterThan(0);
  });
});

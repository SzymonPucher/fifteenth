// The bestiary: who comes to which town, what they have in common there, and that every odd thing they do happens in battle
// and is told in the interface.
import { afterAll, describe, expect, it } from 'vitest';
import { dayIndexOf } from '../src/core/calendar';
import { createBattle, stepBattle, type Battle, type BEnemy } from '../src/core/battle';
import { applyDamage, killEnemy } from '../src/core/battle/damage';
import { ODD } from '../src/core/battle/oddities';
import { spawnEnemy } from '../src/core/battle/setup';
import { content, enemyDef, facilityDef, machineDef } from '../src/core/content';
import { applyEffects } from '../src/core/events';
import { newGame } from '../src/core/game';
import { pathOf, pointAt } from '../src/core/path';
import { makeRng, type RngState } from '../src/core/rng';
import type { DamageType, EnemyDef, Machine } from '../src/core/types';
import { enemyCost, introducedTypes, limitKinds, MAX_KINDS, planWave, type WavePlan } from '../src/core/waves';
import { loadGame, saveGame } from '../src/core/save';
import { useLanguage } from '../src/i18n/content';
import { enemyTip, enemyTricks, untold } from '../src/ui/enemies';

const TOWN = 'drowned_harbor';
const PATH = pathOf(facilityDef(TOWN).map);
const EMPTY = { groups: [], hpMult: 1, speedMult: 1, armorAdd: 0, wave: 1 } as unknown as WavePlan;
const at = (fid: string): EnemyDef[] => facilityDef(fid).enemies.map(enemyDef);
const own = (fid: string): EnemyDef[] => at(fid).filter((d) => content.facilities.filter((f) => f.enemies.includes(d.id)).length === 1);
/** The first enemy that does this, and as little else as possible. */
const who = (ability: string): string => content.enemies.filter((e) => e.abilities.includes(ability)).sort((a, b) => a.abilities.length - b.abilities.length)[0].id;

function machine(id: string, s: number, uid = 1, side = 1.2): Machine {
  const d = machineDef(id);
  const p = pointAt(PATH, s);
  return { uid, defId: id, items: {}, hp: d.hp, pos: { x: p.x + (d.placement === 'on' ? 0 : side), y: p.y }, pathS: s, kills: 0, wavesFought: 0 };
}
class Fight {
  bt: Battle;
  rng: RngState = makeRng(4);
  constructor(...machines: Machine[]) {
    this.bt = createBattle(makeRng(4), TOWN, 15, EMPTY, machines, { recordFx: true, site: { id: TOWN } });
    for (const m of this.bt.machines) m.cooldown = 1e9; // they stand there and take it
  }
  add(id: string, s: number, hp = 1000): BEnemy {
    const e = spawnEnemy(this.bt, this.rng, id, s, false);
    e.hp = e.maxHp = hp;
    e.armor = 0;
    return e;
  }
  run(seconds: number): this { const end = this.bt.t + seconds; while (this.bt.t < end && !this.bt.done) stepBattle(this.bt, this.rng); return this; }
  hurt(e: BEnemy, amount: number, type: DamageType = 'physical'): void { applyDamage(this.bt, this.rng, e, amount, type, null, { direct: false } as never); }
  shown(k: string): boolean { return this.bt.fx.some((f) => f.k === k); }
}

describe('the bestiary', () => {
  it('sends thirty kinds to every town, no more than seven of them shared', () => {
    for (const f of content.facilities) {
      const kinds = new Set(f.enemies).size;
      expect(kinds, f.id).toBe(30);
      expect(kinds - own(f.id).length, f.id).toBeLessThanOrEqual(7);
    }
  });

  it('sends nobody to more than three towns', () => {
    for (const e of content.enemies.filter((d) => !d.boss)) {
      const towns = content.facilities.filter((f) => f.enemies.includes(e.id)).length;
      expect(towns, e.id).toBeLessThanOrEqual(3);
    }
  });

  it('gives most of them in each town something in common', () => {
    const share = (fid: string, is: (d: EnemyDef) => boolean): number => own(fid).filter(is).length / own(fid).length;
    const speed = (fid: string): number => own(fid).reduce((a, d) => a + d.speed, 0) / own(fid).length;
    expect(at('frostbound_mine').filter((d) => d.flying)).toEqual([]);
    expect(share('frostbound_mine', (d) => (d.takes?.fire ?? 1) > 1.5)).toBeGreaterThan(0.7);
    expect(at('glacier_citadel').filter((d) => d.flying).length).toBeGreaterThanOrEqual(24);
    expect(share('drowned_harbor', (d) => (d.takes?.electric ?? 1) >= 1.5)).toBeGreaterThan(0.7);
    expect(share('clockwork_foundry', (d) => d.abilities.includes('wind'))).toBeGreaterThan(0.7);
    expect(share('ashfall_forge', (d) => (d.takes?.fire ?? 1) < 0.6 && (d.takes?.frost ?? 1) > 1)).toBeGreaterThan(0.7);
    expect(share('ashfall_forge', (d) => d.abilities.includes('deathBlast'))).toBeGreaterThan(0.7);
    expect(share('sunken_reliquary', (d) => d.abilities.includes('rise'))).toBeGreaterThan(0.7);
    expect(share('sporehollow_depot', (d) => d.abilities.includes('spill') || d.abilities.includes('brood'))).toBeGreaterThan(0.6);
    expect(at('sporehollow_depot').filter((d) => d.abilities.some((a) => a === 'spill' || a === 'spillCorpses')).length).toBeGreaterThan(15);
    expect(at('ashfall_forge').filter((d) => d.abilities.includes('deathBlast')).length).toBeGreaterThan(15);
    expect(share('bellhollow_chapel', (d) => (d.takes?.physical ?? 1) < 1 && (d.takes?.explosive ?? 1) > 1)).toBeGreaterThan(0.7);
    expect(at('bellhollow_chapel').filter((d) => d.abilities.some((a) => ['choirHeal', 'wardAura', 'veilAura', 'mend', 'hasteAura', 'rally'].includes(a))).length).toBeGreaterThan(11);
    expect(speed('thornmantle_warren')).toBeGreaterThan(2.5);
    expect(speed('sporehollow_depot')).toBeLessThan(1.2);
  });

  it('brings them all within a year and a half', () => {
    for (const f of content.facilities) {
      expect(introducedTypes(f.id, 0).length, f.id).toBeGreaterThan(0);
      expect(new Set(introducedTypes(f.id, 17)).size, f.id).toBe(new Set(f.enemies).size);
    }
  });

  it('sends at most five kinds in a wave, the boss included', () => {
    const kinds = (p: WavePlan): number => new Set(p.groups.map((x) => x.defId)).size;
    expect(MAX_KINDS).toBe(5);
    let most = 0;
    for (const f of content.facilities) {
      for (let month = 0; month < 60; month++) {
        const day = dayIndexOf({ year: 1 + Math.floor(month / 12), month: month % 12, day: 15 });
        for (const force of [undefined, 'main', 'raid'] as const) {
          for (let seed = 1; seed <= 5; seed++) {
            const n = kinds(planWave(makeRng(seed), f.id, day, 1, force));
            expect(n, `${f.id} month ${month}`).toBeLessThanOrEqual(5);
            most = Math.max(most, n);
          }
        }
      }
    }
    expect(most).toBe(5);
  });

  it('keeps to five kinds when a story or an old save has more', () => {
    const town = content.facilities.find((f) => f.bosses.length)!.id;
    const g = newGame(3, town);
    const ids = at(town).slice(0, 8).map((d) => d.id);
    const boss = facilityDef(town).bosses[0];
    const kinds = (): string[] => [...new Set(g.nextWaves[town].groups.map((x) => x.defId))];
    const threat = (p: WavePlan): number => p.groups.reduce((a, x) => a + x.count * enemyCost(enemyDef(x.defId)), 0);
    const full = () => [...ids.slice(0, 4).map((defId) => ({ defId, count: 30 })), { defId: boss, count: 1 }];
    for (const fx of [{ type: 'joinWave', enemy: ids[6], share: 0.1 }, { type: 'swapEnemy', to: ids[6], count: 1 }]) {
      // Two groups of each, so that a swap leaves some of the old kind behind.
      g.nextWaves[town].groups = [...full(), ...full().slice(0, 4)];
      applyEffects(g, [fx], { title: '', facilityId: town, told: [] } as never);
      expect(kinds()).toHaveLength(5);
      expect(kinds()).toContain(ids[6]);
      expect(kinds()).toContain(boss);
    }
    g.nextWaves[town].groups = [...ids.map((defId) => ({ defId, count: 30 })), { defId: boss, count: 1 }];
    const before = threat(g.nextWaves[town]);
    const loaded = loadGame(saveGame(g))!.nextWaves[town];
    expect(new Set(loaded.groups.map((x) => x.defId)).size).toBe(5);
    expect(loaded.groups.filter((x) => x.defId === boss)).toHaveLength(1);
    expect(threat(loaded) / before).toBeCloseTo(1, 1);
    limitKinds(loaded);
    expect(new Set(loaded.groups.map((x) => x.defId)).size).toBe(5);
  });

  it('never lets a story bring fliers where nothing flies', () => {
    const g = newGame(3, 'frostbound_mine');
    const before = g.nextWaves.frostbound_mine!.groups.length;
    applyEffects(g, [{ type: 'joinWave', enemy: 'ticking_gull', share: 0.4 }], { title: '', facilityId: 'frostbound_mine', told: [] } as never);
    const groups = g.nextWaves.frostbound_mine!.groups;
    expect(groups.length).toBeGreaterThan(before);
    expect(groups.filter((x) => enemyDef(x.defId).flying)).toEqual([]);
  });
});

describe('what is told about them', () => {
  afterAll(() => useLanguage('en'));
  it('explains every trick in both languages', () => {
    for (const lang of ['en', 'pl'] as const) {
      useLanguage(lang);
      for (const d of content.enemies) {
        expect(untold(d), d.id).toEqual([]);
        expect(enemyTip(d.id), d.id).not.toMatch(/undefined|NaN|null/);
        if (d.abilities.length) expect(enemyTricks(d), d.id).not.toBe('');
      }
    }
  });
});

describe('odd things they do', () => {
  it('spit at a machine in reach, and leave walls alone', () => {
    const f = new Fight(machine('cannon', 12), machine('wall', 10.9, 2));
    f.add(who('spit'), 11.5).speed = 0;
    f.run(12);
    expect(f.bt.machines[0].hp).toBeLessThan(f.bt.machines[0].maxHp);
    expect(f.bt.machines[1].hp).toBe(f.bt.machines[1].maxHp);
    expect(f.shown('spit')).toBe(true);
  });

  it('jam or blind what they spit at', () => {
    for (const [p, until] of [['jam', 'stunUntil'], ['blind', 'blindUntil']] as const) {
      const id = content.enemies.find((e) => e.abilities.includes('spit') && e.params?.[p])!.id;
      const f = new Fight(machine('cannon', 12));
      f.add(id, 11.5).speed = 0;
      f.run(8);
      expect(f.bt.machines[0][until], id).toBeGreaterThan(0);
    }
  });

  it('breathe on everything in front of them, and on nothing behind', () => {
    const f = new Fight(machine('cannon', 12, 1, 1.0), machine('cannon', 12, 2, 1.6), machine('cannon', 12, 3, -1.7));
    f.add('furnace_pig', 12).speed = 0;
    f.run(10);
    expect(f.shown('breath')).toBe(true);
    expect(f.bt.machines.map((m) => m.hp < m.maxHp)).toEqual([true, true, false]);
  });

  it('let others out on the way and at the end', () => {
    const f = new Fight();
    const mother = f.add(who('brood'), 2);
    f.run(30);
    const max = enemyDef(mother.defId).params?.broodMax ?? ODD.broodMax;
    const young = f.bt.enemies.filter((e) => e.defId === enemyDef(mother.defId).spawn).length;
    expect(young).toBeGreaterThan(0);
    expect(young).toBeLessThanOrEqual(max);
    const h = new Fight();
    const full = h.add(who('spill'), 5, 1);
    h.hurt(full, 10);
    expect(full.alive).toBe(false);
    expect(h.bt.enemies.filter((e) => e.alive && e.defId === enemyDef(full.defId).spawn).length).toBe(enemyDef(full.defId).params?.count ?? ODD.count);
  });

  it('sprint, vanish ahead and run down like clockwork', () => {
    const way = (id: string, from: number, seconds: number): number => {
      const f = new Fight();
      const e = f.add(id, from);
      e.speed = 1;
      f.run(seconds);
      return e.s - from;
    };
    expect(way(who('charge'), 2, 12)).toBeGreaterThan(13);
    expect(way(who('blink'), 2, 12)).toBeGreaterThan(13);
    expect(way(who('wind'), 0, 2)).toBeGreaterThan(way(who('wind'), PATH.length - 6, 2) * 1.5);
  });

  it('heal, hide behind a shell and drop their armor', () => {
    const f = new Fight();
    const e = f.add(who('regen'), 2);
    e.hp = 500;
    f.run(3);
    expect(e.hp).toBeGreaterThan(520);
    const shell = f.add(who('ward'), 2);
    shell.ward = shell.wardMax = 100;
    f.hurt(shell, 60);
    expect(shell.hp).toBe(shell.maxHp);
    f.hurt(shell, 400);
    expect(shell.ward).toBeLessThanOrEqual(0);
    expect(shell.hp).toBeLessThan(shell.maxHp);
    const clad = f.add(who('molt'), 2);
    clad.armor = 0.4;
    f.hurt(clad, 1200); // its armor takes part of it
    expect([clad.molted, clad.armor]).toEqual([true, 0]);
  });

  it('look after each other', () => {
    const f = new Fight();
    const [ward, veil, mend] = [who('wardAura'), who('veilAura'), who('mend')];
    for (const id of [ward, veil, mend]) f.add(id, 5).speed = 0;
    const friend = f.add('corpse', 5);
    friend.speed = 0;
    friend.hp = 500;
    f.run(8);
    expect(friend.guard).toBeGreaterThan(0);
    expect(friend.veil).toBeGreaterThan(0);
    expect(friend.hp).toBeGreaterThan(500);
  });

  it('really take less behind cover, and are really missed when hidden', () => {
    const f = new Fight();
    f.add(who('wardAura'), 5).speed = 0;
    const [near, far] = [f.add('corpse', 5), f.add('corpse', 25)];
    near.speed = far.speed = 0;
    f.run(0.5);
    for (const e of [near, far]) f.hurt(e, 100);
    expect(1000 - near.hp).toBeLessThan((1000 - far.hp) * 0.85);
    const h = new Fight();
    h.add(who('veilAura'), 5).speed = 0;
    const hidden = h.add('corpse', 5, 1e6);
    hidden.speed = 0;
    h.run(0.5);
    let missed = 0;
    for (let i = 0; i < 300; i++) if (!applyDamage(h.bt, h.rng, hidden, 1, 'physical', null, { direct: true })) missed++;
    expect(missed / 300).toBeGreaterThan(0.15);
    expect(missed / 300).toBeLessThan(0.45);
  });

  it('run when they are hurt, cracked open or egged on', () => {
    const pace = (id: string, before: (f: Fight, e: BEnemy) => void): number => {
      const f = new Fight();
      const e = f.add(id, 5);
      e.speed = 1;
      before(f, e);
      const from = e.s;
      f.run(2);
      return e.s - from;
    };
    const calm = (): void => {};
    const hurt = (f: Fight, e: BEnemy): void => { e.ward = 0; f.hurt(e, 700); };
    for (const id of [who('enrage'), who('molt')]) expect(pace(id, hurt), id).toBeGreaterThan(pace(id, calm) * 1.25);
    expect(pace('corpse', (f) => killEnemy(f.bt, f.rng, f.add(who('rally'), 5), null))).toBeGreaterThan(pace('corpse', calm) * 1.2);
  });

  it('do nothing of their own while held fast, and do not vanish forward when scared', () => {
    const id = content.enemies.find((e) => e.abilities.includes('blink') && !e.flying)!.id;
    const f = new Fight(machine('cannon', 12));
    const frozen = f.add(id, 5);
    const spitter = f.add(who('spit'), 11.5);
    frozen.stunUntil = spitter.stunUntil = 1e9;
    f.run(12);
    expect(frozen.s).toBe(5);
    expect(f.bt.machines[0].hp).toBe(f.bt.machines[0].maxHp);
    const h = new Fight();
    const scared = h.add(id, 20);
    scared.fearUntil = 1e9;
    h.run(6);
    expect(scared.s).toBeLessThan(20);
  });

  it('vanish no farther than the next wall', () => {
    const id = content.enemies.find((e) => e.abilities.includes('blink') && !e.flying)!.id;
    const f = new Fight(machine('stone_wall', 10));
    f.bt.machines[0].hp = f.bt.machines[0].maxHp = 1e9;
    const e = f.add(id, 5);
    f.run(20);
    expect(e.s).toBeGreaterThan(9);
    expect(e.s).toBeLessThan(10);
  });

  it('get up once, unless fire or a blast finished them', () => {
    const f = new Fight();
    const id = who('rise');
    const e = f.add(id, 3);
    f.hurt(e, 5000);
    expect([e.alive, e.risen]).toEqual([true, true]);
    f.run(3);
    f.hurt(e, 5000);
    expect(e.alive).toBe(false);
    for (const type of ['fire', 'explosive'] as const) {
      const burned = f.add(id, 3);
      f.hurt(burned, 5000, type);
      expect(burned.alive, type).toBe(false);
    }
  });

  it('lie still and cannot be touched until they are up', () => {
    const id = content.enemies.find((e) => e.abilities.includes('rise') && e.abilities.includes('spit'))!.id;
    const f = new Fight(machine('cannon', 12));
    const e = f.add(id, 11.5);
    f.hurt(e, 5000);
    e.timers.spit = 0;
    const [hp, s] = [e.hp, e.s];
    applyDamage(f.bt, f.rng, e, 5000, 'physical', null, { direct: false, isBurn: true });
    f.run(1);
    expect([e.alive, e.hp, e.s]).toEqual([true, hp, s]);
    expect(f.bt.machines[0].hp).toBe(f.bt.machines[0].maxHp);
    f.run(3);
    expect(e.s).toBeGreaterThan(s);
  });

  it('take what hurts them harder and what does not lighter', () => {
    const f = new Fight();
    for (const d of content.enemies.filter((x) => x.takes).slice(0, 40)) {
      const e = f.add(d.id, 3);
      e.ward = 0;
      for (const [type, v] of Object.entries(d.takes!)) {
        const was = (e.hp = e.maxHp);
        f.hurt(e, 100, type as DamageType);
        const plain = f.add('corpse', 3);
        f.hurt(plain, 100, type as DamageType);
        expect((was - e.hp) / (plain.maxHp - plain.hp), `${d.id} ${type}`).toBeCloseTo(v, 1);
      }
    }
  });

  it('jump over a wall, or blow up at it', () => {
    const f = new Fight(machine('stone_wall', 10));
    const jumper = f.add(who('vault'), 9);
    f.run(4);
    expect(jumper.s).toBeGreaterThan(10);
    const h = new Fight(machine('stone_wall', 10));
    const bomb = h.add(who('bomb'), 9);
    h.run(4);
    expect(bomb.alive).toBe(false);
    expect(h.bt.machines[0].hp).toBeLessThan(h.bt.machines[0].maxHp);
  });

  it('are stopped by the second wall, however close it is and whichever was built first', () => {
    for (const walls of [[10, 10.9], [10.9, 10], [10, 10.5], [10.5, 10]]) {
      const f = new Fight(...walls.map((s, i) => machine('stone_wall', s, i + 1)));
      for (const m of f.bt.machines) m.hp = m.maxHp = 1e9;
      const e = f.add(content.enemies.find((d) => d.abilities.includes('vault') && (d.params?.vaults ?? 1) === 1 && !d.abilities.includes('deathBlast'))!.id, 9);
      f.run(6);
      expect(e.s, walls.join()).toBeGreaterThan(10);
      expect(e.s, walls.join()).toBeLessThan(Math.max(...walls));
      expect(f.bt.machines.map((m) => m.hp < m.maxHp), walls.join()).toEqual(walls.map((s) => s > 10));
    }
  });

  it('blow up walls harder in later years, but not guns', () => {
    const f = new Fight(machine('stone_wall', 10), machine('cannon', 10, 2, 0.8));
    f.bt.plan = { ...f.bt.plan, hpMult: 100 };
    for (const m of f.bt.machines) m.hp = m.maxHp = 1e5;
    const id = who('bomb');
    f.add(id, 9.5);
    f.run(3);
    const [wall, gun] = f.bt.machines.map((m) => 1e5 - m.hp);
    expect(gun).toBeLessThanOrEqual(enemyDef(id).params?.bomb ?? ODD.bomb);
    expect(wall).toBeGreaterThan((enemyDef(id).params?.bomb ?? ODD.bomb) * 5);
  });

  it('lose their heads to an executioner whatever they are made of', () => {
    const id = content.machines.find((m) => m.behavior === 'execute' && !m.params?.all)!.id;
    const thick = content.enemies.find((e) => (e.takes?.physical ?? 1) < 1 && !e.flying && !e.abilities.includes('rise'))!.id;
    for (const how of ['hide', 'cover', 'shell'] as const) {
      const f = new Fight(machine(id, 12));
      const e = f.add(how === 'hide' ? thick : 'corpse', 12);
      e.speed = 0;
      e.hp = 60;
      if (how === 'cover') f.add(who('wardAura'), 12, 1e6).speed = 0;
      if (how === 'shell') e.ward = e.wardMax = 500;
      f.run(0.5);
      f.bt.machines[0].cooldown = 0;
      f.run(0.5);
      expect(e.alive, how).toBe(false);
    }
  });

  it('leave something behind for the others, or for you', () => {
    const f = new Fight();
    const friend = f.add('corpse', 5);
    killEnemy(f.bt, f.rng, f.add(who('rally'), 5), null);
    expect(friend.surgeUntil).toBeGreaterThan(f.bt.t);
    const eater = f.add(who('scavenge'), 5);
    killEnemy(f.bt, f.rng, friend, null);
    expect(eater.maxHp).toBeGreaterThan(1000);
    const gold = f.bt.gold;
    killEnemy(f.bt, f.rng, f.add(who('purse'), 5), null);
    expect(f.bt.gold - gold).toBeGreaterThanOrEqual(enemyDef(who('purse')).params!.purse);
  });

  it('draw every gun to themselves', () => {
    const f = new Fight(machine('gatling', 12));
    f.bt.machines[0].cooldown = 0;
    f.add('orc_raider', 12).speed = 0;
    const loud = f.add(who('taunt'), 11, 1e5);
    loud.speed = 0;
    f.run(2);
    expect(loud.hp).toBeLessThan(loud.maxHp);
  });

  it('draw even the guns with a mind of their own', () => {
    const minds = ['gatling', ...content.machines.filter((m) => m.params?.squeeze || m.behavior === 'beam' || (m.behavior === 'execute' && !m.params?.all) || m.behavior === 'salvo').map((m) => m.id)];
    expect(minds.length).toBeGreaterThan(4);
    for (const id of minds) {
      const f = new Fight(machine(id, 12));
      const quiet = f.add('orc_raider', 12.3, 1e7);
      quiet.speed = 0;
      f.run(0.2);
      f.bt.machines[0].cooldown = 0;
      f.bt.machines[0].beamOn = quiet.id;
      const loud = f.add(who('taunt'), 11.5, 1e5);
      loud.speed = 0;
      const was = quiet.hp;
      f.run(0.4);
      if (quiet.hp === was && loud.hp === loud.maxHp) continue; // out of its reach
      expect(loud.hp, id).toBeLessThan(loud.maxHp);
      if (!machineDef(id).params?.squeeze && !machineDef(id).splash) expect(quiet.hp, id).toBe(was); // what bursts or swings hits its neighbours too
      expect(quiet.s, id).toBe(12.3);
    }
  });
});

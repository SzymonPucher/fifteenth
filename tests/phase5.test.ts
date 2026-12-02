import { describe, expect, it } from 'vitest';
import { advanceToBattle, resolveBattleDay } from '../src/sim/day';
import { createInitialState } from '../src/sim/state';
import { battleSignature, createBattle, hitDamage, runBattleToEnd, spawnEnemy, stepBattle } from '../src/sim/systems/battle';
import { bossFor, eliteChance, generateWave, processionHpScale, summarizeWave } from '../src/sim/waves';
import { bossTrophy, claimSalvage, salvageSystem } from '../src/sim/systems/salvage';
import { MONTH_SEASON } from '../src/data/seasons';
import { BALANCE } from '../src/data/balance';
import type { GameState } from '../src/sim/types';
import { AutoPlayer } from './support/autoplayer';

function battleAt(seed: string, monthIndex: number, month: number) {
  const s = createInitialState(seed);
  s.calendar.monthIndex = monthIndex;
  s.calendar.month = month;
  s.calendar.season = MONTH_SEASON[month];
  s.calendar.day = 15;
  return { s, sim: createBattle(s) };
}

describe('damage types & resistances', () => {
  it('shells crack a Shellback that bolts skid off', () => {
    const { sim } = battleAt('dmg', 4, 9);
    const e = spawnEnemy(sim, 'shellback', 0, 0, false);
    const bolt = hitDamage(e, { damage: 26, damageType: 'pierce', component: 'ballista' });
    const shell = hitDamage(e, { damage: 26, damageType: 'blast', component: 'cannon' });
    expect(shell).toBeGreaterThan(bolt * 2);
  });

  it('seasons change behaviour: winter wights regenerate, mud-caked crawlers wear more armour', () => {
    const w = battleAt('season', 6, 0).sim;
    const wight = spawnEnemy(w, 'wight', 0, 0, false);
    expect(wight.ability?.kind).toBe('regen');
    const a = battleAt('season', 3, 9).sim;
    const s = battleAt('season', 3, 6).sim;
    expect(spawnEnemy(a, 'crawler', 0, 0, false).armor).toBeGreaterThan(spawnEnemy(s, 'crawler', 0, 0, false).armor);
  });
});

describe('bosses', () => {
  it('a season boss walks every month from the fourth; the Antlered One every third', () => {
    expect(bossFor(0, 5)).toBeNull();
    expect(bossFor(2, 7)).toBeNull();
    expect(bossFor(3, 8)).toBe('reeve');
    expect(bossFor(5, 10)).toBe('antlered');
    expect(bossFor(6, 11)).toBe('colossus');
    expect(bossFor(9, 2)).toBe('wyrm');
    expect(bossFor(12, 5)).toBe('broodmother');
    expect(summarizeWave(generateWave('b', 4, 9), 4, 'x').boss).toBe('reeve');
  });

  it('the Brood-Mother births skitterlings; a Thornback bursts when it dies', () => {
    const { sim } = battleAt('brood', 12, 5);
    sim.spawns = [];
    sim.shooters = [];
    spawnEnemy(sim, 'broodmother', 0, 0, false);
    for (let i = 0; i < 200; i++) stepBattle(sim);
    expect(sim.enemies.filter((e) => e.def.id === 'skitter').length).toBeGreaterThanOrEqual(3);
    const t = battleAt('thorn', 6, 6).sim;
    t.spawns = [];
    const th = spawnEnemy(t, 'thornback', 2, 0, false);
    th.hp = 0.5;
    t.shooters = [{ id: 9, name: 'test', x: th.x, y: th.y, z: 0, weapons: [{ damage: 50, rate: 5, range: 6, cooldown: 0, elevation: 0, component: 'crossbow', ammoType: 'none', damageType: 'pierce', splash: 0, minRange: 0, groundOnly: false }], ammo: { ammo: 0, shells: 0 }, ammoGiven: { ammo: 0, shells: 0 }, condition: 100, armor: 0, shots: 0, usesAmmo: true, chill: 1 }];
    stepBattle(t);
    expect(th.alive).toBe(false);
    expect(t.enemies.filter((e) => e.def.id === 'skitter').length).toBe(4);
  });

  it('the Rime Colossus chills nearby machines', () => {
    const { sim } = battleAt('chill', 6, 11);
    sim.spawns = [];
    const col = spawnEnemy(sim, 'colossus', 5, 0, false);
    sim.shooters = [{ id: 9, name: 'test', x: col.x + 1, y: col.y, z: 0, weapons: [], ammo: { ammo: 0, shells: 0 }, ammoGiven: { ammo: 0, shells: 0 }, condition: 100, armor: 0, shots: 0, usesAmmo: true, chill: 1 }];
    stepBattle(sim);
    expect(sim.shooters[0].chill).toBe(0.5);
  });

  it('a slain boss leaves its relic; the Antler Crown raises the hearth', () => {
    const s = createInitialState('relic');
    bossTrophy(s, 'antlered');
    const item = s.salvageInbox.find((i) => i.kind === 'relic')!;
    expect(item.ref).toBe('antler_crown');
    claimSalvage(s, item.id);
    expect(s.relics).toContain('antler_crown');
    expect(s.hearth.max).toBe(BALANCE.start.hearth + 25);
    bossTrophy(s, 'antlered'); // already owned: a hoard of metal instead
    expect(s.salvageInbox.at(-1)!.kind).toBe('materials');
  });
});

describe('long-run scaling', () => {
  it('elites only appear in long runs, and the Procession hardens every month', () => {
    expect(eliteChance(0)).toBe(0);
    expect(eliteChance(BALANCE.scaling.eliteFromMonth + 10)).toBeGreaterThan(eliteChance(BALANCE.scaling.eliteFromMonth));
    expect(generateWave('e', 2, 7).some((sp) => sp.elite)).toBe(false);
    expect(generateWave('e', 20, 7).some((sp) => sp.elite)).toBe(true);
    expect(processionHpScale(20)).toBeGreaterThan(processionHpScale(10));
    expect(processionHpScale(10)).toBeGreaterThan(processionHpScale(0));
  });

  it('a late battle with bosses, abilities and elites still replays identically', () => {
    const run = () => {
      const { sim } = battleAt('late', 14, 6);
      runBattleToEnd(sim);
      return battleSignature(sim);
    };
    expect(run()).toBe(run());
  });
});

describe('salvage', () => {
  it('the scrap focus brings back mostly raw materials', () => {
    const count = (focus: GameState['salvage']['focus']) => {
      const s = createInitialState('focus');
      s.calendar.day = 16;
      s.salvage = { pool: 400, killed: { brute: 10 }, focus };
      s.population.assign.salvage = 12;
      for (let i = 0; i < 6; i++) salvageSystem(s);
      return s.salvageInbox.filter((x) => x.kind === 'materials').length / Math.max(1, s.salvageInbox.length);
    };
    expect(count('scrap')).toBeGreaterThan(count('parts'));
  });
});

describe('a competent player', () => {
  it('holds Hearthfall through its first year, then the Procession outgrows a simple strategy', () => {
    const ap = new AutoPlayer(createInitialState('alpha'));
    const res = ap.play(12);
    expect(res.length).toBe(12);
    expect(ap.s.status).toBe('playing');
    expect(res.some((r) => r.bossKilled)).toBe(true);
  }, 30000);

  it('the first battle can be fought with what the town starts with', () => {
    const s = createInitialState('first');
    advanceToBattle(s);
    resolveBattleDay(s);
    expect(s.status).toBe('playing');
  });
});

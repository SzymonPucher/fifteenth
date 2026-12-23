import { describe, expect, it } from 'vitest';
import { content, enemyDef, eventDef, itemDef } from '../src/core/content';
import { applyEventOption, eventCanFire, eventGold, itemToGive, nextScheduled, optionBlocked, optionEffects, optionOffered, rollEvent } from '../src/core/events';
import { dispatch, newGame, type Game } from '../src/core/game';
import { enemyCost } from '../src/core/waves';
import type { RngState } from '../src/core/rng';

const START = 'drowned_harbor';
const stories = content.events.filter((e) => !e.generic);

/** A rich player in the second year who has made every choice there is. */
function ready(seed = 1): Game {
  const g = newGame(seed, START);
  g.gold = 100_000;
  g.day = 400;
  for (const r of ['common', 'uncommon', 'rare', 'epic'] as const) g.inventory.push({ uid: 9000 + g.inventory.length, defId: content.items.find((i) => i.rarity === r && i.slot !== 'town')!.id });
  for (const e of content.events) for (const o of e.options) g.flags.push(...(o.requires ?? []));
  return g;
}

function bring(g: Game, id: string, facilityId = START): void {
  g.pendingEvent = { defId: id, facilityId };
}

const threat = (g: Game): number => g.nextWaves[START].groups.reduce((a, x) => a + x.count * enemyCost(enemyDef(x.defId)), 0);

describe('the first month', () => {
  it('brings no event that could cost the first wave', () => {
    const g = newGame(1, START);
    g.day = 5;
    expect(eventCanFire(g, eventDef('harbor_pilot'), 'periodic')).toBe(false);
    for (const e of content.events.filter((x) => eventCanFire(g, x, 'periodic'))) {
      for (const fx of e.options.flatMap(optionEffects)) {
        expect(['shopClosed', 'joinWave', 'damageBarricades'], e.id).not.toContain(fx.type);
        if (fx.type === 'nextWaveHp' || fx.type === 'nextWaveSpeed') expect(fx.mult, e.id).toBeLessThanOrEqual(1);
      }
    }
    g.day = 40;
    expect(eventCanFire(g, eventDef('harbor_pilot'), 'periodic')).toBe(true);
  });
});

describe('stories', () => {
  it('there are over a hundred, and dozens follow from an earlier choice', () => {
    expect(stories.length).toBeGreaterThanOrEqual(100);
    expect(stories.filter((e) => e.trigger === 'chain' || e.requiresFlags).length).toBeGreaterThan(50);
  });

  it('every option of every event works and tells what happened', () => {
    for (const e of content.events) {
      e.options.forEach((o, i) => {
        for (let seed = 1; seed <= (o.effects.some((f) => f.type === 'roll') ? 12 : 1); seed++) {
          const g = ready(seed);
          bring(g, e.id);
          const r = applyEventOption(g, i);
          expect(r.ok, `${e.id} / ${o.label}: ${r.error}`).toBe(true);
          expect(g.pendingEvent).toBeNull();
          if (!e.generic) expect(g.outcome!.text.length, `${e.id} / ${o.label}`).toBeGreaterThan(5);
          expect(`${g.outcome!.title} ${g.outcome!.text} ${g.outcome!.lines.map((l) => l.text).join(' ')}`).not.toMatch(/[{}]|undefined|NaN/);
          expect(Number.isFinite(g.gold)).toBe(true);
          for (const s of g.scheduled) expect(s.day).toBeGreaterThan(g.day);
        }
      });
    }
  });

  it('a broke player with nothing in store can always answer', () => {
    const g = newGame(1, START);
    g.gold = 0;
    for (const e of content.events) expect(e.options.some((o) => optionOffered(g, o) && !optionBlocked(g, o)), e.id).toBe(true);
  });

  it('are told once per run, and everyday events are the exception', () => {
    const g = newGame(3, START);
    const seen: string[] = [];
    for (let i = 0; i < 80; i++) {
      g.day = 200 + i * 11;
      rollEvent(g, 'periodic');
      seen.push(g.pendingEvent!.defId);
      applyEventOption(g, eventDef(g.pendingEvent!.defId).options.findIndex((o) => optionOffered(g, o) && !optionBlocked(g, o)));
    }
    const told = seen.filter((id) => !eventDef(id).generic);
    expect(new Set(told).size).toBe(told.length);
    expect(told.length).toBeGreaterThan(50);
  });

  it('happen only where and when they belong', () => {
    const g = newGame(1, START);
    g.day = 200; // July
    expect(eventCanFire(g, eventDef('harbor_street'), 'periodic')).toBe(true);
    expect(eventCanFire(g, eventDef('mine_canary'), 'periodic')).toBe(false);
    expect(eventCanFire(g, eventDef('candle_truce'), 'periodic')).toBe(false);
    expect(eventCanFire(g, eventDef('arrive_spire'), 'expansion', 'obsidian_spire')).toBe(true);
    expect(eventCanFire(g, eventDef('arrive_spire'), 'expansion', 'frostbound_mine')).toBe(false);
  });
});

describe('choices with consequences', () => {
  it('a choice brings up its later event at the same settlement, and says where it comes from', () => {
    const g = newGame(1, START);
    g.day = 40;
    bring(g, 'orc_gate');
    dispatch(g, { type: 'chooseEvent', option: 0 });
    expect(g.scheduled).toHaveLength(1);
    const due = g.scheduled[0];
    // It waits for the next wave to pass first.
    expect(due.day).toBeGreaterThan(46);
    expect(nextScheduled(g)).toBe(false);
    g.day = due.day;
    expect(nextScheduled(g)).toBe(true);
    expect(g.pendingEvent).toEqual({ defId: 'orc_letter', facilityId: START, from: 'An orc with empty hands' });
    expect(g.scheduled).toHaveLength(0);
  });

  it('a different choice leads somewhere else, or nowhere', () => {
    const next = (option: number): string[] => {
      const g = newGame(1, START);
      bring(g, 'orc_gate');
      dispatch(g, { type: 'chooseEvent', option });
      return g.scheduled.map((s) => s.eventId);
    };
    expect(next(1)).toEqual([]);
    expect(next(2)).toEqual(['orc_mark']);
  });

  it('some options exist only for those who earned them', () => {
    const g = newGame(1, START);
    const e = eventDef('calendar_lender');
    const i = e.options.findIndex((o) => o.requires?.includes('clue_notebooks'));
    bring(g, 'calendar_lender');
    expect(dispatch(g, { type: 'chooseEvent', option: i }).ok).toBe(false);
    g.flags.push('clue_notebooks');
    expect(dispatch(g, { type: 'chooseEvent', option: i }).ok).toBe(true);
    expect(g.inventory.some((x) => x.defId === 'REL-calendar_stone')).toBe(true);
  });

  it('every follow-up can be reached from an event that comes up by itself', () => {
    const reached = new Set(content.events.filter((e) => e.trigger !== 'chain').map((e) => e.id));
    for (let grew = true; grew; ) {
      grew = false;
      for (const id of [...reached]) for (const o of eventDef(id).options) for (const fx of optionEffects(o)) if (fx.type === 'schedule' && !reached.has(String(fx.event))) { reached.add(String(fx.event)); grew = true; }
    }
    expect(content.events.filter((e) => !reached.has(e.id)).map((e) => e.id)).toEqual([]);
  });
});

describe('prices and waves', () => {
  it('event gold grows with the run', () => {
    const g = newGame(1, START);
    expect(eventGold(g, 40)).toBe(40);
    g.day = 400;
    expect(eventGold(g, 40)).toBeGreaterThan(60);
  });

  it('takes the least valuable item that will do, never a relic', () => {
    const g = newGame(1, START);
    expect(itemToGive(g, 'uncommon')).toBeUndefined();
    g.inventory.push(...['REL-ledger', content.items.find((i) => i.rarity === 'epic' && i.slot !== 'town')!.id, content.items.find((i) => i.rarity === 'rare')!.id, content.items.find((i) => i.rarity === 'common')!.id].map((defId, i) => ({ uid: 50 + i, defId })));
    expect(itemDef(itemToGive(g, 'uncommon')!.defId).rarity).toBe('rare');
  });

  it('can thin out or swell the coming wave, but never empties it', () => {
    const wave = (enemy: string | undefined, type: string, share: number): Game => {
      const g = newGame(1, START);
      g.day = 200;
      g.nextWaves[START].groups = [{ defId: 'orc_raider', count: 20 }, { defId: 'elf_skirmisher', count: 10 }];
      const option = eventDef('oracle_goat').options[0];
      const saved = option.effects;
      option.effects = [{ type, share, enemy }];
      bring(g, 'oracle_goat');
      applyEventOption(g, 0);
      option.effects = saved;
      return g;
    };
    const before = 20 * enemyCost(enemyDef('orc_raider')) + 10 * enemyCost(enemyDef('elf_skirmisher'));
    const cut = wave('orc_raider', 'cutWave', 0.2);
    expect(threat(cut) / before).toBeCloseTo(0.8, 1);
    expect(cut.nextWaves[START].groups.find((x) => x.defId === 'elf_skirmisher')!.count).toBe(10);
    expect(threat(wave('orc_raider', 'joinWave', 0.2)) / before).toBeCloseTo(1.2, 1);
    expect(wave(undefined, 'cutWave', 5).nextWaves[START].groups.reduce((a, x) => a + x.count, 0)).toBe(1);
  });

  it('most events of a long run are stories', () => {
    let everyday = 0;
    let all = 0;
    for (let seed = 1; seed <= 20; seed++) {
      const g = newGame(seed, START);
      for (let i = 0; i < 45; i++) {
        g.day = 15 + i * 11;
        (g.rng as RngState).s += seed;
        rollEvent(g, 'periodic');
        const e = eventDef(g.pendingEvent!.defId);
        all++;
        if (e.generic) everyday++;
        applyEventOption(g, e.options.findIndex((o) => optionOffered(g, o) && !optionBlocked(g, o)));
      }
    }
    expect(everyday / all).toBeLessThan(0.3);
    expect(everyday / all).toBeGreaterThan(0.1);
  });
});

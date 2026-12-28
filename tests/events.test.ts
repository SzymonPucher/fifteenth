import { describe, expect, it } from 'vitest';
import { content, enemyDef, eventDef, itemDef, machineDef } from '../src/core/content';
import { applyEventOption, eventCanFire, eventGold, itemToGive, nextScheduled, optionBlocked, optionEffects, optionOffered, rollEvent } from '../src/core/events';
import { dispatch, isBlocker, newGame, orderPrice, productionRate, transferCost, transferDays, type Game } from '../src/core/game';
import { processDay } from '../src/core/flow';
import { createBattle } from '../src/core/battle';
import { sumPacts, sumWaveBoons } from '../src/core/battle/setup';
import { enemyCost } from '../src/core/waves';
import type { EventOption, Pact, WaveBoon } from '../src/core/types';
import type { RngState } from '../src/core/rng';

const START = 'drowned_harbor';
const stories = content.events.filter((e) => !e.generic);

/** Count sentences in event text, ignoring ellipses, abbreviations, initials, and decimals. */
function countSentences(raw: string): number {
  let s = raw.replace(/\r/g, '').trim().replace(/\n+/g, ' ');
  if (!s) return 0;
  s = s.replace(/\.{3,}|…/g, '');
  s = s.replace(/(\d)\.(\d)/g, '$1$2');
  s = s.replace(/\b(Mr|Mrs|Ms|Dr|St|Jr|Sr|Prof|Capt|Lt|Sgt|Col|Gen|Rev|No|Ch|vs|etc|e\.g|i\.e|p\.m|a\.m)\./gi, '$1');
  s = s.replace(/\b([A-Z])\.\s+(?=[A-Z])/g, '$1 ');
  s = s.replace(/\b([A-Z])\.([A-Z])\./g, '$1$2');
  const matches = s.match(/[.!?]+(?:["'”’)\]]+)?(?=\s|$)/g);
  return matches ? matches.length : 1;
}

/** A rich player in the second year who has made every choice there is. */
function ready(seed = 1): Game {
  const g = newGame(seed, START);
  g.gold = 100_000;
  g.day = 400;
  for (const r of ['common', 'uncommon', 'rare', 'epic'] as const) {
    g.inventory.push({ uid: 9000 + g.inventory.length, defId: content.items.find((i) => i.rarity === r && i.slot !== 'town')!.id });
  }
  for (const e of content.events) for (const o of e.options) g.flags.push(...(o.requires ?? []));
  return g;
}

function bring(g: Game, id: string, facilityId = START): void {
  g.pendingEvent = { defId: id, facilityId };
}

const threat = (g: Game): number => g.nextWaves[START].groups.reduce((a, x) => a + x.count * enemyCost(enemyDef(x.defId)), 0);

function pickFirstLegalOption(g: Game): number {
  const e = eventDef(g.pendingEvent!.defId);
  return e.options.findIndex((o) => optionOffered(g, o) && !optionBlocked(g, o));
}

function isDoubleEdgedOption(o: EventOption): boolean {
  let pos = false;
  let neg = false;
  for (const fx of optionEffects(o)) {
    const n = (k: string) => (typeof fx[k] === 'number' ? (fx[k] as number) : 0);
    switch (fx.type) {
      case 'gold': case 'extraWaveGold': if (n('amount') > 0) pos = true; if (n('amount') < 0) neg = true; break;
      case 'goldRange': if (n('max') > 0) pos = true; if (n('min') < 0) neg = true; break;
      case 'item': case 'relic': case 'plan': case 'machine': case 'unlock':
      case 'upgradeItem': case 'duplicateItem': case 'finishOrder':
      case 'contractDiscount': case 'itemShopDiscount': case 'speedOrders': case 'cutWave':
        pos = true; break;
      case 'loseItem': case 'shopClosed': case 'joinWave': case 'damageBarricades':
        neg = true; break;
      case 'repairBarricades': case 'repairAllBarricades':
        if (n('frac') > 0) pos = true; if (n('frac') < 0) neg = true; break;
      case 'modifier':
        if (n('value') > 0) pos = true; if (n('value') < 0) neg = true; break;
      case 'nextWaveHp': case 'nextWaveSpeed':
        if (n('mult') < 1) pos = true; if (n('mult') > 1) neg = true; break;
      case 'nextWaveDrops':
        if (n('mult') > 1) pos = true; if (n('mult') < 1) neg = true; break;
      case 'waveBoon':
        for (const [k, v] of Object.entries(fx)) {
          if (k === 'type' || k === 'label') continue;
          if (typeof v === 'number') { if (v > 0) pos = true; if (v < 0) neg = true; }
        }
        break;
      case 'pact': {
        const town = fx.town as Record<string, unknown> | undefined;
        if (town) for (const v of Object.values(town)) if (typeof v === 'number') { if (v > 0) pos = true; if (v < 0) neg = true; }
        break;
      }
    }
  }
  return pos && neg;
}

describe('wave-cycle pacing cap (1-2 events per wave)', () => {
  it('never fires more than 2 events between consecutive waves, and produces both 1 and 2', () => {
    const counts = new Map<number, number>();
    let totalCycles = 0;

    for (let seed = 1; seed <= 25; seed++) {
      const g = newGame(seed, START);
      g.gold = 50_000;
      const buyTargets = content.facilities.filter((f) => f.id !== START).map((f) => f.id);
      let nextBuy = 0;

      for (let cycle = 0; cycle < 10; cycle++) {
        // Occasionally buy a new facility mid-cycle AND schedule a chain event that is already due.
        if (cycle % 3 === 1 && nextBuy < buyTargets.length && g.phase === 'planning') {
          dispatch(g, { type: 'buyContract', facility: buyTargets[nextBuy++] });
          if (g.pendingEvent) applyEventOption(g, pickFirstLegalOption(g));
        }
        if (cycle % 2 === 0) {
          g.scheduled.push({ day: g.day + 1, eventId: 'orc_letter', facilityId: START, from: 'Test' });
        }

        let waveStarted = false;
        let guard = 0;
        while (!waveStarted && guard++ < 45) {
          if (g.pendingEvent) {
            const r = applyEventOption(g, pickFirstLegalOption(g));
            expect(r.ok).toBe(true);
            continue;
          }
          waveStarted = processDay(g);
        }
        expect(waveStarted, `seed=${seed} cycle=${cycle} never hit wave`).toBe(true);
        expect(g.eventsThisCycle, `seed=${seed} cycle=${cycle} exceeded cap`).toBeLessThanOrEqual(2);
        expect(g.eventsThisCycle).toBeGreaterThanOrEqual(0);
        counts.set(g.eventsThisCycle, (counts.get(g.eventsThisCycle) ?? 0) + 1);
        totalCycles++;

        // Force-resolve the wave cleanly so the next cycle begins fresh.
        if (g.pendingEvent) applyEventOption(g, pickFirstLegalOption(g));
        // Clear any pending battle directly by marking enemies dead and ticking once.
        for (const bt of Object.values(g.battles)) {
          bt.spawns = [];
          for (const e of bt.enemies) { e.alive = false; e.hp = 0; }
        }
        dispatch(g, { type: 'finishBattle' });
        expect(g.eventsThisCycle).toBe(0);
        expect([1, 2]).toContain(g.cycleEventCap);
      }
    }

    expect(counts.get(1) ?? 0).toBeGreaterThan(20);
    expect(counts.get(2) ?? 0).toBeGreaterThan(20);
    const oneOrTwo = ((counts.get(1) ?? 0) + (counts.get(2) ?? 0)) / totalCycles;
    expect(oneOrTwo).toBeGreaterThan(0.95);
    expect([...counts.keys()].every((k) => k >= 0 && k <= 2)).toBe(true);
  });

  it('keeps due scheduled events queued if the cycle cap is already reached', () => {
    const g = newGame(1, START);
    g.day = 40;
    g.cycleEventCap = 1;
    g.eventsThisCycle = 1;
    g.scheduled.push({ day: 39, eventId: 'orc_letter', facilityId: START, from: 'An orc with empty hands' });
    expect(nextScheduled(g)).toBe(false);
    expect(g.pendingEvent).toBeNull();
    expect(g.scheduled).toHaveLength(1);
    g.eventsThisCycle = 0;
    expect(nextScheduled(g)).toBe(true);
    expect(g.pendingEvent?.defId).toBe('orc_letter');
    expect(g.scheduled).toHaveLength(0);
  });
});

describe('the first month', () => {
  it('brings no event that could cost the first wave (including negative boons, pacts, pledges)', () => {
    const g = newGame(1, START);
    g.day = 5;
    expect(eventCanFire(g, eventDef('orc_gate'), 'periodic')).toBe(false);
    const month0 = content.events.filter((x) => eventCanFire(g, x, 'periodic'));
    expect(month0.length).toBeGreaterThanOrEqual(10);
    for (const e of month0) {
      for (const fx of e.options.flatMap(optionEffects)) {
        expect(['shopClosed', 'joinWave', 'damageBarricades', 'loseItem', 'swapEnemy'], e.id).not.toContain(fx.type);
        if (fx.type === 'nextWaveHp' || fx.type === 'nextWaveSpeed') expect(Number(fx.mult), e.id).toBeLessThanOrEqual(1);
        if (fx.type === 'nextWaveDrops') expect(Number(fx.mult), e.id).toBeGreaterThanOrEqual(1);
        if (fx.type === 'gold' || fx.type === 'extraWaveGold') expect(Number(fx.amount), e.id).toBeGreaterThanOrEqual(0);
        if (fx.type === 'repairAllBarricades') expect(Number(fx.frac), e.id).toBeGreaterThanOrEqual(0);
        if (fx.type === 'waveBoon') {
          for (const [k, v] of Object.entries(fx)) {
            if (k === 'type' || k === 'label') continue;
            expect(Number(v), `${e.id}.waveBoon.${k}`).toBeGreaterThanOrEqual(0);
          }
        }
        if (fx.type === 'pact') {
          const town = (fx.town ?? {}) as Record<string, unknown>;
          for (const [k, v] of Object.entries(town)) {
            expect(Number(v), `${e.id}.pact.town.${k}`).toBeGreaterThanOrEqual(0);
          }
        }
      }
    }
    g.day = 40;
    expect(eventCanFire(g, eventDef('orc_gate'), 'periodic')).toBe(true);
  });
});

describe('new mechanical effects', () => {
  const sampleEvent = () => content.events[0];
  function runCustomEffects(g: Game, effects: EventOption['effects'], facilityId = START) {
    const ev = sampleEvent();
    const opt = ev.options[0];
    const saved = opt.effects;
    opt.effects = effects;
    bring(g, ev.id, facilityId);
    const r = applyEventOption(g, 0);
    opt.effects = saved;
    expect(r.ok).toBe(true);
  }

  it('waveBoon mutates g.waveBoons and applies to battle stats, then clears when wave starts', () => {
    const g = newGame(1, START);
    g.day = 20;
    const def = content.machines.find((m) => m.id === 'cannon')!;
    g.facilities[START].machines.push({ uid: 777, defId: def.id, items: {}, hp: def.hp, pos: { x: 4, y: 4 }, kills: 0, wavesFought: 0 });
    const boon: WaveBoon = {
      label: 'Test Surge',
      critChance: 0.15,
      critMult: 0.5,
      fireRate: 0.2,
      range: 0.1,
      armorStrip: 0.25,
      extraDrops: 0.4,
      extraPlans: 0.5,
      reviveBlockers: 2,
      storm: 2,
    };
    runCustomEffects(g, [{ type: 'waveBoon', ...boon }]);
    expect(g.waveBoons).toHaveLength(1);
    const summed = sumWaveBoons(g.waveBoons);
    expect(summed.fireRate).toBeCloseTo(0.2);

    const baseBt = createBattle(g.rng, START, g.day, g.nextWaves[START], g.facilities[START].machines, { recordFx: false, site: g.facilities[START], planMult: 1 });
    const boonBt = createBattle(g.rng, START, g.day, g.nextWaves[START], g.facilities[START].machines, { recordFx: false, site: g.facilities[START], planMult: 1, waveBoons: g.waveBoons });
    expect(boonBt.machines[0].st.fireRate).toBeGreaterThan(baseBt.machines[0].st.fireRate);
    expect(boonBt.machines[0].st.range).toBeGreaterThan(baseBt.machines[0].st.range);
    expect(boonBt.machines[0].st.crit).toBeCloseTo(baseBt.machines[0].st.crit + 0.15);
    expect(boonBt.machines[0].st.critMult).toBeCloseTo(baseBt.machines[0].st.critMult + 0.5);
    expect(boonBt.dropMult).toBeCloseTo(baseBt.dropMult + 0.4);
    expect(boonBt.planMult).toBeCloseTo(baseBt.planMult * 1.5);
    expect(boonBt.blockerRevives).toBe(2);
    expect(boonBt.nextStorm).toBeLessThan(Infinity);

    // Clearing when wave starts via processDay on the 15th
    g.day = 15;
    expect(processDay(g)).toBe(true);
    expect(g.waveBoons).toHaveLength(0);
    expect(g.battles[START].waveBoons).toHaveLength(1);
  });

  it('pact persists permanently across waves, replaces matching id, and handles double-edged stats', () => {
    const g = newGame(1, START);
    const def = content.machines.find((m) => m.id === 'cannon')!;
    g.facilities[START].machines.push({ uid: 778, defId: def.id, items: {}, hp: def.hp, pos: { x: 4, y: 4 }, kills: 0, wavesFought: 0 });
    const pact: Pact = { id: 'test_pact', label: 'Iron Oath', desc: '+15% damage, -10% range', town: { damage: 0.15, range: -0.1, income: 20 } };
    runCustomEffects(g, [{ type: 'pact', ...pact }]);
    expect(g.pacts).toHaveLength(1);
    runCustomEffects(g, [{ type: 'pact', ...pact, desc: 'Updated', town: { damage: 0.25, range: -0.05, income: 30 } }]);
    expect(g.pacts).toHaveLength(1);
    expect(sumPacts(g.pacts).damage).toBeCloseTo(0.25);

    const baseBt = createBattle(g.rng, START, g.day, g.nextWaves[START], g.facilities[START].machines, { recordFx: false, site: g.facilities[START] });
    const pactBt = createBattle(g.rng, START, g.day, g.nextWaves[START], g.facilities[START].machines, { recordFx: false, site: g.facilities[START], pacts: g.pacts });
    expect(pactBt.machines[0].st.damage).toBeGreaterThan(baseBt.machines[0].st.damage);
    expect(pactBt.machines[0].st.range).toBeLessThan(baseBt.machines[0].st.range);

    // Persists across wave start and resolution
    g.day = 15;
    processDay(g);
    expect(g.pacts).toHaveLength(1);
    for (const bt of Object.values(g.battles)) { bt.spawns = []; bt.enemies = []; }
    dispatch(g, { type: 'finishBattle' });
    expect(g.pacts).toHaveLength(1);
  });

  it('upgradeItem and duplicateItem mutate inventory properly and handle empty inventory', () => {
    const g = newGame(1, START);
    runCustomEffects(g, [{ type: 'duplicateItem' }]);
    expect(g.inventory).toHaveLength(1);
    expect(itemDef(g.inventory[0].defId).rarity).toBe('uncommon');

    const firstId = g.inventory[0].defId;
    runCustomEffects(g, [{ type: 'duplicateItem' }]);
    expect(g.inventory).toHaveLength(2);
    expect(g.inventory[1].defId).toBe(firstId);

    g.inventory = [{ uid: 100, defId: content.items.find((i) => i.rarity === 'common' && i.slot !== 'town')!.id }];
    runCustomEffects(g, [{ type: 'upgradeItem' }]);
    expect(itemDef(g.inventory[0].defId).rarity).toBe('uncommon');
  });

  it('finishOrder completes head order immediately and falls back to gold when queue is empty', () => {
    const g = newGame(1, START);
    const beforeGold = g.gold;
    runCustomEffects(g, [{ type: 'finishOrder' }]);
    expect(g.gold).toBeGreaterThan(beforeGold);

    const wall = machineDef('wall');
    g.shops[0].queue.push({ uid: 555, defId: wall.id, facilityId: START, paid: wall.cost });
    const beforeMachines = g.facilities[START].machines.length;
    runCustomEffects(g, [{ type: 'finishOrder' }]);
    expect(g.shops[0].queue).toHaveLength(0);
    expect(g.facilities[START].machines.length).toBe(beforeMachines + 1);
  });

  it('swapEnemy replaces non-boss groups without touching bosses', () => {
    const g = newGame(1, START);
    g.nextWaves[START].groups = [
      { defId: 'orc_raider', count: 5 },
      { defId: 'elf_skirmisher', count: 3 },
    ];
    runCustomEffects(g, [{ type: 'swapEnemy', from: 'orc_raider', to: 'sporecap_mite', count: 1 }]);
    expect(g.nextWaves[START].groups[0].defId).toBe('sporecap_mite');
    expect(g.nextWaves[START].groups[1].defId).toBe('elf_skirmisher');
  });

  it('repairAllBarricades repairs blockers across all owned facilities', () => {
    const g = newGame(1, START);
    const other = content.facilities.find((f) => f.id !== START)!;
    g.facilities[other.id].owned = true;
    g.facilities[other.id].alive = true;
    const wall = machineDef('wall');
    expect(isBlocker(wall)).toBe(true);
    g.facilities[START].machines.push({ uid: 1, defId: wall.id, items: {}, hp: 10, pos: { x: 2, y: 2 }, kills: 0, wavesFought: 0 });
    g.facilities[other.id].machines.push({ uid: 2, defId: wall.id, items: {}, hp: 10, pos: { x: 2, y: 2 }, kills: 0, wavesFought: 0 });
    runCustomEffects(g, [{ type: 'repairAllBarricades', frac: 0.5 }]);
    expect(g.facilities[START].machines[0].hp).toBeGreaterThan(10);
    expect(g.facilities[other.id].machines[0].hp).toBeGreaterThan(10);
  });

  it('extraWaveGold pays out scaled gold when the next wave holds and then resets', () => {
    const g = newGame(1, START);
    const goldBefore = g.gold;
    runCustomEffects(g, [{ type: 'extraWaveGold', amount: 100 }]);
    expect(g.extraWaveGoldNext).toBe(100);
    g.day = 15;
    processDay(g);
    for (const bt of Object.values(g.battles)) { bt.spawns = []; bt.enemies = []; }
    dispatch(g, { type: 'finishBattle' });
    expect(g.extraWaveGoldNext).toBe(0);
    expect(g.gold).toBeGreaterThanOrEqual(goldBefore + 100);
  });

  it('economic pact fields (discount, freeTransfer, noSeason) apply in economy calculations', () => {
    const g = newGame(1, START);
    const other = content.facilities.find((f) => f.id !== START)!;
    g.facilities[other.id].owned = true;
    g.facilities[other.id].alive = true;
    const basePrice = orderPrice(g, 'gatling', START);
    const m = { uid: 1, defId: 'gatling', items: {}, hp: 100, pos: null, kills: 0, wavesFought: 0 };
    expect(transferCost(m, g.facilities[START], g.facilities[other.id], g.pacts)).toBeGreaterThan(0);
    expect(transferDays(g.facilities[START], g.facilities[other.id], g.pacts)).toBeGreaterThan(1);

    // Negative discount raises order price (e.g. Debtor's Ink)
    runCustomEffects(g, [{ type: 'pact', id: 'debt', label: 'Debt', desc: 'Costlier', town: { discount: -0.2 } }]);
    expect(orderPrice(g, 'gatling', START)).toBeGreaterThan(basePrice);

    // Positive discount lowers order price
    runCustomEffects(g, [{ type: 'pact', id: 'debt', label: 'Credit', desc: 'Cheaper', town: { discount: 0.2 } }]);
    expect(orderPrice(g, 'gatling', START)).toBeLessThan(basePrice);

    // freeTransfer makes transfers free and 1 day
    runCustomEffects(g, [{ type: 'pact', id: 'roads', label: 'Free Roads', desc: 'Free', town: { freeTransfer: 1 } }]);
    expect(transferCost(m, g.facilities[START], g.facilities[other.id], g.pacts)).toBe(0);
    expect(transferDays(g.facilities[START], g.facilities[other.id], g.pacts)).toBe(1);

    // noSeason shields productionRate from spring buildTime slowdown
    g.day = 95; // April (spring: buildTime +0.25)
    const rateBefore = productionRate(g, START);
    runCustomEffects(g, [{ type: 'pact', id: 'shelter', label: 'Sheltered', desc: 'No season', town: { noSeason: 1 } }]);
    expect(productionRate(g, START)).toBeGreaterThan(rateBefore);
  });

  it('schedule deduplicates queued/seen chain events and nextScheduled skips already-seen ones', () => {
    const g = newGame(1, START);
    g.day = 40;
    runCustomEffects(g, [
      { type: 'schedule', event: 'orc_letter', days: 5 },
      { type: 'schedule', event: 'orc_letter', days: 8 },
    ]);
    expect(g.scheduled.filter((s) => s.eventId === 'orc_letter')).toHaveLength(1);
    g.flags.push('seen:orc_letter');
    g.day = 50;
    expect(nextScheduled(g)).toBe(false);
    expect(g.pendingEvent).toBeNull();
  });
});

describe('stories, length, variety, and narrative cohesion', () => {
  it('has over 150 stories, >=90% <=3 sentences, and proper long:true flags', () => {
    expect(stories.length).toBeGreaterThanOrEqual(150);
    const le3 = content.events.filter((e) => countSentences(e.text) <= 3);
    expect(le3.length / content.events.length).toBeGreaterThanOrEqual(0.9);
    for (const e of content.events) {
      const n = countSentences(e.text);
      if (n > 3) expect(e.long, `${e.id} has ${n} sentences without long:true`).toBe(true);
    }
  });

  it('heavily uses new mechanical effects and double-edged trade-offs', () => {
    const newFx = new Set(['waveBoon', 'pact', 'upgradeItem', 'duplicateItem', 'finishOrder', 'swapEnemy', 'repairAllBarricades', 'extraWaveGold']);
    const withNew = content.events.filter((e) => e.options.some((o) => optionEffects(o).some((fx) => newFx.has(fx.type))));
    const doubleEdged = content.events.filter((e) => e.options.some(isDoubleEdgedOption));
    expect(withNew.length / content.events.length).toBeGreaterThan(0.75);
    expect(doubleEdged.length / content.events.length).toBeGreaterThan(0.35);
  });

  it('has 6 multi-chapter arcs and real cross-arc flag links', () => {
    const arcEvents = content.events.filter((e) => e.arc);
    const arcs = new Set(arcEvents.map((e) => e.arc!));
    expect(arcs.size).toBe(6);
    const flagArcs = new Map<string, Set<string>>();
    for (const e of arcEvents) {
      for (const o of e.options) {
        for (const fx of optionEffects(o)) {
          if (fx.type === 'flag') {
            const fl = String(fx.flag);
            if (!flagArcs.has(fl)) flagArcs.set(fl, new Set());
            flagArcs.get(fl)!.add(e.arc!);
          }
        }
      }
    }
    let crossLinks = 0;
    for (const e of arcEvents) {
      const reqs = [...(e.requiresFlags ?? []), ...e.options.flatMap((o) => o.requires ?? [])];
      for (const fl of reqs) {
        if ([...(flagArcs.get(fl) ?? [])].some((a) => a !== e.arc)) crossLinks++;
      }
    }
    expect(crossLinks).toBeGreaterThanOrEqual(10);
  });

  it('never fires chapter >= 2 periodic events without requiresFlags, and honors refusal flags', () => {
    for (const e of content.events) {
      if (e.arc && (e.chapter ?? 0) >= 2 && e.trigger !== 'chain') {
        expect(e.requiresFlags?.length ?? 0, `${e.id} (Ch.${e.chapter}) can fire before Ch.1`).toBeGreaterThan(0);
      }
    }
    const used = new Set(content.events.flatMap((e) => [...(e.requiresFlags ?? []), ...e.options.flatMap((o) => o.requires ?? [])]));
    for (const fl of ['machine_wiped', 'door_sealed', 'angler_rival', 'rules_broken', 'fence_war', 'lesser_evil', 'contract_sealed']) {
      expect(used.has(fl), `refusal flag "${fl}" should be checked by at least one event`).toBe(true);
    }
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

  it('every follow-up can be reached from an event that comes up by itself', () => {
    const reached = new Set(content.events.filter((e) => e.trigger !== 'chain').map((e) => e.id));
    for (let grew = true; grew; ) {
      grew = false;
      for (const id of [...reached]) {
        for (const o of eventDef(id).options) {
          for (const fx of optionEffects(o)) {
            if (fx.type === 'schedule' && !reached.has(String(fx.event))) {
              reached.add(String(fx.event));
              grew = true;
            }
          }
        }
      }
    }
    expect(content.events.filter((e) => !reached.has(e.id)).map((e) => e.id)).toEqual([]);
  });

  it('stories are told once per run, and most events of a long run are stories', () => {
    let everyday = 0;
    let all = 0;
    const seenStories = new Set<string>();
    for (let seed = 1; seed <= 15; seed++) {
      const g = newGame(seed, START);
      const runStories: string[] = [];
      for (let i = 0; i < 45; i++) {
        g.day = 200 + i * 11;
        g.eventsThisCycle = 0;
        (g.rng as RngState).s += seed;
        rollEvent(g, 'periodic');
        const e = eventDef(g.pendingEvent!.defId);
        all++;
        if (e.generic) everyday++;
        else { runStories.push(e.id); seenStories.add(e.id); }
        applyEventOption(g, pickFirstLegalOption(g));
      }
      expect(new Set(runStories).size).toBe(runStories.length);
    }
    expect(seenStories.size).toBeGreaterThan(50);
    expect(everyday / all).toBeLessThan(0.35);
    expect(everyday / all).toBeGreaterThan(0.1);
  });
});

describe('choices with consequences and scaling', () => {
  it('a choice brings up its later event at the same settlement, and says where it comes from', () => {
    const g = newGame(1, START);
    g.day = 40;
    bring(g, 'orc_gate');
    dispatch(g, { type: 'chooseEvent', option: 0 });
    expect(g.scheduled).toHaveLength(1);
    const due = g.scheduled[0];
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
    const i = e.options.findIndex((o) => o.requires?.includes('clerk_ally'));
    bring(g, 'calendar_lender');
    expect(dispatch(g, { type: 'chooseEvent', option: i }).ok).toBe(false);
    g.flags.push('clerk_ally');
    expect(dispatch(g, { type: 'chooseEvent', option: i }).ok).toBe(true);
    expect(g.inventory.some((x) => x.defId === 'REL-calendar_stone')).toBe(true);
  });

  it('event gold grows with the run and itemToGive never takes a relic', () => {
    const g = newGame(1, START);
    expect(eventGold(g, 40)).toBe(40);
    g.day = 400;
    expect(eventGold(g, 40)).toBeGreaterThan(60);

    expect(itemToGive(g, 'uncommon')).toBeUndefined();
    g.inventory.push(...[
      'REL-ledger',
      content.items.find((i) => i.rarity === 'epic' && i.slot !== 'town')!.id,
      content.items.find((i) => i.rarity === 'rare')!.id,
      content.items.find((i) => i.rarity === 'common')!.id,
    ].map((defId, i) => ({ uid: 50 + i, defId })));
    expect(itemDef(itemToGive(g, 'uncommon')!.defId).rarity).toBe('rare');
  });

  it('can thin out or swell the coming wave, but never empties it', () => {
    const wave = (enemy: string | undefined, type: string, share: number): Game => {
      const g = newGame(1, START);
      g.day = 200;
      g.nextWaves[START].groups = [{ defId: 'orc_raider', count: 20 }, { defId: 'elf_skirmisher', count: 10 }];
      const option = eventDef('witcher_notice_board').options[0];
      const saved = option.effects;
      option.effects = [{ type, share, enemy }];
      bring(g, 'witcher_notice_board');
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
});

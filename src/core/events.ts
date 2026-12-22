// Random events: periodic, on expansion, and chained follow-ups from earlier choices.
import { dateOf, monthIndex } from './calendar';
import { content, eventDef, facilityDef, itemDef, machineDef } from './content';
import { rand, weightedPick } from './rng';
import type { EventDef, EventEffect, Rarity } from './types';
import type { Game, Result } from './game';
import { log, ownedFacilities, uid } from './game';
import { itemsByRarity, randomRelic } from './battle';
import { findPlan, learnPlan } from './plans';

export function eventCanFire(g: Game, e: EventDef, trigger: EventDef['trigger']): boolean {
  if (e.trigger !== trigger) return false;
  const m = monthIndex(dateOf(g.day));
  if (e.minMonth !== undefined && m < e.minMonth) return false;
  if (e.requiresFlags?.some((f) => !g.flags.includes(f))) return false;
  if (e.forbidsFlags?.some((f) => g.flags.includes(f))) return false;
  if (e.once && g.flags.includes(`seen:${e.id}`)) return false;
  return true;
}

export function rollEvent(g: Game, trigger: 'periodic' | 'expansion', facilityId?: string): void {
  const pool = content.events.filter((e) => eventCanFire(g, e, trigger));
  if (pool.length === 0) return;
  const e = weightedPick(g.rng, pool, (x) => x.weight);
  const fac = facilityId ?? pickFacility(g);
  g.pendingEvent = { defId: e.id, facilityId: fac };
  g.stats.eventsSeen++;
  g.stats.eventCounts[e.id] = (g.stats.eventCounts[e.id] ?? 0) + 1;
}

function pickFacility(g: Game): string | undefined {
  const own = ownedFacilities(g);
  if (own.length === 0) return undefined;
  return own[Math.floor(rand(g.rng) * own.length)].id;
}

/** Text with {facility} filled in. */
export function eventText(g: Game, s: string): string {
  const fid = g.pendingEvent?.facilityId;
  return s.replace(/\{facility\}/g, fid ? facilityDef(fid).name : 'your facility');
}

export function applyEventOption(g: Game, option: number): Result {
  const pe = g.pendingEvent!;
  const e = eventDef(pe.defId);
  const opt = e.options[option];
  if (!opt) return { ok: false, error: 'No such option' };
  if (opt.requiresGold && g.gold < opt.requiresGold) return { ok: false, error: 'Not enough gold' };
  g.flags.push(`seen:${e.id}`);
  for (const fx of opt.effects) applyEffect(g, fx, pe.facilityId);
  g.pendingEvent = null;
  return { ok: true };
}

function randomItem(g: Game, rarity: Rarity): string {
  const pool = itemsByRarity(rarity);
  return pool[Math.floor(rand(g.rng) * pool.length)].id;
}

function applyEffect(g: Game, fx: EventEffect, facilityId: string | undefined): void {
  const num = (k: string, d = 0) => (typeof fx[k] === 'number' ? (fx[k] as number) : d);
  const str = (k: string) => (typeof fx[k] === 'string' ? (fx[k] as string) : '');
  switch (fx.type) {
    case 'gold': {
      const v = num('amount');
      g.gold = Math.max(0, g.gold + v);
      if (v > 0) g.stats.goldEarned += v;
      log(g, v >= 0 ? `+${v} gold.` : `${v} gold.`, v >= 0 ? 'good' : 'bad');
      break;
    }
    case 'goldRange': {
      const v = Math.round(num('min') + rand(g.rng) * (num('max') - num('min')));
      g.gold = Math.max(0, g.gold + v);
      log(g, v >= 0 ? `+${v} gold.` : `${v} gold.`, v >= 0 ? 'good' : 'bad');
      break;
    }
    case 'item': {
      const count = num('count', 1);
      for (let i = 0; i < count; i++) {
        const id = randomItem(g, str('rarity') as Rarity);
        g.inventory.push({ uid: uid(g), defId: id });
        log(g, `Received an item: ${content.items.find((x) => x.id === id)!.name}.`, 'good');
      }
      break;
    }
    case 'loseItem': {
      if (g.inventory.length) {
        const i = Math.floor(rand(g.rng) * g.inventory.length);
        const it = g.inventory.splice(i, 1)[0];
        log(g, `Lost ${content.items.find((x) => x.id === it.defId)!.name}.`, 'bad');
      }
      break;
    }
    case 'shopClosed': {
      if (g.shops.length) {
        const shop = g.shops[Math.floor(rand(g.rng) * g.shops.length)];
        shop.closedUntil = Math.max(shop.closedUntil, g.day + num('days', 2));
        log(g, `${shop.name} is shut for ${num('days', 2)} days. Its orders are delayed.`, 'bad');
      }
      break;
    }
    case 'modifier': {
      g.modifiers.push({ id: `m${uid(g)}`, kind: str('kind'), value: num('value'), untilDay: g.day + num('days', 30) });
      break;
    }
    case 'nextWaveDrops':
      g.dropMultNext *= num('mult', 1);
      break;
    case 'nextWaveHp':
      g.enemyHpNext *= num('mult', 1);
      break;
    case 'contractDiscount':
      g.contractDiscount = Math.max(g.contractDiscount, num('value'));
      break;
    case 'itemShopDiscount':
      g.itemShopDiscount = Math.max(g.itemShopDiscount, num('value'));
      break;
    case 'flag':
      if (!g.flags.includes(str('flag'))) g.flags.push(str('flag'));
      break;
    case 'unflag':
      g.flags = g.flags.filter((f) => f !== str('flag'));
      break;
    case 'schedule':
      g.scheduled.push({ day: g.day + num('days', 10), eventId: str('event') });
      break;
    case 'machine': {
      const fid = facilityId && g.facilities[facilityId]?.alive ? facilityId : ownedFacilities(g)[0]?.id;
      if (!fid) break;
      const d = machineDef(str('machine'));
      g.facilities[fid].machines.push({ uid: uid(g), defId: d.id, items: {}, hp: d.hp, pos: null, kills: 0, wavesFought: 0 });
      log(g, `A ${d.name} waits in the depot at ${facilityDef(fid).name}.`, 'good');
      break;
    }
    case 'plan':
      // A plan someone brings along. With none left to find, its worth in gold.
      for (let i = 0; i < num('count', 1); i++) if (!findPlan(g)) { g.gold += 80; log(g, 'The plans were for something you already build. You sold them on for 80 gold.', 'info'); }
      break;
    case 'relic': {
      const id = randomRelic(g.rng);
      g.inventory.push({ uid: uid(g), defId: id });
      g.stats.relicsFound.push(id);
      log(g, `A relic for a settlement: ${itemDef(id).name}.`, 'good');
      break;
    }
    case 'unlock': {
      learnPlan(g, str('machine'));
      log(g, `${machineDef(str('machine')).name} can now be ordered.`, 'good');
      break;
    }
    case 'damageBarricades': {
      const fid = facilityId;
      if (!fid) break;
      for (const m of g.facilities[fid]?.machines ?? []) {
        const d = machineDef(m.defId);
        if (d.behavior === 'barricade' || d.behavior === 'decoy') m.hp = Math.max(1, Math.round(m.hp * (1 - num('frac', 0.25))));
      }
      log(g, `Barricades at ${facilityDef(fid).name} were damaged.`, 'bad');
      break;
    }
    case 'repairBarricades': {
      const fid = facilityId;
      if (!fid) break;
      for (const m of g.facilities[fid]?.machines ?? []) {
        const d = machineDef(m.defId);
        if (d.behavior === 'barricade' || d.behavior === 'decoy') m.hp = Math.min(d.hp, Math.round(m.hp + d.hp * num('frac', 0.3)));
      }
      log(g, `Barricades at ${facilityDef(fid).name} were patched.`, 'good');
      break;
    }
    case 'speedOrders': {
      for (const s of g.shops) if (s.queue.length) s.progress += num('days', 1);
      log(g, `Every shop jumps ahead ${num('days', 1)} day(s).`, 'good');
      break;
    }
    case 'log':
      log(g, str('text'), 'info');
      break;
  }
}

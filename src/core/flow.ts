// The calendar loop: months, days, events, the waves on the 15th and what a wave leaves behind.
import { L, count } from '../i18n';
import { dateOf, dayIndexOf, formatDate, monthIndex, nextWaveDay, WAVE_DAY } from './calendar';
import { balance, facilityDef, itemDef, machineDef } from './content';
import { createBattle, itemsByRarity, randomRelic, stepBattle, type Battle, type BMachine } from './battle';
import { sumPacts } from './battle/setup';
import { deliver, runProduction } from './economy';
import { canFireEvent, nextScheduled, rollEvent } from './events';
import { rand, weightedPick } from './rng';
import { checkPlacement } from './placement';
import { findPlan, openPlans } from './plans';
import { isBlocker, log, ownedFacilities, rollCycleEventCap, uid, type Game } from './state';
import { machineStats, sumItemStats } from './stats';
import { townBonus } from './town';
import type { FacilityState, Machine, Rarity, WaveReport } from './types';
import { pickTarget, planWave, townWave } from './waves';

/** How often each rarity shows up in the monthly item market. */
const MARKET_RARITY_WEIGHTS: Record<Rarity, number> = { common: 38, uncommon: 34, rare: 19, epic: 7, legendary: 2 };

function rollItemShop(g: Game): void {
  const b = balance();
  const mi = monthIndex(dateOf(g.day));
  if (g.itemShop.month === mi) return;
  const weights = MARKET_RARITY_WEIGHTS;
  const offer: string[] = [];
  const used = new Set<string>();
  let guard = 0;
  while (offer.length < b.itemShopSize && guard++ < 500) {
    const r = weightedPick(g.rng, Object.keys(weights) as Rarity[], (k) => weights[k]);
    const pool = itemsByRarity(r);
    const it = pool[Math.floor(rand(g.rng) * pool.length)];
    if (used.has(it.id)) continue;
    used.add(it.id);
    offer.push(it.id);
  }
  // Once in a while a relic finds its way to the market.
  if (b.relicShopChance > 0 && rand(g.rng) < b.relicShopChance) offer[offer.length - 1] = randomRelic(g.rng);
  // Show the offer cheapest first, grouped by rarity.
  offer.sort((a, c) => itemDef(a).baseValue - itemDef(c).baseValue);
  g.itemShop = { month: mi, offer };
  g.itemShopDiscount = 0;
}

export function startMonth(g: Game): void {
  rollItemShop(g);
  const date = dateOf(g.day);
  const waveDay = dayIndexOf({ ...date, day: WAVE_DAY });
  if (ownedFacilities(g).some((fs) => g.nextWaves[fs.id]?.month !== monthIndex(date))) planWaves(g, waveDay);
}

/** Plan the next wave of every town. With several of them the enemy picks one for its main force and only raids the rest. */
function planWaves(g: Game, day: number): void {
  const towns = ownedFacilities(g);
  // New towns are not worth the march yet: their first waves are the small ones they always were.
  const known = towns.filter((fs) => townWave(day, fs.contractDay) >= balance().firstMarch).map((fs) => fs.id);
  g.target = pickTarget(g.rng, known, g.target);
  if (g.target) log(g, L(`The scouts are back: the main force marches on ${facilityDef(g.target).name} next.`, `Zwiadowcy wrócili: następny cel głównych sił to ${facilityDef(g.target).name}.`), 'bad');
  for (const fs of towns) {
    const force = g.target && known.includes(fs.id) ? (fs.id === g.target ? 'main' : 'raid') : undefined;
    g.nextWaves[fs.id] = planWave(g.rng, fs.id, day, fs.contractDay, force);
  }
}

/** A machine that comes back to a town takes the place it had there, if that is still free. */
function backToSpot(g: Game, fs: FacilityState, m: Machine): void {
  const spot = m.spots?.[fs.id];
  if (!spot) return;
  const c = checkPlacement(fs, m, spot.x, spot.y, g.day);
  if (!c.ok) return;
  m.pos = { x: c.x, y: c.y };
  m.pathS = c.pathS;
}

/** Process the current day. Returns true if a wave started. */
export function processDay(g: Game): boolean {
  runProduction(g);
  // Transits
  for (const tr of g.transits.slice()) {
    if (tr.arriveDay <= g.day) {
      g.transits.splice(g.transits.indexOf(tr), 1);
      const fs = g.facilities[tr.to];
      if (fs && fs.owned && fs.alive) {
        fs.machines.push(tr.machine);
        backToSpot(g, fs, tr.machine);
        log(g, L(`${machineDef(tr.machine.defId).name} arrived at ${facilityDef(tr.to).name}${tr.machine.pos ? ' and took its old place' : ''}.`, `Transport: ${machineDef(tr.machine.defId).name} → ${facilityDef(tr.to).name}${tr.machine.pos ? ' (na dawnym miejscu)' : ''}.`), 'good');
      } else {
        for (const it of Object.values(tr.machine.items)) if (it) g.inventory.push(it);
        log(g, L('A transfer had nowhere to go. Its items were returned.', 'Transport nie miał dokąd trafić. Przedmioty wróciły do magazynu.'), 'bad');
      }
    }
  }
  const date = dateOf(g.day);
  if (date.day === WAVE_DAY) {
    calendarWheel(g);
    startWaves(g);
    return true;
  }
  g.day++;
  if (dateOf(g.day).day === 1) startMonth(g);
  // What earlier choices set in motion comes first. Hard cap: at most 1–2 events per wave cycle.
  if (!nextScheduled(g) && canFireEvent(g) && g.day - g.lastEventDay >= balance().eventEveryDays && dateOf(g.day).day !== WAVE_DAY) {
    if (rand(g.rng) < balance().eventChance) rollEvent(g, 'periodic');
  }
  return false;
}

function calendarWheel(g: Game): void {
  const year = dateOf(g.day).year;
  for (const fs of ownedFacilities(g)) {
    if (g.wheelYear[fs.id] === year) continue;
    const has = fs.machines.some((m) => sumItemStats(m, fs, g.day).effects.some((e) => e.kind === 'calendarWheel'));
    if (!has) continue;
    for (const shop of g.shops) {
      const o = shop.queue.find((x) => x.facilityId === fs.id);
      if (o) {
        shop.queue.splice(shop.queue.indexOf(o), 1);
        deliver(g, o.defId, o.facilityId);
        g.wheelYear[fs.id] = year;
        log(g, L('The Orrery of the Calendar Wheel turned: an order arrived just in time.', 'Planetarium Koła Kalendarza się obróciło: zamówienie dotarło w samą porę.'), 'good');
        break;
      }
    }
  }
}

function startWaves(g: Game): void {
  g.phase = 'battle';
  g.battles = {};
  const planMult = openPlans(g).length ? 1 + g.dry.plan : 0;
  const relicMult = 1 + g.dry.relic * 0.2;
  const activePacts = g.pacts;
  const activeBoons = g.waveBoons;
  for (const fs of ownedFacilities(g)) {
    let plan = g.nextWaves[fs.id];
    if (!plan || plan.month !== monthIndex(dateOf(g.day))) plan = planWave(g.rng, fs.id, g.day, fs.contractDay);
    if (g.enemyHpNext !== 1 || g.enemySpeedNext !== 1) plan = { ...plan, hpMult: plan.hpMult * g.enemyHpNext, speedMult: plan.speedMult * g.enemySpeedNext };
    g.battles[fs.id] = createBattle(g.rng, fs.id, g.day, plan, fs.machines, { recordFx: g.recordFx, dropMult: g.dropMultNext, site: fs, wavesHeld: fs.wavesSurvived, planMult, relicMult, pacts: activePacts, waveBoons: activeBoons });
    for (const grp of plan.groups) g.stats.enemySeen[grp.defId] = (g.stats.enemySeen[grp.defId] ?? 0) + grp.count;
  }
  g.dropMultNext = 1;
  g.enemyHpNext = 1;
  g.enemySpeedNext = 1;
  g.waveBoons = [];
  log(g, `${L('The 15th', 'Piętnasty')}: ${L('', 'nadchodzi ')}${count(Object.keys(g.battles).length, 'wave incoming', 'waves incoming', 'fala', 'fale', 'fal')}.`, 'bad');
}

/** The town whose wave is running. The waves of a 15th come one after another; the other towns wait or are done. */
export function townUnderAttack(g: Game): string | undefined {
  return g.phase === 'battle' ? Object.keys(g.battles).find((id) => !g.battles[id].done) : undefined;
}

export function stepBattles(g: Game, n: number): void {
  let id = townUnderAttack(g);
  for (let i = 0; i < n && g.phase === 'battle'; i++) {
    if (id) stepBattle(g.battles[id], g.rng);
    if (!id || g.battles[id].done) id = townUnderAttack(g);
    if (!id) resolveWaves(g);
  }
}

/** Run the current town's wave to its end. The next town's wave, if there is one, has not begun yet. */
export function finishTown(g: Game): void {
  const id = townUnderAttack(g);
  while (g.phase === 'battle' && townUnderAttack(g) === id) stepBattles(g, 1);
}

/** Share of a wall's damage made good after the wave: by its own masons, or by a crane that still stands near it. */
function upkeep(bt: Battle, wall: BMachine): number {
  const crane = bt.machines.some((o) => !o.dead && machineDef(o.defId).params?.mends && Math.hypot(o.x - wall.x, o.y - wall.y) <= o.st.range);
  return crane ? 1 : machineDef(wall.defId).params?.masons ?? 0;
}

function resolveWaves(g: Game): void {
  const reports: WaveReport[] = [];
  g.dry.plan++;
  g.dry.relic++;
  for (const id of Object.keys(g.battles)) {
    const bt = g.battles[id];
    const fs = g.facilities[id];
    const rep: WaveReport = {
      day: g.day, facilityId: id, enemies: bt.total, kills: bt.kills, leaked: bt.leaked, fell: bt.fell,
      drops: bt.fell ? [] : bt.drops.slice(), plans: [], gold: bt.fell ? 0 : Math.round(bt.gold), bossKilled: bt.bossKilled,
    };
    g.stats.kills += bt.kills;
    g.stats.leaks += bt.leaked;
    for (const e of bt.enemies) if (!e.alive && e.hp <= 0) g.stats.enemyKills[e.defId] = (g.stats.enemyKills[e.defId] ?? 0) + 1;
    for (const [k, v] of Object.entries(bt.leakedBy)) g.stats.enemyLeaks[k] = (g.stats.enemyLeaks[k] ?? 0) + v;
    if (bt.fell) {
      loseFacility(g, id);
    } else {
      fs.wavesSurvived++;
      g.stats.wavesSurvived++;
      for (const d of rep.drops) g.inventory.push({ uid: uid(g), defId: d });
      g.stats.itemsDropped += rep.drops.length;
      for (const d of rep.drops) if (itemDef(d).slot === 'town') { g.dry.relic = 0; g.stats.relicsFound.push(d); log(g, L(`A relic turned up: ${itemDef(d).name}.`, `Znalazła się relikwia: ${itemDef(d).name}.`), 'good'); }
      for (let i = 0; i < bt.plans; i++) {
        const p = findPlan(g);
        if (p) { g.dry.plan = 0; rep.plans.push(p); }
      }
      rep.gold += townIncome(g, fs);
      g.gold += rep.gold;
      g.stats.goldEarned += rep.gold;
      if (bt.bossKilled) { g.stats.bossesKilled++; g.flags.push(`boss:${bt.bossKilled}`); }
      // Machine upkeep: barricade damage persists; other machines are patched up.
      for (const bm of bt.machines) {
        const m = fs.machines.find((x) => x.uid === bm.uid);
        if (!m) continue;
        m.kills += bm.kills;
        m.wavesFought++;
        g.stats.machineUse[m.defId] = (g.stats.machineUse[m.defId] ?? 0) + 1;
        const d = machineDef(m.defId);
        if (isBlocker(d)) {
          m.hp = Math.max(0, bm.hp);
          if (m.hp > 0) m.hp = Math.min(bm.maxHp, m.hp + bm.maxHp * (bt.town.repair ?? 0) + (bm.maxHp - m.hp) * upkeep(bt, bm));
          if (m.hp <= 0) {
            fs.machines.splice(fs.machines.indexOf(m), 1);
            for (const it of Object.values(m.items)) if (it) g.inventory.push(it);
            log(g, L(`${d.name} at ${facilityDef(id).name} was smashed.`, `${facilityDef(id).name}: rozbito maszynę ${d.name}.`), 'bad');
          }
        } else {
          m.hp = machineStats(m, fs, g.day).hp;
        }
      }
      log(g, L(`${facilityDef(id).name} held: ${bt.kills} kills, ${rep.drops.length} items, ${rep.gold} gold.`, `${facilityDef(id).name}: obrona udana. Zabici: ${bt.kills}, przedmioty: ${rep.drops.length}, złoto: ${rep.gold}.`), 'good');
    }
    fs.lastWave = rep;
    reports.push(rep);
  }
  const extraGold = g.extraWaveGoldNext;
  g.extraWaveGoldNext = 0;
  const firstHeld = reports.find((r) => !r.fell);
  if (extraGold !== 0 && firstHeld) {
    const delta = extraGold > 0 ? extraGold : Math.max(-g.gold, extraGold);
    g.gold += delta;
    if (delta > 0) g.stats.goldEarned += delta;
    firstHeld.gold += delta;
    if (delta !== 0) log(g, `Wave pledge settled: ${delta > 0 ? '+' : ''}${delta} gold.`, delta > 0 ? 'good' : 'bad');
  }
  g.lastReports = reports;
  g.battles = {};
  g.stats.goldTimeline.push(g.gold);
  if (ownedFacilities(g).length === 0) {
    g.phase = 'gameover';
    g.endDay = g.day;
    log(g, L(`The last facility fell on ${formatDate(dateOf(g.day))}. Run over.`, `Ostatnia placówka padła ${formatDate(dateOf(g.day))}. Koniec rozgrywki.`), 'bad');
    return;
  }
  g.phase = 'planning';
  g.day++;
  g.eventsThisCycle = 0;
  g.cycleEventCap = rollCycleEventCap(g.rng);
  g.lastEventDay = g.day;
  if (dateOf(g.day).day === 1) startMonth(g);
  // Plan next month's waves now so the player can scout them.
  const nd = nextWaveDay(g.day);
  planWaves(g, nd);
}

/** Gold a settlement's relics and active pacts bring in after a wave held. */
function townIncome(g: Game, fs: FacilityState): number {
  const t = townBonus(fs);
  const p = sumPacts(g.pacts);
  const income = (t.income ?? 0) + (p.income ?? 0);
  const incomePerWave = (t.incomePerWave ?? 0) + (p.incomePerWave ?? 0);
  const interestRate = (t.interest ?? 0) + (p.interest ?? 0);
  const interestMax = (t.interestMax ?? 0) + (p.interestMax ?? 0);
  const interest = interestRate > 0 ? Math.min(interestMax, Math.max(0, g.gold) * interestRate) : 0;
  return Math.max(0, Math.round(income + incomePerWave * fs.wavesSurvived + interest));
}

function loseFacility(g: Game, id: string): void {
  const fs = g.facilities[id];
  fs.alive = false;
  fs.lostDay = g.day;
  const n = fs.machines.length;
  fs.machines = [];
  // Relics are the first thing people carry out.
  for (const r of fs.relics) if (r) g.inventory.push(r);
  fs.relics = fs.relics.map(() => null);
  for (const shop of g.shops) {
    const lost = shop.queue.filter((o) => o.facilityId === id);
    for (const o of lost) g.gold += Math.round(o.paid * 0.5);
    shop.queue = shop.queue.filter((o) => o.facilityId !== id);
  }
  delete g.nextWaves[id];
  log(g, L(`${facilityDef(id).name} has fallen. ${n} machines and their items are lost.`, `${facilityDef(id).name}: placówka upadła. Utracone maszyny: ${n}, wraz z przedmiotami.`), 'bad');
}

// ---------- Scoring ----------

export function score(g: Game): { months: number; waves: number } {
  const end = g.endDay ?? g.day;
  return { months: monthIndex(dateOf(end)) + 1, waves: g.stats.wavesSurvived };
}

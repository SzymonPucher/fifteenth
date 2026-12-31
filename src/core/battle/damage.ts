// Damage resolution: dodges, shields, reflection, armour, kills, drops and machine damage.
import { L } from '../../i18n';
import { coin } from '../../i18n/words';
import { balance, content, enemyDef, itemDef } from '../content';
import { chance, rand, weightedPick, type RngState } from '../rng';
import { hasEffect, type EffStats } from '../stats';
import { RARITIES, type DamageType, type ItemDef, type Rarity } from '../types';
import { fx, lying, type BEnemy, type BMachine, type Battle } from './model';
import { swarmOn, tollOnDeath } from './plans';
import { getsUp, lastWill, shed, soften } from './oddities';
import { hitBonus, lastBreath, tricks, under } from './specials';
import { spawnEnemy } from './setup';
import { loot } from '../waves';

/** Gold won in a wave. Every payment makes the next one a little smaller, so what a town pays levels off like its drops do. */
export function earn(bt: Battle, gold: number): void {
  bt.gold += (gold * loot(bt.plan)) / (1 + bt.gold / balance().waveGoldSoftCap);
}

export function applyDamage(
  bt: Battle, rng: RngState, e: BEnemy, amount: number, type: DamageType, src: BMachine | null,
  opts: { direct: boolean; crit?: boolean; isBurn?: boolean; pure?: boolean; beheads?: boolean },
): boolean {
  if (!e.alive || amount <= 0 || lying(bt, e)) return false;
  const t = bt.t;
  const def = enemyDef(e.defId);
  const st = src ? (src.copied ?? src.st) : null;
  const P: Record<string, number> = src ? tricks(src) : {};
  if (e.burrowUntil > t && !bt.town.reveal && !(st && hasEffect(st, 'revealHidden')) && !opts.isBurn && !P.deep) return false;
  const slip = Math.max(def.abilities.includes('dodge') ? def.params?.dodge ?? 0.2 : 0, e.veil ?? 0);
  if (opts.direct && slip > 0 && !P.sure && !under(bt, e, 'mired') && !under(bt, e, 'mute') && chance(rng, slip)) {
    fx(bt, { k: 'text', x: e.x, y: e.y, text: L('dodge', 'unik'), tone: 'info' });
    return false;
  }
  if (src && opts.direct && def.abilities.includes('shieldFirstHit') && !P.breach && !e.shieldHit.includes(src.uid)) {
    if (!(opts.crit && st && hasEffect(st, 'critPierceShield'))) {
      e.shieldHit.push(src.uid);
      fx(bt, { k: 'text', x: e.x, y: e.y, text: L('block', 'blok'), tone: 'info' });
      return false;
    }
  }
  // Reflection (crab-hermit cycles; Glasshorn reflects one type per phase)
  let reflectFrac = 0;
  if (def.abilities.includes('reflect') && !opts.isBurn) {
    if (!e.reflectType || e.reflectUntil <= t) { e.reflectType = type; e.reflectUntil = t + (def.params?.cycle ?? 2); }
    if (e.reflectType === type) reflectFrac = def.params?.reflect ?? 0.3;
  }
  if (def.phases) {
    const ph = def.phases[e.phase];
    if (ph.reflect && ph.reflect === type) reflectFrac = 0.75;
  }
  if (reflectFrac > 0 && src) {
    // The reflected share bounces back at a third of its strength: a warning, not a machine shredder.
    damageMachine(bt, rng, src, amount * reflectFrac * 0.35, e);
    amount *= 1 - reflectFrac;
  }
  // Armor; burns and pure damage go straight through it
  if (!opts.isBurn && !opts.pure) {
    let ap = st ? st.armorPiercing : 0;
    if (src) ap -= src.apStrips.filter((x) => x > t).length * 0.05;
    for (const ef of st?.effects ?? []) if (ef.kind === 'ignoreArmor') ap += Number(ef.value);
    if (st && hasEffect(st, 'leechStrip') && e.defId === 'rust_leech') ap += 0.15;
    const armor = Math.max(0, e.armor * (1 - Math.max(0, Math.min(1, ap))));
    const typeArmor = type === 'fire' || type === 'frost' ? 0.5 : type === 'electric' ? 0.75 : 1;
    amount *= 1 - armor * typeArmor;
  }
  if (e.markUntil > t) amount *= 1 + e.mark;
  if (st) {
    const sb = hasEffect(st, 'slowedBonus');
    if (sb && e.slowUntil > t) amount *= 1 + Number(sb.value);
    const fb = hasEffect(st, 'flyingBonus');
    if (fb && e.flying) amount *= 1 + Number(fb.value);
    amount *= 1 + aimedBonus(e, src!, st) + (opts.isBurn ? 0 : hitBonus(bt, src!, st, e));
    if (e.flying && bt.town.air) amount *= Math.max(0.1, 1 + bt.town.air);
    if (e.boss && bt.town.boss) amount *= Math.max(0.1, 1 + bt.town.boss);
  }
  // An executioner does not ask what hide or shell is in the way.
  amount = opts.beheads ? Math.max(amount, e.hp + 1) : soften(bt, e, def, amount, type);
  if (e.bellHp > 0) {
    const share = def.params?.bellShare ?? 0.3;
    e.bellHp -= amount * share;
    if (e.bellHp <= 0) fx(bt, { k: 'text', x: e.x, y: e.y, text: L('Bell broken!', 'Dzwon rozbity!'), tone: 'crit' });
  }
  e.hp -= amount;
  e.lastHitBy = src?.uid ?? e.lastHitBy;
  if (st && !opts.isBurn) {
    const ex = hasEffect(st, 'execute');
    if (ex && !e.boss && e.hp > 0 && e.hp <= e.maxHp * Number(ex.value)) e.hp = 0;
    const wear = hasEffect(st, 'armorBreak');
    if (wear) e.armor = Math.max(0, e.armor - Number(wear.value));
  }
  if (def.phases) {
    const frac = e.hp / e.maxHp;
    const np = frac > 0.66 ? 0 : frac > 0.33 ? 1 : 2;
    if (np !== e.phase) {
      e.phase = np;
      fx(bt, { k: 'text', x: e.x, y: e.y, text: `${L('Phase', 'Faza')} ${np + 1}`, tone: 'crit' });
    }
  }
  shed(bt, e, def);
  if (e.hp <= 0 && !getsUp(bt, e, def, type)) killEnemy(bt, rng, e, src);
  return true;
}

/** What items add against this particular enemy: by distance, by how hurt it is, by what it is. */
function aimedBonus(e: BEnemy, m: BMachine, st: EffStats): number {
  let add = 0;
  for (const ef of st.effects) {
    switch (ef.kind) {
      case 'bossBane': if (e.boss) add += Number(ef.value); break;
      case 'finisher': if (e.hp < e.maxHp / 2) add += Number(ef.value); break;
      case 'fullHp': if (e.hp >= e.maxHp * 0.98) add += Number(ef.value); break;
      case 'closeShot': if (Math.hypot(e.x - m.x, e.y - m.y) <= 2) add += Number(ef.value); break;
      case 'farShot': if (Math.hypot(e.x - m.x, e.y - m.y) >= st.range * 0.67) add += Number(ef.value); break;
    }
  }
  return add;
}

export function killEnemy(bt: Battle, rng: RngState, e: BEnemy, src: BMachine | null): void {
  const b = balance();
  const def = enemyDef(e.defId);
  const t = bt.t;
  e.alive = false;
  bt.kills++;
  fx(bt, { k: 'death', x: e.x, y: e.y, defId: e.defId });
  const st = src ? (src.copied ?? src.st) : null;
  if (src) {
    src.kills++;
    src.killCharge++;
    const kc = st && hasEffect(st, 'killCooldown');
    if (kc) src.cooldown = Math.max(0, src.cooldown - Number(kc.value) * (src.st.fireRate || 1));
    const kh = st && hasEffect(st, 'killHaste');
    if (kh) src.killHaste = Math.min(0.25, src.killHaste + Number(kh.value));
    const kr = st && hasEffect(st, 'killRange');
    if (kr) src.killRange = Math.min(Number(kr.max), src.killRange + Number(kr.value));
    const kp = st && hasEffect(st, 'killPushback');
    if (kp) {
      const o = bt.enemies.filter((x) => x.alive && !x.boss).sort((a, c) => c.s - a.s)[0];
      if (o) o.s = Math.max(0, o.s - Number(kp.value));
    }
    const fk = st && hasEffect(st, 'firstKillGold');
    if (fk && !src.firstKillDone) { src.firstKillDone = true; earn(bt, Number(fk.value)); fx(bt, { k: 'text', x: e.x, y: e.y, text: `+${fk.value}${coin()}`, tone: 'gold' }); }
    const gas = st && hasEffect(st, 'gasOnKill');
    if (gas) bt.patches.push({ x: e.x, y: e.y, r: 1.1, slow: 0, until: t + 3, oil: 0, gas: Number(gas.dps), air: true, src: src.uid });
    const nk = st && hasEffect(st, 'killGoldNth');
    if (nk && src.kills % Number(nk.n) === 0) { earn(bt, Number(nk.value)); fx(bt, { k: 'text', x: e.x, y: e.y, text: `+${nk.value}${coin()}`, tone: 'gold' }); }
    const kf = st && hasEffect(st, 'killRepair');
    if (kf) {
      let worst: BMachine | null = null;
      for (const o of bt.machines) if (!o.dead && o.hp < o.maxHp && (o.behavior === 'barricade' || o.behavior === 'decoy') && (!worst || o.hp / o.maxHp < worst.hp / worst.maxHp)) worst = o;
      if (worst) worst.hp = Math.min(worst.maxHp, worst.hp + Number(kf.value));
    }
    const eg = st && hasEffect(st, 'escortKillGold');
    if (eg && e.escort) earn(bt, Number(eg.value));
  }
  // Gold per kill
  if (st && st.goldPerKill > 0) earn(bt, def.bounty * st.goldPerKill);
  if (e.rotUntil > t && e.timers.rotGold) earn(bt, e.timers.rotGold);
  const near = tollOnDeath(bt, e);
  earn(bt, def.bounty * Math.max(0, near.bounty + (bt.town.bounty ?? 0)));
  swarmOn(bt, e);
  lastBreath(bt, rng, e, src);

  // Drops
  let p = def.dropChance * b.dropChanceMult * (1 + (st?.dropChance ?? 0)) * (1 + bt.seasonDrop) * bt.dropMult;
  // Each drop makes the next one in the same wave less likely: a late wave brings a few times what a first one does, not
  // twenty times. What a town brings in levels off, so more income takes more towns.
  p /= (1 + bt.drops.length / b.dropSoftCap) ** b.dropFalloff;
  p *= 1 + near.salvage + e.dropBonus;
  let tier = def.dropTier;
  const rotten = e.rotUntil > t;
  if (rotten) { p *= 1 + e.rotDrop; tier = Math.min(4, tier + 1); }
  if (st) {
    const cdb = hasEffect(st, 'critDropBoost');
    if (cdb) p += Number(cdb.value);
  }
  let rolls = 1;
  if (st && hasEffect(st, 'extraDropRoll') && chance(rng, Number(hasEffect(st, 'extraDropRoll')!.value))) rolls++;
  if (def.boss) rolls += b.bossExtraDrops + (st && hasEffect(st, 'bossExtraDrop') ? 1 : 0);
  for (let r = 0; r < rolls; r++) {
    if (!def.boss && !chance(rng, Math.min(0.98, p))) continue;
    dropLoot(bt, rng, tier, e.x, e.y);
  }
  rareFinds(bt, rng, def.dropTier, e);
  if (def.boss) {
    bt.bossKilled = e.defId;
  }

  // Death abilities
  const P = def.params ?? {};
  if (def.abilities.includes('deathBlast')) {
    for (const m of bt.machines) if (!m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.blastRange ?? 1.2)) damageMachine(bt, rng, m, P.blast ?? 15, null);
    fx(bt, { k: 'boom', x: e.x, y: e.y, r: P.blastRange ?? 1.2, type: 'fire' });
  }
  if (def.abilities.includes('blindOnDeath') && !bt.town.noBlind) {
    for (const m of bt.machines) if (!m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.blindRange ?? 1.2)) m.blindUntil = t + (P.blindTime ?? 2);
  }
  if (def.abilities.includes('timerReset')) {
    for (const m of bt.machines) if (!m.dead && Math.hypot(m.x - e.x, m.y - e.y) <= (P.resetRange ?? 2)) m.cooldown += (P.resetTime ?? 2) * (m.st.fireRate || 1);
  }
  if (def.abilities.includes('spillCorpses')) {
    for (let i = 0; i < (P.corpses ?? 4); i++) spawnEnemy(bt, rng, 'corpse', Math.max(0, e.s - i * 0.25), e.escort);
  }
  lastWill(bt, rng, e, def);
  // Burning enemies explode (Sunmaw Tooth)
  if (e.burnUntil > t) {
    const burner = bt.machines.find((m) => m.uid === e.burnSrc);
    const be = burner && hasEffect(burner.st, 'burnExplode');
    if (be) for (const o of bt.enemies) if (o.alive && Math.hypot(o.x - e.x, o.y - e.y) <= 1) applyDamage(bt, rng, o, Number(be.value), 'fire', burner!, { direct: false });
  }
}

/** Building plans and relics: rolled apart from the ordinary drops, by how dangerous the enemy was. */
function rareFinds(bt: Battle, rng: RngState, tier: number, e: BEnemy): void {
  const b = balance();
  const t = String(tier) as keyof typeof b.planChance;
  const plan = (b.planChance[t] ?? 0) * bt.planMult / (1 + bt.plans * 4);
  if (plan > 0 && chance(rng, plan)) {
    bt.plans++;
    fx(bt, { k: 'drop', x: e.x, y: e.y, rarity: 'plan' });
  }
  const relic = (b.relicChance[t] ?? 0) * bt.relicMult;
  if (relic > 0 && chance(rng, relic)) {
    const id = randomRelic(rng);
    bt.drops.push(id);
    fx(bt, { k: 'drop', x: e.x, y: e.y, rarity: itemDef(id).rarity });
  }
}

/** A relic at random; the legendary ones turn up less often. */
export function randomRelic(rng: RngState): string {
  const relics = content.items.filter((i) => i.slot === 'town');
  return weightedPick(rng, relics, (i) => i.dropWeight).id;
}

function dropLoot(bt: Battle, rng: RngState, tier: number, x: number, y: number): void {
  const b = balance();
  if (tier <= 0) {
    earn(bt, b.scrapGold);
    fx(bt, { k: 'drop', x, y, rarity: 'scrap' });
    return;
  }
  const weights = (b.dropTierWeights as Record<string, Record<Rarity, number>>)[String(Math.min(4, tier))];
  let rarity = weightedPick(rng, RARITIES, (r) => weights[r]);
  if (bt.town.tierUp && bt.town.tierUp > 0 && rarity !== 'legendary' && chance(rng, Math.min(1, bt.town.tierUp))) rarity = RARITIES[RARITIES.indexOf(rarity) + 1];
  else if (bt.town.tierUp && bt.town.tierUp < 0 && rarity !== 'common' && chance(rng, Math.min(1, -bt.town.tierUp))) rarity = RARITIES[RARITIES.indexOf(rarity) - 1];
  const pool = itemsByRarity(rarity);
  const item = pool[Math.floor(rand(rng) * pool.length)];
  bt.drops.push(item.id);
  fx(bt, { k: 'drop', x, y, rarity });
}

let rarityCache: Map<Rarity, ItemDef[]> | null = null;
let rarityCacheSrc: ItemDef[] | null = null;
export function itemsByRarity(r: Rarity): ItemDef[] {
  if (!rarityCache || rarityCacheSrc !== content.items) {
    rarityCache = new Map();
    rarityCacheSrc = content.items;
    for (const it of content.items) {
      if (it.slot === 'town') continue; // relics are never ordinary loot
      if (!rarityCache.has(it.rarity)) rarityCache.set(it.rarity, []);
      rarityCache.get(it.rarity)!.push(it);
    }
  }
  return rarityCache.get(r) ?? [];
}

export function damageMachine(bt: Battle, rng: RngState, m: BMachine, amount: number, from: BEnemy | null, siege = false): void {
  if (m.dead || amount <= 0) return;
  const t = bt.t;
  const st = m.st;
  if (from) amount *= 1 - under(bt, from, 'numb');
  const ws = hasEffect(st, 'waveStartShield');
  if (ws && t < Number(ws.time)) return;
  const sh = hasEffect(st, 'shieldHits');
  if (sh && !siege && amount > 2) {
    // every >= 999 means once per wave; otherwise one hit absorbed every `every` seconds.
    const oncePerWave = Number(sh.every) >= 999;
    const ready = oncePerWave ? m.shieldHits === 0 : t - m.lastShield >= Number(sh.every);
    if (ready) {
      m.lastShield = t;
      m.shieldHits++;
      return;
    }
  }
  let dmg = amount * (1 - st.armor);
  for (const ef of st.effects) if (ef.kind === 'damageReduction') dmg *= 1 - Number(ef.value);
  m.hp -= dmg;
  const rd = hasEffect(st, 'reflectDamage');
  if (rd && from && from.alive) applyDamage(bt, rng, from, dmg * Number(rd.value), 'physical', m, { direct: false });
  const gh = hasEffect(st, 'goldOnHitTaken');
  if (gh && !siege) earn(bt, Number(gh.value) * 0.2);
  const ba = hasEffect(st, 'burnAttackers');
  if (ba && from?.alive) { from.burnDps = Math.max(from.burnUntil > t ? from.burnDps : 0, Number(ba.value)); from.burnUntil = t + 3; from.burnSrc = m.uid; }
  if (!siege) fx(bt, { k: 'hitMachine', uid: m.uid });
  if (m.hp <= 0) {
    if ((hasEffect(st, 'reviveOnce') || tricks(m).rises) && !m.revived) {
      m.revived = true;
      m.hp = m.maxHp * 0.5;
      fx(bt, { k: 'text', x: m.x, y: m.y, text: tricks(m).rises ? L('Up again!', 'Znów stoi!') : L('Restart!', 'Restart!'), tone: 'heal' });
      return;
    }
    const blocks = m.behavior === 'barricade' || m.behavior === 'decoy';
    if (blocks ? bt.blockerRevives > 0 : bt.revives > 0) {
      if (blocks) bt.blockerRevives--;
      else bt.revives--;
      m.hp = m.maxHp * 0.5;
      fx(bt, { k: 'text', x: m.x, y: m.y, text: L('Stands again!', 'Wstaje!'), tone: 'heal' });
      return;
    }
    m.hp = 0;
    m.dead = true;
    fx(bt, { k: 'boom', x: m.x, y: m.y, r: 0.8, type: 'explosive' });
    const blast = tricks(m).deathBlast;
    if (blast) {
      for (const e of bt.enemies) if (e.alive && Math.hypot(e.x - m.x, e.y - m.y) <= 1.3) applyDamage(bt, rng, e, blast, 'explosive', m, { direct: false });
      fx(bt, { k: 'boom', x: m.x, y: m.y, r: 1.3, type: 'fire' });
    }
    if (hasEffect(st, 'deathDropRoll')) dropLoot(bt, rng, 2, m.x, m.y);
  }
}

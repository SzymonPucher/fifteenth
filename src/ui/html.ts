// Small HTML helpers and shared view fragments used by every panel.
import { biomeDef, itemDef } from '../core/content';
import { itemSellPrice } from '../core/game';
import icons from '../data/item-icons.json';
import { itemMultiplier } from '../core/stats';
import type { Site } from '../core/town';
import { type ItemInstance, type ItemSlot, type MachineDef, type StatKey } from '../core/types';
import { assetUrl } from '../render/assets';

export const $ = (id: string): HTMLElement => document.getElementById(id)!;
export const esc = (s: string): string => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
export const pct = (v: number): string => `${v >= 0 ? '+' : ''}${Math.round(v * 100)}%`;
export const img = (key: string, cls = ''): string => `<img class="${cls}" src="${assetUrl(key)}" alt="" draggable="false"/>`;

/** Item cells drawn at a time; the rest wait behind a button. */
export const PAGE = 120;

/** Selection state that lives only in the UI (not part of the game state). */
export const sel: {
  item: number | null;
  market: number | null;
  site: string | null;
  /** Items picked in multi-select mode (null when the mode is off). */
  many: Set<number> | null;
  /** Machines picked to be sent to another town (null when not picking), and where to. */
  send: Set<number> | null;
  sendTo: string | null;
  /** Which items the inventory shows, in what order, and how many cells of them. */
  slot: ItemSlot | 'all';
  sort: 'value' | 'fit' | 'new';
  shown: number;
} = { item: null, market: null, site: null, many: null, send: null, sendTo: null, slot: 'all', sort: 'value', shown: PAGE };

export const STAT_NAMES: Record<StatKey, string> = {
  damage: 'Damage', fireRate: 'Fire rate', range: 'Range', armorPiercing: 'Armor-piercing', critChance: 'Critical chance', splashRadius: 'Splash radius',
  burnDamage: 'Burn damage', chainTargets: 'Chain targets', machineHp: 'Machine HP', armor: 'Armor', slow: 'Slow', goldPerKill: 'Gold per kill',
  dropChance: 'Drop chance', productionSpeed: 'Production speed',
};
export const BIOME_COLORS: Record<string, string> = { frostmarch: '#9fc4c9', ashlands: '#c9803f', drowned: '#6c9a92', deepwood: '#8aa05a', clockwork: '#c4a464', gloam: '#9c86b8' };

const share = (v: number): string => `${Math.round(v * 100)}%`;
/** What a machine does besides shooting, in a few words. */
const ABOUT: Record<string, (p: Record<string, number>) => string> = {
  bell: (p) => `machines around it fire ${share(p.buff)} faster for ${p.buffTime} s`,
  magnet: (p) => `drags the biggest attacker ${p.pull} tiles back`,
  mirror: (p) => `copies the nearest gun at ${share(p.copyPower)}, up to ${p.copyMax} dmg/s`,
  mines: (p) => `up to ${p.maxMines} mines on the road`,
  tar: () => 'puddles on the road, on top of other slowing',
  rot: (p) => `rot for ${p.rotTime} s: ${share(p.rotDrop)} more drops`,
  decoy: () => 'draws attackers to itself',
  flame: (p) => (p.arc > 5 ? 'burns everything around it' : p.arc < 0.5 ? 'burns everything in a long jet' : 'burns everything in front of it'),
  beam: (p) => `steady beam, up to ${share(p.rampMax)} stronger on one target${p.pierceArmor ? ', ignores armor' : ''}`,
  gust: (p) => `blows attackers ${p.push} tiles back${p.arc > 5 ? ', all around' : ''}`,
  roller: (p) => `rolls ${p.roll} tiles up the road${p.burst ? ', bursts on the first it meets' : ', hits everyone on the way'}${p.shove ? ', shoves them back' : ''}`,
  saw: (p) => `hits everything beside it${p.stun ? `, stuns ${p.stun} s` : ''}${p.wounded ? `, ${share(p.wounded)} more to the wounded` : ''}`,
  execute: (p) => `kills ${p.all ? 'everyone' : 'one attacker'} below ${share(p.threshold)} HP${p.dropBonus ? `, ${share(p.dropBonus)} more drops` : ''} (not bosses)`,
  toll: (p) => (p.toll ? `attackers pay ${share(p.toll)} of their worth to pass` : p.salvage ? `${share(p.salvage)} more drops from deaths nearby` : `${share(p.bounty)} more gold from deaths nearby`),
  mender: (p) => `repairs ${p.one ? 'the worst-hit machine' : 'machines around it'}, ${p.heal} HP + ${share(p.healShare)}${p.dmgBuff ? `, ${share(p.dmgBuff)} more damage for them` : ''}${p.wake ? ', wakes the stunned' : ''}${p.revive ? ', rebuilds one wreck a wave' : ''}`,
  fear: (p) => `sends ${p.one ? 'the strongest attacker' : 'attackers'} running back for ${p.fear} s${p.mark ? `, they take ${share(p.mark)} more` : ''}`,
  cloud: (p) => `gas that stays ${p.gasTime} s${p.gasMark ? `, those in it take ${share(p.gasMark)} more` : ''}`,
  salvo: (p) => (p.biggest ? 'aims at the strongest' : 'spreads over the attackers'),
  swarm: (p) => (p.sting ? `wasps sting for ${p.sting} s, then fly on` : p.hold ? `hounds hold one attacker for ${p.hold} s` : 'pigeons drop bombs far away'),
};

/** The trick that sets a machine apart, by the number in its params that drives it. Shown on a line of its own in the shop. */
const TRICKS: Record<string, (p: Record<string, number>) => string> = {
  breach: () => 'Shields do not stop it.',
  far: (p) => `Hits harder the farther they are, up to ${share(p.far)} more.`,
  both: () => 'Every third shot fires both barrels, the second at somebody else.',
  held: (p) => `Hits ${share(p.held)} harder on attackers held up at a wall.`,
  sure: () => 'Nobody dodges it.',
  spin: (p) => `Spins up: ${share(p.spin)} faster after ${p.spinTime} s of firing.`,
  wings: (p) => `Shreds wings: fliers it hits slow down by ${share(p.wings)}.`,
  deep: () => 'Its blast reaches those who have dug in.',
  crater: (p) => `Each shell leaves a crater that slows by ${share(p.crater)}.`,
  shells: (p) => (p.copyRange ? 'Splits what it copies between two attackers.' : `Each volley is ${p.shells} shells for ${p.shells} attackers.`),
  pyre: (p) => `Sets the road on fire for ${p.pyreTime} s.`,
  conduct: (p) => `Hits ${share(p.conduct)} harder on heavy armor.`,
  surge: (p) => `Every leap hits ${share(p.surge)} harder than the last.`,
  charge: (p) => `Charges up while idle: after ${p.chargeTime} s the next bolt hits ${p.charge} times as hard.`,
  mute: (p) => `For ${p.mute} s its victims cannot heal, hasten, dodge, dig or bite.`,
  chill: () => 'Nobody in its cold can be healed.',
  freeze: (p) => `Every fifth pulse freezes them solid for ${p.freezeTime} s.`,
  numb: (p) => `Those in its cold hit walls and machines ${share(p.numb)} weaker.`,
  brittle: (p) => `Those who die in its cold burst for ${share(p.brittle)} of their HP.`,
  crack: (p) => `Every hit takes ${share(p.crack)} armor off for good.`,
  prey: (p) => `Picks off healers, leeches and other helpers first, ${share(p.prey)} harder.`,
  pierce: (p) => `Goes through ${p.pierce} attackers in a row.`,
  mark: (p) => p.fear ? '' : `Whoever it hits takes ${share(p.mark)} more from everyone for ${p.markTime} s.`,
  reel: (p) => `Reels fliers in: ${p.reel} tiles back with every hit.`,
  crash: (p) => `Fliers it brings down crash for ${p.crash} on those below.`,
  swap: (p) => `Turns between sky and ground, and every turn hits ${share(p.swap)} harder.`,
  deathBlast: (p) => (p.deathBlast < 200 ? `Bursts into splinters for ${p.deathBlast} when it falls.` : `Blows up for ${p.deathBlast} when it falls.`),
  mends: () => 'After each wave it mends every wall in its reach.',
  masons: (p) => `Masons mend ${share(p.masons)} of its damage after each wave.`,
  plated: (p) => `All but the heaviest attackers do ${share(p.plated)} less to it.`,
  bleed: (p) => `Whoever it cuts bleeds for ${p.bleed}/s.`,
  trailSlow: (p) => `Those who pass it limp, ${share(p.trailSlow)} slower.`,
  sweep: () => 'Its blades reach everyone near it, not just those who push.',
  slam: (p) => `Slams shut every ${p.slamEvery} s and stuns those at it for ${p.slam} s.`,
  wash: (p) => `Every ${p.washEvery} s its flood washes them ${p.wash} tiles back.`,
  alarm: (p) => `Rings when hit: machines nearby fire ${share(p.alarm)} faster.`,
  rises: () => 'Gets up again once a wave with half its HP.',
  laugh: (p) => `Every ${p.laughEvery} s its laugh sends those near it running.`,
  mire: () => 'Nobody stuck in it can dodge or dig.',
  oil: (p) => `Burns hurt ${share(p.oil)} more in it, and anything burning sets it alight.`,
  glue: (p) => `Whoever steps in it sticks for ${p.glue} s.`,
  rip: (p) => `Tears off ${share(p.rip)} armor with every pull.`,
  haul: () => 'Everyone close to its catch comes along.',
  squeeze: (p) => `Swings its catch into those around it and crushes it for another ${share(p.squeeze)} of its full HP.`,
  rouse: () => 'Its song wakes stunned and blinded machines.',
  dmgBuff: (p) => (p.heal ? '' : `Machines around it hit ${share(p.dmgBuff)} harder too.`),
  reload: () => 'Each ring puts half a shot into the guns around it: best for slow ones.',
  knock: (p) => `The bang throws them ${p.knock} tiles back.`,
  freezeTime: (p) => (p.freeze ? '' : `Freezes whoever it catches for ${p.freezeTime} s.`),
  rumble: () => 'One going off sets off all those near it.',
  whole: () => "Copies the gun's tricks and item effects too.",
  glint: () => 'One shot in five comes back three times as strong.',
  sick: (p) => `The rotten walk ${share(p.sick)} slower.`,
  rotJump: () => 'The rot jumps to others when its victim dies.',
  rotGold: (p) => `Every rotten one that dies pays ${p.rotGold} gold.`,
  again: () => 'After every head it takes, the blade is up again at once.',
  spread: () => 'Those who die in its gas leave more of it.',
};
export const machineTrick = (d: MachineDef): string => Object.keys(d.params ?? {}).map((k) => TRICKS[k]?.(d.params!) ?? '').filter(Boolean).join(' ');

export const trickLine = (d: MachineDef): string => (machineTrick(d) ? `<div class="trick">${esc(machineTrick(d))}</div>` : '');

export function machineLine(d: MachineDef): string {
  const parts: string[] = [];
  if (d.behavior === 'barricade') parts.push(`${d.hp} HP wall${d.thorns ? `, ${d.thorns} thorns` : ''}${d.params?.siegeSlow ? ', slows attackers' : ''}`);
  else if (d.damage > 0) parts.push(`${d.damage} dmg${d.behavior === 'cloud' || d.params?.sting ? '/s' : ''}${d.params?.salvo ? ` × ${d.params.salvo}` : ''} × ${d.fireRate}/s`);
  if (d.armor >= 0.2 && (d.behavior === 'barricade' || d.behavior === 'decoy')) parts.push(`${share(d.armor)} armor`);
  if (d.range && d.behavior !== 'barricade') parts.push(`range ${d.range}`);
  if (d.splash) parts.push(`splash ${d.splash}`);
  if (d.chain) parts.push(`chains ${d.chain}`);
  if (d.slow) parts.push(`slow ${Math.round(d.slow * 100)}%`);
  if (d.burn) parts.push(`burn ${d.burn}/s`);
  if (d.crit && d.damage > 0) parts.push(`crit ${Math.round(d.crit * 100)}%`);
  const p = d.params ?? {};
  const about = ABOUT[d.behavior]?.(p);
  if (about) parts.push(about);
  if (d.behavior === 'toll' || d.behavior === 'mender') return parts.join(' · ');
  if (d.behavior !== 'barricade') parts.push(d.targets === 'air' ? 'air only' : d.targets === 'ground' ? 'ground only' : 'ground & air');
  return parts.join(' · ');
}

/** Where each item's icon sits in the sheet of its slot. */
const ICON_AT = new Map<string, [slot: string, n: number]>();
const ICON_ROWS: Record<string, number> = {};
for (const [slot, ids] of Object.entries(icons.slots)) {
  ICON_ROWS[slot] = Math.ceil(ids.length / icons.cols);
  ids.forEach((id, n) => ICON_AT.set(id, [slot, n]));
}

/** An item's own picture. */
export function itemIcon(defId: string): string {
  const at = ICON_AT.get(defId);
  if (!at) return img(`slot_${itemDef(defId).slot}`, 'slot');
  const [slot, n] = at;
  const rows = ICON_ROWS[slot];
  const x = ((n % icons.cols) / (icons.cols - 1)) * 100;
  const y = rows > 1 ? (Math.floor(n / icons.cols) / (rows - 1)) * 100 : 0;
  return `<i class="icon" style="background-image:url(assets/items_${slot}.webp);background-size:${icons.cols * 100}% ${rows * 100}%;background-position:${x.toFixed(3)}% ${y.toFixed(3)}%"></i>`;
}

export const slotName = (s: ItemSlot): string => (s === 'town' ? 'relic' : s);

/** One item as a tile: its icon on its rarity's colour, with a dot for its biome. `n` is how many there are; `data` adds attributes. */
export function itemCell(inst: ItemInstance | { uid: number; defId: string }, sel: boolean, act: string, site?: Site, day?: number, n = 1, data = ''): string {
  const it = itemDef(inst.defId);
  const mult = site && day ? itemMultiplier(it, site, day) : 1;
  const affColor = it.affinity ? BIOME_COLORS[it.affinity] : '';
  return `<div class="item q-${it.rarity} ${it.slot === 'town' ? 'relic' : ''} ${sel ? 'sel' : ''}" data-act="${act}" data-id="${inst.uid}" data-tip="item:${it.id}" ${data}>${itemIcon(it.id)}${n > 1 ? `<span class="count">${n}</span>` : ''}${affColor ? `<span class="aff" style="background:${affColor};${mult > 1 ? 'box-shadow:0 0 6px ' + affColor : mult < 1 ? 'opacity:.4' : ''}"></span>` : ''}</div>`;
}

export function itemDetail(defId: string, site?: Site, day?: number): string {
  const it = itemDef(defId);
  const mult = site && day ? itemMultiplier(it, site, day) : 1;
  const stats = itemStats(defId, mult || 1);
  const kind = it.slot === 'town' ? `${it.rarity} relic · works for the whole settlement` : `${it.rarity} ${it.slot}`;
  return `<div class="row" style="align-items:flex-start"><div class="item big q-${it.rarity}">${itemIcon(defId)}</div><div class="grow"><div class="name r-${it.rarity}">${esc(it.name)}</div><div class="muted">${kind}${it.affinity ? ` · ${biomeDef(it.affinity).name} affinity${mult !== 1 ? ` (${pct(mult - 1)} here)` : ''}` : ''}</div>
    ${stats ? `<div>${esc(stats)}${it.slot === 'town' ? ' on every machine' : ''}</div>` : ''}${it.special ? `<div class="muted" style="font-style:italic">${esc(it.special)}${it.effect || it.slot === 'town' ? '' : ' (flavor)'}</div>` : ''}<div class="muted">Sells for ${itemSellPrice(defId)}g · base value ${it.baseValue}g</div></div></div>`;
}

/** The numbers of an item in one line. */
export const itemStats = (defId: string, mult = 1): string =>
  Object.entries(itemDef(defId).stats).map(([k, v]) => `${STAT_NAMES[k as StatKey]} ${k === 'chainTargets' ? `+${v}` : pct(v * mult)}`).join(', ');

// Small HTML helpers and shared view fragments used by every panel.
import { biomeDef, itemDef } from '../core/content';
import { itemSellPrice } from '../core/game';
import { itemMultiplier } from '../core/stats';
import { type ItemInstance, type MachineDef, type StatKey } from '../core/types';
import { assetUrl } from '../render/assets';

export const $ = (id: string): HTMLElement => document.getElementById(id)!;
export const esc = (s: string): string => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
export const pct = (v: number): string => `${v >= 0 ? '+' : ''}${Math.round(v * 100)}%`;
export const img = (key: string, cls = ''): string => `<img class="${cls}" src="${assetUrl(key)}" alt="" draggable="false"/>`;

/** Selection state that lives only in the UI (not part of the game state). */
export const sel: {
  item: number | null;
  market: number | null;
  site: string | null;
  /** Items picked in multi-select mode (null when the mode is off). */
  many: Set<number> | null;
} = { item: null, market: null, site: null, many: null };

export const STAT_NAMES: Record<StatKey, string> = {
  damage: 'Damage', fireRate: 'Fire rate', range: 'Range', armorPiercing: 'Armor-piercing', critChance: 'Critical chance', splashRadius: 'Splash radius',
  burnDamage: 'Burn damage', chainTargets: 'Chain targets', machineHp: 'Machine HP', armor: 'Armor', slow: 'Slow', goldPerKill: 'Gold per kill',
  dropChance: 'Drop chance', productionSpeed: 'Production speed',
};
export const BIOME_COLORS: Record<string, string> = { frostmarch: '#9fc4c9', ashlands: '#c9803f', drowned: '#6c9a92', deepwood: '#8aa05a', clockwork: '#c4a464', gloam: '#9c86b8' };

export function machineLine(d: MachineDef): string {
  const parts: string[] = [];
  if (d.behavior === 'barricade') parts.push(`${d.hp} HP wall${d.thorns ? `, ${d.thorns} thorns` : ''}${d.params?.siegeSlow ? ', slows attackers' : ''}`);
  else if (d.damage > 0) parts.push(`${d.damage} dmg × ${d.fireRate}/s`);
  if (d.range && d.behavior !== 'barricade') parts.push(`range ${d.range}`);
  if (d.splash) parts.push(`splash ${d.splash}`);
  if (d.chain) parts.push(`chains ${d.chain}`);
  if (d.slow) parts.push(`slow ${Math.round(d.slow * 100)}%`);
  if (d.burn) parts.push(`burn ${d.burn}/s`);
  if (d.crit) parts.push(`crit ${Math.round(d.crit * 100)}%`);
  parts.push(d.targets === 'air' ? 'air only' : d.targets === 'ground' ? 'ground only' : 'ground & air');
  return parts.join(' · ');
}

export function itemCell(inst: ItemInstance | { uid: number; defId: string }, sel: boolean, act: string, facility?: string, day?: number): string {
  const it = itemDef(inst.defId);
  const mult = facility && day ? itemMultiplier(it, facility, day) : 1;
  const affColor = it.affinity ? BIOME_COLORS[it.affinity] : '';
  return `<div class="item ${sel ? 'sel' : ''}" data-act="${act}" data-id="${inst.uid}" data-tip="item:${it.id}">${img(`slot_${it.slot}`, 'slot')}${img(`frame_${it.rarity}`, 'frame')}${affColor ? `<span class="aff" style="background:${affColor};${mult > 1 ? 'box-shadow:0 0 6px ' + affColor : mult < 1 ? 'opacity:.4' : ''}"></span>` : ''}</div>`;
}

export function itemDetail(defId: string, facility?: string, day?: number): string {
  const it = itemDef(defId);
  const mult = facility && day ? itemMultiplier(it, facility, day) : 1;
  const stats = Object.entries(it.stats).map(([k, v]) => `${STAT_NAMES[k as StatKey]} ${k === 'chainTargets' ? `+${v}` : pct(v * (mult || 1))}`).join(', ');
  return `<div class="name r-${it.rarity}">${esc(it.name)}</div><div class="muted">${it.rarity} ${it.slot}${it.affinity ? ` · ${biomeDef(it.affinity).name} affinity${mult !== 1 ? ` (${pct(mult - 1)} here)` : ''}` : ''}</div>
    <div>${esc(stats)}</div>${it.special ? `<div class="muted" style="font-style:italic">${esc(it.special)}${it.effect ? '' : ' (flavor)'}</div>` : ''}<div class="muted">Sells for ${itemSellPrice(defId)}g · base value ${it.baseValue}g</div>`;
}

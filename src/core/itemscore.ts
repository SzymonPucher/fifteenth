// How much an item is worth on a machine: the rule of thumb behind "fit the best items", item sorting and the bots.
import { itemDef, machineDef } from './content';
import { itemMultiplier } from './stats';
import { SLOTS, type FacilityState, type ItemInstance, type Machine, type MachineDef, type StatKey } from './types';

const WEIGHTS: Record<StatKey, number> = {
  damage: 1, fireRate: 1, range: 0.55, armorPiercing: 0.6, critChance: 0.6, splashRadius: 0.4, burnDamage: 0.45, chainTargets: 0.12,
  machineHp: 0.25, armor: 0.25, slow: 0.35, goldPerKill: 0.35, dropChance: 0.45, productionSpeed: 0.3,
};
/** Kinds that work without hurting anyone: their pace and reach are what counts. */
const HELPERS = new Set(['bell', 'tar', 'rot', 'magnet', 'mender', 'fear']);
/** Kinds whose blows never spread or arc on, whatever their items say. */
const PLAIN = new Set(['flame', 'beam', 'gust', 'saw', 'execute', 'toll', 'mender', 'fear']);

function weight(d: MachineDef, k: StatKey): number {
  if (d.behavior === 'barricade' || d.behavior === 'decoy') return k === 'machineHp' ? 1.2 : k === 'armor' ? 1 : 0.02;
  if (d.behavior === 'toll') return k === (d.params?.salvage ? 'dropChance' : 'goldPerKill') ? 1.4 : k === 'range' && d.placement === 'off' ? 0.7 : k === 'productionSpeed' ? 0.3 : 0.02;
  const harmless = d.damage * d.fireRate <= 0;
  if (harmless && (k === 'damage' || k === 'critChance' || k === 'armorPiercing')) return 0.02;
  if (k === 'fireRate' && HELPERS.has(d.behavior)) return 0.7;
  if (k === 'fireRate' && harmless) return 0.05;
  if (PLAIN.has(d.behavior) && (k === 'splashRadius' || k === 'chainTargets')) return 0.02;
  if (k === 'splashRadius' && d.splash) return 0.9;
  if (k === 'slow' && d.family === 'frost') return 1;
  if (k === 'critChance' && d.family === 'sniper') return 1.1;
  if (k === 'chainTargets') return d.family === 'arc' ? 0.25 : 0.15;
  return WEIGHTS[k];
}

/** Machines that hurt attackers on the ground, the ones a town leans on. */
const fights = (d: MachineDef): boolean => d.damage * d.fireRate > 0 && d.targets !== 'air' && d.behavior !== 'barricade' && d.behavior !== 'decoy' && d.behavior !== 'magnet';

/** What an item is worth on this machine; -1 when it doesn't go on it at all. */
export function itemScore(defId: string, m: Machine, site: FacilityState, day: number): number {
  const it = itemDef(defId);
  const d = machineDef(m.defId);
  if (it.slot === 'town' || !d.slots.includes(it.slot)) return -1;
  const mult = itemMultiplier(it, site, day);
  let s = 0;
  for (const [k, v] of Object.entries(it.stats) as [StatKey, number][]) s += weight(d, k) * (k === 'chainTargets' ? v : v * mult) * 100;
  if (it.effect) s += 4 + (it.rarity === 'legendary' ? 8 : 3);
  // Items do most on the machines that matter: weight the ones that do the killing by their price.
  return s * (0.5 + (fights(d) ? d.cost : Math.min(d.cost, 60)) / 120);
}

/** The free items that would improve a machine, the best one for each of its slots. */
export function bestFits(m: Machine, site: FacilityState, day: number, free: ItemInstance[]): ItemInstance[] {
  const out: ItemInstance[] = [];
  for (const slot of SLOTS) {
    const worn = m.items[slot];
    let top = worn ? itemScore(worn.defId, m, site, day) : 0;
    let best: ItemInstance | null = null;
    for (const i of free) {
      if (itemDef(i.defId).slot !== slot) continue;
      const s = itemScore(i.defId, m, site, day);
      if (s > top + 1e-9) { top = s; best = i; }
    }
    if (best) out.push(best);
  }
  return out;
}

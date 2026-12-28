// Building plans: enemies drop them, and each one opens a building that cannot be ordered otherwise.
import { L } from '../i18n';
import { dateOf, monthIndex } from './calendar';
import { content, machineDef } from './content';
import { weightedPick } from './rng';
import { log, type Game } from './state';
import type { MachineDef, Rarity } from './types';

/** How often a plan of each rarity turns up, compared with the others still to be found. */
const PLAN_WEIGHTS: Partial<Record<Rarity, number>> = { rare: 60, epic: 26, legendary: 8 };

export const planBuildings = (): MachineDef[] => content.machines.filter((m) => m.plan);
export const knowsPlan = (g: Game, machine: string): boolean => g.flags.includes(`unlock:${machine}`);

/** Plans that could be found now: not known yet, and their month has come. */
export function openPlans(g: Game): MachineDef[] {
  const m = monthIndex(dateOf(g.day));
  return planBuildings().filter((d) => d.unlockMonth <= m && !knowsPlan(g, d.id));
}

export function learnPlan(g: Game, machine: string): void {
  if (!knowsPlan(g, machine)) g.flags.push(`unlock:${machine}`);
  if (machineDef(machine).plan && !g.stats.plansFound.includes(machine)) g.stats.plansFound.push(machine);
}

/** Find one of the open plans at random. Returns its building, or null when there is nothing left to find for now. */
export function findPlan(g: Game): string | null {
  const open = openPlans(g);
  if (!open.length) return null;
  const d = weightedPick(g.rng, open, (x) => PLAN_WEIGHTS[x.plan!] ?? 1);
  learnPlan(g, d.id);
  log(g, L(`Found the plans for a building: ${machineDef(d.id).name}. It can now be ordered.`, `Znaleziono plany budowli: ${machineDef(d.id).name}. Można ją teraz zamawiać.`), 'good');
  return d.id;
}

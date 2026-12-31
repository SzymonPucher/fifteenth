// Puts the Polish names and stories over the content, and takes them off again.
import { content } from '../core/content';
import type { EventEffect } from '../core/types';
import { setLang, type Lang } from './index';
import biomes from './pl/biomes.json';
import enemies from './pl/enemies.json';
import events from './pl/events.json';
import facilities from './pl/facilities.json';
import items from './pl/items.json';
import machines from './pl/machines.json';

/** Each change can be undone, so the title screen can switch back and forth. */
const undo: (() => void)[] = [];

function put<T extends object, K extends keyof T>(o: T, k: K, v: T[K] | undefined): void {
  if (!v || o[k] === undefined) return;
  const was = o[k];
  o[k] = v;
  undo.push(() => (o[k] = was));
}

/** The told texts of an option's lucky and unlucky outcomes, in the order they stand in the data. */
export function rollOutcomes(effects: EventEffect[]): { text: string }[] {
  return effects.flatMap((fx) => (fx.type === 'roll'
    ? (fx.outcomes as { text: string; effects: EventEffect[] }[]).flatMap((o) => [o, ...rollOutcomes(o.effects)])
    : []));
}

type Pairs = Record<string, string[]>;
type Told = Record<string, [string, string, string[][]]>;

function polish(): void {
  for (const m of content.machines) {
    const t = (machines as Pairs)[m.id];
    put(m, 'name', t?.[0]);
    put(m, 'flavor', t?.[1]);
  }
  for (const e of content.enemies) {
    const t = (enemies as Pairs)[e.id];
    put(e, 'name', t?.[0]);
    put(e, 'flavor', t?.[1]);
  }
  for (const b of content.biomes) {
    const t = (biomes as Pairs)[b.id];
    put(b, 'name', t?.[0]);
    put(b, 'position', t?.[1]);
    put(b, 'flavor', t?.[2]);
  }
  for (const f of content.facilities) {
    const t = (facilities as Pairs)[f.id];
    put(f, 'name', t?.[0]);
    put(f, 'flavor', t?.[1]);
    put(f, 'trait', t?.[2]);
  }
  for (const i of content.items) {
    put(i, 'name', (items.names as Record<string, string>)[i.name]);
    if (i.special) put(i, 'special', (items.specials as Record<string, string>)[i.special]);
  }
  for (const e of content.events) {
    const t = (events as unknown as Told)[e.id];
    if (!t) continue;
    put(e, 'title', t[0]);
    put(e, 'text', t[1]);
    e.options.forEach((o, n) => {
      const [label, outcome, ...rolls] = t[2][n] ?? [];
      put(o, 'label', label);
      put(o, 'outcome', outcome);
      rollOutcomes(o.effects).forEach((r, k) => put(r, 'text', rolls[k]));
    });
  }
  put(content.balance, 'shopNames', ['Warsztat Mosiężny', 'Łojek i Synowie', 'Żelazny Chór', 'Arsenał Szarowodzia', 'Odlewnia Iglica']);
}

export function useLanguage(l: Lang): void {
  while (undo.length) undo.pop()!();
  setLang(l);
  if (l === 'pl') polish();
}

// A run as text and back, so that it can be kept between visits. A wave in progress is part of it and goes on
// exactly where it was. Everything in the state is plain data, apart from what freeze() and thaw() below take care of.
import type { BMachine } from './battle';
import { content } from './content';
import { newGame } from './game';
import { emptyStats, type Game } from './state';
import { limitKinds } from './waves';

/** Raise this when an older save can no longer be read. A field added to Game with a default in newGame() needs no raise. */
export const SAVE_VERSION = 1;

/** JSON has no Infinity; a boss that never burrows needs one. */
const FOREVER = '\u221e';

/** Neighbours point at each other, so they are written as uids; the action log and passing effects are left out. */
function freeze(key: string, v: unknown): unknown {
  if (v === Infinity) return FOREVER;
  if (key === 'auraSrc') return (v as BMachine[]).map((m) => m.uid);
  if (key === 'fx' || key === 'actions') return [];
  return v;
}

const thaw = (_key: string, v: unknown): unknown => (v === FOREVER ? Infinity : v);

export function saveGame(g: Game): string {
  return JSON.stringify({ version: SAVE_VERSION, game: g }, freeze);
}

/** The saved run, or null if this version of the game cannot go on with it. */
export function loadGame(text: string): Game | null {
  try {
    const { version, game } = JSON.parse(text, thaw) as { version: number; game: Game };
    if (version !== SAVE_VERSION || !known(game)) return null;
    // What this version has and the saved one did not, such as a new town, comes from a new run.
    const fresh = newGame(game.seed, game.startFacility);
    const g: Game = { ...fresh, ...game, facilities: { ...fresh.facilities, ...game.facilities }, stats: { ...emptyStats(), ...game.stats }, dry: { ...fresh.dry, ...game.dry } };
    // Waves planned by an older version could have more kinds.
    for (const plan of Object.values(g.nextWaves)) limitKinds(plan);
    for (const bt of Object.values(g.battles)) {
      const byUid = new Map(bt.machines.map((m) => [m.uid, m]));
      for (const m of bt.machines) m.auraSrc = (m.auraSrc as unknown as number[]).flatMap((u) => byUid.get(u) ?? []);
    }
    return g;
  } catch {
    return null;
  }
}

/** Whether all the content a run refers to still exists. */
function known(g: Game): boolean {
  const defs = new Set([content.machines, content.enemies, content.items, content.events].flatMap((list) => list.map((d) => d.id)));
  const places = new Set(content.facilities.map((f) => f.id));
  let ok = Object.keys(g.facilities).every((id) => places.has(id))
    && g.itemShop.offer.every((id) => id === null || defs.has(id))
    && g.scheduled.every((s) => defs.has(s.eventId))
    && g.lastReports.every((r) => [...r.drops, ...r.plans].every((id) => defs.has(id)));
  JSON.stringify(g, (key, v) => {
    if (key === 'defId' && !defs.has(v)) ok = false;
    return v;
  });
  return ok;
}

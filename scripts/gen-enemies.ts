// Writes the enemies of every map from scripts/bestiary/<facility>.txt: their numbers, their Polish names, and which map has whom.
// Run with `npm run enemies` after changing a list. The first eighteen enemies are written by hand in enemies.json and stay as they are.
//
// A list starts with what its enemies have in common:
//   @trait English|Polish      told on the map panel
//   @takes electric=1.5        how much of a kind of damage gets through, for everyone who does not say otherwise
//   @ability wind              an ability everyone has, unless they say wind=0
// Then the enemies in the order in which the town meets them, `=id` for one that lives elsewhere too:
//   id|name|Polish name|hp speed armor group|abilities and their numbers|tone[+]/burst|flavor|Polish flavor|how it looks (for the model)
// `+` after the tone leaves a trail. Loot, bounty, siege and size follow from the rest unless the abilities set them.
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { enemyCost } from '../src/core/waves';
import { content, reindex } from '../src/core/content';
import { BURSTS, TONES, type EnemyDef } from '../src/core/types';

const at = (p: string): URL => new URL(p, import.meta.url);
const read = (p: string): string => readFileSync(at(p), 'utf8').replace(/\r/g, '');
const DAMAGE = ['physical', 'explosive', 'electric', 'fire', 'frost'];
const OWN = ['siege', 'size', 'dropTier', 'dropChance', 'bounty'];

interface Row { def: EnemyDef; pl: [string, string]; look: string }
const rows = new Map<string, Row>();
const lists: Record<string, { ids: string[]; trait: [string, string] }> = {};
const round = (v: number, to: number): number => Math.round(v / to) * to;
const tidy = (v: number): number => Number(v.toFixed(3));

for (const file of readdirSync(at('bestiary/')).filter((f) => f.endsWith('.txt')).sort()) {
  const fid = file.slice(0, -4);
  const list = (lists[fid] = { ids: [] as string[], trait: ['', ''] as [string, string] });
  const takes: Record<string, number> = {};
  const all: string[] = [];
  for (const line of read(`bestiary/${file}`).split('\n')) {
    if (!line.trim()) continue;
    if (line.startsWith('@trait ')) { list.trait = line.slice(7).split('|') as [string, string]; continue; }
    if (line.startsWith('@takes ')) { for (const kv of line.slice(7).split(' ')) takes[kv.split('=')[0]] = Number(kv.split('=')[1]); continue; }
    if (line.startsWith('@ability ')) { all.push(...line.slice(9).split(' ')); continue; }
    if (line.startsWith('=')) { list.ids.push(line.slice(1).trim()); continue; }
    const cols = line.split('|');
    if (cols.length !== 9) throw new Error(`${file}: ${cols[0]} has ${cols.length} columns, not 9`);
    const [id, name, plName, nums, abs, looks, flavor, plFlavor, look] = cols;
    if (rows.has(id)) throw new Error(`${file}: ${id} is there twice`);
    const [hp, speed, armor, group] = nums.split(' ').map(Number);
    const own: Record<string, number> = {};
    const params: Record<string, number> = {};
    const mine: Record<string, number> = { ...takes };
    const abilities = [...all];
    let spawn: string | undefined;
    let flying = false;
    let hover = false;
    for (const tok of abs.split(' ').filter(Boolean)) {
      const [k, v] = tok.split('=');
      if (v === undefined) {
        if (k === 'fly') flying = true;
        else if (k === 'hover') hover = true;
        else if (!abilities.includes(k)) abilities.push(k);
      } else if (k === 'spawn') spawn = v;
      else if (DAMAGE.includes(k)) mine[k] = Number(v);
      else if (OWN.includes(k)) own[k] = Number(v);
      else {
        params[k] = Number(v);
        // `rise=0.4` and the like name the ability and its main number in one; 0 takes a common ability away again.
        if (Number(v) === 0 && abilities.includes(k)) { abilities.splice(abilities.indexOf(k), 1); delete params[k]; }
      }
    }
    const [tone, burst] = looks.replace('+', '').split('/');
    if (!(TONES as readonly string[]).includes(tone) || !(BURSTS as readonly string[]).includes(burst)) throw new Error(`${file}: ${id} has an unknown tone or burst "${looks}"`);
    for (const [k, v] of Object.entries(mine)) if (v === 1) delete mine[k];
    const def = { id, name, hp, speed, armor, group, abilities, flavor, tone, burst } as unknown as EnemyDef;
    if (flying) def.flying = true;
    if (hover) def.hover = true;
    if (looks.includes('+')) def.trail = true;
    if (Object.keys(mine).length) def.takes = mine;
    if (abilities.includes('deathBlast')) { params.blast ??= Math.round(0.55 * hp ** 0.5); params.blastRange ??= 1.1; }
    if (Object.keys(params).length) def.params = params;
    if (spawn) def.spawn = spawn;
    Object.assign(def, own);
    list.ids.push(id);
    rows.set(id, { def, pl: [plName, plFlavor], look });
  }
}

// The rest of the numbers follow from how much of a threat an enemy is, on the curve of the first eighteen.
const byHand = content.enemies.filter((e) => !rows.has(e.id));
content.enemies = [...byHand, ...[...rows.values()].map((r) => r.def)];
reindex();
for (const { def } of rows.values()) {
  const cost = enemyCost(def, true);
  const own = def as Partial<EnemyDef>;
  own.dropChance ??= tidy(Math.min(0.85, Math.max(0.06, round(-0.05 + 0.165 * Math.log(cost), 0.01))));
  own.dropTier ??= cost < 4 ? 0 : cost < 20 ? 1 : cost < 95 ? 2 : 3;
  own.bounty ??= Math.max(1, Math.round(cost * 0.72));
  own.siege ??= def.flying ? 0 : Math.round(0.55 * def.hp ** 0.61);
  own.size ??= tidy(Math.min(0.56, Math.max(0.17, round(-0.1 + 0.087 * Math.log(def.hp), 0.01))));
}

const line = (def: EnemyDef): string => {
  const keys = ['id', 'name', 'flying', 'hover', 'hp', 'speed', 'armor', 'dropChance', 'dropTier', 'bounty', 'siege', 'group', 'takes', 'abilities', 'params', 'spawn', 'size', 'tone', 'burst', 'trail', 'flavor'] as const;
  const show = (v: unknown): string => (Array.isArray(v) ? `[${v.map(show).join(', ')}]` : v && typeof v === 'object' ? `{ ${Object.entries(v).map(([k, x]) => `"${k}": ${show(x)}`).join(', ')} }` : JSON.stringify(v));
  return `  { ${keys.filter((k) => def[k] !== undefined).map((k) => `"${k}": ${show(def[k])}`).join(', ')} }`;
};
const idOf = (l: string): string => /"(?:id": ")?([a-z_]+)"/.exec(l)?.[1] ?? '';
const kept = read('../src/data/enemies.json').split('\n').filter((l) => l.startsWith('  {') && !rows.has(idOf(l))).map((l) => l.replace(/,\s*$/, ''));
writeFileSync(at('../src/data/enemies.json'), `[\n${[...kept, ...[...rows.values()].map((r) => line(r.def))].join(',\n')}\n]\n`);

const pl = read('../src/i18n/pl/enemies.json').split('\n').filter((l) => l.startsWith('"') && !rows.has(idOf(l))).map((l) => l.replace(/,\s*$/, ''));
writeFileSync(at('../src/i18n/pl/enemies.json'), `{\n${[...pl, ...[...rows].map(([id, r]) => `"${id}":${JSON.stringify(r.pl)}`)].join(',\n')}\n}\n`);

let facilities = read('../src/data/facilities.json');
const plf = JSON.parse(read('../src/i18n/pl/facilities.json')) as Record<string, string[]>;
for (const [fid, { ids, trait }] of Object.entries(lists)) {
  const start = facilities.indexOf(`"id": "${fid}"`);
  if (start < 0) throw new Error(`no facility ${fid}`);
  let part = facilities.slice(start);
  part = part.replace(/"enemies": \[[^\]]*\]/, `"enemies": [\n      ${ids.map((i) => `"${i}"`).join(',\n      ')}\n    ]`);
  part = part.replace(/("flavor": "(?:[^"\\]|\\.)*")(,\s*"trait": "(?:[^"\\]|\\.)*")?/, `$1,\n    "trait": ${JSON.stringify(trait[0])}`);
  facilities = facilities.slice(0, start) + part;
  plf[fid] = [plf[fid][0], plf[fid][1], trait[1]];
}
JSON.parse(facilities);
writeFileSync(at('../src/data/facilities.json'), facilities);
writeFileSync(at('../src/i18n/pl/facilities.json'), `{\n${Object.entries(plf).map(([k, v]) => `"${k}":${JSON.stringify(v)}`).join(',\n')}\n}\n`);

console.log(`${rows.size} enemies in ${Object.keys(lists).length} lists, ${byHand.length} by hand.`);

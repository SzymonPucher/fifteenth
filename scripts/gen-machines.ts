// Content generator: builds src/data/machines.json from 17 base machine types and their variants, and from the
// buildings in plan-buildings.ts that need a plan. Each variant is a real trade-off against its base, not a plain upgrade.
// Run with `npx tsx scripts/gen-machines.ts`, then `npm run validate`.
import { writeFileSync } from 'node:fs';
import type { MachineDef, Slot } from '../src/core/types';
import { PLAN_BUILDINGS } from './plan-buildings';

const ALL: Slot[] = ['weapon', 'core', 'plating', 'sensor', 'power'];
const BARRICADE: Slot[] = ['plating', 'core'];

type Base = Omit<MachineDef, 'id' | 'name' | 'family'> & { name: string };

const bases: Record<string, Base> = {
  cannon: { name: 'Cannon', behavior: 'projectile', placement: 'off', footprint: { w: 1.2, h: 1.2 }, cost: 60, buildDays: 3, unlockMonth: 0, hp: 120, armor: 0.1, damage: 34, fireRate: 0.75, range: 3.6, damageType: 'physical', targets: 'ground', crit: 0.05, critMult: 2, slots: ALL, flavor: 'A heavy bore on a squat iron carriage. Slow, loud and final.' },
  gatling: { name: 'Gatling', behavior: 'projectile', placement: 'off', footprint: { w: 1, h: 1 }, cost: 45, buildDays: 2, unlockMonth: 0, hp: 90, armor: 0.05, damage: 5, fireRate: 6, range: 3.0, damageType: 'physical', targets: 'both', crit: 0.03, critMult: 2, slots: ALL, flavor: 'Six barrels and a crank boy who never sleeps.' },
  mortar: { name: 'Mortar', behavior: 'projectile', placement: 'off', footprint: { w: 1.4, h: 1.4 }, cost: 75, buildDays: 4, unlockMonth: 1, hp: 110, armor: 0.1, damage: 26, fireRate: 0.45, range: 5.2, minRange: 1.4, damageType: 'explosive', targets: 'ground', splash: 1.1, crit: 0.03, critMult: 2, slots: ALL, flavor: 'Lobs a fat shell over the wall. Cannot see the sky.' },
  arc: { name: 'Arc Tower', behavior: 'chain', placement: 'off', footprint: { w: 1, h: 1 }, cost: 70, buildDays: 3, unlockMonth: 1, hp: 90, armor: 0.05, damage: 16, fireRate: 0.9, range: 3.0, damageType: 'electric', targets: 'both', chain: 3, chainRange: 1.8, crit: 0.03, critMult: 2, slots: ALL, flavor: 'Copper coils that hum a hymn before they strike.' },
  frost: { name: 'Frost Emitter', behavior: 'pulse', placement: 'off', footprint: { w: 1, h: 1 }, cost: 55, buildDays: 3, unlockMonth: 0, hp: 100, armor: 0.05, damage: 3, fireRate: 1, range: 2.4, damageType: 'frost', targets: 'both', slow: 0.35, slowDuration: 1.5, slots: ALL, flavor: 'Breathes the cold of the deep mines over the road.' },
  sniper: { name: 'Sniper', behavior: 'projectile', placement: 'off', footprint: { w: 0.9, h: 0.9 }, cost: 95, buildDays: 5, unlockMonth: 3, hp: 70, armor: 0, damage: 85, fireRate: 0.32, range: 7.5, damageType: 'physical', targets: 'both', crit: 0.3, critMult: 2.5, slots: ALL, flavor: 'A long rifle on a tripod, aimed by a patient eye.' },
  antiair: { name: 'Anti-air', behavior: 'projectile', placement: 'off', footprint: { w: 1.1, h: 1.1 }, cost: 55, buildDays: 3, unlockMonth: 0, hp: 100, armor: 0.1, damage: 22, fireRate: 2.2, range: 4.6, damageType: 'physical', targets: 'air', crit: 0.05, critMult: 2, slots: ALL, flavor: 'Twin flak barrels that only ever look up.' },
  wall: { name: 'Wall', behavior: 'barricade', placement: 'on', footprint: { w: 0.7, h: 0.7 }, cost: 20, buildDays: 1, unlockMonth: 0, hp: 320, armor: 0.2, damage: 0, fireRate: 0, range: 0.8, damageType: 'physical', targets: 'ground', slots: BARRICADE, flavor: 'Stacked stone and timber across the whole road.' },
  spiked: { name: 'Spiked Barrier', behavior: 'barricade', placement: 'on', footprint: { w: 0.7, h: 0.7 }, cost: 35, buildDays: 2, unlockMonth: 1, hp: 220, armor: 0.15, damage: 0, fireRate: 0, range: 0.8, damageType: 'physical', targets: 'ground', thorns: 10, slots: BARRICADE, flavor: 'Iron thorns that bite whatever pushes them.' },
  gate: { name: 'Gate', behavior: 'barricade', placement: 'on', footprint: { w: 0.7, h: 0.7 }, cost: 40, buildDays: 2, unlockMonth: 1, hp: 260, armor: 0.2, damage: 0, fireRate: 0, range: 0.8, damageType: 'physical', targets: 'ground', params: { siegeSlow: 0.5 }, slots: BARRICADE, flavor: 'A barred gate. Those hammering on it tire quickly.' },
  scarecrow: { name: 'Scarecrow Decoy', behavior: 'decoy', placement: 'on', footprint: { w: 0.7, h: 0.7 }, cost: 30, buildDays: 2, unlockMonth: 0, hp: 140, armor: 0, damage: 4, fireRate: 1.5, range: 2.0, damageType: 'physical', targets: 'ground', slots: ['weapon', 'plating', 'core'], flavor: 'A straw man with a pistol. Everyone hates him.' },
  tar: { name: 'Tar Launcher', behavior: 'tar', placement: 'off', footprint: { w: 1.2, h: 1 }, cost: 50, buildDays: 3, unlockMonth: 3, hp: 90, armor: 0.05, damage: 0, fireRate: 0.35, range: 3.5, damageType: 'physical', targets: 'ground', slow: 0.4, slowDuration: 5, splash: 1.2, slots: ALL, flavor: 'Spits black pitch onto the road. Deals no damage at all.' },
  magnet: { name: 'Magnet Crane', behavior: 'magnet', placement: 'off', footprint: { w: 1.6, h: 1.2 }, cost: 85, buildDays: 4, unlockMonth: 5, hp: 140, armor: 0.15, damage: 0, fireRate: 0.15, range: 3.2, damageType: 'physical', targets: 'both', params: { pull: 2.5 }, slots: ALL, flavor: 'Grabs the biggest brute in reach and hauls it back.' },
  bell: { name: 'Bell Tower', behavior: 'bell', placement: 'off', footprint: { w: 1, h: 1 }, cost: 65, buildDays: 3, unlockMonth: 3, hp: 90, armor: 0.05, damage: 0, fireRate: 0.25, range: 2.6, damageType: 'physical', targets: 'both', params: { buff: 0.35, buffTime: 2.5 }, slots: ALL, flavor: 'Each toll sets every crank and gear around it racing.' },
  mines: { name: 'Trapdoor Mine Layer', behavior: 'mines', placement: 'on', footprint: { w: 0.7, h: 0.7 }, cost: 60, buildDays: 3, unlockMonth: 5, hp: 100, armor: 0.1, damage: 55, fireRate: 0.25, range: 2.5, damageType: 'explosive', targets: 'ground', splash: 0.9, params: { maxMines: 5, passable: 1 }, slots: ALL, flavor: 'Buries hidden charges in the road. Nobody sees them coming.' },
  mirror: { name: 'Mirror Machine', behavior: 'mirror', placement: 'off', footprint: { w: 1, h: 1 }, cost: 70, buildDays: 3, unlockMonth: 6, hp: 90, armor: 0.05, damage: 14, fireRate: 1.0, range: 3.2, damageType: 'physical', targets: 'both', params: { copyRange: 1.8, copyPower: 0.7 }, slots: ALL, flavor: 'Silvered panes that copy whatever burns beside them.' },
  catapult: { name: 'Rotting-fruit Catapult', behavior: 'rot', placement: 'off', footprint: { w: 1.4, h: 1.4 }, cost: 55, buildDays: 3, unlockMonth: 4, hp: 100, armor: 0.05, damage: 0, fireRate: 0.33, range: 4.2, damageType: 'physical', targets: 'ground', splash: 1.2, params: { rotTime: 8, rotDrop: 0.6 }, slots: ALL, flavor: 'Kills nothing. Whatever dies rotten drops something better.' },
};

interface Variant {
  id: string;
  name: string;
  family: string;
  delay: number; // months after the base unlocks
  mul?: Partial<Record<'damage' | 'fireRate' | 'range' | 'hp' | 'cost' | 'splash' | 'slow' | 'thorns' | 'buildDays', number>>;
  set?: Partial<MachineDef>;
  flavor: string;
}

const variants: Variant[] = [
  // Cannon
  { id: 'long_cannon', name: 'Long Cannon', family: 'cannon', delay: 2, mul: { range: 1.35, fireRate: 0.8, cost: 1.25 }, set: { buildDays: 4 }, flavor: 'A longer barrel that reaches the far bends.' },
  { id: 'twin_cannon', name: 'Twin Cannon', family: 'cannon', delay: 5, mul: { damage: 0.6, fireRate: 1.9, cost: 1.35 }, set: { footprint: { w: 1.6, h: 1.2 } }, flavor: 'Two bores, half the bite, twice the noise.' },
  { id: 'siege_bombard', name: 'Siege Bombard', family: 'cannon', delay: 10, mul: { damage: 2.3, fireRate: 0.5, cost: 1.6, hp: 1.3 }, set: { splash: 0.6, buildDays: 5, footprint: { w: 1.6, h: 1.6 } }, flavor: 'Built for castle walls. Works on brutes too.' },
  // Gatling
  { id: 'rotary_gun', name: 'Rotary Gun', family: 'gatling', delay: 2, mul: { fireRate: 1.4, range: 0.85, cost: 1.1 }, flavor: 'Faster spin, shorter reach.' },
  { id: 'heavy_gatling', name: 'Heavy Gatling', family: 'gatling', delay: 5, mul: { damage: 1.7, fireRate: 0.75, hp: 1.3, cost: 1.4 }, set: { footprint: { w: 1.3, h: 1.3 }, buildDays: 3 }, flavor: 'Bigger rounds that chew through plate.' },
  { id: 'flak_gatling', name: 'Flak Gatling', family: 'gatling', delay: 8, mul: { damage: 1.2, range: 1.1, cost: 1.3 }, set: { splash: 0.35, targets: 'air' }, flavor: 'Bursting rounds for the sky only.' },
  // Mortar
  { id: 'heavy_mortar', name: 'Heavy Mortar', family: 'mortar', delay: 3, mul: { damage: 1.6, fireRate: 0.7, splash: 1.2, cost: 1.35 }, set: { buildDays: 5 }, flavor: 'One shell, one crater.' },
  { id: 'scatter_mortar', name: 'Scatter Mortar', family: 'mortar', delay: 6, mul: { damage: 0.55, fireRate: 2, splash: 0.8, cost: 1.2 }, flavor: 'Small shells, many of them.' },
  { id: 'incendiary_mortar', name: 'Incendiary Mortar', family: 'mortar', delay: 9, mul: { damage: 0.7, cost: 1.35 }, set: { burn: 9, damageType: 'fire' }, flavor: 'Shells full of oil. The road burns after.' },
  // Arc
  { id: 'storm_coil', name: 'Storm Coil', family: 'arc', delay: 3, mul: { damage: 0.8, cost: 1.25 }, set: { chain: 5, chainRange: 2.2 }, flavor: 'Lightning that leaps far and spreads thin.' },
  { id: 'lance_coil', name: 'Lance Coil', family: 'arc', delay: 6, mul: { damage: 2.2, fireRate: 0.75, range: 1.15, cost: 1.35 }, set: { chain: 1 }, flavor: 'One focused bolt. Barely jumps.' },
  { id: 'static_net', name: 'Static Net', family: 'arc', delay: 10, mul: { damage: 0.7, cost: 1.3 }, set: { slow: 0.25, slowDuration: 1, chain: 3 }, flavor: 'Leaves its victims twitching and slow.' },
  // Frost
  { id: 'cold_snap', name: 'Cold Snap', family: 'frost', delay: 3, mul: { slow: 1.4, range: 0.8, cost: 1.15 }, flavor: 'Deeper cold over a smaller patch.' },
  { id: 'glacier_engine', name: 'Glacier Engine', family: 'frost', delay: 6, mul: { range: 1.4, hp: 1.4, cost: 1.5 }, set: { footprint: { w: 1.5, h: 1.5 }, buildDays: 4 }, flavor: 'A great humming block of rime.' },
  { id: 'shatter_emitter', name: 'Shatter Emitter', family: 'frost', delay: 9, mul: { damage: 5, slow: 0.7, cost: 1.3 }, flavor: 'Cold enough to crack armor plates.' },
  // Sniper
  { id: 'marksman_nest', name: 'Marksman Nest', family: 'sniper', delay: 3, mul: { fireRate: 1.6, damage: 0.6, cost: 1.0 }, set: { crit: 0.4 }, flavor: 'Quicker hands, lighter rounds.' },
  { id: 'railgun', name: 'Railgun', family: 'sniper', delay: 7, mul: { damage: 2, fireRate: 0.6, cost: 1.6 }, set: { params: { pierce: 3 }, buildDays: 6 }, flavor: 'A slug that goes through a whole column.' },
  { id: 'spotter_tower', name: 'Spotter Tower', family: 'sniper', delay: 11, mul: { damage: 0.5, cost: 1.1 }, set: { params: { mark: 0.2, markTime: 4 } }, flavor: 'Marks targets so everyone else hits harder.' },
  // Anti-air
  { id: 'skyhook', name: 'Skyhook', family: 'antiair', delay: 3, mul: { damage: 2.4, fireRate: 0.45, range: 1.2, cost: 1.2 }, flavor: 'A harpoon gun for the big fliers.' },
  { id: 'flak_battery', name: 'Flak Battery', family: 'antiair', delay: 7, mul: { damage: 0.8, cost: 1.35 }, set: { splash: 0.7, footprint: { w: 1.5, h: 1.2 } }, flavor: 'Fills the air with burning iron.' },
  { id: 'dual_purpose', name: 'Dual-purpose Gun', family: 'antiair', delay: 10, mul: { damage: 0.75, cost: 1.2 }, set: { targets: 'both' }, flavor: 'Looks up and down. Best at neither.' },
  // Wall
  { id: 'stone_wall', name: 'Stone Wall', family: 'wall', delay: 3, mul: { hp: 1.8, cost: 2 }, set: { buildDays: 2, armor: 0.3 }, flavor: 'Proper masonry. Takes a week of hammering.' },
  { id: 'palisade', name: 'Palisade', family: 'wall', delay: 0, mul: { hp: 0.55, cost: 0.5 }, flavor: 'Sharpened logs. Cheap, quick, flimsy.' },
  { id: 'iron_bulwark', name: 'Iron Bulwark', family: 'wall', delay: 12, mul: { hp: 3, cost: 3.5 }, set: { buildDays: 3, armor: 0.4 }, flavor: 'Riveted plate across the road.' },
  // Spiked
  { id: 'thornrow', name: 'Thornrow', family: 'spiked', delay: 3, mul: { thorns: 1.8, hp: 0.7, cost: 1.1 }, flavor: 'More spikes than wall.' },
  { id: 'blade_wheel', name: 'Blade Wheel', family: 'spiked', delay: 8, mul: { thorns: 2.5, hp: 1.2, cost: 2 }, set: { buildDays: 3 }, flavor: 'A spinning wheel of hooks across the road.' },
  { id: 'caltrop_fence', name: 'Caltrop Fence', family: 'spiked', delay: 5, mul: { thorns: 0.6, hp: 0.8, cost: 1 }, set: { params: { trailSlow: 0.3 } }, flavor: 'Those who pass it limp for a while.' },
  // Gate
  { id: 'portcullis', name: 'Portcullis', family: 'gate', delay: 4, mul: { hp: 1.5, cost: 1.5 }, set: { params: { siegeSlow: 0.6 }, buildDays: 3 }, flavor: 'Iron teeth that drop shut.' },
  { id: 'sluice_gate', name: 'Sluice Gate', family: 'gate', delay: 7, mul: { hp: 0.9, cost: 1.3 }, set: { params: { siegeSlow: 0.5, flood: 0.35 } }, flavor: 'Opens a flood behind the attackers when hit.' },
  { id: 'bell_gate', name: 'Bell Gate', family: 'gate', delay: 11, mul: { hp: 1.1, cost: 1.6 }, set: { params: { siegeSlow: 0.5, alarm: 0.25 } }, flavor: 'Rings when struck; nearby machines answer faster.' },
  // Scarecrow
  { id: 'straw_knight', name: 'Straw Knight', family: 'scarecrow', delay: 3, mul: { hp: 1.8, cost: 1.4 }, flavor: 'A scarecrow in a dented breastplate.' },
  { id: 'powder_dummy', name: 'Powder Dummy', family: 'scarecrow', delay: 6, mul: { hp: 0.8, cost: 1.3 }, set: { params: { deathBlast: 80 } }, flavor: 'Stuffed with powder. Smash it and see.' },
  { id: 'hanged_jester', name: 'Hanged Jester', family: 'scarecrow', delay: 9, mul: { damage: 3, cost: 1.5 }, set: { params: { taunt: 2 } }, flavor: 'Its laugh draws enemies off the road.' },
  // Tar
  { id: 'pitch_cannon', name: 'Pitch Cannon', family: 'tar', delay: 3, mul: { slow: 1.3, fireRate: 0.75, cost: 1.2 }, flavor: 'Thicker tar, fewer barrels.' },
  { id: 'oil_sprayer', name: 'Oil Sprayer', family: 'tar', delay: 6, mul: { slow: 0.6, cost: 1.1 }, set: { params: { oil: 0.5 } }, flavor: 'Slick oil. Burning enemies in it take far more.' },
  { id: 'glue_mortar', name: 'Glue Mortar', family: 'tar', delay: 10, mul: { range: 1.5, cost: 1.4 }, set: { minRange: 1.5 }, flavor: 'Lobs glue a long way.' },
  // Magnet
  { id: 'grapple_crane', name: 'Grapple Crane', family: 'magnet', delay: 3, mul: { fireRate: 1.6, cost: 1.1 }, set: { params: { pull: 1.6 } }, flavor: 'Shorter hauls, more often.' },
  { id: 'lodestone_engine', name: 'Lodestone Engine', family: 'magnet', delay: 8, mul: { cost: 1.5, range: 1.2 }, set: { params: { pull: 4 }, buildDays: 5 }, flavor: 'Drags a giant halfway back to its lair.' },
  { id: 'crusher_crane', name: 'Crusher Crane', family: 'magnet', delay: 11, mul: { cost: 1.4 }, set: { damage: 120, params: { pull: 1.5 } }, flavor: 'Lifts, squeezes, drops.' },
  // Bell
  { id: 'carillon', name: 'Carillon', family: 'bell', delay: 4, mul: { range: 1.4, cost: 1.4 }, set: { params: { buff: 0.25, buffTime: 2.5 } }, flavor: 'Many bells, a wider song.' },
  { id: 'war_drum', name: 'War Drum', family: 'bell', delay: 7, mul: { cost: 1.2 }, set: { params: { buff: 0.2, buffTime: 3, dmgBuff: 0.2 } }, flavor: 'Drums that make every gunner hit harder.' },
  { id: 'chime_of_haste', name: 'Chime of Haste', family: 'bell', delay: 10, mul: { fireRate: 2, cost: 1.3, range: 0.8 }, set: { params: { buff: 0.3, buffTime: 1.5 } }, flavor: 'A quick bright chime for close neighbors.' },
  // Mines
  { id: 'claymore_layer', name: 'Claymore Layer', family: 'mines', delay: 4, mul: { damage: 1.8, fireRate: 0.6, cost: 1.3 }, set: { params: { maxMines: 3, passable: 1 } }, flavor: 'Fewer mines, bigger bangs.' },
  { id: 'frost_mine_layer', name: 'Frost Mine Layer', family: 'mines', delay: 7, mul: { damage: 0.5, cost: 1.2 }, set: { damageType: 'frost', slow: 0.5, slowDuration: 3, params: { maxMines: 6, passable: 1 } }, flavor: 'Mines that freeze rather than burst.' },
  { id: 'tremor_layer', name: 'Tremor Layer', family: 'mines', delay: 10, mul: { damage: 0.8, fireRate: 1.6, cost: 1.4 }, set: { params: { maxMines: 8, passable: 1 } }, flavor: 'A string of small charges along the road.' },
  // Mirror
  { id: 'prism_array', name: 'Prism Array', family: 'mirror', delay: 4, mul: { cost: 1.3 }, set: { params: { copyRange: 2.6, copyPower: 0.6 } }, flavor: 'Copies from farther away, but dimmer.' },
  { id: 'twin_mirror', name: 'Twin Mirror', family: 'mirror', delay: 8, mul: { cost: 1.6, fireRate: 1.3 }, set: { params: { copyRange: 1.8, copyPower: 0.9 } }, flavor: 'A near-perfect copy, at a price.' },
  { id: 'cracked_mirror', name: 'Cracked Mirror', family: 'mirror', delay: 2, mul: { cost: 0.7 }, set: { params: { copyRange: 1.5, copyPower: 0.45 } }, flavor: 'A cheap pane with a split down the middle.' },
  // Catapult
  { id: 'carrion_sling', name: 'Carrion Sling', family: 'catapult', delay: 4, mul: { fireRate: 1.7, cost: 1.2 }, set: { splash: 0.6 }, flavor: 'Smaller rot, thrown more often.' },
  { id: 'plague_trebuchet', name: 'Plague Trebuchet', family: 'catapult', delay: 8, mul: { range: 1.5, cost: 1.5 }, set: { splash: 1.6, params: { rotTime: 10, rotDrop: 0.8 }, buildDays: 4 }, flavor: 'A whole cart of spoiled harvest, flung far.' },
  { id: 'gilded_rot', name: 'Gilded Rot Catapult', family: 'catapult', delay: 12, mul: { cost: 1.6 }, set: { params: { rotTime: 8, rotDrop: 0.6, rotGold: 3 } }, flavor: 'Rotten fruit and fool\'s gold. Kills pay out.' },
];

const out: MachineDef[] = [];
for (const [family, b] of Object.entries(bases)) {
  const { name, ...rest } = b;
  out.push({ id: family, name, family, ...rest });
}
for (const v of variants) {
  const b = bases[v.family];
  const { name: _n, ...rest } = b;
  const def: MachineDef = { ...structuredClone(rest), id: v.id, name: v.name, family: v.family, flavor: v.flavor, unlockMonth: b.unlockMonth + v.delay };
  const m = v.mul ?? {};
  if (m.damage) def.damage = +(def.damage * m.damage).toFixed(1);
  if (m.fireRate) def.fireRate = +(def.fireRate * m.fireRate).toFixed(3);
  if (m.range) def.range = +(def.range * m.range).toFixed(2);
  if (m.hp) def.hp = Math.round(def.hp * m.hp);
  if (m.cost) def.cost = Math.round(def.cost * m.cost);
  if (m.splash && def.splash) def.splash = +(def.splash * m.splash).toFixed(2);
  if (m.slow && def.slow) def.slow = +Math.min(0.8, def.slow * m.slow).toFixed(2);
  if (m.thorns && def.thorns) def.thorns = +(def.thorns * m.thorns).toFixed(1);
  Object.assign(def, structuredClone(v.set ?? {}));
  if (v.set?.params) def.params = { ...(rest.params ?? {}), ...v.set.params };
  out.push(def);
}
out.push(...PLAN_BUILDINGS);

writeFileSync(new URL('../src/data/machines.json', import.meta.url), JSON.stringify(out, null, 1));
console.log(`wrote ${out.length} machines`);

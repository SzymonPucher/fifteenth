// Content generator: builds src/data/machines.json from 17 base machine types and their variants, and from the
// buildings in plan-buildings.ts that need a plan. Later variants are upgrades worth saving for: a big step in power for an
// even bigger step in price. The first costs about 3 times its base, the next 10 times, the last 25 to 40 times.
// Run with `npx tsx scripts/gen-machines.ts`, then `npm run validate`.
import { writeFileSync } from 'node:fs';
import type { MachineDef, Slot } from '../src/core/types';
import { PLAN_BUILDINGS } from './plan-buildings';

/** Every machine takes this many times the `buildDays` written here and in plan-buildings.ts, so that the shops limit what gets built. */
const BUILD_TIME = 5;

const ALL: Slot[] = ['weapon', 'core', 'plating', 'sensor', 'power'];
const BARRICADE: Slot[] = ['plating', 'core'];

type Base = Omit<MachineDef, 'id' | 'name' | 'family'> & { name: string };

const bases: Record<string, Base> = {
  cannon: { name: 'Cannon', behavior: 'projectile', placement: 'off', footprint: { w: 1.2, h: 1.2 }, cost: 60, buildDays: 3, unlockMonth: 0, hp: 120, armor: 0.1, damage: 40, fireRate: 0.75, range: 3.6, damageType: 'physical', targets: 'ground', crit: 0.05, critMult: 2, params: { breach: 1 }, slots: ALL, flavor: 'A heavy bore on a squat iron carriage. Slow, loud and final.' },
  gatling: { name: 'Gatling', behavior: 'projectile', placement: 'off', footprint: { w: 1, h: 1 }, cost: 45, buildDays: 2, unlockMonth: 0, hp: 90, armor: 0.05, damage: 5, fireRate: 6, range: 3.0, damageType: 'physical', targets: 'both', crit: 0.03, critMult: 2, params: { sure: 1 }, slots: ALL, flavor: 'Six barrels and a crank boy who never sleeps.' },
  mortar: { name: 'Mortar', behavior: 'projectile', placement: 'off', footprint: { w: 1.4, h: 1.4 }, cost: 75, buildDays: 4, unlockMonth: 1, hp: 110, armor: 0.1, damage: 36, fireRate: 0.45, range: 5.2, minRange: 1.4, damageType: 'explosive', targets: 'ground', splash: 1.1, crit: 0.03, critMult: 2, params: { deep: 1 }, slots: ALL, flavor: 'Lobs a fat shell over the wall. Cannot see the sky.' },
  arc: { name: 'Arc Tower', behavior: 'chain', placement: 'off', footprint: { w: 1, h: 1 }, cost: 70, buildDays: 3, unlockMonth: 1, hp: 90, armor: 0.05, damage: 24, fireRate: 0.9, range: 3.0, damageType: 'electric', targets: 'both', chain: 3, chainRange: 1.8, crit: 0.03, critMult: 2, params: { conduct: 0.6 }, slots: ALL, flavor: 'Copper coils that hum a hymn before they strike.' },
  frost: { name: 'Frost Emitter', behavior: 'pulse', placement: 'off', footprint: { w: 1, h: 1 }, cost: 55, buildDays: 3, unlockMonth: 0, hp: 100, armor: 0.05, damage: 3, fireRate: 1, range: 2.4, damageType: 'frost', targets: 'both', slow: 0.4, slowDuration: 1.5, params: { chill: 1 }, slots: ALL, flavor: 'Breathes the cold of the deep mines over the road.' },
  sniper: { name: 'Sniper', behavior: 'projectile', placement: 'off', footprint: { w: 0.9, h: 0.9 }, cost: 95, buildDays: 5, unlockMonth: 3, hp: 70, armor: 0, damage: 85, fireRate: 0.32, range: 7.5, damageType: 'physical', targets: 'both', crit: 0.3, critMult: 2.5, slots: ALL, flavor: 'A long rifle on a tripod, aimed by a patient eye.' },
  antiair: { name: 'Anti-air', behavior: 'projectile', placement: 'off', footprint: { w: 1.1, h: 1.1 }, cost: 55, buildDays: 3, unlockMonth: 0, hp: 100, armor: 0.1, damage: 22, fireRate: 2.2, range: 4.6, damageType: 'physical', targets: 'air', crit: 0.05, critMult: 2, slots: ALL, flavor: 'Twin flak barrels that only ever look up.' },
  wall: { name: 'Wall', behavior: 'barricade', placement: 'on', footprint: { w: 0.7, h: 0.7 }, cost: 20, buildDays: 1, unlockMonth: 0, hp: 320, armor: 0.2, damage: 0, fireRate: 0, range: 0.8, damageType: 'physical', targets: 'ground', slots: BARRICADE, flavor: 'Stacked stone and timber across the whole road.' },
  spiked: { name: 'Spiked Barrier', behavior: 'barricade', placement: 'on', footprint: { w: 0.7, h: 0.7 }, cost: 35, buildDays: 2, unlockMonth: 1, hp: 220, armor: 0.15, damage: 0, fireRate: 0, range: 0.8, damageType: 'physical', targets: 'ground', thorns: 10, slots: BARRICADE, flavor: 'Iron thorns that bite whatever pushes them.' },
  gate: { name: 'Gate', behavior: 'barricade', placement: 'on', footprint: { w: 0.7, h: 0.7 }, cost: 40, buildDays: 2, unlockMonth: 1, hp: 260, armor: 0.2, damage: 0, fireRate: 0, range: 0.8, damageType: 'physical', targets: 'ground', params: { siegeSlow: 0.5 }, slots: BARRICADE, flavor: 'A barred gate. Those hammering on it tire quickly.' },
  scarecrow: { name: 'Scarecrow Decoy', behavior: 'decoy', placement: 'on', footprint: { w: 0.7, h: 0.7 }, cost: 30, buildDays: 2, unlockMonth: 0, hp: 140, armor: 0, damage: 4, fireRate: 1.5, range: 2.0, damageType: 'physical', targets: 'ground', slots: ['weapon', 'plating', 'core'], flavor: 'A straw man with a pistol. Everyone hates him.' },
  tar: { name: 'Tar Launcher', behavior: 'tar', placement: 'off', footprint: { w: 1.2, h: 1 }, cost: 50, buildDays: 3, unlockMonth: 3, hp: 90, armor: 0.05, damage: 0, fireRate: 0.35, range: 3.5, damageType: 'physical', targets: 'ground', slow: 0.5, slowDuration: 7, splash: 1.2, slots: ALL, flavor: 'Spits black pitch onto the road. Deals no damage at all.' },
  magnet: { name: 'Magnet Crane', behavior: 'magnet', placement: 'off', footprint: { w: 1.6, h: 1.2 }, cost: 85, buildDays: 4, unlockMonth: 5, hp: 140, armor: 0.15, damage: 0, fireRate: 0.25, range: 3.2, damageType: 'physical', targets: 'both', params: { pull: 3 }, slots: ALL, flavor: 'Grabs the biggest brute in reach and hauls it back.' },
  bell: { name: 'Bell Tower', behavior: 'bell', placement: 'off', footprint: { w: 1, h: 1 }, cost: 65, buildDays: 3, unlockMonth: 3, hp: 90, armor: 0.05, damage: 0, fireRate: 0.25, range: 3.2, damageType: 'physical', targets: 'both', params: { buff: 0.5, buffTime: 4 }, slots: ALL, flavor: 'Each toll sets every crank and gear around it racing.' },
  mines: { name: 'Trapdoor Mine Layer', behavior: 'mines', placement: 'on', footprint: { w: 0.7, h: 0.7 }, cost: 60, buildDays: 3, unlockMonth: 5, hp: 100, armor: 0.1, damage: 70, fireRate: 0.25, range: 2.5, damageType: 'explosive', targets: 'ground', splash: 0.9, params: { maxMines: 6, passable: 1 }, slots: ALL, flavor: 'Buries hidden charges in the road. Nobody sees them coming.' },
  mirror: { name: 'Mirror Machine', behavior: 'mirror', placement: 'off', footprint: { w: 1, h: 1 }, cost: 70, buildDays: 3, unlockMonth: 6, hp: 90, armor: 0.05, damage: 14, fireRate: 1.0, range: 3.2, damageType: 'physical', targets: 'both', params: { copyRange: 1.8, copyPower: 0.7, copyMax: 55 }, slots: ALL, flavor: 'Silvered panes that copy whatever burns beside them.' },
  // On its own, with no ladder: one very dear gun that starts a wave weaker than its price and ends it far stronger.
  tally: { name: 'Tally Gun', behavior: 'projectile', placement: 'off', footprint: { w: 1.5, h: 1.3 }, cost: 4000, buildDays: 7, unlockMonth: 11, hp: 900, armor: 0.15, damage: 700, fireRate: 1.5, range: 5, damageType: 'physical', targets: 'both', crit: 0.05, critMult: 2, params: { tally: 0.1 }, slots: ALL, flavor: 'An abacus sits on its breech. Every body moves a bead, every bead adds weight.' },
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
  { id: 'long_cannon', name: 'Long Cannon', family: 'cannon', delay: 2, mul: { damage: 3, range: 1.35, fireRate: 0.8, hp: 1.6, cost: 3.3 }, set: { params: { far: 0.6 }, buildDays: 4 }, flavor: 'A longer barrel that reaches the far bends.' },
  { id: 'twin_cannon', name: 'Twin Cannon', family: 'cannon', delay: 5, mul: { damage: 5, fireRate: 1.3, range: 1.1, hp: 3, cost: 10 }, set: { params: { both: 3 }, buildDays: 5, footprint: { w: 1.6, h: 1.2 } }, flavor: 'Two bores, five times the bite, all of the noise.' },
  { id: 'siege_bombard', name: 'Siege Bombard', family: 'cannon', delay: 10, mul: { fireRate: 0.5, range: 1.35, hp: 10, cost: 40 }, set: { params: { held: 0.6 }, damage: 800, splash: 1.7, buildDays: 7, footprint: { w: 1.6, h: 1.6 } }, flavor: 'Built for castle walls. Best aimed at a crowd in front of yours.' },
  // Gatling
  { id: 'rotary_gun', name: 'Rotary Gun', family: 'gatling', delay: 2, mul: { damage: 2.2, fireRate: 1.35, range: 0.95, hp: 1.5, cost: 3.2 }, set: { params: { spin: 0.8, spinTime: 6 }, buildDays: 3 }, flavor: 'Faster spin, heavier belt, shorter reach.' },
  { id: 'heavy_gatling', name: 'Heavy Gatling', family: 'gatling', delay: 5, mul: { damage: 3.6, range: 1.2, hp: 3.5, cost: 10.5 }, set: { params: { crack: 0.01 }, footprint: { w: 1.3, h: 1.3 }, buildDays: 5 }, flavor: 'Bigger rounds that chew through plate.' },
  { id: 'flak_gatling', name: 'Flak Gatling', family: 'gatling', delay: 8, mul: { damage: 12, range: 1.5, hp: 5, cost: 16 }, set: { params: { wings: 0.5 }, splash: 0.8, targets: 'air', buildDays: 5 }, flavor: 'Bursting rounds for the sky only.' },
  // Mortar
  { id: 'heavy_mortar', name: 'Heavy Mortar', family: 'mortar', delay: 3, mul: { damage: 2.5, fireRate: 0.8, splash: 1.25, hp: 1.6, cost: 3.5 }, set: { params: { crater: 0.3, craterTime: 3 }, buildDays: 5 }, flavor: 'One shell, one crater.' },
  { id: 'scatter_mortar', name: 'Scatter Mortar', family: 'mortar', delay: 6, mul: { damage: 0.92, fireRate: 2.25, splash: 0.9, hp: 3, cost: 10 }, set: { params: { shells: 3 }, buildDays: 6 }, flavor: 'Small shells, many of them.' },
  { id: 'incendiary_mortar', name: 'Incendiary Mortar', family: 'mortar', delay: 9, mul: { damage: 8.1, splash: 1.5, range: 1.1, hp: 8, cost: 32 }, set: { params: { pyre: 120, pyreTime: 5 }, burn: 120, damageType: 'fire', buildDays: 7 }, flavor: 'Shells full of oil. The road burns after.' },
  // Arc
  { id: 'storm_coil', name: 'Storm Coil', family: 'arc', delay: 3, mul: { damage: 1.25, range: 1.1, hp: 1.6, cost: 4.1 }, set: { params: { surge: 0.15 }, chain: 5, chainRange: 2.2 }, flavor: 'Lightning that leaps far and spreads thin.' },
  { id: 'lance_coil', name: 'Lance Coil', family: 'arc', delay: 6, mul: { damage: 12, fireRate: 0.75, range: 1.35, hp: 3, cost: 10 }, set: { params: { charge: 3, chargeTime: 5 }, chain: 1, buildDays: 5 }, flavor: 'One focused bolt. Barely jumps.' },
  { id: 'static_net', name: 'Static Net', family: 'arc', delay: 10, mul: { damage: 7.5, fireRate: 1.2, range: 1.3, hp: 9, cost: 34 }, set: { params: { mute: 2 }, slow: 0.35, slowDuration: 1.2, chain: 6, chainRange: 2.2, buildDays: 7 }, flavor: 'Leaves its victims twitching and slow.' },
  // Frost
  { id: 'cold_snap', name: 'Cold Snap', family: 'frost', delay: 3, mul: { damage: 4, slow: 1.25, range: 0.9, hp: 1.6, cost: 2.8 }, set: { params: { freeze: 5, freezeTime: 0.8 } }, flavor: 'Deeper cold over a smaller patch.' },
  { id: 'glacier_engine', name: 'Glacier Engine', family: 'frost', delay: 6, mul: { damage: 8, slow: 1.13, range: 1.5, hp: 4, cost: 10.5 }, set: { params: { numb: 0.4 }, footprint: { w: 1.5, h: 1.5 }, buildDays: 5 }, flavor: 'A great humming block of rime.' },
  { id: 'shatter_emitter', name: 'Shatter Emitter', family: 'frost', delay: 9, mul: { damage: 24, slow: 1, range: 1.25, hp: 9, cost: 34 }, set: { params: { brittle: 0.25, crack: 0.02 }, buildDays: 7 }, flavor: 'Cold enough to crack armor plates.' },
  // Sniper
  { id: 'marksman_nest', name: 'Marksman Nest', family: 'sniper', delay: 3, mul: { damage: 1.7, fireRate: 1.6, hp: 1.6, cost: 3.2 }, set: { params: { prey: 0.5 }, crit: 0.4 }, flavor: 'Quicker hands, heavier rounds.' },
  { id: 'railgun', name: 'Railgun', family: 'sniper', delay: 7, mul: { damage: 11.8, fireRate: 0.7, hp: 3, cost: 11 }, set: { params: { pierce: 4 }, buildDays: 7 }, flavor: 'A slug that goes through a whole column.' },
  { id: 'spotter_tower', name: 'Spotter Tower', family: 'sniper', delay: 11, mul: { range: 1.1, fireRate: 2, damage: 12.3, hp: 8, cost: 21 }, set: { params: { mark: 0.5, markTime: 4 }, buildDays: 7 }, flavor: 'Marks targets so everyone else hits harder.' },
  // Anti-air
  { id: 'skyhook', name: 'Skyhook', family: 'antiair', delay: 3, mul: { damage: 9, fireRate: 0.4, range: 1.2, hp: 1.6, cost: 3 }, set: { params: { reel: 2 } }, flavor: 'A harpoon gun for the big fliers.' },
  { id: 'flak_battery', name: 'Flak Battery', family: 'antiair', delay: 7, mul: { damage: 5.5, hp: 3.5, cost: 9 }, set: { params: { crash: 260 }, splash: 1, footprint: { w: 1.5, h: 1.2 }, buildDays: 5 }, flavor: 'Fills the air with burning iron.' },
  { id: 'dual_purpose', name: 'Dual-purpose Gun', family: 'antiair', delay: 10, mul: { damage: 11, range: 1.1, hp: 8, cost: 36 }, set: { params: { swap: 0.6 }, targets: 'both', buildDays: 7 }, flavor: 'Looks up and down, and means it both ways.' },
  // Wall
  { id: 'stone_wall', name: 'Stone Wall', family: 'wall', delay: 3, mul: { hp: 4, cost: 5 }, set: { params: { masons: 0.5 }, buildDays: 2, armor: 0.3 }, flavor: 'Proper masonry. Takes a week of hammering.' },
  { id: 'palisade', name: 'Palisade', family: 'wall', delay: 0, mul: { hp: 0.5, cost: 0.5 }, set: { params: { deathBlast: 40 } }, flavor: 'Sharpened logs. Cheap, quick, flimsy.' },
  { id: 'iron_bulwark', name: 'Iron Bulwark', family: 'wall', delay: 12, mul: { hp: 28, cost: 35 }, set: { params: { plated: 0.6 }, buildDays: 4, armor: 0.45 }, flavor: 'Riveted plate across the road.' },
  // Spiked
  { id: 'thornrow', name: 'Thornrow', family: 'spiked', delay: 3, mul: { thorns: 3.5, hp: 1.5, cost: 3.2 }, set: { params: { bleed: 15 } }, flavor: 'More spikes than wall.' },
  { id: 'caltrop_fence', name: 'Caltrop Fence', family: 'spiked', delay: 5, mul: { thorns: 4.5, hp: 4, cost: 7 }, set: { buildDays: 3, params: { trailSlow: 0.45 } }, flavor: 'Those who pass it limp for a while.' },
  { id: 'blade_wheel', name: 'Blade Wheel', family: 'spiked', delay: 8, mul: { thorns: 18, hp: 11, cost: 24 }, set: { params: { sweep: 1.1 }, buildDays: 4, armor: 0.3 }, flavor: 'A spinning wheel of hooks across the road.' },
  // Gate
  { id: 'portcullis', name: 'Portcullis', family: 'gate', delay: 4, mul: { hp: 4, cost: 5 }, set: { params: { slam: 2, slamEvery: 20, siegeSlow: 0.6 }, armor: 0.3, buildDays: 3 }, flavor: 'Iron teeth that drop shut.' },
  { id: 'sluice_gate', name: 'Sluice Gate', family: 'gate', delay: 7, mul: { hp: 9, cost: 12 }, set: { params: { wash: 3, washEvery: 12, siegeSlow: 0.5, flood: 0.5 }, buildDays: 3 }, flavor: 'Opens a flood behind the attackers when hit.' },
  { id: 'bell_gate', name: 'Bell Gate', family: 'gate', delay: 11, mul: { hp: 20, cost: 28 }, set: { params: { siegeSlow: 0.6, alarm: 0.6 }, armor: 0.35, buildDays: 4 }, flavor: 'Rings when struck; nearby machines answer faster.' },
  // Scarecrow
  { id: 'straw_knight', name: 'Straw Knight', family: 'scarecrow', delay: 3, mul: { hp: 5, damage: 4, cost: 4.5 }, set: { params: { rises: 1 }, armor: 0.2 }, flavor: 'A scarecrow in a dented breastplate.' },
  { id: 'powder_dummy', name: 'Powder Dummy', family: 'scarecrow', delay: 6, mul: { hp: 7, damage: 4, cost: 8 }, set: { params: { deathBlast: 1200 } }, flavor: 'Stuffed with powder. Smash it and see.' },
  { id: 'hanged_jester', name: 'Hanged Jester', family: 'scarecrow', delay: 9, mul: { damage: 40, hp: 26, range: 1.3, cost: 28 }, set: { params: { laugh: 1.8, laughEvery: 6, taunt: 2 }, armor: 0.2, buildDays: 4 }, flavor: 'Its laugh draws enemies off the road.' },
  // Tar
  { id: 'pitch_cannon', name: 'Pitch Cannon', family: 'tar', delay: 3, mul: { fireRate: 1.5, slow: 1.1, splash: 1.2, hp: 1.6, cost: 2.8 }, set: { params: { mire: 1 } }, flavor: 'Thicker tar, bigger barrels.' },
  { id: 'oil_sprayer', name: 'Oil Sprayer', family: 'tar', delay: 6, mul: { fireRate: 1.8, slow: 1.1, splash: 1.4, range: 1.2, hp: 3, cost: 8.4 }, set: { params: { oil: 1.5, blaze: 30 } }, flavor: 'Slick oil. Burning enemies in it take far more.' },
  { id: 'glue_mortar', name: 'Glue Mortar', family: 'tar', delay: 10, mul: { fireRate: 0.8, slow: 1.1, range: 1.9, splash: 1.8, hp: 8, cost: 30 }, set: { params: { glue: 1.2 }, minRange: 1.5, slowDuration: 7, buildDays: 5 }, flavor: 'Lobs glue a long way.' },
  // Magnet
  { id: 'grapple_crane', name: 'Grapple Crane', family: 'magnet', delay: 3, mul: { fireRate: 1.8, hp: 1.6, cost: 2.8 }, set: { damage: 200, params: { rip: 0.12, pull: 2.5 } }, flavor: 'The same haul, twice as often, and none too gently.' },
  { id: 'lodestone_engine', name: 'Lodestone Engine', family: 'magnet', delay: 8, mul: { fireRate: 1.7, range: 1.4, hp: 4, cost: 9 }, set: { damage: 420, params: { haul: 1.3, pull: 7 }, buildDays: 6 }, flavor: 'Drags a giant halfway back to its lair.' },
  { id: 'crusher_crane', name: 'Crusher Crane', family: 'magnet', delay: 11, mul: { fireRate: 2.4, range: 1.2, hp: 9, cost: 25 }, set: { damage: 2200, splash: 1.5, params: { squeeze: .2, pull: 3 }, buildDays: 7 }, flavor: 'Lifts, squeezes, drops.' },
  // Bell
  { id: 'carillon', name: 'Carillon', family: 'bell', delay: 4, mul: { range: 1.35, fireRate: 1.5, hp: 1.6, cost: 3.6 }, set: { params: { rouse: 1, buff: 0.6, buffTime: 3 } }, flavor: 'Many bells, a wider song.' },
  { id: 'war_drum', name: 'War Drum', family: 'bell', delay: 7, mul: { range: 1.1, fireRate: 1.2, hp: 3, cost: 12 }, set: { params: { buff: 0.5, buffTime: 3.5, dmgBuff: 0.5 }, buildDays: 5 }, flavor: 'Drums that make every gunner hit harder.' },
  { id: 'chime_of_haste', name: 'Chime of Haste', family: 'bell', delay: 10, mul: { range: 1.03, fireRate: 2, hp: 8, cost: 32 }, set: { params: { reload: 0.5, buff: 1, buffTime: 2.1 }, buildDays: 6 }, flavor: 'A quick bright chime for close neighbors.' },
  // Mines
  { id: 'claymore_layer', name: 'Claymore Layer', family: 'mines', delay: 4, mul: { damage: 4, fireRate: 1, splash: 1.2, hp: 1.6, cost: 3.5 }, set: { params: { knock: 0.8, maxMines: 5, passable: 1 } }, flavor: 'Fewer mines, bigger bangs.' },
  { id: 'frost_mine_layer', name: 'Frost Mine Layer', family: 'mines', delay: 7, mul: { damage: 6.3, fireRate: 1.5, splash: 1.3, hp: 3, cost: 11 }, set: { damageType: 'frost', slow: 0.6, slowDuration: 4, params: { freezeTime: 0.7, maxMines: 8, passable: 1 }, buildDays: 5 }, flavor: 'Mines that freeze whatever they do not burst.' },
  { id: 'tremor_layer', name: 'Tremor Layer', family: 'mines', delay: 10, mul: { damage: 17, fireRate: 2, splash: 1.5, hp: 8, cost: 34 }, set: { params: { rumble: 2.5, maxMines: 12, passable: 1 }, buildDays: 7 }, flavor: 'A string of charges along the road that shakes the hills.' },
  // Mirror: copyMax is the most damage a second it can throw back.
  { id: 'prism_array', name: 'Prism Array', family: 'mirror', delay: 4, mul: { damage: 5, hp: 3, cost: 8 }, set: { params: { shells: 2, copyRange: 2.8, copyPower: 0.55, copyMax: 130 }, buildDays: 5 }, flavor: 'Copies from farther away, and brighter.' },
  { id: 'twin_mirror', name: 'Twin Mirror', family: 'mirror', delay: 8, mul: { damage: 12, fireRate: 1.3, hp: 8, cost: 32 }, set: { params: { whole: 1, copyRange: 2.2, copyPower: 1, copyMax: 1200 }, buildDays: 7 }, flavor: 'A near-perfect copy, at a price.' },
  { id: 'cracked_mirror', name: 'Cracked Mirror', family: 'mirror', delay: 2, mul: { cost: 0.715 }, set: { params: { glint: 0.2, copyRange: 1.5, copyPower: 0.45, copyMax: 25 } }, flavor: 'A cheap pane with a split down the middle.' },
  // Catapult
  { id: 'carrion_sling', name: 'Carrion Sling', family: 'catapult', delay: 4, mul: { fireRate: 2, hp: 1.6, cost: 3 }, set: { splash: 1, params: { sick: 0.25, rotTime: 8, rotDrop: 0.8 } }, flavor: 'Smaller rot, thrown more often.' },
  { id: 'plague_trebuchet', name: 'Plague Trebuchet', family: 'catapult', delay: 8, mul: { range: 1.6, fireRate: 1.3, hp: 3, cost: 10.9 }, set: { splash: 2.4, params: { rotJump: 1.5, rotTime: 14, rotDrop: 1.3 }, buildDays: 5 }, flavor: 'A whole cart of spoiled harvest, flung far.' },
  { id: 'gilded_rot', name: 'Gilded Rot Catapult', family: 'catapult', delay: 12, mul: { range: 1.3, fireRate: 1.4, hp: 6, cost: 26 }, set: { splash: 1.8, params: { rotTime: 12, rotDrop: 1, rotGold: 8 }, buildDays: 6 }, flavor: 'Rotten fruit and fool\'s gold. Kills pay out.' },
];

/** Numbers that read well in the shop: whole from 10 up, in tens from 100 up. */
const tidy = (v: number): number => (v < 10 ? +v.toFixed(1) : v < 100 ? Math.round(v) : Math.round(v / 10) * 10);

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
  if (m.damage) def.damage = tidy(def.damage * m.damage);
  if (m.fireRate) def.fireRate = +(def.fireRate * m.fireRate).toFixed(2);
  if (m.range) def.range = +(def.range * m.range).toFixed(1);
  if (m.hp) def.hp = Math.round((def.hp * m.hp) / 10) * 10;
  if (m.cost) def.cost = tidy(def.cost * m.cost);
  if (m.splash && def.splash) def.splash = +(def.splash * m.splash).toFixed(1);
  if (m.slow && def.slow) def.slow = +(Math.round(Math.min(0.8, def.slow * m.slow) * 20) / 20).toFixed(2);
  if (m.thorns && def.thorns) def.thorns = +(def.thorns * m.thorns).toFixed(1);
  Object.assign(def, structuredClone(v.set ?? {}));
  if (v.set?.params) def.params = { ...(rest.params ?? {}), ...v.set.params };
  out.push(def);
}
out.push(...structuredClone(PLAN_BUILDINGS));
for (const d of out) d.buildDays *= BUILD_TIME;

writeFileSync(new URL('../src/data/machines.json', import.meta.url), JSON.stringify(out, null, 1));
console.log(`wrote ${out.length} machines`);

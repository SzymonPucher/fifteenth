// How an enemy is told about: its numbers, what it does, what hurts it, and its small picture. Used wherever the
// interface shows one.
import { L } from '../i18n';
import { oddNum } from '../core/battle/oddities';
import { enemyDef } from '../core/content';
import type { DamageType, EnemyDef } from '../core/types';
import { esc, img } from './html';

const share = (v: number): string => `${Math.round(v * 100)}%`;
type Tell = (n: (k: string, or?: number) => number, d: EnemyDef) => string;

/** One sentence for each ability. */
const DOES: Record<string, Tell> = {
  shieldFirstHit: () => L('Blocks the first hit from each machine.', 'Blokuje pierwszy cios każdej maszyny.'),
  dodge: (n) => L(`Dodges ${share(n('dodge', 0.2))} of hits.`, `Uchyla się przed ${share(n('dodge', 0.2))} ciosów.`),
  burnImmune: () => L('Does not burn.', 'Nie płonie.'),
  burnAura: (n) => L(`Scorches machines it passes for ${n('auraDps', 6)}/s.`, `Przypala mijane maszyny: ${n('auraDps', 6)}/s.`),
  deathBlast: (n) => L(`Bursts when it dies: ${n('blast', 15)} to machines nearby.`, `Wybucha po śmierci: ${n('blast', 15)} dla pobliskich maszyn.`),
  mossAura: (n) => L(`Machines near it fire ${share(n('machineSlow', 0.2))} slower.`, `Pobliskie maszyny strzelają o ${share(n('machineSlow', 0.2))} wolniej.`),
  freezeAura: (n) => L(`Its cold makes machines near it fire ${share(n('machineSlow', 0.2))} slower.`, `Od jego chłodu pobliskie maszyny strzelają o ${share(n('machineSlow', 0.2))} wolniej.`),
  burrow: (n) => L(`Digs in for ${n('burrowTime', 3)} s at a time.`, `Zakopuje się co jakiś czas na ${n('burrowTime', 3)} s.`),
  blindOnDeath: (n) => L(`Blinds machines for ${n('blindTime', 2)} s when it dies.`, `Ginąc, oślepia maszyny na ${n('blindTime', 2)} s.`),
  reflect: (n) => L(`Sends ${share(n('reflect', 0.3))} of the damage back.`, `Odbija ${share(n('reflect', 0.3))} obrażeń.`),
  timerReset: (n) => L(`Holds up machines nearby for ${n('resetTime', 2)} s when it dies.`, `Ginąc, wstrzymuje pobliskie maszyny na ${n('resetTime', 2)} s.`),
  choirHeal: () => L('Heals its own kind.', 'Leczy swoich.'),
  hasteAura: (n) => L(`Those around it walk ${share(n('haste', 0.25))} faster.`, `Ci wokół idą o ${share(n('haste', 0.25))} szybciej.`),
  leechBite: () => L('Bites machines it passes and blunts their armor-piercing.', 'Gryzie mijane maszyny i odbiera im przebicie pancerza.'),
  spillCorpses: (n) => L(`Lets out ${n('corpses', 4)} corpses when it dies.`, `Po śmierci wypuszcza trupy: ${n('corpses', 4)}.`),
  spit: (n) => L(`Spits at machines for ${n('spit')}${n('jam') ? `, jams them for ${n('jam')} s` : ''}${n('blind') ? `, blinds them for ${n('blind')} s` : ''}.`, `Pluje w maszyny za ${n('spit')}${n('jam') ? `, zacina je na ${n('jam')} s` : ''}${n('blind') ? `, oślepia je na ${n('blind')} s` : ''}.`),
  breath: (n) => L(`Breathes on every machine in front of it for ${n('breath')}.`, `Zieje na wszystkie maszyny przed sobą za ${n('breath')}.`),
  brood: (n, d) => L(`Lets out ${name(d)} on the way, up to ${n('broodMax')}.`, `Po drodze wypuszcza do ${n('broodMax')} takich: ${name(d)}.`),
  spill: (n, d) => L(`When it dies, out come: ${n('count')} × ${name(d)}.`, `Po śmierci wychodzą z niego: ${n('count')} × ${name(d)}.`),
  enrage: (n) => L(`Below ${share(n('rageAt'))} HP it runs ${share(n('rage'))} faster.`, `Poniżej ${share(n('rageAt'))} HP biegnie o ${share(n('rage'))} szybciej.`),
  charge: () => L('Breaks into a sprint every few seconds.', 'Co kilka sekund rusza sprintem.'),
  regen: (n) => L(`Heals ${share(n('regen'))} of its HP a second unless it burns, freezes or is stunned.`, `Leczy ${share(n('regen'))} HP na sekundę, chyba że płonie, marznie albo jest ogłuszony.`),
  molt: (n) => L(`Drops its armor at ${share(n('moltAt'))} HP and runs.`, `Przy ${share(n('moltAt'))} HP zrzuca pancerz i rzuca się biegiem.`),
  ward: (n) => L(`A shell takes the first damage for it, as much as ${share(n('ward'))} of its HP.`, `Skorupa przyjmuje za niego pierwsze obrażenia, równe ${share(n('ward'))} jego HP.`),
  wardAura: (n) => L(`Those around it take ${share(n('guard'))} less.`, `Ci wokół obrywają o ${share(n('guard'))} słabiej.`),
  veilAura: (n) => L(`Those around it are hard to see: ${share(n('veil'))} of hits miss.`, `Tych wokół ledwo widać: ${share(n('veil'))} ciosów chybia.`),
  mend: (n) => L(`Heals those around it every ${n('mendEvery')} s.`, `Leczy tych wokół co ${n('mendEvery')} s.`),
  rally: (n) => L(`Its death drives the others on, ${share(n('rally'))} faster for ${n('rallyTime')} s.`, `Jego śmierć popędza resztę: o ${share(n('rally'))} szybciej przez ${n('rallyTime')} s.`),
  scavenge: () => L('Grows on every death near it.', 'Rośnie na każdej śmierci w pobliżu.'),
  rise: (n) => L(`Gets up once with ${share(n('rise'))} HP, unless fire or a blast finished it.`, `Raz wstaje z ${share(n('rise'))} HP, chyba że dobił go ogień albo wybuch.`),
  bomb: (n) => L(`Blows up at the first wall for ${n('bomb')}.`, `Wybucha przy pierwszym murze za ${n('bomb')}.`),
  vault: (n) => L(n('vaults') > 1 ? `Jumps over the first ${n('vaults')} walls.` : 'Jumps over the first wall.', n('vaults') > 1 ? `Przeskakuje pierwsze mury: ${n('vaults')}.` : 'Przeskakuje pierwszy mur.'),
  blink: () => L('Vanishes and comes out farther down the road.', 'Znika i wychodzi dalej na drodze.'),
  purse: (n) => L(`Drops ${n('purse')} extra gold.`, `Zostawia dodatkowo ${n('purse')} złota.`),
  wind: () => L('Fast at first, slower the farther it gets.', 'Szybki na początku, im dalej, tym wolniejszy.'),
  taunt: () => L('Machines cannot look away from it.', 'Maszyny nie mogą oderwać od niego wzroku.'),
  // Bosses only, by phase
  grab: (n) => L(`Grabs the nearest machine every ${n('grabEvery', 8)} s: ${n('grabDamage', 30)} damage, stunned for ${n('grabStun', 2.5)} s.`, `Co ${n('grabEvery', 8)} s chwyta najbliższą maszynę: ${n('grabDamage', 30)} obrażeń i ogłuszenie na ${n('grabStun', 2.5)} s.`),
  spores: (n) => L(`Lobs a spore bomb at a machine every ${n('sporeEvery', 5)} s, ${n('sporeDamage', 25)} to all around it.`, `Co ${n('sporeEvery', 5)} s rzuca w maszynę bombę zarodników: ${n('sporeDamage', 25)} dla wszystkich wokół niej.`),
  shards: (n) => L(`Sheds glass every ${n('shardEvery', 4)} s, ${n('shardDamage', 18)} to every machine near it.`, `Co ${n('shardEvery', 4)} s sypie szkłem: ${n('shardDamage', 18)} dla każdej maszyny w pobliżu.`),
  summon: (n) => L(`Calls ${n('summonCount', 2)} × ${enemyDef('hollow_choir').name} every ${n('summonEvery', 10)} s until its bell breaks. The bell lasts ${n('bellHp')} HP and takes ${share(n('bellShare', 0.3))} of every hit as well.`, `Co ${n('summonEvery', 10)} s wzywa ${n('summonCount', 2)} × ${enemyDef('hollow_choir').name}, póki nie pęknie jego dzwon. Dzwon ma ${n('bellHp')} HP i też obrywa: ${share(n('bellShare', 0.3))} każdego ciosu.`),
  summonMites: (n) => L(`Below half its HP it calls ${n('miteCount', 4)} × ${enemyDef('sporecap_mite').name} every ${n('miteEvery', 6)} s.`, `Poniżej połowy HP co ${n('miteEvery', 6)} s wzywa ${n('miteCount', 4)} × ${enemyDef('sporecap_mite').name}.`),
};
const name = (d: EnemyDef): string => (d.spawn ? enemyDef(d.spawn).name : '');

/** Each ability in a few words, to pick it from a list. `phaseReflect` stands for the damage a boss throws back, phase by phase. */
const ABILITY_NAMES: Record<string, [string, string]> = {
  shieldFirstHit: ['Blocks first hits', 'Blokuje pierwsze ciosy'], dodge: ['Dodges', 'Uchyla się'], burnImmune: ['Does not burn', 'Nie płonie'],
  burnAura: ['Scorches machines', 'Przypala maszyny'], deathBlast: ['Bursts when it dies', 'Wybucha po śmierci'], mossAura: ['Slows machines', 'Spowalnia maszyny'],
  freezeAura: ['Chills machines', 'Wychładza maszyny'], burrow: ['Digs in', 'Zakopuje się'], blindOnDeath: ['Blinds machines when it dies', 'Ginąc, oślepia maszyny'],
  reflect: ['Reflects damage', 'Odbija obrażenia'], leechBite: ['Bites machines', 'Gryzie maszyny'], hasteAura: ['Speeds up others', 'Przyspiesza innych'],
  timerReset: ['Holds up machines when it dies', 'Ginąc, wstrzymuje maszyny'], choirHeal: ['Heals its own kind', 'Leczy swoich'], spillCorpses: ['Lets out corpses', 'Wypuszcza trupy'],
  spit: ['Spits at machines', 'Pluje w maszyny'], breath: ['Breathes on machines', 'Zieje na maszyny'], brood: ['Lets others out on the way', 'Wypuszcza innych po drodze'],
  spill: ['Lets others out when it dies', 'Wypuszcza innych po śmierci'], enrage: ['Runs when wounded', 'Ranny przyspiesza'], charge: ['Sprints', 'Rusza sprintem'],
  regen: ['Heals itself', 'Leczy się'], molt: ['Drops its armor', 'Zrzuca pancerz'], ward: ['Has a shell', 'Ma skorupę'], wardAura: ['Shields others', 'Osłania innych'],
  veilAura: ['Hides others', 'Ukrywa innych'], mend: ['Heals others', 'Leczy innych'], rally: ['Its death drives others on', 'Jego śmierć popędza innych'],
  scavenge: ['Grows on deaths', 'Rośnie na śmierciach'], rise: ['Gets up again', 'Wstaje z martwych'], bomb: ['Blows up at walls', 'Wybucha przy murach'],
  vault: ['Jumps over walls', 'Przeskakuje mury'], blink: ['Vanishes', 'Znika'], purse: ['Carries gold', 'Niesie złoto'], wind: ['Winds down', 'Zwalnia po drodze'],
  taunt: ['Draws fire', 'Ściąga ogień na siebie'], grab: ['Grabs machines', 'Chwyta maszyny'], spores: ['Lobs spore bombs', 'Rzuca bomby zarodników'],
  shards: ['Sheds glass', 'Sypie szkłem'], summon: ['Calls a choir', 'Wzywa chór'], summonMites: ['Calls mites', 'Wzywa roztocza'],
  phaseReflect: ['Throws back one kind of damage', 'Odrzuca jeden rodzaj obrażeń'],
};
export const abilityName = (a: string): string => L(...ABILITY_NAMES[a]);

/** All it can do, a boss in any of its phases. */
export const abilitiesOf = (d: EnemyDef): string[] =>
  [...new Set([...d.abilities, ...(d.phases ?? []).flatMap((p) => [...p.abilities, ...(p.reflect ? ['phaseReflect'] : [])])])];

export const KINDS: Record<DamageType, [string, string]> = {
  physical: ['shots', 'pociski'], explosive: ['blasts', 'wybuchy'], electric: ['electricity', 'prąd'], fire: ['fire', 'ogień'], frost: ['frost', 'mróz'],
};
function list(d: EnemyDef, weak: boolean): string {
  return Object.entries(d.takes ?? {}).filter(([, v]) => (weak ? v > 1 : v < 1)).map(([k, v]) => `${L(...KINDS[k as DamageType])} ×${v}`).join(', ');
}
const weakness = (d: EnemyDef): string => {
  const weak = list(d, true);
  const hard = list(d, false);
  return `${weak ? `<span class="good">${L('Weak to', 'Słaby na')}: ${weak}</span>` : ''}${weak && hard ? ' · ' : ''}${hard ? `<span class="bad">${L('Resists', 'Odporny na')}: ${hard}</span>` : ''}`;
};

/** What it does, in a sentence for each trick. */
export function enemyTricks(d: EnemyDef): string {
  const n = (k: string, or?: number): number => d.params?.[k] ?? or ?? oddNum(d, k) ?? 0;
  const tell = (list: string[]): string[] => list.map((a) => DOES[a]?.(n, d) ?? '').filter(Boolean);
  // A boss changes as it weakens: what each phase adds.
  const phases = (d.phases ?? []).map((p, i) => {
    const was = d.phases![i - 1];
    const fresh = p.abilities.filter((a) => !was?.abilities.includes(a));
    const news = tell(fresh);
    const faster = (p.speedMult ?? 1) / (was?.speedMult ?? 1) - 1;
    if (faster > 0) news.push(L(`It moves ${share(faster)} faster.`, `Idzie o ${share(faster)} szybciej.`));
    if (!news.length) return '';
    // The mites are called from a point of their own, which their sentence names.
    return `${i && !fresh.includes('summonMites') ? `${below(i)}: ` : ''}${news.join(' ')}`;
  });
  const back = (d.phases ?? []).flatMap((p, i) => (p.reflect ? [`${L(...KINDS[p.reflect])}${i ? ` (${L('below', 'poniżej')} ${PHASE_AT[i]} HP)` : ''}`] : []));
  if (back.length) phases.push(L(`Lets through only a quarter of one kind of damage and throws some of it back: ${back.join(', ')}.`, `Przepuszcza tylko ćwierć jednego rodzaju obrażeń, a część odrzuca: ${back.join(', ')}.`));
  return [...tell(d.abilities), ...phases].filter(Boolean).join(' ');
}
/** Where a boss's phases begin, as in core/battle/damage.ts. */
const PHASE_AT = ['100%', '66%', '33%'];
const below = (phase: number): string => L(`Below ${PHASE_AT[phase]} HP`, `Poniżej ${PHASE_AT[phase]} HP`);

/** Abilities nothing is written about, for the tests. */
export const untold = (d: EnemyDef): string[] => abilitiesOf(d).filter((a) => (a !== 'phaseReflect' && !DOES[a]) || !ABILITY_NAMES[a]);

/** The lines under its name and numbers. */
export function enemyAbout(d: EnemyDef): string {
  const tricks = enemyTricks(d);
  const takes = weakness(d);
  return `${takes ? `<br>${takes}` : ''}${tricks ? `<div class="trick">${esc(tricks)}</div>` : '<br>'}<span class="muted">${esc(d.flavor)}</span>`;
}

export const enemyNumbers = (d: EnemyDef): string =>
  `${d.hp} HP · ${L('speed', 'prędkość')} ${d.speed} · ${L('armor', 'pancerz')} ${share(d.armor)}${d.flying ? L(' · flying', ' · lata') : ''}`;

export const enemyTip = (id: string): string => `<b>${esc(enemyDef(id).name)}</b><br>${enemyNumbers(enemyDef(id))}${enemyAbout(enemyDef(id))}`;

/** Everyone who comes to a town, as small pictures; the rest is in their tooltips. */
export const enemyFaces = (ids: string[]): string =>
  `<div class="faces">${ids.map((e) => `<span class="face" data-tip="enemy:${e}">${img(`enemy_${e}`).replace('<img ', '<img loading="lazy" ')}</span>`).join('')}</div>`;

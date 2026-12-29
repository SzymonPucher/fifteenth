// Words that stand in the data as ids and are also shown to the player.
import { L, lang } from './index';

const WORDS: Record<string, string> = {
  // rarities, said of an item (masculine) and of a plan
  common: 'pospolity', uncommon: 'niepospolity', rare: 'rzadki', epic: 'epicki', legendary: 'legendarny', mythic: 'mityczny',
  // item slots
  weapon: 'broń', core: 'rdzeń', plating: 'pancerz', sensor: 'czujnik', power: 'zasilanie', town: 'relikwia', relic: 'relikwia',
  // seasons
  winter: 'zima', spring: 'wiosna', summer: 'lato', autumn: 'jesień',
  // contract tiers
  starting: 'na start', advanced: 'zaawansowany',
  // ground that cannot be built on
  highground: 'wzniesieniu', rock: 'skale', water: 'wodzie', ice: 'lodzie', ridge: 'grani', gears: 'trybach', scrap: 'złomie',
  dune: 'wydmie', lava: 'lawie', mushrooms: 'grzybach', trees: 'drzewach', canyon: 'kanionie',
  ruins: 'ruinach', crystal: 'krysztale', reeds: 'trzcinach', snow: 'śniegu', bones: 'kościach', fog: 'mgle',
};

/** A data id as a word for the player. */
export const word = (id: string): string => (lang === 'pl' ? WORDS[id] ?? id : id === 'town' ? 'relic' : id);
export const Word = (id: string): string => {
  const w = word(id);
  return w.charAt(0).toUpperCase() + w.slice(1);
};

/** The short sign after a sum of gold. */
export const coin = (): string => L('g', ' zł');

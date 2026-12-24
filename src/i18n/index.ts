// Which language the game speaks. English is written in the code and the data; Polish sits beside it.
// Core code may import this, so it must not touch the page.
export type Lang = 'en' | 'pl';

export let lang: Lang = 'en';
export function setLang(l: Lang): void {
  lang = l;
}

/** The text in the chosen language. */
export const L = (en: string, pl: string): string => (lang === 'pl' ? pl : en);

/** The Polish form that goes with a number: 1 fala, 2 fale, 5 fal. */
export function forms(n: number, one: string, few: string, many: string): string {
  if (n === 1) return one;
  const d = Math.abs(n) % 10;
  const h = Math.abs(n) % 100;
  return d >= 2 && d <= 4 && (h < 12 || h > 14) ? few : many;
}

/** A number with its noun, in either language. */
export const count = (n: number, en: string, enMany: string, one: string, few: string, many: string): string =>
  `${n} ${lang === 'pl' ? forms(n, one, few, many) : n === 1 ? en : enMany}`;

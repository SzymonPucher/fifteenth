import { L } from '../i18n';
// Calendar: day 1 is January 1st of year 1. No leap years.

export type Season = 'winter' | 'spring' | 'summer' | 'autumn';

export const MONTH_LENGTHS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
export const MONTH_NAMES = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
];
export const MONTH_SHORT = MONTH_NAMES.map((m) => m.slice(0, 3));
const MIESIACE = ['styczeń', 'luty', 'marzec', 'kwiecień', 'maj', 'czerwiec', 'lipiec', 'sierpień', 'wrzesień', 'październik', 'listopad', 'grudzień'];
const MIESIACA = ['stycznia', 'lutego', 'marca', 'kwietnia', 'maja', 'czerwca', 'lipca', 'sierpnia', 'września', 'października', 'listopada', 'grudnia'];
const SKROTY = ['sty', 'lut', 'mar', 'kwi', 'maj', 'cze', 'lip', 'sie', 'wrz', 'paź', 'lis', 'gru'];

export const monthName = (m: number): string => L(MONTH_NAMES[m], MIESIACE[m]);
/** The day the wave comes in a month: "May 15th". */
export const fifteenth = (m: number): string => L(`${MONTH_NAMES[m]} 15th`, `15 ${MIESIACA[m]}`);
export const yearName = (y: number): string => `${L('Y', 'R')}${y}`;
export const DAYS_PER_YEAR = 365;
export const WAVE_DAY = 15;

export interface GameDate {
  year: number; // 1-based
  month: number; // 0-11
  day: number; // 1-based day of month
}

export function dateOf(dayIndex: number): GameDate {
  let d = dayIndex - 1;
  const year = Math.floor(d / DAYS_PER_YEAR) + 1;
  d %= DAYS_PER_YEAR;
  let month = 0;
  while (d >= MONTH_LENGTHS[month]) {
    d -= MONTH_LENGTHS[month];
    month++;
  }
  return { year, month, day: d + 1 };
}

export function dayIndexOf(date: GameDate): number {
  let idx = (date.year - 1) * DAYS_PER_YEAR;
  for (let m = 0; m < date.month; m++) idx += MONTH_LENGTHS[m];
  return idx + date.day;
}

export function seasonOf(month: number): Season {
  if (month === 11 || month <= 1) return 'winter';
  if (month <= 4) return 'spring';
  if (month <= 7) return 'summer';
  return 'autumn';
}

/** Months since the start, 0 for January of year 1. */
export function monthIndex(date: GameDate): number {
  return (date.year - 1) * 12 + date.month;
}

/** The day index of the next wave on or after the given day. */
export function nextWaveDay(dayIndex: number): number {
  const d = dateOf(dayIndex);
  if (d.day <= WAVE_DAY) return dayIndexOf({ ...d, day: WAVE_DAY });
  const nm = d.month === 11 ? { year: d.year + 1, month: 0 } : { year: d.year, month: d.month + 1 };
  return dayIndexOf({ ...nm, day: WAVE_DAY });
}

export function formatDate(date: GameDate): string {
  return L(`${MONTH_SHORT[date.month]} ${date.day}, ${yearName(date.year)}`, `${date.day} ${SKROTY[date.month]}, ${yearName(date.year)}`);
}

/** Middle month of each season, when seasonal bosses arrive. */
export function isBossMonth(month: number): boolean {
  return month === 0 || month === 3 || month === 6 || month === 9;
}

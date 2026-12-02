import { MONTH_NAMES, MONTH_SEASON } from '../data/seasons';
import type { Calendar } from './types';

export function isLeapYear(year: number): boolean {
  return (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;
}

export function daysInMonth(month: number, year: number): number {
  return [31, isLeapYear(year) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month];
}

export function createCalendar(month: number, year: number): Calendar {
  return { day: 1, month, year, season: MONTH_SEASON[month], monthIndex: 0 };
}

/** Returns true when a new month began. */
export function nextDay(cal: Calendar): boolean {
  cal.day += 1;
  if (cal.day > daysInMonth(cal.month, cal.year)) {
    cal.day = 1;
    cal.month += 1;
    if (cal.month > 11) {
      cal.month = 0;
      cal.year += 1;
    }
    cal.season = MONTH_SEASON[cal.month];
    cal.monthIndex += 1;
    return true;
  }
  return false;
}

export function dateLabel(cal: Pick<Calendar, 'day' | 'month' | 'year'>): string {
  return `${cal.day} ${MONTH_NAMES[cal.month]}, Year ${cal.year}`;
}

export function monthLabel(month: number, year: number): string {
  return `${MONTH_NAMES[month]} Y${year}`;
}

/** Month/year of `offset` months after the calendar's month. */
export function monthAfter(cal: Calendar, offset: number): { month: number; year: number } {
  const total = cal.month + offset;
  return { month: ((total % 12) + 12) % 12, year: cal.year + Math.floor(total / 12) };
}

export type DayPhase = 'plan' | 'transport' | 'assembly' | 'battle' | 'aftermath';

export function dayPhase(day: number): DayPhase {
  if (day <= 10) return 'plan';
  if (day === 11) return 'transport';
  if (day <= 14) return 'assembly';
  if (day === 15) return 'battle';
  return 'aftermath';
}

export const PHASE_LABEL: Record<DayPhase, string> = {
  plan: 'Plan · Research · Produce',
  transport: 'Heavy transport deadline',
  assembly: 'On-site assembly',
  battle: 'The Fifteenth',
  aftermath: 'Service · Salvage',
};

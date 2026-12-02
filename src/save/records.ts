/** Run records ("how many months did Hearthfall hold?"). Kept in localStorage; never required. */
export interface RunRecord {
  months: number;
  seed: string;
  date: string;
  relics: number;
  bosses: number;
}

const KEY = 'fifteenth_records';

export function loadRecords(): RunRecord[] {
  try {
    const raw = localStorage.getItem(KEY);
    return raw ? (JSON.parse(raw) as RunRecord[]) : [];
  } catch {
    return [];
  }
}

/** Adds a finished run; returns the updated top list (best first, 5 kept). */
export function recordRun(r: RunRecord): RunRecord[] {
  const list = [...loadRecords(), r].sort((a, b) => b.months - a.months).slice(0, 5);
  try {
    localStorage.setItem(KEY, JSON.stringify(list));
  } catch {
    /* private mode: records simply aren't kept */
  }
  return list;
}

export function bestMonths(): number | null {
  const l = loadRecords();
  return l.length ? l[0].months : null;
}

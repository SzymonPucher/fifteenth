/**
 * The cookie is only a pointer (<1KB): which IndexedDB slot to continue, when it was
 * last played and the schema version. The real save lives in IndexedDB.
 */
export interface SlotKey {
  slot: string;
  lastPlayed: number;
  version: number;
  hasSave: boolean;
}

export interface CookieJar {
  cookie: string;
}

const NAME = 'fifteenth_slot';

export function writeSlotKey(jar: CookieJar, key: SlotKey, maxAgeDays = 400): void {
  const value = encodeURIComponent(JSON.stringify(key));
  jar.cookie = `${NAME}=${value}; max-age=${maxAgeDays * 86400}; path=/; SameSite=Lax`;
}

export function readSlotKey(jar: CookieJar): SlotKey | null {
  const parts = jar.cookie.split(';').map((s) => s.trim());
  const hit = parts.find((p) => p.startsWith(`${NAME}=`));
  if (!hit) return null;
  try {
    const v = JSON.parse(decodeURIComponent(hit.slice(NAME.length + 1))) as SlotKey;
    if (typeof v.slot !== 'string') return null;
    return v;
  } catch {
    return null;
  }
}

export function clearSlotKey(jar: CookieJar): void {
  jar.cookie = `${NAME}=; max-age=0; path=/`;
}

/** In-memory jar mimicking document.cookie semantics (tests, and file:// fallback). */
export class MemoryCookieJar implements CookieJar {
  private jar = new Map<string, string>();
  get cookie(): string {
    return [...this.jar.entries()].map(([k, v]) => `${k}=${v}`).join('; ');
  }
  set cookie(str: string) {
    const [pair, ...attrs] = str.split(';').map((s) => s.trim());
    const eq = pair.indexOf('=');
    const k = pair.slice(0, eq);
    const v = pair.slice(eq + 1);
    if (attrs.some((a) => a.toLowerCase() === 'max-age=0')) this.jar.delete(k);
    else this.jar.set(k, v);
  }
}

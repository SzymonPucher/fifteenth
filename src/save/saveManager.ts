import { dateLabel } from '../sim/calendar';
import { SAVE_VERSION, type GameState } from '../sim/types';
import { compress, decompress } from './compress';
import { readSlotKey, writeSlotKey, type CookieJar } from './cookieKey';
import { SaveDb } from './indexeddb';
import { deserializeState, serializeState } from './serialize';

export const AUTOSAVE_SLOT = 'autosave';

export class SaveManager {
  readonly db: SaveDb;
  constructor(
    private jar: CookieJar,
    factory?: IDBFactory,
  ) {
    this.db = new SaveDb(factory);
  }

  async save(state: GameState, slot = AUTOSAVE_SLOT): Promise<number> {
    const data = compress(serializeState(state));
    await this.db.put({ slot, savedAt: Date.now(), label: dateLabel(state.calendar), version: SAVE_VERSION, data });
    writeSlotKey(this.jar, { slot, lastPlayed: Date.now(), version: SAVE_VERSION, hasSave: true });
    return data.byteLength;
  }

  async load(slot: string): Promise<GameState | null> {
    const rec = await this.db.get(slot);
    if (!rec) return null;
    return deserializeState(decompress(rec.data));
  }

  /** The cookie tells us which slot "Continue" should open. */
  async loadContinue(): Promise<GameState | null> {
    const key = readSlotKey(this.jar);
    if (!key?.hasSave) return null;
    return this.load(key.slot);
  }

  continueInfo(): ReturnType<typeof readSlotKey> {
    return readSlotKey(this.jar);
  }

  exportBlob(state: GameState): Blob {
    return new Blob([compress(serializeState(state)) as BlobPart], { type: 'application/octet-stream' });
  }

  async importBytes(bytes: Uint8Array): Promise<GameState> {
    return deserializeState(decompress(bytes));
  }
}

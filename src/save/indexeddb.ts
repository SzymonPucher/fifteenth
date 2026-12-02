const DB_NAME = 'the-fifteenth';
const STORE = 'saves';
const DB_VERSION = 1;

export interface SaveRecord {
  slot: string;
  savedAt: number;
  label: string;
  version: number;
  data: Uint8Array;
}

function req<T>(r: IDBRequest<T>): Promise<T> {
  return new Promise((resolve, reject) => {
    r.onsuccess = () => resolve(r.result);
    r.onerror = () => reject(r.error);
  });
}

export function openDb(factory: IDBFactory = indexedDB): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const open = factory.open(DB_NAME, DB_VERSION);
    open.onupgradeneeded = () => {
      const db = open.result;
      if (!db.objectStoreNames.contains(STORE)) db.createObjectStore(STORE, { keyPath: 'slot' });
    };
    open.onsuccess = () => resolve(open.result);
    open.onerror = () => reject(open.error);
  });
}

export class SaveDb {
  private dbp: Promise<IDBDatabase> | null = null;
  constructor(private factory: IDBFactory = indexedDB) {}

  private db(): Promise<IDBDatabase> {
    if (!this.dbp) this.dbp = openDb(this.factory);
    return this.dbp;
  }

  async put(rec: SaveRecord): Promise<void> {
    const db = await this.db();
    const tx = db.transaction(STORE, 'readwrite');
    await req(tx.objectStore(STORE).put(rec));
  }

  async get(slot: string): Promise<SaveRecord | undefined> {
    const db = await this.db();
    return req(db.transaction(STORE, 'readonly').objectStore(STORE).get(slot)) as Promise<SaveRecord | undefined>;
  }

  async delete(slot: string): Promise<void> {
    const db = await this.db();
    await req(db.transaction(STORE, 'readwrite').objectStore(STORE).delete(slot));
  }

  async list(): Promise<Omit<SaveRecord, 'data'>[]> {
    const db = await this.db();
    const all = (await req(db.transaction(STORE, 'readonly').objectStore(STORE).getAll())) as SaveRecord[];
    return all.map(({ data: _d, ...rest }) => rest).sort((a, b) => b.savedAt - a.savedAt);
  }

  async close(): Promise<void> {
    if (this.dbp) (await this.dbp).close();
    this.dbp = null;
  }
}

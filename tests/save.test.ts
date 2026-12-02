import 'fake-indexeddb/auto';
import { IDBFactory } from 'fake-indexeddb';
import { describe, expect, it } from 'vitest';
import { MemoryCookieJar, readSlotKey } from '../src/save/cookieKey';
import { compress, decompress } from '../src/save/compress';
import { SaveManager } from '../src/save/saveManager';
import { deserializeState, serializeState } from '../src/save/serialize';
import { migrate } from '../src/save/migrations';
import { advanceDay } from '../src/sim/day';
import { createInitialState } from '../src/sim/state';
import { SAVE_VERSION } from '../src/sim/types';

describe('save system', () => {
  it('serialize -> gzip -> IndexedDB -> restore equals the original', async () => {
    const state = createInitialState('roundtrip');
    for (let i = 0; i < 5; i++) advanceDay(state);
    const jar = new MemoryCookieJar();
    const mgr = new SaveManager(jar, new IDBFactory());
    const bytes = await mgr.save(state, 'slot-a');
    expect(bytes).toBeGreaterThan(100);
    const loaded = await mgr.load('slot-a');
    expect(loaded).toEqual(JSON.parse(JSON.stringify(state)));
    expect(serializeState(loaded!)).toBe(serializeState(state));
  });

  it('cookie slot key resolves Continue and stays tiny', async () => {
    const jar = new MemoryCookieJar();
    const mgr = new SaveManager(jar, new IDBFactory());
    expect(await mgr.loadContinue()).toBeNull();
    const state = createInitialState('continue');
    await mgr.save(state, 'slot-b');
    const key = readSlotKey(jar);
    expect(key).toMatchObject({ slot: 'slot-b', hasSave: true, version: SAVE_VERSION });
    expect(jar.cookie.length).toBeLessThan(1024);
    const cont = await mgr.loadContinue();
    expect(cont?.seed).toBe('continue');
  });

  it('a restored game continues identically (rngState is saved)', () => {
    const a = createInitialState('determinism');
    for (let i = 0; i < 3; i++) advanceDay(a);
    const b = deserializeState(decompress(compress(serializeState(a))));
    for (let i = 0; i < 20; i++) {
      advanceDay(a);
      advanceDay(b);
    }
    expect(serializeState(b)).toBe(serializeState(a));
  });

  it('export/import bytes round-trip', async () => {
    const mgr = new SaveManager(new MemoryCookieJar(), new IDBFactory());
    const state = createInitialState('export');
    const blob = mgr.exportBlob(state);
    const bytes = new Uint8Array(await blob.arrayBuffer());
    const back = await mgr.importBytes(bytes);
    expect(serializeState(back)).toBe(serializeState(state));
  });

  it('migrates an older schema version', () => {
    const state = JSON.parse(serializeState(createInitialState('old')));
    delete state.componentInventory;
    state.version = 0;
    const migrated = migrate(state);
    expect(migrated.version).toBe(SAVE_VERSION);
    expect(migrated.componentInventory).toEqual({});
  });
});

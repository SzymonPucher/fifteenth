import { afterAll, describe, expect, it } from 'vitest';
import { content, enemyDef, facilityDef } from '../src/core/content';
import { introducedTypes } from '../src/core/waves';
import { useLanguage } from '../src/i18n/content';
import { enemyTricks } from '../src/ui/enemies';
import { TABS, type Tab } from '../src/ui/knowledge-cards';
import { find, nothing, picks, plain, sectionOf, type Picked } from '../src/ui/knowledge-filters';

const ids = (tab: Tab, p: Partial<Picked>): string[] => find(tab, { ...nothing(), ...p }).map((d) => d.id);

for (const lang of ['en', 'pl'] as const) {
  describe(`the knowledge base (${lang})`, () => {
    it('has a card with a name for everything in the game', () => {
      useLanguage(lang);
      expect(TABS.map((t) => find(t, nothing()).length)).toEqual([content.enemies.length, content.facilities.length, content.machines.length, content.items.length]);
      for (const tab of TABS) {
        for (const d of sectionOf(tab).all()) {
          const html = sectionOf(tab).card(d);
          expect(html, d.id).toContain(d.name.replace(/&/g, '&amp;').replace(/"/g, '&quot;'));
          expect(html, d.id).not.toMatch(/undefined|NaN|Infinity|\[object|null/);
        }
      }
    });

    it('offers no filter that finds nothing, and none that lets something through twice over', () => {
      useLanguage(lang);
      for (const tab of TABS) {
        const all = sectionOf(tab).all().length;
        for (const g of sectionOf(tab).groups()) {
          for (const c of g.choices) {
            const n = ids(tab, { on: { [g.id]: [c.v] } }).length;
            expect(c.label, `${tab} ${g.id} ${c.v}`).toBeTruthy();
            expect(n, `${tab} ${g.id} ${c.v}`).toBeGreaterThan(0);
            expect(n, `${tab} ${g.id} ${c.v}`).toBeLessThan(all);
          }
          expect(new Set(g.choices.map((c) => c.label)).size, `${tab} ${g.id}`).toBe(g.choices.length);
        }
      }
    });

    it('orders by everything it offers', () => {
      useLanguage(lang);
      for (const tab of TABS) for (const o of sectionOf(tab).orders(nothing())) expect(ids(tab, { order: o.v })).toHaveLength(sectionOf(tab).all().length);
    });
  });
}

describe('what the knowledge base finds', () => {
  afterAll(() => useLanguage('en'));

  it('takes any choice within a group and asks for all groups', () => {
    useLanguage('en');
    const flying = ids('monsters', { on: { kind: ['air'] } });
    const weak = ids('monsters', { on: { weak: ['fire'] } });
    const both = ids('monsters', { on: { kind: ['air'], weak: ['fire'] } });
    expect(both.sort()).toEqual(flying.filter((x) => weak.includes(x)).sort());
    expect(ids('monsters', { on: { weak: ['fire', 'frost'] } }).length).toBeGreaterThan(weak.length);
    expect(picks({ ...nothing(), on: { weak: ['fire', 'frost'], kind: ['air'], town: [] } })).toBe(3);
  });

  it('lists a town\'s monsters in the order they come, its bosses last', () => {
    const f = facilityDef('frostbound_mine');
    expect(ids('monsters', { on: { town: [f.id] } })).toEqual([...introducedTypes(f.id, 99), ...f.bosses]);
  });

  it('gives every machine a use', () => {
    const jobs = sectionOf('machines').groups().find((g) => g.id === 'job')!;
    for (const m of content.machines) expect(jobs.choices.some((c) => jobs.has(m, c.v)), m.id).toBe(true);
  });

  it('searches names and descriptions, all the words, in any order, names first', () => {
    useLanguage('en');
    expect(ids('machines', { q: 'cannon' })[0]).toBe('cannon');
    expect(ids('machines', { q: 'TOWER  bell' })).toContain('bell');
    expect(ids('monsters', { q: 'orc raider' })[0]).toBe('orc_raider');
    expect(ids('monsters', { q: 'no such beast' })).toEqual([]);
    expect(ids('items', { q: 'every 4th shot is fired twice' })).toHaveLength(content.items.filter((i) => /every 4th shot is fired twice/i.test(i.special ?? '')).length);
  });

  it('does not ask for Polish letters', () => {
    useLanguage('pl');
    expect(plain('Żółw ŁOŚ')).toBe('zolw los');
    const snail = content.enemies.find((e) => /[ąćęłńóśźż]/.test(e.name))!;
    expect(ids('monsters', { q: plain(snail.name) })).toContain(snail.id);
    // The words follow the language: the same search in English finds nothing by that name
    useLanguage('en');
    expect(ids('monsters', { q: enemyDef('orc_raider').name })[0]).toBe('orc_raider');
  });

  it('tells what each phase of a boss brings', () => {
    useLanguage('en');
    const oktal = enemyTricks(enemyDef('thornmantle_oktal'));
    expect(oktal).toMatch(/^Grabs .* Below 66% HP: Lobs .* Below 33% HP: It moves 50% faster\.$/);
    expect(enemyTricks(enemyDef('glasshorn_serpent'))).toContain('back: shots, blasts (below 66% HP), electricity (below 33% HP).');
    expect(enemyTricks(enemyDef('frostbound_stag_king'))).not.toContain('66%');
  });
});

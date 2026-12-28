import { afterAll, describe, expect, it } from 'vitest';
import { content } from '../src/core/content';
import { useLanguage } from '../src/i18n/content';
import { forms } from '../src/i18n';
import events from '../src/i18n/pl/events.json';
import enemies from '../src/i18n/pl/enemies.json';
import facilities from '../src/i18n/pl/facilities.json';
import machines from '../src/i18n/pl/machines.json';
import items from '../src/i18n/pl/items.json';

/** Every name and story shown to the player, in the current language. */
const names = (): string[] => [
  ...[...content.machines, ...content.enemies, ...content.facilities, ...content.biomes].flatMap((x) => [x.name, x.flavor]),
  ...content.events.flatMap((e) => [e.title, e.text, ...e.options.map((o) => o.label)]),
];

describe('Polish', () => {
  afterAll(() => useLanguage('en'));

  it('has a translation for everything that is named or told', () => {
    for (const i of content.items) {
      expect(items.names, i.name).toHaveProperty([i.name]);
      if (i.special) expect(items.specials, i.special).toHaveProperty([i.special]);
    }
    for (const e of content.events) expect(events, e.id).toHaveProperty([e.id]);
    for (const m of content.machines) expect(machines, m.id).toHaveProperty([m.id]);
    for (const e of content.enemies) expect(enemies, e.id).toHaveProperty([e.id]);
    for (const f of content.facilities) expect(facilities, f.id).toHaveProperty([f.id]);
  });

  it('puts Polish over the content and takes it off again', () => {
    const english = names();
    useLanguage('pl');
    const polish = names();
    // A few names are the same in both languages, but no story and no flavor text is.
    const same = polish.filter((t, i) => t === english[i] && t.length > 40);
    expect(same).toEqual([]);
    useLanguage('en');
    expect(names()).toEqual(english);
  });

  it('counts the Polish way', () => {
    const f = (n: number) => forms(n, 'fala', 'fale', 'fal');
    expect([1, 2, 5, 12, 22, 25].map(f)).toEqual(['fala', 'fale', 'fal', 'fal', 'fale', 'fal']);
  });
});

import { afterAll, describe, expect, it } from 'vitest';
import { content } from '../src/core/content';
import { formatWaveBoon, optionEffects } from '../src/core/events';
import { useLanguage } from '../src/i18n/content';
import { boonLabel, pactText } from '../src/i18n/effects';
import { forms } from '../src/i18n';
import effects from '../src/i18n/pl/effects.json';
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

  it('has a Polish translation for every pact and wave boon', () => {
    for (const e of content.events) {
      for (const o of e.options) {
        for (const fx of optionEffects(o)) {
          if (fx.type === 'pact') {
            const id = String(fx.id);
            expect(effects.pacts, `pact ${id} in ${e.id}`).toHaveProperty([id]);
          }
          if (fx.type === 'waveBoon' && typeof fx.label === 'string' && fx.label) {
            expect(effects.boons, `boon "${fx.label}" in ${e.id}`).toHaveProperty([fx.label]);
          }
        }
      }
    }
    useLanguage('pl');
    expect(pactText({ id: 'macro_debt', label: 'Legacy Macro Pact', desc: '+15% fire rate, -8% order discount' })).toEqual({
      label: 'Pakt starego makra',
      desc: '+15% szybkostrzelności, -8% zniżki na zamówienia',
    });
    expect(boonLabel('Brisk Opening')).toBe('Żwawe otwarcie');
    expect(formatWaveBoon({ fireRate: 0.15, bossDmg: 0.2 })).toEqual(['+20% obrażeń w bossów', '+15% szybkostrzelności']);
    useLanguage('en');
    expect(pactText({ id: 'macro_debt', label: 'Legacy Macro Pact', desc: '+15% fire rate, -8% order discount' }).label).toBe('Legacy Macro Pact');
    expect(boonLabel('Brisk Opening')).toBe('Brisk Opening');
  });

  it('counts the Polish way', () => {
    const f = (n: number) => forms(n, 'fala', 'fale', 'fal');
    expect([1, 2, 5, 12, 22, 25].map(f)).toEqual(['fala', 'fale', 'fal', 'fal', 'fale', 'fal']);
  });
});

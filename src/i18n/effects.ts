// Polish names and descriptions for pacts (permanent decision effects) and wave boons (next-wave effects).
// Kept separate from i18n/content.ts so core/events.ts can import it without a cycle.
import { L, lang } from './index';
import effects from './pl/effects.json';

const PACTS: Record<string, string[]> = effects.pacts;
const BOONS: Record<string, string> = effects.boons;

/** Localized title and description of a pact, resolved by id so existing saves also translate. */
export function pactText(p: { id: string; label: string; desc: string }): { label: string; desc: string } {
  if (lang === 'pl') {
    const t = PACTS[p.id];
    if (t) return { label: t[0] ?? p.label, desc: t[1] ?? p.desc };
  }
  return { label: p.label, desc: p.desc };
}

/** Localized title of a wave boon, resolved by its English label so existing saves also translate. */
export function boonLabel(label?: string): string {
  if (!label) return L('Wave effect', 'Efekt fali');
  return lang === 'pl' ? BOONS[label] ?? label : label;
}

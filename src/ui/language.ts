// The player's choice of language: remembered in this browser, else taken from the browser's own.
import { lang, type Lang } from '../i18n';
import { useLanguage } from '../i18n/content';

const KEY = 'fifteenth.lang';

function remembered(): Lang | null {
  try {
    const v = localStorage.getItem(KEY);
    return v === 'en' || v === 'pl' ? v : null;
  } catch {
    return null;
  }
}

export function initLanguage(): void {
  apply(remembered() ?? (navigator.language.toLowerCase().startsWith('pl') ? 'pl' : 'en'));
}

export function chooseLanguage(l: Lang): void {
  try {
    localStorage.setItem(KEY, l);
  } catch {
    /* storage unavailable */
  }
  apply(l);
}

function apply(l: Lang): void {
  useLanguage(l);
  document.documentElement.lang = l;
}

export const languageButtons = (): string =>
  `<div class="row langs">${([['en', 'English'], ['pl', 'Polski']] as const).map(([id, name]) => `<button class="chip ${lang === id ? 'on' : ''}" data-act="lang" data-v="${id}">${name}</button>`).join('')}</div>`;

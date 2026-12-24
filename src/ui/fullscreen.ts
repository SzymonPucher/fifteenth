import { L } from '../i18n';
// The whole game in the browser's full screen, without the address bar. Works like the button in PodMania and Raxi.
interface VendorElement extends HTMLElement { webkitRequestFullscreen?: () => Promise<void> | void }
interface VendorDocument extends Document {
  webkitFullscreenEnabled?: boolean;
  webkitFullscreenElement?: Element | null;
  webkitExitFullscreen?: () => Promise<void> | void;
}

const doc = (): VendorDocument => document;
const root = (): VendorElement => document.documentElement;

/** iPhones and some embedded pages do not offer it; the button is left out there. */
export function fullscreenSupported(): boolean {
  return Boolean(doc().fullscreenEnabled ?? doc().webkitFullscreenEnabled) && Boolean(root().requestFullscreen ?? root().webkitRequestFullscreen);
}

export const isFullscreen = (): boolean => Boolean(doc().fullscreenElement ?? doc().webkitFullscreenElement);

/** Has to run directly in a click handler: browsers only allow it as the answer to a press. */
export async function toggleFullscreen(): Promise<void> {
  if (isFullscreen()) await (doc().exitFullscreen ? doc().exitFullscreen() : doc().webkitExitFullscreen?.());
  else if (root().requestFullscreen) await root().requestFullscreen({ navigationUI: 'hide' });
  else await root().webkitRequestFullscreen?.();
}

export function onFullscreenChange(f: () => void): void {
  document.addEventListener('fullscreenchange', f);
  document.addEventListener('webkitfullscreenchange', f);
}

/** The button, with its name written out where there is room; empty where full screen is not possible. */
export function fullscreenButton(named = false): string {
  if (!fullscreenSupported()) return '';
  const on = isFullscreen();
  const label = on ? L('Leave full screen', 'Zamknij pełny ekran') : L('Full screen', 'Pełny ekran');
  return `<button class="btn small fsbtn" data-act="fullscreen" aria-pressed="${on}" aria-label="${label}" title="${label}">⛶${named ? ` ${label}` : ''}</button>`;
}

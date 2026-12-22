// The map drawn in the screen's own pixels. Phones and scaled desktops pack more than one of them into each layout pixel;
// a canvas with one per layout pixel gets stretched by the browser, which blurs it.
import type Phaser from 'phaser';

/** Screen pixels drawn per layout pixel at most, and in all, so that phones and very large screens stay fast. */
const MOST_PER_PIXEL = 2.5;
const MOST = 5e6;

/** Canvas pixels per layout pixel for an area of this size. */
export function density(w: number, h: number, ratio = window.devicePixelRatio || 1): number {
  return Math.max(1, Math.min(ratio, MOST_PER_PIXEL, Math.sqrt(MOST / Math.max(1, w * h))));
}

/** Canvas size and zoom for an element of this size. */
export function canvasSize(w: number, h: number, ratio?: number): { width: number; height: number; zoom: number } {
  const d = density(w, h, ratio);
  return { width: Math.round(w * d), height: Math.round(h * d), zoom: 1 / d };
}

/** Keep the canvas filling its element when the window, the phone's orientation or the browser's zoom changes. */
export function followElement(game: Phaser.Game, el: HTMLElement): void {
  const fit = (): void => {
    if (!el.clientWidth || !el.clientHeight) return;
    const { width, height, zoom } = canvasSize(el.clientWidth, el.clientHeight);
    const s = game.scale;
    if (width === s.width && height === s.height && Math.abs(zoom - s.zoom) < 1e-6) return;
    s.zoom = zoom;
    s.resize(width, height);
  };
  new ResizeObserver(fit).observe(el);
  window.addEventListener('resize', fit);
}

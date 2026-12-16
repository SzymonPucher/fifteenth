// Colour helpers for Phaser drawing.
import Phaser from 'phaser';

/** '#rrggbb' to the numeric colour Phaser graphics expect. */
export const hex = (c: string): number => Phaser.Display.Color.HexStringToColor(c).color;

/** Scale a '#rrggbb' colour's channels by k (k < 1 darkens, k > 1 lightens). */
export function shade(hexc: string, k: number): string {
  const n = parseInt(hexc.slice(1), 16);
  const ch = (v: number) => Math.max(0, Math.min(255, Math.round(v * k)));
  const r = ch((n >> 16) & 255);
  const g = ch((n >> 8) & 255);
  const b = ch(n & 255);
  return `#${((r << 16) | (g << 8) | b).toString(16).padStart(6, '0')}`;
}

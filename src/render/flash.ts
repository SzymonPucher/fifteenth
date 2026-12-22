// Bursts of light at a muzzle: small pictures painted once in code, then turned along the barrel.
import type Phaser from 'phaser';
import { PALETTE as P } from '../ui/palette';

/** Size of the pictures; the burst starts at (START, H / 2), points right and reaches about UNIT pixels. */
const W = 128;
const H = 96;
const START = 34;
export const FLASH_UNIT = 84;
export const FLASH_ORIGIN = START / W;

/** Tongues of fire or light: direction in turns, length and width as shares of the whole. */
type Tongue = [number, number, number];
const POWDER: Tongue[] = [[0, 1, 0.3], [0.075, 0.68, 0.2], [-0.07, 0.72, 0.2], [0.17, 0.4, 0.16], [-0.18, 0.38, 0.16], [0.36, 0.2, 0.14], [-0.35, 0.22, 0.14]];
const RAYS: Tongue[] = [[0, 0.95, 0.09], [0.09, 0.6, 0.08], [-0.11, 0.7, 0.08], [0.21, 0.5, 0.08], [-0.24, 0.42, 0.08], [0.37, 0.36, 0.08], [-0.38, 0.33, 0.08], [0.5, 0.3, 0.08]];

/** Outer, middle and inner colour of each kind. */
const KINDS: Record<string, [Tongue[], string, string, string]> = {
  powder: [POWDER, P.rust, P.ochreLight, '#fff6d6'],
  spark: [RAYS, P.teal, P.frost, '#ffffff'],
  violet: [RAYS, '#8a5bd0', '#cbb0f2', '#ffffff'],
  light: [RAYS, P.gold, '#fff0b8', '#ffffff'],
};

function paint(c: CanvasRenderingContext2D, kind: string): void {
  const [tongues, outer, middle, inner] = KINDS[kind];
  c.translate(START, H / 2);
  const glow = c.createRadialGradient(8, 0, 2, 8, 0, 40);
  glow.addColorStop(0, middle);
  glow.addColorStop(1, `${middle}00`);
  c.globalAlpha = 0.55;
  c.fillStyle = glow;
  c.fillRect(-START, -H / 2, W, H);
  c.globalAlpha = 1;
  for (const [k, color] of [[1, outer], [0.76, middle], [0.5, inner]] as const) {
    c.fillStyle = color;
    c.shadowColor = color;
    c.shadowBlur = 5;
    for (const [turn, length, width] of tongues) {
      const l = length * FLASH_UNIT * k;
      const w = width * FLASH_UNIT * k;
      c.save();
      c.rotate(turn * Math.PI * 2);
      c.beginPath();
      c.moveTo(-w * 0.2, 0);
      c.bezierCurveTo(l * 0.1, w, l * 0.5, w * 0.7, l, 0);
      c.bezierCurveTo(l * 0.5, -w * 0.7, l * 0.1, -w, -w * 0.2, 0);
      c.fill();
      c.restore();
    }
  }
}

/** Texture key of a flash, painted on first use; undefined when there is no such kind. */
export function flashTexture(scene: Phaser.Scene, kind: string): string | undefined {
  if (!KINDS[kind]) return undefined;
  const key = `flash_${kind}`;
  if (!scene.textures.exists(key)) {
    const t = scene.textures.createCanvas(key, W, H);
    if (!t) return undefined;
    paint(t.context, kind);
    t.refresh();
  }
  return key;
}

import { Graphics } from 'pixi.js';
import { hash2, project, type Pt } from './iso';

/** Small colour helpers so placeholder art can be shaded like painted volumes. */
export function shade(color: number, f: number): number {
  const r = Math.min(255, Math.max(0, Math.round(((color >> 16) & 255) * f)));
  const g = Math.min(255, Math.max(0, Math.round(((color >> 8) & 255) * f)));
  const b = Math.min(255, Math.max(0, Math.round((color & 255) * f)));
  return (r << 16) | (g << 8) | b;
}

export function mix(a: number, b: number, t: number): number {
  const ch = (c: number, s: number) => (c >> s) & 255;
  const m = (s: number) => Math.round(ch(a, s) + (ch(b, s) - ch(a, s)) * t);
  return (m(16) << 16) | (m(8) << 8) | m(0);
}

/**
 * Iso prism ("painted block"): footprint (c, r, w, h) raised `height` px above elevation z.
 * Draws the two visible side faces and the top, each with a few brush strokes.
 */
export function prism(g: Graphics, c: number, r: number, w: number, h: number, height: number, color: number, z = 0, top?: number): void {
  const P = (u: number, v: number, lift = 0): Pt => {
    const p = project(u, v, z);
    return { x: p.x, y: p.y - lift };
  };
  const a = P(c, r), b = P(c + w, r), d = P(c + w, r + h), e = P(c, r + h);
  const A = P(c, r, height), B = P(c + w, r, height), D = P(c + w, r + h, height), E = P(c, r + h, height);
  // left/front face
  g.poly([e.x, e.y, d.x, d.y, D.x, D.y, E.x, E.y]).fill({ color: shade(color, 0.72) });
  // right face
  g.poly([b.x, b.y, d.x, d.y, D.x, D.y, B.x, B.y]).fill({ color: shade(color, 0.9) });
  // top
  g.poly([A.x, A.y, B.x, B.y, D.x, D.y, E.x, E.y]).fill({ color: top ?? shade(color, 1.12) });
  // painterly edge strokes
  g.poly([E.x, E.y, D.x, D.y, B.x, B.y]).stroke({ width: 1.5, color: shade(color, 1.35), alpha: 0.45 });
  g.moveTo(D.x, D.y).lineTo(d.x, d.y).stroke({ width: 1.2, color: shade(color, 0.45), alpha: 0.5 });
  void a;
  const seed = c * 31 + r * 17;
  for (let i = 0; i < 4; i++) {
    const t = hash2(seed, i, 3);
    const y0 = E.y + (e.y - E.y) * (0.2 + 0.6 * t);
    const x0 = E.x + (D.x - E.x) * hash2(seed, i, 5) * 0.8;
    g.moveTo(x0, y0).lineTo(x0 + 6 + 8 * t, y0 + 3 * t).stroke({ width: 2, color: shade(color, 0.6 + 0.3 * t), alpha: 0.35 });
  }
}

/** Gabled roof on top of a prism. */
export function roof(g: Graphics, c: number, r: number, w: number, h: number, baseHeight: number, roofHeight: number, color: number, z = 0): void {
  const P = (u: number, v: number, lift: number) => {
    const p = project(u, v, z);
    return { x: p.x, y: p.y - lift };
  };
  const A = P(c, r, baseHeight), B = P(c + w, r, baseHeight), D = P(c + w, r + h, baseHeight), E = P(c, r + h, baseHeight);
  const R1 = P(c, r + h / 2, baseHeight + roofHeight), R2 = P(c + w, r + h / 2, baseHeight + roofHeight);
  g.poly([A.x, A.y, B.x, B.y, R2.x, R2.y, R1.x, R1.y]).fill({ color: shade(color, 0.8) });
  g.poly([E.x, E.y, D.x, D.y, R2.x, R2.y, R1.x, R1.y]).fill({ color: shade(color, 1.05) });
  g.poly([B.x, B.y, D.x, D.y, R2.x, R2.y]).fill({ color: shade(color, 0.9) });
  g.moveTo(R1.x, R1.y).lineTo(R2.x, R2.y).stroke({ width: 2, color: shade(color, 1.4), alpha: 0.6 });
}

export function softShadow(g: Graphics, x: number, y: number, rx: number, ry: number, alpha = 0.25): void {
  g.ellipse(x, y, rx, ry).fill({ color: 0x1a140e, alpha });
}

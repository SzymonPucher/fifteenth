// Isometric projection between tile coordinates and screen pixels.
export const TW = 64;
export const TH = 32;

export function iso(x: number, y: number): { x: number; y: number } {
  return { x: (x - y) * (TW / 2), y: (x + y) * (TH / 2) };
}

export function unIso(sx: number, sy: number): { x: number; y: number } {
  const a = sx / (TW / 2);
  const b = sy / (TH / 2);
  return { x: (a + b) / 2, y: (b - a) / 2 };
}

/** Points of an iso ellipse approximating a circle of radius r tiles around (x, y). */
export function isoCircle(x: number, y: number, r: number, n = 40): { x: number; y: number }[] {
  const pts: { x: number; y: number }[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    pts.push(iso(x + Math.cos(a) * r, y + Math.sin(a) * r));
  }
  return pts;
}

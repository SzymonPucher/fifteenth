import type { Camera } from './camera';
import { unproject } from './iso';

export interface TileEvent {
  c: number;
  r: number;
  button: number;
  shift: boolean;
}

/**
 * Pointer + keyboard input over the canvas. Left-drag / right-drag / middle-drag pans,
 * wheel zooms, WASD/arrow keys pan; a click without drag becomes a tile click.
 */
export class Input {
  onTileClick: ((e: TileEvent) => void) | null = null;
  onTileHover: ((c: number, r: number) => void) | null = null;
  onCancel: (() => void) | null = null;
  enabled = true;
  freeLook = true;

  private down: { x: number; y: number; button: number; moved: boolean } | null = null;
  private keys = new Set<string>();

  constructor(private canvas: HTMLCanvasElement, private camera: Camera) {
    canvas.addEventListener('contextmenu', (e) => e.preventDefault());
    canvas.addEventListener('pointerdown', (e) => {
      this.down = { x: e.clientX, y: e.clientY, button: e.button, moved: false };
      canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener('pointermove', (e) => {
      if (this.down) {
        const dx = e.clientX - this.down.x;
        const dy = e.clientY - this.down.y;
        if (this.down.moved || Math.hypot(dx, dy) > 6) {
          this.down.moved = true;
          if (this.freeLook) this.camera.panBy(dx, dy);
          this.down.x = e.clientX;
          this.down.y = e.clientY;
        }
      }
      const t = this.tileAt(e.clientX, e.clientY);
      this.onTileHover?.(t.c, t.r);
    });
    canvas.addEventListener('pointerup', (e) => {
      const d = this.down;
      this.down = null;
      if (!d || d.moved || !this.enabled) return;
      if (e.button === 2) {
        this.onCancel?.();
        return;
      }
      const t = this.tileAt(e.clientX, e.clientY);
      this.onTileClick?.({ ...t, button: e.button, shift: e.shiftKey });
    });
    canvas.addEventListener(
      'wheel',
      (e) => {
        e.preventDefault();
        if (!this.freeLook) return;
        const rect = canvas.getBoundingClientRect();
        this.camera.zoomAt(Math.exp(-e.deltaY * 0.0012), e.clientX - rect.left, e.clientY - rect.top);
      },
      { passive: false },
    );
    window.addEventListener('keydown', (e) => {
      if ((e.target as HTMLElement)?.closest?.('input, textarea, select')) return;
      this.keys.add(e.key.toLowerCase());
      if (e.key === 'Escape') this.onCancel?.();
    });
    window.addEventListener('keyup', (e) => this.keys.delete(e.key.toLowerCase()));
    window.addEventListener('blur', () => this.keys.clear());
  }

  tileAt(clientX: number, clientY: number): { c: number; r: number } {
    const rect = this.canvas.getBoundingClientRect();
    const w = this.camera.screenToWorld(clientX - rect.left, clientY - rect.top);
    const { u, v } = unproject(w.x, w.y);
    return { c: Math.floor(u), r: Math.floor(v) };
  }

  /** Keyboard panning, called each frame. */
  update(dtSec: number): void {
    if (!this.freeLook) return;
    const speed = 700 * dtSec;
    let dx = 0, dy = 0;
    if (this.keys.has('a') || this.keys.has('arrowleft')) dx += speed;
    if (this.keys.has('d') || this.keys.has('arrowright')) dx -= speed;
    if (this.keys.has('w') || this.keys.has('arrowup')) dy += speed;
    if (this.keys.has('s') || this.keys.has('arrowdown')) dy -= speed;
    if (dx || dy) this.camera.panBy(dx, dy);
  }
}

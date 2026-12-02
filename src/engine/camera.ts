import type { Container } from 'pixi.js';

/** Pan/zoom camera over the world container, with smoothed targets for the battle cinematographer. */
export class Camera {
  x = 0; // world point at screen centre
  y = 0;
  zoom = 1;
  tx = 0;
  ty = 0;
  tzoom = 1;
  minZoom = 0.35;
  maxZoom = 2.4;
  smoothing = 0; // 0 = snap, otherwise approach rate per second
  bounds: { minX: number; maxX: number; minY: number; maxY: number } | null = null;

  constructor(private world: Container, private viewport: () => { w: number; h: number }) {}

  jumpTo(x: number, y: number, zoom = this.zoom): void {
    this.x = this.tx = x;
    this.y = this.ty = y;
    this.zoom = this.tzoom = this.clampZoom(zoom);
    this.apply();
  }

  moveTo(x: number, y: number, zoom = this.tzoom): void {
    this.tx = x;
    this.ty = y;
    this.tzoom = this.clampZoom(zoom);
  }

  panBy(dxScreen: number, dyScreen: number): void {
    this.tx -= dxScreen / this.zoom;
    this.ty -= dyScreen / this.zoom;
    if (this.smoothing === 0) {
      this.x = this.tx;
      this.y = this.ty;
    }
  }

  /** Zoom keeping the world point under the cursor fixed. */
  zoomAt(factor: number, sx: number, sy: number): void {
    const { w, h } = this.viewport();
    const before = this.screenToWorld(sx, sy);
    this.zoom = this.tzoom = this.clampZoom(this.zoom * factor);
    const wx = before.x - (sx - w / 2) / this.zoom;
    const wy = before.y - (sy - h / 2) / this.zoom;
    this.x = this.tx = wx;
    this.y = this.ty = wy;
  }

  update(dtSec: number): void {
    if (this.smoothing > 0) {
      const k = 1 - Math.exp(-this.smoothing * dtSec);
      this.x += (this.tx - this.x) * k;
      this.y += (this.ty - this.y) * k;
      this.zoom += (this.tzoom - this.zoom) * k;
    } else {
      this.x = this.tx;
      this.y = this.ty;
      this.zoom = this.tzoom;
    }
    if (this.bounds) {
      this.x = Math.min(this.bounds.maxX, Math.max(this.bounds.minX, this.x));
      this.y = Math.min(this.bounds.maxY, Math.max(this.bounds.minY, this.y));
      this.tx = Math.min(this.bounds.maxX, Math.max(this.bounds.minX, this.tx));
      this.ty = Math.min(this.bounds.maxY, Math.max(this.bounds.minY, this.ty));
    }
    this.apply();
  }

  apply(): void {
    const { w, h } = this.viewport();
    this.world.scale.set(this.zoom);
    this.world.position.set(w / 2 - this.x * this.zoom, h / 2 - this.y * this.zoom);
  }

  screenToWorld(sx: number, sy: number): { x: number; y: number } {
    const { w, h } = this.viewport();
    return { x: (sx - w / 2) / this.zoom + this.x, y: (sy - h / 2) / this.zoom + this.y };
  }

  private clampZoom(z: number): number {
    return Math.min(this.maxZoom, Math.max(this.minZoom, z));
  }
}

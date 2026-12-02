import { Application } from 'pixi.js';

/** Boot PixiJS v8 (WebGL, WebGPU when preferred & available, Canvas-free fallback handled by Pixi). */
export async function createRenderer(host: HTMLElement): Promise<Application> {
  const app = new Application();
  await app.init({
    resizeTo: window,
    background: 0x2a241d,
    antialias: true,
    autoDensity: true,
    resolution: Math.min(window.devicePixelRatio || 1, 2),
    preference: 'webgl',
  });
  host.appendChild(app.canvas);
  return app;
}

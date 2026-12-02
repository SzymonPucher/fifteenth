import { Assets, Texture } from 'pixi.js';

/**
 * Asset/atlas loader stub. When painted art exists it ships as
 * `public/assets/atlas.json` (a Pixi spritesheet) and every frame becomes
 * available by name. Until then, `texture()` returns undefined and the view
 * falls back to procedurally painted placeholders, so art can be dropped in
 * later without touching game code.
 */
export class AssetLibrary {
  private textures = new Map<string, Texture>();
  loaded = false;

  async load(manifestUrl = 'assets/atlas.json'): Promise<void> {
    try {
      const res = await fetch(manifestUrl, { method: 'HEAD' });
      const type = res.headers.get('content-type') ?? '';
      if (res.ok && type.includes('json')) {
        const sheet = await Assets.load(manifestUrl);
        const frames = (sheet as { textures?: Record<string, Texture> }).textures ?? {};
        for (const [k, t] of Object.entries(frames)) this.textures.set(k.replace(/\.png$/, ''), t);
      }
    } catch {
      // no atlas yet: procedural placeholders
    }
    this.loaded = true;
  }

  register(key: string, tex: Texture): void {
    this.textures.set(key, tex);
  }

  texture(key: string): Texture | undefined {
    return this.textures.get(key);
  }

  get count(): number {
    return this.textures.size;
  }
}

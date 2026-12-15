// Asset loader: uses the final PNG/WebP when the manifest lists one, else the SVG placeholder.
import { content } from '../core/content';

let finalArt: Record<string, string> = {};

export async function loadManifest(): Promise<void> {
  try {
    const r = await fetch('assets/manifest.json');
    if (r.ok) finalArt = ((await r.json()) as { final: Record<string, string> }).final ?? {};
  } catch {
    finalArt = {};
  }
}

export function assetUrl(key: string): string {
  return finalArt[key] ? `assets/${finalArt[key]}` : `assets/${key}.svg`;
}

export function allAssetKeys(): string[] {
  const keys: string[] = [];
  for (const m of content.machines) keys.push(`machine_${m.id}`);
  for (const e of content.enemies) keys.push(`enemy_${e.id}`);
  for (const s of ['weapon', 'core', 'plating', 'sensor', 'power']) keys.push(`slot_${s}`);
  for (const r of ['common', 'uncommon', 'rare', 'epic', 'legendary']) keys.push(`frame_${r}`);
  for (const i of ['gold', 'day', 'winter', 'spring', 'summer', 'autumn', 'base', 'facility']) keys.push(`icon_${i}`);
  return keys;
}

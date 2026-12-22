// Asset loader: uses the final PNG/WebP when the manifest lists one, else the SVG placeholder.
import { content } from '../core/content';

/** An animated enemy sprite sheet: one row per facing, columns are the walk loop then the attack loop. */
export interface EnemySheet {
  file: string;
  cell: number;
  walk: number;
  attack: number;
  dirs: number;
  /** Cell width relative to the enemy's nominal drawing size. */
  scale: number;
  /** Where the ground point sits in the cell, from the top (0..1). */
  originY: number;
  /** Height of the figure above that point, as a share of the cell. */
  top: number;
}

let finalArt: Record<string, string> = {};
let sheets: Record<string, EnemySheet> = {};

export async function loadManifest(): Promise<void> {
  try {
    const r = await fetch('assets/manifest.json');
    if (!r.ok) return;
    const m = (await r.json()) as { final?: Record<string, string>; sheets?: Record<string, EnemySheet> };
    finalArt = m.final ?? {};
    sheets = m.sheets ?? {};
  } catch {
    finalArt = {};
    sheets = {};
  }
}

export const enemySheet = (id: string): EnemySheet | undefined => sheets[id];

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

export const enemySheetUrl = (s: EnemySheet): string => `assets/${s.file}`;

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

/** A machine's sprite sheet. Pictures are packed; each is six numbers: x, y, width, height, and its ground point. */
export interface MachineSheet {
  file: string;
  /** What stands still: one picture, or one per road heading for machines that stand on the road. */
  base: number[];
  /** What it leaves on the road, such as a mine. */
  laid?: number[];
  /** What turns, facing by facing: the idle loop, then one picture for each time in `fire`. */
  frames: number[];
  /** Sheet pixels per tile, for `base` and `frames`. */
  baseDensity: number;
  density: number;
  dirs: number;
  idle: number;
  /** Seconds one idle loop takes. */
  idleTime: number;
  /** Seconds after a shot at which each firing picture starts, and when the last one ends. */
  fire: number[];
  end: number;
  /** Keep cycling the firing pictures while it shoots. */
  loop: boolean;
  /** Where shots leave from, in tiles: ahead, to the side, up. */
  muzzles: [number, number, number][];
  /** The burst of light there: its kind, its length in tiles, and how steeply the barrel points up, in radians. */
  flash?: [string, number, number];
  /** How a shot jolts what turns: back and down, in tiles, and for how many seconds. */
  kick?: [number, number, number];
  /** The still portrait: its pixels per tile and ground point. */
  portrait: [number, number, number];
}

export interface MapOverlayDef {
  file: string;
  frameW: number;
  frameH: number;
  frames: number;
  fps: number;
}

let finalArt: Record<string, string> = {};
let sheets: Record<string, EnemySheet> = {};
let machineSheets: Record<string, MachineSheet> = {};
let mapBgs: Record<string, string> = {};
let mapOverlays: Record<string, MapOverlayDef> = {};

async function readJson<T>(url: string): Promise<T | null> {
  try {
    const r = await fetch(url);
    return r.ok ? ((await r.json()) as T) : null;
  } catch {
    return null;
  }
}

export async function loadManifest(): Promise<void> {
  const [m, ms] = await Promise.all([
    readJson<{
      final?: Record<string, string>;
      sheets?: Record<string, EnemySheet>;
      maps?: Record<string, string>;
      mapOverlays?: Record<string, MapOverlayDef>;
    }>('assets/manifest.json'),
    readJson<Record<string, MachineSheet>>('assets/machines.json'),
  ]);
  finalArt = m?.final ?? {};
  sheets = m?.sheets ?? {};
  mapBgs = m?.maps ?? {};
  mapOverlays = m?.mapOverlays ?? {};
  machineSheets = ms ?? {};
}

export const enemySheet = (id: string): EnemySheet | undefined => sheets[id];
export const machineSheet = (id: string): MachineSheet | undefined => machineSheets[id];
/** A town's painted ground, if it has one. */
export const mapBackground = (fid: string): { key: string; url: string } | undefined =>
  mapBgs[fid] ? { key: `map_bg_${fid}`, url: `assets/${mapBgs[fid]}` } : undefined;
export const allMapOverlays = (): (MapOverlayDef & { fid: string; key: string })[] =>
  Object.entries(mapOverlays).map(([fid, def]) => ({ fid, key: `map_ov_${fid}`, ...def }));
export const mapOverlayDef = (fid: string): (MapOverlayDef & { key: string }) | undefined =>
  mapOverlays[fid] ? { key: `map_ov_${fid}`, ...mapOverlays[fid] } : undefined;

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
export const machineSheetUrl = (s: MachineSheet): string => `assets/${s.file}`;

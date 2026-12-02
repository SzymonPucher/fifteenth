import { ColorMatrixFilter, type Container } from 'pixi.js';
import { SEASONS, type Season } from '../data/seasons';

/**
 * Season colour grade. Phase 1 uses a colour-matrix tint; the painterly
 * snow/wetness overlays and day/night ramps from the plan slot in here later.
 */
export class SeasonGrade {
  readonly filter = new ColorMatrixFilter();

  apply(target: Container, season: Season, dusk = 0): void {
    const tint = SEASONS[season].tint;
    const r = ((tint >> 16) & 255) / 255;
    const g = ((tint >> 8) & 255) / 255;
    const b = (tint & 255) / 255;
    const d = 1 - dusk * 0.35;
    // slight warm grade + desaturation for the melancholic register
    this.filter.matrix = [
      r * 0.92 * d, 0.06, 0.02, 0, 0.015,
      0.03, g * 0.9 * d, 0.03, 0, 0.01,
      0.02, 0.06, b * 0.86 * d + dusk * 0.12, 0, 0.0,
      0, 0, 0, 1, 0,
    ];
    target.filters = [this.filter];
  }
}

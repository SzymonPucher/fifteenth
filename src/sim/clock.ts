/**
 * Fixed-step clock. Rendering runs at whatever rate the browser gives us, but the
 * simulation only ever advances in exact `stepMs` increments so results are
 * identical regardless of frame rate (required for replayable battles).
 */
export class FixedStepClock {
  private acc = 0;
  /** Multiplier applied to real time (fast-forward / slow-mo). 0 pauses. */
  speed = 1;

  constructor(
    public readonly stepMs: number,
    private readonly maxStepsPerFrame = 240,
  ) {}

  /** Feed real elapsed ms; returns how many fixed steps to run this frame. */
  advance(realDeltaMs: number): number {
    this.acc += Math.max(0, realDeltaMs) * this.speed;
    let steps = Math.floor(this.acc / this.stepMs);
    if (steps > this.maxStepsPerFrame) {
      steps = this.maxStepsPerFrame;
      this.acc = 0;
    } else {
      this.acc -= steps * this.stepMs;
    }
    return steps;
  }

  /** Interpolation factor between the last and next step, for smooth rendering. */
  get alpha(): number {
    return this.acc / this.stepMs;
  }

  reset(): void {
    this.acc = 0;
  }
}

/** Battle logic rate: 20 Hz. */
export const BATTLE_TICK_HZ = 20;
export const BATTLE_DT = 1 / BATTLE_TICK_HZ;

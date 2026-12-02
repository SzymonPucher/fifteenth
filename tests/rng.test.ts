import { describe, expect, it } from 'vitest';
import { Rng, hashSeed, rand } from '../src/sim/rng';
import { FixedStepClock } from '../src/sim/clock';

describe('seeded RNG', () => {
  it('is reproducible from the same seed', () => {
    const a = new Rng(hashSeed('hearthfall'));
    const b = new Rng(hashSeed('hearthfall'));
    const xs = Array.from({ length: 50 }, () => a.next());
    const ys = Array.from({ length: 50 }, () => b.next());
    expect(xs).toEqual(ys);
    expect(xs.every((x) => x >= 0 && x < 1)).toBe(true);
  });

  it('resumes exactly from a stored state', () => {
    const h = { rngState: hashSeed('x') };
    for (let i = 0; i < 10; i++) rand(h);
    const copy = { rngState: h.rngState };
    expect(rand(h)).toBe(rand(copy));
  });

  it('differs between seeds', () => {
    expect(new Rng(hashSeed('a')).next()).not.toBe(new Rng(hashSeed('b')).next());
  });
});

describe('fixed-step clock', () => {
  it('converts real time into whole steps and keeps the remainder', () => {
    const c = new FixedStepClock(50);
    expect(c.advance(120)).toBe(2);
    expect(c.advance(30)).toBe(1);
    c.speed = 4;
    expect(c.advance(50)).toBe(4);
  });
});

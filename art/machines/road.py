"""Machines that stand on the road: walls, spikes, gates, decoys and mine layers.

The attackers come along +X, so a barrier's teeth point to -X. Barriers have one picture per road heading; those that
answer a blow (spikes, floodgate, bell) keep the moving part on 'top' and play it as a shot."""
import math
import random

from kit import *  # noqa: F401,F403
from strange import SPARK, crystal
from strange2 import bell_shape, rays, swing

HALF = 0.56  # half the road's width


def wall(v):
    m = Model(0.7, 0.7, headings=4)
    rnd = random.Random(v)
    if v == 'palisade':
        m.ground(0.16, HALF)
        n = 8
        for i in range(n):
            y = -HALF + 0.07 + i * (2 * HALF - 0.14) / (n - 1)
            h = 0.62 + rnd.uniform(-0.06, 0.08)
            q = 0.075 + rnd.uniform(-0.006, 0.006)
            lean = rnd.uniform(-0.02, 0.02)
            c = (UMBER5, UMBER3, UMBER5, '#7d6450')[i % 4]
            m.cone('base', (0, y, 0), (lean, y, h), q, q * 0.95, c, seg=9)
            m.cone('base', (lean, y, h - 0.01), (lean - 0.02, y, h + 0.17), q * 0.95, 0.0, PAPERD, seg=9)
        for zz in (0.2, 0.46):
            m.cone('base', (0.1, -HALF, zz), (0.1, HALF, zz + 0.02), 0.035, 0.035, UMBER7, seg=8)
            m.cone('base', (-0.09, -HALF, zz), (-0.09, HALF, zz + 0.02), 0.02, 0.02, PAPERD, seg=6)
        for y in (-0.36, 0.36):
            m.cone('base', (0.4, y, 0), (0.08, y, 0.44), 0.04, 0.035, UMBER7, seg=8)
        return m
    if v == 'iron_bulwark':
        m.ground(0.22, HALF)
        for i, y in enumerate((-0.375, 0.0, 0.375)):
            m.box('base', (-0.02 if i != 1 else -0.06, y, 0.36), (0.09, 0.37, 0.72), SLATE6 if i != 1 else SLATE4, rot=(0, 6, 0), bevel=0.02, metal=1)
            for a in (-0.14, 0.14):
                for b in (0.1, 0.36, 0.62):
                    m.ball('base', (-0.075 - (0.04 if i == 1 else 0) + (b - 0.36) * 0.1, y + a, b), 0.024, OCHRE, outline=False)
        m.box('base', (-0.05, 0, 0.2), (0.13, 2 * HALF, 0.07), RUST, bevel=0.015, metal=1)
        m.box('base', (0.02, 0, 0.72), (0.15, 2 * HALF + 0.02, 0.07), SLATE7, bevel=0.02, metal=1)
        for y in (-0.42, 0.0, 0.42):
            m.cone('base', (0.4, y, 0), (0.04, y, 0.56), 0.045, 0.04, SLATE7, seg=8)
            m.box('base', (0.4, y, 0.03), (0.12, 0.12, 0.06), SLATE8)
        return m
    m.ground(0.2, HALF)
    neat = v == 'stone_wall'
    stones = ('#7e7a6e', '#8d8878', '#6d695f', '#9a9482')
    rows = 4 if neat else 3
    hh = 0.145 if neat else 0.16
    for r in range(rows):
        n = 5 - (r % 2) if neat else 4
        y = -HALF
        ws = [1.0] * n if neat else [rnd.uniform(0.75, 1.3) for _ in range(n)]
        if neat and r % 2:
            ws = [0.5] + [1.0] * 4 + [0.5]
        tot = sum(ws)
        for w in ws:
            q = w / tot * 2 * HALF
            j = 0 if neat else rnd.uniform(-0.02, 0.02)
            m.box('base', (j, y + q / 2, hh * (r + 0.5)), (0.32 if neat else 0.3 + rnd.uniform(-0.03, 0.04), q - 0.012, hh - 0.008), rnd.choice(stones), rot=(0, 0, 0 if neat else rnd.uniform(-4, 4)), bevel=0.02 if neat else 0.045)
            y += q
    if neat:
        m.box('base', (0, 0, rows * hh + 0.025), (0.38, 2 * HALF + 0.03, 0.06), '#9a9482', bevel=0.015)
        for y in (-0.42, 0.0, 0.42):
            m.box('base', (0, y, rows * hh + 0.12), (0.32, 0.2, 0.15), rnd.choice(stones), bevel=0.02)
    else:
        top = rows * hh
        m.cone('base', (0, -HALF - 0.02, top + 0.05), (0, HALF + 0.02, top + 0.05), 0.07, 0.07, UMBER5, seg=10)
        for y in (-HALF + 0.03, HALF - 0.03):
            m.box('base', (-0.02, y, 0.32), (0.13, 0.12, 0.68), UMBER7)
        for y in (-0.24, 0.24):
            m.cone('base', (0.42, y, 0), (0.08, y, top - 0.02), 0.045, 0.04, UMBER5, seg=8)
            m.cone('base', (-0.17, y - 0.2, 0.02), (-0.17, y + 0.2, top), 0.03, 0.03, UMBER3, seg=6)
    return m


def spiked(v):
    wheel = v == 'blade_wheel'
    m = Model(0.7, 0.7, headings=4, fire=(0, 0.08, 0.2), end=0.34, idle=5 if wheel else 1, idle_time=0.22 if wheel else 0)
    m.ground(0.24, HALF)
    if wheel:
        for y in (-HALF + 0.05, HALF - 0.05):
            for x in (-0.2, 0.2):
                m.cone('base', (x, y, 0), (0, y, 0.44), 0.045, 0.04, UMBER5, seg=8)
            m.ball('base', (0, y, 0.45), 0.07, OCHRE, metal=1)
        m.cone('base', (0, -HALF, 0.45), (0, HALF, 0.45), 0.035, 0.035, SLATE8)
        m.bone('spin', 'top', (0, 0, 0.45))
        for y in (-0.27, 0.0, 0.27):
            n = 6
            pts = []
            for i in range(n):
                a = i / n + (0.08 if y == 0 else 0)
                pts += [(0.2 * cos(a - 0.07), 0.2 * sin(a - 0.07)), (0.27 * cos(a), 0.27 * sin(a)), (0.4 * cos(a - 0.05), 0.4 * sin(a - 0.05)), (0.25 * cos(a + 0.05), 0.25 * sin(a + 0.05))]
            m.plate('spin', pts, 0.045, SLATE4 if y else SLATE6, loc=(0, y, 0), rot=(90, 0, 0), bevel=0.008, metal=1)
            m.cone('spin', (0, y - 0.045, 0), (0, y + 0.045, 0), 0.13, 0.13, RUST)

        def idle(p):
            m.pose('spin', (0, -60 * p, 0))

        def pose(t):
            m.pose('spin', (0, 0 if t is None else -40 - 400 * t, 0), (-0.03 * fall(t, 0.3), 0, 0), 1 + 0.12 * fall(t, 0.3))
        m.pose_fn, m.idle_fn = pose, idle
        return m
    m.bone('teeth', 'top')
    if v == 'caltrop_fence':
        for y in (-0.5, 0.0, 0.5):
            m.cone('base', (0.16, y, 0), (0.16, y, 0.4), 0.04, 0.034, UMBER5, seg=8)
            m.ball('base', (0.16, y, 0.41), 0.05, UMBER3)
        for y0 in (-0.5, 0.0):
            for q in (0.32, 0.18):
                pts = [(0.16, y0 + 0.5 * i / 4, q - 0.07 * math.sin(math.pi * i / 4)) for i in range(5)]
                m.rope('base', pts, 0.016, PAPERD)
        rnd = random.Random(4)
        for x, y, r in ((-0.12, -0.36, 0.17), (-0.02, -0.02, 0.19), (-0.14, 0.3, 0.17), (-0.32, -0.12, 0.13), (-0.3, 0.46, 0.12), (0.02, 0.5, 0.13), (0.04, -0.54, 0.12)):
            a0 = rnd.random()
            for i in range(3):
                a = a0 + i / 3
                m.cone('teeth', (x, y, r * 0.62), (x + r * 0.95 * cos(a), y + r * 0.95 * sin(a), 0.02), r * 0.2, 0.0, SLATE4, seg=6, metal=1)
            m.cone('teeth', (x, y, r * 0.55), (x, y, r * 1.75), r * 0.2, 0.0, SLATE4, seg=6, metal=1)
            m.ball('teeth', (x, y, r * 0.62), r * 0.24, RUST)
    elif v == 'thornrow':
        m.box('base', (0.04, 0, 0.07), (0.4, 2 * HALF, 0.14), UMBER5, bevel=0.03)
        for y in (-0.44, 0.44):
            m.box('base', (0.04, y, 0.08), (0.44, 0.07, 0.16), SLATE7, metal=1)
        for r, (x, zz, lean, L) in enumerate(((-0.14, 0.12, -0.3, 0.42), (0.02, 0.14, -0.16, 0.56), (0.18, 0.14, 0.02, 0.44))):
            n = 6 - r % 2
            for i in range(n):
                y = -0.47 + i * 0.94 / (n - 1) if r % 2 == 0 else -0.38 + i * 0.76 / (n - 1)
                m.cone('teeth', (x, y, zz), (x + lean, y * 1.02, zz + L), 0.055, 0.0, SLATE4 if (i + r) % 3 else RUSTL, seg=7, metal=1)
    else:
        m.cone('base', (0, -HALF - 0.02, 0.34), (0, HALF + 0.02, 0.34), 0.085, 0.085, UMBER5, seg=10)
        for y in (-HALF + 0.02, HALF - 0.02):
            m.cone('base', (0, y - 0.02, 0.34), (0, y + 0.02, 0.34), 0.105, 0.105, SLATE7, metal=1)
        for y in (-0.44, 0.44):
            for s in (1, -1):
                m.cone('base', (s * 0.27, y, 0), (-s * 0.06, y, 0.4), 0.04, 0.036, UMBER7, seg=8)
        for i in range(5):
            y = -0.36 + i * 0.18
            for a in ((-34, 146) if i % 2 else (-68, 112, 20, 200)):
                q = math.radians(a)
                m.cone('teeth', (0.05 * math.cos(q), y, 0.34 - 0.05 * math.sin(q)), (0.44 * math.cos(q + math.pi), y, 0.34 + 0.44 * math.sin(q) * -1 * -1), 0.042, 0.0, SLATE4, seg=7, metal=1)

    def pose(t):
        k = fall(t, 0.34)
        m.pose('teeth', loc=(-0.12 * k, 0, 0.05 * k))
    m.pose_fn = pose
    return m


def gate(v):
    flood, ring, iron = v == 'sluice_gate', v == 'bell_gate', v == 'portcullis'
    k = dict(fire=(0, 0.1, 0.22, 0.38), end=0.6) if flood else dict(fire=(0, 0.1, 0.2, 0.32, 0.46), end=0.7) if ring else {}
    m = Model(0.7, 0.7, headings=4, **k)
    m.ground(0.2, HALF + 0.04)
    H = 0.86
    if iron:
        for y in (-HALF + 0.04, HALF - 0.04):
            for i in range(4):
                m.box('base', (0, y, 0.11 + i * 0.215), (0.3 + 0.03 * (i % 2), 0.22, 0.205), ('#7e7a6e', '#8d8878', '#6d695f', '#9a9482')[i], bevel=0.03)
            m.lathe('base', [(0.2, 0.88), (0.18, 0.92), (0.03, 1.08)], SLATE6, loc=(0, y, 0), rot=(0, 0, 45), n=4, smooth=False)
        m.box('base', (0, 0, 0.86), (0.22, 2 * HALF - 0.2, 0.13), '#8d8878', bevel=0.025)
        for i in range(5):
            y = -0.32 + i * 0.16
            m.cone('base', (-0.02, y, 0.84), (-0.02, y, 0.14), 0.028, 0.028, SLATE4, seg=8, metal=1)
            m.cone('base', (-0.02, y, 0.15), (-0.02, y, 0.0), 0.04, 0.0, SLATE4, seg=6, metal=1)
        for zz in (0.26, 0.46, 0.66):
            m.box('base', (-0.02, 0, zz), (0.045, 0.78, 0.045), SLATE6, metal=1)
        return m
    for y in (-HALF + 0.03, HALF - 0.03):
        m.box('base', (0, y, H / 2), (0.15, 0.14, H), UMBER5, bevel=0.02)
        m.box('base', (0, y, 0.07), (0.27, 0.2, 0.14), '#7e7a6e', bevel=0.03)
        m.ball('base', (0, y, H + 0.03), 0.075, OCHRE, metal=1)
        m.cone('base', (0.34, y, 0), (0.05, y, 0.56), 0.04, 0.035, UMBER7, seg=8)
    if flood:
        m.box('base', (0, 0, H - 0.03), (0.13, 2 * HALF, 0.1), UMBER7)
        m.box('base', (0.09, 0, 0.17), (0.04, 0.9, 0.3), TEAL, bevel=0.01)
        m.bone('board', 'top')
        for i in range(5):
            m.box('board', (-0.02, -0.36 + i * 0.18, 0.3), (0.07, 0.17, 0.58), UMBER3 if i % 2 else UMBER5, bevel=0.012)
        for zz in (0.16, 0.46):
            m.box('board', (-0.065, 0, zz), (0.03, 0.88, 0.06), SLATE6, metal=1)
        m.cone('board', (0, 0, 0.56), (0, 0, 1.0), 0.03, 0.03, SLATE4, seg=8, metal=1)
        m.ring('base', (-0.03, 0, H + 0.1), 0.15, 0.024, RUST, n=20)
        for a in (0, 90):
            m.box('base', (-0.03, 0, H + 0.1), (0.28, 0.025, 0.025), RUST, rot=(0, 0, a))
        m.bone('water', 'top')
        for y, r in ((-0.36, 0.11), (-0.16, 0.14), (0.05, 0.12), (0.24, 0.15), (0.42, 0.1)):
            m.ball('water', (-0.16, y, r * 0.7), (r * 1.7, r, r * 0.8), TEALL)
            m.ball('water', (-0.3 - r * 0.6, y + 0.03, r * 0.5), (r * 0.7, r * 0.5, r * 0.45), '#d8efed', glow=0.8, outline=False)
        m.pose('water', scale=0)

        def pose(t):
            m.pose('board', loc=(0, 0, keys(t, (0, 0.2), (0.1, 0.3), (0.3, 0.3), (0.6, 0.0)) if t is not None else 0))
            m.pose('water', loc=(0 if t is None else -0.25 * t, 0, 0), scale=(0.8, 1.1, 1.15, 0.7)[min(3, round(t / 0.11))] if t is not None and t < 0.45 else 0)
        m.pose_fn = pose
        return m
    if ring:
        for y in (-1, 1):
            m.path('base', [(0, y * 0.5, H - 0.02), (0, y * 0.36, H + 0.16), (0, y * 0.12, H + 0.26), (0, 0, H + 0.27)], 0.05, 0.05, UMBER7)
        m.bone('bell', 'top', (0, 0, H + 0.22))
        bell_shape(m, 'bell', 0.17)
        rays(m, 'rays', 'top', (0, 0, H + 0.04), 0.3, 12)
    else:
        m.box('base', (0, 0, H - 0.03), (0.13, 2 * HALF, 0.1), UMBER7)
    HH = 0.6 if ring else 0.74
    for i in range(6):
        y = -0.375 + i * 0.15
        m.box('base', (-0.01, y, HH / 2 + 0.03), (0.07, 0.115, HH), UMBER3 if i % 2 else UMBER5, bevel=0.012)
    for zz in (0.18, HH - 0.08):
        m.box('base', (-0.06, 0, zz), (0.035, 0.92, 0.075), SLATE7, metal=1)
        for i in range(6):
            m.ball('base', (-0.08, -0.375 + i * 0.15, zz), 0.022, OCHRE, outline=False)
    m.cone('base', (-0.05, -0.38, 0.2), (-0.05, 0.38, HH - 0.1), 0.025, 0.025, SLATE7, seg=6)
    if ring:
        def pose(t):
            m.pose('bell', (0, swing(t, 34, 0.4, 0, 0.7), 0))
            m.show('rays', t is not None and round(t, 2) in (0, 0.2), scale=1)
        m.pose_fn = pose
    return m


# --- decoys -----------------------------------------------------------------------

STRAW, STRAWD = '#d8b765', '#b08f43'


def tuft(m, bone, at, d, n=7, r=0.1, L=0.14):
    """Straw sticking out along d."""
    for i in range(n):
        a = i / n
        v = [d[0] * L + r * 0.75 * cos(a) * (1 - abs(d[0])), d[1] * L + r * 0.75 * (cos(a) if d[0] else sin(a)) * (1 - abs(d[1])), d[2] * L + r * 0.75 * sin(a) * (1 - abs(d[2]))]
        m.cone(bone, at, tuple(p + q for p, q in zip(at, v)), 0.035, 0.0, STRAW if i % 2 else STRAWD, seg=5, outline=False)


def pistol(m, bone, loc, name='flash'):
    """Pistol held out along +X at loc."""
    x, y, z = loc
    m.box(bone, (x + 0.03, y, z - 0.03), (0.05, 0.04, 0.11), UMBER3, rot=(0, -20, 0), bevel=0.01)
    m.cone(bone, (x, y, z + 0.03), (x + 0.26, y, z + 0.03), 0.032, 0.026, SLATE7, seg=10, metal=1)
    m.cone(bone, (x + 0.24, y, z + 0.03), (x + 0.29, y, z + 0.03), 0.04, 0.04, OCHRE, seg=10, metal=1)
    m.flash(name, bone, (x + 0.3, y, z + 0.03), 0.3)
    m.muzzle(bone, (x + 0.3, y, z + 0.03))


def scarecrow(v):
    knight, keg, jester = v == 'straw_knight', v == 'powder_dummy', v == 'hanged_jester'
    m = Model(0.7, 0.7, fire=(0, 0.07, 0.16, 0.3), end=0.42, idle=1)
    m.facing = 0.13
    m.ground(0.2, 0.2, 0.2)
    m.lathe('base', [(0.2, 0), (0.17, 0.05), (0.06, 0.09)], UMBER5 if not jester else '#7e7a6e', n=14)
    B = 'body'
    if jester:
        # Gibbet: post behind, arm over the top
        m.cone('base', (-0.2, 0.2, 0), (-0.2, 0.2, 1.3), 0.05, 0.042, UMBER5, seg=8)
        m.cone('base', (-0.2, 0.2, 1.24), (0.06, -0.06, 1.28), 0.04, 0.036, UMBER5, seg=8)
        m.cone('base', (-0.2, 0.2, 1.0), (-0.05, 0.05, 1.24), 0.028, 0.028, UMBER7, seg=6)
        m.lathe('base', [(0.14, 0), (0.1, 0.06), (0.06, 0.08)], UMBER7, loc=(-0.2, 0.2, 0), n=12)
        m.bone('body', 'top', (0, 0, 1.25))
        m.cone(B, (0, 0, 0), (0, 0, -0.2), 0.014, 0.014, PAPERD, seg=6)
        zz = -1.25
        for s, c in ((1, BLOOD), (-1, OCHRE)):
            m.limb(B, (0, s * 0.06, zz + 0.5), (0.02, s * 0.09, zz + 0.2), 0.055, 0.04, c)
            m.path(B, [(0.02, s * 0.09, zz + 0.19), (0.1, s * 0.1, zz + 0.17), (0.17, s * 0.11, zz + 0.23)], 0.045, 0.015, c)
            m.ball(B, (0.18, s * 0.11, zz + 0.25), 0.025, GOLD)
        m.lathe(B, [(0.13, zz + 0.44), (0.15, zz + 0.5), (0.1, zz + 0.62), (0.1, zz + 0.74), (0.06, zz + 0.8)], BLOOD, n=14)
        m.ring(B, (0, 0, zz + 0.77), 0.1, 0.03, OCHRE, n=14)
        m.ball(B, (0.01, 0, zz + 0.9), 0.1, PAPER)
        for s in (1, -1):
            m.path(B, [(-0.02, s * 0.05, zz + 0.96), (-0.03, s * 0.15, zz + 1.03), (-0.02, s * 0.22, zz + 0.95)], 0.06, 0.02, BLOOD if s > 0 else OCHRE)
            m.ball(B, (-0.02, s * 0.23, zz + 0.92), 0.032, GOLD)
            m.ball(B, (0.095, s * 0.04, zz + 0.93), 0.016, INK, outline=False)
        m.path(B, [(0.09, -0.05, zz + 0.875), (0.105, 0.0, zz + 0.855), (0.09, 0.05, zz + 0.875)], 0.012, 0.012, BLOOD, outline=False)
        m.limb(B, (0, -0.12, zz + 0.7), (0.02, -0.22, zz + 0.5), 0.04, 0.032, OCHRE)
        m.bone('arm', B, (0, 0.11, zz + 0.7))
        m.limb('arm', (0, 0, 0), (0.2, 0.03, -0.02), 0.04, 0.034, BLOOD)
        pistol(m, 'arm', (0.22, 0.03, -0.01))
    else:
        m.cone('base', (0, 0, 0), (0, 0, 0.42), 0.036, 0.034, UMBER7, seg=8)
        m.bone('body', 'top', (0, 0, 0.36))
        if keg:
            m.lathe(B, [(0.15, 0), (0.2, 0.1), (0.21, 0.2), (0.2, 0.3), (0.15, 0.4)], RUST, n=18)
            for q in (0.07, 0.33):
                m.ring(B, (0, 0, q), 0.185, 0.018, SLATE6, n=20)
            m.box(B, (0.2, 0, 0.2), (0.03, 0.15, 0.13), PAPER, bevel=0.01)
            m.box(B, (0.217, 0, 0.215), (0.01, 0.035, 0.06), INK, outline=False)
            m.ball(B, (0.217, 0, 0.165), 0.014, INK, outline=False)
        elif knight:
            tuft(m, B, (0, 0, 0.04), (0, 0, -1), 9, 0.17, 0.12)
            m.lathe(B, [(0.13, 0.02), (0.16, 0.08), (0.18, 0.24), (0.16, 0.36), (0.09, 0.42)], SLATE4, n=16, metal=1)
            m.cone(B, (0.165, 0, 0.1), (0.17, 0, 0.36), 0.016, 0.016, OCHRE, seg=6)
            m.ball(B, (0.15, -0.06, 0.2), (0.03, 0.05, 0.05), SLATE6)
            for s in (1, -1):
                m.ball(B, (0, s * 0.19, 0.35), (0.09, 0.08, 0.075), SLATE6, metal=1)
        else:
            tuft(m, B, (0, 0, 0.06), (0, 0, -1), 9, 0.18, 0.15)
            m.lathe(B, [(0.16, 0.02), (0.15, 0.12), (0.14, 0.28), (0.09, 0.38), (0.05, 0.41)], TEAL, n=14)
            m.box(B, (0.13, 0.05, 0.16), (0.03, 0.08, 0.08), RUST, rot=(12, -6, 0), bevel=0.01)
            m.ring(B, (0, 0, 0.12), 0.15, 0.018, UMBER7, n=16)
        zz = 0.42
        # Off arm, stretched out sideways on the crossbar
        arm = {'scarecrow': TEAL, 'straw_knight': STRAWD, 'powder_dummy': UMBER5}[v]
        m.cone(B, (0, -0.1, zz - 0.09), (0, -0.36, zz - 0.06), 0.055, 0.045, arm, seg=10)
        tuft(m, B, (0, -0.35, zz - 0.06), (0, -1, 0), 7, 0.08, 0.12)
        m.bone('arm', B, (0.02, 0.15, zz - 0.08))
        m.cone('arm', (0, 0, 0), (0.17, 0.02, 0), 0.055, 0.045, arm, seg=10)
        tuft(m, 'arm', (0.16, 0.02, 0), (1, 0, 0), 5, 0.06, 0.06)
        pistol(m, 'arm', (0.2, 0.02, 0.0))
        if knight:
            m.lathe(B, [(0.1, zz), (0.12, zz + 0.06), (0.12, zz + 0.16), (0.08, zz + 0.24), (0.02, zz + 0.27)], SLATE4, n=16, metal=1)
            m.box(B, (0.105, 0, zz + 0.12), (0.05, 0.17, 0.03), INK, outline=False)
            m.path(B, [(-0.02, 0, zz + 0.25), (-0.1, 0, zz + 0.36), (-0.2, 0, zz + 0.31)], 0.05, 0.02, BLOOD)
        elif keg:
            m.ball(B, (0, 0, zz + 0.08), 0.105, PAPERD)
            for s in (1, -1):
                m.ball(B, (0.095, s * 0.04, zz + 0.1), 0.018, INK, outline=False)
            m.path(B, [(0, 0, zz + 0.17), (-0.02, 0.03, zz + 0.25), (0.04, 0.05, zz + 0.31)], 0.016, 0.014, PAPER)
            m.ball(B, (0.05, 0.055, zz + 0.33), 0.035, '#ffc257', glow=1.5, outline=False)
        else:
            m.ball(B, (0, 0, zz + 0.08), 0.11, PAPERD)
            for s in (1, -1):
                m.ball(B, (0.1, s * 0.042, zz + 0.1), 0.019, INK, outline=False)
            m.path(B, [(0.09, -0.05, zz + 0.04), (0.105, 0.0, zz + 0.025), (0.09, 0.05, zz + 0.04)], 0.01, 0.01, INK, outline=False)
            m.lathe(B, [(0.22, zz + 0.145), (0.2, zz + 0.165), (0.1, zz + 0.18), (0.085, zz + 0.28), (0.02, zz + 0.33)], UMBER3, n=18)
            m.ring(B, (0, 0, zz + 0.19), 0.1, 0.018, RUST, n=16)

    def pose(t):
        k = fall(t, 0.42)
        m.pose('arm', (0, -34 * k, 0), (-0.05 * k, 0, 0))
        m.pose('body', (0, (-16 if not jester else 14) * k, 0))
        m.show('flash', t is not None and t < 0.05)
    m.pose_fn = pose
    return m


# --- mine layers --------------------------------------------------------------------

def mines(v):
    clay, ice, quake = v == 'claymore_layer', v == 'frost_mine_layer', v == 'tremor_layer'
    m = Model(0.7, 0.7, headings=4, fire=(0, 0.1, 0.22, 0.4, 0.56, 0.72), end=0.86, outline=0.03)
    rim = {'mines': RUST, 'claymore_layer': OCHRE, 'frost_mine_layer': TEALL, 'tremor_layer': BLOOD}[v]
    m.ground(0.42, 0.42)
    m.box('base', (0, 0, 0.02), (0.84, 0.84, 0.04), SLATE7, bevel=0.012, metal=1)
    m.box('base', (0, 0, 0.042), (0.62, 0.62, 0.012), INK, bevel=0.0, outline=False)
    for s in (1, -1):
        m.box('base', (0, s * 0.365, 0.045), (0.72, 0.07, 0.03), rim, bevel=0.01)
        m.box('base', (s * 0.365, 0, 0.045), (0.07, 0.72, 0.03), rim, bevel=0.01)
        for q in (1, -1):
            m.ball('base', (s * 0.365, q * 0.365, 0.065), 0.035, SLATE4, metal=1)
    for s in (1, -1):  # the two doors, hinged along the road
        m.bone(f'd{s}', 'top', (0, s * 0.32, 0.06))
        m.box(f'd{s}', (0, -s * 0.158, 0), (0.62, 0.31, 0.028), SLATE6 if not ice else TEAL, bevel=0.008, metal=1)
        m.box(f'd{s}', (0, -s * 0.158, 0.018), (0.5, 0.2, 0.012), SLATE4 if not ice else TEALL, bevel=0.004, outline=False)
        for x in (-0.2, 0.2):
            m.cone(f'd{s}', (x, -0.03, 0.005), (x, 0.03, 0.005), 0.026, 0.026, OCHRE, seg=8)
        m.ring(f'd{s}', (0, -s * 0.25, 0.026), 0.04, 0.01, INK, outline=False, n=12)
    m.bone('rod', 'top', (0, 0, 0.05))
    m.cone('rod', (0, 0, 0), (0, 0, 1), 0.05, 0.05, SLATE4, seg=10)
    m.bone('lift', 'top', (0, 0, 0))
    if clay:
        m.box('lift', (0, 0, 0.12), (0.1, 0.42, 0.22), MOSS, bevel=0.03)
        for y in (-0.12, 0.0, 0.12):
            m.ball('lift', (-0.06, y, 0.13), 0.03, OCHRE, outline=False)
        m.cone('lift', (0, 0, 0.22), (0, 0, 0.3), 0.03, 0.03, RUST, seg=8)
    elif quake:
        for y in (-0.17, 0.0, 0.17):
            m.lathe('lift', [(0.06, 0), (0.085, 0.03), (0.085, 0.09), (0.05, 0.12)], RUST, loc=(0, y, 0.02), n=12)
            m.ball('lift', (0, y, 0.15), 0.03, OCHREL)
    else:
        m.ball('lift', (0, 0, 0.13), (0.16, 0.16, 0.125), SLATE8 if not ice else ICE, metal=1)
        m.ring('lift', (0, 0, 0.13), 0.16, 0.02, rim, n=18)
        for i in range(5):
            a = i / 5
            m.cone('lift', (0.09 * cos(a), 0.09 * sin(a), 0.22), (0.14 * cos(a), 0.14 * sin(a), 0.3), 0.022, 0.014, OCHRE if not ice else SPARK, seg=6)
        m.cone('lift', (0, 0, 0.24), (0, 0, 0.31), 0.03, 0.026, RUSTL if not ice else TEAL, seg=8)

    def pose(t):
        a = 0 if t is None else keys(t, (0, 35), (0.1, 118), (0.56, 118), (0.86, 0))
        for s in (1, -1):
            m.pose(f'd{s}', (-s * a, 0, 0))
        up = None if t is None or t > 0.45 else keys(t, (0, 0.02), (0.1, 0.07), (0.22, 0.2), (0.4, 0.46))
        m.pose('lift', loc=(0, 0, up or 0), scale=1 if up is not None and t > 0.05 else 0)
        m.pose('rod', scale=(1, 1, up) if up is not None and up > 0.1 else 0)
    m.pose_fn = pose
    return m

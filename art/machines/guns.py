"""Machines that aim and shoot: cannon, gatling, mortar, sniper and anti-air. Each builder takes the machine's id."""
import math

from kit import *  # noqa: F401,F403

KICK = (0, 0.07, 0.17, 0.3)


def cannon(v):
    if v == 'siege_bombard':
        return siege_bombard()
    long, twin = v == 'long_cannon', v == 'twin_cannon'
    m = Model(1.6 if twin else 1.2, 1.2, fire=KICK, end=0.46)
    z = m.turntable(0.47 if twin else 0.42, m.slab())
    wide = 0.3 if twin else 0.2
    trim = RUSTL if twin else OCHRE
    for s in (1, -1):
        m.cheek('top', [(-0.4, z), (0.3, z), (0.3, z + 0.18), (0.14, z + 0.37), (-0.08, z + 0.37), (-0.2, z + 0.24), (-0.4, z + 0.18)], s * wide, UMBER5)
        m.wheel('top', (0.05, s * (wide + 0.11), z + 0.22), 0.25, hub=trim)
    m.cone('top', (0.05, -wide - 0.1, z + 0.22), (0.05, wide + 0.1, z + 0.22), 0.03, 0.03, SLATE8)
    m.box('top', (-0.05, 0, z + 0.08), (0.6, wide * 1.8, 0.07), UMBER7)
    m.bone('gun', 'top', (0.02, 0, z + 0.38), (0, -7, 0))
    L = 0.94 if long else 0.66
    fat = 0.82 if twin or long else 1.0
    for y in (-0.15, 0.15) if twin else (0,):
        m.barrel('gun', [(-0.4, 0.1 * fat), (-0.36, 0.175 * fat), (-0.05, 0.17 * fat), (0.14, 0.15 * fat), (L - 0.14, 0.125 * fat), (L - 0.06, 0.165 * fat), (L, 0.16 * fat)], SLATE7, bore=0.1 * fat, y=y)
        m.ball('gun', (-0.44, y, 0), 0.06, trim, metal=1)
        for x, r in ((-0.31, 0.178), (0.1, 0.162)) + (((0.5, 0.14),) if long else ()):
            m.band('gun', x, r * fat, trim, 0.026, y=y)
        m.flash(f'flash{y}', 'gun', (L + 0.02, y, 0), 0.34 if twin else 0.42)
        m.muzzle('gun', (L, y, 0))

    def pose(t):
        k = fall(t, 0.46)
        m.pose('gun', (0, -3 * k, 0), (-0.2 * k, 0, 0))
        m.pose('top', loc=(-0.035 * k, 0, 0))
        for y in (-0.15, 0.15) if twin else (0,):
            m.show(f'flash{y}', t is not None and t < 0.05, spin=y * 200)
    m.pose_fn = pose
    return m


def siege_bombard():
    m = Model(1.6, 1.6, dirs=24, fire=(0, 0.09, 0.22, 0.42), end=0.7)
    z = m.turntable(0.62, m.slab(), rim=RUST)
    for x, y in ((0.55, -0.5), (0.4, -0.6), (0.55, -0.64)):
        m.ball('base', (x, y, 0.2), 0.1, SLATE8, metal=1)
    for s in (1, -1):
        m.box('top', (-0.04, s * 0.3, z + 0.12), (1.16, 0.17, 0.24), UMBER5, bevel=0.03)
        m.cheek('top', [(-0.12, z + 0.2), (0.36, z + 0.2), (0.28, z + 0.48), (0.0, z + 0.48)], s * 0.31, UMBER7, t=0.12)
        for x in (-0.5, 0.46):
            m.box('top', (x, s * 0.3, z + 0.12), (0.07, 0.19, 0.26), SLATE6, metal=1)
    for x in (-0.42, 0.0, 0.42):
        m.box('top', (x, 0, z + 0.08), (0.12, 0.5, 0.12), UMBER7)
    m.bone('gun', 'top', (0.12, 0, z + 0.46), (0, -14, 0))
    m.barrel('gun', [(-0.78, 0.12), (-0.74, 0.2), (-0.42, 0.2), (-0.4, 0.31), (0.42, 0.29), (0.46, 0.345), (0.56, 0.34)], SLATE7, bore=0.235)
    for x, r in ((-0.7, 0.21), (-0.36, 0.32), (-0.1, 0.312), (0.16, 0.306)):
        m.band('gun', x, r, RUST, 0.034)
    m.flash('flash', 'gun', (0.58, 0, 0), 0.62, petals=8)
    m.muzzle('gun', (0.56, 0, 0))

    def pose(t):
        k = fall(t, 0.7)
        m.pose('gun', (0, -3 * k, 0), (-0.22 * k, 0, 0))
        m.pose('top', loc=(-0.05 * k, 0, 0))
        m.show('flash', t is not None and t < 0.05)
    m.pose_fn = pose
    return m


def crank_boy(m, bone, cap=RUST, coat=TEAL):
    """Small figure winding the gatling, facing +X."""
    m.cone(bone, (0, 0, 0), (0, 0, 0.17), 0.07, 0.055, UMBER7)
    m.lathe(bone, [(0.075, 0.13), (0.085, 0.2), (0.06, 0.3)], coat, n=12)
    m.ball(bone, (0.015, 0, 0.37), 0.075, '#cdb79a')
    m.ball(bone, (-0.005, 0, 0.405), (0.082, 0.082, 0.055), cap)
    m.box(bone, (0.07, 0, 0.4), (0.07, 0.09, 0.02), cap)


def gatling(v):
    rotary, heavy, flak = v == 'rotary_gun', v == 'heavy_gatling', v == 'flak_gatling'
    k = 1.28 if heavy else 1.0
    m = Model(1.3 if heavy else 1.0, 1.3 if heavy else 1.0, fire=(0, 0.045, 0.09, 0.135), end=0.18, loop=True)
    z = m.turntable(0.35 * k, m.slab(), rim=RUST)
    m.lathe('base', [(0.2 * k, z), (0.12 * k, z + 0.07), (0.1 * k, z + 0.2 * k)], SLATE7, metal=1)
    up = -44 if flak else -5
    h = z + 0.33 * k
    for s in (1, -1):
        m.cheek('top', [(-0.12 * k, z + 0.17 * k), (0.1 * k, z + 0.17 * k), (0.07 * k, h + 0.04), (-0.07 * k, h + 0.04)], s * 0.17 * k, SLATE6, metal=1)
    m.box('top', (0, 0, z + 0.18 * k), (0.24 * k, 0.4 * k, 0.05), SLATE6, metal=1)
    m.bone('gun', 'top', (0, 0, h), (0, up, 0))
    n, L, ring, br = (8, 0.44, 0.115, 0.036) if rotary else (6, 0.62 * k, 0.1 * k, 0.041 * k)
    m.lathe('gun', [(0.06 * k, -0.36 * k), (0.135 * k, -0.33 * k), (0.15 * k, -0.02), (0.12 * k, 0.03)], RUST if not rotary else BRONZE, rot=(0, 90, 0), metal=1)
    m.bone('spin', 'gun')
    m.cone('spin', (0, 0, 0), (L - 0.03, 0, 0), 0.05 * k, 0.05 * k, SLATE8)
    for i in range(n):
        a = i * math.tau / n
        y, q = ring * math.cos(a), ring * math.sin(a)
        m.cone('spin', (0, y, q), (L, y, q), br, br, SLATE6, seg=10, metal=1)
        m.cone('spin', (L, y, q), (L + 0.006, y, q), br * 0.6, br * 0.6, INK, seg=8, outline=False)
        if flak:
            m.cone('spin', (L - 0.05, y, q), (L + 0.03, y, q), br * 0.9, br * 1.45, RUSTL, seg=10)
    for x in (0.13 * k, L - 0.1 * k):
        m.lathe('spin', [(ring + br * 1.05, x - 0.022 * k), (ring + br * 1.05, x + 0.022 * k)], OCHRE, rot=(0, 90, 0), metal=1)
    if rotary:
        m.lathe('top', [(0.1, 0.0), (0.13, 0.04), (0.13, 0.24), (0.07, 0.31)], BRONZE, loc=(-0.36, 0, z), metal=1)
        m.cone('top', (-0.36, 0, z + 0.28), (-0.36, 0, z + 0.46), 0.035, 0.045, SLATE8)
        m.rope('top', [(-0.36, 0.1, z + 0.2), (-0.26, 0.2, z + 0.26), (-0.12, 0.17, h)], 0.022, COPPER)
    else:
        m.lathe('gun', [(0.15 * k, -0.06 * k), (0.15 * k, 0.06 * k)], UMBER5, loc=(-0.16 * k, 0, 0.27 * k), rot=(90, 0, 0), n=18)
        m.ring('gun', (-0.16 * k, -0.06 * k, 0.27 * k), 0.12 * k, 0.018, OCHRE, rot=(90, 0, 0))
        m.ring('gun', (-0.16 * k, 0.06 * k, 0.27 * k), 0.12 * k, 0.018, OCHRE, rot=(90, 0, 0))
    m.bone('crank', 'gun', (-0.28 * k, -0.16 * k, 0))
    m.cone('crank', (0, 0, 0), (0, -0.05, 0), 0.03, 0.03, SLATE4, seg=10)
    m.cone('crank', (0, -0.05, 0), (0, -0.05, 0.13), 0.02, 0.02, SLATE4, seg=8)
    m.cone('crank', (0, -0.04, 0.13), (0, -0.13, 0.13), 0.025, 0.025, UMBER3, seg=8)
    if v == 'gatling':
        m.bone('boy', 'top', (-0.4, -0.12, z))
        crank_boy(m, 'boy')
    if heavy:
        for s in (1, -1):
            m.plate('gun', [(-0.24, 0), (0.26, 0), (0.3, 0.16), (0.2, 0.3), (-0.2, 0.3)], 0.05, SLATE6, loc=(0.24, s * 0.2, -0.1), rot=(90, 0, s * 74), bevel=0.012, metal=1)
            m.box('gun', (0.262, s * 0.235, 0.06), (0.03, 0.1, 0.13), RUSTL, rot=(0, 0, s * -16))
    if flak:
        m.ring('gun', (0.2, 0, 0.24), 0.09, 0.013, SLATE4, rot=(0, 90, 0))
        m.cone('gun', (0.2, 0, 0.1), (0.2, 0, 0.16), 0.013, 0.013, SLATE4, seg=6)
    m.flash('f0', 'gun', (L + 0.02, 0, ring * 0.7), 0.3 * k)
    m.flash('f1', 'gun', (L + 0.02, ring * 0.5, ring * 0.4), 0.2 * k, petals=5)
    m.muzzle('gun', (L, 0, ring * 0.7))

    def pose(t):
        p = (t or 0) / 0.18
        m.pose('spin', (p * 360 / n, 0, 0))
        m.pose('crank', (0, p * 360, 0))
        i = -1 if t is None else round(p * 4)
        m.pose('gun', loc=(-0.02 * (i in (0, 2)), 0, 0))
        m.show('f0', i == 0, spin=10)
        m.show('f1', i == 2, spin=40)
        if v == 'gatling':
            m.pose('boy', (0, 7 * sin(p) if t is not None else 0, 0))
    m.pose_fn = pose
    return m


def mortar(v):
    heavy, scatter, fire = v == 'heavy_mortar', v == 'scatter_mortar', v == 'incendiary_mortar'
    times = (0, 0.06, 0.12, 0.2, 0.34) if scatter else (0, 0.08, 0.2, 0.38)
    m = Model(1.4, 1.4, dirs=24, fire=times, end=0.6)
    z = m.turntable(0.52, m.slab(), rim=OCHRE if not fire else RUST)
    metal = {'mortar': BRONZE, 'heavy_mortar': SLATE7, 'scatter_mortar': SLATE6, 'incendiary_mortar': RUST}[v]
    trim = {'mortar': SLATE7, 'heavy_mortar': OCHRE, 'scatter_mortar': OCHRE, 'incendiary_mortar': SLATE7}[v]
    for x, y, c in ((0.52, -0.52, 0), (0.36, -0.56, 0), (0.55, -0.35, 0)):
        m.lathe('base', [(0.075, 0.0), (0.08, 0.1), (0.05, 0.19), (0.0, 0.24)], RUSTL if fire else SLATE7, loc=(x, y, 0.11), n=12, metal=1)
        m.ring('base', (x, y, 0.16), 0.08, 0.014, OCHRE)
    R1 = 0.3 if heavy else 0.23
    m.box('top', (-0.02, 0, z + 0.07), (0.86, 0.6, 0.14), UMBER5, bevel=0.03)
    for x in (-0.36, 0.32):
        m.box('top', (x, 0, z + 0.075), (0.07, 0.64, 0.16), SLATE7, metal=1)
    for s in (1, -1):
        m.cheek('top', [(-0.24, z + 0.13), (0.24, z + 0.13), (0.1, z + 0.42), (-0.1, z + 0.42)], s * (R1 + 0.05), UMBER7, t=0.08)
        m.cone('top', (0, s * (R1 - 0.02), z + 0.36), (0, s * (R1 + 0.13), z + 0.36), 0.065, 0.065, OCHRE, metal=1)
    m.bone('gun', 'top', (0, 0, z + 0.36), (0, -60, 0))
    L = 0.5 if heavy else 0.56
    if scatter:
        m.lathe('gun', [(0.2, -0.26), (0.24, -0.2), (0.24, 0.02), (0.2, 0.06)], UMBER7, rot=(0, 90, 0))
        tubes = [(0, 0)] + [(0.15 * math.cos(i * math.tau / 5), 0.15 * math.sin(i * math.tau / 5)) for i in range(5)]
        for i, (a, b) in enumerate(tubes):
            m.barrel('gun', [(-0.1, 0.075), (L - 0.1, 0.075), (L - 0.06, 0.09), (L, 0.09)], metal, bore=0.055, y=a, z=b)
        m.band('gun', 0.18, 0.225, trim, 0.026)
        for i in range(3):
            a, b = tubes[1 + i * 2]
            m.flash(f'f{i}', 'gun', (L + 0.02, a, b), 0.34)
        m.muzzle('gun', (L, *tubes[1]))
    else:
        m.barrel('gun', [(-0.34, R1 * 0.5), (-0.28, R1 * 0.95), (0.1, R1), (L - 0.12, R1 * 0.98), (L - 0.08, R1 * 1.16), (L, R1 * 1.14)], metal, bore=R1 * 0.74)
        for x in (-0.12, 0.16) + ((0.02,) if heavy else ()):
            m.band('gun', x, R1 * 1.01, trim, 0.03)
        m.flash('f0', 'gun', (L + 0.02, 0, 0), 0.62 if heavy else 0.52, petals=8)
        m.muzzle('gun', (L, 0, 0))
    if fire:
        m.lathe('top', [(0.1, -0.17), (0.13, -0.14), (0.13, 0.14), (0.1, 0.17)], SLATE6, loc=(-0.4, 0.0, z + 0.27), rot=(90, 0, 0), metal=1)
        m.rope('top', [(-0.36, 0.2, z + 0.28), (-0.24, 0.32, z + 0.4), (-0.06, 0.33, z + 0.36)], 0.028, COPPER)
        m.ball('gun', (L - 0.02, 0, 0), R1 * 0.6, '#ff9a3c', glow=1.3, outline=False)

    def pose(t):
        k = fall(t, 0.6)
        m.pose('gun', (0, 5 * k, 0), (-0.17 * k, 0, 0))
        m.pose('top', scale=(1 + 0.03 * k, 1 + 0.03 * k, 1 - 0.07 * k))
        for i in range(3 if scatter else 1):
            m.show(f'f{i}', t is not None and round(t / 0.06) == i and t < 0.15, spin=i * 25)
    m.pose_fn = pose
    return m


def sniper(v):
    nest, rail, spot = v == 'marksman_nest', v == 'railgun', v == 'spotter_tower'
    m = Model(0.9, 0.9, fire=(0, 0.08, 0.2, 0.4), end=0.7)
    z = m.slab(h=0.08)
    if nest:
        for a in range(4):
            x, y = 0.24 * math.cos(a * math.pi / 2 + math.pi / 4), 0.24 * math.sin(a * math.pi / 2 + math.pi / 4)
            m.cone('base', (x * 1.25, y * 1.25, z), (x, y, 0.62), 0.036, 0.034, UMBER7)
        for a in range(4):
            c, s = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
            m.cone('base', (0.26 * c - 0.26 * s, 0.26 * s + 0.26 * c, 0.2), (0.25 * c + 0.25 * s, 0.25 * s - 0.25 * c, 0.42), 0.018, 0.018, UMBER5, seg=6)
        m.lathe('base', [(0.3, 0.58), (0.34, 0.64), (0.36, 0.84), (0.33, 0.85), (0.3, 0.7)], UMBER5, n=14, smooth=False)
        m.ring('base', (0, 0, 0.8), 0.36, 0.02, SLATE6, metal=1)
        m.ring('base', (0, 0, 0.66), 0.345, 0.018, SLATE6, metal=1)
        h = 1.0
        m.lathe('top', [(0.15, 0.68), (0.17, 0.84), (0.12, 1.0), (0.05, 1.06)], MOSS, loc=(-0.08, 0, 0), n=14)
        m.ball('top', (-0.07, 0, 1.13), (0.115, 0.11, 0.12), MOSS)
        m.cone('top', (-0.12, 0, 1.19), (-0.24, 0, 1.25), 0.07, 0.0, MOSS)
        m.ball('top', (-0.015, 0, 1.12), (0.075, 0.075, 0.08), '#cdb79a')
        m.limb('top', (-0.05, -0.14, 0.98), (0.12, -0.08, 0.98), 0.045, 0.035, MOSS)
        m.limb('top', (-0.05, 0.14, 0.98), (0.22, 0.03, 0.99), 0.045, 0.035, MOSS)
    elif spot:
        for a in range(4):
            c, s = math.cos(a * math.pi / 2 + math.pi / 4), math.sin(a * math.pi / 2 + math.pi / 4)
            c2, s2 = math.cos(a * math.pi / 2 + math.pi * 0.75), math.sin(a * math.pi / 2 + math.pi * 0.75)
            m.cone('base', (0.4 * c, 0.4 * s, z), (0.2 * c, 0.2 * s, 0.92), 0.032, 0.028, UMBER5)
            for lo, hi, q0, q1 in ((0.14, 0.5, 0.39, 0.3), (0.5, 0.86, 0.3, 0.21)):
                m.cone('base', (q0 * c, q0 * s, lo), (q1 * c2, q1 * s2, hi), 0.017, 0.017, UMBER3, seg=6)
        m.lathe('base', [(0.26, 0.9), (0.28, 0.93), (0.28, 0.97)], UMBER7, n=8, smooth=False)
        m.ring('base', (0, 0, 1.0), 0.27, 0.018, OCHRE)
        h = 1.2
        m.cone('top', (0, 0, 0.96), (0, 0, h), 0.05, 0.04, SLATE7)
        m.cone('top', (-0.2, 0.0, 0.96), (-0.2, 0.0, 1.62), 0.018, 0.014, UMBER7)
        m.bone('flag', 'top', (-0.2, 0, 1.5))
        m.plate('flag', [(0, -0.09), (-0.28, -0.05), (-0.22, 0.0), (-0.28, 0.06), (0, 0.1)], 0.02, RUST, rot=(90, 0, 0))
    else:
        h = 0.62
        m.cone('base', (0, 0, h - 0.06), (0, 0, h - 0.16), 0.05, 0.08, SLATE7, metal=1)
        for a in (0.12, 0.12 + 1 / 3, 0.12 + 2 / 3):
            m.cone('base', (0.05 * cos(a), 0.05 * sin(a), h - 0.12), (0.34 * cos(a), 0.34 * sin(a), z), 0.03, 0.028, UMBER5 if not rail else SLATE6)
            m.ball('base', (0.34 * cos(a), 0.34 * sin(a), z), 0.045, SLATE7)
        if not rail:
            for x, y, s in ((-0.3, 0.12, 1), (-0.3, -0.12, 1), (-0.22, 0.0, 1)):
                m.ball('base', (x, y, z + (0.05 if y else 0.12)), (0.12, 0.1, 0.055), PAPERD)
    m.bone('gun', 'top', (0, 0, h), (0, -3, 0))
    if rail:
        for s in (1, -1):
            m.box('gun', (0.36, s * 0.07, 0), (1.04, 0.055, 0.11), SLATE4, metal=1)
        for i in range(4):
            m.box('gun', (0.05 + i * 0.22, 0, 0), (0.05, 0.25, 0.17), SLATE7, metal=1)
        m.box('gun', (0.42, 0, 0.0), (0.8, 0.045, 0.045), '#8fe0ea', glow=1.2, outline=False)
        m.box('gun', (-0.3, 0, 0), (0.32, 0.27, 0.24), UMBER7, bevel=0.03)
        for y in (-0.08, 0.0, 0.08):
            m.cone('gun', (-0.3, y, 0.1), (-0.3, y, 0.2), 0.033, 0.033, COPPER, metal=1)
        m.bone('hot', 'gun')
        m.box('hot', (0.44, 0, 0.0), (1.0, 0.09, 0.075), '#e6fcff', glow=1.7, outline=False)
        L = 0.9
        m.flash('flash', 'gun', (L, 0, 0), 0.38, hot='#ffffff', mid='#c5f4fb', cool='#6fc3d6')
    elif spot:
        m.barrel('gun', [(-0.24, 0.055), (0.02, 0.06), (0.03, 0.085), (0.3, 0.095), (0.33, 0.125), (0.4, 0.125)], OCHRE)
        for x, r in ((-0.22, 0.06), (0.05, 0.09)):
            m.band('gun', x, r, SLATE7, 0.02)
        m.cone('gun', (0.4, 0, 0), (0.41, 0, 0), 0.1, 0.1, '#8fd0d6', glow=0.9, outline=False)
        L = 0.42
        m.flash('flash', 'gun', (L, 0, 0), 0.36, hot='#ffffff', mid='#fff0bd', cool='#e2bd6e', petals=4)
    else:
        k = 0.86 if nest else 1.0
        m.box('gun', (-0.32 * k, 0, -0.035), (0.3 * k, 0.06, 0.12), UMBER3, rot=(0, -8, 0), bevel=0.02)
        m.box('gun', (-0.04, 0, 0), (0.36 * k, 0.075, 0.1), SLATE7, metal=1)
        m.box('gun', (0.2 * k, 0, -0.025), (0.3 * k, 0.065, 0.06), UMBER3)
        m.cone('gun', (0.1, 0, 0.012), (0.92 * k, 0, 0.012), 0.034, 0.028, SLATE6, seg=10, metal=1)
        m.cone('gun', (0.88 * k, 0, 0.012), (1.0 * k, 0, 0.012), 0.05, 0.05, SLATE7, seg=10, metal=1)
        m.cone('gun', (-0.2 * k, 0, 0.12), (0.14 * k, 0, 0.12), 0.046, 0.052, OCHRE, seg=12, metal=1)
        m.cone('gun', (0.14 * k, 0, 0.12), (0.147 * k, 0, 0.12), 0.04, 0.04, '#8fd0d6', glow=1.1, seg=12, outline=False)
        m.cone('gun', (-0.03, 0, 0.04), (-0.03, 0, 0.1), 0.02, 0.02, SLATE8, seg=6)
        L = 1.0 * k
        m.flash('flash', 'gun', (L, 0, 0.012), 0.36)
    m.muzzle('gun', (L, 0, 0.012))

    def pose(t):
        k = fall(t, 0.6)
        on = t is not None and t < 0.05
        m.pose('gun', (0, (-1 if spot else -5) * k, 0), ((-0.03 if spot else -0.15) * k, 0, 0))
        m.show('flash', on)
        if rail:
            m.show('hot', t is not None and t < 0.1)
        if nest:
            m.pose('top', (0, -5 * k, 0))
        if spot:
            m.pose('flag', (0, 0, 18 * k * (1 if t is None or t < 0.15 else -1)))
    m.pose_fn = pose
    return m


def antiair(v):
    if v == 'skyhook':
        return skyhook()
    quad, dual = v == 'flak_battery', v == 'dual_purpose'
    m = Model(1.5 if quad else 1.1, 1.2 if quad else 1.1, dirs=24 if quad else 32, fire=(0, 0.06, 0.13, 0.22), end=0.34)
    z = m.turntable(0.5 if quad else 0.4, m.slab(), rim=RUSTL)
    m.lathe('base', [(0.26, z), (0.17, z + 0.06), (0.14, z + 0.14)], SLATE7, metal=1)
    body, trim = (SLATE6, OCHRE) if dual else (SLATE4, RUSTL)
    w = 0.3 if quad else 0.2
    h = z + 0.4
    m.box('top', (-0.04, 0, z + 0.16), (0.44, w * 2 + 0.1, 0.08), SLATE6, bevel=0.02, metal=1)
    for s in (1, -1):
        m.cheek('top', [(-0.2, z + 0.18), (0.14, z + 0.18), (0.08, h + 0.05), (-0.08, h + 0.05)], s * w, body, t=0.06, metal=1)
        m.cone('top', (0, s * (w - 0.02), h), (0, s * (w + 0.07), h), 0.06, 0.06, trim, metal=1)
    if quad:
        for s in (1, -1):
            m.box('top', (-0.08, s * 0.45, z + 0.24), (0.3, 0.16, 0.2), UMBER5, bevel=0.02)
            m.box('top', (-0.08, s * 0.45, z + 0.35), (0.32, 0.18, 0.03), OCHRE)
    m.bone('gun', 'top', (0, 0, h), (0, -20 if dual else -50, 0))
    L = 0.7 if dual else 0.84
    tubes = [(0, 0)] if dual else [(y, q) for y in (-0.17, 0.17) for q in (-0.075, 0.075)] if quad else [(-0.09, 0), (0.09, 0)]
    r1 = 0.082 if dual else 0.05 if quad else 0.056
    m.box('gun', (-0.12, 0, 0), (0.36, w * 1.7, 0.26 if quad else 0.2), body, bevel=0.03, metal=1)
    m.box('gun', (-0.31, 0, 0), (0.08, w * 1.2, 0.16), trim, bevel=0.02)
    for i, (y, q) in enumerate(tubes):
        m.barrel('gun', [(0.0, r1 * 1.5), (0.2, r1 * 1.5), (0.22, r1), (L - 0.12, r1 * 0.9), (L - 0.08, r1 * 1.5), (L, r1 * 1.4)], SLATE7, bore=r1 * 0.75, y=y, z=q)
        m.band('gun', 0.2, r1 * 1.5, trim, 0.018, y=y, z=q)
        m.flash(f'f{i}', 'gun', (L + 0.01, y, q), 0.36 if dual else 0.27)
        m.muzzle('gun', (L, y, q))
    if dual:
        m.plate('gun', [(-0.3, -0.16), (-0.24, -0.26), (0.24, -0.26), (0.3, -0.16), (0.3, 0.2), (0.2, 0.3), (-0.2, 0.3), (-0.3, 0.2)], 0.05, OCHRE, loc=(0.18, 0, 0), rot=(90, 0, 90), bevel=0.014)
        m.box('gun', (0.208, 0, 0.19), (0.02, 0.24, 0.05), INK, outline=False)
    else:
        m.ring('gun', (0.26, 0, 0.24), 0.11, 0.014, OCHREL, rot=(0, 90, 0))
        m.cone('gun', (0.26, 0, 0.08), (0.26, 0, 0.35), 0.01, 0.01, OCHREL, seg=6)
        m.cone('gun', (0.26, -0.1, 0.24), (0.26, 0.1, 0.24), 0.01, 0.01, OCHREL, seg=6)

    def pose(t):
        k = fall(t, 0.34)
        m.pose('gun', loc=(-0.13 * k, 0, 0))
        for i in range(len(tubes)):
            m.show(f'f{i}', t is not None and t < 0.03 + 0.05 * (i % 2 == 1 and len(tubes) > 1) and not (t < 0.03 and i % 2 == 1), spin=i * 30)
    m.pose_fn = pose
    return m


def skyhook():
    m = Model(1.1, 1.1, fire=(0, 0.08, 0.25, 0.7, 0.95), end=1.15)
    z = m.turntable(0.4, m.slab(), rim=TEAL)
    m.lathe('base', [(0.26, z), (0.17, z + 0.06), (0.14, z + 0.14)], SLATE7, metal=1)
    h = z + 0.44
    m.box('top', (-0.02, 0, z + 0.16), (0.42, 0.5, 0.08), UMBER7, bevel=0.02)
    for s in (1, -1):
        m.cheek('top', [(-0.2, z + 0.18), (0.14, z + 0.18), (0.07, h + 0.05), (-0.07, h + 0.05)], s * 0.2, UMBER5, t=0.07)
    # Rope drum
    m.cone('top', (-0.28, -0.17, z + 0.3), (-0.28, 0.17, z + 0.3), 0.1, 0.1, PAPERD)
    for s in (1, -1):
        m.cone('top', (-0.28, s * 0.17, z + 0.3), (-0.28, s * 0.21, z + 0.3), 0.15, 0.15, UMBER5)
    m.bone('gun', 'top', (0, 0, h), (0, -46, 0))
    m.barrel('gun', [(-0.34, 0.07), (-0.3, 0.12), (0.06, 0.12), (0.1, 0.095), (0.48, 0.095), (0.5, 0.125), (0.56, 0.12)], TEAL, bore=0.08)
    for x in (-0.24, 0.0):
        m.band('gun', x, 0.122, OCHRE, 0.022)
    m.bone('spear', 'gun')
    m.cone('spear', (0.5, 0, 0), (0.86, 0, 0), 0.032, 0.032, UMBER3, seg=8)
    m.cone('spear', (0.84, 0, 0), (1.1, 0, 0), 0.075, 0.0, SLATE4, seg=8, metal=1)
    for a in (0, 1 / 3, 2 / 3):
        m.cone('spear', (0.92, 0.03 * cos(a), 0.03 * sin(a)), (0.78, 0.15 * cos(a), 0.15 * sin(a)), 0.026, 0.0, SLATE4, seg=6)
    m.flash('flash', 'gun', (0.58, 0, 0), 0.34)
    m.muzzle('gun', (0.9, 0, 0))

    def pose(t):
        k = fall(t, 0.6)
        m.pose('gun', loc=(-0.16 * k, 0, 0))
        m.show('flash', t is not None and t < 0.05)
        m.pose('spear', loc=(keys(t, (0.6, -0.55), (1.1, 0.0)) if t is not None else 0, 0, 0), scale=1 if t is None or t > 0.6 else 0)
    m.pose_fn = pose
    return m

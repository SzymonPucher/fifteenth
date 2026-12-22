"""The strange machines, first half: arc coils, frost emitters, tar throwers and mirrors."""
from kit import *  # noqa: F401,F403

SPARK, SPARKD = '#e9feff', '#7fd3e0'


def zap(m, name, parent, pts, r=0.02, color=SPARK, glow=1.8):
    """Bright zigzag, hidden until shown."""
    b = m.bone(name, parent)
    for p, q in zip(pts, pts[1:]):
        m.cone(b, p, q, r, r, color, seg=6, glow=glow, outline=False)
    m.pose(b, scale=0)


def coil(m, bone, z, n, r0, r1, gap=0.072, t=0.032, color=COPPER):
    for i in range(n):
        m.ring(bone, (0, 0, z + i * gap), r0 + (r1 - r0) * i / max(1, n - 1), t, color, n=22, metal=1)


def arc(v):
    storm, lance, net = v == 'storm_coil', v == 'lance_coil', v == 'static_net'
    m = Model(1, 1, fire=(0, 0.06, 0.13, 0.22), end=0.32)
    z = m.slab()
    m.lathe('base', [(0.37, z), (0.37, z + 0.05), (0.24, z + 0.1), (0.13, z + 0.14), (0.11, z + 0.56)], SLATE7, metal=1, n=22)
    m.ring('base', (0, 0, z + 0.04), 0.37, 0.018, TEAL)
    coil(m, 'base', z + 0.18, 5, 0.23 if storm else 0.19, 0.15 if storm else 0.13)
    h = z + 0.58
    m.lathe('base', [(0.16, h - 0.04), (0.18, h - 0.02), (0.18, h + 0.01), (0.1, h + 0.03)], PAPERD, n=18)
    glow = dict(hot='#ffffff', mid=SPARK, cool=SPARKD)
    if storm:
        m.lathe('top', [(0.12, h + 0.02), (0.09, h + 0.12), (0.08, h + 0.2)], SLATE7, metal=1)
        m.ring('top', (0, 0, h + 0.2), 0.2, 0.075, TEAL, n=24, metal=1)
        m.bone('hot', 'top', (0, 0, h + 0.2))
        m.ring('hot', (0, 0, 0), 0.2, 0.09, SPARKD, n=24, glow=1.3, outline=False)
        tips = []
        for i in range(5):
            a = i / 5
            q = 1.25 if i == 0 else 1.0
            p1, p2 = (0.24 * cos(a), 0.24 * sin(a), h + 0.26), (0.36 * q * cos(a), 0.36 * q * sin(a), h + 0.44)
            m.cone('top', p1, p2, 0.035, 0.02, OCHRE, seg=8, metal=1)
            m.ball('top', p2, 0.045, OCHREL)
            tips.append(p2)
        m.cone('top', (0, 0, h + 0.2), (0, 0, h + 0.56), 0.04, 0.02, OCHRE, seg=8)
        m.ball('top', (0, 0, h + 0.58), 0.07, TEALL)
        for i, p in enumerate(tips):
            zap(m, f'z{i}', 'top', [(0, 0, h + 0.58), (p[0] * 0.4 - 0.03, p[1] * 0.4 + 0.04, h + 0.62), (p[0] * 0.7 + 0.03, p[1] * 0.7 - 0.03, h + 0.5), p])
        m.flash('flash', 'top', tips[0], 0.34, **glow)
        m.muzzle('top', tips[0])
        n = 5
    elif lance:
        m.lathe('top', [(0.14, h + 0.02), (0.14, h + 0.06), (0.09, h + 0.12)], SLATE6, metal=1)
        for s in (1, -1):
            m.cheek('top', [(-0.1, h + 0.05), (0.1, h + 0.05), (0.05, h + 0.24), (-0.05, h + 0.24)], s * 0.12, SLATE6, t=0.05, metal=1)
        m.bone('gun', 'top', (0, 0, h + 0.2), (0, -5, 0))
        m.barrel('gun', [(-0.32, 0.05), (-0.29, 0.11), (-0.06, 0.12), (0.0, 0.08), (0.1, 0.05), (0.62, 0.028)], TEAL)
        m.ball('gun', (-0.36, 0, 0), 0.07, OCHRE, metal=1)
        for i in range(5):
            m.ring('gun', (0.06 + i * 0.105, 0, 0), 0.12 - i * 0.015, 0.024, COPPER, rot=(0, 90, 0), metal=1)
        m.ball('gun', (0.64, 0, 0), 0.055, OCHREL, metal=1)
        m.bone('hot', 'gun')
        for i in range(5):
            m.ring('hot', (0.06 + i * 0.105, 0, 0), 0.12 - i * 0.015, 0.034, SPARKD, rot=(0, 90, 0), glow=1.5, outline=False)
        m.flash('flash', 'gun', (0.66, 0, 0), 0.4, **glow)
        m.muzzle('gun', (0.66, 0, 0))
        n = 0
    elif net:
        m.lathe('top', [(0.14, h + 0.02), (0.14, h + 0.06), (0.06, h + 0.1), (0.05, h + 0.2)], SLATE6, metal=1)
        m.ball('top', (-0.06, 0, h + 0.3), 0.13, TEAL)
        m.bone('hoop', 'top', (0.16, 0, h + 0.3), (0, -12, 0))
        m.ring('hoop', (0, 0, 0), 0.29, 0.03, COPPER, rot=(0, 90, 0), n=24, metal=1)
        for s in (1, -1):
            m.cone('top', (-0.04, s * 0.08, h + 0.16), (0.17, s * 0.27, h + 0.28), 0.025, 0.02, SLATE4, seg=8)
        for q in (-0.15, 0.0, 0.15):
            r = (0.29 ** 2 - q * q) ** 0.5
            m.cone('hoop', (0, q, -r), (0, q, r), 0.011, 0.011, TEALL, seg=6, outline=False)
            m.cone('hoop', (0, -r, q), (0, r, q), 0.011, 0.011, TEALL, seg=6, outline=False)
        m.bone('hot', 'hoop')
        for q in (-0.15, 0.0, 0.15):
            r = (0.29 ** 2 - q * q) ** 0.5
            m.cone('hot', (0.01, q, -r), (0.01, q, r), 0.026, 0.026, SPARK, seg=6, glow=1.7, outline=False)
            m.cone('hot', (0.01, -r, q), (0.01, r, q), 0.026, 0.026, SPARK, seg=6, glow=1.7, outline=False)
        m.flash('flash', 'hoop', (0.04, 0, 0), 0.36, petals=8, **glow)
        m.muzzle('hoop', (0.05, 0, 0))
        n = 0
    else:
        m.lathe('top', [(0.13, h + 0.02), (0.13, h + 0.06), (0.08, h + 0.09)], SLATE6, metal=1)
        m.ball('top', (0, 0, h + 0.2), 0.14, TEAL)
        m.ball('top', (-0.05, -0.06, h + 0.26), 0.035, '#d9f3f0', glow=0.9, outline=False)
        m.bone('hot', 'top', (0, 0, h + 0.2))
        m.ball('hot', (0, 0, 0), 0.155, SPARK, glow=1.5, outline=False)
        tips = []
        for s in (1, -1):
            pts = [(-0.02, s * 0.12, h + 0.06), (0.06, s * 0.23, h + 0.15), (0.2, s * 0.22, h + 0.28), (0.33, s * 0.12, h + 0.33)]
            m.path('top', pts, 0.036, 0.024, COPPER, metal=1)
            m.ball('top', (0.35, s * 0.1, h + 0.34), 0.05, OCHREL, metal=1)
            tips.append((0.35, s * 0.1, h + 0.34))
        for i, p in enumerate(tips):
            zap(m, f'z{i}', 'top', [(0.08, p[1] * 0.4, h + 0.3), (0.16, p[1] * 1.5, h + 0.38), (0.24, p[1] * 0.3, h + 0.3), p])
        m.flash('flash', 'top', (0.38, 0, h + 0.34), 0.34, **glow)
        m.muzzle('top', (0.4, 0, h + 0.34))
        n = 2

    def pose(t):
        i = -1 if t is None else [0, 0.06, 0.13, 0.22].index(t) if t in (0, 0.06, 0.13, 0.22) else 3
        m.show('flash', i == 0, spin=8)
        m.show('hot', 0 <= i < 3, scale=(1.0, 1.0, 0.98)[i] if 0 <= i < 3 else 1)
        for k in range(n):
            m.show(f'z{k}', i in (0, 1) and (k + i) % 2 == 0 or i == 2 and k % 2 == 1)
        if lance:
            m.pose('gun', loc=(-0.07 * fall(t, 0.3), 0, 0))
        if net:
            m.pose('hoop', (0, 0, 0), (0.09 * fall(t, 0.3), 0, 0), 1 + 0.12 * fall(t, 0.3))
    m.pose_fn = pose
    return m


# --- frost -------------------------------------------------------------------

def crystal(m, bone, loc, r, h, color=ICE, rot=(0, 0, 0), n=6, **k):
    m.lathe(bone, [(0.004, -h * 0.4), (r, -h * 0.05), (r * 0.82, h * 0.25), (0.004, h * 0.6)], color, loc=loc, rot=rot, n=n, smooth=False, **k)


def frost(v):
    snap, engine, split = v == 'cold_snap', v == 'glacier_engine', v == 'shatter_emitter'
    m = Model(1.5 if engine else 1, 1.5 if engine else 1, dirs=1, fire=(0, 0.07, 0.16, 0.3, 0.46), end=0.62, idle=8, idle_time=2.4)
    z = m.slab()
    core = '#e8fbff'
    if engine:
        m.box('base', (0, 0, z + 0.12), (1.12, 1.12, 0.24), SLATE7, bevel=0.04, metal=1)
        for x in (-1, 1):
            for y in (-1, 1):
                m.box('base', (x * 0.46, y * 0.46, z + 0.5), (0.12, 0.12, 0.62), SLATE6, bevel=0.02, metal=1)
                m.ball('base', (x * 0.46, y * 0.46, z + 0.84), 0.075, TEAL)
        for q in (-0.28, 0.0, 0.28):
            m.box('base', (q, -0.565, z + 0.12), (0.18, 0.02, 0.1), '#8fd0d6', glow=0.8, outline=False)
        m.ring('base', (0.565, -0.26, z + 0.13), 0.09, 0.022, OCHRE, rot=(0, 90, 0))
        m.cone('base', (0.56, -0.26, z + 0.13), (0.572, -0.26, z + 0.13), 0.08, 0.08, PAPER, outline=False)
        m.cone('base', (0.575, -0.26, z + 0.13), (0.575, -0.21, z + 0.18), 0.012, 0.008, BLOOD, seg=5, outline=False)
        m.path('base', [(0.6, 0.22, z + 0.1), (0.68, 0.22, z + 0.2), (0.66, 0.22, z + 0.42), (0.5, 0.2, z + 0.5)], 0.05, 0.05, COPPER, metal=1)
        m.box('top', (0, 0, z + 0.55), (0.76, 0.76, 0.66), ICE, bevel=0.07)
        for a, b, c, r in ((0.2, -0.24, 0.92, 0.12), (-0.16, -0.12, 0.98, 0.16), (0.12, 0.2, 0.94, 0.13), (-0.24, 0.24, 0.9, 0.1)):
            crystal(m, 'top', (a, b, z + c), r, r * 3.2, FROST if r < 0.13 else ICE, rot=(b * 60, a * 60, 0))
        m.bone('hot', 'top', (0, 0, z + 0.55))
        m.box('hot', (0, 0, 0), (0.8, 0.8, 0.7), core, bevel=0.07, glow=1.25, outline=False)
        R, zz = 0.5, z + 0.5
    elif snap:
        m.lathe('base', [(0.36, z), (0.38, z + 0.05), (0.34, z + 0.14), (0.38, z + 0.2), (0.3, z + 0.2)], TEAL, n=24, metal=1)
        m.cone('base', (0, 0, z + 0.16), (0, 0, z + 0.21), 0.31, 0.31, '#cfeef3', glow=0.8, outline=False)
        for i in range(8):
            a = i / 8
            m.bone(f's{i}', 'top', (0.29 * cos(a), 0.29 * sin(a), z + 0.2), (0, 26, a * 360))
            crystal(m, f's{i}', (0, 0, 0.12), 0.07, 0.4 if i % 2 else 0.54, ICE if i % 2 else FROST)
        m.bone('orb', 'top', (0, 0, z + 0.42))
        crystal(m, 'orb', (0, 0, 0), 0.13, 0.34, ICE, n=5)
        m.bone('hot', 'top', (0, 0, z + 0.4))
        m.ball('hot', (0, 0, 0), 0.2, core, glow=1.6, outline=False)
        R, zz = 0.4, z + 0.4
    else:
        m.lathe('base', [(0.34, z), (0.32, z + 0.05), (0.17, z + 0.12), (0.13, z + 0.2), (0.16, z + 0.26), (0.32, z + 0.34), (0.34, z + 0.4), (0.27, z + 0.4)], TEAL if not split else SLATE7, n=24, metal=1)
        m.cone('base', (0, 0, z + 0.36), (0, 0, z + 0.405), 0.28, 0.28, '#cfeef3', glow=0.8, outline=False)
        for i in range(4):
            a = i / 4 + 0.125
            m.path('base', [(0.3 * cos(a), 0.3 * sin(a), z + 0.36), (0.38 * cos(a), 0.38 * sin(a), z + 0.48), (0.33 * cos(a), 0.33 * sin(a), z + 0.62)], 0.035, 0.012, SLATE6 if not split else TEAL)
        m.bone('main', 'top', (0, 0, z + 0.66))
        if split:
            for s in (1, -1):
                m.bone(f'half{s}', 'main', (0, 0, 0), (0, 0, 45))
                m.plate(f'half{s}', [(s * 0.02, -0.26), (s * 0.13, -0.08), (s * 0.15, 0.1), (s * 0.03, 0.42), (s * 0.06, 0.2), (s * 0.015, 0.06), (s * 0.05, -0.08)][::s], 0.18, ICE if s > 0 else FROST, rot=(90, 0, 0), bevel=0.03)
        else:
            crystal(m, 'main', (0, 0, 0), 0.17, 0.62)
        m.bone('ring', 'top', (0, 0, z + 0.58))
        for i in range(4):
            a = i / 4
            crystal(m, 'ring', (0.29 * cos(a), 0.29 * sin(a), 0.05 * (-1) ** i), 0.06, 0.24, FROST, rot=(0, 20, a * 360), n=5)
        m.bone('hot', 'top', (0, 0, z + 0.64))
        m.ball('hot', (0, 0, 0), 0.24, core, glow=1.5, outline=False)
        R, zz = 0.36, z + 0.5
    # Shards of cold thrown out on a pulse
    m.bone('burst', 'top', (0, 0, zz))
    for i in range(12):
        a = i / 12 + 0.02
        m.bone(f'b{i}', 'burst', (0, 0, 0), (0, 0, a * 360))
        m.cone(f'b{i}', (R, 0, 0), (R + 0.24, 0, 0), 0.035, 0.0, core, seg=5, glow=1.4, outline=False)

    def pose(t):
        k = fall(t, 0.5)
        i = -1 if t is None else 0 if t < 0.03 else 1 if t < 0.1 else 2 if t < 0.2 else 3
        m.show('hot', i in (0, 1), scale=(1.15, 0.8)[max(0, i)] if i in (0, 1) else 1)
        m.pose('burst', scale=(0.7, 1.0, 1.2)[i] if 0 <= i < 3 else 0)
        if engine:
            m.pose('top', scale=(1 + 0.06 * k, 1 + 0.06 * k, 1 + 0.03 * k))
            return
        if snap:
            for j in range(8):
                m.pose(f's{j}', (0, 16 * k, 0), (0.07 * k * cos(j / 8), 0.07 * k * sin(j / 8), 0), 1 + 0.4 * k)
            m.pose('orb', (0, 0, 90 * k), (0, 0, 0.06 * k))
            return
        m.pose('main', (0, 0, 60 * k), (0, 0, 0.08 * k), 1 + 0.22 * k)
        m.pose('ring', (0, 0, 45 * k), scale=1 + 0.5 * k)
        if split:
            for s in (1, -1):
                m.pose(f'half{s}', loc=(s * 0.1 * k, s * 0.1 * k, 0))

    def idle(p):
        if engine:
            m.pose('top', loc=(0.008 * sin(p * 2), 0.008 * cos(p * 2), 0.012 * sin(p)))
        elif snap:
            m.pose('orb', (0, 0, 72 * p), (0, 0, 0.03 * sin(p)))
            for j in range(8):
                m.pose(f's{j}', (0, 3 * sin(p, j / 8), 0))
        else:
            m.pose('main', (0, 0, 0 if split else 60 * p), (0, 0, 0.035 * sin(p)))
            m.pose('ring', (0, 0, 90 * p), (0, 0, 0.03 * sin(p, 0.3)))
            if split:
                for s in (1, -1):
                    m.pose(f'half{s}', loc=(s * 0.012 * (1 + sin(p)), s * 0.012 * (1 + sin(p)), 0))
    m.pose_fn, m.idle_fn = pose, idle
    return m


# --- tar ----------------------------------------------------------------------

def splat(m, name, parent, loc, size, color, shine):
    """Gob of pitch leaving a muzzle along +X, hidden until shown."""
    b = m.bone(name, parent, loc)
    s = size
    m.ball(b, (s * 0.35, 0, 0), (s * 0.62, s * 0.46, s * 0.46), color)
    for x, y, q, r in ((1.12, 0.3, 0.2, 0.26), (1.2, -0.28, 0.02, 0.22), (0.95, -0.05, 0.52, 0.2)):
        m.ball(b, (s * x, s * y, s * q), s * r, color)
        m.ball(b, (s * (x + 0.02), s * (y - 0.1), s * (q + 0.14)), s * r * 0.4, shine, glow=0.8, outline=False)
    m.ball(b, (s * 0.3, -s * 0.2, s * 0.3), (s * 0.22, s * 0.12, s * 0.12), shine, glow=0.8, outline=False)
    m.pose(b, scale=0)


def tar(v):
    pitch, oil, glue = v == 'pitch_cannon', v == 'oil_sprayer', v == 'glue_mortar'
    m = Model(1.2, 1.0, fire=(0, 0.08, 0.2, 0.4), end=0.7)
    goo, shine = ('#e6d9ae', '#fff8dd') if glue else ('#5a3d12', '#ffd77a') if oil else ('#26232a', '#a9b3bd')
    z = m.turntable(0.42, m.slab(), rim=OCHRE)
    # A cask of the stuff stands by
    m.lathe('base', [(0.09, 0), (0.115, 0.08), (0.115, 0.13), (0.09, 0.21)], UMBER5, loc=(0.44, -0.33, 0.11), n=14)
    for q in (0.045, 0.165):
        m.ring('base', (0.44, -0.33, 0.11 + q), 0.105, 0.014, SLATE6)
    m.cone('base', (0.44, -0.33, 0.31), (0.44, -0.33, 0.325), 0.08, 0.08, goo, outline=False)
    if oil:
        for s in (1, -1):
            m.cheek('top', [(-0.42, z), (0.06, z), (0.0, z + 0.2), (-0.36, z + 0.2)], s * 0.15, SLATE6, metal=1)
        m.lathe('top', [(0.1, -0.31), (0.2, -0.26), (0.22, -0.2), (0.22, 0.2), (0.2, 0.26), (0.1, 0.31)], OCHRE, loc=(-0.18, 0, z + 0.33), rot=(0, 90, 0), metal=1)
        for x in (-0.36, -0.0):
            m.band('top', x, 0.225, SLATE7, 0.022, z=z + 0.33)
        m.ring('top', (-0.18, -0.215, z + 0.38), 0.055, 0.016, SLATE7, rot=(80, 0, 0))
        m.bone('pump', 'top', (-0.24, 0, z + 0.55))
        m.cone('pump', (0, 0, -0.02), (0, 0, 0.14), 0.022, 0.022, SLATE4, seg=8)
        m.cone('pump', (0, -0.11, 0.15), (0, 0.11, 0.15), 0.028, 0.028, UMBER3, seg=8)
        m.bone('gun', 'top', (0.04, 0, z + 0.36), (0, -14, 0))
        m.barrel('gun', [(0.0, 0.07), (0.1, 0.05), (0.44, 0.045), (0.47, 0.06), (0.6, 0.12), (0.63, 0.12)], COPPER, bore=0.095)
        m.band('gun', 0.16, 0.055, SLATE7, 0.02)
        L, big = 0.62, 0.26
    elif pitch or glue:
        R = 0.2 if pitch else 0.17
        m.box('top', (-0.02, 0, z + 0.06), (0.76, 0.46, 0.12), UMBER5, bevel=0.03)
        for x in (-0.3, 0.28):
            m.box('top', (x, 0, z + 0.065), (0.06, 0.5, 0.14), SLATE7, metal=1)
        for s in (1, -1):
            m.cheek('top', [(-0.2, z + 0.12), (0.2, z + 0.12), (0.08, z + 0.38), (-0.08, z + 0.38)], s * (R + 0.05), UMBER7, t=0.07)
            m.cone('top', (0, s * R, z + 0.32), (0, s * (R + 0.12), z + 0.32), 0.05, 0.05, OCHRE)
        m.bone('gun', 'top', (0, 0, z + 0.34), (0, -24 if pitch else -58, 0))
        L = 0.52 if pitch else 0.56
        body = SLATE8 if pitch else UMBER3
        m.barrel('gun', [(-0.34, R * 0.6), (-0.28, R * 1.08), (0.05, R * 1.1), (L - 0.1, R * 0.95), (L - 0.04, R * 1.2), (L, R * 1.18)], body, metal=1 if pitch else 0)
        for x, r in ((-0.2, 1.12), (0.08, 1.12), (L - 0.16, 1.0)):
            m.band('gun', x, R * r, OCHRE if pitch else SLATE6, 0.024)
        m.ball('gun', (L - 0.03, 0, 0), (R * 0.5, R * 0.98, R * 0.98), goo)
        for a, q in ((0.6, 0.18), (0.72, 0.26), (0.86, 0.16)):  # drips under the lip
            y, w = R * 1.12 * cos(a), R * 1.12 * sin(a)
            m.limb('gun', (L - 0.02, y, w), (L - 0.02 - q * 0.4, y * 1.05, w * 1.08), 0.045, 0.03, goo)
        big = 0.36
    else:
        m.lathe('top', [(0.2, z), (0.22, z + 0.04), (0.2, z + 0.12)], RUST, loc=(-0.08, 0, 0), n=16)
        for a in (0.55, 0.7, 0.85, 1.0):
            m.box('top', (-0.08 + 0.205 * cos(a), 0.205 * sin(a), z + 0.07), (0.05, 0.05, 0.05), '#ff9a3c', rot=(0, 0, a * 360), glow=1.3, outline=False)
        m.lathe('top', [(0.16, z + 0.12), (0.29, z + 0.2), (0.32, z + 0.34), (0.29, z + 0.46), (0.33, z + 0.5), (0.3, z + 0.52), (0.26, z + 0.49)], SLATE8, loc=(-0.08, 0, 0), n=22, metal=1)
        m.cone('top', (-0.08, 0, z + 0.46), (-0.08, 0, z + 0.5), 0.27, 0.27, goo)
        m.ring('top', (-0.08, 0, z + 0.34), 0.32, 0.022, OCHRE, n=22)
        for x, y, r in ((-0.2, -0.1, 0.05), (0.02, -0.14, 0.035), (-0.06, 0.12, 0.045)):
            m.ball('top', (x, y, z + 0.5), r, '#34313a', outline=False)
        m.bone('press', 'top', (-0.08, 0, z + 0.72))
        m.cone('press', (0, 0, -0.18), (0, 0, 0.1), 0.03, 0.03, SLATE4, seg=8, metal=1)
        m.cone('press', (0, 0, -0.17), (0, 0, -0.12), 0.17, 0.15, SLATE6, metal=1)
        m.cone('press', (0, -0.2, 0.1), (0, 0.2, 0.1), 0.032, 0.032, UMBER3, seg=8)
        m.bone('gun', 'top', (0.14, 0, z + 0.3), (0, -30, 0))
        m.barrel('gun', [(0.0, 0.13), (0.1, 0.1), (0.3, 0.09), (0.36, 0.14), (0.42, 0.145)], SLATE7, bore=0.1)
        m.band('gun', 0.1, 0.11, OCHRE, 0.022)
        m.limb('gun', (0.4, 0, -0.12), (0.37, 0, -0.24), 0.045, 0.026, goo)
        L, big = 0.42, 0.34
    splat(m, 'splat', 'gun', (L, 0, 0), big, goo, shine)
    m.muzzle('gun', (L, 0, 0))

    def pose(t):
        k = fall(t, 0.6)
        m.pose('gun', (0, 4 * k, 0), (-0.13 * k, 0, 0))
        m.show('splat', t is not None and t < 0.1, scale=1 if t is None or t < 0.04 else 1.25)
        if t is not None and 0.04 < t < 0.1:
            m.pose('splat', loc=(0.16, 0, 0), scale=0.8)
        if v == 'tar':
            m.pose('press', loc=(0, 0, -0.17 * fall(t, 0.7) ** 0.6 if t is not None else 0))
        if oil:
            m.pose('pump', loc=(0, 0, -0.12 * fall(t, 0.7) ** 0.6 if t is not None else 0))
    m.pose_fn = pose
    return m


# --- mirrors --------------------------------------------------------------------

SILVER, GLARE = '#b9d3d6', '#f2feff'


def pane(m, bone, w, h, frame, trim, crack=False):
    """Silvered glass in a frame, facing +X and centred on the bone."""
    c = 0.09
    shape = lambda a, b: [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]
    m.plate(bone, shape(w, h), 0.075, frame, rot=(90, 0, 90), bevel=0.02, metal=0 if crack else 1)
    m.plate(bone, shape(w - 0.055, h - 0.055), 0.03, SILVER, loc=(0.035, 0, 0), rot=(90, 0, 90), outline=False)
    for y, t in ((-w * 0.25, 0.05), (w * 0.12, 0.024)):  # glare
        q = h * 0.62
        m.plate(bone, [(y - t, -q), (y + t, -q), (y + t + q * 0.5, q), (y - t + q * 0.5, q)], 0.006, GLARE, loc=(0.053, -q * 0.12, 0), rot=(90, 0, 90), glow=1.0, outline=False)
    if crack:
        pts = [(-0.02, h - 0.06), (0.05, h * 0.45), (-0.05, h * 0.12), (0.04, -h * 0.3), (-0.03, -h + 0.06)]
        for (a, b), (d, e) in zip(pts, pts[1:]):
            m.cone(bone, (0.058, a, b), (0.058, d, e), 0.014, 0.014, INK, seg=5, outline=False)
        for (a, b), (d, e) in (((0.05, h * 0.45), (w - 0.08, h * 0.62)), ((-0.05, h * 0.12), (-w + 0.08, h * 0.3)), ((0.04, -h * 0.3), (w - 0.08, -h * 0.5))):
            m.cone(bone, (0.058, a, b), (0.058, d, e), 0.01, 0.006, INK, seg=5, outline=False)
    else:
        for y in (-w, w):
            m.ball(bone, (0, y, 0), 0.05, trim, metal=1)
        m.ball(bone, (0, 0, h), 0.055, trim, metal=1)
    m.plate(bone, shape(w * 0.55, h * 0.55), 0.03, trim if not crack else UMBER7, loc=(-0.045, 0, 0), rot=(90, 0, 90), outline=False)


def mirror(v):
    prism, twin, crack = v == 'prism_array', v == 'twin_mirror', v == 'cracked_mirror'
    m = Model(1, 1, fire=(0, 0.07, 0.16, 0.3), end=0.4)
    m.facing = 0.15
    z = m.turntable(0.36, m.slab(), rim=TEALL if not crack else UMBER3)
    if prism:
        m.lathe('top', [(0.2, z), (0.22, z + 0.05), (0.1, z + 0.12), (0.08, z + 0.24), (0.3, z + 0.3), (0.3, z + 0.34)], SLATE6, n=20, metal=1)
        cols = ('#9fd4d0', '#c5e6ee', '#b7a3cf')
        for i, y in enumerate((-0.23, 0.0, 0.23)):
            x = 0.03 + 0.06 * (y == 0)
            m.bone(f'p{i}', 'top', (x, y, z + 0.6 + 0.06 * (y == 0)), (0, 0, -y * 60))
            m.plate(f'p{i}', [(-0.12, -0.2), (0.12, -0.2), (0.0, 0.26)], 0.17, cols[i], rot=(90, 0, 90), bevel=0.02)
            m.plate(f'p{i}', [(-0.05, -0.12), (0.0, -0.12), (0.02, 0.1)], 0.18, GLARE, rot=(90, 0, 90), glow=1.0, outline=False)
            m.cone('top', (x, y, z + 0.32), (x, y, z + 0.42), 0.03, 0.05, OCHRE)
            m.bone(f'g{i}', f'p{i}')
            m.plate(f'g{i}', [(-0.075, -0.15), (0.075, -0.15), (0.0, 0.12)], 0.2, GLARE, rot=(90, 0, 90), glow=1.6, outline=False)
        h = z + 0.62
    else:
        m.lathe('top', [(0.16, z), (0.17, z + 0.05), (0.07, z + 0.1), (0.06, z + 0.2)], SLATE6 if not crack else UMBER5, n=18, metal=1)
        w, hh = (0.2, 0.32) if twin else (0.29, 0.34)
        h = z + 0.2 + hh + 0.06
        frame, trim = (UMBER5, UMBER3) if crack else (OCHRE, OCHREL) if twin else (SLATE7, OCHRE)
        for i, s in enumerate((1, -1) if twin else (0,)):
            m.bone(f'p{i}', 'top', (0.03, s * 0.235, h), (0, -8, -s * 20))
            pane(m, f'p{i}', w, hh, frame, trim, crack)
            m.bone(f'g{i}', f'p{i}')
            m.plate(f'g{i}', [(-w + 0.05, -hh + 0.05), (w - 0.05, -hh + 0.05), (w - 0.05, hh - 0.05), (-w + 0.05, hh - 0.05)], 0.02, '#ffffff', loc=(0.066, 0, 0), rot=(90, 0, 90), glow=1.5, outline=False)
        q = 0.45 if twin else w + 0.05
        for s in (1, -1):
            m.path('top', [(0, 0, z + 0.16), (0, s * q * 0.6, z + 0.16), (0, s * q, z + 0.24), (0, s * q, h)] if not twin else [(0, 0, z + 0.16), (0, s * 0.235, z + 0.2)], 0.035, 0.03, SLATE6 if not crack else UMBER5)
        if crack:
            m.box('top', (-0.02, 0.18, h + hh - 0.02), (0.05, 0.3, 0.05), UMBER7, rot=(18, 0, 0))
    ys = (-0.23, 0.0, 0.23) if prism else (0.235, -0.235) if twin else (0,)
    for i, y in enumerate(ys):
        m.flash(f'f{i}', 'top', (0.13, y, h), 0.3 if len(ys) > 1 else 0.42, hot='#ffffff', mid=GLARE, cool='#9fd9e2', petals=4)
        m.muzzle('top', (0.12, y, h))

    def pose(t):
        i = -1 if t is None else 0 if t < 0.04 else 1 if t < 0.1 else 2 if t < 0.2 else 3
        for k in range(len(ys)):
            m.show(f'f{k}', i == 0, spin=22)
            m.show(f'g{k}', i in (0, 1))
        k = fall(t, 0.4)
        if prism:
            for j in range(3):
                m.pose(f'p{j}', (0, 0, 50 * k), (0, 0, 0.05 * k))
        else:
            for j in range(len(ys)):
                m.pose(f'p{j}', (0, -7 * k, 0))
    m.pose_fn = pose
    return m

"""The strange machines, second half: magnet cranes, bells and the rotting-fruit catapults."""
from kit import *  # noqa: F401,F403
from strange import SPARK, SPARKD, crystal, zap


def horseshoe(m, bone, r=0.17, t=0.075, color=BLOOD, tip=SLATE4):
    """U-shaped magnet hanging below the bone, open end down, in the bone's YZ plane."""
    n = 9
    pts = [(0, r * math.cos(math.pi * i / n), -r * 0.95 + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    m.path(bone, pts, t, t, color)
    for s in (1, -1):
        m.limb(bone, (0, s * r, -r * 0.95), (0, s * r, -r * 1.75), t, t, color)
        m.cone(bone, (0, s * r, -r * 1.75), (0, s * r, -r * 2.35), t * 1.02, t * 1.02, tip, metal=1)


def magnet(v):
    claw, stone, jaws = v == 'grapple_crane', v == 'lodestone_engine', v == 'crusher_crane'
    m = Model(1.6, 1.2, dirs=16, fire=(0, 0.1, 0.24, 0.45, 0.75), end=1.1)
    z = m.turntable(0.52, m.slab(), rim=OCHRE)
    glow = dict(hot='#ffffff', mid=SPARK, cool=SPARKD)
    if stone:
        m.box('top', (-0.3, 0, z + 0.2), (0.44, 0.6, 0.4), SLATE7, bevel=0.04, metal=1)
        m.box('top', (-0.3, 0, z + 0.42), (0.5, 0.66, 0.06), BLOOD, bevel=0.02)
        m.cone('top', (-0.42, 0.18, z + 0.44), (-0.42, 0.18, z + 0.72), 0.07, 0.085, SLATE8)
        m.ring('top', (-0.42, 0.18, z + 0.72), 0.08, 0.02, OCHRE)
        for y in (-0.16, 0.0, 0.16):
            m.box('top', (-0.525, y, z + 0.2), (0.02, 0.1, 0.16), '#c3a8e6', glow=0.9, outline=False)
        for s in (1, -1):  # yoke arms with coils
            m.path('top', [(-0.1, s * 0.22, z + 0.3), (0.12, s * 0.36, z + 0.36), (0.36, s * 0.33, z + 0.44), (0.5, s * 0.24, z + 0.46)], 0.085, 0.075, BLOOD)
            for i in range(4):
                a = i / 3
                m.ring('top', (0.06 + 0.2 * a, s * (0.335 + 0.02 * a), z + 0.345 + 0.05 * a), 0.105, 0.026, COPPER, rot=(0, 90, s * 14), n=16, metal=1)
            m.cone('top', (0.48, s * 0.25, z + 0.46), (0.54, s * 0.19, z + 0.465), 0.09, 0.09, SLATE4, metal=1)
        m.bone('mag', 'top', (0.36, 0, z + 0.46))
        crystal(m, 'mag', (0, 0, -0.02), 0.19, 0.46, VIOLET, n=7)
        crystal(m, 'mag', (0.05, -0.05, 0.02), 0.12, 0.3, '#a992c4', rot=(20, 25, 30), n=5)
        m.bone('hot', 'mag')
        crystal(m, 'hot', (0, 0, -0.02), 0.2, 0.5, '#e6d2ff', n=7, glow=1.5, outline=False)
        m.flash('flash', 'mag', (0.1, 0, 0), 0.42, hot='#ffffff', mid='#ead9ff', cool='#a47fd6', petals=8)
        m.muzzle('mag', (0.12, 0, 0))
        for s in (1, -1):
            zap(m, f'z{s}', 'top', [(0.52, s * 0.2, z + 0.47), (0.47, s * 0.13, z + 0.56), (0.42, s * 0.1, z + 0.44), (0.37, 0, z + 0.5)], color='#efe2ff')

        def pose(t):
            k = fall(t, 0.9)
            on = t is not None
            m.pose('mag', (0, 0, 120 * k), (0, 0, 0.07 * k), 1 + 0.18 * k)
            m.show('hot', on and t < 0.3)
            m.show('flash', on and t < 0.05)
            m.show('z1', on and (t < 0.05 or 0.2 < t < 0.3))
            m.show('z-1', on and 0.05 < t < 0.3)
        m.pose_fn = pose
        return m
    # Cab, counterweight and jib
    body = {'magnet': SLATE7, 'grapple_crane': TEAL, 'crusher_crane': RUST}[v]
    m.box('top', (-0.08, 0, z + 0.06), (0.9, 0.5, 0.1), SLATE8, bevel=0.02, metal=1)
    m.box('top', (-0.22, 0.09, z + 0.3), (0.34, 0.3, 0.38), body, bevel=0.03)
    m.box('top', (-0.22, 0.09, z + 0.5), (0.4, 0.36, 0.05), SLATE8, bevel=0.015)
    m.box('top', (-0.045, 0.09, z + 0.35), (0.02, 0.2, 0.16), '#ffd98c', glow=0.95, outline=False)
    for s in (0.245, -0.065):
        m.box('top', (-0.2, s, z + 0.35), (0.18, 0.014, 0.14), '#ffd98c', glow=0.95, outline=False)
    m.box('top', (-0.5, 0, z + 0.2), (0.16, 0.52, 0.28), SLATE6, bevel=0.03, metal=1)
    m.cone('top', (-0.2, -0.24, z + 0.2), (-0.2, -0.06, z + 0.2), 0.1, 0.1, PAPERD)  # winch
    for y in (-0.24, -0.06):
        m.cone('top', (-0.2, y, z + 0.2), (-0.2, y - 0.02, z + 0.2), 0.14, 0.14, OCHRE, metal=1)
    tilt = {'magnet': -44, 'grapple_crane': -40, 'crusher_crane': -30}[v]
    L = {'magnet': 0.98, 'grapple_crane': 0.9, 'crusher_crane': 0.86}[v]
    m.bone('jib', 'top', (0.12, -0.04, z + 0.12), (0, tilt, 0))
    for s in (1, -1):
        m.cone('jib', (0, s * 0.13, 0), (L, s * 0.05, 0), 0.036, 0.03, OCHRE, seg=8)
        m.cone('jib', (0.1, s * 0.115, 0.0), (L - 0.05, s * 0.05, 0.1), 0.022, 0.022, OCHRE, seg=6)
        for i in range(4):
            a, b = 0.12 + i * (L - 0.2) / 4, 0.12 + (i + 1) * (L - 0.2) / 4
            m.cone('jib', (a, 0.12 * (1 - a), 0), (b, -0.12 * (1 - b), 0), 0.016, 0.016, OCHREL, seg=6, outline=False)
    m.cone('jib', (L, -0.07, 0.02), (L, 0.07, 0.02), 0.075, 0.075, SLATE6, metal=1)
    tip = (0.12 + L * math.cos(math.radians(-tilt)), -0.04, z + 0.12 + L * math.sin(math.radians(-tilt)))
    m.rope('top', [(-0.36, -0.04, z + 0.52), (tip[0] - 0.06, tip[1], tip[2] + 0.04)], 0.014, PAPERD)
    drop = 0.2 if not jaws else 0.1
    m.bone('hang', 'top', (tip[0] + 0.06, -0.04, tip[2] - 0.02))
    m.bone('mag', 'hang', (0, 0, -drop))
    for i in range(3 if not jaws else 2):
        m.ring('hang', (0, 0, -0.03 - i * 0.07), 0.03, 0.013, SLATE4, rot=(90, 0, 90 * (i % 2)), n=10)
    if claw:
        m.ball('mag', (0, 0, -0.02), 0.09, SLATE6, metal=1)
        for i in range(4):
            a = i / 4 + 0.125
            m.bone(f'c{i}', 'mag', (0.05 * cos(a), 0.05 * sin(a), -0.05), (0, 0, a * 360))
            m.path(f'c{i}', [(0, 0, 0), (0.13, 0, -0.07), (0.17, 0, -0.19), (0.1, 0, -0.3)], 0.034, 0.012, SLATE4, metal=1)
    elif jaws:
        m.box('mag', (0, 0, -0.03), (0.16, 0.42, 0.09), SLATE6, metal=1)
        for s in (1, -1):
            m.bone(f'j{s}', 'mag', (0, s * 0.18, -0.06))
            m.box(f'j{s}', (0, 0, -0.16), (0.3, 0.08, 0.3), SLATE7, bevel=0.02, metal=1)
            for x in (-0.1, 0.0, 0.1):
                m.cone(f'j{s}', (x, -s * 0.03, -0.2), (x, -s * 0.11, -0.2), 0.045, 0.0, SLATE4, seg=6)
            m.box(f'j{s}', (0, s * 0.045, -0.16), (0.2, 0.02, 0.08), OCHRE, outline=False)
    else:
        m.cone('mag', (0, 0, 0.02), (0, 0, -0.04), 0.05, 0.06, SLATE6)
        horseshoe(m, 'mag')
        for s in (1, -1):
            zap(m, f'z{s}', 'mag', [(0, 0.17, -0.44), (0.03 * s, 0.07, -0.5 - 0.04 * s), (-0.02, -0.06, -0.42 - 0.03 * s), (0, -0.17, -0.44)])
        m.flash('flash', 'mag', (0.04, 0, -0.42), 0.32, petals=8, **glow)
    m.muzzle('mag', (0, 0, -0.42))

    def pose(t):
        # The jib dips to grab, then heaves back
        d = keys(t, (0, 14), (0.12, 16), (0.45, -7), (0.8, 2), (1.1, 0)) if t is not None else 0
        m.pose('jib', (0, d, 0))
        a = math.radians(-(tilt + d))
        m.pose('hang', (0, keys(t, (0, -26), (0.12, -20), (0.3, 24), (0.55, -10), (1.1, 0)) if t is not None else 0, 0),
               (0.12 + L * math.cos(a) - tip[0], 0, z + 0.12 + L * math.sin(a) - tip[2]))
        on = t is not None
        if claw:
            for i in range(4):
                m.pose(f'c{i}', (0, keys(t, (0, -34), (0.1, -20), (0.2, 16), (0.7, 16), (1.1, 0)) if on else 0, 0))
        elif jaws:
            for s in (1, -1):
                m.pose(f'j{s}', loc=(0, s * (keys(t, (0, 0.08), (0.1, 0.02), (0.2, -0.09), (0.5, -0.09), (1.1, 0)) if on else 0), 0))
        else:
            m.show('flash', on and t < 0.05, spin=15)
            m.show('z1', on and t < 0.2)
            m.show('z-1', on and 0.05 < t < 0.3)
    m.pose_fn = pose
    return m


# --- bells -----------------------------------------------------------------------

def bell_shape(m, bone, r, color=GOLD):
    """A bell hanging from the bone, r wide at the lip."""
    m.lathe(bone, [(r * 0.8, -r * 1.62), (r, -r * 1.6), (r * 0.96, -r * 1.45), (r * 0.72, -r * 1.05), (r * 0.62, -r * 0.6), (r * 0.5, -r * 0.25), (r * 0.15, -r * 0.08)], color, n=20, metal=1)
    m.ring(bone, (0, 0, -r * 1.3), r * 0.88, r * 0.07, BRONZE)
    m.ball(bone, (0, 0, -r * 1.68), r * 0.24, SLATE7)
    m.cone(bone, (0, 0, -r * 0.1), (0, 0, r * 0.12), r * 0.12, r * 0.12, SLATE7, seg=8)


def rays(m, name, parent, loc, r, n=10, color='#ffe9a6', length=0.16):
    """Bright strokes around a ringing bell, facing the camera."""
    b = m.bone(name, parent, loc)
    for i in range(n):
        a = i * math.tau / n
        c, s = math.cos(a), math.sin(a)
        d = tuple(c * x + s * y for x, y in zip((0.7071, 0.7071, 0), (-0.3536, 0.3536, 0.866)))
        q = length * (1 if i % 2 else 0.65)
        m.cone(b, tuple(r * x for x in d), tuple((r + q) * x for x in d), 0.022, 0.008, color, seg=5, glow=1.4, outline=False)
    m.pose(b, scale=0)


RING = (0, 0.1, 0.2, 0.3, 0.42, 0.56, 0.72, 0.92)


def swing(t, A, period=0.5, o=0.0, T=1.15):
    return 0 if t is None or t >= T else A * math.cos(math.tau * (t / period + o)) * (1 - t / T) ** 1.3


def bell(v):
    many, drum, chime = v == 'carillon', v == 'war_drum', v == 'chime_of_haste'
    m = Model(1, 1, dirs=1, fire=RING, end=1.15)
    z = m.slab()
    if drum:
        m.lathe('base', [(0.3, z), (0.34, z + 0.03), (0.35, z + 0.1), (0.31, z + 0.1)], UMBER7, n=20)
        m.bone('drum', 'top', (0, 0, z + 0.1))
        m.lathe('drum', [(0.3, 0), (0.37, 0.05), (0.39, 0.2), (0.37, 0.36), (0.33, 0.4)], RUST, n=24)
        for q, r in ((0.05, 0.375), (0.36, 0.375)):
            m.ring('drum', (0, 0, q), r, 0.03, OCHRE, n=26)
        m.cone('drum', (0, 0, 0.38), (0, 0, 0.41), 0.34, 0.34, PAPER, seg=26)
        m.ring('drum', (0, 0, 0.412), 0.16, 0.012, BLOOD, outline=False)
        for i in range(10):
            a, b = i / 10, (i + 0.5) / 10
            m.cone('drum', (0.395 * cos(a), 0.395 * sin(a), 0.33), (0.4 * cos(b), 0.4 * sin(b), 0.08), 0.013, 0.013, PAPERD, seg=5, outline=False)
            m.cone('drum', (0.4 * cos(b), 0.4 * sin(b), 0.08), (0.395 * cos(a + 0.1), 0.395 * sin(a + 0.1), 0.33), 0.013, 0.013, PAPERD, seg=5, outline=False)
        # Two mechanical arms with mallets
        for s in (1, -1):
            x, y = (-0.3, 0.32) if s > 0 else (-0.34, -0.26)
            m.cone('base', (x, y, z), (x, y, z + 0.78), 0.045, 0.035, UMBER5)
            m.ball('base', (x, y, z + 0.8), 0.055, OCHRE)
            m.bone(f'arm{s}', 'top', (x, y, z + 0.8), (0, 0, -40 if s > 0 else 24))
            m.cone(f'arm{s}', (0, 0, 0), (0.36, 0, 0.0), 0.026, 0.022, UMBER3, seg=8)
            m.lathe(f'arm{s}', [(0.06, -0.09), (0.075, -0.06), (0.075, 0.06), (0.06, 0.09)], PAPERD, loc=(0.38, 0, 0), n=12)
            for q in (-0.05, 0.05):
                m.ring(f'arm{s}', (0.38, 0, q), 0.075, 0.012, BLOOD)
        rays(m, 'rays', 'top', (0.02, -0.02, z + 0.52), 0.24, 12)

        def pose(t):
            hit = lambda o: 0 if t is None else abs(math.cos(math.pi * (t / 0.3 + o))) ** 0.7 * (1 if t < 0.8 else 0)
            for s, o in ((1, 0.0), (-1, 0.5)):
                down = 26 if t is not None and t < 0.85 else 0
                m.pose(f'arm{s}', (0, -34 + (down + 34 + 0) * hit(o), 0))
            k = max(hit(0.0), hit(0.5)) if t is not None else 0
            m.pose('drum', scale=(1 + 0.04 * k, 1 + 0.04 * k, 1 - 0.07 * k))
            m.show('rays', t is not None and round(t, 2) in (0, 0.3, 0.42), scale=1)
        m.pose_fn = pose
        return m
    if chime:
        m.lathe('base', [(0.26, z), (0.24, z + 0.06), (0.08, z + 0.12), (0.05, z + 0.2), (0.045, z + 0.95)], UMBER7, n=16)
        m.ball('base', (0, 0, z + 1.0), 0.07, OCHRE, metal=1)
        m.ring('base', (0, 0, z + 0.88), 0.32, 0.03, UMBER5, n=24)
        for i in range(4):
            a = i / 4 + 0.125
            m.cone('base', (0.04 * cos(a), 0.04 * sin(a), z + 0.92), (0.31 * cos(a), 0.31 * sin(a), z + 0.88), 0.022, 0.022, UMBER5, seg=6)
        n = 8
        for i in range(n):
            a = i / n
            L = 0.3 + 0.24 * (i / (n - 1))
            m.bone(f't{i}', 'top', (0.32 * cos(a), 0.32 * sin(a), z + 0.85), (0, 0, a * 360))
            m.cone(f't{i}', (0, 0, -0.02), (0, 0, -0.08), 0.008, 0.008, PAPERD, seg=5, outline=False)
            m.cone(f't{i}', (0, 0, -0.08), (0, 0, -0.08 - L), 0.042, 0.042, GOLD if i % 2 else TEALL, seg=12, metal=1)
        rays(m, 'rays', 'top', (0, 0, z + 0.55), 0.3, 12, '#dff8f4')

        def pose(t):
            for i in range(n):
                m.pose(f't{i}', (0, -abs(swing(t, 30, 0.4, i / n)) if t is not None else 0, 0))
            m.show('rays', t is not None and round(t, 2) in (0, 0.2, 0.42), scale=1)
        m.pose_fn = pose
        return m
    # Timber belfry, turned so that its open side faces the camera
    m.bone('b', 'base', rot=(0, 0, 45))
    top = z + (0.98 if not many else 0.84)
    w, d = (0.5, 0.15) if many else (0.36, 0.26)
    for x in (-1, 1):
        for y in (-1, 1):
            m.cone('b', (x * w, y * d, z), (x * w * 0.94, y * d * (0.4 if many else 0.86), top), 0.05, 0.042, UMBER5, seg=8)
            m.ball('b', (x * w, y * d, z + 0.02), (0.08, 0.08, 0.05), SLATE6)
        m.box('b', (x * w * 0.97, 0, z + 0.24), (0.05, d * 1.8, 0.055), UMBER3)
        m.box('b', (x * w * 0.94, 0, top), (0.08, d * (1.3 if many else 2.0), 0.08), UMBER7)
    m.box('b', (0, d * 0.95, z + 0.24), (w * 2, 0.05, 0.055), UMBER3)
    m.box('b', (0, 0, top + 0.02), (w * 2.16, 0.09, 0.09), UMBER7)
    if many:
        m.plate('b', [(-0.16, 0), (0.16, 0), (0, 0.13)], w * 2.24, RUST, loc=(0, 0, top + 0.07), rot=(90, 0, 90), bevel=0.012)
        for x in (-1, 1):
            m.ball('b', (x * w * 1.1, 0, top + 0.16), 0.05, GOLD, metal=1)
        spots = [(-0.29, 0.125), (0.02, 0.165), (0.31, 0.1)]
    else:
        m.lathe('base', [(0.46, top + 0.05), (0.44, top + 0.09), (0.2, top + 0.24), (0.03, top + 0.4)], RUST, n=4, smooth=False)
        m.cone('base', (0, 0, top + 0.38), (0, 0, top + 0.54), 0.02, 0.012, GOLD, seg=8)
        m.ball('base', (0, 0, top + 0.45), 0.045, GOLD, metal=1)
        spots = [(0.0, 0.25)]
    m.bone('yoke', 'top', rot=(0, 0, 45))
    for i, (x, r) in enumerate(spots):
        m.bone(f'b{i}', 'yoke', (x, 0, top - 0.06))
        bell_shape(m, f'b{i}', r)
    rays(m, 'rays', 'top', (0, 0, top - (0.34 if not many else 0.24)), 0.36 if not many else 0.4, 12)

    def pose(t):
        for i in range(len(spots)):
            m.pose(f'b{i}', (0, swing(t, 32 if not many else 26, 0.42 + 0.05 * i, i * 0.4), 0))
        m.show('rays', t is not None and round(t, 2) in (0, 0.2, 0.42), scale=1)
    m.pose_fn = pose
    return m


# --- catapults ------------------------------------------------------------------

def fruit(m, bone, at, r=0.085, gold=False):
    x, y, z = at
    for i, (a, b, c, q, col) in enumerate(((0, 0, 0.02, 1.1, MOSS), (0.8, 0.5, -0.1, 0.85, VIOLET), (-0.7, 0.6, -0.05, 0.9, RUST), (0.2, -0.95, -0.05, 0.9, '#8a7a2e'), (0.1, 0.1, 0.85, 0.8, '#59603a'))):
        m.ball(bone, (x + a * r, y + b * r, z + c * r), r * q, GOLD if gold and i in (1, 4) else col)


WIND = (0, 0.06, 0.14, 0.3, 0.6, 0.95, 1.3)


def catapult(v):
    if v == 'plague_trebuchet':
        return trebuchet()
    small, gold = v == 'carrion_sling', v == 'gilded_rot'
    m = Model(1.4, 1.4, dirs=16, fire=WIND, end=1.55)
    z = m.turntable(0.56, m.slab(), color=UMBER7, rim=GOLD if gold else SLATE6)
    fruit(m, 'base', (0.5, -0.5, 0.19), 0.075, gold)
    beam, dark, iron = (UMBER3, UMBER5, GOLD) if gold else (UMBER5, UMBER7, SLATE6)
    k = 0.84 if small else 1.0
    for s in (1, -1):
        y = s * 0.24 * k
        m.box('top', (0, y, z + 0.08), (1.04 * k, 0.1, 0.12), beam, bevel=0.02)
        m.cone('top', (0.3 * k, y, z + 0.12), (0.14 * k, y, z + 0.6 * k), 0.045, 0.04, beam, seg=8)
        m.cone('top', (-0.2 * k, y, z + 0.12), (0.12 * k, y, z + 0.56 * k), 0.038, 0.034, dark, seg=8)
        for x in (-0.4 * k, 0.4 * k):
            if not small:
                m.wheel('top', (x, s * 0.35, z + 0.1), 0.13, hub=iron, color=dark, spokes=4)
        m.cone('top', (-0.02, y - s * 0.02, z + 0.17), (-0.02, y + s * 0.09, z + 0.17), 0.07, 0.07, iron, metal=1)
    m.box('top', (-0.42 * k, 0, z + 0.08), (0.09, 0.42 * k, 0.1), dark)
    m.box('top', (0.42 * k, 0, z + 0.08), (0.09, 0.42 * k, 0.1), dark)
    m.cone('top', (0.14 * k, -0.27 * k, z + 0.6 * k), (0.14 * k, 0.27 * k, z + 0.6 * k), 0.055, 0.055, BLOOD if not gold else TEAL)
    m.cone('top', (-0.02, -0.2 * k, z + 0.17), (-0.02, 0.2 * k, z + 0.17), 0.075, 0.075, PAPERD)  # twisted rope
    m.bone('winch', 'top', (-0.42 * k, 0, z + 0.17))
    m.cone('winch', (0, -0.3 * k, 0), (0, 0.3 * k, 0), 0.04, 0.04, dark, seg=8)
    for s in (1, -1):
        for q in (0, 90):
            m.box('winch', (0, s * 0.31 * k, 0), (0.2, 0.025, 0.03), UMBER3, rot=(0, q, 0))
    m.bone('arm', 'top', (-0.02, 0, z + 0.17))
    L = 0.74 * k
    m.cone('arm', (0, 0, -0.04), (0, 0, L), 0.045, 0.035, UMBER3, seg=8)
    m.ring('arm', (0, 0, L * 0.55), 0.045, 0.016, iron)
    m.lathe('arm', [(0.04, -0.12), (0.13, -0.06), (0.16, 0.03), (0.17, 0.05), (0.13, 0.05), (0.09, -0.02)], iron if gold else dark, loc=(0.0, 0, L + 0.05), rot=(0, 90, 0), n=16)
    m.bone('load', 'arm', (0.05, 0, L + 0.05), (0, 90, 0))
    fruit(m, 'load', (0, 0, 0.02), 0.085 * (0.85 if small else 1), gold)
    m.muzzle('top', (0.1, 0, z + 0.17 + L))

    def pose(t):
        rest = -70
        a = rest if t is None else keys(t, (0, 2), (0.06, 14), (0.14, 6), (0.2, 8), (0.35, 8), (1.4, rest))
        m.pose('arm', (0, a, 0))
        m.pose('winch', (0, 0 if t is None else 260 * max(0, t - 0.3), 0))
        m.show('load', t is None or t > 1.2)
    m.pose_fn = pose
    return m


def trebuchet():
    m = Model(1.4, 1.4, dirs=16, fire=WIND, end=1.55)
    z = m.turntable(0.56, m.slab(), color=UMBER7, rim=MOSS)
    fruit(m, 'base', (0.5, -0.5, 0.19), 0.085)
    fruit(m, 'base', (0.36, -0.57, 0.17), 0.06)
    H = z + 0.86
    for s in (1, -1):
        y = s * 0.24
        m.box('top', (0, y, z + 0.06), (1.06, 0.1, 0.1), UMBER5, bevel=0.02)
        m.cone('top', (0.36, y, z + 0.1), (0.0, y * 0.9, H + 0.04), 0.05, 0.04, UMBER5, seg=8)
        m.cone('top', (-0.36, y, z + 0.1), (0.0, y * 0.9, H + 0.04), 0.05, 0.04, UMBER5, seg=8)
        m.cone('top', (-0.2, y, z + 0.46), (0.2, y, z + 0.46), 0.028, 0.028, UMBER3, seg=6)
        m.cone('top', (0, y * 0.85, H), (0, y * 1.25, H), 0.06, 0.06, SLATE6, metal=1)
    for x in (-0.46, 0.46):
        m.box('top', (x, 0, z + 0.06), (0.09, 0.44, 0.09), UMBER7)
    m.bone('arm', 'top', (0, 0, H))
    m.cone('arm', (0, 0, -0.36), (0, 0, 0.72), 0.06, 0.032, UMBER3, seg=8)
    m.ring('arm', (0, 0, -0.1), 0.06, 0.018, SLATE6)
    m.ring('arm', (0, 0, 0.3), 0.048, 0.016, SLATE6)
    m.bone('weight', 'arm', (0, 0, -0.34))
    m.box('weight', (0, 0, -0.16), (0.3, 0.3, 0.26), SLATE7, bevel=0.03, metal=1)
    m.box('weight', (0, 0, -0.04), (0.32, 0.32, 0.05), MOSS, bevel=0.01)
    m.bone('sling', 'arm', (0, 0, 0.71))
    m.cone('sling', (0, 0.02, 0), (0, 0.05, -0.24), 0.012, 0.012, PAPERD, seg=5)
    m.cone('sling', (0, -0.02, 0), (0, -0.05, -0.24), 0.012, 0.012, PAPERD, seg=5)
    m.lathe('sling', [(0.05, -0.32), (0.11, -0.28), (0.12, -0.23), (0.09, -0.23)], UMBER7, n=12)
    m.bone('load', 'sling', (0, 0, -0.22))
    fruit(m, 'load', (0, 0, 0.02), 0.085)
    m.muzzle('top', (0.12, 0, H + 0.72))

    def pose(t):
        rest = -128
        a = rest if t is None else keys(t, (0, 4), (0.06, 24), (0.14, 10), (0.3, 14), (0.4, 12), (1.45, rest))
        m.pose('arm', (0, a, 0))
        m.pose('weight', (0, -a, 0))
        m.pose('sling', (0, -a + (0 if t is None or t > 0.3 else 150 - 260 * t), 0))
        m.show('load', t is None or t > 1.2)
    m.pose_fn = pose
    return m

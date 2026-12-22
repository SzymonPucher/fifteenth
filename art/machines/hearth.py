"""Buildings from plans that burn, freeze and blow: flamethrowers, beams and wind machines."""
import math

from kit import *  # noqa: F401,F403
from guns import seed

LOOP = dict(fire=(0, 0.06, 0.12), end=0.18, loop=True)


def mount(m, z, h=0.2, r=0.26, look='iron', trim='brass'):
    """Turntable and the drum that turns on it. Returns the drum's top."""
    q = m.turntable(r + 0.07, z, 'dark', trim)
    m.turn('top', [(r, q), (r, q + 0.03), (r * 0.86, q + 0.05), (r * 0.8, q + h - 0.03), (r * 0.9, q + h)], look, n=30)
    m.rivets('top', [(r * 0.84 * cos(i / 12), r * 0.84 * sin(i / 12), q + 0.055) for i in range(12)], 0.013, 'steel')
    return q + h


def tongue(m, bone, a, L, r, look='#ff9a34', core='#ffe48a', bend=0.05):
    """A small flame standing at a."""
    x, y, z = a
    m.tube(bone, [(x, y, z), (x + bend, y, z + L * 0.5), (x - bend * 0.4, y, z + L)], lambda t: r * (1 - t) ** 0.8 + 0.002, look, 0.05, 10, glow=1.1)
    m.tube(bone, [(x + r * 0.3, y - r * 0.4, z), (x + bend * 0.8 + r * 0.3, y - r * 0.4, z + L * 0.32), (x + r * 0.3, y - r * 0.4, z + L * 0.6)], lambda t: r * 0.5 * (1 - t) + 0.002, core, 0.03, 8, glow=1.4)


# --- flamethrowers -----------------------------------------------------------------------

def flame(v):
    if v == 'naphtha_hose':
        return naphtha()
    if v == 'phoenix_brazier':
        return phoenix()
    m = Model(1.3, 1.3, dirs=24, seed=seed(v), **LOOP)
    z = m.platform()
    q = mount(m, z, 0.12, 0.33, 'dark', 'copper')
    # Furnace with a glowing door at the back and its chimney
    m.turn('top', [(0.3, q), (0.36, q + 0.05), (0.36, q + 0.3), (0.28, q + 0.42), (0.12, q + 0.47)], 'iron', (-0.12, 0, 0), n=32)
    for h in (0.07, 0.28):
        m.hoop('top', (-0.12, 0, q + h), Z, 0.36, 0.04, 0.016, 'brass')
    m.box('top', (-0.3, -0.27, q + 0.17), (0.16, 0.05, 0.15), 'dark', (0, 0, -58))
    m.box('top', (-0.305, -0.285, q + 0.17), (0.11, 0.045, 0.1), '#ff8a30', (0, 0, -58), glow=1.0)
    for d in (-0.03, 0.03):
        m.box('top', (-0.305 + d * 0.5, -0.292 + d * 0.8, q + 0.17), (0.014, 0.05, 0.11), 'dark', (0, 0, -58))
    m.turn('top', [(0.075, q + 0.38), (0.065, q + 0.74), (0.095, q + 0.76), (0.095, q + 0.81), (0.05, q + 0.81)], 'pot', (-0.3, 0.08, 0))
    m.hoop('top', (-0.3, 0.08, q + 0.6), Z, 0.07, 0.03, 0.012, 'copper')
    m.gauge('top', (0.02, -0.34, q + 0.2), 0.065, (0.35, -0.9, 0.2))
    # Scaled neck
    m.bone('neck', 'top', (0.08, 0, q + 0.3))
    path = [(0, 0, 0), (0.12, 0, 0.12), (0.13, 0, 0.3), (0.2, 0, 0.42)]
    m.tube('neck', path, lambda t: 0.13 - 0.03 * t, 'red', 0.1, 16)
    for i in range(5):
        t = i / 4
        p = lerp(path[0], path[1], t * 2) if t < 0.5 else lerp(path[1], path[2], t * 2 - 1)
        m.hoop('neck', p, (0.5 - t * 0.5, 0, 0.8), 0.128 - 0.02 * t, 0.03, 0.014, 'brass')
        m.turn('neck', [(0.04, 0), (0, 0.11)], 'gold', (p[0] - 0.11 + 0.01 * i, 0, p[2] + 0.02), (-1, 0, 0.5), 6)
    # Head: jaws, brow, horns, eyes and the fire in its throat
    m.bone('head', 'neck', (0.2, 0, 0.44))
    m.ball('head', (0.0, 0, 0.0), (0.15, 0.13, 0.12), 'scarlet')
    m.side('head', [(-0.04, -0.02), (0.34, -0.01), (0.37, 0.03), (0.35, 0.08), (0.22, 0.075), (0.1, 0.125), (-0.06, 0.12)], 0, 0.17, 'scarlet', edge=0.028)
    m.bone('jaw', 'head', (0.0, 0, -0.05), (0, 16, 0))
    m.side('jaw', [(0, -0.04), (0.28, -0.035), (0.33, 0.0), (0.28, 0.015), (0, 0.02)], 0, 0.14, 'red', edge=0.018)
    for s in (1, -1):
        for x in (0.12, 0.2, 0.28):
            m.turn('head', [(0.016, 0), (0, 0.06)], 'bone', (x, s * 0.065, -0.012), (0, 0, -1), 6, edge=0)
            m.turn('jaw', [(0.014, 0), (0, 0.05)], 'bone', (x - 0.02, s * 0.052, 0.01), Z, 6, edge=0)
        m.tube('head', [(-0.02, s * 0.07, 0.1), (-0.13, s * 0.1, 0.17), (-0.26, s * 0.1, 0.16)], lambda t: 0.032 * (1.05 - t), 'bone', 0.06, 9)
        m.ball('head', (0.1, s * 0.088, 0.075), (0.032, 0.02, 0.026), '#ffd65a', glow=1.3)
        m.box('head', (0.1, s * 0.09, 0.105), (0.09, 0.04, 0.02), 'red', (0, 18, 0))
        m.ball('head', (0.33, s * 0.04, 0.08), 0.022, 'red')
        m.plate('head', [(0, 0), (-0.14, 0.09), (-0.1, 0.0), (-0.15, -0.05)], 0.014, 'gold', (-0.02, s * 0.12, 0.0), (90, 0, 180 - s * 24))
    m.ball('head', (0.09, 0, -0.03), (0.09, 0.055, 0.035), '#ffb040', glow=1.3)
    m.muzzle('head', (0.36, 0, -0.01), '', 0)

    def pose(t):
        a = 0 if t is None else 1
        w = 0 if t is None else math.sin(t / 0.18 * math.tau)
        m.pose('neck', (0, 6 * a + 1.5 * w, 0))
        m.pose('head', (0, 8 * a, 2 * w))
        m.pose('jaw', (0, 14 * a + 3 * w, 0))
    m.pose_fn = pose
    m.facing, m.portrait = 0.0, ('fire', 0.0)
    return m


def naphtha():
    m = Model(1.2, 1.2, dirs=24, seed=71, **LOOP)
    z = m.platform()
    q = mount(m, z, 0.1, 0.36, 'verdigris')
    # Copper tank lying across, on cradles, with the rocking pump on top
    for y in (-0.2, 0.2):
        m.side('top', [(-0.42, q), (-0.02, q), (-0.06, q + 0.16), (-0.38, q + 0.16)], y, 0.05, 'oak')
    m.turn('top', [(0.0, -0.36), (0.13, -0.33), (0.18, -0.26), (0.18, 0.26), (0.13, 0.33), (0.0, 0.36)], 'copper', (-0.22, 0, q + 0.26), Y, 30)
    for y in (-0.2, 0.0, 0.2):
        m.hoop('top', (-0.22, y, q + 0.26), Y, 0.18, 0.04, 0.014, 'brass')
    m.turn('top', [(0.06, 0), (0.06, 0.05), (0.035, 0.07), (0.035, 0.12)], 'brass', (-0.22, -0.12, q + 0.42))
    m.gauge('top', (-0.22, -0.36, q + 0.26), 0.075, (0, -1, 0))
    m.rod('top', (-0.22, 0.08, q + 0.42), (-0.22, 0.08, q + 0.66), 0.024, look='iron')
    m.bone('beam', 'top', (-0.22, 0.08, q + 0.66))
    m.beam('beam', (-0.34, 0, 0), (0.3, 0, 0), 0.05, 0.05, 'timber')
    m.rod('beam', (-0.34, -0.12, 0), (-0.34, 0.12, 0), 0.02, look='brass')
    m.rod('beam', (0.24, 0, 0), (0.24, 0, -0.2), 0.016, look='steel')
    m.turn('top', [(0.065, q + 0.2), (0.065, q + 0.5), (0.04, q + 0.53)], 'brass', (0.02, 0.08, 0))
    # Hose to the long nozzle on its fork
    m.tube('top', [(-0.02, -0.12, q + 0.24), (0.12, -0.24, q + 0.12), (0.26, -0.2, q + 0.08), (0.26, -0.04, q + 0.24), (0.2, 0.0, q + 0.4)], 0.034, 'leather', 0.09, 12)
    m.rod('top', (0.26, 0, q - 0.02), (0.26, 0, q + 0.34), 0.03, look='iron')
    for s in (1, -1):
        m.beam('top', (0.26, s * 0.05, q + 0.32), (0.26, s * 0.05, q + 0.46), 0.03, 0.04, 'iron')
    m.bone('gun', 'top', (0.26, 0, q + 0.43), (0, -4, 0))
    m.barrel('gun', [(-0.2, 0.05), (0.02, 0.055), (0.34, 0.034), (0.4, 0.036), (0.41, 0.06), (0.5, 0.075)], 'brass', 0.045, 0.06)
    for x in (-0.12, 0.08, 0.24):
        m.band('gun', x, 0.054 - 0.03 * max(0, x), 'dark')
    m.rod('gun', (-0.18, -0.13, 0), (-0.18, 0.13, 0), 0.016, look='iron')
    m.tube('gun', [(0.1, 0, -0.05), (0.3, 0, -0.1), (0.46, 0, -0.09)], 0.013, 'copper', 0.04, 8)
    tongue(m, 'gun', (0.47, 0, -0.08), 0.13, 0.03)
    m.muzzle('gun', (0.52, 0, 0), '', 0)

    def pose(t):
        m.pose('beam', (0, 0 if t is None else 13 * math.sin(t / 0.18 * math.tau), 0))
    m.pose_fn = pose
    m.portrait = ('fire', 0.06)
    return m


def phoenix():
    m = Model(1.2, 1.2, dirs=24, fire=(0, 0.06, 0.12), end=0.18, loop=True, idle=1, seed=72)
    z = m.platform(stone='marble')
    m.turn('base', [(0.36, z), (0.36, z + 0.05), (0.24, z + 0.1), (0.13, z + 0.2), (0.11, z + 0.3), (0.2, z + 0.36)], 'marble', n=32)
    for i in range(8):
        a = i / 8
        m.fin('base', [(0.2, 0.04), (0.33, 0.04), (0.16, 0.2), (0.12, 0.2)], a, 0.035, 'gold', (0, 0, z))
    B = z + 0.36
    m.turn('top', [(0.12, B - 0.02), (0.3, B + 0.04), (0.4, B + 0.15), (0.42, B + 0.2), (0.37, B + 0.2), (0.28, B + 0.1)], 'black', n=36)
    m.hoop('top', (0, 0, B + 0.17), Z, 0.405, 0.05, 0.018, 'gold')
    for i in range(14):
        a = i / 14
        m.ball('top', (0.26 * cos(a), 0.26 * sin(a), B + 0.16), 0.07, '#d2491e' if i % 2 else '#3a2520', glow=0.7 if i % 2 else 0, seg=(8, 6))
    # The bird rises from the coals
    m.bone('bird', 'top', (0.0, 0, B + 0.16))
    m.tube('bird', [(-0.12, 0, 0.1), (0.02, 0, 0.18), (0.08, 0, 0.4), (0.16, 0, 0.56)], lambda t: 0.125 - 0.075 * t, 'gold', 0.1, 14)
    m.ball('bird', (0.19, 0, 0.58), (0.085, 0.065, 0.065), 'gold')
    m.bone('beak', 'bird', (0.25, 0, 0.57))
    m.turn('beak', [(0.035, -0.01), (0.03, 0.03), (0, 0.12)], 'bronze', (0, 0, 0.012), (1, 0, 0.05), 8)
    m.turn('beak', [(0.024, -0.01), (0, 0.09)], 'bronze', (0, 0, -0.02), (1, 0, -0.35), 8)
    for s in (1, -1):
        m.ball('bird', (0.225, s * 0.055, 0.6), 0.018, '#ff5a2a', glow=1.4)
        for i in range(3):
            m.tube('bird', [(0.13, s * 0.02, 0.63), (0.05 - 0.02 * i, s * 0.03 * i, 0.72 + 0.05 * i)], lambda t: 0.02 * (1.1 - t), '#ff8a2a', 0.03, 7, glow=1.0)
        m.bone(f'w{s}', 'bird', (0.02, s * 0.09, 0.27))
        for i in range(6):
            t = i / 5
            m.plate(f'w{s}', [(0, -0.035), (0.36 - 0.13 * t, -0.05), (0.46 - 0.16 * t, 0.0), (0.36 - 0.13 * t, 0.045), (0, 0.035)], 0.016, ('gold', 'copper', 'scarlet')[i % 3], (-0.03 * i, 0, -0.02 * i), (0, -62 + 17 * i, s * (72 + 9 * i)))
        m.beam(f'w{s}', (0, 0, 0), (0.02, s * 0.13, 0.23), 0.05, 0.06, 'gold')
    for i in range(5):
        a = 0.5 + (i - 2) * 0.05
        m.plate('bird', [(0, -0.02), (0.3, -0.045), (0.4, 0), (0.3, 0.045), (0, 0.02)], 0.014, 'scarlet' if i % 2 else 'gold', (-0.1, 0, 0.1), (0, 18, a * 360))
    for i, (x, y, L) in enumerate(((0.2, -0.2, 0.2), (-0.1, -0.3, 0.26), (0.26, 0.12, 0.2), (-0.24, 0.16, 0.26), (-0.28, -0.12, 0.2))):
        m.bone(f'f{i}', 'top', (x, y, B + 0.15))
        tongue(m, f'f{i}', (0, 0, 0), L, 0.055)
    m.muzzle('bird', (0.34, 0, 0.58), '', 0)

    def pose(t):
        a = 0 if t is None else 1
        w = 0 if t is None else math.sin(t / 0.18 * math.tau)
        for s in (1, -1):
            m.pose(f'w{s}', (s * (14 * w - 6 * a), 0, 0))
        m.pose('beak', (0, 0, 0), scale=1 + 0.35 * a)
        m.pose('bird', (0, 10 * a, 0))
        for i in range(5):
            m.pose(f'f{i}', scale=(1, 1, 1 + a * 0.35 * math.sin(i * 2.1 + (t or 0) / 0.18 * math.tau)))
    m.pose_fn = pose
    m.portrait = ('fire', 0.0)
    return m


# --- beams ---------------------------------------------------------------------------------

def beam(v):
    return {'sun_lens': sun_lens, 'rime_lance': rime_lance, 'ghost_lantern': ghost_lantern}[v]()


def sun_lens():
    m = Model(1.3, 1.3, dirs=24, seed=81, **LOOP)
    z = m.platform(stone='marble')
    q = mount(m, z, 0.12, 0.3, 'bronze', 'gold')
    for s in (1, -1):  # fork
        m.side('top', [(-0.16, q - 0.01), (0.16, q - 0.01), (0.06, q + 0.36), (0.04, q + 0.46), (-0.04, q + 0.46), (-0.06, q + 0.36)], s * 0.42, 0.05, 'bronze')
        m.beam('top', (0, s * 0.2, q - 0.02), (0, s * 0.43, q + 0.03), 0.16, 0.05, 'bronze')
        m.turn('top', [(0.06, 0), (0.06, 0.03), (0.03, 0.05)], 'gold', (0, s * 0.445, q + 0.42), (0, s, 0), 18)
    m.gear('top', (-0.05, -0.475, q + 0.24), 0.12, 'gold', (0, -1, 0), 14, 0.024)
    m.bone('lens', 'top', (0, 0, q + 0.44), (0, -6, 0))
    m.turn('lens', [(0.3, -0.05), (0.38, -0.05), (0.39, 0.0), (0.38, 0.05), (0.3, 0.05)], 'gold', axis=X, n=40, closed=True)
    m.ball('lens', (0, 0, 0), (0.055, 0.31, 0.31), 'mirror')
    m.ball('lens', (0.02, 0, 0), (0.05, 0.13, 0.13), '#ffe9a0', glow=0.9)
    for i in range(16):
        a = i / 16
        L = 0.17 if i % 2 == 0 else 0.1
        m.panel('lens', [(0, 0.375 * cos(a - 0.017), 0.375 * sin(a - 0.017)), (0, 0.375 * cos(a + 0.017), 0.375 * sin(a + 0.017)), (0, (0.375 + L) * cos(a), (0.375 + L) * sin(a))], 0.03, 'gold' if i % 2 == 0 else 'copper')
    # Small burning glass in front, held by three rods
    for i in range(3):
        a = i / 3 + 0.25
        m.rod('lens', (0.03, 0.34 * cos(a), 0.34 * sin(a)), (0.38, 0.09 * cos(a), 0.09 * sin(a)), 0.013, look='bronze', seg=8)
    m.turn('lens', [(0.075, -0.025), (0.1, -0.025), (0.1, 0.025), (0.075, 0.025)], 'gold', (0.39, 0, 0), X, 24, closed=True)
    m.bone('spot', 'lens', (0.39, 0, 0))
    m.ball('spot', (0, 0, 0), (0.03, 0.075, 0.075), '#fff3c0', glow=1.4)
    m.muzzle('lens', (0.43, 0, 0), '', 0)
    m.pose_fn = lambda t: m.pose('spot', scale=(1, 1, 1) if t is None else (1 + 0.8 * abs(math.sin(t / 0.18 * math.pi)),) * 3)
    m.portrait = ('fire', 0.06)
    return m


def rime_lance():
    m = Model(1.2, 1.2, dirs=24, seed=82, **LOOP)
    z = m.platform()
    for x, y, r in ((0.36, -0.3, 0.14), (-0.38, 0.24, 0.13), (-0.28, -0.4, 0.12), (0.34, 0.34, 0.12)):
        m.patch('base', x, y, z, r)
    q = mount(m, z, 0.16, 0.28, 'silver', 'sea')
    for i in range(6):
        a = i / 6 + 0.04
        m.crystal('base', (0.42 * cos(a), 0.42 * sin(a), z + 0.06), 0.045, 0.2 + 0.06 * (i % 3), 'ice', 6, (18 * math.sin(a * math.tau), 18 * math.cos(a * math.tau), 0))
    for s in (1, -1):
        m.side('top', [(-0.2, q - 0.02), (0.14, q - 0.02), (0.05, q + 0.3), (-0.05, q + 0.3)], s * 0.17, 0.05, 'blued')
        m.rivets('top', [(x, s * 0.198, q + 0.04) for x in (-0.12, 0.06)], 0.018, 'silver', (0, s, 0))
    m.bone('gun', 'top', (0, 0, q + 0.27), (0, -4, 0))
    m.turn('gun', [(0.05, -0.42), (0.13, -0.38), (0.15, -0.3), (0.15, -0.02), (0.11, 0.04), (0.09, 0.06)], 'silver', axis=X, n=30)
    for x in (-0.32, -0.18, -0.04):
        m.hoop('gun', (x, 0, 0), X, 0.15, 0.04, 0.016, 'blued')
    m.turn('gun', [(0.1, 0.02), (0.085, 0.2), (0.06, 0.5), (0, 0.74)], 'ice', axis=X, n=6, spin=30)
    for x, r in ((0.12, 0.14), (0.27, 0.115), (0.42, 0.09)):
        m.ring('gun', (x, 0, 0), r, 0.017, 'silver', X, 28)
        for i in range(3):
            a = i / 3 + 0.08
            m.rod('gun', (x, r * cos(a), r * sin(a)), (x + 0.02, r * 0.4 * cos(a), r * 0.4 * sin(a)), 0.01, look='silver', seg=7)
    for s in (1, -1):
        m.pipe('gun', [(-0.36, s * 0.06, 0.12), (-0.3, s * 0.1, 0.24), (-0.02, s * 0.08, 0.22), (0.06, s * 0.05, 0.1)], 0.02, 'sea', 0.05)
    m.turn('gun', [(0.07, 0), (0.07, 0.12), (0.05, 0.15)], 'glass', (-0.2, 0, 0.13), Z, 18)
    m.icicles('gun', (-0.34, -0.1, -0.12), (0.0, -0.1, -0.12), 7, 0.13, 0.016)
    m.icicles('gun', (0.12, 0, -0.14), (0.42, 0, -0.09), 5, 0.1, 0.012)
    m.bone('glow', 'gun', (0.68, 0, 0))
    m.ball('glow', (0, 0, 0), 0.045, '#e8fbff', glow=1.4)
    m.muzzle('gun', (0.76, 0, 0), '', 0)
    m.pose_fn = lambda t: m.pose('glow', scale=0.01 if t is None else 1 + 0.6 * abs(math.sin(t / 0.18 * math.pi)))
    m.portrait = ('fire', 0.06)
    return m


def ghost_lantern():
    m = Model(1.2, 1.2, dirs=24, fire=(0, 0.06, 0.12), end=0.18, loop=True, seed=83)
    z = m.platform(iron='black')
    m.turn('base', [(0.3, z), (0.3, z + 0.05), (0.2, z + 0.09), (0.12, z + 0.2)], 'black', n=8, spin=22)
    m.turn('base', [(0.06, z + 0.18), (0.045, z + 0.5), (0.06, z + 0.52), (0.045, z + 0.55), (0.04, z + 0.98)], 'dark', n=14)
    for i in range(4):
        a = i / 4 + 0.125
        m.tube('base', [(0.27 * cos(a), 0.27 * sin(a), z + 0.05), (0.2 * cos(a), 0.2 * sin(a), z + 0.3), (0.05 * cos(a), 0.05 * sin(a), z + 0.42)], 0.02, 'black', 0.12, 9)
        m.crystal('base', (0.34 * cos(a), 0.34 * sin(a), z + 0.06), 0.04, 0.17, 'violet', 6)
    H = z + 0.98
    m.ball('top', (0, 0, H), 0.06, 'silver')
    # Crook that carries the lamp out over the road
    m.tube('top', [(-0.2, 0, H - 0.02), (-0.08, 0, H + 0.16), (0.16, 0, H + 0.24), (0.36, 0, H + 0.14), (0.36, 0, H + 0.02)], 0.027, 'black', 0.12, 11)
    m.ring('top', (0.1, 0, H + 0.1), 0.07, 0.014, 'black', Y)
    m.bone('lamp', 'top', (0.36, 0, H + 0.02))
    m.ring('lamp', (0, 0, -0.02), 0.035, 0.012, 'silver', Y)
    m.turn('lamp', [(0.02, -0.04), (0.08, -0.08), (0.17, -0.16), (0.18, -0.19), (0.13, -0.19)], 'black', n=6)
    m.turn('lamp', [(0.115, -0.46), (0.14, -0.36), (0.14, -0.19)], '#8a5ce0', n=6, glow=0.7, alpha=0.5, spin=0)
    for i in range(6):
        a = i / 6
        m.rod('lamp', (0.15 * cos(a), 0.15 * sin(a), -0.18), (0.12 * cos(a), 0.12 * sin(a), -0.47), 0.012, look='black', seg=7)
    m.turn('lamp', [(0.13, -0.47), (0.1, -0.52), (0.02, -0.56), (0, -0.62)], 'black', n=6)
    # The ghost within
    m.bone('ghost', 'lamp', (0.02, 0, -0.33))
    m.ball('ghost', (0, 0, 0.02), (0.075, 0.08, 0.09), '#ece0ff', glow=1.1)
    m.turn('ghost', [(0.075, 0.02), (0.085, -0.07), (0.06, -0.1)], '#d8c4ff', n=12, glow=1.0)
    for s in (1, -1):
        m.ball('ghost', (0.07, s * 0.03, 0.04), (0.02, 0.017, 0.026), '#241038', seg=(8, 6), glow=0.0)
    m.ball('ghost', (0.075, 0, -0.025), (0.018, 0.02, 0.03), '#241038', seg=(8, 6))
    m.chain('top', [(-0.2, 0, H - 0.04), (-0.2, 0, H - 0.34)], 0.045, 0.01, 'silver')
    m.crystal('top', (-0.2, 0, H - 0.42), 0.045, 0.17, 'violet', 6)
    m.muzzle('lamp', (0.16, 0, -0.33), '', 0)

    def pose(t):
        w = 0 if t is None else math.sin(t / 0.18 * math.tau)
        m.pose('lamp', (0, 0 if t is None else -14 + 2 * w, 0))
        m.pose('ghost', loc=(0.03 if t is not None else 0, 0, 0), scale=1 if t is None else 1.2 + 0.1 * w)
    m.pose_fn = pose
    m.portrait = ('fire', 0.0)
    return m


# --- wind ----------------------------------------------------------------------------------

def gust(v):
    return {'great_bellows': great_bellows, 'storm_fan': storm_fan, 'whirlwind_jar': whirlwind_jar}[v]()


def great_bellows():
    m = Model(1.4, 1.2, dirs=16, fire=(0, 0.12, 0.3, 0.6), end=0.9, seed=91)
    z = m.platform()
    q = m.turntable(0.4, z, 'dark', 'copper')
    for y in (-0.27, 0.27):
        m.beam('top', (-0.44, y, q + 0.03), (0.34, y, q + 0.03), 0.08, 0.07, 'oak')
        for x, h in ((-0.36, 0.34), (0.2, 0.22)):
            m.beam('top', (x, y, q + 0.04), (x, y, q + h), 0.07, 0.07, 'timber', X)
        m.beam('top', (-0.36, y, q + 0.32), (0.2, y, q + 0.21), 0.05, 0.05, 'timber')
    m.beam('top', (0.2, -0.3, q + 0.18), (0.2, 0.3, q + 0.18), 0.07, 0.06, 'oak')
    m.bone('bag', 'top', (0.24, 0, q + 0.27))
    leaf = [(-0.72, -0.2), (-0.6, -0.27), (-0.2, -0.22), (0, -0.08), (0, 0.08), (-0.2, 0.22), (-0.6, 0.27), (-0.72, 0.2)]
    m.plate('bag', leaf, 0.045, 'timber', (0, 0, -0.03), (0, -4, 0))
    m.turn('bag', [(0.1, -0.06), (0.09, 0.04), (0.055, 0.16), (0.05, 0.34), (0.075, 0.38)], 'copper', axis=X, n=22)
    for x in (0.05, 0.3):
        m.hoop('bag', (x, 0, 0), X, 0.085 if x < 0.1 else 0.052, 0.035, 0.014, 'brass')
    n = 5
    for i in range(n):
        m.bone(f'r{i}', 'bag')
        s = 0.95 - 0.07 * (i % 2)
        m.plate(f'r{i}', [(x * s, y * s) for x, y in leaf], 0.05, 'leather' if i % 2 == 0 else 'cloth', (0, 0, 0))
    m.bone('lid', 'bag')
    m.plate('lid', leaf, 0.05, 'timber', (0, 0, 0.03))
    m.beam('lid', (-0.7, -0.15, 0.065), (-0.12, -0.08, 0.065), 0.05, 0.03, 'iron')
    m.beam('lid', (-0.7, 0.15, 0.065), (-0.12, 0.08, 0.065), 0.05, 0.03, 'iron')
    m.rivets('lid', [(x, y * (1 - (x + 0.7) * 0.8), 0.083) for x in (-0.64, -0.44, -0.24) for y in (-0.15, 0.15)], 0.016, 'brass')
    m.turn('lid', [(0.08, 0), (0.09, 0.02), (0.05, 0.035)], 'brass', (-0.4, 0, 0.055))
    m.rod('lid', (-0.7, 0, 0.05), (-0.94, 0, 0.09), 0.026, look='oak')
    m.ring('lid', (-0.92, 0, 0.13), 0.04, 0.013, 'iron', Y)
    m.muzzle('bag', (0.4, 0, 0), '', 0)

    def pose(t):
        a = keys(t, (0, 5), (0.12, 3), (0.3, 6), (0.6, 22), (0.9, 24)) if t is not None else 24
        m.pose('lid', (0, a, 0))
        for i in range(n):
            m.pose(f'r{i}', (0, -2 + (a + 2) * (i + 0.5) / n, 0), scale=(1, 1, 0.5 + 0.5 * a / 24))
    m.pose_fn = pose
    return m


def storm_fan():
    m = Model(1.3, 1.3, dirs=16, fire=(0, 0.05, 0.1), end=0.15, idle=3, idle_time=0.5, loop=True, seed=92)
    z = m.platform()
    q = mount(m, z, 0.14, 0.27, 'blued', 'silver')
    m.beam('top', (-0.05, 0, q - 0.02), (-0.05, 0, q + 0.5), 0.13, 0.1, 'blued', X)
    m.beam('top', (-0.3, 0, q), (-0.06, 0, q + 0.3), 0.07, 0.06, 'iron')
    C = q + 0.52
    m.turn('top', [(0.02, -0.38), (0.1, -0.34), (0.13, -0.24), (0.13, 0.02), (0.08, 0.05)], 'sea', (0, 0, C), X, 24)
    for x in (-0.26, -0.06):
        m.hoop('top', (x, 0, C), X, 0.13, 0.035, 0.014, 'silver')
    m.coil('top', (-0.2, 0, C), (-0.1, 0, C), 0.14, 0.014, 'copper')
    R0 = 0.45
    for x in (0.0, 0.22):
        m.ring('top', (x, 0, C), R0, 0.022, 'silver', X, 36)
    for i in range(12):
        a = i / 12
        m.rod('top', (0.0, R0 * cos(a), C + R0 * sin(a)), (0.22, R0 * cos(a), C + R0 * sin(a)), 0.012, look='steel', seg=7)
        if i % 2 == 0:
            m.rod('top', (0.0, 0.1 * cos(a), C + 0.1 * sin(a)), (0.0, R0 * cos(a), C + R0 * sin(a)), 0.013, look='steel', seg=7)
    for r in (0.17, 0.31):
        m.ring('top', (0.235, 0, C), r, 0.009, 'steel', X, 30)
    for i in range(4):
        a = i / 4 + 0.06
        m.rod('top', (0.23, 0, C), (0.23, R0 * cos(a), C + R0 * sin(a)), 0.009, look='steel', seg=6)
    m.bone('fan', 'top', (0.12, 0, C))
    m.turn('fan', [(0.1, -0.06), (0.1, 0.04), (0, 0.12)], 'brass', axis=X, n=20)
    for i in range(5):
        a = i / 5
        c, s = cos(a), sin(a)
        p = lambda r, u, x: (x, r * c - u * s, r * s + u * c)
        m.panel('fan', [p(0.08, -0.04, 0.05), p(0.4, -0.12, 0.06), p(0.42, 0.08, -0.05), p(0.08, 0.05, -0.05)], 0.02, 'silver' if i else 'red')
    m.muzzle('top', (0.3, 0, C), '', 0)

    def pose(t):
        m.pose('fan', (0 if t is None else t / 0.15 * 72 + 20, 0, 0))
    m.pose_fn = pose
    m.idle_fn = lambda p: m.pose('fan', (p * 72, 0, 0))
    return m


def whirlwind_jar():
    m = Model(1.1, 1.1, dirs=1, fire=(0, 0.1, 0.25, 0.45, 0.65), end=0.9, idle=6, idle_time=0.8, seed=93)
    z = m.platform(stone='marble')
    m.turn('base', [(0.38, z), (0.38, z + 0.06), (0.32, z + 0.09)], 'brass', n=8, spin=22)
    for i in range(4):
        a = i / 4 + 0.125
        m.tube('base', [(0.42 * cos(a), 0.42 * sin(a), z), (0.4 * cos(a), 0.4 * sin(a), z + 0.3), (0.3 * cos(a), 0.3 * sin(a), z + 0.52)], lambda t: 0.036 - 0.014 * t, 'brass', 0.12, 10)
    # What whirls in the jar
    m.bone('wind', 'top', (0, 0, z + 0.1))
    for k in range(3):
        pts = []
        for i in range(27):
            t = i / 26
            a = k / 3 + t * 1.7
            r = 0.05 + 0.2 * t ** 0.8
            pts.append((r * cos(a), r * sin(a), 0.02 + 0.52 * t))
        m.tube('wind', pts, lambda t: 0.012 + 0.03 * math.sin(math.pi * min(1, t * 1.05)), '#f2fbff' if k else '#a8dcf0', 0.01, 7, glow=0.8)
    for i in range(6):
        a, h = i / 6, 0.12 + 0.07 * i
        m.box('wind', ((0.1 + 0.02 * i) * cos(a), (0.1 + 0.02 * i) * sin(a), h), (0.04, 0.03, 0.012), 'timber' if i % 2 else 'green', (30 * i, 20, 50 * i), edge=0.003)
    m.turn('base', [(0.26, z + 0.08), (0.33, z + 0.18), (0.34, z + 0.36), (0.27, z + 0.56), (0.17, z + 0.66), (0.17, z + 0.72)], '#c4e6ee', alpha=0.2, rough=0.05, n=32)
    m.hoop('base', (0, 0, z + 0.7), Z, 0.17, 0.05, 0.022, 'gold')
    m.hoop('base', (0, 0, z + 0.27), Z, 0.342, 0.035, 0.012, 'brass')
    m.gauge('base', (0.3, -0.18, z + 0.27), 0.06, (0.8, -0.6, 0))
    m.bone('cork', 'top', (-0.16, 0.1, z + 0.72))
    m.turn('cork', [(0.13, 0.0), (0.15, 0.06), (0.17, 0.08), (0.17, 0.12), (0.06, 0.15)], 'oak', (0.16, -0.1, 0), n=22)
    m.ring('cork', (0.16, -0.1, 0.19), 0.045, 0.014, 'gold', (1, 1, 0))
    m.bone('gale', 'top', (0, 0, z + 0.72))
    for k in range(3):
        pts = [((0.05 + 0.2 * t) * cos(k / 3 + 1.2 * t), (0.05 + 0.2 * t) * sin(k / 3 + 1.2 * t), 0.36 * t) for t in (i / 15 for i in range(16))]
        m.tube('gale', pts, lambda t: 0.034 * (1 - t) + 0.006, '#eefaff', 0.01, 7, glow=0.8)
    m.muzzle('top', (0, 0, z + 0.9), '', 0)

    def pose(t):
        m.pose('wind', (0, 0, 0 if t is None else t * 700))
        m.pose('cork', (0, 0 if t is None else -keys(t, (0, 30), (0.1, 70), (0.45, 74), (0.65, 40), (0.9, 0)), 0))
        on = t is not None and t < 0.6
        m.pose('gale', (0, 0, (t or 0) * 600), scale=(0.7 + t, 0.7 + t, 0.8 + t * 1.2) if on else 0)
    m.pose_fn = pose
    m.idle_fn = lambda p: (m.pose('wind', (0, 0, p * 120)), m.pose('gale', scale=0))
    m.portrait = ('fire', 0.25)
    return m

"""The strange machines, first half: arc towers, frost emitters, tar throwers and mirrors."""
import math

from kit import *  # noqa: F401,F403
from guns import seed, trestle

TAR, GLUE, OIL = '#1c1715', '#cdbb84', '#46300f'
lerp_v = lambda a, b, k: a + (b - a) * k


# --- arc towers --------------------------------------------------------------------

def boiler(m, z, r=0.31, h=0.2, look='copper', pipes=8, u=8):
    """Riveted boiler on an iron ring, with pipes into the ground. Returns the height of its lid."""
    m.turn('base', [(r + 0.03, z), (r + 0.03, z + 0.035), (r + 0.01, z + 0.045)], 'dark', n=36)
    m.turn('base', [(r, z + 0.03), (r, z + h), (r + 0.016, z + h + 0.002), (r + 0.016, z + h + 0.022), (r - 0.01, z + h + 0.034), (r * 0.66, z + h + 0.036)], look, n=36, grain=0)
    m.turn('base', [(r * 0.64, z + h + 0.03), (r * 0.64, z + h + 0.085), (r * 0.58, z + h + 0.1), (r * 0.42, z + h + 0.1)], look, n=30)
    at = lambda q, i, n, o=0.0: (q * cos((i + o) / n), q * sin((i + o) / n))
    m.rivets('base', [(*at(r - 0.028, i, 16, 0.5), z + h + 0.033) for i in range(16)], 0.0115, look)
    m.rivets('base', [(*at(r, i, 18, 0.5), z + 0.065) for i in range(18)], 0.011, look, [(*at(1, i, 18, 0.5), 0) for i in range(18)])
    for i in range(pipes):
        m.elbow('base', (i + 0.5) / pipes, r - 0.02, r + 0.105, z, z + h * 0.62, 0.031, 'iron' if i in (1, 6) else look)
    for i in range(u):
        a = i / u
        c, s = cos(a), sin(a)
        m.pipe('base', [(r * 0.86 * c, r * 0.86 * s, z + h + 0.03), (r * 0.86 * c, r * 0.86 * s, z + h + 0.115), (r * 0.6 * c, r * 0.6 * s, z + h + 0.115)], 0.0145, look, 0.03)
    return z + h + 0.1


def arc(v):
    storm, lance, net = v == 'storm_coil', v == 'lance_coil', v == 'static_net'
    m = Model(1, 1, dirs=24 if lance or net else 16, fire=(0, 0.09) if lance or net else (0, 0.07, 0.15), end=0.2 if lance or net else 0.26, seed=seed(v))
    m.portrait = ('fire', 0)
    z = m.platform()
    look = {'arc': 'copper', 'storm_coil': 'brass', 'lance_coil': 'copper', 'static_net': 'iron'}[v]
    zaps = []

    def zap(name, bone, *paths, r=0.017):
        b = m.bone(name, bone)
        for i, pts in enumerate(paths):
            for j, (p, q) in enumerate(zip(pts, pts[1:])):
                m.bolt_of(b, p, q, r, 0.035, 5, seed=seed(name) + i * 7 + j)
        zaps.append(b)

    def column(h, H, r=0.07):
        """Dark ribbed insulator."""
        m.rod('base', (0, 0, h), (0, 0, H), r * 0.8, look='dark', seg=20)
        n = round((H - h) / 0.03)
        for i in range(n):
            q = h + (H - h) * (i + 0.5) / n
            m.turn('base', [(r * 0.8, q - 0.013), (r, q - 0.006), (r, q + 0.006), (r * 0.8, q + 0.013)], 'leather', n=22, edge=0)
        m.turn('base', [(r * 1.05, H - 0.015), (r * 1.3, H), (r * 1.3, H + 0.02), (r * 0.9, H + 0.045), (r * 0.6, H + 0.06)], 'brass', n=22)
    if lance:
        h = boiler(m, z, 0.27, 0.15, look, 6, 0)
        m.turn('base', [(0.13, h - 0.01), (0.13, h + 0.03), (0.08, h + 0.05), (0.07, h + 0.12), (0.1, h + 0.14)], 'dark', n=24)
        q = h + 0.14
        m.turn('top', [(0.13, q), (0.13, q + 0.025), (0.08, q + 0.035)], 'brass', n=26)
        for s in (1, -1):
            m.side('top', [(-0.09, q + 0.01), (0.09, q + 0.01), (0.05, q + 0.21), (-0.05, q + 0.21)], s * 0.135, 0.035, 'dark')
            m.bolt('top', (0, s * 0.155, q + 0.17), 0.04, 'brass', (0, s, 0))
        m.box('top', (0, 0, q + 0.03), (0.2, 0.3, 0.035), 'dark')
        m.bone('gun', 'top', (0, 0, q + 0.17), (0, -4, 0))
        m.turn('gun', [(0.05, -0.36), (0.09, -0.34), (0.115, -0.3), (0.115, 0.02), (0.09, 0.06)], 'copper', (0, 0, 0), X, 28)
        for x in (-0.27, -0.02):
            m.band('gun', x, 0.115, 'brass', 0.04, 0.013, studs=12)
        for y in (-0.05, 0.05):
            m.pipe('gun', [(-0.22, y, 0.1), (-0.22, y, 0.165), (-0.06, y, 0.165), (-0.06, y, 0.1)], 0.015, 'brass', 0.03)
        m.turn('gun', [(0.055, 0), (0.06, 0.03), (0.035, 0.05), (0.05, 0.07), (0.03, 0.1), (0, 0.105)], 'brass', (-0.36, 0, 0), (-1, 0, 0), 18)
        m.rod('gun', (0.05, 0, 0), (0.66, 0, 0), 0.045, 0.024, 'dark', 18)
        for i in range(6):
            m.ring('gun', (0.12 + i * 0.09, 0, 0), 0.105 - i * 0.0105, 0.018, 'brass', X, 24)
        m.ball('gun', (0.71, 0, 0), 0.055, 'orb')
        m.turn('gun', [(0.034, 0.64), (0.045, 0.66), (0.03, 0.68)], 'brass', (0, 0, 0), X, 16)
        m.bone('hot', 'gun')
        for i in range(5):
            m.ring('hot', (0.165 + i * 0.09, 0, 0), 0.085 - i * 0.01, 0.013, '#c9f6ff', X, 20, 6, glow=1.2)
        m.ball('hot', (0.71, 0, 0), 0.062, '#e2fbff', glow=1.3)
        zap('z0', 'gun', [(0.1, 0.1, 0.05), (0.4, 0.13, 0.06), (0.7, 0.05, 0.02)], [(0.2, -0.1, 0.04), (0.45, -0.11, 0.09), (0.71, -0.04, 0.03)], r=0.012)
        zap('z1', 'gun', [(0.15, -0.09, 0.08), (0.5, 0.02, 0.15), (0.71, 0.0, 0.05)], [(0.2, 0.11, -0.03), (0.5, 0.12, -0.02), (0.71, 0.05, 0.0)], r=0.012)
        m.muzzle('gun', (0.76, 0, 0), 'spark', 0.44)
    elif net:
        h = boiler(m, z, 0.28, 0.16, look, 8, 0)
        for i in range(8):  # copper coil jars round the lid
            c, s = cos((i + 0.5) / 8), sin((i + 0.5) / 8)
            m.turn('base', [(0.034, 0), (0.034, 0.08), (0.02, 0.095), (0.012, 0.12), (0, 0.125)], 'copper', (0.225 * c, 0.225 * s, h - 0.07), Z, 14)
        column(h, h + 0.13)
        q = h + 0.19
        m.turn('top', [(0.08, q - 0.01), (0.08, q + 0.03), (0.04, q + 0.05), (0.04, q + 0.1)], 'brass', n=20)
        m.box('top', (-0.04, 0, q + 0.12), (0.16, 0.13, 0.1), 'iron')
        for s in (1, -1):
            m.pipe('top', [(-0.02, s * 0.06, q + 0.12), (-0.02, s * 0.2, q + 0.12), (0.12, s * 0.27, q + 0.16)], 0.02, 'copper', 0.06, False)
        m.bone('hoop', 'top', (0.14, 0, q + 0.26), (0, -10, 0))
        m.ring('hoop', (0, 0, 0), 0.3, 0.026, 'copper', X, 32, 10)
        for i in range(8):
            c, s = cos((i + 0.5) / 8), sin((i + 0.5) / 8)
            m.turn('hoop', [(0.032, -0.022), (0.036, 0), (0.032, 0.022)], 'brass', (0, 0.3 * c, 0.3 * s), (0, -s, c), 12, edge=0.004)
        for a in (-0.16, 0.0, 0.16):
            r = (0.3 ** 2 - a * a) ** 0.5
            for p, e in (((0, a, -r), (0, a, r)), ((0, -r, a), (0, r, a))):
                m.rod('hoop', p, e, 0.0105, look='steel', seg=8)
        m.bone('hot', 'hoop')
        for a in (-0.16, 0.0, 0.16):
            r = (0.3 ** 2 - a * a) ** 0.5
            for i, (p, e) in enumerate((((0.015, a, -r), (0.015, a, r)), ((0.015, -r, a), (0.015, r, a)))):
                m.bolt_of('hot', p, e, 0.012, 0.016, 9, seed=int(a * 50) + i)
        m.muzzle('hoop', (0.05, 0, 0), 'spark', 0.42)
    else:
        h = boiler(m, z, look=look)
        H = h + (0.4 if not storm else 0.34)
        column(h, H)
        for i in range(4):
            m.ring('base', (0, 0, h + 0.05 + i * 0.09), 0.185 if not storm else 0.2 - i * 0.02, 0.0185, 'brass' if not storm else 'copper', n=34, m=10)
        for i in range(3):  # posts that hold the rings
            c, s = cos(i / 3 + 0.21), sin(i / 3 + 0.21)
            m.rod('base', (0.185 * c, 0.185 * s, h - 0.02), (0.185 * c, 0.185 * s, h + 0.33), 0.009, look='dark', seg=8) if not storm else None
        q = H + 0.06
        if storm:
            m.turn('top', [(0.06, q - 0.01), (0.06, q + 0.05)], 'brass', n=18)
            B = (0, 0, q + 0.1)
            m.ring('top', B, 0.175, 0.062, 'copper', Z, 36, 14)
            for r in (0.115, 0.235):
                m.ring('top', B, r, 0.012, 'brass', Z, 36, 8)
            m.turn('top', [(0.13, q + 0.06), (0.13, q + 0.13), (0.05, q + 0.15), (0.035, q + 0.2)], 'dark', n=26)
            m.ball('top', (0, 0, q + 0.27), 0.085, 'orb')
            tips = []
            for i in range(5):
                c, s = cos(i / 5), sin(i / 5)
                far = 1.12 if i == 0 else 1.0
                tip = (0.35 * far * c, 0.35 * far * s, q + 0.27)
                m.tube('top', [(0.2 * c, 0.2 * s, q + 0.13), (0.3 * far * c, 0.3 * far * s, q + 0.16), tip], 0.016, 'brass', 0.06, 8)
                m.ball('top', tip, 0.034, 'brass', seg=(12, 8))
                tips.append(tip)
            C = (0, 0, q + 0.27)
            zap('z0', 'top', [C, (0.17, 0.09, q + 0.42), tips[0]], [C, (-0.1, 0.17, q + 0.42), tips[2]], [C, (0.0, -0.2, q + 0.36), tips[4]])
            zap('z1', 'top', [C, (0.18, -0.06, q + 0.44), tips[0]], [C, (0.06, 0.2, q + 0.4), tips[1]], [C, (-0.18, -0.09, q + 0.42), tips[3]])
            m.muzzle('top', (tips[0][0] + 0.03, 0, tips[0][2]), 'spark', 0.42)
            br = 0.09
        else:
            m.turn('top', [(0.05, q - 0.015), (0.075, q), (0.075, q + 0.02), (0.04, q + 0.035)], 'brass', n=22)
            C = (0, 0, q + 0.125)
            m.ball('top', C, 0.105, 'orb', seg=(26, 16))
            m.ball('top', (-0.045, -0.06, q + 0.175), (0.02, 0.026, 0.02), '#ffffff', glow=0.9, edge=0)
            tips = []
            for s in (1, -1):  # horns that reach toward the target
                tip = (0.27, s * 0.085, q + 0.15)
                m.tube('top', [(0.0, s * 0.06, q + 0.01), (0.05, s * 0.19, q + 0.02), (0.19, s * 0.2, q + 0.12), tip], 0.0165, 'copper', 0.07, 9)
                m.ball('top', tip, 0.034, 'brass', seg=(12, 8))
                tips.append(tip)
            low = h + 0.12
            zap('z0', 'top', [C, (0.17, 0.02, q + 0.25), tips[0]], [(0.06, 0.08, q + 0.14), (0.14, 0.27, q + 0.04), (0.08, 0.27, low + 0.12), (0.03, 0.19, low)], [(-0.05, -0.08, q + 0.1), (-0.14, -0.28, q + 0.02), (-0.06, -0.2, low + 0.05)])
            zap('z1', 'top', [C, (0.18, -0.03, q + 0.26), tips[1]], [(-0.07, 0.07, q + 0.12), (-0.17, 0.25, q + 0.0), (-0.1, 0.17, low + 0.05)], [(0.07, -0.08, q + 0.14), (0.16, -0.26, q + 0.03), (0.12, -0.26, low + 0.1), (0.04, -0.19, low)])
            m.muzzle('top', (0.31, 0, q + 0.15), 'spark', 0.42)
            br = 0.113
        m.bone('hot', 'top')
        m.ball('hot', C, br, '#dcf9ff', seg=(22, 14), glow=1.15)

    def pose(t):
        i = -1 if t is None else 0 if t < 0.04 else 1 if t < 0.1 else 2
        m.show('hot', i in (0, 1))
        for k, b in enumerate(zaps):
            m.show(b, i == k)
        if lance:
            m.pose('gun', loc=(-0.07 * fall(t, 0.3), 0, 0))
        if net:
            m.pose('hoop', loc=(0.08 * fall(t, 0.3), 0, 0), scale=1 + 0.1 * fall(t, 0.3))
    m.pose_fn = pose
    return m


# --- frost emitters ----------------------------------------------------------------

def rime(m, z, n=7):
    """Snow and icicles on the platform's edge."""
    e = shrink(m.pad, 0.05)
    for i in range(n):
        k = (i * 5) % 8
        a, b = e[k], e[(k + 1) % 8]
        u = m.rnd.uniform(0.2, 0.8)
        x, y = lerp(a, b, u)
        m.patch('base', x, y, z + 0.018, m.rnd.uniform(0.05, 0.085))
        o, p = m.pad[k], m.pad[(k + 1) % 8]
        q0, q1 = lerp(o, p, max(0, u - 0.12)), lerp(o, p, min(1, u + 0.12))
        m.icicles('base', (*q0, z + 0.02), (*q1, z + 0.02), 4, 0.075)
    for _ in range(n):
        a, r = m.rnd.random(), m.rnd.uniform(0.36, 0.42) * min(m.w, m.h)
        m.patch('base', r * cos(a), r * sin(a), z - 0.004, m.rnd.uniform(0.04, 0.08))


def fount(m, z, r=0.29, h=0.18, look='dark', trim='brass'):
    """Eight-sided iron housing with buttresses, brass pipes and a glowing basin on top."""
    m.turn('base', [(r, z), (r, z + 0.03), (r - 0.03, z + 0.045), (r - 0.03, z + h - 0.02), (r + 0.01, z + h), (r + 0.01, z + h + 0.03), (r - 0.05, z + h + 0.035), (r - 0.06, z + h + 0.012)], look, n=8, spin=22.5)
    for i in range(8):
        a = i / 8 + 1 / 16
        m.fin('base', [(r - 0.03, 0), (r + 0.125, 0), (r + 0.125, 0.03), (r + 0.06, 0.07), (r + 0.035, 0.13), (r + 0.03, h + 0.05), (r - 0.03, h + 0.05)], a, 0.052, look, (0, 0, z))
        m.rivets('base', [((r + 0.034) * cos(a), (r + 0.034) * sin(a), z + h * 0.92)], 0.014, 'iron', (cos(a), sin(a), 0))
    m.turn('base', [(r - 0.055, z + h + 0.012), (r - 0.055, z + h + 0.02)], 'ice', n=24)
    m.ring('base', (0, 0, z + h + 0.024), r * 0.55, 0.012, 'rime', n=26)
    m.turn('base', [(r * 0.5, z + h + 0.02), (r * 0.3, z + h + 0.03), (0, z + h + 0.035)], '#d5f6ff', n=20, glow=0.95, edge=0)
    # Dial and ice on the face toward the viewer, pipes on the others
    c = math.cos(math.radians(-45)), math.sin(math.radians(-45))
    q = (r - 0.03) * 0.924 + 0.002
    m.gauge('base', (q * c[0], q * c[1], z + h * 0.42), 0.037, (*c, 0), trim)
    u = (-c[1], c[0])
    m.icicles('base', (q * c[0] - u[0] * 0.07, q * c[1] - u[1] * 0.07, z + h), (q * c[0] + u[0] * 0.07, q * c[1] + u[1] * 0.07, z + h), 6, 0.075, 0.012)
    for a in (-0.25, 0.0, 0.25, 0.5):
        m.elbow('base', a, r - 0.05, r + 0.115, z, z + h * 0.66, 0.03, trim)
    for a in (0.12, 0.62):
        x, y = (r + 0.1) * cos(a), (r + 0.1) * sin(a)
        m.pipe('base', [((r - 0.05) * cos(a), (r - 0.05) * sin(a), z + 0.06), (x, y, z + 0.06), (x, y, z + 0.2)], 0.026, trim, 0.06)
        m.turn('base', [(0.03, 0), (0.036, 0.02), (0.036, 0.12), (0.028, 0.13), (0.024, 0.11)], 'rime', (x, y, z + 0.2), Z, 14)
    return z + h


def frost(v):
    snap, engine, split = v == 'cold_snap', v == 'glacier_engine', v == 'shatter_emitter'
    size = 1.5 if engine else 1
    m = Model(size, size, dirs=1, fire=(0, 0.08, 0.18, 0.32, 0.46), end=0.62, idle=8, idle_time=2.4, seed=seed(v))
    m.portrait = ('fire', 0.08)
    z = m.platform()
    rime(m, z, 9 if engine else 7)
    if engine:
        # Iron cradle with a block of ice frozen into it
        m.box('base', (0, 0, z + 0.1), (1.0, 1.0, 0.2), 'dark')
        m.box('base', (0, 0, z + 0.215), (1.06, 1.06, 0.035), 'iron')
        for x in (-1, 1):
            for y in (-1, 1):
                m.box('base', (x * 0.47, y * 0.47, z + 0.47), (0.1, 0.1, 0.55), 'rime')
                m.box('base', (x * 0.47, y * 0.47, z + 0.76), (0.14, 0.14, 0.06), 'iron')
                m.crystal('base', (x * 0.47, y * 0.47, z + 0.84), 0.035, 0.2)
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            m.beam('base', (a[0] * 0.47, a[1] * 0.47, z + 0.69), (b[0] * 0.47, b[1] * 0.47, z + 0.69), 0.05, 0.06, 'rime')
            m.icicles('base', (a[0] * 0.5, a[1] * 0.5, z + 0.67), (b[0] * 0.5, b[1] * 0.5, z + 0.67), 9, 0.12, 0.014)
        for x in (-0.3, 0.0, 0.3):  # vents with the cold shining out
            m.box('base', (x, -0.505, z + 0.1), (0.2, 0.02, 0.12), 'iron')
            for i in range(4):
                m.box('base', (x - 0.06 + i * 0.04, -0.518, z + 0.1), (0.018, 0.012, 0.09), '#bdefff', glow=0.95, edge=0)
        m.gauge('base', (0.505, -0.3, z + 0.11), 0.075, X)
        m.gear('base', (0.525, 0.02, z + 0.12), 0.12, 'brass', X, 16, 0.03)
        m.gear('base', (0.525, 0.21, z + 0.14), 0.085, 'copper', X, 12, 0.03)
        m.pipe('base', [(0.5, 0.38, z + 0.1), (0.64, 0.38, z + 0.1), (0.64, 0.38, z + 0.42), (0.5, 0.38, z + 0.5)], 0.042, 'brass', 0.08)
        m.pipe('base', [(-0.38, -0.5, z + 0.1), (-0.38, -0.64, z + 0.1), (-0.38, -0.64, z + 0.42), (-0.38, -0.48, z + 0.5)], 0.042, 'brass', 0.08)
        for x, y, h in ((-0.3, 0.52, 0.62), (-0.52, 0.3, 0.5)):
            m.turn('base', [(0.05, 0), (0.05, h), (0.068, h + 0.02), (0.068, h + 0.05), (0.045, h + 0.05), (0.045, h)], 'iron', (x, y, z + 0.2), Z, 18)
        m.turn('top', [(0.5, z + 0.235), (0.54, z + 0.32), (0.5, z + 0.6), (0.36, z + 0.72)], 'ice', n=7, edge=0.02, spin=14)
        for i in range(7):  # slabs that lean out of the block
            a = i / 7 + 0.03
            m.crystal('top', (0.33 * cos(a), 0.33 * sin(a), z + 0.52), 0.13, 0.52 + 0.1 * (i % 3), 'ice' if i % 2 else 'frost', 6, (-13 * sin(a), 13 * cos(a), i * 40))
        for x, y, r, h, tx, ty in ((0.16, -0.17, 0.1, 0.56, 7, 9), (-0.15, -0.12, 0.12, 0.74, 3, -6), (0.1, 0.18, 0.11, 0.62, -10, 6), (-0.2, 0.18, 0.09, 0.5, -8, -12), (0.0, 0.0, 0.13, 0.95, 0, 2)):
            m.crystal('top', (x, y, z + 0.72), r, h, 'ice', 6, (tx, ty, x * 200))
        R0, big = 0.62, 1.3
    elif snap:
        h = fount(m, z, 0.27, 0.12, 'dark', 'copper')
        for i in range(9):
            a = i / 9
            m.bone(f's{i}', 'top', (0.17 * cos(a), 0.17 * sin(a), h + 0.02), (0, 24 if i % 2 else 13, a * 360))
            m.crystal(f's{i}', (0, 0, 0.13), 0.062 if i % 2 else 0.055, 0.42 if i % 2 else 0.6, 'ice' if i % 3 else 'frost')
        m.bone('main', 'top', (0, 0, h + 0.3))
        m.crystal('main', (0, 0, 0.1), 0.085, 0.85, 'ice')
        R0, big = 0.4, 1.0
    else:
        h = fount(m, z)
        if split:
            # Two iron jaws press on a crystal that is split down the middle
            for s in (1, -1):
                a = 0.125 if s > 0 else 0.625
                c = lambda r, q: (r * cos(a), r * sin(a), h + q)
                for w in (-0.06, 0.06):
                    o = Vector((-sin(a) * w, cos(a) * w, 0))
                    m._sweep('base', [Vector(c(r, q)) + o for r, q in ((0.27, 0.0), (0.33, 0.16), (0.35, 0.32), (0.31, 0.46), (0.21, 0.54))], lambda k: 0.034 - 0.012 * k, 'rime', 9)
                m.rod('base', c(0.37, 0.27), c(0.17, 0.27), 0.034, look='brass')
                m.rod('base', c(0.4, 0.27), c(0.33, 0.27), 0.055, look='dark')
                m.turn('base', [(0.03, 0), (0.075, 0.02), (0.075, 0.045), (0.05, 0.05)], 'iron', c(0.19, 0.27), (-cos(a), -sin(a), 0), 16)
                m.crystal('base', c(0.2, 0.6), 0.025, 0.13)
            m.bone('main', 'top', (0, 0, h + 0.3))
            u = Vector((cos(0.125), sin(0.125), 0))
            v3 = Vector((-u.y, u.x, 0))
            for s in (1, -1):
                m.bone(f'half{s}', 'main')
                jag = [(0.012, 0.32), (0.04, 0.2), (0.005, 0.1), (0.035, -0.02), (0.008, -0.13), (0.02, -0.25)]
                out = [(0.02, -0.25), (0.09, -0.12), (0.12, 0.02), (0.1, 0.16), (0.012, 0.32)]
                poly = [(q, w) for q, w in jag] + out[1:-1]
                bm = bmesh.new()
                rows = [[bm.verts.new(u * s * q + v3 * d + Vector((0, 0, w))) for q, w in poly] for d in (-0.075, 0.075)]
                bm.faces.new(rows[0])
                bm.faces.new(rows[1])
                for i in range(len(poly)):
                    j = (i + 1) % len(poly)
                    bm.faces.new((rows[0][i], rows[0][j], rows[1][j], rows[1][i]))
                m._add(f'half{s}', bm, Matrix.Identity(4), 'ice' if s > 0 else 'frost', edge=0.022)
        else:
            # Gothic cage round a hanging crystal
            Rr, T = 0.275, h + 0.42
            for i in range(8):
                a, b = i / 8 + 1 / 16, (i + 1) / 8 + 1 / 16
                p = lambda q, r, w: (r * cos(q), r * sin(q), w)
                m.rod('base', p(a, Rr, h + 0.04), p(a, Rr, T), 0.0155, look='rime', seg=10)
                m.turn('base', [(0.028, 0), (0.028, 0.035), (0.018, 0.05)], 'dark', p(a, Rr, h + 0.035), Z, 10)
                m.turn('base', [(0.016, 0), (0.026, 0.02), (0.026, 0.07), (0.018, 0.085)], 'dark', p(a, Rr, T - 0.045), Z, 10)
                m.crystal('base', p(a, Rr, T + 0.075), 0.0185, 0.13)
                mid = (a + b) / 2
                m._sweep('base', [Vector(p(a + (b - a) * k, Rr * (1 - 0.076 * math.sin(math.pi * k)), T - 0.13 + 0.115 * math.sin(math.pi * k) ** 0.6)) for k in (0.02, 0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9, 0.98)], 0.0095, 'dark', 7)
                m.beam('base', p(a, Rr, T), p(b, Rr, T), 0.026, 0.026, 'dark')
                m._sweep('base', [Vector(p(a, r, T + w)) for r, w in ((Rr, 0.0), (Rr * 0.97, 0.07), (Rr * 0.82, 0.145), (Rr * 0.55, 0.2), (0.05, 0.225))], 0.0125, 'dark', 8)
            m.turn('base', [(0.05, T + 0.2), (0.062, T + 0.215), (0.062, T + 0.235), (0.035, T + 0.255), (0.03, T + 0.28)], 'dark', n=16)
            m.crystal('base', (0, 0, T + 0.345), 0.04, 0.2)
            m.bone('main', 'top', (0, 0, h + 0.27))
            m.crystal('main', (0, 0, 0.0), 0.098, 0.46, 'ice', 6, low=0.45)
        R0, big = 0.4, 1.0
    # Spikes of ice that shoot up round it on every pulse
    n = 14 if engine else 11
    m.bone('spikes', 'top', (0, 0, z - 0.01))
    for i in range(n):
        a = (i + 0.3 * (i % 2)) / n
        r = R0 * (1.0 if i % 2 else 1.1)
        m.crystal('spikes', (r * cos(a), r * sin(a), 0.05), 0.035 * big, (0.26 if i % 2 else 0.18) * big, 'ice' if i % 3 else 'frost', 5, (-16 * sin(a), 16 * cos(a), 0), 0.3)

    def pose(t):
        k = fall(t, 0.5)
        grow = 0 if t is None else keys(t, (0, 0.55), (0.08, 1.0), (0.2, 1.0), (0.46, 0.35), (0.62, 0.0))
        m.pose('spikes', loc=(0, 0, -0.05 * (1 - grow)), scale=(1, 1, max(0.02, grow)) if grow > 0.05 else 0)
        if engine:
            m.pose('top', scale=(1 + 0.04 * k, 1 + 0.04 * k, 1 + 0.03 * k))
            return
        m.pose('main', (0, 0, 0 if split else 60 * k), (0, 0, 0.05 * k), 1 + 0.16 * k)
        if snap:
            for j in range(9):
                m.pose(f's{j}', (0, 9 * k, 0), (0.03 * k * cos(j / 9), 0.03 * k * sin(j / 9), 0), 1 + 0.18 * k)
        if split:
            for s in (1, -1):
                m.pose(f'half{s}', loc=(s * 0.06 * k * cos(0.125), s * 0.06 * k * sin(0.125), 0))

    def idle(p):
        if engine:
            m.pose('top', loc=(0.004 * sin(p * 2), 0.004 * cos(p * 2), 0.008 * sin(p)))
        elif snap:
            m.pose('main', (0, 0, 60 * p), (0, 0, 0.02 * sin(p)))
            for j in range(9):
                m.pose(f's{j}', (0, 1.5 * sin(p, j / 9), 0))
        else:
            m.pose('main', (0, 0, 0 if split else 60 * p), (0, 0, 0.018 * sin(p)))
            if split:
                for s in (1, -1):
                    q = s * 0.007 * (1 + sin(p))
                    m.pose(f'half{s}', loc=(q * cos(0.125), q * sin(0.125), 0))
    m.pose_fn, m.idle_fn = pose, idle
    return m


# --- tar throwers ------------------------------------------------------------------

def drip(m, bone, p, L, r=0.018, look=TAR, out=(0, 0, 0)):
    """Thick drop running down from p."""
    p = Vector(p)
    e = p + Vector(out) * L - Vector((0, 0, L))
    m.rod(bone, p, e, r * 1.15, r * 0.6, look, 9, rough=0.16)
    m.ball(bone, e, (r, r, r * 1.35), look, seg=(10, 7), rough=0.16)


def splat(m, loc, s, look, parent='gun'):
    """Gob leaving the muzzle along +X, hidden until shown."""
    b = m.bone('splat', parent, loc)
    m.ball(b, (s * 0.3, 0, 0), (s * 0.6, s * 0.44, s * 0.44), look, rough=0.14)
    for x, y, q, r in ((1.05, 0.28, 0.2, 0.24), (1.15, -0.26, 0.0, 0.2), (0.9, -0.05, 0.48, 0.18), (1.4, 0.05, 0.12, 0.13), (0.8, 0.42, -0.15, 0.12)):
        m.ball(b, (s * x, s * y, s * q), s * r, look, seg=(12, 8), rough=0.14)
        m.rod(b, (s * 0.35, s * y * 0.5, s * q * 0.5), (s * x, s * y, s * q), s * 0.16, s * 0.06, look, 8, rough=0.14)


def tar(v):
    pitch, oil, glue = v == 'pitch_cannon', v == 'oil_sprayer', v == 'glue_mortar'
    m = Model(1.2, 1.0, dirs=24, fire=(0,), end=0.3, seed=seed(v))
    goo = GLUE if glue else OIL if oil else TAR
    if v == 'tar':
        z = m.iron_plate(0.075, 'pot')
        for i, (x, y) in enumerate(((0.36, -0.3), (0.4, 0.27), (-0.38, 0.3), (-0.42, -0.2))):
            a = math.atan2(y, x)
            m.pipe('base', [(0.2 * math.cos(a), 0.2 * math.sin(a), z + 0.2), (x, y, z + 0.2), (x, y, z)], 0.045, 'iron', 0.09)
        for a in (0.3, 0.55, 0.8, 0.05):  # brackets under the pot
            m.fin('base', [(0.14, 0), (0.38, 0), (0.35, 0.05), (0.27, 0.24), (0.2, 0.26)], a, 0.04, 'dark', (0, 0, z))
        m.turn('base', [(0.2, z), (0.22, z + 0.02), (0.2, z + 0.1)], 'dark', n=26)
        # Pot
        b = z + 0.05
        m.turn('top', [(0.17, b), (0.25, b + 0.04), (0.315, b + 0.14), (0.335, b + 0.27), (0.315, b + 0.42), (0.265, b + 0.52), (0.262, b + 0.545)], 'pot', n=40)
        m.turn('top', [(0.262, b + 0.535), (0.312, b + 0.55), (0.32, b + 0.575), (0.312, b + 0.6), (0.262, b + 0.6), (0.258, b + 0.5)], 'iron', n=40)
        m.turn('top', [(0.26, b + 0.535), (0, b + 0.54)], '#1f1411', n=34, rough=0.55, edge=0)
        for x, y, r, c in ((-0.12, -0.05, 0.05, TAR), (0.1, 0.07, 0.055, TAR), (0.03, -0.14, 0.035, TAR), (-0.05, 0.14, 0.03, TAR), (0.17, -0.06, 0.025, TAR)):
            m.ball('top', (x, y, b + 0.54), (r, r, r * 0.75), c, seg=(14, 9), rough=0.1)
        for i in range(12):
            a, r = m.rnd.random(), m.rnd.uniform(0.05, 0.23)
            q = m.rnd.uniform(0.01, 0.022)
            m.ball('top', (r * cos(a), r * sin(a), b + 0.541), (q * 1.4, q, q * 0.4), '#ff8f2c' if i % 3 else '#ffc266', seg=(8, 5), glow=1.0)
        for a, L in ((0.72, 0.17), (0.78, 0.09), (0.95, 0.12), (0.45, 0.14), (0.2, 0.1)):
            drip(m, 'top', (0.325 * cos(a), 0.325 * sin(a), b + 0.56), L, 0.019)
            m.ball('top', (0.3 * cos(a), 0.3 * sin(a), b + 0.6), (0.035, 0.035, 0.014), TAR, seg=(10, 6), rough=0.14)
        # Furnace door on one side, gears on the other, handles
        a = 0.75
        c, s = cos(a), sin(a)
        u = (-s, c)
        P = lambda k, r, q: (r * c + u[0] * k, r * s + u[1] * k, b + q)
        m.panel('top', [P(-0.125, 0.352, 0.12), P(0.125, 0.352, 0.12), P(0.125, 0.352, 0.34), P(-0.125, 0.352, 0.34)], 0.06, 'dark', 0.11, 0.022, 0.011)
        for i in range(4):
            m.panel('top', [P(-0.075 + i * 0.05 - 0.013, 0.355, 0.165), P(-0.075 + i * 0.05 + 0.013, 0.355, 0.165), P(-0.075 + i * 0.05 + 0.013, 0.355, 0.295), P(-0.075 + i * 0.05 - 0.013, 0.355, 0.295)], 0.008, '#ff9b30' if i % 2 else '#ffb84e', glow=1.05, edge=0)
        m.pipe('top', [P(0.135, 0.33, 0.17), P(0.135, 0.39, 0.17), P(0.135, 0.39, 0.29), P(0.135, 0.33, 0.29)], 0.012, 'iron', 0.02)
        for a in (0.62, 0.38):
            c2, s2 = cos(a), sin(a)
            w = (-s2, c2)
            h = lambda k, r, q: (r * c2 + w[0] * k, r * s2 + w[1] * k, b + q)
            m.pipe('top', [h(-0.06, 0.29, 0.43), h(-0.06, 0.37, 0.45), h(0.06, 0.37, 0.45), h(0.06, 0.29, 0.43)], 0.015, 'copper', 0.03)
        m.pipe('top', [(-0.2, 0.0, b + 0.6), (-0.2, 0.0, b + 0.7), (-0.33, 0.0, b + 0.7), (-0.33, 0.0, b + 0.58)], 0.017, 'copper', 0.03)
        for x, y, q, r, look in ((-0.1, 0.36, 0.33, 0.12, 'brass'), (0.06, 0.37, 0.44, 0.085, 'iron')):
            m.gear('top', (x, y, b + q), r, look, Y, 14, 0.03)
            m.rod('top', (x, y - 0.1, b + q), (x, y, b + q), 0.018, look='dark')
        m.bone('gun', 'top', (0.29, 0, b + 0.3), (0, -8, 0))
        m.flange('gun', (0.0, 0, 0), 0.125, 'brass', X, 0.035, 9)
        m.barrel('gun', [(0.02, 0.09), (0.05, 0.085), (0.12, 0.08), (0.125, 0.092), (0.16, 0.092), (0.165, 0.076), (0.25, 0.07), (0.255, 0.08), (0.28, 0.08), (0.36, 0.042), (0.365, 0.055), (0.42, 0.058)], 'brass', 0.036, 0.07)
        m.bolt('gun', (0.14, 0, 0.09), 0.026, 'bronze', Z)
        drip(m, 'gun', (0.41, 0, -0.045), 0.08, 0.017)
        L, big = 0.42, 0.24
        m.bone('steam', 'top')
        m.pose('steam', scale=0)
    elif oil:
        z = m.turntable(0.33, m.platform(cut=0.24), rim='brass')
        b = z + 0.27
        m.turn('top', [(0.22, z - 0.01), (0.22, z + 0.02), (0.14, z + 0.04)], 'dark', n=26)
        for x in (-0.3, 0.02):
            m.side('top', [(x - 0.03, z), (x + 0.03, z), (x + 0.03, b - 0.1), (x - 0.03, b - 0.1)], 0, 0.3, 'dark')
            m.hoop('top', (x, 0, b), X, 0.2, 0.05, 0.016, 'iron', 34)
        m.box('top', (-0.14, 0, z + 0.03), (0.5, 0.26, 0.04), 'dark')
        m.turn('top', [(0.08, -0.45), (0.15, -0.43), (0.195, -0.37), (0.2, -0.32), (0.2, 0.05), (0.195, 0.1), (0.15, 0.16), (0.08, 0.18)], 'copper', (0, 0, b), X, 36)
        m.rivets('top', [(x, 0.201 * cos(i / 14), b + 0.201 * sin(i / 14)) for x in (-0.22, -0.05) for i in range(14)], 0.011, 'copper', [(0, cos(i / 14), sin(i / 14)) for _ in (0, 1) for i in range(14)])
        m.gauge('top', (-0.16, -0.198, b + 0.05), 0.048, (0, -1, 0.25))
        m.turn('top', [(0.06, 0), (0.06, 0.03), (0.045, 0.04), (0.045, 0.06), (0, 0.065)], 'brass', (-0.33, 0, b + 0.19), Z, 18)  # filler cap
        # Hand pump
        m.turn('top', [(0.05, 0), (0.05, 0.12), (0.035, 0.135)], 'brass', (-0.14, 0.05, b + 0.18), Z, 18)
        m.bone('pump', 'top', (-0.14, 0.05, b + 0.38))
        m.rod('pump', (0, 0, -0.12), (0, 0, 0.05), 0.014, look='steel', seg=10)
        m.rod('pump', (0, -0.11, 0.055), (0, 0.11, 0.055), 0.02, look='wood', seg=10)
        m.pipe('top', [(-0.14, 0.05, b + 0.24), (-0.02, 0.12, b + 0.26), (0.14, 0.12, b + 0.2), (0.2, 0.03, b + 0.09)], 0.017, 'rust', 0.06)
        m.bone('gun', 'top', (0.17, 0, b + 0.02), (0, -10, 0))
        m.turn('gun', [(0.07, 0), (0.075, 0.03), (0.05, 0.05), (0.045, 0.06)], 'dark', (0, 0, 0), X, 20)
        m.barrel('gun', [(0.02, 0.05), (0.26, 0.042), (0.265, 0.06), (0.3, 0.062), (0.32, 0.05), (0.44, 0.115), (0.46, 0.12)], 'brass', 0.105, 0.1)
        m.band('gun', 0.12, 0.047, 'bronze', 0.03, 0.01, studs=6)
        m.bolt('gun', (0.2, 0, 0.045), 0.026, 'dark', Z)
        m.pipe('gun', [(0.46, -0.04, -0.08), (0.52, -0.02, -0.06), (0.53, 0, 0.02)], 0.009, 'iron', 0.02, False)  # pilot
        m.ball('gun', (0.53, 0, 0.035), (0.013, 0.013, 0.024), '#ffb347', seg=(9, 7), glow=1.1)
        drip(m, 'gun', (0.44, 0, -0.105), 0.09, 0.015, OIL)
        for x, y in ((-0.4, -0.33), (0.4, 0.31)):  # spare cans
            m.turn('base', [(0.06, 0), (0.065, 0.02), (0.065, 0.11), (0.04, 0.14), (0.02, 0.15), (0.02, 0.18)], 'red', (x, y, 0.09), Z, 16)
        L, big = 0.46, 0.2
    else:
        z = m.turntable(0.33, m.platform(cut=0.24), rim='brass' if pitch else 'copper')
        R1 = 0.185 if pitch else 0.17
        m.turn('top', [(0.24, z - 0.01), (0.24, z + 0.02), (0.16, z + 0.04)], 'dark', n=26)
        h = z + 0.36
        body, trim = ('iron', 'brass') if pitch else ('wood', 'iron')
        for s in (1, -1):
            m.beam('top', (-0.34, s * (R1 + 0.045), z + 0.07), (0.3, s * (R1 + 0.045), z + 0.07), 0.075, 0.1, 'oak' if pitch else 'wood')
            m.box('top', (0.3, s * (R1 + 0.045), z + 0.07), (0.06, 0.09, 0.115), 'iron')
            m.side('top', [(-0.2, z + 0.11), (0.18, z + 0.11), (0.07, h + 0.04), (0.03, h + 0.075), (-0.03, h + 0.075), (-0.07, h + 0.04)], s * (R1 + 0.045), 0.055, 'dark')
            m.turn('top', [(0.06, 0), (0.06, 0.02), (0.045, 0.03), (0, 0.034)], trim, (0, s * (R1 + 0.07), h), (0, s, 0), 20)
        for x in (-0.3, 0.22):
            m.beam('top', (x, -R1 - 0.04, z + 0.06), (x, R1 + 0.04, z + 0.06), 0.08, 0.07, 'oak' if pitch else 'wood')
        m.bone('gun', 'top', (0, 0, h), (0, -20 if pitch else -52, 0))
        L = 0.5 if pitch else 0.46
        if pitch:
            m.barrel('gun', [(-0.38, 0.06), (-0.36, 0.12), (-0.3, 0.17), (-0.22, R1 * 1.03), (0.05, R1 * 1.02), (L - 0.12, R1 * 0.86), (L - 0.1, R1 * 1.02), (L - 0.03, R1 * 1.1), (L, R1 * 1.05)], body, R1 * 0.82, 0.12, n=34)
            for x, r in ((-0.2, 1.04), (0.02, 1.03), (0.2, 0.96)):
                m.band('gun', x, R1 * r, trim, 0.045, 0.013, studs=12)
            m.turn('gun', [(0.035, 0), (0.045, 0.03), (0.06, 0.05), (0.04, 0.09), (0, 0.1)], 'iron', (-0.38, 0, 0), (-1, 0, 0), 14)
            m.turn('gun', [(0.05, 0), (0.07, 0.05), (0.085, 0.1), (0.075, 0.1), (0.06, 0.07)], 'copper', (-0.12, 0, R1 * 0.98), Z, 18)  # filling funnel
        else:
            m.turn('gun', [(R1 * 0.55, -0.34), (R1 * 0.95, -0.32), (R1 * 1.12, -0.12), (R1 * 1.12, 0.1), (R1 * 0.98, L - 0.04), (R1 * 0.95, L), (R1 * 0.78, L), (R1 * 0.74, L - 0.12)], body, (0, 0, 0), X, 12)
            for x, r in ((-0.24, 1.04), (-0.02, 1.13), (0.2, 1.08), (L - 0.05, 0.99)):
                m.band('gun', x, R1 * r, trim, 0.045, 0.012, studs=10)
        m.turn('gun', [(R1 * 0.84, L - 0.045), (R1 * 0.7, L - 0.012), (R1 * 0.4, L + 0.004), (0, L + 0.008)], goo, (0, 0, 0), X, 24, rough=0.2, edge=0)
        r = R1 * (1.03 if pitch else 0.93)
        for a, q in ((0.585, 0.07), (0.645, 0.15), (0.7, 0.09), (0.76, 0.21), (0.82, 0.12), (0.885, 0.17), (0.935, 0.06)):
            c, w = cos(a), sin(a)
            p = Vector((L + 0.012, r * c, r * w))
            e = p + Vector((-q * 0.3 if pitch else -q * 0.75, 0, -q * 0.95 if pitch else -q * 0.65))
            m._sweep('gun', [Vector((L - 0.01, r * 0.72 * c, r * 0.72 * w)), Vector((L + 0.014, r * 0.9 * c, r * 0.9 * w)), p, lerp_v(p, e, 0.5), e], lambda k: 0.034 - 0.017 * k, goo, 9, rough=0.2)
            m.ball('gun', e, (0.021, 0.021, 0.028), goo, seg=(10, 7), rough=0.2)
        # A cask of the stuff stands by
        m.turn('base', [(0.075, 0), (0.095, 0.06), (0.1, 0.1), (0.095, 0.14), (0.075, 0.2)], 'oak', (0.4, -0.32, 0.09), Z, 12)
        for q in (0.035, 0.165):
            m.hoop('base', (0.4, -0.32, 0.09 + q), Z, 0.088, 0.022, 0.009, 'iron', 20)
        m.turn('base', [(0.068, 0), (0, 0.006)], goo, (0.4, -0.32, 0.29), Z, 16, rough=0.14, edge=0)
        drip(m, 'base', (0.45, -0.38, 0.29), 0.1, 0.015, goo)
        big = 0.3 if pitch else 0.26
    splat(m, (L, 0, 0), big, goo)
    m.muzzle('gun', (L, 0, 0), '', 0)

    def pose(t):
        k = fall(t, 0.6)
        if v == 'tar':
            m.pose('gun', loc=(-0.05 * k, 0, 0), scale=1 + 0.1 * k)
            m.pose('top', scale=(1 + 0.025 * k, 1 + 0.025 * k, 1 - 0.035 * k))
        else:
            m.pose('gun', (0, 3 * k, 0), (-0.12 * k, 0, 0))
        on = t is not None and t < 0.12
        m.pose('splat', loc=(0.12 if on and t > 0.05 else 0, 0, 0), scale=(0.75 if t > 0.05 else 1) if on else 0)
        if oil:
            m.pose('pump', loc=(0, 0, 0 if t is None else -0.1 * fall(t, 0.7) ** 0.5))
    m.pose_fn = pose
    return m


# --- mirrors -----------------------------------------------------------------------

def hexagon(w, h, k=0.56):
    return [(0, -h), (w, -h * k), (w, h * k), (0, h), (-w, h * k), (-w, -h * k)]


FACE = (90, 0, 90)  # turns a flat shape to face +X


def pane(m, bone, w, h, look='brass', t=0.05, depth=0.085, crack=False):
    """Six-sided mirror in a heavy frame, facing +X and centred on the bone; its bright copy goes on bone+'!'."""
    grow = lambda q: hexagon(w + q, h + q * 1.35)
    m.rim(bone, grow(0), grow(-t), depth, look, (0, 0, 0), FACE)
    m.rim(bone, grow(-t * 0.55), grow(-t * 1.25), 0.03, 'bronze' if look == 'brass' else 'iron', (depth * 0.32, 0, 0), FACE, edge=0.006)
    m.plate(bone, grow(-t), 0.02, 'mirror', (0.0, 0, 0), FACE, edge=0)
    inner = grow(-t * 2.4)
    for a, b, c, d in zip(grow(-t), grow(-t)[1:] + grow(-t)[:1], inner[1:] + inner[:1], inner):  # bevelled border of the glass
        m.panel(bone, [(0.012, *a), (0.012, *b), (0.03, *c), (0.03, *d)], 0.006, 'mirror', edge=0)
    m.plate(bone, inner, 0.012, 'mirror', (0.026, 0, 0), FACE, edge=0.004)
    hot = m.bone(bone + '!', bone)
    m.plate(hot, grow(-t), 0.01, '#f3fffd', (0.042, 0, 0), FACE, edge=0, glow=1.2)
    for y, q in ((-w * 0.22, 0.045), (w * 0.1, 0.02)):  # reflections across it
        hh = h * 0.5
        m.plate(bone, [(y - q, -hh), (y + q, -hh), (y + q + hh * 0.55, hh), (y - q + hh * 0.55, hh)], 0.002, '#f6fffd', (0.0335, -hh * 0.27, 0), FACE, edge=0, glow=0.95, alpha=0.6)
    # Back
    m.plate(bone, grow(-t * 0.8), 0.025, 'bronze' if look == 'brass' else 'oak', (-0.028, 0, 0), FACE)
    if look == 'brass':
        for a in inner:
            m.beam(bone, (-0.048, 0, 0), (-0.048, a[0] * 0.95, a[1] * 0.95), 0.03, 0.02, look, X, edge=0.006)
        m.turn(bone, [(0.07, 0), (0.07, 0.02), (0.04, 0.035), (0.03, 0.06), (0, 0.065)], look, (-0.04, 0, 0), (-1, 0, 0), 18)
    if crack:
        pts = [(-0.02, h * 0.86), (0.045, h * 0.5), (-0.045, h * 0.14), (0.03, -h * 0.28), (-0.02, -h * 0.84)]
        side = [((0.045, h * 0.5), (w * 0.72, h * 0.42)), ((-0.045, h * 0.14), (-w * 0.75, h * 0.34)), ((0.03, -h * 0.28), (w * 0.75, -h * 0.36)), ((-0.045, h * 0.14), (-w * 0.7, -h * 0.2))]
        for (a, b), (c, d) in list(zip(pts, pts[1:])) + side:
            m.rod(bone, (0.036, a, b), (0.036, c, d), 0.0075, 0.005, INK, 5, edge=0)
        m.plate(bone, [(0.045, h * 0.5), (-0.045, h * 0.14), (-0.0, h * 0.1), (0.08, h * 0.3)], 0.004, '#2d2a2b', (0.036, 0, 0), FACE, edge=0)


def pedestal(m, z=0.0, size=0.8, look='brass'):
    """Stepped square foot with a ribbed column and gears. Returns its top."""
    s = size / 2
    for x in (-1, 1):
        for y in (-1, 1):
            m.box('base', (x * (s - 0.07), y * (s - 0.07), z + 0.025), (0.17, 0.17, 0.05), look)
            m.bolt('base', (x * (s - 0.075), y * (s - 0.075), z + 0.095), 0.03, 'bronze')
    m.box('base', (0, 0, z + 0.06), (size - 0.02, size - 0.02, 0.07), look, edge=0.02)
    m.ground([(s, -s), (s, s), (-s, s), (-s, -s)])
    q = z + 0.095
    m.turn('base', [(0.26, q), (0.26, q + 0.025), (0.22, q + 0.04), (0.2, q + 0.055)], look, n=34)
    m.turn('base', [(0.13, q + 0.03), (0.115, q + 0.2)], 'iron', n=26)
    for i in range(6):
        m.fin('base', [(0.1, 0), (0.215, 0), (0.205, 0.03), (0.155, 0.06), (0.135, 0.19), (0.1, 0.19)], i / 6 + 0.04, 0.034, look, (0, 0, q + 0.045), edge=0.008)
    m.turn('base', [(0.13, q + 0.215), (0.16, q + 0.225), (0.16, q + 0.26), (0.13, q + 0.275), (0.09, q + 0.285)], look, n=28)
    a = math.radians(-20)
    for w, r, d, h in ((a, 0.105, 0.2, 0.13), (a + 0.75, 0.085, 0.2, 0.17)):
        c, sn = math.cos(w), math.sin(w)
        m.gear('base', (d * c, d * sn, q + h), r, look, (c, sn, 0), 16, 0.028)
        m.rod('base', (0.1 * c, 0.1 * sn, q + h), (d * c, d * sn, q + h), 0.02, look='dark')
    return q + 0.285


def mirror(v):
    prism, twin, crack = v == 'prism_array', v == 'twin_mirror', v == 'cracked_mirror'
    m = Model(1, 1, dirs=24, fire=(0, 0.14), end=0.34, seed=seed(v))
    m.facing = 0.13
    if crack:
        z = m.platform()
        m.turn('base', [(0.15, z), (0.17, z + 0.02), (0.15, z + 0.06)], 'iron', n=20)
        for i in range(4):
            c, s = cos(i / 4 + 0.125), sin(i / 4 + 0.125)
            m.beam('base', (0.31 * c, 0.31 * s, z + 0.03), (0.05 * c, 0.05 * s, z + 0.2), 0.06, 0.055, 'wood', Z)
            m.box('base', (0.31 * c, 0.31 * s, z + 0.03), (0.09, 0.09, 0.06), 'iron', (0, 0, i * 90 + 45))
        m.rod('base', (0, 0, z), (0, 0, z + 0.26), 0.055, look='oak', seg=12)
        q = z + 0.26
        m.turn('top', [(0.075, q - 0.02), (0.075, q + 0.02), (0.04, q + 0.03)], 'iron', n=18)
        w, h = 0.23, 0.36
        H = q + 0.1 + h
        m.beam('top', (0, -w - 0.075, q + 0.05), (0, w + 0.075, q + 0.05), 0.07, 0.06, 'wood')
        for s in (1, -1):
            m.beam('top', (0, s * (w + 0.06), q + 0.03), (0, s * (w + 0.06), H + 0.1), 0.055, 0.05, 'wood', X)
            m.bolt('top', (0, s * (w + 0.09), H), 0.035, 'iron', (0, s, 0))
            m.rod('top', (0, s * w * 0.95, H), (0, s * (w + 0.06), H), 0.02, look='iron')
        m.bone('p0', 'top', (0, 0, H), (0, -9, 5))
        pane(m, 'p0', w, h, 'wood', crack=True)
        m.box('p0', (0.03, 0.12, h * 0.72), (0.05, 0.26, 0.05), 'oak', (28, 0, 0))  # a board nailed over the corner
        m.rope('p0', [(0.05, -w * 1.02, -h * 0.42), (0.05, -w * 0.4, -h * 0.86)], 0.014)
        ys = (0,)
        spots = [(0.05, 0, H)]
    elif prism:
        q = pedestal(m)
        m.turn('top', [(0.1, q - 0.01), (0.12, q + 0.01), (0.12, q + 0.03), (0.06, q + 0.045), (0.05, q + 0.09)], 'brass', n=24)
        m.beam('top', (0, -0.36, q + 0.11), (0, 0.36, q + 0.11), 0.08, 0.05, 'brass')
        spots = []
        ys = (-0.28, 0.0, 0.28)
        for i, y in enumerate(ys):
            up = 0.06 if i == 1 else 0.0
            x = 0.06 if i == 1 else 0.0
            m.turn('top', [(0.03, 0), (0.05, 0.02), (0.03, 0.035 + up), (0.075, 0.05 + up), (0.075, 0.07 + up)], 'brass', (x, y, q + 0.13), Z, 16)
            H = q + 0.4 + up
            m.bone(f'p{i}', 'top', (x, y, H), (0, 0, -y * 40))
            tri = [(-0.125, -0.2), (0.125, -0.2), (0.0, 0.27)]
            look = ('glass', 'mirror', 'violet')[i]
            m.plate(f'p{i}', tri, 0.15, look, (0, 0, 0), FACE, edge=0.014)
            for a, b in zip(tri, tri[1:] + tri[:1]):
                for d in (-0.078, 0.078):
                    m.beam(f'p{i}', (d, *a), (d, *b), 0.022, 0.02, 'brass', X, edge=0.005)
            for a in tri:
                m.ball(f'p{i}', (0.082, *a), 0.021, 'brass', seg=(10, 7))
                m.ball(f'p{i}', (-0.082, *a), 0.021, 'brass', seg=(10, 7))
            m.plate(f'p{i}', [(-0.03, -0.12), (0.0, -0.12), (0.03, 0.06)], 0.004, '#ffffff', (0.078, 0, 0), FACE, edge=0, glow=0.9, alpha=0.55)
            m.bone(f'p{i}!', f'p{i}')
            m.plate(f'p{i}!', [(-0.1, -0.18), (0.1, -0.18), (0.0, 0.21)], 0.17, '#f4fffe', (0, 0, 0), FACE, edge=0, glow=1.2)
            spots.append((x + 0.1, y, H - 0.02))
    else:
        q = pedestal(m)
        w, h = (0.17, 0.33) if twin else (0.21, 0.4)
        ys = (0.22, -0.22) if twin else (0,)
        spots = []
        m.turn('top', [(0.08, q - 0.01), (0.1, q + 0.01), (0.1, q + 0.03), (0.05, q + 0.05), (0.045, q + 0.08)], 'brass', n=24)
        H = q + 0.13 + h
        W = w + 0.065 + (0.22 if twin else 0)
        n = 14
        curve = []
        for i in range(n + 1):
            a = i / n * 0.5  # half a turn below the pivots
            curve.append(Vector((0, -W * cos(a), H - (H - q - 0.09) * sin(a) ** 0.8)))
        for a, b in zip(curve, curve[1:]):
            m.beam('top', a, b + (b - a) * 0.08, 0.055, 0.032, 'brass', X, edge=0.007)
        for s in (1, -1):
            m.turn('top', [(0.045, -0.03), (0.045, 0.03), (0.03, 0.035), (0.03, 0.055), (0.038, 0.06), (0.038, 0.08), (0.018, 0.09), (0.018, 0.11), (0.024, 0.115), (0, 0.13)], 'brass', (0, s * W, H), (0, s, 0), 18)
        for i, y in enumerate(ys):
            m.bone(f'p{i}', 'top', (0, y, H), (0, -6, -y * 26))
            pane(m, f'p{i}', w, h)
            spots.append((0.06, y, H))
        if twin:
            m.rod('top', (0, 0, q + 0.06), (0, 0, H), 0.026, look='brass')
            m.ball('top', (0, 0, H + 0.02), 0.045, 'brass')
            m.rod('top', (0, -0.08, H), (0, 0.08, H), 0.018, look='bronze')
        for s in (1, -1):
            m.rod('top', (0, s * (W - 0.09), H), (0, s * W, H), 0.022, look='bronze')
    for p in spots:
        m.muzzle('top', p, 'light', 0.3 if len(spots) > 1 else 0.42)

    def pose(t):
        on = t is not None and t < 0.05
        k = fall(t, 0.4)
        for j in range(len(ys)):
            m.show(f'p{j}!', on)
            m.pose(f'p{j}', (0, 0, 40 * k) if prism else (0, -8 * k, 0), (0, 0, 0.03 * k if prism else 0))
    m.pose_fn = pose
    return m

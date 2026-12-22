"""The big engines: cranes, bells and the rotting-fruit catapults."""
import math

from kit import *  # noqa: F401,F403
from guns import seed
from turrets import planks

# --- cranes ------------------------------------------------------------------------


def horseshoe(m, bone, r=0.23, t=0.112, depth=0.125, leg=0.17, look='scarlet', tip='steel', turn=8):
    """U-shaped magnet hanging below the bone, open end down, held by an iron clamp."""
    n = 14
    q = r - t
    top = -0.05 - r
    arc = lambda k, w: (w * cos(k / n / 2), top + w * sin(k / n / 2))
    pts = [(r, top - leg)] + [arc(i, r) for i in range(n + 1)] + [(-r, top - leg), (-q, top - leg)] + [arc(i, q) for i in range(n, -1, -1)] + [(q, top - leg)]
    m.plate(bone, pts, depth, look, (0, 0, 0), (90, 0, turn), edge=0.013)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    for e in (1, -1):
        x = e * (r - t / 2)
        m.box(bone, (x * c, x * s, top - leg - 0.045), (t * 1.02, depth * 1.02, 0.095), tip, (0, 0, turn), edge=0.013)
    m.box(bone, (0, 0, -0.05 - t / 2), (0.11, depth * 1.16, t * 1.2), 'iron', (0, 0, turn))
    m.ring(bone, (0, 0, -0.035), 0.038, 0.014, 'iron', (s, -c, 0), 14)


def magnet(v):
    if v == 'lodestone_engine':
        return lodestone()
    claw, jaws = v == 'grapple_crane', v == 'crusher_crane'
    m = Model(1.6, 1.2, dirs=16, fire=(0, 0.16, 0.4, 0.72), end=1.1, seed=seed(v))
    z = m.platform(cut=0.24)
    look, base = {'magnet': ('brass', 'dark'), 'grapple_crane': ('verdigris', 'dark'), 'crusher_crane': ('rust', 'dark')}[v]
    # Square plate, ribbed cone and the ring everything turns on
    m.box('base', (0, 0, z + 0.025), (0.84, 0.84, 0.05), 'iron', edge=0.014)
    for x in (-1, 1):
        for y in (-1, 1):
            m.bolt('base', (x * 0.355, y * 0.355, z + 0.05), 0.034)
    q = z + 0.05
    m.turn('base', [(0.35, q), (0.35, q + 0.025), (0.32, q + 0.035), (0.225, q + 0.22)], base, n=36, grain=0)
    for i in range(10):
        c, s = cos((i + 0.5) / 10), sin((i + 0.5) / 10)
        a, b = Vector((0.325 * c, 0.325 * s, q + 0.03)), Vector((0.23 * c, 0.23 * s, q + 0.215))
        m.beam('base', a, b, 0.045, 0.018, 'iron', (c, s, 0.5), edge=0.006)
        for k in (0.2, 0.5, 0.8):
            m.rivets('base', [a + (b - a) * k + Vector((c, s, 0.5)).normalized() * 0.01], 0.0125, 'steel', (c, s, 0.5))
    m.rivets('base', [(0.336 * cos(i / 10), 0.336 * sin(i / 10), q + 0.03) for i in range(10)], 0.013, 'steel')
    m.turn('top', [(0.24, q + 0.2), (0.262, q + 0.21), (0.262, q + 0.27), (0.245, q + 0.285), (0.05, q + 0.29)], look, n=36)
    m.rivets('top', [(0.262 * cos(i / 14), 0.262 * sin(i / 14), q + 0.24) for i in range(14)], 0.0125, look, [(cos(i / 14), sin(i / 14), 0) for i in range(14)])
    f = q + 0.285
    P = f + 0.21  # height of the jib's pivot
    for s in (1, -1):
        m.side('top', [(-0.14, f), (0.13, f), (0.07, P + 0.03), (0.04, P + 0.07), (-0.04, P + 0.07), (-0.07, P + 0.03)], s * 0.15, 0.04, look)
        m.turn('top', [(0.055, 0), (0.055, 0.018), (0.035, 0.03), (0, 0.034)], look, (0, s * 0.17, P), (0, s, 0), 20)
        m.rivets('top', [(x, s * 0.17, f + 0.03) for x in (-0.09, 0.0, 0.08)], 0.013, look, (0, s, 0))
        # Arms that carry the winch
        m.beam('top', (-0.02, s * 0.12, P - 0.02), (-0.4, s * 0.12, P + 0.03), 0.034, 0.06, look)
        m.beam('top', (-0.1, s * 0.12, f + 0.02), (-0.38, s * 0.12, P + 0.0), 0.03, 0.04, look)
    W = (-0.4, 0, P + 0.05)
    m.rod('top', (W[0], -0.09, W[2]), (W[0], 0.09, W[2]), 0.05, look='dark')
    m.coil('top', (W[0], -0.085, W[2]), (W[0], 0.085, W[2]), 0.066, 0.014, 'dark')
    for y in (-0.1, 0.1):
        m.turn('top', [(0.115, -0.015), (0.127, -0.008), (0.127, 0.008), (0.115, 0.015)], look, (W[0], y, W[2]), Y, 26)
    m.rod('top', (W[0], -0.24, W[2]), (W[0], 0.18, W[2]), 0.02, look='dark')
    if jaws:  # a second flywheel and a boiler instead of the hand wheel
        m.turn('top', [(0.09, 0), (0.1, 0.02), (0.1, 0.24), (0.07, 0.3), (0.04, 0.31), (0.04, 0.42), (0.055, 0.43), (0.055, 0.46)], 'iron', (-0.22, 0.0, f), Z, 24)
        for h in (0.06, 0.2):
            m.hoop('top', (-0.22, 0, f + h), Z, 0.1, 0.025, 0.01, 'copper', 24)
    c = (W[0], -0.24, W[2])
    m.ring('top', c, 0.185, 0.021, look, Y, 30)
    for i in range(6):
        a = i / 6 + 0.04
        m.rod('top', c, (c[0] + 0.185 * cos(a), c[1], c[2] + 0.185 * sin(a)), 0.0145, look=look, seg=8)
    m.turn('top', [(0.045, -0.024), (0.045, 0.024), (0.026, 0.036)], look, c, (0, -1, 0), 16)
    # Lattice jib, double pulley and chain
    tilt = {'magnet': -41, 'grapple_crane': -38, 'crusher_crane': -30}[v]
    L = {'magnet': 0.98, 'grapple_crane': 0.92, 'crusher_crane': 0.86}[v]
    m.bone('jib', 'top', (0.0, 0, P), (0, tilt, 0))
    if jaws:
        m.beam('jib', (-0.04, 0, 0), (L, 0, 0), 0.13, 0.12, look, edge=0.014)
        for x in (0.12, 0.34, 0.56, 0.76):
            m.box('jib', (x, 0, 0), (0.05, 0.145, 0.135), 'iron')
            m.rivets('jib', [(x, e * 0.073, h) for e in (1, -1) for h in (-0.035, 0.035)], 0.012, 'steel', [(0, e, 0) for e in (1, -1) for _ in (0, 1)])
        m.rod('jib', (0.1, 0, 0.12), (0.5, 0, 0.1), 0.034, look='brass')
        m.rod('jib', (0.5, 0, 0.1), (0.78, 0, 0.08), 0.018, look='steel')
    else:
        m.truss('jib', (-0.02, 0, 0), (L, 0, 0), 0.21, 0.1, 0.16, 0.1, look, 4, 0.031)
    for y in (-0.03, 0.03):
        m.turn('jib', [(0.102, -0.022), (0.112, -0.017), (0.085, 0), (0.112, 0.017), (0.102, 0.022)], 'dark', (L + 0.03, y, 0.0), Y, 26)
        m.turn('jib', [(0.03, -0.02), (0.03, 0.02)], look, (L + 0.03, y * 2.1, 0), Y, 14)
    ang = lambda d: math.radians(-(tilt + d))
    tip = lambda d: ((L + 0.03) * math.cos(ang(d)), P + (L + 0.03) * math.sin(ang(d)))
    x0, z0 = tip(0)
    a0 = Vector((W[0], 0, W[2] + 0.075))
    b0 = Vector((x0 - 0.05, 0, z0 + 0.075))
    m.bone('line', 'top', a0)
    m.chain('line', [(0, 0, 0), b0 - a0], 0.052, 0.0125, 'iron')
    m.bone('hang', 'top', (x0 + 0.085, 0, z0 - 0.02))
    drop = 0.27 if not jaws else 0.16
    m.chain('hang', [(0, 0, 0.03), (0, 0, -drop)], 0.056, 0.0135, 'iron')
    m.bone('mag', 'hang', (0, 0, -drop))
    if claw:
        m.turn('mag', [(0.03, 0.02), (0.07, 0.0), (0.085, -0.03), (0.07, -0.075), (0.04, -0.085)], 'iron', (0, 0, 0), Z, 20)
        m.turn('mag', [(0.025, -0.08), (0.03, -0.11), (0.03, -0.2), (0.0, -0.22)], 'copper', (0, 0, 0), Z, 14)
        for i in range(4):
            a = i / 4 + 0.125
            m.bone(f'c{i}', 'mag', (0.06 * cos(a), 0.06 * sin(a), -0.05), (0, 0, a * 360))
            m._sweep(f'c{i}', [Vector(p) for p in ((0, 0, 0), (0.09, 0, -0.02), (0.155, 0, -0.09), (0.17, 0, -0.19), (0.13, 0, -0.28), (0.06, 0, -0.34))], lambda k: 0.026 - 0.017 * k, 'steel', 9)
            m.turn(f'c{i}', [(0.03, -0.025), (0.03, 0.025)], 'dark', (0.0, 0, 0), Y, 12)
            m.rod(f'c{i}', (-0.03, 0, -0.1), (0.13, 0, -0.07), 0.011, look='copper', seg=8)
    elif jaws:
        m.box('mag', (0, 0, -0.03), (0.17, 0.46, 0.08), 'iron')
        m.rod('mag', (0, -0.3, -0.03), (0, 0.3, -0.03), 0.026, look='brass')
        m.rivets('mag', [(0.086, y, -0.03) for y in (-0.16, 0.0, 0.16)], 0.015, 'steel', X)
        for s in (1, -1):
            m.bone(f'j{s}', 'mag', (0, s * 0.19, -0.06))
            m.box(f'j{s}', (0, 0.02 * s, -0.15), (0.32, 0.075, 0.28), 'plate')
            m.box(f'j{s}', (0, 0.065 * s, -0.12), (0.34, 0.03, 0.06), look)
            for x in (-0.11, 0.0, 0.11):
                for h in (-0.08, -0.2):
                    m.turn(f'j{s}', [(0.036, 0), (0, 0.075)], 'steel', (x, -s * 0.015, h), (0, -s, 0), 4, edge=0.004)
                m.rivets(f'j{s}', [(x, s * 0.08, -0.12)], 0.014, 'steel', (0, s, 0))
    else:
        horseshoe(m, 'mag')
        # Sparks between the poles while it pulls
        c, s = math.cos(math.radians(8)), math.sin(math.radians(8))
        for i, name in enumerate(('z0', 'z1')):
            m.bone(name, 'mag')
            for k in (0, 1):
                x, h = 0.165, -0.5 + 0.05 * k
                m.bolt_of(name, (-x * c, -x * s, h), (x * c, x * s, h - 0.02 * i), 0.012, 0.03, 6, seed=i * 5 + k)
            for e in (1, -1):
                m.bolt_of(name, (e * x * c, e * x * s, -0.5), (e * (x + 0.05 - 0.07 * i) * c, e * (x + 0.05 - 0.07 * i) * s, -0.66), 0.01, 0.025, 4, seed=i + 9 * e)
    m.muzzle('mag', (0, 0, -0.45), 'spark' if v == 'magnet' else '', 0.36)

    def pose(t):
        # The jib dips to grab, then heaves back
        on = t is not None
        d = keys(t, (0, 12), (0.12, 14), (0.5, -7), (0.8, 2), (1.1, 0)) if on else 0
        m.pose('jib', (0, d, 0))
        x, h = tip(d)
        m.pose('hang', (0, keys(t, (0, -24), (0.12, -18), (0.32, 20), (0.6, -9), (1.1, 0)) if on else 0, 0), (x - x0, 0, h - z0))
        b = Vector((x - 0.05, 0, h + 0.075))
        g = lambda q: math.degrees(math.atan2((q - a0).z, (q - a0).x))
        m.pose('line', (0, g(b0) - g(b), 0), scale=(b - a0).length / (b0 - a0).length)
        if claw:
            for i in range(4):
                m.pose(f'c{i}', (0, keys(t, (0, -32), (0.12, -22), (0.28, 14), (0.75, 14), (1.1, 0)) if on else 0, 0))
        elif jaws:
            for s in (1, -1):
                m.pose(f'j{s}', loc=(0, s * (keys(t, (0, 0.07), (0.12, 0.02), (0.28, -0.1), (0.55, -0.1), (1.1, 0)) if on else 0), 0))
        else:
            m.show('z0', on and (t < 0.05 or 0.2 < t < 0.4))
            m.show('z1', on and 0.05 < t < 0.2)
    m.pose_fn = pose
    return m


def lodestone():
    m = Model(1.6, 1.2, dirs=16, fire=(0, 0.12, 0.3), end=0.7, seed=9)
    m.portrait = ('fire', 0.12)
    z = m.turntable(0.44, m.platform(cut=0.24), rim='copper', feet=10)
    m.box('top', (-0.02, 0, z + 0.05), (0.84, 0.6, 0.09), 'dark')
    # Engine house with a chimney
    B = z + 0.09
    m.box('top', (-0.27, 0, B + 0.16), (0.34, 0.5, 0.32), 'iron', edge=0.016)
    m.box('top', (-0.27, 0, B + 0.335), (0.4, 0.56, 0.04), 'dark')
    for y in (-0.21, 0.21):
        m.box('top', (-0.27, y, B + 0.16), (0.36, 0.05, 0.33), 'dark')
        m.rivets('top', [(-0.088, y, B + h) for h in (0.05, 0.16, 0.27)], 0.014, 'steel', X)
    m.turn('top', [(0.07, 0), (0.06, 0.03), (0.055, 0.26), (0.075, 0.28), (0.075, 0.33), (0.055, 0.33), (0.05, 0.28)], 'iron', (-0.34, 0.14, B + 0.35), Z, 22)
    m.hoop('top', (-0.34, 0.14, B + 0.42), Z, 0.06, 0.03, 0.01, 'copper', 22)
    m.gauge('top', (-0.27, -0.252, B + 0.2), 0.06, (0, -1, 0))
    m.gauge('top', (-0.442, 0.0, B + 0.2), 0.06, (-1, 0, 0))
    for i in range(4):
        m.box('top', (-0.446, 0.1 + i * 0.03, B + 0.16), (0.01, 0.015, 0.14), '#b48be6', glow=0.9, edge=0)
    m.pipe('top', [(-0.2, -0.2, B + 0.35), (-0.2, -0.2, B + 0.46), (-0.38, -0.2, B + 0.46), (-0.38, -0.2, B + 0.35)], 0.022, 'copper', 0.05)
    # Red yoke with copper windings, open toward the target
    H = B + 0.25
    for s in (1, -1):
        path = [Vector(p) for p in ((-0.12, s * 0.2, H), (0.04, s * 0.33, H + 0.02), (0.36, s * 0.33, H + 0.06), (0.52, s * 0.21, H + 0.08))]
        for a, b in zip(path, path[1:]):
            m.beam('top', a, b + (b - a).normalized() * 0.03, 0.13, 0.13, 'red', edge=0.014)
        m.box('top', (0.53, s * 0.17, H + 0.08), (0.12, 0.1, 0.15), 'steel', (0, 0, -s * 38), edge=0.014)
        for i in range(7):
            m.rim('top', [(p * 0.105, q * 0.105) for p, q in ((-1, -0.7), (-0.7, -1), (0.7, -1), (1, -0.7), (1, 0.7), (0.7, 1), (-0.7, 1), (-1, 0.7))], [(p * 0.07, q * 0.07) for p, q in ((-1, -0.7), (-0.7, -1), (0.7, -1), (1, -0.7), (1, 0.7), (0.7, 1), (-0.7, 1), (-1, 0.7))], 0.026, 'copper', (0.07 + i * 0.041, s * 0.33, H + 0.025 + i * 0.005), (90, 0, 90), edge=0.009)
        m.beam('top', (0.1, s * 0.33, B), (0.1, s * 0.33, H - 0.04), 0.07, 0.06, 'dark', X)
        m.tube('top', [(-0.1, s * 0.14, B + 0.33), (0.0, s * 0.16, B + 0.42), (0.1, s * 0.28, B + 0.42), (0.13, s * 0.33, H + 0.1)], 0.013, 'rope', 0.06, 8)
    m.turn('top', [(0.12, 0), (0.14, 0.02), (0.1, 0.05), (0.09, 0.09)], 'brass', (0.36, 0, B), Z, 24)
    m.bone('mag', 'top', (0.36, 0, B + 0.34))
    m.crystal('mag', (0, 0, 0), 0.13, 0.46, 'violet', 6, low=0.42)
    for a, r, h in ((0.1, 0.075, 0.26), (0.42, 0.065, 0.22), (0.76, 0.07, 0.28)):
        m.crystal('mag', (0.09 * cos(a), 0.09 * sin(a), -0.03), r, h, 'violet', 5, (-26 * sin(a), 26 * cos(a), 0))
    m.bone('hot', 'mag')
    m.crystal('hot', (0, 0, 0), 0.145, 0.5, '#ecdcff', 6, low=0.42, glow=1.1)
    tips = {1: (0.5, 0.12, H + 0.08), -1: (0.5, -0.12, H + 0.08)}
    for i in (0, 1):
        m.bone(f'z{i}', 'top')
        for s in (1, -1):
            for k in (0, 1):
                m.bolt_of(f'z{i}', tips[s], (0.38, s * 0.03, B + 0.26 + 0.14 * k), 0.012, 0.035, 5, '#f3e8ff', '#9a63dd', seed=i * 9 + k * 3 + s)
        m.bolt_of(f'z{i}', (0.42, 0, B + 0.3), (0.72, 0.06 - 0.12 * i, B + 0.36), 0.014, 0.04, 6, '#f3e8ff', '#9a63dd', seed=40 + i)
    m.muzzle('mag', (0.16, 0, 0.02), 'violet', 0.46)

    def pose(t):
        k = fall(t, 0.9)
        on = t is not None
        m.pose('mag', (0, 0, 60 * k), (0, 0, 0.05 * k), 1 + 0.12 * k)
        m.show('hot', on and t < 0.2)
        m.show('z0', on and t < 0.05)
        m.show('z1', on and 0.05 < t < 0.2)
    m.pose_fn = pose
    return m


# --- bells ---------------------------------------------------------------------------

RING = (0, 0.1, 0.2, 0.3, 0.42, 0.56, 0.72, 0.92)


def bell_shape(m, bone, r, look='verdigris', clapper=True):
    """A bell hanging from the bone, r wide at the lip."""
    m.turn(bone, [(r * 0.86, -r * 1.66), (r * 0.98, -r * 1.68), (r * 1.02, -r * 1.6), (r * 0.97, -r * 1.48), (r * 0.8, -r * 1.24), (r * 0.7, -r * 0.95), (r * 0.65, -r * 0.6), (r * 0.6, -r * 0.4), (r * 0.44, -r * 0.24), (r * 0.16, -r * 0.18)], look, n=34, grain=0)
    for h, w in ((-1.42, 0.955), (-0.98, 0.72), (-0.5, 0.645)):
        m.hoop(bone, (0, 0, r * h), Z, r * w, r * 0.05, r * 0.035, look, 34)
    m.ring(bone, (0, 0, -r * 0.08), r * 0.15, r * 0.055, 'dark', (1, 1, 0), 14)
    if clapper:
        m.turn(bone, [(r * 0.1, -r * 1.6), (r * 0.16, -r * 1.75), (r * 0.12, -r * 1.9), (0, -r * 1.95)], 'dark', (0, 0, 0), Z, 14)
        m.turn(bone, [(r * 0.82, -r * 1.655), (0, -r * 1.55)], INK, (0, 0, 0), Z, 24, edge=0)


def swing(t, A, period=0.5, o=0.0, T=1.15):
    return 0 if t is None or t >= T else A * math.cos(math.tau * (t / period + o)) * (1 - t / T) ** 1.3


def belfry(m, z, s, H, look='timber', cap='iron', t=0.11, front=True):
    """Open timber tower: four posts with iron joints, propped and braced; no rail on the +X side unless `front`."""
    f = m.w / 2 - 0.06
    planks(m, 'base', f - 0.05, z + 0.07, 7, look, 0.03)
    for a in (-1, 1):
        m.beam('base', (-f, a * (f - 0.05), z + 0.04), (f, a * (f - 0.05), z + 0.04), 0.1, 0.09, look)
        m.beam('base', (a * (f - 0.05), -f, z + 0.04), (a * (f - 0.05), f, z + 0.04), 0.1, 0.09, look)
        for b in (-1, 1):
            m.box('base', (a * (f - 0.055), b * (f - 0.055), z + 0.05), (0.17, 0.17, 0.115), cap)
            m.rivets('base', [(a * (f - 0.055) + 0.086, b * (f - 0.055) + d, z + 0.05) for d in (-0.05, 0.05)], 0.015, 'steel', X)
            m.rivets('base', [(a * (f - 0.055) + d, b * (f - 0.055) - 0.086, z + 0.05) for d in (-0.05, 0.05)], 0.015, 'steel', (0, -1, 0))
            m.beam('base', (a * s, b * s, z + 0.08), (a * s, b * s, H), t, t, look, X)
            for h in (z + 0.13, z + 0.36, H):
                k = 1.38 if h == H else 1.18
                m.box('base', (a * s, b * s, h), (t * k, t * k, 0.11 if h == H else 0.075), cap)
                m.rivets('base', [(a * s + t * k / 2, b * s, h), (a * s, b * s - t * k / 2, h)], 0.016, 'steel', [X, (0, -1, 0)])
            # Props down to the corners
            m.beam('base', (a * (f - 0.07), b * (f - 0.07), z + 0.1), (a * s, b * s, z + 0.36), 0.068, 0.068, look, Z)
    for a in (-1, 1):
        for p, q in (((-s, a * s), (s, a * s)), ((a * s, -s), (a * s, s))):
            if front or min(p[0], q[0]) < 0:
                m.beam('base', (*p, z + 0.36), (*q, z + 0.36), 0.072, 0.075, look)
            m.beam('base', (*p, H), (*q, H), 0.095, 0.095, look)
            d = (Vector(q) - Vector(p)).to_3d() / (2 * s)
            for o, e in ((Vector((*p, 0)), d), (Vector((*q, 0)), -d)):  # knee braces
                m.beam('base', o + Vector((0, 0, H - 0.17)), o + e * 0.16 + Vector((0, 0, H - 0.02)), 0.05, 0.05, look, (d.y, d.x, 0))
        for p, q in (((-s, a * s), (s, a * s)), ((a * s, -s), (a * s, s))):  # crossed laths below the rail
            if not front and min(p[0], q[0]) > 0:
                continue
            out = (0, a, 0) if p[1] == q[1] else (a, 0, 0)
            m.beam('base', (*p, z + 0.12), (*q, z + 0.35), 0.046, 0.026, look, out)
            m.beam('base', (p[0] * 0.98, p[1] * 0.98, z + 0.35), (q[0] * 0.98, q[1] * 0.98, z + 0.12), 0.046, 0.026, look, out)


def bell(v):
    if v == 'war_drum':
        return war_drum()
    if v == 'chime_of_haste':
        return chime()
    many = v == 'carillon'
    m = Model(1, 1, dirs=1, fire=RING, end=1.15, seed=seed(v))
    m.ground([(0.46, -0.46), (0.46, 0.46), (-0.46, 0.46), (-0.46, -0.46)])
    s, H = 0.285, 0.99 if not many else 0.92
    belfry(m, 0.0, s, H, front=many)
    if many:
        # Copper roof with a gable over two rows of bells
        T = H + 0.05
        e = s + 0.11
        for a in (-1, 1):
            m.panel('base', [(e, a * e, T), (-e, a * e, T), (-e, 0, T + 0.27), (e, 0, T + 0.27)][::a], 0.03, 'verdigris', edge=0.01)
            for i in range(6):
                x = -e + 0.02 + (2 * e - 0.04) * i / 5
                m.beam('base', (x, a * e, T + 0.008), (x, 0, T + 0.278), 0.02, 0.018, 'verdigris', (0, a, 1), edge=0.005)
            m.panel('base', [(a * (e - 0.05), -a * (e - 0.06), T - 0.01), (a * (e - 0.05), a * (e - 0.06), T - 0.01), (a * (e - 0.05), 0, T + 0.22)], 0.03, 'oak')
            m.turn('base', [(0.03, 0), (0.035, 0.02), (0.015, 0.035), (0.028, 0.055), (0.028, 0.075), (0, 0.13)], 'brass', (a * (e - 0.02), 0, T + 0.275), Z, 14)
        m.beam('base', (-e, 0, T + 0.28), (e, 0, T + 0.28), 0.035, 0.03, 'brass')
        spots = [(0.1, 0.1, 0.15, H - 0.13, 'brass')]
        m.beam('base', (0.1, -s, H - 0.04), (0.1, s, H - 0.04), 0.06, 0.06, 'timber')
        m.rod('base', (0.1, 0.1, H - 0.04), (0.1, 0.1, H - 0.13), 0.012, look='dark', seg=8)
        for i, (x, y, r) in enumerate(((0.27, -0.13, 0.082), (0.27, 0.13, 0.066), (0.13, -0.27, 0.07), (-0.13, -0.27, 0.088))):
            m.rod('base', (x, y, H - 0.02), (x, y, H - 0.13), 0.009, look='dark', seg=8)
            spots.append((x, y, r, H - 0.13, 'verdigris' if i % 2 else 'copper'))
        m.beam('base', (-s, 0, H), (s, 0, H), 0.07, 0.07, 'timber')
        m.gear('base', (0.345, 0.0, 0.36), 0.12, 'brass', X, 16, 0.03)
        m.gear('base', (0.35, 0.17, 0.4), 0.075, 'copper', X, 11, 0.03)
    else:
        for y in (-0.045, 0.045):
            m.box('base', (s, y, H - 0.006), (0.094, 0.024, 0.105), 'iron')
        # Gear and chain that pull the bell
        m.gear('base', (-0.17, -0.17, H - 0.06), 0.105, 'brass', (1, -1, 0), 14, 0.03)
        m.rod('base', (-0.26, -0.08, H - 0.06), (-0.12, -0.22, H - 0.06), 0.014, look='dark')
        m.chain('base', [(-0.245, -0.245, H - 0.06), (-0.245, -0.245, H - 0.42)], 0.04, 0.009, 'dark')
        spots = [(s, 0.0, 0.205, H - 0.055, 'patina')]
    m.bone('yoke', 'top', rot=(0, 0, 0))
    for i, (x, y, r, h, look) in enumerate(spots):
        m.bone(f'b{i}', 'yoke', (x, y, h))
        bell_shape(m, f'b{i}', r, look)
        if not many:
            m.chain(f'b{i}', [(0, 0, -r * 1.95), (0, 0, -r * 1.95 - 0.13)], 0.034, 0.008, 'steel')
            m.ring(f'b{i}', (0, 0, -r * 1.95 - 0.16), 0.02, 0.007, 'steel', (1, 1, 0), 12)

    def pose(t):
        for i in range(len(spots)):
            a = swing(t, 25 if i == 0 else 30, 0.42 + 0.05 * i, i * 0.4)
            m.pose(f'b{i}', (a * 0.7, a * 0.7, 0))  # swings across the view
    m.pose_fn = pose
    return m


def war_drum():
    m = Model(1, 1, dirs=1, fire=RING, end=1.15, seed=44)
    z = m.platform()
    # Trestle
    for i in range(4):
        a = i / 4 + 0.125
        c, s = cos(a), sin(a)
        m.beam('base', (0.37 * c, 0.37 * s, z), (0.24 * c, 0.24 * s, z + 0.2), 0.075, 0.075, 'timber', Z)
        m.box('base', (0.37 * c, 0.37 * s, z + 0.03), (0.11, 0.11, 0.06), 'iron', (0, 0, i * 90 + 45))
    m.turn('base', [(0.29, z + 0.13), (0.31, z + 0.14), (0.31, z + 0.19), (0.27, z + 0.2)], 'oak', n=30, grain=0)
    m.hoop('base', (0, 0, z + 0.165), Z, 0.31, 0.035, 0.012, 'iron', 30)
    B = z + 0.17
    m.bone('drum', 'top', (0, 0, B))
    n = 18
    for i in range(n):  # staves
        a, b = (i - 0.49) / n, (i + 0.49) / n
        prof = ((0.25, 0.0), (0.33, 0.1), (0.345, 0.22), (0.325, 0.34))
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            m.panel('drum', [(r0 * cos(a), r0 * sin(a), h0), (r0 * cos(b), r0 * sin(b), h0), (r1 * cos(b), r1 * sin(b), h1), (r1 * cos(a), r1 * sin(a), h1)], 0.03, 'red' if i % 2 else 'timber', edge=0.004, grain=2, pid=[0.1 + 0.8 * (i % 2), 0.05 * i, 0.4])
    m.hoop('drum', (0, 0, 0.02), Z, 0.262, 0.035, 0.014, 'iron', 36)
    m.hoop('drum', (0, 0, 0.34), Z, 0.325, 0.05, 0.022, 'brass', 40)
    m.rivets('drum', [(0.347 * cos(i / 20), 0.347 * sin(i / 20), 0.34) for i in range(20)], 0.012, 'brass', [(cos(i / 20), sin(i / 20), 0) for i in range(20)])
    m.turn('drum', [(0.335, 0.35), (0.33, 0.372), (0.0, 0.378)], 'skin', n=40)
    m.ring('drum', (0, 0, 0.379), 0.2, 0.007, 'cloth', n=34)
    m.patch('drum', 0.0, 0.0, 0.376, 0.085, 'cloth', 0.005)
    for i in range(12):
        a, b, c = i / 12, (i + 0.5) / 12, (i + 1) / 12
        for p, q in ((a, b), (c, b)):
            m.rod('drum', (0.352 * cos(p), 0.352 * sin(p), 0.32), (0.3 * cos(b), 0.3 * sin(b), 0.05), 0.008, look='rope', seg=6)
    # Two clockwork arms with mallets
    for s, (x, y) in ((1, (-0.33, 0.31)), (-1, (-0.35, -0.27))):
        m.turn('base', [(0.07, 0), (0.07, 0.03), (0.045, 0.05)], 'iron', (x, y, z), Z, 16)
        m.rod('base', (x, y, z), (x, y, z + 0.76), 0.034, look='iron')
        m.gear('base', (x + 0.055, y - 0.055, z + 0.62), 0.09, 'brass', (1, -1, 0), 14, 0.026)
        m.box('base', (x, y, z + 0.79), (0.09, 0.09, 0.1), 'brass', (0, 0, 45))
        a = math.degrees(math.atan2(-y, -x))
        m.bone(f'arm{s}', 'top', (x, y, z + 0.81), (0, 0, a + (6 if s > 0 else -6)))
        m.rod(f'arm{s}', (-0.08, 0, 0), (0.33, 0, 0), 0.017, look='timber', seg=10)
        m.ball(f'arm{s}', (-0.09, 0, 0), 0.036, 'iron', seg=(12, 8))
        m.turn(f'arm{s}', [(0.05, -0.085), (0.07, -0.06), (0.074, 0), (0.07, 0.06), (0.05, 0.085)], 'sack', (0.34, 0, 0), Z, 18)
        for h in (-0.045, 0.045):
            m.hoop(f'arm{s}', (0.34, 0, h), Z, 0.0715, 0.016, 0.006, 'cloth', 18)

    def pose(t):
        hit = lambda o: 0 if t is None else abs(math.cos(math.pi * (t / 0.3 + o))) ** 0.7 * (1 if t < 0.8 else 0)
        for s, o in ((1, 0.0), (-1, 0.5)):
            m.pose(f'arm{s}', (0, -34 + 52 * hit(o), 0))
        k = max(hit(0.0), hit(0.5)) if t is not None else 0
        m.pose('drum', scale=(1 + 0.03 * k, 1 + 0.03 * k, 1 - 0.05 * k))
    m.pose_fn = pose
    return m


def chime():
    m = Model(1, 1, dirs=1, fire=RING, end=1.15, seed=45)
    z = m.platform()
    m.turn('base', [(0.27, z), (0.27, z + 0.03), (0.23, z + 0.045), (0.12, z + 0.07), (0.07, z + 0.14), (0.05, z + 0.2), (0.04, z + 0.9)], 'iron', n=28)
    m.rivets('base', [(0.245 * cos(i / 12), 0.245 * sin(i / 12), z + 0.04) for i in range(12)], 0.0125, 'steel')
    for h in (0.24, 0.5, 0.76):
        m.turn('base', [(0.045, -0.02), (0.06, -0.01), (0.06, 0.01), (0.045, 0.02)], 'brass', (0, 0, z + h), Z, 20)
    T = z + 0.88
    m.hoop('base', (0, 0, T), Z, 0.33, 0.045, 0.022, 'brass', 44)
    m.rivets('base', [(0.352 * cos(i / 16), 0.352 * sin(i / 16), T) for i in range(16)], 0.012, 'brass', [(cos(i / 16), sin(i / 16), 0) for i in range(16)])
    for i in range(8):
        c, s = cos((i + 0.5) / 8), sin((i + 0.5) / 8)
        m._sweep('base', [Vector((r * c, r * s, T + h)) for r, h in ((0.335, 0.0), (0.29, 0.075), (0.18, 0.13), (0.04, 0.15))], 0.0125, 'dark', 8)
    m.turn('base', [(0.05, 0.13), (0.06, 0.15), (0.06, 0.17), (0.03, 0.19), (0.045, 0.22), (0.03, 0.25), (0, 0.32)], 'brass', (0, 0, T), Z, 18)
    n = 10
    for i in range(n):
        a = i / n
        L = 0.3 + 0.27 * (i / (n - 1))
        m.bone(f't{i}', 'top', (0.33 * cos(a), 0.33 * sin(a), T - 0.03), (0, 0, a * 360))
        m.rod(f't{i}', (0, 0, 0.01), (0, 0, -0.07), 0.005, look='rope', seg=6)
        m.turn(f't{i}', [(0.02, -0.065), (0.04, -0.07), (0.04, -0.07 - L), (0.028, -0.07 - L), (0.028, -0.07 - L + 0.03)], ('brass', 'verdigris', 'copper')[i % 3], (0, 0, 0), Z, 16)
        m.hoop(f't{i}', (0, 0, -0.105), Z, 0.04, 0.02, 0.005, 'dark', 16)
    m.bone('ram', 'top', (0, 0, T - 0.36))  # striker ring
    m.ring('ram', (0, 0, 0), 0.2, 0.022, 'timber', n=30)
    for i in range(4):
        m.rod('ram', (0.03 * cos(i / 4), 0.03 * sin(i / 4), 0), (0.2 * cos(i / 4), 0.2 * sin(i / 4), 0), 0.012, look='iron', seg=8)

    def pose(t):
        for i in range(n):
            m.pose(f't{i}', (0, -abs(swing(t, 24, 0.4, i / n)) if t is not None else 0, 0))
        m.pose('ram', (0, 0, 0 if t is None else 90 * t), (0, 0, 0), 1 if t is None else 1 + 0.25 * abs(swing(t, 1, 0.4)))
    m.pose_fn = pose
    return m


# --- catapults -------------------------------------------------------------------------

GOO, GOO2 = '#a3b023', '#dbe562'


def rot(m, bone, at, r, gold=False, n=5):
    """Spoiled fruit in a heap, or one basket of fool's gold."""
    x, y, z = at
    looks = ('#5f3a5c', '#8f4a26', '#6f7a2a', '#8a2f2a', '#a8842e')
    for i, (a, b, c, q) in enumerate(((0, 0, 0.05, 1.05), (0.85, 0.45, -0.1, 0.8), (-0.75, 0.6, -0.05, 0.85), (0.2, -0.95, -0.05, 0.85), (0.1, 0.1, 0.9, 0.75))[:n]):
        p = (x + a * r, y + b * r, z + c * r)
        if gold and i in (1, 4):
            m.ball(bone, p, r * q, 'gold', seg=(14, 9))
        else:
            m.ball(bone, p, r * q, looks[(i + int(gold)) % 5], seg=(14, 9), rough=0.45)
            m.rod(bone, (p[0], p[1], p[2] + r * q * 0.9), (p[0] + 0.01, p[1], p[2] + r * q * 1.35), r * 0.12, look='oak', seg=6)


def crate(m, x, y, z, look='timber', r=0.11):
    """Open box of boards for the fruit."""
    for i in range(4):
        c, s = cos(i / 4 + 0.125), sin(i / 4 + 0.125)
        for h in (0.035, 0.095):
            m.box('base', (x + r * c, y + r * s, z + h), (0.016, r * 1.95, 0.05), look, (0, 0, i * 90 + 45), edge=0.005)
        c, s = cos(i / 4), sin(i / 4)
        m.box('base', (x + r * 1.33 * c, y + r * 1.33 * s, z + 0.065), (0.03, 0.03, 0.13), 'oak', (0, 0, i * 90 + 45), edge=0.005)


def ladle(m, bone, at, r, look='iron', gold=False, tilt=0.0):
    """Iron bowl on the end of the arm, full of bubbling rot; opens along +Z of a bone turned by `tilt`."""
    b = m.bone('bowl', bone, at, (0, tilt, 0))
    m.turn(b, [(r * 0.45, -r * 0.82), (r * 0.8, -r * 0.6), (r * 0.98, -r * 0.2), (r * 1.0, r * 0.02), (r * 1.1, r * 0.03), (r * 1.1, r * 0.17), (r * 0.94, r * 0.18), (r * 0.9, -r * 0.1)], look, n=32)
    m.bone('load', b)
    if gold:
        m.turn('load', [(r * 0.93, -r * 0.02), (0, r * 0.12)], 'gold', n=22, edge=0)
        rot(m, 'load', (0, 0, r * 0.2), r * 0.38, True)
        for i in range(10):
            a, q = m.rnd.random(), m.rnd.uniform(0.35, 0.8) * r
            m.turn('load', [(r * 0.16, -0.004), (r * 0.16, 0.004)], 'gold', (q * cos(a), q * sin(a), r * 0.16), (m.rnd.uniform(-0.6, 0.6), m.rnd.uniform(-0.6, 0.6), 1), 12, edge=0.002)
    else:
        m.turn('load', [(r * 0.93, -r * 0.02), (0, r * 0.0)], GOO, n=26, rough=0.25, edge=0)
        for x, y, q, i in ((0.3, 0.35, 0.12, 0), (-0.4, 0.1, 0.15, 1), (0.05, -0.4, 0.16, 0), (0.5, -0.15, 0.09, 1), (-0.15, 0.55, 0.1, 0), (-0.5, -0.4, 0.08, 0), (0.05, 0.05, 0.09, 1)):
            m.ball('load', (x * r, y * r, r * -0.01), q * r * 1.2, GOO2 if i == 0 else '#c3cf3c', seg=(12, 8), rough=0.2)
        for i in range(5):
            a, q = m.rnd.random(), m.rnd.uniform(0.2, 0.7) * r
            m.ball('load', (q * cos(a), q * sin(a), r * 0.05), r * 0.07, '#eef29a', seg=(8, 5), glow=0.8)
        for x, y, h, q in ((0.1, 0.0, 0.5, 0.1), (-0.3, 0.25, 0.42, 0.075), (0.35, -0.2, 0.75, 0.065)):  # drops it spits
            m.ball('load', (x * r, y * r, h * r), q * r, '#e3ee7c', seg=(9, 6), glow=0.7)
    return b


def catapult(v):
    if v == 'plague_trebuchet':
        return trebuchet()
    small, gold = v == 'carrion_sling', v == 'gilded_rot'
    m = Model(1.4, 1.4, dirs=16, fire=(0, 0.45, 0.95) if small else (0, 0.1, 0.45, 0.95), end=1.45, seed=seed(v))
    z = m.platform(cut=0.25)
    look, iron = ('oak', 'gold') if gold else ('timber', 'iron')
    k = 0.86 if small else 1.0
    Y0 = 0.27 * k
    F = z + (0.15 if not small else 0.07)  # height of the frame
    for s in (1, -1):
        y = s * Y0
        m.beam('top', (-0.58 * k, y, F), (0.56 * k, y, F), 0.115 * k, 0.13 * k, look)
        for x in (-0.57 * k, 0.55 * k):
            m.box('top', (x, y, F), (0.075, 0.13 * k, 0.145 * k), iron)
            m.rivets('top', [(x, y + s * 0.065 * k, F)], 0.02, 'steel', (0, s, 0))
        if not small:
            for x in (-0.38, 0.38):
                m.wheel('top', (x, s * (Y0 + 0.105), z + 0.125), 0.125, 0.06, solid=True, tyre=iron)
        # Uprights with iron caps, struts before and behind
        m.beam('top', (0.1 * k, y, F), (0.1 * k, y, F + 0.56 * k), 0.11 * k, 0.11 * k, look, X)
        m.box('top', (0.1 * k, y, F + 0.55 * k), (0.132 * k, 0.132 * k, 0.13 * k), iron)
        m.rivets('top', [(0.1 * k + 0.066 * k, y, F + 0.55 * k), (0.1 * k, y + s * 0.066 * k, F + 0.55 * k)], 0.02, 'steel', [X, (0, s, 0)])
        m.box('top', (0.1 * k, y, F + 0.63 * k), (0.105 * k, 0.105 * k, 0.06 * k), look)
        m.beam('top', (0.5 * k, y, F + 0.04), (0.13 * k, y, F + 0.47 * k), 0.085 * k, 0.08 * k, look, Y)
        m.beam('top', (-0.3 * k, y, F + 0.04), (0.07 * k, y, F + 0.38 * k), 0.08 * k, 0.075 * k, look, Y)
        m.rivets('top', [(0.17 * k, y + s * 0.043, F + 0.42 * k), (0.46 * k, y + s * 0.043, F + 0.1), (-0.25 * k, y + s * 0.041, F + 0.09)], 0.016, iron, (0, s, 0))
        # Winding heads of the rope spring
        m.turn('top', [(0.075 * k, 0), (0.075 * k, 0.05), (0.05 * k, 0.06), (0.03 * k, 0.09), (0, 0.095)], iron, (-0.02, y + s * 0.045 * k, F + 0.03), (0, s, 0), 16)
        m.rod('top', (-0.02 - 0.09 * k, y + s * 0.125 * k, F + 0.03), (-0.02 + 0.09 * k, y + s * 0.125 * k, F + 0.03), 0.011, look='iron', seg=8)
    for x in (-0.55 * k, 0.53 * k):
        m.beam('top', (x, -Y0, F), (x, Y0, F), 0.105 * k, 0.11 * k, look)
    m.beam('top', (0.1 * k, -Y0, F + 0.55 * k), (0.1 * k, Y0, F + 0.55 * k), 0.09 * k, 0.09 * k, look)
    m.coil('top', (0.1 * k, -0.11 * k, F + 0.55 * k), (0.1 * k, 0.11 * k, F + 0.55 * k), 0.066 * k, 0.017)
    m.coil('top', (-0.02, -Y0 * 0.72, F + 0.03), (-0.02, Y0 * 0.72, F + 0.03), 0.055 * k, 0.017)
    for y in (-0.13 * k, 0.13 * k):
        m.rope('top', [(0.08 * k, y, F + 0.5 * k), (0.0, y, F + 0.09)], 0.011)
    # Winch at the back
    m.bone('winch', 'top', (-0.42 * k, 0, F + 0.11 * k))
    m.rod('winch', (0, -Y0 * 1.08, 0), (0, Y0 * 1.08, 0), 0.032, look='iron')
    m.gear('winch', (0, -Y0 * 0.62, 0), 0.105 * k, 'dark' if not gold else 'gold', Y, 14, 0.032)
    m.coil('winch', (0, -0.07 * k, 0), (0, 0.09 * k, 0), 0.04, 0.012)
    for s in (1, -1):
        m.box('top', (-0.42 * k, s * Y0, F + 0.09 * k), (0.08, 0.09, 0.09), look)
        m.rod('winch', (0, s * Y0 * 1.2, -0.09), (0, s * Y0 * 1.2, 0.09), 0.012, look='timber', seg=8)
        m.rod('winch', (-0.09, s * Y0 * 1.23, 0), (0.09, s * Y0 * 1.23, 0), 0.012, look='timber', seg=8)
        m.rod('winch', (0, s * Y0, 0), (0, s * Y0 * 1.26, 0), 0.022, look='iron')
    # Throwing arm
    rest = -56 if not small else -62
    m.bone('arm', 'top', (-0.02, 0, F + 0.03))
    L = 0.72 * k
    m.beam('arm', (0, 0, -0.05), (0, 0, L), 0.092 * k, 0.092 * k, look, X)
    m.hoop('arm', (0, 0, L * 0.35), Z, 0.06 * k, 0.05, 0.012, iron, 8)
    m.box('arm', (0, 0, L - 0.02), (0.112 * k, 0.112 * k, 0.1), iron)
    r = 0.19 if not small else 0.125
    a = math.radians(rest)
    at = (0.0 + 0.03, 0, L + r * 0.95)
    if small:
        # Leather pouch between two prongs
        for s in (1, -1):
            m._sweep('arm', [Vector((0, s * 0.03, L)), Vector((0, s * 0.11, L + 0.05)), Vector((0, s * 0.12, L + 0.2))], 0.017, 'iron', 8)
            m.rope('arm', [(0, s * 0.12, L + 0.19), (0.03, s * 0.09, L + 0.11)], 0.008)
        b = m.bone('bowl', 'arm', (0.03, 0, L + 0.12), (0, -rest, 0))
        m.turn(b, [(0.03, -0.09), (0.085, -0.06), (0.11, 0.0), (0.105, 0.012), (0.08, -0.02)], 'leather', n=20)
        m.bone('load', b)
        rot(m, 'load', (0, 0, 0.0), 0.062)
    else:
        ladle(m, 'arm', at, r, iron if not gold else 'gold', gold, -rest)
    # Rope from the winch to the arm while it is cocked
    m.bone('stay', 'top')
    e = Vector((-0.02 + (L - 0.04) * math.sin(a), 0.0, F + 0.03 + (L - 0.04) * math.cos(a)))
    m.rope('stay', [(-0.42 * k, 0.0, F + 0.14 * k), e], 0.011)
    # Spoiled fruit waiting in a crate
    if small:
        for x, y in ((0.5, -0.42), (0.42, -0.52)):
            rot(m, 'base', (x, y, z + 0.05), 0.045, n=4)
    else:
        crate(m, 0.45, -0.46, z, look)
        rot(m, 'base', (0.45, -0.46, z + 0.09), 0.06, gold)
    m.muzzle('top', (0.1, 0, F + 0.03 + L), '', 0)

    def pose(t):
        g = rest if t is None else keys(t, (0, 0), (0.05, 14), (0.1, 10), (0.2, 7), (0.4, 7), (1.4, rest))
        m.pose('arm', (0, g, 0))
        m.pose('winch', (0, 0 if t is None else -220 * max(0, t - 0.3), 0))
        m.show('load', t is None or t > 1.2)
        m.show('stay', t is None)
    m.pose_fn = pose
    return m


def trebuchet():
    m = Model(1.4, 1.4, dirs=16, fire=(0, 0.1, 0.45, 0.95), end=1.45, seed=71)
    z = m.platform(cut=0.25)
    H = z + 0.86
    for s in (1, -1):
        y = s * 0.23
        m.beam('top', (-0.56, y, z + 0.06), (0.56, y, z + 0.06), 0.1, 0.11, 'oak')
        for x in (-0.56, 0.56):
            m.box('top', (x, y, z + 0.06), (0.07, 0.115, 0.125), 'iron')
        for d in (1, -1):
            m.beam('top', (d * 0.42, y, z + 0.1), (d * 0.025, y * 0.85, H + 0.02), 0.08, 0.07, 'oak', Y)
            m.box('top', (d * 0.41, y, z + 0.13), (0.1, 0.095, 0.05), 'iron')
        m.beam('top', (-0.25, y * 0.97, z + 0.44), (0.25, y * 0.97, z + 0.44), 0.05, 0.06, 'oak')
        m.rivets('top', [(x, y * 0.97 + s * 0.028, z + 0.44) for x in (-0.22, 0.22)], 0.018, 'iron', (0, s, 0))
        m.box('top', (0, y * 0.86, H), (0.13, 0.09, 0.12), 'iron')
        m.bolt('top', (0, y * 0.86 + s * 0.045, H), 0.045, 'steel', (0, s, 0))
    for x in (-0.5, 0.0, 0.5):
        m.beam('top', (x, -0.23, z + 0.06), (x, 0.23, z + 0.06), 0.085, 0.09, 'oak')
    m.rod('top', (0, -0.2, H), (0, 0.2, H), 0.034, look='iron')
    m.gear('top', (-0.3, -0.29, z + 0.14), 0.1, 'brass', Y, 14, 0.03)
    m.bone('arm', 'top', (0, 0, H))
    m.beam('arm', (0, 0, -0.34), (0, 0, 0.74), 0.085, 0.075, 'timber', X)
    for h in (-0.3, -0.12, 0.1, 0.34, 0.7):
        m.hoop('arm', (0, 0, h), Z, 0.058, 0.035, 0.008, 'iron', 8)
    m.bone('weight', 'arm', (0, 0, -0.32))
    for s in (1, -1):
        m.beam('weight', (0, s * 0.1, 0.02), (0, s * 0.1, -0.1), 0.045, 0.02, 'iron', Y)
    m.box('weight', (0, 0, -0.2), (0.3, 0.25, 0.24), 'oak')
    for h in (-0.11, -0.29):
        m.box('weight', (0, 0, h), (0.32, 0.27, 0.04), 'iron')
        m.rivets('weight', [(x, -0.136, h) for x in (-0.1, 0, 0.1)], 0.015, 'steel', (0, -1, 0))
        m.rivets('weight', [(0.161, y, h) for y in (-0.08, 0.08)], 0.015, 'steel', X)
    for x, y, r in ((-0.07, -0.05, 0.07), (0.07, 0.03, 0.075), (0.0, 0.06, 0.06), (0.05, -0.07, 0.055)):
        m.ball('weight', (x, y, -0.09), r, 'rim', seg=(10, 7))
    m.bone('sling', 'arm', (0, 0, 0.73))
    for y in (-1, 1):
        m.rope('sling', [(0, y * 0.015, 0), (0, y * 0.07, -0.22)], 0.009)
    m.turn('sling', [(0.04, -0.33), (0.09, -0.3), (0.115, -0.23), (0.11, -0.215), (0.085, -0.25)], 'leather', n=20)
    m.bone('load', 'sling', (0, 0, -0.24))
    rot(m, 'load', (0, 0, 0.02), 0.075)
    # A cart of the harvest
    crate(m, 0.45, -0.46, z, 'timber', 0.13)
    rot(m, 'base', (0.45, -0.46, z + 0.1), 0.068)
    m.muzzle('top', (0.12, 0, H + 0.72), '', 0)

    def pose(t):
        rest = -126
        a = rest if t is None else keys(t, (0, 0), (0.05, 24), (0.1, 14), (0.3, 12), (0.4, 12), (1.45, rest))
        m.pose('arm', (0, a, 0))
        m.pose('weight', (0, -a, 0))
        m.pose('sling', (0, -a + (0 if t is None or t > 0.3 else 150 - 260 * t), 0))
        m.show('load', t is None or t > 1.2)
    m.pose_fn = pose
    return m

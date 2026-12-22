"""Buildings from plans that work on the road itself: rolling things, saws, executioners, toll takers and menders."""
import math

from kit import *  # noqa: F401,F403
from guns import seed
from hearth import LOOP, mount, tongue
from road import HALF, pad


def coins(m, bone, at, n, r=0.045, look='gold'):
    """A stack of coins."""
    x, y, z = at
    for i in range(n):
        m.turn(bone, [(r, 0), (r, r * 0.4)], look, (x + m.rnd.uniform(-0.006, 0.006), y + m.rnd.uniform(-0.006, 0.006), z + i * r * 0.42), Z, 14, edge=0.004)


def boulder(m, bone, loc, r, look='block'):
    m.ball(bone, loc, r, look, (m.rnd.uniform(0, 90), m.rnd.uniform(0, 90), 0), seg=(9, 7))


# --- things that roll down the road --------------------------------------------------------

def roller(v):
    return {'boulder_chute': boulder_chute, 'barrel_rack': barrel_rack, 'clockwork_ram': clockwork_ram}[v]()


def slope(m, z, x0, x1, h0, h1, y, look='timber', wood='wood', n=5):
    """Trough on trestles, high at x0 and low at x1, y to either side of the middle."""
    d = (h1 - h0) / (x1 - x0)
    for i in range(n):
        q = -y + (i + 0.5) * 2 * y / n
        m.beam('top', (x0, q, h0), (x1, q, h1), 2 * y / n - 0.006, 0.035, wood, (0, 0, 1))
    for s in (1, -1):
        m.beam('top', (x0, s * y, h0 + 0.05), (x1, s * y, h1 + 0.05), 0.05, 0.13, look, Z)
        for x in (x0 + 0.05, x1 - 0.12):
            h = h0 + (x - x0) * d
            m.beam('top', (x, s * y, z), (x, s * y, h), 0.065, 0.065, look, X)
            m.box('top', (x, s * y, z + 0.03), (0.1, 0.1, 0.06), 'iron')
        m.beam('top', (x0 + 0.06, s * y, z + 0.06), (x1 - 0.14, s * y, h0 + (x1 - 0.14 - x0) * d - 0.08), 0.035, 0.05, look, Y)
        for k in (0.15, 0.5, 0.85):
            m.bolt('top', (x0 + (x1 - x0) * k, s * (y + 0.025), h0 + (h1 - h0) * k + 0.05), 0.02, 'iron', (0, s, 0))


def boulder_chute():
    m = Model(1.5, 1.3, dirs=16, fire=(0, 0.14, 0.3, 0.55), end=1.0, seed=101)
    z = m.platform()
    x0, x1, h0, h1 = -0.6, 0.62, z + 0.72, z + 0.2
    slope(m, z, x0, x1, h0, h1, 0.2)
    d = (h1 - h0) / (x1 - x0)
    at = lambda x, r: h0 + (x - x0) * d + r + 0.03
    # Crossbeam at the back and the winch that lifts the stones
    for y in (0.2, -0.2):
        m.beam('top', (-0.55, y, h0), (-0.55, y, h0 + 0.42), 0.06, 0.06, 'timber', X)
    m.beam('top', (-0.55, -0.27, h0 + 0.42), (-0.55, 0.27, h0 + 0.42), 0.07, 0.07, 'oak')
    m.wheel('top', (-0.55, -0.27, h0 + 0.28), 0.14, 0.04, 6, 'wood', 'iron')
    m.chain('top', [(-0.55, 0, h0 + 0.4), (-0.55, 0, h0 + 0.27)], 0.05, 0.012, 'dark')
    m.bone('queue', 'top')
    for i, (x, r) in enumerate(((0.12, 0.165), (-0.2, 0.17), (-0.5, 0.155))):
        m.bone(f's{i}', 'queue', (x, 0, at(x, r)))
        boulder(m, f's{i}', (0, 0, 0), r)
        m.patch(f's{i}', 0.0, 0.02, r * 0.86, r * 0.4, 'moss', 0.02)
    # Gate at the lower end
    for s in (1, -1):
        m.beam('top', (0.34, s * 0.23, z + 0.2), (0.34, s * 0.23, z + 0.72), 0.06, 0.06, 'iron', X)
    m.beam('top', (0.34, -0.28, z + 0.72), (0.34, 0.28, z + 0.72), 0.07, 0.06, 'iron')
    m.gear('top', (0.34, -0.3, z + 0.66), 0.1, 'brass', (0, -1, 0), 12, 0.025)
    m.bone('gate', 'top', (0.34, 0, z + 0.34))
    m.box('gate', (0, 0, 0.13), (0.045, 0.4, 0.26), 'rust')
    for y in (-0.13, 0, 0.13):
        m.box('gate', (0.026, y, 0.13), (0.02, 0.035, 0.27), 'iron')
        m.turn('gate', [(0.02, 0), (0, 0.05)], 'steel', (0.03, y, 0.18), X, 6, edge=0)
    m.box('top', (0.63, 0, z + 0.14), (0.05, 0.48, 0.09), 'iron')
    for x, y, r in ((0.3, 0.5, 0.1), (0.48, 0.42, 0.075), (-0.2, -0.48, 0.09)):
        boulder(m, 'base', (x, y, z + r * 0.8), r)
    m.muzzle('top', (0.72, 0, z + 0.2), '', 0)

    def pose(t):
        g = 0 if t is None else keys(t, (0, 0.24), (0.3, 0.24), (0.55, 0.0), (1, 0))
        m.pose('gate', loc=(0, 0, g))
        k = 0 if t is None else keys(t, (0, 0), (0.14, 0.3), (0.3, 0.62), (0.31, -0.4), (0.55, -0.15), (1, 0))
        m.pose('s0', (0, k * 200, 0), (k * 0.8, 0, k * 0.8 * d), 1 if t is None or t < 0.29 else 0)
        for i in (1, 2):
            q = 0 if t is None else keys(t, (0, 0), (0.3, 0.0), (0.55, 0.0), (1, 0))
            m.pose(f's{i}', (0, q * 200, 0), (q, 0, q * d))
    m.pose_fn = pose
    return m


def keg(m, bone, loc, r=0.13, w=0.3, look='timber', band='iron', mark=True):
    """Barrel lying across, as it rolls."""
    x, y, z = loc
    m.turn(bone, [(r * 0.8, -w / 2), (r, -w * 0.18), (r, w * 0.18), (r * 0.8, w / 2)], look, loc, Y, 16)
    for q in (-0.38, -0.16, 0.16, 0.38):
        m.hoop(bone, (x, y + w * q, z), Y, r * (0.88 if abs(q) > 0.3 else 1.0), 0.03, 0.01, band, 20)
    if mark:
        for s in (1, -1):
            m.turn(bone, [(r * 0.5, 0), (r * 0.5, 0.008)], 'red', (x, y + s * w / 2, z), (0, s, 0), 14, edge=0.003)
            m.ball(bone, (x, y + s * (w / 2 + 0.008), z), (r * 0.22, 0.01, r * 0.22), 'skin', seg=(8, 6))


def barrel_rack():
    m = Model(1.4, 1.2, dirs=16, fire=(0, 0.14, 0.3, 0.55), end=1.0, seed=102)
    z = m.platform()
    x0, x1, h0, h1 = -0.55, 0.58, z + 0.52, z + 0.14
    d = (h1 - h0) / (x1 - x0)
    for y in (-0.2, 0.2):  # two rails instead of a trough, a second pair above
        for up in (0, 0.34):
            m.beam('top', (x0, y, h0 + up), (x1 - up * 0.5, y, h1 + up - up * 0.5 * d), 0.05, 0.06, 'dark')
        for x in (x0 + 0.05, 0.02, x1 - 0.2):
            m.beam('top', (x, y * 1.12, z), (x, y * 1.12, h0 + (x - x0) * d + 0.42), 0.05, 0.05, 'iron', X)
            m.box('top', (x, y * 1.12, z + 0.025), (0.11, 0.09, 0.05), 'dark')
            m.bolt('top', (x, y * 1.12 + math.copysign(0.026, y), h0 + (x - x0) * d + 0.0), 0.02, 'brass', (0, math.copysign(1, y), 0))
    for x in (x0 + 0.05, 0.02):
        m.beam('top', (x, -0.25, h0 + (x - x0) * d + 0.4), (x, 0.25, h0 + (x - x0) * d + 0.4), 0.05, 0.05, 'iron')
    at = lambda x, up=0.0: h0 + (x - x0) * d + 0.03 + 0.13 + up
    for i, x in enumerate((0.26, -0.04, -0.34)):
        m.bone(f'k{i}', 'top', (x, 0, at(x)))
        keg(m, f'k{i}', (0, 0, 0))
    for i, x in enumerate((0.06, -0.22, -0.48)):
        keg(m, 'top', (x, 0, at(x, 0.34)), look='oak' if i % 2 else 'timber')
    m.bone('stop', 'top', (0.42, 0, h0 + (0.42 - x0) * d + 0.05))
    m.box('stop', (0, 0, 0.05), (0.04, 0.44, 0.1), 'brass')
    m.rod('stop', (0, -0.22, 0.03), (0, -0.36, 0.03), 0.018, look='brass')
    m.ball('stop', (0, -0.37, 0.03), 0.035, 'red')
    # Pilot light that sets fire to the fuses
    m.rod('top', (0.5, 0.28, z), (0.5, 0.28, z + 0.36), 0.022, look='iron')
    m.turn('top', [(0.03, 0), (0.06, 0.04), (0.055, 0.07)], 'brass', (0.5, 0.28, z + 0.34))
    tongue(m, 'top', (0.5, 0.28, z + 0.39), 0.15, 0.04)
    keg(m, 'base', (-0.3, 0.46, z + 0.13), 0.12, 0.24)
    m.muzzle('top', (0.66, 0, z + 0.2), '', 0)

    def pose(t):
        m.pose('stop', loc=(0, 0, 0 if t is None else -keys(t, (0, 0.12), (0.3, 0.12), (0.55, 0), (1, 0))))
        k = 0 if t is None else keys(t, (0, 0), (0.14, 0.18), (0.3, 0.36), (0.31, 0.36))
        m.pose('k0', (0, k * 400, 0), (k, 0, k * d), 1 if t is None or t < 0.29 or t > 0.9 else 0)
        for i in (1, 2):
            q = 0 if t is None else keys(t, (0, 0), (0.29, 0), (0.55, 0.0), (1, 0.0))
            m.pose(f'k{i}', (0, q * 400, 0), (q, 0, q * d))
    m.pose_fn = pose
    return m


def ram(m, bone, k=1.0, look='bronze'):
    """The clockwork ram, nose along +X, its wheels' feet at height 0."""
    b = lambda *p: tuple(q * k for q in p)
    m.turn(bone, [(0.06 * k, -0.3 * k), (0.15 * k, -0.27 * k), (0.17 * k, -0.18 * k), (0.17 * k, 0.12 * k), (0.12 * k, 0.2 * k)], look, b(0, 0, 0.26), X, 22)
    for x in (-0.18, 0.0, 0.12):
        m.hoop(bone, b(x, 0, 0.26), X, 0.172 * k, 0.035 * k, 0.014 * k, 'brass', 24)
    m.ball(bone, b(0.28, 0, 0.31), b(0.15, 0.1, 0.11), look, (0, 24, 0))
    m.ball(bone, b(0.38, 0, 0.27), b(0.08, 0.07, 0.07), 'brass')
    for s in (1, -1):
        pts = [((0.22 - 0.01 * i + 0.115 * cos(0.2 + i * 0.105)) * k, s * (0.09 + 0.011 * i) * k, (0.31 + 0.115 * sin(0.2 + i * 0.105) * (1 - i * 0.02)) * k) for i in range(9)]
        m.tube(bone, pts, lambda t: (0.045 - 0.032 * t) * k, 'bone', 0.02, 10)
        m.ball(bone, b(0.34, s * 0.075, 0.35), 0.018 * k, '#ff6a3a', seg=(8, 6), glow=1.3)
        for x in (-0.17, 0.15):
            m.wheel(bone, b(x, s * 0.19, 0.11), 0.11 * k, 0.045 * k, 6, 'red', 'dark')
    m.rod(bone, b(-0.3, 0, 0.26), b(-0.4, 0, 0.26), 0.022 * k, look='steel')


def clockwork_ram():
    m = Model(1.6, 1.2, dirs=16, fire=(0, 0.1, 0.22, 0.5, 0.9), end=1.3, seed=103)
    z = m.platform(iron='bronze')
    q = m.turntable(0.44, z, 'dark', 'brass')
    # Launching rails, buffers and the great spring behind
    for y in (-0.19, 0.19):
        m.beam('top', (-0.62, y, q + 0.04), (0.7, y, q + 0.02), 0.07, 0.06, 'steel')
        for x in (-0.5, -0.1, 0.3):
            m.beam('top', (x, y - math.copysign(0.06, y), q + 0.0), (x, y + math.copysign(0.08, y), q + 0.0), 0.07, 0.05, 'timber')
        m.beam('top', (-0.6, y * 1.2, q), (-0.6, y * 1.2, q + 0.5), 0.07, 0.07, 'dark', X)
        m.beam('top', (-0.34, y * 1.2, q + 0.05), (-0.6, y * 1.2, q + 0.42), 0.05, 0.05, 'dark', Y)
    m.box('top', (-0.6, 0, q + 0.42), (0.1, 0.52, 0.13), 'brass')
    m.box('top', (-0.6, 0, q + 0.22), (0.08, 0.4, 0.09), 'dark')
    m.bone('spring', 'top', (-0.56, 0, q + 0.32))
    m.spring('spring', (0, 0, 0), (0.3, 0, 0), 0.085, 0.017, 6)
    m.gear('top', (-0.68, 0.0, q + 0.32), 0.17, 'gold', X, 16, 0.03)
    m.bone('key', 'top', (-0.74, 0, q + 0.32))
    m.rod('key', (0.05, 0, 0), (-0.09, 0, 0), 0.022, look='gold')
    for s in (1, -1):
        m.ring('key', (-0.11, s * 0.07, 0), 0.06, 0.018, 'gold', X, 20)
    m.bone('ram', 'top', (0.1, 0, q + 0.06))
    ram(m, 'ram', 1.0)
    m.muzzle('top', (0.8, 0, q + 0.2), '', 0)

    def pose(t):
        k = 0 if t is None else keys(t, (0, 0.12), (0.1, 0.35), (0.22, 0.6), (0.23, 0.0))
        back = t is not None and 0.2 < t < 0.85
        m.pose('ram', loc=(k if not back else 0, 0, 0), scale=0 if back else 1)
        e = 0 if t is None else keys(t, (0, 0.35), (0.1, 0.4), (0.5, 0.35), (0.9, 0.0))
        m.pose('spring', scale=(1 + e, 1, 1))
        m.pose('key', (0 if t is None else -t * 280, 0, 0))
    m.pose_fn = pose
    return m


# --- saws, hammers and flails ----------------------------------------------------------------

def blade(m, bone, r, n=18, look='steel', t=0.022, axis_y=True):
    """Circular saw blade in the XZ plane of the bone."""
    out = []
    for i in range(n):
        out += [(r * 0.86 * cos(i / n), r * 0.86 * sin(i / n)), (r * cos((i + 0.22) / n), r * sin((i + 0.22) / n))]
    m.plate(bone, out, t, look, rot=(90, 0, 0), edge=0.004)
    for s in (1, -1):
        m.turn(bone, [(r * 0.3, 0), (r * 0.28, 0.018), (r * 0.12, 0.026), (0, 0.028)], 'brass', (0, s * t / 2, 0), (0, s, 0), 18)
        for i in range(5):
            m.turn(bone, [(r * 0.1, 0), (r * 0.1, 0.002)], INK, (r * 0.58 * cos(i / 5), s * (t / 2 + 0.001), r * 0.58 * sin(i / 5)), (0, s, 0), 10, edge=0)


def saw(v):
    return {'road_saw': road_saw, 'trip_hammer': trip_hammer, 'thresher': thresher}[v]()


def road_saw():
    m = Model(1.1, 1.1, dirs=24, fire=(0, 0.03, 0.06), end=0.09, loop=True, seed=111)
    z = m.platform()
    q = mount(m, z, 0.18, 0.27, 'red', 'brass')
    m.box('top', (-0.12, 0, q + 0.13), (0.36, 0.34, 0.26), 'iron')
    for s in (1, -1):
        m.rivets('top', [(x, s * 0.172, q + h) for x in (-0.26, -0.12, 0.02) for h in (0.04, 0.22)], 0.014, 'steel', (0, s, 0))
    for y in (-0.08, 0.08):
        m.turn('top', [(0.06, 0), (0.06, 0.13), (0.045, 0.15), (0.045, 0.2)], 'copper', (-0.2, y, q + 0.26))
    m.pipe('top', [(-0.28, 0, q + 0.12), (-0.38, 0, q + 0.12), (-0.38, 0, q + 0.42)], 0.03, 'pot')
    m.bone('arm', 'top', (0.0, 0, q + 0.28), (0, 12, 0))
    for y in (-0.1, 0.1):
        m.beam('arm', (-0.1, y, 0), (0.5, y * 0.6, 0.02), 0.035, 0.075, 'red')
    m.box('arm', (0.18, 0, 0.0), (0.07, 0.2, 0.06), 'iron')
    m.turn('arm', [(0.09, -0.13), (0.09, 0.13)], 'dark', (0, 0, 0), Y, 20)
    m.gear('arm', (0, -0.15, 0), 0.115, 'brass', (0, -1, 0), 14, 0.026)
    m.chain('arm', [(0.02, 0.0, 0.085), (0.5, 0, 0.09)], 0.05, 0.011, 'dark')
    m.bone('disc', 'arm', (0.5, 0, 0.02))
    blade(m, 'disc', 0.3)
    m.rod('arm', (0.5, -0.09, 0.02), (0.5, 0.09, 0.02), 0.03, look='steel')
    m.muzzle('arm', (0.78, 0, 0), '', 0)

    def pose(t):
        m.pose('arm', (0, 0 if t is None else 9 + 1.5 * math.sin(t / 0.09 * math.tau), 0))
        m.pose('disc', (0, 0 if t is None else -t / 0.09 * 20, 0))
    m.pose_fn = pose
    m.portrait = ('fire', 0.0)
    return m


def trip_hammer():
    m = Model(1.3, 1.3, dirs=16, fire=(0, 0.1, 0.35, 0.65), end=1.0, seed=112)
    z = m.platform()
    q = m.turntable(0.42, z, 'dark', 'copper')
    for s in (1, -1):
        m.beam('top', (-0.2, s * 0.2, q), (-0.02, s * 0.17, q + 0.62), 0.09, 0.09, 'timber', Y)
        m.beam('top', (0.18, s * 0.2, q), (0.0, s * 0.17, q + 0.62), 0.07, 0.07, 'timber', Y)
        m.box('top', (-0.01, s * 0.175, q + 0.6), (0.14, 0.08, 0.13), 'iron')
        m.beam('top', (-0.4, s * 0.2, q + 0.03), (0.32, s * 0.2, q + 0.03), 0.1, 0.07, 'oak')
        m.bolt('top', (-0.01, s * 0.216, q + 0.6), 0.04, 'brass', (0, s, 0))
    m.bone('beam', 'top', (-0.01, 0, q + 0.6))
    m.beam('beam', (-0.46, 0, 0), (0.56, 0, 0), 0.12, 0.12, 'oak')
    for x in (-0.36, -0.12, 0.14, 0.36):
        m.box('beam', (x, 0, 0), (0.045, 0.14, 0.14), 'iron')
    m.box('beam', (0.54, 0, -0.1), (0.24, 0.26, 0.34), 'steel', edge=0.02)
    m.box('beam', (0.54, 0, -0.27), (0.28, 0.3, 0.05), 'dark')
    for h in (-0.17, 0.0):
        m.box('beam', (0.54, 0, h), (0.255, 0.275, 0.035), 'brass')
    m.box('beam', (-0.46, 0, 0.0), (0.1, 0.2, 0.2), 'lead')
    # Cam wheel that lifts it, and the flywheel beside it
    m.bone('cam', 'top', (-0.42, 0, q + 0.3))
    m.turn('cam', [(0.13, -0.06), (0.13, 0.06)], 'brass', axis=Y, n=24)
    for i in range(4):
        a = i / 4
        m.box('cam', (0.15 * cos(a), 0, 0.15 * sin(a)), (0.09, 0.1, 0.06), 'iron', (0, -a * 360, 0))
    m.rod('cam', (0, -0.34, 0), (0, 0.24, 0), 0.03, look='steel')
    m.wheel('cam', (0, -0.33, 0), 0.24, 0.06, 6, 'red', 'dark')
    for s in (1, -1):
        m.beam('top', (-0.42, s * 0.22, q), (-0.42, s * 0.22, q + 0.3), 0.08, 0.07, 'timber', X)
    m.muzzle('beam', (0.6, 0, -0.3), '', 0)

    def pose(t):
        m.pose('beam', (0, -16 if t is None else keys(t, (0, 30), (0.1, 24), (0.2, 27), (0.35, 12), (0.65, -10), (1, -16)), 0))
        m.pose('cam', (0, 0 if t is None else t * 90, 0))
    m.pose_fn = pose
    return m


def thresher():
    m = Model(1.3, 1.3, dirs=16, fire=(0, 0.04, 0.08), end=0.12, loop=True, seed=113)
    z = m.platform()
    q = m.turntable(0.4, z, 'dark', 'brass')
    m.box('top', (-0.2, 0, q + 0.14), (0.5, 0.42, 0.26), 'yellow', edge=0.02)
    m.side('top', [(-0.45, q + 0.27), (0.05, q + 0.27), (-0.02, q + 0.42), (-0.4, q + 0.42)], 0, 0.36, 'green', edge=0.018)
    m.pipe('top', [(-0.34, 0.1, q + 0.4), (-0.34, 0.1, q + 0.72), (-0.44, 0.1, q + 0.76)], 0.045, 'pot')
    for s in (1, -1):
        m.wheel('top', (-0.3, s * 0.26, q + 0.18), 0.17, 0.05, 8, 'red', 'dark')
        m.beam('top', (-0.02, s * 0.25, q + 0.2), (0.4, s * 0.25, q + 0.3), 0.05, 0.08, 'green')
        m.rivets('top', [(x, s * 0.213, q + 0.24) for x in (-0.12, 0.0)], 0.016, 'steel', (0, s, 0))
    m.straw('top', (-0.1, 0.0, q + 0.44), (0.2, 0.1, 1), 14, 0.07, 0.14)
    m.gauge('top', (-0.05, -0.215, q + 0.14), 0.05, (0, -1, 0))
    m.gear('top', (0.4, -0.285, q + 0.3), 0.1, 'brass', (0, -1, 0), 12, 0.026)
    m.bone('drum', 'top', (0.4, 0, q + 0.3))
    m.turn('drum', [(0.09, -0.23), (0.11, -0.2), (0.11, 0.2), (0.09, 0.23)], 'iron', axis=Y, n=18)
    m.rod('drum', (0, -0.27, 0), (0, 0.27, 0), 0.03, look='steel')
    for i in range(6):
        a = i / 6
        c, s = cos(a), sin(a)
        for y in (-0.15, 0.0, 0.15) if i % 2 == 0 else (-0.08, 0.08):
            m.chain('drum', [(0.1 * c, y, 0.1 * s), (0.2 * c, y, 0.2 * s)], 0.04, 0.009, 'dark')
            m.ball('drum', (0.235 * c, y, 0.235 * s), 0.036, 'steel', seg=(8, 6))
            m.turn('drum', [(0.014, 0.02), (0, 0.075)], 'steel', (0.235 * c, y, 0.235 * s), (c, 0, s), 6, edge=0)
    m.muzzle('top', (0.66, 0, q + 0.3), '', 0)
    m.pose_fn = lambda t: m.pose('drum', (0, 0 if t is None else t / 0.12 * 60, 0))
    m.portrait = ('fire', 0.04)
    return m


# --- executioners ----------------------------------------------------------------------------

def execute(v):
    return {'road_guillotine': road_guillotine, 'headsman': headsman, 'reaper_clock': reaper_clock}[v]()


def road_guillotine():
    m = Model(0.7, 0.7, headings=4, fire=(0, 0.08, 0.3, 0.6), end=0.95, seed=121)
    pad(m, 0.24, HALF + 0.04)
    P, H = 0.5, 1.12
    for y in (-P, P):
        m.box('base', (0, y, 0.05), (0.4, 0.18, 0.1), 'oak')
        m.beam('base', (0, y, 0.08), (0, y, H), 0.11, 0.12, 'oak', X)
        for h in (0.2, 0.62, H - 0.08):
            m.box('base', (0, y, h), (0.135, 0.145, 0.06), 'iron')
            m.rivets('base', [(s * 0.068, y, h) for s in (1, -1)], 0.018, 'brass', [X, (-1, 0, 0)])
        for s in (1, -1):
            m.beam('base', (s * 0.2, y, 0.08), (s * 0.03, y, 0.5), 0.06, 0.06, 'timber', Y)
        m.box('base', (0, y - math.copysign(0.065, y), 0.6), (0.05, 0.02, 0.9), 'steel')
    m.beam('base', (0, -P - 0.1, H + 0.04), (0, P + 0.1, H + 0.04), 0.13, 0.1, 'oak')
    m.ball('base', (0, 0, H + 0.13), 0.065, 'bone')
    for s in (1, -1):
        m.ball('base', (0.045, s * 0.025, H + 0.14), 0.018, INK, seg=(8, 6), edge=0)
    m.turn('base', [(0.07, -0.03), (0.07, 0.03)], 'brass', (0, 0.26, H + 0.12), Y, 18)
    m.rope('base', [(0, 0.26, H + 0.19), (0, 0.62, H + 0.1), (0.05, 0.64, 0.6), (0.06, 0.62, 0.12)], 0.013)
    m.box('base', (0, 0, 0.03), (0.16, 2 * P - 0.14, 0.05), 'timber')
    m.bone('blade', 'top', (0, 0, H - 0.18))
    m.plate('blade', [(-0.42, -0.2), (0.42, 0.02), (0.42, 0.16), (-0.42, 0.16)], 0.035, 'steel', rot=(90, 0, 90), edge=0.01)
    m.box('blade', (0, 0, 0.14), (0.09, 0.86, 0.1), 'lead')
    for y in (-0.3, -0.1, 0.1, 0.3):
        m.rivets('blade', [(s * 0.046, y, 0.14) for s in (1, -1)], 0.02, 'brass', [X, (-1, 0, 0)])

    def pose(t):
        m.pose('blade', loc=(0, 0, 0 if t is None else -keys(t, (0, 0.62), (0.08, 0.68), (0.3, 0.64), (0.6, 0.3), (0.95, 0))))
    m.pose_fn = pose
    return m


def headsman():
    m = Model(1.1, 1.1, dirs=16, fire=(0, 0.08, 0.25, 0.5, 0.75), end=1.0, seed=122)
    z = m.platform()
    q = m.turntable(0.34, z, 'dark', 'red')
    # Clockwork body in a black coat with a hooded iron head
    for s in (1, -1):
        m.tube('top', [(0.0, s * 0.11, q + 0.34), (0.02, s * 0.12, q + 0.17), (0.0, s * 0.13, q + 0.04)], 0.055, 'dark', 0.04)
        m.box('top', (0.04, s * 0.13, q + 0.035), (0.22, 0.12, 0.07), 'iron')
    m.bone('body', 'top', (0, 0, q + 0.32))
    m.turn('body', [(0.22, -0.13), (0.17, 0.02), (0.21, 0.24), (0.2, 0.33), (0.1, 0.38)], 'black', n=20)
    m.hoop('body', (0, 0, 0.03), Z, 0.175, 0.05, 0.016, 'brass')
    m.gear('body', (0.2, 0, 0.2), 0.085, 'brass', X, 12, 0.022)
    for a in (0.08, -0.08):
        m.tube('body', [(0.0, a * 1.8, 0.35), (0.17, a * 1.5, 0.28), (0.19, a * 1.2, 0.1)], 0.018, 'leather', 0.05)
    m.bone('head', 'body', (0.02, 0, 0.42))
    m.ball('head', (0, 0, 0.09), (0.115, 0.11, 0.13), 'red')
    m.turn('head', [(0.12, 0.02), (0.15, -0.05), (0.13, -0.06)], 'red', n=16)
    m.turn('head', [(0.075, 0.15), (0.03, 0.24), (0, 0.27)], 'red', (-0.015, 0, 0), (-0.25, 0, 1), 12)
    for s in (1, -1):
        m.ball('head', (0.1, s * 0.042, 0.1), 0.021, '#ffd65a', seg=(8, 6), glow=1.4)
    m.bone('arms', 'body', (0.02, 0, 0.27))
    for s in (1, -1):
        m.ball('arms', (0, s * 0.21, 0.02), 0.08, 'iron')
        m.tube('arms', [(0, s * 0.21, 0.0), (0.16, s * 0.2, -0.04), (0.29, s * 0.05, 0.0)], 0.042, 'dark', 0.06)
        m.hoop('arms', (0.2, s * 0.155, -0.027), (0.7, -s * 0.6, 0.1), 0.044, 0.04, 0.012, 'brass')
    # The axe, held upright before it
    m.rod('arms', (0.3, 0, -0.3), (0.3, 0, 0.6), 0.025, look='oak')
    m.plate('arms', [(-0.03, -0.09), (0.14, -0.2), (0.25, -0.16), (0.29, 0.0), (0.25, 0.16), (0.14, 0.2), (-0.03, 0.09)], 0.035, 'steel', (0.3, 0, 0.44), (90, 0, 0), edge=0.012)
    m.turn('arms', [(0.05, -0.1), (0.05, 0.1)], 'brass', (0.3, 0, 0.44), Z, 12)
    m.turn('arms', [(0.03, 0), (0, 0.09)], 'steel', (0.3, 0, 0.6), Z, 8)
    m.bone('key', 'body', (-0.2, 0, 0.18))
    m.rod('key', (0, 0, 0), (-0.09, 0, 0), 0.016, look='gold')
    for s in (1, -1):
        m.ring('key', (-0.11, s * 0.045, 0), 0.04, 0.013, 'gold', X, 16)
    m.muzzle('top', (0.6, 0, q + 0.5), '', 0)

    def pose(t):
        m.pose('arms', (0, -28 if t is None else keys(t, (0, 62), (0.08, 88), (0.25, 82), (0.5, 40), (0.75, -10), (1, -28)), 0))
        m.pose('body', (0, 0 if t is None else keys(t, (0, 12), (0.08, 20), (0.25, 16), (0.75, 0)), 0))
        m.pose('key', (0 if t is None else t * 200, 0, 0))
    m.pose_fn = pose
    return m


def reaper_clock():
    m = Model(1.2, 1.2, dirs=1, fire=(0, 0.1, 0.22, 0.4, 0.7), end=1.1, idle=4, idle_time=1.6, seed=123)
    z = m.platform(iron='black', stone='rim')
    # Tall case, its face to the viewer's left and a second one to the right
    m.box('base', (0, 0, z + 0.07), (0.56, 0.56, 0.14), 'oak', edge=0.02)
    m.box('base', (0, 0, z + 0.42), (0.4, 0.4, 0.6), 'oak', edge=0.016)
    m.box('base', (0, 0, z + 0.9), (0.52, 0.52, 0.42), 'oak', edge=0.02)
    for h in (0.15, 0.69, 1.12):
        m.box('base', (0, 0, z + h), (0.56 if h > 0.6 else 0.48, 0.56 if h > 0.6 else 0.48, 0.045), 'gold')
    C = z + 0.9
    for d, spin in ((X, 0), ((0, -1, 0), 0)):
        n = Vector(d)
        s = Vector((0, 1, 0)) if d == X else Vector((1, 0, 0))
        p = n * 0.262 + Vector((0, 0, C))
        m.turn('base', [(0.19, 0), (0.2, 0.02), (0.17, 0.03), (0.165, 0.015)], 'gold', p, d, 28)
        m.turn('base', [(0.165, 0), (0.165, 0.01)], '#efe3c4', p, d, 26, edge=0)
        for i in range(12):
            o = s * (0.14 * cos(i / 12)) + Vector((0, 0, 0.14 * sin(i / 12)))
            m.ball('base', p + n * 0.012 + o, 0.012, INK, seg=(6, 5), edge=0)
        for a, L, w in ((0.27, 0.13, 0.016), (0.02, 0.085, 0.022)):
            o = s * (L * cos(a)) + Vector((0, 0, L * sin(a)))
            m.beam('base', p + n * 0.018, p + n * 0.018 + o, w, 0.008, 'black', n, edge=0)
        # Glass door with the pendulum's glow
        m.box('base', n * 0.2 + Vector((0, 0, z + 0.42)), (0.012 if d == X else 0.2, 0.2 if d == X else 0.012, 0.42), '#2a1f2e', edge=0)
        m.box('base', n * 0.205 + Vector((0, 0, z + 0.42)), (0.02 if d == X else 0.25, 0.25 if d == X else 0.02, 0.03), 'gold')
    m.bone('pend', 'top', (0, 0, z + 0.62))
    for n in (Vector((0.215, 0, 0)), Vector((0, -0.215, 0))):
        m.rod('pend', n, n + Vector((0, 0, -0.26)), 0.01, look='gold', seg=7)
        m.turn('pend', [(0.055, 0), (0.05, 0.012), (0, 0.018)], 'gold', n + Vector((0, 0, -0.27)), n, 18)
    # The reaper on top
    T = z + 1.14
    m.bone('reaper', 'top', (0, 0, T))
    m.turn('reaper', [(0.2, 0), (0.16, 0.12), (0.12, 0.26), (0.06, 0.34)], 'black', n=14)
    m.ball('reaper', (0.02, -0.02, 0.38), (0.1, 0.1, 0.11), 'black')
    m.ball('reaper', (0.055, -0.055, 0.37), (0.06, 0.06, 0.07), 'bone')
    for a, b in ((0.115, -0.065), (0.065, -0.115)):
        m.ball('reaper', (a, b, 0.385), 0.017, '#7af0c0', seg=(8, 6), glow=1.5)
    m.bone('scythe', 'reaper', (0.12, -0.12, 0.2))
    m.rod('scythe', (0, 0, -0.26), (0.0, 0.0, 0.44), 0.019, look='pale')
    m.plate('scythe', [(0, 0), (0.16, 0.07), (0.34, 0.03), (0.48, -0.12), (0.32, -0.05), (0.15, -0.02), (0, -0.05)], 0.022, 'silver', (0, 0, 0.42), (90, 0, -45), edge=0.007)
    m.ball('scythe', (0, 0, 0.0), 0.035, 'bone')
    m.muzzle('top', (0, 0, T + 0.4), '', 0)

    def pose(t):
        m.pose('reaper', (0, 0, 0 if t is None else keys(t, (0, -50), (0.1, 30), (0.22, 90), (0.4, 60), (0.7, 15), (1.1, 0))))
        m.pose('scythe', (0 if t is None else keys(t, (0, 40), (0.1, 74), (0.22, 78), (0.4, 40), (1.1, 0)), 0, 0))
    m.pose_fn = pose
    m.idle_fn = lambda p: m.pose('pend', (9 * sin(p), 9 * sin(p), 0))
    return m


# --- toll takers -------------------------------------------------------------------------------

def toll(v):
    return {'toll_house': toll_house, 'salvage_yard': salvage_yard, 'field_mint': field_mint}[v]()


def toll_house():
    m = Model(0.7, 0.7, headings=4, seed=131)
    pad(m, 0.3, HALF + 0.06)
    # Booth on one side, post on the other, the striped boom between them
    y0 = 0.42
    m.masonry('base', (-0.2, 0.2), (y0 - 0.2, y0 + 0.2), (0, 0.16), 'block', 1, 0.2)
    m.box('base', (0, y0, 0.4), (0.34, 0.34, 0.5), 'pale', edge=0.012)
    for x in (-0.17, 0.17):
        for y in (-0.17, 0.17):
            m.beam('base', (x, y0 + y, 0.14), (x, y0 + y, 0.66), 0.05, 0.05, 'timber', X)
    for s in (1, -1):
        m.box('base', (s * 0.172, y0, 0.46), (0.02, 0.18, 0.18), '#ffd27a', glow=0.9)
        m.box('base', (s * 0.178, y0, 0.46), (0.02, 0.02, 0.18), 'timber')
        m.box('base', (s * 0.2, y0, 0.345), (0.08, 0.24, 0.03), 'timber')
        m.panel('base', [(s * 0.26, y0 - 0.26, 0.64), (s * 0.26, y0 + 0.26, 0.64), (0, y0 + 0.26, 0.9), (0, y0 - 0.26, 0.9)][::s], 0.03, 'scarlet', edge=0.008)
    m.beam('base', (0, y0 - 0.28, 0.91), (0, y0 + 0.28, 0.91), 0.05, 0.04, 'timber')
    m.panel('base', [(-0.2, y0 - 0.17, 0.64), (0.2, y0 - 0.17, 0.64), (0, y0 - 0.17, 0.85)], 0.03, 'pale')
    m.turn('base', [(0.06, 0), (0.06, 0.02)], 'gold', (0, y0 - 0.19, 0.72), (0, -1, 0), 18)
    m.beam('base', (0, -0.5, 0), (0, -0.5, 0.5), 0.12, 0.12, 'oak', X)
    m.turn('base', [(0.08, 0), (0.09, 0.02), (0, 0.1)], 'brass', (0, -0.5, 0.5), n=14)
    n = 8
    for i in range(n):
        a, b = y0 - 0.2 - (i + 0) * 0.095, y0 - 0.2 - (i + 1) * 0.095
        m.rod('base', (-0.1, a, 0.36), (-0.1, b, 0.36), 0.038, look='white' if i % 2 else 'scarlet', seg=12)
    for i in range(3):
        y = 0.1 - i * 0.22
        m.rod('base', (-0.1, y, 0.33), (-0.1, y, 0.12), 0.012, look='dark', seg=8)
    m.box('base', (-0.1, -0.12, 0.12), (0.03, 0.5, 0.03), 'dark')
    m.turn('base', [(0.09, 0), (0.09, 0.02)], 'scarlet', (-0.145, -0.1, 0.36), (-1, 0, 0), 18)
    m.box('base', (-0.168, -0.1, 0.36), (0.008, 0.12, 0.03), 'white', edge=0.002)
    m.box('base', (0.16, -0.36, 0.07), (0.2, 0.16, 0.14), 'timber')
    coins(m, 'base', (0.13, -0.36, 0.14), 3)
    coins(m, 'base', (0.2, -0.33, 0.14), 5)
    return m


def salvage_yard():
    m = Model(1.5, 1.5, dirs=1, idle=6, idle_time=3.0, seed=132)
    z = m.platform()
    r = m.rnd
    # Scrap heap at the back, fenced with odd plates
    m.turn('base', [(0.44, z), (0.36, z + 0.12), (0.2, z + 0.26), (0.0, z + 0.32)], 'pot', (-0.16, 0.16, 0), n=11)
    for i in range(26):
        a, q = r.random(), 0.4 * math.sqrt(r.random())
        p = (-0.16 + q * cos(a), 0.16 + q * sin(a), z + 0.3 * (1 - q / 0.46) + 0.02)
        k = i % 5
        look = r.choice(('rust', 'iron', 'copper', 'steel', 'verdigris', 'brass'))
        rot = (r.uniform(-60, 60), r.uniform(-60, 60), r.uniform(0, 180))
        if k == 0:
            m.gear('base', p, r.uniform(0.07, 0.12), look, (r.uniform(-1, 1), r.uniform(-1, 1), 0.7), 11, 0.025)
        elif k == 1:
            m.box('base', p, (0.16, 0.12, 0.025), look, rot)
        elif k == 2:
            q2 = Vector(p) + Vector((r.uniform(-0.15, 0.15), r.uniform(-0.15, 0.15), r.uniform(0.02, 0.14)))
            m.rod('base', p, q2, 0.022, look=look)
        elif k == 3:
            m.turn('base', [(0.05, -0.07), (0.05, 0.07)], look, p, (r.uniform(-1, 1), r.uniform(-1, 1), 0.3), 14)
        else:
            m.ring('base', p, 0.07, 0.02, look, (r.uniform(-1, 1), r.uniform(-1, 1), 0.6), 18)
    for i, (x, y, a) in enumerate(((-0.6, 0.3, 90), (-0.6, -0.02, 90), (-0.3, 0.6, 0), (0.02, 0.6, 0))):
        m.box('base', (x, y, z + 0.16), (0.3, 0.03, 0.3 + 0.05 * (i % 2)), ('rust', 'plate', 'verdigris', 'rust')[i], (0, 0, a))
    # Crane with a magnet
    m.turn('base', [(0.15, z), (0.15, z + 0.08), (0.1, z + 0.12)], 'dark', (0.42, 0.3, 0))
    m.bone('crane', 'top', (0.42, 0.3, z + 0.1))
    m.truss('crane', (0, 0, 0), (0, 0, 0.72), 0.13, 0.1, 0.13, 0.1, 'yellow', 4, 0.026)
    m.truss('crane', (0.16, 0, 0.72), (-0.62, 0, 0.8), 0.1, 0.06, 0.1, 0.06, 'yellow', 5, 0.022)
    m.box('crane', (0.2, 0, 0.7), (0.14, 0.14, 0.13), 'lead')
    m.chain('crane', [(-0.58, 0, 0.78), (-0.58, 0, 0.5)], 0.05, 0.012, 'dark')
    m.turn('crane', [(0.05, 0.05), (0.12, 0.02), (0.13, -0.05), (0.1, -0.05)], 'red', (-0.58, 0, 0.45), n=20)
    m.gear('crane', (-0.58, 0.02, 0.37), 0.08, 'steel', (0.3, -0.6, 0.6), 11, 0.022)
    m.rod('crane', (-0.55, 0.05, 0.39), (-0.66, -0.06, 0.35), 0.016, look='rust')
    # Sorting bench with the day's takings, at the front
    m.box('base', (0.28, -0.36, z + 0.2), (0.5, 0.24, 0.04), 'wood')
    for x in (0.08, 0.48):
        for y in (-0.45, -0.28):
            m.beam('base', (x, y, z), (x, y, z + 0.2), 0.04, 0.04, 'timber', X)
    coins(m, 'base', (0.16, -0.36, z + 0.22), 6)
    coins(m, 'base', (0.26, -0.4, z + 0.22), 4)
    m.gear('base', (0.4, -0.34, z + 0.24), 0.08, 'brass', Z, 12, 0.024)
    m.box('base', (-0.36, -0.42, z + 0.11), (0.28, 0.26, 0.22), 'timber')
    m.turn('base', [(0.09, 0), (0.09, 0.05)], 'copper', (-0.4, -0.42, z + 0.22), n=16)
    m.spring('base', (-0.27, -0.38, z + 0.22), (-0.27, -0.38, z + 0.36), 0.04, 0.01, 4)
    m.muzzle('top', (0, 0, z + 0.5), '', 0)
    m.idle_fn = lambda p: m.pose('crane', (0, 0, 14 * sin(p)))
    return m


def field_mint():
    m = Model(1.3, 1.3, dirs=1, idle=8, idle_time=1.6, seed=133)
    z = m.platform(stone='marble', iron='brass')
    # Screw press in a brass frame
    m.box('base', (0, 0, z + 0.09), (0.5, 0.44, 0.18), 'marble', edge=0.016)
    m.box('base', (0, 0, z + 0.2), (0.24, 0.24, 0.06), 'steel')
    for s in (1, -1):
        m.turn('base', [(0.075, z + 0.18), (0.05, z + 0.24), (0.05, z + 0.66), (0.075, z + 0.7)], 'brass', (s * 0.19 * 0.7, s * 0.19 * 0.7, 0), n=16)
    m.beam('base', (-0.2, -0.2, z + 0.74), (0.2, 0.2, z + 0.74), 0.15, 0.1, 'brass')
    m.turn('base', [(0.085, z + 0.78), (0.085, z + 0.84), (0.05, z + 0.86)], 'gold', n=18)
    m.bone('screw', 'top', (0, 0, z + 0.5))
    m.rod('screw', (0, 0, -0.18), (0, 0, 0.5), 0.034, look='steel')
    m.coil('screw', (0, 0, -0.02), (0, 0, 0.36), 0.038, 0.01, 'steel')
    m.turn('screw', [(0.075, -0.22), (0.075, -0.14), (0.05, -0.1)], 'dark', n=18)
    m.beam('screw', (-0.36, 0, 0.5), (0.36, 0, 0.5), 0.045, 0.05, 'dark')
    for s in (1, -1):
        m.ball('screw', (s * 0.37, 0, 0.5), 0.075, 'gold')
    m.turn('base', [(0.08, z + 0.23), (0.08, z + 0.245)], 'gold', n=20)
    # Chute, coin heaps, strongbox and the guild's sign
    m.box('base', (0.3, -0.24, z + 0.14), (0.3, 0.14, 0.02), 'copper', (0, 26, -40))
    m.turn('base', [(0.17, z), (0.12, z + 0.06), (0.0, z + 0.1)], 'gold', (0.42, -0.32, 0), n=14)
    for i in range(16):
        a, q = m.rnd.random(), 0.17 * math.sqrt(m.rnd.random())
        m.turn('base', [(0.042, 0), (0.042, 0.016)], 'gold', (0.42 + q * cos(a), -0.32 + q * sin(a), z + 0.1 * (1 - q / 0.19) + 0.01), (m.rnd.uniform(-0.5, 0.5), m.rnd.uniform(-0.5, 0.5), 1), 12, edge=0.004)
    m.box('base', (-0.34, -0.36, z + 0.11), (0.3, 0.22, 0.2), 'blued')
    m.box('base', (-0.34, -0.36, z + 0.22), (0.32, 0.24, 0.04), 'brass')
    m.box('base', (-0.34, -0.475, z + 0.13), (0.07, 0.02, 0.09), 'gold')
    coins(m, 'base', (-0.4, -0.36, z + 0.24), 5)
    coins(m, 'base', (-0.3, -0.34, z + 0.24), 7)
    m.rod('base', (0.36, 0.38, z), (0.36, 0.38, z + 0.8), 0.026, look='dark')
    m.rod('base', (0.36, 0.38, z + 0.76), (0.42, 0.14, z + 0.76), 0.016, look='dark')
    m.turn('base', [(0.11, -0.012), (0.12, 0), (0.11, 0.012)], 'gold', (0.42, 0.18, z + 0.6), X, 24)
    m.gear('base', (0.435, 0.18, z + 0.6), 0.07, 'bronze', X, 9, 0.012)
    m.turn('base', [(0.17, z), (0.17, z + 0.12), (0.12, z + 0.2), (0.05, z + 0.24), (0.05, z + 0.5), (0.07, z + 0.52)], 'copper', (-0.38, 0.34, 0), n=20)
    m.box('base', (-0.215, 0.32, z + 0.08), (0.02, 0.1, 0.08), '#ff9a3c', glow=1.0)
    m.muzzle('top', (0, 0, z + 0.5), '', 0)

    def idle(p):
        d = keys(p, (0, 0), (0.45, 1), (0.6, 1), (1, 0))
        m.pose('screw', (0, 0, -d * 200), (0, 0, -0.045 * d + 0.02))
    m.idle_fn = idle
    return m


# --- menders -------------------------------------------------------------------------------------

def mender(v):
    return {'repair_crane': repair_crane, 'field_forge': field_forge, 'mender_shrine': mender_shrine}[v]()


def wrench(m, bone, a, b, r=0.03, look='steel'):
    """Open spanner from a to b, in the plane of the bone's X and Z."""
    a, b = Vector(a), Vector(b)
    m.beam(bone, a, b, r * 1.0, r * 1.7, look, Y)
    d = (b - a).normalized()
    ang = math.degrees(math.atan2(d.z, d.x))
    for p, s in ((b, 1), (a, -1)):
        o = [(2.0 * r * math.cos(t), 2.0 * r * math.sin(t)) for t in (0.5 + 5.28 * i / 14 for i in range(15))]
        n = [(1.0 * r * math.cos(t), 1.0 * r * math.sin(t)) for t in (5.78 - 5.28 * i / 14 for i in range(15))]
        m.plate(bone, o + n, r * 1.3, look, p + d * s * r * 1.4, (90, -ang + (180 if s < 0 else 0), 0), edge=0.004)


def repair_crane():
    m = Model(1.4, 1.2, dirs=16, fire=(0, 0.2, 0.45, 0.7), end=1.0, seed=141)
    z = m.platform()
    q = mount(m, z, 0.12, 0.34, 'yellow', 'dark')
    m.box('top', (-0.12, 0.0, q + 0.17), (0.34, 0.36, 0.34), 'green', edge=0.018)
    for s in (1, -1):
        m.box('top', (-0.08, s * 0.182, q + 0.21), (0.17, 0.02, 0.15), '#ffd890', glow=0.7)
        m.box('top', (-0.08, s * 0.19, q + 0.21), (0.02, 0.02, 0.15), 'green')
    m.box('top', (0.055, 0, q + 0.22), (0.02, 0.24, 0.14), '#cfe6ea', glow=0.4)
    m.box('top', (-0.12, 0, q + 0.36), (0.4, 0.42, 0.04), 'yellow')
    m.box('top', (-0.38, 0, q + 0.12), (0.16, 0.32, 0.22), 'lead')
    m.rivets('top', [(-0.462, y, q + h) for y in (-0.1, 0.1) for h in (0.06, 0.18)], 0.018, 'dark', (-1, 0, 0))
    m.bone('jib', 'top', (0.0, 0, q + 0.4), (0, -38, 0))
    m.truss('jib', (-0.06, 0, 0), (0.72, 0, 0), 0.16, 0.08, 0.13, 0.08, 'yellow', 5, 0.026)
    m.rod('jib', (0.05, 0, 0.1), (0.4, 0, 0.07), 0.028, look='steel')
    m.turn('jib', [(0.07, -0.05), (0.07, 0.05)], 'dark', (0.74, 0, 0), Y, 18)
    m.bone('fore', 'jib', (0.74, 0, 0), (0, 84, 0))
    m.beam('fore', (0, 0, 0), (0.34, 0, 0), 0.07, 0.07, 'yellow')
    m.box('fore', (0.18, 0, 0), (0.05, 0.085, 0.085), 'dark')
    m.ball('fore', (0.36, 0, 0), 0.05, 'steel')
    wrench(m, 'fore', (0.38, 0, 0), (0.58, 0, 0.0), 0.04)
    for s in (1, -1):
        m.tube('fore', [(0.1, s * 0.05, 0), (0.24, s * 0.1, 0.02), (0.36, s * 0.05, 0)], 0.013, 'red', 0.05, 8)
    m.box('base', (0.44, -0.4, z + 0.06), (0.24, 0.15, 0.11), 'red', (0, 0, 14))
    m.tube('base', [(0.36, -0.42, z + 0.115), (0.36, -0.42, z + 0.17), (0.52, -0.38, z + 0.17), (0.52, -0.38, z + 0.115)], 0.012, 'steel', 0.03, 8)
    m.muzzle('fore', (0.62, 0, 0), 'light', 0.22)

    def pose(t):
        m.pose('jib', (0, 0 if t is None else keys(t, (0, 12), (0.2, 18), (0.45, 14), (0.7, 6), (1, 0)), 0))
        m.pose('fore', (0, 0 if t is None else keys(t, (0, -18), (0.2, -36), (0.45, -10), (0.7, -28), (1, 0)), 0))
    m.pose_fn = pose
    return m


def field_forge():
    m = Model(1.3, 1.3, dirs=1, fire=(0, 0.12, 0.3, 0.42, 0.6), end=0.9, idle=4, idle_time=0.8, seed=142)
    z = m.platform()
    # Stone hearth with hood and chimney
    m.masonry('base', (-0.5, 0.0), (-0.02, 0.48), (z, z + 0.3), 'block', 3, 0.17)
    m.box('base', (-0.25, 0.23, z + 0.31), (0.54, 0.54, 0.035), 'rim')
    m.box('base', (-0.25, 0.2, z + 0.33), (0.36, 0.36, 0.03), 'soot')
    m.bone('coals', 'top', (-0.25, 0.2, z + 0.345))
    for i in range(16):
        a, q = m.rnd.random(), 0.16 * math.sqrt(m.rnd.random())
        m.ball('coals', (q * cos(a), q * sin(a), 0.01), 0.04, '#ff7a24' if i % 3 else '#ffd25a', seg=(7, 5), glow=1.2 if i % 3 else 1.5)
    for x, y in ((-0.48, 0.0), (-0.02, 0.0), (-0.48, 0.46), (-0.02, 0.46)):
        m.beam('base', (x, y, z + 0.32), (x, y, z + 0.62), 0.045, 0.045, 'iron', X)
    c = [(0.02, -0.04), (0.02, 0.5), (-0.52, 0.5), (-0.52, -0.04)]
    k = [(-0.15, 0.13), (-0.15, 0.33), (-0.35, 0.33), (-0.35, 0.13)]
    for i in range(4):
        j = (i + 1) % 4
        m.panel('base', [(*c[i], z + 0.62), (*c[j], z + 0.62), (*k[j], z + 0.86), (*k[i], z + 0.86)], 0.03, 'copper', 0.13, 0.04, 0.012)
    m.box('base', (-0.25, 0.23, z + 1.04), (0.21, 0.21, 0.38), 'copper')
    m.box('base', (-0.25, 0.23, z + 1.24), (0.27, 0.27, 0.05), 'dark')
    # Anvil on its stump and the hammer arm
    m.turn('base', [(0.15, z), (0.14, z + 0.18)], 'oak', (0.3, -0.24, 0), n=14)
    m.hoop('base', (0.3, -0.24, z + 0.12), Z, 0.145, 0.03, 0.012, 'iron')
    m.box('base', (0.3, -0.24, z + 0.21), (0.2, 0.13, 0.06), 'dark')
    m.box('base', (0.3, -0.24, z + 0.27), (0.12, 0.09, 0.08), 'dark')
    m.box('base', (0.3, -0.24, z + 0.33), (0.3, 0.14, 0.07), 'steel')
    m.turn('base', [(0.055, 0), (0.0, 0.17)], 'steel', (0.44, -0.24, z + 0.33), X, 12)
    m.box('base', (0.28, -0.24, z + 0.375), (0.16, 0.05, 0.025), '#ffb040', glow=1.2)
    m.box('base', (-0.12, -0.36, z + 0.16), (0.14, 0.14, 0.32), 'iron')
    m.gear('base', (-0.12, -0.44, z + 0.3), 0.11, 'brass', (0, -1, 0), 13, 0.025)
    m.bone('hammer', 'top', (-0.12, -0.34, z + 0.38))
    m.beam('hammer', (-0.1, 0, 0), (0.4, 0.09, 0.02), 0.045, 0.05, 'timber')
    m.box('hammer', (0.41, 0.09, 0.02), (0.12, 0.12, 0.2), 'steel', edge=0.012)
    m.box('hammer', (0.41, 0.09, 0.02), (0.13, 0.13, 0.04), 'brass')
    m.turn('base', [(0.13, z), (0.15, z + 0.2)], 'timber', (0.42, 0.34, 0), n=16)
    m.hoop('base', (0.42, 0.34, z + 0.15), Z, 0.147, 0.03, 0.01, 'iron')
    m.turn('base', [(0.13, z + 0.17), (0.13, z + 0.175)], 'water', (0.42, 0.34, 0), n=16, edge=0)
    m.bone('sparks', 'top', (0.3, -0.24, z + 0.4))
    for i in range(9):
        a, L = 0.03 + 0.44 * i / 8, 0.14 + 0.08 * (i % 3)
        m.rod('sparks', (0.05 * cos(a), -0.02 * (i % 3), 0.05 * sin(a)), (L * cos(a), -0.03 * (i % 3), L * sin(a)), 0.009, 0.002, '#ffe07a', 5, glow=1.6, edge=0)
    m.muzzle('top', (0.3, -0.24, z + 0.42), '', 0)

    def pose(t):
        m.pose('hammer', (0, -34 if t is None else keys(t, (0, 0), (0.05, 2), (0.12, -8), (0.3, -34), (0.42, 0), (0.47, 2), (0.6, -14), (0.9, -34)), 0))
        m.pose('sparks', scale=1.1 if t is not None and (t < 0.1 or 0.4 < t < 0.55) else 0)
    m.pose_fn = pose
    m.idle_fn = lambda p: m.pose('coals', scale=(1, 1, 1 + 0.35 * sin(p)))
    m.portrait = ('fire', 0.0)
    return m


def mender_shrine():
    m = Model(1.2, 1.2, dirs=1, fire=(0, 0.2, 0.45), end=0.8, idle=6, idle_time=2.4, seed=143)
    z = m.platform(stone='marble', iron='gold')
    for r, h, o in ((0.42, 0.07, 0), (0.34, 0.14, 0), (0.26, 0.21, 0)):
        m.turn('base', [(r, z + h - 0.07), (r, z + h)], 'marble', n=8, spin=22.5)
    for i in range(4):  # columns and arch ring
        a = i / 4 + 0.125
        x, y = 0.3 * cos(a), 0.3 * sin(a)
        m.turn('base', [(0.055, z + 0.14), (0.036, z + 0.18), (0.032, z + 0.62), (0.055, z + 0.66)], 'marble', (x, y, 0), n=12)
        m.hoop('base', (x, y, z + 0.2), Z, 0.037, 0.025, 0.01, 'gold')
    m.turn('base', [(0.4, z + 0.66), (0.4, z + 0.72), (0.34, z + 0.74)], 'marble', n=8, spin=22.5)
    m.turn('base', [(0.37, z + 0.73), (0.3, z + 0.86), (0.14, z + 0.98), (0.05, z + 1.0)], 'teal', n=8, spin=22.5)
    for i in range(8):
        a = i / 8 + 0.0625
        m.tube('base', [(0.38 * cos(a), 0.38 * sin(a), z + 0.73), (0.31 * cos(a), 0.31 * sin(a), z + 0.87), (0.14 * cos(a), 0.14 * sin(a), z + 0.99)], 0.014, 'gold', 0.05, 7)
    m.gear('base', (0, 0, z + 1.12), 0.12, 'gold', (1, -1, 0), 12, 0.03)
    m.rod('base', (0, 0, z + 0.98), (0, 0, z + 1.02), 0.03, look='gold')
    # The mended heart floating within, spanners circling it
    m.bone('heart', 'top', (0, 0, z + 0.42))
    m.crystal('heart', (0, 0, 0), 0.085, 0.27, '#7af0b0', 6, glow=0.9, low=0.5)
    m.bone('orbit', 'top', (0, 0, z + 0.42))
    for i in range(3):
        m.bone(f'o{i}', 'orbit', (0, 0, 0), (0, 0, i * 120))
        wrench(m, f'o{i}', (0.17, 0, -0.07), (0.17, 0, 0.07), 0.018, 'gold')
    m.bone('glow', 'top', (0, 0, z + 0.42))
    for i in range(12):
        a = i / 12
        m.rod('glow', (0.14 * cos(a), 0.14 * sin(a), 0), (0.3 * cos(a), 0.3 * sin(a), 0.05), 0.012, 0.002, '#b8ffd8', 6, glow=1.4, edge=0)
    for x, y in ((0.4, -0.22), (0.22, -0.4), (0.44, 0.1), (-0.12, -0.44)):
        m.turn('base', [(0.03, z), (0.03, z + 0.09)], 'skin', (x, y, 0), n=10)
        tongue(m, 'base', (x, y, z + 0.09), 0.07, 0.018, bend=0.01)
    m.muzzle('top', (0, 0, z + 0.45), '', 0)

    def pose(t):
        m.pose('glow', (0, 0, 0 if t is None else t * 60), scale=0 if t is None else keys(t, (0, 0.8), (0.2, 1.3), (0.45, 1.6), (0.8, 0.1)))
        m.pose('heart', scale=1 if t is None else keys(t, (0, 1.3), (0.2, 1.4), (0.8, 1)))
    m.pose_fn = pose

    def idle(p):
        m.pose('orbit', (0, 0, p * 120))
        m.pose('heart', (0, 0, p * 60), (0, 0, 0.02 * sin(p)))
    m.idle_fn = idle
    return m

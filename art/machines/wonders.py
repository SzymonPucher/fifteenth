"""Buildings from plans that frighten, choke, rain fire or send something out: horns, spore houses, rockets and hives."""
import math

from kit import *  # noqa: F401,F403
from guns import carriage, seed
from hearth import mount
from turrets import ladder, roof, tower

RING = (0, 0.12, 0.3, 0.55)


def waves(m, bone, at, axis, r0, n=3, look='#fff2c4', gap=0.12, arc=1.0):
    """Rings of sound leaving a horn."""
    p, d = Vector(at), Vector(axis).normalized()
    for i in range(n):
        m.ring(bone, p + d * gap * (i + 1), r0 * (1 + 0.45 * i), 0.012 - 0.002 * i, look, axis, 28, 6, glow=1.0, edge=0)


def horn(m, bone, prof, look, loc=(0, 0, 0), axis=X, trim='gold', inside='#2a1a12'):
    """Bell of a horn from (radius, distance) pairs, its rim rolled and its throat dark."""
    m.turn(bone, prof, look, loc, axis, 34)
    r, d = prof[-1]
    p = Vector(loc) + Vector(axis).normalized() * d
    m.ring(bone, p, r, r * 0.07, trim, axis, 34)
    m.turn(bone, [(r * 0.94, 0), (r * 0.5, -d * 0.12), (0, -d * 0.3)], inside, p, axis, 28, edge=0)


# --- what frightens ---------------------------------------------------------------------------

def fear(v):
    return {'fog_horn': fog_horn, 'wailing_siren': wailing_siren, 'pipe_organ': pipe_organ}[v]()


def fog_horn():
    m = Model(1.3, 1.3, dirs=16, fire=RING, end=1.0, seed=151)
    z = m.platform()
    q = mount(m, z, 0.12, 0.34, 'red', 'brass')
    # Pressure tank under the great horn
    m.turn('top', [(0, -0.4), (0.12, -0.37), (0.16, -0.3), (0.16, 0.16), (0.12, 0.23), (0, 0.26)], 'sea', (-0.02, 0, q + 0.17), X, 26)
    for x in (-0.28, 0.12):
        m.hoop('top', (x, 0, q + 0.17), X, 0.16, 0.05, 0.016, 'brass')
        m.box('top', (x, 0, q + 0.02), (0.08, 0.36, 0.09), 'dark')
    m.gauge('top', (-0.1, -0.155, q + 0.22), 0.06, (0, -0.95, 0.3))
    m.pipe('top', [(-0.36, 0, q + 0.2), (-0.5, 0, q + 0.2), (-0.5, 0, q + 0.55), (-0.38, 0, q + 0.55)], 0.04, 'copper')
    for x in (-0.2, 0.14):
        m.beam('top', (x, 0, q + 0.3), (x, 0, q + 0.5), 0.06, 0.05, 'dark', X)
    m.bone('horn', 'top', (0, 0, q + 0.55), (0, -7, 0))
    horn(m, 'horn', [(0.05, -0.42), (0.06, -0.1), (0.1, 0.16), (0.17, 0.36), (0.3, 0.52), (0.36, 0.56)], 'brass')
    for x, r in ((-0.36, 0.054), (-0.12, 0.062), (0.12, 0.096)):
        m.hoop('horn', (x, 0, 0), X, r, 0.045, 0.018, 'gold')
    m.ring('top', (-0.5, 0, q + 0.62), 0.07, 0.016, 'red', Z)
    m.rod('top', (-0.5, 0, q + 0.55), (-0.5, 0, q + 0.62), 0.016, look='dark')
    m.bone('sound', 'horn', (0.56, 0, 0))
    waves(m, 'sound', (0, 0, 0), X, 0.34)
    m.muzzle('horn', (0.6, 0, 0), '', 0)

    def pose(t):
        on = t is not None and t < 0.7
        m.pose('sound', loc=((t or 0) * 0.3, 0, 0), scale=0.75 + (t or 0) * 0.7 if on else 0)
        m.pose('horn', (0, 0 if t is None else keys(t, (0, -4), (0.3, -2), (1, 0)), 0), (-0.05 * fall(t, 0.6) if t is not None else 0, 0, 0))
    m.pose_fn = pose
    m.portrait = ('fire', 0.0)
    return m


def wailing_siren():
    m = Model(1.1, 1.1, dirs=1, fire=(0, 0.08, 0.16, 0.24, 0.32, 0.4), end=0.5, idle=4, idle_time=1.4, seed=152)
    z = m.platform(iron='red')
    H = z + 0.66
    tower(m, z, H, 0.3, 0.16, 'iron', 0.055, 0.026, 2, 'dark')
    ladder(m, 0.0, -0.36, -0.2, z, H, 0.06, 'steel')
    m.box('base', (0, 0, H + 0.02), (0.46, 0.46, 0.045), 'plate')
    for i in range(8):
        a = i / 8 + 0.0625
        m.rod('base', (0.225 * (1.2 if i % 2 else 1.2) * cos(a), 0.27 * sin(a), H + 0.03), (0.27 * cos(a), 0.27 * sin(a), H + 0.13), 0.01, look='steel', seg=7)
    m.ring('base', (0, 0, H + 0.13), 0.27, 0.01, 'steel')
    m.turn('base', [(0.12, H + 0.04), (0.12, H + 0.1), (0.08, H + 0.12)], 'dark', n=20)
    m.bone('head', 'top', (0, 0, H + 0.12))
    m.turn('head', [(0.09, 0), (0.12, 0.03), (0.12, 0.22), (0.08, 0.26)], 'scarlet', n=22)
    for i in range(10):
        a = i / 10
        m.box('head', (0.121 * cos(a), 0.121 * sin(a), 0.125), (0.012, 0.03, 0.15), INK, (0, 0, a * 360), edge=0)
    for s in (1, -1):
        horn(m, 'head', [(0.05, 0.08), (0.07, 0.18), (0.15, 0.32), (0.18, 0.35)], 'white', (0, 0, 0.13), (s, 0, 0.06), 'scarlet')
    m.turn('head', [(0.15, 0.25), (0.13, 0.3), (0.05, 0.36)], 'scarlet', n=22)
    m.turn('head', [(0.05, 0.36), (0.055, 0.44), (0.03, 0.48), (0, 0.49)], '#ff8a4a', n=14, glow=1.0)
    m.bone('beamer', 'head', (0, 0, 0.42))
    for s in (1, -1):
        m.panel('beamer', [(s * 0.05, 0, 0.0), (s * 0.4, 0.07, 0.02), (s * 0.4, -0.07, 0.02)], 0.01, '#ffb07a', glow=0.9, edge=0)
    for x, y in ((0.36, -0.28), (-0.28, -0.36)):
        m.box('base', (x, y, z + 0.09), (0.16, 0.13, 0.18), 'yellow')
        m.gauge('base', (x + 0.082, y, z + 0.11), 0.04, X)
    m.muzzle('head', (0, 0, 0.15), '', 0)

    def pose(t):
        m.pose('head', (0, 0, 20 if t is None else 20 + t / 0.48 * 180))
        m.pose('beamer', scale=0 if t is None else 1)
    m.pose_fn = pose
    m.idle_fn = lambda p: m.pose('head', (0, 0, 20 + p * 180))
    m.portrait = ('fire', 0.0)
    return m


def pipe_organ():
    m = Model(1.6, 1.3, dirs=1, fire=(0, 0.1, 0.25, 0.45), end=0.9, seed=153)
    z = m.platform(stone='marble', iron='gold')
    # Case along the back, its pipes in two towers and a dip between
    m.box('base', (-0.08, 0.2, z + 0.2), (1.16, 0.42, 0.4), 'oak', edge=0.018)
    m.box('base', (-0.08, 0.2, z + 0.42), (1.24, 0.48, 0.05), 'gold')
    n = 11
    m.bone('pipes', 'top')
    for i in range(n):
        x = -0.6 + 1.04 * i / (n - 1)
        u = abs(i - 5) / 5
        h = 0.42 + 0.4 * u ** 1.4
        r = 0.036 + 0.014 * u
        y = 0.06 + 0.1 * (1 - u)
        look = 'silver' if i % 2 else 'gold'
        m.turn('pipes', [(r * 0.35, z + 0.44), (r, z + 0.52), (r, z + 0.5 + h), (r * 0.82, z + 0.5 + h)], look, (x, y, 0), n=16)
        m.box('pipes', (x, y - r, z + 0.585), (r * 0.9, 0.012, 0.045), INK, edge=0)
        m.turn('pipes', [(r * 0.8, 0), (r * 0.8, 0.002)], INK, (x, y, z + 0.501 + h), n=14, edge=0)
        x2 = x + 0.05
        m.turn('pipes', [(r * 0.8, z + 0.44), (r * 0.8, z + 0.34 + h)], 'copper', (x2, y + 0.12, 0), n=12)
    for x in (-0.68, 0.52):  # posts with finials
        m.beam('base', (x, 0.14, z), (x, 0.14, z + 1.18), 0.08, 0.1, 'oak', Y)
        m.turn('base', [(0.05, 0), (0.06, 0.03), (0.03, 0.06), (0.05, 0.1), (0, 0.2)], 'gold', (x, 0.14, z + 1.18), n=14)
    m.beam('base', (-0.68, 0.03, z + 0.72), (0.52, 0.03, z + 0.72), 0.045, 0.04, 'gold')
    # Keyboards, stops, stool and candles in front
    for j in range(2):
        m.box('base', (-0.08, -0.06 - 0.1 * (1 - j), z + 0.3 + 0.06 * j), (0.62, 0.12, 0.05), 'timber')
        m.box('base', (-0.08, -0.07 - 0.1 * (1 - j), z + 0.33 + 0.06 * j), (0.56, 0.09, 0.012), 'skin', edge=0.002)
        for i in range(10):
            m.box('base', (-0.33 + 0.055 * i, -0.05 - 0.1 * (1 - j), z + 0.342 + 0.06 * j), (0.018, 0.05, 0.014), 'black', edge=0.002)
    for s in (-1, 1):
        for h in (0.24, 0.31, 0.38):
            m.turn('base', [(0.018, 0), (0.022, 0.02)], 'gold', (-0.08 + s * 0.42, -0.02, z + h), (0, -1, 0), 10)
        m.turn('base', [(0.028, z + 0.44), (0.028, z + 0.54)], 'skin', (-0.08 + s * 0.5, 0.0, 0), n=10)
        m.tube('base', [(-0.08 + s * 0.5, 0.0, z + 0.54), (-0.075 + s * 0.5, 0.0, z + 0.62)], lambda t: 0.018 * (1 - t) + 0.002, '#ffd070', 0.02, 7, glow=1.4)
    m.box('base', (-0.08, -0.4, z + 0.17), (0.34, 0.15, 0.05), 'cloth')
    for x in (-0.22, 0.06):
        m.beam('base', (x, -0.4, z), (x, -0.4, z + 0.15), 0.05, 0.1, 'oak', X)
    # Coils that make the notes crackle
    for x in (-0.56, 0.4):
        m.rod('base', (x, -0.3, z), (x, -0.3, z + 0.3), 0.03, look='dark')
        m.coil('base', (x, -0.3, z + 0.05), (x, -0.3, z + 0.25), 0.05, 0.012, 'copper')
        m.ball('base', (x, -0.3, z + 0.34), 0.055, 'violet')
    m.bone('notes', 'top')
    for i, x in enumerate((-0.6, -0.39, -0.18, 0.02, 0.23, 0.44)):
        m.bolt_of('notes', (x, 0.05, z + 0.98 + 0.12 * abs(i - 2.5) / 2.5), (x + 0.05 * (-1) ** i, 0.0, z + 1.3 + 0.14 * abs(i - 2.5) / 2.5), 0.013, 0.05, 5, '#f4eaff', '#9a6af0', i)
    m.bolt_of('notes', (-0.56, -0.3, z + 0.36), (0.4, -0.3, z + 0.36), 0.013, 0.07, 9, '#f4eaff', '#9a6af0', 8)
    m.muzzle('top', (-0.08, 0, z + 0.9), '', 0)

    def pose(t):
        m.pose('notes', scale=(1, 1, 1) if t is not None and t < 0.4 else 0)
        m.pose('pipes', loc=(0, 0, 0 if t is None else 0.03 * fall(t, 0.5)))
    m.pose_fn = pose
    m.portrait = ('fire', 0.0)
    return m


# --- what chokes ------------------------------------------------------------------------------

def cloud(v):
    return {'spore_house': spore_house, 'choking_stack': choking_stack, 'miasma_still': miasma_still}[v]()


def shroom(m, bone, at, h, r, cap='scarlet', stem='skin', lean=(0, 0), dots=True):
    x, y, z = at
    top = (x + lean[0], y + lean[1], z + h)
    m.tube(bone, [at, ((x + top[0]) / 2, (y + top[1]) / 2 + 0.01, z + h * 0.5), top], lambda t: r * 0.36 * (1.15 - 0.5 * t), stem, 0.05, 11)
    m.turn(bone, [(r * 0.4, -r * 0.02), (r * 0.94, -r * 0.06), (r, r * 0.06), (r * 0.86, r * 0.36), (r * 0.5, r * 0.62), (0, r * 0.72)], cap, top, (lean[0], lean[1], 1), 20)
    m.turn(bone, [(r * 0.92, -r * 0.055), (r * 0.35, -r * 0.0)], 'sack', top, (lean[0], lean[1], 1), 20, edge=0)
    if dots:
        for i in range(7):
            a, q = i / 7 + 0.03, 0.72 if i % 2 else 0.42
            f = frame((lean[0], lean[1], 1)).to_3x3()
            n = Vector((q * cos(a), q * sin(a), math.sqrt(1 - q * q)))
            p = Vector(top) + f @ Vector((n.x * r * 0.96, n.y * r * 0.96, r * (0.08 + 0.62 * n.z)))
            m.ball(bone, p, (r * 0.13, r * 0.13, r * 0.06), 'white', tuple(math.degrees(k) for k in frame(f @ n).to_euler()), (8, 5))


def puffs(m, bone, spots, look, alpha=0.75):
    for x, y, z, r in spots:
        m.ball(bone, (x, y, z), r, look, seg=(12, 8), glow=0.35, alpha=alpha, pid=NO_INK)


def spore_house():
    m = Model(1.4, 1.4, dirs=1, fire=RING, end=0.9, idle=1, seed=161)
    z = m.platform(iron='rust')
    # Half-timbered hut
    m.masonry('base', (-0.46, 0.22), (-0.26, 0.42), (z, z + 0.1), 'block', 1, 0.2)
    m.box('base', (-0.12, 0.08, z + 0.28), (0.6, 0.6, 0.38), 'sack', edge=0.012)
    for x in (-0.42, 0.18):
        for y in (-0.22, 0.38):
            m.beam('base', (x, y, z + 0.08), (x, y, z + 0.48), 0.065, 0.065, 'timber', X)
    m.beam('base', (-0.42, -0.225, z + 0.1), (-0.12, -0.225, z + 0.46), 0.045, 0.03, 'timber', Y)
    m.beam('base', (0.185, 0.38, z + 0.1), (0.185, 0.1, z + 0.46), 0.045, 0.03, 'timber', X)
    m.box('base', (0.06, -0.225, z + 0.24), (0.17, 0.03, 0.3), 'oak')
    m.ball('base', (0.11, -0.245, z + 0.24), 0.014, 'brass', seg=(8, 6))
    m.box('base', (0.188, -0.05, z + 0.3), (0.02, 0.17, 0.15), '#c8f08a', glow=0.8)
    m.box('base', (0.196, -0.05, z + 0.3), (0.02, 0.02, 0.15), 'timber')
    # The roof is one giant cap, others grow out of the walls and floor
    m.bone('cap', 'top', (-0.12, 0.08, z + 0.46))
    m.turn('cap', [(0.3, -0.03), (0.5, -0.07), (0.54, 0.0), (0.48, 0.18), (0.3, 0.34), (0.1, 0.42), (0, 0.43)], 'red', n=34)
    m.turn('cap', [(0.5, -0.065), (0.28, -0.01)], 'sack', n=34, edge=0)
    for i in range(12):
        a, q = i / 12 * 2.4, (0.44, 0.28, 0.13)[i % 3]
        h = {0.44: 0.22, 0.28: 0.35, 0.13: 0.415}[q]
        s = 0.065 if i % 2 else 0.045
        m.ball('cap', (q * cos(a), q * sin(a), h), (s, s, s * 0.45), 'white', (-55 * q / 0.44 * sin(a), 55 * q / 0.44 * cos(a), 0), (10, 6))
    m.turn('cap', [(0.09, 0.38), (0.075, 0.52), (0.1, 0.54), (0.1, 0.57), (0.06, 0.57)], 'copper', n=16)
    shroom(m, 'base', (0.44, -0.2, z), 0.32, 0.17, 'purple', lean=(0.05, -0.02))
    shroom(m, 'base', (0.3, -0.42, z), 0.19, 0.12, 'yellow', lean=(0.0, -0.03))
    shroom(m, 'base', (0.5, 0.12, z), 0.18, 0.1, 'scarlet')
    shroom(m, 'base', (-0.3, -0.46, z), 0.24, 0.13, 'purple', lean=(-0.03, -0.03))
    shroom(m, 'base', (-0.08, -0.5, z), 0.12, 0.075, 'yellow')
    shroom(m, 'base', (0.2, 0.26, z + 0.24), 0.1, 0.08, 'yellow', lean=(0.09, 0))
    for x, y, r in ((0.36, 0.38, 0.13), (-0.5, -0.24, 0.1), (0.12, -0.34, 0.1)):
        m.patch('base', x, y, z, r, 'moss', 0.02)
    m.bone('puff', 'top', (-0.12, 0.08, z + 1.05))
    puffs(m, 'puff', ((0, 0, 0.02, 0.08), (0.07, -0.03, 0.12, 0.09), (-0.06, 0.02, 0.17, 0.1), (0.03, 0.0, 0.27, 0.08)), '#b8d86a')
    m.muzzle('top', (-0.12, 0.08, z + 1.1), '', 0)

    def pose(t):
        k = 0 if t is None else keys(t, (0, -0.14), (0.12, 0.1), (0.3, -0.04), (0.55, 0.0), (0.9, 0))
        m.pose('cap', scale=(1 - k * 0.5, 1 - k * 0.5, 1 + k))
        m.pose('puff', loc=(0, 0, (t or 0) * 0.4), scale=0.6 + (t or 0) * 1.3 if t is not None and t < 0.5 else 0)
    m.pose_fn = pose
    m.portrait = ('fire', 0.12)
    return m


def choking_stack():
    m = Model(1.4, 1.4, dirs=1, fire=RING, end=1.0, idle=6, idle_time=1.8, seed=162)
    z = m.platform()
    # Tall brick chimney with iron bands, leaning on a furnace house
    n = 9
    for i in range(n):
        r0, r1 = 0.24 - 0.012 * i, 0.24 - 0.012 * (i + 1)
        m.turn('base', [(r0, z + 0.115 * i), (r1 + 0.004, z + 0.115 * (i + 1) - 0.006)], 'cloth' if i % 2 else 'rust', (-0.2, 0.16, 0), n=20, grain=0)
    for h in (0.24, 0.6, 0.96):
        m.hoop('base', (-0.2, 0.16, z + h), Z, 0.243 - 0.104 * h, 0.04, 0.014, 'dark')
    T = z + 0.115 * n
    m.turn('base', [(0.14, T), (0.2, T + 0.05), (0.2, T + 0.11), (0.13, T + 0.11), (0.12, T + 0.02)], 'dark', (-0.2, 0.16, 0), n=22)
    m.masonry('base', (-0.02, 0.5), (-0.3, 0.26), (z, z + 0.34), 'block', 3, 0.18)
    m.box('base', (0.24, -0.02, z + 0.355), (0.6, 0.64, 0.05), 'dark')
    m.turn('base', [(0.2, 0), (0.17, 0.09), (0.09, 0.14), (0, 0.15)], 'iron', (0.24, -0.02, z + 0.38), n=22)
    m.pipe('base', [(0.24, -0.02, z + 0.5), (0.24, -0.02, z + 0.66), (-0.1, 0.12, z + 0.66)], 0.055, 'copper')
    m.box('base', (0.51, -0.02, z + 0.17), (0.04, 0.28, 0.22), 'dark')
    m.box('base', (0.525, -0.02, z + 0.17), (0.02, 0.2, 0.14), '#ff7a24', glow=1.1)
    for y in (-0.08, -0.02, 0.04):
        m.rod('base', (0.54, y, z + 0.09), (0.54, y, z + 0.25), 0.011, look='dark', seg=7)
    m.gauge('base', (0.12, -0.31, z + 0.22), 0.065, (0, -1, 0))
    for x, y, r in ((0.34, -0.44, 0.09), (0.44, -0.4, 0.07), (0.26, -0.5, 0.06), (0.36, -0.42, 0.06), (0.5, -0.46, 0.05)):
        m.ball('base', (x, y, z + r * 0.6), r, 'soot', (30 * r * 100, 20, 0), (7, 5))
    m.box('base', (-0.3, -0.42, z + 0.12), (0.3, 0.2, 0.2), 'timber')
    for i in range(7):
        m.ball('base', (-0.4 + 0.035 * i, -0.42 + 0.05 * (-1) ** i, z + 0.23), 0.055, 'soot', (i * 40, 0, 0), (7, 5))
    m.rod('base', (-0.16, -0.36, z + 0.2), (-0.02, -0.52, z + 0.42), 0.013, look='wood', seg=8)
    ladder(m, -0.2, -0.09, 0.02, z, z + 0.95, 0.055, 'iron')
    m.bone('smoke', 'top', (-0.2, 0.16, T + 0.12))
    puffs(m, 'smoke', ((0, 0, 0.03, 0.09), (0.04, 0, 0.14, 0.1), (-0.02, 0.03, 0.25, 0.09), (0.05, 0.05, 0.35, 0.07)), '#6d6a5a', 0.8)
    m.bone('big', 'top', (-0.2, 0.16, T + 0.12))
    puffs(m, 'big', ((0, 0, 0.05, 0.16), (0.12, -0.04, 0.18, 0.15), (-0.12, 0.03, 0.2, 0.16), (0.02, 0.0, 0.34, 0.16)), '#8a8a4a', 0.85)
    m.muzzle('top', (-0.2, 0.16, T + 0.3), '', 0)

    def pose(t):
        m.pose('big', loc=(0, 0, (t or 0) * 0.2), scale=0.7 + (t or 0) * 0.8 if t is not None and t < 0.5 else 0)
        m.pose('smoke', scale=0.0 if t is not None and t < 0.5 else 0.9)
    m.pose_fn = pose
    m.idle_fn = lambda p: m.pose('smoke', (0, 0, 60 * p), (0, 0, 0.1 * p), 0.8 + 0.3 * math.sin(math.pi * p))
    return m


def miasma_still():
    m = Model(1.2, 1.2, dirs=1, fire=RING, end=0.9, idle=4, idle_time=1.2, seed=163)
    z = m.platform(iron='verdigris')
    # Alembic over a fire
    for i in range(3):
        a = i / 3 + 0.02
        m.beam('base', (-0.16 + 0.27 * cos(a), 0.1 + 0.27 * sin(a), z), (-0.16 + 0.2 * cos(a), 0.1 + 0.2 * sin(a), z + 0.3), 0.045, 0.045, 'dark', X)
    m.ring('base', (-0.16, 0.1, z + 0.27), 0.22, 0.022, 'dark')
    m.bone('fire', 'top', (-0.16, 0.1, z))
    for x, y, h in ((0, 0, 0.24), (0.09, -0.07, 0.17), (-0.09, -0.04, 0.16), (0.02, -0.12, 0.13)):
        m.tube('fire', [(x, y, 0.02), (x + 0.02, y, h * 0.5), (x - 0.01, y, h)], lambda t: 0.055 * (1 - t) + 0.003, '#7af05a', 0.03, 9, glow=1.2)
    for i in range(5):
        a = i / 5
        m.rod('base', (-0.16 + 0.16 * cos(a), 0.1 + 0.16 * sin(a), z + 0.02), (-0.16 - 0.03 * cos(a), 0.1 - 0.03 * sin(a), z + 0.05), 0.024, look='oak')
    m.turn('base', [(0.04, z + 0.24), (0.2, z + 0.3), (0.26, z + 0.42), (0.23, z + 0.56), (0.12, z + 0.68), (0.09, z + 0.76)], 'copper', (-0.16, 0.1, 0), n=30)
    m.hoop('base', (-0.16, 0.1, z + 0.43), Z, 0.26, 0.05, 0.016, 'brass')
    m.rivets('base', [(-0.16 + 0.276 * cos(i / 16), 0.1 + 0.276 * sin(i / 16), z + 0.43) for i in range(16)], 0.012, 'brass', [(cos(i / 16), sin(i / 16), 0) for i in range(16)])
    m.turn('base', [(0.095, z + 0.75), (0.17, z + 0.82), (0.17, z + 0.92), (0.1, z + 1.02), (0, z + 1.04)], 'copper', (-0.16, 0.1, 0), n=26)
    m.tube('base', [(-0.1, 0.06, z + 0.98), (0.12, -0.1, z + 1.06), (0.3, -0.22, z + 0.86), (0.33, -0.24, z + 0.62)], lambda t: 0.05 - 0.022 * t, 'copper', 0.12, 12)
    # Green flask that catches it
    m.turn('base', [(0.13, z), (0.13, z + 0.03), (0.08, z + 0.06), (0.08, z + 0.1)], 'brass', (0.33, -0.24, 0), n=20)
    m.turn('base', [(0.05, z + 0.1), (0.15, z + 0.17), (0.17, z + 0.27), (0.14, z + 0.33)], '#7ae03a', (0.33, -0.24, 0), n=22, glow=0.8)
    m.turn('base', [(0.06, z + 0.09), (0.165, z + 0.16), (0.185, z + 0.28), (0.14, z + 0.4), (0.06, z + 0.48), (0.055, z + 0.6), (0.07, z + 0.62)], '#cfeecc', (0.33, -0.24, 0), n=24, alpha=0.3, rough=0.05)
    for x, y, h, c in ((0.42, 0.22, 0.16, '#b87af0'), (0.32, 0.34, 0.2, '#7ae03a'), (0.46, 0.06, 0.13, '#f0c84a')):
        m.turn('base', [(0.055, z), (0.055, z + h), (0.025, z + h + 0.03), (0.025, z + h + 0.06)], c, (x, y, 0), n=14, glow=0.35, rough=0.15, pid=(0.3, 0.5, x))
        m.turn('base', [(0.028, z + h + 0.06), (0.028, z + h + 0.09)], 'oak', (x, y, 0), n=10)
    m.ball('base', (-0.36, -0.36, z + 0.07), (0.09, 0.08, 0.085), 'bone')
    for s in (1, -1):
        m.ball('base', (-0.33 + 0.03 * s, -0.435 + 0.012 * s, z + 0.075), 0.02, INK, seg=(8, 6), edge=0)
    m.gauge('base', (0.0, -0.07, z + 0.55), 0.055, (0.6, -0.7, 0.3))
    m.bone('fumes', 'top', (0.33, -0.24, z + 0.64))
    puffs(m, 'fumes', ((0, 0, 0.03, 0.07), (0.05, 0, 0.12, 0.09), (-0.05, 0.02, 0.17, 0.09), (0.02, 0, 0.27, 0.08)), '#8fe05a')
    m.muzzle('top', (0.33, -0.24, z + 0.75), '', 0)

    def pose(t):
        m.pose('fumes', loc=(0, 0, (t or 0) * 0.25), scale=0.7 + (t or 0) * 1.2 if t is not None and t < 0.5 else 0)
    m.pose_fn = pose
    m.idle_fn = lambda p: (m.pose('fumes', scale=0), m.pose('fire', (0, 0, 30 * sin(p)), scale=(1, 1, 1 + 0.25 * cos(p))))
    m.portrait = ('fire', 0.12)
    return m


# --- what rains down ----------------------------------------------------------------------------

def firework(m, bone, a, d, L, r, look, tip='gold', stick=True):
    """Rocket from a along d with a stick below it."""
    a, d = Vector(a), Vector(d).normalized()
    m.rod(bone, a, a + d * L, r, look=look, seg=12)
    m.turn(bone, [(r * 1.25, 0), (0, r * 2.8)], tip, a + d * L, d, 12)
    m.hoop(bone, a + d * L * 0.3, d, r, L * 0.12, 0.006, 'white', 14)
    if stick:
        m.rod(bone, a + d * L * 0.6, a - d * L * 0.7, r * 0.22, look='pale', seg=6)


def salvo(v):
    return {'firework_cart': firework_cart, 'rocket_rack': rocket_rack, 'star_battery': star_battery}[v]()


def firework_cart():
    m = Model(1.3, 1.1, dirs=16, fire=(0, 0.1, 0.25, 0.45), end=0.9, seed=171)
    m.kick = (0.05, 0, 0.3)
    z = m.platform()
    # Painted two-wheeled cart
    m.box('top', (-0.05, 0, z + 0.3), (0.72, 0.42, 0.06), 'wood')
    for s in (1, -1):
        m.box('top', (-0.05, s * 0.21, z + 0.4), (0.74, 0.035, 0.2), 'scarlet')
        m.beam('top', (-0.42, s * 0.21, z + 0.5), (0.32, s * 0.21, z + 0.5), 0.05, 0.03, 'gold')
        for x in (-0.3, -0.05, 0.2):
            m.side('top', [(x + 0.07 * (1 if i % 2 == 0 else 0.42) * cos(i / 10 + 0.25), z + 0.4 + 0.07 * (1 if i % 2 == 0 else 0.42) * sin(i / 10 + 0.25)) for i in range(10)][::1], s * 0.232, 0.012, 'gold', edge=0.003)
        m.wheel('top', (0.0, s * 0.3, z + 0.26), 0.26, 0.06, 10, 'gold', 'red')
        m.beam('top', (-0.4, s * 0.15, z + 0.29), (-0.78, s * 0.13, z + 0.16), 0.045, 0.05, 'wood')
    m.rod('top', (0, -0.3, z + 0.26), (0, 0.3, z + 0.26), 0.03, look='dark')
    m.box('top', (0.33, 0, z + 0.4), (0.035, 0.42, 0.2), 'scarlet')
    m.beam('top', (0.28, 0, z), (0.28, 0, z + 0.3), 0.05, 0.05, 'timber', X)
    m.bone('rack', 'top', (0.02, 0, z + 0.34))
    cs = ('sea', 'scarlet', 'green', 'purple', 'yellow')
    k = 0
    for i in range(3):
        for j in range(4):
            m.bone(f'r{k}', 'rack', (-0.24 + 0.2 * i, -0.135 + 0.09 * j, 0.0))
            firework(m, f'r{k}', (0, 0, 0.12), (0.42, 0, 1), 0.24, 0.034, cs[(i * 2 + j) % 5])
            k += 1
    for x in (-0.3, -0.1, 0.1, 0.27):
        m.beam('rack', (x + 0.03, -0.2, 0.2), (x + 0.03, 0.2, 0.2), 0.025, 0.03, 'timber')
    # Paper lanterns on a bow above the back
    m.tube('top', [(-0.4, -0.2, z + 0.5), (-0.42, -0.18, z + 0.92), (-0.42, 0.18, z + 0.92), (-0.4, 0.2, z + 0.5)], 0.018, 'timber', 0.12, 9)
    for y, c in ((-0.11, '#ff8a4a'), (0.0, '#ffd25a'), (0.11, '#ff8a4a')):
        m.ball('top', (-0.42, y, z + 0.82), (0.05, 0.05, 0.06), c, glow=0.8, pid=(0.2, 0.7, 0.3 + y))
    m.bone('blast', 'rack', (0.1, 0, 0.42))
    for i in range(10):
        a = i / 10
        m.crystal('blast', (0.13 * cos(a), 0.13 * sin(a), 0.05 * (i % 3)), 0.02, 0.12, ('#ffe07a', '#ff8a5a', '#8ad0ff')[i % 3], 4, (60 * sin(a), 60 * cos(a), 0), glow=1.4)
    m.muzzle('rack', (0.24, 0, 0.45), 'powder', 0.4)

    def pose(t):
        for i in range(12):
            gone = t is not None and t < 0.5 and i >= 6
            up = 0 if t is None else max(0, 0.1 - t) * 3
            m.pose(f'r{i}', loc=(up * 0.4 * (i >= 6), 0, up * (i >= 6)), scale=0 if gone and t >= 0.1 else 1)
        m.pose('blast', scale=0.6 + t * 4 if t is not None and t < 0.2 else 0)
    m.pose_fn = pose
    return m


def rocket_rack():
    m = Model(1.4, 1.4, dirs=16, fire=(0, 0.12, 0.3), end=0.7, seed=172)
    m.kick = (0.08, 0.01, 0.35)
    z = m.platform()
    q = mount(m, z, 0.12, 0.36, 'olive', 'dark')
    for s in (1, -1):
        m.side('top', [(-0.28, q - 0.01), (0.2, q - 0.01), (0.04, q + 0.3), (-0.08, q + 0.3)], s * 0.32, 0.05, 'olive')
        m.turn('top', [(0.06, 0), (0.06, 0.03), (0.03, 0.045)], 'steel', (-0.02, s * 0.345, q + 0.25), (0, s, 0), 16)
        m.rod('top', (0.18, s * 0.22, q), (0.24, s * 0.22, q + 0.32), 0.028, look='steel')
    m.bone('rack', 'top', (-0.02, 0, q + 0.28), (0, -34, 0))
    m.box('rack', (0.02, 0, -0.06), (0.5, 0.58, 0.05), 'dark')
    for i in range(3):
        for j in range(4):
            y, h = -0.2 + 0.133 * j, 0.03 + 0.135 * i
            m.turn('rack', [(0.058, -0.3), (0.062, -0.28), (0.062, 0.36), (0.05, 0.36), (0.05, 0.3)], 'olive' if (i + j) % 2 else 'iron', (0, y, h), X, 16)
            m.bone(f'r{i}{j}', 'rack', (0.32, y, h))
            m.turn(f'r{i}{j}', [(0.045, -0.1), (0.045, 0.02), (0.03, 0.08), (0, 0.12)], 'scarlet' if (i + j) % 2 else 'white', axis=X, n=12)
    for x in (-0.2, 0.22):
        for y in (-0.275, 0.275):
            m.beam('rack', (x, y, -0.06), (x, y, 0.38), 0.05, 0.03, 'dark', X)
        m.beam('rack', (x, -0.28, 0.385), (x, 0.28, 0.385), 0.05, 0.03, 'dark')
    m.bone('smoke', 'rack', (-0.32, 0, 0.15))
    for y, h, r in ((-0.15, 0.0, 0.1), (0.1, 0.1, 0.12), (0.0, -0.05, 0.1), (0.17, -0.02, 0.08)):
        m.ball('smoke', (-0.05 - r, y, h), r, '#d8cdb8', seg=(12, 8), glow=0.4, alpha=0.75)
        m.turn('smoke', [(0.05, 0), (0.035, 0.08), (0, 0.18)], '#ffb040', (0, y, h), (-1, 0, 0), 10, glow=1.4)
    m.box('base', (0.46, -0.46, z + 0.06), (0.26, 0.16, 0.12), 'timber', (0, 0, 45))
    for d in (-0.04, 0.04):
        m.turn('base', [(0.035, -0.12), (0.035, 0.08), (0, 0.15)], 'scarlet', (0.46 + d, -0.46 + d, z + 0.14), (1, -1, 0), 12)
    m.muzzle('rack', (0.5, 0, 0.16), 'powder', 0.5)

    def pose(t):
        for i in range(3):
            for j in range(4):
                gone = t is not None and (i + j) % 2 == 0
                m.pose(f'r{i}{j}', scale=0 if gone else 1)
        m.pose('smoke', scale=0.8 + t if t is not None and t < 0.28 else 0)
        m.pose('rack', (0, 0 if t is None else 3 * fall(t, 0.5), 0))
    m.pose_fn = pose
    return m


def star_battery():
    m = Model(1.6, 1.6, dirs=16, fire=(0, 0.15, 0.4, 0.8), end=1.3, seed=173)
    m.kick = (0.06, 0.04, 0.5)
    z = m.platform(stone='marble', iron='gold')
    q = m.turntable(0.56, z, 'blued', 'gold', 0.1, 10, 44)
    m.turn('top', [(0.5, q), (0.48, q + 0.05), (0.42, q + 0.07)], 'blued', n=40)
    for i in range(12):
        a = i / 12
        m.ball('top', (0.455 * cos(a), 0.455 * sin(a), q + 0.065), 0.02, 'gold', seg=(8, 6))
    # Three great mortars
    for y, x in ((-0.24, -0.05), (0.24, -0.05), (0.0, 0.12)):
        for s in (1, -1):
            m.side('top', [(x - 0.2, q + 0.05), (x + 0.14, q + 0.05), (x + 0.04, q + 0.28), (x - 0.06, q + 0.28)], y + s * 0.105, 0.03, 'gold')
        n = f'g{y:.2f}'
        m.bone(n, 'top', (x, y, q + 0.24), (0, -62, 0))
        m.barrel(n, [(-0.2, 0.04), (-0.17, 0.09), (0.1, 0.1), (0.32, 0.085), (0.34, 0.11), (0.42, 0.115)], 'blued', 0.072, 0.1)
        for h in (-0.08, 0.1, 0.25):
            m.band(n, h, 0.103 if h < 0.2 else 0.092, 'gold')
        m.bone(f's{n}', n, (0.4, 0, 0))
        m.ball(f's{n}', (0, 0, 0), 0.06, '#ffe9a0', glow=1.2)
        for i in range(6):
            a = i / 6
            m.crystal(f's{n}', (0.03, 0.05 * cos(a), 0.05 * sin(a)), 0.02, 0.1, '#fff3c0', 4, (0, 90, 0) if i % 2 else (60 * cos(a), 60, 0), glow=1.3)
    # Rings of a sky globe behind, and its star
    C = (-0.34, 0, q + 0.62)
    m.beam('top', (-0.36, 0, q + 0.03), (-0.34, 0, q + 0.3), 0.09, 0.09, 'gold', Y)
    for r, ax, look in ((0.32, (1, 0, 0.1), 'gold'), (0.29, (0.2, 1, 0.2), 'silver'), (0.26, (0.3, -0.5, 1), 'gold')):
        m.ring('top', C, r, 0.016, look, ax, 36)
    m.ball('top', C, 0.085, '#ffd86a', glow=1.0)
    for r, a, c in ((0.29, 0.12, 'violet'), (0.32, 0.4, 'orb')):
        m.ball('top', (C[0], C[1] + r * cos(a), C[2] + r * sin(a)), 0.042, c)
    m.gear('top', (-0.44, 0, q + 0.14), 0.15, 'gold', X, 16, 0.03)
    m.muzzle('g0.00', (0.5, 0, 0), 'light', 0.6)

    def pose(t):
        for n in ('g-0.24', 'g0.24', 'g0.00'):
            k = 0 if t is None else fall(t, 0.8)
            m.pose(n, loc=(-0.05 * k, 0, -0.08 * k))
            m.pose(f's{n}', scale=1 if t is None else 1.5 if t < 0.1 else 0 if t < 0.8 else 0.6)
    m.pose_fn = pose
    return m


# --- what flies and runs out ----------------------------------------------------------------------

def swarm(v):
    return {'wasp_hive': wasp_hive, 'bomb_dovecote': bomb_dovecote, 'clockwork_kennel': clockwork_kennel}[v]()


def wasp(m, bone, k=1.0):
    """Iron wasp, its head along +X, its middle at the origin."""
    m.ball(bone, (-0.055 * k, 0, 0), (0.06 * k, 0.036 * k, 0.036 * k), 'yellow')
    for x in (-0.08, -0.05, -0.02):
        m.hoop(bone, (x * k, 0, 0), X, 0.035 * k, 0.012 * k, 0.004 * k, 'black', 14)
    m.ball(bone, (0.015 * k, 0, 0.005 * k), 0.032 * k, 'black')
    m.ball(bone, (0.055 * k, 0, 0.0), 0.026 * k, 'yellow')
    m.turn(bone, [(0.01 * k, 0), (0, 0.05 * k)], 'steel', (-0.112 * k, 0, 0), (-1, 0, -0.2), 7, edge=0)
    for s in (1, -1):
        m.ball(bone, (0.068 * k, s * 0.018 * k, 0.008 * k), 0.012 * k, '#ff5a3a', seg=(7, 5), glow=1.3)
        m.plate(bone, [(0, 0), (-0.07 * k, 0.07 * k), (-0.045 * k, 0.12 * k), (0.02 * k, 0.09 * k)], 0.004, '#dff2f6', (0.01 * k, s * 0.012 * k, 0.03 * k), (s * 24 + (0 if s > 0 else 180), 0, 0), alpha=0.75, edge=0)


def wasp_hive():
    m = Model(1.1, 1.1, dirs=1, fire=(0, 0.1, 0.22), end=0.5, idle=6, idle_time=1.0, seed=181)
    z = m.platform()
    m.turn('base', [(0.2, z), (0.2, z + 0.04), (0.09, z + 0.09), (0.07, z + 0.36)], 'dark', n=6)
    for i in range(3):
        a = i / 3 + 0.1
        m.beam('base', (0.32 * cos(a), 0.32 * sin(a), z), (0.07 * cos(a), 0.07 * sin(a), z + 0.3), 0.05, 0.05, 'iron', X)
        m.box('base', (0.32 * cos(a), 0.32 * sin(a), z + 0.02), (0.1, 0.1, 0.04), 'dark', (0, 0, a * 360))
    # Hive of riveted rings
    H = z + 0.34
    prof = ((0.13, 0.0), (0.24, 0.07), (0.31, 0.18), (0.33, 0.3), (0.3, 0.42), (0.23, 0.53), (0.13, 0.62))
    for i, ((r0, h0), (r1, h1)) in enumerate(zip(prof, prof[1:])):
        m.turn('base', [(r0, H + h0), ((r0 + r1) / 2 + 0.022, H + (h0 + h1) / 2), (r1, H + h1)], ('brass', 'yellow', 'bronze')[i % 3], n=30)
        if i:
            at = [(cos((k + 0.5 * (i % 2)) / 14), sin((k + 0.5 * (i % 2)) / 14)) for k in range(14)]
            m.rivets('base', [((r0 + 0.012) * c, (r0 + 0.012) * s, H + h0) for c, s in at], 0.012, 'dark', [(c, s, 0) for c, s in at])
    m.turn('base', [(0.14, H + 0.61), (0.1, H + 0.67), (0.03, H + 0.7)], 'dark', n=20)
    m.ring('base', (0, 0, H + 0.74), 0.05, 0.015, 'dark', (1, 1, 0))
    for a, h in ((-0.125, 0.26), (-0.02, 0.36), (-0.24, 0.38), (-0.1, 0.12)):  # doors: hexagons glowing amber
        r = 0.33 if 0.2 < h < 0.4 else 0.27
        d = (cos(a), sin(a), 0.0)
        p = (r * cos(a), r * sin(a), H + h)
        m.turn('base', [(0.072, -0.03), (0.072, 0.02), (0.05, 0.02), (0.05, -0.02)], 'dark', p, d, 6)
        m.turn('base', [(0.05, 0), (0.05, 0.004)], '#ffb42a', p, d, 6, glow=0.9, edge=0)
    m.bone('orbit', 'top', (0, 0, H + 0.3))
    for i, (a, r, h) in enumerate(((0.0, 0.46, 0.08), (0.28, 0.43, 0.26), (0.55, 0.47, -0.06), (0.8, 0.42, 0.2))):
        m.bone(f'w{i}', 'orbit', (r * cos(a), r * sin(a), h), (0, 0, a * 360 + 90))
        wasp(m, f'w{i}', 1.15)
    m.muzzle('top', (0.25, -0.25, H + 0.26), '', 0)

    def pose(t):
        for i in range(4):
            m.pose(f'w{i}', scale=1 if t is None else 1.1 + 0.8 * t)
        if t is not None:
            m.pose('orbit', (0, 0, t * 160))
    m.pose_fn = pose
    m.idle_fn = lambda p: (m.pose('orbit', (0, 0, p * 90)), [m.pose(f'w{i}', (0, 0, 0), (0, 0, 0.03 * sin(p + i / 4))) for i in range(4)])
    return m


def pigeon(m, bone, k=1.0, bomb=True, wings=True):
    """Clockwork pigeon, its head along +X."""
    m.ball(bone, (0, 0, 0), (0.085 * k, 0.05 * k, 0.05 * k), 'white', (0, -14, 0))
    m.ball(bone, (0.075 * k, 0, 0.05 * k), 0.034 * k, 'blued')
    m.turn(bone, [(0.011 * k, 0), (0, 0.035 * k)], 'copper', (0.104 * k, 0, 0.048 * k), X, 7, edge=0)
    m.plate(bone, [(0, -0.02 * k), (-0.1 * k, -0.04 * k), (-0.1 * k, 0.04 * k), (0, 0.02 * k)], 0.012 * k, 'blued', (-0.07 * k, 0, -0.01 * k), (0, 10, 0))
    m.hoop(bone, (0.045 * k, 0, 0.025 * k), (1, 0, 0.8), 0.036 * k, 0.014 * k, 0.005, 'brass', 14)
    for s in (1, -1):
        m.ball(bone, (0.09 * k, s * 0.025 * k, 0.058 * k), 0.008 * k, '#ffb03a', seg=(6, 5), glow=1.3)
        if wings:
            m.plate(bone, [(0.045 * k, 0), (0.03 * k, 0.12 * k), (-0.03 * k, 0.19 * k), (-0.07 * k, 0.12 * k), (-0.05 * k, 0)], 0.01 * k, 'white', (0, s * 0.03 * k, 0.025 * k), (s * 26 + (0 if s > 0 else 180), 0, 0))
    if bomb:
        m.ball(bone, (0, 0, -0.085 * k), 0.045 * k, 'black')
        m.rod(bone, (0, 0, -0.05 * k), (0.015 * k, 0, -0.03 * k), 0.007 * k, look='rope', seg=6)
        m.ball(bone, (0.02 * k, 0, -0.03 * k), 0.011 * k, '#ffd05a', seg=(6, 5), glow=1.5)


def bomb_dovecote():
    m = Model(1.2, 1.2, dirs=1, fire=(0, 0.1, 0.25), end=0.6, idle=4, idle_time=1.2, seed=182)
    z = m.platform(stone='marble')
    # Round white tower with pigeonholes and a conical roof
    m.turn('base', [(0.3, z), (0.3, z + 0.07), (0.25, z + 0.1)], 'marble', n=30)
    m.turn('base', [(0.245, z + 0.09), (0.22, z + 0.72)], 'white', n=30, grain=0)
    for h in (0.36, 0.7):
        m.turn('base', [(0.26, z + h), (0.27, z + h + 0.015), (0.26, z + h + 0.035)], 'sea', n=30)
    for j, h in enumerate((0.22, 0.52)):
        for i in range(8):
            a = i / 8 + 0.0625 * j
            r = 0.245 - 0.036 * (h - 0.1)
            p, d = (r * cos(a), r * sin(a), z + h), (cos(a), sin(a), 0)
            m.turn('base', [(0.048, 0), (0.05, 0.012), (0.036, 0.014)], 'brass', p, d, 14)
            m.turn('base', [(0.037, 0), (0.037, 0.008)], INK, p, d, 12, edge=0)
            m.box('base', ((r + 0.035) * cos(a), (r + 0.035) * sin(a), z + h - 0.055), (0.07, 0.08, 0.014), 'oak', (0, 0, a * 360))
    m.turn('base', [(0.35, z + 0.72), (0.34, z + 0.75), (0.2, z + 0.95), (0.05, z + 1.12), (0, z + 1.14)], 'sea', n=12)
    for i in range(12):
        a = i / 12
        m.tube('base', [(0.345 * cos(a), 0.345 * sin(a), z + 0.75), (0.2 * cos(a), 0.2 * sin(a), z + 0.95), (0.05 * cos(a), 0.05 * sin(a), z + 1.12)], 0.01, 'blued', 0.04, 6)
    m.crystal('base', (0, 0, z + 1.18), 0.035, 0.16, 'gold', 4)
    # Birds: two waiting, two on the wing; and the bombs piled ready
    m.bone('sit', 'base')
    m.bone('p0', 'top', (0.36, -0.03, z + 0.55), (0, 0, -20))
    pigeon(m, 'p0', 0.9, wings=False, bomb=False)
    m.bone('p1', 'top', (0.05, -0.36, z + 0.24), (0, 0, -70))
    pigeon(m, 'p1', 0.9, wings=False, bomb=False)
    m.bone('f0', 'top', (0.3, -0.34, z + 0.86), (0, -8, -40))
    pigeon(m, 'f0', 1.15)
    m.bone('f1', 'top', (-0.42, -0.2, z + 0.98), (0, -8, -130))
    pigeon(m, 'f1', 1.05)
    for x, y, h in ((0.42, 0.16, 0.055), (0.42, 0.28, 0.055), (0.33, 0.24, 0.055), (0.39, 0.23, 0.145)):
        m.ball('base', (x, y, z + h), 0.06, 'black')
        m.turn('base', [(0.018, 0), (0.018, 0.02)], 'brass', (x, y, z + h + 0.055), n=9)
    m.box('base', (-0.3, -0.38, z + 0.07), (0.22, 0.17, 0.14), 'timber')
    m.straw('base', (-0.3, -0.38, z + 0.13), Z, 12, 0.07, 0.09)
    m.muzzle('top', (0, 0, z + 0.9), '', 0)

    def pose(t):
        for i, s in ((0, 1), (1, -1)):
            m.pose(f'f{i}', loc=(0, 0, 0) if t is None else (0.25 * t * s, -0.3 * t, 0.35 * t))
            m.pose(f'p{i}', loc=(0, 0, 0 if t is None else 0.05 * abs(math.sin(t * 9))))
    m.pose_fn = pose
    m.idle_fn = lambda p: [m.pose(f'f{i}', (12 * sin(p + i / 2), 0, 0), (0, 0, 0.035 * sin(p + i / 2))) for i in (0, 1)]
    return m


def hound(m, bone, k=1.0, legs=0.0):
    """Clockwork dog, its nose along +X, feet at height 0; `legs` swings them, in degrees."""
    b = lambda *p: tuple(q * k for q in p)
    m.turn(bone, [(0.045 * k, -0.17 * k), (0.075 * k, -0.13 * k), (0.07 * k, 0.0), (0.09 * k, 0.09 * k), (0.06 * k, 0.15 * k)], 'copper', b(0, 0, 0.2), X, 16)
    for x in (-0.1, 0.02):
        m.hoop(bone, b(x, 0, 0.2), X, 0.078 * k, 0.02 * k, 0.007 * k, 'brass', 16)
    m.ball(bone, b(0.19, 0, 0.29), b(0.075, 0.06, 0.06), 'copper')
    m.box(bone, b(0.27, 0, 0.27), b(0.1, 0.06, 0.055), 'brass')
    m.box(bone, b(0.26, 0, 0.225), b(0.09, 0.05, 0.022), 'steel', (0, 12, 0))
    m.ball(bone, b(0.32, 0, 0.295), 0.016 * k, 'black', seg=(8, 6))
    m.tube(bone, [b(-0.16, 0, 0.23), b(-0.24, 0, 0.3), b(-0.26, 0, 0.4)], lambda t: (0.02 - 0.012 * t) * k, 'steel', 0.04, 8)
    for s in (1, -1):
        m.ball(bone, b(0.225, s * 0.045, 0.315), 0.014 * k, '#ff6a3a', seg=(7, 5), glow=1.4)
        m.plate(bone, [b(-0.03, 0)[:2], b(0.03, 0)[:2], b(0.0, 0.08)[:2]], 0.014 * k, 'bronze', b(0.16, s * 0.04, 0.335), (90 - s * 12, 0, 0))
        for x, a in ((0.09, legs), (-0.11, -legs)):
            f = x + 0.16 * math.sin(math.radians(a * s))
            m.tube(bone, [b(x, s * 0.06, 0.18), b((x + f) / 2 - 0.02, s * 0.07, 0.1), b(f, s * 0.065, 0.01)], 0.02 * k, 'steel', 0.03, 8)
            m.ball(bone, b(f + 0.015, s * 0.065, 0.016), b(0.03, 0.022, 0.018), 'dark', seg=(8, 5))
    m.rod(bone, b(-0.02, 0, 0.26), b(-0.02, 0, 0.33), 0.009 * k, look='gold', seg=7)
    for s in (1, -1):
        m.ring(bone, b(-0.02 + s * 0.025, 0, 0.345), 0.022 * k, 0.007 * k, 'gold', Y, 12)


def clockwork_kennel():
    m = Model(1.3, 1.3, dirs=1, fire=(0, 0.12, 0.3), end=0.7, seed=183)
    z = m.platform()
    # Two huts under one roof, doors to the viewer's right
    m.box('base', (-0.16, 0.1, z + 0.22), (0.6, 0.76, 0.44), 'wood', edge=0.014)
    for y in (-0.28, 0.1, 0.48):
        m.beam('base', (0.145, y, z), (0.145, y, z + 0.44), 0.06, 0.06, 'timber', X)
        m.beam('base', (-0.46, y, z), (-0.46, y, z + 0.44), 0.06, 0.06, 'timber', X)
    x0, y0, y1 = -0.16, -0.36, 0.56
    for s in (1, -1):
        m.panel('base', [(x0 + s * 0.42, y0, z + 0.4), (x0 + s * 0.42, y1, z + 0.4), (x0, y1, z + 0.76), (x0, y0, z + 0.76)][::s], 0.035, 'verdigris', 0.14, 0.04, 0.013)
    m.beam('base', (x0, y0 - 0.02, z + 0.775), (x0, y1 + 0.02, z + 0.775), 0.06, 0.05, 'copper')
    m.panel('base', [(x0 - 0.3, -0.285, z + 0.42), (x0 + 0.3, -0.285, z + 0.42), (x0, -0.285, z + 0.7)], 0.035, 'wood')
    m.plate('base', [(-0.1, -0.025), (0.1, -0.025), (0.1, 0.025), (-0.1, 0.025)], 0.02, 'bone', (x0, -0.312, z + 0.52), (90, 0, 0))
    for s in (1, -1):
        for h in (-0.025, 0.025):
            m.ball('base', (x0 + s * 0.105, -0.315, z + 0.52 + h), 0.03, 'bone', seg=(8, 6))
    for y in (-0.09, 0.29):
        m.plate('base', [(-0.12, -0.18), (0.12, -0.18), (0.12, 0.05), (0.08, 0.13), (0, 0.17), (-0.08, 0.13), (-0.12, 0.05)], 0.02, INK, (0.147, y, z + 0.2), (90, 0, 90), edge=0)
        m.tube('base', [(0.158, y - 0.13, z + 0.01), (0.158, y - 0.13, z + 0.25), (0.158, y, z + 0.38), (0.158, y + 0.13, z + 0.25), (0.158, y + 0.13, z + 0.01)], 0.022, 'brass', 0.1, 9)
    m.gear('base', (x0, -0.31, z + 0.25), 0.13, 'brass', (0, -1, 0), 14, 0.026)
    m.gear('base', (x0 + 0.17, -0.31, z + 0.16), 0.08, 'copper', (0, -1, 0), 10, 0.026)
    m.bone('d0', 'top', (0.36, -0.12, z), (0, 0, -8))
    hound(m, 'd0', 0.95, 12)
    m.bone('d1', 'top', (0.12, 0.29, z))
    hound(m, 'd1', 0.95)
    m.turn('base', [(0.09, z), (0.11, z + 0.05), (0.095, z + 0.05)], 'steel', (0.46, 0.26, 0), n=18)
    for i in range(6):
        m.ball('base', (0.46 + 0.05 * cos(i / 6), 0.26 + 0.05 * sin(i / 6), z + 0.05), 0.026, 'gold', seg=(7, 5))
    m.chain('base', [(0.15, -0.3, z + 0.06), (0.3, -0.38, z + 0.03), (0.42, -0.34, z + 0.03)], 0.05, 0.011, 'dark')
    m.muzzle('top', (0.45, -0.1, z + 0.2), '', 0)

    def pose(t):
        k = 0 if t is None else keys(t, (0, 0.06), (0.12, 0.2), (0.3, 0.1), (0.7, 0))
        h = 0 if t is None else 0.12 * max(0, math.sin(t / 0.3 * math.pi)) if t < 0.3 else 0
        m.pose('d0', (0, -k * 60, 0), (k, 0, h))
        m.pose('d1', (0, 0, 0), (k * 0.9, 0, h * 0.5))
    m.pose_fn = pose
    return m

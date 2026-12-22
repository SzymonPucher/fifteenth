"""Machines that stand on the road: walls, spikes, gates, decoys and mine layers.

The attackers come along +X, so a barrier's teeth point to -X. Barriers have one picture per road heading; those that
answer a blow (spikes, floodgate, bell) keep the moving part on 'top' and play it as a shot."""
import math

from kit import *  # noqa: F401,F403
from guns import seed
from engines import bell_shape, swing

HALF = 0.6  # reach of a barrier from the middle of the road


def pad(m, x, y):
    m.ground(octagon(x * 2, y * 2, min(x, y) * 0.35))


# --- walls -------------------------------------------------------------------------

def cross(m, x, y0, y1, z0, z1, s):
    """Crossed iron laths with a boss, on the face of a wall."""
    for a, b in ((z0, z1), (z1, z0)):
        m.beam('base', (x, y0, a), (x, y1, b), 0.042, 0.02, 'iron', X, edge=0.006)
        m.rivets('base', [(x + s * 0.011, y0 + (y1 - y0) * k, a + (b - a) * k) for k in (0.12, 0.3, 0.7, 0.88)], 0.012, 'steel', (s, 0, 0))
    m.box('base', (x + s * 0.008, (y0 + y1) / 2, (z0 + z1) / 2), (0.03, 0.07, 0.07), 'iron', (45, 0, 0))
    m.rivets('base', [(x + s * 0.023, (y0 + y1) / 2, (z0 + z1) / 2)], 0.018, 'steel', (s, 0, 0))


def wall(v):
    m = Model(0.7, 0.7, headings=4, seed=seed(v))
    E = HALF
    if v == 'palisade':
        pad(m, 0.24, E)
        n = 9
        for i in range(n):
            y = -E + 0.07 + i * (2 * E - 0.14) / (n - 1)
            h, q, lean = 0.58 + m.rnd.uniform(-0.05, 0.07), 0.071 + m.rnd.uniform(-0.005, 0.006), m.rnd.uniform(-0.02, 0.02)
            m.rod('base', (0, y, 0), (lean, y, h), q, q * 0.96, ('wood', 'oak', 'wood')[i % 3], 12)
            m.rod('base', (lean, y, h - 0.004), (lean - 0.02, y, h + 0.17), q * 0.95, 0.004, 'pale', 9, edge=0.008)
        for h in (0.19, 0.45):
            for x in (-0.095, 0.095):
                m.beam('base', (x, -E, h), (x, E, h + 0.015), 0.05, 0.06, 'oak')
            for i in range(0, n, 2):
                y = -E + 0.07 + i * (2 * E - 0.14) / (n - 1)
                for d in (-0.014, 0.014):
                    m.rim('base', [(-0.135, -0.05), (0.135, -0.05), (0.135, 0.05), (-0.135, 0.05)], [(-0.118, -0.036), (0.118, -0.036), (0.118, 0.036), (-0.118, 0.036)], 0.021, 'rope', (0, y + d, h + 0.007), (90, 0, 0), edge=0.007)
        for y in (-0.38, 0.0, 0.38):
            m.beam('base', (0.38, y, 0.0), (0.1, y, 0.42), 0.07, 0.06, 'wood', Y)
            m.rod('base', (0.36, y, 0), (0.36, y, 0.13), 0.026, look='oak', seg=9)
        for y in (-0.46, -0.2, 0.18, 0.44):  # earth thrown up along the foot
            m.patch('base', -0.1, y, 0.0, 0.13, 'leather', 0.03, 0.8)
        return m
    if v == 'iron_bulwark':
        pad(m, 0.28, E)
        for y, x in ((-0.4, 0.0), (0.0, -0.035), (0.4, 0.0)):
            for s in (1, -1):
                f = [(x + s * 0.035, y - s * 0.2, 0.04), (x + s * 0.035, y + s * 0.2, 0.04), (x + s * 0.035 + 0.02, y + s * 0.2, 0.68), (x + s * 0.035 + 0.02, y - s * 0.2, 0.68)]
                m.panel('base', f, 0.034, 'plate' if s > 0 or y else 'rust', 0.13, 0.034, 0.014)
        for h, w in ((0.05, 0.2), (0.35, 0.13), (0.68, 0.17)):
            m.box('base', (0.0, 0, h), (w, 2 * E + 0.02, 0.075), 'dark', edge=0.012)
            for s in (1, -1):
                m.rivets('base', [(s * w / 2, -E + 0.08 + i * (2 * E - 0.16) / 8, h) for i in range(9)], 0.015, 'steel', (s, 0, 0))
        for y in (-E + 0.03, E - 0.03, -0.2, 0.2):
            m.box('base', (0.005, y, 0.36), (0.13, 0.055, 0.68), 'iron')
            m.spear('base', (0.005, y, 0.72), Z, 0.06, 0.13)
        for y in (-0.4, 0.0, 0.4):  # props behind, spikes in front
            m.beam('base', (0.42, y, 0.02), (0.07, y, 0.5), 0.065, 0.05, 'dark', Y)
            m.box('base', (0.42, y, 0.025), (0.13, 0.13, 0.05), 'iron')
            m.bolt('base', (0.45, y, 0.05), 0.026)
            for h in (0.22, 0.52):
                m.turn('base', [(0.045, 0), (0.05, 0.015), (0.03, 0.03), (0, 0.17)], 'steel', (-0.06 if y else -0.095, y, h), (-1, 0, 0), 8)
        return m
    pad(m, 0.25, E + 0.02)
    if v == 'stone_wall':
        H = 0.56
        m.masonry('base', (-0.21, 0.21), (-E - 0.01, E + 0.01), (0, 0.13), 'rim', 1, 0.24)
        m.masonry('base', (-0.155, 0.155), (-E + 0.02, E - 0.02), (0.13, H), 'rim', 3, 0.22)
        m.box('base', (0, 0, H + 0.025), (0.38, 2 * E - 0.0, 0.055), 'paving', edge=0.014)
        for y in (-0.45, -0.15, 0.15, 0.45):  # battlements
            m.masonry('base', (-0.15, 0.15), (y - 0.095, y + 0.095), (H + 0.05, H + 0.2), 'rim', 1, 0.3)
            m.box('base', (0, y, H + 0.215), (0.34, 0.215, 0.035), 'paving', edge=0.012)
        for y in (-0.4, 0.0, 0.4):  # buttresses either side
            for s in (1, -1):
                m.side('base', [(s * 0.14, 0.12), (s * 0.27, 0.12), (s * 0.25, 0.3), (s * 0.18, 0.43), (s * 0.14, 0.43)][::s], y, 0.13, 'paving', edge=0.014)
        for y in (-0.2, 0.2):  # arrow slits
            for s in (1, -1):
                m.box('base', (s * 0.157, y, 0.36), (0.012, 0.07, 0.2), 'paving')
                m.box('base', (s * 0.163, y, 0.36), (0.008, 0.024, 0.15), INK, edge=0)
        return m
    H = 0.58
    m.masonry('base', (-0.2, 0.2), (-E - 0.01, E + 0.01), (0, 0.105), 'block', 1, 0.2)
    m.masonry('base', (-0.14, 0.14), (-E + 0.03, E - 0.03), (0.105, H), 'block', 5, 0.19)
    ys = (-0.42, 0.0, 0.42)
    for s in (1, -1):
        x = s * 0.152
        m.beam('base', (x + s * 0.008, -E - 0.005, H - 0.15), (x + s * 0.008, E + 0.005, H - 0.15), 0.035, 0.075, 'wood')
        m.rivets('base', [(x + s * 0.026, y, H - 0.15) for y in (-0.55, -0.32, -0.1, 0.1, 0.32, 0.55)], 0.013, 'steel', (s, 0, 0))
        for y in ys:
            m.beam('base', (x + s * 0.006, y, 0.1), (x + s * 0.006, y, H - 0.18), 0.035, 0.085, 'wood', Y)
            m.rivets('base', [(x + s * 0.025, y, h) for h in (0.25, 0.34)], 0.013, 'steel', (s, 0, 0))
            m.box('base', (x + s * 0.045, y, 0.065), (0.11, 0.115, 0.13), 'iron')
            m.rivets('base', [(x + s * 0.1, y, 0.07)], 0.02, 'steel', (s, 0, 0))
            m.panel('base', [(x + s * 0.08, y - s * 0.043, 0.13), (x + s * 0.08, y + s * 0.043, 0.13), (x + s * 0.034, y + s * 0.036, 0.26), (x + s * 0.034, y - s * 0.036, 0.26)], 0.03, 'iron')
            m.rivets('base', [(x + s * 0.062, y, 0.19)], 0.014, 'steel', (s, 0, 0.35))
        for a, b in zip(ys, ys[1:]):
            cross(m, x + s * 0.004, a + 0.055, b - 0.055, 0.14, H - 0.2, s)
    for y in ys:  # iron straps over the top
        for s in (1, -1):
            m.box('base', (s * 0.17, y, H - 0.09), (0.045, 0.12, 0.2), 'iron')
            m.turn('base', [(0.032, 0), (0.034, 0.01), (0, 0.075)], 'steel', (s * 0.192, y, H - 0.09), (s, 0, 0), 8)
        m.box('base', (0, y, H + 0.015), (0.385, 0.12, 0.045), 'iron')
        for x in (-0.09, 0.09):
            m.turn('base', [(0.032, 0), (0.034, 0.01), (0, 0.085)], 'steel', (x, y, H + 0.035), Z, 8)
    for y in (-E - 0.004, E + 0.004):
        m.beam('base', (-0.17, y, H - 0.15), (0.17, y, H - 0.15), 0.03, 0.075, 'wood')
    return m


# --- spikes -------------------------------------------------------------------------

def spiked(v):
    wheel = v == 'blade_wheel'
    m = Model(0.7, 0.7, headings=4, fire=(0, 0.08, 0.2), end=0.34, idle=5 if wheel else 1, idle_time=0.22 if wheel else 0, seed=seed(v))
    pad(m, 0.27, HALF)
    if wheel:
        A = 0.42
        for y in (-0.53, 0.53):
            for x in (-0.24, 0.24):
                m.beam('base', (x, y, 0.02), (x * 0.08, y, A), 0.07, 0.065, 'wood', Y)
                m.box('base', (x, y, 0.03), (0.12, 0.1, 0.06), 'iron')
            m.beam('base', (-0.15, y, 0.17), (0.15, y, 0.17), 0.045, 0.05, 'wood')
            m.box('base', (0, y, A), (0.13, 0.095, 0.13), 'iron')
            m.turn('base', [(0.045, 0), (0.045, 0.03), (0.025, 0.045), (0, 0.05)], 'brass', (0, y + math.copysign(0.047, y), A), (0, math.copysign(1, y), 0), 16)
        for x in (-0.24, 0.24):
            m.beam('base', (x, -0.53, 0.04), (x, 0.53, 0.04), 0.055, 0.055, 'wood')
        m.gear('base', (0.13, -0.6, 0.27), 0.1, 'brass', Y, 14, 0.03)
        m.bone('spin', 'top', (0, 0, A))
        m.rod('spin', (0, -0.5, 0), (0, 0.5, 0), 0.034, look='dark')
        for j, y in enumerate((-0.33, -0.11, 0.11, 0.33)):
            n = 5
            pts = []
            for i in range(n):  # hooked blades
                a = i / n + 0.05 * j
                pts += [(0.15 * cos(a - 0.07), 0.15 * sin(a - 0.07)), (0.24 * cos(a - 0.045), 0.24 * sin(a - 0.045)), (0.385 * cos(a - 0.075), 0.385 * sin(a - 0.075)), (0.31 * cos(a + 0.0), 0.31 * sin(a + 0.0)), (0.2 * cos(a + 0.055), 0.2 * sin(a + 0.055))]
            m.plate('spin', pts, 0.036, 'steel' if j % 2 else 'plate', (0, y, 0), (90, 0, 0), edge=0.01)
            m.turn('spin', [(0.115, -0.03), (0.115, 0.03)], 'rust', (0, y, 0), Y, 20)
            m.turn('spin', [(0.06, -0.045), (0.06, 0.045)], 'iron', (0, y, 0), Y, 14)

        def idle(p):
            m.pose('spin', (0, -72 * p, 0))

        def pose(t):
            k = fall(t, 0.3)
            m.pose('spin', (0, 0 if t is None else -30 - 500 * t, 0), (-0.03 * k, 0, 0), 1 + 0.08 * k)
        m.pose_fn, m.idle_fn = pose, idle
        return m
    m.bone('teeth', 'top')
    if v == 'caltrop_fence':
        for y in (-0.55, 0.0, 0.55):
            m.beam('base', (0.17, y, 0), (0.17, y, 0.42), 0.075, 0.075, 'wood', X)
            m.box('base', (0.17, y, 0.4), (0.095, 0.095, 0.04), 'iron')
            m.spear('base', (0.17, y, 0.44), Z, 0.05, 0.1)
            m.beam('base', (0.38, y, 0.0), (0.19, y, 0.3), 0.05, 0.045, 'wood', Y)
        for y0 in (-0.55, 0.0):
            for q in (0.33, 0.19):  # barbed chain between the posts
                pts = [(0.135, y0 + 0.55 * i / 6, q - 0.05 * math.sin(math.pi * i / 6)) for i in range(7)]
                m.chain('base', pts, 0.036, 0.0085, 'dark')
        for x, y, r in ((-0.1, -0.4, 0.17), (-0.0, -0.06, 0.18), (-0.12, 0.3, 0.17), (-0.3, -0.16, 0.14), (-0.28, 0.5, 0.13), (0.04, 0.5, 0.12), (0.05, -0.56, 0.12), (-0.3, 0.12, 0.12), (-0.28, -0.52, 0.12)):
            o = m.rnd.random()
            c = Vector((x, y, r * 0.6))
            for i in range(3):
                a = o + i / 3
                m.rod('teeth', c, (x + r * cos(a), y + r * sin(a), 0.01), r * 0.23, 0.004, 'steel', 6, edge=0.007)
            m.rod('teeth', c, (x, y, r * 1.7), r * 0.23, 0.004, 'steel', 6, edge=0.007)
            m.ball('teeth', c, r * 0.29, 'rust', seg=(10, 7))
    elif v == 'thornrow':
        m.beam('base', (0.05, -HALF, 0.07), (0.05, HALF, 0.07), 0.36, 0.13, 'wood')
        for y in (-0.5, 0.0, 0.5):
            m.box('base', (0.05, y, 0.075), (0.39, 0.085, 0.15), 'iron')
            m.rivets('base', [(x, y, 0.15) for x in (-0.08, 0.18)] , 0.018, 'steel')
            m.rivets('base', [(0.246, y, 0.08)], 0.018, 'steel', X)
        for r, (x, lean, L) in enumerate(((-0.1, -0.32, 0.4), (0.03, -0.2, 0.56), (0.16, -0.02, 0.46))):
            n = 7 - r % 2
            for i in range(n):
                y = (-0.53 + i * 1.06 / (n - 1)) if r % 2 == 0 else (-0.45 + i * 0.9 / (n - 1))
                j = m.rnd.uniform(-0.03, 0.03)
                a, b = Vector((x, y, 0.12)), Vector((x + lean + j, y * 1.03 + j, 0.12 + L + j))
                m.rod('teeth', a, b, 0.043, 0.003, ('steel', 'iron', 'rust')[(i + r) % 3], 8, edge=0.009)
                m.turn('teeth', [(0.055, 0), (0.05, 0.03), (0.036, 0.04)], 'dark', a, b - a, 10)
    else:
        C = 0.33
        # Crossed timbers with iron points at both ends and between them
        for y in (-0.42, 0.42):
            for s in (1, -1):
                a, b = Vector((-s * 0.3, y + s * 0.036, 0.0)), Vector((s * 0.26, y + s * 0.036, 0.62))
                m.beam('base', a, b, 0.078, 0.085, 'wood', Y)
                m.spear('base', b, b - a, 0.062, 0.19)
                m.box('base', a + (b - a) * 0.3, (0.12, 0.088, 0.075), 'iron', (0, -math.degrees(math.atan2(0.62, s * 0.56)), 0))
        for x, h, w in ((0.0, C, 0.075), (0.16, 0.18, 0.05), (-0.16, 0.18, 0.05), (0.14, 0.5, 0.045), (-0.14, 0.5, 0.045)):
            m.beam('base', (x, -0.55, h), (x, 0.55, h), w, w, 'wood')
            for s in (1, -1):
                m.spear('base', (x, s * 0.55, h), (0, s, 0), w * 0.8, 0.11 if w < 0.07 else 0.15)
        for i, y in enumerate((-0.24, -0.08, 0.08, 0.24)):
            for s in ((1, -1) if i % 2 else (-1, 1)):
                a, b = Vector((-s * 0.25, y + s * 0.02, 0.05)), Vector((s * 0.29, y + s * 0.02, 0.62 if s < 0 else 0.56))
                iron = (s > 0) == bool(i % 2)
                m.beam('teeth', a, b, 0.034, 0.034, 'iron' if iron else 'wood', Y)
                m.spear('teeth', b, b - a, 0.032, 0.14)
                m.spear('teeth', a, a - b, 0.03, 0.07)
            m.hoop('teeth', (0, y, C), Y, 0.05, 0.075, 0.012, 'dark', 12)

    def pose(t):
        k = fall(t, 0.34)
        m.pose('teeth', loc=(-0.11 * k, 0, 0.04 * k))
    m.pose_fn = pose
    return m


# --- gates ----------------------------------------------------------------------------

def pillar(m, y, H, w=0.115, look='block', chain=True, cap=True):
    """Stone gatepost with plinth and capstone, a ring and chain on both faces."""
    m.masonry('base', (-w - 0.035, w + 0.035), (y - w - 0.03, y + w + 0.03), (0, 0.13), look, 1, 0.18)
    m.masonry('base', (-w, w), (y - w, y + w), (0.13, H), look, round((H - 0.13) / 0.115), 0.17)
    m.box('base', (0, y, H + 0.01), (w * 2 + 0.03, w * 2 + 0.03, 0.03), look, edge=0.01)
    if cap:
        m.masonry('base', (-w - 0.035, w + 0.035), (y - w - 0.035, y + w + 0.035), (H + 0.02, H + 0.115), look, 1, 0.18)
        m.turn('base', [(w * 1.86, 0), (w * 1.2, 0.045), (0, 0.055)], look, (0, y, H + 0.105), Z, 4, spin=45, edge=0.016)
    if chain:
        for s in (1, -1):
            x = s * (w + 0.008)
            m.box('base', (x, y, H - 0.16), (0.02, 0.085, 0.13), 'iron')
            m.tube('base', [(x, y, H - 0.13), (x + s * 0.04, y, H - 0.14), (x + s * 0.04, y, H - 0.2)], 0.013, 'dark', 0.02, 7)
            m.chain('base', [(x + s * 0.035, y, H - 0.19), (x + s * 0.02, y, H - 0.42)], 0.04, 0.0095, 'dark')
            m.ring('base', (x + s * 0.022, y, H - 0.46), 0.038, 0.011, 'dark', (s, 0, 0), 16)


def grate(m, bone, z0, z1, wide, look='dark', nx=6, nz=5, r=0.0155, point=0.09, arch=0.0):
    """Barred portcullis across the road with spear points below."""
    for i in range(nx):
        y = -wide + 2 * wide * (i + 0.5) / nx
        top = z1 + arch * (1 - (y / wide) ** 2)
        m.beam(bone, (0, y, z0), (0, y, top), r * 2, r * 2, look, X, edge=0.006)
        m.spear(bone, (0, y, z0), (0, 0, -1), r * 2.1, point, 'iron')
    for j in range(nz):
        h = z0 + 0.03 + (z1 - z0 - 0.04) * j / (nz - 1)
        m.beam(bone, (-r * 1.4, -wide, h), (-r * 1.4, wide, h), r * 1.6, r * 1.9, look, edge=0.005)
        m.rivets(bone, [(r * 1.0, -wide + 2 * wide * (i + 0.5) / nx, h) for i in range(nx)], 0.0105, 'iron', X)


def gate(v):
    flood, ring, heavy = v == 'sluice_gate', v == 'bell_gate', v == 'portcullis'
    k = dict(fire=(0, 0.1, 0.22, 0.38), end=0.6) if flood else dict(fire=(0, 0.1, 0.2, 0.32, 0.46), end=0.7) if ring else {}
    m = Model(0.7, 0.7, headings=4, seed=seed(v), **k)
    pad(m, 0.22, HALF + 0.06)
    P = 0.52
    if heavy:
        # Gatehouse: grey stone, a battlemented lintel and thick iron teeth
        for y in (-P, P):
            m.masonry('base', (-0.18, 0.18), (y - 0.15, y + 0.15), (0, 0.14), 'rim', 1, 0.2)
            m.masonry('base', (-0.14, 0.14), (y - 0.12, y + 0.12), (0.14, 0.8), 'rim', 5, 0.19)
        m.masonry('base', (-0.155, 0.155), (-P - 0.13, P + 0.13), (0.8, 0.94), 'rim', 1, 0.2)
        m.box('base', (0, 0, 0.955), (0.37, 2 * P + 0.32, 0.035), 'paving', edge=0.012)
        for y in (-0.55, -0.275, 0.0, 0.275, 0.55):
            m.box('base', (0, y, 1.02), (0.3, 0.15, 0.1), 'rim', edge=0.018)
        for y in (-0.31, 0.31):  # corbels under the lintel
            m.fin('base', [(0, 0), (0.0, 0.17), (0.12, 0.17)], 0.25 if y < 0 else 0.75, 0.24, 'paving', (0, math.copysign(0.4, y), 0.63))
        grate(m, 'base', 0.12, 0.8, 0.4, 'iron', 5, 4, 0.024, 0.13)
        for s in (1, -1):
            for y in (-0.2, 0.2):
                m.chain('base', [(s * 0.035, y, 0.8), (s * 0.035, y, 0.55)], 0.045, 0.0105, 'dark')
            for y in (-P, P):  # shields of iron on the towers
                m.box('base', (s * 0.146, y, 0.55), (0.02, 0.1, 0.12), 'iron')
                m.bolt('base', (s * 0.156, y, 0.55), 0.032, 'steel', (s, 0, 0))
        return m
    if flood:
        H = 0.84
        for y in (-P, P):
            m.masonry('base', (-0.17, 0.17), (y - 0.14, y + 0.14), (0, 0.16), 'rim', 1, 0.2)
            m.beam('base', (0, y, 0.1), (0, y, H), 0.13, 0.13, 'oak', X)
            for h in (0.24, H - 0.02):
                m.box('base', (0, y, h), (0.155, 0.155, 0.075), 'verdigris')
                m.rivets('base', [(0.078, y + d, h) for d in (-0.045, 0.045)] + [(-0.078, y + d, h) for d in (-0.045, 0.045)], 0.014, 'brass', [X, X, (-1, 0, 0), (-1, 0, 0)])
            m.beam('base', (0.36, y, 0.0), (0.05, y, 0.5), 0.07, 0.065, 'oak', Y)
        m.beam('base', (0, -P - 0.09, H + 0.05), (0, P + 0.09, H + 0.05), 0.12, 0.09, 'oak')
        for y in (-0.36, 0.36):
            m.box('base', (0.0, y, H + 0.05), (0.14, 0.06, 0.11), 'verdigris')
        # Screw with its hand wheel, turned by gears
        m.box('base', (0, 0, H + 0.12), (0.13, 0.17, 0.06), 'verdigris')
        c = (0, 0, H + 0.2)
        m.ring('base', c, 0.16, 0.017, 'brass', Z, 32)
        for i in range(6):
            m.rod('base', c, (0.16 * cos(i / 6), 0.16 * sin(i / 6), c[2]), 0.0105, look='brass', seg=8)
        m.turn('base', [(0.036, -0.06), (0.036, 0.02), (0.02, 0.035)], 'brass', c, Z, 16)
        m.gear('base', (0.075, 0.24, H + 0.02), 0.09, 'brass', X, 14, 0.026)
        m.gear('base', (-0.075, 0.24, H + 0.02), 0.09, 'brass', X, 14, 0.026)
        m.bone('board', 'top')
        for i in range(6):
            m.box('board', (0, -0.355 + i * 0.142, 0.32), (0.06, 0.138, 0.6), 'wood', edge=0.008)
        for s in (1, -1):
            for h in (0.13, 0.5):
                m.box('board', (s * 0.036, 0, h), (0.022, 0.86, 0.06), 'verdigris')
                m.rivets('board', [(s * 0.048, -0.355 + i * 0.142, h) for i in range(6)], 0.013, 'brass', (s, 0, 0))
            m.beam('board', (s * 0.036, -0.4, 0.15), (s * 0.036, 0.4, 0.48), 0.05, 0.02, 'verdigris', X)
        m.rod('board', (0, 0, 0.6), (0, 0, H + 0.26), 0.022, look='steel', seg=12)
        # The flood that bursts out under the board
        m.bone('water', 'top')
        for i in range(9):
            y = -0.42 + i * 0.105
            r = 0.085 + 0.03 * ((i * 7) % 3)
            m.ball('water', (-0.1, y, r * 0.55), (r * 1.6, r * 0.9, r * 0.75), 'water', (0, -12, 0), (14, 9))
            m.ball('water', (-0.27 - r * 0.5, y + 0.02, r * 0.45), (r * 0.9, r * 0.7, r * 0.62), 'frost', seg=(11, 7))
            m.ball('water', (-0.36 - 0.05 * (i % 3), y, 0.09 + 0.05 * (i % 2)), r * 0.2, 'frost', seg=(8, 6))

        def pose(t):
            m.pose('board', loc=(0, 0, keys(t, (0, 0.17), (0.1, 0.24), (0.32, 0.24), (0.6, 0.0)) if t is not None else 0))
            m.pose('water', loc=(0 if t is None else -0.3 * t, 0, 0), scale=(0.75, 1.0, 1.08, 0.6)[min(3, round(t / 0.11))] if t is not None and t < 0.45 else 0)
        m.pose_fn = pose
        return m
    H = 0.8
    for y in (-P, P):
        pillar(m, y, H)
    W = 0.4
    if ring:
        # Timber doors under an iron arch with the bell in it
        for s in (1, -1):
            for i in range(3):
                y = s * (0.07 + i * 0.125)
                m.box('base', (0, y, 0.29 + 0.012 * i), (0.055, 0.12, 0.52 - 0.02 * i), 'wood' if i % 2 else 'oak', edge=0.009)
            for x in (0.034, -0.034):
                for h in (0.14, 0.44):
                    m.box('base', (x, s * 0.2, h), (0.02, 0.38, 0.05), 'iron')
                    m.rivets('base', [(x * 1.32, s * (0.07 + i * 0.125), h) for i in range(3)], 0.0135, 'steel', (math.copysign(1, x), 0, 0))
                m.beam('base', (x, s * 0.03, 0.16), (x, s * 0.37, 0.42), 0.04, 0.016, 'iron', X)
        for x in (-0.05, 0.05):
            m._sweep('base', [Vector((x, W * math.cos(math.pi * i / 16) * -1, 0.72 + 0.36 * math.sin(math.pi * i / 16))) for i in range(17)], 0.021, 'dark', 9)
        for i in range(1, 8):
            a = math.pi * i / 8
            m.rod('base', (-0.05, -W * math.cos(a), 0.72 + 0.36 * math.sin(a)), (0.05, -W * math.cos(a), 0.72 + 0.36 * math.sin(a)), 0.013, look='iron', seg=8)
        m.box('base', (0, 0, 1.06), (0.13, 0.08, 0.06), 'iron')
        m.bone('bell', 'top', (0, 0, 1.03))
        bell_shape(m, 'bell', 0.185, 'brass')

        def pose(t):
            m.pose('bell', (0, swing(t, 32, 0.4, 0, 0.7), 0))
        m.pose_fn = pose
        return m
    # Barred gate under a double arch with the gears that raise it
    grate(m, 'base', 0.13, 0.6, W, 'dark', 6, 5, 0.015, 0.1, 0.12)
    for x in (-0.055, 0.055):
        for h, w in ((0.0, 0.02), (-0.13, 0.015)):
            m._sweep('base', [Vector((x, -W * math.cos(math.pi * i / 14), 0.7 + h + 0.24 * math.sin(math.pi * i / 14))) for i in range(15)], w, 'dark', 8)
        for i in range(1, 10):
            a = math.pi * i / 10
            m.rod('base', (x, -W * math.cos(a), 0.57 + 0.24 * math.sin(a)), (x, -W * math.cos(a), 0.7 + 0.24 * math.sin(a)), 0.0105, look='iron', seg=7)
        s = math.copysign(1, x)
        m.gear('base', (x + s * 0.045, 0, 0.9), 0.125, 'iron', X, 15, 0.034, hub='steel')
        m.gear('base', (x + s * 0.03, 0.19, 0.86), 0.075, 'dark', X, 11, 0.03, hub='steel')
        for y in (-0.2, 0.0, 0.2):
            if x > 0:
                m.chain('base', [(x * 0.4, y, 0.86), (x * 0.4, y, 0.68)], 0.036, 0.0085, 'dark')
    for y in (-W - 0.01, W + 0.01):  # grooves the bars slide in
        for x in (-0.04, 0.04):
            m.beam('base', (x, y, 0.02), (x, y, 0.75), 0.028, 0.028, 'dark', X)
    return m


# --- decoys -----------------------------------------------------------------------------

def pistol(m, bone, loc, k=1.0):
    """Flared pistol held out along +X at loc."""
    x, y, z = loc
    m.side(bone, [(x - 0.03, z - 0.075), (x + 0.015, z - 0.085), (x + 0.05, z + 0.005), (x + 0.2 * k, z + 0.012), (x + 0.2 * k, z + 0.036), (x - 0.01, z + 0.036), (x - 0.03, z + 0.0)], y, 0.042, 'wood', grain=0, edge=0.008)
    m.barrel(bone, [(x, 0.024), (x + 0.2 * k, 0.02), (x + 0.27 * k, 0.037), (x + 0.275 * k, 0.037)], 'iron', 0.026, 0.05, y=y, z=z + 0.045, n=14, edge=0.004)
    m.hoop(bone, (x + 0.15 * k, y, z + 0.034), X, 0.028, 0.024, 0.008, 'brass', 14)
    m.beam(bone, (x + 0.0, y, z + 0.06), (x - 0.03, y, z + 0.09), 0.014, 0.018, 'steel', Y, edge=0.004)
    m.muzzle(bone, (x + 0.29 * k, y, z + 0.045), 'powder', 0.26)


def face(m, B, z, r=0.1, look='pale', grin=True):
    """Stuffed head with button eyes and a stitched mouth."""
    m.ball(B, (0, 0, z), (r, r, r * 0.96), look, seg=(22, 14))
    for s in (1, -1):
        m.ball(B, (r * 0.86, s * r * 0.42, z + r * 0.02), (r * 0.14, r * 0.21, r * 0.22), INK, seg=(10, 7))
    n = 7
    pts = [Vector((r * 0.99 * math.cos(a) * 0.98, r * 0.99 * math.sin(a), z - r * (0.5 if not grin else 0.38 + 0.2 * math.cos(a * 1.9)))) for a in [(-0.62 + 1.24 * i / (n - 1)) for i in range(n)]]
    for a, b in zip(pts, pts[1:]):
        m.rod(B, a, b, 0.0055, look=INK, seg=5, edge=0)
    for p in pts:
        m.rod(B, p + Vector((0, 0, r * 0.11)), p - Vector((0, 0, r * 0.11)), 0.0045, look=INK, seg=5, edge=0)


def heater(m, bone, loc, w, h, turn=0.0, look='wood', cross=False):
    """Shield of planks with an iron rim, facing +X."""
    side = [(w, h * 0.55), (w * 0.98, h * 0.05), (w * 0.72, -h * 0.45), (0, -h)]
    pts = [(0, h * 0.68)] + side + [(-x, y) for x, y in side[-2::-1]]
    m.plate(bone, pts, 0.03, look, loc, (90, 0, 90 + turn), edge=0.006, grain=1)
    q = Vector(loc) + R(0, 0, turn) @ Vector((0.008, 0, 0))
    m.rim(bone, [(x * 1.06, y * 1.05) for x, y in pts], [(x * 0.84, y * 0.86) for x, y in pts], 0.04, 'iron', q, (90, 0, 90 + turn), edge=0.007)
    f = Matrix.Translation(q) @ R(0, 0, turn)
    if cross:
        for a, b in (((0.022, 0, -h * 0.8), (0.022, 0, h * 0.6)), ((0.022, -w * 0.85, h * 0.18), (0.022, w * 0.85, h * 0.18))):
            m.beam(bone, f @ Vector(a), f @ Vector(b), 0.045, 0.012, 'cloth', R(0, 0, turn) @ Vector((1, 0, 0)), edge=0.004)
    m.turn(bone, [(w * 0.26, 0), (w * 0.22, 0.02), (0, 0.035)], 'steel', f @ Vector((0.02, 0, h * 0.12)), R(0, 0, turn) @ Vector((1, 0, 0)), 16)


def scarecrow(v):
    knight, keg, jester = v == 'straw_knight', v == 'powder_dummy', v == 'hanged_jester'
    m = Model(0.7, 0.7, dirs=24, fire=(0, 0.1), end=0.42, seed=seed(v))
    m.facing = 0.1
    B = 'body'
    if jester:
        return hanged(m)
    pad(m, 0.24, 0.24)
    for a in (0, 90):
        m.box('base', (0, 0, 0.035 + a * 0.0002), (0.56, 0.085, 0.07), 'wood', (0, 0, a))
    m.beam('base', (0, 0, 0.03), (0, 0, 0.42), 0.06, 0.06, 'wood', X)
    m.bone(B, 'top', (0, 0, 0.32))
    down = (0, 0, -1)
    if keg:
        prof = [(0.12, 0.02), (0.155, 0.1), (0.165, 0.2), (0.155, 0.3), (0.12, 0.38)]
        for i in range(12):
            a, b = (i - 0.49) / 12, (i + 0.49) / 12
            m.shell(B, prof, a, b, 'red' if i % 3 == 0 else 'wood', n=2, t=0.02)
        m.turn(B, [(0.13, 0.03), (0.13, 0.37)], 'oak', n=20)
        for h, r in ((0.07, 0.162), (0.2, 0.183), (0.33, 0.162)):
            m.hoop(B, (0, 0, h), Z, r, 0.032, 0.011, 'iron', 28)
        m.box(B, (0.19, 0, 0.2), (0.018, 0.13, 0.13), 'skin', edge=0.004)  # skull label
        m.ball(B, (0.2, 0, 0.215), (0.012, 0.034, 0.032), INK, seg=(10, 7))
        m.box(B, (0.203, 0, 0.18), (0.012, 0.034, 0.03), INK, edge=0)
        for s in (1, -1):
            m.ball(B, (0.211, s * 0.013, 0.215), (0.006, 0.009, 0.01), '#e9dfc6', seg=(7, 5))
        for i in range(3):  # sticks of powder on a strap
            y = -0.045 + i * 0.045
            m.rod(B, (-0.2, y, 0.1), (-0.2, y, 0.3), 0.021, look='red', seg=10)
        m.box(B, (-0.2, 0, 0.2), (0.055, 0.15, 0.03), 'leather')
        m.straw(B, (0, 0, 0.03), down, 18, 0.09, 0.12)
        arm = 'leather'
    else:
        m.straw(B, (0, 0, 0.0), down, 16, 0.055, 0.12)
        m.ring(B, (0, 0, 0.005), 0.055, 0.012, 'rope', n=18)
        m.turn(B, [(0.05, 0.0), (0.09, 0.045), (0.095, 0.08), (0.08, 0.12)], 'straw', n=20)
        for i in range(20):  # straw skirt
            a = i / 20
            c, s = cos(a), sin(a)
            m.rod(B, (0.1 * c, 0.1 * s, 0.17), (0.145 * c, 0.145 * s, 0.17 - 0.085 * m.rnd.uniform(0.8, 1.25)), 0.024, 0.004, 'straw', 6, edge=0)
        prof = [(0.105, 0.15), (0.13, 0.2), (0.138, 0.28), (0.128, 0.35), (0.09, 0.395), (0.06, 0.4)]
        m.turn(B, prof, 'steel' if knight else 'plate', n=30)
        m.hoop(B, (0, 0, 0.165), Z, 0.112, 0.03, 0.01, 'leather', 26)
        if knight:
            m.shell(B, [(0.13, 0.2), (0.138, 0.28), (0.128, 0.35)], -0.012, 0.012, 'brass', t=0.02)
            for h in (0.2, 0.355):
                m.hoop(B, (0, 0, h), Z, 0.13 if h < 0.3 else 0.126, 0.018, 0.008, 'brass', 28)
            for i in range(7):  # tassets
                a = (i - 3) * 0.075
                m.shell(B, [(0.15, 0.07), (0.125, 0.165)], a - 0.034, a + 0.034, 'steel', n=3, t=0.014)
            m.ball(B, (0.128, -0.05, 0.25), (0.02, 0.034, 0.03), INK, seg=(10, 7))  # the dent
        else:
            m.shell(B, prof[1:4], -0.09, 0.02, 'copper', t=0.008)
            m.shell(B, prof[:3], 0.02, 0.1, 'verdigris', t=0.008)
            m.shell(B, prof[2:5], 0.03, 0.13, 'brass', t=0.009)
            m.rivets(B, [(0.142 * cos(a), 0.142 * sin(a), h) for a, h in ((-0.17, 0.22), (-0.17, 0.32), (0.17, 0.22), (0.17, 0.3))], 0.012, 'iron', [(cos(a), sin(a), 0) for a in (-0.17, -0.17, 0.17, 0.17)])
        arm = 'straw'
    zz = 0.385 if not keg else 0.36
    # Off arm stretched out on the crossbar, with a shield
    m.rod(B, (0, 0.08, zz - 0.04), (0.02, 0.3, zz - 0.02), 0.05, 0.04, arm)
    m.ring(B, (0.02, 0.285, zz - 0.022), 0.041, 0.009, 'rope', (0.08, 1, 0.08), 14)
    m.straw(B, (0.02, 0.29, zz - 0.02), (0.1, 1, 0.05), 11, 0.03, 0.1)
    if not keg:
        heater(m, B, (0.07, 0.35, zz - 0.04), 0.125, 0.2, 14, 'wood', knight)
        for s in (1, -1):  # pauldrons
            m.turn(B, [(0.075, -0.035), (0.082, 0.0), (0.066, 0.045), (0.03, 0.066), (0, 0.07)], 'steel' if knight else 'plate', (0, s * 0.125, zz - 0.02), (0, s * 0.75, 1), 18)
            m.rivets(B, [(0.074, s * 0.15, zz - 0.005)], 0.012, 'iron', X)
    # The other hand holds a pistol
    m.bone('arm', B, (0.0, -0.13, zz - 0.04))
    m.rod('arm', (0, 0.02, 0), (0.1, -0.05, 0.0), 0.05, 0.044, arm)
    m.rod('arm', (0.09, -0.045, 0.0), (0.2, -0.035, 0.005), 0.043, 0.036, arm)
    m.ring('arm', (0.19, -0.036, 0.005), 0.038, 0.009, 'rope', X, 14)
    m.straw('arm', (0.19, -0.036, 0.004), X, 10, 0.026, 0.07)
    pistol(m, 'arm', (0.24, -0.036, 0.0))
    # Collar and head
    for i in range(14):
        c, s = cos(i / 14), sin(i / 14)
        m.rod(B, (0.045 * c, 0.045 * s, zz + 0.045), (0.105 * c, 0.105 * s, zz - 0.0), 0.021, 0.004, 'straw', 6, edge=0)
    m.ring(B, (0, 0, zz + 0.045), 0.05, 0.012, 'rope', n=18)
    H = zz + 0.155
    if knight:
        m.turn(B, [(0.085, -0.095), (0.1, -0.07), (0.104, 0.02), (0.096, 0.08), (0.06, 0.125), (0, 0.14)], 'steel', (0, 0, H), Z, 26)
        m.shell(B, [(0.106, -0.065), (0.125, -0.02), (0.112, 0.03)], -0.17, 0.17, 'steel', (0, 0, H), 12, 0.012)
        m.shell(B, [(0.115, 0.034), (0.113, 0.05)], -0.13, 0.13, INK, (0, 0, H), 10, 0.003, edge=0)
        for y in (-0.03, 0.0, 0.03):
            m.rivets(B, [(0.132, y, H - 0.03)], 0.008, INK, X)
        m.shell(B, [(0.106, -0.09), (0.112, 0.02), (0.1, 0.085)], -0.01, 0.01, 'brass', (0, 0, H), 2, 0.02)
        m._sweep(B, [Vector(p) for p in ((0.02, 0, H + 0.13), (-0.02, 0, H + 0.2), (-0.1, 0, H + 0.22), (-0.17, 0, H + 0.16), (-0.2, 0, H + 0.06))], lambda k: 0.016 + 0.03 * math.sin(math.pi * min(1, k * 0.95 + 0.05)), 'cloth', 9)
    elif keg:
        face(m, B, H, 0.095)
        m.turn(B, [(0.128, 0.055), (0.132, 0.065), (0.092, 0.08), (0.08, 0.085), (0.07, 0.16), (0.03, 0.19), (0, 0.19)], 'leather', (-0.012, 0, H), (-0.14, 0, 1), 22)
        m.hoop(B, (-0.026, 0, H + 0.099), (-0.14, 0, 1), 0.08, 0.026, 0.006, 'cloth', 22)
        m.tube(B, [(0.0, 0, H + 0.18), (-0.01, 0.02, H + 0.25), (0.05, 0.04, H + 0.29)], 0.008, 'rope', 0.03, 6)
        m.ball(B, (0.055, 0.042, H + 0.3), 0.022, '#ffcf6a', seg=(10, 7), glow=1.1)
        m.ball(B, (0.055, 0.042, H + 0.3), 0.036, '#ff9a35', seg=(10, 7), glow=0.8, alpha=0.45)
    else:
        face(m, B, H, 0.1)
        h = m.bone('helm', B, (-0.012, 0, H + 0.012), (0, -9, 0))
        m.turn(h, [(0.118, 0.02), (0.124, 0.03), (0.12, 0.055), (0.105, 0.1), (0.066, 0.138), (0.025, 0.152), (0, 0.154)], 'plate', (0, 0, 0), Z, 28)
        m.hoop(h, (0, 0, 0.038), Z, 0.12, 0.03, 0.008, 'iron', 28)
        m.rivets(h, [(0.129 * cos(i / 12), 0.129 * sin(i / 12), 0.038) for i in range(12)], 0.009, 'steel', [(cos(i / 12), sin(i / 12), 0) for i in range(12)])
        for a in (0.0, 0.5):
            m.shell(h, [(0.122, 0.05), (0.107, 0.1), (0.068, 0.14), (0.02, 0.155)], a - 0.022, a + 0.022, 'iron', (0, 0, 0), 2, 0.008)
        for s in (1, -1):  # flaps over the ears
            m.shell(h, [(0.114, -0.075), (0.12, 0.03)], s * 0.27 - 0.055, s * 0.27 + 0.055, 'plate', (0, 0, 0), 4, 0.01)
        m.turn(h, [(0.018, 0), (0.012, 0.012), (0, 0.055)], 'steel', (0, 0, 0.152), Z, 8)

    def pose(t):
        k = fall(t, 0.42)
        m.pose('arm', (0, -34 * k, 0), (-0.04 * k, 0, 0))
        m.pose(B, (0, -13 * k, 0))
    m.pose_fn = pose
    return m


def hanged(m):
    """Jester dangling from a gibbet, pistol in hand."""
    B = 'body'
    pad(m, 0.26, 0.26)
    gx, gy = -0.2, 0.2
    for a in (45, 135):
        m.box('base', (gx * 0.75, gy * 0.75, 0.035 + a * 0.0001), (0.5, 0.08, 0.07), 'wood', (0, 0, a))
    m.beam('base', (gx, gy, 0.02), (gx, gy, 1.24), 0.075, 0.075, 'wood', (1, -1, 0))
    m.beam('base', (gx * 1.2, gy * 1.2, 1.24), (0.07, -0.07, 1.24), 0.07, 0.07, 'wood')
    m.beam('base', (gx, gy, 0.98), (-0.06, 0.06, 1.2), 0.05, 0.05, 'wood')
    m.box('base', (gx, gy, 1.24), (0.1, 0.1, 0.1), 'iron', (0, 0, 45))
    for h in (0.14, 0.6):
        m.box('base', (gx, gy, h), (0.09, 0.09, 0.05), 'iron', (0, 0, 45))
    m.ring('base', (0, 0, 1.19), 0.026, 0.008, 'iron', (1, 1, 0), 14)
    m.bone(B, 'top', (0, 0, 1.18))
    m.rope(B, [(0, 0, 0), (0, 0, -0.17)], 0.012)
    m.ring(B, (0, 0, -0.42), 0.062, 0.014, 'rope', n=18)
    z = -1.18
    cols = ('cloth', 'sash')
    for i, s in enumerate((1, -1)):
        c = cols[i]
        m.rod(B, (0, s * 0.05, z + 0.48), (0.015, s * 0.075, z + 0.32), 0.05, 0.042, c)
        m.rod(B, (0.015, s * 0.075, z + 0.33), (-0.005, s * 0.085, z + 0.18), 0.041, 0.032, cols[1 - i])
        m._sweep(B, [Vector(p) for p in ((-0.02, s * 0.085, z + 0.175), (0.05, s * 0.09, z + 0.15), (0.12, s * 0.095, z + 0.155), (0.155, s * 0.1, z + 0.2))], lambda k: 0.036 - 0.027 * k, c, 9)
        m.ball(B, (0.158, s * 0.1, z + 0.215), 0.019, 'gold', seg=(10, 7))
    for i in range(8):  # motley coat in quarters
        a = i / 8
        m.shell(B, [(0.115, z + 0.43), (0.09, z + 0.54), (0.1, z + 0.64), (0.07, z + 0.71)], a, a + 0.124, cols[i % 2], n=4, t=0.012)
        c, s = cos(a + 0.0625), sin(a + 0.0625)
        m.rod(B, (0.1 * c, 0.1 * s, z + 0.45), (0.15 * c, 0.15 * s, z + 0.38), 0.04, 0.004, cols[i % 2], 5, edge=0.004)
        m.ball(B, (0.152 * c, 0.152 * s, z + 0.375), 0.013, 'gold', seg=(8, 6))
    m.turn(B, [(0.09, z + 0.44), (0.08, z + 0.7)], 'leather', n=18)
    m.hoop(B, (0, 0, z + 0.54), Z, 0.1, 0.028, 0.008, 'leather', 22)
    for i in range(14):  # ruff
        c, s = cos(i / 14), sin(i / 14)
        m.ball(B, (0.075 * c, 0.075 * s, z + 0.735), (0.03, 0.03, 0.018), 'skin', seg=(9, 6))
    H = z + 0.84
    face(m, B, H, 0.09, 'skin')
    m.turn(B, [(0.09, 0.035), (0.093, 0.05), (0.078, 0.088), (0.04, 0.112)], 'sash', (-0.008, 0, H), (-0.12, 0, 1), 20)
    for i, (a, c) in enumerate(((0.25, 'cloth'), (0.75, 'sash'), (0.5, 'cloth'))):  # horns of the cap
        x, y = cos(a), sin(a)
        m._sweep(B, [Vector((q * x, q * y, H + h)) for q, h in ((0.02, 0.08), (0.08, 0.14), (0.15, 0.13), (0.19, 0.06), (0.2, 0.01))], lambda k: 0.05 - 0.038 * k, c, 9)
        m.ball(B, (0.2 * x, 0.2 * y, H - 0.01), 0.022, 'gold', seg=(10, 7))
    m.rod(B, (0, 0.09, z + 0.67), (0.02, 0.2, z + 0.52), 0.036, 0.03, 'cloth')
    m.rod(B, (0.02, 0.2, z + 0.53), (0.05, 0.21, z + 0.42), 0.03, 0.026, 'sash')
    m.ball(B, (0.055, 0.21, z + 0.4), 0.028, 'skin', seg=(10, 7))
    m.bone('arm', B, (0, -0.1, z + 0.66))
    m.rod('arm', (0, 0.01, 0), (0.1, -0.05, -0.01), 0.037, 0.032, 'sash')
    m.rod('arm', (0.09, -0.045, -0.01), (0.2, -0.04, 0.0), 0.032, 0.027, 'cloth')
    m.ball('arm', (0.215, -0.04, 0.0), 0.03, 'skin', seg=(10, 7))
    pistol(m, 'arm', (0.22, -0.04, 0.0))

    def pose(t):
        k = fall(t, 0.42)
        m.pose('arm', (0, -34 * k, 0), (-0.04 * k, 0, 0))
        m.pose(B, (0, 11 * k, 0))
    m.pose_fn = pose
    return m


# --- mine layers ---------------------------------------------------------------------------

def spiky(m, bone, at, r, look='dark', tip='steel', n=8):
    """Round mine studded with spikes."""
    c = Vector(at)
    m.ball(bone, c, (r, r, r * 0.86), look, seg=(20, 13))
    m.hoop(bone, c, Z, r * 0.985, r * 0.12, r * 0.04, 'iron', 22)
    for i in range(n):
        for h, k in ((0.0, 0.0), (0.55, 0.5)):
            a = (i + k) / n
            if h and i % 2:
                continue
            d = Vector((cos(a) * math.cos(h), sin(a) * math.cos(h), math.sin(h)))
            m.turn(bone, [(r * 0.15, -r * 0.05), (r * 0.15, r * 0.05), (r * 0.08, r * 0.1), (0, r * 0.36)], tip, c + d * r * 0.97, d, 7, edge=0.003)
    m.turn(bone, [(r * 0.3, 0), (r * 0.28, r * 0.1), (r * 0.13, r * 0.16), (r * 0.1, r * 0.34), (0, r * 0.42)], 'iron', c + Vector((0, 0, r * 0.82)), Z, 12)


def mines(v):
    clay, ice, quake = v == 'claymore_layer', v == 'frost_mine_layer', v == 'tremor_layer'
    m = Model(0.7, 0.7, headings=4, fire=(0, 0.1, 0.22, 0.4, 0.56, 0.72), end=0.86, seed=seed(v))
    trim = {'mines': 'brass', 'claymore_layer': 'copper', 'frost_mine_layer': 'brass', 'tremor_layer': 'copper'}[v]
    hull = {'mines': 'pot', 'claymore_layer': 'olive', 'frost_mine_layer': 'rime', 'tremor_layer': 'rust'}[v]
    pad(m, 0.42, 0.56)
    # Low iron works across the road: a plate, vaulted housings at the road's edges and the trapdoor between them
    m.box('base', (0, 0, 0.02), (0.84, 1.12, 0.04), 'iron', edge=0.012)
    for x in (-0.37, 0.37):
        for y in (-0.51, 0.51):
            m.bolt('base', (x, y, 0.04), 0.03)
    for s in (1, -1):
        y0 = s * 0.425
        arch = [(y0 - 0.1, 0.03), (y0 + 0.1, 0.03), (y0 + 0.1, 0.105), (y0 + 0.062, 0.17), (y0 - 0.062, 0.17), (y0 - 0.1, 0.105)]
        m.plate('base', arch, 0.58, hull, (0, 0, 0), (90, 0, 90), edge=0.01)
        for x in (-0.27, 0.27, 0.0):
            m.plate('base', [(y0 + (y - y0) * 1.09, z * 1.06) for y, z in arch], 0.055, 'iron', (x, 0, 0), (90, 0, 90), edge=0.009)
            m.rivets('base', [(x, y0 + s * 0.111, 0.075), (x, y0 - s * 0.111, 0.075)], 0.013, 'steel', [(0, s, 0), (0, -s, 0)])
            m.rivets('base', [(x, y0 - 0.035, 0.181), (x, y0 + 0.035, 0.181)], 0.012, 'steel')
        m.gear('base', (-0.135, y0 + s * 0.122, 0.105), 0.085, trim, Y, 14, 0.026)
        m.gear('base', (-0.005, y0 + s * 0.128, 0.13), 0.052, 'copper' if trim == 'brass' else 'brass', Y, 10, 0.026)
        for x in (0.1, 0.17):
            m.pipe('base', [(x, y0 + s * 0.09, 0.12), (x, y0 + s * 0.145, 0.12), (x, y0 + s * 0.145, 0.03)], 0.014, 'iron', 0.03)
        # Lid with a handle on the vault
        m.box('base', (0.135, y0, 0.178), (0.15, 0.1, 0.018), 'plate' if not ice else 'rime')
        m.pipe('base', [(0.1, y0, 0.185), (0.1, y0, 0.22), (0.17, y0, 0.22), (0.17, y0, 0.185)], 0.009, 'dark', 0.015, False)
    m.turn('base', [(0.05, 0), (0.04, 0.015), (0.032, 0.02), (0.032, 0.15), (0.045, 0.165), (0.045, 0.195), (0.032, 0.195), (0.03, 0.16)], 'iron', (-0.135, 0.425, 0.17), Z, 18)
    if ice:
        for x, y in ((-0.13, -0.42), (0.3, 0.42), (-0.33, 0.1), (0.35, -0.3)):
            m.patch('base', x, y, 0.17 if abs(y) > 0.36 and abs(x) < 0.3 else 0.04, 0.07)
        for s in (1, -1):
            m.icicles('base', (-0.27, s * 0.535, 0.15), (0.27, s * 0.535, 0.15), 7, 0.07, 0.01)
    # Frame round the pit
    m.box('base', (0, 0, 0.041), (0.58, 0.56, 0.006), INK, edge=0)
    for s in (1, -1):
        m.box('base', (s * 0.31, 0, 0.05), (0.06, 0.62, 0.04), 'plate' if not ice else 'rime')
        m.rivets('base', [(s * 0.31, y, 0.07) for y in (-0.2, 0.0, 0.2)], 0.014, 'steel')
        m.box('base', (0, s * 0.29, 0.05), (0.6, 0.035, 0.035), trim)
    for s in (1, -1):  # the two doors, hinged along the road
        m.bone(f'd{s}', 'top', (0, s * 0.272, 0.058))
        m.box(f'd{s}', (0, -s * 0.136, 0), (0.555, 0.268, 0.026), hull, edge=0.008)
        for x in (-0.24, 0.24, 0.0):
            m.box(f'd{s}', (x, -s * 0.136, 0.016), (0.05, 0.25, 0.012), 'iron', edge=0.005)
            m.rivets(f'd{s}', [(x, -s * (0.05 + 0.085 * i), 0.022) for i in range(3)], 0.0125, 'steel')
        m.pipe(f'd{s}', [(-0.05 + 0.17, -s * 0.2, 0.01), (-0.05 + 0.17, -s * 0.2, 0.045), (0.04 - 0.16, -s * 0.2, 0.045), (0.04 - 0.16, -s * 0.2, 0.01)], 0.009, 'dark', 0.015, False)
    m.bone('rod', 'top', (0, 0, 0.05))
    m.rod('rod', (0, 0, 0), (0, 0, 1), 0.045, look='steel', seg=14)
    m.bone('lift', 'top', (0, 0, 0))
    m.turn('lift', [(0.12, 0.0), (0.13, 0.015), (0.1, 0.03)], 'iron', (0, 0, 0), Z, 20)
    if clay:
        for i in range(7):  # curved face full of shot
            a = (i - 3) * 0.055 + 0.5
            m.shell('lift', [(0.24, 0.04), (0.25, 0.24)], a - 0.026, a + 0.026, 'olive', (0.2, 0, 0), 2, 0.05)
            for h in (0.09, 0.14, 0.19):
                m.rivets('lift', [(0.2 + 0.298 * cos(a), 0.298 * sin(a), h)], 0.015, 'brass', (cos(a), sin(a), 0))
        for y in (-0.1, 0.1):
            m.beam('lift', (0.0, y, 0.03), (-0.05, y, 0.09), 0.02, 0.016, 'iron')
        m.turn('lift', [(0.026, 0), (0.026, 0.03), (0.015, 0.05), (0, 0.055)], 'red', (-0.03, 0, 0.24), Z, 12)
    elif quake:
        for y in (-0.16, 0.0, 0.16):
            m.turn('lift', [(0.05, 0.01), (0.068, 0.03), (0.068, 0.12), (0.045, 0.15), (0.025, 0.16), (0.025, 0.19), (0, 0.195)], 'red', (0, y, 0.02), Z, 18)
            for h in (0.055, 0.115):
                m.hoop('lift', (0, y, 0.02 + h), Z, 0.068, 0.014, 0.006, 'brass', 18)
        m.box('lift', (0, 0, 0.03), (0.09, 0.46, 0.03), 'iron')
    else:
        spiky(m, 'lift', (0, 0, 0.15), 0.135, 'dark' if not ice else 'ice', 'steel' if not ice else 'frost')
    # Two spare charges wait on the plate
    if not (clay or quake):
        for x, y in ((0.355, -0.42), (0.355, 0.42), (-0.355, 0.42)):
            spiky(m, 'base', (x, y, 0.12), 0.09, 'dark' if not ice else 'ice', 'steel' if not ice else 'frost', 6)

    def pose(t):
        a = 0 if t is None else keys(t, (0, 35), (0.1, 112), (0.56, 112), (0.86, 0))
        for s in (1, -1):
            m.pose(f'd{s}', (-s * a, 0, 0))
        up = None if t is None or t > 0.45 else keys(t, (0, 0.02), (0.1, 0.07), (0.22, 0.2), (0.4, 0.4))
        m.pose('lift', loc=(0, 0, up or 0), scale=1 if up is not None and t > 0.05 else 0)
        m.pose('rod', scale=(1, 1, up) if up is not None and up > 0.1 else 0)
    m.pose_fn = pose
    return m

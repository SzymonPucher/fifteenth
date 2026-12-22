"""Machines that aim from a tower or a turntable: snipers, the railgun, the spotter and everything that shoots at the sky."""
import math

from kit import *  # noqa: F401,F403
from guns import seed

TURN = 360


def prism(m, bone, pts, x0, x1, look, **k):
    """Shape given in the YZ plane, drawn out along X."""
    return m.plate(bone, pts, x1 - x0, look, ((x0 + x1) / 2, 0, 0), (90, 0, 90), **k)


def chamfer(w, h, c):
    return [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]


# --- towers ------------------------------------------------------------------------

def tower(m, z, H, foot, neck, look='wood', t=0.07, brace=0.034, tiers=2, iron='iron'):
    """Four splayed legs with iron feet and joints, braced crosswise on every side."""
    at = lambda k: foot + (neck - foot) * k
    corners = ((1, 1), (-1, 1), (-1, -1), (1, -1))
    for cx, cy in corners:
        m.beam('base', (cx * foot, cy * foot, z), (cx * neck, cy * neck, H), t, t, look, X)
        m.box('base', (cx * foot, cy * foot, z + 0.035), (t * 1.5, t * 1.5, 0.075), iron)
        for i in range(1, tiers):
            k = i / tiers
            m.box('base', (cx * at(k), cy * at(k), z + (H - z) * k), (t * 1.35, t * 1.35, 0.08), iron)
            m.rivets('base', [(cx * at(k) + t * 0.68, cy * at(k), z + (H - z) * k), (cx * at(k), cy * at(k) - t * 0.68, z + (H - z) * k)], 0.015, 'steel', [X, (0, -1, 0)])
        m.rivets('base', [(cx * foot + t * 0.75, cy * foot, z + 0.04), (cx * foot, cy * foot - t * 0.75, z + 0.04)], 0.015, 'steel', [X, (0, -1, 0)])
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        out = (ax + bx, ay + by, 0)
        for i in range(tiers):
            k0, k1 = i / tiers + 0.03, (i + 1) / tiers - 0.03
            q0, q1, z0, z1 = at(k0), at(k1), z + (H - z) * k0, z + (H - z) * k1
            m.beam('base', (ax * q0, ay * q0, z0), (bx * q1, by * q1, z1), brace, brace * 0.8, look, out)
            m.beam('base', (bx * q0 * 0.985, by * q0 * 0.985, z0), (ax * q1 * 0.985, ay * q1 * 0.985, z1), brace, brace * 0.8, look, out)
        for i in range(1, tiers + 1):
            k = i / tiers - (0.02 if i == tiers else 0)
            m.beam('base', (ax * at(k), ay * at(k), z + (H - z) * k), (bx * at(k), by * at(k), z + (H - z) * k), brace, brace, look, Z)


def ladder(m, x, y0, y1, z, H, w=0.075, look='wood'):
    for s in (1, -1):
        m.beam('base', (x + s * w, y0, z), (x + s * w, y1, H), 0.022, 0.03, look, Y)
    n = round((H - z) / 0.075)
    for i in range(1, n):
        k = i / n
        q = (y0 + (y1 - y0) * k, z + (H - z) * k)
        m.rod('base', (x - w, *q), (x + w, *q), 0.0105, look=look, seg=8)


def planks(m, bone, half, z, n=6, look='wood', t=0.03):
    w = 2 * half / n
    for i in range(n):
        m.box(bone, (0, -half + w * (i + 0.5), z - t / 2), (2 * half + m.rnd.uniform(-0.01, 0.01), w - 0.004, t), look, edge=0.005)


def rifle(m, k=1.0, scope=True):
    """Long rifle along +X on bone 'gun', its grip at the origin."""
    m.side('gun', [(-0.36 * k, -0.085), (-0.36 * k, 0.005), (-0.13 * k, 0.03), (0.05, 0.03), (0.05, -0.02), (-0.09 * k, -0.035), (-0.12 * k, -0.075), (-0.17 * k, -0.06)], 0, 0.05, 'wood', grain=0)
    m.box('gun', (-0.355 * k, 0, -0.04), (0.02, 0.055, 0.095), 'iron')
    m.box('gun', (0.03, 0, 0.022), (0.24 * k, 0.055, 0.055), 'iron')
    m.box('gun', (0.27 * k, 0, -0.004), (0.32 * k, 0.05, 0.046), 'wood')
    m.barrel('gun', [(0.1, 0.027), (0.86 * k, 0.021), (0.865 * k, 0.034), (0.98 * k, 0.034)], 'iron', 0.017, 0.05, z=0.03, n=12, edge=0.004)
    for x in (0.2, 0.4):
        m.box('gun', (x * k, 0, 0.012), (0.03, 0.064, 0.074), 'brass')
    m.box('gun', (0.9 * k, 0, 0.075), (0.02, 0.012, 0.03), 'brass')
    m.tube('gun', [(-0.07 * k, 0, -0.03), (-0.06 * k, 0, -0.075), (0.02, 0, -0.075), (0.03, 0, -0.02)], 0.007, 'dark', 0.02, 6)
    m.rod('gun', (0.0, -0.03, 0.03), (-0.03, -0.085, 0.015), 0.008, look='steel', seg=8)
    m.ball('gun', (-0.032, -0.09, 0.014), 0.016, 'steel', seg=(8, 6))
    if scope:
        m.turn('gun', [(0.038, -0.19 * k), (0.038, -0.13 * k), (0.026, -0.11 * k), (0.026, 0.09 * k), (0.046, 0.13 * k), (0.048, 0.24 * k)], 'brass', (0.04, 0, 0.115), X, 16)
        for x in (-0.07, 0.05):
            m.box('gun', (x * k + 0.04, 0, 0.075), (0.028, 0.03, 0.07), 'brass')
            m.hoop('gun', (x * k + 0.04, 0, 0.115), X, 0.026, 0.026, 0.009, 'bronze', 14)
        m.turn('gun', [(0.04, 0), (0.028, 0.008), (0, 0.011)], 'mirror', (0.24 * k + 0.04, 0, 0.115), X, 14, edge=0)


def roof(m, bone, half, z, H, look='plate', t=0.035):
    """Four riveted sheets meeting in a point."""
    c = [(half, -half, z), (half, half, z), (-half, half, z), (-half, -half, z)]
    top = (0, 0, H)
    m.box(bone, (0, 0, z - t / 2), (half * 2, half * 2, t), look)
    for a, b in zip(c, c[1:] + c[:1]):
        m.panel(bone, [a, b, top], 0.03, look, 0.12, 0.05, 0.0105, 'iron', edge=0.006)
        m.beam(bone, a, lerp(a, top, 0.97), 0.022, 0.016, 'plate', Z, edge=0.006)
    m.turn(bone, [(0.035, -0.02), (0.03, 0.012), (0.016, 0.02), (0.012, 0.045), (0, 0.055)], 'steel', top, Z, 12)


def sniper(v):
    if v == 'railgun':
        return railgun()
    if v == 'spotter_tower':
        return spotter()
    nest = v == 'marksman_nest'
    m = Model(0.9, 0.9, dirs=24, fire=(0,), end=0.16, seed=seed(v))
    z = m.platform(cut=0.27)
    if nest:
        # A crow's nest on a mast
        H = z + 0.6
        m.rod('base', (0, 0, z), (0, 0, H + 0.06), 0.085, 0.07, 'oak', 16)
        for q in (0.06, 0.3, 0.5):
            m.hoop('base', (0, 0, z + q), Z, 0.083 - q * 0.02, 0.04, 0.012, 'iron', 20)
        for i in range(4):
            c, s = cos(i / 4 + 0.125), sin(i / 4 + 0.125)
            m.beam('base', (0.31 * c, 0.31 * s, z), (0.05 * c, 0.05 * s, z + 0.4), 0.055, 0.055, 'wood', Z)
            m.box('base', (0.31 * c, 0.31 * s, z + 0.03), (0.1, 0.1, 0.06), 'iron', (0, 0, i * 90 + 45))
            m.beam('base', (0.05 * c, 0.05 * s, z + 0.44), (0.23 * c, 0.23 * s, H + 0.03), 0.045, 0.045, 'wood', Z)
        ladder(m, 0.0, -0.33, -0.3, z, H + 0.1, 0.07)
        n = 16
        for i in range(n):
            a = i / n
            f = (cos(a), sin(a))
            m.panel('top', [(0.225 * cos(a - 0.5 / n), 0.225 * sin(a - 0.5 / n), H), (0.225 * cos(a + 0.5 / n), 0.225 * sin(a + 0.5 / n), H), (0.3 * cos(a + 0.49 / n), 0.3 * sin(a + 0.49 / n), H + 0.23), (0.3 * cos(a - 0.49 / n), 0.3 * sin(a - 0.49 / n), H + 0.23)], 0.025, 'wood', edge=0.006, grain=2)
        m.turn('top', [(0.22, H - 0.02), (0.23, H + 0.02), (0.2, H + 0.02)], 'oak', n=24)
        for q, r in ((0.055, 0.243), (0.19, 0.287)):
            m.hoop('top', (0, 0, H + q), Z, r, 0.032, 0.012, 'iron', 32)
        m.hoop('top', (0, 0, H + 0.235), Z, 0.265, 0.025, 0.05, 'wood', 32)
        # Awning on a pole behind the guns
        P = (-0.12, 0, H + 0.62)
        m.rod('top', (-0.12, 0, H), P, 0.018, 0.015, 'wood', 10)
        for i in range(8):
            a, b = (i - 0.5) / 8, (i + 0.5) / 8
            e = lambda q, r, h: (P[0] + r * cos(q), r * sin(q), P[2] + h)
            m.panel('top', [e(a, 0.31, -0.115), e(b, 0.31, -0.115), e(b, 0.16, -0.035), e(a, 0.16, -0.035)], 0.012, 'cloth' if i % 2 else 'sash', edge=0.004)
            m.panel('top', [e(a, 0.16, -0.035), e(b, 0.16, -0.035), P], 0.012, 'cloth' if i % 2 else 'sash', edge=0.004)
            m.panel('top', [e(a, 0.312, -0.165), e(i / 8, 0.316, -0.185), e(b, 0.312, -0.165), e(b, 0.31, -0.112), e(a, 0.31, -0.112)], 0.01, 'cloth' if i % 2 else 'sash', edge=0.003)
        m.ball('top', (P[0], 0, P[2] + 0.015), 0.026, 'brass')
        h = H + 0.31
        m.rod('top', (0.02, 0, H), (0.02, 0, h - 0.03), 0.026, look='iron')
        m.box('top', (0.02, 0, h - 0.035), (0.07, 0.17, 0.035), 'iron')
        m.bone('gun', 'top', (0.02, 0, h), (0, -2, 0))
        for y in (0.06, -0.06):
            m.box('gun', (-0.02, y, 0.0), (0.26, 0.05, 0.06), 'iron')
            m.side('gun', [(-0.3, -0.07), (-0.3, 0.0), (-0.13, 0.025), (-0.1, -0.03), (-0.19, -0.05)], y, 0.045, 'wood', grain=0)
            m.barrel('gun', [(0.08, 0.026), (0.5, 0.02), (0.505, 0.031), (0.58, 0.031)], 'iron', 0.016, 0.05, y=y, z=0.008, n=12, edge=0.004)
            m.box('gun', (0.19, y, -0.012), (0.2, 0.046, 0.04), 'wood')
            m.muzzle('gun', (0.58, y, 0.008), 'powder', 0.24)
        m.turn('gun', [(0.028, -0.12), (0.028, -0.08), (0.019, -0.06), (0.019, 0.06), (0.033, 0.09), (0.034, 0.15)], 'brass', (0, 0, 0.08), X, 14)
        m.box('gun', (0.0, 0, 0.05), (0.03, 0.12, 0.022), 'brass')
        for x in (0.1, 0.36):
            m.box('gun', (x, 0, 0.008), (0.024, 0.18, 0.05), 'brass')
    else:
        H = z + 0.62
        tower(m, z, H, 0.27, 0.175)
        ladder(m, -0.12, -0.345, -0.265, z, H + 0.07)
        m.turn('base', [(0.2, H - 0.02), (0.2, H + 0.02), (0.16, H + 0.03)], 'dark', n=24)
        half, D = 0.255, H + 0.09
        for s in (1, -1):
            m.beam('top', (-half, s * (half - 0.02), D - 0.045), (half, s * (half - 0.02), D - 0.045), 0.045, 0.05, 'wood')
            m.beam('top', (s * (half - 0.02), -half, D - 0.045), (s * (half - 0.02), half, D - 0.045), 0.045, 0.05, 'wood')
        planks(m, 'top', half, D)
        T = D + 0.42
        r = half - 0.025
        for cx in (1, -1):
            for cy in (1, -1):
                m.beam('top', (cx * r, cy * r, D), (cx * r * 0.94, cy * r * 0.94, T), 0.045, 0.045, 'wood', X)
        rail = D + 0.15
        for s in (1, -1):
            m.beam('top', (-r, s * r, rail), (r, s * r, rail), 0.026, 0.026, 'wood')
            for i in range(1, 6):
                x = -r + 2 * r * i / 6
                m.rod('top', (x, s * r, D), (x, s * r, rail), 0.0105, look='wood', seg=8)
        m.beam('top', (-r, -r, rail), (-r, r, rail), 0.026, 0.026, 'wood')
        for i in range(1, 6):
            y = -r + 2 * r * i / 6
            m.rod('top', (-r, y, D), (-r, y, rail), 0.0105, look='wood', seg=8)
        for s in (1, -1):  # gap for the rifle in front
            m.beam('top', (r, s * r, rail), (r, s * 0.09, rail), 0.026, 0.026, 'wood')
            for y in (0.09, 0.165):
                m.rod('top', (r, s * y, D), (r, s * y, rail), 0.0115, look='wood', seg=8)
        roof(m, 'top', half + 0.025, T + 0.035, T + 0.2)
        h = D + 0.21
        m.rod('top', (0.14, 0, D), (0.14, 0, h - 0.02), 0.03, 0.022, 'iron')
        m.turn('top', [(0.07, 0), (0.07, 0.015), (0.03, 0.03)], 'iron', (0.14, 0, D), Z, 16)
        m.bone('gun', 'top', (0.14, 0, h), (0, 1, 0))
        rifle(m, 0.9)
        m.muzzle('gun', (0.9, 0, 0.03), 'powder', 0.32)

    def pose(t):
        k = fall(t, 0.6)
        m.pose('gun', (0, -4 * k, 0), (-0.12 * k, 0, 0))
    m.pose_fn = pose
    return m


def spotter():
    m = Model(0.9, 0.9, dirs=24, fire=(0, 0.14), end=0.4, seed=8)
    z = m.platform(cut=0.27)
    H = z + 0.72
    tower(m, z, H, 0.285, 0.15, 'dark', 0.05, 0.024, 3)
    ladder(m, -0.09, -0.35, -0.25, z, H + 0.04, 0.06, 'iron')
    # Round gallery with a brass rail
    m.turn('base', [(0.16, H - 0.05), (0.27, H - 0.01), (0.285, H + 0.01), (0.285, H + 0.035)], 'iron', n=30)
    m.turn('base', [(0.27, H + 0.03), (0.27, H + 0.045)], 'wood', n=30, grain=0)
    for i in range(10):
        c, s = cos((i + 0.5) / 10), sin((i + 0.5) / 10)
        m.rod('base', (0.265 * c, 0.265 * s, H + 0.04), (0.265 * c, 0.265 * s, H + 0.16), 0.0095, look='brass', seg=8)
    m.ring('base', (0, 0, H + 0.165), 0.265, 0.013, 'brass', n=36)
    # Search lamp on a yoke, a long spyglass beside it and a signal flag
    q = H + 0.045
    m.turn('top', [(0.12, q), (0.12, q + 0.03), (0.06, q + 0.05), (0.05, q + 0.11)], 'dark', n=22)
    h = q + 0.3
    m.box('top', (0, 0, q + 0.12), (0.08, 0.36, 0.035), 'dark')
    for s in (1, -1):
        m.beam('top', (0, s * 0.17, q + 0.12), (0, s * 0.17, h + 0.03), 0.055, 0.025, 'dark', Y)
        m.bolt('top', (0, s * 0.185, h), 0.04, 'brass', (0, s, 0))
    m.bone('gun', 'top', (0, 0, h), (0, 4, 0))
    m.turn('gun', [(0.05, -0.23), (0.07, -0.21), (0.09, -0.17), (0.145, -0.09), (0.15, 0.1), (0.165, 0.11), (0.165, 0.15), (0.14, 0.15), (0.135, 0.1)], 'brass', (0, 0, 0), X, 32)
    for x in (-0.08, 0.05):
        m.band('gun', x, 0.147, 'bronze', 0.03, 0.01, studs=12)
    m.turn('gun', [(0.135, 0.1), (0.1, 0.125), (0.05, 0.14), (0, 0.145)], '#ffe9b0', (0, 0, 0), X, 26, glow=1.0, edge=0)
    for i in range(3):
        m.rod('gun', (0.155, -0.14 + 0.14 * i, -0.14 if i == 1 else -0.06), (0.155, -0.14 + 0.14 * i, 0.14 if i == 1 else 0.06), 0.008, look='bronze', seg=6)
    m.turn('gun', [(0.035, 0), (0.04, 0.03), (0.025, 0.05), (0.05, 0.06), (0.045, 0.085), (0, 0.095)], 'dark', (-0.03, 0, 0.145), Z, 14)  # chimney
    m.turn('gun', [(0.026, -0.24), (0.026, -0.18), (0.02, -0.17), (0.02, 0.0), (0.028, 0.01), (0.028, 0.16), (0.036, 0.17), (0.038, 0.24)], 'copper', (0.02, -0.225, 0.06), X, 14)
    m.turn('gun', [(0.031, 0), (0.02, 0.008), (0, 0.01)], 'mirror', (0.26, -0.225, 0.06), X, 12, edge=0)
    m.box('gun', (0.02, -0.195, 0.05), (0.05, 0.05, 0.03), 'dark')
    m.rod('top', (-0.13, 0.12, q), (-0.13, 0.12, h + 0.52), 0.014, 0.01, 'wood', 8)
    m.ball('top', (-0.13, 0.12, h + 0.53), 0.02, 'brass', seg=(10, 7))
    m.bone('flag', 'top', (-0.13, 0.12, h + 0.4))
    pts = [(0.0, 0.1), (-0.12, 0.085), (-0.24, 0.105), (-0.32, 0.09), (-0.25, 0.0), (-0.32, -0.08), (-0.22, -0.085), (-0.11, -0.105), (0.0, -0.09)]
    m.side('flag', pts[::-1], 0, 0.014, 'cloth', edge=0.004)
    m.side('flag', [(-0.02, -0.02), (-0.2, -0.015), (-0.2, 0.025), (-0.02, 0.02)], 0, 0.02, 'sash', edge=0.003)
    m.muzzle('gun', (0.16, 0, 0), 'light', 0.36)

    def pose(t):
        k = fall(t, 0.4)
        m.pose('gun', (0, -2 * k, 0), scale=1 + 0.04 * k)
        m.pose('flag', (0, 0, 26 * k))
    m.pose_fn = pose
    return m


def railgun():
    m = Model(0.9, 0.9, dirs=24, fire=(0, 0.14), end=0.4, seed=77)
    z = m.turntable(0.27, m.platform(cut=0.27), rim='copper')
    m.turn('top', [(0.235, z - 0.01), (0.235, z + 0.015), (0.2, z + 0.025)], 'dark', n=28)
    h = z + 0.3
    for s in (1, -1):
        m.side('top', [(-0.15, z + 0.02), (0.17, z + 0.02), (0.06, h + 0.02), (0.03, h + 0.07), (-0.03, h + 0.07), (-0.06, h + 0.02)], s * 0.16, 0.045, 'dark')
        m.turn('top', [(0.045, 0), (0.045, 0.02), (0.03, 0.03), (0, 0.032)], 'copper', (0, s * 0.182, h), (0, s, 0), 18)
        for x in (-0.09, 0.0, 0.09):
            m.panel('top', [(x, s * 0.183, z + 0.02), (x, s * 0.235, z + 0.02), (x, s * 0.183, z + 0.14)][::s], 0.018, 'dark', edge=0.004)
    m.box('top', (0.12, 0, z + 0.06), (0.1, 0.24, 0.09), 'dark')
    m.bone('gun', 'top', (0, 0, h), (0, -3, 0))
    # Body
    prism(m, 'gun', chamfer(0.13, 0.125, 0.045), -0.26, 0.24, 'iron')
    prism(m, 'gun', [(-0.075, 0.12), (0.075, 0.12), (0.055, 0.175), (-0.055, 0.175)], -0.22, 0.16, 'dark')
    m.box('gun', (0.08, 0, 0.178), (0.1, 0.06, 0.012), 'brass')
    m.rivets('gun', [(x, -0.131, q) for x in (-0.22, 0.2) for q in (-0.06, 0.06)], 0.011, 'steel', (0, -1, 0))
    m.rivets('gun', [(x, 0.131, q) for x in (-0.22, 0.2) for q in (-0.06, 0.06)], 0.011, 'steel', Y)
    for s in (1, -1):  # exhaust drums behind
        m.turn('gun', [(0.05, -0.46), (0.078, -0.44), (0.078, -0.24)], 'dark', (0, s * 0.085, 0.045), X, 22)
        m.hoop('gun', (-0.4, s * 0.085, 0.045), X, 0.078, 0.035, 0.012, 'copper', 22)
        for i in range(4):
            m.box('gun', (-0.32 + i * 0.022, s * 0.163, 0.045), (0.008, 0.006, 0.06), INK, edge=0)
        # Glowing coil in copper caps
        y, q = s * 0.17, 0.115
        m.turn('gun', [(0.034, -0.1), (0.034, 0.1)], '#5cc4ea', (0.0, y, q), X, 16, glow=0.85, edge=0)
        for i in range(6):
            m.ring('gun', (-0.08 + i * 0.032, y, q), 0.036, 0.009, '#bff1ff', X, 16, 6, glow=1.0)
        for e in (-1, 1):
            m.turn('gun', [(0.046, 0), (0.046, 0.045), (0.03, 0.06), (0.018, 0.065), (0.014, 0.085)], 'copper', (e * 0.1, y, q), (e, 0, 0), 16)
        m.tube('gun', [(0.18, y, q), (0.22, y, q), (0.23, y * 0.95, q - 0.03), (0.21, s * 0.13, q - 0.05)], 0.011, 'rust', 0.03, 8)
        # Copper cell under it
        m.turn('gun', [(0.026, -0.09), (0.04, -0.075), (0.04, 0.075), (0.026, 0.09)], 'copper', (-0.05, s * 0.165, 0.0), X, 16)
        for x in (-0.11, 0.01):
            m.hoop('gun', (x, s * 0.165, 0), X, 0.04, 0.016, 0.006, 'bronze', 16)
        m.tube('gun', [(0.04, s * 0.165, 0.0), (0.08, s * 0.17, -0.005), (0.12, s * 0.16, -0.03), (0.13, s * 0.125, -0.04)], 0.011, 'rust', 0.03, 8)
        m.tube('gun', [(-0.3, s * 0.1, -0.02), (-0.33, s * 0.13, -0.15), (-0.18, s * 0.15, -0.2), (-0.12, s * 0.12, -0.1)], 0.013, 'copper', 0.06, 8)
        # Two rails with the charge running between them
        y = s * 0.095
        for q in (0.062, -0.062):
            m.box('gun', (0.56, y, q), (0.86, 0.06, 0.05), 'steel')
            m.box('gun', (0.31, y, q), (0.2, 0.072, 0.062), 'iron')
            m.box('gun', (0.975, y, q), (0.05, 0.068, 0.058), 'iron')
        for i in range(5):
            m.ring('gun', (0.27 + i * 0.026, y, 0), 0.027, 0.011, '#ffb54a' if i % 2 else '#ff8d2a', X, 14, 6, glow=1.0)
        m.bolt_of('gun', (0.4, y, 0), (0.99, y, 0), 0.009, 0.017, 13, seed=3 + s)
    m.tube('gun', [(-0.1, 0.06, 0.17), (-0.06, 0.07, 0.24), (0.04, 0.13, 0.22), (0.1, 0.17, 0.16)], 0.011, 'rust', 0.04, 8)
    for y in (-0.025, 0.02):
        m.tube('gun', [(0.14, y, 0.17), (0.2, y, 0.2), (0.27, y, 0.13), (0.27, y, 0.03)], 0.012, 'copper', 0.05, 8)
    m.bone('hot', 'gun')
    for s in (1, -1):
        m.box('hot', (0.68, s * 0.095, 0), (0.62, 0.03, 0.062), '#d9fbff', glow=1.35, edge=0)
        m.box('hot', (0.68, s * 0.095, 0), (0.66, 0.05, 0.075), '#66d2f2', glow=1.0, alpha=0.6, edge=0)
    m.muzzle('gun', (1.02, 0, 0), 'spark', 0.44)

    def pose(t):
        k = fall(t, 0.5)
        m.pose('gun', (0, -3 * k, 0), (-0.13 * k, 0, 0), 1.1)
        m.show('hot', t is not None and t < 0.1)
    m.pose_fn = pose
    return m


# --- anti-air -----------------------------------------------------------------------

def tail(m, z, r=0.17):
    """Turning foot of a gun mount, with ribs."""
    m.turn('top', [(r * 1.45, z - 0.01), (r * 1.45, z + 0.02), (r, z + 0.04), (r * 0.85, z + 0.16)], 'dark', n=26)
    for i in range(10):
        c, s = cos(i / 10), sin(i / 10)
        m.panel('top', [(r * 1.4 * c, r * 1.4 * s, z + 0.02), (r * 0.85 * c, r * 0.85 * s, z + 0.15), (r * 0.8 * c, r * 0.8 * s, z + 0.02)], 0.022, 'dark', edge=0.004)


def flak_barrel(m, y, q, L, r=0.034, look='brass'):
    """Barrel with a recoil spring at its root and a heavy muzzle brake."""
    m.turn('gun', [(r * 1.75, -0.06), (r * 1.85, 0.0), (r * 1.85, 0.12), (r * 1.55, 0.14)], 'iron', (0, y, q), X, 20)
    m.barrel('gun', [(0.1, r * 0.95), (0.36, r * 0.95), (0.365, r * 1.35), (0.4, r * 1.35), (0.405, r), (L - 0.15, r * 0.9), (L - 0.145, r * 1.4), (L - 0.12, r * 1.4), (L - 0.11, r * 1.25), (L, r * 1.35)], look, r * 0.9, 0.09, y=y, z=q, n=18, edge=0.005)
    m.spring('gun', (0.14, y, q), (0.36, y, q), r * 1.32, r * 0.24, 7, 'bronze' if look == 'brass' else 'steel')
    m.muzzle('gun', (L, y, q), 'powder', 0.3)


def armour(m, w, gap, z0, h, look='iron', rust=False, top=0.34, x=0.24):
    """Two slanted plates either side of the barrels, folded back at the sides, over a low front."""
    for s in (1, -1):
        A, B = (x - 0.27, s * gap, h + top), (x - 0.25, s * (gap + (w - gap) * 0.62), h + top)
        C, D = (x, s * w, z0 + 0.17), (x + 0.015, s * gap, z0 + 0.17)
        E, F = (x - 0.33, s * (w + 0.075), z0 + 0.17), (x - 0.36, s * (w + 0.01), h + top * 0.55)
        o = 1 if s > 0 else -1
        m.panel('top', [D, C, B, A][::o], 0.03, look, 0.12, 0.034, 0.0125)
        m.panel('top', [C, E, F, B][::o], 0.03, look, 0.13, 0.034, 0.0125)
        # Sight slot
        at = [Vector(lerp(lerp(D, C, 0.45), lerp(A, B, 0.45), k)) for k in (0.52, 0.74)]
        n = (Vector(C) - Vector(D)).cross(Vector(A) - Vector(D)).normalized() * o
        u = (at[1] - at[0]).normalized()
        for r, d, c in ((0.034, 0.004, look), (0.022, 0.008, INK)):
            f = frame(n, u)
            pts = [(r * cos(i / 12), r * sin(i / 12) + (0.5 if i <= 6 else -0.5) * (at[1] - at[0]).length) for i in range(12)]
            bm = bmesh.new()
            lo = [bm.verts.new((a, b, -0.01)) for a, b in pts]
            hi = [bm.verts.new((a, b, d)) for a, b in pts]
            bm.faces.new(hi)
            bm.faces.new(lo[::-1])
            for i in range(12):
                bm.faces.new((lo[i], lo[(i + 1) % 12], hi[(i + 1) % 12], hi[i]))
            m._add('top', bm, Matrix.Translation((at[0] + at[1]) / 2) @ f, c, edge=0.003)
        m.panel('top', [(x - 0.03, s * (w - 0.02), z0 + 0.02), (x - 0.31, s * (w + 0.04), z0 + 0.02), E, C][::o], 0.03, look, 0.13, 0.03, 0.0125)
    m.panel('top', [(x - 0.03, -w + 0.02, z0 + 0.02), (x - 0.03, w - 0.02, z0 + 0.02), (x + 0.005, w, z0 + 0.175), (x + 0.005, -w, z0 + 0.175)], 0.03, look, 0.12, 0.03, 0.0125)


def antiair(v):
    if v == 'skyhook':
        return skyhook()
    if v == 'dual_purpose':
        return dual()
    quad = v == 'flak_battery'
    m = Model(1.5 if quad else 1.1, 1.2 if quad else 1.1, dirs=24, fire=(0,), end=0.12, seed=seed(v))
    m.kick = (0.03, 0, 0.26)
    z = m.turntable(0.42 if quad else 0.33, m.platform(), rim='copper' if quad else None)
    tail(m, z, 0.2 if quad else 0.17)
    h = z + 0.36
    w, gap = (0.38, 0.24) if quad else (0.285, 0.14)
    armour(m, w, gap, z + 0.02, h, 'rust' if quad else 'plate', x=0.29 if quad else 0.27, top=0.36)
    m.box('top', (-0.06, 0, z + 0.17), (0.4, w * 1.7, 0.05), 'dark')
    for s in (1, -1):
        m.side('top', [(-0.16, z + 0.19), (0.1, z + 0.19), (0.05, h + 0.05), (-0.09, h + 0.05)], s * (gap - 0.03), 0.035, 'dark')
    m.bone('gun', 'top', (-0.02, 0, h), (0, -33, 0))
    m.box('gun', (-0.17, 0, 0), (0.36, gap * 1.45, 0.2 if quad else 0.15), 'iron')
    m.box('gun', (-0.37, 0, 0.0), (0.06, gap * 1.1, 0.11), 'dark')
    for y in (-0.06, 0.06):
        m.turn('gun', [(0.028, -0.11), (0.034, -0.1), (0.034, 0.1), (0.024, 0.12)], 'dark', (-0.12, y, 0.1 if not quad else 0.13), X, 14)
    tubes = [(y, q) for y in (-0.13, 0.13) for q in (-0.06, 0.06)] if quad else [(-0.082, 0), (0.082, 0)]
    for y, q in tubes:
        flak_barrel(m, y, q, 0.86 if quad else 0.92, 0.037 if quad else 0.047)
    if quad:  # ammunition chests with belts into the breech
        for s in (1, -1):
            m.box('top', (-0.24, s * 0.4, z + 0.14), (0.26, 0.15, 0.22), 'olive')
            m.box('top', (-0.24, s * 0.4, z + 0.26), (0.28, 0.17, 0.03), 'dark')
            m.belt('top', [(-0.24, s * 0.36, z + 0.25), (-0.24, s * 0.33, z + 0.34), (-0.22, s * 0.2, h + 0.0)], X, 0.12, 0.016)
    else:
        m.turn('top', [(0.07, -0.05), (0.085, -0.04), (0.085, 0.04), (0.07, 0.05)], 'dark', (-0.22, -0.31, h - 0.05), X, 20)
        m.bolt('top', (-0.165, -0.31, h - 0.05), 0.026, 'iron', X)
        m.beam('top', (-0.22, -0.05, h - 0.06), (-0.22, -0.3, h - 0.05), 0.06, 0.05, 'dark')
        m.belt('top', [(-0.22, -0.31, h + 0.045), (-0.22, -0.375, h + 0.02), (-0.22, -0.4, h - 0.1), (-0.22, -0.385, z + 0.0)], X, 0.12, 0.0165)
        m.belt('top', [(-0.22, -0.31, h + 0.045), (-0.2, -0.13, h + 0.01)], X, 0.12, 0.0165)

    def pose(t):
        k = fall(t, 0.3)
        m.pose('gun', loc=(-0.1 * k, 0, 0))
    m.pose_fn = pose
    return m


def dual():
    m = Model(1.1, 1.1, dirs=24, fire=(0,), end=0.14, seed=61)
    m.kick = (0.04, 0, 0.34)
    z = m.turntable(0.33, m.platform(), rim='brass')
    tail(m, z)
    h = z + 0.36
    for s in (1, -1):
        m.side('top', [(-0.2, z + 0.13), (0.14, z + 0.13), (0.06, h + 0.05), (0.02, h + 0.08), (-0.05, h + 0.08), (-0.09, h + 0.05)], s * 0.15, 0.045, 'iron')
        m.bolt('top', (-0.015, s * 0.175, h), 0.05, 'brass', (0, s, 0))
    m.box('top', (-0.02, 0, z + 0.14), (0.36, 0.34, 0.05), 'dark')
    # Hand wheel and gear train at the side
    m.ring('top', (-0.12, -0.25, z + 0.24), 0.085, 0.012, 'brass', Y)
    for i in range(4):
        a = i / 8
        m.rod('top', (-0.12 + 0.085 * cos(a), -0.25, z + 0.24 + 0.085 * sin(a)), (-0.12 - 0.085 * cos(a), -0.25, z + 0.24 - 0.085 * sin(a)), 0.007, look='brass', seg=6)
    m.rod('top', (-0.12, -0.27, z + 0.24), (-0.12, -0.16, z + 0.24), 0.018, look='dark')
    m.gear('top', (0.02, -0.2, h - 0.09), 0.09, 'brass', Y, 14, 0.025)
    m.bone('gun', 'top', (-0.015, 0, h), (0, -20, 0))
    m.barrel('gun', [(-0.36, 0.05), (-0.34, 0.09), (-0.3, 0.1), (0.1, 0.1), (0.12, 0.07), (0.62, 0.058), (0.63, 0.085), (0.66, 0.088), (0.67, 0.072), (0.7, 0.072), (0.71, 0.088), (0.74, 0.088), (0.75, 0.075), (0.79, 0.075)], 'iron', 0.05, 0.12)
    for x, r in ((-0.26, 0.1), (0.06, 0.1), (0.3, 0.066)):
        m.band('gun', x, r, 'brass', 0.04, 0.012)
    m.turn('gun', [(0.03, -0.2), (0.042, -0.18), (0.042, 0.22), (0.03, 0.25), (0.016, 0.25), (0.016, 0.42)], 'brass', (0, 0, 0.125), X, 16)
    m.box('gun', (0.38, 0, 0.1), (0.04, 0.05, 0.08), 'dark')
    m.box('gun', (-0.36, 0, 0.0), (0.09, 0.13, 0.15), 'dark')
    # Shield with folded sides and two sight slits
    for s in (1, -1):
        o = 1 if s > 0 else -1
        a, b, c, d = (0.22, s * 0.075, -0.2), (0.2, s * 0.24, -0.17), (0.1, s * 0.25, 0.25), (0.12, s * 0.075, 0.3)
        m.panel('gun', [a, b, c, d][::o], 0.03, 'plate', 0.11, 0.032, 0.012, 'brass')
        m.panel('gun', [b, (0.02, s * 0.33, -0.13), (-0.03, s * 0.32, 0.18), c][::o], 0.03, 'plate', 0.12, 0.032, 0.012, 'brass')
        m.box('gun', (0.175, s * 0.155, 0.13), (0.03, 0.085, 0.024), INK, (0, -14, 0), edge=0)
    m.panel('gun', [(0.215, -0.08, -0.2), (0.215, 0.08, -0.2), (0.205, 0.08, -0.1), (0.205, -0.08, -0.1)], 0.028, 'plate')
    m.panel('gun', [(0.165, -0.08, 0.17), (0.165, 0.08, 0.17), (0.125, 0.08, 0.3), (0.125, -0.08, 0.3)], 0.028, 'plate')
    m.muzzle('gun', (0.79, 0, 0), 'powder', 0.42)

    def pose(t):
        k = fall(t, 0.34)
        m.pose('gun', (0, -3 * k, 0), (-0.13 * k, 0, 0))
    m.pose_fn = pose
    return m


def skyhook():
    m = Model(1.1, 1.1, dirs=24, fire=(0, 0.5), end=1.15, seed=31)
    z = m.turntable(0.33, m.platform(), rim='copper')
    m.turn('top', [(0.27, z - 0.01), (0.27, z + 0.02), (0.18, z + 0.04), (0.15, z + 0.12)], 'dark', n=26)
    h = z + 0.4
    m.beam('top', (-0.44, 0, z + 0.13), (0.24, 0, z + 0.13), 0.22, 0.07, 'wood')
    for s in (1, -1):
        m.side('top', [(-0.2, z + 0.16), (0.2, z + 0.16), (0.08, h + 0.05), (0.03, h + 0.08), (-0.03, h + 0.08), (-0.08, h + 0.05)], s * 0.16, 0.06, 'oak', grain=0)
        m.beam('top', (-0.2, s * 0.16, z + 0.17), (-0.07, s * 0.16, h + 0.05), 0.075, 0.018, 'iron', (-0.9, 0, 0.4))
        m.beam('top', (0.2, s * 0.16, z + 0.17), (0.07, s * 0.16, h + 0.05), 0.075, 0.018, 'iron', (0.9, 0, 0.4))
        m.bolt('top', (0, s * 0.19, h), 0.055, 'iron', (0, s, 0))
        # Reel of rope behind
        m.beam('top', (-0.34, s * 0.17, z + 0.14), (-0.34, s * 0.17, z + 0.32), 0.05, 0.03, 'iron', Y)
        m.turn('top', [(0.135, 0), (0.135, 0.02)], 'wood', (-0.34, s * 0.125, z + 0.31), (0, s, 0), 24, grain=0)
        m.hoop('top', (-0.34, s * 0.135, z + 0.31), Y, 0.13, 0.026, 0.012, 'iron', 24)
        m.bolt('top', (-0.34, s * 0.185, z + 0.31), 0.03, 'steel', (0, s, 0))
    m.rod('top', (-0.34, -0.12, z + 0.31), (-0.34, 0.12, z + 0.31), 0.06, look='wood')
    m.coil('top', (-0.34, -0.115, z + 0.31), (-0.34, 0.115, z + 0.31), 0.088, 0.017)
    m.beam('top', (-0.34, -0.22, z + 0.31), (-0.27, -0.23, z + 0.2), 0.022, 0.018, 'iron', Y)
    m.rod('top', (-0.27, -0.22, z + 0.2), (-0.27, -0.3, z + 0.2), 0.018, look='wood')
    m.bone('gun', 'top', (0, 0, h), (0, -38, 0))
    m.barrel('gun', [(-0.36, 0.04), (-0.34, 0.09), (-0.28, 0.115), (0.02, 0.115), (0.05, 0.085), (0.38, 0.078), (0.39, 0.1), (0.46, 0.104)], 'copper', 0.066, 0.2)
    for x, r in ((-0.24, 0.115), (-0.02, 0.115), (0.22, 0.082)):
        m.band('gun', x, r, 'dark', 0.045, 0.013)
    m.turn('gun', [(0.024, 0), (0.03, 0.03), (0.045, 0.045), (0.03, 0.08), (0, 0.085)], 'dark', (-0.36, 0, 0), (-1, 0, 0), 14)
    m.rope('top', [(-0.34, 0, z + 0.4), (-0.16, 0, h + 0.1), (0.2, 0.0, h + 0.33)], 0.011)
    m.bone('spear', 'gun')
    m.rod('spear', (0.3, 0, 0), (0.86, 0, 0), 0.028, look='wood', seg=12)
    m.hoop('spear', (0.52, 0, 0), X, 0.028, 0.04, 0.01, 'iron', 14)
    m.hoop('spear', (0.83, 0, 0), X, 0.028, 0.05, 0.012, 'iron', 14)
    m.turn('spear', [(0.034, 0.84), (0.05, 0.88), (0.058, 0.9), (0, 1.12)], 'steel', (0, 0, 0), X, 6)
    for i in range(3):
        c, s = cos(i / 3 + 0.25), sin(i / 3 + 0.25)
        m.panel('spear', [(1.0, 0.02 * c, 0.02 * s), (0.8, 0.14 * c, 0.14 * s), (0.9, 0.03 * c, 0.03 * s)], 0.024, 'steel', edge=0.005)
    m.muzzle('gun', (0.5, 0, 0), 'powder', 0.4)

    def pose(t):
        k = fall(t, 0.6)
        m.pose('gun', loc=(-0.13 * k, 0, 0))
        out = t is None or t > 0.6
        m.pose('spear', loc=(0 if t is None else keys(t, (0.6, -0.5), (1.1, 0.0)), 0, 0), scale=1 if out else 0)
    m.pose_fn = pose
    return m

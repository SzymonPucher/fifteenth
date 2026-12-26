"""Machines that aim and shoot: cannon, gatling and mortar. Each builder takes the machine's id."""
import math

from kit import *  # noqa: F401,F403

seed = lambda v: sum(map(ord, v))


# --- cannons ---------------------------------------------------------------------

def carriage(m, z, wide, axle, front=0.2, rear=0.15, wood='oak', iron='iron', gear='brass', L=1.0):
    """Stepped timber cheeks edged with iron, on four wheels. The gun lies at height z + 0.6 over x = 0.035."""
    top = [(-0.56 * L, z + 0.2), (-0.56 * L, z + 0.36), (-0.34 * L, z + 0.36), (-0.24 * L, z + 0.42), (-0.08, z + 0.56), (0.15, z + 0.56), (0.26, z + 0.2)]
    for s in (1, -1):
        y = s * wide
        m.side('top', [(-0.55 * L, z + 0.17)] + [(x * 0.985, q - 0.012) for x, q in top[1:-1]] + [(0.3, z + 0.17)], y, 0.055, wood)
        for a, b in zip(top[1:], top[2:]):
            m.beam('top', (a[0], y, a[1]), (b[0], y, b[1]), 0.085, 0.045, iron)
        m.beam('top', (-0.56 * L, y, z + 0.16), (-0.56 * L, y, z + 0.38), 0.085, 0.05, iron, up=X)
        m.rivets('top', [(a[0] + (b[0] - a[0]) * k, y + s * 0.044, a[1] + (b[1] - a[1]) * k) for a, b in zip(top[1:], top[2:]) for k in (0.25, 0.75)], 0.012, 'steel', (0, s, 0))
        m.gear('top', (-0.24 * L, y + s * 0.034, z + 0.29), 0.115, gear, (0, s, 0), thick=0.024)
        m.turn('top', [(0.085, -0.055), (0.085, 0.055), (0.07, 0.065)], iron, (0.035, y, z + 0.6), (0, s, 0), 20)
        m.turn('top', [(0.045, 0), (0.045, 0.02), (0.03, 0.028), (0, 0.03)], 'rust', (0.035, y + s * 0.062, z + 0.6), (0, s, 0), 16)
        m.box('top', (0.035, y, z + 0.55), (0.24, 0.09, 0.05), iron)
        m.box('top', (0.29, s * (wide + 0.005), z + 0.22), (0.05, 0.1, 0.16), iron)
        m.wheel('top', (0.17, s * axle, z + front), front, 0.07)
        m.wheel('top', (-0.42 * L, s * (axle - 0.015), z + rear), rear, 0.06, solid=True)
    m.rod('top', (0.17, -axle, z + front), (0.17, axle, z + front), 0.032, look='dark')
    m.rod('top', (-0.42 * L, -axle, z + rear), (-0.42 * L, axle, z + rear), 0.028, look='dark')
    for x, q, look in ((0.25, 0.2, 'wood'), (-0.5 * L, 0.24, 'wood'), (-0.14, 0.22, wood)):
        m.beam('top', (x, -wide - 0.03, z + q), (x, wide + 0.03, z + q), 0.09, 0.1, look)


def priming(m, x, r, y=0.0):
    """Pan and stopper on top of the breech."""
    m.box('gun', (x, y, r + 0.01), (0.1, 0.09, 0.03), 'iron')
    m.turn('gun', [(0.022, 0), (0.022, 0.05), (0.036, 0.055), (0.036, 0.075), (0.02, 0.08), (0.02, 0.105), (0.03, 0.11), (0.028, 0.125), (0, 0.13)], 'steel', (x, y, r + 0.02), Z, 12)


def cannon(v):
    if v == 'siege_bombard':
        return siege_bombard()
    long, twin = v == 'long_cannon', v == 'twin_cannon'
    m = Model(1.6 if twin else 1.2, 1.2, seed=seed(v))
    m.kick = (0.13, 0, 0.32)
    z = m.platform()
    wide = 0.33 if twin else 0.225 if long else 0.235
    carriage(m, z, wide, wide + 0.14, gear='copper' if twin else 'brass')
    m.bone('gun', 'top', (0.035, 0, z + 0.6), (0, -5 if long else -3, 0))
    m.gear('gun', (-0.03, 0, -0.09), 0.15, 'bronze', Y, 16, 0.05, spokes=4)
    ys = (-0.15, 0.15) if twin else (0,)
    for y in ys:
        if long:
            prof = [(-0.58, 0.03), (-0.55, 0.09), (-0.5, 0.14), (-0.46, 0.158), (-0.1, 0.152), (0.1, 0.132), (0.98, 0.092), (1.0, 0.105), (1.04, 0.13), (1.1, 0.134), (1.12, 0.122)]
            bands, bore, trim = ((-0.44, 0.158), (-0.24, 0.155), (0.1, 0.133), (0.42, 0.118), (0.72, 0.105)), 0.078, 'brass'
        elif twin:
            prof = [(-0.54, 0.03), (-0.51, 0.08), (-0.46, 0.122), (-0.42, 0.135), (-0.1, 0.131), (0.1, 0.12), (0.62, 0.096), (0.645, 0.11), (0.68, 0.128), (0.735, 0.131), (0.755, 0.12)]
            bands, bore, trim = ((-0.4, 0.135), (-0.16, 0.132), (0.14, 0.119), (0.56, 0.1)), 0.078, 'copper'
        else:
            prof = [(-0.6, 0.03), (-0.57, 0.1), (-0.51, 0.16), (-0.47, 0.18), (-0.1, 0.174), (0.1, 0.16), (0.66, 0.124), (0.69, 0.14), (0.73, 0.166), (0.79, 0.17), (0.815, 0.155)]
            bands, bore, trim = ((-0.44, 0.18), (-0.22, 0.177), (0.14, 0.157), (0.6, 0.128)), 0.105, 'brass'
        m.barrel('gun', prof, 'dark' if long else 'iron', bore, y=y)
        m.turn('gun', [(0.035, -0.02), (0.04, 0.02), (0.058, 0.045), (0.062, 0.07), (0.042, 0.1), (0, 0.11)], 'iron', (prof[0][0], y, 0), (-1, 0, 0), 16)
        for x, r in bands:
            m.band('gun', x, r, trim, 0.052, y=y)
        priming(m, -0.32, prof[3][1], y)
        m.muzzle('gun', (prof[-1][0], y, 0), 'powder', 0.34 if twin else 0.4 if long else 0.46)
    if twin:  # the two barrels are strapped together
        m.box('gun', (-0.02, 0, 0), (0.12, 0.34, 0.13), 'dark')
        m.box('gun', (0.36, 0, 0), (0.06, 0.26, 0.1), 'copper')
    if long:  # a fork carries the weight in front
        for s in (1, -1):
            m.beam('top', (0.28, s * 0.13, z + 0.18), (0.62, s * 0.05, z + 0.5), 0.05, 0.05, 'iron')
        m.box('top', (0.63, 0, z + 0.52), (0.07, 0.19, 0.06), 'iron')
        m.hoop('gun', (0.6, 0, 0), X, 0.111, 0.05, 0.022, 'iron')
    return m


def siege_bombard():
    m = Model(1.6, 1.6, dirs=24, seed=5)
    m.kick = (0.16, 0, 0.5)
    z = m.platform(h=0.12, cut=0.24)
    # Stacked shot
    for x, y, q in ((0.5, -0.56, 0), (0.36, -0.62, 0), (0.56, -0.42, 0), (0.46, -0.52, 0.1)):
        m.ball('base', (x, y, z + 0.085 + q), 0.088, 'dark')
    # Timber sledge strapped with iron
    for s in (1, -1):
        m.beam('top', (-0.68, s * 0.33, z + 0.13), (0.6, s * 0.33, z + 0.13), 0.17, 0.22, 'wood')
        m.beam('top', (-0.44, s * 0.33, z + 0.3), (0.5, s * 0.33, z + 0.3), 0.15, 0.13, 'oak')
        for x in (-0.6, -0.12, 0.44):
            m.box('top', (x, s * 0.33, z + 0.18), (0.09, 0.2, 0.33), 'iron')
            m.rivets('top', [(x, s * 0.432, z + 0.1), (x, s * 0.432, z + 0.27)], 0.017, 'steel', (0, s, 0))
        m.box('top', (0.61, s * 0.33, z + 0.13), (0.05, 0.19, 0.24), 'iron')
        m.side('top', [(-0.12, z + 0.35), (0.34, z + 0.35), (0.24, z + 0.62), (0.0, z + 0.62)], s * 0.34, 0.11, 'iron')
        m.turn('top', [(0.12, -0.07), (0.12, 0.07), (0.1, 0.085)], 'iron', (0.12, s * 0.36, z + 0.6), (0, s, 0), 22)
        m.bolt('top', (0.12, s * 0.45, z + 0.6), 0.06, 'rust', (0, s, 0))
        m.chain('top', [(-0.56, s * 0.44, z + 0.24), (-0.36, s * 0.46, z + 0.14), (-0.14, s * 0.44, z + 0.24)], 0.055, 0.013)
    for x in (-0.62, -0.2, 0.2, 0.54):
        m.beam('top', (x, -0.36, z + 0.1), (x, 0.36, z + 0.1), 0.12, 0.12, 'oak')
    m.bone('gun', 'top', (0.12, 0, z + 0.6), (0, -14, 0))
    m.barrel('gun', [(-0.82, 0.05), (-0.8, 0.12), (-0.74, 0.19), (-0.46, 0.2), (-0.44, 0.29), (-0.4, 0.325), (0.42, 0.3), (0.45, 0.335), (0.5, 0.37), (0.6, 0.375), (0.63, 0.345)], 'iron', 0.25, 0.4, n=36)
    for x, r in ((-0.68, 0.2), (-0.36, 0.323), (-0.14, 0.317), (0.08, 0.31), (0.3, 0.304)):
        m.band('gun', x, r, 'rust', 0.075, 0.022, studs=14)
    m.turn('gun', [(0.05, 0), (0.06, 0.04), (0.08, 0.07), (0.05, 0.12), (0, 0.13)], 'iron', (-0.82, 0, 0), (-1, 0, 0), 16)
    for s in (1, -1):  # lifting rings
        m.ring('gun', (0.2, s * 0.1, 0.34), 0.055, 0.015, 'steel', Y)
    m.muzzle('gun', (0.63, 0, 0), 'powder', 0.72)
    return m


# --- gatlings ----------------------------------------------------------------------

def gatling(v):
    rotary, heavy, flak = v == 'rotary_gun', v == 'heavy_gatling', v == 'flak_gatling'
    k = 1.26 if heavy else 1.0
    m = Model(1.3 if heavy else 1.0, 1.3 if heavy else 1.0, dirs=24, fire=(0, 0.04, 0.08), end=0.12, loop=True, seed=seed(v))
    z = m.platform()
    # Four bolted legs round a pivot
    for i in range(4):
        c, s = cos(i / 4), sin(i / 4)
        m.beam('base', (0.09 * k * c, 0.09 * k * s, z + 0.24 * k), (0.35 * k * c, 0.35 * k * s, z + 0.045), 0.075 * k, 0.06 * k, 'dark')
        m.box('base', (0.36 * k * c, 0.36 * k * s, z + 0.016), (0.16 * k, 0.16 * k, 0.032), 'dark', (0, 0, i * 90))
        m.bolt('base', (0.4 * k * c + 0.045 * s, 0.4 * k * s + 0.045 * c, z + 0.03), 0.02)
        m.bolt('base', (0.4 * k * c - 0.045 * s, 0.4 * k * s - 0.045 * c, z + 0.03), 0.02)
        m.turn('base', [(0.034 * k, -0.05 * k), (0.034 * k, 0.05 * k)], 'iron', (0.13 * k * c, 0.13 * k * s, z + 0.23 * k), (-s, c, 0), 12)
    m.turn('base', [(0.05 * k, z + 0.1 * k), (0.07 * k, z + 0.13 * k), (0.07 * k, z + 0.2 * k), (0.15 * k, z + 0.21 * k), (0.165 * k, z + 0.24 * k), (0.165 * k, z + 0.33 * k), (0.14 * k, z + 0.355 * k)], 'dark', n=26)
    m.rivets('base', [(0.165 * k * cos(i / 12), 0.165 * k * sin(i / 12), z + 0.285 * k) for i in range(12)], 0.013, 'rust', [(cos(i / 12), sin(i / 12), 0) for i in range(12)])
    m.turn('top', [(0.12 * k, z + 0.355 * k), (0.12 * k, z + 0.38 * k), (0.09 * k, z + 0.4 * k), (0.09 * k, z + 0.47 * k)], 'iron', n=22)
    h = z + 0.64 * k
    for s in (1, -1):
        m.side('top', [(-0.09 * k, z + 0.4 * k), (0.09 * k, z + 0.4 * k), (0.075 * k, h + 0.02), (0.03 * k, h + 0.07 * k), (-0.03 * k, h + 0.07 * k), (-0.075 * k, h + 0.02)], s * 0.2 * k, 0.04 * k, 'dark')
        m.bolt('top', (0, s * 0.222 * k, h), 0.05 * k, 'iron', (0, s, 0))
        m.rivets('top', [(0, s * 0.222 * k, z + 0.46 * k)], 0.018, 'steel', (0, s, 0))
    m.box('top', (0, 0, z + 0.43 * k), (0.17 * k, 0.42 * k, 0.05 * k), 'dark')
    m.bone('gun', 'top', (0, 0, h), (0, -44 if flak else -4, 0))
    body, trim, tube = ('copper', 'brass', 'brass') if rotary else ('iron', 'brass', 'steel') if heavy else ('iron', 'copper', 'iron') if flak else ('iron', 'brass', 'brass')
    # Receiver
    m.turn('gun', [(0.09 * k, -0.47 * k), (0.14 * k, -0.45 * k), (0.165 * k, -0.41 * k), (0.165 * k, -0.03 * k)], body, (0, 0, 0), X, 30)
    m.band('gun', -0.385 * k, 0.165 * k, trim, 0.05 * k, 0.016 * k, studs=12)
    m.turn('gun', [(0.17 * k, -0.075 * k), (0.192 * k, -0.06 * k), (0.192 * k, 0.0), (0.175 * k, 0.03 * k), (0.15 * k, 0.05 * k)], trim, (0, 0, 0), X, 30)
    m.rivets('gun', [(-0.03 * k, 0.192 * k * cos(i / 14), 0.192 * k * sin(i / 14)) for i in range(14)], 0.011, trim, [(0, cos(i / 14), sin(i / 14)) for i in range(14)])
    # Turning barrels
    n, L, ring, br = (8, 0.44, 0.112, 0.029) if rotary else (6, 0.72 * k, 0.095 * k, 0.034 * k)
    if flak:
        L = 0.62
    m.bone('spin', 'gun')
    m.rod('spin', (0, 0, 0), (L - 0.04, 0, 0), 0.03 * k, look='dark')
    for i in range(n):
        y, q = ring * cos(i / n), ring * sin(i / n)
        end = [(L - 0.08, br), (L - 0.02, br * 1.7), (L + 0.03, br * 1.75)] if flak else [(L - 0.05, br), (L - 0.045, br * 1.25), (L, br * 1.25)]
        m.barrel('spin', [(0.02, br)] + end, tube, br * (1.2 if flak else 0.72), 0.05, y=y, z=q, n=12, edge=0.004)
    for x in ((0.12 * k, 0.4 * k, L - 0.09 * k) if not rotary else (0.12, L - 0.08)):
        m.turn('spin', [(ring + br * 0.6, x - 0.024 * k), (ring + br * 1.45, x - 0.024 * k), (ring + br * 1.45, x + 0.024 * k), (ring + br * 0.6, x + 0.024 * k)], trim, (0, 0, 0), X, 28)
    # Crank with a wooden grip
    m.turn('gun', [(0.04 * k, 0), (0.04 * k, 0.035 * k), (0.025 * k, 0.045 * k)], 'dark', (-0.33 * k, -0.155 * k, 0.03), (0, -1, 0), 14)
    m.bone('crank', 'gun', (-0.33 * k, -0.2 * k, 0.03))
    m.beam('crank', (0, 0, 0.03), (0.015, -0.012, -0.19 * k), 0.034, 0.024, trim, Y)
    m.turn('crank', [(0.028, -0.02), (0.028, 0.02)], trim, (0, 0, 0), Y, 12)
    m.turn('crank', [(0.018, 0), (0.03, 0.02), (0.032, 0.07), (0.028, 0.14), (0.02, 0.155)], 'wood', (0.015, -0.02, -0.19 * k), (0, -1, 0), 12)
    # Sight, lid and gear on top
    m.turn('gun', [(0.05, 0), (0.05, 0.02), (0.027, 0.032), (0.027, 0.1), (0.036, 0.105), (0.036, 0.125), (0.022, 0.13)], trim, (-0.27 * k, 0, 0.16 * k), Z, 14)
    m.box('gun', (-0.12 * k, 0, 0.165 * k), (0.15 * k, 0.13 * k, 0.026), trim)
    m.rivets('gun', [(-0.12 * k + a * 0.058 * k, b * 0.048 * k, 0.178 * k) for a in (-1, 1) for b in (-1, 1)], 0.011, trim)
    m.gear('gun', (-0.015 * k, 0.12 * k, 0.15 * k), 0.125 * k, trim, X, 16, 0.03)

    def drum(s, x=-0.17 * k):
        """Round magazine on the gun's side, its belt climbing into the receiver."""
        y, q, r = s * 0.27 * k, -0.17 * k, 0.12 * k
        for i in range(20):
            a = i / 20
            m.turn('gun', [(0.013 * k, -0.055 * k), (0.013 * k, 0.035 * k), (0.007 * k, 0.05 * k), (0, 0.062 * k)], 'brass', (x, y + r * 0.92 * cos(a), q + r * 0.92 * sin(a)), X, 8, edge=0)
        for e in (-0.066 * k, 0.066 * k):
            m.turn('gun', [(r * 1.08, -0.008), (r * 1.08, 0.008)], trim, (x + e, y, q), X, 26)
        m.turn('gun', [(r * 0.8, -0.05 * k), (r * 0.8, 0.05 * k)], 'dark', (x, y, q), X, 20)
        m.bolt('gun', (x + 0.074 * k, y, q), 0.03 * k, trim, X)
        m.belt('gun', [(x, y + s * 0.03 * k, q + r), (x, y - s * 0.01 * k, q + r + 0.08 * k), (x, s * 0.165 * k, 0.07 * k)], X, 0.115 * k, 0.0145 * k)
        m.box('gun', (x, s * 0.158 * k, 0.055 * k), (0.21 * k, 0.045 * k, 0.13 * k), 'dark')
    if rotary:  # a flat pan of rounds on top, and a little boiler that spins it
        m.turn('gun', [(0.17, 0), (0.175, 0.012), (0.175, 0.055), (0.15, 0.075), (0.04, 0.085)], 'brass', (-0.14, 0, 0.2), Z, 26)
        for i in range(18):
            a = i / 18
            m.rod('gun', (-0.14 + 0.06 * cos(a), 0.06 * sin(a), 0.283), (-0.14 + 0.145 * cos(a), 0.145 * sin(a), 0.276), 0.009, look='dark', seg=6)
        m.turn('top', [(0.1, z + 0.36), (0.125, z + 0.38), (0.125, z + 0.66), (0.09, z + 0.73), (0.045, z + 0.75), (0.045, z + 0.9), (0.06, z + 0.91), (0.06, z + 0.94), (0.04, z + 0.94)], 'copper', (-0.36, 0.13, 0), Z, 22)
        for q in (0.42, 0.62):
            m.hoop('top', (-0.36, 0.13, z + q), Z, 0.125, 0.03, 0.01, 'brass', 22)
        m.pipe('top', [(-0.36, 0.02, z + 0.56), (-0.36, -0.08, z + 0.6), (-0.3, -0.1, h)], 0.02, 'copper')
    else:
        drum(-1)
        if heavy:
            drum(1)
    if heavy:  # riveted shields either side
        for s in (1, -1):
            f = [(0.14, s * 0.24, -0.16), (0.02, s * 0.52, -0.16), (0.0, s * 0.52, 0.18), (0.05, s * 0.42, 0.33), (0.11, s * 0.24, 0.33)]
            m.panel('gun', f if s < 0 else f[::-1], 0.03, 'iron', 0.12)
    if flak:
        m.ring('gun', (0.1, 0, 0.3), 0.1, 0.011, 'brass', X)
        m.ring('gun', (0.1, 0, 0.3), 0.045, 0.008, 'brass', X)
        for a in (0, 0.25, 0.5, 0.75):
            m.rod('gun', (0.1, 0.045 * cos(a), 0.3 + 0.045 * sin(a)), (0.1, 0.1 * cos(a), 0.3 + 0.1 * sin(a)), 0.007, look='brass', seg=6)
    m.muzzle('gun', (L + 0.02, 0, ring), 'powder', 0.26 * k)

    def pose(t):
        i = 0 if t is None else round(t / 0.04)  # the first is the gun at rest
        m.pose('spin', (i * 360 / n / 3, 0, 0))
        m.pose('crank', (0, i * 120, 0))
        m.pose('gun', loc=(-0.018 * (i % 2), 0, 0))
    m.pose_fn = pose
    return m


# --- the tally gun -----------------------------------------------------------------

def tally(v):
    """A heavy siege rifle with an abacus standing across its breech; a shot rattles the beads over."""
    m = Model(1.5, 1.3, dirs=32, fire=(0, 0.1), end=0.22, seed=seed(v))
    m.kick = (0.12, 0, 0.3)
    z = m.turntable(0.44, m.platform(cut=0.25), rim='brass')
    m.turn('top', [(0.38, z - 0.01), (0.38, z + 0.03), (0.33, z + 0.05)], 'dark', n=32)
    h = z + 0.5
    # Riveted cheeks, braced in front and behind
    for s in (1, -1):
        y = s * 0.26
        m.side('top', [(-0.4, z + 0.03), (0.34, z + 0.03), (0.3, z + 0.2), (0.12, h + 0.06), (0.05, h + 0.1), (-0.07, h + 0.1), (-0.14, h + 0.06), (-0.4, z + 0.24)], y, 0.06, 'iron')
        for a, b in (((-0.4, z + 0.05), (0.34, z + 0.05)), ((0.32, z + 0.12), (0.12, h + 0.04)), ((-0.4, z + 0.22), (-0.14, h + 0.05))):
            m.beam('top', (a[0], y, a[1]), (b[0], y, b[1]), 0.095, 0.035, 'brass', edge=0.006)
        m.turn('top', [(0.1, -0.05), (0.1, 0.05), (0.08, 0.062)], 'dark', (0, y, h), (0, s, 0), 24)
        m.bolt('top', (0, y + s * 0.062, h), 0.055, 'brass', (0, s, 0))
        m.gear('top', (-0.24, y + s * 0.045, z + 0.17), 0.12, 'brass', (0, s, 0), thick=0.024)
        m.rivets('top', [(x, y + s * 0.031, z + 0.11) for x in (-0.06, 0.06, 0.18)], 0.015, 'steel', (0, s, 0))
    for x in (-0.36, 0.26):
        m.box('top', (x, 0, z + 0.1), (0.08, 0.5, 0.1), 'dark')
    m.bone('gun', 'top', (0, 0, h), (0, -4, 0))
    m.rod('gun', (0, -0.24, 0), (0, 0.24, 0), 0.06, look='dark')
    m.barrel('gun', [(-0.6, 0.06), (-0.57, 0.14), (-0.5, 0.2), (-0.12, 0.2), (-0.08, 0.17), (0.2, 0.155), (0.82, 0.115), (0.84, 0.15), (0.9, 0.165), (1.0, 0.165), (1.02, 0.15)], 'dark', 0.1, 0.24, n=34)
    for x, r in ((-0.46, 0.2), (-0.16, 0.2), (0.2, 0.157)):
        m.band('gun', x, r, 'brass', 0.055, 0.016, studs=14)
    # Notches: one red ring after another down the barrel
    for i in range(7):
        x = 0.3 + i * 0.068
        m.hoop('gun', (x, 0, 0), X, 0.155 - (x - 0.2) * 0.0645, 0.026, 0.01, 'red', 28)
    m.turn('gun', [(0.04, 0), (0.05, 0.03), (0.07, 0.06), (0.045, 0.11), (0, 0.12)], 'brass', (-0.6, 0, 0), (-1, 0, 0), 16)
    # The abacus, leaning back a little, faces both ways
    f0, f1, w = 0.2, 0.68, 0.31
    lean = lambda q: -0.3 - (q - f0) * 0.12
    for s in (1, -1):
        m.beam('gun', (lean(f0 - 0.04), s * w, f0 - 0.04), (lean(f1 + 0.03), s * w, f1 + 0.03), 0.055, 0.075, 'oak', X)
        m.ball('gun', (lean(f1 + 0.06), s * w, f1 + 0.06), 0.036, 'brass', seg=(12, 8))
        m.beam('gun', (-0.3, s * 0.16, 0.1), (lean(f0), s * (w - 0.02), f0), 0.05, 0.05, 'iron')
    for q in (f0, f1):
        m.beam('gun', (lean(q), -w - 0.03, q), (lean(q), w + 0.03, q), 0.05, 0.075, 'oak', X)
    rows = [f0 + 0.1 + i * 0.095 for i in range(4)]
    for i, q in enumerate(rows):
        m.rod('gun', (lean(q), -w, q), (lean(q), w, q), 0.009, look='steel', seg=8)
        m.bone(f'row{i}', 'gun', (lean(q), 0, q))
        look = 'red' if i % 2 == 0 else 'brass'
        n = 5 - i % 2
        for k in range(n):
            m.turn(f'row{i}', [(0.012, -0.027), (0.036, -0.018), (0.042, 0), (0.036, 0.018), (0.012, 0.027)], look, (0, -0.25 + k * 0.058, 0), Y, 14, edge=0)
        m.turn('gun', [(0.012, -0.027), (0.036, -0.018), (0.042, 0), (0.036, 0.018), (0.012, 0.027)], look, (lean(q), 0.25, q), Y, 14, edge=0)
    m.muzzle('gun', (1.02, 0, 0), 'powder', 0.56)

    def pose(t):
        k = fall(t, 0.3)
        m.pose('gun', (0, -3 * k, 0))
        for i in range(4):
            m.pose(f'row{i}', loc=(0, 0.2 * k * (1 - 0.2 * (i % 3)), 0))
    m.pose_fn = pose
    return m


# --- mortars -------------------------------------------------------------------------

def trestle(m, z, y, look='wood', iron='iron', h=0.62):
    """Timber bed with an A-frame on either side, its front legs clad in iron. The barrel hangs at height z + h."""
    for s in (1, -1):
        q = s * y
        m.beam('top', (-0.56, q, z + 0.1), (0.5, q, z + 0.1), 0.12, 0.13, look)
        m.box('top', (0.5, q, z + 0.1), (0.1, 0.135, 0.15), iron)
        m.bolt('top', (0.55, q, z + 0.1), 0.028, 'steel', X)
        m.bolt('top', (0.5, q + s * 0.068, z + 0.1), 0.028, 'steel', (0, s, 0))
        m.beam('top', (-0.38, q, z + 0.16), (-0.02, q, z + h), 0.09, 0.085, look, Y)
        m.beam('top', (0.02, q, z + 0.16), (0.02, q, z + h), 0.09, 0.075, look, Y)
        m.beam('top', (0.42, q, z + 0.16), (0.06, q, z + h), 0.09, 0.085, look, Y)
        for k0, k1 in ((0.0, 1.0),):
            m.beam('top', (0.462 - 0.36 * k0, q, z + 0.17 + (h - 0.16) * k0), (0.462 - 0.36 * k1, q, z + 0.17 + (h - 0.16) * k1), 0.1, 0.022, iron, (0.8, 0, 0.6))
        m.rivets('top', [(0.474 - 0.36 * k, q, z + 0.18 + (h - 0.16) * k) for k in (0.1, 0.35, 0.6, 0.82)], 0.016, 'steel', (0.8, 0, 0.62))
        m.rivets('top', [(-0.3, q + s * 0.06, z + 0.1), (-0.08, q + s * 0.06, z + 0.1), (0.2, q + s * 0.06, z + 0.1)], 0.018, iron, (0, s, 0))
        m.turn('top', [(0.115, -0.06), (0.115, 0.06), (0.1, 0.075), (0.07, 0.078), (0.06, 0.066)], iron, (0.02, q, z + h), (0, s, 0), 26)
        m.bolt('top', (0.02, q + s * 0.066, z + h), 0.055, 'dark', (0, s, 0))
        for x in (-0.46, 0.34):
            m.turn('top', [(0.075, 0), (0.075, 0.045), (0.055, 0.055), (0.035, 0.05), (0.03, 0.075), (0, 0.08)], iron, (x, q + s * 0.062, z + 0.08), (0, s, 0), 18)
    for x in (-0.5, 0.48):
        m.beam('top', (x, -y, z + 0.1), (x, y, z + 0.1), 0.11, 0.12, look)
    # Elevating shaft and its hand wheel on the far side
    m.rod('top', (0.28, -y + 0.05, z + 0.24), (0.28, y + 0.16, z + 0.32), 0.028, look='dark')
    for k in (0.3, 0.42, 0.54):
        m.turn('top', [(0.05, -0.02), (0.05, 0.02)], 'copper', (0.28, -y + 0.05 + (2 * y + 0.11) * k, z + 0.24 + 0.08 * k), (0, 1, 0.13), 16)
    c = (0.28, y + 0.16, z + 0.33)
    m.ring('top', c, 0.14, 0.02, 'dark', Y)
    for i in range(6):
        a = i / 6 + 0.05
        m.rod('top', c, (c[0] + 0.21 * cos(a), c[1], c[2] + 0.21 * sin(a)), 0.012, 0.012, 'wood', 8)
        m.ball('top', (c[0] + 0.21 * cos(a), c[1], c[2] + 0.21 * sin(a)), 0.019, 'wood', seg=(10, 6))


def mortar(v):
    heavy, scatter, fire = v == 'heavy_mortar', v == 'scatter_mortar', v == 'incendiary_mortar'
    m = Model(1.4, 1.4, dirs=24, seed=seed(v))
    m.kick = (0.06, 0.05, 0.36)
    z = m.platform(cut=0.25)
    look, trim = {'mortar': ('brass', 'bronze'), 'heavy_mortar': ('dark', 'brass'), 'scatter_mortar': ('iron', 'brass'), 'incendiary_mortar': ('copper', 'dark')}[v]
    R1 = 0.31 if heavy else 0.245
    trestle(m, z, R1 + 0.09, 'oak' if heavy or fire else 'wood')
    m.bone('gun', 'top', (0.02, 0, z + 0.62), (0, -50, 0))
    L = 0.46 if heavy else 0.52
    for s in (1, -1):
        m.rod('gun', (0, s * R1 * 0.9, 0), (0, s * (R1 + 0.06), 0), 0.07, look='dark')
    if scatter:
        tubes = [(0.0, 0.0)] + [(0.155 * cos(i / 6), 0.155 * sin(i / 6)) for i in range(6)]
        m.turn('gun', [(0.1, -0.36), (0.2, -0.33), (0.24, -0.27), (0.24, -0.1), (0.2, -0.08)], 'dark', (0, 0, 0), X, 30)
        for y, q in tubes:
            m.barrel('gun', [(-0.12, 0.07), (L - 0.08, 0.07), (L - 0.07, 0.083), (L, 0.083)], look, 0.056, 0.16, y=y, z=q, n=18, edge=0.006)
        for x in (0.02, 0.32):
            m.band('gun', x, 0.232, trim, 0.06, 0.02, studs=14)
        m.muzzle('gun', (L, 0, 0.1), 'powder', 0.46)
    else:
        m.barrel('gun', [(-0.4, R1 * 0.3), (-0.37, R1 * 0.7), (-0.3, R1 * 0.96), (-0.22, R1 * 1.04), (0.1, R1 * 1.03), (L - 0.13, R1 * 0.97), (L - 0.11, R1 * 1.1), (L - 0.06, R1 * 1.17), (L - 0.01, R1 * 1.17), (L, R1 * 1.1)], look, R1 * 0.78, 0.34, n=36)
        for x, r in ((-0.2, 1.045), (0.08, 1.035)) + (((-0.06, 1.045),) if heavy else ()):
            m.band('gun', x, R1 * r, trim, 0.055, 0.013, studs=16)
        m.muzzle('gun', (L, 0, 0), 'powder', 0.74 if heavy else 0.62)
    m.pipe('gun', [(-0.12, 0, R1 * 0.98), (-0.12, 0, R1 + 0.1), (0.08, 0, R1 + 0.1), (0.08, 0, R1 * 0.98)], 0.017, 'iron', 0.03)
    if heavy:  # shells stand ready
        for x, y in ((-0.1, -0.56), (0.06, -0.57)):
            m.turn('base', [(0.07, 0), (0.078, 0.03), (0.078, 0.12), (0.055, 0.2), (0, 0.26)], 'dark', (x, y, z), Z, 16)
            m.hoop('base', (x, y, z + 0.06), Z, 0.078, 0.025, 0.006, 'brass', 16)
    if fire:
        # Glowing bore, an oil drum behind and the pipe that feeds it
        m.turn('gun', [(R1 * 0.74, L - 0.16), (R1 * 0.74, L - 0.12), (0, L - 0.08)], '#ff9a35', (0, 0, 0), X, 22, glow=1.15, edge=0)
        m.turn('gun', [(R1 * 0.45, L - 0.12), (R1 * 0.4, L - 0.07), (0, L - 0.03)], '#ffd98a', (0, 0, 0), X, 18, glow=1.2, edge=0)
        m.turn('top', [(0.1, -0.22), (0.13, -0.2), (0.13, 0.2), (0.1, 0.22)], 'red', (-0.46, 0, z + 0.3), Y, 24)
        for y in (-0.12, 0.12):
            m.hoop('top', (-0.46, y, z + 0.3), Y, 0.13, 0.035, 0.01, 'dark', 24)
        m.pipe('top', [(-0.46, 0.14, z + 0.42), (-0.46, 0.14, z + 0.56), (-0.24, 0.2, z + 0.62), (-0.16, 0.24, z + 0.56)], 0.022, 'copper')
    return m

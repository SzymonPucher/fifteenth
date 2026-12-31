"""Sunken Reliquary – saints, relics and the sea that will not let go of them."""
from math import atan2, cos as mcos, degrees, radians, sin as msin
from rig import Rig
from enemies import sin, cos, swing, INK
from bodies import eyes, mouth, waddle, quadruped, scuttle, flap, sway, serpent, bob, topple

B, O, S = 'body', (0, 0, 0), (-1, 1)
BONE, OLD, MARROW = '#f3e6c0', '#cbb585', '#3a3140'
GOLD, WHITE, LINEN = '#ffc93c', '#fff8e6', '#e6d6ab'
GHOST, GLOW, WATER, FOAM = '#9be4ff', '#63d8ff', '#1f8fa8', '#e4fbff'
RED, PINK, CORAL, PURPLE = '#cf3a36', '#ff9aa6', '#ff6a3d', '#8a4bb0'
GREEN, KELP, KELPD = '#52a35a', '#9aa53a', '#5f7428'
WOOD, WOODD, BRONZE, STEEL, NAVY = '#a4623a', '#5f3a2c', '#cf9242', '#8ea3b5', '#474d9c'
SWARM, FLIERS = ('jawbone_crab',), ('bone_ray', 'ossuary_pelican')
ENEMIES = {}


def enemy(fn):
    n = fn.__name__
    ENEMIES[n] = (fn, 128, 1.0 if n in SWARM else 1.6, n not in FLIERS)
    return fn


def model(z, x=.32, y=.27, outline=.014):
    r = Rig(outline)
    r.shadow(x, y)
    r.bone(B, loc=(0, 0, z))
    return r


def pair(r, name, x, y, z, parent=B):
    return [r.bone(name + str(s), parent, (x, s * y, z)) for s in S]


def bone(r, b, a, c, w=.03, color=BONE):
    """A shaft with a knob at each end."""
    r.cone(b, a, c, w, w, color)
    r.ball(b, a, w * 1.6, color)
    r.ball(b, c, w * 1.6, color)


def skull(r, b, loc, s, color=BONE, eye=None):
    """A skull of radius s, and the bone of its jaw."""
    x, y, z = loc
    r.ball(b, loc, (s, s * .9, s * .92), color)
    r.ball(b, (x + .42 * s, y, z - .5 * s), (.55 * s, .6 * s, .42 * s), color)
    for d in S:
        r.ball(b, (x + .82 * s, y + d * .4 * s, z - .02 * s), (.22 * s, .27 * s, .3 * s), INK, outline=False)
        if eye:
            r.ball(b, (x + .99 * s, y + d * .42 * s, z - .02 * s), .14 * s, eye, glow=1.8, outline=False)
    r.ball(b, (x + .98 * s, y, z - .36 * s), (.07 * s, .09 * s, .12 * s), INK, outline=False)
    j = r.bone(f'jaw{len(r.bones)}', b, (x + .1 * s, y, z - .72 * s))
    r.box(j, (.42 * s, 0, -.16 * s), (.75 * s, .88 * s, .22 * s), color, bevel=.05 * s)
    for i in range(4):
        r.box(j, (.78 * s, (i - 1.5) * .2 * s, .0), (.08 * s, .14 * s, .16 * s), WHITE, outline=False, bevel=0)
    return j


def chest(r, b, z, w=.15, n=3):
    """A dark hollow with ribs around it."""
    r.ball(b, (0, 0, z), (w * .72, w * .9, w * 1.15), MARROW)
    for i in range(n):
        h = z + (i - (n - 1) / 2) * w * .68
        r.ring(b, (0, 0, h), w * (.95 - .06 * abs(i - (n - 1) / 2)), .024, BONE, (0, 6, 0), n=14)
    r.limb(b, (w * .92, 0, z - w * .7), (w * .92, 0, z + w * .8), .02, .024, BONE)


def shanks(r, y=.1, h=.4, w=.03):
    feet = pair(r, 'foot', 0, y, .04, 'root')
    for f in feet:
        bone(r, f, (0, 0, .03), (0, 0, h), w)
        r.ball(f, (.05, 0, 0), (.11, .055, .035), BONE)
    return feet


def flame(r, b, loc, s=.06):
    f = r.bone(f'flame{len(r.bones)}', b, loc)
    r.lathe(f, [(s * .5, 0), (s * .8, s * .7), (s * .4, s * 1.7), (.002, s * 2.6)], '#ff8a1f', n=10, glow=1.3, outline=False)
    r.ball(f, (.25 * s, 0, s * .7), s * .45, '#fff2a0', glow=1.9, outline=False)
    return f


def flick(r, f, p, o=0.0):
    r.pose(f, (8 * sin(2 * p, o), 6 * cos(2 * p, o), 0), scale=(1, 1, 1 + .22 * sin(3 * p, o)))


def mitre(r, b, loc, s, band=GOLD):
    """A tall bishop's hat: two pointed faces with the cap between them, so it is one shape from every side."""
    x, y, z = loc
    shape = [(-.5 * s, 0), (.5 * s, 0), (.62 * s, .55 * s), (.3 * s, 1.1 * s), (0, 1.55 * s), (-.3 * s, 1.1 * s), (-.62 * s, .55 * s)]
    r.ball(b, (x, y, z + .5 * s), (.4 * s, .56 * s, .62 * s), WHITE)
    for d in S:
        r.plate(b, shape, .1 * s, WHITE, (x + d * .26 * s, y, z), (90, 0, 90), bevel=.02 * s)
        r.box(b, (x + d * .34 * s, y, z + .75 * s), (.06 * s, .17 * s, 1.1 * s), band, outline=False)
        r.box(b, (x + d * .34 * s, y, z + .14 * s), (.06 * s, 1.0 * s, .2 * s), band, outline=False)


def crab(r, b, loc, s, color):
    x, y, z = loc
    r.ball(b, loc, (s * .8, s, s * .55), color)
    for d in S:
        r.limb(b, (x + s * .4, y + d * s * .7, z), (x + s * 1.2, y + d * s * 1.2, z + s * .5), s * .2, s * .34, color, outline=False)
        r.ball(b, (x + s * .6, y + d * s * .35, z + s * .7), s * .24, WHITE, outline=False)
        r.ball(b, (x + s * .8, y + d * s * .38, z + s * .74), s * .13, INK, outline=False)


@enemy
def sock_saint():
    r = model(.46)
    feet = pair(r, 'sock', 0, .12, .06, 'root')
    for f in feet:
        r.ball(f, (.055, 0, 0), (.155, .085, .07), RED)
        r.ball(f, (.15, 0, 0), (.07, .078, .062), GOLD)
        for i, c in enumerate((RED, WHITE, '#2f7fd0', GOLD, '#46b36a')):
            r.cone(f, (0, 0, .03 + .056 * i), (0, 0, .09 + .056 * i), .078, .082, c)
        r.ring(f, (0, 0, .315), .078, .026, WHITE)
        bone(r, f, (0, 0, .3), (0, 0, .43), .03)
    r.ball(B, O, (.08, .13, .06), BONE)
    r.limb(B, O, (0, 0, .16), .035, .035, BONE)
    chest(r, B, .23, .145)
    # The sheet: over one shoulder, down to the other hip, and a tail behind.
    r.path(B, [(-.02, .14, .37), (.12, .07, .3), (.15, -.05, .16), (.05, -.15, .03)], .055, .06, '#b9c6e8')
    tail = r.bone('sheet', B, (-.1, .1, .36))
    r.plate(tail, [(-.13, 0), (.13, 0), (.16, -.4), (.07, -.33), (0, -.43), (-.08, -.34), (-.15, -.4)], .035, '#b9c6e8', (-.04, -.05, 0), (90, 0, 90))
    h = r.bone('head', B, (.03, 0, .52))
    j = skull(r, h, O, .165)
    halo = r.bone('halo', h, (-.02, 0, .25))
    r.ring(halo, O, .15, .028, GOLD, (0, 12, 0), glow=1.3)
    a, l = r.bone('strike', B, (0, -.17, .33), (0, 0, -34)), r.bone('calm', B, (0, .17, .33), (0, 0, 20))
    for b, d in ((a, -1), (l, 1)):
        bone(r, b, O, (.02, d * .04, -.17), .025)
        bone(r, b, (.02, d * .04, -.17), (.15, d * .03, -.2), .023)
    r.cone(a, (.17, -.03, -.3), (.17, -.03, .17), .026, .026, GOLD)
    r.lathe(a, [(.085, -.34), (.085, -.31), (.03, -.28)], GOLD, (.17, -.03, 0))
    r.lathe(a, [(.03, .15), (.085, .19), (.085, .21)], GOLD, (.17, -.03, 0))
    r.cone(a, (.17, -.03, .2), (.17, -.03, .32), .036, .034, WHITE)
    f = flame(r, a, (.17, -.03, .32), .05)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .11, .07, 9)
        r.pose(h, (-7 * cos(p), 5 * sin(2 * p), 8 * sin(p)))
        r.pose(j, (0, 9 + 9 * sin(2 * p), 0))
        r.pose(halo, (10 * cos(p, -.12), 0, 0), (0, 0, .02 * sin(2 * p)))
        r.pose(tail, (7 * sin(p, -.1), 9 + 9 * cos(2 * p), 0))
        r.pose(a, (0, -12 * sin(p) + (-30 + 72 * k if attack else 0), 0))
        r.pose(l, (0, 24 * sin(p), 0))
        flick(r, f, p)
    return r, pose


@enemy
def jawbone_crab():
    r = model(.17, .21, .22, .01)
    r.ball(B, (0, 0, 0), (.17, .16, .1), CORAL)
    step = scuttle(r, B, 3, .16, .33, .15, CORAL, .026)
    j = r.bone('jawbone', B, (-.18, 0, .06))
    pts = [(-.04, .2, .24), (-.02, .2, .05), (.2, .17, 0), (.37, .1, 0), (.42, 0, 0)]
    for d in S:
        r.path(j, [(x, d * y, z) for x, y, z in pts], .058, .064, BONE)
        for i, (x, y) in enumerate(((.08, .19), (.17, .175), (.255, .15), (.33, .115), (.39, .05))):
            r.box(j, (x, d * y, .09), (.066, .058, .1), WHITE, (0, 0, -d * 14 * i), bevel=.014)
    stalks = pair(r, 'stalk', .06, .065, .07)
    for s, b in zip(S, stalks):
        r.limb(b, O, (.01, s * .02, .2), .02, .018, CORAL)
        r.ball(b, (.012, s * .022, .235), .055, WHITE)
        r.ball(b, (.055, s * .034, .243), .03, INK, outline=False)
    claws = pair(r, 'claw', .16, .15, .0)
    for s, b in zip(S, claws):
        r.limb(b, O, (.1, .07 * s, .03), .028, .034, CORAL)
        r.ball(b, (.16, .08 * s, .04), (.075, .05, .042), CORAL)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p)
        r.pose(B, (5 * cos(p), -8 * k, 0), (.06 * k, 0, .02 * abs(sin(2 * p))))
        r.pose(j, (0, -5 - 7 * max(0, sin(2 * p)) - 26 * max(0, -k) + 14 * max(0, k), 0), (0, 0, .015 * abs(cos(2 * p))))
        for s, b, c in zip(S, stalks, claws):
            r.pose(b, (s * 9 * sin(p), 10 * cos(p, -.1), 0))
            r.pose(c, (0, 0, s * (14 * sin(2 * p) - 25 * k)))
    return r, pose


@enemy
def coffin_punt():
    r = model(.1, .56, .27)
    r.ball(B, (-.1, 0, -.07), (.66, .33, .025), WATER, alpha=.75)
    for d in S:
        for i in range(4):
            r.ball(B, (.5 - .28 * i, d * (.12 + .06 * min(i, 2)), -.05), (.09, .05, .035), FOAM, outline=False)
    shape = [(.56, .11), (.25, .25), (-.52, .14), (-.52, -.14), (.25, -.25), (.56, -.11)]
    r.plate(B, shape, .2, '#7a4a35', (0, 0, .1), bevel=.015)
    r.plate(B, [(x * 1.03, y * 1.06) for x, y in shape], .04, GOLD, (0, 0, .2))
    r.plate(B, [(x * .9, y * .8) for x, y in shape], .03, '#d8344f', (0, 0, .215))
    for d in S:
        for x in (.3, -.15):
            r.ring(B, (x, d * (.255 if x > 0 else .215), .1), .045, .014, GOLD, (90, 0, 0))
    g = r.bone('gondolier', B, (-.1, 0, .22))
    for d in S:
        bone(r, g, (.02 * d, d * .07, .0), (0, d * .06, .28), .028)
    r.ball(g, (0, 0, .29), (.07, .11, .055), BONE)
    chest(r, g, .45, .135)
    r.path(g, [(.08, -.07, .57), (.13, 0, .47), (.08, .07, .57)], .025, .025, RED, outline=False)
    h = r.bone('head', g, (.02, 0, .7))
    j = skull(r, h, O, .15)
    r.lathe(h, [(.25, .09), (.25, .115), (.15, .12), (.15, .23), (.14, .24)], '#ffd968', rot=(0, -8, 0))
    r.lathe(h, [(.156, .125), (.156, .17)], RED, rot=(0, -8, 0))
    t = r.bone('thrust', g, (.02, 0, .5))
    a = r.bone('pole', t, (.03, -.27, -.03), (13, 0, 0))
    r.limb(a, (.0, 0, -.62), (.0, 0, .58), .026, .022, '#e39a54')
    for z in (.08, -.12):
        r.ball(a, (0, 0, z), .042, BONE)
    bone(r, t, (-.02, -.13, .05), (.03, -.26, .04), .026)
    bone(r, t, (-.02, .13, .05), (.1, .02, -.08), .026)
    bone(r, t, (.1, .02, -.08), (.05, -.25, -.14), .024)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5 * sin(p), 3 * cos(p), 0), (.05 * sin(p) + .08 * k, 0, .012 * cos(p)))
        r.pose(g, (-6 * sin(p), 9 * sin(p) + 13 * k, 0))
        r.pose(h, (0, -7 * sin(p), 10 * cos(p)))
        r.pose(j, (0, 8 + 8 * sin(2 * p), 0))
        out, back = max(0, k), max(0, -k)
        r.pose(t, (0, 14 * sin(p) if not attack else 62 * out - 30 * back, 0), (.12 * out - .05 * back, 0, .03 * out))
        r.pose(a, (0, 14 * sin(p) if not attack else 12 * out, 0), (0, 0, .07 * cos(p) if not attack else .07 * (1 - abs(k)) + .1 * out))
    return r, pose


@enemy
def barnabas_hand():
    r = model(.42, .4, .32, .015)
    for i in range(4):
        y = .115 * (i - 1.5)
        r.limb(B, (-.27, y * .5, .06), (.12, y, .06), .05, .056, BONE)
    r.ball(B, (-.1, 0, .01), (.2, .16, .05), MARROW)
    fingers, tips = [], []
    for i in range(4):
        u = i - 1.5
        f = r.bone(f'finger{i}', B, (.12, .115 * u, .06))
        L = 1 - .1 * abs(u - .3)
        pts = [O, (.17 * L, .05 * u, .15), (.33 * L, .1 * u, .03), (.39 * L, .13 * u, -.45)]
        for m in range(2):
            r.cone(f, pts[m], pts[m + 1], .045 - .005 * m, .04 - .005 * m, BONE)
        for q in pts[:3]:
            r.ball(f, q, .064, BONE)
        e = r.bone(f'tip{i}', f, pts[2])
        r.cone(e, O, (.06 * L, .03 * u, -.48), .037, .032, BONE)
        r.cone(e, (.055 * L, .025 * u, -.41), (.06 * L, .03 * u, -.48), .042, .012, OLD)
        if i == 1:
            r.ring(f, (.255 * L, .078 * u, .09), .056, .026, GOLD, (0, 115, 0))
            r.ball(f, (.29 * L, .08 * u, .16), .05, '#35c46a', glow=.9)
        fingers.append((f, (-1) ** i))
        tips.append((e, 0))
    for d in S:
        f = r.bone(f'thumb{d}', B, (-.14, d * .13, .05))
        pts = [O, (.02, d * .19, .1), (.06, d * .28, -.1), (.08, d * .31, -.44)]
        for m in range(2):
            r.cone(f, pts[m], pts[m + 1], .045 - .005 * m, .04 - .006 * m, BONE)
        e = r.bone(f'nail{d}', f, pts[2])
        r.cone(e, O, (.02, d * .03, -.34), .036, .024, BONE)
        tips.append((e, d))
        for q in pts[:3]:
            r.ball(f, q, .06, BONE)
        fingers.append((f, -d))
    c = r.bone('cuff', B, (-.27, 0, .08), (0, -62, 0))
    r.lathe(c, [(.13, 0), (.18, .03), (.17, .1), (.2, .3), (.235, .34), (.235, .39), (.19, .4)], GOLD)
    r.lathe(c, [(.178, .12), (.196, .27)], '#a02545')
    for i in range(8):
        r.ball(c, (.195 * cos(i / 8), .195 * sin(i / 8), .195), .043, ('#58d6ff', '#ffffff')[i % 2], outline=False, glow=.8)
    bone(r, c, (.03, .05, .36), (.03, .06, .52), .045)
    bone(r, c, (.0, -.06, .36), (.0, -.07, .49), .038)

    def pose(p, attack):
        k = swing(p) if attack else 0
        for i, (f, s) in enumerate(fingers):
            up = max(0, s * cos(p))
            r.pose(f, (0, -20 * s * sin(p) * (0 if attack else 1) - 30 * max(0, -k) + (0 if attack else -14 * up), 0), (0, 0, .05 * up if not attack else 0))
        hit, up = max(0, k), max(0, -k)
        for e, d in tips:
            r.pose(e, (0, -78 * hit, 0) if not d else (d * 76 * hit, 0, 0))
        still = 1 - abs(k)
        r.pose(B, (5 * cos(p) * still, -30 * up + 4 * sin(2 * p) * still, 0), (.06 * k, 0, .03 * abs(cos(p)) * still + .17 * up - .3 * hit))
        r.pose(c, (7 * sin(p, -.1), 10 * cos(2 * p) - 20 * k, 0))
    return r, pose


@enemy
def tibia_tapper():
    r = model(.38)
    feet = shanks(r, .11, .36)
    r.ball(B, (0, 0, .02), (.1, .14, .07), BONE)
    b2 = r.bone('hunch', B, (0, 0, .04), (0, 22, 0))
    r.ball(b2, (-.03, 0, .2), (.19, .225, .23), '#3f9e78')
    for i in range(3):
        r.ring(b2, (-.03, 0, .09 + .1 * i), .2 - .012 * abs(i - 1), .018, '#ffe29a', n=16, outline=False)
    h = r.bone('head', b2, (.13, 0, .55), (0, -40, 0))
    j = skull(r, h, O, .19)
    r.ring(h, (0, 0, .075), .18, .026, '#22362f', (0, -8, 0))
    r.plate(h, [(.0, -.17), (.12, -.18), (.2, -.1), (.22, 0), (.2, .1), (.12, .18), (0, .17)], .028, '#44e08a', (.06, 0, .085), (0, -8, 0))
    key = r.bone('key', b2, (.24, 0, .1), (0, -22, 0))
    r.box(key, (.05, 0, 0), (.3, .4, .08), '#8c4d2d')
    r.box(key, (.05, 0, .05), (.22, .3, .03), GOLD)
    for d in S:
        r.lathe(key, [(.05, .05), (.05, .1), (.075, .11), (.075, .14)], GOLD, (.09, d * .1, 0))
        r.path(b2, [(.03, d * .15, .36), (.16, d * .2, .2), (.2, d * .19, .1)], .02, .02, '#8c4d2d', outline=False)
    arms = pair(r, 'arm', .0, .23, .3, b2)
    for s, a in zip(S, arms):
        bone(r, a, O, (.1, s * .09, -.1), .026)
        bone(r, a, (.1, s * .09, -.1), (.2, s * .03, .04), .024)
        t = (.2, s * .03, .04)
        r.limb(a, (t[0] - .1, t[1], t[2] + .2), (t[0] + .15, t[1] - s * .1, t[2] - .1), .036, .036, WHITE)
        for q, e in (((t[0] - .1, t[1], t[2] + .2), 1), ((t[0] + .15, t[1] - s * .1, t[2] - .1), -1)):
            for w in S:
                r.ball(a, (q[0], q[1] + w * .035, q[2] + .012 * e), .05, WHITE)
    sparks = []
    for s in S:
        k = r.bone('spark' + str(s), key, (.12, s * .1, .19))
        r.plate(k, [(-.02, .15), (-.1, -.02), (-.02, 0), (-.06, -.15), (.1, .05), (.02, .03), (.07, .16)], .035, '#fff04a', O, (90, 0, 45), glow=1.8, outline=False)
        sparks.append(k)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, .5 * k, .08, .05, 6)
        r.pose(b2, (0, 5 * abs(sin(p)) + 10 * k, 0))
        r.pose(h, (0, 9 * cos(2 * p), 6 * sin(p)))
        r.pose(j, (0, 6 + 6 * sin(2 * p), 0))
        r.pose(key, (0, 3 * cos(2 * p), 0))
        n = 2 if attack else 1
        for s, a, z in zip(S, arms, sparks):
            hit = s * cos(n * p)
            r.pose(a, (0, -14 + 26 * hit + (-22 if attack else 0) * max(0, -hit), 0))
            r.pose(z, (0, 0, 40 * p * s * 0), (0, 0, 0), max(.01, (hit - .35) * (1.9 if attack else 1.45)))
    return r, pose


@enemy
def bone_ray():
    r = model(.72, .3, .26)
    for i in range(6):
        x = .22 - .1 * i
        r.ball(B, (x, 0, .03), (.05, .055, .05), BONE)
        r.cone(B, (x, 0, .06), (x - .05, 0, .13), .026, .006, BONE)
    r.ball(B, (.34, 0, .03), (.2, .16, .11), BONE)
    for d in S:
        r.ball(B, (.41, d * .1, .09), (.07, .065, .055), INK, outline=False)
        r.ball(B, (.45, d * .11, .115), .038, GLOW, glow=2, outline=False)
        r.cone(B, (.48, d * .07, .01), (.66, d * .13, -.02), .045, .012, BONE)
    wings = pair(r, 'wing', 0, .04, .02)
    tips = ((.42, .26), (.3, .56), (.04, .78), (-.18, .7), (-.33, .47), (-.4, .2))
    for s, w in zip(S, wings):
        edge = [(.3, 0)]
        for i, (x, y) in enumerate(tips):
            edge.append((x, s * y))
            if i < 5:
                nx, ny = tips[i + 1]
                edge.append(((x + nx) * .4, s * (y + ny) * .4))
        edge.append((-.32, 0))
        r.plate(w, edge if s > 0 else edge[::-1], .02, '#49b9f2', O, alpha=.86)
        for i, (x, y) in enumerate(tips):
            x0 = .22 - .1 * i
            r.path(w, [(x0, 0, .03), ((x0 + x) / 2, s * y * .52, .06), (x, s * y, .02)], .034, .02, BONE)
    t1 = r.bone('tail1', B, (-.32, 0, .03))
    t2 = r.bone('tail2', t1, (-.2, 0, 0))
    t3 = r.bone('tail3', t2, (-.18, 0, 0))
    for t, w in ((t1, .032), (t2, .026), (t3, .02)):
        for i in range(3):
            r.ball(t, (-.03 - .065 * i, 0, 0), (.036, w * 1.2, w * 1.2), BONE)
    r.cone(t3, (-.18, 0, 0), (-.34, 0, .06), .035, .002, GLOW, glow=1.2)

    def pose(p, attack):
        bob(r, B, p, .045, .02)
        flap(r, wings, p, 26, 4)
        sway(r, (t1, t2, t3), p, 13, 17, .16)
    return r, pose


@enemy
def skulltopus():
    r = model(.6, .42, .4, .015)
    red, pale = '#d8323f', '#ffb0a0'
    r.ball(B, (-.06, 0, .2), (.36, .31, .3), BONE)
    r.ball(B, (.12, 0, .12), (.23, .27, .24), BONE)
    r.box(B, (.2, 0, -.05), (.2, .3, .16), BONE, bevel=.05)
    for d in S:
        r.ball(B, (.2, d * .2, -.0), (.12, .08, .06), BONE)
        r.path(B, [(.31, d * .05, .26), (.33, d * .15, .285), (.25, d * .26, .25)], .035, .03, WHITE)
    for d in S:
        r.ball(B, (.3, d * .135, .15), (.09, .115, .115), INK, outline=False)
    r.ball(B, (.35, 0, .02), (.03, .045, .06), INK, outline=False)
    for i in range(5):
        r.box(B, (.3, .055 * (i - 2), -.12), (.05, .048, .08), WHITE, bevel=.01)
    # Landlord's eye in one socket, an arm out of the other.
    r.ball(B, (.345, .135, .15), (.07, .09, .09), GOLD, outline=False)
    r.ball(B, (.41, .14, .15), (.02, .022, .066), INK, outline=False)
    out = r.bone('lodger', B, (.3, -.135, .15))
    r.path(out, [O, (.15, -.04, .05), (.27, -.08, -.01), (.33, -.07, .09), (.27, -.04, .16)], .07, .026, red)
    for i in range(3):
        r.ball(out, (.12 + .08 * i, -.045 - .012 * i, .1 - .03 * i), .024, pale, outline=False)
    r.ball(B, (-.04, 0, -.15), (.27, .27, .13), red)
    top = r.bone('crack', B, (-.1, .1, .46))
    r.path(top, [(0, 0, -.06), (.0, .02, .1), (.08, .06, .16), (.14, .03, .11)], .055, .022, red)
    arms = []
    for i in range(8):
        a = (i + .5) / 8
        b = r.bone(f'arm{i}', B, (-.04 + .2 * cos(a), .21 * sin(a), -.17))
        pts = [O, (.17 * cos(a), .17 * sin(a), -.03), (.28 * cos(a), .28 * sin(a), -.24), (.37 * cos(a), .37 * sin(a), -.38), (.48 * cos(a, .02), .48 * sin(a, .02), -.35)]
        r.path(b, pts, .085, .028, red)
        for q in pts[1:4]:
            r.ball(b, (q[0] * 1.08, q[1] * 1.08, q[2] - .045), .032, pale, outline=False)
        arms.append((b, a, (-1) ** i))

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5 * cos(p), -6 + 5 * sin(2 * p) - 7 * k, 0), (.04 * k, 0, .035 * abs(sin(p)) + .03 * k))
        hit, back = max(0, k), max(0, -k)
        r.pose(out, (0, 14 * sin(p) - 22 * k, 16 * cos(p)))
        r.pose(top, (14 * sin(p), 14 * cos(p), 30 * sin(p)))
        for i, (b, a, s) in enumerate(arms):
            up = max(0, s * cos(p))
            step = (17 * up * sin(a), -17 * up * cos(a), 15 * s * sin(p))
            if attack and cos(a) > .85:
                # The two in front draw back to the sides and lash out straight ahead.
                d, still = (1 if sin(a) > 0 else -1), 1 - abs(k)
                r.pose(b, (step[0] * still, step[1] * still - 50 * back - 36 * hit, step[2] * still + d * 44 * back - d * 16 * hit),
                       (.12 * hit, d * .05 * back, .05 * abs(k)), (1 + .35 * hit, 1 + .1 * hit, 1 + .1 * hit))
            else:
                r.pose(b, step)
    return r, pose


@enemy
def halo_angler():
    r = model(.5, .42, .36, .015)
    skin = '#f6c9ae'
    r.ball(B, (-.06, 0, .06), (.4, .37, .36), '#3d3f86')
    r.ball(B, (-.05, 0, -.08), (.36, .33, .26), '#7d7fc4')
    feet = pair(r, 'palm', .02, .19, .05, 'root')
    for s, f in zip(S, feet):
        r.limb(f, (0, 0, .03), (-.03, 0, .27), .058, .075, skin)
        r.ball(f, (.05, 0, 0), (.11, .095, .05), skin)
        for i in range(4):
            r.limb(f, (.1, .05 * (i - 1.5), 0), (.24, .075 * (i - 1.5), -.02), .032, .026, skin, outline=i in (0, 3))
        r.limb(f, (.03, -s * .08, .01), (.1, -s * .16, -.01), .03, .025, skin)
    r.ball(B, (.24, 0, .04), (.13, .27, .19), '#5e1230')
    for i in range(8):
        y = .235 * (2 * i / 7 - 1)
        r.cone(B, (.33 - .9 * y * y, y, .2 - 1.1 * y * y), (.38 - .9 * y * y, y, .05 - .6 * y * y), .03, .002, WHITE, outline=False)
    j = r.bone('jaw', B, (-.02, 0, -.08))
    r.ball(j, (.2, 0, -.06), (.27, .29, .12), '#5557a6')
    r.ball(j, (.22, 0, .0), (.22, .24, .08), '#a03050', outline=False)
    for i in range(8):
        y = .25 * (2 * i / 7 - 1)
        r.cone(j, (.42 - 1.7 * y * y, y, .0), (.45 - 1.7 * y * y, y, .16), .032, .002, WHITE, outline=False)
    for s in S:
        r.ball(B, (.17, s * .22, .27), .092, WHITE)
        r.ball(B, (.235, s * .245, .285), .046, INK, outline=False)
        r.path(B, [(.08, s * .2, .39), (.2, s * .25, .385)], .028, .02, '#2b2c62')
        fin = r.bone(f'fin{s}', B, (-.1, s * .34, .02))
        r.plate(fin, [(0, -.05), (.05, s * .2), (-.08, s * .16), (-.12, s * .24), (-.2, s * .13), (-.14, 0)], .035, '#8b8de0')
    t = r.bone('tail', B, (-.42, 0, .08))
    r.plate(t, [(.05, .06), (-.12, .24), (-.2, .2), (-.14, .0), (-.22, -.16), (-.1, -.2), (.05, -.05)], .04, '#8b8de0', rot=(90, 0, 0))
    rod = r.bone('rod', B, (.02, 0, .4))
    r.path(rod, [O, (.02, 0, .22), (.17, 0, .36), (.38, 0, .33)], .03, .02, '#5557a6')
    halo = r.bone('halo', rod, (.38, 0, .33))
    r.limb(halo, O, (.03, 0, -.05), .016, .016, '#5557a6')
    r.ring(halo, (.05, 0, -.08), .135, .034, GOLD, glow=1.6)
    r.ball(halo, (.05, 0, -.08), (.12, .12, .02), '#fff3b0', alpha=.35)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .11, .07, 8)
        r.pose(j, (0, 9 + 5 * sin(2 * p) + 22 * max(0, -k) - 12 * max(0, k), 0))
        r.pose(rod, (9 * sin(p, -.1), 8 * cos(2 * p) - 20 * k, 0))
        r.pose(halo, (0, -8 * cos(2 * p) + 14 * sin(p), 0))
        r.pose(t, (0, 0, 24 * sin(p, -.15)))
        for s in S:
            r.pose(f'fin{s}', (s * 18 * sin(2 * p), 0, 0))
    return r, pose


@enemy
def kelp_widow():
    r = model(0, .31, .3)
    r.lathe(B, [(.27, .03), (.3, .06), (.19, .4), (.1, .74), (.145, .94), (.07, 1.06)], KELPD)
    strips = []
    for i in range(10):
        a = i / 10
        b = r.bone(f'kelp{i}', B, (.115 * cos(a), .125 * sin(a), .76))
        n = r.bone(f'frond{i}', b, (.1 * cos(a), .1 * sin(a), -.36))
        c = ('#a9bd34', '#6f8f2c', '#d9cf4e')[i % 3]
        r.plate(b, [(-.045, .03), (.045, .03), (.066, -.18), (.045, -.38), (-.045, -.38), (-.066, -.16)], .03, c, rot=(90 + 16, 0, 90 + 360 * a))
        r.plate(n, [(-.055, .03), (.055, .03), (.085, -.12), (.035, -.26), (0, -.35), (-.055, -.24), (-.08, -.1)], .03, c, rot=(90 + 8, 0, 90 + 360 * a))
        for z in (.1, .22):
            r.ball(b, ((.055 + .1 * z) * cos(a), (.055 + .1 * z) * sin(a), -z), .028, '#e2e07a', outline=False)
        strips.append((b, n, a))
    h = r.bone('head', B, (.02, 0, 1.2))
    r.ball(h, (.015, 0, 0), (.115, .115, .14), INK)
    r.lathe(h, [(.22, -.24), (.19, -.08), (.165, .08), (.09, .17), (.01, .19)], '#c9dc7c', (-.06, 0, 0), (0, -14, 0))
    r.ball(h, (.1, 0, -.02), (.07, .115, .15), INK, outline=False)
    for s in S:
        r.ball(h, (.16, s * .05, .01), (.02, .028, .034), GLOW, glow=1.2, outline=False)
        r.limb(h, (.167, s * .052, -.04), (.15, s * .055, -.2), .012, .018, GLOW, glow=.9, outline=False)
    for i, c in enumerate((CORAL, RED, CORAL)):
        crab(r, h, (.07 - .02 * abs(i - 1), .1 * (i - 1), .19 - .015 * abs(i - 1)), .055, c)
    veil = r.bone('veil', h, (-.13, 0, .06))
    r.plate(veil, [(-.14, .06), (.14, .06), (.21, -.4), (.26, -.98), (.12, -.88), (.02, -1.04), (-.1, -.89), (-.26, -1.0), (-.21, -.4)], .035, '#c9dc7c', (-.03, 0, 0), (98, 0, 90))
    arms = pair(r, 'arm', .04, .15, .92)
    for s, a in zip(S, arms):
        r.limb(a, O, (.14, s * .03, -.13), .04, .033, KELPD)
        r.limb(a, (.14, s * .03, -.13), (.25, -s * .05, -.08), .03, .026, '#c8d6dc')
        r.ball(a, (.28, -s * .06, -.075), (.055, .035, .04), '#c8d6dc')
    # A bouquet of starfish.
    for i, (y, z, c) in enumerate(((-.05, .02, PINK), (.055, .015, '#ffb03a'), (0, .1, '#ff7d8a'))):
        pts = [((.085 if q % 2 == 0 else .035) * cos(q / 10), (.085 if q % 2 == 0 else .035) * sin(q / 10)) for q in range(10)]
        r.plate(arms[0], pts, .035, c, (.36, .06 + y, -.05 + z), (90, 20 * i, 80))
    whip = r.bone('whip', arms[1], (.28, -.06, -.07))
    r.path(whip, [O, (.08, -.03, .07), (.16, -.02, -.02), (.25, -.07, .04), (.33, -.05, -.02)], .04, .018, '#d9cf4e')
    bubbles = [r.bone(f'bubble{i}', B, (.1 * (i - 1), .25 * (-1) ** i, .7)) for i in range(3)]
    for i, b in enumerate(bubbles):
        r.ball(b, O, .036 + .01 * i, '#d8f6ff', alpha=.6)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (4 * sin(p), 3 * cos(2 * p) + 9 * k, 0), (.05 * k, 0, .02 * abs(sin(p))))
        for b, n, a in strips:
            w = 9 * sin(p, -a) + 5
            r.pose(b, (w * sin(a), -w * cos(a), 0))
            w = 12 * sin(p, -a - .15) + 4
            r.pose(n, (w * sin(a), -w * cos(a), 0))
        r.pose(h, (-5 * sin(p), 6 + 4 * sin(2 * p), 7 * cos(p)))
        r.pose(veil, (6 * sin(p, -.1), 10 + 8 * sin(p, -.2), 0))
        r.pose(arms[0], (0, 5 * sin(2 * p), 0))
        r.pose(arms[1], (0, 5 * sin(2 * p) - 42 * max(0, -k) + 14 * max(0, k), 40 * k), (0, 0, 0))
        r.pose(whip, (0, 8 * sin(p) - 60 * max(0, -k), 55 * -k if attack else 14 * sin(p)), scale=1 + .35 * abs(k))
        for i, b in enumerate(bubbles):
            q = (p + i / 3) % 1
            r.pose(b, (0, 0, 0), (.03 * sin(q), .03 * cos(q), .75 * q - .15), .3 + 1.1 * sin(q / 2))
    return r, pose


@enemy
def rosary_eel():
    r = model(.13, .5, .16)
    beads = [r.bone(f'bead{i}', B) for i in range(9)]
    for i, b in enumerate(beads):
        if 0 < i < 8:
            big = i % 4 == 0
            r.ball(b, O, .125 if big else .1, GOLD if big else '#8f3b2c')
            r.ball(b, (.02, 0, .05 if not big else .06), (.05, .05, .055), '#c9654a' if not big else '#ffe58a', outline=False)
        r.ring(b, (-.065, 0, 0), .035, .016, GOLD, (90, 0, 0))
    h = r.bone('head', beads[0], (.02, 0, .12))
    r.limb(h, (-.03, 0, -.12), (.02, 0, 0), .09, .1, WATER)
    r.ball(h, (.08, 0, .02), (.2, .13, .125), '#2fa39a')
    r.ball(h, (.13, 0, -.045), (.15, .11, .055), '#bff0d8')
    eyes(r, h, .16, .105, .06, .055)
    r.ball(h, (.262, 0, -.01), (.03, .07, .018), INK, outline=False)
    for s in S:
        r.plate(h, [(0, 0), (-.14, s * .13), (-.17, s * .03)], .03, GOLD, (.0, s * .1, .0))
    mitre(r, h, (.0, 0, .1), .19)
    t = r.bone('medal', beads[8], (-.08, 0, .03))
    r.lathe(t, [(.12, -.02), (.12, .02)], '#d9e6f2', (-.12, 0, 0), (90, 0, 0))
    r.lathe(t, [(.075, -.03), (.075, .03)], '#8ea3b5', (-.12, 0, 0), (90, 0, 0))

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back = max(0, k), max(0, -k)
        r.pose(B, (0, 0, 14 * back - 34 * hit), (.05 * k, 0, 0))
        serpent(r, beads, p, 1.04, .1, 1.1)
        if attack:
            # The rear beads roll up to one side and are flung round to the front.
            x = y = 0
            for i, b in enumerate(beads):
                u = i / 8
                q = p - u * 1.1
                turn = (46 * back - 172 * hit) * u ** 1.2
                r.pose(b, (0, 0, degrees(atan2(.1 * 6.283185 * 1.1 * cos(q), 1.04)) + turn),
                       (1.04 * (.5 - u) + x, .1 * sin(q) * (1 - .7 * hit) + y, .16 * back * u * u + .1 * hit * u))
                a = radians(turn)
                x += .13 * (1 - mcos(a))
                y -= .13 * msin(a)
        r.pose(h, (0, -5 + 5 * sin(2 * p) + 10 * k, -20 * sin(p)))
        r.pose(t, (0, 22 + 12 * sin(2 * p) + 22 * back, 30 * sin(p, -.9) - 40 * hit), scale=1 + .3 * hit)
    return r, pose


def branch(r, b, loc, d, s, color):
    """A twig of coral growing from loc along d."""
    x, y, z = loc
    n = (x + d[0] * s, y + d[1] * s, z + d[2] * s)
    r.path(b, [loc, ((x + n[0]) / 2 + .03 * s, (y + n[1]) / 2, (z + n[2]) / 2), n], .24 * s * .6, .1 * s, color)
    for q, (u, v) in ((.45, (.35, .3)), (.7, (-.35, .22))):
        m = (x + d[0] * s * q, y + d[1] * s * q, z + d[2] * s * q)
        e = (m[0] + u * s * .5, m[1] + (.3 if u > 0 else -.3) * s, m[2] + v * s)
        r.limb(b, m, e, .11 * s, .09 * s, color)


@enemy
def coral_knight():
    r = model(.42, .38, .38, .015)
    steel, dark = '#6f93b3', '#3c5570'
    feet = pair(r, 'boot', 0, .15, .07, 'root')
    for f in feet:
        r.limb(f, (0, 0, .02), (0, 0, .33), .085, .1, dark)
        r.ball(f, (.06, 0, 0), (.16, .1, .075), steel)
    r.ball(B, (0, 0, .2), (.26, .32, .28), steel)
    r.ball(B, (.06, 0, .17), (.23, .25, .2), '#93b6d1', outline=False)
    r.lathe(B, [(.25, -.06), (.27, .0)], GOLD)
    h = r.bone('helm', B, (.05, 0, .54))
    r.lathe(h, [(.15, -.12), (.17, -.04), (.17, .08), (.12, .19), (.02, .23)], steel)
    r.ball(h, (.13, 0, .03), (.06, .13, .035), INK, outline=False)
    r.plate(h, [(-.16, -.02), (-.22, .14), (-.17, .29), (-.05, .37), (.08, .34), (.14, .22), (.1, .1)], .045, '#b655d6', (-.02, 0, .13), (90, 0, 0))
    for i in range(4):
        r.limb(h, (-.03, 0, .16), (-.18 + .1 * i, 0, .33 + .1 * sin(.12 * i + .05)), .018, .012, '#ffc2f4', outline=False)
    eel = r.bone('eel', h, (.14, .03, .03))
    r.path(eel, [(-.06, 0, 0), (.08, .0, .02), (.15, .03, .06)], .05, .045, '#b8d938')
    r.ball(eel, (.18, .035, .065), (.075, .055, .05), '#b8d938')
    for s in S:
        r.ball(eel, (.2, .035 + s * .04, .095), .026, WHITE, outline=False)
        r.ball(eel, (.22, .035 + s * .046, .1), .014, INK, outline=False)
    branch(r, B, (-.05, -.22, .36), (-.2, -.6, 1), .3, CORAL)
    branch(r, B, (-.16, .05, .4), (-.6, .1, 1), .32, RED)
    branch(r, B, (-.22, -.12, .2), (-1, -.4, .4), .24, CORAL)
    branch(r, B, (.0, .27, .36), (0, .6, .9), .24, RED)
    sh = r.bone('shield', B, (.17, .3, .16))
    fan = [(-.07, -.3), (.07, -.3)] + [(.33 * sin(.32 - .064 * i) * 1.0, .33 * cos(.32 - .064 * i)) for i in range(11)]
    r.plate(sh, fan, .07, '#ffb3a0', (.05, .03, 0), (90, 0, 78))
    for i in range(5):
        y = .3 * sin(.25 - .125 * i)
        r.limb(sh, (.1, .035, -.27), (.1 - .2 * y, .03 + y * .97, .3 * cos(.25 - .125 * i)), .022, .032, '#fff1e2', outline=False)
    a = r.bone('mace', B, (.03, -.32, .3))
    r.limb(a, O, (.08, -.05, -.18), .085, .07, steel)
    r.ball(a, (.1, -.05, -.2), .075, dark)
    r.limb(a, (.08, -.05, -.27), (.2, -.05, .2), .036, .042, CORAL)
    r.ball(a, (.23, -.05, .29), .115, RED)
    for i in range(6):
        q = i / 6
        r.limb(a, (.23, -.05, .29), (.23 + .05, -.05 + .19 * cos(q), .29 + .19 * sin(q)), .045, .035, CORAL)
    r.limb(a, (.23, -.05, .29), (.41, -.05, .33), .045, .035, CORAL)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .085, .05, 7)
        r.pose(h, (0, -5 * k, 6 * sin(p)))
        r.pose(eel, (0, 10 * sin(2 * p), 22 * sin(p)), (.03 * sin(2 * p) - .02 + .05 * max(0, k), 0, 0))
        r.pose(sh, (0, 5 * sin(2 * p), -8 * k), (0, 0, .02 * cos(2 * p)))
        r.pose(a, (0, 10 * sin(p) + (-42 + 78 * k if attack else 0), -10 * k))
    return r, pose


@enemy
def oyster_cradle():
    r = model(0, .4, .33, .015)
    for s in S:
        r.path(B, [(.46, s * .25, .15), (.3, s * .26, .055), (.1, s * .26, .025), (-.1, s * .26, .025), (-.3, s * .26, .055), (-.46, s * .25, .15)], .04, .04, WOOD)
        r.ball(B, (.47, s * .25, .165), .06, GOLD)
        r.ball(B, (-.47, s * .25, .165), .06, GOLD)
        for x in (-.2, .2):
            r.limb(B, (x, s * .26, .05), (x * .9, s * .2, .22), .03, .03, WOOD)
    r.ball(B, (0, 0, .3), (.43, .41, .16), '#6d5a86')
    for i in range(7):
        a = i / 14 - .22
        r.ball(B, (.33 * cos(a), .33 * sin(a), .27), (.16, .07, .09), '#8a74a6', (0, 0, 360 * a), outline=False)
    r.ball(B, (0, 0, .4), (.4, .385, .08), '#f4e4ff')
    r.ball(B, (.03, 0, .43), (.32, .32, .08), '#c62a4c')
    pearl = r.bone('pearl', B, (.06, 0, .62))
    r.ball(pearl, O, .21, '#ffeef2')
    r.ball(pearl, (-.03, -.08, .13), (.08, .06, .05), '#ffffff', glow=1.3, outline=False)
    for s in S:
        r.path(pearl, [(.185, s * .12, .03), (.198, s * .085, .005), (.205, s * .045, .025)], .014, .014, '#5a3f6e', outline=False)
        r.ball(pearl, (.175, s * .125, -.045), (.02, .035, .024), PINK, outline=False)
    r.ball(pearl, (.21, 0, -.065), (.016, .028, .02), '#c0445e', outline=False)
    r.path(pearl, [(.03, 0, .2), (.05, .02, .27), (.1, 0, .27)], .02, .012, GOLD, outline=False)
    v = r.bone('valve', B, (-.36, 0, .36))
    r.ball(v, (.36, 0, .09), (.43, .42, .13), '#6d5a86')
    r.ball(v, (.37, 0, .055), (.385, .375, .115), '#e6cdfb', outline=False)
    r.ball(v, (.45, .1, -.02), (.14, .1, .06), '#b7f0e6', outline=False)
    for i in range(7):
        a = i / 14 - .214
        r.limb(v, (.0, .02 * (i - 3), .19), (.36 + .4 * cos(a), .39 * sin(a), .1), .022, .045, '#8a74a6', outline=False)
    z = [r.bone(f'dream{i}', B, (.1, -.12, .8)) for i in range(2)]
    for b in z:
        for a, c in (((-.05, .05), (.05, .05)), ((.05, .05), (-.05, -.05)), ((-.05, -.05), (.05, -.05))):
            r.limb(b, (0, a[0], a[1]), (0, c[0], c[1]), .013, .013, FOAM, outline=False, glow=1)

    def pose(p, attack):
        k = swing(p) if attack else 0
        t = 13 * sin(p)
        r.pose(B, (0, t + 8 * k, 0), (.07 * sin(p) + .07 * k, 0, .02 * abs(sin(p))))
        r.pose(v, (0, -64 + 6 * sin(p, -.15) + (50 * max(0, k) - 10 * max(0, -k)), 0))
        r.pose(pearl, (0, -.4 * t, 0), (0, 0, .012 * sin(p) - .05 * max(0, k)), 1 + .02 * sin(p))
        for i, b in enumerate(z):
            q = (p + i / 2) % 1
            r.pose(b, (0, 0, -45), (0, -.14 * q, .3 * q), (.35 + .8 * q) * (1 if q < .8 else max(.02, (1 - q) * 5)))
    return r, pose


@enemy
def spine_serpent():
    r = model(.23, .54, .24)
    bones = [r.bone(f'link{i}', B) for i in range(10)]
    for i, b in enumerate(bones):
        s = 1.62 - .085 * i
        if i:
            r.ball(b, O, (.068 * s, .08 * s, .072 * s), BONE)
            r.cone(b, (.01, 0, .05 * s), (-.05, 0, .22 * s), .05 * s, .012, BONE)
            for d in S:
                r.path(b, [(0, d * .05 * s, .02), (.01, d * .18 * s, .03), (.02, d * .21 * s, -.07 * s), (.045, d * .15 * s, -.21)], .044, .02, BONE)
        r.ball(b, (-.05, 0, .0), .062 * s, GLOW, glow=1.7, outline=False)
    # The neck stands up like a cobra's.
    n = r.bone('neck', bones[0], O)
    for i, (x, z) in enumerate(((-.03, .09), (-.03, .2), (.01, .3))):
        r.ball(n, (x, 0, z), (.1, .12, .065), BONE)
        r.ball(n, (x, 0, z - .055), .075, GLOW, glow=1.5, outline=False)
        for d in S:
            r.path(n, [(x, d * .06, z), (x + .04, d * (.22 - .03 * i), z + .01), (x + .13, d * (.2 - .03 * i), z - .02)], .042, .018, BONE)
    h = r.bone('head', n, (.04, 0, .4))
    r.ball(h, (.05, 0, .02), (.2, .165, .14), BONE)
    r.cone(h, (.13, 0, .01), (.42, 0, -.04), .125, .05, BONE)
    for d in S:
        r.ball(h, (.12, d * .125, .055), (.075, .055, .065), INK, outline=False)
        r.ball(h, (.14, d * .155, .06), .042, GLOW, glow=2, outline=False)
        r.path(h, [(-.02, d * .1, .1), (-.12, d * .2, .2), (-.06, d * .27, .34)], .052, .014, '#e0944a')
        for i in range(4):
            r.cone(h, (.2 + .055 * i, d * (.09 - .014 * i), -.04), (.21 + .055 * i, d * (.09 - .014 * i), -.12), .022, .002, WHITE, outline=False)
    j = r.bone('jaw', h, (.02, 0, -.08))
    r.cone(j, (0, 0, -.02), (.36, 0, -.08), .09, .036, BONE)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back = max(0, k), max(0, -k)
        serpent(r, bones, p, .84, .12, 1.05)
        r.pose(B, loc=(.03 * k - .08, 0, 0))
        r.pose(n, (0, -30 * back + 58 * hit + 5 * sin(2 * p), -20 * sin(p, .06) * (1 - hit)))
        r.pose(h, (0, 5 * sin(2 * p, -.1) + 18 * back - 24 * hit, -10 * sin(p, .1) * (1 - hit)), scale=1.24)
        r.pose(j, (0, 10 + 8 * sin(2 * p) * (1 - abs(k)) + 26 * back - 8 * hit, 0))
    return r, pose


@enemy
def undertow():
    r = model(0, .42, .42, .015)
    slabs = []
    curl = [(-.42, 0), (-.42, .25), (-.36, .55), (-.23, .82), (-.03, 1.0), (.18, 1.05), (.34, .97), (.42, .84), (.38, .74), (.29, .82),
            (.16, .84), (.04, .74), (.0, .54), (.05, .3), (.2, .12), (.42, 0)]
    for i in range(5):
        u = i - 2
        b = r.bone(f'slab{i}', B, (0, .155 * u, 0))
        s = 1 - .055 * u * u
        c = (WATER, '#2aa7bd', '#1b7f9a', '#2aa7bd', WATER)[i]
        r.plate(b, [(x * (1 - .03 * u * u), z * s) for x, z in curl], .175, c, rot=(90, 0, 0), bevel=.03)
        for x, z, q in ((.42, .8, .072), (.36, .94, .08), (.22, 1.04, .075), (.36, .72, .05)):
            r.ball(b, (x * (1 - .03 * u * u), .04 * (-1) ** i, z * s), q, FOAM, outline=q > .07)
        r.ball(b, (.42, 0, .03), (.09, .1, .05), FOAM)
        r.ball(b, (-.4, 0, .04), (.08, .1, .05), FOAM)
        r.path(b, [(-.42, 0, .12), (-.38, 0, .52), (-.25, 0, .8), (-.06, 0, .98)], .025, .02, '#7fe0ea', outline=False)
        slabs.append(b)
    for i, y, z, s in ((0, .03, .3, .115), (2, 0, .46, .15), (4, -.03, .28, .115)):
        b = slabs[i]
        x = .14 if i == 2 else .19
        r.ball(b, (x, y, z), (s * .7, s, s * 1.15), '#e6fff6', glow=.85)
        for d in S:
            r.ball(b, (x + s * .6, y + d * s * .4, z + s * .25), (s * .2, s * .22, s * .3), INK, outline=False)
        r.ball(b, (x + s * .62, y, z - s * .5), (s * .2, s * .3, s * .38), INK, outline=False)
    arms = []
    for i, z, d in ((1, .2, 1), (3, .18, -1), (3, .5, 1)):
        a = r.bone(f'reach{len(arms)}', slabs[i], (.06, 0, z))
        r.limb(a, O, (.22, 0, .05), .042, .032, '#c9f3ea')
        r.ball(a, (.25, 0, .06), (.05, .048, .03), '#c9f3ea')
        for q in range(4):
            r.limb(a, (.27, .025 * (q - 1.5), .06), (.35, .042 * (q - 1.5), .1), .014, .011, '#c9f3ea', outline=False)
        arms.append(a)

    def pose(p, attack):
        k = swing(p) if attack else 0
        t = max(0, k) ** 1.7
        topple(r, B, 5 * sin(p) * (1 - abs(k)) - 15 * max(0, -k) + 34 * t, .44, .42, .03 * cos(p) - .16 * t - .04 * max(0, -k))
        for i, b in enumerate(slabs):
            w = sin(p, -.11 * i)
            r.pose(b, (0, 4 * w, 0), (.045 * w, 0, 0), (1, 1, 1 + .06 * cos(p, -.11 * i) - .12 * max(0, k)))
        for i, a in enumerate(arms):
            r.pose(a, (0, 14 * sin(p, i / 3) - 20 * max(0, -k), 16 * cos(p, i / 3)), (.05 * sin(p, i / 3) + .16 * t, 0, .03 * t))
    return r, pose


@enemy
def ossuary_pelican():
    r = model(.74, .32, .24)
    grey, dark = '#9fb0c2', '#6c7c92'
    r.ball(B, (-.08, 0, 0), (.22, .13, .13), MARROW)
    for i in range(4):
        r.ring(B, (.06 - .1 * i, 0, 0), .145 - .016 * abs(i - 1), .024, BONE, (0, 90, 0), n=14)
    r.path(B, [(.12, 0, .1), (-.1, 0, .145), (-.32, 0, .06)], .035, .025, BONE)
    t = r.bone('tail', B, (-.3, 0, .04))
    for i in range(3):
        r.plate(t, [(0, -.04), (-.22, -.055), (-.28, 0), (-.2, .05), (0, .04)], .025, (grey, dark, grey)[i], rot=(0, 0, 24 * (i - 1)))
    n = r.bone('neck', B, (.1, 0, .06))
    for i, q in enumerate(((.03, 0, .04), (.07, 0, .12), (.08, 0, .2), (.1, 0, .28))):
        r.ball(n, q, .05, BONE)
    h = r.bone('head', n, (.12, 0, .34))
    r.ball(h, O, (.115, .095, .095), BONE)
    r.cone(h, (-.06, 0, .06), (-.24, 0, .14), .05, .005, grey)
    for d in S:
        r.ball(h, (.04, d * .08, .02), (.05, .035, .05), INK, outline=False)
        r.ball(h, (.06, d * .1, .025), .026, '#ffd23c', glow=1.6, outline=False)
    r.plate(h, [(.05, -.06), (.5, -.035), (.56, 0), (.5, .035), (.05, .06)], .04, '#ffb347', (0, 0, -.02))
    r.cone(h, (.54, 0, -.02), (.56, 0, -.1), .035, .005, RED)
    pouch = r.bone('pouch', h, (.27, 0, -.05))
    r.ball(pouch, (0, 0, -.14), (.27, .15, .17), '#ff8ca0', alpha=.5)
    for i, (x, y, z) in enumerate(((-.12, .03, -.13), (.0, -.05, -.17), (.11, .03, -.13), (.02, .05, -.23), (-.06, -.03, -.24), (.1, -.05, -.2))):
        r.path(pouch, [(x - .035, y - .035, z), (x + .04, y, z - .01), (x - .035, y + .035, z)], .022, .022, WHITE, outline=False)
        r.ball(pouch, (x + .02, y, z + .03), .017, WHITE, outline=False)
    r.path(pouch, [(-.24, 0, -.03), (-.18, 0, -.24), (0, 0, -.315), (.18, 0, -.23), (.27, 0, .0)], .014, .014, '#d85a74', outline=False)
    wings = pair(r, 'wing', -.02, .1, .08)
    for s, w in zip(S, wings):
        r.path(w, [O, (.08, s * .2, .06), (.0, s * .42, .02), (-.08, s * .62, -.02)], .036, .016, BONE)
        for i in range(6):
            y = .1 + .095 * i
            L = .3 - .018 * i
            r.plate(w, [(.04, -.045), (.05, .045), (-L, .06 + .02 * (i % 2)), (-L + .06, .01), (-L - .02, -.04)], .022, (grey, dark)[i % 2],
                    (.03 - .02 * i, s * y, .02), (0, 0, s * (6 + 5 * i)))
    for d in S:
        r.path(B, [(-.18, d * .06, -.1), (-.32, d * .06, -.16), (-.42, d * .06, -.12)], .02, .016, BONE)

    def pose(p, attack):
        bob(r, B, p, .05, .02)
        flap(r, wings, p, 34, 8)
        r.pose(n, (0, 6 * sin(p, -.1), 0))
        r.pose(h, (0, -5 * sin(p, -.2), 7 * cos(p)))
        r.pose(pouch, (7 * sin(p), 5 * cos(p, -.2), 0), scale=(1, 1, 1 + .1 * sin(p, -.25)))
        r.pose(t, (0, 9 * sin(p, -.3), 0))
    return r, pose


@enemy
def bell_diver():
    r = model(.36, .42, .42, .015)
    r.lathe(B, [(.36, 0), (.385, .035), (.33, .1), (.3, .36), (.24, .52), (.12, .61), (.02, .63)], BRONZE)
    r.ring(B, (0, 0, .03), .37, .045, '#8a5a2b')
    r.ring(B, (0, 0, .4), .287, .024, '#8a5a2b')
    for i in range(12):
        r.ball(B, (.302 * cos(i / 12), .302 * sin(i / 12), .4), .027, GOLD, outline=False)
    r.ball(B, (.29, 0, .22), (.07, .165, .165), '#ffe27a', glow=1.1, outline=False)
    r.ring(B, (.325, 0, .22), .17, .042, GOLD, (0, 90, 0))
    host = r.bone('tenant', B, (.3, 0, .22))
    skull(r, host, (0, 0, .015), .105)
    for s in S:
        r.ball(B, (.02, s * .29, .24), (.1, .04, .1), '#ffe27a', glow=.9, outline=False)
        r.ring(B, (.02, s * .305, .24), .1, .028, GOLD, (90, 0, 0))
    for a, z, q in ((.12, .13, .055), (.17, .1, .045), (.4, .12, .06), (.45, .2, .045), (.55, .14, .055), (.62, .32, .04), (.86, .12, .055), (.8, .2, .04)):
        R0 = .33 - .08 * z
        r.cone(B, (R0 * cos(a), R0 * sin(a), z), ((R0 + .07) * cos(a), (R0 + .07) * sin(a), z + .02), q, q * .55, WHITE, seg=8)
        r.ball(B, ((R0 + .072) * cos(a), (R0 + .072) * sin(a), z + .02), q * .45, INK, outline=False)
    legs = []
    for i in range(4):
        a = i / 4 + .125
        b = r.bone(f'leg{i}', B, (.24 * cos(a), .24 * sin(a), .02))
        k = (.2 * cos(a), .2 * sin(a), .07)
        e = (.26 * cos(a), .26 * sin(a), -.33)
        bone(r, b, O, k, .036)
        bone(r, b, k, e, .034)
        for w in (-.06, 0, .06):
            r.limb(b, e, (e[0] + .1 * cos(a, w), e[1] + .1 * sin(a, w), -.35), .022, .016, BONE, outline=False)
        legs.append((b, a, (-1) ** i))
    hose = r.bone('hose', B, (0, 0, .6))
    r.path(hose, [O, (-.04, 0, .12), (-.2, .02, .17), (-.36, 0, .08), (-.48, .02, .14)], .042, .035, '#ff7a3c')
    r.ring(hose, (0, 0, .01), .06, .03, GOLD)
    bub = [r.bone(f'bubble{i}', hose, (-.5, .02, .16)) for i in range(3)]
    for i, b in enumerate(bub):
        r.ball(b, O, .05 + .012 * i, '#d8f6ff', alpha=.65)

    def pose(p, attack):
        k = swing(p) if attack else 0
        lift = .16 * max(0, -k) - .06 * max(0, k)
        r.pose(B, (5 * sin(p), 5 * cos(2 * p) - 9 * max(0, -k) + 9 * max(0, k), 0), (.05 * k, 0, .03 * abs(cos(p)) + lift))
        for b, a, s in legs:
            up = max(0, s * cos(p))
            front = cos(a) > 0
            t = -52 * max(0, -k) if attack and front else -20 * up
            r.pose(b, (-t * sin(a) * .6, t * cos(a), 13 * s * sin(p)), (0, 0, 0 if front else -lift))
        r.pose(host, (0, 0, 20 * sin(p)), (.02 * sin(2 * p), 0, 0))
        r.pose(hose, (0, 7 * sin(p, -.2), 9 * cos(p)))
        for i, b in enumerate(bub):
            q = (p + i / 3) % 1
            r.pose(b, (0, 0, 0), (-.08 * q, .04 * sin(q), .34 * q), .25 + 1.0 * sin(q / 2))
    return r, pose


@enemy
def drowned_bishop():
    r = model(0, .31, .29)
    r.lathe(B, [(.27, .02), (.29, .05), (.2, .34), (.17, .52), (.19, .62), (.1, .7)], '#7a3aa8')
    r.lathe(B, [(.292, .03), (.283, .09)], GOLD)
    for s in S:
        r.path(B, [(.1, s * .09, .69), (.19, s * .07, .5), (.235, s * .065, .3), (.285, s * .06, .1)], .042, .046, WHITE, outline=False)
        r.ball(B, (.285, s * .06, .14), .034, GOLD, outline=False)
    cape = r.bone('cape', B, (-.1, 0, .66))
    r.plate(cape, [(-.16, .02), (.16, .02), (.27, -.35), (.29, -.62), (.12, -.57), (0, -.64), (-.12, -.57), (-.29, -.62), (-.27, -.35)], .04, '#4f2178', (-.06, 0, 0), (98, 0, 90))
    h = r.bone('head', B, (.06, 0, .78))
    cod, belly = '#7fc4cf', '#effaf2'
    r.ball(h, (.05, 0, 0), (.27, .15, .155), cod)
    r.ball(h, (.13, 0, -.065), (.2, .13, .08), belly)
    r.ball(h, (.31, 0, -.035), (.03, .085, .022), INK, outline=False)
    for s in S:
        r.ball(h, (.15, s * .13, .045), .068, '#fff3c4')
        r.ball(h, (.175, s * .185, .05), .036, INK, outline=False)
        r.limb(h, (.14, s * .12, .11), (.23, s * .13, .085), .02, .016, '#3f8494', outline=False)
        r.path(h, [(.29, s * .06, -.06), (.36, s * .12, -.13), (.33, s * .16, -.24)], .02, .01, belly)
        r.plate(h, [(0, 0), (-.13, s * .14), (-.2, s * .1), (-.12, 0)], .03, '#3f8494', (-.03, s * .12, -.02))
    r.limb(h, (.27, 0, -.12), (.29, 0, -.25), .018, .01, belly)
    mitre(r, h, (-.03, 0, .1), .25)
    r.ball(h, (.075, 0, .29), .036, RED, outline=False)
    arms = pair(r, 'arm', .04, .19, .58)
    for s, a in zip(S, arms):
        r.cone(a, O, (.17, s * .05, -.1), .06, .095, '#7a3aa8')
        r.ball(a, (.2, s * .055, -.1), (.06, .05, .045), cod)
    c = arms[0]
    r.limb(c, (.22, -.07, -.48), (.22, -.07, .45), .026, .026, GOLD)
    r.path(c, [(.22, -.07, .45), (.22, -.02, .58), (.24, .08, .62), (.26, .17, .54), (.26, .15, .42), (.25, .09, .41)], .032, .024, '#dfe9f2')
    r.cone(c, (.25, .1, .4), (.255, .17, .47), .035, .002, '#dfe9f2')
    lamp = r.bone('lamp', c, (.25, .09, .4))
    r.limb(lamp, O, (0, 0, -.07), .012, .012, GOLD, outline=False)
    r.ball(lamp, (0, 0, -.14), (.06, .06, .075), '#ffe27a', glow=1.7)
    r.lathe(lamp, [(.07, -.09), (.03, -.06)], GOLD)
    r.lathe(lamp, [(.06, -.23), (.07, -.2)], GOLD)
    drops = [r.bone(f'drop{i}', B, (.16 * cos(i / 4 + .1), .2 * sin(i / 4 + .1), .45)) for i in range(4)]
    for b in drops:
        r.ball(b, O, (.022, .022, .035), GHOST, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (6 * sin(p), 3 * abs(cos(p)) + 9 * k, 0), (.05 * k, 0, .03 * abs(sin(p))))
        r.pose(cape, (5 * sin(p, -.1), 7 + 7 * cos(2 * p, -.1), 0))
        r.pose(h, (-4 * sin(p), 5 * sin(2 * p) - 5 * k - 9, 9 * cos(p)), (.03, 0, .02), 1.2)
        r.pose(c, (0, 7 * sin(2 * p) + (-14 + 44 * k if attack else 0), 0), (0, 0, .03 * abs(sin(p))))
        r.pose(arms[1], (0, -25 + 9 * sin(p) - 30 * abs(k), 0))
        r.pose(lamp, (16 * sin(p, -.2), 14 * cos(p, -.2) - 25 * k, 0))
        for i, b in enumerate(drops):
            q = (p + i / 4) % 1
            r.pose(b, (0, 0, 0), (0, 0, -.42 * q * q), .4 + .7 * (1 - q))
    return r, pose


@enemy
def ballot_mimic():
    r = model(.3, .33, .3, .015)
    feet = pair(r, 'claw', 0, .14, .04, 'root')
    for f in feet:
        bone(r, f, (0, 0, .02), (-.05, 0, .16), .028, '#ffb347')
        bone(r, f, (-.05, 0, .16), (.02, 0, .29), .03, '#ffb347')
        for i in (-1, 0, 1):
            r.limb(f, (0, 0, 0), (.16 - .02 * abs(i), .085 * i, -.015), .026, .016, '#ffb347')
        r.limb(f, O, (-.1, 0, -.015), .024, .014, '#ffb347')
    r.box(B, (0, 0, .15), (.42, .54, .3), WOOD, bevel=.03)
    for s in S:
        r.box(B, (0, s * .2, .15), (.45, .06, .32), GOLD)
    r.box(B, (0, 0, .02), (.45, .57, .05), GOLD)
    r.box(B, (.2, 0, .285), (.06, .5, .05), GOLD)
    r.ball(B, (0, 0, .29), (.18, .23, .05), '#6d0f22', outline=False)
    for i in range(7):
        r.cone(B, (.2, .07 * (i - 3), .29), (.215, .07 * (i - 3), .39), .038, .003, WHITE)
    paper = '#f4f7ff'
    r.box(B, (.222, 0, .13), (.015, .2, .14), paper, outline=False, bevel=0)
    r.limb(B, (.235, -.05, .13), (.235, -.01, .09), .015, .015, RED, outline=False)
    r.limb(B, (.235, -.01, .09), (.235, .07, .18), .015, .015, RED, outline=False)
    lid = r.bone('lid', B, (-.2, 0, .31))
    r.box(lid, (.21, 0, .07), (.44, .56, .13), WOOD, bevel=.035)
    r.box(lid, (.21, 0, .02), (.46, .58, .04), GOLD)
    for s in S:
        r.box(lid, (.21, s * .2, .075), (.46, .06, .15), GOLD)
        r.ball(lid, (.3, s * .115, .17), .09, WHITE)
        r.ball(lid, (.37, s * .125, .19), .045, INK, outline=False)
        r.limb(lid, (.28, s * .19, .285), (.35, s * .06, .235), .024, .02, INK)
    r.box(lid, (.12, 0, .145), (.05, .26, .02), INK, outline=False)
    slip = r.bone('slip', lid, (.12, 0, .14))
    r.plate(slip, [(-.09, 0), (.09, 0), (.09, .22), (-.09, .22)], .02, paper, O, (90, 0, 90))
    for i in range(6):
        r.cone(lid, (.42, .078 * (i - 2.5), .01), (.425, .078 * (i - 2.5), -.085), .036, .003, WHITE)
    tongue = [r.bone('tongue0', B, (.16, 0, .31))]
    for i in range(1, 5):
        tongue.append(r.bone(f'tongue{i}', tongue[-1], (.105, 0, 0)))
    for i, b in enumerate(tongue):
        r.box(b, (.055, 0, 0), (.13, .17 - .012 * i, .02), paper if i % 2 else '#ffc4cf', bevel=.004)
        r.limb(b, (.03, -.03, .018), (.08, .03, .018), .012, .012, RED, outline=False)
    lock = r.bone('lock', B, (.25, .19, .1))
    r.ring(lock, (0, 0, -.03), .045, .014, STEEL, (0, 90, 0))
    r.box(lock, (.005, 0, -.1), (.05, .1, .1), GOLD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .13, .08, 8)
        r.pose(lid, (0, -20 - 10 * sin(2 * p) - 26 * max(0, -k) + 22 * max(0, k), 0))
        r.pose(slip, (0, -8 * sin(2 * p), 0), (0, 0, .05 * sin(2 * p) - .05))
        for i, b in enumerate(tongue):
            curl = 24 if i == 0 else 22
            r.pose(b, (0, (curl if not attack else curl - 24 * abs(k)) * (.55 if i == 0 else 1) + 9 * sin(2 * p, -.12 * i), 9 * sin(p, -.12 * i)))
        r.pose(lock, (22 * sin(p, -.15), 18 * cos(2 * p) * .5, 0))
    return r, pose


@enemy
def bone_collector():
    r = model(.34, .42, .4, .015)
    feet = shanks(r, .17, .3, .04)
    r.ball(B, (-.08, 0, .2), (.3, .33, .33), '#4a4668')
    loose = ((-.3, -.2, .3, -.12, -.32, .5, .036), (-.35, .1, .15, -.2, .33, .32, .04), (-.12, -.26, .1, .1, -.32, .3, .036),
             (-.36, .02, .42, -.1, -.14, .62, .042), (-.05, .2, .5, -.3, .16, .56, .036), (.05, .3, .12, -.06, .34, .4, .036),
             (-.2, -.05, .6, .06, .12, .56, .034), (-.38, -.12, .12, -.3, .14, .02, .036), (.02, -.2, .52, -.22, -.24, .6, .032))
    for x, y, z, u, v, w, q in loose:
        bone(r, B, (x, y, z), (u, v, w), q)
    skull(r, B, (-.28, -.2, .53), .1)
    skull(r, B, (-.18, .27, .1), .085)
    # Ribcage lantern in front.
    r.ball(B, (.2, 0, .14), (.1, .14, .15), '#ff9a2e', glow=1.5, outline=False)
    for i in range(4):
        r.ring(B, (.18, 0, .03 + .08 * i), .165 - .012 * abs(i - 1.5), .023, BONE, n=14)
    r.limb(B, (.34, 0, 0), (.34, 0, .3), .022, .024, BONE)
    net = '#35c0a8'
    for d in S:
        for i in range(4):
            a, c = .3 + .1 * i, .4 + .1 * i
            r.path(B, [(.36 * cos(a) - .06, .37 * sin(a), .42), (.42 * cos((a + c) / 2) - .06, .43 * sin((a + c) / 2), .2 + .05 * d), (.4 * cos(c) - .06, .41 * sin(c), -.06)][::d], .018, .018, net, outline=False)
    r.ring(B, (-.08, 0, .42), .33, .02, net, (0, -10, 0), outline=False)
    r.ring(B, (-.07, 0, .06), .385, .02, net, outline=False)
    h = r.bone('head', B, (.13, .06, .54))
    j = skull(r, h, (0, 0, .05), .165, eye='#8affc0')
    big = r.bone('big', B, (.02, -.36, .4))
    bone(r, big, O, (.08, -.1, -.24), .05)
    bone(r, big, (.08, -.1, -.24), (.27, -.06, -.17), .045)
    r.limb(big, (.27, -.03, -.36), (.29, -.09, .3), .055, .06, WHITE)
    for e, z in ((1, .33), (-1, -.39)):
        for w in S:
            r.ball(big, (.29 - .01 * (e < 0), -.06 + w * .06 + .03 * (e < 0), z), .078, WHITE)
    mid = r.bone('mid', B, (.02, .34, .36))
    bone(r, mid, O, (.1, .1, -.15), .036)
    bone(r, mid, (.1, .1, -.15), (.24, .03, -.06), .032)
    for q in range(3):
        r.limb(mid, (.24, .03, -.06), (.32, .03 + .045 * (q - 1), -.02), .018, .013, BONE)
    third = r.bone('third', B, (-.1, .14, .58))
    bone(r, third, O, (-.02, .12, .17), .032)
    bone(r, third, (-.02, .12, .17), (-.14, .02, .28), .028)
    bone(r, third, (-.2, -.09, .3), (-.1, .12, .3), .034, WHITE)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .1, .055, 9)
        r.pose(h, (8 * sin(p), 6 * sin(2 * p), 16 * cos(p)))
        r.pose(j, (0, 8 + 10 * sin(2 * p), 0))
        r.pose(big, (0, 11 * sin(p) + (-46 + 84 * k if attack else 0), 0))
        r.pose(mid, (0, -13 * sin(p) - 20 * k, 0))
        r.pose(third, (14 * sin(p), -22 * abs(sin(p)), 0))
    return r, pose


@enemy
def leaking_saint():
    r = model(0, .32, .32, .015)
    m, shade, moss = '#eef0f4', '#c3cad8', '#6fb04a'
    r.box(B, (0, 0, .09), (.56, .56, .18), shade, bevel=.03)
    r.box(B, (0, 0, .2), (.48, .48, .06), m, bevel=.02)
    for x, y, q in ((.27, .2, .07), (.28, -.1, .06), (-.2, .28, .08), (.05, -.28, .07), (-.28, -.12, .075), (.2, -.27, .055)):
        r.ball(B, (x, y, .06), (q, q, q * .8), moss)
    r.lathe(B, [(.2, .22), (.22, .25), (.18, .5), (.165, .68), (.2, .82), (.13, .92), (.06, .95)], m)
    for i in range(8):
        a = i / 8 + .06
        r.limb(B, (.2 * cos(a), .2 * sin(a), .25), (.165 * cos(a), .165 * sin(a), .6), .022, .012, shade, outline=False)
    r.ball(B, (.02, 0, 1.02), (.115, .115, .135), m)
    r.lathe(B, [(.17, .86), (.165, 1.0), (.15, 1.12), (.08, 1.2), (.01, 1.215)], m, (-.045, 0, 0), alpha=1.0)
    r.ball(B, (.095, 0, 1.01), (.065, .09, .11), '#f8e9dc', outline=False)
    r.ring(B, (-.06, 0, 1.13), .2, .024, GOLD, (0, 80, 0))
    for s in S:
        r.ball(B, (.15, s * .04, 1.035), (.018, .026, .012), '#51607a', outline=False)
        r.path(B, [(.0, s * .19, .8), (.12, s * .19, .66), (.2, s * .045, .74)], .062, .042, m)
        r.limb(B, (.2, s * .03, .72), (.25, s * .012, .86), .03, .022, '#f8e9dc')
    r.ball(B, (.158, 0, .965), (.012, .025, .008), '#51607a', outline=False)
    for pts in ([(.205, .06, .3), (.19, .1, .4), (.2, .04, .48), (.17, .09, .58)], [(.03, -.2, .6), (.1, -.17, .52), (.06, -.2, .42), (.12, -.19, .33)],
                [(-.18, .05, .7), (-.19, -.03, .58), (-.2, .05, .46), (-.2, 0, .33)], [(.0, .21, .75), (.03, .175, .6), (-.03, .19, .5)]):
        r.path(B, pts, .014, .012, '#3f4a63', outline=False)
    jets = []
    for x, y, z, d, s in ((.16, .04, 1.03, (.5, .1), .8), (.16, -.04, 1.03, (.5, -.1), .8), (.18, .07, .53, (.9, .5), 1.1),
                          (.08, -.19, .5, (.3, -1), 1.15), (-.19, .02, .55, (-1, .1), 1.05), (.01, .19, .62, (.1, 1), 1)):
        b = r.bone(f'jet{len(jets)}', B, (x, y, z))
        u, v = d
        r.path(b, [O, (.13 * u, .13 * v, .05), (.24 * u, .24 * v, .0), (.32 * u, .32 * v, -.12), (.36 * u, .36 * v, -.26)], .026, .04, '#4fc8f5', outline=False)
        r.ball(b, (.24 * u, .24 * v, .015), .035, FOAM, outline=False)
        r.ball(b, (.36 * u, .36 * v, -.27), .055, FOAM, outline=False)
        jets.append((b, s))
    pool = r.bone('pool', 'root', (.02, 0, .006))
    r.ball(pool, O, (.42, .42, .012), '#4fc8f5', alpha=.55)

    def pose(p, attack):
        k = swing(p) if attack else 0
        if attack:
            topple(r, B, 56 * max(0, k) ** 1.7 - 15 * max(0, -k), .28, .28, -.12 * max(0, k) ** 1.7)
        else:
            r.pose(B, (7 * sin(p), 0, 9 * cos(p)), (.05 * sin(2 * p), 0, .03 * abs(sin(p))))
        r.pose(pool, scale=(1 + .06 * sin(2 * p) + .18 * max(0, k), 1 + .06 * cos(2 * p) + .1 * max(0, k), 1))
        for i, (b, s) in enumerate(jets):
            q = 1 + .22 * sin(2 * p, i * .23) + .25 * abs(k)
            r.pose(b, scale=(s * q, s * q, s * (1 + .15 * cos(2 * p, i * .23))))
    return r, pose


@enemy
def casket_turtle():
    r = model(.27, .46, .37, .015)
    skin, dark = '#5fae5c', '#2f6f4a'
    trot = quadruped(r, B, .27, .27, .27, .085, skin, dark, 'flipper')
    r.ball(B, (0, 0, .03), (.43, .34, .12), dark)
    r.ball(B, (0, 0, -.03), (.38, .3, .09), '#d9d489')
    n = r.bone('neck', B, (.35, 0, .05))
    r.limb(n, (-.42, 0, -.05), (-.05, 0, -.01), .08, .09, skin)
    r.limb(n, (-.06, 0, -.01), (.14, 0, .09), .09, .09, skin)
    r.ball(n, (.24, 0, .13), (.17, .145, .125), skin)
    r.cone(n, (.32, 0, .12), (.45, 0, .06), .085, .03, '#cfe58e')
    r.ball(n, (.29, 0, .07), (.12, .11, .03), '#8c2f3f', outline=False)
    j = r.bone('jaw', n, (.2, 0, .06))
    r.ball(j, (.09, 0, -.03), (.13, .115, .04), '#cfe58e')
    eyes(r, n, .3, .11, .18, .055)
    for s in S:
        r.limb(n, (.25, s * .12, .26), (.36, s * .11, .225), .024, .02, dark)
    c = r.bone('casket', B, (-.03, 0, .12))
    r.box(c, (0, 0, .02), (.66, .46, .07), GOLD)
    r.box(c, (0, 0, .07), (.58, .39, .05), '#d02b48', outline=False)
    # The saint, asleep on the velvet.
    skull(r, c, (.19, 0, .19), .105, WHITE)
    for i in range(3):
        r.ring(c, (.05 - .06 * i, 0, .14), .085, .021, WHITE, (0, 90, 0), n=12, outline=False)
    for s in S:
        r.limb(c, (-.1, s * .045, .13), (-.27, s * .07, .13), .026, .024, WHITE, outline=False)
        r.limb(c, (.08, s * .1, .15), (-.03, s * .025, .24), .021, .021, WHITE, outline=False)
    r.box(c, (0, 0, .2), (.6, .41, .25), GHOST, alpha=.16, bevel=0)
    for s in S:
        r.plate(c, [(-.31, 0), (.31, 0), (.26, .26), (-.26, .26)], .012, GHOST, (0, s * .215, .325), (90 + s * 53, 0, 0), alpha=.24)
        for x in (-.3, .3):
            r.limb(c, (x, s * .21, .05), (x, s * .21, .33), .024, .024, GOLD)
            r.limb(c, (x, s * .21, .33), (x * .86, 0, .49), .022, .022, GOLD)
            r.cone(c, (x, s * .21, .33), (x, s * .21, .43), .033, .03, WHITE)
        r.limb(c, (-.3, s * .21, .33), (.3, s * .21, .33), .022, .022, GOLD)
    r.limb(c, (-.27, 0, .49), (.27, 0, .49), .026, .026, GOLD)
    for i in range(3):
        r.ball(c, (.2 * (i - 1), 0, .53), .034, (RED, '#58d6ff', RED)[i], outline=False)
    fl = [flame(r, c, (x, s * .21, .43), .042) for x in (-.3, .3) for s in S]
    t = r.bone('tail', B, (-.4, 0, .0))
    r.cone(t, O, (-.17, 0, -.04), .06, .008, skin)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 36)
        r.pose(B, (8 * sin(p), 4 * cos(2 * p) + 9 * max(0, k) - 5 * max(0, -k), 0), (.08 * k, 0, .035 * abs(cos(p)) + .03 * max(0, k)))
        r.pose(c, (-6 * sin(p, -.12), 0, 0))
        r.pose(n, (0, 7 * sin(2 * p) - 14 * max(0, -k) + 5 * max(0, k), 12 * sin(p)), (.27 * max(0, k) - .16 * max(0, -k), 0, .02 * k))
        r.pose(j, (0, 5 + 4 * sin(2 * p) + 34 * max(0, -k) - 5 * max(0, k), 0))
        r.pose(t, (0, 0, 22 * sin(p)))
        for i, f in enumerate(fl):
            flick(r, f, p, i * .27)
    return r, pose


@enemy
def wrapped_whale():
    r = model(.3, .52, .36, .015)
    lin, lin2, dirt = '#ecdcae', '#d2ba80', '#a88b58'
    r.ball(B, (.08, 0, .02), (.42, .32, .3), lin)
    r.ball(B, (-.22, 0, .02), (.32, .23, .22), lin2)
    for i, (x, R1, a, b, c) in enumerate(((.3, .245, 12, 78, lin2), (.2, .29, -14, 100, dirt), (.1, .31, 10, 84, lin2), (.0, .305, -10, 97, dirt), (-.1, .285, 14, 80, lin), (-.2, .25, -8, 98, dirt), (-.3, .21, 8, 84, lin))):
        r.ring(B, (x, 0, .02), R1 - .012, .034, c, (a, b, 0), outline=False)
    r.ball(B, (.36, .1, .1), (.13, .14, .12), INK)
    eye = r.bone('eye', B, (.46, .115, .11))
    r.ball(eye, O, .088, GLOW, glow=1.5, outline=False)
    r.ball(eye, (.07, .018, -.012), (.022, .036, .044), INK, outline=False)
    r.limb(B, (.36, .25, .17), (.45, .0, .24), .04, .036, lin)
    r.limb(B, (.4, .24, .0), (.49, .02, .01), .03, .03, lin2)
    r.path(B, [(.44, -.16, -.04), (.5, -.03, -.09), (.47, .1, -.08)], .016, .016, dirt, outline=False)
    r.limb(B, (.3, -.24, .1), (.4, -.12, .19), .028, .028, dirt, outline=False)
    r.path(B, [(.36, 0, -.17), (.42, 0, -.06)], .02, .02, GOLD, outline=False)
    for x, y, z, c in ((.42, 0, -.17, '#35c46a'), (.3, .25, -.1, RED), (.3, -.25, -.1, '#2f7fd0')):
        r.ball(B, (x, y, z), (.05, .05, .06), GOLD)
        r.ball(B, (x + .035, y * 1.12, z), .03, c, outline=False, glow=.8)
    fl = pair(r, 'flipper', .14, .27, -.08)
    for s, f in zip(S, fl):
        r.ball(f, (-.03, s * .17, -.09), (.11, .2, .045), lin2, (s * -28, 0, 0))
        r.ring(f, (.0, s * .12, -.06), .085, .022, dirt, (90, 0, 0), outline=False)
        r.ball(f, (-.05, s * .32, -.17), (.08, .07, .035), lin)
    t = r.bone('tail', B, (-.46, 0, .04))
    r.limb(t, (.04, 0, 0), (-.16, 0, .1), .14, .075, lin)
    r.ring(t, (-.06, 0, .05), .115, .024, dirt, (0, 60, 0), outline=False)
    fk = r.bone('fluke', t, (-.18, 0, .12))
    r.plate(fk, [(.06, 0), (0, .1), (-.1, .3), (-.2, .32), (-.15, .12), (-.1, 0), (-.15, -.12), (-.2, -.32), (-.1, -.3), (0, -.1)], .05, lin2, rot=(0, 25, 0))
    straps = [r.bone('strap0', B, (-.1, -.26, .12)), r.bone('strap1', B, (-.28, .16, .14))]
    for b in straps:
        r.path(b, [O, (-.1, -.02, .06), (-.2, .02, .0), (-.3, 0, .06)], .032, .022, lin)

    def pose(p, attack):
        k = swing(p) if attack else 0
        pull = sin(p)
        r.pose(B, (0, 5 * cos(p) + 5 * k, 0), (.05 * pull, 0, .03 * max(0, cos(p))), (1 + .045 * sin(p, .1), 1, 1 - .045 * sin(p, .1)))
        for s, f in zip(S, fl):
            r.pose(f, (s * (-6 + 13 * max(0, cos(p))), 0, -s * 30 * sin(p)))
        r.pose(t, (0, -10 + 12 * sin(p, -.2) + (42 * -max(0, -k) * -1 if attack else 0) + 30 * max(0, -k) - 24 * max(0, k), 0))
        r.pose(fk, (0, 18 * sin(p, -.35) + 26 * max(0, -k) - 28 * max(0, k), 0))
        r.pose(eye, (0, 0, 0), (0, .012 * sin(p), -.008), (1, 1, 1 if .1 < p < .97 or attack else .35))
        for i, b in enumerate(straps):
            r.pose(b, (0, 14 * sin(p, -.2 - .3 * i), 22 * cos(p, .3 * i)))
    return r, pose


@enemy
def rib_galleon():
    r = model(.42, .5, .34, .015)
    r.path(B, [(.5, 0, .22), (.36, 0, .02), (.1, 0, -.05), (-.2, 0, -.04), (-.42, 0, .04), (-.54, 0, .28)], .05, .05, BONE)
    r.ball(B, (-.04, 0, .13), (.42, .19, .15), '#574f7d')
    for i in range(7):
        x = .32 - .115 * i
        w = .25 - .02 * abs(i - 3)
        for s in S:
            r.path(B, [(x, 0, -.03), (x, s * w * .75, .0), (x, s * w, .13), (x, s * w * .92, .28)], .036, .026, BONE)
    for s in S:
        r.path(B, [(.5, 0, .28), (.3, s * .22, .27), (0, s * .25, .26), (-.3, s * .23, .28), (-.5, s * .1, .36)], .03, .03, WOOD)
    r.plate(B, [(.42, .06), (.28, .19), (-.44, .19), (-.5, .1), (-.5, -.1), (-.44, -.19), (.28, -.19), (.42, -.06)], .04, WOOD, (0, 0, .23))
    fig = r.bone('figurehead', B, (.52, 0, .26))
    j = skull(r, fig, (.02, 0, .04), .135, eye='#63d8ff')
    r.cone(fig, (.06, 0, .15), (.44, 0, .3), .036, .012, WHITE)
    for i in range(4):
        r.ring(fig, (.13 + .075 * i, 0, .178 + .03 * i), .034 - .004 * i, .012, OLD, (0, 68, 0), n=10, outline=False)
    masts = []
    for i, (x, hgt) in enumerate(((.14, .62), (-.2, .74))):
        m = r.bone(f'mast{i}', B, (x, 0, .24))
        n = 8
        for q in range(n):
            r.ball(m, (0, 0, hgt * q / n + .03), (.042, .05, .036), BONE)
        r.cone(m, (0, 0, 0), (0, 0, hgt), .025, .015, OLD)
        w = .27 + .04 * i
        r.limb(m, (0, -w, hgt * .9), (0, w, hgt * .9), .022, .022, BONE)
        s1 = r.bone(f'sail{i}', m, (.02, 0, hgt * .9))
        r.plate(s1, [(-w, 0), (w, 0), (w * .95, -.2), (w * 1.05, -.42), (w * .55, -.36), (w * .3, -.46), (0, -.37), (-w * .4, -.45), (-w * .7, -.35), (-w * 1.05, -.41), (-w * .93, -.2)],
                .025, '#aebccf', (.045, 0, 0), (84, 0, 90))
        r.ball(s1, (.075, 0, -.2), (.012, .075, .08), '#51607a', outline=False)
        for d in S:
            r.ball(s1, (.083, d * .03, -.19), (.012, .02, .024), '#e8eef6', outline=False)
        masts.append((m, s1))
    fg = r.bone('pennant', masts[1][0], (0, 0, .76))
    r.plate(fg, [(0, .05), (-.24, .02), (-.16, -.01), (-.24, -.05), (0, -.05)], .02, RED, rot=(90, 0, 0))
    lamp = r.bone('lamp', B, (-.55, 0, .4))
    r.limb(lamp, (0, 0, -.06), (0, 0, .05), .02, .02, GOLD)
    r.ball(lamp, (0, 0, .12), (.065, .065, .08), '#ffd75a', glow=1.7)
    r.lathe(lamp, [(.075, .18), (.02, .23)], GOLD)
    crew = [r.bone(f'crew{i}', B, l) for i, l in enumerate(((.27, -.1, .33), (-.02, .13, .33), (-.36, -.09, .35)))]
    for i, b in enumerate(crew):
        skull(r, b, O, .072)
        r.lathe(b, [(.076, .02), (.078, .045), (.03, .085)], (RED, '#2f7fd0', '#46b36a')[i])
        r.limb(b, (0, 0, -.05), (0, 0, -.12), .025, .03, BONE, outline=False)
    legs = []
    for x in (.24, -.3):
        for s in S:
            b = r.bone(f'leg{x}{s}', B, (x, s * .2, .02))
            bone(r, b, O, (.04, s * .1, -.17), .045)
            bone(r, b, (.04, s * .1, -.17), (-.01, s * .1, -.38), .04)
            r.ball(b, (.05, s * .1, -.4), (.1, .055, .035), BONE)
            legs.append((b, s * (1 if x > 0 else -1)))

    def pose(p, attack):
        k = swing(p) if attack else 0
        for b, s in legs:
            r.pose(b, (0, -21 * s * sin(p), 0), (0, 0, .055 * max(0, s * cos(p))))
        r.pose(B, (5 * sin(p), 3 * cos(2 * p) - 9 * max(0, -k) + 9 * max(0, k), 0), (.13 * k, 0, .025 * abs(cos(p))))
        r.pose(fig, (0, 4 * sin(2 * p) - 6 * k, 0), (.04 * max(0, k), 0, 0))
        r.pose(j, (0, 8 + 8 * sin(2 * p) + 14 * abs(k), 0))
        for i, (m, s1) in enumerate(masts):
            r.pose(m, (-4 * sin(p, -.1), -4 * cos(2 * p) + 9 * k, 0))
            r.pose(s1, (0, -9 - 7 * sin(p, -.2 * i), 0), scale=(1, 1, 1 + .05 * sin(2 * p, -.2 * i)))
        r.pose(fg, (0, 0, 24 * sin(2 * p)))
        r.pose(lamp, (12 * sin(p, -.2), 0, 0))
        for i, b in enumerate(crew):
            r.pose(b, (0, 0, 40 * sin(p, i / 3)), (0, 0, .03 * abs(sin(p, i / 3))))
    return r, pose


def urn_duck():
    r = model(.16, .27, .24)
    r.lathe(B, [(.12, 0), (.15, .03), (.27, .18), (.28, .28), (.2, .42), (.15, .46), (.18, .5)], '#2f62b5')
    r.ring(B, (0, 0, .2), .268, .026, GOLD)
    r.ring(B, (0, 0, .33), .25, .022, GOLD)
    for i in range(8):
        r.ball(B, (.285*cos(i/8), .285*sin(i/8), .265), .032, WHITE, outline=False)
    r.ring(B, (0, 0, .49), .175, .026, GOLD)
    for s in S:
        r.ring(B, (0, s*.27, .35), .075, .025, GOLD, (0, 90, 0))
    head = r.bone('head', B, (.04, 0, .5))
    r.cone(head, (0, 0, -.1), (.02, 0, .1), .05, .05, OLD)
    r.ball(head, (.04, 0, .16), (.145, .13, .125), BONE)
    for s in S:
        r.ball(head, (.13, s*.075, .18), (.05, .045, .055), MARROW, outline=False)
        r.ball(head, (.165, s*.08, .18), .022, GLOW, glow=1.6, outline=False)
    r.ball(head, (.23, 0, .125), (.14, .09, .03), '#ff9a2e')
    bill = r.bone('bill', head, (.12, 0, .1))
    r.ball(bill, (.09, 0, -.015), (.12, .075, .025), '#d97a1c')
    lid = r.bone('lid', head, (-.02, 0, .26))
    r.lathe(lid, [(.19, 0), (.18, .035), (.1, .08), (.03, .1)], '#2f62b5')
    r.ring(lid, (0, 0, .01), .18, .02, GOLD)
    r.ball(lid, (0, 0, .13), .05, GOLD)
    feet = pair(r, 'foot', .02, .11, .035, 'root')
    for f in feet:
        r.cone(f, O, (0, 0, .16), .035, .035, '#ff9a2e')
        r.ball(f, (.06, 0, -.01), (.15, .1, .03), '#ff9a2e')

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=13)
        r.pose(head, (0, 28*max(0, k), 0), (.05*max(0, k), 0, .03*sin(2*p)*(1-abs(k))-.14*max(0, -k)))
        r.pose(bill, (0, 9+9*sin(2*p) if not attack else 24*max(0, -k), 0))
        r.pose(lid, (9*sin(2*p, -.1), -9-14*max(0, k), 0), (0, 0, .02+.02*sin(2*p, -.1)))
    return r, pose


def crown_jelly():
    r = model(.66, .22, .2)
    bell = r.bone('bell', B)
    r.lathe(bell, [(.27, -.05), (.31, .02), (.28, .16), (.18, .27), (.03, .31)], '#b06be0', alpha=.72)
    r.ring(bell, (0, 0, -.035), .28, .035, '#7a3bb0')
    r.ball(bell, (0, 0, .07), (.17, .17, .13), '#e7a6ff', glow=.7, outline=False)
    eyes(r, bell, .27, .1, .07, .065, WHITE)
    mouth(r, bell, (.305, 0, -.01), .04, .02)
    crown = r.bone('crown', bell, (0, 0, .25))
    r.lathe(crown, [(.2, 0), (.215, .03), (.215, .11), (.2, .11)], GOLD)
    r.ring(crown, (0, 0, .015), .205, .03, '#e69a1f')
    for i in range(7):
        x, y = .2*cos(i/7), .2*sin(i/7)
        r.cone(crown, (x, y, .09), (1.15*x, 1.15*y, .27), .068, .012, GOLD, seg=8)
        r.ball(crown, (1.16*x, 1.16*y, .28), .034, RED)
        r.ball(crown, (1.1*x, 1.1*y, .065), .033, (RED, GLOW)[i % 2], outline=False)
    arms = []
    for i in range(6):
        a = i/6
        up = r.bone(f'arm{i}', B, (.18*cos(a), .18*sin(a), -.06))
        lo = r.bone(f'low{i}', up, (0, 0, -.2))
        c = ('#d58bff', '#8f4ac8')[i % 2]
        r.limb(up, O, (0, 0, -.2), .04, .033, c)
        r.limb(lo, O, (0, 0, -.2), .033, .012, c)
        if i % 2:
            r.cone(lo, (-.07, 0, -.09), (.07, 0, -.05), .02, .02, BONE)
            for x, z in ((-.08, -.093), (.08, -.047)):
                r.ball(lo, (x, 0, z), .033, BONE)
        arms.append((up, lo, a))

    def pose(p, attack):
        u = sin(p)
        r.pose(B, (3*cos(p), 3*u, 0), (0, 0, .045*sin(p, -.15)))
        r.pose(bell, scale=(1+.08*u, 1+.08*u, 1-.1*u))
        r.pose(crown, (4*sin(p, -.2), 4*cos(p, -.2), 0), (0, 0, .015*sin(p, -.2)))
        for up, lo, a in arms:
            r.pose(up, (-sin(a)*(-14*sin(p, -.1)), -cos(a)*(8+14*sin(p, -.1)), 0))
            r.pose(lo, (13*sin(p, a), 16*sin(p, -.3+a), 0))
    return r, pose


def sarcophagus_croc():
    r = model(.2, .55, .25)
    blue = '#2656b8'
    trot = quadruped(r, B, .25, .2, .17, .065, LINEN, GREEN)
    r.box(B, (-.08, 0, .08), (.72, .36, .2), GOLD, bevel=.05)
    for i in range(5):
        r.box(B, (-.35+.14*i, 0, .085), (.055, .375, .215), blue, bevel=.03)
    r.box(B, (-.08, 0, .2), (.6, .2, .06), GOLD, bevel=.02)
    r.ball(B, (-.05, 0, .235), (.08, .08, .03), RED)
    for s in S:
        r.plate(B, [(0, 0), (.26, .1), (.2, -.07), (.08, -.08)], .025, '#36c0c8', (-.02, s*.02, .235), (0, 0, 90*s))
    tail = [r.bone('tail0', B, (-.43, 0, .08))]
    r.cone(tail[0], O, (-.2, 0, -.03), .13, .085, GREEN)
    r.ring(tail[0], (-.07, 0, 0), .115, .025, LINEN, (0, 90, 0))
    tail.append(r.bone('tail1', tail[0], (-.2, 0, -.03)))
    r.cone(tail[1], O, (-.25, 0, -.03), .085, .01, GREEN)
    r.box(B, (.42, 0, .035), (.42, .27, .08), GREEN, (0, 0, 0), bevel=.03)
    r.box(B, (.42, 0, .078), (.36, .2, .02), RED, outline=False)
    lid = r.bone('lid', B, (.24, 0, .13))
    r.box(lid, (.2, 0, .04), (.44, .29, .1), GOLD, bevel=.04)
    for i in range(3):
        r.box(lid, (.1+.12*i, 0, .045), (.045, .3, .11), blue, bevel=.03)
    for s in S:
        r.ball(lid, (.06, s*.1, .12), .085, GOLD)
        r.ball(lid, (.12, s*.11, .13), .055, WHITE, outline=False)
        r.ball(lid, (.16, s*.12, .135), .028, INK, outline=False)
        r.ball(lid, (.4, s*.06, .1), .035, GOLD)
        for i in range(4):
            r.cone(lid, (.14+.085*i, s*.125, 0), (.14+.085*i, s*.13, -.09), .032, .004, WHITE, seg=6)
            r.cone(B, (.34+.085*i, s*.11, .07), (.34+.085*i, s*.115, .145), .028, .004, WHITE, seg=6)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 20)
        r.pose(B, (3*sin(p), 0, 4*sin(p)*(1-abs(k))), (.08*k, 0, .015*abs(sin(p))))
        r.pose(lid, (0, -14-7*sin(p) if not attack else -14-32*max(0, -k)+13*max(0, k), 0))
        for i, t in enumerate(tail):
            r.pose(t, (0, 0, 20*sin(p, -.15*i-.1)))
    return r, pose


ENEMIES['urn_duck'] = (urn_duck, 128, 1.6, True)
ENEMIES['crown_jelly'] = (crown_jelly, 128, 1.6, False)
ENEMIES['sarcophagus_croc'] = (sarcophagus_croc, 128, 1.6, True)

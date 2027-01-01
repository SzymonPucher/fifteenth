"""Obsidian Spire – every applicant of the month, and no two alike."""
from carving import CarvedRig, eyes, mouth
from enemies import sin, cos, swing, INK
from bodies import waddle, quadruped, hop, scuttle, flap, sway, bob, wheel

B, O, S = 'body', (0, 0, 0), (-1, 1)
WHITE, PAPER, CREAM = '#fffaf0', '#f7e7bb', '#e3cc92'
GOLD, BRASS, STEEL, IRON = '#ffc93c', '#d79a3c', '#a9b8cc', '#5f6b84'
GLASS, FACET, SHINE, VIOLET = '#3a2d58', '#6e58a8', '#c9b4ff', '#a45ae0'
RED, ORANGE, FLAME, PINK = '#e03b3b', '#ff7a1f', '#ffd23f', '#ff8fb0'
GREEN, LEAF, BLUE, NAVY = '#4fc46a', '#3f9446', '#3f8fe0', '#3556b0'
SWARM, FLIERS = ('glass_gnat',), ('glass_gnat', 'upside_cow', 'lantern_brain', 'rhinomoth')
ENEMIES = {}


def enemy(fn):
    n = fn.__name__
    ENEMIES[n] = (fn, 128, 1.0 if n in SWARM else 1.6, n not in FLIERS)
    return fn


def model(z, x=.32, y=.27, outline=.015):
    r = CarvedRig()
    r.shadow(x, y)
    r.bone(B, loc=(0, 0, z))
    return r


def grow(r):
    """Put the body on a bone of its own at the ground, to make the whole model bigger."""
    r.bone('size')
    r.bones[B].parent = r.bones['size']


def pair(r, name, x, y, z, parent=B):
    return [r.bone(name + str(s), parent, (x, s * y, z)) for s in S]


def fifteen(r, b, loc, s, color=RED, w=.1, side=1):
    """The number, s high, on a surface that looks toward +x, or toward -x with side -1."""
    x, y, z = loc
    q = lambda u, v: (x, y + side * u * s, z + v * s)
    k = dict(outline=False)
    r.path(b, [q(-.46, .3), q(-.28, .5), q(-.28, -.5)], w * s, w * s, color, **k)
    r.path(b, [q(.46, .5), q(.06, .5), q(.04, .08), q(.36, .1), q(.46, -.18), q(.32, -.48), q(.02, -.46)], w * s, w * s, color, **k)


def bolt(r, b, loc, s, color=FLAME, rot=(90, 0, 0)):
    r.plate(b, [(-.2 * s, 1.3 * s), (-.9 * s, -.15 * s), (-.15 * s, 0), (-.5 * s, -1.3 * s), (.8 * s, .4 * s), (.15 * s, .25 * s), (.6 * s, 1.4 * s)],
            .03, color, loc, rot, glow=1.7, outline=False)


@enemy
def filed_complaint():
    r = model(.27)
    feet = pair(r, 'roll', 0, .12, .05, 'root')
    for s, f in zip(S, feet):
        r.cone(f, (0, 0, -.02), (0, 0, .26), .062, .062, WHITE)
        r.ring(f, (0, 0, .12), .06, .014, BLUE, outline=False)
        r.ball(f, (.05, 0, -.01), (.12, .075, .045), INK)
    top = r.bone('upper', B, (0, 0, .28))
    for i in range(11):
        b, z = (B, .05 * i) if i < 6 else (top, .05 * (i - 6) + .02)
        r.box(b, (.012 * (-1) ** i, .014 * ((i * 3) % 5 - 2), z), (.4, .5, .046), (PAPER, CREAM, WHITE)[i % 3], (0, 0, ((i * 7) % 9 - 4) * 1.7), bevel=.006)
    r.bind(B, (.012, -.15, .13), (.43, .05, .32), RED)
    r.bind(top, (.012, -.15, .1), (.43, .05, .24), RED)
    for d in S:
        r.ball(top, (.03, -.15 + d * .1, .26), (.05, .1, .055), RED, (d * 24, 0, 0))
    r.ball(top, (.03, -.15, .25), .045, '#a81f2d')
    r.box(top, (.2, .07, .1), (.02, .4, .2), WHITE, outline=False, bevel=.004)
    for s, y, q in ((-1, -.03, .062), (1, .16, .08)):
        r.ball(top, (.205, y, .1), (.03, q, q * 1.05), INK, outline=False)
        r.ball(top, (.21, y + q * .8, .1 - q), (.02, q * .3, q * .4), INK, outline=False)
        r.ball(top, (.235, y + .015, .118), (.014, q * .42, q * .46), WHITE, outline=False)
        r.limb(top, (.22, y - q * .7, .2 + .035 * s), (.22, y + q * .8, .2 - .0 * s), .018, .018, INK, outline=False)
    r.box(B, (.215, .07, .11), (.014, .28, .15), WHITE, (6, 0, 0), outline=False, bevel=0)
    for z in (.055, .165):
        r.box(B, (.224, .07, z), (.012, .27, .02), RED, (6, 0, 0), outline=False, bevel=0)
    for i in range(5):
        r.box(B, (.224, -.03 + .05 * i, .11 + .005 * (i - 2)), (.012, .028, .06), RED, (6, 0, 0), outline=False, bevel=0)
    a = r.bone('slap', B, (.05, -.28, .24))
    r.limb(a, O, (.12, -.07, -.05), .028, .028, INK)
    r.box(a, (.24, -.08, .03), (.045, .3, .38), '#ffb84a', (0, 14, 12))
    r.box(a, (.245, -.02, .23), (.045, .13, .06), '#ffb84a', (0, 14, 12))
    r.box(a, (.225, -.09, .06), (.03, .27, .36), WHITE, (0, 14, 12), outline=False)
    l = r.bone('other', B, (.05, .28, .24))
    r.limb(l, O, (.1, .1, .08), .028, .028, INK)
    for q in range(3):
        r.limb(l, (.1, .1, .08), (.15, .13 + .03 * (q - 1), .15), .016, .013, INK, outline=False)
    loose = [r.bone(f'sheet{i}', B, (-.1, .12 * (i - 1), .55)) for i in range(3)]
    for b in loose:
        r.shroud(b, [(-.1, -.075), (.1, -.075), (.1, .075), (-.1, .075)], .016, WHITE)
        for q in S:
            r.box(b, (.0, .03 * q, .01), (.13, .014, .008), IRON, outline=False, bevel=0)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .1, .07, 9)
        r.pose(top, (-6 * cos(p, -.1), 7 * k, 9 * sin(p, -.1)), (0, .02 * sin(p, -.1), .015 * abs(sin(2 * p))))
        r.pose(a, (0, 10 * sin(p) - 36 * max(0, -k) + 18 * max(0, k), 14 * sin(p) - 65 * max(0, -k) + 55 * max(0, k)))
        r.pose(l, (0, -14 * sin(p), 0))
        for i, b in enumerate(loose):
            q = (p + i / 3) % 1
            r.pose(b, (160 * q, 40 * sin(q), 200 * q), (-.42 * q, .07 * sin(q), .1 + .3 * sin(q / 2)), max(.02, min(1, 5 * q, 5 * (1 - q))))
    return r, r.animate(pose, .95, -9)


@enemy
def glass_gnat():
    r = model(.66, .14, .13, .01)
    k = dict(seg=5, smooth=False)
    r.cone(B, (.02, 0, 0), (-.27, 0, -.08), .085, .004, GLASS, **k)
    r.cone(B, (.02, 0, 0), (.12, 0, .03), .085, .06, FACET, **k)
    for x in (-.06, -.14):
        r.ring(B, (x, 0, -.02 + .27 * x), .075 + .22 * x, .013, SHINE, (0, 105, 0), n=5, outline=False)
    r.crag(B, (.18, 0, .04), (.08, .085, .075), GLASS)
    for s in S:
        r.ball(B, (.205, s * .062, .065), .05, '#ff4fd0', glow=1.3, outline=False)
        r.cone(B, (.17, s * .03, .1), (.23, s * .09, .2), .014, .003, SHINE, outline=False)
        for i in range(3):
            r.path(B, [(.07 - .06 * i, s * .05, -.05), (.09 - .08 * i, s * .13, -.08), (.07 - .1 * i, s * .15, -.2)], .014, .007, GLASS, outline=False)
    r.cone(B, (.24, 0, .02), (.45, 0, -.1), .032, .002, SHINE, **k)
    wings = pair(r, 'wing', .03, .04, .075)
    for s, w in zip(S, wings):
        r.shroud(w, [(.05, 0), (.13, s * .2), (.06, s * .35), (-.05, s * .33), (-.07, s * .1)][::s], .012, '#d79bff', alpha=.7)
        r.plate(w, [(-.03, 0), (-.05, s * .15), (-.15, s * .24), (-.17, s * .1)][::s], .012, '#a06bff', alpha=.7)
        r.limb(w, (.04, 0, .006), (.06, s * .34, .006), .009, .006, WHITE, outline=False)

    def pose(p, attack):
        bob(r, B, p, .05, .04)
        flap(r, wings, (2 * p) % 1, 44, 14)
    return r, r.animate(pose, .63, 9)


@enemy
def loose_knight():
    r = model(0, .3, .28)
    black, lit = '#3b3358', '#7a69b8'
    r.fluted(B, [(.27, .0), (.27, .05)], GREEN)
    r.fluted(B, [(.29, .05), (.3, .1), (.27, .15), (.2, .18), (.21, .22), (.15, .27), (.13, .34)], black)
    r.ring(B, (0, 0, .105), .295, .026, GOLD)
    r.ring(B, (0, 0, .27), .15, .026, GOLD)
    h = r.bone('horse', B, (0, 0, .3))
    prof = [(-.14, 0), (-.2, .18), (-.17, .38), (-.07, .53), (.05, .6), (.11, .55), (.2, .44), (.33, .3), (.32, .2), (.22, .17), (.13, .22), (.09, .15), (.15, 0)]
    r.shroud(h, prof, .17, black, rot=(90, 0, 0), bevel=.045, smooth=True)
    r.ball(h, (.07, 0, .38), (.13, .125, .12), lit)
    r.ball(h, (.24, 0, .27), (.11, .085, .085), black)
    for s in S:
        r.cone(h, (.0, s * .06, .54), (.03, s * .09, .72), .045, .005, black)
        r.ball(h, (.13, s * .098, .42), .05, WHITE, outline=False)
        r.ball(h, (.155, s * .125, .43), .028, INK, outline=False)
        r.limb(h, (.08, s * .1, .49), (.19, s * .09, .47), .018, .014, INK, outline=False)
        r.ball(h, (.31, s * .045, .29), (.02, .018, .02), RED, outline=False)
        r.path(h, [(-.03, s * .09, .05), (-.08, s * .1, .2), (-.05, s * .1, .35)], .018, .012, SHINE, outline=False)
    r.box(h, (.27, 0, .2), (.12, .13, .03), WHITE, (0, 26, 0), outline=False)
    mane = []
    for i in range(6):
        b = r.bone(f'mane{i}', h, (-.0 - .15 * (i / 5) ** .7 - .03, 0, .56 - .1 * i))
        r.shroud(b, [(0, -.05), (-.15, .02 + .02 * (i % 2)), (-.2, .1), (-.06, .07), (.03, .06)], .07, (VIOLET, SHINE)[i % 2], rot=(90, 0, 0))
        mane.append(b)

    def pose(p, attack):
        k = swing(p) if attack else 0
        if attack:
            r.pose(B, (0, -16 * max(0, -k) + 13 * max(0, k), 0), (.1 * max(0, k), 0, .38 * max(0, -k) ** .7), (1 + .1 * max(0, k), 1 + .1 * max(0, k), 1 + .08 * max(0, -k) - .2 * max(0, k)))
        else:
            hop(r, B, p, .24)
        r.pose(h, (0, -8 * sin(p, -.1) + 10 * k, 5 * sin(p)))
        for i, b in enumerate(mane):
            r.pose(b, (0, 15 * sin(p, -.1 - .04 * i) - 12 * k, 0))
    return r, r.animate(pose, 1.3, -16)


@enemy
def ballerina_shark():
    r = model(.6, .22, .22)
    grey, belly = '#6f8fb8', '#f2f7ff'
    r.scales(B, (0, 0, .2), (.17, .175, .33), grey)
    r.ball(B, (.06, 0, .18), (.13, .14, .27), belly)
    h = r.bone('head', B, (.02, 0, .46), (0, 12, 0))
    r.scales(h, (.0, 0, .04), (.17, .16, .16), grey)
    r.horn(h, (.02, 0, .07), (.36, 0, .12), .15, .03, grey)
    r.ball(h, (.36, 0, .12), .032, grey)
    r.ball(h, (.13, 0, -.03), (.12, .125, .07), '#7c1f3c', outline=False)
    j = r.bone('jaw', h, (-.02, 0, -.05))
    r.ball(j, (.11, 0, -.03), (.16, .13, .045), belly)
    r.ball(j, (.12, 0, -.005), (.12, .1, .025), '#c2325c', outline=False)
    for i in range(5):
        y = .1 * (i - 2) / 2
        r.cone(j, (.24 - 5 * y * y, y, -.015), (.25 - 5 * y * y, y, .045), .02, .002, WHITE, outline=False)
    for i in range(7):
        y = .11 * (i - 3) / 3
        r.cone(h, (.23 - 4 * y * y, y, .015), (.24 - 4 * y * y, y, -.055), .026, .002, WHITE, outline=False)
    for s in S:
        r.ball(h, (.12, s * .125, .115), .045, WHITE, outline=False)
        r.ball(h, (.145, s * .15, .125), .028, INK, outline=False)
        r.limb(h, (.1, s * .155, .17), (.05, s * .19, .2), .012, .008, INK, outline=False)
        for i in range(3):
            r.limb(B, (.04 + .035 * i, s * (.155 - .006 * i), .3), (.03 + .035 * i, s * (.16 - .006 * i), .38), .01, .01, '#37567c', outline=False)
        r.ball(h, (.18, s * .1, .04), (.03, .025, .02), PINK, outline=False)
    r.ring(h, (-.02, 0, .17), .085, .014, GOLD, (0, -14, 0))
    for i in range(5):
        r.cone(h, (.055 - .03 * abs(i - 2), .042 * (i - 2), .19), (.06 - .03 * abs(i - 2), .046 * (i - 2), .31 - .035 * abs(i - 2)), .026, .004, GOLD)
    r.ball(h, (.075, 0, .24), .026, '#ff4f9a', outline=False, glow=1)
    r.fin(B, [(.0, -.14), (-.2, .1), (-.02, .13)], .045, grey, (-.13, 0, .22), (90, 0, 0))
    t = r.bone('tail', B, (-.12, 0, -.02))
    r.limb(t, O, (-.22, 0, .02), .09, .035, grey)
    r.fin(t, [(0, 0), (-.17, .2), (-.08, .03), (-.13, -.13)], .04, grey, (-.2, 0, .02), (90, 0, 0))
    skirt = r.bone('tutu', B, (0, 0, -.02))
    for z, R1, c in ((.0, .32, '#ff7fb2'), (.05, .27, '#ffc2dc')):
        r.pleats(skirt, [(.13, z + .07), (R1 * .6, z + .055), (R1, z + .0), (R1, z - .025), (R1 * .6, z + .015), (.13, z + .03)][::-1], c)
        for i in range(12):
            a = i / 12
            r.ball(skirt, (R1 * cos(a), R1 * sin(a), z - .012), (.05, .05, .034), c, outline=False)
    legs = pair(r, 'leg', 0, .06, -.04)
    for s, b in zip(S, legs):
        r.limb(b, O, (0, 0, -.4), .056, .04, '#ffe3ec')
        r.cone(b, (0, 0, -.37), (.01, 0, -.55), .05, .024, '#ff4f97')
        r.path(b, [(.0, .045, -.35), (.02, -.045, -.29), (.0, .045, -.22)], .012, .012, '#ff5fa0', outline=False)
    fins = pair(r, 'fin', .02, .15, .3)
    for s, f in zip(S, fins):
        r.path(f, [O, (.02, s * .17, .1), (.06, s * .14, .3)], .055, .03, grey)
        r.ball(f, (.07, s * .1, .36), (.03, .07, .05), grey)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back = max(0, k), max(0, -k)
        # A whole turn on the way into the bite.
        turn = 360 * (min(1, p / .58) if attack else p)
        r.pose(B, (4 * sin(p), 3 * cos(p) - 10 * back + 26 * hit, turn), (.16 * hit - .05 * back, 0, .035 * abs(sin(2 * p))))
        r.pose(h, (0, -14 * back - 12 * hit + 4 * sin(2 * p), 0))
        r.pose(j, (0, 8 + 5 * sin(2 * p) * (1 - abs(k)) + 32 * back - 10 * hit, 0))
        r.pose(skirt, (6 * sin(2 * p, -.1), 6 * cos(2 * p, -.1), 0), scale=(1, 1, 1))
        r.pose(legs[0], (0, 4 * sin(p), 0))
        r.pose(legs[1], (62 + 9 * sin(2 * p), 22, 0) if not attack else (62 * (1 - hit), 22 * (1 - hit) + 48 * hit, 0))
        for s, f in zip(S, fins):
            r.pose(f, (s * (10 * sin(2 * p) + 45 * max(0, k)), -26 * k, 0))
        r.pose(t, (0, 9 * sin(2 * p), 14 * cos(2 * p)))
    return r, r.animate(pose, .9, 9)


@enemy
def ink_clerk():
    r = model(.44, .4, .38)
    skin, pale = '#4d78e0', '#b3c8ff'
    r.pleats(B, [(.17, -.12), (.2, -.03), (.18, .14), (.1, .2)], '#d9963a')
    for i in range(3):
        r.ball(B, (.19 - .01 * i, 0, -.03 + .07 * i), .022, WHITE, outline=False)
    r.shroud(B, [(-.06, .0), (.0, .1), (.06, .0), (.0, -.03)], .02, WHITE, (.17, 0, .13), (90, 0, 90), outline=False)
    r.plate(B, [(-.07, .035), (0, 0), (-.07, -.035)], .03, RED, (.19, 0, .14), (90, 0, 90))
    r.plate(B, [(.07, .035), (0, 0), (.07, -.035)], .03, RED, (.19, 0, .14), (90, 0, 90))
    h = r.bone('head', B, (0, 0, .4))
    r.rag(h, (-.06, 0, .06), (.27, .235, .25), skin)
    r.ball(h, (.07, 0, -.07), (.17, .19, .12), skin)
    eyes(r, h, .19, .1, .01, .085)
    r.ball(h, (.235, 0, -.105), (.02, .05, .016), INK, outline=False)
    r.ring(h, (-.03, 0, .125), .225, .028, '#1d5d38', (0, -4, 0))
    r.shroud(h, [(.0, -.23), (.12, -.21), (.19, -.12), (.21, 0), (.19, .12), (.12, .21), (0, .23)], .026, '#35e07c', (.06, 0, .12), (0, -4, 0))
    ink = r.bone('ink', h, (-.07, 0, .3))
    r.fluted(ink, [(.12, 0), (.13, .03), (.13, .13), (.06, .17), (.06, .21), (.08, .23)], '#2b2450')
    r.box(ink, (.12, 0, .08), (.03, .15, .08), WHITE, outline=False)
    r.path(ink, [(.02, .02, .2), (-.06, .07, .38), (-.15, .09, .5)], .014, .008, WHITE, outline=False)
    r.plate(ink, [(-.02, 0), (.05, .12), (.0, .28), (-.05, .12)], .02, WHITE, (-.06, .07, .3), (90, 26, 0))
    walkers, clerks = [], []
    for i in range(4):
        a = i / 4 + .125
        b = r.bone(f'leg{i}', B, (.11 * cos(a), .13 * sin(a), -.1))
        r.path(b, [O, (.15 * cos(a), .15 * sin(a), .0), (.25 * cos(a), .25 * sin(a), -.2), (.31 * cos(a), .31 * sin(a), -.31), (.4 * cos(a, .02), .4 * sin(a, .02), -.28)], .075, .026, skin)
        for q in (.17, .26):
            r.ball(b, (q * cos(a) * 1.1, q * sin(a) * 1.1, -.07 - 1.4 * (q - .17)), .028, pale, outline=False)
        walkers.append((b, (-1) ** i))
    for i, (x, y, z) in enumerate(((.12, -.16, .1), (.12, .16, .1), (-.02, -.19, .13), (-.02, .19, .13))):
        d = 1 if y > 0 else -1
        b = r.bone(f'arm{i}', B, (x, y, z))
        e = (.26, d * .09, .03) if i < 2 else (.08, d * .28, .14)
        r.path(b, [O, (e[0] * .4, e[1] * .75, e[2] - .09), e], .058, .036, skin)
        r.ring(b, (e[0] * .3, e[1] * .5, e[2] * .4 - .055), .062, .018, RED, (60, 0, 0), outline=False)
        r.cone(b, (e[0], e[1], e[2] + .11), (e[0], e[1], e[2] - .02), .034, .044, '#d98f45')
        r.ball(b, (e[0], e[1], e[2] + .14), .056, '#d98f45')
        r.box(b, (e[0], e[1], e[2] - .055), (.17, .19, .075), (RED, GREEN, GOLD, '#ff7ad0')[i])
        r.box(b, (e[0], e[1], e[2] - .1), (.15, .17, .025), '#fff3d0', bevel=.004)
        clerks.append(b)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5 * cos(p), 3 * sin(2 * p) + 12 * k, 0), (.03 * k, 0, .035 * abs(cos(p))))
        r.pose(h, (-6 * cos(p), 5 * sin(2 * p), 8 * sin(p)))
        r.pose(ink, (6 * cos(p, -.1), 6 * sin(2 * p, -.1), 0))
        for b, s in walkers:
            up = max(0, s * cos(p))
            r.pose(b, (0, -10 * up, 17 * s * sin(p)), (0, 0, .05 * up))
        for i, b in enumerate(clerks):
            if attack:
                # Right and left hammer in turns, twice as fast as it walks.
                w = sin(2 * p, .5 * (i % 2) + .25 * (i // 2))
                r.pose(b, (0, 30 * max(0, w) - 58 * max(0, -w), 0), (.1 * max(0, w), 0, .1 * max(0, -w) - .04 * max(0, w)))
            else:
                r.pose(b, (0, 15 * sin(p, i * .25), 0))
    return r, r.animate(pose, 1.12, -8)


@enemy
def lava_peacock():
    r = model(.44, .34, .36)
    rock, lava = '#4a3f58', '#ff6a1a'
    feet = pair(r, 'claw', .0, .1, .04, 'root')
    for f in feet:
        r.limb(f, O, (-.02, 0, .33), .024, .034, rock)
        for i in (-1, 0, 1):
            r.limb(f, O, (.12, .06 * i, -.015), .022, .014, lava)
    r.plume(B, (.0, 0, .0), (.25, .18, .18), rock)
    for pts in ([(.18, -.12, .05), (.08, -.17, -.02), (.0, -.17, .06), (-.1, -.16, -.03)], [(.18, .12, .05), (.08, .17, -.02), (.0, .17, .06), (-.1, .16, -.03)],
                [(.24, 0, -.02), (.2, .03, -.09), (.12, -.03, -.15)]):
        r.path(B, pts, .018, .015, lava, glow=1.4, outline=False)
    n = r.bone('neck', B, (.17, 0, .07))
    r.path(n, [O, (.07, 0, .13), (.05, 0, .26), (.08, 0, .36)], .1, .062, '#2f6fd8')
    r.ring(n, (.06, 0, .19), .077, .018, lava, glow=1.2, outline=False)
    r.plume(n, (.1, 0, .4), (.095, .08, .08), '#2f6fd8')
    r.cone(n, (.17, 0, .39), (.29, 0, .36), .036, .003, GOLD)
    eyes(r, n, .135, .062, .425, .034)
    for i in (-1, 0, 1):
        r.limb(n, (.08, .02 * i, .47), (.04, .07 * i, .59), .01, .008, GOLD, outline=False)
        r.ball(n, (.035, .075 * i, .61), .034, FLAME, glow=1.8, outline=False)
    tail = r.bone('fan', B, (-.19, 0, .12), (0, -16, 0))
    feathers = []
    for i in range(11):
        a = (i - 5) * 17
        b = r.bone(f'plume{i}', tail, (0, 0, 0), (a, 0, 0))
        L = .66 - .012 * abs(i - 5)
        r.shroud(b, [(-.02, .08), (-.075, L * .62), (-.11, L * .82), (-.05, L * .92), (-.03, L * 1.1), (.0, L * .98), (.03, L * 1.12), (.05, L * .92), (.11, L * .82), (.075, L * .62), (.02, .08)],
                .035, (ORANGE, '#e8431c')[i % 2], (-.012 * (i % 2), 0, 0), (90, 0, 90))
        r.ball(b, (.02, 0, L * .77), (.018, .066, .085), FLAME, glow=1.35, outline=False)
        r.ball(b, (.034, 0, L * .77), (.016, .038, .05), '#7a1420', outline=False)
        r.ball(b, (.045, .008, L * .78), (.012, .014, .018), WHITE, outline=False)
        feathers.append((b, i))

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, .4 * k, .12, .09, 5)
        r.pose(n, (0, 9 * sin(2 * p) - 10 * max(0, -k) + 26 * max(0, k), 0), (.02 * sin(2 * p) + .07 * max(0, k), 0, -.02 * max(0, k)))
        r.pose(tail, (4 * sin(p), 4 * sin(2 * p, -.1) - 24 * max(0, -k) + 36 * max(0, k), 0), (.05 * max(0, k), 0, .05 * max(0, k)))
        for b, i in feathers:
            f = sin(2 * p, i * .19)
            r.pose(b, (2.5 * sin(p, .1 * i) + (i - 5) * (3.5 * max(0, k) - 7 * max(0, -k)), 2.5 * f, 0), scale=(1, 1 + .15 * max(0, k), 1 + .05 * f + .1 * max(0, k)))
    return r, r.animate(pose, .87, -13)


@enemy
def upside_cow():
    r = model(.72, .28, .2)
    r.fur(B, O, (.34, .22, .21), WHITE)
    for x, y, z, a, b, c in ((.1, .13, .08, .13, .1, .12), (-.17, -.13, .07, .13, .1, .12), (-.12, .15, -.08, .12, .08, .1), (.12, -.15, -.07, .12, .08, .11), (-.02, 0, -.17, .13, .12, .06)):
        r.ball(B, (x, y, z), (a, b, c), '#2f2a38', outline=False)
    # What should hang, stands.
    ud = r.bone('udder', B, (-.12, 0, .19))
    r.ball(ud, O, (.12, .11, .08), PINK)
    for x in S:
        for y in S:
            r.limb(ud, (.04 * x, .045 * y, .05), (.045 * x, .055 * y, .12), .022, .018, '#ff6f98')
    legs = []
    for x in (.2, -.24):
        for s in S:
            b = r.bone(f'leg{x}{s}', B, (x, s * .13, .12))
            r.horn(b, O, (0, 0, .26), .066, .05, WHITE)
            if x * s > 0:
                r.ring(b, (0, 0, .13), .054, .02, '#2f2a38', outline=False)
            r.cone(b, (0, 0, .25), (0, 0, .33), .056, .062, '#5a4a5e')
            legs.append((b, s * (1 if x > 0 else -1)))
    h = r.bone('head', B, (.34, 0, -.02))
    r.limb(h, (-.1, 0, 0), (.02, 0, -.02), .12, .11, WHITE)
    r.mane(h, (.1, 0, -.04), (.14, .13, .14), '#2f2a38')
    r.ball(h, (.12, 0, -.04), (.13, .05, .14), WHITE, outline=False)
    r.ball(h, (.2, 0, .06), (.11, .12, .085), PINK)
    for s in S:
        r.ball(h, (.3, s * .05, .055), (.014, .022, .026), '#8a2f52', outline=False)
        r.ball(h, (.18, s * .1, -.08), .054, WHITE, outline=False)
        r.ball(h, (.225, s * .11, -.075), .028, INK, outline=False)
        r.ball(h, (.18, s * .1, -.11), (.052, .058, .032), '#2f2a38', outline=False)
        r.ball(h, (.03, s * .18, -.07), (.045, .09, .035), '#2f2a38', (s * 24, 0, 0))
        r.path(h, [(.08, s * .08, -.16), (.1, s * .13, -.25), (.15, s * .1, -.31)], .034, .012, GOLD)
    j = r.bone('jaw', h, (.16, 0, .12))
    r.ball(j, (.05, 0, .01), (.085, .09, .035), '#ffb7cc')
    r.limb(j, (.1, .03, .03), (.2, .1, .1), .009, .007, GREEN, outline=False)
    r.ball(j, (.21, .11, .11), (.03, .03, .02), FLAME, outline=False)
    r.ring(B, (.27, 0, .0), .165, .025, RED, (0, 78, 0))
    bell = r.bone('bell', B, (.26, 0, .16))
    r.limb(bell, O, (0, 0, .07), .012, .012, RED, outline=False)
    r.fluted(bell, [(.02, .06), (.05, .08), (.06, .16), (.09, .2)], GOLD)
    r.ball(bell, (0, 0, .21), .035, '#8a5a1a', outline=False)
    t = r.bone('tail', B, (-.33, 0, .02))
    r.path(t, [O, (-.09, 0, .06), (-.1, 0, .2), (-.14, 0, .29)], .022, .014, WHITE)
    r.ball(t, (-.15, 0, .33), (.035, .035, .06), '#2f2a38')

    def pose(p, attack):
        r.pose(B, (6 * sin(p), 5 * cos(p), 0), (0, .03 * cos(p), .05 * sin(p)))
        for b, s in legs:
            r.pose(b, (0, 24 * s * sin(p), 0))
        r.pose(h, (0, 6 * sin(p, -.1), 8 * cos(p)))
        r.pose(j, (0, -7 * abs(sin(2 * p)), 7 * sin(2 * p)))
        r.pose(bell, (20 * sin(p, -.15), 16 * cos(p, -.15), 0))
        r.pose(ud, (9 * sin(p, -.2), 7 * cos(p, -.2), 0))
        r.pose(t, (24 * sin(p, -.2), 14 * cos(p), 0))
    return r, r.animate(pose, 1.09, 11)


@enemy
def hourglass_widow():
    r = model(.3, .42, .42)
    dark = '#40335c'
    step = scuttle(r, B, 4, .28, .5, .13, dark, .03)
    r.shell(B, (.04, 0, 0), (.19, .15, .12), dark)
    h = r.bone('head', B, (.24, 0, .02))
    r.shell(h, O, (.12, .125, .11), dark)
    for x, y, z, q in ((.1, .045, .05, .036), (.075, .095, .04, .028), (.105, .035, -.01, .022), (.07, .06, .09, .024)):
        for s in S:
            r.ball(h, (x, s * y, z), q, '#ff3b4e', glow=1.5, outline=False)
    for s in S:
        r.path(h, [(.08, s * .05, -.05), (.14, s * .06, -.09), (.13, s * .035, -.17)], .028, .008, GOLD)
    g = r.bone('glass', B, (-.12, 0, .06), (0, -24, 0))
    r.fluted(g, [(.2, 0), (.215, .03), (.2, .06)], BRASS)
    r.lathe(g, [(.2, .6), (.215, .63), (.2, .66)], BRASS)
    for i in range(3):
        a = i / 3 + .5
        r.limb(g, (.19 * cos(a), .19 * sin(a), .05), (.19 * cos(a), .19 * sin(a), .61), .02, .02, BRASS)
    r.lathe(g, [(.12, .06), (.155, .12), (.14, .22), (.035, .33), (.14, .44), (.155, .54), (.12, .6)], '#cfeaff', alpha=.42)
    r.lathe(g, [(.13, .065), (.14, .12), (.08, .19), (.005, .25)], '#ff3b3b')
    r.fluted(g, [(.02, .345), (.11, .43), (.135, .5), (.002, .47)], '#ff3b3b')
    grains = [r.bone(f'grain{i}', g, (0, 0, .34)) for i in range(3)]
    for b in grains:
        r.ball(b, O, .02, '#ffb03a', glow=1.3, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p, k)
        r.pose(B, (4 * cos(p), -12 * max(0, -k) + 13 * max(0, k), 0), (.08 * k, 0, .025 * abs(sin(2 * p))))
        r.pose(h, (0, 7 * sin(2 * p) - 10 * k, 0))
        r.pose(g, (8 * sin(p, -.1), 6 * cos(2 * p) + 44 * max(0, k) - 14 * max(0, -k), 0))
        for i, b in enumerate(grains):
            r.pose(b, loc=(0, 0, -.12 * ((2 * p + i / 3) % 1)))
    return r, r.animate(pose, 1.04, 4)


@enemy
def eye_bouquet():
    r = model(.2, .33, .33)
    step = scuttle(r, B, 3, .18, .33, .13, '#a8703f', .036)
    r.fluted(B, [(.13, -.04), (.2, .05), (.23, .17), (.18, .3), (.11, .37), (.15, .43)], '#eef4ff')
    for z, R1 in ((.07, .212), (.29, .19)):
        r.ring(B, (0, 0, z), R1, .018, BLUE, outline=False)
    for i in range(6):
        a = i / 6
        r.ball(B, (.228 * cos(a), .228 * sin(a), .18), (.045, .045, .055), BLUE, outline=False)
    for pts in ([(.14, .06, .4), (.19, .1, .3), (.215, .06, .22), (.21, .11, .12)], [(-.1, -.14, .37), (-.12, -.17, .26), (-.06, -.22, .17)]):
        r.path(B, pts, .012, .009, '#39425c', outline=False)
    r.ball(B, (0, 0, .42), (.12, .12, .03), '#3a2a20', outline=False)
    stems = []
    spec = ((.16, .0, .25, .135, '#ff7a1f'), (.02, -.24, .3, .12, '#3fc46a'), (.02, .24, .3, .12, '#b14fe0'), (-.05, .0, .47, .13, '#2f8fe8'), (-.2, -.15, .36, .105, '#e0365c'), (-.2, .16, .34, .105, '#ffc02e'))
    for i, (x, y, z, q, c) in enumerate(spec):
        b = r.bone(f'stem{i}', B, (x * .25, y * .25, .4))
        r.path(b, [O, (x * .35, y * .35, z * .55), (x * .75, y * .75, z)], .024, .02, LEAF)
        e = r.bone(f'eye{i}', b, (x * .75, y * .75, z + q * .4), (0, 0, 0))
        for w in range(7):
            u = w / 7
            r.ball(e, (-.03, q * 1.02 * cos(u), q * 1.02 * sin(u)), (.03, q * .46, q * .46), c)
        r.ball(e, (.02, 0, 0), q, WHITE)
        r.ball(e, (.02 + q * .72, 0, 0), (q * .4, q * .56, q * .56), c, outline=False)
        r.ball(e, (.02 + q * 1.02, 0, 0), (q * .16, q * .3, q * .3), INK, outline=False)
        r.ball(e, (.02 + q * 1.08, -q * .16, q * .2), q * .12, WHITE, outline=False)
        stems.append((b, e, y))
    for i in range(5):
        a = i / 5 + .1
        r.plate(B, [(0, 0), (.12, .05), (.27, 0), (.12, -.05)], .022, GREEN, (.08 * cos(a), .08 * sin(a), .42), (0, -34, 360 * a))

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p)
        r.pose(B, (5 * cos(p), 7 * k, 0), (.03 * k, 0, .025 * abs(sin(2 * p))))
        for i, (b, e, y) in enumerate(stems):
            r.pose(b, (7 * sin(p, i * .21), 7 * cos(p, i * .17) - 16 * max(0, -k) + 26 * max(0, k), 0))
            if attack:
                r.pose(e, (0, 8 - 26 * max(0, k), -55 * y * max(0, k)), scale=1 + .22 * max(0, k) - .1 * max(0, -k))
            else:
                r.pose(e, (0, 14 * sin(p, i * .33), 48 * sin(p, i * .41)))
    return r, r.animate(pose, .86, -11)


CURVE = ((-.25, 0), (-.125, -1), (0, 1), (.125, .4), (.25, 0))


@enemy
def swan_tank():
    r = model(.22, .5, .42)
    H = r.bone('hull', B)
    steel, dark = '#8ea6c4', '#55647f'
    r.bind(H, (0, 0, .08), (.72, .4, .2), steel, bevel=.04)
    r.box(H, (.3, 0, .1), (.2, .38, .12), '#9db2ca', (0, 38, 0))
    wheels = []
    for s in S:
        r.box(H, (0, s * .27, .01), (.76, .15, .24), dark, bevel=.1)
        for i in range(4):
            w = r.bone(f'wheel{s}{i}', H, (-.255 + .17 * i, s * .35, -.02))
            r.cone(w, (0, -.02, 0), (0, .02, 0), .078, .078, STEEL)
            for q in range(3):
                r.box(w, (0, s * .024, 0), (.034, .014, .14), '#ffe9b0', (0, 60 * q, 0), outline=False, bevel=0)
            wheels.append(w)
        for i in range(9):
            t = r.bone(f'link{s}{i}', H, (0, s * .27, .135))
            r.bind(t, O, (.045, .16, .03), '#2f394c', outline=False, bevel=0)
        wing = r.bone(f'wing{s}', H, (.16, s * .23, .2))
        for i in range(5):
            r.shroud(wing, [(.1, -.01), (.05, .1), (-.12, .11), (-.42 + .05 * i, .04), (-.44 + .05 * i, -.02), (-.1, -.05)], .032, (WHITE, '#dfe9f7')[i % 2],
                    (.0 - .015 * i, s * .024 * (5 - i), -.06 + .03 * i), (90, 0, 0))
        for x in (-.28, -.1, .08, .26):
            r.ball(H, (x, s * .2, .19), .02, GOLD, outline=False)
    r.fluted(H, [(.2, .18), (.21, .24), (.17, .28)], dark, (-.04, 0, 0))
    necks = []
    for i, (x, y, yaw, L) in enumerate(((.02, 0, 0, 1.55), (-.14, -.13, -30, 1.25), (-.14, .13, 30, 1.25))):
        b = r.bone(f'neck{i}', B, (x, y, .24), (0, 0, yaw))
        r.path(b, [O, (-.1 * L, 0, .12 * L), (-.07 * L, 0, .27 * L), (.06 * L, 0, .38 * L), (.07 * L, 0, .5 * L)], .062, .048, WHITE)
        h = r.bone(f'swan{i}', b, (.11 * L, 0, .53 * L))
        r.plume(h, (.02, 0, 0), (.115, .088, .088), WHITE)
        r.cone(h, (.09, 0, -.01), (.28, 0, -.045), .068, .034, ORANGE)
        r.ball(h, (.115, 0, .035), .036, INK, outline=False)
        r.ball(h, (.25, 0, -.045), .024, INK, outline=False)
        for s in S:
            r.ball(h, (.075, s * .058, .028), .024, INK, outline=False)
        f = r.bone(f'blast{i}', h, (.27, 0, -.05))
        r.ball(f, (.05, 0, 0), (.09, .055, .055), FLAME, glow=1.6, outline=False)
        r.ball(f, (.13, 0, 0), (.05, .03, .03), ORANGE, glow=1.4, outline=False)
        necks.append((b, h, f))

    beats = (.625, .375, .5)

    def lunge(p, at):
        """One neck's blow: drawn back an eighth of a loop before it lands, at rest a quarter of a loop away from it."""
        for (u, x), (v, y) in zip(CURVE, CURVE[1:]):
            if u <= p - at <= v:
                return x + (y - x) * (p - at - u) / (v - u)
        return 0

    def pose(p, attack):
        # Every shot kicks the tank back a little.
        kick = max(0, *(lunge(p, at) for at in beats)) if attack else 0
        r.pose(B, (4 * sin(p) * (1 - kick), 4 * cos(2 * p) * (1 - kick) - 5 * kick, 0), (-.1 * kick, 0, .03 * abs(sin(2 * p))))
        r.pose(H, scale=1.18)
        for w in wheels:
            wheel(r, w, p)
        for s in S:
            for i in range(9):
                r.pose(f'link{s}{i}', loc=(.32 - .08 * ((i + 2 * p) % 9), 0, 0))
            r.pose(f'wing{s}', (s * (12 + 12 * sin(2 * p)), 0, 0))
        for i, (b, h, f) in enumerate(necks):
            k = lunge(p, beats[i]) if attack else 0
            hit, back, calm = max(0, k), max(0, -k), 0 if attack else 1
            r.pose(b, (0, 13 * sin(p, i / 3) * calm + 42 * hit - 24 * back, 14 * cos(p, i / 3) * calm))
            r.pose(h, (0, -9 * sin(p, i / 3) * calm - 22 * hit + 14 * back, 0))
            r.pose(f, scale=max(.01, 1.7 * hit - .3))
    return r, r.animate(pose, 1.46, 12)


@enemy
def former_contractor():
    r = model(.16, .27, .25)
    coat, dark, skin = '#8fdcbf', '#4f9c88', '#d6ffe9'
    r.pleats(B, [(.05, -.08), (.13, .06), (.2, .2), (.22, .34), (.17, .52), (.2, .64), (.09, .73)], coat)
    tails = []
    for i in range(7):
        a = i / 7
        b = r.bone(f'rag{i}', B, (.17 * cos(a), .17 * sin(a), .24))
        r.shroud(b, [(-.085, .05), (.085, .05), (.07, -.16), (.02, -.26 - .05 * (i % 2)), (-.05, -.17)], .03, (coat, dark)[i % 2], rot=(94, 0, 90 + 360 * a))
        tails.append((b, a))
    r.limb(B, (.17, 0, .66), (.2, 0, .3), .012, .012, dark, outline=False)
    for s in S:
        r.shroud(B, [(0, 0), (.08, .02), (.05, -.17)][::s], .03, dark, (.13, s * .05, .68), (90, 0, 90 if s > 0 else -90))
    page = r.bone('page', B, (.215, .02, .47))
    r.box(page, (.0, 0, 0), (.02, .24, .25), WHITE)
    r.box(page, (.006, 0, .1), (.022, .24, .055), RED, outline=False)
    fifteen(r, page, (.018, 0, -.025), .13, INK, .11)
    h = r.bone('head', B, (.04, 0, .82))
    r.rag(h, O, (.135, .13, .15), skin)
    r.ball(h, (.13, 0, -.02), (.05, .03, .04), skin, outline=False)
    for s in S:
        r.ball(h, (.115, s * .057, .025), (.034, .048, .042), WHITE, outline=False)
        r.ball(h, (.143, s * .057, .01), .024, INK, outline=False)
        r.ball(h, (.12, s * .057, .048), (.034, .048, .024), '#a8e6cc', outline=False)
        r.path(h, [(.115, s * .02, -.02), (.12, s * .06, -.035), (.1, s * .095, -.015)], .01, .01, dark, outline=False)
        r.limb(h, (.12, 0, -.065), (.09, s * .08, -.08), .024, .012, '#5d7a78', outline=False)
    r.crag(h, (-.02, 0, .11), (.155, .155, .12), GOLD)
    r.fluted(h, [(.175, .1), (.175, .12), (.15, .13)], GOLD, (.02, 0, 0), (0, -10, 0))
    r.box(h, (-.02, 0, .22), (.25, .05, .04), '#ffe48a')
    a, l = r.bone('wrench', B, (.0, -.2, .6)), r.bone('contract', B, (.02, .2, .6))
    r.limb(a, O, (.12, -.06, -.17), .062, .055, coat)
    r.ball(a, (.15, -.06, -.19), .055, skin)
    r.limb(a, (.15, -.06, -.33), (.15, -.06, .1), .035, .035, STEEL)
    r.plate(a, [(-.05, -.05), (.05, -.05), (.12, .05), (.12, .17), (.06, .19), (.04, .08), (-.04, .08), (-.05, .13), (-.11, .1), (-.12, .03)], .06, STEEL, (.15, -.06, .14), (90, 0, 0))
    r.limb(l, O, (.12, .05, -.15), .062, .055, coat)
    r.ball(l, (.15, .04, -.16), .05, skin)
    r.cone(l, (.13, -.1, -.13), (.2, .2, -.13), .045, .045, PAPER)
    r.plate(l, [(-.04, .0), (.04, .0), (.05, -.2), (-.05, -.22)], .015, PAPER, (.17, .06, -.14), (90, 0, 78))
    r.ball(l, (.2, .06, -.3), .03, RED, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (4 * sin(p), 8 + 4 * cos(p) + 9 * k, 5 * cos(p)), (.06 * k, 0, .045 * sin(p)))
        for b, u in tails:
            w = 14 * sin(p, -u) + 8
            r.pose(b, (w * sin(u), -w * cos(u) - 10 * cos(u) ** 2, 0))
        r.pose(page, (7 * sin(p, -.1), 5 * sin(2 * p), 0))
        r.pose(h, (5 * sin(p), -16 + 4 * sin(2 * p), 9 * cos(p)), (.02, 0, .02), 1.14)
        r.pose(a, (0, 10 * sin(p) + (-45 + 80 * k if attack else 0), 0))
        r.pose(l, (0, -8 * sin(p), 0))
    return r, r.animate(pose, 1.09, -12)


@enemy
def stair_centipede():
    r = model(.2, .52, .28)
    stone, light = '#9a93b3', '#d6d0ea'
    segs, legs = [], []
    n = 6
    for i in range(n):
        b = r.bone(f'step{i}', B, (.36 - .15 * i, 0, 0))
        top = .1 + .062 * i
        r.bind(b, (0, 0, top / 2 - .05), (.15, .48, top + .1), stone, bevel=.012)
        r.boards(b, (.01, 0, top), (.17, .53, .045), light, bevel=.012)
        r.box(b, (.01, 0, top + .027), (.175, .3, .02), RED, outline=False, bevel=0)
        r.box(b, (.082, 0, top - .05), (.025, .3, .13), RED, outline=False, bevel=0)
        for s in S:
            r.box(b, (.012, s * .13, top + .037), (.178, .024, .014), GOLD, outline=False, bevel=0)
            for q in S:
                f = r.bone(f'foot{i}{s}{q}', b, (.036 * q, s * .22, -.05))
                r.path(f, [O, (0, s * .09, .02), (.01, s * .13, -.14)], .034, .02, '#d99a50')
                legs.append((f, i, s, q))
        segs.append(b)
    h = r.bone('head', segs[0], (.1, 0, .0))
    r.bind(h, (.04, 0, .06), (.12, .46, .3), stone, bevel=.03)
    r.box(h, (.04, 0, .22), (.16, .5, .05), light, bevel=.012)
    r.box(h, (.045, 0, .25), (.16, .24, .02), RED, outline=False, bevel=0)
    eyes(r, h, .1, .125, .12, .07, '#ffe9a8')
    r.ball(h, (.1, 0, -.015), (.02, .14, .045), INK, outline=False)
    for i in range(5):
        r.box(h, (.112, .052 * (i - 2), .01), (.02, .04, .04), WHITE, outline=False, bevel=0)
    feelers = pair(r, 'banister', .05, .2, .24, h)
    for s, f in zip(S, feelers):
        r.fluted(f, [(.035, 0), (.05, .03), (.028, .07), (.045, .12), (.03, .16)], '#c98a4a')
        r.ball(f, (0, 0, .2), .05, GOLD)
        r.path(f, [(0, 0, .19), (.12, s * .04, .31), (.24, s * .1, .27), (.3, s * .13, .17)], .026, .018, '#c98a4a')
        r.ball(f, (.3, s * .13, .16), .035, GOLD)
    for s in S:
        t = segs[-1]
        r.lathe(t, [(.04, .41), (.05, .46), (.032, .51), (.045, .57)], '#d99a50', (-.03, s * .21, 0))
        r.ball(t, (-.03, s * .21, .61), .052, GOLD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        for i, b in enumerate(segs):
            # The front half rises like a cobra, every step a little less than the one before it.
            rear = (1, .66, .33, .08, 0, 0)[i]
            up, back = .055 * max(0, sin(p, i * .17)) * (1 - rear * abs(k)), max(0, -k)
            r.pose(b, (0, -4 * cos(p, i * .19) - 26 * rear * back + 5 * rear * max(0, k), 0),
                   (-.1 * rear * back + .05 * max(0, k), .03 * sin(p, i * .15), up + .34 * rear * back + .015 * rear * max(0, k)))
        for f, i, s, q in legs:
            a = s * q
            r.pose(f, (s * 16 * max(0, a * cos(p, i * .23)), 30 * a * sin(p, i * .23), 0))
        r.pose(h, (0, 5 * sin(2 * p) + 18 * k, 7 * sin(p)))
        for s, f in zip(S, feelers):
            r.pose(f, (s * 9 * sin(p), 9 * cos(2 * p), s * 9 * cos(p)))
    return r, r.animate(pose, 1.35, 17)


@enemy
def mirror_minotaur():
    r = model(.46, .38, .38)
    k6 = dict(smooth=False, n=6)
    body, lit, edge = '#5b46a0', '#a98fff', '#e9f1ff'
    feet = pair(r, 'hoof', 0, .17, .06, 'root')
    for f in feet:
        r.lathe(f, [(.085, -.06), (.1, .0), (.07, .03)], edge, **k6)
        r.lathe(f, [(.06, .02), (.085, .16), (.12, .36)], body, **k6)
    r.fluted(B, [(.16, -.08), (.19, .02), (.33, .28), (.3, .42), (.13, .5)], body, **k6)
    for i, a in enumerate((-.06, .06)):
        r.shroud(B, [(-.1, -.09), (.1, -.09), (.12, .08), (-.08, .1)], .03, (lit, '#8fd6ff')[i], (.27, .115 * (-1 if a < 0 else 1), .28), (90, 0, 90 + a * 220))
    r.lathe(B, [(.2, -.03), (.205, .03)], edge, **k6)
    for s in S:
        r.shroud(B, [(-.1, -.1), (.08, -.13), (.1, .1)], .03, (lit, '#ff9ad8')[s > 0], (-.17, s * .19, .28), (90, 0, 145 * s))
        r.ball(B, (0, s * .33, .4), (.14, .13, .13), lit, smooth=False)
        r.cone(B, (0, s * .36, .47), (-.02, s * .45, .66), .06, .004, edge, seg=5, smooth=False)
    arms = pair(r, 'arm', .0, .36, .38)
    for s, a in zip(S, arms):
        r.cone(a, O, (.05, s * .09, -.22), .1, .075, body, seg=6, smooth=False)
        r.cone(a, (.05, s * .09, -.2), (.16, s * .05, -.4), .085, .1, lit, seg=6, smooth=False)
        r.ball(a, (.18, s * .045, -.44), (.105, .095, .09), edge, smooth=False)
    h = r.bone('head', B, (.17, 0, .54))
    r.fluted(h, [(.1, -.08), (.16, .0), (.13, .12), (.05, .16)], body, **k6)
    r.cone(h, (.05, 0, .02), (.27, 0, -.06), .13, .095, lit, seg=6, smooth=False)
    for s in S:
        r.ball(h, (.13, s * .1, .075), (.04, .04, .032), '#ff3fd0', glow=2, outline=False)
        r.limb(h, (.17, s * .04, .1), (.07, s * .15, .15), .022, .02, edge, outline=False)
        r.ball(h, (.285, s * .045, -.045), (.02, .022, .02), INK, outline=False)
        r.cone(h, (-.02, s * .14, .05), (-.04, s * .27, .0), .05, .01, body, seg=5, smooth=False)
        pts = [(.0, s * .1, .12), (.02, s * .28, .17), (.13, s * .4, .29), (.29, s * .39, .43)]
        for q in range(3):
            r.cone(h, pts[q], pts[q + 1], .085 - .026 * q, .06 - .027 * q, ('#b9f1ff', '#d9f8ff', '#ffffff')[q], seg=5, smooth=False, glow=.75)
    ring = r.bone('ring', h, (.29, 0, -.1))
    r.ring(ring, (0, 0, -.05), .06, .02, GOLD, (0, 90, 0))
    r.ball(ring, (.01, 0, -.12), .042, GOLD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, 0, .11, .06, 7)
        r.pose(B, (7 * cos(p), 8 + 22 * max(0, -k) - 10 * max(0, k), 5 * sin(p)), (.12 * k, 0, .03 * abs(cos(p)) - .06 * max(0, -k)))
        r.pose(h, (0, 6 * sin(2 * p) + 30 * max(0, -k) - 42 * max(0, k), 0), (.05 * k, 0, .05 * max(0, k)))
        r.pose(ring, (16 * sin(p, -.15), 12 * cos(2 * p) - 26 * k, 0))
        for s, a in zip(S, arms):
            r.pose(a, (s * 8, 24 * s * sin(p) + 30 * abs(k), 0))
    return r, r.animate(pose, 1.56, -11)


@enemy
def drawer_crab():
    r = model(.23, .42, .42)
    shell, claw = '#ff7048', '#cfdcf0'
    step = scuttle(r, B, 3, .22, .5, .17, shell, .042)
    r.shell(B, (.06, 0, .0), (.29, .3, .13), shell)
    r.casing(B, (.14, 0, -.03), (.23, .24, .08), '#ffd0a8')
    c = r.bone('cabinet', B, (-.06, 0, .1))
    r.bind(c, (0, 0, .3), (.4, .46, .62), '#8b99b5', bevel=.025)
    r.box(c, (0, 0, .62), (.43, .49, .04), '#b7c4dc')
    for s in S:
        r.box(c, (0, s * .235, .3), (.3, .012, .5), '#7383a1', outline=False, bevel=0)
    drawers = []
    for i in range(3):
        d = r.bone(f'drawer{i}', c, (.2, 0, .12 + .19 * i))
        r.bind(d, (-.12, 0, -.01), (.28, .37, .14), '#66748f', outline=False, bevel=0)
        r.box(d, (.02, 0, 0), (.04, .42, .17), '#b7c4dc', bevel=.012)
        r.box(d, (.045, 0, -.035), (.03, .15, .03), GOLD)
        r.box(d, (.043, 0, .035), (.012, .13, .05), WHITE, outline=False, bevel=0)
        for q in range(4):
            r.box(d, (-.03 - .06 * q, .02 * ((q * 3) % 3 - 1), .085 + .012 * (q % 2)), (.016, .3, .11), (WHITE, PAPER, '#ffb84a', WHITE)[q], (0, 9, 0), outline=q == 0, bevel=0)
        drawers.append(d)
    stalks = pair(r, 'stalk', .25, .1, .07)
    for s, b in zip(S, stalks):
        r.limb(b, O, (.05, s * .03, .12), .028, .024, shell)
        r.ball(b, (.06, s * .035, .16), .071, shell)
        r.ball(b, (.103, s*.047, .165), (.038, .054, .047), INK)
        r.ball(b, (.137, s*.052, .164), (.009, .029, .016), '#ffad37', glow=1.6)
        r.limb(b, (.126, s*.008,.181), (.114, s*.096,.213), .014, .022, shell)
    claws = pair(r, 'claw', .2, .25, .02)
    for s, b in zip(S, claws):
        r.limb(b, O, (.15, s * .11, .03), .05, .045, shell)
        # A paper-clip, bent for the job.
        r.path(b, [(.15, s * .11, .03), (.2, s * .2, .1), (.38, s * .18, .13), (.42, s * .09, .11), (.36, s * .04, .08), (.22, s * .06, .06), (.24, s * .13, .08), (.35, s * .12, .1)], .026, .024, claw)
    flying = [r.bone(f'page{i}', c, (.25, .1 * (i - 1), .55)) for i in range(3)]
    for b in flying:
        r.plate(b, [(-.075, -.06), (.075, -.06), (.075, .06), (-.075, .06)], .014, WHITE)
        r.box(b, (0, 0, .009), (.1, .07, .006), '#9aa7c2', outline=False, bevel=0)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p)
        r.pose(B, (5 * cos(p), -7 * max(0, -k) + 6 * max(0, k), 0), (.03 * k, 0, .025 * abs(sin(2 * p))))
        r.pose(c, (-6 * cos(p, -.1), 4 * sin(2 * p), 0))
        for i, d in enumerate(drawers):
            o = .1 * max(0, sin(p, i / 3)) + .015
            if attack:
                o = .3 * max(0, k) if i == 1 else .03 + .06 * abs(k)
            r.pose(d, loc=(o, 0, 0))
        for s, b, e in zip(S, claws, stalks):
            r.pose(b, (0, 9 * sin(2 * p), s * (12 * sin(p) - 22 * k)))
            r.pose(e, (s * 8 * sin(p), 9 * cos(2 * p), 0))
        for i, b in enumerate(flying):
            q = (p + i / 3) % 1
            r.pose(b, (130 * q, 50 * sin(q), 180 * q), (.12 - .4 * q, .12 * sin(q) + .1 * (i - 1), .12 + .27 * sin(q / 2)), max(.02, min(1, 5 * q, 5 * (1 - q))))
    return r, r.animate(pose, 1.2, -14)


@enemy
def riddle_sphinx():
    r = model(.42, .44, .3)
    fur, trim = '#54477e', '#7f6db5'
    trot = quadruped(r, B, .22, .15, .42, .078, fur, GOLD)
    r.fur(B, (-.05, 0, .02), (.36, .2, .19), fur)
    r.mane(B, (.18, 0, .08), (.2, .21, .22), trim)
    r.ring(B, (.2, 0, .16), .175, .034, GOLD, (0, 18, 0))
    wings = pair(r, 'wing', .02, .15, .16)
    for s, w in zip(S, wings):
        for i in range(5):
            r.fin(w, [(.08, -.02), (.05, .1), (-.1, .13), (-.44 + .055 * i, .16 + .05 * i), (-.4 + .05 * i, .06 + .04 * i), (-.12, -.05)], .03, (GOLD, '#ffe08a')[i % 2],
                    (.0, s * (.055 - .008 * i), .02 + .035 * i), (90 - s * 12, 0, 0))
    h = r.bone('head', B, (.26, 0, .32))
    r.fluted(h, [(.17, -.22), (.21, -.12), (.2, .04), (.13, .17), (.02, .2)], NAVY, (-.05, 0, 0))
    for i in range(4):
        r.ring(h, (-.05, 0, -.17 + .085 * i), (.198, .216, .21, .185)[i], .02, GOLD, outline=False)
    r.sweep(h, [(.109,0,z) for z in (-.159,-.128,-.066,.015,.077,.145,.164)],
            [(.044,.046),(.084,.072),(.089,.107),(.098,.134),(.093,.137),(.064,.094),(.024,.068)],
            '#e0a35a', across=(1,0,0), metal=.6, n=18)
    for s in S:
        r.path(h, [(.195, s * .025, .035), (.2, s * .06, .05), (.175, s * .1, .035)], .013, .013, INK, outline=False)
        r.limb(h, (.195, s * .025, .075), (.17, s * .11, .08), .012, .01, INK, outline=False)
        r.rag(h, (.0, s * .17, -.1), (.07, .045, .14), NAVY)
        r.ring(h, (.0, s * .172, -.16), .07, .016, GOLD, outline=False)
    r.limb(h, (.205, 0, .05), (.225, 0, -.02), .015, .022, '#c98540', outline=False)
    r.path(h, [(.19, -.045, -.075), (.205, 0, -.085), (.19, .045, -.07)], .013, .013, '#8a3f2a', outline=False)
    q = r.bone('mark', h, (.0, 0, .26))
    r.path(q, [(0, -.1, .19), (0, -.07, .28), (0, .03, .32), (0, .11, .25), (0, .08, .15), (0, .0, .1), (0, 0, .04)], .036, .034, FLAME, glow=1.15)
    r.ball(q, (0, 0, -.045), .042, FLAME, glow=1.15)
    t = r.bone('tail', B, (-.38, 0, .06))
    r.path(t, [O, (-.12, 0, .02), (-.18, 0, .16), (-.12, 0, .27)], .03, .02, fur)
    r.ball(t, (-.11, 0, .3), (.045, .045, .06), GOLD)
    runes = [r.bone(f'rune{i}', B, (0, 0, .2)) for i in range(5)]
    shapes = ([(-.04, .05), (.04, .05), (0, -.05)], [(-.045, 0), (0, .055), (.045, 0), (0, -.055)], [(-.045, .045), (.045, .045), (.045, -.045), (-.045, -.045)])
    for i, b in enumerate(runes):
        r.plate(b, shapes[i % 3], .025, FLAME, rot=(90, 0, 90), glow=1.5)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 22)
        r.pose(B, (0, 2 * sin(2 * p) - 13 * max(0, -k) + 13 * max(0, k), 0), (.05 * k, 0, .022 * abs(cos(p))))
        if attack:
            up, hit = max(0, -k), max(0, k)
            r.pose('leg1_-1', (-34 * up + 26 * hit, -84 * up - 40 * hit + 22 * sin(p) * (1 - abs(k)), -22 * up + 44 * hit),
                   (.03 * up + .15 * hit, -.05 * up + .06 * hit, .13 * up + .05 * hit), 1 + .25 * abs(k))
        for s, w in zip(S, wings):
            r.pose(w, (-s * (4 + 5 * sin(p) + 26 * abs(k)), 0, 0))
        r.pose(h, (0, 3 * sin(2 * p), 9 * sin(p)))
        r.pose(q, (0, 0, 28 * sin(p)), (0, 0, .02 * sin(2 * p)))
        r.pose(t, (22 * sin(p), 0, 0))
        for i, b in enumerate(runes):
            a = (p + i) / 5
            r.pose(b, (0, 0, 360 * a), (.52 * cos(a) - .02, .46 * sin(a), .06 * sin(p, i * .4)))
    return r, r.animate(pose, 1.08, -22)


@enemy
def thunder_stag():
    r = model(.47, .38, .28)
    coat, deep, eel = '#3d6fe0', '#27459c', '#e4f03a'
    trot = quadruped(r, B, .22, .15, .47, .068, coat, '#7ff4ff')
    r.fur(B, (-.04, 0, .03), (.36, .21, .21), coat)
    r.ball(B, (.17, 0, .08), (.2, .2, .24), coat)
    for i in range(6):
        r.cone(B, (.12 - .09 * i, .04 * (-1) ** i, .19), (.04 - .1 * i, .08 * (-1) ** i, .39 - .015 * i), .065, .004, deep)
    n = r.bone('neck', B, (.24, 0, .1))
    r.limb(n, O, (.1, 0, .22), .155, .11, coat)
    for i in range(4):
        r.cone(n, (.08 - .03 * i, .05 * (-1) ** i, .02), (.2 - .05 * i, .12 * (-1) ** i, -.15), .07, .004, '#dbe8ff')
    h = r.bone('head', n, (.12, 0, .27))
    r.mane(h, (.02, 0, .0), (.145, .12, .12), coat)
    r.horn(h, (.05, 0, -.01), (.24, 0, -.07), .1, .066, '#dbe8ff')
    r.ball(h, (.26, 0, -.06), (.04, .055, .04), INK)
    eyes(r, h, .105, .09, .045, .05, '#fffbe0')
    for s in S:
        r.ball(h, (-.04, s * .13, .05), (.03, .085, .04), coat, (s * 20, 0, 0))
    eels = []
    for s in S:
        for i, pts in enumerate(([O, (-.05, s * .1, .13), (.03, s * .2, .24), (.0, s * .27, .36), (.1, s * .3, .44)], [O, (.09, s * .07, .1), (.12, s * .17, .16), (.23, s * .2, .2)],
                                 [O, (-.12, s * .06, .12), (-.16, s * .16, .17), (-.27, s * .17, .27)])):
            b = r.bone(f'eel{s}{i}', h, (.0, s * .05, .07))
            r.path(b, pts, .056, .042, (eel, '#ffd23f', '#c6e832')[i])
            e = pts[-1]
            d = 1 if i != 2 else -1
            r.ball(b, (e[0] + .02 * d, e[1], e[2] + .01), (.08, .062, .058), (eel, '#ffd23f', '#c6e832')[i])
            for q in S:
                r.ball(b, (e[0] + .06 * d, e[1] + q * .045, e[2] + .045), .025, INK, outline=False)
            eels.append((b, i, s))
    sparks = [r.bone(f'spark{i}', h, l) for i, l in enumerate(((.12, -.33, .4), (.05, .12, .42), (.18, .24, .3), (-.2, -.1, .38)))]
    for i, b in enumerate(sparks):
        bolt(r, b, O, .1, '#fffb8a', (90, 0, 45))
    t = r.bone('tail', B, (-.34, 0, .08))
    r.cone(t, O, (-.1, 0, .12), .055, .01, '#dbe8ff')

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 32)
        r.pose(B, (0, 4 * sin(2 * p) - 10 * max(0, -k) + 9 * max(0, k), 0), (-.13 - .05 * max(0, k), 0, .04 * abs(cos(p))))
        r.pose(n, (0, 7 * sin(2 * p, -.1) + 24 * max(0, k) - 16 * max(0, -k), 0))
        r.pose(h, (0, 8 * max(0, k), 6 * sin(p)))
        for j, (b, i, s) in enumerate(eels):
            r.pose(b, (12 * sin(p, j * .23), 15 * sin(p, j * .31) + 26 * max(0, k) - 18 * max(0, -k), 15 * cos(p, j * .27)), scale=1 + .1 * max(0, k))
        for i, b in enumerate(sparks):
            on = sin(2 * p, i * .29) > .2 or k > .4
            r.pose(b, (0, 0, 40 * i), scale=(1 + .5 * max(0, k)) if on else .01)
        r.pose(t, (0, 0, 20 * sin(2 * p)))
    return r, r.animate(pose, 1.34, 8)


@enemy
def hungry_wardrobe():
    r = model(.13, .32, .36)
    oak, dark = '#b5713f', '#7a4526'
    feet = []
    for x in S:
        for s in S:
            f = r.bone(f'foot{x}{s}', 'root', (.14 * x, .21 * s, .04))
            r.paw(f, (0, 0, .05), (.075, .075, .085), GOLD)
            for q in (-1, 0, 1):
                r.limb(f, (.04, .035 * q, .0), (.12, .055 * q, -.02), .03, .018, GOLD)
            feet.append((f, x * s))
    r.bind(B, (-.03, 0, .42), (.36, .64, .84), oak, bevel=.02)
    r.boards(B, (.155, 0, .42), (.02, .54, .74), '#2a1226', outline=False, bevel=0)
    r.box(B, (0, 0, .0), (.42, .7, .07), dark)
    r.box(B, (0, 0, .85), (.43, .72, .07), dark)
    r.shroud(B, [(-.33, 0), (.33, 0), (.24, .1), (.1, .13), (0, .23), (-.1, .13), (-.24, .1)], .1, oak, (.1, 0, .88), (90, 0, 90))
    r.ball(B, (.17, 0, .97), (.03, .05, .05), GOLD, outline=False)
    eyes(r, B, .17, .17, .93, .072, FLAME)
    for s in S:
        r.limb(B, (.19, s * .09, .99), (.17, s * .26, 1.04), .024, .02, dark)
    tongue = r.bone('scarf', B, (.17, 0, .16))
    r.tendril(tongue, [(-.02, 0, 0), (.13, .02, .02), (.2, .0, -.1), (.28, -.04, -.17)], .07, .055, RED)
    for i in range(3):
        r.ring(tongue, (.05 + .06 * i, .01, .01 - .03 * i), .066, .016, WHITE, (0, 90 + 14 * i, 0), outline=False)
    for i, (y, c) in enumerate(((-.17, '#8a5fc0'), (0, '#e8dcc0'), (.17, '#3f9a8a'))):
        r.crag(B, (.15, y, .48), (.07, .085, .23), c, outline=False)
        r.ball(B, (.17, y, .69), (.055, .07, .04), WHITE, outline=False)
    doors = []
    for s in S:
        d = r.bone(f'door{s}', B, (.16, s * .31, .42))
        r.bind(d, (.02, -s * .15, 0), (.045, .3, .76), oak, bevel=.012)
        for z in (-.19, .19):
            r.box(d, (.048, -s * .15, z), (.02, .19, .27), '#d99a5c', bevel=.01)
        r.ball(d, (.07, -s * .265, .0), .034, GOLD)
        # Hangers for teeth.
        for i in range(5):
            z = -.3 + .15 * i
            r.shroud(d, [(0, -.055), (-s * .13, 0), (0, .055)][::s], .022, WHITE, (-.005, -s * .3, z), (90, 0, 90), outline=True)
        doors.append(d)
    arms = pair(r, 'sleeve', .16, .13, .55)
    for s, a, c in zip(S, arms, ('#8a5fc0', '#3f9a8a')):
        r.path(a, [O, (.13, s * .05, .02), (.25, s * .13, -.06)], .06, .07, c)
        r.ball(a, (.27, s * .14, -.08), (.075, .08, .07), WHITE)
        for q in range(3):
            r.limb(a, (.29, s * .14 + .03 * (q - 1), -.09), (.36, s * .14 + .05 * (q - 1), -.14), .018, .012, '#2a1226', outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        for f, s in feet:
            r.pose(f, loc=(.07 * s * sin(p), 0, .06 * max(0, s * cos(p))))
        r.pose(B, (6 * sin(p), 3 * cos(2 * p) - 8 * max(0, -k) + 13 * max(0, k), 5 * cos(p)), (.07 * k, 0, .025 * abs(sin(p))))
        gape = 48 + 14 * sin(2 * p)
        if attack:
            gape = 48 + 62 * max(0, -k) - 44 * max(0, k)
        for s, d in zip(S, doors):
            r.pose(d, (0, 0, s * gape))
        r.pose(tongue, (0, 8 * sin(2 * p), 20 * sin(p)), scale=1 - .3 * max(0, k))
        for s, a in zip(S, arms):
            r.pose(a, (0, 15 * sin(p, .25 * s) - 24 * max(0, -k), s * (10 * cos(p) + 14 * max(0, -k) - 30 * max(0, k))), (-.05 * max(0, k), 0, 0))
    return r, r.animate(pose, 1.45, -15)


@enemy
def lantern_brain():
    r = model(.62, .22, .22)
    iron, h6 = '#5d5478', dict(n=6, smooth=False)
    r.fluted(B, [(.06, -.38), (.1, -.33), (.24, -.29), (.27, -.25), (.27, -.21)], iron, **h6)
    r.ball(B, (0, 0, -.4), .05, GOLD)
    r.fluted(B, [(.3, .25), (.3, .28), (.17, .35), (.08, .41), (.05, .5)], iron, **h6)
    r.ring(B, (0, 0, -.22), .27, .024, GOLD, n=6)
    r.ring(B, (0, 0, .26), .3, .026, GOLD, n=6)
    for i in range(6):
        c, s = cos(i / 6), sin(i / 6)
        r.limb(B, (.265 * c, .265 * s, -.22), (.295 * c, .295 * s, .26), .016, .016, GOLD)
        r.ball(B, (.31 * c, .31 * s, .3), .036, GOLD)
    for i in (1, 4):
        a = i / 6 + 1 / 12
        r.limb(B, (.235 * cos(a), .235 * sin(a) - .05, .14), (.235 * cos(a), .235 * sin(a) + .03, .2), .012, .012, WHITE, outline=False)
    m = r.bone('brain', B, (0, 0, .03))
    pk, fold = '#ffa3c4', '#e0487f'
    for s in S:
        r.ball(m, (0, s * .075, .02), (.19, .115, .16), pk)
        for i in range(5):
            u = -.12 + .06 * i
            r.path(m, [(u, s * .06, .165 - 2.5 * u * u), (u + .03, s * .125, .13 - 2.2 * u * u), (u - .01, s * .17, .06), (u + .02, s * .185, -.01)], .022, .018, fold, outline=False)
        r.ball(m, (.155, s * .075, -.02), .058, WHITE, outline=False)
        r.ball(m, (.2, s * .08, -.015), .032, INK, outline=False)
        r.limb(m, (.18, s * .04, .06), (.16, s * .13, .045), .018, .015, fold, outline=False)
    r.ball(m, (-.1, 0, -.1), (.09, .1, .07), fold)
    r.path(m, [(0, 0, -.1), (.02, 0, -.17), (-.01, .01, -.24)], .045, .025, fold)
    zaps = []
    for i in range(6):
        b = r.bone(f'zap{i}', B, (.22 * cos(i / 6 + 1 / 12), .22 * sin(i / 6 + 1 / 12), .06 * (-1) ** i), (0, 0, 60 * i + 30))
        r.path(b, [(-.06, 0, 0), (-.01, .02, .05), (.01, -.02, .02), (.07, .01, .08)], .014, .01, '#7fe8ff', glow=2, outline=False)
        zaps.append(b)
    chain = [r.bone('chain0', B, (0, 0, .5))]
    for i in range(1, 5):
        chain.append(r.bone(f'chain{i}', chain[-1], (-.075, 0, .02)))
    for i, b in enumerate(chain):
        r.ring(b, (-.035, 0, .01), .036, .014, (GOLD, STEEL)[i % 2], (90 * (i % 2), 0, 0), n=10)

    def pose(p, attack):
        bob(r, B, p, .05, .04)
        r.pose(m, (6 * sin(p, -.1), 5 * cos(p, -.1), 12 * sin(p)), (0, 0, .018 * sin(2 * p)), tuple(1.17 * (1 + f * .03 * sin(2 * p)) for f in (1, 1, -1)))
        for i, b in enumerate(zaps):
            r.pose(b, (0, 0, 0), scale=1 if sin(3 * p, i * .37) > 0 else .01)
        for i, b in enumerate(chain):
            r.pose(b, (0, 12 * sin(p, -.12 * i) - 6, 20 * cos(p, -.12 * i)))
    return r, r.animate(pose, .88, 3)


@enemy
def iron_tax():
    r = model(.2, .36, .4)
    iron, lit = '#667497', '#93a3c9'
    feet = pair(r, 'boot', 0, .17, .06, 'root')
    for f in feet:
        r.cone(f, (0, 0, -.02), (0, 0, .16), .09, .1, iron)
        r.box(f, (.05, 0, -.02), (.27, .19, .09), '#4a4166', bevel=.03)
    r.bind(B, (-.03, 0, .27), (.46, .62, .56), iron, bevel=.045)
    for s in S:
        for z in (.03, .51):
            for x in S:
                r.ball(B, (-.03 + .22 * x, s * .3, z), .045, GOLD, outline=False)
        r.box(B, (-.265, s * .27, .27), (.03, .06, .52), GOLD, bevel=.01)
    r.box(B, (-.265, 0, .27), (.02, .3, .2), RED, outline=False, bevel=.01)
    fifteen(r, B, (-.285, 0, .27), .15, GOLD, .2, -1)
    r.box(B, (.2, 0, .27), (.02, .5, .45), '#ffdf7a', outline=False, bevel=0)
    for z in range(3):
        for y in range(3):
            r.box(B, (.215, .15 * (y - 1), .13 + .13 * z), (.06, .125, .085), GOLD, bevel=.018)
    d = r.bone('door', B, (.22, .28, .27))
    r.bind(d, (.03, -.27, 0), (.08, .54, .5), lit, bevel=.035)
    r.box(d, (.05, -.27, 0), (.07, .46, .42), '#93a2c8', bevel=.03)
    dial = r.bone('dial', d, (.1, -.27, -.05))
    r.fluted(dial, [(.13, -.02), (.13, .015), (.1, .03)], '#e9eefb', rot=(0, 90, 0))
    r.ring(dial, (.02, 0, 0), .125, .022, GOLD, (0, 90, 0))
    for i in range(3):
        a = i / 6
        r.limb(dial, (.045, .1 * cos(a), .1 * sin(a)), (.045, -.1 * cos(a), -.1 * sin(a)), .02, .02, iron)
    r.ball(dial, (.06, 0, 0), .042, RED)
    for s in S:
        r.ball(d, (.1, -.27 + s * .12, .14), (.035, .062, .055), WHITE, outline=False)
        r.ball(d, (.13, -.27 + s * .11, .135), .03, INK, outline=False)
        r.limb(d, (.11, -.27 + s * .04, .17), (.1, -.27 + s * .2, .225), .024, .02, INK, outline=False)
        r.ball(d, (.0, -.0, .16 * s), (.05, .04, .06), GOLD)
    hat = r.bone('hat', B, (-.03, 0, .56))
    r.fluted(hat, [(.27, 0), (.27, .03), (.17, .04), (.18, .3), (.185, .32)], '#54497a')
    r.lathe(hat, [(.18, .045), (.184, .14)], RED)
    r.lathe(hat, [(.182, .14), (.185, .16)], GOLD)
    r.box(hat, (.17, .05, .16), (.02, .1, .14), PAPER, (0, 0, 14))
    arms = pair(r, 'arm', .0, .36, .4)
    for s, a in zip(S, arms):
        r.ball(a, (0, 0, .0), .11, lit)
        r.limb(a, O, (.05, s * .08, -.2), .075, .08, iron)
        r.limb(a, (.05, s * .08, -.2), (.2, s * .03, -.26), .085, .1, iron)
        r.ring(a, (.17, s * .04, -.25), .1, .024, GOLD, (0, 78, 0))
        r.ball(a, (.27, s * .02, -.27), (.12, .115, .105), lit)
        for q in range(3):
            r.ball(a, (.37, s * .02 + .06 * (q - 1), -.27), (.035, .032, .05), iron, outline=False)
    coin = [r.bone(f'coin{i}', B, (.28, .1 * (i - .5), .35)) for i in range(2)]
    for b in coin:
        r.lathe(b, [(.065, -.014), (.065, .014)], GOLD, rot=(0, 90, 0))

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back = max(0, k), max(0, -k)
        waddle(r, B, feet, p, k, .1, .06, 8)
        if attack:
            still = 1 - abs(k)
            r.pose(B, (8 * cos(p) * still, -7 * back + 10 * hit, 5 * sin(p) * still - 16 * back + 24 * hit), (.12 * hit - .04 * back, 0, .03 * abs(cos(p)) * still))
        r.pose(d, (0, 0, 14 + 10 * sin(p) if not attack else 14 + 66 * back - 14 * hit))
        r.pose(dial, (360 * p, 0, 0))
        r.pose(hat, (-6 * cos(p, -.12), 5 * k, 0), (0, 0, .03 * abs(cos(p, -.12))))
        for s, a in zip(S, arms):
            if attack and s < 0:
                r.pose(a, (0, 34 * back - 62 * hit, 0), (.2 * hit - .05 * back, 0, .03 * hit), 1 + .15 * hit)
            else:
                r.pose(a, (0, s * 17 * sin(p) if not attack else 24 * hit - 12 * back, 0))
        for i, b in enumerate(coin):
            q = (p + i / 2) % 1
            r.pose(b, (0, 0, 360 * q), (.12 * q, 0, .16 * sin(q * .5 + 0) - .42 * q * q), max(.01, min(1, 6 * q, 6 * (1 - q))))
    return r, r.animate(pose, 1.47, -13)


@enemy
def worm_crown():
    r = model(0, .38, .37)
    pk = ('#ff9db4', '#ff7f9c', '#ffb9a8')
    worms = []
    for ring, (R1, z, n, L) in enumerate(((.3, .07, 9, .28), (.23, .22, 8, .26), (.17, .38, 7, .24), (.12, .53, 6, .2))):
        for i in range(n):
            a = (i + ring * .5) / n
            b = r.bone(f'worm{ring}_{i}', B, (R1 * cos(a), R1 * sin(a), z))
            t = a + .25
            pts = [(-L * .5 * cos(t), -L * .5 * sin(t), .05), (-L * .15 * cos(t) + .05 * cos(a), -L * .15 * sin(t) + .05 * sin(a), -.04),
                   (L * .2 * cos(t) + .06 * cos(a), L * .2 * sin(t) + .06 * sin(a), .04), (L * .5 * cos(t) + .05 * cos(a), L * .5 * sin(t) + .05 * sin(a), -.02)]
            r.path(b, pts, .062, .048, pk[(i + ring) % 3])
            worms.append((b, a, ring))
    r.fluted(B, [(.26, .02), (.24, .2), (.16, .4), (.11, .6)], '#c9486a')
    cape = r.bone('cape', B, (-.08, 0, .62))
    r.shroud(cape, [(-.18, .0), (.18, .0), (.3, -.3), (.36, -.6), (-.36, -.6), (-.3, -.3)], .05, '#c0203f', (-.09, 0, 0), (107, 0, 90))
    r.plate(cape, [(-.33, -.5), (.33, -.5), (.38, -.63), (-.38, -.63)], .075, WHITE, (-.09, 0, 0), (107, 0, 90))
    for i in range(6):
        r.ball(cape, (-.285, .11 * (i - 2.5), -.545), (.02, .018, .035), INK, outline=False)
    r.ring(B, (0, 0, .62), .15, .06, WHITE)
    for i in range(7):
        r.ball(B, (.2 * cos(i / 7 + .07), .2 * sin(i / 7 + .07), .625), (.02, .02, .025), INK, outline=False)
    h = r.bone('head', B, (.0, 0, .74))
    r.scales(h, O, (.15, .16, .13), pk[1])
    for s in S:
        r.path(h, [(.1, s * .02, -.06), (.15, s * .08, -.03), (.13, s * .14, .03), (.08, s * .16, .0)], .038, .03, pk[2], outline=False)
        r.ball(h, (.14, s * .07, .035), .05, WHITE, outline=False)
        r.ball(h, (.18, s * .075, .04), .026, INK, outline=False)
    crown = r.bone('crown', h, (0, 0, .1), (0, 6, 0))
    r.fluted(crown, [(.24, 0), (.26, .02), (.26, .1), (.25, .12)], GOLD)
    for i in range(8):
        a = i / 8
        c, s = cos(a), sin(a)
        r.horn(crown, (.25 * c, .25 * s, .09), (.31 * c, .31 * s, .34), .085, .012, GOLD, seg=8)
        r.ball(crown, (.312 * c, .312 * s, .35), .042, (RED, '#4fd0ff')[i % 2])
        r.ball(crown, (.262 * cos(a, 1 / 16), .262 * sin(a, 1 / 16), .06), .036, ('#4fe08a', '#ff5fa8')[i % 2], glow=.9, outline=False)
    r.ball(crown, (0, 0, .06), (.22, .22, .1), '#a01c4a')
    fist = r.bone('fist', B, (.13, -.12, .42))
    for i in range(4):
        w = i / 4
        r.path(fist, [(0, .05 * cos(w), .05 * sin(w)), (.14, .07 * cos(w, .15), .07 * sin(w, .15)), (.27, .055 * cos(w, .3), .055 * sin(w, .3)), (.36, .03 * cos(w, .5), .03 * sin(w, .5))], .055, .045, pk[i % 3])
    r.lathe(fist, [(.018, 0), (.018, .24)], GOLD, (.32, 0, .02))
    r.ball(fist, (.32, 0, .3), .06, GOLD)
    r.ball(fist, (.32, 0, .37), .035, RED)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5 * sin(p), 5 * cos(p) + 12 * k, 0), (.04 * sin(p) + .06 * k, 0, 0), (1 + .035 * sin(2 * p), 1 + .035 * sin(2 * p), 1 - .04 * sin(2 * p)))
        for i, (b, a, ring) in enumerate(worms):
            w = sin(p, i * .37)
            r.pose(b, (16 * w * cos(a), 16 * w * sin(a), 14 * cos(p, i * .29)), (.022 * w * cos(a), .022 * w * sin(a), .018 * cos(p, i * .37)))
        r.pose(cape, (5 * sin(p, -.1), 5 * cos(p, -.1), 0))
        r.pose(h, (-7 * sin(p), 6 * cos(2 * p) - 6 * k, 8 * cos(p)))
        r.pose(crown, (7 * sin(p, -.15), 5 * cos(2 * p, -.1), 0))
        r.pose(fist, (0, 10 * sin(2 * p) - 58 * max(0, -k) + 12 * max(0, k), 16 * sin(p) - 24 * max(0, -k)), scale=1 + .45 * max(0, k))
    return r, r.animate(pose, 1.1, -4)


@enemy
def orchid_elephant():
    r = model(.44, .44, .34)
    grow(r)
    hide, dark = '#93a0b8', '#6b7894'
    trot = quadruped(r, B, .22, .18, .44, .105, hide, '#d9deea')
    r.casing(B, (-.08, 0, .06), (.38, .3, .29), hide)
    r.ball(B, (.14, 0, .1), (.22, .25, .24), hide)
    for pts in ([(.2, -.24, .1), (.05, -.31, .2), (-.12, -.3, .12), (-.28, -.24, .22)], [(.2, .24, .1), (.05, .31, .2), (-.12, .3, .12), (-.28, .24, .22)], [(-.1, -.2, .27), (-.14, 0, .36), (-.1, .2, .27)]):
        r.path(B, pts, .024, .018, LEAF)
    for i, (x, y, z) in enumerate(((.05, -.31, .22), (-.28, -.25, .23), (.05, .31, .22), (-.28, .25, .23), (-.14, .02, .37), (-.14, -.18, .3))):
        for q in range(5):
            r.ball(B, (x + .035 * cos(q / 5), y, z + .035 * sin(q / 5)), (.026, .026, .026), (PINK, WHITE)[i % 2], outline=False)
        r.ball(B, (x, y * 1.05, z), .02, FLAME, outline=False)
    h = r.bone('flower', B, (.36, 0, .2), (0, -14, 0))
    r.limb(h, (-.16, 0, -.04), (0, 0, 0), .13, .1, GREEN)
    petals = []
    for a, L, w, c in ((0, .42, .13, '#fff0f8'), (120, .4, .13, '#fff0f8'), (-120, .4, .13, '#fff0f8'), (66, .44, .21, '#ff9ccf'), (-66, .44, .21, '#ff9ccf')):
        b = r.bone(f'petal{a}', h, (.02 if w < .2 else .05, 0, 0), (a, 0, 0))
        r.fin(b, [(-.04, .02), (-w * .8, L * .35), (-w, L * .62), (-w * .55, L * .9), (0, L), (w * .55, L * .9), (w, L * .62), (w * .8, L * .35), (.04, .02)], .04, c, rot=(98, 0, 90), bevel=.012)
        for q in (-1, 0, 1):
            r.limb(b, (.03, .015 * q, .07), (.0 - .12 * L, q * w * .55, L * .72), .014, .007, '#e0408f', outline=False)
        petals.append((b, a))
    r.ball(h, (.09, 0, .03), (.1, .1, .1), '#d4267c')
    eyes(r, h, .16, .075, .075, .046)
    lip = r.bone('trunk', h, (.12, 0, -.05))
    l2 = r.bone('trunk2', lip, (.13, 0, -.19))
    r.path(lip, [O, (.09, 0, -.07), (.13, 0, -.19)], .085, .06, '#e83f96')
    r.path(l2, [O, (.02, 0, -.12), (.09, 0, -.19), (.16, 0, -.16)], .06, .04, '#e83f96')
    for s in S:
        r.ball(lip, (.03, s * .09, -.05), (.05, .06, .075), '#ff7ab8')
    for i in range(4):
        r.ball(lip, (.07 + .022 * i, 0, .045 - .062 * i), .018, FLAME, outline=False)
    t = r.bone('tail', B, (-.44, 0, .12))
    r.path(t, [O, (-.06, 0, -.1), (-.04, 0, -.2)], .022, .014, dark)
    r.fin(t, [(0, 0), (.05, -.05), (0, -.14), (-.05, -.05)], .03, GREEN, (-.04, 0, -.18), (90, 0, 60))

    def pose(p, attack):
        r.pose('size', scale=1.14)
        k = swing(p) if attack else 0
        trot(p, 19)
        r.pose(B, (5 * sin(p), 2 * cos(2 * p) + 5 * k, 0), (.05 * k, 0, .025 * abs(cos(p))))
        r.pose(h, (0, 5 * sin(2 * p) - 9 * max(0, -k) + 9 * max(0, k), 7 * sin(p)), (.07 * k, 0, 0))
        for b, a in petals:
            f = 6 * sin(2 * p, a / 400)
            r.pose(b, (0, f - 20 * max(0, -k) + 72 * max(0, k), 0))
        r.pose(lip, (0, 12 * sin(p) - 38 * max(0, -k) + 6 * max(0, k), 14 * cos(p)))
        r.pose(l2, (0, 16 * sin(p, -.15) - 34 * max(0, -k), 0))
        r.pose(t, (20 * sin(p), 0, 0))
    return r, r.animate(pose, 1.48, 8)


@enemy
def rhinomoth():
    r = model(.7, .36, .28)
    hide, dark, dust = '#8c94a8', '#667085', '#b06be8'
    r.fur(B, (-.06, 0, 0), (.34, .22, .21), hide)
    r.ball(B, (.12, 0, .03), (.19, .2, .19), hide)
    for x in (-.24, -.06):
        r.ring(B, (x, 0, 0), .205 + .08 * x, .022, dark, (0, 90, 0), outline=False)
    for i in range(12):
        a = i / 12
        r.ball(B, (.24, .16 * cos(a), .16 * sin(a) + .02), (.07, .07, .07), ('#fff1d6', '#ffd9a8')[i % 2])
    h = r.bone('head', B, (.3, 0, .0), (0, 12, 0))
    r.shell(h, (.06, 0, 0), (.17, .13, .13), hide)
    r.muzzle(h, (.2, 0, -.03), (.13, .105, .1), hide)
    r.tendril(h, [(.27, 0, .04), (.33, 0, .14), (.34, 0, .29)], .062, .008, WHITE)
    r.cone(h, (.16, 0, .09), (.17, 0, .19), .036, .004, WHITE)
    eyes(r, h, .13, .1, .06, .042)
    for s in S:
        r.ball(h, (.32, s * .045, -.03), (.014, .02, .018), INK, outline=False)
        r.cone(h, (-.03, s * .09, .09), (-.06, s * .13, .19), .038, .008, hide)
        a = r.bone(f'antenna{s}', h, (.05, s * .06, .11))
        r.path(a, [O, (.05, s * .08, .15), (.13, s * .19, .22)], .015, .01, '#ffe9c0', outline=False)
        for i in range(5):
            u = .3 + .16 * i
            c = (.12 * u, s * .18 * u, .23 * u ** .8)
            r.limb(a, (c[0] - .05, c[1] + s * .0, c[2] + .045), (c[0] + .05, c[1], c[2] - .03), .012, .01, '#ffe9c0', outline=False)
    fore, hind = pair(r, 'fore', .08, .12, .14), pair(r, 'hind', -.12, .12, .12)
    for s, w, v in zip(S, fore, hind):
        r.fin(w, [(.08, 0), (.24, s * .3), (.22, s * .52), (.08, s * .66), (-.06, s * .58), (-.14, s * .3), (-.1, 0)][::s], .03, dust)
        r.plate(w, [(.2, s * .42), (.19, s * .52), (.07, s * .62), (-.03, s * .56), (.06, s * .5)][::s], .036, '#e6c4ff', outline=False)
        r.fin(v, [(.06, 0), (.07, s * .3), (-.07, s * .47), (-.25, s * .44), (-.3, s * .25), (-.14, 0)][::s], .03, '#8648bf')
        for b, x, y, q in ((w, .06, .34, .09), (v, -.13, .28, .075)):
            for z, f, c in ((.018, 1, '#2a1a44'), (.026, .74, FLAME), (.034, .4, INK)):
                r.ball(b, (x, s * y, z), (q * f, q * f, .008), c, outline=False)
                r.ball(b, (x, s * y, -z), (q * f, q * f, .008), c, outline=False)
        for i in range(3):
            r.limb(w, (.02, s * .05, .012), (.18 - .13 * i, s * .5, .012), .01, .006, '#7a3fae', outline=False)
    legs = []
    for x in (.13, -.2):
        for s in S:
            b = r.bone(f'leg{x}{s}', B, (x, s * .12, -.12))
            r.cone(b, O, (.01, 0, -.15), .075, .066, hide)
            r.ball(b, (.02, 0, -.16), (.078, .072, .045), dark)
            legs.append((b, s * (1 if x > 0 else -1)))
    t = r.bone('tail', B, (-.38, 0, .02))
    r.path(t, [O, (-.08, 0, -.06), (-.07, 0, -.15)], .02, .014, hide)

    def pose(p, attack):
        r.pose(B, (3 * sin(p), 4 * cos(p), 0), (0, 0, .065 * sin(p, -.2)))
        flap(r, fore, p, 38, 6)
        flap(r, hind, (p - .1) % 1, 30, 2)
        r.pose(h, (0, 6 * sin(p, -.2), 5 * cos(p)))
        for s in S:
            r.pose(f'antenna{s}', (s * 7 * sin(p, -.2), 9 * cos(p, -.2), 0))
        for b, s in legs:
            r.pose(b, (0, 13 + 12 * sin(p, .12 * s), 0))
        r.pose(t, (0, 14 * sin(p), 12 * cos(p)))
    return r, r.animate(pose, 1.32, 9)


@enemy
def calendar_cyclops():
    r = model(.3, .4, .42)
    skin, dark = '#a6b3c9', '#7785a3'
    feet = pair(r, 'foot', 0, .16, .06, 'root')
    for f in feet:
        r.limb(f, (0, 0, .0), (0, 0, .24), .09, .1, skin)
        r.paw(f, (.06, 0, -.01), (.17, .11, .06), skin)
        for q in range(3):
            r.ball(f, (.2, .06 * (q - 1), -.015), .034, '#dfe6f4', outline=False)
    r.casing(B, (0, 0, .2), (.29, .33, .3), skin)
    r.ball(B, (-.01, 0, .4), (.24, .35, .19), skin)
    pages = []
    for row, (z, R1, n) in enumerate(((.05, .335, 11), (.2, .355, 11), (.35, .33, 10))):
        for i in range(n):
            a = (i + .5 * (row % 2)) / n
            if row == 2 and cos(a) > .8:
                continue
            b = r.bone(f'day{row}_{i}', B, (R1 * .87 * cos(a), R1 * sin(a), z + .06))
            r.shroud(b, [(-.085, 0), (.085, 0), (.085, -.17), (.02, -.185), (-.05, -.165), (-.085, -.18)], .018, (WHITE, PAPER)[(i + row) % 2], rot=(97, 0, 90 + 360 * a))
            r.plate(b, [(-.085, 0), (.085, 0), (.085, -.045), (-.085, -.045)], .024, RED if (i + row) % 3 else '#3f6fd0', rot=(97, 0, 90 + 360 * a), outline=False)
            pages.append((b, a, row))
    h = r.bone('head', B, (.09, 0, .62))
    r.ball(h, (0, 0, .06), (.2, .21, .21), skin)
    r.ball(h, (.06, 0, -.05), (.17, .19, .11), skin)
    r.ball(h, (.2, 0, -.06), (.03, .1, .028), INK, outline=False)
    for s in S:
        r.cone(h, (.2, s * .065, -.08), (.23, s * .07, .0), .026, .003, WHITE, outline=False)
        r.ball(h, (-.02, s * .22, .03), (.05, .035, .06), skin)
        r.cone(h, (-.04, s * .12, .2), (-.06, s * .19, .34), .05, .006, '#dfe6f4')
    e = r.bone('eye', h, (.2, 0, .1), (0, -14, 0))
    r.bind(e, (0, 0, 0), (.03, .3, .29), WHITE, bevel=.01)
    r.box(e, (.006, 0, .125), (.034, .3, .06), RED, outline=False, bevel=0)
    for s in S:
        r.ring(e, (.01, s * .08, .16), .026, .01, INK, (90, 0, 0), n=10, outline=False)
    fifteen(r, e, (.024, 0, -.025), .15, INK, .12)
    r.ring(e, (.02, 0, -.025), .115, .014, RED, (0, 90, 0), outline=False)
    r.path(h, [(.19, -.17, .27), (.23, 0, .245), (.19, .17, .27)], .036, .036, dark)
    a, l = r.bone('club', B, (.0, -.38, .44)), r.bone('fist', B, (.0, .38, .44))
    for s, b in ((-1, a), (1, l)):
        r.ball(b, O, .125, skin)
        r.limb(b, O, (.06, s * .06, -.22), .095, .085, skin)
        r.limb(b, (.06, s * .06, -.22), (.2, s * .02, -.28), .085, .085, skin)
        r.ball(b, (.24, s * .01, -.29), .105, skin)
    r.limb(a, (.24, -.01, -.42), (.24, -.01, .06), .036, .04, '#a8703f')
    r.fluted(a, [(.17, .05), (.17, .1)], BRASS, (.24, -.01, 0))
    r.lathe(a, [(.17, .5), (.17, .55)], BRASS, (.24, -.01, 0))
    r.lathe(a, [(.13, .1), (.15, .17), (.05, .3), (.15, .43), (.13, .5)], '#ffce6b', (.24, -.01, 0))
    r.lathe(a, [(.055, .28), (.06, .3), (.055, .32)], RED, (.24, -.01, 0))
    for i in range(3):
        r.limb(a, (.24 + .15 * cos(i / 3), -.01 + .15 * sin(i / 3), .08), (.24 + .15 * cos(i / 3), -.01 + .15 * sin(i / 3), .52), .018, .018, BRASS)
    torn = [r.bone(f'torn{i}', B, (-.15, .16 * (i - 1), .6)) for i in range(3)]
    for b in torn:
        r.shroud(b, [(-.07, -.07), (.07, -.07), (.07, .07), (-.07, .06)], .015, WHITE)
        r.box(b, (0, .05, .008), (.13, .03, .008), RED, outline=False, bevel=0)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .1, .05, 7)
        for b, u, row in pages:
            w = 7 + 7 * sin(p, -u - .13 * row)
            r.pose(b, (w * sin(u), -w * cos(u), 0))
        r.pose(h, (0, 6 * sin(2 * p) - 8 * max(0, -k) + 6 * max(0, k), 9 * sin(p)))
        r.pose(e, (0, 0, 0), scale=1 + .05 * sin(2 * p) + .12 * abs(k))
        r.pose(a, (0, 10 * sin(p) + (-62 * max(0, -k) + 62 * max(0, k) if attack else 0), 0), (.0, 0, .1 * max(0, -k)))
        r.pose(l, (0, -16 * sin(p) - 20 * k, 0))
        for i, b in enumerate(torn):
            q = (p + i / 3) % 1
            r.pose(b, (150 * q, 40 * sin(q), 210 * q), (-.36 * q, .08 * sin(q), .24 * sin(q / 2)), max(.02, min(1, 5 * q, 5 * (1 - q))))
    return r, r.animate(pose, 1.53, -13)


def stamp_kangaroo():
    r = model(0, .27, .25)
    r.bind(B, (0, 0, .05), (.42, .5, .1), RED, bevel=.015)
    r.box(B, (0, 0, .15), (.46, .54, .1), '#c98a4e', bevel=.02)
    r.fluted(B, [(.07, 0), (.045, .06), (.045, .12), (.075, .17), (.03, .2)], '#8a4a24', (0, 0, .19))
    roo = r.bone('roo', B, (0, 0, .4))
    r.fur(roo, (-.03, 0, .13), (.17, .165, .23), ORANGE)
    r.ball(roo, (.07, 0, .1), (.11, .13, .17), CREAM)
    r.box(roo, (.17, 0, .13), (.02, .17, .16), WHITE, (0, 12, 8))
    r.box(roo, (.185, .02, .12), (.02, .15, .14), PAPER, (0, 12, -8))
    r.ball(roo, (.14, 0, .04), (.09, .13, .08), '#d9601a')
    head = r.bone('head', roo, (.03, 0, .37))
    r.mane(head, (.02, 0, .05), (.13, .11, .11), ORANGE)
    r.cone(head, (.08, 0, .03), (.24, 0, -.01), .085, .055, CREAM)
    r.ball(head, (.25, 0, .01), .04, INK)
    eyes(r, head, .1, .08, .09, .048, WHITE)
    ears = pair(r, 'ear', -.03, .065, .13, head)
    for s, e in zip(S, ears):
        r.ball(e, (0, s*.02, .12), (.045, .06, .15), ORANGE)
        r.ball(e, (.03, s*.02, .12), (.025, .035, .1), PINK, outline=False)
    tail = r.bone('tail', roo, (-.14, 0, .02))
    r.path(tail, [O, (-.15, 0, -.04), (-.28, 0, .03), (-.35, 0, .15)], .08, .025, ORANGE)
    for s in S:
        r.limb(roo, (.02, s*.13, .03), (.12, s*.13, -.07), .085, .06, ORANGE)
        r.ball(roo, (.13, s*.12, -.12), (.15, .055, .04), '#d9601a')
        r.limb(roo, (.06, s*.14, .24), (.17, s*.1, .2), .04, .035, ORANGE)
        r.limb(roo, (.17, s*.1, .2), (.18, s*.06, .27), .035, .03, ORANGE)

    def pose(p, attack):
        k = swing(p) if attack else 0
        if attack:
            r.pose(B, (0, -8*max(0, -k), 0), (.09*k, 0, .2*max(0, -k)), (1+.08*max(0, k), 1+.08*max(0, k), 1-.12*max(0, k)))
        else:
            hop(r, B, p, .2)
        r.pose(roo, (0, 6*sin(p, -.1), 0), (0, 0, .02*sin(p)-.05*max(0, k)))
        r.pose(head, (0, -9*sin(p, -.1)+14*k, 0))
        for s, e in zip(S, ears):
            r.pose(e, (-s*(9+12*sin(p, -.15)), -14*sin(p, -.2), 0))
        r.pose(tail, (0, 20*sin(p, -.15), 0))
    return r, r.animate(pose, 1.08, 7)


def key_scorpion():
    r = model(.2, .42, .34)
    step = scuttle(r, B, 3, .19, .33, .17, '#7a43b0', .036)
    r.shell(B, (.02, 0, .04), (.27, .19, .12), VIOLET)
    for i in range(3):
        r.ball(B, (-.12+.12*i, 0, .1), (.055, .17-.02*abs(i-1), .08), '#7a43b0')
    eyes(r, B, .25, .075, .12, .06, FLAME, INK)
    mouth(r, B, (.285, 0, .025), .05, .022)
    tail = r.bone('tail', B, (-.22, 0, .08))
    r.tendril(tail, [O, (-.17, 0, .12), (-.2, 0, .3), (-.1, 0, .45)], .09, .06, VIOLET)
    for x, z in ((-.17, .12), (-.2, .3)):
        r.ball(tail, (x, 0, z), .105, '#7a43b0')
    k0 = r.bone('key', tail, (-.08, 0, .48))
    r.ring(k0, (0, 0, .06), .125, .045, GOLD, (90, 0, 90))
    r.cone(k0, (.02, 0, .03), (.52, 0, -.08), .045, .04, GOLD)
    r.box(k0, (.47, 0, -.16), (.075, .055, .18), GOLD)
    r.box(k0, (.34, 0, -.12), (.07, .055, .15), GOLD)
    claws = pair(r, 'claw', .18, .17, .03)
    shackles = []
    for s, c in zip(S, claws):
        r.limb(c, O, (.12, s*.14, .02), .05, .045, VIOLET)
        r.bind(c, (.24, s*.16, .02), (.2, .2, .17), BRASS, bevel=.03)
        r.ball(c, (.345, s*.16, .03), (.015, .035, .035), INK, outline=False)
        r.box(c, (.345, s*.16, -.01), (.015, .025, .06), INK, outline=False, bevel=0)
        h = r.bone('shackle'+str(s), c, (.24, s*.16, .1))
        r.path(h, [(0, -.065, 0), (0, -.065, .08), (0, 0, .13), (0, .065, .08), (0, .065, .02)], .026, .026, STEEL)
        shackles.append(h)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p)
        r.pose(B, (3*sin(2*p), 0, 0), (.05*k, 0, .018*abs(sin(2*p))))
        r.pose(tail, (0, 5*sin(p)*(1-abs(k))+15*k, 7*sin(p, -.1)*(1-abs(k))))
        r.pose(k0, (70*k, 6*sin(p, -.15), 0))
        for s, c, h in zip(S, claws, shackles):
            r.pose(c, (0, 5*sin(p, s*.25), s*9*sin(p, s*.2)))
            r.pose(h, (0, 0, 0), (0, 0, .03+.03*sin(2*p, s*.25)))
    return r, r.animate(pose, .84, 9)


def bookcase_gorilla():
    r = model(.27, .4, .36)
    fur, wood = '#4a4f78', '#a8622f'
    torso = r.bone('torso', B, (-.03, 0, .06), (0, 12, 0))
    r.bind(torso, (0, 0, .22), (.26, .6, .54), wood, bevel=.03)
    r.boards(torso, (.115, 0, .22), (.05, .53, .47), '#5a3020', outline=False)
    for z in (0, .22, .45):
        r.box(torso, (.12, 0, z), (.09, .58, .035), '#d18a4a')
    books = []
    for row, z in enumerate((.02, .24)):
        for i in range(6):
            b = r.bone(f'book{row}{i}', torso, (.12, -.215+.086*i, z))
            h = .13+.045*((i*3+row*2) % 3)/2
            r.box(b, (0, 0, h/2), (.1, .072, h), (RED, FLAME, BLUE, GREEN, WHITE, VIOLET)[(i+row*2) % 6], bevel=.008)
            books.append(b)
    head = r.bone('head', torso, (.08, 0, .53))
    r.mane(head, (0, 0, .07), (.18, .18, .17), fur)
    r.ball(head, (-.03, 0, .19), (.12, .1, .1), fur)
    r.muzzle(head, (.12, 0, .02), (.12, .13, .095), '#c9a68a')
    r.box(head, (.12, 0, .15), (.09, .28, .045), fur, bevel=.02)
    mouth(r, head, (.235, 0, -.015), .07, .014)
    eyes(r, head, .183, .078, .107, .048, '#fec35d')
    for s in S:
        r.ring(head, (.213, s*.078, .105), .062, .012, GOLD, (0, 90, 0))
        r.limb(head, (.213,s*.14,.12), (.054,s*.175,.102), .011,.008, GOLD)
    r.limb(head, (.213, -.025, .112), (.213, .025, .112), .009,.009, GOLD)
    arms = pair(r, 'arm', .0, .33, .46, torso)
    for s, a in zip(S, arms):
        r.fur(a, O, .14, fur)
        r.limb(a, O, (.12, s*.1, -.26), .11, .095, fur)
        r.limb(a, (.12, s*.1, -.26), (.24, s*.08, -.53), .1, .1, fur)
        r.ball(a, (.27, s*.08, -.6), (.125, .11, .1), '#c9a68a')
    feet = pair(r, 'foot', -.06, .17, .07, 'root')
    for f in feet:
        r.limb(f, (0, 0, .15), O, .1, .08, fur)
        r.paw(f, (.06, 0, -.01), (.15, .1, .06), '#c9a68a')

    def pose(p, attack):
        k = swing(p) if attack else 0
        up, hit = max(0, -k), max(0, k)
        r.pose(B, (4*sin(p), 0, 4*sin(p)), (.04*hit, 0, .02*abs(sin(p))))
        r.pose(torso, (0, -12*up+8*hit, 0))
        r.pose(head, (0, 5*sin(2*p)-8*up, 8*sin(p)*(1-abs(k))))
        for s, a in zip(S, arms):
            r.pose(a, (0, 17*s*sin(p)*(1-abs(k))-75*up-14*hit, 0), (0, 0, .04*max(0, s*cos(p))*(1-abs(k))))
        for s, f in zip(S, feet):
            r.pose(f, loc=(-s*.08*sin(p)*(1-abs(k)), 0, .05*max(0, -s*cos(p))*(1-abs(k))))
        for i, b in enumerate(books):
            r.pose(b, (3*sin(p, i*.23), 0, 0), (.03*max(0, sin(p, i*.23))+.05*hit*(i % 3 == 0), 0, .012*abs(sin(p, i*.17))))
    return r, r.animate(pose, 1.55, -14)


ENEMIES['stamp_kangaroo'] = (stamp_kangaroo, 128, 1.6, True)
ENEMIES['key_scorpion'] = (key_scorpion, 128, 1.6, True)
ENEMIES['bookcase_gorilla'] = (bookcase_gorilla, 128, 1.6, True)

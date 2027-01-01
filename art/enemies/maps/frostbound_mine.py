"""Frostbound Mine: the graveyard shift."""
from math import asin, atan2, degrees, dist
from carving import CarvedRig, eyes, mouth
from enemies import sin, cos, swing, INK, SLATE7, SLATE4, UMBER7, UMBER3, GOLD, PAPER, RUST
from bodies import waddle, quadruped, hop, scuttle, flap, sway, wheel, bob, topple

SNOW, ICE, BLUE = '#edfaff', '#80cbe9', '#77ebff'
RED, ORANGE, PINK, YELLOW = '#ce343e', '#fa8629', '#ee899b', '#ffcf36'
SIDES = (-1, 1)
O = (0, 0, 0)
B = 'body'


def model(z, x=.32, y=.28):
    r = CarvedRig()
    r.shadow(x, y)
    r.bone(B, loc=(0, 0, z))
    return r


def pair(r, name, x, y, z, parent=B):
    return [r.bone(f'{name}{s}', parent, (x, y*s, z)) for s in SIDES]


def helmet(r, b, loc, size, color=GOLD):
    h = r.bone('hat'+b, b, loc)
    r.fluted(h, [(size*1.14, 0), (size*1.14, .14*size), (size, .16*size),
                (.87*size, .58*size), (.53*size, .85*size), (.2*size, .86*size)], color, n=10)
    r.ball(h, (size, 0, .35*size), (.24*size, .43*size, .43*size), SLATE7)
    r.ball(h, (1.17*size, 0, .35*size), size*.32, '#ffec9b', glow=1.6, outline=False)


def boots(r, feet, color=UMBER7):
    for f in feet:
        r.bind(f, (.044, 0, -.024), (.29, .19, .13), color, bevel=.05)
        r.box(f, (.044, 0, -.09), (.3, .2, .043), INK)
        r.cone(f, O, (0, 0, .135), .09, .11, color)
        r.ring(f, (0, 0, .123), .1, .023, UMBER3)
        for y in (-.052, .052):
            r.ball(f, (.184, y, -.059), .019, GOLD, outline=False)


def pick_penguin():
    r = model(.46)
    r.plume(B, O, (.27, .285, .4), INK)
    r.ball(B, (.13, 0, -.035), (.17, .24, .33), SNOW)
    r.plume(B, (.035, 0, .31), .221, INK)
    helmet(r, B, (.02, 0, .41), .246)
    feet = pair(r, 'web', .05, .145, .05, 'root')
    arm = r.bone('flipper', B, (0, -.24, .17))
    r.plume(arm, (0, -.05, -.15), (.089, .059, .245), INK, (-23, -18, 0))
    r.ball(B, (0, .284, .018), (.089, .059, .245), INK, (23, 18, 0))
    for s, f in zip(SIDES, feet):
        r.ball(f, (.027, 0, 0), (.17, .105, .05), ORANGE)
        r.ball(B, (.115, s*.181, .205), (.078, .04, .125), YELLOW)
    eyes(r, B, .206, .105, .323)
    r.cone(B, (.21, 0, .255), (.439, 0, .235), .075, .008, ORANGE)
    tool = r.bone('pick', arm, (.08, -.14, -.3))
    r.cone(tool, (0, 0, -.16), (0, 0, .67), .034, .036, UMBER3)
    r.plate(tool, [(-.32, .51), (-.18, .64), (0, .69), (.2, .64), (.34, .54),
                   (.15, .586), (-.13, .585)], .074, SLATE4, rot=(90, 0, 0), metal=1)
    r.box(tool, (0, 0, .63), (.105, .096, .128), GOLD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=14)
        hit, back = max(0, k), max(0, -k)
        r.pose(arm, (0, 14*sin(p)*(1-abs(k))-88*back-38*hit, 0), scale=1+.1*abs(k))
        r.pose(tool, (0, -46+7*sin(p)*(1-abs(k))+62*back+134*hit, 0))
    return r, r.animate(pose, 1.04, -5)


def snowling():
    r = model(0, .24, .2)
    r.crag(B, (0, 0, .31), (.276, .275, .25), SNOW)
    for i in range(7):
        r.crag(B, (.18*cos(i/7), .18*sin(i/7), .34+.087*cos(i*2/7)), .111, SNOW, outline=False)
    eyes(r, B, .251, .101, .362, .047, INK, None)
    r.path(B, [(.245, -.113, .234), (.286, .025, .27), (.253, .108, .217)], .017, .015, UMBER7)
    for s in SIDES:
        r.ball(B, (.047, s*.134, .057), (.124, .074, .054), ORANGE)
        r.cone(B, (.27, s*.05, .395), (.224, s*.161, .448), .016, .012, INK, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r, B, p, .12, .17*k)
    return r, r.animate(pose, .7, -11)


def lamp_mole():
    r = model(.278, .46, .37)
    fur = '#3a304a'
    r.fur(B, (-.098, 0, .019), (.426, .305, .276), fur)
    for i in range(5):
        r.crag(B, (-.225+.1*cos(i/5), .136*sin(i/5), .24), (.14, .11, .073), ICE, outline=False)
    r.mane(B, (.21, 0, .055), .278, fur)
    mouth(r, B, (.46, 0, .017), .19, .146)
    for i in range(-3, 4):
        for s in SIDES:
            z = .017+s*(.13-.006*i*i)
            r.cone(B, (.482, i*.045, z), (.509, i*.044, z-s*.098), .023, 0, SNOW, outline=False)
    r.ball(B, (.493, 0, .173), (.073, .099, .052), PINK)
    eyes(r, B, .379, .172, .166, .037, BLUE, None, 1.4)
    lure = r.bone('lure', B, (.2, 0, .278))
    r.path(lure, [O, (.025, 0, .245), (.2, 0, .337), (.354, 0, .243)], .03, .018, fur)
    r.ball(lure, (.36, 0, .208), .098, BLUE, glow=1.35)
    arms = pair(r, 'paw', .046, .24, .01)
    for s, a in zip(SIDES, arms):
        r.paw(a, (.145, s*.117, -.048), (.192, .136, .13), PINK)
        for j in (-1, 0, 1):
            r.cone(a, (.217, s*.131+j*.078, -.058), (.432-.035*abs(j), s*.157+j*.09, -.226), .055, .004, PAPER)
        r.ball(B, (-.27, .19*s, -.206), (.133, .092, .074), PINK)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (4*sin(p), 5*k, 6*cos(p)), (.052*k, 0, .025*abs(sin(p))))
        r.pose(lure, (9*cos(p), 13*sin(p, -.16), 0))
        for s, a in zip(SIDES, arms):
            r.pose(a, (0, -26+29*k if attack else -12+s*14*sin(p), 18*s*cos(p)))
    return r, r.animate(pose, 1.17, 2)


def sled_seal():
    r = model(.106, .53, .28)
    grey = '#a4b4c6'
    r.shroud(B, [(-.35, -.25), (.43, -.31), (.59, -.22), (.59, .22), (.43, .31), (-.35, .25)], .07, SLATE7, (0, 0, -.061))
    r.boards(B, (.538, 0, -.015), (.16, .51, .053), SLATE4, (0, -26, 0))
    r.cone(B, (-.26, 0, 0), (-.66, 0, .156), .043, .037, UMBER3)
    r.ring(B, (-.702, 0, .17), .091, .022, RUST, (0, 21, 0))
    r.fur(B, (0, 0, .156), (.435, .22, .18), grey)
    r.ring(B, (.239, 0, .301), .18, .046, RED, (0, 24, 0))
    scarf = r.bone('scarf', B, (.22, -.156, .35))
    r.shroud(scarf, [(0, 0), (-.34, .22), (-.65, .19), (-.57, .13), (-.64, .07), (-.34, .1), (0, -.08)], .05, RED, rot=(90, 0, 0))
    r.mane(B, (.318, 0, .438), .213, grey)
    eyes(r, B, .484, .11, .492, .041, INK, None)
    tail = r.bone('tail', B, (-.32, 0, .143))
    fins = pair(r, 'fin', .19, .166, .185)
    for s, f in zip(SIDES, fins):
        r.ball(B, (.494, s*.063, .408), (.077, .083, .068), SNOW)
        r.ball(tail, (-.15, .084*s, .044), (.205, .085, .047), grey, (0, 18, -s*25))
        r.ball(f, (-.069, s*.119, 0), (.106, .198, .042), SLATE4, (0, 0, s*27))
        for i in range(3):
            r.ball(B, (-.225+.125*i, s*.147, .252+.032*(i%2)), .047, SLATE7, outline=False)
    r.ball(B, (.556, 0, .451), (.04, .055, .038), INK)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5*sin(p), 4*cos(p), 360*p if attack else 5*sin(p)), (0, 0, .042*abs(cos(p))))
        flap(r, fins, p, 31, -13)
        sway(r, [scarf], p, 16, 13)
        r.pose(tail, (0, 20*cos(p)+39*k, 32*k))
    return r, r.animate(pose, 1.04, 10)


def boots_canary():
    r = model(.513)
    feet = pair(r, 'boot', .018, .168, .112, 'root')
    boots(r, feet)
    r.plume(B, O, (.36, .362, .348), YELLOW)
    r.plume(B, (.117, 0, .225), .249, YELLOW, outline=False)
    r.ring(B, (.099, 0, .111), .277, .026, RED, (0, 15, 0))
    bell = r.bone('bell', B, (.375, 0, .05))
    r.fluted(bell, [(.111, -.147), (.077, -.1), (.061, -.023), (.024, 0)], GOLD, metal=1)
    r.ball(bell, (0, 0, -.15), .036, UMBER7)
    eyes(r, B, .309, .118, .294, .055)
    r.cone(B, (.321, 0, .219), (.523, 0, .193), .097, 0, ORANGE)
    jaw = r.bone('beak', B, (.329, 0, .178))
    r.cone(jaw, O, (.166, 0, 0), .068, 0, RUST)
    wings = pair(r, 'wing', 0, .306, .077)
    for s, w in zip(SIDES, wings):
        r.plume(w, (-.048, s*.076, 0), (.157, .08, .069), GOLD, (0, -23, 0))
        r.cone(B, (.091, s*.038, .424), (-.028, s*.07, .59-.04*s), .053, 0, YELLOW)
        r.ball(B, (-.319, s*.058, .085), (.17, .07, .055), GOLD, (0, 27, -s*18))

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back = max(0, k), max(0, -k)
        waddle(r, B, feet, p, k, lift=.096, roll=9)
        if attack:
            r.pose(B, (6*cos(p)*(1-abs(k)), 50*hit-24*back, 0), (.17*hit-.07*back, 0, .04*back-.05*hit))
        flap(r, wings, p*2, 39)
        r.pose(jaw, (0, 21+18*sin(2*p) if not attack else 8+38*back-8*hit, 0))
        r.pose(bell, (11*sin(p), 18*cos(p*2)-40*hit, 0))
    return r, r.animate(pose, .8, -14)


def frost_badger():
    r = model(.285, .48, .29)
    trot = quadruped(r, B, .225, .163, .285, .092, '#5d6b78', INK)
    r.fur(B, (-.09, 0, .057), (.421, .283, .264), '#6c7b88')
    r.ball(B, (-.13, 0, .1), (.39, .1, .245), SNOW)
    for i in range(4):
        for s in SIDES:
            x = -.29+i*.122
            r.horn(B, (x, s*.104, .224), (x-.17, s*.17, .423+.048*sin(i/4)), .101, 0, ICE, seg=5)
    h = r.bone('snarl', B, (.222, 0, .084))
    r.mane(h, O, (.248, .235, .222), SNOW)
    for s in SIDES:
        r.ball(h, (.062, s*.149, .085), (.201, .085, .079), INK, (0, 20, -s*16))
        r.ball(h, (-.046, .177*s, .163), .076, INK)
        for i in range(3):
            r.cone(h, (.19, s*.123, -.027), (.28-.06*i, s*(.33+.028*i), -.106-.052*i), .03, 0, ICE, seg=5)
    eyes(r, h, .192, .146, .07, .034, BLUE, None, 1.6)
    r.ball(h, (.223, 0, -.06), (.102, .164, .153), INK)
    mouth(r, h, (.31, 0, -.079), .114, .105, BLUE, 1.5)
    r.ball(h, (.31, 0, .037), (.056, .087, .054), INK)
    mist = r.bone('breath', h, (.33, 0, -.083))
    for i in range(4):
        r.ball(mist, (.06+i*.115, .05*sin(i/4), -.02*i), .085+.032*i, BLUE, alpha=.42, glow=.8)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back = max(0, k), max(0, -k)
        trot(p, 9 if attack else 40)
        r.pose(B, (7*sin(p)*(1-abs(k)), 11*back-27*hit, 0), (-.12*hit, 0, .035*abs(sin(p))*(1-abs(k))+.12*hit))
        r.pose(h, (0, 14*back+20*hit+5*cos(p)*(1-abs(k)), 0))
        r.pose(mist, scale=.3+.09*cos(p*2)*(1-abs(k))-.2*back+.68*hit)
    return r, r.animate(pose, 1.25, 7)


def mitten_pair():
    r = model(.658, .31, .495)
    hands = pair(r, 'mitt', 0, .281, 0)
    yarn = [r.bone(f'yarn{i}', B) for i in range(8)]
    for b in yarn:
        r.cone(b, O, (1, 0, 0), .024, .024, PAPER, seg=8)
        r.ball(b, O, .026, PAPER)
    for s, m in zip(SIDES, hands):
        r.rag(m, (0, 0, -.344), (.196, .152, .306), RED)
        r.limb(m, (.115, 0, -.25), (.278, -.043*s, -.45), .082, .093, RED)
        r.pleats(m, [(.169, -.17), (.187, -.14), (.187, .036), (.151, .063)], RED)
        r.ball(m, (0, 0, .062), (.143, .143, .013), '#572036', outline=False)
        for z in (-.136, .021):
            r.ring(m, (0, 0, z), .176, .025, SNOW)
        for i in range(8):
            r.box(m, (.181*cos(i/8), .181*sin(i/8), -.059), (.025, .078, .078), SNOW,
                  (45, 0, 45*i), bevel=.006, outline=False)
        eyes(r, m, .183, .074, -.249, .046)
    r.ball(hands[0], (.267, .104, -.326), .124, SNOW)

    def pose(p, attack):
        k = swing(p) if attack else 0
        ends = []
        r.pose(B, (0, 0, 5*sin(p)), (0, 0, .028*abs(sin(p))))
        for s, m in zip(SIDES, hands):
            still = 1-abs(k)
            out, up, x = .09*max(0, -k)-.14*max(0, k), .089*max(0, s*cos(p))*still+.05*abs(k), -s*.087*sin(p)*still
            r.pose(m, (s*(24*max(0, -k)-16*max(0, k)), 13*s*sin(p)*still, -s*13*still), (x, s*out, up))
            ends.append((x-.05, s*(.281+out), up+.05))
        # The string hangs from one cuff to the other, however far apart they are.
        (x0, y0, z0), (x1, y1, z1) = ends
        sag = .34-.25*max(0, -k)
        pts = [(x0+(x1-x0)*u-.72*u*(1-u), y0+(y1-y0)*u, z0+(z1-z0)*u-4*sag*u*(1-u)) for u in (i/8 for i in range(9))]
        for b, a, c in zip(yarn, pts, pts[1:]):
            n = dist(a, c)
            r.pose(b, (0, -degrees(asin((c[2]-a[2])/n)), degrees(atan2(c[1]-a[1], c[0]-a[0]))), a, (n, 1, 1))
    return r, r.animate(pose, .88, -9)


def stove_muskox():
    r = model(.353, .51, .36)
    trot = quadruped(r, B, .231, .197, .353, .098, UMBER7, INK)
    r.fur(B, (-.087, 0, .13), (.444, .342, .358), UMBER7)
    skirt = r.bone('fringe', B, (0, 0, .147))
    for s in SIDES:
        for i in range(5):
            x = -.405+.147*i
            r.capped(skirt, (x, .221*s, 0), (x-.04, .282*s, -.367+.043*(i%2)), .115, .022, UMBER3, seg=7)
        r.bind(B, (-.104, .329*s, .111), (.391, .088, .331), INK, bevel=.052)
        r.box(B, (-.104, .379*s, .111), (.289, .02, .224), '#ff812f', glow=1.6)
        for x in (-.19, -.105, -.02):
            r.box(B, (x, .396*s, .111), (.028, .03, .254), SLATE7, outline=False)
    r.path(B, [(-.201, 0, .36), (-.201, 0, .611), (-.345, 0, .682)], .079, .076, SLATE7)
    r.ring(B, (-.345, 0, .682), .084, .019, RUST, (0, -61, 0))
    smoke = r.bone('smoke', B, (-.363, 0, .711))
    for i in range(3):
        r.ball(smoke, (-.055*i, 0, .086*i), .066+.02*i, '#b7acac', alpha=.53)
    h = r.bone('butt', B, (.305, 0, .118))
    r.mane(h, O, (.235, .26, .254), UMBER7)
    r.muzzle(h, (.174, 0, -.093), (.114, .181, .116), UMBER3)
    eyes(r, h, .194, .128, .029, .042, GOLD)
    for s in SIDES:
        r.ball(h, (.272, s*.075, -.068), .032, INK, outline=False)
        r.path(h, [(.105, s*.032, .205), (.09, s*.251, .151), (.107, s*.364, -.043),
                   (.236, s*.407, -.051), (.316, s*.406, .141)], .097, .009, PAPER)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 18)
        r.pose(B, (5*sin(p), 6*k, 0), (.048*k, 0, .024*abs(sin(p))))
        r.pose(h, (0, 26*k+4*cos(2*p), 0), (.092*k, 0, 0))
        sway(r, [skirt], p-.12, 12)
        bob(r, smoke, p, .043)
    return r, r.animate(pose, 1.5, 9)


def lunchbox_mimic():
    r = model(.245, .39, .313)
    trot = quadruped(r, B, .216, .186, .245, .071, UMBER3, RUST)
    tin = '#599caa'
    r.bind(B, O, (.638, .566, .211), tin, bevel=.052, metal=1)
    r.box(B, (0, 0, .105), (.64, .578, .052), SLATE4)
    r.box(B, (0, 0, .139), (.594, .515, .036), INK)
    lid = r.bone('lid', B, (-.302, 0, .143))
    r.bind(lid, (.302, 0, .095), (.648, .587, .184), tin, bevel=.052, metal=1)
    r.box(lid, (.302, 0, .01), (.658, .596, .046), PAPER)
    r.path(lid, [(.302, -.143, .166), (.302, -.143, .29), (.302, .143, .29), (.302, .143, .166)], .033, .033, UMBER7)
    r.box(lid, (.635, 0, .07), (.045, .089, .125), GOLD)
    eyes(r, lid, .626, .137, .102, .049, YELLOW)
    for i in range(6):
        y = -.223+.089*i
        r.cone(lid, (.588, y, 0), (.588, y, -.127+.036*(i%2)), .053, 0, SNOW, seg=4)
        r.cone(B, (.286, y, .137), (.294, y, .204), .041, 0, PAPER, seg=4)
        for s in SIDES:
            r.cone(lid, (.091+i*.084, .251*s, 0), (.091+i*.084, .251*s, -.086), .043, 0, SNOW, seg=4)
    tongue = []
    for i, angle in enumerate((-16, 49, 31)):
        b = r.bone(f'link{i}', tongue[-1] if i else B, (.135, 0, 0) if i else (.235, 0, .199), (0, angle, 0))
        r.ball(b, (.073, 0, 0), (.089, .055, .057), RED)
        tongue.append(b)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 34)
        r.pose(B, (5*sin(p), 7*k, 0), (.045*k, 0, .043*abs(cos(p))))
        r.pose(lid, (0, -26+24*k if attack else -27+11*cos(2*p), 0))
        sway(r, tongue, p, 13, 11)
        r.pose(tongue[0], (0, 11*sin(p), 14*cos(p)), (-.28*max(0, k), 0, 0), 1-.64*max(0, k))
    return r, r.animate(pose, 1.22, -14)


def skate_hare():
    r = model(.53, .325, .265)
    r.fur(B, O, (.152, .16, .262), SNOW)
    r.ball(B, (-.156, 0, -.139), .094, SNOW)
    r.mane(B, (.073, 0, .289), (.196, .175, .184), SNOW)
    r.ball(B, (.251, 0, .263), .042, PINK)
    eyes(r, B, .197, .117, .326, .042, INK, None)
    r.ring(B, (.037, 0, .146), .155, .044, RED)
    scarf = r.bone('ribbon', B, (-.075, 0, .155))
    r.shroud(scarf, [(0, 0), (-.414, .087), (-.346, .016), (-.42, -.031), (0, -.099)], .05, RED, rot=(90, 0, 0))
    ears = pair(r, 'ear', .04, .077, .403)
    arms = pair(r, 'arm', 0, .127, .079)
    legs = pair(r, 'leg', 0, .093, -.166)
    for s, e, a, l in zip(SIDES, ears, arms, legs):
        r.ball(e, (-.062, .046*s, .148), (.067, .069, .218), SNOW, (-17*s, -23, 0))
        r.ball(e, (-.017, .046*s, .171), (.035, .043, .169), PINK, (-17*s, -23, 0), outline=False)
        r.limb(a, O, (.019, .322*s, 0), .064, .052, SNOW)
        r.limb(l, O, (0, 0, -.231), .081, .06, SNOW)
        for z in (-.146, -.216):
            r.cone(l, (0, 0, z), (0, 0, z+.04), .07, .07, RED, outline=False)
        r.paw(l, (.056, 0, -.257), (.149, .073, .06), SLATE7)
        r.plate(l, [(-.108, -.36), (.193, -.36), (.236, -.294), (.144, -.32),
                    (.135, -.29), (-.036, -.29), (-.036, -.322), (-.108, -.322)], .037, ICE, rot=(90, 0, 0), metal=1)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (8*sin(p), 5, 360*p if attack else 11*cos(p)), (0, .087*sin(p), -.022*abs(cos(p))))
        sway(r, [scarf], p, 16, 24)
        flap(r, arms, p, 15)
        for s, l, e in zip(SIDES, legs, ears):
            r.pose(l, (s*(12+12*s*sin(p)), -95*k if attack and s < 0 else 21*s*cos(p), 14*s))
            r.pose(e, (0, 13*cos(p, .075*s), 0))
    return r, r.animate(pose, .78, 14)


def dynamite_porcupine():
    r = model(.255, .395, .316)
    trot = quadruped(r, B, .184, .128, .255, .059, UMBER7, INK)
    r.fur(B, (-.076, 0, .068), (.348, .278, .266), UMBER7)
    h = r.bone('worry', B, (.237, 0, .112))
    r.mane(h, O, (.216, .204, .193), UMBER3)
    r.cone(h, (.116, 0, -.044), (.31, 0, -.114), .117, .045, PAPER)
    r.ball(h, (.306, 0, -.105), .052, INK)
    helmet(r, h, (-.018, 0, .117), .181, SLATE4)
    eyes(r, h, .167, .105, .027, .063)
    for s in SIDES:
        r.cone(h, (.205, s*.063, .113), (.155, s*.166, .076), .016, .016, INK)
    quills = []
    for i in range(3):
        for j in range(-2, 3):
            q = r.bone(f'stick{i}_{j}', B, (-.026-.104*i, .079*j, .173-.036*i),
                       (-29*j, -15-31*i, 0))
            r.capped(q, O, (0, 0, .372), .058, .058, RED)
            r.cone(q, (0, 0, .267), (0, 0, .319), .06, .06, PAPER, outline=False)
            r.cone(q, (0, 0, .37), (.023, 0, .457), .014, .014, INK, outline=False)
            spark = r.bone('spark'+q, q, (.023, 0, .461))
            r.ball(spark, O, .036, '#ffb52e', glow=1.8, outline=False)
            quills.append((q, spark))

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 32)
        r.pose(B, (4*sin(p), 12*k, 0), (0, 0, .022*abs(cos(p))))
        r.pose(h, (0, 43*k+4*cos(p), 0), (-.148*max(0, k), 0, -.053*k))
        for i, (q, spark) in enumerate(quills):
            r.pose(q, (0, 5*sin(p, i*.17), 0), scale=(1, 1, 1+.22*k))
            r.pose(spark, scale=1+.44*cos(3*p, i*.27))
    return r, r.animate(pose, .85, 6)


def long_john_yeti():
    r = model(.509, .385, .398)
    legs = pair(r, 'pajamas', 0, .165, .077, 'root')
    for l in legs:
        r.ball(l, (.047, 0, 0), (.161, .121, .079), SNOW)
        r.capped(l, (0, 0, .025), (0, 0, .297), .104, .145, RED)
        r.ring(l, (0, 0, .065), .102, .017, PAPER)
    r.ball(B, (-.043, 0, -.128), (.279, .305, .209), RED)
    r.box(B, (-.303, 0, -.128), (.046, .31, .213), '#ff5250', bevel=.029)
    for s in SIDES:
        r.ball(B, (-.337, s*.105, -.067), .028, PAPER)
    r.fur(B, (0, 0, .152), (.282, .346, .289), SNOW)
    for i in range(3):
        r.bind(B, (-.214, 0, .12+.113*i), (.198, .418-.062*i, .159), ICE, (0, 15, 0), bevel=.046)
    arms = pair(r, 'fist', 0, .326, .18)
    for s, a in zip(SIDES, arms):
        r.limb(a, O, (.079, s*.08, -.381), .148, .106, SNOW)
        r.box(a, (.107, .072*s, -.447), (.25, .237, .252), SNOW, bevel=.082)
        r.ball(a, (.189, -.026*s, -.394), .077, '#7b8ab1')
        r.cone(a, (0, 0, -.096), (-.055, s*.064, .134), .184, .139, ICE, seg=6)
        r.cone(a, (-.034, s*.074, .089), (-.118, .124*s, .266), .099, 0, ICE, seg=5)
    r.mane(B, (.179, 0, .328), .216, SNOW)
    r.muzzle(B, (.322, 0, .321), (.107, .18, .147), '#64779c')
    eyes(r, B, .407, .078, .356, .041)
    mouth(r, B, (.403, 0, .257), .044, .026)
    for s in SIDES:
        r.ball(B, (.395, s*.114, .294), (.025, .049, .03), PINK, outline=False)
        r.cone(B, (.288, s*.145, .304), (.255, s*.182, .095), .081, 0, SNOW)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, legs, p, k, roll=6)
        for s, a in zip(SIDES, arms):
            r.pose(a, (7*s, -81+62*k if attack else s*33*sin(p), 0))
    return r, r.animate(pose, 1.31, -13)


def chandelier_spider():
    r = model(.314, .521, .54)
    step = scuttle(r, B, 4, .314, .41, .223, GOLD, .028)
    r.fluted(B, [(.067, -.111), (.214, -.031), (.255, .088), (.109, .129), (.054, .35)], ICE, n=8, smooth=False)
    r.ring(B, (0, 0, .089), .246, .034, GOLD)
    r.shell(B, (.213, 0, .017), (.121, .151, .113), SLATE7)
    eyes(r, B, .303, .069, .047, .051, BLUE, None, 1.6)
    drops = []
    for i in range(5):
        x, y = .356*cos(i/5+.1), .356*sin(i/5+.1)
        r.path(B, [(x*.32, y*.32, .114), (x*.79, y*.79, .131), (x, y, .207)], .033, .027, GOLD)
        r.cone(B, (x, y, .197), (x, y, .257), .039, .083, GOLD)
        r.cone(B, (x, y, .256), (x, y, .379), .043, .042, SNOW)
        r.ball(B, (x, y, .417), (.046, .046, .071), BLUE, glow=1.55)
        r.cone(B, (x, y, .439), (x-.028, y, .538), .04, 0, BLUE, glow=1.4, outline=False)
        d = r.bone(f'drop{i}', B, (x*.82, y*.82, .135))
        r.cone(d, O, (0, 0, -.281), .067, 0, ICE, seg=5)
        drops.append(d)
    r.ring(B, (0, 0, .395), .078, .022, GOLD, (90, 0, 0))

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p, k)
        r.pose(B, (3*sin(p), 12*k, 4*cos(p)), (.052*k, 0, .027*abs(sin(p))+.061*abs(k)))
        sway(r, drops, p, 19, 8)
    return r, r.animate(pose, .94, -2)


def foreman_snowman():
    r = model(.255, .31, .31)
    r.crag(B, O, (.311, .311, .279), SNOW)
    r.crag(B, (0, 0, .326), .238, SNOW)
    h = r.bone('boss', B, (.025, 0, .62))
    r.crag(h, O, .203, SNOW)
    eyes(r, h, .179, .083, .039, .04, INK, None)
    r.cone(h, (.177, 0, -.007), (.442, 0, -.043), .052, 0, ORANGE)
    r.fluted(h, [(.236, .12), (.235, .153), (.157, .153), (.148, .26), (.103, .312), (.041, .327)], INK)
    r.ring(h, (0, 0, .181), .155, .022, RUST)
    r.limb(h, (.164, 0, -.082), (.264, 0, -.089), .023, .046, GOLD)
    r.ring(h, (.259, -.043, -.088), .028, .009, SLATE7, (90, 0, 0))
    for z in (.211, .317, .42):
        r.ball(B, (.226, 0, z), .031, INK)
    arms = pair(r, 'stick', 0, .188, .366)
    for s, a in zip(SIDES, arms):
        r.path(a, [O, (.09, s*.157, -.108), (.247, s*.183, .022)], .031, .025, UMBER7)
        r.cone(a, (.192, s*.174, -.023), (.231, s*.254, .049), .023, .011, UMBER7)
    board = r.bone('clipboard', arms[0], (.263, -.189, .05), (0, -21, -22))
    r.boards(board, O, (.053, .304, .386), UMBER3)
    r.box(board, (.033, 0, 0), (.017, .253, .328), PAPER, outline=False)
    r.box(board, (.053, 0, .15), (.035, .126, .065), SLATE7)
    for i in range(3):
        r.box(board, (.049, 0, .045-.058*i), (.012, .174, .016), UMBER7, outline=False)
    r.ball(arms[1], (.256, .19, .134), .12, SNOW)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (6*sin(p), 8*k, 8*cos(p)), (.067*k, 0, .012*sin(2*p)))
        r.pose(h, (0, 7*cos(p*2), -8*cos(p)))
        r.pose(arms[0], (0, -24+59*k if attack else 13*sin(p), 21*k))
        r.pose(arms[1], (0, 26*cos(2*p), -12*sin(p)))
        r.pose(board, (0, 37*k, 0))
    return r, r.animate(pose, 1.4, -9)


def lantern(r, parent, loc):
    b = r.bone('lantern', parent, loc)
    r.ring(b, (0, 0, -.049), .069, .014, GOLD, (90, 0, 0))
    r.capped(b, (0, 0, -.092), (0, 0, -.154), .045, .117, GOLD)
    r.cone(b, (0, 0, -.148), (0, 0, -.307), .081, .081, '#ffd36e', glow=1.5)
    r.capped(b, (0, 0, -.304), (0, 0, -.35), .105, .116, GOLD)
    for s in SIDES:
        r.box(b, (0, s*.084, -.223), (.044, .023, .17), UMBER7)
    return b


def walking_beard():
    r = model(.795, .279, .326)
    feet = pair(r, 'toe', .016, .113, .056, 'root')
    for f in feet:
        r.paw(f, O, (.151, .084, .054), '#d69c71')
        for i in range(3):
            r.ball(f, (.119, (i-1)*.049, 0), .039, '#d69c71', outline=False)
    for s in SIDES:
        r.ball(B, (.177, s*.104, .168), (.019, .06, .021), '#8cdcff', (s*19,0,0), glow=2.1)
    grey = '#a0a5b4'
    r.mane(B, (-.028, 0, -.171), (.196, .282, .221), grey)
    for i in (-1, 0, 1):
        r.cone(B, (-.109, i*.129, -.133), (-.069, i*.083, -.602+.082*abs(i)), .132, .012, grey)
    locks = []
    for i in range(-2, 3):
        b = r.bone(f'braid{i}', B, (.084, .114*i, -.088))
        length = .617-.072*abs(i)
        r.path(b, [O, (.074, 0, -.214), (.047, -.031*i, -.38), (.144, -.041*i, -length)],
               .112, .018, grey if i%2 else '#c6cad1')
        r.ring(b, (.06, -.031*i, -.356), .058, .018, GOLD)
        locks.append(b)
    for s in SIDES:
        r.path(B, [(.21, 0, -.024), (.247, s*.15, -.046), (.186, s*.317, -.074),
                   (.184, s*.397, .045)], .081, .016, SNOW)
    r.path(B, [(0, -.165, -.111), (.038, -.338, -.233), (.166, -.411, -.117)], .082, .039, grey)
    lamp = lantern(r, B, (.164, -.416, -.104))

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=5)
        for i, b in enumerate(locks):
            r.pose(b, (7*sin(p, .13*i), 12*sin(p, -.11*i)-53*k, 8*cos(p, .16*i)))
        r.pose(lamp, (8*sin(p), 24*cos(p, -.12), 0))
    return r, r.animate(pose, .94, -16)


def tag_fifteen():
    r = model(.471)
    feet = pair(r, 'boot', 0, .13, .112, 'root')
    boots(r, feet)
    r.pleats(B, [(.265, -.201), (.214, -.06), (.225, .153), (.142, .225)], UMBER3)
    r.ring(B, (0, 0, .213), .15, .043, UMBER7)
    r.ball(B, (0, 0, .223), (.137, .137, .021), INK)
    r.bind(B, (.221, 0, -.01), (.04, .044, .344), UMBER7)
    r.box(B, (.207, -.094, .068), (.045, .195, .151), GOLD, (0, 0, -23))
    tag = r.bone('digits', B, (.232, -.104, .068), (0, 0, -23))
    for y, z, w, h in [(-.046, 0, .021, .1), (.014, .025, .02, .055), (.058, -.025, .02, .055),
                       (.036, .048, .064, .017), (.036, 0, .064, .017), (.036, -.048, .064, .017)]:
        r.box(tag, (.006, y, z), (.012, w, h), INK, bevel=0, outline=False)
    cap = r.bone('empty', B, (0, 0, .49))
    helmet(r, cap, O, .218)
    r.ball(cap, (0, 0, -.013), (.19, .19, .034), INK)
    sleeves = pair(r, 'sleeve', 0, .209, .147)
    for s, a in zip(SIDES, sleeves):
        r.limb(a, O, (.136, s*.109, -.186), .096, .083, UMBER3)
        r.box(a, (.089, s*.148, -.118), (.117, .045, .122), UMBER7, (0, -21, 0))
        r.ball(a, (.201, s*.118, -.215), (.111, .078, .083), SLATE7)
        r.ball(a, (.24, s*.073, -.17), .048, SLATE7)
    lamp = lantern(r, sleeves[0], (.263, -.123, -.193))

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k)
        bob(r, cap, p, .042)
        r.pose(sleeves[0], (0, -42-49*k if attack else -21+19*sin(p), 0))
        r.pose(sleeves[1], (0, -22*sin(p), 0))
        r.pose(lamp, (0, 34-28*k if attack else 19+14*cos(p), 0))
    return r, r.animate(pose, 1.15, -12)


def drill_ram():
    r = model(.327, .48, .317)
    trot = quadruped(r, B, .231, .173, .327, .078, SLATE7, INK)
    r.fur(B, (-.109, 0, .116), (.406, .303, .284), SLATE4)
    for i in range(10):
        r.ball(B, (-.114+.27*cos(i/10), .207*sin(i/10), .224+.044*cos(i*3/10)), .141, '#c0d3de', outline=False)
    h = r.bone('drive', B, (.227, 0, .065))
    r.mane(h, (.038, 0, 0), (.207, .244, .225), SLATE7)
    r.muzzle(h, (.171, 0, -.099), (.135, .139, .104), INK)
    eyes(r, h, .211, .097, .02, .045, YELLOW)
    bits = pair(r, 'auger', .035, .236, .12, h)
    for s, b in zip(SIDES, bits):
        r.capped(b, (-.052, 0, 0), (.065, 0, 0), .133, .143, RUST, metal=1)
        r.cone(b, (.06, 0, 0), (.51, 0, 0), .126, 0, SLATE4, metal=1)
        for i in range(21):
            def helix(j):
                d = .139*(1-j/23)
                return (.061+.019*j, d*cos(j/8), d*sin(j/8))
            r.cone(b, helix(i), helix(i+1), .029-.0008*i, .029-.0008*(i+1), SNOW, seg=6, outline=False, metal=1)
    r.cone(B, (.058, 0, .281), (.058, 0, .502), .032, .032, GOLD)
    r.horn(B, (.058, -.04, .512), (.058, .042, .512), .118, .118, GOLD)
    r.ball(B, (.058, -.045, .512), (.098, .018, .098), PAPER, outline=False)
    r.cone(B, (.058, -.068, .512), (.117, -.068, .56), .014, .009, RED, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 32)
        r.pose(B, (4*sin(p), 4+5*k, 0), (.045*k, 0, .035*abs(cos(p))))
        r.pose(h, (0, -5-7*k+4*cos(2*p), 0), (.127*k, 0, 0))
        for s, b in zip(SIDES, bits):
            r.pose(b, (s*360*p, 0, 0))
    return r, r.animate(pose, 1.47, 7)


def snowball_ewe():
    r = model(.444, .435, .41)
    ball = r.bone('roll', B)
    r.crag(ball, O, .438, SNOW)
    for i in range(8):
        r.ball(ball, (.327*cos(i/8), .18*(-1)**i, .327*sin(i/8)), .099, '#c2dcec', outline=False)
    helmet(r, ball, (-.129, -.121, .363), .125, RUST)
    for s in SIDES:
        r.path(ball, [(0, .33*s, .132), (-.044, .46*s, .274), (.031, .53*s, .335)], .024, .012, UMBER7)
        r.cone(ball, (-.044, .46*s, .274), (-.169, .526*s, .318), .019, 0, UMBER7)
    h = r.bone('face', B, (.389, 0, .093))
    r.mane(h, O, (.143, .187, .207), INK)
    eyes(r, h, .119, .077, .035, .056)
    r.ball(h, (.134, 0, -.074), (.035, .056, .031), PINK)
    legs = []
    for s in SIDES:
        r.ball(h, (0, s*.191, .078), (.056, .132, .055), SLATE7, (-s*24, 0, 0))
        r.ball(h, (.026, .069*s, .167), .093, SNOW)
        for j in SIDES:
            l = r.bone(f'kick{s}_{j}', ball, (.126*j, .311*s, .12*j))
            r.limb(l, O, (.08*j, .174*s, .092*j), .048, .038, SLATE7)
            r.ball(l, (.09*j, .198*s, .097*j), .065, INK)
            legs.append(l)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back = max(0, k), max(0, -k)
        wheel(r, ball, p, 2 if attack else 1)
        r.pose(B, (4*sin(p), 18*k, 0), (.2*hit-.1*back, 0, .1*back+.03*abs(cos(2*p))), (1+.08*hit, 1+.08*hit, 1-.1*hit))
        r.pose(h, (8*sin(p), 5*cos(2*p)-14*k, 0), (.03*hit, 0, .03*abs(k)), 1+.12*hit)
        for i, l in enumerate(legs):
            r.pose(l, (29*sin(p, i*.25), 0, 24*cos(p, i*.25)))
    return r, r.animate(pose, 1.27, 11)


def frozen_shift():
    r = model(.209, .405, .476)
    feet = []
    for i in (-1, 0, 1):
        m = r.bone(f'miner{i}', B, (-.065*abs(i)+.087, .289*i, .314), (0, 13, i*19))
        r.bind(m, O, (.221, .206, .314), [RUST, UMBER7, SLATE7][i], bevel=.042)
        r.crag(m, (.026, 0, .221), .122, '#f4c593')
        eyes(r, m, .129, .054, .228, .031, INK, None)
        helmet(r, m, (.019, 0, .284), .141)
        for s in SIDES:
            a = s*(-1)**i
            r.limb(m, (0, s*.096, .081), (.176*a, .11*s, .126*a-.03), .049, .053, UMBER7)
            r.limb(m, (0, .061*s, -.111), (-.11*a, .063*s, -.341), .058, .048, SLATE7)
            f = r.bone(f'boot{i}_{s}', B, (.115-.109*a, .289*i+.067*s, -.115))
            r.box(f, O, (.267, .124, .185), UMBER7, bevel=.036)
            r.box(f, (0, 0, -.073), (.279, .129, .042), INK)
            feet.append((f, a))
    r.bind(B, (0, 0, .391), (.703, 1.014, .807), '#66c4ed', bevel=.066, alpha=.15)
    for s in SIDES:
        r.box(B, (-.263, s*.475, .409), (.131, .053, .765), ICE, alpha=.68)
        r.box(B, (.347, .409*s, .617), (.025, .037, .214), SNOW, (s*21, 0, 0), alpha=.8)
        r.box(B, (0, 0, .398+s*.381), (.675, .966, .047), ICE, bevel=.021, alpha=.34)

    def pose(p, attack):
        k = swing(p) if attack else 0
        if attack:
            topple(r, B, 72*max(0, k)**1.8+13*min(0, k), .33, .26, -.2*max(0, k)**1.8, .209)
        else:
            r.pose(B, (3*sin(p), 0, 0), (0, 0, .018*abs(sin(p))))
        for f, a in feet:
            r.pose(f, (0, 13*a*sin(p), 0) if not attack else O, (.073*a*sin(p), 0, .055*max(0, a*cos(p))) if not attack else O)
    return r, r.animate(pose, 1.27, -16)


def lift_cage():
    r = model(.453, .339, .374)
    legs = pair(r, 'drumstick', 0, .173, .022)
    for s, l in zip(SIDES, legs):
        r.limb(l, O, (-.076, 0, -.183), .098, .069, YELLOW)
        r.cone(l, (-.076, 0, -.183), (.034, 0, -.412), .056, .038, ORANGE)
        for i in range(3):
            r.ring(l, (-.045+.029*i, 0, -.241-.059*i), .051, .012, YELLOW, (0, -26, 0))
        for j in (-1, 0, 1):
            r.limb(l, (.034, 0, -.412), (.252-.06*abs(j), .134*j, -.447), .042, .027, YELLOW)
    for z in (0, .519):
        r.bind(B, (0, 0, z), (.574, .664, .067), RUST, bevel=.016, metal=1)
    r.box(B, (-.045, 0, .256), (.373, .533, .472), INK)
    for s in SIDES:
        for i in range(4):
            r.bind(B, (-.232+i*.156, s*.29, .257), (.042, .047, .493), SLATE4, metal=1)
        for j in SIDES:
            r.box(B, (.239, s*.146, .254), (.036, .038, .532), RUST, (j*29, 0, 0))
        r.box(B, (.245, s*.29, .26), (.059, .048, .526), SLATE7)
        r.rag(B, (.172, s*.143, .223), (.069, .126, .178), '#282f41')
        for j in SIDES:
            r.ball(B, (.214, s*.143+.055*j, .335), .042, '#ffefab', glow=1.6, outline=False)
        r.cone(B, (.204, s*.143, .258), (.364, s*.143, .239), .046, 0, ORANGE)
    pulley = r.bone('pulley', B, (0, 0, .636))
    r.ring(pulley, O, .129, .031, SLATE4, (90, 0, 0))
    for angle in (0, 60, 120):
        r.box(pulley, O, (.254, .039, .026), GOLD, (0, angle, 0))
    r.cone(B, (0, -.091, .636), (0, .091, .636), .046, .046, RUST)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5*sin(p), -6*k, 6*cos(p)), (0, 0, .03*cos(2*p)-.025))
        wheel(r, pulley, p)
        for s, l in zip(SIDES, legs):
            r.pose(l, (0, -74*k if attack and s < 0 else 31*s*sin(p), 0), (0, 0, .088*max(0, s*cos(p))))
    return r, r.animate(pose, 1.5, -13)


def globe_hermit():
    r = model(.192, .423, .426)
    step = scuttle(r, B, 3, .192, .319, .121, ORANGE, .041)
    r.shell(B, (.026, 0, 0), (.293, .258, .144), ORANGE)
    g = r.bone('globe', B, (-.123, 0, .086))
    r.fluted(g, [(.312, .012), (.325, .067), (.284, .093), (.31, .144)], GOLD, metal=1)
    r.box(g, (0, -.299, .081), (.185, .046, .089), PAPER)
    r.ball(g, (0, 0, .378), .388, '#96dcff', alpha=.205)
    r.ball(g, (0, 0, .157), (.294, .294, .067), SNOW)
    for i, (x, y, z) in enumerate([(-.11, .047, .432), (.109, .084, .339), (.05, -.13, .304)]):
        r.box(g, (x, y, (z+.18)/2), (.15, .137, z-.18), PAPER)
        r.capped(g, (x, y, z), (x, y, z+.114), .154, 0, RED, seg=4)
        r.box(g, (x, y-.071, z-.056), (.045, .023, .06), UMBER7, outline=False)
        r.box(g, (x+.076, y, z-.056), (.022, .06, .07), YELLOW, outline=False, glow=1.5)
        r.box(g, (x, y+.069, z-.056), (.06, .022, .07), YELLOW, outline=False, glow=1.5)
    flakes = r.bone('snow', g)
    for i in range(19):
        u = i*.382
        r.ball(flakes, (.231*cos(u), .231*sin(u), .234+.081*(i%6)), .021, SNOW, outline=False)
    r.ball(g, (-.091, -.311, .554), (.042, .026, .089), SNOW, (28, 12, 0), alpha=.79)
    claws = pair(r, 'pincer', .133, .174, .058)
    for s, c in zip(SIDES, claws):
        r.cone(B, (.215, s*.087, .035), (.31, s*.105, .225), .031, .025, ORANGE)
        r.ball(c, (.142, s*.113, 0), (.161, .107, .101), ORANGE)
        r.cone(c, (.189, s*.15, 0), (.392, s*.081, 0), .082, 0, RUST)
        j = r.bone('jaw'+c, c, (.211, s*.063, 0))
        r.cone(j, O, (.18, 0, 0), .052, 0, ORANGE)
    eyes(r, B, .311, .106, .232, .058)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p)
        r.pose(B, (3*sin(p), 0, 5*cos(p)), (.053*k, 0, .023*abs(sin(p))))
        hit, back = max(0, k), max(0, -k)
        r.pose(g, (6*sin(p, -.11), 16*k, 0))
        r.pose(flakes, (0, 0, 360*p*(3 if attack else 1)))
        for s, c in zip(SIDES, claws):
            r.pose(c, (0, -12-30*back+20*hit, s*(34*back-26*hit)), (.05*hit, 0, .05*back), 1+.18*abs(k))
            r.pose('jaw'+c, (0, 0, s*((-14+9*cos(p*2))*(1-abs(k))-42*back+8*hit)))
    return r, r.animate(pose, 1.23, -8)


def pantry_golem():
    r = model(.505, .39, .393)

    def barrel(b, loc, radius):
        x, y, z = loc
        r.fluted(b, [(radius*.83, -.155), (radius, 0), (radius*.83, .155)], UMBER3, loc, n=10, smooth=False)
        for s in SIDES:
            r.ring(b, (x, y, z+s*.101), radius*.906, .024, SLATE7)

    def cabbage(b, loc, size):
        x, y, z = loc
        r.ball(b, loc, size, '#acc95b')
        for i in range(5):
            r.ball(b, (x+.69*size*cos(i/5), y+.69*size*sin(i/5), z-.16*size),
                   (.38*size, .62*size, .84*size), '#669347' if i%2 else '#85b352',
                   (0, 22, i*72), outline=False)

    legs = pair(r, 'keg', 0, .169, .157, 'root')
    arms = pair(r, 'hug', 0, .286, .167)
    for l, a, s in zip(legs, arms, SIDES):
        barrel(l, O, .144)
        cabbage(a, O, .164)
        barrel(a, (.061, s*.114, -.244), .155)
        cabbage(B, (-.077, .151*s, -.057), .192)
    barrel(B, (0, 0, .071), .282)
    r.shroud(B, [(-.218, -.234), (.218, -.234), (.154, .06), (.154, .18), (-.154, .18),
                (-.154, .06)], .041, PAPER, (.281, 0, -.015), (90, 0, 90))
    r.bind(B, (.306, 0, -.114), (.026, .211, .112), '#baa986')
    h = r.bone('sprout', B, (.046, 0, .356))
    cabbage(h, O, .222)
    r.crag(h, (-.019, 0, .166), (.169, .174, .065), SNOW)
    eyes(r, h, .211, .094, .063, .056)
    r.path(h, [(.218, -.061, -.023), (.24, 0, -.051), (.218, .061, -.023)], .012, .012, UMBER7, outline=False)
    links = []
    for i in range(5):
        b = r.bone(f'salami{i}', B, (-.257, -.22+.11*i, .184-.093*cos((i-2)/8)))
        r.ball(b, (0, 0, -.105), (.049, .053, .129), RED)
        r.ring(b, (0, 0, -.18), .041, .011, GOLD)
        links.append(b)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, legs, p, k, roll=8)
        sway(r, links, p, 21)
        r.pose(h, (4*sin(p), 6*cos(2*p), 0))
        for s, a in zip(SIDES, arms):
            r.pose(a, (s*(9-16*k), -44-48*k if attack else 22*s*sin(p), -s*31*k))
    return r, r.animate(pose, 1.48, -9)


def minecart_mammoth():
    r = model(.272, .478, .358)
    r.bind(B, O, (.621, .553, .295), SLATE7, bevel=.056, metal=1)
    r.bind(B, (0, 0, .125), (.694, .621, .072), SLATE4, metal=1)
    wheels = []
    for s in SIDES:
        for j in SIDES:
            w = r.bone(f'wheel{s}_{j}', B, (.195*j, .291*s, -.148))
            r.capped(w, (0, -.052, 0), (0, .052, 0), .123, .123, INK)
            r.gear(w, (0, s*.054, 0), .101, SLATE4, teeth=6, rot=(90, 0, 0))
            r.ball(w, (0, s*.073, 0), .042, GOLD)
            wheels.append(w)
    fur = '#a86543'
    rump = r.bone('wool', B, (-.115, 0, .363))
    r.fur(rump, O, (.393, .369, .336), fur)
    legs = []
    for s in SIDES:
        for j in SIDES:
            l = r.bone(f'foot{s}_{j}', rump, (.182*j, .223*s, -.051))
            r.limb(l, O, (.027, .174*s, -.124), .107, .096, fur)
            r.ball(l, (.037, .202*s, -.158), (.092, .081, .069), UMBER3)
            legs.append(l)
        for i in range(3):
            r.cone(rump, (-.274+.135*i, .207*s, .164), (-.352+.135*i, .304*s, -.029), .088, .008, ICE, seg=5)
    h = r.bone('head', rump, (.336, 0, .118))
    r.mane(h, O, (.242, .279, .274), fur)
    for s in SIDES:
        r.ball(h, (-.083, .265*s, .015), (.096, .138, .191), UMBER7)
        r.path(h, [(.115, s*.144, -.074), (.212, s*.199, -.251), (.362, s*.234, -.241),
                   (.461, s*.245, -.084)], .055, .007, PAPER)
        r.horn(h, (.112, s*.091, .221), (.23, s*.069, .083), .097, .004, UMBER3)
    eyes(r, h, .202, .136, .049, .042)
    trunk = []
    for i, angle in enumerate((0, -13, -28, -52)):
        b = r.bone(f'trunk{i}', trunk[-1] if i else h, (0, 0, -.111) if i else (.214, 0, .003), (0, angle, 0))
        r.limb(b, O, (0, 0, -.111), .093-.01*i, .083-.01*i, fur)
        trunk.append(b)
    r.ring(trunk[-1], (0, 0, -.119), .049, .017, UMBER3)

    def pose(p, attack):
        k = swing(p) if attack else 0
        for w in wheels:
            wheel(r, w, p)
        r.pose(rump, (4*sin(p), 6*k, 0), (.034*k, 0, .028*abs(cos(p))))
        r.pose(h, (0, 20*k+5*sin(2*p), 6*sin(p)))
        for i, l in enumerate(legs):
            r.pose(l, (0, 22*sin(p, i*.5), 0))
        for i, b in enumerate(trunk):
            r.pose(b, (9*sin(p, -.11*i), 11*cos(p, -.1*i)+((58*k-16 if i == 0 else 26*k-4) if attack else 0), 0))
    return r, r.animate(pose, 1.58, 10)


ENEMIES = {
    'pick_penguin': (pick_penguin, 128, 1.6, True),
    'snowling': (snowling, 128, 1.0, True),
    'lamp_mole': (lamp_mole, 128, 1.6, True),
    'sled_seal': (sled_seal, 128, 1.6, True),
    'boots_canary': (boots_canary, 128, 1.6, True),
    'frost_badger': (frost_badger, 128, 1.6, True),
    'mitten_pair': (mitten_pair, 128, 1.6, True),
    'stove_muskox': (stove_muskox, 128, 1.6, True),
    'lunchbox_mimic': (lunchbox_mimic, 128, 1.6, True),
    'skate_hare': (skate_hare, 128, 1.6, True),
    'dynamite_porcupine': (dynamite_porcupine, 128, 1.6, True),
    'long_john_yeti': (long_john_yeti, 128, 1.6, True),
    'chandelier_spider': (chandelier_spider, 128, 1.6, True),
    'foreman_snowman': (foreman_snowman, 128, 1.6, True),
    'walking_beard': (walking_beard, 128, 1.6, True),
    'tag_fifteen': (tag_fifteen, 128, 1.6, True),
    'drill_ram': (drill_ram, 128, 1.6, True),
    'snowball_ewe': (snowball_ewe, 128, 1.6, True),
    'frozen_shift': (frozen_shift, 128, 1.6, True),
    'lift_cage': (lift_cage, 128, 1.6, True),
    'globe_hermit': (globe_hermit, 128, 1.6, True),
    'pantry_golem': (pantry_golem, 128, 1.6, True),
    'minecart_mammoth': (minecart_mammoth, 128, 1.6, True),
}


def shovel_flamingo():
    from patina import PatinaRig, cycle, joint
    from mathutils import Vector

    r = PatinaRig()
    r.shadow(.24, .16)
    r.portrait_yaw = 16
    rose, blush, dark = '#d05a66', '#ffb2a1', '#431c32'
    iron, steel, brass = '#293346', '#94afbc', '#db9a54'
    wool, seam = '#155269', '#6ebbb8'
    r.bone(B)

    # Keel, mantle and overlapping ranks of coverts above the black flight feathers.
    r.sweep(B, [(-.36, 0, .09), (-.25, 0, .045), (-.12, 0, .025), (.03, 0, 0),
                (.16, 0, .002), (.22, 0, .02), (.25, 0, .041)],
            [.012, (.093, .074), (.142, .135), (.158, .157), (.13, .135), .089, .032],
            rose, across=(0, 1, 0), n=24)
    wings = []
    for s in SIDES:
        f = r.bone('wing'+str(s), B, (.11, .073*s, .045))
        wings.append(f)
        for row, (length, width, colors) in enumerate((
            (.51, .048, ['#251c31', '#472039', '#73253b', '#a42a43']),
            (.39, .061, ['#971935', '#bf2941', '#e34b53', '#f8746b']),
            (.29, .052, ['#e6545e', '#fc847e', '#ff9d8b', '#ffb6a2']))):
            for i, c in enumerate(colors):
                z, y = -.103 + .041*i + .026*row, .063 + .016*row - .009*i
                end = -length + .027*i
                r.sweep(f, [(.045, s*.018, .003), (-.038, s*y, z), (end*.52, s*(y+.038), z+.009),
                            (end*.81, s*(y+.02), z+.032), (end, s*(y-.016), z+.011+.014*i)],
                        [.016, (width, .032), (width, .024), (.031, .014), .002], c, across=(0, 0, 1))
        for i in range(4):
            z = .077 - .034*i
            r.sweep(f, [(.075, .009*s, .004), (.03, .057*s, z*.55), (-.047, .101*s, z),
                        (-.134-.017*i, .113*s, z+.01)],
                    [.008, (.035, .031), (.029, .023), .002], ['#ffbba4', '#ff9d8b', '#fc817a', '#f8746b'][i],
                    across=(0, 0, 1))
    neck = r.bone('neck', B, (.172, 0, .015))
    r.sweep(neck, [O, (.085, 0, .002), (.152, 0, .028), (.192, 0, .084),
                   (.194, 0, .141), (.166, 0, .201), (.081, 0, .29)],
            [.101, .083, .071, .059, .053, .049, .046], '#ed7375', n=18)
    throat = r.bone('throat', neck, (.081, 0, .29))
    r.sweep(throat, [(.009, 0, -.01), (-.044, 0, .05), (-.09, 0, .127), (-.102, 0, .197),
                     (-.09, 0, .264), (-.051, 0, .316), (.012, 0, .346)],
            [.047, .044, .041, .04, .044, .056, .07], '#ff9b94', n=20)
    # A scarf over the flexion point, with a striped, frayed end.
    for i in range(3):
        q = -.029 + i*.027
        r.ring(neck, (.101-q, 0, .271+q), .057, .025, wool, (0, -43, 0))
    r.ring(neck, (.086, 0, .287), .079, .006, seam, (0, -43, 0))
    tails = []
    for s in SIDES:
        t = r.bone('scarf'+str(s), neck, (.105, s*.064, .268))
        tails.append(t)
        r.ball(t, O, .036, wool)
        length = .253 if s < 0 else .19
        for a, b, color in [(0, .72, wool), (.72, .79, seam), (.79, .88, wool), (.88, .94, seam), (.94, 1, wool)]:
            def edge(u):
                return [(-length*u, s*(.06*u+y), -.105*u+z+.019*sin(u)) for y, z in
                        [(-.012, -.034), (.012, -.034), (.012, .034), (-.012, .034)]]
            r.loft(t, [edge(a+(b-a)*i/6) for i in range(7)], color)
        for j in range(4):
            r.cone(t, (-length, s*.06, -.134+.019*j), (-length-.04, s*.06, -.15+.02*j), .01, .003, wool)
    head = r.bone('head', throat, (.008, 0, .344))
    r.ball(head, (-.015, 0, .01), (.113, .09, .1), blush)
    r.sweep(head, [(-.047, 0, -.016), (.038, 0, .005), (.099, 0, -.007), (.147, 0, -.048), (.157, 0, -.087)],
            [.067, (.086, .074), (.067, .055), .046, .044], '#e6c6a9', across=(0, 1, 0))
    for s in SIDES:
        r.ball(head, (.041, s*.074, .022), (.056, .023, .034), dark, (0, 18, 0))
        r.ball(head, (.056, s*.092, .021), .017, '#ffb448', glow=1.6)
        r.ball(head, (.061, s*.106, .021), .009, '#1b0e1c')
        r.sweep(head, [(-.076, s*.068, .069), (.01, s*.088, .067), (.089, s*.073, .038)],
                [.003, .023, .008], rose)
        r.sweep(head, [(.014, s*.072, .065), (-.103, s*.069, .086), (-.165, s*.059, .067)],
                [.021, (.036, .015), .001], rose, across=(0, 0, 1))
        r.ball(head, (.116, s*.05, -.018), (.031, .011, .009), dark, (0, 38, 0))

    # The bill curves into a forged, dished scoop. Raised ribs converge at the socket.
    r.cone(head, (.136, 0, -.046), (.184, 0, -.118), .058, .042, iron, metal=.8)
    r.cone(head, (.151, 0, -.067), (.16, 0, -.081), .06, .058, brass, metal=1)
    blade = r.bone('scoop', head, (.165, 0, -.089), (0, 56, 0))

    def shovel(u, v, dz=0):
        width = .048+.101*min(1, u*2.35)
        return (.273*u, v*width, -.034*sin(.5*u)+.037*v*v*sin(.5*u)+dz)

    for a, b, c in [(0, .85, '#71899d'), (.85, 1, '#e1f4fa')]:
        rings = []
        for i in range(11):
            u = a + (b-a)*i/10
            rings.append([shovel(u, j/8, .009) for j in range(-8, 9)] +
                         [shovel(u, j/8, -.009) for j in range(8, -9, -1)])
        r.loft(blade, rings, c, metal=.85, bevel=.002)
    for v in (-1, -.55, 0, .55, 1):
        r.sweep(blade, [shovel(j/10, v, .01) for j in range(9)], [.013]*8+[.004], steel, metal=1)
        r.ball(blade, shovel(.89, v, .011), .008, iron, metal=1)

    legs = []
    for s in SIDES:
        upper, shin, foot = [r.bone(k+str(s)) for k in ('leg', 'shin', 'foot')]
        legs.append((upper, shin, foot))
        r.sweep(upper, [O, (0, 0, -.1), (0, 0, -.151), (0, 0, -.29), (0, 0, -.32)],
                [.061, .044, .022, .019, .032], rose)
        r.sweep(shin, [O, (0, 0, -.086), (0, 0, -.256), (0, 0, -.31)],
                [.032, .019, .015, .023], '#ca6362')
        r.ball(shin, O, (.043, .04, .055), '#448bbb')
        for j in range(4):
            y = s*(.01+.009*j)
            r.cone(shin, (.021-.013*j, y, -.043), (-.008-.022*j, y, .046+.013*j),
                   .023, .002, '#90e1ff', seg=5, smooth=False)
        r.plate(foot, [(-.026, -.021), (.11, -.061), (.128, 0), (.11, .061), (-.026, .021)],
                .014, '#a33832', loc=(0, 0, -.012), bevel=.006)
        for j in (-1, 0, 1):
            r.sweep(foot, [O, (.05, j*.026, -.003), (.119, j*.058, -.012), (.147-.02*abs(j), j*.061, -.022)],
                    [.021, .015, .01, .002], '#e67951')

    def pose(p, attack):
        # Tuck, drive the edge down, then lift the load as the wings open to balance it.
        def key(*values):
            return cycle(p, values) if attack else 0
        walk = 0 if attack else 1
        pitch = 3*sin(2*p)*walk + key(0, -4, -10, -5, 7, 14, 8, 1)
        center = (-.11+key(0, -.016, -.04, -.04, 0, .018, .022, .01),
                  .023*cos(p)*walk, .608+(.061-.019*cos(2*p))*walk+key(0, -.02, -.041, -.05, -.056, -.002, .018, .032))
        r.pose(B, (0, pitch, 0), center)
        for s, (upper, shin, foot) in zip(SIDES, legs):
            q = (p + (.5 if s > 0 else 0)) % 1
            x = cycle(q, [.231, .135, .039, -.057, -.153, -.231, -.13, .121])*walk
            lift = cycle(q, [0, 0, 0, 0, 0, .064, .143, .091])*walk
            hip = r.bones[B].matrix_basis @ Vector((.058, s*.064, -.061))
            ankle = (x-.05+.066*s*attack, s*.072, .024+lift)
            knee = joint(hip, ankle, .32, .31, -1)
            r.span(upper, hip, knee, .32)
            r.span(shin, knee, ankle, .31)
            r.pose(foot, (0, cycle(q, [0, 0, 0, 0, 0, 26, 34, 8])*walk, 9*s), ankle)
        r.pose(neck, (0, 6*sin(2*p, -.15)*walk+key(0, -8, -12, 4, 43, 65, 26, 6), 0))
        r.pose(throat, (0, -4*sin(2*p, -.28)*walk+key(0, 6, 12, 26, 48, 55, 22, 5), 0))
        r.pose(head, (0, -pitch+key(0, -2, -15, -12, -55, -123, -74, -49), 5*sin(p)))
        for s, wing, tail in zip(SIDES, wings, tails):
            r.pose(wing, (s*(4*sin(2*p, -.17)+key(0, 8, 10, 11, 24, 33, 22, 8)), 3*sin(2*p), -s*key(0, 2, 4, 5, 17, 26, 12, 4)))
            r.pose(tail, (8*sin(p), 12*sin(2*p, .08*s)-key(0, 3, 5, 10, 16, 37, 46, 22), 6*cos(p)))
    return r, pose


def bottle_dachshund():
    r = model(.2, .5, .24)
    trot = quadruped(r, B, .3, .13, .17, .055, '#a82230', INK)
    r.rag(B, (0, 0, .1), (.47, .22, .15), RED)
    for i in range(-3, 4):
        r.ring(B, (i*.1, 0, .1), .17-.004*i*i, .022, '#ef6a68', (0, 90, 0))
    r.cone(B, (-.42, 0, .12), (-.53, 0, .15), .09, .075, RED)
    plug = r.bone('plug', B, (-.53, 0, .15))
    r.capped(plug, O, (-.08, 0, .02), .095, .095, INK)
    r.ring(plug, (-.13, 0, .05), .05, .018, SNOW, (90, 0, 0))
    head = r.bone('head', B, (.42, 0, .22))
    r.mane(head, (.02, 0, .04), (.16, .14, .14), RED)
    r.cone(head, (.08, 0, .01), (.32, 0, -.02), .1, .06, '#ef6a68')
    r.ball(head, (.33, 0, 0), .055, INK)
    eyes(r, head, .12, .085, .1, .055, SNOW)
    ears = pair(r, 'ear', 0, .13, .1, head)
    for s, e in zip(SIDES, ears):
        r.ball(e, (0, s*.03, -.12), (.08, .035, .16), '#a82230')
    steam = [r.bone(f'steam{i}', plug, (-.05, 0, .1)) for i in range(3)]
    for b in steam:
        r.ball(b, O, .075, SNOW, alpha=.6)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p)
        r.pose(B, (3*sin(p), 5*k, 5*sin(p)), (.07*k, 0, .025*abs(sin(p))), (1+.03*sin(2*p), 1, 1-.05*sin(2*p)))
        r.pose(head, (0, 6*sin(2*p)-16*max(0, -k)+14*max(0, k), 0))
        r.pose(plug, (0, 0, 22*sin(2*p)))
        for s, e in zip(SIDES, ears):
            r.pose(e, (s*(12+12*sin(2*p, -.15)), 0, 0))
        for i, b in enumerate(steam):
            q = (p+i/3) % 1
            r.pose(b, loc=(-.12*q, .03*sin(q), .28*q), scale=max(.02, sin(q/2)))
    return r, r.animate(pose, .84, 16)


def sleeping_bag_slug():
    r = model(0, .5, .27)
    segs = [r.bone(f'seg{i}', B, (-.36+.18*i, 0, 0)) for i in range(5)]
    for i, b in enumerate(segs):
        w = (.15, .22, .245, .24, .22)[i]
        # A padded baffle with a raised welt and a row of stitches over the crown.
        r.sweep(b, [(x,0,.91*w) for x in (-.144,-.099,-.064,0,.064,.099,.144)],
                [(w*q,.89*w*q) for q in (.52,.84,.96,1,.96,.84,.52)],
                ('#2c5fa8', '#3d7fd0')[i % 2], across=(0,1,0), n=24)
        def seam(t):
            return (.084, w*.92*sin(t), w*(.91+.82*cos(t)))
        r.path(b, [seam(j/32) for j in range(-13,14)], .012,.012, '#163056')
        for j in range(-6,7):
            r.limb(b, seam(j/20), seam(j/20+.022), .013,.013, '#a8bdd7')
    r.ring(segs[4], (.06, 0, .22), .19, .05, SNOW, (0, 78, 0))
    for i, b in enumerate(segs[:4]):
        w = (.15, .22, .245, .24)[i]
        r.box(b, (0, -w*.55, w*1.55), (.19, .035, .03), GOLD, outline=False)
    neck = r.bone('neck', segs[4], (.06, 0, .22))
    r.limb(neck, O, (.12, 0, .17), .16, .15, YELLOW)
    r.shell(neck, (.17, 0, .24), (.18, .17, .16), YELLOW)
    mouth(r, neck, (.345, 0, .2), .05, .035)
    for s in SIDES:
        r.cone(neck, (.2, s*.09, .34), (.26, s*.13, .5), .03, .026, YELLOW)
        r.ball(neck, (.27, s*.13, .53), .07, INK)
        r.ball(neck, (.332, s*.14, .517), (.012,.037,.014), '#ffb449', glow=1.2)
        r.ball(neck, (.265, s*.13, .555), (.08, .08, .055), '#d9a520')
    cap = r.bone('cap', neck, (.1, 0, .37))
    r.pleats(cap, [(.14, 0), (.14, .05)], SNOW)
    r.cone(cap, (0, 0, .04), (-.1, 0, .22), .12, .06, RED)
    tip = r.bone('tip', cap, (-.1, 0, .22))
    r.cone(tip, O, (-.2, 0, -.06), .06, .02, RED)
    r.ball(tip, (-.22, 0, -.07), .06, SNOW)

    def pose(p, attack):
        k = swing(p) if attack else 0
        for i, b in enumerate(segs):
            q = p-i*.17
            r.pose(b, (0, 0, 0), (.035*cos(q)+(.05*k if i > 1 else 0), 0, .035*max(0, sin(q))), (1-.09*sin(q), 1, 1+.09*sin(q)))
        r.pose(neck, (5*sin(p), 5*cos(p)+28*k, 0))
        r.pose(cap, (0, 0, 0))
        r.pose(tip, (12*sin(p, -.2), 14*cos(p, -.2)-22*k, 0))
    return r, r.animate(pose, .9, 9)


ENEMIES.update({
    'shovel_flamingo': (shovel_flamingo, 128, 1.6, True),
    'bottle_dachshund': (bottle_dachshund, 128, 1.6, True),
    'sleeping_bag_slug': (sleeping_bag_slug, 128, 1.6, True),
})

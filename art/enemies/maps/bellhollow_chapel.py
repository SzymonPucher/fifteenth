"""Bellhollow Chapel. Anyone can join the choir."""
from carving import CarvedRig, eyes, mouth
from enemies import sin, cos, swing, INK
from bodies import waddle, hop, scuttle, flap, bob

B, O, S = 'body', (0, 0, 0), (-1, 1)
F, SIDE = (0, 90, 0), (90, 0, 0)
W, IV, G, V, L = '#fff9ee', '#ffe4a3', '#ffbc38', '#853dbe', '#df91ff'
RED, P, WOOD, OAK, BLACK = '#da2242', '#ff7793', '#b36230', '#643122', '#343045'
GREY, BLUE, GREEN = '#a4b4c6', '#56deff', '#389e89'
ENEMIES = {}


def enemy(fn):
    small = fn.__name__ in ('church_mouse', 'loose_skull')
    flies = fn.__name__ in ('bell_bat', 'moth_deacon', 'cassock_crow')
    ENEMIES[fn.__name__] = (fn, 128, 1.0 if small else 1.6, not flies)
    return fn


def model(z, x=.3, y=.27, line=.013):
    r = CarvedRig()
    r.shadow(x, y)
    r.bone(B, loc=(0, 0, z))
    return r


def pair(r, name, x, y, z, parent=B):
    return [r.bone(name+str(s), parent, (x, y*s, z)) for s in S]


def song(r, b, pos, w, h):
    m = r.bone('mouth'+b, b, pos)
    mouth(r, m, O, w, h)
    r.ball(m, (.034, 0, -.45*h), (.009, w*.56, .28*h), P, outline=False)

    def sing(p, k=0):
        r.pose(m, scale=(1, 1+.17*k, .82+.29*cos(2*p)+.28*k))
    return sing


def book(r, b, size):
    for s in S:
        for x, c, f in ((0, RED, 1), (-.026, IV, .9)):
            r.box(b, (x, s*.48*size, 0), (.032, size*f, 1.32*size*f), c,
                  (0, 0, 22*s), bevel=.006, outline=c == RED)
    r.box(b, (.037, 0, 0), (.03, .028, 1.35*size), G, outline=False)


@enemy
def pew_crawler():
    r = model(.24, .54, .31)
    r.boards(B, O, (1.03, .49, .1), WOOD)
    r.boards(B, (0, .22, .21), (1, .075, .44), OAK, (-10, 0, 0))
    r.bind(B, (0, .265, .43), (1.09, .11, .073), WOOD)
    r.box(B, (0, .115, .145), (.52, .06, .06), G)
    h = r.bone('hymn', B, (0, .15, .26), (0, 0, -90))
    book(r, h, .16)
    legs = []
    for s in S:
        r.shroud(B, [(-.03, -.25), (.17, -.24), (.22, -.14), (.49, -.09),
                    (.49, .22), (.37, .25), (-.03, .24)], .093, WOOD, (.49*s, 0, 0), (0, -90, 0))
        r.ball(B, (.49*s, .2, .47), .068, G)
        for i in range(5):
            f = r.bone(f'foot{s}_{i}', B, (.21*(i-2), .18*s, -.03))
            r.capped(f, O, (0, s*.1, -.17), .068, .034, OAK)
            r.ball(f, (.025, .1*s, -.165), (.075, .052, .045), WOOD)
            legs.append((f, i, s))
        r.ball(B, (.545, s*.097, .129), (.022, .051, .041), L, glow=1.6)
        r.box(B, (.56, s*.097, .186), (.04, .16, .046), OAK, (s*23, 0, 0))
    sing = song(r, B, (.546, 0, .044), .086, .049)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (4*sin(p), 23*k, 0), (0, 0, .021*abs(cos(p))+.19*abs(k)))
        for f, i, s in legs:
            q = p+i*.29+s*.25
            r.pose(f, (0, 27*sin(q), 0), (0, 0, .052*max(0, cos(q))))
        sing(p, k)
    return r, r.animate(pose, 1.55, 9)


@enemy
def church_mouse():
    r = model(.27, .16, .16, .009)
    feet = pair(r, 'toe', 0, .073, .034, 'root')
    for f in feet:
        r.ball(f, (.025, 0, 0), (.083, .044, .034), P)
    r.robe(B, (0, 0, -.21), O, .155, .083, RED)
    t = r.bone('tail', B, (-.1, 0, -.15))
    r.path(t, [O, (-.14, 0, -.05), (-.23, .04, .02), (-.22, .05, .115)], .019, .01, P)
    for i in range(10):
        r.ball(B, (.117*cos(i/10), .117*sin(i/10), .009), .05, W, outline=False)
    r.mane(B, (0, 0, .158), .159, GREY)
    for s in S:
        r.ball(B, (-.033, .148*s, .268), (.055, .115, .119), GREY)
        r.ball(B, (.004, .154*s, .27), (.027, .087, .088), P, outline=False)
    r.cone(B, (.09, 0, .152), (.213, 0, .17), .091, .022, GREY, outline=False)
    r.ball(B, (.219, 0, .17), .032, P)
    eyes(r, B, .126, .069, .208, .029, INK, None)
    sing = song(r, B, (.15, 0, .087), .045, .05)
    h = r.bone('book', B, (.12, 0, -.036))
    book(r, r.bone('pages', h, (.072, 0, 0), (0, -24, 0)), .132)
    for s in S:
        r.limb(h, (-.074, s*.103, 0), (.041, s*.125, 0), .039, .03, GREY)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .069, .042)
        r.pose(h, (0, 11*sin(p)+64*k, 0), (.09*k, 0, .032*abs(k)))
        r.pose(t, (0, 12*cos(p), 33*sin(p)))
        sing(p, k)
    return r, r.animate(pose, .67, -17)


def flame(r, b, pos, size):
    f = r.bone('fire'+b, b, pos)
    r.ball(f, (0, 0, size), (size, size, size*1.35), '#ff8124', glow=1.3)
    r.cone(f, (0, 0, size), (-.48*size, 0, 3.2*size), size, 0, '#ff9628', glow=1.4)
    r.ball(f, (.52*size, -.44*size, .86*size), (.49*size, .49*size, size), '#ffea64', glow=1.8, outline=False)
    return f


@enemy
def candle_acolyte():
    r = model(.43)
    feet = pair(r, 'shoe', 0, .116, .054, 'root')
    for f in feet:
        r.ball(f, (.035, 0, 0), (.135, .077, .054), BLACK)
    r.robe(B, (0, 0, -.35), O, .266, .137, RED)
    r.ring(B, (0, 0, -.307), .249, .017, G)
    r.robe(B, (0, 0, -.109), (0, 0, .117), .236, .16, W)
    for i in range(12):
        r.ball(B, (.21*cos(i/12), .21*sin(i/12), -.106), .055, W, outline=False)
    h = r.bone('wax', B, (0, 0, .1))
    r.cone(h, O, (0, 0, .443), .157, .163, W)
    r.ring(h, (0, 0, .441), .143, .033, IV)
    for i in range(9):
        r.ball(h, (.15*cos(i/9), .15*sin(i/9), .414), (.033, .033, .05+.104*(i%3)/2), IV, outline=False)
    for s in S:
        r.box(h, (.145, s*.075, .248), (.024, .077, .024), INK, (-12*s, 0, 25*s), outline=False)
        r.limb(B, (0, s*.15, .05), (.11, s*.25, -.066), .083, .069, W)
    sing = song(r, h, (.159, 0, .138), .048, .058)
    f = flame(r, h, (0, 0, .46), .09)
    a = r.bone('snuffer', B, (.12, -.245, -.052))
    r.limb(a, (-.067, 0, -.107), (.224, 0, .325), .022, .021, G)
    r.capped(a, (.224, 0, .133), (.224, 0, .33), .105, .021, G, metal=.7)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .048, .025, 3)
        r.pose(h, (0, 27*k, 0))
        r.pose(f, (14*sin(p), 12*cos(p)+37*k, 0), scale=(1, 1, 1+.14*sin(2*p)+.5*k))
        r.pose(a, (0, 17*sin(p)-25*k, 0))
        sing(p, k)
    return r, r.animate(pose, 1.18, -7)


@enemy
def bell_bat():
    r = model(.74, .19, .16)
    r.fluted(B, [(.261, -.198), (.26, -.15), (.195, -.09), (.157, .137), (.096, .196)], GREEN, metal=.5)
    r.ring(B, (0, 0, -.165), .248, .027, G)
    wings = pair(r, 'wing', 0, .123, .065)
    for s, w in zip(S, wings):
        r.horn(B, (0, .089*s, .152), (-.044, .205*s, .387), .087, .006, GREEN)
        r.ball(B, (.047, .134*s, .226), (.029, .04, .076), P, (-26*s, 0, 0))
        pts = [(0, 0), (.166, .197), (.337, .222), (.61, -.051), (.435, -.013),
               (.344, -.162), (.226, -.101), (.147, -.231), (0, -.15)]
        r.fin(w, [(x*s, y) for x, y in pts], .04, V, rot=(90, 0, 90))
        for y, z in (pts[3], pts[5], pts[7], pts[0]):
            r.cone(w, (.018, .308*s, .194), (.018, y*s, z), .026, .009, L)
    eyes(r, B, .142, .095, .056, .054, IV)
    sing = song(r, B, (.187, 0, -.045), .064, .059)
    c = r.bone('clapper', B, (0, 0, -.155))
    r.cone(c, O, (0, 0, -.24), .023, .034, G)
    r.ball(c, (0, 0, -.24), .077, G)

    def pose(p, attack):
        bob(r, B, p+.25, .079)
        flap(r, wings, p, 44)
        r.pose(c, (17*cos(p), 56*sin(p-.1), 0))
        sing(p)
    return r, r.animate(pose, .7, -15)


def skull(r, b, a):
    return r.skull(b, O, a, IV, L)


@enemy
def loose_skull():
    r = model(0, .235, .22, .009)
    h = r.bone('head', B, (0, 0, .306))
    j = skull(r, h, .243)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r, B, p, .114, .109*k)
        r.pose(h, (7*sin(p), 15*k, 0))
        r.pose(j, (0, 17-17*k if attack else 12+12*cos(p), 0))
    return r, r.animate(pose, 1.2, -14)


@enemy
def coffin_hound():
    r = model(.385, .55, .215)
    shape = [(-.42, -.115), (.157, -.212), (.36, -.115), (.36, .115), (.157, .212), (-.42, .115)]
    wood = '#5a5676'
    shape = [(x, y*1.24) for x, y in shape]
    r.shroud(B, shape, .25, wood)
    lid = r.bone('lid', B, (-.41, 0, .119))
    r.shroud(lid, shape, .062, '#8a4b35', (.41, 0, .012))
    r.plate(lid, [(x*.9, y*.82) for x, y in shape], .022, '#6e6a8e', (.41, 0, .052))
    r.box(lid, (.5, 0, .07), (.34, .06, .03), G)
    r.box(lid, (.58, 0, .07), (.06, .22, .03), G)
    h = r.bone('muzzle', B, (.345, 0, .13))
    r.crag(h, O, (.19, .2, .19), IV)
    r.cone(h, (.07, 0, 0), (.335, 0, -.048), .125, .07, IV)
    r.ball(h, (.345, 0, -.03), .056, INK)
    for s in S:
        r.sweep(h, [(.03,.161*s,.115),(.139,.15*s,.093),(.221,.063*s,.009)],
                [.007,.026,.004],IV)
    j = r.bone('mandible', h, (.052, 0, -.087))
    r.limb(j, O, (.25, 0, -.036), .062, .042, IV)
    legs = []
    for s in S:
        r.horn(h, (-.055, s*.115, .1), (-.19, s*.17, .32), .088, .008, BLACK)
        r.ball(h, (.11, s*.14, .05), .074, INK)
        r.ball(h, (.155, s*.18, .058), .038, L, glow=1.8)
        for i in range(3):
            r.cone(h, (.166+i*.045, s*.046, -.083), (.167+i*.045, s*.046, -.153), .024, 0, W)
        for e in S:
            x = .189*e
            r.path(B, [(x-.075, s*.19, .055), (x-.075, s*.265, -.048),
                       (x+.075, s*.265, -.048), (x+.075, s*.19, .055)], .03, .03, G)
            b = r.bone(f'leg{s}_{e}', B, (e*.272, .14*s, -.066))
            r.limb(b, O, (-.082*e, 0, -.163), .066, .053, IV)
            r.limb(b, (-.082*e, 0, -.163), (.018*e, 0, -.285), .04, .038, IV)
            r.paw(b, (.034, 0, -.284), (.075, .043, .035), IV)
            legs.append((b, s*e))
    t = r.bone('rope', B, (-.396, 0, 0))
    r.path(t, [O, (-.12, 0, .031), (-.196, 0, .19), (-.269, 0, .215)], .031, .022, G)
    r.ball(t, (-.253, 0, .214), .044, G)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose(B, (0, 6*sin(2*p)*still+7*back-6*hit, 0), (.1*hit-.1*back, 0, .043*abs(cos(p))*still-.03*back+.12*hit))
        for b, s in legs:
            r.pose(b, (0, -s*37*sin(p)*still, 0), (0, 0, .067*max(0, s*cos(p))*still))
        r.pose(lid, (0, -26*max(0, cos(2*p-.09))*still-46*back-12*hit, 0))
        r.pose(t, (0, 18*sin(p), 37*cos(p)))
        r.pose(h, (0, -14*still-22*back+14*hit, 0), (.09*hit-.03*back, 0, 0), 1+.1*abs(k))
        r.pose(j, (0, (17+14*cos(2*p))*still+46*back+1*hit, 0))
    return r, r.animate(pose, .67, 16)


@enemy
def late_echo():
    r = model(.64, .31, .155)
    ghosts = []
    for i, c in enumerate(('#fff2ff', '#d090ff', '#994aff')):
        b = r.bone(str(i), B)
        mist = dict(alpha=.74-.11*i, glow=1.1)
        r.rag(b, (0, 0, .232), (.139, .149, .207), c, **mist)
        r.pleats(b, [(.018, -.436), (.109, -.264), (.139, -.094), (.192, .02), (.079, .102)], c, **mist)
        for s in S:
            r.path(b, [(0, .149*s, .012), (.069, s*.218, -.132),
                       (.238, .223*s, -.057)], .054, .029, c, **mist)
            r.ball(b, (.112, s*.067, .293), (.029, .027, .048), BLACK, outline=False)
        ghosts.append((b, song(r, b, (.133, 0, .187), .063, .083)))

    def pose(p, attack):
        k = swing(p) if attack else 0
        gap = 1-max(0, k)
        for i, (b, sing) in enumerate(ghosts):
            q = p-.156*i
            r.pose(b, (7*sin(q)*gap, 9*sin(q)*gap+13*k, 0),
                   (.221*(1-i)*gap+.19*k, .105*(i-1)*gap, .087*cos(q)*gap))
            sing(q, k)
    return r, r.animate(pose, 1.4, -18)


@enemy
def stilt_mourner():
    r = model(.635, .28, .194)
    legs = pair(r, 'stilt', 0, .093, 0)
    for f in legs:
        r.cone(f, O, (0, 0, -.61), .041, .023, WOOD)
        r.box(f, (.032, 0, -.105), (.167, .078, .053), G)
        r.ball(f, (0, 0, -.607), .033, G)
    r.pleats(B, [(.166, -.056), (.089, .096), (.155, .235), (.049, .269)], BLACK)
    for s in S:
        r.cone(B, (-.061, s*.064, .052), (-.221, s*.099, -.257), .103, .01, INK)
    r.box(B, (.109, 0, .18), (.055, .095, .165), W, (0, 11, 0))
    r.ball(B, (0, 0, .354), (.115, .128, .148), IV)
    eyes(r, B, .106, .052, .39, .027, INK, None)
    sing = song(r, B, (.108, 0, .308), .046, .054)
    r.robe(B, (0, 0, .24), (0, 0, .502), .209, .108, BLACK, alpha=.23)
    u = r.bone('umbrella', B, (.073, .229, .119), (0, -17, 0))
    r.limb(B, (0, .115, .206), (.073, .229, .119), .05, .039, W)
    r.cone(u, O, (0, 0, .712), .019, .017, G)
    r.pleats(u, [(.384, .464), (.283, .578), (.107, .638), (.027, .657)], BLACK, n=8)
    for i in range(8):
        r.ball(u, (.381*cos(i/8), .381*sin(i/8), .465), .023, L)
    a = r.bone('hanky', B, (0, -.121, .197))
    r.limb(a, O, (.211, -.117, .011), .049, .033, BLACK)
    r.shroud(a, [(0, 0), (.166, -.124), (.105, -.14), (.063, -.226), (-.041, -.148)],
            .038, W, (.207, -.122, 0), SIDE)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (6*cos(p), -6*k, 0), (0, -.045*cos(p), -.062*sin(p)**2))
        for s, f in zip(S, legs):
            r.pose(f, (0, -s*26*sin(p)-59*k*(s < 0), 0), (0, 0, .074*max(0, s*cos(p))))
        r.pose(u, (8*cos(p), 9*sin(p), 0))
        r.pose(a, (0, 39*sin(2*p), 0))
        sing(p)
    return r, r.animate(pose, 1.5, 6)


@enemy
def gargoyle_goose():
    r = model(.291, .399, .237)
    feet = pair(r, 'web', -.09, .142, .046, 'root')
    for f in feet:
        r.plate(f, [(-.068, 0), (.144, -.1), (.113, 0), (.144, .1)], .079, GREY)
    r.crag(B, (-.142, 0, .016), (.4, .3, .28), GREY)
    r.horn(B, (-.36, 0, .1), (-.56, 0, .3), .17, .009, GREY)
    n = r.bone('neck', B, (.078, 0, .067))
    r.path(n, [O, (.112, 0, .09), (.157, 0, .346), (.331, 0, .409)], .165, .112, GREY)
    h = r.bone('honk', n, (.341, 0, .411))
    r.crag(h, O, .195, GREY)
    r.ball(h, (.2, 0, .0), (.17, .12, .06), '#e0a94a')
    j = r.bone('bill', h, (.08, 0, -.047))
    r.ball(j, (.125, 0, 0), (.155, .105, .038), '#e0a94a')
    r.limb(j, (.059, 0, .041), (.29, 0, .071), .046, .022, P)
    for s in S:
        r.horn(h, (-.049, .1*s, .12), (-.19, .2*s, .33), .082, .006, BLACK)
        r.ball(h, (.115, .145*s, .06), .056, L, glow=1.7)
        r.box(h, (.115, .155*s, .125), (.15, .06, .042), BLACK, (0, 21, 0))
        r.fin(B, [(0, 0), (-.095, .317), (-.265, .393), (-.449, .191),
                    (-.334, .214), (-.39, .048), (-.241, .103), (-.261, -.066)],
                .07, '#778ba0', (.027, .25*s, .03), (90, 0, -s*16))
        for x, z in ((-.409, .177), (-.349, .061), (-.245, -.022)):
            r.cone(B, (-.08, .3*s, .33), (x+.03, (.3-.28*(x+.108))*s, z+.014), .04, .012, GREY)
        for i in range(3):
            r.ball(B, (-.1-.062*i, .3*s, .34+.031*i), .056, '#94b844', outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=10)
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        if attack:
            r.pose(B, (10*cos(p)*still, 10*hit-9*back, 5*sin(p)*still), (.02*hit-.08*back, 0, .032*abs(cos(p))*still))
        r.pose(n, (0, 11*cos(2*p)*still-32*back+50*hit, 0), (-.05*hit, 0, 0))
        r.pose(h, (0, -9*still+20*back-20*hit, 0), scale=1+.08*abs(k))
        r.pose(j, (0, (21+13*sin(2*p))*still+38*back+4*hit, 0))
    return r, r.animate(pose, .9, 9)


def fingers(r, b, pos, color, size=1):
    hand = r.bone('hand'+b, b, pos)
    r.ball(hand, O, (.052, .081, .085), color)
    for i in range(-1, 3):
        y = (i-.5)*.033
        r.limb(hand, (0, y, .039), (.044, y*1.6, .211-.026*i*i), .021, .014, color, outline=False)
    r.limb(hand, (0, .061, 0), (.065, .112, .073), .033, .018, color)
    r.pose(hand, scale=size)
    return hand


@enemy
def the_listener():
    r = model(.445)
    r.pleats(B, [(.33, -.416), (.29, -.317), (.167, .081), (.293, .199), (.15, .31)], V, n=10)
    r.ring(B, (0, 0, -.376), .317, .024, G)
    h = r.bone('hood', B, (.023, 0, .363))
    r.rag(h, O, (.273, .295, .342), V)
    r.horn(h, (-.078, 0, .167), (-.312, 0, .419), .173, .009, V)
    r.ball(h, (.166, 0, 0), (.138, .246, .299), INK)
    for i, s in enumerate((0, -1, 1)):
        e = r.bone(f'ear{i}', h if not s else B, (.29, 0, 0) if not s else (0, .315*s, .197),
                   (s*-32, 0, s*41))
        r.ball(e, O, (.079, .17, .245), '#e98c75')
        r.ball(e, (.08, -.034, -.153), .093, IV)
        r.path(e, [(.063, -.102, -.096), (.06, -.151, .077), (.059, -.098, .194),
                   (.059, .048, .216), (.059, .143, .143), (.065, .124, .006),
                   (.089, .036, -.139)], .049, .038, '#ffd5ab', outline=False)
        r.ball(e, (.083, -.046, -.016), (.024, .061, .077), OAK, outline=False)
        r.path(e, [(.091, .043, -.079), (.095, .051, .067), (.096, -.043, .096)],
               .032, .021, IV, outline=False)
        if s:
            r.pose(e, scale=.48)
    a = r.bone('reach', B, (0, -.204, .091))
    r.limb(a, O, (.182, -.17, -.091), .104, .083, V)
    r.limb(a, (.182, -.17, -.091), (.329, -.117, .218), .063, .046, IV)
    hand = fingers(r, a, (.329, -.117, .219), IV)
    sing = song(r, B, (.211, 0, .127), .065, .056)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose(B, (6*sin(p)*still, 21*hit-10*back, 0), (.05*k, .038*cos(p), .034*abs(sin(p))))
        r.pose(h, (11*cos(p)*still, 9*k, -14*sin(p)*still))
        r.pose(a, (0, 9*sin(p)*still-34*back+20*hit, -28*back+24*hit), (.04*hit, 0, .03*hit), (1+.35*hit, 1+.12*hit, 1+.12*hit))
        r.pose(hand, (-18, 19*cos(p)*still-20*back+48*hit, 0), scale=1+.45*hit)
        sing(p, k)
    return r, r.animate(pose, 1.4, -19)


@enemy
def lullaby_nurse():
    from patina import PatinaRig, cycle

    r = PatinaRig()
    r.shadow(.3, .24, -.1)
    r.portrait_yaw = -19
    linen, ivory, bone = '#c9c3b4', '#eee5cb', '#c4aa8a'
    veil, blue, midnight = '#363e61', '#415582', '#14162b'
    bronze, gold = '#8f5a32', '#e3b973'
    ebony, cherry = '#311b22', '#743526'
    light = '#60dfff'
    r.bone(B, loc=(-.115, 0, .725))

    # Folds grow towards the hem. A split overskirt and the apron fly independently.
    def cloth(b, rows, color, width=1, pleats=11, rag=0):
        rings = []
        for x, z, depth, breadth, fold, weight in rows:
            rim = []
            for j in range(89):
                t = (j/88-.5)*width
                a = sin(pleats*t+.09*weight) + .36*cos((pleats+3)*t)
                fray = weight*rag*(.45*cos(9*t)+.18*sin(16*t)+.37*cos(23*t))
                rim.append((x+(depth+fold*a)*cos(t), (breadth+fold*a)*sin(t), z+fray))
            if width < 1:
                rim += [(xx-.012, y, zz) for xx, y, zz in reversed(rim)]
            else:
                rim.pop()
            rings.append(rim)
        r.loft(b, rings, color)

    skirt = r.bone('skirt', B)
    apron = r.bone('apron', B)
    cloth(skirt, [(0, .042, .108, .116, .008, 0), (-.025, -.135, .148, .166, .014, 0),
                  (-.073, -.287, .156, .206, .023, .2), (-.165, -.41, .18, .24, .034, .5),
                  (-.25, -.531, .211, .241, .045, 1)], blue, rag=.075)
    streamers = []
    for i in range(9):
        t = .19+i*.078
        d = r.bone('shred'+str(i), skirt, (-.067+.138*cos(t), .19*sin(t), -.25))
        streamers.append(d)
        r.sweep(d, [O, (-.044, .043*sin(t), -.129), (-.152, .091*sin(t), -.219),
                    (-.25-.09*cos(i*.39), .064*sin(t), -.27-.055*sin(i*.27))],
                [(.054, .021), (.091, .043), (.067, .024), .002], [veil, midnight, '#506597'][i % 3],
                across=(0, 1, 0))
    cloth(apron, [(.018, .035, .102, .129, .006, 0), (.027, -.09, .144, .184, .01, 0),
                  (.019, -.26, .159, .218, .013, .2), (-.013, -.391, .176, .237, .017, .8),
                  (-.025, -.446, .176, .252, .019, 1)], linen, .326, 16, .026)
    # Bodice, bib and pectoral, pinched at the waist.
    r.sweep(B, [(0, 0, -.048), (0, 0, .025), (.007, 0, .12), (.018, 0, .199), (.041, 0, .246)],
            [(.143, .095), (.106, .081), (.138, .119), (.185, .091), (.086, .058)],
            veil, across=(0, 1, 0))
    cloth(B, [(.012, .012, .104, .113, .003, 0), (.021, .119, .114, .158, .006, .3),
              (.031, .178, .099, .173, .01, .5), (.029, .204, .072, .186, .012, 1)], ivory, .25, 16)
    r.sweep(B, [(0, 0, -.011), (0, 0, .023), (0, 0, .048)],
            [(.144, .124), (.133, .127), (.133, .127)], ebony, across=(0, 1, 0))
    r.ring(B, (.13, 0, .022), .028, .009, gold, F, metal=1)
    r.cone(B, (.043, 0, .18), (.07, 0, .325), .08, .055, midnight)
    for s in S:
        r.sweep(B, [(.033, .148*s, .204), (.096, .075*s, .153), (.147, .021*s, .117), (.151, 0, .109)],
                [.013, .011, .008, .007], bronze, metal=1)
    r.ball(B, (.152, 0, .098), (.018, .028, .041), gold, metal=1)
    r.ball(B, (.166, 0, .099), (.011, .018, .027), '#419fb3', glow=.8)

    # A pleated linen bonnet, deep hood and a tarnished crescent with a sleeping profile.
    h = r.bone('moon', B, (.058, 0, .391))
    r.ball(h, (-.021, 0, 0), (.162, .191, .212), linen)
    r.ball(h, (.062, 0, -.005), (.125, .183, .2), midnight)
    r.ring(h, (.112, 0, 0), .191, .03, veil, F)
    r.ring(h, (.134, 0, 0), .178, .009, gold, F, metal=.85)
    for radius, offset, c in [(.178, .075, linen), (.199, .045, ivory)]:
        rings = []
        for x, size, wave in [(-.107, .52, .005), (-.046, .86, .007), (.043, 1, .012),
                              (.09, 1.03, .014), (.122+offset*.38, 1.21, .023)]:
            ring = []
            for j in range(128):
                t = j/128
                rad = radius*size+wave*sin(19*t)
                ring.append((x+wave*.88*sin(19*t+.25), rad*cos(t), rad*sin(t)))
            rings.append(ring)
        # Turn the lip back inside the hood, leaving the face open.
        rings += [[(x-.009, y*.963, z*.963) for x, y, z in row] for row in reversed(rings)]
        r.loft(h, rings, c)
    r.ball(h, (.137, 0, 0), (.058, .155, .155), '#283254')
    moon = [(.04, .157), (-.036, .16), (-.106, .123), (-.15, .068), (-.163, .004),
            (-.148, -.069), (-.098, -.129), (-.029, -.162), (.042, -.157), (.103, -.119),
            (.048, -.115), (.014, -.098), (-.01, -.069), (.006, -.055), (-.006, -.042),
            (.012, -.033), (.002, -.022), (.032, -.01), (0, .032), (-.008, .073), (.009, .123)]
    r.plate(h, moon, .064, '#edc07b', (.188, 0, 0), (90, 0, 90), bevel=.009)
    r.sweep(h, [(.198, -.126, .026), (.218, -.086, .036), (.218, -.042, .028), (.226, -.014, .012)],
            [.003, .016, .012, .003], '#654437')
    r.sweep(h, [(.222, -.113, .031), (.231, -.077, .012), (.231, -.048, .012), (.229, -.029, .024)],
            [.002, .008, .008, .002], midnight)
    r.sweep(h, [(.221, -.059, -.043), (.229, -.024, -.049), (.223, .003, -.043)],
            [.001, .006, .002], '#713827')
    for y, z, a in [(-.105, -.056, .019), (-.087, -.079, .008), (-.061, .104, .014), (-.091, .092, .007)]:
        r.ball(h, (.221, y, z), (.004, a, a), '#c79561')
    for y, z, a in [(.067, .041, .018), (.034, .098, .007), (.109, -.012, .006)]:
        for rot in (0, 90):
            r.ball(h, (.195, y, z), (.006, a*.24, a*1.35), '#cbeaff', (rot, 0, 0), glow=1.6)
    ribbons = []
    for s in S:
        b = r.bone('tie'+str(s), h, (-.044, s*.151, -.102))
        r.sweep(b, [O, (-.054, .069*s, -.114), (-.136, .088*s, -.205), (-.261, .066*s, -.31),
                    (-.36, .142*s, -.4)], [(.041, .023), (.06, .016), (.057, .013), (.05, .01), .002],
                linen, across=(0, 0, 1))
        ribbons.append(b)

    # Clasped rings carry the cradle on four stays, all swinging about the line of the wrists.
    arms = r.bone('arms', B, (0, 0, .185))
    c = r.bone('cradle', arms, (.356, 0, -.093))
    for s in S:
        r.sweep(arms, [(0, .129*s, .014), (.032, .17*s, .008), (.061, .206*s, -.019),
                       (.11, .26*s, -.077), (.141, .27*s, -.114), (.198, .28*s, -.122)],
                [.057, .082, .083, .053, .049, .066], blue)
        r.sweep(arms, [(.159, .278*s, -.119), (.197, .28*s, -.119), (.241, .283*s, -.105),
                       (.28, .284*s, -.106)], [.06, .058, .047, .062], ivory)
        r.ring(arms, (.272, .284*s, -.104), .052, .009, bronze, F, metal=.7)
        r.sweep(arms, [(.262, .284*s, -.096), (.317, .287*s, -.084), (.353, .287*s, -.077)],
                [.035, .028, .033], bone)
        for j in range(4):
            y = s*(.263+.016*j)
            r.sweep(arms, [(.336, y, -.062), (.37, y, -.066), (.383, y, -.084), (.378, y, -.112)],
                    [.013, .011, .009, .004], ivory)
        r.ring(c, (0, s*.284, -.041), .05, .011, gold, SIDE, metal=1)
        for sign in S:
            r.cone(c, (sign*.024, s*.284, -.077), (sign*.137, s*.27, -.274), .008, .01, gold, metal=.95)
            r.ball(c, (sign*.137, s*.27, -.261), .022, gold, metal=.9)
        end = [(-.153, -.269), (-.104, -.228), (-.056, -.239), (0, -.206),
               (.056, -.239), (.104, -.228), (.153, -.269), (.102, -.401),
               (.17, -.394), (.144, -.424), (0, -.457), (-.144, -.424), (-.17, -.394), (-.102, -.401)]
        r.plate(c, end, .039, cherry, loc=(0, .267*s, 0), rot=SIDE, bevel=.008)
        r.sweep(c, [(-.172, .269*s, -.394), (-.114, .269*s, -.426), (0, .269*s, -.449),
                    (.114, .269*s, -.426), (.172, .269*s, -.394)], [.006, .016, .018, .016, .006], bronze, metal=1)
        r.ring(c, (0, .286*s, -.313), .06, .01, gold, SIDE, metal=1)
        r.ball(c, (0, .289*s, -.313), (.032, .012, .032), light, glow=1.3)
        r.box(c, (.124*s, 0, -.341), (.022, .52, .126), ebony, (0, s*19, 0), bevel=.006)
        for j in range(-3, 4):
            r.box(c, (.137*s, .074*j, -.34), (.024, .061, .125), cherry, (0, s*19, 0), bevel=.009)
            r.ball(c, (.151*s, .074*j, -.342), (.012, .008, .026), gold, metal=.8)
        for x, z, col in [(.109, -.402, bronze), (.15, -.279, gold)]:
            r.box(c, (x*s, 0, z), (.033, .555, .027), col, bevel=.008, metal=.85)
    r.box(c, (0, 0, -.397), (.212, .522, .041), ebony)
    r.ball(c, (0, 0, -.362), (.112, .247, .044), '#305f8c')
    for j in range(-2, 3):
        r.sweep(c, [(-.1, .085*j, -.335), (-.034, .085*j-.02, -.312), (.051, .085*j, -.319),
                    (.099, .085*j+.022, -.34)], [.007, .019, .012, .006], '#529dc6', glow=1.2)
    notes = []
    for i in range(3):
        n = r.bone('note'+str(i), c, (0, (i-1)*.152, -.31))
        notes.append(n)
        r.ball(n, O, (.023, .039, .023), light, (16, 0, 0), glow=2.3)
        r.sweep(n, [(0, .027, 0), (0, .027, .112), (0, .044, .093), (0, .073, .082), (0, .072, .057)],
                [.008, .009, .016, .01, .002], light, glow=2.4)

    def pose(p, attack):
        # The hands lead the downswing, the cradle overtakes them on the next beat.
        if attack:
            drift = cycle(p, [0, -.035, -.072, -.075, .011, .113, .081, .03])
            height = cycle(p, [0, .021, .04, .048, -.025, -.061, -.036, -.021])
            lean = cycle(p, [0, -4, -10, -11, 3, 13, 8, 2])
            reach = cycle(p, [0, -5, -12, -16, -24, -23, -10, 0])
            swing_angle = cycle(p, [0, 4, 9, 12, 4, -53, -46, -15])
        else:
            drift, height, lean = .016*sin(p), .036*cos(p), 2*sin(p)
            reach, swing_angle = 4*cos(p, -.14), 11*sin(p, -.09)-4
        r.pose(B, (2*sin(p), lean, 0), (drift, .019*sin(p), height))
        r.pose(h, (6*sin(p, -.12), 9-.78*lean+2*cos(p), -7+5*cos(p, -.07)))
        r.pose(arms, (3*cos(p), reach, 0))
        r.pose(c, (5*sin(p), swing_angle-reach-lean, 0))
        r.pose(skirt, (5*sin(p, -.12), .38*lean+5*cos(p), 0))
        r.pose(apron, (3*sin(p, -.23), -.22*lean-3+4*cos(p, -.08), 0))
        for i, b in enumerate(streamers):
            r.pose(b, (9*sin(p, .16*i), 11*cos(p, .12*i), 8*sin(p, .1*i)))
        for s, b in zip(S, ribbons):
            r.pose(b, (s*9*cos(p, .12*s), -8+10*cos(p, .11*s), 8*s*sin(p)))
        for i, n in enumerate(notes):
            q = (p+i/3) % 1
            # Return through the lining while the note has faded out.
            r.pose(n, (10*cos(q), -swing_angle, -22+12*sin(q)),
                   (.066*sin(q), .04*cos(q), .46*min(q, 9*(1-q))), max(.001, sin(q/.9/2)))
    return r, pose


@enemy
def rope_ringer():
    r = model(1.13, .227, .184)
    r.bind(B, O, (.13, .629, .094), WOOD)
    for s in S:
        r.ball(B, (0, .293*s, 0), (.087, .069, .103), G, metal=.7)
    r.ring(B, (0, 0, -.049), .08, .027, G, F)
    a = r.bone('swing', B, (0, 0, -.108))
    r.cone(a, O, (0, 0, -.84), .036, .036, IV)
    r.ball(a, (0, 0, -.83), .07, G)
    h = r.bone('monk', a, (-.23, 0, -.5))
    r.rag(h, (-.059, 0, .011), (.203, .204, .227), '#995238')
    r.ball(h, (-.017, 0, .165), (.203, .194, .213), RED)
    r.cone(h, (-.087, 0, .227), (-.325, 0, .266), .137, .013, RED)
    head = r.bone('skull', h, (.089, 0, .157))
    j = skull(r, head, .145)
    hem = r.bone('habit', h, (-.081, 0, -.041))
    r.robe(hem, O, (-.167, 0, -.242), .15, .235, '#995238')
    r.ring(hem, (-.16, 0, -.231), .217, .033, G, (0, 34, 0))
    legs = pair(r, 'kick', -.048, .112, -.131, h)
    for s, f in zip(S, legs):
        r.limb(h, (-.042, .145*s, .01), (.173, .132*s, .067+.073*s), .092, .053, RED)
        r.limb(h, (.173, .132*s, .067+.073*s), (.222, 0, .117+.082*s), .034, .054, IV)
        r.limb(f, O, (.23, 0, -.2), .055, .042, IV)
        r.ball(f, (.27, 0, -.2), (.12, .078, .055), W)

    def pose(p, attack):
        k = swing(p) if attack else 0
        bob(r, B, p, .021)
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose(a, (7*cos(p)*still, 24*sin(p)*still+30*back-40*hit, 0))
        r.pose(h, (0, -14*hit, 0), (0, 0, .1*hit), 1.18)
        r.pose(hem, (0, 22*cos(p), 0))
        for f, s in zip(legs, S):
            r.pose(f, (0, 21*s*cos(p)*still+20*back-50*hit, 0), scale=1+.3*hit)
        r.pose(j, (0, 19+14*cos(2*p), 0))
    return r, r.animate(pose, 1.25, 7)


@enemy
def moth_deacon():
    r = model(.731, .17, .18)
    wings = pair(r, 'glass', -.062, .068, .034)
    r.fur(B, O, (.167, .179, .261), W)
    r.plume(B, (.048, 0, .149), .181, W)
    r.shroud(B, [(-.147, 0), (.147, 0), (.159, .167), (0, .326), (-.159, .167)],
            .174, V, (0, 0, .252), (90, 0, 90))
    r.box(B, (.092, 0, .379), (.026, .056, .248), G)
    r.box(B, (.092, 0, .287), (.027, .315, .049), G)
    for s, b in zip(S, wings):
        for y, z, ry, rz, tilt, c in ((.312, .139, .363, .174, 33, BLUE), (.277, -.109, .266, .157, -28, P)):
            rot = (s*tilt, 0, 0)
            r.ball(b, (0, s*y, z), (.051, ry, rz), BLACK, rot)
            r.ball(b, (0, s*y, z), (.066, ry*.91, rz*.82), c, rot, glow=1, outline=False)
            r.ring(b, (.06, s*y, z), .097, .019, BLACK, F)
            r.ball(b, (.067, s*y, z), (.027, .083, .083), G, outline=False)
            for t in S:
                r.box(b, (.055, s*y, z), (.031, .022, rz*1.83), BLACK, (tilt*s+t*43, 0, 0), outline=False)
        r.box(B, (.13, .107*s, -.101), (.058, .085, .363), V, (-12*s, 0, 0))
        r.ball(B, (.145, .129*s, -.219), .036, G)
        r.limb(B, (.109, s*.122, 0), (.284, s*.043, -.072), .047, .041, W)
        r.path(B, [(.083, .119*s, .216), (.168, .234*s, .335), (.116, .277*s, .366)], .021, .034, IV)
    eyes(r, B, .184, .106, .167, .069, BLACK, W)
    sing = song(r, B, (.219, 0, .078), .05, .047)
    c = r.bone('censer', B, (.284, 0, -.072))
    for s in S:
        r.cone(c, O, (0, s*.107, -.242), .013, .014, G)
    r.fluted(c, [(.036, -.394), (.119, -.312), (.128, -.253), (.04, -.184)], G, metal=.75)
    r.ring(c, (0, 0, -.271), .124, .016, OAK)
    for i in range(4):
        r.ball(c, (.033*i, 0, -.19+.063*i), .052+.012*i, L, alpha=.56-.09*i, glow=1.5)

    def pose(p, attack):
        bob(r, B, p+.25)
        flap(r, wings, p, 26)
        r.pose(c, (34*sin(p), -24+22*cos(p), 0))
        sing(p)
    return r, r.animate(pose, .78, -23)


@enemy
def tongue_bell():
    r = model(0, .39, .382)
    h = r.bone('bronze', B, (0, 0, .08))
    r.fluted(h, [(.415, 0), (.428, .075), (.326, .18), (.274, .514), (.23, .601), (.13, .644)], '#cb782d', metal=.66)
    for z, rad in ((.066, .411), (.177, .324), (.511, .274)):
        r.ring(h, (0, 0, z), rad, .026, G)
    r.ring(h, (0, 0, .682), .103, .034, GREEN, F)
    r.path(h, [(.327, -.28, .011), (.26, -.222, .16), (.322, -.077, .212),
               (.267, -.162, .322), (.264, -.115, .461)], .023, .008, INK, outline=False)
    eyes(r, h, .191, .162, .628, .143, W)
    r.ball(h, (.359, 0, .076), (.105, .202, .116), INK)
    t = r.bone('tongue', h, (.357, 0, .055))
    r.ball(t, (.158, 0, 0), (.217, .126, .054), '#fe547a')
    r.limb(t, (.051, 0, .047), (.271, 0, .038), .012, .009, RED, outline=False)
    r.ball(t, (.26, -.058, .039), (.046, .019, .011), W, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r, B, p, .159)
        r.pose(h, (6*sin(p), 5*k, 0))
        r.pose(t, (0, -13+17*cos(p)-8*k, 19*sin(p)), scale=(1+.85*k, 1, 1))
    return r, r.animate(pose, 1.32, -8)


@enemy
def stained_saint():
    r = model(.493, .247, .257)
    front = (90, 0, 90)

    def pane(b, pts, c, pos=O):
        r.shroud(b, pts, .056, c, pos, front, glow=1.05)

    r.ring(B, (-.068, 0, .382), .261, .037, G, F, glow=1.2)
    pane(B, [(-.185, .432), (0, .583), (.185, .432), (.127, .217), (-.127, .217)], BLUE)
    r.box(B, (.035, 0, .391), (.029, .321, .068), BLACK)
    eyes(r, B, .061, .075, .392, .026, W, None, 1.5)
    sing = song(r, B, (.038, 0, .283), .051, .059)
    pane(B, [(-.236, .207), (0, -.087), (.236, .207)], RED)
    feet = pair(r, 'shoe', 0, .124, .131, 'root')
    for s, f in zip(S, feet):
        pane(f, [(-.084, -.121), (.084, -.121), (.058, .133), (-.059, .133)], BLUE)
        pane(B, [(0, -.093), (.235*s, .199), (.15*s, -.119)], '#26cd96')
        pane(B, [(0, -.096), (.151*s, -.119), (.292*s, -.318), (0, -.274)], V)
        pane(B, [(.184*s, .169), (.326*s, .198), (.391*s, .061), (.287*s, -.045)], G)
    a = r.bone('blade', B, (.048, -.346, .016), (29, 12, 0))
    pane(a, [(-.071, 0), (.071, 0), (.069, .414), (0, .553), (-.069, .414)], BLUE)
    r.box(a, (.039, 0, .203), (.018, .021, .411), W, outline=False)
    r.box(a, O, (.087, .312, .055), G)
    r.ball(a, (0, 0, -.06), .071, RED)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=4)
        r.pose(a, (15*sin(p), 17*cos(p)+65*k, -24*k))
        sing(p, k)
    return r, r.animate(pose, 1, -19)


@enemy
def dripping_penitent():
    r = model(.328, .38, .36)
    wax = '#ffcb54'
    feet = pair(r, 'toe', -.083, .181, .063, 'root')
    for f in feet:
        r.ball(f, O, (.194, .113, .063), OAK)
    r.crag(B, (-.095, 0, .036), (.359, .374, .329), '#c17d27')
    r.ball(B, (-.053, 0, .148), (.363, .405, .264), wax)
    for i in range(13):
        r.ball(B, (-.057+.32*cos(i/13), .361*sin(i/13), .074), (.081, .079, .117+.063*(i%3)), wax, outline=False)
    h = r.bone('hood', B, (.197, 0, .247))
    r.crag(h, O, (.219, .257, .254), wax)
    r.ball(h, (.165, 0, -.024), (.101, .19, .177), OAK)
    for i in range(5):
        r.ball(h, (.201-.014*(i-2)**2, .073*(i-2), .121), (.041, .048, .11-.054*(i%2)), IV, outline=False)
    eyes(r, h, .25, .079, -.011, .034, L, None, 1.8)
    sing = song(r, h, (.253, 0, -.106), .067, .055)
    fires = []
    for i, (x, y, z) in enumerate(((.19, 0, .438), (-.044, .274, .282), (-.044, -.274, .282),
                                    (-.232, .181, .275), (-.232, -.181, .275))):
        b = r.bone(str(i), B, (x, y, z))
        dz = .214 if not i or i > 2 else .143
        r.capped(b, O, (0, 0, dz), .069, .056, IV)
        fires.append(flame(r, b, (0, 0, dz), .051))
    arms = pair(r, 'arm', .072, .308, .119)
    for a in arms:
        r.limb(a, O, (.217, 0, -.201), .124, .143, wax)
        r.ball(a, (.255, 0, -.235), .16, IV)
        for i in S:
            r.ball(a, (.358, .063*i, -.263), (.071, .077, .093), wax)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .059, .037, 9)
        for a, s in zip(arms, S):
            r.pose(a, (0, -26+34*k-34*max(0, -k) if attack else 17*s*sin(p), 0))
        for i, f in enumerate(fires):
            r.pose(f, (9*sin(p+i*.2), 17*cos(p+i*.14)-27*k, 0), scale=1+.13*sin(2*p+i*.3))
        sing(p, k)
    return r, r.animate(pose, 1.45, -15)


@enemy
def cassock_crow():
    r = model(.749, .214, .165)
    r.plume(B, O, (.233, .201, .251), BLACK)
    r.cone(B, (-.105, 0, -.033), (-.474, 0, -.175), .086, .118, INK, seg=5)
    r.ring(B, (0, 0, -.086), .199, .043, RED, (24, 0, 0))
    r.ring(B, (.061, 0, .127), .175, .046, W)
    r.plume(B, (.092, 0, .248), .213, BLACK)
    r.lathe(B, [(.361, .366), (.361, .398), (.188, .414), (.153, .534)], INK, (.005, 0, .016), (0, -13, 0))
    r.ring(B, (-.091, 0, .434), .177, .026, V, (0, -13, 0))
    r.cone(B, (.242, 0, .228), (.52, 0, .209), .094, .006, G, seg=6)
    j = r.bone('beak', B, (.233, 0, .182))
    r.cone(j, O, (.239, 0, -.006), .064, .004, G, seg=6)
    wings = pair(r, 'wing', 0, .146, .047)
    for s, w in zip(S, wings):
        r.ring(B, (.271, .116*s, .294), .08, .016, G, (0, 90, 29*s))
        r.ball(B, (.267, .11*s, .291), .041, L, glow=1.5)
        r.plume(w, (-.065, s*.175, 0), (.161, .231, .086), BLACK)
        for i in range(4):
            r.ball(w, (-.256+.083*i, s*(.311+.041*i), 0), (.064, .194, .043), '#57536a', (0, 0, s*(34-i*9)))
        r.limb(B, (0, s*.086, -.157), (.085, s*.103, -.286), .028, .048, G)
    a = r.bone('alms', B, (.081, 0, -.282))
    r.limb(a, (0, .216, 0), (0, -.409, 0), .021, .023, WOOD)
    r.ring(a, (0, -.496, 0), .12, .023, G)
    r.ball(a, (0, -.494, -.104), (.14, .14, .157), RED)
    r.ball(a, (0, -.494, .016), (.101, .101, .024), OAK)
    r.ball(a, (.13, -.494, -.11), .043, G)

    def pose(p, attack):
        bob(r, B, p+.25, .074)
        flap(r, wings, p, 43)
        r.pose(a, (11*sin(p), 24*cos(p), 0))
        r.pose(j, (0, 17+14*sin(2*p), 0))
    return r, r.animate(pose, .83, 8)


@enemy
def walking_confessional():
    r = model(.212, .286, .341)
    r.boards(B, (-.046, 0, .344), (.334, .613, .693), OAK)
    r.box(B, (.134, 0, .333), (.047, .548, .642), INK)
    r.bind(B, (0, 0, .709), (.537, .769, .079), WOOD)
    r.cone(B, (0, 0, .739), (0, 0, .967), .424, .074, OAK, seg=8)
    r.horn(B, (0, 0, .94), (0, 0, 1.133), .078, .006, G)
    r.seal(B, (.181, 0, .517), (.061, .148, .097), L, glow=1.8)
    r.ball(B, (.24, 0, .517), (.017, .042, .087), INK)
    doors = pair(r, 'door', .255, .303, .336)
    legs = []
    for s, a in zip(S, doors):
        r.cone(B, (.179, s*.301, -.032), (.179, s*.301, .729), .047, .054, WOOD)
        r.ball(B, (.186, s*.302, .766), .061, G)
        c = r.bone('drape'+a, a, (0, -.151*s, .044))
        for i in range(4):
            r.cone(c, (0, (i-1.5)*.064, -.351), (0, (i-1.5)*.063, 0), .053, .041, V if i%2 else '#ae50e4', outline=False)
        for z in (-.31, .035, .335):
            r.box(a, (0, -.147*s, z), (.067, .303, .045), WOOD)
        r.boards(a, (0, -.281*s, 0), (.049, .034, .674), WOOD)
        r.ball(a, (.057, -.238*s, -.041), .038, G)
        for t in S:
            r.box(a, (.016, -.146*s, .178), (.028, .026, .344), G, (43*t, 0, 0), outline=False)
        for t in S:
            f = r.bone(f'foot{s}_{t}', B, (t*.148, s*.231, 0))
            r.limb(f, O, (.042, s*.046, -.134), .082, .071, WOOD)
            for i in (-1, 0, 1):
                r.ball(f, (.096, s*.046+i*.044, -.161), (.067, .031, .046), G)
            legs.append((f, s*t))

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5*sin(p), 6*k, 0), (0, .043*sin(p), .04*abs(cos(p))))
        for f, s in legs:
            r.pose(f, (0, -27*s*sin(p), 0), (.047*s*sin(p), 0, .061*max(0, s*cos(p))))
        for s, a in zip(S, doors):
            r.pose(a, (0, 0, s*(7+5*cos(2*p)+105*max(0, k)+7*min(0, k))))
            r.pose('drape'+a, (5*cos(p), 13*sin(p+.12*s), 0))
    return r, r.animate(pose, 1.6, -13)


@enemy
def font_frog():
    r = model(0, .321, .321)
    r.fluted(B, [(.292, .012), (.292, .082), (.151, .136), (.11, .26), (.331, .383),
                (.398, .493), (.398, .562)], GREY, n=10)
    r.ring(B, (0, 0, .201), .138, .031, G)
    r.ring(B, (0, 0, .544), .392, .031, W)
    r.ball(B, (0, 0, .57), (.388, .388, .054), BLUE)
    frog = '#a0df62'
    r.scales(B, (0, 0, .737), (.302, .333, .231), frog)
    r.ball(B, (.153, 0, .693), (.187, .257, .145), IV)
    for s in S:
        r.ball(B, (-.086, .27*s, .661), .134, frog)
        r.limb(B, (.086, s*.201, .738), (.237, s*.251, .592), .073, .051, frog)
        r.ball(B, (.109, s*.19, .904), .126, frog)
        r.ball(B, (.281, s*.064, .831), .021, OAK)
    eyes(r, B, .183, .191, .946, .087)
    r.ring(B, (-.017, 0, 1.136), .163, .023, G, (0, -13, 0), glow=1.4)
    sing = song(r, B, (.338, 0, .742), .152, .085)
    jet = r.bone('jet', B, (.331, 0, .743))
    r.cone(jet, O, (.491, 0, .091), .046, .078, BLUE, glow=1.15)
    for i in range(3):
        r.ball(jet, (.523+.046*i, .066*(i-1), .138-.065*i), .048, BLUE, glow=1.2)
    drops = []
    for i in range(7):
        x, y = cos(i/7), sin(i/7)
        r.ball(B, (.396*x, .396*y, .516), (.053, .053, .081+.065*(i%2)), BLUE, outline=False)
        d = r.bone(str(i), B, (.421*x, .421*y, .59))
        r.ball(d, O, (.036, .036, .064), BLUE)
        drops.append(d)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r, B, p, .109)
        for i, d in enumerate(drops):
            r.pose(d, loc=(0, 0, .147*sin(p+i/7)))
        r.pose(jet, scale=max(.001, k))
        sing(p, k)
    return r, r.animate(pose, 1.3, -5)


@enemy
def harp_widow():
    r = model(.323, .388, .407)
    step = scuttle(r, B, 2, .323, .36, .148, IV, .043)
    r.shell(B, O, (.212, .233, .12), V)
    # The spine is the soundboard. The crown sweeps out of the hair.
    r.tendril(B, [(0, 0, 0), (0, -.357, .093), (0, -.357, .727),
               (0, -.247, .765), (0, .074, .624), (0, .268, .732)], .06, .041, G)
    r.capped(B, O, (0, .224, .572), .102, .058, G)
    for i in range(7):
        y = -.285+.061*i
        r.cone(B, (0, y, .064+max(0, y*2.52)), (0, y, .734-.025*i), .011, .014, W, outline=False)
    for i in range(3):
        r.ring(B, (.048, .117+.029*i, .287+.074*i), .091+.017*i, .024, IV, (-19, 0, 0))
    h = r.bone('head', B, (.052, .197, .628), (12, 0, -22))
    j = skull(r, h, .162)
    r.ball(h, (-.067, 0, .073), (.146, .184, .133), GREY)
    for i in range(3):
        r.limb(h, (-.126, .073*i, .096), (-.128, .163, -.219-.073*i), .056, .016, GREY)
    arms = pair(r, 'pluck', .095, .111, .384)
    for s, a in zip(S, arms):
        r.limb(a, O, (.134, .137*s, -.105), .035, .031, IV)
        r.limb(a, (.134, .137*s, -.105), (.099, -.053*s, -.132), .03, .025, IV)
        fingers(r, a, (.099, -.053*s, -.132), IV, .72)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p)
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose(B, (6*sin(p)*still, 14*hit-8*back, 0), (.05*k, 0, .032*abs(cos(p))))
        r.pose(h, (11*cos(p), 13*sin(p), 0))
        r.pose(j, (0, 15+14*cos(2*p), 0))
        for s, a in zip(S, arms):
            r.pose(a, (s*(26*cos(2*p+.1*s)*still+36*hit), -13*sin(p)*still-16*back-42*hit, s*(46*hit-22*back)),
                   (.13*hit-.03*back, s*(.12*hit-.03*back), .05*hit), 1+.45*hit)
    return r, r.animate(pose, .91, -9)


@enemy
def rolling_chorus():
    r = model(.474, .392, .39, .009)
    ball = r.bone('ball', B)
    r.ball(ball, O, .365, BLACK)
    jaws = []
    for row, count in ((-1, 6), (0, 8), (1, 6)):
        for i in range(count):
            q = (i+.46*row)/count
            b = r.bone(f'{row}_{i}', ball, (.352*cos(q)*cos(row*.117), .352*sin(q)*cos(row*.117),
                                         .352*sin(row*.117)), (0, -42*row, q*360))
            jaws.append(skull(r, b, .138))
    for s in S:
        b = r.bone(f'pole{s}', ball, (0, 0, .338*s), (0, -90*s, 0))
        jaws.append(skull(r, b, .153))
    r.ring(ball, O, .456, .043, RED, (53, 12, 0))
    t = r.bone('scarf', B, (-.42, 0, .1))
    r.shroud(t, [(0, -.072), (-.279, -.123), (-.201, -.019), (-.307, .053),
                (-.113, .039), (0, .076)], .037, RED, rot=SIDE)
    r.box(t, (-.127, 0, -.026), (.039, .043, .131), G)

    def pose(p, attack):
        k = swing(p) if attack else 0
        up, back = max(0, k)**1.8, max(0, -k)
        r.pose(B, loc=(.18*up-.09*back, 0, .046*abs(sin(4*p))*(1-abs(k))+.24*up), scale=(1+.06*back, 1+.06*back, 1-.1*back))
        r.pose(ball, (0, 360*p, 0))
        for i, j in enumerate(jaws):
            r.pose(j, (0, 14+14*cos(2*p+i*.37), 0))
        r.pose(t, (0, 29*sin(3*p), 14*cos(p)))
    return r, r.animate(pose, 1.1, 7)


@enemy
def hollow_tenor():
    r = model(.466, .382, .382)
    feet = pair(r, 'spat', .042, .164, .071, 'root')
    for f in feet:
        r.ball(f, (.051, 0, 0), (.165, .093, .071), BLACK)
    r.ball(B, O, (.371, .42, .386), W)
    r.rag(B, (-.12, 0, .024), (.343, .449, .411), BLACK)
    for s in S:
        r.shroud(B, [(-.363, -.35), (-.294, .157), (-.181, .479), (.119, .266),
                    (.171, .132), (.011, -.207)], .087, BLACK, (0, s*.332, 0), SIDE)
        r.ball(B, (.239, .086*s, .262), (.062, .101, .064), RED, (24*s, 0, 0))
    r.ring(B, (0, 0, .326), .238, .056, W)
    r.ball(B, (0, 0, .347), (.237, .234, .049), INK)
    for i in range(3):
        r.ball(B, (.376-.019*i*i, 0, .016-.095*i), .027, BLACK)
    h = r.bone('mask', B, (.094, 0, .586))
    r.crag(h, O, (.123, .246, .289), W)
    for s in S:
        r.ball(h, (.104, .112*s, .126), (.022, .067, .031), INK, (22*s, 0, 0), outline=False)
    m = r.bone('void', h, (.119, 0, -.059))
    r.ball(m, O, (.056, .142, .168), INK)
    for i in range(-4, 5):
        a = i/12
        r.sweep(m, [(.036, .153*sin(a), .175*cos(a)), (.059, .143*sin(a), .161*cos(a)),
                    (.044,.139*sin(a),.142*cos(a))], [.017,.012,.002], IV)
    for s in S:
        r.path(h, [( .03,.213*s,.12), (.129,.076*s,.155), (.106,.035*s,.229)], .017,.004,G)
    r.limb(B, (.066, -.343, .137), (.267, -.345, -.107), .118, .096, BLACK)
    glove = r.bone('heart', B, (.355, -.191, .054))
    fingers(r, glove, O, W, .93)
    a = r.bone('solo', B, (0, .344, .154))
    r.limb(a, O, (.237, .183, .041), .111, .079, BLACK)
    fingers(r, a, (.251, .19, .069), W)
    sound = []
    for i in range(3):
        b = r.bone(str(i), m)
        r.ring(b, O, .161+i*.051, .022, L, F, glow=1.6)
        sound.append(b)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .085, .047, 8)
        r.pose(h, (8*sin(p), -12+16*k, 0), (.079*k, 0, .028*cos(2*p)))
        r.pose(m, scale=(1, 1+.17*k, .81+.22*cos(2*p)+.26*k))
        r.pose(glove, (-34, 9*sin(2*p), 0), (.023*cos(2*p), 0, 0))
        r.pose(a, (0, -24*cos(p)-43*k, 0))
        for i, b in enumerate(sound):
            r.pose(b, loc=((.14+.143*i)*max(0, k), 0, 0), scale=max(.001, k))
    return r, r.animate(pose, 1.58, -23)


@enemy
def organ_spider():
    r = model(.309, .491, .447)
    r.bind(B, (-.115, 0, .092), (.542, .617, .319), OAK, bevel=.067)
    r.box(B, (-.132, 0, .247), (.552, .691, .063), WOOD)
    r.box(B, (-.128, 0, .033), (.555, .652, .047), G)
    pipes = []
    for i in range(-3, 4):
        z = .631-.116*abs(i)
        b = r.bone('pipe'+str(i), B, (-.165, i*.109, .256))
        c = G if i%2 else '#d3e2f1'
        r.cone(b, O, (0, 0, z), .048, .052, c, metal=.75)
        r.ring(b, (0, 0, z), .054, .014, c)
        r.ball(b, (0, 0, z), (.045, .045, .009), INK, outline=False)
        r.box(b, (.05, 0, .106), (.013, .062, .039), INK, outline=False)
        puff = r.bone('puff'+str(i), b, (0, 0, z))
        r.ball(puff, O, (.064, .064, .091), L, glow=1.4, alpha=.66)
        pipes.append((b, puff))
    r.shell(B, (.221, 0, .028), (.226, .321, .196), WOOD)
    r.box(B, (.392, 0, -.06), (.254, .674, .187), INK)
    keys = []
    for i in range(9):
        key = r.bone(str(i), B, (.413, .07*(i-4), -.036))
        r.box(key, (.067, 0, 0), (.218, .064, .101), W, bevel=.006, outline=False)
        if i not in (2, 6, 8):
            r.box(B, (.461, .07*(i-3.5), .037), (.146, .036, .051), INK, bevel=.006, outline=False)
        keys.append(key)
    eyes(r, B, .364, .122, .131, .082, L, INK, 1.65)
    step = scuttle(r, B, 3, .309, .474, .182, OAK, .047)
    arms = pair(r, 'play', .156, .26, .118)
    for s, a in zip(S, arms):
        r.limb(a, O, (.138, .173*s, .143), .055, .043, WOOD)
        r.limb(a, (.138, .173*s, .143), (.347, -.029*s, -.044), .044, .029, OAK)
        r.ball(a, (.347, -.029*s, -.044), .056, G)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p)
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose(B, (4*sin(p)*still, 11*hit-13*back, 0), (0, 0, .03*abs(cos(p))*still+.05*back))
        for s, a in zip(S, arms):
            r.pose(a, (0, (-6+13*s*sin(2*p))*still-70*back+20*hit, -s*(8+13*cos(p))*still+s*22*back), (0, 0, .06*back), 1+.12*abs(k))
        for i, key in enumerate(keys):
            r.pose(key, (0, 19*max(0, sin(2*p+i*.21), k), 0))
        for i, (b, puff) in enumerate(pipes):
            q = (p+i*.31) % 1
            r.pose(b, scale=(1+.12*hit, 1+.12*hit, 1+.085*sin(2*q)*still-.08*back+.1*hit))
            r.pose(puff, loc=(0, 0, .173*q*still+.13*hit), scale=max(.001, sin(.5*q)*still*(1-back)+1.55*hit))
    return r, r.animate(pose, 1.23, -9)


def hopping_hymnal():
    r = model(0, .3, .25)
    low = r.bone('low', B, (-.22, 0, .12))
    top = r.bone('top', B, (-.22, 0, .2))
    r.cone(B, (-.24, -.27, .16), (-.24, .27, .16), .085, .085, '#5c2790')
    r.bind(low, (.26, 0, -.05), (.54, .58, .055), V, bevel=.02)
    r.box(low, (.26, 0, .015), (.48, .52, .09), IV, bevel=.01)
    r.bind(top, (.26, 0, .1), (.54, .58, .055), V, bevel=.02)
    r.box(top, (.26, 0, .035), (.48, .52, .09), IV, bevel=.01)
    r.box(top, (.27, 0, .133), (.24, .055, .02), G)
    r.box(top, (.31, 0, .134), (.055, .19, .02), G)
    for s in S:
        for b, z in ((low, -.05), (top, .1)):
            r.box(b, (.49, s*.25, z), (.1, .1, .075), G)
        for i in range(3):
            y = s*(.05+.085*i)
            r.cone(top, (.49, y, .0), (.5, y, -.09), .036, .004, W, seg=6)
            r.cone(low, (.49, y, .05), (.5, y, .13), .034, .004, W, seg=6)
    eyes(r, top, .45, .14, .2, .085, W)
    tongue = r.bone('tongue', low, (.3, 0, .075))
    r.box(tongue, (.16, 0, 0), (.36, .13, .025), RED, bevel=.01)
    tip = r.bone('tip', tongue, (.33, 0, 0))
    r.plate(tip, [(0, -.065), (.15, -.075), (.1, 0), (.15, .075), (0, .065)], .025, RED)
    feet = pair(r, 'foot', .02, .15, .05)
    for f in feet:
        r.paw(f, (.03, 0, -.02), (.12, .075, .05), BLACK)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r, B, p, .13, .1*k)
        o = 26+13*sin(p) if not attack else 28+20*max(0, -k)-26*max(0, k)
        r.pose(top, (0, -o, 0))
        r.pose(low, (0, 5, 0))
        r.pose(tongue, (0, -5+7*sin(p, -.1), 7*sin(p)))
        r.pose(tip, (0, 40+18*sin(p, -.2), 0))
        for f in feet:
            r.pose(f)
    return r, r.animate(pose, .86, -11)


def candelabra_deer():
    from bodies import quadruped
    r = model(.38, .36, .2)
    trot = quadruped(r, B, .2, .09, .36, .042, W, BLACK)
    r.fur(B, (0, 0, .06), (.3, .16, .17), W)
    r.ball(B, (.02, 0, .15), (.2, .165, .1), L)
    r.ring(B, (.21, 0, .16), .135, .025, G, (0, 50, 0))
    r.ball(B, (-.3, 0, .13), (.08, .06, .06), W)
    neck = r.bone('neck', B, (.22, 0, .13))
    r.limb(neck, O, (.13, 0, .25), .1, .075, W)
    r.mane(neck, (.16, 0, .29), (.13, .105, .1), W)
    r.cone(neck, (.2, 0, .27), (.35, 0, .21), .08, .05, W)
    r.ball(neck, (.36, 0, .215), .045, V)
    eyes(r, neck, .22, .082, .32, .045, BLACK, None)
    for s in S:
        r.ball(neck, (.08, s*.14, .33), (.04, .09, .035), P, (s*20, 0, 0))
    flames = []
    for s in S:
        r.path(neck, [(.12, s*.04, .37), (.1, s*.12, .47), (.08, s*.3, .5), (.08, s*.36, .57)], .036, .03, G)
        r.path(neck, [(.1, s*.12, .47), (.09, s*.19, .58), (.09, s*.2, .66)], .032, .028, G)
        r.path(neck, [(.11, s*.07, .42), (.12, s*.06, .6), (.12, s*.06, .74)], .032, .028, G)
        for x, y, z in ((.08, .36, .57), (.09, .2, .67), (.12, .06, .75)):
            r.capped(neck, (x, s*y, z), (x, s*y, z+.03), .06, .065, G)
            r.cone(neck, (x, s*y, z+.03), (x, s*y, z+.14), .038, .036, IV)
            f = r.bone(f'fl{len(flames)}', neck, (x, s*y, z+.15))
            r.ball(f, (0, 0, .045), (.04, .04, .07), '#ff9d2e', glow=1.5, outline=False)
            r.ball(f, (.012, -.012, .035), (.024, .024, .04), W, glow=1.8, outline=False)
            flames.append(f)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 24)
        r.pose(B, (0, 3*sin(2*p)+4*k, 0), (.06*k, 0, .03*abs(sin(p))))
        r.pose(neck, (0, 4*sin(2*p, -.1)-10*max(0, -k)+42*max(0, k), 0))
        for i, f in enumerate(flames):
            r.pose(f, (12*sin(2*p, i*.3), -12+10*cos(p, i*.2)-30*max(0, k), 0), scale=(1, 1, 1+.22*sin(3*p, i*.3)))
    return r, r.animate(pose, .78, 14)


def hearse_horse():
    r = model(.36, .52, .28)
    r.bind(B, (-.22, 0, -.02), (.56, .4, .1), BLACK, bevel=.03)
    r.box(B, (-.22, 0, .33), (.6, .44, .07), BLACK, bevel=.03)
    r.box(B, (-.22, 0, .38), (.4, .28, .06), V, bevel=.02)
    for x in (-.47, .03):
        for s in S:
            r.cone(B, (x, s*.18, .02), (x, s*.18, .31), .03, .03, G)
            r.ball(B, (x, s*.2, .4), .045, G)
    skulls = [r.bone(f'skull{i}', B, (-.35+.23*(i % 2), .1*(1 if i > 1 else -1), .12)) for i in range(4)]
    for i, b in enumerate(skulls):
        s = 1 if i > 1 else -1
        r.ball(b, O, (.095, .09, .09), IV)
        for x in (-.035, .04):
            r.ball(b, (x, s*.08, .01), .026, BLACK, outline=False)
        r.box(b, (0, s*.055, -.08), (.09, .06, .045), IV)
    wheels = pair(r, 'wheel', -.28, .25, .22, 'root')
    for w in wheels:
        r.ring(w, O, .19, .03, G, SIDE)
        for a in (0, 60, 120):
            r.box(w, O, (.36, .03, .03), G, (0, a, 0))
        r.ball(w, O, .05, V)
    chest = r.bone('chest', B, (.18, 0, .05))
    r.fur(chest, O, (.19, .16, .18), BLACK)
    neck = r.bone('neck', chest, (.08, 0, .08))
    r.limb(neck, O, (.13, 0, .26), .125, .09, BLACK)
    r.mane(neck, (.17, 0, .32), (.12, .1, .1), BLACK)
    r.cone(neck, (.2, 0, .31), (.4, 0, .21), .09, .06, BLACK)
    r.ball(neck, (.4, 0, .21), (.05, .065, .055), GREY)
    eyes(r, neck, .24, .08, .355, .042, L, None, 1.5)
    r.ring(neck, (.3, 0, .265), .078, .015, G, (0, 62, 0))
    for s in S:
        r.cone(neck, (.12, s*.05, .39), (.11, s*.07, .5), .035, .005, BLACK)
    for i in range(4):
        r.ball(neck, (-.03+.045*i, 0, .1+.09*i), (.07, .04, .08), GREY)
    plume = r.bone('plume', neck, (.15, 0, .41))
    r.path(plume, [O, (-.01, 0, .13), (-.09, 0, .22), (-.19, 0, .2)], .045, .075, V)
    legs = pair(r, 'leg', .02, .09, -.1, chest)
    for g in legs:
        r.cone(g, O, (0, 0, -.27), .06, .038, BLACK)
        r.ball(g, (.015, 0, -.28), (.06, .055, .04), GREY)

    def pose(p, attack):
        k = swing(p) if attack else 0
        up = max(0, -k)
        r.pose(B, (2*sin(p), 0, 0), (.06*max(0, k), 0, .015*abs(sin(2*p))))
        r.pose(chest, (0, -16*up, 0), (0, 0, .06*up+.02*abs(sin(p))))
        r.pose(neck, (0, 7*sin(2*p)*(1-abs(k))-10*up+25*max(0, k), 0))
        r.pose(plume, (0, 14*sin(2*p, -.15), 0))
        for s, g in zip(S, legs):
            r.pose(g, (0, 30*s*sin(p)*(1-abs(k))-50*up-15*max(0, k), 0), (0, 0, .05*max(0, s*cos(p))*(1-abs(k))))
        for w in wheels:
            r.pose(w, (0, 60*p, 0))
        for i, b in enumerate(skulls):
            r.pose(b, (0, 0, 12*sin(p, i/4)), (0, 0, .03*abs(sin(p, i/4))))
    return r, r.animate(pose, 1.3, 17)


ENEMIES['hopping_hymnal'] = (hopping_hymnal, 128, 1.6, True)
ENEMIES['candelabra_deer'] = (candelabra_deer, 128, 1.6, True)
ENEMIES['hearse_horse'] = (hearse_horse, 128, 1.6, True)

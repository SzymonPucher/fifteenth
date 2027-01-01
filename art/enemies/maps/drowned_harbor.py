"""Drowned Harbor – the last shift on the pier."""
from carving import CarvedRig, eyes, mouth
from enemies import sin, cos, swing, INK, SLATE7, SLATE4, GOLD, PAPER, RUST, UMBER7
from bodies import waddle, quadruped, hop, scuttle, flap, wheel, bob

B, O, S = 'body', (0, 0, 0), (-1, 1)
WHITE, PINK, RED, PEACH = '#fff6db', '#ff8196', '#d73734', '#ffba90'
SEA, BLUE, MINT, YELLOW = '#268e92', '#245593', '#81eaca', '#ffcb26'
IRON, WOOD, PURPLE, GREEN = '#98adbd', '#be733d', '#a354c4', '#91b943'
ENEMIES = {}


def enemy(fn):
    ENEMIES[fn.__name__] = (fn, 128, 1.0 if fn.__name__ == 'barnacle_tot' else 1.6,
                           fn.__name__ not in ('kite_ray', 'pelican_mortar'))
    return fn


def model(z, x=.32, y=.27):
    r = CarvedRig()
    r.shadow(x, y)
    r.bone(B, loc=(0, 0, z))
    return r


def pair(r, name, x, y, z, parent=B):
    return [r.bone(name+str(s), parent, (x, s*y, z)) for s in S]


def hand(r, b, loc, size=1):
    h = r.bone('hand'+b, b, loc)
    r.ball(h, O, (.05, .075, .07), PINK)
    for i in range(-2, 3):
        r.limb(h, (0, .026*i, .02), (.018, .055*i, .17-.022*i*i), .022, .015, PINK, outline=False)
    r.pose(h, scale=size)


@enemy
def dock_shrimp():
    r = model(.47)
    feet = pair(r, 'tail', -.08, .11, .065, 'root')
    for f in feet:
        r.limb(f, O, (-.1, 0, .24), .05, .08, RED)
        r.paw(f, (.04, 0, 0), (.15, .076, .06), PINK)
    for i in range(5):
        r.shell(B, (-.22+.025*(i-1)**2, 0, -.21+i*.13), (.17, .15+.018*i, .16), PINK)
    r.shell(B, (.08, 0, .29), (.26, .235, .204), PINK)
    eyes(r, B, .28, .118, .32, .073)
    r.cone(B, (.25, 0, .27), (.46, 0, .31), .065, .005, RED)
    r.shell(B, (.04, 0, .466), (.28, .25, .115), SEA)
    r.ball(B, (.23, 0, .431), (.2, .22, .029), SLATE7)
    a = r.bone('feelers', B, (.26, 0, .34))
    c = r.bone('cargo', B, (.295, 0, -.056))
    r.boards(c, O, (.35, .63, .28), WOOD)
    for s in S:
        r.path(a, [(0, .09*s, 0), (.18, .24*s, .2), (.09, .38*s, .33), (-.12, .43*s, .34)], .022, .009, PINK)
        r.box(c, (.18, s*.26, 0), (.03, .061, .31), GOLD)
        r.box(c, (.18, 0, .054*s), (.02, .62, .019), UMBER7, outline=False)
        r.limb(c, (-.39, .17*s, .085), (-.08, .33*s, 0), .048, .052, RED)
        r.ball(c, (.046, .32*s, 0), (.14, .056, .073), PINK)
        r.ball(c, (0, s*.14, .147), (.116, .079, .115), IRON)
        r.ball(c, (.1, s*.14, .184), .027, INK)
    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k)
        r.pose(a, (0, 14*sin(p-.2)+15*k, 0))
        r.pose(c, (0, 23*k, 0), (0, 0, .029*sin(2*p)-.158*k))
    return r, r.animate(pose, .83, -8)


@enemy
def barnacle_tot():
    r = model(.15, .2, .19)
    feet = pair(r, 'leg', 0, .098, .048, 'root')
    for f in feet:
        r.ball(f, (0, 0, .075), (.065, .06, .105), PEACH)
        r.paw(f, (.035, 0, 0), (.102, .065, .045), PEACH)
    r.fluted(B, [(.232, 0), (.24, .04), (.137, .313), (.104, .337)], WHITE, n=9)
    r.ball(B, (0, 0, .334), (.1, .1, .018), INK)
    for i in range(9):
        x, y = cos(i/9), sin(i/9)
        r.cone(B, (.224*x, .224*y, .025), (.126*x, .126*y, .29), .034, .012, PAPER, outline=False)
    eyes(r, B, .176, .081, .14, .039, INK, None)
    mouth(r, B, (.19, 0, .08), .034, .034)
    a = r.bone('wave', B, (0, 0, .326))
    hand(r, a, (0, 0, .069))
    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .062, .038, 13)
        r.pose(a, (46*sin(p), 12*cos(p), 0))
        r.pose(B, (10*cos(p), 44*k, 0), (.11*k, 0, .022*abs(cos(p))+.04*abs(k)))
    return r, r.animate(pose, .68, -16)


@enemy
def sardine_tin():
    r = model(.235)
    r.box(B, O, (.39, .68, .09), GOLD, bevel=.04)
    r.bind(B, (0, 0, .215), (.38, .65, .43), SEA, bevel=.066)
    r.box(B, (0, 0, .414), (.415, .68, .05), GOLD)
    r.ball(B, (.193, 0, .22), (.028, .166, .089), WHITE)
    r.cone(B, (.215, -.11, .22), (.215, -.226, .22), .008, .076, WHITE)
    r.ball(B, (.217, .093, .24), .023, INK)
    lid = r.bone('lid', B, (-.19, 0, .43))
    r.bind(lid, (0, 0, .23), (.045, .64, .48), IRON)
    r.cone(lid, (.055, -.33, .455), (.055, .33, .455), .086, .086, GOLD)
    r.ring(lid, (.066, 0, .53), .092, .021, GOLD, (0, 90, 0))
    legs = []
    for i in range(4):
        y = (i-1.5)*.156
        z = .506+.066*(i%2)
        r.shell(B, (.066, y, z), (.108, .081, .16), IRON)
        fish = r.bone('fish'+str(i), B, (0, y, z))
        eyes(r, fish, .156, .038, .046, .032, '#87eac8')
        mouth(r, B, (.14, y, z-.048), .035, .023)
    for s in S:
        for i in range(3):
            f = r.bone(f'fin{s}{i}', B, (.131*s, .245*(i-1), 0))
            legs.append((f, s*(-1)**i))
            r.cone(f, O, (0, 0, -.146), .054, .024, IRON)
            r.fin(f, [(0, -.11), (.1, -.23), (0, -.2), (-.086, -.23)], .05, BLUE, rot=(90, 0, 0))
    def pose(p, attack):
        k = swing(p) if attack else 0
        for f, s in legs:
            r.pose(f, (0, s*34*sin(p), 0), (0, 0, .046*max(0, s*cos(p))))
        r.pose(B, (6*cos(p), 9*k, 0), (0, 0, .022*abs(cos(p))))
        r.pose(lid, (0, 8*sin(p)+61*k, 0))
    return r, r.animate(pose, 1.04, -14)


@enemy
def octorilla():
    r = model(.54, .45, .394)
    r.fur(B, (-.12, 0, -.064), (.34, .361, .33), SLATE7)
    arms = pair(r, 'fist', 0, .32, .03)
    for s, a in zip(S, arms):
        r.limb(a, O, (.14, .09*s, -.31), .18, .14, SLATE7)
        r.paw(a, (.18, .088*s, -.421), (.175, .154, .141), '#30304a')
        for i in range(3):
            r.ball(a, (.321, .09*s+.067*(i-1), -.45), (.054, .047, .078), SLATE4)
        leg = r.bone('haunch'+str(s), B, (-.263, .18*s, -.196))
        r.ball(leg, (-.023, 0, -.124), (.18, .127, .217), SLATE7)
    r.shell(B, (.118, 0, .284), (.302, .31, .346), PURPLE)
    eyes(r, B, .38, .148, .233, .102, YELLOW)
    beard = []
    for i in range(8):
        s = 1 if i%2 else -1
        j = i//2
        a = r.bone('curl'+str(i), B, (.354-.105*j, s*(.05+.079*j), .127))
        beard.append((a, s))
        r.path(a, [O, (.093, s*.05, -.13), (.08, s*.078, -.268), (.169, s*.11, -.308), (.2, s*.102, -.24)], .061, .017, PURPLE)
        r.ball(a, (.14, s*.06, -.177), .031, PINK, outline=False)
    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (6*cos(p), 7*k, 0), (.072*k, 0, .041*abs(cos(p))))
        for s, a in zip(S, arms):
            r.pose('haunch'+str(s), (0, -s*26*sin(p), 0), (0, 0, .056*max(0, -s*cos(p))))
            r.pose(a, (0, -45+51*k if attack else s*19*sin(p), 0), (0, 0, .076*max(0, s*cos(p))))
        for i, (a, s) in enumerate(beard):
            r.pose(a, (s*(12*sin(p-i*.09)+37*k), -16*cos(p-i*.12), 0))
    return r, r.animate(pose, 1.6, -12)


@enemy
def periscope_hog():
    r = model(.46, .45, .28)
    trot = quadruped(r, B, .246, .17, .46, .089, PINK, INK)
    r.fur(B, (-.05, 0, 0), (.433, .281, .29), '#d795a0')
    r.capped(B, (-.31, 0, 0), (.165, 0, 0), .303, .35, SLATE4)
    for x in (-.275, .145):
        r.ring(B, (x, 0, 0), .327+.09*x, .025, IRON, (0, 90, 0))
        for i in range(10):
            r.ball(B, (x, .35*cos(i/10), .35*sin(i/10)), .026, GOLD, outline=False)
    h = r.bone('snout', B, (.31, 0, 0))
    r.mane(h, O, (.226, .26, .255), '#d795a0')
    eyes(r, h, .173, .132, .078, .058)
    r.muzzle(h, (.23, 0, -.034), (.092, .145, .101), PINK)
    for s in S:
        r.ball(h, (.313, .062*s, -.034), (.018, .028, .046), UMBER7)
        r.cone(h, (0, .146*s, .16), (-.075, .232*s, .334), .087, .016, PINK)
    a = r.bone('scope', B, (-.102, 0, .27))
    r.path(a, [O, (0, 0, .287), (.184, 0, .287)], .056, .073, GOLD)
    r.ring(a, (.21, 0, .287), .079, .026, GOLD, (0, 90, 0))
    r.ball(a, (.213, 0, .287), (.034, .073, .073), BLUE)
    t = r.bone('prop', B, (-.521, 0, 0))
    r.cone(t, O, (.112, 0, 0), .05, .048, GOLD)
    for i in range(3):
        r.ball(t, (0, .106*cos(i/3), .106*sin(i/3)), (.033, .117, .051), GOLD, (120*i, 0, 0))
    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p)
        r.pose(B, (4*sin(p), 6*k, 0), (.084*k, 0, .035*abs(cos(p))))
        r.pose(h, (0, 7*sin(p)-12*k, 0), (.095*k, 0, 0))
        r.pose(a, (0, 0, 63*sin(p)))
        r.pose(t, (720*p, 0, 0))
    return r, r.animate(pose, 1.21, 11)



def boots(r, color):
    feet = pair(r, 'boot', 0, .146, .08, 'root')
    for f in feet:
        r.bind(f, (.048, 0, 0), (.275, .174, .14), color, bevel=.052)
        r.box(f, (.048, 0, -.057), (.28, .18, .043), INK)
        r.capped(f, O, (0, 0, .17), .081, .1, color)
        r.ring(f, (0, 0, .17), .093, .017, color)
    return feet


@enemy
def umbrella_jelly():
    r = model(.74)
    feet = boots(r, YELLOW)
    for s in S:
        r.path(B, [(0, .17*s, .044), (-.05, .228*s, -.263), (0, .146*s, -.539)], .057, .044, MINT)
    pivot = r.bone('shaft', B)
    r.path(pivot, [O, (0, 0, -.394), (.064, 0, -.47), (.158, 0, -.447), (.19, 0, -.36)], .036, .033, WOOD)
    a = r.bone('canopy', pivot)
    r.cone(a, (0, 0, .33), (0, 0, .47), .03, .006, GOLD)
    r.pleats(a, [(.493, 0), (.45, .146), (.32, .267), (.17, .334), (.01, .36)], SEA, alpha=.76)
    r.ball(a, (0, 0, .353), .047, GOLD)
    for i in range(8):
        x, y = cos(i/8), sin(i/8)
        r.path(a, [(0, 0, .36), (.32*x, .32*y, .27), (.46*x, .46*y, .144), (.493*x, .493*y, 0)], .018, .013, MINT, outline=False)
        r.ball(a, (.49*x, .49*y, 0), .033, GOLD)
        r.shell(a, (.395*cos((i+.5)/8), .395*sin((i+.5)/8), .011), (.091, .19, .092), SEA, (0, 0, 45*i+22.5))
    eyes(r, a, .41, .167, .097, .085)
    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k)
        hit, back = max(0, k), max(0, -k)
        u = 1+.08*sin(p)*(1-abs(k))-.62*hit-.2*back
        r.pose(pivot, (0, 76*hit-34*back, 0), (.2*hit-.12*back, 0, -.1*hit))
        r.pose(a, scale=(u, u, 1+.5*(1-u)))
    return r, r.animate(pose, .61, -8)


@enemy
def clam_banker():
    r = model(.439)
    feet = pair(r, 'spat', 0, .133, .05, 'root')
    for f in feet:
        r.limb(f, O, (0, 0, .34), .041, .064, SLATE7)
        r.cone(f, (.042, 0, 0), (.062, 0, .32), .012, .012, PAPER, outline=False)
        r.ball(f, (.057, 0, 0), (.132, .08, .049), INK)
    r.shell(B, O, (.386, .393, .138), SLATE4)
    r.ball(B, (0, 0, .059), (.381, .377, .09), '#753550')
    r.ball(B, (.206, 0, .17), .124, WHITE)
    for s in S:
        for i in range(3):
            r.cone(B, (.173, .198*s, .11+.039*i), (.173, .198*s, .146+.039*i), .088, .088, YELLOW)
    a = r.bone('valve', B, (-.325, 0, .108))
    r.shell(a, (.323, 0, .079), (.39, .404, .157), IRON)
    for i in range(-3, 4):
        r.ball(a, (.35, .074*i, .104), (.385-.012*i*i, .073, .125), IRON, (0, 0, i*12), outline=False)
    eyes(r, a, .651, .134, .156, .068)
    r.ring(a, (.716, -.134, .156), .092, .021, GOLD, (0, 90, 0))
    r.fluted(a, [(.228, .19), (.228, .224), (.138, .225), (.16, .465)], INK, (.265, 0, 0))
    r.ring(a, (.265, 0, .272), .139, .021, GOLD)
    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .154, .104)
        r.pose(a, (0, -21+8*sin(2*p)+24*k, 0))
    return r, r.animate(pose, 1.06, -24)


@enemy
def puffer_diver():
    r = model(.414)
    feet = boots(r, SLATE4)
    r.scales(B, O, (.217, .245, .25), '#dbb07b')
    r.ring(B, (0, 0, .146), .246, .053, RUST)
    r.ball(B, (.202, 0, -.01), .083, GOLD)
    arms = pair(r, 'glove', 0, .21, .061)
    for s, a in zip(S, arms):
        r.limb(a, O, (.047, .104*s, -.186), .101, .071, '#dbb07b')
        r.ball(a, (.076, .109*s, -.228), .094, RUST)
    a = r.bone('fish', B, (0, 0, .415))
    r.casing(a, O, .283, YELLOW)
    r.ball(a, (.131, 0, -.076), (.174, .236, .195), WHITE)
    for j in (-1, 0, 1):
        for i in range(9):
            x, y = cos(i/9+j*.05), sin(i/9+j*.05)
            if x > .63:
                continue
            r.horn(a, (.218*x, .218*y, .144*j), (.39*x, .39*y, .267*j), .065, .002, GOLD)
    r.horn(a, (0, 0, .24), (0, 0, .415), .072, .002, GOLD)
    eyes(r, a, .229, .147, .077, .081)
    r.ring(a, (.312, 0, -.044), .063, .029, RED, (0, 90, 0))
    mouth(r, a, (.302, 0, -.044), .051, .053)
    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=10)
        hit, back = max(0, k), max(0, -k)
        if attack:
            r.pose(B, (10*cos(p)*(1-abs(k)), 17*hit-8*back, 0), (.12*hit-.05*back, 0, .03*abs(cos(p))*(1-abs(k))))
        r.pose(a, loc=(.03*k, 0, .15*hit), scale=1+.088*sin(2*p)*(1-abs(k))+.52*hit-.14*back)
        for s, arm in zip(S, arms):
            r.pose(arm, (s*19*k, s*26*sin(p), 0))
    return r, r.animate(pose, .84, -16)


def teeth(r, b, x, z, width, n, length, sign=-1):
    for i in range(n):
        y = width*(2*i/(n-1)-1)
        r.cone(b, (x, y, z), (x+.014, y, z+sign*length), width/n, .001, WHITE, outline=False)


@enemy
def boot_moray():
    r = model(0)
    r.box(B, (.033, 0, .055), (.642, .379, .086), INK, bevel=.038)
    r.ball(B, (.103, 0, .146), (.273, .191, .128), WOOD)
    r.fluted(B, [(.193, .058), (.167, .275), (.212, .522), (.221, .581)], UMBER7, (-.111, 0, 0))
    r.ring(B, (-.111, 0, .551), .215, .042, WOOD)
    for i in range(3):
        r.box(B, (.081, 0, .282+.074*i), (.044, .218, .035), GOLD, (15*(-1)**i, 0, 0))
    a = r.bone('neck', B, (-.111, 0, .516))
    r.tendril(a, [O, (.06, 0, .134), (-.096, 0, .306), (-.044, 0, .439), (.12, 0, .49)], .112, .09, GREEN)
    r.fin(a, [(-.02, .04), (-.09, .12), (-.17, .17), (-.21, .26), (-.27, .32), (-.23, .4), (-.24, .49), (-.14, .54), (-.08, .63), (.02, .61), (.1, .64), (.12, .52), (-.02, .47), (-.08, .32), (.04, .14)], .04, '#e6e04a', rot=(90, 0, 0))
    for s in S:
        for i in range(4):
            r.ball(a, (.03-.05*i*(i < 3)+.06*(i == 3), s*(.092+.008*(i % 2)), .11+.1*i), .047, '#1f6b4f', outline=False)
    h = r.bone('jaw', a, (.091, 0, .449))
    r.scales(h, (.13, 0, .045), (.21, .118, .095), GREEN)
    r.cone(h, (.16, 0, .04), (.43, 0, .015), .09, .048, GREEN)
    r.ball(h, (.43, 0, .015), .05, GREEN)
    r.fin(h, [(-.08, .1), (.0, .2), (.12, .19), (.22, .13), (.1, .11)], .035, '#e6e04a', rot=(90, 0, 0))
    eyes(r, h, .2, .1, .085, .045, YELLOW)
    for s in S:
        r.ball(h, (.05, s*.105, .05), .04, '#1f6b4f', outline=False)
        r.cone(h, (.43, s*.03, .05), (.45, s*.045, .1), .014, .01, GREEN)
        for i in range(4):
            r.cone(h, (.24+.055*i, s*(.066-.009*i), -.01), (.25+.055*i, s*(.066-.009*i), -.085), .02, .001, WHITE, outline=False)
    j = r.bone('bite', h)
    r.scales(j, (.12, 0, -.075), (.18, .1, .045), GREEN)
    r.cone(j, (.16, 0, -.075), (.4, 0, -.085), .062, .034, GREEN)
    r.ball(j, (.2, 0, -.045), (.16, .06, .02), PINK, outline=False)
    teeth(r, j, .36, -.07, .04, 3, .06, 1)
    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        hop(r, B, p, .109, .053*k-.05)
        if attack:
            r.pose(B, (0, -7*back+12*hit, 0), (.05*hit-.05, 0, 0))
        r.pose(a, (0, (-22*sin(p)-9)*still-34*back+52*hit, 13*sin(p)*still), (0, 0, .05*back), 1+.12*hit)
        r.pose(h, (0, 24*back-22*hit, 0), (.05*hit, 0, 0))
        r.pose(j, (0, (16+9*cos(p))*still+40*back+2*hit, 0))
    return r, r.animate(pose, .9, -6)


def spark(r, b, loc):
    r.plate(b, [(-.02, .133), (-.09, -.016), (-.019, 0), (-.05, -.13), (.083, .042), (.018, .025), (.065, .14)],
            .033, YELLOW, loc, (90, 0, 0), glow=1.6)


@enemy
def accordion_eel():
    r = model(.177, .51, .195)
    bellows = r.bone('squeeze', B)
    for i in range(6):
        x = -.24+.08*i
        r.cone(bellows, (x, 0, 0), (x+.04, 0, 0), .134, .213, '#ff5441', seg=8)
        r.cone(bellows, (x+.04, 0, 0), (x+.08, 0, 0), .213, .134, '#b72d34', seg=8, outline=False)
    ends = []
    for s in S:
        b = r.bone('end'+str(s), B)
        ends.append(b)
        r.bind(b, O, (.099, .36, .362), UMBER7)
        for j in S:
            for i in range(3):
                r.ball(b, (0, .182*j, .103*(i-1)), .038, GOLD)
    t, h = ends
    r.scales(h, (.178, 0, .01), (.237, .179, .16), BLUE)
    r.ball(h, (.228, 0, -.067), (.185, .156, .084), MINT)
    eyes(r, h, .316, .112, .073, .063)
    mouth(r, h, (.386, 0, -.025), .088, .028)
    r.tendril(t, [O, (-.154, 0, -.052), (-.272, 0, .019), (-.363, 0, .211)], .132, .03, BLUE)
    spark(r, t, (-.36, 0, .303))
    def pose(p, attack):
        k = swing(p) if attack else 0
        u = 1+.24*sin(p)-.38*k
        r.pose(B, (6*sin(p), 0, 10*cos(p)), (.146*k, .05*sin(p), .022))
        r.pose(bellows, scale=(u, 1, 1))
        for s, b in zip(S, ends):
            r.pose(b, (0, 8*sin(p)*s, s*23*cos(p)), (.25*s*u, 0, 0))
    return r, r.animate(pose, .83, 7)



def plume(r, parent, loc):
    a = r.bone('plume', parent, loc)
    for i in range(3):
        r.ball(a, (.073*i, .044*sin(i/3), .063*i), .066+.021*i, WHITE, alpha=.56)
    return a


@enemy
def foghorn_toad():
    r = model(0, .39, .361)
    r.scales(B, (-.098, 0, .311), (.379, .346, .289), '#788842')
    throat = r.bone('croak', B, (.12, 0, .25))
    r.ball(throat, O, (.228, .265, .219), '#efd976')
    for s in S:
        r.ball(B, (-.216, .286*s, .184), (.238, .157, .164), GREEN)
        r.limb(B, (.079, .241*s, .292), (.192, .317*s, .061), .078, .052, GREEN)
        for i in range(3):
            r.limb(B, (.183, .318*s, .049), (.336, (.258+.066*i)*s, .029), .035, .025, YELLOW)
        r.ball(B, (.085, .202*s, .55), .135, GREEN)

        for i in range(3):
            r.ball(B, (-.1-.11*i, .139*s, .554-.035*i), .043, GREEN)
    eyes(r, B, .201, .222, .583, .076, YELLOW)
    a = r.bone('trumpet', B, (.197, 0, .391), (0, -19, 0))
    r.fluted(a, [(.101, 0), (.073, .16), (.104, .25), (.237, .409), (.253, .443)], RED, rot=(0, 90, 0))
    r.ring(a, (.447, 0, 0), .244, .03, RED, (0, 90, 0))
    r.ball(a, (.444, 0, 0), (.012, .217, .217), '#511924')
    cloud = plume(r, a, (.51, 0, .022))
    def pose(p, attack):
        k = swing(p) if attack else 0
        if attack:
            r.pose(B, scale=(1+.122*k, 1+.17*k, 1-.28*k))
        else:
            hop(r, B, p, .153)
        r.pose(throat, scale=1+.184*sin(p)-.124*k)
        r.pose(a, (0, 9*cos(p)-17*k, 0))
        r.pose(cloud, loc=(.074*sin(p)+.1*k, 0, .042*cos(p)), scale=.79+.26*sin(p)+.52*k)
    return r, r.animate(pose, 1.34, -14)


@enemy
def lantern_bull():
    r = model(.477, .454, .304)
    trot = quadruped(r, B, .246, .184, .477, .093, '#5b7186', INK)
    r.fur(B, (-.088, 0, 0), (.412, .285, .29), '#4f6579')
    for i, (x, y, z) in enumerate(((-.3, .14, .2), (-.18, -.2, .19), (-.34, -.08, .19), (-.02, .24, .2), (-.42, .1, .05), (-.1, .06, .28), (-.38, -.17, .0))):
        r.horn(B, (x, y, z), (x*1.13, y*1.22, z*1.2+.03), .062, .036, WHITE)
        r.ball(B, (x*1.13, y*1.22, z*1.2+.03), .028, UMBER7, outline=False)
    r.ball(B, (.101, 0, .119), (.251, .315, .292), '#6d869b')
    h = r.bone('angler', B, (.331, 0, -.024))
    r.mane(h, O, (.249, .304, .287), '#46596c')
    r.ball(h, (.173, 0, -.051), (.125, .278, .247), '#92314a')
    r.ball(h, (.232, 0, -.051), (.093, .25, .219), INK)
    for s in S:
        r.tendril(h, [(0, .213*s, .13), (-.032, .42*s, .14), (.03, .55*s, .28), (.14, .54*s, .42)], .098, .008, WHITE)
        for i in range(7):
            y = .067*(i-3)
            z = -.051+s*(.185-.009*(i-3)**2)
            r.cone(h, (.313-.007*(i-3)**2, y, z), (.333, y*.86, z-s*(.112+.034*(i%2))), .031, .002, WHITE, outline=False)
    eyes(r, h, .182, .179, .172, .062, YELLOW, INK, 1)
    lure = r.bone('bait', h, (0, 0, .212))
    r.path(lure, [O, (.044, 0, .234), (.195, 0, .334), (.349, 0, .294), (.393, 0, .182)], .029, .019, SEA)
    r.ball(lure, (.393, 0, .08), (.075, .075, .085), YELLOW, glow=2, outline=False)
    r.capped(lure, (.393, 0, .15), (.393, 0, .225), .105, .03, GOLD)
    r.cone(lure, (.393, 0, -.04), (.393, 0, .005), .095, .09, GOLD)
    for i in range(4):
        x, y = .393+.088*cos(i/4+.125), .088*sin(i/4+.125)
        r.limb(lure, (x, y, 0), (x, y, .16), .014, .014, GOLD)
    tail = r.bone('switch', B, (-.447, 0, .082))
    r.path(tail, [O, (-.116, 0, -.064), (-.144, 0, -.269)], .031, .016, '#5b7186')
    r.ear(tail, (-.144, 0, -.265), (.055, .052, .094), INK)
    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 32)
        r.pose(B, (5*sin(p), -6*k, 0), (.09*k, 0, .043*abs(cos(p))))
        r.pose(h, (0, 9+6*sin(2*p)-36*k, 0), (0, 0, .071*k))
        r.pose(lure, (12*cos(p), 13*sin(p-.14)+19*k, 0))
        r.pose(tail, (34*sin(p), 0, 0))
    return r, r.animate(pose, 1.56, 5)


def crust(r, b, x, y, z, size):
    r.cone(b, (x, y, z), (x, y, z+size), size, .63*size, WHITE, seg=7)
    r.ball(b, (x, y, z+size), (.49*size, .49*size, .012), UMBER7, outline=False)


@enemy
def teapot_neighbour():
    r = model(.036)
    r.fluted(B, [(.326, 0), (.35, .058), (.268, .289), (.146, .444), (.211, .638)], '#28465a')
    r.ring(B, (0, 0, .067), .337, .019, SEA)
    r.ring(B, (0, 0, .443), .157, .025, GOLD)
    for i in range(9):
        x, y = cos(i/9), sin(i/9)
        r.cone(B, (.298*x, .298*y, .063), (.127*x, .127*y, .436), .068, .024, SEA)
        if i%3:
            crust(r, B, .327*x, .327*y, .093, .047)
    a = r.bone('porcelain', B, (0, 0, .697))
    r.casing(a, (0, 0, .137), (.269, .254, .221), WHITE)
    r.ring(a, (0, 0, .025), .205, .023, BLUE)
    r.ball(a, (0, 0, .314), (.219, .219, .053), BLUE)
    r.ball(a, (0, 0, .394), .054, GOLD)
    r.ring(a, (-.254, 0, .145), .136, .035, BLUE, (90, 0, 0))
    r.path(a, [(.163, 0, .095), (.337, 0, .086), (.443, 0, .261)], .091, .043, WHITE)
    r.ring(a, (.443, 0, .262), .053, .017, BLUE)
    eyes(r, a, .202, .146, .194, .048, BLUE, None)
    steam = plume(r, a, (.46, 0, .317))
    arms = r.bone('sleeves', B, (0, 0, .57))
    cup = r.bone('saucer', arms, (.355, -.147, -.049))
    r.ball(cup, O, (.175, .175, .025), WHITE)
    r.capped(cup, O, (0, 0, .128), .062, .103, BLUE)
    r.ring(cup, (0, -.102, .084), .046, .016, WHITE, (0, 90, 0))
    r.ball(cup, (0, 0, .13), (.094, .094, .009), UMBER7)
    for s in S:
        r.ball(B, (0, .206*s, .59), .115, SEA)
        r.path(arms, [(0, .206*s, 0), (.127, .284*s, -.184), (.335, -.127, -.097)], .08, .046, '#28465a')
        r.ball(arms, (.34, -.147+.13*s, -.075), .05, WHITE)
    tea = r.bone('pour', a, (.443, 0, .261))
    r.cone(tea, O, (.16, 0, 0), .042, .03, '#e8842c', glow=.9, outline=False)
    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5*cos(p), 0, 9*sin(p)), (0, .041*cos(p), .022*abs(sin(p))))
        r.pose(a, (0, 5*sin(p)+39*max(0, k)+13*min(k, 0), -12*k))
        r.pose(steam, (0, -46*k, 0), (0, 0, .047*sin(p)), .55+.17*cos(p))
        r.pose(arms, (0, 5*sin(2*p)*(1-abs(k))-5*k, 6*k), (.09*max(0, k)-.05*max(0, -k), .03*k, -.02*k))
        r.pose(cup, (0, 4*k, 0))
        r.pose(tea, (0, 90-39*k-5*sin(p), 0), scale=max(.001, k))
    return r, r.animate(pose, 1.03, -5)


@enemy
def pelican_mortar():
    r = model(.695, .24, .148)
    r.plume(B, (-.147, 0, 0), (.333, .214, .196), WHITE)
    r.cone(B, (-.357, 0, .024), (-.614, 0, .098), .13, .039, INK)
    wings = pair(r, 'wing', -.146, .145, .059)
    for s, w in zip(S, wings):
        r.plume(w, (0, .202*s, 0), (.222, .295, .058), WHITE)
        for i in range(4):
            r.ball(w, (.11-.092*i, (.438-.031*i)*s, -.026), (.058, .187, .033), INK, (0, 0, s*(6+10*i)))
    h = r.bone('gun', B, (.063, 0, .03))
    r.path(h, [O, (-.06, 0, .183), (.032, 0, .297)], .113, .102, WHITE)
    r.plume(h, (.082, 0, .291), .161, WHITE)
    eyes(r, h, .186, .101, .321, .047, INK, None)
    r.ball(h, (.333, 0, .073), (.299, .159, .175), '#ff8627', (0, 14, 0))
    r.cone(h, (.142, 0, .278), (.641, 0, .12), .063, .017, YELLOW)
    r.capped(h, (.284, 0, .087), (.564, 0, .424), .115, .103, SLATE7)
    r.ring(h, (.56, 0, .421), .108, .027, INK, (0, 41, 0))
    r.ball(h, (.57, 0, .432), (.095, .095, .016), INK, (0, 41, 0))
    def pose(p, attack):
        k = max(0, cos(p-.625))**6
        bob(r, B, p)
        flap(r, wings, p, 43)
        r.pose(h, (0, -17*k+5*sin(p), 0), (-.088*k, 0, -.069*k))
    return r, r.animate(pose, 1.09, 18)


@enemy
def carousel_seahorse():
    r = model(0, .209, .173)
    pole = r.bone('pole', B)
    r.cone(pole, O, (0, 0, 1.15), .028, .028, GOLD)
    for i in range(11):
        r.cone(pole, (-.021, 0, .026+.1*i), (.021, 0, .067+.1*i), .036, .036, YELLOW)
    r.ball(pole, (0, 0, 1.152), .072, GOLD)
    r.cone(pole, (0, 0, .014), (0, 0, .105), .014, .069, GOLD)
    a = r.bone('horse', B, (.065, 0, .629))
    r.scales(a, O, (.21, .2, .27), MINT)
    r.ball(a, (.12, 0, -.03), (.12, .15, .2), '#d8fff0')
    r.tendril(a, [(0, 0, -.09), (.086, 0, -.283), (-.021, 0, -.412), (-.221, 0, -.39), (-.271, 0, -.262), (-.194, 0, -.201), (-.135, 0, -.274)], .102, .024, MINT)
    r.path(a, [O, (.149, 0, .237), (.102, 0, .382)], .15, .118, MINT)
    for i in range(5):
        r.horn(a, (.08, 0, .136+.072*i), (-.172+.019*i, 0, .205+.083*i), .071, .008, PINK)
    r.scales(a, (.189, 0, .363), (.18, .155, .155), MINT)
    r.cone(a, (.255, 0, .343), (.473, 0, .234), .085, .054, MINT)
    r.ball(a, (.473, 0, .234), (.054, .081, .074), PINK)
    eyes(r, a, .27, .125, .4, .058, WHITE, INK)
    r.ball(a, (-.09, 0, .09), (.185, .235, .095), GOLD)
    for s in S:
        r.ball(a, (-.08, s*.215, -.0), (.12, .035, .12), RED)
        r.ring(a, (-.08, s*.25, -.16), .062, .019, GOLD, (90, 0, 0))
        for i in range(3):
            r.cone(a, (.12, s*.12, .3), (-.02-.03*i, s*(.3-.03*i), .42-.09*i), .055, .012, PINK)
    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (0, 9*sin(p)+13*k, 0), (.088*k, 0, .096*(1-cos(p)) if not attack else .151*(1-k)))
        r.pose(a, (0, -10*cos(p), 0), (0, 0, .059*sin(p)))
        r.pose(pole, (0, 0, 360*p), (0, 0, .04*(1-k)))
    return r, r.animate(pose, .92, 13)



@enemy
def buoy_bouncer():
    r = model(.307)
    r.casing(B, O, (.34, .34, .303), RED)
    r.ring(B, (0, 0, -.031), .344, .041, SLATE7)
    r.capped(B, (0, 0, .084), (0, 0, .289), .315, .248, WHITE)
    r.cone(B, (0, 0, .289), (0, 0, .563), .248, .143, RED)
    r.ring(B, (0, 0, .546), .143, .024, WHITE)
    eyes(r, B, .224, .104, .337, .068)
    mouth(r, B, (.279, 0, .193), .116, .052)
    teeth(r, B, .311, .228, .079, 4, .041)
    bell = r.bone('chime', B, (0, 0, .588))
    r.fluted(bell, [(.151, 0), (.151, .029), (.102, .065), (.082, .156), (.034, .183)], GOLD)
    r.ring(bell, (0, 0, .205), .043, .016, GOLD, (90, 0, 0))
    arms = pair(r, 'hook', 0, .249, .219)
    for s, a in zip(S, arms):
        r.limb(B, (.281, .034*s, .372), (.207, .171*s, .443), .021, .034, INK)
        r.limb(a, O, (.043, .193*s, -.149), .117, .109, PEACH)
        r.limb(a, (.043, .193*s, -.149), (.269, .192*s, -.019), .141, .088, PEACH)
        r.ring(a, (.125, .319*s, -.086), .055, .015, BLUE, (90, 0, 0), outline=False)
        r.box(a, (.125, .325*s, -.086), (.026, .019, .147), BLUE, outline=False)
        r.casing(a, (.314, .175*s, .051), (.143, .126, .146), RED)
        r.ball(a, (.298, .088*s, .019), .067, RED)
    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (16*sin(p), 9*k, 23*k), (.08*k, -.077*sin(p), .013*abs(sin(p))))
        r.pose(bell, (-23*sin(p-.1), -17*k, 0))
        for s, a in zip(S, arms):
            r.pose(a, (0, s*19*cos(p)-18*k, (43 if s == -1 else 9)*k))
    return r, r.animate(pose, 1.37, -9)


@enemy
def anchor_snail():
    r = model(.14, .491, .241)
    r.ball(B, O, (.493, .23, .137), SLATE4)
    r.shell(B, (.314, 0, .106), (.181, .19, .221), IRON)
    mouth(r, B, (.471, 0, .119), .069, .034)
    stalks = pair(r, 'lamp', .337, .089, .212)
    for s, a in zip(S, stalks):
        r.limb(a, O, (.132, .087*s, .252), .034, .023, SLATE4)
        r.cone(a, (.132, .087*s, .21), (.132, .087*s, .341), .069, .067, YELLOW, glow=1.6)
        r.cone(a, (.132, .087*s, .341), (.132, .087*s, .404), .093, .015, GOLD)
        r.ball(a, (.198, .087*s, .275), .026, INK)
    hull = r.bone('hull', B, (-.116, 0, .367))
    r.casing(hull, O, (.367, .295, .373), RUST)
    r.boards(hull, (0, 0, .12), (.691, .563, .22), '#753c2b', bevel=.087)
    r.box(hull, (0, 0, .233), (.751, .599, .056), IRON)
    r.cone(hull, (-.108, 0, .264), (-.164, 0, .501), .081, .091, RED)
    r.ring(hull, (-.164, 0, .491), .091, .022, INK)
    for s in S:
        for i in range(-1, 2):
            r.ring(hull, (.204*i, .283*s, .112), .068, .02, GOLD, (90, 0, 0))
            r.ball(hull, (.204*i, .287*s, .112), (.061, .016, .061), MINT)
        for i in range(6):
            r.ball(hull, (.098*(i-2.5), .282*s, .006), .019, IRON, outline=False)
    a = r.bone('chain', hull, (-.182, -.279, .143))
    for i in range(5):
        r.ring(a, (-.046*i, 0, -.074*i), .052, .017, SLATE4, (90, 0, i%2*56))
    b = r.bone('anchor', a, (-.215, 0, -.372), (0, 35, 0))
    r.limb(b, O, (0, 0, -.237), .034, .032, IRON)
    r.limb(b, (-.124, 0, -.063), (.124, 0, -.063), .022, .022, IRON)
    for s in S:
        r.path(b, [(0, 0, -.237), (s*.137, 0, -.188), (s*.191, 0, -.1)], .034, .028, IRON)
        r.cone(b, (s*.166, 0, -.13), (s*.202, 0, -.038), .061, .002, IRON)
    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, scale=(1+.087*sin(p), 1, 1-.069*sin(p)))
        arc = max(0, k)**1.7
        r.pose(hull, (5*sin(p), 5*cos(p)*(1-abs(k))-9*max(0, -k)+13*arc, 0))
        for s, eye in zip(S, stalks):
            r.pose(eye, (s*9*sin(p), 13*cos(p+s*.15), 0))
        # Round over the smokestack and down in front of the snail's nose.
        r.pose(a, (0, 6*sin(p)+288*arc+26*min(k, 0), 0), (.62*arc, .27*arc, -.02*arc), 1+.1*arc)
        r.pose(b, (0, 12*cos(p)*(1-abs(k))+30*max(0, -k)+22*arc, 0))
    return r, r.animate(pose, 1.54, 10)


@enemy
def kite_ray():
    r = model(.727, .244, .184)
    r.scales(B, (.073, 0, 0), (.336, .224, .103), BLUE)
    r.ball(B, (.116, 0, -.054), (.297, .211, .076), WHITE)
    eyes(r, B, .289, .13, .065, .054)
    wings = pair(r, 'silk', .023, .11, 0)
    for s, w in zip(S, wings):
        r.fin(w, [(.302, 0), (.109, s*.367), (-.157, s*.614), (-.126, s*.277), (-.31, 0)], .046, BLUE)
        r.plate(w, [(.292, 0), (.107, s*.363), (-.158, s*.612), (.037, s*.29)], .051, WHITE, outline=False)
        r.cone(w, (.049, 0, .052), (-.15, s*.588, .034), .021, .016, WOOD)
        r.cone(B, (.28, .103*s, 0), (.466, .215*s, .057), .069, .022, BLUE)
    r.cone(B, (-.307, 0, .087), (.362, 0, .105), .019, .018, WOOD)
    tail = []
    for i in range(3):
        a = r.bone('bow'+str(i), tail[-1] if i else B, (-.189, 0, -.017))
        tail.append(a)
        r.cone(a, O, (-.201, 0, -.018), .018, .014, WHITE)
        for s in S:
            r.cone(a, (-.143, 0, 0), (-.165, .096*s, .027), .017, .059, RED if i%2 == 0 else YELLOW)
    line = r.bone('string', B)
    r.path(line, [O, (-.057, -.1, -.25), (-.264, -.214, -.463), (-.491, -.297, -.612)], .016, .012, PAPER, outline=False)
    def pose(p, attack):
        bob(r, B, p, .072)
        flap(r, wings, p, 29)
        for i, t in enumerate(tail):
            r.pose(t, (0, 12*cos(p-i*.19), 24*sin(p-i*.19)))
        r.pose(line, (11*cos(p), 8*sin(p), 0))
    return r, r.animate(pose, .74, -11)


@enemy
def barnacle_pram():
    r = model(.201, .402, .325)
    wheels = []
    for s in S:
        for x in (-.269, .269):
            w = r.bone(f'wheel{s}{x}', B, (x, .281*s, 0))
            wheels.append((w, x))
            r.ring(w, O, .173, .027, SLATE7, (90, 0, 0))
            r.ball(w, O, .049, GOLD)
            for i in range(4):
                x1, z = .17*cos(i/8), .17*sin(i/8)
                r.cone(w, (-x1, 0, -z), (x1, 0, z), .012, .012, PAPER, outline=False)
    a = r.bone('hood', B, (0, 0, .081))
    r.casing(a, (0, 0, .188), (.449, .299, .202), INK)
    r.bind(a, (0, 0, .265), (.858, .56, .074), RUST)
    r.shell(a, (-.229, 0, .389), (.274, .307, .357), SLATE7)
    r.ball(a, (-.033, 0, .435), (.088, .275, .272), '#792e49')
    r.ball(a, (.008, 0, .436), (.079, .241, .234), INK)
    teeth(r, a, .041, .636, .149, 6, .081)
    for s in S:
        r.path(a, [(-.332, .214*s, .199), (-.546, .214*s, .521), (-.619, .214*s, .521)], .022, .024, GOLD)
        for i in range(4):
            crust(r, a, -.302+.19*i, s*.252, .286, .043+.024*(i%2))
        crust(r, a, -.241, s*.122, .699, .076)
    r.cone(a, (-.619, -.215, .521), (-.619, .215, .521), .032, .032, UMBER7)
    hands = pair(r, 'reach', .048, .099, .347, a)
    for h in hands:
        r.limb(h, O, (.152, 0, .06), .05, .039, PINK)
        hand(r, h, (.152, 0, .06), .865)
    def pose(p, attack):
        k = swing(p) if attack else 0
        pitch = 38*max(k, 0)
        r.pose(B, (0, -pitch, 0), (0, 0, .269*sin(pitch/360)))
        for w, x in wheels:
            wheel(r, w, p)
        r.pose(a, (4*sin(p), 6*k, 0), (0, 0, .042*abs(cos(p))))
        for s, h in zip(S, hands):
            r.pose(h, (s*19*cos(p), 24*s*sin(p)+14*k, 0))
    return r, r.animate(pose, 1.05, 6)



@enemy
def two_ended_shark():
    r = model(.528, .421, .268)
    r.scales(B, O, (.464, .264, .222), IRON)
    r.horn(B, (0, 0, .107), (-.087, 0, .467), .129, .006, SLATE4)
    heads, legs = [], []
    for end in S:
        h = r.bone('nose'+str(end), B, (end*.24, 0, 0), (0, 0, 90-90*end))
        r.sweep(h, [(x,0,z) for x,z in ((-.143,.03),(.065,.05),(.194,.068),(.331,.059),
                                         (.42,.034),(.481,.016))],
                [(.115,.121),(.246,.219),(.255,.175),(.211,.108),(.132,.065),(.051,.031)],
                IRON, across=(0,1,0), n=22)
        for s in S:
            for i in range(3):
                x = .079+.048*i
                r.path(h, [(x,.20*s,.17),(x-.024,.249*s,.064),(x,.219*s,-.022)], .013,.005, INK)
        r.ball(h, (.182, 0, -.048), (.254, .213, .089), '#772940')
        eyes(r, h, .335, .201, .089, .054)
        teeth(r, h, .387, -.046, .119, 5, .091)
        j = r.bone('chin'+str(end), h)
        heads.append((h, j, end))
        r.ball(j, (.165, 0, -.134), (.257, .207, .083), WHITE)
        teeth(r, j, .357, -.116, .117, 5, .071, 1)
        for s in S:
            f = r.bone(f'knee{end}{s}', B, (end*.214, s*.133, -.108))
            legs.append((f, end*s))
            r.limb(f, O, (.031, 0, -.219), .114, .073, PEACH)
            r.limb(f, (.031, 0, -.219), (-.02, 0, -.374), .083, .053, PEACH)
            r.paw(f, (.042, 0, -.372), (.135, .068, .05), PEACH)
            for i in range(3):
                r.cone(f, (0, 0, -.054*i), (.013, 0, -.054*(i+1)), .132, .123, RED if i != 1 else WHITE)
            r.horn(h, (.051, .148*s, .019), (-.124, .383*s, -.038), .076, .006, SLATE4)
    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (6*cos(p), 6*k, 0), (.113*k, 0, .043*abs(cos(p))))
        for f, s in legs:
            r.pose(f, (0, s*31*sin(p), 0), (0, 0, .052*max(0, s*cos(p))))
        for h, j, end in heads:
            r.pose(h, (0, end*6*sin(p)+(17 if end == 1 else -28)*k, 0))
            r.pose(j, (0, 14+12*cos(p+end*.18)-end*18*k, 0))
    return r, r.animate(pose, 1.26, 17)


@enemy
def tram_walrus():
    r = model(.338, .468, .32)
    r.fur(B, (-.067, 0, -.085), (.491, .307, .226), UMBER7)
    r.bind(B, (-.087, 0, .16), (.893, .61, .472), RED, bevel=.075)
    r.box(B, (-.087, 0, .405), (.948, .674, .071), PAPER)
    r.box(B, (-.087, 0, .071), (.914, .63, .042), GOLD)
    pole = r.bone('wire', B, (-.034, 0, .423))
    r.limb(pole, O, (-.286, 0, .201), .022, .018, SLATE7)
    spark(r, pole, (-.286, 0, .211))
    flippers = pair(r, 'flipper', .147, .203, -.194)
    for s, f in zip(S, flippers):
        r.ball(f, (.08, s*.129, -.052), (.154, .223, .072), WOOD, (0, 0, -s*34))
        for i in range(4):
            x = -.399+.206*i
            r.box(B, (x, .308*s, .243), (.165, .023, .2), '#ffdc6b', glow=1.1)
            r.ball(B, (x, .331*s, .208), (.069, .042, .079), PINK)
            for t in S:
                r.ball(B, (x+.03*t, .369*s, .225), .018, INK, outline=False)
                r.cone(B, (x, .34*s, .263), (x+.056*t, .344*s, .331), .012, .005, RED, outline=False)
    h = r.bone('tusks', B, (.349, 0, .051))
    r.mane(h, O, (.261, .306, .289), '#894931')
    eyes(r, h, .188, .166, .11, .069)
    for s in S:
        r.horn(h, (.239, .147*s, -.039), (.32, .196*s, -.363), .066, .008, WHITE)
        r.ball(h, (.233, .102*s, -.014), (.131, .154, .119), WOOD)
        for i in range(3):
            r.cone(h, (.332, .162*s, .029-.037*i), (.364, .314*s, .014-.064*i), .014, .006, PAPER, outline=False)
    r.ball(h, (.339, 0, .056), (.061, .104, .053), INK)
    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (6*sin(p), 3*cos(p), 0), (.053*k, 0, .034*abs(sin(p))))
        for s, f in zip(S, flippers):
            r.pose(f, (s*12*cos(p), 0, 26*s*sin(p)), (0, 0, .059*max(0, cos(p))))
        r.pose(h, (0, -14+21*k+6*sin(p), 0), (0, 0, .041-.039*k))
        r.pose(pole, (0, 12*sin(p-.2), 0))
    return r, r.animate(pose, 1.54, 4)


@enemy
def lobster_piano():
    r = model(.283, .344, .424)
    step = scuttle(r, B, 4, .283, .401, .146, RED, .045)
    r.bind(B, (-.08, 0, .308), (.369, .732, .659), '#39424f', bevel=.045)
    for y in (-.27, .27):
        r.box(B, (-.268, y, .308), (.025, .045, .56), GOLD, bevel=.008, outline=False)
    for z in (.05, .56):
        r.box(B, (-.268, 0, z), (.025, .58, .045), GOLD, bevel=.008, outline=False)
    r.box(B, (-.08, 0, .638), (.419, .791, .066), '#5a6674')
    r.box(B, (.109, 0, .401), (.021, .646, .03), GOLD)
    r.bind(B, (.179, 0, .189), (.305, .771, .132), '#39424f')
    for i in range(11):
        y = .064*(i-5)
        r.box(B, (.229, y, .266), (.247, .059, .112), '#ffe9b0', bevel=.009, outline=False)
        if i%7 not in (2, 6) and i != 10:
            r.box(B, (.175, y+.031, .347), (.137, .031, .047), INK, bevel=.006, outline=False)
    claws = pair(r, 'pincer', -.058, .32, .173)
    eyes(r, B, .117, .218, .819, .07, '#ffb948')
    for s, a in zip(S, claws):
        r.limb(B, (0, .174*s, .659), (.065, .218*s, .802), .041, .03, RED)
        r.ball(B, (.065, .218*s, .819), .081, RED)
        r.tendril(B, [(.05,.218*s,.815),(-.035,.316*s,.931),(-.161,.436*s,.968),
                      (-.27,.48*s,.916)], .022, .003, RED)
        r.path(a, [O, (.214, .169*s, .014), (.426, .121*s, .186)], .069, .054, RED)
        r.shell(a, (.433, .106*s, .229), (.113, .134, .105), RED)
        for j in S:
            r.cone(a, (.431+.063*j, .054*s, .222), (.387+.056*j, -.132*s, .17+.04*j), .065, .007, RED)
    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p)
        hit, back = max(0, k), max(0, -k)
        r.pose(B, (4*sin(p)*(1-abs(k)), 9*hit-11*back, 0), (0, 0, .02*abs(cos(p))*(1-abs(k))+.03*abs(k)))
        for s, a in zip(S, claws):
            r.pose(a, (0, 19*hit-62*back if attack else 11*s*sin(2*p), -s*(2+6*cos(p))*(1-abs(k))-s*(6*hit-8*back)), (-.05*hit, 0, .06*back-.02*hit), 1+.12*abs(k))
    return r, r.animate(pose, 1.28, -18)


@enemy
def gulls_in_coat():
    r = model(.137)
    coat = '#ca9e67'
    feet = pair(r, 'web', 0, .099, .032, 'root')
    for f in feet:
        r.cone(f, O, (0, 0, .161), .034, .026, YELLOW)
        r.plate(f, [(-.038, 0), (.129, -.086), (.109, -.027), (.159, 0), (.11, .028), (.13, .081)], .04, '#ff8723')
    r.pleats(B, [(.261, 0), (.206, .321), (.248, .531), (.173, .617)], coat)
    r.ring(B, (0, 0, .274), .218, .026, UMBER7)
    for s in S:
        r.cone(B, (.132, .211*s, .656), (.22, .029*s, .343), .096, .013, PAPER, seg=5)
        r.limb(B, (0, .206*s, .481), (.018, .276*s, .209), .094, .074, coat)
        for i in range(3):
            r.ball(B, (.057-.052*i, .287*s, .133), (.033, .053, .11-.016*i), INK)
        for i in range(3):
            r.ball(B, (.227, s*.076, .09+.112*i), .021, UMBER7)
    birds = []
    for i in range(3):
        h = r.bone('gull'+str(i), B, (.147-.076*i, (-.098, -.035, .043)[i], .612+.18*i))
        birds.append(h)
        r.plume(h, O, (.164, .153, .138), WHITE)
        eyes(r, h, .113, .096, .041, .032, INK, None)
        r.cone(h, (.123, 0, -.014), (.349, 0, -.048), .063, .017, '#ff9625')
        r.ball(h, (.307, 0, -.042), .028, RED)
    r.fluted(h, [(.201, .081), (.201, .106), (.143, .107), (.12, .229), (.086, .203)], UMBER7)
    r.ring(h, (0, 0, .138), .133, .022, INK)
    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=12)
        for i, h in enumerate(birds):
            r.pose(h, (0, 9*sin(p-.13*i)+31*k, (-26, 17, -8)[i]+9*cos(p-.2*i)),
                   (.113*k+.028*sin(p-.17*i), .035*cos(p-.17*i), 0))
    return r, r.animate(pose, 1.01, -4)


def bottle_postman():
    r = model(.2, .27, .25)
    r.fluted(B, [(.2, 0), (.245, .03), (.25, .4), (.2, .5), (.09, .58), (.085, .7)], '#4fd39a', alpha=.5)
    r.ring(B, (0, 0, .025), .225, .03, '#1c7a58')
    r.ring(B, (0, 0, .43), .235, .018, '#1c7a58')
    r.ring(B, (0, 0, .7), .088, .03, '#1c7a58')
    r.cone(B, (-.03, 0, .06), (-.03, 0, .5), .15, .15, PAPER)
    r.ring(B, (-.03, 0, .24), .15, .022, RED)
    r.capped(B, (0, 0, .69), (0, 0, .8), .07, .095, '#d99a5b')
    cap = r.bone('cap', B, (0, 0, .8))
    r.fluted(cap, [(.13, 0), (.135, .05), (.185, .1), (.17, .135), (.02, .15)], BLUE)
    r.ball(cap, (.13, 0, .025), (.13, .13, .02), INK)
    r.ball(cap, (.165, 0, .09), .035, YELLOW, outline=False)
    eyes(r, B, .232, .095, .37, .07, WHITE)
    mouth(r, B, (.25, 0, .245), .065, .035)
    bag = r.bone('bag', B, (0, .27, .2))
    r.bind(bag, (0, .03, -.03), (.25, .1, .2), WOOD, bevel=.03)
    r.box(bag, (.02, .085, .01), (.24, .02, .1), RUST)
    feet = pair(r, 'boot', 0, .115, .07, 'root')
    for f in feet:
        r.cone(f, O, (0, 0, .15), .06, .07, UMBER7)
        r.ball(f, (.05, 0, -.02), (.13, .085, .06), UMBER7)
    arm = r.bone('arm', B, (.03, -.25, .3))
    r.limb(arm, O, (.16, -.07, -.05), .04, .035, BLUE)
    r.ball(arm, (.18, -.07, -.04), .055, PEACH)
    r.box(arm, (.25, -.08, .03), (.035, .27, .18), WHITE, bevel=.008)
    r.plate(arm, [(-.12, .08), (.12, .08), (0, -.03)], .012, RED, (.272, -.08, .03), (90, 0, 90))

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=9)
        r.pose(cap, (0, 6*sin(p, -.15), 0), (0, 0, .03*max(0, k)))
        r.pose(bag, (12*sin(p, -.15), 0, 0))
        r.pose(arm, (0, 10*sin(p)-55*max(0, -k)+25*max(0, k), 35*k), (.05*max(0, k), 0, 0))
    return r, r.animate(pose, .92, -4)


ENEMIES['bottle_postman'] = (bottle_postman, 128, 1.6, True)


def sawfish_logger():
    r = model(.3, .34, .3)
    r.scales(B, (0, 0, .2), (.25, .28, .34), '#4f8fc4')
    r.pleats(B, [(.22, -.1), (.29, .02), (.3, .24), (.21, .4)], RED)
    for z in (.0, .13, .26):
        r.ring(B, (0, 0, z), .287-.04*(z > .2), .017, INK)
    for a in (-.45, .45):
        r.box(B, (.27, a*.42, .14), (.035, .035, .33), INK, (0, -4, 0), outline=False)
    head = r.bone('head', B, (.06, 0, .5))
    r.scales(head, (.02, 0, 0), (.27, .22, .19), '#4f8fc4')
    r.ball(head, (.05, 0, -.07), (.23, .19, .12), WHITE)
    r.bind(head, (.5, 0, 0), (.62, .11, .05), IRON, bevel=.015)
    for i in range(6):
        for s in S:
            r.cone(head, (.27+.1*i, s*.045, 0), (.29+.1*i, s*.15, 0), .036, .004, WHITE, seg=6)
    eyes(r, head, .15, .15, .1, .065, WHITE)
    r.fluted(head, [(.17, 0), (.18, .06), (.12, .13), (.02, .15)], '#3a3f55', (-.07, 0, .13))
    r.ball(head, (-.07, 0, .3), .045, RED)
    r.fin(B, [(0, 0), (-.27, .1), (-.2, -.16)], .05, '#326a9e', (-.2, 0, .3), (90, 0, 0))
    tail = r.bone('tail', B, (-.2, 0, -.02))
    r.limb(tail, O, (-.18, 0, -.06), .13, .06, '#4f8fc4')
    r.fin(tail, [(0, 0), (-.18, .2), (-.12, 0), (-.18, -.13)], .05, '#326a9e', (-.17, 0, -.05), (90, 0, 0))
    arms = pair(r, 'arm', .03, .27, .25)
    for s, a in zip(S, arms):
        r.limb(a, O, (.1, s*.07, -.2), .075, .06, RED)
        r.ball(a, (.12, s*.07, -.25), (.09, .07, .07), '#4f8fc4')
    feet = pair(r, 'boot', 0, .14, .08, 'root')
    for f in feet:
        r.capped(f, O, (0, 0, .2), .08, .09, '#324a80')
        r.ball(f, (.06, 0, -.02), (.15, .095, .07), WOOD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, .5*k, roll=7)
        r.pose(head, (0, 5*sin(2*p)+32*k, 8*sin(p)*(1-abs(k))))
        r.pose(tail, (0, 0, 20*sin(p, -.15)))
        for s, a in zip(S, arms):
            r.pose(a, (0, 22*s*sin(p)*(1-abs(k))-35*abs(k), 0))
    return r, r.animate(pose, 1.26, 13)


ENEMIES['sawfish_logger'] = (sawfish_logger, 128, 1.6, True)

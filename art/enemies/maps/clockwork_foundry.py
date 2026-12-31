"""Clockwork Foundry. The night shift winds itself."""
from rig import Rig
from enemies import sin, cos, swing, INK, GOLD, PAPER, SLATE7, UMBER7
from bodies import eyes, mouth, waddle, quadruped, scuttle, flap, hop, sway, bob, wheel

B, O, S = 'body', (0, 0, 0), (-1, 1)
SIDE, FRONT = (90, 0, 0), (0, 90, 0)
RED, TIN, COPPER, WOOD = '#e13442', '#bed6df', '#c56639', '#914927'
JADE, MINT, PINK = '#24836c', '#73ffbd', '#ff91ad'


def model(z, x=.32, y=.28):
    r = Rig(.013)
    r.shadow(x, y)
    r.bone(B, loc=(0, 0, z))
    return r


def pair(r, name, x, y, z, parent=B):
    return [r.bone(f'{name}{s}', parent, (x, s*y, z)) for s in S]


def key(r, x, z, loops=2):
    b = r.bone('key', B, (x, 0, z))
    r.cone(b, O, (-.21, 0, 0), .043, .03, GOLD)
    for i in range(loops):
        r.ring(b, (-.24, 0, .079*(2*i-loops+1)), .074, .024, GOLD, SIDE)
    return b


def coil(r, b, length, radius, wire, color):
    def point(i):
        return (radius*cos(i/10), radius*sin(i/10), length*i/30)
    for i in range(30):
        r.cone(b, point(i), point(i+1), wire, wire, color, outline=False)


def dial(r, parent, loc, size, rot=O):
    b = r.bone('dial'+parent, parent, loc, rot)
    r.cone(b, (0, 0, -.05), O, size, size, GOLD)
    r.ring(b, O, size*.91, .023, GOLD)
    r.ball(b, O, (.86*size, .86*size, .019), PAPER, outline=False)
    for i in range(8):
        r.ball(b, (.7*size*cos(i/8), .7*size*sin(i/8), .014), .016, INK, outline=False)
    h = r.bone('hands'+parent, b, (0, 0, .025))
    r.limb(h, O, (0, .68*size, 0), .023, .013, INK, outline=False)
    r.cone(h, O, (.44*size, -.23*size, 0), .023, .015, RED, outline=False)
    return h


def tin_drummer():
    r = model(.44)
    feet = pair(r, 'boot', 0, .115, .063, 'root')
    arms = pair(r, 'stick', .07, .324, .055)
    wind = key(r, -.245, .036)
    r.cone(B, (0, 0, -.164), (0, 0, .164), .29, .29, RED)
    for i in range(12):
        def peg(j):
            return (.304*cos(j/12), .304*sin(j/12), .145*(-1)**j)
        r.cone(B, peg(i), peg(i+1), .022, .022, PAPER, outline=False)
    for s, f, a in zip(S, feet, arms):
        r.ring(B, (0, 0, s*.157), .29, .029, GOLD)
        r.box(f, (.035, 0, 0), (.23, .15, .12), INK, bevel=.04)
        r.cone(f, O, (0, 0, .32), .064, .076, SLATE7)
        r.ball(a, O, .077, GOLD)
        r.limb(a, O, (.394, -.12*s, 0), .023, .032, WOOD)
        r.ball(a, (.405, -.12*s, 0), .061, PAPER)
        r.ball(B, (.194, s*.073, .26), (.038, .09, .037), INK, (s*19, 0, 0))
    r.ball(B, (0, 0, .323), .208, '#ffd89f')
    eyes(r, B, .196, .087, .35, .045, INK, None)
    r.lathe(B, [(.243, .43), (.243, .467), (.18, .47), (.216, .725)], SLATE7)
    r.ring(B, (0, 0, .493), .188, .019, GOLD)
    r.gear(B, (.203, 0, .607), .078, GOLD, rot=FRONT)
    r.ball(B, (.13, 0, .767), (.062, .056, .116), RED, (0, -26, 0))

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .095, .09, 4)
        r.pose(wind, (360*p, 0, 0))
        for s, a in zip(S, arms):
            r.pose(a, (0, -21+19*k+s*(39*cos(3*p) if attack else 23*sin(p)), 0))
    return r, pose


def cuckoo_chick():
    r = model(.65, .15, .105)
    r.outline = .008
    r.ball(B, (.051, 0, 0), (.172, .142, .146), GOLD)
    r.ball(B, (.108, 0, .068), .137, GOLD, outline=False)
    r.ball(B, (.155, 0, -.041), (.079, .113, .09), PAPER)
    eyes(r, B, .202, .082, .098, .032, INK, None)
    for s in S:
        r.cone(B, (.207, 0, .046), (.361, 0, .044+s*.065), .045, 0, RED)
    wings = pair(r, 'wing', .022, .114, .026)
    for s, w in zip(S, wings):
        r.ball(w, (-.049, .072*s, 0), (.087, .119, .034), JADE, (0, 0, 29*s))
    spring = r.bone('spring', B, (-.064, 0, 0), (0, -74, 0))
    coil(r, spring, .254, .06, .015, TIN)
    tail = r.bone('tail', spring, (0, 0, .258))
    r.gear(tail, O, .112, GOLD, 7, .031, SIDE)
    r.ball(tail, O, .045, RED)

    def pose(p, attack):
        r.pose(B, (8*sin(p), 14*cos(2*p), 0), (.055*sin(2*p), 0, .072*sin(p)))
        flap(r, wings, 2*p, 53, 12)
        r.pose(spring, (0, 16*sin(p), 0), scale=(1, 1, 1+.26*cos(2*p)))
        wheel(r, tail, p)
    return r, pose


def pocketwatch_scarab():
    r = model(.22, .45, .35)
    step = scuttle(r, B, 3, .22, .346, .152, GOLD)
    r.ball(B, O, (.357, .27, .164), '#174852')
    r.ball(B, (.291, 0, .033), (.156, .207, .14), SLATE7)
    eyes(r, B, .409, .113, .079, .053, MINT, None, 1.4)
    for s in S:
        r.path(B, [(.37, s*.102, 0), (.52, s*.157, -.046), (.59, s*.064, .034)], .042, .006, GOLD)
    hands = dial(r, B, (-.061, 0, .173), .296)
    lid = r.bone('lid', B, (-.331, 0, .17))
    r.ball(lid, (.268, 0, 0), (.289, .286, .063), GOLD)
    r.ring(lid, (.268, 0, -.051), .208, .018, COPPER)
    r.gear(lid, (.268, 0, -.07), .127, COPPER)
    chain = []
    for i in range(5):
        b = r.bone(f'link{i}', chain[-1] if i else B, (-.077, 0, 0) if i else (-.28, 0, -.13))
        r.ring(b, O, .051, .014, GOLD, (i%2*90, 0, 0))
        chain.append(b)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p, k)
        r.pose(B, (4*sin(p), 7*k, 0), (.075*k, 0, .022*abs(sin(p))))
        r.pose(lid, (0, -69+60*k if attack else -103+9*sin(p), 0))
        r.pose(hands, (0, 0, -360*p))
        sway(r, chain, p, 4, 17)
    return r, pose


def unicycle_bear():
    FUR = '#bd7340'
    r = model(.656, .25, .21)
    axle = r.bone('gear', loc=(0, 0, .244))
    r.gear(axle, O, .249, GOLD, 11, .089, SIDE)
    r.ring(axle, O, .144, .023, FUR, SIDE)
    r.ball(axle, O, .081, SLATE7)
    wind = key(r, -.153, .026, 1)
    r.ball(B, O, (.202, .208, .243), FUR)
    r.ball(B, (.134, 0, .007), (.088, .157, .174), GOLD)
    r.ball(B, (.03, 0, .265), .221, FUR)
    r.ball(B, (.225, 0, .224), (.087, .126, .088), '#f7be76')
    r.ball(B, (.308, 0, .25), .043, INK)
    eyes(r, B, .208, .105, .315, .041)
    r.cone(B, (.02, 0, .441), (-.025, 0, .58), .12, .099, RED)
    r.path(B, [(-.024, 0, .58), (-.09, -.113, .573), (-.108, -.141, .49)], .017, .024, INK)
    arms = pair(r, 'paw', 0, .16, .11)
    feet = pair(r, 'pedal', 0, .148, .244, 'root')
    for s, a, f in zip(S, arms, feet):
        r.ball(B, (.013, s*.184, .403), .087, FUR)
        r.limb(a, O, (.068, s*.328, -.035), .079, .098, FUR)
        for i in range(3):
            r.ball(a, (.085, s*(.08+i*.075), .045), .03, GOLD, outline=False)
        r.ball(f, O, (.114, .066, .068), FUR)
        r.cone(f, O, (0, 0, .294), .051, .073, FUR)
        r.cone(axle, O, (0, .144*s, .094*s), .02, .029, SLATE7)

    def pose(p, attack):
        k = swing(p) if attack else 0
        wheel(r, axle, p)
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose(B, (12*sin(p)*still, 17*hit-9*back, 24*k), (.06*k, .044*cos(p), .021*cos(2*p)))
        r.pose(wind, (360*p, 0, 0))
        for s, a, f in zip(S, arms, feet):
            r.pose(f, (0, s*19*sin(p), 0), (.094*s*sin(p), 0, .094*s*cos(p)))
            r.pose(a, (s*16*cos(p)*still+(62*back-30*hit if s < 0 else 20*abs(k)), 34*hit if s < 0 else 0, 72*hit-30*back if s < 0 else 0), scale=1+.2*hit*(s < 0))
    return r, pose


def scissor_crane():
    r = model(.49, .36)
    r.ball(B, (-.125, 0, .023), (.297, .167, .146), TIN)
    legs = pair(r, 'compass', -.08, .094, 0)
    for s, l in zip(S, legs):
        r.limb(l, O, (-.117, 0, -.208), .046, .032, SLATE7)
        r.ball(l, (-.117, 0, -.208), .048, GOLD)
        r.cone(l, (-.117, 0, -.208), (.035, 0, -.477), .032, .014, TIN)
        r.limb(l, (.035, 0, -.465), (.17, 0, -.478), .022, .013, SLATE7)
        for i in range(3):
            r.cone(B, (.022-.06*i, s*.125, .09-.052*i), (-.532+.05*i, s*.2, .178-.094*i),
                   .069, .004, TIN if i != 1 else SLATE7, seg=4)
    n = r.bone('neck', B, (.039, 0, .068))
    r.path(n, [O, (.11, 0, .153), (.039, 0, .325), (.128, 0, .451)], .066, .044, TIN)
    h = r.bone('head', n, (.15, 0, .447))
    r.ball(h, O, .125, TIN)
    r.ball(h, (-.025, 0, .113), (.114, .081, .045), RED)
    eyes(r, h, .088, .094, .046, .041, GOLD)
    blades = pair(r, 'blade', .149, .017, -.034, h)
    for s, b in zip(S, blades):
        r.plate(b, [(-.06, -.03*s), (.2, -.012*s), (.6, 0), (.46, .06*s), (.24, .1*s), (0, .09*s)], .042, ('#8fa9b8', '#e4f1f6')[s > 0], rot=SIDE, metal=.4)
        r.limb(b, O, (-.13, .05*s, -.13*s), .036, .034, RED)
        r.ring(b, (-.21, .06*s, -.2*s), .092, .031, RED, SIDE)
    r.cone(h, (.15, -.055, -.034), (.15, .055, -.034), .062, .062, GOLD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (3*sin(p), 0, 0), (0, 0, .019*cos(2*p)))
        hit, back = max(0, k), max(0, -k)
        if attack:
            r.pose(B, (3*sin(p), 0, 0), (-.05*hit, 0, .019*cos(2*p)))
        r.pose(n, (0, 42*hit-20*back+6*sin(p)*(1-abs(k)), 0))
        r.pose(h, (0, 13-26*hit+14*back, 0))
        for s, l, b in zip(S, legs, blades):
            r.pose(l, (0, 24*s*sin(p), 0), (0, 0, .098*max(0, s*cos(p))))
            r.pose(b, (0, -s*((9+8*sin(2*p))*(1-abs(k))+34*back+1*hit), 0))
    return r, pose



def spokes(r, b, size, color):
    r.ring(b, O, size, size*.145, color, SIDE)
    for i in range(3):
        r.box(b, O, (size*2, .034, .032), color, (0, i*60, 0), outline=False)
    r.ball(b, O, size*.29, GOLD)


def plume(r, parent, loc, rot=O, color='#e5fbff'):
    b = r.bone('puff'+parent, parent, loc, rot)
    for i in range(4):
        r.ball(b, (.046*sin(i/3), 0, i*.088), .057+i*.024, color, alpha=.62)
    return b


def typist_spider():
    r = model(.298, .476, .52)
    step = scuttle(r, B, 4, .298, .475, .21, SLATE7, .036)
    r.box(B, O, (.621, .636, .203), INK, bevel=.067)
    r.box(B, (-.139, 0, .138), (.342, .602, .26), SLATE7, bevel=.054)
    r.cone(B, (-.166, -.389, .257), (-.166, .389, .257), .068, .068, INK)
    page = r.bone('page', B, (-.144, 0, .26))
    r.box(page, (0, 0, .185), (.028, .46, .374), PAPER)
    for i in range(4):
        r.box(page, (.02, -.025*(i%2), .08+i*.054), (.014, .34-.05*(i%2), .017), INK, outline=False)
    for i in range(3):
        for j in range(5-i%2):
            x, y, z = .289-.104*i, .116*(j-2+.5*(i%2)), .082+.066*i
            r.ball(B, (x, y, z), (.063, .056, .054), PAPER)
            r.ball(B, (x+.04, y, z+.03), .029, INK, outline=False)
    bars = pair(r, 'hammer', .061, .272, .123)
    for s, a in zip(S, bars):
        r.ball(B, (-.166, s*.394, .257), .071, RED)
        r.cone(a, O, (.433, .092*s, 0), .024, .021, TIN)
        r.box(a, (.44, .092*s, 0), (.083, .098, .138), TIN)
        r.box(a, (.484, .092*s, 0), (.022, .054, .076), INK)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p, k)
        r.pose(B, (4*sin(p), 9*k, 4*cos(p)), (.052*k, 0, .032*abs(sin(p))))
        r.pose(page, (6*sin(p), -23+13*cos(2*p), 0))
        for s, a in zip(S, bars):
            r.pose(a, (0, -31+42*k+s*16*cos(3*p) if attack else 11*s*sin(p), -s*17*k))
    return r, pose


def gramophone_snail():
    r = model(.124, .52, .268)
    r.ball(B, O, (.556, .227, .127), COPPER)
    r.ball(B, (.358, 0, .153), (.169, .182, .245), COPPER, (0, 19, 0))
    mouth(r, B, (.515, 0, .164), .084, .047)
    stalks = pair(r, 'stalk', .402, .084, .28)
    for s, a in zip(S, stalks):
        r.limb(a, O, (.097, .082*s, .203), .034, .024, COPPER)
        r.ball(a, (.097, .082*s, .203), .072, PAPER)
        r.ball(a, (.152, .096*s, .204), .037, INK, outline=False)
    disc = r.bone('record', B, (-.124, 0, .217))
    r.cone(disc, (0, 0, -.087), O, .26, .374, INK)
    for size in (.235, .313):
        r.ring(disc, O, size, .009, SLATE7, outline=False)
    r.cone(disc, O, (0, 0, .017), .125, .125, RED)
    r.ball(disc, (.074, 0, .017), .026, PAPER)
    r.path(B, [(-.38, -.119, .181), (-.38, -.119, .303), (-.07, -.242, .279), (-.06, -.24, .225)], .032, .016, TIN)
    horn = r.bone('horn', B, (-.333, .07, .211))
    r.path(horn, [O, (-.139, 0, .166), (-.124, 0, .329), (0, 0, .4)], .056, .077, GOLD)
    bell = r.bone('bell', horn, (0, 0, .398), (0, 63, -24))
    r.lathe(bell, [(.071, 0), (.093, .164), (.167, .292), (.315, .419)], GOLD, n=10, smooth=False)
    r.cone(bell, (0, 0, .42), (0, 0, .426), .29, .29, WOOD, seg=10, outline=False)
    r.ring(bell, (0, 0, .427), .308, .03, GOLD, n=10)
    r.ball(bell, (0, 0, .428), (.145, .145, .016), UMBER7, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (0, 0, 5*sin(p)), scale=(1+.067*sin(p), 1, 1-.073*sin(p)))
        r.pose(disc, (0, 0, -360*p))
        r.pose(horn, (8*sin(p), 24*k+5*cos(p), 18*sin(p)))
        r.pose(bell, scale=1+.168*max(0, k))
        sway(r, stalks, p, 16, 8)
    return r, pose


def waltzing_press():
    r = model(.461, .31, .315)
    legs = pair(r, 'pointe', 0, .112, 0)
    for s, l in zip(S, legs):
        r.limb(l, O, (.054, 0, -.176), .056, .032, PAPER)
        r.limb(l, (.054, 0, -.176), (-.049, 0, -.368), .042, .027, PAPER)
        r.ball(l, (0, 0, -.397), (.119, .062, .05), PINK, (0, 22, s*26))
        r.ring(l, (-.026, 0, -.321), .039, .017, PINK)
    for z in (0, .56):
        r.box(B, (0, 0, z), (.527, .598, .115), JADE, bevel=.037)
    r.box(B, (-.188, 0, .28), (.124, .532, .56), JADE)
    r.box(B, (.049, 0, .066), (.41, .507, .024), PAPER)
    die = r.bone('die', B, (.059, 0, .335))
    r.box(die, O, (.456, .512, .129), JADE)
    r.box(die, (0, 0, -.067), (.485, .55, .06), GOLD)
    r.cone(die, O, (0, 0, .4), .069, .069, TIN)
    eyes(r, B, .255, .138, .575, .062)
    drive = r.bone('flywheel', B, (-.132, -.334, .337))
    spokes(r, drive, .221, RED)
    ribbon = r.bone('proof', B, (-.237, .072, .102))
    r.plate(ribbon, [(0, 0), (-.197, -.07), (-.419, .038), (-.522, .024), (-.416, .094), (-.192, -.021), (0, .054)], .215, PAPER, rot=SIDE)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back = max(0, k), max(0, -k)
        r.pose(B, (5*sin(p)*(1-abs(k)), 20*hit-10*back, 9*sin(p)*(1-abs(k)) if attack else 360*p), (.1*hit, 0, .026*abs(sin(p))-.03*hit), (1+.1*hit, 1+.1*hit, 1-.13*hit+.05*back))
        wheel(r, drive, p)
        r.pose(die, loc=(0, 0, .08*back-.19*hit+.045*sin(2*p)*(1-abs(k))))
        sway(r, [ribbon], p, 18, 19)
        for s, l in zip(S, legs):
            r.pose(l, (s*11, 51*max(0, s*sin(p)), s*17), (0, 0, .056*max(0, s*cos(p))))
    return r, pose


def hook_monkey():
    r = model(.429, .36, .44)
    r.ball(B, O, (.143, .143, .247), GOLD, (0, 23, 0))
    r.ball(B, (.113, 0, .23), (.181, .205, .192), WOOD)
    r.ball(B, (.251, 0, .173), (.117, .147, .091), GOLD)
    mouth(r, B, (.338, 0, .151), .082, .022)
    eyes(r, B, .252, .089, .275, .061)
    tail = r.bone('curl', B, (-.093, 0, -.117))
    r.path(tail, [O, (-.275, 0, .072), (-.398, 0, .322), (-.291, 0, .447), (-.187, 0, .367), (-.23, 0, .286)], .043, .023, GOLD)
    arms = pair(r, 'chain', .032, .224, .104)
    legs = pair(r, 'leg', -.05, .091, -.1)
    for s, a in zip(S, arms):
        r.ball(B, (.083, s*.195, .26), .094, GOLD)
        leg = f'leg{s}'
        r.path(leg, [O, (.09, s*.07, -.12), (-.02, s*.053, -.27)], .066, .046, GOLD)
        r.ball(leg, (.02, s*.053, -.285), (.115, .062, .044), WOOD)
        r.gear(a, O, .137, GOLD, 7, .088, SIDE)
        r.ball(a, (0, .048*s, 0), .061, SLATE7)
        for i in range(5):
            r.ring(a, (0, 0, -.11-.05*i), .046, .018, TIN, SIDE if i%2 else FRONT)
        r.path(a, [(0, 0, -.32), (-.059, 0, -.4), (-.026, 0, -.49), (.096, 0, -.505),
                   (.167, 0, -.43), (.134, 0, -.35)], .055, .009, RED)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose(B, (8*sin(p)*still, 22*hit-15*back, 11*cos(p)*still), (.11*hit-.06*back, 0, (.051-.052*abs(cos(p)))*still+.03*hit))
        for s, l in zip(S, legs):
            r.pose(l, (0, s*36*sin(p)*still-30*back+24*hit, 0), (0, 0, .05*max(0, -s*cos(p))*still))
        r.pose(tail, (0, 17*cos(p), 22*sin(p)))
        for s, a in zip(S, arms):
            r.pose(a, (s*14, (-9+36*s*cos(p))*still+(-200*back-52*hit if s < 0 else 25*back+20*hit), 0), scale=1+.14*hit*(s < 0))
    return r, pose


def bellows_toad():
    r = model(0, .424, .367)
    r.ball(B, (0, 0, .25), (.367, .28, .232), WOOD)
    sides = pair(r, 'fold', -.052, .124, .287)
    for s, b in zip(S, sides):
        r.ball(B, (-.241, .264*s, .14), (.185, .129, .142), COPPER)
        r.limb(B, (.17, .219*s, .206), (.28, .29*s, .057), .071, .044, WOOD)
        for j in (-1, 0, 1):
            r.limb(B, (.262, .289*s, .049), (.402-.027*abs(j), .289*s+.068*j, .032), .031, .024, GOLD)
        for i in range(4):
            r.cone(b, (0, i*.063*s, 0), (0, (.063*i+.051)*s, 0), .222, .154, COPPER)
        r.cone(b, (0, .24*s, 0), (0, .285*s, 0), .206, .206, GOLD)
        r.limb(b, (-.106, .264*s, 0), (-.446, .264*s, .101), .046, .054, WOOD)
        r.ball(B, (.213, .16*s, .452), .126, WOOD)
    eyes(r, B, .301, .169, .481, .083, GOLD)
    r.lathe(B, [(.155, 0), (.081, .134), (.094, .231)], GOLD, (.28, 0, .239), FRONT)
    mouth(r, B, (.503, 0, .239), .067, .067)
    mist = plume(r, B, (.539, 0, .24), (0, 76, 0))

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r, B, p, .036 if attack else .188, .069*k)
        for b in sides:
            r.pose(b, scale=(1, 1-.46*k if attack else 1+.29*cos(p), 1))
        r.pose(mist, scale=.1+.93*max(0, k))
    return r, pose



def till_badger():
    r = model(.248, .487, .285)
    trot = quadruped(r, B, .23, .169, .248, .073, SLATE7, INK)
    r.ball(B, (-.058, 0, .029), (.446, .265, .211), SLATE7)
    r.ball(B, (-.449, 0, .086), (.159, .097, .08), INK, (0, 27, 0))
    h = r.bone('mask', B, (.275, 0, .003))
    r.ball(h, O, (.237, .208, .177), PAPER)
    for s in S:
        r.ball(h, (.062, .135*s, .047), (.195, .066, .068), INK, (0, 17, -s*17))
        r.ball(h, (-.042, .157*s, .121), .066, INK)
    eyes(r, h, .191, .115, .042, .031, GOLD, None, 1)
    r.ball(h, (.236, 0, -.048), (.064, .084, .054), INK)
    r.box(B, (-.082, 0, .255), (.537, .469, .18), GOLD, bevel=.04)
    r.box(B, (-.229, 0, .401), (.256, .436, .238), COPPER, bevel=.059)
    r.cone(B, (-.224, -.236, .49), (-.224, .236, .49), .133, .133, GOLD)
    for i in range(3):
        for j in range(-2, 3):
            r.ball(B, (.109-.089*i, j*.081, .351+.039*i), .039, PAPER if i%2 else INK)
    drawer = r.bone('drawer', B, (.149, 0, .258))
    r.box(drawer, (-.119, 0, 0), (.357, .424, .109), UMBER7)
    r.box(drawer, (.057, 0, 0), (.052, .463, .148), GOLD)
    r.ball(drawer, (.09, 0, 0), (.035, .073, .034), INK)
    flags = pair(r, 'flag', -.216, .097, .604)
    for s, f in zip(S, flags):
        r.cone(f, O, (0, 0, -.185), .016, .018, GOLD)
        r.box(f, O, (.047, .164, .147), INK)
        r.ring(f, (.032, 0, 0), .043, .014, PAPER, FRONT, outline=False)
        for i in range(3):
            r.cone(drawer, (-.047-.092*i, .093*s, .052), (-.047-.092*i, .093*s, .084+.009*i), .063, .063, GOLD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 32)
        r.pose(B, (4*sin(p), -6*k, 0), (.035*k, 0, .021*abs(cos(p))))
        r.pose(h, (0, 9*cos(2*p)+18*k, 0))
        r.pose(drawer, loc=(.045+.038*sin(2*p)+.378*max(0, k), 0, 0))
        for s, f in zip(S, flags):
            r.pose(f, loc=(0, 0, .089*s*cos(2*p)+.096*max(0, k)))
    return r, pose


def sewing_mantis():
    r = model(.303, .446, .327)
    step = scuttle(r, B, 2, .303, .283, .143, GOLD, .028)
    r.ball(B, (-.151, 0, .041), (.344, .15, .137), INK, (0, 12, 0))
    r.plate(B, [(-.236, 0), (-.178, .437), (-.11, .511), (.251, .511), (.257, .358),
                (.041, .379), (-.026, .317), (-.034, 0)], .197, SLATE7, rot=SIDE)
    fly = r.bone('wheel', B, (-.165, -.129, .384))
    spokes(r, fly, .129, GOLD)
    thread = r.bone('thread', B, (-.413, 0, .11))
    r.path(thread, [O, (-.08, .069, -.177), (-.166, 0, -.298), (-.28, -.092, -.322)], .021, .014, RED)
    h = r.bone('needle', B, (.236, 0, .436))
    r.cone(h, (0, 0, .139), (.018, 0, -.134), .124, .061, INK)
    r.cone(h, (.017, 0, -.112), (.113, 0, -.44), .05, .008, '#f4fbff')
    arms = pair(r, 'shears', .018, .133, .282)
    for s, a in zip(S, arms):
        r.lathe(h, [(.102, -.111), (.102, -.082), (.082, -.08), (.082, .079),
                    (.102, .08), (.102, .108)], GOLD, (0, s*.12, .035))
        r.cone(h, (0, s*.12, -.031), (0, s*.12, .102), .088, .088, RED, outline=False)
        r.limb(a, O, (.176, s*.144, -.192), .05, .037, GOLD)
        r.plate(a, [(.147, -.211), (.331, .102), (.461, .153), (.316, -.067), (.233, -.216)],
                .065, TIN, (0, s*.144, 0), SIDE)
        r.cone(a, (.174, s*.144, -.15), (.226, s*.144, -.235), .078, .056, GOLD)
    eyes(r, h, .078, .13, .047, .054)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p)
        wheel(r, fly, p)
        r.pose(B, (4*sin(p), 14*k, 0), (.072*k, 0, .026*abs(sin(p))))
        # The needle bar goes up and down three times, deepest on the blow itself.
        stab = max(0, -k)-max(0, k) if not .62 < p < .9 else cos((p-.62)/.14)*-.8
        r.pose(h, (0, -22*max(0, k)+8*max(0, -k), 0), (.13*max(0, k), 0, .1*stab if attack else .05*sin(3*p)))
        sway(r, [thread], p, 8, 24)
        for s, a in zip(S, arms):
            r.pose(a, (0, 28*k+s*12*sin(p), -s*18*k))
    return r, pose


def jack_in_boiler():
    r = model(.313, .371, .34)
    wheels = []
    r.box(B, O, (.521, .52, .416), '#396773', bevel=.049)
    for s in S:
        r.box(B, (0, 0, .173*s), (.546, .55, .058), SLATE7)
        for j in S:
            w = r.bone(f'wheel{s}{j}', B, (j*.186, s*.249, -.207))
            r.gear(w, O, .116, INK, 7, .079, SIDE)
            r.ball(w, (0, s*.045, 0), .046, GOLD)
            wheels.append(w)
            r.ball(B, (.264, s*.199, j*.124), .028, GOLD)
    crank = r.bone('crank', B, (0, -.276, 0))
    r.limb(crank, O, (.165, 0, 0), .042, .033, GOLD)
    r.limb(crank, (.165, 0, 0), (.165, -.165, 0), .037, .044, RED)
    r.gear(B, (.277, 0, 0), .125, GOLD, rot=FRONT)
    lid = r.bone('lid', B, (-.254, 0, .194))
    r.box(lid, (.253, 0, 0), (.518, .536, .057), '#396773')
    spring = r.bone('spring', B, (0, 0, .176))
    coil(r, spring, .293, .103, .026, GOLD)
    h = r.bone('clown', B, (0, 0, .471))
    r.ball(h, O, .205, PAPER)
    for s in S:
        r.ball(h, (0, s*.192, .039), .106, RED)
        r.cone(h, (.153, .091*s, .063), (.127, .12*s, .165), .042, 0, JADE)
    eyes(r, h, .175, .081, .054, .041, INK, None)
    mouth(r, h, (.169, 0, -.078), .149, .074, RED)
    for i in range(-2, 3):
        r.box(h, (.207, .042*i, -.088+.009*i*i), (.023, .038, .044), PAPER, outline=False)
    r.ball(h, (.225, 0, 0), .067, RED)
    r.cone(h, (0, 0, .153), (-.073, 0, .356), .123, 0, JADE)
    r.ball(h, (-.073, 0, .356), .048, GOLD)
    steam = plume(r, B, (.014, .21, .202))

    def pose(p, attack):
        k = swing(p) if attack else 0
        for w in wheels+[crank]:
            wheel(r, w, p)
        r.pose(B, (3*sin(p), 0, 0), (0, 0, .012*abs(cos(2*p))))
        r.pose(lid, (0, -103+9*sin(3*p)-17*k, 0))
        angle, length = 13+52*k+6*sin(p), .392+.064*sin(2*p)+.203*k
        r.pose(spring, (0, angle, 0), scale=(1, 1, length/.293))
        r.pose(h, (11*cos(p), -15+12*k, 11*sin(p)), (length*sin(angle/360), 0, length*cos(angle/360)-.295))
        r.pose(steam, scale=.52+.19*sin(2*p)+.36*max(0, k))
    return r, pose


def fan_dragonfly():
    r = model(.676, .246, .14)
    r.limb(B, (.245, 0, 0), (-.526, 0, .06), .111, .032, GOLD)
    for i in range(5):
        r.ring(B, (-.101-.094*i, 0, .025+.007*i), .074-.01*i, .016, COPPER, FRONT)
    r.ball(B, (.286, 0, 0), .144, SLATE7)
    for s in S:
        r.ball(B, (.348, .117*s, .024), .12, MINT, glow=1.36)
        r.ball(B, (.442, .146*s, .042), .052, INK)
        r.cone(B, (.276, .067*s, .06), (.446, .158*s, .19), .019, .011, GOLD)
    r.cone(B, O, (0, 0, .222), .062, .079, GOLD)
    fan = r.bone('fan', B, (0, 0, .188))
    for i in range(4):
        r.plate(fan, [(.064, -.042), (.495, -.097), (.59, -.063), (.61, .059),
                      (.536, .116), (.086, .051)], .034, '#cc8046' if i else '#f7be76', rot=(0, 0, 90*i))
    r.ball(fan, O, (.146, .146, .083), GOLD)
    chain = r.bone('pull', B, (.036, 0, -.068))
    for i in range(8):
        r.ball(chain, (0, 0, -.043*i), .024, TIN, outline=False)
    r.ball(chain, (0, 0, -.347), (.049, .049, .072), RED)

    def pose(p, attack):
        bob(r, B, p, .082, .062)
        r.pose(fan, (0, 0, 360*p+13*sin(p)))
        r.pose(chain, (19*cos(p), 22+21*sin(p), 0))
    return r, pose


def cuckoo_house():
    r = model(.36, .34, .295)
    legs = pair(r, 'bird', 0, .121, 0)
    weights = pair(r, 'pine', -.017, .326, .445)
    r.plate(B, [(-.259, 0), (.259, 0), (.259, .505), (0, .764), (-.259, .505)],
            .385, WOOD, rot=(90, 0, 90))
    hands = dial(r, B, (.211, 0, .236), .208, FRONT)
    r.box(B, (.202, 0, .556), (.03, .168, .18), INK)
    door = r.bone('door', B, (.221, .095, .562))
    r.box(door, (0, -.095, 0), (.028, .186, .189), COPPER)
    bird = r.bone('bird', B, (.187, 0, .547))
    r.ball(bird, O, .074, GOLD)
    eyes(r, bird, .054, .037, .029, .019, INK, None)
    r.cone(bird, (.057, 0, 0), (.16, 0, -.014), .037, 0, RED)
    for s, l, w in zip(S, legs, weights):
        r.box(B, (0, s*.166, .633), (.538, .502, .082), JADE, (-s*43, 0, 0))
        r.ring(B, (.214, s*.236, .441), .046, .016, GOLD, FRONT)
        r.path(l, [O, (-.074, 0, -.146), (.013, 0, -.319)], .055, .029, GOLD)
        for j in (-1, 0, 1):
            r.limb(l, (.013, 0, -.319), (.197-.046*abs(j), .089*j, -.335), .028, .017, GOLD)
        r.cone(w, O, (0, 0, -.255), .018, .022, GOLD)
        for i in range(4):
            r.cone(w, (0, 0, -.201-.067*i), (0, 0, -.329-.067*i), .108-.011*i, .022, COPPER if i%2 else GOLD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5*sin(p), 6*k, 0), (0, 0, .023*abs(cos(p))))
        r.pose(hands, (0, 0, -360*p))
        open_door = .5+.5*cos(p)
        r.pose(door, (0, 0, 101*open_door))
        r.pose(bird, loc=(.226*open_door-.098, 0, 0))
        for s, l, w in zip(S, legs, weights):
            r.pose(l, (0, 27*s*sin(p), 0), (0, 0, .083*max(0, s*cos(p))))
            r.pose(w, (s*12, -32-63*k if attack else s*29*cos(p), 0))
    return r, pose



def kettle_rhino():
    r = model(.318, .512, .34)
    trot = quadruped(r, B, .219, .193, .318, .112, SLATE7, INK)
    r.lathe(B, [(.26, -.138), (.379, -.029), (.398, .116), (.335, .273),
                (.223, .363)], COPPER, (-.111, 0, 0), metal=1)
    r.ring(B, (-.111, 0, -.057), .354, .023, GOLD)
    lid = r.bone('lid', B, (-.111, 0, .362))
    r.lathe(lid, [(.244, 0), (.234, .033), (.094, .086)], GOLD)
    r.ball(lid, (0, 0, .11), .066, INK)
    r.path(B, [(-.351, 0, .256), (-.434, 0, .516), (-.321, 0, .647),
               (.057, 0, .647), (.167, 0, .519), (.145, 0, .237)], .037, .036, SLATE7)
    h = r.bone('horn', B, (.262, 0, .078))
    r.ball(h, O, (.205, .252, .233), SLATE7)
    r.ball(h, (.173, 0, -.082), (.167, .212, .143), '#718497')
    eyes(r, h, .139, .193, .063, .043, GOLD)
    for s in S:
        r.ball(h, (-.032, .181*s, .184), (.062, .069, .124), SLATE7, (-33*s, -21, 0))
        r.ball(h, (.306, .081*s, -.07), .034, INK)
    r.cone(h, (.18, 0, .021), (.303, 0, .135), .119, .061, COPPER)
    r.cone(h, (.303, 0, .135), (.36, 0, .312), .063, .099, COPPER)
    r.ring(h, (.36, 0, .312), .093, .019, GOLD, (0, 18, 0))
    r.ball(h, (.36, 0, .313), (.079, .079, .015), INK, (0, 18, 0))
    steam = plume(r, h, (.36, 0, .341), (0, 19, 0))

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 18)
        r.pose(B, (5*sin(p), -6*k, 0), (.061*k, 0, .031*abs(cos(p))))
        r.pose(h, (0, -27*k+5*cos(2*p), 0), (.127*k, 0, .053*k))
        r.pose(lid, (8*sin(3*p), 0, 0), (0, 0, .039*abs(sin(2*p))))
        r.pose(steam, scale=.48+.16*sin(2*p)+.53*max(0, k))
    return r, pose


def chimney_giraffe():
    r = model(.377, .397, .23)
    brick = '#b64730'
    trot = quadruped(r, B, .204, .108, .377, .056, COPPER, INK)
    r.ball(B, (-.052, 0, .044), (.343, .181, .182), COPPER)
    tail = r.bone('tail', B, (-.336, 0, .074))
    r.limb(tail, O, (-.097, 0, -.237), .022, .017, WOOD)
    r.ball(tail, (-.107, 0, -.258), (.039, .035, .081), INK)
    neck = r.bone('stack', B, (.173, 0, .083))
    r.cone(neck, O, (0, 0, .87), .128, .085, brick)
    for i in range(4):
        r.ring(neck, (0, 0, .08+.2*i), .128-.01*i, .021, SLATE7)
    r.cone(neck, (0, 0, .82), (0, 0, .9), .098, .125, SLATE7)
    r.ball(neck, (0, 0, .9), (.09, .09, .02), '#ff8a2a', glow=1.6, outline=False)
    for i in range(18):
        a, q = i*.382, .1+.038*i
        r.box(neck, ((.127-.05*q)*cos(a), (.127-.05*q)*sin(a), q), (.022, .075, .032), ('#e08a62', WOOD)[i % 2], (0, 0, 360*a), outline=False, bevel=0)
    h = r.bone('head', neck, (.09, 0, .56))
    r.ball(h, (.078, 0, .013), (.162, .143, .143), GOLD)
    r.ball(h, (.212, 0, -.035), (.129, .112, .084), COPPER)
    eyes(r, h, .166, .114, .048, .042)
    for s in S:
        r.ball(h, (.311, s*.052, -.012), .019, INK)
        r.limb(h, (.097, s*.059, .113), (.086, s*.068, .211), .018, .029, WOOD)
        r.ball(h, (.024, .158*s, .086), (.048, .099, .038), GOLD, (s*32, 0, 0))
        for i in range(4):
            r.ball(B, (-.256+.104*i, s*(.137+.031*sin(i/6)), .083+.039*(-1)**i), .053, UMBER7, outline=False)
    smoke = plume(r, neck, (0, 0, .91), (0, -58, 0), '#a7aebb')

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 23)
        r.pose(B, (4*sin(p), 0, 0), (0, 0, .027*abs(sin(p))))
        r.pose(neck, (6*sin(p), 3+7*cos(p)*(1-abs(k))+60*max(0, k)+20*min(0, k), 0))
        r.pose(h, (0, 7*sin(2*p)-18*k, 0))
        r.pose(smoke, (9*cos(p), -22*k, 0), scale=.8+.13*sin(2*p))
        sway(r, [tail], p, 16, 23)
    return r, pose


def magnet_ape():
    r = model(.416, .412, .498)
    feet = pair(r, 'foot', -.127, .149, .071, 'root')
    arms = pair(r, 'fist', .028, .319, .14)
    r.ball(B, (-.059, 0, .019), (.283, .361, .307), SLATE7)
    r.ball(B, (.151, 0, -.033), (.159, .218, .205), INK)
    h = r.bone('magnet', B, (.146, 0, .319))
    r.ball(h, (.037, 0, -.033), (.16, .182, .161), INK)
    eyes(r, h, .178, .086, -.009, .042, '#ffef89', None, 1.6)
    mouth(r, h, (.178, 0, -.094), .091, .022, TIN)
    # A single U-shaped casting, with the pole shoes pointing upward.
    arc = [(.293*cos(i/24), .293*sin(i/24)) for i in range(12, 25)]
    inner = [(.151*cos(i/24), .151*sin(i/24)) for i in range(24, 11, -1)]
    r.plate(h, [(-.293, .189)]+arc+[(.293, .189), (.151, .189)]+inner+[(-.151, .189)],
            .242, RED, (-.014, 0, .084), (90, 0, 90))
    for s, a, f in zip(S, arms, feet):
        r.box(h, (-.014, s*.222, .329), (.249, .149, .124), TIN)
        r.limb(f, O, (.034, 0, .259), .087, .117, SLATE7)
        r.ball(f, (.051, 0, 0), (.152, .114, .071), INK)
        r.limb(a, O, (.122, .102*s, -.268), .168, .129, SLATE7)
        r.box(a, (.162, .102*s, -.399), (.304, .282, .29), '#58687b', bevel=.077)
        for i in range(3):
            r.ball(a, (.276, s*.102+.081*(i-1), -.457), (.053, .049, .079), INK)
        r.ring(a, (.026, .175*s, -.057), .073, .027, GOLD, SIDE, n=6)
        r.limb(a, (.239, .246*s, -.474), (.088, .246*s, -.283), .016, .019, TIN)
        r.ball(a, (.071, .246*s, -.26), (.052, .021, .083), TIN, (0, -36, 0))
        r.cone(B, (.251, s*.128, -.041), (.353, s*.173, -.021), .025, .027, TIN)
        r.cone(B, (.351, s*.173, -.021), (.379, s*.181, -.018), .051, .051, GOLD, seg=6)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=5)
        r.pose(h, (5*cos(p), -9*k, 0))
        for s, a in zip(S, arms):
            beat = max(0, s*sin(p))
            r.pose(a, (s*9, -72+69*k if attack else -64*beat, -s*49*beat if not attack else 0))
    return r, pose


def tape_eel():
    r = model(.134, .513, .245)
    tape = []
    for i in range(16):
        b = r.bone(f'paper{i}', B)
        r.box(b, O, (.107, .198, .029), PAPER, bevel=.006, outline=False)
        for j in range(3):
            if (i+j*3)%5 < 3:
                r.ball(b, (0, .059*(j-1), .016), (.021, .021, .009), INK, outline=False)
        tape.append(b)
    h = r.bone('printer', B)
    r.box(h, O, (.342, .352, .243), GOLD, bevel=.059)
    r.box(h, (.157, 0, .02), (.054, .317, .117), INK)
    r.cone(h, (-.077, -.224, .104), (-.077, .224, .104), .069, .069, SLATE7)
    for s in S:
        r.box(h, (.187, .076*s, .022), (.018, .109, .045), MINT, (s*13, 0, 0), glow=1.5)
        r.cone(h, (.121, s*.106, -.087), (.184, s*.096, -.192), .041, 0, PAPER)
        r.ball(h, (-.077, .228*s, .104), .055, RED)
    r.box(h, (.091, 0, -.104), (.197, .273, .067), COPPER)

    def pose(p, attack):
        from math import atan2, degrees
        k = swing(p) if attack else 0

        def point(i):
            u = i/16
            q = p-u
            return (.403-.989*u+.118*k*(1-u), (.116+.093*k)*sin(q),
                    -.083+.191*max(0, 1-4*u)+.206*max(0, 4*u-3)**2+.036*cos(2*q)+.112*abs(k)*u)

        for i, b in enumerate(tape):
            x, y, z = point(i)
            a, c, d = point(i+1)
            length = ((x-a)**2+(y-c)**2)**.5
            r.pose(b, (13*sin(p-i/16), degrees(atan2(d-z, length)), degrees(atan2(y-c, x-a))),
                   ((x+a)/2, (y+c)/2, (z+d)/2), (((z-d)**2+length**2)**.5/.088, 1, 1))
        r.pose(h, (6*sin(p), 12*k, 24*cos(p)), point(0))
    return r, pose



def spare_heap():
    r = model(.249, .441, .415)
    feet = pair(r, 'boot', 0, .173, .075, 'root')
    for s, f in zip(S, feet):
        r.box(f, (.051, 0, 0), (.324, .175, .144), SLATE7, bevel=.05)
        r.gear(f, (0, 0, .078), .154, COPPER, 7)
    r.ball(B, (-.067, 0, .167), (.34, .335, .325), SLATE7)
    parts = []
    for i in range(7):
        x, y = .289*cos(i/7), .279*sin(i/7)
        b = r.bone(f'junk{i}', B, (x-.054, y, .056+.083*(i%4)), (0, 64, 360*i/7))
        r.gear(b, O, .18+.032*(i%3), [GOLD, COPPER, TIN][i%3], 7, .079)
        r.ball(b, (0, 0, .047), .069, INK)
        parts.append(b)
    r.path(B, [(-.141, -.104, .31), (-.235, -.109, .624), (-.395, -.098, .696)], .077, .081, COPPER)
    r.ring(B, (-.399, -.098, .696), .084, .019, GOLD, (0, -66, 0))
    spring = r.bone('spring', B, (-.11, .129, .363), (0, -22, 0))
    coil(r, spring, .312, .103, .024, TIN)
    r.cone(B, (.027, .222, .344), (.07, .296, .539), .043, .115, JADE)
    r.ball(B, (.072, .296, .546), .083, '#f7d489', alpha=.67)
    lamp = r.bone('eye', B, (.123, -.052, .426))
    r.cone(lamp, (-.131, 0, 0), (.089, 0, 0), .112, .184, GOLD)
    r.ring(lamp, (.098, 0, 0), .166, .029, INK, FRONT)
    r.ball(lamp, (.118, 0, 0), (.068, .144, .144), '#ffef92', glow=1.6)
    r.ball(lamp, (.182, 0, 0), .06, INK)
    arm = r.bone('arm', B, (.05, -.3, .34))
    r.ball(arm, O, .12, GOLD)
    r.limb(arm, O, (.2, -.13, -.17), .082, .105, JADE)
    fingers = []
    for j in (-1, 0, 1):
        a = r.bone(f'hand{j}', arm, (.2, -.13, -.17), (0, j*55, -18))
        color = [GOLD, TIN, COPPER][j]
        r.limb(a, O, (.11, 0, 0), .05, .092, color)
        for t in (-1, 0, 1):
            r.limb(a, (.11, .048*t, 0), (.23-.024*abs(t), .092*t, .025), .031, .022, color)
        fingers.append(a)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=12)
        r.pose(B, (11*sin(p)*(1-abs(k)), 38*max(0, k)+15*min(0, k), 7*cos(p)), (.06*k, 0, .041*abs(cos(p))))
        for i, b in enumerate(parts):
            r.pose(b, (0, 0, 360*p*(-1)**i), (0, 0, .064*max(0, sin(p-i/7))))
        r.pose(lamp, (0, -14*k, 18*sin(p)))
        r.pose(spring, (0, 12*cos(p), 0), scale=(1, 1, 1+.217*sin(2*p)))
        r.pose(arm, (0, -62*max(0, k)+40*max(0, -k)+11*cos(p)*(1-abs(k)), 0))
        sway(r, fingers, p, 16, 12)
    return r, pose


def boiler_sow():
    r = model(.39, .526, .394)
    trot = quadruped(r, B, .249, .219, .39, .108, SLATE7, INK)
    r.lathe(B, [(.144, -.519), (.309, -.431), (.358, -.319), (.358, .206),
                (.29, .317), (.152, .377)], '#804444', (0, 0, .036), FRONT, metal=1)
    for x in (-.329, .189):
        r.ring(B, (x, 0, .036), .357, .027, SLATE7, FRONT)
        for i in range(12):
            r.ball(B, (x, .379*cos(i/12), .036+.379*sin(i/12)), .021, GOLD, outline=False)
    ears = pair(r, 'valve', .269, .232, .353)
    gauges, jets = [], []
    h = r.bone('snout', B, (.324, 0, .078))
    r.ball(h, O, (.219, .274, .246), COPPER)
    eyes(r, h, .169, .161, .076, .052)
    r.ball(h, (.218, 0, -.047), (.104, .181, .116), PINK)
    for s, e in zip(S, ears):
        spokes(r, e, .15, RED)
        r.ring(h, (.308, .077*s, -.037), .042, .017, GOLD, FRONT)
        r.ball(h, (.307, .077*s, -.037), .041, INK)
        nozzle = r.bone(f'nostril{s}', h, (.331, .077*s, -.037))
        jets.append(plume(r, nozzle, O, (0, 81, s*19)))
        r.box(B, (-.064, .334*s, -.086), (.332, .075, .179), INK)
        r.box(B, (-.064, .377*s, -.086), (.264, .021, .126), '#ff7325', glow=1.8)
        for i in (-1, 0, 1):
            r.box(B, (-.064+.073*i, .395*s, -.086), (.029, .028, .146), SLATE7)
        gauge = r.bone(f'gauge{s}', B, (-.076, s*.367, .126), (-s*71, 0, 0))
        gauges.append(dial(r, gauge, O, .116))
    r.ring(B, (-.542, 0, .122), .076, .022, PINK, SIDE)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        trot(p, 34)
        r.pose(B, (9*sin(p)*still, 6*hit-7*back, 0), (.02*hit-.08*back, 0, .045*abs(cos(p))*still+.03*back), (1-.05*back, 1+.1*back, 1+.1*back))
        r.pose(h, (0, 16*hit-14*back+6*cos(2*p)*still, 0), (.08*hit-.03*back, 0, 0))
        for s, e, g, j in zip(S, ears, gauges, jets):
            r.pose(e, (0, s*360*p, -s*34))
            r.pose(g, (0, 0, 39*sin(2*p)+88*k))
            r.pose(j, scale=.2+.1*s*sin(2*p)*still+.42*hit)
    return r, pose


def vise_gator():
    r = model(.177, .55, .28)
    blue = '#387dcc'
    trot = quadruped(r, B, .18, .213, .177, .071, '#43826f', INK)
    r.ball(B, (-.102, 0, .024), (.382, .231, .158), JADE)
    tail = r.bone('tail', B, (-.34, 0, .015))
    r.path(tail, [O, (-.19, .041, -.033), (-.318, .181, -.082), (-.33, .351, -.031)], .146, .017, JADE)
    for i in range(5):
        x = -.369+i*.101
        r.box(B, (x, 0, .151-.008*(i-2)**2), (.117, .289, .079), SLATE7, (0, -21, 0))
        for s in S:
            r.box(B, (x, .068*s, .204-.008*(i-2)**2), (.033, .144, .027), TIN, (0, 0, s*27), outline=False)
    r.ball(B, (.183, 0, .105), (.171, .231, .144), JADE)
    eyes(r, B, .242, .149, .228, .068, GOLD)
    upper = r.bone('upper', B, (.161, 0, .116))
    r.box(B, (.379, 0, -.048), (.486, .359, .121), blue, bevel=.038)
    r.box(upper, (.214, 0, .015), (.452, .354, .113), blue, bevel=.033)
    for s, b in zip(S, [B, upper]):
        x, z = (.536, .018) if s < 0 else (.375, -.047)
        r.box(b, (x, 0, z), (.162, .396, .053), TIN)
        for i in range(5):
            r.cone(b, (x, .076*(i-2), z), (x, .076*(i-2), z-.076*s), .046, 0, PAPER, seg=4)
    screw = r.bone('screw', upper, (.379, 0, .091))
    r.cone(screw, O, (0, 0, .217), .042, .042, TIN)
    for i in range(3):
        r.ring(screw, (0, 0, .037+.047*i), .045, .011, SLATE7)
    r.limb(screw, (0, -.19, .212), (0, .19, .212), .021, .021, TIN)
    for s in S:
        r.ball(screw, (0, .192*s, .212), .041, RED)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 31)
        r.pose(B, (4*sin(p), 3*k, 5*cos(p)), (.064*k, 0, .016*abs(sin(p))))
        r.pose(upper, (0, -22+21*k if attack else -16+6*sin(2*p), 0))
        r.pose(screw, (0, 0, 360*p+77*k))
        r.pose(tail, (0, 0, 27*sin(p)-17*k))
    return r, pose


def tram_centipede():
    r = model(.157, .616, .226)
    cars, legs = [], []
    for i in range(3):
        c = r.bone(f'car{i}', B, (.406*(1-i), 0, 0))
        cars.append(c)
        r.box(c, (0, 0, .072), (.38, .346, .207), JADE, bevel=.05)
        r.box(c, (0, 0, .228), (.36, .34, .18), PAPER, bevel=.033)
        r.box(c, (0, 0, .329), (.392, .371, .056), GOLD, bevel=.024)
        if i:
            r.box(c, (.207, 0, .085), (.165, .165, .133), SLATE7)
        for s in S:
            for j in S:
                r.box(c, (.082*j, .17*s, .233), (.123, .021, .113), '#234259')
            for j in (-1, 0, 1):
                l = r.bone(f'shoe{i}_{s}_{j}', c, (.119*j, s*.135, .016))
                r.limb(l, O, (.012, .094*s, -.127), .026, .019, GOLD)
                r.ball(l, (.035, .094*s, -.134), (.069, .042, .041), INK)
                legs.append((l, s, i*.17+j*.333))
    h = cars[0]
    r.box(h, (.184, 0, .231), (.022, .268, .119), '#234259')
    r.box(h, (.202, 0, .024), (.077, .381, .051), RED)
    feelers = pair(r, 'wire', 0, .067, .347, h)
    for s, a in zip(S, feelers):
        r.ball(h, (.192, s*.094, .121), .066, GOLD)
        r.ball(h, (.241, s*.094, .121), .046, '#fff695', glow=1.55)
        r.path(a, [O, (-.122, s*.053, .118), (.084, s*.104, .239)], .018, .014, SLATE7)
        r.limb(a, (.027, s*.104, .239), (.137, s*.104, .239), .016, .016, TIN)
        r.plate(a, [(.071, .198), (.131, .27), (.094, .269), (.132, .341),
                    (.044, .253), (.08, .256)], .03, '#86faff', (0, .104*s, 0), SIDE, glow=1.7)

    def pose(p, attack):
        k = swing(p) if attack else 0
        for i, c in enumerate(cars):
            q = p-.212*i
            lift = max(0, k)*(1-i*.5)
            r.pose(c, (5*sin(q), -43*lift+3*cos(2*q), 11*cos(q)),
                   (0, .088*sin(q), .178*lift+.014*abs(sin(2*q))))
        for l, s, delay in legs:
            r.pose(l, (0, 26*s*sin(p-delay), 0), (0, 0, .048*max(0, s*cos(p-delay))))
        for s, a in zip(S, feelers):
            r.pose(a, (s*9*sin(2*p), 14*cos(p)+37*k, 0))
    return r, pose


ENEMIES = {
    'tin_drummer': (tin_drummer, 128, 1.6, True),
    'cuckoo_chick': (cuckoo_chick, 128, 1.0, False),
    'pocketwatch_scarab': (pocketwatch_scarab, 128, 1.6, True),
    'unicycle_bear': (unicycle_bear, 128, 1.6, True),
    'scissor_crane': (scissor_crane, 128, 1.6, True),
    'typist_spider': (typist_spider, 128, 1.6, True),
    'gramophone_snail': (gramophone_snail, 128, 1.6, True),
    'waltzing_press': (waltzing_press, 128, 1.6, True),
    'hook_monkey': (hook_monkey, 128, 1.6, True),
    'bellows_toad': (bellows_toad, 128, 1.6, True),
    'till_badger': (till_badger, 128, 1.6, True),
    'sewing_mantis': (sewing_mantis, 128, 1.6, True),
    'jack_in_boiler': (jack_in_boiler, 128, 1.6, True),
    'fan_dragonfly': (fan_dragonfly, 128, 1.6, False),
    'cuckoo_house': (cuckoo_house, 128, 1.6, True),
    'kettle_rhino': (kettle_rhino, 128, 1.6, True),
    'chimney_giraffe': (chimney_giraffe, 128, 1.6, True),
    'magnet_ape': (magnet_ape, 128, 1.6, True),
    'tape_eel': (tape_eel, 128, 1.6, True),
    'spare_heap': (spare_heap, 128, 1.6, True),
    'boiler_sow': (boiler_sow, 128, 1.6, True),
    'vise_gator': (vise_gator, 128, 1.6, True),
    'tram_centipede': (tram_centipede, 128, 1.6, True),
}


def stapler_pup():
    r = model(.2, .38, .2)
    legs = quadruped(r, B, .23, .11, .19, .05, TIN, INK)
    r.box(B, (0, 0, .03), (.72, .23, .08), SLATE7, bevel=.03)
    r.box(B, (.3, 0, .085), (.13, .16, .04), TIN, metal=1)
    jaw = r.bone('jaw', B, (-.28, 0, .1))
    r.box(jaw, (.31, 0, .1), (.72, .24, .13), RED, (0, 0, 0), bevel=.05)
    r.box(jaw, (.33, 0, .015), (.64, .17, .06), TIN, metal=1)
    r.ball(jaw, (.66, 0, .1), (.09, .12, .075), '#ff6a70')
    for s in S:
        r.cone(jaw, (.62, s*.07, .01), (.62, s*.07, -.09), .025, .006, PAPER)
        r.plate(jaw, [(0, 0), (-.16, .06), (-.06, .17)], .04, '#a3202f', (.18, s*.12, .13), SIDE)
    eyes(r, jaw, .47, .09, .19, .075, PAPER)
    r.cone(B, (-.28, -.15, .1), (-.28, .15, .1), .055, .055, GOLD)
    tail = r.bone('tail', B, (-.36, 0, .08))
    for i in range(5):
        r.ring(tail, (-.035*i, 0, .055*i), .05, .016, GOLD, (0, -35, 0))
    r.ball(tail, (-.18, 0, .3), .05, RED)
    k0 = key(r, -.36, .02, 2)

    def pose(p, attack):
        k = swing(p) if attack else 0
        legs(p, 32)
        r.pose(B, (4*sin(p), 0, 0), (.08*k, 0, .035*abs(sin(p))))
        r.pose(jaw, (0, -14-9*sin(2*p) if not attack else -14-30*max(0, -k)+14*max(0, k), 0))
        r.pose(tail, (24*sin(2*p), 0, 0))
        r.pose(k0, (360*p, 0, 0))
    return r, pose


def vane_rooster():
    r = model(0, .27, .25)
    r.lathe(B, [(.22, 0), (.22, .05), (.1, .1), (.05, .16)], SLATE7)
    r.cone(B, (0, 0, .1), (0, 0, .72), .036, .03, GOLD)
    cross = r.bone('cross', B, (0, 0, .32))
    for a in (0, 90):
        r.cone(cross, (-.3 if a == 0 else 0, -.3 if a else 0, 0), (.3 if a == 0 else 0, .3 if a else 0, 0), .024, .024, TIN)
    r.cone(cross, (.27, 0, 0), (.42, 0, 0), .085, .004, RED)
    r.box(cross, (-.3, 0, 0), (.13, .03, .15), RED)
    for s in S:
        r.ball(cross, (0, .31*s, 0), .055, GOLD)
    bird = r.bone('bird', B, (0, 0, .62))
    r.plate(bird, [(-.12, -.02), (.12, -.02), (.24, .12), (.25, .33), (.33, .4), (.25, .46), (.21, .53), (.1, .5), (.08, .33), (-.06, .2), (-.18, .24), (-.22, .42), (-.36, .5), (-.44, .36), (-.4, .16), (-.28, .03)], .1, COPPER, rot=SIDE)
    r.plate(bird, [(-.13, .05), (.08, .05), (.12, .15), (-.02, .18), (-.17, .15)], .16, '#ee9a5c', rot=SIDE)
    r.plate(bird, [(.07, .48), (.05, .6), (.12, .56), (.15, .65), (.19, .57), (.26, .6), (.23, .48)], .07, RED, rot=SIDE)
    r.plate(bird, [(.24, .36), (.33, .33), (.26, .23)], .07, RED, rot=SIDE)
    r.cone(bird, (.26, 0, .41), (.42, 0, .37), .06, .005, GOLD)
    for s in S:
        r.ball(bird, (.18, .06*s, .43), .058, PAPER)
        r.ball(bird, (.2, .1*s, .43), .03, INK, outline=False)
    for i, z in enumerate((.42, .3, .18)):
        r.plate(bird, [(-.36+.03*i, z), (-.58+.03*i, z+.12), (-.5+.03*i, z-.05)], .06, JADE, rot=SIDE)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r, B, p if not attack else .02, .13, .07*k)
        r.pose(cross, (0, 0, 360*p))
        r.pose(bird, (0, 7*sin(p, -.1)+28*k, 16*sin(p)*(1-abs(k))))
    return r, pose


def crane_tortoise():
    r = model(.2, .42, .32)
    legs = quadruped(r, B, .25, .24, .17, .085, JADE, '#185244')
    r.lathe(B, [(.38, 0), (.4, .06), (.34, .2), (.2, .31), (.03, .34)], '#ffc02e', rot=(0, 0, 0), n=12, smooth=False)
    r.ring(B, (0, 0, .04), .38, .04, INK)
    for i in range(8):
        r.ball(B, (.33*cos(i/8), .33*sin(i/8), .17), .03, SLATE7, outline=False)
    head = r.bone('head', B, (.36, 0, .07))
    r.limb(head, O, (.13, 0, .06), .09, .1, JADE)
    r.ball(head, (.19, 0, .1), (.14, .13, .12), '#35a184')
    eyes(r, head, .26, .085, .15, .05, PAPER)
    mouth(r, head, (.325, 0, .06), .06, .014)
    r.lathe(head, [(.16, 0), (.13, .05), (.1, .11), (.02, .13)], '#ffc02e', (.17, 0, .18))
    boom = r.bone('boom', B, (-.08, 0, .32))
    r.box(boom, (0, 0, .05), (.22, .22, .14), RED)
    r.cone(boom, (0, 0, .08), (.36, 0, .56), .045, .032, RED)
    r.cone(boom, (-.1, 0, .08), (.36, 0, .56), .025, .02, RED)
    r.cone(boom, (.36, -.06, .56), (.36, .06, .56), .065, .065, GOLD)
    ball = r.bone('ball', boom, (.4, 0, .54))
    for i in range(3):
        r.ring(ball, (0, 0, -.05-.075*i), .035, .016, TIN, (90, 0, 90*(i % 2)))
    r.ball(ball, (0, 0, -.38), .165, '#3c3c4c', metal=1)
    r.ball(ball, (.07, -.09, -.31), .035, PAPER, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        legs(p, 18)
        r.pose(B, (4*sin(p), 3*k, 0), (0, 0, .015*abs(sin(p))))
        r.pose(head, (0, 5*sin(2*p)-10*k, 7*sin(p)))
        r.pose(boom, (0, 12*k, 10*sin(p)*(1-abs(k))))
        r.pose(ball, (13*sin(p, -.2)*(1-abs(k)), 9*cos(p, -.2)*(1-abs(k))+(40*-k if k < 0 else -45*k), 0))
    return r, pose


ENEMIES.update({
    'stapler_pup': (stapler_pup, 128, 1.6, True),
    'vane_rooster': (vane_rooster, 128, 1.6, True),
    'crane_tortoise': (crane_tortoise, 128, 1.6, True),
})

"""Clockwork Foundry. The night shift winds itself."""
import math
from mathutils import Matrix, Vector
from carving import CarvedRig, eyes, mouth
from patina import PatinaRig
from enemies import sin, cos, swing, INK, GOLD, PAPER, SLATE7, UMBER7
from bodies import waddle, quadruped, scuttle, flap, hop, sway, bob, wheel

B, O, S = 'body', (0, 0, 0), (-1, 1)
SIDE, FRONT = (90, 0, 0), (0, 90, 0)
RED, TIN, COPPER, WOOD = '#e13442', '#bed6df', '#c56639', '#914927'
JADE, MINT, PINK = '#24836c', '#73ffbd', '#ff91ad'


def model(z, x=.32, y=.28):
    r = CarvedRig()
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
    r.capped(B, (0, 0, -.164), (0, 0, .164), .29, .29, RED)
    for i in range(12):
        def peg(j):
            return (.304*cos(j/12), .304*sin(j/12), .145*(-1)**j)
        r.cone(B, peg(i), peg(i+1), .022, .022, PAPER, outline=False)
    for s, f, a in zip(S, feet, arms):
        r.ring(B, (0, 0, s*.157), .29, .029, GOLD)
        r.bind(f, (.035, 0, 0), (.23, .15, .12), INK, bevel=.04)
        r.capped(f, O, (0, 0, .32), .064, .076, SLATE7)
        r.ball(a, O, .077, GOLD)
        r.limb(a, O, (.394, -.12*s, 0), .023, .032, WOOD)
        r.ball(a, (.405, -.12*s, 0), .061, PAPER)
        r.ball(B, (.194, s*.073, .26), (.038, .09, .037), INK, (s*19, 0, 0))
    r.rag(B, (0, 0, .323), .208, '#ffd89f')
    eyes(r, B, .196, .087, .35, .045, INK, None)
    r.fluted(B, [(.243, .43), (.243, .467), (.18, .47), (.216, .725)], SLATE7)
    r.ring(B, (0, 0, .493), .188, .019, GOLD)
    r.gear(B, (.203, 0, .607), .078, GOLD, rot=FRONT)
    r.ball(B, (.13, 0, .767), (.062, .056, .116), RED, (0, -26, 0))

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .095, .09, 4)
        r.pose(wind, (360*p, 0, 0))
        for s, a in zip(S, arms):
            r.pose(a, (0, -21+19*k+s*(39*cos(3*p) if attack else 23*sin(p)), 0))
    return r, r.animate(pose, 1.2, -14)


def cuckoo_chick():
    r = model(.65, .15, .105)
    r.plume(B, (.051, 0, 0), (.172, .142, .146), GOLD)
    r.ball(B, (.108, 0, .068), .137, GOLD, outline=False)
    r.ball(B, (.155, 0, -.041), (.079, .113, .09), PAPER)
    eyes(r, B, .202, .082, .098, .032, INK, None)
    for s in S:
        r.cone(B, (.207, 0, .046), (.361, 0, .044+s*.065), .045, 0, RED)
    wings = pair(r, 'wing', .022, .114, .026)
    for s, w in zip(S, wings):
        r.plume(w, (-.049, .072*s, 0), (.087, .119, .034), JADE, (0, 0, 29*s))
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
    return r, r.animate(pose, .7, 10)


def pocketwatch_scarab():
    r = model(.22, .45, .35)
    step = scuttle(r, B, 3, .22, .346, .152, GOLD)
    r.shell(B, O, (.357, .27, .164), '#174852')
    r.casing(B, (.291, 0, .033), (.156, .207, .14), SLATE7)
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
    return r, r.animate(pose, .8, -9)


def unicycle_bear():
    FUR = '#bd7340'
    r = model(.656, .25, .21)
    axle = r.bone('gear', loc=(0, 0, .244))
    r.gear(axle, O, .249, GOLD, 11, .089, SIDE)
    r.ring(axle, O, .144, .023, FUR, SIDE)
    r.ball(axle, O, .081, SLATE7)
    wind = key(r, -.153, .026, 1)
    r.fur(B, O, (.202, .208, .243), FUR)
    r.ball(B, (.134, 0, .007), (.088, .157, .174), GOLD)
    r.mane(B, (.03, 0, .265), .221, FUR)
    r.muzzle(B, (.225, 0, .224), (.087, .126, .088), '#f7be76')
    r.ball(B, (.308, 0, .25), .043, INK)
    eyes(r, B, .208, .105, .315, .041)
    r.capped(B, (.02, 0, .441), (-.025, 0, .58), .12, .099, RED)
    r.path(B, [(-.024, 0, .58), (-.09, -.113, .573), (-.108, -.141, .49)], .017, .024, INK)
    arms = pair(r, 'paw', 0, .16, .11)
    feet = pair(r, 'pedal', 0, .148, .244, 'root')
    for s, a, f in zip(S, arms, feet):
        r.ear(B, (.013, s*.184, .403), .087, FUR)
        r.limb(a, O, (.068, s*.328, -.035), .079, .098, FUR)
        for i in range(3):
            r.ball(a, (.085, s*(.08+i*.075), .045), .03, GOLD, outline=False)
        r.paw(f, O, (.114, .066, .068), FUR)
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
    return r, r.animate(pose, 1.15, -12)


def scissor_crane():
    r = model(.49, .36)
    r.plume(B, (-.125, 0, .023), (.297, .167, .146), TIN)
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
    r.plume(h, O, .125, TIN)
    r.ball(h, (-.025, 0, .113), (.114, .081, .045), RED)
    eyes(r, h, .088, .094, .046, .041, GOLD)
    blades = pair(r, 'blade', .149, .017, -.034, h)
    for s, b in zip(S, blades):
        r.shroud(b, [(-.06, -.03*s), (.2, -.012*s), (.6, 0), (.46, .06*s), (.24, .1*s), (0, .09*s)], .042, ('#8fa9b8', '#e4f1f6')[s > 0], rot=SIDE, metal=.4)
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
    return r, r.animate(pose, .96, 14)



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
    r.bind(B, O, (.621, .636, .203), INK, bevel=.067)
    r.bind(B, (-.139, 0, .138), (.342, .602, .26), SLATE7, bevel=.054)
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
    return r, r.animate(pose, .94, -10)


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
    r.capped(disc, (0, 0, -.087), O, .26, .374, INK)
    for size in (.235, .313):
        r.ring(disc, O, size, .009, SLATE7, outline=False)
    r.cone(disc, O, (0, 0, .017), .125, .125, RED)
    r.ball(disc, (.074, 0, .017), .026, PAPER)
    r.path(B, [(-.38, -.119, .181), (-.38, -.119, .303), (-.07, -.242, .279), (-.06, -.24, .225)], .032, .016, TIN)
    horn = r.bone('horn', B, (-.333, .07, .211))
    r.path(horn, [O, (-.139, 0, .166), (-.124, 0, .329), (0, 0, .4)], .056, .077, GOLD)
    bell = r.bone('bell', horn, (0, 0, .398), (0, 63, -24))
    r.fluted(bell, [(.071, 0), (.093, .164), (.167, .292), (.315, .419)], GOLD, n=10, smooth=False)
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
    return r, r.animate(pose, 1.52, 14)


def waltzing_press():
    r = model(.461, .31, .315)
    legs = pair(r, 'pointe', 0, .112, 0)
    for s, l in zip(S, legs):
        r.limb(l, O, (.054, 0, -.176), .056, .032, PAPER)
        r.limb(l, (.054, 0, -.176), (-.049, 0, -.368), .042, .027, PAPER)
        r.ball(l, (0, 0, -.397), (.119, .062, .05), PINK, (0, 22, s*26))
        r.ring(l, (-.026, 0, -.321), .039, .017, PINK)
    for z in (0, .56):
        r.bind(B, (0, 0, z), (.527, .598, .115), JADE, bevel=.037)
    r.bind(B, (-.188, 0, .28), (.124, .532, .56), JADE)
    r.box(B, (.049, 0, .066), (.41, .507, .024), PAPER)
    die = r.bone('die', B, (.059, 0, .335))
    r.bind(die, O, (.456, .512, .129), JADE)
    r.box(die, (0, 0, -.067), (.485, .55, .06), GOLD)
    r.cone(die, O, (0, 0, .4), .069, .069, TIN)
    eyes(r, B, .255, .138, .575, .062)
    drive = r.bone('flywheel', B, (-.132, -.334, .337))
    spokes(r, drive, .221, RED)
    ribbon = r.bone('proof', B, (-.237, .072, .102))
    r.shroud(ribbon, [(0, 0), (-.197, -.07), (-.419, .038), (-.522, .024), (-.416, .094), (-.192, -.021), (0, .054)], .215, PAPER, rot=SIDE)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back = max(0, k), max(0, -k)
        r.pose(B, (5*sin(p)*(1-abs(k)), 20*hit-10*back, 9*sin(p)*(1-abs(k)) if attack else 360*p), (.1*hit, 0, .026*abs(sin(p))-.03*hit), (1+.1*hit, 1+.1*hit, 1-.13*hit+.05*back))
        wheel(r, drive, p)
        r.pose(die, loc=(0, 0, .08*back-.19*hit+.045*sin(2*p)*(1-abs(k))))
        sway(r, [ribbon], p, 18, 19)
        for s, l in zip(S, legs):
            r.pose(l, (s*11, 51*max(0, s*sin(p)), s*17), (0, 0, .056*max(0, s*cos(p))))
    return r, r.animate(pose, 1.25, -7)


def hook_monkey():
    r = model(.429, .36, .44)
    r.casing(B, O, (.143, .143, .247), GOLD, (0, 23, 0))
    r.mane(B, (.113, 0, .23), (.181, .205, .192), WOOD)
    r.muzzle(B, (.251, 0, .173), (.117, .147, .091), GOLD)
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
        r.paw(leg, (.02, s*.053, -.285), (.115, .062, .044), WOOD)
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
    return r, r.animate(pose, .85, -18)


def bellows_toad():
    r = model(0, .424, .367)
    r.shell(B, (0, 0, .25), (.367, .28, .232), WOOD)
    sides = pair(r, 'fold', -.052, .124, .287)
    for s, b in zip(S, sides):
        r.ball(B, (-.241, .264*s, .14), (.185, .129, .142), COPPER)
        r.limb(B, (.17, .219*s, .206), (.28, .29*s, .057), .071, .044, WOOD)
        for j in (-1, 0, 1):
            r.limb(B, (.262, .289*s, .049), (.402-.027*abs(j), .289*s+.068*j, .032), .031, .024, GOLD)
        for i in range(4):
            r.capped(b, (0, i*.063*s, 0), (0, (.063*i+.051)*s, 0), .222, .154, COPPER)
        r.cone(b, (0, .24*s, 0), (0, .285*s, 0), .206, .206, GOLD)
        r.limb(b, (-.106, .264*s, 0), (-.446, .264*s, .101), .046, .054, WOOD)
        r.ball(B, (.213, .16*s, .452), .126, WOOD)
    eyes(r, B, .301, .169, .481, .083, GOLD)
    r.fluted(B, [(.155, 0), (.081, .134), (.094, .231)], GOLD, (.28, 0, .239), FRONT)
    mouth(r, B, (.503, 0, .239), .067, .067)
    mist = plume(r, B, (.539, 0, .24), (0, 76, 0))

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r, B, p, .036 if attack else .188, .069*k)
        for b in sides:
            r.pose(b, scale=(1, 1-.46*k if attack else 1+.29*cos(p), 1))
        r.pose(mist, scale=.1+.93*max(0, k))
    return r, r.animate(pose, 1.37, -11)



def till_badger():
    r = model(.248, .487, .285)
    trot = quadruped(r, B, .23, .169, .248, .073, SLATE7, INK)
    r.fur(B, (-.058, 0, .029), (.446, .265, .211), SLATE7)
    r.ball(B, (-.449, 0, .086), (.159, .097, .08), INK, (0, 27, 0))
    h = r.bone('mask', B, (.275, 0, .003))
    r.mane(h, O, (.237, .208, .177), PAPER)
    for s in S:
        r.ball(h, (.062, .135*s, .047), (.195, .066, .068), INK, (0, 17, -s*17))
        r.ball(h, (-.042, .157*s, .121), .066, INK)
    eyes(r, h, .191, .115, .042, .031, GOLD, None, 1)
    r.ball(h, (.236, 0, -.048), (.064, .084, .054), INK)
    r.bind(B, (-.082, 0, .255), (.537, .469, .18), GOLD, bevel=.04)
    r.box(B, (-.229, 0, .401), (.256, .436, .238), COPPER, bevel=.059)
    r.capped(B, (-.224, -.236, .49), (-.224, .236, .49), .133, .133, GOLD)
    for i in range(3):
        for j in range(-2, 3):
            r.ball(B, (.109-.089*i, j*.081, .351+.039*i), .039, PAPER if i%2 else INK)
    drawer = r.bone('drawer', B, (.149, 0, .258))
    r.bind(drawer, (-.119, 0, 0), (.357, .424, .109), UMBER7)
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
    return r, r.animate(pose, 1.1, 12)


# --- worn enamel and iron --------------------------------------------------
# The mantis and the pup are built from lofted, weathered metal and walk on jointed legs whose feet stay where they are put.

OXBLOOD, OXDARK, IRON, SOOT, PEWTER = '#8a2420', '#531616', '#363d47', '#14161a', '#87929a'
STEEL, FANG, GILT, EMBER, THREAD, LEATHER = '#c3cdd2', '#dfe0d4', '#bd8d3e', '#ffae45', '#b3302a', '#5a3a27'


def beat(p, frames, turn=0):
    """Smooth curve through one value for each frame of the loop, which grows by turn every time round."""
    n = len(frames)
    i, u = divmod(p * n, 1)
    a, b, c, d = (frames[int(i + j) % n] + turn * (int(i + j) // n) for j in (-1, 0, 1, 2))
    return b + u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))) / 2


def curve(points, sub=5):
    """Catmull-Rom through points of any dimension, sub steps between two of them."""
    out = []
    last = len(points) - 1
    for i in range(last):
        a, b, c, d = (points[max(0, min(last, i + j))] for j in (-1, 0, 1, 2))
        for k in range(sub):
            u = k / sub
            out.append(tuple(y + u * (z - x + u * (2 * x - 5 * y + 4 * z - w + u * (3 * (y - z) + w - x))) / 2 for x, y, z, w in zip(a, b, c, d)))
    return out + [tuple(points[-1])]


def wire(r, b, points, r1, r2, color, sub=5, **k):
    """Smooth tapering tube through a few points."""
    pts = curve(points, sub)
    r.sweep(b, pts, [r1 + (r2 - r1) * i / (len(pts) - 1) for i in range(len(pts))], color, **k)


def loft(r, b, rows, color, square=2.0, n=18, sub=4, **k):
    """Smooth body through rows of (x, y, z, half width across, half height); square 2 is round, 4 boxy, 1.2 a blade."""
    rows = curve(rows, sub)
    hoops = []
    for i, (x, y, z, w, h) in enumerate(rows):
        t = (Vector(rows[min(i + 1, len(rows) - 1)][:3]) - Vector(rows[max(i - 1, 0)][:3])).normalized()
        side = Vector((0, 1, 0))
        side = (side - t * side.dot(t)).normalized()
        up = t.cross(side)
        hoop = []
        for a in range(n):
            c, s = cos(a / n), sin(a / n)
            c, s = (math.copysign(abs(v) ** (2 / square), v) for v in (c, s))
            hoop.append(Vector((x, y, z)) + side * max(w, .001) * c + up * max(h, .001) * s)
        hoops.append(hoop)
    return r.loft(b, hoops, color, **k)


def spot(r, b, point=O):
    """Where a point of a posed bone is, seen from the root."""
    o, v = r.bones[b], Vector(point)
    while o is not r.root:
        v = o.matrix_basis @ v
        o = o.parent
    return v


def aim(r, b, at, to, up=(0, 0, 1), stretch=False):
    """Lay a bone of the root from one place to another along its +X, its +Z towards up."""
    at, to = Vector(at), Vector(to)
    x = (to - at).normalized()
    y = Vector(up).cross(x).normalized()
    turn = Matrix((x, y, x.cross(y))).transposed().to_euler()
    r.pose(b, [math.degrees(a) for a in turn], at, ((to - at).length, 1, 1) if stretch else 1)


def bend(r, upper, lower, hip, foot, a, b, pole):
    """Two rigid bones of lengths a and b from hip to foot, the joint between them pushed towards pole."""
    hip, foot = Vector(hip), Vector(foot)
    d = foot - hip
    far = min(max(d.length, abs(a - b) + .002), a + b - .001)
    u = d.normalized()
    v = Vector(pole)
    v = (v - u * v.dot(u)).normalized()
    along = (a * a + far * far - b * b) / (2 * far)
    knee = hip + u * along + v * max(0, a * a - along * along) ** .5
    aim(r, upper, hip, knee, pole)
    aim(r, lower, knee, foot, pole)


def plant(r, b, at, pitch, yaw, tip):
    """Put a foot down at a place, rolled forward by pitch over the end of its toes, which are tip away from its middle."""
    a, y = math.radians(pitch), math.radians(yaw)
    d = tip * (1 - math.cos(a))
    r.pose(b, (0, pitch, yaw), (at[0] + d * math.cos(y), at[1] + d * math.sin(y), at[2] + tip * math.sin(a)))


def pace(p, stride, lift, duty):
    """(forward, up, push) of a foot: at rest on the ground for duty of the loop, then carried to the front.
    push runs from 0 over 1 at the toe-off back to 0 at the landing."""
    p %= 1
    if p < duty:
        u = p / duty
        return stride * (.5 - u), 0, max(0, u - .6) / .4 * .6
    u = (p - duty) / (1 - duty)
    return stride * (u * u * (3 - 2 * u) - .5), lift * math.sin(math.pi * u), (.6 + 1.6 * u) * (1 - u) ** 1.2


def winder(r, parent, at, rot, size=1):
    """Butterfly key of old gilt that turns about its own shaft."""
    b = r.bone('winder', parent, at, rot)
    r.cone(b, (-.02, 0, 0), (.13 * size, 0, 0), .024 * size, .02 * size, IRON, metal=1)
    r.lathe(b, [(.03, 0), (.036, .012), (.026, .03)], GILT, rot=FRONT, metal=1)
    for s in S:
        r.ring(b, (.175 * size, s * .068 * size, 0), .056 * size, .02 * size, GILT, metal=1)
    r.ball(b, (.15 * size, 0, 0), .032 * size, GILT, metal=1)
    return b


def sewing_mantis():
    r = PatinaRig()
    r.portrait_yaw = 17
    r.shadow(.43, .34)
    r.bone(B, loc=(.05, 0, .37))

    # The bed of the machine is the thorax, the sheet-iron abdomen hangs behind it.
    loft(r, B, [(-.23, 0, 0, .05, .035), (-.19, 0, 0, .092, .05), (-.02, 0, 0, .1, .055), (.12, 0, -.005, .085, .045), (.17, 0, -.01, .05, .03)], IRON, 3.4, metal=.15)
    for s in S:
        wire(r, B, [(-.2, .084*s, .034), (-.02, .096*s, .038), (.14, .074*s, .026)], .011, .009, GILT, metal=1)
        r.ball(B, (.06, .1*s, -.015), .042, GILT, metal=1)
        r.ball(B, (-.14, .1*s, -.015), .042, GILT, metal=1)
    r.box(B, (.1, 0, .045), (.09, .1, .018), PEWTER, metal=1, bevel=.006)
    rear = r.bone('abdomen', B, (-.2, 0, .015), (0, 3, 0))
    loft(r, rear, [(.03, 0, 0, .05, .045), (-.05, 0, 0, .085, .075), (-.16, 0, -.012, .1, .09), (-.27, 0, -.015, .085, .078)], IRON, 2.3, metal=.45)
    tip = r.bone('tip', rear, (-.25, 0, -.012), (0, 6, 0))
    loft(r, tip, [(.02, 0, 0, .087, .08), (-.06, 0, .003, .066, .06), (-.125, 0, .02, .036, .032), (-.165, 0, .04, .008, .008)], IRON, 2.3, metal=.45)
    for b, x, z, w in ((rear, -.055, 0, .086), (rear, -.15, -.011, .102), (tip, .0, 0, .087), (tip, -.075, .007, .06)):
        r.ring(b, (x, 0, z), w * .93, .012, GILT, (0, 90, 0), metal=1)

    # Wing-cases: two treadle plates in oxblood with the maker's scrolls on them.
    wings = []
    for s in S:
        w = r.bone(f'case{s}', B, (-.15, .035*s, .062), (0, 7, 0))
        wings.append(w)
        rim = [(.02, .0, .012), (-.08, .052*s, .03), (-.22, .085*s, .034), (-.36, .062*s, .02), (-.44, .012*s, 0), (-.33, -.012*s, .03), (-.16, -.018*s, .036), (.02, 0, .012)]
        loft(r, w, [(.02, .005*s, .01, .012, .008), (-.08, .018*s, .02, .04, .02), (-.22, .035*s, .022, .054, .024), (-.36, .024*s, .01, .038, .018), (-.45, .01*s, -.004, .004, .004)], OXBLOOD, 2.2, metal=.45)
        wire(r, w, rim, .009, .009, GILT, metal=1)
        wire(r, w, [(-.05, .015*s, .046), (-.14, .05*s, .049), (-.21, .03*s, .053), (-.17, .012*s, .053), (-.14, .03*s, .052)], .009, .007, GILT, metal=1)

    # Pillar and arm in one swan-necked casting: the prothorax. The gap under it belongs to the silhouette.
    mast = r.bone('mast', B, (-.1, 0, .03))
    loft(r, mast, [(0, 0, -.01, .082, .085), (.0, 0, .05, .07, .066), (-.005, 0, .19, .05, .046), (.0, 0, .36, .05, .05), (.045, 0, .46, .06, .058),
                   (.15, 0, .505, .056, .05), (.28, 0, .5, .05, .044), (.4, 0, .475, .052, .052)], IRON, 2.9, sub=5, metal=.45)
    for s in S:
        wire(r, mast, [(-.03, .064*s, .04), (.026, .051*s, .17), (-.026, .051*s, .28), (.018, .053*s, .38), (.065, .062*s, .465), (.16, .058*s, .52), (.28, .052*s, .507), (.36, .052*s, .478)], .01, .008, GILT, metal=1)
        wire(r, mast, [(.16, .058*s, .52), (.19, .056*s, .482), (.145, .058*s, .475), (.14, .059*s, .5)], .008, .006, GILT, metal=1)
        wire(r, mast, [(-.026, .051*s, .28), (-.032, .052*s, .325), (0, .054*s, .33), (.004, .053*s, .302)], .008, .006, GILT, metal=1)
    r.lathe(mast, [(.03, 0), (.034, .02), (.012, .03), (.012, .07)], GILT, (.2, 0, .54), metal=1)   # spool pin
    r.cone(mast, (-.02, -.13, .37), (-.02, .115, .37), .024, .024, STEEL, metal=1)
    fly = r.bone('wheel', mast, (-.02, -.115, .37))
    r.ring(fly, O, .105, .02, GILT, SIDE, n=28, metal=1)
    r.ball(fly, O, (.036, .03, .036), GILT, metal=1)
    for i in range(5):
        wire(r, fly, [O, (.06*cos(i/5+.03), 0, .06*sin(i/5+.03)), (.1*cos(i/5), 0, .1*sin(i/5))], .013, .011, GILT, 2, metal=1)
    r.cone(fly, (.085, -.01, .06), (.085, -.055, .06), .013, .017, LEATHER)
    r.lathe(mast, [(.052, -.014), (.062, -.012), (.05, 0), (.062, .012), (.052, .014)], GILT, (-.02, .11, .37), SIDE, metal=1)
    drive = r.bone('drive', B, (-.05, -.13, -.05))
    r.ring(drive, O, .066, .014, IRON, SIDE, metal=1)
    for i in range(2):
        r.cone(drive, (-.064*cos(i/4), 0, -.064*sin(i/4)), (.064*cos(i/4), 0, .064*sin(i/4)), .01, .01, IRON, metal=1)
    r.cone(drive, (0, -.02, 0), (0, .06, 0), .02, .02, GILT, metal=1)
    belts = [r.bone(f'belt{s}') for s in S]
    for b in belts:
        r.cone(b, O, (1, 0, 0), .009, .009, LEATHER, seg=8)

    # Needle head: a mantis' three-cornered face, spools for eyes, the presser foot for jaws.
    head = r.bone('head', mast, (.42, 0, .49))
    loft(r, head, [(0, 0, .085, .03, .025), (0, 0, .06, .088, .052), (.004, 0, .01, .092, .058), (.012, 0, -.06, .056, .046), (.018, 0, -.125, .032, .032), (.018, 0, -.145, .024, .024)], IRON, 2.6, metal=.45)
    loft(r, head, [(.05, 0, .062, .028, .01), (.06, 0, .02, .044, .014), (.056, 0, -.04, .028, .014), (.048, 0, -.1, .012, .012)], GILT, 2.4, metal=1)
    r.lathe(head, [(.028, 0), (.028, .008), (.012, .01), (.012, .022)], STEEL, (.066, 0, .018), FRONT, metal=1)
    for s in S:
        eye = r.bone(f'eye{s}', head, (.012, .078*s, .035), (0, 78, 52*s))
        r.lathe(eye, [(.04, 0), (.076, .004), (.08, .014), (.064, .022)], GILT, metal=1)
        r.lathe(eye, [(.056, .02)] + [(.056 if i % 2 else .066, .024+.007*i) for i in range(10)] + [(.056, .094)], THREAD, n=18)
        r.lathe(eye, [(.062, .09), (.086, .097), (.088, .108), (.07, .114), (.05, .104)], GILT, metal=1)
        r.ball(eye, (0, 0, .102), (.05, .05, .012), SOOT)
        r.ball(eye, (0, 0, .112), (.029, .029, .012), EMBER, glow=1.7)
        # The presser foot, split into two hooked jaws.
        wire(r, head, [(.02, .026*s, -.11), (.035, .058*s, -.16), (.06, .05*s, -.205), (.082, .018*s, -.222)], .015, .004, STEEL, metal=1)
    feelers = []
    for s in S:
        f = r.bone(f'feeler{s}', head, (.02, .035*s, .08))
        wire(r, f, [O, (.03, .03*s, .07), (.0, .08*s, .14), (-.09, .125*s, .165)], .012, .006, GILT, metal=1)
        r.ball(f, (-.09, .125*s, .165), .014, GILT, metal=1)
        feelers.append(f)
    bar = r.bone('needle', head, (.018, 0, -.12))
    r.cone(bar, (0, 0, .06), (0, 0, -.075), .018, .018, STEEL, metal=1)
    r.lathe(bar, [(.014, -.1), (.027, -.094), (.027, -.066), (.014, -.06)], GILT, metal=1)
    r.cone(bar, (0, 0, -.09), (.012, 0, -.3), .019, .002, FANG, metal=.3)
    wire(r, head, [(.07, .1, .06), (.082, .03, .075), (.078, -.012, .02), (.066, -.02, -.06), (.03, -.012, -.17)], .008, .008, THREAD)

    # Raptorial arms: coxa, toothed femur, thimble over the knuckle, scythe.
    arms = []
    for s in S:
        a = r.bone(f'coxa{s}', mast, (.035, .06*s, .21))
        r.ball(a, O, .046, GILT, metal=1)
        loft(r, a, [(0, 0, 0, .026, .032), (.07, 0, .004, .03, .036), (.17, 0, 0, .022, .024)], IRON, 2.3)
        f = r.bone(f'femur{s}', a, (.17, 0, 0))
        r.ball(f, O, .034, GILT, metal=1)
        loft(r, f, [(0, 0, 0, .022, .024), (.06, 0, .008, .034, .05), (.14, 0, .004, .03, .042), (.22, 0, 0, .02, .024)], IRON, 2.4)
        wire(r, f, [(.02, .02*s, .028), (.08, .024*s, .046), (.16, .022*s, .03)], .008, .007, GILT, metal=1)
        for i in range(3):
            r.cone(f, (.06+.045*i, 0, -.03), (.072+.045*i, 0, -.075+.006*i), .013, .001, STEEL, seg=8, metal=1)
        r.lathe(f, [(.045, .188), (.05, .194), (.045, .2), (.041, .235), (.033, .26), (.016, .27)], PEWTER, rot=FRONT, metal=1)
        r.ring(f, (.196, 0, 0), .044, .008, GILT, FRONT, metal=1)
        for j, (x, w) in enumerate(((.215, .043), (.236, .04))):
            for i in range(7):
                q = (i + j / 2) / 7
                r.ball(f, (x, w*cos(q), w*sin(q)), .0065, SOOT)
        c = r.bone(f'scythe{s}', f, (.222, 0, 0))
        r.ball(c, O, .03, IRON, metal=1)
        loft(r, c, [(0, 0, .0, .015, .018), (.05, 0, .012, .018, .042), (.17, 0, .024, .016, .056), (.3, 0, .0, .012, .044), (.4, 0, -.052, .006, .018), (.45, 0, -.095, .001, .001)], STEEL, 1.35, sub=5, metal=.5)
        wire(r, c, [(0, 0, .016), (.05, 0, .05), (.17, 0, .076), (.29, 0, .044), (.37, 0, -.012)], .013, .005, IRON, metal=1)
        arms.append((a, f, c))

    # Four walking legs of treadle iron, bent high at the knee.
    legs = []
    for i, x in enumerate((.06, -.14)):
        for s in S:
            n = f'{i}{s}'
            up, low, toe = r.bone('thigh'+n), r.bone('shank'+n), r.bone('toe'+n)
            loft(r, up, [(0, 0, 0, .031, .031), (.08, 0, .003, .035, .042), (.27, 0, 0, .024, .025)], IRON, 2.3, metal=.45)
            wire(r, up, [(.03, 0, .034), (.1, 0, .044), (.24, 0, .028)], .011, .009, GILT, metal=1)
            r.ball(low, O, .036, IRON, metal=1)
            loft(r, low, [(-.012, 0, 0, .025, .027), (.06, 0, .01, .026, .035), (.2, 0, .006, .018, .021), (.4, 0, 0, .014, .014)], '#a67a38', 2.3, metal=1)
            r.ring(low, (.19, 0, .006), .022, .011, IRON, FRONT, metal=1)
            r.cone(low, (.09, 0, .03), (.13, 0, .066), .012, .001, IRON, seg=8, metal=1)
            r.ball(toe, (0, 0, .018), .021, GILT, metal=1)
            wire(r, toe, [(0, 0, .018), (.04, 0, .024), (.085, 0, .003)], .015, .004, IRON, metal=1)
            for t in S:
                wire(r, toe, [(0, 0, .018), (.02, .026*t, .014), (.035, .042*t, .002)], .011, .003, IRON, metal=1)
            legs.append((up, low, toe, (x, .1*s, -.015), (.3 if i == 0 else -.31, .325*s if i == 0 else .345*s, 0), s, i, (0, .5, .75, .25)[i*2+(s > 0)]))

    trail = []
    for i in range(5):
        b = r.bone(f'thread{i}', trail[-1] if trail else tip, (-.085, 0, 0) if i else (-.155, 0, .035), (0, (-72, -10, 2, 24, 34)[i], 0))
        wire(r, b, [O, (-.043, .012*(-1)**i, .006), (-.085, 0, 0)], .012, .012 if i < 4 else .005, THREAD)
        trail.append(b)

    def pose(p, attack):
        up2 = cos(2*p)
        if attack:
            x = beat(p, (0, -.035, -.075, .05, .06, .085, .06, .02))
            z = beat(p, (0, -.012, .02, -.02, -.01, -.05, -.02, -.008))
            pitch = beat(p, (0, -5, -12, 7, 4, 10, 5, 1))
            neck = beat(p, (0, -9, -19, 14, 8, 19, 9, 3))
            nod = beat(p, (0, 10, 20, -6, 2, -12, 2, 0))
            stab = beat(p, (0, .02, .05, -.075, .035, -.11, .02, -.055))
            fold = beat(p, (0, -24, -52, -14, -10, -6, -8, -2))
            splay = beat(p, (13, 24, 36, 14, 10, 8, 9, 12))
            lift = beat(p, (0, 4, 14, 38, 40, 46, 30, 8))
            open_ = beat(p, (0, -34, -84, -72, -50, -40, -30, -8))
            wide = beat(p, (0, 20, 46, 8, -9, -12, -7, 0))
            flare = beat(p, (0, .45, 1, .55, .4, .7, .25, .06))
            twist = roll = 0
        else:
            x, z, pitch = .018*sin(p, .1), .012*up2, 2*sin(2*p)
            neck, nod = 4*sin(p, .1), -4*sin(p, .1)-2*sin(2*p)
            stab, fold, lift, open_ = -.032*sin(2*p), 5*sin(p), -6*sin(p, -.1), 7*sin(p, -.2)
            splay = 13+2*sin(p, -.1)
            wide, flare, twist, roll = 2*cos(p), .07+.05*sin(2*p, -.1), 5*sin(p), 3.2*cos(p)
        r.pose(B, (roll, pitch, twist*.5), (x, -.014*roll/3.2, z))
        r.pose(mast, (roll*.8, neck, -twist))
        # A mantis keeps its gaze still while the body rocks under it.
        r.pose(head, (-1.6*roll, nod, twist*.5), (0, 0, 0))
        r.pose(bar, O, (0, 0, stab))
        for s, f in zip(S, feelers):
            r.pose(f, (s*4*sin(p, -.15), -neck*.7+5*sin(2*p, -.2), 0))
        for s, w in zip(S, wings):
            r.pose(w, (s*20*flare, 24*flare, -s*34*flare))
        r.pose(rear, (0, -pitch*.7+3*sin(p, -.15), -twist*.8))
        r.pose(tip, (0, -pitch*.5-6*flare+4*sin(p, -.25), -4*sin(p, -.2)))
        for i, b in enumerate(trail):
            r.pose(b, (0, (5 if i else 3)*sin(p, -.3-.17*i)+(0 if i else .2*pitch+6*flare), (7 if i else 14)*sin(p, -.2-.13*i)))
        turn = beat(p, (0, -40, -70, 60, 160, 250, 310, 345), 360) if attack else 360*p
        r.pose(fly, (0, turn, 0))
        r.pose(drive, (0, turn, 0))
        for s, b in zip(S, belts):
            aim(r, b, spot(r, B, (-.05+.062*s, -.13, -.05)), spot(r, mast, (-.02+.1*s, -.118, .37)), stretch=True)
        for s, (a, f, c) in zip(S, arms):
            one = s*4*sin(p) if not attack else s*3*max(0, stab*10)
            r.pose(a, (-s*splay, 34+fold+one, s*(10+wide)))
            r.pose(f, (0, -104+lift-one, 0))
            r.pose(c, (0, 150+open_-one, -s*(4+wide*.3)))
        for up, low, toe, hip, foot, s, i, q in legs:
            dx, dz, push = pace(p+q, .401, .096, .7) if not attack else (0, 0, 0)
            f = Vector(foot) + Vector((dx, 0, dz))
            out = math.degrees(math.atan2(foot[1], foot[0]))*.72 + (26*s if i else 0)
            plant(r, toe, f, 38*push, out, .08)
            bend(r, up, low, spot(r, B, hip), spot(r, toe, (0, 0, .018)), .27, .4, (.25 if i == 0 else -.35, .7*s, 1.3))
    return r, pose


def jack_in_boiler():
    r = model(.313, .371, .34)
    wheels = []
    r.bind(B, O, (.521, .52, .416), '#396773', bevel=.049)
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
    r.bind(lid, (.253, 0, 0), (.518, .536, .057), '#396773')
    spring = r.bone('spring', B, (0, 0, .176))
    coil(r, spring, .293, .103, .026, GOLD)
    h = r.bone('clown', B, (0, 0, .471))
    r.rag(h, (-.076, 0, -.006), (.149, .18, .2), RED)
    r.sweep(h, [(.051, 0, z) for z in (-.177, -.14, -.04, .065, .142, .181)],
            [(.048, .057), (.102, .097), (.154, .143), (.143, .161), (.119, .139), (.063, .085)],
            PAPER, across=(1, 0, 0))
    for s in S:
        r.ball(h, (0, s*.192, .039), .106, RED)
        r.cone(h, (.153, .091*s, .063), (.127, .12*s, .165), .042, 0, JADE)
    eyes(r, h, .183, .081, .054, .052, '#f78726')
    mouth(r, h, (.184, 0, -.078), .126, .056)
    r.ball(h, (.224, 0, 0), .043, RED)
    r.robe(h, (0, 0, .153), (-.073, 0, .356), .123, 0, JADE)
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
    return r, r.animate(pose, 1.02, -9)


def fan_dragonfly():
    r = model(.676, .246, .14)
    r.limb(B, (.245, 0, 0), (-.526, 0, .06), .111, .032, GOLD)
    for i in range(5):
        r.ring(B, (-.101-.094*i, 0, .025+.007*i), .074-.01*i, .016, COPPER, FRONT)
    r.casing(B, (.286, 0, 0), .144, SLATE7)
    for s in S:
        r.ball(B, (.348, .117*s, .024), .12, MINT, glow=1.36)
        r.ball(B, (.442, .146*s, .042), .052, INK)
        r.cone(B, (.276, .067*s, .06), (.446, .158*s, .19), .019, .011, GOLD)
    r.cone(B, O, (0, 0, .222), .062, .079, GOLD)
    fan = r.bone('fan', B, (0, 0, .188))
    for i in range(4):
        r.shroud(fan, [(.064, -.042), (.495, -.097), (.59, -.063), (.61, .059),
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
    return r, r.animate(pose, .62, 12)


def cuckoo_house():
    r = model(.36, .34, .295)
    legs = pair(r, 'bird', 0, .121, 0)
    weights = pair(r, 'pine', -.017, .326, .445)
    r.shroud(B, [(-.259, 0), (.259, 0), (.259, .505), (0, .764), (-.259, .505)],
            .385, WOOD, rot=(90, 0, 90))
    hands = dial(r, B, (.211, 0, .236), .208, FRONT)
    r.box(B, (.202, 0, .556), (.03, .168, .18), INK)
    door = r.bone('door', B, (.221, .095, .562))
    r.bind(door, (0, -.095, 0), (.028, .186, .189), COPPER)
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
    return r, r.animate(pose, 1.2, -14)



def kettle_rhino():
    r = model(.318, .512, .34)
    trot = quadruped(r, B, .219, .193, .318, .112, SLATE7, INK)
    r.fluted(B, [(.26, -.138), (.379, -.029), (.398, .116), (.335, .273),
                (.223, .363)], COPPER, (-.111, 0, 0), metal=1)
    r.ring(B, (-.111, 0, -.057), .354, .023, GOLD)
    lid = r.bone('lid', B, (-.111, 0, .362))
    r.fluted(lid, [(.244, 0), (.234, .033), (.094, .086)], GOLD)
    r.ball(lid, (0, 0, .11), .066, INK)
    r.path(B, [(-.351, 0, .256), (-.434, 0, .516), (-.321, 0, .647),
               (.057, 0, .647), (.167, 0, .519), (.145, 0, .237)], .037, .036, SLATE7)
    h = r.bone('horn', B, (.262, 0, .078))
    r.casing(h, O, (.205, .252, .233), SLATE7)
    r.muzzle(h, (.173, 0, -.082), (.167, .212, .143), '#718497')
    eyes(r, h, .139, .193, .063, .043, GOLD)
    for s in S:
        r.ear(h, (-.032, .181*s, .184), (.062, .069, .124), SLATE7, (-33*s, -21, 0))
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
    return r, r.animate(pose, 1.6, 6)


def chimney_giraffe():
    r = model(.377, .397, .23)
    brick = '#b64730'
    trot = quadruped(r, B, .204, .108, .377, .056, COPPER, INK)
    r.casing(B, (-.052, 0, .044), (.343, .181, .182), COPPER)
    tail = r.bone('tail', B, (-.336, 0, .074))
    r.limb(tail, O, (-.097, 0, -.237), .022, .017, WOOD)
    r.ball(tail, (-.107, 0, -.258), (.039, .035, .081), INK)
    neck = r.bone('stack', B, (.173, 0, .083))
    r.capped(neck, O, (0, 0, .87), .128, .085, brick)
    for i in range(4):
        r.ring(neck, (0, 0, .08+.2*i), .128-.01*i, .021, SLATE7)
    r.cone(neck, (0, 0, .82), (0, 0, .9), .098, .125, SLATE7)
    r.ball(neck, (0, 0, .9), (.09, .09, .02), '#ff8a2a', glow=1.6, outline=False)
    for i in range(18):
        a, q = i*.382, .1+.038*i
        r.box(neck, ((.127-.05*q)*cos(a), (.127-.05*q)*sin(a), q), (.022, .075, .032), ('#e08a62', WOOD)[i % 2], (0, 0, 360*a), outline=False, bevel=0)
    h = r.bone('head', neck, (.09, 0, .56))
    r.mane(h, (.078, 0, .013), (.162, .143, .143), GOLD)
    r.muzzle(h, (.212, 0, -.035), (.129, .112, .084), COPPER)
    eyes(r, h, .166, .114, .048, .042)
    for s in S:
        r.ball(h, (.311, s*.052, -.012), .019, INK)
        r.limb(h, (.097, s*.059, .113), (.086, s*.068, .211), .018, .029, WOOD)
        r.ear(h, (.024, .158*s, .086), (.048, .099, .038), GOLD, (s*32, 0, 0))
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
    return r, r.animate(pose, 1.24, 9)


def magnet_ape():
    r = model(.416, .412, .498)
    feet = pair(r, 'foot', -.127, .149, .071, 'root')
    arms = pair(r, 'fist', .028, .319, .14)
    r.casing(B, (-.059, 0, .019), (.283, .361, .307), SLATE7)
    r.ball(B, (.151, 0, -.033), (.159, .218, .205), INK)
    h = r.bone('magnet', B, (.146, 0, .319))
    r.ball(h, (.037, 0, -.033), (.16, .182, .161), INK)
    eyes(r, h, .178, .086, -.009, .042, '#ffef89', None, 1.6)
    mouth(r, h, (.178, 0, -.094), .091, .022, TIN)
    # A single U-shaped casting, with the pole shoes pointing upward.
    arc = [(.293*cos(i/24), .293*sin(i/24)) for i in range(12, 25)]
    inner = [(.151*cos(i/24), .151*sin(i/24)) for i in range(24, 11, -1)]
    r.shroud(h, [(-.293, .189)]+arc+[(.293, .189), (.151, .189)]+inner+[(-.151, .189)],
            .242, RED, (-.014, 0, .084), (90, 0, 90))
    for s, a, f in zip(S, arms, feet):
        r.bind(h, (-.014, s*.222, .329), (.249, .149, .124), TIN)
        r.limb(f, O, (.034, 0, .259), .087, .117, SLATE7)
        r.paw(f, (.051, 0, 0), (.152, .114, .071), INK)
        r.limb(a, O, (.122, .102*s, -.268), .168, .129, SLATE7)
        r.bind(a, (.162, .102*s, -.399), (.304, .282, .29), '#58687b', bevel=.077)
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
    return r, r.animate(pose, 1.6, -14)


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
    r.bind(h, O, (.342, .352, .243), GOLD, bevel=.059)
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
    return r, r.animate(pose, .84, -19)



def spare_heap():
    r = model(.249, .441, .415)
    feet = pair(r, 'boot', 0, .173, .075, 'root')
    for s, f in zip(S, feet):
        r.bind(f, (.051, 0, 0), (.324, .175, .144), SLATE7, bevel=.05)
        r.gear(f, (0, 0, .078), .154, COPPER, 7)
    r.casing(B, (-.067, 0, .167), (.34, .335, .325), SLATE7)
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
    r.capped(lamp, (-.131, 0, 0), (.089, 0, 0), .112, .184, GOLD)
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
    return r, r.animate(pose, 1.33, -10)


def boiler_sow():
    r = model(.39, .526, .394)
    trot = quadruped(r, B, .249, .219, .39, .108, SLATE7, INK)
    r.fluted(B, [(.144, -.519), (.309, -.431), (.358, -.319), (.358, .206),
                (.29, .317), (.152, .377)], '#804444', (0, 0, .036), FRONT, metal=1)
    for x in (-.329, .189):
        r.ring(B, (x, 0, .036), .357, .027, SLATE7, FRONT)
        for i in range(12):
            r.ball(B, (x, .379*cos(i/12), .036+.379*sin(i/12)), .021, GOLD, outline=False)
    ears = pair(r, 'valve', .269, .232, .353)
    gauges, jets = [], []
    h = r.bone('snout', B, (.324, 0, .078))
    r.casing(h, O, (.219, .274, .246), COPPER)
    eyes(r, h, .169, .161, .076, .052)
    r.muzzle(h, (.218, 0, -.047), (.104, .181, .116), PINK)
    for s, e in zip(S, ears):
        spokes(r, e, .15, RED)
        r.ring(h, (.308, .077*s, -.037), .042, .017, GOLD, FRONT)
        r.ball(h, (.307, .077*s, -.037), .041, INK)
        nozzle = r.bone(f'nostril{s}', h, (.331, .077*s, -.037))
        jets.append(plume(r, nozzle, O, (0, 81, s*19)))
        r.bind(B, (-.064, .334*s, -.086), (.332, .075, .179), INK)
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
    return r, r.animate(pose, 1.42, 6)


def vise_gator():
    r = model(.177, .55, .28)
    blue = '#387dcc'
    trot = quadruped(r, B, .18, .213, .177, .071, '#43826f', INK)
    r.shell(B, (-.102, 0, .024), (.382, .231, .158), JADE)
    tail = r.bone('tail', B, (-.34, 0, .015))
    r.tendril(tail, [O, (-.19, .041, -.033), (-.318, .181, -.082), (-.33, .351, -.031)], .146, .017, JADE)
    for i in range(5):
        x = -.369+i*.101
        r.box(B, (x, 0, .151-.008*(i-2)**2), (.117, .289, .079), SLATE7, (0, -21, 0))
        for s in S:
            r.box(B, (x, .068*s, .204-.008*(i-2)**2), (.033, .144, .027), TIN, (0, 0, s*27), outline=False)
    r.ball(B, (.183, 0, .105), (.171, .231, .144), JADE)
    eyes(r, B, .242, .149, .228, .068, GOLD)
    upper = r.bone('upper', B, (.161, 0, .116))
    r.bind(B, (.379, 0, -.048), (.486, .359, .121), blue, bevel=.038)
    r.bind(upper, (.214, 0, .015), (.452, .354, .113), blue, bevel=.033)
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
    return r, r.animate(pose, 1.25, 17)


def tram_centipede():
    r = model(.157, .616, .226)
    cars, legs = [], []
    for i in range(3):
        c = r.bone(f'car{i}', B, (.406*(1-i), 0, 0))
        cars.append(c)
        r.bind(c, (0, 0, .072), (.38, .346, .207), JADE, bevel=.05)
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
    return r, r.animate(pose, 1.23, 13)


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
    r = PatinaRig()
    r.portrait_yaw = 21
    r.shadow(.42, .2, .02)
    r.bone(B, loc=(-.25, 0, .355))

    # Hindquarters: a lean iron pelvis, a tucked waist, the key in the croup and a spring for a tail.
    loft(r, B, [(-.115, 0, .0, .03, .03), (-.08, 0, .01, .066, .06), (.0, 0, .012, .076, .074), (.09, 0, .02, .056, .056), (.17, 0, .025, .06, .06)], IRON, 2.3)
    for i in range(3):
        r.ring(B, (.035+.045*i, 0, .02), .062-.003*i, .013, PEWTER, FRONT, metal=1)
    for i, x in enumerate((-.045, .03, .075)):
        r.cone(B, (x, 0, .07-.003*i), (x-.03, 0, .125-.012*i), .02, .002, IRON, seg=8, metal=1)
    wind = winder(r, B, (-.05, 0, .06), (0, -118, 0), .95)
    tail = []
    for i in range(4):
        b = r.bone(f'tail{i}', tail[-1] if tail else B, (-.074, 0, 0) if i else (-.1, 0, -.012), (0, (-14, 14, 30, 30)[i], 0))
        w = .038-.006*i
        r.sweep(b, [(-.074*j/12, w*(1-.012*j)*cos(j/12), w*(1-.012*j)*sin(j/12)) for j in range(13)], [.0125]*13, GILT, metal=1)
        tail.append(b)
    r.ball(tail[-1], (-.085, 0, 0), .034, OXBLOOD)

    # Forequarters carry the whole stapler: rib cage below, base plate for a lower jaw.
    fore = r.bone('fore', B, (.12, 0, .03))
    loft(r, fore, [(-.02, 0, -.005, .05, .05), (.06, 0, -.025, .076, .078), (.17, 0, -.045, .096, .098), (.27, 0, -.04, .09, .088), (.35, 0, -.01, .055, .05)], SOOT, 2.3)
    for i in range(5):
        x, d = .035+.055*i, .072+.03*sin(.12*i+.03)
        r.sweep(fore, [(x+.02*cos(a/12), (.07+.026*sin(.11*i+.05))*1.06*cos(a/12), -.03-.012*i*(i < 4)+d*1.04*sin(a/12)) for a in range(5, 14)], [.013]*9, PEWTER, metal=1)
    loft(r, fore, [(-.06, 0, .045, .05, .018), (.02, 0, .05, .074, .024), (.3, 0, .05, .078, .026), (.47, 0, .046, .074, .026), (.57, 0, .046, .08, .028), (.62, 0, .052, .066, .02), (.645, 0, .056, .04, .01)], IRON, 4, metal=1)
    loft(r, fore, [(.03, 0, .066, .05, .01), (.2, 0, .073, .06, .012), (.42, 0, .069, .054, .012), (.51, 0, .068, .03, .008)], OXDARK, 3)   # the throat
    r.box(fore, (.565, 0, .076), (.09, .115, .014), STEEL, metal=1, bevel=.005)      # the anvil
    for s in S:
        r.box(fore, (.567, .026*s, .085), (.05, .013, .006), SOOT, bevel=0)
        r.cone(fore, (.505, .062*s, .065), (.518, .066*s, .13), .02, .001, FANG, seg=8, metal=.3)
        r.cone(fore, (.45, .064*s, .065), (.456, .068*s, .115), .018, .001, FANG, seg=8, metal=.3)
        r.cone(fore, (.4, .064*s, .065), (.402, .068*s, .105), .016, .001, FANG, seg=8, metal=.3)
        # Cheek plates that hold the hinge pin.
        r.plate(fore, [(-.05, .02), (.09, .03), (.05, .11), (.015, .138), (-.025, .13), (-.05, .09)], .016, IRON, (0, .088*s, 0), SIDE, metal=1, bevel=.004)
    r.cone(fore, (0, -.108, .1), (0, .108, .1), .023, .023, GILT, metal=1)
    for s in S:
        r.lathe(fore, [(.034, 0), (.036, .008), (.02, .018)], GILT, (0, .098*s, .1), (-90*s, 0, 0), metal=1)
    recoil = r.bone('recoil', fore, (.17, 0, .07))
    r.sweep(recoil, [(.032*cos(j/10), .032*sin(j/10), j/40) for j in range(41)], [.0095]*41, GILT, metal=1)

    jaw = r.bone('jaw', fore, (0, 0, .1))
    # One pressing of enamelled steel: low at the pin, a skull at the brow, a stop, then the blunt stapler nose.
    loft(r, jaw, [(-.055, 0, .005, .04, .026), (-.02, 0, .012, .068, .042), (.1, 0, .034, .08, .05), (.23, 0, .064, .093, .062), (.33, 0, .076, .098, .066),
                  (.43, 0, .058, .08, .054), (.53, 0, .046, .074, .05), (.61, 0, .044, .08, .052), (.655, 0, .036, .066, .04), (.678, 0, .03, .036, .02)], OXBLOOD, 3, metal=.45)
    r.box(jaw, (.33, 0, -.012), (.6, .108, .036), STEEL, metal=1, bevel=.006)          # the magazine
    loft(r, jaw, [(.08, 0, .084, .018, .008), (.2, 0, .122, .026, .012), (.31, 0, .143, .024, .012), (.4, 0, .124, .014, .01), (.5, 0, .1, .01, .008)], OXDARK, 2.4)
    for s in S:
        wire(r, jaw, [(-.02, .07*s, -.01), (.1, .083*s, -.006), (.3, .1*s, .006), (.45, .083*s, .0), (.6, .083*s, -.004), (.655, .066*s, .0)], .011, .011, GILT, metal=1)
        # Sunken eye, lamp behind it, brow hammered down over both.
        r.ball(jaw, (.335, .085*s, .078), (.05, .024, .036), SOOT)
        r.ball(jaw, (.35, .099*s, .076), (.03, .015, .019), EMBER, (0, 14, 0), glow=1.8)
        r.ball(jaw, (.362, .112*s, .077), (.006, .006, .016), SOOT, (0, 14, 0))
        wire(r, jaw, [(.25, .093*s, .135), (.32, .11*s, .125), (.385, .1*s, .092), (.42, .076*s, .076)], .021, .012, OXDARK)
        r.ball(jaw, (.664, .03*s, .052), (.012, .011, .01), SOOT)
        # The row of staples waiting in the magazine: three pairs of fangs.
        for x, d, w in ((.61, .135, .019), (.53, .09, .016), (.46, .07, .014)):
            r.box(jaw, (x, .048*s, -.028), (.024, .024, .03), STEEL, metal=1, bevel=.004)
            r.cone(jaw, (x, .048*s, -.035), (x-.006, .046*s, -.035-d), w, .002, FANG, seg=8, metal=.3)
    r.ball(jaw, (.655, 0, .062), (.034, .044, .026), SOOT)
    ears = []
    for s in S:
        e = r.bone(f'ear{s}', jaw, (.2, .066*s, .105), (-24*s, 0, -20*s))
        rows = [(.045, 0, 0, .012, .012), (.0, 0, .04, .016, .044), (-.045, .008*s, .1, .012, .042), (-.105, .02*s, .16, .007, .022), (-.15, .03*s, .19, .002, .002)]
        loft(r, e, rows, OXBLOOD, 1.7, metal=.45)
        loft(r, e, [(x+.004, y+s*w*.75, z+.002, w*.5, h*.6) for x, y, z, w, h in rows[1:4]], SOOT, 1.7)
        ears.append(e)
    shot = r.bone('shot')
    r.box(shot, (0, 0, .07), (.02, .1, .02), STEEL, metal=1, bevel=.003)
    for s in S:
        r.cone(shot, (0, .042*s, .072), (0, .042*s, 0), .011, .003, STEEL, seg=8, metal=1)

    # Legs: shoulder or hip, elbow or knee, and a rigid pastern standing on the paw.
    legs = []
    for front in (True, False):
        for s in S:
            n = f'{"f" if front else "h"}{s}'
            up, low, paw = r.bone('up'+n), r.bone('low'+n), r.bone('paw'+n)
            if front:
                a, b, wrist = .15, .15, (-.016, 0, .095)
                loft(r, up, [(-.035, 0, 0, .026, .036), (.02, 0, 0, .042, .056), (.09, 0, .004, .034, .042), (a, 0, 0, .024, .027)], PEWTER, 2.4, metal=1)
                loft(r, low, [(-.02, 0, .008, .022, .024), (.03, 0, .002, .027, .031), (.1, 0, 0, .019, .021), (b, 0, 0, .02, .021)], PEWTER, 2.4, metal=1)
            else:
                a, b, wrist = .165, .155, (-.075, 0, .135)
                loft(r, up, [(-.045, 0, 0, .03, .05), (.01, 0, 0, .05, .076), (.08, 0, .002, .043, .06), (a, 0, 0, .026, .03)], PEWTER, 2.4, metal=1)
                loft(r, low, [(-.02, 0, .002, .024, .027), (.035, 0, -.008, .029, .036), (.11, 0, -.002, .017, .02), (b, 0, 0, .018, .021)], PEWTER, 2.4, metal=1)
            r.ball(up, (0, .03*s, 0), (.032, .034, .032), GILT, metal=1)
            r.ball(low, O, (.029, .034, .029), GILT, metal=1)
            r.cone(paw, wrist, (0, 0, .034), .021, .024, PEWTER, metal=1)
            r.ball(paw, wrist, (.024, .028, .024), GILT, metal=1)
            r.ball(paw, (.016, 0, .028), (.056, .044, .03), IRON, metal=1)
            for j in (-1, 0, 1):
                r.ball(paw, (.052-.008*abs(j), .026*j, .02), (.026, .016, .02), IRON, metal=1)
                r.cone(paw, (.066-.008*abs(j), .027*j, .022), (.1-.01*abs(j), .03*j, .002), .01, .001, STEEL, seg=8, metal=1)
            legs.append((up, low, paw, front, s, a, b, wrist))

    def pose(p, attack):
        if attack:
            x = beat(p, (0, -.035, -.075, -.085, .045, .1, .065, .02))
            z = beat(p, (0, -.03, -.062, -.07, 0, -.012, -.03, -.01))
            hips = beat(p, (0, -3, -7, -8, -9, 5, 4, 1))
            chest = beat(p, (0, 3, -2, -5, -12, 13, 6, 0))
            gape = beat(p, (-13, -30, -46, -52, -40, 3, -2, -10))
            ear = beat(p, (0, -16, -28, -32, -26, 26, 12, 2))
            wag = beat(p, (0, -9, -16, -18, 6, 20, -10, 4))
            turn = beat(p, (0, -50, -95, -120, 40, 190, 290, 345), 360)
            roll = yaw = 0
        else:
            # Sink on contact so the wrist can reach the ground at full stride.
            x, z = 0, -.024*cos(2*p)
            hips, chest = -4*sin(2*p, .05), 5*sin(2*p, -.04)
            gape, ear, wag = -13-7*sin(2*p, -.14), 12*sin(2*p, -.2), 0
            turn, roll, yaw = 360*p, 4*sin(p), 5*cos(p)
        r.pose(B, (roll, hips, yaw), (x, 0, z))
        r.pose(fore, (-1.5*roll, chest, -1.9*yaw))
        r.pose(jaw, (0, gape, 0))
        r.pose(recoil, scale=(1, 1, .06+.17*math.sin(math.radians(max(0, -gape)))+.055))
        for s, e in zip(S, ears):
            r.pose(e, (s*ear*.4, -ear, s*(3*sin(p, -.1) if not attack else 0)))
        for i, b in enumerate(tail):
            r.pose(b, (0, wag*.6+(3*sin(2*p, -.1*i) if not attack else 0), (13 if not attack else 7)*sin(2*p, -.11*i)))
        r.pose(wind, (turn, 0, 0))
        flown = beat(p, (0, 0, 0, 0, 0, .35, 1, 0)) if attack and .55 < p < .85 else 0
        r.pose(shot, (0, -25*(1-flown), 0), (.5+.09*flown, 0, .1*(1-flown)), 1 if flown else .001)
        for up, low, paw, front, s, a, b, wrist in legs:
            home = (.115, .125*s, 0) if front else (-.2, .13*s, 0)
            if attack:
                late = s < 0
                dx = beat(p, (0, 0, 0, 0, .075, .115, .115, .05 if late else .1)) if front else 0
                dz = beat(p, (0, 0, 0, 0, .075, 0, 0, .045 if late else 0)) if front else 0
                push = beat(p, (0, 0, 0, 0, .7, 0, 0, .4 if late else 0)) if front else beat(p, (0, 0, 0, .1, .75, .6, .2, 0))
                dx += .025*s if front else -.03*s
            else:
                dx, dz, push = pace(p+(.5 if (s > 0) == front else 0), .382, .096, .5)
            at = Vector(home) + Vector((dx, 0, max(0, dz)))
            plant(r, paw, at, 46*push, 0, .085)
            hip = spot(r, fore, (.235, .1*s, -.05)) if front else spot(r, B, (-.01, .086*s, .005))
            bend(r, up, low, hip, spot(r, paw, wrist), a, b, (-1, 0, .1) if front else (1, 0, .25))
    return r, pose


def vane_rooster():
    r = model(0, .27, .25)
    r.fluted(B, [(.22, 0), (.22, .05), (.1, .1), (.05, .16)], SLATE7)
    r.cone(B, (0, 0, .1), (0, 0, .72), .036, .03, GOLD)
    cross = r.bone('cross', B, (0, 0, .32))
    for a in (0, 90):
        r.cone(cross, (-.3 if a == 0 else 0, -.3 if a else 0, 0), (.3 if a == 0 else 0, .3 if a else 0, 0), .024, .024, TIN)
    r.cone(cross, (.27, 0, 0), (.42, 0, 0), .085, .004, RED)
    r.box(cross, (-.3, 0, 0), (.13, .03, .15), RED)
    for s in S:
        r.ball(cross, (0, .31*s, 0), .055, GOLD)
    bird = r.bone('bird', B, (0, 0, .62))
    r.shroud(bird, [(-.12, -.02), (.12, -.02), (.24, .12), (.25, .33), (.33, .4), (.25, .46), (.21, .53), (.1, .5), (.08, .33), (-.06, .2), (-.18, .24), (-.22, .42), (-.36, .5), (-.44, .36), (-.4, .16), (-.28, .03)], .1, COPPER, rot=SIDE)
    r.shroud(bird, [(-.13, .05), (.08, .05), (.12, .15), (-.02, .18), (-.17, .15)], .16, '#ee9a5c', rot=SIDE)
    r.plate(bird, [(.07, .48), (.05, .6), (.12, .56), (.15, .65), (.19, .57), (.26, .6), (.23, .48)], .07, RED, rot=SIDE)
    r.plate(bird, [(.24, .36), (.33, .33), (.26, .23)], .07, RED, rot=SIDE)
    r.cone(bird, (.26, 0, .41), (.42, 0, .37), .06, .005, GOLD)
    for s in S:
        r.ball(bird, (.18, .055*s, .43), (.064, .018, .046), INK)
        r.ball(bird, (.19, .072*s, .427), (.024, .012, .018), '#ffad34', glow=1.5)
        r.path(bird, [(.263,.063*s,.437),(.18,.078*s,.468),(.113,.059*s,.472)],
               .019, .008, GOLD)
    for i, z in enumerate((.42, .3, .18)):
        r.shroud(bird, [(-.36+.03*i, z), (-.58+.03*i, z+.12), (-.5+.03*i, z-.05)], .06, JADE, rot=SIDE)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r, B, p if not attack else .02, .13, .07*k)
        r.pose(cross, (0, 0, 360*p))
        r.pose(bird, (0, 7*sin(p, -.1)+28*k, 16*sin(p)*(1-abs(k))))
    return r, r.animate(pose, .9, 9)


def crane_tortoise():
    r = model(.2, .42, .32)
    legs = quadruped(r, B, .25, .24, .17, .085, JADE, '#185244')
    r.fluted(B, [(.38, 0), (.4, .06), (.34, .2), (.2, .31), (.03, .34)], '#ffc02e', rot=(0, 0, 0), n=12, smooth=False)
    r.ring(B, (0, 0, .04), .38, .04, INK)
    for i in range(8):
        r.ball(B, (.33*cos(i/8), .33*sin(i/8), .17), .03, SLATE7, outline=False)
    head = r.bone('head', B, (.36, 0, .07))
    r.limb(head, O, (.13, 0, .06), .09, .1, JADE)
    r.shell(head, (.19, 0, .1), (.14, .13, .12), '#35a184')
    eyes(r, head, .26, .085, .15, .05, PAPER)
    mouth(r, head, (.325, 0, .06), .06, .014)
    r.fluted(head, [(.16, 0), (.13, .05), (.1, .11), (.02, .13)], '#ffc02e', (.17, 0, .18))
    boom = r.bone('boom', B, (-.08, 0, .32))
    r.bind(boom, (0, 0, .05), (.22, .22, .14), RED)
    r.cone(boom, (0, 0, .08), (.36, 0, .56), .045, .032, RED)
    r.cone(boom, (-.1, 0, .08), (.36, 0, .56), .025, .02, RED)
    r.cone(boom, (.36, -.06, .56), (.36, .06, .56), .065, .065, GOLD)
    ball = r.bone('ball', boom, (.4, 0, .54))
    for i in range(3):
        r.ring(ball, (0, 0, -.05-.075*i), .035, .016, TIN, (90, 0, 90*(i % 2)))
    r.casing(ball, (0, 0, -.38), .165, '#3c3c4c', metal=1)
    r.ball(ball, (.07, -.09, -.31), .035, PAPER, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        legs(p, 18)
        r.pose(B, (4*sin(p), 3*k, 0), (0, 0, .015*abs(sin(p))))
        r.pose(head, (0, 5*sin(2*p)-10*k, 7*sin(p)))
        r.pose(boom, (0, 12*k, 10*sin(p)*(1-abs(k))))
        r.pose(ball, (13*sin(p, -.2)*(1-abs(k)), 9*cos(p, -.2)*(1-abs(k))+(40*-k if k < 0 else -45*k), 0))
    return r, r.animate(pose, 1.6, 7)


ENEMIES.update({
    'stapler_pup': (stapler_pup, 128, 1.6, True),
    'vane_rooster': (vane_rooster, 128, 1.6, True),
    'crane_tortoise': (crane_tortoise, 128, 1.6, True),
})

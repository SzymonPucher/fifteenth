"""The eighteen enemies: each builder returns (rig, pose) where pose(p, attack) sets the bones for loop phase p in [0, 1).
Models face +X with Z up. Colours come from the game palette (src/ui/palette.ts)."""
import math
import random

from mathutils import Vector

from anatomy import (FRONT, O, SIDE, SIDES, Arm, Beast, Biped, Leg, beat, brawn_arm, brawn_leg, bundle, claw, curve, dots,
                     fist, flap, fur, grip, hood, hoofed, horn, lamps, loft, lunge, pace, rack, sheet, shroud, spot, trail, wire)
from patina import PatinaRig

SLATE9, SLATE8, SLATE7, SLATE6, SLATE4 = '#1c1f24', '#252a30', '#3d444d', '#535c67', '#7e8892'
UMBER9, UMBER7, UMBER5, UMBER3 = '#241c17', '#4a3a2e', '#6d5645', '#8f7560'
PAPER, PAPERD = '#d9cfbd', '#a89e8c'
OCHRE, OCHREL, RUST, RUSTL, BLOOD = '#c9973f', '#e2bd6e', '#a5512f', '#c9744d', '#8c2f2b'
TEAL, TEALL, FROST, MOSS, VIOLET, GOLD, INK = '#5f8f8b', '#8fb8b2', '#a9c8cc', '#6f8450', '#7d6a96', '#d8b25a', '#16141a'
ORC, ORCD = '#86a35c', '#6a8447'
SOOT = '#14161a'

sin = lambda p, o=0.0: math.sin((p + o) * math.tau)
cos = lambda p, o=0.0: math.cos((p + o) * math.tau)


def swing(p):
    """Strike curve: slow wind-up to -1, fast blow to +1, then recovery."""
    if p < 0.45:
        return -math.sin(p / 0.45 * math.pi / 2)
    if p < 0.62:
        return -1 + 2 * (p - 0.45) / 0.17
    return math.cos((p - 0.62) / 0.38 * math.pi / 2)


# --- two-legged ------------------------------------------------------------

def orc_flesh(r, skin, dark, pale, wide=.2, deep=.135):
    """Barrel chest, slab belly, bull neck and the heavy underslung head that both orcs share."""
    loft(r, 'hip', [(0, 0, -.075, wide * .5, deep * .72), (0, 0, -.02, wide * .72, deep * .95), (0, 0, .05, wide * .74, deep * .96), (0, 0, .1, wide * .66, deep * .85)], dark, 2.4)
    loft(r, 'chest', [(.0, 0, -.03, wide * .72, deep * .9), (.018, 0, .06, wide * .82, deep * 1.03), (.0, 0, .16, wide * .96, deep * 1.05), (-.018, 0, .245, wide * 1.04, deep), (-.012, 0, .3, wide * .74, deep * .74), (.03, 0, .345, wide * .42, deep * .6), (.08, 0, .37, wide * .36, deep * .52)], skin, 2.3, 24)
    for s in SIDES:
        r.ball('chest', (deep * .72, s * wide * .42, .2), (deep * .42, wide * .43, .062), pale, (0, 12, s * 14))
        loft(r, 'chest', [(-.03, s * wide * .95, .285, .03, .025), (-.02, s * wide * .6, .325, .05, .04), (.02, s * wide * .25, .35, .045, .04)], skin, 2, 12)
    for i in range(3):
        for s in SIDES:
            r.ball('chest', (deep * (1.0 - .03 * i), s * .038, .115 - .05 * i), (.022, .036, .024), pale)
    # Skull with a shelf of a brow, broad nose, and a jaw that closes over it from below.
    loft(r, 'head', [(-.125, 0, .02, .055, .06), (-.07, 0, .035, .104, .094), (.01, 0, .035, .114, .098), (.07, 0, .02, .1, .082), (.115, 0, -.004, .075, .058), (.14, 0, -.02, .05, .035)], skin, 2.2, 22)
    for s in SIDES:
        r.ball('head', (.092, s * .078, -.034), (.046, .028, .02), pale, (0, 24, -s * 20))
        wire(r, 'head', [(.03, s * .112, .068), (.095, s * .092, .07), (.138, s * .045, .054), (.137, 0, .034)], .018, .02, dark)
    lamps(r, 'head', .125, .05, .019, .021, '#ffc043', 1.7, '#1a1208', 24, '#17130f')
    loft(r, 'head', [(.11, 0, .036, .016, .014), (.152, 0, .006, .028, .022), (.17, 0, -.018, .038, .02), (.15, 0, -.034, .03, .01)], pale, 2, 14)
    dots(r, 'head', [(.184, s * .019, -.024, .0095) for s in SIDES], 0, '#1b130f')
    r.bone('jaw', 'head', (0, 0, -.045))
    loft(r, 'jaw', [(-.045, 0, .0, .07, .045), (.03, 0, -.03, .094, .044), (.1, 0, -.036, .082, .036), (.15, 0, -.028, .056, .026), (.166, 0, -.02, .035, .014)], skin, 2.3, 20)
    r.ball('jaw', (.085, 0, -.002), (.07, .07, .014), '#3a1414')
    bundle(r, 'jaw', [([(.128, s * .052, -.012), (.166, s * .064, .026), (.165, s * .07, .066), (.14, s * .072, .1)], [.017, .019, .013, .001]) for s in SIDES]
           + [([(.158 - .3 * abs(y), y, -.012), (.166 - .3 * abs(y), y, .014)], [.0085, .002]) for y in (-.028, -.01, .01, .028)], '#d9cba6', 9, 3)


def orc_ear(r, s, skin, inner, torn=0):
    bundle(r, 'head', [([(.0, s * .1, .03), (-.022, s * .155, .05), (-.06, s * .21, .075), (-.1, s * (.262 - torn), .115)], [(.022, .012), (.04, .013), (.027, .009), .001], (.6, 0, .8))], skin, 10, 4)
    bundle(r, 'head', [([(.012, s * .12, .032), (-.008, s * .16, .048), (-.05, s * .205, .073)], [(.01, .008), (.022, .009), (.008, .004)], (.6, 0, .8))], inner, 8, 3)


def orc_raider():
    skin, dark, pale = '#808b59', '#576142', '#9ca273'
    hide, belt, iron, steel, bone, rag, blood = '#5b4030', '#2f211a', '#4d555d', '#c2ccd0', '#cfc3a2', '#6d2a22', '#7e1f1c'
    r = PatinaRig()
    r.portrait_yaw = -26
    r.shadow(.29, .24)
    body = Biped(r, .425, .05, (.105, 0, .36), .085, .2, .195, .115, stoop=24, look=-36)
    orc_flesh(r, skin, dark, pale)
    orc_ear(r, 1, skin, '#6e3f35')
    orc_ear(r, -1, skin, '#6e3f35', .035)
    for z in (0, .022):
        r.ring('head', (-.03, .172, .035 - z), .013, .004, '#c08d3c', (90, 0, 0), metal=1)
    # A stripe of war paint over one eye, a ragged crest tied up in a bronze ring.
    bundle(r, 'head', [([(.055, .062, .108), (.128, .056, .06), (.15, .052, .036)], [(.018, .004), (.016, .005), (.012, .004)], (0, 1, 0)),
                       ([(.13, .066, -.012), (.125, .073, -.04), (.1, .08, -.066)], [(.012, .004), (.013, .004), (.004, .002)], (0, 1, 0))], blood, 8, 3)
    r.ring('head', (-.05, 0, .132), .026, .011, '#b07c35', (0, -18, 0), metal=1)
    crest = r.bone('crest', 'head', (-.055, 0, .14))
    bundle(r, crest, [([(0, 0, -.03), (-.02 - .01 * i, .012 * j, .045), (-.075 - .012 * i, .03 * j, .065 - .01 * i), (-.135 - .014 * i, .042 * j, .015 - .03 * i)], [.017, .018, .014, .001]) for i in range(3) for j in (-1, 0, 1)], '#231a18', 7, 3)
    # Hide harness: one plated shoulder, a wolf pelt over the other, belts and a skull for a buckle.
    loft(r, 'chest', [(0, 0, -.045, .152, .127), (.02, 0, .05, .172, .146), (.008, 0, .115, .188, .147), (0, 0, .12, .18, .138)], hide, 2.4, 26, bulge=lambda u, a: 1 + .02 * sin(a * 9))
    for z0, z1, w in ((.3, .03, .03), (.27, 0, .012)):
        bundle(r, 'chest', [([(-.02, .16, z0 + .02), (.115, .1, z0 - .05), (.158, 0, .17), (.158, -.1, .09), (.07, -.182, z1)], [(w, .01)] * 5, (0, .6, .8)),
                            ([(-.05, .15, z0 + .02), (-.14, .07, z0 - .06), (-.15, -.05, .13), (-.08, -.17, z1)], [(w, .01)] * 4, (0, .6, .8))], belt if w > .02 else '#a5762f', 8, 4)
    r.ring('chest', (.16, .0, .165), .03, .008, '#a5762f', (0, 80, 0), metal=1)
    pelt = [((-.02 + .1 * cos(a / 11), .175 + .085 * sin(a / 11), .33 - .012 * k), (cos(a / 11) * .8, .75 * sin(a / 11) + .45, -.45 - .5 * k), 1.15 - .1 * k) for k in range(3) for a in range(11)]
    fur(r, 'chest', pelt, '#4c4039', .115, .034, 3)
    fur(r, 'chest', pelt[::2], '#7b6a59', .1, .025, 8)
    fur(r, 'chest', [((-.12, .12 - .06 * i, .315), (-.7, .1, -.45), 1.1) for i in range(5)], '#5f5147', .13, .036, 5)
    plate = r.bone('spaulder', 'chest', (-.01, -.2, .285), (28, 0, 0))
    for i, (x, z, w) in enumerate(((.0, .02, .085), (.005, -.025, .092), (.008, -.07, .09))):
        sheet(r, plate, lambda u, v: ((v - .5) * 2.1 * w * (1 - .3 * u), -.012 - .11 * math.sin(u * 1.35) - .008 * i, .05 - .035 * i - .1 * (1 - math.cos(u * 1.35)) - .55 * w * (2 * v - 1) ** 2), iron, 7, 10, .014, metal=.9)
    bundle(r, plate, [([(.0, -.035, .06), (-.005, -.06, .13)], [.02, .001]), ([(.045, -.065, .02), (.06, -.11, .08)], [.015, .001]), ([(-.045, -.065, .02), (-.06, -.11, .08)], [.015, .001])], steel, 7, metal=.8)
    loft(r, 'hip', [(0, 0, .03, .158, .137), (0, 0, .04, .166, .145), (0, 0, .075, .163, .142), (0, 0, .085, .15, .13)], belt, 2.4, 24)
    r.ball('hip', (.15, 0, .06), (.026, .038, .042), bone)
    r.box('hip', (.162, 0, .025), (.022, .036, .024), bone, bevel=.006)
    dots(r, 'hip', [(.172, .016, .064, .011), (.172, -.016, .064, .011), (.176, 0, .046, .005)], 0, '#1c1512')
    dots(r, 'hip', [(.142 * cos(a / 14), .163 * sin(a / 14), .058, .0095) for a in range(2, 13)], 0, '#a5762f', metal=1)
    flaps = [flap(r, 'front', 'hip', (.138, 0, .035), .15, .25, rag, 3), flap(r, 'back', 'hip', (-.135, 0, .035), .2, .25, hide, 5)]
    for s in SIDES:
        sheet(r, 'hip', lambda u, v: (.1 * (2 * v - 1) * (1 + .2 * u), s * (.152 + .035 * u), .04 - .15 * u + .03 * (2 * v - 1) ** 2 * u), hide, 6, 8, .016)
    for leg in body.legs:
        brawn_leg(r, leg, .068, skin, '#4a372b', '#1d1613', '#8a6a45')
        fur(r, leg.low, [((.055, .055 * cos(a / 9), .055 * sin(a / 9)), (.8, .5 * cos(a / 9), .5 * sin(a / 9))) for a in range(9)], '#6a5a4b', .06, .022, 4)
    right = Arm(r, 'armR', 'chest', (-.012, -.2, .268), .19, .18, (-.6, -.7, -.4), False)
    left = Arm(r, 'armL', 'chest', (-.012, .2, .268), .19, .18, (-.8, .5, -.3))
    brawn_arm(r, right, .058, skin, belt, '#8f9aa0')
    brawn_arm(r, left, .058, skin, '#4a372b')
    claw(r, left.hand, skin, 1.15, '#2b221a', .8, 1)
    # Bearded axe, chipped along the edge, a trophy tied under its head.
    axe = r.bone('axe', 'chest')
    fist(r, axe, skin, 1.15, .02)
    bundle(r, axe, [([(-.17, 0, 0), (0, 0, .004), (.2, 0, 0), (.44, 0, -.006)], [.019, .018, .019, .02])], '#5b4231', 9, 3)
    for i in range(5):
        r.ring(axe, (-.13 + .016 * i, 0, 0), .02, .006, belt, FRONT)
    r.cone(axe, (-.2, 0, 0), (-.165, 0, 0), .012, .025, iron, metal=1)
    r.plate(axe, [(.285, .03), (.4, .035), (.41, -.03), (.47, -.13), (.485, -.24), (.4, -.215), (.3, -.25), (.215, -.31), (.225, -.21), (.27, -.13), (.285, -.03)], .034, iron, rot=SIDE, bevel=.008, metal=.6)
    r.plate(axe, [(.482, -.17), (.502, -.262), (.43, -.246), (.408, -.23), (.4, -.25), (.3, -.282), (.196, -.345), (.216, -.25), (.3, -.215), (.4, -.185)], .016, steel, rot=SIDE, bevel=.004, metal=.5)
    bundle(r, axe, [([(.345, 0, .02), (.36, 0, .075), (.4, 0, .12)], [.024, .017, .001])], iron, 8, 3, metal=.9)
    trophy = r.bone('trophy', axe, (.24, .015, 0))
    fur(r, trophy, [((0, .006 * i, 0), (0, .1 * i, -1), 1.1) for i in (-1, 0, 1)], blood, .13, .016, 4)

    def pose(p, attack):
        if attack:
            lunge(body, p)
            at = (beat(p, (.2, .14, .06, .04, .2, .25, .23, .21)), beat(p, (-.24, -.24, -.21, -.19, -.13, -.06, -.1, -.2)), beat(p, (.06, .17, .3, .33, .3, .2, .15, .08)))
            r.pose(axe, (0, beat(p, (-72, -100, -160, -196, -112, -46, -46, -58)), beat(p, (0, 0, 6, 10, 10, 14, 10, 3))), at)
            left.hang(beat(p, (.12, .16, .24, .25, .02, -.12, -.06, .06)), beat(p, (.07, .09, .1, .1, .12, .12, .1, .08)), beat(p, (-.25, -.2, -.12, -.1, -.24, -.25, -.26, -.26)))
            jaw = beat(p, (2, 6, 14, 17, 22, 8, 3, 2))
            sway = beat(p, (0, -4, -10, -8, 14, 22, 0, -6))
        else:
            body.walk(p, .36, .075, .58, .022, .022, 9, 4)
            r.pose(axe, (0, -82 + 9 * sin(p, -.05), 4 * cos(p)), (.19 + .05 * cos(p), -.245, .055 + .012 * cos(2 * p, -.2)))
            left.hang(.03 - .16 * cos(p, -.03), .075, -.31 + .05 * abs(cos(p)))
            jaw, sway = 3 + 3 * sin(2 * p), 13 * sin(2 * p, -.15)
        right.reach(spot(r, axe, grip(1.15)))
        r.pose('jaw', (0, jaw, 0))
        r.pose(crest, (6 * sin(p, -.15) * (not attack), -sway * .8, 0))
        r.pose(flaps[0], (5 * sin(p, -.1), -8 - sway * .8, 0))
        r.pose(flaps[1], (5 * sin(p, -.1), 10 - sway * .8, 0))
        r.pose(trophy, (0, 78 + sway, 0) if not attack else (0, beat(p, (72, 95, 122, 134, 100, 30, 28, 48)), 0))
        r.pose('spaulder', (3 * sin(2 * p), 0, 0))
    return r, pose


def orc_shield():
    skin, dark, pale = '#727f57', '#4d5840', '#8d9468'
    iron, steel, mail, rust, wood, wood2, brass, leather, bone = '#4a525a', '#a3adb2', '#666f77', '#7a3f26', '#5a4030', '#6d5039', '#b5863b', '#2e221c', '#cfc3a2'
    r = PatinaRig()
    r.portrait_yaw = -24
    r.shadow(.34, .3)
    body = Biped(r, .4, .05, (.09, 0, .375), .095, .188, .185, .135, stoop=15, look=-26)
    orc_flesh(r, skin, dark, pale, .2, .128)
    orc_ear(r, 1, skin, '#6e3f35', .03)
    orc_ear(r, -1, skin, '#6e3f35', .03)
    # Kettle helm with a rusted band, a nose guard and a spike that was never polished.
    r.lathe('head', [(.158, .035), (.162, .05), (.13, .062), (.128, .1), (.108, .15), (.065, .182), (.02, .192)], iron, (.005, 0, 0), (0, 6, 0), metal=.95)
    r.ring('head', (.01, 0, .066), .131, .012, rust, (0, 6, 0), metal=.4)
    dots(r, 'head', [(.01 + .14 * cos(a / 12), .14 * sin(a / 12), .066 - .015 * cos(a / 12), .009) for a in range(12)], 0, brass, metal=1)
    bundle(r, 'head', [([(.145, 0, .068), (.168, 0, .03), (.176, 0, -.012)], [(.02, .008), (.017, .008), (.022, .006)], (0, 1, 0))], iron, 8, 3, metal=.95)
    bundle(r, 'head', [([(.01, 0, .18), (.0, 0, .24), (-.02, 0, .31)], [.026, .016, .001]), ([(.005, 0, .185), (.005, 0, .205)], [.036, .03])], steel, 9, 2, metal=.8)
    bundle(r, 'head', [([(-.09, s * .09 * k, .04), (-.115, s * .09 * k, -.05), (-.12, s * .1 * k, -.12)], [(.05, .012), (.055, .012), (.04, .01)], (0, 1, 0)) for s in SIDES for k in (.3, .95)], mail, 8, 3, metal=.7)
    # Mail to the thighs under a scarred breastplate.
    loft(r, 'chest', [(0, 0, -.06, .178, .152), (.02, 0, .05, .196, .167), (.012, 0, .16, .226, .17), (-.01, 0, .25, .24, .158), (0, 0, .3, .165, .12)], mail, 2.4, 40, bulge=lambda u, a: 1 + .012 * sin(a * 20) * sin(u * 9), metal=.75)
    sheet(r, 'chest', lambda u, v: (.165 + .028 * math.sin(v * math.pi) - .03 * abs(2 * u - .9) ** 2 + .012 * (abs(v - .5) < .06), (v - .5) * (.27 + .09 * u), -.02 + .27 * u - .05 * u * (2 * abs(v - .5)) ** 2), iron, 9, 12, .016, metal=.95)
    dots(r, 'chest', [(.172, s * y, z, .009) for s in SIDES for y, z in ((.118, .01), (.14, .11), (.15, .19))], 0, brass, metal=1)
    wire(r, 'chest', [(.19, -.09, .2), (.21, -.03, .14), (.208, .02, .09)], .006, .003, '#1b1c1f')
    loft(r, 'hip', [(0, 0, .02, .182, .155), (0, 0, .035, .192, .166), (0, 0, .075, .19, .164), (0, 0, .09, .175, .15)], leather, 2.5, 24)
    r.lathe('hip', [(.045, 0), (.05, .012), (.03, .022), (.012, .026)], brass, (.16, 0, .055), FRONT, metal=1)
    for s in SIDES:
        for i in range(3):
            w = .115 - .008 * i
            sheet(r, 'chest', lambda u, v: ((v - .5) * 2 * w, s * (.17 + .125 * math.sin(.25 + u * 1.2) + .012 * i), .345 - .043 * i - .12 * (1 - math.cos(.25 + u * 1.2)) - .55 * w * (2 * v - 1) ** 2), (iron, steel, iron)[i] if s < 0 else iron, 7, 10, .015, metal=.95)
        bundle(r, 'chest', [([(x, s * .24, .33), (x * 1.3, s * .29, .39)], [.016, .001]) for x in (-.055, 0, .055)], steel, 7, metal=.8)
        for i in range(2):
            sheet(r, 'hip', lambda u, v: (.115 * (2 * v - 1), s * (.165 + .03 * u + .012 * i), .055 - .055 * i - .1 * u + .035 * (2 * v - 1) ** 2), iron, 5, 8, .015, metal=.95)
    flaps = [flap(r, 'front', 'hip', (.16, 0, .03), .17, .23, '#6b2a20', 6, trim=leather), flap(r, 'back', 'hip', (-.155, 0, .03), .23, .24, '#6b2a20', 2)]
    for leg in body.legs:
        brawn_leg(r, leg, .075, mail, iron, '#17181a')
        loft(r, leg.low, [(-.045, 0, .012, .04, .035), (0, 0, .024, .062, .06), (.045, 0, .012, .045, .045)], steel, 2.2, metal=.85)
        for q in (.4, .62, .82):
            r.ring(leg.low, (leg.b * q, 0, -.006), .066 - .02 * q, .007, rust, FRONT, metal=.4)
    right = Arm(r, 'armR', 'chest', (-.01, -.235, .275), .185, .175, (-.6, -.8, -.3), False)
    left = Arm(r, 'armL', 'chest', (-.01, .235, .275), .185, .175, (-.3, .9, -.5), False)
    brawn_arm(r, right, .062, skin, iron, steel)
    brawn_arm(r, left, .062, skin, iron, steel)
    # The door he took with him: planks, iron, and the marks of everyone who knocked.
    shield = r.bone('shield', 'chest')
    ys = (-.3, -.2, -.095, .005, .1, .2, .3)
    for i in range(6):
        a, b = ys[i] + .003, ys[i + 1] - .003
        rim = lambda y: math.sqrt(max(.002, .3 ** 2 - y * y))
        sheet(r, shield, lambda u, v: (.045 * (1 - ((a + (b - a) * v) ** 2 + ((2 * u - 1) * rim(a + (b - a) * v)) ** 2) / .09), a + (b - a) * v, (2 * u - 1) * rim(a + (b - a) * v)), (wood, wood2, '#4c362a')[i % 3], 10, 3, .03)
    r.ring(shield, (0, 0, 0), .3, .022, iron, FRONT, n=36, metal=.95)
    for a in (0, 90):
        bundle(r, shield, [([(.012, -.3 * cos(a / 360), -.3 * sin(a / 360)), (.056, -.15 * cos(a / 360), -.15 * sin(a / 360)), (.07, 0, 0), (.056, .15 * cos(a / 360), .15 * sin(a / 360)), (.012, .3 * cos(a / 360), .3 * sin(a / 360))], [(.012, .028)] * 5, (1, 0, 0))], iron, 8, 3, metal=.95)
    dots(r, shield, [(.022, .3 * cos(a / 16), .3 * sin(a / 16), .014) for a in range(16)] + [(.062, .17 * cos(a / 4), .17 * sin(a / 4), .013) for a in range(4)], 0, steel, metal=1)
    r.lathe(shield, [(.092, .035), (.096, .05), (.075, .085), (.04, .108), (.02, .115)], brass, rot=FRONT, metal=1)
    r.cone(shield, (.105, 0, 0), (.185, 0, 0), .024, .001, steel, metal=.85)
    bundle(r, shield, [([(.029, .05, .22), (.04, .11, .15), (.038, .17, .1)], [.002, .008, .002]), ([(.027, .13, .2), (.032, .17, .14), (.028, .22, .09)], [.002, .007, .002]), ([(.034, -.2, -.05), (.04, -.12, -.13), (.026, -.08, -.22)], [.002, .009, .002])], '#1d1511', 6, 3)
    bundle(r, shield, [([(-.12, -.03, .1), (.07, -.045, .115)], [.007, .007]), ([(-.1, -.028, .098), (-.16, -.03, .097)], [.007, .02]), ([(-.09, -.15, -.12), (.055, -.15, -.13)], [.007, .007])], bone, 7)
    mace = r.bone('mace', 'chest')
    fist(r, mace, skin, 1.2, .021)
    bundle(r, mace, [([(-.13, 0, 0), (.3, 0, 0)], [.019, .022])], wood, 9)
    r.ball(mace, (-.14, 0, 0), .028, iron, metal=1)
    r.lathe(mace, [(.03, -.075), (.05, -.06), (.075, -.02), (.08, .0), (.075, .02), (.05, .06), (.03, .075)], iron, (.35, 0, 0), FRONT, metal=.95)
    bundle(r, mace, [([(.35 + .035 * h, .07 * cos(a / 6 + h * .08), .07 * sin(a / 6 + h * .08)), (.35 + .06 * h, .14 * cos(a / 6 + h * .08), .14 * sin(a / 6 + h * .08))], [.021, .001]) for a in range(6) for h in (-1, 1)] + [([(.42, 0, 0), (.48, 0, 0)], [.024, .001])], steel, 6, metal=.85)

    def pose(p, attack):
        if attack:
            # The shield goes in first, the mace follows over its rim.
            lunge(body, p, reach=.9, twist=.7, dip=.8)
            r.pose(shield, (0, beat(p, (-8, -4, 0, 2, -16, -12, -8, -8)), beat(p, (4, 10, 22, 26, 4, 30, 26, 10))), (beat(p, (.27, .24, .2, .19, .37, .28, .26, .27)), beat(p, (.13, .13, .13, .13, .06, .19, .19, .15)), beat(p, (.1, .11, .12, .12, .13, .06, .07, .09))))
            r.pose(mace, (0, beat(p, (-58, -88, -140, -178, -140, -38, -34, -48)), beat(p, (0, 0, -4, -6, 0, 14, 10, 2))), (beat(p, (.17, .11, .03, .01, .05, .27, .25, .2)), beat(p, (-.27, -.28, -.25, -.23, -.2, -.1, -.13, -.23)), beat(p, (.06, .16, .27, .31, .34, .16, .11, .06))))
            jaw, sway = beat(p, (2, 5, 9, 14, 18, 14, 6, 2)), beat(p, (0, -4, -8, -6, 10, 18, 0, -5))
        else:
            body.walk(p, .29, .055, .64, .018, .026, 7, 5)
            r.pose(shield, (3 * sin(p), -9 + 2 * sin(2 * p), 8 + 3 * cos(p)), (.265 + .012 * cos(p), .13, .095 + .012 * cos(2 * p, -.12)))
            r.pose(mace, (0, -44 + 8 * sin(p, -.05), 0), (.14 + .045 * cos(p), -.275, .035))
            jaw, sway = 2 + 2 * sin(2 * p), 11 * sin(2 * p, -.15)
        right.reach(spot(r, mace, grip(1.2)))
        left.reach(spot(r, shield, (-.045, .02, .0)))
        r.pose('jaw', (0, jaw, 0))
        r.pose(flaps[0], (4 * sin(p, -.1), -6 - sway * .7, 0))
        r.pose(flaps[1], (4 * sin(p, -.1), 8 - sway * .7, 0))
    return r, pose


def elf_skirmisher():
    skin, hollow, teal, deep, leather, dark, gold, steel, scarf = '#c9bca6', '#8d7c6c', '#3f6d69', '#274947', '#5a4434', '#231d1b', '#c39a4a', '#b9d2d6', '#6c2f2b'
    r = PatinaRig()
    r.portrait_yaw = -14
    r.shadow(.26, .2)
    body = Biped(r, .5, .05, (.045, 0, .325), .055, .24, .245, .06, (-.04, 0, .075), .095, 6, 16, -22)
    loft(r, 'hip', [(0, 0, -.06, .06, .05), (0, 0, 0, .088, .068), (0, 0, .06, .078, .062)], dark, 2.3)
    loft(r, 'chest', [(0, 0, -.02, .076, .06), (0, 0, .05, .078, .064), (.004, 0, .13, .1, .078), (-.004, 0, .21, .116, .076), (0, 0, .265, .07, .056), (.02, 0, .31, .036, .038)], teal, 2.2)
    # Scaled leather over the ribs, crossed baldric, a row of throwing knives.
    for i in range(4):
        loft(r, 'chest', [(0, 0, .0 + .05 * i, .084 + .009 * i, .07 + .004 * i), (.002, 0, .012 + .05 * i, .09 + .009 * i, .076 + .004 * i), (.002, 0, .052 + .05 * i, .083 + .01 * i, .068 + .005 * i)], leather, 2.3, 24, 2, bulge=lambda u, a: 1 + .05 * (1 - u) * abs(sin(a * 5)))
    bundle(r, 'chest', [([(-.02, .1, .25), (.07, .06, .2), (.092, -.01, .12), (.05, -.085, .02)], [(.019, .007)] * 4, (0, .6, .8)), ([(-.04, .09, .25), (-.085, .02, .18), (-.06, -.08, .04)], [(.019, .007)] * 3, (0, .6, .8))], dark, 8, 4)
    bundle(r, 'chest', [([(.1 - .006 * i, .044 - .036 * i, .2 - .036 * i), (.104 - .006 * i, .03 - .036 * i, .125 - .036 * i)], [.011, .002]) for i in range(3)], steel, 6, metal=.8)
    loft(r, 'hip', [(0, 0, .03, .09, .073), (0, 0, .045, .095, .078), (0, 0, .07, .088, .072)], dark, 2.3)
    r.ball('hip', (.08, 0, .052), (.012, .022, .022), gold, metal=1)
    r.ball('hip', (.01, .1, .02), (.035, .028, .042), leather)
    skirts = [flap(r, 'front', 'hip', (.072, 0, .035), .1, .26, teal, 7, 3, taper=.6), flap(r, 'back', 'hip', (-.07, 0, .035), .15, .27, deep, 9, 4, taper=.8)]
    # A starved, sharp face far back in the cowl, scarf over the mouth, ears cut through the cloth.
    loft(r, 'head', [(-.07, 0, .02, .06, .07), (.0, 0, .025, .076, .088), (.05, 0, .01, .066, .082), (.085, 0, -.012, .045, .062), (.097, 0, -.02, .026, .04)], skin, 2.1)
    loft(r, 'head', [(.08, 0, .035, .012, .01), (.112, 0, -.004, .013, .014), (.105, 0, -.016, .014, .008)], skin, 2, 10)
    for s in SIDES:
        wire(r, 'head', [(.05, s * .064, .045), (.086, s * .046, .038), (.102, s * .012, .02)], .008, .009, hollow)
    lamps(r, 'head', .086, .034, .012, .0175, '#d8f6f2', 1.9, None, 26, '#1d1a1c')
    loft(r, 'head', [(-.03, 0, -.075, .07, .035), (.03, 0, -.062, .078, .045), (.09, 0, -.048, .058, .036), (.112, 0, -.04, .03, .02)], scarf, 2.3, 24, bulge=lambda u, a: 1 + .04 * sin(a * 5 + u * 2))
    r.ring('chest', (.02, 0, .305), .062, .026, scarf, (0, 10, 0))
    hood(r, 'head', [(-.33, -.03, .004, .004), (-.25, .02, .03, .026), (-.15, .045, .075, .07), (-.05, .035, .102, .112), (.045, .025, .102, .122), (.1, .016, .086, .114)], teal, .05)
    hood(r, 'head', [(-.02, .02, .092, .108), (.06, .018, .092, .108), (.094, .012, .078, .102)], deep, .046)
    for s in SIDES:
        bundle(r, 'head', [([(.015, s * .085, .02), (-.03, s * .155, .03), (-.1, s * .215, .045), (-.2, s * .265, .07)], [(.02, .009), (.034, .01), (.023, .007), .001], (.5, 0, .86))], skin, 9, 4)
        bundle(r, 'head', [([(.02, s * .11, .024), (-.02, s * .157, .031), (-.09, s * .211, .046)], [(.008, .006), (.015, .008), (.004, .004)], (.5, 0, .86))], '#9a5f52', 8, 3)
        r.ring('head', (-.035, s * .172, .04), .012, .004, gold, (80, 0, 0), metal=1)
    tail = r.bone('scarf', 'chest', (-.05, .03, .3))
    bundle(r, tail, [([O, (-.09, .02, .015), (-.18, 0, -.005), (-.28, .03, .02)], [(.03, .008), (.034, .007), (.03, .006), (.012, .004)], (0, .5, .86))], scarf, 8, 4)
    # Three tiers of cloak, each trailing the one above.
    cape = []
    for i, (w, l) in enumerate(((.24, .2), (.29, .19), (.31, .2))):
        b = r.bone(f'cape{i}', cape[-1] if cape else 'chest', (-.075, 0, .27) if not i else (-.004, 0, -.15))
        rnd = random.Random(i + 4)
        rags = [rnd.uniform(.55, 1.1) for _ in range(8)]
        sheet(r, b, lambda u, v: (-.028 - .05 * math.sin(v * math.pi) + .013 * cos(v * 3.5, i * .3) * (.4 + u) + .006 * i, w * (v - .5) * (1 + .16 * u), .02 - l * u * (1 + (rags[min(6, int(v * 7))] * (1 - v * 7 % 1) + rags[min(7, int(v * 7) + 1)] * (v * 7 % 1) - 1) * u ** 2 * (.3 if i < 2 else .8))), (teal, deep, teal)[i], 8, 28, .011)
        cape.append(b)
    sheet(r, 'chest', lambda u, v: (-.01 + (.085 + .05 * u) * cos(v), (.075 + .075 * u) * sin(v), .325 - .085 * u - .018 * u * abs(sin(v * 4))), deep, 5, 40, .012)
    for leg in body.legs:
        g = .042
        loft(r, leg.up, [(-.03, 0, 0, g, g * 1.1), (.05, 0, 0, g * 1.15, g * 1.3), (.15, 0, 0, g * .85, g * .95), (.24, 0, 0, g * .66, g * .7)], dark, 2.2)
        loft(r, leg.low, [(-.05, 0, .008, g * .8, g * .85), (-.03, 0, .006, g * .95, g), (.07, 0, -.008, g * .82, g * 1.0), (.17, 0, 0, g * .56, g * .62), (.245, 0, 0, g * .55, g * .6)], leather, 2.2)
        for q in (.02, .08, .14, .2):
            r.ring(leg.low, (q, 0, -.003), g * (.98 - 1.6 * q), .006, dark, FRONT)
        loft(r, leg.foot, [(-.045, 0, .095, .022, .026), (-.045, 0, .05, .027, .036), (.0, 0, .036, .031, .026), (.07, 0, .02, .032, .017), (.115, 0, .02, .008, .008)], leather, 2.4)
    arms, blades = [], []
    for s in SIDES:
        arm = Arm(r, f'arm{s}', 'chest', (0, s * .115, .235), .175, .17, (-.7, s * .7, -.3), False)
        loft(r, arm.up, [(-.02, 0, 0, .028, .03), (.02, 0, 0, .036, .038), (.09, 0, 0, .03, .031), (.175, 0, 0, .023, .024)], teal, 2.1, 14)
        loft(r, arm.low, [(-.015, 0, 0, .024, .024), (.03, 0, 0, .031, .031), (.12, 0, 0, .025, .024), (.17, 0, 0, .019, .018)], leather, 2.1, 14)
        for q in (.03, .075, .12):
            r.ring(arm.low, (q, 0, 0), .032 - .05 * q, .0055, gold if q == .075 else dark, FRONT, metal=.5)
        b = r.bone(f'blade{s}', 'chest')
        fist(r, b, skin, .8, .013)
        bundle(r, b, [([(-.055, 0, 0), (.05, 0, 0)], [.013, .013])], dark, 8)
        r.ball(b, (.052, 0, 0), (.009, .016, .03), gold, metal=1)
        bundle(r, b, [([(.05, 0, 0), (.14, 0, -.006), (.24, 0, .006), (.33, 0, .05)], [(.019, .006), (.026, .006), (.022, .005), .001], (0, 0, 1))], steel, 8, 5, metal=.65)
        arms.append(arm)
        blades.append(b)

    def pose(p, attack):
        if attack:
            # Two cuts in one turn: the right blade rises across, the left comes back down over it.
            turn = beat(p, (0, -14, -26, -10, 24, 34, 16, 4))
            body.stand((beat(p, (0, -.02, -.04, .03, .07, .09, .06, .02)), 0, beat(p, (-.04, -.06, -.07, -.03, -.01, -.05, -.06, -.05))), (0, 0, turn * .5),
                       (0, beat(p, (2, 6, 8, 2, -6, 8, 8, 3)), turn), (0, beat(p, (0, -4, -5, 0, 5, -5, -4, 0)), -turn * 1.2),
                       (beat(p, (.12, .12, .1, .16, .19, .19, .18, .14)), beat(p, (0, 0, .03, .05, 0, 0, 0, .02)), 0), (-.17, 0, beat(p, (12, 6, 2, 14, 34, 40, 30, 18))))
            one = ((beat(p, (.16, .06, -.06, .16, .32, .24, .2, .18)), beat(p, (-.16, -.24, -.26, -.2, .02, .16, -.04, -.14)), beat(p, (.12, .06, .02, .1, .24, .32, .2, .14))), (0, beat(p, (-22, 30, 62, 10, -25, -45, -40, -28)), beat(p, (0, -30, -60, -25, 40, 75, 30, 6))))
            two = ((beat(p, (.16, .2, .17, .06, .04, .24, .31, .22)), beat(p, (.16, .2, .24, .24, .22, .04, -.06, .1)), beat(p, (.12, .18, .28, .4, .46, .28, .02, .06))), (0, beat(p, (-22, -40, -70, -118, -128, -20, 30, 0)), beat(p, (0, 10, 24, 24, 14, -28, -42, -14))))
            wind, flag = beat(p, (10, 18, 26, 34, 40, 30, 14, 8)), beat(p, (0, 8, 14, 20, 26, 14, 2, -4))
        else:
            # All spring: long strides with both feet off the ground between them, blades trailing.
            body.walk(p, .56, .15, .4, .045, .008, 13, 3, 14, 2, 62)
            one, two = (((.0 + .13 * s * cos(p, -.02), s * .19, .06 + .035 * s * cos(p)), (0, 158 + 14 * s * cos(p), s * -9)) for s in (-1, 1))
            wind, flag = 46 + 6 * sin(2 * p, -.1), 12 * sin(2 * p, -.2)
        for arm, b, (at, turn2) in zip(arms, blades, (two, one)):
            r.pose(b, turn2, at)
            arm.reach(spot(r, b, grip(.8)))
        for i, b in enumerate(cape):
            r.pose(b, (3 * sin(p, -.1 * i), (wind if not i else wind * .22) + 7 * sin(2 * p, -.13 * i), 4 * sin(p, -.12 * i)))
        r.pose(tail, (0, flag - (12 if not attack else 34), 12 * sin(2 * p, -.1)))
        r.pose(skirts[0], (0, -10 + flag * .5, 0))
        r.pose(skirts[1], (0, 14 + wind * .5, 0))
    return r, pose


def corpse():
    skin, rot, bone, gut, rag, rope = '#8f9986', '#5f6a55', '#cbbf9f', '#5b2723', '#6a6152', '#8a7452'
    r = PatinaRig()
    r.portrait_yaw = -30
    r.shadow(.24, .21)
    body = Biped(r, .43, .05, (.07, 0, .34), .065, .205, .2, .085, stoop=24, look=-20)
    loft(r, 'hip', [(0, 0, -.06, .06, .05), (0, 0, 0, .1, .072), (0, 0, .055, .078, .06)], rot, 2.3)
    # The trunk is wasted to the spine at the waist and laid open on the left.
    loft(r, 'chest', [(-.02, 0, -.04, .058, .046), (-.015, 0, .04, .07, .06), (0, 0, .13, .108, .082), (-.005, 0, .22, .13, .08), (0, 0, .28, .082, .058), (.03, 0, .335, .036, .038), (.06, 0, .36, .034, .036)], rot, 2.2)
    r.ball('chest', (.045, .045, .12), (.056, .062, .085), gut)
    loft(r, 'chest', [(.0, -.045, .07, .062, .07), (.012, -.052, .15, .072, .079), (.0, -.055, .235, .078, .076), (0, -.04, .285, .05, .05)], skin, 2.2)
    bundle(r, 'chest', [([(-.075, .02, .245 - .043 * i), (-.05, .115 - .004 * i, .25 - .046 * i), (.05, .112 - .006 * i, .215 - .043 * i), (.1, .035, .205 - .04 * i)], [.009, .0115, .0115, .008]) for i in range(5) if i != 3]
           + [([(-.05, .115, .118), (.03, .125, .085)], [.011, .004]), ([(.1, .015, .25), (.104, .015, .06)], [.014, .01])], bone, 8, 4)
    bundle(r, 'chest', [([(-.088, 0, z), (-.112, 0, z - .012)], [.014, .003]) for z in (.02, .06, .1, .14, .18, .22, .26, .3)], bone, 6)
    wire(r, 'chest', [(.06, .04, .05), (.095, .05, .0), (.085, .06, -.06), (.07, .045, -.12)], .017, .01, gut)
    # Skull showing through on one side, the jaw hanging by one hinge.
    loft(r, 'head', [(-.095, 0, .025, .046, .05), (-.048, 0, .038, .08, .076), (.015, 0, .035, .086, .08), (.065, 0, .015, .072, .068), (.095, 0, -.012, .05, .04)], skin, 2.1)
    loft(r, 'head', [(-.03, .035, .062, .05, .06), (.03, .04, .055, .05, .06), (.07, .036, .024, .038, .042)], bone, 2.1, 14)
    for s in SIDES:
        r.ball('head', (.082, s * .038, .024), (.026, .027, .025), '#14120f')
        wire(r, 'head', [(.05, s * .075, .02), (.088, s * .06, -.008), (.105, s * .03, -.018)], .01, .012, skin if s < 0 else bone)
    r.ball('head', (.098, -.038, .022), .0135, '#9fe7dc', glow=2.2)
    r.ball('head', (.094, .038, .022), .008, '#9fe7dc', glow=1.4)
    r.ball('head', (.108, 0, -.002), (.012, .014, .018), '#14120f')
    bundle(r, 'head', [([(.1 - .3 * abs(y), y, -.035), (.103 - .3 * abs(y), y, -.056)], [.0075, .005]) for y in (-.036, -.022, -.008, .008, .036)], bone, 6)
    r.bone('jaw', 'head', (.0, 0, -.035))
    loft(r, 'jaw', [(-.02, 0, .0, .062, .03), (.045, 0, -.022, .06, .025), (.088, 0, -.026, .036, .019), (.1, 0, -.024, .02, .012)], skin, 2.3, 16)
    r.ball('jaw', (.05, 0, .0), (.045, .044, .012), gut)
    bundle(r, 'jaw', [([(.092 - .35 * abs(y), y, -.012), (.094 - .35 * abs(y), y, .008)], [.0075, .004]) for y in (-.03, -.012, .004, .02)], bone, 6)
    hair = [((-.04 - .015 * i, y, .125 - 2.6 * y * y - .01 * i), (-.6, 3.5 * y, -.75), 1) for i in range(3) for y in (-.075, -.05, -.02, .02, .052)]
    fur(r, 'head', hair, '#2e2a24', .19, .013, 6)
    # Grave linen, still tied where the undertaker left it.
    sheet(r, 'chest', lambda u, v: (-.01 + (.075 + .045 * u) * cos(v * .62 + .42), (.095 + .045 * u) * sin(v * .62 + .42), .3 - (.17 + .06 * sin(v * 2.6) + .03 * sin(v * 9)) * u), rag, 7, 30, .011)
    for z, w in ((.03, .1), (.045, .104)):
        r.ring('hip', (0, 0, z), w, .009, rope, (4, 5, 0))
    skirts = [flap(r, 'front', 'hip', (.075, -.02, .04), .16, .25, rag, 4, 4), flap(r, 'back', 'hip', (-.075, .01, .04), .19, .33, '#57503f', 8, 5)]
    end = r.bone('rope', 'hip', (.08, .06, .03))
    wire(r, end, [O, (.012, .01, -.08), (0, 0, -.17)], .009, .007, rope)
    for leg, g in zip(body.legs, (.043, .047)):
        loft(r, leg.up, [(-.03, 0, 0, g, g * 1.05), (.03, 0, 0, g * 1.08, g * 1.15), (.12, 0, 0, g * .78, g * .8), (.2, 0, 0, g * .72, g * .74)], rag, 2.2)
        loft(r, leg.low, [(-.035, 0, .004, g * .75, g * .8), (.0, 0, .008, g * .82, g * .9), (.07, 0, -.004, g * .66, g * .78), (.16, 0, 0, g * .46, g * .5), (.2, 0, 0, g * .46, g * .5)], skin, 2.2)
        x, _, z = leg.ankle
        loft(r, leg.foot, [(x, 0, z + .02, .021, .024), (x - .005, 0, .04, .025, .035), (x + .05, 0, .034, .03, .024), (.06, 0, .018, .038, .015), (.085, 0, .012, .03, .01)], skin, 2.4)
        bundle(r, leg.foot, [([(.06, .014 * j, .016), (.1 - .006 * abs(j), .017 * j, .008)], [.0105, .007]) for j in (-2, -1, 0, 1, 2)], skin, 7)
    right = Arm(r, 'armR', 'chest', (0, -.13, .25), .18, .175, (-.3, -.8, -.5))
    left = Arm(r, 'armL', 'chest', (0, .13, .25), .18, .175, (-.3, .8, -.5))
    for arm in (right, left):
        r.ball(arm.low, O, (.028, .027, .028), skin)
        loft(r, arm.up, [(-.03, 0, 0, .03, .032), (.015, 0, 0, .042, .043), (.08, 0, 0, .031, .032), (.17, 0, 0, .026, .027)], skin, 2.1, 14)
    loft(r, right.low, [(-.015, 0, 0, .026, .026), (.03, 0, 0, .032, .032), (.12, 0, 0, .022, .022), (.175, 0, 0, .019, .018)], skin, 2.1, 14)
    claw(r, right.hand, skin, 1.05, '#4a4436', .75, -1, .85)
    # Down to two bones below the left elbow.
    bundle(r, left.low, [([(-.01, .012, 0), (.08, .018, .004), (.175, .008, 0)], [.014, .0095, .012]), ([(0, -.014, 0), (.08, -.016, -.004), (.175, -.008, 0)], [.015, .0095, .011])], bone, 8, 3)
    bundle(r, left.low, [([(-.02, 0, 0), (.02, .012, 0), (.055, .024, 0)], [.028, .024, .001]), ([(-.02, 0, 0), (.02, -.012, .01), (.07, -.02, .012)], [.028, .024, .001])], skin, 8, 2)
    claw(r, left.hand, bone, 1.0, None, .9, 1, .62)

    def pose(p, attack):
        if attack:
            # Falls on its victim more than it strikes.
            lunge(body, p, reach=1.05, twist=.35, dip=.9)
            for arm, s, o in ((right, -1, 0), (left, 1, -.04)):
                arm.hang(beat(p + o, (.2, .16, .1, .08, .27, .31, .24, .2)), s * beat(p, (.0, .03, .08, .1, -.02, -.09, -.05, 0)), beat(p + o, (-.02, .1, .23, .27, .1, -.12, -.12, -.06)), wrist=(0, beat(p, (20, 0, -30, -35, 10, 50, 45, 28)), 0))
            jaw, sway, loll = beat(p, (16, 20, 26, 30, 34, 6, 10, 14)), beat(p, (0, -6, -10, -5, 14, 18, 2, -6)), beat(p, (12, 14, 16, 12, 4, -4, 4, 10))
            r.bones['head'].rotation_euler[0] += math.radians(loll)
        else:
            # One leg steps, the other is dragged after it on the side of its toes.
            body.walk(p, .23, .055, .62, .02, .028, 7, 5, 0, 3)
            hip = r.bones['hip']
            hip.rotation_euler[0] += math.radians(4 * cos(p, -.3))
            dx = body.legs[1]
            f, _, _ = pace(p + .5, .23, 0, .62)
            dx.put(f, 0, 14 + 8 * sin(p, .1), -.012, -34)
            r.pose('head', (17 + 6 * sin(p, -.15), 6 + 4 * sin(2 * p, -.2), 5 * sin(p, -.1)))
            right.hang(.21 + .03 * sin(p), -.05, -.12 + .035 * sin(p, .2), wrist=(0, 38 + 8 * sin(p, -.2), 0))
            left.hang(.25 + .025 * sin(p, .5), .05, .0 + .03 * sin(p, .1), wrist=(0, 24 + 10 * sin(p, -.3), 0))
            jaw, sway = 17 + 7 * sin(2 * p, -.25), 10 * sin(2 * p, -.15)
        r.pose('jaw', (8, jaw, 5))
        r.pose(end, (6 * sin(p), -14 - sway, 0))
        r.pose(skirts[0], (0, -10 - sway * .7, 0))
        r.pose(skirts[1], (0, 12 - sway * .7, 0))
    return r, pose


def iron_sentinel():
    iron, plate, steel, soot, rust, brass, fire, heart = '#5a636b', '#7b868e', '#b4bec2', '#1b1d20', '#7a4128', '#b5863b', '#ff7a22', '#ffd68a'
    r = PatinaRig()
    r.portrait_yaw = -26
    r.shadow(.38, .34)
    body = Biped(r, .4, .06, (.085, 0, .42), .12, .165, .165, .165, (-.03, 0, .085), .12, 8, 9, -9)
    loft(r, 'hip', [(0, 0, -.07, .1, .09), (0, 0, -.02, .165, .13), (0, 0, .05, .15, .13)], iron, 3, metal=.8)
    r.ring('hip', (0, 0, .055), .125, .026, soot)
    # The trunk is a boiler, wider at the shoulders, with a furnace door where the heart would be.
    loft(r, 'chest', [(0, 0, -.03, .15, .13), (.0, 0, .04, .2, .175), (.0, 0, .2, .24, .195), (-.01, 0, .34, .235, .18), (-.01, 0, .42, .17, .13), (-.01, 0, .44, .1, .08)], plate, 3.1, 32, metal=.8)
    for z, w, d in ((.045, .2, .175), (.365, .222, .168)):
        r.sweep('chest', [(0, 0, z - .014), (0, 0, z), (0, 0, z + .014)], [(w * .99, d * .99), (w * 1.05, d * 1.07), (w * .99, d * .99)], iron, n=32, across=(0, 1, 0), metal=.9)
        dots(r, 'chest', [(d * 1.08 * math.copysign(abs(cos(a / 20)) ** .7, cos(a / 20)), w * 1.06 * math.copysign(abs(sin(a / 20)) ** .7, sin(a / 20)), z, .011) for a in range(20)], 0, brass, metal=1)
    arch = [(-.115, .06), (-.12, .2), (-.085, .285), (0, .32), (.085, .285), (.12, .2), (.115, .06), (0, .045), (-.115, .06)]
    fire_b = r.bone('fire', 'chest', (.182, 0, .18))
    sheet(r, fire_b, lambda u, v: (.012, (2 * v - 1) * .108 * (1 - .5 * max(0, u - .6)), -.125 + .25 * u), fire, 6, 6, .01, glow=1.5)
    bundle(r, fire_b, [([(.012, y, -.105), (.016, y + .012 * k, -.05), (.012, y - .008 * k, .0 + .02 * k)], [.022, .021, .001]) for y, k in ((-.08, 1), (-.04, 2), (0, 1), (.045, 2.6), (.085, 1.4))], heart, 7, 3, glow=1.7)
    wire(r, 'chest', [(.198, y, z) for y, z in arch], .024, .024, iron, 4, 8, metal=.9)
    dots(r, 'chest', [(.22, y, z, .012) for y, z in arch[:-1]], 0, brass, metal=1)
    bundle(r, 'chest', [([(.212, y, .06), (.226, y, .18), (.21, y * .92, .31 - abs(y) * .5)], [.0125, .0125, .0125]) for y in (-.075, -.025, .025, .075)] + [([(.216, -.11, z), (.226, 0, z), (.216, .11, z)], [.011, .011, .011]) for z in (.13, .23)], soot, 7, 3)
    for z in (.1, .26):
        r.cone('chest', (.2, .125, z - .03), (.2, .125, z + .03), .02, .02, steel, metal=.9)
    r.ball('chest', (.225, -.13, .18), (.018, .02, .034), brass, metal=1)
    # Heat finds its way out between the plates.
    bundle(r, 'chest', [([(.13, s * .218, .1), (.09, s * .243, .17), (.12, s * .236, .24)], [.003, .008, .002]) for s in SIDES] + [([(-.12, s * .2, .12), (-.14, s * .19, .2)], [.006, .002]) for s in SIDES], fire, 6, 3, glow=1.6)
    for s, h in ((1, .3), (-1, .235)):
        top = Vector((-.2, s * .125, .42 + h))
        bundle(r, 'chest', [([(-.12, s * .11, .28), (-.17, s * .122, .4), top], [.05, .05, .045])], soot, 14, 4, metal=.5)
        r.lathe('chest', [(.044, -.02), (.062, 0), (.066, .03), (.05, .032), (.038, .01)], rust, top, metal=.6)
        r.ball('chest', top + Vector((0, 0, .018)), (.04, .04, .01), fire, glow=1.4)
        r.ring('chest', (-.165, s * .121, .41), .05, .01, brass, (0, -14, 0), metal=1)
    # A jousting helm sunk between the shoulders; nothing in it but light.
    loft(r, 'head', [(-.12, 0, .02, .05, .055), (-.07, 0, .035, .1, .092), (.01, 0, .035, .112, .1), (.08, 0, .01, .09, .092), (.135, 0, -.02, .045, .07), (.16, 0, -.03, .012, .04)], plate, 2.2, 24, metal=.85)
    bundle(r, 'head', [([(-.12, 0, .06), (-.05, 0, .13), (.05, 0, .135), (.13, 0, .06)], [(.012, .012), (.014, .02), (.012, .018), .004], (0, 1, 0))], iron, 8, 4, metal=.9)
    for s in SIDES:
        wire(r, 'head', [(.03, s * .112, .032), (.09, s * .088, .024), (.142, s * .034, .012)], .014, .012, soot)
        wire(r, 'head', [(.05, s * .112, .031), (.095, s * .088, .024), (.143, s * .036, .013)], .0095, .008, '#ffb04a', glow=2.2)
        dots(r, 'head', [(.105 + .014 * i, s * (.075 - .014 * i), -.032 - .01 * j, .0065) for i in range(3) for j in range(3)], 0, soot)
        r.ball('head', (.0, s * .11, .03), (.028, .014, .028), brass, metal=1)
    r.ring('chest', (.06, 0, .4), .125, .03, iron, (0, 14, 0), metal=.85)
    for leg in body.legs:
        r.ball(leg.up, O, .07, soot)
        loft(r, leg.up, [(.0, 0, 0, .062, .066), (.05, 0, .006, .085, .09), (.13, 0, .004, .07, .075), (.15, 0, 0, .05, .05)], plate, 3, metal=.8)
        r.cone(leg.low, (0, -.075, 0), (0, .075, 0), .05, .05, brass, metal=1)
        loft(r, leg.low, [(-.005, 0, .03, .045, .03), (.03, 0, .02, .078, .078), (.1, 0, .004, .092, .1), (.16, 0, 0, .098, .108), (.17, 0, 0, .08, .09)], iron, 3, metal=.85)
        r.ring(leg.low, (.145, 0, 0), .1, .01, rust, FRONT, metal=.5)
        r.cone(leg.low, (.02, 0, -.06), (.16, 0, -.085), .016, .013, steel, metal=.9)
        loft(r, leg.foot, [(-.1, 0, .04, .07, .04), (-.04, 0, .055, .092, .054), (.04, 0, .045, .1, .044), (.1, 0, .028, .098, .028), (.135, 0, .02, .07, .018)], iron, 3.4, metal=.8)
        bundle(r, leg.foot, [([(.1, y, .035), (.14, y, .022), (.165, y, .004)], [.024, .02, .004]) for y in (-.06, 0, .06)], steel, 7, 2, metal=.85)
    arms = []
    for s in SIDES:
        arm = Arm(r, f'arm{s}', 'chest', (-.01, s * .3, .33), .175, .17, (-.5, s * .9, -.2))
        arms.append(arm)
        r.ball(arm.up, O, .075, soot)
        # Domed pauldron in three lames, the lowest one torn.
        for i, (a, c) in enumerate(((.17, plate), (.155, iron), (.138, plate))):
            sheet(r, 'chest', lambda u, v: (-.01 + a * (.25 + .75 * math.sin(.5 + u * .9)) * cos(v * .5 + (0 if s > 0 else .5)) * 1.05, s * (.255 + .05 * i) + s * a * math.sin(.35 + u * 1.15) * abs(sin(v * .5)) * .8, .345 - .055 * i + a * .85 * math.cos(.1 + u * 1.35)), c, 7, 16, .018, metal=.85)
        dots(r, 'chest', [(-.01 + .165 * cos(k / 8 * .5), s * (.262 + .13 * sin(k / 8 * .5)), .382, .011) for k in range(1, 8)], 0, brass, metal=1)
        loft(r, arm.up, [(.03, 0, 0, .05, .05), (.1, 0, 0, .056, .056), (.17, 0, 0, .05, .05)], soot, 2.4, metal=.5)
        r.cone(arm.up, (.04, 0, -.055), (.17, 0, -.05), .015, .012, steel, metal=.9)
        r.cone(arm.low, (0, -.06, 0), (0, .06, 0), .046, .046, brass, metal=1)
        loft(r, arm.low, [(.015, 0, 0, .06, .06), (.04, 0, 0, .085, .085), (.13, 0, 0, .105, .105), (.165, 0, 0, .1, .1)], plate, 2.8, metal=.8)
        r.ring(arm.low, (.13, 0, 0), .107, .014, rust, FRONT, metal=.5)
        bundle(r, arm.low, [([(.05, s * .06, .062), (.09, s * .074, .073), (.12, s * .07, .08)], [.002, .009, .003])], fire, 6, 2, glow=1.5)
        h = arm.hand
        r.box(h, (.07, 0, 0), (.13, .19, .185), iron, bevel=.024, metal=.8)
        r.box(h, (.14, 0, 0), (.045, .2, .195), steel, bevel=.014, metal=.75)
        for y in (-.055, .055):
            r.box(h, (.07, y, 0), (.1, .026, .2), soot, bevel=.008, metal=.6)
        dots(r, h, [(.165, y, z, .013) for y in (-.07, .07) for z in (-.07, .07)], 0, brass, metal=1)
    embers = []
    for i in range(6):
        b = r.bone(f'ember{i}', 'chest')
        r.ball(b, O, .014, '#ffa040', glow=2)
        embers.append(b)

    def pose(p, attack):
        flick = 1 + .1 * sin(2 * p) + .05 * sin(5 * p)
        r.pose(fire_b, scale=(1, 1, flick))
        if attack:
            # Both fists go up, the whole boiler tips after them and the ground takes it.
            body.stand((beat(p, (0, -.03, -.05, -.055, .02, .07, .055, .015)), 0, beat(p, (-.03, -.03, -.015, -.01, -.03, -.09, -.08, -.045))), (0, beat(p, (0, -2, -4, -5, 3, 9, 7, 2)), 0),
                       (0, beat(p, (0, -5, -13, -16, 6, 24, 18, 6)), 0), (0, beat(p, (0, 3, 9, 11, -4, -14, -9, -3)), 0), (.1, 0, 0), (-.12, 0, beat(p, (0, 0, 0, 0, 6, 18, 14, 3))))
            for arm, s in zip(arms, SIDES):
                arm.hang(beat(p, (.12, .16, .05, -.02, .28, .27, .25, .17)), -s * beat(p, (0, .02, .09, .11, .11, .1, .08, .03)), beat(p, (-.27, -.06, .2, .24, .12, -.17, -.18, -.24)), (-.3, s, -.1), (0, beat(p, (0, -10, -20, -20, 0, 20, 16, 5)), 0))
        else:
            body.walk(p, .27, .06, .66, .016, .035, 6, 6, 2, 1.5, 28)
            for arm, s in zip(arms, SIDES):
                arm.hang(.07 - .12 * s * cos(p, -.04), s * .045, -.29 + .015 * cos(2 * p), (-.5, s * .9, -.2), (0, 0, 0))
        for i, b in enumerate(embers):
            q = (p + i / 6) % 1
            s = 1 if i % 2 else -1
            r.pose(b, O, (-.2 - .16 * q + .02 * sin(q * 2, i * .3), s * .125 + .03 * sin(q, i * .4), (.72 if s > 0 else .66) + .24 * q), max(.02, (1 - q) * min(1, q * 8)))
    return r, pose


# --- floating --------------------------------------------------------------

def cinder_wisp():
    coal, char, deep, flame, core, white = '#46302a', '#1f1614', '#cf3c0e', '#f57a20', '#ffbd4a', '#ffe9b0'
    r = PatinaRig()
    r.portrait_yaw = -20
    r.shadow(.17)
    b = r.bone('body', loc=(0, 0, .46))
    # What is left of a head: burnt through at the crown, still furious.
    loft(r, b, [(-.12, 0, .03, .05, .055), (-.07, 0, .045, .112, .1), (.01, 0, .045, .125, .115), (.075, 0, .022, .1, .098), (.115, 0, -.015, .066, .062), (.13, 0, -.03, .042, .035)], coal, 2.2, 22)
    for s in SIDES:
        wire(r, b, [(.02, s * .118, .03), (.08, s * .102, -.012), (.118, s * .062, -.024)], .018, .016, coal)
        wire(r, b, [(.045, s * .108, .088), (.105, s * .08, .078), (.134, s * .024, .034)], .02, .019, char)
        r.ball(b, (.102, s * .053, .03), (.03, .038, .032), char)
        bundle(r, b, [([(.118, s * .083, .056), (.13, s * .056, .036), (.137, s * .026, .012)], [(.004, .003), (.021, .015), (.007, .004)], (0, 0, 1))], white, 9, 4, glow=2.4)
        # Cracks with the fire behind them.
        bundle(r, b, [([(-.03, s * .11, .1), (.02, s * .124, .07), (.0, s * .128, .03), (.035, s * .121, .0)], [.003, .012, .009, .002]), ([(-.09, s * .09, .08), (-.06, s * .113, .03), (-.08, s * .1, -.01)], [.003, .011, .002]),
                      ([(.06, s * .04, .128), (.09, s * .03, .1), (.085, s * .052, .078)], [.002, .01, .002])], flame, 6, 3, glow=1.7)
    bundle(r, b, [([(.137, 0, .008), (.143, s * .013, -.016)], [.005, .012]) for s in SIDES], core, 6, glow=1.6)
    bundle(r, b, [([(.128 - .5 * y * y / .05, y, -.052), (.132 - .5 * y * y / .05, y * .96, -.078)], [.0105, .006]) for y in (-.05, -.03, -.01, .01, .03, .05)], '#8d6a4a', 6)
    r.bone('jaw', b, (.0, 0, -.045))
    loft(r, 'jaw', [(-.03, 0, .01, .098, .03), (.03, 0, -.03, .09, .026), (.085, 0, -.045, .066, .024), (.118, 0, -.04, .034, .018)], coal, 2.3, 18)
    bundle(r, 'jaw', [([(.112 - .5 * y * y / .05, y, -.026), (.116 - .5 * y * y / .05, y, .0)], [.0105, .005]) for y in (-.045, -.022, 0, .022, .045)], '#8d6a4a', 6)
    r.ball(b, (.035, 0, -.052), (.075, .066, .032), core, glow=1.5)
    # The fire: slow dark tongues outside, quick bright ones close to the bone.
    tongues = []
    rnd = random.Random(5)
    for ring, (count, rad, h, w, c, g) in enumerate(((7, .115, .35, .056, deep, 1.0), (6, .085, .3, .045, flame, 1.25), (4, .045, .24, .034, core, 1.5))):
        for i in range(count):
            a = i / count + ring * .07
            if ring == 0 and i == 0:
                continue
            q = rnd.uniform(.78, 1.2) * (1.25 if cos(a) < -.4 else 1)
            n = r.bone(f'f{ring}{i}', b, (rad * cos(a) * .95 - .03, rad * sin(a) * 1.05, .055 + .02 * ring - .05 * abs(sin(a))))
            k = rnd.choice((-1, 1))
            bundle(r, n, [([(0, 0, -.06), (.008 * cos(a), .012 * sin(a), h * .15 * q), (-.02 - .025 * k, .018 * k, h * .45 * q), (-.05 + .02 * k, -.018 * k, h * .75 * q), (-.09 - .02 * k, .014 * k, h * q)], [(w * .5, w * .4), (w, w * .72), (w * .78, w * .5), (w * .36, w * .24), .0008], (sin(a) + .01, -cos(a), 0))], c, 9, 4, glow=g)
            tongues.append((n, i * .37 + ring * .21, 1 + ring))
    # A few vertebrae still follow the head.
    spine = []
    for i in range(4):
        n = r.bone(f'v{i}', spine[-1] if spine else b, (-.035, 0, -.055) if not i else (-.012, 0, -.056))
        k = 1 - .17 * i
        r.ball(n, O, (.03 * k, .036 * k, .019 * k), coal)
        r.ball(n, (0, 0, -.028), (.02 * k, .022 * k, .016 * k), core if i < 2 else flame, glow=1.5)
        bundle(r, n, [([(-.02 * k, 0, 0), (-.062 * k, 0, -.012)], [.013 * k, .002])] + [([(0, s * .025 * k, 0), (-.012, s * .062 * k, -.004)], [.01 * k, .002]) for s in SIDES], coal, 6)
        spine.append(n)
    sparks = []
    for i in range(7):
        n = r.bone(f'e{i}')
        r.box(n, O, (.024, .024, .024), '#ffb04a', bevel=0, glow=1.8)
        sparks.append(n)

    def pose(p, attack):
        k = beat(p, (0, -.35, -.85, -1, .5, 1, .55, .1)) if attack else 0
        r.pose(b, (5 * sin(p), 4 - 10 * k * (k < 0) + 13 * max(0, k), 5 * sin(p, .2)), (.1 * k, .012 * sin(p, .1), .035 * sin(p) - .02 * abs(k)))
        r.pose('jaw', (0, beat(p, (6, 16, 32, 40, 46, 4, 8, 6)) if attack else 9 + 7 * sin(2 * p), 0))
        for n, o, fast in tongues:
            r.pose(n, (9 * sin(fast * p, o), -16 - 10 * sin(p, o * .5) - 24 * k, 8 * sin(p, o)), scale=(1, 1, .92 + .2 * sin(2 * p, o * 1.7) + .1 * sin(3 * p, o) + .22 * abs(k)))
        for i, n in enumerate(spine):
            r.pose(n, (7 * sin(p, -.12 * i), 9 + 9 * sin(p, -.14 * i) + 12 * k, 0))
        for i, n in enumerate(sparks):
            q = (p + i / 7) % 1
            a = i * .382
            r.pose(n, (90 * q, 180 * q, 0), ((.17 + .04 * q) * cos(a, q * .25) - .14 * q, .17 * sin(a, q * .25), .36 + .62 * q), max(.02, min(1, q * 9) * (1 - q) ** .7))
    return r, pose


def hollow_choir():
    robe, under, void, stole, gold, wax, crack, teal, bone, ink = '#b9ad95', '#6e6555', '#100f12', '#57406f', '#b98d42', '#d6cbb1', '#2a2422', '#8ff0e0', '#cdbf9e', '#231f22'
    r = PatinaRig()
    r.portrait_yaw = -26
    r.shadow(.22)
    b = r.bone('body', loc=(0, 0, .56))
    skirt = r.bone('skirt', b, (0, 0, -.1))
    shroud(r, skirt, [(0, .12, .092, .078), (0, .0, .118, .102), (-.005, -.14, .152, .14), (-.02, -.29, .185, .185), (-.045, -.41, .205, .215)], robe, 9, .1, .15, seed=3)
    shroud(r, skirt, [(0, .08, .08, .07), (0, -.12, .12, .11), (-.03, -.33, .15, .155), (-.075, -.455, .13, .14)], under, 7, .14, .16, 56, 8)
    loft(r, b, [(0, 0, -.06, .112, .096), (0, 0, .03, .102, .088), (-.004, 0, .1, .122, .09), (-.004, 0, .15, .095, .072), (.012, 0, .185, .05, .05)], robe, 2.2, 28, bulge=lambda u, a: 1 + .03 * sin(a * 8, .1) * (1 - u))
    # Shoulder cape, stole with worn gold crosses, a cord with three knots.
    sheet(r, b, lambda u, v: (-.004 + (.055 + .075 * u) * cos(v) * 1.02, (.06 + .115 * u) * sin(v), .19 - .115 * u ** 1.4 - .016 * abs(sin(v * 4.5)) * u ** 3), robe, 7, 54, .013)
    for s in SIDES:
        n = r.bone(f'stole{s}', b, (.105, s * .05, .13), (0, -9, 0))
        sheet(r, n, lambda u, v: (.03 * math.sin(u * 1.3) + .004 * cos(v), (v - .5) * (.05 + .024 * u), -.36 * u - .02 * abs(v - .5) * u), stole, 10, 5, .012)
        bundle(r, n, [([(.024, 0, -.255), (.028, 0, -.325)], [.006, .006]), ([(.025, -.02, -.28), (.025, .02, -.28)], [.006, .006])], gold, 6, metal=.8)
        fur(r, n, [((.03, (i - 2) * .015, -.355), (.1, 0, -1)) for i in range(5)], gold, .04, .006, 3)
    r.ring(b, (0, 0, -.045), .107, .0095, gold, metal=.5)
    cord = r.bone('cord', b, (.1, -.03, -.05))
    wire(r, cord, [O, (.02, -.01, -.1), (.02, 0, -.2)], .008, .008, gold)
    dots(r, cord, [(.02, -.008, -.08, .014), (.022, -.005, -.13, .014), (.02, 0, -.19, .015)], 0, gold)
    # Cowl, and in it a wax face that was poured, not born: all mouth.
    h = r.bone('head', b, (.022, 0, .255))
    hood(r, h, [(-.2, .045, .004, .004), (-.16, .05, .04, .045), (-.09, .035, .092, .1), (-.01, .015, .112, .128), (.06, .005, .105, .13), (.105, -.005, .088, .116)], robe, .035, dent=.04)
    hood(r, h, [(-.05, .01, .098, .115), (.05, .004, .096, .118), (.095, -.005, .08, .106)], ink, .032, .01)
    r.ball(h, (-.01, 0, -.0), (.075, .088, .105), void)
    loft(r, h, [(.03, 0, .01, .06, .085), (.065, 0, .006, .056, .084), (.088, 0, -.002, .04, .068), (.097, 0, -.008, .018, .045)], wax, 2.2, 22)
    for s in SIDES:
        r.ball(h, (.082, s * .029, .034), (.02, .019, .02), void)
        r.ball(h, (.099, s * .0305, .034), (.006, .01, .011), teal, glow=2.3)
        wire(r, h, [(.075, s * .052, .058), (.093, s * .034, .066), (.1, s * .01, .052)], .007, .008, wax)
        bundle(r, h, [([(.099, s * .031, .02), (.1, s * .034, -.015), (.089, s * .036, -.055)], [.0045, .0055, .002])], teal, 5, 3, glow=1.1)
    bundle(r, h, [([(.103, 0, .04), (.115, 0, .012), (.104, 0, .004)], [.007, .01, .008])], wax, 8, 3)
    wire(r, h, [(.085, .02, .085), (.095, .012, .065), (.096, .022, .052)], .004, .002, crack)
    m = r.bone('mouth', h, (.0905, 0, -.035))
    r.ball(m, O, (.016, .024, .032), void)
    r.ball(m, (.01, 0, 0), (.009, .015, .022), teal, glow=1.5)
    halo = r.bone('halo', h, (-.06, 0, .2), (0, -20, 0))
    arc = [(.125 * cos(a / 40), .125 * sin(a / 40), .004 * sin(a / 8)) for a in range(-15, 20)]
    bundle(r, halo, [(arc, [.0125] * len(arc))], '#e6b85c', 9, glow=1.15)
    bundle(r, halo, [([(.13 * cos(a / 12), .13 * sin(a / 12), 0), (.175 * cos(a / 12), .175 * sin(a / 12), .008)], [.0095, .001]) for a in (-4, -3, -2, -1, 0, 1, 2, 3, 4, 5)], '#e6b85c', 6, glow=1.15)
    # Hymnal: the pages are blank, the notes come from the mouth.
    book = r.bone('book', b)
    for s in SIDES:
        sheet(r, book, lambda u, v: ((u - .5) * .15, s * .1 * v, .03 * math.sin(v * 2.2) - .004), '#3c2a22', 4, 7, .014)
        sheet(r, book, lambda u, v: ((u - .5) * .132, s * .09 * v + s * .002, .034 * math.sin(v * 2.4) + .012), '#d9cfae', 4, 7, .012)
        bundle(r, book, [([(-.045 + .024 * i, s * .02, .035), (-.045 + .024 * i, s * .075, .043)], [(.003, .003)] * 2) for i in range(5)], stole, 5)
    arms = []
    for s in SIDES:
        arm = Arm(r, f'arm{s}', b, (0, s * .098, .12), .16, .15, (-.5, s * .8, -.6))
        loft(r, arm.up, [(-.03, 0, 0, .04, .045), (.03, 0, 0, .048, .055), (.16, 0, -.01, .05, .06)], robe, 2.1, 16)
        loft(r, arm.low, [(-.02, 0, -.004, .044, .048), (.05, 0, -.018, .05, .066), (.105, 0, -.034, .056, .088), (.128, 0, -.045, .06, .104), (.115, 0, -.04, .046, .084), (.05, 0, -.012, .03, .04)], robe, 2.1, 20, bulge=lambda u, a: 1 + .05 * sin(a * 5) * u)
        wire(r, arm.low, [(.08, 0, 0), (.155, 0, 0)], .014, .012, bone)
        claw(r, arm.hand, bone, .92, None, .55, s, .6)
        arms.append(arm)

    def pose(p, attack):
        # The body floats, everything that hangs from it comes a moment later.
        if attack:
            k = beat(p, (0, -.4, -.9, -1, .4, 1, .7, .2))
            cry = beat(p, (.7, .5, .4, .5, 1.7, 2.1, 1.7, 1.0))
            r.pose(b, (0, 4 + 10 * k, 0), (.05 * k, 0, .03 * -min(0, k) + .02))
            r.pose(h, (0, -4 + 13 * k, 0))
            for arm, s in zip(arms, SIDES):
                spread = max(0, k)
                arm.hang(beat(p, (.2, .16, .08, .05, .2, .22, .2, .2)), s * beat(p, (-.03, .0, .06, .08, .14, .15, .1, .0)), beat(p, (-.1, -.04, .06, .09, .08, .06, .0, -.07)), wrist=(-s * 60 * (1 - spread), beat(p, (0, -10, -25, -30, -20, -25, -15, -4)), 0))
            r.pose(book, (0, 18, 0), (beat(p, (.215, .19, .16, .15, .15, .16, .18, .205)), 0, beat(p, (.02, .0, -.03, -.05, -.06, -.06, -.04, 0))), beat(p, (1, .95, .85, .8, .8, .8, .88, .97)))
        else:
            k = .15 * sin(p)
            cry = .85 + .55 * sin(2 * p) + .25 * sin(p, .1)
            r.pose(b, (4 * sin(p), 5 + 2 * sin(2 * p), 3 * sin(p, .1)), (0, .015 * sin(p, .1), .024 * sin(2 * p) + .012))
            r.pose(h, (6 * sin(p, -.1), -7 - 6 * sin(2 * p, -.04), 0))
            for arm, s in zip(arms, SIDES):
                arm.hang(.185, -s * .03, -.105 + .01 * sin(2 * p, -.1), wrist=(-s * 60, 0, 0))
            r.pose(book, (4 * sin(p, -.1), 18 + 3 * sin(2 * p, -.1), 0), (.215, 0, .02 + .01 * sin(2 * p, -.1)))
        r.pose(m, scale=(1, .75 + .22 * cry, max(.25, cry)))
        r.pose(halo, (5 * sin(p, -.2), 6 * sin(p, .1) - 8 * k, 14 * sin(p, -.1)), (0, 0, .012 * sin(2 * p, -.15)))
        r.pose(skirt, (-5 * sin(p, -.12), 5 + 4 * sin(2 * p, -.15) - 9 * k, 0))
        r.pose(cord, (6 * sin(p, -.15), 8 * sin(2 * p, -.2) - 10 * k - 5, 0))
        for s in SIDES:
            r.pose(f'stole{s}', (5 * sin(p, -.1 - .04 * s), 5 * sin(2 * p, -.2) - 8 * k, 0))
    return r, pose


FLY = 0.62  # height of flying bodies over their shadow


def ticking_gull():
    white, grey, slate, black, brass, iron, beak, red, glass = '#cfc9b8', '#8d8c86', '#59636c', '#1f2226', '#b98a3c', '#434b52', '#c48a35', '#8a2a20', '#ffcf70'
    r = PatinaRig()
    r.portrait_yaw = -12
    r.shadow(.24, .15)
    b = r.bone('body', loc=(0, 0, FLY))
    loft(r, b, [(-.27, 0, .02, .02, .016), (-.2, 0, .012, .066, .056), (-.08, 0, .0, .115, .108), (.06, 0, -.004, .128, .126), (.16, 0, .02, .098, .1), (.22, 0, .05, .06, .066)], white, 2.1, 22)
    fur(r, b, [((.02 - .055 * i, .118 * cos(a / 14) * (1 - .14 * i), .115 * sin(a / 14) * (1 - .14 * i)), (-1, .3 * cos(a / 14), .3 * sin(a / 14))) for i in range(4) for a in range(14)], white, .08, .024, 4, .35)
    fur(r, b, [((.05 - .06 * i, y, .112 - .012 * i - 2.4 * y * y), (-1, y * 2, -.02), 1.1) for i in range(5) for y in (-.075, -.038, 0, .038, .075)], slate, .1, .028, 6, .35)
    # Both flanks are open: a movement ticks where the breast muscle was cut away.
    dials = []
    for s in SIDES:
        w = r.bone(f'works{s}', b, (.075, s * .112, -.02), (-s * 76, 0, s * 8))
        r.cone(w, (0, 0, -.02), (0, 0, .008), .083, .083, SOOT)
        r.ring(w, (0, 0, .01), .08, .015, brass, n=26, metal=1)
        dots(r, w, [(.08 * cos(a / 6), .08 * sin(a / 6), .025, .01) for a in range(6)], 0, iron, metal=1)
        g = r.bone(f'wheel{s}', w, (.012, 0, .016))
        r.gear(g, O, .054, brass, 9, .016, metal=1)
        for i in range(3):
            r.cone(g, (0, 0, .01), (.046 * cos(i / 3), .046 * sin(i / 3), .01), .009, .008, iron, metal=1)
        r.ball(g, (0, 0, .013), .013, red)
        h = r.bone(f'pinion{s}', w, (-.043, .033, .02))
        r.gear(h, O, .026, iron, 6, .016, metal=1)
        dials.append((g, h, s))
        # Talons folded back under the tail, still sprung.
        wire(r, b, [(-.06, s * .045, -.095), (-.13, s * .05, -.12), (-.19, s * .045, -.095)], .014, .009, beak)
        bundle(r, b, [([(-.185, s * .045, -.095), (-.225, s * (.045 + .022 * k), -.105), (-.25, s * (.045 + .03 * k), -.13)], [.009, .008, .001]) for k in (-1, 0, 1)], black, 6, 2)
    tail = r.bone('tail', b, (-.23, 0, .018))
    bundle(r, tail, [([(.03, .008 * i, .004 * abs(i)), (-.09, .03 * i, -.004 * abs(i)), (-.19 + .012 * abs(i), .05 * i, -.012 * abs(i))], [(.012, .005), (.026, .005), (.014, .003)], (0, 1, 0)) for i in range(-3, 4)], grey, 7, 3)
    r.gear(tail, (.015, 0, .028), .042, brass, 8, .014, metal=1)
    # Gaunt head, hooked bill, one wet eye and one watchmaker's lens.
    h = r.bone('head', b, (.215, 0, .075))
    loft(r, h, [(-.07, 0, -.02, .062, .066), (-.02, 0, .008, .074, .07), (.04, 0, .012, .066, .06), (.085, 0, -.002, .042, .038)], white, 2.1, 18)
    loft(r, h, [(.07, 0, -.002, .034, .03), (.13, 0, .002, .024, .024), (.18, 0, -.002, .018, .02), (.21, 0, -.02, .01, .016), (.217, 0, -.05, .002, .004)], beak, 2.1, 12)
    r.ball(h, (.186, 0, -.022), (.014, .017, .009), red)
    r.bone('bill', h, (.065, 0, -.02))
    loft(r, 'bill', [(0, 0, 0, .028, .012), (.06, 0, -.004, .019, .011), (.115, 0, -.004, .006, .005)], beak, 2.1, 10)
    fur(r, h, [((-.05, .06 * cos(a / 10), .06 * sin(a / 10)), (-1, .4 * cos(a / 10), .4 * sin(a / 10))) for a in range(10)], grey, .06, .018, 3)
    r.ball(h, (.05, .058, .018), (.022, .015, .02), black)
    r.ball(h, (.058, .068, .022), .009, glass, glow=2)
    r.cone(h, (.045, -.045, .018), (.053, -.084, .02), .034, .03, brass, metal=1)
    r.cone(h, (.053, -.08, .02), (.054, -.088, .02), .023, .023, glass, glow=1.7)
    wire(r, h, [(.04, -.07, .046), (-.02, -.06, .075), (-.07, .0, .062)], .007, .007, iron, metal=1)
    # The key that nobody dares to touch, turning in the spine.
    k = r.bone('key', b, (-.045, 0, .1), (0, -12, 0))
    r.lathe(k, [(.034, 0), (.038, .012), (.022, .024), (.015, .034), (.015, .12)], brass, metal=1)
    for s in SIDES:
        r.ring(k, (0, s * .062, .155), .046, .0155, brass, FRONT, metal=1)
    r.ball(k, (0, 0, .15), .024, iron, metal=1)
    wings = []
    for s in SIDES:
        w = r.bone(f'w{s}', b, (.055, s * .085, .06))
        v = r.bone(f'v{s}', w, (.02, s * .235, 0))
        # Coverts over secondaries on the arm, long black-tipped primaries on the hand.
        bundle(r, w, [([(.045, s * y, 0), (-.05, s * (y + .006), -.006), (-.145 + .1 * abs(y - .1), s * (y + .012), -.012)], [(.017, .005), (.024, .005), (.012, .003)], (0, 1, 0)) for y in (.02, .058, .096, .134, .172, .21, .245)], grey, 7, 3)
        bundle(r, w, [([(.065, s * y, .012), (.015, s * (y + .004), .012), (-.045, s * (y + .008), .002)], [(.018, .007), (.026, .008), (.012, .004)], (0, 1, 0)) for y in (.0, .035, .07, .105, .14, .175, .21, .24)], white, 7, 3)
        fan = [(-.02 + .008 * i, .0 + .012 * i, 200 - 13.5 * i, .17 + .0225 * i) for i in range(9)]
        prim = []
        for x, y, a, l in fan:
            q = math.radians(a)
            d = Vector((math.cos(q), -s * math.sin(q) if s < 0 else math.sin(q) * -1 * -1, 0))
            d = Vector((math.cos(q), s * abs(math.sin(q)) if a < 180 else -s * .1, 0)).normalized()
            prim.append((Vector((x, s * y, 0)), d, l, Vector((-d.y, d.x, 0))))
        bundle(r, v, [([c, c + d * l * .55, c + d * l * .8], [(.014, .005), (.021, .005), (.019, .004)], e) for c, d, l, e in prim], slate, 7, 3)
        bundle(r, v, [([c + d * l * .72, c + d * l * .9, c + d * l * 1.08 - Vector((.012, 0, 0))], [(.0205, .0052), (.018, .005), (.003, .002)], e) for c, d, l, e in prim], black, 7, 3)
        bundle(r, v, [([c + Vector((.012, 0, .01)), c + d * l * .26 + Vector((0, 0, .009)), c + d * l * .42 + Vector((0, 0, .004))], [(.014, .006), (.022, .007), (.01, .004)], e) for c, d, l, e in prim], white, 7, 3)
        # Brass bones along the leading edge.
        wire(r, w, [(.06, 0, .014), (.085, s * .1, .018), (.03, s * .235, .014)], .017, .014, brass, metal=1)
        wire(r, v, [(.01, 0, .014), (.04, s * .08, .014), (.045, s * .19, .008)], .013, .005, brass, metal=1)
        wire(r, w, [(.02, s * .01, .024), (.035, s * .11, .028), (.01, s * .22, .022)], .007, .007, iron, metal=1)
        c = r.bone(f'cog{s}', v, (.012, 0, .02))
        r.gear(c, O, .05, brass, 8, .02, metal=1)
        r.ball(c, (0, 0, .012), .018, iron, metal=1)
        wings.append((w, v, c, s))

    def pose(p, attack):
        beat_ = sin(p) + .16 * sin(2 * p, .1)
        r.pose(b, (2 * sin(p, .25), -7 + 5 * cos(p), 0), (0, 0, -.045 * sin(p, -.03)))
        r.pose(h, (0, 6 - 6 * cos(p, -.04), 5 * (1 if sin(4 * p) > 0 else -1) * abs(sin(4 * p)) ** .3))
        r.pose('bill', (0, 5 + 5 * sin(2 * p), 0))
        r.pose(k, (0, 0, 180 * p))
        r.pose(tail, (0, 7 * sin(p, .15), 4 * sin(p)))
        for w, v, c, s in wings:
            r.pose(w, (s * (9 + 33 * beat_), 0, -s * 7 * cos(p)))
            r.pose(v, (s * (-9 + 31 * sin(p, -.17)), 0, -s * (4 + 11 * max(0, cos(p)))))
            r.pose(c, (0, 0, s * 45 * p))
        for g, h2, s in dials:
            tick = math.floor(p * 4 + 1e-6) / 4 + min(1, (p * 4 + 1e-6) % 1 * 3) / 4
            r.pose(g, (0, 0, 120 * tick))
            r.pose(h2, (0, 0, -180 * tick))
    return r, pose


def gasmoth_shepherd():
    wing, deep, edge, ruff, coat, dark, amber, wood, iron, gas = '#6f5890', '#453a5c', '#b8a98c', '#cdbf9f', '#6a533f', '#2a211e', '#ffc55e', '#5d4634', '#3f464c', '#a9c65f'
    r = PatinaRig()
    r.portrait_yaw = -10
    r.shadow(.26, .2)
    b = r.bone('body', loc=(0, 0, FLY + .1), rot=(0, -30, 0))
    loft(r, b, [(-.05, 0, 0, .075, .07), (.02, 0, .01, .108, .1), (.1, 0, .008, .1, .095), (.16, 0, .005, .06, .06)], coat, 2.1, 18)
    fur(r, b, [((.0 + .05 * i, .1 * cos(a / 14), .095 * sin(a / 14) + .01), (-.55, cos(a / 14), sin(a / 14)), 1) for i in range(3) for a in range(14)], coat, .06, .02, 2)
    fur(r, b, [((.13 + .022 * i, .085 * cos(a / 16), .08 * sin(a / 16) + .008), (.15 - .3 * i, cos(a / 16), sin(a / 16)), 1.2 - .15 * i) for i in range(3) for a in range(16)], ruff, .085, .021, 5)
    tails = []
    for i in range(4):
        n = r.bone(f'ab{i}', tails[-1] if tails else b, (-.04, 0, -.005) if not i else (-.07, 0, 0))
        k = 1 - .19 * i
        loft(r, n, [(.02, 0, 0, .06 * k, .058 * k), (-.03, 0, 0, .088 * k, .084 * k), (-.075, 0, 0, .07 * k, .066 * k)] + ([(-.13, 0, .0, .006, .006)] if i == 3 else []), coat if i % 2 else dark, 2.1, 16)
        fur(r, n, [((-.03, .082 * k * cos(a / 13), .08 * k * sin(a / 13)), (-1, .55 * cos(a / 13), .55 * sin(a / 13))) for a in range(13)], ruff if i % 2 else coat, .055, .017, i)
        tails.append(n)
    h = r.bone('head', b, (.2, 0, .02), (0, 22, 0))
    loft(r, h, [(-.05, 0, 0, .05, .05), (.0, 0, .01, .068, .066), (.045, 0, -.004, .05, .052), (.07, 0, -.02, .022, .03)], coat, 2.1, 16)
    fur(r, h, [((.0, .05 * cos(a / 12), .055 * sin(a / 12)), (.3, cos(a / 12), sin(a / 12)), .8) for a in range(12)], dark, .05, .014, 8)
    combs = []
    for s in SIDES:
        r.ball(h, (.032, s * .05, .012), (.036, .03, .038), dark)
        r.ball(h, (.041, s * .056, .013), (.03, .025, .031), amber, glow=1.35)
        dots(r, h, [(.064 - .004 * abs(i), s * (.066 + .006 * i), .013 + .012 * j, .005) for i in (-1, 0, 1) for j in (-1, 0, 1)], 0, dark)
        a = r.bone(f'comb{s}', h, (.03, s * .026, .055))
        spine = curve([O, (.04, s * .035, .07), (.095, s * .085, .1), (.16, s * .14, .085)], 5)
        bundle(r, a, [(spine, [.0085 - .004 * i / 15 for i in range(16)])], ruff, 7)
        bundle(r, a, [([Vector(spine[i]), Vector(spine[i]) + Vector((.042 * (1 - i / 22), t * .036 * (1 - i / 20), -.018))], [.0058, .001]) for i in range(2, 16) for t in (-1, 1)], ruff, 5)
        combs.append((a, s))
    wire(r, h, [(.068, 0, -.03), (.09, 0, -.06), (.07, 0, -.085), (.05, 0, -.065)], .009, .004, dark)
    wings = []
    for s in SIDES:
        f = r.bone(f'w{s}', b, (.075, s * .06, .055))
        g = r.bone(f'v{s}', b, (-.02, s * .055, .04))

        def fore(u, v, up=0):
            # u outward, v from the leading edge back; the rim is eaten into scallops.
            lead = .055 + .24 * u - .12 * u * u
            back = -.1 - .1 * math.sin(u * 2.6) + .16 * u ** 3
            y = .5 * u + .035 * math.sin(v * math.pi) * u - (.028 * abs(math.sin(v * 9.4)) if u > .9 else 0)
            return (lead + (back - lead) * v - .02 * abs(math.sin(u * 14)) * max(0, v - .85) * 6, s * y, .02 * math.sin(v * math.pi) - .03 * u * u + up)

        def hind(u, v, up=0):
            lead = .06 - .1 * u
            back = -.12 - .22 * math.sin(u * 2.5) + .04 * u
            y = .35 * u + .03 * math.sin(v * math.pi) * u - (.03 * abs(math.sin(v * 8)) if u > .88 else 0)
            return (lead + (back - lead) * v - .03 * abs(math.sin(u * 11)) * max(0, v - .85) * 6, s * y, .012 * math.sin(v * math.pi) + up)
        sheet(r, f, fore, wing, 20, 14, .012)
        sheet(r, g, hind, deep, 16, 14, .011)
        # Dusty bands and veins, and an eye on each wing that looks at whoever looks up.
        bundle(r, f, [([fore(.0 + .02 * k, v0, .009), fore(.33, v0 + (v1 - v0) * .4, .01), fore(.66, v0 + (v1 - v0) * .75, .01), fore(.93, v1, .009)], [.0105, .0085, .007, .003]) for k, (v0, v1) in enumerate(((.05, .02), (.3, .28), (.5, .5), (.65, .72), (.8, .92)))], edge, 6, 4)
        bundle(r, f, [([fore(.84, v, .008) for v in (.03, .2, .4, .6, .8, .95)], [(.003, .003), (.016, .004), (.012, .004), (.017, .004), (.012, .004), (.003, .003)], (0, 1, 0))], dark, 7, 3)
        bundle(r, g, [([hind(.04, v0, .008), hind(.5, v0 + (v1 - v0) * .6, .009), hind(.9, v1, .008)], [.009, .007, .003]) for v0, v1 in ((.1, .06), (.45, .35), (.65, .65), (.85, .92))], wing, 6, 4)
        for fn, bone_, u, v, w in ((fore, f, .6, .36, .068), (hind, g, .56, .5, .047)):
            c = Vector(fn(u, v, 0))
            for k, (q, col) in enumerate(((1, dark), (.8, edge), (.58, dark), (.34, amber))):
                r.ball(bone_, c + Vector((0, 0, .004 + .004 * k)), (w * q, w * q, .009), col, **({'glow': 1.2} if k == 3 else {}))
                r.ball(bone_, c - Vector((0, 0, .004 + .004 * k)), (w * q, w * q, .009), col, **({'glow': 1.2} if k == 3 else {}))
        wire(r, f, [fore(0, .0, .004), fore(.3, 0, .004), fore(.65, 0, .004), fore(.97, .02, .002)], .016, .006, coat)
        wings.append((f, g, s))
    # Crook across the chest, the lantern swinging from it ahead of the herd.
    staff = r.bone('staff', b, (.06, 0, -.115), (0, 30, 0))
    wire(r, staff, [(-.3, -.05, -.13), (-.05, -.03, -.03), (.2, 0, .045), (.33, .01, .1), (.39, .01, .06), (.36, .01, .01), (.32, .01, .02)], .0145, .012, wood, 6)
    for x, y, z in ((.02, -.022, -.005), (.12, -.01, .022)):
        r.ring(staff, (x, y, z), .017, .007, ruff, (0, 72, 0))
    for s in SIDES:
        bundle(r, b, [([(.08, s * .06, -.06), (.1, s * .085, -.12), (.09 + .03 * s, s * .02, -.125)], [.014, .011, .006]), ([(.02, s * .065, -.06), (-.01, s * .095, -.12), (-.05, s * .07, -.16)], [.013, .009, .002])], dark, 7, 3)
    lamp = r.bone('lamp', staff, (.352, .01, .006))
    r.ring(lamp, (0, 0, -.012), .017, .005, iron, SIDE, metal=.8)
    r.lathe(lamp, [(.066, -.095), (.072, -.085), (.045, -.055), (.02, -.04), (.012, -.026)], iron, metal=.8)
    r.lathe(lamp, [(.03, -.21), (.052, -.2), (.055, -.15), (.045, -.098)], amber, glow=1.5)
    r.lathe(lamp, [(.045, -.245), (.066, -.235), (.066, -.215), (.04, -.205)], iron, metal=.8)
    bundle(r, lamp, [([(.058 * cos(a / 6), .058 * sin(a / 6), -.225), (.068 * cos(a / 6), .068 * sin(a / 6), -.155), (.055 * cos(a / 6), .055 * sin(a / 6), -.085)], [.0068] * 3) for a in range(6)], iron, 6, 2, metal=.8)
    puffs = []
    for i in range(6):
        n = r.bone(f'gas{i}')
        r.ball(n, O, (.062, .055, .042), gas, alpha=.26, glow=.9)
        puffs.append(n)

    def pose(p, attack):
        r.pose(b, (2.5 * sin(p, .25), 5 * cos(p, .02), 0), (.01 * cos(p), 0, -.05 * sin(p, -.04)))
        r.pose(h, (0, -5 * cos(p, -.05), 7 * sin(p, .1)))
        for i, n in enumerate(tails):
            r.pose(n, (0, -3 + 6 * sin(p, -.1 * i), 4 * sin(p, -.1 * i)))
        for a, s in combs:
            r.pose(a, (s * 5 * sin(p, -.1), 9 * sin(p, -.12), s * 7 * sin(p, .2)))
        r.pose(staff, (3 * sin(p), 3 * sin(p, .1) - 5 * cos(p, .02), 3 * sin(p)))
        r.pose(lamp, (11 * sin(p, -.1), 13 * sin(p, .15), 0))
        for f, g, s in wings:
            r.pose(f, (s * (15 + 43 * sin(p) + 5 * sin(2 * p, .1)), 9 * cos(p), -s * 6 * cos(p)))
            r.pose(g, (s * (9 + 36 * sin(p, -.11)), 6 * cos(p, -.1), 0))
        for i, n in enumerate(puffs):
            q = (p + i / 6) % 1
            r.pose(n, O, (.3 - .5 * q + .02 * sin(i * .3), .05 * sin(q, i * .37), .52 - .1 * q + .05 * sin(q * .5)), max(.02, .3 + 1.2 * q) * min(1, 7 * (1 - q)) * min(1, 12 * q + .01))
    return r, pose


# --- crawling --------------------------------------------------------------

def sporecap_mite():
    cap, blot, gill, chitin, dark, face, bone, spore = '#85351f', '#d8c9a4', '#c9b48c', '#5c4a3c', '#241c18', '#cfc4a8', '#e2d8bd', '#c9dc8e'
    r = PatinaRig()
    r.portrait_yaw = -18
    r.shadow(.27)
    b = r.bone('body', loc=(0, 0, .2))
    loft(r, b, [(-.17, 0, .01, .05, .045), (-.1, 0, .01, .13, .1), (.0, 0, .01, .145, .112), (.08, 0, .01, .1, .085), (.13, 0, .01, .07, .06)], chitin, 2.1, 20, bulge=lambda u, a: 1 + .035 * sin(u * 5))
    # A face like a bird's skull, cracked, with too many small teeth.
    h = r.bone('face', b, (.135, 0, .005))
    loft(r, h, [(-.05, 0, .01, .06, .06), (.0, 0, .025, .108, .09), (.05, 0, .015, .1, .082), (.1, 0, -.02, .062, .055), (.13, 0, -.045, .03, .03)], face, 2.1, 20)
    for s in SIDES:
        r.ball(h, (.07, s * .056, .024), (.036, .04, .04), dark, (0, 0, s * 14))
        r.ball(h, (.101, s * .064, .026), .0115, '#f2b84a', glow=2.2)
        wire(r, h, [(.03, s * .1, .06), (.085, s * .08, .073), (.118, s * .028, .045)], .013, .012, face)
        j = r.bone(f'fang{s}', h, (.085, s * .04, -.045))
        bundle(r, j, [([(-.02, 0, .012), (.03, s * .022, -.012), (.075, s * .012, -.04), (.098, -s * .018, -.06)], [.018, .018, .013, .001])], dark, 8, 4)
        bundle(r, j, [([(.045 + .016 * i, s * .008 - s * .006 * i, -.026 - .012 * i), (.05 + .016 * i, -s * .012, -.034 - .013 * i)], [.006, .001]) for i in range(3)], bone, 5)
    r.ball(h, (.118, 0, -.008), (.012, .012, .017), dark)
    bundle(r, h, [([(.03, .05, .1), (.055, .03, .075), (.045, .008, .1), (.07, -.01, .07)], [.001, .005, .005, .001])], dark, 5, 3)
    fur(r, h, [((-.02, .1 * cos(a / 12), .015 + .085 * sin(a / 12)), (-.35, cos(a / 12), sin(a / 12)), 1) for a in range(12)], '#8a7a62', .05, .012, 3)
    # The toadstool has grown over it: warped cap, veil hanging from the rim, gills beneath.
    top = r.bone('cap', b, (-.05, 0, .075), (0, -16, 0))
    warp = lambda a: 1 + .07 * sin(a * 2, .1) + .05 * sin(a * 5, .3) - .13 * max(0, cos(a, -.62)) ** 14

    def crown(u, a, off=0):
        w = 1.0 if u < .6 else warp(a) * (u - .6) / .4 + (1 - (u - .6) / .4)
        q = .255 * math.sin(u * 1.62) * w
        return Vector((q * cos(a), q * sin(a), .2 * math.cos(u * 1.8) + .075 * max(0, 1 - u * 2.1) ** 1.5 + .016 * sin(a * 3) * u ** 2 + .01 * sin(a * 7, .2) * u ** 3 - .015 + off))
    sheet(r, top, lambda u, v: crown(max(.001, u), v), cap, 14, 48, .02)
    bundle(r, top, [([crown(1, a / 32) + Vector((0, 0, -.004)), Vector((.12 * cos(a / 32), .12 * sin(a / 32), .02)), Vector((.05 * cos(a / 32), .05 * sin(a / 32), .0))], [(.004, .004), (.005, .034), (.005, .02)], (-sin(a / 32), cos(a / 32), 0)) for a in range(32)], gill, 6, 3)
    rnd = random.Random(11)
    spots = [(.12, .1, .046), (.42, .02, .05), (.5, .2, .042), (.45, .37, .05), (.52, .55, .044), (.4, .72, .05), (.54, .87, .04), (.78, .1, .035), (.8, .28, .042), (.76, .46, .034), (.82, .63, .04), (.77, .8, .036), (.8, .95, .034)]
    warts = []
    for u, a, w in spots:
        for _ in range(3):
            g, h2, q = u + rnd.uniform(-.09, .09), a + rnd.uniform(-.05, .05), w * rnd.uniform(.32, .8)
            c = crown(max(.02, min(.95, g)), h2)
            n = (crown(max(.02, min(.95, g)), h2, 0) - Vector((0, 0, -.12))).normalized()
            warts.append(([c - n * .012, c + n * q * .3, c + n * q * .62], [(q, q * .8), (q * .82, q * .62), (q * .3, q * .25)]))
    bundle(r, top, warts, blot, 7, 2)
    fur(r, top, [(crown(1, a / 26) * .98, (.25 * cos(a / 26), .25 * sin(a / 26), -1), .6 + .5 * (a * 7 % 5) / 5) for a in range(26)], '#b9a98a', .085, .011, 9)
    legs = []
    for i in range(3):
        for s in SIDES:
            a = s * (.13 + .125 * i)
            leg = Leg(r, f'l{i}{s}', b, (.085 - .085 * i, s * .1, -.02), .15, .185, (.3 * cos(a) * (1.0 if i != 1 else .9), .3 * sin(a), 0), (0, 0, .014), (cos(a) * .5, sin(a) * .5, 1), .03, math.degrees(a * math.tau))
            loft(r, leg.up, [(-.02, 0, 0, .022, .022), (.03, 0, .003, .03, .034), (.13, 0, 0, .02, .022), (.16, 0, 0, .017, .017)], chitin, 2, 10)
            loft(r, leg.low, [(-.015, 0, 0, .02, .02), (.03, 0, .003, .024, .027), (.12, 0, 0, .014, .015), (.185, 0, 0, .008, .008)], dark, 2, 10)
            bundle(r, leg.low, [([(x, 0, .015), (x + .022, 0, .045)], [.006, .001]) for x in (.04, .08, .12)] + [([(.18, 0, 0), (.196, k * .012, -.006)], [.007, .001]) for k in (-1, 1)], dark, 5)
            legs.append((leg, .5 * ((i + (s > 0)) % 2)))
    motes = []
    for i in range(8):
        n = r.bone(f'mote{i}')
        r.ball(n, O, .013 + .004 * (i % 3), spore, glow=1.1)
        motes.append(n)

    def pose(p, attack):
        k = beat(p, (0, -.4, -.9, -1, .4, 1, .55, .1)) if attack else 0
        r.pose(b, (4 * sin(p), 5 * sin(2 * p) * (not attack) + 9 * k, 5 * sin(p, .1)), (.075 * k, 0, .012 * cos(2 * p) - .02 * abs(k) + .02 * max(0, k)))
        r.pose(h, (3 * sin(p, -.1), 4 - 12 * k + 5 * sin(2 * p, -.1) * (not attack), 6 * sin(p, -.1)))
        # The cap squeezes down before the bite and lets its spores go with it.
        puff = beat(p, (1, .96, .86, .84, 1.14, 1.08, .97, .99)) if attack else 1 + .035 * sin(2 * p, -.15)
        r.pose(top, (-5 * sin(p, -.08), -9 * k + 4 * sin(2 * p, -.12) * (not attack), 0), scale=(2 - puff if attack else 1, 2 - puff if attack else 1, puff))
        for s in SIDES:
            r.pose(f'fang{s}', (0, 0, s * (beat(p, (6, 14, 30, 36, 24, -10, 2, 4)) if attack else 6 + 6 * sin(2 * p))))
        for i, (leg, o) in enumerate(legs):
            if attack:
                f = i < 2
                leg.put(beat(p, (0, 0, .01, .03, .07, .06, .03, 0)) if f else 0, beat(p, (0, .02, .09, .11, .03, 0, 0, 0)) if f else 0, 0)
            else:
                dx, dz, _ = pace(p + o, .13, .06, .56)
                leg.put(dx, dz, 0)
        for i, n in enumerate(motes):
            q = (p + i / 8) % 1
            a = i * .382
            out = .2 + (.24 if attack else .1) * q
            r.pose(n, O, (out * cos(a) - .05, out * sin(a), .24 + (.3 if attack else .16) * q ** .7), max(.02, min(1, 8 * q) * (1 - q)))
    return r, pose


def crab_hermit():
    shell, shade, crab, dark, pale, brass, iron, barn, weed, eye = '#4a7a74', '#2c4f4e', '#8f4630', '#54261d', '#c98f6c', '#b98a3c', '#3c444b', '#b9b09a', '#3c4f33', '#f3c45a'
    r = PatinaRig()
    r.portrait_yaw = -22
    r.shadow(.4, .38)
    b = r.bone('body', loc=(0, 0, .2))
    loft(r, b, [(-.16, 0, .02, .1, .07), (-.05, 0, .01, .19, .1), (.09, 0, .01, .215, .1), (.19, 0, -.005, .16, .078), (.245, 0, -.02, .09, .045)], crab, 2.5, 26, bulge=lambda u, a: 1 + .03 * sin(a * 9) * u)
    bundle(r, b, [([(.16, y, .062 - .5 * y * y), (.245 - 1.1 * y * y, y * 1.03, .055 - .5 * y * y)], [.018, .001]) for y in (-.13, -.09, -.045, 0, .045, .09, .13)], pale, 7)
    dots(r, b, [(.02 + .05 * (i % 4), s * (.05 + .045 * (i // 4)), .108 - .012 * (i // 4) - .006 * (i % 4), .012 - .003 * (i % 2)) for i in range(12) for s in SIDES], 0, pale)
    # A whorled shell, mended with whatever the tide brought to the works.
    q = r.bone('shell', b, (-.075, 0, .1), (0, -20, 4))

    def whorl(t, out=0, turn=0):
        e = math.exp(-.52 * t)
        c = Vector((.165 * e * cos(t, .04), .165 * e * sin(t, .04), .06 + .47 * (1 - e)))
        w = .185 * e
        return c + Vector((cos(t, .04) * cos(turn), sin(t, .04) * cos(turn), sin(turn))) * (w * out), w
    ts = [i / 22 for i in range(0, 100)]
    bundle(r, q, [([whorl(t)[0] for t in ts], [whorl(t)[1] * (1 + .045 * abs(math.sin(t * 34))) for t in ts], (0, 0, 1))], shell, 18)
    bundle(r, q, [([whorl(t, 1.0, .06)[0] for t in ts[:90]], [whorl(t)[1] * .16 for t in ts[:90]])], shade, 7)
    bundle(r, q, [([whorl(t, .92, .11)[0], whorl(t, 1.3, .13)[0]], [whorl(t)[1] * .15, .001]) for t in ts[4:84:5]], barn, 6)
    gears = []
    for s, (t, size) in zip(SIDES, ((.22, .118), (.76, .125))):
        c = whorl(t, .92, .02)[0]
        g = r.bone(f'gear{s}', q, c, (-s * 82, 0, 0))
        r.gear(g, O, size, brass, 12, .034, metal=1)
        r.ring(g, (0, 0, .018), size * .62, .011, iron, metal=1)
        for i in range(3):
            r.cone(g, (0, 0, .02), (size * .6 * cos(i / 3), size * .6 * sin(i / 3), .02), .013, .012, brass, metal=1)
        r.ball(g, (0, 0, .024), .03, iron, metal=1)
        gears.append((g, s))
    wire(r, q, [whorl(.3, 1.02, .15)[0], whorl(.55, 1.12, .17)[0], whorl(.8, 1.1, .2)[0], whorl(1.05, 1.05, .22)[0]], .021, .021, brass, metal=1)
    for t in (.32, .66, 1.03):
        r.ball(q, whorl(t, 1.08, .17)[0], .032, iron, metal=1)
    for i, (t, u) in enumerate(((.1, .16), (.14, .2), (.45, .1), (.92, .12), (.97, .16), (1.4, .1), (.62, -.04), (.6, .02))):
        c, w = whorl(t, .98, u)
        d = (c - whorl(t)[0]).normalized()
        k = .8 + .1 * (i % 4)
        bundle(r, q, [([c - d * .01, c + d * .03 * k, c + d * .042 * k], [.034 * k, .025 * k, .018 * k])], barn, 8)
        r.ball(q, c + d * .041 * k, .0125 * k, dark)
    kelp = []
    for i, (t, u) in enumerate(((.42, .14), (.55, .08), (1.1, .06))):
        k = r.bone(f'kelp{i}', q, whorl(t, .98, u)[0])
        bundle(r, k, [([O, (-.03, .01 * j, -.06), (-.04, .03 * j, -.13), (-.03, .015 * j, -.2 + .02 * j)], [(.014, .004), (.02, .004), (.016, .004), .001], (0, 1, 0)) for j in (-1, 1)], weed, 6, 3)
        kelp.append(k)
    # Eyes on stalks, feelers, a mouth that never stops working.
    stalks = []
    for s in SIDES:
        n = r.bone(f'stalk{s}', b, (.185, s * .058, .05))
        wire(r, n, [O, (.025, s * .008, .06), (.04, s * .02, .125)], .02, .017, crab)
        r.ball(n, (.045, s * .021, .145), (.032, .032, .036), dark)
        r.ball(n, (.064, s * .026, .148), (.018, .021, .024), eye, (0, 0, s * 14), glow=1.6)
        r.ball(n, (.079, s * .029, .149), (.007, .005, .018), SOOT, (0, 0, s * 14))
        f = r.bone(f'feeler{s}', b, (.23, s * .03, .02))
        wire(r, f, [O, (.09, s * .035, .08), (.17, s * .09, .09), (.23, s * .15, .03)], .009, .003, pale)
        stalks.append((n, f, s))
        for i in range(2):
            m = r.bone(f'palp{s}{i}', b, (.225, s * (.02 + .025 * i), -.035))
            bundle(r, m, [([O, (.035, s * .006, -.02), (.035, 0, -.06)], [.013, .012, .002])], pale, 7, 3)
    # One claw to hold, one to break: the big one wears iron teeth.
    claws = []
    for s, k in ((1, .8), (-1, 1.22)):
        arm = Arm(r, f'claw{s}', b, (.13, s * .16, -.015), .145, .13, (.1, s, .5))
        loft(r, arm.up, [(-.03, 0, 0, .034 * k, .034 * k), (.05, 0, .004, .046 * k, .05 * k), (.145, 0, 0, .034 * k, .036 * k)], crab, 2.3, 14)
        loft(r, arm.low, [(-.02, 0, 0, .034 * k, .036 * k), (.05, 0, .006, .052 * k, .056 * k), (.13, 0, 0, .036 * k, .04 * k)], crab, 2.3, 14)
        bundle(r, arm.low, [([(x, 0, .045 * k), (x + .012, 0, .078 * k)], [.012, .001]) for x in (.02, .055, .09)], pale, 6)
        m = arm.hand
        loft(r, m, [(-.02, 0, 0, .034 * k, .036 * k), (.05 * k, 0, .012 * k, .062 * k, .086 * k), (.13 * k, 0, .012 * k, .06 * k, .094 * k), (.19 * k, 0, -.012 * k, .044 * k, .062 * k), (.27 * k, 0, -.045 * k, .026 * k, .034 * k), (.35 * k, 0, -.03 * k, .006, .007)], dark if s < 0 else crab, 2.2, 20, bulge=lambda u, a: 1 + .05 * sin(a * 6) * sin(u * 3))
        j = r.bone(f'nip{s}', m, (.145 * k, 0, .062 * k))
        loft(r, j, [(-.03 * k, 0, -.005, .034 * k, .036 * k), (.04 * k, 0, .016 * k, .036 * k, .042 * k), (.12 * k, 0, .006 * k, .024 * k, .028 * k), (.205 * k, 0, -.042 * k, .005, .006)], crab, 2.2, 16)
        steel = s < 0
        bundle(r, m, [([(.19 * k + .035 * k * i, 0, -.0 * k - .012 * k * i), (.195 * k + .035 * k * i, 0, .034 * k - .012 * k * i)], [.014 * k, .002]) for i in range(4)], '#a9b4b8' if steel else pale, 6, metal=.8 if steel else 0)
        bundle(r, j, [([(.03 * k + .036 * k * i, 0, -.014 * k - .006 * i * i * k * .6), (.034 * k + .036 * k * i, 0, -.044 * k - .006 * i * i * k * .6)], [.013 * k, .002]) for i in range(4)], '#a9b4b8' if steel else pale, 6, metal=.8 if steel else 0)
        dots(r, m, [(.06 * k + .03 * k * i, y * .062 * k, .03 * k + .02 * k * (i % 2), .012 * k) for i in range(4) for y in (-1, 1)], 0, pale)
        if steel:
            r.ring(m, (.02 * k, 0, .008), .064 * k, .013, brass, FRONT, metal=1)
            r.cone(j, (0, -.045 * k, 0), (0, .045 * k, 0), .024, .024, brass, metal=1)
        claws.append((arm, j, s, k))
    legs = []
    for i in range(3):
        for s in SIDES:
            a = s * (.15 + .1 * i)
            leg = Leg(r, f'l{i}{s}', b, (.07 - .1 * i, s * .165, -.01), .17, .24, (.03 - .1 * i + .32 * cos(a), .35 * sin(a) + s * .06, 0), (0, 0, .012), (cos(a) * .4, sin(a) * .4, 1), .03, math.degrees(a * math.tau))
            loft(r, leg.up, [(-.02, 0, 0, .028, .03), (.05, 0, .004, .034, .044), (.15, 0, 0, .025, .03), (.18, 0, 0, .021, .022)], crab, 2.2, 12)
            loft(r, leg.low, [(-.015, 0, 0, .024, .025), (.04, 0, .004, .028, .034), (.1, 0, .002, .021, .025), (.24, 0, 0, .006, .007)], dark, 2.2, 12)
            r.ring(leg.low, (.015, 0, .001), .027, .006, pale, FRONT)
            bundle(r, leg.up, [([(x, 0, .03), (x + .015, 0, .064)], [.011, .001]) for x in (.05, .09, .13)], pale, 6)
            legs.append((leg, .5 * ((i + (s > 0)) % 2)))

    def pose(p, attack):
        k = beat(p, (0, -.4, -.9, -1, .3, 1, .6, .1)) if attack else 0
        r.pose(b, (3.5 * sin(p), 6 * k + 2 * sin(2 * p) * (not attack), 4 * sin(p, .1) - 6 * k), (.05 * k, 0, .014 * cos(2 * p) * (not attack) - .025 * abs(k)))
        r.pose(q, (-6 * sin(p, -.1), -7 * k + 3 * sin(2 * p, -.12), 3 * sin(p, -.15)))
        for g, s in gears:
            r.pose(g, (0, 0, (beat(p, (0, -20, -40, -50, 20, 80, 108, 117), 120) if attack else 120 * p) * s))
        for i, n in enumerate(kelp):
            r.pose(n, (12 * sin(p, -.2 - .1 * i), 6 * sin(2 * p, -.2) + 14 * k, 0))
        for n, f, s in stalks:
            r.pose(n, (s * 6 * sin(p, .1 * s), 12 * k + 5 * sin(2 * p, .1 * s), s * 8 * sin(p, .2)))
            r.pose(f, (0, 9 * sin(p, .25 * s) - 14 * k, s * 12 * sin(p, .3 * s)))
            for i in range(2):
                r.pose(f'palp{s}{i}', (0, 14 * sin(3 * p, .5 * i + .25 * s), 0))
        for arm, j, s, size in claws:
            if attack:
                # The big claw hauls back and comes down like a gate; the small one keeps guard.
                if s < 0:
                    at, open_ = (beat(p, (.2, .14, .02, -.02, .22, .27, .25, .22)), s * beat(p, (.02, .1, .17, .16, .0, -.07, -.05, 0)), beat(p, (.02, .1, .2, .23, .18, -.03, -.04, 0))), beat(p, (14, 26, 42, 48, 44, -4, -4, 6))
                    wrist = (0, beat(p, (10, 0, -25, -32, -20, 24, 20, 12)), s * beat(p, (-20, -14, -5, 0, -20, -28, -26, -22)))
                else:
                    at, open_ = (beat(p, (.2, .21, .22, .22, .16, .13, .15, .18)), s * .0, beat(p, (.03, .05, .08, .08, .05, .03, .03, .03))), beat(p, (10, 18, 24, 18, 8, 4, 16, 14))
                    wrist = (0, 6, -s * 24)
            else:
                at, open_ = (.2 + .02 * sin(p, .25 * s), s * .015, .03 + .025 * sin(p, .3 * s)), 13 + 10 * sin(p, .25 + .3 * s)
                wrist = (0, 8 + 6 * sin(p, .1 * s), -s * 24)
            arm.hang(*at, wrist=wrist)
            r.pose(j, (0, -open_, 0))
        for i, (leg, o) in enumerate(legs):
            if attack:
                leg.put(0, 0, 0)
            else:
                dx, dz, _ = pace(p + o, .15, .07, .58)
                leg.put(dx, dz, 0)
    return r, pose


def rust_leech():
    flesh, wet, belly, iron, rust, tooth, gum, eye = '#8a432b', '#642b20', '#b67e62', '#4b4e50', '#7d3f22', '#d9cca8', '#6e1d1c', '#ffbe48'
    r = PatinaRig()
    r.portrait_yaw = -20
    r.shadow(.42, .17, -.05)
    n = 13
    rad = [.105, .128, .143, .15, .152, .149, .142, .132, .119, .103, .085, .064, .04]
    seg = []
    for i in range(n):
        b = r.bone(f's{i}')
        k = rad[i]
        nx = rad[min(n - 1, i + 1)]
        loft(r, b, [(.062, 0, 0, k * .84, k * .84), (.04, 0, 0, k * 1.01, k), (.0, 0, 0, k * 1.03, k * 1.02), (-.04, 0, 0, (k + nx) * .48, (k + nx) * .47), (-.066, 0, 0, nx * .8, nx * .78)], flesh if i % 2 else wet, 2.1, 22, 3, bulge=lambda u, a: 1 + .025 * sin(a * 8, i * .3))
        loft(r, b, [(.05, 0, -k * .34, k * .6, k * .55), (0, 0, -k * .36, k * .78, k * .68), (-.05, 0, -k * .36, k * .6, k * .54)], belly, 2.1, 16, 3)
        # Feeds on machines and wears what it cannot digest.
        if 0 < i < 11:
            w = .62 if i % 3 else .8
            sheet(r, b, lambda u, v: (.05 - .1 * u - .012 * cos(v * 2, .2 * i), k * 1.08 * math.sin((v - .5) * 2.9 * w), k * 1.09 * math.cos((v - .5) * 2.9 * w) + .012 * (1 - u)), iron if i % 3 else rust, 4, 12, .015, metal=.7 if i % 3 else .4)
            dots(r, b, [(.03, k * 1.1 * math.sin(a * w), k * 1.12 * math.cos(a * w), .0125) for a in (-1.15, 0, 1.15)], 0, '#8f989b', metal=1)
            if i % 2:
                bundle(r, b, [([(0, 0, k * 1.05), (-.025, 0, k * 1.05 + .055), (-.06, 0, k * 1.05 + .085)], [.022, .014, .001])], iron, 7, 3, metal=.8)
        dots(r, b, [(.0, s * k * 1.0, -.1 * k, .011) for s in SIDES], 0, belly)
        seg.append(b)
    h = r.bone('head', seg[0], (.045, 0, .005))
    # Lamprey mouth: a wet rim, three rows of teeth turned inwards, and the tongue behind them.
    r.sweep(h, [(-.05, 0, 0), (.02, 0, 0), (.075, 0, 0), (.115, 0, 0), (.128, 0, 0), (.115, 0, 0), (.07, 0, 0), (.02, 0, 0)], [.1, .118, .138, .152, .135, .115, .09, .04], flesh, n=28)
    bundle(r, h, [([(.105, .143 * cos(a / 18), .143 * sin(a / 18)), (.136, .137 * cos(a / 18), .137 * sin(a / 18)), (.12, .115 * cos(a / 18), .115 * sin(a / 18))], [.019, .023, .015]) for a in range(18)], '#a65a41', 7, 3)
    r.cone(h, (.05, 0, 0), (.085, 0, 0), .1, .108, gum)
    r.cone(h, (.06, 0, 0), (.09, 0, 0), .05, .05, SOOT)
    bundle(r, h, [([(.12 - .016 * k, (.118 - .028 * k) * cos(a / m, .1 * k), (.118 - .028 * k) * sin(a / m, .1 * k)), (.138 - .014 * k, (.09 - .028 * k) * cos(a / m, .1 * k), (.09 - .028 * k) * sin(a / m, .1 * k)), (.13 - .014 * k, (.066 - .024 * k) * cos(a / m, .1 * k), (.066 - .024 * k) * sin(a / m, .1 * k))], [.0155 - .003 * k, .012 - .002 * k, .001]) for k, m in ((0, 13), (1, 10), (2, 7)) for a in range(m)], tooth, 7, 2)
    for s in SIDES:
        for x, a, q in ((.05, .17, .019), (.0, .19, .015), (-.045, .165, .012)):
            r.ball(h, (x, s * .125 * cos(a), .13 * sin(a)), q * 1.5, wet)
            r.ball(h, (x + .008, s * .136 * cos(a), .146 * sin(a)), q, eye, glow=1.8)
    tongue = []
    for i in range(4):
        b = r.bone(f'tongue{i}', tongue[-1] if tongue else h, (.02, 0, -.01) if not i else (.06, 0, 0))
        k = 1 - .18 * i
        loft(r, b, [(-.01, 0, 0, .026 * k, .02 * k), (.03, 0, 0, .029 * k, .021 * k), (.068, 0, 0, .022 * k, .016 * k)] + ([(.1, 0, -.004, .002, .002)] if i == 3 else []), '#a63a22', 2, 12)
        bundle(r, b, [([(.02 + .03 * j, s * .018 * k, .008), (.0 + .03 * j, s * .042 * k, .02)], [.008, .001]) for j in (0, 1) for s in SIDES], iron, 5, metal=.8)
        tongue.append(b)

    def pose(p, attack):
        k = beat(p, (0, -.4, -.95, -1.1, .3, 1, .55, .1)) if attack else 0
        rear = .16 + .03 * sin(p, -.1) + .1 * max(0, -k) - .07 * max(0, k)

        def line(u):
            # A hump runs from tail to head, the raised neck reaches out as it arrives.
            i = u * (n - 1)
            size = rad[int(i)] + (rad[min(n - 1, int(i) + 1)] - rad[int(i)]) * (i % 1)
            hump = max(0, sin(p, u * .9)) ** 1.5 * math.sin(math.pi * min(1, .04 + u)) * (.3 if attack else 1)
            neck = max(0, 1 - u / .34)
            x = .37 - u * .92 + (.085 * k * (1 - u) ** 2 if attack else .035 * cos(p, u * .9))
            return x + .03 * neck, .05 * sin(p, u * 1.1) * (1 - .4 * u) * (.6 if attack else 1), size * .98 + .15 * hump + rear * neck ** 1.6
        trail(r, seg, line)
        level = math.degrees(r.bones['s0'].rotation_euler[1])
        r.pose(h, (0, -level + beat(p, (6, -6, -22, -26, 6, 22, 16, 8)) if attack else -level + 5 + 6 * sin(p, -.15), 7 * sin(p, -.1) * (not attack)), scale=(1, 1, 1) if attack else (1, 1 + .035 * sin(2 * p), 1 - .035 * sin(2 * p)))
        out = beat(p, (-.12, -.14, -.16, -.17, .0, .045, .0, -.09)) if attack else -.13 + .05 * max(0, sin(p, .1))
        for i, b in enumerate(tongue):
            r.pose(b, (0, 9 * sin(p, -.12 * i) + (6 if i else 0), 11 * sin(2 * p, -.13 * i)), (out if not i else max(-.045, min(0, out * .25)), 0, 0))
    return r, pose


def pale_ferryman():
    wood, plank, rim, robe, under, void, bone, teal, iron, linen, rope, mist = '#4a3b31', '#5f4d3d', '#73604b', '#aaa496', '#6b675f', '#0e1012', '#cfc4a6', '#8ff0e4', '#3d454b', '#978d78', '#6f5b41', '#7fb5b0'
    r = PatinaRig()
    r.portrait_yaw = -22
    r.shadow(.58, .3)
    hull = r.bone('boat', loc=(0, 0, .13))
    # Clinker hull: three overlapping strakes a side on black ribs, sheer rising to both ends.
    half = lambda t: .235 * max(0, 1 - abs(t) ** 2.6) ** .8 + .012
    sheer = lambda t: .1 + .17 * abs(t) ** 2.7 + (.05 * t if t > 0 else 0)

    def side(t, h, s, out=0):
        a = h * 1.45
        return Vector((.6 * t + .035 * h * t, s * (half(t) * (.34 + .66 * math.sin(a)) + out), -.07 + .05 * abs(t) ** 3 + (sheer(t) + .07) * (1 - math.cos(a)) * 1.13))
    for s in SIDES:
        for i in range(3):
            sheet(r, hull, lambda u, v: side(2 * u - 1, i / 3 + .37 * v, s, .012 * (1 - v)), (wood, plank, wood)[i], 26, 4, .02)
        wire(r, hull, [side(t, 1.02, s) for t in (-1, -.8, -.5, -.15, .2, .55, .82, 1)], .021, .019, rim, 4)
        bundle(r, hull, [([side(t, h, s, -.012) for h in (.05, .4, .75, 1.0)], [.014] * 4) for t in (-.7, -.4, -.1, .2, .5, .75)], '#2c241f', 6, 3)
        dots(r, hull, [side(t, h, s, .014) for t in (-.7, -.4, -.1, .2, .5, .75) for h in (.3, .62, .92)], .0095, iron, metal=1)
    sheet(r, hull, lambda u, v: (1.0 * (u - .5), (v - .5) * 2 * half(2 * u - 1) * .75, -.045), '#2c241f', 16, 4, .02)
    wire(r, hull, [(-.6, 0, .15), (-.52, 0, .02), (-.3, 0, -.07), (0, 0, -.085), (.3, 0, -.07), (.54, 0, .03), (.64, 0, .2)], .024, .026, wood)
    wire(r, hull, [(.62, 0, .16), (.67, 0, .3), (.67, 0, .43), (.6, 0, .49), (.535, 0, .45), (.55, 0, .4)], .032, .014, rim, 6)
    wire(r, hull, [(-.58, 0, .13), (-.64, 0, .26), (-.67, 0, .36)], .03, .012, rim)
    # A skull lashed to the prow, a corpse-lamp under its curl.
    loft(r, hull, [(.63, 0, .2, .03, .035), (.67, 0, .225, .05, .05), (.71, 0, .21, .042, .042), (.735, 0, .18, .026, .03)], bone, 2.1, 14)
    dots(r, hull, [(.725, s * .021, .212, .0145) for s in SIDES] + [(.74, 0, .188, .007)], 0, void)
    for z in (.17, .185):
        r.ring(hull, (.655, 0, z + .03), .046, .007, rope, (0, 14, 0))
    lamp = r.bone('lamp', hull, (.552, 0, .405))
    wire(r, lamp, [O, (0, 0, -.035)], .006, .006, iron)
    r.lathe(lamp, [(.048, -.066), (.05, -.058), (.022, -.036), (.008, -.028)], iron, metal=.8)
    r.lathe(lamp, [(.02, -.145), (.037, -.135), (.041, -.1), (.03, -.066)], teal, glow=1.6)
    r.lathe(lamp, [(.03, -.17), (.045, -.16), (.045, -.146), (.025, -.14)], iron, metal=.8)
    bundle(r, lamp, [([(.044 * cos(a / 4, .125), .044 * sin(a / 4, .125), z) for z in (-.15, -.06)], [.006, .006]) for a in range(4)], iron, 5, metal=.8)
    # Four fares, wrapped and tied; one has worked an arm loose.
    for i, (x, y, z, yaw, k) in enumerate(((.24, .085, .03, 4, 1), (.2, -.085, .03, -5, 1.03), (.17, .012, .1, 9, .98), (.02, -.02, .035, -2, .9))):
        q = r.bone(f'fare{i}', hull, (x, y, z), (0, -5, yaw))
        loft(r, q, [(-.24 * k, 0, 0, .02, .03), (-.21 * k, 0, 0, .038, .04), (-.1 * k, 0, 0, .05, .045), (.03 * k, 0, .005, .066, .056), (.1 * k, 0, .003, .06, .052), (.135 * k, 0, 0, .036, .038), (.17 * k, 0, .006, .047, .049), (.215 * k, 0, .003, .036, .038), (.23 * k, 0, 0, .012, .014)], (linen, '#a69c85', '#b5ab94', '#847a68')[i], 2.1, 18, bulge=lambda u, a: 1 + .035 * sin(u * 9 + a))
        for x2, w in ((-.15, .05), (-.04, .061), (.07, .068)):
            r.sweep(q, [(x2 * k - .007, 0, 0), (x2 * k, 0, .002), (x2 * k + .007, 0, 0)], [(w * .9, w * .86), (w * 1.02, w * .96), (w * .9, w * .86)], rope, n=16, across=(0, 1, 0))
        if i != 1:
            r.ball(q, (.185 * k, 0, .036), (.024, .024, .018), bone)
            dots(r, q, [(.193 * k, s * .01, .05, .0065) for s in SIDES], 0, void)
    loose = Arm(r, 'loose', hull, (.27, -.13, .07), .11, .11, (.3, -.6, .6))
    for part, l in ((loose.up, .11), (loose.low, .11)):
        loft(r, part, [(-.012, 0, 0, .017, .017), (.03, 0, 0, .019, .02), (l, 0, 0, .0125, .0125)], '#8f9986', 2, 10)
    claw(r, loose.hand, '#8f9986', .8, None, .7, 1, .8)
    # The ferryman: a tall fall of cloth with too much room inside.
    b = r.bone('body', hull, (-.24, 0, .0))
    shroud(r, b, [(.03, .56, .055, .05), (.015, .5, .125, .09), (.0, .38, .122, .1), (-.005, .22, .135, .125), (-.015, .08, .165, .155), (-.03, -.03, .19, .18)], robe, 8, .1, .05, seed=5)
    shroud(r, b, [(.0, .4, .1, .085), (.0, .15, .125, .115), (0, -.03, .15, .14)], under, 7, .1, .03, 50, 9, open=0)
    sheet(r, b, lambda u, v: (.01 + (.05 + .085 * u) * cos(v), (.058 + .115 * u) * sin(v), .575 - .15 * u ** 1.3 - .03 * abs(sin(v * 3.5)) * u ** 3), under, 8, 54, .013)
    r.ring(b, (.0, 0, .33), .118, .0105, rope, (3, 5, 0))
    keys = r.bone('coins', b, (.1, .06, .33))
    wire(r, keys, [O, (.01, 0, -.06)], .005, .005, rope)
    r.ball(keys, (.012, 0, -.09), (.03, .032, .036), '#4b382a')
    h = r.bone('head', b, (.045, 0, .645), (0, -4, 0))
    hood(r, h, [(-.26, -.0, .004, .004), (-.2, .03, .026, .028), (-.12, .045, .08, .084), (-.03, .025, .114, .126), (.05, .01, .11, .132), (.105, -.005, .092, .116)], robe, .05, dent=.05)
    hood(r, h, [(-.06, .015, .1, .114), (.05, .008, .1, .12), (.096, -.004, .084, .106)], '#221f1f', .046, .01)
    r.ball(h, (-.01, 0, 0), (.08, .09, .108), void)
    loft(r, h, [(.01, 0, .02, .052, .06), (.055, 0, .018, .058, .06), (.082, 0, .0, .044, .045), (.092, 0, -.022, .03, .03)], bone, 2.1, 18)
    loft(r, h, [(.02, 0, -.05, .044, .02), (.07, 0, -.056, .036, .018), (.09, 0, -.054, .02, .012)], bone, 2.1, 14)
    for s in SIDES:
        r.ball(h, (.078, s * .027, .02), (.02, .019, .018), void)
        r.ball(h, (.096, s * .028, .02), (.007, .0105, .0095), teal, glow=2.6)
    r.ball(h, (.092, 0, -.004), (.008, .008, .011), void)
    bundle(r, h, [([(.094 - 7 * y * y, y, -.034), (.094 - 7 * y * y, y, -.05)], [.0058, .004]) for y in (-.024, -.012, 0, .012, .024)], bone, 5)
    pole = r.bone('pole', hull)
    wire(r, pole, [(0, 0, -.52), (.006, .004, -.1), (-.004, 0, .25), (.004, 0, .5)], .0165, .0145, plank)
    wire(r, pole, [(.004, 0, .48), (.05, 0, .56), (.02, 0, .61), (-.02, 0, .58)], .014, .007, iron, metal=.8)
    for z in (-.44, -.4, .42, .45):
        r.ring(pole, (0, 0, z), .018, .006, rope if z > 0 else iron)
    arms = []
    for s in SIDES:
        arm = Arm(r, f'arm{s}', b, (.015, s * .1, .475), .18, .175, (-.3, s * .7, -.9))
        loft(r, arm.up, [(-.03, 0, 0, .045, .05), (.04, 0, 0, .05, .056), (.18, 0, -.01, .048, .06)], robe, 2.1, 16)
        loft(r, arm.low, [(-.02, 0, -.004, .042, .046), (.06, 0, -.02, .048, .068), (.12, 0, -.042, .056, .098), (.14, 0, -.052, .058, .11), (.125, 0, -.046, .044, .09), (.06, 0, -.012, .028, .036)], robe, 2.1, 20, bulge=lambda u, a: 1 + .05 * sin(a * 5) * u)
        wire(r, arm.low, [(.09, 0, 0), (.175, 0, 0)], .0145, .012, bone)
        claw(r, arm.hand, bone, .95, None, .95, s, .62)
        arms.append(arm)
    fog = []
    for i in range(8):
        n = r.bone(f'm{i}')
        r.ball(n, O, (.17, .12, .042), mist, alpha=.2, glow=.75)
        fog.append(n)

    def pose(p, attack):
        k = beat(p, (0, -.35, -.85, -1, .3, 1, .6, .15)) if attack else 0
        r.pose(hull, (4 * sin(p, .1), 2.5 * cos(p) + 4 * k, 0), (.05 * k, 0, .018 * sin(p, .3) + .006 * sin(2 * p)))
        reach = sin(p)
        r.pose(b, (-3 * sin(p, .1), 5 + 6 * reach + 9 * k, 5 * sin(p, .1)))
        r.pose(h, (3 * sin(p, -.1), -3 - 4 * reach - 4 * k, -4 * sin(p)))
        if attack:
            # The pole comes out of the water and down on whoever stands before the prow.
            r.pose(pole, (0, beat(p, (10, -8, -42, -52, 28, 74, 62, 28)), beat(p, (0, 4, 8, 8, 2, 0, 0, 0))), (beat(p, (-.07, -.08, -.12, -.14, .0, .07, .04, -.03)), beat(p, (-.16, -.13, -.1, -.1, -.08, -.08, -.1, -.14)), beat(p, (.4, .47, .55, .57, .53, .46, .44, .42))))
        else:
            r.pose(pole, (4 - 3 * sin(p), 12 + 21 * reach, 0), (-.065 + .05 * reach, -.17, .42 + .045 * cos(p)))
        for arm, s, z in zip(arms, SIDES, (.14, -.1)):
            arm.reach(spot(r, pole, (-.03, 0, z)), wrist=(-s * 70, 20, 0))
        loose.reach(spot(r, hull, (.33, -.27, .02 + .012 * sin(p, .2))), wrist=(0, 45 + 12 * sin(p, -.1), 0))
        r.pose(lamp, (11 * sin(p, -.05), 13 * sin(p, .2) - 14 * k, 0))
        r.pose(keys, (8 * sin(p, -.1), 10 * sin(p, .1) - 8 * k, 0))
        for i, n in enumerate(fog):
            q = (p + i / 8) % 1
            r.pose(n, (0, 0, 40 * q), (.55 - 1.15 * q, (.22 if i % 2 else -.22) * (1 - .3 * q) + .03 * sin(p, i * .3), .05), max(.02, (.5 + .75 * math.sin(math.pi * q)) * min(1, 6 * q) * min(1, 6 * (1 - q))))
    return r, pose


# --- four-legged -----------------------------------------------------------

def mossback_stagbeast():
    hide, dark, shag, moss, fern, lich, bone, stem, cap, capd, horn_, amber, peat = '#5d4a3a', '#2f2620', '#493a2f', '#5c6b38', '#3e4d2b', '#8b9458', '#b7a98a', '#c9bb98', '#a1532f', '#6d3322', '#a3957a', '#ffb941', '#221d19'
    r = PatinaRig()
    r.portrait_yaw = -12
    r.shadow(.58, .36)
    beast = Beast(r, .5, (.23, .15, -.08), (-.27, .13, -.05), (.17, .15), (.17, .16), (.13, .165), 1.2, (.0, -.03), (.33, 0, .06), (.2, 0, -.02), (-.41, 0, .06))
    loft(r, 'body', [(-.43, 0, .02, .05, .07), (-.37, 0, .025, .14, .16), (-.22, 0, .02, .19, .2), (-.03, 0, .02, .215, .215), (.13, 0, .07, .225, .265), (.26, 0, .075, .19, .235), (.35, 0, .06, .13, .16), (.4, 0, .05, .08, .1)], hide, 2.2, 28)
    loft(r, 'neck', [(-.1, 0, .02, .13, .17), (.02, 0, .0, .13, .16), (.12, 0, -.015, .105, .125), (.2, 0, -.02, .085, .095)], hide, 2.2, 22)
    # Winter coat that never came off, clotted with peat along the belly.
    fur(r, 'body', [((-.33 + .085 * i, s * (.16 + .05 * math.sin(i * .5)), -.045 - .02 * j), (-.35, s * .35, -1), 1 + .25 * j) for i in range(9) for j in range(3) for s in SIDES], shag, .15, .036, 3)
    fur(r, 'body', [((-.32 + .075 * i, s * .07, -.15), (-.2, s * .1, -1), 1) for i in range(9) for s in SIDES], dark, .13, .033, 4)
    fur(r, 'neck', [((-.02 + .05 * i, .085 * j * (1 - .1 * i), -.1 + .02 * i), (-.2, j * .2, -1), 1.3 - .12 * i) for i in range(5) for j in (-1.2, -.6, 0, .6, 1.2)], shag, .17, .034, 6)
    fur(r, 'neck', [((.02 + .05 * i, s * .1, .03), (-.6, s * .5, -.4), 1) for i in range(4) for s in SIDES], hide, .1, .032, 7)
    # The mantle: living moss, laid over the hump like a saddle blanket and running down in strings.
    ridge = lambda u: Vector((-.4 + .72 * u, 0, .19 + .16 * math.exp(-((u - .74) / .2) ** 2) + .035 * math.sin(u * 3)))

    def turf(u, v):
        a = (v - .5) * 2.3 * (1 + .12 * sin(u * 3.2) + .1 * sin(u * 7, v))
        w = .175 + .075 * math.sin(math.pi * min(1, .12 + u * .95))
        c = ridge(u)
        lump = .012 * sin(u * 6, v * 2) + .011 * sin(v * 7, u * 3)
        return (c.x, (w + lump) * math.sin(a) * 1.08, c.z - .22 + (.225 + lump) * math.cos(a) + .012)
    sheet(r, 'body', turf, moss, 26, 26, .034)
    rnd = random.Random(4)
    clumps = [[], [], []]
    for i in range(70):
        u, v = rnd.random(), rnd.uniform(.04, .96)
        c = Vector(turf(u, v))
        d = Vector((0, c.y * 1.4, max(.05, c.z - .02))).normalized()
        q = rnd.uniform(.03, .058)
        clumps[i % 3].append(([c - d * .015, c + d * q * .45, c + d * q * .85], [(q, q * .85), (q * .86, q * .74), (q * .35, q * .3)]))
    for c, col in zip(clumps, (moss, fern, lich)):
        bundle(r, 'body', c, col, 7, 2)
    fur(r, 'body', [(turf(i / 17, e), (-.1, .3 * (1 if e > .5 else -1), -1), .5 + 1.1 * rnd.random()) for i in range(18) for e in (.02, .98)], fern, .2, .02, 9)
    fur(r, 'body', [(turf(i / 11, e), (-.1, .3 * (1 if e > .5 else -1), -1), .6 + rnd.random()) for i in range(12) for e in (.05, .95)], lich, .13, .015, 10)
    # Toadstools on the crest, brackets on the flank, a sapling that took root behind the hump.
    for u, v, q in ((.3, .36, .07), (.38, .5, .055), (.24, .56, .045), (.62, .3, .05), (.86, .62, .05), (.52, .68, .062)):
        c = Vector(turf(u, v))
        lean = (math.degrees((v - .5) * -1.6), 6, 0)
        bundle(r, 'body', [([c, c + Vector((0, (v - .5) * .05, q * .6)), c + Vector((-.004, (v - .5) * .09, q * 1.15))], [q * .24, q * .2, q * .22])], stem, 9, 2)
        r.lathe('body', [(q * .3, -.004), (q * .98, -.002), (q, q * .16), (q * .72, q * .52), (q * .22, q * .72), (.002, q * .74)], cap, c + Vector((-.004, (v - .5) * .09, q * 1.1)), lean, 18)
        dots(r, 'body', [(c.x + q * .6 * cos(a / 5, u), c.y + (v - .5) * .09 + q * .6 * sin(a / 5, u), c.z + q * 1.62, q * .11) for a in range(5)], 0, stem)
    for x, z, q in ((-.24, .0, .055), (-.2, .05, .045), (-.27, .055, .04)):
        r.ball('body', (x, -.2, z), (q, q * .85, q * .3), capd)
        r.ball('body', (x, -.205, z - .008), (q * .92, q * .8, q * .22), stem)
    bundle(r, 'body', [([(-.12, .03, .2), (-.14, .04, .34), (-.12, .03, .46), (-.15, .05, .56)], [.02, .015, .01, .002]), ([(-.135, .038, .34), (-.2, .07, .42), (-.22, .08, .5)], [.011, .007, .001]), ([(-.125, .033, .42), (-.07, .0, .5), (-.075, -.01, .55)], [.009, .006, .001])], dark, 8, 3)
    fur(r, 'body', [((-.2, .075, .43), (-.5, .4, .3), 1), ((-.22, .08, .49), (-.2, .3, .8), 1), ((-.075, -.01, .54), (.4, -.3, .6), 1), ((-.15, .05, .55), (-.3, .2, .8), 1), ((-.09, .01, .47), (.5, -.3, .1), 1)], lich, .055, .022, 3, .25)
    # Long tired face, the hide worn through to the nose bone.
    loft(r, 'head', [(-.08, 0, .02, .07, .075), (-.02, 0, .03, .095, .09), (.06, 0, .012, .08, .082), (.15, 0, -.03, .056, .06), (.22, 0, -.062, .058, .052), (.262, 0, -.08, .035, .03)], hide, 2.2, 22)
    bundle(r, 'head', [([(.0, 0, .105), (.08, 0, .075), (.17, 0, .018), (.215, 0, -.018)], [(.02, .012), (.032, .014), (.026, .012), (.012, .008)], (0, 1, 0))], bone, 10, 4)
    r.ball('head', (.256, 0, -.066), (.026, .042, .028), peat)
    r.bone('jaw', 'head', (.02, 0, -.045))
    loft(r, 'jaw', [(-.02, 0, 0, .05, .04), (.08, 0, -.03, .042, .03), (.18, 0, -.055, .034, .02), (.215, 0, -.06, .016, .01)], dark, 2.2, 14)
    fur(r, 'jaw', [((.02 + .04 * i, y, -.03 - .014 * i), (-.3, 0, -1), 1.1) for i in range(4) for y in (-.02, .02)], shag, .12, .021, 2)
    lamps(r, 'head', .068, .068, .036, .021, amber, 1.9, peat, 50, peat)
    for s in SIDES:
        wire(r, 'head', [(.0, s * .085, .072), (.055, s * .09, .072), (.11, s * .06, .038)], .017, .01, dark)
        bundle(r, 'head', [([(-.04, s * .08, .03), (-.06, s * .15, .025), (-.1, s * .215, -.01)], [(.02, .012), (.036, .013), .001], (1, 0, .3))], hide, 9, 3)
        beam = rack(r, 'head', s, .6, horn_, (-.03, .045, .09), .036, 9, 6, .24)
        fur(r, 'head', [(beam[i], (-.1, s * .1, -1), .5 + .5 * rnd.random()) for i in range(7, 27, 2)], fern, .13, .013, 5 + s)
    fur(r, 'tail', [((0, .015 * j, 0), (-.6, .15 * j, -1), 1.2) for j in (-1, 0, 1)], shag, .16, .03, 3)
    for i, leg in enumerate(beast.legs):
        hoofed(r, leg, .068, hide, dark, peat)
        fur(r, leg.up, [((.02 + .05 * j, .06 * cos(a / 7), .075 * sin(a / 7)), (.9, .4 * cos(a / 7), .4 * sin(a / 7)), 1) for j in range(2) for a in range(7)], shag, .1, .028, i)
        fur(r, leg.foot, [((leg.ankle[0] * .3, .03 * cos(a / 7), .055), (.25 * cos(a / 7, .25), .4 * cos(a / 7), -1), .8) for a in range(7)], shag, .055, .015, i)

    def pose(p, attack):
        if attack:
            k = beast.gore(p, .85, .6)
            r.pose('jaw', (0, beat(p, (2, 6, 14, 16, 10, 2, 2, 2)), 0))
        else:
            k = 0
            beast.walk(p, .25, .06, .7, .012, .02, 1.5, 3.5)
            r.pose('jaw', (0, 3 + 3 * sin(2 * p, .1), 0))
        r.pose('tail', (0, 8 * k, 14 * sin(2 * p, -.1)))
    return r, pose


def hollow_bellwether():
    wool, wool2, dark, skull, void, soul, horn_, bronze, verd, wood, iron, rope, wax = '#4b4552', '#655d6d', '#1d1a21', '#d3c7a9', '#0f0c12', '#c08cff', '#8f7440', '#a67b34', '#5d6f5a', '#4d3a2d', '#3d444b', '#8a7350', '#d9cba6'
    r = PatinaRig()
    r.portrait_yaw = -16
    r.shadow(.56, .37)
    beast = Beast(r, .5, (.23, .14, -.09), (-.26, .13, -.07), (.17, .15), (.17, .16), (.13, .165), 1.15, (.0, -.03), (.32, 0, .07), (.16, 0, .09), (-.4, 0, .05))
    loft(r, 'body', [(-.41, 0, .0, .08, .09), (-.33, 0, .01, .18, .18), (-.15, 0, .01, .2, .2), (.05, 0, .01, .195, .195), (.2, 0, .03, .2, .215), (.31, 0, .05, .15, .17), (.37, 0, .06, .08, .1)], dark, 2.2, 24)
    loft(r, 'neck', [(-.08, 0, -.01, .13, .15), (.04, 0, .03, .12, .13), (.13, 0, .075, .1, .1), (.18, 0, .1, .07, .07)], dark, 2.2, 20)
    # The flank has rotted open: ribs, and something lilac burning where the sheep was.
    for s in SIDES:
        r.ball('body', (-.03, s * .128, -.03), (.165, .085, .125), soul, glow=.85)
        r.ball('body', (-.03, s * .165, -.04), (.1, .052, .075), '#e6ccff', glow=1.5)
        bundle(r, 'body', [([(-.155 + .062 * i, s * .15, .12), (-.17 + .062 * i, s * .235, .05), (-.16 + .062 * i, s * .232, -.05), (-.13 + .062 * i, s * .15, -.16)], [.016, .0165, .015, .011]) for i in range(5)], skull, 9, 4)
    # Fleece in heavy black locks, thinning towards the wound.
    rnd = random.Random(7)
    locks, pale = [], []
    for i in range(210):
        a, z = rnd.random(), rnd.uniform(-.75, 1)
        c = math.sqrt(max(0, 1 - z * z))
        q = Vector((.41 * c * cos(a) - .02, .215 * c * sin(a), .015 + .215 * z))
        if abs(q.x + .03) < .2 and -.17 < q.z < .09 and abs(q.y) > .08:
            continue
        way = Vector((q.x * .8 - .2, q.y * 3.6, q.z * 2.4 - .28))
        (locks if i % 3 else pale).append((q, way, rnd.uniform(.85, 1.35)))
    rim = [((-.03 + .2 * cos(a / 13), s * .2, -.03 + .145 * sin(a / 13)), (cos(a / 13), s * .9, sin(a / 13)), 1.1) for a in range(13) for s in SIDES]
    fur(r, 'body', locks + rim, wool, .1, .046, 7, .75, 7)
    fur(r, 'body', pale, wool2, .095, .04, 8, .75, 7)
    fur(r, 'neck', [((.0 + .055 * j, .12 * cos(a / 11) * (1 - .1 * j), .015 + .04 * j + .13 * sin(a / 11) * (1 - .12 * j)), (-.45, cos(a / 11), sin(a / 11)), 1.15) for j in range(4) for a in range(11)], wool2, .11, .042, 9, .75, 7)
    fur(r, 'neck', [((.03 + .05 * j, y, -.09 + .045 * j), (.1, y * 3, -1), 1.4) for j in range(3) for y in (-.06, 0, .06)], wool, .14, .04, 3, .7, 7)
    # Ram's skull, bare to the last wisp, light standing in the sockets.
    loft(r, 'head', [(-.08, 0, .02, .06, .07), (-.02, 0, .04, .092, .088), (.05, 0, .03, .09, .08), (.11, 0, -.008, .06, .062), (.19, 0, -.055, .042, .044), (.25, 0, -.09, .032, .03), (.27, 0, -.1, .016, .016)], skull, 2.2, 24)
    bundle(r, 'head', [([(.12, s * .01, .035), (.19, s * .014, -.018), (.24, s * .01, -.058)], [(.01, .006), (.012, .006), (.007, .004)]) for s in SIDES], '#a8997a', 7, 3)
    r.ball('head', (.245, 0, -.082), (.03, .021, .022), void)
    for s in SIDES:
        r.ball('head', (.068, s * .072, .032), (.038, .032, .036), void, (0, 0, s * 30))
        r.ball('head', (.082, s * .088, .034), (.019, .012, .019), '#e2c6ff', (0, 0, s * 42), glow=2.8)
        bundle(r, 'head', [([(.08, s * .098, .05), (.04, s * .115, .09), (-.02, s * .125, .12)], [(.011, .007), (.009, .006), .001])], soul, 7, 3, glow=1.4)
        wire(r, 'head', [(.0, s * .09, .075), (.06, s * .092, .08), (.115, s * .062, .045)], .02, .012, skull)
        wire(r, 'head', [(.02, s * .085, -.02), (.09, s * .078, -.02), (.15, s * .05, -.03)], .014, .01, skull)
        # Horns wound one and a half times, scarred ring by ring.
        pts = []
        for i in range(15):
            t = i / 14 * 1.5 - .06
            q = .178 - .0075 * i
            pts.append((-.045 - q * sin(t) * .95 - .012 * i * .3, s * (.082 + .0152 * i), .012 + .02 + q * cos(t)))
        horn(r, 'head', pts, .064, horn_, 26, .2, 6, 14, 2.0)
        bundle(r, 'head', [([(-.03, s * .06, .15), (-.03, s * .085, .2), (-.035, s * .11, .215)], [.056, .067, .064])], '#6b5730', 12, 2)
        bundle(r, 'head', [([(-.05, s * .085, -.01), (-.06, s * .15, -.055), (-.07, s * .2, -.12)], [(.012, .02), (.012, .034), .001], (1, 0, 0))], wool, 8, 3)
    bundle(r, 'head', [([(.1 + .024 * i, s * (.05 - .005 * i), -.052 - .014 * i), (.1 + .024 * i, s * (.05 - .005 * i), -.074 - .014 * i)], [.0115, .009]) for i in range(5) for s in SIDES], '#b9aa88', 6)
    r.bone('jaw', 'head', (.01, 0, -.055))
    loft(r, 'jaw', [(-.02, 0, .01, .058, .03), (.08, 0, -.03, .042, .02), (.17, 0, -.068, .028, .015), (.225, 0, -.085, .018, .01)], skull, 2.4, 14)
    r.ball('head', (.06, 0, -.045), (.08, .036, .02), soul, glow=1.2)
    # The yoke: two crooked frames, a tie beam, chains, and candles nobody lit.
    for s in SIDES:
        bundle(r, 'body', [([(.09, s * .2, .1), (.05, s * .27, .42), (-.01, s * .3, .74), (-.02, s * .31, .95)], [.04, .034, .033, .036]), ([(-.22, s * .19, .1), (-.15, s * .25, .38), (-.03, s * .3, .68)], [.034, .028, .028])], wood, 8, 3)
        for x, y, z in ((.053, .27, .4), (-.012, .302, .72)):
            r.ring('body', (x, s * y, z), .037, .011, iron, (-s * 10, -6, 0), metal=.9)
        bundle(r, 'body', [([(.085, s * .225, .18), (.12, s * .12, .27), (.12, 0, .285)], [(.026, .01)] * 3, (1, 0, 0))], rope, 7, 4)
        chain = r.bone(f'chain{s}', 'body', (-.02, s * .335, .88))
        for i in range(6):
            r.ring(chain, (0, 0, -.03 - .043 * i), .019, .0075, iron, (90, 0, 90 * (i % 2)), n=12, metal=.9)
        r.lathe(chain, [(.034, -.34), (.036, -.33), (.022, -.3), (.01, -.285)], bronze, metal=1)
    bundle(r, 'body', [([(-.02, -.42, .9), (-.024, -.2, .925), (-.016, 0, .935), (-.024, .2, .925), (-.02, .42, .9)], [.036, .042, .044, .042, .035])], wood, 9, 3)
    for y in (-.36, -.24, .24, .36):
        r.ring('body', (-.02, y, .915), .046, .009, iron, SIDE, metal=.9)
    for y, l in ((-.38, .07), (-.3, .1), (.31, .085), (.375, .055)):
        bundle(r, 'body', [([(-.02, y, .92), (-.02, y, .95 + l)], [.02, .017]), ([(-.02, y + .017, .95 + l), (-.02, y + .021, .92 + l * .3)], [.007, .009])], wax, 8)
        f = r.bone(f'flame{y}', 'body', (-.02, y, .955 + l))
        bundle(r, f, [([(0, 0, 0), (0, 0, .018), (0, 0, .055)], [.006, .012, .001])], '#d9a5ff', 7, 3, glow=1.9)
    # The bell itself, cracked from the lip, its mouth full of the same light.
    bell = r.bone('bell', 'body', (-.02, 0, .9))
    bundle(r, bell, [([(0, y, .02), (0, y * 1.1, -.05), (0, y * .4, -.085)], [.015, .015, .015]) for y in (-.05, .05)], iron, 8, 4, metal=.9)
    r.lathe(bell, [(.24, -.49), (.262, -.485), (.262, -.46), (.222, -.4), (.19, -.31), (.172, -.21), (.158, -.13), (.12, -.082), (.05, -.066), (.02, -.064)], bronze, n=40, metal=.9)
    r.cone(bell, (0, 0, -.487), (0, 0, -.494), .235, .235, soul, seg=32, glow=1.1)
    for z, q, c in ((-.455, .262, bronze), (-.4, .223, verd), (-.375, .213, bronze), (-.18, .168, bronze), (-.15, .163, verd)):
        r.ring(bell, (0, 0, z), q, .0105, c, n=36, metal=.8)
    bundle(r, bell, [([(.186 * cos(a / 8), .186 * sin(a / 8), -.345), (.176 * cos(a / 8), .176 * sin(a / 8), -.22)], [.007, .007]) for a in range(8)] + [([(.184 * cos(a / 8, .02), .184 * sin(a / 8, .02), -.3), (.184 * cos(a / 8, -.02), .184 * sin(a / 8, -.02), -.3)], [.007, .007]) for a in range(8)], verd, 6, metal=.5)
    bundle(r, bell, [([(.262 * cos(-.1), .262 * sin(-.1), -.485), (.222 * cos(-.115), .222 * sin(-.115), -.4), (.197 * cos(-.095), .197 * sin(-.095), -.32), (.19 * cos(-.115), .19 * sin(-.115), -.27)], [.014, .011, .008, .002])], '#e2c6ff', 6, 3, glow=1.6)
    clap = r.bone('clapper', bell, (0, 0, -.25))
    bundle(r, clap, [([O, (0, 0, -.22)], [.014, .016])], iron, 8, metal=.8)
    loft(r, clap, [(-.05, 0, -.26, .03, .035), (-.02, 0, -.25, .055, .055), (.04, 0, -.26, .05, .045), (.075, 0, -.285, .025, .025)], skull, 2.1, 14)
    for i, leg in enumerate(beast.legs):
        hoofed(r, leg, .066, dark, '#2b2630', '#0f0d11')
        fur(r, leg.up, [((.0 + .05 * j, .062 * cos(a / 8), .085 * sin(a / 8)), (.75, .6 * cos(a / 8), .6 * sin(a / 8)), 1.05 - .15 * j) for j in range(3) for a in range(8)], wool, .1, .037, i, .7, 7)
    fur(r, 'tail', [((0, .02 * j, .02), (-.7, .1 * j, -.9), 1.1) for j in (-1, 0, 1)], wool2, .15, .042, 3)

    def pose(p, attack):
        if attack:
            k = beast.gore(p, .8, .8)
            swing_ = beat(p, (0, -10, -20, -24, -4, 25, 14, -8))
            toll = beat(p, (0, -14, -26, -28, 10, 34, 4, -16))
            r.pose('jaw', (0, beat(p, (4, 10, 22, 26, 18, 4, 3, 3)), 0))
        else:
            k = 0
            beast.walk(p, .25, .06, .68, .013, .02, 1.6, 3.5)
            swing_, toll = 11 * sin(p, .05), 19 * sin(p, -.1)
            r.pose('jaw', (0, 5 + 4 * sin(2 * p, .1), 0))
        body = math.degrees(r.bones['body'].rotation_euler[1])
        r.pose(bell, (4 * sin(p, -.05), swing_ - body, 0))
        r.pose(clap, (0, toll - swing_, 0))
        for s in SIDES:
            r.pose(f'chain{s}', (8 * sin(p, -.1), swing_ * .8 - body, 0))
        for i, y in enumerate((-.38, -.3, .31, .375)):
            r.pose(f'flame{y}', (10 * sin(2 * p, i * .3), -body - 14 * k, 0), scale=(1, 1, 1 + .18 * sin(3 * p, i * .27)))
        r.pose('tail', (0, 0, 16 * sin(2 * p, -.1)))
    return r, pose


def frostbound_stag_king():
    hide, dark, bare, mane, ice, glim, gold, cloth, bone, void, eye = '#5e6f7a', '#2f3b45', '#8d9aa0', '#d5dcdc', '#a9d3de', '#d9f6ff', '#c39a3f', '#24504f', '#cfcab6', '#10151a', '#c9f4ff'
    r = PatinaRig()
    r.portrait_yaw = -10
    r.shadow(.52, .31)
    beast = Beast(r, .7, (.22, .115, -.09), (-.26, .11, -.05), (.23, .21), (.22, .22), (.2, .25), 1.1, (.01, -.05), (.3, 0, .08), (.13, 0, .33), (-.39, 0, .09), .05)
    # Starved: every rib counts, the loin is drawn up, the hide hangs from the withers.
    loft(r, 'body', [(-.41, 0, .05, .04, .05), (-.36, 0, .045, .11, .12), (-.25, 0, .035, .135, .145), (-.11, 0, .035, .125, .13), (.04, 0, .01, .155, .18), (.18, 0, .015, .165, .205), (.29, 0, .045, .125, .16), (.36, 0, .07, .07, .09)], hide, 2.2, 32)
    bundle(r, 'body', [([(-.05 + .045 * i, s * .075, .15 + .008 * i), (-.075 + .045 * i, s * (.14 + .006 * i), .08), (-.07 + .045 * i, s * (.143 + .007 * i), -.02), (-.03 + .045 * i, s * .085, -.125 - .01 * i)], [.006, .013, .013, .006]) for i in range(5) for s in SIDES], bare, 8, 4)
    bundle(r, 'body', [([(-.36 + .055 * i, 0, .14 + .012 * math.sin(i)), (-.385 + .055 * i, 0, .185 + .02 * math.sin(i * .35))], [.017, .003]) for i in range(12)], bone, 6)
    loft(r, 'neck', [(-.1, 0, -.05, .1, .14), (-.01, 0, .06, .092, .13), (.05, 0, .17, .077, .1), (.095, 0, .27, .065, .08), (.12, 0, .33, .055, .06)], hide, 2.2, 22)
    # Mane of rime: long white locks that end in icicles.
    hair, spikes = [], []
    for i in range(8):
        u = i / 7
        c = Vector((-.05 + .16 * u, 0, -.02 + .34 * u))
        for a in range(9):
            q = a / 8 * 3.5 - 1.75
            d = Vector((math.cos(q) * .8 + .1, math.sin(q), 0))
            hair.append((c + Vector((d.x * (.11 - .035 * u), d.y * (.095 - .035 * u), 0)), Vector((d.x * .5 + .05, d.y * .7, -1.0)), 1.45 - .6 * u))
        spikes += [(c + Vector((.1 - .03 * u, s * .045, -.03)), Vector((.25, s * .15, -1)), 1.35 - .5 * u) for s in SIDES]
    fur(r, 'neck', hair[::2], mane, .15, .029, 3)
    fur(r, 'neck', hair[1::2], '#a7b5ba', .16, .028, 4)
    fur(r, 'neck', spikes, ice, .2, .02, 5, .8, 5, smooth=False, metal=.25)
    fur(r, 'neck', [((-.12 + .11 * i / 5, y, .08 + .05 * i), (-1, y * 5, .25), 1) for i in range(6) for y in (-.03, .03)], mane, .12, .03, 6)
    # Narrow head, flesh frozen back from the muzzle, the crown grown into the brow.
    loft(r, 'head', [(-.075, 0, .01, .05, .055), (-.02, 0, .022, .074, .072), (.05, 0, .006, .063, .066), (.13, 0, -.032, .042, .046), (.21, 0, -.072, .036, .036), (.245, 0, -.09, .02, .02)], hide, 2.2, 22)
    loft(r, 'head', [(.075, 0, .012, .04, .05), (.13, 0, -.022, .041, .045), (.205, 0, -.064, .035, .036), (.252, 0, -.088, .026, .024), (.265, 0, -.095, .012, .012)], bone, 2.2, 18)
    r.ball('head', (.248, 0, -.078), (.022, .02, .016), void)
    bundle(r, 'head', [([(.13 + .022 * i, s * (.04 - .003 * i), -.062 - .0115 * i), (.13 + .022 * i, s * (.04 - .003 * i), -.082 - .0115 * i)], [.0085, .005]) for i in range(5) for s in SIDES], bone, 5)
    r.bone('jaw', 'head', (.0, 0, -.035))
    loft(r, 'jaw', [(-.02, 0, 0, .05, .035), (.08, 0, -.035, .034, .024), (.17, 0, -.074, .024, .014), (.225, 0, -.093, .015, .009)], dark, 2.2, 14)
    fur(r, 'jaw', [((.04 + .04 * i, y, -.04 - .018 * i), (.05, y, -1), 1.2 - .1 * abs(i - 1.5)) for i in range(4) for y in (-.016, .016)], mane, .13, .015, 7)
    for s in SIDES:
        r.ball('head', (.045, s * .056, .02), (.034, .024, .026), void, (0, 0, s * 25))
        r.ball('head', (.054, s * .071, .021), (.026, .014, .019), eye, (0, 0, s * 28), glow=2.6)
        bundle(r, 'head', [([(.045, s * .078, .03), (.0, s * .1, .052), (-.06, s * .115, .06)], [(.009, .005), (.008, .004), .001])], glim, 6, 3, glow=1.5)
        wire(r, 'head', [(-.01, s * .07, .062), (.045, s * .074, .058), (.095, s * .05, .026)], .015, .008, dark)
        bundle(r, 'head', [([(-.04, s * .055, .03), (-.07, s * .125, .045), (-.12, s * .19, .03)], [(.018, .01), (.03, .011), .001], (1, 0, .3))], hide, 9, 3)
        # Antlers: old bone at the burr, river ice from there on, the light caught in the tips.
        beam = rack(r, 'head', s, .7, ice, (-.03, .032, .07), .031, 5, 7, smooth=False, metal=.3)
        bundle(r, 'head', [(beam[:9], [.043, .046, .04, .036, .037, .034, .033, .03, .022])], bone, 10)
        core = [Vector(q) + Vector((.012, 0, .008)) for q in beam[9:]]
        bundle(r, 'head', [(core, [.0165 * (1 - i / len(core)) + .001 for i in range(len(core))])], glim, 6, glow=1.3)
        dots(r, 'head', [(*beam[i], .012) for i in (12, 17, 22)], 0, glim, glow=1.7)
        fur(r, 'head', [(beam[i], (0, 0, -1), .6 + .5 * (i % 3) / 2) for i in range(10, 26, 2)], ice, .085, .0105, 9, .8, 5, smooth=False, metal=.3)
    r.ring('head', (-.02, 0, .083), .067, .0145, gold, (0, 10, 0), n=24, metal=1)
    bundle(r, 'head', [([(-.02 + .067 * cos(a / 9), .067 * sin(a / 9), .085 - .011 * cos(a / 9)), (-.02 + .083 * cos(a / 9), .083 * sin(a / 9), .16 + .04 * (a % 2) - .012 * cos(a / 9))], [(.019, .008), .001], (-sin(a / 9), cos(a / 9), 0)) for a in range(9)], gold, 7, metal=1)
    dots(r, 'head', [(-.02 + .081 * cos(a / 9), .081 * sin(a / 9), .083 - .012 * cos(a / 9), .0095) for a in (-2, -1, 0, 1, 2)], 0, '#a32b2b')
    # The state robe, frozen as it hung the night he died.
    def robe(u, v, out=0):
        a = (v - .5) * (2.1 + .2 * u)
        w = .15 + .04 * math.sin(math.pi * (.15 + .8 * u))
        return Vector((-.35 + .52 * u, (w + out) * math.sin(a) * 1.06, .035 + (.135 + .05 * u + out) * math.cos(a) + .004))
    sheet(r, 'body', lambda u, v: robe(u, v, .012), cloth, 18, 22, .014)
    skirts = []
    for s in SIDES:
        for i in range(3):
            n = r.bone(f'robe{s}{i}', 'body', robe(.16 + .34 * i, .5 + .5 * s, .016))
            rags = [rnd2 for rnd2 in ((.8, 1.1, .7, 1, .85), (1, .75, 1.1, .8, 1.05), (.9, 1.05, .7, .95, .8))[i]]

            def hang(u, v, off=0, rags=rags):
                g = min(3.999, v * 4)
                long = rags[int(g)] * (1 - g % 1) + rags[int(g) + 1] * (g % 1)
                return ((v - .5) * (.2 + .03 * u) - .02 * u, s * (.018 * sin(v * 2, .1 * i) * (.3 + u) + .03 * u + off), .025 - .235 * u * (1 + (long - 1) * u))
            sheet(r, n, hang, cloth, 9, 16, .012)
            wire(r, n, [hang(.8, v, .01) for v in (0, .25, .5, .75, 1)], .008, .008, gold, 4, 6, metal=.6)
            bundle(r, n, [([hang(1, v), Vector(hang(1, v)) + Vector((0, 0, -.07 - .04 * (k % 2)))], [.0105, .001]) for k, v in enumerate((.1, .35, .6, .85))], ice, 5, smooth=False, metal=.3)
            skirts.append((n, i, s))
    for u in (0, 1):
        wire(r, 'body', [robe(u, v, .02) for v in (0, .2, .4, .6, .8, 1)], .0125, .0125, gold, 5, 8, metal=.8)
    r.ball('body', robe(1, .5, .03), (.02, .03, .03), '#a32b2b')
    # Ice has split the hide along the spine.
    bundle(r, 'body', [([(x, y, .15), (x - .03, y * 1.5, .15 + h * .6), (x - .075, y * 2.0, .16 + h)], [q, q * .72, .001]) for x, y, h, q in ((-.3, .03, .16, .032), (-.23, -.045, .23, .038), (-.13, .035, .3, .044), (-.03, -.04, .27, .042), (.07, .045, .22, .036), (-.18, .09, .15, .028), (.0, .095, .16, .03), (-.08, -.1, .17, .03), (.12, -.05, .16, .028))], ice, 5, 2, smooth=False, metal=.3)
    bundle(r, 'body', [([(x, y, .17), (x - .05, y * 1.6, .15 + h * .7)], [.013, .003]) for x, y, h in ((-.21, -.045, .23), (-.11, .035, .3), (-.01, -.04, .27))], glim, 5, glow=1.2)
    fur(r, 'tail', [((0, .014 * j, 0), (-.5, .1 * j, -1), 1.1) for j in (-1, 0, 1)], mane, .2, .025, 3)
    for i, leg in enumerate(beast.legs):
        hoofed(r, leg, .056, hide, dark, ice, metal=.3)
        fur(r, leg.foot, [((leg.ankle[0] * .3, .024 * cos(a / 8), .075), (.3 * sin(a / 8), .4 * cos(a / 8), -1), 1) for a in range(8)], mane, .065, .015, i)
        bundle(r, leg.low, [([(x, 0, -.02), (x + .03, 0, -.055)], [.012, .001]) for x in (.05, .1, .15)], ice, 5, smooth=False, metal=.3)
    breath = []
    for i in range(5):
        n = r.bone(f'breath{i}')
        r.ball(n, O, (.05, .04, .034), '#cfe9f0', alpha=.22, glow=.8)
        breath.append(n)

    def pose(p, attack):
        if attack:
            k = beast.gore(p, .8, .72, 1.2)
            r.pose('jaw', (0, beat(p, (4, 8, 18, 22, 14, 3, 3, 3)), 0))
        else:
            k = 0
            beast.walk(p, .4, .1, .62, .018, .012, 1.6, 2.5, 44)
            r.pose('jaw', (0, 4 + 3 * sin(2 * p), 0))
        for n, i, s in skirts:
            r.pose(n, (s * (5 + 5 * sin(2 * p, -.1 - .12 * i)) + s * 6 * abs(k), 7 * sin(2 * p, -.15 * i) - 12 * k, 0))
        r.pose('tail', (0, 10 * k, 15 * sin(2 * p, -.1)))
        at = spot(r, 'head', (.27, 0, -.1))
        for i, n in enumerate(breath):
            q = (p + i / 5) % 1
            r.pose(n, O, at + Vector((.02 + .1 * q, .03 * sin(i * .37) * q, -.03 - .1 * q + .09 * q * q)), max(.02, (.4 + 1.1 * q) * min(1, 8 * q) * (1 - q) ** .6))
    return r, pose


# --- other bosses ----------------------------------------------------------

def thornmantle_oktal():
    skin, dark, pale, thorn, vine, leaf, rose, iron, steel, brass, spore, amber, sucker = '#4f6343', '#2e3d2c', '#8d9a6b', '#5b4032', '#3d4a26', '#6b7a35', '#8f2436', '#454d54', '#7d878d', '#a87c36', '#c7e070', '#ffb63d', '#c2b088'
    r = PatinaRig()
    r.portrait_yaw = -24
    r.shadow(.66)
    b = r.bone('body', loc=(0, 0, .33))
    # A sack of a mantle slumped back from the eyes, puckered and warted.
    loft(r, b, [(.05, 0, -.13, .15, .15), (.035, 0, -.05, .235, .245), (.0, 0, .05, .25, .26), (-.045, 0, .16, .285, .29), (-.085, 0, .28, .275, .275), (-.1, 0, .38, .2, .2), (-.1, 0, .43, .1, .1)], skin, 2.1, 36, 5, bulge=lambda u, a: 1 + .028 * sin(a * 6, .1) * (1 - u) + .022 * sin(a * 11, u * 2) * u)
    rnd = random.Random(12)
    warts = []
    for i in range(80):
        a, z = rnd.random(), rnd.uniform(-.04, .36)
        if abs((a + .5) % 1 - .5) < .13 and z < .27:
            continue
        q = .27 + .02 * math.sin(z * 8) - max(0, z - .26) * .9
        warts.append((-.02 - .22 * z + q * cos(a), q * sin(a), z, rnd.uniform(.008, .021)))
    dots(r, b, warts, 0, pale)
    # Briars grown through the flesh: three stems wound about it, thorned, one still in flower.
    stems, spikes, leaves = [], [], []
    for k, (z0, z1, a0, turns) in enumerate(((.02, .34, .12, 1.15), (.3, .1, .3, 1.1), (.12, .4, .62, .9))):
        pts = []
        for i in range(23):
            u = i / 22
            a, z = a0 + turns * u, z0 + (z1 - z0) * u + .025 * sin(u * 3, k * .3)
            q = .297 + .012 * math.sin(z * 8) - max(0, z - .25) * .85 + .01 * sin(u * 7)
            pts.append(Vector((-.02 - .22 * z + q * cos(a), q * sin(a), z)))
        stems.append((pts, [.024 - .008 * i / 22 for i in range(23)]))
        for i in range(1, 22):
            if pts[i].x > .15 and .06 < pts[i].z < .29:
                continue
            d = Vector((pts[i].x + .06, pts[i].y, .02)).normalized()
            side = Vector((-d.y, d.x, rnd.uniform(-1, 1))) * .4
            if i % 2:
                l = rnd.uniform(.08, .15)
                spikes.append(([pts[i], pts[i] + (d + side * .3) * l * .5, pts[i] + (d + side * .3) * l + Vector((0, 0, .025))], [.021, .013, .001]))
            elif i % 4 == 0:
                leaves.append((pts[i], d + side + Vector((0, 0, -.3)), rnd.uniform(.8, 1.3)))
    bundle(r, b, stems, vine, 8)
    bundle(r, b, spikes, thorn, 7, 2)
    fur(r, b, leaves, leaf, .085, .034, 5, .2, 7)
    for a, z in ((.86, .2), (.17, .3), (.55, .24)):
        q = .33 - max(0, z - .26) * .8
        c = Vector((-.02 - .22 * z + q * cos(a), q * sin(a), z))
        d = Vector((cos(a), sin(a), .35)).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(d)
        bundle(r, b, [([c, c + d * .02 + (side * cos(i / 6, w) + up * sin(i / 6, w)) * .022 * w, c + d * (.055 - .014 * w) + (side * cos(i / 6, w) + up * sin(i / 6, w)) * .032 * w], [.008, (.021, .009), (.012, .004)], d) for w in (.6, 1.2, 1.8) for i in range(6)], rose, 7, 2)
        r.ball(b, c + d * .035, .014, brass)
    # Eyes with a goat's bar for a pupil under lids of bark.
    lids = []
    for s in SIDES:
        loft(r, b, [(.1, s * .1, .165, .07, .07), (.2, s * .118, .182, .092, .088), (.262, s * .13, .185, .08, .076)], skin, 2, 16)
        r.ball(b, (.27, s * .133, .185), (.056, .073, .067), SOOT, (0, 0, s * 24))
        r.ball(b, (.286, s * .139, .185), (.052, .066, .058), amber, (0, 0, s * 24), glow=1.35)
        r.ball(b, (.331, s * .158, .185), (.012, .045, .0135), SOOT, (0, 0, s * 24))
        l = r.bone(f'lid{s}', b, (.262, s * .131, .19), (0, 0, s * 24))
        sheet(r, l, lambda u, v: (.08 * math.cos(u * 1.25) * math.sin(.15 + v * 2.84), .092 * math.cos(.15 + v * 2.84), .076 * math.sin(.12 + u * 1.25)), dark, 7, 12, .02)
        bundle(r, l, [([(.06 * math.sin(v), .08 * math.cos(v), .045), (.085 * math.sin(v), .115 * math.cos(v), .1)], [.013, .001]) for v in (.6, 1.1, 1.6, 2.1, 2.6)], thorn, 6)
        lids.append(l)
        wire(r, b, [(.14, s * .24, -.02), (.2, s * .235, -.06), (.24, s * .19, -.09)], .034, .012, dark)
    # Black beak between the forearms.
    for part, z, way in (('beak', .0, -1), ('chin', -.03, 1)):
        n = r.bone(part, b, (.2, 0, -.045 + z))
        loft(r, n, [(-.03, 0, 0, .06, .032), (.04, 0, .004 * way, .05, .03), (.09, 0, -.012 if way < 0 else .0, .024, .018), (.118, 0, -.04 if way < 0 else .018, .003, .004)], '#241d1b', 2.1, 14)
    r.ball(b, (.19, 0, -.06), (.04, .05, .03), rose)
    # The mortar somebody bolted on, and what has nested in the barrel since.
    gun = r.bone('gun', b, (-.09, 0, .43), (0, 54, 0))
    for a in (.13, .37, .63, .87):
        bundle(r, b, [([(-.09 + .1 * cos(a), .1 * sin(a), .43), (-.09 + .19 * cos(a), .19 * sin(a), .37), (-.075 + .265 * cos(a), .265 * sin(a), .25)], [(.026, .01)] * 3, (-sin(a), cos(a), 0))], iron, 7, 4, metal=.8)
        r.ball(b, (-.075 + .272 * cos(a), .272 * sin(a), .255), .02, brass, metal=1)
    r.sweep(b, [(-.09, 0, .395), (-.09, 0, .425), (-.09, 0, .45)], [.17, .165, .14], iron, n=28, metal=.8)
    r.lathe(gun, [(.05, -.17), (.11, -.15), (.135, -.08), (.13, .06), (.112, .2), (.108, .28), (.135, .3), (.142, .34), (.135, .375), (.1, .378), (.092, .33), (.09, .2)], iron, n=32, metal=.85)
    r.ball(gun, (0, 0, -.18), .04, brass, metal=1)
    for z, q in ((-.06, .136), (.05, .132), (.24, .112)):
        r.ring(gun, (0, 0, z), q, .015, brass if z == .05 else steel, n=30, metal=1)
    for s in SIDES:
        r.cone(gun, (0, s * .1, .0), (0, s * .19, .0), .036, .036, steel, metal=.9)
        loft(r, b, [(-.05, s * .175, .4, .02, .06), (-.02, s * .175, .47, .02, .05), (.0, s * .175, .52, .02, .035)], iron, 3, 12, metal=.8)
    r.cone(gun, (0, 0, .25), (0, 0, .315), .09, .094, '#7f9440', seg=20, glow=.9)
    pods = [(.05 * cos(i / 6), .05 * sin(i / 6), .33 + .012 * (i % 3), .024 + .006 * (i % 2)) for i in range(6)] + [(0, 0, .345, .034)]
    dots(r, gun, pods, 0, spore, glow=1.35)
    bundle(r, gun, [([(.13, 0, .3), (.16, .05, .2), (.13, .1, .08), (.08, .12, -.04)], [.014, .012, .012, .01]), ([(-.05, -.13, .34), (.02, -.16, .22), (.06, -.13, .1)], [.013, .011, .008])], vine, 7, 5)
    fur(r, gun, [((.16, .05, .2), (.4, .4, .5), 1.1), ((.13, .1, .1), (.3, .6, -.2), 1), ((.02, -.16, .22), (.2, -.7, .3), 1.2)], leaf, .08, .032, 3, .2, 7)
    # Web and arms. Each arm is a chain laid along a curve on the ground, thorns above, suckers below.
    sheet(r, b, lambda u, v: ((.13 + .16 * u + .05 * u * abs(cos(v * 4, .125))) * cos(v) + .01, (.13 + .16 * u + .05 * u * abs(cos(v * 4, .125))) * sin(v), -.06 - .1 * u - .06 * u * u), dark, 6, 64, .022)
    seg, arms = 12, []
    fat = [.083 * (1 - .9 * (j / (seg - .4)) ** 1.15) + .006 for j in range(seg + 1)]
    for i in range(8):
        chain = []
        for j in range(seg):
            n = r.bone(f't{i}_{j}')
            q, nx = fat[j], fat[min(seg, j + 1)]
            step = .066
            loft(r, n, [(step * .85, 0, 0, q * .9, q * .85), (step * .4, 0, 0, q * 1.02, q * .97), (-step * .1, 0, 0, (q + nx) * .5, (q + nx) * .48), (-step * .62, 0, 0, nx, nx * .95), (-step * 1.0, 0, 0, nx * .8, nx * .76)] + ([(-step * 1.7, 0, .012, .003, .003)] if j == seg - 1 else []), skin if j % 3 else dark, 2, 14, 2)
            if j < seg - 1:
                bundle(r, n, [([(x, s * q * .42, -q * .82), (x, s * q * .46, -q * 1.12)], [q * .3, q * .36]) for x in (-.018, .02) for s in SIDES], sucker, 8)
                if j % 2 == i % 2 and j > 0:
                    bundle(r, n, [([(0, s * q * .3, q * .8), (-.016, s * q * .55, q + .03), (-.045, s * q * .7, q + .035 + q * .75)], [q * .3, q * .2, .001]) for s in ((0,) if j % 4 < 2 else SIDES)], thorn, 6, 2)
                dots(r, n, [(.01, s * q * .75, q * .6, q * .13) for s in SIDES], 0, pale)
            chain.append(n)
        arms.append(chain)
    puffs = []
    for i in range(9):
        n = r.bone(f'spore{i}')
        r.ball(n, O, .019 + .006 * (i % 3), spore, glow=1.3)
        puffs.append(n)

    def pose(p, attack):
        breath = sin(2 * p)
        k = beat(p, (0, -.35, -.9, -1, .25, 1, .65, .15)) if attack else 0
        r.pose(b, (3 * sin(p), 3 * cos(p) * (not attack) + 9 * k, 3 * sin(p, .2)), (.05 * k, .012 * sin(p), .016 * breath + .05 * max(0, -k) - .03 * max(0, k)), (1 - .015 * breath, 1 - .015 * breath, 1 + .028 * breath))
        # It fires as the arms come down: the barrel lies back, then kicks.
        r.pose(gun, (0, 5 * sin(p, .15) + beat(p, (0, 4, 10, 14, -20, -14, -5, 0)) * attack, 4 * sin(p)))
        for s, l in zip(SIDES, lids):
            r.pose(l, (0, (beat(p, (-46, -54, -62, -64, -26, -12, -20, -38)) if attack else -46 + 80 * max(0, sin(p, .1 + .03 * s)) ** 14), 0))
        gape = beat(p, (4, 12, 24, 28, 22, 4, 4, 4)) if attack else 5 + 4 * sin(2 * p, .2)
        r.pose('beak', (0, -gape, 0))
        r.pose('chin', (0, gape, 0))
        for i, chain in enumerate(arms):
            a = (i + .5) / 8
            front = i in (0, 7)
            s = 1 if i < 4 else -1
            root = spot(r, b, (.17 * cos(a) + .015, .17 * sin(a), -.1))
            dx, lift, _ = pace(p + (0, .55, .2, .75, .3, .8, .1, .5)[i], .17, .13, .62) if not attack else (0, 0, 0)
            long = .68 + .05 * sin(i * .37)
            up = max(0, -k) if front else 0
            down = max(0, k) if front else 0

            def lie(u):
                # From the web over a knuckle to the ground, with a slow wave and a curl at the end.
                turn_ = a + (.035 * sin(p, i * .21 - u * .7)) * u + .055 * sin(i * .3) * u * u
                if front:
                    turn_ += s * (-.045 * down + .02 * up) * u
                q = long * (u - .12 * u ** 6) * (1 + .22 * down)
                foot = fat[min(seg, int(u * seg))] * .95
                over = root.z + .1 * math.sin(math.pi * min(1, u / .42)) - (root.z - foot) * min(1, u / .56) ** 1.7
                z = max(foot, over) if u < .56 else foot
                z += .075 * max(0, u - .82) / .18 * (1 + .5 * sin(p, i * .4)) + lift * math.sin(math.pi * min(1, u * 1.08)) * (.4 + u)
                x, y = root.x + q * cos(turn_) + dx * u, root.y + q * sin(turn_)
                if up:
                    # Reared like two snakes over the thing about to be crushed.
                    x2, y2 = root.x + .28 * u + .1 * math.sin(u * 3.6), root.y + s * (.1 + .17 * u)
                    z2 = root.z + .62 * math.sin(u * 1.9)
                    x, y, z = x + (x2 - x) * up, y + (y2 - y) * up, z + (z2 - z) * up
                return (x, y, z)
            trail(r, chain, lie)
        mouth = spot(r, gun, (0, 0, .36))
        way = (spot(r, gun, (0, 0, 1)) - spot(r, gun, O)).normalized()
        for i, n in enumerate(puffs):
            if attack:
                q = (p * 8 - 4) / 3.6
                on = 0 < q < 1
                q = max(0, min(1, q))
                far = (.12 + .07 * (i % 4)) * q ** .6
                spread = Vector((0, sin(i / 9), cos(i / 9))) * (.13 * q)
                r.pose(n, O, mouth + way * far + spread, (1.9 * (1 - q) + .15) if on else .001)
            else:
                q = (p + i / 9) % 1
                r.pose(n, O, mouth + way * (.02 + .07 * q) + Vector((.05 * sin(i * .3, q * .4) - .03 * q, .06 * sin(i * .37, q * .5), .16 * q)), max(.001, .95 * min(1, 7 * q) * (1 - q)))
    return r, pose


def glasshorn_serpent():
    sand, band, dark, belly, glass, core, amber, gum, fang, void = '#a06a3c', '#6a3d24', '#38231a', '#d3b983', '#9fd6d2', '#dffcf6', '#ffc040', '#7c2430', '#eadfbf', '#17100d'
    r = PatinaRig()
    r.portrait_yaw = -14
    r.shadow(.6, .36, -.08)
    n = 36
    gap = .052

    def girth(i):
        if i < 12:
            return .088 + .062 * math.sin(math.pi / 2 * i / 12) ** 1.4
        return .15 * (1 - ((i - 12) / (n - 11.4)) ** 1.25) + .009
    # A hood behind the head, then coils: keeled scales above, broad pale plates below.
    seg = []
    for i in range(n):
        b = r.bone(f's{i}')
        q, nx = girth(i), girth(min(n - 1, i + 1))
        wide = 1 + .75 * math.exp(-((i - 4.2) / 2.3) ** 2)
        flat = 1 - .2 * math.exp(-((i - 4.2) / 2.3) ** 2)
        col = band if i % 6 in (0, 1) else sand
        loft(r, b, [(gap * .95, 0, 0, q * .92 * wide, q * .92 * flat), (gap * .3, 0, 0, q * wide, q * flat), (-gap * .5, 0, 0, (q + nx) / 2 * wide, (q + nx) / 2 * flat), (-gap * 1.05, 0, 0, nx * .86 * wide, nx * .86 * flat)] + ([(-gap * 2.6, 0, 0, .003, .003)] if i == n - 1 else []), col, 2.1, 22, 2)
        if i < n - 2:
            loft(r, b, [(gap * 1.0, 0, -q * .3 * flat, q * .66 * wide, q * .72 * flat), (gap * .2, 0, -q * .32 * flat, q * .76 * wide, q * .76 * flat), (-gap * .62, 0, -q * .3 * flat, q * .68 * wide, q * .7 * flat)], belly, 2.6, 18, 2)
            scales = []
            rows = 9 if q > .07 else 5
            for j in range(rows):
                t = (j - (rows - 1) / 2) / ((rows - 1) / 2) * 1.35 + .1 * (i % 2)
                y, z = q * wide * math.sin(t), q * flat * math.cos(t)
                d = Vector((0, y / wide, z)).normalized()
                c = Vector((.018, y, z))
                scales.append(([c - d * .008 + Vector((.018, 0, 0)), c + d * .004, c + d * .011 - Vector((.04, 0, 0)), c + d * .007 - Vector((.066, 0, 0))], [(q * .1, .003), (q * .2, .007), (q * .17, .008), .001], (0, d.z, -d.y)))
            bundle(r, b, scales, dark if i % 6 in (0, 1) else (band if i % 6 in (2, 5) else '#b57f4c'), 6)
        if 4 < i < 31 and i % 2 == 0:
            h = (.06 + 1.05 * q) * (1.15 if i % 4 == 0 else .8)
            bundle(r, b, [([(.015, 0, q * .7), (-.012, 0, q + h * .5), (-.06, 0, q + h)], [(q * .36, q * .26), (q * .22, q * .17), .001])], glass, 5, 2, alpha=.62, smooth=False)
            bundle(r, b, [([(.01, 0, q * .8), (-.012, 0, q + h * .45), (-.042, 0, q + h * .8)], [q * .11, q * .07, .001])], core, 5, 2, glow=1.35)
        if 1 < i < 8:
            for s in SIDES:
                r.ball(b, (.0, s * q * wide * .55, q * flat * .86), (.02, .021, .01), amber if i == 4 else dark, **({'glow': 1.0} if i == 4 else {}))
        seg.append(b)
    h = r.bone('head', seg[0], (.045, 0, .025))
    # Viper's wedge: heavy jaw hinges, brows like chipped stone, pits before the eyes.
    loft(r, h, [(-.085, 0, .0, .085, .06), (-.02, 0, .012, .142, .082), (.06, 0, .018, .138, .082), (.14, 0, .008, .098, .064), (.22, 0, -.008, .074, .046), (.275, 0, -.022, .05, .03), (.292, 0, -.028, .022, .014)], sand, 2.3, 26)
    loft(r, h, [(-.05, 0, .05, .06, .045), (.04, 0, .07, .062, .038), (.13, 0, .055, .04, .026), (.22, 0, .028, .022, .014), (.26, 0, .012, .01, .006)], band, 2.1, 18)
    scutes = [([(x + .02, s * y, z - .012), (x, s * y, z + .004), (x - .03, s * y, z + .006), (x - .05, s * y, z)], [(.01, .004), (.02, .007), (.017, .007), .001], (0, 1, 0)) for x, y, z in ((.0, .085, .076), (-.04, .06, .08), (-.045, .11, .05), (.02, .12, .05), (.17, .04, .062), (.22, .03, .036)) for s in SIDES]
    bundle(r, h, scutes, dark, 7, 2)
    for s in SIDES:
        r.ball(h, (.112, s * .094, .034), (.04, .026, .03), void, (0, 0, s * 26))
        r.ball(h, (.122, s * .106, .034), (.031, .0185, .023), amber, (0, 0, s * 26), glow=1.9)
        r.ball(h, (.13, s * .1215, .034), (.0085, .0085, .021), void, (0, 0, s * 26))
        wire(r, h, [(.03, s * .125, .078), (.1, s * .118, .077), (.17, s * .078, .046), (.2, s * .062, .028)], .023, .01, dark)
        dots(r, h, [(.2, s * .078, .004, .0105), (.276, s * .024, -.004, .008)], 0, void)
        wire(r, h, [(-.04, s * .118, -.03), (.07, s * .134, -.034), (.17, s * .088, -.034), (.27, s * .046, -.044)], .016, .012, belly)
        # Horns blown rather than grown: clear outside, daylight locked in the middle.
        pts = [(-.02, s * .07, .06), (-.09, s * .125, .15), (-.15, s * .165, .28), (-.14, s * .17, .41), (-.07, s * .14, .52)]
        horn(r, h, pts, .052, glass, 7, .2, 5, 7, 1.7, alpha=.6, smooth=False)
        line = curve(pts, 5)
        bundle(r, h, [(line[1:-2], [.0195 * (1 - i / 20) + .001 for i in range(len(line) - 3)])], core, 6, glow=1.4)
        for q, tip, w in (((.03, s * .085, .075), (-.0, s * .15, .235), .028), ((-.07, s * .11, .03), (-.17, s * .215, .1), .028), ((-.06, s * .115, -.015), (-.15, s * .215, -.0), .022)):
            mid = Vector(q).lerp(Vector(tip), .5) + Vector((-.012, s * .012, .0))
            bundle(r, h, [([q, mid, tip], [w, w * .7, .001])], glass, 5, 2, alpha=.62, smooth=False)
            bundle(r, h, [([q, mid, Vector(tip) * .85 + Vector(q) * .15], [w * .34, w * .26, .001])], core, 5, glow=1.3)
        r.ring(h, (-.018, s * .068, .06), .05, .012, dark, (-s * 30, -28, 0))
    bundle(r, h, [([(.205 + .03 * i, s * (.066 - .013 * i), -.04), (.207 + .03 * i, s * (.064 - .013 * i), -.062)], [.007, .001]) for i in range(3) for s in SIDES] + [([(.1 + .03 * i, s * (.1 - .01 * i), -.035), (.1 + .03 * i, s * (.098 - .01 * i), -.058)], [.007, .001]) for i in range(3) for s in SIDES], fang, 5)
    fangs = []
    for s in SIDES:
        f = r.bone(f'fang{s}', h, (.225, s * .04, -.035))
        r.ball(f, O, (.02, .015, .016), gum)
        bundle(r, f, [([O, (.012, 0, -.055), (-.002, 0, -.105), (-.028, 0, -.145)], [.0165, .014, .0085, .001])], fang, 9, 4)
        fangs.append(f)
    loft(r, h, [(-.03, 0, -.03, .1, .02), (.08, 0, -.035, .1, .018), (.2, 0, -.034, .056, .014), (.26, 0, -.034, .03, .008)], gum, 2.4, 16)
    j = r.bone('jaw', h, (-.02, 0, -.038))
    loft(r, j, [(-.05, 0, -.006, .1, .03), (.04, 0, -.024, .122, .035), (.13, 0, -.024, .09, .028), (.22, 0, -.02, .056, .02), (.272, 0, -.014, .024, .011)], belly, 2.4, 22)
    loft(r, j, [(.0, 0, .008, .085, .008), (.12, 0, .003, .068, .008), (.22, 0, .0, .034, .006)], gum, 2.4, 14)
    bundle(r, j, [([(.1 + .035 * i, s * (.086 - .012 * i), -.002), (.098 + .035 * i, s * (.083 - .012 * i), .022)], [.0075, .001]) for i in range(5) for s in SIDES], fang, 5)
    tongue = []
    for i in range(3):
        t = r.bone(f'tongue{i}', tongue[-1] if tongue else j, (.2, 0, .012) if not i else (.05, 0, 0))
        bundle(r, t, [([(-.004, 0, 0), (.054, 0, 0)], [(.0105, .005), (.009, .004)], (0, 1, 0))] if i < 2 else [([(-.004, 0, 0), (.03, s * .012, .003), (.065, s * .032, .012)], [.0062, .005, .001]) for s in SIDES], void, 6, 2)
        tongue.append(t)

    def pose(p, attack):
        k = beat(p, (0, -.4, -.95, -1.1, .35, 1, .6, .12)) if attack else 0

        def line(u):
            # Neck drawn up into a hook over coils that travel along the ground.
            w = min(1, max(0, (u - .16) / .24))
            w = w * w * (3 - 2 * w)
            y = .235 * w * sin(p * (1 if not attack else 0), u * 1.75 + .05) * (1 - .3 * u)
            h_ = max(0, 1 - u / .33)
            x = .27 - .92 * u + .045 * sin(u * 3.2) * h_ + .15 * max(0, k) * h_ ** 2 - .13 * max(0, -k) * h_ ** 1.5
            z = girth(u * (n - 1)) * .98 + (.55 + .07 * max(0, -k) - .23 * max(0, k)) * h_ * h_ * (3 - 2 * h_)
            hook = math.sin(math.pi * h_) * h_ * 1.4
            return x - .11 * hook * (1 - .6 * max(0, k)), y + .03 * sin(p) * h_ * (not attack), z
        trail(r, seg, line)
        e = [math.degrees(q) for q in r.bones['s0'].rotation_euler]
        nod = beat(p, (8, 0, -12, -16, -4, 17, 14, 9)) if attack else 8 + 3 * sin(2 * p, .1)
        r.pose(h, (0, nod - e[1], 0 if attack else 7 * sin(p, -.05) - e[2] * .6))
        gape = beat(p, (6, 16, 36, 44, 46, 8, 4, 5)) if attack else 5 + 4 * max(0, sin(p, .15))
        r.pose(j, (0, gape, 0))
        for f in fangs:
            r.pose(f, (0, 62 - 1.55 * min(40, gape) if gape < 30 else 0, 0))
        flick = max(0, sin(p, .1)) ** 2 if not attack else beat(p, (0, 0, .3, .4, .2, 0, 0, 0))
        for i, t in enumerate(tongue):
            r.pose(t, (0, (14 * sin(4 * p, -.1 * i) - 5) * flick, 9 * sin(3 * p, -.1 * i) * flick), (-.12 * (1 - flick) if i == 0 else -.03 * (1 - flick), 0, 0))
    return r, pose


# id: (builder, cell px, world units that match the enemy's size in enemies.json, has attack animation)
ENEMIES = {
    'orc_raider': (orc_raider, 128, 1.55, True),
    'orc_shield': (orc_shield, 128, 1.6, True),
    'elf_skirmisher': (elf_skirmisher, 128, 1.5, True),
    'iron_sentinel': (iron_sentinel, 128, 1.7, True),
    'cinder_wisp': (cinder_wisp, 128, 1.35, True),
    'mossback_stagbeast': (mossback_stagbeast, 128, 1.85, True),
    'sporecap_mite': (sporecap_mite, 128, 0.95, True),
    'crab_hermit': (crab_hermit, 128, 1.4, True),
    'ticking_gull': (ticking_gull, 128, 1.65, False),
    'hollow_choir': (hollow_choir, 128, 1.5, True),
    'gasmoth_shepherd': (gasmoth_shepherd, 128, 1.75, False),
    'rust_leech': (rust_leech, 128, 1.3, True),
    'pale_ferryman': (pale_ferryman, 128, 1.75, True),
    'corpse': (corpse, 128, 1.45, True),
    'thornmantle_oktal': (thornmantle_oktal, 256, 2.3, True),
    'glasshorn_serpent': (glasshorn_serpent, 256, 2.0, True),
    'hollow_bellwether': (hollow_bellwether, 256, 2.05, True),
    'frostbound_stag_king': (frostbound_stag_king, 256, 2.45, True),
}

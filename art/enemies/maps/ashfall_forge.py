"""Ashfall Forge - occupational hazards."""
from carving import CarvedRig, eyes, mouth
from enemies import sin, cos, swing, INK
from bodies import waddle, quadruped, hop, scuttle, flap, bob, serpent

B, O, S = 'body', (0, 0, 0), (-1, 1)
IRON, STEEL, ASH = '#343343', '#8390a0', '#bab8ae'
GOLD, FIRE, HOT = '#ffb52e', '#ff5014', '#ffda46'
RED, PINK, WHITE, WOOD = '#e73531', '#ff9097', '#fff1cb', '#e7aa62'
ENEMIES = {}


def enemy(fn):
    name = fn.__name__
    ENEMIES[name] = (fn, 128, 1.0 if name in ('brickling', 'popcorn_beetle') else 1.6,
                     name not in ('furnace_pig', 'bellows_bat', 'smoke_squid', 'meteor_sheep'))
    return fn


def model(z, x=.32, y=.26):
    r = CarvedRig()
    r.shadow(x, y)
    r.bone('base')
    r.bone(B, 'base', (0, 0, z))
    return r


def pair(r, name, x, y, z, parent=B):
    return [r.bone(name+str(s), parent, (x, s*y, z)) for s in S]


def fire(r, parent, loc, size, angle=0):
    b = r.bone('fire'+str(len(r.bones)), parent, loc, (0, angle, 0))
    for i, (height, c) in enumerate([(1, FIRE), (.77, GOLD), (.68, HOT), (.89, FIRE), (.49, '#fff3b7')]):
        a = i*.382
        pts = [(size*(.15*cos(a)+.082*sin(u+i)-.29*u*u), size*(.19*sin(a)+.08*cos(u+i)), size*height*u)
               for u in (0, .17, .37, .61, .83, 1)]
        r.sweep(b, pts, [size*v for v in (.04,.15,.13,.076,.043,.001)], c, glow=1.55)

    def flare(p, k=0):
        r.pose(b, (13*cos(p), 12*sin(2*p), 0), scale=(1, 1, 1+.21*cos(3*p)+k))
    return flare


def puff(r, parent, loc, size, color=ASH):
    b = r.bone('puff'+str(len(r.bones)), parent, loc)
    for i in range(3):
        r.sweep(b, [(-size*(.32*i+.29*j),size*.51*sin(.23*j+.29*i),size*(.51*i+.42*j))
                    for j in range(6)], [size*w for w in (.21,.43,.48,.36,.25,.012)], color, alpha=.35)

    def drift(p, k=0):
        r.pose(b, (12*cos(p), -15+16*sin(p), 0), (0, 0, .035*sin(p)), 1+.23*cos(p)+k)
    return drift


def glare(r, b, x, y, z, a):
    eyes(r, b, x, y, z, a, HOT, None, 1.3)
    for s in S:
        r.sweep(b, [(x, s*(y-.74*a), z+.37*a), (x+.43*a,s*y,z+.79*a),
                    (x,s*(y+1.67*a),z+1.34*a)], [.09*a,.31*a,.013*a], IRON)


@enemy
def matchstick_man():
    r = model(.34, .24, .21)
    r.box(B, (0, 0, .16), (.165, .165, .46), WOOD)
    for j in range(7):
        r.sweep(B, [(.075, .021*(j-3), .044), (.085,.021*(j-3),.207),
                    (.079,.016*(j-3),.292+.032*sin(j*.29))],[.002,.006,.003], '#834630')
    r.box(B, (.102, 0, .1), (.012, .06, .3), '#c98842', outline=False)
    r.crag(B, (0, 0, .5), (.223, .221, .27), '#982821')
    eyes(r, B, .19, .1, .54, .082)
    mouth(r, B, (.212, 0, .4), .07, .07)
    burn = fire(r, B, (0, 0, .68), .5)
    arms = pair(r, 'arm', 0, .08, .23)
    feet = pair(r, 'leg', 0, .07, .34, 'base')
    for s, a, f in zip(S, arms, feet):
        r.path(a, [O, (0, s*.21, .07), (.05, s*.26, .3)], .055, .05, WOOD)
        r.ball(a, (.05, s*.26, .3), (.053,.052,.079), '#71342c')
        for i in range(-1, 3):
            y = s*(.25+.026*i)
            r.sweep(a, [(.05,y,.31),(.063,y,.381),(.1,y+.018*s,.419-.021*abs(i)),
                        (.125,y+.021*s,.385-.021*abs(i))],[.021,.016,.009,.001], '#663928')
        r.path(f, [O, (.06, s*.055, -.15), (0, s*.08, -.3)], .056, .052, WOOD)
        r.paw(f, (.05, s*.08, -.29), (.13, .072, .055), '#5a5870')

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose('base', loc=(-.22*hit, 0, 0), scale=1.3)
        r.pose(B, (5*sin(p)*still, 8+46*hit-24*back, 0), (0, 0, .045*abs(sin(p))*still))
        for s, a, f in zip(S, arms, feet):
            r.pose(a, (s*16*cos(2*p), s*35*sin(p)*still+40*hit, 0))
            r.pose(f, (0, s*46*sin(p)*still+s*24*abs(k), 0))
        burn(p, .15*hit)
    return r, r.animate(pose, .7, -14)


@enemy
def brickling():
    r = model(.26, .17, .25)
    r.boards(B, O, (.32, .56, .26), '#cf5736', bevel=.035)
    for y in (-.17, 0, .17):
        r.box(B, (0, y, .13), (.16, .095, .012), '#722f25', outline=False)
    glare(r, B, .155, .09, .018, .046)
    r.path(B, [(.163, -.084, -.085), (.163, 0, -.05), (.163, .084, -.085)], .016, .016, INK, outline=False)
    feet = pair(r, 'foot', 0, .14, .06, 'base')
    for s, f in zip(S, feet):
        r.paw(f, O, (.098, .075, .093), '#85342a')
        r.path(B, [(.16, s*.22, .13), (.16, s*.17, .05), (.16, s*.23, 0),
                   (.16, s*.2, -.09)], .014, .009, FIRE, glow=2, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, .045, .045, 9)
        r.pose('base', loc=(0, 0, .32*max(0, -k)), scale=(1+.3*k, 1+.1*k, 1-.46*k))
    return r, r.animate(pose, 1.55, -17)


@enemy
def popcorn_beetle():
    r = model(.15, .22, .2)
    step = scuttle(r, B, 3, .15, .19, .066, IRON, .019)
    r.shell(B, O, (.19, .15, .11), '#9e5019')
    r.mane(B, (.177, 0, .02), .108, '#673220')
    eyes(r, B, .252, .056, .054, .041)
    lids = pair(r, 'kernel', 0, .075, 0)
    for s, b in zip(S, lids):
        r.shell(b, (0, s*.042, .086), (.204, .093, .16), GOLD)
        r.ball(b, (0, 0, .112), (.19, .06, .146), FIRE, glow=1.5)
    pop = r.bone('pop', B, (0, 0, .145))
    for x, y, z in [(-.1, 0, .09), (0, -.061, .12), (.083, .024, .077), (0, .04, .17)]:
        r.crag(pop, (x, y, z), .103, WHITE, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p*2)
        r.pose(B, (6*sin(2*p), 0, 9*cos(p)), (0, 0, .02*sin(3*p)))
        for s, b in zip(S, lids):
            r.pose(b, (-s*(9+43*k+6*sin(2*p)), 0, 0))
        r.pose(pop, (0, 10*cos(p), 0), (0, 0, .059*k), 1+.4*k+.08*sin(2*p))
    return r, r.animate(pose, .55, -7)


@enemy
def ash_ostrich():
    r = model(.52)
    r.plume(B, O, (.303, .22, .216), STEEL)
    legs = pair(r, 'shin', 0, .1, 0)
    for s, b in zip(S, legs):
        r.path(b, [O, (-.095, 0, -.24), (.035, 0, -.476)], .049, .029, WOOD)
        r.paw(b, (.09, 0, -.48), (.13, .056, .041), GOLD)
        for i in range(3):
            r.ball(B, (-.12*i, s*.18, .024*i), (.17, .063, .095), ASH, (0, 17, 0))
        r.ball(B, (-.32, s*.065, .135), (.21, .064, .068), IRON, (0, 37, 0))
    n = r.bone('neck', B, (.17, 0, .02))
    r.path(n, [O, (.086, 0, .25), (.21, 0, .42)], .079, .054, ASH)
    r.capped(n, (.2, 0, .31), (.15, 0, .63), .2, .14, IRON)
    r.ring(n, (.2, 0, .31), .2, .029, STEEL)
    r.ring(n, (.17, 0, .49), .172, .015, GOLD, (0, 90, 0))
    dust = puff(r, n, (.04, 0, .31), .079)
    burn = fire(r, B, (-.44, 0, .23), .157, -58)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5*cos(p), 0, 0), (0, 0, .04*cos(2*p)))
        for s, b in zip(S, legs):
            r.pose(b, (0, s*44*sin(p), 0), (0, 0, .08*max(0, s*cos(p))))
        r.pose(n, (0, 9*sin(2*p)+61*k, 0))
        dust(p)
        burn(p)
    return r, r.animate(pose, .8, 14)


@enemy
def furnace_pig():
    r = model(.7, .23, .15)
    r.scales(B, O, (.426, .33, .328), PINK)
    wings = pair(r, 'wing', -.085, .2, .18)
    for s, w in zip(S, wings):
        r.fin(w, [(0, 0), (.09, .19*s), (.05, .34*s), (-.06, .266*s),
                    (-.165, .31*s), (-.143, .17*s), (-.22, .14*s)], .036, '#9e334c')
        r.path(w, [O, (.09, .19*s, 0), (.05, .34*s, 0)], .026, .012, IRON)
        r.sweep(B, [(.237,.142*s,.153),(.235,.207*s,.25),(.186,.277*s,.329),
                    (.104,.333*s,.36)], [.058,(.081,.059),(.055,.041),.002], RED, across=(1,0,0))
        r.sweep(B, [(.42,.134*s,-.067),(.496,.165*s,-.04),(.503,.19*s,.064)],
                [.038,.026,.002], WHITE)
        for x in (-.21, .21):
            r.ball(B, (x, s*.16, -.25), (.071, .068, .11), IRON)
        r.ball(B, (0, .303*s, -.051), (.153, .038, .153), FIRE, glow=1.6)
        r.ring(B, (0, s*.327, -.051), .146, .028, IRON, (90, 0, 0))
        for x in (-.066, 0, .066):
            r.box(B, (x, s*.349, -.051), (.026, .025, .24), IRON, outline=False)
    eyes(r, B, .362, .136, .11, .057)
    r.muzzle(B, (.43, 0, -.013), (.099, .161, .11), '#ed586a')
    flames = []
    for s in S:
        r.ball(B, (.516, s*.064, 0), .039, INK)
        flames.append(fire(r, B, (.522, s*.064, 0), .195, 126))
    r.ring(B, (-.465, 0, .09), .078, .025, PINK, (90, 0, 0))
    smoke = puff(r, B, (-.53, 0, .14), .062)

    def pose(p, attack):
        bob(r, B, p)
        flap(r, wings, p, 48, 14)
        for s, f in zip(S, flames):
            f(p+s*.09, .65*max(0, sin(p)))
        smoke(p)
    return r, r.animate(pose, 1.2, -6)


@enemy
def chili_lizard():
    r = model(.32)
    r.scales(B, O, (.34, .18, .19), RED, (0, -26, 0), metal=.17)
    tail = r.bone('tip', B, (-.19, 0, -.085))
    r.tendril(tail, [O, (-.21, 0, -.048), (-.4, 0, .04), (-.46, 0, .17)], .129, .006, RED)
    h = r.bone('pepper', B, (.17, 0, .14))
    r.mane(h, (.068, 0, .05), (.237, .208, .191), RED)
    r.ball(h, (0, 0, .21), (.143, .137, .055), '#65b634')
    r.path(h, [(0, 0, .22), (-.066, 0, .36), (-.18, 0, .39)], .056, .025, '#73be36')
    eyes(r, h, .175, .155, .105, .086, HOT)
    jaw = r.bone('jaw', h, (.064, 0, -.043))
    r.ball(jaw, (.1, 0, -.037), (.173, .16, .055), '#ff7943')
    r.path(jaw, [(.17, 0, 0), (.35, 0, -.03), (.42, 0, .02)], .041, .019, PINK)
    steam = puff(r, jaw, (.42, 0, .06), .05, WHITE)
    legs = pair(r, 'leg', -.076, .132, 0)
    for s, b in zip(S, legs):
        r.ball(h, (.19, s*.207, .008), (.035, .031, .057), '#65deff')
        r.path(B, [(.12, .13*s, .06), (.02, .25*s, 0), (.16, .28*s, -.042)], .043, .033, RED)
        r.path(b, [O, (.113, .06*s, -.105), (-.02, .062*s, -.28)], .082, .041, RED)
        r.paw(b, (.06, .062*s, -.28), (.146, .056, .04), GOLD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5*cos(p), 0, 0), (.12*k, 0, .033*abs(sin(p))))
        for s, b in zip(S, legs):
            r.pose(b, (0, 39*s*sin(p), 0))
        r.pose(tail, (0, 14*cos(p), 32*sin(p)))
        r.pose(h, (0, 19*k+5*sin(2*p), 0))
        r.pose(jaw, (0, 15-15*k+5*cos(2*p), 0))
        steam(p)
    return r, r.animate(pose, .72, 11)


@enemy
def fuse_snake():
    r = model(.105, .49, .21)
    rope = [r.bone('braid'+str(i), B) for i in range(13)]
    for i, b in enumerate(rope):
        r.ball(b, (0, 0, .14*max(0, 1-i/3)), (.11, .103, .096), ASH if i%2 else STEEL, (0, 0, 36))
        r.ring(b, (0, 0, .14*max(0, 1-i/3)), .092, .019, WHITE, (0, 69, 26*(-1)**i), outline=False)
    h = r.bone('bomb', rope[0], (0, 0, .16))
    r.casing(h, (0, 0, .092), .232, IRON, metal=.35)
    r.capped(h, (0, 0, .29), (0, 0, .37), .092, .092, GOLD)
    glare(r, h, .196, .103, .13, .065)
    for s in S:
        r.cone(h, (.19, .092*s, .031), (.212, .088*s, -.102), .044, 0, WHITE)
    burn = fire(r, rope[-1], (-.055, 0, .04), .28, -41)

    def pose(p, attack):
        k = swing(p) if attack else 0
        serpent(r, rope, p, .86, .136, 1)
        hit, back = max(0, k), max(0, -k)
        # The front of the rope rears up with the bomb, then throws it forward.
        for i in range(5):
            u = 1-i/5
            bone = r.bones[rope[i]].location
            bone.z += .2*back*u+.05*hit*u
            bone.x += (.17*hit-.08*back)*u
        r.pose(h, (0, -34*back+30*hit, 0), (.05*hit, 0, .024*cos(p)*(1-abs(k))), 1+.08*hit)
        burn(p, .7*hit)
    return r, r.animate(pose, 1, 17)


@enemy
def budget_phoenix():
    r = model(.393)
    r.plume(B, O, (.287, .232, .26), '#e97727')
    n = r.bone('pride', B, (.161, 0, .07))
    r.cone(n, O, (.084, 0, .315), .163, .115, GOLD)
    r.mane(n, (.084, 0, .31), .166, GOLD)
    eyes(r, n, .206, .084, .331, .055)
    r.cone(n, (.212, 0, .277), (.39, 0, .253), .078, 0, WOOD)
    r.ball(n, (.214, 0, .18), (.055, .052, .09), RED)
    for i in range(3):
        r.ball(n, (.16-i*.085, 0, .48-i*.024), (.059, .048, .098), RED, (0, -24, 0))
    wings = pair(r, 'wing', 0, .165, .093)
    feet = pair(r, 'foot', 0, .094, .04, 'root')
    flames = []
    for s, w, f in zip(S, wings, feet):
        for i in range(3):
            r.ball(w, (-i*.086, s*(.12+.032*i), 0), (.084, .163, .049), GOLD, (0, 0, -22*s))
        r.limb(f, O, (0, 0, .19), .032, .046, GOLD)
        r.paw(f, (.051, 0, 0), (.12, .052, .035), GOLD)
        r.ball(B, (-.26, .081*s, .122), (.23, .066, .075), RED, (0, 47, 0))
        flames.append(fire(r, B, (-.346, .08*s, .26), .265, -43))
    tag = r.bone('tag', feet[0], (0, -.083, .13), (0, 0, 34))
    r.box(tag, (-.095, 0, -.029), (.25, .04, .156), WHITE)
    r.ball(tag, (0, -.02, 0), .017, INK)
    for x in (-.122, -.082, -.05):
        r.box(tag, (x, -.024, -.035), (.015, .01, .077), IRON, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k)
        flap(r, wings, 2*p, 54)
        r.pose(n, (0, -9+10*sin(2*p)+87*k, 0))
        r.pose(tag, (0, 29*cos(p), 0))
        for i, f in enumerate(flames):
            f(p+i*.22)
    return r, r.animate(pose, .8, 4)


@enemy
def tongs_scorpion():
    r = model(.18, .41, .32)
    step = scuttle(r, B, 4, .18, .325, .135, STEEL)
    r.shell(B, O, (.325, .19, .135), IRON)
    glare(r, B, .26, .089, .045, .059)
    claws = r.bone('pincers', B, (.12, 0, 0))
    for s in S:
        r.limb(claws, O, (.106, .295*s, .077), .053, .048, IRON)
        for t in S:
            r.path(claws, [(.027, (.286+t*.065)*s, .06), (.195, .254*s, .094),
                           (.304, (.21-t*.055)*s, .117), (.38, .165*s, .14)], .028, .021, STEEL)
        r.ball(claws, (.195, .254*s, .11), .046, GOLD)
    r.path(claws, [(.39+.153*cos(i/12), .159*sin(i/12), .147) for i in range(-4, 5)],
           .042, .042, FIRE, glow=1.7, outline=False)
    tail = r.bone('hammer', B, (-.204, 0, .049))
    for i, pt in enumerate([(-.111, 0, .061), (-.19, 0, .19), (-.18, 0, .331),
                            (-.093, 0, .448), (.047, 0, .498)]):
        r.ball(tail, pt, .099-i*.006, STEEL if i%2 else IRON)
    r.limb(tail, (.047, 0, .498), (.273, 0, .498), .047, .044, WOOD)
    r.bind(tail, (.283, 0, .498), (.169, .203, .314), IRON)
    for s in S:
        r.box(tail, (.283, 0, .498+s*.135), (.191, .221, .059), STEEL)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p, k)
        r.pose(tail, (0, 7*sin(p)+58*k, 5*cos(p)))
        r.pose(claws, (7*cos(p), -13*k, 0), (.069*k, 0, .023*sin(2*p)))
    return r, r.animate(pose, 1, 10)


@enemy
def bellows_bat():
    r = model(.7, .206, .15)
    r.mane(B, O, (.208, .18, .236), '#70362e')
    wings = pair(r, 'bellows', 0, .127, .05)
    for s, w in zip(S, wings):
        r.horn(B, (0, .1*s, .11), (-.056, .233*s, .39), .114, .012, IRON)
        r.cone(B, (.052, .111*s, .132), (.016, .216*s, .34), .066, .006, PINK)
        for i in range(5):
            r.box(w, (-.023*i, s*(.058+.091*i), 0), (.24+.045*i, .117, .067),
                  '#bd5939' if i%2 else '#783528', (s*31*(-1)**i, 0, 0))
        for t in S:
            r.limb(w, (.108*t, 0, .032), (-.09+.22*t, s*.476, .032), .027, .035, WOOD)
        r.limb(w, (-.31, s*.476, 0), (.13, s*.476, 0), .032, .032, GOLD)
    eyes(r, B, .162, .101, .081, .069)
    r.capped(B, (.144, 0, -.031), (.388, 0, -.093), .112, .056, GOLD, metal=.28)
    r.ring(B, (.385, 0, -.093), .059, .021, WOOD, (0, 90, 0))
    r.ball(B, (.392, 0, -.093), .044, INK)
    sparks = r.bone('breath', B, (.39, 0, -.09))
    for i in range(4):
        r.ball(sparks, (.05+i*.056, .041*(-1)**i, -.024*i), .032-.004*i, FIRE if i%2 else HOT, glow=2)

    def pose(p, attack):
        bob(r, B, p)
        flap(r, wings, p, 43)
        r.pose(sparks, (0, 13*cos(p), 0), scale=.66+.5*cos(p))
    return r, r.animate(pose, .7, -18)


@enemy
def hopping_anvil():
    r = model(.42)
    green = '#83bb35'
    r.crag(B, (-.116, 0, -.107), (.223, .135, .12), green, (0, -26, 0))
    r.limb(B, (-.241, 0, -.173), (.039, 0, -.351), .084, .058, green)
    for i in range(-1, 2):
        r.limb(B, (.033, 0, -.355), (.288-.062*abs(i), .151*i, -.374), .055, .043, '#b8d94c')
    r.box(B, O, (.49, .405, .099), IRON)
    r.fluted(B, [(.208, .03), (.116, .14), (.24, .26)], IRON, n=8)
    r.bind(B, (-.06, 0, .282), (.651, .365, .171), IRON)
    r.box(B, (-.06, 0, .372), (.67, .378, .047), STEEL)
    r.horn(B, (.23, 0, .268), (.616, 0, .32), .155, .009, STEEL)
    glare(r, B, .315, .126, .342, .069)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r, 'base', p, .09 if attack else .165)
        r.pose(B, (7*cos(p), 0, 0), (0, 0, .284*max(0, -k)-.101*max(0, k)),
               (1+.15*k, 1+.15*k, 1-.24*k))
    return r, r.animate(pose, 1.6, 10)


@enemy
def soot_sweeper():
    r = model(.256)
    step = scuttle(r, B, 4, .256, .37, .168, GOLD, .03)

    def brush(b, size):
        r.fur(b, O, size*.89, '#4d4b5c')
        for i in range(12):
            r.box(b, O, (size*1.94, size*.19, size*.62), (ASH, '#6a6877', '#4d4b5c')[i%3],
                  (0, 23*(-1)**i, 15*i), outline=False)
    brush(B, .287)
    eyes(r, B, .237, .11, .069, .081, HOT, INK, 1)
    r.fluted(B, [(.208, .211), (.211, .246), (.132, .247), (.165, .46)], '#54526a')
    r.capped(B, (0, 0, .253), (0, 0, .325), .142, .15, RED)
    r.box(B, (.15, 0, .29), (.03, .09, .07), GOLD)
    r.ring(B, (0, 0, .235), .205, .02, '#8583a0')
    arms = pair(r, 'rod', 0, .133, 0)
    for s, a in zip(S, arms):
        r.path(a, [O, (.072, .219*s, .224), (.292, .21*s, .091)], .036, .03, GOLD)
        brush(r.bone('brush'+a, a, (.292, .21*s, .091)), .157)
    dust = [r.bone('dust'+str(i), B, (-.24-.043*i, .134*(-1)**i, 0)) for i in range(5)]
    for b in dust:
        r.ball(b, O, .06, ASH, alpha=.7)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p, k)
        r.pose(B, (6*sin(p), 0, 0))
        for s, a in zip(S, arms):
            r.pose(a, (0, 16*s*sin(2*p)+24*k, -s*26*k), (.138*k, 0, 0))
            r.pose('brush'+a, (0, 0, 360*p*s))
        for i, b in enumerate(dust):
            u = p+i*.2
            fall = .5-.5*cos(u)
            r.pose(b, loc=(-.1*fall, 0, -.239*fall), scale=.01+.99*max(0, sin(u)))
    return r, r.animate(pose, .78, -10)


@enemy
def glass_dancer():
    r = model(.4, .212, .19)
    glass, edge = '#11504b', '#68eaca'
    r.pleats(B, [(.318, -.09), (.097, .127), (.164, .345)], glass, n=9, metal=.36)
    core = r.bone('core', B, (.102, 0, .247))
    r.ball(core, O, (.059, .082, .118), FIRE, glow=1.6)
    r.crag(B, (0, 0, .477), (.133, .127, .167), glass, metal=.32)
    eyes(r, B, .112, .066, .492, .042, HOT, None, 1.7)
    for i in range(9):
        x, y = cos(i/9), sin(i/9)
        r.limb(B, (.145*x, .145*y, .086), (.326*x, .326*y, -.104-.072*(i%2)),
               .023, .048, edge, alpha=.8)
    arms = pair(r, 'bolt', 0, .104, .31)
    for s, a in zip(S, arms):
        r.limb(B, (0, s*.071, 0), (.073*s, s*.052, -.359), .059, .034, glass)
        r.ball(B, (.073*s, s*.052, -.359), (.079, .044, .042), edge)
        r.shroud(a, [(0, 0), (.152, .19), (.045, .18), (.32, .456), (.184, .221),
                    (.274, .231), (.084, 0)], .064, edge, rot=(90, 0, s*90))
        r.path(a, [(0, .179*s, .205), (0, .34*s, .214), (0, .44*s, .315)], .031, .005, edge)
        r.cone(B, (0, .068*s, .573), (-.116, .155*s, .772), .066, 0, edge)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose(B, (6*sin(p)*still, 12*hit, 360*p+(60*k if attack else 0)), (.12*hit, 0, .054*abs(sin(p))*still-.07*back), (1, 1, 1-.08*back))
        r.pose(core, scale=1+.7*hit)
        for s, a in zip(S, arms):
            # Folded in front of the chest, then both blades flung wide.
            r.pose(a, ((-s*24+24*cos(p))*still+s*34*back-s*74*hit, 0, 14*sin(p)*still-s*40*back), (.05*back, 0, .02*hit), 1+.38*hit-.1*back)
    return r, r.animate(pose, .6, -13)


@enemy
def smoke_squid():
    r = model(.706, .19, .145)
    r.scales(B, (-.038, 0, .098), (.29, .27, .4), '#c3cad6', (0, -19, 0), alpha=.4)
    r.ball(B, (-.01, 0, .02), (.215, .215, .24), '#6d6b85')
    r.cone(B, (-.05, 0, .2), (-.22, 0, .58), .185, .02, '#6d6b85')
    for s in S:
        r.fin(B, [(-.12, .3), (-.42, .24), (-.3, .52), (-.2, .56)], .045, '#8f8dab', (0, .0, 0), (90, 0, s*62))
        r.ball(B, (-.04, s*.19, -.02), (.07, .04, .08), FIRE, glow=1.5, outline=False)
    r.ball(B, (-.2, 0, .02), (.05, .11, .12), FIRE, glow=1.5, outline=False)
    for i in range(5):
        r.ball(B, (-.116+.09*cos(i/5), .129*sin(i/5), .208+.116*cos(i/5)),
               .15, '#a9afbd', alpha=.4)
    glare(r, B, .188, .107, .042, .077)
    arms = []
    for i in range(7):
        x, y = cos(i/7), sin(i/7)
        a = r.bone('curl'+str(i), B, (.133*x, .133*y, -.094))
        arms.append(a)
        r.path(a, [O, (.09*x-.02, .11*y, -.13), (.12*x-.08, .16*y, -.29), (.17*x-.17, .22*y, -.42), (.24*x-.21, .28*y, -.5)], .07, .022, '#7d7b97')
        for j in range(3):
            r.ball(a, ((.12+.03*j)*x-.1-.05*j, (.16+.04*j)*y, -.28-.1*j), .055+.012*j, ASH, alpha=.4)

    def pose(p, attack):
        beat = sin(p)
        r.pose(B, (4*sin(p), 9*cos(p), 0), (0, .025*cos(p), .08*cos(p)), (1+.11*beat, 1+.11*beat, 1-.13*beat))
        for i, a in enumerate(arms):
            r.pose(a, (sin(i/7)*-22*beat+9*cos(p+i/7), cos(i/7)*22*beat+16*sin(p+i/7), 0))
    return r, r.animate(pose, 1.2, -14)


@enemy
def geyser_frog():
    r = model(.207)
    orange = '#f98327'
    r.crag(B, O, (.382, .324, .194), orange)
    r.ball(B, (.196, 0, -.056), (.26, .321, .119), WHITE)
    r.scales(B, (.19, 0, .043), (.272, .33, .125), orange)
    mouth(r, B, (.427, 0, 0), .22, .038)
    for s in S:
        r.ball(B, (.239, .201*s, .15), .132, orange)
        r.crag(B, (-.174, s*.298, -.02), (.226, .126, .148), orange)
        r.limb(B, (-.302, s*.326, -.083), (.006, s*.395, -.17), .079, .037, WHITE)
        r.limb(B, (.154, .253*s, .01), (.264, s*.327, -.169), .052, .043, orange)
        for i in range(3):
            r.ball(B, (-.28+.116*i, s*.307, .076+.02*i), .052, WHITE)
    eyes(r, B, .321, .2, .195, .095)
    r.fluted(B, [(.218, .103), (.129, .23), (.169, .285)], WHITE, (-.145, 0, 0), n=9)
    r.ball(B, (-.145, 0, .283), (.119, .119, .019), IRON)
    steam = puff(r, B, (-.145, 0, .325), .113, WHITE)
    tongue = r.bone('lash', B, (.427, 0, 0))
    r.limb(tongue, O, (.493, 0, .028), .031, .062, '#ef4364')

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r, 'base', p, .027 if attack else .259, .05*k)
        r.pose(tongue, (0, 11*sin(p), 0), scale=(.044+.947*max(0, k), 1, 1))
        steam(p, .38-.39*cos(p))
    return r, r.animate(pose, 1.1, 5)


@enemy
def granny_oven():
    r = model(.462)
    r.bind(B, O, (.522, .61, .552), WHITE, bevel=.062)
    r.box(B, (0, 0, .282), (.562, .661, .064), IRON)
    r.box(B, (.266, 0, -.048), (.029, .519, .336), IRON)
    r.box(B, (.287, 0, -.048), (.027, .439, .26), FIRE, glow=1.5)
    for i in range(-1, 2):
        r.ball(B, (.312, .128*i, -.073), (.059, .064, .093), GOLD)
        r.box(B, (.364, .128*i, -.04), (.013, .079, .02), WHITE, (28, 0, 0), outline=False)
    door = r.bone('door', B, (.326, 0, -.206))
    r.bind(door, (0, 0, .151), (.069, .513, .312), IRON, bevel=.036)
    r.box(door, (.039, 0, .137), (.021, .39, .186), '#922d20')
    r.limb(door, (.069, -.161, .261), (.069, .161, .261), .024, .024, GOLD)
    eyes(r, B, .266, .136, .191, .067)
    r.ball(B, (-.021, 0, .324), (.27, .317, .137), RED)
    for i in range(7):
        r.ball(B, (.214*cos(i/7), .255*sin(i/7), .398), .033, WHITE, outline=False)
    feet = pair(r, 'paw', 0, .209, .061, 'root')
    hands = pair(r, 'mitt', 0, .306, .094)
    for s, f, a in zip(S, feet, hands):
        r.ball(B, (-.184, .069+s*.059, .458), (.076, .071, .139), RED, (-s*46, -26, 0))
        r.path(f, [O, (-.077, .058*s, .095), (0, 0, .191)], .053, .071, GOLD)
        for i in range(-1, 2):
            r.ball(f, (.051, i*.052, 0), (.094, .046, .061), WOOD)
        r.limb(a, O, (.084, .142*s, -.137), .043, .048, IRON)
        r.ball(a, (.145, .153*s, -.19), (.124, .079, .108), RED)
        r.ball(a, (.202, .153*s, -.105), .059, RED)
        for x in (0, .055):
            r.ring(a, (.019+x, .135*s, -.106), .078, .019, WHITE, (0, 130, 0))

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=10)
        r.pose(door, (0, 11+7*sin(2*p)+81*max(0, -k), 0))
        for s, a in zip(S, hands):
            r.pose(a, (s*24*k, s*27*sin(p)-34*k, 0))
    return r, r.animate(pose, 1.3, -16)


@enemy
def candle_centaur():
    r = model(.329)
    wax = '#ffdb91'
    gallop = quadruped(r, B, .206, .129, .329, .07, WHITE, wax)
    r.ball(B, O, (.38, .235, .2), WHITE)
    r.capped(B, (.201, 0, 0), (.193, 0, .371), .135, .165, WHITE)
    r.cone(B, (.193, 0, .335), (.193, 0, .573), .15, .152, wax)
    r.ring(B, (.193, 0, .563), .138, .028, WHITE)
    eyes(r, B, .32, .072, .46, .05, INK, None)
    for i in range(6):
        r.limb(B, (.193+.129*cos(i/6), .129*sin(i/6), .558),
               (.193+.133*cos(i/6), .133*sin(i/6), .508-.042*(i%3)), .024, .031, WHITE)
    r.limb(B, (.193, 0, .56), (.193, 0, .649), .017, .017, INK)
    wick = fire(r, B, (.193, 0, .6), .215)
    tail = r.bone('wick', B, (-.3, 0, .045))
    r.tendril(tail, [O, (-.113, 0, .062), (-.174, 0, .19)], .048, .022, wax)
    tip = fire(r, tail, (-.174, 0, .176), .211, -21)
    grip = r.bone('grip', B, (.19, -.12, .31))
    lance = r.bone('lance', grip, (.041, -.13, -.102))
    r.cone(lance, (-.36, 0, 0), (.473, 0, 0), .034, .056, wax)
    r.cone(lance, (.372, 0, 0), (.503, 0, 0), .083, 0, WHITE)
    r.capped(lance, (.064, 0, 0), (.133, 0, 0), .103, .034, GOLD)
    for s in S:
        b, x, y, z = (grip, .19, -.12, .31) if s < 0 else (B, 0, 0, 0)
        r.limb(b, (.19-x, s*.12-y, .31-z), (.232-x, s*.24-y, .2-z), .066, .056, WHITE)
        r.ball(b, (.241-x, s*.248-y, .206-z), .078, wax)
    plates = pair(r, 'drip', -.061, .165, .06)
    for a in plates:
        for i in range(3):
            r.ball(a, (-.109+i*.115, 0, 0), (.071, .041, .116-i*.019), wax)

    def pose(p, attack):
        k = swing(p) if attack else 0
        gallop(p, 32)
        r.pose(B, (4*cos(p), 6*sin(2*p)*(1-abs(k))+13*k, 0), (.05*k, 0, .046*abs(sin(p))))
        hit, back = max(0, k), max(0, -k)
        r.pose(grip, (0, 0, 0), (.2*hit-.16*back, 0, .02*back))
        r.pose(lance, (0, -13+5*cos(2*p)*(1-abs(k))+4*hit+14*back, 0))
        r.pose(tail, (0, 17*sin(p), 18*cos(p)))
        for s, a in zip(S, plates):
            r.pose(a, loc=(0, 0, .044*s*cos(p)))
        wick(p)
        tip(p+.2)
    return r, r.animate(pose, 1.12, 9)


@enemy
def coal_camel():
    r = model(.435, .41, .232)
    fur = '#b98d62'
    trot = quadruped(r, B, .236, .128, .435, .068, fur, IRON)
    r.fur(B, (-.05, 0, 0), (.399, .209, .185), fur)
    n = r.bone('neck', B, (.225, 0, .009))
    r.path(n, [O, (.132, 0, .135), (.201, 0, .443)], .103, .077, fur)
    r.mane(n, (.247, 0, .448), (.178, .138, .128), fur)
    r.muzzle(n, (.378, 0, .413), (.136, .134, .088), '#f0cf9c')
    chin = r.bone('chew', n, (.303, 0, .362))
    r.ball(chin, (.057, 0, 0), (.129, .109, .057), '#f0cf9c')
    ember = r.bone('spit', n, (.455, 0, .376))
    r.ball(ember, O, .1, FIRE, glow=1.8, outline=False)
    r.ball(ember, (.05, 0, .01), .065, HOT, glow=2, outline=False)
    r.cone(ember, (-.03, 0, 0), (-.24, 0, -.02), .085, .004, GOLD, glow=1.5, outline=False)
    eyes(r, n, .332, .128, .498, .043)
    for s in S:
        r.ball(n, (.292, s*.107, .543), (.066, .05, .026), fur)
        r.ball(n, (.144, .086*s, .548), (.048, .046, .092), WOOD, (0, -38, 0))
        r.limb(B, (-.327, .174*s, .014), (.219, .174*s, .014), .028, .028, RED)
        for i in range(4):
            x = -.269+.148*i
            r.cone(B, (x, .205*s, .025), (x, .214*s, -.117), .015, .046, GOLD if i%2 else RED)
    fires, fumes = [], []
    for x in (-.244, .077):
        r.fluted(B, [(.117, .109), (.164, .262)], IRON, (x, 0, 0), n=10)
        r.ring(B, (x, 0, .256), .164, .02, STEEL)
        r.ball(B, (x, 0, .27), (.165, .165, .1), FIRE, glow=1.7)
        for i in range(5):
            r.box(B, (x+.091*cos(i/5), .093*sin(i/5), .308), (.085, .084, .09), IRON, (21, 17, 72*i))
        fires.append(fire(r, B, (x, 0, .308), .233, -18))
        fumes.append(puff(r, B, (x-.064, 0, .478), .071, STEEL))

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 19)
        r.pose(B, (6*sin(p), 0, 0), (0, 0, .03*abs(sin(p))))
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose(n, (0, 6*cos(p)*still-30*back+26*hit, 0))
        r.pose(chin, (0, (9+8*sin(2*p))*still+4*back+36*hit, 0), (0, .025*cos(2*p)*still, 0))
        r.pose(ember, (0, -26*hit, 0), (.2*hit, 0, .04*hit), .02+1.1*hit)
        for i in range(2):
            fires[i](p+i*.21)
            fumes[i](p+i*.36)
    return r, r.animate(pose, 1.4, 14)


@enemy
def meteor_sheep():
    r = model(.739, .201, .138)
    r.fur(B, O, (.302, .235, .222), FIRE, glow=1.2)
    wool = []
    for i in range(7):
        y, z = .17*cos(i/7), .17*sin(i/7)
        b = r.bone('curl'+str(i), B, (0, y, z))
        wool.append(b)
        r.ball(b, O, (.229, .131, .13), GOLD if i%2 else FIRE, glow=1.1, outline=False)
        r.cone(b, (-.107, 0, 0), (-.52+.103*cos(i/7), .052*cos(i/7), .073*sin(i/7)),
               .131, .006, FIRE, glow=1.5, outline=False)
        r.ball(b, (-.496, 0, 0), .104, IRON, alpha=.72)
        r.ball(b, (-.674, 0, 0), .029, HOT, glow=2)
    r.mane(B, (.257, 0, .018), (.178, .193, .191), IRON)
    r.muzzle(B, (.371, 0, -.064), (.115, .141, .099), INK)
    for s in S:
        r.ball(B, (.231, s*.205, .085), (.066, .12, .056), IRON, (-s*24, 0, 0))
        r.path(B, [(.398, s*.045, .082), (.414, s*.084, .063), (.383, s*.132, .083)],
               .014, .014, WHITE, outline=False)
        for t in S:
            r.limb(B, (.132*t, s*.144, -.114), (.343*t, s*.202, -.253), .054, .05, INK)
        r.paw(B, (.246, .068*s, .179), .108, WHITE)

    def pose(p, attack):
        r.pose(B, (9*cos(p), 19+6*sin(p), 0), (0, 0, .071*sin(p)))
        for i, b in enumerate(wool):
            r.pose(b, (0, 7*sin(p+i/7), 0), scale=(1+.193*sin(2*p+i/7), 1, 1))
    return r, r.animate(pose, .8, 11)


@enemy
def volcano_tortoise():
    r = model(.186, .437, .325)
    walk = quadruped(r, B, .232, .221, .186, .083, STEEL, ASH)
    r.shell(B, O, (.447, .344, .15), ASH)
    r.fluted(B, [(.394, .032), (.417, .126), (.316, .241), (.179, .478),
                (.203, .546)], '#564b50', (-.052, 0, 0), n=10)
    r.ring(B, (-.052, 0, .54), .186, .035, IRON, n=10)
    r.ball(B, (-.052, 0, .537), (.167, .167, .038), FIRE, glow=2)
    for i in range(7):
        pts = [(-.052+d*cos(i/7+a), d*sin(i/7+a), z)
               for d, a, z in [(.174, 0, .56), (.212, 0, .415), (.267, .046, .331),
                               (.312, .018, .241), (.409, .044, .124)]]
        r.path(B, pts, .027, .011, FIRE, glow=1.6, outline=False)
    h = r.bone('head', B, (.296, 0, 0))
    r.scales(h, (.145, 0, .027), (.193, .162, .146), STEEL)
    r.ball(h, (.223, 0, -.024), (.126, .151, .076), ASH)
    eyes(r, h, .247, .107, .087, .054)
    for s in S:
        r.ball(h, (.242, s*.104, .12), (.071, .072, .034), STEEL)
    smoke = puff(r, B, (-.052, 0, .615), .102, STEEL)
    jets = [fire(r, B, (-.052+.072*i, 0, .539), .186, i*29) for i in range(-1, 2)]

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p, 14)
        r.pose(B, (5*sin(p), 3*k, 0), (0, 0, .021*abs(cos(p))-.043*k))
        r.pose(h, (0, 5*cos(p), 8*sin(p)), (-.084*max(0, k), 0, 0))
        smoke(p, .64*max(0, k))
        for i, f in enumerate(jets):
            f(p+i*.19, -.57+2.42*max(0, k))
    return r, r.animate(pose, 1.6, 8)


@enemy
def kiln_bear():
    r = model(.42, .349, .316)
    clay, brick = '#bc5535', '#e77d46'
    r.crag(B, O, (.296, .331, .366), '#792e28')
    for j, (z, radius) in enumerate([(-.18, .24), (-.069, .276), (.047, .274), (.159, .242), (.257, .175)]):
        for i in range(10):
            a = (i+.5*(j%2))/10
            r.box(B, (radius*cos(a), radius*sin(a), z), (.098, .614*radius, .105),
                  brick if (i+j)%3 else clay, (0, 0, 360*a), outline=False)
    r.box(B, (.308, 0, -.102), (.089, .374, .241), IRON)
    r.ball(B, (.308, 0, .008), (.066, .187, .17), IRON)
    r.ball(B, (.36, 0, -.018), (.034, .147, .144), FIRE, glow=1.8)
    r.box(B, (.356, 0, -.111), (.047, .291, .16), FIRE, glow=1.6, outline=False)
    for i in range(3):
        r.box(B, (.394, .073*(i-1), -.149+.067*(i%2)), (.061, .128, .06), clay)
    r.crag(B, (.139, 0, .354), (.216, .235, .179), clay)
    r.muzzle(B, (.303, 0, .308), (.106, .153, .093), WOOD)
    r.ball(B, (.393, 0, .333), (.048, .068, .04), INK)
    glare(r, B, .294, .113, .404, .047)
    feet = pair(r, 'paw', 0, .175, .073, 'root')
    arms = pair(r, 'swipe', .023, .291, .167)
    for s, f, a in zip(S, feet, arms):
        r.ball(B, (.089, s*.182, .472), .092, clay)
        r.ball(B, (.158, s*.191, .478), .047, IRON)
        r.paw(f, O, (.179, .121, .095), clay)
        r.limb(a, O, (.094, s*.071, -.277), .101, .132, clay)
        for i in range(-1, 2):
            r.cone(a, (.186, s*.071+.055*i, -.283), (.257, s*.071+.055*i, -.322), .032, 0, WHITE)
    r.fluted(B, [(.094, .156), (.086, .467), (.116, .47), (.116, .537)], IRON, (-.122, -.213, 0))
    smoke = puff(r, B, (-.122, -.213, .566), .097, STEEL)

    def pose(p, attack):
        k = swing(p) if attack else 0
        waddle(r, B, feet, p, k, roll=11)
        for s, a in zip(S, arms):
            r.pose(a, (s*17, 21*s*sin(p)-(83 if s<0 else 16)*k, -s*48*k))
        smoke(p, .36*k)
    return r, r.animate(pose, 1.38, -8)


@enemy
def tar_elephant():
    r = model(.393, .42, .298)
    tar = '#252435'
    walk = quadruped(r, B, .223, .169, .393, .106, tar, IRON)
    r.crag(B, (-.077, 0, .042), (.413, .328, .321), tar, metal=.34)
    r.mane(B, (.251, 0, .098), (.263, .277, .263), '#4b4a63', metal=.32)
    for i in range(5):
        r.ball(B, (-.36+.13*i, .07*(-1)**i, .3-.028*(i-2)**2), (.09, .05, .03), '#8d9cc0', outline=False)
    for s in S:
        for i in range(3):
            r.path(B, [(-.27+.13*i, s*.27, .21), (-.25+.13*i, s*.345, .08), (-.27+.13*i, s*.325, -.05)], .028, .022, WHITE)
        r.ball(B, (.33, s*.12, .31), (.07, .05, .03), '#8d9cc0', outline=False)
    ears = pair(r, 'ear', .161, .207, .171)
    trunk = r.bone('trunk', B, (.426, 0, .055))
    r.tendril(trunk, [O, (.093, 0, -.125), (.101, 0, -.306), (.203, 0, -.344),
                   (.242, 0, -.269)], .1, .056, '#4b4a63', metal=.39)
    r.limb(trunk, (.197, 0, -.34), (.198, 0, -.384), .014, .022, INK)
    eyes(r, B, .436, .143, .143, .056, HOT, INK, 1)
    for s, e in zip(S, ears):
        r.ball(e, (0, s*.114, 0), (.093, .193, .232), '#6a6985', (s*21, -19, 0), metal=.22)
        r.ball(e, (.05, s*.12, .0), (.06, .13, .16), '#a3657a', (s*21, -19, 0), outline=False)
        r.tendril(B, [(.37, .137*s, -.016), (.524, .165*s, -.103), (.632, .168*s, -.032)],
               .063, .006, WHITE)
        r.path(B, [(-.253, s*.186, -.134), (-.09, s*.186, -.235), (.188, s*.186, -.133)],
               .022, .017, tar)
        for i in range(4):
            x = -.312+.128*i
            r.limb(B, (x, .29*s, -.022), (x, .28*s, -.19-.074*(i%2)), .037, .024, '#5a5975')
        r.limb(B, (-.12, .194*s, .197), (-.37, .314*s, .475), .019, .019, WOOD)
        r.box(B, (-.356, .31*s, .465), (.072, .039, .135), RED, (0, -43, 0))
    r.limb(B, (-.341, 0, .18), (-.565, 0, .382), .037, .036, WHITE)
    for s in S:
        r.ball(B, (-.565, s*.042, .382), .056, WHITE)
    fires = [fire(r, B, (-.178, -.044, .315), .274, -24), fire(r, B, (0, .074, .309), .193)]

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p, 15)
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose(B, (5*sin(p)*still, 11*hit-9*back, 0), (.05*k, 0, .026*abs(sin(p))*still))
        r.pose(trunk, (9*sin(p)*still, (-22+9*cos(p))*still-128*back-50*hit, 0), (0, 0, .04*back), 1+.3*hit+.1*back)
        for i, e in enumerate(ears):
            r.pose(e, (0, 0, (-1)**i*24*cos(p)))
            fires[i](p+i*.21)
    return r, r.animate(pose, 1.43, 7)


@enemy
def magma_hippo():
    r = model(.267, .416, .336)
    walk = quadruped(r, B, .211, .206, .267, .104, IRON, '#554849')
    r.crag(B, (-.115, 0, .083), (.397, .346, .298), IRON)
    for s in S:
        for i in range(2):
            x = -.341+i*.178
            r.path(B, [(x, 0, .337+i*.039), (x+.071, .187*s, .303),
                       (x+.012, .253*s, .226), (x+.095, .329*s, .137),
                       (x+.042, .311*s, .019)], .021, .014, FIRE, glow=1.9, outline=False)
    h = r.bone('skull', B, (.132, 0, .083))
    r.crag(h, (.102, 0, .142), (.231, .307, .22), '#514855')
    r.crag(h, (.296, 0, .108), (.244, .324, .139), '#3e3639')
    r.box(h, (.295, 0, .007), (.396, .556, .044), FIRE, glow=1.4)
    jaw = r.bone('jaw', B, (.12, 0, .078))
    r.crag(jaw, (.236, 0, -.098), (.272, .323, .112), IRON)
    r.box(jaw, (.266, 0, -.013), (.429, .533, .053), FIRE, glow=1.9, bevel=.025)
    glare(r, h, .246, .199, .281, .068)
    for s in S:
        r.ball(h, (.026, .252*s, .303), (.067, .056, .085), IRON, (-34*s, 0, 0))
        r.ball(h, (.442, .139*s, .204), (.074, .068, .041), INK)
        r.horn(jaw, (.408, s*.253, -.032), (.474, s*.269, .166), .06, .016, ASH, seg=7)
        r.cone(h, (.285, s*.257, .034), (.297, s*.276, -.11), .053, .009, WHITE, seg=7)
    bubbles = []
    for i in range(6):
        b = r.bone('bubble'+str(i), jaw, (.23+.12*cos(i/6), .158*sin(i/6), .006))
        r.ball(b, O, .054, HOT, glow=1.7, outline=False)
        bubbles.append(b)

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p, 17)
        r.pose(B, (6*sin(p), 0, 0), (.064*k, 0, .027*abs(sin(p))))
        r.pose(h, (0, -19+18*k-26*max(0, -k)+4*cos(2*p), 0))
        r.pose(jaw, (0, 8-8*k+3*sin(p), 0))
        for i, b in enumerate(bubbles):
            r.pose(b, loc=(0, 0, .031*sin(2*p+i/6)), scale=.78+.28*cos(2*p+i/6))
    return r, r.animate(pose, 1.6, 3)


def toaster_terrier():
    r = model(.23, .38, .24)
    trot = quadruped(r, B, .19, .13, .2, .055, WOOD, WHITE)
    r.bind(B, (-.04, 0, .15), (.52, .34, .32), '#c3d0dd', bevel=.08, metal=1)
    r.box(B, (-.04, 0, .02), (.54, .36, .06), IRON)
    for s in S:
        r.box(B, (-.04, s*.075, .313), (.38, .065, .02), HOT, glow=1.6, outline=False)
    r.box(B, (-.32, .1, .16), (.05, .06, .05), RED)
    toast = [r.bone('toast'+str(s), B, (-.04, s*.075, .3)) for s in S]
    for t in toast:
        r.box(t, (0, 0, .03), (.31, .06, .27), '#b86a2c', bevel=.03)
        r.box(t, (0, 0, .035), (.24, .068, .19), '#f4c777', bevel=.02, outline=False)
    head = r.bone('head', B, (.27, 0, .24))
    r.mane(head, (.03, 0, .06), (.17, .16, .16), WOOD)
    r.muzzle(head, (.18, 0, .01), (.13, .1, .085), WHITE)
    r.ball(head, (.3, 0, .045), .05, INK)
    eyes(r, head, .14, .08, .13, .05, WHITE)
    for s in S:
        r.cone(head, (0, s*.1, .16), (.02, s*.15, .34), .075, .012, '#a4622e')
    tail = r.bone('tail', B, (-.3, 0, .22))
    r.path(tail, [O, (-.12, 0, .06), (-.16, 0, .2)], .035, .02, INK)
    r.box(tail, (-.16, 0, .24), (.08, .1, .07), WHITE)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 30)
        r.pose('base')
        r.pose(B, (3*sin(p), 7*min(0, k), 0), (0, 0, .03*abs(sin(p))-.04*max(0, -k)))
        for i, t in enumerate(toast):
            r.pose(t, loc=(0, 0, .05+.045*sin(2*p+i/2) if not attack else -.05*max(0, -k)+.27*max(0, k)))
        r.pose(head, (0, 6*sin(2*p)-14*k, 0))
        r.pose(tail, (28*sin(2*p), 0, 0))
    return r, r.animate(pose, .7, 15)


def marshmallow_lancer():
    r = model(.2, .3, .28)
    r.pleats(B, [(.22, 0), (.28, .04), (.265, .32), (.285, .6), (.22, .66), (.02, .67)], WHITE)
    r.lathe(B, [(.292, .57), (.295, .61), (.23, .68), (.02, .69)], '#a85c25')
    for i in range(7):
        r.ball(B, (.285*cos(i/7), .285*sin(i/7), .575-.03*(i % 2)), (.045, .06, .06), '#c87b34', outline=False)
    fire = r.bone('fire', B, (-.02, 0, .67))
    for x, y, h, c in ((0, 0, .3, FIRE), (.08, .08, .19, '#ff7a1c'), (-.08, -.07, .2, FIRE)):
        r.cone(fire, (x, y, -.02), (x-.05, y, h), .105, .004, c, glow=1.2)
    r.cone(fire, (.05, -.03, 0), (.02, -.03, .16), .065, .004, HOT, glow=1.6)
    eyes(r, B, .255, .1, .4, .06, INK, None)
    for s in S:
        r.ball(B, (.308, s*.1, .425), .018, WHITE, glow=1, outline=False)
        r.cone(B, (.285, s*.045, .465), (.26, s*.16, .52), .02, .02, INK, outline=False)
        r.ball(B, (.235, s*.16, .31), (.03, .045, .03), PINK, outline=False)
    mouth(r, B, (.265, 0, .28), .05, .025)
    feet = pair(r, 'foot', 0, .13, .06, 'root')
    for f in feet:
        r.cone(f, O, (0, 0, .16), .055, .06, STEEL)
        r.paw(f, (.04, 0, -.01), (.13, .09, .06), STEEL, metal=1)
    arm = r.bone('lance', B, (.05, -.32, .2))
    r.ball(arm, O, .085, WHITE)
    r.cone(arm, (-.3, 0, -.04), (.55, 0, .07), .034, .028, '#c08a52')
    r.cone(arm, (.53, 0, .068), (.71, 0, .09), .06, .003, '#ff8a2a', glow=1.3)
    r.capped(arm, (.06, 0, .01), (.13, 0, .018), .13, .06, STEEL, metal=1)
    shield = r.bone('shield', B, (.1, .33, .2))
    r.bind(shield, O, (.24, .05, .26), '#d99a4e', bevel=.03)
    r.box(shield, (0, .03, 0), (.05, .02, .24), RED)
    r.box(shield, (0, .03, 0), (.22, .02, .05), RED)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose('base')
        waddle(r, B, feet, p, .8*k, roll=8)
        r.pose(fire, (9*sin(2*p), -8+7*cos(p), 0), scale=(1+.08*sin(2*p), 1, 1+.16*sin(3*p)))
        r.pose(arm, (0, -6+4*sin(2*p)*(1-abs(k))+6*k, 0), (.17*k, 0, 0))
        r.pose(shield, (6*sin(p), 0, 0))
    return r, r.animate(pose, 1.1, -2)


def arson_hydrant():
    r = model(.17, .32, .3)
    r.fluted(B, [(.29, 0), (.29, .06), (.21, .08), (.2, .44), (.27, .46), (.27, .52), (.2, .62), (.1, .69), (.03, .7)], RED)
    r.lathe(B, [(.06, 0), (.065, .09), (.02, .1)], HOT, (0, 0, .69), n=6, smooth=False)
    r.ring(B, (0, 0, .15), .205, .02, '#ff8a80')
    for i in range(8):
        r.ball(B, (.27*cos(i/8), .27*sin(i/8), .53), .03, STEEL)
    r.capped(B, (.15, 0, .25), (.36, 0, .25), .135, .135, '#a31e26')
    r.ring(B, (.36, 0, .25), .125, .03, STEEL, (0, 90, 0))
    r.ball(B, (.37, 0, .25), (.03, .105, .105), HOT, glow=1.8, outline=False)
    eyes(r, B, .21, .1, .43, .075, WHITE)
    for s in S:
        r.cone(B, (.27, s*.03, .48), (.25, s*.19, .55), .028, .028, INK)
    arms = pair(r, 'cap', 0, .2, .3)
    for s, a in zip(S, arms):
        r.cone(a, O, (0, s*.13, 0), .09, .09, '#a31e26')
        r.capped(a, (0, s*.13, 0), (0, s*.22, 0), .13, .13, STEEL, seg=6, metal=1)
        r.ring(a, (0, s*.24, -.07), .055, .017, IRON, (0, 90, 0))
    feet = pair(r, 'foot', 0, .14, .06, 'root')
    for f in feet:
        r.capped(f, O, (0, 0, .13), .08, .08, IRON)
        r.bind(f, (.05, 0, -.015), (.28, .17, .09), IRON, bevel=.03)
    jet = r.bone('jet', B, (.37, 0, .25))
    r.cone(jet, O, (.2, 0, .02), .1, .13, HOT, glow=1.7)
    r.cone(jet, (.12, 0, .01), (.42, 0, .07), .14, .01, FIRE, glow=1.3)
    r.cone(jet, (.1, .05, .04), (.3, .08, .17), .07, .006, FIRE, glow=1.3)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose('base')
        waddle(r, B, feet, p, .8*k, roll=8)
        f = .34+.1*sin(3*p)
        r.pose(jet, (0, 4*sin(2*p), 6*sin(3*p)), scale=(max(.05, f*(1-max(0, -k))+.8*max(0, k)), .7+.3*max(0, k), .7+.3*max(0, k)))
        for s, a in zip(S, arms):
            r.pose(a, (0, 360*p*s, 0))
    return r, r.animate(pose, 1.3, -13)


ENEMIES.update({
    'toaster_terrier': (toaster_terrier, 128, 1.6, True),
    'marshmallow_lancer': (marshmallow_lancer, 128, 1.6, True),
    'arson_hydrant': (arson_hydrant, 128, 1.6, True),
})

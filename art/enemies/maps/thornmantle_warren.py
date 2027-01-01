"""Thornmantle Warren - the garden stampede."""
from carving import CarvedRig, eyes, mouth
from enemies import sin, cos, swing, INK, GOLD, PAPER
from bodies import scuttle, flap, bob, wheel, cord, lead

B, O, S = 'body', (0, 0, 0), (-1, 1)
SIDE, FRONT = (90, 0, 0), (0, 90, 0)
W, K, Y = '#fff2cd', INK, '#ffca28'
T, D, A, F = '#b56536', '#552c29', '#ff651a', '#ffad86'
G, L, V = '#168557', '#a8e62e', '#482456'
R, P, U, I = '#de1638', '#ff7793', '#2375b7', '#bad6e6'
ENEMIES = {}


def enemy(fn):
    name = fn.__name__
    tiny = name in ('weaver_beetle', 'thimble_wasp')
    fly = name in ('thimble_wasp', 'moth_lynx', 'lark_herald')
    ENEMIES[name] = (fn, 128, 1 if tiny else 1.6, not fly)
    return fn


def model(z, x=.33, y=.23):
    r = CarvedRig()
    r.shadow(x, y)
    r.bone(B, loc=(0, 0, z))
    return r


def pair(r, name, x, y, z, parent=B):
    return [r.bone(name+str(s), parent, (x, y*s, z)) for s in S]


def berry(r, b, x, y, z):
    for i in range(3):
        r.ball(b, (x+.034*cos(i/3), y, z+.034*sin(i/3)), .039, V)


def runners(r, x, h, coat, shoe, size=.065):
    legs = pair(r, 'leg', x, .092, 0)
    for b in legs:
        r.limb(b, O, (0, 0, size-h), size, .7*size, coat)
        r.ball(b, (.05, 0, size-h), (size*1.95, size, size), shoe)
    return legs


@enemy
def bramble_hare():
    r = model(.34)
    legs = runners(r, -.08, .34, T, W)
    arms = pair(r, 'arm', .05, .135, .215)
    ears = pair(r, 'ear', .14, .085, .52)
    r.ball(B, (-.235, 0, .06), .106, W)
    r.fur(B, O, (.19, .16, .15), T)
    r.ball(B, (.035, 0, .16), (.14, .16, .225), U, (0, 24, 0))
    r.mane(B, (.16, 0, .42), (.19, .19, .185), T)
    eyes(r, B, .286, .117, .466, .065)
    for s, e, a, f in zip(S, ears, arms, legs):
        r.ball(B, (.32, s*.061, .37), .085, W)
        r.cone(B, (-.09, s*.09, .12), (-.21, s*.13, -.09), .078, 0, U)
        r.ball(e, (-.17, .082*s, .17), (.079, .064, .304), T, (-18*s, -47, 0))
        r.ball(e, (-.124, .082*s, .21), (.042, .049, .238), P, (-18*s, -47, 0), outline=False)
        r.limb(a, O, (0, 0, -.227), .05, .04, T)
        r.ball(a, (0, 0, -.24), .061, W)
        for limb in (a, f):
            r.ring(limb, (0, 0, -.144), .05, .019, G, (20, 0, 0))
        r.ring(e, (-.19, .09*s, .19), .084, .021, G, (0, -48, 0))
        berry(r, e, -.19, .16*s, .21)
    r.ball(B, (.393, 0, .41), .046, D)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (4*sin(p), -24*k, 0), (.115*k, 0, .072*abs(sin(p))+.12*abs(k)))
        for s, e, a, f in zip(S, ears, arms, legs):
            stride = s*58*sin(p)
            r.pose(f, (0, -64*k if attack else stride, 0))
            r.pose(a, (0, 55*k-stride, 0))
            r.pose(e, (s*8, 14*cos(p-.08*s), 0))
    return r, r.animate(pose, .72, 11)


@enemy
def weaver_beetle():
    r = model(.106, .18, .14)
    step = scuttle(r, B, 3, .103, .091, .068, D, .019)
    r.shell(B, O, (.164, .138, .109), D)
    jaws = pair(r, 'jaw', .183, .062, 0)
    for s, j in zip(S, jaws):
        r.shell(B, (-.039, .061*s, .055), (.145, .081, .097), '#d98231', metal=.56)
        r.path(j, [O, (.07, .05*s, 0), (.13, .03*s, .012), (.165, -.022*s, .026)], .035, .013, GOLD)
    r.shell(B, (.13, 0, .012), (.093, .119, .084), K)
    eyes(r, B, .193, .065, .04, .033, Y)
    b = r.bone('wire', B, (-.145, 0, 0))
    r.ring(b, (-.12, 0, 0), .122, .017, L, (35, 0, 0))
    for s in S:
        r.cone(b, (-.12, s*.098, s*.068), (-.18, s*.15, s*.085), .021, 0, G)

    def pose(p, attack):
        k = swing(p*2 % 1) if attack else 0
        hit, back = max(0, k), max(0, -k)
        step(p*2, .5*hit)
        r.pose(B, (6*sin(p), 13*hit-15*back, 0), (.09*hit-.04*back, 0, .018*abs(sin(p))+.02*back))
        r.pose(b, (10*cos(p), 0, 23*sin(p)))
        for s, j in zip(S, jaws):
            r.pose(j, (0, 0, s*(8*(1-abs(k))+40*back-22*hit)), scale=1+.2*abs(k))
    return r, r.animate(pose, .87, 4)


@enemy
def runaway_gnome():
    r = model(.25)
    legs = runners(r, -.24, .25, U, D, .073)
    r.rag(B, (-.205, 0, .118), (.18, .208, .215), U)
    r.rag(B, (-.15, 0, .375), .202, F)
    r.robe(B, (-.17, 0, .47), (-.46, 0, .94), .235, .017, R)
    r.ring(B, (-.17, 0, .47), .206, .039, R)
    for i in range(-2, 3):
        r.robe(B, (-.015, i*.069, .33), (-.055, i*.083, .046+.047*abs(i)), .084, .014, W)
    eyes(r, B, .014, .085, .41, .067)
    r.ball(B, (.086, 0, .337), .081, '#ff8157')
    mouth(r, B, (.062, 0, .239), .059, .069)
    turn = r.bone('swing', B, (-.16, 0, .14))
    c = r.bone('cart', turn, (.16, 0, -.08))
    w = r.bone('wheel', c, (.465, 0, -.185))
    r.cone(w, (0, -.05, 0), (0, .05, 0), .129, .129, K)
    r.box(w, O, (.196, .114, .044), I)
    r.cone(c, (.33, 0, -.082), (.33, 0, .104), .156, .263, G, seg=8)
    for s in S:
        r.limb(c, (-.143, .208*s, .04), (.465, .049*s, -.185), .026, .026, T)
        r.limb(turn, (-.04, .17*s, .06), (.09, .205*s, -.06), .072, .062, U)
        r.ball(turn, (.1, .2*s, -.065), .072, F)
    for i in range(9):
        r.ball(c, (.33+.155*cos(i/9), .155*sin(i/9), .119), (.076, .071, .036), Y, (i*16, 0, 0))
    r.ball(c, (.33, 0, .15), (.123, .115, .072), GOLD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        # Wind-up and blow swing sleeves, hands and barrow together.
        turned = -max(0, -k)+max(0, k)**1.6
        lean = 11+4*cos(2*p)
        r.pose(B, (6*sin(p), lean, 12*turned), (0, 0, .062*abs(sin(p))))
        r.pose(turn, (0, -lean-24*max(0, turned)-6*max(0, -turned)+3*sin(2*p), 44*turned))
        r.pose(c, (0, 5*abs(sin(p)), 8*turned))
        wheel(r, w, p, 2)
        for s, f in zip(S, legs):
            r.pose(f, (0, s*72*sin(p), 0))
    return r, r.animate(pose, .9, -13)


@enemy
def stilt_fox():
    r = model(.65)
    r.fur(B, O, (.284, .132, .13), A)
    r.mane(B, (.252, 0, .114), (.188, .196, .163), A)
    t = r.bone('brush', B, (-.2, 0, .028))
    r.limb(t, O, (-.32, 0, .053), .05, .107, A)
    r.cone(t, (-.347, 0, .055), (-.56, 0, .075), .107, 0, W)
    legs = []
    for s in S:
        r.cone(B, (.204, s*.11, .196), (.146, s*.169, .422), .097, .008, A)
        r.cone(B, (.249, s*.122, .227), (.178, s*.16, .373), .051, 0, K)
        r.cone(B, (.361, s*.05, .071), (.165, s*.267, .083), .095, .005, W)
        r.ball(B, (.395, s*.097, .152), (.037, .054, .023), K, (-20*s, 0, 0))
        for d in S:
            f = r.bone(f'leg{s}{d}', B, (d*.172, .086*s, 0))
            legs.append((f, s, d))
            r.limb(f, O, (0, 0, -.152), .049, .036, A)
            r.ball(f, (0, 0, -.16), .053, D)
            r.cone(f, (0, 0, -.16), (0, 0, -.65), .033, .013, T)
            for z in (-.31, -.49):
                r.cone(f, (0, 0, z), (-.086, 0, z+.075), .032, 0, D)
    r.ball(B, (.476, 0, .087), .048, K)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (4*sin(p), 5*k, 0), (.1*k, 0, .034*abs(sin(p))+.16*abs(k)))
        for f, s, d in legs:
            r.pose(f, (0, 28*s*d*sin(p)-max(d, 0)*48*k, 0))
        r.pose(t, (0, 11*cos(p), 14*sin(p)))
    return r, r.animate(pose, .87, 12)


@enemy
def thimble_wasp():
    r = model(.65, .135, .087)
    r.capped(B, (-.185, 0, 0), (.071, 0, 0), .094, .145, I, metal=.45)
    r.ring(B, (.06, 0, 0), .143, .019, W, FRONT)
    r.cone(B, (-.18, 0, 0), (-.415, 0, -.013), .022, 0, I)
    for i in range(10):
        for j in range(3):
            a = (i+.5*j)/10
            u = .103+j*.013
            r.ball(B, (-.14+.065*j, u*sin(a), u*cos(a)), .016, '#547293', outline=False)
    r.shell(B, (.15, 0, .018), .131, Y)
    eyes(r, B, .222, .08, .04, .057, K, W)
    wings = pair(r, 'wing', 0, .052, .1)
    for s, b in zip(S, wings):
        r.ball(b, (-.064, .137*s, 0), (.078, .184, .024), '#affaff', (0, 0, s*24), alpha=.77)
        r.limb(B, (.16, .05*s, .107), (.117, .106*s, .218), .017, .021, K)
        r.path(B, [(.09, .065*s, -.05), (.055, .131*s, -.147), (-.053, .16*s, -.176)], .02, .012, K)
    t = r.bone('thread', B, (-.28, 0, 0))
    r.path(t, [O, (-.055, 0, -.114), (-.173, 0, -.134), (-.24, 0, -.074)], .014, .009, R)

    def pose(p, attack):
        bob(r, B, p)
        flap(r, wings, 2*p, 54, 18)
        r.pose(t, (22*sin(p), 28*cos(p), 0))
    return r, r.animate(pose, .64, 6)


# --- shared parts of the second half ---------------------------------------

IVY = [(0, 0), (-.08, .24), (.16, .5), (.34, .34), (.52, .6), (.72, .3), (1.08, 0)]
IVY += [(x, -y) for x, y in IVY[-2:0:-1]]
BLADE = [(0, 0), (.3, .24), (.66, .2), (1, 0), (.66, -.2), (.3, -.24)]


def leaf(r, b, loc, size, color, rot=O, shape=IVY, thick=.022, **k):
    r.shroud(b, [(x*size, y*size) for x, y in shape], thick, color, loc, rot, **k)


def smooth(pts, n=4):
    """Rounds a closed outline: a few points are enough for a wing or a petal."""
    out, m = [], len(pts)
    for i in range(m):
        a, b, c, d = (pts[(i+j) % m] for j in (-1, 0, 1, 2))
        for q in range(n):
            t = q/n
            out.append(tuple(.5*(2*b[e]+(c[e]-a[e])*t+(2*a[e]-5*b[e]+4*c[e]-d[e])*t*t+(3*b[e]-a[e]-3*c[e]+d[e])*t**3) for e in (0, 1)))
    return out


def rose(r, b, loc, size, color=R, inner='#ff6a78'):
    """A rose as seen from outside: a round bud with a paler whorl."""
    x, y, z = loc
    r.ball(b, loc, size, color)
    n = (x*x+y*y+z*z)**.5 or 1
    for u, c in ((.62, inner), (.86, color)):
        r.ball(b, (x+u*size*x/n*.7, y+u*size*y/n*.7, z+u*size*z/n*.7), size*(1.18-u*.72), c, outline=False)


def gallop(r, parent, front, hind, y, z, rad, coat, shank, foot, name='g'):
    """Four jointed legs that stretch out and gather under the belly; the two of a pair nearly together."""
    legs = []
    u = .5*z
    for end, x in ((1, front), (-1, hind)):
        for s in S:
            a = r.bone(f'{name}{end}{s}', parent, (x, s*y, 0))
            b = r.bone(f'{name}k{end}{s}', a, (0, 0, -u))
            r.limb(a, O, (0, 0, -u), rad*1.55, rad, coat)
            r.limb(b, O, (0, 0, rad-z+u), rad*.92, rad*.75, shank)
            r.paw(b, (rad*.5, 0, rad*.85-z+u), (rad*1.6, rad*1.1, rad*.85), foot)
            legs.append((a, b, end, s))

    def run(p, reach=52, rear=0, kick=0):
        for a, b, end, s in legs:
            c = sin(p+.05*s)*(1-abs(rear))
            fold = max(0, -c)
            if end > 0:
                r.pose(a, (0, -reach*c-62*rear-kick*(30+16*s), 0))
                r.pose(b, (0, 66*fold+58*max(0, rear)*(1-kick), 0))
            else:
                r.pose(a, (0, reach*c-24*rear, 0))
                r.pose(b, (0, 44*fold+6, 0))
    return run


def leap(p):
    """Height over the ground of a gallop: up when stretched, up when gathered."""
    return .5-.5*cos(2*p)


@enemy
def ivy_greyhound():
    r = model(.44, .42, .14)
    n = r.bone('neck', B, (.19, 0, .1))
    h = r.bone('head', n, (.17, 0, .19))
    j = r.bone('jaw', h, (.06, 0, -.03))
    tail = [r.bone('tail0', B, (-.3, 0, .07))]
    for i in range(1, 4):
        tail.append(r.bone(f'tail{i}', tail[-1], (-.09, 0, .01)))
    run = gallop(r, B, .17, -.25, .085, .44, .044, G, W, T)
    # An open basket of twigs with something green alight inside
    r.tendril(B, [(-.32, 0, .07), (-.12, 0, .12), (.08, 0, .11), (.24, 0, .13)], .042, .05, T)
    r.ball(B, (.08, 0, -.02), (.14, .12, .1), '#8dff3a', glow=1.1, outline=False)
    for x, u in ((.19, .15), (.12, .18), (.05, .176), (-.02, .15), (-.09, .125)):
        r.ring(B, (x, 0, .11-u), u, .022, W, FRONT, n=16)
    r.fur(B, (-.25, 0, .05), (.135, .16, .14), G)
    r.ball(B, (.19, 0, .075), (.115, .15, .125), G)
    for i in range(4):
        for s in S:
            leaf(r, B, (.2-.13*i, .06*s, .16-.012*abs(i-1)), .27, (L, '#2fae4d')[(i+(s > 0)) % 2], (s*30, 14, s*140))
    for s in S:
        leaf(r, h, (-.02, .055*s, .05), .23, L, (s*38, 20, 180-s*24))
    r.limb(n, O, (.17, 0, .19), .105, .08, G)
    r.ring(n, (.09, 0, .1), .082, .026, R, (0, 42, 0))
    r.mane(h, (.03, 0, .01), (.13, .11, .1), G)
    r.cone(h, (.07, 0, .015), (.31, 0, -.03), .082, .044, '#2fae4d')
    r.ball(h, (.315, 0, -.025), .043, K)
    r.cone(j, O, (.24, 0, -.03), .06, .034, '#2fae4d')
    r.ball(j, (.13, 0, .02), (.11, .04, .018), R, outline=False)
    for i in range(3):
        for s in S:
            r.cone(j, (.12+.05*i, s*.034, .015), (.13+.05*i, s*.036, .085), .02, .001, W, outline=False)
            r.cone(h, (.17+.055*i, s*.038, -.02), (.18+.055*i, s*.04, -.09), .02, .001, W, outline=False)
    for s in S:
        r.ball(h, (.09, .085*s, .06), .05, '#eaff3c', glow=2.0, outline=False)
    for i, b in enumerate(tail):
        r.limb(b, O, (-.09, 0, .01), .034-.005*i, .029-.005*i, T)
        leaf(r, b, (-.05, 0, .01), .13, (L, '#2fae4d')[i % 2], (0, 12, (-1)**i*118))

    def pose(p, attack):
        k = swing(p) if attack else 0
        run(p, 64)
        hit, back, still = max(0, k), max(0, -k), 1-abs(k)
        r.pose(B, (0, 8*cos(p)*still-9*back+9*hit, 0), (.14*hit-.09*back, 0, .1*leap(p)))
        r.pose(n, (0, 16*still-26*back+38*hit, 0), (.03*hit, 0, 0))
        r.pose(h, (0, (-22+8*cos(p))*still+4*back-34*hit, 0), scale=1+.12*abs(k))
        r.pose(j, (0, (10+6*sin(2*p))*still+46*back+2*hit, 0))
        for i, b in enumerate(tail):
            r.pose(b, (0, 4+9*cos(p-.12*i), 12*sin(p-.12*i)))
    return r, r.animate(pose, .79, 14)


@enemy
def hat_tendril():
    felt, dark = '#a8602f', '#6b3520'
    r = model(.34, .34, .3)
    vines = []
    for i in range(7):
        t = i/7+.07
        b = r.bone(f'vine{i}', B, (.13*cos(t), .13*sin(t), -.02), (0, 0, t*360))
        c = r.bone(f'curl{i}', b, (.13, 0, -.15))
        r.tendril(b, [O, (.08, 0, -.06), (.13, 0, -.15)], .04, .032, '#2f9a4a')
        r.path(c, [O, (.02, 0, -.1), (.1, 0, -.155), (.16, 0, -.12)], .032, .016, L)
        r.cone(c, (.0, 0, -.05), (.075, 0, -.02), .026, 0, W)
        r.cone(b, (.07, 0, -.05), (.12, .05, 0), .024, 0, W)
        vines.append((b, c, t))
    # Under the brim: dark, two rosebuds that look at you, a row of thorns
    r.shell(B, (0, 0, .03), (.2, .2, .12), INK, outline=False)
    for s in S:
        r.cone(B, (.1, .07*s, 0), (.28, .12*s, .03), .03, .024, '#2f9a4a')
        r.ball(B, (.31, .13*s, .04), .088, P)
        for q in S:
            leaf(r, B, (.25, .13*s+q*.03, .0), .13, L, (0, -40, q*42), BLADE)
        r.ball(B, (.365, .13*s, .06), (.045, .062, .062), W, outline=False)
        r.ball(B, (.4, .137*s, .062), .034, INK, outline=False)
    hat = r.bone('hat', B, (-.2, 0, .1))
    r.fluted(hat, [(.02, .0), (.4, -.02), (.43, .015), (.4, .04), (.24, .05)], felt, (.2, 0, 0))
    r.fluted(hat, [(.24, .03), (.245, .1), (.22, .27), (.17, .33), (.02, .3)], felt, (.2, 0, 0))
    r.lathe(hat, [(.25, .05), (.252, .125), (.24, .125)], R, (.2, 0, 0))
    r.limb(hat, (.12, 0, .34), (.32, 0, .33), .055, .05, dark)
    r.box(hat, (.2, -.25, .09), (.1, .04, .1), GOLD, bevel=.015)
    r.limb(hat, (.14, .25, .1), (-.08, .3, .3), .018, .014, W)
    r.shroud(hat, smooth([(0, -.03), (.12, -.08), (.3, -.07), (.42, .02), (.28, .08), (.1, .07), (0, .03)]), .02, U, (.1, .26, .13), (90, -46, 172))
    r.box(hat, (.28, .15, .2), (.13, .015, .12), '#d9a566', (0, 10, 38), bevel=.01)
    for i in range(-3, 4):
        r.cone(hat, (.2+.36*cos(i*.052), .36*sin(i*.052), .0), (.2+.35*cos(i*.052), .35*sin(i*.052), -.085), .032, 0, W)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (8*sin(p), 9, 5*cos(p)), (.13*k, 0, .07*abs(sin(p))+.05*max(0, -k)))
        r.pose(hat, (0, -40*max(0, -k)+34*max(0, k)-21-5*sin(2*p), 0), (0, 0, .035*max(0, -k)))
        for i, (b, c, t) in enumerate(vines):
            q = p*2+i*.29
            fore = cos(t)
            r.pose(b, (0, 24*cos(q), 20*sin(q)*(1 if fore > 0 else -1)), (0, 0, .03*max(0, sin(q))))
            r.pose(c, (0, 34*sin(q), 0))
    return r, r.animate(pose, .95, -8)


@enemy
def slingshot_frog():
    skin, belly = '#57d42e', '#fff6b0'
    r = CarvedRig()
    r.shadow(.3, .25)
    r.bone('base')
    r.bone(B, 'base', (0, 0, .24))
    r.scales(B, O, (.25, .2, .17), skin, (0, -14, 0))
    r.ball(B, (.09, 0, -.045), (.17, .165, .13), belly)
    r.scales(B, (.17, 0, .1), (.175, .2, .125), skin)
    r.limb(B, (.29, -.12, .055), (.325, 0, .04), .018, .018, '#1f6b2a', outline=False)
    r.limb(B, (.325, 0, .04), (.29, .12, .055), .018, .018, '#1f6b2a', outline=False)
    eyes(r, B, .258, .169, .215, .065, '#ff3b2d')
    for s in S:
        r.ball(B, (.2, .145*s, .2), .078, skin)
        r.ball(B, (.02, .175*s, .02), (.13, .03, .035), U, (0, -14, 0), outline=False)
    # Red flight cap with goggles pushed up
    r.ball(B, (.13, 0, .19), (.14, .13, .1), R)
    r.ring(B, (.13, 0, .175), .135, .022, W)
    for s in S:
        r.cone(B, (.225, .055*s, .245), (.27, .06*s, .265), .05, .046, GOLD)
        r.ball(B, (.27, .06*s, .266), .036, I, outline=False)
        r.limb(B, (.09, .13*s, .16), (-.02, .19*s, .07), .035, .02, R)
    fork = r.bone('fork', B, (-.1, 0, .08))
    r.tendril(fork, [(.03, 0, -.1), (0, 0, .1), (-.01, 0, .22)], .045, .04, T)
    tips = []
    for s in S:
        r.path(fork, [(-.01, 0, .2), (-.01, .1*s, .31), (-.01, .15*s, .46)], .04, .034, T)
        r.ring(fork, (-.01, .148*s, .43), .04, .016, W)
        tips.append(cord(r, f'band{s}', fork, (-.01, .148*s, .43), .024, P))
    leaf(r, fork, (-.01, -.14, .47), .13, L, (0, -50, 60), BLADE)
    hind, toes, arms = pair(r, 'thigh', -.13, .15, -.03), [], pair(r, 'arm', .15, .16, -.06)
    for s, f, a in zip(S, hind, arms):
        r.limb(f, O, (.13, .09*s, .03), .075, .055, skin)
        t = r.bone(f'shin{s}', f, (.13, .09*s, .03))
        r.limb(t, O, (-.19, .03*s, -.18), .05, .035, skin)
        for i in (-1, 0, 1):
            r.limb(t, (-.19, .03*s, -.185), (-.07, (.03+.06*i)*s, -.2), .022, .022, A)
            r.ball(t, (-.06, (.03+.065*i)*s, -.2), .034, A)
        r.ring(t, (-.13, .03*s, -.19), .062, .024, P, (0, 70, 0))
        toes.append(t)
        r.limb(a, O, (.09, .05*s, -.13), .042, .03, skin)
        for i in (-1, 0, 1):
            r.ball(a, (.12, (.05+.045*i)*s, -.15), .03, A)

    def pose(p, attack):
        k = swing(p) if attack else 0
        q = 0 if attack else p
        up = max(0, .35-.65*cos(p)) if not attack else max(0, k)
        z = 1-.15*cos(p)-.06*sin(2*p) if not attack else 1-.15*(1-abs(k))-.26*max(0, -k)+.1*max(0, k)
        r.pose('base', (0, (16*sin(p) if not attack else -20*max(0, -k)+4*max(0, k)), 0),
               (0 if not attack else -.1*max(0, -k)+.24*max(0, k), 0, .24*up if not attack else .3*up), (z**-.5, z**-.5, z))
        r.pose(B)
        r.pose(fork, (0, 9*cos(q)-30*max(0, -k)+34*max(0, k), 0))
        for s, f, t, a in zip(S, hind, toes, arms):
            r.pose(f, (0, (74 if not attack else 88)*up, -8*s*up))
            r.pose(t, (0, 52*up, 0))
            r.pose(a, (0, -(62 if not attack else 95)*up, 0))
        for s, b in zip(S, tips):
            # From the fork to its own toes, and on the shot they fly past the fork.
            lead(r, b, f'shin{s}', (-.13, .03*s, -.13), (.26, .06*s, .5), min(1, 1.4*max(0, k)) if attack else 0)
    return r, r.animate(pose, .99, -14)


@enemy
def cartwheel_hedgehog():
    spine, tip, fur = '#7a2f4f', '#ffd9c2', '#e6b27c'
    r = CarvedRig()
    r.shadow(.33, .22)
    r.bone('base')
    r.bone(B, 'base', (0, 0, .36))
    r.fur(B, O, (.24, .2, .24), spine)
    r.ring(B, O, .2, .055, spine, SIDE)
    for i in range(15):
        t = i/15
        if .02 < t < .2:
            continue
        for s in (-1, 0, 1):
            u = t+(.033 if s else 0)
            d, w = (cos(u), sin(u)), .13*s
            at = (.2*d[0], w, .2*d[1])
            long = .37 if not s else .335
            end = (long*d[0]-.04*d[1], w*1.9, long*d[1]+.04*d[0])
            r.cone(B, at, end, .055, .004, R if (i+s) % 3 == 0 else spine)
            mid = tuple(a+(b-a)*.62 for a, b in zip(at, end))
            r.cone(B, mid, end, .026, .002, tip, outline=False)
    # The face passes by with every turn
    f = r.bone('face', B, (.2, 0, .14), (0, -36, 0))
    r.paw(f, (-.02, 0, 0), (.13, .15, .13), fur)
    r.cone(f, (.06, 0, -.02), (.21, 0, -.035), .07, .03, fur)
    r.ball(f, (.215, 0, -.03), .045, INK)
    eyes(r, f, .075, .075, .055, .05, W)
    for s in S:
        r.ball(f, (-.02, .125*s, .08), (.03, .045, .05), P)
    paws = pair(r, 'paw', .19, .11, -.02)
    for s, b in zip(S, paws):
        r.limb(b, O, (.13, .02*s, .0), .038, .03, fur)
        r.ball(b, (.15, .02*s, .0), .048, P)
    feet = pair(r, 'foot', .1, .11, -.18)
    for s, b in zip(S, feet):
        r.limb(b, O, (.1, .02*s, -.1), .04, .035, fur)
        r.ball(b, (.12, .02*s, -.13), (.05, .05, .05), P)
    rose(r, B, (-.03, .2, .05), .075)
    rose(r, B, (.05, -.2, -.05), .075, P, W)

    def pose(p, attack):
        k = swing(p) if attack else 0
        if attack:
            turn = -40*max(0, -k)+(0 if p < .4 else 360*min(1, (p-.4)/.45) if p < .85 else 360)
            slam = max(0, k)
            r.pose('base', loc=(.16*slam, 0, .17*max(0, -k)), scale=(1+.13*slam, 1+.13*slam, 1-.2*slam))
        else:
            turn, slam = 360*p, 0
            r.pose('base', (5*sin(p), 0, 0), (0, 0, .055*abs(sin(2*p))))
        r.pose(B, (0, turn, 0))
        r.pose(f, (0, 0, 0), (.03*slam, 0, 0))
        for s, a, b in zip(S, paws, feet):
            r.pose(a, (0, -20*sin(p*2)-40*slam, s*(10+30*slam)))
            r.pose(b, (0, 20*sin(p*2)+30*slam, s*(10+30*slam)))
    return r, r.animate(pose, .87, 8)


@enemy
def barrel_elf():
    r = model(.36, .4, .24)
    tilt = r.bone('tilt', B)
    cask = r.bone('cask', tilt)
    # Staves one by one, so that it can be seen to roll
    for i in range(12):
        t = i/12
        c = ('#c98243', '#9c5729', '#b56f35')[i % 3]
        for a, b, ra, rb in ((-.27, 0, .185, .235), (0, .27, .235, .185)):
            r.capped(cask, (a, ra*cos(t), ra*sin(t)), (b, rb*cos(t), rb*sin(t)), .058, .058, c, seg=8)
    r.ball(cask, O, (.25, .2, .2), '#6b3520', outline=False)
    for x, u in ((-.22, .225), (-.11, .26), (.11, .26), (.22, .225)):
        r.ring(cask, (x, 0, 0), u, .03, I, FRONT)
    r.cone(cask, (0, 0, .22), (0, 0, .33), .055, .045, R)
    r.capped(tilt, (.24, 0, 0), (.262, 0, 0), .19, .19, INK, outline=False)
    r.cone(tilt, (-.24, 0, 0), (-.262, 0, 0), .19, .19, '#6b3520', outline=False)
    h = r.bone('head', tilt, (.36, 0, .06))
    r.cone(tilt, (.2, 0, 0), (.34, 0, .05), .09, .075, G)
    r.rag(h, (.03, 0, .04), (.135, .13, .145), F)
    r.mane(h, (-.03, 0, .1), (.14, .145, .12), '#ff9d1f')
    for i in range(-2, 3):
        r.cone(h, (.05, .05*i, .17), (-.13, .085*i, .27-.02*abs(i)), .06, .005, '#ff9d1f')
    for s in S:
        r.cone(h, (.0, .1*s, .05), (-.11, .33*s, .13), .062, .004, F)
        r.cone(h, (.012, .11*s, .05), (-.07, .24*s, .1), .035, .003, '#e86a5a', outline=False)
    eyes(r, h, .125, .06, .075, .046, W)
    r.ball(h, (.175, 0, .03), (.05, .032, .032), F)
    r.ball(h, (.132, 0, -.035), (.035, .09, .042), INK, outline=False)
    r.box(h, (.158, 0, -.025), (.02, .135, .032), W, bevel=.006, outline=False)
    arms = pair(r, 'arm', .1, .22, .04, 'tilt')
    legs = pair(r, 'leg', -.12, .1, -.16)
    for s, a, b in zip(S, arms, legs):
        r.limb(a, O, (.03, .19*s, .05), .045, .038, G)
        r.ball(a, (.035, .22*s, .06), .058, F)
        r.limb(b, O, (0, 0, -.12), .055, .045, L)
        r.ball(b, (.05, 0, -.155), (.1, .05, .042), R)
        r.cone(b, (.12, 0, -.15), (.17, 0, -.08), .035, .005, R)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (0, 0, 0), (.2*max(0, k)-.1*max(0, -k), 0, .07*abs(sin(p))))
        r.pose(tilt, (7*sin(p), 6+7*cos(2*p)-24*max(0, -k)+10*max(0, k), 8*sin(p)))
        r.pose(cask, (360*p, 0, 0))
        r.pose(h, (10*sin(p), 6*cos(2*p), -9*sin(p)), (-.17*max(0, k), 0, 0))
        for s, a, b in zip(S, arms, legs):
            r.pose(a, (s*(30*sin(2*p+.2*s)+10), 0, 24*cos(2*p)))
            r.pose(b, (0, s*66*sin(p), 0))
    return r, r.animate(pose, 1.04, -5)


@enemy
def hose_viper():
    hose, stripe, brass = '#1fa75a', '#f7e04a', '#e0a02c'
    r = model(.1, .34, .25)
    segs = [r.bone(f'seg{i}', B) for i in range(8)]
    for i, b in enumerate(segs):
        w = .118-.005*max(0, i-4)
        r.limb(b, (.055, 0, 0), (-.055, 0, 0), w, w, hose)
        r.limb(b, (.055, 0, w*.76), (-.055, 0, w*.76), .036, .036, stripe, outline=False)
        if i % 3 == 1:
            r.ring(b, O, w+.004, .02, '#0f6b3a', FRONT)
    r.capped(segs[-1], (-.05, 0, 0), (-.13, 0, 0), .112, .112, brass, seg=8)
    r.ring(segs[-1], (-.13, 0, 0), .095, .03, brass, FRONT)
    n0 = r.bone('n0', B, (.14, 0, 0))
    n1 = r.bone('n1', n0, (.06, 0, .22))
    h = r.bone('head', n1, (.05, 0, .25))
    r.tendril(n0, [(-.05, 0, 0), (.04, 0, .07), (.06, 0, .22)], .118, .108, hose)
    r.path(n1, [O, (.02, 0, .12), (.05, 0, .25)], .108, .1, hose)
    # The hood is the rose of a watering can
    r.fluted(n1, [(.07, 0), (.19, .03), (.335, .11), (.35, .155), (.32, .178), (.02, .192)], '#46d67e', (-.09, 0, .2), (0, 74, 0))
    r.ring(n1, (.06, 0, .243), .35, .03, brass, (0, 74, 0))
    for i in range(9):
        t, u = i/8, .25
        r.ball(n1, (.09-.06*cos(t), u*sin(t), .25+u*cos(t)*.95), .032, INK, outline=False)
    r.capped(h, (-.06, 0, .0), (.12, 0, .03), .11, .125, brass)
    r.cone(h, (.12, 0, .03), (.28, 0, .02), .075, .115, brass)
    r.ring(h, (.12, 0, .03), .12, .032, R, FRONT)
    r.cone(h, (.275, 0, .02), (.286, 0, .02), .09, .09, INK, outline=False)
    eyes(r, h, .06, .1, .14, .072, W)
    for s in S:
        r.cone(h, (.27, .05*s, -.04), (.29, .055*s, -.16), .032, .003, W)
    drops = [r.bone(f'drop{i}', h, (.31, 0, -.04)) for i in range(3)]
    for i, b in enumerate(drops):
        r.ball(b, O, (.04, .04, .056), '#7fe3ff', glow=.5, outline=False)
    jet = r.bone('jet', h, (.27, 0, .02))
    for s in (-1, 0, 1):
        for i in range(4):
            x = .06+.058*i
            r.ball(jet, (x, s*.36*x, .1*s*s*x), (.06+.007*i, .04+.008*i, .04+.009*i), ('#7fe3ff', '#d8f8ff')[(i+s) % 2], glow=.6, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (0, 0, 0), (-.2*max(0, k)+.05, 0, 0))
        for i, b in enumerate(segs):
            u = i/7
            q = p*2-u*1.25
            y = .15*sin(q)*(.3+.7*min(1, u*2.5))
            dy = .15*6.283*1.25*cos(q)*(.3+.7*min(1, u*2.5))/.5
            r.pose(b, (0, 0, 57.3*dy/(1+dy*dy)**.5), (.08-.5*u, y, .018))
        y0 = .15*sin(p*2)*.3
        r.pose(n0, (0, 8-22*max(0, -k)+4*max(0, k), 0), (0, y0, 0))
        r.pose(n1, (6*sin(2*p), -14-18*max(0, -k)+4*max(0, k), 9*sin(2*p-.1)))
        r.pose(h, (0, 10+28*max(0, -k)-17*max(0, k)+5*cos(2*p)*(1-abs(k)), -12*sin(2*p-.15)*(1-abs(k))), (.05*max(0, k), 0, 0), 1.18)
        for i, b in enumerate(drops):
            f = (p*2+i/3) % 1
            r.pose(b, loc=(-.05*f, 0, -.34*f*f), scale=max(.05, 1-.4*f if not attack else .05))
        r.pose(jet, (0, 0, 0), scale=max(.02, k)*.85)
    return r, r.animate(pose, .84, -3)


@enemy
def squirrel_cavalry():
    coat, red = '#8a4b2c', '#ff5a1f'
    r = model(.27, .38, .17)
    fore, rear = r.bone('fore', B, (.04, 0, 0)), r.bone('rear', B, (-.06, 0, 0))
    r.limb(fore, O, (.2, 0, .03), .125, .115, coat)
    r.limb(fore, (.03, 0, -.05), (.2, 0, -.025), .092, .09, W, outline=False)
    r.limb(rear, O, (-.2, 0, 0), .125, .115, coat)
    r.fur(B, (-.01, 0, 0), .127, coat, outline=False)
    neck = r.bone('neck', fore, (.22, 0, .05))
    r.limb(neck, O, (.12, 0, .1), .088, .075, coat)
    r.mane(neck, (.18, 0, .12), (.115, .085, .078), coat)
    r.ball(neck, (.24, 0, .095), (.072, .06, .05), W)
    r.ball(neck, (.305, 0, .11), .028, K)
    eyes(r, neck, .215, .06, .155, .034, W)
    for s in S:
        r.ball(neck, (.1, .075*s, .18), (.025, .04, .045), coat)
    tail = r.bone('tail', rear, (-.27, 0, .02))
    r.limb(tail, O, (-.13, 0, .03), .066, .055, coat)
    r.ball(tail, (-.16, 0, .035), (.07, .055, .055), K)
    fl, hl = [], []
    for s in S:
        for b, x, out in ((fore, .17, fl), (rear, -.18, hl)):
            f = r.bone(f'f{b}{s}', b, (x, .075*s, -.03))
            r.limb(f, O, (0, 0, -.18), .048, .036, coat)
            r.ball(f, (.03, 0, -.2), (.06, .042, .035), W)
            out.append(f)
    # A leaf for a saddle, and the knight on it
    leaf(r, B, (-.22, 0, .115), .42, L, O, BLADE, .03)
    k0 = r.bone('knight', B, (.0, 0, .15))
    r.fur(k0, (0, 0, .1), (.1, .095, .13), red)
    r.ball(k0, (.05, 0, .09), (.065, .07, .1), W)
    r.mane(k0, (.05, 0, .27), (.105, .095, .09), red)
    r.ball(k0, (.13, 0, .25), (.05, .055, .04), W)
    r.ball(k0, (.178, 0, .262), .02, K)
    eyes(r, k0, .125, .06, .29, .034, W)
    r.ball(k0, (.03, 0, .34), (.115, .115, .08), '#c98f55')
    r.limb(k0, (-.075, 0, .36), (.13, 0, .36), .024, .024, '#7a4a28')
    for s in S:
        r.path(k0, [(.08, .05*s, .4), (0, .07*s, .41), (-.06, .06*s, .38)], .014, .014, '#7a4a28', outline=False)
        r.cone(k0, (.0, .08*s, .33), (-.03, .11*s, .45), .035, .003, red)
        r.limb(k0, (.02, .08*s, .03), (.08, .12*s, -.09), .05, .035, red)
    plume = [r.bone('pl0', k0, (-.08, 0, .04))]
    for i, at in enumerate(((-.12, 0, .05), (-.06, 0, .15), (.02, 0, .15), (.09, 0, .1))):
        plume.append(r.bone(f'pl{i+1}', plume[-1], at))
    for i, (b, u) in enumerate(zip(plume, (.07, .115, .15, .15, .105))):
        r.ball(b, O, (u, u*.8, u*1.05), red)
        r.ball(b, (-u*.34, 0, u*.1), (u*.72, u*.66, u*.82), '#ffa04a', outline=False)
    arm = r.bone('lance', k0, (.03, -.11, .14))
    r.limb(arm, O, (.09, -.02, -.03), .035, .03, red)
    r.path(arm, [(-.16, -.03, -.05), (.2, -.03, -.03), (.42, -.03, 0)], .038, .026, '#ffd27a')
    r.cone(arm, (.4, -.03, 0), (.56, -.03, 0), .052, 0, W)
    leaf(r, arm, (.38, -.03, -.01), .24, U, (90, 0, 180), BLADE)
    r.ball(arm, (.1, -.03, -.035), (.035, .06, .06), GOLD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        c = sin(p)
        r.pose(B, (0, 7*cos(p), 0), (.1*k, 0, .11*leap(p)))
        r.pose(fore, (0, -20*max(0, -c)*-1-6*c, 0))
        r.pose(rear, (0, -22*max(0, -c)+4*c, 0))
        r.pose(neck, (0, 10*c-6, 0))
        r.pose(tail, (0, 18*cos(p-.1), 10*sin(p)))
        for s, a, b in zip(S, fl, hl):
            q = sin(p+.05*s)
            r.pose(a, (0, -66*q, 0))
            r.pose(b, (0, 66*q, 0))
        r.pose(k0, (0, -5*cos(p)+10*k, 0), (0, 0, .035*max(0, -sin(p-.1))))
        for i, b in enumerate(plume):
            r.pose(b, (0, 8*sin(p-.13*i)-4, 6*cos(p-.1*i)))
        r.pose(arm, (0, 3*sin(p-.1)-16*max(0, -k)+6*max(0, k), 5), (.2*max(0, k)-.12*max(0, -k), 0, 0))
    return r, r.animate(pose, .85, 11)


@enemy
def moth_lynx():
    coat, wing = '#f7b95c', '#6d3b4e'
    r = model(.7, .27, .2)
    r.limb(B, (-.2, 0, 0), (.15, 0, .02), .115, .13, coat)
    r.limb(B, (-.16, 0, -.05), (.17, 0, -.05), .085, .1, W, outline=False)
    for x, y, z in ((.05, .1, .08), (-.06, .09, .08), (-.16, .1, .04), (-.02, .12, .0), (.1, .13, .0), (-.23, .06, .07)):
        for s in S:
            r.ball(B, (x, s*y, z), (.03, .024, .024), D, outline=False)
    h = r.bone('head', B, (.27, 0, .09))
    r.mane(h, O, (.155, .165, .15), coat)
    for s in S:
        r.horn(h, (.0, .13*s, -.02), (-.06, .23*s, -.12), .085, .004, W)
        r.ball(h, (.115, .042*s, -.04), (.05, .05, .042), W)
        r.cone(h, (-.02, .09*s, .08), (-.05, .15*s, .24), .066, .012, coat)
        r.cone(h, (-.045, .14*s, .21), (-.07, .175*s, .34), .026, .003, K)
        r.path(h, [(.08, .06*s, .1), (.18, .13*s, .25), (.17, .22*s, .33)], .016, .012, D)
        for i in range(4):
            r.limb(h, (.13+.012*i, (.085+.04*i)*s, .17+.045*i), (.2, (.06+.05*i)*s, .22+.04*i), .012, .008, D, outline=False)
        r.ball(h, (.1, .1*s, .02), (.02, .012, .05), D, outline=False)
    eyes(r, h, .108, .062, .035, .042, '#c8ff4a')
    r.ball(h, (.155, 0, -.015), (.026, .032, .022), P)
    paws = pair(r, 'paw', .14, .1, -.03)
    back = pair(r, 'back', -.2, .085, -.02)
    for s, a, b in zip(S, paws, back):
        r.limb(a, O, (.22, .05*s, -.06), .055, .045, coat)
        r.ball(a, (.25, .055*s, -.065), (.068, .058, .045), W)
        r.limb(b, O, (-.2, .05*s, -.06), .06, .042, coat)
        r.ball(b, (-.23, .055*s, -.065), (.062, .05, .042), W)
    t = r.bone('stub', B, (-.3, 0, .04))
    r.limb(t, O, (-.08, 0, .06), .045, .045, coat)
    r.ball(t, (-.1, 0, .08), .048, K)
    big = [(0, -.13), (.08, .02), (.2, .3), (.22, .5), (.08, .62), (-.12, .56), (-.2, .36), (-.14, .1)]
    low = [(0, 0), (.02, .26), (-.12, .42), (-.3, .36), (-.34, .18), (-.2, 0)]
    wings = pair(r, 'wing', .02, .075, .1)
    lower = pair(r, 'lower', -.08, .07, .08)
    for s, b, c in zip(S, wings, lower):
        r.shroud(b, smooth([(x-.04, y*s) for x, y in big])[::s], .028, wing)
        r.plate(b, smooth([(x*.8-.03, y*s*.84+.05*s) for x, y in big])[::s], .036, '#b8757a', O, outline=False)
        r.shroud(c, smooth([(x-.04, y*s) for x, y in low])[::s], .026, wing)
        for bb, x, y, u in ((b, .0, .4, 1.1), (c, -.21, .24, .9)):
            for q, (rad, col) in enumerate(((.115, D), (.09, Y), (.058, U), (.026, W))):
                r.ball(bb, (x, y*s, .012+.006*q), (rad*u, rad*u, .012), col, outline=False)
                r.ball(bb, (x, y*s, -.012-.006*q), (rad*u, rad*u, .012), col, outline=False)

    def pose(p, attack):
        r.pose(B, (5*sin(p), 5*cos(p)+4, 0), (0, 0, -.055*sin(p)))
        flap(r, wings, p, 34, 16)
        flap(r, lower, p-.09, 28, 8)
        r.pose(h, (0, -8-5*cos(p), 6*sin(p)))
        r.pose(t, (0, 16*cos(p), 20*sin(p)))
        for s, a, b in zip(S, paws, back):
            r.pose(a, (0, 14*sin(p-.1*s)-6, 8*s))
            r.pose(b, (0, 14*cos(p-.1*s)+4, -8*s))
    return r, r.animate(pose, .88, 6)


@enemy
def lark_herald():
    coat = '#b98047'
    r = model(.68, .2, .17)
    r.plume(B, O, (.23, .215, .2), coat)
    r.ball(B, (.05, 0, -.035), (.195, .19, .17), W, outline=False)
    # Tabard: two halves of cloth, front and back, quartered
    for x, turn in ((.13, -28), (-.13, 28)):
        for s in S:
            for j in (0, 1):
                r.box(B, (x*(1.25+.25*j), .076*s, .03-.14*j), (.034, .15, .145), (R, U)[(s > 0) ^ j], (0, turn*(1-.4*j), 0), bevel=.01)
    r.ring(B, (.03, 0, .115), .12, .026, GOLD, (0, 16, 0))
    h = r.bone('head', B, (.1, 0, .19))
    r.plume(h, O, (.125, .125, .12), coat)
    r.ball(h, (.055, 0, -.03), (.08, .1, .075), W, outline=False)
    eyes(r, h, .088, .073, .025, .036, W)
    r.cone(h, (.1, 0, -.01), (.18, 0, -.005), .04, .018, A)
    r.ball(h, (-.03, 0, .1), (.15, .15, .05), U, (0, -10, 0))
    r.ring(h, (-.02, 0, .08), .125, .026, GOLD, (0, -10, 0))
    fe = r.bone('feather', h, (-.06, .05, .13))
    r.shroud(fe, smooth([(0, -.03), (.1, -.085), (.26, -.09), (.36, -.01), (.25, .06), (.1, .06), (0, .03)]), .028, W, O, (90, -58, 180))
    r.limb(fe, O, (-.14, 0, .22), .014, .01, GOLD, outline=False)
    # A trumpet nearly as long as he is, and its banner
    t = r.bone('trumpet', h, (.17, 0, -.005))
    r.cone(t, O, (.35, 0, .045), .032, .036, GOLD, metal=.5)
    r.fluted(t, [(.034, 0), (.05, .06), (.09, .12), (.125, .14), (.1, .143), (.02, .1)], GOLD, (.33, 0, .042), (0, 83, 0), metal=.5)
    r.ring(t, (.15, 0, .02), .042, .016, GOLD, FRONT)
    ban = r.bone('banner', t, (.2, 0, 0))
    r.box(ban, (0, 0, -.12), (.2, .024, .22), R, bevel=.008)
    for i in (-1, 1):
        r.cone(ban, (.05*i, 0, -.22), (.05*i, 0, -.3), .055, .004, R, seg=4)
    for s in S:
        r.ball(ban, (0, .014*s, -.12), (.055, .012, .065), GOLD, outline=False)
    tail = r.bone('tail', B, (-.18, 0, .03))
    for i in (-1, 0, 1):
        r.shroud(tail, smooth([(0, -.03), (-.14, -.05), (-.24, 0), (-.14, .05), (0, .03)]), .026, (coat, D, coat)[i+1], (0, .045*i, .01*abs(i)), (0, 14, 20*i))
    feet = r.bone('feet', B, (-.03, 0, -.15))
    for s in S:
        r.limb(feet, (0, .06*s, 0), (-.05, .06*s, -.09), .02, .018, A)
        r.ball(feet, (-.03, .06*s, -.1), (.05, .03, .02), A)
    wings = pair(r, 'wing', -.02, .14, .07)
    for s, b in zip(S, wings):
        for i, (l, c) in enumerate(((.3, D), (.27, coat), (.2, W))):
            r.shroud(b, smooth([(x, y*s) for x, y in ((.07-.03*i, 0), (.09-.03*i, l*.6), (-.03, l), (-.13+.02*i, l*.7), (-.11, 0))])[::s], .024, c, (0, 0, .012*i))

    def pose(p, attack):
        r.pose(B, (4*sin(p), 4*cos(p)-6, 0), (0, 0, .04*sin(2*p)))
        flap(r, wings, 2*p, 48, 14)
        r.pose(h, (0, -9-4*sin(p), 0))
        r.pose(t, (0, -20+7*sin(2*p), 34), scale=1+.05*max(0, sin(2*p)))
        r.pose(ban, (14*sin(p), 24+12*cos(p-.1), 0))
        r.pose(fe, (6*sin(p), 12*cos(2*p-.1), 0))
        r.pose(tail, (0, 12*cos(2*p), 0))
        r.pose(feet, (0, 18+10*sin(p), 0))
    return r, r.animate(pose, .76, 5)


@enemy
def dandelion_runner():
    r = model(.42, .3, .26)
    r.tendril(B, [(-.04, 0, -.06), (-.01, 0, .08), (.05, 0, .2)], .085, .06, L)
    leaf(r, B, (.02, 0, .05), .3, G, (0, -112, 180), BLADE)
    legs = []
    for s in S:
        a = r.bone(f'leg{s}', B, (-.04, .06*s, -.06))
        b = r.bone(f'shin{s}', a, (0, 0, -.17))
        r.limb(a, O, (0, 0, -.17), .058, .045, G)
        r.limb(b, O, (0, 0, -.13), .045, .038, G)
        for i in (-1, 0, 1):
            r.cone(b, (0, 0, -.13), (.13, .055*i, -.18), .035, .008, '#e8d3a0')
        legs.append((a, b, s))
    arms = pair(r, 'arm', .02, .06, .12)
    for s, a in zip(S, arms):
        leaf(r, a, O, .36, '#3fb84a', (0, 24, 90*s-14*s), [(0, .05), (.25, .3), (.3, .12), (.55, .34), (.6, .12), (.8, .22), (1, 0), (.8, -.22), (.6, -.12), (.55, -.34), (.3, -.12), (.25, -.3), (0, -.05)])
    h = r.bone('head', B, (.09, 0, .33))
    r.cone(h, (-.03, 0, -.11), (0, 0, -.05), .05, .1, G)
    # The clock: a pale core, and a full round of little parachutes
    r.mane(h, (0, 0, .05), .17, '#f4ecd8')
    n = 46
    for i in range(n):
        z = 1-2*(i+.5)/n
        u = (1-z*z)**.5
        t = i*.618034
        d = (u*cos(t), u*sin(t), z)
        if d[0] > .72 and abs(d[1]) < .62 and -.6 < d[2] < .45:
            continue
        r.ball(h, (.225*d[0], .225*d[1], .05+.225*d[2]), .07, '#ffffff' if i % 3 else '#dfe9f2', outline=i % 2 == 0)
    r.ball(h, (.115, 0, .04), (.095, .125, .105), '#ffe37a', outline=False)
    eyes(r, h, .195, .055, .065, .036, INK, None)
    puffed = r.bone('mouth', h, (.21, 0, .0))
    r.ball(puffed, O, (.026, .034, .034), '#b5452e', outline=False)
    seeds = [r.bone(f'seed{i}', B, (-.02, 0, .4)) for i in range(7)]
    for i, b in enumerate(seeds):
        r.cone(b, (.0, 0, -.09), O, .014, .012, D, outline=False)
        r.ball(b, (0, 0, -.1), .02, D, outline=False)
        r.ball(b, (0, 0, .02), (.062, .062, .035), W)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5*sin(p), 20+4*cos(2*p)-26*max(0, -k)+14*max(0, k), 0), (.09*k, 0, .075*abs(sin(p))))
        for a, b, s in legs:
            q = s*sin(p)
            r.pose(a, (0, -68*q, 0))
            r.pose(b, (0, 58*max(0, -s*cos(p+.12)), 0))
        for s, a in zip(S, arms):
            r.pose(a, (s*18*cos(2*p), 0, -s*(46*sin(p)*s+8)))
        r.pose(h, (0, -16+7*cos(2*p-.1)-14*max(0, -k)+22*max(0, k), 5*sin(p)), scale=1+.14*max(0, -k)-.13*max(0, k))
        r.pose(puffed, scale=1+1.3*max(0, k))
        for i, b in enumerate(seeds):
            f = (p+i/7) % 1
            side = (i % 3-1)*.16
            if attack:
                g = max(0, min(1, (p-.42)/.45))
                r.pose(b, (0, 50, 40*(i % 3-1)), (.16+.5*g*(.55+.07*i), side*1.7*g, -.06*(i % 2)-.05*g+.14*(i % 4)*g), scale=max(.02, 1.15*min(1, 8*g)*(1-g*g)))
            else:
                r.pose(b, (0, -46, 60*f), (-.2-.3*f, side*(.6+f), .02+.06*(i % 4)+.05*sin(f)), scale=max(.02, 1-f*f)*min(1, 6*f+.02))
    return r, r.animate(pose, .71, -7)


@enemy
def shears_heron():
    grey, blue, rust = '#a9bccb', '#5b7690', '#c65a30'
    r = model(.54, .3, .26)
    r.plume(B, (-.04, 0, 0), (.3, .24, .22), grey, (0, 10, 0))
    r.ball(B, (.11, 0, -.02), (.16, .19, .185), W, outline=False)
    tail = r.bone('tail', B, (-.24, 0, -.02))
    for i in (-1, 0, 1):
        r.shroud(tail, smooth([(0, -.04), (-.13, -.045), (-.2, 0), (-.13, .045), (0, .04)]), .026, blue, (0, .04*i, 0), (0, -18, 16*i))
    wings = pair(r, 'wing', .04, .22, .07)
    for s, b in zip(S, wings):
        r.ball(b, (-.1, 0, -.02), (.24, .045, .145), blue, (0, 14, 0))
        for i in range(3):
            r.ball(b, (-.2-.03*i, .012*s, -.06+.035*i), (.1, .024, .03), D if i == 0 else grey, (0, 18, 0))
    n = [r.bone('n0', B, (.14, 0, .08))]
    n.append(r.bone('n1', n[0], (.09, 0, .16)))
    n.append(r.bone('head', n[1], (-.07, 0, .2)))
    r.limb(n[0], O, (.09, 0, .16), .115, .095, grey)
    r.limb(n[1], O, (-.07, 0, .2), .095, .085, W)
    h = n[2]
    r.plume(h, (.02, 0, .02), (.145, .13, .12), W)
    r.ball(h, (-.03, 0, .11), (.14, .095, .05), INK)
    eyes(r, h, .1, .095, .07, .054, Y)
    # Shears: two blades past the pivot, two handles that cross behind the head
    blades = []
    for s in S:
        b = r.bone(f'blade{s}', h, (.13, .018*s, .0))
        r.shroud(b, smooth([(-.02, -.055), (.16, -.095), (.32, -.06), (.44, .0), (.28, .012), (0, .03)], 3), .046, rust if s < 0 else '#d8e2ea', O, (90, 0, 0) if s > 0 else (-90, 0, 0), metal=.4)
        r.limb(b, (0, 0, 0), (-.15, .125*s, .015*s), .034, .032, '#8d9aa5')
        r.limb(b, (-.15, .125*s, .015*s), (-.36, .07*s, .09*s), .056, .052, '#ffb13a')
        blades.append(b)
    r.cone(h, (.13, -.05, 0), (.13, .05, 0), .045, .045, GOLD)
    legs = []
    for s in S:
        a = r.bone(f'leg{s}', B, (-.02, .075*s, -.1))
        b = r.bone(f'shin{s}', a, (0, 0, -.2))
        r.limb(a, O, (0, 0, -.2), .046, .036, A)
        r.limb(b, O, (0, 0, -.07), .036, .036, A)
        r.cone(b, (0, 0, -.06), (0, 0, -.21), .084, .072, '#1fa84d')
        r.ring(b, (0, 0, -.06), .074, .021, L)
        r.ball(b, (.05, 0, -.19), (.12, .074, .052), '#1fa84d')
        legs.append((a, b, s))

    def pose(p, attack):
        k = swing(p) if attack else 0
        # Snip, snip: open, shut, wide open, shut on the blow.
        beat = ((0, .2), (.125, .8), (.25, 0), (.5, 1), (.62, 0), (.8, 0), (1, .2))
        snip = next((x+(y-x)*(p-u)/(v-u) for (u, x), (v, y) in zip(beat, beat[1:]) if p <= v), .2) if attack else .2+.18*sin(2*p)
        r.pose(B, (3*sin(p), 12+4*cos(2*p)+5*k, 0), (.07*k, 0, .06*abs(sin(p))))
        r.pose(tail, (0, 9*cos(2*p), 0))
        for s, b in zip(S, wings):
            r.pose(b, (s*(10+8*sin(2*p)+26*max(0, -k)), 0, 0))
        r.pose(n[0], (0, -2+6*cos(2*p)-26*max(0, -k)+24*max(0, k), 0))
        r.pose(n[1], (0, 4+6*sin(2*p)-10*max(0, -k)+8*max(0, k), 0))
        r.pose(h, (0, -10-8*cos(2*p)+28*max(0, -k)-28*max(0, k), 0))
        for s, b in zip(S, blades):
            r.pose(b, (0, s*(3+30*snip), 0))
        for a, b, s in legs:
            q = s*sin(p)
            r.pose(a, (0, -52*q, 0))
            r.pose(b, (0, 56*max(0, -s*cos(p+.12)), 0))
    return r, r.animate(pose, .88, 14)


@enemy
def topiary_horse():
    dark, mid, top = '#1f7a45', '#35a552', '#a5dd4b'
    r = model(.5, .36, .19)
    run = gallop(r, B, .19, -.22, .1, .46, .042, T, '#8a4a2b', D)

    def clip(b, loc, size, rot=O, cap=.05):
        """A clipped block of hedge, freshly cut on top."""
        r.box(b, loc, size, dark, rot, bevel=.022)
        x, y, z = loc
        r.box(b, (x, y, z+size[2]/2-cap/2+.008), (size[0]*1.03, size[1]*1.04, cap), top, rot if rot == O else rot, bevel=.014)

    clip(B, (-.02, 0, .04), (.56, .27, .25))
    r.bind(B, (.2, 0, -.05), (.17, .22, .16), mid, (0, 45, 0), bevel=.02)
    r.box(B, (-.22, 0, -.02), (.19, .285, .2), mid, bevel=.02)
    n = r.bone('neck', B, (.2, 0, .12))
    r.bind(n, (.075, 0, .13), (.18, .17, .34), dark, (0, 32, 0), bevel=.022)
    h = r.bone('head', n, (.16, 0, .29))
    r.bind(h, (.09, 0, -.01), (.3, .15, .15), mid, (0, 26, 0), bevel=.022)
    r.box(h, (.06, 0, .06), (.2, .156, .05), top, (0, 26, 0), bevel=.014)
    r.box(h, (.205, 0, -.085), (.1, .165, .12), dark, (0, 26, 0), bevel=.02)
    for s in S:
        r.cone(h, (-.03, .055*s, .08), (-.05, .07*s, .23), .055, .004, top, seg=4)
        r.ball(h, (.08, .085*s, .035), .042, W, outline=False)
        r.ball(h, (.1, .102*s, .04), .026, INK, outline=False)
        r.ball(h, (.24, .06*s, -.06), .02, INK, outline=False)
    # White flowers all down the mane
    for i in range(5):
        u = i/4
        x, z = -.11+.14*u, .02+.33*u
        r.box(n, (x+.02, 0, z), (.11, .11, .11), top, (0, 32, 0), bevel=.02)
        for j in range(5):
            t = j/5+.1*i
            r.ball(n, (x-.04, .05*(-1)**i+.045*cos(t), z+.05+.045*sin(t)), (.028, .036, .036), '#ffffff', outline=False)
        r.ball(n, (x-.06, .05*(-1)**i, z+.05), .03, Y, outline=False)
    tail = [r.bone('tail0', B, (-.31, 0, .12))]
    tail.append(r.bone('tail1', tail[0], (-.12, 0, -.02)))
    r.box(tail[0], (-.07, 0, 0), (.17, .1, .1), dark, bevel=.02)
    r.box(tail[1], (-.08, 0, -.02), (.18, .14, .14), top, bevel=.025)
    cut = [r.bone(f'cut{i}', B, (-.2+.13*i, 0, 0)) for i in range(3)]
    for i, b in enumerate(cut):
        r.box(b, O, (.05, .04, .015), top, (20, 30, 0), bevel=.004)

    def pose(p, attack):
        k = swing(p) if attack else 0
        up = max(0, -k)+.75*max(0, k)
        if attack:
            run(0, 40, .15+.85*up, max(0, k))
            r.pose(B, (0, -34*up, 0), (.12*max(0, k)-.05*up, 0, .05*up))
        else:
            run(p, 54)
            r.pose(B, (0, 9*cos(p), 0), (0, 0, .1*leap(p)))
        r.pose(n, (0, 8-10*cos(p)*(not attack)+14*up, 0))
        r.pose(h, (0, 8*cos(p-.1)*(not attack)+16*max(0, k), 0))
        for i, b in enumerate(tail):
            r.pose(b, (0, 12+14*cos(p-.12*i), 14*sin(p-.12*i)))
        for i, b in enumerate(cut):
            f = (p+i/3) % 1
            r.pose(b, (90*f, 200*f, 0), (-.2*f, (.2 if i % 2 else -.2), .1-.5*f*f), scale=max(.02, 1-f*f))
    return r, r.animate(pose, 1.15, 10)


@enemy
def antler_spider():
    hair, pale, bone = '#a4583b', '#e8b078', '#fff0cf'
    r = model(.33, .42, .4)
    step = scuttle(r, B, 4, .33, .42, .17, hair, .042)
    ab = r.bone('abdomen', B, (-.14, 0, .05))
    r.fur(ab, (-.17, 0, .05), (.25, .22, .2), hair)
    for i in range(4):
        for s in S:
            r.limb(ab, (-.02-.09*i, 0, .235-.015*i*i), (-.07-.09*i, .1*s, .2-.02*i*i), .022, .012, pale, outline=False)
    for i in range(16):
        t = i*.618
        u = .3+.6*(i/16)
        x, y = u*.24*cos(t), u*.21*sin(t)
        z = .2*(1-u*u*.98)**.5
        r.cone(ab, (-.17+x, y, .05+z*.94), (-.23+x*1.35, y*1.35, .1+z*1.35), .028, .002, hair)
    r.mane(B, (.02, 0, .02), (.17, .15, .125), hair)
    n = r.bone('neck', B, (.14, 0, .07))
    h = r.bone('head', n, (.1, 0, .15))
    r.limb(n, O, (.1, 0, .15), .09, .075, pale)
    r.ball(n, (.05, 0, .03), (.085, .1, .08), W, outline=False)
    r.mane(h, (.03, 0, .02), (.12, .105, .105), pale)
    r.horn(h, (.08, 0, .0), (.24, 0, -.055), .085, .055, pale)
    r.ball(h, (.24, 0, -.055), (.06, .066, .056), W)
    r.ball(h, (.283, 0, -.035), (.032, .042, .032), INK)
    for s in S:
        r.ball(h, (.1, .083*s, .045), (.04, .032, .043), INK, outline=False)
        r.ball(h, (.115, .1*s, .06), .013, W, outline=False)
        r.ball(h, (.095, .087*s, .072), (.048, .036, .025), '#b5763f', (s*-14, 0, 0), outline=False)
        r.ball(h, (-.02, .15*s, .05), (.035, .1, .045), pale, (s*22, 0, 0))
        r.ball(h, (.0, .155*s, .052), (.02, .07, .028), P, (s*22, 0, 0), outline=False)
        r.tendril(h, [(-.01, .05*s, .1), (-.06, .13*s, .22), (-.05, .26*s, .32), (.02, .36*s, .45), (.03, .37*s, .55)], .042, .018, bone)
        r.path(h, [(-.055, .17*s, .25), (.09, .2*s, .33), (.13, .19*s, .43)], .032, .014, bone)
        r.path(h, [(-.05, .27*s, .33), (-.12, .25*s, .46), (-.1, .21*s, .55)], .032, .014, bone)
        r.path(h, [(.0, .33*s, .4), (.1, .4*s, .43)], .026, .012, bone)
    # A web between the antlers, with a fly in it
    web = r.bone('web', h, (-.03, 0, .33))
    r.shroud(web, [(-.19, -.24), (.08, -.2), (.13, 0), (.08, .2), (-.19, .24), (-.1, 0)], .006, '#f4fbff', (0, 0, 0), (0, -72, 0), alpha=.3)
    for i in range(-2, 3):
        r.limb(web, (-.01, 0, .02), (.03, .11*i, .14-.015*i*i), .008, .008, '#ffffff', outline=False)
    for z, w in ((.05, .07), (.1, .15)):
        r.limb(web, (0, -w, z), (0, w, z), .008, .008, '#ffffff', outline=False)
    r.ball(web, (.01, .05, .07), .024, INK)

    def pose(p, attack):
        k = swing(p) if attack else 0
        step(p*2, .4*max(0, -k))
        r.pose(B, (5*sin(2*p), -6*max(0, -k), 0), (.13*k, 0, .035*abs(sin(2*p))))
        r.pose(ab, (0, 7*cos(2*p-.15), 6*sin(2*p-.1)))
        r.pose(n, (0, 10*cos(2*p-.1)*(not attack)+38*max(0, -k)-26*max(0, k), 0))
        r.pose(h, (0, 24*max(0, -k)-30*max(0, k), 5*sin(p)))
        r.pose(web, (0, 5*sin(2*p-.1), 0))
    return r, r.animate(pose, 1.1, 5)


@enemy
def rose_cheetah():
    coat = '#ffc03d'
    r = model(.38, .42, .15)
    fore, rear = r.bone('fore', B, (.02, 0, 0)), r.bone('rear', B, (-.04, 0, 0))
    r.limb(fore, O, (.16, 0, .02), .13, .15, coat)
    r.fur(fore, (.12, 0, -.065), (.17, .11, .1), W, outline=False)
    r.limb(rear, O, (-.17, 0, .02), .128, .145, coat)
    r.ball(B, O, .13, coat, outline=False)
    fl = gallop(r, fore, .18, .18, .085, .38, .043, coat, coat, W, 'f')
    hl = gallop(r, rear, -.2, -.2, .085, .38, .046, coat, coat, W, 'h')
    # Each end only needs its own pair: the other one stays folded away inside
    for pre, end, b in (('f', -1, fore), ('h', 1, rear)):
        for s in S:
            for nm in (f'{pre}{end}{s}', f'{pre}k{end}{s}'):
                for o in list(r.bones[nm].children):
                    if o.type == 'MESH':
                        import bpy
                        bpy.data.objects.remove(o)
    # Rosettes of petals
    for b, spots in ((fore, ((.13, .11, .06), (.03, .1, .05), (.08, .125, -.02))), (rear, ((-.05, .1, .05), (-.16, .11, .07), (-.12, .12, -.02), (-.24, .1, .0)))):
        for x, y, z in spots:
            for s in S:
                for j in range(4):
                    t = j/4+.1
                    r.ball(b, (x+.036*cos(t), (y+.018)*s, z+.036*sin(t)), (.036, .022, .032), R, outline=False)
                r.ball(b, (x, (y+.032)*s, z), .02, '#7a1022', outline=False)
    h = r.bone('head', fore, (.29, 0, .14))
    r.limb(fore, (.18, 0, .05), (.28, 0, .1), .11, .1, coat)
    r.mane(h, O, (.13, .125, .12), coat)
    r.muzzle(h, (.095, 0, -.035), (.06, .066, .046), W)
    r.ball(h, (.145, 0, -.012), (.026, .034, .022), INK)
    eyes(r, h, .092, .064, .04, .044, '#d8ff4a')
    for s in S:
        r.path(h, [(.105, .05*s, .01), (.11, .066*s, -.035)], .014, .01, INK, outline=False)
        r.ball(h, (-.04, .1*s, .09), (.035, .045, .05), coat)
        r.ball(h, (-.025, .1*s, .09), (.02, .03, .034), INK, outline=False)
    j = r.bone('jaw', h, (.06, 0, -.07))
    r.ball(j, (.04, 0, 0), (.055, .05, .022), W)
    for i in range(9):
        t = -.36+.72*i/8+.0
        u = .155+.025*(i % 2)
        at = (-.09-.03*(i % 2), u*sin(t), .02+u*cos(t))
        r.ball(h, at, .074, (R, '#ff4d5e')[i % 2])
        r.ball(h, (at[0]+.025, at[1]*1.13, .02+(at[2]-.02)*1.13), .034, ('#ff8b92', '#8f1024')[i % 2], outline=False)
    for s in S:
        leaf(r, h, (-.12, .1*s, -.05), .15, G, (0, 30, 180-s*50), BLADE)
    tail = [r.bone('tail0', rear, (-.28, 0, .07))]
    for i in range(1, 5):
        tail.append(r.bone(f'tail{i}', tail[-1], (-.062, 0, .025)))
    for i, b in enumerate(tail):
        r.limb(b, O, (-.062, 0, .025), .042-.003*i, .039-.003*i, G)
        r.cone(b, (-.03, 0, .03), (-.055, .03*(-1)**i, .11), .03, 0, W)
    rose(r, tail[-1], (-.085, 0, .04), .085)
    petals = [r.bone(f'petal{i}', B, (-.05-.1*(i % 3), 0, .1)) for i in range(6)]
    for i, b in enumerate(petals):
        r.ball(b, O, (.045, .036, .014), (R, '#ff6a78')[i % 2], outline=i % 2 == 0)

    def pose(p, attack):
        k = swing(p) if attack else 0
        c = sin(p)
        if attack:
            fl(.75, 40, max(0, -k)*.5, 0)
            hl(.25 if k > 0 else .75, 56*abs(k))
            for s in S:
                r.pose(f'f1{s}', (0, -30*max(0, -k)-86*max(0, k), 0))
                r.pose(f'fk1{s}', (0, 60*max(0, -k), 0))
            r.pose(B, (0, -20*max(0, k)+12*max(0, -k), 0), (.2*max(0, k)-.08*max(0, -k), 0, .16*max(0, k)-.06*max(0, -k)))
            r.pose(fore, (0, -8*k, 0))
            r.pose(rear, (0, 6*k, 0))
        else:
            fl(p, 66)
            hl(p, 66)
            r.pose(B, (0, 8*cos(p), 0), (0, 0, .1*leap(p)-.03))
            r.pose(fore, (0, -9*c+4, 0))
            r.pose(rear, (0, 13*c-4, 0))
        r.pose(h, (0, 10*c*(not attack)-6+14*k, 0))
        r.pose(j, (0, 8+30*max(0, k), 0))
        for i, b in enumerate(tail):
            r.pose(b, (0, 9+11*cos(p-.1*i), 12*sin(p-.1*i)))
        for i, b in enumerate(petals):
            f = (p+i/6) % 1
            r.pose(b, (300*f, 200*f, 90*i), (-.12-.3*f, (.17 if i % 2 else -.17)*(.6+.6*f), .1-.34*f*f), scale=max(.02, 1.1-.8*f))
    return r, r.animate(pose, .8, 14)


@enemy
def bramble_boar():
    hide, dark = '#8d4a5a', '#552a3a'
    r = model(.36, .4, .25)
    trot = quadruped_run(r, .2, .13, .35)
    r.fur(B, (-.05, 0, .02), (.33, .215, .21), hide)
    r.fur(B, (.14, 0, .07), (.2, .205, .2), hide, outline=False)
    h = r.bone('head', B, (.309, 0, .018))
    r.mane(h, O, (.17, .155, .15), hide)
    r.cone(h, (.08, 0, -.02), (.25, 0, -.06), .11, .08, hide)
    r.muzzle(h, (.255, 0, -.06), (.035, .085, .075), P)
    eyes(r, h, .122, .118, .061, .044, '#ffbc4c', glow=1.7)
    for s in S:
        r.ball(h, (.285, .032*s, -.055), (.014, .016, .022), INK, outline=False)
        r.horn(h, (-.04, .1*s, .1), (-.09, .19*s, .22), .06, .004, dark)
        r.tendril(h, [(.16, .085*s, -.09), (.25, .16*s, -.09), (.31, .165*s, .03)], .04, .012, W)
    # What is left of somebody's fence
    fence = r.bone('fence', h, (.29, 0, -.076), (0, 23, 0))
    r.boards(fence, (.0, 0, .03), (.03, .5, .045), '#fff8e6', (7, 0, 0), bevel=.006)
    for i, tilt in enumerate((14, -8, 5, -17)):
        y = -.19+.127*i
        r.box(fence, (.02, y, .0), (.03, .075, .27), '#fff8e6', (tilt, 0, 0), bevel=.006)
        r.cone(fence, (.02, y-.13*.0174*tilt, .13), (.02, y-.19*.0174*tilt, .2), .052, .004, '#fff8e6', seg=4)
    # And of the hedge
    hedge = r.bone('hedge', B, (-.06, 0, .16))
    for i, (x, y, z, u) in enumerate(((.13, 0, .08, .14), (-.02, .09, .08, .14), (-.03, -.09, .09, .14), (-.17, .02, .06, .14), (.02, 0, .18, .13), (-.13, 0, .17, .1), (.12, .1, .03, .1), (.12, -.1, .03, .1))):
        r.ball(hedge, (x, y, z), u, (G, '#2f9a4a')[i % 2])
    for i in range(13):
        t = i*.618
        u = .25+.7*(i/13)
        x, y = -.02+.24*u*cos(t), .2*u*sin(t)
        z = .1+.22*(1-u*u)**.5
        if i % 3 == 0:
            berry(r, hedge, x*1.05, y*1.05, z+.02)
        elif i % 3 == 1:
            r.cone(hedge, (x*.8, y*.8, z*.85), (x*1.5+.02, y*1.6, z*1.45), .036, 0, W)
        else:
            leaf(r, hedge, (x, y, z), .15, L, (0, -30, t*360))
    for s in S:
        r.path(hedge, [(.16, .06*s, .1), (.1, .16*s, .3), (-.05, .2*s, .3), (-.14, .19*s, .12), (-.2, .2*s, -.03)], .024, .02, L)
    t = r.bone('tail', B, (-.36, 0, .07))
    r.path(t, [O, (-.07, 0, .05), (-.1, .04, .0), (-.15, .02, .06)], .024, .014, dark)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p, 52)
        r.pose(B, (3*sin(p), 9*cos(p)+10*max(0, -k)-12*max(0, k), 0), (.14*k, 0, .085*leap(p)))
        r.pose(h, (0, 12-9*cos(p-.08)*(not attack)+26*max(0, -k)-52*max(0, k), 0), (0, 0, .05*max(0, k)))
        r.pose(fence, (4*sin(2*p), 5*cos(2*p), 0))
        r.pose(hedge, (4*sin(p-.1), 5*cos(p-.12), 0), scale=1+.03*sin(2*p))
        r.pose(t, (0, 30*cos(2*p), 0))
    return r, r.animate(pose, 1.34, 8)


def quadruped_run(r, x, y, z):
    """Short thick legs that gallop."""
    run = gallop(r, B, x, -x-.02, y, z, .058, '#8d4a5a', '#552a3a', INK)
    return run


@enemy
def sprinting_snail():
    skin, shell = '#ffd9a0', '#ee2f3f'
    r = model(.02, .42, .21)
    r.shell(B, (-.02, 0, .06), (.4, .15, .085), skin)
    r.ball(B, (-.33, 0, .035), (.18, .09, .05), skin)
    n = r.bone('neck', B, (.24, 0, .08))
    r.path(n, [(-.05, 0, -.02), (.06, 0, .1), (.11, 0, .24)], .125, .1, skin)
    h = r.bone('head', n, (.12, 0, .26))
    r.shell(h, O, (.13, .125, .11), skin)
    r.limb(h, (.115, -.05, -.035), (.125, .05, -.03), .016, .016, '#a4493a', outline=False)
    stalks = pair(r, 'stalk', .03, .055, .08, h)
    for s, b in zip(S, stalks):
        r.limb(b, O, (.03, .03*s, .13), .035, .03, skin)
        r.ball(b, (.035, .035*s, .17), .066, '#ffffff')
        r.cone(b, (.03, .035*s, .17), (.1, .037*s, .175), .078, .072, GOLD)
        r.ball(b, (.1, .037*s, .175), (.02, .062, .062), '#8fe0ff', outline=False)
        r.ball(b, (.117, .037*s, .172), (.012, .028, .034), INK, outline=False)
        r.limb(b, (.04, .1*s, .17), (-.05, .06*s, .16), .02, .018, '#7a4a28')
    # Shell with stripes, and the number on a plate
    c = r.bone('shell', B, (-.08, 0, .33))
    for i in range(7):
        t = i/6
        w = .055+.115*sin(t*.5)
        r.capped(c, (-.004, -.16+.32*t-.028, 0), (-.004, -.16+.32*t+.028, 0), (.19+.075*sin(t*.5)), (.19+.075*sin(min(1, t+.05)*.5)), (shell, W)[i % 2], seg=24)
    for s in S:
        r.cone(c, (0, .17*s, 0), (0, .2*s, 0), .165, .15, '#ffffff', seg=24)
        ink = lambda pts: r.path(c, [(s*-1*x, .206*s, z) for x, z in pts], .022, .022, INK, outline=False)
        ink([(-.085, .04), (-.045, .085), (-.045, -.085)])
        ink([(.1, .085), (.025, .085), (.02, .01), (.075, .015), (.095, -.035), (.07, -.08), (.015, -.075)])
    # Two firework rockets
    flames = []
    for s in S:
        r.cone(c, (-.2, .29*s, -.06), (.13, .29*s, -.06), .068, .068, (U, '#ffb800')[s > 0])
        r.cone(c, (.13, .29*s, -.06), (.27, .29*s, -.06), .088, .004, R)
        for x in (-.12, .04):
            r.ring(c, (x, .29*s, -.06), .066, .018, W, FRONT)
        r.limb(c, (0, .2*s, -.03), (0, .28*s, -.05), .03, .03, '#7a4a28')
        f = r.bone(f'flame{s}', c, (-.2, .29*s, -.06))
        for l, u, col, g in ((.3, .075, '#ff5a1f', 1.3), (.2, .055, '#ffb62e', 1.7), (.11, .035, '#fff6c4', 2.2)):
            r.cone(f, O, (-l, 0, 0), u, .004, col, glow=g, outline=False)
        flames.append(f)
    sparks = [r.bone(f'spark{i}', c, (-.36, 0, -.06)) for i in range(6)]
    for i, b in enumerate(sparks):
        r.ball(b, O, .028, ('#ffe45a', '#ff8a2a')[i % 2], glow=1.8, outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (0, -3+4*sin(2*p)*(1-abs(k))-6*max(0, -k)+5*max(0, k), 0), (.24*max(0, k)-.1*max(0, -k), 0, .02+.03*abs(sin(2*p))), (1+.07*sin(2*p), 1, 1-.05*sin(2*p)))
        r.pose(n, (0, 16+7*cos(2*p)-34*max(0, k), 0), (-.1*max(0, k), 0, -.03*max(0, k)))
        r.pose(h, (0, -6-7*cos(2*p)-10*max(0, k), 0))
        for i, b in enumerate(stalks):
            r.pose(b, (0, -30-12*cos(2*p-.12*i), 0))
        r.pose(c, (3*sin(2*p), 4*cos(2*p-.1)*(1-abs(k))+12*max(0, k)-6*max(0, -k), 0), (.17*max(0, k)-.04*max(0, -k), 0, .03*max(0, k)), 1+.08*max(0, k))
        for i, b in enumerate(flames):
            u = 1+.35*sin(3*p+.3*i)+.7*max(0, k)-.4*max(0, -k)
            r.pose(b, (0, 0, 0), scale=(u, 1+.12*sin(4*p), 1+.12*sin(4*p)))
        for i, b in enumerate(sparks):
            f = (2*p+i/6) % 1
            r.pose(b, loc=(-.26*f, (.29 if i % 2 else -.29)+.07*sin(i/5), .05*sin(i/3)-.1*f*f), scale=max(.02, 1.2*(1-f)))
    return r, r.animate(pose, .92, 13)


@enemy
def beetle_chariot():
    bronze, shine, dark = '#d98a35', '#18a7a0', '#0d5f6b'
    r = model(.0, .47, .3)
    car = r.bone('car', B, (-.27, 0, .2))
    # The car: a curved front, open at the back
    for i in range(-4, 5):
        t = i*.062
        hi = .3-.012*i*i
        r.bind(car, (.17*cos(t)-.02, .19*sin(t), .05+hi/2), (.05, .075, hi), (bronze, '#f0b14d')[i % 2], (0, 0, t*360), bevel=.012, metal=.5)
    r.boards(car, (-.03, 0, .03), (.3, .36, .05), '#8d4f22', bevel=.015)
    r.box(car, (-.18, 0, .05), (.03, .42, .07), GOLD, bevel=.012)
    for i in range(-4, 4):
        a, b = i*.062, (i+1)*.062
        r.limb(car, (.175*cos(a)-.02, .195*sin(a), .36-.012*i*i), (.175*cos(b)-.02, .195*sin(b), .36-.012*(i+1)**2), .028, .028, GOLD)
    wheels = []
    for s in S:
        w = r.bone(f'wheel{s}', car, (-.05, .235*s, -.02))
        r.ring(w, O, .145, .03, GOLD, SIDE)
        for i in range(6):
            t = i/6
            r.limb(w, O, (.14*cos(t), 0, .14*sin(t)), .02, .02, bronze)
            r.cone(w, (.15*cos(t+.08), 0, .15*sin(t+.08)), (.23*cos(t+.08), 0, .23*sin(t+.08)), .035, .003, I)
        r.cone(w, O, (0, .16*s, 0), .05, .004, I)
        wheels.append(w)
    # The coachman is also beetles
    m = r.bone('driver', car, (-.04, 0, .06))
    r.fluted(m, [(.21, .0), (.19, .12), (.13, .28), (.12, .34), (.15, .42), (.13, .52), (.04, .6)], '#6c3a9c', n=20)
    r.capped(m, (.0, 0, .57), (-.12, 0, .66), .07, .01, '#6c3a9c')
    cols = ('#d070ee', '#a457dc', '#ff9cea')
    q = 0
    for ring, (u, z, n) in enumerate(((.215, .05, 9), (.185, .15, 8), (.155, .25, 7), (.15, .36, 7), (.15, .46, 7))):
        for i in range(n):
            t = (i+.5*(ring % 2))/n
            q += 1
            if cos(t) > (.93 if ring < 3 else .3):
                continue
            at = (u*cos(t), u*sin(t), z)
            r.ball(m, at, (.024, .042, .052), cols[q % 3], (0, 0, t*360))
            r.ball(m, (at[0]*1.08, at[1]*1.08, z+.05), (.02, .028, .02), INK, (0, 0, t*360), outline=False)
    r.ball(m, (.075, 0, .43), (.085, .115, .1), INK, outline=False)
    for s in S:
        r.ball(m, (.15, .045*s, .445), .034, '#ffe45a', glow=2, outline=False)
        r.path(m, [(.08, .05*s, .54), (.13, .11*s, .62), (.1, .17*s, .66)], .018, .014, INK)
    arms = r.bone('reins', m, (.05, 0, .3))
    for s in S:
        r.limb(arms, (0, .1*s, 0), (.15, .09*s, -.02), .042, .035, '#7d3fb0')
        r.ball(arms, (.16, .09*s, -.02), .042, '#e07bf0')
    # Two stag beetles in harness
    team, reins = [], []
    for s in S:
        b = r.bone(f'stag{s}', B, (.22, .15*s, .15))
        st = scuttle(r, b, 3, .15, .14, .1, INK, .024, f'k{s}_')
        r.shell(b, (-.05, 0, .02), (.19, .115, .1), shine, metal=.6)
        r.limb(b, (-.22, 0, .075), (.04, 0, .125), .012, .012, INK, outline=False)
        r.ball(b, (-.08, .05*s, .1), (.06, .02, .02), '#c8fff6', outline=False)
        r.ball(b, (.12, 0, .025), (.085, .1, .08), dark, metal=.5)
        r.ball(b, (.2, 0, .03), (.06, .08, .06), INK)
        r.ring(b, (.09, 0, .02), .1, .02, R, FRONT)
        g = r.bone(f'horn{s}', b, (.23, 0, .035))
        for q in S:
            r.path(g, [(0, .045*q, 0), (.07, .1*q, .03), (.16, .075*q, .07), (.2, .025*q, .09)], .032, .012, '#ffb13a')
            r.cone(g, (.09, .09*q, .04), (.12, .03*q, .055), .022, .002, '#ffb13a')
            r.ball(b, (.225, .06*q, .06), .024, Y, outline=False)
        reins.append((cord(r, f'rein{s}', arms, (.17, .09*s, -.02), .015, '#ffe9b8', outline=False), b))
        team.append((b, st, g, s))
    r.limb(B, (-.12, 0, .2), (.22, 0, .18), .024, .024, '#8d4f22')

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (0, 0, 0), (.09*k, 0, 0))
        r.pose(car, (3*sin(2*p), 4*cos(2*p)-7*max(0, k), 0), (0, 0, .025*abs(sin(2*p))))
        for w in wheels:
            wheel(r, w, p)
        r.pose(m, (6*sin(p), -8+6*sin(2*p)*(1-abs(k))+14*k, 0), scale=(1+.03*sin(3*p), 1-.03*sin(3*p), 1))
        r.pose(arms, (0, 16*sin(2*p)*(1-abs(k))-34*max(0, -k)+14*max(0, k), 0))
        for b, st, g, s in team:
            st(2*p+.25*s)
            r.pose(b, (0, 5*sin(2*p+.25*s)*(1-abs(k))+9*max(0, -k)-20*max(0, k), 0), (.05*sin(p+.25*s)*(1-abs(k))+.13*max(0, k)-.03*max(0, -k), 0, .025*abs(sin(2*p+.2*s))+.05*max(0, k)))
            r.pose(g, (0, 16*max(0, -k)-34*max(0, k), 6*sin(2*p)*(1-abs(k))), scale=1+.15*max(0, k))
        for b, to in reins:
            lead(r, b, to, (.07, 0, .12))
    return r, r.animate(pose, 1.18, 8)


@enemy
def pumpkin_coach():
    skin, deep, glow = '#ff8a1c', '#d95f10', '#ffe14a'
    r = model(.46, .42, .36)
    for i in range(10):
        t = i/10
        r.ball(B, (.155*cos(t), .145*sin(t), 0), (.2, .19, .27), (skin, deep)[i % 2] if i not in (0,) else skin, (0, 0, t*360))
    r.tendril(B, [(0, 0, .22), (-.02, 0, .32), (-.09, .02, .39)], .06, .045, '#5b8f2c')
    for i in range(5):
        leaf(r, B, (0, 0, .245), .2, (L, '#3fae3a')[i % 2], (0, 14, i*72+30))
    # Carved face, lit from inside
    f = r.bone('face', B, (.315, 0, .02))
    for s in S:
        r.capped(f, (-.06, .105*s, .075), (.035, .115*s, .065), .085, .068, INK, seg=3, outline=False)
        r.cone(f, (-.05, .108*s, .075), (.045, .115*s, .062), .068, .05, glow, seg=3, glow=1.7, outline=False)
        r.limb(f, (.02, .05*s, .125), (-.03, .2*s, .18), .026, .022, deep)
    maw = r.bone('maw', f, (.0, 0, -.045))
    r.ball(maw, (-.03, 0, -.05), (.075, .19, .075), INK, outline=False)
    r.ball(maw, (-.01, 0, -.05), (.07, .165, .056), glow, glow=1.6, outline=False)
    for i in range(-2, 3):
        r.cone(maw, (.048-.012*i*i, .068*i, .012-.006*i*i), (.062-.012*i*i, .066*i, -.052), .034, .006, skin, seg=4)
    low = r.bone('low', maw, (0, 0, -.1))
    for i in (-1.5, -.5, .5, 1.5):
        r.cone(low, (.045-.012*i*i, .068*i, -.01+.006*i*i), (.058-.012*i*i, .066*i, .05), .034, .006, skin, seg=4)
    r.ball(low, (-.02, 0, -.035), (.075, .18, .04), skin)
    # Hares at the windows
    ears = []
    for s in S:
        r.cone(B, (-.06, .29*s, .06), (-.06, .345*s, .05), .115, .1, GOLD, seg=20)
        r.cone(B, (-.06, .34*s, .05), (-.06, .352*s, .05), .082, .082, INK, outline=False)
        r.ball(B, (-.06, .35*s, .03), (.055, .04, .05), T)
        for q in S:
            r.ball(B, (-.06+.024*q, .388*s, .04), .013, W, outline=False)
            e = r.bone(f'ear{s}{q}', B, (-.06+.035*q, .35*s, .06))
            r.ball(e, (0, .02*s, .09), (.028, .022, .1), T, (-10*s, 12*q, 0))
            r.ball(e, (0, .036*s, .09), (.016, .014, .07), P, (-10*s, 12*q, 0), outline=False)
            ears.append((e, s, q))
    # Curled vine wheels, and the legs that really carry it
    wheels = []
    for x in S:
        for s in S:
            w = r.bone(f'w{x}{s}', B, (.2*x, .31*s, -.24))
            r.path(w, [(.13*(1-i/15)**.6*cos(i/8), 0, .13*(1-i/15)**.6*sin(i/8)) for i in range(15)], .03, .018, GOLD)
            r.ring(w, O, .13, .022, GOLD, SIDE)
            leaf(r, w, (.13, 0, 0), .11, L, (90, 0, 60), BLADE)
            wheels.append(w)
    legs = []
    for i in range(6):
        s = 1 if i % 2 else -1
        x = (.21, 0, -.21)[i//2]
        a = r.bone(f'leg{i}', B, (x, .16*s, -.18))
        r.path(a, [O, (.02, .07*s, -.07), (-.01, .06*s, -.17), (.03, .08*s, -.255)], .05, .036, '#4fa534')
        r.cone(a, (.0, .07*s, -.13), (-.06, .1*s, -.1), .028, 0, W)
        r.limb(a, (.03, .08*s, -.255), (.12, .085*s, -.262), .036, .02, '#4fa534')
        legs.append((a, i/6+(.5 if s > 0 else 0)))

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5*sin(p), 4*cos(2*p)-16*max(0, -k)+20*max(0, k), 0), (.15*k, 0, .045*abs(sin(p))+.03*max(0, -k)))
        r.pose(f)
        gape = .12+.12*sin(2*p) if not attack else max(0, -k)*1.0-.05*max(0, k)
        r.pose(maw, scale=(1, 1, 1+.9*gape))
        r.pose(low, (0, 14*gape, 0), (0, 0, -.055*gape))
        for e, s, q in ears:
            r.pose(e, (-s*(8+12*sin(2*p+.1*q)), 16*cos(p+.2*q), 0))
        for w in wheels:
            wheel(r, w, p)
        for a, u in legs:
            r.pose(a, (0, -34*sin(p+u), 0), (0, 0, .05*max(0, cos(p+u))))
    return r, r.animate(pose, 1.37, 3)


def can_hen():
    r = model(.27, .36, .23)
    r.fluted(B, [(.23, 0), (.24, .02), (.21, .3), (.19, .34)], U, (-.05, 0, -.02))
    r.ring(B, (-.05, 0, .02), .23, .025, I)
    r.ring(B, (-.05, 0, .31), .195, .028, I)
    r.ball(B, (-.05, 0, .3), (.18, .18, .03), '#5cc8f0', outline=False)
    r.path(B, [(-.1, 0, .31), (-.13, 0, .5), (-.3, 0, .5), (-.36, 0, .3), (-.25, 0, .1)], .028, .028, I)
    neck = r.bone('neck', B, (.12, 0, .07))
    r.capped(neck, O, (.27, 0, .36), .07, .045, U)
    r.ring(neck, (.13, 0, .175), .064, .018, I, (0, 37, 0))
    head = r.bone('head', neck, (.28, 0, .38))
    r.plume(head, O, (.13, .125, .125), W)
    r.cone(head, (.09, 0, -.01), (.15, 0, -.02), .06, .1, A)
    r.ball(head, (.155, 0, -.02), (.022, .095, .095), Y)
    for y, z in ((0, 0), (.045, .03), (-.045, .03), (.03, -.045), (-.03, -.045)):
        r.ball(head, (.178, y, z-.02), .013, K, outline=False)
    eyes(r, head, .05, .095, .065, .045, W)
    for x, h in ((-.06, .08), (0, .11), (.06, .08)):
        r.ball(head, (x, 0, .12), (.045, .035, h), R)
    wings = pair(r, 'wing', -.03, .22, .17)
    for s, w in zip(S, wings):
        r.plume(w, (-.06, s*.02, -.03), (.18, .045, .11), W)
        r.ball(w, (-.17, s*.02, -.03), (.09, .035, .06), T)
    for i in (-1, 0, 1):
        r.cone(B, (-.24, i*.06, .16), (-.45, i*.13, .27), .06, .02, (W, T, W)[i+1])
    legs = pair(r, 'leg', -.03, .09, 0)
    for g in legs:
        r.cone(g, O, (0, 0, -.23), .032, .026, A)
        r.ball(g, (.05, 0, -.25), (.11, .075, .025), A)
    drops = [r.bone(f'drop{i}', head, (.18, 0, -.03)) for i in range(3)]
    for b in drops:
        r.ball(b, O, (.03, .03, .04), '#5cc8f0')

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (5*sin(p), 8*k, 0), (.05*k, 0, .05*abs(sin(p))))
        for s, g in zip(S, legs):
            r.pose(g, (0, 44*s*sin(p)*(1-abs(k))-8*k, 0), (0, 0, .06*max(0, s*cos(p))*(1-abs(k))))
        r.pose(neck, (0, 7*sin(2*p)*(1-abs(k))+34*k, 0))
        r.pose(head, (0, -5*sin(2*p)-12*k, 0))
        flap(r, wings, 2*p, 16, 12)
        for i, b in enumerate(drops):
            q = (p+i/3) % 1
            r.pose(b, loc=(.09*q, (i-1)*.06, -.3*q*q), scale=max(.02, sin(q/2)))
    return r, r.animate(pose, .87, 10)


def mower_lizard():
    r = model(.17, .5, .26)
    legs = []
    r.scales(B, (-.06, 0, .06), (.3, .15, .12), L)
    for i in range(4):
        r.cone(B, (-.24+.12*i, 0, .15), (-.29+.12*i, 0, .27), .05, .005, G)
    tail = [r.bone('tail0', B, (-.3, 0, .06))]
    r.limb(tail[0], O, (-.2, 0, -.02), .1, .07, L)
    tail.append(r.bone('tail1', tail[0], (-.2, 0, -.02)))
    r.limb(tail[1], O, (-.22, 0, 0), .07, .02, G)
    r.bind(B, (.27, 0, .09), (.32, .44, .15), R, bevel=.05)
    r.box(B, (.21, 0, .2), (.17, .2, .13), K, bevel=.03)
    r.ball(B, (.16, 0, .28), (.05, .05, .03), Y)
    eyes(r, B, .351, .17, .31, .074, '#ff9d26')
    for s in S:
        r.capped(B, (.27, s*.16, .15), (.27, s*.16, .28), .07, .07, L)
        r.ball(B, (.29, s*.16, .3), .089, L)
    reel = r.bone('reel', B, (.47, 0, .03))
    r.cone(reel, (0, -.21, 0), (0, .21, 0), .035, .035, K)
    for i in range(5):
        a = i/5
        r.box(reel, (.075*cos(a), 0, .075*sin(a)), (.12, .4, .025), I, (0, -72*i+15, 0), metal=1)
    for s in S:
        w = r.bone('wheel'+str(s), B, (.27, s*.26, -.05))
        r.cone(w, (0, -.035, 0), (0, .035, 0), .12, .12, K)
        r.cone(w, (0, -.042, 0), (0, .042, 0), .06, .06, Y)
        r.box(w, (.045, 0, 0), (.03, .09, .03), R)
        g = r.bone('leg'+str(s), B, (-.2, s*.13, .03))
        r.limb(g, O, (.02, s*.1, -.08), .055, .045, G)
        r.ball(g, (.05, s*.11, -.17), (.1, .06, .035), L)
        r.cone(g, (.02, s*.1, -.08), (.02, s*.11, -.17), .04, .035, G)
        legs.append(g)
    bits = [r.bone(f'bit{i}', B, (.4, .08*(i-1.5), .12)) for i in range(4)]
    for b in bits:
        r.box(b, O, (.09, .03, .03), G, bevel=0)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (3*sin(2*p), -9*max(0, -k), 5*sin(p)*(1-abs(k))), (.1*k, 0, .012*abs(sin(2*p))))
        r.pose(reel, (0, 360*p, 0))
        for i, t in enumerate(tail):
            r.pose(t, (0, 0, 24*sin(p, -.12*i-.1)))
        for s, g in zip(S, legs):
            r.pose('wheel'+str(s), (0, 360*p, 0))
            r.pose(g, (0, 38*s*sin(p), 0), (0, 0, .04*max(0, s*cos(p))))
        for i, b in enumerate(bits):
            q = (p+i/4) % 1
            r.pose(b, (300*q, 200*q, 0), (-.3*q, 0, .34*sin(q/2)), max(.02, sin(q/2)))
    return r, r.animate(pose, 1.14, 9)


ENEMIES['can_hen'] = (can_hen, 128, 1.6, True)
ENEMIES['mower_lizard'] = (mower_lizard, 128, 1.6, True)

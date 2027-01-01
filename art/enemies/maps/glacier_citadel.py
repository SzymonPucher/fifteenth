"""Glacier Citadel - the involuntary air force."""

from carving import CarvedRig, eyes, mouth
from enemies import sin, cos, swing, INK
from bodies import quadruped, bob, flap, sway, cord, lead

W, I, D, N = '#f1faff', '#89deff', '#2466a5', '#28273a'
G, R, A, L = '#ffc244', '#e33340', '#ff8223', '#874730'
T, P, S = '#42bdba', '#ffe1a2', '#abc2d6'
B = 'body'
O = (0, 0, 0)
SIDES = (-1, 1)


def model(z=0.7, x=0.23, y=0.16, line=0.012):
    r = CarvedRig()
    r.shadow(x, y)
    r.bone(B, loc=(0, 0, z))
    return r


def pair(r, name, x, y, z, parent=B):
    return [r.bone(name + str(s), parent, (x, s * y, z)) for s in SIDES]


def goggles(r, b, x, y, z, size, rim=G):
    for s in SIDES:
        r.ball(b, (x, y * s, z), (0.6 * size, size, size), rim, metal=0.6)
        r.ball(b, (x + 0.33 * size, y * s, z), (0.52 * size, 0.78 * size, 0.77 * size), N, outline=False)
        r.ball(b, (x + 0.75 * size, y * s - 0.16 * size, z + 0.27 * size), 0.24 * size, I, outline=False)


def badger(r, b):
    """A badger's head: a long white muzzle, a black stripe through each eye, and a bobble hat."""
    r.mane(b, O, (0.22, 0.2, 0.185), W)
    r.cone(b, (0.1, 0, -0.03), (0.36, 0, -0.075), 0.13, 0.062, W)
    for s in SIDES:
        r.path(b, [(-0.06, 0.15 * s, 0.05), (0.12, 0.135 * s, 0.045), (0.25, 0.085 * s, -0.02)], 0.062, 0.032, INK, outline=False)
        r.ball(b, (-0.07, 0.185 * s, 0.1), (0.05, 0.06, 0.075), N)
        r.ball(b, (-0.055, 0.2 * s, 0.1), (0.04, 0.035, 0.045), W, outline=False)
    r.ball(b, (0.37, 0, -0.06), (0.05, 0.062, 0.05), INK)
    r.ball(b, (-0.07, 0, 0.165), (0.165, 0.165, 0.12), R)
    r.ring(b, (-0.07, 0, 0.15), 0.155, 0.032, W)
    r.ball(b, (-0.1, 0, 0.3), 0.066, G)

def ski_badger():
    r = model(0.4, 0.48, 0.29)
    r.fur(B, O, (0.22, 0.215, 0.28), '#6f8092', (0, 18, 0))
    r.ball(B, (0.1, 0, -0.03), (0.15, 0.15, 0.22), W, (0, 18, 0))
    h = r.bone('mask', B, (0.12, 0, 0.263))
    badger(r, h)
    eyes(r, h, 0.175, 0.105, 0.06, 0.042, W)
    goggles(r, h, 0.085, 0.075, 0.185, 0.066, T)
    r.ring(B, (0.061, 0, 0.15), 0.19, 0.048, R)
    scarf = r.bone('scarf', B, (-0.11, 0, 0.16))
    r.shroud(scarf, [(0, 0), (-0.47, 0.17), (-0.41, 0.09), (-0.5, 0.04), (0, -0.096)], 0.049, R, rot=(90, 0, 0))
    skis = pair(r, 'ski', 0, 0.144, 0.035, 'root')
    poles = pair(r, 'pole', 0.044, 0.295, 0.01)
    for s, f, b in zip(SIDES, skis, poles):
        r.shroud(
            f,
            [(-0.53, -0.028), (0.48, -0.028), (0.63, 0.097), (0.46, 0.036), (-0.53, 0.036)],
            0.117,
            L,
            rot=(90, 0, 0),
        )
        r.ball(f, (0, 0, 0.093), (0.164, 0.084, 0.093), INK)
        r.limb(B, (0, s * 0.14, 0.065), (0.044, s * 0.295, 0.01), 0.078, 0.073, '#6f8092')
        r.cone(b, (0, 0, 0.135), (0, 0, -0.47), 0.036, 0.026, G)
        r.ring(b, (0, 0, -0.38), 0.075, 0.024, R)
        r.ball(b, O, 0.076, R)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (7 * sin(p) * (1 - abs(k)), 20 * max(0, k) - 12 * max(0, -k) + 5 * cos(2 * p) * (1 - abs(k)), 0), (0.06 * k, 0, 0.025 * cos(2 * p)))
        r.pose(scarf, (0, 16 * sin(2 * p), 15 * cos(p)))
        for s, f, b in zip(SIDES, skis, poles):
            r.pose(f, loc=(0.09 * s * sin(p), 0, 0))
            if attack and s < 0:
                r.pose(b, (s * 8 * (1 - abs(k)), (21 - 40 * cos(p)) * (1 - abs(k)) - 40 * max(0, -k) - 100 * max(0, k), 0),
                       (0.2 * max(0, k) - 0.12 * max(0, -k), 0, 0.12 * abs(k)))
            else:
                r.pose(b, (s * 8, 21 + s * 40 * cos(p), 0))

    return r, r.animate(pose, .86, 5)


def strapped_penguin():
    r = model()
    r.plume(B, O, (0.218, 0.18, 0.263), INK, (0, 36, 0))
    r.ball(B, (0.092, 0, -0.067), (0.16, 0.154, 0.218), W, (0, 36, 0))
    r.plume(B, (0.13, 0, 0.16), 0.175, N)
    goggles(r, B, 0.274, 0.087, 0.197, 0.085)
    r.cone(B, (0.25, 0, 0.104), (0.46, 0, 0.069), 0.074, 0, A)
    r.cone(B, (-0.163, -0.218, 0.173), (-0.163, 0.218, 0.173), 0.066, 0.066, D)
    wings = pair(r, 'spar', 0, 0.135, 0.047)
    for s, b in zip(SIDES, wings):
        r.ball(B, (-0.178, s * 0.093, -0.206), (0.126, 0.066, 0.043), A)
        r.ring(B, (-0.163, s * 0.124, 0.173), 0.067, 0.016, P, (90, 0, 0))
        r.shroud(b, [(0.15, 0), (0.138, s * 0.48), (-0.245, s * 0.522), (-0.128, 0)], 0.033, P)
        r.cone(b, (0.148, 0, 0.02), (0.139, s * 0.51, 0.02), 0.023, 0.022, L)
        r.cone(b, (0.136, 0, 0.022), (-0.238, s * 0.509, 0.022), 0.019, 0.016, L)
        r.ball(b, (0, 0.125 * s, 0.046), (0.084, 0.163, 0.043), N)
        r.box(b, (0, s * 0.159, 0.054), (0.19, 0.052, 0.086), L)

    def pose(p, attack):
        r.pose(B, (7 * cos(p), -9 * sin(p), 0), (0.033 * cos(p), 0, -0.07 * sin(p)))
        flap(r, wings, p, 39, 9)

    return r, r.animate(pose, .79, -4)


def dispatch_swallow():
    r = model(0.63, 0.14, 0.08, 0.008)
    r.cone(B, (-0.155, 0, 0), (0.353, 0, 0), 0.079, 0, P, seg=4)
    wings = pair(r, 'fold', 0, 0, 0)
    for s, b in zip(SIDES, wings):
        r.shroud(b, [(0.351, 0), (-0.23, 0.326 * s), (-0.094, 0)], 0.019, P)
        r.cone(b, (0.294, 0, 0.012), (-0.132, s * 0.051, 0.023), 0.006, 0.019, W, seg=3)
        for j in range(3):
            r.box(
                b,
                (-0.088 + j * 0.04, s * 0.114, 0.015),
                (0.012, 0.137 - j * 0.028, 0.009),
                N,
                bevel=0,
                outline=False,
            )
        r.shroud(B, [(-0.055, 0), (-0.395, 0.175 * s), (-0.204, 0)], 0.02, P)
        r.ball(B, (0.175, s * 0.032, 0.028), 0.026, INK, outline=False)
    r.ball(B, (0.034, 0, 0.059), (0.074, 0.073, 0.028), R)

    def pose(p, attack):
        r.pose(B, (29 * sin(p), 5 * cos(2 * p), 9 * cos(p)), (0, 0.072 * cos(p), 0.04 * sin(2 * p)))
        flap(r, wings, p, 7, 13)

    return r, r.animate(pose, .6, 5)


def feathers(r, b, s, length, width, color=W):
    r.plume(b, (0, s * length * 0.4, 0), (width, length * 0.51, 0.055), color)
    for j in range(4):
        r.ball(
            b,
            (-width * (0.69 - j * 0.44), s * length * (0.55 + 0.074 * j), -0.021),
            (0.065, length * 0.29, 0.037),
            color,
            (0, 0, s * (29 - 7 * j)),
        )


def goggles_owl():
    r = model()
    r.plume(B, O, (0.243, 0.211, 0.242), W)
    r.ball(B, (-0.22, 0, -0.05), (0.15, 0.13, 0.075), W)
    for j in (-1, 0, 1):
        r.ball(B, (-0.4, j * 0.1, -0.06), (0.16, 0.058, 0.03), (S, W)[j == 0], (0, 0, -j * 20))
    h = r.bone('pilot', B, (0.091, 0, 0.193))
    r.plume(h, O, (0.2, 0.225, 0.2), W)
    r.ball(h, (-0.035, 0, 0.1), (0.19, 0.225, 0.14), L)
    wings = pair(r, 'silent', 0, 0.162, 0.024)
    for s, b in zip(SIDES, wings):
        r.ball(h, (0, 0.21 * s, 0.01), (0.09, 0.04, 0.13), L)
        feathers(r, b, s, 0.76, 0.22)
        r.plume(b, (0.03, s * 0.62, -0.012), (0.15, 0.17, 0.04), S)
        for j in range(3):
            r.ball(
                b, (-0.1 + j * 0.09, s * (0.33 + 0.05 * j), 0.05), (0.035, 0.055, 0.016), N, outline=False
            )
    goggles(r, h, 0.165, 0.098, 0.045, 0.1)
    r.cone(h, (0.186, 0, -0.028), (0.292, 0, -0.123), 0.062, 0.009, A)
    r.ring(B, (0.071, 0, 0.06), 0.218, 0.037, R)
    pin = r.bone('pin', B, (0.287, 0, 0.016))
    r.ball(pin, O, (0.021, 0.096, 0.028), G)
    r.ball(pin, (0.023, 0, 0), 0.031, N)

    def pose(p, attack):
        r.pose(B, (12 * sin(p), 3 * cos(p), 0), (0, 0.04 * sin(p), -0.075 * sin(p)))
        r.pose(h, (-11 * sin(p), 0, 22 * cos(p)))
        r.pose(pin, (360 * p, 0, 0))
        for s, b in zip(SIDES, wings):
            r.pose(b, (s * (8 + 38 * sin(p)), 6 * sin(p), -s * 13))

    return r, r.animate(pose, 1.04, -17)


def icicle_wasp():
    r = model(0.63, 0.131, 0.079, 0.007)
    for j in range(4):
        r.shell(B, (-0.05 * j, 0, -0.014 * j), (0.068, 0.086 - 0.006 * j, 0.09 - 0.006 * j), D if j % 2 else W)
    r.horn(B, (-0.165, 0, -0.036), (-0.373, 0, -0.151), 0.067, 0, I, seg=5, alpha=0.84)
    r.shell(B, (0.124, 0, 0.022), 0.105, D)
    eyes(r, B, 0.181, 0.067, 0.048, 0.048, G)
    wings = pair(r, 'buzz', 0.03, 0.04, 0.05)
    for s, b in zip(SIDES, wings):
        r.cone(B, (0.153, s * 0.04, 0.094), (0.202, s * 0.082, 0.198), 0.016, 0.005, N)
        r.ball(b, (-0.056, 0.125 * s, 0), (0.084, 0.172, 0.022), I, (0, 0, s * 25), alpha=0.7)
        r.cone(b, O, (-0.119, 0.246 * s, 0), 0.014, 0.005, W)
        for j in range(2):
            r.cone(B, (0.056 - 0.062 * j, s * 0.047, 0), (-0.02 - 0.08 * j, s * 0.113, -0.123), 0.018, 0.004, N)

    def pose(p, attack):
        r.pose(B, (0, 13 * sin(p), 12 * cos(p)), (0.042 * cos(p), 0, 0.045 * sin(p)))
        flap(r, wings, 3 * p + 0.09, 41, 33)

    return r, r.animate(pose, .73, 9)


def winged_pike():
    r = model(0.72, 0.31)
    green = '#49935b'
    r.scales(B, O, (0.422, 0.144, 0.158), green)
    r.ball(B, (0.357, 0, 0.023), (0.224, 0.144, 0.094), green)
    eyes(r, B, 0.346, 0.126, 0.089, 0.056, G)
    jaw = r.bone('snap', B, (0.204, 0, -0.057))
    r.ball(jaw, (0.189, 0, 0), (0.213, 0.128, 0.045), P)
    tail = r.bone('fin', B, (-0.285, 0, 0))
    r.fin(
        tail,
        [
            (0, -0.082),
            (-0.15, -0.045),
            (-0.363, -0.195),
            (-0.316, 0),
            (-0.363, 0.195),
            (-0.15, 0.045),
            (0, 0.082),
        ],
        0.056,
        I,
        rot=(90, 0, 0),
    )
    wings = pair(r, 'swan', 0.113, 0.104, 0.082)
    for s, b in zip(SIDES, wings):
        feathers(r, b, s, 0.56, 0.165)
        for j in range(5):
            x = 0.306 + 0.056 * j
            r.cone(B, (x, s * 0.09, -0.011), (x, s * 0.09, -0.102), 0.025, 0, W, seg=5, outline=False)
            r.cone(
                jaw, (x - 0.174, s * 0.089, 0.013), (x - 0.174, s * 0.089, 0.074), 0.021, 0, W, outline=False
            )
            r.ball(B, (-0.233 + 0.087 * j, s * 0.132, 0.031 * (-1) ** j), 0.032, '#d4ea6b', outline=False)

    def pose(p, attack):
        r.pose(B, (0, 5 * cos(p), 12 * sin(p)), (0, 0, -0.06 * sin(p)))
        r.pose(tail, (0, 0, 36 * sin(p - 0.2)))
        r.pose(jaw, (0, 7 + 27 * max(0, sin(p)), 0))
        flap(r, wings, p + 0.08, 42, 8)

    return r, r.animate(pose, .98, 14)


def cloud_sheep():
    r = model(0.78, 0.28, 0.18)
    r.fur(B, O, (0.423, 0.287, 0.249), W)
    for j in range(10):
        r.ball(
            B,
            (0.34 * cos(j / 10), 0.218 * sin(j / 10), 0.051 * sin(3 * j / 10)),
            0.164 + 0.041 * cos(4 * j / 10),
            W,
            outline=False,
        )
    for j in range(8):
        r.ball(B, (0.28 * cos(j / 8), 0.18 * sin(j / 8), -0.13), 0.13 + 0.02 * (-1) ** j, ('#8ea9c4', S)[j % 2])
    r.ball(B, (-0.124, 0, 0.142), 0.224, W, outline=False)
    h = r.bone('doze', B, (0.48, 0, 0.022))
    r.mane(h, O, (0.168, 0.171, 0.187), N)
    for s in SIDES:
        r.ball(h, (0, s * 0.188, 0.084), (0.061, 0.101, 0.05), N, (s * -22, 0, 0))
        r.ball(h, (0.152, s * 0.076, 0.027), (0.024, 0.048, 0.017), P, outline=False)
    r.ball(h, (0.06, 0, 0.153), (0.099, 0.139, 0.066), W)
    legs = []
    for x in [-0.215, 0.214]:
        legs += pair(r, 'leg' + str(x), x, 0.128, -0.12)
    for b in legs:
        r.limb(b, O, (0, 0, -0.193), 0.034, 0.058, N)
    flakes = []
    for j in range(5):
        f = r.bone('snow' + str(j), B, (-0.36 + j * 0.146, -0.1 * cos(j / 5), -0.24))
        flakes.append(f)
        for a in range(0, 180, 60):
            r.box(f, O, (0.15, 0.04, 0.036), W, (0, a, 0), outline=False, bevel=0, glow=1)

    def pose(p, attack):
        bob(r, B, p, 0.069, 0.056)
        r.pose(h, (0, -9 + 10 * cos(p), 0))
        for j, b in enumerate(legs):
            r.pose(b, (0, 12 + 21 * sin(p - j * 0.12), 0))
        for j, f in enumerate(flakes):
            u = (p + j / 5) % 1
            r.pose(f, (0, 0, 120 * u), (-0.143 * u, 0, -0.42 * u), max(0.001, sin(0.5 * u)))

    return r, r.animate(pose, 1.08, 7)


def bagpipe_goose():
    r = model()
    r.plume(B, (-0.102, 0, 0), (0.337, 0.243, 0.223), R)
    for j in [-1, 0, 1]:
        r.ring(
            B, (-0.102 + j * 0.168, 0, 0), 0.23 - 0.031 * abs(j), 0.024, '#175653', (0, 90, 0), outline=False
        )
        r.ring(B, (-0.07 + j * 0.168, 0, 0), 0.23 - 0.031 * abs(j), 0.009, G, (0, 90, 0), outline=False)
    r.ring(B, (-0.1, 0, 0), 0.246, 0.017, G, outline=False).scale.x = 1.34
    neck = r.bone('honk', B, (0.153, 0, 0))
    r.path(neck, [O, (0.114, 0, 0.095), (0.13, 0, 0.33), (0.21, 0, 0.391)], 0.105, 0.073, W)
    r.plume(neck, (0.222, 0, 0.39), 0.121, W)
    eyes(r, neck, 0.28, 0.085, 0.418, 0.03, INK, None)
    r.ball(neck, (0.373, 0, 0.372), (0.119, 0.067, 0.04), A)
    bill = r.bone('bill', neck, (0.296, 0, 0.355))
    r.ball(bill, (0.081, 0, 0), (0.104, 0.066, 0.029), A)
    wings = pair(r, 'elbow', 0.009, 0.193, 0.018)
    for s, b in zip(SIDES, wings):
        feathers(r, b, s, 0.399, 0.139)
    for j in range(3):
        pipe = r.bone('drone' + str(j), B, (-0.24, 0.131 * (j - 1), 0.115), (0, -32, 0))
        z = 0.31 + 0.086 * j
        r.fluted(pipe, [(0.039, 0), (0.032, z - 0.1), (0.065, z), (0.054, z + 0.01)], L)
        for t in [0.086, z]:
            r.ring(pipe, (0, 0, t), 0.044, 0.016, G)

    def pose(p, attack):
        r.pose(B, (4 * cos(p), 6 * sin(p), 0), (0, 0, -0.054 * sin(p)), (1, 1 + 0.054 * cos(2 * p), 1))
        r.pose(neck, (0, -11 * cos(2 * p), 0))
        r.pose(bill, (0, 23 + 22 * cos(2 * p), 0))
        flap(r, wings, p - 0.1, 54, -8)

    return r, r.animate(pose, 1.16, 8)


def kite_yeti():
    r = model(0.6, 0.3, 0.24)
    kite = r.bone('silk', B, (0, 0, 0.66), (0, -8, 0))
    r.shroud(kite, [(0.56, 0), (0, 0.56), (-0.62, 0), (0, -0.56)], 0.035, R)
    for x, y in [(0.55, 0), (0, 0.55)]:
        r.cone(kite, (-x, -y, 0.022), (x, y, 0.022), 0.024, 0.024, P)
    r.shroud(kite, [(0.28, 0), (0, 0.26), (-0.3, 0), (0, -0.26)], 0.015, G, (0, 0, 0.05))
    r.mane(B, O, (0.25, 0.27, 0.27), W)
    r.ball(B, (0.16, 0, 0.05), (0.17, 0.22, 0.2), D)
    eyes(r, B, 0.296, 0.093, 0.1, 0.06)
    mouth(r, B, (0.312, 0, -0.02), 0.13, 0.08)
    r.ball(B, (0.345, 0, 0.0), (0.016, 0.1, 0.03), W, outline=False)
    # He hangs from the bar with both arms, and the kite pulls at it with four lines.
    r.cone(B, (0.04, -0.37, 0.42), (0.04, 0.37, 0.42), 0.034, 0.034, L)
    legs = pair(r, 'kick', 0, 0.135, -0.17)
    for s, b in zip(SIDES, legs):
        r.path(B, [(0, 0.2 * s, 0.05), (0.01, s * 0.32, 0.2), (0.04, s * 0.25, 0.42)], 0.1, 0.078, W)
        r.ball(B, (0.04, s * 0.25, 0.42), 0.09, I)
        for x, y in [(0.38, 0.1), (-0.3, 0.12)]:
            r.cone(B, (0.04, s * 0.34, 0.42), (x, s * y, 0.65), 0.013, 0.013, P)
        r.limb(b, O, (-0.03, 0, -0.2), 0.105, 0.09, W)
        r.ball(b, (0.035, 0, -0.23), (0.14, 0.1, 0.06), I)
    train = []
    for j in range(3):
        b = r.bone('bow' + str(j), train[-1] if train else kite, (-0.1, 0, -0.085) if train else (-0.58, 0, 0))
        train.append(b)
        r.cone(b, O, (-0.1, 0, -0.085), 0.018, 0.018, P)
        for s in SIDES:
            r.cone(b, (-0.08, 0, -0.068), (-0.08, 0.1 * s, -0.068), 0.02, 0.066, G, seg=4)

    def pose(p, attack):
        r.pose(kite, (7 * cos(p), 6 * sin(2 * p), 0))
        r.pose(B, (13 * sin(p), -7 * cos(p), 0), (0, 0.083 * cos(p), 0.065 * sin(p)))
        sway(r, train, p, 18, 23)
        for s, b in zip(SIDES, legs):
            r.pose(b, (s * 14, 16 + s * 38 * cos(p), 0))

    return r, r.animate(pose, .94, -12)


def globe_beetle():
    r = model(0.65)
    r.shell(B, O, (0.293, 0.251, 0.123), N)
    r.shell(B, (0.244, 0, -0.016), 0.132, D)
    eyes(r, B, 0.328, 0.085, 0.007, 0.055, G)
    r.ring(B, (0, 0, 0.095), 0.235, 0.035, G, metal=0.8)
    r.ball(B, (0, 0, 0.125), (0.237, 0.235, 0.061), W)
    r.casing(B, (0, 0, 0.288), 0.294, I, alpha=0.22)
    # One castle of ice: a keep, four turrets, and a pennant on the highest spire.
    r.bind(B, (0, 0, 0.22), (0.2, 0.2, 0.14), I, bevel=0.01)
    r.cone(B, (0, 0, 0.16), (0, 0, 0.36), 0.08, 0.07, '#dff4ff', seg=6)
    r.cone(B, (0, 0, 0.36), (0, 0, 0.55), 0.09, 0, D, seg=6)
    r.plate(B, [(0, 0), (-0.11, 0.03), (0, 0.06)], 0.014, G, (0, 0, 0.5), (90, 0, 0), outline=False)
    for x in SIDES:
        for y in SIDES:
            r.cone(B, (x * 0.1, y * 0.1, 0.15), (x * 0.1, y * 0.1, 0.3), 0.04, 0.036, '#dff4ff', seg=6)
            r.cone(B, (x * 0.1, y * 0.1, 0.3), (x * 0.1, y * 0.1, 0.41), 0.052, 0, D, seg=6)
    r.box(B, (0.102, 0, 0.2), (0.02, 0.06, 0.1), D, outline=False)
    dust = r.bone('snow', B)
    for j in range(10):
        r.ball(
            dust,
            (0.214 * cos(j / 10), 0.214 * sin(j / 10), 0.307 + 0.113 * sin(j * 0.3)),
            0.019,
            W,
            outline=False,
        )
    covers = pair(r, 'shell', -0.096, 0.171, 0.066)
    wings = pair(r, 'film', 0.061, 0.167, 0)
    for s, b, w in zip(SIDES, covers, wings):
        r.ball(b, (-0.145, s * 0.2, 0), (0.17, 0.32, 0.055), '#2b57b8', (0, 0, s * 37))
        r.ball(w, (0.045, s * 0.3, 0), (0.15, 0.34, 0.028), I, alpha=0.74)
        for j in [-1, 0, 1]:
            r.path(
                B,
                [(j * 0.134, s * 0.127, 0), (j * 0.187, s * 0.29, -0.075), (j * 0.218, s * 0.314, -0.216)],
                0.028,
                0.012,
                G,
            )

    def pose(p, attack):
        bob(r, B, p, 0.034)
        flap(r, covers, p, 11, 48)
        flap(r, wings, 3 * p + 0.065, 36, -8)
        r.pose(dust, (0, 0, 360 * p))

    return r, r.animate(pose, 1.07, 11)


def fluke(r, x, color):
    b = r.bone('fluke', B, (x, 0, 0))
    r.cone(b, O, (-0.225, 0, 0.04), 0.118, 0.048, color)
    r.fin(
        b,
        [(-0.157, 0), (-0.155, 0.162), (-0.303, 0.282), (-0.253, 0), (-0.303, -0.282), (-0.155, -0.162)],
        0.054,
        color,
        (0, 0, 0.043),
    )
    return b


def narwhal_lance():
    r = model()
    r.scales(B, (-0.056, 0, 0), (0.388, 0.216, 0.213), S)
    r.ball(B, (-0.015, 0, -0.074), (0.318, 0.204, 0.155), W)
    tail = fluke(r, -0.316, S)
    eyes(r, B, 0.236, 0.153, 0.045, 0.045, INK, None)
    r.horn(B, (0.246, 0, 0.078), (0.809, 0, 0.187), 0.074, 0, G, metal=0.65)
    for j in range(9):
        x = 0.318 + 0.05 * j
        r.ring(B, (x, 0, 0.092 + 0.01 * j), 0.063 - 0.006 * j, 0.012, P, (0, 59, 0), outline=False)
    wings = pair(r, 'cherub', -0.121, 0.116, 0.107)
    fins = pair(r, 'paddle', 0.085, 0.152, -0.065)
    for s, b, f in zip(SIDES, wings, fins):
        feathers(r, b, s, 0.238, 0.084)
        r.ball(f, (-0.054, 0.151 * s, 0), (0.096, 0.206, 0.051), S, (0, 0, 31 * s))
        for j in range(4):
            r.ball(
                B,
                (-0.24 + 0.098 * j, s * 0.131, 0.12 + 0.033 * sin(j / 6)),
                (0.061, 0.038, 0.024),
                '#697d98',
                outline=False,
            )

    def pose(p, attack):
        r.pose(B, (0, 8 * cos(p), 0), (0, 0, 0.062 * sin(p)))
        r.pose(tail, (0, 31 * sin(p - 0.16), 0))
        flap(r, wings, 2 * p, 24, 49)
        for s, f in zip(SIDES, fins):
            r.pose(f, (s * 14 * sin(p), 0, s * (29 * cos(p) - 12)))

    return r, r.animate(pose, 1.04, 15)


def snowflake_jelly():
    r = model(0.798)
    bell = r.bone('crystal', B, (0, 0, 0.081))
    r.shell(B, O, (0.283, 0.279, 0.184), I, alpha=0.59)
    r.ball(B, O, (0.186, 0.186, 0.139), '#45ccff', glow=1.2)
    eyes(r, B, 0.21, 0.091, -0.031, 0.057, N, None)
    strands = []
    for j in range(6):
        arm = r.bone('branch' + str(j), bell, O, (0, 0, 60 * j))
        r.shroud(
            arm,
            [
                (0, -0.088),
                (0.19, -0.04),
                (0.297, -0.149),
                (0.34, -0.119),
                (0.284, -0.036),
                (0.45, -0.036),
                (0.516, 0),
                (0.45, 0.036),
                (0.284, 0.036),
                (0.34, 0.119),
                (0.297, 0.149),
                (0.19, 0.04),
                (0, 0.088),
            ],
            0.055,
            I,
        )
        r.cone(arm, (0.083, 0, 0.035), (0.459, 0, 0.035), 0.025, 0.009, W, seg=4, outline=False)
        chain = []
        for k in range(3):
            b = r.bone(
                f'thread{j}_{k}', chain[-1] if chain else arm, (0, 0, -0.162) if chain else (0.203, 0, -0.116)
            )
            chain.append(b)
            r.cone(b, O, (0, 0, -0.162), 0.018, 0.012, I, outline=False)
            r.ball(b, (0, 0, -0.157), 0.022 if k < 2 else 0.037, W, outline=False)
        strands.append(chain)

    def pose(p, attack):
        bob(r, B, p, 0.077)
        r.pose(bell, (0, 0, 60 * p), scale=(1 + 0.09 * sin(p), 1 + 0.09 * sin(p), 1))
        for chain in strands:
            sway(r, chain, p, 21, 16)

    return r, r.animate(pose, .72, -6)


def umbrella_fox():
    r = model(0.637)
    r.fur(B, O, (0.162, 0.148, 0.217), W)
    r.mane(B, (0.049, 0, 0.154), (0.172, 0.201, 0.154), W)
    r.cone(B, (0.13, 0, 0.135), (0.304, 0, 0.094), 0.103, 0.026, W)
    r.ball(B, (0.298, 0, 0.093), 0.039, INK)
    eyes(r, B, 0.186, 0.099, 0.184, 0.033, N, None)
    tail = r.bone('brush', B, (-0.094, 0, -0.121))
    r.fur(tail, (-0.255, 0, 0), (0.315, 0.134, 0.139), W, (0, 12, 0))
    r.cone(tail, (-0.434, 0, 0.045), (-0.676, 0, 0.179), 0.108, 0, S)
    for s in SIDES:
        r.horn(B, (0.026, 0.117 * s, 0.224), (-0.007, 0.215 * s, 0.397), 0.083, 0, W, seg=4)
        r.ball(B, (-0.067, s * 0.087, -0.211), (0.119, 0.055, 0.054), W)
        r.limb(B, (0, 0.107 * s, 0.037), (0.144, 0.212 * s, 0.146 * s), 0.051, 0.045, W)
    bag = r.bone('luggage', B, (0.145, -0.212, -0.142))
    r.ring(bag, (0, 0, -0.053), 0.069, 0.016, G, (90, 0, 0))
    r.bind(bag, (0, 0, -0.189), (0.299, 0.146, 0.204), L, bevel=0.047)
    r.box(bag, (0, 0, -0.124), (0.31, 0.151, 0.039), G)
    r.box(bag, (0, -0.072, -0.18), (0.061, 0.026, 0.067), G)
    u = r.bone('shade', B, (0.144, 0.212, 0.146))
    r.cone(u, O, (-0.257, -0.118, 0.61), 0.018, 0.018, G)
    r.pleats(
        u,
        [(0.457, 0), (0.404, 0.094), (0.249, 0.172), (0.065, 0.211), (0.015, 0.245)],
        N,
        (-0.205, -0.099, 0.362),
        n=10,
    )
    r.ring(u, (-0.205, -0.099, 0.362), 0.455, 0.023, I, n=10)
    for j in range(10):
        x, y = -0.205 + 0.455 * cos(j / 10), -0.099 + 0.455 * sin(j / 10)
        r.cone(u, (x, y, 0.362), (x, y, 0.288), 0.023, 0, I, seg=5)

    def pose(p, attack):
        bob(r, B, p, 0.067, 0.067)
        r.pose(u, (10 * cos(p), 8 * sin(p), 0))
        r.pose(tail, (0, 16 * sin(p - 0.16), 18 * cos(p)))
        r.pose(bag, (0, 24 * cos(p - 0.1), 0))

    return r, r.animate(pose, .92, -4)


def bomb_stork():
    r = model(0.79)
    r.plume(B, (-0.164, 0, 0), (0.264, 0.167, 0.129), W)
    r.limb(B, (-0.02, 0, 0), (0.172, 0, 0.184), 0.086, 0.059, W)
    r.plume(B, (0.198, 0, 0.191), 0.131, W)
    eyes(r, B, 0.277, 0.085, 0.206, 0.035, INK, None)
    r.cone(B, (0.284, 0, 0.182), (0.614, 0, 0.091), 0.058, 0.01, R)
    r.cone(B, (0.183, 0, 0.279), (0.162, 0, 0.374), 0.127, 0.167, D)
    r.ball(B, (0.293, 0, 0.283), (0.115, 0.126, 0.024), N)
    r.ball(B, (0.306, 0, 0.329), 0.029, G)
    load = r.bone('delivery', B, (0.543, 0, 0.107))
    r.cone(load, O, (-0.033, 0, -0.215), 0.027, 0.149, P)
    r.casing(load, (-0.033, 0, -0.297), 0.179, N)
    r.ball(load, (-0.033, 0, -0.407), (0.177, 0.181, 0.091), P)
    r.path(load, [(0.051, -0.079, -0.182), (0.121, -0.106, -0.112), (0.184, -0.097, -0.137)], 0.017, 0.014, L)
    spark = r.bone('fuse', load, (0.184, -0.097, -0.137))
    r.ball(spark, O, 0.052, A, glow=1.6)
    wings = pair(r, 'white', -0.109, 0.089, 0.059)
    for s, b in zip(SIDES, wings):
        r.limb(B, (-0.243, s * 0.054, 0), (-0.619, s * 0.094, -0.054), 0.027, 0.021, R)
        r.ball(b, (0, s * 0.164, 0), (0.164, 0.209, 0.057), W)
        tip = r.bone('tip' + b, b, (0, s * 0.293, 0))
        for j in range(4):
            r.ball(tip, (-0.148 + 0.074 * j, s * 0.093, 0), (0.051, 0.157, 0.028), N, (0, 0, s * (32 - 8 * j)))

    def pose(p, attack):
        r.pose(B, (3 * cos(p), 4 * sin(p), 0), (0, 0, -0.057 * sin(p)))
        flap(r, wings, p, 31, 16)
        for s, b in zip(SIDES, wings):
            r.pose('tip' + b, (s * 33 * sin(p - 0.167), 0, 0))
        r.pose(load, (6 * cos(p), 18 + 18 * sin(p - 0.12), 0))
        r.pose(spark, scale=1 + 0.44 * cos(3 * p))

    return r, r.animate(pose, 1, 12)


def plough_goat():
    from mathutils import Vector
    from patina import PatinaRig, cycle, joint

    r = PatinaRig()
    r.shadow(.6, .32, -.038)
    r.portrait_yaw = -6
    wool, ash, cream = '#ded8c4', '#ada59a', '#fff3d3'
    black, umber, horn = '#1c1720', '#48332b', '#81634e'
    leather, hide, brass = '#522717', '#8e4220', '#d99945'
    rust, orange, iron, steel = '#913710', '#eb671b', '#32333c', '#9ca7ae'
    r.bone(B)
    r.sweep(B, [(-.425, 0, .04), (-.369, 0, .052), (-.27, 0, .055), (-.09, 0, .048),
                (.085, 0, .047), (.19, 0, .094), (.271, 0, .112), (.34, 0, .147)],
            [(.046, .075), (.149, .151), (.189, .194), (.204, .206), (.222, .247),
             (.226, .256), (.182, .23), (.119, .163)], wool, n=24, across=(0, 1, 0))
    tail = r.bone('tail', B, (-.371, 0, .115))
    r.sweep(tail, [O, (-.064, 0, .077), (-.136, 0, .123), (-.205, 0, .108)],
            [.044, (.042, .069), (.031, .057), .002], cream, across=(0, 1, 0))
    # Coarse guard hairs in overlapping pointed locks, darkest under the belly.
    for s in SIDES:
        for i in range(8):
            x = -.312 + .082*i
            y = .175+.04*sin(.06*i)-.037*(i == 0)
            for row in (0, 1):
                z = .088-.107*row+.045*cos(.18*i)+.047*(i > 4)
                dy = y-.016*row
                r.sweep(B, [(x+.066, s*(dy-.04), z+.093), (x+.023, s*dy, z+.038),
                            (x-.046, s*(dy+.02), z-.065), (x-.102, s*(dy+.013), z-.149-.045*sin(i*.36))],
                        [.023, (.069, .049), (.051, .027), .002], [wool, cream, '#cac2ae', wool, ash][(i+row*2) % 5],
                        across=(1, 0, 0), n=9)
    for i in range(8):
        x = -.225+.066*i
        z = .222+.087*(i/7)**2
        r.sweep(B, [(x+.046, 0, z-.066), (x, 0, z+.013), (x-.059, 0, z+.049),
                    (x-.121, 0, z+.045+.036*sin(.27*i))],
                [(.106, .068), (.091, .043), (.062, .026), .002], wool if i % 2 else cream, across=(0, 1, 0))

    # Girth over the shoulders, leather breast collar, brass coupling and loose bell.
    for x, w, col in [(.008, .041, leather), (-.022, .006, brass), (.039, .006, brass)]:
        r.sweep(B, [(x-w, 0, .051), (x, 0, .051), (x+w, 0, .051)],
                [(.257, .266), (.263, .275), (.257, .266)], col, across=(0, 1, 0), n=32,
                metal=.75 if col == brass else .06)
    for s in SIDES:
        r.sweep(B, [(-.012, s*.24, .132), (.135, s*.253, .147), (.234, s*.204, .169),
                    (.314, s*.133, .143), (.347, 0, .112)], [(.041, .019)]*5, leather, across=(0, 0, 1))
        r.ring(B, (.033, s*.264, .077), .059, .014, brass, (90, 0, 0), metal=1)
        for j in range(3):
            r.ball(B, (.075+j*.052, s*(.265-.018*j), .154), .012, brass, metal=1)
    bell = r.bone('bell', B, (.347, 0, .142))
    r.ring(bell, (0, 0, -.025), .037, .01, brass, (90, 0, 0), metal=1)
    r.lathe(bell, [(.075, -.187), (.081, -.17), (.056, -.136), (.049, -.081), (.025, -.058)], brass, metal=.87)
    r.ring(bell, (0, 0, -.159), .064, .009, umber)
    r.ball(bell, (0, 0, -.192), .029, iron, metal=1)

    # A heavy brow, slotted amber eyes, long nasal bridge and a split upper lip.
    h = r.bone('ram', B, (.279, 0, .277))
    r.sweep(h, [(-.124, 0, -.004), (-.058, 0, .021), (.037, 0, .012), (.113, 0, -.012),
                (.192, 0, -.067), (.251, 0, -.099), (.274, 0, -.126)],
            [.105, (.149, .144), (.168, .17), (.129, .128), (.091, .094), (.073, .065), .045],
            wool, n=24, across=(0, 1, 0))
    r.sweep(h, [(.093, 0, -.07), (.167, 0, -.126), (.216, 0, -.158), (.256, 0, -.166)],
            [.092, (.087, .054), (.075, .039), (.058, .019)], ash, across=(0, 1, 0))
    r.ball(h, (.266, 0, -.111), (.039, .077, .035), umber, (0, 29, 0))
    beard = r.bone('beard', h, (.167, 0, -.148))
    for j in range(-2, 3):
        y = .029*j
        r.sweep(beard, [(.029, y, .009), (.025, y, -.044), (.012, y*1.14, -.111),
                        (-.026, y*.8, -.214+.044*abs(j))],
                [.03, .038, .022, .001], [ash, wool, cream, wool, ash][j+2])
    for s in SIDES:
        r.ball(h, (.292, .041*s, -.111), (.014, .022, .012), black, (0, -17, -14*s))
        r.sweep(h, [(.276, .018*s, -.158), (.251, .065*s, -.156), (.199, .081*s, -.139), (.168, .089*s, -.12)],
                [.003, .007, .006, .001], umber)
        r.sweep(h, [(.192, .077*s, -.074), (.139, .104*s, .006), (.085, .139*s, .018),
                    (-.012, .168*s, .004)], [.007, .032, .046, .007], horn)
        r.ball(h, (.094, .145*s, .015), (.047, .029, .028), black, (0, 19, -23*s))
        r.ball(h, (.105, .159*s, .016), (.032, .017, .017), '#fca631', (0, 9, -23*s), glow=1.6)
        r.ball(h, (.113, .172*s, .016), (.021, .009, .005), black, (0, 9, -23*s))
        r.sweep(h, [(.151, .076*s, .047), (.114, .128*s, .045), (.064, .149*s, .074),
                    (-.018, .157*s, .104)], [.022, .033, .038, .004], cream)
        r.sweep(h, [(-.043, .107*s, .044), (-.066, .18*s, .028), (-.092, .247*s, .04), (-.169, .297*s, .08)],
                [.036, (.062, .038), (.047, .024), .002], ash, across=(0, 0, 1))
        r.sweep(h, [(-.035, .148*s, .036), (-.045, .211*s, .03), (-.132, .277*s, .069)],
                [.011, (.032, .021), .001], umber, across=(0, 0, 1))
        for j in range(4):
            x, y = .078-.051*j, .127+.013*j
            r.sweep(h, [(x, s*(y-.016), .008), (x-.008, y*s, -.034), (x-.07, (y+.023)*s, -.087),
                        (x-.106, s*(y+.032), -.169+.032*j)],
                    [.036, .055, .029, .001], cream if j % 2 else wool)

        # Back-swept ibex horns, with growth ridges following each bend.
        def horn_point(u):
            return Vector((.018-.55*u**1.46, s*(.093+.203*sin(.294*u)), .115+.33*sin(.413*u)))
        def radius(u):
            return .078*(1-u**1.55)+.002
        r.sweep(h, [horn_point(j/24) for j in range(25)], [radius(j/24) for j in range(25)], umber, n=18)
        for j in range(11):
            u = .085+j*.076
            r.sweep(h, [horn_point(u+d) for d in (-.03, -.012, .024)],
                    [radius(u)*1.01, radius(u)*1.17, radius(u)*1.02],
                    horn if j % 3 else '#a58a69', n=18)
        r.sweep(h, [horn_point(u) for u in (.165, .204, .229)], [.083, .082, .08], brass, metal=1)
    r.ring(h, (-.109, -.254, -.004), .039, .009, brass, (90, 0, 0), metal=1)
    for i in (-1, 0, 1):
        r.sweep(h, [(-.064, .043*i, .093), (.051, .049*i, .167), (.124, .041*i, .126),
                    (.17-.021*abs(i), .02*i, .023)], [.038, .045, .03, .001], cream)

    # A concave mouldboard on each side of the prow. Its scuffed lip rides just above the road.
    blade = r.bone('plough')
    r.sweep(blade, [(.018, 0, .023), (-.063, 0, .072), (-.123, 0, .162),
                    (-.116, 0, .245), (-.076, 0, .309)], [.024]*5, iron, metal=.85)
    r.sweep(blade, [(-.374, -.355, .155), (-.202, 0, .14), (-.374, .355, .155)], [.037]*3, iron, metal=.75)
    shafts = []
    snow = []
    for s in SIDES:
        shaft = r.bone('trace'+str(s))
        shafts.append(shaft)
        r.cone(shaft, O, (0, 0, -.46), .032, .027, iron, metal=1)
        for z in (.018, .107, .37, .426):
            r.cone(shaft, (0, 0, -z), (0, 0, -z-.028), .04, .041, brass, metal=1)
        r.cone(shaft, (0, 0, -.136), (0, 0, -.37), .033, .032, hide)

        def panel_point(u, v, offset=0):
            return (-.272*u-.141*sin(.401*v)+offset, s*.496*u, (.302+.058*u)*v)
        def panel(u0, u1, v0, v1, depth, width, color, metal):
            rings = []
            for j in range(13):
                v = v0+(v1-v0)*j/12
                rings.append([panel_point(u, v, depth+d) for u, d in
                              [(u0, 0), (u1, 0), (u1, -width), (u0, -width)]])
            r.loft(blade, rings, color, smooth=False, bevel=.006, metal=metal)
        panel(0, 1, .035, 1, 0, .033, rust, .6)
        for j in range(3):
            panel(.01+j*.33, .328+j*.33, .12, .94, .012, .018, orange, .34)
        for u in (0, .324, .651, .977):
            panel(u, u+.027, .09, .96, .023, .017, rust, .5)
            panel(u, u+.024, .17, .99, -.028, .039, iron, .8)
        panel(0, 1, 0, .185, .031, .067, iron, .82)
        panel(0, 1, 0, .061, .041, .073, steel, .9)
        panel(0, 1, .925, 1.015, .02, .064, iron, .91)
        panel(0, 1, .99, 1.026, .024, .068, steel, .72)
        for j in range(6):
            u = .081+j*.165
            r.ball(blade, panel_point(u, .127, .032), .016, steel, metal=1)
            r.ball(blade, panel_point(u, .877, .014), .011, iron, metal=1)
            # Patches of rime collecting on the blade between bolts.
            r.sweep(blade, [panel_point(u+t, .996, .004) for t in (-.08, -.04, .015, .082)],
                    [.003, .016, .016+.009*cos(j*.22), .002], W)
        for j in range(8):
            b = r.bone(f'spray{s}_{j}', blade)
            for k in range(3):
                r.cone(b, (0, k*.018, .016), (-.016, .014+k*.029, .045+.019*cos(k*.38)),
                       .024-k*.004, .011, I if k == 1 else W, seg=5, smooth=False)
            snow.append((b, s, j))

    # Cloven hooves and angled pasterns with separate knee and hock flexion.
    legs = []
    for front in (False, True):
        for s in SIDES:
            name = ('fore' if front else 'hind')+str(s)
            up, low, hoof = [r.bone(k+name) for k in ('leg', 'shin', 'hoof')]
            legs.append((up, low, hoof, front, s))
            r.sweep(up, [(0, 0, .057), O, (0, 0, -.088), (0, 0, -.174), (0, 0, -.226)],
                    [.071, (.082, .121), (.081, .107), (.054, .069), .047], wool, across=(0, 1, 0))
            r.sweep(low, [O, (0, 0, -.041), (0, 0, -.125), (0, 0, -.18)], [.052, .045, .032, .032], ash)
            r.ball(low, O, (.054, .049, .048), ash)
            r.sweep(hoof, [(-.037, 0, .107), (-.025, 0, .064), (0, 0, .037)], [.032, .029, .038], umber)
            for j in SIDES:
                r.loft(hoof, [[(x+w*cos(t/12), j*(.024+.023*sin(t/12)), z) for t in range(12)]
                              for x, w, z in [(-.018, .032, .052), (.003, .051, .035), (.016, .061, .001)]], black)

    def pose(p, attack):
        if attack:
            # Load the hind legs, lower the cutting edge and drive through the harness.
            x = cycle(p, [0, -.025, -.071, -.094, -.052, .109, .084, .036])
            z = cycle(p, [0, -.016, -.048, -.069, -.055, -.018, -.043, -.023])
            pitch = cycle(p, [0, -3, -6, -7, 3, 10, 7, 2])
            nod = cycle(p, [0, 1, 6, 12, 16, 8, 3, -4])
            tilt = cycle(p, [0, 5, 11, 6, -4, -10, -5, 0])
            sway = cycle(p, [0, -8, -15, -10, 16, 29, -26, -14])
            shift = 0
            lift = cycle(p, [.023, .017, .011, .004, .004, .002, .004, .012])
        else:
            x, z, pitch = .009*sin(2*p), -.017*cos(2*p), 2.8*sin(2*p)
            nod, tilt, sway = 4*cos(2*p, -.1), 1.5*sin(2*p), 17*sin(2*p, -.14)
            shift, lift = cos(p), .022+.008*cos(2*p, .09)
        r.pose(B, (2.6*shift, pitch, 0), (-.143+x, .022*shift, .456+z))
        r.pose(h, (-1.6*shift, 3+nod, 4*shift))
        r.pose(tail, (7*shift, 9*sin(2*p, -.2)-pitch, 10*sin(p)))
        r.pose(bell, (-11*shift, sway-pitch, 0))
        r.pose(beard, (5*shift, sway*.6-nod, 0))
        # Pivot around the lowest corner of the lip, including the long, swept-back wings.
        lift += max(.041*sin(tilt/360), -.298*sin(tilt/360))
        r.pose(blade, (0, tilt, 0), (.656+x, .01*shift, lift))
        for s, shaft in zip(SIDES, shafts):
            a = r.bones[B].matrix_basis @ Vector((.033, s*.264, .077))
            b = r.bones[blade].matrix_basis @ Vector((-.336, s*.289, .155))
            r.span(shaft, a, b, .46)
        for b, s, j in snow:
            q = (p+j/8+.15*(s > 0)) % 1
            arc = 4*q*(1-q)
            burst = (.32+max(0, x)*8) if attack else .72
            travel = min(q, 9*(1-q))
            r.pose(b, (s*48*travel, -37*travel, j*68), (-.227-.194*travel, s*(.412+.219*travel),
                   .054+arc*(.096+.045*sin(j*.36)+burst*.079)), max(.001, (.42+.55*burst)*arc))
        for up, low, hoof, front, s in legs:
            if attack:
                dx = cycle(p, [0, 0, -.035, -.055, .061, .129, .129, .061]) if front else 0
                dz = cycle(p, [0, 0, .018, 0, .083, 0, 0, .033]) if front else 0
                roll = cycle(p, [0, 0, 0, 0, 6, 22, 14, 3]) if not front else 0
            else:
                q = (p+.5*(s > 0)+.25*front) % 1
                dx = cycle(q, [.127, .076, .025, -.026, -.077, -.128, -.035, .077])
                dz = cycle(q, [0, 0, 0, 0, 0, 0, .055, .046])
                roll = cycle(q, [0, 0, 0, 0, 0, 6, 22, 9])
            r.pose(hoof, (0, roll, 6*s), ((.089 if front else -.371)+dx, s*.144, dz+.077*sin(roll/360)))
            hip = r.bones[B].matrix_basis @ Vector((.165 if front else -.228, s*.125, -.007))
            ankle = r.bones[hoof].matrix_basis @ Vector((-.037, 0, .107))
            knee = joint(hip, ankle, .226, .18, -1 if front else 1)
            r.span(up, hip, knee, .226)
            r.span(low, knee, ankle, .18)
    return r, pose


def last_sentry():
    r = model()
    coat = '#439ac7'
    r.pleats(B, [(0.24, -0.323), (0.167, -0.037), (0.206, 0.117), (0.122, 0.19)], coat, alpha=0.7)
    r.casing(B, (0.04, 0, 0.245), 0.172, I, alpha=0.79)
    r.ball(B, (0.02, 0, 0.0), (0.13, 0.13, 0.2), '#c8f6ff', glow=1.1, outline=False)
    r.ring(B, (0, 0, -0.31), 0.235, 0.03, W)
    for z in (-0.02, 0.07):
        for s in SIDES:
            r.ball(B, (0.185, 0.07 * s, z), 0.026, G, outline=False)
    eyes(r, B, 0.177, 0.081, 0.271, 0.042, W, None, 1.5)
    r.fluted(B, [(0.207, 0.342), (0.222, 0.501), (0.161, 0.549)], N)
    r.ball(B, (0.218, 0, 0.432), 0.054, R)
    folds = []
    for s in SIDES:
        r.bind(B, (0, 0.183 * s, 0.308), (0.164, 0.071, 0.213), N)
        r.ball(B, (0.209, s * 0.076, 0.197), (0.064, 0.112, 0.046), W, (-s * 19, 0, 0))
        r.cone(B, (0.215, s * 0.13, 0.19), (0.215, s * 0.15, 0.0), 0.05, 0.004, W, seg=5)
        r.limb(B, (0, 0.168 * s, 0.08), (0.221, 0.134 * s, -0.039), 0.083, 0.059, coat, alpha=0.82)
    for j in range(5):
        b = r.bone('hem' + str(j), B, (0.126 * cos(j / 5), 0.126 * sin(j / 5), -0.24))
        folds.append(b)
        r.cone(b, O, (-0.2, 0, -0.33), 0.115, 0, I, alpha=0.66)
    gun = r.bone('musket', B, (0.122, -0.212, 0.031))
    r.bind(gun, O, (0.551, 0.108, 0.107), L)
    r.cone(gun, (0.145, 0, 0.051), (0.621, 0, 0.051), 0.043, 0.038, N)
    r.ring(gun, (0.601, 0, 0.051), 0.041, 0.018, I, (0, 90, 0))
    r.box(gun, (0.414, 0, 0.086), (0.358, 0.053, 0.027), W)
    r.ball(gun, (0.224, 0, -0.044), 0.074, I)

    def pose(p, attack):
        r.pose(B, (7 * cos(p), 10 * sin(p), 0), (0, 0.04 * cos(p), 0.085 * sin(p)))
        r.pose(gun, (0, -9 + 12 * sin(p - 0.1), 22 * cos(p)))
        for j, b in enumerate(folds):
            r.pose(b, (18 * cos(p + j / 5), 34 * sin(p + j / 5), 0))

    return r, r.animate(pose, 1.32, -13)


def samovar_balloon():
    r = model(0.623)
    r.fluted(
        B,
        [
            (0.169, -0.235),
            (0.095, -0.162),
            (0.185, -0.11),
            (0.214, 0.061),
            (0.156, 0.151),
            (0.088, 0.169),
            (0.088, 0.219),
        ],
        G,
        metal=1,
    )
    r.ring(B, (0, 0, -0.146), 0.126, 0.028, A, glow=1.3)
    r.ring(B, (0, 0, 0.117), 0.188, 0.021, L)
    r.path(B, [(0.17, 0, -0.022), (0.325, 0, -0.022), (0.325, 0, -0.094)], 0.042, 0.033, G)
    r.bind(B, (0.283, 0, 0.069), (0.039, 0.147, 0.036), L)
    r.cone(B, (0.283, 0, 0), (0.283, 0, 0.075), 0.024, 0.019, G)
    eyes(r, B, 0.18, 0.093, 0.066, 0.032, INK, None)
    balloon = r.bone('envelope', B, (0, 0, 0.323))
    r.pleats(balloon, [(0.09, 0), (0.279, 0.219), (0.298, 0.367), (0.21, 0.523), (0.059, 0.572)], R, n=12)
    r.ring(balloon, (0, 0, 0.287), 0.289, 0.032, G)
    for j in range(6):
        x, y = cos(j / 6), sin(j / 6)
        r.path(
            balloon,
            [
                (0.088 * x, 0.088 * y, 0),
                (0.279 * x, 0.279 * y, 0.219),
                (0.299 * x, 0.299 * y, 0.367),
                (0.21 * x, 0.21 * y, 0.523),
                (0.055 * x, 0.055 * y, 0.572),
            ],
            0.017,
            0.012,
            G,
            outline=False,
        )
    cups = []
    for s in SIDES:
        r.ring(B, (0, s * 0.227, 0.021), 0.103, 0.026, G, (0, 90, 0))
        r.cone(B, (0, 0.22 * s, 0.112), (0, 0.084 * s, 0.338), 0.014, 0.014, L)
        b = r.bone('tea' + str(s), B, (0, 0.267 * s, -0.053))
        cups.append(b)
        r.cone(b, O, (0, 0, -0.134), 0.011, 0.011, L)
        r.cone(b, (0, 0, -0.234), (0, 0, -0.119), 0.053, 0.066, I, alpha=0.7)
        r.ring(b, (0, 0, -0.201), 0.054, 0.015, G)
    steam = r.bone('steam', B, (0, 0, 0.207))
    for j in range(4):
        r.ball(steam, (-0.114 * j, 0, 0.069 * j), 0.068 + 0.016 * j, W, alpha=0.48)

    def pose(p, attack):
        bob(r, B, p, 0.041)
        r.pose(balloon, (-6 * sin(p), -8 * cos(p), 0))
        r.pose(steam, scale=0.84 + 0.23 * cos(2 * p))
        for s, b in zip(SIDES, cups):
            r.pose(b, (s * 14, 22 * sin(p + 0.093 * s), 0))

    return r, r.animate(pose, 1.51, 6)


def mirror_crane():
    r = model()
    r.plume(B, (-0.072, 0, 0), (0.26, 0.108, 0.103), S)
    r.path(B, [(0.084, 0, 0), (0.199, 0, 0.074), (0.146, 0, 0.237), (0.226, 0, 0.343)], 0.067, 0.043, W)
    r.plume(B, (0.245, 0, 0.344), 0.092, W)
    r.ball(B, (0.218, 0, 0.408), (0.069, 0.076, 0.044), R)
    eyes(r, B, 0.293, 0.065, 0.364, 0.026, INK, None)
    r.cone(B, (0.296, 0, 0.336), (0.589, 0, 0.285), 0.041, 0, N)
    wings = pair(r, 'frame', 0, 0.073, 0.035)
    legs = pair(r, 'trail', -0.236, 0.057, 0)
    for s, b, l in zip(SIDES, wings, legs):
        r.limb(l, O, (-0.397, s * 0.035, -0.086), 0.021, 0.014, N)
        r.cone(l, (-0.384, s * 0.035, -0.084), (-0.491, 0.076 * s, -0.102), 0.027, 0, R)
        for j in range(3):
            panel = r.bone('pane' + b + str(j), b, (-0.07 * j, s * (0.101 + 0.167 * j), 0), (0, 0, 14 * s))
            r.bind(panel, O, (0.338 - 0.043 * j, 0.187, 0.041), S, metal=1)
            r.box(
                panel,
                (0, 0, 0.022),
                (0.298 - 0.043 * j, 0.147, 0.017),
                D if j == 1 else I,
                metal=0.9,
                outline=False,
            )
            r.box(panel, (0, 0, 0.035), (0.049, 0.159, 0.009), W, (0, 0, 27), outline=False, bevel=0)

    def pose(p, attack):
        r.pose(B, (6 * cos(p), -4 * sin(p), 0), (0, 0, -0.055 * sin(p)))
        for s, b, l in zip(SIDES, wings, legs):
            r.pose(b, (s * (16 + 41 * sin(p)), 23 * cos(p), s * 11 * sin(p - 0.1)))
            r.pose(l, (0, 11 * sin(p - 0.18 * s), 0))
            for j in range(3):
                r.pose('pane' + b + str(j), (s * 11 * sin(p - j * 0.12), 12 * cos(p - j * 0.1), 0))

    return r, r.animate(pose, .95, 14)


def vulture_sleigh():
    r = model(0.714, 0.318, 0.182, 0.009)
    r.boards(B, (-0.287, 0, 0), (0.501, 0.426, 0.146), R)
    birds, reins = [], []
    for s in SIDES:
        r.shroud(
            B,
            [
                (-0.571, -0.066),
                (-0.549, 0.226),
                (-0.358, 0.132),
                (-0.127, 0.099),
                (-0.015, 0.181),
                (-0.053, -0.066),
            ],
            0.052,
            R,
            (-0.001, 0.213 * s, 0),
            (90, 0, 0),
        )
        r.path(
            B,
            [
                (-0.583, 0.197 * s, -0.17),
                (-0.056, 0.197 * s, -0.17),
                (0.041, 0.197 * s, -0.089),
                (0.02, 0.197 * s, -0.025),
            ],
            0.021,
            0.022,
            G,
        )
        r.boards(B, (-0.296, s * 0.239, 0.023), (0.476, 0.021, 0.036), G)
        h = r.bone('passenger' + str(s), B, (-0.291, 0.112 * s, 0.199))
        badger(r, h)
        eyes(r, h, 0.154, 0.133, 0.029, 0.041)
        r.pose(h, (0, -13, 0), scale=0.586)
        b = r.bone('bird' + str(s), B, (0.301, s * 0.246, 0.095))
        birds.append(b)
        reins.append(cord(r, 'rein' + str(s), B, (-0.05, s * 0.19, 0.08), 0.024, G))
        r.plume(b, O, (0.188, 0.115, 0.115), '#56627c')
        r.plume(b, (0.133, 0, 0.054), 0.118, W)
        r.ball(b, (0.211, 0, 0.12), 0.086, '#eb827d')
        eyes(r, b, 0.251, 0.062, 0.141, 0.024, INK, None)
        r.path(b, [(0.262, 0, 0.11), (0.343, 0, 0.09), (0.337, 0, 0.038)], 0.042, 0.014, G)
        r.ring(b, (0.049, 0, 0), 0.104, 0.016, G, (0, 90, 0))
        r.ball(b, (0.073, 0, -0.116), 0.046, G)
        for t, w in zip(SIDES, pair(r, 'wing' + b, 0, 0.058, 0.031, b)):
            r.fin(
                w,
                [
                    (0.075, 0),
                    (0.061, t * 0.129),
                    (-0.108, t * 0.253),
                    (-0.075, t * 0.157),
                    (-0.163, t * 0.179),
                    (-0.086, 0),
                ],
                0.038,
                '#4d5975',
            )
            r.fin(w, [(0.05, t * 0.02), (0.045, t * 0.12), (-0.05, t * 0.18), (-0.06, t * 0.03)], 0.02, '#8f9dbb', (0, 0, 0.03), outline=False)

    def pose(p, attack):
        bob(r, B, p, 0.036)
        for s, b in zip(SIDES, birds):
            q = p + s * 0.079
            r.pose(b, (0, 8 * cos(q), 0), (0, 0, -0.069 * sin(q)))
            for t in SIDES:
                r.pose('wing' + b + str(t), (t * (18 + 43 * sin(q)), 0, 0))
        for b, to in zip(reins, birds):
            lead(r, b, to, (0.05, 0, 0.09))

    return r, r.animate(pose, 1.19, 7)


def yakbee():
    r = model(0.76, 0.272, 0.18)
    for j in range(5):
        x = -0.329 + 0.142 * j
        c = G if j % 2 else N
        radius = 0.331 - 0.027 * (j - 2) ** 2
        r.fur(B, (x, 0, 0), (0.151, radius, radius), c)
        for i in range(7):
            y = radius * 0.89 * cos(i / 12)
            r.cone(
                B,
                (x, y, -0.066),
                (x - 0.058, y, -0.346 + 0.054 * cos(i * 0.41)),
                0.087,
                0,
                c,
                seg=6,
                outline=False,
            )
    r.mane(B, (0.317, 0, 0.015), (0.197, 0.211, 0.218), N)
    r.muzzle(B, (0.452, 0, -0.073), (0.122, 0.179, 0.104), L)
    eyes(r, B, 0.451, 0.119, 0.078, 0.051)
    for s in SIDES:
        r.ball(B, (0.55, 0.079 * s, -0.055), 0.023, INK)
        r.path(
            B,
            [(0.292, 0.144 * s, 0.117), (0.264, 0.367 * s, 0.127), (0.298, 0.505 * s, 0.312)],
            0.073,
            0.008,
            P,
        )
        r.horn(B, (0.384, 0.072 * s, 0.184), (0.485, 0.032 * s, 0.055), 0.081, 0, G)
    legs = []
    wings = []
    for j in range(2):
        legs += pair(r, 'hoof' + str(j), -0.236 + 0.418 * j, 0.142, -0.204)
        ws = pair(r, 'bee' + str(j), -0.218 + 0.222 * j, 0.101, 0.243)
        wings.append(ws)
        for s, b in zip(SIDES, ws):
            r.ball(b, (-0.051, s * 0.128, 0), (0.088, 0.179, 0.03), I, (0, 0, 24 * s), alpha=0.81)
    for b in legs:
        r.limb(b, O, (0, 0, -0.229), 0.043, 0.061, N)

    def pose(p, attack):
        r.pose(B, (5 * sin(p), 7 * cos(p), 0), (0, 0, 0.042 * sin(p) + 0.019 * cos(3 * p)))
        for j, ws in enumerate(wings):
            flap(r, ws, 3 * p - j * 0.146, 38, 43)
        for j, b in enumerate(legs):
            r.pose(b, (0, 14 + 23 * cos(p + j * 0.25), 0))

    return r, r.animate(pose, 1.18, 9)


def carpet_moose():
    r = model(0.701)
    r.fur(B, (-0.044, 0, 0.028), (0.297, 0.147, 0.185), L)
    r.limb(B, (0.126, 0, 0.081), (0.217, 0, 0.327), 0.121, 0.111, L)
    r.mane(B, (0.262, 0, 0.326), (0.143, 0.126, 0.153), L)
    r.muzzle(B, (0.386, 0, 0.258), (0.163, 0.132, 0.102), '#bd7956')
    eyes(r, B, 0.344, 0.104, 0.369, 0.052)
    lamps = []
    for s in SIDES:
        r.ball(B, (0.512, s * 0.061, 0.281), 0.026, N)
        r.path(
            B,
            [(0.222, 0.086 * s, 0.391), (0.143, 0.276 * s, 0.442), (0.071, 0.463 * s, 0.578)],
            0.046,
            0.056,
            P,
        )
        for j in range(3):
            r.cone(
                B,
                (0.166 - j * 0.048, s * (0.249 + 0.096 * j), 0.447 + 0.047 * j),
                (0.106 - 0.062 * j, s * (0.245 + 0.128 * j), 0.61 + 0.051 * j),
                0.057,
                0.008,
                P,
            )
        b = r.bone('lantern' + str(s), B, (0.071, s * 0.465, 0.561))
        lamps.append(b)
        r.cone(b, O, (0, 0, -0.123), 0.013, 0.013, N)
        r.box(b, (0, 0, -0.164), (0.079, 0.079, 0.102), G, glow=1.5)
        for z in [-0.11, -0.22]:
            r.box(b, (0, 0, z), (0.105, 0.105, 0.032), N)
        for x in [-0.209, 0.151]:
            r.limb(B, (x, s * 0.078, 0), (x, 0.087 * s, -0.277), 0.048, 0.033, L)
    r.box(B, (0, 0, -0.309), (0.616, 0.692, 0.044), R)
    for s in SIDES:
        r.box(B, (0, s * 0.269, -0.287), (0.616, 0.051, 0.016), G, outline=False)
    ends = pair(r, 'rug', 0, 0, -0.309)
    for s, b in zip(SIDES, ends):
        r.box(b, (s * 0.133, 0, 0), (0.281, 0.692, 0.043), R)
        r.box(b, (s * 0.189, 0, 0.019), (0.046, 0.679, 0.02), G, outline=False)
        for j in range(7):
            r.cone(b, (s * 0.269, 0.093 * (j - 3), 0), (s * 0.381, 0.093 * (j - 3), 0), 0.014, 0.026, G)

    def pose(p, attack):
        bob(r, B, p, 0.042)
        for s, b, l in zip(SIDES, ends, lamps):
            r.pose(b, (0, -s * 16 + 19 * sin(p + s * 0.159), 0), (0.294 * s, 0, 0))
            r.pose(l, (11 * sin(p), 21 * cos(p + 0.091 * s), 0))

    return r, r.animate(pose, 1.3, 11)


def moth_matron():
    r = model(0.725)
    r.fur(B, (-0.152, 0, -0.093), (0.264, 0.21, 0.206), I, alpha=0.64)
    for j in range(8):
        r.ball(B, (-0.159 + 0.129 * cos(j / 8), 0.142 * sin(j / 8), -0.104), 0.082, W)
    r.ball(B, (0.119, 0, 0.099), 0.151, D)
    eyes(r, B, 0.218, 0.101, 0.121, 0.064, G)
    for j in range(9):
        r.ball(B, (0.071, 0.184 * cos(j / 9), 0.048 + 0.173 * sin(j / 9)), 0.082, W, outline=False)
    wings = pair(r, 'royal', 0.036, 0.123, 0.093)
    skirts = pair(r, 'train', -0.139, 0.124, 0.012)
    for s, b, f in zip(SIDES, wings, skirts):
        r.shroud(
            b,
            [
                (0, 0),
                (0.261, 0.354 * s),
                (0.193, 0.547 * s),
                (-0.012, 0.507 * s),
                (-0.159, 0.318 * s),
                (-0.11, 0),
            ],
            0.034,
            I,
        )
        r.shroud(b, [(0, 0), (0.186, 0.343 * s), (0.126, 0.45 * s), (-0.09, 0.314 * s)], 0.021, D, (0, 0, 0.023))
        r.ball(b, (0.062, 0.351 * s, 0.041), (0.084, 0.083, 0.012), W, outline=False)
        r.ball(b, (0.062, 0.351 * s, 0.054), (0.048, 0.05, 0.011), T, outline=False)
        r.ball(f, (-0.093, 0.187 * s, 0), (0.143, 0.24, 0.046), D, (0, 0, 31 * s))
        r.ball(f, (-0.153, 0.278 * s, 0.033), (0.077, 0.086, 0.02), I)
        r.cone(f, (-0.156, 0.289 * s, 0), (-0.398, 0.421 * s, -0.106), 0.079, 0.009, I)
        r.cone(B, (0.179, s * 0.056, 0.199), (0.24, s * 0.242, 0.408), 0.022, 0.01, G)
        for j in range(4):
            r.ball(
                B,
                (0.201 + 0.012 * j, s * (0.092 + 0.048 * j), 0.27 + 0.05 * j),
                (0.026, 0.037, 0.069),
                W,
                (s * 24, 0, 0),
            )

    def pose(p, attack):
        r.pose(B, (4 * cos(p), -17 + 6 * sin(p), 0), (0, 0, -0.063 * sin(p)))
        flap(r, wings, p, 42, 24)
        flap(r, skirts, p - 0.159, 34, 8)

    return r, r.animate(pose, .91, -14)


def propeller_bear():
    r = model(0.655)
    r.fur(B, (-0.065, 0, -0.034), (0.248, 0.282, 0.299), W)
    r.mane(B, (0.043, 0, 0.204), (0.227, 0.237, 0.202), W)
    r.muzzle(B, (0.229, 0, 0.16), (0.124, 0.139, 0.092), S)
    r.ball(B, (0.334, 0, 0.182), (0.053, 0.081, 0.046), N)
    eyes(r, B, 0.221, 0.115, 0.251, 0.038, INK, None)
    feet = pair(r, 'paddle', -0.086, 0.15, -0.174)
    for s, f in zip(SIDES, feet):
        r.ball(B, (-0.019, s * 0.197, 0.319), 0.078, W)
        r.limb(f, O, (0.03, 0, -0.194), 0.087, 0.092, W)
        r.paw(f, (0.081, 0, -0.201), (0.099, 0.109, 0.081), W)
        r.ball(f, (0.162, 0, -0.201), (0.031, 0.064, 0.043), N)
        r.path(B, [(0.052, 0.215 * s, 0.319), (0.163, 0.19 * s, 0.069), (0.18, 0, 0.041)], 0.023, 0.024, R)
        r.limb(B, (-0.01, 0.229 * s, -0.031), (0.184, s * 0.224, 0.093), 0.104, 0.087, W)
        for j in range(3):
            r.ball(B, (0.244, 0.228 * s, 0.051 + 0.038 * j), 0.019, N, outline=False)
    r.ball(B, (0.034, 0, 0.352), (0.217, 0.211, 0.124), R)
    r.ring(B, (0.034, 0, 0.392), 0.198, 0.024, G)
    r.cone(B, (0.034, 0, 0.444), (0.034, 0, 0.545), 0.027, 0.023, N)
    rotor = r.bone('rotor', B, (0.034, 0, 0.549))
    r.ball(rotor, O, 0.065, G)
    for s in SIDES:
        r.casing(rotor, (0, 0.301 * s, 0), (0.079, 0.302, 0.027), L, (0, 15 * s, 0))
        r.bind(rotor, (0, 0.51 * s, 0), (0.119, 0.061, 0.041), G)

    def pose(p, attack):
        r.pose(B, (6 * cos(p), 5 * sin(p), -11 * sin(p)), (0, 0, 0.042 * cos(2 * p)))
        r.pose(rotor, (0, 0, 360 * p + 21))
        for s, f in zip(SIDES, feet):
            r.pose(f, (s * 13, -12 + 43 * s * sin(p), 0))

    return r, r.animate(pose, 1.42, -12)


def balloon_walrus():
    r = model(0.63, 0.291, 0.211)
    r.fur(B, (-0.043, 0, 0), (0.413, 0.303, 0.259), L)
    r.mane(B, (0.249, 0, 0.068), (0.207, 0.23, 0.198), L)
    eyes(r, B, 0.394, 0.114, 0.136, 0.049)
    fins = pair(r, 'fin', 0.019, 0.211, -0.096)
    for s, b in zip(SIDES, fins):
        r.ball(B, (0.421, s * 0.08, 0.05), (0.097, 0.109, 0.084), '#ca9466')
        r.cone(B, (0.445, 0.121 * s, 0.019), (0.513, 0.148 * s, -0.272), 0.053, 0.009, W)
        r.ball(b, (-0.091, s * 0.108, 0), (0.187, 0.097, 0.046), L, (0, 0, -33 * s))
        for j in range(3):
            r.bind(B, (-0.249 + 0.118 * j, s * (0.243 + 0.036 * j), 0), (0.14, 0.047, 0.206), S, metal=0.8)
            r.ball(B, (-0.249 + 0.118 * j, s * (0.268 + 0.036 * j), 0.039), 0.021, G)
        r.ring(B, (-0.096 + 0.196 * s, 0, 0), 0.269, 0.021, P, (0, 90, 0))
    r.ball(B, (0.497, 0, 0.089), 0.049, N)
    floats = []
    for j, c in enumerate([R, G, D]):
        b = r.bone('balloon' + str(j), B, (-0.089, 0, 0.183))
        floats.append(b)
        x, y, z = [(-0.159, -0.223, 0.43), (0.099, 0, 0.538), (-0.181, 0.244, 0.443)][j]
        r.cone(b, O, (x, y, z - 0.16), 0.011, 0.011, P)
        r.ball(b, (x, y, z), (0.181, 0.181, 0.222), c, metal=0.45)
        r.ball(b, (x + 0.061, y - 0.146, z + 0.099), (0.036, 0.024, 0.054), W, outline=False)
        r.cone(b, (x, y, z - 0.241), (x, y, z - 0.199), 0.039, 0.016, c)

    def pose(p, attack):
        bob(r, B, p, 0.049, 0.043)
        for j, b in enumerate(floats):
            r.pose(b, (8 * cos(p + j * 0.14), 11 * sin(p + j * 0.1), 0))
        for s, b in zip(SIDES, fins):
            r.pose(b, (s * (22 * sin(p) - 19), 0, 11 * s * cos(p)))

    return r, r.animate(pose, 1.41, 4)


def chandelier_drake():
    r = model(0.701)
    r.tendril(
        B,
        [
            (-0.591, 0, 0.199),
            (-0.48, 0, -0.016),
            (-0.223, 0, -0.072),
            (0.091, 0, 0),
            (0.182, 0, 0.218),
            (0.346, 0, 0.274),
        ],
        0.039,
        0.082,
        S,
        metal=0.89,
    )
    h = r.bone('wyrm', B, (0.368, 0, 0.298))
    r.scales(h, O, (0.159, 0.131, 0.119), D)
    r.box(h, (0.12, 0, -0.013), (0.222, 0.189, 0.092), S)
    eyes(r, h, 0.093, 0.106, 0.056, 0.049, G, None, 1.8)
    jaw = r.bone('jaw', h, (0.043, 0, -0.065))
    r.box(jaw, (0.086, 0, 0), (0.196, 0.138, 0.041), D)
    mist = r.bone('breath', h, (0.175, 0, -0.059))
    for j in range(4):
        r.ball(mist, (j * 0.082, 0, -0.05 * j), 0.042 + 0.016 * j, I, alpha=0.51, glow=1.1)
    wings = pair(r, 'silver', 0.026, 0.041, 0.046)
    drops = []
    flames = []
    for s, b in zip(SIDES, wings):
        r.cone(h, (0, s * 0.054, 0.048), (-0.151, s * 0.119, 0.207), 0.045, 0, I, seg=5)
        r.path(
            b,
            [O, (0.111, s * 0.237, 0.139), (0.014, 0.439 * s, 0.176), (-0.127, 0.594 * s, 0.111)],
            0.032,
            0.019,
            S,
            metal=1,
        )
        for j in range(4):
            y = s * (0.166 + 0.116 * j)
            x = 0.107 - 0.037 * j
            end = (-0.331 - 0.031 * j, y, 0.029)
            r.cone(b, (x, y, 0.146), end, 0.013, 0.013, S)
            for k in range(4):
                u = k / 4
                r.ball(b, (x * (1 - u) + end[0] * u, y, 0.146 - 0.117 * u), 0.031, I, outline=False)
            drop = r.bone('pendant' + b + str(j), b, end)
            drops.append(drop)
            r.fluted(drop, [(0.004, -0.163), (0.044, -0.059), (0.016, 0)], I, n=5, smooth=False)
    for j in range(4):
        x = -0.471 + 0.177 * j
        z = 0.124 + 0.059 * cos(j / 3)
        r.cone(B, (x, 0, -0.039), (x, 0, z), 0.029, 0.026, W)
        r.ring(B, (x, 0, z - 0.019), 0.044, 0.015, G)
        f = r.bone('flame' + str(j), B, (x, 0, z))
        flames.append(f)
        r.fluted(f, [(0.021, 0), (0.048, 0.05), (0.003, 0.149)], '#53eeff', glow=1.6)

    def pose(p, attack):
        bob(r, B, p, 0.052)
        flap(r, wings, p - 0.04, 26, 13)
        r.pose(h, (0, 8 * sin(p), 9 * cos(p)))
        r.pose(jaw, (0, 17 + 12 * sin(2 * p), 0))
        r.pose(mist, scale=0.65 + 0.35 * sin(2 * p))
        for j, b in enumerate(drops):
            r.pose(b, (-12 * sin(p - j * 0.057), 16 * cos(p - j * 0.057), 0))
        for j, b in enumerate(flames):
            r.pose(b, (0, -14 + 14 * cos(3 * p + j * 0.12), 0), scale=1 + 0.205 * sin(3 * p + j * 0.14))

    return r, r.animate(pose, 1.34, 17)


def zeppelin_whale():
    r = model(0.772, 0.327, 0.187)
    blue = '#477baa'
    r.casing(B, (0.056, 0, 0), (0.497, 0.281, 0.296), blue)
    r.ball(B, (0.138, 0, -0.119), (0.396, 0.257, 0.197), S)
    r.ball(B, (0.335, 0, -0.087), (0.214, 0.221, 0.036), N)
    eyes(r, B, 0.391, 0.201, 0.029, 0.052)
    tail = fluke(r, -0.356, blue)
    for j in [-1, 0, 1]:
        r.ring(B, (0.038 + j * 0.202, 0, 0), 0.291 - 0.024 * abs(j), 0.016, P, (0, 90, 0))
    r.bind(B, (0, 0, -0.458), (0.472, 0.209, 0.154), L, bevel=0.043)
    r.box(B, (0, 0, -0.378), (0.501, 0.247, 0.043), N)
    fins = pair(r, 'engine', 0.101, 0.209, -0.064)
    for s, b in zip(SIDES, fins):
        for j in [-1, 0, 1]:
            r.box(B, (0.129 * j, s * 0.105, -0.456), (0.077, 0.026, 0.067), G, glow=1.4)
            r.cone(B, (0.196 * j, 0.139 * s, -0.216), (0.177 * j, 0.087 * s, -0.401), 0.014, 0.014, P)
        r.path(
            B,
            [
                (-0.341, 0, 0.138),
                (-0.149, 0.257 * s, 0.111),
                (0.062, 0.284 * s, 0.094),
                (0.243, 0.25 * s, 0.096),
                (0.432, 0.124 * s, 0.127),
            ],
            0.013,
            0.011,
            P,
            outline=False,
        )
        r.ball(b, (-0.029, s * 0.146, 0), (0.13, 0.21, 0.056), blue, (0, 0, s * 21))
        r.cone(b, (-0.123, 0.281 * s, 0), (0.128, 0.281 * s, 0), 0.048, 0.065, L)
        prop = r.bone('prop' + b, b, (0.144, s * 0.281, 0))
        r.ball(prop, O, (0.021, 0.034, 0.149), G)
        r.ball(prop, (0.021, 0, 0), 0.041, N)

    def pose(p, attack):
        r.pose(B, (5 * cos(p), 5 * sin(p), 0), (0, 0.047 * cos(p), 0.051 * sin(p)))
        r.pose(tail, (0, 14 * cos(p), 28 * sin(p - 0.16)))
        for s, b in zip(SIDES, fins):
            r.pose(b, (s * 12 * cos(p), 0, 0))
            r.pose('prop' + b, (s * 360 * p, 0, 0))

    return r, r.animate(pose, 1.58, 15)


ENEMIES = {
    'ski_badger': (ski_badger, 128, 1.6, True),
    'strapped_penguin': (strapped_penguin, 128, 1.6, False),
    'dispatch_swallow': (dispatch_swallow, 128, 1.0, False),
    'goggles_owl': (goggles_owl, 128, 1.6, False),
    'icicle_wasp': (icicle_wasp, 128, 1.0, False),
    'winged_pike': (winged_pike, 128, 1.6, False),
    'cloud_sheep': (cloud_sheep, 128, 1.6, False),
    'bagpipe_goose': (bagpipe_goose, 128, 1.6, False),
    'kite_yeti': (kite_yeti, 128, 1.6, False),
    'globe_beetle': (globe_beetle, 128, 1.6, False),
    'narwhal_lance': (narwhal_lance, 128, 1.6, False),
    'snowflake_jelly': (snowflake_jelly, 128, 1.6, False),
    'umbrella_fox': (umbrella_fox, 128, 1.6, False),
    'bomb_stork': (bomb_stork, 128, 1.6, False),
    'plough_goat': (plough_goat, 128, 1.6, True),
    'last_sentry': (last_sentry, 128, 1.6, False),
    'samovar_balloon': (samovar_balloon, 128, 1.6, False),
    'mirror_crane': (mirror_crane, 128, 1.6, False),
    'vulture_sleigh': (vulture_sleigh, 128, 1.6, False),
    'yakbee': (yakbee, 128, 1.6, False),
    'carpet_moose': (carpet_moose, 128, 1.6, False),
    'moth_matron': (moth_matron, 128, 1.6, False),
    'propeller_bear': (propeller_bear, 128, 1.6, False),
    'balloon_walrus': (balloon_walrus, 128, 1.6, False),
    'chandelier_drake': (chandelier_drake, 128, 1.6, False),
    'zeppelin_whale': (zeppelin_whale, 128, 1.6, False),
}


def parachute_hedgehog():
    r = model(.42, .2, .18)
    r.fur(B, O, (.24, .22, .22), L)
    for i, (x, w) in enumerate(((.06, .2), (-.05, .21), (-.15, .16), (-.215, .06))):
        for j in range(9 if i < 3 else 5):
            u = (j-4)/11 if i < 3 else j/5
            y, z = w*sin(u), w*cos(u)
            r.cone(B, (x, y, z), (x-.11-.03*i, 1.62*y, 1.62*z), .05, .004, ('#e0b070', '#5a3a2c')[(i+j) % 2], seg=6)
    r.mane(B, (.14, 0, -.02), (.12, .13, .12), P)
    r.cone(B, (.2, 0, -.03), (.32, 0, -.01), .065, .02, P)
    r.ball(B, (.33, 0, -.005), .04, N)
    goggles(r, B, .22, .08, .06, .075)
    feet = pair(r, 'foot', .03, .09, -.15)
    for f in feet:
        r.cone(f, O, (.02, 0, -.09), .035, .035, P)
        r.ball(f, (.05, 0, -.1), (.08, .05, .035), A)
    dome = r.bone('dome', B, (0, 0, .5))
    n = 10
    for i in range(n):
        a, b = i/n, (i+1)/n
        rows = [(.35, -.03), (.32, .08), (.2, .18), (.03, .22)]
        for (r1, z1), (r2, z2) in zip(rows, rows[1:]):
            m, c = (a+b)/2, (R, W)[i % 2]
            r.cone(dome, (r1*cos(m), r1*sin(m), z1), (r2*cos(m), r2*sin(m), z2), .33*r1, max(.03, .33*r2), c, outline=False)
            r.rag(dome, (r1*cos(m), r1*sin(m), z1), .331*r1, c, outline=False)
    r.ball(dome, (0, 0, .225), .05, G)
    r.ring(dome, (0, 0, -.06), .42, .022, N, n=30)
    for i in range(4):
        a = i/4+.125
        r.cone(dome, (.36*cos(a), .36*sin(a), -.05), (.05*cos(a), .08*sin(a), -.42), .013, .013, W, outline=False)

    def pose(p, attack):
        r.pose(B, (9*sin(p), 5*cos(p), 0), (0, .03*sin(p), .05*sin(p, .2)))
        r.pose(dome, (-6*sin(p, -.1), -4*cos(p, -.1), 0), scale=(1+.05*sin(2*p), 1+.05*sin(2*p), 1-.07*sin(2*p)))
        for s, f in zip(SIDES, feet):
            r.pose(f, (0, 30*s*sin(2*p), 0))
    return r, r.animate(pose, .85, -9)


def chairlift_goat():
    r = model(.42, .27, .2)
    r.bind(B, (0, 0, -.06), (.34, .56, .07), R, bevel=.03)
    r.bind(B, (-.17, 0, .14), (.06, .56, .33), R, (0, -10, 0), bevel=.03)
    r.path(B, [(-.17, .3, -.05), (-.2, .33, .35), (-.12, .22, .72), (0, 0, .8)], .032, .032, S)
    r.path(B, [(-.17, -.3, -.05), (-.2, -.33, .35), (-.12, -.22, .72), (0, 0, .8)], .032, .032, S)
    pulley = r.bone('pulley', B, (0, 0, .88))
    r.ring(pulley, O, .09, .035, G, (90, 0, 0))
    r.box(pulley, O, (.17, .03, .035), N)
    r.box(pulley, O, (.035, .03, .17), N)
    r.cone(B, (-.38, 0, .985), (.38, 0, .985), .02, .02, N)
    goat = r.bone('goat', B, (.0, 0, .0))
    r.fur(goat, (-.02, 0, .13), (.17, .18, .2), W)
    r.ring(goat, (.03, 0, .27), .11, .04, D)
    head = r.bone('head', goat, (.05, 0, .37))
    r.mane(head, O, (.14, .12, .13), W)
    r.horn(head, (.08, 0, -.02), (.24, 0, -.07), .09, .06, P)
    r.ball(head, (.25, 0, -.06), (.035, .05, .035), N, outline=False)
    r.cone(head, (.17, 0, -.1), (.16, 0, -.25), .05, .008, S)
    eyes(r, head, .1, .085, .05, .05, G)
    for s in SIDES:
        r.tendril(head, [(-.02, s*.07, .09), (-.06, s*.13, .2), (-.17, s*.18, .23), (-.25, s*.2, .14)], .045, .015, L)
        r.ball(head, (-.03, s*.16, .0), (.035, .08, .03), P, (s*-15, 0, 0))
    legs = pair(r, 'leg', .15, .1, -.02)
    for b in legs:
        r.limb(b, O, (.1, 0, -.2), .055, .04, W)
        r.ball(b, (.11, 0, -.23), (.06, .05, .05), N)
        r.bind(b, (.13, 0, -.285), (.6, .075, .03), T, bevel=.01)
        r.cone(b, (.42, 0, -.285), (.5, 0, -.23), .032, .02, T)

    def pose(p, attack):
        r.pose(B, (6*sin(p), 7*cos(p), 0), (0, 0, .03*sin(2*p)))
        r.pose(pulley, (0, 180*p, 0))
        r.pose(goat, (-4*sin(p, -.1), 0, 0))
        r.pose(head, (0, 8*sin(2*p), 12*sin(p)))
        for s, b in zip(SIDES, legs):
            r.pose(b, (0, 13*s*sin(p)+6*cos(p, -.15), 0))
    return r, r.animate(pose, 1.12, 2)


ENEMIES.update({
    'parachute_hedgehog': (parachute_hedgehog, 128, 1.6, False),
    'chairlift_goat': (chairlift_goat, 128, 1.6, False),
})

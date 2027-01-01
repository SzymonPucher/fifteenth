"""Flesh, bone, fur and cloth for the weathered models, and jointed limbs whose feet stay where they are put.

Phases are cycles, angles degrees. Limbs are bones of the root: they are laid from joint to joint after the body has been
posed, so nothing comes apart however far it leans. A segment lies along its own +X with +Z towards the bend."""
import math
import random

import bmesh
from mathutils import Matrix, Vector

O = (0, 0, 0)
SIDES = (1, -1)
SIDE, FRONT = (90, 0, 0), (0, 90, 0)


def sin(p, o=0.0):
    return math.sin((p + o) * math.tau)


def cos(p, o=0.0):
    return math.cos((p + o) * math.tau)


def beat(p, frames, turn=0):
    """Smooth loop through evenly spaced keys, which grows by turn every time round."""
    n = len(frames)
    i, u = divmod(p * n, 1)
    a, b, c, d = (frames[int(i + j) % n] + turn * (int(i + j) // n) for j in (-1, 0, 1, 2))
    return b + u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))) / 2


def curve(points, sub=4):
    """Catmull-Rom through points of any dimension, sub steps between two of them."""
    out = []
    last = len(points) - 1
    for i in range(last):
        a, b, c, d = (points[max(0, min(last, i + j))] for j in (-1, 0, 1, 2))
        for k in range(sub):
            u = k / sub
            out.append(tuple(y + u * (z - x + u * (2 * x - 5 * y + 4 * z - w + u * (3 * (y - z) + w - x))) / 2 for x, y, z, w in zip(a, b, c, d)))
    return out + [tuple(points[-1])]


# --- meshes ----------------------------------------------------------------

def _skin(bm, hoops):
    for one, two in zip(hoops, hoops[1:]):
        for a in range(len(one)):
            bm.faces.new((one[a - 1], one[a], two[a], two[a - 1]))
    bm.faces.new(hoops[0][::-1])
    bm.faces.new(hoops[-1])


def _close(r, b, bm, color, **k):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return r._add(b, bm, Matrix.Identity(4), color, **k)


def _tube(bm, points, radii, n, across=None):
    pts = [Vector(p) for p in points]
    u = Vector(across) if across else (pts[1] - pts[0]).orthogonal()
    hoops = []
    for i, (p, rad) in enumerate(zip(pts, radii)):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized()
        v = t.cross(u).normalized()
        u = v.cross(t)
        a, c = rad if isinstance(rad, tuple) else (rad, rad)
        hoops.append([bm.verts.new(p + u * max(a, .0006) * cos(j / n) + v * max(c, .0006) * sin(j / n)) for j in range(n)])
    _skin(bm, hoops)


def bundle(r, b, strands, color, n=7, sub=1, **k):
    """Many tapering strands in one mesh: fur, teeth, thorns, fingers, straps. Each is (points, radii[, first axis])."""
    bm = bmesh.new()
    for points, radii, *across in strands:
        if sub > 1:
            flat = [rad if isinstance(rad, tuple) else (rad, rad) for rad in radii]
            rows = curve([(*p, *f) for p, f in zip(points, flat)], sub)
            points, radii = [q[:3] for q in rows], [q[3:] for q in rows]
        _tube(bm, points, radii, n, *across)
    return _close(r, b, bm, color, **k)


def wire(r, b, points, r1, r2, color, sub=5, n=10, **k):
    """Smooth tapering tube through a few points."""
    pts = curve(points, sub)
    return bundle(r, b, [(pts, [r1 + (r2 - r1) * i / (len(pts) - 1) for i in range(len(pts))])], color, n, **k)


def dots(r, b, places, size, color, **k):
    """Studs, rivets, warts: small balls in one mesh. A place may carry its own size as a fourth number."""
    bm = bmesh.new()
    for x, y, z, *own in places:
        q = own[0] if own else size
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1, matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((q, q, q, 1)))
    return _close(r, b, bm, color, **k)


def loft(r, b, rows, color, square=2.0, n=20, sub=4, bulge=None, **k):
    """Smooth body through rows of (x, y, z, half width across, half height); square 2 is round, 4 boxy, 1.2 a blade.
    bulge(u, a) scales the section at u along the body and a turns around it, from the left over the top."""
    rows = curve(rows, sub)
    bm = bmesh.new()
    hoops = []
    for i, (x, y, z, w, h) in enumerate(rows):
        t = (Vector(rows[min(i + 1, len(rows) - 1)][:3]) - Vector(rows[max(i - 1, 0)][:3])).normalized()
        side = Vector((0, 1, 0))
        side = (side - t * side.dot(t)).normalized()
        up = t.cross(side)
        hoop = []
        for a in range(n):
            c, s = (math.copysign(abs(v) ** (2 / square), v) for v in (cos(a / n), sin(a / n)))
            f = bulge(i / (len(rows) - 1), a / n) if bulge else 1
            hoop.append(bm.verts.new(Vector((x, y, z)) + side * max(w * f, .001) * c + up * max(h * f, .001) * s))
        hoops.append(hoop)
    _skin(bm, hoops)
    return _close(r, b, bm, color, **k)


def horn(r, b, points, radius, color, ridges=10, depth=.13, sub=9, n=14, taper=1.4, **k):
    """Curved horn with growth rings that fade out towards the tip."""
    pts = curve(points, sub)
    last = len(pts) - 1
    rad = []
    for i in range(len(pts)):
        u = i / last
        saw = (u * ridges) % 1
        rad.append(max(.0008, radius * (1 - u ** taper) * (1 + depth * (1 - u) * (1 - abs(2 * saw - 1)) if ridges else 1)))
    return bundle(r, b, [(pts, rad)], color, n, **k)


def sheet(r, b, at, color, nu=10, nv=10, thick=.01, **k):
    """Cloth, membrane or bent plate: at(u, v) gives its points for u and v in 0..1."""
    p = [[Vector(at(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    round_ = all((q[0] - q[nv]).length < 1e-5 for q in p)      # meets itself, like a hood or a skirt
    bm = bmesh.new()
    top, low = [], []
    for i in range(nu + 1):
        a, c = [], []
        for j in range(nv + (not round_)):
            du = p[min(i + 1, nu)][j] - p[max(i - 1, 0)][j]
            dv = p[i][(j + 1) % nv] - p[i][j - 1] if round_ else p[i][min(j + 1, nv)] - p[i][max(j - 1, 0)]
            m = du.cross(dv)
            m = m.normalized() if m.length > 1e-9 else Vector((0, 0, 1))
            a.append(bm.verts.new(p[i][j] + m * thick / 2))
            c.append(bm.verts.new(p[i][j] - m * thick / 2))
        top.append(a)
        low.append(c)
    wide = len(top[0])
    for i in range(nu):
        for j in range(nv):
            h = (j + 1) % wide
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][h], top[i][h]))
            bm.faces.new((low[i][j], low[i][h], low[i + 1][h], low[i + 1][j]))
    if round_:
        rims = [[(i, j) for j in range(nv)] for i in (0, nu)]
    else:
        rims = [[(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]]
    for rim in rims:
        for (i, j), (g, h) in zip(rim, rim[1:] + rim[:1]):
            bm.faces.new((top[i][j], top[g][h], low[g][h], low[i][j]))
    return _close(r, b, bm, color, **k)


def shroud(r, b, rows, color, folds=9, deep=.1, tatter=.06, n=72, seed=1, thick=.014, sub=4, open=0, **k):
    """Hanging cloth around the Z axis through (x, z, half width, half depth) from the top down, in folds that deepen
    towards a torn hem. open leaves out that share of the turn, at the front."""
    rnd = random.Random(seed)
    a1, a2, a3 = (rnd.random() for _ in range(3))
    rags = [rnd.random() for _ in range(folds * 3)]
    rows = curve(rows, sub)
    turn = 1 - open

    def at(u, v):
        x, z, w, d = rows[round(u * (len(rows) - 1))]
        a = open / 2 + v * turn
        f = 1 + deep * u ** 1.3 * (sin(a * folds + a1) + .45 * sin(a * (folds * 2 + 1) + a2) + .25 * sin(a * 3 + a3))
        g = v * len(rags) if open else (v % 1) * len(rags)
        i = int(g)
        t = g - i
        hem = rags[i % len(rags)] * (1 - t) + rags[(i + 1) % len(rags)] * t
        return (x + d * f * cos(a), w * f * sin(a), z - tatter * (hem - .35) * u ** 4)
    return sheet(r, b, at, color, len(rows) - 1, n, thick, **k)


def fur(r, b, places, color, length=.09, width=.03, seed=2, flat=.55, n=6, **k):
    """Pointed locks at (root, direction[, scale]), each with a bend and an uneven length of its own."""
    rnd = random.Random(seed)
    out = []
    for root, way, *size in places:
        q = (size[0] if size else 1) * rnd.uniform(.78, 1.2)
        a, d = Vector(root), Vector(way).normalized()
        bow = Vector((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), rnd.uniform(-.34, -.05)))
        l, w = length * q, width * q
        out.append(([a - d * l * .2, a + d * l * .25, a + (d + bow * .4).normalized() * l * .65, a + (d + bow).normalized() * l],
                    [w * .55, (w, w * flat), (w * .62, w * flat * .6), .0008], d.cross(Vector((.13, .21, 1))).normalized()))
    return bundle(r, b, out, color, n, **k)


# --- hands and heads -------------------------------------------------------

def fist(r, b, color, size=1.0, haft=.02, at=O, nail=None):
    """Fingers closed round a haft that lies along X; the wrist leaves it at grip()."""
    x, y, z = at
    ring = haft + .011 * size
    bundle(r, b, [([Vector(grip(size)) + Vector(at), Vector((x - .012 * size, y, z + .022 * size)), Vector((x + .006 * size, y, z + .008 * size))],
                   [.03 * size, (.046 * size, .038 * size), (.05 * size, .036 * size)], (1, 0, 0))], color, 12, sub=3)
    bundle(r, b, [([(x + (i - 1.5) * .024 * size, y + ring * cos(a), z + ring * sin(a)) for a in (.1, .95, .8, .65, .52)],
                   [.0145 * size, .0155 * size, .0145 * size, .013 * size, .009 * size]) for i in range(4)]
           + [([(x + .02 * size, y - ring * .4, z + ring * 1.1), (x + .045 * size, y - ring, z), (x + .04 * size, y - ring * .5, z - ring)],
               [.016 * size, .014 * size, .01 * size])], color, 8, sub=2)
    if nail:
        dots(r, b, [(x + (i - 1.5) * .024 * size, y - ring * 1.06, z + ring * .1, .009 * size) for i in range(4)], 0, nail)


def grip(size=1.0):
    return (-.05 * size, 0, .038 * size)


def claw(r, b, color, size=1.0, nail=None, curl=.6, side=1, thin=1.0):
    """Open hand carrying the forearm on along +X, fingers bent towards -Z, thumb on the side given."""
    loft(r, b, [(-.012 * size, 0, 0, .024 * size * thin, .021 * size), (.03 * size, 0, .002, .042 * size * thin, .022 * size), (.062 * size, 0, 0, .042 * size * thin, .016 * size)], color, 2.4, 12)
    tips, fingers = [], []
    for i in range(4):
        y = (i - 1.5) * .021 * size
        l = (.062, .074, .07, .054)[i] * size
        pts = [(.055 * size, y, 0), (.055 * size + l * .5, y * 1.35, -.01 * size * curl), (.055 * size + l * (1 - .2 * curl), y * 1.45, -l * .55 * curl), (.055 * size + l * (1.12 - .5 * curl), y * 1.4, -l * 1.05 * curl)]
        w = .0125 * size * thin
        fingers.append((pts, [w * 1.1, w, w * .92, w * .7]))
        tips.append((pts[2:], [w * .8, .001]))
    thumb = [(.015 * size, side * .03 * size, -.004), (.045 * size, side * .058 * size, -.018 * size), (.075 * size, side * .06 * size, -.045 * size * (curl + .3))]
    fingers.append((thumb, [.015 * size * thin, .013 * size * thin, .009 * size * thin]))
    bundle(r, b, fingers, color, 8, sub=2)
    if nail:
        bundle(r, b, [([p[1], Vector(p[1]) + (Vector(p[1]) - Vector(p[0])).normalized() * .035 * size], [q[0], .001]) for p, q in tips], nail, 6)


def lamps(r, b, x, y, z, size, color, glow=1.8, slit=None, yaw=20, socket=None):
    """A pair of eyes set into sockets, with an upright slit if asked for."""
    for s in SIDES:
        if socket:
            r.ball(b, (x - size * .95, s * (y + size * .1), z), (size * 1.35, size * 1.6, size * 1.4), socket)
        r.ball(b, (x, s * (y + size * .22), z), (size * .7, size, size * .8), color, (0, 0, s * yaw), glow=glow)
        if slit:
            r.ball(b, (x + size * .5, s * (y + size * .42), z), (size * .36, size * .2, size * .7), slit, (0, 0, s * yaw))


# --- joints ----------------------------------------------------------------

def spot(r, b, point=O):
    """Where a point of a posed bone is, seen from the root."""
    o, v = r.bones[b], Vector(point)
    while o is not r.root:
        v = o.matrix_basis @ v
        o = o.parent
    return v


def aim(r, b, at, to, up=(0, 0, 1), stretch=0):
    """Lay a bone of the root from one place to another along its +X, its +Z towards up. stretch is its own length, if it may give."""
    at, to = Vector(at), Vector(to)
    x = (to - at).normalized()
    y = Vector(up).cross(x)
    if y.length < 1e-5:
        y = Vector((.01, 1, 0)).cross(x).cross(x)
    y.normalize()
    turn = Matrix((x, y, x.cross(y))).transposed().to_euler()
    r.pose(b, [math.degrees(a) for a in turn], at, ((to - at).length / stretch, 1, 1) if stretch else 1)


def bend(r, upper, lower, hip, foot, a, b, pole):
    """Two rigid bones of lengths a and b from hip to foot, the joint between them pushed towards pole."""
    hip, foot = Vector(hip), Vector(foot)
    d = foot - hip
    far = min(max(d.length, abs(a - b) + .002), a + b - .0005)
    u = d.normalized()
    v = Vector(pole)
    v = (v - u * v.dot(u)).normalized()
    along = (a * a + far * far - b * b) / (2 * far)
    knee = hip + u * along + v * max(0, a * a - along * along) ** .5
    aim(r, upper, hip, knee, pole)
    aim(r, lower, knee, foot, pole)
    return knee


def trail(r, bones, at):
    """Thread bones along the line at(u), u from 0 at the first to 1 at the last, each with its +X towards the one before."""
    n = len(bones) - 1
    p = [Vector(at(i / n)) for i in range(n + 1)]
    for i, b in enumerate(bones):
        d = p[max(0, i - 1)] - p[min(n, i + 1)]
        r.pose(b, (0, -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), math.degrees(math.atan2(d.y, d.x))), p[i])


def pace(p, stride, lift, duty=.6):
    """(forward, up, push) of a foot: at rest on the ground for duty of the loop, then carried to the front.
    push runs from 0 over 1 around the toe-off back to 0 at the landing."""
    p %= 1
    if p < duty:
        u = p / duty
        return stride * (.5 - u), 0, max(0, u - .62) / .38 * .6
    u = (p - duty) / (1 - duty)
    return stride * (u * u * (3 - 2 * u) - .5), lift * math.sin(math.pi * u), (.6 + 1.6 * u) * (1 - u) ** 1.2


class Leg:
    """Upper and lower bone and a foot. The foot stands at home, its middle on the ground, with the ankle and the end of
    the toes given in its own space."""

    def __init__(self, r, name, parent, hip, a, b, home, ankle=(-.045, 0, .07), pole=(1, 0, 0), toe=.09, yaw=0):
        self.r, self.parent, self.hip, self.a, self.b = r, parent, hip, a, b
        self.home, self.ankle, self.pole, self.toe, self.yaw = home, ankle, pole, toe, yaw
        self.up, self.low, self.foot = (r.bone(name + part) for part in ('up', 'low', 'foot'))

    def put(self, dx=0, dz=0, pitch=0, dy=0, yaw=0, pole=None):
        """Set the foot down beside its home, rolled over its toes by pitch, and bend the leg to it."""
        a, y = math.radians(pitch), math.radians(self.yaw + yaw)
        roll = self.toe * (1 - math.cos(a)) if pitch > 0 else 0
        x0, y0, z0 = self.home
        rise = self.toe * math.sin(a) if pitch > 0 else 0
        self.r.pose(self.foot, (0, pitch, self.yaw + yaw), (x0 + dx + roll * math.cos(y), y0 + dy + roll * math.sin(y), z0 + max(0, dz) + rise))
        bend(self.r, self.up, self.low, spot(self.r, self.parent, self.hip), spot(self.r, self.foot, self.ankle), self.a, self.b, pole or self.pole)

    def step(self, p, stride, lift, duty=.6, toe=45, dy=0):
        dx, dz, push = pace(p, stride, lift, duty)
        self.put(dx, dz, toe * push, dy)


class Arm:
    """Upper and lower bone from a shoulder, with a hand carried on the lower one. reach() takes a place seen from the root."""

    def __init__(self, r, name, parent, shoulder, a, b, pole=(-1, 0, -.4), hand=True):
        self.r, self.parent, self.shoulder, self.a, self.b, self.pole = r, parent, shoulder, a, b, pole
        self.up, self.low = r.bone(name + 'up'), r.bone(name + 'low')
        self.hand = r.bone(name + 'hand', self.low, (b, 0, 0)) if hand else None

    def reach(self, to, pole=None, wrist=O):
        bend(self.r, self.up, self.low, spot(self.r, self.parent, self.shoulder), to, self.a, self.b, pole or self.pole)
        if self.hand:
            self.r.pose(self.hand, wrist)

    def hang(self, x, y, z, pole=None, wrist=O):
        """Hold the hand at a place seen from the shoulder in the space of the parent."""
        self.reach(spot(self.r, self.parent, Vector(self.shoulder) + Vector((x, y, z))), pole, wrist)


class Biped:
    """Hip, chest and head with two legs; bodies hang their own flesh, arms and weapons on it."""

    def __init__(self, r, hip=.42, waist=.06, neck=(.08, 0, .34), wide=.075, thigh=.2, shin=.2, stance=.1, ankle=(-.045, 0, .07), toe=.09, splay=10, stoop=16, look=-10):
        self.r = r
        r.bone('hip', loc=(0, 0, hip))
        r.bone('chest', 'hip', (0, 0, waist), (0, stoop, 0))
        r.bone('head', 'chest', neck, (0, look, 0))
        self.legs = [Leg(r, f'leg{s}', 'hip', (0, s * wide, 0), thigh, shin, (.015, s * stance, 0), ankle, (1, s * .22, 0), toe, s * splay) for s in SIDES]

    def walk(self, p, stride=.34, lift=.07, duty=.6, bob=.02, sway=.02, twist=9, roll=4, lean=0, nod=2.5, toe=45):
        r = self.r
        on = cos(p, -.3)             # 1 while the left foot carries, -1 while the right one does
        r.pose('hip', (roll * on, 0, -twist * .7 * cos(p)), (0, sway * on, bob * cos(2 * p, -.6) - bob))
        r.pose('chest', (-roll * 1.3 * on, lean + 2 * cos(2 * p, -.1), twist * 1.7 * cos(p, -.03)))
        r.pose('head', (roll * .4 * on, -lean * .7 + nod * cos(2 * p, -.18), -twist * cos(p, -.03)))
        for leg, o in zip(self.legs, (0, .5)):
            leg.step(p + o, stride, lift, duty, toe)

    def stand(self, hip=O, turn=O, chest=O, head=O, front=(.13, 0, 0), back=(-.15, 0, 0), lead=1):
        """Fighting stance: the leading foot forward, both at (forward, up, pitch)."""
        self.r.pose('hip', turn, hip)
        self.r.pose('chest', chest)
        self.r.pose('head', head)
        for leg, s in zip(self.legs, SIDES):
            leg.put(*(front if s == lead else back))


# --- flesh -----------------------------------------------------------------

def brawn_leg(r, leg, girth, skin, boot, sole, cuff=None, bare=False):
    """Muscled thigh and calf with a boot or a bare clawed foot."""
    g, a, b = girth, leg.a, leg.b
    loft(r, leg.up, [(-.03, 0, 0, g * .8, g * .85), (.03, 0, .002, g * 1.08, g * 1.16), (a * .55, 0, .005, g * .92, g), (a * .92, 0, .002, g * .7, g * .74), (a + .02, 0, 0, g * .55, g * .55)], skin, 2.2)
    loft(r, leg.low, [(-.03, 0, .004, g * .5, g * .5), (.01, 0, .008, g * .72, g * .76), (b * .38, 0, -g * .16, g * .74, g * .86), (b * .8, 0, 0, g * .52, g * .56), (b + .01, 0, 0, g * .5, g * .52)], skin if bare else boot, 2.2)
    x, _, z = leg.ankle
    f, w = leg.foot, g * .72
    loft(r, f, [(x, 0, z + .03, w * .62, w * .7), (x - .002, 0, z * .55, w * .72, w * .95), (x + .045, 0, z * .5, w * .86, z * .46), (leg.toe * .72, 0, z * .32, w * .98, z * .3), (leg.toe, 0, z * .24, w * .6, z * .2)], skin if bare else boot, 2.6)
    if bare:
        bundle(r, f, [([(leg.toe * .62, w * .62 * j, z * .3), (leg.toe * .95, w * .74 * j, z * .3), (leg.toe * 1.16, w * .78 * j, .004)], [z * .24, z * .2, .001]) for j in (-1, -.3, .4, 1)], sole, 7)
    else:
        loft(r, f, [(x - w * .85, 0, .008, w * .72, .012), (x + .03, 0, .008, w * .86, .013), (leg.toe * .8, 0, .008, w * 1.05, .013), (leg.toe + .008, 0, .009, w * .6, .011)], sole, 3)
    if cuff:
        for q in (.12, .5, .84):
            r.ring(leg.low, (b * q, 0, -g * .1 * (q == .5)), g * (.78 if q < .8 else .58), .0085, cuff, FRONT)


def brawn_arm(r, arm, girth, skin, brace=None, stud=None):
    """Shoulder, biceps, forearm; an optional bracer with studs."""
    g, a, b = girth, arm.a, arm.b
    loft(r, arm.up, [(-.045, 0, 0, g * .75, g * .8), (.01, 0, 0, g * 1.22, g * 1.28), (a * .3, 0, 0, g * 1.12, g * 1.14), (a * .6, 0, -g * .1, g * .95, g * 1.05), (a * .95, 0, 0, g * .72, g * .74), (a + .02, 0, 0, g * .55, g * .55)], skin, 2.1)
    loft(r, arm.low, [(-.028, 0, .003, g * .56, g * .56), (.012, 0, .004, g * .82, g * .86), (b * .35, 0, 0, g * .98, g * .94), (b * .75, 0, 0, g * .68, g * .66), (b + .01, 0, 0, g * .58, g * .54)], skin, 2.1)
    if brace:
        loft(r, arm.low, [(b * .3, 0, 0, g * 1.05, g * 1.02), (b * .34, 0, 0, g * 1.12, g * 1.08), (b * .86, 0, 0, g * .8, g * .78), (b * .9, 0, 0, g * .72, g * .7)], brace, 2.3)
        for q, w in ((.36, 1.12), (.82, .84)):
            r.ring(arm.low, (b * q, 0, 0), g * w, .007, stud or brace, FRONT, metal=1 if stud else 0)
        if stud:
            bundle(r, arm.low, [([(b * q, 0, g * .8), (b * q, 0, g * 1.55)], [.012, .001]) for q in (.46, .6, .73)], stud, 6, metal=1)


# --- cloth and gear --------------------------------------------------------

def hood(r, b, rows, color, slant=.04, thick=.016, n=30, sub=4, dent=.05, **k):
    """Cowl along X through (x, z, half width, half height), from its closed back to the open rim, whose top leans out by slant."""
    rows = curve(rows, sub)

    def at(u, v):
        x, z, w, h = rows[round(u * (len(rows) - 1))]
        f = 1 + dent * (sin(v * 3, .1) + .6 * sin(v * 7, u)) * u
        return (x + slant * sin(v) * u ** 4, w * f * cos(v), z + h * f * sin(v) + .02 * u * max(0, sin(v)) ** 6)
    return sheet(r, b, at, color, len(rows) - 1, n, thick, **k)


def flap(r, name, parent, at, width, length, color, seed=1, rags=5, thick=.012, bow=.02, taper=.9, trim=None):
    """A torn length of cloth or hide on a bone of its own, hanging down from it across Y."""
    rnd = random.Random(seed)
    b = r.bone(name, parent, at)
    ends = [rnd.uniform(.72, 1.08) for _ in range(rags + 1)]

    def pt(u, v):
        g = v * rags
        i = min(rags - 1, int(g))
        long = ends[i] + (ends[i + 1] - ends[i]) * (g - i)
        long -= .16 * abs(math.sin(g * math.pi)) * u
        return (bow * sin(v * 1.5 + seed * .3) * (.3 + u), width * (v - .5) * (1 + (taper - 1) * u), -length * u * (1 + (long - 1) * u))
    sheet(r, b, pt, color, 9, rags * 4, thick)
    if trim:
        wire(r, b, [(.012, -width * .5, 0), (.02, 0, -.005), (.012, width * .5, 0)], .014, .014, trim)
    return b


def lunge(body, p, lead=1, reach=1.0, twist=1.0, dip=1.0):
    """Wind up over the back foot, step in with the leading one, strike at 5/8 of the loop and come back."""
    side = -1 if lead > 0 else 1
    body.stand((beat(p, (0, -.03, -.055, -.06, .035, .09, .07, .02)) * reach, 0, beat(p, (-.015, -.025, -.01, 0, -.02, -.065, -.055, -.025)) * dip),
               (0, 0, side * twist * beat(p, (0, 4, 9, 11, -3, -9, -7, -2))),
               (0, dip * beat(p, (0, -4, -12, -15, 4, 21, 16, 6)), side * twist * beat(p, (0, 8, 17, 21, -5, -19, -13, -3))),
               (0, dip * beat(p, (0, 2, 7, 9, -4, -13, -9, -3)), -side * twist * beat(p, (0, 9, 20, 24, -6, -20, -14, -3))),
               (beat(p, (.1, .1, .1, .075, .15, .17, .17, .125)), beat(p, (0, 0, 0, .055, .035, 0, 0, .022)), 0),
               (-.14, 0, beat(p, (0, 0, 0, 0, 14, 34, 26, 6))), lead)


# --- beasts ----------------------------------------------------------------

class Beast:
    """A trunk on four hoofed legs of three joints each. Bones: body, neck, head and tail; the legs come fore left, fore
    right, hind left, hind right."""

    def __init__(self, r, height, fore, hind, front=(.2, .18), back=(.2, .2), cannon=(.15, .19), stance=1.15, spread=(.0, -.05), neck=(.3, 0, .1), head=(.22, 0, .1), tail=(-.4, 0, .1), toe=.05):
        self.r = r
        r.bone('body', loc=(0, 0, height))
        r.bone('neck', 'body', neck)
        r.bone('head', 'neck', head)
        r.bone('tail', 'body', tail)
        self.legs = []
        for f, hip, (a, b), shank, dx in ((True, fore, front, cannon[0], spread[0]), (False, hind, back, cannon[1], spread[1])):
            for s in SIDES:
                at = (hip[0], s * hip[1], hip[2])
                ankle = (-.012, 0, shank) if f else (-.06, 0, shank)
                self.legs.append(Leg(r, f'{"fore" if f else "hind"}{s}', 'body', at, a, b, (hip[0] + dx, s * hip[1] * stance, 0), ankle, (-1, 0, .15) if f else (1, 0, .2), toe, s * 4))

    def walk(self, p, stride=.3, lift=.07, duty=.64, bob=.014, sway=.014, pitch=2, roll=3, toe=40):
        """Four beats: hind left, fore left, hind right, fore right; the head dips as each fore foot lands."""
        r = self.r
        r.pose('body', (roll * cos(p, -.2), pitch * sin(2 * p, .05), 1.5 * sin(p)), (0, sway * cos(p, -.2), bob * cos(2 * p, -.1) - bob))
        r.pose('neck', (0, 4 * cos(2 * p, -.12), 3 * sin(p)))
        r.pose('head', (-roll * .6 * cos(p, -.2), -4 * cos(2 * p, -.16), -2 * sin(p)))
        for leg, o in zip(self.legs, (.75, .25, 0, .5)):
            leg.step(p + o, stride, lift, duty, toe)

    def gore(self, p, reach=1.0, dip=1.0, rear=1.0):
        """Sink back onto the haunches with the head up, then drive off the hind legs into a low blow; returns how far it is."""
        r = self.r
        k = beat(p, (0, -.4, -.9, -1, .3, 1, .65, .15))
        r.pose('body', (0, rear * beat(p, (0, -3, -8, -10, -4, 7, 5, 1)), 0), (reach * beat(p, (0, -.04, -.085, -.095, .03, .1, .07, .02)), 0, beat(p, (0, -.015, -.02, -.02, .0, -.045, -.035, -.012))))
        r.pose('neck', (0, dip * beat(p, (0, -8, -18, -20, 14, 34, 24, 7)), 0))
        r.pose('head', (0, dip * beat(p, (0, 4, 12, 16, 22, 14, 10, 3)), 0))
        fore = beat(p, (0, 0, 0, -.02, .1, .13, .13, .05))
        self.legs[0].put(fore, beat(p, (0, 0, .03, .07, .08, 0, 0, .04)), beat(p, (0, 0, 20, 40, 14, 0, 0, 16)))
        self.legs[1].put(fore * .55 - .03, beat(p, (0, 0, 0, .03, .05, 0, 0, 0)), beat(p, (0, 0, 0, 22, 10, 0, 0, 0)))
        push = beat(p, (0, 0, 0, 2, 20, 32, 20, 4))
        self.legs[2].put(-.03, 0, push)
        self.legs[3].put(.05, 0, push * .7)
        return k


def hoofed(r, leg, girth, coat, shin, hoof, cloven=True, **k):
    """Flesh for one leg of a beast: muscle above, bone and tendon below, a split hoof."""
    g, a, b = girth, leg.a, leg.b
    x, _, z = leg.ankle
    loft(r, leg.up, [(-.07, 0, 0, g * .7, g * .9), (-.01, 0, 0, g * 1.15, g * 1.7), (a * .45, 0, .003, g * .95, g * 1.3), (a * .9, 0, 0, g * .6, g * .72), (a + .02, 0, 0, g * .46, g * .5)], coat, 2.2, 18)
    loft(r, leg.low, [(-.025, 0, 0, g * .5, g * .6), (.02, 0, -.004, g * .6, g * .8), (b * .5, 0, 0, g * .44, g * .5), (b * .92, 0, 0, g * .38, g * .42), (b + .02, 0, 0, g * .34, g * .36)], coat, 2.2, 16)
    bundle(r, leg.foot, [([(x, 0, z + .024), (x, 0, z), (x * .8, 0, z * .7), (x * .5, 0, z * .42), (x * .2 - .006, 0, z * .3), (.012, 0, .036)], [g * .32, (g * .4, g * .46), (g * .28, g * .33), (g * .29, g * .34), (g * .37, g * .42), g * .32], (0, 1, 0))], shin, 14, 3)
    for j in SIDES if cloven else (0,):
        w = g * (.3 if cloven else .5)
        bundle(r, leg.foot, [([(-.004, j * g * .22, .058), (.012, j * g * .28, .03), (.026, j * g * .3, .001)], [(w * .8, w * 1.05), (w * 1.05, w * 1.4), (w * 1.2, w * 1.7)], (0, 1, 0))], hoof, 10, 2, **k)


def rack(r, b, s, size, color, base=(0, .05, .08), thick=.03, n=8, tines=6, palm=0, droop=0, **k):
    """One antler: a beam swept back, out and up again, tines from its front, the crown forked."""
    at = lambda x, y, z: (base[0] + x * size, s * (base[1] + y * size), base[2] + z * size)
    beam = curve([at(*q) for q in ((.03, -.03, -.05), (-.05, .1, .1), (-.09, .26, .24), (-.03, .37, .42), (.08, .39, .6), (.15, .33, .74))], 6)
    m = len(beam) - 1
    fat = [thick * (1 - .72 * (i / m) ** 1.3) * (1 + .06 * math.sin(i * 1.9)) for i in range(m)] + [.001]
    out = [(beam, fat), ([beam[0], beam[1], beam[2]], [thick * 1.5, thick * 1.45, thick * .9])]
    for i in range(tines):
        q = Vector(beam[round(m * (.14 + .7 * i / max(1, tines - 1)))])
        long = size * (.25, .3, .27, .23, .19, .15, .12)[i % 7]
        way = Vector((1, s * (.25 - .17 * i), .3 + .22 * i)).normalized()
        w = fat[round(m * (.14 + .7 * i / max(1, tines - 1)))]
        out.append(([q - way * w * .4, q + way * long * .45, q + way * long * .8 + Vector((0, 0, long * .12)), q + way * long + Vector((-.02 * size, 0, long * .3))], [w * .85, w * .66, w * .4, .001]))
        if i in (1, 3):
            back = Vector((-1, s * .5, .8)).normalized()
            out.append(([q, q + back * long * .4, q + back * long * .62 + Vector((0, 0, long * .1))], [w * .7, w * .45, .001]))
    bundle(r, b, out, color, n, 2, **k)
    if palm:
        sheet(r, b, lambda u, v: Vector(beam[round(m * (.38 + .54 * u))]) + Vector((palm * size * v * (1 - .5 * u) * (1 + .25 * abs(math.sin(u * 9))), -s * .05 * size * v, .1 * size * v)), color, 12, 5, thick * .55, **{q: w for q, w in k.items() if q != 'smooth'})
    return beam

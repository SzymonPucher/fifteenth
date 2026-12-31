"""Motion helpers. Phases are cycles, rotations degrees, sides -1 and +1."""
from math import asin, atan2, degrees, radians, sin as msin, cos as mcos
import bpy
from mathutils import Vector
from enemies import sin, cos, INK


def eyes(r, b, x, y, z, size=.05, color='#fff4d7', pupil=INK, glow=0):
    """Place paired forward eyes with optional outward-facing pupils."""
    for s in (-1, 1):
        r.ball(b, (x, s*y, z), size, color, glow=glow, outline=False)
        if pupil:
            r.ball(b, (x+.78*size, s*(y+.34*size), z+.12*size), .55*size, pupil, outline=False)


def mouth(r, b, loc, width, height, color=INK, glow=0):
    """Add an oval mouth using half-width and half-height."""
    r.ball(b, loc, (.04, width, height), color, outline=False, glow=glow)


def waddle(r, body, feet, p, k=0, stride=.1, lift=.065, roll=7):
    """Rock a torso and step two independent ankle bones ordered right then left."""
    for s, foot in zip((-1, 1), feet):
        up = max(0, s*cos(p))
        r.pose(foot, (0, -16*up, s*6), (s*stride*sin(p), 0, lift*up))
    r.pose(body, (roll*cos(p), 10*k, 5*sin(p)), (.055*k, -.045*cos(p), .032*abs(cos(p))))


def quadruped(r, parent, x, y, height, radius, coat, hoof, prefix='leg'):
    """Build four short legs below a hip at height and return their trot function."""
    legs = []
    for end in (-1, 1):
        for s in (-1, 1):
            b = r.bone(f'{prefix}{end}_{s}', parent, (end*x, s*y, 0))
            r.cone(b, (0, 0, 0), (0, 0, radius-height), radius*1.35, radius*.8, coat)
            r.ball(b, (.02, 0, radius*.72-height), (radius*1.2, radius, radius*.72), hoof)
            legs.append((b, s*end))

    def trot(p, angle=25):
        """Swing diagonal legs together and lift the returning feet."""
        for b, sign in legs:
            r.pose(b, (0, -angle*sign*sin(p), 0), (0, 0, .055*max(0, sign*cos(p))))
    return trot


def hop(r, base, p, height=.15, reach=0):
    """Squash a ground-level pivot at landing and extend it through takeoff."""
    h = max(0, .4-.6*cos(p))
    z = 1-.17*cos(p)-.08*sin(p*2)
    r.pose(base, (0, 12*sin(p), 0), (reach, 0, height*h), (z**-.5, z**-.5, z))


def scuttle(r, parent, pairs, height, span, length, color, radius=.033, prefix='foot'):
    """Make bent radial legs and return a gait accepting an optional front stab."""
    legs = []
    for i in range(pairs):
        u = 1-2*i/max(1, pairs-1)
        for s in (-1, 1):
            b = r.bone(f'{prefix}{i}_{s}', parent, (length*u, .11*s, 0))
            knee = (.13*u, s*span*.63, height*.43)
            r.limb(b, (0, 0, 0), knee, radius, radius, color)
            r.cone(b, knee, (.24*u, s*span, -height), radius, .008, color)
            legs.append((b, i, s))

    def step(p, stab=0):
        """Sweep alternating legs and spear with the leading pair."""
        for b, i, s in legs:
            a = s*(-1)**i
            k = stab if i == 0 else 0
            r.pose(b, (s*15*max(0, a*cos(p)), 32*k-18*abs(k), -s*(16*a*sin(p)+25*k)))
    return step


def flap(r, wings, p, angle=35, bias=0):
    """Flap a right-left pair extending along the Y axis."""
    for s, b in zip((-1, 1), wings):
        r.pose(b, (s*(bias+angle*sin(p)), 0, s*9*cos(p)))


def sway(r, chain, p, pitch=10, yaw=6, lag=.12):
    """Send delayed rotations down a chain of cloth or tentacle bones."""
    for i, b in enumerate(chain):
        r.pose(b, (0, pitch*sin(p-i*lag), yaw*cos(p-i*lag)))


def serpent(r, bones, p, length=1, width=.14, waves=1.2):
    """Pose independent centred segments along a travelling horizontal S curve."""
    for i, b in enumerate(bones):
        u = i/max(1, len(bones)-1)
        q = p-u*waves
        dy = width*6.283185*waves*cos(q)
        r.pose(b, (0, 0, degrees(atan2(dy, length))), (length*(.5-u), width*sin(q), 0))


def wheel(r, b, p, turns=1):
    """Spin a wheel around its local Y axle by whole turns per loop."""
    r.pose(b, (0, 360*p*turns, 0))


def bob(r, b, p, height=.05, drift=.025):
    """Float about a rest position with a slow bank and lateral drift."""
    r.pose(b, (4*sin(p), 4*cos(p), 0), (0, drift*cos(p), height*sin(p)))


def topple(r, b, angle, front, back, x=0, height=0):
    """Tip a bone that rests at height above the ground over the front or back edge of its foot, which stays on the ground."""
    a = radians(angle)
    e = front if angle > 0 else -back
    r.pose(b, (0, angle, 0), (x+e-e*mcos(a)+height*msin(a), 0, e*msin(a)-height+height*mcos(a)))


def cord(r, name, parent, loc, radius, color, **k):
    """A rope of length one, to be stretched to where it leads with lead() in every pose."""
    b = r.bone(name, parent, loc)
    r.cone(b, (0, 0, 0), (1, 0, 0), radius, radius, color, seg=8, **k)
    return b


def lead(r, b, bone, point, to=None, by=0):
    """Stretch a cord from its own place to a point of another bone, or by a share of the way to a point of its parent.
    Call it after everything else has been posed."""
    r.pose(b)
    bpy.context.view_layer.update()
    o = r.bones[b]
    inv = o.parent.matrix_world.inverted()
    end = inv @ r.bones[bone].matrix_world @ Vector(point)
    if to:
        end = end.lerp(Vector(to), by)
    d = end-o.location
    n = max(d.length, .001)
    r.pose(b, (0, -degrees(asin(d.z/n)), degrees(atan2(d.y, d.x))), scale=(n, 1, 1))

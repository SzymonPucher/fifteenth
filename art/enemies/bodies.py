"""Motion helpers. Phases are cycles, rotations degrees, sides -1 and +1."""
from math import asin, atan2, degrees, radians, sin as msin, cos as mcos
import bpy
from mathutils import Vector
from enemies import sin, cos
from patina import joint


def waddle(r, body, feet, p, k=0, stride=.1, lift=.065, roll=7):
    """Rock a torso and step two independent ankle bones ordered right then left."""
    for s, foot in zip((-1, 1), feet):
        q = (p + .5*(s>0)) % 1
        x, up = step_arc(q)
        r.pose(foot, (0, 21*up*cos(q, -.13), s*6), (stride*x, 0, lift*up))
    r.pose(body, (roll*cos(p), 10*k+2*sin(2*p), 4*sin(p)), (.055*k, -.033*sin(p), .012-.016*cos(2*p)))


def step_arc(p):
    """Linear stance for 5/8 of a stride. Roll back onto the toe, then carry it forward."""
    if p < .625:
        return 1-3.2*p, 0
    t = (p-.625)/.375
    return 2*t*t*(3-2*t)-1, sin(.5*t)**1.35


def quadruped(r, parent, x, y, height, radius, coat, hoof, prefix='leg'):
    """Four articulated legs. Solve after the torso has moved, keeping the planted hooves level."""
    legs = []
    for end in (-1, 1):
        for s in (-1, 1):
            b = r.bone(f'{prefix}{end}_{s}', parent, (end*x, s*y, 0))
            shin = r.bone('shin_'+b, parent)
            foot = r.bone('pad_'+b, parent)
            r.sweep(b, [(0,0,t*height) for t in (.11,0,-.17,-.41,-.5)],
                    [radius*w for w in (.71,1.34,1.21,.69,.65)],coat)
            r.ball(shin, (0,0,0), radius*.71, coat)
            r.sweep(shin, [(0,0,t*height) for t in (0,-.14,-.38,-.47)],
                    [radius*w for w in (.67,.62,.43,.63)],coat)
            r.ring(shin, (0,0,-.36*height),radius*.48,radius*.14,hoof)
            r.ball(foot, (0,0,0), (radius*.88,radius*.84,radius*.72),hoof)
            for d in (-1,1):
                r.ball(foot,(radius*.75,d*radius*.39,-.16*radius),
                       (radius*.78,radius*.51,radius*.56),hoof)
            legs.append((b,shin,foot,end,s))

    phase = [0,0]

    def trot(p, angle=25):
        phase[:] = p, angle

    def plant(_, attack):
        p, angle = phase
        torso = r.bones[parent].matrix_basis
        inv = torso.inverted_safe()
        for b,shin,foot,end,s in legs:
            dx, up = step_arc((p+.5*(s*end>0)+.07*(end<0))%1)
            stride = min(.185, height*msin(radians(angle))) * (.32 if attack else 1)
            rest = r.base[b][0]
            contact = Vector((rest.x+dx*stride, rest.y, radius*.72+height*.31*up))
            ankle = inv @ contact
            knee = joint(rest,ankle,height*.5,height*.47,-end)
            # The upper bone already has a rest offset.
            r.span(b, (0,0,0), knee-rest, height*.5)
            r.span(shin, knee, ankle, height*.47)
            rotation = inv.to_euler()
            r.pose(foot, tuple(map(degrees,rotation)), ankle)
    r.after_pose.append(plant)
    return trot


def hop(r, base, p, height=.15, reach=0):
    """Squash a ground-level pivot at landing and extend it through takeoff."""
    t = min(1, max(0, (p%1-.175)/.65))
    h = 4*t*(1-t)
    z = 1-.085*max(0,cos(p))+.035*sin(2*p)
    r.pose(base, (0, -9*sin(p), 0), (reach, 0, height*h), (z**-.5, z**-.5, z))


def scuttle(r, parent, pairs, height, span, length, color, radius=.033, prefix='foot'):
    """Make bent radial legs and return a gait accepting an optional front stab."""
    legs = []
    for i in range(pairs):
        u = 1-2*i/max(1, pairs-1)
        for s in (-1, 1):
            b = r.bone(f'{prefix}{i}_{s}', parent, (length*u, .11*s, 0))
            knee = (.13*u, s*span*.63, height*.43)
            r.limb(b, (0, 0, 0), knee, radius*1.25, radius, color)
            lower = r.bone('claw_'+b,b,knee)
            r.ball(lower,(0,0,0),radius*1.4,color)
            r.sweep(lower, [(0,0,0),(.04*u,.21*s*span,-height*.34),(.093*u,.32*s*span,-height),
                            (.11*u,.37*s*span,-height*1.43)],
                    [radius,radius*1.11,radius*.56,.003],color)
            r.cone(lower,(0,0,0),(.013*u,.17*s*span,height*.26),radius*.87,.001,color)
            legs.append((b, lower, i, s))

    def step(p, stab=0):
        """Sweep alternating legs and spear with the leading pair."""
        for b, lower, i, s in legs:
            dx, lift = step_arc((p+.5*(s>0)+i*.42)%1)
            k = stab if i == 0 else 0
            r.pose(b,(s*14*lift, 32*k-18*abs(k), -s*(17*dx+25*k)))
            r.pose(lower,(-s*19*lift,13*lift-11*k,0))
    return step


def flap(r, wings, p, angle=35, bias=0):
    """Flap a right-left pair extending along the Y axis."""
    for s, b in zip((-1, 1), wings):
        # A quick power stroke, then feather the trailing edge on recovery.
        q = p-.032*cos(p)
        r.pose(b, (s*(bias+angle*sin(q)), -12*cos(q,.04), s*10*cos(q)))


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
    r.pose(b, (3*sin(p), 4*cos(p,-.12), 2*sin(p,.21)), (0, drift*cos(p), height*sin(p,-.09)))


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

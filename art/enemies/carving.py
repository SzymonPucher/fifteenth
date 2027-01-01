"""Anatomy, carved fittings and secondary motion for the regional creatures.

All coordinates are bone-local. Surface details are modelled in the same frame
as the volume they cover, so even rolling bodies can be viewed from all sides.
"""
from functools import lru_cache
from math import cos, sin, tau, radians, pi
from mathutils import Vector

from patina import PatinaRig
from rig import R, lin

SIDES = (-1, 1)
O = (0, 0, 0)
IRON, GOLD, DARK, IVORY = '#353741', '#d2a35a', '#160f18', '#ead8b8'


@lru_cache(None)
def tint(color, factor):
    return '#' + ''.join(f'{min(255, round(int(color[i:i+2],16)*factor)):02x}' for i in (1, 3, 5))


@lru_cache(None)
def dye(color):
    """Smoke the brightest dyes but keep the reds, greens and blues distinct in shadow."""
    rgb = [int(color[i:i+2], 16) for i in (1, 3, 5)]
    hi, lo = max(rgb), min(rgb)
    chroma = (hi-lo)/255
    mean = sum(rgb)/3
    return '#' + ''.join(f'{round((.95-.17*chroma)*(c*.86+mean*.14)):02x}' for c in rgb)


def radii(r):
    return (r, r, r) if isinstance(r, (int, float)) else r


def space(center, rot):
    m, origin = R(*rot).to_3x3(), Vector(center)
    return lambda x, y, z: origin + m @ Vector((x, y, z))


class CarvedRig(PatinaRig):
    def __init__(self):
        super().__init__()
        self.pendants = []
        self.after_pose = []

    def _add(self, bone, bm, mtx, color, **k):
        if not k.get('glow'):
            if color in ('#ffbc38', '#ffc93c', '#ffc244', '#ffb52e', '#ffbb21', '#ffca28', '#d8b25a'):
                color = '#d6a559'
                k.setdefault('metal', .67)
            elif color in ('#a9b8cc', '#bed6df', '#8390a0', '#8ea3b5', '#7e8892', '#abc2d6'):
                k.setdefault('metal', .63)
            elif color in (IRON, GOLD):
                k.setdefault('metal', .82)
            else:
                color = dye(color)
        obj = super()._add(bone, bm, mtx, color, **k)
        mat = obj.data.materials[0]
        if k.get('glow') and not mat.get('marbled'):
            # Vary light through embers, glass and ice rather than clipping a whole face to one value.
            tree = mat.node_tree
            emission = next(n for n in tree.nodes if n.type == 'EMISSION')
            noise = tree.nodes.new('ShaderNodeTexNoise')
            noise.inputs['Scale'].default_value = 10
            noise.inputs['Detail'].default_value = 3
            tex = tree.nodes.new('ShaderNodeTexCoord')
            tree.links.new(tex.outputs['Object'],noise.inputs['Vector'])
            ramp = tree.nodes.new('ShaderNodeValToRGB')
            low,high = ramp.color_ramp.elements
            low.position, high.position = .29,.69
            rgb = lin(color)[:3]
            low.color = (*(c*.18 for c in rgb),1)
            high.color = (*(1.45*c+.023 for c in rgb),1)
            if rgb[0] > .7 and rgb[2] < .15:
                low.color = (.21,.014,.003,1)
                high.color = (1.7,.74,.12,1)
            tree.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
            tree.links.new(ramp.outputs['Color'], emission.inputs['Color'])
            mat['marbled'] = True
        return obj

    def hinge(self, parent, loc, rot, axis, amplitude):
        name = self.bone('fold'+str(len(self.pendants)), parent, loc, rot)
        self.pendants.append((name, axis, amplitude))
        return name

    def animate(self, pose, weight=1, yaw=-8):
        """Keep the original actions, but give heavier impacts a longer gather and a shorter drive."""
        self.portrait_yaw = yaw
        def perform(p, attack):
            t = p*tau
            q = p
            if attack:
                q -= (.018 + .022*weight)*sin(t)
            else:
                q -= .009*weight*sin(2*t)
            pose(q, attack)
            for finish in self.after_pose:
                finish(q, attack)
            for i, (bone, axis, amplitude) in enumerate(self.pendants):
                lag = .69*i
                wave = .65*sin(t-.45-lag) + .35*sin(2*t-.7-lag)
                if attack:
                    wave = .35*wave + .9*sin(t-.9)*sin(.5*t)**2
                angles = [0, 0, 0]
                angles[axis] = wave*amplitude
                self.pose(bone, angles)
        return perform

    def pose(self, name, rot=O, loc=O, scale=1):
        # Let the feet carry the weight. Keep the centre of mass quiet and
        # soften the old squash and stretch on the torso, preserving large turns.
        if name == 'body':
            x, y, z = rot
            rot = (x*(1-.32/(1+(x/20)**2)), y, z)
            if isinstance(scale, tuple) and min(scale) > .58 and max(scale) < 1.42:
                scale = tuple(1+(v-1)*.52 for v in scale)
        super().pose(name, rot, loc, scale)

    def limb(self, bone, a, b, r1, r2, color, **k):
        """Continuous rounded shoulders and knuckles with a narrow tendon between them."""
        a, b = Vector(a), Vector(b)
        if (b-a).length < .001:
            return self.ball(bone, a, max(r1, r2), color, **k)
        d = (b-a).normalized()
        pts = [a-d*r1*.81, a-d*r1*.52, a, a.lerp(b, .33), a.lerp(b, .73), b, b+d*r2*.51, b+d*r2*.84]
        self.sweep(bone, pts, [r1*.38, r1*.83, r1*1.07, .79*r1+.26*r2, .28*r1+.57*r2,
                               r2*1.01, r2*.87, r2*.33], color, n=k.pop('seg', 12), **k)

    def path(self, bone, pts, r1, r2, color, **k):
        """Fit a single tapered curve instead of a string of overlapping spheres."""
        nodes = [Vector(p) for p in pts]
        points, widths = [], []
        for i, (a, b) in enumerate(zip(nodes, nodes[1:])):
            if (a-b).length < .00001:
                continue
            c, d = nodes[max(i-1, 0)], nodes[min(i+2, len(nodes)-1)]
            for j in range(4):
                t = j/4
                points.append(a+(b-a)*t + .34*t*(1-t)*((a-c-b+a)*(1-t) - (d-b-b+a)*t))
                widths.append(r1+(r2-r1)*(i+t)/(len(nodes)-1))
        if not points:
            return
        points.append(nodes[-1])
        widths.append(max(.001, r2))
        self.sweep(bone, points, widths, color, n=k.pop('seg', 10), **k)

    def _mantle(self, bone, loc, r, color, rot, kind, **k):
        """A shaped ribcage with overlapping rows, following the slope of its flanks."""
        a, b, c = radii(r)
        p = space(loc, rot)
        mane, down = kind == 'mane', kind in ('plume', 'mane')
        chitin = kind in ('scale', 'shell')
        if chitin:
            k.setdefault('metal', .33)
        self.sweep(bone, [p(x*a, 0, z*c) for x,z in [(-1,.03),(-.86,.02),(-.48,.01),
                   (0,0),(.38,.035),(.66,.017),(.92,0),(1,0)]],
                   [(b*w,c*h) for w,h in [(.09,.1),(.48,.5),(.89,.82),(1,1.04),
                    (.98,.99),(.79,.81),(.46,.45),(.08,.08)]], color, n=20,
                   across=R(*rot).to_3x3() @ Vector((0,1,0)), **k)
        # Keep the face and underbelly free. Guard hairs stream down from the cheekbones.
        count = 3 if chitin else 4
        for row in range(count):
            u = .56-row*(.35 if not mane else .29)
            for j in range(7):
                t = (j-3)*.51 + .095*(-1)**row
                if mane and abs(t)<.36:
                    continue
                def surface(x, angle, lift, drop=0):
                    w = max(.13, 1-x*x)**.5 + lift
                    return p(a*x, b*w*sin(angle), c*(w*cos(angle)-drop))
                width = .30 if chitin else .245
                if kind == 'plume':
                    length, rise = .74, .07
                elif mane:
                    length, rise = .49, .24
                elif kind == 'shell':
                    length, rise = .59, .12
                elif chitin:
                    length, rise = .48, .09
                else:
                    length, rise = .66, .16
                length *= 1+.17*sin(5*j+row*2)
                fall = (.57 if mane else .23) * abs(sin(t))
                end = u-length
                path = [surface(u+.13, t, -.12), surface(u-.04, t, .043),
                        surface(u-length*.59, t, rise, .4*fall),
                        surface(end, t+.055*sin(j), rise*1.55, fall)]
                w = min(b,c)*width
                side = p(0,b*cos(t),-c*sin(t))-Vector(loc)
                col = tint(color, (1.13,.91,1.01,.81,1.04)[(j+row*2)%5])
                self.sweep(bone, path, [w*.23,(w, w*.51),(w*(1 if chitin else .69),w*.39),
                           (w*.54,w*.14) if kind=='shell' else w*.034], col, across=side, n=8, **k)
        if down or kind == 'fur':
            # Trailing locks have their own hinge, well clear of the face.
            tail = self.hinge(bone, p(-.59*a, 0, .34*c), rot, 1, 9 if mane else 14)
            for i in range(-2,3):
                y = i*.26*b
                self.sweep(tail, [(0, y, .06*c), (-.22*a,y,.28*c), (-.4*a,y*1.16,c*(.28-.07*i*i)),
                                  (-a*(.79-.071*i*i),y*1.36,c*(.16-.07*i*i))],
                           [.12*b, (.196*b,.15*c), (.16*b,.078*c), .002], tint(color, .83+.11*(i%3)),
                           across=(0,1,0), n=8, **k)

    def fur(self, b, loc, r, color, rot=O, **k):
        self._mantle(b, loc, r, color, rot, 'fur', **k)

    def mane(self, b, loc, r, color, rot=O, **k):
        self._mantle(b, loc, r, color, rot, 'mane', **k)

    def plume(self, b, loc, r, color, rot=O, **k):
        self._mantle(b, loc, r, color, rot, 'plume', **k)

    def scales(self, b, loc, r, color, rot=O, **k):
        self._mantle(b, loc, r, color, rot, 'scale', **k)

    def shell(self, b, loc, r, color, rot=O, **k):
        self._mantle(b, loc, r, color, rot, 'shell', **k)

    def crag(self, b, loc, r, color, rot=O, **k):
        """Irregular facets with branching seams between cooled plates."""
        a, w, h = radii(r)
        p = space(loc, rot)
        def rock(i, j, relief=1):
            t, u = (i-4)*pi/8, (j+.18*sin(5*i+2*j))*tau/16
            q = (1+.075*sin(i*7+3*j)+.067*cos(4*j+i))*relief
            return p(q*a*cos(t)*cos(u), q*w*cos(t)*sin(u), q*h*sin(t))
        k.setdefault('smooth', False)
        self.loft(b, [[rock(i,j) for j in range(16)] for i in (.07,1,2,3,4,5,6,7,7.93)], color, **k)
        for j in range(1,16,3):
            self.sweep(b, [rock(i, j+i%2, 1.032) for i in range(3,8)],
                       [.001,.034*h,.053*h,.032*h,.002], tint(color,.46), n=6)

    def paw(self, b, loc, r, color, rot=O, **k):
        a,w,h = radii(r)
        p = space(loc, rot)
        self.ball(b, p(-.1*a,0,.1*h), (.85*a,.91*w,.92*h), color, rot, **k)
        for i in (-1,0,1):
            x = .72-.18*abs(i)
            self.ball(b, p(x*a,i*w*.55,-.14*h), (.53*a,.42*w,.71*h), tint(color,.9), rot, **k)
            self.sweep(b, [p((x+.25)*a,i*w*.57,0), p((x+.52)*a,i*w*.61,-.19*h),
                           p((x+.68)*a,i*w*.64,-.71*h)], [.23*w,.14*w,.001], IVORY, n=7)

    def muzzle(self, b, loc, r, color, rot=O, **k):
        a,w,h = radii(r)
        p = space(loc, rot)
        self.ball(b, loc, r, color, rot, **k)
        for s in SIDES:
            self.ball(b, p(.68*a,.34*s*w,-.08*h), (.48*a,.56*w,.68*h), color, rot, **k)
            self.ball(b, p(1.05*a,.24*s*w,.26*h), (.17*a,.2*w,.17*h), DARK, rot)
            self.sweep(b, [p(1.02*a,.24*s*w,-.36*h), p(1.04*a,.58*s*w,-.56*h),
                           p(.46*a,.82*s*w,-.53*h)], [.02*h,.089*h,.021*h], DARK)
        self.ball(b, p(.91*a,0,.34*h), (.25*a,.52*w,.32*h), '#3a2729', rot)

    def casing(self, b, loc, r, color, rot=O, **k):
        """Segmented metal hull with a raised spine, brass straps and peened studs."""
        a,w,h = radii(r)
        p = space(loc, rot)
        k.setdefault('metal', .58)
        self.ball(b,loc,r,color,rot,**k)
        for u in (-.44,.36):
            def at(x,t,gap):
                v = (1-x*x)**.5 * gap
                return p(a*x,v*w*sin(t*tau),v*h*cos(t*tau))
            self.loft(b, [[at(x,i/24,gap) for i in range(24)] for x,gap in
                          [(u-.071,.94),(u-.056,1.04),(u+.05,1.04),(u+.066,.94)]], IRON)
            for i in range(10):
                self.ball(b,at(u,i/10,1.053),min(a,w,h)*.081,GOLD)
        self.sweep(b, [p(x*a,0,h*(1-x*x)**.5) for x in (-.91,-.62,-.3,0,.3,.62,.91)],
                   [min(w,h)*i for i in (.009,.06,.062,.07,.062,.06,.009)], GOLD)

    def bind(self, b, loc, size, color, rot=O, bevel=.02, **k):
        """Bevel a coffer or engine block and fit corner straps on the two largest faces."""
        self.box(b,loc,size,color,rot,bevel,**k)
        axes = sorted(range(3), key=lambda i: size[i], reverse=True)
        a,w,h = [size[i]/2 for i in axes]
        p = space(loc, rot)
        def local(*v):
            return [v[axes.index(i)] for i in range(3)]
        band = min(.024,w*.155)
        for s in SIDES:
            x = s*(a-band*1.41)
            self.box(b, p(*local(x,0,0)), local(1.81*band,2*w+band*.37,2*h+band*.56),
                     IRON, rot, bevel=.32*band)
            for d in SIDES:
                y = d*(w-band*1.22)
                for side in SIDES:
                    self.ball(b,p(*local(x,y,side*(h+band*.33))), .63*band, GOLD)
                self.box(b,p(*local(0,d*(w-.61*band),h)), local(2*(a-1.6*band),.5*band,.7*band),
                         GOLD,rot,bevel=.13*band)

    def boards(self, b, loc, size, color, rot=O, bevel=.02, **k):
        """Split wood or masonry with recessed joints held together by the backing."""
        p = space(loc, rot)
        axis = max(range(3),key=lambda j:size[j])
        for i in range(5):
            v, off = list(size), [0]*3
            v[axis] *= .199
            off[axis] = size[axis]*(i-2)/5
            self.box(b, p(*off), v, tint(color, (.78,1.05,.86,1,.91)[i]),rot,
                     bevel=min(bevel,.12*min(v)),**k)

    def fluted(self, b, profile, color, loc=O, rot=O, n=24, **k):
        """Hammered flutes and an ornamental bead below the shoulder."""
        p = space(loc, rot)
        self.loft(b, [[p(r*(1+.044*cos(i*pi/2))*cos(tau*i/48),
                         r*(1+.044*cos(i*pi/2))*sin(tau*i/48),z) for i in range(48)]
                      for r,z in profile],color,**k)
        width,z = max(profile)
        self.ring(b,p(0,0,z),width,width*.047,GOLD,rot)
        for i in range(12):
            self.ball(b,p(width*cos(tau*i/12),width*sin(tau*i/12),z),width*.067,IRON)

    def pleats(self, b, profile, color, loc=O, rot=O, n=24, **k):
        p = space(loc, rot)
        length = max(z for _,z in profile)-min(z for _,z in profile)
        def at(r,z,t,u):
            w = r*(1+(.12-.075*u)*sin(11*t+.8*u)+.033*cos(16*t))
            hem = (1-u)**3 * length*(.071*sin(8*t)+.038*sin(19*t))
            return p(w*cos(t),w*sin(t),z+hem)
        rows = [(r,z,i/(len(profile)-1)) for i,(r,z) in enumerate(profile)]
        self.loft(b,[[at(r,z,tau*j/72,u) for j in range(72)] for r,z,u in rows],color,**k)
        r,z = profile[0]
        self.sweep(b,[at(r*1.004,z,tau*j/72,0) for j in range(73)],[r*.034]*73,GOLD,n=7)

    def robe(self,b,a,end,r1,r2,color,seg=16,**k):
        d = Vector(end)-Vector(a)
        rot = [v*180/pi for v in d.to_track_quat('Z','Y').to_euler()]
        self.pleats(b, [(r1,0),(.68*r1+.32*r2,d.length*.26),(.27*r1+.73*r2,d.length*.74),
                        (r2,d.length)],color,a,rot,**k)

    def capped(self, b, a, end, r1, r2, color, seg=16, **k):
        a,end = Vector(a),Vector(end)
        v = end-a
        self.cone(b,a,end,r1,r2,color,seg=seg,**k)
        if v.length < .002:
            return
        for t in (.09,.86):
            w = max(.001, r1*(1-t)+r2*t)
            self.cone(b,a+t*v,a+(t+.084)*v,1.073*w,1.069*w,IRON)
            self.cone(b,a+(t+.017)*v,a+(t+.044)*v,1.089*w,1.089*w,GOLD)

    def horn(self, b, a, end, r1, r2, color, seg=16, **k):
        a,end = Vector(a),Vector(end)
        d = end-a
        bend = Vector((0,0,1)) if abs(d.z)<.7*d.length else Vector((-1,0,0))
        def point(u):
            return a+u*d+bend*(.16*d.length*sin(pi*u))
        def width(u):
            return r1*(1-u)**1.35+r2*u+.0006
        self.sweep(b,[point(i/12) for i in range(13)],[width(i/12) for i in range(13)],color,**k)
        for i in range(4):
            ts = [.103+.148*i+t for t in (-.05,0,.032)]
            self.sweep(b,[point(t) for t in ts],[width(t)*s for t,s in zip(ts,(.94,1.13,1))],
                       tint(color,.7),**k)

    def fin(self,b,outline_pts,thick,color,loc=O,rot=O,**k):
        """Cambered membrane over branching spars, thin at the trailing edge."""
        p = space(loc,rot)
        x0,y0 = min(outline_pts,key=lambda xy:xy[0]**2+xy[1]**2)
        cx,cy = [sum(v)/len(v) for v in zip(*outline_pts)]
        rings = []
        for f,h in ((.1,-.12),(.7,-.34),(1,-.23),(1,.22),(.63,.91),(.11,1.18)):
            rings.append([p(cx+(x-cx)*f,cy+(y-cy)*f,thick*h) for x,y in outline_pts])
        k.setdefault('smooth', False)
        self.loft(b,rings,color,**k)
        for x,y in outline_pts:
            if (x-x0)**2+(y-y0)**2 < .012:
                continue
            self.sweep(b,[p(x0,y0,0),p(.56*x0+.44*x,.56*y0+.44*y,thick),p(x,y,.19*thick)],
                       [.42*thick,.34*thick,.002], tint(color,.59),n=7)

    def shroud(self,b,outline_pts,thick,color,loc=O,rot=O,**k):
        """Stiff carved border and inset around an inlaid plate."""
        p = space(loc,rot)
        self.plate(b,outline_pts,thick,color,loc,rot,**k)
        width = min(.012, thick*.32)
        for s in SIDES:
            line = [p(x,y,s*thick*.48) for x,y in outline_pts]
            self.path(b,line+line[:1],width,width,GOLD)

    def tendril(self, b, pts, r1, r2, color, **k):
        self.path(b,pts,r1,r2,color,**k)
        for a,end in zip(pts,pts[1:]):
            a,end=Vector(a),Vector(end)
            length = (end-a).length
            d = (end-a).normalized()
            axis = d.orthogonal().normalized()
            for s in SIDES:
                base = a.lerp(end,.5+.18*s)
                tip = base + (d+axis*s)*min(.09,length*.51)
                self.sweep(b,[base,base.lerp(tip,.48)-.018*d,tip],
                           [r1*.77,r1*.51,.001],tint(color,1.3),n=7)

    def skull(self, b, loc, size, color, light):
        """Brow, temples, zygomatic arches and a separately hinged jaw."""
        h = self.bone('cranium'+str(len(self.bones)), b, loc)
        s = size
        def v(x,y,z):
            return (s*x,s*y,s*z)
        self.sweep(h, [v(0,0,z) for z in (-.69,-.38,-.16,.22,.62,.86,.97)],
                   [(s*x,s*y) for x,y in ((.42,.51),(.77,.78),(.88,.9),(.98,.94),
                    (.88,.85),(.6,.58),(.25,.23))], color, n=20, across=(1,0,0))
        self.sweep(h, [v(.5,0,-.73),v(.57,0,-.56),v(.6,0,-.32),v(.55,0,.2)],
                   [(.43*s,.33*s),(.57*s,.41*s),(.47*s,.38*s),(.52*s,.36*s)],
                   color, across=(0,1,0))
        j = self.bone('mandible'+str(len(self.bones)), h, v(.05,0,-.56))
        for d in SIDES:
            self.ball(h,v(.793,d*.42,.067),v(.23,.341,.32),DARK,(0,0,d*16))
            if light:
                self.ball(h,v(.986,d*.49,.061),v(.052,.109,.13),light,glow=1.6)
            self.sweep(h,[v(.91,.077*d,.21),v(.941,.27*d,.351),v(.804,.59*d,.418),
                          v(.57,.806*d,.268)], [s*k for k in (.1,.14,.12,.038)],color)
            self.sweep(h,[v(.747,.4*d,-.418),v(.737,.637*d,-.298),v(.57,.786*d,-.185),
                          v(.16,.85*d,-.118)], [s*k for k in (.12,.167,.119,.07)],color)
            self.ball(h,v(.962,.067*d,-.314),v(.072,.081,.171),DARK,(d*18,0,0))
            self.sweep(j,[v(.02,.71*d,.398),v(.156,.684*d,-.194),v(.427,.572*d,-.441),
                          v(.733,.296*d,-.515),v(.716,0,-.49)],
                       [s*k for k in (.124,.135,.116,.183,.18)],color)
        for i in range(-3,4):
            x = .87-.027*i*i
            self.tooth(h,v(x,.146*i,-.718),v(.081,.078,.115+.041*(abs(i)==2)),IVORY)
            self.ball(j,v(x-.07,.136*i,-.285),v(.086,.08,.113),color)
        return j

    def ear(self,b,loc,r,color,rot=O,**k):
        a,w,h = radii(r)
        p = space(loc,rot)
        self.sweep(b,[p(0,0,-h),p(.14*a,0,-.45*h),p(.1*a,0,.18*h),p(-.34*a,0,.75*h),
                      p(-.83*a,0,1.31*h)],[.51*w,(w,a),(.96*w,.68*a),(.61*w,.35*a),.001],color,
                   across=R(*rot).to_3x3()@Vector((0,1,0)),**k)
        self.sweep(b,[p(a,0,-.47*h),p(.72*a,0,.15*h),p(-.05*a,0,.76*h)],
                   [w*.12,w*.37,.001],tint(color,.46))

    def seal(self,b,loc,r,color,rot=O,**k):
        """Old ceremonial badge, fluted setting and cabochon, normal along +X."""
        a,w,h = radii(r)
        p = space(loc,rot)
        self.ball(b,loc,(a*.81,w,h),IRON,rot)
        self.ball(b,p(.44*a,0,0),(.68*a,.76*w,.76*h),color,rot,**k)
        self.sweep(b,[p(.52*a,w*.88*cos(i*tau/24),h*.88*sin(i*tau/24)) for i in range(25)],
                   [min(w,h)*.086]*25,GOLD,n=7)
        for j in range(8):
            t = j*tau/8
            self.sweep(b,[p(0,w*.81*cos(t),h*.81*sin(t)),p(.7*a,.91*w*cos(t),.91*h*sin(t)),
                          p(1.09*a,.63*w*cos(t),.63*h*sin(t))],
                       [w*.09,w*.081,.001],GOLD,n=6)

    def rag(self,b,loc,r,color,rot=O,**k):
        """Gather a cowl at the neck and fan its scalloped folds out behind the head."""
        a,w,h = radii(r)
        p = space(loc,rot)
        self.ball(b,loc,r,color,rot,**k)
        for i in range(15):
            t=(i+1)*tau/16
            u,v=cos(t),sin(t)
            path=[p(.39*a*u,.39*w*v,.8*h),p(.91*a*u,.91*w*v,.46*h),
                  p(a*u,w*v,-.23*h),p(a*u-.11*a,w*v*1.14,-h*(1.07+.32*cos(i*3)))]
            self.sweep(b,path,[.05*w,.23*w,.19*w,.01*w],tint(color,.76+.13*(i%3)),n=9,**k)

    def tooth(self, b, loc, r, color, rot=O, **k):
        """One short, rooted fang curving in towards the jaw."""
        a,w,h = radii(r)
        p = space(loc,rot)
        self.sweep(b,[p(0,0,h),p(a*.14,0,.49*h),p(a*.08,0,-.31*h),p(-.36*a,0,-h)],
                   [w*.67,w,w*.59,.001],color,**k)


def eyes(r, b, x, y, z, size=.05, color='#fff4d7', pupil=DARK, glow=0):
    """Deep orbits with overhanging ridges and a sliver of reflected light."""
    lit = color not in ('#fff4d7', '#fff9ee', '#fffaf0', '#edfaff', '#f1faff', '#16141a', '#fff2cd')
    iris = color if lit else '#f7ac47'
    for s in SIDES:
        eye = r.bone('orbit'+str(len(r.bones)),b,(x,y*s,z),(s*16,0,24*s))
        def v(dx,dy,dz):
            return (size*dx,size*dy*s,size*dz)
        r.ball(eye,O,(size*.65,size*1.08,size*.75),DARK)
        r.ball(eye,v(.48,0,-.045),(size*.28,size*.65,size*.36),iris,glow=max(1.05,glow))
        if pupil:
            r.ball(eye,v(.739,-.041,-.052),(.056*size,.145*size,.31*size),pupil)
        r.ball(eye,v(.731,.22,.031),size*.077,'#ffe9d0',glow=1.7)
        r.sweep(eye,[v(.22,-1.16,.5),v(.51,-.47,.54),v(.52,.3,.64),v(.08,1.18,.67),v(-.68,1.66,.47)],
                [size*w for w in (.043,.26,.34,.28,.013)],'#432d29',n=9)
        r.sweep(eye,[v(.25,-.85,-.16),v(.47,-.37,-.51),v(.39,.39,-.56),v(-.1,1.21,-.19)],
                [size*w for w in (.018,.108,.13,.021)],'#986a4c',n=8)


def mouth(r, b, loc, width, height, color=DARK, glow=0):
    x,y,z = loc
    r.ball(b,loc,(.037,width,height),color,glow=glow)
    if glow or height < .026:
        return
    for s in SIDES:
        for j in range(-2,3):
            u = .32*j
            tip = .55 if abs(j)==2 else .27
            r.sweep(b,[(x+.022,y+u*width,z+s*height*(.84-.38*u*u)),
                       (x+.032,y+u*width,z+s*height*.61),
                       (x+.029,y+u*.88*width,z+s*height*(.64-tip))],
                    [width*.093,width*.091,.001], IVORY,n=7)

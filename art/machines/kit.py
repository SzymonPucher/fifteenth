"""Modelling kit for the machines. Bones and posing come from the enemies' kit (../enemies/rig.py).

One unit is one map tile and machines face +X with Z up. Parts hung on the 'base' bone stand still; parts on 'top'
turn toward the target (or, on the road, both follow the road's heading). pose(t) poses the top t seconds after a shot,
or at rest when t is None. Parts are painted by name (see paint.py) or, for light and liquids, by a plain colour."""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'enemies'))
from rig import R, Rig  # noqa: E402
from paint import INK, flat, paint  # noqa: E402,F401

sin = lambda p, o=0.0: math.sin((p + o) * math.tau)
cos = lambda p, o=0.0: math.cos((p + o) * math.tau)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
SHARP = math.radians(33)  # edges sharper than this are bevelled and shaded hard
NO_INK = (1.0, 0.0, 0.0)  # the `pid` of parts that get no ink lines, such as light


def fall(t, T):
    """1 at the shot, easing to 0 after T seconds; 0 at rest."""
    return 0.0 if t is None or t >= T else (1 - t / T) ** 2


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def keys(t, *pts):
    """Smooth curve through (time, value) points; holds the ends."""
    if t is None or t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease((t - t0) / (t1 - t0))
    return pts[-1][1]


def frame(axis, up=None, spin=0.0):
    """Rotation that takes Z to `axis`, and Y toward `up` when given."""
    z = Vector(axis).normalized()
    if up is None:
        up = (0, 0, 1) if abs(z.z) < 0.9 else (0, 1, 0)
    x = Vector(up).cross(z).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    return m @ Matrix.Rotation(math.radians(spin), 4, 'Z') if spin else m


def lerp(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def clip(poly, nx, ny, c):
    """The part of a polygon where nx*x + ny*y <= c."""
    out = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        d0, d1 = nx * x0 + ny * y0 - c, nx * x1 + ny * y1 - c
        if d0 <= 0:
            out.append((x0, y0))
        if d0 * d1 < 0:
            t = d0 / (d0 - d1)
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return out


def octagon(w, d, cut):
    """Footprint rectangle with its corners cut off, counter-clockwise."""
    x, y = w / 2, d / 2
    return [(x, -y + cut), (x, y - cut), (x - cut, y), (-x + cut, y), (-x, y - cut), (-x, -y + cut), (-x + cut, -y), (x - cut, -y)]


def shrink(poly, r):
    """Move every side of a convex counter-clockwise polygon inwards by r."""
    out = poly
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        out = clip(out, nx, ny, nx * x0 + ny * y0 - r)
    return out


class Model(Rig):
    def __init__(self, w=1.0, h=1.0, *, dirs=32, fire=(), end=0.0, idle=1, idle_time=0.0, loop=False, headings=1, seed=1):
        super().__init__(0)
        self.w, self.h = w, h
        self.dirs, self.fire, self.end, self.idle, self.idle_time, self.loop = dirs, tuple(fire), end, idle, idle_time, loop
        self.headings = headings
        self.turns = None   # how far each road heading's picture is turned, when it isn't simply a quarter each
        self.rnd = random.Random(seed)
        self.heap = {}      # bone: its parts as arrays, joined by merge()
        self.muzzles = []
        self.flash = ('', 0.0)
        self.kick = (0.0, 0.0, 0.0)  # how a shot jolts all that turns: back and down in tiles, and for how many seconds
        self.pad = None     # outline of what touches the ground, for the painted shadow
        self.facing = 0.0   # turn of the still portrait
        self.portrait = ('idle', 0.0)  # and the frame it shows
        self.pose_fn = lambda t: None
        self.idle_fn = lambda p: None
        self.laid_fn = None  # shows, of all that turns, only what the machine leaves on the road
        self.bone('base')
        self.bone('top')

    # --- parts ---------------------------------------------------------------

    def _add(self, bone, bm, mtx, look, edge=0.011, grain=None, pid=None, glow=0.0, alpha=1.0, rough=0.6, metal=0.0):
        """Bevel a shape's sharp edges, place it, and keep it for merge(). `grain` is the local axis (0, 1, 2) that the
        paint's grain follows: by default the longest."""
        at, rot, size = mtx.decompose()
        bmesh.ops.transform(bm, matrix=Matrix.Diagonal((*size, 1)), verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if edge:
            hard = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > SHARP]
            if hard:
                bmesh.ops.bevel(bm, geom=hard, offset=edge, offset_type='OFFSET', segments=1, profile=0.5, affect='EDGES', clamp_overlap=True, material=1)
        bm.verts.index_update()
        co = np.array([v.co for v in bm.verts], dtype=np.float32).reshape(-1, 3)
        loops = np.array([v.index for f in bm.faces for v in f.verts], dtype=np.int32)
        count = np.array([len(f.verts) for f in bm.faces], dtype=np.int32)
        worn = np.array([f.material_index for f in bm.faces], dtype=np.int32)
        bm.free()
        ext = np.ptp(co, axis=0)
        g = int(np.argmax(ext)) if grain is None else grain
        loc = co[:, [g, (g + 1) % 3, (g + 2) % 3]] + np.array([self.rnd.uniform(-40, 40) for _ in range(3)], dtype=np.float32)
        m = np.array((Matrix.Translation(at) @ rot.to_matrix().to_4x4()), dtype=np.float32)
        if pid is None:
            pid = NO_INK if glow and look[0] == '#' else [self.rnd.uniform(0.04, 0.94) for _ in range(3)]
        mats = (flat(look, glow, alpha, rough, metal),) * 2 if look[0] == '#' else (paint(look), paint(look, True))
        self.heap.setdefault(bone, []).append((co @ m[:3, :3].T + m[:3, 3], loops, count, worn, loc, pid, mats))
        return pid

    def merge(self):
        """Join the parts of each bone into one mesh."""
        for bone, parts in self.heap.items():
            slots, idx = [], []
            for *_, count, worn, _, _, mats in parts:
                for mt in mats:
                    if mt not in slots:
                        slots.append(mt)
                idx.append(np.array([slots.index(mt) for mt in mats], dtype=np.int32)[np.minimum(worn, 1)])
            nv = np.cumsum([0] + [len(p[0]) for p in parts])
            me = bpy.data.meshes.new(bone)
            count = np.concatenate([p[2] for p in parts])
            me.vertices.add(int(nv[-1]))
            me.loops.add(int(count.sum()))
            me.polygons.add(len(count))
            me.vertices.foreach_set('co', np.concatenate([p[0] for p in parts]).ravel())
            me.loops.foreach_set('vertex_index', np.concatenate([p[1] + o for p, o in zip(parts, nv)]))
            me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(count)[:-1]]).astype(np.int32))
            for mt in slots:
                me.materials.append(mt)
            me.polygons.foreach_set('material_index', np.concatenate(idx))
            me.polygons.foreach_set('use_smooth', np.ones(len(count), dtype=bool))
            me.update(calc_edges=True)
            me.attributes.new('loc', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.concatenate([p[4] for p in parts]).ravel())
            pid = np.concatenate([np.tile(np.array(p[5], dtype=np.float32), (len(p[0]), 1)) for p in parts])
            me.attributes.new('pid', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', pid.ravel())
            me.set_sharp_from_angle(angle=SHARP)
            o = bpy.data.objects.new(bone, me)
            bpy.context.scene.collection.objects.link(o)
            o.parent = self.bones[bone]
        self.heap = {}

    # --- plain shapes ----------------------------------------------------------

    def box(self, bone, loc, size, look, rot=(0, 0, 0), **k):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        return self._add(bone, bm, Matrix.Translation(loc) @ R(*rot) @ Matrix.Diagonal((*size, 1)), look, **k)

    def beam(self, bone, a, b, w, h, look='wood', up=Z, **k):
        """Squared timber from a to b, w across and h along `up`."""
        a, b = Vector(a), Vector(b)
        d = b - a
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        k.setdefault('grain', 2)
        return self._add(bone, bm, Matrix.Translation((a + b) / 2) @ frame(d, up) @ Matrix.Diagonal((w, h, d.length, 1)), look, **k)

    def rod(self, bone, a, b, r1, r2=None, look='iron', seg=14, **k):
        """Round bar or cone from a to b."""
        a, b = Vector(a), Vector(b)
        d = b - a
        r2 = r1 if r2 is None else r2
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=max(r2, 0.0008), depth=d.length)
        k.setdefault('grain', 2)
        k.setdefault('edge', min(0.011, r1 * 0.3, max(r2, 0.004) * 0.3))
        return self._add(bone, bm, Matrix.Translation((a + b) / 2) @ frame(d), look, **k)

    def ball(self, bone, loc, r, look, rot=(0, 0, 0), seg=(18, 11), **k):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=1)
        s = (r, r, r) if isinstance(r, (int, float)) else r
        k.setdefault('edge', 0)
        return self._add(bone, bm, Matrix.Translation(loc) @ R(*rot) @ Matrix.Diagonal((*s, 1)), look, **k)

    def turn(self, bone, prof, look, loc=(0, 0, 0), axis=Z, n=28, closed=False, spin=0.0, **k):
        """Turned shape about `axis` from (radius, height) pairs; `closed` joins the last pair to the first (a hoop)."""
        bm = bmesh.new()
        rows = [[bm.verts.new((r * cos(i / n), r * sin(i / n), z)) for i in range(n)] if r > 1e-4 else [bm.verts.new((0, 0, z))] * n for r, z in prof]
        for a, b in list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if closed else []):
            for i in range(n):
                j = (i + 1) % n
                q = []
                for v in (a[i], a[j], b[j], b[i]):
                    if v not in q:
                        q.append(v)
                if len(q) > 2:
                    bm.faces.new(q)
        if not closed:
            for row in (rows[0], rows[-1]):
                if row[0] is not row[1]:
                    bm.faces.new(row)
        k.setdefault('grain', 2)
        return self._add(bone, bm, Matrix.Translation(loc) @ frame(axis, spin=spin), look, **k)

    def shell(self, bone, prof, a0, a1, look, loc=(0, 0, 0), n=10, t=0.012, **k):
        """Part of a turned shape between two angles (in turns), t thick: a plate that follows a round body."""
        bm = bmesh.new()
        grid = []
        for d in (0, t):
            grid.append([[bm.verts.new(((r + d) * cos(a0 + (a1 - a0) * i / n), (r + d) * sin(a0 + (a1 - a0) * i / n), z)) for i in range(n + 1)] for r, z in prof])
        lo, hi = grid
        m = len(prof)
        for j in range(m - 1):
            for i in range(n):
                bm.faces.new((hi[j][i], hi[j][i + 1], hi[j + 1][i + 1], hi[j + 1][i]))
                bm.faces.new((lo[j][i], lo[j + 1][i], lo[j + 1][i + 1], lo[j][i + 1]))
            for i in (0, n):
                bm.faces.new((lo[j][i], lo[j + 1][i], hi[j + 1][i], hi[j][i]))
        for i in range(n):
            for j in (0, m - 1):
                bm.faces.new((lo[j][i], lo[j][i + 1], hi[j][i + 1], hi[j][i]))
        k.setdefault('edge', 0.005)
        return self._add(bone, bm, Matrix.Translation(loc), look, **k)

    def spear(self, bone, p, d, w=0.05, L=0.16, look='steel'):
        """Four-sided iron point on the end of a timber."""
        self.turn(bone, [(w * 0.7, -0.02), (w * 0.86, 0.0), (w * 0.8, L * 0.2), (0, L)], look, p, d, 4, spin=45, edge=0.007)

    def hoop(self, bone, loc, axis, r, w, t, look, n=28, **k):
        """Flat band of width w and thickness t lying round a cylinder of radius r."""
        return self.turn(bone, [(r, -w / 2), (r + t, -w / 2), (r + t, w / 2), (r, w / 2)], look, loc, axis, n, True, **k)

    def ring(self, bone, loc, r, t, look, axis=Z, n=28, m=8, **k):
        """Round wire of radius t bent into a circle of radius r."""
        k.setdefault('edge', 0)
        return self.turn(bone, [(r + t * cos(i / m), t * sin(i / m)) for i in range(m)], look, loc, axis, n, True, **k)

    def plate(self, bone, pts, thick, look, loc=(0, 0, 0), rot=(0, 0, 0), **k):
        """Flat shape given in the local XY plane, thick along Z."""
        bm = bmesh.new()
        lo = [bm.verts.new((x, y, -thick / 2)) for x, y in pts]
        hi = [bm.verts.new((x, y, thick / 2)) for x, y in pts]
        bm.faces.new(hi)
        bm.faces.new(lo[::-1])
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        return self._add(bone, bm, Matrix.Translation(loc) @ R(*rot), look, **k)

    def side(self, bone, pts, y, thick, look, **k):
        """Upright plate drawn in the XZ plane, centred on y."""
        return self.plate(bone, pts, thick, look, (0, y, 0), (90, 0, 0), **k)

    def fin(self, bone, pts, a, thick, look, loc=(0, 0, 0), **k):
        """Upright plate given as (distance from the middle, height), pointing outwards at `a` turns."""
        return self.plate(bone, pts, thick, look, loc, (90, 0, a * 360), **k)

    def rim(self, bone, outer, inner, thick, look, loc=(0, 0, 0), rot=(0, 0, 0), **k):
        """Flat frame between two outlines with as many corners, in the local XY plane, thick along Z."""
        bm = bmesh.new()
        n = len(outer)
        (o0, i0), (o1, i1) = [([bm.verts.new((x, y, z)) for x, y in outer], [bm.verts.new((x, y, z)) for x, y in inner]) for z in (-thick / 2, thick / 2)]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((o1[i], o1[j], i1[j], i1[i]))
            bm.faces.new((o0[i], i0[i], i0[j], o0[j]))
            bm.faces.new((o0[i], o0[j], o1[j], o1[i]))
            bm.faces.new((i0[i], i1[i], i1[j], i0[j]))
        return self._add(bone, bm, Matrix.Translation(loc) @ R(*rot), look, **k)

    def panel(self, bone, pts, thick, look, studs=0.0, inset=0.032, r=0.012, stud='iron', **k):
        """Flat sheet given by the corners of its outer face, counter-clockwise seen from outside, with a row of rivets
        along its edges about every `studs`."""
        pts = [Vector(p) for p in pts]
        n = Vector((0, 0, 0))
        for p, q in zip(pts, pts[1:] + pts[:1]):
            n += p.cross(q)
        n.normalize()
        bm = bmesh.new()
        hi = [bm.verts.new(p) for p in pts]
        lo = [bm.verts.new(p - n * thick) for p in pts]
        bm.faces.new(hi)
        bm.faces.new(lo[::-1])
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        self._add(bone, bm, Matrix.Identity(4), look, **k)
        if studs:
            for p, q in zip(pts, pts[1:] + pts[:1]):
                d = q - p
                m = max(1, round((d.length - inset * 2) / studs))
                for i in range(m):
                    at = p + d.normalized() * (inset + (d.length - inset * 2) * i / m) + n.cross(d).normalized() * inset
                    self.rivets(bone, [at], r, stud, n)

    def tube(self, bone, pts, r, look, bend=0.07, seg=11, **k):
        """Pipe through points, its corners rounded with radius `bend`."""
        pts = [Vector(p) for p in pts]
        path = [pts[0]]
        for a, b, c in zip(pts, pts[1:], pts[2:]):
            u, v = (a - b), (c - b)
            q = min(bend, u.length * 0.49, v.length * 0.49)
            p0, p1 = b + u.normalized() * q, b + v.normalized() * q
            for i in range(6):
                t = i / 5
                path.append(p0 * (1 - t) ** 2 + b * (2 * t * (1 - t)) + p1 * t * t)
        path.append(pts[-1])
        return self._sweep(bone, path, r, look, seg, **k)

    def _sweep(self, bone, path, r, look, seg=8, closed=False, **k):
        bm = bmesh.new()
        n = len(path)
        up = Vector((0.31, 0.2, 0.93))
        rows = []
        for i, p in enumerate(path):
            a = path[i - 1] if i or closed else p
            b = path[(i + 1) % n] if i < n - 1 or closed else p
            z = (b - a).normalized()
            x = up.cross(z).normalized()
            up = z.cross(x)
            rr = r(i / max(1, n - 1)) if callable(r) else r
            rows.append([bm.verts.new(p + x * rr * cos(j / seg) + up * rr * sin(j / seg)) for j in range(seg)])
        for a, b in zip(rows, rows[1:] + rows[:1] if closed else rows[1:]):
            for j in range(seg):
                q = (j + 1) % seg
                bm.faces.new((a[j], a[q], b[q], b[j]))
        if not closed:
            bm.faces.new(rows[0])
            bm.faces.new(rows[-1])
        k.setdefault('edge', 0)
        return self._add(bone, bm, Matrix.Identity(4), look, **k)

    # --- made of several ---------------------------------------------------------

    def gear(self, bone, loc, r, look='brass', axis=Y, teeth=14, thick=0.035, spokes=5, spin=0.0, hub='dark', **k):
        """Cog with spokes: r to the tips of its teeth."""
        root, inner = r * 0.84, r * 0.62
        bm = bmesh.new()
        n = teeth * 4
        ends = []
        for z in (-thick / 2, thick / 2):
            out = [(r if i % 4 in (1, 2) else root) for i in range(n)]
            twist = [0.12, -0.18, 0.18, -0.12]
            a = [(i + twist[i % 4]) / n for i in range(n)]
            ends.append(([bm.verts.new((q * cos(t), q * sin(t), z)) for q, t in zip(out, a)], [bm.verts.new((inner * cos(t), inner * sin(t), z)) for t in a]))
        (o0, i0), (o1, i1) = ends
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((o1[i], o1[j], i1[j], i1[i]))
            bm.faces.new((o0[i], i0[i], i0[j], o0[j]))
            bm.faces.new((o0[i], o0[j], o1[j], o1[i]))
            bm.faces.new((i0[i], i1[i], i1[j], i0[j]))
        f = Matrix.Translation(loc) @ frame(axis, spin=spin)
        pid = self._add(bone, bm, f, look, edge=min(0.008, r * 0.05), **k)
        for i in range(spokes):
            a = f @ Vector((r * 0.12 * cos(i / spokes), r * 0.12 * sin(i / spokes), 0))
            b = f @ Vector((inner * 1.04 * cos(i / spokes), inner * 1.04 * sin(i / spokes), 0))
            self.beam(bone, a, b, r * 0.13, thick * 0.7, look, up=axis, edge=0.005, pid=pid)
        self.turn(bone, [(r * 0.24, -thick * 0.6), (r * 0.24, thick * 0.6)], look, loc, axis, 14, edge=0.006)
        self.turn(bone, [(r * 0.12, -thick), (r * 0.12, thick), (0, thick * 1.3)], hub, loc, axis, 10, edge=0.005)

    def rivets(self, bone, pts, r=0.014, look='iron', axis=Z):
        """Round heads on a surface facing `axis` (one for all, or one each)."""
        many = not isinstance(axis[0], (int, float))
        for i, p in enumerate(pts):
            self.turn(bone, [(r, 0), (r * 0.92, r * 0.42), (r * 0.55, r * 0.78), (0, r * 0.9)], look, p, axis[i] if many else axis, 9, edge=0)

    def bolt(self, bone, p, r=0.03, look='iron', axis=Z):
        """Washer, hexagon and domed end."""
        self.turn(bone, [(r, 0), (r, r * 0.22)], look, p, axis, 14, edge=0.004)
        q = Vector(p) + Vector(axis).normalized() * r * 0.2
        self.turn(bone, [(r * 0.66, 0), (r * 0.62, r * 0.5), (0, r * 0.66)], look, q, axis, 6, edge=0.004)

    def wheel(self, bone, loc, r, w=0.06, spokes=8, look='wood', tyre='iron', solid=False):
        """Wooden wheel with an iron tyre, its axle along Y; the outside is where y grows away from zero."""
        x, y, z = loc
        s = 1 if y >= 0 else -1
        self.hoop(bone, loc, Y, r * 0.86, w, r * 0.14, tyre)
        if solid:
            self.turn(bone, [(r * 0.87, -w * 0.36), (r * 0.87, w * 0.36)], look, loc, Y, 24, grain=0)
        else:
            self.hoop(bone, loc, Y, r * 0.66, w * 0.8, r * 0.2, look, grain=0)
            for i in range(spokes):
                a = (i + 0.3) / spokes
                self.beam(bone, (x + r * 0.15 * cos(a), y, z + r * 0.15 * sin(a)), (x + r * 0.7 * cos(a), y, z + r * 0.7 * sin(a)), r * 0.14, w * 0.5, 'wood', up=Y, edge=0.006)
        self.turn(bone, [(r * 0.3, -w * 0.5), (r * 0.3, w * 0.45), (r * 0.24, w * 0.62)], 'dark', loc, (0, s, 0), 16, edge=0.007)
        self.turn(bone, [(r * 0.16, 0), (r * 0.16, w * 0.85), (r * 0.1, w * 1.05), (0, w * 1.1)], tyre, loc, (0, s, 0), 12, edge=0.006)

    def barrel(self, bone, prof, look, bore, deep=0.2, y=0.0, z=0.0, n=30, **k):
        """Gun barrel along +X from (x, radius) pairs, hollow at the muzzle."""
        x = prof[-1][0]
        p = [(r, q) for q, r in prof] + [(bore, x), (bore * 0.96, x - deep)]
        self.turn(bone, p, look, (0, y, z), X, n, **k)
        self.turn(bone, [(bore * 0.95, x - deep), (bore * 0.95, x - deep + 0.004)], '#0d0a09', (0, y, z), X, 16, edge=0)

    def band(self, bone, x, r, look='brass', w=0.045, t=0.014, y=0.0, z=0.0, studs=10):
        """Riveted band round a barrel that lies along X."""
        self.hoop(bone, (x, y, z), X, r, w, t, look, 30)
        for i in range(studs):
            a = (i + 0.5) / studs
            self.rivets(bone, [(x, y + (r + t) * cos(a), z + (r + t) * sin(a))], 0.0095, look, (0, cos(a), sin(a)))

    def spring(self, bone, a, b, r, t, turns, look='steel'):
        a, b = Vector(a), Vector(b)
        f = frame(b - a).to_3x3()
        n = int(turns * 10)
        self._sweep(bone, [a + (b - a) * (i / n) + f @ Vector((r * cos(i / 10), r * sin(i / 10), 0)) for i in range(n + 1)], t, look, 6)

    def chain(self, bone, pts, size=0.045, t=0.011, look='iron', skip=0):
        """Links along a line through points."""
        pts = [Vector(p) for p in pts]
        lens = [(b - a).length for a, b in zip(pts, pts[1:])]
        step = size * 1.35
        n = max(1, round(sum(lens) / step))
        for i in range(skip, n):
            s = (i + 0.5) / n * sum(lens)
            for a, b, L in zip(pts, pts[1:], lens):
                if s <= L or b is pts[-1]:
                    break
                s -= L
            d = (b - a).normalized()
            f = frame(d, spin=90 * (i % 2)).to_3x3()
            h, w = size * 0.5, size * 0.42
            loop = [Vector((w * cos(q / 12), 0, h * sin(q / 12) + (h * 0.55 if 0 < q < 6 else -h * 0.55 if q > 6 else 0))) for q in range(12)]
            self._sweep(bone, [a + d * min(s, L) + f @ v for v in loop], t, look, 6, closed=True)

    def rope(self, bone, pts, r=0.013, look='rope', **k):
        """Twisted cord: two strands wound round each other."""
        pts = [Vector(p) for p in pts]
        for a, b in zip(pts, pts[1:]):
            f = frame(b - a).to_3x3()
            n = max(4, int((b - a).length / r * 1.3))
            for o in (0, 0.5):
                self._sweep(bone, [a + (b - a) * (i / n) + f @ Vector((r * 0.55 * cos(i / 6 + o), r * 0.55 * sin(i / 6 + o), 0)) for i in range(n + 1)], r * 0.68, look, 6)

    def coil(self, bone, a, b, r, t, look='rope'):
        """Cord wound tightly round a drum between a and b."""
        a, b = Vector(a), Vector(b)
        n = max(2, round((b - a).length / (t * 1.9)))
        for i in range(n):
            self.ring(bone, a + (b - a) * ((i + 0.5) / n), r, t, look, b - a, 20, 6)

    def belt(self, bone, pts, across, length=0.12, r=0.016, look='brass'):
        """Cartridges side by side along a line, each lying along `across`."""
        pts = [Vector(p) for p in pts]
        lens = [(b - a).length for a, b in zip(pts, pts[1:])]
        n = max(2, round(sum(lens) / (r * 2.15)))
        c = Vector(across).normalized()
        for i in range(n):
            s = (i + 0.5) / n * sum(lens)
            for a, b, L in zip(pts, pts[1:], lens):
                if s <= L or b is pts[-1]:
                    break
                s -= L
            p = a + (b - a) * min(1, s / L)
            self.turn(bone, [(r, -length / 2), (r, length * 0.2), (r * 0.62, length * 0.28), (r * 0.6, length * 0.38), (0, length / 2)], look, p, c, 9, edge=0.003)

    def flange(self, bone, p, r, look='iron', axis=Z, thick=0.02, bolts=6):
        """Disc bolted to a surface."""
        self.turn(bone, [(r, 0), (r, thick)], look, p, axis, 22, edge=0.005)
        f = frame(axis).to_3x3()
        for i in range(bolts):
            q = Vector(p) + f @ Vector((r * 0.76 * cos(i / bolts), r * 0.76 * sin(i / bolts), thick))
            self.rivets(bone, [q], max(0.009, r * 0.13), look, axis)

    def pipe(self, bone, pts, r, look='copper', bend=0.07, ends=True):
        """Tube with collars where it meets other parts."""
        self.tube(bone, pts, r, look, bend)
        if ends:
            for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
                d = (Vector(b) - Vector(a)).normalized()
                self.turn(bone, [(r * 1.55, 0), (r * 1.55, r * 0.7), (r * 1.2, r * 0.9)], look, a, d, 16, edge=0.005)

    def truss(self, bone, a, b, w0, w1, h0, h1, look='brass', n=5, t=0.022):
        """Lattice boom from a to b: four rails with slanted braces on its sides, top and bottom."""
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        side = Vector((0, 0, 1)).cross(d).normalized()
        up = d.cross(side)
        at = lambda k, s, u: a + (b - a) * k + side * s * (w0 + (w1 - w0) * k) / 2 + up * u * (h0 + (h1 - h0) * k) / 2
        for s in (1, -1):
            for u in (1, -1):
                self.beam(bone, at(0, s, u), at(1, s, u), t * 1.5, t * 1.5, look, up, edge=0.006)
            for i in range(n):
                k0, k1 = (i + 0.1) / n, (i + 0.9) / n
                u = 1 if i % 2 else -1
                self.beam(bone, at(k0, s, u), at(k1, s, -u), t * 0.7, t * 1.1, look, side, edge=0.005)
        for i in range(n + 1):
            for u in (1, -1):
                self.beam(bone, at(i / n, 1, u), at(i / n, -1, u), t, t * 0.8, look, up, edge=0.005)

    def masonry(self, bone, x, y, z, look='block', rows=4, size=0.24, gap=0.002, rough=0.005, solid=True):
        """Courses of stone blocks filling the box (x0, x1), (y0, y1), (z0, z1), joints staggered."""
        r = self.rnd
        if solid:
            self.box(bone, ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2), (x[1] - x[0] - 0.03, y[1] - y[0] - 0.03, z[1] - z[0] - 0.02), '#2a2620', edge=0)
        hh = (z[1] - z[0]) / rows

        def cuts(lo, hi, shift):
            n = max(1, round((hi - lo) / size))
            w = (hi - lo) / n
            c = [lo] + [lo + w * (i + 0.5 * shift) + r.uniform(-0.12, 0.12) * w for i in range(1, n + shift)] + [hi]
            if shift:
                c = [lo] + [lo + w * (i + 0.5) + r.uniform(-0.12, 0.12) * w for i in range(n)] + [hi] if n > 1 else [lo, (lo + hi) / 2 + r.uniform(-0.1, 0.1) * w, hi]
            return c
        for k in range(rows):
            xs, ys = cuts(*x, k % 2), cuts(*y, (k + 1) % 2 if x[1] - x[0] > size else k % 2)
            for x0, x1 in zip(xs, xs[1:]):
                for y0, y1 in zip(ys, ys[1:]):
                    if x0 > x[0] and x1 < x[1] and y0 > y[0] and y1 < y[1] and k < rows - 1:
                        continue  # hidden inside
                    j = lambda: r.uniform(-rough, rough)
                    self.box(bone, ((x0 + x1) / 2 + j() * 0.6, (y0 + y1) / 2 + j() * 0.6, z[0] + hh * (k + 0.5)), (x1 - x0 - gap + j(), y1 - y0 - gap + j(), hh - gap), look, (0, 0, r.uniform(-0.6, 0.6)), edge=0.016)

    def crystal(self, bone, loc, r, h, look='ice', n=6, rot=(0, 0, 0), low=0.38, **k):
        """Faceted crystal, h tall around loc, pointed at both ends."""
        p = [(0, -h * low), (r * 0.82, -h * low * 0.35), (r, h * 0.08), (r * 0.74, (1 - low) * h * 0.55), (0, (1 - low) * h)]
        self.turn(bone, p, look, loc, R(*rot) @ Vector((0, 0, 1)), n, edge=min(0.012, r * 0.16), **k)

    def bolt_of(self, bone, a, b, r=0.016, jag=0.07, n=6, color='#e8fbff', halo='#58c4e6', seed=0):
        """Lightning from a to b: a white core in a blue sheath."""
        rnd = random.Random(seed)
        a, b = Vector(a), Vector(b)
        path = [a] + [a + (b - a) * (i / n) + Vector([rnd.uniform(-jag, jag) for _ in range(3)]) for i in range(1, n)] + [b]
        thin = lambda k: r * (1 - 0.55 * k)
        self._sweep(bone, path, thin, color, 6, glow=1.25)
        self._sweep(bone, path, lambda k: thin(k) * 2.1, halo, 6, glow=0.9, alpha=0.5)

    def straw(self, bone, at, d, n=14, r=0.06, L=0.16, look='straw', flare=0.5):
        """Bundle of stalks sticking out of `at` along d."""
        f = frame(d).to_3x3()
        at = Vector(at)
        for i in range(n):
            a, q = i / n + self.rnd.uniform(-0.03, 0.03), r * self.rnd.uniform(0.35, 1)
            p = at + f @ Vector((q * cos(a), q * sin(a), 0))
            e = at + f @ Vector((q * (1 + flare * 1.6) * cos(a), q * (1 + flare * 1.6) * sin(a), L * self.rnd.uniform(0.7, 1.15)))
            self.rod(bone, p, e, 0.016, 0.004, look, 6, edge=0)

    def elbow(self, bone, a, r0, r1, z0, z1, r=0.034, look='copper', loc=(0, 0, 0)):
        """Pipe that leaves a drum at height z1, `a` turns round, and goes down into the ground."""
        c, s = cos(a), sin(a)
        x, y, z = loc
        self.pipe(bone, [(x + r0 * c, y + r0 * s, z + z1), (x + r1 * c, y + r1 * s, z + z1), (x + r1 * c, y + r1 * s, z + z0)], r, look, 0.06)

    def icicles(self, bone, a, b, n, L=0.07, r=0.011, look='ice'):
        """Row of icicles hanging between a and b."""
        for i in range(n):
            p = Vector(lerp(a, b, (i + 0.5 + self.rnd.uniform(-0.25, 0.25)) / n))
            q = L * self.rnd.uniform(0.4, 1.15)
            self.rod(bone, p, p - Vector((0, 0, q)), r * self.rnd.uniform(0.8, 1.25), 0.001, look, 7, edge=0)

    def patch(self, bone, x, y, z, r, look='frost', t=0.014, squash=1.0):
        """Flat blot of snow, tar or the like on level ground."""
        n = 11
        pts = [(x + r * self.rnd.uniform(0.62, 1.1) * cos(i / n), y + r * squash * self.rnd.uniform(0.62, 1.1) * sin(i / n)) for i in range(n)]
        self.plate(bone, pts, t, look, (0, 0, z + t / 2), edge=t * 0.45)

    def gauge(self, bone, p, r, axis, look='brass'):
        """Round dial with a needle."""
        self.turn(bone, [(r, 0), (r * 1.05, r * 0.3), (r * 0.82, r * 0.36), (r * 0.8, r * 0.2)], look, p, axis, 20, edge=0.004)
        f = frame(axis).to_3x3()
        q = Vector(p) + f @ Vector((0, 0, r * 0.22))
        self.turn(bone, [(r * 0.8, 0), (r * 0.8, 0.002)], '#e9dfc6', q, axis, 18, edge=0)
        self.rod(bone, q + f @ Vector((0, 0, 0.004)), q + f @ Vector((r * 0.42, r * 0.42, 0.004)), r * 0.09, look='#8f2f24', seg=5, edge=0)

    # --- platforms -----------------------------------------------------------------

    def ground(self, poly):
        self.pad = poly

    def platform(self, h=0.1, cut=0.26, stone='paving', rim='rim', iron='dark', inset=0.02):
        """Eight-sided stone platform: worn paving inside a kerb with bolted iron corners. Returns the height to stand on."""
        w, d = self.w - inset * 2, self.h - inset * 2
        c = cut * min(w, d)
        edge = octagon(w, d, c)
        self.ground(edge)
        kerb = 0.075
        inner = shrink(edge, kerb)
        r = self.rnd
        top = h - 0.012
        self.plate('base', shrink(edge, 0.02), top - 0.012, INK, (0, 0, (top - 0.012) / 2), edge=0)
        # Paving: irregular slabs, the cells round scattered points
        nx, ny = max(2, round(w / 0.42)), max(2, round(d / 0.42))
        sites = [((i + 0.5 + r.uniform(-0.3, 0.3)) * w / nx - w / 2, (j + 0.5 + r.uniform(-0.3, 0.3)) * d / ny - d / 2) for i in range(nx) for j in range(ny)]
        for i, (px, py) in enumerate(sites):
            cell = inner
            for j, (qx, qy) in enumerate(sites):
                if i != j:
                    L = math.hypot(qx - px, qy - py)
                    ux, uy = (qx - px) / L, (qy - py) / L
                    cell = clip(cell, ux, uy, ux * (px + qx) / 2 + uy * (py + qy) / 2 - 0.004)
            if len(cell) > 2:
                self.plate('base', cell, 0.03, stone, (0, 0, top - 0.015 + r.uniform(-0.003, 0.003)), edge=0.008)
        # Kerb stones and the iron corners
        for i in range(8):
            a, b, a2, b2 = edge[i], edge[(i + 1) % 8], inner[i], inner[(i + 1) % 8]
            n = max(1, round(math.dist(a, b) / 0.3))
            cuts = [0] + [(k + r.uniform(-0.12, 0.12)) / n for k in range(1, n)] + [1]
            for u, v in zip(cuts, cuts[1:]):
                q = [lerp(a, b, u), lerp(a, b, v), lerp(a2, b2, v), lerp(a2, b2, u)]
                self.plate('base', shrink(q, 0.003), h + 0.012, rim, (0, 0, (h + 0.012) / 2), edge=0.013)
        for i in range(8):
            x, y = lerp(edge[i], inner[i], 0.42)
            self.box('base', (x, y, (h + 0.034) / 2), (0.115, 0.105, h + 0.034), iron, (0, 0, 45 * i - 22.5), edge=0.016)
            self.rivets('base', [(x, y, h + 0.033)], 0.019, 'iron')
        return h - 0.01

    def turntable(self, r, z, look='dark', rim=None, h=0.09, feet=8, n=36):
        """Iron ring bolted to the platform with heavy lugs, for what turns on it. Returns its top."""
        for i in range(feet):
            a = (i + 0.5) / feet
            c, s = cos(a), sin(a)
            self.side_wedge('base', (c * r * 0.97, s * r * 0.97, z), a * 360, 0.125, 0.1, h * 0.95, 'iron')
        self.turn('base', [(r, z), (r, z + h * 0.85), (r - 0.018, z + h), (r * 0.8, z + h), (r * 0.78, z + h - 0.012)], look, n=n)
        if rim:
            self.hoop('base', (0, 0, z + h * 0.48), Z, r, h * 0.72, 0.014, rim, n)
        self.rivets('base', [((r - 0.035) * cos((i + 0.5) / 12), (r - 0.035) * sin((i + 0.5) / 12), z + h) for i in range(12)], 0.012, 'steel')
        return z + h

    def side_wedge(self, bone, p, a, L, w, h, look='iron', bolt=True):
        """Bracket lying outwards from p at angle a: high at its root, low at its tip, with a bolt."""
        m = Matrix.Translation(p) @ R(0, 0, a) @ R(90, 0, 0)
        bm = bmesh.new()
        pts = [(-0.02, 0), (L, 0), (L, h * 0.42), (L * 0.18, h), (-0.02, h)]
        lo = [bm.verts.new((x, y, -w / 2)) for x, y in pts]
        hi = [bm.verts.new((x, y, w / 2)) for x, y in pts]
        bm.faces.new(hi)
        bm.faces.new(lo[::-1])
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        self._add(bone, bm, m, look, edge=0.008)
        if bolt:
            q = m @ Vector((L * 0.62, h * 0.7, 0))
            self.rivets(bone, [q], 0.02, 'steel', (m.to_3x3() @ Vector((0.58, 0.82, 0))))

    def iron_plate(self, h=0.07, look='iron', inset=0.02, bolts=0.09):
        """Square plate over the whole footprint, bolted at its corners. Returns its top."""
        w, d = self.w - inset * 2, self.h - inset * 2
        self.box('base', (0, 0, h / 2), (w, d, h), look, edge=0.014)
        for x in (-1, 1):
            for y in (-1, 1):
                self.bolt('base', (x * (w / 2 - bolts), y * (d / 2 - bolts), h), 0.032)
        self.ground([(w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2)])
        return h

    # --- frames ----------------------------------------------------------------------

    def muzzle(self, bone, loc, flash='', size=0.0):
        """A point shots leave from, along +X of a bone's space, and the flash the game shows there."""
        self.muzzles.append((bone, loc))
        self.flash = (flash, size)

    def show(self, bone, on, spin=0.0, scale=1.0):
        self.pose(bone, (spin, 0, 0), scale=scale if on else 0)

    def frames(self):
        """(kind, value) of every frame of one facing: idle loop phases, then the times after a shot."""
        return [('idle', i / self.idle) for i in range(self.idle)] + [('fire', t) for t in self.fire]

    def set_frame(self, kind, v):
        if kind == 'idle':
            self.pose_fn(None)
            self.idle_fn(v)
        elif kind == 'laid':
            self.laid_fn()
        else:
            self.pose_fn(v)

"""Small modelling kit for the enemy sprites: palette materials, primitive meshes on simple bones, camera and light."""
import math
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

INK = '#16141a'
_mats = {}


def lin(hexc):
    n = int(hexc[1:], 16)
    out = []
    for v in ((n >> 16) & 255, (n >> 8) & 255, n & 255):
        c = v / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def _nodes(m):
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return nt, nt.nodes.new('ShaderNodeOutputMaterial')


def mat(color, glow=0.0, alpha=1.0, metal=0.0):
    key = (color, glow, alpha, metal)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(f'{color}_{glow}_{alpha}')
    nt, out = _nodes(m)
    if glow:
        sh = nt.nodes.new('ShaderNodeEmission')
        sh.inputs['Color'].default_value = lin(color)
        sh.inputs['Strength'].default_value = glow
    else:
        sh = nt.nodes.new('ShaderNodeBsdfPrincipled')
        sh.inputs['Base Color'].default_value = lin(color)
        sh.inputs['Roughness'].default_value = 0.42 if metal else 0.75
        sh.inputs['Metallic'].default_value = metal * 0.5
    last = sh
    if alpha < 1:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(sh.outputs[0], mx.inputs[2])
        last = mx
    nt.links.new(last.outputs[0], out.inputs[0])
    _mats[key] = m
    return m


def ink_mat():
    """Inverted-hull outline: visible to the camera only, and only on the far side of the shell."""
    if 'ink' in _mats:
        return _mats['ink']
    m = bpy.data.materials.new('ink')
    nt, out = _nodes(m)
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    lp = nt.nodes.new('ShaderNodeLightPath')
    sub = nt.nodes.new('ShaderNodeMath')
    sub.operation = 'SUBTRACT'
    sub.use_clamp = True
    nt.links.new(lp.outputs['Is Camera Ray'], sub.inputs[0])
    nt.links.new(geo.outputs['Backfacing'], sub.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = lin(INK)
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(sub.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    _mats['ink'] = m
    return m


def R(x=0, y=0, z=0):
    return Matrix.Rotation(math.radians(z), 4, 'Z') @ Matrix.Rotation(math.radians(y), 4, 'Y') @ Matrix.Rotation(math.radians(x), 4, 'X')


class Rig:
    cycle_frames = 8
    portrait_yaw = -36
    portrait_size = 128

    def __init__(self, outline=0.018):
        self.outline = outline
        self.shade = None
        self.cache = {}
        self.bones = {}
        self.base = {}
        self.root = self._empty('root', None, (0, 0, 0))

    def _empty(self, name, parent, loc, rot=(0, 0, 0)):
        o = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(o)
        o.parent = parent
        o.location = loc
        o.rotation_euler = [math.radians(a) for a in rot]
        self.bones[name] = o
        self.base[name] = (Vector(loc), tuple(rot))
        return o

    def bone(self, name, parent='root', loc=(0, 0, 0), rot=(0, 0, 0)):
        self._empty(name, self.bones[parent], loc, rot)
        return name

    def pose(self, name, rot=(0, 0, 0), loc=(0, 0, 0), scale=1.0):
        """Offset a bone from its rest pose; angles in degrees."""
        o = self.bones[name]
        bl, br = self.base[name]
        o.location = bl + Vector(loc)
        o.rotation_euler = [math.radians(a + b) for a, b in zip(br, rot)]
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale

    def _add(self, bone, bm, mtx, color, outline=True, smooth=True, bevel=0.0, **mk):
        bmesh.ops.transform(bm, matrix=mtx, verts=bm.verts)
        if mtx.determinant() < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        me = bpy.data.meshes.new('m')
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = smooth
        me.materials.append(mat(color, **mk))
        o = bpy.data.objects.new('p', me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = self.bones[bone]
        if bevel:
            b = o.modifiers.new('b', 'BEVEL')
            b.width = bevel
            b.segments = 2
        if outline and self.outline and not mk.get('alpha', 1) < 1:
            me.materials.append(ink_mat())
            s = o.modifiers.new('o', 'SOLIDIFY')
            s.thickness = self.outline
            s.offset = 1
            s.use_rim = False
            s.use_flip_normals = True
            s.material_offset = 1
        return o

    def ball(self, bone, loc, r, color, rot=(0, 0, 0), **k):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1)
        s = (r, r, r) if isinstance(r, (int, float)) else r
        return self._add(bone, bm, Matrix.Translation(loc) @ R(*rot) @ Matrix.Diagonal((*s, 1)), color, **k)

    def box(self, bone, loc, size, color, rot=(0, 0, 0), bevel=0.02, **k):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        k.setdefault('smooth', False)
        return self._add(bone, bm, Matrix.Translation(loc) @ R(*rot) @ Matrix.Diagonal((*size, 1)), color, bevel=bevel, **k)

    def cone(self, bone, a, b, r1, r2, color, seg=16, **k):
        """Tapered cylinder from point a (radius r1) to point b (radius r2)."""
        a, b = Vector(a), Vector(b)
        d = b - a
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=max(r2, 0.0005), depth=d.length)
        q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        k.setdefault('smooth', seg > 8)
        o = self._add(bone, bm, Matrix.Translation((a + b) / 2) @ q, color, **k)
        return o

    def limb(self, bone, a, b, r1, r2, color, **k):
        self.cone(bone, a, b, r1, r2, color, **k)
        self.ball(bone, a, r1, color, **k)
        self.ball(bone, b, r2, color, **k)

    def path(self, bone, pts, r1, r2, color, **k):
        """Round tapering strip through points, for horns, antlers and handles."""
        n = len(pts) - 1
        for i in range(n):
            ra = r1 + (r2 - r1) * i / n
            rb = r1 + (r2 - r1) * (i + 1) / n
            self.limb(bone, pts[i], pts[i + 1], ra, max(rb, 0.004), color, **k)

    def ring(self, bone, loc, R1, r2, color, rot=(0, 0, 0), n=20, **k):
        bm = bmesh.new()
        m = 8
        vs = [[bm.verts.new(((R1 + r2 * math.cos(b * math.tau / m)) * math.cos(a * math.tau / n),
                             (R1 + r2 * math.cos(b * math.tau / m)) * math.sin(a * math.tau / n),
                             r2 * math.sin(b * math.tau / m))) for b in range(m)] for a in range(n)]
        for a in range(n):
            for b in range(m):
                bm.faces.new((vs[a][b], vs[(a + 1) % n][b], vs[(a + 1) % n][(b + 1) % m], vs[a][(b + 1) % m]))
        return self._add(bone, bm, Matrix.Translation(loc) @ R(*rot), color, **k)

    def plate(self, bone, outline_pts, thick, color, loc=(0, 0, 0), rot=(0, 0, 0), **k):
        """Flat shape given in the local XY plane, extruded by thick along Z."""
        bm = bmesh.new()
        bot = [bm.verts.new((x, y, -thick / 2)) for x, y in outline_pts]
        top = [bm.verts.new((x, y, thick / 2)) for x, y in outline_pts]
        bm.faces.new(top)
        bm.faces.new(bot[::-1])
        n = len(bot)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((bot[i], bot[j], top[j], top[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        k.setdefault('smooth', False)
        return self._add(bone, bm, Matrix.Translation(loc) @ R(*rot), color, **k)

    def gear(self, bone, loc, r, color, teeth=8, thick=0.05, rot=(0, 0, 0), **k):
        pts = []
        for i in range(teeth * 4):
            rr = r if i % 4 in (0, 1) else r * 0.76
            a = i / (teeth * 4) * math.tau
            pts.append((rr * math.cos(a), rr * math.sin(a)))
        return self.plate(bone, pts, thick, color, loc, rot, **k)

    def lathe(self, bone, profile, color, loc=(0, 0, 0), rot=(0, 0, 0), n=24, **k):
        """Surface of revolution about Z from (radius, z) pairs, bottom to top."""
        bm = bmesh.new()
        rows = [[bm.verts.new((r * math.cos(a * math.tau / n), r * math.sin(a * math.tau / n), z)) for a in range(n)] for r, z in profile]
        for i in range(len(rows) - 1):
            for a in range(n):
                b = (a + 1) % n
                bm.faces.new((rows[i][a], rows[i][b], rows[i + 1][b], rows[i + 1][a]))
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
        return self._add(bone, bm, Matrix.Translation(loc) @ R(*rot), color, **k)

    def shadow(self, rx, ry=None, x=0.0):
        """Soft ground shadow, painted under the finished frame by render.py (rx along the facing, ry across it)."""
        self.shade = (rx, ry or rx, x)

    def merge(self):
        """Bake modifiers and join the parts of each bone into one mesh, so posing and rendering stay quick."""
        dg = bpy.context.evaluated_depsgraph_get()
        for b in self.bones.values():
            parts = [o for o in b.children if o.type == 'MESH']
            if not parts:
                continue
            bm = bmesh.new()
            slots = []
            for o in parts:
                me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
                idx = []
                for m in o.data.materials:
                    if m not in slots:
                        slots.append(m)
                    idx.append(slots.index(m))
                for poly in me.polygons:
                    poly.material_index = idx[poly.material_index]
                bm.from_mesh(me)
                bpy.data.meshes.remove(me)
            out = bpy.data.meshes.new('merged')
            bm.to_mesh(out)
            bm.free()
            for m in slots:
                out.materials.append(m)
            for o in parts:
                bpy.data.objects.remove(o)
            n = bpy.data.objects.new('merged', out)
            bpy.context.scene.collection.objects.link(n)
            n.parent = b


# --- scene -----------------------------------------------------------------

RIGHT = np.array((1, 1, 0)) / math.sqrt(2)            # screen right in world space
UP = np.array((-0.5 / math.sqrt(2), 0.5 / math.sqrt(2), math.sqrt(0.75)))  # screen up


def screen_bounds(rig):
    """(largest distance left or right, highest, lowest) of the posed model around its ground point, in world units."""
    bpy.context.view_layer.update()
    side = top = 0.0
    low = 0.0
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        if 'co' not in rig.cache.setdefault(o.name, {}):
            co = np.empty(len(o.data.vertices) * 3)
            o.data.vertices.foreach_get('co', co)
            rig.cache[o.name]['co'] = co.reshape(-1, 3)
        m = np.array(o.matrix_world)
        w = rig.cache[o.name]['co'] @ m[:3, :3].T + m[:3, 3]
        side = max(side, float(np.abs(w @ RIGHT).max()))
        u = w @ UP
        top, low = max(top, float(u.max())), min(low, float(u.min()))
    if rig.shade:
        r = max(rig.shade[0], rig.shade[1]) + abs(rig.shade[2])
        side, low = max(side, r), min(low, -r * 0.5)
    return side, top, low


def frame_camera(view, origin):
    cam = bpy.context.scene.camera.data
    cam.ortho_scale = view
    cam.shift_y = origin - 0.5


def scene_setup(cell, engine='CYCLES', samples=24):
    """Dimetric 2:1 camera matching the game's tiles, warm key light from the top left of the screen."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    sc = bpy.context.scene
    sc.render.engine = engine
    if engine == 'CYCLES':
        sc.cycles.device = 'CPU'
        sc.cycles.samples = samples
        sc.cycles.use_denoising = False
        sc.cycles.max_bounces = 2
        sc.cycles.transparent_max_bounces = 24
        sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
    sc.render.resolution_x = sc.render.resolution_y = cell
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = lin('#aeb6c4')
    bg.inputs[1].default_value = 0.62
    outn = next((n for n in w.node_tree.nodes if n.type == 'OUTPUT_WORLD'), None) or w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(bg.outputs[0], outn.inputs[0])

    cam = bpy.data.cameras.new('c')
    cam.type = 'ORTHO'
    co = bpy.data.objects.new('c', cam)
    sc.collection.objects.link(co)
    el = math.radians(30)
    d = Vector((math.cos(el) / math.sqrt(2), -math.cos(el) / math.sqrt(2), math.sin(el)))
    co.location = d * 20
    co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co

    def sun(to_light, color, power, angle=8):
        l = bpy.data.lights.new('s', 'SUN')
        l.energy = power
        l.color = lin(color)[:3]
        l.angle = math.radians(angle)
        o = bpy.data.objects.new('s', l)
        o.rotation_euler = Vector(to_light).to_track_quat('Z', 'Y').to_euler()
        sc.collection.objects.link(o)
    sun((-0.75, -1.35, 1.5), '#ffe9c8', 3.6)   # key: top left of the screen
    sun((1.2, 0.5, 0.5), '#8fb8b2', 0.8)       # teal rim from the right
    return sc

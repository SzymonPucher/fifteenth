"""Camera, light and finishing for the machine pictures.

Copies of the posed models stand in front of one camera, are rendered at twice the size, get ink lines where parts meet
and are then shrunk, so that a whole sprite sheet comes from one render."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import paint

RIGHT = np.array((1, 1, 0)) / math.sqrt(2)            # screen right in world space
UP = np.array((-0.5 / math.sqrt(2), 0.5 / math.sqrt(2), math.sqrt(0.75)))  # screen up
VIEW = Vector((math.cos(math.radians(30)) / math.sqrt(2), -math.cos(math.radians(30)) / math.sqrt(2), 0.5))
KEY = Vector((-0.80, -1.25, 1.55)).normalized()       # toward the main light: top left of the screen
SS = 2                                                # render this many times larger than the sheet


def studio(samples=6):
    """Empty scene with the game's 2:1 view, a warm key light from the top left and a painted surround for the metal."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    paint.forget()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'
    c.samples = samples
    c.use_adaptive_sampling = False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 3, 2, 2
    c.transparent_max_bounces = 12
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 3
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.denoising_prefilter = 'FAST'
    c.denoising_quality = 'FAST'
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.compression = 5

    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    n = paint.Nodes(w.node_tree)
    at = n.add('ShaderNodeTexCoord').outputs['Generated']

    def lobe(d, lo, hi, power):
        v = n.add('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        n.put(v.inputs[0], at)
        v.inputs[1].default_value = Vector(d).normalized()
        return n.step(v.outputs['Value'], lo, hi, 0.0, power)
    sep = n.add('ShaderNodeSeparateXYZ')
    n.put(sep.inputs[0], at)
    sky = n.mix(n.step(sep.outputs[2], -0.35, 0.75), '#4d453f', '#c8ccd2')
    sky = n.mix(lobe(KEY, 0.62, 0.95, 0.9), sky, '#ffffff')
    amount = n.math('ADD', n.math('ADD', 0.62, lobe(KEY, 0.62, 0.95, 1.9)), lobe((1.1, 0.6, 0.35), 0.86, 0.98, 1.1))
    bg = n.add('ShaderNodeBackground')
    n.put(bg.inputs[0], sky)
    n.put(bg.inputs[1], amount)
    n.t.links.new(bg.outputs[0], n.add('ShaderNodeOutputWorld').inputs[0])

    cam = bpy.data.cameras.new('c')
    cam.type = 'ORTHO'
    cam.clip_end = 9000
    co = bpy.data.objects.new('c', cam)
    sc.collection.objects.link(co)
    co.location = VIEW * 2000
    co.rotation_euler = (-VIEW).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co

    def sun(to_light, color, power, angle):
        l = bpy.data.lights.new('s', 'SUN')
        l.energy, l.color, l.angle = power, paint.lin(color)[:3], math.radians(angle)
        o = bpy.data.objects.new('s', l)
        o.rotation_euler = Vector(to_light).to_track_quat('Z', 'Y').to_euler()
        sc.collection.objects.link(o)
    sun(KEY, '#fff4e2', 2.7, 6)
    sun((1.2, 0.5, 0.45), '#a9c4cc', 0.55, 12)
    return sc


def load(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    return px.reshape(h, w, 4)[::-1]


def save(px, path):
    h, w, _ = px.shape
    im = bpy.data.images.new('s', w, h, alpha=True)
    im.pixels.foreach_set(px[::-1].astype(np.float32).ravel())
    im.filepath_raw = path
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)


INK = np.array([int(paint.INK[i:i + 2], 16) / 255 for i in (1, 3, 5)], dtype=np.float32)


def shift(a, dy, dx):
    """The array moved by whole pixels, edges repeated."""
    h, w = a.shape[:2]
    return a[np.clip(np.arange(h) + dy, 0, h - 1)][:, np.clip(np.arange(w) + dx, 0, w - 1)]


def ink(px, ids, inner=0.72):
    """Draw dark lines round the figure and, thinner and softer, where two of its parts meet. Straight alpha in and out."""
    solid = ids[..., 3] > 0.5
    light = solid & (ids[..., 0] > 0.985) & (ids[..., 1] < 0.02)  # see NO_INK in kit.py
    solid &= ~light
    part = np.where(solid[..., None], ids[..., :3], -1).astype(np.float32)
    line = np.zeros(solid.shape, dtype=np.float32)
    rim = np.zeros(solid.shape, dtype=bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        o = shift(part, dy, dx)
        there = o[..., 0] >= 0
        line = np.maximum(line, inner * (solid & there & (np.abs(o - part).max(-1) > 0.03)))
        rim |= (solid ^ there) & ~light & ~shift(light, dy, dx)
    for dy, dx in ((1, 1), (1, -1), (-1, 1), (-1, -1), (0, 2), (0, -2), (2, 0), (-2, 0)):  # a touch wider outside
        rim |= ~solid & ~light & shift(solid, dy, dx)
    out = px.copy()
    a = out[..., 3:]
    k = line[..., None]
    out[..., :3] = out[..., :3] * (1 - k) + (out[..., :3] * 0.22 + INK * 0.35) * k
    k = rim[..., None].astype(np.float32)
    out[..., :3] = out[..., :3] * (1 - k) + INK * k
    out[..., 3:] = np.maximum(a, k)
    return out


def grade(rgb):
    """Soften the brightest highlights, as in the painted pictures."""
    x = np.clip(rgb, 0, 1)
    x = x - 0.28 * np.maximum(x - 0.5, 0)
    return x


FAINT = 0.09  # shadow this thin is left out, so that a picture can be trimmed without a visible edge


def shadows(px, ids):
    """Shadows that fall on what is under the figure: the colour of ink, thinning out to nothing."""
    bare = ids[..., 3] < 0.5
    px[bare, 3] = np.clip((px[bare, 3] - FAINT) / (1 - FAINT), 0, 1)
    px[bare, :3] = INK


def halve(px):
    """Average 2 x 2 pixels, colours weighted by how solid they are."""
    h, w = px.shape[0] // 2 * 2, px.shape[1] // 2 * 2
    p = px[:h, :w]
    p = np.concatenate([p[..., :3] * p[..., 3:], p[..., 3:]], -1)
    p = (p[0::2, 0::2] + p[1::2, 0::2] + p[0::2, 1::2] + p[1::2, 1::2]) / 4
    return np.concatenate([p[..., :3] / np.maximum(p[..., 3:], 1e-5), p[..., 3:]], -1)


class Stage:
    """Copies of posed models in front of a camera whose picture is W x H pixels at rho pixels per tile."""

    def __init__(self, W, H, rho):
        sc = bpy.context.scene
        self.W, self.H, self.rho = W, H, rho
        sc.render.resolution_x, sc.render.resolution_y = W * SS, H * SS
        sc.camera.data.ortho_scale = max(W, H) / rho
        self.col = bpy.data.collections.new('stage')
        sc.collection.children.link(self.col)
        self.under = []   # platforms: they hide what is behind them and catch the shadow of what stands on them
        self.levels = []  # copies on one depth level stay clear of each other's shadows

    def add(self, parts, gx, gy, show=lambda top: True, holdout=None, cast=None):
        """Put the ground point of a posed model at pixel (gx, gy) from the top left. Parts chosen by `holdout` cut
        into the picture without showing, those chosen by `cast` only throw their shadow."""
        x, y = (gx - self.W / 2) / self.rho, (self.H / 2 - gy) / self.rho
        lv = next((i for i, l in enumerate(self.levels) if all(math.hypot(x - a, y - b) > 6 for a, b in l)), len(self.levels))
        if lv == len(self.levels):
            self.levels.append([])
        self.levels[lv].append((x, y))
        off = Matrix.Translation(Vector(RIGHT) * x + Vector(UP) * y - VIEW * (lv * 30))
        for me, top, mw, *_ in parts:
            hold = holdout is not None and holdout(top)
            shade = cast is not None and cast(top)
            if not (hold or shade or show(top)):
                continue
            o = bpy.data.objects.new('i', me)
            self.col.objects.link(o)
            o.matrix_world = off @ mw
            o.visible_camera = not shade
            if hold:
                o.is_shadow_catcher = True
                self.under.append(o)
        return off

    def floor(self, off, x0, x1, y0, y1):
        """A piece of ground under a copy that only shows the shadows on it. `off` is what add() gave for the copy."""
        me = bpy.data.meshes.new('floor')
        me.from_pydata([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [], [(0, 1, 2, 3)])
        o = bpy.data.objects.new('floor', me)
        o.matrix_world = off
        o.is_shadow_catcher = True
        self.col.objects.link(o)

    def _render(self, name):
        path = os.path.join(bpy.app.tempdir, f'{name}.png')
        bpy.context.scene.render.filepath = path
        for left in (2, 1, 0):
            # Windows clears its Temp folder when the disk runs low, and Blender's working folder goes with it
            os.makedirs(bpy.app.tempdir, exist_ok=True)
            try:
                bpy.ops.render.render(write_still=True)
                px = load(path)
                os.remove(path)
                return px
            except (RuntimeError, OSError) as e:
                if not left:
                    raise
                print(f'[machine] {name} again after: {str(e).splitlines()[0]}', flush=True)

    def alpha(self, samples=4):
        """Quick look at what covers the picture and how much, at SS times its size."""
        c = bpy.context.scene.cycles
        keep = c.samples, c.use_denoising
        c.samples, c.use_denoising = samples, False
        a = self._render('alpha')[..., 3]
        c.samples, c.use_denoising = keep
        return a

    def shoot(self):
        """The finished picture: (H, W, 4), straight alpha, top row first."""
        sc = bpy.context.scene
        px = self._render('paint')
        c, vl = sc.cycles, bpy.context.view_layer
        keep = (c.samples, c.pixel_filter_type, c.filter_width, c.use_denoising)
        c.samples, c.pixel_filter_type, c.filter_width, c.use_denoising = 1, 'BOX', 0.01, False
        vl.material_override = paint.id_material()
        for o in self.under:
            o.is_shadow_catcher, o.is_holdout = False, True
        ids = self._render('ids')
        vl.material_override = None
        c.samples, c.pixel_filter_type, c.filter_width, c.use_denoising = keep
        px = px.copy()
        px[..., :3] = grade(px[..., :3])
        shadows(px, ids)
        px = ink(px, ids)
        for _ in range(int(math.log2(SS))):
            px = halve(px)
        return px

    def clear(self):
        for o in list(self.col.objects):
            bpy.data.objects.remove(o)
        bpy.context.scene.collection.children.unlink(self.col)
        bpy.data.collections.remove(self.col)

"""Render the enemies to sprite sheets.

  blender -b --factory-startup -P render.py -- --out DIR [--only a,b] [--map frostbound_mine] [--preview] [--samples 24] [--cpu]

Sheet layout: one row per facing (8, clockwise on the map from +x), columns are the walk loop then the attack loop.
Also writes <id>_portrait.png for the interface and <id>.json with the sheet's measurements.

A sheet is rendered in one go: every facing of every frame stands in the scene at once, next to the others on the screen but
far apart in depth, so none of them shades another. That is several times quicker than a render for each frame.
Only one copy of this script renders at a time; others wait for their turn (see turn())."""
import argparse
import json
import os
import sys
import tempfile
import time
from contextlib import contextmanager

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K  # noqa: E402
from roster import ENEMIES, MAPS  # noqa: E402

# Rigs use 8 or 16 frames per cycle so the sheets stay power-of-two for mipmapping.
DIRS = 8


@contextmanager
def turn():
    """Wait until no other copy of this script renders: two at once take longer than one after the other."""
    path = os.path.join(tempfile.gettempdir(), 'fifteenth_render.lock')
    while True:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            break
        except (FileExistsError, PermissionError):
            try:
                if time.time() - os.path.getmtime(path) > 240:  # left behind by a copy that was stopped
                    os.remove(path)
            except OSError:
                pass
            time.sleep(0.5)
    try:
        yield
    finally:
        os.remove(path)


class Stage:
    """Stands copies of the posed model side by side on the screen."""

    def __init__(self, rig):
        self.rig = rig
        self.meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
        self.copies = []
        self.anchor = bpy.data.objects.new('anchor', None)
        bpy.context.scene.collection.objects.link(self.anchor)

    def add(self, right, up, depth):
        """Note the model as it is posed now, moved on the screen by (right, up) and away from the camera by depth."""
        bpy.context.view_layer.update()
        at = Matrix.Translation(Vector(K.RIGHT) * right + Vector(K.UP) * up + AWAY * depth)
        self.copies += [(o.data, at @ o.matrix_world) for o in self.meshes]

    def _stand(self):
        """Put the noted copies into the scene, all at once: with thousands of them about, every update takes long."""
        out = []
        for mesh, matrix in self.copies:
            c = bpy.data.objects.new('copy', mesh)
            c.parent = self.anchor
            c.matrix_parent_inverse = matrix  # keeps the shear that location, rotation and scale would lose
            bpy.context.scene.collection.objects.link(c)
            out.append(c)
        self.copies = []
        return out

    def shoot(self, path, cols, rows, cell, view, origin):
        """Render the copies on a grid of cells, each `view` units wide with the ground point at `origin` from its top."""
        sc = bpy.context.scene
        for o in self.meshes:
            o.hide_render = True
        copies = self._stand()
        sc.render.resolution_x, sc.render.resolution_y = cols * cell, rows * cell
        cam = sc.camera.data
        cam.ortho_scale = view * max(cols, rows)
        cam.clip_end = 1e5
        cam.shift_x = 0
        cam.shift_y = 0
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(path)
        w, h = im.size
        buf = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(buf)
        bpy.data.images.remove(im)
        os.remove(path)
        bpy.data.batch_remove(copies)
        for o in self.meshes:
            o.hide_render = False
        return buf.reshape(h, w, 4)


def use_gpu():
    """Hand the picture to the graphics card if there is one that can: it takes a quarter of the time and leaves the
    processor to others. Setting up a scene forgets the choice, so this comes after."""
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'CUDA'
    except TypeError:
        return
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'CUDA'
    if any(d.use for d in prefs.devices):
        bpy.context.scene.cycles.device = 'GPU'


AWAY = Vector(np.cross(K.RIGHT, K.UP)) * -1  # from the camera into the picture


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--only', default='')
    ap.add_argument('--map', default='', help='all enemies modelled in maps/<map>.py')
    ap.add_argument('--preview', action='store_true', help='four facings, five frames')
    ap.add_argument('--samples', type=int, default=24)
    ap.add_argument('--portrait-samples', type=int, help='override the sample count for the larger portraits')
    ap.add_argument('--cpu', action='store_true', help='leave the graphics card alone')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.out = os.path.abspath(a.out)  # Blender and Python do not agree on where a relative path starts
    os.makedirs(a.out, exist_ok=True)
    tmp = os.path.join(a.out, f'_tmp_{os.getpid()}.png')

    def paint_shadow(px, view, origin, shade, yaw):
        """Lay the soft ground ellipse under a rendered frame (straight-alpha pixels, bottom row first)."""
        n = px.shape[0]
        c = (np.arange(n) + 0.5) / n
        right = (c[None, :] - 0.5) * view
        near = -(c[:, None] - (1 - origin)) * view / 0.5  # the ground is foreshortened by sin 30
        gx, gy = (right + near) / 2 ** 0.5, (right - near) / 2 ** 0.5
        rx, ry, x0 = shade
        lx = gx * np.cos(yaw) + gy * np.sin(yaw) - x0
        ly = -gx * np.sin(yaw) + gy * np.cos(yaw)
        sa = 0.46 * np.clip((1.12 - np.hypot(lx / rx, ly / ry)) / 0.5, 0, 1)
        ink = np.array([0x16, 0x14, 0x1A], dtype=np.float32) / 255
        a = px[..., 3]
        out = a + sa * (1 - a)
        rgb = (px[..., :3] * a[..., None] + ink * (sa * (1 - a))[..., None]) / np.maximum(out, 1e-6)[..., None]
        return np.dstack([rgb, out]).astype(np.float32)

    def save(px, path):
        h, w, _ = px.shape
        im = bpy.data.images.new('s', w, h, alpha=True)
        im.pixels.foreach_set(px.ravel())
        im.filepath_raw = path
        im.file_format = 'PNG'
        im.save()
        bpy.data.images.remove(im)

    for eid in [e for e in a.only.split(',') if e] or list(MAPS.get(a.map, ENEMIES)):
        t0 = time.time()
        build, cell, nominal, has_attack = ENEMIES[eid]
        K.scene_setup(cell, samples=a.samples)
        if not a.cpu:
            use_gpu()
        r, pose = build()
        r.merge()
        steps = r.cycle_frames
        frames = [(i / steps, False) for i in range(steps)]
        if has_attack:
            frames += [(i / steps, True) for i in range(steps)]
        dirs = list(range(DIRS))
        # Fit the cell to everything the model does, in every facing.
        side = top = low = 0.0
        for d in dirs:
            r.root.rotation_euler[2] = -d * np.pi / 4
            for p, atk in frames:
                pose(p, atk)
                b = K.screen_bounds(r)
                side, top, low = max(side, b[0]), max(top, b[1]), min(low, b[2])
        view = max(side * 2, top - low) * 1.05
        origin = 0.5 + (top + low) / 2 / view
        if a.preview:
            frames = [frames[i * steps // 8] for i in ((0, 2, 4, 11, 14) if has_attack else (0, 2, 4, 6))]
            dirs = [0, 1, 3, 6]
        cols, rows = len(frames), len(dirs)
        stage = Stage(r)
        for ri, d in enumerate(dirs):
            r.root.rotation_euler[2] = -d * np.pi / 4
            for ci, (p, atk) in enumerate(frames):
                pose(p, atk)
                stage.add((ci + 0.5 - cols / 2) * view, (rows / 2 - ri - origin) * view, (ri * cols + ci) * 8 * view)
        t1 = time.time()
        with turn():
            t2 = time.time()
            sheet = stage.shoot(tmp, cols, rows, cell, view, origin)
        t3 = time.time()
        for ri, d in enumerate(dirs):
            y = cell * (rows - 1 - ri)  # Blender images start at the bottom row
            for ci in range(cols):
                at = (slice(y, y + cell), slice(ci * cell, (ci + 1) * cell))
                sheet[at] = paint_shadow(sheet[at], view, origin, r.shade, -d * np.pi / 4)
        save(sheet, os.path.join(a.out, f'{eid}.png'))
        if not a.preview:
            if a.portrait_samples:
                bpy.context.scene.cycles.samples = a.portrait_samples
            r.root.rotation_euler[2] = np.deg2rad(r.portrait_yaw)
            pose(0.12, False)
            side, top, low = K.screen_bounds(r)
            pv = max(side * 2, top - low) * 1.04
            stage.add(0, (0.5 - (0.5 + (top + low) / 2 / pv)) * pv, 0)
            with turn():
                save(stage.shoot(tmp, 1, 1, r.portrait_size, pv, 0.5), os.path.join(a.out, f'{eid}_portrait.png'))
            with open(os.path.join(a.out, f'{eid}.json'), 'w') as f:
                json.dump({'cell': cell, 'scale': round(view / nominal, 3), 'walk': steps, 'attack': steps if has_attack else 0, 'dirs': DIRS, 'originY': round(origin, 4)}, f)
        print(f'[enemy] {eid} {cols * rows} frames in {time.time() - t0:.1f}s, of which posing {t1 - t0:.1f}, waiting {t2 - t1:.1f}, rendering {t3 - t2:.1f}', flush=True)


main()

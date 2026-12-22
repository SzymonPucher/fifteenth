"""Render the enemies to sprite sheets.

  blender -b --factory-startup -P render.py -- --out DIR [--only a,b] [--preview] [--samples 24]

Sheet layout: one row per facing (8, clockwise on the map from +x), columns are the walk loop then the attack loop.
Also writes <id>_portrait.png for the interface and <id>.json with the sheet's measurements."""
import argparse
import json
import os
import sys
import time

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K  # noqa: E402
from enemies import ENEMIES  # noqa: E402

# 16 columns by 8 rows of 128 px (or 256 px) keeps every sheet a power of two, so the game can mipmap it.
WALK, ATTACK, DIRS = 8, 8, 8


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--only', default='')
    ap.add_argument('--preview', action='store_true', help='two facings, four frames')
    ap.add_argument('--samples', type=int, default=24)
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
    os.makedirs(a.out, exist_ok=True)
    tmp = os.path.join(a.out, f'_tmp_{os.getpid()}.png')

    def shot():
        sc = bpy.context.scene
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp)
        w, h = im.size
        buf = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(buf)
        bpy.data.images.remove(im)
        return buf.reshape(h, w, 4)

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

    for eid in [e for e in a.only.split(',') if e] or list(ENEMIES):
        t0 = time.time()
        build, cell, nominal, has_attack = ENEMIES[eid]
        sc = K.scene_setup(cell, samples=a.samples)
        r, pose = build()
        r.merge()
        frames = [(i / WALK, False) for i in range(WALK)] + ([(i / ATTACK, True) for i in range(ATTACK)] if has_attack else [])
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
        K.frame_camera(view, origin)
        if a.preview:
            frames = [frames[i] for i in ((0, 2, 4, 11, 14) if has_attack else (0, 2, 4, 6))]
            dirs = [0, 1, 3, 6]
        sheet = np.zeros((cell * len(dirs), cell * len(frames), 4), dtype=np.float32)
        for ri, d in enumerate(dirs):
            r.root.rotation_euler[2] = -d * np.pi / 4
            for ci, (p, atk) in enumerate(frames):
                pose(p, atk)
                y = cell * (len(dirs) - 1 - ri)  # Blender images start at the bottom row
                sheet[y:y + cell, ci * cell:(ci + 1) * cell] = paint_shadow(shot(), view, origin, r.shade, -d * np.pi / 4)
        save(sheet, os.path.join(a.out, f'{eid}.png'))
        if not a.preview:
            sc.render.resolution_x = sc.render.resolution_y = 128
            r.root.rotation_euler[2] = -0.2 * np.pi
            pose(0.12, False)
            side, top, low = K.screen_bounds(r)
            pv = max(side * 2, top - low) * 1.04
            K.frame_camera(pv, 0.5 + (top + low) / 2 / pv)
            save(shot(), os.path.join(a.out, f'{eid}_portrait.png'))
            with open(os.path.join(a.out, f'{eid}.json'), 'w') as f:
                json.dump({'cell': cell, 'scale': round(view / nominal, 3), 'walk': WALK, 'attack': ATTACK if has_attack else 0, 'dirs': DIRS, 'originY': round(origin, 4)}, f)
        print(f'[enemy] {eid} {len(dirs) * len(frames)} frames in {time.time() - t0:.1f}s', flush=True)
    if os.path.exists(tmp):
        os.remove(tmp)


main()

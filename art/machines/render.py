"""Render the machines to sprite atlases.

  blender -b --factory-startup -P art/machines/render.py -- --out art/out/machines [--only a,b] [--samples 32]
  ... --still               only the platforms and portraits again, keeping the turning frames
  ... --preview FILE.png    a contact sheet of the chosen machines instead: some facings, then the firing frames

Every frame of a machine is a copy of the posed model, laid out in front of one camera, so all of them come from a
single render and are then packed. Each machine gives <id>.png (the turning top, every facing and firing frame, packed), <id>_base.png (what stands
still, one picture per road heading), <id>_portrait.png for the interface and <id>.json with the frame rectangles.
pack.py turns these into the game's files."""
import argparse
import json
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402,F401  (puts the enemies' kit on the path)
import rig as K  # noqa: E402
from models import MACHINES, build  # noqa: E402

UNIT = 32 * 2 ** 0.5   # map pixels per tile unit across the screen, at zoom 1
DENSITY = 68           # atlas pixels per tile unit: one and a half times the map's
GOOD_DENSITY = 60      # a smaller sheet is worth going down to this,
LOW_DENSITY = 52       # and staying within 1024 x 1024 to this
PAD = 4                # clear pixels between frames, so small mipmaps don't bleed
RIGHT, UP = Vector(K.RIGHT), Vector(K.UP)


class Parts:
    """The merged meshes of a model with their vertices, split into what stands still and what turns."""

    def __init__(self, m):
        m.merge()
        self.m, self.items = m, []
        for b in m.bones.values():
            top, q = False, b
            while q:
                top |= q is m.bones['top']
                q = q.parent
            for c in b.children:
                if c.type == 'MESH':
                    co = np.empty(len(c.data.vertices) * 3)
                    c.data.vertices.foreach_get('co', co)
                    self.items.append((c, top, co.reshape(-1, 3)))
                    c.hide_render = True

    def pose(self, turn, frame, base_turn=0.0):
        """Matrices of the visible parts with the top turned by `turn` of a full circle (clockwise on the map)."""
        m = self.m
        m.set_frame(*frame)
        m.bones['top'].rotation_euler[2] = -turn * math.tau
        m.bones['base'].rotation_euler[2] = -base_turn * math.tau
        bpy.context.view_layer.update()
        out = []
        for c, top, co in self.items:
            mw = c.matrix_world.copy()
            if min(abs(s) for s in mw.to_scale()) > 1e-3:
                out.append((c.data, top, mw, co))
        return out


def bounds(parts, want):
    """Screen box (left, right, top, bottom; up positive) around the ground point, in tile units."""
    box = [0.0, 0.0, 0.0, 0.0]
    first = True
    for _, top, mw, co in parts:
        if not want(top):
            continue
        a = np.array(mw)
        w = co @ a[:3, :3].T + a[:3, 3]
        u, v = w @ K.RIGHT, w @ K.UP
        b = [u.min(), u.max(), v.max(), v.min()]
        box = b if first else [min(box[0], b[0]), max(box[1], b[1]), max(box[2], b[2]), min(box[3], b[3])]
        first = False
    return None if first else box


def pack(sizes, W, H):
    """Skyline packing of (w, h) boxes into W x H; list of positions, or None when they don't fit."""
    sky = [(0, 0, W)]  # x, y, width
    pos = [None] * len(sizes)
    for i in sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0])):
        w, h = sizes[i]
        best = None
        for k in range(len(sky)):
            x, y, left, j = sky[k][0], 0, w, k
            if x + w > W:
                break
            while left > 0:
                y = max(y, sky[j][1])
                left -= sky[j][2]
                j += 1
            if y + h <= H and (best is None or (y + h, x) < best[:2]):
                best = (y + h, x, y)
        if best is None:
            return None
        top, x, y = best
        pos[i] = (x, y)
        new = []
        for sx, sy, sw in sky:
            if sx + sw <= x or sx >= x + w:
                new.append((sx, sy, sw))
                continue
            if sx < x:
                new.append((sx, sy, x - sx))
            if sx + sw > x + w:
                new.append((x + w, sy, sx + sw - x - w))
        new.append((x, top, w))
        new.sort()
        sky = []
        for s in new:
            if sky and sky[-1][1] == s[1]:
                sky[-1] = (sky[-1][0], s[1], sky[-1][2] + s[2])
            else:
                sky.append(s)
    return pos


SIZES = sorted([(w, h) for w in (128, 256, 512, 1024, 2048) for h in (128, 256, 512, 1024) if h <= w <= h * 2], key=lambda s: s[0] * s[1])


def rects(boxes, rho):
    """Pixel frames (width, height, pivot x, pivot y) around the ground point for screen boxes at a density."""
    out = []
    for l, r, t, b in boxes:
        px, py = math.ceil(-l * rho + 1.5), math.ceil(t * rho + 1.5)
        out.append((px + math.ceil(r * rho + 1.5), py + math.ceil(-b * rho + 1.5), px, py))
    return out


def layout(boxes, also):
    """The smallest sheet that holds the frames at a good density, as (density, width, height, frame rectangles).
    `also` are the platform pictures that will share the sheet."""
    for W, H in SIZES:
        for rho in range(DENSITY, (LOW_DENSITY if W * H == 1 << 20 else GOOD_DENSITY) - 1, -2):
            rs = rects(boxes, rho)
            sizes = [(w + PAD, h + PAD) for w, h, _, _ in rs + also]
            if sum(w * h for w, h in sizes) > W * H:
                continue
            pos = pack(sizes, W, H)
            if pos:
                return rho, W, H, [(x + PAD // 2, y + PAD // 2, *r) for (x, y), r in zip(pos, rs)]
    raise RuntimeError('frames do not fit')


class Stage:
    """Copies of posed models in front of a camera whose picture is the atlas."""

    def __init__(self, W, H, rho, samples):
        sc = bpy.context.scene
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.cycles.samples = samples
        cam = sc.camera
        cam.data.ortho_scale = max(W, H) / rho
        cam.data.shift_x = cam.data.shift_y = 0
        cam.data.clip_end = 9000
        self.view = cam.location.normalized()
        cam.location = self.view * 2000
        self.W, self.H, self.rho = W, H, rho
        self.col = bpy.data.collections.new('stage')
        sc.collection.children.link(self.col)
        self.levels = []  # copies on one depth level stay clear of each other's shadows

    def add(self, parts, gx, gy, show=lambda top: True, holdout=None, cast=None):
        """Put the ground point of a posed model at pixel (gx, gy) from the top left. Parts chosen by `holdout` cut
        into the picture without showing, those chosen by `cast` only throw their shadow."""
        x, y = (gx - self.W / 2) / self.rho, (self.H / 2 - gy) / self.rho
        lv = next((i for i, l in enumerate(self.levels) if all(math.hypot(x - a, y - b) > 5 for a, b in l)), len(self.levels))
        if lv == len(self.levels):
            self.levels.append([])
        self.levels[lv].append((x, y))
        off = Matrix.Translation(RIGHT * x + UP * y - self.view * (lv * 25))
        for me, top, mw, _ in parts:
            hold = holdout is not None and holdout(top)
            shade = cast is not None and cast(top)
            if not (hold or shade or show(top)):
                continue
            o = bpy.data.objects.new('i', me)
            self.col.objects.link(o)
            o.matrix_world = off @ mw
            o.is_holdout = hold
            o.visible_camera = not shade

    def shoot(self, path):
        sc = bpy.context.scene
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)

    def clear(self):
        for o in list(self.col.objects):
            bpy.data.objects.remove(o)
        bpy.context.scene.collection.children.unlink(self.col)
        bpy.data.collections.remove(self.col)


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


SHADOW = 0.13  # how far the ground shadow spreads past the platform, in tiles


def shadow_box(pad):
    rx, ry, _ = pad
    r = (rx + ry + 2 * SHADOW) / 2 ** 0.5
    return [-r + SHADOW * 0.4, r + 0.08, r * 0.5, -r * 0.5]


def paint_shadow(px, rect, rho, pad, turn):
    """Lay a soft ground shadow under a picture (straight alpha, top row first), a little to the right, away from the light."""
    x, y, w, h, gx, gy = rect
    part = px[y:y + h, x:x + w]
    u = (np.arange(w) + 0.5 - gx)[None, :] / rho - 0.05
    n = (np.arange(h) + 0.5 - gy)[:, None] / rho / 0.5  # the ground is foreshortened by half
    ex, ey = (u + n) / 2 ** 0.5, (n - u) / 2 ** 0.5     # map axes: x to the lower right, y to the lower left
    a = turn * math.tau
    lx, ly = ex * math.cos(a) + ey * math.sin(a), -ex * math.sin(a) + ey * math.cos(a)
    rx, ry, c = pad
    qx, qy = np.abs(lx) - rx + c, np.abs(ly) - ry + c
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - c
    sa = 0.5 * np.clip(1 - (d + 0.02) / (SHADOW + 0.02), 0, 1) ** 1.4
    al = part[..., 3]
    out = al + sa * (1 - al)
    ink = np.array([0x16, 0x14, 0x1A], dtype=np.float32) / 255
    rgb = (part[..., :3] * al[..., None] + ink * (sa * (1 - al))[..., None]) / np.maximum(out, 1e-6)[..., None]
    px[y:y + h, x:x + w] = np.dstack([rgb, out])


def heading_turn(m, i):
    return i / 4 if m.headings > 1 else 0.0


def stand_in(parts):
    """A drum about the size of the turning top. It throws a faint shadow on the platform, the same for every facing."""
    co = [w @ np.array(mw)[:3, :3].T + np.array(mw)[:3, 3] for _, top, mw, w in parts if top]
    co = np.concatenate(co)
    r = float(np.percentile(np.hypot(co[:, 0], co[:, 1]), 55))
    z0, z1 = float(co[:, 2].min()) + 0.08, float(np.percentile(co[:, 2], 75)) + 0.08
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r * 0.9, radius2=r * 0.7, depth=z1 - z0)
    me = bpy.data.meshes.new('drum')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(K.mat(K.INK, alpha=0.4))
    return (me, 'drum', Matrix.Translation((0, 0, (z0 + z1) / 2)), np.zeros((1, 3)))


def render_machine(mid, out, samples, still=False):
    t0 = time.time()
    K.scene_setup(64, samples=samples)
    m = build(mid)
    P = Parts(m)
    meta = {'id': mid}
    if still:
        with open(os.path.join(out, f'{mid}.json')) as f:
            meta = json.load(f)
    # What stands still: one picture per road heading
    turns = [heading_turn(m, i) for i in range(m.headings)]
    posed = [P.pose(0, ('idle', 0.0), t) for t in turns]
    boxes = []
    for q in posed:
        b = bounds(q, lambda top: top is False)
        s = shadow_box(m.pad) if m.pad else None
        boxes.append([min(b[0], s[0]), max(b[1], s[1]), max(b[2], s[2]), min(b[3], s[3])] if b and s else b or s)
    rs = rects(boxes, DENSITY)
    W, x = max(sum(r[0] for r in rs), max(r[1] for r in rs)), 0
    H = max(r[1] for r in rs)
    st = Stage(W, H, DENSITY, samples * 2)
    base = []
    turning = m.headings == 1 and m.dirs > 1
    for q, r in zip(posed, rs):
        if turning:
            q = [p for p in q if not p[1]] + [stand_in(q)]
        st.add(q, x + r[2], r[3], show=lambda top: top is False, cast=lambda top: bool(top))
        base.append((x, 0, *r))
        x += r[0]
    path = os.path.join(out, f'{mid}_base.png')
    st.shoot(path)
    st.clear()
    px = load(path)
    if m.pad:
        for r, t in zip(base, turns):
            paint_shadow(px, r, DENSITY, m.pad, t)
        save(px, path)
    meta.update(base=base, base_density=DENSITY)
    # What turns, or moves in place
    frames = m.frames()
    dirs = m.headings if m.headings > 1 else m.dirs
    shots = [] if still else [(i / 4 if m.headings > 1 else i / dirs, f) for i in range(dirs) for f in frames]
    posed = [P.pose(t, f, t if m.headings > 1 else 0) for t, f in shots]
    boxes = [bounds(q, lambda top: top) for q in posed]
    if boxes and all(boxes):
        rho, W, H, rs = layout(boxes, [tuple(r[2:]) for r in base])
        # Render on a grid wide enough for the platforms, which cut into the picture, then pack the tops
        full = [bounds(q, lambda top: True) for q in posed]
        big = rects([[min(b[0] for b in full), max(b[1] for b in full), max(b[2] for b in full), min(b[3] for b in full)]], rho)[0]
        cols = max(1, round((len(posed) * big[1] / big[0]) ** 0.5))
        spot = [(i % cols * big[0] + big[2], i // cols * big[1] + big[3]) for i in range(len(posed))]
        st = Stage(cols * big[0], math.ceil(len(posed) / cols) * big[1], rho, samples)
        for q, (gx, gy) in zip(posed, spot):
            st.add(q, gx, gy, show=lambda top: top, holdout=lambda top: not top)
        path = os.path.join(out, f'{mid}.png')
        st.shoot(path)
        st.clear()
        src, atlas = load(path), np.zeros((H, W, 4), dtype=np.float32)
        for (gx, gy), (x, y, w, h, px, py) in zip(spot, rs):
            atlas[y:y + h, x:x + w] = src[gy - py:gy - py + h, gx - px:gx - px + w]
        save(atlas, path)
        meta.update(density=rho, size=[W, H], dirs=dirs, idle=m.idle, idle_time=m.idle_time, fire=list(m.fire), end=m.end, loop=m.loop, frames=rs)
    P.pose(0, ('fire', 0.0) if m.fire else ('idle', 0.0))
    ends = [m.bones[bone].matrix_world @ Vector(loc) for bone, loc in m.muzzles]
    meta['muzzles'] = [[round(w.x, 3), round(-w.y, 3), round(w.z, 3)] for w in ends]
    # Portrait: the whole machine at rest
    q = P.pose(m.facing, ('idle', 0.0), 0.0 if m.headings == 1 else m.facing)
    b = bounds(q, lambda top: True)
    side = max(b[1] - b[0], b[2] - b[3]) * 1.04
    rho = 128 / side
    st = Stage(128, 128, rho, samples * 2)
    st.add(q, 64 - (b[0] + b[1]) / 2 * rho, 64 + (b[2] + b[3]) / 2 * rho)
    st.shoot(os.path.join(out, f'{mid}_portrait.png'))
    st.clear()
    meta['portrait'] = [round(rho, 3), round(64 - (b[0] + b[1]) / 2 * rho, 2), round(64 + (b[2] + b[3]) / 2 * rho, 2)]
    with open(os.path.join(out, f'{mid}.json'), 'w') as f:
        json.dump(meta, f)
    n = len(meta.get('frames', []))
    print(f'[machine] {mid}: {n} frames, {meta.get("size")} at {meta.get("density")}, {time.time() - t0:.0f}s', flush=True)


def preview(ids, path, samples, rho=84, turns=(0, 0.09, 0.25, 0.41, 0.62, 0.84), fire_at=0.09):
    K.scene_setup(64, samples=samples)
    rows = []
    for mid in ids:
        m = build(mid)
        P = Parts(m)
        turned = [i / 4 for i in range(m.headings)] if m.headings > 1 else turns if m.dirs > 1 else [0]
        cells = [P.pose(t, ('idle', 0.0), t if m.headings > 1 else 0) for t in turned]
        ft = fire_at if m.dirs > 1 else 0
        cells += [P.pose(ft, ('idle', v), ft if m.headings > 1 else 0) for v in (0.25, 0.5, 0.75)[:m.idle - 1]]
        cells += [P.pose(ft, ('fire', t), ft if m.headings > 1 else 0) for t in m.fire]
        rows.append(cells)
    boxes = [[bounds(q, lambda top: True) for q in r] for r in rows]
    x, place, W, H = 0, [], 0, 0
    for r in boxes:
        x, top = 6, H + 6 + math.ceil(max(b[2] for b in r) * rho)
        for b in r:
            place.append((x - b[0] * rho, top))
            x += math.ceil((b[1] - b[0]) * rho) + 8
        W, H = max(W, x), top + math.ceil(-min(b[3] for b in r) * rho) + 6
    st = Stage(max(W, H), H, rho, samples)
    st.H = H
    for q, (x, y) in zip([q for r in rows for q in r], place):
        st.add(q, x, y)
    st.shoot(path)
    print(f'[preview] {path} {max(W, H)}x{H}', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='')
    ap.add_argument('--only', default='')
    ap.add_argument('--preview', default='')
    ap.add_argument('--still', action='store_true')
    ap.add_argument('--samples', type=int, default=32)
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
    ids = [i for i in a.only.split(',') if i] or list(MACHINES)
    if a.preview:
        preview(ids, os.path.abspath(a.preview), min(a.samples, 14))
        return
    os.makedirs(a.out, exist_ok=True)
    for mid in ids:
        render_machine(mid, os.path.abspath(a.out), a.samples, a.still)


if __name__ == "__main__":
    main()

"""Render the machines to sprite sheets.

  blender -b --factory-startup -P art/machines/render.py -- --out art/out/machines [--only a,b] [--samples 6]
  ... --facts    only the timing and muzzle numbers again, keeping the pictures

Each machine gives <id>.png, one sheet with what stands still (one picture per road heading), what it leaves on the road,
and what turns (every facing and firing frame), <id>_portrait.png for the interface, and <id>.json with where everything is. pack.py turns
these into the game's files.

The turning part is rendered over its own platform, which shows nothing but the shadow on it and hides what is behind
it, so that the two pictures laid on top of each other look like one."""
import argparse
import json
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio  # noqa: E402
from models import MACHINES, build  # noqa: E402
from parts import Parts, bounds  # noqa: E402

BEST = 112      # sheet pixels per tile at most: about what a phone shows in the closest view
PAD = 4         # clear pixels between pictures, so that small mipmaps don't bleed
PORTRAIT = 256  # width and height of the still portrait
CHUNK = 1.1e6   # pictures are rendered in pieces of about this many pixels, to stay within memory
ROUGH = 26      # pixels per tile of the first look that finds how large every picture is
DRY = bool(os.environ.get('DRY'))
SIZES = sorted([(w, h) for w in (128, 256, 512, 1024, 2048) for h in (128, 256, 512, 1024) if h <= w <= h * 2], key=lambda s: s[0] * s[1])


def need(W, H):
    """Pixels per tile that make a sheet of this size worth taking; below it the next larger one is tried."""
    return 96 if W * H < 1 << 20 else 78 if W * H == 1 << 20 else 70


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


def fit(boxes):
    """The smallest sheet that holds pictures of these sizes (in tiles) sharply enough: (pixels per tile, width, height)."""
    for W, H in SIZES:
        for rho in range(BEST, need(W, H) - 1, -2):
            sizes = [(math.ceil((r - l) * rho) + 1 + PAD, math.ceil((t - b) * rho) + 1 + PAD) for l, r, t, b in boxes]
            if sum(w * h for w, h in sizes) <= W * H and pack(sizes, W, H):
                return rho, W, H
    raise RuntimeError(f'{len(boxes)} pictures do not fit')


def cells(posed, full, rho):
    """Lay copies out on grids: yields (width, height, [(copy number, x, y of its ground point)]) piece by piece."""
    l, r, t, b = min(q[0] for q in full), max(q[1] for q in full), max(q[2] for q in full), min(q[3] for q in full)
    gx, gy = math.ceil(-l * rho) + 4, math.ceil(t * rho) + 4
    w, h = gx + math.ceil(r * rho) + 4, gy + math.ceil(-b * rho) + 4
    n = max(1, int(CHUNK / (w * h)))
    for at in range(0, len(posed), n):
        some = range(at, min(at + n, len(posed)))
        cols = max(1, round((len(some) * h / w) ** 0.5))
        yield w * cols, h * math.ceil(len(some) / cols), [(i, (k % cols) * w + gx, (k // cols) * h + gy) for k, i in enumerate(some)], (w, h, gx, gy)


def trim(alpha, least):
    """Rows and columns (top, bottom, left, right) of what is visible, or None."""
    on = alpha > least
    ys, xs = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0))
    return (ys[0], ys[-1] + 1, xs[0], xs[-1] + 1) if len(ys) else None


def turning(top):
    return bool(top)


def still(top):
    return not top


def measure(posed, full):
    """Box of every turning part with its shadow, in tiles round the ground point: left, right, top, bottom."""
    out = []
    S = studio.SS
    for W, H, spots, (w, h, gx, gy) in cells(posed, full, ROUGH):
        st = studio.Stage(W, H, ROUGH)
        for i, x, y in spots:
            st.add(posed[i], x, y, show=turning, holdout=still)
        a = st.alpha()
        st.clear()
        for i, x, y in spots:
            part = a[(y - gy) * S:(y - gy + h) * S, (x - gx) * S:(x - gx + w) * S]
            y0, y1, x0, x1 = trim(part, studio.FAINT + 0.03) or (gy * S, gy * S + 1, gx * S, gx * S + 1)
            out.append([(x0 - 1.5) / S / ROUGH - gx / ROUGH, (x1 + 1.5) / S / ROUGH - gx / ROUGH, gy / ROUGH - (y0 - 1.5) / S / ROUGH, gy / ROUGH - (y1 + 1.5) / S / ROUGH])
    return out


def stretch(a, k, H, W, gy0, gx0, gy, gx):
    """The array enlarged k times into H x W, so that (gx0, gy0) lands on (gx, gy)."""
    def axis(n, at, start, size):
        p = np.clip((np.arange(n) + 0.5 - at) / k + start - 0.5, 0, size - 1.001)
        i = p.astype(int)
        return i, (p - i).astype(np.float32)
    y, fy = axis(H, gy, gy0, a.shape[0])
    x, fx = axis(W, gx, gx0, a.shape[1])
    rows = a[y] * (1 - fy)[:, None] + a[y + 1] * fy[:, None]
    return rows[:, x] * (1 - fx) + rows[:, x + 1] * fx


GROUND = (-1.6, 2.6)  # reach of the ground that catches shadows, along both axes
SHADE = 0.72          # how dark the ground's shadow is


def ground_shadow(poses):
    """Shadow of the whole machine on the ground, the mean over the given poses: (alpha, pixels per tile, ground point)."""
    rho = 26
    a, b = GROUND
    w, h = math.ceil((b - a) * 2 ** 0.5 * rho) + 4, math.ceil((b - a) * 2 ** -0.5 * rho) + 4
    gx, gy = math.ceil(-a * 2 ** 0.5 * rho) + 2, h // 2
    cols = max(1, round((len(poses) * h / w) ** 0.5))
    st = studio.Stage(cols * w, math.ceil(len(poses) / cols) * h, rho)
    spots = [(i % cols * w, i // cols * h) for i in range(len(poses))]
    for q, (x, y) in zip(poses, spots):
        off = st.add(q, x + gx, y + gy, show=lambda top: False, cast=lambda top: True)
        st.floor(off, a, b, a, b)
    px = st.alpha(12)
    st.clear()
    S = studio.SS
    px = sum(px[y * S:(y + h) * S, x * S:(x + w) * S] for x, y in spots) / len(spots)
    for _ in range(3):  # soften what is left of the grain
        p = np.pad(px, 1, mode='edge')
        px = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * p[1:-1, 1:-1]) / 6
    return np.clip((px - 0.06) / 0.94, 0, 1) * SHADE, rho * S, gx * S, gy * S


def lay_under(px, shade):
    """The picture over a shadow of the given strength, both with straight alpha."""
    a = px[..., 3]
    out = a + shade * (1 - a)
    rgb = (px[..., :3] * a[..., None] + studio.INK * (shade * (1 - a))[..., None]) / np.maximum(out, 1e-6)[..., None]
    return np.dstack([rgb, out])


def pictures(posed, full, rho, show, holdout=None, shade=None):
    """Render copies and cut each out: list of (pixels, x and y of the ground point in it)."""
    out = [None] * len(posed)
    for W, H, spots, (w, h, gx, gy) in cells(posed, full, rho):
        st = studio.Stage(W, H, rho)
        for i, x, y in spots:
            st.add(posed[i], x, y, show=show, holdout=holdout)
        px = st.shoot()
        st.clear()
        for i, x, y in spots:
            part = px[y - gy:y - gy + h, x - gx:x - gx + w]
            if shade:
                a, k, sx, sy = shade[i]
                part = lay_under(part, stretch(a, rho / k, h, w, sy, sx, gy, gx))
            y0, y1, x0, x1 = trim(part[..., 3], 1.5 / 255) or (gy, gy + 1, gx, gx + 1)
            out[i] = part[y0:y1, x0:x1].copy(), gx - x0, gy - y0
    return out


def facts(m, P):
    """What the game needs to know besides the pictures: timing, and where shots leave from."""
    P.pose(0, ('fire', 0.0) if m.fire else ('idle', 0.0))
    ends = [m.bones[bone].matrix_world @ Vector(loc) for bone, loc in m.muzzles]
    ahead = [m.bones[bone].matrix_world.to_3x3() @ Vector((1, 0, 0)) for bone, _ in m.muzzles]
    tilt = math.asin(max(-1, min(1, ahead[0].normalized().z))) if ahead else 0
    return {'idle': m.idle, 'idleTime': m.idle_time, 'fire': list(m.fire), 'end': m.end, 'loop': m.loop,
            'muzzles': [[round(w.x, 3), round(-w.y, 3), round(w.z, 3)] for w in ends], 'flash': [*m.flash, round(tilt, 3)], 'kick': list(m.kick)}


def render_machine(mid, out, samples):
    t0 = time.time()
    studio.studio(samples)
    m = build(mid)
    P = Parts(m)
    road = m.headings > 1
    turns = m.turns or [i / m.headings for i in range(m.headings)]
    # The shadow on the ground: of one pose for what keeps its heading, the mean of several for what turns
    if road or m.dirs == 1:
        shade = [ground_shadow([P.pose(t, ('idle', 0.0), t)]) for t in turns]
    else:
        shade = [ground_shadow([P.pose(i / 6, ('idle', 0.0)) for i in range(6)])]
    stand = [P.pose(0, ('idle', 0.0), t) for t in turns]
    if m.laid_fn:  # what it leaves on the road is drawn like one more base
        stand.append([(me, False, *at) for me, top, *at in P.pose(0, ('laid', 0.0)) if top])
        shade.append(ground_shadow(stand[-1:]))
    wide = []
    for q, (a, k, gx, gy) in zip(stand, shade):
        y0, y1, x0, x1 = trim(a, 2 / 255) or (gy, gy + 1, gx, gx + 1)
        b = bounds(q, still)
        wide.append([min(b[0], (x0 - gx) / k), max(b[1], (x1 - gx) / k), max(b[2], (gy - y0) / k), min(b[3], (gy - y1) / k)])
    dirs = m.headings if road else m.dirs
    posed = [P.pose(turns[i] if road else i / dirs, f, turns[i] if road else 0) for i in range(dirs) for f in m.frames()]
    if not any(turning(top) for q in posed for _, top, *_ in q):
        posed = []
    # Frames that look the same share one picture, such as a gun at rest and at the start of its spin
    known, which, some = {}, [], []
    for q in posed:
        key = tuple((me.name, *(round(v, 4) for row in mw for v in row)) for me, top, mw, _ in q if turning(top))
        if key not in known:
            known[key] = len(some)
            some.append(q)
        which.append(known[key])
    posed = some
    full = [bounds(q, lambda top: True) for q in posed]
    boxes = measure(posed, full) if posed else []
    rho, W, H = fit(wide + boxes)
    if DRY:
        print(f'[dry] {mid}: {len(boxes)} frames, {W}x{H} at {rho}, {time.time() - t0:.0f}s', flush=True)
        return
    base = pictures(stand, wide, rho, still, shade=shade)
    tops = pictures(posed, full, rho, turning, still) if posed else []
    sizes = [(p.shape[1] + PAD, p.shape[0] + PAD) for p, _, _ in base + tops]
    W, H, pos = next((w, h, p) for w, h in SIZES if w * h >= W * H for p in [pack(sizes, w, h)] if p)
    sheet = np.zeros((H, W, 4), dtype=np.float32)
    sheet[..., :3] = studio.INK  # clear pixels are dark too, or light fringes show when the sheet is shrunk
    rects = []
    for (p, gx, gy), (x, y) in zip(base + tops, pos):
        x, y, (h, w) = x + PAD // 2, y + PAD // 2, p.shape[:2]
        solid = p[..., 3] > 0
        sheet[y:y + h, x:x + w][solid] = p[solid]
        rects += [x, y, w, h, int(gx), int(gy)]
    studio.save(sheet, os.path.join(out, f'{mid}.png'))
    # The still portrait
    q = P.pose(m.facing, m.portrait, m.facing if road else 0.0)
    b = bounds(q, lambda top: True)
    big = PORTRAIT / (max(b[1] - b[0], b[2] - b[3]) * 1.04)
    gx, gy = PORTRAIT / 2 - (b[0] + b[1]) / 2 * big, PORTRAIT / 2 + (b[2] + b[3]) / 2 * big
    st = studio.Stage(PORTRAIT, PORTRAIT, big)
    st.add(q, gx, gy)
    studio.save(st.shoot(), os.path.join(out, f'{mid}_portrait.png'))
    st.clear()
    n, b = len(base) * 6, len(turns) * 6
    frames = [v for i in which for v in rects[n + i * 6:n + i * 6 + 6]]
    k = 128 / PORTRAIT  # the game counts the portrait as 128 wide, whatever its size
    meta = {'base': rects[:b], **({'laid': rects[b:n]} if n > b else {}), 'frames': frames, 'baseDensity': rho, 'density': rho, 'dirs': dirs,
            'portrait': [round(big * k, 3), round(gx * k, 2), round(gy * k, 2)], **facts(m, P)}
    with open(os.path.join(out, f'{mid}.json'), 'w') as f:
        json.dump(meta, f)
    print(f'[machine] {mid}: {len(tops)} frames, {W}x{H} at {rho}, {sum(w * h for w, h in sizes) / W / H:.0%} full, {time.time() - t0:.0f}s', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--only', default='')
    ap.add_argument('--samples', type=int, default=6)
    ap.add_argument('--facts', action='store_true')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
    os.makedirs(a.out, exist_ok=True)
    for mid in [i for i in a.only.split(',') if i] or list(MACHINES):
        if not a.facts:
            render_machine(mid, os.path.abspath(a.out), a.samples)
            continue
        path = os.path.join(a.out, f'{mid}.json')
        with open(path) as f:
            meta = json.load(f)
        studio.studio()
        m = build(mid)
        with open(path, 'w') as f:
            json.dump({**meta, **facts(m, Parts(m))}, f)


if __name__ == '__main__':
    main()

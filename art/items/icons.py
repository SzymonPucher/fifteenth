"""Renders the item icons, sixty-four to a picture, each cut out into its own PNG.

  blender -b --factory-startup -P art/items/icons.py -- --out art/out/items [--only ITM-501,REL-crown] [--part 1/2]
  ... -- --sheet OUT.png --only noun:cannon,mortar        every variant of some kinds of part, to look at while modelling
  ... -- --sheet OUT.png --only ITM-501,ITM-502           or these items

Pictures already there are kept, so an interrupted run goes on where it stopped; pack.py makes the atlases."""
import argparse
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'machines')]
import numpy as np  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import kit  # noqa: E402
import studio  # noqa: E402
import finish  # noqa: E402
from nouns import NOUNS, TILT  # noqa: E402
from relics import RELICS  # noqa: E402

CELL, INSIDE, COLS = 128, 120, 8
AXES = Matrix((Vector(studio.RIGHT), -studio.VIEW, Vector(studio.UP))).transposed().to_4x4()


class OnBase:
    """The kit's shapes without naming a bone every time: an item is all of one piece."""

    def __init__(self, m):
        self.m, self.rnd = m, m.rnd

    def __getattr__(self, name):
        f = getattr(self.m, name)
        return lambda *a, **k: f('base', *a, **k)


def variants(specs):
    """Which build each item gets: items of one kind and finish differ first, then the kinds are spread evenly."""
    used, out = {}, {}
    for s in specs:
        n = used.setdefault(s['noun'], [])
        same = [v for f, v in n if f == (s['adj'], s.get('paint'))]
        count = [sum(1 for _, v in n if v == q) for q in range(4)]
        v = min((q for q in range(4)), key=lambda q: (same.count(q), count[q], q))
        n.append(((s['adj'], s.get('paint')), v))
        out[s['id']] = v
    return out


def turn(m, tilt, extra=0.0):
    """Lay the item as its icon shows it and make it one unit across, its middle at the origin."""
    pitch, roll, yaw = tilt
    M = np.array(kit.R(pitch, 0, 0) @ kit.R(0, roll + extra, 0) @ kit.R(0, 0, yaw))[:3, :3].astype(np.float32)
    parts = m.heap['base']
    allco = np.concatenate([p[0] for p in parts]) @ M.T
    lo, hi = allco.min(0), allco.max(0)
    mid, s = (lo + hi) / 2, 1 / max(hi[0] - lo[0], hi[2] - lo[2])
    for j, p in enumerate(parts):
        parts[j] = ((p[0] @ M.T - mid) * s, *p[1:])


def build(spec, v):
    """The meshes of one item, centred and sized for its cell."""
    rnd = random.Random(spec['id'])
    m = kit.Model(1, 1, seed=rnd.randrange(1 << 30))
    i = OnBase(m)
    if spec['slot'] == 'town':
        tilt = RELICS[spec['noun']](i) or (16, 0, -24)
        turn(m, tilt)
        k = None
    else:
        k = finish.Look(spec)
        NOUNS[spec['noun']](i, k, v)
        turn(m, TILT[spec['noun']], rnd.uniform(-5, 5))
        for e in ('bend', 'lean'):
            if e in k.extras:
                finish.warp(m, e)
        skin = finish.Skin(m)
        finish.dress(m, k, skin, rnd, k.extras)
        if spec['mk'] > 1:
            finish.marks(m, k, spec['mk'], skin)
        if spec.get('ornament'):
            finish.ornament(m, k, spec['ornament'], rnd, float(max(skin.hi[0] - skin.lo[0], skin.hi[2] - skin.lo[2])) / 2, (0, 0), spec['rarity'] == 'legendary')
    co = np.concatenate([p[0] for p in m.heap['base']])
    lo, hi = co.min(0), co.max(0)
    m.merge()
    s = 1 / max(hi[0] - lo[0], hi[2] - lo[2])
    M = AXES @ Matrix.Diagonal((s, s, s, 1)) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, 0, -(lo[2] + hi[2]) / 2))
    out = []
    for b in m.bones.values():
        for c in list(b.children):
            if c.type == 'MESH':
                c.hide_render = True
                out.append((c.data, False, M))
    return out


def shoot(cells, cols):
    rows = math.ceil(len(cells) / cols)
    st = studio.Stage(cols * CELL, rows * CELL, INSIDE)
    for n, parts in enumerate(cells):
        st.add(parts, (n % cols + 0.5) * CELL, (n // cols + 0.5) * CELL)
    px = st.shoot()
    st.clear()
    return px


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(HERE, '..', 'out', 'items'))
    ap.add_argument('--only', default='')
    ap.add_argument('--part', default='1/1')
    ap.add_argument('--sheet', default='')
    ap.add_argument('--samples', type=int, default=8)
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    specs = json.load(open(os.path.join(HERE, 'specs.json'), encoding='utf8'))
    v = variants([s for s in specs if s['slot'] != 'town'])
    if a.only.startswith('noun:'):
        adjs = list(finish.FINISH)
        todo = []
        for j, n in enumerate(a.only[5:].split(',')):
            for q in range(4):
                s = {'id': f'{n}{q}', 'slot': 'x', 'noun': n, 'adj': adjs[(j * 4 + q) % len(adjs)], 'mk': 1, 'rarity': 'rare'}
                v[s['id']] = q
                todo.append(s)
    elif a.only:
        want = a.only.split(',')
        todo = [s for s in specs if s['id'] in want or s['noun'] in want or s.get('ornament') in want or s['adj'] in want]
    else:
        todo = specs
    if not a.sheet:
        os.makedirs(a.out, exist_ok=True)
        p, n = map(int, a.part.split('/'))
        size = COLS * COLS
        todo = [s for j, s in enumerate(todo) if (j // size) % n == p - 1 and (a.only or not os.path.exists(os.path.join(a.out, s['id'] + '.png')))]
    for start in range(0, len(todo), COLS * COLS):
        part = todo[start:start + COLS * COLS]
        t0 = time.time()
        studio.studio(a.samples)
        cells = [build(s, v.get(s['id'], 0)) for s in part]
        t1 = time.time()
        px = shoot(cells, min(COLS, len(part)) if not a.sheet else COLS)
        cols = min(COLS, len(part)) if not a.sheet else COLS
        if a.sheet:
            al = px[..., 3:]
            bg = np.array([0x5c, 0x52, 0x46], dtype=np.float32) / 255
            studio.save(np.concatenate([px[..., :3] * al + bg * (1 - al), al * 0 + 1], -1), os.path.abspath(a.sheet if start == 0 else f'{start}_{a.sheet}'))
        else:
            for n, s in enumerate(part):
                y, x = n // cols * CELL, n % cols * CELL
                studio.save(px[y:y + CELL, x:x + CELL], os.path.join(os.path.abspath(a.out), s['id'] + '.png'))
        print(f'[icons] {start + len(part)}/{len(todo)} built {t1 - t0:.0f}s drawn {time.time() - t1:.0f}s', flush=True)


main()

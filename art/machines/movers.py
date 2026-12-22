"""Renders what the buildings send down the road or into the air: boulder, barrel, clockwork ram, wasp, pigeon, hound.

  blender -b --factory-startup -P art/machines/movers.py -- public/assets/movers.webp

Eight headings across (heading 0 looks along +X, as with the machines) and the frames of each thing below each other;
the ground point is at (48, 60) of a 96 pixel cell. src/render/movers.ts knows the rows."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import kit  # noqa: E402
import studio  # noqa: E402
from kit import Model  # noqa: E402
from parts import Parts  # noqa: E402
from wonders import hound, pigeon, wasp  # noqa: E402
from works import boulder, keg, ram  # noqa: E402

CELL, RHO, FOOT, DIRS = 96, 104, 60, 8


def rolling(build, r, n=4):
    m = Model(1, 1, dirs=DIRS, idle=n, seed=7)
    m.bone('roll', 'top', (0, 0, r))
    build(m)
    m.idle_fn = lambda p: m.pose('roll', (0, p * 360 / (1 if n > 3 else 6), 0))
    return m


def stone(m):
    boulder(m, 'roll', (0, 0, 0), 0.19)
    for a in (0.1, 0.45, 0.8):
        m.ball('roll', (0.15 * kit.cos(a), 0.05, 0.15 * kit.sin(a)), (0.07, 0.07, 0.07), 'rim', seg=(7, 5))


def rammer(m):
    m.bone('ram', 'top')
    ram(m, 'ram', 0.82)


def flier(fn, k, h, amp):
    m = Model(1, 1, dirs=DIRS, idle=2, seed=9)
    m.bone('body', 'top', (0, 0, h))
    fn(m, 'body', k)
    m.idle_fn = lambda p: m.pose('body', scale=(1, 1, 1 if p < 0.5 else -0.55)) if amp else None
    return m


def dog(step):
    m = Model(1, 1, dirs=DIRS, idle=1, seed=11)
    m.bone('dog', 'top')
    hound(m, 'dog', 1.0, step)
    return m


studio.studio(8)
rows = []
for m in (rolling(stone, 0.19), rolling(lambda m: keg(m, 'roll', (0, 0, 0), 0.15, 0.34), 0.15), rolling(rammer, 0.0, 1),
          flier(wasp, 1.9, 0.0, True), flier(pigeon, 1.5, 0.0, True), dog(26), dog(-26)):
    P = Parts(m)
    for f in range(m.idle):
        rows.append([P.pose(d / DIRS, ('idle', f / m.idle), 0) for d in range(DIRS)])
st = studio.Stage(DIRS * CELL, len(rows) * CELL, RHO)
for r, row in enumerate(rows):
    for d, parts in enumerate(row):
        st.add(parts, d * CELL + CELL / 2, r * CELL + FOOT)
px = st.shoot()
out = os.path.abspath(sys.argv[sys.argv.index('--') + 1])
studio.save(px, out + '.png')
sc = bpy.context.scene
sc.view_settings.view_transform = 'Standard'
s = sc.render.image_settings
s.file_format, s.color_mode, s.quality = 'WEBP', 'RGBA', 88
im = bpy.data.images.load(out + '.png')
im.save_render(out, scene=sc)
if '--keep' not in sys.argv:
    os.remove(out + '.png')
print('[movers]', px.shape[1], 'x', px.shape[0], os.path.getsize(out) // 1024, 'KB')

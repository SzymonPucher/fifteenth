"""Turn rendered sheets into the game's files: WebP sheets, WebP portraits, and their entries in public/assets/manifest.json.

  blender -b --factory-startup -P pack.py -- --src DIR --assets public/assets [--quality 84]"""
import argparse
import json
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from enemies import ENEMIES  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--src', required=True)
ap.add_argument('--assets', required=True)
ap.add_argument('--quality', type=int, default=84)
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'WEBP'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.image_settings.quality = a.quality

mpath = os.path.join(a.assets, 'manifest.json')
with open(mpath) as f:
    man = json.load(f)
sheets = man.setdefault('sheets', {})
total = 0
for eid in ENEMIES:
    src = os.path.join(a.src, f'{eid}.png')
    if not os.path.exists(src):
        print('[pack] missing', eid)
        continue
    with open(os.path.join(a.src, f'{eid}.json')) as f:
        meta = json.load(f)
    im = bpy.data.images.load(src)
    w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(px)
    alpha = px.reshape(h, w, 4)[::-1, :, 3]
    c = meta['cell']
    # Height of the figure over its ground point while walking, as a share of the cell: where the health bar goes.
    tops = [np.argmax((alpha[r * c:(r + 1) * c, k * c:(k + 1) * c] > 0.6).any(axis=1)) for r in range(meta['dirs']) for k in range(meta['walk'])]
    edge = max(alpha[::c].max(), alpha[c - 1::c].max(), alpha[:, ::c].max(), alpha[:, c - 1::c].max())
    if edge > 0.3:
        print(f'[pack] {eid} touches the edge of its cell ({edge:.2f})')
    out = os.path.join(a.assets, f'enemysheet_{eid}.webp')
    im.save_render(out, scene=sc)
    port = bpy.data.images.load(os.path.join(a.src, f'{eid}_portrait.png'))
    port.save_render(os.path.join(a.assets, f'enemy_{eid}.webp'), scene=sc)
    total += os.path.getsize(out)
    man['final'][f'enemy_{eid}'] = f'enemy_{eid}.webp'
    sheets[eid] = {'file': f'enemysheet_{eid}.webp', 'cell': c, 'walk': meta['walk'], 'attack': meta['attack'], 'dirs': meta['dirs'],
                   'scale': meta['scale'], 'originY': meta['originY'], 'top': round(float(meta['originY'] - np.median(tops) / c), 3)}
    print(f'[pack] {eid} {w}x{h} {os.path.getsize(out) // 1024} KB top {sheets[eid]["top"]}')
with open(mpath, 'w', newline='\n') as f:
    json.dump(man, f, indent=1)
    f.write('\n')
print(f'[pack] {total // 1024} KB of sheets')

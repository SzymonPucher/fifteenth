"""Turn rendered sheets into the game's files: WebP sheets, WebP portraits, and their entries in public/assets/manifest.json.

Plain Python with Pillow and numpy, no Blender: a whole town takes a few seconds.

  python art/enemies/pack.py --src art/out/sheets [--assets public/assets] [--only a,b] [--quality 74] [--alpha 60]

Without --only it packs every sheet in the source folder that is newer than the packed one."""
import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('--src', required=True)
ap.add_argument('--assets', default='public/assets')
ap.add_argument('--only', default='', help='these, instead of everyone rendered into the source folder')
# At these two a sheet weighs about half of what it does at 84 and 100, and looks the same enlarged three times.
ap.add_argument('--quality', type=int, default=74)
ap.add_argument('--alpha', type=int, default=60)
ap.add_argument('--method', type=int, choices=range(7), default=6, help='WebP encoder effort, 0 (fast) to 6 (small)')
a = ap.parse_args()


def rendered():
    for f in sorted(os.listdir(a.src)):
        eid = f[:-5]
        if f.endswith('.json') and all(os.path.exists(os.path.join(a.src, eid + end)) for end in ('.png', '_portrait.png')):
            out = os.path.join(a.assets, f'enemysheet_{eid}.webp')
            if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(os.path.join(a.src, f)):
                yield eid


def pack(eid):
    with open(os.path.join(a.src, f'{eid}.json')) as f:
        meta = json.load(f)
    im = Image.open(os.path.join(a.src, f'{eid}.png')).convert('RGBA')
    alpha = np.asarray(im)[:, :, 3] / 255
    c = meta['cell']
    # Height of the figure over its ground point while walking, as a share of the cell: where the health bar goes.
    tops = [np.argmax((alpha[r * c:(r + 1) * c, k * c:(k + 1) * c] > 0.6).any(axis=1)) for r in range(meta['dirs']) for k in range(meta['walk'])]
    edge = max(alpha[::c].max(), alpha[c - 1::c].max(), alpha[:, ::c].max(), alpha[:, c - 1::c].max())
    out = os.path.join(a.assets, f'enemysheet_{eid}.webp')
    # Keep 256 px boss cells within a 4096 px texture. Phaser numbers frames
    # left to right, then top to bottom, so walk and attack retain their indices.
    if im.width > 4096:
        assert im.width == 8192 and im.height * 2 <= 4096
        square = Image.new('RGBA', (4096, im.height * 2))
        for row in range(meta['dirs']):
            for half in range(2):
                x, y = half * 4096, row * c
                square.paste(im.crop((x, y, x + 4096, y + c)), (0, (row * 2 + half) * c))
        im = square
    im.save(out, 'WEBP', quality=a.quality, alpha_quality=a.alpha, method=a.method)
    Image.open(os.path.join(a.src, f'{eid}_portrait.png')).convert('RGBA').save(
        os.path.join(a.assets, f'enemy_{eid}.webp'), 'WEBP', quality=84, method=6)
    size = os.path.getsize(out)
    entry = {'file': f'enemysheet_{eid}.webp', 'cell': c, 'walk': meta['walk'], 'attack': meta['attack'], 'dirs': meta['dirs'],
             'scale': meta['scale'], 'originY': meta['originY'], 'top': round(float(meta['originY'] - np.median(tops) / c), 3)}
    warn = f', TOUCHES THE EDGE OF ITS CELL ({edge:.2f})' if edge > 0.3 else ''
    print(f'[pack] {eid} {size // 1024} KB top {entry["top"]}{warn}')
    return eid, entry, size


ids = a.only.split(',') if a.only else list(rendered())
with ThreadPoolExecutor(2) as pool:
    done = list(pool.map(pack, ids))
mpath = os.path.join(a.assets, 'manifest.json')
with open(mpath) as f:
    man = json.load(f)
for eid, entry, _ in done:
    man['final'][f'enemy_{eid}'] = f'enemy_{eid}.webp'
    man.setdefault('sheets', {})[eid] = entry
with open(mpath, 'w', newline='\n') as f:
    json.dump(man, f, indent=1)
    f.write('\n')
print(f'[pack] {len(done)} enemies, {sum(d[2] for d in done) // 1024} KB of sheets')

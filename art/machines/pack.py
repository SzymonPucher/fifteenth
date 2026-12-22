"""Turn rendered machines into the game's files: one WebP sheet each (platform pictures and turning frames together), the
WebP portraits, public/assets/machines.json, and the portraits' entries in public/assets/manifest.json.

  blender -b --factory-startup -P art/machines/pack.py -- --src art/out/machines --assets public/assets
      [--only cannon,mortar] [--quality 84]

Without --only every machine is packed; with it the others keep the files and entries they have."""
import argparse
import json
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import PAD, SIZES, load, pack, save  # noqa: E402
from models import MACHINES  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--assets', required=True)
    ap.add_argument('--only', default='')
    ap.add_argument('--quality', type=int, default=84)
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    st = sc.render.image_settings
    st.file_format, st.color_mode, st.quality = 'WEBP', 'RGBA', a.quality

    def webp(src, dst):
        im = bpy.data.images.load(src)
        im.save_render(dst, scene=sc)
        bpy.data.images.remove(im)
        return os.path.getsize(dst)

    jpath = os.path.join(a.assets, 'machines.json')
    known = {}
    if a.only:
        with open(jpath) as f:
            known = json.load(f)
    out, missing, kb, texels = {}, [], 0, 0
    for mid in a.only.split(',') if a.only else MACHINES:
        at = lambda ext: os.path.join(os.path.abspath(a.src), mid + ext)
        if not os.path.exists(at('.json')):
            missing.append(mid)
            continue
        with open(at('.json')) as f:
            meta = json.load(f)
        # The platform pictures join the turning frames on one sheet
        frames = meta.get('frames', [])
        pics = [(load(at('_base.png')), r) for r in meta['base']]
        if frames:
            top = load(at('.png'))
            pics += [(top, r) for r in frames]
        sizes = [(r[2] + PAD, r[3] + PAD) for _, r in pics]
        area = sum(w * h for w, h in sizes)
        W, H, pos = next((W, H, p) for W, H in SIZES if W * H >= area for p in [pack(sizes, W, H)] if p)
        if frames and W * H > meta['size'][0] * meta['size'][1]:
            print(f'[pack] {mid} grew from {meta["size"]} to {W}x{H} to hold its platform')
        sheet = np.zeros((H, W, 4), dtype=np.float32)
        rects = []
        for (src, (x, y, w, h, px, py)), (u, v) in zip(pics, pos):
            u, v = u + PAD // 2, v + PAD // 2
            sheet[v:v + h, u:u + w] = src[y:y + h, x:x + w]
            rects += [u, v, w, h, px, py]
        # Clear pixels keep the colour of the drawing next to them, or light fringes show when the sheet is shrunk
        ink = np.array([0x16, 0x14, 0x1A], dtype=np.float32) / 255
        sheet[..., :3][sheet[..., 3] < 1 / 255] = ink
        tmp = at('_sheet.png')
        save(sheet, tmp)
        size = webp(tmp, os.path.join(a.assets, f'machinesheet_{mid}.webp'))
        os.remove(tmp)
        webp(at('_portrait.png'), os.path.join(a.assets, f'machine_{mid}.webp'))
        n = len(meta['base']) * 6
        out[mid] = {'file': f'machinesheet_{mid}.webp', 'base': rects[:n], 'frames': rects[n:], 'baseDensity': meta['base_density'],
                    'density': meta.get('density', meta['base_density']), 'dirs': meta.get('dirs', 1), 'idle': meta.get('idle', 1),
                    'idleTime': meta.get('idle_time', 0), 'fire': meta.get('fire', []), 'end': meta.get('end', 0), 'loop': meta.get('loop', False),
                    'muzzles': meta.get('muzzles', []), 'portrait': meta.get('portrait', [40, 64, 100])}
        kb += size / 1024
        texels += W * H
        print(f'[pack] {mid} {W}x{H} {size // 1024} KB, {area / W / H:.0%} full')
    known.update(out)
    with open(jpath, 'w', newline='\n') as f:
        f.write('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(known[k], separators=(",", ":"))}' for k in MACHINES if k in known) + '\n}\n')
    mpath = os.path.join(a.assets, 'manifest.json')
    with open(mpath) as f:
        man = json.load(f)
    man['final'].update({f'machine_{k}': f'machine_{k}.webp' for k in out})
    with open(mpath, 'w', newline='\n') as f:
        json.dump(man, f, indent=1)
        f.write('\n')
    print(f'[pack] {len(out)} machines, {kb / 1024:.1f} MB of sheets, {texels / 1e6:.0f}M pixels' + (f'; missing {", ".join(missing)}' if missing else ''))


main()

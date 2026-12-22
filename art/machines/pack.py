"""Turn rendered machines into the game's files: a WebP sheet and portrait each, public/assets/machines.json, and the
portraits' entries in public/assets/manifest.json.

  blender -b --factory-startup -P art/machines/pack.py -- --src art/out/machines --assets public/assets
      [--only cannon,mortar] [--quality 86]

Without --only every machine is packed; with it the others keep the files and entries they have."""
import argparse
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models import MACHINES  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--assets', required=True)
    ap.add_argument('--only', default='')
    ap.add_argument('--quality', type=int, default=86)
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    st = sc.render.image_settings
    st.file_format, st.color_mode, st.quality = 'WEBP', 'RGBA', a.quality

    def webp(src, dst):
        im = bpy.data.images.load(src)
        size = im.size[0] * im.size[1]
        im.save_render(dst, scene=sc)
        bpy.data.images.remove(im)
        return size, os.path.getsize(dst)

    jpath = os.path.join(a.assets, 'machines.json')
    known = {}
    if a.only:
        with open(jpath) as f:
            known = json.load(f)
    out, missing, total, texels = {}, [], 0, 0
    for mid in a.only.split(',') if a.only else MACHINES:
        at = lambda ext: os.path.join(os.path.abspath(a.src), mid + ext)
        if not os.path.exists(at('.json')):
            missing.append(mid)
            continue
        with open(at('.json')) as f:
            meta = json.load(f)
        size, kb = webp(at('.png'), os.path.join(a.assets, f'machinesheet_{mid}.webp'))
        webp(at('_portrait.png'), os.path.join(a.assets, f'machine_{mid}.webp'))
        out[mid] = {'file': f'machinesheet_{mid}.webp', **meta}
        total += kb
        texels += size
        print(f'[pack] {mid} {kb // 1024} KB')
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
    print(f'[pack] {len(out)} machines, {total / 2 ** 20:.1f} MB of sheets, {texels / 1e6:.0f}M pixels' + (f'; missing {", ".join(missing)}' if missing else ''))


main()

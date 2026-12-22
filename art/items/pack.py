"""Packs the rendered item icons into one WebP atlas per slot and writes which item sits where, and lists the pairs of
icons that look most alike.

  blender -b --factory-startup -P art/items/pack.py -- --src art/out/items --assets public/assets [--quality 88]"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..', 'machines')]
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import studio  # noqa: E402

COLS = 16
SAME = 0.01  # icons that differ by less than this on average (of 1) count as twins; the closest pair, at 0.012, is still easy to tell apart


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--assets', required=True)
    ap.add_argument('--quality', type=int, default=88)
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
    specs = json.load(open(os.path.join(HERE, 'specs.json'), encoding='utf8'))
    missing = [s['id'] for s in specs if not os.path.exists(os.path.join(a.src, s['id'] + '.png'))]
    if missing:
        sys.exit(f'[pack] {len(missing)} icons are not rendered: {", ".join(missing[:20])}')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    st = sc.render.image_settings
    st.file_format, st.color_mode, st.quality = 'WEBP', 'RGBA', a.quality
    slots, total, twins, close = {}, 0, [], []
    for slot in dict.fromkeys(s['slot'] for s in specs):
        ids = [s['id'] for s in specs if s['slot'] == slot]
        px = [studio.load(os.path.join(os.path.abspath(a.src), i + '.png')) for i in ids]
        cell = px[0].shape[0]
        rows = math.ceil(len(ids) / COLS)
        sheet = np.zeros((rows * cell, COLS * cell, 4), dtype=np.float32)
        for n, p in enumerate(px):
            sheet[n // COLS * cell:(n // COLS + 1) * cell, n % COLS * cell:(n % COLS + 1) * cell] = p
        tmp = os.path.join(os.path.abspath(a.src), f'_{slot}_sheet')
        studio.save(sheet, tmp)
        im = bpy.data.images.load(tmp)
        dst = os.path.join(os.path.abspath(a.assets), f'items_{slot}.webp')
        im.save_render(dst, scene=sc)
        bpy.data.images.remove(im)
        os.remove(tmp)
        total += os.path.getsize(dst)
        slots[slot] = ids
        print(f'[pack] {slot}: {len(ids)} icons, {COLS * cell} x {rows * cell}, {os.path.getsize(dst) // 1024} KB')
        # Every icon against every other of its slot, small and on the game's dark ground
        small = np.stack([(p[..., :3] * p[..., 3:] + 0.25 * (1 - p[..., 3:])).reshape(cell // 4, 4, cell // 4, 4, 3).mean((1, 3)).ravel() for p in px])
        for n in range(len(ids) - 1):
            d = np.abs(small[n + 1:] - small[n]).mean(1)
            j = int(d.argmin())
            close.append((float(d[j]), ids[n], ids[n + 1 + j]))
            twins += [(ids[n], ids[n + 1 + int(q)]) for q in np.nonzero(d < SAME)[0]]
    with open(os.path.join(HERE, '..', '..', 'src', 'data', 'item-icons.json'), 'w', newline='\n') as f:
        f.write('{\n "cols": %d,\n "slots": {\n' % COLS + ',\n'.join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in slots.items()) + '\n }\n}\n')
    close.sort()
    print(f'[pack] {sum(map(len, slots.values()))} icons, {total / 2 ** 20:.1f} MB; {len(twins)} pairs look the same')
    print('[pack] most alike: ' + ', '.join(f'{b}/{c} {d:.3f}' for d, b, c in close[:16]))


main()

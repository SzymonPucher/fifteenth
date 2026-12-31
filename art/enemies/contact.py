"""Put rendered previews (or full sheets) side by side to judge them.

  python contact.py DIR OUT.png id [id ...]

Each enemy gets a row: five frames toward +x, the other facings standing and striking, and one frame at the size of the game."""
import os
import sys

from PIL import Image, ImageDraw

src, out, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
CELL, GAP = 128, 6
rows = []
for eid in ids:
    path = os.path.join(src, f'{eid}.png')
    if not os.path.exists(path):
        print('missing', path)
        continue
    sheet = Image.open(path).convert('RGBA')
    cols, dirs = sheet.width // CELL, sheet.height // CELL
    walk = [(c, 0) for c in range(min(cols, 5))]
    turned = [(0, d) for d in range(1, min(dirs, 4))] + [(min(cols, 5) - 2, d) for d in range(1, min(dirs, 4))]
    rows.append((eid, sheet, walk + turned))
W = 12 * CELL + 70
im = Image.new('RGBA', (W, max(1, len(rows)) * (CELL + GAP)), '#4a4d50')
d = ImageDraw.Draw(im)
for i, (eid, sheet, cells) in enumerate(rows):
    y = i * (CELL + GAP)
    d.rectangle((0, y, W, y + CELL), fill=('#4a5a63', '#4a3a33', '#35323d')[i % 3])
    for k, (c, r) in enumerate(cells):
        im.alpha_composite(sheet.crop((c * CELL, r * CELL, (c + 1) * CELL, (r + 1) * CELL)), (k * CELL, y))
    im.alpha_composite(sheet.crop((0, 0, CELL, CELL)).resize((64, 64), Image.LANCZOS), (W - 68, y + 32))
    d.text((4, y + 2), eid, fill='#ffffff')
im.convert('RGB').save(out)
print(out, im.size)

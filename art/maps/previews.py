"""Small pictures of the towns for the knowledge base: the full ones weigh about 2 MB each.

  python art/maps/previews.py

Run it again after a map picture changes. Reads and writes public/assets/maps.
"""
from pathlib import Path

from PIL import Image

MAPS = Path(__file__).resolve().parents[2] / 'public/assets/maps'
WIDTH = 720

for src in sorted(MAPS.glob('*.png')):
    im = Image.open(src).convert('RGBA')
    im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 24 else 0).getbbox())
    im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
    out = src.with_name(f'{src.stem}_small.webp')
    im.save(out, 'WEBP', quality=80, method=6)
    print(out.name, im.size, out.stat().st_size // 1024, 'KB')

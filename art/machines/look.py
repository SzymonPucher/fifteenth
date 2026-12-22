"""Quick look at one or more machines while modelling them:

  blender -b --factory-startup -P art/machines/look.py -- OUT.png guns:cannon/cannon[,...] [turns] [pixels per tile] [frames]

Turns are in full circles. Frames are idle, laid (what it leaves on the road) or fire:SECONDS, with commas between."""
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa
import studio
from parts import Parts, bounds
import importlib, math
a = sys.argv[sys.argv.index('--') + 1:]
out, what = a[0], [w.split(':') for w in a[1].split(',')]
turns = [float(x) for x in a[2].split(',')] if len(a) > 2 else [0]
rho = int(a[3]) if len(a) > 3 else 160
frames = [(k, float(v or 0)) for k, _, v in (f.partition(':') for f in (a[4] if len(a) > 4 else 'idle').split(','))]
studio.studio(int(os.environ.get('SPP', 12)))
cells = []
for mod, mid in what:
    fam = mid.split('/')
    m = getattr(importlib.import_module(mod), fam[0])(fam[-1])
    t0 = time.time(); P = Parts(m)
    print('tris', sum(len(c.data.polygons) for c, _, _ in P.items), f'{time.time() - t0:.1f}s')
    for t in turns:
        for f in frames:
            q = [i for i in P.pose(t, f, t if m.headings > 1 else 0) if i[1] or f[0] != 'laid']
            cells.append((q, bounds(q, lambda top: True)))
x, spots = 8, []
top = max(b[2] for _, b in cells) * rho + 8
for q, b in cells:
    spots.append((round(x - b[0] * rho), round(top)))
    x += math.ceil((b[1] - b[0]) * rho) + 14
H = math.ceil(top - min(b[3] for _, b in cells) * rho) + 8
st = studio.Stage(math.ceil(x), H, rho)
for (q, _), (gx, gy) in zip(cells, spots):
    st.add(q, gx, gy)
t0 = time.time()
px = st.shoot()
bg = studio.np.array([0x5c, 0x62, 0x58], dtype='f') / 255
al = px[..., 3:]
studio.save(studio.np.concatenate([px[..., :3] * al + bg * (1 - al), al * 0 + 1], -1), os.path.abspath(out))
print(f'[look] {out} {x}x{H} {time.time() - t0:.1f}s')

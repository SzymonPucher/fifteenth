"""Finishes: how an item's adjective or its named look shows. Paints, wear, small additions and the big ornaments.

Everything here works on a finished item in icon space (x right, z up, -y toward the viewer), about one unit across."""
import math
import random
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'machines'))
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import kit  # noqa: E402
from kit import X, Y, Z, cos, sin  # noqa: E402

NX, NY = (-1, 0, 0), (0, -1, 0)

# adjective: main paint, trim, dark metal, wood or leather, light, additions
FINISH = {
    # common
    'Rusty': ('rust', 'pot', 'pot', 'timber', '#ff9a4a', ['blots:#7a3b1c']),
    'Patched': ('plate', 'leather', 'dark', 'timber', '#ffb45c', ['patches']),
    'Loose': ('iron', 'steel', 'dark', 'wood', '#ffb45c', ['spring']),
    'Worn': ('pot', 'leather', 'dark', 'leather', '#e8a860', ['wrap']),
    'Plain': ('iron', 'iron', 'dark', 'wood', '#ffc27a', []),
    'Dented': ('steel', 'dark', 'dark', 'timber', '#ffb45c', ['dents']),
    'Cheap': ('pale', 'rope', 'pot', 'pale', '#ffd08a', ['rope']),
    'Spare': ('olive', 'dark', 'dark', 'wood', '#ffc27a', ['tag:#e4d6b2']),
    'Sooty': ('soot', 'pot', 'soot', 'oak', '#ff7a2a', ['smoke']),
    'Bent': ('steel', 'pot', 'dark', 'wood', '#ffb45c', ['bend']),
    'Chipped': ('lead', 'plate', 'dark', 'pale', '#ffc27a', ['chips']),
    'Borrowed': ('sea', 'iron', 'dark', 'wood', '#ffc27a', ['tag:#c4402f']),
    'Crooked': ('timber', 'rust', 'pot', 'timber', '#ffb45c', ['lean']),
    'Salvaged': ('verdigris', 'rope', 'rust', 'oak', '#ffc27a', ['net']),
    'Tarnished': ('patina', 'bronze', 'dark', 'oak', '#e8c86a', ['blots:#2f4238']),
    'Mossy': ('block', 'iron', 'pot', 'oak', '#c8e08a', ['moss']),
    # uncommon
    'Reinforced': ('plate', 'steel', 'dark', 'oak', '#ffc27a', ['studs']),
    'Balanced': ('blued', 'brass', 'dark', 'wood', '#ffd27a', ['weights']),
    'Tuned': ('copper', 'brass', 'dark', 'wood', '#ffb45c', ['dial']),
    'Polished': ('brass', 'gold', 'bronze', 'wood', '#ffe08a', ['glint']),
    'Sharpened': ('steel', 'red', 'dark', 'leather', '#ff8a5c', ['spikes:steel']),
    'Braced': ('timber', 'iron', 'dark', 'wood', '#ffc27a', ['brace']),
    'Greased': ('dark', 'yellow', 'pot', 'oak', '#ffc84a', ['drips:#d8a93a']),
    'Riveted': ('red', 'dark', 'iron', 'oak', '#ffb45c', ['studs']),
    'Tempered': ('blued', 'steel', 'dark', 'oak', '#8ec8ff', ['bands:purple']),
    'Oiled': ('bronze', 'dark', 'black', 'leather', '#ffb45c', ['drips:#231b16']),
    'Fitted': ('olive', 'brass', 'dark', 'leather', '#ffd27a', ['bands:brass']),
    'Calibrated': ('white', 'red', 'steel', 'oak', '#ff8a5c', ['dial', 'ticks']),
    'Weighted': ('lead', 'brass', 'dark', 'oak', '#ffc27a', ['weights']),
    'Notched': ('teal', 'steel', 'dark', 'wood', '#9ff0d8', ['ticks']),
    # rare
    'Hardened': ('steel', 'black', 'dark', 'leather', '#ff7a4a', ['spikes:dark', 'studs']),
    'Storm-fed': ('sea', 'silver', 'dark', 'oak', '#a8e8ff', ['sparks']),
    'Silvered': ('silver', 'sea', 'steel', 'oak', '#d8f0ff', ['glint']),
    'Deep-forged': ('black', 'copper', 'dark', 'oak', '#ff6a2a', ['seams']),
    'Quickened': ('yellow', 'red', 'dark', 'wood', '#ffe08a', ['fins']),
    'Hooked': ('iron', 'copper', 'dark', 'leather', '#ffb45c', ['hooks']),
    'Fluted': ('marble', 'gold', 'bronze', 'wood', '#ffe8b0', ['bands:gold']),
    'Rimebound': ('rime', 'silver', 'steel', 'timber', '#bff0ff', ['icicles']),
    'Ashen': ('soot', 'red', 'dark', 'oak', '#ff6a2a', ['embers']),
    'Tidewashed': ('teal', 'verdigris', 'rust', 'timber', '#8ff0e0', ['barnacles']),
    'Rootbound': ('oak', 'moss', 'pot', 'timber', '#c8f08a', ['roots']),
    "Clockmaker's": ('brass', 'steel', 'bronze', 'wood', '#ffe08a', ['cogs']),
    'Gloaming': ('purple', 'black', 'dark', 'oak', '#c79aff', ['shards']),
    'Gilded': ('gold', 'red', 'bronze', 'oak', '#fff0b0', ['gems']),
    'Blackened': ('black', 'gold', 'dark', 'oak', '#ff8a5c', ['studs', 'glint']),
    'Stormglass': ('glass', 'silver', 'blued', 'oak', '#8fd8ff', ['sparks']),
}
# the finishes of the named items
PAINT = {
    'teal': ('teal', 'gold', 'dark', 'wood', '#9ff0e0'), 'black': ('black', 'silver', 'dark', 'oak', '#b8a8ff'), 'silver': ('silver', 'blued', 'steel', 'oak', '#d8ecff'),
    'red': ('scarlet', 'gold', 'dark', 'oak', '#ffb03a'), 'bronze': ('bronze', 'verdigris', 'dark', 'oak', '#8ff0d0'), 'ice': ('rime', 'silver', 'steel', 'timber', '#c8f4ff'),
    'violet': ('purple', 'gold', 'black', 'oak', '#d09aff'), 'iron': ('dark', 'red', 'iron', 'leather', '#ff6a4a'), 'gold': ('gold', 'scarlet', 'bronze', 'oak', '#fff0a8'),
    'white': ('white', 'gold', 'bronze', 'wood', '#ffeeb8'), 'brass': ('brass', 'blued', 'bronze', 'oak', '#ffe08a'), 'green': ('green', 'gold', 'dark', 'oak', '#c8ff7a'),
    'copper': ('copper', 'verdigris', 'dark', 'wood', '#ffc07a'), 'wood': ('oak', 'gold', 'bronze', 'timber', '#d8f08a'), 'sea': ('sea', 'silver', 'verdigris', 'timber', '#8fe8ff'),
    'olive': ('olive', 'copper', 'dark', 'leather', '#ffd27a'), 'leather': ('leather', 'bronze', 'dark', 'oak', '#ffb45c'), 'burlap': ('burlap', 'red', 'dark', 'oak', '#ffd27a'),
    'stone': ('block', 'gold', 'iron', 'oak', '#ffe08a'), 'steel': ('steel', 'brass', 'dark', 'oak', '#ffc84a'), 'rust': ('rust', 'steel', 'pot', 'timber', '#ff7a4a'),
}


class Look:
    def __init__(self, spec):
        row = PAINT[spec['paint']] + ([],) if spec.get('paint') else FINISH[spec['adj'] or 'Plain']
        self.a, self.b, self.c, self.w, self.g, self.extras = row
        self.w2 = 'sack' if self.w in ('wood', 'pale') else 'burlap'
        n = random.Random(spec['id'])
        # Two items of one kind and finish (Mk I and Mk II) do not get the same trim
        if spec['mk'] > 1:
            self.b = [t for t in ('brass', 'copper', 'steel', 'red', 'verdigris', 'bronze') if t != self.b and t != self.a][(spec['mk'] * 2 + n.randrange(3)) % 4]


class Skin:
    """What the viewer sees of an item: finds the surface behind a point of the icon."""

    def __init__(self, m):
        parts = m.heap['base']
        co, polys, base = [], [], 0
        for p, loops, count, *_ in parts:
            co.append(p)
            ends = np.cumsum(count)
            for a, b in zip(np.concatenate([[0], ends[:-1]]), ends):
                polys.append([int(q) + base for q in loops[a:b]])
            base += len(p)
        self.co = np.concatenate(co)
        self.tree = BVHTree.FromPolygons([tuple(map(float, c)) for c in self.co], polys)
        self.lo, self.hi = self.co.min(0), self.co.max(0)

    def at(self, x, z):
        """Point and direction of the surface at (x, z), or None beside the item."""
        p, n, _, _ = self.tree.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
        if p is None:
            return None
        return (p, n if n.y < 0 else -n)

    def spots(self, rnd, count, apart=0.16, facing=0.35):
        """Points spread over what is visible, not too near each other."""
        out = []
        for _ in range(count * 40):
            h = self.at(rnd.uniform(self.lo[0], self.hi[0]), rnd.uniform(self.lo[2], self.hi[2]))
            if h and h[1].y < -facing and all((h[0] - q[0]).length > apart for q in out):
                out.append(h)
                if len(out) == count:
                    break
        return out

    def edge(self, x, up=True):
        """Highest (or lowest) point of the item near x, as the icon shows it."""
        near = self.co[np.abs(self.co[:, 0] - x) < 0.05]
        if not len(near):
            return None
        q = near[near[:, 2].argmax() if up else near[:, 2].argmin()]
        return Vector(map(float, q))


def warp(m, kind):
    """Bend or lean the whole item, before it is dressed."""
    for j, p in enumerate(m.heap['base']):
        co = p[0]
        if kind == 'bend':
            x, z = co[:, 0].copy(), co[:, 2].copy()
            t = 1.0 * z
            co[:, 0] = x * np.cos(t * 0.9) + (z ** 2) * 0.42
            co[:, 2] = z - x * np.sin(t * 0.9) * 0.55
        else:
            co[:, 0] += co[:, 2] * 0.34
            co[:, 2] -= co[:, 0] * 0.12


def dress(m, k, skin, rnd, extras):
    """The small additions that tell finishes apart."""
    B = 'base'
    lo, hi = skin.lo, skin.hi
    for e in extras:
        name, _, arg = e.partition(':')
        if name == 'patches':
            for p, n in skin.spots(rnd, 3, 0.26, 0.6):
                s = rnd.uniform(0.09, 0.13)
                a = rnd.uniform(-25, 25)
                f = kit.frame(n, spin=a)
                m.plate(B, [(-s, -s * 0.8), (s, -s * 0.8), (s, s * 0.8), (-s, s * 0.8)], 0.02, rnd.choice(('copper', 'leather', 'steel', 'sash')), p + n * 0.012, tuple(math.degrees(v) for v in f.to_euler()))
                for sx in (-1, 1):
                    for sz in (-1, 1):
                        m.rivets(B, [p + n * 0.022 + f.to_3x3() @ Vector((sx * s * 0.75, sz * s * 0.55, 0))], 0.014, 'dark', n)
        elif name == 'blots':
            for p, n in skin.spots(rnd, 7, 0.12):
                r = rnd.uniform(0.025, 0.06)
                m.ball(B, p, (r, r, r * 0.35), arg, rot=tuple(math.degrees(v) for v in kit.frame(n).to_euler()), seg=(9, 6), pid=(1.0, 0.0, 0.0))
        elif name == 'dents':
            for p, n in skin.spots(rnd, 4, 0.2, 0.55):
                r = rnd.uniform(0.04, 0.075)
                m.turn(B, [(r, 0), (r * 0.7, 0.004)], '#3c3936', p + n * 0.003, n, 11, edge=0)
                m.turn(B, [(r * 0.6, 0), (r * 0.6, 0.002)], '#5e5a55', p + n * 0.008 + Vector((r * 0.16, 0, -r * 0.16)), n, 11, edge=0, pid=(1.0, 0.0, 0.0))
        elif name == 'spring':
            s = skin.spots(rnd, 2, 0.3)
            for p, n in s[:1]:
                q = p + Vector((0.12, -0.12, 0.2))
                m.spring(B, p, q, 0.035, 0.009, 5)
                m.ball(B, q, 0.022, 'steel')
            for p, n in s[1:]:
                m.bolt(B, p + n * 0.05, 0.05, 'steel', n + Vector((0.4, 0, 0.3)))
        elif name in ('wrap', 'rope', 'net'):
            z0 = (lo[2] + hi[2]) / 2
            n = {'wrap': 5, 'rope': 4, 'net': 7}[name]
            for j in range(n):
                dz = (j - (n - 1) / 2) * (0.05 if name != 'net' else 0.13)
                lean = 0.5 if name == 'net' else 0.12
                for s in ((1, -1) if name == 'net' else (1,)):
                    pts = []
                    for q in np.linspace(lo[0], hi[0], 26):
                        h = skin.at(q, z0 + dz + s * lean * q)
                        if h and h[1].y < -0.12:
                            pts.append(h[0] + h[1] * 0.012)
                        elif len(pts) > 2:
                            break
                        else:
                            pts = []
                    if len(pts) > 2:
                        m.tube(B, pts, 0.02 if name == 'wrap' else 0.012, 'sack' if name == 'wrap' else 'rope', 0.01, 6)
        elif name == 'tag':
            s = skin.spots(rnd, 1, 0.1, 0.2)
            if s:
                p = s[0][0]
                q = p + Vector((0.13, -0.16, -0.12))
                m.rod(B, p, q, 0.007, look='rope', seg=5)
                m.plate(B, [(-0.07, -0.17), (0.07, -0.17), (0.07, 0), (0, 0.045), (-0.07, 0)], 0.012, arg, q - Vector((0, 0, 0.03)), (90, -16, 0), edge=0.004)
                m.box(B, q + Vector((-0.02, -0.009, -0.11)), (0.08, 0.004, 0.012), '#5a4a3a', (0, -16, 0), edge=0)
                m.box(B, q + Vector((-0.03, -0.009, -0.145)), (0.06, 0.004, 0.012), '#5a4a3a', (0, -16, 0), edge=0)
        elif name == 'smoke':
            x0 = rnd.uniform(lo[0], hi[0]) * 0.4
            p = skin.edge(x0)
            for j in range(9 if p else 0):
                t = j / 8
                r = 0.035 + 0.07 * t
                m.ball(B, p + Vector((0.09 * math.sin(t * 5) + 0.12 * t, 0.06, 0.02 + 0.26 * t)), (r * 1.15, r, r), '#6b645c', seg=(12, 8), alpha=0.5 - 0.3 * t, edge=0, pid=(1.0, 0.0, 0.0))
        elif name == 'chips':
            for p, n in skin.spots(rnd, 6, 0.14):
                r = rnd.uniform(0.02, 0.05)
                m.turn(B, [(r, 0), (r * 0.5, 0.006)], '#d8d2c2', p + n * 0.002, n, rnd.choice((3, 4, 5)), edge=0, spin=rnd.uniform(0, 90))
        elif name == 'moss':
            for p, n in skin.spots(rnd, 9, 0.09, 0.1):
                r = rnd.uniform(0.035, 0.075) * (1.3 if n.z > 0.3 else 0.8)
                m.ball(B, p, (r, r, r * 0.5), 'moss', rot=tuple(math.degrees(v) for v in kit.frame(n).to_euler()), seg=(10, 6))
            for x in (-0.2, 0.16):
                p = skin.edge(x, False)
                if p:
                    m.tube(B, [p + Vector((0, -0.02, 0.05)), p + Vector((0.02, -0.02, -0.05)), p + Vector((-0.01, -0.02, -0.13))], lambda t: 0.018 - 0.012 * t, 'moss', 0.03, 6)
        elif name == 'studs':
            for p, n in skin.spots(rnd, 11, 0.12, 0.45):
                m.rivets(B, [p], 0.027, k.b, n)
        elif name == 'weights':
            for x in (lo[0] * 0.62, hi[0] * 0.62):
                p = skin.edge(x, False)
                if p:
                    q = p + Vector((0, -0.04, -0.12))
                    m.rod(B, p + Vector((0, -0.02, 0.04)), q, 0.009, look='dark', seg=5)
                    m.turn(B, [(0.035, -0.1), (0.065, -0.08), (0.05, 0.0), (0.02, 0.02)], k.b, q)
        elif name == 'dial':
            for p, n in skin.spots(rnd, 1, 0.1, 0.6):
                m.gauge(B, p, 0.1, n, k.b)
        elif name == 'ticks':
            for j in range(9):
                x = lo[0] + (hi[0] - lo[0]) * (0.18 + 0.64 * j / 8)
                h = skin.at(x, (lo[2] + hi[2]) / 2 - 0.05)
                if h:
                    m.box(B, h[0] + h[1] * 0.004, (0.014, 0.012, 0.1 if j % 2 == 0 else 0.055), '#c23a28' if j % 4 == 0 else '#2c2723', edge=0)
        elif name == 'glint':
            for p, n in skin.spots(rnd, 2, 0.35, 0.3):
                q = p + Vector((0, -0.12, 0))
                s = rnd.uniform(0.07, 0.11)
                star = [(s * (1 if j % 2 == 0 else 0.16) * cos(j / 8 + 0.25), s * (1.25 if j % 4 == 0 else 1) * (1 if j % 2 == 0 else 0.16) * sin(j / 8 + 0.25)) for j in range(8)]
                m.side(B, [(a + q.x, b + q.z) for a, b in star], q.y, 0.006, '#fffbe6', edge=0, glow=1.5)
        elif name == 'spikes':
            for p, n in skin.spots(rnd, 6, 0.2, 0.0):
                d = (n + Vector((p.x, 0, p.z)) * 1.4).normalized()
                m.turn(B, [(0.036, -0.02), (0.036, 0.0), (0, 0.14)], arg, p, d, 8)
        elif name == 'brace':
            z0 = (lo[2] + hi[2]) / 2
            y = float(lo[1]) - 0.02
            for s in (-1, 1):
                a, b = Vector((lo[0] * 0.8, y, z0 - s * (hi[2] - lo[2]) * 0.3)), Vector((hi[0] * 0.8, y, z0 + s * (hi[2] - lo[2]) * 0.3))
                m.beam(B, a, b, 0.055, 0.03, k.b, Y)
                for q in (a, b):
                    m.bolt(B, q + Vector((0, -0.016, 0)), 0.035, 'dark', NY)
        elif name == 'drips':
            for x in np.linspace(lo[0] * 0.7, hi[0] * 0.7, 6):
                p = skin.edge(float(x) + rnd.uniform(-0.03, 0.03), False)
                if p:
                    L = rnd.uniform(0.05, 0.15)
                    m.turn(B, [(0, 0.04), (0.02, 0.0), (0.016, -L), (0.028, -L - 0.03), (0, -L - 0.06)], arg, p + Vector((0, -0.01, 0)), n=10, edge=0, rough=0.15)
            for p, n in skin.spots(rnd, 4, 0.2):
                r = rnd.uniform(0.03, 0.055)
                m.ball(B, p, (r, r, r * 0.4), arg, rot=tuple(math.degrees(v) for v in kit.frame(n).to_euler()), seg=(10, 6), rough=0.15, pid=(1.0, 0.0, 0.0))
        elif name == 'bands':
            for f in (0.3, 0.7):
                z = lo[2] + (hi[2] - lo[2]) * f
                run = []
                for x in list(np.linspace(lo[0], hi[0], 40)) + [9]:
                    h = skin.at(float(x), float(z)) if x < 9 else None
                    if h and h[1].y < -0.1 and (not run or (h[0] - run[-1]).length < 0.12):
                        run.append(h[0] + h[1] * 0.01)
                    else:
                        if len(run) > 3:
                            m.tube(B, run, 0.021, arg, 0.01, 6)
                        run = []
        elif name == 'sparks':
            for j in range(3):
                x = rnd.uniform(lo[0], hi[0]) * 0.85
                p, q = skin.edge(x), skin.edge(-x * rnd.uniform(0.2, 0.9))
                if p and q and (p - q).length > 0.1:
                    m.bolt_of(B, p + Vector((0, -0.08, 0.02)), q + Vector((0, -0.08, 0.06)), 0.012, 0.075, 6, seed=j + int(x * 90), halo=k.g)
        elif name == 'seams':
            for j in range(4):
                a = skin.spots(rnd, 1, 0.1, 0.4)
                if a:
                    p = a[0][0]
                    run = [p + a[0][1] * 0.006]
                    d = rnd.uniform(0, 1)
                    for s in range(6):
                        d += rnd.uniform(-0.12, 0.12)
                        h = skin.at(run[-1].x + 0.05 * cos(d), run[-1].z + 0.05 * sin(d))
                        if not h or (h[0] - run[-1]).length > 0.12:
                            break
                        run.append(h[0] + h[1] * 0.006)
                    if len(run) > 2:
                        m.tube(B, run, lambda t: 0.014 * (1 - 0.7 * t), '#ff8a3a', 0.004, 5, glow=1.4)
        elif name == 'fins':
            for s in (-1, 1):
                p = skin.edge(s * hi[0] * 0.55)
                if p:
                    for j in range(3):
                        m.side(B, [(p.x, p.z - 0.05), (p.x - 0.05 + 0.04 * j, p.z - 0.05), (p.x - 0.22 + 0.05 * j, p.z + 0.13 - 0.02 * j), (p.x - 0.12 + 0.05 * j, p.z + 0.03)], p.y + 0.03 * j, 0.016, k.b if j % 2 else 'white')
        elif name == 'hooks':
            for s in (-1, 1):
                p = skin.edge(s * hi[0] * 0.6, False)
                if p:
                    m.tube(B, [p + Vector((0, -0.02, 0.05)), p + Vector((0, -0.02, -0.12)), p + Vector((s * 0.12, -0.02, -0.15)), p + Vector((s * 0.12, -0.02, -0.05))], lambda t: 0.024 - 0.015 * t, 'steel', 0.06, 8)
        elif name == 'icicles':
            for x in np.linspace(lo[0] * 0.85, hi[0] * 0.85, 9):
                p = skin.edge(float(x), False)
                if p:
                    L = rnd.uniform(0.08, 0.2)
                    m.rod(B, p + Vector((0, 0, 0.03)), p - Vector((0, 0, L)), 0.024, 0.001, 'ice', 7, edge=0)
            for p, n in skin.spots(rnd, 6, 0.14):
                if n.z > -0.1:
                    r = rnd.uniform(0.04, 0.075)
                    m.ball(B, p, (r, r, r * 0.4), 'frost', rot=tuple(math.degrees(v) for v in kit.frame(n).to_euler()), seg=(10, 6))
        elif name == 'embers':
            for j in range(10):
                p = Vector((rnd.uniform(lo[0], hi[0]) * 0.95, -0.35, hi[2] * rnd.uniform(0.0, 1.25)))
                m.crystal(B, p, 0.014, 0.05, '#ffb04a', 4, (0, rnd.uniform(-40, 40), 0), glow=1.5)
            for p, n in skin.spots(rnd, 4, 0.2):
                m.turn(B, [(0.04, 0), (0.02, 0.006)], '#ff6a2a', p + n * 0.003, n, 7, edge=0, glow=1.2)
        elif name == 'barnacles':
            for p, n in skin.spots(rnd, 8, 0.1, 0.2):
                r = rnd.uniform(0.028, 0.05)
                m.turn(B, [(r, -0.01), (r * 0.6, r * 0.9), (r * 0.36, r * 0.9), (r * 0.3, r * 0.4)], 'bone', p, n, 8)
            for x in (lo[0] * 0.6, hi[0] * 0.5):
                p = skin.edge(float(x), False)
                if p:
                    m.tube(B, [p + Vector((0, -0.04, 0.12)), p + Vector((0.04, -0.05, -0.02)), p + Vector((-0.03, -0.04, -0.17))], lambda t: 0.024 - 0.014 * t, 'green', 0.06, 6)
        elif name == 'roots':
            for j in range(4):
                x = lo[0] + (hi[0] - lo[0]) * (j + 0.5) / 4
                run, z = [], float(lo[2])
                x += rnd.uniform(-0.05, 0.05)
                while z < hi[2]:
                    h = skin.at(x, z)
                    if h and (not run or (h[0] - run[-1]).length < 0.2):
                        run.append(h[0] + h[1] * 0.018)
                    x += rnd.uniform(-0.06, 0.06)
                    z += 0.075
                if len(run) > 2:
                    m.tube(B, run, lambda t: 0.03 - 0.018 * t, 'timber', 0.03, 7)
                    for q in run[2::3]:
                        leaf(m, q + Vector((0, -0.02, 0)), rnd.uniform(0, 1), 0.1, 'green')
        elif name == 'cogs':
            for (p, n), r in zip(skin.spots(rnd, 2, 0.3, 0.5), (0.13, 0.09)):
                m.gear(B, p + n * 0.02, r, k.b if r > 0.1 else 'copper', n, 11, 0.022, 4)
        elif name == 'shards':
            for x in (lo[0] * 0.7, lo[0] * 0.2, hi[0] * 0.45, hi[0] * 0.8):
                p = skin.edge(float(x))
                if p:
                    m.crystal(B, p + Vector((0, -0.02, 0.0)), 0.04, rnd.uniform(0.16, 0.26), 'violet', 6, (rnd.uniform(-10, 20), float(x) * 60, 0), low=0.2)
        elif name == 'gems':
            for (p, n), c in zip(skin.spots(rnd, 4, 0.22, 0.5), ('#e2423a', '#4a9ae8', '#4ac07a', '#e2423a')):
                m.turn(B, [(0.05, 0), (0.05, 0.015)], 'gold', p, n, 12)
                m.turn(B, [(0.038, 0.0), (0.03, 0.03), (0.014, 0.038)], c, p + n * 0.012, n, 6, edge=0.004, glow=0.35, rough=0.15, pid=(0.4, 0.8, 0.8))


def leaf(m, p, a, L, look, B='base'):
    """A leaf from p in direction a (turns) of the icon."""
    d, s = (cos(a), sin(a)), (-sin(a), cos(a))
    w = L * 0.3
    pts = [(p[0] + d[0] * t * L + s[0] * q * w, p[2] + d[1] * t * L + s[1] * q * w) for t, q in ((0, 0), (0.3, -0.9), (0.65, -0.8), (1, 0), (0.65, 0.8), (0.3, 0.9))]
    m.side(B, pts, p[1], 0.014, look, edge=0.004)


def ornament(m, k, name, rnd, size, c, legendary):
    """The big sign of a named item, drawn for an item of half-width `size` around c. Legendary ones get more of it."""
    B = 'base'
    S = size
    cx, cz = c
    P = lambda x, y, z: Vector((cx + x * S, y * S, cz + z * S))
    back = 0.9
    if legendary:
        for j in range(16):  # a burst of light behind
            a = j / 16
            L = 1.42 if j % 2 == 0 else 1.18
            m.side(B, [(cx + S * 0.5 * cos(a - 0.018), cz + S * 0.5 * sin(a - 0.018)), (cx + S * L * cos(a), cz + S * L * sin(a)), (cx + S * 0.5 * cos(a + 0.018), cz + S * 0.5 * sin(a + 0.018))], 1.5 * S, 0.006, k.g, edge=0, glow=0.85, alpha=0.7)
    if name == 'wings':
        for s in (-1, 1):
            for j in range(6 if legendary else 5):
                a = 0.25 - s * (0.055 + 0.047 * j)
                L = 1.3 - 0.13 * j
                r0 = P(s * 0.35, 0.5 + 0.04 * j, -0.1)
                d, q = (cos(a), sin(a)), (-sin(a), cos(a))
                w = 0.13 * S
                m.side(B, [(r0.x + d[0] * t * S * L + q[0] * u * w, r0.z + d[1] * t * S * L + q[1] * u * w) for t, u in ((0, -0.7), (0.6, -1), (0.9, -0.7), (1.0, 0), (0.9, 0.7), (0.6, 1), (0, 0.7))], r0.y, 0.016, 'white' if (j % 2 == 0) == (k.a != 'white') else k.b)
    elif name == 'antlers':
        for s in (-1, 1):
            main = [P(s * 0.2, 0.3, 0.5), P(s * 0.5, 0.3, 0.9), P(s * 0.95, 0.25, 1.05), P(s * 1.05, 0.2, 1.45)]
            m.tube(B, main, lambda t: 0.055 * S * (1.6 - t), 'bone', 0.1)
            for a, b in ((main[1], P(s * 0.45, 0.25, 1.35)), (main[2], P(s * 1.35, 0.2, 1.0)), (P(s * 0.72, 0.28, 0.98), P(s * 0.75, 0.25, 1.4))):
                m.tube(B, [a, a.lerp(b, 0.5) + Vector((s * 0.02, 0, 0)), b], lambda t: 0.05 * S * (1.3 - t), 'bone', 0.05)
    elif name == 'horns':
        for s in (-1, 1):
            m.tube(B, [P(s * 0.45, 0.3, 0.45), P(s * 1.0, 0.25, 0.55), P(s * 1.15, 0.2, 1.05), P(s * 0.8, 0.1, 1.3)], lambda t: 0.15 * S * (1.02 - t), 'bone' if k.a != 'bone' else 'black', 0.2, 12)
            for t in (0.12, 0.26):
                q = P(s * 0.45, 0.3, 0.45).lerp(P(s * 1.0, 0.25, 0.55), t + 0.1)
                m.hoop(B, q, (s, 0, 0.2), 0.13 * S, 0.05 * S, 0.02, k.b)
    elif name == 'halo':
        m.ring(B, P(0, back, 0.1), 1.12 * S, 0.035 * S, '#ffd86a', (0, 1, 0.1), 40, glow=1.1)
        for j in range(12):
            a = j / 12
            m.crystal(B, P(1.12 * cos(a), back, 0.1 + 1.12 * sin(a)), 0.045 * S, 0.3 * S, 'gold', 4, (0, 90 - a * 360, 0), low=0.5)
    elif name == 'star':
        for q, r, look, gl in ((0.0, 1.3, k.b, 0), (0.0625, 1.02, k.g, 0.8)):
            pts = [(cx + S * (r if j % 2 == 0 else r * 0.42) * cos(j / 16 + q), cz + S * (r if j % 2 == 0 else r * 0.42) * sin(j / 16 + q)) for j in range(16)]
            m.side(B, pts, (back + q) * S, 0.03, look, glow=gl) if gl else m.side(B, pts, (back + q) * S, 0.03, look)
    elif name == 'moon':
        pts = [(1.2 * cos(j / 24 * 0.62 + 0.19 - 0.06), 1.2 * sin(j / 24 * 0.62 + 0.19 - 0.06)) for j in range(25)]
        inner = [(0.98 * cos(j / 24 * 0.52 + 0.24 - 0.06) + 0.24, 0.98 * sin(j / 24 * 0.52 + 0.24 - 0.06) + 0.1) for j in range(25)]
        poly = [(cx + S * a, cz + S * b) for a, b in pts + inner[::-1]]
        m.side(B, poly, back * S, 0.05, 'silver' if k.a != 'silver' else 'gold')
        for x, z, r in ((0.95, 0.75, 0.13), (1.08, 0.25, 0.09), (0.7, 1.08, 0.08)):
            q = P(x, 0.6, z)
            m.side(B, [(q.x + r * S * (1 if j % 2 == 0 else 0.35) * cos(j / 10 + 0.25), q.z + r * S * (1 if j % 2 == 0 else 0.35) * sin(j / 10 + 0.25)) for j in range(10)], q.y, 0.012, '#fff3b8', edge=0, glow=1.2)
    elif name == 'skull':
        q = P(0.62, -0.9, -0.62)
        r = 0.36 * S
        m.ball(B, q, (r, r * 0.95, r * 0.95), 'bone')
        m.box(B, q + Vector((-r * 0.1, -r * 0.35, -r * 0.95)), (r * 1.0, r * 0.9, r * 0.55), 'bone')
        for s in (-1, 1):
            m.ball(B, q + Vector((s * r * 0.4 - r * 0.08, -r * 0.82, -r * 0.12)), (r * 0.27, r * 0.2, r * 0.3), '#1a1412', seg=(10, 7), pid=(0.05, 0.05, 0.05))
            m.ball(B, q + Vector((s * r * 0.4 - r * 0.08, -r * 1.0, -r * 0.12)), r * 0.09, k.g, seg=(8, 6), glow=1.5)
        m.crystal(B, q + Vector((-r * 0.08, -r * 0.95, -r * 0.42)), r * 0.1, r * 0.22, '#1a1412', 3, (0, 180, 0))
        for j in range(4):
            m.box(B, q + Vector((-r * 0.45 + j * r * 0.24, -r * 0.82, -r * 1.12)), (r * 0.18, r * 0.06, r * 0.28), 'white', edge=0.004)
        for s in (-1, 1):
            m.rod(B, P(-0.8 * s, 0.7, -0.95), P(0.8 * s, 0.7, 0.95), 0.07 * S, look='bone')
            for e in (-1, 1):
                for d in (-0.07, 0.07):
                    m.ball(B, P(0.8 * s * e + d, 0.7, 0.95 * e - d * e * s), 0.095 * S, 'bone', seg=(10, 7))
    elif name == 'flames':
        for j in range(9):
            a = 0.02 + 0.46 * j / 8
            r = 0.72 + 0.1 * (j % 2)
            L = rnd.uniform(0.5, 0.85)
            p, q = P(-r * cos(a), 0.75, r * sin(a) - 0.25), P(-(r + 0.2) * cos(a), 0.75, r * sin(a) - 0.25 + L)
            m.tube(B, [p, p.lerp(q, 0.5) + Vector((0.08 * S * (-1) ** j, 0, 0)), q], lambda t: 0.19 * S * (1.0 - t) ** 0.8 + 0.002, '#ff6a24' if j % 2 else '#ff9a32', 0.2, 10, glow=1.0)
            m.tube(B, [p + Vector((0, -0.12 * S, 0)), p.lerp(q, 0.35) + Vector((0.04 * S * (-1) ** j, -0.12 * S, 0)), p.lerp(q, 0.62) + Vector((0, -0.12 * S, 0))], lambda t: 0.09 * S * (1.0 - t) + 0.002, '#ffe07a', 0.1, 8, glow=1.3)
    elif name == 'crystals':
        for j in range(9):
            a = 0.52 + 0.46 * j / 8
            m.crystal(B, P(0.78 * cos(a), 0.2 - 0.5 * (j % 2), 0.72 * sin(a)), 0.13 * S, rnd.uniform(0.55, 0.85) * S, 'violet' if j % 3 else 'ice', 6, (0, 90 - a * 360, 0), low=0.25)
    elif name == 'frost':
        for j in range(12):
            a = j / 12
            L = 1.3 if j % 2 == 0 else 0.95
            m.crystal(B, P(0.62 * L * cos(a), 0.8, 0.62 * L * sin(a)), 0.085 * S, 0.95 * S * L, 'ice', 6, (0, 90 - a * 360, 0), low=0.3)
        for x in np.linspace(-0.75, 0.75, 7):
            q = P(float(x), -0.3, -0.62 - 0.1 * abs(float(x)))
            m.rod(B, q, q - Vector((0, 0, rnd.uniform(0.25, 0.5) * S)), 0.055 * S, 0.001, 'ice', 7, edge=0)
    elif name == 'chains':
        for s in (-1, 1):
            m.chain(B, [P(-1.05 * s, 0.2, 0.75), P(-0.45 * s, -0.75, 0.3), P(0.45 * s, -0.8, -0.3), P(1.05 * s, 0.2, -0.75)], 0.22 * S, 0.04 * S, 'steel' if s > 0 else 'dark')
        m.box(B, P(0, -0.95, -0.08), (0.36 * S, 0.12 * S, 0.32 * S), k.b)
        m.ring(B, P(0, -0.95, 0.13), 0.12 * S, 0.035 * S, 'steel', Y)
        m.turn(B, [(0.05 * S, 0), (0.05 * S, 0.006)], '#1a1412', P(0, -1.02, -0.06), NY, 10, edge=0)
    elif name == 'tentacle':
        look = 'purple' if k.a != 'purple' else 'teal'
        for j, (s, z0) in enumerate(((-1, -0.9), (1, -0.95), (-1, -0.2), (1, 0.0))[:4 if legendary else 3]):
            pts = [P(s * 0.25, 0.4, -1.05), P(s * 1.05, 0.1, z0), P(s * 0.95, -0.4, z0 + 0.75), P(s * 0.45, -0.75, z0 + 0.7), P(s * 0.5, -0.8, z0 + 0.42)]
            m.tube(B, pts, lambda t: 0.15 * S * (1.05 - t) + 0.004, look, 0.22, 12)
            for t in (0.3, 0.5, 0.7, 0.9):
                q = pts[1].lerp(pts[2], t)
                m.turn(B, [(0.05 * S, 0), (0.035 * S, 0.02 * S)], 'skin', q + Vector((-s * 0.02 * S, -0.115 * S, 0)), NY, 10, edge=0.003)
    elif name == 'bells':
        for s, z in ((-1, 0.0), (1, 0.0)) + (((0, 0.75),) if legendary else ()):
            q = P(s * 0.98, -0.2, z)
            m.turn(B, [(0.04 * S, 0.3 * S), (0.13 * S, 0.24 * S), (0.17 * S, 0.02 * S), (0.27 * S, -0.16 * S), (0.25 * S, -0.18 * S)], 'gold' if k.a != 'gold' else 'bronze', q)
            m.ball(B, q - Vector((0, 0, 0.21 * S)), 0.07 * S, 'dark')
            m.ring(B, q + Vector((0, 0, 0.35 * S)), 0.07 * S, 0.022 * S, 'dark', Y)
            m.hoop(B, q + Vector((0, 0, -0.02 * S)), Z, 0.185 * S, 0.05 * S, 0.012, k.b)
        m.tube(B, [P(-0.98, 0.0, 0.42), P(-0.5, 0.5, 0.95), P(0.5, 0.5, 0.95), P(0.98, 0.0, 0.42)], 0.04 * S, 'timber', 0.25)
    elif name == 'leaf':
        for s in (-1, 1):
            m.tube(B, [P(0.0, 0.55, -1.12), P(s * 0.85, 0.55, -0.75), P(s * 1.12, 0.55, 0.1), P(s * 0.7, 0.55, 0.95)], 0.028 * S, 'timber', 0.4)
            for j in range(9):
                a = 0.75 + s * (0.045 + 0.047 * j)
                q = P(1.08 * cos(a), 0.45, 1.08 * sin(a) - 0.02)
                leaf(m, q, a + s * 0.11, 0.42 * S, 'green' if j % 2 else 'moss')
                leaf(m, q + Vector((0, 0.03, 0)), a + s * 0.32, 0.36 * S, 'moss' if j % 2 else 'green')
    elif name == 'crown':
        z0 = 0.95
        for j in range(8):
            a = j / 8 + 0.03
            x, y = 0.44 * cos(a), 0.44 * sin(a)
            m.crystal(B, P(x, y, z0 + 0.16), 0.09 * S, 0.46 * S, 'gold', 4, (0, 0, 45), low=0.45)
            m.ball(B, P(x, y, z0 + 0.43), 0.055 * S, '#e2423a' if j % 2 else '#4a9ae8', seg=(9, 6), glow=0.4)
        m.hoop(B, P(0, 0, z0), Z, 0.42 * S, 0.17 * S, 0.05 * S, 'gold')
        m.turn(B, [(0.41 * S, 0), (0.36 * S, 0.22 * S), (0.1 * S, 0.34 * S)], 'red' if k.a != 'scarlet' else 'purple', P(0, 0, z0))
    elif name == 'thorns':
        for o, r, y in ((0, 1.0, 0.5), (0.5, 1.1, -0.35)):
            pts = [P((r + 0.09 * cos(j * 0.37 + o)) * cos(j / 26), y + 0.25 * sin(j * 0.31), (r + 0.09 * cos(j * 0.37 + o)) * sin(j / 26)) for j in range(26)]
            m._sweep(B, pts, 0.05 * S, 'timber', 8, closed=True)
            for j in range(0, 26, 2):
                p = pts[j]
                d = Vector((p.x - cx, -0.15, p.z - cz)).normalized()
                m.turn(B, [(0.045 * S, 0), (0, 0.24 * S)], 'red' if k.a != 'scarlet' else 'bone', p, d if j % 4 else -d + Vector((0.4, -0.4, 0)), 7, edge=0)
    elif name == 'gears':
        for x, z, r, look, n in ((-0.68, 0.6, 0.72, 'bronze', 18), (0.72, -0.5, 0.62, 'steel', 16), (0.8, 0.72, 0.4, 'copper', 12)):
            m.gear(B, P(x, back, z), r * S, look, Y, n, 0.08 * S, 6)
    elif name == 'eye':
        q = P(0, -0.75 if legendary else 0.55, 1.0 if not legendary else 0.95)
        w = 0.62 * S
        lid = [(q.x + w * math.cos(t), q.z + w * 0.62 * math.sin(t) * abs(math.sin(t)) ** 0.25) for t in np.linspace(0, math.tau, 24, endpoint=False)]
        m.side(B, lid, q.y, 0.06, k.b)
        m.side(B, [(q.x + (a - q.x) * 0.82, q.z + (b - q.z) * 0.76) for a, b in lid], q.y - 0.03, 0.02, '#f4ecd8', edge=0)
        m.ball(B, q + Vector((0, -0.04, 0)), (w * 0.4, 0.05, w * 0.4), k.g, glow=0.9)
        m.ball(B, q + Vector((0, -0.075, 0)), (w * 0.13, 0.03, w * 0.32), '#140e14', seg=(10, 8), pid=(0.05, 0.05, 0.1))
        for j in range(7):
            a = 0.08 + 0.34 * j / 6
            m.turn(B, [(0.035 * S, 0), (0, 0.26 * S)], k.b, Vector((q.x + w * 0.96 * cos(a), q.y, q.z + w * 0.62 * sin(a))), (cos(a), 0, sin(a)), 7)
    else:
        raise KeyError(name)


def marks(m, k, n, skin):
    """Mk II and higher: that many studs on a brass plate, bottom left."""
    B = 'base'
    x0, z0, y = float(skin.lo[0]) + 0.02, float(skin.lo[2]) + 0.05, float(skin.lo[1]) - 0.05
    w = 0.09 * n + 0.05
    m.box(B, (x0 + w / 2, y, z0), (w, 0.02, 0.13), 'brass')
    for j in range(n):
        m.box(B, (x0 + 0.07 + 0.09 * j, y - 0.014, z0), (0.035, 0.012, 0.085), '#2a1f18', edge=0)

"""Modelling kit for the machines, on top of the enemies' kit (../enemies/rig.py).

One unit is one map tile and machines face +X with Z up. Parts hung on the 'base' bone stand still; parts on 'top'
turn toward the target (or, on the road, both follow the road's heading). pose(t) poses the top t seconds after a shot,
or at rest when t is None."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'enemies'))
from rig import INK, Rig  # noqa: E402,F401

SLATE9, SLATE8, SLATE7, SLATE6, SLATE4 = '#1c1f24', '#2b3037', '#434b55', '#5c6672', '#8a949e'
UMBER9, UMBER7, UMBER5, UMBER3 = '#241c17', '#4a3a2e', '#6d5645', '#947861'
PAPER, PAPERD = '#d9cfbd', '#a89e8c'
OCHRE, OCHREL, RUST, RUSTL, BLOOD = '#c9973f', '#e2bd6e', '#a5512f', '#c9744d', '#8c2f2b'
TEAL, TEALL, FROST, MOSS, VIOLET, GOLD = '#5f8f8b', '#8fb8b2', '#a9c8cc', '#6f8450', '#7d6a96', '#d8b25a'
ICE = '#bfe0e6'
STONE, STONEL, BRONZE, COPPER = '#6d695f', '#8d8878', '#a07b3c', '#c2703f'

sin = lambda p, o=0.0: math.sin((p + o) * math.tau)
cos = lambda p, o=0.0: math.cos((p + o) * math.tau)


def fall(t, T):
    """1 at the shot, easing to 0 after T seconds; 0 at rest."""
    return 0.0 if t is None or t >= T else (1 - t / T) ** 2


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def keys(t, *pts):
    """Smooth curve through (time, value) points; holds the ends."""
    if t is None or t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease((t - t0) / (t1 - t0))
    return pts[-1][1]


class Model(Rig):
    def __init__(self, w=1.0, h=1.0, *, dirs=32, fire=(), end=0.0, idle=1, idle_time=0.0, loop=False, headings=1, outline=0.034):
        super().__init__(outline)
        self.w, self.h = w, h
        self.dirs, self.fire, self.end, self.idle, self.idle_time, self.loop = dirs, tuple(fire), end, idle, idle_time, loop
        self.headings = headings
        self.muzzles = []
        self.pad = None  # ground shadow: half sizes and corner radius
        self.facing = 0.13 if headings > 1 else 0.215 if dirs > 1 else 0  # share of a full turn for the portrait
        self.pose_fn = lambda t: None
        self.idle_fn = lambda p: None
        self.bone('base')
        self.bone('top')

    # --- platforms ---------------------------------------------------------

    def ground(self, rx, ry=None, round_=0.1):
        self.pad = (rx, ry or rx, round_)

    def slab(self, color=STONE, top=STONEL, h=0.1, bolts=SLATE7, inset=0.05):
        """Bevelled stone or iron slab filling the footprint."""
        w, d = self.w - inset * 2, self.h - inset * 2
        self.box('base', (0, 0, h / 2), (w, d, h), color, bevel=0.03)
        self.box('base', (0, 0, h), (w - 0.14, d - 0.14, 0.03), top, bevel=0.012)
        if bolts:
            for x in (-1, 1):
                for y in (-1, 1):
                    self.ball('base', (x * (w / 2 - 0.06), y * (d / 2 - 0.06), h + 0.005), (0.035, 0.035, 0.028), bolts, metal=1)
        self.ground(w / 2, d / 2)
        return h + 0.015

    def deck(self, color=UMBER5, beam=UMBER7, h=0.1, n=5, inset=0.05):
        """Timber platform: planks along X on two cross beams."""
        w, d = self.w - inset * 2, self.h - inset * 2
        for x in (-1, 1):
            self.box('base', (x * (w / 2 - 0.12), 0, h * 0.35), (0.14, d, h * 0.7), beam, bevel=0.015)
        pw = d / n
        for i in range(n):
            self.box('base', (0.012 * (-1) ** i, -d / 2 + pw * (i + 0.5), h * 0.72), (w, pw * 0.9, h * 0.56), color if i % 2 else UMBER3, bevel=0.012)
        self.ground(w / 2, d / 2)
        return h

    def turntable(self, r, z, color=SLATE8, rim=OCHRE, h=0.05):
        self.lathe('base', [(r, z), (r, z + h), (r * 0.94, z + h + 0.008)], color, n=28)
        if rim:
            self.ring('base', (0, 0, z + h * 0.6), r, 0.018, rim, n=28)
        return z + h + 0.008

    # --- parts -------------------------------------------------------------

    def barrel(self, bone, prof, color, bore=None, y=0.0, z=0.0, **k):
        """Turned barrel along +X from (x, radius) pairs; the bore is a dark disc at the muzzle."""
        k.setdefault('metal', 1)
        o = self.lathe(bone, [(r, x) for x, r in prof], color, loc=(0, y, z), rot=(0, 90, 0), n=18, **k)
        if bore:
            x = prof[-1][0]
            self.cone(bone, (x - 0.01, y, z), (x + 0.008, y, z), bore, bore, INK, outline=False)
        return o

    def band(self, bone, x, r, color, t=0.02, y=0.0, z=0.0, **k):
        k.setdefault('metal', 1)
        self.ring(bone, (x, y, z), r, t, color, rot=(0, 90, 0), n=18, **k)

    def wheel(self, bone, loc, r, color=UMBER5, hub=OCHRE, spokes=6, t=0.035, w=0.05):
        """Spoked wheel with its axle along Y."""
        x, y, z = loc
        self.ring(bone, loc, r - t * 0.6, t, color, rot=(90, 0, 0), n=18)
        for i in range(spokes):
            a = i * math.tau / spokes + 0.2
            self.cone(bone, (x, y, z), (x + (r - t) * math.cos(a), y, z + (r - t) * math.sin(a)), 0.018, 0.016, UMBER3, seg=6)
        self.cone(bone, (x, y - w, z), (x, y + w, z), 0.05, 0.05, hub, metal=1)

    def cheek(self, bone, pts, y, color, t=0.06, **k):
        """Upright plate drawn in the XZ plane at a given Y."""
        self.plate(bone, pts, t, color, loc=(0, y, 0), rot=(90, 0, 0), bevel=0.012, **k)

    def rivets(self, bone, pts, r=0.018, color=OCHRE):
        for p in pts:
            self.ball(bone, p, r, color, outline=False)

    def rope(self, bone, pts, r=0.016, color=PAPERD):
        for a, b in zip(pts, pts[1:]):
            self.cone(bone, a, b, r, r, color, seg=6)

    def flash(self, name, parent, loc, size=0.3, rot=(0, 0, 0), hot='#fff0bd', mid='#ffc257', cool='#ee7d2b', petals=6):
        """Muzzle flash along +X, hidden until posed with show()."""
        b = self.bone(name, parent, loc, rot)
        s = size
        self.cone(b, (0, 0, 0), (s * 1.75, 0, 0), s * 0.36, 0.0, cool, glow=1.25, outline=False)
        self.cone(b, (0, 0, 0), (s * 1.15, 0, 0), s * 0.26, 0.0, mid, glow=1.5, outline=False)
        for i in range(petals):
            a = (i + 0.5) * math.tau / petals
            c, q = math.cos(a), math.sin(a)
            self.cone(b, (0, 0, 0), (s * 0.62, s * 0.72 * c, s * 0.72 * q), s * 0.17, 0.0, cool if i % 2 else mid, glow=1.35, outline=False)
        self.ball(b, (s * 0.12, 0, 0), s * 0.3, hot, glow=1.6, outline=False)
        self.pose(b, scale=0)
        return b

    def show(self, bone, on, spin=0.0, scale=1.0):
        self.pose(bone, (spin, 0, 0), scale=scale if on else 0)

    def muzzle(self, bone, loc):
        """A point shots leave from, given in a bone's space."""
        self.muzzles.append((bone, loc))

    # --- frames ------------------------------------------------------------

    def frames(self):
        """(kind, value) of every frame of one facing: idle loop phases, then the times after a shot."""
        return [('idle', i / self.idle) for i in range(self.idle)] + [('fire', t) for t in self.fire]

    def set_frame(self, kind, v):
        if kind == 'idle':
            self.pose_fn(None)
            self.idle_fn(v)
        else:
            self.pose_fn(v)

"""The eighteen enemies: each builder returns (rig, pose) where pose(p, attack) sets the bones for loop phase p in [0, 1).
Models face +X with Z up. Colours come from the game palette (src/ui/palette.ts)."""
import math
from rig import Rig

SLATE9, SLATE8, SLATE7, SLATE6, SLATE4 = '#1c1f24', '#252a30', '#3d444d', '#535c67', '#7e8892'
UMBER9, UMBER7, UMBER5, UMBER3 = '#241c17', '#4a3a2e', '#6d5645', '#8f7560'
PAPER, PAPERD = '#d9cfbd', '#a89e8c'
OCHRE, OCHREL, RUST, RUSTL, BLOOD = '#c9973f', '#e2bd6e', '#a5512f', '#c9744d', '#8c2f2b'
TEAL, TEALL, FROST, MOSS, VIOLET, GOLD, INK = '#5f8f8b', '#8fb8b2', '#a9c8cc', '#6f8450', '#7d6a96', '#d8b25a', '#16141a'
ORC, ORCD = '#86a35c', '#6a8447'

sin = lambda p, o=0.0: math.sin((p + o) * math.tau)
cos = lambda p, o=0.0: math.cos((p + o) * math.tau)


def swing(p):
    """Strike curve: slow wind-up to -1, fast blow to +1, then recovery."""
    if p < 0.45:
        return -math.sin(p / 0.45 * math.pi / 2)
    if p < 0.62:
        return -1 + 2 * (p - 0.45) / 0.17
    return math.cos((p - 0.62) / 0.38 * math.pi / 2)


# --- two-legged ------------------------------------------------------------

def humanoid(skin, cloth, trim, leg=0.34, torso=0.36, wide=0.17, head=0.135, arm=0.065, stoop=8, boots=UMBER9, belt=UMBER9):
    r = Rig()
    r.shadow(0.27, 0.23)
    r.bone('hip', loc=(0, 0, leg))
    r.bone('spine', 'hip', (0, 0, 0.02), (0, stoop, 0))
    for s, n in ((1, 'L'), (-1, 'R')):
        r.bone(f'leg{n}', 'hip', (0, s * wide * 0.55, 0))
        r.bone(f'shin{n}', f'leg{n}', (0, 0, -leg * 0.48))
        r.limb(f'leg{n}', (0, 0, 0), (0, 0, -leg * 0.48), wide * 0.46, wide * 0.38, cloth)
        r.limb(f'shin{n}', (0, 0, 0), (0, 0, -leg * 0.4), wide * 0.38, wide * 0.34, boots)
        r.ball(f'shin{n}', (0.04, 0, -leg * 0.44), (0.095, 0.06, 0.05), boots)
        r.bone(f'arm{n}', 'spine', (0, s * (wide + arm * 0.7), torso * 0.86), (s * -9, 0, 0))
        r.bone(f'fore{n}', f'arm{n}', (0, 0, -0.17))
        r.limb(f'arm{n}', (0, 0, 0), (0, 0, -0.17), arm, arm * 0.85, skin)
        r.limb(f'fore{n}', (0, 0, 0), (0, 0, -0.15), arm * 0.85, arm * 0.8, skin)
        r.ball(f'fore{n}', (0, 0, -0.18), arm * 1.05, skin)
        r.bone(f'hand{n}', f'fore{n}', (0, 0, -0.18))
    r.lathe('spine', [(wide * 0.8, -0.05), (wide * 0.92, 0.04), (wide * 1.05, torso * 0.6), (wide * 0.95, torso * 0.9), (wide * 0.4, torso)], cloth)
    r.lathe('spine', [(wide * 1.0, 0.0), (wide * 1.03, 0.06)], belt)
    r.box('spine', (wide * 1.02, 0, 0.03), (0.03, 0.07, 0.07), trim)
    r.bone('head', 'spine', (0.03, 0, torso + head * 0.75), (0, -stoop * 0.7, 0))
    r.ball('head', (0, 0, 0), (head, head * 0.92, head * 1.02), skin)
    return r


def eyes(r, bone, x, y, z, size, color, glow=2.0):
    for s in (1, -1):
        r.ball(bone, (x, s * y, z), size, color, glow=glow, outline=False)


def stride(r, p, legs=30, arms=26, bob=0.03, lean=0.0, sides='LR'):
    for n, o in (('L', 0), ('R', 0.5)):
        a = sin(p, o)
        r.pose(f'leg{n}', (0, -legs * a, 0))
        r.pose(f'shin{n}', (0, legs * 1.1 * max(0, cos(p, o + 0.05)), 0))
        if n in sides:
            r.pose(f'arm{n}', (0, arms * a, 0))
            r.pose(f'fore{n}', (0, -28 - 10 * a, 0))
    r.pose('hip', (0, 0, 4 * sin(p)), (0, 0, bob * abs(sin(p)) - bob * 0.6))
    r.pose('spine', (3 * sin(p), lean, -6 * sin(p)))
    r.pose('head', (0, -lean * 0.6, 4 * sin(p)))


def stand(r, p):
    r.pose('legL', (0, -20, 0)); r.pose('shinL', (0, 14, 0))
    r.pose('legR', (0, 18, 0)); r.pose('shinR', (0, 6, 0))
    r.pose('hip', loc=(0.03 * swing(p), 0, -0.015))


def orc_raider():
    r = humanoid(ORC, UMBER5, OCHRE, wide=0.18, arm=0.072, stoop=12)
    r.ball('head', (0.05, 0, -0.055), (0.1, 0.1, 0.07), ORCD)
    for s in (1, -1):
        r.cone('head', (0.13, s * 0.05, -0.05), (0.15, s * 0.055, 0.03), 0.02, 0.0, PAPER)
        r.cone('head', (0, s * 0.11, 0.01), (-0.04, s * 0.23, 0.06), 0.04, 0.0, ORC)
        r.ball('spine', (0, s * 0.21, 0.32), (0.1, 0.09, 0.08), SLATE6, metal=1)
    r.cone('head', (-0.04, 0, 0.11), (-0.11, 0, 0.24), 0.04, 0.015, UMBER9)
    r.box('head', (0.095, 0, 0.055), (0.05, 0.17, 0.035), ORCD)
    eyes(r, 'head', 0.122, 0.045, 0.025, 0.018, OCHREL)
    r.cone('handR', (-0.12, 0, 0), (0.42, 0, 0), 0.02, 0.02, UMBER3)
    r.plate('handR', [(0.24, 0.02), (0.4, 0.02), (0.47, 0.2), (0.33, 0.24), (0.2, 0.19)], 0.03, SLATE4, rot=(-90, 0, 0), metal=1)
    r.cone('spine', (0.1, 0.17, 0.3), (-0.12, -0.17, 0.06), 0.03, 0.03, RUST)

    def pose(p, attack):
        if attack:
            stand(r, p)
            k = swing(p)
            r.pose('spine', (0, 10 * k, 14 * k)); r.pose('head', (0, -8 * k, -10 * k))
            r.pose('armR', (0, -95 + 70 * k, 0)); r.pose('foreR', (0, -45 + 30 * k, 0)); r.pose('handR', (0, -10 + 35 * k, 0))
            r.pose('armL', (0, -20 - 15 * k, 0)); r.pose('foreL', (0, -50, 0))
        else:
            stride(r, p)
            r.pose('foreR', (0, -65, 0)); r.pose('handR', (0, -20 + 8 * sin(p), 0))
    return r, pose


def orc_shield():
    r = humanoid(ORCD, SLATE6, RUSTL, wide=0.21, torso=0.38, arm=0.08, stoop=8, leg=0.32)
    r.lathe('head', [(0.155, -0.01), (0.15, 0.06), (0.11, 0.13), (0.03, 0.165)], SLATE4, metal=1)
    r.ring('head', (0, 0, 0.0), 0.15, 0.018, RUST)
    r.cone('head', (0, 0, 0.15), (0, 0, 0.27), 0.03, 0.0, PAPER)
    r.ball('head', (0.06, 0, -0.07), (0.1, 0.1, 0.06), ORC)
    for s in (1, -1):
        r.cone('head', (0.14, s * 0.05, -0.06), (0.16, s * 0.055, 0.015), 0.02, 0.0, PAPER)
        r.ball('spine', (0, s * 0.25, 0.34), (0.12, 0.1, 0.09), SLATE4, metal=1)
    eyes(r, 'head', 0.14, 0.05, -0.022, 0.018, OCHREL)
    r.bone('shield', 'spine', (0.37, 0.12, 0.17), (0, 90, 0))
    r.lathe('shield', [(0.3, -0.03), (0.31, 0.0), (0.28, 0.03), (0.1, 0.06)], UMBER5)
    r.ring('shield', (0, 0, 0.0), 0.3, 0.028, SLATE4, metal=1)
    r.ball('shield', (0, 0, 0.06), (0.09, 0.09, 0.06), OCHRE, metal=1)
    for a in range(4):
        t = a * math.pi / 2 + 0.4
        r.ball('shield', (0.2 * math.cos(t), 0.2 * math.sin(t), 0.045), 0.024, SLATE4)
    r.cone('handR', (-0.08, 0, 0), (0.34, 0, 0), 0.022, 0.022, UMBER3)
    r.ball('handR', (0.37, 0, 0), 0.08, SLATE4, metal=1)
    for a in range(6):
        t = a * math.tau / 6
        r.cone('handR', (0.37, 0.06 * math.cos(t), 0.06 * math.sin(t)), (0.37, 0.125 * math.cos(t), 0.125 * math.sin(t)), 0.022, 0.0, SLATE4)

    def pose(p, attack):
        if attack:
            stand(r, p)
            k = swing(p)
            r.pose('spine', (0, 8 * k, 16 * k)); r.pose('shield', loc=(0.02 - 0.04 * k, 0, 0))
            r.pose('armR', (0, -95 + 65 * k, 0)); r.pose('foreR', (0, -45 + 30 * k, 0)); r.pose('handR', (0, 25 * k, 0))
            r.pose('armL', (0, -60, 0)); r.pose('foreL', (0, -40, 0))
        else:
            stride(r, p, legs=24, arms=16, bob=0.025, sides='R')
            r.pose('armL', (0, -60, 0)); r.pose('foreL', (0, -40, 0)); r.pose('handR', (0, -25, 0))
            r.pose('shield', loc=(0, 0, 0.012 * sin(p * 2)))
    return r, pose


def elf_skirmisher():
    skin = '#cdb79a'
    r = humanoid(skin, TEAL, OCHREL, leg=0.38, torso=0.32, wide=0.125, head=0.115, arm=0.045, stoop=18, boots=UMBER7)
    r.ball('head', (-0.025, 0, 0.02), (0.128, 0.122, 0.13), '#44706c')
    r.cone('head', (-0.09, 0, 0.07), (-0.27, 0, 0.1), 0.09, 0.0, '#44706c')
    r.ball('head', (0.035, 0, -0.012), (0.09, 0.085, 0.088), skin)
    for s in (1, -1):
        r.cone('head', (0.0, s * 0.1, 0.0), (-0.09, s * 0.26, 0.07), 0.035, 0.0, skin)
        r.plate(f'hand{"L" if s > 0 else "R"}', [(0, -0.022), (0.2, -0.018), (0.3, 0.02), (0.2, 0.025), (0, 0.022)], 0.02, FROST, rot=(90, 0, 0), metal=1)
    eyes(r, 'head', 0.118, 0.035, 0.0, 0.016, SLATE9, glow=1.0)
    r.bone('cape', 'spine', (-0.09, 0, 0.29))
    r.plate('cape', [(0, -0.12), (0.36, -0.17), (0.42, 0), (0.36, 0.17), (0, 0.12)], 0.025, '#44706c', rot=(0, 108, 0))

    def pose(p, attack):
        if attack:
            stand(r, p)
            k, j = swing(p), swing((p + 0.5) % 1)
            r.pose('spine', (0, 4, 22 * k))
            r.pose('armR', (0, -70 - 25 * k, 25 * k)); r.pose('foreR', (0, -35 + 25 * k, 0))
            r.pose('armL', (0, -70 - 25 * j, -25 * j)); r.pose('foreL', (0, -35 + 25 * j, 0))
            r.pose('cape', (0, -14 + 6 * k, 0))
        else:
            stride(r, p, legs=44, arms=44, bob=0.06, lean=8)
            r.pose('foreL', (0, -60, 0)); r.pose('foreR', (0, -60, 0))
            r.pose('cape', (4 * sin(p), 22 + 9 * sin(p * 2), 0))
    return r, pose


def corpse():
    skin = '#93a08c'
    r = humanoid(skin, '#6b6458', UMBER3, wide=0.14, arm=0.045, stoop=20, boots=skin, belt=UMBER7)
    r.ball('head', (0.05, 0, -0.07), (0.075, 0.075, 0.05), '#7c8877')
    r.ball('head', (0.105, 0, -0.055), (0.03, 0.045, 0.025), INK, outline=False)
    for s in (1, -1):
        r.ball('head', (0.108, s * 0.047, 0.02), 0.03, INK, outline=False)
    eyes(r, 'head', 0.13, 0.047, 0.02, 0.012, TEALL, glow=2.5)
    for i in range(3):
        r.path('spine', [(0.13, -0.1, 0.24 - i * 0.06), (0.17, 0, 0.23 - i * 0.06), (0.13, 0.1, 0.24 - i * 0.06)], 0.013, 0.013, PAPER)
    r.plate('spine', [(0, -0.13), (0.2, -0.15), (0.14, -0.05), (0.24, 0.02), (0.15, 0.08), (0.2, 0.15), (0, 0.13)], 0.02, '#6b6458', loc=(-0.12, 0, 0.02), rot=(0, 95, 0))
    r.cone('head', (-0.04, 0.04, 0.1), (-0.1, 0.07, 0.15), 0.03, 0.0, UMBER7)

    def pose(p, attack):
        if attack:
            stand(r, p)
            k = swing(p)
            r.pose('spine', (0, 14 * k, 0)); r.pose('head', (12, -6 * k, 0))
            for n, o in (('L', 6), ('R', -6)):
                r.pose(f'arm{n}', (0, -100 + 42 * k + o, 0)); r.pose(f'fore{n}', (0, -30 + 15 * k, 0))
        else:
            stride(r, p, legs=20, bob=0.02, sides='')
            r.pose('legR', (0, 12 - 9 * sin(p, 0.5), 0)); r.pose('shinR', (0, 14, 0))
            r.pose('spine', (9 * sin(p), 4 * sin(p * 2), 0)); r.pose('head', (16 + 6 * sin(p), 8, 0))
            r.pose('armL', (0, -88 + 7 * sin(p), 0)); r.pose('foreL', (0, -12, 0))
            r.pose('armR', (0, -70 + 8 * sin(p, 0.3), 0)); r.pose('foreR', (0, -30, 0))
    return r, pose


def iron_sentinel():
    r = Rig()
    r.shadow(0.36, 0.33)
    r.bone('hip', loc=(0, 0, 0.36))
    r.bone('spine', 'hip', (0, 0, 0.04))
    for s, n in ((1, 'L'), (-1, 'R')):
        r.bone(f'leg{n}', 'hip', (0, s * 0.15, 0))
        r.bone(f'shin{n}', f'leg{n}', (0, 0, -0.17))
        r.cone(f'leg{n}', (0, 0, 0.02), (0, 0, -0.17), 0.075, 0.07, SLATE7)
        r.ball(f'shin{n}', (0, 0, 0), 0.08, OCHRE, metal=1)
        r.cone(f'shin{n}', (0, 0, -0.02), (0, 0, -0.16), 0.09, 0.11, SLATE6, metal=1)
        r.box(f'shin{n}', (0.04, 0, -0.165), (0.27, 0.17, 0.07), SLATE7)
        r.bone(f'arm{n}', 'spine', (0, s * 0.31, 0.4), (s * -6, 0, 0))
        r.bone(f'fore{n}', f'arm{n}', (0, 0, -0.2))
        r.ball(f'arm{n}', (0, 0, 0), (0.14, 0.13, 0.14), SLATE4, metal=1)
        r.cone(f'arm{n}', (0, 0, 0), (0, 0, -0.2), 0.055, 0.055, SLATE7)
        r.cone(f'fore{n}', (0, 0, 0.02), (0, 0, -0.17), 0.08, 0.11, SLATE6, metal=1)
        r.ring(f'fore{n}', (0, 0, -0.1), 0.1, 0.018, RUST)
        r.box(f'fore{n}', (0.01, 0, -0.22), (0.17, 0.16, 0.13), SLATE4, metal=1)
    r.box('spine', (0, 0, 0.24), (0.36, 0.44, 0.46), SLATE6, bevel=0.06, metal=1)
    r.box('spine', (0.17, 0, 0.23), (0.05, 0.3, 0.28), SLATE8)
    r.bone('fire', 'spine', (0.2, 0, 0.22))
    r.box('fire', (0, 0, 0), (0.012, 0.24, 0.22), '#ff9a3c', glow=1.6, outline=False)
    r.box('fire', (0.004, 0, -0.05), (0.012, 0.2, 0.1), '#ffd98a', glow=1.8, outline=False)
    for i in range(4):
        r.box('spine', (0.215, -0.09 + i * 0.06, 0.22), (0.02, 0.018, 0.26), SLATE9, bevel=0.0, outline=False)
    for y in (-0.19, 0.19):
        for z in (0.06, 0.42):
            r.ball('spine', (0.18, y, z), 0.022, OCHRE)
    for s in (1, -1):
        r.cone('spine', (-0.13, s * 0.13, 0.4), (-0.15, s * 0.13, 0.7), 0.05, 0.045, SLATE7)
        r.ring('spine', (-0.15, s * 0.13, 0.69), 0.048, 0.016, RUST)
    r.bone('head', 'spine', (0.05, 0, 0.53))
    r.lathe('head', [(0.13, -0.05), (0.135, 0.03), (0.1, 0.1), (0.03, 0.125)], SLATE4, metal=1)
    r.box('head', (0.12, 0, 0.01), (0.04, 0.17, 0.035), '#ff9a3c', glow=2.0, bevel=0.0)

    def pose(p, attack):
        r.pose('fire', scale=(1, 1, 1 + 0.12 * sin(p * 2)))
        if attack:
            k = swing(p)
            r.pose('legL', (0, -14, 0)); r.pose('shinL', (0, 12, 0)); r.pose('legR', (0, 12, 0)); r.pose('shinR', (0, 0, 0))
            r.pose('hip', loc=(0.03 * k, 0, -0.01)); r.pose('spine', (0, 11 * k, 0))
            for n in 'LR':
                r.pose(f'arm{n}', (0, -105 + 65 * k, 0)); r.pose(f'fore{n}', (0, -35 + 20 * k, 0))
        else:
            for n, o, s in (('L', 0, 1), ('R', 0.5, -1)):
                r.pose(f'leg{n}', (0, -24 * sin(p, o), 0)); r.pose(f'shin{n}', (0, 30 * max(0, cos(p, o)) + 4, 0))
                r.pose(f'arm{n}', (0, 20 * sin(p, o), 0)); r.pose(f'fore{n}', (0, -22, 0))
            r.pose('hip', (5 * sin(p), 0, 0), (0, 0.02 * sin(p), 0.025 * abs(cos(p)) - 0.02))
            r.pose('spine', (-3 * sin(p), 3, -7 * sin(p))); r.pose('head', (0, 0, 6 * sin(p)))
    return r, pose


# --- floating --------------------------------------------------------------

def cinder_wisp():
    r = Rig(outline=0.0)
    r.shadow(0.17)
    r.bone('body', loc=(0, 0, 0.42))
    r.ball('body', (0, 0, 0), (0.2, 0.19, 0.2), '#b4431c', glow=0.9)
    r.ball('body', (0.055, -0.04, -0.01), (0.165, 0.16, 0.165), '#e8762c', glow=1.2)
    r.ball('body', (0.1, -0.07, 0.0), (0.12, 0.12, 0.115), '#ffc45e', glow=1.3)
    for s in (1, -1):
        r.ball('body', (0.2, s * 0.06, 0.02), (0.025, 0.03, 0.045), UMBER9)
    flames = []
    for i in range(7):
        a = i * math.tau / 6 if i < 6 else 0
        x, y = (0.1 * math.cos(a), 0.1 * math.sin(a)) if i < 6 else (-0.02, 0)
        n = r.bone(f'f{i}', 'body', (x, y, 0.06))
        h = 0.3 if i < 6 else 0.46
        r.cone(n, (0, 0, 0), (-0.03, 0, h), 0.095, 0.0, '#c9521f' if i % 2 else '#e8762c', glow=1.0)
        r.cone(n, (0.03, -0.02, 0), (-0.01, 0, h * 0.66), 0.06, 0.0, '#ffc45e', glow=1.2)
        flames.append(n)
    for i in range(5):
        n = r.bone(f'e{i}')
        r.ball(n, (0, 0, 0), 0.026, '#ffb04a', glow=1.6)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose('body', (0, 10 + 16 * k, 0), (0.09 * k, 0, 0.045 * sin(p)), 1 + 0.05 * sin(p * 2))
        for i, n in enumerate(flames):
            q = i * 0.37
            r.pose(n, (12 * sin(p, q), -20 + 12 * sin(p * 2, q) - 14 * k, 0), scale=(1, 1, 0.9 + 0.28 * sin(p * 2, q * 1.7)))
        for i in range(5):
            q = (p + i / 5) % 1
            a = i * 2.4
            r.pose(f'e{i}', loc=(0.24 * math.cos(a) - 0.16 * q, 0.24 * math.sin(a), 0.3 + 0.6 * q), scale=1 - q * 0.85)
    return r, pose


def hollow_choir():
    robe, robed = '#c4bcab', '#8f8778'
    r = Rig()
    r.shadow(0.22)
    r.bone('body', loc=(0, 0, 0.1))
    r.lathe('body', [(0.2, 0.0), (0.21, 0.05), (0.15, 0.3), (0.12, 0.46), (0.135, 0.55), (0.06, 0.62)], robe)
    for i in range(8):
        a = i * math.tau / 8
        r.cone('body', (0.17 * math.cos(a), 0.17 * math.sin(a), 0.05), (0.2 * math.cos(a), 0.2 * math.sin(a), -0.075), 0.055, 0.0, robe)
    r.plate('body', [(0, -0.045), (0.42, -0.06), (0.42, 0.06), (0, 0.045)], 0.02, VIOLET, loc=(0.125, 0, 0.55), rot=(0, 80, 0))
    r.bone('head', 'body', (0.02, 0, 0.7))
    r.ball('head', (-0.02, 0, 0.0), (0.15, 0.14, 0.155), robe)
    r.cone('head', (-0.08, 0, 0.08), (-0.2, 0, 0.17), 0.09, 0.0, robe)
    r.ball('head', (0.05, 0, -0.01), (0.105, 0.1, 0.12), INK)
    eyes(r, 'head', 0.145, 0.04, 0.035, 0.018, TEALL, glow=2.2)
    r.bone('mouth', 'head', (0.145, 0, -0.045))
    r.ball('mouth', (0, 0, 0), (0.014, 0.026, 0.036), TEALL, glow=1.3, outline=False)
    r.ring('head', (-0.05, 0, 0.27), 0.12, 0.013, OCHREL, rot=(0, -14, 0), glow=1.0)
    for s, n in ((1, 'L'), (-1, 'R')):
        r.bone(f'arm{n}', 'body', (0.02, s * 0.12, 0.52), (0, -58, s * -16))
        r.cone(f'arm{n}', (0, 0, 0), (0, 0, -0.25), 0.05, 0.085, robed)
        r.ball(f'arm{n}', (0, 0, -0.27), 0.036, PAPERD)

    def pose(p, attack):
        k = swing(p) if attack else 0
        o = max(0.35, sin(p)) if not attack else 1
        r.pose('body', (5 * sin(p), 6 + 12 * k, 0), (0.05 * k, 0, 0.04 * sin(p * 2) + 0.02))
        r.pose('head', (6 * sin(p), -14 * o + 8, 0)); r.pose('mouth', scale=(1, 1, 0.6 + 0.9 * o))
        for s, n in ((1, 'L'), (-1, 'R')):
            r.pose(f'arm{n}', (0, -14 * sin(p) - 40 * k, s * 10 * sin(p)))
    return r, pose


FLY = 0.62  # height of flying bodies over their shadow


def ticking_gull():
    r = Rig()
    r.shadow(0.24, 0.15)
    r.bone('body', loc=(0, 0, FLY))
    r.ball('body', (0, 0, 0), (0.25, 0.13, 0.125), PAPER)
    r.ball('body', (-0.02, 0, -0.03), (0.2, 0.115, 0.115), PAPERD)
    r.ring('body', (0.05, 0, 0), 0.128, 0.018, OCHRE, rot=(0, 90, 0), metal=1)
    r.plate('body', [(0, -0.05), (-0.2, -0.13), (-0.17, 0), (-0.2, 0.13), (0, 0.05)], 0.03, SLATE4, loc=(-0.2, 0, 0.02))
    r.bone('head', 'body', (0.23, 0, 0.09))
    r.ball('head', (0, 0, 0), (0.105, 0.09, 0.09), PAPER)
    r.cone('head', (0.08, 0, -0.01), (0.23, 0, -0.045), 0.038, 0.0, OCHRE)
    for s in (1, -1):
        r.cone('head', (0.045, s * 0.07, 0.02), (0.045, s * 0.1, 0.02), 0.036, 0.036, OCHREL)
        r.ball('head', (0.05, s * 0.105, 0.02), 0.022, INK, outline=False)
    r.bone('key', 'body', (-0.06, 0, 0.12))
    r.cone('key', (0, 0, 0), (0, 0, 0.12), 0.016, 0.016, OCHRE)
    for s in (1, -1):
        r.ring('key', (0, s * 0.055, 0.15), 0.045, 0.015, OCHRE, rot=(0, 90, 0), metal=1)
    for s, n in ((1, 'L'), (-1, 'R')):
        r.bone(f'w{n}', 'body', (0.04, s * 0.09, 0.05))
        r.bone(f'v{n}', f'w{n}', (0, s * 0.25, 0))
        r.plate(f'w{n}', [(0.1, 0), (0.1, s * 0.25), (-0.1, s * 0.25), (-0.13, 0)], 0.025, PAPER)
        r.plate(f'v{n}', [(0.1, 0), (0.03, s * 0.2), (-0.1, s * 0.33), (-0.1, s * 0.12), (-0.1, 0)], 0.022, SLATE6)
        r.cone(f'w{n}', (0.1, 0, 0), (0.1, s * 0.25, 0), 0.017, 0.017, OCHRE, metal=1)
        r.gear(f'v{n}', (0.03, 0, 0.02), 0.06, OCHRE, metal=1)

    def pose(p, attack):
        r.pose('body', (0, -4 + 3 * sin(p), 0), (0, 0, -0.04 * sin(p)))
        r.pose('head', (0, 4 - 5 * sin(p), 0)); r.pose('key', (0, 0, 180 * p))
        for s, n in ((1, 'L'), (-1, 'R')):
            r.pose(f'w{n}', (s * (8 + 34 * sin(p)), 0, 0)); r.pose(f'v{n}', (s * (-8 + 30 * sin(p, -0.16)), 0, 0))
    return r, pose


def gasmoth_shepherd():
    wing, wing2 = '#9c85bc', '#77639a'
    r = Rig()
    r.shadow(0.26, 0.2)
    r.bone('body', loc=(0, 0, FLY + 0.08), rot=(0, -28, 0))
    r.ball('body', (0.06, 0, 0.0), (0.12, 0.11, 0.11), '#a08a72')
    for i in range(4):
        r.ball('body', (-0.05 - i * 0.075, 0, -0.01 * i), (0.075, 0.095 - i * 0.014, 0.09 - i * 0.014), UMBER5 if i % 2 else UMBER3)
    r.ring('body', (0.12, 0, 0.0), 0.075, 0.045, PAPERD, rot=(0, 80, 0))
    r.bone('head', 'body', (0.2, 0, 0.03), (0, 24, 0))
    r.ball('head', (0, 0, 0), 0.085, UMBER5)
    for s in (1, -1):
        r.ball('head', (0.045, s * 0.055, 0.02), 0.036, OCHREL, glow=1.1)
        r.path('head', [(0.02, s * 0.04, 0.07), (0.09, s * 0.1, 0.18), (0.17, s * 0.17, 0.2)], 0.016, 0.008, UMBER7)
    for s, n in ((1, 'L'), (-1, 'R')):
        r.bone(f'w{n}', 'body', (0.07, s * 0.07, 0.05))
        r.bone(f'v{n}', 'body', (-0.05, s * 0.06, 0.03))
        r.plate(f'w{n}', [(0.05, 0), (0.24, s * 0.26), (0.24, s * 0.46), (0.05, s * 0.47), (-0.13, s * 0.3), (-0.08, 0)], 0.02, wing)
        r.cone(f'w{n}', (0.1, s * 0.33, 0.005), (0.1, s * 0.33, 0.022), 0.08, 0.08, OCHREL)
        r.cone(f'w{n}', (0.1, s * 0.33, 0.01), (0.1, s * 0.33, 0.03), 0.042, 0.042, INK, outline=False)
        r.plate(f'v{n}', [(0.05, 0), (0.03, s * 0.24), (-0.14, s * 0.32), (-0.27, s * 0.2), (-0.09, 0)], 0.02, wing2)
    r.bone('lamp', 'body', (0.05, 0, -0.1), (0, 28, 0))
    r.cone('lamp', (0, 0, 0.02), (0, 0, -0.14), 0.01, 0.01, UMBER7)
    r.ball('lamp', (0, 0, -0.22), (0.075, 0.075, 0.085), '#ffd98a', glow=1.35)
    r.cone('lamp', (0, 0, -0.13), (0, 0, -0.17), 0.03, 0.08, SLATE7)
    r.cone('lamp', (0, 0, -0.285), (0, 0, -0.315), 0.07, 0.05, SLATE7)
    for i in range(4):
        a = i * math.pi / 2 + 0.78
        r.cone('lamp', (0.075 * math.cos(a), 0.075 * math.sin(a), -0.16), (0.075 * math.cos(a), 0.075 * math.sin(a), -0.29), 0.009, 0.009, SLATE7)

    def pose(p, attack):
        r.pose('body', (0, 3 * sin(p), 0), (0, 0, -0.045 * sin(p)))
        r.pose('lamp', (6 * sin(p), 9 * sin(p, 0.25), 0))
        for s, n in ((1, 'L'), (-1, 'R')):
            r.pose(f'w{n}', (s * (14 + 42 * sin(p)), 0, 0)); r.pose(f'v{n}', (s * (8 + 36 * sin(p, -0.12)), 0, 0))
    return r, pose


# --- crawling --------------------------------------------------------------

def sporecap_mite():
    r = Rig()
    r.shadow(0.27)
    r.bone('body', loc=(0, 0, 0.2))
    r.ball('body', (0, 0, 0), (0.17, 0.15, 0.12), PAPERD)
    r.ball('body', (0.17, 0, 0.0), (0.115, 0.12, 0.1), PAPER)
    for s in (1, -1):
        r.ball('body', (0.262, s * 0.055, 0.03), 0.034, INK, outline=False)
        r.cone('body', (0.25, s * 0.05, -0.05), (0.33, s * 0.015, -0.08), 0.024, 0.0, UMBER7)
    r.bone('cap', 'body', (-0.05, 0, 0.09), (0, -20, 0))
    r.lathe('cap', [(0.08, -0.02), (0.235, -0.01), (0.25, 0.035), (0.215, 0.13), (0.135, 0.205), (0.035, 0.235)], RUST)
    for a, rr, z, k in ((0.3, 0.195, 0.14, 0.046), (1.5, 0.18, 0.15, 0.04), (2.7, 0.205, 0.13, 0.046), (3.9, 0.17, 0.16, 0.042), (5.1, 0.205, 0.13, 0.046), (0, 0, 0.23, 0.05), (5.8, 0.1, 0.21, 0.032)):
        r.ball('cap', (rr * math.cos(a), rr * math.sin(a), z), (k, k, k * 0.7), PAPER)
    legs = []
    for i in range(3):
        for s in (1, -1):
            n = r.bone(f'l{i}{s}', 'body', (0.09 - i * 0.09, s * 0.11, -0.02), (0, 0, s * (62 + i * 28)))
            r.path(n, [(0, 0, 0), (0.11, 0, 0.04), (0.18, 0, -0.17)], 0.026, 0.014, UMBER5)
            legs.append((n, (i + (s > 0)) % 2 * 0.5, s))

    def pose(p, attack):
        k = swing(p) if attack else 0
        for n, o, s in legs:
            q = p * (1 if attack else 1)
            r.pose(n, (0, -16 * max(0, cos(q, o)) * (not attack), -s * 24 * sin(q, o) * (not attack)))
        r.pose('body', (3 * sin(p), 14 * k, 4 * sin(p)), (0.09 * k, 0, 0.02 * abs(sin(p))))
        r.pose('cap', (-4 * sin(p), 5 * sin(p * 2), 0), scale=(1, 1, 1 + 0.06 * sin(p * 2)))
    return r, pose


def crab_hermit():
    shell, crab = TEAL, RUSTL
    r = Rig()
    r.shadow(0.38, 0.36)
    r.bone('body', loc=(0, 0, 0.2))
    r.ball('body', (0.06, 0, 0), (0.24, 0.23, 0.12), crab)
    r.bone('shell', 'body', (-0.07, 0, 0.09), (0, -24, 0))
    for i, (rr, z, x) in enumerate(((0.27, 0.05, 0), (0.225, 0.19, -0.02), (0.165, 0.31, -0.035), (0.105, 0.4, -0.05))):
        r.ball('shell', (x, 0, z), (rr, rr, rr * 0.62), shell if i % 2 == 0 else '#7ba9a3')
    r.cone('shell', (-0.055, 0, 0.44), (-0.07, 0, 0.58), 0.055, 0.0, shell)
    for s in (1, -1):
        r.bone(f'g{s}', 'shell', (0.02, s * 0.225, 0.13), (s * -72, 0, 0))
        r.gear(f'g{s}', (0, 0, 0.02), 0.115, OCHRE, thick=0.04, metal=1)
        r.ball(f'g{s}', (0, 0, 0.045), 0.035, SLATE7)
        r.cone('body', (0.23, s * 0.07, 0.05), (0.29, s * 0.08, 0.19), 0.018, 0.016, crab)
        r.ball('body', (0.29, s * 0.08, 0.21), 0.036, PAPER)
        r.ball('body', (0.318, s * 0.085, 0.215), 0.02, INK, outline=False)
    claws = []
    for s, k in ((1, 0.85), (-1, 1.2)):
        n = r.bone(f'c{s}', 'body', (0.2, s * 0.17, 0.0), (0, 0, s * 26))
        r.limb(n, (0, 0, 0), (0.14, s * 0.05, 0.03), 0.045, 0.045, crab)
        m = r.bone(f'p{s}', n, (0.17, s * 0.05, 0.04))
        r.ball(m, (0.07 * k, 0, 0), (0.11 * k, 0.075 * k, 0.07 * k), RUST)
        r.cone(m, (0.12 * k, s * 0.04 * k, 0), (0.29 * k, s * 0.0, 0), 0.05 * k, 0.0, RUST)
        j = r.bone(f'j{s}', m, (0.1 * k, -s * 0.04 * k, 0))
        r.cone(j, (0, 0, 0), (0.17 * k, s * 0.01, 0), 0.038 * k, 0.0, crab)
        claws.append((n, j, s))
    legs = []
    for i in range(3):
        for s in (1, -1):
            n = r.bone(f'l{i}{s}', 'body', (0.08 - i * 0.1, s * 0.17, 0), (0, 0, s * (72 + i * 24)))
            r.path(n, [(0, 0, 0), (0.15, 0, 0.09), (0.26, 0, -0.18)], 0.036, 0.016, crab)
            legs.append((n, (i + (s > 0)) % 2 * 0.5, s))

    def pose(p, attack):
        for n, o, s in legs:
            m = 0 if attack else 1
            r.pose(n, (0, -15 * max(0, cos(p, o)) * m, -s * 18 * sin(p, o) * m))
        for i, (n, j, s) in enumerate(claws):
            k = swing((p + i * 0.5) % 1) if attack else 0
            r.pose(n, (0, -12 - 14 * k + 5 * sin(p, i * 0.5), 14 * -s * k), (0.07 * k, 0, 0))
            r.pose(j, (0, 0, -s * (16 - 16 * k if attack else 10 + 10 * sin(p, i * 0.5))))
            r.pose(f'g{s}', (0, 0, 45 * p * s))
        r.pose('body', (3 * sin(p), 0, 0), (0, 0, 0.018 * sin(p * 2))); r.pose('shell', (-4 * sin(p), 2 * sin(p * 2), 0))
    return r, pose


def rust_leech():
    r = Rig()
    r.shadow(0.4, 0.17, x=-0.05)
    N = 9
    rad = [0.115, 0.14, 0.15, 0.15, 0.145, 0.13, 0.11, 0.085, 0.055]
    for i in range(N):
        n = r.bone(f's{i}')
        r.ball(n, (0, 0, 0), (rad[i] * 0.72, rad[i], rad[i]), RUST if i % 2 else '#8a4429')
        r.ball(n, (0, 0, -rad[i] * 0.3), (rad[i] * 0.6, rad[i] * 0.86, rad[i] * 0.76), '#c98a6b', outline=False)
        if 0 < i < 7:
            r.ball(n, (0, 0, rad[i] * 0.92), (0.045, 0.05, 0.026), SLATE6, metal=1)
    r.bone('head', 's0', (0.04, 0, 0), (0, 0, 0))
    r.cone('head', (0, 0, 0), (0.11, 0, 0), 0.1, 0.14, '#8a4429')
    r.ring('head', (0.11, 0, 0), 0.12, 0.034, RUSTL, rot=(0, 90, 0))
    r.cone('head', (0.09, 0, 0), (0.115, 0, 0), 0.115, 0.115, BLOOD, outline=False)
    r.cone('head', (0.1, 0, 0), (0.12, 0, 0), 0.06, 0.06, INK, outline=False)
    for i in range(9):
        a = i * math.tau / 9
        r.cone('head', (0.12, 0.112 * math.cos(a), 0.112 * math.sin(a)), (0.15, 0.052 * math.cos(a), 0.052 * math.sin(a)), 0.022, 0.0, PAPER, outline=False)
    for s in (1, -1):
        r.ball('head', (0.05, s * 0.09, 0.1), 0.024, OCHREL, glow=1.5)

    def pose(p, attack):
        k = swing(p) if attack else 0
        for i in range(N):
            u = i / (N - 1)
            # Inchworm hump that runs from tail to head while the body stretches and bunches.
            hump = max(0, sin(p, u * 0.9)) * math.sin(math.pi * min(1, u * 1.05)) * (0.4 if attack else 1)
            x = 0.4 - u * 0.86 + (0.035 * cos(p, u * 0.9) if not attack else 0.1 * k * (1 - u))
            lift = (0.13 + 0.05 * sin(p) + 0.05 * k) * max(0, 1 - i / 2.6)
            y = 0.035 * sin(p, u * 1.2)
            r.pose(f's{i}', (0, 26 * cos(p, u * 0.9) * math.sin(math.pi * u), 0), (x, y, rad[i] + 0.17 * hump + lift))
        r.pose('head', (0, 8 - 6 * sin(p) + 14 * k, 6 * sin(p)), scale=1 + 0.07 * sin(p * 2))
    return r, pose


def pale_ferryman():
    robe = '#b9b4a8'
    r = Rig()
    r.shadow(0.56, 0.3)
    r.bone('boat', loc=(0, 0, 0.17))
    sec = [(-0.56, 0.05, 0.2), (-0.42, 0.17, 0.09), (-0.15, 0.23, 0.05), (0.15, 0.23, 0.05), (0.42, 0.16, 0.09), (0.6, 0.04, 0.24)]
    for i in range(5):
        (x0, w0, z0), (x1, w1, z1) = sec[i], sec[i + 1]
        for s in (1, -1):
            r.cone('boat', (x0, s * w0, z0 + 0.09), (x1, s * w1, z1 + 0.09), 0.03, 0.03, UMBER3, seg=8)
            r.cone('boat', (x0, s * w0 * 0.86, z0 + 0.03), (x1, s * w1 * 0.86, z1 + 0.03), 0.05, 0.05, UMBER5, seg=8)
            r.cone('boat', (x0, s * w0 * 0.55, z0 - 0.04), (x1, s * w1 * 0.55, z1 - 0.04), 0.065, 0.065, UMBER7, seg=8)
        r.cone('boat', (x0, 0, z0 - 0.06), (x1, 0, z1 - 0.06), 0.06, 0.06, UMBER7, seg=8)
    r.box('boat', (0, 0, 0.06), (0.8, 0.32, 0.04), UMBER7)
    r.path('boat', [(0.58, 0, 0.22), (0.68, 0, 0.4), (0.62, 0, 0.52), (0.54, 0, 0.5)], 0.035, 0.018, UMBER3)
    r.bone('lamp', 'boat', (0.54, 0, 0.49))
    r.ball('lamp', (0, 0, -0.09), (0.05, 0.05, 0.06), TEALL, glow=1.5)
    r.cone('lamp', (0, 0, -0.03), (0, 0, -0.05), 0.02, 0.05, SLATE7)
    for x, y, a in ((0.27, 0.08, 20), (0.2, -0.09, -30), (0.08, 0.09, 60), (0.36, -0.03, 0)):
        r.ball('boat', (x, y, 0.15), (0.075, 0.065, 0.07), PAPER, rot=(0, 0, a))
        for s in (1, -1):
            r.ball('boat', (x + 0.06, y + s * 0.026, 0.165), 0.017, INK, outline=False)
    r.bone('body', 'boat', (-0.2, 0, 0.06))
    r.lathe('body', [(0.17, 0.0), (0.16, 0.12), (0.115, 0.42), (0.14, 0.52), (0.05, 0.6)], robe)
    r.bone('head', 'body', (0.03, 0, 0.66), (0, 10, 0))
    r.ball('head', (0, 0, 0), (0.135, 0.125, 0.14), robe)
    r.cone('head', (-0.05, 0, 0.06), (-0.17, 0, 0.2), 0.095, 0.0, robe)
    r.ball('head', (0.05, 0, -0.012), (0.095, 0.088, 0.108), INK)
    eyes(r, 'head', 0.137, 0.036, 0.01, 0.018, TEALL, glow=2.4)
    r.bone('pole', 'body', (0.12, -0.2, 0.42), (0, 10, 0))
    r.cone('pole', (0, 0, -0.62), (0, 0, 0.56), 0.02, 0.02, UMBER3)
    r.ball('pole', (0, 0, 0.0), 0.04, PAPER)
    r.ball('pole', (0, 0, 0.17), 0.04, PAPER)
    r.cone('body', (0, -0.11, 0.49), (0.13, -0.19, 0.44), 0.05, 0.065, '#9d988c')
    r.cone('body', (0.0, 0.1, 0.49), (0.12, -0.13, 0.56), 0.05, 0.05, '#9d988c')
    for i in range(6):
        n = r.bone(f'm{i}')
        r.ball(n, (0, 0, 0), (0.15, 0.13, 0.055), TEALL, alpha=0.32, glow=0.8)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose('boat', (4 * sin(p), 3 * cos(p) + 5 * k, 0), (0.07 * k, 0, 0.022 * sin(p * 2)))
        r.pose('body', (0, 7 * sin(p) + 6 * k, 0)); r.pose('head', (0, -5 * sin(p), 5 * cos(p)))
        r.pose('pole', (0, 22 * sin(p) + 30 * k, 0), (0.03 * cos(p), 0, 0.03 * sin(p, 0.25)))
        r.pose('lamp', (8 * sin(p), 10 * sin(p, 0.25), 0))
        for i in range(6):
            q = (p + i / 6) % 1
            r.pose(f'm{i}', loc=(0.5 - 1.05 * q, (0.2 if i % 2 else -0.2) + 0.03 * sin(p, i * 0.3), 0.07), scale=0.45 + 0.75 * math.sin(math.pi * q))
    return r, pose


# --- four-legged -----------------------------------------------------------

def quadruped(coat, dark, L=0.62, W=0.19, leg=0.4, body=0.21, neck=(0.2, 0.24), headlen=0.2, headr=0.1, hoof=UMBER9, thick=1.0):
    r = Rig(outline=0.02)
    r.shadow(L * 0.78, W * 1.7)
    r.bone('body', loc=(0, 0, leg + body * 0.62))
    r.ball('body', (L * 0.24, 0, 0.03), (body * 1.15, W * 1.08, body * 1.05), coat)
    r.ball('body', (-L * 0.26, 0, 0.01), (body * 1.1, W, body * 0.98), coat)
    r.ball('body', (0, 0, -0.01), (L * 0.5, W * 0.96, body * 0.9), coat)
    for x, f in ((L * 0.34, 'F'), (-L * 0.36, 'B')):
        for s, n in ((1, 'L'), (-1, 'R')):
            b = r.bone(f'{f}{n}', 'body', (x, s * W * 0.72, -body * 0.35))
            up = (leg + body * 0.27) * 0.5
            r.limb(b, (0, 0, 0), (0, 0, -up), 0.085 * thick, 0.05 * thick, coat)
            c = r.bone(f'{f}{n}2', b, (0, 0, -up))
            r.limb(c, (0, 0, 0), (0, 0, -up * 0.82), 0.048 * thick, 0.036 * thick, dark)
            r.cone(c, (0.012, 0, -up * 0.98), (0.005, 0, -up * 0.78), 0.062 * thick, 0.045 * thick, hoof)
    r.bone('neck', 'body', (L * 0.42, 0, body * 0.42))
    r.limb('neck', (0, 0, 0), (neck[0], 0, neck[1]), W * 0.72, headr * 0.95, coat)
    r.bone('head', 'neck', (neck[0], 0, neck[1]))
    r.ball('head', (0.02, 0, 0.0), (headr * 1.15, headr, headr), coat)
    r.limb('head', (0.05, 0, -0.01), (headlen, 0, -headlen * 0.36), headr * 0.8, headr * 0.52, coat)
    r.ball('head', (headlen + headr * 0.34, 0, -headlen * 0.36), headr * 0.32, INK, outline=False)
    r.bone('tail', 'body', (-L * 0.26 - body * 1.02, 0, body * 0.4))
    return r


def trot(r, p, amp=22, bob=0.03):
    for n, o in (('FL', 0), ('BR', 0.06), ('FR', 0.5), ('BL', 0.56)):
        r.pose(n, (0, -amp * sin(p, o), 0))
        k = 38 * max(0, cos(p, o))
        r.pose(f'{n}2', (0, k if n[0] == 'F' else k * 0.8, 0))
    r.pose('body', (2.5 * sin(p), 1.5 * sin(p * 2), 0), (0, 0, bob * abs(sin(p)) - bob * 0.6))
    r.pose('neck', (0, 5 * sin(p * 2, 0.1), 3 * sin(p))); r.pose('head', (0, -4 * sin(p * 2, 0.1), 0)); r.pose('tail', (0, 0, 18 * sin(p)))


def ram(r, p, dip=30):
    """Attack for beasts: rear back, then butt with the head."""
    k = swing(p)
    for n, a in (('FL', -10), ('FR', 6), ('BL', 14), ('BR', 4)):
        r.pose(n, (0, a + 9 * k, 0)); r.pose(f'{n}2', (0, 6, 0))
    r.pose('body', (0, 5 * k, 0), (0.08 * k, 0, 0.02 - 0.02 * k))
    r.pose('neck', (0, dip * 0.55 + dip * 0.65 * k, 0)); r.pose('head', (0, dip * 0.35 + 10 * k, 0)); r.pose('tail', (0, 0, 20 * k))


def antler(r, bone, s, k, color, base=(0.0, 0.05, 0.08), glow=0.0, thick=0.026):
    bx, by, bz = base
    kw = {'glow': glow} if glow else {}
    main = [(0, 0, 0), (-0.05, 0.13, 0.13), (-0.03, 0.25, 0.3), (0.04, 0.29, 0.47)]
    pt = lambda q: (bx + q[0] * k, s * (by + q[1] * k), bz + q[2] * k)
    r.path(bone, [pt(q) for q in main], thick, thick * 0.5, color, **kw)
    for i, tip in ((1, (0.12, 0.13, 0.25)), (2, (0.15, 0.2, 0.42)), (2, (-0.1, 0.4, 0.38)), (1, (-0.13, 0.27, 0.17))):
        r.cone(bone, pt(main[i]), pt(tip), thick * 0.8, 0.0, color, **kw)


def mossback_stagbeast():
    r = quadruped(UMBER5, UMBER7, L=0.72, W=0.24, leg=0.33, body=0.26, neck=(0.2, 0.1), headr=0.115, headlen=0.22, thick=1.35)
    r.ball('body', (-0.03, 0, 0.13), (0.44, 0.27, 0.24), MOSS)
    for x, y, z, k, c in ((0.18, 0.1, 0.3, 0.13, '#7f9660'), (-0.05, -0.12, 0.34, 0.15, '#7f9660'), (-0.24, 0.08, 0.29, 0.14, MOSS), (0.05, 0.16, 0.27, 0.11, '#5d7143'), (-0.3, -0.13, 0.2, 0.11, '#5d7143'), (0.2, -0.15, 0.23, 0.12, MOSS), (-0.05, 0.02, 0.38, 0.12, '#8da56c')):
        r.ball('body', (x, y, z), (k, k, k * 0.75), c)
    for x, y, z, k in ((-0.18, -0.17, 0.33, 0.055), (0.1, -0.2, 0.32, 0.045), (-0.02, 0.1, 0.45, 0.05)):
        r.cone('body', (x, y, z - 0.04), (x, y, z + 0.05), 0.016, 0.014, PAPER)
        r.lathe('body', [(k, 0), (k * 0.85, k * 0.5), (k * 0.3, k * 0.9)], RUSTL, loc=(x, y, z + 0.04))
    for s in (1, -1):
        antler(r, 'head', s, 0.85, PAPERD, thick=0.032)
        r.cone('head', (-0.02, s * 0.09, 0.03), (-0.07, s * 0.2, 0.05), 0.035, 0.0, UMBER5)
        for i in range(3):
            r.cone('neck', (0.02 + i * 0.05, s * 0.06, -0.08), (0.03 + i * 0.05, s * 0.05, -0.23 + i * 0.03), 0.035, 0.0, MOSS)
    eyes(r, 'head', 0.09, 0.085, 0.03, 0.02, OCHREL, glow=1.8)
    r.cone('tail', (0, 0, 0), (-0.08, 0, -0.14), 0.04, 0.0, MOSS)
    return r, lambda p, attack: ram(r, p, 26) if attack else trot(r, p, 17, 0.022)


def hollow_bellwether():
    wool, dark = '#6f6878', '#35303c'
    r = quadruped(dark, dark, L=0.7, W=0.22, leg=0.34, body=0.25, neck=(0.19, 0.17), headr=0.12, headlen=0.2, thick=1.2)
    import random
    rnd = random.Random(7)
    for i in range(46):
        a, b = rnd.uniform(0, math.tau), rnd.uniform(-0.35, 1.0)
        c = math.sqrt(max(0, 1 - b * b))
        r.ball('body', (0.43 * c * math.cos(a) - 0.02, 0.25 * c * math.sin(a), 0.04 + 0.25 * b), rnd.uniform(0.085, 0.125), wool if i % 3 else '#847c8e')
    for i in range(7):
        a = i * math.tau / 7
        r.ball('neck', (0.08, 0.12 * math.cos(a), 0.07 + 0.13 * math.sin(a)), 0.085, '#847c8e')
    # Bone face with empty glowing sockets
    r.ball('head', (0.1, 0, 0.0), (0.15, 0.1, 0.1), PAPER, rot=(0, 20, 0))
    for s in (1, -1):
        r.ball('head', (0.13, s * 0.075, 0.035), 0.036, INK, outline=False)
        r.ball('head', (0.15, s * 0.095, 0.037), 0.02, VIOLET, glow=3.0, outline=False)
        pts = []
        for i in range(9):
            t = i / 8 * 5.0 - 0.6
            q = 0.155 - i * 0.012
            pts.append((-0.05 - q * math.sin(t) * 0.95, s * (0.09 + i * 0.017), 0.015 + q * math.cos(t)))
        r.path('head', pts, 0.052, 0.016, OCHRE)
    # The great bell in its yoke
    r.bone('bell', 'body', (-0.02, 0, 0.86))
    for s in (1, -1):
        r.cone('body', (-0.02, s * 0.24, 0.2), (-0.02, s * 0.31, 0.9), 0.036, 0.03, UMBER3)
        r.cone('body', (-0.2, s * 0.22, 0.2), (-0.02, s * 0.3, 0.6), 0.026, 0.026, UMBER3)
    r.cone('body', (-0.02, -0.36, 0.88), (-0.02, 0.36, 0.88), 0.036, 0.036, UMBER3)
    r.lathe('bell', [(0.25, -0.46), (0.255, -0.42), (0.19, -0.32), (0.16, -0.16), (0.12, -0.06), (0.03, -0.02)], OCHRE, metal=1)
    r.ring('bell', (0, 0, -0.43), 0.25, 0.024, OCHREL, metal=1)
    r.ring('bell', (0, 0, -0.19), 0.168, 0.014, RUST)
    r.ball('bell', (0, 0, -0.49), 0.06, SLATE7)
    r.cone('tail', (0, 0, 0), (-0.09, 0, -0.1), 0.05, 0.02, wool)

    def pose(p, attack):
        ram(r, p, 34) if attack else trot(r, p, 17, 0.022)
        r.pose('bell', (0, (20 * swing(p)) if attack else 15 * sin(p, 0.1), 0))
    return r, pose


def frostbound_stag_king():
    coat, dark, ice = '#73858f', '#43505a', '#bfe0e6'
    r = quadruped(coat, dark, L=0.7, W=0.2, leg=0.5, body=0.225, neck=(0.2, 0.32), headr=0.1, headlen=0.22, hoof=ice, thick=1.15)
    for i in range(5):
        for s in (1, -1):
            r.cone('neck', (0.0 + i * 0.045, s * 0.07, 0.03 + i * 0.065), (-0.09 + i * 0.03, s * 0.17, -0.12 + i * 0.055), 0.065, 0.0, PAPER if i % 2 else FROST)
        r.cone('neck', (0.08 + i * 0.03, 0, -0.02 + i * 0.06), (0.13 + i * 0.025, 0, -0.18 + i * 0.075), 0.065, 0.0, FROST)
    for x, y, h in ((-0.3, 0.05, 0.2), (-0.2, -0.07, 0.26), (-0.09, 0.06, 0.3), (0.03, -0.05, 0.27), (0.13, 0.05, 0.22), (-0.12, -0.13, 0.17), (0.0, 0.14, 0.18)):
        r.cone('body', (x, y, 0.14), (x - 0.09, y * 1.7, 0.18 + h), 0.05, 0.0, ice, seg=6)
    for s in (1, -1):
        antler(r, 'head', s, 1.22, ice, glow=0.85, thick=0.034)
        r.cone('head', (-0.03, s * 0.08, 0.03), (-0.08, s * 0.2, 0.06), 0.034, 0.0, coat)
        r.plate('body', [(0.13, 0), (0.15, -0.26), (0.04, -0.2), (-0.05, -0.3), (-0.15, -0.2), (-0.23, -0.27), (-0.2, 0)], 0.02, '#3f6763', loc=(0, s * 0.205, 0.1), rot=(90, 0, 0))
    for i in range(5):
        a = i * math.tau / 5
        r.cone('head', (0.0 + 0.07 * math.cos(a), 0.07 * math.sin(a), 0.07), (0.085 * math.cos(a), 0.085 * math.sin(a), 0.19), 0.028, 0.0, GOLD, seg=6)
    r.ring('head', (0, 0, 0.08), 0.078, 0.018, GOLD, metal=1)
    eyes(r, 'head', 0.09, 0.076, 0.02, 0.02, '#dff6fa', glow=2.5)
    r.cone('tail', (0, 0, 0), (-0.11, 0, -0.15), 0.05, 0.0, PAPER)
    return r, lambda p, attack: ram(r, p, 48) if attack else trot(r, p, 23, 0.035)


# --- other bosses ----------------------------------------------------------

def thornmantle_oktal():
    skin, skin2 = '#5f7d52', '#7a9a66'
    r = Rig(outline=0.02)
    r.shadow(0.62)
    r.bone('body', loc=(0, 0, 0.3))
    r.lathe('body', [(0.2, -0.12), (0.3, -0.02), (0.29, 0.1), (0.34, 0.26), (0.33, 0.42), (0.24, 0.55), (0.08, 0.62)], skin)
    for i in range(22):
        z = 0.2 + (i % 4) * 0.12
        a = i * 2.399
        rr = 0.345 if z < 0.45 else 0.26
        if abs(math.atan2(math.sin(a), math.cos(a))) < 0.55:
            continue
        r.cone('body', (rr * 0.9 * math.cos(a), rr * 0.9 * math.sin(a), z), (rr * 1.45 * math.cos(a), rr * 1.45 * math.sin(a), z + 0.09), 0.042, 0.0, UMBER3)
    for s in (1, -1):
        r.ball('body', (0.29, s * 0.13, 0.13), (0.06, 0.085, 0.07), OCHREL, glow=1.1)
        r.ball('body', (0.342, s * 0.13, 0.13), (0.018, 0.03, 0.05), INK, outline=False)
        r.cone('body', (0.3, s * 0.03, 0.2), (0.27, s * 0.24, 0.27), 0.035, 0.025, skin2)
    r.cone('body', (0.29, 0, 0.0), (0.4, 0, -0.06), 0.06, 0.0, UMBER7)
    r.bone('gun', 'body', (0.0, 0, 0.6), (0, 62, 0))
    r.ring('body', (0, 0, 0.57), 0.17, 0.045, UMBER5)
    r.lathe('gun', [(0.12, -0.12), (0.13, 0.05), (0.1, 0.3), (0.13, 0.36), (0.13, 0.42)], SLATE6, metal=1)
    r.cone('gun', (0, 0, 0.415), (0, 0, 0.43), 0.09, 0.09, INK, outline=False)
    r.ring('gun', (0, 0, 0.1), 0.125, 0.02, RUST)
    r.ball('gun', (0, 0, 0.4), 0.075, '#b7c96a', glow=0.8, outline=False)
    arms = []
    SEG = 7
    for i in range(8):
        a = (i + 0.5) * 45
        prev = 'body'
        ch = []
        for j in range(SEG):
            loc = (0.2 * math.cos(math.radians(a)), 0.2 * math.sin(math.radians(a)), -0.04) if j == 0 else (0.105, 0, 0)
            n = r.bone(f't{i}_{j}', prev, loc, (0, 0, a) if j == 0 else (0, 0, 0))
            ra, rb = 0.092 - j * 0.0115, 0.092 - (j + 1) * 0.0115
            r.limb(n, (0, 0, 0), (0.105, 0, 0), ra, rb, skin2 if j % 2 else skin)
            if j in (1, 3, 5):
                r.cone(n, (0.05, 0, ra * 0.8), (0.02, 0, ra + 0.08), 0.024, 0.0, UMBER3)
            ch.append(n)
            prev = n
        arms.append(ch)
    rest = (10, 38, 4, -14, -28, -26, -22)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose('body', (3 * sin(p), 3 * cos(p) + 7 * k, 0), (0.05 * k, 0, 0.03 * sin(p * 2)), (1 - 0.02 * sin(p * 2), 1 - 0.02 * sin(p * 2), 1 + 0.035 * sin(p * 2)))
        r.pose('gun', (0, 5 * sin(p, 0.2) - 10 * k, 0))
        for i, ch in enumerate(arms):
            o = (i % 2) * 0.5 + i * 0.06
            front = attack and i in (0, 7)
            for j, n in enumerate(ch):
                y = rest[j] - (15 if j == 1 else 3) * max(0, cos(p, o)) - (3 if j > 1 else 0) * sin(p, o - j * 0.1)
                if front:
                    y = (-52 + 40 * k) if j == 0 else (12 * k + 6)
                r.pose(n, (0, y, (15 if j == 0 else 7) * sin(p, o - j * 0.11)))
    return r, pose


def glasshorn_serpent():
    a1, a2, belly, glass = '#b0713a', '#8a5230', '#dcc08a', '#bfe6e4'
    r = Rig(outline=0.02)
    r.shadow(0.62, 0.36, x=-0.1)
    N = 24
    rads = [0.115 + 0.05 * math.sin(math.pi * min(1, i / 11)) if i < 11 else 0.152 * (1 - (i - 11) / 14.5) + 0.012 for i in range(N)]
    for i in range(N):
        n = r.bone(f's{i}')
        k = rads[i]
        r.ball(n, (0, 0, 0), (max(0.075, k * 0.85), k, k), a1 if i % 4 < 2 else a2)
        r.ball(n, (0.012 if i < 7 else 0, 0, -k * 0.24), (max(0.07, k * 0.8), k * 0.84, k * 0.85), belly, outline=False)
        if i > 3 and i % 2 == 0 and i < 21:
            r.cone(n, (0, 0, k * 0.8), (-0.05, 0, k + 0.15 * (k / 0.15)), k * 0.4, 0.0, glass, seg=5, glow=0.8)
    r.bone('head', 's0', (0.05, 0, 0.03))
    r.ball('head', (0.04, 0, 0), (0.18, 0.14, 0.105), a1)
    r.limb('head', (0.12, 0, -0.01), (0.27, 0, -0.03), 0.095, 0.065, a1)
    r.bone('jaw', 'head', (0.06, 0, -0.06))
    r.limb('jaw', (0, 0, -0.01), (0.2, 0, -0.02), 0.07, 0.045, belly)
    for s in (1, -1):
        r.ball('head', (0.13, s * 0.105, 0.04), 0.034, OCHREL, glow=1.8)
        r.ball('head', (0.148, s * 0.13, 0.043), 0.014, INK, outline=False)
        r.cone('head', (0.27, s * 0.035, -0.05), (0.275, s * 0.035, -0.15), 0.017, 0.0, PAPER)
        pts = [(-0.02, s * 0.08, 0.07), (-0.1, s * 0.15, 0.18), (-0.13, s * 0.17, 0.31), (-0.08, s * 0.15, 0.45)]
        for j in range(3):
            r.cone('head', pts[j], pts[j + 1], 0.05 - j * 0.014, 0.036 - j * 0.0165 if j < 2 else 0.0, glass, seg=6, glow=0.8)
        r.cone('head', (0.05, s * 0.07, 0.08), (0.04, s * 0.11, 0.25), 0.03, 0.0, glass, seg=6, glow=0.8)

    def spine(u, p, k):
        """Point along the body: raised neck, then a travelling S-wave on the ground."""
        w = min(1, max(0, (u - 0.12) / 0.3))
        x = 0.3 - 0.95 * u + 0.13 * k * (1 - u) ** 3
        y = 0.24 * w * sin(p, u * 1.5) * (1 - 0.35 * u)
        h = max(0, 1 - u / 0.3)
        return x + 0.06 * h, y + 0.03 * sin(p) * h, (0.52 - 0.12 * k) * h * h * (3 - 2 * h)

    def pose(p, attack):
        k = swing(p) if attack else 0
        P = [spine(i / (N - 1), p, k) for i in range(N)]
        for i in range(N):
            a, b = P[max(0, i - 1)], P[min(N - 1, i + 1)]
            dx, dy, dz = a[0] - b[0], a[1] - b[1], a[2] - b[2]
            yaw = math.degrees(math.atan2(dy, dx))
            pitch = -math.degrees(math.atan2(dz, math.hypot(dx, dy)))
            x, y, z = P[i]
            r.pose(f's{i}', (0, pitch, yaw), (x, y, z + rads[i]))
        pitch0 = math.degrees(r.bones['s0'].rotation_euler[1])
        r.pose('head', (0, -pitch0 + 8 + 14 * k, -math.degrees(r.bones['s0'].rotation_euler[2]) + 4 * sin(p)))
        r.pose('jaw', (0, 10 + 5 * sin(p) + (14 - 18 * k if attack else 0), 0))
    return r, pose


# id: (builder, cell px, world units that match the enemy's size in enemies.json, has attack animation)
ENEMIES = {
    'orc_raider': (orc_raider, 128, 1.55, True),
    'orc_shield': (orc_shield, 128, 1.6, True),
    'elf_skirmisher': (elf_skirmisher, 128, 1.5, True),
    'iron_sentinel': (iron_sentinel, 128, 1.7, True),
    'cinder_wisp': (cinder_wisp, 128, 1.35, True),
    'mossback_stagbeast': (mossback_stagbeast, 128, 1.85, True),
    'sporecap_mite': (sporecap_mite, 128, 0.95, True),
    'crab_hermit': (crab_hermit, 128, 1.4, True),
    'ticking_gull': (ticking_gull, 128, 1.65, False),
    'hollow_choir': (hollow_choir, 128, 1.5, True),
    'gasmoth_shepherd': (gasmoth_shepherd, 128, 1.75, False),
    'rust_leech': (rust_leech, 128, 1.3, True),
    'pale_ferryman': (pale_ferryman, 128, 1.75, True),
    'corpse': (corpse, 128, 1.45, True),
    'thornmantle_oktal': (thornmantle_oktal, 256, 2.3, True),
    'glasshorn_serpent': (glasshorn_serpent, 256, 2.0, True),
    'hollow_bellwether': (hollow_bellwether, 256, 2.05, True),
    'frostbound_stag_king': (frostbound_stag_king, 256, 2.45, True),
}

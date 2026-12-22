"""Painted materials for the machines: worn iron, brass and copper, grained wood, stained stone, straw, ice and light.

Every part of a model carries two vertex attributes that these materials read: `loc`, its own coordinates in tiles with the
grain along X, and `pid`, a random colour that tells it from its neighbours (it also varies the tone a little). The
bevelled edges use a second, lighter material, which gives the bright worn edges."""
import bpy

INK = '#1c1714'

# name: dark, middle, light, worn edge, then: metalness, roughness, kind of wear, amount of rust or stain and its colour
PAINTS = {
    'iron': ('#4e4a45', '#736f6a', '#8b8781', '#aaa69d', 0.5, 0.46, 'metal', 0.5, '#7d5038'),
    'dark': ('#383533', '#524f4c', '#676460', '#8d8982', 0.5, 0.48, 'metal', 0.35, '#6a432f'),
    'steel': ('#686561', '#8b8883', '#a29f98', '#c4c0b7', 0.55, 0.4, 'metal', 0.2, '#7d5f49'),
    'pot': ('#403d3b', '#65615e', '#7f7a76', '#a19b93', 0.5, 0.46, 'metal', 0.85, '#87522f'),
    'plate': ('#5d5953', '#84807a', '#9b978f', '#b6b1a7', 0.45, 0.5, 'metal', 0.8, '#8b5b41'),
    'rust': ('#4f382d', '#785644', '#906b55', '#bb9478', 0.4, 0.5, 'metal', 0.7, '#8d4a28'),
    'brass': ('#6c4d27', '#a27a43', '#bf965a', '#ecd096', 0.7, 0.34, 'metal', 0.4, '#5a3e22'),
    'bronze': ('#5f4424', '#8d6838', '#a9824c', '#dab882', 0.65, 0.36, 'metal', 0.45, '#4e3720'),
    'gold': ('#8a5f1f', '#cf9b3c', '#e6bb5e', '#ffeaa8', 0.75, 0.28, 'metal', 0.2, '#7a5222'),
    'copper': ('#6b3b24', '#a2623f', '#bd7e58', '#eeb78a', 0.68, 0.34, 'metal', 0.4, '#58301d'),
    'verdigris': ('#465743', '#6c8167', '#8fa07d', '#cfd09f', 0.4, 0.42, 'metal', 0.5, '#86693a'),
    'patina': ('#50614a', '#7d906b', '#a5b189', '#dcdaa8', 0.35, 0.4, 'metal', 0.45, '#8d7340'),
    'rime': ('#3f4c57', '#637785', '#8aa3b0', '#c9dfe8', 0.4, 0.45, 'metal', 0.6, '#b4d6e2'),
    'red': ('#742a22', '#aa3e30', '#c25643', '#ec9c80', 0.2, 0.36, 'metal', 0.3, '#5e2420'),
    'scarlet': ('#8c2a20', '#c4402f', '#da5b45', '#f4a88d', 0.15, 0.34, 'metal', 0.25, '#6a2620'),
    'olive': ('#3f422b', '#626742', '#7b8155', '#a9ad7f', 0.3, 0.5, 'metal', 0.45, '#6b4a30'),
    'wood': ('#452f21', '#77573d', '#916c4b', '#b39069', 0.0, 0.7, 'wood', 0.0, INK),
    'timber': ('#3a2a1e', '#604a38', '#7a5f48', '#a5896b', 0.0, 0.7, 'wood', 0.0, INK),
    'oak': ('#37271c', '#5b4330', '#72543c', '#9b795a', 0.0, 0.7, 'wood', 0.0, INK),
    'pale': ('#614a31', '#987a54', '#b39466', '#d2b78b', 0.0, 0.7, 'wood', 0.0, INK),
    'rope': ('#6d5735', '#a08857', '#bda570', '#d9c48f', 0.0, 0.8, 'wood', 0.0, INK),
    'straw': ('#77582f', '#b9945a', '#d8b77b', '#efd6a2', 0.0, 0.8, 'wood', 0.0, INK),
    'burlap': ('#94703f', '#c9a367', '#dfc081', '#f0daa8', 0.0, 0.9, 'cloth', 0.12, '#86653a'),
    'sack': ('#77603e', '#ab8f62', '#c5aa7b', '#dcc69c', 0.0, 0.9, 'cloth', 0.35, '#5e4a30'),
    'cloth': ('#55251f', '#84382f', '#9d4d42', '#bd7869', 0.0, 0.9, 'cloth', 0.3, '#3d1c1a'),
    'sash': ('#7d5c28', '#a9833f', '#c09c58', '#d9ba80', 0.0, 0.9, 'cloth', 0.3, '#5f452a'),
    'leather': ('#38241a', '#5c3e2b', '#75543c', '#9b7859', 0.0, 0.6, 'cloth', 0.4, '#2b1b13'),
    'skin': ('#b9b09e', '#ddd5c4', '#ece6d8', '#f6f2e8', 0.0, 0.7, 'cloth', 0.2, '#9b8f7c'),
    'paving': ('#686055', '#8f8578', '#a3998a', '#b9b0a0', 0.0, 0.85, 'stone', 0.5, '#5a4e43'),
    'rim': ('#48443f', '#6d6963', '#858079', '#aea99f', 0.0, 0.8, 'stone', 0.5, '#57473c'),
    'block': ('#6d6554', '#91876f', '#a99f84', '#c9bfa3', 0.0, 0.85, 'stone', 0.4, '#64603f'),
    # Crystals and glass glow by the amount in the stain column
    'ice': ('#3f8fb8', '#86cbe6', '#d3f4fc', '#ffffff', 0.0, 0.22, 'glow', 0.40, '#ffffff'),
    'frost': ('#8fb9cc', '#c2dfea', '#e2f3f8', '#ffffff', 0.0, 0.5, 'glow', 0.12, '#ffffff'),
    'glass': ('#4f7f9c', '#86b4cd', '#c4e3f1', '#ffffff', 0.0, 0.12, 'glow', 0.25, '#ffffff'),
    'orb': ('#2f5f86', '#6fa9c9', '#c3e4f2', '#ffffff', 0.0, 0.08, 'orb', 0.3, '#ffffff'),
    'mirror': ('#7fc3c2', '#a9e0dc', '#d8f8f1', '#ffffff', 0.0, 0.10, 'glow', 0.38, '#ffffff'),
    'water': ('#2d7488', '#5aa9b8', '#bfe7ea', '#ffffff', 0.0, 0.15, 'glow', 0.22, '#ffffff'),
    'violet': ('#5b3f86', '#8d6cbd', '#c3a4ea', '#f3e6ff', 0.0, 0.18, 'glow', 0.40, '#ffffff'),
    # Finishes of the items and of the buildings that come from plans
    'black': ('#1e1c20', '#36333a', '#4b4750', '#8a8492', 0.5, 0.4, 'metal', 0.2, '#4a3b30'),
    'white': ('#a59f92', '#d6cfbf', '#ece6d8', '#fffdf4', 0.15, 0.45, 'metal', 0.25, '#8d7f68'),
    'silver': ('#7f858c', '#b4bac0', '#d6dbdf', '#ffffff', 0.75, 0.26, 'metal', 0.12, '#6f7780'),
    'teal': ('#1f4f52', '#34807f', '#4da29c', '#a5dcd0', 0.3, 0.4, 'metal', 0.3, '#5a4a34'),
    'sea': ('#23405e', '#386489', '#5387ab', '#a7cde2', 0.3, 0.4, 'metal', 0.3, '#4f5f4c'),
    'green': ('#2b4a2a', '#477343', '#639058', '#b0cf92', 0.2, 0.46, 'metal', 0.35, '#6b5330'),
    'purple': ('#40305c', '#66508c', '#8570ac', '#cdb8e6', 0.3, 0.4, 'metal', 0.25, '#3d2a35'),
    'blued': ('#2c3848', '#465a70', '#5f7890', '#a9c2d6', 0.6, 0.34, 'metal', 0.35, '#7a5a7c'),
    'lead': ('#474a50', '#666a70', '#7d8187', '#a4a8ac', 0.35, 0.6, 'metal', 0.4, '#8e8f88'),
    'yellow': ('#8a6a1c', '#c99a2e', '#e2b84c', '#ffe79a', 0.15, 0.4, 'metal', 0.3, '#5a4322'),
    'soot': ('#1a1816', '#2d2926', '#443e39', '#6d645b', 0.2, 0.7, 'metal', 0.9, '#121010'),
    'fur': ('#3c2a1d', '#634732', '#80604a', '#a98a6c', 0.0, 0.95, 'cloth', 0.5, '#2c1d14'),
    'bone': ('#94876c', '#c9bd9f', '#e2d9c0', '#f8f3e4', 0.0, 0.7, 'stone', 0.3, '#8a7448'),
    'moss': ('#33471f', '#567434', '#7a9a4a', '#b3cb7b', 0.0, 0.95, 'cloth', 0.4, '#3d3a1c'),
    'marble': ('#9a958c', '#cbc6bc', '#e6e2da', '#ffffff', 0.05, 0.4, 'stone', 0.25, '#8c8b94'),
}
LIFT = {'burlap': 0.16, 'patina': 0.1}  # what hangs in the shade but has to stay readable
_cache = {}


def lin(hexc):
    n = int(hexc[1:], 16)
    return (*((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in (((n >> s) & 255) / 255 for s in (16, 8, 0))), 1.0)


class Nodes:
    """Shorthand for building a node tree."""

    def __init__(self, tree):
        self.t = tree
        tree.nodes.clear()

    def add(self, kind, **props):
        n = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
        elif isinstance(v, str):
            sock.default_value = lin(v)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, clamp=False):
        n = self.add('ShaderNodeMath', operation=op, use_clamp=clamp)
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        return n.outputs[0]

    def mix(self, f, a, b, mode='MIX'):
        n = self.add('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        self.put(n.inputs[0], f)
        self.put(n.inputs[6], a)
        self.put(n.inputs[7], b)
        return n.outputs[2]

    def scale(self, v, s):
        n = self.add('ShaderNodeVectorMath', operation='MULTIPLY')
        self.put(n.inputs[0], v)
        n.inputs[1].default_value = s
        return n.outputs[0]

    def noise(self, v, scale, detail=3.0, rough=0.55, warp=0.0):
        n = self.add('ShaderNodeTexNoise')
        self.put(n.inputs['Vector'], v)
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        n.inputs['Distortion'].default_value = warp
        return n.outputs[0]

    def step(self, v, lo, hi, a=0.0, b=1.0):
        """Smooth ramp from a at lo to b at hi."""
        n = self.add('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        self.put(n.inputs[0], v)
        for i, x in enumerate((lo, hi, a, b)):
            n.inputs[i + 1].default_value = x
        return n.outputs[0]

    def attr(self, name):
        return self.add('ShaderNodeAttribute', attribute_name=name)


def paint(name, edge=False):
    """A painted material by name, or its worn edge."""
    key = (name, edge)
    if key in _cache:
        return _cache[key]
    dark, mid, light, worn, metal, rough, kind, stain, stain_col = PAINTS[name]
    m = bpy.data.materials.new(f'{name}{"_edge" if edge else ""}')
    m.use_nodes = True
    n = Nodes(m.node_tree)
    out = n.add('ShaderNodeOutputMaterial')
    sh = n.add('ShaderNodeBsdfPrincipled')
    loc = n.attr('loc').outputs['Vector']
    if kind == 'wood':
        streak = n.noise(n.scale(loc, (1.3, 17, 17)), 1.0, 3.0, 0.6, 0.25)
        col = n.mix(n.step(streak, 0.3, 0.52), dark, mid)
        col = n.mix(n.step(streak, 0.5, 0.72), col, light)
        line = n.noise(n.scale(loc, (2.2, 46, 46)), 1.0, 2.0, 0.5, 0.15)
        col = n.mix(n.step(line, 0.40, 0.33, 0.0, 0.75), col, '#2a1a11')
    elif kind == 'stone':
        blot = n.noise(loc, 5.0, 5.0, 0.62)
        col = n.mix(n.step(blot, 0.32, 0.5), dark, mid)
        col = n.mix(n.step(blot, 0.5, 0.68), col, light)
        col = n.mix(n.step(n.noise(loc, 2.3, 4.0, 0.6), 0.5, 0.68, 0.0, stain), col, stain_col)
        speck = n.noise(loc, 34.0, 1.0)
        col = n.mix(n.step(speck, 0.38, 0.32, 0.0, 0.5), col, dark)
        # Cracks: the borders of warped cells, only here and there
        bend = n.add('ShaderNodeVectorMath', operation='ADD')
        n.put(bend.inputs[0], loc)
        wob = n.add('ShaderNodeTexNoise')
        n.put(wob.inputs['Vector'], loc)
        wob.inputs['Scale'].default_value = 6.0
        n.put(bend.inputs[1], n.scale(wob.outputs[1], (0.16, 0.16, 0.16)))
        cell = n.add('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE')
        n.put(cell.inputs['Vector'], bend.outputs[0])
        cell.inputs['Scale'].default_value = 2.6
        crack = n.math('MULTIPLY', n.step(cell.outputs['Distance'], 0.030, 0.012), n.step(n.noise(loc, 2.9, 1.0), 0.47, 0.53, 0.0, 0.85))
        col = n.mix(crack, col, '#2b2520')
    elif kind == 'glow':
        # Every facet has its own flat tone, as if lit from inside
        g = n.add('ShaderNodeNewGeometry')
        d = n.add('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        n.put(d.inputs[0], g.outputs['True Normal'])
        d.inputs[1].default_value = (-0.62, -0.35, 0.70)
        vein = n.noise(loc, 6.0, 3.0, 0.6, 0.5)
        tone = n.math('ADD', n.step(d.outputs['Value'], -0.75, 0.95), n.math('MULTIPLY', n.math('SUBTRACT', vein, 0.5), 0.7))
        col = n.mix(n.step(tone, 0.12, 0.5), dark, mid)
        col = n.mix(n.step(tone, 0.5, 0.92), col, light)
        n.put(sh.inputs['Emission Color'], col)
        sh.inputs['Emission Strength'].default_value = stain
    elif kind == 'orb':
        # Glass ball: clear in the middle, dark toward its rim
        w = n.add('ShaderNodeLayerWeight')
        w.inputs['Blend'].default_value = 0.42
        f = w.outputs['Facing']
        col = n.mix(n.step(f, 0.1, 0.5), light, mid)
        col = n.mix(n.step(f, 0.45, 0.95), col, dark)
        n.put(sh.inputs['Emission Color'], col)
        sh.inputs['Emission Strength'].default_value = stain
    elif kind == 'cloth':
        blot = n.noise(loc, 9.0, 4.0, 0.6)
        col = n.mix(n.step(blot, 0.32, 0.5), dark, mid)
        col = n.mix(n.step(blot, 0.5, 0.68), col, light)
        col = n.mix(n.step(n.noise(loc, 4.0, 4.0, 0.65), 0.55, 0.68, 0.0, stain), col, stain_col)
        weave = n.noise(n.scale(loc, (70, 70, 12)), 1.0, 1.0)
        col = n.mix(n.step(weave, 0.42, 0.34, 0.0, 0.35), col, dark)
    else:
        blot = n.noise(n.scale(loc, (3.2, 8, 8)), 1.0, 5.0, 0.6)
        col = n.mix(n.step(blot, 0.3, 0.5), dark, mid)
        col = n.mix(n.step(blot, 0.5, 0.7), col, light)
        rust = n.noise(loc, 4.2, 6.0, 0.68)
        col = n.mix(n.step(rust, 0.55, 0.66, 0.0, stain), col, stain_col)
        scratch = n.noise(n.scale(loc, (5, 60, 60)), 1.0, 1.0)
        col = n.mix(n.step(scratch, 0.66, 0.74, 0.0, 0.22), col, worn)
        col = n.mix(n.step(scratch, 0.32, 0.26, 0.0, 0.4), col, dark)
    if edge:
        chip = n.noise(loc, 11.0, 2.0)
        col = n.mix(n.step(chip, 0.34, 0.5, 0.25, 0.9), col, worn)
    # Neighbouring parts differ a little in tone
    pid = n.add('ShaderNodeSeparateColor')
    n.put(pid.inputs[0], n.attr('pid').outputs['Color'])
    tone = n.step(pid.outputs[0], 0.0, 1.0, 0.84, 1.12) if kind not in ('glow', 'orb') else 1.0
    hsv = n.add('ShaderNodeHueSaturation')
    n.put(hsv.inputs['Color'], col)
    n.put(hsv.inputs['Value'], tone)
    n.put(sh.inputs['Base Color'], hsv.outputs[0])
    sh.inputs['Metallic'].default_value = metal
    sh.inputs['Roughness'].default_value = rough
    if name in LIFT:
        n.put(sh.inputs['Emission Color'], hsv.outputs[0])
        sh.inputs['Emission Strength'].default_value = LIFT[name]
    n.t.links.new(sh.outputs[0], out.inputs[0])
    _cache[key] = m
    return m


def flat(color, glow=0.0, alpha=1.0, rough=0.6, metal=0.0):
    """A plain colour: glowing, see-through or solid."""
    key = (color, glow, alpha, rough, metal)
    if key in _cache:
        return _cache[key]
    m = bpy.data.materials.new(f'{color}_{glow}_{alpha}')
    m.use_nodes = True
    n = Nodes(m.node_tree)
    out = n.add('ShaderNodeOutputMaterial')
    if glow:
        sh = n.add('ShaderNodeEmission')
        n.put(sh.inputs['Color'], color)
        sh.inputs['Strength'].default_value = glow
    else:
        sh = n.add('ShaderNodeBsdfPrincipled')
        n.put(sh.inputs['Base Color'], color)
        sh.inputs['Roughness'].default_value = rough
        sh.inputs['Metallic'].default_value = metal
    last = sh.outputs[0]
    if alpha < 1:
        mx = n.add('ShaderNodeMixShader')
        mx.inputs[0].default_value = alpha
        n.t.links.new(n.add('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[1])
        n.t.links.new(last, mx.inputs[2])
        last = mx.outputs[0]
    n.t.links.new(last, out.inputs[0])
    _cache[key] = m
    return m


def id_material():
    """Shows every part in its own flat colour; the ink lines are drawn where the colours meet."""
    if 'id' in _cache:
        return _cache['id']
    m = bpy.data.materials.new('id')
    m.use_nodes = True
    n = Nodes(m.node_tree)
    em = n.add('ShaderNodeEmission')
    n.put(em.inputs['Color'], n.attr('pid').outputs['Color'])
    n.t.links.new(em.outputs[0], n.add('ShaderNodeOutputMaterial').inputs[0])
    _cache['id'] = m
    return m


def forget():
    """Call after the file is cleared: the cached materials are gone with it."""
    _cache.clear()

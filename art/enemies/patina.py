"""Weathered materials and free-form meshes for the more naturalistic enemy models."""
from math import atan2, cos, degrees, hypot, sin, sqrt, tau

import bmesh
import bpy
from mathutils import Matrix, Vector

from rig import Rig, lin


def cycle(p, values):
    """Interpolate periodic keys sampled at the eight phases of a sheet."""
    i, t = divmod((p % 1) * len(values), 1)
    return values[int(i)] * (1-t) + values[(int(i)+1) % len(values)] * t


def joint(a, b, upper, lower, bend):
    """Knee between hip and ankle, bending towards +X or -X in the sagittal plane."""
    line = Vector(b) - Vector(a)
    d = line.length
    along = (upper**2 - lower**2 + d**2) / (2*d)
    offset = sqrt(max(0, upper**2 - along**2))
    return Vector(a) + line.normalized()*along + Vector((-line.z, 0, line.x)).normalized()*(bend*offset)


class PatinaRig(Rig):
    cycle_frames = 16
    portrait_yaw = 5
    portrait_size = 320

    def __init__(self):
        super().__init__(outline=0)
        # A cold back light separates the uninked silhouette from the roads.
        sc = bpy.context.scene
        sc.view_settings.view_transform = 'Khronos PBR Neutral'
        rim = bpy.data.lights.new('moon', 'SUN')
        rim.energy = 3.4
        rim.angle = .36
        rim.color = lin('#a3d8ff')[:3]
        light = bpy.data.objects.new('moon', rim)
        light.rotation_euler = Vector((-.72, 1, .58)).to_track_quat('Z', 'Y').to_euler()
        sc.collection.objects.link(light)

    def _add(self, bone, bm, mtx, color, **k):
        obj = super()._add(bone, bm, mtx, color, **k)
        mat = obj.data.materials[0]
        if not k.get('glow') and not mat.get('weathered'):
            self._weather(mat, color, k.get('metal', 0))
            mat['weathered'] = True
        return obj

    @staticmethod
    def _weather(mat, color, metal):
        # Bone-local coordinates keep the grain in place on the moving, instanced parts.
        tree = mat.node_tree
        shader = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
        shader.inputs['Metallic'].default_value = metal * .78
        shader.inputs['Roughness'].default_value = .73 - .36 * metal
        tex = tree.nodes.new('ShaderNodeTexCoord')
        noise = tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 19
        noise.inputs['Detail'].default_value = 3
        noise.inputs['Roughness'].default_value = .68
        tree.links.new(tex.outputs['Object'], noise.inputs['Vector'])
        ramp = tree.nodes.new('ShaderNodeValToRGB')
        rgb = lin(color)[:3]
        dark, light = ramp.color_ramp.elements
        dark.position, light.position = .32, .68
        dark.color = (*(c * (.5 - .13 * metal) for c in rgb), 1)
        light.color = (*(c * 1.32 + .015 * metal for c in rgb), 1)
        tree.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
        tree.links.new(ramp.outputs['Color'], shader.inputs['Base Color'])
        bump = tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .26
        bump.inputs['Distance'].default_value = .009
        tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
        tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])

    def loft(self, bone, rings, color, **k):
        """Join closed cross-sections with the same vertex count, capping both ends."""
        bm = bmesh.new()
        rows = [[bm.verts.new(v) for v in ring] for ring in rings]
        for a, b in zip(rows, rows[1:]):
            for j in range(len(a)):
                bm.faces.new((a[j-1], a[j], b[j], b[j-1]))
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self._add(bone, bm, Matrix.Identity(4), color, **k)

    def span(self, bone, a, b, length):
        """Fit a segment modelled down the local Z axis to its two joint positions."""
        d = Vector(b) - Vector(a)
        tilt = degrees(atan2(d.y, hypot(d.x, d.z)))
        pitch = degrees(atan2(-d.x, -d.z))
        self.pose(bone, rot=(tilt, pitch, 0), loc=a, scale=(1, 1, d.length / length))

    def sweep(self, bone, points, radii, color, *, n=12, across=None, **k):
        """Sweep round or elliptical sections, transporting their first axis along the curve."""
        pts = list(map(Vector, points))
        rings = []
        u = Vector(across) if across else (pts[1] - pts[0]).orthogonal()
        for i, (p, radius) in enumerate(zip(pts, radii, strict=True)):
            tangent = (pts[min(i+1, len(pts)-1)] - pts[max(0, i-1)]).normalized()
            v = tangent.cross(u).normalized()
            u = v.cross(tangent)
            a, b = radius if isinstance(radius, tuple) else (radius, radius)
            rings.append([p + u * (a*cos(tau*j/n)) + v * (b*sin(tau*j/n)) for j in range(n)])
        return self.loft(bone, rings, color, **k)

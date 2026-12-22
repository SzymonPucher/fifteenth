"""A built model as meshes to copy: what stands still and what turns, posed frame by frame."""
import math

import bpy
import numpy as np

from studio import RIGHT, UP


class Parts:
    """The merged meshes of a model with their vertices, split into what stands still and what turns."""

    def __init__(self, m):
        m.merge()
        self.m, self.items = m, []
        for b in m.bones.values():
            top, q = False, b
            while q:
                top |= q is m.bones['top']
                q = q.parent
            for c in b.children:
                if c.type == 'MESH':
                    co = np.empty(len(c.data.vertices) * 3, dtype=np.float32)
                    c.data.vertices.foreach_get('co', co)
                    self.items.append((c, top, co.reshape(-1, 3)))
                    c.hide_render = True

    def pose(self, turn, frame, base_turn=0.0):
        """Matrices of the visible parts with the top turned by `turn` of a full circle (clockwise on the map)."""
        m = self.m
        m.set_frame(*frame)
        m.bones['top'].rotation_euler[2] = -turn * math.tau
        m.bones['base'].rotation_euler[2] = -base_turn * math.tau
        bpy.context.view_layer.update()
        out = []
        for c, top, co in self.items:
            mw = c.matrix_world.copy()
            if min(abs(s) for s in mw.to_scale()) > 1e-3:
                out.append((c.data, top, mw, co))
        return out


def bounds(parts, want):
    """Screen box (left, right, top, bottom; up positive) around the ground point, in tile units."""
    box = None
    for _, top, mw, co in parts:
        if not want(top):
            continue
        a = np.array(mw)
        w = co @ a[:3, :3].T + a[:3, 3]
        u, v = w @ RIGHT, w @ UP
        b = [float(u.min()), float(u.max()), float(v.max()), float(v.min())]
        box = [min(box[0], b[0]), max(box[1], b[1]), max(box[2], b[2]), min(box[3], b[3])] if box else b
    return box

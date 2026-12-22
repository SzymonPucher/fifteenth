"""Render a seamless looping hand-painted water & waterfall overlay for Drowned Harbor in Blender 5.3.

Usage:
  blender -b --factory-startup -P art/maps/render_drowned_harbor_water.py -- \
    --map public/assets/maps/drowned_harbor.png \
    --facilities src/data/facilities.json \
    --out public/assets/maps/drowned_harbor_water.webp \
    [--debug-dir scratch/water_debug] [--frames 16] [--cols 4] [--width 960] [--samples 12]

Outputs a transparent 4x4 WebP sprite sheet aligned 1:1 to drowned_harbor.png so Phaser can play it
directly over the static map background. Only water surfaces (tidal canal, left/right coastal coves)
and the cliff waterfall animate; bridges, railings, lighthouse, walls, and land stay untouched.
"""
import argparse
import json
import math
import os
import sys
import time
from collections import deque

import bpy
import bmesh
import numpy as np


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument('--map', default='public/assets/maps/drowned_harbor.png')
    ap.add_argument('--facilities', default='src/data/facilities.json')
    ap.add_argument('--out', default='public/assets/maps/drowned_harbor_water.webp')
    ap.add_argument('--debug-dir', default='')
    ap.add_argument('--frames', type=int, default=16)
    ap.add_argument('--cols', type=int, default=4)
    ap.add_argument('--width', type=int, default=960)
    ap.add_argument('--samples', type=int, default=12)
    ap.add_argument('--quality', type=int, default=86)
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    return ap.parse_args(argv)


def raster_poly(pts_px, h, w):
    yy, xx = np.mgrid[0:h, 0:w]
    inside = np.zeros((h, w), dtype=bool)
    n = len(pts_px)
    for i in range(n):
        x1, y1 = pts_px[i]
        x2, y2 = pts_px[(i + 1) % n]
        cond = (y1 > yy) != (y2 > yy)
        denom = y2 - y1
        if abs(denom) < 1e-9:
            denom = 1e-9
        x_int = (x2 - x1) * (yy - y1) / denom + x1
        inside ^= cond & (xx < x_int)
    return inside


def dilate(mask, r):
    out = mask.copy()
    for _ in range(r):
        p = np.pad(out, 1, mode='constant', constant_values=False)
        out = (
            p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
            | p[:-2, :-2] | p[:-2, 2:] | p[2:, :-2] | p[2:, 2:] | out
        )
    return out


def erode(mask, r):
    return ~dilate(~mask, r)


def keep_large_components(mask, min_area):
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=bool)
    out = np.zeros((h, w), dtype=bool)
    ys, xs = np.nonzero(mask)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if visited[sy, sx]:
            continue
        q = deque([(sy, sx)])
        visited[sy, sx] = True
        comp = [(sy, sx)]
        while q:
            y, x = q.popleft()
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))
                    comp.append((ny, nx))
        if len(comp) >= min_area:
            for y, x in comp:
                out[y, x] = True
    return out


def box_blur(arr, radius, passes=2):
    out = arr.astype(np.float32, copy=True)
    k = 2 * radius + 1
    for _ in range(passes):
        p = np.pad(out, ((0, 0), (radius, radius)) + ((0, 0),) * (out.ndim - 2), mode='edge')
        cs = np.cumsum(p, axis=1)
        cs = np.concatenate([np.zeros_like(cs[:, :1]), cs], axis=1)
        out = (cs[:, k:] - cs[:, :-k]) / k
        p = np.pad(out, ((radius, radius), (0, 0)) + ((0, 0),) * (out.ndim - 2), mode='edge')
        cs = np.cumsum(p, axis=0)
        cs = np.concatenate([np.zeros_like(cs[:1, :]), cs], axis=0)
        out = (cs[k:, :] - cs[:-k, :]) / k
    return out


def approx_land_shore_distance(water_mask, open_void_mask, max_dist=34):
    """Distance from TRUE land/rock/wall shorelines only (ignoring open outer slab cut-off edges)."""
    # Treat open outer void as water when eroding so outer cut-off edges NEVER trigger shore foam!
    extended = water_mask | open_void_mask
    dist = np.zeros(water_mask.shape, dtype=np.float32)
    cur = extended.copy()
    for d in range(1, max_dist + 1):
        nxt = erode(cur, 1)
        ring = cur & (~nxt) & water_mask
        dist[ring] = d / float(max_dist)
        cur = nxt
        if not (cur & water_mask).any():
            break
    dist[cur & water_mask] = 1.0
    return box_blur(dist, 2, passes=1) * water_mask.astype(np.float32)


def build_masks_and_base(map_png, fac_json, debug_dir=''):
    im = bpy.data.images.load(map_png)
    W, H = im.size
    px = np.empty(W * H * 4, dtype=np.float32)
    im.pixels.foreach_get(px)
    # Top-row-first sRGB 0..1
    img = px.reshape(H, W, 4)[::-1].copy()
    bpy.data.images.remove(im)

    with open(fac_json) as f:
        fac = next(x for x in json.load(f) if x['id'] == 'drowned_harbor')

    TW, TH = 64.0, 32.0
    MW, MH = fac['map']['width'], fac['map']['height']
    diamond_w = (MW + MH) * (TW / 2.0)
    cx = ((MW - MH) * (TW / 2.0)) / 2.0
    cy = ((MW + MH) * (TW / 4.0)) / 2.0
    rect_w = diamond_w * 1.16
    rect_h = rect_w * (9.0 / 16.0)
    rect_x = cx - rect_w / 2.0
    rect_y = cy + 16.0 - rect_h / 2.0
    scale = W / rect_w

    def iso_px(x, y):
        wx = (x - y) * (TW / 2.0)
        wy = (x + y) * (TH / 2.0)
        return (wx - rect_x) * scale, (wy - rect_y) * scale

    # Exact island top diamond (used to separate land shores from outer floating-slab ocean cut edges)
    diamond_top = raster_poly([iso_px(0, 0), iso_px(MW, 0), iso_px(MW, MH), iso_px(0, MH)], H, W)
    # Slightly inset so the front vertical water slab cut-face isn't treated as land
    open_void = ~erode(diamond_top, 8)

    water_feats = [ft for ft in fac['map']['features'] if ft['kind'] == 'water']
    canal_roi = dilate(raster_poly([iso_px(x, y) for x, y in water_feats[0]['poly']], H, W), 14)
    right_cove_roi = dilate(raster_poly([iso_px(x, y) for x, y in water_feats[1]['poly']], H, W), 12)
    left_cove_roi = dilate(raster_poly([iso_px(x, y) for x, y in water_feats[2]['poly']], H, W), 12)

    # Waterfall ROI extending downward from canal cliff lip
    wx1, wy1 = iso_px(30.0, 33.0)
    wx2, wy2 = iso_px(34.6, 33.0)
    wf_roi = raster_poly([
        (wx1 - 14, wy1 - 14),
        (wx2 + 14, wy2 - 14),
        (wx2 + 54, wy2 + 230),
        (wx1 - 54, wy1 + 230),
    ], H, W)

    r, g, b, a = img[..., 0], img[..., 1], img[..., 2], img[..., 3]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # Color signature of painted cool slate-teal water & mist foam
    is_teal = (b > r + 0.028) & (g > r + 0.012) & (a > 0.35)
    is_dark_canal = (b > r + 0.020) & (g > r + 0.008) & (lum < 0.28) & (a > 0.4)
    is_cool_foam = (lum > 0.36) & (b >= r - 0.012) & (g >= r - 0.008) & (a > 0.35)
    is_wf_foam = (lum > 0.22) & (b >= r - 0.022) & (g >= r - 0.012) & (a > 0.10)

    # Exclude the 3 arched bridge decks cleanly (keeping water visible under each arch)
    pts = fac['map']['path']
    half = 0.55
    bridge_excl = np.zeros((H, W), dtype=bool)
    for seg_idx in (2, 8, 9):
        ax, ay = pts[seg_idx - 1]
        bx, by = pts[seg_idx]
        l = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / l * (half + 0.28), (bx - ax) / l * (half + 0.28)
        quad = [iso_px(ax + nx, ay + ny), iso_px(bx + nx, by + ny), iso_px(bx - nx, by - ny), iso_px(ax - nx, ay - ny)]
        quad_raised = [(x, y - 10) for x, y in quad]
        bridge_excl |= raster_poly(quad, H, W) | raster_poly(quad_raised, H, W)

    # Silhouette-accurate lighthouse exclusion (only warm/bright lighthouse stone + lantern cap, never teal cove water!)
    lx, ly = iso_px(41.8, 4.0)
    lh_box = raster_poly([
        (lx - 34, ly - 155), (lx + 34, ly - 155), (lx + 34, ly + 18), (lx - 34, ly + 18)
    ], H, W)
    # Inside lh_box, any pixel that is NOT strongly teal is lighthouse masonry/lantern -> exclude!
    lh_excl = dilate(lh_box & (~(b > r + 0.040)), 2)

    wf_raw = wf_roi & (is_teal | is_wf_foam)
    wf_mask = keep_large_components(erode(dilate(wf_raw, 1), 1), min_area=500)

    canal_raw = canal_roi & (is_teal | is_dark_canal | is_cool_foam) & (~bridge_excl) & (~wf_mask)
    canal_mask = keep_large_components(erode(dilate(canal_raw, 1), 1) & (~bridge_excl), min_area=200)

    # Keep cove surface strictly on the TOP water face (inside diamond_top) so the vertical side slab wall stays crisp!
    cove_raw = (left_cove_roi | right_cove_roi) & diamond_top & (is_teal | is_cool_foam) & (~lh_excl) & (~wf_mask)
    cove_mask = keep_large_components(erode(dilate(cove_raw, 1), 1) & (~lh_excl), min_area=250)

    canal_f = np.clip(box_blur(canal_mask.astype(np.float32), 2, passes=1) * 1.15, 0.0, 1.0) * (~bridge_excl)
    cove_f = np.clip(box_blur(cove_mask.astype(np.float32), 2, passes=1) * 1.15, 0.0, 1.0) * (~lh_excl)
    wf_f = np.clip(box_blur(wf_mask.astype(np.float32), 2, passes=1) * 1.15, 0.0, 1.0)

    total_w = canal_f + cove_f + wf_f
    over = total_w > 1.0
    canal_f[over] /= total_w[over]
    cove_f[over] /= total_w[over]
    wf_f[over] /= total_w[over]

    # Shore distance ONLY against true land/walls/rocks/lighthouse (NOT outer floating-island edges!)
    surface_union = canal_mask | cove_mask
    shore_dist = approx_land_shore_distance(surface_union, open_void, max_dist=34)

    # Smooth low-pass local base water color from drowned_harbor.png (stored in sRGB -> Blender decodes cleanly!)
    # Weight darker water pixels higher so static white foam streaks dissolve completely without brightening base color!
    any_water = (canal_mask | cove_mask | wf_mask).astype(np.float32)
    base_weight = any_water * np.clip(1.15 - lum * 2.2, 0.05, 1.0)
    num = box_blur(img[..., :3] * base_weight[..., None], radius=16, passes=2)
    den = np.maximum(box_blur(base_weight, radius=16, passes=2), 1e-4)
    smooth_water_rgb = np.clip(num / den[..., None], 0.0, 1.0)

    # Preserve rich deep dark shadows under the bridges and bank walls
    base_rgb = smooth_water_rgb * 0.72 + np.minimum(img[..., :3], smooth_water_rgb) * 0.28

    # Measure original dark-water median luminance for calibration diagnostics
    orig_lum = float(np.median(lum[surface_union]))
    base_lum = float(np.median((0.299 * base_rgb[..., 0] + 0.587 * base_rgb[..., 1] + 0.114 * base_rgb[..., 2])[surface_union]))
    print(f'[water] mask px: canal={canal_mask.sum()}, cove={cove_mask.sum()}, wf={wf_mask.sum()} | orig_lum={orig_lum:.3f}, base_lum={base_lum:.3f}', flush=True)

    mask_rgba = np.dstack([canal_f, cove_f, wf_f, shore_dist]).astype(np.float32)

    wf_ys = np.nonzero(wf_mask)[0]
    wf_top_v = 1.0 - (float(wf_ys.min()) / H) if len(wf_ys) else 0.28
    wf_bot_v = 1.0 - (float(wf_ys.max()) / H) if len(wf_ys) else 0.10

    if debug_dir:
        os.makedirs(debug_dir, exist_ok=True)
        vis = img.copy()
        vis[..., :3] *= 0.38
        vis[..., 3] = 1.0
        vis[..., 0] = np.clip(vis[..., 0] + wf_f * 0.85, 0, 1)
        vis[..., 1] = np.clip(vis[..., 1] + canal_f * 0.85 + cove_f * 0.50, 0, 1)
        vis[..., 2] = np.clip(vis[..., 2] + canal_f * 0.95 + cove_f * 0.95 + wf_f * 0.85, 0, 1)
        _save_png_np(vis, os.path.join(debug_dir, 'mask_v2.png'))
        # Also visualize shore_dist to verify outer slab cut edges have ZERO shore highlight!
        sd_vis = np.dstack([shore_dist, shore_dist, shore_dist, np.ones_like(shore_dist)])
        _save_png_np(sd_vis, os.path.join(debug_dir, 'shore_dist.png'))

    return W, H, img, base_rgb, mask_rgba, wf_top_v, wf_bot_v


def _save_png_np(arr_top_first, path):
    h, w, _ = arr_top_first.shape
    im = bpy.data.images.new('_tmp_save', w, h, alpha=True)
    im.pixels.foreach_set(arr_top_first[::-1].ravel().astype(np.float32))
    im.filepath_raw = path
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)


def _srgb_to_linear(arr):
    """Convert sRGB 0..1 float array to linear light (required when populating float_buffer images in Blender)."""
    return np.where(arr <= 0.04045, arr / 12.92, ((arr + 0.055) / 1.055) ** 2.4).astype(np.float32)


def _make_bpy_image(name, arr_top_first, is_color=True):
    h, w, _ = arr_top_first.shape
    im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True)
    im.colorspace_settings.name = 'Linear Rec.709' if is_color else 'Non-Color'
    data = arr_top_first[::-1].copy()
    if is_color:
        data[..., :3] = _srgb_to_linear(np.clip(data[..., :3], 0.0, 1.0))
    im.pixels.foreach_set(data.ravel().astype(np.float32))
    im.pack()
    return im


def setup_blender_water_scene(out_w, out_h, samples, base_rgb, mask_rgba, wf_top_v, wf_bot_v):
    """Build a Blender 5.3 Cycles scene with a hand-painted watercolor-and-ink animated water shader."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 1
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
    sc.render.resolution_x = out_w
    sc.render.resolution_y = out_h
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'

    cam_data = bpy.data.cameras.new('WaterCam')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = 16.0
    cam_obj = bpy.data.objects.new('WaterCam', cam_data)
    cam_obj.location = (0.0, 0.0, 5.0)
    sc.collection.objects.link(cam_obj)
    sc.camera = cam_obj

    mesh = bpy.data.meshes.new('WaterPlane')
    bm = bmesh.new()
    v0 = bm.verts.new((-8.0, -4.5, 0.0))
    v1 = bm.verts.new((8.0, -4.5, 0.0))
    v2 = bm.verts.new((8.0, 4.5, 0.0))
    v3 = bm.verts.new((-8.0, 4.5, 0.0))
    face = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.new('UVMap')
    for loop, uv in zip(face.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
        loop[uv_layer].uv = uv
    bm.to_mesh(mesh)
    bm.free()

    plane_obj = bpy.data.objects.new('WaterPlane', mesh)
    sc.collection.objects.link(plane_obj)

    base_rgba = np.dstack([base_rgb, np.ones(base_rgb.shape[:2], dtype=np.float32)])
    img_base = _make_bpy_image('BaseWaterColor', base_rgba, is_color=True)
    img_mask = _make_bpy_image('WaterMask', mask_rgba, is_color=False)

    mat = bpy.data.materials.new('StylizedHarborWater')
    nt = mat.node_tree
    nt.nodes.clear()

    def N(kind, loc=(0, 0)):
        node = nt.nodes.new(kind)
        node.location = loc
        return node

    def math_node(op, a=None, b=None, clamp=False):
        m = N('ShaderNodeMath')
        m.operation = op
        m.use_clamp = clamp
        if isinstance(a, (int, float)):
            m.inputs[0].default_value = a
        elif a is not None:
            nt.links.new(a, m.inputs[0])
        if isinstance(b, (int, float)):
            m.inputs[1].default_value = b
        elif b is not None:
            nt.links.new(b, m.inputs[1])
        return m.outputs[0]

    def mix_col(fac, col_a, col_b, mode='MIX'):
        mx = N('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = mode
        mx.clamp_factor = True
        if isinstance(fac, (int, float)):
            mx.inputs['Factor'].default_value = fac
        else:
            nt.links.new(fac, mx.inputs['Factor'])
        if isinstance(col_a, tuple):
            mx.inputs['A'].default_value = col_a
        else:
            nt.links.new(col_a, mx.inputs['A'])
        if isinstance(col_b, tuple):
            mx.inputs['B'].default_value = col_b
        else:
            nt.links.new(col_b, mx.inputs['B'])
        return mx.outputs['Result']

    def lin(hexc):
        n = int(hexc[1:], 16)
        out = []
        for v in ((n >> 16) & 255, (n >> 8) & 255, n & 255):
            c = v / 255.0
            out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
        return (*out, 1.0)

    def combine_xyz(x, y, z):
        c = N('ShaderNodeCombineXYZ')
        for idx, val in enumerate((x, y, z)):
            if isinstance(val, (int, float)):
                c.inputs[idx].default_value = val
            else:
                nt.links.new(val, c.inputs[idx])
        return c.outputs['Vector']

    phase_val = N('ShaderNodeValue', (-1600, 300))
    phase_val.name = 'Phase'
    phase_val.outputs[0].default_value = 0.0

    tA = phase_val.outputs[0]
    tB = math_node('FRACT', math_node('ADD', tA, 0.5))
    wA = math_node('SUBTRACT', 1.0, math_node('ABSOLUTE', math_node('SUBTRACT', math_node('MULTIPLY', tA, 2.0), 1.0)), clamp=True)
    wB = math_node('SUBTRACT', 1.0, wA, clamp=True)

    two_pi_t = math_node('MULTIPLY', tA, 2.0 * math.pi)
    phase_cos = math_node('MULTIPLY', math_node('COSINE', two_pi_t), 0.30)
    phase_sin = math_node('MULTIPLY', math_node('SINE', two_pi_t), 0.30)

    def seamless_wave_bands(u_sock, v_sock, flow_u, flow_v, scale_u, scale_v, wave_scale=4.5, distortion=5.5, detail=2.8, bands_dir='X'):
        """Seamless looping painterly distorted wave-band strokes (hand-drawn ink & foam curls!)."""
        def sample(t_sock, seed_off):
            us = math_node('ADD', math_node('MULTIPLY', math_node('SUBTRACT', u_sock, math_node('MULTIPLY', t_sock, flow_u)), scale_u), seed_off)
            vs = math_node('ADD', math_node('MULTIPLY', math_node('SUBTRACT', v_sock, math_node('MULTIPLY', t_sock, flow_v)), scale_v), seed_off * 0.63)
            wv = N('ShaderNodeTexWave')
            wv.wave_type = 'BANDS'
            wv.bands_direction = bands_dir
            wv.wave_profile = 'SIN'
            wv.inputs['Scale'].default_value = wave_scale
            wv.inputs['Distortion'].default_value = distortion
            wv.inputs['Detail'].default_value = detail
            wv.inputs['Detail Scale'].default_value = 1.6
            wv.inputs['Detail Roughness'].default_value = 0.5
            nt.links.new(combine_xyz(us, vs, phase_cos), wv.inputs['Vector'])
            return wv.outputs['Fac']
        return math_node('ADD', math_node('MULTIPLY', sample(tA, 0.0), wA), math_node('MULTIPLY', sample(tB, 13.7), wB), clamp=True)

    def seamless_noise(u_sock, v_sock, flow_u, flow_v, scale_u, scale_v, detail=3.5, roughness=0.55):
        def sample(t_sock, seed_off):
            us = math_node('ADD', math_node('MULTIPLY', math_node('SUBTRACT', u_sock, math_node('MULTIPLY', t_sock, flow_u)), scale_u), seed_off)
            vs = math_node('ADD', math_node('MULTIPLY', math_node('SUBTRACT', v_sock, math_node('MULTIPLY', t_sock, flow_v)), scale_v), seed_off * 0.57)
            ns = N('ShaderNodeTexNoise')
            ns.noise_dimensions = '4D'
            ns.inputs['Scale'].default_value = 1.0
            ns.inputs['Detail'].default_value = detail
            ns.inputs['Roughness'].default_value = roughness
            nt.links.new(combine_xyz(us, vs, phase_cos), ns.inputs['Vector'])
            nt.links.new(phase_sin, ns.inputs['W'])
            return ns.outputs['Fac']
        return math_node('ADD', math_node('MULTIPLY', sample(tA, 0.0), wA), math_node('MULTIPLY', sample(tB, 19.3), wB), clamp=True)

    uv_node = N('ShaderNodeTexCoord', (-1600, 0))
    sep_uv = N('ShaderNodeSeparateXYZ', (-1400, 0))
    nt.links.new(uv_node.outputs['UV'], sep_uv.inputs['Vector'])
    u_sock, v_sock = sep_uv.outputs['X'], sep_uv.outputs['Y']

    tex_base = N('ShaderNodeTexImage', (-1200, 300))
    tex_base.image = img_base
    tex_base.extension = 'CLIP'
    nt.links.new(uv_node.outputs['UV'], tex_base.inputs['Vector'])

    tex_mask = N('ShaderNodeTexImage', (-1200, 0))
    tex_mask.image = img_mask
    tex_mask.extension = 'CLIP'
    nt.links.new(uv_node.outputs['UV'], tex_mask.inputs['Vector'])

    sep_mask = N('ShaderNodeSeparateColor', (-950, 0))
    nt.links.new(tex_mask.outputs['Color'], sep_mask.inputs['Color'])
    canal_m, cove_m, wf_m = sep_mask.outputs['Red'], sep_mask.outputs['Green'], sep_mask.outputs['Blue']
    shore_d = tex_mask.outputs['Alpha']

    # Exact dark moody palette sampled directly from drowned_harbor.png
    COL_INK = lin('#0d1e24')
    COL_DEEP = lin('#15313a')
    COL_SWELL = lin('#3a6770')
    COL_FOAM = lin('#9ec1c4')
    COL_FOAM_BRIGHT = lin('#d6e8e8')

    # =====================================================================
    # 1. TIDAL CANAL SHADER (organic broken painterly current strokes flowing NW->SE)
    # =====================================================================
    canal_s = math_node('SUBTRACT', math_node('MULTIPLY', u_sock, 0.26), math_node('MULTIPLY', v_sock, 0.96))
    canal_c = math_node('ADD', math_node('MULTIPLY', u_sock, 0.96), math_node('MULTIPLY', v_sock, 0.26))

    # Higher distortion + organic breakup noise so strokes read as delicate hand-painted currents (never zebra stripes!)
    canal_band = seamless_wave_bands(canal_s, canal_c, flow_u=0.075, flow_v=0.0, scale_u=1.6, scale_v=4.6, wave_scale=3.2, distortion=9.5, detail=3.2, bands_dir='Y')
    canal_swell = seamless_noise(canal_s, canal_c, flow_u=0.085, flow_v=0.0, scale_u=18.0, scale_v=48.0, detail=3.5, roughness=0.58)
    canal_break = seamless_noise(canal_s, canal_c, flow_u=0.060, flow_v=0.0, scale_u=14.0, scale_v=32.0, detail=2.8, roughness=0.55)

    # Rich moody watercolor base modulation matching original drowned_harbor.png
    canal_col = mix_col(math_node('MULTIPLY', math_node('SUBTRACT', 1.0, canal_swell), 0.34), tex_base.outputs['Color'], COL_DEEP)
    canal_col = mix_col(math_node('MULTIPLY', math_node('SUBTRACT', canal_swell, 0.48, clamp=True), 0.55, clamp=True), canal_col, COL_SWELL)

    # Patchy organic gate (breaks continuous bands into sparse hand-inked brush strokes!)
    c_patch = math_node('MULTIPLY', math_node('SUBTRACT', canal_break, 0.44, clamp=True), 3.6, clamp=True)

    # Subtle hand-inked dark current creases
    cr_c_ink = N('ShaderNodeValToRGB')
    cr_c_ink.color_ramp.elements[0].position = 0.06
    cr_c_ink.color_ramp.elements[0].color = (0.75, 0.75, 0.75, 1.0)
    cr_c_ink.color_ramp.elements[1].position = 0.18
    cr_c_ink.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(canal_band, cr_c_ink.inputs['Fac'])
    canal_col = mix_col(math_node('MULTIPLY', math_node('MULTIPLY', cr_c_ink.outputs['Color'], c_patch), 0.52), canal_col, COL_INK)

    # Delicate sparse pale mist-cyan current wisps (broken up organically)
    cr_c_foam = N('ShaderNodeValToRGB')
    cr_c_foam.color_ramp.elements[0].position = 0.85
    cr_c_foam.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_c_foam.color_ramp.elements[1].position = 0.96
    cr_c_foam.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(canal_band, cr_c_foam.inputs['Fac'])
    c_wisps = math_node('MULTIPLY', cr_c_foam.outputs['Color'], math_node('MULTIPLY', c_patch, 0.52))

    # Subtle foam hugging ONLY true stone canal banks (shore_d near 0)
    bank_near = math_node('SUBTRACT', 1.0, math_node('MULTIPLY', shore_d, 4.8, clamp=True), clamp=True)
    bank_foam = math_node('MULTIPLY', bank_near, math_node('MULTIPLY', math_node('SUBTRACT', canal_swell, 0.38, clamp=True), 2.4, clamp=True), clamp=True)
    canal_foam = math_node('MAXIMUM', c_wisps, math_node('MULTIPLY', bank_foam, 0.55), clamp=True)
    canal_col = mix_col(canal_foam, canal_col, COL_FOAM)

    # =====================================================================
    # 2. COASTAL COVES SHADER (delicate swirling painterly sea-foam & cliff surf)
    # =====================================================================
    cove_u = math_node('ADD', math_node('MULTIPLY', u_sock, 0.88), math_node('MULTIPLY', v_sock, 0.48))
    cove_v = math_node('SUBTRACT', math_node('MULTIPLY', v_sock, 0.88), math_node('MULTIPLY', u_sock, 0.48))

    # Strongly distorted organic wave curls + low-frequency breakup mask so curls are sparse & graceful
    cove_bands = seamless_wave_bands(cove_u, cove_v, flow_u=0.028, flow_v=0.016, scale_u=1.8, scale_v=3.4, wave_scale=2.8, distortion=11.5, detail=3.4, bands_dir='Y')
    cove_swell = seamless_noise(cove_u, cove_v, flow_u=0.032, flow_v=-0.014, scale_u=18.0, scale_v=34.0, detail=3.2, roughness=0.58)
    cove_break = seamless_noise(cove_u, cove_v, flow_u=0.022, flow_v=0.012, scale_u=11.0, scale_v=20.0, detail=2.6, roughness=0.55)

    cove_col = mix_col(math_node('MULTIPLY', math_node('SUBTRACT', 1.0, cove_swell), 0.34), tex_base.outputs['Color'], COL_DEEP)
    cove_col = mix_col(math_node('MULTIPLY', math_node('SUBTRACT', cove_swell, 0.48, clamp=True), 0.55, clamp=True), cove_col, COL_SWELL)

    v_patch = math_node('MULTIPLY', math_node('SUBTRACT', cove_break, 0.46, clamp=True), 3.8, clamp=True)

    # Delicate hand-drawn dark ink wave troughs
    cr_v_ink = N('ShaderNodeValToRGB')
    cr_v_ink.color_ramp.elements[0].position = 0.06
    cr_v_ink.color_ramp.elements[0].color = (0.72, 0.72, 0.72, 1.0)
    cr_v_ink.color_ramp.elements[1].position = 0.18
    cr_v_ink.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(cove_bands, cr_v_ink.inputs['Fac'])
    cove_col = mix_col(math_node('MULTIPLY', math_node('MULTIPLY', cr_v_ink.outputs['Color'], v_patch), 0.48), cove_col, COL_INK)

    # Graceful discontinuous pale sea-foam curls matching original cove art
    cr_v_foam = N('ShaderNodeValToRGB')
    cr_v_foam.color_ramp.elements[0].position = 0.85
    cr_v_foam.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_v_foam.color_ramp.elements[1].position = 0.96
    cr_v_foam.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(cove_bands, cr_v_foam.inputs['Fac'])
    v_wisps = math_node('MULTIPLY', cr_v_foam.outputs['Color'], math_node('MULTIPLY', v_patch, 0.62))

    # Rhythmic sea-foam surf lapping gently against rocky cliffs, seawalls & lighthouse (shore_d -> 0)
    surf_phase = math_node('ADD', math_node('ADD', math_node('MULTIPLY', shore_d, 15.0), two_pi_t), math_node('MULTIPLY', cove_swell, 4.5))
    surf_crest = math_node('MULTIPLY', math_node('SUBTRACT', math_node('SINE', surf_phase), 0.55, clamp=True), 2.5, clamp=True)
    near_cliff = math_node('SUBTRACT', 1.0, math_node('MULTIPLY', shore_d, 2.5, clamp=True), clamp=True)
    cliff_surf = math_node('MULTIPLY', surf_crest, math_node('MULTIPLY', near_cliff, math_node('ADD', 0.45, math_node('MULTIPLY', cove_break, 0.8)), clamp=True), clamp=True)
    cliff_rim = math_node('MULTIPLY', math_node('SUBTRACT', 1.0, math_node('MULTIPLY', shore_d, 8.0, clamp=True), clamp=True), math_node('ADD', 0.35, cove_swell, clamp=True))

    cove_foam = math_node('MAXIMUM', v_wisps, math_node('MAXIMUM', math_node('MULTIPLY', cliff_surf, 0.72), math_node('MULTIPLY', cliff_rim, 0.68)), clamp=True)
    cove_col = mix_col(cove_foam, cove_col, COL_FOAM)

    # =====================================================================
    # 3. WATERFALL & BUBBLING SPLASH SHADER (organic cascading painterly froth!)
    # =====================================================================
    wf_span = max(0.05, wf_top_v - wf_bot_v)
    wf_prog = math_node('DIVIDE', math_node('SUBTRACT', wf_top_v, v_sock), wf_span, clamp=True)

    # Combine stretched vertical painterly noise + distorted ribbons so waterfall has organic tumbling foam (never piano keys!)
    wf_flow_a = seamless_noise(u_sock, v_sock, flow_u=0.0, flow_v=-0.16, scale_u=95.0, scale_v=14.0, detail=4.5, roughness=0.62)
    wf_flow_b = seamless_noise(u_sock, v_sock, flow_u=0.0, flow_v=-0.10, scale_u=48.0, scale_v=22.0, detail=4.0, roughness=0.60)
    wf_spray = seamless_noise(u_sock, v_sock, flow_u=0.0, flow_v=-0.08, scale_u=42.0, scale_v=34.0, detail=4.5, roughness=0.68)

    wf_mix_str = math_node('ADD', math_node('MULTIPLY', wf_flow_a, 0.62), math_node('MULTIPLY', wf_flow_b, 0.38))
    cr_wf_str = N('ShaderNodeValToRGB')
    cr_wf_str.color_ramp.elements[0].position = 0.34
    cr_wf_str.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_wf_str.color_ramp.elements[1].position = 0.66
    cr_wf_str.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(wf_mix_str, cr_wf_str.inputs['Fac'])

    bot_zone = math_node('MULTIPLY', math_node('SUBTRACT', wf_prog, 0.48, clamp=True), 2.4, clamp=True)
    top_lip = math_node('SUBTRACT', 1.0, math_node('MULTIPLY', wf_prog, 6.5, clamp=True), clamp=True)
    wf_froth = math_node('MAXIMUM', math_node('MULTIPLY', bot_zone, math_node('MULTIPLY', math_node('SUBTRACT', wf_spray, 0.25, clamp=True), 1.6, clamp=True)), math_node('MULTIPLY', top_lip, 0.72), clamp=True)

    wf_col = mix_col(cr_wf_str.outputs['Color'], COL_DEEP, COL_FOAM)
    wf_col = mix_col(math_node('MULTIPLY', wf_froth, 0.90, clamp=True), wf_col, COL_FOAM_BRIGHT)

    # Organic misty fade at the bottom splash plume
    bot_fade = math_node('SUBTRACT', 1.0, math_node('MULTIPLY', math_node('SUBTRACT', wf_prog, 0.68, clamp=True), 3.0, clamp=True), clamp=True)
    wf_alpha_mod = math_node('MULTIPLY', wf_m, math_node('MAXIMUM', bot_fade, math_node('MULTIPLY', wf_spray, 0.95), clamp=True), clamp=True)

    # =====================================================================
    # 4. COMPOSITE ALL 3 REGIONS WITH PIXEL-EXACT ALPHA
    # =====================================================================
    total_alpha = math_node('ADD', math_node('ADD', canal_m, cove_m), wf_alpha_mod, clamp=True)
    safe_alpha = math_node('MAXIMUM', total_alpha, 1e-4)

    c_surf = mix_col(math_node('DIVIDE', cove_m, math_node('MAXIMUM', math_node('ADD', canal_m, cove_m), 1e-4), clamp=True), canal_col, cove_col)
    c_final = mix_col(math_node('DIVIDE', wf_alpha_mod, safe_alpha, clamp=True), c_surf, wf_col)

    em = N('ShaderNodeEmission', (400, 150))
    nt.links.new(c_final, em.inputs['Color'])
    em.inputs['Strength'].default_value = 1.0

    tr = N('ShaderNodeBsdfTransparent', (400, -50))
    mx_sh = N('ShaderNodeMixShader', (650, 50))
    nt.links.new(total_alpha, mx_sh.inputs[0])
    nt.links.new(tr.outputs[0], mx_sh.inputs[1])
    nt.links.new(em.outputs[0], mx_sh.inputs[2])

    out_node = N('ShaderNodeOutputMaterial', (900, 50))
    nt.links.new(mx_sh.outputs[0], out_node.inputs['Surface'])

    plane_obj.data.materials.append(mat)
    return sc, phase_val


def main():
    t0 = time.time()
    a = parse_args()
    map_png = os.path.abspath(a.map)
    fac_json = os.path.abspath(a.facilities)
    out_webp = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out_webp), exist_ok=True)

    W_orig, H_orig, orig_img, base_rgb, mask_rgba, wf_top_v, wf_bot_v = build_masks_and_base(
        map_png, fac_json, debug_dir=a.debug_dir
    )

    out_w = a.width
    out_h = round(out_w * H_orig / W_orig)
    cols = a.cols
    rows = math.ceil(a.frames / cols)

    sc, phase_val = setup_blender_water_scene(out_w, out_h, a.samples, base_rgb, mask_rgba, wf_top_v, wf_bot_v)
    tmp_png = os.path.join(os.path.dirname(out_webp), f'_water_tmp_{os.getpid()}.png')

    sheet = np.zeros((out_h * rows, out_w * cols, 4), dtype=np.float32)

    for fi in range(a.frames):
        phase_val.outputs[0].default_value = fi / float(a.frames)
        sc.render.filepath = tmp_png
        bpy.ops.render.render(write_still=True)

        im = bpy.data.images.load(tmp_png)
        buf = np.empty(out_w * out_h * 4, dtype=np.float32)
        im.pixels.foreach_get(buf)
        bpy.data.images.remove(im)
        frame = buf.reshape(out_h, out_w, 4)

        r_idx = fi // cols
        c_idx = fi % cols
        y0 = (rows - 1 - r_idx) * out_h
        x0 = c_idx * out_w
        sheet[y0:y0 + out_h, x0:x0 + out_w] = frame

        if a.debug_dir and fi in (0, 4, 8, 12):
            step = max(1, W_orig // out_w)
            bg = orig_img[::step, ::step][:out_h, :out_w].copy()
            ov = frame[::-1]
            oa = ov[..., 3:4]
            # Composite over dark game canvas (#181c20) so preview matches actual in-game look!
            canvas_col = np.array([0x18 / 255.0, 0x1c / 255.0, 0x20 / 255.0], dtype=np.float32)
            bg_rgb = bg[..., :3] * bg[..., 3:4] + canvas_col * (1.0 - bg[..., 3:4])
            comp = np.empty((out_h, out_w, 4), dtype=np.float32)
            comp[..., :3] = bg_rgb * (1.0 - oa) + ov[..., :3] * oa
            comp[..., 3] = 1.0
            _save_png_np(comp, os.path.join(a.debug_dir, f'comp_v2_frame_{fi:02d}.png'))

        print(f'[water] frame {fi + 1}/{a.frames} rendered ({time.time() - t0:.1f}s)', flush=True)

    if os.path.exists(tmp_png):
        os.remove(tmp_png)

    sc.render.image_settings.file_format = 'WEBP'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.quality = a.quality
    sh_im = bpy.data.images.new('WaterSheet', out_w * cols, out_h * rows, alpha=True)
    sh_im.pixels.foreach_set(sheet.ravel())
    sh_im.save_render(out_webp, scene=sc)
    bpy.data.images.remove(sh_im)

    kb = os.path.getsize(out_webp) // 1024
    print(f'[water] saved {out_webp} ({out_w * cols}x{out_h * rows}, {a.frames} frames @ {out_w}x{out_h}, {kb} KB) in {time.time() - t0:.1f}s', flush=True)


if __name__ == '__main__':
    main()

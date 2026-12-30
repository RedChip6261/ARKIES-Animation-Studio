"""ARKIES Freebuff location candidates | cel-style Blender toolkit.

Free tools only: Blender 4.2 LTS (headless), Cycles CPU + OpenImageDenoise,
Freestyle ink lines and a Toon BSDF palette.  All geometry is built from
scratch in metres; no character or locked production asset is touched.
"""
import bpy, math, random, hashlib, time, json, pathlib
from mathutils import Vector, Matrix, Euler

TAU = math.tau
PI = math.pi


# --------------------------------------------------------------------------
# Palette: name -> (sRGB hex, toon size, emission strength)
# Chosen from the ARKIES world sheet: indigo, turmeric, vermilion, leaf green,
# terracotta, ochre + white marble / saffron / bronze for Tejaswi Peetham.
# --------------------------------------------------------------------------
PAL = {
    'marble':       ('#f2e9d6', 0.62, 0.00),
    'marble_warm':  ('#e4d3b3', 0.64, 0.00),
    'marble_shade': ('#c8b491', 0.68, 0.00),
    'cream':        ('#f7e7bf', 0.60, 0.00),
    'sandstone':    ('#d9ad72', 0.62, 0.00),
    'sandstone_d':  ('#b5814a', 0.66, 0.00),
    'sandstone_l':  ('#efcf9a', 0.60, 0.00),
    'granite':      ('#8d8779', 0.62, 0.00),
    'granite_d':    ('#5e5a54', 0.66, 0.00),
    'granite_l':    ('#b3ad9c', 0.60, 0.00),
    'saffron':      ('#f08a1c', 0.56, 0.00),
    'saffron_d':    ('#cf6a12', 0.60, 0.00),
    'marigold':     ('#f7b32b', 0.54, 0.00),
    'vermilion':    ('#c93a20', 0.58, 0.00),
    'kumkum':       ('#9c211b', 0.62, 0.00),
    'turmeric':     ('#e4a72b', 0.56, 0.00),
    'gold':         ('#eab43b', 0.40, 0.00),
    'brass':        ('#cc922d', 0.42, 0.00),
    'brass_l':      ('#e6b653', 0.40, 0.00),
    'bronze':       ('#9b692c', 0.46, 0.00),
    'bronze_d':     ('#6e4a21', 0.50, 0.00),
    'copper':       ('#b3612f', 0.48, 0.00),
    'teak':         ('#6b3b20', 0.62, 0.00),
    'teak_hi':      ('#935528', 0.58, 0.00),
    'teak_d':       ('#452414', 0.66, 0.00),
    'terracotta':   ('#b9512c', 0.62, 0.00),
    'terracotta_d': ('#8a3a22', 0.66, 0.00),
    'earth_red':    ('#b56a43', 0.66, 0.00),
    'earth':        ('#c99662', 0.66, 0.00),
    'earth_d':      ('#a2744a', 0.68, 0.00),
    'sand':         ('#deae6a', 0.64, 0.00),
    'sand_d':       ('#c38f50', 0.66, 0.00),
    'sand_lit':     ('#f1cc8c', 0.60, 0.00),
    'sand_relief':  ('#b57c42', 0.68, 0.00),
    'leaf':         ('#4f8f52', 0.58, 0.00),
    'leaf_d':       ('#356b45', 0.62, 0.00),
    'leaf_lit':     ('#8abf62', 0.56, 0.00),
    'leaf_yel':     ('#b0b84c', 0.56, 0.00),
    'palm':         ('#4f8442', 0.58, 0.00),
    'palm_d':       ('#2f5f36', 0.62, 0.00),
    'bark':         ('#6d4a31', 0.64, 0.00),
    'bark_d':       ('#48311f', 0.66, 0.00),
    'bark_grey':    ('#8b8377', 0.64, 0.00),
    'water':        ('#2f909a', 0.38, 0.00),
    'water_d':      ('#1d6473', 0.44, 0.00),
    'water_hi':     ('#8ad3cb', 0.32, 0.00),
    'indigo':       ('#2a3d78', 0.58, 0.00),
    'indigo_d':     ('#151d42', 0.62, 0.00),
    'peacock':      ('#1f8391', 0.56, 0.00),
    'violet':       ('#5a3a7c', 0.60, 0.00),
    'lotus_pink':   ('#e87d9c', 0.54, 0.00),
    'lotus_pale':   ('#f8c9cc', 0.54, 0.00),
    'rose':         ('#f1a3ad', 0.54, 0.00),
    'white':        ('#fdf8ec', 0.58, 0.00),
    'ink':          ('#1a1110', 0.70, 0.00),
    'black':        ('#0e0b0b', 0.70, 0.00),
    'moon':         ('#f6ecd2', 0.48, 0.00),
    'fire':         ('#ffb03a', 0.30, 2.6),
    'fire_hot':     ('#ffe28c', 0.28, 4.0),
    'glow_gold':    ('#ffd468', 0.32, 0.55),
    'glow_petal':   ('#ffb1c8', 0.34, 0.45),
    'glow_white':   ('#fff6dd', 0.30, 0.80),
    'firefly':      ('#fff3ab', 0.20, 5.0),
    'hill_far':     ('#93a9bd', 0.74, 0.00),
    'hill_near':    ('#7b9ba0', 0.72, 0.00),
    'hill_dusk':    ('#6f6a93', 0.74, 0.00),
    'cloud':        ('#f5efe4', 0.62, 0.12),
    'cloud_shade':  ('#d7d3d6', 0.66, 0.06),
    'paper':        ('#f1dfb4', 0.62, 0.00),
    'cloth_red':    ('#a8322a', 0.60, 0.00),
    'cloth_green':  ('#2f6b4f', 0.60, 0.00),
    'cloth_yel':    ('#e9b63a', 0.58, 0.00),
    'straw':        ('#d6b25e', 0.64, 0.00),
}


def srgb(hexstr):
    h = hexstr.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c]
    return (lin[0], lin[1], lin[2], 1.0)


def make_toon(name):
    m = bpy.data.materials.new('CEL | ' + name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    toon = nt.nodes.new('ShaderNodeBsdfToon')
    hexc, size, emis = PAL[name]
    c = srgb(hexc)
    toon.inputs['Color'].default_value = c
    toon.inputs['Size'].default_value = size
    toon.inputs['Smooth'].default_value = 0.06
    if emis > 0.0:
        em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = c
        em.inputs['Strength'].default_value = emis
        add = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(toon.outputs[0], add.inputs[0])
        nt.links.new(em.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs['Surface'])
    else:
        nt.links.new(toon.outputs[0], out.inputs['Surface'])
    m.diffuse_color = c
    return m


def swap_to_pbr():
    """glTF/GLB export needs Principled BSDF. Colours stay identical to the cel palette."""
    for name, (hexc, size, emis) in PAL.items():
        m = bpy.data.materials.get('CEL | ' + name)
        if not m:
            continue
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        b = nt.nodes.new('ShaderNodeBsdfPrincipled')
        b.inputs['Base Color'].default_value = srgb(hexc)
        metal = name in ('gold', 'brass', 'brass_l', 'bronze', 'bronze_d', 'copper')
        b.inputs['Roughness'].default_value = 0.32 if metal or name.startswith('water') else 0.86
        b.inputs['Metallic'].default_value = 0.75 if metal else 0.0
        if emis > 0:
            b.inputs['Emission Color'].default_value = srgb(hexc)
            b.inputs['Emission Strength'].default_value = min(emis, 2.0)
        nt.links.new(b.outputs[0], out.inputs['Surface'])


# --------------------------------------------------------------------------
# Geometry accumulator
# --------------------------------------------------------------------------
class Build:
    """Collects vertices/faces into one mesh per (group, material) bucket."""

    def __init__(self):
        self.buckets = {}
        self.mats = {}
        self.groups = []

    def add(self, group, mat, verts, faces, smooth=False, coll='Ink'):
        if group not in self.groups:
            self.groups.append(group)
        if mat not in PAL:
            raise KeyError('Unknown palette material: ' + mat)
        key = (group, mat, bool(smooth), coll)
        b = self.buckets.setdefault(key, {'v': [], 'f': []})
        off = len(b['v'])
        b['v'].extend([(float(v[0]), float(v[1]), float(v[2])) for v in verts])
        b['f'].extend([tuple(int(i) + off for i in f) for f in faces])

    def emit(self):
        cols = {}
        stats = {'objects': 0, 'verts': 0, 'faces': 0, 'materials': 0}
        for (group, mat, smooth, coll), b in self.buckets.items():
            if not b['f'] or not b['v']:
                continue
            me = bpy.data.meshes.new(group + ' | ' + mat)
            me.from_pydata(b['v'], [], b['f'])
            me.validate(verbose=False)
            me.update()
            if smooth:
                for p in me.polygons:
                    p.use_smooth = True
            m = self.mats.get(mat)
            if m is None:
                m = make_toon(mat)
                self.mats[mat] = m
            me.materials.append(m)
            ob = bpy.data.objects.new(group + ' | ' + mat, me)
            cols.setdefault(coll, []).append(ob)
            stats['objects'] += 1
            stats['verts'] += len(b['v'])
            stats['faces'] += len(b['f'])
        stats['materials'] = len(self.mats)
        for cname, obs in cols.items():
            c = bpy.data.collections.new(cname)
            bpy.context.scene.collection.children.link(c)
            for o in obs:
                c.objects.link(o)
        return stats


def _xf(verts, center, yaw=0.0, pitch=0.0, roll=0.0):
    if yaw or pitch or roll:
        M = Euler((pitch, roll, yaw), 'XYZ').to_matrix()
        return [(M @ Vector(v)) + Vector(center) for v in verts]
    c = Vector(center)
    return [Vector(v) + c for v in verts]


# --------------------------------------------------------------------------
# Primitives
# --------------------------------------------------------------------------
def P_box(b, g, mat, center, size, yaw=0.0, pitch=0.0, roll=0.0, coll='Ink'):
    sx, sy, sz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
    vs = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
          (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    fs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    b.add(g, mat, _xf(vs, center, yaw, pitch, roll), fs, False, coll)


def P_quad(b, g, mat, a, c, d, e, coll='Ink'):
    b.add(g, mat, [a, c, d, e], [(0, 1, 2, 3)], False, coll)


def P_tri(b, g, mat, a, c, d, coll='Ink'):
    b.add(g, mat, [a, c, d], [(0, 1, 2)], False, coll)


def P_cyl(b, g, mat, base, r0, r1, h, n=16, smooth=True, coll='Ink', caps=True, axis='z'):
    x, y, z = base
    vs = []
    for i in range(n):
        a = TAU * i / n
        vs.append((r0 * math.cos(a), r0 * math.sin(a), 0.0))
    for i in range(n):
        a = TAU * i / n
        vs.append((r1 * math.cos(a), r1 * math.sin(a), h))
    fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if caps:
        fs.append(tuple(range(n - 1, -1, -1)))
        fs.append(tuple(range(n, 2 * n)))
    if axis == 'z':
        vs = [(v[0] + x, v[1] + y, v[2] + z) for v in vs]
        b.add(g, mat, vs, fs, smooth, coll)
    elif axis == 'y':
        # extrude along Y; local z -> world y, local y -> world z
        vs = [(v[0] + x, v[2] + y, v[1] + z) for v in vs]
        b.add(g, mat, vs, fs, smooth, coll)
    else:
        vs = [(v[2] + x, v[1] + y, v[0] + z) for v in vs]
        b.add(g, mat, vs, fs, smooth, coll)


def P_lathe(b, g, mat, x, y, profile, z0=0.0, n=18, smooth=True, coll='Ink',
            cap_bottom=True, cap_top=True, scale=1.0):
    """profile: list of (radius, z) bottom -> top, relative to (x, y, z0)."""
    vs, fs, rings = [], [], []
    for (r, z) in profile:
        rings.append(len(vs))
        for i in range(n):
            a = TAU * i / n
            vs.append((x + r * scale * math.cos(a), y + r * scale * math.sin(a), z0 + z * scale))
    for k in range(len(profile) - 1):
        a0, a1 = rings[k], rings[k + 1]
        for i in range(n):
            j = (i + 1) % n
            fs.append((a0 + i, a0 + j, a1 + j, a1 + i))
    if cap_bottom and profile[0][0] > 1e-5:
        fs.append(tuple(rings[0] + i for i in range(n - 1, -1, -1)))
    if cap_top and profile[-1][0] > 1e-5:
        fs.append(tuple(rings[-1] + i for i in range(n)))
    b.add(g, mat, vs, fs, smooth, coll)


def P_ring(b, g, mat, x, y, z, r_in, r_out, n=40, a0=0.0, a1=TAU, coll='Ink', smooth=False):
    vs, fs = [], []
    for i in range(n):
        a = a0 + (a1 - a0) * i / n
        vs.append((x + r_in * math.cos(a), y + r_in * math.sin(a), z))
        vs.append((x + r_out * math.cos(a), y + r_out * math.sin(a), z))
    for i in range(n):
        j = (i + 1) % n
        fs.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    if abs((a1 - a0) - TAU) > 1e-6 and r_in < 1e-5:
        pass
    b.add(g, mat, vs, fs, smooth, coll)


def P_ellipsoid(b, g, mat, c, radii, n=12, rings=7, smooth=True, coll='Ink', yaw=0.0, jitter=0.0, rng=None):
    cx, cy, cz = c
    rx, ry, rz = radii
    vs, fs, starts = [], [], []
    for k in range(rings + 1):
        lat = -PI / 2 + PI * k / rings
        rr = math.cos(lat)
        zz = math.sin(lat)
        starts.append(len(vs))
        if k == 0 or k == rings:
            vs.append((0.0, 0.0, rz * zz))
        else:
            for i in range(n):
                a = TAU * i / n
                j1 = 1.0 + (rng.uniform(-jitter, jitter) if (rng and jitter) else 0.0)
                vs.append((rx * rr * math.cos(a) * j1, ry * rr * math.sin(a) * j1, rz * zz))
    for k in range(rings):
        s0, s1 = starts[k], starts[k + 1]
        for i in range(n):
            j = (i + 1) % n
            if k == 0:
                fs.append((s0, s1 + i, s1 + j))
            elif k == rings - 1:
                fs.append((s0 + i, s1, s0 + j))
            else:
                fs.append((s0 + i, s1 + i, s1 + j, s0 + j))
    vs = _xf(vs, c, yaw)
    b.add(g, mat, vs, fs, smooth, coll)


def P_torus(b, g, mat, center, R, r, n=20, m=7, axis='z', arc=TAU, smooth=True, coll='Ink', yaw=0.0):
    cx, cy, cz = center
    vs, fs = [], []
    closed = abs(arc - TAU) < 1e-6
    cnt = n if closed else n + 1
    for i in range(cnt):
        a = arc * i / n
        for j in range(m):
            t = TAU * j / m
            rr = R + r * math.cos(t)
            u = rr * math.cos(a)
            v = rr * math.sin(a)
            w = r * math.sin(t)
            if axis == 'z':
                p = (u, v, w)
            elif axis == 'y':
                p = (u, w, v)
            else:
                p = (w, u, v)
            vs.append(p)
    for i in range(n):
        i2 = (i + 1) % cnt if closed else i + 1
        for j in range(m):
            j2 = (j + 1) % m
            fs.append((i * m + j, i2 * m + j, i2 * m + j2, i * m + j2))
    vs = _xf(vs, (cx, cy, cz), yaw)
    b.add(g, mat, vs, fs, smooth, coll)


def P_tube(b, g, mat, pts, radii, n=7, smooth=True, coll='Ink', caps=True):
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(pts)
    pts = [Vector(p) for p in pts]
    vs, fs = [], []
    for k, p in enumerate(pts):
        if k == 0:
            t = pts[1] - p
        elif k == len(pts) - 1:
            t = p - pts[k - 1]
        else:
            t = pts[k + 1] - pts[k - 1]
        if t.length < 1e-9:
            t = Vector((0, 0, 1))
        t.normalize()
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.92 else Vector((1, 0, 0))
        u = t.cross(ref).normalized()
        v = t.cross(u).normalized()
        for i in range(n):
            a = TAU * i / n
            vs.append(tuple(p + u * (radii[k] * math.cos(a)) + v * (radii[k] * math.sin(a))))
    for k in range(len(pts) - 1):
        a0, a1 = k * n, (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            fs.append((a0 + i, a0 + j, a1 + j, a1 + i))
    if caps:
        fs.append(tuple(range(n - 1, -1, -1)))
        fs.append(tuple(range((len(pts) - 1) * n, len(pts) * n)))
    b.add(g, mat, vs, fs, smooth, coll)


def P_disc_y(b, g, mat, center, radius, depth, n=36, bulge=0.14, rings=(0.0, 0.35, 0.72, 0.9, 1.0), smooth=True, coll='Ink', front=-1.0):
    """Gong / disc facing -Y (front) with a shallow convex bulge."""
    cx, cy, cz = center
    vs, fs, st = [], [], []
    for k, f in enumerate(rings):
        rr = radius * f
        dy = front * (depth * 0.5 + bulge * (1.0 - f) * 0.5)
        st.append(len(vs))
        for i in range(n):
            a = TAU * i / n
            vs.append((cx + rr * math.cos(a), cy + dy, cz + rr * math.sin(a)))
    for k in range(len(rings) - 1):
        a0, a1 = st[k], st[k + 1]
        for i in range(n):
            j = (i + 1) % n
            if k == 0:
                fs.append((a0, a1 + i, a1 + j))
            else:
                fs.append((a0 + i, a1 + i, a1 + j, a0 + j))
    # back face (flat) as fan from rim
    rim = st[-1]
    bc = len(vs)
    vs.append((cx, cy - front * depth * 0.5, cz))
    for i in range(n):
        j = (i + 1) % n
        fs.append((rim + j, rim + i, bc))
    b.add(g, mat, vs, fs, smooth, coll)


# --------------------------------------------------------------------------
# Architectural vocabulary
# --------------------------------------------------------------------------
def pillar(b, g, x, y, h, mat='marble', band='gold', r=0.2, z0=0.0, plinth='granite_d',
           brackets=True, square_base=True):
    """Deccan/Telugu carved pillar: square plinth, lotus base, shaft, bands, flaring capital."""
    if square_base:
        P_box(b, g, plinth, (x, y, z0 + 0.12), (r * 3.0, r * 3.0, 0.24))
        P_box(b, g, mat, (x, y, z0 + 0.29), (r * 2.5, r * 2.5, 0.12))
    P_lathe(b, g, mat, x, y, [(r * 1.20, 0.0), (r * 1.42, 0.06), (r * 1.50, 0.13),
                              (r * 1.22, 0.20), (r * 1.42, 0.27), (r * 1.16, 0.34)], z0=z0 + 0.35, n=14)
    sh0 = z0 + 0.69
    sh1 = z0 + h - 0.66
    P_cyl(b, g, mat, (x, y, sh0), r * 1.00, r * 0.92, sh1 - sh0, n=14)
    for zz in (sh0 + 0.04, sh0 + (sh1 - sh0) * 0.5, sh1 - 0.12):
        P_cyl(b, g, band, (x, y, zz), r * 1.035, r * 1.035, 0.075, n=14)
    P_lathe(b, g, mat, x, y, [(r * 0.92, 0.0), (r * 1.10, 0.07), (r * 1.32, 0.19),
                              (r * 1.52, 0.34), (r * 1.60, 0.44)], z0=sh1, n=14)
    P_box(b, g, mat, (x, y, z0 + h - 0.11), (r * 3.1, r * 3.1, 0.22))
    if brackets:
        for s in (-1, 1):
            P_box(b, g, mat, (x + s * r * 1.35, y, z0 + h + 0.02), (r * 1.7, r * 1.15, 0.20))
            P_box(b, g, band, (x + s * r * 1.35, y, z0 + h + 0.13), (r * 1.5, r * 1.0, 0.05))


def roof_tiles(b, g, x0, x1, y_ridge, z_ridge, y_eave_a, y_eave_b, z_eave,
               tile='terracotta', tile_hi='terracotta_d', ridge='teak_d', step=0.62,
               quad_mat=None):
    """Sloped roof with ridge along X; two slopes down to y_eave_a / y_eave_b."""
    top = quad_mat or 'terracotta'
    P_quad(b, g, top, (x0, y_ridge, z_ridge), (x1, y_ridge, z_ridge),
           (x1, y_eave_b, z_eave), (x0, y_eave_b, z_eave))
    P_quad(b, g, top, (x1, y_ridge, z_ridge), (x0, y_ridge, z_ridge),
           (x0, y_eave_a, z_eave), (x1, y_eave_a, z_eave))
    P_box(b, g, ridge, ((x0 + x1) / 2, y_ridge, z_ridge + 0.10), (x1 - x0 + 0.5, 0.34, 0.26))
    P_box(b, g, ridge, ((x0 + x1) / 2, y_eave_a, z_eave - 0.04), (x1 - x0 + 0.3, 0.16, 0.22))
    P_box(b, g, ridge, ((x0 + x1) / 2, y_eave_b, z_eave - 0.04), (x1 - x0 + 0.3, 0.16, 0.22))
    x = x0 + 0.3
    k = 0
    while x < x1:
        for ey in (y_eave_a, y_eave_b):
            P_tube(b, g, tile_hi if k % 2 else tile,
                   [(x, y_ridge, z_ridge + 0.07), (x, (y_ridge + ey) / 2, (z_ridge + z_eave) / 2 + 0.07),
                    (x, ey, z_eave + 0.07)], 0.065, n=5, caps=False)
        x += step
        k += 1
    # upturned ridge finials
    for xx in (x0, x1):
        P_lathe(b, g, 'gold', xx, y_ridge, [(0.14, 0.0), (0.10, 0.12), (0.16, 0.24), (0.05, 0.42), (0.0, 0.5)],
                z0=z_ridge + 0.14, n=8)


def chajja(b, g, cx, y, z, w, depth=0.9, drop=0.34, tile='terracotta', ridge='teak_d', facing=-1.0):
    """Sloping eave projecting from a wall toward the viewer side (facing=-1 -> -Y)."""
    ye = y + facing * depth
    ze = z - drop
    P_quad(b, g, tile, (cx - w / 2, y, z), (cx + w / 2, y, z), (cx + w / 2, ye, ze), (cx - w / 2, ye, ze))
    P_box(b, g, ridge, (cx, ye, ze - 0.02), (w + 0.1, 0.12, 0.14))
    x = cx - w / 2 + 0.25
    while x < cx + w / 2:
        P_tube(b, g, tile, [(x, y, z + 0.05), (x, ye, ze + 0.05)], 0.05, n=5, caps=False)
        x += 0.55


def door_teak(b, g, cx, y, z0, w, h, facing=-1.0, frame='teak_hi', leaf='teak', studs='gold', leaves=2):
    """Closed carved teak door on plane y facing -Y (or +Y if facing=1)."""
    fy = y + facing * 0.02
    # frame
    P_box(b, g, frame, (cx - w / 2 - 0.12, y, z0 + h / 2), (0.24, 0.34, h + 0.3))
    P_box(b, g, frame, (cx + w / 2 + 0.12, y, z0 + h / 2), (0.24, 0.34, h + 0.3))
    P_box(b, g, frame, (cx, y, z0 + h + 0.16), (w + 0.5, 0.38, 0.30))
    P_box(b, g, 'gold', (cx, y + facing * 0.06, z0 + h + 0.17), (w + 0.3, 0.12, 0.08))
    # threshold
    P_box(b, g, 'granite_d', (cx, y + facing * 0.05, z0 + 0.06), (w + 0.42, 0.46, 0.12))
    P_box(b, g, leaf, (cx, fy, z0 + h / 2 + 0.05), (w, 0.12, h - 0.08))
    lw = w / leaves
    for k in range(leaves):
        lx = cx - w / 2 + lw * (k + 0.5)
        for j in range(1, 5):
            P_box(b, g, 'teak_d' if j % 2 else 'teak_hi', (lx, fy + facing * 0.065, z0 + 0.12 + (h - 0.2) * j / 5),
                  (lw * 0.86, 0.035, 0.05))
        # brass studs grid
        for ix in range(3):
            for iz in range(4):
                sx = lx + (ix - 1) * lw * 0.28
                sz = z0 + 0.5 + iz * (h - 1.0) / 3.0
                P_ellipsoid(b, g, studs, (sx, fy + facing * 0.08, sz), (0.045, 0.035, 0.045), n=6, rings=4)
    # centre seam
    P_box(b, g, 'teak_d', (cx, y + facing * 0.085, z0 + h / 2 + 0.04), (0.03, 0.03, h - 0.14))
    # hanging brass ring handles
    for s in (-1, 1):
        P_torus(b, g, 'brass_l', (cx + s * 0.16, y + facing * 0.13, z0 + h * 0.47), 0.075, 0.018, n=12, m=5, axis='y')


def flag(b, g, x, y, z0, pole_h, mat='saffron', border='marigold', length=1.7, height=0.62,
         yaw=-0.35, phase=0.0, pole_mat='brass'):
    """Tall flagstaff with a waving pennant facing the camera."""
    P_lathe(b, g, pole_mat, x, y, [(0.10, 0.0), (0.075, 0.08), (0.05, 0.2), (0.038, 0.42), (0.028, pole_h)],
            z0=z0, n=10)
    P_lathe(b, g, 'gold', x, y, [(0.10, 0.0), (0.13, 0.07), (0.06, 0.16), (0.085, 0.24), (0.0, 0.36)],
            z0=z0 + pole_h - 0.02, n=10)
    cy, sy = math.cos(yaw), math.sin(yaw)
    nseg = 8
    zt = z0 + pole_h - 0.12
    for i in range(nseg):
        t0, t1 = i / nseg, (i + 1) / nseg
        def wave(t, row):
            L = length * t * (0.86 if row else 1.0)
            w = 0.14 * math.sin(TAU * 1.15 * t + phase + row * 0.5) * t
            return L, w
        (L0, w0) = wave(t0, 0)
        (L1, w1) = wave(t1, 0)
        h0, h1 = height, height * (1.09 if t0 > 0.35 else 1.0)
        def pt(L, w, h):
            return (x + L * cy - w * sy, y + L * sy + w * cy, zt - h)
        a = pt(L0, w0, 0.0)
        c = pt(L1, w1, 0.0)
        d = pt(L1, w1, h1 * (1.0 - 0.0))
        e = pt(L0, w0, h0)
        P_quad(b, g, mat, a, c, d, e)
        # border band at the lower edge and swallow tail tip
        bl = 0.10
        P_quad(b, g, border, pt(L0, w0, h0), pt(L1, w1, h1), pt(L1, w1, h1 - bl), pt(L0, w0, h0 - bl))
    return (x + length * 0.5 * cy, y + length * 0.5 * sy, zt - height * 0.55)


def lamp_stand(b, g, x, y, z0=0.0, h=1.55, mat='brass', scale=1.0, flame=True):
    """Tall brass deepam (oil lamp) with a teardrop flame. Returns flame point for lights."""
    s = scale
    prof = [(0.17, 0.0), (0.15, 0.05), (0.09, 0.10), (0.065, 0.28), (0.075, 0.42), (0.12, 0.48),
            (0.075, 0.55), (0.05, 0.72), (0.06, (h - 0.42) / s), (0.10, (h - 0.36) / s),
            (0.09, (h - 0.30) / s), (0.26, (h - 0.24) / s), (0.29, (h - 0.20) / s),
            (0.13, (h - 0.17) / s), (0.04, (h - 0.15) / s), (0.0, (h - 0.14) / s)]
    P_lathe(b, g, mat, x, y, [(r, z * s) for r, z in prof], z0=z0, n=12)
    if flame:
        fz = z0 + (h - 0.14) * s
        P_lathe(b, g, 'fire', x, y, [(0.055 * s, 0.0), (0.075 * s, 0.05 * s), (0.045 * s, 0.14 * s), (0.0, 0.30 * s)],
                z0=fz, n=8)
        P_lathe(b, g, 'fire_hot', x, y, [(0.028 * s, 0.0), (0.038 * s, 0.04 * s), (0.0, 0.16 * s)], z0=fz + 0.02, n=7)
        return (x, y, fz + 0.16 * s)
    return None


def hanging_lamp(b, g, x, y, z_top, drop=0.8, s=0.7):
    P_tube(b, g, 'brass', [(x, y, z_top), (x, y, z_top - drop)], 0.018, n=5)
    P_lathe(b, g, 'brass', x, y, [(0.0, 0.0), (0.10 * s, -0.03 * s), (0.16 * s, -0.10 * s), (0.22 * s, -0.16 * s),
                                  (0.24 * s, -0.20 * s), (0.16 * s, -0.20 * s), (0.06 * s, -0.14 * s), (0.02 * s, -0.06 * s)],
            z0=z_top - drop, n=12)
    P_lathe(b, g, 'fire', x, y, [(0.05 * s, 0.0), (0.065 * s, 0.05 * s), (0.0, 0.18 * s)], z0=z_top - drop - 0.16 * s, n=7)
    return (x, y, z_top - drop - 0.08)


def water_pot(b, g, x, y, z0=0.0, s=1.0, mat='brass', lid=False, yaw=0.0):
    """Indian rounded water pot (gargara / kalash) with narrow neck and flared rim."""
    prof = [(0.0, 0.0), (0.115, 0.0), (0.17, 0.035), (0.235, 0.14), (0.255, 0.27), (0.235, 0.39),
            (0.175, 0.475), (0.115, 0.52), (0.105, 0.555), (0.15, 0.585), (0.165, 0.61),
            (0.14, 0.615), (0.10, 0.57), (0.09, 0.53)]
    P_lathe(b, g, mat, x, y, [(r * s, z * s) for r, z in prof], z0=z0, n=14, cap_top=False)
    P_lathe(b, g, 'black' if mat != 'black' else 'indigo_d', x, y, [(0.001, 0.0), (0.105 * s, 0.0)], z0=z0 + 0.55 * s, n=12)
    if lid:
        P_lathe(b, g, mat if mat != 'brass' else 'brass_l', x, y, [(0.115 * s, 0.0), (0.15 * s, 0.05 * s), (0.10 * s, 0.09 * s),
                                                                 (0.06 * s, 0.10 * s), (0.04 * s, 0.14 * s), (0.0, 0.17 * s)],
                z0=z0 + 0.60 * s, n=12)
        # coconut + mango leaves for a kalash
        P_ellipsoid(b, g, 'bark', (x, y, z0 + (0.60 + 0.24) * s), (0.075 * s, 0.075 * s, 0.085 * s), n=8, rings=5)
        for i in range(5):
            a = TAU * i / 5 + 0.3
            P_ellipsoid(b, g, 'leaf_lit', (x + 0.13 * s * math.cos(a), y + 0.13 * s * math.sin(a), z0 + 0.66 * s),
                        (0.10 * s, 0.035 * s, 0.012 * s), n=6, rings=4, yaw=a)
    return z0 + 0.615 * s


def kalash(b, g, x, y, z0=0.0, s=0.55):
    P_lathe(b, g, 'brass', x, y, [(0.11, 0.0), (0.09, 0.02), (0.13, 0.07), (0.17, 0.15), (0.16, 0.23),
                                  (0.10, 0.29), (0.075, 0.31), (0.12, 0.35), (0.13, 0.37), (0.10, 0.37)],
            z0=z0, n=12, scale=s)
    P_ellipsoid(b, g, 'leaf_lit', (x, y, z0 + 0.41 * s), (0.13 * s, 0.13 * s, 0.05 * s), n=8, rings=4)
    P_ellipsoid(b, g, 'bark', (x, y, z0 + 0.47 * s), (0.065 * s, 0.065 * s, 0.08 * s), n=8, rings=4)


def garland(b, g, p1, p2, sag=0.55, n=26, r=0.062, mats=('marigold', 'saffron', 'marigold', 'turmeric'), seed=1, coll='Ink'):
    rng = random.Random(seed)
    for i in range(n):
        t = (i + 0.5) / n
        x = p1[0] + (p2[0] - p1[0]) * t
        y = p1[1] + (p2[1] - p1[1]) * t
        z = p1[2] + (p2[2] - p1[2]) * t - sag * 4 * t * (1 - t)
        rr = r * rng.uniform(0.85, 1.18)
        P_ellipsoid(b, g, mats[i % len(mats)], (x, y, z), (rr, rr, rr), n=6, rings=4, coll=coll)


def torana(b, g, cx, y, z0, w, h, mat='marble', band='gold', post_r=0.26, finial=True,
           garland_mat=True):
    """Twin-pillar gateway with carved lintel, gold finials and a marigold toran."""
    for s in (-1, 1):
        pillar(b, g, cx + s * w / 2, y, h, mat=mat, band=band, r=post_r, z0=z0, plinth='granite_d')
    P_box(b, g, mat, (cx, y, z0 + h + 0.28), (w + 1.3, 0.42, 0.42))
    P_box(b, g, band, (cx, y, z0 + h + 0.50), (w + 0.9, 0.34, 0.09))
    P_box(b, g, mat, (cx, y, z0 + h + 0.66), (w * 0.55, 0.34, 0.26))
    if finial:
        for s in (-1, 1):
            P_lathe(b, g, 'gold', cx + s * (w / 2 + 0.25), y, [(0.16, 0.0), (0.22, 0.08), (0.10, 0.2), (0.14, 0.32), (0.0, 0.46)],
                    z0=z0 + h + 0.48, n=10)
    if garland_mat:
        garland(b, g, (cx - w / 2, y - 0.25, z0 + h + 0.18), (cx + w / 2, y - 0.25, z0 + h + 0.18), sag=0.55, n=30, r=0.075)


def rangoli(b, g, cx, cy, z, R, mats=('white', 'vermilion', 'turmeric', 'marigold', 'white'),
            petals=16, seed=3, coll='Ink'):
    """Flat floor kolam/muggu: concentric rings, petal dots and an outer lamp dot ring."""
    rng = random.Random(seed)
    radii = [R, R * 0.86, R * 0.70, R * 0.55, R * 0.38, R * 0.22]
    for i in range(len(radii) - 1):
        P_ring(b, g, mats[i % len(mats)], cx, cy, z + 0.006 + i * 0.001, radii[i + 1], radii[i + 1] + R * 0.028, n=48, coll=coll)
    for i in range(petals):
        a = TAU * i / petals
        rr = R * 0.62
        px, py = cx + rr * math.cos(a), cy + rr * math.sin(a)
        P_ellipsoid(b, g, mats[(i + 1) % len(mats)], (px, py, z + 0.008), (R * 0.075, R * 0.032, 0.008), n=6, rings=4, yaw=a, coll=coll)
        px, py = cx + R * 0.93 * math.cos(a + PI / petals), cy + R * 0.93 * math.sin(a + PI / petals)
        P_ring(b, g, 'marigold', px, py, z + 0.012, 0.0, R * 0.032, n=8, coll=coll)
    P_ring(b, g, 'vermilion', cx, cy, z + 0.012, R * 0.12, R * 0.17, n=24, coll=coll)
    P_ring(b, g, 'white', cx, cy, z + 0.014, R * 0.045, R * 0.08, n=16, coll=coll)


# --------------------------------------------------------------------------
# Vegetation & landscape
# --------------------------------------------------------------------------
def leaf_blob(b, g, c, radii, mats, rng, n=10, rings=6, yaw=0.0, jitter=0.10, coll='Ink'):
    P_ellipsoid(b, g, rng.choice(mats), c, radii, n=n, rings=rings, yaw=yaw, jitter=jitter, rng=rng, coll=coll)


def tree_round(b, g, x, y, z0, h, r, seed=1, mats=('leaf_d', 'leaf', 'leaf_lit'), trunk='bark', trunk_r=None,
               canopy_n=11, coll='Ink', canopy_drop=0.0):
    """Neem / tamarind style round canopy tree."""
    rng = random.Random(seed)
    tr = trunk_r or max(0.18, h * 0.045)
    lean = rng.uniform(-0.4, 0.4)
    spine = [(x, y, z0), (x + lean * 0.35, y + rng.uniform(-0.2, 0.2), z0 + h * 0.35),
             (x + lean * 0.7, y + rng.uniform(-0.25, 0.25), z0 + h * 0.62)]
    P_tube(b, g, trunk, spine, [tr * 1.35, tr, tr * 0.72], n=8, coll=coll)
    top = Vector(spine[-1])
    for k in range(5):
        a = TAU * k / 5 + rng.uniform(-0.3, 0.3)
        tip = top + Vector((math.cos(a) * r * 0.62, math.sin(a) * r * 0.62, h * rng.uniform(0.14, 0.3)))
        mid = top + Vector((math.cos(a) * r * 0.28, math.sin(a) * r * 0.28, h * 0.12))
        P_tube(b, g, trunk, [tuple(top), tuple(mid), tuple(tip)], [tr * 0.5, tr * 0.34, tr * 0.14], n=6, coll=coll)
    cy = z0 + h * 0.82 - canopy_drop
    for k in range(canopy_n):
        a = TAU * k * 0.618 + rng.uniform(-0.4, 0.4)
        d = r * rng.uniform(0.15, 0.78)
        cz = cy + rng.uniform(-r * 0.32, r * 0.36)
        leaf_blob(b, g, (x + math.cos(a) * d, y + math.sin(a) * d, cz),
                  (r * rng.uniform(0.42, 0.66), r * rng.uniform(0.42, 0.66), r * rng.uniform(0.30, 0.44)),
                  mats, rng, n=10, rings=6, yaw=rng.uniform(0, TAU), coll=coll)


def banyan(b, g, x, y, z0, h, r, seed=5, roots=22, coll='Ink', mats=('leaf_d', 'leaf', 'leaf_lit', 'leaf_d')):
    """Giant banyan with buttress trunk, aerial roots curtains and a wide canopy."""
    rng = random.Random(seed)
    tr = max(0.5, h * 0.075)
    P_lathe(b, g, 'bark_grey', x, y, [(tr * 2.0, 0.0), (tr * 1.5, 0.35), (tr * 1.15, 1.4), (tr, h * 0.32), (tr * 0.7, h * 0.5)],
            z0=z0, n=14, coll=coll)
    for k in range(6):
        a = TAU * k / 6 + 0.2
        P_tube(b, g, 'bark_grey', [(x + tr * 1.9 * math.cos(a), y + tr * 1.9 * math.sin(a), z0),
                                   (x + tr * 1.15 * math.cos(a), y + tr * 1.15 * math.sin(a), z0 + 0.5),
                                   (x + tr * 0.7 * math.cos(a), y + tr * 0.7 * math.sin(a), z0 + 1.9)],
               [tr * 0.55, tr * 0.42, tr * 0.34], n=7, coll=coll)
    # great limbs
    limbs = []
    for k in range(7):
        a = TAU * k / 7 + rng.uniform(-0.25, 0.25)
        d = r * rng.uniform(0.55, 0.92)
        p0 = (x, y, z0 + h * 0.38)
        p1 = (x + math.cos(a) * d * 0.45, y + math.sin(a) * d * 0.45, z0 + h * 0.60)
        p2 = (x + math.cos(a) * d, y + math.sin(a) * d, z0 + h * rng.uniform(0.68, 0.8))
        P_tube(b, g, 'bark_grey', [p0, p1, p2], [tr * 0.55, tr * 0.36, tr * 0.16], n=7, coll=coll)
        limbs.append((p1, p2, a, d))
    # canopy clusters
    for k in range(18):
        a = TAU * k * 0.618 + rng.uniform(-0.3, 0.3)
        d = r * rng.uniform(0.12, 0.95)
        cz = z0 + h * rng.uniform(0.76, 0.95)
        leaf_blob(b, g, (x + math.cos(a) * d, y + math.sin(a) * d, cz),
                  (r * rng.uniform(0.34, 0.56), r * rng.uniform(0.34, 0.56), r * rng.uniform(0.20, 0.30)),
                  mats, rng, n=10, rings=6, yaw=rng.uniform(0, TAU), coll=coll)
    # hanging aerial roots
    for k in range(roots):
        _, p2, a, d = rng.choice(limbs)
        t = rng.uniform(0.35, 0.98)
        rx = x + (p2[0] - x) * t + rng.uniform(-0.6, 0.6)
        ry = y + (p2[1] - y) * t + rng.uniform(-0.6, 0.6)
        rz = z0 + h * rng.uniform(0.62, 0.74)
        length = rz - z0 - rng.uniform(0.1, 2.6)
        if length < 1.0:
            continue
        rr = rng.uniform(0.05, 0.13)
        mid = (rx + rng.uniform(-0.25, 0.25), ry + rng.uniform(-0.25, 0.25), rz - length * 0.55)
        P_tube(b, g, 'bark', [(rx, ry, rz), mid, (rx + rng.uniform(-0.15, 0.15), ry + rng.uniform(-0.15, 0.15), rz - length)],
               [rr * 1.2, rr * 0.8, rr * 0.5], n=5, coll=coll)


def acacia(b, g, x, y, z0, h, r, seed=2, coll='Ink', mats=('leaf_d', 'leaf', 'leaf_yel')):
    """Dry umbrella-thorn acacia for the desert."""
    rng = random.Random(seed)
    lean = rng.uniform(-0.8, 0.8)
    fork = (x + lean * 0.5, y, z0 + h * 0.5)
    P_tube(b, g, 'bark_d', [(x, y, z0), (x + lean * 0.25, y + 0.1, z0 + h * 0.26), fork],
           [0.26, 0.19, 0.15], n=7, coll=coll)
    for k in range(4):
        a = TAU * k / 4 + rng.uniform(-0.4, 0.4)
        tip = (fork[0] + math.cos(a) * r * 0.62, fork[1] + math.sin(a) * r * 0.62, z0 + h * rng.uniform(0.86, 1.0))
        mid = (fork[0] + math.cos(a) * r * 0.3, fork[1] + math.sin(a) * r * 0.3, z0 + h * 0.72)
        P_tube(b, g, 'bark_d', [fork, mid, tip], [0.13, 0.085, 0.04], n=6, coll=coll)
    for k in range(9):
        a = TAU * k * 0.618
        d = r * rng.uniform(0.15, 0.85)
        leaf_blob(b, g, (fork[0] + math.cos(a) * d, fork[1] + math.sin(a) * d, z0 + h * rng.uniform(0.92, 1.02)),
                  (r * rng.uniform(0.30, 0.46), r * rng.uniform(0.30, 0.46), r * rng.uniform(0.10, 0.16)),
                  mats, rng, n=10, rings=5, yaw=rng.uniform(0, TAU), coll=coll)


def palm(b, g, x, y, z0, h, lean=0.8, yaw=0.3, seed=1, coll='Ink'):
    rng = random.Random(seed)
    cy, sy = math.cos(yaw), math.sin(yaw)
    pts = [(x, y, z0), (x + lean * 0.25 * cy, y + lean * 0.25 * sy, z0 + h * 0.35),
           (x + lean * 0.65 * cy, y + lean * 0.65 * sy, z0 + h * 0.72),
           (x + lean * cy, y + lean * sy, z0 + h)]
    P_tube(b, g, 'bark', pts, [0.30, 0.24, 0.19, 0.14], n=8, coll=coll)
    top = Vector(pts[-1])
    for k in range(11):
        a = TAU * k / 11 + rng.uniform(-0.15, 0.15)
        L = rng.uniform(2.1, 2.9)
        up = rng.uniform(0.3, 0.9)
        prev = None
        for j in range(5):
            t = j / 4
            p = top + Vector((math.cos(a) * L * t, math.sin(a) * L * t, up * t - 1.25 * t * t))
            w = 0.34 * math.sin(PI * (0.12 + 0.86 * t)) + 0.03
            side = Vector((-math.sin(a), math.cos(a), 0.0))
            l = tuple(p - side * w)
            r = tuple(p + side * w)
            if prev:
                P_quad(b, g, 'palm' if k % 2 else 'palm_d', prev[0], prev[1], r, l)
            prev = (l, r)
    for k in range(5):
        a = TAU * k / 5
        P_ellipsoid(b, g, 'bark', (top.x + 0.22 * math.cos(a), top.y + 0.22 * math.sin(a), top.z - 0.18),
                    (0.16, 0.16, 0.17), n=7, rings=4, coll=coll)


def flower_bush(b, g, x, y, z0, r, seed=1, leaf_mats=('leaf_d', 'leaf', 'leaf_lit'), flower='marigold', coll='Ink'):
    rng = random.Random(seed)
    for k in range(6):
        a = TAU * k / 6 + rng.uniform(-0.4, 0.4)
        d = r * rng.uniform(0.1, 0.55)
        P_ellipsoid(b, g, rng.choice(leaf_mats), (x + math.cos(a) * d, y + math.sin(a) * d, z0 + r * rng.uniform(0.5, 0.95)),
                    (r * 0.55, r * 0.55, r * rng.uniform(0.45, 0.65)), n=8, rings=5, jitter=0.13, rng=rng, coll=coll)
    for k in range(14):
        a = rng.uniform(0, TAU)
        d = r * rng.uniform(0.15, 0.78)
        P_ellipsoid(b, g, flower, (x + math.cos(a) * d, y + math.sin(a) * d, z0 + r * rng.uniform(0.75, 1.25)),
                    (0.07, 0.07, 0.06), n=6, rings=4, coll=coll)


def hills(b, g, specs, coll='Backdrop'):
    """Distant rounded hills; specs: (x, y, width, depth, height, mat)."""
    for i, (x, y, w, d, h, mat) in enumerate(specs):
        P_ellipsoid(b, g, mat, (x, y, -h * 0.25), (w, d, h), n=14, rings=7, coll=coll)


def cloud_sea(b, g, specs, coll='Backdrop'):
    """Flattened cloud banks; specs: (x, y, z, width, depth, height, mat)."""
    for (x, y, z, w, d, h, mat) in specs:
        P_ellipsoid(b, g, mat, (x, y, z), (w, d, h), n=12, rings=6, coll=coll)


def petal(b, g, mat, base, yaw, length, width, rise, curl, cup=0.22, seg=7, across=4, thick=None, thick_gap=0.14):
    """Curved lotus petal opening from base along yaw (radians); optional underside material."""
    bx, by, bz = base
    cu, su = math.cos(yaw), math.sin(yaw)
    rows = []
    for i in range(seg + 1):
        t = i / seg
        dist = length * t
        z = bz + rise * (t ** 1.55) - curl * (t ** 3.0) * (rise / max(0.2, rise))
        w = width * (math.sin(PI * min(1.0, 0.08 + t * 0.96)) ** 0.72) + 0.025
        row = []
        for j in range(across + 1):
            u = -1.0 + 2.0 * j / across
            cx = bx + cu * dist - su * (u * w * 0.5)
            cy = by + su * dist + cu * (u * w * 0.5)
            cz = z + cup * (1.0 - u * u) * math.sin(PI * min(1.0, t * 1.08))
            row.append((cx, cy, cz))
        rows.append(row)
    for i in range(seg):
        for j in range(across):
            a, c, d, e = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
            P_quad(b, g, mat, a, c, d, e)
    if thick:
        for i in range(seg):
            for j in range(across):
                a, c, d, e = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                dz = thick_gap
                P_quad(b, g, thick, (a[0], a[1], a[2] - dz), (e[0], e[1], e[2] - dz), (d[0], d[1], d[2] - dz), (c[0], c[1], c[2] - dz))
        # close the outer edge so the petal reads as thick stone
        for i in range(seg):
            for j in (0, across):
                a, e = rows[i][j], rows[i + 1][j]
                P_quad(b, g, thick, a, e, (e[0], e[1], e[2] - thick_gap), (a[0], a[1], a[2] - thick_gap))


# --------------------------------------------------------------------------
# Scene, lights, camera, render, export
# --------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_world(top_hex, horizon_hex, ambient_hex, ambient_strength, cam_strength=1.0, y_mid=0.46):
    w = bpy.data.worlds.new('ARKIES sky')
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Window'], sep.inputs[0])
    mp = nt.nodes.new('ShaderNodeMapRange')
    mp.inputs['From Min'].default_value = y_mid
    mp.inputs['From Max'].default_value = 0.92
    nt.links.new(sep.outputs['Y'], mp.inputs['Value'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = srgb(horizon_hex)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = srgb(top_hex)
    nt.links.new(mp.outputs['Result'], ramp.inputs['Fac'])
    bg_cam = nt.nodes.new('ShaderNodeBackground')
    nt.links.new(ramp.outputs['Color'], bg_cam.inputs['Color'])
    bg_cam.inputs['Strength'].default_value = cam_strength
    bg_amb = nt.nodes.new('ShaderNodeBackground')
    bg_amb.inputs['Color'].default_value = srgb(ambient_hex)
    bg_amb.inputs['Strength'].default_value = ambient_strength
    lp = nt.nodes.new('ShaderNodeLightPath')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
    nt.links.new(bg_amb.outputs[0], mix.inputs[1])
    nt.links.new(bg_cam.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    bpy.context.scene.world = w


def add_light(name, kind, loc, energy, color=(1, 1, 1), target=None, size=None, angle=None):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = color
    if kind == 'SUN':
        d.angle = angle if angle is not None else math.radians(4)
    elif kind == 'AREA':
        d.size = size or 4.0
    elif kind == 'POINT':
        d.shadow_soft_size = size or 0.2
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def add_sun(name, azimuth_deg, elevation_deg, energy, color=(1, 1, 1), angle=3.0):
    """Sun light: azimuth measured from +Y (camera looks toward +Y) clockwise; elevation up."""
    az = math.radians(azimuth_deg)
    el = math.radians(elevation_deg)
    # direction FROM scene TOWARD sun
    dirv = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    d = bpy.data.lights.new(name, 'SUN')
    d.energy = energy
    d.color = color
    d.angle = math.radians(angle)
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = dirv * 40
    # sun points along its -Z; make -Z = -dirv (toward origin)
    o.rotation_euler = (-dirv).to_track_quat('-Z', 'Y').to_euler()
    return o


def add_camera(name, loc, target, lens=28.0, sensor=36.0, shift_y=0.0):
    c = bpy.data.cameras.new(name)
    c.lens = lens
    c.sensor_width = sensor
    c.shift_y = shift_y
    c.clip_start = 0.05
    c.clip_end = 500.0
    o = bpy.data.objects.new(name, c)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def setup_render(res_x, res_y, samples, ink_hex='#1d1310', line_px=1.25, crease_deg=132.0, threads=0):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.adaptive_threshold = 0.06
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 40
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.render.film_transparent = False
    if threads:
        sc.render.threads_mode = 'FIXED'
        sc.render.threads = threads
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = 'ABSOLUTE'
    sc.render.line_thickness = 1.0
    vl = sc.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    for old in list(fs.linesets):
        fs.linesets.remove(old)
    ls = fs.linesets.new('ARC Ink lines')
    ls.select_by_collection = True
    ls.collection = bpy.data.collections.get('Ink')
    ls.collection_negation = 'INCLUSIVE'
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    ls.select_contour = True
    ls.select_edge_mark = False
    ls.select_material_boundary = False
    fs.crease_angle = math.radians(crease_deg)
    st = bpy.data.linestyles.new('ARC Ink')
    st.color = srgb(ink_hex)[:3]
    st.thickness = line_px
    st.alpha = 1.0
    ls.linestyle = st


def render_still(path, cam, res_x, res_y, samples):
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.cycles.samples = samples
    sc.render.filepath = str(path)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    return round(time.time() - t0, 1)


def scene_bounds():
    """World-space bounds of all mesh objects in the Ink collection (metres)."""
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.endswith(' | '):
            continue
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            lo.x, lo.y, lo.z = min(lo.x, w.x), min(lo.y, w.y), min(lo.z, w.z)
            hi.x, hi.y, hi.z = max(hi.x, w.x), max(hi.y, w.y), max(hi.z, w.z)
    return [round(lo.x, 2), round(lo.y, 2), round(lo.z, 2)], [round(hi.x, 2), round(hi.y, 2), round(hi.z, 2)]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

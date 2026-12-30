"""ARKIES Freebuff location V2 helpers | organic terrain, strata rock, foliage, architecture.

Used by the V2 scene modules only (scene_water_stairs.py, scene_desert.py).
The original arkies_cel.py toolkit stays byte-identical for the other four
location candidates. All geometry is built procedurally in metres; no
external asset, texture or paid service is used.
"""
import math
import random
from mathutils import Vector
from arkies_cel import *


# --------------------------------------------------------------------------
# small maths helpers
# --------------------------------------------------------------------------
def clamp(v, a, b):
    return a if v < a else b if v > b else v


def smoothstep(a, b, x):
    if a == b:
        return 0.0 if x < a else 1.0
    t = clamp((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(a, b, t):
    return a + (b - a) * t


def fbm(x, y, seed=0.0):
    return (math.sin(x * 0.9 + seed) * math.sin(y * 0.7 - seed * 1.3)
            + 0.50 * math.sin(x * 1.9 + y * 1.3 + seed * 2.1)
            + 0.25 * math.sin(x * 3.7 - y * 2.9 + seed * 0.7)) / 1.75


def make_axis(lo, hi, dense_lo, dense_hi, dense_step, growth=1.32, max_step=42.0):
    xs = []
    n = max(1, int(round((dense_hi - dense_lo) / dense_step)))
    for i in range(n + 1):
        xs.append(dense_lo + (dense_hi - dense_lo) * i / n)
    step = dense_step
    x = dense_hi
    while x < hi - 1e-6:
        step = min(step * growth, max_step)
        x = min(hi, x + step)
        xs.append(x)
    step = dense_step
    x = dense_lo
    while x > lo + 1e-6:
        step = min(step * growth, max_step)
        x = max(lo, x - step)
        xs.insert(0, x)
    return xs


def terrain_grid(b, g, xs, ys, zfn, matfn, coll='Ink'):
    """Continuous smooth height-field. matfn(x, y, z, slope) -> palette name."""
    buckets = {}
    for iy in range(len(ys) - 1):
        y0, y1 = ys[iy], ys[iy + 1]
        for ix in range(len(xs) - 1):
            x0, x1 = xs[ix], xs[ix + 1]
            z00 = zfn(x0, y0)
            z10 = zfn(x1, y0)
            z11 = zfn(x1, y1)
            z01 = zfn(x0, y1)
            zc = (z00 + z10 + z11 + z01) * 0.25
            xc, yc = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            slope = (abs(z11 - z01) + abs(z10 - z00)) / max(1e-6, abs(x1 - x0) + abs(y1 - y0))
            m = matfn(xc, yc, zc, slope)
            bk = buckets.setdefault(m, {'v': [], 'f': [], 'idx': {}})
            idx = bk['idx']
            verts = bk['v']

            def vid(px, py, pz):
                key = (round(px, 4), round(py, 4), round(pz, 4))
                k = idx.get(key)
                if k is None:
                    k = len(verts)
                    idx[key] = k
                    verts.append((px, py, pz))
                return k

            a = vid(x0, y0, z00)
            c = vid(x1, y0, z10)
            d = vid(x1, y1, z11)
            e = vid(x0, y1, z01)
            bk['f'].append((a, c, d, e))
    for m, bk in buckets.items():
        if bk['f']:
            b.add(g, m, bk['v'], bk['f'], True, coll)


def ribbon_strip(b, g, mat, pts, half_w, z_off=0.02, coll='Ink', n_side=2):
    """Flat strip following a 2D polyline (x, y) on the ground; z sampled from pts z."""
    vs, fs = [], []
    for k in range(len(pts) - 1):
        p0, p1 = pts[k], pts[k + 1]
        p0 = Vector((p0[0], p0[1], p0[2] if len(p0) > 2 else 0.0))
        p1 = Vector((p1[0], p1[1], p1[2] if len(p1) > 2 else 0.0))
        d = (p1 - p0)
        d2 = Vector((d.x, d.y, 0.0))
        if d2.length < 1e-6:
            continue
        d2.normalize()
        s = Vector((-d2.y, d2.x, 0.0))
        for i in range(n_side + 1):
            u = -1.0 + 2.0 * i / n_side
            vs.append(tuple(p0 + s * (u * half_w) + Vector((0, 0, z_off))))
        for i in range(n_side + 1):
            u = -1.0 + 2.0 * i / n_side
            vs.append(tuple(p1 + s * (u * half_w) + Vector((0, 0, z_off))))
        base = len(vs) - 2 * (n_side + 1)
        for i in range(n_side):
            fs.append((base + i, base + i + 1, base + n_side + 1 + i + 1, base + n_side + 1 + i))
    if fs:
        b.add(g, mat, vs, fs, False, coll)


def ridge_band(b, g, mat, x0, x1, y, base_z, height, seed=1.0, n=90, thick=14.0, coll='Backdrop'):
    """Distant mountain ridge silhouette: front slope band with noisy crest."""
    rng = random.Random(int(seed * 31 + 7))
    ph = rng.uniform(0, TAU)
    vs, fs = [], []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        h = height * (0.35 + 0.35 * abs(math.sin(t * 6.3 + ph)) + 0.18 * math.sin(t * 17.0 + ph * 2.0)
                      + 0.12 * math.sin(t * 41.0 + seed) + 0.14 * math.sin(t * 2.1 + ph * 0.6))
        vs.append((x, y, base_z + max(0.4, h)))
        vs.append((x, y - thick * 0.55, base_z))
    for i in range(n):
        fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    b.add(g, mat, vs, fs, False, coll)


def cloud_bank(b, g, x, y, z, w, d, h, seed=1, mats=('cloud', 'cloud_shade', 'cloud'), coll='Backdrop', n_clumps=9):
    rng = random.Random(seed)
    for k in range(n_clumps):
        a = rng.uniform(0, TAU)
        rr = rng.uniform(0.0, 0.8)
        cx = x + math.cos(a) * w * rr
        cy = y + rng.uniform(-d, d) * 0.35
        cz = z + rng.uniform(-0.15, 0.28) * h + (h * 0.35 * (1.0 - rr))
        P_ellipsoid(b, g, mats[k % len(mats)], (cx, cy, cz),
                    (w * rng.uniform(0.26, 0.46), d * rng.uniform(0.28, 0.5), h * rng.uniform(0.48, 0.8)),
                    n=12, rings=6, smooth=True, coll=coll)
    # flat shaded base
    P_ellipsoid(b, g, 'cloud_shade', (x, y - d * 0.12, z - h * 0.26), (w * 0.72, d * 0.55, h * 0.3),
                n=12, rings=5, smooth=True, coll=coll)


def bird(b, g, x, y, z, s=0.4, yaw=0.0, mat='granite_d', coll='Ink'):
    cy, sy = math.cos(yaw), math.sin(yaw)
    for side in (-1, 1):
        tipx = x + side * s * 1.8 * cy - s * 0.25 * sy
        tipy = y + side * s * 1.8 * sy + s * 0.25 * cy
        P_quad(b, g, mat,
               (x, y, z), (tipx, tipy, z + s * 0.32),
               (x + side * s * 1.9 * cy, y + side * s * 1.9 * sy, z + s * 0.20),
               (x + side * s * 0.6 * cy, y + side * s * 0.6 * sy, z - s * 0.10), coll=coll)


# --------------------------------------------------------------------------
# geology
# --------------------------------------------------------------------------
def rock_strata(b, g, x, y, z0, h, rx, ry, seed=1, n=22, layers=None,
                mats=('sandstone_d', 'sandstone', 'sandstone_l', 'earth_red', 'sandstone'),
                top_scale=0.56, base_scale=1.32, flutes=0.12, yaw=0.0, coll='Ink',
                flat_top=True, talus=True, talus_mat='sand_d', cap_mat=None, taper=2.6):
    """Stratified wind-carved sandstone butte/mesa/pinnacle with fluted walls."""
    rng = random.Random(seed)
    layers = layers or max(5, int(round(h / 1.05)))
    cy, sy = math.cos(yaw), math.sin(yaw)
    phase = rng.uniform(0, TAU)
    prof_off = rng.uniform(-0.08, 0.08)

    def ring_vert(a, k, t):
        prof = base_scale * ((1.0 - t) ** 2.4) + 1.0 + prof_off * math.sin(t * 3.4 + seed) \
            - (1.0 - top_scale) * (t ** taper)
        fl = (0.50 * math.sin(5.0 * a + phase + k * 0.28)
              + 0.30 * math.sin(3.0 * a - k * 0.44 + 1.7)
              + 0.18 * math.sin(9.0 * a + k * 0.8 + seed * 0.3))
        r = prof * (1.0 + flutes * fl)
        # vertical fracture crack: pulled-in strip on some columns
        ck = (int(math.floor((a % TAU) / TAU * 14.0 + 0.5)) * 5 + k * 3 + int(seed)) % 7
        if ck == 0:
            r *= 0.90
        px, py = rx * r * math.cos(a), ry * r * math.sin(a)
        wx = x + px * cy - py * sy
        wy = y + px * sy + py * cy
        zz = z0 + h * (t + 0.010 * math.sin(a * 3.0 + seed) * (1.0 - t))
        return (wx, wy, zz)

    rings = []
    for k in range(layers + 1):
        t = k / layers
        tt = t * (0.94 if flat_top else 0.985)
        rings.append([ring_vert(TAU * i / n, k, tt) for i in range(n)])
    for k in range(layers):
        m = mats[(k * 3 + (k // 2) + int(seed // 3)) % len(mats)]
        a_ring, c_ring = rings[k], rings[k + 1]
        vs = a_ring + c_ring
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        b.add(g, m, vs, fs, True, coll)
    # top: stepped cap
    rim = rings[layers]
    topz = z0 + h * (1.0 if flat_top else 1.03)
    cm = cap_mat or mats[(layers + 1) % len(mats)]
    cx = sum(p[0] for p in rim) / n
    cyy = sum(p[1] for p in rim) / n
    vs = list(rim) + []
    cidx = len(vs)
    vs.append((cx, cyy, topz + rng.uniform(0.05, 0.22) * h * 0.06))
    fs = [(i, (i + 1) % n, cidx) for i in range(n)]
    b.add(g, cm, vs, fs, True, coll)
    if talus:
        # irregular debris apron rings around the foot
        for k, (rr, zz, mm) in enumerate([(1.32, -0.10, talus_mat), (1.60, -0.22, talus_mat),
                                         (1.95, -0.34, 'sand' if talus_mat != 'sand' else 'sand_d')]):
            rr2 = rr * rng.uniform(0.94, 1.06)
            P_ellipsoid(b, g, mm, (x, y, z0 + zz * h * 0.10), (rx * rr2, ry * rr2, max(0.22, h * 0.055)),
                        n=18, rings=6, yaw=yaw, jitter=0.10, rng=rng, coll=coll)
    return topz


def rock_pile(b, g, x, y, z0, n=6, spread=1.2, size=0.5, seed=1, mats=('sandstone', 'sandstone_d', 'sandstone_l'), coll='Ink'):
    rng = random.Random(seed)
    for k in range(n):
        a = rng.uniform(0, TAU)
        d = rng.uniform(0.0, spread)
        c = (x + math.cos(a) * d, y + math.sin(a) * d, z0 + size * rng.uniform(0.18, 0.42))
        r = size * rng.uniform(0.45, 1.0)
        P_ellipsoid(b, g, mats[k % len(mats)], c, (r * rng.uniform(0.9, 1.5), r * rng.uniform(0.8, 1.2), r * rng.uniform(0.55, 0.85)),
                    n=9, rings=5, yaw=rng.uniform(0, TAU), jitter=0.16, rng=rng, coll=coll)


# --------------------------------------------------------------------------
# vegetation
# --------------------------------------------------------------------------
def _clump_cloud(b, g, center, radii, n_clumps, clump_r, mats, rng, coll='Ink', squash=0.72,
                 yaw_spread=0.0, flatten_bottom=0.0):
    cx, cy, cz = center
    rx, ry, rz = radii
    for k in range(n_clumps):
        a = TAU * k * 0.618 + rng.uniform(-0.35, 0.35)
        d = rng.uniform(0.18, 0.95) ** 0.7
        x = cx + math.cos(a) * rx * d
        y = cy + math.sin(a) * ry * d
        z = cz + rng.uniform(-0.55, 0.65) * rz * (1.0 - 0.45 * d)
        if flatten_bottom and z < cz - rz * flatten_bottom:
            z = cz - rz * flatten_bottom * rng.uniform(0.85, 1.0)
        rr = clump_r * rng.uniform(0.72, 1.30)
        m = mats[k % len(mats)]
        P_ellipsoid(b, g, m, (x, y, z), (rr * rng.uniform(0.95, 1.30), rr * rng.uniform(0.85, 1.15), rr * squash * rng.uniform(0.8, 1.1)),
                    n=16, rings=8, yaw=rng.uniform(0, TAU), jitter=0.05, rng=rng, coll=coll)


def neem_tree(b, g, x, y, z0, h, r, seed=1, mats=('leaf_d', 'leaf', 'leaf_lit'), trunk='bark', coll='Ink',
              clumps=34, lean=None, canopy_g=None):
    cg = canopy_g if canopy_g is not None else g
    """Mature neem / tamarind: flared roots, curved trunk, 6 limbs, layered fine canopy."""
    rng = random.Random(seed)
    tr = max(0.16, h * 0.045)
    lean = rng.uniform(-0.45, 0.45) if lean is None else lean
    # root flare
    for k in range(5):
        a = TAU * k / 5 + rng.uniform(-0.25, 0.25)
        P_tube(b, g, trunk, [(x + math.cos(a) * tr * 2.1, y + math.sin(a) * tr * 2.1, z0 - 0.05),
                             (x + math.cos(a) * tr * 1.25, y + math.sin(a) * tr * 1.25, z0 + tr * 0.45),
                             (x + math.cos(a) * tr * 0.7, y + math.sin(a) * tr * 0.7, z0 + tr * 1.2)],
               [tr * 0.42, tr * 0.34, tr * 0.25], n=6, coll=coll)
    spine = [(x, y, z0), (x + lean * 0.25, y - 0.10, z0 + h * 0.30),
             (x + lean * 0.58, y + 0.12, z0 + h * 0.56),
             (x + lean * 0.8, y + rng.uniform(-0.2, 0.2), z0 + h * 0.72)]
    P_tube(b, g, trunk, spine, [tr * 1.55, tr * 1.05, tr * 0.78, tr * 0.50], n=9, coll=coll)
    top = Vector(spine[-1])
    canopy_c = Vector((x + lean * 0.85, y + 0.15, z0 + h * 0.86))
    limbs = []
    for k in range(6):
        a = TAU * k / 6 + rng.uniform(-0.35, 0.35)
        d = r * rng.uniform(0.55, 0.95)
        tip = (top.x + math.cos(a) * d, top.y + math.sin(a) * d, z0 + h * rng.uniform(0.80, 0.95))
        mid = (top.x + math.cos(a) * d * 0.5, top.y + math.sin(a) * d * 0.5, z0 + h * rng.uniform(0.74, 0.84))
        P_tube(b, g, trunk, [tuple(top), mid, tip], [tr * 0.48, tr * 0.30, tr * 0.10], n=6, coll=coll)
        limbs.append((mid, tip, a))
        # secondary twigs
        for j in range(2):
            a2 = a + rng.uniform(-0.7, 0.7)
            t = rng.uniform(0.45, 0.85)
            p = (mid[0] + (tip[0] - mid[0]) * t, mid[1] + (tip[1] - mid[1]) * t, mid[2] + (tip[2] - mid[2]) * t)
            tip2 = (p[0] + math.cos(a2) * d * 0.38, p[1] + math.sin(a2) * d * 0.38, p[2] + h * rng.uniform(0.04, 0.10))
            P_tube(b, g, trunk, [p, tip2], [tr * 0.16, tr * 0.05], n=5, coll=coll)
    # canopy: dark underside clumps, mid greens, sunlit top clusters
    _clump_cloud(b, cg, (canopy_c.x, canopy_c.y, canopy_c.z - r * 0.18), (r * 0.86, r * 0.86, r * 0.30),
                 int(clumps * 0.60), r * 0.25, ('leaf_d', 'leaf_d', 'leaf'), rng, coll=coll, squash=0.74)
    _clump_cloud(b, cg, (canopy_c.x, canopy_c.y, canopy_c.z + r * 0.06), (r * 0.98, r * 0.98, r * 0.34),
                 int(clumps * 0.90), r * 0.23, ('leaf', 'leaf_d', 'leaf_lit', 'leaf'), rng, coll=coll, squash=0.74)
    _clump_cloud(b, cg, (canopy_c.x, canopy_c.y, canopy_c.z + r * 0.26), (r * 0.76, r * 0.76, r * 0.24),
                 int(clumps * 0.50), r * 0.20, ('leaf_lit', 'leaf', 'leaf_lit', 'leaf_yel'), rng, coll=coll, squash=0.72)
    # hanging sprays below canopy edge
    for k in range(6):
        _, tip, a = rng.choice(limbs)
        px = tip[0] + rng.uniform(-0.3, 0.3)
        py = tip[1] + rng.uniform(-0.3, 0.3)
        pz = tip[2] - rng.uniform(0.2, 0.7)
        P_ellipsoid(b, cg, 'leaf_d' if k % 2 else 'leaf', (px, py, pz),
                    (r * 0.20, r * 0.20, r * 0.16), n=8, rings=5, yaw=rng.uniform(0, TAU), jitter=0.15, rng=rng, coll=coll)


def banyan_tree(b, g, x, y, z0, h, r, seed=5, coll='Ink', roots=34, clumps=54, canopy_g=None):
    cg = canopy_g if canopy_g is not None else g
    """Giant banyan: buttressed grey trunk, wide limbs, aerial root curtains, dense canopy."""
    rng = random.Random(seed)
    tr = max(0.65, h * 0.072)
    P_lathe(b, g, 'bark_grey', x, y, [(tr * 2.25, 0.0), (tr * 1.62, 0.30), (tr * 1.28, 1.1),
                                     (tr * 1.02, 2.6), (tr * 0.86, h * 0.34), (tr * 0.62, h * 0.50)],
            z0=z0, n=16, coll=coll)
    # buttress ridges
    for k in range(9):
        a = TAU * k / 9 + rng.uniform(-0.2, 0.2)
        P_tube(b, g, 'bark_grey',
               [(x + tr * 2.5 * math.cos(a), y + tr * 2.5 * math.sin(a), z0 - 0.05),
                (x + tr * 1.55 * math.cos(a), y + tr * 1.55 * math.sin(a), z0 + 0.55),
                (x + tr * 0.95 * math.cos(a), y + tr * 0.95 * math.sin(a), z0 + 2.4)],
               [tr * 0.52, tr * 0.40, tr * 0.28], n=6, coll=coll)
    limbs = []
    for k in range(8):
        a = TAU * k / 8 + rng.uniform(-0.25, 0.25)
        d = r * rng.uniform(0.62, 1.0)
        p0 = (x, y, z0 + h * 0.40)
        p1 = (x + math.cos(a) * d * 0.42, y + math.sin(a) * d * 0.42, z0 + h * 0.62)
        p2 = (x + math.cos(a) * d, y + math.sin(a) * d, z0 + h * rng.uniform(0.72, 0.84))
        P_tube(b, g, 'bark_grey', [p0, p1, p2], [tr * 0.60, tr * 0.38, tr * 0.14], n=8, coll=coll)
        limbs.append((p1, p2, a, d))
        for j in range(2):
            a2 = a + rng.uniform(-0.55, 0.55)
            q = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2)
            q2 = (q[0] + math.cos(a2) * d * 0.36, q[1] + math.sin(a2) * d * 0.36, q[2] + h * 0.06)
            P_tube(b, g, 'bark_grey', [q, q2], [tr * 0.22, tr * 0.07], n=6, coll=coll)
    # canopy in three tiers
    _clump_cloud(b, cg, (x, y, z0 + h * 0.82), (r * 0.92, r * 0.92, r * 0.22), int(clumps * 0.60), r * 0.23,
                 ('leaf', 'leaf_d', 'leaf'), rng, coll=coll, squash=0.68)
    _clump_cloud(b, cg, (x, y, z0 + h * 0.92), (r * 1.06, r * 1.06, r * 0.26), int(clumps * 0.95), r * 0.21,
                 ('leaf', 'leaf_d', 'leaf_lit', 'leaf'), rng, coll=coll, squash=0.68)
    _clump_cloud(b, cg, (x, y, z0 + h * 1.00), (r * 0.80, r * 0.80, r * 0.20), int(clumps * 0.50), r * 0.18,
                 ('leaf_lit', 'leaf', 'leaf_yel', 'leaf_lit'), rng, coll=coll, squash=0.66)
    # hanging aerial roots: thin vertical strands, some reaching the ground
    for k in range(roots):
        _, p2, a, d = rng.choice(limbs)
        t = rng.uniform(0.30, 1.0)
        rx = x + (p2[0] - x) * t + rng.uniform(-0.7, 0.7)
        ry = y + (p2[1] - y) * t + rng.uniform(-0.7, 0.7)
        rz = z0 + h * rng.uniform(0.68, 0.82)
        reach = rng.uniform(0.35, 0.95)
        length = (rz - z0) * reach
        rr = rng.uniform(0.022, 0.050)
        pts = [(rx, ry, rz)]
        for j in range(1, 5):
            u = j / 4
            pts.append((rx + rng.uniform(-0.18, 0.18) * u, ry + rng.uniform(-0.18, 0.18) * u, rz - length * u))
        P_tube(b, g, 'bark' if k % 3 else 'bark_grey', pts, [rr * 1.1, rr * 0.9, rr * 0.7, rr * 0.55, rr * 0.4], n=5, coll='Foliage')


def palm_tree(b, g, x, y, z0, h, lean=1.0, yaw=0.4, seed=1, coll='Ink', fronds=14, trunk_mat='bark', frond_mats=('palm', 'palm_d', 'palm'), canopy_g=None):
    cg = canopy_g if canopy_g is not None else g
    """Coconut / date palm: ringed curved trunk, crown shaft, arching pinnate fronds."""
    rng = random.Random(seed)
    cy, sy = math.cos(yaw), math.sin(yaw)
    # trunk spine
    pts, rad = [], []
    segs = 8
    for i in range(segs + 1):
        t = i / segs
        off = lean * (t ** 1.7)
        z = z0 + h * t
        pts.append((x + off * cy, y + off * sy, z))
        rad.append(0.30 * (1.0 - 0.52 * t) + 0.06)
    P_tube(b, g, trunk_mat, pts, rad, n=10, coll=coll)
    # trunk rings
    for i in range(1, segs * 3):
        t = i / (segs * 3)
        off = lean * (t ** 1.7)
        rr = 0.30 * (1.0 - 0.52 * t) + 0.065
        P_torus(b, g, 'bark_d' if i % 2 else 'bark', (x + off * cy, y + off * sy, z0 + h * t), rr, 0.035, n=10, m=4, axis='z', coll=coll)
    top = Vector(pts[-1])
    # crown shaft (green bulb)
    P_lathe(b, cg, 'palm_d', top.x, top.y, [(0.20, 0.0), (0.30, 0.18), (0.24, 0.48), (0.10, 0.66), (0.0, 0.72)],
            z0=top.z - 0.35, n=12, coll=coll)
    for k in range(fronds):
        a = TAU * k / fronds + rng.uniform(-0.16, 0.16)
        L = h * rng.uniform(0.36, 0.48) + 1.4
        lift = rng.uniform(0.2, 0.65)
        droop = rng.uniform(0.85, 1.25)
        dirv = Vector((math.cos(a) * cy - math.sin(a) * sy, math.cos(a) * sy + math.sin(a) * cy, 0.0))
        side = Vector((-dirv.y, dirv.x, 0.0))
        # rachis tube
        rpts = []
        for j in range(7):
            t = j / 6.0
            p = top + Vector((0, 0, 0.35)) + dirv * (L * t) + Vector((0, 0, lift * (t ** 1.2) * 1.6 - droop * (t ** 2.0) * 1.5))
            rpts.append(tuple(p))
        P_tube(b, cg, frond_mats[k % len(frond_mats)], rpts, [0.075] + [0.055] * 5 + [0.018], n=5, coll=coll, caps=True)
        # leaflets
        for j in range(1, 6):
            t = j / 6.0
            base = Vector(rpts[j]) + Vector((0, 0, 0.22 - 0.34 * t))
            ll = L * 0.30 * (0.55 + 0.55 * math.sin(PI * min(1.0, t * 1.02)))
            for sd in (-1, 1):
                tip = base + side * (sd * ll) + dirv * (L * 0.07) + Vector((0, 0, -ll * rng.uniform(0.45, 0.75)))
                nrm = Vector((0, 0, 1)) * 0.05
                w = 0.10 + 0.05 * (1 - t)
                a0 = base - dirv * w + nrm
                a1 = base + dirv * w + nrm
                t0 = tip - dirv * w * 0.35
                t1 = tip + dirv * w * 0.35
                mat = frond_mats[(k + j + (1 if sd > 0 else 0)) % len(frond_mats)]
                P_quad(b, cg, mat, tuple(a0), tuple(a1), tuple(t1), tuple(t0), coll=coll)
    # fruit bunch
    for k in range(3):
        a = rng.uniform(0, TAU)
        P_ellipsoid(b, g, 'bark' if k % 2 else 'leaf_yel',
                    (top.x + 0.24 * math.cos(a), top.y + 0.24 * math.sin(a), top.z + 0.12 - 0.1 * k),
                    (0.16, 0.16, 0.20), n=7, rings=4, coll=coll)


def acacia_tree(b, g, x, y, z0, h, r, seed=2, coll='Ink', mats=('leaf_d', 'leaf', 'leaf_yel'),
                clumps=18, trunk_mat='bark_d', flat=True, canopy_g=None):
    cg = canopy_g if canopy_g is not None else g
    """Dry umbrella-thorn acacia: twisted forked trunk and flat layered canopy."""
    rng = random.Random(seed)
    lean = rng.uniform(-0.9, 0.9)
    hb = h * rng.uniform(0.42, 0.54)
    fork = Vector((x + lean * 0.55, y + rng.uniform(-0.2, 0.2), z0 + hb))
    P_tube(b, g, trunk_mat, [(x, y, z0 - 0.1), (x + lean * 0.22, y + 0.12, z0 + hb * 0.45),
                             (x + lean * 0.42, y + 0.04, z0 + hb * 0.78), tuple(fork)],
           [0.30, 0.22, 0.17, 0.15], n=8, coll=coll)
    limbs = []
    for k in range(5):
        a = TAU * k / 5 + rng.uniform(-0.35, 0.35)
        d = r * rng.uniform(0.55, 0.92)
        tip = (fork.x + math.cos(a) * d, fork.y + math.sin(a) * d, z0 + h * rng.uniform(0.82, 0.98))
        mid = (fork.x + math.cos(a) * d * 0.55, fork.y + math.sin(a) * d * 0.55, z0 + h * rng.uniform(0.72, 0.82))
        P_tube(b, g, trunk_mat, [tuple(fork), mid, tip], [0.14, 0.09, 0.035], n=6, coll=coll)
        limbs.append((mid, tip, a))
        for j in range(2):
            a2 = a + rng.uniform(-0.6, 0.6)
            p = Vector(mid) * 0.5 + Vector(tip) * 0.5
            tip2 = (p.x + math.cos(a2) * d * 0.35, p.y + math.sin(a2) * d * 0.35, p.z + h * rng.uniform(0.02, 0.08))
            P_tube(b, g, trunk_mat, [tuple(p), tip2], [0.05, 0.02], n=5, coll=coll)
    # flat canopy: dark underside layer, mid layer, sunlit top
    zc = z0 + h * (0.96 if flat else 0.94)
    _clump_cloud(b, cg, (fork.x, fork.y, zc - 0.28), (r * 0.90, r * 0.80, 0.22), clumps // 3, r * 0.30,
                 ('leaf_d', 'leaf_d', 'leaf_yel'), rng, coll=coll, squash=0.34, flatten_bottom=0.85)
    _clump_cloud(b, cg, (fork.x, fork.y, zc + 0.05), (r * 0.98, r * 0.88, 0.24), clumps // 2, r * 0.28,
                 ('leaf_yel', 'leaf', 'leaf_yel', 'leaf_d'), rng, coll=coll, squash=0.32, flatten_bottom=0.85)
    _clump_cloud(b, cg, (fork.x, fork.y, zc + 0.28), (r * 0.78, r * 0.68, 0.18), clumps // 4, r * 0.22,
                 ('leaf_yel', 'leaf_yel', 'leaf'), rng, coll=coll, squash=0.30, flatten_bottom=0.85)


def desert_shrub(b, g, x, y, z0, r, seed=1, mats=('leaf_d', 'leaf', 'leaf_yel'), flower=None, coll='Ink'):
    rng = random.Random(seed)
    for k in range(7):
        a = TAU * k / 7 + rng.uniform(-0.4, 0.4)
        d = r * rng.uniform(0.15, 0.72)
        P_ellipsoid(b, g, mats[k % len(mats)], (x + math.cos(a) * d, y + math.sin(a) * d, z0 + r * rng.uniform(0.30, 0.62)),
                    (r * rng.uniform(0.34, 0.52), r * rng.uniform(0.34, 0.52), r * rng.uniform(0.26, 0.42)),
                    n=8, rings=5, yaw=rng.uniform(0, TAU), jitter=0.16, rng=rng, coll=coll)
    if flower:
        for k in range(8):
            a = rng.uniform(0, TAU)
            d = r * rng.uniform(0.2, 0.8)
            P_ellipsoid(b, g, flower, (x + math.cos(a) * d, y + math.sin(a) * d, z0 + r * rng.uniform(0.52, 0.82)),
                        (0.065, 0.065, 0.055), n=6, rings=4, coll=coll)


def tussock(b, g, x, y, z0, h=0.55, seed=1, n=11, mats=('straw', 'leaf_yel', 'leaf_d'), coll='Ink'):
    """Grass tussock built from arcing tapered blades."""
    rng = random.Random(seed)
    for k in range(n):
        a = TAU * k / n + rng.uniform(-0.4, 0.4)
        L = h * rng.uniform(0.6, 1.25)
        bend = rng.uniform(0.25, 0.70)
        dx, dy = math.cos(a), math.sin(a)
        sx, sy = -dy, dx
        w = 0.030 * rng.uniform(0.7, 1.2)
        prevL = prevR = None
        for j in range(4):
            t = j / 3.0
            px = x + dx * (bend * L * t * t)
            py = y + dy * (bend * L * t * t)
            pz = z0 + L * (t * 0.95 - 0.28 * t * t)
            ww = w * (1.0 - 0.8 * t)
            l = (px - sx * ww, py - sy * ww, pz)
            r = (px + sx * ww, py + sy * ww, pz)
            if prevL:
                P_quad(b, g, mats[k % len(mats)], prevL, prevR, r, l, coll=coll)
            prevL, prevR = l, r


def reed_clump(b, g, x, y, z0, h=1.1, seed=1, n=9, mats=('leaf', 'leaf_d', 'straw'), coll='Ink'):
    rng = random.Random(seed)
    for k in range(n):
        a = rng.uniform(0, TAU)
        d = rng.uniform(0.0, 0.18)
        bx, by = x + math.cos(a) * d, y + math.sin(a) * d
        L = h * rng.uniform(0.75, 1.3)
        sw = rng.uniform(-0.22, 0.22)
        dx, dy = math.cos(a) * sw, math.sin(a) * sw
        sx, sy = -math.sin(a), math.cos(a)
        w = 0.022
        prev = None
        for j in range(4):
            t = j / 3.0
            p = (bx + dx * L * t * t, by + dy * L * t * t, z0 + L * t)
            ww = w * (1.0 - 0.55 * t)
            l = (p[0] - sx * ww, p[1] - sy * ww, p[2])
            r = (p[0] + sx * ww, p[1] + sy * ww, p[2])
            if prev:
                P_quad(b, g, mats[k % len(mats)], prev[0], prev[1], r, l, coll=coll)
            prev = (l, r)
        if k % 3 == 0:
            # cattail head
            P_ellipsoid(b, g, 'bark_d', (bx + dx * L, by + dy * L, z0 + L * 0.96), (0.045, 0.045, 0.16), n=6, rings=4, coll=coll)


def lotus_pad(b, g, x, y, z, r, seed=1, flower=False, coll='Ink'):
    """Notched lily pad with rim and optional layered lotus bloom."""
    rng = random.Random(seed)
    notch = 0.42
    a0 = rng.uniform(0, TAU)
    a1 = a0 + TAU - notch
    n = 18
    vs, fs = [], []
    # inner and outer rings + center
    vs.append((x, y, z + 0.01))
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        rr = r * (1.0 + 0.025 * math.sin(i * 2.3 + seed))
        vs.append((x + rr * math.cos(a), y + rr * math.sin(a), z + 0.025))
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        vs.append((x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a), z + 0.055))
    for i in range(n):
        fs.append((0, 1 + i, 2 + i))
        fs.append((1 + i, n + 2 + i, n + 3 + i, 2 + i))
    b.add(g, 'leaf_d' if seed % 3 == 0 else 'leaf', vs, fs, True, coll)
    P_ring(b, g, 'leaf_lit' if seed % 2 else 'leaf', x, y, z + 0.015, r * 0.90, r * 0.96, n=20, a0=a0, a1=a1, coll=coll, smooth=False)
    if flower:
        for ring, cnt, L, rise, mat in [(0, 8, 0.30, 0.20, 'lotus_pale' if seed % 2 else 'lotus_pink'),
                                        (1, 7, 0.22, 0.26, 'lotus_pink'), (2, 5, 0.14, 0.29, 'lotus_pale')]:
            for j in range(cnt):
                a = TAU * j / cnt + ring * 0.35 + seed
                petal(b, g, mat, (x, y, z + 0.05), a, L, L * 0.62, rise, 0.06, cup=L * 0.30, seg=4, across=2)
        P_ellipsoid(b, g, 'marigold', (x, y, z + 0.26), (0.06, 0.06, 0.055), n=7, rings=4)


def lotus_leaf_cluster(b, g, x, y, z, r, seed=1, coll='Ink'):
    rng = random.Random(seed)
    lotus_pad(b, g, x, y, z, r, seed=seed, flower=True)
    for k in range(3):
        a = rng.uniform(0, TAU)
        d = rng.uniform(0.55, 1.05) * r
        lotus_pad(b, g, x + math.cos(a) * d, y + math.sin(a) * d, z, r * rng.uniform(0.55, 0.8), seed=seed + k + 1)


# --------------------------------------------------------------------------
# architecture
# --------------------------------------------------------------------------
def baluster_rail(b, g, x0, y0, x1, y1, z0, height=0.95, spacing=0.55, mat='marble', post_mat='marble_warm', band='gold', coll='Ink', along='x'):
    """Carved balustrade with turned balusters and capped posts between two points."""
    p0, p1 = Vector((x0, y0, z0)), Vector((x1, y1, z0))
    d = p1 - p0
    L = d.length
    if L < 0.2:
        return
    dn = d / L
    ang = math.atan2(dn.y, dn.x)
    n = max(1, int(round(L / spacing)))
    for i in range(n + 1):
        p = p0 + dn * (L * i / n)
        if i % 4 == 0 or i == n:
            P_box(b, g, post_mat, (p.x, p.y, p.z + height * 0.52), (0.30, 0.30, height * 1.04), yaw=ang)
            P_lathe(b, g, mat, p.x, p.y, [(0.16, 0.0), (0.20, 0.08), (0.12, 0.16), (0.16, 0.24), (0.09, 0.32), (0.02, 0.44), (0.0, 0.50)], z0=p.z + height * 1.04, n=10)
            P_ellipsoid(b, g, 'saffron', (p.x, p.y - 0.17, p.z + height * 0.95), (0.10, 0.04, 0.22), n=6, rings=4, yaw=ang)
        else:
            P_lathe(b, g, mat, p.x, p.y, [(0.12, 0.0), (0.09, 0.10), (0.15, 0.26), (0.10, 0.42), (0.14, 0.56), (0.08, 0.70), (0.11, 0.80), (0.0, 0.86)], z0=p.z + 0.10, n=10)
    # rails following direction
    for zz, hh in [(z0 + height * 0.92, 0.13), (z0 + 0.10, 0.10)]:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        P_box(b, g, mat, (cx, cy, zz), (L + 0.22, 0.22, hh), yaw=ang)
        P_box(b, g, band, (cx, cy, zz - hh * 0.65), (L + 0.22, 0.26, 0.035), yaw=ang)


def jali_window(b, g, cx, y, z0, w, h, facing=-1.0, frame='teak_hi', mat='marble_warm', coll='Ink'):
    """Carved lattice window: frame, recessed dark grille and small brass boss."""
    fy = y + facing * 0.03
    P_box(b, g, 'teak_d', (cx, fy, z0 + h / 2), (w, 0.08, h))
    for sx in (-1, 1):
        P_box(b, g, frame, (cx + sx * (w / 2 + 0.07), fy + facing * 0.03, z0 + h / 2), (0.14, 0.16, h + 0.30))
    P_box(b, g, frame, (cx, fy + facing * 0.03, z0 + h + 0.10), (w + 0.34, 0.18, 0.18))
    P_box(b, g, frame, (cx, fy + facing * 0.03, z0 - 0.06), (w + 0.34, 0.20, 0.14))
    nx = max(2, int(w / 0.28))
    nz = max(2, int(h / 0.32))
    for i in range(nx):
        xx = cx - w / 2 + w * (i + 0.5) / nx
        P_box(b, g, mat, (xx, fy + facing * 0.04, z0 + h / 2), (0.06, 0.08, h))
    for j in range(nz):
        zz = z0 + h * (j + 0.5) / nz
        P_box(b, g, mat, (cx, fy + facing * 0.045, zz), (w, 0.07, 0.055))
    P_ellipsoid(b, g, 'brass_l', (cx, fy + facing * 0.10, z0 + h * 0.5), (0.07, 0.035, 0.07), n=7, rings=4)


def carved_wall(b, g, x0, x1, y, z0, z1, thick=0.5, mat='marble', accent=('marble_warm', 'marble', 'cream'), base_mat='granite_d',
                coping='marble_warm', blocks=True, facing=-1.0, seed=1, coll='Ink'):
    """Masonry wall with plinth, individually shaded blocks and copings; runs along X."""
    rng = random.Random(seed)
    L = x1 - x0
    cx = (x0 + x1) / 2
    hgt = z1 - z0
    P_box(b, g, base_mat, (cx, y, z0 + 0.30), (L + 0.16, thick + 0.16, 0.60))
    P_box(b, g, mat, (cx, y, z0 + 0.60 + (hgt - 0.60) / 2), (L, thick, hgt - 0.60))
    P_box(b, g, coping, (cx, y, z1 + 0.14), (L + 0.30, thick + 0.36, 0.24))
    P_box(b, g, 'gold' if mat == 'marble' else 'teak_d', (cx, y, z1 + 0.28), (L + 0.10, thick + 0.14, 0.05))
    if blocks:
        rows = max(1, int((hgt - 0.70) / 0.52))
        cols = max(1, int(L / 1.15))
        fy = y + facing * (thick / 2 + 0.012)
        for r in range(rows):
            zz = z0 + 0.72 + (hgt - 0.80) * (r + 0.5) / rows
            off = 0.55 if r % 2 else 0.0
            for c in range(cols):
                xa = x0 + L * c / cols + off
                if xa + 0.6 > x1:
                    continue
                wblk = min(1.04, x1 - xa)
                P_box(b, g, accent[(c + r * 2 + seed) % len(accent)], (xa + wblk / 2, fy, zz),
                      (wblk, 0.035, min(0.44, (hgt - 0.84) / rows - 0.06)))


def chhatri(b, g, x, y, z0, s=1.0, mat='marble', band='gold', dome='marble_warm', n_pillars=4, roof_mat='terracotta',
           coll='Ink', r=0.20, h_pillar=2.6, with_flags=False, with_lamps=True, plinth_h=0.45, finial=True,
           side=3.0, deep=None):
    """Open pillared pavilion / kiosk with base, brackets, dome and kalash (north-Indian chhatri)."""
    hw = side * s * 0.5
    deep = deep if deep is not None else side * s
    hd = deep * 0.5
    # stepped plinth
    P_box(b, g, 'granite_d', (x, y, z0 + 0.10), (side * s + 1.0, deep + 1.0, 0.20 * s))
    P_box(b, g, mat if mat != 'granite' else 'marble_warm', (x, y, z0 + 0.24 * s + 0.10), (side * s + 0.5, deep + 0.5, 0.22 * s))
    zp = z0 + plinth_h * s + 0.20
    # pillars
    if n_pillars == 4:
        poss = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    else:
        poss = [(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)]
    for (sx, sy) in poss:
        px, py = x + sx * hw * 0.86, y + sy * hd * 0.82
        pillar(b, g, px, py, h_pillar * s, mat=mat, band=band, r=r * s, z0=zp, brackets=True)
    ztop = zp + h_pillar * s + 0.20
    # beams
    for yy in (y - hd * 0.82, y + hd * 0.82):
        P_box(b, g, mat, (x, yy, ztop + 0.10), (side * s * 0.95, 0.30 * s, 0.30 * s))
        P_box(b, g, band, (x, yy, ztop - 0.05), (side * s * 0.90, 0.34 * max(s, 0.6), 0.05))
    for xx in (x - hw * 0.86, x + hw * 0.86):
        P_box(b, g, mat, (xx, y, ztop + 0.10), (0.30 * s, deep * 0.9, 0.30 * s))
    # eave slab + dome
    P_box(b, g, mat, (x, y, ztop + 0.32), (side * s + 0.55, deep + 0.55, 0.16 * s))
    P_box(b, g, band, (x, y, ztop + 0.42), (side * s + 0.36, deep + 0.36, 0.045))
    dz = ztop + 0.46
    if dome == 'terracotta' and roof_mat != 'terracotta':
        # small tiled pyramid roof
        roof_tiles(b, g, x - hw * 1.05, x + hw * 1.05, y, ztop + 1.45 * s, y - hd * 1.08, y + hd * 1.08, ztop + 0.55, step=0.5)
    else:
        P_lathe(b, g, dome, x, y, [(hw * 1.02, 0.0), (hw * 0.94, 0.12 * s), (hw * 0.80, 0.42 * s), (hw * 0.56, 0.84 * s),
                                   (hw * 0.28, 1.16 * s), (hw * 0.10, 1.34 * s), (0.0, 1.40 * s)], z0=dz, n=18)
        # drum band under dome
        P_lathe(b, g, mat, x, y, [(hw * 0.96, 0.0), (hw * 0.98, 0.12 * s), (hw * 0.92, 0.16 * s)], z0=dz - 0.02, n=18, cap_bottom=False, cap_top=False)
    if finial:
        fz = dz + (1.42 * s if dome != 'terracotta' or roof_mat == 'terracotta' else 1.5 * s)
        if dome == 'terracotta' and roof_mat != 'terracotta':
            fz = ztop + 1.46 * s
        P_lathe(b, g, 'gold', x, y, [(0.20 * s, 0.0), (0.13 * s, 0.10 * s), (0.22 * s, 0.22 * s), (0.24 * s, 0.34 * s),
                                     (0.10 * s, 0.50 * s), (0.15 * s, 0.62 * s), (0.0, 0.96 * s)], z0=fz, n=12)
    if with_lamps:
        for sx in (-1, 1):
            lamp_stand(b, g, x + sx * (hw + 0.25), y - hd * 0.9, z0 + 0.2, h=1.45 * s, mat='brass', scale=0.85 * s)
    if with_flags:
        for sx in (-1, 1):
            flag(b, g, x + sx * (hw + 0.55), y + hd * 0.3, z0 + plinth_h * s, 3.4 * s, length=1.25 * s, height=0.48 * s, yaw=-sx * 0.5, phase=0.4 + sx)


def dravida_vimana(b, g, x, y, z0, scale=1.0, tiers=4, mat='marble', accent='marble_warm', band='gold',
                   roof_mat='terracotta', facing=-1.0, coll='Ink', height_units=1.0, door=True, lamp=True):
    """South-Indian stepped vimana: adhishthana, sanctum, tiered storeys, curved shikhara, kalash."""
    s = scale
    # stepped base
    P_box(b, g, 'granite_d', (x, y, z0 + 0.20 * s), (6.4 * s, 5.6 * s, 0.40 * s))
    P_box(b, g, accent, (x, y, z0 + 0.52 * s), (5.6 * s, 4.8 * s, 0.30 * s))
    P_box(b, g, mat, (x, y, z0 + 0.80 * s), (5.0 * s, 4.2 * s, 0.28 * s))
    for k in range(4):
        # front steps toward -Y
        P_box(b, g, 'granite_l' if k % 2 else 'marble_warm',
              (x, y - (2.5 + 0.26 * (3 - k)) * s, z0 + 0.12 * s + k * 0.18 * s),
              (1.9 * s, 0.34 * s, 0.18 * s))
    # sanctum walls
    wall_h = 2.5 * s * height_units
    P_box(b, g, mat, (x, y, z0 + 0.94 * s + wall_h / 2), (3.5 * s, 2.9 * s, wall_h))
    # pilasters on facade
    fy = y - 1.45 * s
    for sx in (-1.55, -0.95, 0.95, 1.55):
        P_box(b, g, accent, (x + sx * s, fy - 0.03 * s, z0 + 0.94 * s + wall_h / 2), (0.26 * s, 0.12 * s, wall_h * 0.96))
        P_box(b, g, mat, (x + sx * s, fy - 0.10 * s, z0 + 0.94 * s + 0.26 * s), (0.38 * s, 0.24 * s, 0.22 * s))
        P_box(b, g, mat, (x + sx * s, fy - 0.10 * s, z0 + 0.94 * s + wall_h - 0.24 * s), (0.38 * s, 0.24 * s, 0.22 * s))
    # cornice
    P_box(b, g, accent, (x, y, z0 + 0.94 * s + wall_h + 0.10 * s), (4.15 * s, 3.55 * s, 0.22 * s))
    P_box(b, g, band, (x, y, z0 + 0.94 * s + wall_h + 0.23 * s), (4.0 * s, 3.4 * s, 0.06 * s))
    if door:
        door_teak(b, g, x, y - 1.47 * s, z0 + 1.0 * s, 1.05 * s, 1.95 * s * height_units, facing=facing)
        # torana arch over door
        for sx in (-1, 1):
            P_tube(b, g, 'gold', [(x + sx * 0.72 * s, y - 1.56 * s, z0 + 1.05 * s + 1.95 * s * height_units),
                                  (x + sx * 0.60 * s, y - 1.58 * s, z0 + 1.05 * s + 2.34 * s * height_units),
                                  (x, y - 1.60 * s, z0 + 1.05 * s + 2.56 * s * height_units)], 0.07 * s, n=6)
            P_ellipsoid(b, g, 'gold', (x, y - 1.62 * s, z0 + 1.05 * s + 2.60 * s * height_units), (0.15 * s, 0.10 * s, 0.17 * s), n=8, rings=4)
    # tiered storeys (talas) with corner kutas
    zc = z0 + 0.94 * s + wall_h + 0.26 * s
    w = 3.55 * s
    d = 3.0 * s
    tier_h = 0.95 * s * height_units
    for k in range(tiers):
        frac = 1.0 - 0.14 * (k + 1)
        ww, dd = w * frac, d * frac
        P_box(b, g, mat, (x, y, zc + tier_h / 2), (ww, dd, tier_h))
        P_box(b, g, accent, (x, y, zc + tier_h * 0.92), (ww + 0.34 * s, dd + 0.34 * s, 0.14 * s))
        P_box(b, g, band if k % 2 == 0 else accent, (x, y, zc + tier_h * 0.55), (ww + 0.16 * s, dd + 0.16 * s, 0.055 * s))
        # corner kuta shrines
        for sx in (-1, 1):
            for sy in (-1, 1):
                kx, ky = x + sx * ww * 0.47, y + sy * dd * 0.47
                P_box(b, g, mat, (kx, ky, zc + tier_h + 0.16 * s), (0.52 * s, 0.52 * s, 0.36 * s), yaw=sx * sy * 0.0)
                P_lathe(b, g, accent, kx, ky, [(0.24 * s, 0.0), (0.20 * s, 0.10 * s), (0.13 * s, 0.24 * s), (0.06 * s, 0.38 * s), (0.0, 0.46 * s)], z0=zc + tier_h + 0.32 * s, n=8)
                P_ellipsoid(b, g, 'gold', (kx, ky, zc + tier_h + 0.84 * s), (0.055 * s, 0.055 * s, 0.085 * s), n=6, rings=4)
        zc += tier_h + 0.10 * s
        w, d = ww, dd
    # curved shikhara: shrinking square rings, slightly domed
    rings = 8
    base_w = w * 0.92
    for k in range(rings):
        t = k / rings
        rr = base_w * (1.0 - 0.80 * (t ** 1.35)) * 0.5
        zz = zc + k * 0.30 * s
        P_box(b, g, mat if k % 3 else accent, (x, y, zz + 0.16 * s), (rr * 2.0, rr * 2.0, 0.32 * s))
        P_box(b, g, band if k % 2 else accent, (x, y, zz + 0.02 * s), (rr * 2.0 + 0.10 * s, rr * 2.0 + 0.10 * s, 0.05 * s))
    topz = zc + rings * 0.30 * s
    # hoopika cushion + kalash
    P_lathe(b, g, accent, x, y, [(base_w * 0.13, 0.0), (base_w * 0.20, 0.10 * s), (base_w * 0.17, 0.24 * s), (base_w * 0.06, 0.34 * s)], z0=topz, n=14)
    P_lathe(b, g, 'gold', x, y, [(0.30 * s, 0.0), (0.18 * s, 0.10 * s), (0.33 * s, 0.24 * s), (0.34 * s, 0.40 * s), (0.14 * s, 0.58 * s),
                                  (0.24 * s, 0.70 * s), (0.08 * s, 0.84 * s), (0.05 * s, 0.98 * s), (0.0, 1.04 * s)], z0=topz + 0.34 * s, n=12)
    if lamp:
        lamp_stand(b, g, x - 2.2 * s, y - 2.4 * s, z0, h=1.7, mat='brass', scale=0.9)
        lamp_stand(b, g, x + 2.2 * s, y - 2.4 * s, z0, h=1.7, mat='brass', scale=0.9)
    return topz + 0.34 * s + 1.04 * s


def pillared_hall(b, g, x, y, z0, w, d, h=3.4, mat='marble', band='gold', n_front=4, n_side=2,
                  roof='terracotta', coll='Ink', r=0.22, open_side='-y'):
    """Open mandapa: plinth, carved pillars, beams, tiled roof and kalash."""
    P_box(b, g, 'granite_d', (x, y, z0 + 0.18), (w + 1.2, d + 1.2, 0.36))
    P_box(b, g, mat, (x, y, z0 + 0.48), (w + 0.5, d + 0.5, 0.24))
    zp = z0 + 0.60
    xs = [x - w / 2 + w * i / (n_front - 1) for i in range(n_front)]
    ys = [y - d / 2 + d * j / (n_side - 1) for j in range(n_side)]
    for xx in xs:
        for yy in ys:
            if xx in (xs[0], xs[-1]) or yy in (ys[0], ys[-1]):
                pillar(b, g, xx, yy, h, mat=mat, band=band, r=r, z0=zp, brackets=True)
    zt = zp + h + 0.22
    for yy in ys:
        P_box(b, g, mat, (x, yy, zt + 0.14), (w + 0.9, 0.34, 0.34))
        P_box(b, g, band, (x, yy, zt - 0.02), (w + 0.7, 0.36, 0.06))
    for xx in xs:
        P_box(b, g, mat, (xx, y, zt + 0.14), (0.34, d + 0.9, 0.34))
    # roof: hip style using roof_tiles
    roof_tiles(b, g, x - w / 2 - 0.65, x + w / 2 + 0.65, y, zt + 2.0, y - d / 2 - 0.8, y + d / 2 + 0.8, zt + 0.42,
               tile='terracotta', tile_hi='terracotta_d', ridge='teak_d', step=0.55)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P_lathe(b, g, 'gold', x + sx * (w / 2 + 0.45), y + sy * (d / 2 + 0.45), [(0.10, 0.0), (0.07, 0.10), (0.13, 0.20), (0.04, 0.34), (0.0, 0.42)],
                    z0=zt + 0.48, n=8)
    # central ridge kalash
    P_lathe(b, g, 'gold', x, y, [(0.24, 0.0), (0.15, 0.10), (0.27, 0.24), (0.18, 0.40), (0.10, 0.56), (0.0, 0.86)], z0=zt + 2.04, n=10)


def step_flight_rail(b, g, x, y0, y1, ztop, zbot, side, mat='marble', band='gold', coll='Ink', post_every=1.6, h=0.85):
    """Sloped carved cheek wall/balustrade running down a stair flight along +Y at x on one side."""
    n = max(1, int(abs(y1 - y0) / post_every))
    for i in range(n + 1):
        t = i / n
        y = y0 + (y1 - y0) * t
        z = ztop + (zbot - ztop) * t
        P_box(b, g, mat, (x + side * 0.10, y, z + h * 0.40), (0.34, 0.34, h * 0.86))
        P_lathe(b, g, mat, x + side * 0.10, y, [(0.15, 0.0), (0.20, 0.08), (0.12, 0.18), (0.16, 0.26), (0.08, 0.36), (0.0, 0.46)], z0=z + h * 0.82, n=10)
        P_ellipsoid(b, g, band, (x + side * 0.10, y, z + h * 0.72), (0.20, 0.20, 0.06), n=8, rings=4)
    # sloping rail segments
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        ya, yb = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1
        za, zb = ztop + (zbot - ztop) * t0, ztop + (zbot - ztop) * t1
        p0 = Vector((x + side * 0.10, ya, za + h * 0.86))
        p1 = Vector((x + side * 0.10, yb, zb + h * 0.86))
        if p0.z < zbot - 0.6 and p1.z < zbot - 0.6:
            continue
        P_tube(b, g, mat, [tuple(p0), tuple(p1)], 0.115, n=4)
        P_tube(b, g, band, [tuple(p0 + Vector((0, 0, -0.11))), tuple(p1 + Vector((0, 0, -0.11)))], 0.045, n=4, caps=False)


def painted_pot(b, g, x, y, z0, s=1.0, mat='terracotta', band='white', band2='vermilion', coll='Ink'):
    """Rounded Indian water pot with painted neck/body bands."""
    top = water_pot(b, g, x, y, z0, s, mat)
    for (rad, zz, bb, th) in [(0.252, 0.295, band, 0.035), (0.228, 0.405, band2, 0.028), (0.163, 0.475, band, 0.028)]:
        P_lathe(b, g, bb, x, y, [(rad * s, 0.0), (rad * s + 0.008 * s, th * s * 0.5), (rad * s, th * s)], z0=z0 + zz * s, n=16, cap_bottom=False, cap_top=False)
    return top


def water_ripple_surface(b, g, mat, x, y, z, r_max=4.0, n_rings=6, width=0.04, gap=0.32, seed=1, coll='Ink', seg=48):
    """True radial ripple surface: concentric full rings (radial), thin and unobtrusive."""
    rng = random.Random(seed)
    for k in range(n_rings):
        rr = 0.55 + k * gap
        if rr > r_max:
            break
        w = width * rng.uniform(0.85, 1.15)
        P_ring(b, g, mat, x, y, z + 0.004 + k * 0.0015, rr, rr + w, n=seg, a0=0.0, a1=TAU, smooth=False, coll=coll)


def water_ripple_arcs(b, g, mat, x, y, z, r0, n=3, width=0.07, gap=0.20, seed=1, coll='Ink', arc=TAU, a0=0.0, seg=26):
    rng = random.Random(seed)
    for k in range(n):
        rr = r0 + k * gap
        aa = rng.uniform(0, TAU)
        P_ring(b, g, mat, x, y, z + 0.008 + k * 0.002, rr, rr + width * rng.uniform(0.75, 1.25), n=seg, a0=aa, a1=aa + arc * rng.uniform(0.7, 1.0), smooth=False)


def reflection_streak(b, g, mat, x, y, z, w, h, yaw=0.0, coll='Ink', n=3, seed=1):
    rng = random.Random(seed)
    for k in range(n):
        P_box(b, g, mat, (x + rng.uniform(-0.15, 0.15) * w, y - k * 0.16 * h, z + 0.006 + k * 0.002),
              (w * rng.uniform(0.75, 1.1) * (1.0 - 0.16 * k), 0.055, 0.010), yaw=yaw)


def stone_bench(b, g, x, y, z0, w=1.8, d=0.6, h=0.45, mat='granite_l', yaw=0.0, coll='Ink'):
    P_box(b, g, mat, (x, y, z0 + h * 0.5), (w, d, h), yaw=yaw)
    P_box(b, g, 'marble_warm', (x, y, z0 + h + 0.045), (w + 0.10, d + 0.08, 0.07), yaw=yaw)
    for sx in (-1, 1):
        P_box(b, g, 'granite_d', (x + sx * (w * 0.36) * math.cos(yaw), y + sx * (w * 0.36) * math.sin(yaw), z0 + h * 0.18),
              (0.26, d * 0.8, h * 0.4), yaw=yaw)


def torana_gate(b, g, cx, y, z0, w, h, mat='marble', band='gold', post_r=0.32, roof=True, roof_mat='terracotta', coll='Ink'):
    """Grand south-Indian gateway: carved pillars, bracket lintel, small tiled roof, kalash, toran."""
    for s in (-1, 1):
        pillar(b, g, cx + s * w / 2, y, h, mat=mat, band=band, r=post_r, z0=z0, brackets=True)
        P_box(b, g, mat, (cx + s * w / 2, y, z0 + h + 0.52), (0.9, 0.9, 0.2))
    P_box(b, g, mat, (cx, y, z0 + h + 0.46), (w + 1.5, 0.46, 0.44))
    P_box(b, g, band, (cx, y, z0 + h + 0.72), (w + 1.0, 0.38, 0.08))
    P_box(b, g, mat, (cx, y, z0 + h + 0.90), (w * 0.60, 0.36, 0.28))
    P_box(b, g, band, (cx, y, z0 + h + 1.07), (w * 0.50, 0.30, 0.06))
    if roof:
        roof_tiles(b, g, cx - w / 2 - 0.8, cx + w / 2 + 0.8, y, z0 + h + 1.95, y - 0.7, y + 0.7, z0 + h + 1.12, step=0.52)
        for sx in (-1, 1):
            P_lathe(b, g, 'gold', cx + sx * w * 0.24, y, [(0.14, 0.0), (0.10, 0.10), (0.16, 0.22), (0.05, 0.40), (0.0, 0.48)], z0=z0 + h + 1.16, n=8)
    for s in (-1, 1):
        P_lathe(b, g, 'gold', cx + s * (w / 2 + 0.18), y, [(0.17, 0.0), (0.23, 0.08), (0.11, 0.22), (0.15, 0.36), (0.0, 0.52)], z0=z0 + h + 0.68, n=10)
    garland(b, g, (cx - w / 2, y - 0.28, z0 + h + 0.34), (cx + w / 2, y - 0.28, z0 + h + 0.34), sag=0.62, n=34, r=0.078, seed=11)
    garland(b, g, (cx - w / 2 * 0.62, y - 0.30, z0 + h + 0.80), (cx + w / 2 * 0.62, y - 0.30, z0 + h + 0.80), sag=0.38, n=24, r=0.068, mats=('saffron', 'marigold', 'turmeric'), seed=14)


def stone_deepam_pillar(b, g, x, y, z0, h=4.6, mat='marble', band='gold', coll='Ink'):
    """Tall stone lamp column (deepa stambha) with tiered brackets and brass flames."""
    P_box(b, g, 'granite_d', (x, y, z0 + 0.20), (1.3, 1.3, 0.40))
    P_box(b, g, mat, (x, y, z0 + 0.48), (1.0, 1.0, 0.20))
    P_lathe(b, g, mat, x, y, [(0.34, 0.0), (0.42, 0.14), (0.26, 0.34), (0.22, 0.60), (0.25, 0.86), (0.18, 1.06)], z0=z0 + 0.58, n=14)
    shaft_top = z0 + h
    P_cyl(b, g, mat, (x, y, z0 + 1.30), 0.17, 0.135, h - 1.95, n=12)
    for zz in (z0 + 1.35, z0 + h * 0.55, z0 + h - 0.92):
        P_cyl(b, g, band, (x, y, zz), 0.185, 0.185, 0.10, n=12)
    lights = []
    for tier, (zz, rad) in enumerate([(h - 0.95, 0.72), (h - 0.55, 0.48), (h - 0.15, 0.26)]):
        P_lathe(b, g, mat, x, y, [(0.16, 0.0), (0.26, 0.06), (0.18, 0.14), (0.10, 0.28)], z0=z0 + zz, n=12)
        for k in range(4):
            a = TAU * k / 4 + PI / 4
            px, py = x + math.cos(a) * rad, y + math.sin(a) * rad
            P_box(b, g, mat, (px, py, z0 + zz + 0.06), (0.46, 0.14, 0.10), yaw=a)
            P_lathe(b, g, 'brass', px, py, [(0.05, 0.0), (0.13, 0.035), (0.13, 0.07), (0.04, 0.10)], z0=z0 + zz + 0.11, n=8)
            P_lathe(b, g, 'fire', px, py, [(0.045, 0.0), (0.06, 0.05), (0.032, 0.13), (0.0, 0.22)], z0=z0 + zz + 0.21, n=7)
            if tier == 0 and k == 0:
                lights.append((px, py, z0 + zz + 0.34))
    P_lathe(b, g, 'gold', x, y, [(0.14, 0.0), (0.20, 0.08), (0.10, 0.22), (0.14, 0.34), (0.0, 0.52)], z0=shaft_top - 0.02, n=10)
    return lights

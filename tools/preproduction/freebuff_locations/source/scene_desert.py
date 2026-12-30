"""Desert of Echoes | wind-cut pass, stone ears, buried sage, oasis kund and ridge shrine (E072_S1 / E074_S1).

V3 revision: radial ripple surface on the oasis kund, smoother grounded acacia/palm foliage,
varied sandstone texture, clear shrine stair route, motion tracks over 73 frames.
"""
from arkies_cel import *
from location_v2 import *
import random
import math

G = 'Desert of Echoes'
ANIM = []


def _sway(group, pivot, amp=0.030, phase=0.0, axis='z'):
    ANIM.append({'kind': 'sway', 'group': group, 'pivot': pivot, 'amp': amp, 'phase': phase, 'axis': axis})


def _ripple(group, pivot, amp=0.16, phase=0.0):
    ANIM.append({'kind': 'ripple', 'group': group, 'pivot': pivot, 'amp': amp, 'phase': phase})


def _bob(group, pivot=(0.0, 0.0, 0.0), amp=0.006, phase=0.0):
    ANIM.append({'kind': 'bob', 'group': group, 'pivot': pivot, 'amp': amp, 'phase': phase})

# ---------------------------------------------------------------------------
# continuous dune terrain and the winding wind-cut route
# ---------------------------------------------------------------------------
def xp(y):
    """Centre line (x) of the winding wind-cut route as a function of y."""
    return 2.3 * math.sin((y + 18.0) * 0.105)


def terrain_z(x, y):
    dx = x - xp(y)
    base = 0.045 * (y + 18.0) + 0.24 * math.sin(x * 0.13 + 0.5) * math.cos(y * 0.09)
    # windbreak dunes flanking the pass
    wd = 3.9 * smoothstep(3.2, 13.5, -dx) * (0.72 + 0.28 * math.sin(y * 0.17 + 0.8))
    ed = 3.3 * smoothstep(3.4, 14.5, dx) * (0.72 + 0.28 * math.sin(y * 0.15 - 0.5))
    # lateral dune waves away from the corridor
    fade = smoothstep(6.0, 30.0, abs(dx))
    roll = 1.55 * math.sin(y * 0.075 + 0.6 * math.sin(x * 0.06)) + 0.85 * math.sin(x * 0.09 - y * 0.045)
    h = base + wd + ed + fade * roll + 0.22 * fbm(x * 0.22, y * 0.22, 2.0) * smoothstep(1.6, 6.0, abs(dx))
    # ridge that carries the shrine
    h += 3.1 * math.exp(-(((x - 1.2) / 7.5) ** 2 + ((y - 36.0) / 6.5) ** 2))
    # shallow oasis bowl around the stepwell kund
    h -= 0.95 * math.exp(-(((x + 7.4) / 3.4) ** 2 + ((y - 15.8) / 3.8) ** 2))
    return h


def sand_mat(x, y, z, slope):
    dx = x - xp(y)
    dpath = abs(dx) if -20.5 < y < 32.5 else 99.0
    # branch trail to the shrine stair
    ax, ay = xp(26.8), 26.8
    bx, by = 1.2, 29.2
    tt = clamp(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0.0, 1.0)
    dpath = min(dpath, math.hypot(x - (ax + (bx - ax) * tt), y - (ay + (by - ay) * tt)))
    if dpath < 2.15:
        return 'sand_lit'
    if y < -7.5 and abs(x) < 14.0:
        return 'sand'
    if dpath < 3.6 + max(0.0, -8.0 - y) * 0.55:
        return 'sand'
    if ((x + 7.4) / 3.4) ** 2 + ((y - 15.8) / 3.8) ** 2 < 1.0:
        return 'earth'
    if abs(dx) < 9.0:
        return 'sand'
    if slope > 0.52:
        return 'sand_relief'
    n = fbm(x * 0.16, y * 0.16, 3.1)
    if n > 0.26:
        return 'sand_d'
    if n < -0.30:
        return 'sand_lit'
    if z > 3.4:
        return 'sand_lit'
    return 'sand'


# ---------------------------------------------------------------------------
# colossal wind-carved stone ear (canonical E072 landmark)
# ---------------------------------------------------------------------------
def stone_ear_v2(b, g, x, y, z0, h, yaw=0.0, flip=1, seed=1, coll='Ink'):
    rx, ry = h * 0.185, h * 0.112
    cyw, syw = math.cos(yaw), math.sin(yaw)

    def w(lx, ly):
        return (x + lx * cyw - ly * syw, y + lx * syw + ly * cyw)

    # stratified, fluted ear monolith
    rock_strata(b, g, x, y, z0 - h * 0.10, h * 1.20, rx, ry, seed=seed, layers=max(8, int(h / 0.85)),
                mats=('sandstone', 'sandstone_d', 'sandstone_l', 'sandstone', 'earth'),
                top_scale=0.38, base_scale=1.42, flutes=0.15, yaw=yaw, coll=coll,
                talus=False, taper=1.85)
    # wind-scoured rim highlight (outer helix)
    pts, rad = [], []
    for k in range(15):
        t = k / 14.0
        lx = flip * h * (0.045 + 0.115 * math.sin(math.pi * t * 0.92))
        lz = z0 + h * (0.08 + 0.92 * t)
        wx, wy = w(lx, -ry * 0.72)
        pts.append((wx, wy, lz))
        rad.append(h * (0.030 - 0.016 * t))
    P_tube(b, g, 'sandstone_l', pts, rad, n=6, coll=coll)

    def concha(front_z, scale_s, dep):
        rr = h * 0.128 * scale_s
        cx, cy = w(0.0, -ry * dep)
        P_ellipsoid(b, g, 'sandstone_d', (cx, cy + ry * 0.20, z0 + front_z), (rr * 1.05, h * 0.075, rr * 2.55),
                    n=16, rings=8, yaw=yaw, coll=coll)
        P_ellipsoid(b, g, 'bark_d', (cx, cy + ry * 0.06, z0 + front_z), (rr * 0.62, h * 0.06, rr * 1.62),
                    n=12, rings=6, yaw=yaw, coll=coll)
        P_torus(b, g, 'sandstone_l', (cx, cy, z0 + front_z), rr, h * 0.024 * scale_s, n=28, m=7,
                axis='y', arc=TAU * 0.78, yaw=yaw + 0.42, coll=coll)
        # carved inner spiral scroll
        sp, sr = [], []
        for k in range(20):
            t = k / 19.0
            a = -0.5 + t * 4.6
            r2 = rr * (0.62 * (1.0 - 0.72 * t))
            sp.append((cx + r2 * math.cos(a) * 0.92, cy - h * 0.012, z0 + front_z - rr * 0.12 + r2 * math.sin(a)))
            sr.append(max(0.035, rr * 0.14 * (1.0 - 0.55 * t)))
        P_tube(b, g, 'sandstone_l', sp, sr, n=6, coll=coll)
        # rim studs (ear ornaments)
        wx0, wy0 = w(flip * h * 0.02, -ry * 0.92)
        for k in range(4):
            P_ellipsoid(b, g, 'marble_warm', (wx0, wy0, z0 + h * (0.74 + k * 0.055)),
                        (h * 0.020, h * 0.018, h * 0.020), n=7, rings=4, coll=coll)

    concha(h * 0.56, 1.0, 1.02)
    # pointed upper helix curl and fleshy lobe
    ux, uy = w(-flip * h * 0.015, -ry * 0.10)
    P_lathe(b, g, 'sandstone', ux, uy, [(h * 0.075, 0.0), (h * 0.058, h * 0.05), (h * 0.040, h * 0.11), (h * 0.022, h * 0.155), (0.0, h * 0.185)],
            z0=z0 + h * 0.955, n=12, coll=coll)
    lx, ly = w(flip * h * 0.012, -ry * 1.08)
    P_ellipsoid(b, g, 'sandstone', (lx, ly, z0 + h * 0.10), (h * 0.070, h * 0.062, h * 0.085), n=12, rings=6, yaw=yaw, coll=coll)
    P_ellipsoid(b, g, 'sandstone_d', (lx, ly - h * 0.03, z0 + h * 0.10), (h * 0.045, h * 0.04, h * 0.06), n=10, rings=5, coll=coll)
    # sand shoulders swallowing the base
    P_ellipsoid(b, g, 'sand_lit', (x, y - 0.2, z0 - h * 0.03), (h * 0.44, h * 0.30, h * 0.115), n=18, rings=6, yaw=0.3 + yaw, jitter=0.06,
                rng=random.Random(seed + 5), coll=coll)
    P_ellipsoid(b, g, 'sand', (x + flip * h * 0.24, y - 0.5, z0 - h * 0.08), (h * 0.36, h * 0.25, h * 0.085), n=16, rings=5, yaw=-0.25 + yaw,
                jitter=0.06, rng=random.Random(seed + 6), coll=coll)
    # base boulder skirt
    rock_pile(b, g, x - flip * 0.6, y - 0.8, z0 - 0.1, n=5, spread=h * 0.24, size=h * 0.075, seed=seed + 11,
              mats=('sandstone_d', 'sandstone', 'sandstone_l'), coll=coll)


# ---------------------------------------------------------------------------
# ruined torana pillars, sage colossus and the Vishuddha slab
# ---------------------------------------------------------------------------
def ruin_pillar(b, g, x, y, z0, h, r=0.48, broken=True, seed=1, mat='sandstone', coll='Ink'):
    rng = random.Random(seed)
    # stepped base
    P_box(b, g, 'sandstone_d', (x, y, z0 + 0.20), (r * 3.4, r * 3.4, 0.40), coll=coll)
    P_box(b, g, mat, (x, y, z0 + 0.48), (r * 2.8, r * 2.8, 0.18), coll=coll)
    P_lathe(b, g, mat, x, y, [(r * 1.45, 0.0), (r * 1.52, 0.10), (r * 1.28, 0.22), (r * 1.18, 0.40), (r * 1.30, 0.55), (r * 1.10, 0.72), (r * 1.02, 0.86)],
            z0=z0 + 0.56, n=16, coll=coll)
    shaft0 = z0 + 1.42
    shaft_h = max(0.4, h - 2.05)
    # fluted shaft in drums
    P_lathe(b, g, mat, x, y, [(r, 0.0), (r * 0.96, shaft_h * 0.35), (r * 0.90, shaft_h * 0.72), (r * 0.86, shaft_h)], z0=shaft0, n=16,
            cap_bottom=True, cap_top=True, coll=coll)
    for k in range(max(1, int(shaft_h / 0.95))):
        zz = shaft0 + 0.45 + k * 0.95
        if zz < shaft0 + shaft_h - 0.25:
            P_lathe(b, g, 'sandstone_d', x, y, [(r * 1.015, 0.0), (r * 1.03, 0.035), (r * 1.015, 0.07)], z0=zz, n=16, cap_bottom=False, cap_top=False, coll=coll)
    if not broken:
        # capital with brackets
        P_lathe(b, g, 'sandstone_d', x, y, [(r * 0.96, 0.0), (r * 1.24, 0.18), (r * 1.38, 0.34), (r * 1.30, 0.48)], z0=shaft0 + shaft_h, n=16, coll=coll)
        P_box(b, g, mat, (x, y, shaft0 + shaft_h + 0.66), (r * 3.0, r * 3.0, 0.24), coll=coll)
        P_box(b, g, 'sandstone_d', (x, y, shaft0 + shaft_h + 0.84), (r * 3.2, r * 3.2, 0.10), coll=coll)
    else:
        # jagged break top with tilted remnant drum and fallen drums in sand
        top = shaft0 + shaft_h
        P_ellipsoid(b, g, mat, (x + 0.06, y - 0.05, top + 0.08), (r * 0.92, r * 0.90, 0.26), n=12, rings=5, yaw=0.3, jitter=0.2, rng=rng, coll=coll)
        P_lathe(b, g, mat, x + r * 1.7, y - r * 0.9, [(r * 0.82, 0.0), (r * 0.84, 0.35), (r * 0.82, 0.70)], z0=z0 + 0.12, n=14, coll=coll)
        P_lathe(b, g, 'sandstone_d', x - r * 1.3, y - r * 0.4, [(r * 0.9, 0.0), (r * 0.86, 0.42)], z0=z0 + 0.10, n=14, coll=coll)
    P_ellipsoid(b, g, 'sand_lit', (x + 0.1, y - 0.15, z0 - 0.10), (r * 3.4, r * 2.8, r * 0.62), n=14, rings=6, yaw=0.4, coll=coll)
    P_ellipsoid(b, g, 'sand', (x - r * 1.6, y + 0.3, z0 - 0.16), (r * 2.6, r * 2.2, r * 0.5), n=12, rings=5, yaw=-0.3, coll=coll)


def sage_head_v2(b, g, c, s=1.0, coll='Ink'):
    """Half-buried colossal sage (serene, eyes closed, topknot, naga hood, raised palm)."""
    x, y, z = c
    yaw = -0.24
    P_ellipsoid(b, g, 'sandstone', (x, y, z), (2.10 * s, 1.78 * s, 2.35 * s), n=20, rings=10, yaw=yaw, jitter=0.025, rng=random.Random(7), coll=coll)
    # jatamukuta (matted topknot) tiers
    P_ellipsoid(b, g, 'sandstone_l', (x + 0.05, y + 0.05, z + 1.95 * s), (1.18 * s, 1.08 * s, 0.95 * s), n=16, rings=8, yaw=yaw, coll=coll)
    P_ellipsoid(b, g, 'sandstone', (x + 0.05, y + 0.05, z + 2.60 * s), (0.82 * s, 0.76 * s, 0.70 * s), n=14, rings=7, yaw=yaw, coll=coll)
    P_ellipsoid(b, g, 'sandstone_l', (x + 0.05, y + 0.05, z + 3.10 * s), (0.52 * s, 0.48 * s, 0.52 * s), n=12, rings=6, yaw=yaw, coll=coll)
    # rudraksha beads around the topknot
    for k in range(7):
        a = TAU * k / 7.0
        P_ellipsoid(b, g, 'sandstone_d', (x + 0.05 + 0.56 * s * math.cos(a), y + 0.05 + 0.52 * s * math.sin(a), z + 2.98 * s), (0.075 * s, 0.075 * s, 0.075 * s), n=6, rings=4, coll=coll)
    P_lathe(b, g, 'gold', x + 0.05, y + 0.05, [(0.12 * s, 0.0), (0.10 * s, 0.10 * s), (0.17 * s, 0.25 * s), (0.05 * s, 0.40 * s), (0.0, 0.52 * s)], z0=z + 3.56 * s, n=10, coll=coll)
    # naga cobra hood rising behind the head (five hoods)
    for k, (ox, oz, hh, tilt) in enumerate([(-1.25, 1.55, 1.05, -0.42), (-0.62, 2.10, 1.25, -0.22), (0.0, 2.35, 1.45, 0.0), (0.62, 2.10, 1.25, 0.22), (1.25, 1.55, 1.05, 0.42)]):
        P_ellipsoid(b, g, 'sandstone_d' if k % 2 else 'sandstone', (x + ox * s, y + 1.25 * s, z + oz * s + 0.5 * s), (0.34 * s, 0.20 * s, hh * 0.62 * s), n=12, rings=6, yaw=tilt, coll=coll)
        P_ellipsoid(b, g, 'sandstone_l', (x + ox * s, y + 1.08 * s, z + oz * s + 0.52 * s), (0.20 * s, 0.08 * s, hh * 0.40 * s), n=10, rings=5, yaw=tilt, coll=coll)
    # forehead tripundra (three ash lines) and bindu
    for k in (-1, 0, 1):
        P_ellipsoid(b, g, 'sandstone_l', (x - 0.18 * s, y - 1.72 * s - 0.02 * abs(k), z + 1.05 * s + k * 0.17 * s), (0.72 * s, 0.07 * s, 0.055 * s), n=10, rings=4, coll=coll)
    P_ellipsoid(b, g, 'vermilion', (x - 0.18 * s, y - 1.80 * s, z + 1.05 * s), (0.10 * s, 0.07 * s, 0.11 * s), n=8, rings=4, coll=coll)
    # hair curls across the forehead
    for k in range(11):
        a = -1.0 + k * 0.20
        P_ellipsoid(b, g, 'sandstone_l', (x - 0.10 * s + a * 1.42 * s, y - 1.48 * s - 0.10 * abs(a) * s, z + 1.56 * s - abs(a) * 0.32 * s),
                    (0.19 * s, 0.15 * s, 0.17 * s), n=8, rings=4, coll=coll)
    # brows, closed eyes, nose, lips
    for sg in (-1, 1):
        P_ellipsoid(b, g, 'sandstone_d', (x + sg * 0.80 * s, y - 1.63 * s, z + 0.46 * s), (0.62 * s, 0.16 * s, 0.105 * s), n=10, rings=5, yaw=sg * -0.18 - 0.2, coll=coll)
        P_ellipsoid(b, g, 'sandstone_l', (x + sg * 0.80 * s, y - 1.68 * s, z + 0.34 * s), (0.50 * s, 0.12 * s, 0.12 * s), n=10, rings=5, yaw=sg * -0.16 - 0.2, coll=coll)
        P_ellipsoid(b, g, 'bark_d', (x + sg * 0.80 * s, y - 1.76 * s, z + 0.24 * s), (0.46 * s, 0.10 * s, 0.065 * s), n=10, rings=4, yaw=sg * -0.12 - 0.2, coll=coll)
        # long ear lobes with gold rings
        P_ellipsoid(b, g, 'sandstone_l', (x + sg * 1.98 * s, y - 0.55 * s, z - 0.28 * s), (0.34 * s, 0.26 * s, 0.86 * s), n=12, rings=6, yaw=sg * 0.22, coll=coll)
        P_torus(b, g, 'gold', (x + sg * 2.02 * s, y - 0.60 * s, z - 0.96 * s), 0.20 * s, 0.055 * s, n=14, m=6, axis='x', coll=coll)
    P_ellipsoid(b, g, 'sandstone_l', (x - 0.14 * s, y - 1.80 * s, z - 0.12 * s), (0.29 * s, 0.36 * s, 0.62 * s), n=12, rings=6, yaw=-0.15, coll=coll)
    P_ellipsoid(b, g, 'sandstone_d', (x - 0.18 * s, y - 1.68 * s, z - 0.84 * s), (0.50 * s, 0.20 * s, 0.15 * s), n=10, rings=5, yaw=-0.1, coll=coll)
    P_ellipsoid(b, g, 'sandstone_d', (x - 0.18 * s, y - 1.63 * s, z - 1.04 * s), (0.42 * s, 0.20 * s, 0.14 * s), n=10, rings=5, yaw=-0.1, coll=coll)
    # shoulders / torso sinking under the dune
    P_ellipsoid(b, g, 'sandstone', (x + 0.4 * s, y + 2.5 * s, z - 0.55 * s), (3.1 * s, 2.0 * s, 1.25 * s), n=18, rings=8, yaw=yaw, jitter=0.04, rng=random.Random(9), coll=coll)
    # raised right palm (abhaya mudra) emerging from the sand
    hx, hy = x + 3.25 * s, y - 1.05 * s
    P_ellipsoid(b, g, 'sandstone', (hx, hy, z + 0.35 * s), (0.44 * s, 0.30 * s, 0.98 * s), n=12, rings=6, yaw=0.18, coll=coll)
    for k in range(4):
        P_ellipsoid(b, g, 'sandstone_l', (hx - 0.27 * s + k * 0.18 * s, hy - 0.06 * s + 0.03 * k * s, z + 1.28 * s - abs(k - 1.5) * 0.07 * s),
                    (0.085 * s, 0.075 * s, 0.40 * s), n=8, rings=5, yaw=0.14 * (k - 1.5), coll=coll)
    P_ellipsoid(b, g, 'sandstone_l', (hx + 0.40 * s, hy - 0.04 * s, z + 0.78 * s), (0.10 * s, 0.085 * s, 0.34 * s), n=8, rings=5, yaw=-0.65, coll=coll)
    # drifting sand drift over the chin and shoulders
    P_ellipsoid(b, g, 'sand_lit', (x + 0.2 * s, y - 1.5 * s, z - 1.55 * s), (2.7 * s, 1.5 * s, 0.52 * s), n=16, rings=7, yaw=-0.3, coll=coll)


def visuddha_slab(b, g, x, y, z0, face=-1):
    """Weathered stone stele with the sixteen-petal Vishuddha lotus and glowing bindu (E074)."""
    P_box(b, g, 'sandstone_d', (x, y, z0 + 0.16), (2.9, 1.5, 0.32))
    P_box(b, g, 'sandstone', (x, y, z0 + 0.42), (2.4, 1.15, 0.22))
    P_box(b, g, 'sandstone', (x, y, z0 + 1.72), (1.75, 0.36, 2.60))
    P_ellipsoid(b, g, 'sandstone_l', (x, y, z0 + 3.02), (0.92, 0.24, 0.30), n=14, rings=6, coll='Ink')
    P_box(b, g, 'sandstone_d', (x, y, z0 + 0.62), (1.95, 0.46, 0.16))
    fy = y + face * 0.20
    # flat ring + inner triangle + bindu
    P_ring(b, g, 'white', x, fy - face * 0.02, z0 + 2.02, 0.34, 0.39, n=22, smooth=False)
    P_ring(b, g, 'sandstone_l', x, fy - face * 0.02, z0 + 2.02, 0.50, 0.54, n=22, smooth=False)
    P_tube(b, g, 'white', [(x, fy - face * 0.025, z0 + 2.24), (x - 0.24, fy - face * 0.025, z0 + 1.84), (x + 0.24, fy - face * 0.025, z0 + 1.84), (x, fy - face * 0.025, z0 + 2.24)],
           0.045, n=5)
    P_ellipsoid(b, g, 'glow_gold', (x, fy - face * 0.05, z0 + 2.02), (0.13, 0.05, 0.13), n=10, rings=5, smooth=True)
    P_ellipsoid(b, g, 'fire_hot', (x, fy - face * 0.06, z0 + 2.02), (0.065, 0.04, 0.065), n=8, rings=4, smooth=True)
    # petal rays (radiating stone petals carved around the medallion)
    for j in range(16):
        a = TAU * j / 16.0
        P_ellipsoid(b, g, 'sandstone_l' if j % 2 else 'sandstone', (x + 0.44 * math.sin(a), fy - face * 0.01, z0 + 2.02 + 0.44 * math.cos(a)),
                    (0.075, 0.035, 0.16), n=7, rings=4, coll='Ink')
    # small brass lamp and offering bowl at the foot
    lamp_stand(b, g, x - 1.75, y + face * 0.55, z0, h=1.35, mat='brass', scale=0.8)
    water_pot(b, g, x + 1.55, y + face * 0.55, z0, 0.62, 'brass')


def build(b):
    G = 'Desert of Echoes'
    lights = []

    # ---- continuous dune terrain and wind-cut route -----------------
    xs = make_axis(-60.0, 60.0, -14.0, 12.0, 0.55, growth=1.35, max_step=12.0)
    ys = make_axis(-58.0, 78.0, -22.0, 41.0, 0.55, growth=1.30, max_step=12.0)
    terrain_grid(b, G + ' | dunes', xs, ys, terrain_z, sand_mat)
    R = G + ' | route'
    # flat paving slabs and kerb stones along the route
    rng = random.Random(41)
    for k in range(16):
        yy = -18.5 + k * 3.1 + rng.uniform(-0.4, 0.4)
        if yy > 29.5:
            continue
        xx = xp(yy) + rng.uniform(-0.9, 0.9)
        P_box(b, R + ' slabs', 'sandstone_l' if k % 3 else 'sandstone', (xx, yy, terrain_z(xx, yy) + 0.045),
              (rng.uniform(1.0, 1.7), rng.uniform(0.65, 1.0), 0.12), yaw=rng.uniform(-0.5, 0.5), coll='Ink')
    for k in range(26):
        yy = -20.0 + k * 2.15 + rng.uniform(-0.5, 0.5)
        if yy > 30.5:
            continue
        side = -1 if k % 2 else 1
        xx = xp(yy) + side * rng.uniform(2.05, 2.45)
        rock_pile(b, R + ' kerb stones', xx, yy, terrain_z(xx, yy) - 0.05, n=3, spread=0.45,
                  size=rng.uniform(0.28, 0.46), seed=300 + k, mats=('sandstone_d', 'sandstone', 'sandstone_l'))

    # ---- colossal wind-carved stone ears (E072) ---------------------
    E = G + ' | stone ears'
    ear_pos = [(-7.4, 8.4, 10.8, 0.14, -1, 3), (7.7, 10.4, 9.0, -0.16, 1, 5),
               (-18.6, 21.6, 7.2, 0.30, -1, 7), (19.8, 16.8, 5.8, -0.32, 1, 9),
               (-27.5, 33.0, 6.2, 0.18, -1, 12), (15.0, 31.5, 4.8, -0.22, 1, 14)]
    for (ex, ey, eh, eyw, efl, esd) in ear_pos:
        stone_ear_v2(b, E, ex, ey, terrain_z(ex, ey) - 0.25, eh, yaw=eyw, flip=efl, seed=esd)
    rock_pile(b, E + ' boulders', -5.2, 6.9, terrain_z(-5.2, 6.9), n=5, spread=1.1, size=0.62, seed=51)
    rock_pile(b, E + ' boulders', 5.6, 8.9, terrain_z(5.6, 8.9), n=5, spread=1.2, size=0.58, seed=53)

    # ---- buried sage colossus (canonical E072/E074) -----------------
    Sg = G + ' | buried sage'
    sgx, sgy = 4.55, 4.9
    sgz = terrain_z(sgx, sgy) + 0.20
    sage_head_v2(b, Sg, (sgx, sgy, sgz), 1.34)
    P_ellipsoid(b, Sg + ' drift', 'sand_lit', (sgx + 0.2, sgy - 2.2, terrain_z(sgx + 0.2, sgy - 2.2) + 0.12),
                (3.6, 2.0, 0.42), n=18, rings=7, yaw=-0.3, jitter=0.05, rng=random.Random(15))
    # crushed stone plinth and offering bowl before the sage
    P_box(b, Sg + ' plinth', 'sandstone_d', (sgx - 0.4, sgy - 3.4, terrain_z(sgx - 0.4, sgy - 3.4) + 0.16), (2.6, 1.5, 0.36), yaw=-0.12)
    P_box(b, Sg + ' plinth', 'sandstone', (sgx - 0.4, sgy - 3.4, terrain_z(sgx - 0.4, sgy - 3.4) + 0.38), (2.2, 1.15, 0.14), yaw=-0.12)
    water_pot(b, Sg + ' bowl', sgx - 0.6, sgy - 3.45, terrain_z(sgx, sgy) + 0.42, 0.72, 'brass')
    lamp_stand(b, Sg + ' lamp', sgx + 0.7, sgy - 3.5, terrain_z(sgx, sgy) + 0.40, h=1.15, mat='brass', scale=0.75)
    lights.append((sgx + 0.7, sgy - 3.5, terrain_z(sgx, sgy) + 1.72))

    # ---- ruined torana gateway on the wind-cut route ----------------
    Ru = G + ' | ruins'
    ry0 = 16.2
    rxm = xp(ry0)
    rz0 = terrain_z(rxm, ry0)
    P_box(b, Ru + ' plinth', 'sandstone_d', (rxm, ry0, rz0 + 0.18), (8.2, 2.2, 0.46), yaw=0.03)
    P_box(b, Ru + ' plinth', 'sandstone', (rxm, ry0 - 1.05, rz0 + 0.06), (3.6, 0.55, 0.16))
    ruin_pillar(b, Ru + ' pillar', rxm - 2.85, ry0, rz0 + 0.34, 5.6, r=0.50, broken=False, seed=3, mat='sandstone')
    ruin_pillar(b, Ru + ' pillar', rxm + 2.85, ry0, rz0 + 0.34, 2.7, r=0.50, broken=True, seed=5, mat='sandstone')
    # fallen carved lintel half-buried across the route edge
    P_box(b, Ru + ' lintel', 'sandstone', (rxm + 0.9, ry0 - 1.9, terrain_z(rxm + 0.9, ry0 - 1.9) + 0.44), (4.9, 0.85, 0.62), yaw=0.22, roll=0.10)
    P_box(b, Ru + ' lintel band', 'sandstone_l', (rxm + 0.9, ry0 - 1.9, terrain_z(rxm + 0.9, ry0 - 1.9) + 0.77), (4.7, 0.62, 0.08), yaw=0.22, roll=0.10)
    for k, (dx0, zz, yw) in enumerate([(1.9, 0.36, 0.25), (2.7, 0.30, 0.38), (-2.1, 0.30, 0.15)]):
        P_box(b, Ru + ' blocks', 'sandstone_d' if k % 2 else 'sandstone_l', (rxm + dx0, ry0 - 2.4 - k * 0.4, terrain_z(rxm + dx0, ry0 - 2.4) + zz),
              (1.25, 0.82, 0.58), yaw=yw, roll=0.08)
    ruin_pillar(b, Ru + ' pillar', 2.9, 11.4, terrain_z(2.9, 11.4) - 0.10, 2.15, r=0.42, broken=True, seed=7, mat='sandstone_d')
    ruin_pillar(b, Ru + ' pillar', -5.0, 21.4, terrain_z(-5.0, 21.4) - 0.10, 1.75, r=0.40, broken=True, seed=9, mat='sandstone')
    rock_pile(b, Ru + ' rubble', rxm - 1.6, ry0 - 2.2, terrain_z(rxm - 1.6, ry0 - 2.2), n=6, spread=1.0, size=0.42, seed=61)
    rock_pile(b, Ru + ' rubble', rxm + 2.0, ry0 + 0.8, terrain_z(rxm + 2.0, ry0 + 0.8), n=5, spread=0.9, size=0.40, seed=63)

    # ---- oasis kund (stepped stone tank), palms and reeds -----------
    K = G + ' | oasis kund'
    kx, ky = -7.4, 15.8
    kz = terrain_z(kx, ky)
    for (ox, oy, ww, dd) in [(0, -2.55, 6.0, 0.78), (0, 2.55, 6.0, 0.78), (-2.55, 0, 0.78, 4.32), (2.55, 0, 0.78, 4.32)]:
        P_box(b, K + ' rim', 'granite_d', (kx + ox, ky + oy, kz + 0.30), (ww, dd, 1.05))
        P_box(b, K + ' rim courses', 'sandstone_d', (kx + ox, ky + oy, kz + 0.52), (ww + 0.08, dd + 0.08, 0.14))
        P_box(b, K + ' coping', 'sandstone_l', (kx + ox, ky + oy, kz + 0.88), (ww + 0.18, dd + 0.18, 0.16))
    P_box(b, K + ' water', 'water', (kx, ky, kz + 0.50), (4.40, 4.40, 0.06))
    for j in range(3):
        P_box(b, K + ' ghat steps', 'sandstone' if j % 2 else 'sandstone_l', (kx, ky - 1.72 + j * 0.42, kz + 0.70 - j * 0.16), (3.7, 0.46, 0.15))
        P_box(b, K + ' ghat inlay', 'gold', (kx, ky - 1.72 + j * 0.42, kz + 0.78 - j * 0.16), (3.4, 0.10, 0.03))
    for sx in (-1, 1):
        for sy in (-1, 1):
            lamp_stand(b, K + ' lamps', kx + sx * 2.55, ky + sy * 2.55, kz + 0.96, h=1.3, mat='brass', scale=0.72)
    lights.append((kx - 2.55, ky - 2.55, kz + 2.05))
    lights.append((kx + 2.55, ky - 2.55, kz + 2.05))
    lotus_leaf_cluster(b, K + ' lotus', kx + 0.85, ky + 0.35, kz + 0.53, 0.52, seed=4)
    lotus_leaf_cluster(b, K + ' lotus', kx - 0.95, ky + 1.05, kz + 0.53, 0.42, seed=7)
    for k, (rx, ry) in enumerate([(-2.1, 1.6), (-1.5, 2.1), (1.9, 1.9), (2.0, -0.6), (-1.9, -1.3)]):
        reed_clump(b, K + ' reeds', kx + rx, ky + ry, kz + 0.52, h=1.35, seed=90 + k, n=10)
    water_ripple_surface(b, K + ' ripples', 'water_hi', kx + 0.2, ky - 0.4, kz + 0.53, r_max=2.6, n_rings=6, width=0.035, gap=0.30, seed=5)
    # V3 animated ripple rings (built at local origin; positioned/animated in post_emit)
    for ri in range(4):
        rr = 0.7 + ri * 0.42
        P_ring(b, G + ' | anim ripple kund', 'water_hi', 0.0, 0.0, 0.0, rr, rr + 0.045, n=48, a0=0.0, a1=TAU, smooth=False)
    palm_tree(b, K + ' palms sway palm1', -10.9, 17.5, terrain_z(-10.9, 17.5) - 0.25, 7.6, lean=0.9, yaw=0.5, seed=3, fronds=12,
              canopy_g=K + ' palms sway palm1')
    palm_tree(b, K + ' palms sway palm2', -11.2, 14.2, terrain_z(-11.2, 14.2) - 0.25, 8.2, lean=-0.8, yaw=0.2, seed=5, fronds=13,
              canopy_g=K + ' palms sway palm2')
    palm_tree(b, K + ' palms sway palm3', -6.0, 19.3, terrain_z(-6.0, 19.3) - 0.25, 6.6, lean=-0.6, yaw=1.2, seed=7, fronds=11,
              canopy_g=K + ' palms sway palm3')
    acacia_tree(b, K + ' acacia sway acacia1', -3.9, 18.6, terrain_z(-3.9, 18.6) - 0.25, 5.4, 3.4, seed=31, clumps=20,
                canopy_g=K + ' acacia sway acacia1')
    painted_pot(b, K + ' pots', kx - 3.35, ky - 2.4, terrain_z(kx - 3.35, ky - 2.4) + 0.02, 0.85, 'terracotta')
    painted_pot(b, K + ' pots', kx - 3.1, ky - 1.7, terrain_z(kx - 3.1, ky - 1.7) + 0.02, 0.68, 'terracotta', band='indigo', band2='marigold')

    # ---- ridge shrine with gopuram-style vimana (E074 dawn shrine) --
    S = G + ' | ridge shrine'
    sx0, sy0 = 1.2, 36.0
    sz = terrain_z(sx0, sy0) - 0.30
    pl_top = sz + 1.34
    P_box(b, S + ' platform', 'sandstone_d', (sx0, sy0, sz + 0.44), (9.6, 7.8, 1.50))
    P_box(b, S + ' platform band', 'sandstone', (sx0, sy0, sz + 0.92), (9.9, 8.1, 0.24))
    P_box(b, S + ' platform top', 'sandstone_l', (sx0, sy0, sz + 1.26), (10.0, 8.2, 0.18))
    # stepped foundation and stone stair up the ridge face
    P_box(b, S + ' steps base', 'sandstone_d', (sx0, 30.3, sz + 0.65), (4.5, 3.9, 2.2))
    for k in range(8):
        yy = 31.90 - 0.45 * k
        ztop = pl_top - 0.355 * (k + 1)
        P_box(b, S + ' steps', 'sandstone' if k % 2 else 'sandstone_l', (sx0, yy, ztop - 0.19), (4.2, 0.50, 0.38))
        # clear central route inlay
        P_box(b, S + ' step inlay', 'gold', (sx0, yy, ztop + 0.015), (3.9, 0.10, 0.03))
    for sgn in (-1, 1):
        P_box(b, S + ' stair cheek', 'sandstone', (sx0 + sgn * 2.22, 30.25, sz + 1.25), (0.46, 3.8, 2.5), pitch=0.0)
        P_box(b, S + ' stair cheek cap', 'sandstone_l', (sx0 + sgn * 2.22, 30.25, sz + 2.56), (0.62, 3.9, 0.16))
    dravida_vimana(b, S + ' vimana', sx0, sy0 + 0.35, pl_top, scale=1.06, tiers=3, height_units=0.92,
                   mat='sandstone_l', accent='sandstone', band='brass', door=True, lamp=False)
    # low carved parapet either side of the stair
    for sgn in (-1, 1):
        carved_wall(b, S + ' parapet', sx0 + sgn * 4.9 - 1.55 if sgn < 0 else sx0 + 1.55, sx0 + sgn * 4.9 + 1.55 if sgn < 0 else sx0 + 4.9,
                    sy0 - 3.86, pl_top - 0.10, pl_top + 0.80, thick=0.46, mat='sandstone_l',
                    accent=('sandstone', 'sandstone_l', 'sandstone_d'), base_mat='sandstone_d', coping='sandstone',
                    blocks=True, facing=-1, seed=21 + sgn)
    # carved stone deepam pillars and brass lamps
    for sgn in (-1, 1):
        dxp = sx0 + sgn * 3.65
        dzp = terrain_z(dxp, 31.35) - 0.10
        lights += stone_deepam_pillar(b, S + ' deepam', dxp, 31.35, dzp, h=4.3, mat='sandstone_l', band='brass')
    lamp_stand(b, S + ' platform lamps', sx0 - 3.4, sy0 - 2.2, pl_top, h=1.9, mat='brass', scale=1.05)
    lamp_stand(b, S + ' platform lamps', sx0 + 3.4, sy0 - 2.2, pl_top, h=1.9, mat='brass', scale=1.05)
    lights.append((sx0 - 3.4, sy0 - 2.2, pl_top + 2.2))
    lights.append((sx0 + 3.4, sy0 - 2.2, pl_top + 2.2))
    flag(b, S + ' flag', sx0 + 4.25, sy0 - 3.2, pl_top, 5.4, length=1.7, height=0.62, yaw=-0.4, phase=0.8)
    flag(b, S + ' flag', sx0 - 4.25, sy0 - 3.2, pl_top, 4.6, length=1.5, height=0.56, yaw=0.5, phase=1.7)
    garland(b, S + ' garland', (sx0 - 1.10, sy0 - 1.42, pl_top + 3.25), (sx0 + 1.10, sy0 - 1.42, pl_top + 3.25), sag=0.48, n=22, r=0.075, seed=9)
    for k, (rr, mm) in enumerate([(1.65, 'sandstone_d'), (1.35, 'white'), (1.05, 'marigold'), (0.72, 'lotus_pink'), (0.40, 'vermilion')]):
        P_ring(b, S + ' rangoli', mm, sx0, sy0 - 2.55, pl_top + 0.012 + k * 0.002, rr - 0.07, rr, n=28, smooth=False)
    for k in range(16):
        a = TAU * k / 16.0
        P_ellipsoid(b, S + ' rangoli dots', 'white', (sx0 + 1.50 * math.cos(a), sy0 - 2.55 + 1.50 * math.sin(a), pl_top + 0.03), (0.07, 0.07, 0.02), n=6, rings=4)
    painted_pot(b, S + ' pots', sx0 - 2.5, sy0 - 3.0, pl_top, 0.8, 'terracotta', band='indigo', band2='marigold')
    water_pot(b, S + ' pots', sx0 + 2.45, sy0 - 3.0, pl_top, 0.8, 'brass')

    # ---- Vishuddha slab stele on the shrine approach -----------------
    Sl = G + ' | vishuddha slab'
    slx, sly = 3.55, 28.55
    slz = terrain_z(slx, sly) - 0.05
    visuddha_slab(b, Sl, slx, sly, slz, face=-1)
    lights.append((slx - 1.75, sly - 0.55, slz + 1.75))

    # ---- acacias, shrubs, tussocks along the pass --------------------
    T = G + ' | vegetation'
    acacia_specs = [(-11.6, 6.2, 6.4, 4.0, 3, 22), (10.2, 14.6, 5.8, 3.6, 5, 20),
                    (12.6, -6.4, 5.8, 3.6, 13, 20), (-11.2, -10.4, 6.2, 3.8, 15, 22),
                    (16.8, 26.0, 5.2, 3.2, 8, 18), (-18.4, 27.2, 5.0, 3.0, 11, 18),
                    (7.2, 24.0, 5.4, 3.4, 17, 18), (-15.2, 1.8, 5.6, 3.4, 19, 20),
                    (22.0, 8.0, 5.2, 3.2, 21, 16)]
    for i, (tx, ty, th, tr, tsd, cl) in enumerate(acacia_specs):
        gname = T + ' acacia sway acacia%d' % (i + 1)
        acacia_tree(b, gname, tx, ty, terrain_z(tx, ty) - 0.25, th, tr, seed=tsd, clumps=cl, canopy_g=gname)
    rng2 = random.Random(77)
    for k in range(24):
        yy = -17.0 + k * 1.95 + rng2.uniform(-0.6, 0.6)
        side = -1 if k % 2 else 1
        xx = xp(yy) + side * rng2.uniform(2.6, 3.8)
        zz = terrain_z(xx, yy)
        if -20 < yy < 33:
            desert_shrub(b, T + ' shrubs', xx, yy, zz + 0.02, rng2.uniform(0.34, 0.55), seed=400 + k,
                         mats=('leaf_d', 'leaf_yel', 'leaf', 'straw'))
    for k, (xx, yy) in enumerate([(-4.8, 10.2), (4.9, 14.4), (3.0, 21.6), (-3.6, 25.2), (6.4, 29.0), (-6.2, 21.4),
                                  (-12.5, 20.5), (-4.2, 12.6), (7.4, 18.6), (13.2, 20.4), (-15.0, 12.0), (9.0, 4.4),
                                  (-8.6, 2.2), (0.4, -9.8), (5.6, -12.6), (-4.6, -14.2), (18.6, 22.6), (-21.0, 17.4)]):
        tussock(b, T + ' grass', xx, yy, terrain_z(xx, yy) + 0.01, h=rng2.uniform(0.52, 0.82), seed=500 + k, n=11)
    for (mx, my, mm) in [(-14.2, 9.0, ('leaf', 'leaf_yel', 'straw')), (-11.0, 12.6, ('leaf_d', 'leaf_yel', 'leaf'))]:
        desert_shrub(b, T + ' shrubs', mx, my, terrain_z(mx, my) + 0.02, 0.70, seed=int(abs(mx) * 10), mats=mm, flower='marigold')

    # ---- scattered boulders, cairns and fossil stones ----------------
    for k, (bx, by, bs) in enumerate([(-9.8, 3.0, 0.7), (8.2, 1.6, 0.62), (-2.4, -7.5, 0.55), (3.4, -11.8, 0.6),
                                      (7.6, 20.2, 0.66), (-9.4, 25.2, 0.72), (0.2, 27.4, 0.5), (-6.2, -3.6, 0.48)]):
        rock_pile(b, G + ' | boulders', bx, by, terrain_z(bx, by) - 0.08, n=5, spread=1.0, size=bs, seed=700 + k,
                  mats=('sandstone', 'sandstone_d', 'sandstone_l'))
    for k, (cx, cy) in enumerate([(-2.6, -2.8), (4.2, 17.6), (-5.2, 24.2)]):
        zz = terrain_z(cx, cy)
        for j, (ox, oy, rr) in enumerate([(0, 0, 0.38), (0.32, 0.18, 0.28), (-0.24, 0.26, 0.22), (0.05, -0.30, 0.18)]):
            P_ellipsoid(b, G + ' | cairns', 'sandstone_d' if j % 2 else 'sandstone', (cx + ox, cy + oy, zz + 0.10 + (0.0 if j == 0 else 0.38)),
                        (rr, rr * 0.86, rr * 0.62), n=8, rings=4, yaw=j * 0.7, jitter=0.12, rng=random.Random(800 + k * 7 + j))
        flag(b, G + ' | cairn flags', cx + 0.02, cy, zz + 0.42, 1.35, mat=('saffron', 'cloth_red', 'indigo')[k % 3], length=0.52, height=0.30, yaw=0.6 * k, phase=0.5 * k)

    # ---- distant stratified mesas and ridges (backdrop) --------------
    Bd = G + ' | far mesas'
    for (mx, my, mh, mrx, mry, msd) in [(-41.0, 63.0, 15.0, 9.6, 7.0, 21), (36.0, 66.0, 13.0, 8.4, 6.2, 23),
                                        (-63.0, 96.0, 20.0, 12.0, 8.2, 25), (58.0, 100.0, 18.0, 11.0, 7.6, 27),
                                        (0.0, 110.0, 23.0, 13.5, 8.8, 29), (30.5, 33.0, 7.6, 4.8, 3.8, 31),
                                        (-33.0, 27.0, 6.8, 4.4, 3.4, 33)]:
        rock_strata(b, Bd, mx, my, terrain_z(mx, my) - 1.2, mh, mrx, mry, seed=msd, layers=max(8, int(mh / 1.1)),
                    mats=('sandstone_d', 'sandstone', 'sandstone_l', 'earth_red', 'sandstone'), top_scale=0.58,
                    base_scale=1.45, flutes=0.11, yaw=0.3 * msd, coll='Backdrop', talus=True, talus_mat='sand_d')
    ridge_band(b, G + ' | ridge band', 'hill_far', -340, 340, 240, -2.0, 28.0, seed=3.4, n=130, thick=30, coll='Backdrop')
    ridge_band(b, G + ' | ridge band', 'sandstone_d', -290, 290, 194, -2.0, 19.0, seed=5.2, n=120, thick=24, coll='Backdrop')
    ridge_band(b, G + ' | ridge band', 'sand_d', -230, 230, 152, -2.0, 11.0, seed=7.7, n=110, thick=18, coll='Backdrop')

    # ---- morning clouds and birds ------------------------------------
    for (cx, cy, cz, cw, cd, ch, csd, cn) in [(-98, 188, 60, 32, 9, 13, 1, 6), (74, 198, 68, 36, 10, 14, 2, 6),
                                              (8, 216, 86, 26, 8, 12, 3, 5), (-72, 206, 82, 28, 8, 12, 6, 5),
                                              (142, 160, 56, 30, 8, 11, 4, 5), (-152, 152, 54, 30, 8, 11, 5, 5)]:
        cloud_bank(b, G + ' | clouds', cx, cy, cz, cw, cd, ch, seed=csd, n_clumps=cn)
    for k, (bx, by, bz, bs, byaw) in enumerate([(-16, 36, 24, 0.50, 0.3), (-10, 44, 28, 0.42, 0.5), (-22, 50, 30, 0.46, 0.2),
                                                (12, 42, 27, 0.44, -0.3), (20, 50, 31, 0.40, -0.2), (4, 34, 22, 0.34, 0.1)]):
        bird(b, G + ' | birds', bx, by, bz, s=bs, yaw=byaw)

    # V3 animation registrations
    _bob('Desert of Echoes | oasis kund water', pivot=(-7.4, 15.8, kz + 0.50), amp=0.006, phase=0.0)
    _bob('Desert of Echoes | oasis kund lotus', pivot=(-7.4, 15.8, kz + 0.53), amp=0.015, phase=0.8)
    _ripple('Desert of Echoes | anim ripple kund', (-7.4, 15.8, kz + 0.53), amp=0.18, phase=0.0)
    _sway('Desert of Echoes | oasis kund acacia sway acacia1',
          (-3.9, 18.6, terrain_z(-3.9, 18.6) - 0.25 + 5.4 * 0.9), amp=0.034, phase=0.9, axis='z')
    for i, (tx, ty, th) in enumerate([(-10.9, 17.5, 7.6), (-11.2, 14.2, 8.2), (-6.0, 19.3, 6.6)]):
        _sway('Desert of Echoes | oasis kund palms sway palm%d' % (i + 1),
              (tx, ty, terrain_z(tx, ty) - 0.25 + th * 0.6), amp=0.040, phase=0.3 + i * 0.7, axis='x')
    for i, (tx, ty, th, tr, tsd, cl) in enumerate(acacia_specs[:9]):
        _sway('Desert of Echoes | vegetation acacia sway acacia%d' % (i + 1),
              (tx, ty, terrain_z(tx, ty) - 0.25 + th * 0.9), amp=0.032, phase=0.5 + i * 0.4, axis='z')

    return {
        'world': ('#5b8ecb', '#ffd0a0', '#e7c4a2', 0.50, 1.0, 0.46),
        'sun': ('Dawn key', 138, 28, 5.4, (1.0, 0.76, 0.52), 2.8),
        'areas': [('Cool sky fill', (-14, -12, 12), (0, 8, 2), 620, (0.74, 0.84, 1.0), 11),
                  ('Sand bounce', (2, 4, 0.8), (2, 8, 3), 200, (1.0, 0.80, 0.52), 7)],
        'point_energy': 24,
        'points': lights,
        'hero': ((0.66, -16.5, 2.45), (0.9, 10.0, 3.3), 21.0, 0.0),
        'alt': ((-12.4, -7.8, 5.05), (2.0, 10.5, 3.0), 24.0, 0.0),
        'ink': ('#2a1710', 0.92),
    }


def post_emit(scn):
    import bpy, math
    from mathutils import Vector
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 73
    scene.render.fps = 24
    for cname in ('Ink', 'Foliage'):
        if not bpy.data.collections.get(cname):
            c = bpy.data.collections.new(cname)
            scene.collection.children.link(c)

    def objs_for(group):
        pref = group + ' | '
        return [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(pref)]

    for spec in ANIM:
        kind = spec['kind']
        group = spec['group']
        objs = objs_for(group)
        if not objs:
            continue
        pivot = Vector(spec['pivot'])
        if kind == 'sway':
            amp = spec['amp']; phase = spec['phase']; axis = spec['axis']
            for o in objs:
                me = o.data
                for v in me.vertices:
                    v.co = v.co - pivot
                o.location = tuple(pivot)
                for f in range(1, 74, 6):
                    t = (f - 1) / 72.0
                    val = amp * math.sin(2 * math.pi * t + phase)
                    if axis == 'z':
                        o.rotation_euler = (0.0, 0.0, val)
                    elif axis == 'x':
                        o.rotation_euler = (val, 0.0, 0.0)
                    else:
                        o.rotation_euler = (0.0, val, 0.0)
                    o.keyframe_insert(data_path='rotation_euler', frame=f)
                o.rotation_euler = (0.0, 0.0, 0.0)
                o.keyframe_insert(data_path='rotation_euler', frame=73)
                if o.animation_data and o.animation_data.action:
                    o.animation_data.action.name = group.replace(' ', '_') + '_sway'
        elif kind == 'bob':
            amp = spec['amp']; phase = spec['phase']
            for o in objs:
                me = o.data
                for v in me.vertices:
                    v.co = v.co - pivot
                o.location = tuple(pivot)
                for f in range(1, 74, 6):
                    t = (f - 1) / 72.0
                    val = amp * math.sin(2 * math.pi * t + phase)
                    o.location = (pivot.x, pivot.y, pivot.z + val)
                    o.keyframe_insert(data_path='location', frame=f)
                o.location = tuple(pivot)
                o.keyframe_insert(data_path='location', frame=73)
                if o.animation_data and o.animation_data.action:
                    o.animation_data.action.name = group.replace(' ', '_') + '_bob'
        elif kind == 'ripple':
            amp = spec['amp']; phase = spec['phase']
            for o in objs:
                o.location = tuple(pivot)
                for f in range(1, 74, 6):
                    t = (f - 1) / 72.0
                    s = 1.0 + amp * math.sin(2 * math.pi * t + phase)
                    o.scale = (s, s, 1.0)
                    o.keyframe_insert(data_path='scale', frame=f)
                o.scale = (1.0, 1.0, 1.0)
                o.keyframe_insert(data_path='scale', frame=73)
                for f in range(1, 74, 6):
                    t = (f - 1) / 72.0
                    z = pivot.z + 0.012 * math.sin(2 * math.pi * t + phase)
                    o.location = (pivot.x, pivot.y, z)
                    o.keyframe_insert(data_path='location', frame=f)
                if o.animation_data and o.animation_data.action:
                    o.animation_data.action.name = group.replace(' ', '_') + '_ripple'

    for o in bpy.data.objects:
        if o.type == 'MESH' and ' sway ' in o.name:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            bpy.data.collections['Foliage'].objects.link(o)
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'anim ripple' in o.name:
            if 'Ink' not in [c.name for c in o.users_collection]:
                bpy.data.collections['Ink'].objects.link(o)

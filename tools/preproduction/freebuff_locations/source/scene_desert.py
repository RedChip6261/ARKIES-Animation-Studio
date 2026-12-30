"""Desert of Echoes | carved stone ears, buried sage and ridge shrine - morning (E072_S1)."""
from arkies_cel import *


def stone_ear(b, g, x, y, z0, h, yaw=0.0, flip=1, mat='sandstone', coll='Ink'):
    """Colossal wind-carved stone ear emerging from a dune (E072 'wide stone ears')."""
    cy, sy = math.cos(yaw), math.sin(yaw)
    f = flip
    # outer shell: tilted tall ovoid built from two ellipsoids
    P_ellipsoid(b, g, mat, (x, y, z0 + h * 0.56), (h * 0.205, h * 0.085, h * 0.50), n=18, rings=9, yaw=yaw, jitter=0.035, rng=random.Random(int(h * 100) + 3), coll=coll)
    # pointed upper helix and rounded lobe
    P_ellipsoid(b, g, mat, (x - sy * f * h * 0.02, y + cy * f * h * 0.02, z0 + h * 0.90), (h * 0.105, h * 0.07, h * 0.16), n=14, rings=7, yaw=yaw, coll=coll)
    P_ellipsoid(b, g, mat, (x - sy * f * h * 0.015, y + cy * f * h * 0.015 - 0.02, z0 + h * 0.11), (h * 0.085, h * 0.065, h * 0.10), n=14, rings=7, yaw=yaw, coll=coll)
    # recessed concha facing the camera (-Y)
    cc = (x, y - h * 0.052, z0 + h * 0.58)
    P_ellipsoid(b, g, 'sandstone_d', cc, (h * 0.125, h * 0.055, h * 0.37), n=16, rings=8, yaw=yaw, coll=coll)
    P_ellipsoid(b, g, 'sandstone_d' if mat != 'sandstone' else 'bark_d', (cc[0], cc[1] - h * 0.025, cc[2]), (h * 0.07, h * 0.04, h * 0.2), n=12, rings=6, yaw=yaw, coll=coll)
    # raised helix rim around the concha (carved C scroll)
    P_torus(b, g, 'sandstone_l', (x, y - h * 0.085, cc[2]), h * 0.14, h * 0.022, n=26, m=7, axis='y', arc=TAU * 0.76, yaw=0.0, coll=coll)
    # inner carved spiral tube
    pts, rad = [], []
    for k in range(18):
        t = k / 17.0
        a = -0.5 + t * 4.4
        rr = h * (0.085 * (1.0 - 0.72 * t))
        pts.append((x + rr * math.cos(a) * 0.9, y - h * 0.115, cc[2] - h * 0.02 + rr * math.sin(a)))
        rad.append(h * 0.016 * (1.0 - 0.5 * t))
    P_tube(b, g, 'sandstone_l', pts, rad, n=6, coll=coll)
    # carved ear ornaments: rings and studs on the upper rim
    for k in range(4):
        zz = z0 + h * (0.72 + k * 0.07)
        P_ellipsoid(b, g, 'marble_warm', (x + sy * 0.02, y - h * 0.085, zz), (h * 0.022, h * 0.02, h * 0.022), n=7, rings=4, coll=coll)
    # sand mound swallowing the base
    P_ellipsoid(b, g, 'sand_lit', (x, y - 0.15, z0 - h * 0.03), (h * 0.46, h * 0.32, h * 0.16), n=16, rings=6, yaw=0.25, coll=coll)
    P_ellipsoid(b, g, 'sand', (x + h * 0.28, y - 0.1, z0 - h * 0.07), (h * 0.34, h * 0.24, h * 0.11), n=14, rings=5, yaw=-0.2, coll=coll)


def broken_pillar(b, g, x, y, z0, h, r=0.42, tilt=0.0, mat='sandstone'):
    P_cyl(b, g, mat, (x, y, z0), r * 1.18, r * 1.05, h * 0.45, n=14)
    P_ellipsoid(b, g, mat, (x + tilt * h * 0.35, y, z0 + h * 0.55), (r * 1.05, r * 1.05, h * 0.45), n=14, rings=7, yaw=tilt)
    P_cyl(b, g, 'sandstone_d', (x + tilt * h * 0.5, y, z0 + h * 0.85), r * 1.2, r * 1.32, h * 0.12, n=14)
    P_box(b, g, 'sand_lit', (x, y - 0.1, z0 - 0.15), (r * 5.0, r * 4.0, r * 1.1))


def sage_head(b, g, c, s=1.0, yaw=-0.4, mat='sandstone'):
    """Half-buried colossal carved head (serene, eyes closed, topknot)."""
    x, y, z = c
    P_ellipsoid(b, g, mat, (x, y, z), (2.1 * s, 1.75 * s, 2.35 * s), n=18, rings=10, yaw=yaw, jitter=0.03, rng=random.Random(7))
    P_ellipsoid(b, g, mat, (x + 0.05, y + 0.05, z + 2.0 * s), (1.15 * s, 1.05 * s, 1.0 * s), n=14, rings=7, yaw=yaw)
    P_ellipsoid(b, g, mat, (x + 0.05, y + 0.05, z + 2.95 * s), (0.55 * s, 0.5 * s, 0.55 * s), n=12, rings=6, yaw=yaw)
    P_lathe(b, g, 'gold', x + 0.05, y + 0.05, [(0.12 * s, 0.0), (0.1 * s, 0.1 * s), (0.16 * s, 0.25 * s), (0.0, 0.5 * s)], z0=z + 3.42 * s, n=10)
    # hair curls across the forehead
    for k in range(9):
        a = -0.9 + k * 0.225
        P_ellipsoid(b, g, 'sandstone_l', (x - 0.15 * s + a * 1.3 * s, y - 1.5 * s - 0.06 * abs(a) * s, z + 1.58 * s - abs(a) * 0.34 * s),
                    (0.2 * s, 0.15 * s, 0.18 * s), n=8, rings=4)
    # brows, closed eyes, nose, lips (carved relief)
    for sg in (-1, 1):
        P_ellipsoid(b, g, 'sandstone_d', (x + sg * 0.82 * s, y - 1.62 * s, z + 0.42 * s), (0.62 * s, 0.16 * s, 0.12 * s), n=10, rings=5, yaw=sg * -0.18 - 0.2)
        P_ellipsoid(b, g, 'bark_d', (x + sg * 0.8 * s, y - 1.76 * s, z + 0.2 * s), (0.5 * s, 0.1 * s, 0.075 * s), n=10, rings=4, yaw=sg * -0.12 - 0.2)
        P_ellipsoid(b, g, 'sandstone_l', (x + sg * 1.95 * s, y - 0.6 * s, z - 0.15 * s), (0.36 * s, 0.26 * s, 0.72 * s), n=10, rings=6, yaw=sg * 0.25)
    P_ellipsoid(b, g, 'sandstone_l', (x - 0.15 * s, y - 1.82 * s, z - 0.16 * s), (0.3 * s, 0.36 * s, 0.62 * s), n=10, rings=6, yaw=-0.15)
    P_ellipsoid(b, g, 'sandstone_d', (x - 0.2 * s, y - 1.68 * s, z - 0.86 * s), (0.5 * s, 0.2 * s, 0.16 * s), n=10, rings=5, yaw=-0.1)
    P_ellipsoid(b, g, 'sandstone_d', (x - 0.2 * s, y - 1.63 * s, z - 1.06 * s), (0.42 * s, 0.2 * s, 0.15 * s), n=10, rings=5, yaw=-0.1)
    # buried torso behind
    P_box(b, g, mat, (x + 0.4 * s, y + 2.4 * s, z - 0.3 * s), (4.6 * s, 2.4 * s, 2.2 * s), yaw=yaw, pitch=0.12)
    P_ellipsoid(b, g, 'sandstone_l', (x + 0.1 * s, y - 1.2 * s, z - 0.9 * s), (2.2 * s, 1.3 * s, 0.7 * s), n=14, rings=6, yaw=yaw)


def build(b):
    G = 'Desert of Echoes'
    # ---- sand floor, dune sea and skyline ---------------------------
    P_box(b, G + ' | sand floor', 'sand', (0, 30, -0.9), (420, 420, 0.9))
    for (x, y, z, rx, ry, rz, m, yw) in [
        (-15, -6.5, -1.3, 10.5, 7.5, 2.3, 'sand_lit', 0.2), (14, -6.0, -1.5, 11.0, 8.0, 2.5, 'sand', -0.25),
        (-19, 8.0, -2.2, 12.5, 10.0, 4.0, 'sand_d', 0.3), (16.5, 10.5, -2.6, 14.5, 11.0, 5.0, 'sand_lit', -0.3),
        (0, 34, -3.0, 27, 16, 7.0, 'sand_d', 0.0), (-33, 27, -3.2, 21, 14, 6.2, 'sand', 0.3), (33, 31, -3.2, 23, 15, 6.8, 'sand_lit', -0.3),
        (-6, 15.5, -1.6, 9.0, 6.0, 2.4, 'sand_lit', 0.15), (9.5, 15.0, -1.8, 8.0, 5.4, 2.2, 'sand', -0.15),
        (-30, -10, -1.8, 14.0, 9.0, 2.8, 'sand_d', 0.0), (30, 4, -2.0, 10.0, 8.0, 3.0, 'sand_d', 0.0)]:
        P_ellipsoid(b, G + ' | dunes', m, (x, y, z), (rx, ry, rz), n=20, rings=9, yaw=yw, jitter=0.04, rng=random.Random(int(x * 7 + y)), coll='Ink')
    # wind-carved ripple ridges on the near-left dune
    for k in range(7):
        x0 = -23.0 + k * 1.25
        P_tube(b, G + ' | dune ripples', 'sand_d', [(x0, -11.5, 0.55 + 0.16 * math.sin(k)), (x0 + 1.2, -9.4, 0.95 - k * 0.03), (x0 + 2.3, -7.2, 1.02 - k * 0.05)],
               0.085, n=5, coll='Ink')
    for k in range(6):
        x0 = 9.6 + k * 1.3
        P_tube(b, G + ' | dune ripples', 'sand_d', [(x0, -11.0, 0.6 + 0.14 * math.cos(k)), (x0 + 1.4, -8.8, 0.98), (x0 + 2.8, -6.4, 1.05 - k * 0.04)],
               0.09, n=5, coll='Ink')
    # ---- colossal stone ears ----------------------------------------
    E = G + ' | stone ears'
    stone_ear(b, E, -6.4, 5.6, 0.35, 7.8, yaw=0.12, flip=1)
    stone_ear(b, E, 6.6, 8.8, 1.05, 6.6, yaw=-0.18, flip=-1, mat='sandstone')
    stone_ear(b, E, -19.5, 17.5, 1.6, 5.6, yaw=0.35, flip=1, mat='sandstone_d')
    stone_ear(b, E, 19.5, 14.0, 1.2, 4.4, yaw=-0.4, flip=-1, mat='sandstone_d')
    stone_ear(b, E, -28.0, 31.0, 3.0, 5.0, yaw=0.1, flip=1, mat='sandstone_d')
    # ---- buried sage head and torso ---------------------------------
    sage_head(b, G + ' | buried sage', (4.5, 3.6, 0.95), 1.0, yaw=-0.42)
    P_ellipsoid(b, G + ' | drifting sand', 'sand_lit', (4.6, 1.5, 0.2), (3.0, 1.7, 0.62), n=16, rings=7, yaw=-0.3)
    # ---- ruined torana, pillars and carved blocks -------------------
    R = G + ' | ruins'
    broken_pillar(b, R, -1.4, 13.4, 2.5, 4.6, r=0.42, tilt=0.1)
    broken_pillar(b, R, 3.3, 13.0, 2.2, 3.6, r=0.42, tilt=-0.16, mat='sandstone_d')
    P_box(b, R, 'sandstone', (0.95, 13.2, 7.15), (6.4, 0.7, 0.7), pitch=0.13, yaw=0.05)
    P_box(b, R, 'sandstone_l', (0.95, 13.2, 7.55), (6.0, 0.55, 0.18), pitch=0.13, yaw=0.05)
    for k, (px, py, zz, yw) in enumerate([(-10.6, -2.6, 0.55, 0.3), (-3.2, -3.4, 0.1, -0.4), (10.8, -3.0, 0.5, 0.5), (2.0, 8.6, 0.75, 0.15)]):
        P_box(b, R, 'sandstone_d' if k % 2 else 'sandstone', (px, py, zz), (1.7, 0.9, 0.65), yaw=yw, roll=0.12 * (1 if k % 2 else -1))
        P_box(b, R, 'sandstone_l', (px, py, zz + 0.34), (1.4, 0.7, 0.06), yaw=yw)
    # wind-worn standing pillar near the right dune
    broken_pillar(b, R, 11.4, 2.6, 0.3, 3.8, r=0.38, tilt=-0.05, mat='sandstone')
    # ---- ridge shrine on the left-back dune -------------------------
    S = G + ' | ridge shrine'
    sx, sy, sz = -9.8, 17.6, 3.05
    P_box(b, S, 'sandstone_d', (sx, sy, sz + 0.2), (3.2, 2.6, 0.4))
    P_box(b, S, 'sandstone', (sx, sy, sz + 0.5), (2.6, 2.0, 0.22))
    P_box(b, S, 'sandstone', (sx, sy, sz + 1.35), (1.5, 1.2, 1.45))
    P_box(b, S, 'bark_d', (sx, sy - 0.63, sz + 1.2), (0.55, 0.08, 0.95))
    for dxx in (-1, 1):
        for dyy in (-1, 1):
            pillar(b, S + ' pillars', sx + dxx * 0.95, sy + dyy * 0.7, 1.75, mat='sandstone_l', band='gold', r=0.13, z0=sz + 0.6, brackets=False)
    for k, (w, zz) in enumerate([(2.5, 2.55), (2.0, 2.95), (1.45, 3.32), (0.9, 3.66)]):
        P_box(b, S, 'sandstone' if k % 2 else 'sandstone_l', (sx, sy, sz + zz), (w, w * 0.82, 0.3))
    P_lathe(b, S, 'gold', sx, sy, [(0.16, 0.0), (0.22, 0.1), (0.08, 0.26), (0.0, 0.5)], z0=sz + 3.8, n=10)
    flag(b, S + ' flag', sx + 1.7, sy - 0.9, sz + 0.45, 3.4, length=1.3, height=0.5, yaw=0.4, phase=1.2)
    garland(b, S + ' garland', (sx - 0.95, sy - 0.75, sz + 2.5), (sx + 0.95, sy - 0.75, sz + 2.5), sag=0.38, n=16, r=0.07, seed=5)
    # ---- dry acacias, torn banner, small rocks ----------------------
    acacia(b, G + ' | acacias', -13.8, 1.6, 0.35, 5.8, 3.6, seed=3)
    acacia(b, G + ' | acacias', 12.9, 5.4, 0.7, 5.0, 3.2, seed=5)
    acacia(b, G + ' | acacias', 22.5, 22.0, 4.2, 5.6, 3.4, seed=8)
    acacia(b, G + ' | acacias', -23.0, 11.0, 1.4, 4.6, 3.0, seed=11)
    Bn = G + ' | torn banner'
    bx, by = -1.8, 10.0
    P_tube(b, Bn, 'teak_d', [(bx, by, 0.9), (bx + 0.2, by, 4.9)], [0.075, 0.05], n=6)
    P_ellipsoid(b, Bn, 'brass', (bx + 0.2, by, 5.0), (0.11, 0.11, 0.14), n=8, rings=4)
    for k in range(4):
        P_quad(b, Bn, 'indigo' if k % 2 else 'cloth_red',
               (bx + 0.2 + k * 0.34, by + 0.03 * k, 4.75 - k * 0.07),
               (bx + 0.2 + (k + 1) * 0.34, by + 0.03 * (k + 1), 4.68 - (k + 1) * 0.07),
               (bx + 0.2 + (k + 1) * 0.34 - 0.06, by + 0.03 * (k + 1), 4.68 - 0.55 - (k + 1) * 0.07 + (k % 2) * 0.12),
               (bx + 0.2 + k * 0.34 - 0.02, by + 0.03 * k, 4.2 - k * 0.07))
    # scattered stones
    rng = random.Random(19)
    for k in range(16):
        px, py = rng.uniform(-10, 10), rng.uniform(-7, 9)
        P_ellipsoid(b, G + ' | stones', 'sandstone_d' if k % 2 else 'sand_d', (px, py, 0.12 + rng.uniform(0, 0.15)),
                    (rng.uniform(0.18, 0.5), rng.uniform(0.15, 0.4), rng.uniform(0.1, 0.26)), n=7, rings=4, yaw=rng.uniform(0, TAU), jitter=0.18, rng=rng)

    return {
        'world': ('#6aa8dc', '#fbe3bd', '#c3c9dc', 0.50, 1.0, 0.45),
        'sun': ('Morning key', 122, 37, 5.0, (1.0, 0.88, 0.70), 2.8),
        'areas': [('Cool sky fill', (-9, -8, 9), (0, 6, 2), 480, (0.72, 0.82, 1.0), 10),
                  ('Sand bounce', (4, 0, 1.0), (0, 5, 4), 170, (1.0, 0.8, 0.58), 7)],
        'point_energy': 20,
        'points': [],
        'hero': ((1.4, -16.8, 2.25), (-0.8, 8.0, 3.9), 24.0, 0.02),
        'alt': ((-11.8, -10.4, 2.7), (0.8, 9.0, 3.6), 27.0, 0.0),
        'ink': ('#2a1710', 1.4),
    }

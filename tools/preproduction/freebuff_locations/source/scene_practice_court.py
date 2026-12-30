"""Tejaswi Peetham | Practice ring and training court - afternoon (E041_S1, E042_S1; shed cut for E038_S2)."""
from arkies_cel import *


def archery_butt(b, g, x, y, yaw=0.0):
    """Tripod straw butt with painted concentric target rings (faces -Y)."""
    for s in (-1, 1):
        P_tube(b, g, 'teak_d', [(x + s * 0.62, y + 0.35, 0.0), (x + s * 0.08, y, 1.15)], 0.06, n=6)
    P_tube(b, g, 'teak_d', [(x, y + 0.85, 0.0), (x, y + 0.05, 1.15)], 0.06, n=6)
    c = (x, y - 0.06, 1.42)
    P_disc_y(b, g, 'straw', c, 0.84, 0.18, n=28, bulge=0.06)
    for R, mat, dy in [(0.62, 'vermilion', 0.012), (0.43, 'cream', 0.022), (0.26, 'indigo', 0.032), (0.11, 'gold', 0.042)]:
        P_disc_y(b, g, mat, (c[0], c[1] - dy, c[2]), R, 0.03, n=24, bulge=0.0)
    P_torus(b, g, 'teak', (c[0], c[1] + 0.06, c[2]), 0.84, 0.035, n=22, m=6, axis='y')
    # a spent arrow planted by the butt
    P_tube(b, g, 'teak_hi', [(x + 0.5, y + 0.15, 1.32), (x + 0.72, y - 0.05, 1.55)], 0.014, n=5)
    P_ellipsoid(b, g, 'cloth_red', (x + 0.74, y - 0.07, 1.57), (0.04, 0.05, 0.07), n=6, rings=4)


def build(b):
    G = 'Practice court'
    # ---- site and enclosure ------------------------------------------
    P_box(b, G + ' | terrain', 'earth', (0, 20, -0.85), (420, 420, 0.8))
    hills(b, 'Distant hills', [
        (-90, 150, 70, 42, 24, 'hill_far'), (10, 170, 90, 48, 30, 'hill_far'), (100, 150, 66, 40, 22, 'hill_far'),
        (-40, 105, 44, 26, 14, 'hill_near'), (60, 108, 48, 28, 16, 'hill_near')])
    P_box(b, G + ' | court base', 'sandstone_d', (0, 1.5, -0.3), (29.5, 24.0, 0.6))
    P_box(b, G + ' | court earth', 'earth_red', (0, 1.5, -0.06), (26.0, 20.6, 0.2))
    P_box(b, G + ' | court border', 'granite', (0, -8.45, -0.01), (26.2, 0.45, 0.14))
    # compound walls (left, right, back)
    for s in (-1, 1):
        xw = s * 12.9
        P_box(b, G + ' | compound wall', 'granite_d', (xw, 1.5, 0.35), (0.7, 20.2, 0.7))
        P_box(b, G + ' | compound wall', 'marble', (xw, 1.5, 1.95), (0.56, 20.0, 2.5))
        P_box(b, G + ' | compound wall', 'marble_warm', (xw, 1.5, 3.3), (0.86, 20.2, 0.26))
        for k in range(7):
            py = -7.9 + k * 3.1
            P_box(b, G + ' | compound wall', 'marble_warm', (s * 12.55, py, 1.95), (0.22, 0.55, 2.5))
            P_box(b, G + ' | compound wall', 'saffron' if k % 2 else 'cloth_green', (s * 12.42, py + 0.7, 1.95), (0.05, 0.5, 1.55))
            P_box(b, G + ' | compound wall', 'marigold', (s * 12.41, py + 0.7, 1.2), (0.05, 0.5, 0.13))
    P_box(b, G + ' | back wall', 'granite_d', (0, 11.6, 0.35), (26.3, 0.7, 0.7))
    P_box(b, G + ' | back wall', 'marble', (0, 11.6, 2.2), (26.0, 0.56, 3.0))
    P_box(b, G + ' | back wall', 'marble_warm', (0, 11.6, 3.8), (26.2, 0.88, 0.26))
    # front gateway posts
    for s in (-1, 1):
        pillar(b, G + ' | gateway', s * 5.6, -8.5, 4.3, mat='marble', band='gold', r=0.3)
        flower_bush(b, G + ' | gateway urns', s * 6.6, -8.5, 0.0, 0.8, seed=71 + s)
    garland(b, G + ' | gateway toran', (-5.6, -8.65, 4.35), (5.6, -8.65, 4.35), sag=0.6, n=34, r=0.085, seed=73)
    # ---- training shed at the back -----------------------------------
    S = G + ' | training shed'
    P_box(b, S, 'granite_d', (0, 10.0, 0.2), (13.4, 3.6, 0.4))
    P_box(b, S, 'granite_l', (0, 10.0, 0.43), (13.0, 3.3, 0.07))
    for k in range(5):
        pillar(b, S + ' pillars', -6.0 + k * 3.0, 8.55, 3.85, mat='teak', band='gold', r=0.22, z0=0.46, plinth='granite')
        pillar(b, S + ' pillars', -6.0 + k * 3.0, 11.2, 3.85, mat='teak', band='gold', r=0.22, z0=0.46, plinth='granite', brackets=False)
    P_box(b, S, 'teak_d', (0, 8.55, 4.46), (13.2, 0.44, 0.36))
    P_box(b, S, 'teak_d', (0, 11.2, 4.46), (13.2, 0.44, 0.36))
    P_box(b, S, 'gold', (0, 8.3, 4.36), (12.6, 0.07, 0.1))
    P_box(b, S, 'cloth_red', (0, 11.25, 2.6), (12.6, 0.5, 4.0))
    P_box(b, S, 'teak_d', (0, 11.16, 1.85), (1.0, 0.12, 2.7))
    P_box(b, S, 'teak', (0, 11.12, 1.85), (0.22, 0.14, 2.5))
    roof_tiles(b, S + ' roof', -7.0, 7.0, 9.9, 6.45, 8.0, 11.9, 4.72, step=0.66)
    for s in (-1, 1):
        garland(b, S + ' torans', (s * 0.25, 8.3, 4.32), (s * 2.9, 8.3, 4.32), sag=0.45, n=18, r=0.08, seed=80 + s)
    lamp = hanging_lamp(b, S + ' hanging lamp', 0, 9.8, 4.9, drop=0.9, s=1.0)
    for k in range(4):
        P_box(b, S + ' floor mats', 'cloth_green' if k % 2 == 0 else 'indigo', (-4.2 + k * 2.8, 9.7, 0.48), (2.0, 1.3, 0.05))
        P_box(b, S + ' floor mats', 'marigold', (-4.2 + k * 2.8, 9.7, 0.508), (2.06, 0.16, 0.012))
    for (px, py, s, m) in [(-5.6, 8.0 + 0.9, 0.9, 'brass'), (-4.7, 9.1, 0.8, 'copper'), (5.6, 9.1, 0.85, 'brass_l')]:
        water_pot(b, S + ' shed pots', px, py, 0.47, s, m)
    flag(b, S + ' roof flags', -6.5, 9.9, 6.4, 2.5, length=1.4, height=0.52, yaw=0.4, phase=0.5)
    flag(b, S + ' roof flags', 6.5, 9.9, 6.4, 2.5, length=1.4, height=0.52, yaw=PI - 0.4, phase=1.7)
    # ---- circular sparring ring -------------------------------------
    R = G + ' | practice ring'
    rx, ry = 0.0, 1.2
    P_cyl(b, R, 'granite', (rx, ry, 0.0), 4.75, 4.72, 0.16, n=48, smooth=True)
    P_cyl(b, R, 'earth_red', (rx, ry, 0.0), 4.36, 4.34, 0.185, n=48, smooth=True)
    P_ring(b, R, 'marble_warm', rx, ry, 0.175, 4.3, 4.74, n=48)
    zt = 0.19
    for rr, w, m in [(3.95, 0.07, 'white'), (3.25, 0.06, 'turmeric'), (2.55, 0.07, 'white'), (1.35, 0.06, 'vermilion')]:
        P_ring(b, R, m, rx, ry, zt + 0.002, rr, rr + w, n=48)
    for i in range(16):
        a = TAU * i / 16
        P_box(b, R, 'white', (rx + 3.6 * math.cos(a), ry + 3.6 * math.sin(a), zt), (0.07, 1.2, 0.01), yaw=a + PI / 2)
    for i in range(12):
        a = TAU * i / 12
        P_ellipsoid(b, R, 'vermilion' if i % 2 else 'marigold', (rx + 1.9 * math.cos(a), ry + 1.9 * math.sin(a), zt + 0.006),
                    (0.5, 0.22, 0.012), n=8, rings=4, yaw=a)
    P_ring(b, R, 'white', rx, ry, zt + 0.004, 0.55, 0.64, n=24)
    P_ring(b, R, 'marigold', rx, ry, zt + 0.004, 0.25, 0.31, n=16)
    # ring entrance step at the front
    P_box(b, R, 'granite_l', (0, ry - 5.0, 0.09), (3.0, 0.8, 0.18))
    P_box(b, R, 'marble_warm', (0, ry - 5.0, 0.2), (2.7, 0.62, 0.05))
    # ---- training posts, staff rack, water table --------------------
    Tp = G + ' | training posts'
    for (px, py, yaw) in [(-7.0, 4.1, 0.3), (7.0, 3.2, -0.3), (-6.8, -4.4, 0.2)]:
        P_cyl(b, Tp, 'granite_d', (px, py, 0.0), 0.42, 0.4, 0.14, n=12)
        P_cyl(b, Tp, 'teak', (px, py, 0.12), 0.23, 0.2, 2.25, n=12)
        P_cyl(b, Tp, 'straw', (px, py, 1.55), 0.3, 0.3, 0.7, n=12)
        for zz in (0.95, 1.1, 1.25, 2.1):
            P_torus(b, Tp, 'sand_d', (px, py, zz), 0.27, 0.035, n=12, m=5)
        P_ellipsoid(b, Tp, 'teak_hi', (px, py, 2.42), (0.2, 0.2, 0.14), n=10, rings=5)
    Sr = G + ' | staff rack'
    sx0, sy0 = -9.9, 0.9
    for sx in (-1, 1):
        P_box(b, Sr, 'teak_d', (sx0 + sx * 0.95, sy0, 1.2), (0.14, 0.14, 2.4))
    P_box(b, Sr, 'teak', (sx0, sy0, 2.28), (2.2, 0.18, 0.16))
    P_box(b, Sr, 'teak', (sx0, sy0, 0.42), (2.1, 0.3, 0.14))
    for k in range(6):
        off = -0.78 + k * 0.31
        P_tube(b, Sr, 'teak_hi' if k % 2 else 'bark', [(sx0 + off - 0.04, sy0 - 0.1, 0.1), (sx0 + off + 0.06, sy0 - 0.28, 2.5)], 0.032, n=6)
    for k in range(3):
        P_cyl(b, Sr, 'cloth_red' if k % 2 else 'marigold', (sx0 - 0.68 + k * 0.3, sy0 - 0.2, 1.98 + k * 0.03), 0.045, 0.045, 0.13, n=8)
    # water table (token table from E041)
    Bn = G + ' | water table'
    tx, ty = 6.9, 6.9
    P_box(b, Bn, 'teak_d', (tx, ty, 0.78), (2.3, 0.95, 0.12))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P_box(b, Bn, 'teak', (tx + sx * 1.0, ty + sy * 0.36, 0.38), (0.12, 0.12, 0.76))
    P_box(b, Bn, 'teak_hi', (tx, ty, 0.88), (2.4, 1.02, 0.05))
    water_pot(b, Bn + ' pots', tx - 0.75, ty - 0.05, 0.9, 0.72, 'brass')
    water_pot(b, Bn + ' pots', tx - 0.1, ty + 0.1, 0.9, 0.66, 'copper')
    for k in range(3):
        P_lathe(b, Bn + ' clay cups', 'terracotta', tx + 0.48 + k * 0.16, ty - 0.22, [(0.035, 0.0), (0.06, 0.04), (0.07, 0.12), (0.066, 0.125)], z0=0.9, n=9)
    P_cyl(b, Bn, 'gold', (tx + 0.55, ty + 0.2, 0.905), 0.12, 0.12, 0.025, n=14)
    P_ellipsoid(b, Bn, 'cloth_yel', (tx + 0.15, ty + 0.28, 0.93), (0.32, 0.14, 0.035), n=8, rings=4)
    # water pot cluster on the ground beside the table
    for (dx, dy, s, m) in [(0.9, -1.2, 0.95, 'brass'), (1.6, -0.7, 0.8, 'terracotta'), (1.35, -1.65, 0.85, 'copper')]:
        water_pot(b, G + ' | water pots', tx + dx, ty + dy, 0.0, s, m)
    # bench at the left front
    P_box(b, G + ' | bench', 'granite', (-8.9, -3.1, 0.22), (2.7, 0.9, 0.44))
    P_box(b, G + ' | bench', 'marble_warm', (-8.9, -3.1, 0.47), (2.85, 1.0, 0.1))
    P_box(b, G + ' | bench', 'saffron', (-9.4, -3.1, 0.58), (0.8, 0.55, 0.12))
    P_box(b, G + ' | bench', 'marigold', (-9.4, -3.1, 0.645), (0.16, 0.57, 0.02))
    water_pot(b, G + ' | bench pot', -8.25, -3.1, 0.52, 0.8, 'brass')
    # ---- archery butts on the right-front ---------------------------
    archery_butt(b, G + ' | archery butts', 8.4, -3.6)
    archery_butt(b, G + ' | archery butts', 10.2, -1.0)
    archery_butt(b, G + ' | archery butts', 7.6, -6.2)
    # ---- flags, deepams, trees, flowers -----------------------------
    flag(b, G + ' | corner flags', -5.9, -5.9, 0.0, 7.0, length=1.8, height=0.62, yaw=0.5, phase=0.4)
    flag(b, G + ' | corner flags', 5.9, -5.9, 0.0, 7.0, length=1.8, height=0.62, yaw=PI - 0.5, phase=1.7)
    lights = []
    for (lx, ly, h) in [(-5.2, 7.4, 1.85), (5.2, 7.4, 1.85), (-9.4, -6.6, 1.7), (9.6, 7.8, 1.7)]:
        p = lamp_stand(b, G + ' | deepams', lx, ly, 0.0, h, 'brass', 1.05)
        if p:
            lights.append(p)
    tree_round(b, G + ' | neem trees', -10.6, 9.2, -0.3, 10.8, 4.0, seed=41)
    tree_round(b, G + ' | neem trees', 10.8, 9.4, -0.3, 9.8, 3.7, seed=43)
    for i, (fx, fy, fr) in enumerate([(-11.6, -6.4, 0.85), (11.5, -7.5, 0.8), (-11.6, 6.6, 0.7), (11.5, 5.2, 0.75), (-11.2, 0.9, 0.7)]):
        flower_bush(b, G + ' | flower bushes', fx, fy, 0.0, fr, seed=50 + i)
    # a few clay pots along the shed base
    for (px, py, s, m) in [(-5.9, 7.9, 0.85, 'terracotta'), (5.9, 7.8, 0.8, 'terracotta'), (3.0, 7.6, 0.7, 'copper')]:
        water_pot(b, G + ' | clay pots', px, py, 0.0, s, m)

    return {
        'world': ('#79b4e6', '#ffe2b6', '#b8c9e2', 0.46, 1.0, 0.46),
        'sun': ('Afternoon key', 132, 33, 4.8, (1.0, 0.86, 0.66), 3.2),
        'areas': [('Cool sky fill', (-8, -6, 8), (0, 3, 1.5), 520, (0.74, 0.86, 1.0), 9),
                  ('Red earth bounce', (0, 2, 1.2), (0, 2, 4), 150, (1.0, 0.72, 0.5), 6)],
        'point_energy': 30,
        'points': lights + [lamp],
        'hero': ((4.3, -9.9, 2.35), (-0.5, 3.8, 1.4), 24.0, 0.01),
        'alt': ((-8.9, -9.0, 2.45), (1.5, 4.2, 1.3), 26.0, 0.0),
        'ink': ('#1d1310', 1.45),
    }

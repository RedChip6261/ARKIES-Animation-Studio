"""Tejaswi Peetham | Academy gong hall and gong platform - morning (E039_S1, E039_S2)."""
from arkies_cel import *


def build(b):
    G = 'Gong hall'
    H = 5.5          # pillar height
    Z0 = 0.40        # hall floor level
    # ---- approach steps and platform --------------------------------
    P_box(b, G + ' | ground', 'earth_d', (0, 20, -0.8), (420, 420, 0.8))
    for k in range(4):
        P_box(b, G + ' | entry steps', 'granite', (0, -9.2 + k * 0.45, -0.05 + k * 0.11), (18.0 - k * 0.4, 0.55, 0.3 - k * 0.02))
        P_box(b, G + ' | entry steps', 'granite_l', (0, -9.45 + k * 0.45, -0.0 + k * 0.11), (18.0 - k * 0.4, 0.1, 0.06))
    P_box(b, G + ' | floor', 'granite', (0, 0.6, Z0 / 2), (21.0, 19.4, Z0))
    # polished floor tiles inside
    for iy in range(11):
        for ix in range(9):
            x = -9.2 + ix * 2.3
            y = -7.4 + iy * 1.75
            m = 'granite_l' if (ix + iy) % 2 == 0 else 'granite'
            P_box(b, G + ' | floor tiles', m, (x, y, Z0 + 0.015), (2.2, 1.66, 0.03))
    # ---- walls ------------------------------------------------------
    for s in (-1, 1):
        xw = s * 10.3
        P_box(b, G + ' | side walls', 'granite_d', (xw, 0.9, Z0 + 0.5), (0.7, 19.0, 1.0))
        P_box(b, G + ' | side walls', 'marble', (xw, 0.9, Z0 + 3.4), (0.62, 19.0, 4.8))
        P_box(b, G + ' | side walls', 'marble_warm', (xw, 0.9, Z0 + 5.86), (0.95, 19.2, 0.3))
        P_box(b, G + ' | side walls', 'gold', (s * 9.96, 0.9, Z0 + 5.7), (0.08, 19.0, 0.08))
        for k in range(6):
            py = -7.6 + k * 3.3
            P_box(b, G + ' | side walls', 'marble_warm', (s * 9.94, py, Z0 + 3.4), (0.24, 0.55, 4.6))
            # blind arch: recessed indigo panel with saffron border
            P_box(b, G + ' | side walls', 'indigo_d', (s * 9.9, py + 1.65, Z0 + 3.3), (0.06, 1.7, 2.4))
            P_box(b, G + ' | side walls', 'saffron', (s * 9.86, py + 1.65, Z0 + 4.52), (0.06, 1.85, 0.16))
            P_box(b, G + ' | side walls', 'gold', (s * 9.86, py + 1.65, Z0 + 2.08), (0.06, 1.85, 0.1))
            hanging_lamp(b, G + ' | wall lamps', s * 9.55, py + 1.65, Z0 + 4.3, 0.55, 0.85)
    # back wall with three sanctum bays
    P_box(b, G + ' | back wall', 'granite_d', (0, 10.1, Z0 + 0.5), (21.0, 0.8, 1.0))
    P_box(b, G + ' | back wall', 'marble', (0, 10.1, Z0 + 3.4), (21.0, 0.7, 4.8))
    P_box(b, G + ' | back wall', 'marble_warm', (0, 10.1, Z0 + 5.86), (21.2, 1.0, 0.3))
    P_box(b, G + ' | back wall', 'gold', (0, 9.73, Z0 + 5.7), (20.8, 0.08, 0.08))
    door_teak(b, G + ' | sanctum doors', 0, 9.72, Z0, 2.9, 4.0, frame='teak_hi')
    for s in (-1, 1):
        door_teak(b, G + ' | side sanctum doors', s * 6.4, 9.72, Z0, 1.9, 3.1, frame='teak_hi')
        P_box(b, G + ' | back wall', 'cloth_red', (s * 3.4, 9.68, Z0 + 3.2), (0.62, 0.06, 2.9))
        P_box(b, G + ' | back wall', 'gold', (s * 3.4, 9.63, Z0 + 4.66), (0.7, 0.06, 0.1))
        garland(b, G + ' | back wall torans', (s * 1.7, 9.6, Z0 + 4.42), (s * 5.1, 9.6, Z0 + 4.42), sag=0.45, n=20, r=0.08, seed=30 + s)
    garland(b, G + ' | back wall torans', (-1.7, 9.6, Z0 + 4.42), (1.7, 9.6, Z0 + 4.42), sag=0.42, n=18, r=0.085, seed=33)
    # ---- pillars and beams ------------------------------------------
    rows_y = [-6.2, -1.3, 3.3]
    cols_x = [-8.2, -3.1, 3.1, 8.2]
    for ry in rows_y:
        for cx in cols_x:
            pillar(b, G + ' | pillars', cx, ry, H, mat='marble', band='gold', r=0.34, z0=Z0)
        P_box(b, G + ' | beams', 'teak_d', (0, ry, Z0 + H + 0.34), (21.0, 0.52, 0.5))
        P_box(b, G + ' | beams', 'gold', (0, ry - 0.27, Z0 + H + 0.3), (20.2, 0.07, 0.1))
        P_box(b, G + ' | beams', 'saffron', (0, ry - 0.28, Z0 + H + 0.12), (20.4, 0.05, 0.2))
    for cx in cols_x:
        P_box(b, G + ' | beams', 'teak', (cx, 1.0, Z0 + H + 0.44), (0.42, 16.0, 0.34))
    P_box(b, G + ' | ceiling', 'teak_d', (0, 1.0, Z0 + H + 0.72), (21.0, 17.4, 0.16))
    for k in range(12):
        P_box(b, G + ' | ceiling coffers', 'teak' if k % 2 else 'teak_hi', (-9.2 + k * 1.67, 1.0, Z0 + H + 0.62), (0.22, 16.6, 0.2))
    # warm toned roof mass above the ceiling (seen from outside only)
    roof_tiles(b, G + ' | roof', -11.2, 11.2, 1.0, Z0 + H + 3.4, -8.2, 10.6, Z0 + H + 0.95, step=0.85)
    # torans across the hall between pillar rows
    for i, ry in enumerate(rows_y):
        for j, cx in enumerate(cols_x[:-1]):
            garland(b, G + ' | torans', (cx, ry - 0.3, Z0 + H + 0.08), (cols_x[j + 1], ry - 0.3, Z0 + H + 0.08), sag=0.5, n=18, r=0.085, seed=40 + i * 4 + j)
    # hanging brass lamps down the nave
    lamp_pts = []
    for i, (lx, ly) in enumerate([(-4.6, -1.3), (4.6, -1.3), (-4.6, 3.3), (4.6, 3.3), (0, -1.3), (0, 3.3)]):
        lamp_pts.append(hanging_lamp(b, G + ' | hanging lamps', lx, ly, Z0 + H + 0.2, drop=1.0 + (i % 2) * 0.2, s=1.0))
    # ---- gong platform and giant bronze gong ------------------------
    P = G + ' | gong platform'
    gy = 4.6
    for k in range(5):
        P_box(b, P, 'granite', (0, gy - 2.2 + k * 0.34, Z0 + 0.11 + k * 0.22), (6.2 - k * 0.28, 0.66, 0.22 + (0.0 if k < 4 else 0.5)))
        P_box(b, P, 'marble_warm' if k == 4 else 'granite_l', (0, gy - 2.2 + k * 0.34, Z0 + 0.225 + k * 0.22), (6.2 - k * 0.28, 0.66, 0.045) if k < 4 else (4.3, 2.9, 0.06))
    top_z = Z0 + 0.22 * 5 + 0.44
    top_z = Z0 + 1.9 * 0.22 + 0.44 + 0.05
    # simple raised dais under the frame
    P_box(b, P, 'granite', (0, gy, Z0 + 0.42), (4.9, 2.9, 0.84))
    P_box(b, P, 'granite_l', (0, gy, Z0 + 0.87), (5.1, 3.1, 0.08))
    base = Z0 + 0.91
    # heavy carved teak frame
    for s in (-1, 1):
        px = s * 1.95
        P_box(b, G + ' | gong frame', 'granite_d', (px, gy, base + 0.16), (0.95, 0.95, 0.32))
        P_box(b, G + ' | gong frame', 'teak_d', (px, gy, base + 1.95), (0.48, 0.52, 3.3))
        P_box(b, G + ' | gong frame', 'teak_hi', (px, gy, base + 0.9), (0.55, 0.59, 0.16))
        P_box(b, G + ' | gong frame', 'gold', (px, gy, base + 1.02), (0.57, 0.61, 0.07))
        P_box(b, G + ' | gong frame', 'teak_hi', (px, gy, base + 2.6), (0.54, 0.58, 0.2))
        # outward curved bracket horns
        P_box(b, G + ' | gong frame', 'teak', (px + s * 0.5, gy, base + 3.95), (1.0, 0.34, 0.3), roll=s * -0.35)
        P_box(b, G + ' | gong frame', 'gold', (px + s * 0.98, gy, base + 4.18), (0.26, 0.4, 0.16), roll=s * -0.35)
    P_box(b, G + ' | gong frame', 'teak_d', (0, gy, base + 3.98), (5.3, 0.58, 0.56))
    P_box(b, G + ' | gong frame', 'teak_hi', (0, gy - 0.3, base + 3.98), (4.7, 0.06, 0.3))
    P_box(b, G + ' | gong frame', 'gold', (0, gy - 0.31, base + 3.98), (4.5, 0.05, 0.08))
    for s in (-1, 1):
        P_box(b, G + ' | gong frame', 'teak', (s * 1.95, gy, base + 3.62), (0.22, 0.3, 0.9), roll=s * 0.55)
    # gong disc in the XZ plane facing -Y
    gc = (0.0, gy - 0.15, base + 2.15)
    R = 1.62
    P_disc_y(b, G + ' | bronze gong', 'bronze', gc, R, 0.16, n=44, bulge=0.32)
    for rr, tub in [(R - 0.02, 0.085), (R * 0.72, 0.03), (R * 0.42, 0.035)]:
        P_torus(b, G + ' | bronze gong', 'bronze_d' if rr > 1 else 'gold', (gc[0], gc[1] - 0.17, gc[2]), rr, tub, n=36, m=7, axis='y')
    P_ellipsoid(b, G + ' | bronze gong', 'gold', (gc[0], gc[1] - 0.3, gc[2]), (0.36, 0.1, 0.36), n=18, rings=6)
    P_torus(b, G + ' | bronze gong', 'bronze_d', (gc[0], gc[1] - 0.345, gc[2]), 0.2, 0.025, n=20, m=6, axis='y')
    # suspension loops and rods
    for s in (-1, 1):
        sx = s * 0.55
        sz = gc[2] + math.sqrt(R * R - sx * sx) - 0.06
        P_torus(b, G + ' | gong frame', 'brass', (sx, gc[1], sz + 0.02), 0.12, 0.035, n=12, m=6, axis='y')
        P_tube(b, G + ' | gong frame', 'brass', [(sx, gc[1], sz + 0.1), (sx * 0.8, gc[1], base + 3.95)], 0.035, n=6)
    # saffron cloth tied around the beam + marigold garlands
    P_box(b, G + ' | gong cloth', 'saffron', (-1.0, gy - 0.32, base + 3.78), (0.9, 0.08, 0.42))
    P_box(b, G + ' | gong cloth', 'saffron', (-1.25, gy - 0.36, base + 3.25), (0.36, 0.05, 0.85), roll=0.1)
    P_box(b, G + ' | gong cloth', 'marigold', (-1.1, gy - 0.37, base + 3.22), (0.4, 0.05, 0.1), roll=0.1)
    garland(b, G + ' | gong garlands', (-1.9, gy - 0.36, base + 3.75), (1.9, gy - 0.36, base + 3.75), sag=0.42, n=30, r=0.09, seed=51)
    # mallet leaning against the right post
    P_tube(b, G + ' | gong mallet', 'teak', [(2.85, gy - 1.0, base + 0.04), (2.35, gy - 0.7, base + 1.9)], [0.055, 0.05], n=7)
    P_cyl(b, G + ' | gong mallet', 'straw', (2.28, gy - 0.66, base + 1.85), 0.19, 0.19, 0.52, n=12, caps=True)
    P_torus(b, G + ' | gong mallet', 'cloth_red', (2.28, gy - 0.66, base + 2.1), 0.195, 0.03, n=14, m=6)
    # ---- rank board (left of the platform) --------------------------
    Bb = G + ' | rank board'
    bx, by = -5.9, 1.9
    for sx in (-1, 1):
        P_box(b, Bb, 'teak_d', (bx + sx * 1.05, by, Z0 + 1.7), (0.16, 0.18, 3.4))
        P_lathe(b, Bb, 'gold', bx + sx * 1.05, by, [(0.12, 0.0), (0.16, 0.07), (0.06, 0.18), (0.0, 0.3)], z0=Z0 + 3.38, n=8)
    P_box(b, Bb, 'teak', (bx, by, Z0 + 2.55), (2.45, 0.14, 1.85))
    P_box(b, Bb, 'indigo_d', (bx, by - 0.085, Z0 + 2.55), (2.15, 0.04, 1.55))
    P_box(b, Bb, 'saffron', (bx, by - 0.09, Z0 + 3.22), (2.15, 0.04, 0.2))
    P_box(b, Bb, 'marigold', (bx, by - 0.09, Z0 + 3.08), (2.15, 0.04, 0.06))
    # paper rows with dashes / rank marks (abstract, no legible script)
    for r_i in range(5):
        zz = Z0 + 2.82 - r_i * 0.27
        P_box(b, Bb, 'paper', (bx, by - 0.1, zz), (1.9, 0.03, 0.17))
        P_box(b, Bb, 'teak_d', (bx - 0.55, by - 0.12, zz), (0.5, 0.02, 0.045))
        if r_i == 1:
            P_box(b, Bb, 'kumkum', (bx + 0.42, by - 0.12, zz), (0.34, 0.02, 0.05))   # dash entry
        else:
            for d in range(r_i % 3 + 1):
                P_box(b, Bb, 'gold', (bx + 0.3 + d * 0.12, by - 0.12, zz), (0.07, 0.02, 0.08))
    # ---- brass deepams, pots, rangoli -------------------------------
    lights = []
    for (lx, ly, h) in [(-2.9, 1.9, 1.9), (2.9, 1.9, 1.9), (-7.0, -6.6, 1.8), (7.0, -6.6, 1.8)]:
        p = lamp_stand(b, G + ' | brass deepams', lx, ly, Z0, h, 'brass', 1.1)
        if p:
            lights.append(p)
    for (px, py, s, m) in [(-8.3, 1.0, 0.95, 'brass'), (-8.75, 1.7, 0.8, 'copper'), (-8.2, 2.3, 0.85, 'brass_l',), (8.3, 1.2, 0.9, 'brass')]:
        water_pot(b, G + ' | water pots', px, py, Z0, s, m)
    water_pot(b, G + ' | water pots', -0.0, -6.6, Z0 + 0.0, 0.85, 'brass', lid=True)
    rangoli(b, G + ' | floor kolam', 0, -3.6, Z0 + 0.04, 2.35, petals=16, seed=7)
    # side door light? keep interior lamps as points
    return {
        'world': ('#b9d2dc', '#f2d3a2', '#a3a9c2', 0.46, 1.0, 0.46),
        # morning sun slants in from front-right through the open front
        'sun': ('Morning key', 128, 28, 4.6, (1.0, 0.82, 0.58), 3.5),
        'areas': [('Skylight fill', (0, -8, 6), (0, 2, 2.5), 620, (0.80, 0.88, 1.0), 10),
                  ('Warm inner bounce', (-3, 4, 3), (0, 4, 2.5), 230, (1.0, 0.75, 0.5), 5)],
        'point_energy': 55,
        'points': lights + lamp_pts,
        'hero': ((1.1, -11.4, 2.1), (0.0, 4.2, 3.0), 24.0, 0.01),
        'alt': ((-2.6, -10.6, 2.2), (2.2, 4.6, 2.9), 27.0, 0.0),
        'ink': ('#1d1210', 1.55),
    }

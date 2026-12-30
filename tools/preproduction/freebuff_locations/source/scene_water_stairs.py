"""Tejaswi Peetham | Water stairs (ghat tank) and terrace well - morning (E037_S2; well reuse hint E047_S1)."""
from arkies_cel import *


def mini_shrine(b, g, x, y, z0, s=1.0):
    """Small white-marble wayside shrine with stepped vimana and gold kalash."""
    P_box(b, g, 'granite_d', (x, y, z0 + 0.12 * s), (1.5 * s, 1.5 * s, 0.24 * s))
    P_box(b, g, 'marble', (x, y, z0 + 0.32 * s), (1.25 * s, 1.25 * s, 0.2 * s))
    P_box(b, g, 'marble_warm', (x, y, z0 + 0.86 * s), (0.78 * s, 0.78 * s, 0.9 * s))
    P_box(b, g, 'teak_d', (x, y - 0.4 * s, z0 + 0.82 * s), (0.34 * s, 0.05 * s, 0.6 * s))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P_box(b, g, 'marble_warm', (x + sx * 0.48 * s, y + sy * 0.48 * s, z0 + 0.95 * s), (0.16 * s, 0.16 * s, 0.86 * s))
    for k, (w, zz) in enumerate([(1.25, 1.42), (0.95, 1.68), (0.66, 1.9), (0.4, 2.1)]):
        P_box(b, g, 'marble' if k % 2 == 0 else 'cream', (x, y, z0 + zz * s), (w * s, w * s, 0.24 * s))
        P_box(b, g, 'gold', (x, y, z0 + (zz + 0.12) * s), ((w + 0.04) * s, (w + 0.04) * s, 0.035 * s))
    P_lathe(b, g, 'gold', x, y, [(0.12 * s, 0.0), (0.09 * s, 0.07 * s), (0.14 * s, 0.16 * s), (0.05 * s, 0.28 * s), (0.0, 0.4 * s)],
            z0=z0 + 2.22 * s, n=10)


def lotus_pad(b, g, x, y, z, r, seed=1, flower=False):
    rng = random.Random(seed)
    n = 9
    P_ring(b, g, 'leaf_d' if seed % 2 else 'leaf', x, y, z, r * 0.15, r, n=12)
    P_ellipsoid(b, g, 'leaf_lit' if seed % 3 == 0 else 'leaf', (x, y, z + 0.015), (r * 0.92, r * 0.92, 0.02), n=12, rings=3, smooth=False)
    if flower:
        for k in range(1):
            for j in range(10):
                a = TAU * j / 10
                P_ellipsoid(b, g, 'lotus_pink' if j % 2 else 'lotus_pale',
                            (x + r * 0.33 * math.cos(a), y + r * 0.33 * math.sin(a), z + 0.10),
                            (0.16, 0.075, 0.045), n=6, rings=4, yaw=a)
            P_ellipsoid(b, g, 'marigold', (x, y, z + 0.14), (0.07, 0.07, 0.06), n=7, rings=4)


def build(b):
    G = 'Water stairs'
    WZ = -2.08      # water surface level
    # ---- terrain, hills, skyline trees -------------------------------
    P_box(b, G + ' | terrain', 'earth_d', (0, 20, -3.2), (420, 420, 0.8))
    hills(b, 'Distant hills', [
        (-85, 150, 70, 42, 26, 'hill_far'), (15, 175, 92, 48, 34, 'hill_far'), (105, 150, 68, 42, 24, 'hill_far'),
        (-40, 105, 44, 26, 15, 'hill_near'), (58, 110, 50, 28, 17, 'hill_near')])
    # ---- upper terrace (z = 0) --------------------------------------
    P_box(b, G + ' | terrace base', 'sandstone_d', (0, -5.0, -0.85), (36, 11.0, 1.7))
    P_box(b, G + ' | terrace paving base', 'granite_d', (0, -4.9, -0.12), (34, 10.2, 0.2))
    for iy in range(5):
        for ix in range(16):
            x = -15.0 + ix * 2.0
            y = -8.8 + iy * 1.9
            m = 'marble' if (ix + iy) % 2 == 0 else 'marble_warm'
            P_box(b, G + ' | terrace tiles', m, (x, y, -0.04), (1.92, 1.82, 0.1))
    P_box(b, G + ' | terrace edge', 'granite', (0, -0.15, -0.04), (30.5, 0.5, 0.2))
    # ---- tank shell and water ---------------------------------------
    T = G + ' | tank'
    P_box(b, T + ' bed', 'water_d', (0, 7.0, WZ - 0.55), (24.6, 14.6, 0.5))
    P_box(b, T + ' water', 'water', (0, 6.6, WZ - 0.12), (24.0, 13.4, 0.2))
    # marble ghat steps descending toward +Y, centre flight
    for i in range(9):
        top = -(i + 1) * 0.232
        cy = 0.2 + i * 0.52 + 0.26
        w = 13.2 - i * 0.22
        P_box(b, T + ' steps', 'marble' if i % 2 == 0 else 'marble_warm', (0, cy, top - 0.15), (w, 0.54, 0.3))
        P_box(b, T + ' steps', 'granite_l', (0, cy - 0.25, top - 0.02), (w, 0.06, 0.05))
    # flanking narrower flights inside the tank
    for s in (-1, 1):
        for i in range(6):
            top = -(i + 1) * 0.232
            cy = 1.4 + i * 0.52 + 0.26
            P_box(b, T + ' side steps', 'marble_warm' if i % 2 else 'marble', (s * 8.5, cy, top - 0.15), (3.2, 0.54, 0.3))
    # quay walls left/right and far embankment wall
    for s in (-1, 1):
        P_box(b, T + ' quay walls', 'granite', (s * 12.75, 6.6, -0.85), (0.7, 14.8, 3.1))
        P_box(b, T + ' quay walls', 'granite_d', (s * 12.75, 6.6, -2.32), (0.9, 14.9, 0.5))
        P_box(b, T + ' quay coping', 'marble_warm', (s * 12.75, 6.6, 0.78), (1.05, 14.9, 0.24))
        for k in range(6):
            P_box(b, T + ' quay pilasters', 'marble', (s * 12.45, 1.0 + k * 2.35, 0.1), (0.34, 0.6, 1.3))
        # side shrines on the quay coping
        mini_shrine(b, T + ' wayside shrine', s * 12.75, 9.0, 0.9, 1.0)
        flag(b, T + ' shrine flags', s * 12.75, 7.4, 0.9, 3.4, length=1.3, height=0.5, yaw=-s * 0.5, phase=0.4 + s)
    # far embankment with central stairs and pillared pavilion
    P_box(b, T + ' far wall', 'sandstone', (0, 14.1, -0.5), (26.2, 1.0, 3.6))
    P_box(b, T + ' far wall', 'sandstone_d', (0, 14.06, -1.9), (26.4, 1.1, 0.9))
    P_box(b, T + ' far wall cap', 'marble_warm', (0, 14.1, 1.42), (26.4, 1.3, 0.3))
    for k in range(9):
        P_box(b, T + ' far wall niches', 'sandstone_d', (-11.4 + k * 2.85, 13.58, 0.35), (1.5, 0.08, 1.5))
        P_box(b, T + ' far wall niches', 'saffron', (-11.4 + k * 2.85, 13.54, 1.0), (1.62, 0.06, 0.12))
    for i in range(7):
        top = -2.0 + i * 0.46
        P_box(b, T + ' far stairs', 'marble' if i % 2 else 'marble_warm', (0, 14.15 - i * 0.0 + 0.55, top - 0.2), (3.6 - i * 0.0, 0.8, 0.4))
    # pavilion on the far bank
    Pv = G + ' | far pavilion'
    P_box(b, Pv, 'granite_d', (0, 16.0, 0.95), (8.2, 3.6, 0.9))
    P_box(b, Pv, 'marble', (0, 16.0, 1.5), (8.0, 3.4, 0.2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            pillar(b, Pv + ' pillars', sx * 3.0, 16.0 + sy * 0.95, 3.75, mat='marble', band='gold', r=0.24, z0=1.6)
    P_box(b, Pv, 'teak_d', (0, 15.05, 5.45), (7.4, 0.44, 0.38))
    P_box(b, Pv, 'teak_d', (0, 16.95, 5.45), (7.4, 0.44, 0.38))
    P_box(b, Pv, 'gold', (0, 15.0, 5.36), (7.0, 0.07, 0.1))
    roof_tiles(b, Pv + ' roof', -4.4, 4.4, 16.0, 8.35, 14.55, 17.45, 5.75, step=0.62)
    P_lathe(b, Pv, 'gold', 0, 16.0, [(0.3, 0.0), (0.22, 0.08), (0.34, 0.22), (0.36, 0.34), (0.18, 0.48), (0.1, 0.6), (0.17, 0.72), (0.0, 0.9)], z0=8.38, n=14)
    for s in (-1, 1):
        flag(b, Pv + ' flags', s * 4.25, 16.0, 8.3, 2.6, length=1.5, height=0.55, yaw=-s * 0.55, phase=0.5 + s * 1.1)
        garland(b, Pv + ' garlands', (s * 0.2, 14.9, 5.25), (s * 2.6, 14.9, 5.25), sag=0.5, n=16, r=0.075, seed=60 + s)
    garland(b, Pv + ' garlands', (-2.6, 14.9, 5.25), (-0.2, 14.9, 5.25), sag=0.5, n=16, r=0.075, seed=64)
    lamp_stand(b, Pv + ' deepam', -1.4, 14.35, 1.6, 1.6, 'brass', 0.95)
    lamp_stand(b, Pv + ' deepam', 1.4, 14.35, 1.6, 1.6, 'brass', 0.95)
    # water ripples, lily pads and lotus blooms
    Wt = G + ' | water detail'
    for i, (px, py, R) in enumerate([(-4.6, 5.0, 0.55), (-5.2, 6.6, 1.1), (3.6, 7.4, 0.8), (-1.2, 9.6, 1.3), (5.8, 9.2, 0.9), (-8.8, 8.4, 0.7), (9.2, 4.2, 0.6)]):
        P_ring(b, Wt, 'water_hi', px, py, WZ + 0.015, R, R + 0.09, n=26)
    for i, (px, py, r, fl) in enumerate([(-4.8, 5.6, 0.62, True), (4.1, 7.8, 0.55, True), (-1.6, 10.2, 0.5, False), (6.4, 9.8, 0.66, False),
                                         (-8.6, 8.8, 0.52, True), (8.8, 4.8, 0.5, False), (2.2, 4.4, 0.44, True), (-6.8, 10.6, 0.55, False)]):
        lotus_pad(b, Wt, px, py, WZ + 0.03, r, seed=i + 1, flower=fl)
    # long reflection streaks under the far pavilion
    for k in range(6):
        P_box(b, Wt, 'water_hi' if k % 2 else 'water_d', (-2.6 + k * 1.05, 12.6 - (k % 3) * 0.5, WZ + 0.02), (0.72, 0.07, 0.012))
        P_box(b, Wt, 'water_hi', (-1.8 + k * 0.84, 6.6 + (k % 2) * 0.5, WZ + 0.02), (0.5, 0.05, 0.012))
    # ---- upper terrace fixtures -------------------------------------
    # pulley well (reuse hint for Academy well - dawn, E047_S1)
    W = G + ' | terrace well'
    wx, wy = -8.7, -2.5
    P_box(b, W, 'granite', (wx, wy, 0.24), (3.0, 3.0, 0.48))
    P_box(b, W, 'granite_l', (wx, wy, 0.5), (2.5, 2.5, 0.08))
    P_lathe(b, W, 'granite', wx, wy, [(1.02, 0.0), (1.0, 0.25), (0.96, 0.62), (1.04, 0.70), (1.04, 0.80), (0.92, 0.84)], z0=0.5, n=20, cap_bottom=False, cap_top=False)
    P_lathe(b, W, 'marble_warm', wx, wy, [(1.04, 0.0), (1.05, 0.06), (0.72, 0.07)], z0=1.33, n=20, cap_bottom=False, cap_top=False)
    P_lathe(b, W, 'black', wx, wy, [(0.74, 0.0), (0.001, 0.01)], z0=0.72, n=20)
    for s in (-1, 1):
        P_box(b, W, 'teak_d', (wx + s * 1.15, wy, 2.35), (0.24, 0.24, 4.3))
        P_box(b, W, 'granite_d', (wx + s * 1.15, wy, 0.62), (0.5, 0.5, 0.26))
    P_box(b, W, 'teak', (wx, wy, 4.42), (2.9, 0.3, 0.28))
    P_cyl(b, W, 'teak_hi', (wx - 0.35, wy, 3.72), 0.20, 0.20, 0.7, n=12, axis='x')
    P_tube(b, W, 'sand_d', [(wx, wy, 3.72), (wx, wy - 0.02, 2.55)], 0.035, n=5)
    water_pot(b, W + ' pulley pot', wx, wy, 2.22, 0.85, 'brass')
    garland(b, W + ' toran', (wx - 1.15, wy - 0.15, 4.2), (wx + 1.15, wy - 0.15, 4.2), sag=0.4, n=18, r=0.07, seed=5)
    # water pots: on steps, on the terrace, carried-ready near the flight
    for i, (dx, dy, z, s, m) in enumerate([(-5.9, -0.6, 0.0, 1.0, 'brass'), (-6.5, -1.25, 0.0, 0.9, 'terracotta'), (-3.1, -1.0, 0.0, 0.9, 'brass_l'),
                                           (5.2, -1.1, 0.0, 1.0, 'copper'), (5.85, -0.55, 0.0, 0.85, 'terracotta'), (6.45, -1.2, 0.0, 0.9, 'brass'),
                                           (-7.5, -5.4, 0.0, 0.95, 'brass'), (-6.85, -6.0, 0.0, 0.8, 'copper'), (-8.1, -6.0, 0.0, 0.85, 'brass')]):
        water_pot(b, G + ' | terrace water pots', dx, dy, z, s, m)
    water_pot(b, G + ' | step pots', 4.35, 1.5, -0.46, 0.85, 'brass')
    water_pot(b, G + ' | step pots', -4.5, 2.55, -0.70, 0.8, 'terracotta')
    water_pot(b, G + ' | step pots', 0.4, 1.1, -0.25, 0.9, 'copper')
    rangoli(b, G + ' | terrace kolam', 0.3, -3.1, 0.0, 1.9, petals=16, seed=9)
    # brass deepams on the terrace
    lights = []
    for (lx, ly, h) in [(-2.6, -0.9, 1.8), (2.6, -0.9, 1.8), (9.4, -6.8, 1.7)]:
        p = lamp_stand(b, G + ' | deepams', lx, ly, 0.0, h, 'brass', 1.0)
        if p:
            lights.append(p)
    # ---- right-side academy verandah building -----------------------
    B = G + ' | academy wing'
    P_box(b, B, 'granite_d', (15.2, -3.3, 0.25), (3.2, 10.4, 0.5))
    P_box(b, B, 'marble', (15.5, -3.3, 2.7), (2.6, 10.2, 4.6))
    P_box(b, B, 'marble_warm', (15.0, -3.3, 5.1), (3.4, 10.4, 0.3))
    for k in range(4):
        py = -7.9 + k * 3.0
        pillar(b, B + ' verandah', 13.9, py, 4.35, mat='marble', band='gold', r=0.24)
        P_box(b, B, 'marble_warm', (14.0, py + 1.5, 2.7), (0.22, 0.5, 4.4))
        P_box(b, B, 'cloth_green' if k % 2 else 'saffron', (13.85, py + 1.5, 2.6), (0.05, 0.4, 1.9))
    P_box(b, B, 'teak_d', (13.9, -3.3, 4.52), (0.42, 10.6, 0.36))
    P_box(b, B, 'gold', (13.68, -3.3, 4.42), (0.07, 10.4, 0.1))
    P_quad(b, B + ' roof', 'terracotta', (13.45, -8.6, 5.25), (13.45, 2.0, 5.25), (14.25, 2.0, 5.65), (14.25, -8.6, 5.65))
    y = -8.3
    while y < 2.0:
        P_tube(b, B + ' roof', 'terracotta_d', [(13.45, y, 5.3), (14.25, y, 5.7)], 0.06, n=5, caps=False)
        y += 0.55
    door_teak(b, B + ' doors', 14.18, -3.2, 0.5, 1.7, 2.9, facing=-1.0)
    door_teak(b, B + ' doors', 14.18, -6.4, 0.5, 1.7, 2.9, facing=-1.0)
    flag(b, B + ' flag', 13.9, -0.4, 5.1, 3.0, length=1.5, height=0.56, yaw=0.35, phase=0.8)
    # ---- left compound wall, tree, background trees ------------------
    L = G + ' | left wall'
    P_box(b, L, 'granite_d', (-14.9, -4.6, 0.35), (0.7, 10.6, 0.7))
    P_box(b, L, 'marble', (-14.9, -4.6, 2.45), (0.56, 10.6, 3.5))
    P_box(b, L, 'marble_warm', (-14.9, -4.6, 4.3), (0.86, 10.7, 0.28))
    for k in range(4):
        py = -8.5 + k * 2.8
        P_box(b, L, 'marble_warm', (-14.55, py, 2.4), (0.22, 0.52, 3.4))
        P_box(b, L, 'saffron', (-14.42, py + 0.5, 2.35), (0.05, 0.4, 1.8))
        P_box(b, L, 'marigold', (-14.41, py + 0.5, 1.45), (0.05, 0.4, 0.14))
    tree_round(b, G + ' | trees', -13.0, -9.2, -0.2, 10.2, 3.9, seed=21)
    tree_round(b, G + ' | far trees', -9.4, 18.0, 0.0, 10.6, 4.4, seed=23)
    tree_round(b, G + ' | far trees', 9.8, 18.6, 0.0, 9.8, 3.9, seed=25)
    palm(b, G + ' | palms', -2.4, 18.4, 0.0, 9.2, lean=1.3, yaw=0.4, seed=3)
    palm(b, G + ' | palms', 4.6, 19.0, 0.0, 10.2, lean=-1.2, yaw=0.2, seed=5)
    for i, (fx, fy, fr) in enumerate([(-12.2, -7.6, 0.7), (-11.9, -1.2, 0.6), (10.6, -7.9, 0.75)]):
        flower_bush(b, G + ' | flower bushes', fx, fy, 0.0, fr, seed=31 + i)

    return {
        'world': ('#86bce6', '#ffe2b4', '#b9cde6', 0.52, 1.0, 0.47),
        'sun': ('Morning key', 224, 30, 4.5, (1.0, 0.80, 0.56), 3.5),
        'areas': [('Cool sky fill', (9, -7, 8), (0, 6, 0), 560, (0.74, 0.86, 1.0), 9),
                  ('Water bounce', (0, 6, 1.5), (0, 6, 3.5), 150, (0.68, 0.9, 0.95), 6)],
        'point_energy': 30,
        'points': lights,
        'hero': ((6.2, 15.0, 4.1), (-2.2, -1.4, -0.4), 25.0, 0.015),
        'alt': ((-10.9, 8.2, 1.7), (0.6, 1.4, 0.35), 26.0, 0.0),
        'ink': ('#1d1512', 1.45),
    }

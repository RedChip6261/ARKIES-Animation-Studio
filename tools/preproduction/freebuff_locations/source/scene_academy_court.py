"""Tejaswi Peetham | Academy courtyard - dawn (E038_S1; night reuse E046_S1)."""
from arkies_cel import *


def build(b):
    G = 'Academy courtyard'
    # ---- hilltop base and distant hills -------------------------------
    P_box(b, G + ' | terrain', 'earth_d', (0, 20, -0.95), (420, 420, 0.8))
    hills(b, 'Distant hills', [
        (-95, 150, 70, 40, 24, 'hill_far'), (10, 170, 85, 45, 30, 'hill_far'),
        (110, 140, 65, 40, 22, 'hill_far'), (-45, 100, 46, 26, 15, 'hill_near'),
        (62, 105, 52, 28, 17, 'hill_near'), (-140, 120, 55, 34, 19, 'hill_near')])
    P_box(b, G + ' | terrace', 'sandstone_d', (0, 2, -0.34), (36, 34, 0.6))
    P_box(b, G + ' | paving base', 'granite_d', (0, 0, -0.13), (29.6, 20.6, 0.2))
    # ---- marble courtyard paving --------------------------------------
    ny, nx = 9, 11
    for iy in range(ny):
        for ix in range(nx):
            x = -12.0 + ix * 2.4
            y = -8.8 + iy * 2.2
            m = 'marble' if (ix + iy) % 2 == 0 else 'marble_warm'
            P_box(b, G + ' | paving', m, (x, y, -0.03), (2.3, 2.1, 0.1))
    P_box(b, G + ' | paving border', 'granite', (0, -9.45, -0.02), (25.6, 0.42, 0.12))
    P_box(b, G + ' | paving border', 'granite', (0, 9.0, -0.02), (25.6, 0.42, 0.12))
    # ---- front wall, gateway and torana --------------------------------
    for s in (-1, 1):
        x_a, x_b = (4.9, 14.6) if s > 0 else (-14.6, -4.9)
        cx = (x_a + x_b) / 2
        w = x_b - x_a
        P_box(b, G + ' | front wall', 'granite_d', (cx, -9.7, 0.28), (w, 0.62, 0.56))
        P_box(b, G + ' | front wall', 'marble', (cx, -9.7, 1.0), (w, 0.48, 0.9))
        P_box(b, G + ' | front wall', 'marble_warm', (cx, -9.7, 1.5), (w + 0.06, 0.66, 0.16))
        for k in range(int(w // 2.4) + 1):
            px = x_a + 0.3 + k * (w - 0.6) / max(1, int(w // 2.4))
            P_box(b, G + ' | front wall', 'marble_warm', (px, -9.42, 0.95), (0.42, 0.2, 1.1))
            P_box(b, G + ' | front wall', 'saffron', (px, -9.3, 0.98), (0.26, 0.04, 0.72))
            P_box(b, G + ' | front wall', 'marigold', (px, -9.29, 0.63), (0.26, 0.04, 0.09))
    torana(b, G + ' | gateway', 0, -9.7, 0, 9.8, 5.0, mat='marble', band='gold', post_r=0.34)
    flag(b, G + ' | gateway flags', -4.9, -9.35, 6.2, 2.4, length=1.5, height=0.55, yaw=0.35, phase=0.2)
    flag(b, G + ' | gateway flags', 4.9, -9.35, 6.2, 2.4, length=1.5, height=0.55, yaw=PI - 0.35, phase=1.4)
    for k in range(3):
        P_box(b, G + ' | gateway steps', 'granite', (0, -10.4 - k * 0.45, 0.14 - k * 0.12), (10.6 + k * 0.5, 0.5, 0.24 - k * 0.12))
    # ---- side cloisters and compound walls -----------------------------
    for s in (-1, 1):
        xw = s * 14.7
        P_box(b, G + ' | compound wall', 'granite_d', (xw, -0.2, 0.4), (0.7, 19.4, 0.8))
        P_box(b, G + ' | compound wall', 'marble', (xw, -0.2, 2.6), (0.56, 19.2, 3.6))
        P_box(b, G + ' | compound wall', 'marble_warm', (xw, -0.2, 4.5), (0.86, 19.4, 0.28))
        for k in range(6):
            py = -8.4 + k * 3.3
            P_box(b, G + ' | compound wall', 'marble_warm', (s * 14.35, py, 2.6), (0.22, 0.55, 3.5))
            P_box(b, G + ' | compound wall', 'saffron', (s * 14.22, py + 0.55, 2.5), (0.05, 0.42, 1.9))
            P_box(b, G + ' | compound wall', 'marigold', (s * 14.21, py + 0.55, 1.55), (0.05, 0.42, 0.14))
        # lean-to cloister: pillars + beam + tiled slope to outer wall
        xs = s * 11.0
        for k in range(6):
            py = -6.6 + k * 2.75
            pillar(b, G + ' | cloister pillars', xs, py, 4.15, mat='marble', band='gold', r=0.23)
        P_box(b, G + ' | cloister beam', 'teak_d', (xs, -0.2, 4.32), (0.42, 15.4, 0.36))
        P_box(b, G + ' | cloister beam', 'saffron', (xs + s * 0.2, -0.2, 4.56), (0.08, 15.2, 0.16))
        xo = s * 14.35
        zi, zo = 5.05, 4.55
        P_quad(b, G + ' | cloister roof', 'terracotta',
               (xs - s * 0.45, -7.9, zi), (xs - s * 0.45, 7.5, zi), (xo, 7.5, zo), (xo, -7.9, zo))
        y = -7.7
        while y < 7.5:
            P_tube(b, G + ' | cloister roof', 'terracotta_d', [(xs - s * 0.45, y, zi + 0.06), (xo, y, zo + 0.06)], 0.06, n=5, caps=False)
            y += 0.55
    # ---- main hall (east-facing facade toward camera) ------------------
    H = G + ' | hall'
    P_box(b, H, 'granite_d', (0, 12.4, 0.25), (22.4, 6.2, 0.5))
    P_box(b, H, 'marble_warm', (0, 12.4, 0.7), (21.8, 5.6, 0.4))
    P_box(b, H, 'marble', (0, 12.4, 1.0), (21.0, 5.0, 0.22))
    floor_z = 1.11
    # front verandah steps
    for k in range(3):
        P_box(b, H, 'granite', (0, 9.2 - k * 0.42, 0.14 - 0.0 + k * 0.26), (12.6 - k * 0.3, 0.5, 0.26))
    # front row pillars
    for k in range(6):
        px = -9.2 + k * 3.68
        pillar(b, H + ' pillars', px, 9.75, 5.45, mat='marble', band='gold', r=0.28, z0=floor_z)
    # hall side and back walls
    for s in (-1, 1):
        P_box(b, H, 'marble', (s * 10.4, 12.4, floor_z + 2.65), (0.6, 5.4, 5.3))
        for k in range(3):
            P_box(b, H, 'marble_warm', (s * 10.05, 10.5 + k * 1.7, floor_z + 2.6), (0.18, 0.5, 5.0))
            P_box(b, H, 'marble_shade', (s * 10.05, 11.35 + k * 1.7, floor_z + 2.6), (0.1, 0.9, 3.2))
    P_box(b, H, 'marble', (0, 15.1, floor_z + 2.65), (21.4, 0.7, 5.3))
    P_box(b, H, 'marble_warm', (0, 14.7, floor_z + 5.32), (21.8, 0.9, 0.26))
    P_box(b, H, 'gold', (0, 14.68, floor_z + 5.14), (21.2, 0.12, 0.07))
    # sanctum doors
    door_teak(b, H + ' sanctum doors', 0, 14.7, floor_z, 2.5, 3.7, frame='teak_hi')
    for s in (-1, 1):
        door_teak(b, H + ' side doors', s * 6.4, 14.7, floor_z, 1.7, 3.0, frame='teak_hi')
        P_box(b, H, 'saffron', (s * 3.0, 14.62, floor_z + 4.2), (0.34, 0.08, 1.5))
        P_box(b, H, 'marigold', (s * 3.0, 14.6, floor_z + 3.52), (0.34, 0.08, 0.16))
    # lintel beam, brackets and torans on the verandah
    P_box(b, H + ' beam', 'teak_d', (0, 9.75, floor_z + 5.72), (21.8, 1.0, 0.5))
    P_box(b, H + ' beam', 'gold', (0, 9.2, floor_z + 5.66), (20.8, 0.1, 0.14))
    for k in range(6):
        px = -9.2 + k * 3.68
        P_box(b, H + ' beam', 'teak', (px, 9.2, floor_z + 5.45), (0.5, 1.3, 0.22))
        P_box(b, H + ' beam', 'teak_hi', (px, 8.7, floor_z + 5.25), (0.34, 0.5, 0.34))
    for k in range(3):
        gx = -6.6 + k * 6.6
        garland(b, H + ' torans', (gx - 1.7, 9.2, floor_z + 5.45), (gx + 1.7, 9.2, floor_z + 5.45), sag=0.55, n=24, r=0.085, seed=10 + k)
    P_box(b, H + ' ceiling', 'teak_d', (0, 12.4, floor_z + 5.42), (21.0, 5.6, 0.16))
    for k in range(4):
        P_box(b, H + ' ceiling rafters', 'teak', (0, 10.3 + k * 1.3, floor_z + 5.3), (21.0, 0.3, 0.26))
    # terracotta tiled roof
    roof_tiles(b, H + ' roof', -11.3, 11.3, 12.45, 9.55, 8.8, 16.1, 6.85, step=0.7)
    # central stepped vimana with gold kalash
    for k, (sz, zz) in enumerate([(5.6, 7.3), (4.9, 8.0), (4.2, 8.7), (3.5, 9.4), (2.8, 10.1), (2.1, 10.8), (1.3, 11.45)]):
        P_box(b, H + ' vimana', 'marble' if k % 2 == 0 else 'cream', (0, 12.45, zz), (sz, sz, 0.72))
        P_box(b, H + ' vimana', 'gold', (0, 12.45, zz + 0.34), (sz + 0.12, sz + 0.12, 0.075))
        for s in (-1, 1):
            P_box(b, H + ' vimana', 'marble_warm', (s * sz * 0.34, 12.45 - sz / 2 - 0.03, zz), (sz * 0.16, 0.1, 0.62))
    P_lathe(b, H + ' vimana kalash', 'gold', 0, 12.45, [(0.42, 0.0), (0.30, 0.12), (0.46, 0.28), (0.50, 0.44), (0.26, 0.62),
                                                        (0.14, 0.78), (0.22, 0.92), (0.08, 1.06), (0.0, 1.28)], z0=11.8, n=16)
    # roof flags
    flag(b, H + ' roof flags', -9.6, 12.45, 9.75, 2.8, length=1.7, height=0.6, yaw=0.45, phase=0.4)
    flag(b, H + ' roof flags', 9.6, 12.45, 9.75, 2.8, length=1.7, height=0.6, yaw=PI - 0.45, phase=1.6)
    # ---- courtyard fixtures --------------------------------------------
    # rangoli at entrance
    rangoli(b, G + ' | rangoli', 0.4, -6.6, 0.0, 2.1, petals=18, seed=4)
    # stepped well with pulley
    W = G + ' | well'
    wx, wy = -5.8, 1.2
    P_box(b, W, 'granite', (wx, wy, 0.24), (3.0, 3.0, 0.48))
    P_box(b, W, 'granite_l', (wx, wy, 0.50), (2.5, 2.5, 0.08))
    P_lathe(b, W, 'granite', wx, wy, [(1.02, 0.0), (1.0, 0.25), (0.96, 0.62), (1.04, 0.70), (1.04, 0.80), (0.92, 0.84)], z0=0.5, n=20, cap_bottom=False, cap_top=False)
    P_lathe(b, W, 'marble_warm', wx, wy, [(1.04, 0.0), (1.05, 0.06), (0.72, 0.07)], z0=1.33, n=20, cap_bottom=False, cap_top=False)
    P_lathe(b, W, 'black', wx, wy, [(0.74, 0.0), (0.001, 0.01)], z0=0.72, n=20)
    for s in (-1, 1):
        P_box(b, W, 'teak_d', (wx + s * 1.15, wy, 2.35), (0.24, 0.24, 4.3))
        P_box(b, W, 'granite_d', (wx + s * 1.15, wy, 0.62), (0.5, 0.5, 0.26))
    P_box(b, W, 'teak', (wx, wy, 4.42), (2.9, 0.3, 0.28))
    P_box(b, W, 'teak_hi', (wx, wy, 4.34), (0.4, 0.44, 0.34))
    P_cyl(b, W, 'teak_hi', (wx - 0.35, wy, 3.72), 0.20, 0.20, 0.7, n=12, axis='x')
    P_tube(b, W, 'sand_d', [(wx, wy, 3.72), (wx, wy - 0.02, 2.55)], 0.035, n=5)
    water_pot(b, W + ' pulley pot', wx, wy, 2.22, 0.85, 'brass')
    garland(b, W + ' toran', (wx - 1.15, wy - 0.15, 4.2), (wx + 1.15, wy - 0.15, 4.2), sag=0.4, n=18, r=0.07, seed=5)
    # brass pots cluster beside the well
    for i, (dx, dy, s, m) in enumerate([(-2.3, -1.9, 1.0, 'brass'), (-1.6, -2.25, 0.9, 'brass_l'), (-2.85, -1.3, 0.85, 'copper'),
                                        (-2.35, -2.6, 0.75, 'brass'), (-1.25, -1.75, 0.8, 'copper'), (0.1, -2.5, 0.95, 'brass')]):
        water_pot(b, G + ' | water pots', wx + dx, wy + dy, 0.0, s, m)
    # bench with clean pots and a kalash
    Bn = G + ' | offering bench'
    P_box(b, Bn, 'granite', (5.3, 3.5, 0.2), (2.8, 0.9, 0.4))
    P_box(b, Bn, 'marble_warm', (5.3, 3.5, 0.44), (2.9, 1.0, 0.1))
    water_pot(b, Bn + ' pots', 4.35, 3.5, 0.49, 0.85, 'brass')
    water_pot(b, Bn + ' pots', 5.25, 3.5, 0.49, 0.8, 'copper')
    water_pot(b, Bn + ' pots', 6.15, 3.5, 0.49, 0.9, 'brass_l', lid=True)
    P_box(b, Bn, 'saffron', (4.5, 3.05, 0.55), (0.7, 0.34, 0.12))
    P_box(b, Bn, 'marigold', (4.5, 3.05, 0.60), (0.16, 0.4, 0.125))
    # tall brass deepams
    lights = []
    for i, (lx, ly, h) in enumerate([(-3.4, 6.6, 1.9), (3.4, 6.6, 1.9), (-9.4, -4.8, 1.7), (9.4, -4.8, 1.7)]):
        lights.append(lamp_stand(b, G + ' | brass deepams', lx, ly, 0.0, h, 'brass', 1.05))
    # tulsi brindavan shrine
    T = G + ' | tulsi shrine'
    tx, ty = 7.5, -4.2
    P_box(b, T, 'granite_d', (tx, ty, 0.18), (2.1, 2.1, 0.36))
    P_box(b, T, 'marble', (tx, ty, 0.45), (1.8, 1.8, 0.18))
    P_box(b, T, 'marble', (tx, ty, 0.85), (1.15, 1.15, 0.62))
    for sx in (-1, 1):
        for sy in (-1, 1):
            pillar(b, T + ' pillars', tx + sx * 0.7, ty + sy * 0.7, 1.65, mat='marble', band='gold', r=0.085, z0=0.54, brackets=False)
    P_box(b, T, 'marble_warm', (tx, ty, 2.28), (1.95, 1.95, 0.14))
    P_lathe(b, T, 'terracotta', tx, ty, [(1.25, 0.0), (1.1, 0.2), (0.75, 0.5), (0.38, 0.86), (0.16, 1.12), (0.0, 1.3)], z0=2.35, n=4)
    P_lathe(b, T, 'gold', tx, ty, [(0.16, 0.0), (0.2, 0.08), (0.08, 0.2), (0.0, 0.38)], z0=3.6, n=10)
    P_lathe(b, T, 'brass', tx, ty, [(0.34, 0.14), (0.4, 0.2), (0.34, 0.3), (0.16, 0.36)], z0=1.1, n=12)
    P_lathe(b, T, 'bark', tx, ty, [(0.07, 0.0), (0.05, 0.5), (0.06, 0.9)], z0=1.42, n=8)
    for k in range(9):
        a = TAU * k / 9
        P_ellipsoid(b, T + ' tulsi leaves', 'leaf_lit' if k % 2 else 'leaf', (tx + 0.34 * math.cos(a), ty + 0.34 * math.sin(a), 2.15 + 0.18 * (k % 3)),
                    (0.28, 0.2, 0.17), n=7, rings=4, yaw=a)
    P_ellipsoid(b, T + ' tulsi leaves', 'leaf_lit', (tx, ty, 2.5), (0.32, 0.32, 0.22), n=8, rings=5)
    garland(b, T + ' garland', (tx - 0.76, ty - 0.78, 1.95), (tx + 0.76, ty - 0.78, 1.95), sag=0.34, n=16, r=0.065, seed=6)
    P_box(b, T, 'saffron', (tx, ty - 0.62, 1.25), (0.36, 0.05, 1.0))
    # trees over the walls and flower bushes
    tree_round(b, G + ' | neem trees', 14.6, 9.2, -0.4, 10.8, 3.9, seed=11)
    tree_round(b, G + ' | neem trees', -14.2, 8.8, -0.4, 9.6, 3.5, seed=13)
    for i, (fx, fy) in enumerate([(-10.0, -8.4), (10.2, -8.3), (-13.0, -5.0), (13.1, -5.2)]):
        flower_bush(b, G + ' | flower bushes', fx, fy, 0.0, 0.75, seed=20 + i)
    # courtyard flagstaffs
    flag(b, G + ' | dhwaja stambham', -8.9, 7.9, 0.0, 7.6, length=1.9, height=0.66, yaw=0.5, phase=0.9)
    flag(b, G + ' | dhwaja stambham', 8.9, 7.9, 0.0, 7.6, length=1.9, height=0.66, yaw=PI - 0.5, phase=2.1)
    # a few extra clay pots near the front wall
    for (px, py, s, m) in [(-10.6, -6.9, 0.9, 'terracotta'), (-11.2, -6.2, 0.75, 'terracotta'), (10.8, -7.4, 0.8, 'terracotta')]:
        water_pot(b, G + ' | clay pots', px, py, 0.0, s, m)

    return {
        'world': ('#7fa7d6', '#f3c39a', '#9fb0d6', 0.55, 1.0, 0.46),
        'sun': ('Dawn key', 232, 24, 4.4, (1.0, 0.74, 0.52), 4.0),
        'areas': [('Cool sky fill', (8, -6, 9), (0, 5, 2), 520, (0.72, 0.84, 1.0), 9),
                  ('Warm bounce', (-5, -4, 2.5), (0, 5, 2.5), 180, (1.0, 0.8, 0.62), 6)],
        'points': lights,
        'hero': ((2.6, -9.2, 2.1), (-0.4, 8.0, 3.55), 22.0, 0.02),
        'alt': ((-8.4, -8.7, 2.35), (2.8, 6.5, 3.0), 26.0, 0.0),
        'ink': ('#241612', 1.5),
    }

"""Tejaswi Peetham | Water stairs (ghat tank), terrace well and Academy wing - morning (E037_S2; well reuse hint E047_S1).

V2 revision: continuous terrain and forested hills, layered ridges and clouds, carved ghat
steps with cheek rails, pillared far-bank pavilion and chhatri, stone deepam pillars, marble
temple shikhara, banyan/palms/neem, grounded pots, denser lotus water. Canonical evidence and
palette unchanged; see location_registry.json.
"""
from arkies_cel import *
from location_v2 import *
import random
import math

G = 'Water stairs'
WZ = -2.08
ANIM = []


def _sway(group, pivot, amp=0.032, phase=0.0, axis='z'):
    ANIM.append({'kind': 'sway', 'group': group, 'pivot': pivot, 'amp': amp, 'phase': phase, 'axis': axis})


def _ripple(group, pivot, amp=0.18, phase=0.0, count=4, r0=0.7, gap=0.35):
    ANIM.append({'kind': 'ripple', 'group': group, 'pivot': pivot, 'amp': amp, 'phase': phase, 'count': count, 'r0': r0, 'gap': gap})


def _bob(group, pivot=(0.0, 6.8, -2.08), amp=0.01, phase=0.0):
    ANIM.append({'kind': 'bob', 'group': group, 'pivot': pivot, 'amp': amp, 'phase': phase})


def step_top(y):
    i = int((y - 0.2) // 0.52)
    i = max(0, min(10, i))
    return -(i + 1) * 0.232


def terrain_z(x, y):
    h = 0.0
    for (cx, cy, sx, sy, amp) in [(-78, 86, 52, 34, 15.0), (22, 108, 72, 40, 15.0), (112, 78, 50, 36, 13.0),
                                  (-150, 62, 42, 36, 11.0), (62, 46, 40, 24, 6.0), (-52, 44, 34, 22, 5.0),
                                  (14, 54, 26, 20, 3.6)]:
        h += amp * math.exp(-(((x - cx) / sx) ** 2 + ((y - cy) / sy) ** 2))
    land = -0.26 + 0.10 * fbm(x * 0.09, y * 0.09, 3.0) + h
    dx = max(-12.75 - x, 0.0, x - 12.75)
    dy = max(-0.15 - y, 0.0, y - 13.6)
    sd = math.hypot(dx, dy)
    t = smoothstep(0.0, 1.9, sd)
    return mix(-3.15, land, t)


def terrain_mat(x, y, z, slope):
    if z < -2.55:
        return 'water_d'
    n = fbm(x * 0.22, y * 0.22, 5.0)
    if z > 1.4:
        return 'leaf_d' if n > -0.25 else 'earth_red'
    if slope > 0.60:
        return 'earth_d'
    if n > 0.28:
        return 'leaf_d'
    if n > -0.10:
        return 'earth'
    return 'sand_d'


def far_tree(b, g, x, y, z, h, r, seed=1, coll='Ink'):
    rng = random.Random(seed)
    P_tube(b, g, 'bark', [(x, y, z), (x + rng.uniform(-0.25, 0.25), y, z + h * 0.55), (x, y, z + h * 0.85)],
           [0.20 * h / 6.0, 0.14 * h / 6.0, 0.08 * h / 6.0], n=6, coll=coll)
    mats = ('leaf_d', 'leaf', 'leaf_d', 'leaf_lit')
    for k in range(5):
        a = TAU * k / 5 + rng.uniform(-0.4, 0.4)
        d = r * rng.uniform(0.15, 0.62)
        P_ellipsoid(b, g, mats[k % 4], (x + math.cos(a) * d, y + math.sin(a) * d, z + h * rng.uniform(0.80, 1.0)),
                    (r * rng.uniform(0.48, 0.68), r * rng.uniform(0.44, 0.62), r * rng.uniform(0.26, 0.38)),
                    n=10, rings=6, yaw=rng.uniform(0, TAU), jitter=0.06, rng=rng, coll=coll)


def build(b):
    # ---- continuous terrain, distant ridges, clouds -------------------
    xs = make_axis(-240, 240, -42, 42, 1.05)
    ys = make_axis(-150, 240, -32, 60, 1.05)
    terrain_grid(b, G + ' | terrain', xs, ys, terrain_z, terrain_mat)
    ridge_band(b, 'Distant ridge', 'hill_far', -280, 280, 238, -2.0, 58.0, seed=3.2, n=110, thick=30)
    ridge_band(b, 'Distant ridge', 'hill_far', -250, 250, 196, -2.0, 40.0, seed=5.1, n=100, thick=24)
    ridge_band(b, 'Distant ridge', 'hill_near', -220, 220, 148, -2.0, 24.0, seed=7.4, n=96, thick=18)
    cloud_bank(b, 'Sky clouds', -78, 198, 50, 76, 15, 10, seed=1, n_clumps=9)
    cloud_bank(b, 'Sky clouds', 66, 214, 62, 90, 18, 12, seed=2, n_clumps=10)
    cloud_bank(b, 'Sky clouds', -8, 234, 76, 98, 20, 13, seed=3, n_clumps=11)
    cloud_bank(b, 'Sky clouds', 134, 172, 44, 58, 13, 8, seed=4, n_clumps=8)
    cloud_bank(b, 'Sky clouds', -148, 178, 50, 64, 14, 9, seed=5, n_clumps=8)
    cloud_bank(b, 'Sky clouds', 22, 178, 38, 42, 10, 6, seed=6, n_clumps=6)
    cloud_bank(b, 'Sky clouds', -64, -206, 48, 72, 14, 9, seed=11, n_clumps=9)
    cloud_bank(b, 'Sky clouds', 52, -222, 58, 84, 16, 10, seed=12, n_clumps=10)
    cloud_bank(b, 'Sky clouds', -4, -242, 68, 92, 18, 12, seed=13, n_clumps=11)
    cloud_bank(b, 'Sky clouds', 140, -180, 42, 56, 12, 8, seed=14, n_clumps=8)
    # forest on the hills and a tree line behind the far bank
    rng = random.Random(77)
    placed = 0
    tries = 0
    while placed < 38 and tries < 500:
        tries += 1
        fx = rng.uniform(-95, 95)
        fy = rng.uniform(30, 78)
        if abs(fx) < 16 and fy < 65:
            continue
        fz = terrain_z(fx, fy)
        if fz < 1.2 or fz > 9:
            continue
        far_tree(b, G + ' | hill forest', fx, fy, fz - 0.15, rng.uniform(6.0, 8.8), rng.uniform(2.4, 3.6), seed=200 + placed)
        placed += 1
    for k, (fx, fy, fh, fr) in enumerate([(-30, 30, 8.5, 3.6), (-40, 22, 9.0, 3.8), (32, 26, 8.0, 3.4), (44, 34, 9.5, 4.0),
                                         (-58, 38, 9.0, 3.8), (12, 34, 7.5, 3.2), (-18, 38, 8.3, 3.5), (24, 46, 9.0, 3.8)]):
        far_tree(b, G + ' | hill forest', fx, fy, terrain_z(fx, fy) - 0.1, fh, fr, seed=310 + k)

    # ---- upper terrace (z = 0) --------------------------------------
    T0 = G + ' | terrace'
    P_box(b, T0 + ' base', 'sandstone_d', (0, -5.15, -0.90), (36.4, 11.5, 1.72))
    P_box(b, T0 + ' paving base', 'granite_d', (0, -4.95, -0.12), (34.2, 10.3, 0.2))
    for iy in range(5):
        for ix in range(16):
            x = -15.0 + ix * 2.0
            y = -8.8 + iy * 1.9
            m = ('marble', 'marble_warm', 'marble_shade')[(ix + iy * 2) % 3]
            P_box(b, T0 + ' tiles', m, (x, y, -0.04), (1.92, 1.82, 0.1))
    # border inlay strips and marigold square insets along the front edge
    P_box(b, T0 + ' inlay', 'granite', (0, -9.78, -0.012), (32.6, 0.12, 0.03))
    P_box(b, T0 + ' inlay', 'granite', (0, -0.12, -0.012), (32.6, 0.12, 0.03))
    P_box(b, T0 + ' inlay', 'granite', (-15.72, -4.95, -0.012), (0.10, 9.7, 0.03))
    P_box(b, T0 + ' inlay', 'granite', (15.72, -4.95, -0.012), (0.10, 9.7, 0.03))
    for k in range(13):
        xx = -14.4 + k * 2.4
        P_box(b, T0 + ' inlay', 'saffron' if k % 2 else 'marigold', (xx, -0.32, -0.014), (0.42, 0.42, 0.028), yaw=PI / 4)
    P_box(b, T0 + ' edge', 'granite', (0, -0.08, -0.05), (30.8, 0.34, 0.22))
    P_box(b, T0 + ' edge', 'marble_warm', (0, 0.04, 0.01), (30.8, 0.22, 0.12))
    # carved retaining face on the tank side, left and right of the main flight
    carved_wall(b, T0 + ' retaining', -16.8, -6.90, 0.16, -2.35, 0.04, thick=0.5, mat='granite', accent=('granite_l', 'granite', 'granite_d'),
                base_mat='granite_d', coping='marble_warm', blocks=True, facing=1, seed=2)
    carved_wall(b, T0 + ' retaining', 6.90, 16.8, 0.16, -2.35, 0.04, thick=0.5, mat='granite', accent=('granite_l', 'granite', 'granite_d'),
                base_mat='granite_d', coping='marble_warm', blocks=True, facing=1, seed=5)

    # ---- main ghat flight (11 risers, lower two submerged) -----------
    St = G + ' | ghat steps'
    for i in range(11):
        top = -(i + 1) * 0.232
        cy = 0.2 + i * 0.52 + 0.26
        w = 13.2 - i * 0.12
        wet = i >= 9
        m = 'marble_shade' if wet else ('marble' if i % 2 == 0 else 'marble_warm')
        P_box(b, St, m, (0, cy, top - 0.15), (w, 0.54, 0.30))
        if not wet:
            P_box(b, St + ' nosing', 'granite_l', (0, cy - 0.25, top - 0.02), (w, 0.065, 0.05))
        # clear central route inlay (V3)
        P_box(b, St + ' route', 'gold', (0, cy, top - 0.005), (0.35, 0.46, 0.03))
        # block joints across the tread
        for sx in (-4.2, 0.0, 4.2):
            P_box(b, St + ' joints', 'marble_shade' if not wet else 'granite_d', (sx, cy + 0.06, top - 0.005), (0.035, 0.44, 0.012))
        if 1 <= i <= 8:
            # damp dark band at the side
            for s in (-1, 1):
                P_box(b, St + ' wear', 'marble_shade', (s * (w / 2 - 0.55), cy + 0.02, top + 0.004), (0.55, 0.44, 0.01))
    # cheek walls and carved rails flanking the flight
    for s in (-1, 1):
        step_flight_rail(b, G + ' | ghat rails', s * 6.72, 0.15, 4.5, 0.02, -1.72, s, mat='marble', band='gold', post_every=1.08, h=0.78)
        P_box(b, St + ' cheeks', 'marble_warm', (s * 6.72, 2.2, -1.20), (0.44, 4.3, 2.2), pitch=0.0)
    # flanking narrower flights inside the tank
    for s in (-1, 1):
        for i in range(8):
            top = -(i + 1) * 0.232
            cy = 1.4 + i * 0.52 + 0.26
            m = 'marble_shade' if i >= 7 else ('marble_warm' if i % 2 else 'marble')
            P_box(b, St + ' side steps', m, (s * 8.65, cy, top - 0.15), (3.0, 0.54, 0.30))
            if i < 7:
                P_box(b, St + ' side nosing', 'granite_l', (s * 8.65, cy - 0.25, top - 0.02), (3.0, 0.065, 0.05))
        P_box(b, St + ' side cheek', 'marble_warm', (s * 10.32, 2.6, -1.25), (0.36, 3.4, 2.0))

    # ---- tank shell, quay walls and water ----------------------------
    Tk = G + ' | tank'
    P_box(b, Tk + ' bed', 'water_d', (0, 6.8, WZ - 0.62), (24.6, 13.9, 0.5))
    P_box(b, Tk + ' water', 'water', (0, 6.8, WZ - 0.11), (24.3, 13.6, 0.22))
    for s in (-1, 1):
        P_box(b, Tk + ' quay walls', 'granite', (s * 12.75, 6.8, -0.85), (0.7, 14.9, 3.1))
        P_box(b, Tk + ' quay walls', 'granite_d', (s * 12.75, 6.8, -2.32), (0.9, 15.0, 0.5))
        P_box(b, Tk + ' quay coping', 'marble_warm', (s * 12.75, 6.8, 0.78), (1.05, 15.0, 0.24))
        P_box(b, Tk + ' quay coping', 'gold', (s * 12.75, 6.8, 0.655), (1.09, 15.0, 0.045))
        for r in range(6):
            zz = -2.05 + r * 0.47
            for k in range(12):
                yy = 0.75 + k * 1.16 + (0.55 if r % 2 else 0.0)
                if yy > 13.2:
                    continue
                P_box(b, Tk + ' quay courses', ('granite_l', 'granite', 'granite_d')[(k + r * 2) % 3],
                      (s * 12.385, yy, zz), (0.05, 1.05, 0.40))
        for k in range(6):
            py = 1.2 + k * 2.35
            P_box(b, Tk + ' quay pilasters', 'marble_warm', (s * 12.28, py, 0.18), (0.36, 0.62, 1.28))
            P_box(b, Tk + ' quay pilasters', 'marble', (s * 12.26, py, 0.86), (0.50, 0.76, 0.16))
            P_box(b, Tk + ' quay pilasters', 'saffron', (s * 12.12, py, 0.50), (0.05, 0.40, 0.55))
        wayside_shrine(b, Tk + ' wayside shrine', s * 12.75, 10.2, 0.90, 1.0, s)
        flag(b, Tk + ' shrine flags', s * 12.75, 7.7, 0.90, 3.6, length=1.3, height=0.5, yaw=-s * 0.5, phase=0.4 + s)

    # ---- far embankment: carved wall, ghat, raised terrace, pavilion ---
    Fw = G + ' | far bank'
    P_box(b, Fw + ' terrace body', 'granite_d', (0, 16.9, 0.42), (25.6, 5.6, 2.30))
    P_box(b, Fw + ' terrace top', 'marble_warm', (0, 16.95, 1.60), (25.8, 5.7, 0.14))
    for s in (-1, 1):
        P_box(b, Fw + ' terrace side', 'sandstone_d', (s * 12.9, 16.95, 0.45), (0.5, 5.8, 2.3))
    carved_wall(b, Fw + ' wall', -12.75, 12.75, 14.1, -2.35, 1.36, thick=1.0, mat='sandstone',
                accent=('sandstone_d', 'sandstone', 'sandstone_l'), base_mat='sandstone_d', coping='marble_warm', blocks=True, facing=-1, seed=8)
    for k in range(9):
        xx = -11.4 + k * 2.85
        P_box(b, Fw + ' niches', 'sandstone_d', (xx, 13.56, 0.35), (1.5, 0.08, 1.5))
        P_box(b, Fw + ' niches', 'saffron', (xx, 13.51, 1.0), (1.62, 0.06, 0.12))
        P_box(b, Fw + ' niches', 'marble_warm', (xx, 13.58, -0.42), (1.64, 0.08, 0.08))
        P_box(b, Fw + ' niches', 'teak_d', (xx, 13.52, 0.35), (1.10, 0.05, 1.18))
        P_box(b, Fw + ' niches', 'brass_l', (xx, 13.48, 0.80), (0.10, 0.04, 0.16))
    for s in (-1, 1):
        baluster_rail(b, Fw + ' parapet', s * 4.9, 14.05, s * 12.4, 14.05, 1.57, height=0.82, spacing=0.62)
        wayside_shrine(b, Fw + ' corner shrine', s * 9.6, 17.9, 1.67, 0.92, s)
    # far-bank ghat flight rising from the water to the wall top
    for i in range(9):
        top = -2.0 + i * 0.40
        yy = 10.55 + i * 0.40
        w = 4.2 - i * 0.06
        P_box(b, Fw + ' ghat steps', 'marble' if i % 2 else 'marble_warm', (0, yy, top - 0.18), (w, 0.42, 0.36))
        P_box(b, Fw + ' ghat nosing', 'granite_l', (0, yy - 0.19, top - 0.02), (w, 0.06, 0.05))
    P_box(b, Fw + ' ghat landing', 'marble_warm', (0, 13.15, 1.10), (4.4, 0.72, 0.32))
    P_box(b, Fw + ' ghat landing', 'marble', (0, 13.62, 1.28), (4.4, 0.30, 0.26))
    for s in (-1, 1):
        step_flight_rail(b, Fw + ' ghat rails', s * 2.28, 10.45, 13.1, -2.05, 1.02, s, mat='marble', band='gold', post_every=0.92, h=0.62)
    # pavilion and chhatri on the raised far terrace
    pillared_hall(b, Fw + ' pavilion', 0.4, 16.95, 1.67, 6.8, 3.2, h=2.85, mat='marble', band='gold', n_front=4, n_side=2, r=0.23)
    for sx in (-1.0, 1.8):
        p = hanging_lamp(b, Fw + ' pavilion lamp', 0.4 + sx, 15.55, 5.35, drop=0.55, s=0.55)
    garland(b, Fw + ' garland', (-2.9, 15.30, 4.98), (3.7, 15.30, 4.98), sag=0.55, n=40, r=0.075, seed=60)
    water_pot(b, Fw + ' pavilion pots', -2.1, 15.1, 1.67, 0.92, 'brass', lid=False)
    painted_pot(b, Fw + ' pavilion pots', 2.9, 15.1, 1.67, 0.88, 'terracotta')
    chhatri(b, Fw + ' chhatri', -8.9, 16.95, 1.67, s=1.0, mat='marble', band='gold', dome='marble_warm', n_pillars=4,
            side=3.3, deep=3.3, h_pillar=2.55, r=0.21, with_lamps=True, with_flags=True)
    flag(b, Fw + ' pavilion flags', 4.9, 17.6, 1.67, 4.4, length=1.5, height=0.56, yaw=-0.3, phase=0.8)
    flag(b, Fw + ' pavilion flags', -4.2, 17.6, 1.67, 4.4, length=1.5, height=0.56, yaw=0.3, phase=1.7)

    # ---- lotus pads, reeds, ripples and reflections -------------------
    Wt = G + ' | water detail'
    for i, (px, py, R) in enumerate([(-4.8, 6.7, 0.72), (-5.6, 8.4, 1.20), (3.9, 7.3, 0.86), (-1.5, 9.9, 1.34),
                                     (6.5, 10.2, 0.96), (-8.9, 8.4, 0.76), (9.2, 4.6, 0.64), (2.3, 11.4, 0.80),
                                     (-6.8, 11.7, 0.70), (9.3, 11.4, 0.72), (-2.6, 7.4, 0.62)]):
        water_ripple_surface(b, Wt + ' ripples', 'water_hi', px, py, WZ, r_max=R * 0.95, n_rings=4, width=0.035, gap=0.22, seed=20 + i)
    for i, (px, py, r, fl) in enumerate([(-4.8, 6.7, 0.68, True), (3.9, 7.3, 0.58, True), (-1.5, 9.9, 0.55, True),
                                         (6.5, 10.2, 0.70, False), (-8.9, 8.4, 0.55, True), (9.2, 4.6, 0.52, False),
                                         (2.3, 11.4, 0.48, True), (-6.8, 11.7, 0.56, False), (9.3, 11.4, 0.50, True),
                                         (-2.6, 7.4, 0.46, False)]):
        lotus_leaf_cluster(b, Wt + ' lotus', px, py, WZ + 0.035, r, seed=31 + i)
    # reeds at the quay corners and near the far wall
    for k, (rx, ry, rh, rs) in enumerate([(-11.6, 3.2, 1.05, 1), (-11.9, 4.6, 0.9, 2), (11.5, 6.2, 1.1, 3), (11.9, 8.6, 0.95, 4),
                                         (11.8, 9.8, 1.0, 5), (-11.7, 9.4, 0.92, 6), (5.6, 13.3, 0.86, 7), (-5.4, 13.4, 0.9, 8),
                                         (-11.5, 13.2, 0.95, 9), (11.4, 13.2, 0.9, 10)]):
        reed_clump(b, Wt + ' reeds', rx, ry, WZ - 0.02, h=rh, seed=50 + rs, n=9)
    water_ripple_surface(b, Wt + ' step ripples', 'water_hi', 0.0, 7.7, WZ + 0.022, r_max=2.8, n_rings=6, width=0.03, gap=0.30, seed=99)
    # V3 animated ripple rings (built at local origin; positioned/animated in post_emit)
    for ri in range(4):
        rr = 0.75 + ri * 0.42
        P_ring(b, G + ' | anim ripple A', 'water_hi', 0.0, 0.0, 0.0, rr, rr + 0.05, n=48, a0=0.0, a1=TAU, smooth=False)
    for ri in range(4):
        rr = 0.6 + ri * 0.38
        P_ring(b, G + ' | anim ripple B', 'water_hi', 0.0, 0.0, 0.0, rr, rr + 0.045, n=48, a0=0.0, a1=TAU, smooth=False)
    _ripple(G + ' | anim ripple A', (0.0, 7.7, WZ + 0.022), amp=0.20, phase=0.0)
    _ripple(G + ' | anim ripple B', (-4.8, 7.4, WZ + 0.022), amp=0.16, phase=1.6)
    # vertical reflection streaks under the far pavilion, chhatri and marble ghat
    for (px, py, w, mat, n) in [(-2.6, 12.9, 0.42, 'marble_warm', 3), (-1.5, 11.6, 0.36, 'marble_shade', 3),
                                (0.0, 12.4, 0.5, 'cream', 3), (1.5, 11.2, 0.36, 'marble_warm', 3),
                                (2.6, 12.9, 0.42, 'marble_warm', 3), (-8.9, 12.8, 0.5, 'marble_shade', 3),
                                (0.4, 10.4, 0.5, 'water_hi', 2), (-9.4, 6.8, 0.45, 'water_hi', 2),
                                (7.6, 9.0, 0.5, 'water_hi', 2)]:
        reflection_streak(b, Wt + ' reflections', mat, px, py, WZ + 0.018, w, 0.28, n=n, seed=int(px * 10 + py))
    # floating marigold petals and a few small diyas
    rngw = random.Random(44)
    for k in range(26):
        a = rngw.uniform(0, TAU)
        rr = rngw.uniform(0.4, 3.2)
        px, py = 0.2 + math.cos(a) * rr, 8.8 + math.sin(a) * rr
        if py < 6.4:
            continue
        P_ellipsoid(b, Wt + ' floating petals', 'marigold' if k % 3 else 'saffron', (px, py, WZ + 0.035),
                    (0.075, 0.045, 0.018), n=6, rings=3, yaw=rngw.uniform(0, TAU))
    for (px, py) in [(-3.4, 8.0), (4.9, 9.1), (-0.8, 12.1)]:
        P_lathe(b, Wt + ' diya', 'terracotta', px, py, [(0.035, 0.0), (0.11, 0.035), (0.13, 0.075), (0.10, 0.075), (0.04, 0.03)], z0=WZ + 0.03, n=10)
        P_lathe(b, Wt + ' diya flame', 'fire', px, py, [(0.035, 0.0), (0.05, 0.045), (0.02, 0.11), (0.0, 0.17)], z0=WZ + 0.09, n=7)

    # ---- terrace pulley well (reuse hint for Academy well, E047_S1) ----
    W = G + ' | terrace well'
    wx, wy = -8.7, -2.5
    P_box(b, W + ' plinth', 'granite', (wx, wy, 0.14), (3.4, 3.4, 0.30))
    P_box(b, W + ' plinth', 'granite_l', (wx, wy, 0.33), (2.9, 2.9, 0.10))
    for zz, mm in [(0.62, 'granite'), (0.92, 'granite_l'), (1.16, 'granite')]:
        P_torus(b, W + ' ring courses', mm, (wx, wy, zz), 1.0, 0.075, n=22, m=6, axis='z')
    P_lathe(b, W + ' curb', 'granite', wx, wy, [(1.04, 0.0), (1.0, 0.26), (0.96, 0.66), (1.05, 0.76), (1.05, 0.88), (0.92, 0.92)],
            z0=0.38, n=22, cap_bottom=False, cap_top=False)
    P_lathe(b, W + ' rim', 'marble_warm', wx, wy, [(1.06, 0.0), (1.07, 0.07), (0.72, 0.08)], z0=1.30, n=22, cap_bottom=False, cap_top=False)
    P_lathe(b, W + ' water', 'black', wx, wy, [(0.74, 0.0), (0.001, 0.01)], z0=0.88, n=20)
    for s in (-1, 1):
        P_box(b, W + ' frame', 'teak_d', (wx + s * 1.16, wy, 2.48), (0.26, 0.26, 4.34))
        P_box(b, W + ' frame base', 'granite_d', (wx + s * 1.16, wy, 0.60), (0.55, 0.55, 0.30))
        P_box(b, W + ' frame bands', 'gold', (wx + s * 1.16, wy, 3.55), (0.30, 0.30, 0.06))
        # curved brace
        P_tube(b, W + ' braces', 'teak', [(wx + s * 1.16, wy, 3.8), (wx + s * 0.82, wy, 4.10), (wx + s * 0.45, wy, 4.24)], 0.06, n=5)
        garland(b, W + ' toran sides', (wx + s * 1.16, wy - 0.18, 4.35), (wx + s * 0.35, wy - 0.18, 4.56), sag=0.22, n=12, r=0.06, seed=7 + s)
    P_box(b, W + ' crossbeam', 'teak', (wx, wy, 4.52), (3.0, 0.32, 0.30))
    P_box(b, W + ' beam cap', 'gold', (wx, wy, 4.69), (2.6, 0.24, 0.045))
    P_cyl(b, W + ' pulley', 'teak_hi', (wx - 0.42, wy, 3.82), 0.21, 0.21, 0.78, n=14, axis='x')
    P_torus(b, W + ' pulley rope', 'straw', (wx, wy, 3.82), 0.235, 0.028, n=18, m=5, axis='x')
    P_tube(b, W + ' rope', 'straw', [(wx + 0.22, wy, 3.70), (wx + 0.22, wy - 0.02, 2.60)], 0.032, n=5)
    P_tube(b, W + ' rope', 'straw', [(wx - 0.22, wy, 3.70), (wx - 0.25, wy + 0.10, 2.10)], 0.032, n=5)
    water_pot(b, W + ' pulley pot', wx - 0.25, wy + 0.10, 1.72, 0.86, 'brass')
    water_pot(b, W + ' spare pot', wx + 1.9, wy - 0.6, 0.0, 0.95, 'terracotta')
    painted_pot(b, W + ' spare pot', wx + 2.5, wy - 0.1, 0.0, 0.86, 'terracotta')
    # little tiled shelter roof over the well
    roof_tiles(b, W + ' shelter', wx - 2.0, wx + 2.0, wy, 5.55, wy - 1.55, wy + 1.55, 4.86, step=0.46)
    for sx in (-1, 1):
        for sy in (-1, 1):
            pillar(b, W + ' shelter posts', wx + sx * 1.72, wy + sy * 1.35, 4.55, mat='teak_d', band='gold', r=0.10, z0=0.70, brackets=False, square_base=False)
    P_lathe(b, W + ' shelter kalash', 'gold', wx, wy, [(0.17, 0.0), (0.10, 0.08), (0.19, 0.20), (0.20, 0.32), (0.07, 0.46), (0.10, 0.58), (0.0, 0.78)], z0=5.70, n=10)

    # ---- terrace fixtures: deepams, pots, rangoli, planters ----------
    Ls = []
    lights = []
    for (lx, ly, h) in [(-10.6, -0.55, 4.3), (10.6, -0.55, 4.3)]:
        lts = stone_deepam_pillar(b, G + ' | deepam pillars', lx, ly, 0.0, h=h, mat='marble', band='gold')
        lights += lts
    for (lx, ly, h) in [(-3.3, -0.85, 1.85), (3.3, -0.85, 1.85), (11.6, -6.6, 1.75), (-11.9, -7.6, 1.7)]:
        p = lamp_stand(b, G + ' | brass deepams', lx, ly, 0.0, h, 'brass', 1.0)
        if p:
            lights.append(p)
    # water pots: terrace groups near the top landing, by the well and at the wing
    for i, (dx, dy, s, m) in enumerate([(-5.9, -0.78, 1.0, 'brass'), (-6.55, -1.42, 0.9, 'terracotta'), (-3.15, -1.02, 0.9, 'brass_l'),
                                        (5.2, -1.12, 1.0, 'copper'), (5.88, -0.62, 0.85, 'terracotta'), (6.48, -1.30, 0.9, 'brass'),
                                        (-7.55, -5.35, 0.95, 'brass'), (-6.85, -6.0, 0.8, 'copper'), (-8.1, -6.02, 0.85, 'brass'),
                                        (12.9, -4.4, 0.9, 'terracotta'), (13.35, -5.1, 0.82, 'brass')]):
        if m == 'terracotta' and i % 2 == 0:
            painted_pot(b, G + ' | terrace water pots', dx, dy, 0.01, s, 'terracotta')
        else:
            water_pot(b, G + ' | terrace water pots', dx, dy, 0.01, s, m)
    # step pots grounded on their actual tread
    water_pot(b, G + ' | step pots', 4.35, 1.50, step_top(1.50) + 0.005, 0.85, 'brass')
    painted_pot(b, G + ' | step pots', -4.50, 2.58, step_top(2.58) + 0.005, 0.8, 'terracotta')
    water_pot(b, G + ' | step pots', 0.42, 1.10, step_top(1.10) + 0.005, 0.9, 'copper')
    water_pot(b, G + ' | step pots', -1.95, 4.15, step_top(4.15) + 0.005, 0.82, 'terracotta')
    rangoli(b, G + ' | terrace kolam', 0.3, -3.35, 0.02, 2.0, petals=18, seed=9)
    for k, (fx, fy) in enumerate([(-4.9, -9.5), (11.6, -9.3)]):
        P_box(b, G + ' | planters', 'granite', (fx, fy, 0.22), (1.5, 1.1, 0.44))
        P_box(b, G + ' | planters', 'marble_warm', (fx, fy, 0.46), (1.62, 1.22, 0.08))
        flower_bush(b, G + ' | planters', fx, fy, 0.48, 0.62, seed=31 + k, flower='marigold' if k % 2 else 'vermilion')
    # cane baskets and a low stone bench near the well
    for (bx, by, bs) in [(-11.6, -3.6, 0.9), (-11.0, -4.25, 0.75)]:
        P_lathe(b, G + ' | baskets', 'straw', bx, by, [(0.0, 0.0), (0.28, 0.0), (0.36, 0.12), (0.38, 0.34), (0.42, 0.36), (0.34, 0.38)], z0=0.02, n=14, scale=bs)
        P_torus(b, G + ' | baskets', 'teak', (bx, by, 0.42 * bs), 0.34 * bs, 0.035, n=14, m=5, axis='x')
    stone_bench(b, G + ' | bench', -12.4, -5.6, 0.01, w=1.8, d=0.55, h=0.44, yaw=0.12)

    # ---- right-side Academy wing with verandah, roof chhatris -------
    B = G + ' | academy wing'
    P_box(b, B + ' plinth', 'granite_d', (15.25, -3.3, 0.25), (3.5, 10.8, 0.50))
    P_box(b, B + ' plinth step', 'granite_l', (13.85, -3.3, 0.34), (0.55, 10.0, 0.22))
    P_box(b, B + ' wall', 'marble', (15.55, -3.3, 2.72), (2.5, 10.2, 4.44))
    P_box(b, B + ' dado', 'marble_warm', (15.55, -3.3, 0.78), (2.56, 10.3, 0.60))
    P_box(b, B + ' cornice', 'marble_warm', (15.50, -3.3, 4.92), (3.0, 10.5, 0.26))
    P_box(b, B + ' cornice gold', 'gold', (13.99, -3.3, 4.80), (0.06, 10.3, 0.09))
    P_box(b, B + ' roof slab', 'marble_warm', (15.55, -3.3, 5.10), (3.34, 10.7, 0.20))
    for xx, ww in [(13.93, 0.22), (17.17, 0.22)]:
        P_box(b, B + ' parapet', 'marble', (xx, -3.3, 5.42), (ww, 10.6, 0.44))
        P_box(b, B + ' parapet cap', 'marble_warm', (xx, -3.3, 5.68), (ww + 0.16, 10.7, 0.10))
    for yy in (-8.55, 1.95):
        P_box(b, B + ' parapet', 'marble', (15.55, yy, 5.42), (3.34, 0.22, 0.44))
    # verandah pillars and hanging lamps
    for k, py in enumerate([-7.75, -4.75, -1.75, 1.25]):
        pillar(b, B + ' verandah', 13.72, py, 4.10, mat='marble', band='gold', r=0.22, z0=0.46)
        P_box(b, B + ' verandah beam', 'teak_d', (13.72, py + 1.5, 4.62), (0.26, 3.0, 0.26))
        hanging_lamp(b, B + ' verandah lamps', 13.62, py + 1.50, 4.50, drop=0.40, s=0.48)
    P_box(b, B + ' verandah lintel', 'teak_d', (13.72, -3.3, 4.70), (0.34, 10.9, 0.36))
    P_box(b, B + ' lintel gold', 'gold', (13.52, -3.3, 4.56), (0.06, 10.7, 0.08))
    # doors, lattice windows and brass lamps on the -X facade
    for k, dy in enumerate([-6.6, -3.3, 0.0]):
        # frame in YZ plane at x = 14.27
        P_box(b, B + ' door frame', 'teak_hi', (14.24, dy, 1.86), (0.20, 1.86, 2.86))
        P_box(b, B + ' door leaf', 'teak_d', (14.18, dy, 1.82), (0.10, 1.52, 2.56))
        for s in (-1, 1):
            P_box(b, B + ' door leaf', 'teak', (14.15, dy + s * 0.38, 1.82), (0.07, 0.68, 2.42))
            P_box(b, B + ' door gold trim', 'gold', (14.10, dy + s * 0.72, 1.82), (0.035, 0.045, 2.30))
            for jz in range(4):
                for jx in range(2):
                    P_ellipsoid(b, B + ' door studs', 'brass_l', (14.08, dy + s * (0.26 + jx * 0.26), 0.92 + jz * 0.58),
                                (0.035, 0.045, 0.045), n=6, rings=4)
            P_torus(b, B + ' door rings', 'brass_l', (14.06, dy + s * 0.14, 1.70), 0.075, 0.018, n=10, m=5, axis='x')
        P_box(b, B + ' door threshold', 'granite_l', (14.05, dy, 0.53), (0.42, 1.9, 0.10))
        P_box(b, B + ' door step', 'marble_warm', (13.75, dy, 0.36), (0.72, 2.0, 0.20))
    for k, wy2 in enumerate([-7.95, -4.85, -1.65, 1.55]):
        jy = wy2
        P_box(b, B + ' jali', 'teak_d', (14.25, jy, 3.05), (0.07, 1.15, 1.25))
        for s in (-1, 1):
            P_box(b, B + ' jali frame', 'teak_hi', (14.20, jy + s * 0.62, 3.05), (0.14, 0.12, 1.48))
        P_box(b, B + ' jali frame', 'teak_hi', (14.20, jy, 2.34), (0.16, 1.36, 0.12))
        P_box(b, B + ' jali frame', 'teak_hi', (14.20, jy, 3.76), (0.16, 1.36, 0.12))
        for i in range(4):
            P_box(b, B + ' jali bar', 'marble_warm', (14.16, jy - 0.42 + i * 0.28, 3.05), (0.05, 0.05, 1.18))
        for j in range(3):
            P_box(b, B + ' jali bar', 'marble_warm', (14.15, jy, 2.66 + j * 0.39), (0.05, 1.10, 0.05))
        P_box(b, B + ' jali sill', 'marble_warm', (14.12, jy, 2.26), (0.26, 1.46, 0.09))
    # roof chhatris (central larger, two small) and flag
    chhatri(b, B + ' roof chhatri', 15.6, -3.3, 5.20, s=0.62, mat='marble', band='gold', dome='marble_warm', n_pillars=4,
            side=3.6, deep=4.2, h_pillar=2.2, r=0.15, with_lamps=False, finial=True, plinth_h=0.30)
    for yy in (-7.3, 0.7):
        chhatri(b, B + ' roof kiosk', 15.6, yy, 5.20, s=0.42, mat='marble', band='gold', dome='marble_warm', n_pillars=4,
                side=2.0, deep=2.0, h_pillar=2.0, r=0.11, with_lamps=False, finial=True, plinth_h=0.25)
    flag(b, B + ' flag', 13.95, -0.35, 4.60, 3.4, length=1.6, height=0.58, yaw=0.35, phase=0.8)

    # ---- left compound wall, garden, banyan and tulsi planter --------
    L = G + ' | left wall'
    P_box(b, L + ' base', 'granite_d', (-14.95, -4.6, -0.15), (0.92, 11.0, 0.72))
    P_box(b, L + ' wall', 'marble', (-14.95, -4.6, 2.02), (0.56, 10.8, 3.40))
    P_box(b, L + ' dado', 'marble_warm', (-14.95, -4.6, 0.62), (0.64, 10.86, 0.55))
    P_box(b, L + ' coping', 'marble_warm', (-14.95, -4.6, 3.80), (0.92, 11.0, 0.24))
    P_box(b, L + ' coping gold', 'gold', (-14.95, -4.6, 3.94), (0.74, 10.9, 0.045))
    for k in range(5):
        py = -9.4 + k * 2.3
        P_box(b, L + ' pilaster', 'marble_warm', (-14.60, py, 2.0), (0.22, 0.54, 3.44))
        P_box(b, L + ' pilaster cap', 'gold', (-14.56, py, 3.74), (0.28, 0.62, 0.07))
        P_box(b, L + ' banner', 'saffron' if k % 2 == 0 else 'marigold', (-14.47, py + 0.62, 2.60), (0.05, 0.42, 1.55))
        P_box(b, L + ' banner edge', 'gold', (-14.43, py + 0.62, 1.80), (0.045, 0.42, 0.13))
        P_box(b, L + ' banner edge', 'marigold' if k % 2 == 0 else 'vermilion', (-14.44, py + 0.62, 2.47), (0.045, 0.24, 0.24), yaw=0.0)
    P_box(b, L + ' base block', 'granite', (-14.95, 0.82, 0.42), (1.1, 1.1, 0.84))
    P_box(b, L + ' base block', 'marble', (-14.95, 0.82, 1.0), (1.25, 1.25, 0.14))
    water_pot(b, L + ' gate pots', -13.9, 0.55, 0.01, 0.9, 'brass')
    painted_pot(b, L + ' gate pots', -13.3, 0.95, 0.01, 0.82, 'terracotta')
    # tulsi planter (stone vrindavan) with basil
    tx, ty = -13.0, -6.9
    P_box(b, G + ' | tulsi', 'granite', (tx, ty, 0.14), (1.0, 1.0, 0.28))
    P_lathe(b, G + ' | tulsi', 'marble_warm', tx, ty, [(0.34, 0.0), (0.30, 0.10), (0.38, 0.42), (0.42, 0.62), (0.46, 0.68), (0.38, 0.70)], z0=0.28, n=14)
    P_lathe(b, G + ' | tulsi', 'bark', tx, ty, [(0.05, 0.0), (0.045, 0.4), (0.03, 0.66)], z0=0.96, n=6)
    desert_shrub(b, G + ' | tulsi', tx, ty, 1.28, 0.46, seed=9, mats=('leaf', 'leaf_lit', 'leaf_d'))
    # trees: banyan, neem, palms
    # ground trees 0.25 m into the terrain so roots bite in (V3)
    banyan_tree(b, G + ' | banyan', -16.9, -10.4, terrain_z(-16.9, -10.4) - 0.25, 11.8, 5.7, seed=21, roots=18, clumps=48,
                canopy_g=G + ' | sway banyan')
    _sway(G + ' | sway banyan', (-16.9, -10.4, terrain_z(-16.9, -10.4) + 4.6), amp=0.030, phase=0.0)
    neem_tree(b, G + ' | neem', -20.6, -3.0, terrain_z(-20.6, -3.0) - 0.25, 10.6, 4.5, seed=23, clumps=30, canopy_g=G + ' | sway neem1')
    _sway(G + ' | sway neem1', (-20.6, -3.0, terrain_z(-20.6, -3.0) + 4.0), amp=0.034, phase=0.7)
    neem_tree(b, G + ' | neem', -22.0, -18.8, terrain_z(-22.0, -18.8) - 0.25, 11.2, 4.4, seed=25, clumps=28, canopy_g=G + ' | sway neem2')
    _sway(G + ' | sway neem2', (-22.0, -18.8, terrain_z(-22.0, -18.8) + 4.2), amp=0.030, phase=1.4)
    neem_tree(b, G + ' | neem', 20.8, 7.2, terrain_z(20.8, 7.2) - 0.25, 10.2, 4.2, seed=27, clumps=28, canopy_g=G + ' | sway neem3')
    _sway(G + ' | sway neem3', (20.8, 7.2, terrain_z(20.8, 7.2) + 4.0), amp=0.032, phase=2.1)
    neem_tree(b, G + ' | neem', 21.5, -14.5, terrain_z(21.5, -14.5) - 0.25, 11.0, 4.3, seed=29, clumps=26, canopy_g=G + ' | sway neem4')
    _sway(G + ' | sway neem4', (21.5, -14.5, terrain_z(21.5, -14.5) + 4.1), amp=0.030, phase=2.8)
    neem_tree(b, G + ' | neem', -11.0, -23.5, terrain_z(-11.0, -23.5) - 0.25, 9.6, 4.0, seed=33, clumps=24, canopy_g=G + ' | sway neem5')
    _sway(G + ' | sway neem5', (-11.0, -23.5, terrain_z(-11.0, -23.5) + 3.6), amp=0.028, phase=3.5)
    neem_tree(b, G + ' | neem', 11.8, -22.8, terrain_z(11.8, -22.8) - 0.25, 9.2, 3.8, seed=35, clumps=24, canopy_g=G + ' | sway neem6')
    _sway(G + ' | sway neem6', (11.8, -22.8, terrain_z(11.8, -22.8) + 3.4), amp=0.028, phase=4.2)
    palm_tree(b, G + ' | far palms', -2.7, 21.9, terrain_z(-2.7, 21.9) - 0.25, 9.4, lean=1.3, yaw=0.4, seed=3, fronds=13, canopy_g=G + ' | sway palm1')
    _sway(G + ' | sway palm1', (-2.7, 21.9, terrain_z(-2.7, 21.9) + 4.7), amp=0.040, phase=0.3, axis='x')
    palm_tree(b, G + ' | far palms', 5.0, 21.4, terrain_z(5.0, 21.4) - 0.25, 10.2, lean=-1.2, yaw=0.2, seed=5, fronds=13, canopy_g=G + ' | sway palm2')
    _sway(G + ' | sway palm2', (5.0, 21.4, terrain_z(5.0, 21.4) + 5.1), amp=0.040, phase=1.0, axis='x')
    palm_tree(b, G + ' | far palms', -13.8, 21.4, terrain_z(-13.8, 21.4) - 0.25, 8.6, lean=0.9, yaw=-0.3, seed=8, fronds=12, canopy_g=G + ' | sway palm3')
    _sway(G + ' | sway palm3', (-13.8, 21.4, terrain_z(-13.8, 21.4) + 4.3), amp=0.036, phase=1.7, axis='x')
    palm_tree(b, G + ' | far palms', 14.2, 21.0, terrain_z(14.2, 21.0) - 0.25, 9.0, lean=-0.8, yaw=0.5, seed=9, fronds=12, canopy_g=G + ' | sway palm4')
    _sway(G + ' | sway palm4', (14.2, 21.0, terrain_z(14.2, 21.0) + 4.5), amp=0.036, phase=2.4, axis='x')
    neem_tree(b, G + ' | far neem', -13.4, 19.4, terrain_z(-13.4, 19.4) - 0.25, 8.2, 3.3, seed=41, clumps=22, canopy_g=G + ' | sway neem7')
    _sway(G + ' | sway neem7', (-13.4, 19.4, terrain_z(-13.4, 19.4) + 3.3), amp=0.026, phase=5.0)
    neem_tree(b, G + ' | far neem', 14.0, 19.2, terrain_z(14.0, 19.2) - 0.25, 8.4, 3.4, seed=43, clumps=22, canopy_g=G + ' | sway neem8')
    _sway(G + ' | sway neem8', (14.0, 19.2, terrain_z(14.0, 19.2) + 3.4), amp=0.026, phase=5.7)
    # flowering bushes, tussocks and rocks around the tank bank
    for k, (fx, fy) in enumerate([(-13.6, -10.6), (-16.8, -1.2), (-17.6, 2.2), (18.6, 4.2), (19.8, -10.2), (-20.2, 7.6), (16.4, 12.8), (-18.8, -16.5)]):
        fz = terrain_z(fx, fy)
        flower_bush(b, G + ' | bank shrubs', fx, fy, fz, 0.72 if k % 2 else 0.62, seed=61 + k,
                    flower=('marigold', 'vermilion', 'lotus_pink')[k % 3])
    for k, (gx, gy) in enumerate([(-15.6, 1.2), (-16.2, 2.0), (-19.0, 2.8), (19.4, 1.8), (20.4, 2.6), (-21.2, 8.8),
                                  (17.2, 13.4), (18.2, 14.6), (-16.8, 18.6), (-17.8, 19.4), (16.6, 19.4), (-23.4, -8.4)]):
        tussock(b, G + ' | bank grass', gx, gy, terrain_z(gx, gy) + 0.01, h=0.62, seed=71 + k, n=10)
    for k, (rx, ry, rs) in enumerate([(-15.2, 0.2, 0.55), (-16.0, 4.2, 0.45), (18.9, 6.0, 0.55), (17.6, 12.6, 0.5), (-17.4, 13.0, 0.5)]):
        rock_pile(b, G + ' | bank rocks', rx, ry, terrain_z(rx, ry), n=5, spread=0.9, size=rs, seed=81 + k,
                  mats=('granite', 'granite_l', 'granite_d'))

    # ---- marble temple shikhara on the left garden -------------------
    Tm = G + ' | temple'
    tx0, ty0 = -20.2, 11.0
    P_box(b, Tm + ' platform', 'granite_d', (tx0, ty0, -0.05), (10.6, 9.6, 1.60))
    P_box(b, Tm + ' platform top', 'marble_warm', (tx0, ty0, 0.76), (10.9, 9.9, 0.14))
    for k in range(4):
        P_box(b, Tm + ' platform steps', 'marble' if k % 2 == 0 else 'granite_l',
              (tx0, ty0 - 5.35 - (3 - k) * 0.34, 0.55 - k * 0.19), (4.4, 0.38, 0.22))
    dravida_vimana(b, Tm + ' vimana', tx0, ty0, 0.82, scale=1.42, tiers=4, height_units=1.12, mat='marble', accent='marble_warm', band='gold')
    for s in (-1, 1):
        P_box(b, Tm + ' platform rail', 'marble', (tx0 + s * 5.2, ty0, 1.3), (0.4, 9.4, 0.9))
        P_box(b, Tm + ' platform rail', 'marble', (tx0, ty0 + s * 4.7, 1.3), (10.6, 0.4, 0.9))
        lamp_stand(b, Tm + ' lamps', tx0 + s * 3.0, ty0 - 3.4, 0.82, h=2.1, mat='brass', scale=1.15)
        flag(b, Tm + ' flags', tx0 + s * 4.4, ty0 + 4.2, 0.82, 4.6, length=1.5, height=0.56, yaw=-s * 0.4, phase=0.6 + s)
    garland(b, Tm + ' garland', (tx0 - 1.0, ty0 - 2.2, 4.3), (tx0 + 1.0, ty0 - 2.2, 4.3), sag=0.35, n=22, r=0.07, seed=17)

    # ---- rear service-entrance gateway, boundary wall and houses -----
    Gw = G + ' | rear gateway'
    carved_wall(b, Gw + ' boundary', -19.0, 6.2, -12.9, -0.35, 2.55, thick=0.55, mat='marble', accent=('marble_warm', 'marble', 'cream'),
                base_mat='granite_d', coping='marble_warm', blocks=True, facing=-1, seed=12)
    carved_wall(b, Gw + ' boundary', 12.4, 19.5, -12.9, -0.35, 2.55, thick=0.55, mat='marble', accent=('marble_warm', 'marble', 'cream'),
                base_mat='granite_d', coping='marble_warm', blocks=True, facing=-1, seed=14)
    torana_gate(b, Gw + ' torana', 9.3, -12.9, -0.02, 5.2, 4.35, mat='marble', band='gold', post_r=0.31, roof=False)
    P_box(b, Gw + ' path base', 'granite_d', (9.3, -15.8, -0.19), (6.4, 10.2, 0.42))
    for k in range(7):
        P_box(b, Gw + ' path tiles', 'marble_warm' if k % 2 else 'marble', (9.3, -11.4 - k * 1.20, -0.05), (5.6, 1.12, 0.14))
    # low lamp walls flanking the path
    for s in (-1, 1):
        P_box(b, Gw + ' path wall', 'marble', (9.3 + s * 3.05, -15.4, 0.45), (0.36, 7.2, 0.9))
        P_box(b, Gw + ' path wall', 'marble_warm', (9.3 + s * 3.05, -15.4, 0.94), (0.52, 7.3, 0.10))
        lamp_stand(b, Gw + ' path lamps', 9.3 + s * 3.05, -11.3, 0.98, h=1.55, mat='brass', scale=0.85)
    # academy service buildings behind the boundary wall (terracotta roofs, trees)
    for k, (hx, hy, hw, hd, hh) in enumerate([(-7.5, -21.5, 7.0, 5.0, 3.4), (15.4, -22.8, 5.8, 4.4, 3.2), (1.5, -28.4, 9.0, 5.6, 4.4)]):
        hz = terrain_z(hx, hy)
        P_box(b, Gw + ' house plinth', 'granite_d', (hx, hy, hz + 0.22), (hw + 0.5, hd + 0.5, 0.55))
        P_box(b, Gw + ' house wall', 'cream' if k % 2 == 0 else 'marble_warm', (hx, hy, hz + 0.5 + hh / 2), (hw, hd, hh))
        roof_tiles(b, Gw + ' house roof', hx - hw / 2 - 0.55, hx + hw / 2 + 0.55, hy, hz + 0.6 + hh + 1.5, hy - hd / 2 - 0.7, hy + hd / 2 + 0.7, hz + 0.55 + hh, step=0.52)
        for sx in (-1, 1):
            for sy in (-1, 1):
                P_box(b, Gw + ' house pilaster', 'marble', (hx + sx * hw * 0.46, hy - hd * 0.5 - 0.03, hz + 0.5 + hh / 2), (0.34, 0.12, hh * 0.92))
        P_box(b, Gw + ' house door', 'teak_d', (hx, hy - hd * 0.5 - 0.06, hz + 0.5 + 1.05), (1.25, 0.10, 2.1))
        P_box(b, Gw + ' house door frame', 'teak_hi', (hx, hy - hd * 0.5 - 0.10, hz + 0.5 + 2.16), (1.62, 0.12, 0.16))
        P_lathe(b, Gw + ' house kalash', 'gold', hx, hy, [(0.18, 0.0), (0.11, 0.09), (0.20, 0.22), (0.08, 0.38), (0.0, 0.56)], z0=hz + 0.6 + hh + 1.46, n=10)

    # birds in the morning sky and a few near the water
    for k, (bx, by, bz, bs, byaw) in enumerate([(-12, 34, 28, 0.5, 0.3), (-7, 40, 32, 0.42, 0.5), (-17, 44, 34, 0.46, 0.2),
                                                (14, 38, 30, 0.44, -0.3), (21, 46, 36, 0.4, -0.2), (4, 30, 23, 0.34, 0.1)]):
        bird(b, G + ' | birds', bx, by, bz, s=bs, yaw=byaw)

    # V3 animation registrations
    _bob(G + ' | tank water', pivot=(0.0, 6.8, WZ), amp=0.006, phase=0.0)
    _bob(G + ' | water detail lotus', pivot=(0.0, 7.6, WZ), amp=0.018, phase=0.8)

    return {
        'world': ('#5d9edb', '#ffe0b0', '#b9cde6', 0.52, 1.0, 0.46),
        'sun': ('Morning key', 150, 30, 4.3, (1.0, 0.82, 0.60), 3.5),
        'areas': [('Cool sky fill', (-14, -10, 13), (0, 5, 0), 640, (0.74, 0.86, 1.0), 12),
                  ('Water bounce', (0, 7, 1.2), (0, 8, 3.5), 170, (0.68, 0.9, 0.95), 7)],
        'point_energy': 26,
        'points': lights,
        'hero': ((-2.0, -22.6, 7.8), (0.4, 5.2, 1.2), 21.0, 0.0),
        'alt': ((10.9, 11.0, 1.25), (-2.8, -1.5, 0.45), 24.0, 0.0),
        'ink': ('#1d1512', 0.90),
    }


def wayside_shrine(b, g, x, y, z0, s=1.0, face=1):
    """Small white-marble wayside shrine with stepped vimana and gold kalash."""
    P_box(b, g, 'granite_d', (x, y, z0 + 0.12 * s), (1.6 * s, 1.6 * s, 0.24 * s))
    P_box(b, g, 'marble', (x, y, z0 + 0.32 * s), (1.30 * s, 1.30 * s, 0.20 * s))
    P_box(b, g, 'marble_warm', (x, y, z0 + 0.86 * s), (0.80 * s, 0.80 * s, 0.90 * s))
    P_box(b, g, 'teak_d', (x, y - face * 0.42 * s, z0 + 0.82 * s), (0.34 * s, 0.05 * s, 0.60 * s))
    for sx in (-1, 1):
        for sy in (-1, 1):
            pillar(b, g, x + sx * 0.48 * s, y + sy * 0.46 * s, 1.15 * s, mat='marble_warm', band='gold', r=0.075 * s, z0=z0 + 0.42 * s, brackets=False, square_base=False)
    for k, (w, zz) in enumerate([(1.30, 1.42), (1.02, 1.68), (0.72, 1.92), (0.44, 2.14), (0.22, 2.30)]):
        P_box(b, g, 'marble' if k % 2 == 0 else 'cream', (x, y, z0 + zz * s), (w * s, w * s, 0.22 * s))
        P_box(b, g, 'gold', (x, y, z0 + (zz + 0.115) * s), ((w + 0.05) * s, (w + 0.05) * s, 0.035 * s))
    P_lathe(b, g, 'gold', x, y, [(0.11 * s, 0.0), (0.08 * s, 0.07 * s), (0.13 * s, 0.16 * s), (0.05 * s, 0.28 * s), (0.0, 0.42 * s)],
            z0=z0 + 2.42 * s, n=10)
    P_lathe(b, g, 'brass', x, y - face * 0.52 * s, [(0.05 * s, 0.0), (0.11 * s, 0.03 * s), (0.11 * s, 0.065 * s), (0.03 * s, 0.09 * s)], z0=z0 + 1.25 * s, n=8)
    P_lathe(b, g, 'fire', x, y - face * 0.52 * s, [(0.035 * s, 0.0), (0.05 * s, 0.045 * s), (0.0, 0.15 * s)], z0=z0 + 1.33 * s, n=7)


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
        if o.type == 'MESH' and o.name.startswith(G + ' | sway'):
            for c in list(o.users_collection):
                c.objects.unlink(o)
            bpy.data.collections['Foliage'].objects.link(o)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(G + ' | anim ripple'):
            if 'Ink' not in [c.name for c in o.users_collection]:
                bpy.data.collections['Ink'].objects.link(o)

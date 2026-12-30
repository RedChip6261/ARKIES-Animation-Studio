"""Sahasrāra Śikhara | glowing petal stairs, summit lotus court and vast opening lotus (E094_S2, E094_S3, E095_S1)."""
from arkies_cel import *


def build(b):
    G = 'Sahasrara'
    CZ = 10.0   # summit court floor
    # ---- mountaintop, cloud sea and distant peaks -------------------
    P_lathe(b, G + ' | mountain', 'hill_dusk', 0, 3.0, [(34, -6), (27, -1), (21, 2), (16, 4.4), (12.5, 6.6), (10.4, 8.4), (9.6, 9.7)], z0=0, n=26, coll='Ink')
    P_lathe(b, G + ' | mountain', 'granite_d', 0, 3.0, [(10.6, 7.6), (9.8, 9.0), (9.4, 9.8)], z0=0, n=24, coll='Ink')
    for k in range(10):
        a = -0.5 + k * 0.62
        P_box(b, G + ' | rock ribs', 'granite', (9.3 * math.cos(a), 3.0 + 9.3 * math.sin(a), 8.5), (1.1, 0.9, 2.0), yaw=a + 0.4)
    peaks = [(-70, 95, 26, 20, 46, 'hill_dusk'), (-25, 120, 34, 24, 60, 'hill_far'), (38, 118, 30, 22, 54, 'hill_dusk'),
             (85, 90, 24, 18, 40, 'hill_far'), (-110, 70, 22, 18, 34, 'hill_dusk'), (115, 60, 24, 20, 36, 'hill_far')]
    hills(b, 'Skyline peaks', peaks)
    cloud_specs = []
    for k in range(14):
        a = -0.3 + k * 0.5
        cloud_specs.append((30 * math.cos(a), 30 + 8 * math.sin(a * 1.7), -1.2 + (k % 3) * 0.6, 15 + (k % 4) * 3, 10, 2.6, 'cloud' if k % 2 else 'cloud_shade'))
    for k in range(8):
        cloud_specs.append((-32 + k * 9.2, 3 + (k % 3) * 4.0, 1.2 + (k % 2) * 0.9, 9.5, 6.5, 1.8, 'cloud' if k % 2 else 'cloud_shade'))
    cloud_specs += [(-14, 12, 3.2, 10, 7, 2.0, 'cloud'), (15, 14, 3.6, 11, 7, 2.2, 'cloud_shade'), (0, 22, 2.4, 16, 9, 2.4, 'cloud')]
    cloud_sea(b, G + ' | cloud sea', cloud_specs, coll='Backdrop')
    # ---- summit court platform --------------------------------------
    P = G + ' | lotus court'
    P_cyl(b, P, 'marble', (0, 0.5, CZ - 0.75), 9.55, 9.5, 0.75, n=40)
    P_cyl(b, P, 'marble_warm', (0, 0.5, CZ - 0.12), 9.7, 9.6, 0.14, n=40)
    P_ring(b, P, 'mandala gold' if False else 'gold', 0, 0.5, CZ + 0.025, 8.75, 9.2, n=44)
    P_ring(b, P, 'vermilion', 0, 0.5, CZ + 0.03, 8.58, 8.75, n=44)
    P_ring(b, P, 'marble_warm', 0, 0.5, CZ + 0.025, 6.45, 8.58, n=44)
    P_ring(b, P, 'glow_gold', 0, 0.5, CZ + 0.035, 6.05, 6.45, n=40)
    P_ring(b, P, 'gold', 0, 0.5, CZ + 0.03, 5.75, 6.05, n=40)
    P_ring(b, P, 'marble_warm', 0, 0.5, CZ + 0.025, 3.5, 5.75, n=36)
    P_ring(b, P, 'glow_petal', 0, 0.5, CZ + 0.035, 3.15, 3.5, n=36)
    # outer inlaid petals on the court floor
    for k in range(24):
        a = TAU * k / 24 + 0.06
        P_ellipsoid(b, P, 'glow_petal' if k % 2 else 'lotus_pink', (6.9 * math.cos(a), 0.5 + 6.9 * math.sin(a), CZ + 0.05),
                    (1.15, 0.36, 0.03), n=10, rings=4, yaw=a)
        P_ellipsoid(b, P, 'gold', (8.25 * math.cos(a + 0.13), 0.5 + 8.25 * math.sin(a + 0.13), CZ + 0.055),
                    (0.28, 0.14, 0.025), n=8, rings=4, yaw=a + 0.13)
        P_ellipsoid(b, P, 'glow_gold' if k % 2 else 'white', (4.55 * math.cos(a + 0.13), 0.5 + 4.55 * math.sin(a + 0.13), CZ + 0.05),
                    (0.85, 0.28, 0.028), n=10, rings=4, yaw=a + 0.13)
    # central dais and lotus throne
    P_cyl(b, P, 'marble_warm', (0, 1.0, CZ), 3.35, 3.3, 0.3, n=36)
    P_cyl(b, P, 'glow_petal', (0, 1.0, CZ + 0.3), 2.85, 2.8, 0.12, n=32)
    P_lathe(b, P, 'gold', 0, 1.0, [(1.55, 0.0), (1.55, 0.28), (1.2, 0.4), (1.32, 0.62), (0.92, 0.74), (1.02, 0.96), (0.66, 1.06), (0.74, 1.28), (0.38, 1.4), (0.44, 1.62), (0.0, 1.74)], z0=CZ + 0.36, n=22)
    P_lathe(b, P, 'glow_gold', 0, 1.0, [(0.58, 0.0), (0.62, 0.06), (0.5, 0.14), (0.0, 0.19)], z0=CZ + 1.78, n=18)
    # lotus-petal halo backrest behind the dais
    for k in range(7):
        a = PI / 2 + (k - 3) * 0.32
        petal(b, P, 'glow_petal' if k % 2 == 0 else 'lotus_pink', (0.3 * (k - 3) * 0.8, 1.9 + 0.3 * abs(k - 3) * 0.0, CZ + 2.0), a, 2.6 - abs(k - 3) * 0.22, 0.95, 1.5, 0.7, cup=0.12, seg=6, across=2, thick='gold', thick_gap=0.1)
    # ---- giant stone lotus petals around the rim --------------------
    L = G + ' | rim petals'
    for k in range(28):
        a = TAU * k / 28 + PI / 28
        if abs(math.sin((a + PI / 2) / 1.0)) < 0.16:      # leave a gap toward the camera (-Y)
            continue
        rr = 8.35
        base = (rr * math.cos(a), 0.5 + rr * math.sin(a), CZ - 0.18)
        m1 = ('marble_warm', 'glow_petal', 'marble', 'lotus_pale')[k % 4]
        petal(b, L, m1, base, a, 5.6, 2.35, 2.25 + (k % 3) * 0.3, 1.75 + (k % 2) * 0.3, cup=0.3, seg=7, across=4, thick='glow_gold' if k % 4 in (1, 3) else 'gold', thick_gap=0.16)
    for k in range(16):
        a = TAU * k / 16 + PI / 16
        if abs(math.sin(a + PI / 2)) < 0.24:
            continue
        rr = 5.75
        base = (rr * math.cos(a), 0.5 + rr * math.sin(a), CZ - 0.05)
        m1 = ('glow_gold', 'lotus_pink', 'glow_petal', 'marble_warm')[k % 4]
        petal(b, L, m1, base, a, 3.6, 1.8, 3.0, 1.25, cup=0.32, seg=7, across=3, thick='gold' if k % 2 else 'lotus_pink', thick_gap=0.13)
    # ---- glowing petal stairs rising from the foreground ------------
    St = G + ' | petal stairs'
    n = 10
    for i in range(n):
        t = i / (n - 1)
        x = 0.85 * math.sin(t * 2.6 + 0.3)
        y = -18.4 + t * 8.9
        z = 5.6 + t * 4.15
        m = ('glow_gold', 'marble', 'glow_petal', 'marble_warm')[i % 4]
        base = (x, y - 0.85, z - 0.14)
        petal(b, St, m, base, PI / 2, 2.05, 1.95 + 0.18 * math.sin(t * 3.0), 0.30, 0.04, cup=0.18, seg=6, across=4, thick='lotus_pink' if i % 2 else 'marble', thick_gap=0.2)
        # glowing stone core below each step
        P_lathe(b, St, 'glow_white' if i % 3 == 0 else 'glow_gold', x, y, [(0.0, 0.0), (0.34, 0.12), (0.3, 0.3), (0.0, 0.52)], z0=z - 0.68, n=8)
        P_ellipsoid(b, St, 'gold', (x, y + 0.55, z + 0.02), (0.26, 0.12, 0.035), n=8, rings=4)
    # rock spur supporting the lowest steps
    P_ellipsoid(b, St, 'granite_d', (0, -17.6, 1.9), (2.2, 2.8, 1.9), n=16, rings=8, jitter=0.08, rng=random.Random(4))
    P_ellipsoid(b, St, 'hill_dusk', (0, -15.0, 1.4), (3.4, 4.0, 2.1), n=16, rings=8, jitter=0.06, rng=random.Random(5))
    # ---- golden torana gateway at the stair head --------------------
    T = G + ' | torana gate'
    for s in (-1, 1):
        P_box(b, T, 'gold', (s * 2.35, -8.75, CZ + 0.12), (0.72, 0.72, 0.24))
        P_lathe(b, T, 'gold', s * 2.35, -8.75, [(0.3, 0.0), (0.24, 0.24), (0.2, 0.5), (0.26, 0.9), (0.2, 2.4), (0.3, 2.7), (0.36, 2.85), (0.28, 3.0)],
                z0=CZ + 0.2, n=16)
        P_lathe(b, T, 'glow_gold', s * 2.35, -8.75, [(0.3, 0.0), (0.2, 0.07), (0.0, 0.12)], z0=CZ + 0.42, n=12)
    P_box(b, T, 'gold', (0, -8.75, CZ + 3.42), (6.6, 0.62, 0.55))
    P_box(b, T, 'glow_gold', (0, -9.08, CZ + 3.42), (6.1, 0.07, 0.2))
    P_box(b, T, 'gold', (0, -8.75, CZ + 3.9), (3.4, 0.5, 0.42))
    P_lathe(b, T, 'gold', 0, -8.75, [(0.36, 0.0), (0.5, 0.14), (0.2, 0.34), (0.1, 0.5), (0.0, 0.6)], z0=CZ + 4.1, n=14)
    for s in (-1, 1):
        P_lathe(b, T, 'glow_petal', s * 3.05, -8.75, [(0.0, 0.0), (0.2, 0.22), (0.26, 0.5), (0.12, 0.84), (0.0, 1.0)], z0=CZ + 3.6, n=10)
        petal(b, T + ' crest petals', 'glow_petal', (0, -8.75, CZ + 4.2), PI / 2 + s * 0.65, 1.5, 0.6, 0.55, 0.2, cup=0.1, seg=5, across=2)
    garland(b, T + ' garland', (-2.35, -9.12, CZ + 3.14), (2.35, -9.12, CZ + 3.14), sag=0.55, n=26, r=0.09, seed=91)
    # ---- lamps and floating lights ----------------------------------
    lights = []
    for i, (lx, ly, lz) in enumerate([(2.9, -15.6, 7.2), (-2.9, -13.2, 8.2), (2.9, -11.6, 8.9), (-3.2, -9.4, CZ + 0.05), (3.2, -9.4, CZ + 0.05),
                                      (-6.6, 4.8, CZ + 0.05), (6.6, 4.8, CZ + 0.05), (-4.2, 7.2, CZ + 0.05), (4.2, 7.2, CZ + 0.05)]):
        p = lamp_stand(b, G + ' | lamp pillars', lx, ly, lz, 1.65, 'gold', 1.0)
        if p:
            lights.append(p)
    rr = random.Random(77)
    for k in range(42):
        a = rr.uniform(0, TAU)
        rad = rr.uniform(1.0, 10.5)
        zz = rr.uniform(CZ + 0.6, CZ + 6.2)
        r = rr.uniform(0.045, 0.11)
        P_ellipsoid(b, G + ' | floating lights', 'firefly' if k % 3 else 'glow_gold', (rad * math.cos(a), 0.5 + rad * math.sin(a) * 0.85, zz), (r, r, r), n=6, rings=4)
    # ---- vast opening lotus above the mountain ----------------------
    V = G + ' | overhead lotus'
    cy0 = 0.5
    for k in range(12):
        a = TAU * k / 12 + 0.24
        base = (1.3 * math.cos(a), cy0 + 1.3 * math.sin(a), CZ + 5.9)
        petal(b, V, 'glow_petal' if k % 2 else 'lotus_pale', base, a, 9.6, 4.3, 1.3, 2.7, cup=0.55, seg=8, across=4, thick='gold', thick_gap=0.16)
    for k in range(8):
        a = TAU * k / 8 + 0.1
        base = (1.1 * math.cos(a), cy0 + 1.1 * math.sin(a), CZ + 6.05)
        petal(b, V, 'glow_gold' if k % 2 else 'white', base, a, 6.6, 3.0, 2.3, 1.2, cup=0.45, seg=8, across=4, thick='lotus_pink', thick_gap=0.14)
    for k in range(5):
        a = TAU * k / 5 + 0.5
        base = (0.8 * math.cos(a), cy0 + 0.8 * math.sin(a), CZ + 6.3)
        petal(b, V, 'glow_white', base, a, 3.8, 1.9, 1.9, 0.6, cup=0.4, seg=6, across=3)
    P_ellipsoid(b, V, 'glow_white', (0, cy0, CZ + 7.05), (2.0, 2.0, 1.35), n=18, rings=9)
    P_torus(b, V, 'gold', (0, cy0, CZ + 6.25), 2.6, 0.22, n=26, m=7)
    P_torus(b, V, 'glow_gold', (0, cy0, CZ + 5.95), 1.75, 0.14, n=22, m=6)
    # hanging shafts of golden light (thin emissive columns)
    for k in range(9):
        a = TAU * k / 9 + 0.2
        P_tube(b, V + ' light shafts', 'glow_gold', [(3.0 * math.cos(a), cy0 + 3.0 * math.sin(a), CZ + 6.0), (3.6 * math.cos(a), cy0 + 3.6 * math.sin(a), CZ + 0.6)], [0.16, 0.3], n=6, caps=False)

    return {
        'world': ('#111a4a', '#f2b56a', '#59619a', 0.52, 1.0, 0.48),
        'sun': ('Vision key', 208, 36, 2.4, (1.0, 0.82, 0.62), 3.0),
        'areas': [('Cool night sky fill', (-6, -14, 16), (0, 1, 11), 520, (0.58, 0.68, 1.0), 12),
                  ('Lotus heart glow', (0, 1, 14.8), (0, 0.8, 10.3), 900, (1.0, 0.79, 0.52), 4.0),
                  ('Stair rim fill', (3, -17, 10), (0, -14, 8), 180, (1.0, 0.7, 0.8), 5.0)],
        'point_energy': 40,
        'points': lights,
        'hero': ((4.2, -25.8, 12.2), (0.0, 0.0, 12.4), 22.0, 0.035),
        'alt': ((-11.8, -19.0, 13.4), (2.4, 1.5, 11.2), 26.0, 0.0),
        'ink': ('#141026', 1.35),
    }

"""[london treatment, 23 Dec 2026] London: the landmarks. apply(S, api). What stands here is a street kit, tools/london/kit.py → models/london/sights.json. Larger than life and in the clear on purpose (owner, 23 Dec: "Larger and cleared"):
the clock tower, St Paul's, the palace and Tower Bridge 1.2 to 1.4 times their size, Tower Bridge brought 190 m up the river, the houses between the road and the Tower's bank gone."""
import json, math, os
import numpy as np
from london.ground import C, M, WALL
rot = lambda nx, nz: math.degrees(math.atan2(-nx, -nz))      # a front that looks towards (nx, nz)
along = lambda dx, dz: math.degrees(math.atan2(-dz, dx))      # a thing whose length lies along (dx, dz)
WATER = 1.2; DECKS = []


def river(): return [tuple(float(v) for v in M.xy(*q)) for q in json.load(open(os.path.join(C.ROOT, 'tools/london/thames.json')))['rings'][0]]


def ray(ring, x, z, dx, dz):      # how far from (x, z) along (dx, dz) each bank lies
    out = []
    for (a, b), (c, d) in zip(ring, ring[1:]):
        ex, ez = c - a, d - b; D = dx * ez - dz * ex
        if abs(D) > 1e-9:
            t, k = ((a - x) * ez - (b - z) * ex) / D, ((a - x) * dz - (b - z) * dx) / D
            if 0 <= k < 1 and t > 0: out.append(t)
    return sorted(out)


def apply(S, api):
    T, CB, A = S['street'], S['cityBlocks'], S['avenue']; items, movers = T['items'], T['movers']; T['kits'].append('models/london/sights.json'); W = river()
    S['place'][:] = []; S['kits'] = []      # (its first landmarks are all built anew: that file need not be fetched)
    put = lambda asset, x, z, yaw, y, s, k=1, **o: items.append({'asset': asset, 'atM': s, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(float(x), 2), round(float(z), 2)], 'yaw': round(float(yaw), 2), 'y': round(float(y), 2), 'scale': k, **o})
    drop = lambda *P: CB['areas'].append({'pts': [M.ll(*p)[:2] for p in P], 'drop': True})
    box = lambda x, z, w, d, a=0: [(x + math.cos(math.radians(a)) * i * w / 2 + math.sin(math.radians(a)) * k * d / 2, z - math.sin(math.radians(a)) * i * w / 2 + math.cos(math.radians(a)) * k * d / 2) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    # ---- Westminster
    put('lk_clock', -1138, 627, 0, 5.0, 1780, 1.5); put('lk_parliament', -1097, 790, -90, 4.6, 1800); drop(*box(-1130, 770, 110, 330)); drop(*box(-1140, 622, 44, 44))
    # ---- the river's bridges: from the road's middle (or the quay) to the far bank
    def bridge(kind, p, q, up=0, start=None, s=0):
        d = np.subtract(q, p); d = d / np.hypot(*d)
        if start is None: o, d = np.array(M.at(s)), M.right(s)      # (those over the street go straight across it, though the real ones run at a slant: a wall or a pier would stand in the lane)
        else: o = np.array(start, float)
        put(f'lk_bridge_{kind}', *o, along(*d), M.y(s) + .02 + up, s); DECKS.append((o, d, M.y(s) + .02 + {'stone': 7.0, 'red': 6.6, 'flat': 7.4}.get(kind, 0))) if kind in ('stone', 'red', 'flat', 'west') else None; return o, d
    bridge('west', (-1075, 596), (-826, 602), start=(-1096, 594), s=1812); bridge('rail', (-1005, -43), (-714, 98), s=2450); bridge('stone', (-705, -449), (-411, 84), s=2935); bridge('red', (272, -520), (266, -247), s=3905); bridge('flat', (1430, -335), (1357, -8), s=5140)
    # ---- the wheel over the water
    x, z = -800, 330; k = 1.12; put('lk_legs', x, z, 90, 5 + 66 * k, 2130, k); movers.append({'kind': 'spin', 'asset': 'lk_wheel', 'at': M.ll(x, z), 'y': round(5 + 66 * k, 2), 'yaw': 90, 'rpm': .22, 'scale': k}); drop(*box(x + 10, z, 70, 170))
    put('lk_needle', *M.off(2712, WALL + 6.5), rot(*-M.right(2712)), M.y(2712) - .1, 2712, 1.1)
    # ---- the City
    put('lk_dome', 604, -850, 180, 16.4, 4300, 1.36); drop(*box(604, -850, 236, 130)); put('lk_monument', *M.xy(51.51014, -.08595), 0, 9.5, 5204, 1.15); drop(*box(*M.xy(51.51014, -.08595), 26, 26))
    x0, z0 = M.at(4318); drop((x0 - 262, z0 - 12), (x0 + 26, z0 - 12), (668, -770), (540, -770), (500, -700))      # the way up from the river to its south door
    for i, (la, lo, k) in enumerate(((51.5147, -.0800, 1.05), (51.5157, -.0826, 1.0), (51.5136, -.0787, 1.05), (51.5123, -.0838, 1.1), (51.5042, -.0868, 1.2))): x, z = M.xy(la, lo); put(f'lk_glass{i % 4 + 1}', x, z, (20, 0, 12, 8, 45)[i], (14, 14, 14, 13, 4)[i], 6900, k); drop(*box(x, z, 52, 52))
    # ---- the Tower and Tower Bridge
    bank = [M.off(s, 14) for s in range(5430, 5990, 20)]; far = [p for p in W if 1700 < p[0] < 2460 and -340 < p[1] < 40]; far.sort(key=lambda p: -p[0]); drop(*[tuple(p) for p in bank], (2420, -330), *far)
    s = 5792; o, n = M.at(s), np.array([-.16, .987]); near, over = ray(W, *o, *n)[:2]; mid = o + n * (near + over) / 2; k = 1.5; yaw = along(*n); Y = WATER; put('lk_tower', *mid, yaw, Y, 5700, k)
    S['drawbridge'] = {'leaf': 'lk_leaf', 'at': M.ll(*mid), 'y': round(Y + 8.6 * k, 2), 'yaw': round(yaw, 2), 'spanM': 30.5, 'scale': k, 'maxDeg': 76, 'secs': 12, 'fromM': 5330, 'toM': 5990}
    print('  Tower Bridge', [round(float(v)) for v in mid], 'banks', round(near), round(over), 'scale', k)
    cx, cz = 2216, -218; put('lk_white', cx, cz, 0, 9.4, 5880, 1.25); w, d = 78, 66
    for a, n_, L, D in ((180, (0, 1), w, d), (0, (0, -1), w, d), (90, (-1, 0), d, w), (-90, (1, 0), d, w)):
        m = round(2 * L / 16); u = (-n_[1], n_[0])
        for i in range(m): t = (i + .5) / m * 2 * L - L; put('lk_wall', cx + n_[0] * D + u[0] * t, cz + n_[1] * D + u[1] * t, a, 7.6, 5880, scale_x := 1)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if i or j: put('lk_round', cx + i * w, cz + j * d, rot(i, j), 7.6, 5880, 1.15)
    # ---- the Mall
    S['terrainBuild']['levels'] = [[*M.ll(-1456, -192), 90, 126, 62, 5.6], [*M.ll(-2400, 520), 90, 90, 80, 5.6]]
    d = M.dir(885); put('lk_arch', *M.off(885, -2), rot(*-d), 6.2, 885, 1); drop(*box(*M.off(885, -2), 120, 40, rot(*-d)))
    put('lk_column', -1378, -164, 180, 6.2, 990, 1.1); drop(*box(-1385, -200, 130, 130)); [put('lk_lion', -1378 + i * 13, -164 + j * 13, rot(i, j), 6.2, 990, 1.2) for i in (-1, 1) for j in (-1, 1)]; [put('lk_basin', x, -212, 0, 6.2, 990, 1.1) for x in (-1412, -1350)]; put('lk_gallery', -1386, -268, 180, 7.2, 1000, 1.1); put('lk_square', -1386, -192, 180, 6.12, 990); drop(*box(-1386, -285, 170, 60))
    px, pz = -2350, 560; n = np.array([.804, -.595]); put('lk_palace', px, pz, rot(*n), 6.4, 11400, 1.36); drop(*box(px, pz, 170, 170, rot(*n))); g = np.array([px, pz]) + n * 30; put('lk_gates', *g, rot(*n), 5.9, 11420, 1.5)
    drop(*box(-2256, 491, 70, 70)); put('lk_memorial', -2256, 491, rot(*-n), 6.0, 11400, 1.25)
    CB['sights'] += [dict(zip(('atM', 'lat', 'lon', 'halfDeg', 'underDeg'), (m, *M.ll(x, z), h, u))) for m, x, z, h, u in ((1080, -1138, 622, 4, 2), (1300, -1138, 622, 6, 2), (3000, 604, -850, 4, 3), (3560, 604, -850, 6, 4), (4318, 604, -850, 5, 2), (5200, *mid, 7, 1), (9500, -1138, 622, 4, 2))]

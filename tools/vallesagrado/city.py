#!/usr/bin/env python3
"""Ollantaytambo's great steps with the temple on their crest, the salt pans of Maras above km 5.7, the maize terraces of the narrows: built on land.py's surfaces with the Inca parts (tools/inca). Three levels each; fitted stone apart from lawn, thatch and salt.
  python3 tools/vallesagrado/city.py      → models/vallesagrado/city.json, tools/vallesagrado/beds.json (strips of crops), models/vallesagrado/dancers.json (who stands where at the festival)"""
import functools
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'falls'))
import inca as I, shapely
from inca import M, rgb, mix
from kit import pack, SCALE
from vallesagrado import land, way
from shapely.geometry import LineString, Polygon, box, Point
HERE = os.path.dirname(os.path.abspath(__file__)); STONE = ('#9a8670', '#8d7964', '#a6917a'); TOP = int(round((2912.8 - land.BASE) / land.STEP)); DANCE = (1, 2, 4, 6, 9, 12); YAW = math.atan2(land.D[0], land.D[1])      # (local z runs away from the rider)
GREEN = ('#6d8238', '#86964a', '#5f7432')


def shape(f, bounds, grid=1.5, least=60):      # where f(x, z) > 0, as shapes
    import contourpy; x, z = np.arange(bounds[0], bounds[2], grid), np.arange(bounds[1], bounds[3], grid); P, O = contourpy.contour_generator(x, z, f(*np.meshgrid(x, z)), fill_type='OuterOffset').filled(0, 1e6)
    q = [Polygon(p[o[0]:o[1]], [p[a:b] for a, b in zip(o[1:], o[2:])]).buffer(0) for p, o in zip(P, O)]; return shapely.unary_union([p for p in q if p.area > least]).buffer(-1).buffer(1)


def dress(lawn, stone, T, step, g, far, grass=.55, cols=None, size=None):
    """what a rider sees who looks up at terraces: every wall in courses of blocks of different size and shade, a fringe of grass and flowers along its brow"""
    from shapely.geometry import LineString as L_
    size = (size or (3.4, 7., 26.))[far]; rows = (3, 2, 1)[far] if not cols else 1
    for p, y in T:
        R = np.array(L_(p.exterior.coords).segmentize(size).coords); R = R[::-1] if shapely.is_ccw(p.exterior) else R      # (the outside on the left, as in inca.rim)
        for i in range(len(R) - 1):
            a, b = R[i], R[i + 1]; d = b - a; n = math.hypot(*d)
            if n < .4: continue
            o = np.array([d[1], -d[0]]) / n; e = .06; A, B = a + o * e, b + o * e
            for r in range(rows):
                y0, y1 = y - step * (r + 1) / rows - (1.6 if r == rows - 1 else 0), y - step * r / rows; c = rgb((cols or STONE)[int(g.integers(len(cols or STONE)))]) * ((.72 + .52 * g.random() if far < 2 else .94 + .12 * g.random()) if not cols else .90 + .13 * g.random()) * (1.04 - .10 * r) * (1.24 if far == 2 and grass else 1); q = .05 if far == 0 else 0; stone.quad((A[0], y0 + q, A[1]), (A[0], y1 - q, A[1]), (B[0], y1 - q, B[1]), (B[0], y0 + q, B[1]), c, both=False) if r or True else None
            if cols and far < 2: stone.quad((A[0] + o[0] * .12, y - step * .42, A[1] + o[1] * .12), (A[0], y + .08, A[1]), (B[0], y + .08, B[1]), (B[0] + o[0] * .12, y - step * .42, B[1] + o[1] * .12), rgb('#fbf6ec') * (.93 + .08 * g.random()), both=False)      # the brim, white with salt
            if grass:
                c = mix(GREEN[0], GREEN[1], g.random()) * (.9 + .25 * g.random()) * (.78 if far == 2 else 1); h = grass * (.7 + .6 * g.random()); A, B, E, F = a - o * .15, b - o * .15, b + o * .28, a + o * .28; lawn.quad((A[0], y + h, A[1]), (B[0], y + h, B[1]), (E[0], y - .22, E[1]), (F[0], y - .22, F[1]), c, both=True)


# ---------------------------------------------------------------- Ollantaytambo
MID = tuple(float(q) for q in land.xz(165, 0)); H = lambda x, z: land.hill(*land.uv(np.asarray(x) + MID[0], np.asarray(z) + MID[1])) - land.BASE
at = lambda u, v: tuple(float(q) - m for q, m in zip(land.xz(u, v), MID)); REG = functools.cache(lambda: shape(lambda x, z: land.built(*land.uv(x + MID[0], z + MID[1])), (-190, -190, 190, 190)))      # (worked out when a model is built: the scene's script runs where contourpy is not installed)
front = lambda k, v: float(land.foot(v)) + k * land.STEP / land.SLOPE      # (u of the wall whose lawn is the k-th)
STAIRS = (-38., 40.)


def olla(far):
    soft, stone, lawn = M(1), M(2), M(3); g = np.random.default_rng(31); dress(lawn, stone, I.terraces(lawn, M(0), H, REG(), 0., land.STEP, far, 5, cols=STONE, green=GREEN, grid=(1., 1.5, 3.)[far], drop=1.6), land.STEP, g, far)
    for v, w in zip(STAIRS, (4.4, 2.8)):      # flights of steps from the square to the crest, pale, so that they read as lines from the street
        k1 = int((float(land.crest(v)) - land.BASE) // land.STEP); u0, u1 = front(0, v) - 1, front(k1, v) + 2; n = max(6, int((u1 - u0) / (.9, 1.8, 7)[far]))
        for a, b in zip(np.linspace(u0, u1, n)[:-1], np.linspace(u0, u1, n)[1:]): c = (a + b) / 2; x, z = at(c, v); y = max(0, float(land.hill(c, v)) - land.BASE); stone.box(x, y - 4, z, w, 4.75, (b - a) * 1.03, ('#d8c8ae', '#cbbb9f')[int(g.integers(2))], YAW)
    lvl = lambda u, v: float(land.level(u, v)) - land.BASE; top = lambda v, a=0: float(land.foot(v)) + (float(land.crest(v)) - land.BASE) / land.SLOPE + a
    k = (7., 14., 30.)[far]; n = int((float(land.foot(0)) - 9) / k)      # the paved way from the finish to the steps, a low kerb on both sides
    for i in range(n):
        for v in np.arange(-3.75, 3.8, (2.5, 3.75, 7.5)[far]): x, z = at(9 + (i + .5) * k, v if far < 2 else 0); stone.box(x, -1.2, z, (2.4, 3.65, 7.4)[far], 1.44 + .03 * g.random(), k * .98, STONE[int(g.integers(3))], YAW)
        for v in (-5.3, 5.3): x, z = at(9 + (i + .5) * k, v); stone.box(x, -1.2, z, .5, 1.72, k * .98, '#b8a68e', YAW)
    for i in range(6):      # the temple's six great stones, rose-coloured, thin fillets between them
        v = -10 + i * 4.9; x, z = at(top(18, 9), v); y = lvl(top(18, 9), v); stone.box(x, y - 3, z, 4.2, 10.6 + .5 * math.sin(i * 2.1), 1.9, ('#c79f88', '#bd937d', '#cfab95')[i % 3], YAW + math.pi * 0); i < 5 and stone.box(*(lambda q: (q[0], y - 3, q[1]))(at(top(18, 9), v + 2.45)), .55, 9.8, 1.5, '#a88872', YAW)
    for v, da, w, d, roof in ((-26, 11, 9, 6.5, True), (-27, 23, 10, 6.5, False), (27, 10, 11, 7, True), (41, 12, 10, 6.5, False), (28, 25, 12, 7, False), (46, 27, 10, 7, True), (3, 25, 13, 7.5, False), (-13, 27, 9, 6.5, True)): x, z = at(top(v, da), v); I.house(soft, stone, x, z, lvl(top(v, da), v), w, d, math.atan2(-land.D[0], -land.D[1]) + math.pi, g, max(far, 1), roof, h=3.6, pitch=.8, deep=6, wear=.15)
    for v, a in ((-40, 3), (52, 4)):      # the temple's outer wall, along the crest
        P = [at(top(q, a), q) for q in np.arange(v, v + 26, 5.)]; [I.wallpiece(stone, p, q, H(*p) - 5, H(*p) + 3.4, 1.2, STONE[1], g) for p, q in zip(P, P[1:])]
    for row, (v0, up) in enumerate(((97, 34), (103, 52), (111, 71))):      # storehouses on the steep side, three rows of them, thatched
        for i in range(4): v = v0 + i * 13.5; u = float(land.foot(v)) + up / land.SLOPE + i * 1.2; x, z = at(u, v); y = float(land.hill(u, v)) - land.BASE + 2.6; I.house(soft, stone, x, z, y, 11, 7.4, math.atan2(-land.D[0], -land.D[1]) + math.pi, g, max(far, 1), True, h=5.6, pitch=.92, doors=3, deep=14); [stone.box(*(lambda q: (q[0], y + .5, q[1]))(at(u - 3.62, v + d)), 1.25, 2.7, .5, '#2c2521', YAW) for d in (-3.3, 0, 3.3)]; stone.box(*(lambda q: (q[0], y - 7, q[1]))(at(u - 4.6, v)), 13.4, 7.0, 2.2, STONE[1], YAW)      # (each on a stone step of its own, or the slope swallowed them)
    return soft, stone, lawn


def ribbons(far):
    """woven cloth hung over the walls, one under the other, so that bands of colour run down the whole hill"""
    m = M(4); C = (('#c8242e', '#f0b429', '#7a1f4a'), ('#e8a21f', '#c8242e', '#1f8a86'), ('#b3205e', '#f3c94a', '#2b5fa8'), ('#1f8a86', '#f0b429', '#c8242e'))
    for j, v in enumerate((-60, -19, 19, 62)):
        for k in range(1, 18):
            if land.BASE + k * land.STEP > float(land.crest(v)) - .5 or k % 2 == 0 or k == 15: continue
            a, b, c = C[j % 4]; n = 7 if far == 0 else 5 if far == 1 else 3; w = 1.9
            for s in range(n):      # upright stripes, a border at the foot
                v0, v1 = v - w + 2 * w * s / n, v - w + 2 * w * (s + 1) / n; col = (a, b, a, c, a, b, a)[s] if n == 7 else (a, b, c, b, a)[s] if n == 5 else (a, b, a)[s]; e = .75
                p, q = at(front(k, v0) - e, v0), at(front(k, v1) - e, v1); y1, y0 = k * land.STEP + .2, k * land.STEP - 3.5; m.quad((p[0], y0, p[1]), (p[0], y1, p[1]), (q[0], y1, q[1]), (q[0], y0, q[1]), rgb(col), both=True); r, t = at(front(k, v0) + .5, v0), at(front(k, v1) + .5, v1); m.quad((p[0], y1, p[1]), (r[0], y1 + .05, r[1]), (t[0], y1 + .05, t[1]), (q[0], y1, q[1]), rgb(col), both=True)
    return m


# ---------------------------------------------------------------- flights beside the road
def middle(name): a, b, sd, off, k, st, top = land.FLIGHTS[name]; return way.plan((a + b) / 2, sd * (off + top / k * .4)), way.ele((a + b) / 2)


def flight(name):
    st = land.FLIGHTS[name][5]; mid, y0 = middle(name); f = lambda x, z: land.flight(name, np.asarray(x) + mid[0], np.asarray(z) + mid[1]); return mid, y0, (lambda x, z: f(x, z)[0] - y0), shape(lambda x, z: f(x, z)[1], (-330, -330, 330, 330), 2.), st


SALTW = ('#bd9470', '#b58b66', '#c49d79', '#b99070', '#c8a482')      # (mud walls under a brim of salt: all white they read as a stadium's seats)
SALT = ('#fbf7ee', '#f4ead9', '#fdfbf6', '#ecd9c0', '#f7efe2', '#e2c3a4', '#fbf8f1', '#d9b48f', '#cfd8d2')


def salt(far):
    """thousands of shallow pans, one spring's water: white crust, cream, rose-brown brine, each behind its low mud wall"""
    mid, y0, h, reg, st = flight('sal'); m = M(7); g = np.random.default_rng(8); lawn, wall = M(5), M(6); T = I.terraces(lawn, M(0), h, reg, 0., st, max(far, 1), 9, cols=('#f7f0e4', '#e6d3b8', '#fffaf0', '#d6b790', '#fbf5ea', '#efe2cd'), green=('#d8bd98', '#c9a67e'), grid=(1.5, 2.2, 4.)[far], drop=.9, cell=None)
    dress(M(1), wall, T, st, g, far, 0, SALTW, (9., 15., 26.))
    for q in (lawn, wall): m.add(np.array(q.V), np.array(q.N), np.array(q.C), q.I)
    c = (10., 19., 40.)[far]; ca, sa = math.cos(.5), math.sin(.5)
    for p, y in T:
        q0 = shapely.affinity.rotate(p, -.5, origin=(0, 0), use_radians=True).buffer(-.32); x0, z0, x1, z1 = q0.bounds if not q0.is_empty else (0, 0, 0, 0)
        for i in range(int(x0 // c), int(x1 // c) + 1):
            j_ = g.uniform(-.2, .2) * c
            for j in range(int(z0 // c), int(z1 // c) + 1):
                for s in I.polys(q0.intersection(box(i * c + .22, j * c + j_ + .22, (i + 1) * c - .22, (j + 1) * c + j_ - .22))):
                    col = rgb(SALT[min(len(SALT) - 1, int(abs(g.normal(0, 3.1))))]); s = shapely.affinity.rotate(s.simplify(.3), .5, origin=(0, 0), use_radians=True)
                    for t in shapely.constrained_delaunay_triangles(s).geoms:
                        v = np.array(t.exterior.coords)[:3]; v = v[::-1] if (v[1][0] - v[0][0]) * (v[2][1] - v[0][1]) - (v[1][1] - v[0][1]) * (v[2][0] - v[0][0]) > 0 else v; m.add([(a, y + .10, b) for a, b in v], [(0, 1, 0)] * 3, np.array([col] * 3), [0, 1, 2])
    return m


def steps(name, far):
    mid, y0, h, reg, st = flight(name); lawn, stone = M(5), M(6); dress(lawn, stone, I.terraces(lawn, M(0), h, reg, 0., st, far, 9, cols=STONE, green=GREEN, grid=(1., 1.5, 3.)[far], drop=1.2), st, np.random.default_rng(3), far); return stone, lawn


def beds():
    out = []; q = I.beds(REG(), H, 0., land.STEP, lambda x, z: 0, 1, inset=1.3)
    for x, z, y, yaw, _ in q:
        k = int(round(y / land.STEP)); u, v = land.uv(x + MID[0], z + MID[1])
        if k < 1 or k in DANCE or k > 15 or min(abs(v - s) for s in STAIRS) < 5 or u - front(k, float(v)) > 3.6: continue
        out.append(['olla', round(x + MID[0], 2), round(z + MID[1], 2), round(land.BASE + y, 2), round(yaw), 'maiz']) if k % 4 == 2 else None
    for name in ('maizal', 'pachar'):
        mid, y0, h, reg, st = flight(name)
        for x, z, y, yaw, _ in I.beds(reg, h, 0., st, lambda x, z: float(way.near(x + mid[0], z + mid[1])[0]), 38, inset=1.3): out.append([name, round(x + mid[0], 2), round(z + mid[1], 2), round(y0 + y, 2), round(yaw), ('maiz', 'maiz', 'quinua', 'kiwicha', 'maiz', 'papa')[int(round(y / st)) % 6]])
    return out


def dancers():
    """where everyone stands at the festival: rows on six of the great steps, two rings in the square → [x, z, y, facing, row, colour]"""
    out = []; g = np.random.default_rng(5); face = math.atan2(-land.D[0], -land.D[1])
    for k in DANCE:
        for line in range(2 if k < 7 else 1):
            v = land.LEFT + 5
            while v < land.RIGHT - 4:
                if land.BASE + k * land.STEP < float(land.crest(v)) - 3 and min(abs(v - s) for s in STAIRS) > 3.4: x, z = land.xz(front(k, v) + 1.5 + 1.5 * line, v + .6 * line); out.append([float(x), float(z), land.BASE + k * land.STEP + .02, face, k, DANCE.index(k) % 3])
                v += 1.25
    for v0 in (-30, 30):      # two sets of rings on the grass, and a guard of honour along the paved way
        for r, n, c in ((5, 14, 2), (9.5, 26, 0), (14, 38, 1)):
            for i in range(n): a = 2 * math.pi * i / n; x, z = land.xz(66 + r * math.cos(a), v0 + r * math.sin(a)); out.append([float(x), float(z), None, math.pi / 2 - a + land.AZ, 100, c])
    for u in np.arange(20, 100, 1.9):
        for s in (-1, 1):
            for q in (0, 1): x, z = land.xz(u + .9 * q, s * (7.2 + 1.7 * q)); out.append([float(x), float(z), None, face, 101, q])
    return out


if __name__ == '__main__':
    A = {}
    for l, tail in enumerate(('', '-lod1', '-lod2')):
        a, b, c = olla(l); A['vs_olla' + tail] = pack(a); A['vs_olla_ashlar' + tail] = pack(b); A['vs_olla_cesped' + tail] = pack(c); A['vs_mantas' + tail] = pack(ribbons(l)); A['vs_sal' + tail] = pack(salt(l))
        for n in ('maizal', 'pachar'): b, c = steps(n, l); A[f'vs_{n}_ashlar{tail}'] = pack(b); A[f'vs_{n}_cesped{tail}'] = pack(c)
        for k in I.CROPS: A[f'vs_{k}{tail}'] = pack(I.crop(k, l))
    B = beds(); D = dancers(); json.dump(B, open(os.path.join(HERE, 'beds.json'), 'w'), separators=(',', ':')); la, lo = way.latlon(*[a + 0 for a in MID]); json.dump({'at': [la, lo], 'yM': land.BASE, 'd': [[round(a - MID[0], 2), round((land.BASE if b is None else b) - land.BASE, 2), round(c - MID[1], 2), round(e, 3), k, q] for a, c, b, e, k, q in D]}, open(os.path.join(way.ROOT, 'models/vallesagrado/dancers.json'), 'w'), separators=(',', ':'))
    p = os.path.join(way.ROOT, 'models/vallesagrado/city.json'); json.dump({'format': json.load(open(os.path.join(way.ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Valle Sagrado: Ollantaytambo, the salt pans, the terraces — tools/vallesagrado/city.py on tools/inca', 'assets': {k: I.slim(v, 4) for k, v in A.items()}}, open(p, 'w'), separators=(',', ':'))
    import gzip; print(len(B), 'strips', len(D), 'dancers', len(gzip.compress(open(p, 'rb').read(), mtime=0)) // 1024, 'kB zipped', {k: v['triangles'] for k, v in A.items()})

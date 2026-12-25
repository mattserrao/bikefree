#!/usr/bin/env python3
"""The citadel, built on land.py's surface with the Inca parts (tools/inca): farming terraces round the road's last bend, the plaza between two quarters of gabled houses, the round temple, the three windows, the sun stone's stepped hill,
storehouses beside the road, the guardian's house over it all, the gate. Three levels each; stone apart from lawn and thatch.
  python3 tools/machupicchu/city.py      → models/machupicchu/city.json"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'falls'))
import inca as I, shapely
from inca import M
from kit import pack, SCALE
from machupicchu import land, way
from shapely.geometry import LineString, Polygon, box, Point
BASE = land.PLAZA; H = lambda x, z: land.top(x, -np.asarray(z)) - BASE; LV = lambda x, z: float(land.level(x, -z)) - BASE
RD = LineString(np.c_[land.RE, -land.RN]); k0 = int(np.argmin(np.abs(land.RM - 8552))); RL = np.c_[land.RE, -land.RN][k0:]; ENDX, ENDZ, ENDY = float(RL[-1][0]), float(RL[-1][1]), float(land.RY[-1]) - BASE
LEFTM, RIGHTM, PAST, WIDE = 6.7, 9.0, 7.0, 12.0


def offset(P, d):      # + right of the way it runs
    t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]; return P + np.c_[-t[:, 1], t[:, 0]] * d


def corridor(): L, R = offset(RL, -LEFTM), offset(RL, RIGHTM); return Polygon(np.r_[L, R[::-1]]).buffer(0)
def platform(): return box(ENDX - WIDE, ENDZ - PAST - 4, ENDX + WIDE, ENDZ + 7)


def region():
    import contourpy; e, n = np.arange(-190, 215, 1.), np.arange(-330, 450, 1.); B = land.built(*np.meshgrid(e, n)); P, O = contourpy.contour_generator(e, -n, B, fill_type='OuterOffset').filled(.5, 9); q = [Polygon(p[o[0]:o[1]], [p[a:b] for a, b in zip(o[1:], o[2:])]).buffer(0) for p, o in zip(P, O)]
    r = shapely.unary_union([p for p in q if p.area > 400]).buffer(-2).buffer(2); road = Polygon(np.r_[offset(np.c_[land.RE, -land.RN], -LEFTM), offset(np.c_[land.RE, -land.RN], RIGHTM)[::-1]]).buffer(0)
    return r.difference(road).difference(platform()).buffer(0)


REG = region(); PIECES = {'farm': (box(-90, 20, 230, 330), (95, 150)), 'south': (box(-200, -185, 200, 20), (0, -90)), 'north': (box(-200, -460, 200, -185), (0, -300))}      # name: (its part of the plan, its own middle)


def fits(x, z, w, d, yaw):
    c, s = abs(math.cos(yaw)), abs(math.sin(yaw)); q = box(x - (w * c + d * s) / 2, z - (w * s + d * c) / 2, x + (w * c + d * s) / 2, z + (w * s + d * c) / 2); return q


def rows():
    """where the houses stand: (x, z, floor, w, d, yaw, roofed)"""
    g = np.random.default_rng(12); out, used = [], []
    def put(x, z, w, d, yaw, roof):
        q = fits(x, z, w, d, yaw)
        if not REG.buffer(-3).contains(q) or any(q.buffer(1.1).intersects(o) for o in used): return
        c = [LV(a, b) for a, b in q.exterior.coords[:4]] + [LV(x, z)]
        if max(c) - min(c) > 6.5: return
        used.append(q); out.append((x, z, sorted(c)[2], w, d, yaw, roof))
    used += [Point(-60, -118).buffer(13), box(-88, -246, -44, -206), Point(-90, -262).buffer(24), Point(8, -232).buffer(4)]
    axis = lambda n: 4 - .05 * (n - 60); pw = lambda n: 21 + 4 * math.sin(n / 38.) - 9 * float(land.S(300, 380, n)) - 8 * float(land.S(110, 60, n))
    for sd, offs in ((-1, (9, 21, 34, 47, 61, 74)), (1, (8, 20, 33, 46, 60, 73))):
        for j, o in enumerate(offs):
            n = 70 + (j % 2) * 5 + (8 if sd > 0 else 0); k = 0
            while n < 404:
                w = 8.2 + 3.4 * g.random(); d = 5.6 + 1.5 * g.random(); k += 1
                if k % 5 == 0: n += 6; continue      # (a lane, steps in it)
                if g.random() < .9: put(axis(n) + sd * (pw(n) + o), -(n + w / 2), w, d, (-1 if sd < 0 else 1) * math.pi / 2 + (g.random() - .5) * .10, g.random() < (.80 if j < 2 else .62))
                n += w + 1.4 + (2.5 if g.random() < .2 else 0)
    return out


def stairway(stone, P, w, g, far, step=.62):
    P = np.array(LineString(P).segmentize((step, 1.8, 6)[far]).coords)
    for a, b in zip(P[:-1], P[1:]): c = (a + b) / 2; y = float(H(*c)); L = math.hypot(*(b - a)); stone.box(c[0], y - 4.2, c[1], w, 4.55, L * 1.02, (I.GRANITEL, '#bfb5a2')[int(g.integers(2))], math.atan2(b[0] - a[0], b[1] - a[1]))


def tree(soft, x, y, z, r, far):      # the lone tree on the plaza
    soft.rod((x, y - .5, z), (x + .2, y + r * 1.1, z), .32, .2, 7, '#6b5a45')
    for k in range(9 if far < 2 else 3): a = k * 2.4; d = r * .55 * math.sqrt((k + .3) / 9); soft.ball(x + math.cos(a) * d, y + r * (1.45 + .22 * ((k * 5) % 4) / 2), z + math.sin(a) * d, r * (.62 - .03 * k), ('#4c6b2b', '#5a7a33', '#436026')[k % 3], (12, 8, 6)[far], sy=.8)


def windows(stone, x, z, y, L, h, yaw, g, far, n=3):      # the temple of the three windows: great blocks, trapezoid openings
    ca, sa = math.cos(yaw), math.sin(yaw); T = lambda a: (x + a * ca, z - a * sa); q = -L / 2; s = 1.25
    for k in range(n): c = -L / 2 + L * (k + 1) / (n + 1); I.wallpiece(stone, T(q), T(c - s / 2), y - 4, y + h, 1.1, I.GRANITEL, g); I.wallpiece(stone, T(c - s / 2), T(c + s / 2), y - 4, y + 1.3, 1.1, '#c4bba8', g); I.wallpiece(stone, T(c - s / 2), T(c + s / 2), y + 2.9, y + h, 1.1, '#c4bba8', g); q = c + s / 2
    I.wallpiece(stone, T(q), T(L / 2), y - 4, y + h, 1.1, I.GRANITEL, g)


def piece(name, far):
    part, (ox, oz) = PIECES[name]; soft, stone, lawn = M(1), M(2), M(3); g = np.random.default_rng(31); R = REG.intersection(part)
    I.terraces(lawn, stone, H, R, 0., land.STEP, far, 5, grid=(1., 1.5, 3.)[far], skip=None)
    for (x, z, y, w, d, yaw, roof) in HOUSES:
        if part.contains(Point(x, z)): I.house(soft, stone, x, z, y, w, d, yaw, g, far, roof, h=3.1, pitch=.66, deep=5, floor=far < 2, wear=.12)
    if name == 'farm':
        P = way.M; at = lambda m, r: tuple(offset(np.c_[land.RE, -land.RN], r)[int(np.argmin(np.abs(land.RM - m)))])
        for m, r in ((8612, -13.5), (8624, -13.5), (8636, -13.5), (8650, -13.8), (8664, -14)):      # the storehouses, shoulder to shoulder over the road
            x, z = at(m, r); i = int(np.argmin(np.abs(land.RM - m))); yaw = math.atan2(-(land.RN[i + 3] - land.RN[i - 3]) * -1, land.RE[i + 3] - land.RE[i - 3]) ; I.qolqa(soft, stone, x, z, LV(x, z), yaw + math.pi, g, far, 8.6, 6)
        x, z = 4, 268; I.house(soft, stone, x, z, LV(x, z) + .1, 9.5, 6.4, 0, g, far, True, h=3.2, pitch=1.1, doors=3, deep=5)      # the guardian's house
        stairway(stone, [(31, 140), (25, 170), (17, 205), (9, 240), (5, 258)], 2.6, g, far)
        # the wall on the open side of the road, and the shelf's end
        Q = np.array(LineString(offset(RL, RIGHTM)).segmentize(4).coords); r_ = land.road(Q[:, 0], -Q[:, 1])[3] - BASE; s = (1, 2, 5)[far]
        for i in range(0, len(Q) - s, s): I.wallpiece(stone, tuple(Q[i]), tuple(Q[i + s]), (r_[i] - 6.5, r_[i + s] - 6.5), (r_[i] + .22, r_[i + s] + .22), .7, I.GRANITE, g)
        p = platform(); I.flat(stone, p, ENDY + .11, ('#a39c8d', '#938c7e'), 3, 4 if far < 2 else None); a, b, c, d = p.bounds
        for A, B in (((a, d), (a, b)), ((a, b), (c, b)), ((c, b), (c, d))): I.wallpiece(stone, A, B, ENDY - 14, ENDY + .42, .7, I.GRANITEL, g)
        for A, B in (((c, d), (ENDX + RIGHTM, d)), ((ENDX - LEFTM, d), (a, d))): I.wallpiece(stone, A, B, ENDY - 14, ENDY - .05, .5, I.GRANITEL, g)
    if name == 'south':
        I.tower(stone, -60, -118, LV(-60, -118), 5.6, 5.4, g, far, 1.2, yaw=-math.pi / 2, deep=6); I.wallpiece(stone, (-68, -111), (-68, -127), LV(-66, -118) - 4, LV(-66, -118) + 4.2, 1, I.GRANITEL, g)
        for n in (92, 140): stairway(stone, [(-24, -n), (-48, -n), (-74, -n)], 2.2, g, far)
    if name == 'north':
        tree(soft, 6, LV(6, -232), -232, 3.4, far); y = LV(-60, -226); windows(stone, -62, -224, y, 17, 4.6, -math.pi / 2, g, far); I.wallpiece(stone, (-62, -215.5), (-74, -215.5), y - 4, y + 4.4, 1.1, I.GRANITEL, g); I.wallpiece(stone, (-62, -232.5), (-74, -232.5), y - 4, y + 4.4, 1.1, I.GRANITEL, g)
        x, z = -90, -262; y = LV(x, z); stone.box(x, y - 1, z, 5.4, 1.7, 4.2, I.GRANITEL, .3); stone.box(x + .3, y + .7, z, 3.4, .7, 2.6, '#c4bba8', .3); stone.box(x + .4, y + 1.4, z, 1.1, 2.3, .95, I.GRANITEL, .3)
        stairway(stone, [(-34, -262), (-52, -262), (-72, -262), (-86, -262)], 2.6, g, far); stairway(stone, [(-24, -330), (-50, -332), (-72, -334)], 2.2, g, far); stairway(stone, [(34, -262), (52, -262), (78, -262)], 2.2, g, far)
    for m in (soft, stone, lawn): m.V = [np.round((np.array(v) - (ox, 0, oz)) * 12.5) / 12.5 for v in m.V]; m.C = [np.round(np.array(c) / 5) * 5 for c in m.C]
    return soft, stone, lawn


HOUSES = rows()


def beds():      # the strips of crops beside the road, for hero.py
    q = [fits(x, z, w + 2, d + 2, yaw) for x, z, y, w, d, yaw, r in HOUSES]; near = lambda x, z: float(land.road(x, -z)[0]) if land.road(x, -z)[1] > 8560 and -z < -ENDZ - 4 else 99
    return [b for b in I.beds(REG.intersection(PIECES['farm'][0]), H, 0., land.STEP, near, 25) if not any(h.contains(Point(b[0], b[1])) for h in q) and Point(b[0], b[1]).distance(Point(31, 140)) > 5]


def pasto(far):      # what the llamas leave: a few tufts, small flowers between them
    m = M(6); g = np.random.default_rng(6)
    for i in range((9, 6, 3)[far]):
        a = i * 2.4; r = 1.5 * math.sqrt((i + .3) / 9); x, z = math.cos(a) * r, math.sin(a) * r; h = .30 + .28 * g.random(); w = (.035, .06, .12)[far]
        for j in range((7, 4, 2)[far]): b = j * 2.4 + i; dx, dz = math.cos(b), math.sin(b); m.quad((x - dz * w, 0, z + dx * w), (x + dz * w, 0, z - dx * w), (x + dx * h * .6 + dz * .008, h, z + dz * h * .6 - dx * .008), (x + dx * h * .6 - dz * .008, h, z + dz * h * .6 + dx * .008), ('#7d8a45', '#8f9450', '#67783a')[(i + j) % 3], both=True)
        if i % 3 == 0 and far < 2: m.ball(x + .2, .22, z, .05, ('#f2ead2', '#e8c23a')[i % 2], 4)
    return m


def portal(far): soft, stone = M(1), M(2); I.gateway(stone, soft, np.random.default_rng(4), far, foot=9.4, h=6.6, wing=6.5, thick=2.4); return stone


if __name__ == '__main__':
    A = {}
    for l, tail in enumerate(('', '-lod1', '-lod2')):
        for n in PIECES:
            if n == 'north' and l == 0: continue      # (nobody comes closer than its middle level)
            a, b, c = piece(n, l); t0 = tail; tail = '' if n == 'north' and l == 1 else tail; A[f'mp_{n}{tail}'] = pack(a); A[f'mp_{n}_ashlar{tail}'] = pack(b); A[f'mp_{n}_cesped{tail}'] = pack(c); tail = t0
        A['mp_puerta_ashlar' + tail] = pack(portal(l))
        A[f'mp_pasto{tail}'] = pack(pasto(l))
        for k in I.CROPS: A[f'mp_{k}{tail}'] = pack(I.crop(k, l))
    json.dump([[round(v, 2) if not isinstance(v, str) else v for v in b] for b in beds()], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beds.json'), 'w'), separators=(',', ':'))
    p = os.path.join(way.ROOT, 'models/machupicchu/city.json'); json.dump({'format': json.load(open(os.path.join(way.ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Machu Picchu: the citadel — tools/machupicchu/city.py on tools/inca', 'assets': {k: I.slim(v, 4 if k[3:8] in ('farm_', 'north', 'south') else 1) for k, v in A.items()}}, open(p, 'w'), separators=(',', ':'))
    import gzip; print(len(HOUSES), 'houses', len(gzip.compress(open(p, 'rb').read(), mtime=0)) // 1024, 'kB zipped', {k: v['triangles'] for k, v in A.items()})

#!/usr/bin/env python3
"""[hardknott treatment, 25 Dec 2026] What only this ride has, as placed models: the Scafells (scafell.py) and the Roman fort. What any British road could use is in tools/britain/kit.py.
  python3 tools/hardknott/kit.py [name …]      after ground.py      → models/hardknott/hardknott.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import M, SCALE, pack, lump, hue, mix, rgb, hexed, R01
from hardknott import ground, scafell, way
OUT = os.path.join(ROOT, 'models/hardknott/hardknott.json')
WALL, WALLD, COPE, LICHEN, TURF, TURFD, GRAVEL = '#62645a', '#3f4442', '#6f726a', '#7d7c5c', '#5f7436', '#7c8048', '#8f8a7c'


def packed(V, N, C):
    import base64; b = lambda a: base64.b64encode(a.tobytes()).decode(); return {'position': b(np.round(V * SCALE).astype('<i2')), 'normal': b(np.round(N * 127).astype('i1')), 'color': b(np.clip(C, 0, 255).astype('u1')), 'triangles': len(V) // 3}


def scafells():
    from citylib.grid_edit import Grid; from scipy.ndimage import map_coordinates
    G = Grid(ground.PATH); assert ground.NOTE in G.H['provenance'].get('edits', []), 'shape the ground first'; A = ground.full(G); H = G.H; ny, nx = A.shape
    def land(x, z): return map_coordinates(A, [(H['north'] - (way.LA - z / way.K)) / (H['north'] - H['south']) * (ny - 1), (way.LO + x / way.KX - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')
    eyes = np.array([(way.plan(m)[0], way.ele(m) + 12, way.plan(m)[1]) for m in range(15600, 24200, 300)]); return packed(*scafell.model(land, eyes))


# ---------------------------------------------------------------------------------------------------------------- the fort
def course(m, a, b, h, w, far, seed, y=0., rough=.17, cope=True):
    """a drystone wall from a to b (x, z), h high, w thick: courses of long and short stones on both faces, a ragged top"""
    a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); u = (b - a) / L; n = np.array([-u[1], u[0]]); R = np.random.default_rng(seed); at = lambda s, o, hh: (a[0] + u[0] * s + n[0] * o, y + hh, a[1] + u[1] * s + n[1] * o)
    step = 1.7 if far == 0 else 2.8 if far == 1 else 12.; k = max(1, round(L / step)); T = h * (1 + rough * np.clip(R.normal(size=k + 1) - .5 * (R.random(k + 1) < .12) * 3, -3.4, .9)); s = np.linspace(0, L, k + 1); low = y - 1.6
    for i in range(k):
        for o in (-w / 2, w / 2):
            bb = .92 if o < 0 else 1.08; rows = (max(2, int(h / .42)) if far == 0 else max(1, round(h / 1.1)) if far == 1 else 1)
            for j in range(rows):
                y0, y1 = -3.0 if j == 0 else T[i] * j / rows, T[i] * (j + 1) / rows; z1 = T[i + 1] * (j + 1) / rows; z0 = -3.0 if j == 0 else T[i + 1] * j / rows; mid = s[i] + (s[i + 1] - s[i]) * (.5 if (j % 2) else .32 + .36 * R.random())
                for p, q in ((s[i], mid), (mid, s[i + 1])) if far == 0 else ((s[i], s[i + 1]),):
                    f = lambda t, lo, hi: lo + (hi - lo) * (t - s[i]) / (s[i + 1] - s[i]); d = R.uniform(-.045, .045) if far == 0 else 0; oo = o + np.sign(o) * d; c = hue(hue(WALL, WALLD, R.random()), LICHEN, max(0, R.random() - .72) * 1.4); P = [at(p, oo, f(p, y0, z0)), at(q, oo, f(q, y0, z0)), at(q, oo, f(q, y1, z1)), at(p, oo, f(p, y1, z1))]; m.quad(*(P if o > 0 else P[::-1]), c)
        m.quad(at(s[i], w / 2 + .03, T[i]), at(s[i + 1], w / 2 + .03, T[i + 1]), at(s[i + 1], -w / 2 - .03, T[i + 1]), at(s[i], -w / 2 - .03, T[i]), hue(COPE, TURF, .35 * R.random()))
        if cope and far == 0:
            for _ in range(1 if h > 2 else 0): q = R.uniform(s[i], s[i + 1]); p = at(q, R.uniform(-w * .3, w * .3), T[min(k, i + 1)] * .5 + T[i] * .5); lump(m, p, (R.uniform(.24, .46), R.uniform(.12, .26), R.uniform(.22, .4)), int(R.integers(999)), 5, hue(COPE, WALLD, R.random()), None, .12)
    for q, o in ((0, -1), (L, 1)): m.quad(at(q, -w / 2 * o, -3.0), at(q, w / 2 * o, -3.0), at(q, w / 2 * o, T[0 if q == 0 else -1]), at(q, -w / 2 * o, T[0 if q == 0 else -1]), WALL, both=True)


def fort(far):
    """The fort of the Hardknott, larger than its ruin: a square with rounded corners, four gates, the angle towers, the headquarters, two granaries and the commander's house as low walls in the turf. Front −z looks at the road."""
    m = M(12); H = ground.FORT['half'] - 2.; R0 = 15.; up = ground.FORT['tip']; G = 5.2      # (half its side, its corners' radius, how it tips, half a gate)
    def flat(z): return up * (z + ground.FORT['half'])      # (z grows away from the road)
    def wall(a, b, h, w, seed, **o):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / 14)); P = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
        for i, (p, q) in enumerate(zip(P, P[1:])): course(m, p, q, h, w, far, seed * 37 + i, y=flat((p[1] + q[1]) / 2), **o)
    for k in range(4):      # one side at a time, turned round the middle
        c, s = round(math.cos(k * math.pi / 2)), round(math.sin(k * math.pi / 2)); T = lambda x, z: (x * c - z * s, x * s + z * c); h = 4.3 if k == 0 else 3.6
        wall(T(-H + R0, -H), T(-G, -H), h, 1.9, 1 + k); wall(T(G, -H), T(H - R0, -H), h, 1.9, 11 + k)
        n = (6, 3, 2)[far]
        for i in range(n): a0, a1 = (-math.pi / 2 + math.pi / 2 * (i + q) / n for q in (0, 1)); wall(T(H - R0 + R0 * math.cos(a0), -H + R0 + R0 * math.sin(a0)), T(H - R0 + R0 * math.cos(a1), -H + R0 + R0 * math.sin(a1)), h, 1.9, 21 + k * 7 + i, rough=.05)
        for sd in (-1, 1):      # the gate's towers: two stout piers of dressed stone, standing a little higher
            x, z = T(sd * (G + 1.3), -H + .6); y = flat(z); rough_ = .5 + .5 * R01(k * 2 + sd); m.box(x, y - 1.5, z, 3.6, 1.5 + h + rough_, 3.6, WALL); m.box(x + .5, y + h + rough_, z - .4, 2.4, .45, 2.6, COPE)
            if far == 0:
                for j in range(1, 9): m.box(x, y + h * j / 9 - .02, z, 3.64, .05, 3.64, WALLD)
        x, z = T(H - 9.5, -H + 9.5); wall((x - 3, z - 3), (x + 3, z - 3), 1.5, .9, 60 + k, cope=False); wall((x + 3, z - 3), (x + 3, z + 3), 1.5, .9, 64 + k, cope=False); wall((x + 3, z + 3), (x - 3, z + 3), 1.5, .9, 68 + k, cope=False); wall((x - 3, z + 3), (x - 3, z - 3), 1.5, .9, 72 + k, cope=False)
    room = lambda x0, z0, x1, z1, h, sd: [wall(a, b, h, 1.0, sd + i, cope=far == 0) for i, (a, b) in enumerate((((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))))]
    room(-14, -14, 14, 16, 1.5, 100); wall((-14, 4), (14, 4), 1.2, .9, 110); wall((-5, 4), (-5, 16), 1.2, .9, 112); wall((5, 4), (5, 16), 1.2, .9, 114)      # headquarters: a yard and three rooms
    for x in (24, 38): room(x, -15, x + 9, 15, 1.7, 120 + x)      # the granaries, with their buttresses
    if far < 2:
        for x in (24, 38):
            for z in range(-12, 14, 6): [m.box(x + (-.9 if sd < 0 else 9.9), flat(z) - 1, z, 1.1, 2.4, 1.0, WALLD) for sd in (-1, 1)]
    room(-44, -14, -26, 14, 1.3, 140); wall((-44, 0), (-32, 0), 1.1, .9, 150)      # the commander's house
    for a, b, c, d in ((-3, -H - 7, 3, -14.8), (-3, 16.8, 3, H + 4), (-H - 4, -21.5, H + 4, -16.8)):      # gravel ways between the gates, laid in short lengths on the turf
        L = max(c - a, d - b); n = max(1, int(L / 9)); al = (d - b) > (c - a)
        for i in range(n): p, q = i / n, (i + 1) / n; X0, Z0, X1, Z1 = (a, b + (d - b) * p, c, b + (d - b) * q) if al else (a + (c - a) * p, b, a + (c - a) * q, d); y = .16; m.quad((X0, flat(Z1) + y, Z1), (X1, flat(Z1) + y, Z1), (X1, flat(Z0) + y, Z0), (X0, flat(Z0) + y, Z0), hue(GRAVEL, TURF, .15 + .3 * R01(i)))
    return m


KIT = {}      # (the ruined fort of the first round stood here as 'hk_fort_arches': kit2.py has it whole)


def main():
    from linncove.kit import pack
    only = sys.argv[1:]; A = json.load(open(OUT))['assets'] if only and os.path.exists(OUT) else {}
    if not only or 'scafell' in only: A['hk_scafells'] = scafells()
    for n, f in KIT.items():
        if only and n not in only: continue
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[n + tail] = pack(f(l))
    os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Hardknott: the Scafells and the Roman fort — tools/hardknott/kit.py', 'assets': A}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    import gzip; print({k: v['triangles'] for k, v in A.items()}, os.path.getsize(OUT) // 1024, 'KB,', len(gzip.compress(open(OUT, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()

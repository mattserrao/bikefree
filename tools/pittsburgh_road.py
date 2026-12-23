#!/usr/bin/env python3
"""[pittsburgh, 21 Dec 2026] The Christmas lap as a road: tools/sources/drive-pittsburgh.json → routes/parks/pghchristmas.gpx.

Owner, 21 Dec: "Option C. Ensure the route goes through the Christmas market … ground-up build optimized for the route rather than a grid"; the line stands under the tree on
PPG Place's plaza, 60 m after the GPX's first point.   python3 tools/pittsburgh_road.py        streets(): the metre each street begins at"""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(ROOT, *a)
TREE = (40.439830, -80.003312)                     # the great tree over the rink: the obelisk's place, 12 m to the west
LINE = (40.439714, -80.003027)                     # the line, beside it
KY = 111320; KX = KY * math.cos(math.radians(40.44)); xy = lambda la, lo: ((lo + 80) * KX, (la - 40.44) * KY)


def lap(step=10, src='drive-pittsburgh'):
    D = json.load(open(P(f'tools/sources/{src}.json'))); p = [(*xy(a, b), e) for a, b, e in D['points']]; n0 = len(p)
    def walk(q, n):
        r = q + [q[0]]; d = [0]
        for a, b in zip(r, r[1:]): d.append(d[-1] + math.dist(a[:2], b[:2]))
        out, j = [], 0
        for i in range(n):
            s = d[-1] * i / n
            while d[j + 1] < s: j += 1
            t = (s - d[j]) / max(1e-9, d[j + 1] - d[j]); out.append(tuple(r[j][k] + (r[j + 1][k] - r[j][k]) * t for k in range(3)))
        return out, d[-1], d
    fine, L, d = walk(p, round(L0 / 2) if (L0 := sum(math.dist(a[:2], b[:2]) for a, b in zip(p, p[1:] + p[:1]))) else 0); m = L / len(fine)
    def soft(q, w, ks):
        K = [math.exp(-.5 * (i / w) ** 2) for i in range(-3 * w, 3 * w + 1)]; s = sum(K); n = len(q)
        return [tuple(sum(K[i + 3 * w] * q[(j + i) % n][k] for i in range(-3 * w, 3 * w + 1)) / s if k in ks else q[j][k] for k in range(3)) for j in range(n)]
    fine = soft(soft(fine, round(7.5 / m), (0, 1)), round(30 / m), (2,))      # corners rounded to about 12 m, the height over 30 m
    x = xy(*LINE); i = min(range(len(fine)), key=lambda j: math.dist(fine[j][:2], x)); i = (i - round(60 / m)) % len(fine); s0 = i * m
    road, L2, _ = walk(fine[i:] + fine[:i], round(L / step)); road.append(road[0]); k = L2 / L
    at = lambda j: round(((d[j] - s0) % L) * k)
    return road, L2, [(n, at(j)) for n, j in D['streets']], [(at(a), at(b)) for a, b in D['decks']]


def streets(src='drive-pittsburgh'):
    """{street: [metres it begins at]} and the decks' [from, to]."""
    _, _, S, B = lap(src=src); out = {}
    for n, m in sorted(S, key=lambda q: q[1]): out.setdefault(n, []).append(m)
    return out, sorted(B)


def write(ID, name, desc, src, make=None):
    road, L, S, B = make() if make else lap(src=src); g = ''.join(f'<trkpt lat="{40.44 + b / KY:.6f}" lon="{-80 + a / KX:.6f}"><ele>{e:.1f}</ele></trkpt>\n' for a, b, e in road)
    open(P('routes/parks/' + ID + '.gpx'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">\n<metadata><name>' + name + '</name><desc>' + desc + ' Map data © OpenStreetMap contributors (ODbL); heights: AWS Terrain Tiles.</desc></metadata>\n' + f'<trk><name>{name}</name><trkseg>\n{g}</trkseg></trk>\n</gpx>\n')
    up = sum(max(0, b[2] - a[2]) for a, b in zip(road, road[1:])); gr = [(b[2] - a[2]) / 10 * 100 for a, b in zip(road, road[1:])]; print(f'{L:.0f} m, {len(road)} points, +{up:.0f} m, grade {min(gr):.1f} to {max(gr):.1f} %')
    for n, m in sorted(S, key=lambda q: q[1]): print(f'{m:6} {n}')
    print('decks', sorted(B)); n = len(road) - 1; T = []
    for i in range(n):      # tight corners
        a, b, c = road[(i - 1) % n], road[i], road[(i + 1) % n]; q = [math.dist(a[:2], b[:2]), math.dist(b[:2], c[:2]), math.dist(a[:2], c[:2])]; A = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2
        r = q[0] * q[1] * q[2] / (4 * A) if A > 1e-3 else 1e9
        if r < 13: T.append((i * 10, round(r, 1)))
    print('corners under 13 m', T)


if __name__ == '__main__':
    write('pghchristmas', 'Pittsburgh at Christmas', 'A lap of Pittsburgh.', 'drive-pittsburgh')

#!/usr/bin/env python3
"""[pittsburgh showcase, 22 Dec 2026] The Oakland lap as a road: tools/sources/drive-pghoakland.json (tools/pittsburgh_oakland_route.py) -> routes/parks/pghoakland.gpx, as the Christmas lap's is made
(pittsburgh_road.py). Each street's metre is read off the finished road, not scaled: rounding this lap's many corners takes 60 m off it."""
import json, math
import pittsburgh_road as R
SRC = 'drive-pghoakland'; TREE, LINE, KX, KY = R.TREE, R.LINE, R.KX, R.KY


def lap(step=10):
    road, L, S, B = R.lap(step, SRC); D = json.load(open(R.P(f'tools/sources/{SRC}.json'))); Q = [R.xy(a, b) for a, b, _ in D['points']]; n = len(road) - 1
    C = [0]      # metres as the app counts them: point to point, on a sphere of 6371 km
    for a, b in zip(road, road[1:]): C.append(C[-1] + math.dist(a[:2], b[:2]) * 111195 / R.KY)
    def fix(j, m):
        q, c, best = Q[j], round(m / L * n), None
        for i in range(c - 14, c + 15):
            i %= n; a, b = road[i], road[i + 1]; dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / max(1e-9, dx * dx + dy * dy))); e = math.hypot(a[0] + dx * t - q[0], a[1] + dy * t - q[1])
            if best is None or e < best[0]: best = (e, round(C[i] + t * (C[i + 1] - C[i])))
        return best[1]
    return road, C[-1], [(nm, fix(j, m)) for (nm, j), (_, m) in zip(D['streets'], S)], [(fix(i, a), fix(j, b)) for (i, j), (a, b) in zip(D['decks'], B)]


def streets():
    _, _, S, B = lap(); out = {}
    for n, m in sorted(S, key=lambda q: q[1]): out.setdefault(n, []).append(m)
    return out, sorted(B)


if __name__ == '__main__': R.write('pghoakland', 'Pittsburgh: Oakland', 'A lap of Pittsburgh over two of the Three Sisters, through Oakland and Phipps Conservatory and home along the South Side.', SRC, lap)

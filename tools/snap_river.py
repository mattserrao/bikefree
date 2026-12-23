#!/usr/bin/env python3
"""A mapped river laid in the lowest ground beside its line, a point every 15 m (scene "streams" path), so its water neither hangs over the land nor runs under it. [new regions 2, 22 Dec 2026]
    python3 tools/snap_river.py <route> <file.json> <key> [reachM 40] [keepRoadM 22]      after build_terrain_grid.py and relief.py; rewrites file[key]"""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
import relief
from region_kit import line

rid, F, key = sys.argv[1:4]; reach = float(sys.argv[4]) if len(sys.argv) > 4 else 40; keep = float(sys.argv[5]) if len(sys.argv) > 5 else 22
h, c, f = relief.unpack((relief.ROOT / f'routes/scenes/{rid}-terrain.grid.bin.gz').read_bytes()); C, N = h['coarse'], h['fine']; B = N['block']; k = lambda a: a.astype(np.float32) * h['scale'] + h['base']
co, fi = k(relief.undiff(c, C['nx'])), k(relief.undiff(f, B + 1).reshape(-1, B + 1, B + 1)); st = C['step']; ny, nx = N['ny'], N['nx']; H = ndimage.map_coordinates(co, np.meshgrid(np.minimum(np.arange(ny) / st, C['ny'] - 1), np.minimum(np.arange(nx) / st, C['nx'] - 1), indexing='ij'), order=1)
for q, b in enumerate(N['blocks']): j, i = b // N['bnx'] * B, b % N['bnx'] * B; t = fi[q][:ny - j, :nx - i]; H[j:j + t.shape[0], i:i + t.shape[1]] = t
mlat = 111320.; mlon = mlat * math.cos(math.radians((h['north'] + h['south']) / 2)); cell = (h['north'] - h['south']) * mlat / (ny - 1); xy = lambda p: ((p[1] - h['west']) * mlon, (h['north'] - p[0]) * mlat)
at = lambda x, y: float(ndimage.map_coordinates(H, [[y / cell], [x / cell]], order=1, mode='nearest')[0]); D = json.load(open(F)); raw = D.get(key + '/map') or D[key]; P = [xy(p) for p in raw]; R = np.array([xy(p) for p in line(rid)]); out = []
for (a, b), (d, e) in zip(P, P[1:]):
    L = math.hypot(d - a, e - b); n = max(1, round(L / 15)); u, v = (-(e - b) / max(L, 1e-6), (d - a) / max(L, 1e-6))
    for i in range(n):
        x, y = a + (d - a) * i / n, b + (e - b) * i / n; best = None
        for o in np.arange(-reach, reach + 1, 5):
            X, Y = x + u * o, y + v * o
            if np.hypot(R[:, 0] - X, R[:, 1] - Y).min() < keep: continue
            z = at(X, Y) + abs(o) * .02
            if best is None or z < best[0]: best = (z, o, X, Y)
        if best: out.append(best)
G = np.array([[q[2], q[3]] for q in out]); S = np.stack([ndimage.gaussian_filter1d(G[:, i], 2) for i in (0, 1)], 1)
S = [p for p in S if np.hypot(R[:, 0] - p[0], R[:, 1] - p[1]).min() > keep * .8]; D[key + '/map'] = raw; D[key] = [[round(h['north'] - y / mlat, 6), round(h['west'] + x / mlon, 6)] for x, y in S]; json.dump(D, open(F, 'w'), separators=(',', ':')); print(key, len(raw), '→', len(S))

#!/usr/bin/env python3
"""Where a wall belongs beside the Ghisallo's road, read off the shaped ground once and written down (walls.json), so that the scene script needs no heights: 'drop': a parapet, one long wall each instead of loose lengths; 'bank': dry stone at the foot of the uphill side.
    python3 tools/ghisallo/walls.py      after tools/ghisallo/ground.py"""
import json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from ghisallo.way import W, END
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); STEP = 5


def heights(G):
    H, F = G.H, G.H['fine']; at = {b: k for k, b in enumerate(F['blocks'])}
    def h(la, lo):
        v = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1); u = (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); j, i = int(v), int(u); o = 0
        for dj in (0, 1):
            for di in (0, 1): b = ((j + dj) // 64) * F['bnx'] + (i + di) // 64; o += G.fine[at[b]][(j + dj) % 64][(i + di) % 64] * ((v - j) if dj else 1 - v + j) * ((u - i) if di else 1 - u + i)
        return float(o)
    return h


def runs(on, close, least):
    """[from, to] in metres where on holds: gaps up to `close` m shut, what is shorter than `least` m left out        pure"""
    out = []
    for k, v in enumerate(on):
        if not v: continue
        if out and k * STEP - out[-1][1] <= close: out[-1][1] = k * STEP
        else: out.append([k * STEP, k * STEP])
    return [q for q in out if q[1] - q[0] >= least]


if __name__ == '__main__':
    h = heights(Grid(os.path.join(ROOT, 'routes/scenes/ghisallo-terrain.grid.bin.gz'))); M = range(0, END - 20, STEP); out = {'drop': {}, 'bank': {}}
    for sd, s in (('left', -1), ('right', 1)):
        d = [W.ele(m) - min(h(*W.at(m, s * 13)), h(*W.at(m, s * 18))) for m in M]; b = [h(*W.at(m, s * 11)) - W.ele(m) for m in M]
        out['drop'][sd] = runs([v > 2.4 for v in d], 110, 30); out['bank'][sd] = runs([1.6 < v < 15 for v in b], 15, 24)
    # stretches where a mapped house comes close to the road: no wall across its door
    from far_cover import read
    _, P, _ = read(os.path.join(ROOT, 'routes/scenes/ghisallo-places.bin.gz')); out['built'] = {'left': [], 'right': []}
    for la, lo, poly, *_ in P['buildings']:
        k = np.array(poly, float).reshape(-1, 2) / 10; la_, lo_ = la - k[:, 1] / 111320, lo + k[:, 0] / W.kx; r, m, s, _ = W.near(la_, lo_)
        if r.min() < 9.2: out['built']['left' if s[r.argmin()] < 0 else 'right'].append([int(m.min()) - 2, int(m.max()) + 3])
    for sd in out['built']: q = sorted(out['built'][sd]); o = []; [o.append(v) if not o or v[0] > o[-1][1] + 6 else o[-1].__setitem__(1, max(o[-1][1], v[1])) for v in q]; out['built'][sd] = o
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'walls.json'), 'w')); print({k: {s: (len(q), sum(b - a for a, b in q)) for s, q in v.items()} for k, v in out.items()}); print(out['drop'])

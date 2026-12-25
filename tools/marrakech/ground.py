#!/usr/bin/env python3
"""The land of Marrakech, on the built grid. The city stands on a plain; the survey's humps (roofs shaved off, spoil heaps, banks) stood as dunes beside the road. Level with the road out to 170 m, easing back over 200 m; the bed of the dry
river beside km 3.6-4.2; the great pool of the olive groves at km 6.8.      python3 tools/build_terrain_grid.py marrakech && python3 tools/marrakech/ground.py      (once: it refuses to do it twice)"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from marrakech import ROOT, lap
NOTE = 'tools/marrakech/ground.py'
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))
POOL = dict(m=6790, bearing=105, near=27, long=92, wide=150)      # the pool, square to the road at this metre: along this compass bearing it is `long`, its near edge so far off; `wide` along the road. A quay of 14 m goes round it (gardens.py)
def pool():
    """its middle [x, z], the unit vectors along and across it (x east, z south), its water's height"""
    M = lap(); p = np.array(M.at(POOL['m']), float); a = math.radians(POOL['bearing']); u = np.array([math.sin(a), -math.cos(a)]); v = np.array([-u[1], u[0]]); return p + u * (POOL['near'] + POOL['long'] / 2), u, v, float(M.y(6860)) - .95
RIVER = [(3560, 150), (3600, 96), (3660, 58), (3740, 34), (3830, 25), (3920, 23), (4010, 25), (4090, 34), (4150, 60), (4200, 110)]      # metre, metres left of the road


def main():
    G = Grid(os.path.join(ROOT, 'routes/scenes/marrakech-terrain.grid.bin.gz')); done = G.H.get('provenance', {}).get('edits', []); assert NOTE not in done, 'already done: start from the built grid'
    from city_lap import city
    M = lap(); k = city('marrakech').R_; s = np.arange(0, M.end, 6.0); L = np.array([M.at(q) for q in s]); E = np.array([float(M.y(q)) for q in s]); (cx, cz), u, v, wy = [*pool()]
    from scipy.spatial import cKDTree
    tree = cKDTree(L); R = np.array([M.off(m, -l) for m, l in RIVER]); RQ = np.concatenate([np.linspace(a, b, 20) for a, b in zip(R, R[1:])]); rt = cKDTree(RQ)
    def fn(h, la, lo):
        sh = np.shape(h); la, lo = (np.broadcast_to(q, sh).ravel() for q in (la, lo)); x, z = (lo - M.lo0) * M.kx, (M.la0 - la) * k; o = np.array(h, float).ravel(); P = np.c_[x, z]; r, j = tree.query(P, k=24); w = 1 / (r ** 2 + 30) ** 1.5; road = (w * E[j]).sum(1) / w.sum(1); r0 = r[:, 0]
        near = road - .42 + .22 * ease((r0 - 24) / 8); f = 1 - ease((r0 - 170) / 200); o = o + (near - o) * f
        d, _ = rt.query(P); bed = np.where(d < 24, road - .42 - 2.3 * (1 - ease((d - 5) / 10)), 1e9); o = np.where(r0 > 12, np.minimum(o, bed + 0 * o), o)      # the dry river
        a, b = (x - cx) * u[0] + (z - cz) * u[1], (x - cx) * v[0] + (z - cz) * v[1]; e = np.maximum(np.abs(a) - POOL['long'] / 2, np.abs(b) - POOL['wide'] / 2); o = np.where((e < 26) & (r0 > 14), np.where(e < 3.5, wy - 3.2, wy + .55), o)
        return o.reshape(sh)
    G.each(fn); H = G.H; F = H['fine']; Q = H['lakes'] = {'cellM': F['cellM'], 'nx': F['nx'], 'ny': F['ny']}; J, I = np.mgrid[0:Q['ny'], 0:Q['nx']]; la = H['north'] - J / (Q['ny'] - 1) * (H['north'] - H['south']); lo = H['west'] + I / (Q['nx'] - 1) * (H['east'] - H['west']); x, z = (lo - M.lo0) * M.kx, (M.la0 - la) * k
    a, b = (x - cx) * u[0] + (z - cz) * u[1], (x - cx) * v[0] + (z - cz) * v[1]; wet = (np.abs(a) < POOL['long'] / 2 + 9) & (np.abs(b) < POOL['wide'] / 2 + 9); q = np.where(wet, 1, 0).ravel(); cut = np.r_[0, np.flatnonzero(np.diff(q)) + 1, len(q)]; Q['rle'] = [int(t) for p, e in zip(cut[:-1], cut[1:]) for t in (q[p], e - p)]
    c = M.ll(cx, cz)[:2]; Q['list'] = [{'id': 1, 'level': round(wy, 2), 'areaHa': round(float(wet.sum()) * Q['cellM'] ** 2 / 1e4, 1), 'lat': c[0], 'lon': c[1]}]; print('pool', Q['list'], 'cell', Q['cellM']); G.save(NOTE)


if __name__ == '__main__': main()

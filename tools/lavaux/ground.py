#!/usr/bin/env python3
"""[lavaux treatment, 24 Dec 2026] The land shaped by hand, in the baked ground (owner: "larger and closer"): the bank behind the quays cut down to the lake, whose water comes up to them; the steepest terraces a third higher,
so that they are read from Vevey across the bay; level ground under the closed streets. Run once after tools/build_terrain_grid.py lavaux (it refuses a second time):   python3 tools/lavaux/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from lavaux import BEST, QUAYS, way
from lavaux.towns import CLOSED, villas
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/lavaux/ground.py'; LAKE = 371.0
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
bay = lambda m, a, b: S(a - 45, a + 5, m) * S(b + 45, b - 5, m)


def shape(h, la, lo):
    W = way(); la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); o = np.array(h, float).ravel(); r, m, side, road = W.near(la.ravel(), lo.ravel()); left = side < 0
    # the terraces: higher the further up they stand, from km 15.3 to 18.7
    k = S(BEST[0] - 700, BEST[0] + 500, m) * S(BEST[1] + 700, BEST[1] - 500, m) * S(25, 130, r) * S(1500, 800, r) * ~left; up = np.maximum(o - road, 0); o += .34 * up * k
    # the closed streets stand on level ground, both sides
    for a, b, sides, *_ in CLOSED:
        for sd in (-1, 1):
            if (sd < 0 and 'left' not in sides) or (sd > 0 and 'right' not in sides): continue
            q = (side == sd) & (r < 40); k = S(a - 14, a + 4, m) * S(b + 14, b - 4, m) * S(34, 21, r) * q; o += (road - .3 - o) * k
    # each villa's plot level with its front door
    for a, b, sd, n, f in villas():
        q = (side == (-1 if sd == 'left' else 1)) & (r < f + 26) & (m > a - 12) & (m < b + 12)
        if q.any(): k = S(a - 11, a - 3, m[q]) * S(b + 11, b + 3, m[q]) * S(f + 25, f + 13, r[q]); o[q] += (road[q] - .3 - o[q]) * k
    # an old embankment between the road and the lake (km 22–23.4), which hid the water: gone
    q = left & (m > 22020) & (m < 23440) & (r > 6) & (r < 170); k = S(22020, 22090, m) * S(23440, 23380, m) * q; o += (np.minimum(o, np.maximum(road - .5 - .11 * np.maximum(r - 8, 0), np.where(o > LAKE + .4, LAKE + .8, LAKE - 2))) - o) * k
    # the quays: level to the balustrade, then down to the lake's bed
    for a, b, e in QUAYS:
        q = left & (r < 520); k = bay(m, a, b) * q; bed = np.where(r < e, road - .3, np.interp(r, [e, e + 9, e + 24, 520], [0, 1, 1.06, 1.12]) * (LAKE - 3.5 - road) + road - .3); o += (np.where(r < e, bed, np.minimum(o, bed)) - o) * k
    return o.reshape(h.shape)


def water(G):
    """the lake's own cells (20 m) take in what now lies under it, wherever that touches the quays"""
    L = G.H['lakes']; v = np.repeat(L['rle'][0::2], L['rle'][1::2]).astype(np.uint8).reshape(L['ny'], L['nx']); H, F, W = G.H, G.H['fine'], way(); was = int((v > 0).sum())
    la = H['north'] - np.minimum(np.arange(L['ny']) * 2, F['ny'] - 1) / (F['ny'] - 1) * (H['north'] - H['south']); lo = H['west'] + np.minimum(np.arange(L['nx']) * 2, F['nx'] - 1) / (F['nx'] - 1) * (H['east'] - H['west']); A, O = np.meshgrid(la, lo, indexing='ij')
    main = np.bincount(v[v > 0]).argmax(); r, m, side, _ = W.near(A.ravel(), O.ravel()); hit = np.zeros(r.shape, bool)
    for a, b, e in QUAYS: hit |= (side < 0) & (r > e + 4) & (r < 540) & (m > a - 12) & (m < b + 12)
    v.ravel()[hit] = main; f = v.ravel(); cut = np.flatnonzero(np.diff(f)) + 1; st = np.r_[0, cut]; L['rle'] = [int(x) for p in zip(f[st], np.diff(np.r_[st, f.size])) for x in p]; print('lake cells', was, '->', int((v > 0).sum()))


if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, 'routes/scenes/lavaux-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'
    G.each(shape); water(G); G.save(NOTE)

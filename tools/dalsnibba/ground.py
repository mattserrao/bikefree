#!/usr/bin/env python3
"""[dalsnibba treatment, 26 Dec 2026] The land shaped by hand, in the baked ground: the knoll before the finish taken down, so that the road ends on the edge and looks into the fjord; the beds of the pass lakes sunk under their water; a bed for the meltwater beside the road;
the map's gardens made meadow and its high pastures bare rock. Run once on the committed files (it refuses a second time):
  git checkout origin/main -- routes/scenes/dalsnibba-terrain.grid.bin.gz routes/scenes/dalsnibba-places.bin.gz && python3 tools/dalsnibba/ground.py"""
import math, os, sys
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from dalsnibba import way
NOTE = 'tools/dalsnibba/ground.py'; GRID, PLACES = (os.path.join(way.ROOT, 'routes/scenes', f'dalsnibba-{n}.bin.gz') for n in ('terrain.grid', 'places'))
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
xy = lambda la, lo: ((np.asarray(lo) - way.LO0) * way.KX, (np.asarray(la) - way.LA0) * way.K)


def edge(x, y, h):
    """the last bend and the finish: level ground beside the road, then down towards the fjord (compass 292 to 352)        pure"""
    out = h.copy()
    for m in range(19915, 19991, 5):
        r = way.row(m); px, py = way.XY[min(len(way.XY) - 1, round(m / way.STEP))]; dx, dy = x - px, y - py; d = np.hypot(dx, dy); b = np.degrees(np.arctan2(dx, dy)) % 360; k = S(286, 298, b) * S(358, 346, b); k = np.where(d < 9, 1, k) * S(120, 90, d)
        want = r[2] - .35 - .34 * np.maximum(0, d - 11); out = np.minimum(out, h + (np.minimum(h, want) - h) * k)
    return out


def lakes(G):
    """[(ice-free mask on the lake grid, level)] with how far each cell lies from the shore"""
    H = G.H; L = H['lakes']; r = L['rle']; v = np.repeat(r[0::2], r[1::2])[:L['nx'] * L['ny']].reshape(L['ny'], L['nx']); return L, v, {q['id']: q['level'] for q in L['list']}


def beds(G):
    H = G.H; L, v, level = lakes(G); D = {i: distance_transform_edt(v == i) * L['cellM'] for i in (1, 4, 46)}      # (1: the fjord, baked at the water's own height: from the summit its grey bed showed instead of blue)
    def f(h, la, lo):
        j = np.clip(np.round((H['north'] - la) / (H['north'] - H['south']) * (L['ny'] - 1)).astype(int), 0, L['ny'] - 1); i = np.clip(np.round((lo - H['west']) / (H['east'] - H['west']) * (L['nx'] - 1)).astype(int), 0, L['nx'] - 1); out = h
        for k, d in D.items(): q = d[j, i]; out = np.where(q > 0, np.minimum(out, level[k] - 1.2 - .22 * np.minimum(q, 90)), out)
        return out
    return f


def brook():
    """Litleelva, the meltwater that runs down beside the road on the pass: [(m, metres left of the road, the water's height)], falling evenly towards lower metres"""
    M = np.arange(12240, 14990, 10); off = 17.5 + 2.6 * np.sin(M / 61.) + 1.6 * np.sin(M / 23. + 1); g = np.array([min(way.ground(*way.at(m, -o)), way.h(m) - 1.7) for m, o in zip(M, off)]); g = gaussian_filter(g, 2); y = np.maximum.accumulate(g[::-1])[::-1] * 0 + g
    y = np.minimum.accumulate(y[::-1])[::-1]; return M, off, y


def river(x, y, h):
    M, off, lev = brook(); Q = np.array([way.at(m, -o) for m, o in zip(M, off)]); q = np.c_[xy(Q[:, 0], Q[:, 1])]; from scipy.spatial import cKDTree
    U = np.arange(0, len(M) - 1, .25); q = np.c_[np.interp(U, range(len(M)), q[:, 0]), np.interp(U, range(len(M)), q[:, 1])]; lev = np.interp(U, range(len(M)), lev); d, i = cKDTree(q).query(np.c_[x.ravel(), y.ravel()]); d, l = d.reshape(h.shape), lev[i].reshape(h.shape)
    want = l - .9 + .30 * np.maximum(0, d - 3.5); r = cKDTree(way.XY).query(np.c_[x.ravel(), y.ravel()])[0].reshape(h.shape); k = S(30, 18, d) * S(8.5, 14, r); return h + (np.minimum(h, want) - h) * k


def cover():
    """gardens → meadow along the whole road; above 900 m the pass is rock and scree with scraps of thin grass"""
    from far_cover import read, write
    magic, H, body = read(PLACES); L = H['landcover']; assert NOTE not in H.get('provenance', {}).get('edits', []), 'already shaped: check the places out first'
    a = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx']).copy(); J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la, lo = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']
    a[(a == 10) & (la < 62.0985)] = 4; R = np.random.default_rng(5); n = gaussian_filter(R.standard_normal(a.shape), 2.2); n /= n.std(); g = Grid(GRID); h = coarse(g, la, lo)
    bare = np.isin(a, (4, 5, 6, 10, 13)) & (h > 820 + 45 * n); a[bare] = np.where(n[bare] > .1 + 1.2 * np.clip((h[bare] - 960) / 160, 0, 1.4), 6, np.where(n[bare] > -.6, 7, 8)); write(PLACES, magic, H, a.tobytes(), NOTE); print(int(bare.sum()), 'cells of pasture → rock and scree')


def coarse(G, la, lo):
    from scipy.ndimage import map_coordinates
    H, F = G.H, G.H['fine']; return map_coordinates(G.coarse, [(H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1) / H['coarse']['step'], (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1) / H['coarse']['step']], order=1, mode='nearest')


if __name__ == '__main__':
    G = Grid(GRID); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the grid out first'
    cover(); bed = beds(G); print('brook', [round(float(v)) for v in brook()[2][::25]])
    def shape(h, la, lo): la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); x, y = xy(la, lo); return river(x, y, edge(x, y, bed(h, la, lo)))
    G.each(shape); G.save(NOTE)

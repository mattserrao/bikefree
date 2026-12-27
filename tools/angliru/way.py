"""The road as the app draws it (line.json, exported by  python3 tools/angliru/way.py  from tools/road_rows.mjs): bends smoothed, metres as ridden, so nothing drifts. Places are metres east (x) and south (z) of the route's middle.
plan(m, right) · at(m, right) → (lat, lon) · ele(m) · head(m) · near(x, z) → (metres off, metre, + right / - left, the road's height) · ground(x, z) the scene's own land · hill(m) → the side the slope rises on · level(m, side, …) the most level spot for a thing"""
import functools, json, math, os, subprocess, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FILE = os.path.join(ROOT, 'tools/angliru/line.json'); K = 6378137 * math.pi / 180


def export():
    d = json.loads(subprocess.check_output(['node', os.path.join(ROOT, 'tools/road_rows.mjs'), 'angliru', '5'])); r = np.array(d['rows']); la, lo = (float((r[:, i].min() + r[:, i].max()) / 2) for i in (0, 1)); kx = K * math.cos(math.radians(la))
    P = np.c_[(r[:, 1] - lo) * kx, (la - r[:, 0]) * K, r[:, 2]]; json.dump({'step': 5, 'lat': round(la, 7), 'lon': round(lo, 7), 'x': [round(float(v), 2) for v in P[:, 0]], 'z': [round(float(v), 2) for v in P[:, 1]], 'y': [round(float(v), 2) for v in P[:, 2]]}, open(FILE, 'w'), separators=(',', ':'))


if __name__ == '__main__': export(); sys.exit()
_d = json.load(open(FILE)); LA, LO, KX = _d['lat'], _d['lon'], K * math.cos(math.radians(_d['lat'])); _m = np.arange(len(_d['x'])) * _d['step']; END = float(_m[-1]); FIN = END - 60
M = np.arange(0, END + .5, 1.); X, Z, Y = (np.interp(M, _m, _d[k]) for k in 'xzy')
_f = np.c_[np.r_[X[4:], [X[-1]] * 4] - np.r_[[X[0]] * 4, X[:-4]], np.r_[Z[4:], [Z[-1]] * 4] - np.r_[[Z[0]] * 4, Z[:-4]]]; _f /= np.hypot(*_f.T)[:, None]; FX, FZ = _f.T; _t = cKDTree(np.c_[X, Z])
xz = lambda la, lo: ((np.asarray(lo) - LO) * KX, (LA - np.asarray(la)) * K)
latlon = lambda x, z: (round(LA - float(z) / K, 8), round(LO + float(x) / KX, 8))
idx = lambda m: int(np.clip(round(m), 0, len(M) - 1))
GRID = 'routes/scenes/angliru-terrain.grid.bin.gz'


def plan(m, right=0.): i = idx(m); return float(X[i] - FZ[i] * right), float(Z[i] + FX[i] * right)
def at(m, right=0.): return latlon(*plan(m, right))
def ele(m): return float(Y[idx(m)])
def head(m): i = idx(m); return math.degrees(math.atan2(FX[i], -FZ[i])) % 360


def near(x, z):
    s = np.shape(x); q = np.c_[np.ravel(x), np.ravel(z)]; r, i = _t.query(q); side = np.where((q[:, 0] - X[i]) * -FZ[i] + (q[:, 1] - Z[i]) * FX[i] >= 0, 1, -1); return r.reshape(s), M[i].reshape(s), side.reshape(s), Y[i].reshape(s)


def sampler(G):
    """the baked ground as f(x, z): the fine blocks where there are any"""
    H, F = G.H, G.H['fine']; B = {b: k for k, b in enumerate(F['blocks'])}; st = H['coarse']['step']
    def f(x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); s = x.shape; la, lo = LA - z.ravel() / K, LO + x.ravel() / KX; j = np.clip((H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1), 0, F['ny'] - 1.001); i = np.clip((lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1), 0, F['nx'] - 1.001)
        out = ndimage.map_coordinates(G.coarse, [j / st, i / st], order=1, mode='nearest'); a, b = (j // F['block']).astype(int), (i // F['block']).astype(int); k = a * F['bnx'] + b
        for q in np.unique(k):
            if q in B: m = k == q; out[m] = ndimage.map_coordinates(G.fine[B[q]], [(j - a * F['block'])[m], (i - b * F['block'])[m]], order=1)
        return out.reshape(s)
    return f


@functools.lru_cache(None)
def _land():
    from citylib.grid_edit import Grid
    return sampler(Grid(os.path.join(ROOT, GRID)))
def ground(x, z): return _land()(x, z)
def over(m, right): return float(ground(*plan(m, right)) - Y[idx(m)])      # the land there above (+) or below (−) the road


@functools.lru_cache(None)
def _rise():      # how far the land on the right stands over that on the left, 15 m out, smoothed along the road
    r = 15.; return ndimage.gaussian_filter1d(ground(X - FZ * r, Z + FX * r) - ground(X + FZ * r, Z - FX * r), 7)
def hill(m): return 'right' if _rise()[idx(m)] > 0 else 'left'
def fall(m): return 'left' if hill(m) == 'right' else 'right'


def rise(m, right, r):      # how far the land rises within r metres of a spot, and how near any part of the road comes
    a = np.arange(0, 6.28, .785); x, z = plan(m, right); H = ground(np.r_[x, x + r * np.cos(a)], np.r_[z, z + r * np.sin(a)]); return float(H.max() - H.min()), float(near(x, z)[0])


@functools.lru_cache(None)
def level(m, side, lat, r, reach=24, most=1.6, out=7):      # the most level spot for a thing of radius r near metre m on that side: (metre, metres out), or None
    sg = 1 if side == 'right' else -1; best = None
    for dm in range(-reach, reach + 1, 4):
        for dl in range(-3, out + 1, 2):
            l = max(lat + dl, 4.6 + r)
            if not 0 < m + dm < END: continue
            k, n = rise(m + dm, sg * l, r)
            if n < 4.4 + r * .95: continue
            q = k + abs(dm) * .012 + abs(dl) * .05
            if best is None or q < best[0]: best = (q, k, m + dm, l)
    return (best[2], best[3]) if best and best[1] <= most else None

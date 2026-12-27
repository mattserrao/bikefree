"""[merzouga treatment, 26 Dec 2026] The road as the app draws it (line.json, exported by  python3 tools/merzouga/way.py  from tools/road_rows.mjs): bends smoothed, metres as ridden, so nothing drifts. Places are metres east (x) and south (z) of 31.2, -4.14."""
import json, math, os, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FILE = os.path.join(ROOT, 'tools/merzouga/line.json'); K = 6378137 * math.pi / 180


def export():
    d = json.loads(subprocess.check_output(['node', os.path.join(ROOT, 'tools/road_rows.mjs'), 'merzouga', '5'])); r = np.array(d['rows']); la, lo = 31.2, -4.14; kx = K * math.cos(math.radians(la))
    P = np.c_[(r[:, 1] - lo) * kx, (la - r[:, 0]) * K, r[:, 2]]; json.dump({'step': 5, 'lat': round(la, 7), 'lon': round(lo, 7), 'x': [round(float(v), 2) for v in P[:, 0]], 'z': [round(float(v), 2) for v in P[:, 1]], 'y': [round(float(v), 2) for v in P[:, 2]]}, open(FILE, 'w'), separators=(',', ':'))


if __name__ == '__main__': export(); sys.exit()
_d = json.load(open(FILE)); LA, LO, KX = _d['lat'], _d['lon'], K * math.cos(math.radians(_d['lat'])); _m = np.arange(len(_d['x'])) * _d['step']; END = float(_m[-1])
M = np.arange(0, END + .5, 1.); X, Z, Y = (np.interp(M, _m, _d[k]) for k in 'xzy')
_f = np.c_[np.r_[X[4:], [X[-1]] * 4] - np.r_[[X[0]] * 4, X[:-4]], np.r_[Z[4:], [Z[-1]] * 4] - np.r_[[Z[0]] * 4, Z[:-4]]]; _f /= np.hypot(*_f.T)[:, None]; FX, FZ = _f.T; _c = cKDTree(np.c_[X, Z][::20])
xz = lambda la, lo: ((np.asarray(lo) - LO) * KX, (LA - np.asarray(la)) * K)
latlon = lambda x, z: (round(LA - float(z) / K, 6), round(LO + float(x) / KX, 6))
idx = lambda m: int(np.clip(round(m), 0, len(M) - 1))


def plan(m, right=0.): i = idx(m); return float(X[i] - FZ[i] * right), float(Z[i] + FX[i] * right)
def at(m, right=0.): return latlon(*plan(m, right))
def ele(m): return float(Y[idx(m)])
def head(m): i = idx(m); return math.degrees(math.atan2(FX[i], -FZ[i])) % 360


def near(x, z):
    """(metres off, the metre of the road, + right / - left, the road's height) for places on the plan"""
    s = np.shape(x); q = np.c_[np.ravel(x), np.ravel(z)].astype(float); i = _c.query(q, distance_upper_bound=np.inf)[1] * 20; r = np.hypot(q[:, 0] - X[i], q[:, 1] - Z[i]); n = np.nonzero(r < 3000)[0]
    for d in (10, 5, 2, 1):      # (the coarse line first, then closer round the best of it: far faster than one fine tree)
        for e in (-d, d): j = np.clip(i[n] + e, 0, len(M) - 1); k = np.hypot(q[n, 0] - X[j], q[n, 1] - Z[j]); w = k < r[n] - 1e-9; i[n[w]] = j[w]; r[n[w]] = k[w]
    side = np.where((q[:, 0] - X[i]) * -FZ[i] + (q[:, 1] - Z[i]) * FX[i] >= 0, 1, -1); return r.reshape(s), M[i].reshape(s), side.reshape(s), Y[i].reshape(s)

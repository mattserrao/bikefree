"""The road as the app rides it: metres along it as the app counts them (an earth of 6,371 km), places on the plan as it lays them out (6,378 km). x east, z south, metres from the route's middle."""
import glob, math, os, re
import numpy as np
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); K = 6378137 * math.pi / 180; RODE = 111195 / K * 19270 / 19273.5      # (the last factor: measured against the app, whose bends are drawn a little rounder)
P = np.array([tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"[^>]*>\s*<ele>([-\d.]+)', open(glob.glob(os.path.join(ROOT, 'routes/*/trollstigen.gpx'))[0]).read())])
LA, LO = ((P[:, i].min() + P[:, i].max()) / 2 for i in (0, 1)); KX = K * math.cos(math.radians(LA))
xz = lambda la, lo: ((np.asarray(lo) - LO) * KX, (LA - np.asarray(la)) * K)
latlon = lambda x, z: (round(LA - float(z) / K, 6), round(LO + float(x) / KX, 6))
_x, _z = xz(P[:, 0], P[:, 1]); _d = np.r_[0, np.cumsum(np.hypot(np.diff(_x), np.diff(_z)))] * RODE; TOTAL = float(_d[-1])
M = np.arange(0, TOTAL, 1.); X, Z, E = (np.interp(M, _d, v) for v in (_x, _z, P[:, 2])); _t = cKDTree(np.c_[X, Z])
_a = np.r_[X[4:], [X[-1]] * 4] - np.r_[[X[0]] * 4, X[:-4]], np.r_[Z[4:], [Z[-1]] * 4] - np.r_[[Z[0]] * 4, Z[:-4]]; _l = np.hypot(*_a); FX, FZ = _a[0] / _l, _a[1] / _l


def at(m, right=0.):
    """(lat, lon) at metre m, so far to the right of the road's middle"""
    i = int(np.clip(round(m), 0, len(M) - 1)); return latlon(X[i] - FZ[i] * right, Z[i] + FX[i] * right)


def near(x, z):
    """(how far off the road, the metre, the road's height) for places on the plan"""
    r, i = _t.query(np.c_[np.ravel(x), np.ravel(z)]); s = np.shape(x); return r.reshape(s), M[i].reshape(s), E[i].reshape(s)

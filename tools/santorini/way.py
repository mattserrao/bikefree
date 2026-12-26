"""The Santorini road in the ride's own metres: at(m, right) → (lat, lon), ele(m), head(m), near(lat, lon) → (metres off, metres along, −1 left or 1 right, the road's height there).
From line.json.gz, the line the app draws: sea_slope.Way runs .11 % long, 25 m by Ravello."""
import gzip, json, math, os
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); R = 6378137 * math.pi / 180
P = np.array(json.loads(gzip.decompress(open(os.path.join(HERE, 'line.json.gz'), 'rb').read()))); LA0 = 36.42389; KX = R * math.cos(math.radians(LA0)); Q = np.c_[P[:, 1] * KX, P[:, 0] * R]; H = P[:, 2]; END = (len(P) - 1) * 2
_k = 3; D = np.roll(Q, -_k, 0) - np.roll(Q, _k, 0); D[:_k], D[-_k:] = D[_k], D[-_k - 1]; D = D / np.hypot(*D.T)[:, None]; TREE = cKDTree(Q)


def _i(m): return int(np.clip(round(m / 2), 0, len(P) - 1))
def ele(m): i, f = _q(m); return float(H[i] * (1 - f) + H[i + 1] * f)
def head(m): i, f = _q(m); d = D[i] * (1 - f) + D[i + 1] * f; return math.degrees(math.atan2(d[0], d[1])) % 360
def _q(m): q = min(max(m / 2, 0), len(P) - 1.001); i = int(q); return i, q - i
def at(m, right=0.):      # between two of its points too: they lie 2 m apart, too coarse for a pavement whose pieces meet
    i, f = _q(m); q = Q[i] * (1 - f) + Q[i + 1] * f; d = D[i] * (1 - f) + D[i + 1] * f; return round(float(q[1] - d[0] * right) / R, 7), round(float(q[0] + d[1] * right) / KX, 7)
def off(la, lo, m): """a place, seen from metre m: (metres away, degrees right of straight ahead)"""; i = _i(m); x, y = lo * KX - Q[i, 0], la * R - Q[i, 1]; return math.hypot(x, y), (math.degrees(math.atan2(x, y)) - head(m) + 180) % 360 - 180


def near(la, lo):
    p = np.c_[np.ravel(lo) * KX, np.ravel(la) * R]; r, i = TREE.query(p); v = p - Q[i]; return r, i * 2., np.where(D[i, 0] * v[:, 1] - D[i, 1] * v[:, 0] > 0, -1, 1), H[i]

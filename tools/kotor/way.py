"""The Kotor road in the ride's own metres (24 Dec 2026): at(m, right) → (lat, lon), xy(m, right) metres east and north, ele(m), head(m), off(lat, lon, m), near(lat, lon) → (metres off, metres along, −1 left or 1 right, the road's height there).
From line.json.gz, the line the app draws (line.py): a helper that measures the route itself drifts by a tenth of a per cent, 20 m by Njeguši."""
import gzip, json, math, os
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); R = 6378137 * math.pi / 180
P = np.array(json.loads(gzip.decompress(open(os.path.join(HERE, 'line.json.gz'), 'rb').read()))); LA0, LO0 = 42.4247, 18.7710; KX = R * math.cos(math.radians(LA0)); Q = np.c_[(P[:, 1] - LO0) * KX, (P[:, 0] - LA0) * R]; H = P[:, 2]; END = (len(P) - 1) * 2
_k = 3; D = np.roll(Q, -_k, 0) - np.roll(Q, _k, 0); D[:_k], D[-_k:] = D[_k], D[-_k - 1]; D = D / np.hypot(*D.T)[:, None]; TREE = cKDTree(Q); M = np.arange(len(P)) * 2.


def _i(m): return int(np.clip(round(m / 2), 0, len(P) - 1))
def ele(m): return float(H[_i(m)])
def head(m): i = _i(m); return math.degrees(math.atan2(D[i, 0], D[i, 1])) % 360
def local(la, lo): return (np.asarray(lo, float) - LO0) * KX, (np.asarray(la, float) - LA0) * R
def ll(x, y): return round(float(LA0 + y / R), 6), round(float(LO0 + x / KX), 6)
def xy(m, right=0.): i = _i(m); return float(Q[i, 0] + D[i, 1] * right), float(Q[i, 1] - D[i, 0] * right)
def at(m, right=0.): return ll(*xy(m, right))
def off(la, lo, m): """a place, seen from metre m: (metres away, degrees right of straight ahead)"""; i = _i(m); x, y = local(la, lo); x, y = x - Q[i, 0], y - Q[i, 1]; return math.hypot(x, y), (math.degrees(math.atan2(x, y)) - head(m) + 180) % 360 - 180


def near(la, lo):
    x, y = local(la, lo); p = np.c_[np.ravel(x), np.ravel(y)]; r, i = TREE.query(p); v = p - Q[i]; sh = np.shape(x); return r.reshape(sh), M[i].reshape(sh), np.where(D[i, 0] * v[:, 1] - D[i, 1] * v[:, 0] > 0, -1, 1).reshape(sh), H[i].reshape(sh)

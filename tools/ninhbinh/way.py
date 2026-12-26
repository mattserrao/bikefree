"""The redrawn loop in the ride's own metres: at(m, right) → (lat, lon), ele(m), head(m), near(lat, lon) → (metres off, metres along, −1 left or 1 right, the road's height there).
From line.json.gz, the line the app draws.      python3 tools/ninhbinh/way.py      (writes it again; only if the road itself changes)"""
import gzip, json, math, os, subprocess
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'line.json.gz'); R = 6378137 * math.pi / 180
if __name__ == '__main__': open(FILE, 'wb').write(gzip.compress(subprocess.run(['node', os.path.join(HERE, 'frames.mjs')], capture_output=True, check=True).stdout, 9, mtime=0))
_L = json.loads(gzip.decompress(open(FILE, 'rb').read())); P = np.array(_L['rows']); END = (len(P) - 1) * 2; LA0 = 20.217402; KX = R * math.cos(math.radians(LA0)); Q = np.c_[P[:, 1] * KX, P[:, 0] * R]; H = P[:, 2]
_k = 3; D = np.roll(Q, -_k, 0) - np.roll(Q, _k, 0); D[:_k], D[-_k:] = D[_k], D[-_k - 1]; D = D / np.hypot(*D.T)[:, None]; TREE = cKDTree(Q)


def _i(m): return int(np.clip(round(m / 2), 0, len(P) - 1))
def ele(m): return float(H[_i(m)])
def head(m): i = _i(m); return math.degrees(math.atan2(D[i, 0], D[i, 1])) % 360
def at(m, right=0.): i = _i(m); return round(float(Q[i, 1] - D[i, 0] * right) / R, 7), round(float(Q[i, 0] + D[i, 1] * right) / KX, 7)
def xy(la, lo): return np.asarray(lo) * KX, np.asarray(la) * R
def ll(x, y): return round(float(y) / R, 7), round(float(x) / KX, 7)
def off(la, lo, m): """a place, seen from metre m: (metres away, degrees right of straight ahead)"""; i = _i(m); x, y = lo * KX - Q[i, 0], la * R - Q[i, 1]; return math.hypot(x, y), (math.degrees(math.atan2(x, y)) - head(m) + 180) % 360 - 180
def bend(m, d=13): return abs((head(m + d) - head(m - d) + 180) % 360 - 180)


def near(la, lo):
    p = np.c_[np.ravel(lo) * KX, np.ravel(la) * R]; r, i = TREE.query(p); v = p - Q[i]; return r, i * 2., np.where(D[i, 0] * v[:, 1] - D[i, 1] * v[:, 0] > 0, -1, 1), H[i]


def m(p):
    """a metre of plan.py → the ride's own"""
    from . import plan
    q = plan.at(p); la, lo = plan.ll(*q); x, y = xy(la, lo); k = np.flatnonzero(np.abs(np.arange(len(P)) * 2 - p) < 260); return float(k[np.argmin(np.hypot(Q[k, 0] - x, Q[k, 1] - y))] * 2)
def place(x, y):
    """a place of the plan (metres east, north of the start) → lat, lon"""
    from . import plan
    a, b = plan.ll(x, y); return round(float(a), 7), round(float(b), 7)
def to(x, y):
    """a place of the plan → the metre of the ride beside it, metres right of its middle"""
    a, b = place(x, y); r, mm, sd, _ = near(a, b); return float(mm[0]), float(r[0] * sd[0])

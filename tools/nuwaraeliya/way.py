"""The road in the ride's own metres, from line.json.gz, the line the game draws (its bends smoothed): at(m, right) → (lat, lon), xy(m, right) → metres east and north of the start, ele(m), head(m), near(lat, lon).
  python3 tools/nuwaraeliya/way.py      writes the line again; only if the road itself changes"""
import gzip, json, math, os, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); FILE = os.path.join(HERE, 'line.json.gz'); K = 6378137 * math.pi / 180
if __name__ == '__main__': open(FILE, 'wb').write(gzip.compress(subprocess.run(['node', os.path.join(HERE, 'frames.mjs')], capture_output=True, check=True).stdout, 9, mtime=0))
_L = json.loads(gzip.decompress(open(FILE, 'rb').read())); P = np.array(_L['rows']); LA0, LO0 = P[0, 0], P[0, 1]; KX = K * math.cos(math.radians(LA0)); Q = np.c_[(P[:, 1] - LO0) * KX, (P[:, 0] - LA0) * K]; H = P[:, 2]; END = (len(P) - 1) * 2
_k = 3; D = np.roll(Q, -_k, 0) - np.roll(Q, _k, 0); D[:_k], D[-_k:] = D[_k], D[-_k - 1]; D = D / np.hypot(*D.T)[:, None]


def _i(m): return int(np.clip(round(m / 2), 0, len(P) - 1))
def ele(m): return float(H[_i(m)])
def head(m): i = _i(m); return math.degrees(math.atan2(D[i, 0], D[i, 1])) % 360
def xy(m, right=0.): i = _i(m); return float(Q[i, 0] + D[i, 1] * right), float(Q[i, 1] - D[i, 0] * right)
def ll(x, y): return round(float(LA0 + y / K), 7), round(float(LO0 + x / KX), 7)
def at(m, right=0.): return ll(*xy(m, right))
def local(la, lo): return (np.asarray(lo) - LO0) * KX, (np.asarray(la) - LA0) * K
def seen(x, y, m):
    """a place from the saddle at metre m: (metres away, degrees right of straight ahead)"""
    i = _i(m); dx, dy = x - Q[i, 0], y - Q[i, 1]; return math.hypot(dx, dy), (math.degrees(math.atan2(dx, dy)) - head(m) + 180) % 360 - 180
_T = [None]
def near(x, y):
    """→ metres off the road, metres along, + right / − left, the road's height there"""
    from scipy.spatial import cKDTree
    if _T[0] is None: _T[0] = cKDTree(Q)
    s = np.shape(x); p = np.c_[np.ravel(x), np.ravel(y)]; r, i = _T[0].query(p); v = p - Q[i]; g = np.where(D[i, 0] * v[:, 1] - D[i, 1] * v[:, 0] > 0, -1., 1.); return r.reshape(s), (i * 2.).reshape(s), (r * g).reshape(s), H[i].reshape(s)

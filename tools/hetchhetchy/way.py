"""The lap round Hetch Hetchy in the ride's own metres: at(m, right) → (lat, lon), ele(m), head(m), near(lat, lon) → (metres off, metres along, −1 left or 1 right, the road's height there), off(lat, lon, m) → (metres away, degrees right of straight ahead).
From line.json.gz, the line the app draws (every 2 m).      python3 tools/hetchhetchy/way.py      (writes it again; only if the road itself changes)"""
import gzip, json, math, os, subprocess
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); FILE = os.path.join(HERE, 'line.json.gz'); R = 6378137 * math.pi / 180
if __name__ == '__main__':
    q = json.loads(subprocess.run(['node', os.path.join(ROOT, 'tools/road_rows.mjs'), 'hetchhetchy', '2'], capture_output=True, check=True, cwd=ROOT).stdout); q['rows'] = [r[:3] for r in q['rows']]; open(FILE, 'wb').write(gzip.compress(json.dumps(q, separators=(',', ':')).encode(), 9, mtime=0))
_L = json.loads(gzip.decompress(open(FILE, 'rb').read())); P = np.array([q[:3] for q in _L['rows']], float); TOTAL = _L['total']; END = int(TOTAL); LA0 = 37.945; KX = R * math.cos(math.radians(LA0)); Q = np.c_[P[:, 1] * KX, P[:, 0] * R]; H = P[:, 2]; N = len(P) - 1      # (a lap: its last row is its first)
_k = 3; D = np.array([Q[(i + _k) % N] - Q[(i - _k) % N] for i in range(N)]); D = np.vstack([D, D[:1]]); D = D / np.hypot(*D.T)[:, None]; TREE = cKDTree(Q[:N])


def _i(m): return int(round((m % TOTAL) / 2)) % N
def ele(m): return float(H[_i(m)])
def head(m): i = _i(m); return math.degrees(math.atan2(D[i, 0], D[i, 1])) % 360
def at(m, right=0.): i = _i(m); return round(float(Q[i, 1] - D[i, 0] * right) / R, 7), round(float(Q[i, 0] + D[i, 1] * right) / KX, 7)
def xy(la, lo): return np.asarray(lo) * KX, np.asarray(la) * R
def ll(x, y): return round(float(y) / R, 7), round(float(x) / KX, 7)
def off(la, lo, m): i = _i(m); x, y = lo * KX - Q[i, 0], la * R - Q[i, 1]; return math.hypot(x, y), (math.degrees(math.atan2(x, y)) - head(m) + 180) % 360 - 180
def bend(m, d=13): return abs((head(m + d) - head(m - d) + 180) % 360 - 180)


def near(la, lo):
    p = np.c_[np.ravel(lo) * KX, np.ravel(la) * R]; r, i = TREE.query(p, workers=-1); v = p - Q[i]; return r, i * 2., np.where(D[i, 0] * v[:, 1] - D[i, 1] * v[:, 0] > 0, -1, 1), H[i]

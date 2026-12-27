"""The road as the ride counts it (python3 tools/rastro/way.py writes road.json with tools/road_rows.mjs). Everything of this route is laid by this line: x east, y north, metres about -28.392, -49.54.
pos(m, right) → x, y · at(m, right) → [lat, lon] · ele(m) · head(m) compass · near(x, y) → (metres off, metres along, −1 left or 1 right, the road's height) · ground(x, y) the baked land · uphill(m) · turn(m) how sharply it bends there"""
import functools, json, math, os, subprocess, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools')); FILE = os.path.join(HERE, 'road.json')
if __name__ == '__main__': open(FILE, 'wb').write(subprocess.check_output(['node', os.path.join(ROOT, 'tools/road_rows.mjs'), 'rastro', '5'])); sys.exit(print('road.json'))
D = json.load(open(FILE)); STEP = D['stepM']; A = np.array(D['rows']); END = D['total']; K = 6378137 * math.pi / 180; LA0, LO0 = -28.392, -49.54; KX = K * math.cos(math.radians(LA0))
M = np.arange(len(A)) * float(STEP); X, Y, H = (A[:, 1] - LO0) * KX, (A[:, 0] - LA0) * K, A[:, 2]; RX, RY = A[:, 3], -A[:, 4]; TREE = cKDTree(np.c_[X, Y])
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
_h = np.unwrap(np.arctan2(-RY, RX))


def xy(la, lo): return (np.asarray(lo) - LO0) * KX, (np.asarray(la) - LA0) * K
def ll(x, y): return LA0 + np.asarray(y) / K, LO0 + np.asarray(x) / KX
def ll7(x, y): a, b = ll(x, y); return [round(float(a), 7), round(float(b), 7)]
def _p(m): f = min(max(m / STEP, 0), len(M) - 1.001); i = int(f); return i, f - i
def ele(m): i, f = _p(m); return float(H[i] * (1 - f) + H[i + 1] * f)
def head(m): i, _ = _p(m); return math.degrees(math.atan2(-RY[i], RX[i])) % 360
def pos(m, right=0.): i, f = _p(m); g = lambda a: a[i] * (1 - f) + a[i + 1] * f; return float(g(X) + g(RX) * right), float(g(Y) + g(RY) * right)
def at(m, right=0.): return ll7(*pos(m, right))
def turn(m, r=10): return math.degrees(np.interp(m + r, M, _h) - np.interp(m - r, M, _h))      # degrees within 2r metres, + right


def near(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); r, i = TREE.query(np.c_[x.ravel(), y.ravel()]); vx, vy = x.ravel() - X[i], y.ravel() - Y[i]; fx, fy = -RY[i], RX[i]; t = vx * fx + vy * fy
    side = np.where(vx * RX[i] + vy * RY[i] > 0, 1, -1); n = x.shape; r = np.where(np.abs(t) < STEP * .6, np.hypot(vx - fx * t, vy - fy * t), r); k = np.clip(i + np.clip(t / STEP, -1, 1), 0, len(M) - 1); return r.reshape(n), (M[i] + np.clip(t, -STEP, STEP)).reshape(n), side.reshape(n), np.interp(k, np.arange(len(M)), H).reshape(n)


@functools.lru_cache(None)
def land():
    from citylib.grid_edit import Grid
    G = Grid(os.path.join(ROOT, 'routes/scenes/rastro-terrain.grid.bin.gz')); return G, {b: k for k, b in enumerate(G.H['fine']['blocks'])}


def ground(x, y):
    """the baked land's height there, the fine blocks where there are any"""
    G, at_ = land(); H_, F = G.H, G.H['fine']; shape = np.shape(x); la, lo = ll(np.ravel(x), np.ravel(y)); j = (H_['north'] - la) / (H_['north'] - H_['south']) * (F['ny'] - 1); i = (lo - H_['west']) / (H_['east'] - H_['west']) * (F['nx'] - 1); st = H_['coarse']['step']; B = F['block']
    out = ndimage.map_coordinates(G.coarse, [j / st, i / st], order=1, mode='nearest'); a, b = (j // B).astype(int), (i // B).astype(int); k = a * F['bnx'] + b
    for q in np.unique(k):
        if q in at_: m = k == q; out[m] = ndimage.map_coordinates(G.fine[at_[q]], [(j - a * B)[m], (i - b * B)[m]], order=1)
    return out.reshape(shape) if shape else float(out[0])


def beside(m, right): return ground(*pos(m, right)) - ele(m)
def uphill(m, out=16): return 'right' if beside(m, out) > beside(m, -out) else 'left'
def tips(a=0, b=1e9, least=26.):
    """the innermost metre of every tight bend"""
    from scipy.signal import find_peaks
    k = np.convolve(np.abs(np.gradient(_h, STEP)), np.ones(3) / 3, 'same'); return [int(M[i]) for i in find_peaks(k, height=1 / least, distance=7)[0] if a < M[i] < b]

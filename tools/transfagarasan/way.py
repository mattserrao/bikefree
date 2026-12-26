"""The road as the ride counts it (tools/road_rows.mjs transfagarasan > tools/transfagarasan/road.json): the scene's older metres run up to 48 m short of it near the top, so everything here is laid by this line.
at(m, right) → (lat, lon) · h(m) the road's height · metre(lat, lon) → (metre, how far off, + right of the road) · ground(lat, lon) the scene's own land · uphill(m) → 'left' | 'right'"""
import functools, json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools'))
D = json.load(open(os.path.join(HERE, 'road.json'))); STEP = D['stepM']; A = np.array(D['rows']); END = D['total']; FIN = END - 60; K = 6378137 * math.pi / 180; LA0, LO0 = A[0, 0], A[0, 1]; KX = K * math.cos(math.radians(LA0)); XY = np.c_[(A[:, 1] - LO0) * KX, (A[:, 0] - LA0) * K]; TREE = cKDTree(XY)


def row(m): i = max(0., min(len(A) - 1.001, m / STEP)); j = int(i); return A[j] * (1 - i + j) + A[j + 1] * (i - j)
def at(m, right=0.): r = row(m); return round(float(r[0] - r[4] * right / K), 7), round(float(r[1] + r[3] * right / KX), 7)
def h(m): return float(row(m)[2])
def head(m): r = row(m); return math.degrees(math.atan2(r[4], r[3])) % 360      # (compass bearing of the ride there)


def metre(lat, lon, lo=0, hi=1e9):
    p = np.array([(lon - LO0) * KX, (lat - LA0) * K]); d = np.hypot(*(XY - p).T); s = np.arange(len(A)) * STEP; d = np.where((s >= lo) & (s <= hi), d, 1e9); i = int(d.argmin()); r = A[i]; v = p - XY[i]; return i * STEP, float(d[i]), float(v[0] * r[3] - v[1] * r[4])


@functools.lru_cache(None)
def land():
    from citylib.grid_edit import Grid
    return Grid(os.path.join(ROOT, 'routes/scenes/transfagarasan-terrain.grid.bin.gz'))


@functools.lru_cache(None)
def _fine():
    G = land(); return {b: k for k, b in enumerate(G.H['fine']['blocks'])}


def ground(lat, lon):
    G = land(); H, F = G.H, G.H['fine']; j = (H['north'] - lat) / (H['north'] - H['south']) * (F['ny'] - 1); i = (lon - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); b = int(j // F['block']) * F['bnx'] + int(i // F['block'])
    if b in _fine(): a = G.fine[_fine()[b]]; j -= j // F['block'] * F['block']; i -= i // F['block'] * F['block']
    else: a = G.coarse; j /= H['coarse']['step']; i /= H['coarse']['step']
    y, x = min(int(j), a.shape[0] - 2), min(int(i), a.shape[1] - 2); v, u = j - y, i - x; return float((a[y, x] * (1 - u) + a[y, x + 1] * u) * (1 - v) + (a[y + 1, x] * (1 - u) + a[y + 1, x + 1] * u) * v)


def beside(m, right): return ground(*at(m, right)) - h(m)      # the land there above (+) or below (−) the road
def uphill(m, out=16): return 'right' if beside(m, out) > beside(m, -out) else 'left'


def rise(m, right, r):      # how far the land rises within r metres of a spot beside the road, and how near the road's middle that comes (any part of the road)
    H = [ground(*at(m + r * math.cos(a), right + r * math.sin(a))) for a in np.arange(0, 6.28, .785)] + [ground(*at(m, right))]; la, lo = at(m, right); return max(H) - min(H), metre(la, lo)[1]


@functools.lru_cache(None)
def level(m, side, lat, r, reach=24, most=1.6, out=7, wide=None):      # the most level spot for a thing of radius r near metre m on that side: (metre, metres out), or None
    sg = 1 if side == 'right' else -1; best = None
    for dm in range(-reach, reach + 1, 4):
        for dl in range(-3, out + 1, 2):
            l = max(lat + dl, 4.6 + (wide or r))
            if not 0 < m + dm < END: continue
            k, near = rise(m + dm, sg * l, r)
            if near < 4.4 + (wide or r) * .95: continue
            q = k + abs(dm) * .012 + abs(dl) * .05
            if best is None or q < best[0]: best = (q, k, m + dm, l)
    return (best[2], best[3]) if best and best[1] <= most else None


@functools.lru_cache(None)
def legs():      # the metres of the bends, and for each stretch between two of them how far the land on its right stands over that on its left
    import importlib.util as u; q = u.spec_from_file_location('sv', os.path.join(HERE, '__init__.py')); m = u.module_from_spec(q); q.loader.exec_module(m); return np.array(m.BENDS)
def side_up(m):      # the land on the right over that on the left, 14 m out; close to a bend as it is a little way along the same leg, for at the bend itself neither side is the hill's
    B = legs(); i = int(np.abs(B - m).argmin()); b = float(B[i])
    if m > 11400 and abs(m - b) < 42:
        far = 46 if m >= b else -46; o = B[i + 1] if m >= b and i + 1 < len(B) else B[i - 1] if m < b and i else None
        if o is not None and abs(o - b) < 92: far = (o - b) / 2
        m = b + float(far)
    return beside(m, 14) - beside(m, -14)

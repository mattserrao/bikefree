"""The ride in the ride's own metres: at(m, right) → (lat, lon), ele(m), head(m), near(lat, lon) → (metres off, metres along, −1 left or 1 right, the road's height there).
From line.json.gz, the line the app draws.      python3 tools/lemmon/way.py      (writes it again; only if the road itself changes)"""
import gzip, json, math, os, subprocess
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'line.json.gz'); R = 6378137 * math.pi / 180
if __name__ == '__main__': open(FILE, 'wb').write(gzip.compress(subprocess.run(['node', os.path.join(HERE, 'frames.mjs')], capture_output=True, check=True).stdout, 9, mtime=0))
_L = json.loads(gzip.decompress(open(FILE, 'rb').read())); P = np.array(_L['rows']); END = (len(P) - 1) * 2; LA0 = 32.3700; KX = R * math.cos(math.radians(LA0)); Q = np.c_[P[:, 1] * KX, P[:, 0] * R]; H = P[:, 2]
_k = 3; D = np.roll(Q, -_k, 0) - np.roll(Q, _k, 0); D[:_k], D[-_k:] = D[_k], D[-_k - 1]; D = D / np.hypot(*D.T)[:, None]; TREE = cKDTree(Q)


def _i(m): return int(np.clip(round(m / 2), 0, len(P) - 1))
def ele(m): return float(H[_i(m)])
def head(m): i = _i(m); return math.degrees(math.atan2(D[i, 0], D[i, 1])) % 360
def at(m, right=0.): i = _i(m); return round(float(Q[i, 1] - D[i, 0] * right) / R, 7), round(float(Q[i, 0] + D[i, 1] * right) / KX, 7)
def xy(la, lo): return np.asarray(lo) * KX, np.asarray(la) * R
def ll(x, y): return round(float(y) / R, 7), round(float(x) / KX, 7)
def off(la, lo, m): """a place, seen from metre m: (metres away, degrees right of straight ahead)"""; i = _i(m); x, y = lo * KX - Q[i, 0], la * R - Q[i, 1]; return math.hypot(x, y), (math.degrees(math.atan2(x, y)) - head(m) + 180) % 360 - 180
def ll7(x, y): return round(float(y) / R, 7), round(float(x) / KX, 7)
def bend(m, d=13): return abs((head(m + d) - head(m - d) + 180) % 360 - 180)


def near(la, lo):
    p = np.c_[np.ravel(lo) * KX, np.ravel(la) * R]; r, i = TREE.query(p); v = p - Q[i]; return r, i * 2., np.where(D[i, 0] * v[:, 1] - D[i, 1] * v[:, 0] > 0, -1, 1), H[i]


_G = {}
def ground(la, lo):
    """the shaped land's height at a place (the fine grid, else the coarse)"""
    from citylib.grid_edit import Grid
    if not _G: g = _G['g'] = Grid(os.path.join(HERE, '../../routes/scenes/lemmon-terrain.grid.bin.gz')); _G['b'] = {b: k for k, b in enumerate(g.H['fine']['blocks'])}
    g = _G['g']; H, F = g.H, g.H['fine']; y, x = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1), (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); j, i = int(y), int(x); k = _G['b'].get(j // 64 * F['bnx'] + i // 64); a, q = (g.fine[k], 64) if k is not None else (g.coarse, H['coarse']['step'])
    if k is None: y, x = y / q, x / q; j, i = int(y), int(x); v, u = y - j, x - i
    else: v, u = y - j, x - i; j, i = j % 64, i % 64
    return float((a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v)
def level(m, side, lat, reach, along=26, out=9):
    """the levelest place near metre m, `lat` out: (metre, metres out), for something `reach` metres round"""
    sg = -1 if side == 'left' else 1; best = None
    for dm in range(-along, along + 1, 13):
        for dl in range(0, out + 1, 3):
            z = [ground(*at(m + dm + a, sg * (lat + dl + b))) for a, b in ((0, 0), (reach, 0), (-reach, 0), (0, reach), (0, -reach))]; q = (round(max(z) - min(z) + .012 * abs(dm) + .03 * dl, 3), m + dm, lat + dl)
            if best is None or q < best: best = q
    return best[1], best[2]
def sink(m, side, lat, reach):
    """how far to let a boulder down so that no side of it hangs in the air"""
    sg = -1 if side == 'left' else 1; z = [ground(*at(m + a, sg * (lat + b))) for a, b in ((0, 0), (reach, 0), (-reach, 0), (0, reach), (0, -reach))]; return round(max(-1.2, (min(z) - z[0]) * .7), 2)

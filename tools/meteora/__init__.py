"""[meteora treatment, 25 Dec 2026] Meteora's own parts, called at the end of meteora() in tools/greece_scenes.py: each file has apply(S, api).
towers.py (where every rock tower stands and its shape), ground.py (the land under them), rock_kit.py (towers and monasteries → models/meteora/rock.json), street_kit.py (small things → models/meteora/street.json),
line.json (the road as the ride draws it, from tools/meteora/frames.mjs); light.py, towns.py, climb.py, highroad.py, down.py, square.py: the chapters."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K = 6378137 * math.pi / 180


class Road:
    """The road in metres as the rider counts them: at(m, right) → (lat, lon); ele(m); head(m); near(lat, lon) → (metres off, metres along, −1 left or 1 right, the road's height)."""
    def __init__(s):
        from scipy.spatial import cKDTree
        d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'line.json'))); s.la0, s.lo0 = d['mid']; s.kx = K * math.cos(math.radians(s.la0)); s.step = d['stepM']; a = np.array(d['line'], float) / 100; s.q = a[:, :2]; s.h = a[:, 2]; s.end = d['endM']
        t = np.gradient(s.q, axis=0); s.d = t / np.hypot(*t.T)[:, None]; s.m = np.arange(len(a)) * s.step; s.tree = cKDTree(s.q)
    def xy(s, la, lo): return (np.asarray(lo) - s.lo0) * s.kx, (np.asarray(la) - s.la0) * K
    def ll(s, x, y): return s.la0 + np.asarray(y) / K, s.lo0 + np.asarray(x) / s.kx
    def _p(s, m): f = min(max(m / s.step, 0), len(s.m) - 1.001); i = int(f); return i, f - i
    def ele(s, m): i, f = s._p(m); return float(s.h[i] * (1 - f) + s.h[i + 1] * f)
    def head(s, m): i, f = s._p(m); return math.degrees(math.atan2(s.d[i, 0], s.d[i, 1])) % 360
    def pos(s, m, right=0.): i, f = s._p(m); p = s.q[i] * (1 - f) + s.q[i + 1] * f; d = s.d[i]; return p[0] + d[1] * right, p[1] - d[0] * right
    def at(s, m, right=0.): la, lo = s.ll(*s.pos(m, right)); return round(float(la), 7), round(float(lo), 7)
    def near(s, la, lo):
        x, y = s.xy(la, lo); p = np.c_[np.ravel(x), np.ravel(y)]; r, i = s.tree.query(p); v = p - s.q[i]; side = np.where(s.d[i, 0] * v[:, 1] - s.d[i, 1] * v[:, 0] > 0, -1, 1); n = np.shape(x); return r.reshape(n), s.m[i].reshape(n), side.reshape(n), s.h[i].reshape(n)


class Land:
    """The ground as it is baked (routes/scenes/meteora-terrain.grid.bin.gz): at(lat, lon) → metres above the sea. Beside the road the game sets it to the road."""
    def __init__(s):
        from citylib.grid_edit import Grid
        s.G = Grid(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'routes/scenes/meteora-terrain.grid.bin.gz')); s.F = {b: k for k, b in enumerate(s.G.H['fine']['blocks'])}
    def at(s, la, lo):
        H, F = s.G.H, s.G.H['fine']; j = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1); i = (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); B = F['block']; b = int(j // B) * F['bnx'] + int(i // B); k = s.F.get(b)
        a = s.G.fine[k] if k is not None else s.G.coarse; q, p = (j % B, i % B) if k is not None else (j / H['coarse']['step'], i / H['coarse']['step']); y, x = min(int(q), a.shape[0] - 2), min(int(p), a.shape[1] - 2); f, g = q - y, p - x
        return float((a[y, x] * (1 - g) + a[y, x + 1] * g) * (1 - f) + (a[y + 1, x] * (1 - g) + a[y + 1, x + 1] * g) * f)


PARTS = ('towns', 'towers', 'climb', 'highroad', 'down', 'square', 'light')


def dress(S, api):
    import importlib
    api['W'] = Road()
    for p in PARTS:
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'{p}.py')): importlib.import_module(f'meteora.{p}').apply(S, api)
    return S

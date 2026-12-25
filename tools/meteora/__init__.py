"""[meteora treatment, 25 Dec 2026] Meteora's own parts, called at the end of meteora() in tools/greece_scenes.py: each file has apply(S, api).
towers.py (where every rock tower stands and its shape), ground.py (the land under them), rock_kit.py (towers and monasteries → models/meteora/rock.json), street_kit.py (small things → models/meteora/street.json),
line.json (the road as the ride draws it, from tools/meteora/frames.mjs); light.py, towns.py, climb.py, highroad.py, down.py, square.py: the chapters."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K = 6378137 * math.pi / 180; SQUARE = (50, 38)      # the square's middle: metre, metres right of the road (straight ahead from the finish)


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


MONTH = {'shirts': ['#8a4a34', '#5f6b4a', '#e2d8c4', '#3f5a72', '#a8432f', '#4a4844', '#c9a24a', '#2f6a66', '#7a4a5a', '#c98a34'], 'pants': ['#3a3f45', '#4c4540', '#6b5d4e', '#2f3a4a', '#7a6a55'], 'jackets': .7, 'hoodies': .22, 'beanies': .14, 'caps': .12, 'skirts': 0, 'shorts': 0, 'sleeves': 1, 'packs': .08}      # (clothes for a cool October morning)


def kit(S): return S.setdefault('roadKit', {'kit': 'models/meteora/street.json', 'items': [], 'lie': {'xerolithia0': 4, 'xerolithia1': 4, 'ampeli0': 8, 'ampeli1': 8, 'vamvaki': 8}})['items']
def put_ll(S, asset, la, lo, compass, **o): kit(S).append({'asset': asset, 'll': [round(float(la), 7), round(float(lo), 7)], 'yaw': round(-compass % 360, 1), **o})
def people(S, *Q):
    for m, side, lat, along, n, pose, face in Q: S.setdefault('roadsidePeople', []).append({'atM': m, 'side': side, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, 'face': face, 'look': MONTH})
WIDE = (9.2, 8.2, 10.4, 7.4, 9.6, 8.8, 8.4, 8.6)      # how wide each house of the street kit is
def houses(S, W, a, b, side, lat=8.6, seed=0, gap=(.5, 3.5), wall=True, of=(0, 1, 2, 3, 4, 5, 7), skip=()):
    """a row of houses along the road from a to b, low stone walls where one stands apart from the next"""
    import random
    R = random.Random(seed); m, last, gone = a, None, None; I = kit(S)
    while m < b - 6:
        k = R.choice([q for q in of if q != last]); last = k; w = WIDE[k]; c = m + w / 2; g = R.uniform(*gap)
        if m + w > b + 1: break
        if any(x < c < y for x, y in skip): m += w; gone = None; continue
        I.append({'asset': f'spiti{k}', 'atM': round(c, 1), 'side': side, 'lat': round(lat + R.uniform(0, .5), 2), 'foot': False})
        if gone and gone[1] > 1.6 and wall: I.append({'asset': f'xerolithia{k % 2}', 'atM': round(gone[0] + gone[1] / 2, 1), 'side': side, 'lat': lat + .6, 'scale': round(min(1, gone[1] / 4 + .08), 2), 'foot': False})      # (a wall only between two houses)
        gone = (m + w, g); m += w + g


def gentle(rows, most=.50):
    """rows of trees cut into short pieces, each only as wide as the ground beside it is not steep: a trunk on a sheer bank hangs in the air"""
    W, G, out = Road(), Land(), []
    for t in rows:
        lo, hi = t['lateralM'], t.get('latToM', t['lateralM'] + (t.get('rows', 1) - 1) * t.get('rowM', 0)); n = max(1, round((t['toM'] - t['fromM']) / 30)) if t['toM'] - t['fromM'] > 30 else 1; step = (t['toM'] - t['fromM']) / n
        for sd in (('left', 'right') if t.get('side', 'both') == 'both' else (t['side'],)):
            run = None
            for i in range(n):
                a, b = t['fromM'] + i * step, t['fromM'] + (i + 1) * step; far = lo - 3
                for q in range(int(lo) - 2, int(hi) + 4, 2):
                    if max(abs(G.at(*W.at(m, (q + 2) * (1 if sd == 'right' else -1))) - G.at(*W.at(m, (q - 2) * (1 if sd == 'right' else -1)))) / 4 for m in (a, (a + b) / 2, b)) > most: break
                    far = q
                wide = min(hi, far); ok = wide >= lo; k = round(wide) if ok and 'latToM' in t else None
                if run and ok and run.get('latToM') == k: run['toM'] = round(b, 1); continue
                run = {**t, 'fromM': round(a, 1), 'toM': round(b, 1), 'side': sd, **({'latToM': k} if k else {})} if ok else None
                if run: out.append(run)
    return out


PARTS = ('towns', 'towers', 'climb', 'highroad', 'down', 'square', 'light')


def dress(S, api):
    import importlib
    api['W'] = Road()
    for p in PARTS:
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'{p}.py')): importlib.import_module(f'meteora.{p}').apply(S, api)
    S['treeRows'] = gentle(S['treeRows']); S['vegetation']['zones']['maxSlope'] = .55
    return S

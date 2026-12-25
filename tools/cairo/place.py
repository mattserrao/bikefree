"""[cairo, 25 Dec 2026] Setting things down: everything of ours stands in the scene's one batch (scene "street"), at a place of the plan, looking some way, at a height of the plan. Houses side by side; a grid that keeps one from another and all of them off the road."""
import math, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from . import plan as P
from .plan import L, at, find, height, off, way
ROAD = LineString(L); ITEMS = []; R = random.Random(2512)
N8 = lambda v: np.array(v, float) / np.hypot(*v)
_g = {}
def ground(p):      # the land's height at a place, read from the plan's own land in squares of 200 m
    x, y = float(p[0]), float(p[1]); k = (int(x // 200), int(y // 200))
    if k not in _g: xs, ys, H = P.land(k[0] * 200, k[0] * 200 + 205, k[1] * 200 - 5, k[1] * 200 + 200, 5); _g[k] = (xs[0], ys[0], H)
    x0, y1, H = _g[k]; i, j = (x - x0) / 5, (y1 - y) / 5; a, b = int(min(H.shape[1] - 2, max(0, i))), int(min(H.shape[0] - 2, max(0, j))); u, v = min(1, max(0, i - a)), min(1, max(0, j - b)); return float((H[b, a] * (1 - u) + H[b, a + 1] * u) * (1 - v) + (H[b + 1, a] * (1 - u) + H[b + 1, a + 1] * u) * v)


def put(asset, p, f=(0, 1), y=None, **o):
    """asset at the map place p, its front looking along f (east, north); y None: on the land"""
    ITEMS.append({'asset': asset, 'p': (float(p[0]), float(p[1])), 'm': find(*p), 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), 'y': round(float(ground(p) if y is None else y), 2), **o})
def beside(asset, m, d, face='road', y='road', turn=0, along=0, **o):
    """asset d metres right of the road at metre m; it looks at the road, along it, back or away. y 'road': at the road's own height, 'land': on the land, or a number over the road"""
    u = way(m); r = np.array((u[1], -u[0])); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; a = math.radians(turn); f = np.array((f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a))); p = off(m, d, along); put(asset, p, f, None if y == 'land' else float(height(m)) + (.1 if y == 'road' else y), **o)
def foot(p, f, W, D, grow=0): f = N8(f); t = np.array((-f[1], f[0])); p = np.array(p, float); return Polygon([p + t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) - f * (D + grow), p + t * (W / 2 + grow) - f * (D + grow)])
class Grid:
    def __init__(s): s.c = {}
    def keys(s, g): x0, y0, x1, y1 = g.bounds; return [(i, j) for i in range(int(x0 // 60), int(x1 // 60) + 1) for j in range(int(y0 // 60), int(y1 // 60) + 1)]
    def add(s, g): [s.c.setdefault(k, []).append(g) for k in s.keys(g)]
    def hit(s, g, tol=.35): return any(o.intersects(g) and o.intersection(g).area > tol for k in s.keys(g) for o in s.c.get(k, ()))
G = Grid()
def row(line, side, names, colours, SIZE, gap=.04, road=5.0, seed=0, step=1.0, y=None):
    """houses wall to wall along the line, fronts on it, looking to its right (side 1) or left (−1); returns the gaps left between them"""
    rr = random.Random(seed); ln = LineString(line); t, last, lc = 0.0, [], []; holes, g0 = [], None
    while t < ln.length - 3:
        pick = [q for q in names if q not in last[-2:]] or list(names); rr.shuffle(pick); done = False
        for a in sorted(pick, key=lambda q: SIZE[q][0] + t > ln.length + .6):
            W, D = SIZE[a]
            if t + W > ln.length + 1.0: continue
            A, B = np.array(ln.interpolate(t).coords[0]), np.array(ln.interpolate(min(ln.length, t + W)).coords[0])
            if np.hypot(*(B - A)) < W * .6: continue
            u = N8(B - A); f = side * np.array((u[1], -u[0])); bow = max([0] + [-float((np.array(ln.interpolate(t + W * k).coords[0]) - A) @ f) for k in (.25, .5, .75)]); p = (A + B) / 2 - f * (bow + .02); g = foot(p, f, W - .1, D)
            if G.hit(g) or ROAD.distance(g) < road: continue
            c = rr.choice([q for q in colours if q not in lc[-3:]] or colours); m = find(*p); put(a, p, f, y=float(height(m)) + .1 if y is None else y, paint=c); G.add(g); last.append(a); lc.append(c)
            if g0 is not None: holes.append((g0, t)); g0 = None
            t += W + gap; done = True; break
        if not done:
            if g0 is None: g0 = t
            t += step
    if g0 is not None: holes.append((g0, ln.length))
    return holes, ln
def pts(a, b, d, step=2): f = d if callable(d) else (lambda m: d); return [tuple(off(m, f(m))) for m in np.arange(a, b + .1, step)]

"""Where things stand: on the map in plan.py's metres, no house on another, none in the road; put() turns them into the scene's roadKit. [roubaix treatment, 25 Dec 2026]"""
import math, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from . import plan, way
from .plan import L, S, at, off
ROAD = LineString(L[::4])
class Yard:
    """what is taken already"""
    def __init__(s): s.c = {}; s.items = []; s.log = []
    def keys(s, g): x0, y0, x1, y1 = g.bounds; return [(i, j) for i in range(int(x0 // 60), int(x1 // 60) + 1) for j in range(int(y0 // 60), int(y1 // 60) + 1)]
    def add(s, g): [s.c.setdefault(k, []).append(g) for k in s.keys(g)]
    def hit(s, g, tol=.3): return any(o.intersects(g) and o.intersection(g).area > tol for k in s.keys(g) for o in s.c.get(k, ()))
    def put(s, asset, p, f=(0, 1), m=None, **o):
        """asset at the map place p, its front looking along f (east, north)"""
        m = plan.find(*p) if m is None else m; f = np.array(f, float); s.items.append({'asset': asset, 'atM': way.m(m), 'll': way.ll(*p), **({'m_': float(m), 'p_': (float(p[0]), float(p[1]))} if asset[:4] in ('vl_h', 'rx_h') else {}), 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), **o})
    def beside(s, asset, m, d, face='road', turn=0, **o):
        """asset d metres right of the road at metre m; it looks at the road, along it (up the road), back, or away"""
        u = plan.way(m); r = np.array((u[1], -u[0])); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; a = math.radians(turn); f = np.array((f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a))); s.put(asset, off(m, d), f, m=m, **o)
def foot(p, f, W, D, grow=0): f = np.array(f, float) / np.hypot(*f); t = np.array((-f[1], f[0])); p = np.array(p, float); return Polygon([p + t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) - f * (D + grow), p + t * (W / 2 + grow) - f * (D + grow)])


def row(Y, line, side, names, SIZE, gap=.05, seed=0, road=5.0, step=2.0, skip=(), **o):
    """houses wall to wall along the line of points, fronts on it, looking to its right (1) or left (−1)"""
    rr = random.Random(seed); ln = LineString(line); t, last, n = 0.0, [], 0
    while t < ln.length - 3:
        pick = [q for q in names if q not in last[-2:]] or list(names); rr.shuffle(pick); done = False
        for a in pick:
            W, D = SIZE[a]
            if t + W > ln.length + .6: continue
            A, B = np.array(ln.interpolate(t).coords[0]), np.array(ln.interpolate(min(ln.length, t + W)).coords[0]); u = (B - A) / np.hypot(*(B - A)); f = side * np.array((u[1], -u[0])); bow = max([0] + [-float((np.array(ln.interpolate(t + W * k).coords[0]) - A) @ f) for k in (.25, .5, .75)]); p = (A + B) / 2 - f * (bow + .02); g = foot(p, f, W - .1, D)
            if bow > .9 or any(g.intersects(q) for q in skip) or Y.hit(g) or ROAD.distance(g) < road: continue
            Y.put(a, p, f, **o); Y.add(g); last.append(a); t += W + gap; n += 1; done = True; break
        if not done: t += step
    return n
def beside_line(a, b, d, step=3): return [tuple(off(m, d)) for m in np.arange(a, b + .1, step)]


def street(m, side, L_, hw=2.8, turn=0, name='Rue', bend=0):
    """a side street from the road's middle outward: for the avenue, and as a strip nothing may be built on"""
    u = plan.way(m); r = np.array((u[1], -u[0])) * side; a = math.radians(turn); d = np.array((r[0] * math.cos(a) - r[1] * math.sin(a), r[0] * math.sin(a) + r[1] * math.cos(a))); p = at(m); P = [p]
    for i in range(1, int(L_ / 5) + 1): b = math.radians(bend * i / (L_ / 5)); e = np.array((d[0] * math.cos(b) - d[1] * math.sin(b), d[0] * math.sin(b) + d[1] * math.cos(b))); P.append(P[-1] + e * 5)
    return {'s': way.m(m), 'side': side, 'name': name, 'hw': hw, 'L': L_, 'way': [[round(v, 1) for v in way.scene_xz(*q)] for q in P], 'cars': 0}, LineString(P)

"""Where everything stands. Buildings go up side by side along the streets, none on another, none in the road. plan.py's map, the ride's own metres (rd.py). [chicago, 28 Dec 2026, after tools/monaco/city.py]"""
import json, math, os, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from . import forms, houses, land, plan, rd, ways
from .land import ground
from .rd import *
from .rd import way
SIZE = forms.SIZE; T_ = ways.QTOP; ITEMS = []; N8 = lambda v: np.array(v, float) / np.hypot(*v)
BRICKS = ['#b4644c', '#9c5644', '#c07a5c', '#a8745c', '#8c4c40', '#c49a78', '#b08468', '#d0b090']; PALE = ['#efe6d4', '#e2d6bc', '#f4eee0', '#d8c8a8', '#e8dcc8', '#cfc4ae']; GREY = ['#d8d0c0', '#c8bca8', '#b87a62', '#e0d6c4', '#a86450', '#cbb498']
def foot(p, f, W, D, grow=0): f = N8(f); t = np.array((-f[1], f[0])); p = np.array(p, float); return Polygon([p + t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) - f * (D + grow), p + t * (W / 2 + grow) - f * (D + grow)])
def put(asset, p, f=(0, 1), y=None, **o):
    """asset at the map place p, its front looking along f (east, north), y over the lake"""
    ITEMS.append({'asset': asset, 'p': (float(p[0]), float(p[1])), 'm': find(*p), 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), 'y': round(float(ground(*p) if y is None else y), 2), **o})
def beside(asset, m, d, face='road', y=None, **o):
    u = way(m); r = rd.right(m); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; put(asset, off(m, d), f, height(m) + T_ if y is None else y, **o)
class Grid:
    def __init__(s): s.c = {}
    def keys(s, g): x0, y0, x1, y1 = g.bounds; return [(i, j) for i in range(int(x0 // 60), int(x1 // 60) + 1) for j in range(int(y0 // 60), int(y1 // 60) + 1)]
    def add(s, g): [s.c.setdefault(k, []).append(g) for k in s.keys(g)]
    def hit(s, g, tol=.35): return any(o.intersects(g) and o.intersection(g).area > tol for k in s.keys(g) for o in s.c.get(k, ()))
G = Grid(); WATER = land.RIVER.union(land.SOUTHBR)
def pts(a, b, d, step=3): return [tuple(off(m, d)) for m in np.arange(a, b + .1, step)]
def row(P, sd, names, colours, y=None, gap=.04, road=None, seed=0, step=1.5, ok=None):
    """buildings wall to wall along the line P, fronts on it, looking to its right (sd 1) or left (-1)"""
    rr = random.Random(seed); ln = LineString(P); t, last, lc, n = 0.0, [], [], 0
    while t < ln.length - 5:
        pick = [q for q in names if q not in last[-2:]] or list(names); rr.shuffle(pick); done = False
        for a in sorted(pick, key=lambda q: SIZE[q][0] + t > ln.length + .5):
            W, D = SIZE[a]
            if t + W > ln.length + .8: continue
            A, B = np.array(ln.interpolate(t).coords[0]), np.array(ln.interpolate(min(ln.length, t + W)).coords[0]); u = N8(B - A); f = sd * np.array((u[1], -u[0])); p = (A + B) / 2 - f * .02; g = foot(p, f, W - .1, D)
            if G.hit(g) or ROAD.distance(g) < (road or 7.2) or g.intersects(WATER) or (ok and not ok(a, p, f, g)): continue
            C = colours[a[:2]] if isinstance(colours, dict) else colours; c = rr.choice([q for q in C if q not in lc[-2:]]); h = y(p, f, W) if callable(y) else y if y is not None else height(find(*(p + f * 6))) + T_; put(a, p, f, h, paint=c); G.add(g); last.append(a); lc.append(c); t += W + gap; n += 1; done = True; break
        if not done: t += step
    return n
COL = {'cl': BRICKS, 'cs': PALE, 'cg': GREY}; TEST = True


def lay():
    if ITEMS: return ITEMS
    n = {}; front = lambda m, sd: ways.half(m) + ways.walk(m, sd)
    MIX = list(houses.LOFTS) + ['cs_1', 'cs_4']
    for sd in (-1, 1): n[f'wells{sd}'] = row(pts(8160, 8620, sd * front(8300, sd)), -sd, MIX, COL, seed=5 + sd)
    n['wacker'] = row(pts(11560, 12700, -23), 1, ['cs_1', 'cs_2', 'cs_3', 'cs_4', 'cs_5'], COL, y=10.6, road=9, seed=9)
    for i, m in enumerate(np.arange(8170, 8620, 24)): sd = 1 if i % 2 else -1; beside('st_lamp', m, sd * (ways.half(m) + 1.4), 'along')
    for i, m in enumerate(np.arange(ways.DOWN0 + 5.5, ways.DOWN1 - 1, 14.0)): beside('lo_amber' if i % 3 or abs(m - UNDER) < 30 else 'lo_green', m, -3.3 if i % 2 else 3.0, 'along', y=ways.CEIL - .42)
    print('  buildings', n, 'in all', len(ITEMS)); return ITEMS


def apply(S_, api):
    T = S_['street'] = {'name': 'City houses', 'shadow': {}, 'kit': 'models/chicago/city.json', 'kits': ['models/chicago/ways.json'], 'fade': .35, 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': []}; lay(); api['put'], api['beside'] = put, beside
    for n, p in json.load(open(os.path.join(plan.ROOT, 'tools/chicago/pieces.json'))).items(): put(n, p, (0, 1), y=0)
    C = ways.TRACK; LL = lambda p: [round(float(v), 7) for v in plan.ll(*p[:2])]
    for tr, o in ((2.1, 0), (2.1, 1500), (2.1, 3100), (-2.1, 700), (-2.1, 2300), (-2.1, 3900)):      # trains on both tracks, one every few hundred metres
        P = [(*C.off(s, tr), C.h(s) + 1.13) for s in np.arange(4, C.len - 4, 7)]; P = P if tr > 0 else P[::-1]; T['movers'].append({'kind': 'line', 'cars': ['el_cab', 'el_car', 'el_car', 'el_cab'], 'gapM': 14.9, 'path': [LL(p) for p in P], 'ys': [round(p[2], 2) for p in P], 'speed': 9, 'offsetM': o, 'restM': 60})
    if (li := __import__('importlib').util.find_spec('chicago.life')): __import__('chicago.life', fromlist=['x']).stand(api)
    for q in ITEMS: x, z = rd.xz(*q['p']); T['items'].append({'asset': q['asset'], 'atM': round(q['m'], 1), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [round(x, 2), round(z, 2)], 'yaw': q['yaw'], 'y': q['y'], 'foot': bool(q.get('foot', False)), **({'paint': q['paint']} if q.get('paint') else {}), **({'scale': q['scale']} if q.get('scale') else {})})
    print('  things', len(T['items']))

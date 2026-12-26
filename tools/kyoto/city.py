"""Where everything built stands: the houses wall to wall along the lanes, none on another, none in the road or the water; the sights in their own courts; roofs behind the streets and out to the hills. plan.py's metres; put() keeps the places, apply() turns them into the scene's own."""
import json, math, os, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from . import land, plan, road
from .plan import END, L, S, at, find, height, off, river, way
from .plan import GATES, MARKET0, HALL, LANE, BENDP, GION, SHIRA, HEIAN, TORII, PATH, NIGHT, BANK, KAMO, PALACE, WEAVE, TEA, KIN0, KINB, KIN1, CEDAR, STONE, NINNA, CHERRY, POND, FARMS, BAMBOO, QUAY, TOGE, FARB, LAST, FIN
ROAD = LineString(L); ITEMS, BOXES = [], []; N8 = lambda v: np.array(v, float) / np.hypot(*v); edge = road.edge
TOP = lambda m: height(m) + .25
CLOTH = ['#27406b', '#7a2430', '#2f5a48', '#c9702e', '#4a3560', '#d8c9a8', '#33393f', '#a8432e', '#1f5f74', '#8a6a2e']
_g = None
def ground(x, y):
    global _g
    if _g is None: from .ground import ground_at; _g = ground_at
    return _g(x, y)
def put(asset, p, f=(0, -1), y=None, **o):
    """asset at the map place p, its front looking along f; y its foot (else the land's)"""
    ITEMS.append({'asset': asset, 'p': (float(p[0]), float(p[1])), 'm': find(*p), 'yaw': (lambda v: 180.0 if v == -180 else v + 0.0)(round(math.degrees(math.atan2(-f[0], f[1])), 1)), 'y': round(float(ground(*p) if y is None else y), 2), **o})
def beside(asset, m, d, face='road', y=None, turn=0, dy=0, **o):
    """asset d metres right of the road at metre m, on the pavement's height; it looks at the road, along it, or away"""
    if asset[:3] == 'la_' and abs(d) < 6 and float(np.dot(way(m - 7), way(m + 7))) < .97: d += .8 * np.sign(d)      # (the ride cuts a tight bend a little: its lamps stand back)
    u = way(m); r = np.array((u[1], -u[0])); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; a = math.radians(turn); f = np.array((f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a))); put(asset, off(m, d), f, (TOP(m) if y is None else y) + dy, **o)
def foot(p, f, W, D, grow=0): f = N8(f); t = np.array((-f[1], f[0])); p = np.array(p, float); return Polygon([p + t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) - f * (D + grow), p + t * (W / 2 + grow) - f * (D + grow)])
class Grid:
    def __init__(s): s.c = {}
    def keys(s, g): x0, y0, x1, y1 = g.bounds; return [(i, j) for i in range(int(x0 // 60), int(x1 // 60) + 1) for j in range(int(y0 // 60), int(y1 // 60) + 1)]
    def add(s, g): [s.c.setdefault(k, []).append(g) for k in s.keys(g)]
    def hit(s, g, tol=.35): return any(o.intersects(g) and o.intersection(g).area > tol for k in s.keys(g) for o in s.c.get(k, ()))
G = Grid(); WATER = land.WET.buffer(1.0)
reserve = lambda g: G.add(g)
def clear(g, road_=5.0, water=True): return ROAD.distance(g) > road_ and not G.hit(g) and not (water and WATER.intersects(g) and WATER.intersection(g).area > .6)
def pts(a, b, sd, more=.1, step=3): return [tuple(off(m, sd * (edge(min(max(m, a + .1), b - .1), sd) + more))) for m in np.arange(a, b + .1, step)]
def row(P, side, names, SIZE, gap=.06, seed=0, step=1.2, near=None, water=True, cols=CLOTH, y=None, skip=(), W0=False):
    """houses wall to wall along the points P, fronts on them, looking to their right (side 1) or left (−1)"""
    rr = random.Random(seed); ln = LineString(P); t, last, n = 0.0, [], 0
    while t < ln.length - 3:
        pick = [q for q in names if q not in last[-3:]] or list(names); rr.shuffle(pick); done = False
        for a in pick:
            k = 1 if W0 else rr.choice((.93, 1, 1, 1.07, 1.14)); W, D = SIZE[a][0] * k, SIZE[a][1] * k
            if t + W > ln.length + .8: continue
            A, B = np.array(ln.interpolate(t).coords[0]), np.array(ln.interpolate(min(ln.length, t + W)).coords[0]); u = N8(B - A); f = side * np.array((u[1], -u[0])); bow = max([0] + [-float((np.array(ln.interpolate(t + W * k).coords[0]) - A) @ f) for k in (.25, .5, .75)]); p = (A + B) / 2 - f * (bow + .02); g = foot(p, f, W - .1, D)
            if any(g.intersects(s) for s in skip) or not clear(g, near or 4.0, water): continue
            m = find(*p); hs = TOP(m) if y is None else y; put(a, p, f, hs, paint=rr.choice(cols), **({'scale': k} if k != 1 else {})); G.add(g); BOXES.append(g); last.append(a); t += W + gap; n += 1; done = True; break
        if not done: t += step
    return n
def street(a, b, sd, names, SIZE, seed, more=.12, **k): return row(pts(a, b, sd, more), -sd, names, SIZE, seed=seed, **k)      # (along the ride: a house on its right looks left)


HOUSES = [f'ky_h{i}' for i in range(15)] + ['ky_kura3', 'ky_h14']; QUIET = ['ky_h14', 'ky_h12', 'ky_kura3', 'ky_h9', 'ky_h3', 'ky_h6', 'ky_h1', 'ky_h11', 'ky_h0', 'ky_h9', 'ky_kura2']; SHOPS = ['ky_h12', 'ky_h13', 'ky_h14', 'ky_kura3', 'ky_h0', 'ky_h2', 'ky_h4', 'ky_h5', 'ky_h7', 'ky_h8', 'ky_h10', 'ky_h1']; TEAH = [f'gi_t{i}' for i in range(6)]
LINE = N8(np.array(at(LANE[1] - 40)) - np.array(at(LANE[0] + 60))); PAGODA = np.array(at(BENDP - 30)) + LINE * 88; AV = N8(np.array(at(HEIAN[1] - 60)) - np.array(at(HEIAN[0] + 60))); SHRINE = np.array(at(HEIAN[1] - 30)) + AV * 92


EVENTS = [(700, 1, 'ev_garden'), (786, -1, 'ev_lane'), (872, 1, 'ev_bath'), (950, -1, 'ev_shrine'), (1030, 1, 'ev_lane'), (1100, -1, 'ev_yagura'), (1180, 1, 'ev_garden'), (1300, -1, 'ev_brew'), (1380, 1, 'ev_lane'), (1520, -1, 'ev_garden'), (1650, -1, 'ev_lane'),
          (1850, 1, 'ev_brew'), (1920, -1, 'ev_garden'), (1990, 1, 'ev_lane'), (2060, -1, 'ev_shrine'), (2130, 1, 'ev_yagura'), (2200, -1, 'ev_lane'), (2360, 1, 'ev_lane'), (2450, -1, 'ev_garden'), (2570, 1, 'ev_shrine'), (2670, -1, 'ev_lane'),
          (3050, -1, 'ev_lane'), (3140, 1, 'ev_garden'), (3250, -1, 'ev_shrine'), (3500, 1, 'ev_lane'), (3600, 1, 'ev_garden'), (3800, -1, 'ev_yagura'), (3870, 1, 'ev_lane'), (4590, 1, 'ev_garden'), (4670, -1, 'ev_lane'), (5890, 1, 'ev_shrine'), (5950, -1, 'ev_garden'), (6190, -1, 'ev_lane'), (6390, 1, 'ev_lane'),
          (7060, 1, 'ev_lane'), (7230, -1, 'ev_garden'), (7360, -1, 'ev_lane'), (7490, -1, 'ev_shrine'), (7640, -1, 'ev_bath'), (7930, -1, 'ev_lane'), (8040, 1, 'ev_garden'), (8140, -1, 'ev_yagura'), (8230, 1, 'ev_shrine'), (8310, -1, 'ev_lane'), (8450, 1, 'ev_brew'), (8520, -1, 'ev_garden'),
          (14330, -1, 'ev_garden'), (14410, 1, 'ev_lane'), (14490, -1, 'ev_shrine'), (14570, 1, 'ev_bath'), (14640, -1, 'ev_yagura')]
def lay():
    if ITEMS: return ITEMS
    from . import houses, forms; SZ = forms.SIZE; n = {}; R = random.Random(794); perp = lambda v: np.array((v[1], -v[0]))
    # ---- the sights first; what they need stays free
    reserve(LineString([tuple(at(m)) for m in np.arange(GATES[0] - 40, GATES[1] + 40, 6)]).buffer(16)); put('in_great', at(40), -way(40), height(40)); put('in_romon', at(88), -way(88), height(88) + .02)
    m = GATES[0]; k = 0
    while m < GATES[1]:
        if not 318 < m < 338: put(f'in_torii{(k * 3 + k // 5) % 4}', at(m), -way(m), height(m) - .02)
        m += 1.62; k += 1
    hm = (HALL[0] + HALL[1]) / 2; r = perp(way(hm)); c = off(hm, 42); put('ha_hall', c, -r, TOP(hm) + 1.0); reserve(Polygon([tuple(off(hm + a, l)) for a, l in ((-68, 5), (68, 5), (68, 62), (-68, 62))]))
    put('ya_pagoda', PAGODA, -LINE, height(BENDP) + .4, scale=1.6); reserve(Point(*PAGODA).buffer(27))
    put('he_torii', at(TORII), -way(TORII), height(TORII) - .1); reserve(Polygon([tuple(off(m_, l)) for m_, l in ((HEIAN[0] + 6, -22), (HEIAN[1] - 14, -22), (HEIAN[1] - 14, 22), (HEIAN[0] + 6, 22))]))
    put('he_gate', SHRINE, -AV, height(HEIAN[1]) + .9); q = perp(AV); reserve(Polygon([tuple(SHRINE + q * a + AV * b) for a, b in ((-46, -70), (46, -70), (46, 16), (-46, 16))]))
    # the palace: its wall and gate stand back from the road over raked gravel
    pm = (PALACE[0] + PALACE[1]) / 2; r = perp(way(pm)); reserve(Polygon([tuple(off(m_, l)) for m_, l in ((PALACE[0] + 14, 7.5), (PALACE[1] - 8, 7.5), (PALACE[1] - 8, 60), (PALACE[0] + 14, 60))])); put('pa_gate', off(pm, 21), -r, TOP(pm) + .8); W0 = 19.0
    for m_ in np.arange(PALACE[0] + 18, PALACE[1] - 10, 6.0):
        if abs(m_ - pm) > 9.5: beside('pa_wall', m_, W0)
    for e in (-9.2, 9.2): put('pa_wall', off(pm + e, W0 + .2), -r, TOP(pm))
    for s, e in ((-1, PALACE[0] + 15.2), (1, PALACE[1] - 7.4)):
        for d in np.arange(W0 + 3, 56, 6.0): put('pa_wall', off(e, d), way(e) * s, TOP(e))
    # the golden pavilion at the end of its straight, its long side to the rider who comes from the east
    kf = N8(np.array(at(KINB - 60)) - np.array(at(KINB - 200))); put('ki_kinkaku', land.PAV, -kf + np.array((0, -.45)), plan.W_KIN + 1.0, scale=1.5); reserve(Polygon([(-2016, 6440), (-2240, 6440), (-2240, 6085), (-2016, 6085)]))
    for a, b in ((-2098, 6262), (-2142, 6238), (-2066, 6190), (-2136, 6312)): put(f'ga_rocks{int(-a) % 3}', (a, b), (1, 0), plan.W_KIN + .35, scale=1.25 if a != -2098 else 1.7)
    # the stone garden and the temple gate
    r = perp(way(STONE)); reserve(Polygon([tuple(off(STONE + a, l)) for a, l in ((-34, 4.8), (34, 4.8), (34, 46), (-34, 46))])); put('ga_hall', off(STONE, 26), -r, TOP(STONE) + .6)
    o = np.array(off(STONE, 0)); w = np.array(way(STONE)); G0 = max(TOP(STONE + a) for a in (-24, 0, 24)) + .12; at_ = lambda a, d: o + w * a + r * d      # (one level bed laid by the square, clear of the ground under it)
    for a in (-18, -6, 6, 18):
        for d in (8.4, 16.4): put('ga_gravel', at_(a, d), -r, G0)
    for i, (a, d) in enumerate(((-17, 13), (-8, 19), (1, 11.5), (10, 18), (19, 13.5))): put(f'ga_rocks{i % 3}', at_(a, d), (1, i - 2), G0 + .03, scale=1.3 if i % 2 else 1.0)
    r = perp(way(NINNA)); reserve(Polygon([tuple(off(NINNA + a, l)) for a, l in ((-44, 6), (44, 6), (44, 52), (-44, 52))])); put('ni_gate', off(NINNA, 27), -r, TOP(NINNA) + 1.0)
    for e in np.arange(16, 43, 6.0): [put('pa_wall', off(NINNA + s * e, 24), -r, TOP(NINNA)) for s in (-1, 1)]
    # ---- what breaks the rows: one landmark a street, a garden, a side lane or a small shrine every hundred metres or so
    for m, sd, a in EVENTS:
        W, D = {'ev_brew': (13.6, 12), 'ev_bath': (10.6, 11), 'ev_yagura': (4.8, 5), 'ev_garden': (10.2, 9.2), 'ev_lane': (5.2, 18.2), 'ev_shrine': (7.8, 10.2)}[a]; back_ = {'ev_bath': 2.6, 'ev_brew': 1.0, 'ev_yagura': .3}.get(a, .2); p = off(m, sd * (edge(m, sd) + back_)); f = -sd * perp(way(m)); g = foot(p, f, W, D)
        if not clear(g, 4.3): print('  no room for', a, m); continue
        put(a, p, f, TOP(m), paint=CLOTH[int(m) % len(CLOTH)]); G.add(g); BOXES.append(g); n['breaks'] = n.get('breaks', 0) + 1
    # ---- the streets, chapter by chapter
    kw = dict(SIZE=SZ); two = lambda key, a, b, names, seed, **o: n.__setitem__(key, sum(street(a, b, sd, names, seed=seed + (sd > 0), **{**kw, **o}) for sd in (-1, 1)))
    n['start'] = sum(street(2, 62, sd, SHOPS, seed=1 + sd, more=3.2, **kw) for sd in (-1, 1)); two('market', MARKET0[0] + 8, 1240, SHOPS + ['ky_h3', 'ky_h6'], 10); two('to the hall', 1240, HALL[0] - 56, HOUSES + ['ky_kura'], 20); n['by the hall'] = street(HALL[0] - 54, HALL[1] + 62, -1, QUIET + ['ky_kura', 'ky_h8'], seed=22, **kw); two('brewers', HALL[1] + 62, LANE[0] - 22, ['ky_kura', 'ky_kura2', 'ky_h8', 'ky_h4', 'ky_kura', 'ky_h0', 'ky_h6'], 24)
    two('lane', LANE[0] - 18, BENDP - 20, ['ky_h1', 'ky_h3', 'ky_h5', 'ky_h9', 'ky_h10', 'ky_h11', 'ky_h0', 'ky_h7', 'gi_t3'], 30); two('below the pagoda', BENDP + 14, GION[0] - 30, QUIET, 34); two('gion', GION[0] - 28, GION[1] - 6, TEAH, 36)
    n['shirakawa'] = street(GION[1] + 24, SHIRA[1] + 6, 1, TEAH + ['ky_h1'], seed=40, **kw) + row([tuple(off(m, -16.8)) for m in np.arange(SHIRA[0], SHIRA[1] - 30, 3)], 1, TEAH, SZ, seed=41, near=14, water=False)
    u = land._u; nl = np.array((-u[1], u[0])); n['shirakawa'] += row([tuple(np.array(land._a) - u * d + nl * 5.5) for d in range(62, -1, -3)], 1, TEAH, SZ, seed=42, near=9, water=False, y=TOP(SHIRA[0])) + row([tuple(np.array(land._a) - u * d - nl * 5.5) for d in range(62, 6, -3)], -1, TEAH, SZ, seed=43, near=4.2, water=False, y=TOP(SHIRA[0])) + row([tuple(np.array(land._b) + u * d + nl * 5.5) for d in range(4, 130, 3)], 1, TEAH, SZ, seed=44, near=6.2, water=False, y=TOP(SHIRA[1])) + row([tuple(np.array(land._b) + u * d - nl * 5.5) for d in range(4, 130, 3)], -1, TEAH, SZ, seed=45, near=6.2, water=False, y=TOP(SHIRA[1]))
    two('to the torii', SHIRA[1] + 50, HEIAN[0] + 2, HOUSES, 50); two('to the canal', HEIAN[1] + 30, PATH[0] + 40, QUIET + ['ky_h8'], 54); n['canal'] = row([tuple(off(m, -25)) for m in np.arange(land.PATH0 + 6, PATH[1] - 20, 3)], 1, QUIET + ['ky_h8', 'ky_h4'], SZ, seed=57, near=20)
    two('to the night market', PATH[1] + 95, NIGHT[0], HOUSES, 60); two('night market', NIGHT[0] + 2, NIGHT[1] + 4, SHOPS, 62, more=3.3); kb = lambda P, sd, seed: row(P, sd, TEAH + ['ky_h4', 'ky_h8', 'ky_h1'], SZ, seed=seed, near=9, y=height(KAMO - 60) + .1)
    n['kamo'] = kb([(208 + (y - 4985) * .128 - 7, y) for y in np.arange(5016, 5420, 4.)], 1, 92) + kb([(208 + (y - 4985) * .152 - 7, y) for y in np.arange(4720, 4972, 4.)], 1, 93) + kb([(306 + (y - 4990) * .14 + 7, y) for y in np.arange(4974, 4720, -4.)], 1, 94)
    n['bank'] = street(NIGHT[1] + 30, BANK[1] + 2, -1, TEAH + ['ky_h4', 'ky_h8'], seed=64, **kw)
    two('over the bridge', KAMO + 50, PALACE[0] + 12, HOUSES, 66); n['palace'] = street(PALACE[0] + 12, PALACE[1] + 6, -1, HOUSES + ['ky_kura'], seed=68, **kw); two('weavers', PALACE[1] + 34, WEAVE[1] + 26, ['ky_h3', 'ky_h6', 'ky_h9', 'ky_h0', 'ky_h11', 'ky_h10', 'ky_kura2'], 70); two('uphill', WEAVE[1] + 30, TEA[0] + 10, QUIET, 72)
    two('to the pavilion', TEA[1] - 20, KIN0 + 60, SHOPS, 76); two('to the river', BAMBOO[1] + 14, QUAY[0] - 60, QUIET + ['gi_t2', 'ky_h8'], 80); n['quay'] = street(QUAY[0] - 40, QUAY[1] + 2, -1, TEAH + ['ky_h8', 'ky_h4', 'ky_h2'], seed=84, **kw)
    # ---- gaps in the rows: a garden wall, a gate, a storehouse's side
    town = [(12, 60), (MARKET0[0] + 8, HALL[0] - 56), (HALL[1] + 4, HALL[1] + 60), (HALL[1] + 62, BENDP - 16), (BENDP + 12, HEIAN[0]), (HEIAN[1] + 30, PATH[0] + 44), (PATH[1] + 4, PATH[1] + 73), (PATH[1] + 95, NIGHT[1] + 4), (NIGHT[1] + 30, KAMO - 52), (KAMO + 50, PALACE[1] + 6), (PALACE[1] + 34, TEA[0] + 14), (TEA[1] - 20, KIN0 + 62), (BAMBOO[1] + 14, QUAY[0] - 62), (QUAY[0] - 62, QUAY[1] + 4)]; w = 0
    for a, b in town:
        for sd in ((-1,) if a in (QUAY[0] - 62, NIGHT[1] + 30) else (-1, 1)):
            for wide, more, name in ((4.2, .9, 'ky_gate'), (5.0, .6, 'ky_wall'), (5.0, 1.0, 'ky_fence'), (1.8, 1.6, 'ky_wall2')):
                for m in np.arange(a + 1, b, 1.0 if wide > 2 else .5):
                    ex = 3.3 if NIGHT[0] < m < NIGHT[1] or m < 62 else 0; p = off(m, sd * (edge(m, sd) + more + ex)); f = -sd * perp(way(m)); g = foot(p, f, wide, .5 if name != 'ky_gate' else 3.0)
                    if name == 'ky_gate' and (int(m) % 3): continue
                    if clear(g, 4.0, True): put(name, p, f, TOP(m)); G.add(g); w += 1
    n['walls'] = w
    # ---- the town behind
    n['behind'], n['far'] = behind(SZ), afar(); print('  houses', n, 'in all', len(ITEMS)); return ITEMS


def flat(x, y, W, D): h = [ground(x + a * W / 2, y + b * D / 2) for a in (-1, 0, 1) for b in (-1, 0, 1)]; return max(h) - min(h), min(h)
GREEN = land.GREEN
def behind(SZ):
    k = 0; rr = random.Random(77); near = ROAD.buffer(92); inn = ROAD.buffer(12); x0, y0, x1, y1 = near.bounds
    for y in np.arange(y0, y1, 9):
        for x in np.arange(x0, x1, 9):
            p = np.array((x + rr.uniform(-2, 2), y + rr.uniform(-2, 2))); P = Point(*p)
            if not near.contains(P) or inn.contains(P) or GREEN.contains(P): continue
            m = find(*p); a = math.radians(90 - plan.head(m)) + rr.choice((0, math.pi / 2, math.pi)); f = np.array((math.cos(a), math.sin(a)))
            for q in rr.sample(['ky_b0', 'ky_b1', 'ky_b2', 'ky_b3'], 4):
                g = foot(p, f, *SZ[q])
                if clear(g, 11.5) and not GREEN.intersects(g):
                    c = g.centroid; d, lo = flat(c.x, c.y, SZ[q][0], SZ[q][0])
                    if d > 3.4: continue
                    put(q, p, f, lo + .15 + d * .35, reach=1); G.add(g); k += 1; break
    return k
def afar():
    k = 0; rr = random.Random(78); near = ROAD.buffer(100); x0, y0, x1, y1 = ROAD.buffer(1500).bounds
    for y in np.arange(y0, y1, 80):
        for x in np.arange(x0, x1, 100):
            p = Point(x, y); d = ROAD.distance(p)
            if d < 142 or d > 1500 or GREEN.distance(p) < 48 or land.WET.distance(p) < 56: continue
            e, lo = flat(x, y, 92, 72)
            if e > 6: continue
            put(f'ky_far{rr.randrange(4)}', (x, y), (rr.choice((-1, 1)) * .06, rr.choice((-1, 1))), lo + e * .4); k += 1
    return k


def apply(S_, api):
    from .way import scene_xz
    T = S_.setdefault('street', {'name': 'City houses', 'kit': 'models/kyoto/town.json', 'kits': [f'models/kyoto/{q}.json' for q in ('sights', 'things', 'ways')], 'fade': True, 'shadow': {}, 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': []}); lay(); api.update(put=put, beside=beside, G=G)
    for n, p in json.load(open(os.path.join(plan.ROOT, 'tools/kyoto/pieces.json'))).items(): put(n, p, (0, 1), 0)
    from . import dress
    dress.stand(api)
    for q in ITEMS: x, z = scene_xz(*q['p']); T['items'].append({'asset': q['asset'], 'atM': api['m'](q['m']), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [x, z], 'yaw': q['yaw'], 'y': q['y'], 'foot': bool(q.get('foot', False)), **({'paint': q['paint']} if q.get('paint') else {}), **({'scale': q['scale']} if q.get('scale') else {})})
    print('  things', len(T['items']))

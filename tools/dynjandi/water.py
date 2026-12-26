"""Dynjandi: the wide veil in its wall, the five smaller falls of the Dynjandisá below it, the rainbow in the spray, and the tarn that mirrors the sky."""
import math
from dynjandi import land, plan
from dynjandi.squeeze import ll
at = lambda x, y: [round(float(v), 6) for v in ll(x, y)]


def veil(): return {'at': at(*plan.FALL['lip']), 'bearing': plan.FALL['bearing'], 'line': plan.LINE, 'beds': 23, 'bankM': 30, 'jointM': 4.6, 'deepM': 1.0, 'color': '#1b1918', 'color2': '#3b352f', 'full': .6, 'seed': 5}


def cascades():
    """the brooks that come down the hillsides: white water that lies on the ground as it is (mountainRoad.waterfalls), and the bed that takes it under the road"""
    from dynjandi import way as W; falls, brooks = [], []
    for m, sd, foot, width, up in plan.CASCADES:
        la, lo = W.at(m, sd * (foot + 4)); falls.append({'name': f'Brook {m}', 'lat': la, 'lon': lo, 'upM': up, 'downM': 30, 'widthM': width, 'wetM': 6, 'bold': .95, 'liftM': {1950: 3.4, 19380: 3.0}.get(m, 1.5)})
        if foot < 60: brooks.append({'name': f'Brook {m}', 'path': [[round(v, 6) for v in W.at(m + 2.6 * math.sin(q / 9.), sd * q)] for q in (foot + 1, foot - 6, foot - 13, 15, 8, 0, -8, -15, -26, -38, -52, -68, -88, -110)], 'widthM': round(width * .42, 1), 'beck': .9, 'bedM': .7, 'bank': False})
    return falls, brooks


def walls():
    """the mountain wall on both sides of it, as beds of basalt"""
    f = lambda s, u: at(*land.fall_xy(s, u)); o = {'into': (plan.FALL['bearing'] + 180) % 360, 'reachM': 330, 'steep': .72, 'bare': True, 'merge': .4, 'bedM': 5.2, 'jointM': 13, 'deepM': 1.7, 'wet': .55, 'color': '#1f1b19', 'color2': '#4b413a', 'rim': '#3d3733', 'stepM': 4}
    return [{**o, 'from': f(150, -330), 'to': f(150, -30), 'low': 62, 'high': 262, 'seed': 31}, {**o, 'from': f(150, 30), 'to': f(150, 520), 'low': 62, 'high': 262, 'seed': 32}]


def pool():
    """the stream above the lip, and the white water at the foot, its spray and the rainbow in it"""
    P = lambda s, y, wide, n, size, rise, thick=.12, drift=(10, 0): {'along': s, 'y': y, 'n': n, 'wide': wide, 'size': size, 'rise': rise, 'thick': thick, 'drift': list(drift), 'rate': .06, 'across': 0}; E = lambda s, h, w: [s, h, w, w + 6, w + 6, 0]
    return [{'name': 'Dynjandi, its foot', 'at': at(*plan.FALL['lip']), 'bearing': plan.FALL['bearing'], 'rock': False, 'line': [E(80, 52.0, 78), E(84, 51.4, 78), E(92, 50.6, 74), E(100, 50.2, 60), E(112, 49.8, 44), E(126, 49.5, 34)], 'bedM': 3, 'pool': '#3c5259', 'foam': 1, 'flood': .75, 'foamM': 40, 'seed': 5, 'tuck': True,
             'spray': [P(24, 160, 80, 14, 10, 12, .09), P(52, 104, 110, 18, 13, 16, .09), P(94, 51, 150, 46, 18, 30, .13, (22, 0))], 'bow': {'sun': [9, 340], 'along': 150, 'y': 120, 'across': 0, 'size': 640, 'from': at(0, 60), 'nearM': 1500, 'strength': .55, 'footY': 30}}]


def level(name):
    from dynjandi import way as W; t = next(q for q in plan.TARNS if q[0] == name); return round(W.ele(t[1]) - t[6], 2)


def small():
    """the river below: each fall a short line of its own, the still water between them in the same lines"""
    R = plan.RIVER; out = []
    for i in range(1, len(R) - 3, 2):
        a, b, c = R[i], R[i + 1], R[i + 2]; p = R[i - 1]; dx, dy = c[0] - p[0], c[1] - p[1]; bear = math.degrees(math.atan2(dx, dy)) % 360; n = math.hypot(dx, dy); f = (dx / n, dy / n); s = lambda q: (q[0] - a[0]) * f[0] + (q[1] - a[1]) * f[1]
        w = a[2]; line = [[s(p) + (4 if i > 1 else 0), p[3] + .1, p[2] if i > 1 else 22, 0, 0, 0], [-7, a[3] + .15, w, 0, 0, 0], [0, a[3], w, 0, 0, 0], [1.4, (a[3] + b[3]) / 2 + .5, w * 1.05, 0, 0, 0], [3.6, (a[3] + b[3]) / 2, w * 1.08, 0, 0, 0], [5.2, b[3], w * 1.1, 0, 0, 0], [16, b[3] - .1, w, 0, 0, 0], [s(c) + 1, c[3] + .05, c[2], 0, 0, 0]]
        for q in line: q[3] = q[2] + 9; q[4] = q[2] + 9
        out.append({'name': f'Dynjandisá {len(out) + 1}', 'at': at(a[0], a[1]), 'bearing': round(bear, 1), 'line': [[round(v, 2) for v in q] for q in line], 'bedM': 1.9, 'jointM': 3.4, 'deepM': .9, 'color': '#232120', 'color2': '#4d4741', 'pool': '#2c464e', 'foam': .75, 'foamM': 14, 'seed': 7 + i, 'tuck': True, 'spray': [{'along': 7, 'y': b[3] + .5, 'n': 9, 'wide': w * 1.7, 'size': 4, 'rise': 4, 'thick': .11, 'drift': [4, 0], 'rate': .09, 'across': 0}]})
    return out


def apply(S, api):
    from dynjandi import way as W
    S['keepClear'] = True; S['viewLanes'] = [{'lat': W.at(m, sd * 22)[0], 'lon': W.at(m, sd * 22)[1], 'widthM': 24} for m, sd, *_ in plan.CASCADES]      # (the brooks stay in sight)
    S['veilWall'] = [veil()]; S['mountainRoad']['waterfalls'], S['streams'] = cascades(); S['cliffFaces'] = walls(); S['stepFalls'] = pool() + small()
    R = land.road_line(); t = next(q for q in plan.TARNS if q[0] == 'Heiðartjörn'); x, y, _, _ = land.tarn_place(R, t); la, lo = at(x, y); S['stillLake'] = {'lat': la, 'lon': lo, 'fromM': 12430, 'toM': 12960, 'easeM': 60, 'ripple': 1}

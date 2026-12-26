"""Dynjandi: the wide veil in its wall, the five smaller falls of the Dynjandisá below it, the rainbow in the spray, and the tarn that mirrors the sky."""
import math
from dynjandi import land, plan
from dynjandi.squeeze import ll
at = lambda x, y: [round(float(v), 6) for v in ll(x, y)]


def veil(): return {'at': at(*plan.FALL['lip']), 'bearing': plan.FALL['bearing'], 'line': plan.LINE, 'beds': 23, 'bankM': 30, 'jointM': 4.6, 'deepM': 1.0, 'color': '#1b1918', 'color2': '#3b352f', 'full': .6, 'seed': 5}


def cascades():
    """the brooks that come down the hillside to the road: each a narrow veil on the slope that is there"""
    import numpy as np
    from dynjandi import height, way as W
    out, brooks = [], []
    for m, sd, foot, lip, w0, w1 in plan.CASCADES:
        lat = np.arange(lip, foot - .1, -5.); pts = [W.at(m, sd * q) for q in lat]; z = np.array([height.ll(*q) for q in pts]); z = np.minimum.accumulate(z) - np.arange(len(z)) * .02; bear = (W.head(m) + (-90 if sd > 0 else 90)) % 360
        out.append({'at': [round(v, 7) for v in pts[0]], 'bearing': round(bear, 1), 'line': [[round(float(lip - q), 1), round(float(v) + .5, 2), round(w0 + (w1 - w0) * (lip - q) / (lip - foot), 2)] for q, v in zip(lat, z)], 'beds': max(8, int((z[0] - z[-1]) / 2.6)), 'bankM': 9, 'jointM': 2.2, 'deepM': .7, 'color': '#1f1c1a', 'color2': '#48403a', 'full': .85, 'seed': int(m) % 97})
        brooks.append({'name': f'Brook {m}', 'path': [[round(v, 6) for v in W.at(m, sd * q)] for q in (foot + 2, foot - 5, 16, 8, 0, -8, -16, -30, -48, -70)], 'widthM': round(w1 * .9, 1), 'beck': .8, 'bedM': .7, 'bank': False})
    return out, brooks


def walls():
    """the mountain wall on both sides of it, as beds of basalt"""
    f = lambda s, u: at(*land.fall_xy(s, u)); o = {'into': (plan.FALL['bearing'] + 180) % 360, 'reachM': 330, 'steep': .72, 'bare': True, 'merge': .4, 'bedM': 5.2, 'jointM': 13, 'deepM': 1.7, 'wet': .55, 'color': '#1f1b19', 'color2': '#4b413a', 'rim': '#3d3733', 'stepM': 4}
    return [{**o, 'from': f(150, -330), 'to': f(150, -30), 'low': 62, 'high': 262, 'seed': 31}, {**o, 'from': f(150, 30), 'to': f(150, 520), 'low': 62, 'high': 262, 'seed': 32}]


def pool():
    """the stream above the lip, and the white water at the foot, its spray and the rainbow in it"""
    P = lambda s, y, wide, n, size, rise, thick=.12, drift=(10, 0): {'along': s, 'y': y, 'n': n, 'wide': wide, 'size': size, 'rise': rise, 'thick': thick, 'drift': list(drift), 'rate': .06, 'across': 0}; E = lambda s, h, w: [s, h, w, w + 6, w + 6, 0]
    return [{'name': 'Dynjandi, its foot', 'at': at(*plan.FALL['lip']), 'bearing': plan.FALL['bearing'], 'rock': False, 'line': [E(80, 52.0, 78), E(84, 51.4, 78), E(92, 50.6, 74), E(100, 50.2, 60), E(112, 49.8, 44), E(126, 49.5, 34)], 'bedM': 3, 'pool': '#3c5259', 'foam': 1, 'foamM': 40, 'seed': 5, 'tuck': True,
             'spray': [P(24, 160, 80, 14, 10, 12, .09), P(52, 104, 110, 18, 13, 16, .09), P(94, 51, 150, 46, 18, 30, .13, (22, 0))], 'bow': {'sun': [9, 340], 'along': 150, 'y': 120, 'across': 0, 'size': 640, 'from': at(0, 60), 'nearM': 1500, 'strength': .55, 'footY': 30}}]


def level(i):
    from dynjandi import way as W; return round(W.ele(plan.TARNS[i][1]) - plan.TARNS[i][6], 2)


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
    small_, brooks = cascades(); S['veilWall'] = [veil()] + small_; S['streams'] = brooks; S['cliffFaces'] = walls(); S['stepFalls'] = pool() + small()
    R = land.road_line(); t = plan.TARNS[3]; x, y, _, _ = land.tarn_place(R, t); la, lo = at(x, y); S['stillLake'] = {'lat': la, 'lon': lo, 'fromM': 12430, 'toM': 12960, 'easeM': 60, 'ripple': 1}

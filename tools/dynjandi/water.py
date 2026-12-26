"""Dynjandi: the wide veil in its wall, the five smaller falls of the Dynjandisá below it, the rainbow in the spray, and the tarn that mirrors the sky."""
import math
from dynjandi import land, plan
from dynjandi.squeeze import ll
at = lambda x, y: [round(float(v), 6) for v in ll(x, y)]


def veil():
    L = [[s, h, w, w + (36 if -30 < s < 95 else 18), w + (40 if -30 < s < 95 else 18), 9 if -10 < s < 90 else 3] for s, h, w in plan.STEPS]
    P = lambda s, y, wide, n, size, rise, thick=.12, drift=(10, 0): {'along': s, 'y': y, 'n': n, 'wide': wide, 'size': size, 'rise': rise, 'thick': thick, 'drift': list(drift), 'rate': .06, 'across': 0}
    return {'name': 'Dynjandi', 'at': at(*plan.FALL['lip']), 'bearing': plan.FALL['bearing'], 'line': L, 'bedM': 4.2, 'jointM': 7, 'deepM': 2.2, 'color': '#1d1c1c', 'color2': '#45403b', 'pool': '#2b4148', 'foam': .8, 'flood': .85, 'foamM': 18, 'seed': 5, 'tuck': True,
            'spray': [P(20, 166, 80, 22, 10, 12), P(50, 108, 110, 30, 13, 16), P(98, 51, 150, 54, 18, 30, .15, (22, 0))],
            'bow': {'sun': [9, 340], 'along': 150, 'y': 120, 'across': 0, 'size': 640, 'from': at(0, 60), 'nearM': 1500, 'strength': .55, 'footY': 30}}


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
    S['stepFalls'] = [veil()] + small()
    R = land.road_line(); t = plan.TARNS[3]; x, y, _, _ = land.tarn_place(R, t); la, lo = at(x, y); S['stillLake'] = {'lat': la, 'lon': lo, 'fromM': 12430, 'toM': 12960, 'easeM': 60, 'ripple': 1}

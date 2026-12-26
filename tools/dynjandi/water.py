"""Dynjandi: the wide veil in its wall, the five smaller falls of the Dynjandisá below it, the rainbow in the spray, and the tarn that mirrors the sky."""
import math
from dynjandi import land, plan
from dynjandi.squeeze import ll
at = lambda x, y: [round(float(v), 6) for v in ll(x, y)]


def veil(): return {'at': at(*plan.FALL['lip']), 'bearing': plan.FALL['bearing'], 'line': plan.LINE, 'beds': 23, 'bankM': 30, 'jointM': 4.6, 'deepM': 1.0, 'color': '#1b1918', 'color2': '#3b352f', 'full': .6, 'seed': 5}


def cascades():
    """the brooks that come down the hillsides: each a fall in two leaps over its own bedded rock, set into the niche that is cut for it, and the bed that takes its water to the road"""
    from dynjandi import height, way as W; falls, brooks, veils = [], [], []
    for m, sd, foot, width, up in plan.CASCADES:
        g = lambda b: min(height.at(m + q, sd * b) for q in (-width * .4, 0, width * .4)); base = min(height.at(m + q, sd * b) for q in (-6, 0, 6) for b in range(foot - 11, foot - 5, 2)) - .1; top = next(b for b in range(foot, foot + 40) if g(b + 1) - g(b) < 1.0 and g(b) > base + 9); h = g(top) + 1.2; w = width / 2
        a, b = W.xy(*W.at(m, sd * top)), W.xy(*W.at(m, sd * 5)); bear = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360; mid = base + (h - base) * .46; s = lambda b_: top - b_
        bm = next(b_ for b_ in (foot - 6 + .5 * k for k in range(80)) if g(b_) > mid); low = min(foot - 1.2, bm - 4.4)      # (every ledge a little before the niche's own back wall, the foot on its floor)
        L = [[s(b_), g(b_) + .5, w * k] for b_, k in ((top + 26, .30), (top + 18, .42), (top + 10, .40), (top + 4, .52))] + [[-.4, g(top) + .5, w * .62], [s(bm - 1.6), mid, w * .86], [s(low), base - 1.7, w * 1.2]]
        for q, r in zip(L[::-1][1:], L[::-1]): q[1] = max(q[1], r[1] + .8)
        place = {'name': f'Brook {m}', 'at': [round(v, 6) for v in W.at(m, sd * top)], 'bearing': round(bear, 1)}; veils.append({**place, 'line': [[round(float(v), 2) for v in q] for q in L], 'beds': 15, 'bankM': 17, 'jointM': 5.5, 'deepM': 2.4, 'color': '#2b2623', 'color2': '#564b42', 'fine': 5, 'seed': 11 + m % 7})
        falls.append({**place, 'rock': False, 'line': [[round(float(v), 2) for v in (s(low) + q, base + y, w * k, w * k + 2, w * k + 2, 0)] for q, y, k in ((-1.5, -1.0, 1.0), (.6, -1.1, 1.0), (1.8, -1.25, .9), (3.4, -1.5, .72), (5, -1.9, .6))], 'pool': '#33525a', 'foam': 1, 'foamM': 14, 'seed': 3, 'tuck': True,
                      'spray': [{'along': round(s(low) + 1, 1), 'y': round(base + 1, 1), 'n': 8, 'wide': width, 'size': 3, 'rise': 3.4, 'thick': .11, 'drift': [3, 0], 'rate': .1, 'across': 0}]})
        if foot < 60: brooks.append({'name': f'Brook {m}', 'path': [[round(v, 6) for v in W.at(m + 2.6 * math.sin(q / 9.), sd * q)] for q in (low + 1.5, low - 2.5, low - 7, (low + 9) / 2, 14, 8, 0, -8, -15, -26, -38, -52, -68, -88, -110)], 'widthM': round(width * .5, 1), 'beck': 1, 'bedM': .7, 'bank': False})
    return falls, brooks, veils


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
    """the river below: five small veils over ledges of their own, and the white and then quiet water between them"""
    R = plan.RIVER; steps, still = [], []; way = lambda a, b: math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360
    for n, i in enumerate(range(1, len(R) - 3, 2)):
        a, b = R[i], R[i + 1]; w = a[2]; h = a[3] - b[3]; k = (.36, .55, .42, .60, .48)[n % 5]
        steps.append({'name': f'Dynjandisá {n + 1}', 'at': at(a[0], a[1]), 'bearing': round(way(R[i - 1], R[i + 2]), 1), 'line': [[-2.5, a[3] + .35, w * .92], [.6, a[3] - .4, w * .96], [2.0, a[3] - h * k, w * 1.04], [4.6, a[3] - h * k - .7, w * 1.08], [5.6, b[3] + .8, w * 1.18], [8.5, b[3] - .3, w * 1.24]], 'beds': 9, 'bankM': 26, 'jointM': 7, 'deepM': 2.6, 'color': '#292523', 'color2': '#544a42', 'fine': 3.4, 'seed': 21 + n})
    for n, i in enumerate(range(0, len(R) - 2, 2)):      # (from the foot of one to the lip of the next)
        p, c = R[i], R[i + 1]; L = math.hypot(c[0] - p[0], c[1] - p[1]); s0 = 3.5 if i else 6; q = lambda t, up=.0, k=1.: [s0 + (L - s0 + 1) * t, p[3] + (c[3] - p[3]) * t + .25 + up, (p[2] * 1.15 if i else 24) * (1 - t) * k + c[2] * t * k]
        line = [q(0, .15), q(.12), q(.3, 0, .92), q(.5, 0, .84), q(.7, 0, .88), q(.88, 0, .94), q(1)]; still.append({'name': f'Dynjandisá, still {n + 1}', 'at': at(p[0], p[1]), 'bearing': round(way(p, c), 1), 'line': [[round(float(v), 2) for v in (*r, r[2] + 5, r[2] + 5, 0)] for r in line], 'bedM': 1.9, 'jointM': 3.4, 'deepM': .9, 'color': '#4a4742', 'color2': '#6d675e', 'pool': '#3d5a62', 'foam': 1, 'foamM': 40, 'seed': 7 + n, 'tuck': True,
            **({'spray': [{'along': 4, 'y': p[3] + .5, 'n': 9, 'wide': p[2] * 1.7, 'size': 4, 'rise': 4, 'thick': .11, 'drift': [4, 0], 'rate': .09, 'across': 0}]} if i else {})})
    p, c, d = R[-3], R[-2], R[-1]; still.append({'name': 'Dynjandisá, its mouth', 'at': at(p[0], p[1]), 'bearing': round(way(p, d), 1), 'line': [[s_, y, w, w + 8, w + 8, 0] for s_, y, w in ((-3, p[3] + .2, p[2]), (30, 3.2, 17), (math.hypot(c[0] - p[0], c[1] - p[1]), c[3] + .1, c[2]), (math.hypot(d[0] - p[0], d[1] - p[1]), d[3] + .1, d[2]))], 'pool': '#3d5a62', 'foam': .8, 'foamM': 30, 'color': '#4a4742', 'color2': '#6d675e', 'seed': 5, 'tuck': True})
    return steps, still


def apply(S, api):
    from dynjandi import way as W
    S['keepClear'] = True; S['viewLanes'] = [{'lat': W.at(m, sd * 22)[0], 'lon': W.at(m, sd * 22)[1], 'widthM': 24} for m, sd, *_ in plan.CASCADES]      # (the brooks stay in sight)
    S['veilWall'] = [veil()]; falls, S['streams'], veils = cascades(); steps, still = small(); S['cliffFaces'] = walls(); S['stepFalls'] = pool() + still + falls; S['veilWall'] += steps + veils
    R = land.road_line(); t = next(q for q in plan.TARNS if q[0] == 'Heiðartjörn'); x, y, _, _ = land.tarn_place(R, t); la, lo = at(x, y); S['stillLake'] = {'lat': la, 'lon': lo, 'fromM': 12430, 'toM': 12960, 'easeM': 60, 'ripple': 1}

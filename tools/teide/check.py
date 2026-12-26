#!/usr/bin/env python3
"""What the shared checks don't see on this road (as tools/masca/check.py): every thing of the road kit and every placed rock measured against the whole road, both legs of a bend; and how much of the ride has something of size beside it.      python3 tools/teide/check.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shapely.geometry import Point
from teide import build as B, way as W
R = {'td_remate': 0, 'td_muro': .6, 'td_vista': 6.6, 'td_estacion': 0, 'td_taji': .5, 'td_mata': .5, 'td_retama': 1.1, 'td_codeso': 1.1, 'td_refugio': 4.6, 'td_torre': 2.7, 'td_tronco': 5.2, 'td_lena': 2.2, 'td_colmenas': 4, 'td_mesa': 1.1, 'iglesia': 10, 'fuente': 2.6, 'drago': 1.6, 'cardon': 1.5, 'chumbera': 1.4, 'mesas': 4}
BIG = set(B.SIZE) | {'td_refugio', 'td_torre', 'td_vista', 'iglesia', 'td_estacion', 'drago'}
ROCK = {'cinchado': 14, 'catedral': 50, 'torre': 14, 'muro': 40, 'dedo': 8, 'zapatilla': 12, 'huevoa': 2.2, 'huevob': 2.2}

if __name__ == '__main__':
    S = json.load(open(os.path.join(W.ROOT, 'routes/scenes/teide.json'))); bad = 0; near = np.zeros(len(W.X), bool)
    def seen(p): near[np.hypot(W.X - p[0], W.Z - p[1]) < 40] = True
    for q in S['roadKit']['items']:
        a, k = q['asset'], q.get('scale', 1)
        if 'paso' in a or a == 'plaza': continue
        s = 1 if q.get('side') == 'right' else -1; p = tuple(float(v) for v in W.xz(*q['ll'])) if 'll' in q else W.plan(q['atM'], s * q['lat'])
        d = B.ROAD.distance(B.box(*p, W.head(q['atM']) - 90 * s, *B.SIZE[a])) if a in B.SIZE else B.ROAD.distance(Point(p)) - R.get(a, .5) * k; lim = 5.0 if a in B.SIZE else 3.9 if q['atM'] < 700 or q['atM'] > 24930 else 4.6
        if d < lim: bad += 1; print(f'{q["atM"] / 1000:7.3f}  {a:14} {q.get("side", "map"):6} {d:.1f} m from the road\'s middle')
        if a in BIG: seen(p)
    for q in S['place']:
        p = tuple(float(v) for v in W.xz(q['lat'], q['lon'])) if 'lat' in q else W.plan(q['atM'], (1 if q['side'] == 'right' else -1) * q['lateralM']); d = B.ROAD.distance(Point(p)) - next(v for n, v in ROCK.items() if n in q['asset']) * q.get('scale', 1); seen(p)
        if d < 5: bad += 1; print('rock', q['asset'], q.get('atM') or round(float(W.near(np.array(p[0]), np.array(p[1]))[1])), f'{d:.1f} m')
    for z in S['lavaSea']['zones']: near[z['fromM']:z['toM']] = True
    for q in S['hornitos']: near[q['atM'] - 36:q['atM'] + 36] = True
    for q in S['rockCuts']: near[q['fromM']:q['toM']] = True
    near[14300:14640] = True; wood = near.copy(); wood[1100:12300] = True
    for nm, n in (('without the trees', near), ('with the pine forest', wood)):
        run = best = at = 0
        for i, v in enumerate(n):
            run = 0 if v else run + 1
            if run > best: best, at = run, i
        print(f'{nm}: something of size on {n.mean() * 100:.0f} % of the ride; longest stretch without {best} m, up to km {at / 1000:.2f}')
    print(bad, 'too near')

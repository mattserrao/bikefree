#!/usr/bin/env python3
"""What the shared checks don't see on this road: every thing of the road kit and every tooth of rock measured against the whole road (both legs of a hairpin), and against each other; and how much of the ride has something of size beside it.      python3 tools/masca/check.py"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shapely.geometry import Point
from masca import build as B, way as W
SMALL = ('mc_plaza', 'mc_camino'); R = {'mc_muro': .6, 'mc_bancal': 5.6, 'mc_bancalv': 5.6, 'mc_bancalp': 5.6, 'mc_bar': 9, 'mc_vista': 6, 'mc_tronco': 3.4, 'mc_atrapa': 6, 'mc_era': 6.6, 'drago': 1.6, 'cardon': 1.5, 'agave': 1.6, 'chumbera': 1.4, 'mc_helecho': 1.0, 'mc_tocon': 1.4, 'iglesia': 14, 'ermita': 8, 'mc_ermita': 12, 'molino': 5, 'mc_parra': 4, 'fuente': 2.6}
BIG = set(B.SIZE) | {'mc_bancal', 'mc_bancalv', 'mc_bancalp', 'mc_bar', 'iglesia', 'ermita', 'mc_ermita', 'molino', 'mc_parra', 'drago', 'cardon'}
ROCK = {'mc_catana_aguja': 20, 'mc_grande_aguja': 14, 'mc_mediana_aguja': 11, 'mc_menuda_aguja': 8, 'mc_ancha_aguja': 15}

if __name__ == '__main__':
    S = json.load(open(os.path.join(W.ROOT, 'routes/scenes/masca.json'))); bad = 0; near = np.zeros(int(W.END) + 1, bool)
    def seen(p, m0=None):
        d = np.hypot(W.X - p[0], W.Z - p[1]); near[:len(d)][d[:len(near)] < 40] = True
    for q in S['roadKit']['items']:
        a = q['asset']; k = q.get('scale', 1)
        if a in SMALL or a.startswith(('mc_paso', 'mc_cara')): continue
        s = 1 if q.get('side') == 'right' else -1; p = tuple(float(v) for v in W.xz(*q['ll'])) if 'll' in q else W.plan(q['atM'], s * q['lat'])
        if a in B.SIZE and 'll' not in q: d = B.ROAD.distance(B.box(*p, W.head(q['atM']) - 90 * s + 0 - q.get('rot', 0), *B.SIZE[a])); lim = 4.0
        else: d = B.ROAD.distance(Point(p)) - R.get(a, .5) * k * (1 if a not in B.SIZE else 0); lim = 3.6
        if d < lim: bad += 1; print(f'{q.get("atM", float(W.near(np.array(p[0]), np.array(p[1]))[1])) / 1000:7.3f}  {a:14} {q.get("side", "map"):6} {d:.1f} m from the road\'s middle')
        if a in BIG: seen(p)
    for q in S['place']:
        p = tuple(float(v) for v in W.xz(q['lat'], q['lon'])); d = B.ROAD.distance(Point(p)) - ROCK[q['asset']] * q['scale']; seen(p)
        if d < 5: bad += 1; print('rock', q['asset'], round(float(W.near(np.array(p[0]), np.array(p[1]))[1])), f'{d:.1f} m')
    wood = slice(10480, 12340); near[wood] = True; run = best = at = 0
    for i, v in enumerate(near):
        run = 0 if v else run + 1
        if run > best: best, at = run, i
    print(bad, 'too near;', f'something of size on {near.mean() * 100:.0f} % of the ride; longest stretch without {best} m, up to km {at / 1000:.2f}')

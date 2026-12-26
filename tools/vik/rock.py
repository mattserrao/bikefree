"""Rock and falling water: Skógafoss in its cliff, the old sea cliffs, the road behind the fall, the glacier's tongue, basalt columns by the shore."""
import json, os, random
import numpy as np
from vik import land, plan, way as W
from vik.squeeze import ll, LAT0, LON0
at = lambda x, y: [round(float(v), 6) for v in ll(x, y)]
DARK, GREY = '#1f2120', '#3b3c38'


def apply(S, api):
    F, T, f = plan.FOSS['foot'], plan.FOSS['top'], plan.FALL2
    # one leap of ninety metres, white from edge to edge, in a bay of the cliff
    S['stepFalls'] = [{'name': 'Skógafoss', 'at': at(*plan.FOSS['at']), 'bearing': 180, 'line': [[-90, T + 3, 8, 26, 26, 0], [-50, T + 1.6, 11, 34, 34, 4], [-20, T + .8, 15, 46, 46, 12], [-9, T, 17, 52, 52, 17], [0, F + 2.4, 21, 56, 56, 18], [8, F + .4, 21, 50, 50, 14], [40, F, 17, 34, 34, 4], [62, F - .3, 13, 24, 24, 0]],
        'bedM': 5.2, 'jointM': 13, 'deepM': 2.2, 'color': '#20231f', 'color2': '#41443a', 'pool': '#274246', 'foam': .75, 'foamM': 30, 'flood': .8, 'seed': 4, 'rock': False,
        'spray': [{'along': 8, 'y': F + 1, 'across': 0, 'wide': 46, 'n': 46, 'size': 11, 'rise': 30, 'rate': .06, 'thick': .15, 'drift': [22, 4]}, {'along': 30, 'y': F, 'across': 0, 'wide': 60, 'n': 26, 'size': 14, 'rise': 16, 'rate': .05, 'thick': .10, 'drift': [40, 8]}]}]
    for i, q in enumerate(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brooks.json')))):      # thin falls from ledge to ledge (rock_kit.py writes where the wall stands)
        L = q['line']; w = q['half'] * .8; rg = random.Random(i); S['stepFalls'].append({'name': f'Brook {i}', 'at': q['at'], 'bearing': q['bearing'], 'line': [[-14, L[0][1] + 1.2, w * .8, 6, 6, 0]] + [[a, y, round(w * (1 + .5 * k / len(L)) * rg.uniform(.55, 1.35), 2), 6, 6, 0] for k, (a, y) in enumerate(L)] + [[L[-1][0] + 9, L[-1][1] - .4, w, 6, 6, 0]], 'rock': False, 'foam': .9, 'foamM': 26, 'pool': '#2b4448', 'seed': 10 + i, 'spray': [{'along': L[-1][0] + 2, 'y': L[-1][1] + 1, 'across': 0, 'wide': 12, 'n': 10, 'size': 6, 'rise': 10, 'rate': .06, 'thick': .12, 'drift': [8, 2]}]})
    S['sculptedRock'] = {'file': 'models/vik/rock.bin.gz', 'phone': {'_crag': .3}}
    # the road behind the fall runs through a vault of the same rock (rock_kit.py vault); the water leaves its lip clear of the road's right edge
    S['ledgeFalls'] = [{'name': 'Behind the fall', 'atM': f, 'side': 'left', 'wideM': 44, 'fromLat': -8.6, 'highM': 38.2, 'aboveM': 0, 'toLat': -11.6, 'downM': 1.2, 'edgeM': 5.4, 'deepM': 6, 'thick': .74, 'spray': 1.5, 'mist': .8, 'straight': True, 'seed': 3}]
    S['iceTongues'] = {'origin': [LAT0, LON0], 'list': [{'name': n, 'path': [[float(v) for v in p] for p in P], 'footM': plan.TONGUE_FOOT, 'raggedM': 64, 'reachM': 2600, 'cellM': 8, 'seracM': 7, 'dirt': .22, 'ash': [[-.85, .16, .85], [.86, .14, .8], [.22, .05, .6], [-.3, .04, .5]], 'wallM': 560, 'pillarM': 1.5} for n, P in plan.TONGUES.items()]}
    C = land.Line(land.soft(plan.BASALT, 9)); S['columnRock'] = {'walls': [{'line': [[*at(x, y), round(max(0., float(h)), 1)] for x, y, h in C.P[::2]][::-1], 'seed': 6, 'clefts': 60, 'row': .8, 'rough': .25}], 'towers': [], 'stones': [], 'color': '#2c2d2f', 'color2': '#454547', 'fresh': '#5a5a5c', 'stain': '#1b1c1d', 'dust': '#3a3b38', 'grass': '#5a6e30', 'reachM': 3200, 'phone': .12}

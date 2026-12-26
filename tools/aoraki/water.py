"""The fall in the wall before the village: from step to step into its pool (wall.py says where its rock stands)."""
import json, os, random
from aoraki import plan


def apply(S, api):
    q = json.load(open(os.path.join(plan.ROOT, 'tools/aoraki/fall.json'))); L = q['line']; rg = random.Random(5); n = len(L) - 1; w = lambda k: round((6.5 + 8 * (k / n) ** .7) * rg.uniform(.86, 1.16), 2); a, y = L[-1]
    S['stepFalls'] = [{'name': 'Falls by the village', 'at': q['at'], 'bearing': q['bearing'], 'line': [[-16, L[0][1] + 1.4, 5, 7, 7, 0]] + [[s, h, w(k), 7, 7, 0] for k, (s, h) in enumerate(L)] + [[a + 12, y - .6, 13, 9, 9, 0]], 'rock': False, 'foam': .92, 'foamM': 30, 'flood': .8, 'pool': '#41626a', 'seed': 21,
        'spray': [{'along': a + 3, 'y': y + 2, 'across': 0, 'wide': 26, 'n': 26, 'size': 11, 'rise': 24, 'rate': .06, 'thick': .15, 'drift': [18, 5]}, {'along': L[n // 2][0] + 3, 'y': L[n // 2][1], 'across': 0, 'wide': 14, 'n': 10, 'size': 8, 'rise': 12, 'rate': .06, 'thick': .10, 'drift': [12, 3]}]}]; S.pop('cliffFaces', None); S.pop('veilWall', None)

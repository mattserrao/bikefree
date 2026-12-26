"""The wall beside the road before the village: greywacke in beds and joints, and the water that comes down it in two veils; the side streams under their bridges."""
import math
import numpy as np
from aoraki import land, plan, way as W

FALLS = [(24905, 7.5, 178), (25010, 3.6, 150)]      # metre, half its width at the foot, how far over the road its lip is


def ground(m, r): return land.height(*plan.xy(*W.at(m, r)))
def veil(m, half, up, seed):
    base = W.ele(m); rs = np.arange(150, 620, 4.); h = np.array([float(ground(m, -r)) for r in rs]); lip = float(rs[np.argmax(h > base + up)]); keys = [.0, .10, .22, .30, .46, .55, .72, .84, 1.]; foot = float(h[:int(np.argmax(h > base + up))].min()); L = []
    for i, k in enumerate(keys): y = base + up + (foot + 6 - base - up) * k; n = int(np.argmax(h > base + up)); r = float(rs[max(0, n - int(np.argmax(h[:n + 1][::-1] < y)))]) - 3.2; L.append([round(max(L[-1][0] + .4 if L else 0, lip - r), 1), round(y + (1.5 if i == 0 else 0), 1), round(half * (.34 + .66 * k ** .8), 2)])
    return {'at': [round(v, 6) for v in W.at(m, -lip)], 'bearing': round((W.head(m) + 90) % 360, 1), 'line': L, 'beds': 21, 'bankM': 18, 'jointM': 7, 'deepM': 1.6, 'color': '#45443f', 'color2': '#77746b', 'full': .7, 'fine': 2.2, 'seed': seed}


def apply(S, api):
    S['veilWall'] = [veil(m, h, u, 7 + i) for i, (m, h, u) in enumerate(FALLS)]; at = lambda m, r: [round(v, 6) for v in W.at(m, r)]; o = dict(steep=.62, bare=False, merge=.45, bedM=5.4, jointM=15, deepM=2.0, wet=.35, color='#4d4c47', color2='#85827a', rim='#8b897f', stepM=4.5, dip=.10)
    S['cliffFaces'] = [{**o, 'from': at(a, -r0), 'to': at(b, -r1), 'into': round((W.head((a + b) / 2) - 90) % 360, 1), 'reachM': 360, 'low': round(W.ele(a) - 25), 'high': round(W.ele(a) + 236), 'seed': 41 + i} for i, (a, b, r0, r1) in enumerate(((24690, 24886, 205, 215), (24924, 25000, 215, 235), (25022, 25130, 235, 270)))]

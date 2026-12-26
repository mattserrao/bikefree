"""Km 22.3 to the line: open highland with dry-stone walls and araucarias, the café, a loop round the lookout's lawn, and the end of the road at the edge, over all the bends."""
import math, random
from . import plan as P, way as W
from .base import adder, fence, level, people, row, sg


def apply(S, api):
    it = adder(S); END, FIN = api['END'], api['FIN']; R = random.Random(9)
    fence(it, 22330, 23420, 'left', 8.2, 'taipa', holes=[(22485, 22520), (22925, 22950)]); fence(it, 22330, 22800, 'right', 8.6, 'taipa')
    S['treeRows'] += [row(22300, 22470, 13, 13, 'left', ['araucaria0', 'araucaria1'], 1., to=34), row(22300, 22820, 15, 13, 'right', ['araucaria0', 'araucaria1'], 1.1, to=32), row(22560, 22900, 14, 13, 'left', ['araucaria0', 'araucaria1'], 1.15, to=36), row(22990, 23420, 14, 13, 'left', ['araucaria0', 'araucaria1'], 1.1, to=36)]
    H = S['homes']['place']; H += [{'asset': 'sc_pedra', 'atM': 22502, 'side': 'left', 'offM': 18, 'turn': 0}, {'asset': 'sc_galpao', 'atM': 22525, 'side': 'left', 'offM': 24, 'turn': -10}, {'asset': 'sc_colono', 'atM': 22936, 'side': 'left', 'offM': 19, 'turn': 0}]; [it('lampiao', m, 'left', 9.4) for m in (22492, 22512, 22928, 22946)]; it('lenha', 22488, 'left', 13); it('mesas', 22504, 'left', 13)
    S['herdSpots'] += [{'atM': 22680, 'side': 'left', 'lat': 24, 'kind': ['holstein'], 'count': 7, 'spreadM': 15, 'walk': .2, 'scale': 1.12}, {'atM': 23150, 'side': 'left', 'lat': 22, 'kind': ['icehorse'], 'count': 5, 'spreadM': 12, 'walk': .15, 'scale': 1.15}]
    # ---- the lookout: the café in the middle of the loop, tables on its lawn, balustrades, the round terrace over the drop
    it('cafe', 23540, 'left', 14, foot=False); [it('mesas', 23522 + 9 * j, 'left', 9.6 + (j % 2)) for j in range(4)]; [it('lampiao', m, 'left', 7.4) for m in range(23450, 23640, 26)]
    it('mirante', END, 'right', 0, face='along', y=round(W.ele(END) + .03, 2), foot=False)
    [it('balaustre', m, 'left', 7.4, foot=False) for m in __import__('numpy').arange(END - 78, END - 8, 3.02)]
    people(S, (23560, 'left', [7.4, 10], 26, 9, 'talk', 'around'), (END - 60, 'left', [5.6, 6.8], 34, 12, 'cheer', 'road'))
    S['finishView'] = {'coastM': 22, 'brakeMps2': 3.4, 'side': 'left', 'bearingDeg': 158, 'pushDeg': 152, 'pushM': 34, 'liftM': 20, 'pitchDeg': -24, 'wideDeg': 12, 'arcM': 8, 'arcUpM': 5, 'clearM': 120}

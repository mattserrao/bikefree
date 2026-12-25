"""The ledge hacked into the cliff: rock on one side, nothing on the other."""
import math
from . import way

ON = (8330, 15440)


def apply(S, api):
    END = api['END']; S['rocks'] = {**S['rocks'], 'crags': 0}
    S['road']['narrow'] = {'k': .82, 'keep': [[0, 8150], [15580, END]], 'easeM': 120}
    S['ledge'] = [{'fromM': ON[0], 'toM': ON[1], 'benchM': 7.3, 'outM': 2.4, 'even': True, 'wall': 2.6, 'wallM': 70, 'drop': 2.6, 'dropM': 80, 'backM': [16, 33]}]
    S['ledgeRock'] = {'spans': [[ON[0] + 20, ON[1] - 20]], 'footM': 4.7, 'edgeM': 4.2, 'maxM': 16, 'tall': [[9000, 9400, 30], [11700, 12100, 34], [14200, 14700, 26]], 'deepM': 34, 'color': '#6d6e69', 'color2': '#92928b', 'green': ['#2c4118', '#68803a'], 'plants': .24, 'hang': 0, 'cushions': '#c23a7a', 'lip': 1.2, 'seed': 11, 'chapters': [[0, {'tint': '#ffffff', 'grow': -.16, 'vines': 0}], [9700, {'red': .42, 'tint': '#f3ecdc', 'grow': -.10, 'vines': 0, 'plants': 1.2}], [11050, {'tint': '#f6e8d0', 'grow': -.20, 'vines': 0, 'plants': .7}], [12420, {'tint': '#c9d2c6', 'grow': .10, 'vines': 0, 'plants': 1.9}], [13700, {'red': .30, 'tint': '#fbf4e8', 'grow': -.18, 'vines': 0, 'plants': .8}]],
                      'roofs': [{'fromM': 8906, 'toM': 8950, 'highM': 9.5, 'outM': 1.2}, {'fromM': 12520, 'toM': 12572, 'highM': 9.0, 'outM': 2.4}, {'fromM': 14282, 'toM': 14330, 'highM': 9.5, 'outM': 1.0}]}
    # the rain still runs off the mountain: three falls beside and over the ledge
    S['ledgeFalls'] = [{'name': 'Thác 9', 'atM': 9085, 'side': 'right', 'wideM': 4.5, 'fromLat': 4.6, 'highM': 8.6, 'toLat': 4.4, 'downM': 26, 'edgeM': 4.2, 'deepM': 2.4, 'under': True, 'thick': .7, 'spray': 1.1, 'seed': 3},
                       {'name': 'Thác 12', 'atM': 12546, 'side': 'right', 'wideM': 7, 'fromLat': -2.0, 'highM': 9.4, 'toLat': -5.6, 'downM': 30, 'edgeM': 4.2, 'deepM': 2.0, 'thick': .5, 'spray': 1.2, 'seed': 5},
                       {'name': 'Thác 14', 'atM': 14480, 'side': 'right', 'wideM': 5, 'fromLat': 4.6, 'highM': 8.6, 'toLat': 4.4, 'downM': 26, 'edgeM': 4.2, 'deepM': 2.4, 'under': True, 'thick': .7, 'spray': 1.1, 'seed': 8}]
    S['ledgeRock']['bare'] = [[9078, 9092], [12540, 12552], [14472, 14488]]
    S['mountainRoad']['guardwalls'] = []; S['poles'] = {**S['poles'], 'gaps': [[2000, 4500], [6000, 16200]]}
    from .looks import LOOKS, layby
    S['ledgeRock']['bays'] = [[a, b, 11.6] for a, b in layby()]; S['ledgeRock']['gaps'] = [[10778, 10846]]; S['niches'] = [{'atM': round(a - 2 + (b - a + 4) * (k + .5) / n, 1), 'side': 'right', 'halfM': round((b - a + 4) / n / 2 + 2, 1), 'deepM': 14.5} for a, b in layby() for n in [math.ceil((b - a) / 34)] for k in range(n)]      # (short pieces: each is a straight box, and the road bends)
    S['ledgeRock']['bare'] += [[a - 46, b + 30] for _, a, b, t, *_ in LOOKS if t[0] == 'plan']      # (the camera stands high there: no fern before it)
    S['qcAccept'] = [{'check': c, 'fromM': 8240, 'toM': 15560, 'why': w} for c, w in (('verge-wall', 'the ledge cut into the cliff: rock straight up from the road’s inner edge is what this road is (looked at from the saddle; no ground comes through the road)'), ('mesh-coarse', 'the same cut; the rock that is seen there is a model of its own (scene ledgeRock)'), ('verge-step', 'the edge of the drop, with kerb blocks on it'), ('road-floating', 'the road that is drawn there is narrower than the check’s seven metres (scene road.narrow)'))]

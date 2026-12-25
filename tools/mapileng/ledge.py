"""The ledge hacked into the cliff: rock on one side, nothing on the other."""
from . import way

ON = (8330, 15440)


def apply(S, api):
    END = api['END']; S['rocks'] = {**S['rocks'], 'crags': 0}
    S['road']['narrow'] = {'k': .82, 'keep': [[0, 8150], [15580, END]], 'easeM': 120}
    S['ledge'] = [{'fromM': ON[0], 'toM': ON[1], 'benchM': 6.4, 'outM': 2.4, 'even': True, 'wall': 2.6, 'wallM': 70, 'drop': 2.6, 'dropM': 80, 'backM': [16, 33]}]
    S['ledgeRock'] = {'spans': [[ON[0] + 20, ON[1] - 20]], 'footM': 4.7, 'edgeM': 4.2, 'maxM': 16, 'tall': [[9000, 9400, 30], [11700, 12100, 34], [14200, 14700, 26]], 'deepM': 34, 'color': '#6d6e69', 'color2': '#92928b', 'green': ['#2c4118', '#68803a'], 'plants': .34, 'lip': 1.2, 'seed': 11, 'chapters': [[0, {'tint': '#ffffff', 'grow': -.14, 'vines': .12}]]}
    S['mountainRoad']['guardwalls'] = []; S['poles'] = {**S['poles'], 'gaps': [[2000, 4500], [6000, 16200]]}
    from .looks import LOOKS, layby
    S['ledgeRock']['bays'] = [[a, b, 11.6] for a, b in layby()]; S['ledgeRock']['gaps'] = [[10778, 10846]]; S['niches'] = [{'atM': (a + b) / 2, 'side': 'right', 'halfM': (b - a) / 2 + 2, 'deepM': 14.5} for a, b in layby()]
    S['ledgeRock']['bare'] = [[a - 46, b + 30] for _, a, b, t, *_ in LOOKS if t[0] == 'plan']      # (the camera stands high there: no fern before it)

"""The stone that holds the bends up: coped walls on the falling side of every leg (js/world/toolbox/roadside/terrace-walls.js), dark against the snow, so that from Franzenshöhe the whole zigzag reads as one sight."""
from . import way

WOODS, UPPER = (11560, 15470), (17150, 23745)


def apply(S, api):
    grey = {'color': '#77736c', 'cope': '#96928a', 'side': 'fall', 'offM': 4.72, 'parapetM': .74}
    S['terraceWalls'] = [{'fromM': WOODS[0], 'toM': WOODS[1], **grey, 'maxM': 6, 'pierM': 0, 'minDropM': 1.2, 'gaps': [[14420, 14640]]}, {'fromM': UPPER[0], 'toM': UPPER[1], **grey, 'color': '#5d5a56', 'cope': '#8a867f', 'maxM': 8.5, 'pierM': 9, 'snow': .55, 'gaps': [[17800, 17990]]}]
    span = lambda q: [{**q, 'fromM': a, 'toM': b} for a, b in ((q['fromM'], min(q['toM'], WOODS[0])), (max(q['fromM'], WOODS[1]), min(q['toM'], UPPER[0])), (max(q['fromM'], UPPER[1]), q['toM'])) if b - a > 25]
    S['mountainRoad']['guardwalls'] = [p for q in S['mountainRoad']['guardwalls'] for p in span(q)]
    S['hairpinWalls']['skip'] = S['hairpinWalls'].get('skip', []) + [list(WOODS), list(UPPER)]
    S['groundMesh'].update(easeM=[5.2, 15])      # (the land falls away right behind the walls)

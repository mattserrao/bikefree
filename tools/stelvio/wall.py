"""The stone that holds the bends up: coped walls on the falling side of every leg (js/world/toolbox/roadside/terrace-walls.js), dark against the snow, so that from Franzenshöhe the whole zigzag reads as one sight."""
from . import way
from .bends import BAYS

WOODS, UPPER = (11560, 15470), (16980, 24186)

TIP = (23420, 23780)
STEP, FLOAT, MESH = 'verge-step', 'road-floating', 'mesh-coarse'
DROPS = [(11600, 11660, (STEP, MESH)), (12240, 12480, (STEP, FLOAT, MESH)), (13700, 13870, (STEP, FLOAT, MESH)), (14600, 15190, (STEP, FLOAT, MESH)), (17470, 17520, (STEP, FLOAT, MESH)), (18260, 18440, (STEP, FLOAT, MESH)), (19150, 19340, (STEP, FLOAT, MESH)), (19910, 20300, (STEP, FLOAT, MESH)), (21450, 21580, (STEP, FLOAT, MESH)), (22270, 22400, (FLOAT, MESH))]      # (as tools/qc_course.mjs names them; road-buried is never let through)

def hill(side, a, b):      # stretches of a leg with the mountain on this side: no wall there, whatever little hollow the land has
    from . import BENDS
    out = []
    for m in range(a, b, 5):
        if way.uphill(m) == side and min(abs(m - q) for q in BENDS) > 32:
            if out and m - out[-1][1] <= 5: out[-1][1] = m
            else: out.append([m, m])
    return [[p - 4, q + 4] for p, q in out if q - p > 15]


def legs(a, b):      # between the bends' tips: at the tip itself the ground stays level with the road, right across
    from . import BENDS
    marks = [a - 7, *[m for m in BENDS if a < m < b], b + 7]; return [(p + 7, q - 7) for p, q in zip(marks, marks[1:]) if q - p > 24]


def apply(S, api):
    grey = {'color': '#77736c', 'cope': '#96928a', 'side': 'fall', 'offM': 4.72, 'parapetM': .74, 'leanM': .45}
    grey['bays'] = [[m, sd, h, round(o - 4.72 - .3, 1)] for m, sd, h, o in BAYS]
    S['terraceWalls'] = [{'fromM': WOODS[0], 'toM': WOODS[1], **grey, 'verge': '#4c5a34', 'maxM': 8, 'pierM': 0, 'minDropM': 1.2, 'gaps': [[14420, 14640]]}, {'fromM': UPPER[0], 'toM': UPPER[1], **grey, 'color': '#4d4a47', 'cope': '#86827b', 'maxM': 13, 'pierM': 0, 'snow': .55, 'gaps': [[17800, 17990]]}]
    top = S['terraceWalls'].pop(); S['terraceWalls'] += [{**top, 'toM': TIP[0]}, {**top, 'fromM': TIP[0], 'toM': TIP[1], 'offM': 4.0, 'nearM': 3.5, 'bays': []}, {**top, 'fromM': TIP[1]}]      # (bends 3 and 2: three legs nine metres apart: the walls stand closer to the road)
    S['terraceWalls'] += [{'fromM': 14446, 'toM': 14614, **{k: v for k, v in grey.items() if k != 'bays'}, 'side': 'left', 'offM': 29, 'maxM': 9, 'pierM': 0, 'minDropM': .6}, {'fromM': 17822, 'toM': 17980, **{k: v for k, v in grey.items() if k != 'bays'}, 'side': 'left', 'offM': 23, 'color': '#5a5652', 'maxM': 13, 'pierM': 0, 'minDropM': .6}]      # (the terraces at Weisser Knott and Franzenshöhe)
    S['terraceWalls'] = [r for q in S['terraceWalls'] for r in ([{**q, 'side': sd, 'gaps': q.get('gaps', []) + hill(sd, q['fromM'], q['toM'])} for sd in ('left', 'right')] if q['side'] == 'fall' else [q])]
    span = lambda q: [{**q, 'fromM': a, 'toM': b} for a, b in ((q['fromM'], min(q['toM'], WOODS[0])), (max(q['fromM'], WOODS[1]), min(q['toM'], UPPER[0])), (max(q['fromM'], UPPER[1]), q['toM'])) if b - a > 25]
    S['mountainRoad']['guardwalls'] = [p for q in S['mountainRoad']['guardwalls'] for p in span(q)]
    S['hairpinWalls']['skip'] = S['hairpinWalls'].get('skip', []) + [list(WOODS), list(UPPER)]
    S['qcAccept'] = S.get('qcAccept', []) + [{'check': c, 'fromM': a, 'toM': b, 'why': 'the outer edge of a leg stands on a coped wall (scene "terraceWalls"): the land drops right behind it (looked at from above and from below: no gap, nothing through the road)'} for a, b, cs in DROPS for c in cs]
    S['groundMesh'].update(easeM=[5.2, 24], terraces=[[a, b] for q in (WOODS, UPPER) for a, b in legs(*q)])      # (the land falls away right behind the walls)

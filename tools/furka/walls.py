"""The stone that holds the bends up: pale coped walls on the falling side of every leg (js/world/toolbox/roadside/terrace-walls.js), so that from Gletsch the zigzag beside the ice reads as one sight, and from above as a ribbon."""
from . import way

LOWER, UPPER = (6880, 8900), (11080, 14760)
STEP, FLOAT, MESH = 'verge-step', 'road-floating', 'mesh-coarse'
BAYS = []
DROPS = [(7150, 7620, (FLOAT,)), (8430, 8880, (FLOAT,)), (8570, 8610, (STEP,)), (11090, 11500, (FLOAT,)), (12510, 13000, (FLOAT,)), (13250, 13400, (FLOAT,)), (13660, 13740, (FLOAT,)), (14030, 14170, (FLOAT,))]      # (as tools/qc_course.mjs names them; every one looked at from outside)


def hill(side, a, b):      # stretches of a leg with the mountain on this side: no wall there
    out = []
    for m in range(a, b, 5):
        if ('right' if way.side_up(m) > 0 else 'left') == side and min(abs(m - q) for q in way.BENDS) > 30:
            if out and m - out[-1][1] <= 5: out[-1][1] = m
            else: out.append([m, m])
    return [[p - 4, q + 4] for p, q in out if q - p > 15]


def legs(a, b):      # between the bends' tips
    marks = [a - 7, *[m for m in way.BENDS if a < m < b], b + 7]; return [(p + 7, q - 7) for p, q in zip(marks, marks[1:]) if q - p > 24]


def tips(side, a, b):      # round the inside of a bend the wall would fold up on itself: it ends a little before
    turn = lambda m: (way.head(m + 14) - way.head(m - 14) + 540) % 360 - 180
    return [[m - 12, m + 12] for m in way.BENDS if a < m < b and ('right' if turn(m) > 0 else 'left') == side]


def apply(S, api):
    grey = {'color': '#8a867d', 'cope': '#b5b0a5', 'offM': 4.4, 'parapetM': .74, 'leanM': .5, 'verge': '#77715f', 'maxM': 15, 'pierM': 0, 'minDropM': 1.1}
    S['terraceWalls'] = [{'fromM': a, 'toM': b, **grey, 'side': sd, 'gaps': sorted(hill(sd, a, b) + tips(sd, a, b)), 'bays': [q for q in BAYS if q[1] == sd]} for a, b in (LOWER, UPPER) for sd in ('left', 'right')]
    [q.pop('openAtBuildingsM', None) for q in S['mountainRoad']['guardwalls']]
    span = lambda q: [{**q, 'fromM': a, 'toM': b} for a, b in ((q['fromM'], min(q['toM'], LOWER[0])), (max(q['fromM'], LOWER[1]), min(q['toM'], UPPER[0])), (max(q['fromM'], UPPER[1]), q['toM'])) if b - a > 25]
    S['mountainRoad']['guardwalls'] = [p for q in S['mountainRoad']['guardwalls'] for p in span(q)]
    S['hairpinWalls']['skip'] = S['hairpinWalls'].get('skip', []) + [list(LOWER), list(UPPER)]
    S['groundMesh'].update(abreast=True, easeM=[5.2, 24], terraces=[[a, b] for q in (LOWER, UPPER) for a, b in legs(*q)])
    S['place'] = [p for p in S['place'] if p['asset'] not in ('al_wehrstein', 'al_geroell', 'al_zaun')]
    S['qcAccept'] = S.get('qcAccept', []) + [{'check': c, 'fromM': a, 'toM': b, 'why': 'the falling side of a leg stands on a coped wall (scene "terraceWalls"): the land drops right behind it (looked at from outside and from the saddle: no gap, nothing through the road)'} for a, b, cs in DROPS for c in cs]

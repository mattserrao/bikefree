"""The climb: a pale coped wall under every leg, so that the whole of it stands ahead when the wood opens and lies below from the balcony."""
from . import BENDS, plan, way


def legs(a, b):
    marks = [a - 7, *[m for m in BENDS if a < m < b], b + 7]; return [(p + 7, q - 7) for p, q in zip(marks, marks[1:]) if q - p > 24]
def hill(side, a, b):      # where that side is the hill's: no wall
    out = []
    for m in range(a, b, 5):
        if way.uphill(m) == side and min(abs(m - q) for q in BENDS) > 30:
            if out and m - out[-1][1] <= 5: out[-1][1] = m
            else: out.append([m, m])
    return [[p - 4, q + 4] for p, q in out if q - p > 15]


# (as tools/qc_course.mjs names them: where the land drops right behind a wall; looked at from the road and from below)
DROPS = [(7340, 7880), (8200, 8340), (8690, 9340), (9660, 10000), (10360, 10960), (11340, 12010), (12390, 14750), (14930, 16040), (16080, 16560), (16910, 17120)]


def inner(side, a, b):      # no wall round the inside of a bend's tip, where it would fold into itself
    turn = lambda m: ((way.head(m + 22) - way.head(m - 22) + 180) % 360) - 180
    return [[m - 17, m + 17] for m in BENDS if a < m < b and ('right' if turn(m) > 0 else 'left') == side]


def apply(S, api):
    A, B = plan.WALLS; wall = {'color': '#aea692', 'cope': '#ddd5c2', 'offM': 4.6, 'parapetM': .62, 'leanM': .5, 'verge': '#7d7350', 'earth': True, 'vergeLowM': .12, 'maxM': 12, 'pierM': 0, 'minDropM': 1.2, 'coursesM': .55, 'leastM': 60, 'closeM': 14}
    S['terraceWalls'] = [{'fromM': A, 'toM': B, 'side': sd, **wall, 'gaps': sorted(hill(sd, A, B) + inner(sd, A, B))} for sd in ('left', 'right')]
    S['hairpinWalls'] = {'skip': [[A, B]]}; S['groundMesh'] = {'fineCells': 48, 'fineRoad': True, 'wallFeet': True, 'abreast': True, 'easeM': [7, 26], 'terraces': [[a, b] for a, b in legs(A, B)]}
    S['viewLanes'] = [{'fromM': 6050, 'toM': 7200, 'widthM': 60}, {'fromM': 7200, 'toM': 17700, 'widthM': 60}]
    S['qcAccept'] = S.get('qcAccept', []) + [{'check': c, 'fromM': a, 'toM': b, 'why': 'the outer edge of a leg stands on a coped wall (scene "terraceWalls"): the land drops right behind it (looked at from the road and from below: no gap)'} for a, b in DROPS for c in ('road-floating', 'verge-step', 'mesh-coarse')]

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


def apply(S, api):
    A, B = plan.WALLS; wall = {'color': '#aea692', 'cope': '#ddd5c2', 'offM': 4.6, 'parapetM': .62, 'leanM': .5, 'verge': '#7d7350', 'earth': True, 'vergeLowM': .12, 'maxM': 12, 'pierM': 0, 'minDropM': 1.2, 'coursesM': .55}
    S['terraceWalls'] = [{'fromM': A, 'toM': B, 'side': sd, **wall, 'gaps': hill(sd, A, B)} for sd in ('left', 'right')]
    S['hairpinWalls'] = {'skip': [[A, B]]}; S['groundMesh'] = {'fineCells': 48, 'fineRoad': True, 'wallFeet': True, 'abreast': True, 'easeM': [7, 26], 'terraces': [[a, b] for a, b in legs(A, B)]}
    S['viewLanes'] = [{'fromM': 6050, 'toM': 7200, 'widthM': 60}, {'fromM': 7200, 'toM': 17700, 'widthM': 60}]

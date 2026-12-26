"""The upper legs, each held up by a pale coped wall, so that from km 13 the whole climb stands ahead; steel rail where the land falls elsewhere."""
from . import BENDS, plan, way


def legs(a, b):
    marks = [a - 7, *[m for m in BENDS if a < m < b], b + 7]; return [(p + 7, q - 7) for p, q in zip(marks, marks[1:]) if q - p > 24]
def hill(side, a, b):
    out = []
    for m in range(a, b, 5):
        if way.uphill(m) == side and min(abs(m - q) for q in BENDS) > 30:
            if out and m - out[-1][1] <= 5: out[-1][1] = m
            else: out.append([m, m])
    return [[p - 4, q + 4] for p, q in out if q - p > 15]


_C = ('mesh-coarse', 'road-floating', 'verge-step')
DROPS = [(a, b, _C) for a, b in ((14290, 14540), (14790, 15140), (15410, 15530), (16660, 16720), (17140, 17890), (18020, 18170), (18500, 18550))]      # (from, to, checks: as tools/qc_course.mjs names them, where the land drops right behind a wall)
def apply(S, api):
    look = {'color': '#a49d8c', 'cope': '#c4bdac', 'offM': 4.95, 'parapetM': .74, 'leanM': .5, 'verge': '#66643c', 'vergeLowM': .16, 'maxM': 11, 'pierM': 0, 'minDropM': 1.0}
    S['terraceWalls'] = [{'fromM': A, 'toM': B, 'side': sd, **look, 'gaps': hill(sd, A, B)} for A, B in plan.TERRACES for sd in ('left', 'right')]
    f = plan.FLOCK; S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 14, 'tidy': True, 'minRunM': 24} for a, b in ((7520, 10350), (11420, 14280), (15640, f - 95), (f + 80, 16600))] + [{'fromM': 1500, 'toM': 6880, 'dropM': 3, 'openAtBuildingsM': 14, 'minRunM': 24}]
    S['mountainRoad']['chevrons'] = {'fromM': 10500, 'chevronDeg': 60}; S['hairpinWalls'] = {'skip': [list(q) for q in plan.TERRACES]}; S['groundMesh'] = {'fineCells': 48, 'fineRoad': True, 'wallFeet': True, 'abreast': True, 'easeM': [7, 26], 'terraces': [[a, b] for q in plan.TERRACES for a, b in legs(*q)]}
    S['verge']['poles'] = [{'fromM': 11400, 'toM': 14280, 'spacingM': 40}, {'fromM': 15600, 'toM': f - 95, 'spacingM': 40}]; S['verge']['rails'] = False
    S['qcAccept'] = [{'check': 'path-jog', 'fromM': 7000, 'toM': 7250, 'why': 'the bend through Barèges’ street, as mapped'}] + [{'check': c, 'fromM': a, 'toM': b, 'why': 'the outer edge of a leg stands on a coped wall (scene "terraceWalls"): the land drops right behind it (looked at from the road and from below: no gap)'} for a, b, cs in DROPS for c in cs]

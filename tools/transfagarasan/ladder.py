"""The ladder of bends: a pale coped wall under every leg, so that from the last trees the whole of it stands ahead; cloud that lifts off it; and a flock with its shepherds coming down across the road."""
from . import BENDS, plan, way
from .village import adder, kit, people


def legs(a, b):
    marks = [a - 7, *[m for m in BENDS if a < m < b], b + 7]; return [(p + 7, q - 7) for p, q in zip(marks, marks[1:]) if q - p > 24]


def hill(side, a, b):
    out = []
    for m in range(a, b, 5):
        if way.uphill(m) == side and min(abs(m - q) for q in BENDS) > 30:
            if out and m - out[-1][1] <= 5: out[-1][1] = m
            else: out.append([m, m])
    return [[p - 4, q + 4] for p, q in out if q - p > 15]


# (as tools/qc_course.mjs names them: where the land drops right behind a wall; each looked at from the road and from below)
DROPS = [(24780, 25010, ('mesh-coarse', 'road-floating', 'verge-step')), (25340, 25640, ('mesh-coarse', 'road-floating', 'verge-step')), (25920, 25980, ('mesh-coarse', 'road-floating', 'verge-step')), (26300, 26370, ('mesh-coarse', 'road-floating', 'verge-step')), (27300, 27640, ('mesh-coarse', 'road-floating', 'verge-step')), (27720, 27840, ('mesh-coarse', 'road-floating', 'verge-step')), (28180, 28820, ('mesh-coarse', 'road-floating', 'verge-step')), (29260, 29420, ('mesh-coarse', 'road-floating')), (29960, 30150, ('road-floating', 'verge-step'))]
FLOCK = 24402      # (gentle grass on both sides, 150 m straight ahead of the rider, below the first wall)
def apply(S, api):
    it = adder(S); A, B = plan.LADDER; wall = {'color': '#a8a191', 'cope': '#d4cdbd', 'offM': 4.95, 'parapetM': .74, 'leanM': .5, 'verge': '#5a5630', 'vergeLowM': .16, 'maxM': 12, 'pierM': 0, 'minDropM': 1.0}
    S['terraceWalls'] = [{'fromM': A, 'toM': B, 'side': sd, **wall, 'gaps': hill(sd, A, B)} for sd in ('left', 'right')]
    S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 14, 'tidy': True, 'minRunM': 24} for a, b in ((13500, 16780), (16880, 22550), (22650, plan.TERRACE[0] - 62), (23500, FLOCK - 75), (FLOCK + 85, A - 6))]
    S['mountainRoad']['guardwalls'].append({'fromM': 9000, 'toM': 13480, 'style': 'concrete', 'color': '#b7b2a5', 'dropM': 3, 'segmentM': 2.6, 'openingM': .5, 'minRunM': 24})      # (the old road's low blocks, through the beeches)
    S['mountainRoad']['chevrons'] = {'fromM': 23000, 'chevronDeg': 50}; S['hairpinWalls'] = {'skip': [[A, B]]}; S['groundMesh'] = {'fineCells': 48, 'fineRoad': True, 'wallFeet': True, 'easeM': [7, 26], 'terraces': [[a, b] for a, b in legs(A, B)]}
    S['verge']['poles'] = [{'fromM': 23500, 'toM': A, 'spacingM': 40}]
    # the cloud: it hangs before the wall until the last trees, then tears from its foot upward
    c = way.at(27400); S['cloudVeil'] = {'lat': round(c[0], 6), 'lon': round(c[1], 6), 'along': [1500, 700, 95], 'highM': [1660, 2060], 'sizeM': [220, 480], 'count': 70, 'dense': 1, 'windDeg': 80, 'mps': 7, 'keys': [[21800, .9], [23330, 1], [23560, 0]], 'liftM': 260}
    S['qcAccept'] = S.get('qcAccept', []) + [{'check': c, 'fromM': a, 'toM': b, 'why': 'the outer edge of a leg stands on a coped wall (scene "terraceWalls"): the land drops right behind it (looked at from the road and from below: no gap)'} for a, b, cs in DROPS for c in cs]
    # the flock
    S['herdCrossing'] = [{'atM': FLOCK + d, 'from': way.uphill(FLOCK), 'kind': ['sheep', 'sheep', 'sheepSuffolk'], 'count': 60, 'flock': True, 'fromLat': 15 + 2 * i, 'toLat': 9, 'leadM': 165, 'clearM': 44, 'fileM': 36, 'slantM': 22, 'scale': 1.15} for i, d in enumerate((-18, -6, 6))]
    S['herdSpots'] += [{'atM': m, 'side': way.uphill(m), 'lat': 13, 'kind': ['sheep', 'sheepSuffolk'], 'count': 24, 'flock': True, 'spreadM': 14, 'walk': .3, 'scale': 1.15} for m in (FLOCK - 118, FLOCK - 14)]
    people(S, (FLOCK - 40, way.uphill(FLOCK - 40), [8, 10], 3, 2, 'mixed', 'road'))
    it('tf_stana', 23900, 'left', 16); [it('tf_tarc', 23912 + 4 * i, 'left', 9.5, foot=False) for i in range(5)]
    for m, n in ((24620, 4), (25130, 5), (25760, 4), (26120, 6), (26800, 5), (27110, 6), (27970, 5), (28900, 6), (29060, 4), (29700, 6), (30180, 4)):      # a few people at every other bend, on the hill's side
        people(S, (m + 24, way.uphill(m + 24), [5.6, 7.2], 8, n, 'cheer', 'road'))
    # boulders in the turf, and one thing at some bends
    import random; R = random.Random(1970)
    for k in range(120):
        m = R.uniform(24300, 30250); sd = way.uphill(m); l = R.uniform(8.5, 20); la, lo = way.at(m, l if sd == 'right' else -l)
        if way.metre(la, lo)[1] > 8 and way.metre(la, lo)[0] < 30280 and way.rise(m, l if sd == 'right' else -l, 2.6)[0] < 1.4: it(f'tf_stanca{k % 3}', m, sd, l, rot=R.randrange(360), scale=round(R.uniform(.7, 1.5), 2), up=-.35)

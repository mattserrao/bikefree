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


FLOCK = 26300
def apply(S, api):
    it = adder(S); A, B = plan.LADDER; wall = {'color': '#a8a191', 'cope': '#d4cdbd', 'offM': 4.72, 'parapetM': .74, 'leanM': .4, 'verge': '#8b8064', 'maxM': 12, 'pierM': 0, 'minDropM': 1.0}
    S['terraceWalls'] = [{'fromM': A, 'toM': B, 'side': sd, **wall, 'gaps': hill(sd, A, B)} for sd in ('left', 'right')]
    S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 14, 'tidy': True, 'minRunM': 24} for a, b in ((9000, 16780), (16880, 17850), (17950, 22530), (22650, plan.TERRACE[0] - 62), (23500, A - 6))]
    S['mountainRoad']['chevrons'] = {'fromM': 23000, 'chevronDeg': 50}; S['hairpinWalls'] = {'skip': [[A, B]]}; S['groundMesh'].update(easeM=[5.2, 24], terraces=[[a, b] for a, b in legs(A, B)])
    S['verge']['poles'] = [{'fromM': 23500, 'toM': A, 'spacingM': 40}]
    # the cloud: it hangs before the wall until the last trees, then tears from its foot upward
    c = way.at(27400); S['cloudVeil'] = {'lat': round(c[0], 6), 'lon': round(c[1], 6), 'along': [1500, 700, 95], 'highM': [1660, 2060], 'sizeM': [220, 480], 'count': 70, 'dense': 1, 'windDeg': 80, 'mps': 7, 'keys': [[21800, .9], [23330, 1], [23560, 0]], 'liftM': 260}
    # the flock
    S['herdCrossing'] = [{'atM': FLOCK + d, 'from': way.uphill(FLOCK), 'kind': ['sheep', 'sheep', 'sheepSuffolk'], 'count': 60, 'flock': True, 'fromLat': 15 + 2 * i, 'toLat': 9, 'leadM': 330, 'clearM': 60, 'fileM': 56, 'slantM': 22, 'scale': 1.15} for i, d in enumerate((-14, 6, 26))]
    S['herdSpots'] += [{'atM': m, 'side': way.uphill(m), 'lat': 13, 'kind': ['sheep', 'sheepSuffolk'], 'count': 24, 'flock': True, 'spreadM': 14, 'walk': .3, 'scale': 1.15} for m in (FLOCK - 60, FLOCK + 80)]
    people(S, (FLOCK - 40, way.uphill(FLOCK - 40), [8, 10], 3, 2, 'mixed', 'road'))
    it('tf_stana', 23900, 'left', 16); [it('tf_tarc', 23912 + 4 * i, 'left', 9.5, foot=False) for i in range(5)]
    # boulders in the turf, and one thing at some bends
    import random; R = random.Random(1970)
    for k in range(120):
        m = R.uniform(24300, 30250); sd = way.uphill(m); l = R.uniform(8.5, 20); la, lo = way.at(m, l if sd == 'right' else -l)
        if way.metre(la, lo)[1] > 8 and way.metre(la, lo)[0] < 30280: it(f'tf_stanca{k % 3}', m, sd, l, rot=R.randrange(360), scale=round(R.uniform(.7, 1.5), 2), up=-.3)

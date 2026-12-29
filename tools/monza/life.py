"""Who is in the park: a quiet Sunday by day; after dark the people who bring the wall its lights. Metres of the plan. [monza, 28 Dec 2026]"""
import random
import numpy as np
from . import plan, rd, way as W
from .rd import off
T = W.m
def field(E):
    """families with their lamps on the lawns inside both bankings, seen from up on the wall"""
    from . import ground; Q = random.Random(41); out = []
    for a, b, wake in ((6110, 7120, 5700), (8370, 9240, 7900)):
        P = []
        for _ in range(46):
            m, d = Q.uniform(a, b), 11 + 46 * Q.random() ** 1.3; c = off(T(m), d)
            for k in range(Q.choice((1, 2, 2, 3))): x, y = c[0] + Q.uniform(-1.6, 1.6), c[1] + Q.uniform(-1.6, 1.6); la, lo = plan.ll(x, y); P.append((m, [round(float(la), 7), round(float(lo), 7), round(ground.ground(x, y), 2), round(Q.uniform(0, 360), 1)]))
        P.sort(key=lambda q: q[0]); out.append({'lawn': 1, 'places': [q[1] for q in P], 'wakeM': round(E + wake), 'fullM': round(E + wake + 700)})
    return out
def apply(S, api):
    E = api['END']; LL = lambda p: [round(float(v), 7) for v in plan.ll(*p)]
    L = {'jackets': .5, 'skirts': .06, 'sleeves': 1, 'hoodies': .3, 'beanies': .16, 'caps': .12, 'packs': .16, 'shirts': ['#7a4a34', '#3f5c6a', '#c08a3c', '#5a6a4a', '#8c3a34', '#d8ccb4', '#4a4a5c', '#a8683c'], 'pants': ['#3a4458', '#54504a', '#7a6248', '#2f3438']}
    P = lambda m, sd, lat, n, pose='talk', al=5, face='around', **o: {'atM': T(m), 'side': sd, 'lat': lat, 'alongM': al, 'count': n, 'pose': pose, 'face': face, 'look': L, **o}
    S['roadsidePeople'] = [P(5968, 'right', [7.0, 8.8], 8, 'mixed', 12, 'road', kids=.2), P(8212, 'right', [7.0, 8.8], 6, 'mixed', 10, 'road'), P(6712, 'right', [7.2, 9.0], 7, 'mixed', 9, 'around', kids=.3), P(8574, 'right', [7.2, 9.0], 6, 'talk', 9), P(9000, 'right', [8, 11], 6, 'mixed', 12, 'around', kids=.5), P(7440, 'right', [9, 13], 7, 'mixed', 12, 'around', kids=.2), P(716, 'right', [7.6, 9], 5, 'talk', 9), P(700, 'left', [8, 9.6], 4, 'talk', 6), P(292, 'left', [8.6, 10.4], 6, kids=.1), P(160, 'left', [8.2, 9.6], 5, 'mixed', 9, 'road'), P(1236, 'left', [28, 34], 7, 'mixed', 8, 'road', kids=.2), P(1036, 'right', [7.0, 8.6], 3, 'mixed', 3, 'road'), P(1684, 'right', [9.5, 19], 14, 'talk', 24, kids=.35), P(1920, 'right', [7.2, 8.6], 3, 'talk', 3), P(2378, 'right', [6.6, 8.2], 9, 'mixed', 8, 'around', kids=.25), P(2412, 'right', [6.8, 8.0], 7, 'talk', 6), P(2400, 'right', [12, 15], 5, 'talk', 4),
        P(2812, 'left', [7.0, 8.4], 3, 'talk', 3), P(3806, 'left', [7.8, 9.0], 6, 'talk', 5), P(4300, 'right', [8.4, 11], 6, 'mixed', 7, 'around', kids=.3), P(4196, 'right', [15, 21], 6, 'talk', 9), P(4450, 'left', [9, 12], 5, 'mixed', 8, 'around', kids=.4), P(5172, 'right', [7.6, 9.2], 9, 'mixed', 8, 'around', kids=.2), P(6300, 'right', [7.8, 9.6], 4, 'mixed', 4, 'road', roadYM=-.75), P(6560, 'right', [7.6, 9.6], 5, 'talk', 6, roadYM=-.75), P(7690, 'left', [7.2, 9.0], 8, 'talk', 9), P(7665, 'left', [12, 17], 8, 'talk', 9, kids=.4), P(7936, 'right', [7.2, 8.8], 6, 'mixed', 6, 'around'), P(8480, 'right', [7.4, 9.2], 9, 'mixed', 8, 'around', roadYM=-.75)]
    S['runGroups'] = {'paths': [{'fromM': T(1470), 'toM': T(2090), 'side': 'left', 'lat': 11.2, 'wideM': 2.4, 'bendM': .8, 'color': '#a8885c', 'edge': '#7c6440'}, {'fromM': T(3790), 'toM': T(4690), 'side': 'left', 'lat': 14.2, 'wideM': 2.4, 'bendM': .8, 'color': '#a8885c', 'edge': '#7c6440'}, {'fromM': T(7260), 'toM': T(7740), 'side': 'right', 'lat': 12.4, 'wideM': 2.4, 'bendM': .8, 'color': '#a8885c', 'edge': '#7c6440'}],
        'groups': [{'way': 'meet', 'atM': T(1840), 'pace': .7, 'side': 'left', 'lat': [10.4, 12], 'count': 5, 'longM': 7}, {'way': 'pass', 'atM': T(4130), 'pace': .5, 'side': 'left', 'lat': [13.4, 15], 'count': 6, 'longM': 8}, {'way': 'pass', 'atM': T(7470), 'pace': .5, 'side': 'right', 'lat': [11.6, 13.2], 'count': 4, 'longM': 6}]}
    S['herdSpots'] = [{'atM': T(4600), 'side': 'left', 'lat': 38, 'kind': ['redHind', 'redHind', 'redStag', 'redCalf'], 'count': 9, 'spreadM': 17, 'scale': 1.15}, {'atM': T(7990), 'side': 'right', 'lat': 34, 'kind': ['redHind', 'redCalf'], 'count': 6, 'spreadM': 12, 'scale': 1.15}]
    # ---- the lanterns: the first of them at the end of the first lap; on the second, people on their way beside the road, then the whole crest of both walls, then the stands at the line
    N, U = S['bankedTrack']; R = random.Random(7); seats = api['SEATS']; pick = lambda q: [*LL(q[0]), round(float(q[1]), 2), round(q[2], 1)]
    near = [q for q in seats if q[4] > E - 210 or q[4] < 130]; R.shuffle(near); first = near[:130]; rest = near[130:340]
    S['lanternWalk'] = {'groups': [
        {'crest': 0, 'fromM': round(N['fromM'] + 70), 'toM': round(N['toM'] - 70), 'everyM': 2.2, 'wakeM': round(E + N['fromM'] - 260), 'aheadM': 190, 'early': .32, 'earlyM': round(E - 620), 'wave': {'mps': 38, 'everyS': 10}},
        {'crest': 1, 'fromM': round(U['fromM'] + 70), 'toM': round(U['toM'] - 70), 'everyM': 2.2, 'wakeM': round(E + 7450), 'aheadM': 1900, 'early': .34, 'earlyM': round(E + 3700), 'wave': {'mps': 38, 'everyS': 9, 'afterM': 900}},
        {'fromM': T(2640), 'toM': T(3140), 'lat': [6.2, 7.2], 'count': 52, 'mps': 1.15, 'wakeM': round(E + 1700)}, {'fromM': T(3840), 'toM': T(4690), 'lat': [-7.4, -6.3], 'count': 74, 'mps': 1.15, 'wakeM': round(E + 2900)}, {'fromM': T(7270), 'toM': T(8190), 'lat': [6.2, 7.0], 'count': 84, 'mps': 1.15, 'wakeM': round(E + 6200)},
        {'fromM': T(5890), 'toM': T(7190), 'lat': [7.0, 8.6], 'count': 70, 'mps': -.9, 'wakeM': round(E + 5300)}, {'fromM': T(8240), 'toM': T(9280), 'lat': [7.0, 8.6], 'count': 60, 'mps': -.9, 'wakeM': round(E + 7600)},
        {'fromM': T(4960), 'toM': T(5480), 'lat': [6.3, 7.4], 'count': 34, 'mps': 1.15, 'wakeM': round(E + 3900)}, {'fromM': T(9350), 'toM': T(9640), 'lat': [-7.6, -6.3], 'count': 26, 'mps': 1.2, 'wakeM': round(E + 8400)},
        *field(E),
        {'places': [pick(q) for q in api['STEPS']], 'wakeM': round(E + 5600), 'fullM': round(E + 6250)},
        {'places': [pick(q) for q in first], 'wakeM': round(E - 760), 'fullM': round(E - 330)}, {'places': [pick(q) for q in rest], 'wakeM': round(2 * E - 1500), 'fullM': round(2 * E - 420)}]}
    # ---- small lamps on wires: tree to tree where the wood closes over the road, along the pits and the stands; they come on ahead of him on the second lap, the stands' at the end of the first
    from circuit import parts; HI = round(1.3 + parts.ROWS * parts.RISE + 4.2 - 1.15 - .1, 2)      # (the front edge of the stands' roofs)
    X = []; Q = random.Random(12)
    for a, b, w in ((604, 852, 1), (1476, 1640, 1), (1784, 2090, 1), (2700, 2800, 1), (3296, 3540, 1), (7256, 7500, 1), (7990, 8184, 1)):
        m, sd = a, 1
        while m < b: X.append([round(T(m), 1), -8.2 * sd, round(Q.uniform(6.2, 7.4), 2), round(T(m + 9), 1), 8.2 * sd, round(Q.uniform(6.2, 7.4), 2), round(Q.uniform(1.1, 1.7), 2), 11, w]); m += 15.5; sd = -sd
    X += [[round(T(m), 1), 6.1, 5.6, round(T(m + 9), 1), 6.1, 5.6, .55, 7, 1] for m in np.arange(5496, 5900, 9.0)] + [[round(T(m), 1), -12.42, HI, round(T(m + 12), 1), -12.42, HI, .5, 8, 0] for m in [*np.arange(9634, 9925, 12.0), *np.arange(24, 215, 12.0)]]
    X += [[round(T(m), 1), 13.6, HI, round(T(m + 12), 1), 13.6, HI, .5, 8, 1] for m in (5062, 5074, 5086)]      # (the stand where the last bend lets go)
    S['hungLamps'] = {'strings': X, 'color': '#ffb765', 'sizeM': .30, 'wakes': [{'wakeM': round(E - 640), 'aheadM': 420, 'lastsM': 1100}, {'wakeM': round(E + 300), 'aheadM': 165, 'lastsM': 8200}], 'wet': [[round(E - 700), 0], [round(E - 100), .30], [round(E + 1200), .75], [round(E + 3000), 1]]}
    # (no race: this only says where the line is)
    S['noGantryM'] = [T(4640), T(8180), 4640, 8180]
    S['raceDay'] = {'crowd': [], 'noCrowd': [], 'barriers': [], 'kom': [], 'startM': None, 'kmToGo': [], 'flammeRouge': False, 'finishM': 20, 'helicopter': False, 'labels': {'finish': 'ARRIVO'}, 'flags': [['h', '#3f7a56', '#f7f5f0']], 'spray': False, 'paint': [], 'paintWords': [], 'banners': False, 'ownLook': True, 'ownArch': 'all', 'cheers': ['FORZA!', 'BRAVO!', 'VAI!', 'DAI DAI!']}
    S['company'] = 4

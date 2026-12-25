"""Marrakech's houses and walls, all in one batch (scene "oldTown"): the ramparts where the road runs under them, a sunlit garden wall opposite, gates over the road, the red arcades, the lanes, the covered market, the cafés round the great square.
Models: tools/blender/town/town_marrakech.py (mk…) and the Moroccan kit's own (town_medi.py). A gate is two halves that meet over the middle of the road: its stretch is as long as the model is wide."""
import numpy as np
from . import DOU, HMA, KHE, NKO, ROY, AGN, SQ0, SQ1, lap
from .road import edge, kerb

ROSE = ['#c48a74', '#bd7f69', '#cc9a84', '#c28670', '#d2a592', '#b77a66', '#c9927e']; ARC = ['#bd7462', '#c68069', '#b56b5a', '#c98a74', '#c17a68']; WALL = ['#b97c66', '#b37561', '#bd836e']; SUN = ['#c48772', '#bf806b', '#c98f7b']; SQ = ['#c97a5c', '#d08a6a', '#c06f54', '#d69878']
RAMP, LANE = ['rempart', 'rempart', 'bastion'], ['riad', 'souk', 'dar', 'riad', 'jnane', 'dar', 'souk', 'mkriad']
ARCS = ['mkarcA', 'mkarcB', 'mkarcC', 'mkriad']; GARDEN = ['mkclos', 'mkclaustra']; SOUK = [f'mksouk{k}' for k in range(6)]
GATES = [(KHE, 'mkpointe', 5.0, 7.0, WALL), (HMA, 'mkahmar', 4.4, 7.6, ['#bd7a62']), (AGN, 'mkagnaou', 7.0, 6.0, WALL), *[(m, 'mkronde', 3.6, 7.0, SUN) for m in ROY]]
MARKET = [(8884, 9058), (9132, 9306)]      # the covered market, in two halves with an open court between them
# from, to · sides · the front's metres from the road's middle · houses · wall colours
ROWS = [
    # the lanes keep their houses
    (8476, 8520, 'lr', 6.0, LANE, ROSE), (8620, 8872, 'lr', 6.0, LANE, ROSE), (9318, 9440, 'lr', 6.0, LANE, ROSE), (9546, 9690, 'l', 6.0, LANE, ROSE), (9546, 10066, 'r', 6.0, LANE, ROSE), (9914, 10066, 'l', 6.0, LANE, ROSE),
    (9692, 9912, 'l', 8.0, ['mkclos'], ROSE), (9462, 9534, 'r', 16.0, LANE, ROSE),      # (a low wall where the tower stands over the lane)
    # the ramparts, on the right hand of nearly the whole lap
    (912, 1530, 'r', 17.0, RAMP, WALL), (3040, 3290, 'r', 17.0, RAMP, WALL), (3354, 3384, 'r', 9.0, RAMP, WALL), (4170, 4960, 'r', 15.0, RAMP, WALL), (5070, 5690, 'r', 17.0, RAMP, WALL), (5792, 6400, 'r', 17.0, RAMP, WALL), (7766, 8100, 'r', 15.0, RAMP, SUN), (8112, 8288, 'r', 15.0, RAMP, SUN), (8292, 8456, 'r', 15.0, RAMP, SUN),
    (4966, 5060, 'r', 26.0, RAMP, WALL), (5698, 5786, 'r', 26.0, RAMP, WALL),
    (9443, 9536, 'l', 30.0, RAMP, WALL), (5392, 5490, 'l', 46.0, GARDEN, SUN), (8526, 8614, 'lr', 14.0, LANE, ROSE), (8460.4, 8475.4, 'lr', 9.0, LANE, ROSE),      # (a small square of orange trees before the lanes)
    # and what stands on the left: garden walls in the last sun
    (4180, 4950, 'l', 13.0, GARDEN, SUN), (7766, 8100, 'l', 15.0, GARDEN, SUN), (8112, 8288, 'l', 15.0, GARDEN, SUN), (8292, 8456, 'l', 15.0, GARDEN, SUN), (3354, 3384, 'l', 9.0, RAMP, WALL),
    # the red arcades
    (1708, 2284, 'lr', 9.8, ARCS, ARC), (1546, 1596, 'l', 13.0, ARCS, ARC), (1650, 1700, 'l', 13.0, ARCS, ARC),
    (262, 326, 'r', 10.0, ['mkcafeB', 'mkarcB'], SQ), (344, 470, 'r', 14.0, ARCS, ARC), (486, 760, 'r', 14.0, ARCS, ARC),
    # the blue garden's walls, and the villa behind its pools; earth houses behind the potters; a row behind the tanners
    (2448, 2562, 'l', 11.4, ['mkblue'], SUN), (2638, 2722, 'l', 11.4, ['mkblue'], SUN), (2448, 2722, 'r', 11.4, ['mkblue'], SUN), (2591, 2609, 'l', 36.0, ['mkvilla'], SUN), (3590, 4150, 'r', 34.0, ['dar', 'tighremt', 'jnane', 'dar'], ROSE), (4964, 5130, 'l', 37.0, LANE, ROSE), (6424, 6550, 'r', 12.0, ['dar', 'tighremt', 'jnane', 'dar', 'riad'], ROSE), (9062, 9128, 'lr', 21.0, LANE, ROSE),
    # the great square's right side: cafés with terraces, thirty metres back
    (4, 250, 'r', 34.0, ['mkcafeA', 'mkcafeB'], SQ), (10092, 10340, 'r', 34.0, ['mkcafeA', 'mkcafeB'], SQ),
]
SIDE = {'l': 'left', 'r': 'right'}


def apply(S, api):
    M = lap(); O = S['oldTown']; O['kit'] = [f'models/town/town-{k}.json' for k in ('mk', 'mc', 'things')]; streets = S['avenue']['streets']; END = api['END']
    O.update(lamplit={'k': 1.2, 'up': .055}, dressed=True, wear=.12, reachM=620, thinShadow=True, seed=62, stretches=[], things=False, weeds=False, strings=[], busy=[]); O['trims'] = [['#2f5a52', '#a8322a'], ['#5a3826', '#c9672f'], ['#26466a', '#2f7a5a'], ['#6b4a2c', '#d99a2b'], ['#2f6a4a', '#7a2a3a'], ['#3f6a5a', '#b5862e']]
    gaps = {sd: [[round(q['s'] - q['hw'] - 2.2, 1), round(q['s'] + q['hw'] + 2.2, 1)] for q in streets if q['side'] == sd] for sd in (-1, 1)}
    def row(a, b, sides, lat, names, walls, **o):
        for c in sides:
            sd = 1 if c == 'r' else -1; k = kerb((a + b) / 2, sd); O['stretches'].append({'fromM': round(a, 2), 'toM': round(b, 2), 'sides': [SIDE[c]], 'roadM': k, 'walkM': round(lat - k, 2), 'slabs': False, 'pave': False, 'houses': names, 'walls': walls, 'gaps': [[max(a, x), min(b, y), SIDE[c]] for x, y in gaps[sd] if y > a and x < b], **o})
    for r in ROWS: row(*r, **({"even": True} if r[1] in (8100, 8288, 8456, 8475.4) else {}))
    for a, b in MARKET:
        n = int((b - a - 3.2) / 6); e = a + 1.6 + n * 6; row(a, a + 1.6, 'lr', 6.0, ['mksoukend'], ROSE, even=True); row(a + 1.6, e, 'lr', 6.0, SOUK, ROSE, even=True); row(e, e + 1.6, 'lr', 6.0, ['mksoukend'], ROSE, even=True)
    for m, name, w, lat, walls in GATES: row(m - w / 2, m + w / 2, 'lr', lat, [name], walls, even=True)
    for m in (NKO, DOU):      # two great towers stand to each side of the way, no arch between them
        row(m - 3.2, m + 3.2, 'lr' if m == NKO else 'r', 8.6 if m == NKO else 14.0, ['mktour'], WALL, even=True)
    row(DOU + 9.0, DOU + 15.4, 'r', 14.0, ['mktour'], WALL, even=True)
    # the rest of the city, plain, from the map: low and red; what stood in the way of the walls, gardens and squares goes off it
    CB = S['cityBlocks']; Q = lambda a, b, kind, **o: {'fromM': a, 'toM': b, 'kind': kind, **o}; CB.pop('infill', None)
    CB.update(fine=True, live=True, dusk=.3, streetLight=1, keepStreets=True, reachM=700, chunkM=420, zones=[Q(0, END + 1, 'medina')]); drop = CB.setdefault('areas', [])
    def strip(a, b, l0, l1):
        s = a
        while s < b: e = min(b, s + 40); drop.append({'drop': True, 'pts': [M.spot(s, l0), M.spot(e, l0), M.spot(e, l1), M.spot(s, l1)]}); s = e
    for a, b, l0, l1 in ((9290, 9450, -70, -17), (9290, 9450, 17, 60), (852, 925, -230, -9), (2284, 3010, -170, -60), (9440, 9545, -90, 20), (0, 250, -190, 60), (SQ0, END, -170, 60), (250, 830, -150, 110), (830, 1540, -120, 60), (1540, 1700, -40, 110), (2290, 3010, -90, 60), (3010, 3560, -60, 70), (3560, 4170, -150, 60), (4170, 4960, -70, 40), (4960, 5130, -70, 40), (5130, 5690, -90, 40), (5690, 6410, -90, 40), (6410, 7640, -240, 120), (7640, 8400, -60, 60), (9440, 9560, -40, 40), (9056, 9134, -34, 34), (9690, 9914, -44, 8), (6410, 6560, -60, 60)): strip(a, b, l0, l1)
    a, f = np.array(M.at(872)), np.array(M.at(872)) - np.array(M.at(862)); f = f / np.hypot(*f); g = np.array([-f[1], f[0]]); drop.append({'drop': True, 'pts': [[round(float(q), 6) for q in M.ll(*(a + f * d + g * l))[:2]] for d, l in ((24, -150), (24, 90), (380, 160), (380, -220))]})      # (what the rider looks at before the bend after Bab Nkob: palms, gardens.py)
    for b in S['boards']: b['front'] = True
    S['place'] = [q for q in S['place'] if q['asset'] in ('ma_rampart', 'ma_tower') and 'lat' in q]      # (the far walls stay: everything else stands in the street kit now)
    stray = lambda q: (lambda r: any(a < r[0] < b and abs(r[1]) < (34 if a == 7980 else 45) for a, b in ((7980, 8462), (870, 890), (1540, 1570), (4975, 5065), (8598, 8724), (9440, 9500), (9800, 9830))))(M.find((q['lon'] - M.lo0) * M.kx, (M.la0 - q['lat']) * 111194.9)); S['place'] = [q for q in S['place'] if not stray(q)]      # (pieces of the far walls where the near ones stand now)
    for q in S['place']: q['clearM'] = max(5, q.get('clearM') or 0)

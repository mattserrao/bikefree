"""Marrakech's houses and walls, all in one batch (scene "oldTown"): the ramparts where the road runs under them, a sunlit garden wall opposite, gates over the road, the red arcades, the lanes, the covered market, the cafés round the great square.
Models: tools/blender/town/town_marrakech.py (mk…) and the Moroccan kit's own (town_medi.py). A gate is two halves that meet over the middle of the road: its stretch is as long as the model is wide."""
from . import DOU, HMA, KHE, NKO, ROY, AGN, SQ0, SQ1, lap
from .road import edge, kerb

ROSE = ['#c98a6c', '#c27f60', '#d29a7a', '#c98566', '#d8a586', '#bd7a5c', '#cf9272']; ARC = ['#c4745a', '#cd8060', '#bd6b50', '#d08a68', '#c87a5e']; WALL = ['#c0805f', '#ba7a5a', '#c48666']; SUN = ['#cb8a68', '#c68362', '#d09272']; SQ = ['#c97a5c', '#d08a6a', '#c06f54', '#d69878']
RAMP, LANE = ['rempart', 'rempart', 'bastion'], ['riad', 'souk', 'dar', 'riad', 'jnane', 'dar', 'souk', 'mkriad']
ARCS = ['mkarcA', 'mkarcB', 'mkarcC', 'mkriad']; GARDEN = ['mkclos', 'mkclaustra']; SOUK = [f'mksouk{k}' for k in range(6)]
GATES = [(KHE, 'mkpointe', 5.0, 7.0, WALL), (HMA, 'mkahmar', 4.4, 7.6, ['#c4694e']), (AGN, 'mkagnaou', 7.0, 6.0, WALL), *[(m, 'mkronde', 3.6, 7.0, SUN) for m in ROY]]
MARKET = [(8884, 9058), (9132, 9306)]      # the covered market, in two halves with an open court between them
# from, to · sides · the front's metres from the road's middle · houses · wall colours
ROWS = [
    # the lanes keep their houses
    (8476, 8520, 'lr', 6.0, LANE, ROSE), (8620, 8872, 'lr', 6.0, LANE, ROSE), (9318, 9440, 'lr', 6.0, LANE, ROSE), (9560, 10066, 'lr', 6.0, LANE, ROSE),
    # the ramparts, on the right hand of nearly the whole lap
    (912, 1530, 'r', 17.0, RAMP, WALL), (3040, 3290, 'r', 17.0, RAMP, WALL), (3354, 3384, 'r', 9.0, RAMP, WALL), (4170, 4960, 'r', 15.0, RAMP, WALL), (5070, 5690, 'r', 17.0, RAMP, WALL), (5792, 6400, 'r', 17.0, RAMP, WALL), (7700, 8000, 'r', 15.0, RAMP, SUN), (8022, 8240, 'r', 15.0, RAMP, SUN), (8262, 8452, 'r', 15.0, RAMP, SUN),
    # and what stands on the left: garden walls in the last sun
    (4180, 4950, 'l', 13.0, GARDEN, SUN), (7700, 8000, 'l', 15.0, GARDEN, SUN), (8022, 8240, 'l', 15.0, GARDEN, SUN), (8262, 8452, 'l', 15.0, GARDEN, SUN), (3354, 3384, 'l', 9.0, RAMP, WALL),
    # the red arcades
    (1708, 2284, 'lr', 9.8, ARCS, ARC), (1546, 1596, 'l', 13.0, ARCS, ARC), (1650, 1700, 'l', 13.0, ARCS, ARC),
    (262, 326, 'r', 10.0, ['mkcafeB', 'mkarcB'], SQ), (344, 470, 'r', 14.0, ARCS, ARC), (486, 760, 'r', 14.0, ARCS, ARC),
    # the great square's right side: cafés with terraces, thirty metres back
    (4, 250, 'r', 34.0, ['mkcafeA', 'mkcafeB'], SQ), (10092, 10340, 'r', 34.0, ['mkcafeA', 'mkcafeB'], SQ),
]
SIDE = {'l': 'left', 'r': 'right'}


def apply(S, api):
    M = lap(); O = S['oldTown']; O['kit'] = [f'models/town/town-{k}.json' for k in ('mk', 'mc', 'things')]; streets = S['avenue']['streets']; END = api['END']
    O.update(dressed=True, wear=.12, reachM=620, thinShadow=True, seed=62, stretches=[], things=False, weeds=False, strings=[], busy=[]); O['trims'] = [['#2f5a52', '#a8322a'], ['#5a3826', '#c9672f'], ['#26466a', '#2f7a5a'], ['#6b4a2c', '#d99a2b'], ['#2f6a4a', '#7a2a3a'], ['#3f6a5a', '#b5862e']]
    gaps = {sd: [[round(q['s'] - q['hw'] - 2.2, 1), round(q['s'] + q['hw'] + 2.2, 1)] for q in streets if q['side'] == sd] for sd in (-1, 1)}
    def row(a, b, sides, lat, names, walls, **o):
        for c in sides:
            sd = 1 if c == 'r' else -1; k = kerb((a + b) / 2, sd); O['stretches'].append({'fromM': round(a, 2), 'toM': round(b, 2), 'sides': [SIDE[c]], 'roadM': k, 'walkM': round(lat - k, 2), 'slabs': False, 'pave': False, 'houses': names, 'walls': walls, 'gaps': [[max(a, x), min(b, y), SIDE[c]] for x, y in gaps[sd] if y > a and x < b], **o})
    for r in ROWS: row(*r)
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
    for a, b, l0, l1 in ((0, 250, -190, 60), (SQ0, END, -170, 60), (250, 830, -60, 34), (830, 1540, -40, 60), (1540, 1700, -40, 60), (2290, 3010, -90, 60), (3010, 3560, -60, 70), (3560, 4170, -150, 60), (4170, 4960, -70, 40), (4960, 5130, -70, 40), (5130, 5690, -90, 40), (5690, 6410, -90, 40), (6410, 7640, -240, 120), (7640, 8400, -60, 60)): strip(a, b, l0, l1)
    for b in S['boards']: b['front'] = True
    S['place'] = [q for q in S['place'] if q['asset'] in ('ma_rampart', 'ma_tower') and 'lat' in q]      # (the far walls stay: everything else stands in the street kit now)

"""What stands beside the road (kit.py), the race's dress and the finish: the scene's "roadKit", "paving", "raceDay", "finishView"."""
import json, os
import numpy as np
from . import plan, way

GATE = 330      # Elsa Gate: ridden through 100 m after the start line and again 100 m before the finish


def rock_free(m, side, lat):
    """does a thing stand clear of the red walls and towers?"""
    x, z = way.plan(m, lat if side == 'right' else -lat); ok = True
    for _, line in plan.walls(): P = np.array(line); ok &= np.hypot(P[:, 0] - x, P[:, 1] - z).min() > 13
    for t in (plan.FISCHER, plan.CENTRAL, *[{'m': m, 'right': r, 'wide': w} for m, r, _h, w, _d in plan.KOPJES]): X, Z = way.plan(t['m'], t['right']); ok &= np.hypot(X - x, Z - z) > t['wide'] * .5 + 9
    return ok


def apply(S, api):
    END, I = api['END'], []
    def put(asset, m, side, lat, face='road', rot=0, scale=1., **o): I.append({'asset': asset, 'atM': m, 'side': side, 'lat': lat, 'face': face, **({'rot': rot} if rot else {}), **({'scale': scale} if scale != 1 else {}), **o})
    sign = lambda asset, m, side, lat=6.6, turn=0: put(asset, m, side, lat, 'along', 180 + turn)      # (its face to the rider who comes)
    put('gate', GATE, 'right', 0, 'along', foot=False)
    for q in ('left', 'right'):
        for k in range(4): put('drywall', GATE, q, 13.6 + 4 * k, 'along')
    put('post', 388, 'right', 15.5); put('banda', 640, 'right', 17); put('banda', 604, 'right', 25, rot=30); put('banda', 7962, 'left', 24); put('banda', 7990, 'left', 34, rot=20)
    # game-drive cars that have stopped for the animals
    for k, m, s, l, r in ((0, 2716, 'right', 8.6, 0), (1, 4096, 'right', 8.8, 180), (0, 10136, 'left', 8.4, 0), (1, 10148, 'left', 8.6, 0), (1, 15236, 'right', 8.8, 0), (0, 17706, 'left', 8.8, 0), (1, 19030, 'left', 8.6, 0)): put(f'safari{k}', m, s, l, 'along', r)
    sign('sign_a', 452, 'right'); sign('board_animals', 1118, 'right'); sign('sign_b', 7345, 'right'); sign('board_steam', 11880, 'right'); sign('board_rim', 14236, 'right'); sign('sign_c', 18150, 'right'); sign('board_animals', 21080, 'right')
    put('hyrax', 1236, 'right', 9.5, rot=12); put('hyrax', 6975, 'left', 9.5); put('hyrax', 17480, 'right', 10)
    put('leopardtree', 3010, 'right', 12.6, scale=1.18); put('ranger', 8052, 'right', 6.2, rot=-50); put('scope', 14338, 'left', 8.0, rot=180); put('banda', 14372, 'left', 17); put('skull', 9330, 'left', 6.6); put('skull', 15420, 'right', 7)
    put('deadtree0', 5010, 'left', 13); put('deadtree1', 9640, 'right', 14); put('deadtree2', 10420, 'left', 15); put('deadtree0', 16180, 'right', 14, rot=140); put('deadtree1', 18560, 'left', 13, rot=70); put('deadtree2', 20480, 'left', 14, rot=60)
    put('mudhole', 10175, 'left', 25, foot=False); put('waterhole', 19060, 'right', 21, foot=False, scale=1.35)
    for m, s, l, k in ((900, 'left', 11, 2), (2230, 'right', 12, 0), (2560, 'left', 16, 1), (3390, 'left', 12, 2), (4060, 'right', 13, 0), (4760, 'right', 11, 1), (6240, 'left', 14, 2), (8760, 'left', 12, 0), (10480, 'right', 12, 2), (11380, 'left', 13, 1), (15080, 'left', 12, 0), (15900, 'left', 13, 2), (17620, 'left', 12, 1), (18830, 'right', 12, 0), (20240, 'right', 13, 2), (20960, 'left', 12, 1)): put(f'mound{k}', m, s, l, rot=(m * 37) % 360, scale=round(.9 + (m % 7) * .05, 2))
    # people: walkers at Fischer's Tower and Central Tower, a few at the rim
    for m, s, l, k, r in ((668, 'right', 19, 0, 190), (671, 'right', 20.4, 1, 160), (712, 'right', 14, 2, 200), (7655, 'left', 20, 3, 175), (7658, 'left', 21.5, 0, 200), (7966, 'left', 19, 1, 0), (14322, 'left', 9.4, 2, 165), (14326, 'left', 8.2, 3, 190), (14350, 'left', 9.2, 1, 170), (14353, 'left', 10.4, 0, 200)): put(f'walker{k}', m, s, l, rot=r)
    # loose red blocks of the walls' own rock, never two alike side by side, none perched on a bank over the road
    R = np.random.default_rng(1147); m = 820.; BANK = json.load(open(os.path.join(os.path.dirname(__file__), 'bank.json'))); stones = []
    while m < END - 420:
        s = ('left', 'right')[int(R.integers(0, 2))]; r = R.uniform(.7, 1.9) if R.random() < .7 else R.uniform(.35, .7); l = 8.2 + r * 1.6 + R.uniform(0, 9)
        if abs(BANK[int(m) // 10][s == 'right']) > 2.6: m += R.uniform(20, 40); continue
        if rock_free(m, s, l) and not any(abs(q['atM'] - m) < 16 and q['side'] == s for q in I): stones.append([*way.at(m, l if s == 'right' else -l), round(r, 2)])
        m += R.uniform(55, 130)
    S['columnRock']['stones'] = stones
    S['roadKit'] = {'kit': 'models/hellsgate/street.json', 'items': I, 'lie': {'drywall': 4}, 'bare': [[10175, -25, 11], [19060, 21, 21], [19034, 9, 7], [14338, -11, 11], [2445, 24, 7], [11280, 17, 8], [14720, -14, 6], [15240, 24, 8], [17760, 20, 9], [9180, 16, 7], [4140, 17, 8], [16420, -22, 8], [20620, 18, 8], [21930, 22, 7], [8640, -22, 7], [3185, -22, 7]]}
    # (a few of the first kit's termite mounds, far out: a scene with nothing in "place" loads no herds, no vultures)
    S['place'] += api['at']('af_kichuguu', *[(m, sd, l) for m, sd, l in ((1040, 'left', 34), (2700, 'right', 38), (8480, 'left', 36), (15300, 'right', 40), (18700, 'right', 36), (20800, 'right', 38))], clear=3)
    # the race: crowds and barriers only at the gate, no grey slabs on the savanna
    S['paving'] = []; D = S['raceDay']; D['barriers'] = [{'fromM': 0, 'toM': 128}, {'fromM': END - 226, 'toM': END}]
    D['paint'] = []      # (nobody paints words on a dirt road)
    for c in D['crowd']:
        if c['fromM'] > 20000: c.update(fromM=END - 222, toM=END, rows=2, perM=1.0)
        else: c.update(toM=122, perM=.55)
    D['crowd'].append({'fromM': 14150, 'toM': 14192, 'perM': .5, 'rows': 1, 'flags': .15, 'cheer': .9, 'name': 'The rim', 'barrier': False})
    S['finishView'] = {'coastM': 24, 'brakeMps2': 3.4, 'side': 'left', 'pushM': 6, 'liftM': 7, 'pitchDeg': 3, 'arcM': 9, 'arcUpM': 5, 'bearingDeg': 246}

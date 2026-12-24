"""[shimanami treatment, 24 Dec 2026] Hakata to the bridges, and the shore below them: houses that belong here in the place of the map's (houses.json), flooded paddies among the barley and the rape, what stands on a fishing harbour's quay, citrus sold by the road, a line of carp streamers. The fields themselves: js/engine/land-fields.js."""
import json, os
from shimanami import QUAY, lap


def apply(S, api):
    M = lap(); T = S['street']; items = T['items']; here = os.path.dirname(os.path.abspath(__file__)); R = api['R']
    # the middle line, all the way to the town
    dash = lambda a, b: {'fromM': a, 'toM': b, 'lat': 0, 'on': 3, 'every': 12, 'w': .12}; S['avenue']['lines'] += [dash(24, 27690)]
    S['homes'] = {'set': 'japan', 'map': [], 'seed': 951}
    J = json.load(open(os.path.join(here, 'houses.json')))
    for m, x, z, yaw, y, s in J['houses']: items.append({'asset': m, 'atM': s, 'side': 'right', 'lat': 0, 'r': .1, 'xz': [x, z], 'yaw': yaw, 'y': y, 'foot': False})
    # the slabs of crop go; paddies take the level places
    slabs = [(q['atM'], q['side']) for q in S['place'] if q['asset'] in ('jp_champble', 'jp_champcolza')]; S['place'] = [q for q in S['place'] if q['asset'] not in ('jp_champble', 'jp_champcolza')]
    for k, (s, sd) in enumerate(slabs):
        if k % 3 != 2: items.append({'asset': 'suiden', 'atM': s, 'side': sd, 'lat': 17.5, 'r': .5, 'foot': False})
    for k, (s, sd) in enumerate(J['fields']): items.append({'asset': ('suiden', 'hatake', 'suiden', 'hatake1')[k % 4], 'atM': s, 'side': 'left' if sd < 0 else 'right', 'lat': 17.5, 'r': .5, 'foot': False})
    for k, (x, z, yaw, y) in enumerate(J['walls']): items.append({'asset': 'niwa1' if k // 4 % 2 else 'niwa', 'atM': 0, 'side': 'right', 'lat': 0, 'r': .1, 'xz': [x, z], 'yaw': yaw, 'y': y, 'foot': False})
    for q in S['place']:
        if q['asset'].startswith('jp_danbata'): items.append({'asset': 'mikanbata', 'atM': q['atM'], 'side': q['side'], 'lat': 7.9, 'r': .5, 'up': 0, 'foot': False, 'y': round(float(M.y(q['atM'])) + .02, 2)})
    S['place'] = [q for q in S['place'] if not q['asset'].startswith('jp_danbata')]
    it = lambda a, s, sd, lat, rot=0, **o: items.append({'asset': a, 'atM': s, 'side': sd, 'lat': lat, 'r': .6, 'rot': rot, **o})
    # the harbours' quays
    for s0, sd in ((9680, 'right'), (14560, 'right'), (16470, 'right'), (23300, 'left')):
        it('takotsubo', s0 - 15, sd, 7.6); it('ami', s0 - 23, sd, 8.2, 8); it('himono', s0 + 13, sd, 7.8, -6); it('neko', s0 + 20, sd, 7.0, 10); it('ami', s0 + 28, sd, 8.0, -5)
    for s, sd in ((4590, 'left'), (7440, 'left'), (10490, 'left'), (15130, 'left')): it('mikan', s, sd, 6.5)
    it('koinobori', 14640, 'right', 27, 90, foot=False); it('koinobori', 5250, 'right', 30, 90, foot=False)
    for s, sd in ((6318, 'right'), (8960, 'right'), (15760, 'right')): it('bench', s, sd, 6.4)
    for s in (12880, 12915, 12955): it('ami', s, 'right', 15, 20)
    # the town's basin: streamers along the quay, a bench under each second cherry, pots and a cat
    for s in (QUAY[0] + 40, QUAY[0] + 92, QUAY[0] + 144): it('koinobori', s, 'left', 24, 180, foot=False, y=round(float(M.y(s)) - .2, 2))
    for k in range(7): it('bench', QUAY[0] + 21 + k * 30, 'left', 13.2, 180)
    it('neko', QUAY[0] + 66, 'left', 14.6, 180); it('takotsubo', QUAY[0] + 74, 'left', 14.6, 180); it('ami', QUAY[1] - 26, 'left', 14.2)

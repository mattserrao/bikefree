"""The fourteen bends: a number stone each at the apex, looking at whoever comes up, and behind it one thing no other bend has."""
import math
from . import way, KEHREN
from .ferleiten import pin

OUT = {1: 'right', 2: 'left', 3: 'right', 4: 'left', 5: 'right', 6: 'left', 7: 'right', 8: 'left', 9: 'left', 10: 'right', 11: 'left', 12: 'right', 13: 'left', 14: 'left'}      # the outer side
STONE = {n: 6.9 for n in range(1, 15)}; STONE.update({9: 7.4, 10: 7.4, 11: 7.4, 12: 6.0, 13: 7.2, 14: 7.4}); AT = {12: -31, 13: 6}      # (the stone's metres from the road's middle; how far from the apex)


def facing(m): return -(way.head(m) + 180)      # its front down the road, at whoever comes up


def apply(S, api):
    P = S['place'] = [p for p in S['place'] if p['asset'] not in ('al_kehre', 'al_geroell', 'al_fraese') and not (p['asset'] in ('al_benk', 'al_marmot', 'al_steinmann', 'al_bil', 'al_bilb', 'al_holz') and any(abs(p.get('atM', -1e4) - m) < 45 for m in KEHREN))]
    S['boards'] = [b for b in S['boards'] if not b['title'].startswith('Kehre ')]
    sg = {n: (1 if o == 'right' else -1) for n, o in OUT.items()}
    def put(n, asset, along, lat, turn=0, up=0., ground=False, **o):      # turn: its front, degrees round from looking at the rider who comes into the bend
        m = KEHREN[n - 1] + along; q = pin(asset, m, sg[n] * lat, facing(KEHREN[n - 1] - 34) + turn, up, **o)
        if ground: q.pop('yAbs')
        elif n > 8 or 'kehre' in asset or 'steinbock' in asset:      # (in the snow, on the land as it is drawn: the game draws it about .6 m under the height file beside the road, and a hand of snow lies on it; the road's own height left the blower and the snowman in the air)
            half = 1.7 if 'fraese' in asset else .6; H = [way.ground(*way.at(m + da, sg[n] * (lat + dl))) for da in (-half, 0, half) for dl in (-half, 0, half)]; q['yAbs'] = round((min(H) + sum(H) / 9) / 2 + up + (-.5 if n > 8 and 'kehre' not in asset else 0), 2)
        P.append(q)
    for n in range(1, 15): put(n, f'gk_kehre{n:02d}', AT.get(n, -3), STONE[n] + .4, 0, .0, scale=1.38)
    G = []      # no parapet through the stages (the ground there is raised to the road)
    for q in S['mountainRoad']['guardwalls']:
        a = q['fromM']
        for m in KEHREN[:8]:
            if a < m + 24 and q['toM'] > m - 24:
                if m - 24 - a > 25: G.append({**q, 'fromM': a, 'toM': m - 24})
                a = m + 24
        if q['toM'] - a > 25: G.append({**q, 'fromM': a})
    S['mountainRoad']['guardwalls'] = G; S['hairpinWalls']['skip'] = [[m - 34, m + 34] for m in KEHREN]
    # 1  a stack of larch, the men who cut it
    put(1, 'gk_stoss', 3, 13.5, 12); put(1, 'gk_stoss', -13, 14.5, -8); S.setdefault('roadsidePeople', []).append({'atM': KEHREN[0] - 14, 'side': OUT[1], 'lat': 9.6, 'count': 3, 'pose': 'talk', 'face': 'around'})
    # 2  a spring in a hollowed trunk
    put(2, 'gk_brunntrog', 5, 10.6, 0); put(2, 'al_benk', -9, 10.6, 0)
    # 3  Piffalm: a hut, milk cans, the herd
    put(3, 'al_stadel', 6, 19, 0, .05); put(3, 'gk_kannen', -1, 13, 6); S.setdefault('herdSpots', []).append({'atM': KEHREN[2] - 15, 'side': OUT[3], 'lat': 17, 'kind': ['brownSwiss'], 'count': 6, 'spreadM': 8, 'walk': .2, 'scale': 1.1})
    # 4  white water down the rock behind it
    la, lo = way.at(KEHREN[3] + 14, -21); S['mountainRoad']['waterfalls'].append({'name': 'Bend 4', 'lat': la, 'lon': lo, 'upM': 48, 'downM': 22, 'widthM': 3.4, 'wetM': 10, 'bold': 1, 'liftM': 1})
    # 5  a terrace over the valley, a telescope
    put(5, 'gk_terrasse', 0, 13.0, 0, .30, scale=1.15); S['roadsidePeople'].append({'atM': KEHREN[4] - 11, 'side': OUT[5], 'lat': 9.6, 'count': 2, 'pose': 'cheer', 'face': 'road'})
    # 6  a slope of alpine roses, marmots in it
    for i, (a, l) in enumerate(((-10, 9.5), (-5, 12.5), (1, 10.5), (6, 13.5), (10, 9.8), (-13, 14), (-1, 16), (7, 18), (-8, 18.5), (13, 14.5))): put(6, ('gk_almrausch', 'gk_almrauschb')[i % 2], a, l, i * 71, 0, True, scale=1 + .12 * (i % 3))
    for a, l in ((-7, 8.4), (3.5, 8.2)): put(6, 'al_marmot', a, l, 20, 0, True, scale=1.5)
    # 7  the last tree
    put(7, 'gk_zirbe', 4, 13.5, 0, 0, True, scale=1.15)
    # 9  a snowman
    put(9, 'gk_schneemann', 4, 10.2, 0); S['roadsidePeople'].append({'atM': KEHREN[8] - 9, 'side': OUT[9], 'lat': 10.5, 'count': 2, 'pose': 'cheer', 'face': 'road', 'kids': 1})
    # 10 ibex on a rock
    put(10, 'gk_crag', 5, 12.0, 0); put(10, 'gk_steinbock', 5, 11.8, 78, 2.35, scale=1.25); put(10, 'gk_steinbockb', -8, 11.5, -60, .05, scale=1.15)
    # 11 the Witches' Kitchen
    put(11, 'gk_kessel', 4, 10.8, 0, .4, scale=1.15)
    # 13 the snow blower at the wall
    put(13, 'gk_fraese', -13, 11.0, 180 + 34, .03, scale=1.25); S['snowPlume'] = [{'atM': KEHREN[12] - 13, 'right': sg[13] * 11.8, 'upM': 3.7, 'outM': sg[13] * 16, 'alongM': 3, 'highM': 7.5, 'wideM': 6.5, 'puffs': 300}]
    # 14 the wall stands open; skis left in the snow
    put(14, 'gk_ski', -11, 8.4, 0, .1); put(14, 'al_benk', 6, 8.8, 180, .1)

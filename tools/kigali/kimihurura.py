"""Kimihurura, km 12.75-13.98: rough setts between dark stone walls, small houses shoulder to shoulder, lamps low over the street, and the crowd ten deep where the ground allows it. Two places stay open over a low wall, so that the hills and their lights show."""
from . import COB, HEAD
from .road import edge

OPEN = [(13140, 13185, 1), (13505, 13550, 1), (13838, 13880, -1)]      # (from, to, side) where one looks out


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; T = S['street']['items']; FE = S['street']['fences']; name = {1: 'right', -1: 'left'}; mouth = api['mouth']
    it = lambda q, s, sd, lat, **o: T.append({'asset': q, 'atM': round(s, 1), 'side': name[sd], 'lat': round(lat, 2), 'r': .5, **o})
    CB = S['cityBlocks']; hit = lambda q: any(q['side'] == name[sd] and q['fromM'] < b + 2 and q['fromM'] + q['widths'][0] > a - 2 for a, b, sd in OPEN); CB['infill'] = [q for q in CB['infill'] if not hit(q)]
    CB['open'] += [{'fromM': a, 'toM': b, 'side': name[sd], 'outM': 70} for a, b, sd in OPEN]
    for sd in (1, -1): FE.append({'fromM': COB + 8, 'toM': HEAD - 8, 'side': name[sd], 'asset': 'kg_roche', 'stepM': 4.0, 'back': .25, 'tight': 1, 'clearM': .6})
    fill = [(q['fromM'], q['fromM'] + q['widths'][0], 1 if q['side'] == 'right' else -1) for q in CB['infill']]
    for sd in (1, -1):
        s, k = COB + 26, 0
        while s < HEAD - 20:
            if mouth(s, sd, 4) or any(a - 4 < s < b + 4 and q == sd for a, b, q in OPEN): s += 6; continue
            gap = not any(u - .8 < s < v + .8 and q == sd for u, v, q in fill)
            if gap and k % 2 == 0: it('kg_steps', s, sd, edge(s, sd) + .35, foot=False)
            k += 1; s += 17
    # the race on it: people right to the stones
    S['raceDay']['crowd'] = [q for q in S['raceDay']['crowd'] if not COB - 40 < q['fromM'] < HEAD]

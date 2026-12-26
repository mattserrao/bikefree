"""The fjord: a white ship at anchor and one great waterfall across the water, both in line of sight from the quay, from the ledge at Flydalsjuvet and from the summit; thinner ones beside it; another on the wall over the village; a ferry on its way down the fjord."""
import math
from . import way

SHIP = (62.1110, 7.1853)      # 1.6 km from the start, 2.9 km from Flydalsjuvet, 8.2 km from the finish; 285 m long: half as long again as a ship of its kind
GREAT = (62.1301, 7.1464, 850, 130)      # its lip, the height, how wide: 850 m of water straight across the fjord, on the only wall that faces the start, Flydalsjuvet and the summit alike
NEAR = (62.0941, 7.1896, 551, 44)      # on the wall over the village: 30° high from km 0.4, 17° from Flydalsjuvet; not seen from the summit
SISTERS = [(62.1301, 7.1368, 860, 56), (62.1301, 7.1410, 830, 44), (62.1301, 7.1525, 840, 50), (62.1301, 7.1560, 870, 62)]


def apply(S, api):
    P = S['place']; P[:] = [q for q in P if q['asset'] not in ('no_cruise', 'no_ferje', 'no_skoyteb')]; S['kits'] = S['kits'] + ['models/dalsnibba/dalsnibba.json']
    P.append(api['pinned']('db_cruise', *SHIP, 42, yAbs=0, scale=1.43, clearM=0, keep=True)); S['placeReachM'] = {**S.get('placeReachM', {}), 'db_cruise': 12000}
    S['rideBoats'] = {'list': [{'asset': 'no_ferje', 'path': [[0, 62.1040, 7.1990], [1200, 62.1062, 7.1945], [3400, 62.1092, 7.1880], [9000, 62.1124, 7.1760], [19500, 62.1150, 7.1650], [19990, 62.1152, 7.1640]], 'turnDeg': 0, 'scale': 1.5, 'wakeM': 700, 'wakeWideM': 90, 'rollDeg': .6},
                               {'asset': 'no_skoyteb', 'path': [[0, 62.1032, 7.2010], [3400, 62.1052, 7.1960], [19990, 62.1078, 7.1905]], 'scale': 1.6, 'wakeM': 120, 'wakeWideM': 24, 'rollDeg': 3}], 'foam': [[0, .8]]}
    fall = lambda name, la, lo, h, w: {'name': name, 'lat': la, 'lon': lo, 'upM': 8, 'downM': h, 'widthM': w, 'wetM': 26, 'bold': 1, 'liftM': 2.5}
    ours = [fall('The great fall', *GREAT), fall('The fall over the village', *NEAR)] + [fall(f'Sister {i + 1}', *q) for i, q in enumerate(SISTERS)]; near = lambda f: min(math.hypot((f['lat'] - q['lat']) * way.K, (f['lon'] - q['lon']) * way.KX) for q in ours)
    S['mountainRoad']['waterfalls'] = ours + [{**f, 'widthM': round(f['widthM'] * 2.2, 1)} for f in S['mountainRoad']['waterfalls'] if near(f) > 900 and f['lat'] < 62.095][::3]      # (few and broad: many thin ones read as scratches)
    s = lambda name, a, b, topM, wideM, **o: dict(name=name, lat=a, lon=b, topM=topM, wideM=wideM, **o)
    S['sights'] = S.get('sights', []) + [s('Geirangerfjord', 62.1110, 7.1853, 40, 700, minDeg=3, share=.005), s('The great fall', GREAT[0] - .0016, GREAT[1], 850, 200, footM=60, minDeg=6)]

"""The pass: Litleelva running down beside the road, cairns that led over before there was a road, hikers, and Djupvatnet, where the ice is breaking up."""
import math
from . import ground, way

ICE = (62.02745, 7.30104, 1017.5)


def apply(S, api):
    P = S['place']; M, off, lev = ground.brook(); S['streams'] = S.get('streams', []) + [{'name': 'Litleelva', 'path': [[*way.at(m, -o)] for m, o in list(zip(M, off))[::-2]], 'widthM': 5, 'beck': .55, 'bedM': .7, 'bank': False, 'roadKeepM': 11}]
    P.append({'asset': 'db_isflak_snow', 'lat': ICE[0], 'lon': ICE[1], 'pinned': True, 'overRoad': True, 'rot': 0, 'scale': 4, 'yAbs': ICE[2], 'clearM': 0, 'keep': True}); S['placeReachM'] = {**S.get('placeReachM', {}), 'db_isflak_snow': 5200, 'db_troll': 1500, 'db_blokka_wornrock': 800, 'db_blokkb_wornrock': 800, 'db_blokkc_wornrock': 600}
    P += [{'asset': 'db_troll', 'atM': 12930, 'side': 'right', 'lateralM': 11, 'scale': 1.0, 'rot': 34, 'clearM': 3, 'keep': True, 'y': -.2}] + [{'asset': 'db_troll', 'atM': m, 'side': s, 'lateralM': l, 'scale': k, 'rot': r, 'clearM': 2, 'keep': True, 'y': -.15} for m, s, l, k, r in ((15032, 'left', 11.5, .62, -30), (15036, 'left', 9.4, .34, -36), (15040, 'left', 10.6, .42, -20))]      # (further on, the troll's wife and children)
    P += [{'asset': 'no_varde', 'atM': m, 'side': s, 'lateralM': l, 'scale': k, 'rot': r, 'clearM': 1, 'keep': True} for m, s, l, k, r in ((14205, 'right', 10.5, 2.4, 0), (11420, 'right', 10, 1.4, 0), (11960, 'left', 11, 1.5, 40), (12480, 'right', 11, 1.3, 90), (13380, 'right', 10, 1.6, 20), (13860, 'right', 12, 1.4, 70), (14340, 'right', 11, 1.5, 10), (14760, 'right', 12, 1.7, 50), (15140, 'left', 11, 1.4, 0), (16540, 'left', 11, 1.5, 30))]
    P += [{'asset': f'db_blokk{c}_wornrock', 'atM': m, 'side': s, 'lateralM': l, 'rot': r, 'scale': k, 'y': -.6, 'clearM': 0, 'keep': True} for c, m, s, l, r, k in (('a', 14152, 'right', 11, 40, 2.7), ('c', 14163, 'right', 14, 200, 1.1), ('b', 14144, 'right', 9.5, 120, .6), ('b', 14252, 'left', 13, 75, 2.6), ('c', 14229, 'left', 10.5, 10, .7))]      # (what the ice left on the flat)
    S['roadsidePeople'] = S.get('roadsidePeople', []) + [{'atM': 13290, 'side': 'right', 'lat': [8.4, 10.4], 'alongM': 3, 'count': 4, 'pose': 'talk', 'face': 'around', 'kids': 0}]
    herd = lambda m, sd, lat, kind, n, spread, k: S['herdSpots'].append({'atM': m, 'side': sd, 'lat': lat, 'kind': kind, 'count': n, 'spreadM': spread, 'walk': .3, 'scale': k}); S.setdefault('herdSpots', [])
    herd(13760, 'right', 12, ['caribouCow', 'caribouBull'], 6, 6, 1.2); herd(14480, 'right', 11, ['caribouCow', 'caribouBull', 'caribouCow'], 9, 8, 1.2); herd(14520, 'right', 14, ['caribouCow'], 5, 6, 1.15); herd(12180, 'right', 13, 'ptarmigan', 6, 2, 2.2)
    hut = next(q for q in P if q['asset'] == 'no_hytte' and 'lat' in q); m, d, r = way.metre(hut['lat'], hut['lon'], 15400, 15950); hut['lat'], hut['lon'] = way.at(15752, 23.)      # (the lodge stood with its corner at the road's edge)

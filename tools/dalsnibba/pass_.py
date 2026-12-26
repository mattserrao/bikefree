"""The pass: Litleelva running down beside the road, cairns that led over before there was a road, hikers resting by the water, and Djupvatnet, where the ice is breaking up."""
import math
from . import ground, way

ICE = (62.02745, 7.30104, 1017.5)


def apply(S, api):
    P = S['place']; M, off, lev = ground.brook(); S['streams'] = S.get('streams', []) + [{'name': 'Litleelva', 'path': [[*way.at(m, -o)] for m, o in list(zip(M, off))[::-2]], 'widthM': 5, 'beck': .55, 'bedM': .7, 'bank': False, 'roadKeepM': 11}]
    P.append({'asset': 'db_isflak_snow', 'lat': ICE[0], 'lon': ICE[1], 'pinned': True, 'overRoad': True, 'rot': 0, 'scale': 4, 'yAbs': ICE[2], 'clearM': 0, 'keep': True}); S['placeReachM'] = {**S.get('placeReachM', {}), 'db_isflak_snow': 5200, 'dy_steinkarl_rock': 1500, 'lc_wornrocka': 800, 'lc_wornrockb': 800, 'lc_wornrockc': 600}
    P += [{'asset': 'dy_steinkarl_rock', 'atM': 12930, 'side': 'right', 'lateralM': 13, 'scale': .8, 'rot': -18, 'clearM': 3, 'keep': True, 'y': -.2}]
    P += [{'asset': 'no_varde', 'atM': m, 'side': s, 'lateralM': l, 'scale': k, 'rot': r, 'clearM': 1, 'keep': True} for m, s, l, k, r in ((11420, 'right', 10, 1.4, 0), (11960, 'left', 11, 1.5, 40), (12480, 'right', 11, 1.3, 90), (13380, 'right', 10, 1.6, 20), (13860, 'right', 12, 1.4, 70), (14340, 'right', 11, 1.5, 10), (14760, 'right', 12, 1.7, 50), (15140, 'left', 11, 1.4, 0), (16540, 'left', 11, 1.5, 30))]
    S['roadsidePeople'] = S.get('roadsidePeople', []) + [{'atM': 13585, 'side': 'left', 'lat': [8.4, 10.4], 'alongM': 3, 'count': 4, 'pose': 'sit', 'face': 'around', 'kids': 0}]
    herd = lambda m, sd, lat, kind, n, spread, k: S['herdSpots'].append({'atM': m, 'side': sd, 'lat': lat, 'kind': kind, 'count': n, 'spreadM': spread, 'walk': .3, 'scale': k}); S.setdefault('herdSpots', [])
    herd(14480, 'right', 15, ['caribouCow', 'caribouBull', 'caribouCow'], 9, 8, 1.2); herd(14520, 'right', 19, ['caribouCow'], 5, 6, 1.15); herd(12180, 'right', 13, 'ptarmigan', 6, 2, 2.2)
    hut = next(q for q in P if q['asset'] == 'no_hytte' and 'lat' in q); m, d, r = way.metre(hut['lat'], hut['lon'], 15400, 15950); hut['lat'], hut['lon'] = way.at(m, (1 if r > 0 else -1) * max(17., d))      # (the lodge stood with its corner at the road's edge)

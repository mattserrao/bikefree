"""The citadel and the way to it: through the gate, along the storehouses, round the shoulder of the farming hill, and there it is."""
import json, os
from . import land, way
GATE = 8556


def far(asset, e, n, y=land.PLAZA, clear=0, **o): la, lo = land.latlon(e, n); return {'asset': asset, 'lat': la, 'lon': lo, 'rot': 0, 'pinned': True, 'overRoad': True, 'yAbs': y, 'clearM': clear, **o}


def apply(S, api):
    P, put, END, FIN = S['place'], api['put'], api['END'], api['FIN']; old = ('an_ciudadela', 'an_ciudadelab', 'an_ciudadelac', 'an_ingreso', 'an_muroinca', 'an_llamas'); P[:] = [q for q in P if q['asset'] not in old and not (q['asset'] in ('an_bus', 'an_puesto') and q.get('atM', 0) > 400)]
    S['kits'] = S['kits'] + ['models/machupicchu/city.json']
    P += [far(f'mp_{n}{t}', *m) for n, m in (('farm', (95, -150)), ('south', (0, 90)), ('north', (0, 300))) for t in ('', '_ashlar', '_cesped')]
    P += [far(f'mp_{k}', x, -z, round(land.PLAZA + y - .02, 2)) | {'rot': yaw} for x, z, y, yaw, k in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beds.json')))]
    import numpy as np; g = np.random.default_rng(17)      # tufts and flowers on the lawns before the last view, thickest along the feet of the walls
    for _ in range(1500):
        e, n = g.uniform(-78, 96), g.uniform(-70, 120); q = [float(land.level(e + a, n + b)) for a, b in ((0, 0), (2.4, 0), (-2.4, 0), (0, 2.4), (0, -2.4))]
        if float(land.built(e, n)) < .95 or float(land.road(e, n)[0]) < 11 or q[0] > min(q) or (max(q) == q[0] and g.random() < .80): continue
        P.append(far('mp_pasto', round(e, 1), round(n, 1), round(q[0] - .02, 2)) | {'rot': int(g.integers(360)), 'scale': round(float(g.uniform(.8, 1.5)), 2)})
    P += [put('mp_puerta_ashlar', GATE, 'right', 0, facing='along', rot=0, overRoad=True, keep=True, clearM=12, yAbs=round(way.ele(GATE) - .1, 2))]
    S['placeReachM'] = {f'mp_{n}{t}': 3200 for n in ('farm', 'south', 'north') for t in ('', '_ashlar', '_cesped')}
    S['placeReachM'].update({f'mp_{k}': 430 for k in ('maiz', 'quinua', 'kiwicha', 'papa', 'pasto')}); S['groundMesh'].update(easeM=[8, 17], coreM=8)
    S['road'].update(one=1, oneFromM=GATE - 6, summer=1, sett=[.78, .52], arch=0, wear=1.1, damp=[[0, .35], [1800, .3], [4500, .55], [8500, .5], [8720, .16], [END, .08]])
    Z = [q for q in S['road']['zones'] if q['fromM'] < 8000]; Z[-1]['toM'] = GATE - 6; S['road']['zones'] = Z + [{'fromM': GATE - 6, 'toM': END, 'surface': 'cobble', 'tone': 1.5, 'warm': .16, 'centre': 0, 'edges': False}]
    S['paving'] = [q for q in S['paving'] if q['toM'] < 1000]
    S['mountainRoad']['guardwalls'][0].update(toM=8490, footRock=True, footFlush=True, minRunM=24, stones=['#8c8678', '#7b766a', '#999283']); W = S['mountainRoad']['guardwalls'][0]; S['mountainRoad']['guardwalls'] = [{**W, 'toM': 8028}, {**{k: v for k, v in W.items() if k != 'footRock'}, 'fromM': 8028, 'toM': 8112}, {**W, 'fromM': 8112}]; S['noGantryM'] = [6390]; S['noStartGantryM'] = [2500]; S['road']['soaked'] = []
    # what the map has standing on the hill beside the citadel goes (python3 tools/drop_houses.py machupicchu)
    S['places']['none'] += [[*land.latlon(e, n), r] for e, n, r in ((90, -150, 210), (0, 80, 190), (0, 260, 190), (230, -300, 120), (-60, 700, 330))]
    S['finishView'] = {**S['finishView'], 'coastM': 22, 'brakeMps2': 4, 'bearingDeg': 352, 'turnDeg': 12, 'side': 'left', 'lane': 0, 'pushM': 4, 'liftM': 15, 'pitchDeg': -3, 'arcM': 0, 'arcUpM': 0, 'swingS': 7, 'holdS': 6, 'viewDeg': None}
    S['finishView'] = {k: v for k, v in S['finishView'].items() if v is not None}

"""The three sights: the Scafells (a model on raised land), the Roman fort on its shelf, the hairpins; and where the rider's eye is led to them (tools/sights/glances.json has the camera turns)."""
import math
from . import ground, scafell, way

SCAFELL = (-5780., -2950.)


def ll(x, z): return way.latlon(x, z)


def apply(S, api):
    P = S['place']; P[:] = [q for q in P if q['asset'] not in ('gb_fort', 'gb_kerb', 'gb_passing', 'gb_grid', 'gb_fold', 'gb_packhorse', 'gb_finger', 'gb_phone')]; S['kits'].append('models/hardknott/hardknott.json')
    pin = lambda asset, x, z, bearing, **o: {'asset': asset, 'lat': ll(x, z)[0], 'lon': ll(x, z)[1], 'rot': round(-bearing, 2), 'pinned': True, 'overRoad': True, **o}
    P.append(pin('hk_scafells', *scafell.MID, 0, yAbs=0, scale=scafell.K, clearM=0))
    F = ground.FORT; i = way.idx(F['m']); P.append(pin('hk_fort_arches', *way.plan(F['m'], F['right']), way.head(F['m']) + 270, yAbs=round(float(way.Y[i]) + F['up'], 2), clearM=60))
    S['placeReachM'] = {**S.get('placeReachM', {}), 'hk_scafells': 20000, 'hk_fort_arches': 2600}
    x, z = way.plan(F['m'], F['right'])
    for q in S['sights']:
        if q['name'] == 'The Scafells': q.update(lat=ll(*SCAFELL)[0], lon=ll(*SCAFELL)[1], topM=1075, wideM=2200)
        if q['name'] == 'The fort': q.update(lat=ll(x, z)[0], lon=ll(x, z)[1], heightM=5, wideM=130, minDeg=1)
    S['terrainBuild'].pop('levels', None)

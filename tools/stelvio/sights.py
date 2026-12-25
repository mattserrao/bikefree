"""The Ortler (a model on raised land, ortler.py) and what the check reads as this road's sights."""
from . import ortler, way


def apply(S, api):
    S['kits'].append('models/stelvio/stelvio.json'); la, lo, top = ortler.PEAK
    S['place'].append({'asset': 'sv_ortler_wornrock', 'lat': la, 'lon': lo, 'rot': 0, 'pinned': True, 'overRoad': True, 'yAbs': ortler.MIDY, 'scale': ortler.K, 'clearM': 0}); S['placeReachM'] = {**S.get('placeReachM', {}), 'sv_ortler_wornrock': 30000}
    S['sights'] = [{'name': 'Ortler', 'lat': la, 'lon': lo, 'topM': top, 'wideM': 3000}]; S['glaciers'] = []
    S['summitLight'] = {'azDeg': 62, 'upDeg': 8, 'color': '#ff7a52', 'softM': 200, 'assets': 'sv_ortler_wornrock', 'keys': [[0, 3700, 0], [900, 3650, .55], [4000, 3350, .95], [9200, 2900, 1.0], [10900, 2500, .8], [12600, 2200, .25], [14000, 2000, 0]]}

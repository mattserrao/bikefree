"""The Galenstock over the finish (a model on raised land, galenstock.py), the last light on it, and what the check reads as this road's sights."""
from . import galenstock as G, plan, way


def apply(S, api):
    S['kits'] = [*S['kits'], 'models/furka/furka.json']; la, lo, top = G.PEAK
    S['place'].append({'asset': 'fu_galenstock_wornrock', 'lat': la, 'lon': lo, 'rot': G.ROT, 'pinned': True, 'overRoad': True, 'yAbs': G.MIDY, 'scale': G.shape.K, 'clearM': 0}); S['placeReachM'] = {**S.get('placeReachM', {}), 'fu_galenstock_wornrock': 30000}
    ice = way.ll(2300, 5080); S['sights'] = [{'name': 'The Rhone Glacier', 'lat': ice[0], 'lon': ice[1], 'topM': 2330, 'wideM': 560}, {'name': 'Hotel Belvédère', 'lat': 46.576667, 'lon': 8.388364, 'heightM': 20, 'wideM': 30, 'minDeg': 3}, {'name': 'Galenstock', 'lat': la, 'lon': lo, 'topM': top, 'wideM': 2400}]

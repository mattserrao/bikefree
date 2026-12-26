"""The great rock (rock_kit.py): the gap at km 2.24, combs of fluted limestone, the horn in the knot, the arch in the cove."""
from . import build as B, land, way as W

TOWER = (-304., -746.)      # (on the sea side of km 3.17: it stands ahead of the rider from km 2.45 on)


def apply(S, api):
    S['sculptedRock'] = {'file': 'models/sacalobra/rock.bin.gz', 'nearM': 160, 'farM': 700, 'reachM': 2600, 'phone': {'_vrachos': .5, '_wornrock': .2}}
    # the tower that watched the bay stands alone on its knoll
    x, z = TOWER; la, lo = W.latlon(x, z); y = float(min(B.ground([x + a], [z + b])[0] for a in (-3, 0, 3) for b in (-3, 0, 3))); S['place'].append({'asset': 'es_torre', 'lat': la, 'lon': lo, 'rot': 20, 'pinned': True, 'clearM': 8, 'scale': 1.5, 'yAbs': round(y - .3, 2)}); S['placeReachM']['es_torre'] = 1800

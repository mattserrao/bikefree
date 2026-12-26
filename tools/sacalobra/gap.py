"""The great rock (rock_kit.py): the gap at km 2.24, combs of fluted limestone, the horn in the knot, the arch in the cove."""
from . import land, way as W


def apply(S, api):
    S['sculptedRock'] = {'file': 'models/sacalobra/rock.bin.gz', 'nearM': 160, 'farM': 700, 'reachM': 2600, 'phone': {'_vrachos': .5}}
    # the tower that watched the bay stands alone over the pines
    x, z = W.plan(2790, -46); la, lo = W.latlon(x, z); S['place'].append({'asset': 'es_torre', 'lat': la, 'lon': lo, 'rot': 20, 'pinned': True, 'clearM': 8, 'scale': 1.25})

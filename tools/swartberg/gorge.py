"""The gorge: two narrows of folded red rock and a sunny pocket with a stream between them."""
from . import plan as P, way as W


def apply(S, api):
    S['sculptedRock'] = {'file': 'models/swartberg/rock.bin.gz', 'nearM': 240, 'farM': 800, 'reachM': 6000, 'phone': {'_vrachosfold': .19}}

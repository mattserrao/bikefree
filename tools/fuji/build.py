"""Setting things down: S['roadKit'] items by the road (at the road's height, on the ground, or on a floor of their own)."""
from . import way
KIT = 'models/fuji/street.json'


def kit(S): return S.setdefault('roadKit', {'kit': KIT, 'kits': [], 'items': [], 'live': True, 'fade': .6, 'shadow': {'none': ['fu_hodo', 'fu_roji', 'fg_hiroba', 'fu_ueki', 'fu_fuda']}, 'lie': {'fg_rope': 9, 'fg_dan': 6}})
def put(S, asset, m, lat, **o):
    """lat: metres from the road's middle, + right, − left; up: over the road's own height there (left out: on the ground)"""
    up = o.pop('up', None); q = {'asset': asset, 'atM': round(m, 1), 'side': 'right' if lat > 0 else 'left', 'lat': round(abs(lat), 2), **({'y': round(way.ele(m) + up, 3)} if up is not None else {}), **o}; kit(S)['items'].append(q); return q
def lean(m, half, side):      # how a slab must lean to lie along the road: up per metre towards its right-hand end
    g = (way.ele(m + half) - way.ele(m - half)) / (2 * half); return round(g * side, 4)

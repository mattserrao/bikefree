"""[big sur treatment, 24 Dec 2026] Highway 1 from Carmel Highlands to Big Sur village and home again, part by part: each file has apply(S, api), called by tools/bigsur_scenes.py, in the metres the app rides (way.py). ground.py and cover.py are run by hand: they write the land and what grows on it."""
import importlib
from . import way

PARTS = ('base', 'bridges', 'coast', 'places', 'life', 'light')


def dress(S, api):
    from . import ground; api['W'] = way; api['BENCHES'] = ground.BENCHES
    for p in PARTS: importlib.import_module(f'bigsur.{p}').apply(S, api)
    return S

"""Trollstigen's own parts (24 Dec 2026): each has apply(S, api) and is called at the end of trollstigen() in tools/norway_scenes.py. The land is shaped by ground.py, the models by kit.py; way.py measures the road as the app does."""
from . import sights, bends, river, places, farms, life

PARTS = (sights, bends, river, places, farms, life)


def dress(S, api):
    for p in PARTS: p.apply(S, api)
    return S

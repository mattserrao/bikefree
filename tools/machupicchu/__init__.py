"""Machu Picchu's own parts (25 Dec 2026): each has apply(S, api) and is called at the end of machupicchu() in tools/andes_scenes.py. The road's last 340 m are drawn by line.py, the land by ground.py on land.py's surface, what grows on it by cover.py,
the citadel by city.py out of the reusable Inca parts in tools/inca, other models by kit.py; way.py measures the road as the app does (line.json)."""
from importlib import import_module

PARTS = ('hero', 'light', 'town', 'fall', 'bends', 'stairs', 'plants', 'forest', 'life')


def dress(S, api):
    for p in PARTS: import_module(f'machupicchu.{p}').apply(S, api)
    return S

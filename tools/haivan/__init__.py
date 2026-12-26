"""[haivan treatment, 25 Dec 2026] Hải Vân Pass's own parts, called at the end of haivan() in tools/nextregions_scenes.py: each file has apply(S, api).
In this order when the map itself changes: road.py (the last 740 m, drawn along the beach) → way.py (the ride's metres, line.json) → ground.py (the land) → cover.py, tools/drop_houses.py (what the map says stands there) → street_kit.py (models)."""
import importlib

PARTS = ('light', 'places', 'woods', 'life')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'haivan.{p}').apply(S, api)
    return S

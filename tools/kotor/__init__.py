"""Kotor's own parts (24 Dec 2026): each has apply(S, api) and is called at the end of kotor() in tools/wave2b_scenes.py. By hand, when the road, the land or a model changes: line.py, ground.py, houses.py, kit.py (they write files); the rest only change the scene."""
import importlib
PARTS = ('start', 'bends', 'bay', 'plateau')


def dress(S, api):
    S['kits'] = S['kits'] + ['models/kotor/boka.json']
    for p in PARTS: importlib.import_module(f'kotor.{p}').apply(S, api)
    return S

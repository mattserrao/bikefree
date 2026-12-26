"""[vallesagrado treatment, 26 Dec 2026] The Sacred Valley's own parts: each has apply(S, api) and is called at the end of vallesagrado() in tools/andes_scenes.py. The land is shaped by ground.py on land.py's surfaces, painted by fields.py; the terraces and the salt pans come from city.py
(on tools/inca), the white mountain from peak.py, other models from kit.py; way.py measures the road as the app does (line.json)."""
from importlib import import_module

PARTS = ('hero', 'light', 'festival', 'valley', 'town', 'fields_', 'life')


def dress(S, api):
    for p in PARTS: import_module(f'vallesagrado.{p}').apply(S, api)
    return S

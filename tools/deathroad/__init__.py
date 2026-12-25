"""Death Road's own parts (24 Dec 2026): each has apply(S, api) and is called at the end of deathroad() in tools/andes_scenes.py. The land is shaped by ground.py, the models by kit.py; way.py measures the road as the app does (line.json)."""
from . import ledge, water, light, forest, places, life

PARTS = (ledge, water, light, forest, places, life)


def dress(S, api):
    for p in PARTS: p.apply(S, api)
    return S

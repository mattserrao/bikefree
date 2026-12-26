"""[alpedhuez treatment, 26 Dec 2026] Alpe d'Huez's own parts, called by tools/alpedhuez_scenes.py: each file has apply(S, api). Morning in Gap, a hot valley, evening gold on the 21 bends.
template.json: the scene before the treatment (others copy it: leave it alone). way.py: the road as the ride counts it."""
import importlib

PARTS = ()


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    return S

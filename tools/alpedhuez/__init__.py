"""[alpedhuez treatment, 26 Dec 2026] Alpe d'Huez's own parts, called by tools/alpedhuez_scenes.py: each file has apply(S, api). Morning in Gap, a hot valley, evening gold on the 21 bends.
template.json: the scene before the treatment (others copy it: leave it alone). way.py: the road as the ride counts it."""
import importlib

BENDS = (114302, 114981, 115144, 115406, 115739, 115973, 116607, 116964, 117676, 118135, 118623, 119180, 119718, 120296, 120784, 121892, 122405, 122854, 123685, 124114, 124617)      # the 21, from below: number 21 first
PARTS = ('base', 'cols', 'byway', 'town', 'bends', 'seven', 'resort', 'looks')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    return S

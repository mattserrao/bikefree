"""[rastro treatment, 26 Dec 2026] Serra do Rio do Rastro's own parts, called at the end of rastro() in tools/nextregions_scenes.py: each file has apply(S, api). plan.py says where everything lies; the ground, the models and the scene read the same numbers.
In this order when the map itself changes: line.py (the loop on the rim) → way.py (road.json) → ground.py (the land) → cover.py (what the map says grows and stands there) → kit.py (models/rastro/street.json) → looks.py (camera turns) → tools/nextregions_scenes.py rastro."""
import importlib

PARTS = ('light', 'valley', 'gorge', 'wall', 'rim', 'life')


def dress(S, api):
    from . import way
    api = {**api, 'END': way.END, 'FIN': way.END - 30}
    for p in PARTS: importlib.import_module(f'rastro.{p}').apply(S, api)
    return S

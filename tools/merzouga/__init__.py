"""[merzouga treatment, 26 Dec 2026] Merzouga's own parts, called at the end of merzouga() in tools/morocco_scenes.py: base, town, desert, camp, each with apply(S, api). plan.py says where everything lies.
When the map itself changes, in this order: road.py (the last 1.5 km) → tools/build_terrain_grid.py merzouga → way.py → ground.py (the land) → dunes.py (the erg's skin) → paint.py (the colours) → kit.py (models) → glances.py (camera) → morocco_scenes.py merzouga"""
import importlib

PARTS = ('base', 'town', 'desert', 'camp')


def dress(S, api):
    for p in PARTS:
        try: m = importlib.import_module(f'merzouga.{p}')
        except ModuleNotFoundError as e:
            if e.name != f'merzouga.{p}': raise
            continue
        m.apply(S, api)
    return S

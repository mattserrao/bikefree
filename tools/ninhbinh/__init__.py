"""[ninhbinh treatment, 25 Dec 2026] Ninh Bình's own parts. The map, made whole by hand: plan.py (road, water, ridge, cave), towers.py, layout.py (houses) → road.py (the GPX), way.py (the ride's metres), land.py (the ground), surface.py (fields and cover). In that order, each only when the plan changes.
The scene, called at the end of ninhbinh() in tools/nextregions_scenes.py: each part has apply(S, api)."""
import importlib
PARTS = ('scene', 'places', 'life')


def dress(S, api):
    from . import land; api['ground'] = lambda x, y: float(land.shape(*land.np.meshgrid(land.np.arange(x - 45, x + 46, 5.), land.np.arange(y + 45, y - 46, -5.)))[0][9, 9])
    for p in PARTS: importlib.import_module(f'ninhbinh.{p}').apply(S, api)
    return S

"""[ninhbinh treatment, 25 Dec 2026] Ninh Bình's own parts. The map, made whole by hand: plan.py (road, water, ridge, cave), towers.py, layout.py (houses) → road.py (the GPX), way.py (the ride's metres), land.py (the ground), surface.py (fields and cover). In that order, each only when the plan changes.
The scene, called at the end of ninhbinh() in tools/nextregions_scenes.py: each part has apply(S, api)."""
import importlib
PARTS = ('scene',)


def dress(S, api):
    for p in PARTS: importlib.import_module(f'ninhbinh.{p}').apply(S, api)
    return S

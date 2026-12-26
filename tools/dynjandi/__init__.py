"""Dynjandi's own parts [dynjandi treatment, 25 Dec 2026]. The map: squeeze.py (the heath drawn together), plan.py (road, fjords, tarns, waterfall and river by hand), road.py → the GPX, land.py → the ground, surface.py → what lies on it, way.py (the ride's metres), glances.py (the camera's turns). In that order, each only when the plan changes.
The scene, called at the end of dynjandi() in tools/nextregions_scenes.py: ground, water, places, life, each with apply(S, api)."""


def dress(S, api):
    from . import base, water, places, life
    base.apply(S, api); water.apply(S, api); places.apply(S, api); life.apply(S, api)
    return S

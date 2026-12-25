"""Jökulsárlón's own parts [jokulsarlon treatment, 25 Dec 2026]. The map: squeeze.py (the coast drawn together), plan.py (road, glaciers, lagoons, rivers by hand), road.py → the GPX, land.py → the ground, surface.py → what lies on it, way.py (the ride's metres). In that order, each only when the plan changes.
The scene, called at the end of jokulsarlon() in tools/nextregions_scenes.py: ground, ice, places, life, each with apply(S, api)."""


def dress(S, api):
    from . import base, ice, life, places
    base.apply(S, api); ice.apply(S, api); places.apply(S, api); life.apply(S, api)
    return S

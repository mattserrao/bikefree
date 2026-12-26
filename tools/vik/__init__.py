"""Vík's own parts [vik treatment, 25 Dec 2026]. The map: squeeze.py (the coast drawn together), plan.py (road, cliffs, falls, shore and rivers by hand), road.py → the GPX, land.py → the ground, surface.py → what lies on it, way.py (the ride's metres). In that order, each only when the plan changes.
The scene, called at the end of vik() in tools/nextregions_scenes.py: ground, rock and water, places, life, each with apply(S, api)."""


def dress(S, api):
    from . import base, life, places, rock
    base.apply(S, api); rock.apply(S, api); places.apply(S, api); life.apply(S, api)
    return S

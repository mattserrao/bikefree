"""Avenue of the Giants' own parts [giants treatment, 25 Dec 2026]. The map: survey.json (OpenStreetMap), plan.py (the line and what stands where), road.py → the GPX, way.py (the ride's metres as the app draws them), ground.py → the land. Each only when the plan changes, in that order.
The scene, called at the end of giants() in tools/nextregions_scenes.py: each part with apply(S, api)."""


def dress(S, api):
    from . import base, forest, light, life, places
    for p in (base, forest, light, life, places): p.apply(S, api)
    return S

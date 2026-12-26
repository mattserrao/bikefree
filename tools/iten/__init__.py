"""Iten's own parts (26 Dec 2026): each has apply(S, api) and is called at the end of iten() in tools/nextregions_scenes.py. plan.py says what lies where, ground.py shapes the land once, way.py measures the road as the app does (line.json)."""


def dress(S, api):
    from . import land, light, life, places
    for p in (land, places, life, light): p.apply(S, api)
    return S

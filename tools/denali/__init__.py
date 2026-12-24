"""Denali Park Road's own parts [denali treatment, 24 Dec 2026]: ground.py shapes the baked land once; the rest have apply(S, api), called at the end of denali() in tools/wave2c_scenes.py.
Not to be touched here: the red and gold tundra, the thin black spruce, the gravel road, the steel bridge at Pretty Rocks, the emptiness of Sable Pass."""


def dress(S, api):
    from . import life, places, rivers
    rivers.apply(S, api); places.apply(S, api); life.apply(S, api)
    return S

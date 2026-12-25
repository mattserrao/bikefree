"""Hell's Gate's own parts (25 Dec 2026): each has apply(S, api) and is called at the end of hellsgate() in tools/nextregions_scenes.py. plan.py says where the rock stands, ground.py shapes the land once, way.py measures the road as the app does (line.json)."""
from . import life, light, places, rock, steam

PARTS = (rock, places, steam, life, light)


def dress(S, api):
    for p in PARTS: p.apply(S, api)
    return S

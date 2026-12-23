"""Falls Creek's own parts (23 Dec 2026): each has apply(S, api) and is called at the end of falls() in tools/australia_scenes.py."""
from . import forest, light, places, life

PARTS = (forest, light, places, life)


def dress(S, api):
    for p in PARTS: p.apply(S, api)
    return S

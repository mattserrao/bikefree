"""Milford Road's own parts (23 Dec 2026): each has apply(S, api) and is called at the end of milford() in tools/newzealand_scenes.py."""
from . import forest, light, places, life

PARTS = (forest, light, places, life)


def dress(S, api):
    for p in PARTS: p.apply(S, api)
    return S

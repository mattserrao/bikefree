"""Ghisallo's own parts (24 Dec 2026): each has apply(S, api) and is called at the end of ghisallo() in tools/italy_scenes.py. ground.py and shore.py are run by hand (they write files); the rest only change the scene."""
from . import light, far, roadside, life
PARTS = (light, far, roadside, life)


def dress(S, api):
    for p in PARTS: p.apply(S, api)
    return S

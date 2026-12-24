"""Lofoten's own parts (24 Dec 2026): each has apply(S, api) and is called at the end of lofoten() in tools/norway_scenes.py."""
from . import winter, gallery, road, villages

PARTS = (winter, gallery, road, villages)


def dress(S, api):
    for p in PARTS: p.apply(S, api)
    return S

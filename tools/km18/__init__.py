"""KM18's own parts (24 Dec 2026): each has apply(S) and is called at the end of tools/km18_scene.py.
What stays as it was: the line, the climb, segments and race rules, the houses of the three barrio streets, the crowds' places, the footbridge and the turn to the valley at the finish."""
from . import ground, light, places, life

END, STREETS = 16830, [(1380, 1850), (4290, 4480), (5490, 5870)]
PARTS = (ground, light, places, life)


def put(asset, atM, side, lateralM, **o): return {'asset': asset, 'atM': atM, 'side': side, 'lateralM': lateralM, **o}


def dress(S):
    for p in PARTS: p.apply(S)
    return S

"""[wuling treatment, 24 Dec 2026] Wuling Pass's own parts, called at the end of wuling() in tools/iconic_scenes.py. Everything here is written in metres ridden, as the app counts them; the scene script counts
points of the road file (10 m each before its bends were smoothed), so points() turns the finished scene back and its own true_metres() then lands on the same metres again.
way.py: the road; forest.py, village.py, ridge.py: the three parts of the climb; kit.py: the models; ground.py: the land shaped by hand, run once."""
import math
import numpy as np
from . import forest, places, ridge, village
from .way import WAY, points, ridden

PARTS = (places, village, forest, ridge)


def dress(S, put, R):
    from polish.banks import Banks
    ridden(S); B = Banks('wuling'); W = WAY
    def level(m, sd, lat, r): h = [B.h(*W.at(m + a * r, (lat + b * r) * (1 if sd == 'right' else -1))) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]; return max(h) - min(h)
    up = lambda m: 'right' if W.up(m) > 0 else 'left'
    api = dict(put=put, up=up, dn=lambda m: 'left' if up(m) == 'right' else 'right', R=R, W=W, level=level, h=B.h, END=S['road']['zones'][-1]['toM'], FIN=S['raceDay']['finishM'])
    for p in PARTS: p.apply(S, api)
    return points(S)

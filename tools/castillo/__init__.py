"""[castillo treatment, 24 Dec 2026] Cerro Castillo's own parts, called at the end of castillo() in tools/patagonia_scenes.py: each file has apply(S, api).
The mountain: massif.py (its shape), ground.py (the land under it and before it), kit.py (the models)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RODE = 6371000 / 6378137      # (the app measures a ride on an earth of 6,371 km and lays it out on one of 6,378 km)


def way():
    """The road in metres as the rider counts them: at(m, right) → (lat, lon), near(lat, lon) → (off, along, side, height)."""
    from sea_slope import Way
    w = Way('castillo'); at, ele, head, near = w.at, w.ele, w.head, w.near
    w.at = lambda m, right=0.: at(m / RODE, right); w.ele = lambda m: ele(m / RODE); w.head = lambda m: head(m / RODE)
    def n(la, lo): r, m, s, h = near(la, lo); return r, m * RODE, s, h
    w.near = n; w.end = w.total * RODE; return w

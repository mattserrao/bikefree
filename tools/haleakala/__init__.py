"""[haleakala treatment, 24 Dec 2026] Haleakalā's own parts, called for its scene at the end of main() in tools/iconic_scenes.py, in metres ridden: each file has apply(S, api).
The land: land.py (cones, the lava flow, the places of all), ground.py (shapes the baked ground), paint.py (the crater's colours); the models: kit.py. template.json: the scene Teide, Masca and Timanfaya were made from."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RODE = 6371000 / 6378137      # (the app measures a ride on an earth of 6,371 km and lays it out on one of 6,378 km)


def way():
    """The road in metres as the rider counts them: at(m, right) → (lat, lon), near(lat, lon) → (off, along, side, height)."""
    from sea_slope import Way
    w = Way('haleakala'); at, ele, head, near = w.at, w.ele, w.head, w.near
    w.at = lambda m, right=0.: at(m / RODE, right); w.ele = lambda m: ele(m / RODE); w.head = lambda m: head(m / RODE)
    def n(la, lo): r, m, s, h = near(la, lo); return r, m * RODE, s, h
    w.near = n; w.end = w.total * RODE; return w


def apply(S, api):
    import importlib
    for part in ('lower', 'upper', 'rim', 'air'):
        importlib.import_module(f'haleakala.{part}').apply(S, api)
    return S

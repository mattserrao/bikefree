"""[chalten treatment, 24 Dec 2026] Fitz Roy's own parts, called at the end of chalten() in tools/patagonia_scenes.py: each file has apply(S, api).
The mountain: massif.py (its shape), ground.py (the land under it and before it), kit.py (the models). The ride: peaks.py, steppe.py (km 0–14), rise.py (km 14–22.4), village.py."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AHEAD = ((0, 500, 3000, 5000, 8767, 13000, 16600, 20000, 23120), (0, 0, 4, 4, 7, 8, 10, 8, 8))      # (metres the plain line runs ahead of the app's own, measured against js/routes.js)


def way():
    """The road in metres as the rider counts them: at(m, right) → (lat, lon), near(lat, lon) → (off, along, side, height)."""
    from sea_slope import Way
    w = Way('chalten'); at, ele, head, near = w.at, w.ele, w.head, w.near; to = lambda m: m + float(np.interp(m, *AHEAD))
    w.at = lambda m, right=0.: at(to(m), right); w.ele = lambda m: ele(to(m)); w.head = lambda m: head(to(m))
    def n(la, lo): r, m, s, h = near(la, lo); return r, m - np.interp(m, *AHEAD), s, h
    w.near = n; w.end = 23120.; return w

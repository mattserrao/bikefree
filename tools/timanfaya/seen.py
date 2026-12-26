#!/usr/bin/env python3
"""From where on the road each crater and sight can be seen, worked out from the shaped ground: every 50 m the bearing (degrees right of straight ahead) and how high it stands in the picture.      python3 tools/timanfaya/seen.py"""
import math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from timanfaya import land, plan
from timanfaya.plan import ROOT, ll


def ground():
    G = Grid(os.path.join(ROOT, 'routes/scenes/timanfaya-terrain.grid.bin.gz')); H, c = G.H, G.coarse
    def at(x, y): la, lo = ll(x, y); return ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1)
    return at


def view(R, at, m, x, y, foot, top, eye=2.6, own=60):
    """(degrees right of ahead, how many degrees of it stand free, how far)"""
    i = int(m / 5); px, py, pz = R.P[i]; g = R.g[i]; d = math.hypot(x - px, y - py); t = np.arange(30, d - own, 20.); hs = at(px + (x - px) * t / d, py + (y - py) * t / d) if len(t) else np.array([0.]); block = np.degrees(np.arctan2(hs - pz - eye, t if len(t) else 1)).max() if len(t) else -90
    a, b = math.degrees(math.atan2(top - pz - eye, d)), math.degrees(math.atan2(foot - pz - eye, d)); off = (math.degrees(math.atan2(x - px, y - py)) - math.degrees(math.atan2(*g)) + 180) % 360 - 180; return off, max(0, a - max(b, block)), d


if __name__ == '__main__':
    R = land.road_line(); at = ground(); C = plan.cones()
    for c in C:
        top = float(at(np.array([c[1] + math.sin(t) * c[5] for t in np.arange(0, 6.3, .3)]), np.array([c[2] + math.cos(t) * c[5] for t in np.arange(0, 6.3, .3)])).max()); V = [(m, *view(R, at, m, c[1], c[2], top - c[3], top, own=c[4] * 1.12)) for m in range(0, int(R.d[-1]), 50)]; ok = [v for v in V if abs(v[1]) < 38 and v[2] > 1]; best = max(ok, key=lambda v: v[2]) if ok else None
        print(f'{c[0]:26s} top {top:4.0f}  in front, over 1°: {len(ok) * .05:5.1f} km', '' if not best else f'best km {best[0] / 1000:.2f} {best[2]:.1f}° {best[1]:+.0f}°', ' '.join(f'{v[0] / 1000:.1f}:{v[2]:.0f}°{v[1]:+.0f}' for v in ok[::12]))

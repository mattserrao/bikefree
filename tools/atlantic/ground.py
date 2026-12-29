#!/usr/bin/env python3
"""The Atlantic Road's land (the owner, 23 Dec 2026: "lower the fields and add inlets"; the great bridge higher and seen from the side):
the fields fall to the sea, three invented inlets reach towards the road, and open water lies under the whole of the great bridge, its piers on skerries the swell breaks on.
    python3 tools/atlantic/ground.py      starts from the grid as it was at BASE (git), so it can be run again"""
import math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sea_slope import run, Way, ease, ROOT
from citylib.grid_edit import Grid
BASE, FILE = '7e1da331', 'routes/scenes/atlantic-terrain.grid.bin.gz'

s = lambda a, b, fall, floor=1.3, **o: dict(fromM=a, toM=b, fall=fall, floorM=floor, **{'startM': 11, 'reachM': 1900, **o})
SLOPES = [s(2500, 4750, .10, startM=10), s(4300, 5450, .08), s(5900, 9000, .12, startM=10), s(8800, 11650, .16, startM=9), s(11500, 12700, .05),
          s(3225, 3425, .20, startM=8.5, reachM=220, easeM=50), s(4640, 5040, .27, startM=8.5, reachM=260, easeM=90), s(10440, 10735, .27, startM=8.5, reachM=240, easeM=70), s(7560, 8420, .20, startM=9, reachM=500), s(9120, 10260, .22, startM=8.5, reachM=400, easeM=160),
          s(12650, 14980, .19, startM=8.5, side='right', reachM=560), s(15000, 15700, .16, startM=9, side='right', reachM=420), s(16250, 16800, .16, startM=9, reachM=700),
          *(s(a, b, .26, 2.7, startM=8, reachM=420, easeM=50, side=d) for a, b in ((17930, 18480), (18480, 18930)) for d in ('left', 'right')), *(s(18740, 18960, .30, 1.7, startM=16, reachM=300, easeM=40, side=d) for d in ('left', 'right')),      # (the skerries' knolls that hid the great bridge from km 17.8 on)
          s(20560, 20850, .30, 3.4, startM=8.5, reachM=300, easeM=70), s(19120, 19400, .22, 2.5, startM=7, reachM=260, easeM=40), s(19230, 19400, .2, 2.5, startM=7, reachM=260, easeM=40, side='right')]
# the inlets, as (metres along, metres left of the road) from their heads out to the open sea: → width at the head, width at the mouth, bed
INLETS = [([(3740, 175), (3430, 165), (3310, 160), (3080, 250)], 80, 130, -3), ([(4850, 150), (4870, 420), (4960, 800), (5020, 1250), (5000, 1750)], 95, 420, -4), ([(10655, 135), (10715, 330), (10650, 600), (10500, 950)], 100, 420, -4)]
PIERS = [19430, 19478, 19525, 19650, 19698, 19742]      # (bridge.py stands on the same)
STRAIT = (19403, 19768)      # (the deck runs on over both banks: bridge.py)


def strait(W):
    """Under the great bridge: deep water, whatever the survey says; a skerry at every pier's foot."""
    P = [(W.q[W.i(m)], 11 if m in (19525, 19650) else 8) for m in PIERS]
    def fn(h, la, lo):
        o = np.array(h, float).ravel(); la, lo = np.broadcast_to(la, np.shape(h)).ravel(), np.broadcast_to(lo, np.shape(h)).ravel(); r, m, side, _ = W.near(la, lo)
        k = ease((m - STRAIT[0]) / 22) * ease((STRAIT[1] - m) / 22) * ease((150 - r) / 60); o = np.where(k > 0, np.minimum(o, o * (1 - k) - 9 * k), o)
        q = np.c_[lo * W.kx, la * (6378137 * math.pi / 180)]
        for p, rad in P: d = np.hypot(*(q - p).T); w = d < rad + 40; o[w] = np.maximum(o[w], .9 - np.maximum(d[w] - rad, 0) * .42)
        return o.reshape(np.shape(h))
    return fn


def banks(W):
    """Turf to the water's edge: a strip beside the road out on the skerries, and the sand plain inland of the first beach, lifted clear of what the engine takes for a beach."""
    def fn(h, la, lo):
        o = np.array(h, float).ravel(); la, lo = np.broadcast_to(la, np.shape(h)).ravel(), np.broadcast_to(lo, np.shape(h)).ravel(); r, m, side, road = W.near(la, lo); up = lambda k, t: np.where((k > 0) & (o > .4) & (o < t), o + (t - o) * k, o)
        o = up(ease((m - 16450) / 80) * ease((23250 - m) / 80) * ease((27 - r) / 12), 2.75); o = up(ease((m - 1560) / 90) * ease((2060 - m) / 90) * (side > 0) * ease((230 - r) / 70), 2.9 + .5 * np.sin(m / 23.) * np.sin(r / 17.)); return o.reshape(np.shape(h))
    return fn


def onward(W):
    """The neck past the finish, a little wider and higher: the road has to have somewhere to run on to (roadside/road-on.js finds its way by the ground)."""
    (e, n), (a, b) = W.q[W.i(23432)], W.q[W.i(23404)]; f = math.hypot(e - a, n - b); fx, fy = (e - a) / f, (n - b) / f
    def fn(h, la, lo):
        o = np.array(h, float).ravel(); la, lo = np.broadcast_to(la, np.shape(h)).ravel(), np.broadcast_to(lo, np.shape(h)).ravel(); x, y = lo * W.kx - e, la * (6378137 * math.pi / 180) - n
        u, v = x * fx + y * fy, np.abs(x * fy - y * fx); k = ease((u + 6) / 12) * ease((250 - u) / 60); t = 1.15 + np.clip(u, 0, 110) * .009; c = k * ease((13 - v) / 6); o = np.where((c > 0) & (o > t), o + (t - o) * c, o); t = t - np.maximum(v - 13, 0) * .3; return np.where(k > 0, np.maximum(o, o + (t - o) * k), o).reshape(np.shape(h))
    return fn


if __name__ == '__main__':
    open(os.path.join(ROOT, FILE), 'wb').write(subprocess.run(['git', 'show', f'{BASE}:{FILE}'], cwd=ROOT, capture_output=True, check=True).stdout)
    W = Way('atlantic', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'first.gpx')); run('atlantic', SLOPES, [], [([W.at(m, -q) for m, q in L], a, b, bed) for L, a, b, bed in INLETS]); G = Grid(os.path.join(ROOT, FILE)); G.each(banks(W)); G.each(strait(W)); G.each(onward(W)); G.save('tools/atlantic/ground.py')

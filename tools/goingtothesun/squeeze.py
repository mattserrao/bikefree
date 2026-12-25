"""The shorter Sun Road (owner, 24 Dec 2026: "very long, could be shrunk significantly"): one smooth function draws the whole of Glacier together, the two long lakes and the valley woods most, the climb least.
Road, land, lakes and far mountains all go through it, so everything keeps its place beside everything else.
squeeze(lat, lon) → (lat, lon) on the ride's map; unsqueeze is its way back; height(z) lowers the land so that the grades stay the road's own (6 % on the climb)."""
import math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 48.6965, -113.718                       # Logan Pass stays where it is
KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0))
FOOT, LOWER = 960., .62                              # Lake McDonald's level, and how much of what stands above it is left
# how much of each real metre is left, by metres east and north of the pass
EAST = ([-60000, -26000, -20000, -15000, -7500, -5000, 3000, 6000, 12000, 21000, 27000, 60000], [.55, .55, .28, .28, .35, .58, .58, .35, .25, .25, .55, .55])
NORTH = ([-60000, -26000, -19500, -12000, -4000, 0, 8000, 60000], [.55, .55, .30, .30, .35, .55, .55, .55])


def _table(q):
    v = np.arange(-90000, 90001, 10.); s = np.interp(v, *q); t = np.r_[0, np.cumsum((s[1:] + s[:-1]) * 5)]; return v, t - np.interp(0, v, t)


_X, _Y = _table(EAST), _table(NORTH)
def xy(lat, lon): return np.interp((np.asarray(lon, float) - LON0) * KX, *_X), np.interp((np.asarray(lat, float) - LAT0) * KY, *_Y)
def squeeze(lat, lon): x, y = xy(lat, lon); return LAT0 + y / KY, LON0 + x / KX
def unsqueeze(lat, lon): return LAT0 + np.interp((np.asarray(lat, float) - LAT0) * KY, _Y[1], _Y[0]) / KY, LON0 + np.interp((np.asarray(lon, float) - LON0) * KX, _X[1], _X[0]) / KX
def height(z): return FOOT + (np.asarray(z, float) - FOOT) * LOWER

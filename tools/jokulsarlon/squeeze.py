"""The shorter ride (owner, 25 Dec 2026: "about 19-20 km, everything drawn together"): one smooth function draws the coast of Öræfi together, land and road alike, most in the empty middles and not at all round the lagoon's mouth.
squeeze(lat, lon) → (lat, lon) on the ride's map; unsqueeze is its way back. Heights stay, so the mountains stand steeper and closer. Pattern: tools/goingtothesun/squeeze.py."""
import math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 64.0442, -16.1820                       # the bridge over the Jökulsá stays where it is
KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0))
# how much of each real metre is left, by metres east and north of the bridge
EAST = ([-60000, -26000, -21500, -17500, -13500, -10500, -8200, -5200, -2600, -1400, 3000, 9000, 60000], [.60, .60, .60, .50, .52, .66, .66, .50, .55, 1., 1., .7, .7])
NORTH = ([-60000, -19000, -15500, -12500, -7000, -4500, -1500, -500, 2500, 6000, 60000], [.60, .60, .60, .52, .55, .62, .80, 1., .9, .55, .55])


def _table(q):
    v = np.arange(-90000, 90001, 10.); s = np.interp(v, *q); t = np.r_[0, np.cumsum((s[1:] + s[:-1]) * 5)]; return v, t - np.interp(0, v, t)


_X, _Y = _table(EAST), _table(NORTH)
def xy(lat, lon): return np.interp((np.asarray(lon, float) - LON0) * KX, *_X), np.interp((np.asarray(lat, float) - LAT0) * KY, *_Y)
def ll(x, y): return LAT0 + np.asarray(y, float) / KY, LON0 + np.asarray(x, float) / KX
def squeeze(lat, lon): return ll(*xy(lat, lon))
def unsqueeze(lat, lon): return LAT0 + np.interp((np.asarray(lat, float) - LAT0) * KY, _Y[1], _Y[0]) / KY, LON0 + np.interp((np.asarray(lon, float) - LON0) * KX, _X[1], _X[0]) / KX

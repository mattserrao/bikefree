"""The shorter ride (owner, 25 Dec 2026: "about 20 km"): one smooth function draws the South coast together from Skógafoss to the foot of Reynisfjall, land and road alike; the mountain, its pass and Vík keep their size.
squeeze(lat, lon) → (lat, lon) on the ride's map; unsqueeze is its way back. Heights stay, so the old sea cliffs stand steeper and closer. Pattern: tools/jokulsarlon/squeeze.py."""
import math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 63.4180, -19.0060                       # Vík, by the beach, stays where it is
KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0))
# how much of each real metre is left, by metres east and north of Vík
EAST = ([-70000, -26500, -23500, -21500, -17000, -14500, -11500, -9500, -5200, -3700, 9000, 70000], [.60, .72, .72, .36, .34, .48, .44, .38, .40, 1., 1., .8])
NORTH = ([-60000, -4000, 4600, 5600, 10500, 11900, 13400, 16000, 60000], [1., 1., 1., .44, .44, .85, .85, .55, .55])


def _table(q):
    v = np.arange(-90000, 90001, 10.); s = np.interp(v, *q); t = np.r_[0, np.cumsum((s[1:] + s[:-1]) * 5)]; return v, t - np.interp(0, v, t)


_X, _Y = _table(EAST), _table(NORTH)
def xy(lat, lon): return np.interp((np.asarray(lon, float) - LON0) * KX, *_X), np.interp((np.asarray(lat, float) - LAT0) * KY, *_Y)
def ll(x, y): return LAT0 + np.asarray(y, float) / KY, LON0 + np.asarray(x, float) / KX
def squeeze(lat, lon): return ll(*xy(lat, lon))
def unsqueeze(lat, lon): return LAT0 + np.interp((np.asarray(lat, float) - LAT0) * KY, _Y[1], _Y[0]) / KY, LON0 + np.interp((np.asarray(lon, float) - LON0) * KX, _X[1], _X[0]) / KX

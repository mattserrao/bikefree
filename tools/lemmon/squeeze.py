"""The shorter Catalina Highway (owner, 26 Dec 2026: "about 27 km, same grades"): one smooth function draws the whole mountain together, road, land and far ranges alike; round Windy Point every metre stays, and the last descent to Summerhaven is drawn together most.
squeeze(lat, lon) → (lat, lon) on the ride's map; unsqueeze is its way back; lower(height) → the height on the ride's map, so that the road climbs no steeper than it does in life. Pattern: tools/icefields/squeeze.py."""
import math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 32.3700, -110.7135                      # Windy Point stays where it is
KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0))
# how much of each real metre is left, by metres east and north of Windy Point
EAST = ([-60000, -1400, -600, 700, 1500, 60000], [.5, .5, 1., 1., .5, .5])
NORTH = ([-60000, -1400, -600, 700, 1500, 4500, 5500, 60000], [.5, .5, 1., 1., .5, .5, .36, .36])
# real height, height on the ride's map: the foot of the mountain keeps its own
HIGH = ([-500, 842, 1003, 1112, 1300, 1532, 1662, 1765, 1877, 1945, 2008, 2039, 2148, 2381, 2490, 4000], [250, 842, 924, 1003, 1127, 1273, 1368, 1462, 1541, 1597, 1660, 1689, 1770, 1900, 1992, 2900])


def _table(q):
    v = np.arange(-90000, 90001, 10.); s = np.interp(v, *q); t = np.r_[0, np.cumsum((s[1:] + s[:-1]) * 5)]; return v, t - np.interp(0, v, t)


_X, _Y = _table(EAST), _table(NORTH)
def lower(z): return np.interp(z, *HIGH)
def xy(lat, lon): return np.interp((np.asarray(lon, float) - LON0) * KX, *_X), np.interp((np.asarray(lat, float) - LAT0) * KY, *_Y)
def ll(x, y): return LAT0 + np.asarray(y, float) / KY, LON0 + np.asarray(x, float) / KX
def at(lat, lon): return (np.asarray(lon, float) - LON0) * KX, (np.asarray(lat, float) - LAT0) * KY
def squeeze(lat, lon): return ll(*xy(lat, lon))
def unsqueeze(lat, lon): return LAT0 + np.interp((np.asarray(lat, float) - LAT0) * KY, _Y[1], _Y[0]) / KY, LON0 + np.interp((np.asarray(lon, float) - LON0) * KX, _X[1], _X[0]) / KX

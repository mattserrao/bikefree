"""The shorter ride (owner, 25 Dec 2026: "about 22 km", only the middle drawn together): one smooth function draws the heath between the two summits together, land and road alike, and the long hairpin above the fjord a little. The climb from Flókalundur and the last bends stay as they are.
squeeze(lat, lon) → (lat, lon) on the ride's map; unsqueeze is its way back. x, y: metres east and north of the finish. Pattern: tools/jokulsarlon/squeeze.py."""
import math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 65.73699, -23.20820                     # the finish stays where it is
KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0))
# how much of each real metre is left, by metres east and north of the finish
EAST = ([-60000, 1900, 2250, 3000, 3400, 60000], [1., 1., .55, .55, .8, .8])
NORTH = ([-60000, -9500, -8700, -2500, -1500, 60000], [1., 1., .40, .40, 1., 1.])


def _table(q):
    v = np.arange(-90000, 90001, 10.); s = np.interp(v, *q); t = np.r_[0, np.cumsum((s[1:] + s[:-1]) * 5)]; return v, t - np.interp(0, v, t)


_X, _Y = _table(EAST), _table(NORTH)
def xy(lat, lon): return np.interp((np.asarray(lon, float) - LON0) * KX, *_X), np.interp((np.asarray(lat, float) - LAT0) * KY, *_Y)
def ll(x, y): return LAT0 + np.asarray(y, float) / KY, LON0 + np.asarray(x, float) / KX
def squeeze(lat, lon): return ll(*xy(lat, lon))
def unsqueeze(lat, lon): return LAT0 + np.interp((np.asarray(lat, float) - LAT0) * KY, _Y[1], _Y[0]) / KY, LON0 + np.interp((np.asarray(lon, float) - LON0) * KX, _X[1], _X[0]) / KX

"""The shorter Parkway (owner, 26 Dec 2026: "about 24.5 km, the valley drawn together"): one smooth function draws the Bow valley together south of the Crowfoot Glacier, road, land, lakes and mountains alike; round Bow Lake and Bow Summit every metre stays.
squeeze(lat, lon) → (lat, lon) on the ride's map; unsqueeze is its way back; lift(y): how much the valley's floor is raised to the south, so that the road climbs no steeper than it does today. Pattern: tools/jokulsarlon/squeeze.py."""
import math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 51.6845, -116.4655                      # the lodge on Bow Lake stays where it is
KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0))
# how much of each real metre is left, by metres east and north of the lodge
EAST = ([-60000, -9000, 3600, 5200, 9000, 17000, 24000, 60000], [.8, 1., 1., .62, .42, .42, .6, .6])
NORTH = ([-60000, -30000, -26000, -20000, -9000, -5600, -3600, 6000, 12000, 60000], [.6, .55, .42, .37, .37, .5, 1., 1., .8, .8])


def _table(q):
    v = np.arange(-90000, 90001, 10.); s = np.interp(v, *q); t = np.r_[0, np.cumsum((s[1:] + s[:-1]) * 5)]; return v, t - np.interp(0, v, t)


_X, _Y = _table(EAST), _table(NORTH)
def xy(lat, lon): return np.interp((np.asarray(lon, float) - LON0) * KX, *_X), np.interp((np.asarray(lat, float) - LAT0) * KY, *_Y)
def ll(x, y): return LAT0 + np.asarray(y, float) / KY, LON0 + np.asarray(x, float) / KX
def at(lat, lon): return (np.asarray(lon, float) - LON0) * KX, (np.asarray(lat, float) - LAT0) * KY
def squeeze(lat, lon): return ll(*xy(lat, lon))
def unsqueeze(lat, lon): return LAT0 + np.interp((np.asarray(lat, float) - LAT0) * KY, _Y[1], _Y[0]) / KY, LON0 + np.interp((np.asarray(lon, float) - LON0) * KX, _X[1], _X[0]) / KX

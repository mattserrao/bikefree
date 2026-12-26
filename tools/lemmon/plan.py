"""The ride's own geography, on the squeezed map (squeeze.py): x, y in metres east and north of Windy Point. Everything else in this folder is built from this file.
The owner, 26 Dec 2026: about 27 km with the grades of today; giant hoodoos on both sides of the road; a summer morning after a night of rain; hot-air balloons."""
import gzip, json, os
import numpy as np
from scipy.ndimage import gaussian_filter1d as _soft
from lemmon import squeeze as Q
_REAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'real.json.gz')      # the Catalina Highway itself: lat, lon, height every 10 m (© OpenStreetMap contributors, ODbL)

# Summerhaven: its street runs straight north through the firs to the edge of the mountain (invented; in life the road turns back into the village)
STREET_FROM = 25900
STREET = [(-2336, 3965), (-2372, 4140), (-2392, 4330), (-2384, 4520), (-2352, 4710), (-2322, 4890), (-2316, 4990)]
# the road's height past the top: kilometre, metres
DOWN = [(23.55, 1974), (23.95, 1984), (24.25, 1981), (24.7, 1960), (25.15, 1934), (25.45, 1926), (25.75, 1928), (26.1, 1933), (26.6, 1939), (27.1, 1943)]

# where things are, by the ride's metres
TOWN = (0, 700); MOLINO = (4550, 5700); CREEK = 5120; OAKS = (5700, 9000); BEAR = (9000, 12600); HOODOOS = (12600, 17000); WINDY = 16300; PINES = (17000, 20000); FIRS = (20000, 24500); VILLAGE = (25980, 26960)


def road_xy(step=5.):
    P = np.array(json.loads(gzip.decompress(open(_REAL, 'rb').read()))); x, y = Q.xy(P[:, 0], P[:, 1]); z = Q.lower(P[:, 2]); s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; k = s < STREET_FROM
    x, y, z = np.r_[x[k], [p[0] for p in STREET]], np.r_[y[k], [p[1] for p in STREET]], np.r_[z[k], np.full(len(STREET), 1940.)]
    from scipy.interpolate import PchipInterpolator
    s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; u = np.arange(0, s[-1], step); X, Y = PchipInterpolator(s, x)(u), PchipInterpolator(s, y)(u); Z = np.interp(u, s, z)
    w = np.interp(u, [0, STREET_FROM - 500, STREET_FROM - 100, 1e6], [0, 0, 1, 1]); X = _soft(X, 10 / step, mode='nearest') * (1 - w) + _soft(X, 90 / step, mode='nearest') * w; Y = _soft(Y, 10 / step, mode='nearest') * (1 - w) + _soft(Y, 90 / step, mode='nearest') * w
    s = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]; u = np.arange(0, s[-1], step); return u, np.interp(u, s, X), np.interp(u, s, Y), np.interp(u, s, Z)


def road(step=5.):
    """x, y, z of the road every `step` metres"""
    s, x, y, z = road_xy(step); D = np.array(DOWN); d = np.interp(s, D[:, 0] * 1000, D[:, 1]); k = np.interp(s, [23350, 23750], [0, 1]); z = _soft(z, 330 / step, mode='nearest') * (1 - k) + d * k; return x, y, _soft(z, 50 / step, mode='nearest')

"""Everything on Olympus's map that is drawn by hand, in metres east (x) and north (y) of 40.1 N 22.5 E [olympus treatment, 26 Dec 2026].
The road up to KEEP is the real one (routes/parks/olympus.gpx): all three timed climbs lie on it. After it a new last climb leads up through the valley's head, in two wide bends, and then straight at the palace."""
import math, os, re
import numpy as np
from scipy.interpolate import splev, splprep
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); LAT0, LON0 = 40.1, 22.5; KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0))
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def ll(x, y): return LAT0 + np.asarray(y) / KY, LON0 + np.asarray(x) / KX
def xy(la, lo): return (np.asarray(lo) - LON0) * KX, (np.asarray(la) - LAT0) * KY

NEW = 3200      # metres of the new last climb
PEAK = (-13857., -7458., 3680.)      # the mountain of the gods: x, y, height (really 2,917 m, and hidden by its own foothills)
BENDS = [(-7985, -2060), (-8230, -2230), (-8560, -2190), (-8800, -2290), (-8850, -2530), (-8700, -2740), (-8720, -2960), (-8940, -3110)]      # the new road's way up

# ---- where things stand, in the ride's own metres (way.py)
TOWN = (0, 690); GATE = 1560; VINES = (1720, 2960); WOOD = (3780, 5950); FORGE = 8430; GARDEN = (9560, 10330); TITAN = 11600; FACE = 52; GORGO = 10420; ATLAS = 12660; CLEFT = 13690; TEMPLE = 15790; NEWROAD = 17850
POSEIDON = (2750., -1250.)      # out in the bay: where the road points at km 3.0, 5.2, 6.0 and 6.85
BAY = [(9000, 3600), (4300, 3300), (3000, 2500), (2050, 1500), (1700, 500), (1650, -500), (1900, -1600), (2350, -2700), (3100, -3600), (4600, -4300), (9000, -4700)]      # the sea comes in under the town (really 5 km off)
# the clouds' basin between the gorge and the mountain, and rocks that stand out of it: x, y, top, width at its foot
BASIN = [(-4650, -420), (-4900, -1700), (-5500, -3200), (-6700, -4900), (-8700, -6300), (-10300, -7900), (-12500, -8600), (-14500, -6000), (-14200, -4100), (-12600, -3300), (-11000, -2500), (-9700, -1850), (-8500, -1250), (-7700, -900), (-7000, -450), (-6100, 60)]
ISLES = [(-8150, -3900, 1040, 420), (-9100, -5200, 1090, 520), (-11150, -3650, 1130, 560), (-7050, -2450, 980, 330), (-10350, -5950, 1010, 380)]
# level ground: from, to, metres out on the left, on the right, over the road
LEVELS = [(-60, 700, 34, 34, -.35), (1500, 1625, 34, 34, -.4), (9560, 10330, 34, 30, -.5), (20560, 21060, 52, 52, -.45), (12625, 12700, 22, 10, -.5), (13655, 13725, 38, 38, -1.2), (17815, 20560, 20, 20, -.35)]
# level yards: metre, metres right (− left), radius, over the road
PADS = [(TEMPLE, -58, 44, -.6), (2330, 30, 24, -1.2), (5010, 22, 30, -.5), (18930, 20, 17, -.35), (19560, -21, 18, -.35), (21019, 0, 36, -1.15), (GORGO, 33, 24, -.5), (FORGE + 12, 22, 17, -.6), (TITAN - 6, 34, 16, -.8)]
# nearer ground that hid the mountain comes down to a sill seen from these metres: metre, degrees up, half its width in degrees
SILLS = [(300, 5, 12), (1000, 4.4, 13), (1560, 4.2, 14), (2100, 4.6, 11), (3200, 8, 12), (3550, 8, 11), (4250, 9, 11), (4480, 9.5, 10), (5120, 9.5, 11), (5450, 9.5, 14), (5650, 9.5, 14), (6250, 9.5, 12), (6450, 9.5, 14), (7180, 9.5, 10), (8000, 8.5, 12), (8380, 8, 13), (9550, 3.4, 16), (10200, 3.4, 15), (11300, 3.4, 14), (12650, 3.4, 13)]


def old():
    """the real road, x, y, z every 10 m; its row of points ends at KEEP"""
    P = np.array([tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)">\s*<ele>([-\d.]+)', open(os.path.join(ROOT, 'routes/parks/olympus.gpx')).read())])[:OLD]; x, y = xy(P[:, 0], P[:, 1]); return x, y, P[:, 2]
OLD = 1789      # points of the real road in the file


def road():
    x, y, z = old(); d = np.array([x[-1] - x[-4], y[-1] - y[-4]]); d /= np.hypot(*d); a = math.atan2(PEAK[0] - BENDS[-1][0], PEAK[1] - BENDS[-1][1]); lead = [(x[-1] + d[0] * k, y[-1] + d[1] * k) for k in (0, 45)]; tail = [(BENDS[-1][0] + math.sin(a) * k, BENDS[-1][1] + math.cos(a) * k) for k in (250, 600, 1000, 1500, 2000, 2600)]
    q = np.array(lead + BENDS + tail); t = splprep(q.T, s=0, k=3)[0]; X, Y = splev(np.linspace(0, 1, 9000), t); s = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]; g = np.arange(10, NEW + 1, 10.); X, Y = np.interp(g, s, X), np.interp(g, s, Y)
    # gently in, 9 % through the bends, 7.5 % on the long marble straight, level at the line
    k = np.interp(g, [0, 200, 500, 1700, 2100, 2900, 3100, 3200], [.01, .05, .09, .09, .078, .078, .05, .01]); Z = z[-1] + np.cumsum(k) * 10; return np.r_[x, X], np.r_[y, Y], np.r_[z, Z]
if __name__ == '__main__':
    x, y, z = road(); n = OLD - 1; h = np.unwrap(np.arctan2(np.diff(x), np.diff(y))); c = np.abs(np.diff(h))[n:]; print('end', x[-1], y[-1], z[-1], 'climb of the new part', z[-1] - z[n], 'up in all', np.maximum(np.diff(z), 0).sum(), 'tightest radius', 10 / c.max(), 'km', (len(x) - 1) / 100)
    print('palace from the line: %.0f m off, %.0f degrees up' % (math.hypot(PEAK[0] - x[-1], PEAK[1] - y[-1]), math.degrees(math.atan2(PEAK[2] - z[-1], math.hypot(PEAK[0] - x[-1], PEAK[1] - y[-1])))), 'off the road by', math.degrees(math.atan2(PEAK[0] - x[-1], PEAK[1] - y[-1]) - math.atan2(x[-1] - x[-9], y[-1] - y[-9])))

"""Everything on Aoraki's map that is drawn by hand, in metres east (x) and north (y) of the start line [aoraki treatment, 26 Dec 2026]: the last kilometres of the road, the mountain's new place, the river's bed, the lakes.
The road up to KEEP is the real one (routes/parks/aoraki.gpx); after it the village lies along the road and the last kilometre runs straight at the summit."""
import math, os, re
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); LAT0, LON0 = -43.956390, 170.129532; KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(-43.846))
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def ll(x, y): return LAT0 + np.asarray(y) / KY, LON0 + np.asarray(x) / KX
def xy(la, lo): return (np.asarray(lo) - LON0) * KX, (np.asarray(la) - LAT0) * KY

KEEP, TOTAL = 26300, 28000      # metres of the real road that stay; the whole ride
PEAK = (-1960., 31560., 3724.)      # Aoraki: ten kilometres nearer than in life (really 43.5950 S 170.1418 E), its true height
WAKEFIELD = (-140., 29450.)      # the mountain that stood before it (tools: let down to a shoulder)
LAKE = 524.0      # Pukaki's level
# the Tasman's gravel, upstream first: beside which metre of the road, how far to its right, half its width, how far under the road it lies
BRAIDS = [(21400, 900, 260, 5), (20700, 700, 260, 5), (20000, 560, 240, 13), (19300, 430, 210, 22), (18600, 420, 230, 33), (17900, 440, 250, 28), (17200, 400, 250, 20), (16500, 330, 235, 17.5), (15900, 270, 205, 16.5), (15300, 235, 180, 14), (14700, 235, 180, 20.5), (14150, 270, 205, 20)]
# …and below that by the map: x, y, half its width (the road swings away to the west over the moraine)
BELOW = [(-1090, 11450, 210), (-860, 10850, 230), (-560, 10250, 240), (-230, 9600, 250), (-60, 8900, 260), (0, 8200, 260), (130, 7400, 270), (430, 6600, 280), (820, 5900, 280), (1100, 5300, 260)]
# a tarn left of the road below Birch Hill: metre, metres right (− left)
TARN_LEVEL = 606.5; TARN = [(20130, -30), (20300, -27), (20520, -26), (20760, -30), (20950, -60), (21000, -190), (20960, -360), (20840, -470), (20620, -470), (20420, -400), (20260, -260), (20150, -120)]
# level ground: from, to, metres out on the left, on the right, over the road
LEVELS = [(23330, 24180, 14, 210, -.7), (25560, 26960, 78, 78, -.45), (27700, 28000, 26, 26, -.35), (5760, 5930, 18, 80, -.5)]
# small level yards: metre, metres right (− left), radius, over the road
PADS = [(2080, 46, 13, -6.4), (6742, -38, 26, -.2), (6796, -27, 15, -.3), (6860, -46, 8, -.2), (21860, -21, 9, -.4), (21980, -26, 8, -.4), (24556, -27, 11, -.3), (24610, -30, 8, -.3), (3780, -24, 9, .8)]
# past the finish: the lake under the ice, its level, the glacier's end
ICE = (-2650., 27510.); ICE_LEVEL = 690.0; ICELAKE = [(-2450, 26350), (-1900, 26230), (-1450, 26330), (-1250, 26650), (-1420, 27050), (-1750, 27380), (-2150, 27640), (-2650, 27760), (-3050, 27600), (-3120, 27150), (-2850, 26700)]


def road():
    """x, y, z every 10 m"""
    P = np.array([tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', open(os.path.join(ROOT, 'routes/parks/aoraki.gpx')).read())]); x, y = xy(P[:, 0], P[:, 1]); n = KEEP // 10 + 1; x, y, z = x[:n], y[:n], P[:n, 2]
    d = np.array([x[-1] - x[-9], y[-1] - y[-9]]); d /= np.hypot(*d); a0 = math.atan2(d[0], d[1]); X, Y = [x[-1]], [y[-1]]; a = a0
    for k in range(1, int((TOTAL - KEEP) / 10) + 1):      # it turns, over 700 m, until the summit stands dead ahead, then runs straight
        want = math.atan2(PEAK[0] - X[-1], PEAK[1] - Y[-1]); t = float(S(0, 700, k * 10)); a = a0 + (want - a0) * t if k <= 70 else (a if k > 71 else want); X.append(X[-1] + 10 * math.sin(a)); Y.append(Y[-1] + 10 * math.cos(a))
    s = np.arange(1, len(X)) * 10.; g0 = (z[-1] - z[-21]) / 200; top = 726.; L = s[-1]; t = s / L; h = z[-1] + g0 * s * (1 - t) ** 2 + (top - z[-1]) * (t * t * (3 - 2 * t) * .35 + t * .65)
    return np.r_[x, X[1:]], np.r_[y, Y[1:]], np.r_[z, h]

"""Where things lie: the crater's floor and its cinder cones, the red cone by the road, the young lava flow. Metres east and north of LAT0, LON0. Shared by ground.py, paint.py and the phones' colours."""
import math
import numpy as np
LAT0, LON0 = 20.7175, -156.2265; KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0))
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def xy(la, lo): return (np.asarray(lo) - LON0) * KX, (np.asarray(la) - LAT0) * KY
def latlon(x, y): return LAT0 + y / KY, LON0 + x / KX
# the cones in the crater: name, lat, lon, height above the floor, colour of the flank, colour of the lip
CONES = [('oo', 20.7178, -156.2338, 165, '#4a2f2c', '#8c3b26'), ('kamaolii', 20.7146, -156.2268, 215, '#a2452a', '#d0743c'), ('maui', 20.7188, -156.2176, 270, '#b5653a', '#e0a060'), ('pele', 20.7102, -156.2196, 180, '#2c2527', '#5b3a40'),
         ('naue', 20.7152, -156.2050, 235, '#7d4a5a', '#b06a5a'), ('halalii', 20.7198, -156.1955, 205, '#b98a4a', '#d9b06a'), ('mamane', 20.7125, -156.1825, 210, '#96402a', '#c8683a'), ('nole', 20.7262, -156.2272, 130, '#3a2b2e', '#7a4450'),
         ('kihapa', 20.7286, -156.2160, 160, '#b0522e', '#dc8a4a'), ('oili', 20.7248, -156.2064, 170, '#5a3338', '#96506a'), ('nui', 20.7384, -156.2076, 165, '#a84a2c', '#d88a4c'), ('kumu', 20.7330, -156.1985, 140, '#4a3438', '#8a5a52')]
ROADCONE = ('halemauu', 8720, 262, 142, '#75392b', '#a05c40')      # (beside the road, metres along and to the right)
FLOW = (3480, 5130)      # (the young flow lies across the road here)
# level places for what stands beside the road: metres along, metres right (− left), radius, height over the road
PADS = [(2030, 19, 10, .2), (2392, 26, 12, .4), (3760, -27, 10, 1.0), (4150, -25, 14, .4), (4690, -30, 11, .8), (4960, 26, 10, -1.0), (7062, -14, 9, .2), (13108, -15, 14, .3), (16592, 33, 24, 1.9)]
BENCH = [(1600, 3190, 1, 9.6), (1610, 1800, -1, 9.6), (3410, 3530, -1, 9.6)]      # (a level verge as wide as this, where a wall runs: from, to, side, metres)
def noise(x, y, s, seed=0):
    """Value noise 0–1, the same everywhere for the same place."""
    x, y = np.asarray(x) / s + seed * 17.3, np.asarray(y) / s - seed * 9.1; i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    def H(a, b): q = (a * 374761393 + b * 668265263 + seed * 1442695041) & 0xffffffff; q = ((q ^ (q >> 13)) * 1274126177) & 0xffffffff; return ((q ^ (q >> 16)) & 0xffff) / 65535.
    return (H(i, j) * (1 - u) + H(i + 1, j) * u) * (1 - v) + (H(i, j + 1) * (1 - u) + H(i + 1, j + 1) * u) * v
# the crater's floor and walls: a line round the rim, clockwise
RIM = [(20.7105, -156.2475), (20.7180, -156.2478), (20.7265, -156.2425), (20.7340, -156.2355), (20.7440, -156.2270), (20.7560, -156.2150), (20.7640, -156.2050), (20.7560, -156.1920), (20.7440, -156.1900), (20.7360, -156.1850), (20.7290, -156.1700), (20.7220, -156.1540), (20.7120, -156.1560), (20.7060, -156.1700), (20.7055, -156.1900), (20.7050, -156.2150), (20.7055, -156.2370)]
def inside(x, y):
    """Metres inside the rim's line (negative outside)."""
    P = np.array([xy(*p) for p in RIM]); x, y = np.asarray(x, float), np.asarray(y, float); d = np.full(x.shape, 1e9); c = np.zeros(x.shape, bool)
    for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)):
        ux, uy = bx - ax, by - ay; t = np.clip(((x - ax) * ux + (y - ay) * uy) / (ux * ux + uy * uy), 0, 1); d = np.minimum(d, np.hypot(x - ax - ux * t, y - ay - uy * t)); c ^= ((ay > y) != (by > y)) & (x < ux * (y - ay) / (uy if uy else 1e-9) + ax)
    return np.where(c, d, -d)
def cone(x, y, cx, cy, H, k=.60, seed=0):
    """How high a cinder cone stands at a place: even flanks at the angle loose cinder lies, a soft foot, a bowl in its head open to one side. → (height, r / R)"""
    R = H / k; dx, dy = x - cx, y - cy; a = np.arctan2(dy, dx); r = np.hypot(dx, dy) * (1 + .07 * np.sin(a * 2 + seed) + .04 * np.sin(a * 5 + seed * 2)); q = r / R; h = H * np.where(q < .72, 1 - q, .28 * np.clip((1.18 - q) / .46, 0, 1) ** 1.7)
    lip = .20 + .02 * np.sin(a * 3 + seed); bowl = np.clip(1 - q / lip, 0, 1); gap = .5 + .5 * np.cos(a - seed * 1.9); return h - H * (bowl * (.36 + .14 * gap)) - H * .10 * S(.30, .12, q) * gap ** 3, q
def flow(W, la, lo):
    """The flow's cover 0–1 and the roughness of its top."""
    x, y = xy(la, lo); r, m, side, _ = W.near(la, lo); r, m, side = (np.asarray(q).reshape(np.shape(x)) for q in (r, m, side)); lat = r * side; a, b = FLOW
    w = 70 * (noise(x, y, 120, 3) - .5) + 34 * (noise(x, y, 41, 4) - .5); k = S(a - 40, a + 20, m + w) * S(b + 40, b - 20, m + w) * S(330, 250, -lat + w) * S(215, 150, lat + w)
    ridge = 1 - np.abs(noise(x, y, 47, 5) * 2 - 1); fine = 1 - np.abs(noise(x, y, 19, 6) * 2 - 1); return k, r, .62 * ridge ** 2 + .38 * fine

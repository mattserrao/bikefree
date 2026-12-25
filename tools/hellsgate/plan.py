"""Where the rock stands in Hell's Gate: the one plan that the ground (ground.py) and the drawn rock (rock.py → scene "columnRock") both read. Metres are the ride's own (way.py); places are x east, z south of the route's middle."""
import math
import numpy as np
from . import way

# along the road: name, from, to, side, how far its foot stands from the road's middle [[m, metres], …], how high [[m, metres], …]
ROADSIDE = [
    ('first gate, right', 1130, 2140, 'right', [[1130, 46], [1400, 31], [1900, 29], [2140, 48]], [[1130, 0], [1230, 26], [1420, 46], [1700, 52], [1950, 40], [2140, 0]]),
    ('first gate, left', 1270, 2010, 'left', [[1270, 50], [1450, 33], [1850, 31], [2010, 52]], [[1270, 0], [1360, 20], [1550, 37], [1780, 34], [1920, 22], [2010, 0]]),
    ('the plain’s wall', 3560, 4880, 'left', [[3560, 70], [3850, 44], [4300, 34], [4700, 40], [4880, 62]], [[3560, 0], [3700, 24], [4000, 44], [4350, 52], [4650, 38], [4880, 0]]),
    ('the long wall', 4960, 7270, 'right', [[4960, 66], [5250, 40], [5700, 33], [6400, 30], [6900, 26], [7270, 30]], [[4960, 0], [5120, 26], [5450, 44], [5900, 50], [6350, 56], [6850, 68], [7120, 60], [7220, 40], [7270, 0]]),
    ('the gateway, left', 6420, 7230, 'left', [[6420, 58], [6650, 36], [7000, 28], [7150, 26], [7230, 40]], [[6420, 0], [6540, 22], [6800, 40], [7050, 50], [7160, 40], [7230, 0]]),
    ('buffalo bluff', 10620, 11060, 'left', [[10620, 40], [10750, 27], [10950, 27], [11060, 42]], [[10620, 0], [10700, 13], [10840, 21], [10970, 15], [11060, 0]]),
    ('the rim’s bluff', 16640, 17330, 'left', [[16640, 60], [16850, 38], [17150, 36], [17330, 60]], [[16640, 0], [16760, 16], [16980, 27], [17200, 18], [17330, 0]]),
    ('fever tree wall', 19260, 19960, 'right', [[19260, 56], [19450, 35], [19800, 34], [19960, 58]], [[19260, 0], [19360, 16], [19600, 30], [19820, 20], [19960, 0]]),
    ('homeward wall', 21130, 21860, 'left', [[21130, 60], [21350, 38], [21700, 38], [21860, 60]], [[21130, 0], [21240, 18], [21480, 34], [21720, 26], [21860, 0]]),
    ('zebra bluff', 9480, 9960, 'right', [[9480, 54], [9640, 33], [9820, 32], [9960, 54]], [[9480, 0], [9560, 14], [9720, 26], [9860, 17], [9960, 0]]),
    ('kite bluff', 17820, 18330, 'right', [[17820, 56], [18000, 34], [18200, 33], [18330, 56]], [[17820, 0], [17910, 15], [18080, 30], [18230, 18], [18330, 0]]),
]
# the gorge's mouth, straight ahead where the road turns left at km 8.2: the rock on the right hand of whoever walks the line; x, z, height
GORGE = [('gorge, west', [(-3330, 1880, 0), (-3270, 1920, 22), (-3190, 1955, 40), (-3110, 1982, 50), (-3066, 2000, 57), (-3028, 2018, 60), (-3014, 2050, 60), (-3012, 2110, 58), (-3019, 2180, 54), (-3030, 2270, 46), (-3040, 2340, 30)]),
         ('gorge, east', [(-3008, 2340, 30), (-3004, 2270, 46), (-2988, 2180, 54), (-2974, 2110, 58), (-2962, 2070, 61), (-2940, 2064, 60), (-2912, 2084, 60), (-2858, 2108, 57), (-2770, 2130, 54), (-2690, 2148, 50), (-2610, 2168, 38), (-2560, 2180, 18), (-2525, 2190, 0)])]
AXIS = [(-2992, 1990), (-2989, 2050), (-2995, 2110), (-3005, 2180), (-3018, 2260), (-3024, 2350)]      # its floor
FISCHER = {'m': 688, 'right': 50, 'high': 48, 'wide': 44, 'deep': 34}
CENTRAL = {'m': 7700, 'right': -78, 'high': 80, 'wide': 50, 'deep': 40}


def curve(table, m): return np.interp(m, [a for a, _ in table], [b for _, b in table])


def roadside(a, b, side, foot, high, step=12.):
    """the wall's foot beside the road as a line with the rock on its right hand: [(x, z, height)]: evened, so that it does not fold on the inside of a bend, and never nearer to any part of the road than its foot asks"""
    m = np.arange(a, b + 1, 4.); sd = 1 if side == 'right' else -1; f = curve(foot, m); k = 14; i = np.clip(np.round(m).astype(int), 0, len(way.M) - 1)
    sm = lambda v: np.convolve(np.pad(v, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid')
    fx, fz = sm(way.FX[i]), sm(way.FZ[i]); n = np.hypot(fx, fz); x, z = way.X[i] - fz / n * sd * f, way.Z[i] + fx / n * sd * f
    for _ in range(3):
        r, mm, s, _y = way.near(x, z); j = np.clip(np.round(mm).astype(int), 0, len(way.M) - 1); short = np.maximum(0, f - r); x, z = x + (x - way.X[j]) / np.maximum(r, 1) * short, z + (z - way.Z[j]) / np.maximum(r, 1) * short; x, z = [np.convolve(np.pad(v, 6, mode='reflect', reflect_type='odd'), np.ones(13) / 13, 'valid') for v in (x, z)]
    h = curve(high, m); keep = [0]
    for q in range(1, len(m)):
        if math.hypot(x[q] - x[keep[-1]], z[q] - z[keep[-1]]) >= step or q == len(m) - 1: keep.append(q)
    L = [(round(float(x[q]), 1), round(float(z[q]), 1), round(float(h[q]), 1)) for q in keep]
    return L if sd > 0 else L[::-1]


def walls(): return [(n, roadside(a, b, s, f, h)) for n, a, b, s, f, h in ROADSIDE] + [(n, list(l)) for n, l in GORGE]


# lone stacks and heaps of the same rock out on the grass (kopjes): metre, + right / − left, how high, how wide, how deep: something of size beside the road wherever there is no wall
KOPJES = [(905, -46, 11, 26, 18), (2440, 42, 17, 34, 22), (2620, -38, 12, 26, 20), (3300, 36, 21, 30, 24), (4730, 44, 13, 28, 20), (7420, 40, 14, 30, 20), (8780, 34, 15, 26, 20), (9380, -36, 19, 32, 24), (10330, 32, 15, 28, 22), (11210, -40, 16, 28, 22), (11480, 38, 11, 24, 18), (12450, 38, 14, 26, 20), (13180, -34, 17, 28, 22), (13560, 36, 13, 26, 18), (14960, 40, 18, 30, 24), (15560, -38, 12, 26, 18), (16240, 40, 14, 28, 20), (17560, 34, 16, 30, 22), (18560, -32, 21, 32, 26), (20330, -42, 17, 32, 22), (20820, 38, 13, 26, 20)]

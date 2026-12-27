"""Where everything lies on the way up Jebel Jais, in metres of the ride (way.py): one list for the ground (ground.py), the rock (rock_kit.py) and the scene."""
import functools
import numpy as np
from scipy import ndimage
from . import way as W
S = W.S

# ---- the stream after winter rain: (metre of the ride, metres right of the road (− left), half its width, how far its water lies under the road)
LOWER = [(20, 40, 3.6, 3.6), (300, 30, 3.8, 3.1), (560, 24, 4.2, 2.9), (800, 21, 4.0, 2.8), (1050, 25, 4.4, 3.0), (1300, 22, 4.2, 3.6), (1500, 26, 4.6, 3.6), (1760, 21, 4.0, 3.8), (1900, 27, 4.0, 4.0), (2080, 22, 3.4, 4.2), (2250, 32, 3.0, 4.6)]
UPPER = [(4080, 60, 3.6, 5.6), (4160, 30, 3.8, 4.0), (4330, 21, 4.0, 3.4), (4560, 22, 3.8, 3.4), (4760, 25, 3.6, 4.6), (4950, 23, 3.2, 5.2), (5120, 26, 2.6, 6.2), (5230, 34, 2.4, 7.4)]
RUNS = (LOWER, UPPER)

# ---- the legs that stand on walls, so that from below and above the whole road reads as one sight: from, to, how deep the land drops behind the wall
STACK = [(5410, 9.0, 19270), (19690, 8.5, 20880), (21540, 8.5, 25230)]
def deep(m):
    m = np.asarray(m, float); out = np.zeros(m.shape)
    for a, d, b in STACK: out = np.maximum(out, (d + 1.6 * np.sin(m / 190.)) * S(a - 10, a + 60, m) * (1 - S(b - 70, b, m)))
    near = np.min([np.abs(m - t) for t in W.TIPS if t != 6900], 0); return out * (.34 + .66 * S(14, 85, near))      # (low at the tips of the bends, where two legs meet)

# ---- great rock beside the road, sculpted (rock_kit.py): name, side, kind, [(metre, how far its foot stands from the road's middle, how high)]
GREY, OCHRE, DARK, PALE = 'grey', 'ochre', 'dark', 'pale'
WALLS = [('gatel', 'left', GREY, [(2480, 40, -6), (2560, 17, 16), (2680, 10, 30), (2820, 11, 38), (2960, 8.4, 44), (3080, 9.4, 46), (3180, 13, 36), (3270, 26, 20), (3360, 46, -6)]),
         ('gater', 'right', GREY, [(2770, 40, -9), (2830, 15, 22), (2900, 11, 34), (3020, 9.4, 42), (3130, 8.6, 46), (3250, 10, 38), (3400, 9.6, 30), (3560, 12, 34), (3700, 18, 24), (3800, 40, -6)]),
         ('gatem', 'left', GREY, [(3440, 40, -6), (3520, 14, 14), (3640, 9.6, 22), (3780, 10.5, 26), (3880, 17, 16), (3950, 38, -6)]),
         ('step', 'left', GREY, [(7300, 34, -4), (7380, 14, 9), (7520, 9.6, 15), (7700, 10.2, 18), (7880, 9.4, 14), (8000, 14, 9), (8080, 32, -4)]),
         ('fold', 'right', OCHRE, [(9180, 38, -5), (9270, 14, 14), (9420, 9.6, 22), (9640, 10.4, 26), (9860, 9.4, 21), (10040, 11, 24), (10200, 15, 15), (10290, 36, -5)]),
         ('band', 'left', OCHRE, [(11985, 25, -5), (12060, 13, 7), (12140, 10.4, 14), (12220, 9.6, 20), (12420, 10.4, 24), (12640, 9.4, 18), (12760, 15, 11), (12840, 36, -5)]),
         ('brow', 'left', PALE, [(16000, 36, -5), (16080, 13, 10), (16240, 9.4, 17), (16420, 10.4, 20), (16560, 14, 12), (16640, 34, -5)]),
         ('dark', 'left', DARK, [(20880, 46, -8), (20980, 18, 24), (21100, 10.4, 42), (21240, 8.8, 54), (21380, 9.0, 60), (21520, 9.6, 48), (21620, 14, 32), (21700, 34, -8)]),
         ('darkb', 'right', DARK, [(22060, 44, -8), (22160, 16, 22), (22300, 9.8, 38), (22480, 9.0, 48), (22680, 9.8, 44), (22880, 9.0, 36), (23020, 12, 24), (23110, 36, -8)]),
         ('worn', 'left', PALE, [(24540, 38, -5), (24630, 15, 10), (24760, 10.4, 18), (24900, 9.6, 21), (25040, 10.4, 16), (25130, 16, 10), (25200, 34, -5)]),
         ('ledge', 'right', GREY, [(5560, 36, -5), (5615, 13, 9), (5690, 9.6, 13), (5770, 10.4, 14), (5830, 13, 9), (5880, 34, -5)]),
         ('shelf', 'right', OCHRE, [(10370, 36, -5), (10420, 13, 10), (10480, 9.8, 14), (10530, 11, 11), (10575, 15, 6), (10620, 34, -5)])]
def side(m, table, k): q = np.array(table, float); return np.interp(m, q[:, 0], q[:, k])
# rock cut beside the road on the hill's side where no great wall stands: from, to
CUTS = [(6020, 6250), (6420, 6640), (7050, 7230), (8160, 8420), (8520, 8760), (10920, 11140), (11330, 11620), (13000, 13260), (13400, 13520), (13760, 13980), (14060, 14260), (15160, 15420), (15540, 15860), (16760, 16980), (17120, 17380), (17620, 17850), (18060, 18300), (18560, 18820), (19780, 19960), (20160, 20420), (20600, 20800), (23560, 23780), (23900, 24140), (25260, 25420), (25520, 25700)]
CUTS = [(a, b, W.uphill((a + b) / 2)) for a, b in CUTS]

# ---- the viewing decks over the bends, the zip line, the hamlet, the top
DECK = (19440, 19580, 'right')
STOP = 25330
TOWER = (25098, 17)      # the zip line's launch: metre, metres right of the road
LAND = (16745, 26); OVER = (21690, 24)      # (the bend it passes over, and how high)
VIEW = 195      # (the bearing the ride's end looks along)
HAMLET = (11180, 11300, 'left')
# level places: from, to, side, out to how many metres, over the road
BENCHES = [(170, 330, 'left', 40, .2), (430, 540, 'left', 34, .3), (620, 760, 'left', 38, .3), (930, 1040, 'left', 32, .3), (1180, 1290, 'left', 30, .3), (1420, 1560, 'left', 34, .3), (1680, 1760, 'left', 28, .3), (1960, 2050, 'left', 26, .3), (2130, 2210, 'left', 24, .3),
           (4120, 4230, 'left', 34, .3), (4400, 4500, 'left', 28, .2), (4640, 4730, 'left', 26, .3), (4860, 4930, 'left', 24, .3), (6122, 6198, 'left', 21, 0), (9100, 9176, 'left', 21, 0), (10656, 10734, 'left', 22, 0), (11160, 11320, 'left', 40, .4), (14566, 14644, 'left', 22, 0), (16715, 16790, 'right', 40, 0),
           (2236, 2306, 'left', 22, .2), (6776, 6856, 'right', 25, .3), (10292, 10350, 'right', 20, .2), (13290, 13326, 'left', 14, .1), (15088, 15136, 'left', 20, .2), (18320, 18356, 'right', 14, .1), (20044, 20088, 'left', 25, .3), (23236, 23284, 'right', 20, .2), (25530, 25576, 'left', 18, .1), (26166, 26196, 'left', 15, .1), (17878, 17962, 'right', 22, .2), (26410, 26436, 'left', 16, .1), (26600, 26640, 'right', 23, .4),
           (19310, 19690, 'right', 27, 0), (19486, 19534, 'right', 31, -2.4), (25044, 25134, 'right', 24, 0), (25306, 25384, 'right', 24, 0)]
# from where the bends are to be seen: metre, how high over the road, which part of the road
EYES = [(4030, 3.2, (5600, 12600)), (4500, 6.5, (5700, 15700)), (5190, 5.0, (8200, 15700)), (14800, 7.0, (5250, 12700))]


@functools.lru_cache(None)
def rivers():
    """each run as points every few metres going up: x, y, half width, the water's height        pure"""
    out = []
    for P in RUNS:
        q = np.array(P, float); m = np.arange(q[0, 0], q[-1, 0] + 1, 6.); g = lambda a, s: ndimage.gaussian_filter1d(a, s, mode='nearest'); lat, half, low = (g(np.interp(m, q[:, 0], q[:, k]), 5) for k in (1, 2, 3)); lat = lat + 2.6 * np.sin(m / 41.) + 1.4 * np.sin(m / 17.); half = half * (1 + .22 * np.sin(m / 29.))
        i = np.clip(m / W.STEP, 0, len(W.M) - 1); f = lambda a: np.interp(i, np.arange(len(a)), a); rx, ry = g(f(W.RX), 6), g(f(W.RY), 6); n = np.hypot(rx, ry); x, y = f(W.X) + rx / n * lat, f(W.Y) + ry / n * lat
        for _ in range(12):
            r, mm, sd, _h = W.near(x, y); short = np.clip(17 - r, 0, None); j = np.clip(np.round(mm / W.STEP).astype(int), 0, len(W.M) - 1); x, y = x + (x - W.X[j]) / np.maximum(r, 1) * short, y + (y - W.Y[j]) / np.maximum(r, 1) * short; x, y = g(x, 2.2), g(y, 2.2)
        h = g(f(W.H), 14) - low; out.append(np.c_[x, y, half, g(np.maximum.accumulate(h), 2)])
    return out


@functools.lru_cache(None)
def _tree():
    from scipy.spatial import cKDTree
    P = np.concatenate([np.stack([np.interp(np.arange(0, len(r) - 1, .4), np.arange(len(r)), r[:, k]) for k in range(4)], 1) for r in rivers()]); return cKDTree(P[:, :2]), P
def river(x, y):
    """(metres from the water's middle, half its width there, the water's height)"""
    t, P = _tree(); d, i = t.query(np.c_[np.ravel(x), np.ravel(y)]); n = np.shape(x); return d.reshape(n), P[i, 2].reshape(n), P[i, 3].reshape(n)


def zipline(n=121):
    """the two ropes' middle line: [(x, y, height over the sea), …] from the launch down over the bend at km 21.7 to the landing: straight in plan, a hanging curve in height        pure"""
    a, b, v = np.array(W.pos(*TOWER)), np.array(W.pos(*LAND)), np.array(W.pos(*OVER[:1])); top, low, mid = W.ele(TOWER[0]) + 10.5, W.ele(LAND[0]) + 5.5, W.ele(OVER[0]) + OVER[1]; tv = float(np.dot(v - a, b - a) / np.dot(b - a, b - a)); k = np.log((mid - low) / (top - low)) / np.log(1 - tv)
    return [(*(a + (b - a) * t), low + (top - low) * (1 - t) ** k) for t in np.linspace(0, 1, n)]

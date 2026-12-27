"""Where everything lies, in metres of the ride: + right of the road, − left."""
import functools
import numpy as np
from . import way as W
TOWN = (0, 1230)              # Lauro Müller, both sides level for a street of houses
GUATA = (4960, 5760)
RIVER = [(11235, 74), (11330, 46), (11430, 29), (11700, 26), (12080, 27), (12230, 25), (12420, 30), (12560, 26), (12760, 27), (12860, 40), (12930, 70), (12985, 120)]      # the river beside the road: metre, how far right its middle lies (it flows towards the start)
RIVER_HALF, RIVER_LOW = 5.2, 6.2      # half its width, how far below the road
GATE = 13560                  # the gate of wet rock
FALL = 14952                  # the waterfall in its bowl on the left
FALL_R, FALL_H = 35, 40       # its foot so far from the road, so high
ROCK = [[13630, 13970], [14150, 14340], [14470, 14880], [15030, 15290], [15400, 15570], [16040, 16240]]      # living rock on the hill's side of the closing valley
ROCK_RIGHT = ()      # (all of it on the left)
INN = 15930                   # the last inn, on the right
LOOK1, LOOK2 = 17255, 17805   # the two places from which the whole wall shows
STACK = (18360, 22230)        # the folded road
TIPS = W.tips(18300, 22100)
BENCHES = [(580, 1230, 'left', 46, 0), (590, 2330, 'right', 26, -.35), (2560, 2760, 'right', 48, 0), (3120, 3330, 'left', 46, -.4), (4120, 4330, 'right', 46, .3), (6020, 6240, 'left', 48, .2), (6480, 6640, 'right', 40, -.3), (7020, 7180, 'right', 40, -.2),
           (7820, 8010, 'left', 46, -.2), (8560, 8760, 'left', 46, -.2), (9180, 9340, 'left', 60, .2), (9900, 10050, 'right', 44, -.4), (10480, 10640, 'left', 40, .2), (10850, 10990, 'right', 52, -.3), (13020, 13110, 'left', 34, .2), (15850, 16010, 'right', 48, -.3), (22440, 22560, 'left', 44, .2), (22880, 22990, 'left', 46, .2)]      # level places: from, to, side, how far out, how high over the road


@functools.lru_cache(None)
def river():
    """its middle line as (x, y, level), from upstream down"""
    m = np.arange(RIVER[-1][0], RIVER[0][0] - 1, -8.); lat = np.interp(m, *zip(*RIVER)); lat = np.convolve(np.pad(lat, 4, 'edge'), np.ones(9) / 9, 'valid'); q = np.array([W.pos(a, b) for a, b in zip(m, lat)])
    for _ in range(3): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    lev = np.array([W.ele(a) for a in m]) - RIVER_LOW; lev = np.minimum.accumulate(lev); lev = np.convolve(np.pad(lev, 8, 'edge'), np.ones(17) / 17, 'valid'); return np.c_[q, lev]


def from_river(x, y):
    from scipy.spatial import cKDTree
    q = river(); s = np.linspace(0, len(q) - 1, len(q) * 4); f = np.stack([np.interp(s, np.arange(len(q)), q[:, k]) for k in range(3)], 1); d, i = cKDTree(f[:, :2]).query(np.c_[np.ravel(x), np.ravel(y)]); n = np.shape(x); return d.reshape(n), f[i, 2].reshape(n), (i / (len(f) - 1)).reshape(n)

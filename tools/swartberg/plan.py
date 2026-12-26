"""Where everything lies on the Swartberg Pass, in metres of the ride (way.py): one list for the ground (ground.py), the rock (rock_kit.py) and the scene."""
import functools, math
import numpy as np
from scipy import ndimage
from . import way as W
S = W.S
STREET, TAR, GRAVEL, TEE, TOL = 800, 1400, 7210, 15890, 18760

# ---- the gorge, two narrows and a pocket between them: (metre, how far the wall's foot stands from the road's middle, how high its rim)
NARROWS = [
    {'name': 'eerste', 'left': [(7800, 46, -12), (7890, 26, 20), (7970, 11, 44), (8060, 8.0, 58), (8180, 7.2, 66), (8320, 8.4, 62), (8420, 7.4, 70), (8540, 8.8, 64), (8660, 7.4, 60), (8780, 8.6, 56), (8880, 9.0, 48), (8950, 15, 36), (9010, 30, 22), (9070, 54, -10)],
     'right': [(7850, 48, -10), (7940, 24, 24), (8020, 9.5, 50), (8130, 7.4, 64), (8260, 8.2, 60), (8380, 7.2, 68), (8500, 8.0, 74), (8600, 9.0, 66), (8655, 13, 60), (8700, 21, 54), (8800, 23, 52), (8890, 22, 44), (8960, 28, 32), (9030, 44, 18), (9090, 66, -10)]},
    {'name': 'tweede', 'left': [(9380, 58, -12), (9450, 34, 20), (9530, 13, 44), (9620, 7.6, 58), (9740, 8.4, 66), (9860, 7.2, 72), (9980, 8.2, 76), (10080, 7.4, 78), (10190, 8.6, 74), (10300, 7.6, 62), (10390, 9.5, 46), (10450, 17, 30), (10500, 32, 14), (10540, 50, -12)],
     'right': [(9410, 62, -10), (9480, 36, 24), (9560, 14, 48), (9660, 8.2, 62), (9780, 7.4, 70), (9900, 8.6, 78), (10010, 7.4, 82), (10120, 7.8, 88), (10230, 7.2, 84), (10340, 8.8, 70), (10430, 10, 54), (10500, 15, 36), (10550, 26, 20), (10600, 44, -10)]}]

# ---- the stream of the pocket: (metre, metres right of the road (− left), half its width, its water's height)
STREAM = [(8640, 44, 2.4, 789.6), (8672, 27, 2.6, 790.4), (8710, 15.5, 2.8, 791.2), (8800, 15, 3.0, 792.4), (8890, 14.5, 3.0, 794.8), (8960, 17, 3.2, 797.4), (9030, 24, 4.4, 799.6), (9100, 27, 5.0, 803.2), (9180, 24, 3.6, 809.4), (9270, 20, 3.2, 816.6), (9350, 22, 3.2, 820.6), (9410, 34, 3.0, 823.0), (9450, 52, 2.6, 825.0)]

# ---- level places beside the road: from, to, side, out to how many metres, how far over the road
BENCHES = [(8, 1360, 'left', 24, .05), (8, 1360, 'right', 24, .05), (1660, 1740, 'right', 26, .1), (2250, 2400, 'left', 34, 0), (2860, 2960, 'left', 30, 0), (3420, 3580, 'right', 34, 0), (4180, 4260, 'left', 24, .1), (4640, 4860, 'left', 42, .1), (5060, 5560, 'right', 34, -.1), (5820, 5900, 'left', 26, 0), (6260, 6400, 'left', 32, 0), (6720, 6800, 'right', 24, -.1), (7100, 7230, 'left', 26, .1),
           (9100, 9230, 'left', 24, 0), (11030, 11080, 'right', 17, .1), (12080, 12130, 'left', 15, 0), (13010, 13060, 'right', 14, 0), (13740, 13800, 'right', 18, .1), (14480, 14530, 'right', 16, .1), (15850, 15960, 'left', 24, 0), (15850, 15930, 'right', 15, 0), (16480, 16540, 'right', 18, .1), (17000, 17070, 'left', 22, 0), (17560, 17660, 'right', 26, .1), (18120, 18190, 'left', 20, 0), (18740, 18880, 'right', 28, .1), (19420, 19480, 'left', 16, 0), (20470, 20580, 'right', 22, 0), (20470, 20580, 'left', 15, 0)]

# ---- where the road stands on its walls
WALLS = (10560, 20470)
STACKS = [(11680, 13420), (14160, 14720), (15080, 15980), (18300, 18620), (19140, 20470)]

# ---- what each eye is to see: nothing of the land stands in between (the metre, metres right, metres over the road; the road's metres it looks at)
EYES = [(10960, 0, 3.2, (11900, 13300)), (11150, 0, 3.2, (12000, 13300)), (15930, 0, 3.0, (16250, 17350)), (20560, 4, 9., (18620, 20380))]


def side(m, table, k): q = np.array(table, float); return np.interp(m, q[:, 0], q[:, k])


# ---- beds folded like cloth: how far a bed lies over or under where it would lie level, by the distance south and the height (js/engine/weathered-rock.js foldAt says the same)
SOUTH0 = (W.LA0 + 33.28800403015343) * W.K      # (the engine's zero is the middle of the route)
def south(y): return -(np.asarray(y) + SOUTH0)
def fold(z, h):
    u = z + .42 * h; tri = lambda q: np.arcsin(.95 * np.sin(q)) * .6366; a = 10 + 6 * np.sin(u / 143. + 1.); return a * tri(u / 7.6) + 3.4 * tri(u / 2.9 + 1.7 * np.sin(u / 61.)) + .5 * np.sin(u / 1.3 + 2 * np.sin(u / 23.))


@functools.lru_cache(None)
def floors():
    """the ground between the walls of each narrows, as one outline: what lies within the feet's distance of the road (so a bend's inside is a clean spur of rock, whatever the bend)"""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    out = []
    for N in NARROWS:
        a, z = min(N['left'][0][0], N['right'][0][0]), max(N['left'][-1][0], N['right'][-1][0]); Q = []
        for sd, t in ((-1, N['left']), (1, N['right'])):
            m = np.arange(a, z + 1, 3.); f = ndimage.gaussian_filter1d(side(m, t, 1), 4, mode='nearest'); p = [(W.pos(q), W.pos(q, sd * w)) for q, w in zip(m, f)]
            for (i0, o0), (i1, o1) in zip(p, p[1:]):
                q = Polygon([i0, i1, o1, o0])
                if not q.is_valid: q = q.buffer(0)
                Q.append(q.buffer(.05))
        out.append(unary_union(Q).buffer(5).buffer(-8.5).buffer(3.5).simplify(.05))
    return out


@functools.lru_cache(None)
def _off():
    """signed distance to the floors on a grid of 1.5 m: under 0 between the walls"""
    out = []
    for g in floors():
        x0, y0, x1, y1 = g.bounds; x0, y0, x1, y1 = x0 - 330, y0 - 330, x1 + 330, y1 + 330; c = 1.5; nx, ny = int((x1 - x0) / c), int((y1 - y0) / c); X, Y = np.meshgrid(x0 + (np.arange(nx) + .5) * c, y0 + (np.arange(ny) + .5) * c)
        import shapely; ins = shapely.contains_xy(g, X, Y); d = ndimage.distance_transform_edt(~ins) * c - ndimage.distance_transform_edt(ins) * c; out.append((x0, y0, c, d))
    return out


def outside(x, y, i):
    """metres outside the floor of narrows i (− between its walls)"""
    x0, y0, c, d = _off()[i]; return ndimage.map_coordinates(d, [(np.asarray(y) - y0) / c - .5, (np.asarray(x) - x0) / c - .5], order=1, mode='constant', cval=999.)


@functools.lru_cache(None)
def stream():
    """points every few metres going up: x, y, half width, the water's height"""
    q = np.array(STREAM, float); m = np.arange(q[0, 0], q[-1, 0] + 1, 5.); lat, half, lev = (np.interp(m, q[:, 0], q[:, k]) for k in (1, 2, 3)); g = lambda a, s: ndimage.gaussian_filter1d(a, s, mode='nearest'); lat = g(lat + 1.3 * np.sin(m / 23.) + .8 * np.sin(m / 9.), 2)
    x, y = np.array([W.pos(a, b) for a, b in zip(m, lat)]).T; return np.c_[g(x, 2), g(y, 2), g(half, 2), np.maximum.accumulate(g(lev, 2))]


@functools.lru_cache(None)
def _tree():
    from scipy.spatial import cKDTree
    r = stream(); t = np.arange(0, len(r) - 1, .25); P = np.stack([np.interp(t, np.arange(len(r)), r[:, k]) for k in range(4)], 1); return cKDTree(P[:, :2]), P


def river(x, y):
    """(metres from the water's middle, half its width there, the water's height)"""
    t, P = _tree(); d, i = t.query(np.c_[np.ravel(x), np.ravel(y)]); n = np.shape(x); return d.reshape(n), P[i, 2].reshape(n), P[i, 3].reshape(n)

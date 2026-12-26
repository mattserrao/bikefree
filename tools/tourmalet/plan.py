"""Every place and measure of the ride, in metres ridden and metres right of the road (minus: left); ground.py shapes the land to it, the other files dress it."""
import functools, json, math, os
import numpy as np
from . import way
K, KX, LA0, LO0 = way.K, way.KX, way.LA0, way.LO0
xy = lambda la, lo: ((lo - LO0) * KX, (la - LA0) * K)
ll = lambda x, y: (round(LA0 + y / K, 8), round(LO0 + x / KX, 8))

LUZ, BAREGES = (4, 470), (6905, 7480)      # the two streets
# ---- the Bastan (metre, metres right of the road, half the bed's width, how far the water lies under the road), each run in the ride's own direction
RUNS = {'Le Bastan, Esterre': [(1560, -96, 4.5, 6), (1640, -52, 5, 5), (1740, -27, 5.5, 4.4), (2000, -23, 5.5, 4.2), (2300, -24, 5.5, 4.2), (2620, -22, 5.5, 4.2), (2780, -30, 5.5, 4.6), (2880, -64, 5, 5), (2940, -104, 4.5, 6)],
        'Le Bastan, Betpouey': [(3330, -104, 4.5, 8), (3400, -52, 5, 6), (3500, -27, 5.5, 5), (3700, -23, 5.5, 4.6), (3880, -28, 5.5, 5), (3960, -70, 5, 6), (4000, -110, 4.5, 8)],
        'Le Bastan, Barèges': [(7560, -104, 4.5, 8), (7680, -48, 5, 6), (7800, -26, 5.5, 5), (8200, -22, 5.5, 4.4), (8700, -24, 5.5, 4.6), (9250, -22, 5.5, 4.4), (9800, -25, 5.5, 4.8), (10200, -26, 5, 5), (10330, -50, 5, 6), (10420, -100, 4.5, 8)],
        'Le Bastan, en haut': [(12180, 70, 3, 9), (12300, 38, 3.2, 6), (12400, 27, 3.4, 5), (12530, 30, 3.4, 5.4), (12600, 74, 3, 8)], 'Le Bastan, la source': [(12880, 78, 3, 9), (12980, 40, 3.2, 6.4), (13100, 26, 3.4, 5), (13500, 23, 3.4, 4.2), (13800, 25, 3.2, 4.4), (13950, 46, 3, 5), (14020, 84, 2.6, 6)]}
MILL, FOOTBRIDGES, BRIDGE, CHAPEL, SAWMILL = 2210, (2010, 2560, 8230, 9260), 3650, 4207, 5985      # (the chapel: past a bend, in the line of the road before it)
# ---- the pass, the Pic
from .peak import PEAK
PIC = xy(*PEAK[:2])
FLOCK, FORGE = 15850, 5190
HUTS = [(11700, 13), (12080, 13), (12950, 13), (13165, -10), (13700, 13), (14060, 13), (14470, 13), (15410, 13), (16230, 13), (16500, 13), (17560, 13), (18150, 13)]      # metre, metres out on the hill's side (−: the falling side)
def hut(m, l): up = way.uphill(m); return ('left' if (up == 'left') == (l > 0) else 'right'), abs(l)
TERRACES = [(14290, 15560), (16640, 18560)]      # legs held up by a coped wall
COWS, DOG = ['charolais', 'charolais', 'brownSwiss'], 'mountainDog'
CASTLE = (*xy(*way.at(1130, -122)), round(way.h(1130) + 41, 1)); CASTLE_YAW = 205      # (its hill: ground.py)
SKI = (11190, 11330)      # the lift's house at Super-Barèges, on the falling side


@functools.lru_cache(None)
def waters():
    """name → [x, y, half width, height] downstream (water.json: measured on the raw land by ground.py)"""
    return {k: np.array(v) for k, v in json.load(open(os.path.join(way.HERE, 'water.json'))).items()}


def river_lat(m):
    for q in RUNS.values():
        r = np.array(q, float)
        if r[0, 0] <= m <= r[-1, 0]: return float(np.interp(m, r[:, 0], r[:, 1]))


def measure():
    out = {}
    for n, q in RUNS.items():
        r = np.array(q, float); m = np.arange(r[0, 0], r[-1, 0] + 1, 8.); lat, half, deep = (np.interp(m, r[:, 0], r[:, k]) for k in (1, 2, 3)); k = np.hanning(11)[1:-1]; k /= k.sum(); soft = lambda a, c: a if not c else soft(np.convolve(np.pad(a, 4, mode='reflect', reflect_type='odd'), k, 'valid'), c - 1)
        lat = soft(lat + 1.6 * np.sin(m / 53.) + 1.0 * np.sin(m / 19.), 1); R = np.array([way.row(a) for a in m]); fx, fy = soft(R[:, 3], 2), soft(R[:, 4], 2); x, y = (R[:, 1] - LO0) * KX + fx * lat, (R[:, 0] - LA0) * K - fy * lat
        z = np.minimum.accumulate(soft(R[:, 2] - deep, 2)[::-1])[::-1]; out[n] = np.c_[soft(x, 1), soft(y, 1), half, z][::-1]
    return out

"""Every place and measure of the ride to Song-Kul that more than one part needs. Metres are the ride's own (way.py)."""
import math
import numpy as np
from . import way

LEVEL = 3011.0                       # the lake
WALLS = (7330, 17150)                # the climb whose legs stand on coped walls
VIEW = 14540                         # the balcony over the bends
FLOCK = 19900                        # where the sheep cross
CAMP = (20700, 21160)                # the great summer camp, both sides of a straight
GALLOP = (23260, 24380)              # the horsemen, on the right
POND = (25840, -118, 150, 62, -3.4)  # a tarn beside the road: metre, metres right of the road (− left), half its length and breadth, its level against the road's
SHORE = 27650                        # the bay lies beside the road from here on
SPIT = (way.END - 72, -172, 86, 33)         # a tongue of land with yurts in the bay: metre, metres right (− left), half its length and breadth, along the road
# the bay's edge, metres left of the road
EDGE = ([26000, 27000, 27500, 27900, 28300, 28650, 29000, 29330, 29420, 29520, 29900, 30250, 30500, 30800, way.END, way.END + 400], [1500, 900, 330, 120, 56, 46, 60, 52, 46, 54, 46, 60, 52, 50, 46, 46])


def xy(m, right=0.): r = way.row(m); return float((r[1] - way.LO0) * way.KX + r[3] * right), float((r[0] - way.LA0) * way.K - r[4] * right)
def ll(x, y): return round(float(way.LA0 + y / way.K), 7), round(float(way.LO0 + x / way.KX), 7)
def spit(x, y):      # < 1 on it
    m, r, a, b = SPIT; cx, cy = xy(m, r); q = way.row(m); dx, dy = x - cx, y - cy; u, v = dx * q[4] + dy * q[3], dx * q[3] - dy * q[4]; return np.hypot(u / a, v / b) * (1 + .10 * np.sin(3 * np.arctan2(v / b, u / a) + 1))
def pond(x, y):      # < 1 in it
    m, r, a, b, _ = POND; cx, cy = xy(m, r); q = way.row(m); dx, dy = x - cx, y - cy; u, v = dx * q[4] + dy * q[3], dx * q[3] - dy * q[4]; t = np.arctan2(v / b, u / a); return np.hypot(u / a, v / b) * (1 + .11 * np.sin(2 * t + .6) + .08 * np.sin(5 * t))
PONDL = round(way.h(POND[0]) + POND[4], 1)

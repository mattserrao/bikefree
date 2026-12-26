"""The shaped places of the valley, each one smooth surface over the plan (x east, z south, metres of way.py), heights above the sea. ground.py bakes them into the land, city.py builds terraces of stone, salt and lawn on them.        pure
  OLLA   the hill of Ollantaytambo, turned and moved so that it stands dead ahead of the last street, under the white mountain, and before the finish (owner, 26 Dec 2026: in line, a third larger than life). u: metres on past the end of the road, v: + right.
  FLIGHTS   flights of terraces that follow the road's own bends on its hillside: the salt pans above km 5.7, the maize terraces of the narrows."""
import math
import numpy as np
from . import way
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
CX, CZ = float(way.X[-1]), float(way.Z[-1]); AZ = math.radians(280.); D, R = (math.sin(AZ), -math.cos(AZ)), (math.cos(AZ), math.sin(AZ))
uv = lambda x, z: ((np.asarray(x) - CX) * D[0] + (np.asarray(z) - CZ) * D[1], (np.asarray(x) - CX) * R[0] + (np.asarray(z) - CZ) * R[1])
xz = lambda u, v: (CX + np.asarray(u) * D[0] + np.asarray(v) * R[0], CZ + np.asarray(u) * D[1] + np.asarray(v) * R[1])
def latlon(u, v): return way.latlon(*xz(u, v))

BASE, STEP, SLOPE = 2841.4, 4.2, .72
VS, CREST = zip((-190, 2834), (-150, 2840), (-118, 2852), (-92, 2866), (-66, 2884), (-46, 2901), (-28, 2912), (0, 2917), (36, 2917), (58, 2921), (84, 2936), (130, 2962), (200, 2993), (300, 3030))
LEFT, RIGHT = -88., 84.
foot = lambda v: 112 - 24 * (np.asarray(v, float) / 85) ** 2 * (np.abs(v) < 110) - 40.2 * (np.abs(v) >= 110)
crest = lambda v: np.interp(v, VS, CREST)


def hill(u, v):
    """the great steps rise from the square to the crest; on it the temple's level ground, then down behind"""
    a = np.asarray(u, float) - foot(v); c = crest(v); up = BASE + SLOPE * np.maximum(0, a); w = (c - BASE) / SLOPE; flat = 34 + 10 * S(-20, 10, v); return np.where(a < w, up, c - .55 * np.maximum(0, a - w - flat))


def built(u, v):
    """metres inside the ground that carries steps (minus: outside)"""
    a = np.asarray(u, float) - foot(v); w = (crest(v) - BASE) / SLOPE; return np.minimum.reduce([a, w + 30 - a, np.asarray(v) - LEFT, RIGHT - np.asarray(v)])


level = lambda u, v: BASE + STEP * np.floor((hill(u, v) - BASE) / STEP + 1e-6)

# name: (from, to, side + right, first wall this far off the road, slope, step, highest over the road)
FLIGHTS = {'sal': (5520., 5960., 1, 13.5, .43, 2.5, 104.), 'maizal': (17125., 17480., 1, 11.5, .62, 2.6, 44.), 'pachar': (13930., 14270., 1, 12.5, .62, 2.6, 36.)}


def flight(name, x, z):
    """→ height of a flight's surface, metres inside it"""
    a, b, sd, off, k, st, top = FLIGHTS[name]; r, m, side, y = way.near(x, z); n = y + .25 + k * np.maximum(0, r - off); wob = 9 * np.sin(m / 23.) + 6 * np.sin(m / 9.7 + r / 31.); hi = top * (1 - .45 * np.abs((m - (a + b) / 2) / ((b - a) / 2)) ** 2.2) + wob * .7
    ends = np.minimum(m - a, b - m) - .20 * r - wob * S(20, 90, r); return n, np.where(side == sd, np.minimum.reduce([r - off, ends, (hi - (n - y)) / k]), -99.)

"""Avenue of the Giants, drawn on its own road [giants treatment, 25 Dec 2026]. The first build had followed the US 101 freeway; this is the old Redwood Highway (CA 254) itself, twenty kilometres of it at life size, from the river bends south of Myers Flat to
the groves north of Founders Grove. One liberty with the line: at km 4 it crosses the South Fork on an old steel bridge, runs along the sunny far bank and comes back over a second one.
Everything that needs the map reads this file: road.py (the GPX), ground.py (the land), and the scene's parts by way of way.py. Metres east and north of (LAT0, LON0)."""
import json, math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); LAT0, LON0 = 40.33, -123.90; K = 6378137 * math.pi / 180; KX = K * math.cos(math.radians(LAT0))
SURVEY = json.load(open(os.path.join(ROOT, 'tools/giants/survey.json')))
xy = lambda la, lo: ((np.asarray(lo, float) - LON0) * KX, (np.asarray(la, float) - LAT0) * K)
ll = lambda x, y: (LAT0 + np.asarray(y, float) / K, LON0 + np.asarray(x, float) / KX)
START, LEAVE, BACK, STOP = 200., 4270., 5790., 20260.      # metres along the survey's avenue: where the ride begins, leaves it for the far bank, is on it again, ends
FAR_BANK = [(985, -5868), (905, -5822), (820, -5752), (752, -5640), (712, -5510), (672, -5390), (628, -5282), (585, -5190), (548, -5110), (512, -5046)]      # the way over the river and back


def line(P, step=5.):
    """a polyline's points every `step` metres        pure"""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; u = np.arange(0, d[-1], step); return np.stack([np.interp(u, d, P[:, i]) for i in range(P.shape[1])], 1)


def ease(P, m, step=5.):
    """the same line with its corners rounded over about m metres, its ends where they were        pure"""
    k = max(1, int(m / step)); w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); Q = np.pad(P, ((k, k), (0, 0)), mode='reflect', reflect_type='odd'); return np.stack([np.convolve(Q[:, i], w, 'valid') for i in range(P.shape[1])], 1)


def survey(name): return np.stack(xy(*np.array(SURVEY[name]).T), 1)


def road(step=10.):
    """x, y of the ride every `step` metres"""
    A = line(survey('avenue')); i = lambda m: int(m / 5); P = np.r_[A[i(START):i(LEAVE)], np.array(FAR_BANK, float), A[i(BACK):i(STOP)]]; P = line(ease(ease(line(P), 60), 40)); return line(P, step)


def river(name): return line(ease(line(survey(name)), 90), 15.)


# the great boles (grand-trees.js): atM, metres right of the road's middle, radius; the edge of each stays 4.3 m and more from the middle
def bole(kind, m, right, r, **o): return {'kind': kind, 'atM': m, 'right': right, 'r': r, 'seed': int(m) % 97, **o}


CANYON = (17030, 17230)      # walls of fern on both sides, the fall in the middle of the left one
TUNNEL, FALLEN, TOWN, GROVE, FINISH = 2990, 6620, (11370, 11860), 15300, 19820
BOLES = [
    bole('stand', 92, -10.2, 4.2), bole('stand', 210, 9.8, 3.8, scar=.6), bole('hollow', 395, -10.4, 4.3), bole('stand', 640, 9.6, 3.7), bole('stand', 668, -11, 4.4), bole('stand', 905, 10.4, 4.2, scar=.9), bole('stand', 1180, -9.8, 3.9), bole('stand', 1215, 10.6, 4.4), bole('stand', 1540, -10.4, 4.3), bole('hollow', 1760, 10.2, 4.1), bole('stand', 1985, -10, 4),
    bole('stand', 2380, 10.2, 4), bole('stand', 2620, -10.4, 4.2, scar=.7), bole('tunnel', TUNNEL, 0, 6.6, crown=1.25, gapM=6.8, highM=6.2), bole('stand', 3290, 10.4, 4.2), bole('stand', 3620, -10, 4),
    bole('stand', 6060, 10.2, 4.1), bole('stand', 6330, -10.6, 4.4), bole('fallen', FALLEN, 9.6, 3.9, longM=104, moss=.9), bole('stand', 6830, -10.2, 4.1), bole('hollow', 7260, 10.4, 4.3), bole('stump', 7420, -9.2, 2.9, h=2.3), bole('stand', 7640, -10.4, 4.3),
    bole('burnt', 8090, 9.8, 3.8, crown=0, h=30), bole('burnt', 8420, -10.4, 4.2, crown=0, h=24), bole('burnt', 8800, 10.6, 4.4, crown=0, h=36), bole('burnt', 9240, -9.8, 3.8, crown=0, h=33), bole('burnt', 9610, 10, 4, crown=0, h=21),
    bole('stump', 10120, 9, 2.8, h=2.2), bole('stump', 10410, -9.4, 3, h=2.5), bole('stump', 10640, 9.4, 2.6, h=1.9), bole('stand', 10290, -10.2, 4.1),
    bole('stand', 14190, 10.4, 4.3), bole('stand', 14700, -10.2, 4.2), bole('stand', 14860, 10.8, 4.6), bole('stand', 15010, -11.2, 4.8, crown=1.05), bole('stand', 15120, 12, 4.9, crown=1.05), bole('stand', 15215, -13.5, 4.8, crown=1.1), bole('stand', GROVE + 14, 14.6, 6.4, crown=1.3, moss=.7), bole('stand', 15405, -11.4, 4.8, crown=1.05), bole('stand', 15480, 11.6, 4.7), bole('stand', 15560, -10.6, 4.3),
    bole('stand', 16960, -10.4, 4.2), bole('hollow', 17430, 10.4, 4.2), bole('stand', 17760, -10.2, 4.1), bole('stand', 18160, 10.4, 4.3), bole('stand', 18420, -10.6, 4.4), bole('hollow', 18650, 10.6, 4.4), bole('stand', 18900, -10.4, 4.3), bole('stand', 19130, 10.8, 4.6), bole('stand', 19340, -10.8, 4.6), bole('stand', 19520, 10.6, 4.4), bole('stand', 19660, -10.8, 4.6), bole('stand', 19790, 11.2, 4.8), bole('stand', 19865, -11.6, 5)]
# room that no planted tree may take: [metre, metres right, half along, half across]
ROOM = [[11755, -14, 14, 9], [18333, -16, 24, 13], [19060, 0, 10, 18], [15395, -4, 12, 4], [3612, 0, 22, 13], [15304, 16, 52, 17], [15304, -13, 26, 9], [10455, -10, 52, 10], [1010, -8.6, 3, 4], [7012, 7.4, 3, 3], [10490, -13, 17, 9], [11010, 14, 12, 9], [16215, -20, 14, 12], [4445, 0, 90, 40], [5340, 0, 80, 40], [14540, 0, 60, 14], [15700, 0, 130, 40], [15300, 0, 60, 13], [40, 0, 60, 9], [19850, 0, 60, 9]]

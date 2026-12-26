"""[fuji treatment, 26 Dec 2026] The ridden line. The owner: one dead straight street at the cone where the ride begins, and the last kilometre turned so that it ends riding at the cone; length and climb as they were.
Between the two every metre is the old road (old.json, the road as it was routed on OpenStreetMap). Places are x, y in metres east and north of the old start (O)."""
import json, math, os
import numpy as np
from scipy.ndimage import gaussian_filter1d as soft
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); O = (35.467805, 138.773009); K = 6378137 * math.pi / 180; KX = K * math.cos(math.radians(O[0])); RODE = 6371008.8 / 6378137      # (the app counts metres on a smaller earth than it draws)
PEAK = (35.3606, 138.7274); xy = lambda la, lo: ((np.asarray(lo) - O[1]) * KX, (np.asarray(la) - O[0]) * K); ll = lambda x, y: (O[0] + np.asarray(y) / K, O[1] + np.asarray(x) / KX)
LENGTH, LOW, HIGH = 26767., 927.4, 2299.9      # the old ride's, kept
STREET = 1200.                                 # the town's street, straight at the cone
JOIN, LEAVE = 2950., 25990.                    # where the old road begins and ends, in its own metres
# out along the slope under the old road, round the spur that stands before the old Fifth Station, and back along its crest: the cone straight ahead
OUT = [(-4262, -8275), (-4130, -8246), (-4010, -8208), (-3925, -8148), (-3868, -8066), (-3832, -7975), (-3812, -7880), (-3784, -7812), (-3738, -7788), (-3700, -7812)]
HOME = 316.                                    # the last straight
TOPSTEP = (-3734., -8190.)                     # its end


def curve(P, step=2.):
    P = np.array(P, float); Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]; o = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        t0, t1, t2, t3 = np.cumsum([0, *(np.hypot(*(q - p)) ** .5 for p, q in ((a, b), (b, c), (c, d)))]); t = np.linspace(t1, t2, 40, endpoint=False)[:, None]; A = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b; B = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c; C = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
        o.append((t2 - t) / (t2 - t1) * ((t2 - t) / (t2 - t0) * A + (t - t0) / (t2 - t0) * B) + (t - t1) / (t2 - t1) * ((t3 - t) / (t3 - t1) * B + (t - t1) / (t3 - t1) * C))
    return even(np.r_[np.concatenate(o), P[-1:]], step)
def run(P): return np.r_[0, np.cumsum(np.hypot(*np.diff(np.asarray(P)[:, :2], axis=0).T))]
def even(P, step): s = run(P); u = np.linspace(0, s[-1], int(round(s[-1] / step)) + 1); return np.stack([np.interp(u, s, P[:, i]) for i in range(P.shape[1])], 1)


def old():
    P = np.array(json.load(open(os.path.join(HERE, 'old.json')))); x, y = xy(P[:, 0], P[:, 1]); return run(np.c_[x, y]) * RODE, np.c_[x, y, P[:, 2]]


def road():
    """x, y, height every 10 m or so; and the ride's metres at which the old road begins and ends"""
    m, P = old(); pk = np.array([float(v) for v in xy(*PEAK)]); keep = P[(m >= JOIN) & (m <= LEAVE)]; J, h1 = keep[0], keep[0, 2]; dj = keep[3, :2] - keep[0, :2]; dj /= np.hypot(*dj)
    end = np.array(TOPSTEP); u = pk - end; u /= np.hypot(*u); back = [tuple(end - u * v) for v in (HOME, HOME * .8, HOME * .5, HOME * .25, 0)]
    tail = curve([tuple(keep[-3, :2]), tuple(keep[-1, :2])] + OUT + back)[:]; k = np.argmin(np.hypot(*(tail - keep[-1, :2]).T)); tail = tail[k:]; a = np.hypot(*(tail - (end - u * HOME)).T).argmin(); w = np.clip((np.arange(len(tail)) - a) / 20, 0, 1)[:, None]
    n = np.clip((tail - (end - u * HOME)) @ u, 0, None)[:, None]; tail = tail * (1 - w) + (end - u * HOME + n * u) * w; t = run(tail); tail = np.c_[tail, h1 * 0 + keep[-1, 2] + (HIGH - keep[-1, 2]) * rise(t / t[-1])]
    want = LENGTH / RODE - run(keep)[-1] - t[-1]      # what is left for the town and the way out of it
    turn = 214.
    for _ in range(60):      # the street's end lies so that the way from there to the old road takes just what is left
        L = want - STREET; r = 0.
        for _ in range(20): b = math.radians(turn); E = J[:2] - (L - r) * np.array((math.sin(b), math.cos(b))); d = pk - E; d /= np.hypot(*d); lead = curve([tuple(E - d * 400), tuple(E - d * 200), tuple(E), tuple(E + (J[:2] - E) * .5), tuple(J[:2]), tuple(J[:2] + dj * 120), tuple(J[:2] + dj * 240)]); i, j = (np.hypot(*(lead - q).T).argmin() for q in (E, J[:2])); lead = lead[i:j + 1]; r += run(lead)[-1] - L
        break
    s = np.arange(0, STREET, 10.)[:, None]; S = E - d * (STREET - s); head = np.r_[S, even(lead, 10.)]; s = run(head); g = np.interp(np.arange(0, s[-1] + 1), [0, 60, STREET - 100, STREET + 150, s[-1] - 250, s[-1]], [.046, .058, .060, .062, .064, .062]); H = np.r_[0, np.cumsum(g)]; z = LOW + (h1 - LOW) * np.interp(s, np.arange(len(H)), H) / np.interp(s[-1], np.arange(len(H)), H)
    A = np.r_[np.c_[head, z][:-1], keep, even(tail, 10.)[1:]]; q = run(A) * RODE; A[:, 2] = np.interp(q, q, A[:, 2]); return A, float(s[-1] * RODE), float((s[-1] + run(keep)[-1]) * RODE)


def rise(t): g = np.interp(np.linspace(0, 1, 400), [0, .1, .3, .72, .82, 1], [.3, .8, 1.25, 1.25, .85, .45]); H = np.r_[0, np.cumsum(g)]; return np.interp(t, np.linspace(0, 1, 401), H / H[-1])


if __name__ == '__main__':
    A, a, b = road(); s = run(A) * RODE; g = np.diff(A[:, 2]) / np.diff(s); print('length', s[-1], 'join', a, 'leave', b, 'old m = m +', JOIN - a, LEAVE - b, 'steepest', g.max(), 'at', s[g.argmax()])
    R = lambda i: None

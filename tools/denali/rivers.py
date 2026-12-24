"""The two gravel rivers, the Teklanika (right of the road, km 0-3.4, where the road crosses it) and the East Fork of the Toklat (left, km 22-24.5, crossed at km 22.65), and Igloo Creek under its bridge.
A river here is a line down the middle of its flat floor with the floor's half width on each side, read off the survey; js/world/toolbox/landscape/braid-plan.js weaves the channels, js/engine/braid.js draws them in the ground."""
import math
import numpy as np
from .igloo import PATH
from .way import Way, R

TEKB, IGLB, EFB = (3316, 3460), (7842, 7870), (22584, 22720)      # (the bridges, where the survey has the rivers under the road)
POND = (4956, 31, 17)      # (a beaver's pond beside the road: its metre, how far right, its radius)
PONDS = ((5480, -28, 12), (6560, 32, 17), (7170, 27, 13))      # (kettle ponds in the wood between the two rivers)
KEEP = 52
# [m east, m north] of a point on the road, then half the bed's width to the left and to the right of the flow
TEK = (2000, [(400, -2640, 150, 150), (270, -2280, 160, 160), (150, -1965, 170, 170), (75, -1640, 150, 150), (70, -1370, 80, 80), (62, -1150, 48, 48), (-10, -960, 120, 120), (-130, -780, 230, 230), (-275, -404, 310, 300), (-420, 173, 325, 300), (-600, 751, 320, 310), (-790, 1213, 300, 310), (-875, 1734, 290, 280), (-950, 2254, 270, 270)])
EFK = (22800, [(1130, -2240, 16, 16), (1080, -1960, 110, 110), (930, -1660, 190, 190), (760, -1380, 210, 200), (520, -1020, 260, 240), (430, -620, 260, 230), (375, -240, 285, 260), (250, 20, 160, 160), (100, 122, 60, 64), (8, 170, 36, 36), (-90, 300, 36, 36), (-200, 520, 60, 60), (-370, 740, 90, 90), (-600, 940, 110, 120), (-900, 1180, 130, 140), (-1230, 1420, 130, 130), (-1600, 1600, 120, 120)])

# the plain south of Polychrome, seen from the ledge and from the finish: its river along the foot of the mountains, and the one that comes down the valley from the Range
PLAIN = (25950, [(-1906, -5700, 14, 14), (-1890, -4900, 80, 80), (-1990, -4000, 130, 130), (-2010, -3150, 150, 150), (-1800, -2300, 130, 130), (-1390, -1650, 130, 120), (-955, -1185, 150, 130), (-690, -810, 150, 120), (-560, -520, 110, 100), (-200, -395, 75, 90), (290, -310, 80, 90), (640, -60, 80, 100), (900, 240, 90, 110), (1155, 440, 110, 110), (1230, 760, 80, 90), (1420, 960, 16, 16)])
VALLEY = (25950, [(1140, -2900, 14, 14), (1100, -2540, 80, 80), (935, -1790, 130, 130), (870, -1380, 120, 130), (900, -870, 110, 120), (1070, -400, 90, 110), (1145, 60, 90, 100), (1160, 330, 50, 50), (1165, 480, 14, 14)])


def lines(w=None):
    """[(name, [[lat, lon, left m, right m], ...] downstream)], the bed kept KEEP m off the road wherever no bridge carries it"""
    w = w or Way(); out = []
    for name, (m0, P), (a0, a1) in (('Teklanika River', TEK, TEKB), ('East Fork', EFK, EFB), ('Plains of Murie', PLAIN, (-99, -99)), ('East Fork valley', VALLEY, (-99, -99))):
        la, lo = w.at(m0); L = smooth(P, 90.); d = np.gradient(L[:, :2], axis=0); d /= np.hypot(*d.T)[:, None]; pts = []
        for (x, y, a, b), (dx, dy) in zip(L, d):
            half = []
            for wide, nx, ny in ((a, -dy, dx), (b, dy, -dx)):
                t = np.arange(4., wide + KEEP, 4.); r, m, _, _ = w.near(la + (y + ny * t) / R, lo + (x + nx * t) / w.kx); bad = (r < KEEP) & ((m < a0 - 30) | (m > a1 + 30)); half.append(round(min(wide, max(30., t[np.argmax(bad)] if bad.any() else wide))))
            pts.append([round(la + y / R, 6), round(lo + x / w.kx, 6), *half])
        out.append((name, pts))
    return out


def creek(w):
    """Igloo Creek's line [[lat, lon], ...] downstream, never nearer than 17 m to the road but at its bridge"""
    la0, lo0 = w.at(9000); P = np.array([((lo - lo0) * w.kx, (la - la0) * R, 0, 0) for la, lo in PATH]); L = smooth(P, 14.)[:, :2]; k = np.hanning(9); k /= k.sum(); L = np.stack([np.convolve(np.pad(L[:, i], 4, 'edge'), k, 'valid') for i in (0, 1)], 1); out = []
    for x, y in L:
        la, lo = la0 + y / R, lo0 + x / w.kx; r, m, side, _ = w.near(la, lo); r, m, side = float(np.ravel(r)[0]), float(np.ravel(m)[0]), int(np.ravel(side)[0])
        if r < 90 and 7700 < m < 8000: m -= 12.5 * float(np.clip((90 - r) / 55, 0, 1)); la, lo = w.at(m, side * r)      # (through the middle of its bridge)
        if not IGLB[0] - 26 < m < IGLB[1] + 26 and r < 19: la, lo = w.at(m, side * 19)
        out.append([round(la, 6), round(lo, 6)])
    return out[::2]


def smooth(P, step=8.):
    """the line's points every `step` metres on a soft curve (Catmull-Rom, as braid-plan.js lays it): [x, y, left, right] in, the same out"""
    P = np.asarray(P, float); out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; n = max(1, round(math.hypot(*(c - b)[:2]) / step))
        for k in range(n): t = k / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])


def apply(S, api):
    look = {'Teklanika River': dict(channels=8, seed=5), 'East Fork': dict(channels=8, seed=12), 'Plains of Murie': dict(channels=7, seed=21), 'East Fork valley': dict(channels=6, seed=33)}
    w = Way(); S['braids'] = [{'name': n, 'path': p, **look[n]} for n, p in lines(w)]; S['braids'][0]['pools'] = [[*w.at(POND[0], POND[1]), POND[2]]]
    S['braids'].append({'name': 'Igloo Creek', 'path': [[*q, 9, 9] for q in creek(w)], 'channels': 2, 'seed': 4, 'flow': .42, 'pools': [[*w.at(m, r), n] for m, r, n in PONDS]})

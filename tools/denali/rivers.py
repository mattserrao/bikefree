"""The two gravel rivers, the Teklanika (right of the road, km 0-3.4, where the road crosses it) and the East Fork of the Toklat (left, km 22-24.5, crossed at km 22.65), and Igloo Creek under its bridge.
A river here is a line down the middle of its flat floor with the floor's half width on each side, read off the survey; js/world/toolbox/landscape/braid-plan.js weaves the channels, js/engine/braid.js draws them in the ground."""
import math
import numpy as np
from .igloo import PATH
from .way import Way, R

TEKB, IGLB, EFB = (3316, 3460), (7842, 7870), (22586, 22706)      # (the bridges, where the survey has the rivers under the road)
POND = (4956, 40, 16)      # (a beaver's pond beside the road: its metre, how far right, its radius)
KEEP = 52
# [m east, m north] of a point on the road, then half the bed's width to the left and to the right of the flow
TEK = (2000, [(400, -2640, 150, 150), (270, -2280, 160, 160), (150, -1965, 170, 170), (75, -1640, 150, 150), (70, -1370, 80, 80), (62, -1150, 48, 48), (-10, -960, 120, 120), (-130, -780, 230, 230), (-275, -404, 310, 300), (-420, 173, 325, 300), (-600, 751, 320, 310), (-790, 1213, 300, 310), (-875, 1734, 290, 280), (-950, 2254, 270, 270)])
EFK = (22800, [(1080, -1960, 170, 170), (930, -1660, 190, 190), (760, -1380, 210, 200), (520, -1020, 260, 240), (430, -620, 260, 230), (375, -240, 285, 260), (250, 20, 160, 160), (100, 122, 60, 64), (8, 170, 36, 36), (-90, 300, 36, 36), (-200, 520, 60, 60), (-370, 740, 90, 90), (-600, 940, 110, 120), (-900, 1180, 130, 140), (-1230, 1420, 130, 130), (-1600, 1600, 120, 120)])


def lines(w=None):
    """[(name, [[lat, lon, left m, right m], ...] downstream)], the bed kept KEEP m off the road wherever no bridge carries it"""
    w = w or Way(); out = []
    for name, (m0, P), (a0, a1) in (('Teklanika River', TEK, TEKB), ('East Fork', EFK, EFB)):
        la, lo = w.at(m0); L = smooth(P, 90.); d = np.gradient(L[:, :2], axis=0); d /= np.hypot(*d.T)[:, None]; pts = []
        for (x, y, a, b), (dx, dy) in zip(L, d):
            half = []
            for wide, nx, ny in ((a, -dy, dx), (b, dy, -dx)):
                t = np.arange(4., wide + KEEP, 4.); r, m, _, _ = w.near(la + (y + ny * t) / R, lo + (x + nx * t) / w.kx); bad = (r < KEEP) & ((m < a0 - 30) | (m > a1 + 30)); half.append(round(min(wide, max(30., t[np.argmax(bad)] if bad.any() else wide))))
            pts.append([round(la + y / R, 6), round(lo + x / w.kx, 6), *half])
        out.append((name, pts))
    return out


def smooth(P, step=8.):
    """the line's points every `step` metres on a soft curve (Catmull-Rom, as braid-plan.js lays it): [x, y, left, right] in, the same out"""
    P = np.asarray(P, float); out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; n = max(1, round(math.hypot(*(c - b)[:2]) / step))
        for k in range(n): t = k / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])


def apply(S, api):
    look = {'Teklanika River': dict(channels=8, seed=5), 'East Fork': dict(channels=8, seed=12)}
    w = Way(); S['braids'] = [{'name': n, 'path': p, **look[n]} for n, p in lines(w)]; S['braids'][0]['pools'] = [[*w.at(POND[0], POND[1]), POND[2]]]
    S['streams'] = [{'name': 'Igloo Creek', 'path': PATH, 'widthM': 7, 'minRoadM': 15, 'bedM': 1.1, 'color': '#54767c', 'bank': '#8f8a80', 'wild': .5, 'riffle': .16}]

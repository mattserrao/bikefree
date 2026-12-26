"""The limestone towers: the great ones by hand, the rest strewn over the plain where they hide nothing. x, y: metres on the plan; h: height, w: metres across, wood: how much of its trees."""
import math, random
import numpy as np
from scipy.spatial import cKDTree
from . import plan
_T = cKDTree(plan.L)


def near(x, y): r, i = _T.query((x, y)); return float(r), float(plan.S[i])
def by(m, right, h, w, **o): x, y = plan.at(m, right); return {'x': round(float(x), 1), 'y': round(float(y), 1), 'h': h, 'w': w, **o}


HERO = [
    # the three great ones at the causeway's bend, straight ahead from km 2.5
    {'x': -2990, 'y': 3190, 'h': 188, 'w': 120, 'hero': 1}, {'x': -3180, 'y': 3420, 'h': 150, 'w': 104, 'hero': 1}, {'x': -2790, 'y': 3330, 'h': 132, 'w': 96, 'hero': 1},
    # out of the water beside the causeway
    by(3560, -120, 92, 62), by(3700, 128, 78, 58), by(3930, 96, 116, 74), by(4150, -118, 84, 60), by(4330, 170, 98, 70), by(4700, -96, 124, 78), by(4960, -150, 86, 62), by(5150, 120, 70, 54), by(5330, -92, 104, 70), by(5560, 104, 128, 82), by(5740, -122, 88, 66),
    # the river's reach before it
    by(1120, -104, 88, 64), by(1500, -128, 112, 76), by(1420, 92, 74, 56), by(1900, -84, 96, 66), by(2180, 118, 120, 80), by(2420, -76, 82, 58), by(2760, 122, 108, 72), by(3010, -98, 90, 64), by(3190, 126, 72, 56),
    # Tràng An
    by(7180, 150, 124, 86), by(7420, -140, 96, 72), by(7690, 96, 70, 60), by(7900, -170, 138, 92), by(8180, 150, 100, 74), by(8420, -130, 84, 64), by(8800, 180, 128, 88), by(9040, -150, 112, 78), by(9330, 128, 92, 66), by(9520, -128, 120, 82), by(9800, 150, 86, 64), by(10020, -96, 98, 70),
    # the citadel's own tower, behind Hoa Lư
    {'x': -960, 'y': 8010, 'h': 172, 'w': 150, 'hero': 1}, {'x': -1300, 'y': 8060, 'h': 118, 'w': 110}, {'x': -660, 'y': 7900, 'h': 104, 'w': 96},
    # the ends of Hoa Lư's walls
    by(plan.GATE1, -168, 88, 74), by(plan.GATE1, 172, 104, 80), by(plan.GATE2, -170, 96, 76), by(plan.GATE2, 166, 82, 70), by(plan.HOA, 175, 118, 96),
    # the lotus valley's edge
    by(13150, 190, 96, 74), by(13500, -180, 122, 84), by(13950, 190, 84, 66), by(14250, -190, 110, 78), by(14720, 170, 92, 70), by(15080, -190, 126, 88), by(15500, 180, 78, 62), by(15700, -150, 104, 74),
    # in the valley under the ridge, among the river's bends
    {'x': -160, 'y': 2720, 'h': 92, 'w': 74}, {'x': 120, 'y': 2330, 'h': 128, 'w': 92}, {'x': 585, 'y': 2545, 'h': 108, 'w': 76}, {'x': 455, 'y': 2350, 'h': 84, 'w': 62}, {'x': 230, 'y': 2860, 'h': 98, 'w': 74}, {'x': 270, 'y': 2170, 'h': 102, 'w': 72}, {'x': -330, 'y': 2360, 'h': 118, 'w': 88}, {'x': -40, 'y': 1880, 'h': 84, 'w': 64}, {'x': -420, 'y': 2820, 'h': 134, 'w': 96}, {'x': 180, 'y': 3380, 'h': 96, 'w': 74}, {'x': -120, 'y': 1500, 'h': 102, 'w': 78}, {'x': -620, 'y': 2560, 'h': 150, 'w': 108},
    # beside the way home
    by(20050, -110, 96, 70), by(20480, 190, 74, 60), by(20760, -100, 108, 76), by(21240, -120, 86, 64), by(21700, -110, 100, 70), by(700, 120, 84, 64), {'x': -190, 'y': 330, 'h': 66, 'w': 54}, {'x': -420, 'y': 60, 'h': 118, 'w': 86}, {'x': -330, 'y': -190, 'h': 92, 'w': 70}, {'x': -60, 'y': -420, 'h': 104, 'w': 78},
]
# open looks: nothing may be strewn into these: (from, to, how wide) on the plan
RIDGE = [(1086, 2985), (1140, 2780), (1150, 2560)]
OPEN = [((1086, 2985), (-300, 2500), 150), ((1140, 2780), (-200, 1700), 150), ((1140, 2700), (150, 700), 150)]


def strewn():
    R = random.Random(77); out = []; H = [(t['x'], t['y'], t['w']) for t in HERO]
    seg = lambda p, a, b: np.hypot(*(np.array(p) - (np.array(a) + np.clip(np.dot(np.array(p) - a, np.subtract(b, a)) / np.dot(np.subtract(b, a), np.subtract(b, a)), 0, 1) * np.subtract(b, a))))
    tries = 0
    while len(out) < 74 and tries < 9000:
        tries += 1; x, y = R.uniform(-5600, 2600), R.uniform(-1300, 8900); r, m = near(x, y); h = R.uniform(58, 150) * (1 + min(r, 1500) / 6000); w = h * R.uniform(.62, .98)
        if r < 150 + w * .6 or r > 1500 or any(math.hypot(x - a, y - b) < (w + c) * .62 for a, b, c in H) or any(seg((x, y), a, b) < c for a, b, c in OPEN): continue
        if plan.CAVE[0] - 160 < m < plan.CAVE[1] + 160 and r < 330: continue
        if x > 640 and 1900 < y < 3900 and r < 420: continue      # (the ridge)
        if R.random() < r / 1900: continue
        H.append((x, y, w)); out.append({'x': round(x, 1), 'y': round(y, 1), 'h': round(h), 'w': round(w)})
    return out


def ridge():
    """bare rock on the dragon's ridge: outcrops along its spine and over the climb's inner side, each a small tower of the same stone"""
    R = random.Random(31); s = np.array(plan.SPINE, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(s[:, :2], axis=0).T))]; out = []
    for q in np.arange(120, d[-1] - 160, 21.):
        for _ in range(2):
            x, y = np.interp(q, d, s[:, 0]) + R.uniform(-26, 40), np.interp(q, d, s[:, 1]) + R.uniform(-10, 10); h = R.uniform(9, 26); w = h * R.uniform(.7, 1.25)
            if near(x, y)[0] < w * .62 + 9 or math.hypot(x - plan.PEAK[0], y - plan.PEAK[1]) < 26 or (plan.DRAGON[1] - 80 < y < plan.DRAGON[1] + 330 and near(x, y)[0] < 48): continue
            out.append({'x': round(x, 1), 'y': round(y, 1), 'h': round(h, 1), 'w': round(w, 1), 'wood': .35, 'kind': R.choice((0, 1, 2, 2, 4, 6)), 'land': True})
    bend1, bend2 = plan.find(875, 3200, plan.FOOT, plan.TOP), plan.find(788, 3600, plan.FOOT, plan.TOP)
    for p in np.arange(plan.FOOT + 90, plan.DOWN - 260, 34.):
        if plan.TOP - 400 < p < plan.CREST[1] + 10: continue      # (the dragon is seen from far down the last ramp)
        inner = -1 if p < bend1 else 1 if p < bend2 else -1; h = R.uniform(7, 19); w = h * R.uniform(.8, 1.4); x, y = plan.at(p + R.uniform(-9, 9), inner * (w * .55 + R.uniform(9, 15)))
        if near(x, y)[0] < w * .55 + 7.4: continue
        out.append({'x': round(float(x), 1), 'y': round(float(y), 1), 'h': round(h, 1), 'w': round(w, 1), 'wood': .4, 'kind': R.choice((0, 2, 3, 4, 5, 6)), 'land': True})
    for b_, sd in ((bend1, 1), (bend2, -1)):      # over the outside of each hairpin
        for _ in range(34):
            h = R.uniform(5, 20); w = h * R.uniform(.7, 1.1); x, y = plan.at(b_ + R.uniform(-60, 60), sd * R.uniform(16, 74))
            if near(x, y)[0] > w * .6 + 12 and all(math.hypot(x - q['x'], y - q['y']) > (w + q['w']) * .5 for q in out): out.append({'x': round(float(x), 1), 'y': round(float(y), 1), 'h': round(h, 1), 'w': round(w, 1), 'wood': .5, 'kind': R.choice((1, 2, 2, 4, 6)), 'land': True})
    return out


def needles(had):
    """needle rock: clumps of blades over the climb's inner edge, a bed of them under the dragon"""
    R = random.Random(8); out = []; b1, b2 = plan.find(875, 3200, plan.FOOT, plan.TOP), plan.find(788, 3600, plan.FOOT, plan.TOP); outer = lambda p: 1 if p < b1 else -1 if p < b2 else 1
    def clump(x, y, big, n, clear):
        turn = R.uniform(0, 180)
        for i in range(n):
            u = (i - (n - 1) / 2) / n * big * 1.7; a = math.radians(turn); h = big * R.uniform(.5, 1.05) * (1.1 - abs(u) / big / 1.6); w = h * R.uniform(.34, .52); X, Y = x + u * math.cos(a) + R.gauss(0, big * .16), y + u * math.sin(a) + R.gauss(0, big * .16)
            if near(X, Y)[0] < w * .7 + clear or any(math.hypot(X - t['x'], Y - t['y']) < t['w'] * .4 for t in had): continue
            out.append({'x': round(X, 1), 'y': round(Y, 1), 'h': round(h, 1), 'w': round(w, 1), 'turn': round(turn + R.gauss(0, 14)) % 360, 'wood': 0, 'kind': 7, 'land': True})
    for q in range(46):
        p = plan.FOOT + 50 + (plan.DOWN - plan.FOOT - 160) * (q + R.random()) / 46; sd = -outer(p)
        if plan.CREST[0] - 30 < p < plan.CREST[1] + 40 and sd == 1: continue      # (the view stays open)
        x, y = plan.at(p, sd * R.uniform(9.5, 15)); clump(float(x), float(y), R.choice((3.2, 4.4, 6.0, 7.5)), R.randrange(4, 8), 6.6)
    for q in range(20): x, y = plan.at(plan.TOP - 400 + 720 * (q + R.random()) / 20, -R.uniform(13, 44)); clump(float(x), float(y), R.choice((1.8, 2.4, 3.0)), R.randrange(4, 8), 9)      # (low ones, the dragon shows over them)
    for q in range(26): x, y = plan.at(plan.TOP + 128 + R.uniform(-56, 66), -(29 + R.uniform(-7, 9))); clump(float(x), float(y), R.choice((3.4, 4.6, 6.2)), R.randrange(3, 7), 9)
    return out


LIST = HERO + strewn(); RIDGE_ROCK = ridge(); RIDGE_ROCK += needles(RIDGE_ROCK)
if __name__ == '__main__': print(len(HERO), len(LIST), min(near(t['x'], t['y'])[0] - t['w'] * .5 for t in LIST))

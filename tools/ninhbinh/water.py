"""What lies on the water: mist, the stretches on which it mirrors."""
import json, os, random
from shapely.geometry import Point
from . import plan, towers, way as W


def spans(): return [[round(W.m(a)), round(W.m(b))] for a, b in ((330, 1500), (3300, plan.CAVE[0] - 20), (plan.CAVE[1] + 40, 9900), (13000, 15700))]


FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mist.json')


def mist():
    """the banks of mist, as last worked out: one point lay so close to a shore that two machines disagreed about it.   After a change of the water: cd tools && python3 -m ninhbinh.water"""
    return json.load(open(FILE))


def work_out():
    """long low veils: many over the causeway and the lakes, a few on the river, the ponds and the wet rice"""
    R = random.Random(9); G = plan.unary_union([g for _, g in plan.water()]); out = []
    for a, b, n, near, far, k in ((0, 600, 16, 30, 260, .55), (600, 3300, 42, 22, 150, .5), (3300, plan.CAVE[0] - 60, 120, 26, 300, .72), (plan.CAVE[1] + 60, 9950, 110, 26, 300, .62), (12950, 15800, 60, 16, 110, .5), (19600, 22200, 34, 24, 160, .45)):
        t = 0
        while n and t < 9000:
            t += 1; m = R.uniform(a, b); r = R.choice((-1, 1)) * R.uniform(near, far); x, y = plan.at(m, r)
            if towers.near(x, y)[0] < near * .9 or (not G.contains(Point(x, y)) and not (a in (600, 19600) and R.random() < .4)): continue
            n -= 1; out.append([*W.place(x, y), round(R.uniform(70, 190)), round(R.uniform(5, 11) * (.55 + abs(r) / 200), 1), round(k * R.uniform(.6, 1.1), 2)])
    for _ in range(46):      # over the river in the valley, seen from the ridge
        q = R.randrange(20, 170); C = plan.curve(plan.RIVER3); x, y, w = C[min(q, len(C) - 1)]; x += R.uniform(-60, 60); y += R.uniform(-60, 60)
        if towers.near(x, y)[0] > 70: out.append([*W.place(x, y), round(R.uniform(90, 230)), round(R.uniform(7, 15), 1), round(R.uniform(.4, .75), 2)])
    return out


if __name__ == '__main__': json.dump(work_out(), open(FILE, 'w'), separators=(',', ':'))

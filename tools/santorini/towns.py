"""Fira, Firostefani, Imerovigli, Finikia and Oia, every house placed by script: street rows wall to wall, openings with a balustrade over the water, terraces stepping down the cliff, blue domes. y is the road's own height; nothing stands on another thing or in the road."""
import json, math, os, random
import numpy as np
from shapely import STRtree
from shapely.geometry import LineString, Polygon
from . import way as W
from .houses import SIZE
HERE = os.path.dirname(os.path.abspath(__file__)); LAND = json.load(open(os.path.join(HERE, 'land.json'))); LATS = (6.5, 9, 13, 20, 28, 40, 55, 70, 90)
KX, KY = W.KX, W.R; ROAD = LineString([(W.at(m)[1] * KX, W.at(m)[0] * KY) for m in range(0, W.END + 1, 4)])
def rel(m, right): """how high the land lies against the road there"""; L = LAND['right' if right > 0 else 'left']; q = min(max(m / 10, 0), len(L) - 1.001); i = int(q); f = q - i; return float(np.interp(abs(right), LATS, L[i]) * (1 - f) + np.interp(abs(right), LATS, L[i + 1]) * f)

# the caldera side: from, to, what: "row" street houses, "open" a balustrade over the terraces
LEFT = [(3570, 3830, 'row'), (7400, 7560, 'open'), (7560, 7650, 'row'), (7650, 7790, 'open'), (7790, 7930, 'open'), (7930, 8190, 'row'), (8190, 8330, 'open'), (8330, 8440, 'row'), (8440, 8660, 'open'), (8660, 8790, 'open'), (8790, 8930, 'open'), (8930, 9040, 'row'), (9040, 9200, 'open'), (9200, 9300, 'row'), (9300, 9420, 'open'), (9420, 9560, 'row'),
        (9560, 9760, 'row'), (9760, 9870, 'open'), (9870, 10010, 'open'), (10010, 10110, 'row'), (10110, 10260, 'open'), (10260, 10370, 'open'), (10370, 10540, 'open'), (10540, 10650, 'row'), (10650, 10800, 'open'), (10800, 10890, 'open'), (10890, 11130, 'open'), (11130, 11230, 'row'), (11230, 11420, 'open'), (11420, 11510, 'open'), (11510, 11700, 'open'),
        (17760, 17860, 'open'), (17860, 17930, 'row'), (17930, 18200, 'open'), (18200, 18330, 'row'), (18330, 18470, 'open'), (18470, 18650, 'row'), (18650, 18780, 'lane'), (18780, 18850, 'gap'), (18850, 19040, 'lane'), (19040, 19100, 'gap'), (19100, 19290, 'lane'), (19290, 19490, 'end')]
RIGHT = [(3570, 3830, 'row'), (7270, 11640, 'row'), (17800, 18650, 'row'), (18650, 19310, 'lane')]
CALM = ['th5', 'gt1', 'th6', 'th2', 'st1', 'th1', 'yd1', 'th7', 'th6', 'cp2', 'sh6', 'th5', 'gt1', 'st1', 'th3']      # Imerovigli: low vaults, gates, gardens
STREET = ['th1', 'sh1', 'th2', 'st1', 'th5', 'sh5', 'th3', 'cp3', 'th4', 'sh6', 'th7', 'sh2', 'sh4', 'gt1', 'th1', 'sh3', 'th2', 'yd1', 'st1', 'cp1']; LANE = ['sh1', 'th2', 'cp1', 'sh2', 'st1', 'cp2', 'th5', 'sh6', 'th7', 'sh5', 'cp3', 'th1', 'gt1', 'sh3', 'th2']
KD = ['kd1', 'kd2', 'kd3', 'kd4', 'kd5']
CHURCHES = [('ch1', 7472, 19, -4.6, 'back', 8), ('ch2', 7722, 12.5, -2.4, 'back', -8), ('ch1', 8268, 21, -5.2, 'back', -6), ('ch3', 8560, 33, -5.2, 'road', 0), ('ch1', 8862, 18.5, -4.4, 'back', 6), ('ch2', 9122, 12.5, -2.6, 'back', 4), ('ch2', 9356, 13, -2.6, 'back', 0), ('ch1', 9946, 19, -4.8, 'back', 10), ('ch2', 10186, 13, -2.8, 'back', 0), ('ch1', 10456, 19, -4.8, 'back', -8), ('ch2', 10722, 12.5, -2.5, 'back', 5),
            ('ch1', 11010, 19, -4.6, 'back', 4), ('ch2', 11320, 13, -2.8, 'back', -6), ('ch1', 11606, 19, -4.8, 'back', 0), ('ch2', 17812, 13, -2.6, 'back', 0), ('ch1', 18076, 19, -4.6, 'back', 6), ('ch2', 18402, 12.5, -2.4, 'back', 0), ('ch1', 18815, 16.5, -3.6, 'back', 8), ('ch1', 19070, 15.5, -3.6, 'back', 0)]


class Taken:
    def __init__(s): s.g = []; s.t = None
    def add(s, p): s.g.append(p); s.t = None
    def hit(s, p, tol=.5):
        if not s.g: return False
        s.t = s.t or STRtree(s.g); return any(s.g[i].intersection(p).area > tol for i in s.t.query(p))
T = Taken()
def foot(m, right, face, w, d, z0=0.):
    """the ground a thing w wide and d deep takes, its front at `right`"""
    la, lo = W.at(m, right); x, y = lo * KX, la * KY; h = W.head(m); f = {'road': h - 90 * (1 if right >= 0 else -1), 'away': h + 90 * (1 if right >= 0 else -1), 'along': h, 'back': h + 180}[face[0]] + face[1]; a = math.radians(f); fx, fy = math.sin(a), math.cos(a); rx, ry = fy, -fx
    return Polygon([(x + rx * u - fx * v, y + ry * u - fy * v) for u, v in ((-w / 2, z0), (w / 2, z0), (w / 2, d), (-w / 2, d))])
def grade(m, span=8): return (W.ele(m + span / 2) - W.ele(m - span / 2)) / span


def row(put, a, b, sd, names, front, seed, y=.17, clear=None):
    """houses wall to wall from a to b, their fronts at `front` from the road's middle"""
    R = random.Random(seed); m, last, n = a, [], 0; clear = clear or front - 1.1
    while m < b - 4:
        pick = [q for q in names if q not in last[-3:]]; R.shuffle(pick)
        for q in pick[:7]:
            w, d = SIZE[q]; mid = m + w / 2 * (1 + sd * front * bend(m + w / 2)); g = foot(mid, sd * front, ('road', 0), w - .3, d)
            if mid + w / 2 > b + 2 or ROAD.distance(g) < clear or T.hit(g): continue
            lo = min(W.ele(mid - w / 2), W.ele(mid + w / 2)); put(q, mid, sd * front, y=round((lo + W.ele(mid)) / 2 - W.ele(mid) + y, 2)); T.add(g); last.append(q); m = mid + w / 2 * (1 + sd * front * bend(mid)) + .04; n += 1; break
        else:
            if R.random() < .5:      # a stepped lane where no house fits, or every so often
                q = 'lnup' if rel(m + 1.5, sd * 14) > -1 else 'lndn'; g = foot(m + 1.4, sd * front, ('road', 0), 2.4, 8)
                if ROAD.distance(g) > clear and not T.hit(g): put(q, m + 1.4, sd * front, y=y); T.add(g); m += 2.8; continue
            m += 1.5
        if n and n % 5 == 0 and m < b - 6:
            q = 'lnup' if rel(m + 1.5, sd * 14) > -1 else 'lndn'; g = foot(m + 1.4, sd * front, ('road', 0), 2.4, 8)
            if ROAD.distance(g) > clear and not T.hit(g): put(q, m + 1.4, sd * front, y=y); T.add(g); m += 2.85; n += 1
    return n
def bend(m, s=12):
    """how much the road turns at m: + to the right, per metre"""
    return math.radians((W.head(min(m + s, W.END)) - W.head(max(m - s, 0)) + 180) % 360 - 180) / (2 * s) * 1.0


HALF = {'wk': 'wkh', 'wkn': 'wknh', 'gut': 'guth'}
def strip(put, asset, a, b, right, step=4.7, y=0., face='road', skip=(), seed=0, alt=None):
    """pieces 5 m long that meet, leaning with the road"""
    m = a + step / 2; R = random.Random(seed); n_ = 0
    while m < b:
        k = 1 + (abs(right) + 4) * abs(bend(m, 8)); q = alt if alt and R.random() < .22 else asset      # (a piece on the outside of a bend covers less of the road's own metres)
        tight = bend(m, 8) * right > 0 and k > (1.16 if asset == 'wal' else 1.42)      # (no pavement on the inside of a hairpin: its pieces would lie over each other)
        if not any(p <= m <= q_ for p, q_ in skip) and not tight:
            if q in HALF and face == 'road':      # along the line between its two ends, so that neighbours meet; in a bend in two short pieces
                parts = 2 if abs(bend(m, 8)) > .005 else 1; e = step / k / 2
                for d in range(parts):
                    a_, b_ = m - e + 2 * e * d / parts, m - e + 2 * e * (d + 1) / parts; (la, lo), (la2, lo2) = W.at(a_, right), W.at(b_, right); dx, dy = (lo2 - lo) * KX, (la2 - la) * KY; h = math.degrees(math.atan2(dx, dy)); c = (a_ + b_) / 2
                    put(HALF[q] if parts == 2 else q, c, right, at=((la + la2) / 2, (lo + lo2) / 2), head=h - 90 * (1 if right >= 0 else -1), yy=round((W.ele(a_) + W.ele(b_)) / 2 + y + .002 * ((n_ * parts + d) % 2), 3), lean=round((W.ele(b_) - W.ele(a_)) / max(.5, math.hypot(dx, dy)) * (1 if right >= 0 else -1), 4))
            else: put(q, m, right, y=round(y + .006 * (n_ % 2), 3), face=face, slope=True)
        n_ += 1; m += step / k


def cascades(put, a, b, seed, r0=9.5, rows=5, keep=.97, sd=-1):
    """terraces down the cliff under the balustrade, each lower and farther out"""
    R = random.Random(seed); n = 0
    for k in range(rows):
        m = a + R.uniform(2, 9) + 8
        while m < b - 6:
            r = r0 + k * 15.2 + R.uniform(-1.0, 1.0); q = R.choice(KD); w, d = SIZE[q]; g = foot(m, -r, ('away', R.uniform(-7, 7)), w, d * .92, 0)
            la = foot(m, sd * (r + d * .92), ('away', 0), w, d * .92)      # its back towards the road at r, its front out at r + d
            hit_ = False
            if R.random() < keep and ROAD.distance(la) > 6.4 and not T.hit(la, 14):
                top = min(-1.15 - .30 * (r - 9), rel(m, sd * (r + 3)) + 1.4); put(q, m, sd * r, y=round(top, 2), face='away', yaw=R.uniform(-5, 5)); T.add(la); n += 1; hit_ = True
            m += w * R.uniform(.92, 1.08) if hit_ else 4
    return n


def apply(S, api):
    I = api['item']; END = api['END']; n = {}
    def put(q, m, right, face='road', slope=False, **o):
        if slope:
            g = grade(m, 6); s = {'road': 1, 'away': -1}[face] * (1 if right >= 0 else -1); o['lean'] = round(g * s, 4)
        I(q, m, right, face=face, **o)
    # churches first: they need their places
    for q, m, r, y, face, t in CHURCHES:
        w, d = SIZE[q]; g = foot(m, -r, (face, t), w, d)
        if ROAD.distance(g) < 5.2: print('  church too near', q, m, round(ROAD.distance(g), 1)); continue
        put(q, m, -r, y=y, face=face, yaw=t); T.add(g)
    lane = lambda k: k in ('lane', 'gap')
    for i, (a, b, k) in enumerate(LEFT):
        if k == 'row': n['left'] = n.get('left', 0) + row(put, a, b, -1, CALM if a > 10200 and a < 12000 else STREET, 7.0, 10 + i); strip(put, 'wk', a, b, -3.2); n['down'] = n.get('down', 0) + (a > 5000 and cascades(put, a, b, 40 + i, r0=16.5, rows=5))
        elif k == 'lane': n['lane'] = n.get('lane', 0) + row(put, a, b, -1, LANE, 4.7, 10 + i, y=.0, clear=3.9); n['down'] = n.get('down', 0) + cascades(put, a, b, 40 + i, r0=13.8, rows=5)
        elif k == 'end': n['down'] += cascades(put, a, b, 40 + i, r0=8.5, rows=6)
        else:
            L = 5.05 if k == 'open' else 4.75; k == 'open' and strip(put, 'wkn', a, b, -3.2); strip(put, 'bal', a, b, -L, y=.16, seed=i); n['down'] = n.get('down', 0) + cascades(put, a, b, 40 + i, r0=7.2 if k == 'open' else 6.6, rows=5)
            for j, m in enumerate(np.arange(a + 6, b - 3, 21)): k == 'open' and put('lamp', m, -4.7, y=.18); put('potw' if j % 2 else 'potb', m + 9, -(L - .55), y=.18)
    for i, (a, b, k) in enumerate(RIGHT):
        if k == 'row': n['right'] = n.get('right', 0) + (row(put, a, 10200, 1, STREET, 7.0, 70 + i) + row(put, 10200, b, 1, CALM, 7.0, 90 + i) if a < 10200 < b else row(put, a, b, 1, STREET, 7.0, 70 + i)); strip(put, 'wk', a, b, 3.2)
        else: n['lane'] = n.get('lane', 0) + row(put, a, b, 1, LANE, 4.7, 70 + i, y=.0, clear=3.9)
    # what lay open: the bank in Fira's bend, the last houses before Oia's square, terraces beside the gorge's gap
    for m in np.arange(9525, 9640, 3):
        for r in (7.5, 9.5, 12):
            q = ('th5', 'th2', 'gt1', 'th6')[int(m) % 4]; w, d = SIZE[q]; g = foot(m, r, ('road', 0), w - .3, d)
            if ROAD.distance(g) > 5.6 and not T.hit(g, .4): put(q, m, r, y=.17); T.add(g); break
    n['lane'] += row(put, 19292, 19350, -1, LANE, 6.2, 201, y=0, clear=5.0) + row(put, 19372, 19470, -1, ['th1', 'cp2', 'th3', 'st1', 'th2', 'cp3'], 12.5, 202, y=.0, clear=9)
    strip(put, 'wkn', 19300, 19566, 4.55, y=0); strip(put, 'wkn', 19286, 19352, -4.55, y=0); strip(put, 'bal', 19318, 19562, 6.2, y=.12); n['down'] += cascades(put, 19318, 19480, 203, r0=8.2, rows=4, sd=1)
    for r in (7.6, 13.5, 20, 27):      # Fira's bend: the bank in walled terraces, houses and bougainvillea on them
        for m in np.arange(9566, 9640, 5.2):
            g = foot(m, r, ('road', 0), 5, .6)
            if ROAD.distance(g) > 5.6 and not T.hit(g, .1): put('walb', m, r, y=round(rel(m, r) + (.0 if r < 8 else .3), 2))
            g = foot(m, r + 2, ('road', 0), 5.5, 4.4); q = ('th5', 'olive', 'th6', 'bush', 'yd1')[(int(m) + int(r)) % 5]
            if ROAD.distance(g) > 8 and not T.hit(g, .1): put(q, m, r + 1.6, y=round(rel(m, r + 2) + .1, 2)); T.add(g)
    for r, h in ((15.4, 1.6), (17.6, 1.5), (19.8, 1.3), (22.0, 1.0)):
        for k, m in enumerate(np.arange(9562, 9604, 4.7)):
            if ROAD.distance(foot(m, r, ('road', 0), 5, .4)) > 5.4: put('walb', m, r, y=round(rel(m, r) + h - .92, 2)); k % 2 and put('bush', m + 2, r + .9, y=round(rel(m, r + 1) + .4, 2))
    strip(put, 'walb', 14640, 14786, -6.4, y=-.05); [put(('olive', 'bush', 'olive', 'th5' if m > 14700 else 'olive')[k % 4], m, -(9.5 + 4 * (k % 2)), y=round(rel(m, -(9.5 + 4 * (k % 2))) - .1, 2)) for k, m in enumerate(range(14646, 14784, 12))]
    strip(put, 'walb', 16008, 16270, -6.4, y=-.05); [put('olive' if k % 3 else 'bush', m, -(9 + 5 * (k % 2)), y=round(rel(m, -(9 + 5 * (k % 2))) - .1, 2)) for k, m in enumerate(range(16016, 16266, 13))]
    strip(put, 'bal', 16012, 16180, 5.9, y=.02); strip(put, 'bal', 16260, 16500, 5.9, y=.02); n['down'] += cascades(put, 16030, 16480, 204, r0=8.0, rows=2, sd=1)
    for a, b, r in ((7440, 9000, 84), (10000, 11680, 84), (17800, 19280, 80)):
        for k, m in enumerate(range(a, b, 44)): put('slp1' if k % 2 else 'slp2', m, -r, y=round(rel(m, -78) + 1.0, 2), face='away')
    # behind the street on the land side: more roofs
    R = random.Random(5); k = 0
    for a, b, kind in RIGHT:
        for r in (21, 34, 50):
            m = a + R.uniform(0, 8)
            while m < b:
                q = R.choice(['th1', 'th3', 'th5', 'cp3', 'th2', 'st1']); w, d = SIZE[q]; f = R.choice(['road', 'along', 'back']); g = foot(m, r, (f, 0), w, d)
                if R.random() < .8 and ROAD.distance(g) > 13 and not T.hit(g, 1): put(q, m, r, y=round(max(rel(m, r) + .2, -7.5), 2), face=f); T.add(g); k += 1
                m += R.uniform(11, 19)
    n['behind'] = k; print('  towns', n)
    S['mountainRoad']['guardwalls'] = [q for q in S['mountainRoad']['guardwalls']]


VILLAGES = [(4200, 700, 'vil2'), (5200, 900, 'vil1'), (6000, 1300, 'vil2'), (6900, 1000, 'vil3'), (8200, 900, 'vil1'), (9200, 1300, 'vil2'), (10400, 900, 'vil3'), (11800, 700, 'vil2'), (12600, 900, 'vil1'), (13600, 1100, 'vil2'), (17900, 500, 'vil1'), (18800, 600, 'vil2')]

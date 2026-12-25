"""Between the towns: basket vines behind black dry-stone walls (km 4.2-7.4), Skaros rock, the bare black rim (11.8-14.6), the red gorge with its cave houses (14.6-17.4), far villages; and the end of the ride at Oia's windmills."""
import math, random
from . import way as W
from .towns import T, VILLAGES, foot, rel, strip, grade, SIZE as TS
from .isle import SIZE as IS
from .wall import cuts
from .ground import MILLS, E_, F_, ll
SAIL = 7.0


def mill(I, la, lo, y, wind, k=1.25, dark=''):
    """a windmill with its wheel turning into the wind (degrees it faces)"""
    a = math.radians(wind); m = 19560
    I('myl' + dark, m, 0, at=(la, lo), head=wind, yy=y, scale=k, foot=False); d = 4.55 * k; I('mylsail' + dark, m, 0, at=(la + math.cos(a) * d / W.R, lo + math.sin(a) * d / W.KX), head=wind, yy=y + SAIL * k, scale=k, spin={'rpm': 2.6, 'up': 0}, foot=False)


def dig(S, put, strip, I):
    """km 5.44-6.04, right: a Bronze Age town dug out of the ash, 2.3 m under the road (dig.py)"""
    a, b = 5442, 6038; R = random.Random(41)
    strip(put, 'dedge', a, b, 5.6, y=.0); strip(put, 'dfl', a, b, 8.9, y=0); strip(put, 'ashr', a, b, 9.1, face='away', y=0); strip(put, 'ashw', a, b, 35.2, y=0); strip(put, 'drail', a, b, 7.25, y=-.05)
    for r in range(11, 38, 5): put('ashr', a + 1, r, face='along', y=0); put('ashr', b - 1, r, face='back', y=0)
    S.setdefault('sunkLanes', []).append({'fromM': a, 'toM': b, 'side': 'right', 'startM': 7.6, 'pitM': 3.4})
    court = [(5578, 5624), (5690, 5768), (5872, 5908)]; skip = lambda m, w=5: any(p - w < m < q + w for p, q in court); low = ['dw2', 'dw4', 'dw5', 'dw4', 'dw1']; high = ['dw3', 'dw1', 'dw6', 'dw5', 'dw3', 'dw2']; k = 0
    for m in range(5450, 6034, 9):
        if not skip(m):
            k += 1
            if k % 4: put(low[k % 5], m, 9.6, y=0)
            else: put('djar', m - 1, 12.5, y=0); put('dtool', m + 2.5, 14.5, y=0)
        if not (5574 < m < 5628 or 5868 < m < 5912): put(high[(m // 9) % 6], m, 21.3, y=0)
        if m % 27 == 0: put('dtool', m, 32, y=0)
    put('dpal', 5601, 21.5, y=0); [put('djar', m, 15.5, y=0) for m in (5584, 5618)]
    for i in range(9): put(('fr1', 'fr2', 'fr3')[i % 3], 5695 + i * 8.5, 15.5, y=0); i % 2 == 0 and put('dcan', 5695 + i * 8.5, 9.8, y=.6)
    [put('djar', m, 13.2, y=0) for m in (5703, 5737, 5762)]; [put(('fr2', 'fr1', 'fr3', 'fr1')[i], 5877 + i * 8.5, 14.5, y=0) for i in range(4)]; [put('dcan', m, 21.5, y=1.2) for m in (5486, 5531, 5657, 5819, 5963, 6008)]
    S['roadKit'].setdefault('bare', []).extend([[m, l, 11] for m in range(5444, 6040, 10) for l in (15, 29)])


def apply(S, api):
    I = api['item']; END = api['END']; R = random.Random(17); C = S['rockCuts']
    def put(q, m, right, face='road', slope=False, **o):
        if slope: o['lean'] = round(grade(m, 6) * ({'road': 1, 'away': -1}[face] * (1 if right >= 0 else -1)), 4)
        I(q, m, right, face=face, **o)
    def free(q, m, r, face='road', near=6.5):
        w, d = IS.get(q) or TS[q]; g = foot(m, r, (face, 0), w, d); from_ = T.hit(g, .3)
        from .towns import ROAD
        if from_ or ROAD.distance(g) < near: return False
        T.add(g); return True
    # ---- the vines
    for a, b, sd in ((3300, 3590, -1), (3850, 4030, 1), (4310, 4540, -1), (4230, 4540, 1), (4680, 4930, -1), (15110, 15200, 1), (17480, 17740, -1), (4680, 4930, 1), (5030, 5432, 1), (6052, 6340, 1), (6490, 7255, 1), (12640, 12980, 1), (14040, 14180, -1)):
        strip(put, 'pez', a, b, sd * 6.6, step=4.9, y=-.35, skip=[(4590, 4610), (5560, 5590), (6900, 6930)])
        for m in range(a + 6, b - 4, 10):
            for k, r in enumerate((9.2, 16.4, 23.6, 31.0)):
                if abs(rel(m, sd * r) - rel(m, sd * (r + 6))) < 2.4 and R.random() < (.95, .9, .75, .5)[k]: I('amp', m, sd * r, scale=1.0, yaw=R.uniform(-4, 4))
    free('oin', 4600, 9.5); I('oin', 4600, 9.5, y=.0); free('oin', 6420, 9.5); I('oin', 6420, 9.5, y=.0); I('alon', 6020, -9.0, y=-.1); I('ch2', 6915, 11, yaw=15, dy=.2)
    for m in (4575, 4625, 6392, 6448, 6890, 6940): I('olive', m, 8.6)
    for m in range(4400, 7360, 170): I('tuna', m + 40, -7.4, dy=-.2)
    # the black mill on the hill, the first of them
    y = W.ele(5400) + rel(5400, 17); la, lo = W.at(5400, 17.5); mill(I, la, lo, y - .6, 300, 1.1)
    y = W.ele(4985) + rel(4985, -16); la, lo = W.at(4985, -16); mill(I, la, lo, y - .8, 60, 1.05); I('ch2', 5110, 9.5, yaw=10, dy=.1); [I('olive', m, r, dy=-.1) for m, r in ((4800, -9), (4840, -9), (4880, 9), (5040, -8.5), (5075, 9), (5150, 9), (5190, -8.6))]
    for m in range(6560, 6790, 19): I('olive', m, -7.6, dy=-.1)
    for a, b in ((11770, 12130), (12250, 12400)): strip(put, 'pez', a, b, 7.2, step=4.9, y=-.35)
    for m in range(11790, 12400, 46): I('olive', m, 11, dy=-.1)
    for k, m in enumerate(range(9616, 9700, 11)): I(('olive', 'bush')[k % 2], m, 7.5 + (k % 3), dy=-.1)
    for m in range(9536, 9600, 12): I('olive', m, 9.5 + (m % 5), dy=-.1); I('bush', m + 6, 7.4, dy=-.1)
    # between the vines: a domed church at 5.85, a hamlet at 6.7, the last gardens of Imerovigli at 11.7
    dig(S, put, strip, I)
    for q, m in (('th5', 6702), ('gt1', 6709), ('st1', 6717), ('yd1', 6726), ('th6', 6736), ('sh4', 6745)): I(q, m, 8.4, y=.05); T.add(foot(m, 8.4, ('road', 0), *TS[q]))
    strip(put, 'walb', 11644, 11770, 7.0, y=0); strip(put, 'walb', 3480, 3566, 7.0, y=-.1); strip(put, 'walb', 3480, 3566, -7.0, y=-.1); strip(put, 'wal', 3834, 3870, 7.0, y=-.1); la, lo = W.at(11712, 17); mill(I, la, lo, W.ele(11712) + rel(11712, 17) - .5, 320, 1.1); I('ch2', 11745, 11, yaw=8, dy=.1)
    # one large thing to every plain stretch: farmsteads in the vines, a second church, a walled garden before the gorge
    for m0, sd, r, L in ((4330, 1, 9.5, ('th5', 'gt1', 'th6', 'yd1')), (4650, -1, 9.5, ('st1', 'th5', 'gt1')), (5240, 1, 10, ('yd1', 'th6', 'th5')), (6190, 1, 9.5, ('th3', 'gt1', 'th5', 'st1')), (12290, 1, 9.5, ('th6', 'gt1', 'th5')), (15225, 1, 9.5, ('th5', 'yd1', 'th6', 'gt1')), (15290, -1, 9.5, ('st1', 'th6', 'gt1')), (15392, 1, 9.0, ('gt1', 'th5', 'yd1')), (15402, -1, 9.0, ('th6', 'st1', 'th5'))):
        m = m0
        for q in L:
            w, d = TS[q]; m += w / 2; g = foot(m, sd * r, ('road', 0), w - .3, d)
            if not T.hit(g, 2) and abs(rel(m, sd * (r + 4))) < 3.4: put(q, m, sd * r, y=round(rel(m, sd * (r + 1)) + .25, 2)); T.add(g)
            m += w / 2 + .05
        strip(put, 'walb', m0 - 12, m0 - 1, sd * 6.9, y=-.05); strip(put, 'walb', m + 1, m + 13, sd * 6.9, y=-.05); [I('olive', q, sd * 9, dy=-.1) for q in (m0 - 8, m + 7)]
    I('ch1', 6330, 11, y=-.2); strip(put, 'pez', 4552, 4678, 6.6, step=4.9, y=-.35); [I('amp', m, r, scale=1.0) for m in range(4556, 4676, 10) for r in (16.4, 23.6) if abs(rel(m, r) - rel(m, r + 6)) < 2.4]
    # ---- pale flagstones along the walls where the ride is past the lava: no ragged gravel there
    for p, q in ((3834, 7262), (11724, 14640), (15105, 15446), (17335, 17745)): [strip(put, 'gut', p, q, sd * 3.46, y=.075) for sd in (-1, 1)]
    for k, q in enumerate([q for q in api['items'] if q['asset'] == 'gut']): q['asset'] = ('gut', 'gut2', 'gut3', 'gut4')[k * 7 % 4]
    # ---- Oia as it is seen from Imerovigli, from the bare rim and before the gorge: a tall white crust on its cliff, mills on its skyline
    from .ground import E_, ll as LL
    far = dict(beyondM=1900, foot=False)
    for k, m in enumerate(range(17800, 19400, 104)): I(('oia1', 'oia2')[k % 2], m, -104, face='away', y=2 + 5 * (k % 3), **far)
    for k, b in enumerate((168, 206)): la, lo = LL(E_[0] + math.sin(math.radians(b)) * 95, E_[1] + math.cos(math.radians(b)) * 95); I(('oia2', 'oia1')[k], 19560, 0, at=(la, lo), head=b, yy=W.ele(W.END) - 6 - 8 * k, **far)
    for m, r, k in ((17960, -62, 3.6), (18420, -60, 4.4), (18800, -62, 4.0), (19330, -60, 4.6)): I('oiam', m, r, face='away', y=10, scale=k, **far)
    # ---- Skaros
    la, lo = W.at(11190, -235); I('skaros', 11190, 0, at=(la, lo), head=W.head(11190) + 180, yy=W.ele(11190) - 1, foot=False)
    # three old mills in a row on the open rim, a shepherds' chapel in the bend beyond the pass
    for m, r in ((12420, 19), (12455, 21), (12490, 19)): la, lo = W.at(m, r); mill(I, la, lo, W.ele(m) + rel(m, r) - .5, 318, 1.15)
    I('ch1', 15215, -13.5, face='back', yaw=-10, y=-4.8); I('arch', 3606, 0, y=0, face='back'); I('ch2', 3830, 9.5, yaw=-10, dy=.2); [I('olive', m, r, dy=-.1) for m, r in ((3420, 9), (3450, -9), (3480, 10), (3520, -9.5), (3560, 9), (3590, -9), (3850, -9), (3890, 9.5), (3930, -9.5), (3980, 9), (15140, 7.5), (15300, -8), (15340, -8.5), (15390, 8.5))]
    # ---- the bare rim: black blocks, one chapel on the edge
    for k, m in enumerate(range(11790, 14640, 34)):
        for sd in (-1, 1):
            v = rel(m, sd * 13)
            if -7 < v < 4 and (12650 < m < 14180 and sd < 0) is False: q = ('lv1', 'lv3', 'lv2', 'tuna', 'lv3')[(k + (sd > 0) * 2) % 5]; r = {'lv2': 15, 'lv1': 11.5}.get(q, 8.8) + R.uniform(0, 5); I(q, m, sd * r, yaw=R.uniform(0, 360), dy=-.4)
    I('ch1', 12180, -11.5, face='back', yaw=6, y=-2.4); strip(put, 'wal', 12150, 12215, -5.6, y=.0); I('ch2', 14420, -13, face='back', y=-1.8); [I('bnch', m, -6.4, y=-.1, face='away') for m in (12228, 14400)]; I('scope', 12236, -6.3, y=0, face='away')
    # ---- the red gorge: walls on both sides, white and painted fronts set in the rock, a chapel, lamps
    C += [cuts(12910, 13250, 'left', 11, seed=27), cuts(13290, 13560, 'left', 15, seed=28), cuts(13600, 13950, 'left', 9, seed=29), cuts(14750, 15090, 'left', 10, seed=31), cuts(15450, 15985, 'left', 14, 8.1, seed=32), cuts(15620, 15990, 'right', 11, 8.1, seed=33), cuts(16290, 16470, 'left', 10, seed=34), cuts(16500, 17330, 'left', 16, 8.1, seed=35), cuts(16520, 17310, 'right', 12, 8.1, seed=36)]
    fronts = ['cv1', 'cv2', 'cv4', 'cv3', 'cv1', 'cv4', 'cv2']; k = 0
    for a, b, sd in ((14790, 15060, -1), (15480, 15960, -1), (15690, 15950, 1), (16310, 16450, -1), (16560, 17290, -1), (16600, 17270, 1)):
        m = a + R.uniform(0, 8)
        while m < b:
            q = 'cvk' if (sd, k) in ((-1, 3), (1, 17)) else fronts[k % 7]; w = IS[q][0]; r = 7.5
            if rel(m, sd * 13) > 4: put(q, m, sd * r, y=.1); k += 1; m += w + R.choice((.4, .6, .8, 5, 10))
            else: m += 6
        for m in range(int(a), int(b), 26): I('lamp', m + (sd > 0) * 13, sd * 4.9, y=.0)
    for k, m in enumerate(range(15650, 17300, 23)): (15960 < m < 16540) or I(('potw', 'potb', 'bush', 'tuna')[k % 4], m, (5.6, -5.6)[k % 2], y=.0)
    # between its two halves the land opens to the open sea: a terrace with a café
    strip(put, 'bal', 16180, 16260, 5.6, y=.02); [I('tables', m, -9, y=.1) for m in (16196, 16214, 16232)]; I('oin', 16220, -12.5, y=.1); [I('olive', m, -8.4) for m in (16172, 16268)]
    for m in range(14760, 17500, 90): I('tuna', m, 7.8 if rel(m, 10) < 3 else -7.8, dy=-.2)
    # ---- far villages on the slopes to the open sea
    for m, r, q in VILLAGES: I(q, m, r, face='away', yaw=R.uniform(-40, 40), foot=False)
    # ---- the finish: windmills on their knolls against the sun, white houses stepping down below them
    for i, (p, b, dist, wide, dy) in enumerate(MILLS): la, lo = ll(p[0] + math.sin(math.radians(b)) * dist, p[1] + math.cos(math.radians(b)) * dist); mill(I, la, lo, W.ele(W.END) + dy - .3, (320, 335, 300)[i], (1.35, 1.2, 1.3)[i], 'd')
    # Oia below the finish: terraces and domes between the mills and all round, none higher than the sun's line
    from .towns import KD, ROAD, KX, KY
    from shapely.geometry import Polygon
    from .way import near
    import json, os
    H = json.load(open(os.path.join(os.path.dirname(__file__), 'oia.json'))); n = 0
    def ground(x, y): i, j = int(round((x - H['x0']) / 5)), int(round((y - H['y0']) / 5)); return H['h'][min(max(j, 0), len(H['h']) - 1)][min(max(i, 0), len(H['h'][0]) - 1)]
    top = W.ele(W.END); knolls = [(p[0] + math.sin(math.radians(b)) * d, p[1] + math.cos(math.radians(b)) * d) for p, b, d, _, _ in MILLS]
    for ring in range(8):
        for b in range(140, 336, 8):
            d = 15 + ring * 13 + R.uniform(-2, 2); a = math.radians(b + (ring % 2) * 4.5); c = E_ if b < 285 else (E_ + F_) / 2; x, y = c[0] + math.sin(a) * d, c[1] + math.cos(a) * d; q = 'ch1' if (ring, b) in ((1, 213), (2, 312)) else R.choice(KD); w, dd = TS[q]; f = math.degrees(a) + R.uniform(-8, 8); fa = math.radians(f); fx, fy = math.sin(fa), math.cos(fa); la, lo = ll(x, y)
            g0 = ground(x + fx * 4, y + fy * 4); g = Polygon([((lo - 0) * KX + (fy * u + fx * v), la * KY + (-fx * u + fy * v)) for u, v in ((-w / 2, 0), (w / 2, 0), (w / 2, dd * .9), (-w / 2, dd * .9))])
            if g0 < 20 or ROAD.distance(g) < 7.5 or T.hit(g, 16) or any(math.hypot(x + fx * 6 - u, y + fy * 6 - v) < 9 for u, v in knolls): continue
            y_ = min(g0 + 2.2, top - 1.0 - .10 * d) - (4.6 if q == 'ch1' else 0); T.add(g); n += 1; I(q, 19560, 0, at=(la, lo), head=f, yy=round(y_, 2), foot=False)
    # up both mill hills: houses in rings, looking out, to just under the mills' feet
    for u, v in knolls:
        for d in (10, 18, 26, 34):
            for b in range(0, 360, 12 if d > 20 else 20):
                a = math.radians(b + d); x, y = u + math.sin(a) * d, v + math.cos(a) * d; q = R.choice(KD); w, dd = TS[q]; fx, fy = math.sin(a), math.cos(a); la, lo = ll(x, y); g0 = ground(x, y); g = Polygon([(lo * KX + (fy * s + fx * t), la * KY + (-fx * s + fy * t)) for s, t in ((-w / 2, 0), (w / 2, 0), (w / 2, dd * .9), (-w / 2, dd * .9))])
                if g0 < 20 or ROAD.distance(g) < 7.5 or T.hit(g, 9): continue
                T.add(g); n += 1; I(q, 19560, 0, at=(la, lo), head=math.degrees(a), yy=round(min(g0 + 1.4, ground(u, v) - .6), 2), foot=False)
    print('  Oia round the finish', n)

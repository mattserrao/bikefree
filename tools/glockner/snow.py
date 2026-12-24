"""The snow: rags beside the road from km 15.2, knee-high at 16, over the rider from 17.4, seven metres at 18.7–19.5; open where there is something to see (js/world/toolbox/roadside/snow-walls.js)."""
import math
from . import way

# metre: (uphill side, valley side) in metres
HIGH = [(15180, 0, 0), (15200, .8, 0), (15230, .9, .4), (15255, .3, .6), (15280, 0, 0), (15330, 0, 0), (15350, .6, .7), (15380, 0, 0), (15430, 0, 0), (15450, .8, 0), (15490, .7, 0), (15515, 0, 0), (15570, 0, 0), (15590, .5, .6), (15640, .9, .5), (15670, 0, .2), (15710, 0, 0), (15735, 1.0, .5), (15800, 1.1, .4), (15835, .3, 0), (15880, 1.1, .5), (15940, .8, .7), (16000, 1.3, .6), (16150, 1.6, .7), (16300, 1.9, .9), (16370, 1.6, .8), (16400, .9, .9), (16440, 1.2, .9), (16560, .8, .6), (16620, 1.6, 1.0), (16700, 2.7, 1.6), (16800, 2.6, 1.2), (16850, 1.6, .7), (16920, 2.2, .8), (17020, 2.0, .9), (17070, 1.0, .5), (17210, 1.0, .5), (17260, 1.8, 1.0), (17330, 2.4, 1.6),
        (17420, 3.6, 2.6), (17600, 4.6, 3.4), (17800, 5.2, 3.9), (17980, 5.2, 3.6), (18090, 4.0, 1.8), (18160, 3.0, 1.2), (18330, 2.8, 1.1), (18420, 3.6, 2.6), (18540, 5.2, 4.2), (18680, 6.6, 5.6), (18900, 7.0, 6.0), (19010, 7.0, 6.2), (19100, 6.8, 5.8), (19190, 6.6, 5.6), (19330, 6.8, 5.6), (19420, 6.2, 4.6), (19480, 4.6, 2.4), (19530, 1.3, .7), (19700, .9, .7), (19750, 1.1, .8), (19810, 1.4, .8), (19850, .9, .7), (20040, .9, .6), (20100, 1.2, .7), (20170, 2.4, .9), (20330, 3.0, .9), (20440, 2.2, .8), (20520, 1.6, .8), (20600, 2.2, .7), (20800, 2.0, .6), (20900, .9, .4), (20960, 0, 0)]
CROWD = [(17035, 17215, 8.6), (19790, 20060, 8.8), (20570, 20960, 8.6)]      # behind the crowds the snow stands further back
FROM, STEP = 15180, 10


def lerp(m, k):
    for a, b in zip(HIGH, HIGH[1:]):
        if a[0] <= m <= b[0]: u = (m - a[0]) / (b[0] - a[0]); return a[k] * (1 - u) + b[k] * u
    return 0


NICHES = [(16410, 'left', 19, 14.5), (16852, 'right', 19, 15.5), (17292, 'left', 19, 14), (18984, 'right', 9, 7.6), (19168, 'left', 21, 14.5), (19532, 'left', 24, 13), (16960, 'left', 7, 6.2)]      # where something stands in front of the snow: (metre, side, half as long, how far back the wall steps)


def foot(m, side):
    d = 4.75
    for a, b, l in CROWD: k = max(0, min(1, (m - a + 40) / 40, (b + 40 - m) / 40)); d = max(d, 4.75 + (l - 4.75) * k)
    for q, sd, half, l in NICHES:
        if sd == side: k = max(0, min(1, (half + 12 - abs(m - q)) / 12)); d = max(d, 4.75 + (l - 4.75) * k * k * (3 - 2 * k))
    return d


def apply(S, api):
    L, R, fl, fr = [], [], [], []
    for m in range(FROM, HIGH[-1][0] + 1, STEP):
        s = sum(way.beside(m + q, 14) - way.beside(m + q, -14) for q in (-20, 0, 20)) / 3; w = max(0, min(1, .5 + s / 5)); up, dn = lerp(m, 1), lerp(m, 2); R.append(round(10 * (dn + (up - dn) * w))); L.append(round(10 * (up + (dn - up) * w))); fl.append(round(10 * foot(m, 'left'))); fr.append(round(10 * foot(m, 'right')))
    S['mountainRoad']['snowWalls'] = {'fromM': FROM, 'stepM': STEP, 'left': L, 'right': R, 'latL': fl, 'latR': fr, 'backM': 12, 'ragsToM': 15960, 'seed': 5}
    S['place'] = [p for p in S['place'] if p['asset'] != 'al_snokant']
    S['mountainRoad'].pop('snowbanks', None)
    S['snowLineM'] = 2070      # (last winter's snow lies closed from about 2,150 m, in patches from 1,950)
    tall = lambda m, right: (R if right else L)[max(0, min(len(L) - 1, round((m - FROM) / STEP)))] if FROM <= m <= HIGH[-1][0] else 0
    from .ferleiten import pin
    P = S['place']; high = lambda m, r: tall(m, r) / 10; out = lambda m, r: (1 if r else -1) * foot(m, 'right' if r else 'left')
    for m in range(17440, 19470, 45):      # stakes along the crest: how high it is, one sees by them
        r = way.uphill(m) == 'right'
        if high(m, r) > 2.5: P.append(pin('gk_stange', m, out(m, r) + (1.5 if r else -1.5), 0, high(m, r) * .97))
    r = way.uphill(17655) == 'right'; a = -way.head(17655) + (90 if r else -90); P += [pin('gk_loch', 17655, out(17655, r) - (.12 if r else -.12), a, 2.2, scale=1.5), pin('al_marmot', 17655, out(17655, r) + (.10 if r else -.10), a, 1.9, scale=1.25)]
    S.setdefault('roadsidePeople', [])
    for m in (18592, 18606): r = way.uphill(m) == 'right'; S['roadsidePeople'].append({'atM': m, 'side': 'right' if r else 'left', 'lat': 6.6, 'count': 2, 'pose': 'cheer', 'face': 'road', 'roadYM': round(high(m, r) * .99 + .2, 2)})      # (up on the edge, waving)
    # no stone parapet inside the snow
    G = []
    for q in S['mountainRoad']['guardwalls']:
        if q['toM'] <= 16350: G.append(q); continue
        if q['fromM'] < 16000: G.append({**q, 'toM': 16000}); q = {**q, 'fromM': 16000}
        run = None
        for m in range(q['fromM'], q['toM'] + 1, 10):
            low = max(tall(m, True), tall(m, False)) < 15 and min(tall(m, True), tall(m, False)) < 6
            if low and run is None: run = m
            if run is not None and (not low or m >= q['toM'] - 9):
                if m - run > 30: G.append({**q, 'fromM': run, 'toM': m})
                run = None
    S['mountainRoad']['guardwalls'] = G
    if isinstance(S['mountainRoad'].get('chevrons'), dict): S['mountainRoad']['chevrons']['toM'] = 15300      # (their posts would stand in the snow; the bends have their number stones)
    S['verge']['poles'] = [{'fromM': 13900, 'toM': 15900, 'spacingM': 40}]

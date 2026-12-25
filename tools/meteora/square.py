"""The square on the bend past the line: the town's middle, open to the road for the last three hundred metres and for every lap; over its roofs, straight ahead, a monastery on its tower (towers.py 'Over the square')."""
import math
from meteora import put_ll, houses, WIDE, MONTH, SQUARE


def apply(S, api):
    W, END = api['W'], api['END']; cx, cy = W.pos(*SQUARE); h0 = W.head(10); y = round(W.ele(SQUARE[0]) + .02, 2)
    at = lambda deg, r: W.ll(cx + math.sin(math.radians(deg)) * r, cy + math.cos(math.radians(deg)) * r)      # (a compass way and metres from the middle)
    # houses all round but toward the road, each looking in; a lane left open beside the clock
    deg, i = h0 - 14, 0; order = (4, 6, 2, 5, 0, 7, 1, 5, 3, 0, 2, 6)
    while deg < h0 + 122:
        k = order[i % len(order)]; w = WIDE[k] + .5; st = math.degrees(w / 27); mid = deg + st / 2; la, lo = at(mid, 27); r, m, sd, _ = W.near(la, lo)
        if float(r) > 11 and i not in (4,): put_ll(S, f'spiti{k}', la, lo, mid + 180, y=y, foot=False)
        deg += st; i += 1
    # the fountain near the corner, where the finish looks; stalls in a ring about it, tables under the planes, all of it close to the road
    c = math.radians(h0 + 205); fx, fy = cx + math.sin(c) * 15, cy + math.cos(c) * 15; F = lambda deg, r: W.ll(fx + math.sin(math.radians(deg)) * r, fy + math.cos(math.radians(deg)) * r); far = lambda la, lo: float(W.near(la, lo)[0])
    put_ll(S, 'syntrivani', *F(0, 0), 0, y=y, scale=1.6); put_ll(S, 'gata', *F(h0 + 200, 5.35), h0 + 200, y=round(y + 1.47, 2), scale=1.5)
    q = S.setdefault('roadsidePeople', []); alt = W.ele(SQUARE[0]) + .02
    def folk(la, lo, face, n, pose, wide=5): q.append({'at': [round(float(la), 7), round(float(lo), 7)], 'yM': round(alt, 2), 'faceDeg': round(face % 360, 1), 'lat': [0, 2.4], 'alongM': wide, 'count': n, 'pose': pose, 'face': 'around', 'look': MONTH, 'cap': 90})
    for i, d in enumerate(range(-70, 140, 19)):
        if far(*F(h0 + d, 14)) > 10: put_ll(S, f'pagkos{i % 4}', *F(h0 + d, 14), h0 + d + 180, y=y)
        if i % 2 == 0 and far(*F(h0 + d, 11)) > 9: folk(*F(h0 + d, 10.5), h0 + d, 7, 'talk')
    for i, d in enumerate((-40, 20, 80, 140, 200, 260)): far(*F(h0 + d, 8)) > 9 and (put_ll(S, 'pagkaki', *F(h0 + d, 8), h0 + d, y=y) if i % 2 else folk(*F(h0 + d, 7.2), h0 + d, 4, 'mixed', 3))
    for m, r in ((56, 13), (62, 17), (68, 13), (74, 17.5), (80, 13.5), (86, 18), (64, 22), (78, 23), (92, 13.5)): put_ll(S, 'kafe', *W.at(m, r), h0 + m * 7, y=y)
    for m, r in ((60, 15), (73, 15), (84, 15.5)): folk(*W.at(m, r), W.head(m) + 90, 6, 'talk', 6)
    put_ll(S, 'periptero', *W.at(47, 12.5), W.head(47) - 90, y=y); put_ll(S, 'roloi', *at(h0 + 30, 19), h0 + 210, y=y)
    for m, r in ((40, 9), (58, 9), (76, 9), (94, 9)): put_ll(S, 'fanari', *W.at(m, r), 0, y=y)
    for i, (d, r) in enumerate(((-62, 12), (-44, 17), (-78, 18), (-58, 23), (20, 4), (70, 6), (-20, 5))): put_ll(S, ('kafe', 'pagkos1', 'kafe', 'pagkos3', 'kafe', 'pagkos0', 'pagkos2')[i], *at(h0 + d, r), h0 + d + 180, y=y)
    for d, r, n in ((-52, 14, 7), (-70, 15, 6), (40, 5, 6), (-10, 8, 6)): folk(*at(h0 + d, r), h0 + d, n, 'talk')
    for i, (m, r) in enumerate(((84, 34), (92, 38), (80, 42), (90, 46), (100, 42), (74, 36))): put_ll(S, ('kafe', 'pagkos2', 'kafe', 'pagkaki', 'kafe', 'pagkos1')[i], *W.at(m, r), W.head(m) + 90 + i * 40, y=y)
    for m, r, n in ((86, 38, 7), (80, 36, 6), (95, 44, 6)): folk(*W.at(m, r), W.head(m) + 90, n, 'talk')
    for m, r in ((88, 31), (98, 47)): put_ll(S, 'fanari', *W.at(m, r), 0, y=y)
    # before the lap's finish view: what lies between the camera and the houses
    x0, y0 = W.pos(76); V = lambda deg, r: W.ll(x0 + math.sin(math.radians(deg)) * r, y0 + math.cos(math.radians(deg)) * r)
    for i, (d, r) in enumerate(((34, 47), (44, 44), (53, 47), (40, 56), (50, 57), (60, 53), (30, 55))): put_ll(S, ('pagkos0', 'kafe', 'pagkos1', 'kafe', 'pagkos2', 'kafe', 'kafe')[i], *V(d, r), d + 180, y=y)
    for d, r, n in ((38, 42, 7), (49, 42, 8), (57, 45, 6), (45, 51, 7)): folk(*V(d, r), d, n, 'talk')
    for d, r in ((47, 49), (36, 60), (58, 58)): put_ll(S, 'fanari', *V(d, r), 0, y=y)
    for d, r in ((-60, 21), (0, 22), (60, 20), (110, 20)): put_ll(S, 'fanari', *at(h0 + d, r), 0, y=y)
    for m, r in ((108, 31),): put_ll(S, 'platanos', *W.at(m, r), 0, y=y)
    la, lo = W.ll(cx, cy); S['place'].append({'asset': 'mt_squarepaving', 'lat': round(float(la), 7), 'lon': round(float(lo), 7), 'rot': 0, 'pinned': True, 'overRoad': True, 'yAbs': round(y - .02, 2), 'clearM': 58, 'scale': 1})
    S['treeRows'] = [t for t in S['treeRows'] if not (t['fromM'] >= 12300 or t['fromM'] < 700)] + [{'fromM': 108, 'toM': 110, 'lateralM': 31, 'everyM': 40, 'side': 'right', 'species': ['platane1'], 'gap': 0, 'scale': 0.85}, {'fromM': 101, 'toM': 103, 'lateralM': 14, 'everyM': 40, 'side': 'left', 'species': ['platane1'], 'gap': 0, 'scale': 0.8}, {'fromM': 58, 'toM': 60, 'lateralM': 13, 'everyM': 40, 'side': 'left', 'species': ['platane1'], 'gap': 0, 'scale': 0.75}, {'fromM': 80, 'toM': 82, 'lateralM': 13, 'everyM': 40, 'side': 'left', 'species': ['platane1'], 'gap': 0, 'scale': 0.75}]
    houses(S, W, 74, 102, 'left', lat=24, seed=31, gap=(1, 4)); folk(*W.at(70, -11), W.head(70) - 90, 6, 'talk')
    S['roadKit']['bare'] = S['roadKit'].get('bare', []) + [[SQUARE[0], SQUARE[1], 60]]
    S['finishView'] = {**S['finishView'], 'bearingDeg': round((h0 - 4) % 360), 'side': 'left', 'coastM': 24, 'pushM': 16, 'liftM': 5, 'pitchDeg': 9, 'viewDeg': 100, 'arcM': 6, 'arcUpM': 3, 'lap': {'coastM': 16, 'pushM': -9, 'liftM': 6.5, 'bearingDeg': 58, 'pitchDeg': 5, 'viewDeg': 100}}

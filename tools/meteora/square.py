"""The square on the bend past the line: the town's middle, open to the road for the last three hundred metres and for every lap; over its roofs, straight ahead, a monastery on its tower (towers.py 'Over the square')."""
import math
from meteora import put_ll, WIDE, MONTH, SQUARE


def apply(S, api):
    W, END = api['W'], api['END']; cx, cy = W.pos(*SQUARE); h0 = W.head(10); y = round(W.ele(SQUARE[0]) + .02, 2)
    at = lambda deg, r: W.ll(cx + math.sin(math.radians(deg)) * r, cy + math.cos(math.radians(deg)) * r)      # (a compass way and metres from the middle)
    # houses all round but toward the road, each looking in; a lane left open beside the clock
    deg, i = h0 - 58, 0; order = (4, 6, 2, 5, 0, 7, 1, 5, 3, 0, 2, 6)
    while deg < h0 + 122:
        k = order[i % len(order)]; w = WIDE[k] + .5; st = math.degrees(w / 27); mid = deg + st / 2; la, lo = at(mid, 27); r, m, sd, _ = W.near(la, lo)
        if float(r) > 11 and i not in (4,): put_ll(S, f'spiti{k}', la, lo, mid + 180, y=y, foot=False)
        deg += st; i += 1
    put_ll(S, 'syntrivani', *at(h0 - 5, 4), 0, y=y, scale=1.5)
    fx, fy = cx + math.sin(math.radians(h0 - 5)) * 4, cy + math.cos(math.radians(h0 - 5)) * 4; a = math.radians(h0 + 215); put_ll(S, 'gata', *W.ll(fx + math.sin(a) * 5.0, fy + math.cos(a) * 5.0), h0 + 215, y=round(y + 1.38, 2), scale=1.5)
    put_ll(S, 'roloi', *at(h0 + 40, 24), h0 + 218, y=y); put_ll(S, 'platanos', *at(h0 + 62, 15), 0, y=y); put_ll(S, 'periptero', *at(h0 + 118, 17), h0 + 270, y=y)
    for d, r, k in ((-46, 16, 0), (-31, 16.5, 1), (-16, 17, 2), (-1, 17, 3), (14, 17, 0), (170, 17, 1), (184, 17.5, 2)): put_ll(S, f'pagkos{k}', *at(h0 + d, r), h0 + d + 180, y=y)
    for d, r in ((66, 20), (78, 21), (90, 20.5), (102, 20), (72, 15), (86, 14.5)): put_ll(S, 'kafe', *at(h0 + d, r), h0 + d * 1.7, y=y)
    for d, r in ((-60, 12), (20, 13), (150, 10), (110, 22), (-72, 20)): put_ll(S, 'fanari', *at(h0 + d, r), 0, y=y)
    for d, r in ((170, 7), (30, 9), (-60, 8)): put_ll(S, 'pagkaki', *at(h0 + d, r), h0 + d, y=y)
    q = S.setdefault('roadsidePeople', []); alt = W.ele(SQUARE[0]) + .02
    for d, r, n, pose in ((-38, 13, 8, 'talk'), (-20, 13.5, 8, 'talk'), (4, 13.5, 8, 'talk'), (176, 13, 6, 'talk'), (-5, 9.5, 5, 'mixed'), (84, 17.5, 6, 'talk'), (62, 10.5, 4, 'talk'), (120, 13, 4, 'talk')): la, lo = at(h0 + d, r); q.append({'at': [round(float(la), 7), round(float(lo), 7)], 'yM': round(alt, 2), 'faceDeg': round((h0 + d) % 360, 1), 'lat': [0, 2.2], 'alongM': 5, 'count': n, 'pose': pose, 'face': 'around', 'look': MONTH, 'cap': 60})
    la, lo = W.ll(cx, cy); S['place'].append({'asset': 'mt_squarepaving', 'lat': round(float(la), 7), 'lon': round(float(lo), 7), 'rot': 0, 'pinned': True, 'overRoad': True, 'yAbs': round(y - .02, 2), 'clearM': 46, 'scale': 1})
    S['treeRows'] = [t for t in S['treeRows'] if not (t['fromM'] >= 12300 or t['fromM'] < 700)] + [{'fromM': 36, 'toM': 38, 'lateralM': 53, 'everyM': 40, 'side': 'right', 'species': ['platane0'], 'gap': 0, 'scale': 1.05}]
    S['finishView'] = {**S['finishView'], 'bearingDeg': round((h0 - 4) % 360), 'side': 'left', 'coastM': 24, 'pushM': 6, 'liftM': 5.5, 'pitchDeg': 9, 'viewDeg': 100, 'arcM': 7, 'arcUpM': 4, 'lap': {'pushM': -58, 'liftM': 7}}

#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's block of tools/sights/glances.json (then rebuild the scene).      python3 tools/ninhbinh/looks.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ninhbinh import plan, way as W
# name, from, to (plan), place (x, y) or (metre, right), height over the ground there, turn at most, the rest
A, B = plan.CAVE
LOOKS = [
    ('He rows with his feet', 3452, 3508, (3516, -11.4), .4, 40, dict(wideDeg=-16, riseM=1, easeM=24)),
    ('The three great towers', 2960, 3190, (-3000, 3300), 60, 18, dict(wideDeg=-6, easeM=60)),
    ('Towers in the water', 4020, 4230, (4330, 170), 26, 34, dict(wideDeg=4, easeM=60)),
    ('Planting rice', 5000, 5052, (5072, -18), 1, 30, dict(wideDeg=-8, easeM=30)),
    ('Boats in the cave', A + 150, A + 260, (A + 290, -15), 3, 30, dict(wideDeg=4, riseM=1.4, easeM=40)),
    ('Out into the sun', B - 34, B + 40, (B + 130, 6), 16, 14, dict(wideDeg=6, easeM=40)),
    ('The lake temple', 6990, 7280, plan.TEMPLE, 9, 46, dict(wideDeg=-6, easeM=70)),
    ('A pavilion in the lake', 8110, 8200, (8240, -58), 4, 34, dict(wideDeg=-8, easeM=40)),
    ('The kings’ temple', plan.HOA - 190, plan.HOA - 84, (plan.HOA, -44), 9, 24, dict(wideDeg=-6, easeM=40)),
    ('Lotus pickers', 13070, 13106, (13122, -17), 1, 30, dict(wideDeg=-6, easeM=26)),
    ('Asleep on a buffalo', 14116, 14160, (14178, 11.5), 1.5, 26, dict(wideDeg=-14, easeM=26)),
    ('The dragon’s ridge', 16330, 16470, plan.DRAGON, 24, 26, dict(wideDeg=-14, easeM=60)),
    ('The stone dragon', plan.TOP - 330, plan.TOP - 24, plan.DRAGON, 14, 24, dict(wideDeg=-12, easeM=60)),
    ('Under the dragon', plan.TOP - 20, plan.TOP + 96, plan.DRAGON, 18, 5, dict(wideDeg=9, backM=2, easeM=30)),
    ('The whole valley', plan.TOP + 165, plan.CREST[1] - 20, (-150, 2050), 0, 74, dict(wideDeg=10, riseM=6, downDeg=3, easeM=60)),
    ('Ducks to the water', 20664, 20704, (20718, 8.4), .8, 26, dict(wideDeg=-14, easeM=26)),
]


def block():
    out = []
    for n, a, b, t, top, most, o in LOOKS: x, y = t if abs(t[1]) > 400 else plan.at(*t); la, lo = W.place(float(x), float(y)); out.append({'name': n, 'fromM': round(W.m(a)), 'toM': round(W.m(b)), 'lat': round(la, 6), 'lon': round(lo, 6), 'topM': top, 'maxDeg': most, **o})
    return out


if __name__ == '__main__':
    p = os.path.join(W.HERE, '../sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "ninhbinh": ' + json.dumps(block(), ensure_ascii=False, indent=1).replace('\n', '\n ')
    if '"ninhbinh"' in t: a = t.index(' "ninhbinh"'); b = t.index('\n ]', a) + 3; t = t[:a] + new + t[b:]
    else: a = t.index('{\n') + 2; t = t[:a] + new + ',\n' + t[a:]
    json.loads(t); open(p, 'w', encoding='utf8').write(t); print(len(LOOKS), 'turns')

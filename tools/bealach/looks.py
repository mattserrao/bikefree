#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json (python3 tools/bealach/looks.py, then the scene script)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bealach import way
P = way.latlon
SKYE, BEND = P(-14090, -300), way.at(9820)
# name, from, to, place, its height over the ground there, turn at most, the rest
LOOKS = [
    ('Loch Coire nan Arr', 4850, 4975, P(3700, 620), 30, 40, dict(backM=6, liftM=5, downDeg=6, wideDeg=6, easeM=60)),
    ('Down into the corrie', 7820, 7990, way.at(7600, -200), 0, 40, dict(backM=6, liftM=6, downDeg=10, wideDeg=8, easeM=70)),
    ('The hairpins', 8830, 9120, way.at(9800), 10, 26, dict(backM=6, liftM=4.0, downDeg=5, wideDeg=-6, easeM=90)),
    ('Down over the bends', 10226, 10322, way.at(9060), 0, 170, dict(backM=3, liftM=30, downDeg=7, wideDeg=4, easeM=46)),
    ('Skye from the pass', 11000, 11170, SKYE, 900, 100, dict(backM=5.5, liftM=3.4, downDeg=3.5, wideDeg=-10, easeM=70)),
    ('The deer and Skye', 13030, 13330, SKYE, 900, 34, dict(backM=4, liftM=2.5, downDeg=1, wideDeg=-8, easeM=90)),
    ('A tarn and Skye', 13700, 13880, P(-1910, -1165), 0, 60, dict(backM=6, liftM=7.5, downDeg=5, wideDeg=8, easeM=70)),
    ('The standing stones', 14480, 14600, way.at(14640, -24), 3, 40, dict(backM=5, liftM=2.6, downDeg=1, wideDeg=2, easeM=60)),
    ('Skye over the bay', 17080, 17330, SKYE, 900, 34, dict(backM=4, liftM=3, downDeg=0, wideDeg=-8, easeM=80)),
]

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = [{'name': n, 'fromM': a, 'toM': b, 'lat': round(float(q[0]), 6), 'lon': round(float(q[1]), 6), 'topM': top, 'maxDeg': deg, **more} for n, a, b, q, top, deg, more in LOOKS]
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); block = ' "bealach": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ') + ',\n'
    if '"bealach": [' in raw: a = raw.index(' "bealach": ['); raw = raw[:a] + raw[raw.index('\n ],', a) + 4:].lstrip('\n')
    a = raw.index('{\n') + 2; raw = raw[:a] + block + raw[a:]; assert json.loads(raw)['bealach'] == out; open(p, 'w').write(raw)

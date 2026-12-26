#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json (python3 tools/haivan/looks.py, then tools/nextregions_scenes.py haivan). A target is a place on the plan (metres) or beside the road (metre, lat)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from haivan import way
LOOKS = [
    ('The boats of Lăng Cô', 330, 420, ('road', 470, 60), 2, 30, dict(backM=2, liftM=1.6, riseM=0, downDeg=2, wideDeg=2, easeM=44)),
    ('Lăng Cô', 3400, 3500, ('plan', -2700, -5600), 0, 40, dict(backM=4, liftM=4.5, riseM=0, downDeg=4, wideDeg=5, easeM=50)),
    ('The train by the sea', 5985, 6085, ('plan', -10, -3815), 0, 60, dict(backM=3, liftM=9, riseM=0, downDeg=11, wideDeg=-6, easeM=50)),
    ('Lăng Cô from the clouds', 9050, 9170, ('plan', 0, -5000), 0, 52, dict(backM=4, liftM=3.6, riseM=0, downDeg=5, wideDeg=5, easeM=44)),
    ('The northern bay', 11560, 11690, ('plan', 600, -5200), 0, 46, dict(backM=4, liftM=3.2, riseM=0, downDeg=4, wideDeg=5, easeM=50)),
    ('Out into the sun', 12706, 12778, ('plan', 4200, 3600), 0, 62, dict(backM=4, liftM=3.4, riseM=0, downDeg=3, wideDeg=8, easeM=34)),
    ('The bay of Đà Nẵng', 13190, 13380, ('plan', 4400, 3600), 0, 30, dict(backM=5, liftM=3.6, riseM=0, downDeg=4, wideDeg=6, easeM=60)),
    ('The red-legged monkeys', 14766, 14790, ('road', 14801, -6), 2, 30, dict(backM=-1, wideDeg=-18, easeM=22)),
    ('Suối Lương', 16296, 16362, ('road', 16392, 62), 30, 52, dict(backM=2, liftM=0, wideDeg=4, easeM=34)),
    ('Coffee over the bay', 17004, 17034, ('road', 17062, -14), 2, 36, dict(backM=2, liftM=1.2, wideDeg=2, easeM=26)),
    ('The line across the cove', 18150, 18250, ('plan', 3716, 2708), 0, 62, dict(backM=3, liftM=4, riseM=0, downDeg=3, wideDeg=-3, easeM=44)),
    ('Down to the train', 19570, 19650, ('plan', 3173, 3944), 0, 56, dict(backM=3, liftM=8, riseM=0, downDeg=9, wideDeg=-6, easeM=44)),
    ('The basket boat', 24890, 24916, ('road', 24927, -11), 2, 34, dict(backM=-1, wideDeg=-16, easeM=22)),
]


if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = []
    for name, a, b, t, top, deg, more in LOOKS: la, lo = way.latlon(*t[1:]) if t[0] == 'plan' else way.at(*t[1:]); out.append({'name': name, 'fromM': a, 'toM': b, 'lat': la, 'lon': lo, 'topM': top, 'maxDeg': deg, **more})
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); block = ' "haivan": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ') + ',\n'
    if '"haivan": [' in raw: a = raw.index(' "haivan": ['); raw = raw[:a] + raw[raw.index('\n ],', a) + 4:].lstrip('\n')
    a = raw.index('{\n') + 2; raw = raw[:a] + block + raw[a:]; assert json.loads(raw)['haivan'] == out; open(p, 'w').write(raw)

#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json (python3 tools/deathroad/looks.py, then tools/andes_scenes.py deathroad)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from deathroad import way

# name, from, to, (metre, right of the road) looked at, height over the ground there, turn at most, the rest
LOOKS = [
    ('The first drop', 3270, 3390, (3900, 120), 40, 38, dict(backM=2, liftM=2.2, downDeg=9, wideDeg=4, easeM=46)),
    ('The lorry that never came home', 4056, 4096, (4108, 12), -2, 40, dict(backM=1, liftM=.8, downDeg=5, wideDeg=2, easeM=26)),
    ('The ledge across the gulf', 8870, 9010, (9420, 60), 30, 34, dict(backM=3, liftM=2.4, downDeg=8, wideDeg=5, easeM=50)),
    ('Down into the gorge', 12470, 12610, (12640, 260), 0, 58, dict(backM=2, liftM=2.6, downDeg=12, wideDeg=5, easeM=48)),
    ('A roadhouse nobody keeps', 19940, 19984, (20004, 9), 2, 34, dict(backM=1, wideDeg=-6, easeM=24)),
    ('The great wall', 17940, 18090, (18690, 0), 70, 30, dict(backM=3, wideDeg=2, easeM=50)),
    ('San Juan', 18560, 18640, (18672, 0), 40, 16, dict(backM=3, wideDeg=8, easeM=36)),
    ('Behind the water', 18662, 18690, (18690, 240), 60, 62, dict(backM=0, wideDeg=6, easeM=16)),
    ('Above the cloud', 24540, 24720, (24660, 900), 260, 52, dict(backM=3, liftM=1.6, downDeg=3, wideDeg=6, easeM=60)),
    ('The last of the sun', 26020, 26180, (26300, 900), 260, 40, dict(backM=3, wideDeg=6, easeM=60)),
]

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); G = json.load(open(p)); out = []
    for name, a, b, (m, r), top, deg, more in LOOKS: la, lo = way.at(m, r); out.append({'name': name, 'fromM': a, 'toM': b, 'lat': la, 'lon': lo, 'topM': top, 'maxDeg': deg, **more})
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); block = ' "deathroad": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ') + ',\n'
    if '"deathroad": [' in raw: a = raw.index(' "deathroad": ['); raw = raw[:a] + raw[raw.index('\n ],', a) + 4:].lstrip('\n')
    a = raw.index('{\n') + 2; raw = raw[:a] + block + raw[a:]; assert json.loads(raw)['deathroad'] == out; open(p, 'w').write(raw)

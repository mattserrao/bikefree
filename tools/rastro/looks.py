#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's block of tools/sights/glances.json, and no other (python3 tools/rastro/looks.py, then tools/nextregions_scenes.py rastro)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rastro import plan as P, way as W
STACK = W.at(20985); LOW = W.at(19350); MID = W.at(20100)
# name, from, to, place, its height over the ground there, turn at most, the rest
LOOKS = [
    ('The pithead', 636, 676, W.at(700, -27), 12, 36, dict(backM=2, wideDeg=2, easeM=24)), ('São Rafael', 9196, 9236, W.at(9262, -30), 8, 34, dict(backM=2, easeM=26)),
    ('The river', 11560, 11720, W.at(11760, 27), 0, 40, dict(backM=2, liftM=2.6, downDeg=9, wideDeg=4, easeM=44)), ('Under the gate', 13470, 13515, W.at(13562, 0), 13, 14, dict(backM=3, wideDeg=5, easeM=24)),
    ('The last waterfall', 14894, 14934, W.at(P.FALL, -(P.FALL_R + 2)), 17, 62, dict(backM=2.5, wideDeg=6, easeM=28)),
    ('The wall, first', 17225, 17290, STACK, 0, 40, dict(backM=5, liftM=6, wideDeg=-26, downDeg=-12, easeM=36)), ('The whole wall', 17758, 17824, STACK, 0, 70, dict(backM=4, liftM=8, wideDeg=-42, downDeg=-20, easeM=34)),
    ('Down over the first bends', 20585, 20655, LOW, 0, 150, dict(backM=3, liftM=30, downDeg=20, wideDeg=8, easeM=36)), ('The road below', 21985, 22060, MID, 0, 150, dict(backM=3, liftM=34, downDeg=24, wideDeg=8, easeM=36)),
]


def block(): return [{'name': n, 'fromM': a, 'toM': b, 'lat': round(float(p[0]), 7), 'lon': round(float(p[1]), 7), 'topM': top, 'maxDeg': most, **o} for n, a, b, p, top, most, o in LOOKS]


if __name__ == '__main__':
    p = os.path.join(W.ROOT, 'tools/sights/glances.json'); raw = open(p, encoding='utf8').read(); was = {k: v for k, v in json.loads(raw).items() if k != 'rastro'}; text = ' "rastro": ' + json.dumps(block(), indent=1, ensure_ascii=False).replace('\n', '\n ') + ',\n'
    if ' "rastro": [' in raw: a = raw.index(' "rastro": ['); raw = raw[:a] + raw[raw.index('\n ],', a) + 4:].lstrip('\n')
    a = raw.index('{\n') + 2; raw = raw[:a] + text + raw[a:]; now = json.loads(raw); assert now.pop('rastro') == block() and now == was; open(p, 'w', encoding='utf8').write(raw); print(len(block()), 'looks')

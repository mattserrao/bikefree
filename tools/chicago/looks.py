#!/usr/bin/env python3
"""Where the camera turns for the rider: writes Chicago's own block of tools/sights/glances.json and nothing else in it (python3 tools/chicago/looks.py, then tools/midwest_scenes.py chicago). Metres are the ride's. [chicago, 28 Dec 2026]"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chicago import plan, rd
from chicago.scene import HERO
L = lambda n, a, b, p, top, deg, **o: {'name': n, 'fromM': a, 'toM': b, **dict(zip(('lat', 'lon'), (round(float(v), 6) for v in plan.ll(*p)))), 'topM': top, 'maxDeg': deg, 'backM': 5, 'liftM': 2.6, 'wideDeg': 4, 'easeM': 45, **o}
LOOKS = [L('The skyline across the harbour', 260, 640, HERO, 200, 42), L('The pier and its wheel', 3380, 3600, (1113, 774), 60, 40), L('The bass player', 8332, 8368, tuple(rd.off(8379, 6.3)), 2, 16, backM=0, liftM=0, wideDeg=-8, easeM=22), L('The pigeon man', 9280, 9314, tuple(rd.off(9325, -6.2)), 2, 16, backM=0, liftM=0, wideDeg=-8, easeM=22), L('The Starling', 10296, 10352, (-300, -316), 30, 24, backM=2, easeM=26, liftM=.5),
         L('The heron', 12062, 12100, tuple(rd.off(12112, 12)), 5, 17, backM=0, liftM=0, wideDeg=-16, easeM=20), L('The river at sunset', 12126, 12330, (-900, 296), 30, 13), L('The river from the raised bridge', 12650, 12735, (-1800, 274), 20, 42, easeM=30), L('The two towers', 14255, 14400, (-196, 552), 118, 10, backM=9, liftM=.6, wideDeg=14), L('The river by night', 14650, 14745, (-700, 296), 20, 42, easeM=30), L('Buckingham Fountain', 16500, 16800, plan.FOUNTAIN, 26, 84, easeM=34, liftM=3.6, backM=6)]
if __name__ == '__main__':
    p = os.path.join(plan.ROOT, 'tools/sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "chicago": [\n' + ',\n'.join('  ' + json.dumps(q, ensure_ascii=False) for q in LOOKS) + '\n ]'
    t = re.sub(r' "chicago": \[\n.*?\n \]', lambda _: new, t, flags=re.S) if '"chicago"' in t else t.rstrip().removesuffix('}').rstrip() + ',\n' + new + '\n}\n'; json.loads(t); open(p, 'w', encoding='utf8').write(t); print('glances', len(LOOKS))

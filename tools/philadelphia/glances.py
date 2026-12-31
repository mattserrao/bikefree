"""Where the camera sinks, or turns to a sight: this route's own block in tools/sights/glances.json, nothing else touched. python3 -m philadelphia.glances (in tools/), then the scene again [philadelphia, 30 Dec 2026]"""
import json, os
from . import plan
from .rd import off
ll = lambda p: dict(zip(('lat', 'lon'), (round(float(v), 6) for v in plan.ll(p[0], p[1]))))
from .rd import FITZWATER, LOGANOUT, MORRIS, RAMP0, was
LIST = [{'name': 'The market', 'fromM': MORRIS - 10, 'toM': FITZWATER + 40, 'upDeg': 5, 'camM': 1.62, 'backM': .4, 'wideDeg': 4, 'easeM': 70},
        {'name': 'The river', 'fromM': was(4222), 'toM': was(4455), **ll(off(was(4640), 210)), 'maxDeg': 11, 'topM': 6, 'backM': 3, 'liftM': .7, 'wideDeg': 4, 'easeM': 55, 'outM': 45},
        {'name': 'The great bridge', 'fromM': was(4470), 'toM': was(4735), 'upDeg': 8, 'camM': 2.0, 'backM': 2.2, 'wideDeg': 10, 'easeM': 70},
        {'name': 'The freighter', 'fromM': was(5160), 'toM': was(5470), **ll(off(was(5500), 84)), 'maxDeg': 12, 'topM': 14, 'backM': 3, 'liftM': .7, 'wideDeg': 4, 'easeM': 60, 'outM': 50},
        {'name': 'The Parkway', 'fromM': LOGANOUT + 10, 'toM': RAMP0 + 10, 'upDeg': 1.5, 'camM': 1.95, 'backM': 1.6, 'wideDeg': -15, 'easeM': 120}]
if __name__ == '__main__':
    f = os.path.join(plan.ROOT, 'tools/sights/glances.json'); T = open(f).read(); i = T.find('"philadelphia": ['); T = T if i < 0 else T[:T.rfind(',', 0, i)] + T[T.index('\n]', i) + 2:]; k = T.rstrip().rfind('}'); T = T[:k].rstrip() + ',\n"philadelphia": ' + json.dumps(LIST, indent=1, ensure_ascii=False) + '\n}\n'; json.loads(T); open(f, 'w').write(T); print('glances', len(LIST))

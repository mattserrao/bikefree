"""Where the camera sinks, or turns to a sight: this route's own block in tools/sights/glances.json, nothing else touched. python3 -m philadelphia.glances (in tools/), then the scene again [philadelphia, 30 Dec 2026]"""
import json, os
from . import plan
from .rd import FITZWATER, MORRIS
LIST = [{'name': 'The market', 'fromM': MORRIS - 10, 'toM': FITZWATER + 40, 'upDeg': 5, 'camM': 1.62, 'backM': .4, 'wideDeg': 4, 'easeM': 70}]
if __name__ == '__main__':
    f = os.path.join(plan.ROOT, 'tools/sights/glances.json'); T = open(f).read(); i = T.find('"philadelphia": ['); T = T if i < 0 else T[:T.rfind(',', 0, i)] + T[T.index('\n]', i) + 2:]; k = T.rstrip().rfind('}'); T = T[:k].rstrip() + ',\n"philadelphia": ' + json.dumps(LIST, indent=1, ensure_ascii=False) + '\n}\n'; json.loads(T); open(f, 'w').write(T); print('glances', len(LIST))

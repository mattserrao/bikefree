"""Where the camera turns to a sight or looks up: this route's own block in tools/sights/glances.json, nothing else touched.      python3 -m lasvegas.glances (in tools/), then the scene again [lasvegas, 28 Dec 2026]"""
import json, math, os
import numpy as np
from . import plan, rd
from .rd import off
G = tuple(plan.GLOBE)
# name, from, to, place, its height over its foot, how far the camera turns at most, draws back, rises, view wider by
LIST = [('The lantern from Backstage', 640, 1190, G, 160, 11, 1, 0, -4, .46), ('The lantern ahead', 1190, 1428, G, 168, 36, 2.6, -.8, 4, .64), ('The great lantern over the roofs', 1890, 1940, G, 160, 26, 1.5, 0, 4, .5), ('The great lantern, looking back', 2116, 2320, G, 160, 27, 1.6, .3, 10, .5)]
UP = [('Under the towers', 2985, 5165, 9), ('Up to the lights', 5190, 5900, 7)]
def bearing(m, p): a = rd.way(m); v = np.array(p) - rd.at(m); return (math.degrees(math.atan2(*v) - math.atan2(*a)) + 180) % 360 - 180
if __name__ == '__main__':
    for n, a, b, p, *_ in LIST: print(n, [(round(m), round(bearing(m, p)), round(math.dist(rd.at(m), p))) for m in np.linspace(a, b, 5)])
    B = [{'name': n, 'fromM': a, 'toM': b, 'lat': round(float(plan.ll(*p)[0]), 6), 'lon': round(float(plan.ll(*p)[1]), 6), 'topM': t, 'maxDeg': d, 'backM': k, **({'liftM': l} if l else {}), 'wideDeg': w, 'foot': fo, 'easeM': 46} for n, a, b, p, t, d, k, l, w, fo in LIST] + [{'name': n, 'fromM': a, 'toM': b, 'upDeg': u, **({'camM': 1.35, 'backM': 3.2, 'wideDeg': 3} if 'towers' in n else {'backM': 1.2}), 'easeM': 60} for n, a, b, u in UP]
    f = os.path.join(plan.ROOT, 'tools/sights/glances.json'); T = open(f).read(); i = T.find('"lasvegas": [')
    if i >= 0: T = T[:T.rfind(',', 0, i)] + T[T.index('\n]', i) + 2:]
    k = T.rstrip().rfind('}'); T = T[:k].rstrip() + ',\n"lasvegas": ' + json.dumps(B, indent=1, ensure_ascii=False) + '\n}\n'; json.loads(T); open(f, 'w').write(T)

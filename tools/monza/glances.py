"""Where the camera turns to a sight: this route's own block in tools/sights/glances.json, nothing else touched.      python3 -m monza.glances (in tools/), then the scene again [monza, 28 Dec 2026]"""
import json, math, os
import numpy as np
from . import plan, rd, way as W
from .rd import off
T = W.m; P = lambda m, d: tuple(off(T(m), d))
# name, from, to (metres of the plan), place, its height over its foot, how far the camera turns at most, draws back, rises, view wider by
LIST = [('The wall from outside', 380, 640, P(6330, -14), 9, 24, 2, 1.0, 6), ('The temple', 1000, 1190, P(1225, -33), 9, 16, 1, .4, -6), ('The farm', 4060, 4190, P(4190, 30), 8, 26, 2, 1.0, 0), ('The old racing car', 4236, 4304, P(4312, 16), 2.4, 34, 1.5, .5, -8), ('The south wall', 4775, 5010, P(8930, -13), 8, 34, 4, 2.6, 4),
        ('The north banking', 6330, 6800, P(6900, -12), 11, 15, 2.5, 1.0, 12), ('Under the lamps', 8480, 8960, P(9080, -12), 11, 15, 2.5, 1.0, 12)]
def bearing(m, p): a = rd.way(m); v = np.array(p) - rd.at(m); return (math.degrees(math.atan2(*v) - math.atan2(*a)) + 180) % 360 - 180
if __name__ == '__main__':
    for n, a, b, p, *_ in LIST: print(n, [(round(m), round(bearing(m, p)), round(math.dist(rd.at(m), p))) for m in np.linspace(T(a), T(b), 5)])
    B = [{'name': n, 'fromM': round(T(a)), 'toM': round(T(b)), 'lat': round(float(plan.ll(*p)[0]), 6), 'lon': round(float(plan.ll(*p)[1]), 6), 'topM': t, 'maxDeg': d, 'backM': k, 'liftM': l, 'wideDeg': w, 'easeM': 60} for n, a, b, p, t, d, k, l, w in LIST]
    f = os.path.join(plan.ROOT, 'tools/sights/glances.json'); T_ = open(f).read(); i = T_.find('"monza": [')
    if i >= 0: T_ = T_[:T_.rfind(',', 0, i)] + T_[T_.index('\n]', i) + 2:]
    k = T_.rstrip().rfind('}'); T_ = T_[:k].rstrip() + ',\n"monza": ' + json.dumps(B, indent=1, ensure_ascii=False) + '\n}\n'; json.loads(T_); open(f, 'w').write(T_)

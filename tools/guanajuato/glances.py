"""Where the camera turns to a sight: this route's own block in tools/sights/glances.json, nothing else touched. python3 -m guanajuato.glances (in tools/) [guanajuato, 28 Dec 2026]"""
import json, math, os
import numpy as np
from . import land, plan, rd
from .rd import CANDLE1, DAM, END, LOOKOUT, RIDGE
BAS = np.array(land.BASILICA[0]) - 20 * np.array(land.BASILICA[1]); LAKE = np.array((975, -1490))
# name, from, to, place, its top over the sea, most degrees, back, lift, down, wider
LIST = [('The whole town', LOOKOUT - 330, LOOKOUT + 6, BAS, 2050, 74, 5, 4.6, 7, 8), ('The town from the ridge', RIDGE - 40, RIDGE + 170, (330, -560), 2060, 58, 4, 4.2, 6, 4), ('The old dam', DAM - 330, DAM - 90, LAKE, 2092, 60, 4, 3.6, 5, 4), ('Presa de la Olla', DAM + 60, DAM + 250, LAKE, 2092, 60, 4, 3.2, 5, 4)]
def bearing(m, p): a = rd.way(m); v = np.array(p) - rd.at(m); return (math.degrees(math.atan2(v[0], v[1]) - math.atan2(a[0], a[1])) + 180) % 360 - 180
if __name__ == '__main__':
    X = [{'name': n, 'fromM': round(a), 'toM': round(b), 'lat': round(plan.ll(*p)[0], 6), 'lon': round(plan.ll(*p)[1], 6), 'topM': t, 'maxDeg': d, 'backM': k, 'liftM': l, 'downDeg': dn, 'wideDeg': w, 'easeM': 60} for n, a, b, p, t, d, k, l, dn, w in LIST]
    for n, a, b, p, *_ in LIST: print(n, [(round(m), round(bearing(m, p)), round(math.dist(rd.at(m), p))) for m in np.linspace(a, b, 7)])
    f = os.path.join(plan.ROOT, 'tools/sights/glances.json'); T = open(f).read(); i = T.find('"guanajuato": ['); T = T if i < 0 else T[:T.rfind(',', 0, i)] + T[T.index(']', i) + 1:]; k = T.rstrip().rfind('}'); T = T[:k].rstrip() + ',\n"guanajuato": ' + json.dumps(X, indent=1, ensure_ascii=False) + '\n}\n'; json.loads(T); open(f, 'w').write(T)

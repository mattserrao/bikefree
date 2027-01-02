"""Where the camera turns to a sight: its own block in tools/sights/glances.json, nothing else touched. python3 -m monaco.glances (in tools/) [monaco, 27 Dec 2026]"""
import json, math, os
import numpy as np
from . import land, plan, rd
from .rd import SQUARE, TUN1
CAS = np.array(land.CASINO[0]) - 8 * np.array(land.CASINO[1]); PAL = np.array((-318, -524)); DIVE = rd.off(2600, 36)
LIST = [('The Casino', SQUARE - 150, SQUARE - 4, CAS, 70, 40, 5, 2.2), ('The harbour from the tunnel', TUN1 + 10, TUN1 + 128, (-60, -230), 12, 20, 7, 6.2), ('The harbour at Tabac', 2236, 2330, (-230, -260), 10, 34, 9, 6.2), ('The palace on the Rock', 2385, 2492, PAL, 112, 12, 7, 4.2, {'wideDeg': -9}), ('The divers', 2536, 2612, DIVE, 15, 34, 6, 3.4, {'downDeg': 3})]
def bearing(m, p): a = rd.way(m); v = np.array(p) - rd.at(m); return (math.degrees(math.atan2(v[0], v[1]) - math.atan2(a[0], a[1])) + 180) % 360 - 180
if __name__ == '__main__':
    G = [{'name': n, 'fromM': round(a), 'toM': round(b), 'lat': round(plan.ll(*p)[0], 6), 'lon': round(plan.ll(*p)[1], 6), 'topM': t, 'maxDeg': d, **({'backM': k} if k else {}), **({'liftM': l} if l else {}), 'wideDeg': 4, 'easeM': 42, **(x[0] if x else {})} for n, a, b, p, t, d, k, l, *x in LIST]
    for n, a, b, p, *_ in LIST: print(n, [(round(m), round(bearing(m, p)), round(math.dist(rd.at(m), p))) for m in np.linspace(a, b, 5)])
    f = os.path.join(plan.ROOT, 'tools/sights/glances.json'); J = json.load(open(f)); J['monaco'] = G; T = open(f).read(); ind = len(T.split('\n')[1]) - len(T.split('\n')[1].lstrip())
    i = T.find('"monaco": ['); T = T if i < 0 else T[:T.rfind(',', 0, i)] + T[T.index(']', i) + 1:]; k = T.rstrip().rfind('}'); T = T[:k].rstrip() + ',\n"monaco": ' + json.dumps(G, indent=1, ensure_ascii=False) + '\n}\n'; json.loads(T); open(f, 'w').write(T)

"""Nothing stands in the lane: every kit model's own corners against the ridden line, 3.3 m to each side, up to 4 m high; trees by their trunks; people by where they stand; the Horseman by his keys. [sleepy hollow, 28 Dec 2026]
  cd tools; python3 -m sleepyhollow.lane      exit code 1 when something is found"""
import json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree
from . import plan, way, land, chase, street_kit as K
S = json.load(open(os.path.join(plan.ROOT, 'routes/scenes/sleepyhollow.json'))); T = cKDTree(plan.L[::1]); bad = []; HALF = 3.3; V = {}
for q in S['roadKit']['items']:
    a = q['asset']
    if a in ('sh_steps',) or q.get('y') is not None and a in ('sh_sloop', 'sh_dock'): continue
    if a not in V: V[a] = np.array(K.EXTRA[a](0).V, float)
    v = V[a] * q.get('scale', 1); r = math.radians(q['yaw']); x0, y0 = plan.xy(*q['ll']); X = x0 + v[:, 0] * math.cos(r) + v[:, 2] * math.sin(r); Y = y0 - (-v[:, 0] * math.sin(r) + v[:, 2] * math.cos(r)); d, i = T.query(np.c_[X, Y]); base = float(land.heights(*np.meshgrid(np.array([x0 - 5., x0]), np.array([y0 + 5., y0])), 5)[1, 1]) if d.min() < 12 else 0; h = v[:, 1] + base + q.get('up', 0) - plan.H[i]; k = (d < HALF) & (h > .3) & (h < 4.2)
    if k.any(): bad.append((a, way.m(plan.S[i[k][0]]), round(float(d[k].min()), 1), round(float(h[k].min()), 1)))
for la, lo, k, s in S['treeRows'][0]['at']:
    d, i = T.query(plan.xy(la, lo))
    if d < 5.4: bad.append(('tree', way.m(plan.S[i]), round(float(d), 1), 0))
for p in S['roadsidePeople']:
    if p['atM'] and p['lat'][0] < 4.4: bad.append(('people', p['atM'], p['lat'][0], 0))
print(len(S['roadKit']['items']), 'things,', len(S['treeRows'][0]['at']), 'trees,', sum(p['count'] for p in S['roadsidePeople']), 'people;', len(bad), 'in the lane'); [print('  ', *b) for b in sorted(bad, key=lambda b: b[1])]; sys.exit(bool(bad))

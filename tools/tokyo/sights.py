"""[tokyo treatment, 24 Dec 2026] The sights, larger than life and turned to the road (owner, 24 Dec): the clock house, a gate over Ginza just past the line, the white keep in its floodlights behind the double bridge.
Their models: tools/tokyo/kit.py. Camera glances: tools/sights/glances.json."""
import math
import numpy as np
from . import M

yaw = lambda n: round(math.degrees(math.atan2(-n[0], -n[1])), 1)      # a front that looks along n
def unit(v): return np.array(v, float) / np.hypot(*v)
KEEP = (6008, -72); CLOCKGATE = 78      # (on the wall behind the bridge)
def box(p, r): return [M.ll(p[0] + i * r, p[1] + j * r) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def apply(S, api):
    T, CB = S['street'], S['cityBlocks']; T.setdefault('kits', []).append('models/tokyo/street.json'); it = lambda asset, m, p, a, y=None, **o: T['items'].append({'asset': asset, 'atM': m, 'side': 'right', 'lat': 30, 'r': 1, 'xz': [round(float(p[0]), 2), round(float(p[1]), 2)], 'yaw': a, **({} if y is None else {'y': round(float(y), 2)}), 'foot': False, **o})
    # ---- the clock house (owner, round 2: "to the finish"): grown into a gate over the street 78 m past the line, so that the last straight runs at it and the next lap begins under it
    g = np.array(M.off(CLOCKGATE, 0)); f = -unit(np.array(M.off(CLOCKGATE + 5, 0)) - np.array(M.off(CLOCKGATE - 5, 0))); it('tk_clockgate', CLOCKGATE, g, yaw(f), M.y(CLOCKGATE) + .05); CB['landmarks'] = [q for q in CB['landmarks'] if q['kind'] != 'clocktower']
    t = np.array([-f[1], f[0]]); CB['areas'].append({'drop': True, 'pts': [M.ll(*(g + f * a + t * b)) for a, b in ((-7, -24), (7, -24), (7, 24), (-7, 24))]}); CB['infill'] = [q for z in CB['infill'] for q in ([z] if z['fromM'] != 5 else [{**z, 'toM': CLOCKGATE - 6}, {**z, 'fromM': CLOCKGATE + 6}])]
    # ---- the keep, in place of the small turret behind the bridge
    k = np.array(M.off(*KEEP)); o = [float(v) for v in M.ll(*k)]; S['place'] = [p for p in S['place'] if not (p['asset'] == 'jp_fujimi' and 'lat' in p and math.hypot(p['lat'] - o[0], p['lon'] - o[1]) < 3e-4)]
    it('tk_keep', 6008, k, yaw(unit(M.at(5925) - k)), M.y(5975) - .6, scale=1.12)
    # no tree between the road and the keep; the moat's single cherries from the park's own grove (the street's kind went purple in the blue light)
    rows = []
    for q in S['treeRows']:
        sp = [a for a in q['species'] if not a.startswith(('sakura', 'shidare'))]
        if len(sp) == len(q['species']): rows.append(q); continue
        one = q['everyM'] * len(q['species']) / max(1, len(sp)); S['sakura']['rows'] += [{'fromM': a, 'toM': b, 'side': q['sides'], 'lateralM': round(max(q['lateralM'], 8.6), 1), 'everyM': 52, 'scale': 1.0} for a, b in ((q['fromM'] + 6, min(q['toM'], 5862)), (max(q['fromM'] + 6, 6075), q['toM'])) if b - a > 20]
        rows += [{**q, 'species': sp, 'everyM': round(one, 1), 'fromM': a, 'toM': b} for a, b in ((q['fromM'], min(q['toM'], 5862)), (max(q['fromM'], 6075), q['toM'])) if b - a > 20]
    S['treeRows'] = rows

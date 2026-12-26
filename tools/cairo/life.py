"""[cairo, 25 Dec 2026] Last: everything that was set down goes into the scene, and the people."""
import json, math, os, random
import numpy as np
from . import layout as Y, plan as P
from .plan import at, find, height, off, way
from .place import ITEMS, put
from .way import scene_xz


RACE = ['#e8542a', '#2f7fc4', '#f2b51e', '#f4f2ea', '#2f9a7a']


def apply(S, api):
    m = api['m']; T = S['street']; W = json.load(open(os.path.join(P.ROOT, 'tools/cairo/pieces.json'))); R = random.Random(77); END = api['END']
    for n, p in W.items(): put(n, p, (0, 1), y=0)
    for q in ITEMS: x, z = scene_xz(*q['p']); T['items'].append({'asset': q['asset'], 'atM': m(q['m']), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [x, z], 'yaw': round(q['yaw']) if q['asset'].startswith(('ds_tuft', 'gr_', 'cn_boulder', 'vl_sheaves')) else q['yaw'], 'y': round(q['y'], 1) if q['asset'].startswith(('ds_tuft', 'cn_boulder')) else q['y'], 'foot': bool(q.get('foot', False)), **({'paint': q['paint']} if q.get('paint') else {}), **({'scale': q['scale']} if q.get('scale') else {})})
    print('  things', len(T['items']))
    # ---- people: at the stalls and tables of the lanes, on the river road, round the last square
    H = []
    def one(p, f, y, clip): x, z = scene_xz(*p); H.append({'x': x, 'z': z, 'y': round(y, 2), 'yaw': round(math.atan2(f[0], -f[1]), 2), 'clip': clip})
    def group(q, d, n, r=.85):
        c = off(q, d); a0 = R.uniform(0, 6.28); y = float(height(q)) + .11
        for i in range(n): a = a0 + i * 6.283 / n; p = (c[0] + r * math.cos(a) * (n > 1), c[1] + r * math.sin(a) * (n > 1)); one(p, (c[0] - p[0], c[1] - p[1]) if n > 1 else tuple(-np.sign(d) * np.array((way(q)[1], -way(q)[0]))), y, R.choice(('chat', 'chat', 'look', 'idle', 'phone')))
    for sd in (-1, 1):
        for q in np.arange(24 + 7 * (sd > 0), Y.CITY1 - 10, 8.5):
            w = Y.wide(q, sd)
            if abs(q - P.GATE - 7) < 14 or R.random() < .22: continue
            if w > Y.LANE + 2: group(q, sd * R.uniform(6.2, w - 2.4), R.choice((2, 3, 3, 4)))
            else: group(q, sd * 5.15, R.choice((1, 1, 2)), .5)
    for q in np.arange(P.QUAY + 30, P.BR0 - 30, 15): group(q, R.uniform(7.0, 10.5) if Y.bank(q) > 11 else 7.0, R.choice((1, 2, 2, 3)), .7); R.random() < .6 and group(q + 6, -R.uniform(6.2, 9.0), R.choice((1, 2)), .6)
    for q in np.arange(P.BR0 + 40, P.BR1 - 30, 58): group(q, R.choice((-4.75, 4.75)), 2, .42)
    for a, b in (Y.V1, Y.V2):      # the villages at evening: neighbours before their doors, children on the verge
        for sd in (-1, 1):
            for q in np.arange(a + 8 + 4 * (sd > 0), b - 6, 11.5): R.random() < .8 and group(q, sd * R.uniform(5.6, 6.5), R.choice((1, 2, 3, 3)), .6)
    S['streetPeople'] = {'seed': 2512, 'smooth': True, 'look': {'shirts': ['#efe8da', '#d9e2e8', '#c9b79a', '#8fa3b5', '#f2efe6', '#a87a5a', '#6a7f8a', '#e8d3a8', '#b85a42', '#3f6a7a'], 'pants': ['#8a7458', '#6b5a48', '#3a4252', '#7a6a52', '#4a4a4a'], 'sleeves': .8, 'skirts': .35, 'jackets': .1, 'caps': .12, 'packs': .06}, 'zones': [], 'here': H}
    # ---- the race: crowds only where it starts, at the gate, in the villages, on the pass, and all along the last square
    c = lambda a, b, per, rows, cheer, name, **o: {'fromM': m(a) if a else 4, 'toM': min(m(b), END), 'perM': per, 'rows': rows, 'flags': .1, 'orange': .12, 'cheer': cheer, 'name': name, **o}
    fin = m(P.END - 58); S['raceDay'] = {'crowd': [c(0, 128, .9, 2, .92, 'Khan el-Khalili'), c(P.GATE - 62, P.GATE - 18, .7, 2, .9, 'The great gate'), c(P.PASS - 34, P.PASS + 12, .6, 1, .9, 'The pass', barrier=False), c(P.SPHINXM - 60, P.END + 4, 1.0, 3, .97, 'The pyramids')], 'noCrowd': [], 'barriers': [{'fromM': 0, 'toM': m(134)}, {'fromM': m(P.SPHINXM - 66), 'toM': END}], 'kom': [{'atM': m(P.PASS), 'title': 'The Red Canyon'}], 'startM': m(62), 'kmToGo': [10, 5, 3], 'flammeRouge': True, 'finishM': fin, 'helicopter': False,
        'labels': {'finish': 'النهاية', 'flamme': 'آخر كيلومتر', 'km': '{n} KM', 'start': 'البداية'}, 'flags': [['v', a, '#f4f2ea', b] for a, b in (('#e8542a', '#2f7fc4'), ('#2f7fc4', '#f2b51e'), ('#f2b51e', '#2f9a7a'), ('#2f9a7a', '#2f7fc4'))] * 3, 'spray': False, 'paint': [], 'paintClean': True, 'paintLogos': ['heart', 'star', 'bike'], 'paintInks': ['#f4f2ea'], 'fanShirts': RACE, 'ownLook': True, 'ownArch': True, 'cheers': ['YALLA!', 'YALLA YALLA!', 'BRAVO!']}
    # ---- birds: pigeons off the towers, egrets over the fields, swifts in the canyon
    F = P.BR1; S['groundFlocks'] = [{'atM': m(q), 'side': s, 'lat': l, 'count': n, 'spreadM': sp, 'riseM': r, **o} for q, s, l, n, sp, r, o in ((620, 'left', 14, 60, 9, 40, {}), (P.QUAY + 520, 'right', 9, 50, 9, 42, {}), (F + 640, 'right', 17, 34, 13, 46, {'body': '#f4f2ea', 'back': '#ffffff', 'wing': '#f4f2ea', 'span': 1.0}), (Y.V1[0] + 40, 'left', 12, 60, 9, 40, {}), (Y.V2[0] + 40, 'right', 12, 60, 9, 40, {}), (P.MOUTH + 1190, 'left', 20, 50, 10, 55, {}))]
    assert 'NaN' not in json.dumps(S), 'a place without a number'

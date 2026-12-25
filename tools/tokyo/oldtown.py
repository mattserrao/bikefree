"""[tokyo, round 2, 24 Dec 2026] The old town on festival night (owner, 24 Dec: "an old town street even if not accurate"), km 1.50-2.22, in place of the offices' street: the road draws in to a lane of stone between
wooden houses; the pagoda closes its long straight; stalls, dancers round their tower, lanterns that rise as you come near. And the bamboo grove, km 6.10-6.40. Models: tools/tokyo/oldtown_kit.py. The sky's lanterns: effects/sky-lanterns.js."""
import math, random
import numpy as np
from . import C, M
from .road import cut

A, B = 1500, 2215; G0, G1 = 6105, 6400      # the old town; the grove
SQUARE = 1880; EDGE = 6.3      # (the lane's half width and its pavement)
STREETS = {1574.2, 1574.3, 1684.6, 1875.1, 1887.6, 2061.3}      # the streets that left the offices' road: houses stand there now
unit = lambda v: np.array(v, float) / np.hypot(*v)
yaw = lambda n: round(math.degrees(math.atan2(-n[0], -n[1])), 1)      # a front that looks along n
def axis(a, b): p, q = np.array(M.off(a, 0), float), np.array(M.off(b, 0), float); return q, unit(q - p)
P0, U = axis(1720, 2030); PAGODA = P0 + U * 72


def lay(S):
    """the ground first: narrower stretches, before the road is dressed (road.py)"""
    out = []
    for q in S['avenue']['stretches']:
        for a, b, lane in ((A, B, {'left': 3.6, 'right': 3.6, 'walkL': 2.7, 'walkR': 2.7, 'beyond': 'stone'}), (G0, G1, {'left': 3.6, 'right': 3.6, 'walkL': 2.2, 'walkR': 2.2, 'beyond': 'none', 'beyondL': 'none', 'beyondR': 'none'})):
            if q['toM'] <= a or q['fromM'] >= b: continue
            if q['fromM'] < a: out.append({**q, 'toM': a})
            out.append({**{k: v for k, v in q.items() if k not in ('beyondL', 'beyondR')}, **lane, 'fromM': max(a, q['fromM']), 'toM': min(b, q['toM'])})
            if q['toM'] > b: out.append({**q, 'fromM': b})
            break
        else: out.append(q)
    S['avenue']['stretches'] = out


def apply(S, api):
    T, CB, AV = S['street'], S['cityBlocks'], S['avenue']; R = random.Random(1603); T.setdefault('kits', []).append('models/tokyo/oldtown.json'); inside = lambda m: A - 6 < m < B + 4; grove = lambda m: G0 - 4 < m < G1 + 4
    # ---- the offices' things go: beds, benches, buses, lamps, street trees, signs
    T['items'] = [q for q in T['items'] if not inside(q['atM']) and not (grove(q['atM']) and (q.get('lat') is None or q.get('lat', 0) < 24) and q['asset'] not in ('funsui',))]
    for k in ('zones', 'cars', 'fences'): T[k] = cut(T[k], [(A - 6, B + 4), (G0 - 4, G1 + 4)])
    T['lamps'] = cut(T['lamps'], [(A - 4, B + 2), (G0, G1)])
    def trees(rows):
        o = []
        for q in rows:
            if 'ring' in q:
                if not any(A - 5 < f[0] < B + 6 and abs(f[1]) < 14 for f in (M.find(*M.xy(*v)) for v in q['ring'])): o.append(q)
                continue
            if q.get('fromM') is None: o.append(q); continue
            for a, b in ((A - 5, B + 6), (G0 - 8, G1 + 6)):
                if q['fromM'] < b and q['toM'] > a:
                    if q['fromM'] < a - 6: o.append({**q, 'toM': a})
                    if q['toM'] > b + 6: o.append({**q, 'fromM': b})
                    break
            else: o.append(q)
        return o
    S['treeRows'] = trees(S['treeRows']); S['sakura']['rows'] = trees(S['sakura']['rows'])
    S['place'] = [p for p in S['place'] if not (G0 <= (p.get('atM') or 0) <= G1 and p['asset'] == 'jp_saku')]; S['boards'] = [q for q in S['boards'] if not inside(q['atM'])]
    CB['lightSpots'] = [q for q in CB['lightSpots'] if not inside(q['atM']) and not grove(q['atM'])]; S['streetPeople']['zones'] = cut(S['streetPeople']['zones'], [(A - 4, B + 2), (G0, G1)])
    AV['crossings'] = [c for c in AV['crossings'] if not inside(c)] + [1484]; AV['crossings'].sort(); AV['tactile'] = [q for z in AV['tactile'] for q in ([z] if z[1] < A or z[0] > B else [[a, b] for a, b in ((z[0], A - 8), (B + 6, z[1])) if b - a > 10])]
    AV['lines'] = cut(AV['lines'], [(A - 12, B + 8)])
    z = S['road']['zones']; S['road'].update(sett=[.62, .40], arch=0); S['road']['zones'] = [{**z[0], 'toM': A}, {**z[0], 'fromM': A, 'toM': B, 'surface': 'cobble', 'tone': .92, 'centre': 0}, {**z[0], 'fromM': B}] + [q for q in z[1:] if q['toM'] < A or q['fromM'] > B]
    put = lambda a, m, sd, l, r=.3, **o: T['items'].append({'asset': a, 'atM': round(float(m), 1), 'side': 'left' if sd < 0 else 'right', 'lat': round(float(l), 2), 'r': r, 'foot': False, **o})
    def at(a, p, n, y=None, **o): m = M.find(*p)[0]; T['items'].append({'asset': a, 'atM': round(float(m), 1), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [round(float(v), 2) for v in p], 'yaw': yaw(n), 'foot': False, **({} if y is None else {'y': round(float(y), 2)}), **o})
    CB['areas'].insert(0, {'drop': True, 'pts': [M.ll(*(PAGODA + U * a + np.array([-U[1], U[0]]) * b)) for a, b in ((-40, -46), (75, -46), (75, 46), (-40, 46))]})      # (sky behind the pagoda)
    # ---- the houses, side by side; a gap here and there for a stall; none in the square, none in the pagoda's court
    W = {'ot_h0': 6.6, 'ot_h1': 5.4, 'ot_h2': 7.4, 'ot_h3': 9.4, 'ot_h4': 5.2, 'ot_h5': 7.0, 'ot_h6': 4.4, 'ot_h7': 5.8}; CLOTH = ['#27406b', '#7a2430', '#2f5a48', '#c9702e', '#4a3560', '#d8c9a8', '#33393f', '#a8432e', '#1f5f74']; boxes = []; n = {'house': 0, 'stall': 0}
    def rect(p, f, w, d): t = np.array([-f[1], f[0]]); return [p + t * s * w / 2 - f * e for s, e in ((-1, 0), (1, 0), (1, d), (-1, d))]
    def clash(q):
        for o in boxes:
            for P, Q in ((q, o), (o, q)):
                for i in range(4):
                    e = P[(i + 1) % 4] - P[i]; k = np.array([-e[1], e[0]]); a, b = [v @ k for v in P], [v @ k for v in Q]
                    if max(a) <= min(b) + 1e-6 or max(b) <= min(a) + 1e-6: break
                else: continue
                break
            else: return True
        return False
    def clear(q, near=EDGE): return all(abs(M.find(*v)[1]) > near - .12 for v in [*q, (q[0] + q[1]) / 2, (q[2] + q[3]) / 2, (q[1] + q[2]) / 2, (q[3] + q[0]) / 2])
    boxes.append([PAGODA + U * a + np.array([-U[1], U[0]]) * b for a, b in ((-40, -17), (16, -17), (16, 17), (-40, 17))])
    order = ['ot_h3', 'ot_h1', 'ot_h0', 'ot_h6', 'ot_h2', 'ot_h7', 'ot_h4', 'ot_h5', 'ot_h1', 'ot_h3', 'ot_h6', 'ot_h0', 'ot_h7', 'ot_h2', 'ot_h5', 'ot_h4']; stalls = []
    def house(a, p, f, m): q = rect(p, f, W[a] + .12, 6.4); boxes.append(q); at(a, p, f, paint=CLOTH[R.randrange(9)]); n['house'] += 1
    for sd in (-1, 1):
        m, i, since = A + 6.0, 0 if sd < 0 else 5, 0
        while m < B - 4:
            if sd < 0 and SQUARE - 15 < m < SQUARE + 15: m = SQUARE + 15.01; continue
            long = 1700 < m < 2035
            if long and since >= 3 and not (sd < 0 and SQUARE - 21 < m < SQUARE + 15):      # a stall in its own gap, a garden wall behind it
                p = np.array(M.off(m + 1.9, sd * (EDGE + 1.35)), float); f = -unit(np.array(M.off(m + 1.9, sd * 8), float) - M.off(m + 1.9, 0)); q = rect(p + f * 1.3, f, 3.7, 6)
                if clear(q) and not clash(q): boxes.append(q); stalls.append((m + 1.9, p, f)); at(f'ot_stall{n["stall"] % 4}', p, f); at('ot_wall', p - f * 4.6, f); n['stall'] += 1; m += 3.8; since = 0; continue
            for k in range(8):      # the next house that fits here
                a = order[(i + k) % 16]; w = W[a]; mid = m + w / 2
                if sd < 0 and mid + w / 2 > SQUARE - 15 and mid < SQUARE: continue
                p = np.array(M.off(mid, sd * (EDGE + .12)), float); f = -unit(np.array(M.off(mid, sd * 8), float) - M.off(mid, 0)); q = rect(p, f, w, 6.4)
                if clear(q) and not clash(q): house(a, p, f, mid); i += k + 1; m += w + .12; since += 1; break
            else: m += .8
    # ---- what still stands open at the bends' outer sides: garden walls
    for sd in (-1, 1):
        for m in np.arange(A + 4, B, 1.0):
            p = np.array(M.off(m, sd * (EDGE + 1.2)), float); f = -unit(np.array(M.off(m, sd * 8), float) - M.off(m, 0)); q = rect(p, f, 5.0, .6)
            if sd < 0 and SQUARE - 17 < m < SQUARE + 17: continue
            if clear(q) and not clash(q): boxes.append(q); at('ot_wall', p, f); n['wall'] = n.get('wall', 0) + 1
        for m in np.arange(A + 4, B, .4):      # (a slit between two houses: a short one, further back)
            p = np.array(M.off(m, sd * (EDGE + 2.2)), float); f = -unit(np.array(M.off(m, sd * 8), float) - M.off(m, 0)); q = rect(p, f, 1.8, .4)
            if sd < 0 and SQUARE - 17 < m < SQUARE + 17: continue
            if clear(q) and not clash(q): boxes.append(q); at('ot_wall2', p, f); n['slit'] = n.get('slit', 0) + 1
    # ---- the square: the dancers' tower, dancers in two rings, houses and stalls round it
    c = np.array(M.off(SQUARE, -(EDGE + 10.4)), float); o = unit(np.array(M.off(SQUARE, 0), float) - c); t = np.array([-o[1], o[0]]); at('ot_tower', c, o); here = []
    for i in range(11): here.append({'x': c[0], 'z': c[1], 'r': 4.6, 'w': .11, 'a': round(i / 11 * 6.2832, 3), 'turn': 0, 'clip': 'wave' if i % 3 else 'clap'})
    for i in range(16): here.append({'x': c[0], 'z': c[1], 'r': 6.9, 'w': -.085, 'a': round(i / 16 * 6.2832 + .2, 3), 'turn': 3.1416, 'clip': ('clap', 'wave', 'cheer')[i % 3]})
    for k, l in enumerate((-10.2, -3.4, 3.4, 10.2)): a = ('ot_h7', 'ot_h2', 'ot_h1', 'ot_h0')[k]; at(a, c - o * 13.4 + t * l * 1.02, o, paint=CLOTH[(k * 3) % 9])
    for s in (-1, 1):
        for k, l in enumerate((6.4, 1.0, -5.2)): p = c + t * s * 14.2 + o * l; at(('ot_stall0', 'ot_h6', 'ot_h1')[k] if s < 0 else ('ot_stall2', 'ot_h1', 'ot_h6')[k], p, -t * s, paint=CLOTH[(k * 2 + (s > 0) * 5) % 9])
    # ---- who stands at the stalls, who watches the dance
    for m, p, f in stalls:
        s = np.array([-f[1], f[0]])
        for k in range(R.choice((2, 3))): q = p + f * (1.75 + .3 * R.random()) + s * (k - 1) * .75; here.append({'x': q[0], 'z': q[1], 'yaw': math.atan2(-f[0], -f[1]) + R.uniform(-.4, .4), 'clip': R.choice(('look', 'idle', 'chat', 'phone'))})
        q = p - f * .1; here.append({'x': q[0], 'z': q[1], 'yaw': math.atan2(f[0], f[1]), 'clip': 'idle'})
    for i in range(12): a = math.atan2(o[1], o[0]) + (i - 5.5) * .2; q = c + 9.0 * np.array([math.cos(a), math.sin(a)]); here.append({'x': q[0], 'z': q[1], 'yaw': math.atan2(*(c - q)), 'clip': ('look', 'clap', 'photo', 'idle')[i % 4]})
    S['streetPeople']['here'] = [{k: round(float(v), 2) if not isinstance(v, str) else v for k, v in q.items()} for q in here]
    FEAST = {'hairs': [0, 0, 1, 1, 2], 'jackets': .06, 'sleeves': .95, 'skirts': .5, 'caps': 0, 'packs': 0, 'shirts': ['#27407a', '#e8e2d4', '#b8344a', '#2f7a78', '#e79ab0', '#4a3a78', '#d98a2e', '#5a86b8', '#c84a3a', '#f0c8d0', '#1f5a5f'], 'skirtCols': ['#27407a', '#b8344a', '#2f7a78', '#e79ab0', '#4a3a78', '#e8e2d4', '#5a86b8'], 'pants': ['#27407a', '#2c3446', '#3c3f45', '#5a4a3a']}
    S['streetPeople']['hereLook'] = FEAST; zone = lambda a, b, **o: {'fromM': a, 'toM': b, **({'look': FEAST} if a < 3000 else {}), **o}
    S['streetPeople']['zones'] += [zone(A + 4, 1690, per100=13, walk=[.9, 2.1]), zone(1690, 2050, per100=20, walk=[.9, 2.1]), zone(2050, B, per100=10, walk=[.9, 2.1]), zone(G0 + 4, G1 - 4, per100=4, walk=[.7, 1.5])]
    # ---- light and lanterns: posts at the kerb, strings from eave to eave, two walls of lanterns where the lane begins
    for i, m in enumerate(np.arange(A + 12, B - 6, 17.0)):
        if not 2058 < m < 2084 and not 1668 < m < 1692: put('ot_post', m, -1 if i % 2 else 1, 4.05)
    for i, m in enumerate([*range(A + 14, 1662, 24), *range(1702, 1850, 14), 1905, 1945, 1990, *range(2094, B - 8, 26)]): put(f'ot_string{i % 3}', m, 1, 0, .1, face='along', keep=True)
    for sd in (-1, 1): p = np.array(M.off(A - 4, sd * 9.6), float); f = -unit(np.array(M.dir(A - 4), float)); at('ot_lanterns', p, f); boxes.append(rect(p, f, 5, 1))
    # ---- the pagoda in its court: a paved way between low lamps, cherries, a red gate where the lane turns
    side = np.array([-U[1], U[0]]); at('ot_pagoda', PAGODA, -U, scale=1.45)
    for e in (-29, -23, -17): [at('tk_andon', PAGODA + U * e + side * s * 4.2, -U) for s in (-1, 1)]
    for s in (-1, 1): [at('ot_post', PAGODA + U * e + side * s * 11, -side * s) for e in (-26, -10)]
    ring = lambda p: [[round(float(v), 6) for v in M.ll(*(p + np.array(d)))] for d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for e, l in ((-24, -13), (-24, 13), (-13, -16), (-13, 16), (10, -17), (10, 17)):
        m, w = M.find(*(PAGODA + U * e + side * l))[:2]
        if abs(w) > EDGE + 5: S['sakura']['rows'].append({'fromM': round(float(m), 1), 'toM': round(float(m) + 2, 1), 'side': 'left' if w < 0 else 'right', 'lateralM': round(abs(float(w)), 1), 'everyM': 12, 'jitterM': 0, 'scale': .8})
    m, w = M.find(*PAGODA)[:2]; spot = lambda p, r, k, col='#ffcf98': (lambda f: CB['lightSpots'].append({'atM': round(float(f[0]), 1), 'side': 'left' if f[1] < 0 else 'right', 'lat': round(abs(float(f[1])), 1), 'r': r, 'p': k, 'color': col}))(M.find(*p)[:2])
    for e in (-26, -12): spot(PAGODA + U * e, 26, .6)
    spot(PAGODA, 34, .6); spot(c, 26, .75, '#ffb98a')
    S['skyLanterns'] = {'fromM': 1470, 'toM': 2150, 'count': 1300, 'areas': [*({'x': round(float(q[0]), 1), 'z': round(float(q[1]), 1), 'r': 13} for q in (M.off(m_, l_) for m_, l_ in ((1935, -24), (1945, 24), (1990, -24), (2010, 24)))), {'x': round(float((PAGODA + U * 26)[0]), 1), 'z': round(float((PAGODA + U * 26)[1]), 1), 'r': 52}, {'x': round(float(c[0]), 1), 'z': round(float(c[1]), 1), 'r': 16}], 'y': round(float(M.y(2060)), 1), 'highM': 135, 'mps': 2.6, 'size': 1.25, 'wind': [round(float(U[0] * -.5), 2), round(float(U[1] * -.5), 2)]}
    # ---- the bamboo: four rows a side, their heads together over the road; lamps in the ground
    for sd in (-1, 1):
        for row, (l, step) in enumerate(((1.3, 3.1), (3.2, 3.6), (5.6, 4.4), (8.6, 5.6))):
            m = G0 + 3 + R.random() * 3 + row
            while m < G1 - 5:
                k = R.randrange(3) if row > 1 else 3 + R.randrange(2); lat = 5.8 + l + R.uniform(-.5, .5); p = np.array(M.off(m, sd * lat), float)
                if not any(C.inside(p[0], p[1], w) for w in api.get('water', [])): put(f'ot_take{k}', m, sd, lat, .2, rot=R.uniform(-28, 28), scale=round(R.uniform(.88, 1.15), 2))
                m += step * R.uniform(.8, 1.2)
        for i, m in enumerate(np.arange(G0 + 6 + (sd > 0) * 4, G1 - 2, 8.5)): put('ot_spot', m, sd, 6.5, .1)
        T['fences'].append({'fromM': G0 + 2, 'toM': G1 - 2, 'set': '', 'side': 'left' if sd < 0 else 'right', 'asset': 'takegaki', 'back': .15})
    # ---- km 5.0, right: a small shrine on the corner's lawn, where the crossing lay dark: a red gate to the road, lamps up to its hall
    p = lambda l, a=0: np.array(M.off(5020 + a, l), float); f = -unit(p(20) - p(0)); at('ot_torii', p(15.5), f, scale=1.25); [at('tk_andon', p(l, a), f) for l in (13, 18, 22.5, 27) for a in (-3.4, 3.4)]; at('ot_h2', p(33), f, paint='#7a2430'); at('ot_wall', p(33.4, -7.3), f); at('ot_wall', p(33.4, 7.3), f)
    [at('ot_post', p(12.6, a), f) for a in (-9, 9)]; T['items'] = [z for z in T['items'] if z['asset'] in ('ot_torii', 'tk_andon', 'ot_h2', 'ot_wall', 'ot_post') or not (5007 < z['atM'] < 5033 and z['side'] == 'right' and (z.get('lat') or 0) > 12 and 'xz' not in z)]
    for l, k in ((15, .5), (27, .6)): CB['lightSpots'].append({'atM': 5020, 'side': 'right', 'lat': l, 'r': 24, 'p': k, 'color': '#ffc894'})
    keep = lambda q: 'ring' not in q or not any(5004 < v[0] < 5036 and 9 < v[1] < 40 for v in (M.find(*M.xy(*u)) for u in q['ring']))
    S['treeRows'] = [z for q in S['treeRows'] if keep(q) for z in ([q] if 'ring' in q or q.get('fromM') is None or q.get('sides') == 'left' or q['toM'] < 5000 or q['fromM'] > 5038 or q['lateralM'] < 9 and q['toM'] - q['fromM'] < 3 else [{**q, 'fromM': a, 'toM': b} for a, b in ((q['fromM'], 5000), (5038, q['toM'])) if b - a > 6])]
    # ---- after the old town: the moat's railing from its first metre; no bed on the bank below it
    T['items'] = [z for z in T['items'] if not (z['asset'] in ('tk_bed0', 'tk_bed1', 'tk_bed2', 'bench') and z['side'] == 'left' and 2236 < z['atM'] < 2330)]
    r = next(z for z in S['place'] if z['asset'] == 'jp_saku' and z.get('atM') == 2262); S['place'] += [{**r, 'atM': m} for m in (2238, 2244, 2250)]
    for s_ in (-1, 1):      # two cherries in the square's far corners
        m, w = M.find(*(c - o * 8.6 + t * s_ * 10.5))[:2]; S['sakura']['rows'].append({'fromM': round(float(m), 1), 'toM': round(float(m) + 2, 1), 'side': 'left' if w < 0 else 'right', 'lateralM': round(abs(float(w)), 1), 'everyM': 12, 'jitterM': 0, 'scale': .7})
    # ---- the grove's ends: thickets and azaleas where the broad pavement draws in, no bare bank
    for m0, d in ((G0, -1), (G1, 1)):
        for sd in (-1, 1):
            for i in range(5):
                m = m0 + d * (i * 1.9 - 3); l = 7.4 + i * 1.05; put('satsuki' if i % 2 else 'iwa', m, sd, l + .4, .3, rot=R.randrange(360), scale=1.5)
                if i > 1: put(f'ot_take{i % 3}', m - d * 1.5, sd, l + 3.0, .2, rot=R.uniform(-30, 30), scale=round(.95 - .1 * (i - 2), 2))
    for m in (6092, 6411):
        for sd in ('left', 'right'): CB['lightSpots'].append({'atM': m, 'side': sd, 'lat': 6, 'r': 24, 'p': .5, 'color': '#ffdba8'})
    CB['areas'].insert(0, {'drop': True, 'pts': [M.ll(*M.off(m, l)) for m, l in ((6085, 22), (6190, 22), (6190, 75), (6085, 75))]})
    # ---- the broad pavements by the first moat (km 2.3-2.95, right): beds, tables under parasols, low lamps
    from .squares import Room
    G = Room(S); k = 0
    for m in np.arange(2318, 2950, 21.0):
        q = np.array(M.off(m, 15.6), float)
        if any(z['s'] - 13 < m < z['s'] + 13 for z in AV['streets'] if z['side'] == 1) or not G.free(q, 3.4, out=-2.0): continue
        k += 1; a = ('tk_bed0', 'cafe', 'tk_bed2', 'tk_bed1', 'cafe')[k % 5]; T['items'] = [z for z in T['items'] if not (z['side'] == 'right' and 'xz' not in z and abs(z['atM'] - m) < 6 and 12.6 < (z.get('lat') or 0) < 20)]; put(a, m, 1, 15.6, 3); put('tk_andon', m + 8.5, 1, 14.4, .3)
    # ---- round the rest of the lap: the dark banks, lawns and forecourts on the right get low lamps, flowers and light
    k = 0
    for a, b, l, every in ((4085, 4460, 14.5, 26), (4830, 4990, 13.4, 18), (5050, 5630, 13.6, 18), (5800, 6075, 14.4, 20), (6410, 6490, 12.6, 16)):
        for m in np.arange(a, b, every):
            q = np.array(M.off(m, l), float); k += 1; s0, w0 = M.find(*q)[:2]
            if abs(w0 - l) > 1.5 or any(z['s'] - 11 < m < z['s'] + 11 for z in AV['streets'] if z['side'] == 1) or any(C.inside(q[0], q[1], h[2]) for h in C.houses(M)): continue
            put('tk_andon', m, 1, l, .3, scale=1.15); CB['lightSpots'].append({'atM': round(float(m), 1), 'side': 'right', 'lat': l + 3, 'r': 22, 'p': .40, 'color': '#ffdba8'})
            for d in (3.4, 5.6, 7.8, 10.0): put('satsuki' if (k + int(d)) % 5 else 'iwa', m + d, 1, l + (.9 if int(d) % 2 else -.2) + .6, .4, rot=R.randrange(360), scale=round(R.uniform(1.1, 1.5), 2))
    for m in range(3310, 3990, 34):      # (under the cherries)
        for sd in (-1, 1): CB['lightSpots'].append({'atM': m + (sd > 0) * 17, 'side': 'left' if sd < 0 else 'right', 'lat': 13, 'r': 18, 'p': .22, 'color': '#ffd0c0'})
    CB['areas'].insert(0, {'drop': True, 'pts': [M.ll(*M.off(m, l)) for m, l in ((6420, 18), (6475, 18), (6475, 60), (6420, 60))]})      # (a lone brown box on the park's lawn)
    for m, l in ((6428, 18), (6446, 20), (6466, 18)): put(f'tk_bed{int(m) % 3}', m, 1, l, 3, rot=0)
    # the railing of the moat round its inner bend: one length after another by their own places, none over the next
    L = [z for z in S['place'] if z['asset'] == 'jp_saku' and z.get('side') == 'left' and 5400 <= z.get('atM', 0) <= 5560]; S['place'] = [z for z in S['place'] if z not in L]; lat = lambda m: float(np.interp(m, [z['atM'] for z in sorted(L, key=lambda z: z['atM'])], [z['lateralM'] for z in sorted(L, key=lambda z: z['atM'])])); m = 5404.0
    while m <= 5551:
        S['place'].append({**L[0], 'atM': round(m, 1), 'lateralM': round(lat(m), 2)}); q = np.array(M.off(m, -lat(m)), float); m += 9
        while np.hypot(*(np.array(M.off(m, -lat(m)), float) - q)) < 11.95: m += .1
    # ---- the finish looks at the clock gate: ahead when a ride stops at the lap's end; laps stop 40 m past their line, beyond the gate, so there the camera turns round to it
    q = np.array(M.off(60, 0), float) - M.off(8, 0); S['finishView'].update(bearingDeg=round(math.degrees(math.atan2(q[0], -q[1])) % 360), turnDeg=12, liftM=2.5, pitchDeg=12, pushM=-8, arcUpM=2); S['finishView']['lap'] = {'bearingDeg': (S['finishView']['bearingDeg'] + 180) % 360, 'pushM': -28, 'liftM': 3, 'pitchDeg': 14}
    T['fade'] = 1      # (a thing's two models dissolve into each other)
    api['old'] = n

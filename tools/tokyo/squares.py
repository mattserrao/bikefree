"""[tokyo treatment, 24 Dec 2026] The big junctions as city squares (owner, 24 Dec): black pines, beds in a granite kerb, low stone lamps, benches, a police box, people about. Nothing where a street leaves, a house stands or water lies."""
import json, math, os, random
import numpy as np
from . import C, M
from .road import SKIP

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
AT = [(325, 52), (790, 78), (1180, 40), (1465, 62), (1575, 46), (1675, 66), (1880, 40), (2060, 70), (2235, 74), (4035, 62), (4080, 40), (4480, 40)]      # the corner, how far each way
FULL = [(-1, 300), (352, 776), (1070, 1395)]      # (houses to the pavement's back; the race's people)


class Room:
    """where something may stand"""
    def __init__(s, S):
        s.H = [q for q in C.houses(M)]; s.ST = S['avenue']['stretches']; s.J = [(np.array(q['way']), min(q['hw'], 6), q['L']) for q in json.load(open(os.path.join(HERE, 'junctions.json'))) if q['s'] not in SKIP]; s.on = []
        s.W = [np.array([M.xy(a, b) for a, b in q['ring']]) for q in json.load(open(os.path.join(ROOT, 'tools/sources/moats-tokyo.json')))]
    def edge(s, m, sd): q = next((q for q in s.ST if q['fromM'] <= m < q['toM']), s.ST[-1]); return q['left'] + q['walkL'] if sd < 0 else q['right'] + q['walkR']
    def free(s, p, r, gap=None, out=.4):
        m, l = M.find(*p)[:2]
        if abs(l) < s.edge(m, 1 if l > 0 else -1) + r * .5 + out: return False
        if any(math.hypot(p[0] - x, p[1] - z) < (R + r if gap is None else gap) for x, z, R in s.on): return False
        for w, hw, L in s.J:      # the streets that leave, their pavements too
            a, b = w[:-1], w[1:]; v = b - a; t = np.clip(((p - a) * v).sum(1) / ((v ** 2).sum(1) + 1e-9), 0, 1); d = np.hypot(*(a + v * t[:, None] - p).T); i = int(d.argmin())
            if d[i] < hw + 2.6 + r * .8: return False
        if any(math.hypot(p[0] - x, p[1] - z) < R + r and (C.inside(p[0], p[1], q) or np.hypot(*(q - p).T).min() < r + .6) for x, z, q, R in s.H): return False
        for w in s.W:
            if C.inside(p[0], p[1], w) or np.hypot(*(w - p).T).min() < r + 1.5: return False
        return True
    def take(s, p, r): s.on.append((float(p[0]), float(p[1]), r))


def apply(S, api):
    R = random.Random(1912); G = Room(S); T = S['street']; n = {'bed': 0, 'andon': 0, 'pine': 0, 'bench': 0}; pines = []
    # the island police boxes keep their ground
    for q in T['items']:
        if q['asset'] in ('koban', 'chika', 'busstop') and 'atM' in q: sd = -1 if q['side'] == 'left' else 1; G.take(M.off(q['atM'], sd * (G.edge(q['atM'], sd) - 1)), 4)
    put = lambda a, m, sd, l, r, rot=0, **o: T['items'].append({'asset': a, 'atM': round(m, 1), 'side': 'left' if sd < 0 else 'right', 'lat': round(l, 2), 'r': r, 'rot': rot, **o})
    for s0, w in AT:
        for sd in (-1, 1):
            for row, first in ((0, True), (1, False), (2, False)):
                m = s0 - w + (row % 2) * 7
                while m <= s0 + w:
                    if any(a <= m <= b for a, b in FULL): m += 6; continue
                    l = G.edge(m, sd) + (3.0, 10.5, 19.5)[row]; p = np.array(M.off(m, sd * l)); near = M.find(*p)[1]
                    if abs(near) < l - 1.2: m += 6; continue      # (inside a bend: it belongs to the other leg)
                    if first:
                        if G.free(p, 4.6, out=.1 - 2.3): put(f"tk_bed{n['bed'] % 3}", m, sd, l, 3.4); G.take(p, 5.2); n['bed'] += 1; m += 15; continue
                        if G.free(p, 1.0, out=-.2): put('tk_andon', m, sd, l - 1.2, .4); G.take(p, 2.6); n['andon'] += 1
                        m += 7; continue
                    if G.free(p, 2.2): pines.append((m, sd, l)); G.take(p, 6.4); n['pine'] += 1; m += 15
                    elif row == 1 and G.free(p, 1.0): put('tk_andon', m, sd, l, .4); G.take(p, 2.2); n['andon'] += 1; m += 6
                    else: m += 5
            # a bench and a lamp between the beds
            for m in np.arange(s0 - w + 7.5, s0 + w, 15.0):
                if any(a <= m <= b for a, b in FULL): continue
                l = G.edge(m, sd) + 2.6; p = np.array(M.off(m, sd * l))
                if abs(M.find(*p)[1]) > l - 1.2 and G.free(p, 1.2, out=-1.0): put('bench', m, sd, l, 1); G.take(p, 1.8); n['bench'] += 1
    S['streetPeople']['zones'] += [{'fromM': m - w, 'toM': m + w, 'per100': 9, 'walk': [1.6, 4]} for m, w in ((325, 22), (790, 34), (1465, 40), (1675, 40), (2060, 40), (2235, 34))]
    # the squares' own light, from the houses and lamps round them
    S['cityBlocks']['lightSpots'] = [{'atM': m, 'side': 'left' if sd < 0 else 'right', 'lat': round(G.edge(m, sd) + 11, 1), 'r': 34, 'p': .42, 'color': '#ffdcae'} for s0, w in AT for m in (s0 - w * .55, s0 + w * .55) for sd in (-1, 1) if not any(a <= m <= b for a, b in FULL)]
    # the station's forecourt: two rows of low lamps from the kerb to the middle door, beds beside them, its front in light; no pine before it
    for l in range(22, 100, 11):
        for d in (-9, 9): put('tk_andon', 1301 + d, 1, l, .4)
    for l in (30, 52, 74):
        for d in (-19, 19): put(f'tk_bed{(l + d) % 3}', 1301 + d, 1, l, 3.4, rot=90)
    S['cityBlocks']['lightSpots'] += [{'atM': 1301 + d, 'side': 'right', 'lat': l, 'r': r, 'p': p, 'color': '#ffd9a4'} for d, l, r, p in ((0, 34, 34, .5), (0, 66, 34, .55), (-110, 104, 42, .7), (-55, 104, 42, .7), (0, 104, 42, .9), (55, 104, 42, .7), (110, 104, 42, .7), (-60, 50, 44, .32), (60, 50, 44, .32))]
    S['cityBlocks']['lightSpots'] += [{'atM': m, 'side': 'left' if sd < 0 else 'right', 'lat': round(G.edge(m, sd) + 2, 1), 'r': 26, 'p': .34, 'color': '#ffdcae'} for a, b, sides in ((1690, 2240, (-1, 1)), (2240, 2960, (1,)), (4560, 4960, (1,)), (6430, 6540, (-1, 1))) for m in range(a, b, 30) for sd in sides]
    S['cityBlocks']['lightSpots'] += [{'atM': q['s'], 'side': 'left' if q['side'] < 0 else 'right', 'lat': 15, 'r': 24, 'p': .3, 'color': '#ffdcae'} for q in S['avenue']['streets']]
    S['cityBlocks']['lightSpots'] += [{'atM': 4996 + d, 'side': 'right', 'lat': l, 'r': 30, 'p': p, 'color': '#ffdcae'} for d, l, p in ((-14, 7, .4), (14, 7, .4), (0, 26, .45), (0, 48, .35))]   # the dark crossing at km 5.0
    def before(q):
        if 'ring' not in q: return False
        s, l = M.find(*M.xy(*np.mean(np.array(q['ring']), 0)))[:2]; return 1190 < s < 1425 and l > 0
    S['treeRows'] = [q for q in S['treeRows'] if not before(q) and not (q.get('sides') == 'right' and 1180 < q.get('fromM', 0) < 1420 and q['toM'] < 1470)]      # (nor a street tree: the domes stand clear)
    S['cityBlocks']['areas'].append({'drop': True, 'pts': [M.ll(*M.off(m, l)) for m, l in ((6108, 28), (6140, 28), (6140, 52), (6108, 52))]})      # (a lone box on the park's lawn)
    # the spits of grass at the palace moat: pines, azaleas, stones, where there was bare turf
    k = 0
    for m in range(5700, 6480, 7):
        for l in (15.5, 21, 27, 34, 42):
            p = np.array(M.off(m, -l)); near = M.find(*p)
            if 5905 < m < 5990 or abs(near[1]) < l - 1.5 or not G.free(p, 1.2, out=1.0): continue
            k += 1
            if k % 3 == 0 and not 5820 < m < 6060: pines.append((m, -1, l)); G.take(p, 5.5)
            else: put('iwa' if k % 5 == 0 else 'satsuki', m, -1, l, .5, rot=R.randrange(360), scale=1.25); G.take(p, 2.6)
    n['spit'] = k
    # lamps down the streets that leave (they ran off into the dark)
    k = 0
    for q in S['avenue']['streets']:
        w = np.array(q['way']); D = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(w, axis=0).T))]); at = lambda a: np.array([np.interp(a, D, w[:, i]) for i in (0, 1)])
        for i, a in enumerate((24, 46, 68)):
            if a > min(q['L'], D[-1]) - 3: break
            p, u = at(a), at(a + 2) - at(a - 2); u /= np.hypot(*u); sd = 1 if i % 2 else -1; e = p + np.array([-u[1], u[0]]) * sd * (q['hw'] + .7); m, l = M.find(*e)[:2]
            if abs(l) < G.edge(m, 1 if l > 0 else -1) + 2: continue
            f = -np.array([-u[1], u[0]]) * sd; T['items'].append({'asset': 'lamp', 'atM': round(q['s'], 1), 'side': 'right', 'lat': 0, 'r': .1, 'xz': [round(float(e[0]), 2), round(float(e[1]), 2)], 'yaw': round(math.degrees(math.atan2(-f[0], -f[1])), 1), 'foot': False}); k += 1
    S['treeRows'] += [{'fromM': round(m, 1), 'toM': round(m + 1, 1), 'lateralM': round(l, 1), 'sides': 'left' if sd < 0 else 'right', 'everyM': 9, 'species': ['kuromatsu0' if i % 2 else 'kuromatsu1'], 'scale': round(R.uniform(.6, .84), 2)} for i, (m, sd, l) in enumerate(pines)]
    n['lamps'] = k; api['squares'] = n

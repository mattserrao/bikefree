"""Madrid's road: one carriageway from kerb to kerb. On Recoletos, Alcalá and the Gran Vía the two ways run 9 to 10 m apart: one street, each pass lays its own right-hand side ('t': the other pass runs on the left). Where they part
(Cibeles, Colón, the Paseo del Prado, Atocha) what lies between them is a garden. shut() finds where a kerb would stand in the other pass's road (as in tools/sydney/ground.py)."""
import json, os
import numpy as np
from . import RODE, lap

# from, to · right: kerb (m from the middle), pavement, what lies beyond · left: the same, or 't'
ST = [
    (0, 236, 5.2, 7.0, 'stone', 5.0, 3.2, 'lawn'),          # the last straight's end, Cibeles
    (236, 776, 5.0, 7.0, 'stone', 't'),                     # Recoletos, out
    (776, 1000, 5.2, 6.0, 'stone', 4.8, 1.6, 'lawn'),       # round Colón
    (1000, 1536, 5.0, 7.0, 'stone', 't'),                   # Recoletos, back
    (1536, 1692, 5.2, 7.0, 'stone', 5.0, 3.2, 'lawn'),      # Cibeles, into Alcalá
    (1692, 1960, 5.2, 7.0, 'stone', 't'),                   # Alcalá, up
    (1960, 2632, 5.0, 4.6, 'stone', 't'),                    # the Gran Vía, up
    (2632, 2792, 5.0, 6.0, 'stone', 4.6, 1.6, 'stone'),     # Callao
    (2792, 3488, 5.0, 4.6, 'stone', 't'),                    # the Gran Vía, down
    (3488, 3742, 5.2, 7.0, 'stone', 't'),                   # Alcalá, down
    (3742, 4236, 5.2, 5.6, 'stone', 5.0, 3.2, 'lawn'),       # the Salón del Prado, Neptuno
    (4236, 4856, 5.2, 7.0, 'stone', 5.0, 3.2, 'lawn'),       # the Paseo del Prado
    (4856, 5136, 5.2, 7.0, 'stone', 4.8, 1.8, 'lawn'),      # Atocha
    (5136, 6200, 5.2, 7.0, 'stone', 5.0, 3.2, 'lawn'),      # the Botanic Garden, the museum, home
]
END = 6087
def at(s): return next((q for q in ST if q[0] <= s < q[1]), ST[-1])
def shared(s): return at(s)[5] == 't'
def kerb(s, sd): q = at(s); return q[2] if sd > 0 else 9.0 if q[5] == 't' else q[5]
def walk(s, sd): q = at(s); return q[3] if sd > 0 else 0 if q[5] == 't' else q[6]


_F = None
def shut(s, sd):
    """would this side's kerb and pavement at s stand in the other pass's road?"""
    global _F; M = lap()
    if _F is None: FS = np.arange(0, M.end - 1, 4.0); _F = FS, np.array([M.at(q) for q in FS]), np.array([M.dir(q) for q in FS]), np.array([[kerb(q, -1), kerb(q, 1), shared(q)] for q in FS], float)
    FS, FX, FU, FK = _F; k, w = kerb(s, sd), walk(s, sd)
    if not w: return False
    far = (np.abs(FS - s) >= 60) & (np.abs(FS - s) <= END - 60)
    for l in (k - .2, k + w * .6):
        d = M.off(s, sd * l) - FX; a = (d * FU).sum(1); b = d[:, 0] * -FU[:, 1] + d[:, 1] * FU[:, 0]
        if (far & (np.abs(a) <= 2.1) & (b > -np.where(FK[:, 2] > 0, 4.4, FK[:, 0]) + .3) & (b < FK[:, 1] - .3)).any(): return True
    return False


def stretches():
    out, stops = [], []
    for q in ST:
        a, b = q[0], min(q[1], END + .5); l = (9.0, 0, 'none') if q[5] == 't' else q[5:8]; marks = [a]; was = None
        for s in np.arange(a, b, 5.0):      # (a stretch that begins and ends on whole fives: or a kerb can spike)
            now = tuple(shut(min(s + 2.5, b), sd) for sd in (-1, 1))
            if was is not None and now != was: marks.append(float(round(s / 5) * 5))
            was = now
        for u, v in zip(marks, marks[1:] + [b]):
            m = (u + v) / 2; L, R = (shut(m, sd) for sd in (-1, 1)); out.append(dict(fromM=u, toM=v, right=q[2], walkR=0 if R else q[3], beyondR='none' if R else q[4], left=l[0], walkL=0 if L else l[1], beyondL='none' if L else l[2]))
        stops += marks[1:]
    return out, stops


SKIP = {139.8, 146.1, 836.4, 881.1, 911.0, 962.2, 2464.3, 3494.9, 3528.0, 3539.8, 4157.6, 4158.4, 4192.3, 4194.3, 4199.8, 4232.0, 4495.2, 4846.6, 4923.2, 4937.2, 5004.3, 5069.0, 5771.5, 5800.1, 5807.6, 5840.6, 5982.1}      # (a street's other end, one that runs beside the ride, the squares' own lanes: gardens now)
CROSS = [320, 560, 1080, 1290, 1480, 1790, 2110, 2240, 2370, 2540, 2850, 3020, 3170, 3330, 3620, 3980, 4300, 4560, 4800, 5210, 5500, 5720, 5930]


def streets():
    out = []
    for q in sorted(json.load(open(os.path.join(os.path.dirname(__file__), 'junctions.json'))), key=lambda q: -q['L']):
        s, sd = round(q['s'] * RODE, 1), q['side']
        if q['s'] in SKIP or sd < 0 or shut(s, sd) or any(abs(o['s'] - s) < 26 for o in out): continue
        out.append({'s': s, 'side': sd, 'name': q['name'], 'hw': min(q['hw'], 5.2), 'L': q['L'], 'way': q['way'], 'cars': 1, **({'one': 1} if q['one'] else {})})
    return sorted(out, key=lambda q: q['s'])


def apply(S, api):
    z = lambda a, b, **o: {'fromM': a, 'toM': b, **o}; END_ = api['END']
    for k in ('andenes', 'buildingKit', 'homes', 'frontRow', 'treeRows'): S.pop(k, None)
    S['road'].update(one=1, summer=1, wear=.86, damp=[[0, .05], [2600, .10], [3400, .34], [4300, .5], [END_, .55]], surface='fresh', markings='fr', zones=[z(0, END_, surface='fresh', tone=1.08, warm=.03, edges=False, centre=0)]); S['road'].pop('tint', None)
    dash = lambda a, b, lat, on=3, every=9, w=.12: {'fromM': a, 'toM': b, 'lat': lat, 'on': on, 'every': every, 'w': w}
    st, stops = stretches()
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'chunkM': 640, 'asphalt': '#75757a', 'walk': '#b9ae9b', 'kerb': '#d9d2c4', 'stone': '#b8ab95', 'lawn': '#5a7539', 'paintTone': '#e2d2b0', 'cleanLawn': 1, 'junctions': [], 'crossings': CROSS, 'streets': streets(), 'stretches': st, 'stops': [],
                   'lines': [dash(a, b, -4.85, 10, 10.5, .13) for a, b in ((262, 752), (1012, 1512), (1710, 2622), (2806, 3722))] + [dash(a, b, l) for a, b, l in ((526, 752, .6), (1012, 1512, .6), (1710, 1994, .6), (2356, 2622, .6), (2806, 3722, .6), (4, 220, 0), (3770, 4850, 0), (5146, END_ - 4, 0))]}
    pv = lambda a, b, r, c='#b0a48f', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': 'plain', 'cellM': 5, 'mesh': False, **o}
    sand = lambda a, b, r: pv(a, b, r, '#b59f78')      # (rolled sand, as in the city's gardens, where the avenue's own lawn and stone, 22 m wide, leave off: a walk down the middle of the Paseo)
    S['paving'] = [sand(0, 236, 74), pv(236, 776, 40), sand(776, 1000, 60), pv(1000, 1536, 40), sand(1536, 1692, 60), pv(1692, 1960, 40), pv(1960, 2632, 22), pv(2632, 2792, 60), pv(2792, 3488, 22), pv(3488, 3742, 40), sand(3742, 6100, 62)]
    S['groundMesh'] = {'fineCells': 32, 'fineRoad': True, 'easeM': [10, 26]}; S['noGantryM'] = [120, 1700, 3480]; S['verge'].update(markers=None, poles=[], posts=[], debris=[]); S['streetFurniture'] = False


def middle(S, keep):
    """The garden between the two carriageways of the Paseo: a walk of stone flags down its middle, a lawn with a granite edge on either hand, cut every 40 m by a cross path; and lawns under the trees of the library and the Botanic Garden. keep: round places left free [(x, z), r]."""
    M = lap(); A = S['avenue']; A['asides'], A['lawns'] = [], []; H = M.X; free = lambda s, l: all(np.hypot(*(M.off(s, l) - np.array(p))) > r for p, r in keep)
    def gap(s): d = np.hypot(*(H - M.at(s)).T); return float(np.where(np.abs(M.D - s) > 300, d, 1e9).min())
    def out(s0, s1):      # how far out on the left a strip can be laid before the bend's inside folds it
        l = 21.8
        while l < 70 and (M.off(s1, -l - 2) - M.off(s0, -l - 2)) @ M.dir((s0 + s1) / 2) > .45 * (s1 - s0): l += 2
        return l
    s = 3800
    while s < 4600:      # rooms of 40 m, each with one width from end to end: the lawns' edges run straight, and step only at a cross path
        e = s + 40; Q = np.arange(s, e + 1, 5); g = min(gap(q) for q in Q); far = min(g - 21.8, min(out(a, a + 5) for a in Q[:-1]))
        if g - 44 > .5 and far > 22:
            [A['asides'].append({'fromM': float(q), 'toM': float(q) + 5, 'side': 'left', 'lat': [21.8, round(min(max(gap(q), gap(q + 5)) - 21.6, out(q, q + 5)), 1)], 'kind': 'stone', 'onGround': 1}) for q in Q[:-1] if min(max(gap(q), gap(q + 5)) - 21.6, out(q, q + 5)) > 22]
            for a, b in ((23.4, min(far - 1.6, g / 2 - 3.2)), (g / 2 + 3.2, g - 23.4)):
                u, v = s + 1.8, e - 1.8
                if b - a > 3 and b < far and all(free(q, -l) for q in np.linspace(u, v, 6) for l in (a, (a + b) / 2, b)): A['lawns'].append({'fromM': u, 'toM': v, 'side': 'left', 'lat': [round(a, 1), round(b, 1)], 'onGround': 1})
        s = e
    for a in (4480, 4520, 4560): A['lawns'].append({'fromM': a + 1.5, 'toM': a + 38.5, 'side': 'left', 'lat': [14.5, round(min(gap(q) for q in range(a, a + 41, 5)) - 14.5, 1)], 'onGround': 1})      # (where the two ways draw together: one raised lawn between them)
    for a in range(5780, 5890, 5): A['asides'].append({'fromM': a, 'toM': a + 5, 'side': 'left', 'lat': [21.8, round(min(out(a, a + 5), gap(a) / 2 + 4), 1)], 'kind': 'stone', 'onGround': 1})      # (where the way down bends round Neptune its own side folds: the rest of the floor from the way home)
    lawn = lambda a, b, l0, l1: A['lawns'].append({'fromM': a, 'toM': b, 'side': 'right', 'lat': [l0, l1]})
    for a, b in ((612, 672), (708, 772)): lawn(a, b, 13.6, 27)
    for a, b in ((604, 634), (746, 790)): lawn(a, b, 30, 62)
    for a in range(5150, 5430, 32): b = a + 28; (b < 5284 or a > 5296) and (lawn(a, b, 14.4, 23), b < 5300 or a > 5360 or 1) and lawn(a, b, 48, 66); (b < 5300 or a > 5358) and lawn(a, b, 26, 45)
    lawn(5700, 5752, 15, 30); lawn(5700, 5752, 33, 50); lawn(5440, 5478, 50, 74); lawn(5440, 5478, 77, 100)
    # the squares' floors on the right hand, flagged from the pavement out to the houses (the map's own dark setts begin 22 m out)
    st = [(q['s'] - q['hw'] - 3.5, q['s'] + q['hw'] + 3.5) for q in A['streets']]
    for a, b, wide in ((4, 236, 44), (780, 830, 40), (905, 996, 40), (1540, 1690, 62), (4160, 4232, 36), (5062, 5136, 40), (5444, 5700, 47), (5752, 5784, 34), (5784, 6080, 31)):
        s = a
        while s < b:
            e = min(b, s + 20)
            if not any(u < e and v > s for u, v in st): A['asides'].append({'fromM': s, 'toM': e, 'side': 'right', 'lat': [21.8, wide], 'kind': 'stone'})
            s = e

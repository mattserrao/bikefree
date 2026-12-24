"""Sydney's ground: one carriageway from kerb to kerb (the bridge and its approaches included), the streets that leave it, the old streets' houses and every other house off the map.

From the Art Gallery to Mrs Macquarie's Point and at the foot of Macquarie Street the ride meets its own other pass 8.6 m to its left, over the bridge 19 m: each pass lays its own right-hand side. Where the lap crosses itself no kerb may stand in the
other pass's road: shut() finds those places. It also rides under its own bridge: avenue "apartM"."""
import json, os
import numpy as np
from . import C, END, M, RIDE

# from, to · right: kerb (m from the middle), pavement, what lies beyond · left: the same ('t': the other pass runs there)
ST = [
    (0, 158, 6.2, 5.6, 'stone', 't'),                                # the foot of Macquarie Street
    (158, 214, 6.2, 5.6, 'stone', 6.2, 4.6, 'none'),
    (214, 600, 6.2, 5.6, 'stone', 6.2, 4.6, 'lawn'),                 # Macquarie Street, the gardens on the left
    (600, 705, 6.2, 5.0, 'stone', 6.2, 4.6, 'lawn'),
    (705, 1112, 5.6, 4.6, 'stone', 5.6, 4.0, 'lawn'),                # behind the hospital, the Domain on the left
    (1112, 1150, 5.6, 4.2, 'lawn', 5.6, 4.0, 'lawn'),
    (1150, 1196, 5.6, .35, 'lawn', 5.6, .35, 'lawn'),                # (where the way home meets it: a kerb and grass, no pavement cut to a point)
    (1196, 1232, 4.7, .35, 'lawn', 't'),
    (1232, 2498, 4.7, 3.4, 'lawn', 't'),                             # the Domain, out
    (2498, 2622, 5.4, 4.0, 'lawn', 4.4, 0, 'none'),                  # round the Point
    (2622, 3868, 4.7, 3.4, 'lawn', 't'),                             # the Domain, home
    (3868, 3905, 4.7, .35, 'lawn', 't'),
    (3905, 3934, 5.6, .35, 'lawn', 5.6, .35, 'lawn'),
    (3934, 3962, 5.6, 4.0, 'lawn', 5.6, 4.0, 'lawn'),
    (3962, 4060, 6.0, 4.4, 'lawn', 6.0, 4.4, 'lawn'),                # Prince Albert Road
    (4060, 4150, 6.4, 5.0, 'lawn', 6.4, 6.0, 'lawn'),
    (4150, 4306, 6.4, 5.0, 'lawn', 6.4, 6.0, 'stone'),
    (4306, 4392, 6.4, 5.0, 'lawn', 6.4, 6.0, 'lawn'),               # College Street: Hyde Park, the cathedral
    (4392, 4640, 6.2, 5.0, 'lawn', 6.2, 5.0, 'lawn'),                # Park Street through Hyde Park
    (4640, 4925, 5.6, 4.6, 'stone', 5.6, 4.6, 'stone'),
    (4925, 5052, 6.2, 6.4, 'stone', 6.2, 6.4, 'stone'),              # Town Hall
    (5052, 5905, 5.5, 4.4, 'stone', 5.5, 4.4, 'stone'),              # York Street
    (5905, 5950, 5.2, 3.6, 'stone', 5.2, 2.0, 'stone'),              # (here the way home leaves it)
    (5950, 6160, 5.2, 3.6, 'stone', 't'),
    (6160, 6726, 5.4, 2.6, 'lawn', 'b'),                             # up to the bridge
    (6726, 7728, 4.7, .5, 'none', 'b'),
    (7728, 8232, 5.4, 1.2, 'none', 'b'),
    (8232, 8322, 5.4, 1.2, 'none', 5.6, 1.0, 'lawn'),                # the turn, round a lawn
    (8322, 8792, 5.4, 1.2, 'none', 'b'),
    (8792, 9790, 4.7, .5, 'none', 'b'),
    (9790, 10352, 5.4, 2.6, 'lawn', 'b'),
    (10352, 10572, 5.2, 3.6, 'stone', 't'),
    (10572, 10625, 5.5, 4.0, 'stone', 5.5, 4.0, 'stone'),
    (10625, 10852, 5.5, 4.0, 'lawn', 5.5, 4.0, 'stone'),
    (10852, 11440, 5.5, 3.8, 'stone', 5.5, 3.8, 'stone'),            # Kent Street, Millers Point
    (11440, 11752, 5.0, 3.0, 'stone', 5.0, 3.0, 'none'),
    (11752, 12196, 5.6, 4.0, 'stone', 5.6, 4.6, 'stone'),            # Walsh Bay
    (12196, 12640, 5.4, 3.4, 'lawn', 5.4, 5.2, 'none'),              # Dawes Point, under the bridge
    (12640, 12688, 5.0, 3.6, 'stone', 5.0, 3.6, 'stone'),
    (12688, 12730, 4.5, .5, 'stone', 5.0, 3.6, 'stone'),              # (the bridge's pier stands at the kerb)
    (12730, 12846, 5.0, 3.6, 'stone', 5.0, 3.6, 'stone'),
    (12846, 13382, 4.6, 3.6, 'stone', 4.6, 3.6, 'stone'),            # George Street, The Rocks
    (13382, 13806, 6.4, 6.0, 'stone', 6.4, 6.4, 'stone'),            # Circular Quay
    (13806, 13868, 6.2, 5.6, 'lawn', 6.2, 5.6, 'stone'),
    (13868, 14026, 6.2, 5.6, 'lawn', 't'),
    (14026, END + 1, 6.4, 7.0, 'stone', 6.4, 6.4, 'stone'),          # to the line
]
# the old streets: from, to, sides, kerb, pavement, houses, walls (None: honey sandstone)
SANDY = ['#d9b98a', '#cfa877', '#e0c49a', '#c99f6e', '#dcc8a2', '#e6d4b0', '#d4b48a']
PAINTED = ['#f4ecda', '#d3e0de', '#f2d6b0', '#ecc7b2', '#f8f3e8', '#c8dac6', '#f0dda8', '#dccabd', '#f3e4d2']
OLD = [
    (222, 588, 'R', 6.2, 5.6, ['palace', 'sandstone', 'palace', 'victorian', 'sandstone'], None),
    (724, 1096, 'R', 5.6, 4.6, ['palace', 'sandstone', 'palace', 'cottage'], None),
    (4664, 4918, 'LR', 5.6, 4.6, ['sandstone', 'victorian', 'palace', 'woolstore', 'cornerpub'], None),
    (5062, 5187, 'R', 5.5, 4.4, ['market'], None),
    (5194, 5898, 'R', 5.5, 4.4, ['sandstone', 'victorian', 'palace', 'woolstore', 'cornerpub', 'bond', 'block70'], None),
    (5056, 5898, 'L', 5.5, 4.4, ['sandstone', 'victorian', 'palace', 'woolstore', 'cornerpub', 'bond', 'block70'], None),
    (5900, 6148, 'R', 5.2, 3.6, ['sandstone', 'palace', 'bond', 'victorian', 'woolstore'], None),
    (10362, 10562, 'R', 5.2, 3.6, ['palace', 'sandstone', 'victorian', 'cornerpub'], None),
    (11446, 11604, 'L', 5.0, 3.0, ['terrasse', 'cottage', 'terrasse3', 'terrasse'], PAINTED),
    (11446, 11598, 'R', 5.0, 3.0, ['cottage', 'terrasse', 'cornerpub', 'terrasse3'], PAINTED),
    (11628, 11746, 'R', 5.0, 3.0, ['bond', 'gables', 'cottage', 'woolstore'], None),
    (10868, 11432, 'LR', 5.5, 3.8, ['terrasse', 'terrasse', 'terrasse3', 'cornerpub', 'cottage'], PAINTED),
    (11764, 12186, 'L', 5.6, 4.6, ['shed', 'gables', 'shed'], ['#e9e0cc', '#dfe3da', '#e6d8bc', '#d5ddd6']),
    (11764, 12190, 'R', 5.6, 4.0, ['bond', 'gables', 'woolstore', 'bond'], None),
    (12858, 13376, 'LR', 4.6, 3.6, ['cottage', 'gables', 'cornerpub', 'bond', 'terrasse3', 'victorian'], None),
    (13412, 13668, 'R', 6.4, 6.0, ['palace', 'sandstone', 'cornerpub', 'victorian'], None),
]
on = lambda m: m if m > END else round(m * RIDE, 1)      # (both lists were read off the map)
ST = [(on(q[0]), on(q[1]), *q[2:]) for q in ST]; OLD = [(on(q[0]), on(q[1]), *q[2:]) for q in OLD]
BRIDGED = (6190, 10400)      # up here no street leaves: what the map has crosses underneath


def twin(s):
    d = np.hypot(*(M.X - M.at(s)).T); d[np.abs(M.D - s) < 80] = 1e9; return float(M.D[int(d.argmin())]), float(d.min())
def at(s): return next(q for q in ST if q[0] <= s < q[1])
def shared(s): return at(min(max(s, 0), END - .1))[5] in ('t', 'b')
def kerb(s, sd): q = at(s); return q[2] if sd > 0 else {'t': 4.4, 'b': 9.6}.get(q[5]) or q[5]
def walk(s, sd): q = at(s); return q[3] if sd > 0 else 0 if q[5] in ('t', 'b') else q[6]


FS = np.arange(0, END, 4.0); FX, FU, FY = np.array([M.at(s) for s in FS]), np.array([M.dir(s) for s in FS]), np.array([M.y(s) for s in FS]); FK = np.array([[kerb(s, -1), kerb(s, 1), shared(s)] for s in FS], float)
def shut(s, sd):
    """would this side's kerb and pavement at s stand in another pass's road (at the same height)?"""
    k, w = kerb(s, sd), walk(s, sd)
    if not w: return False
    far = (np.abs(FS - s) >= 60) & (np.abs(FS - s) <= END - 60) & (np.abs(FY - M.y(s)) <= 6)
    for l in (k + .3, k + w * .6):
        d = M.off(s, sd * l) - FX; a = (d * FU).sum(1); b = d[:, 0] * -FU[:, 1] + d[:, 1] * FU[:, 0]
        if (far & (np.abs(a) <= 2.1) & (b > -FK[:, 0] + .3) & (b < FK[:, 1] - .3) & ~((FK[:, 2] > 0) & (b < -4.2))).any(): return True
    return False


def stretches():
    out, stops = [], []
    for q in ST:
        a, b = q[0], min(q[1], END); l = {'t': (5.3 if q[0] > 5000 and q[0] < 11000 else 4.4, 0, 'none'), 'b': (9.6, 0, 'none')}.get(q[5]) or q[5:8]
        marks = [a]; was = None
        for s in np.arange(a + .5, b, 1.0):
            now = tuple(shut(s, sd) for sd in (-1, 1))
            if was is not None and now != was: marks.append(round(float(s) - .5, 1)); stops.append(marks[-1])
            was = now
        for u, v in zip(marks, marks[1:] + [b]):
            m = (u + v) / 2; L, R = (shut(m, sd) for sd in (-1, 1))
            out.append(dict(fromM=u, toM=v, right=q[2], walkR=0 if R else q[3], beyondR='none' if R else q[4], left=l[0], walkL=0 if L else l[1], beyondL='none' if L else l[2]))
    return out, stops


SKIP = {728.4, 2196.7, 2558.9, 3533.2, 3976.3, 4026.1, 4046.1, 13386.0}
def streets():
    J = json.load(open(os.path.join(C.ROOT, 'tools/sydney/junctions.json'))); out = []
    for q in sorted(J, key=lambda q: -q['L']):
        s, sd = round(q['s'] * RIDE, 1), q['side']
        if q['s'] in SKIP or 11460 < s < 11520 and sd < 0 or 5900 < s < 5930 or BRIDGED[0] < s < BRIDGED[1] or 12196 < s < 12640 or sd < 0 and shared(s) or shut(s, sd) or any(o['side'] == sd and abs(o['s'] - s) < 26 for o in out): continue
        out.append({'s': s, 'side': sd, 'name': q['name'], 'hw': min(q['hw'], 5.2), 'L': q['L'], 'way': q['way'], **({'one': 1} if q['one'] else {}), 'cars': 1})
    return sorted(out, key=lambda q: q['s'])


def apply(S, api):
    z = api['z']
    # ---- the old way goes: building kits, cracked paving, the models that stood by the road (what is worth keeping comes back in its own part)
    for k in ('buildingKit', 'homes', 'frontRow', 'treeRows'): S.pop(k, None)
    S['place'][:] = [q for q in S['place'] if q['asset'] in ('au_opera', 'au_bridge', 'au_brfence', 'au_flag', 'au_ferry', 'au_yacht', 'au_liner') and 'atM' not in q]
    S['scrub'] = {**S.get('scrub', {}), 'perHa': 0}; [b.update(front=True) for b in S['boards']]
    for b in S['bridges']: b.update(style='placed', halfM=17 if b['name'].startswith('Brad') else 24)      # (the approaches' own parapets, 5 m from the middle, stood in the new carriageway: tools/sydney/life.py sets others at its edge)
    S.pop('andenes', None); S['streetFurniture'] = False; S['verge'].update(markers=None, poles=[], posts=[], debris=[])
    A = S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'chunkM': 640, 'apartM': 14, 'openEnd': 1, 'asphalt': '#75757a', 'walk': '#a8a29a', 'kerb': '#c4b8a4', 'stone': '#b3aa9c', 'gravel': '#b9a68c', 'lawn': '#6f9142', 'junctions': [], 'sills': []}
    A['stretches'], A['stops'] = stretches(); A['streets'] = streets(); A['crossings'] = [236, 560, 4110, 4376, 4630, 5040, 5410, 5880, 10872, 11400, 12000, 13020, 13400, 13640]
    flat = {'surface': 'fresh', 'tone': 1.08, 'warm': 0, 'edges': False, 'centre': 0}
    S['road'].update(one=1, summer=1, wear=.84, damp=[[0, .06], [5000, .1], [9000, .3], [11000, .5], [END, .62]], surface='fresh', zones=[z(0, END, **flat)]); [S['road'].pop(k, None) for k in ('tint', 'markings')]; S['road']['markings'] = 'fr'
    L = A['lines'] = []
    for a, b in ((222, 1100), (3966, 4386), (4412, 4640), (4664, 4912), (5060, 5890), (10600, 11740), (11760, 12620), (12850, 13370), (13420, 13790), (14034, END - 70)): L.append({'fromM': a, 'toM': b, 'lat': 0, 'on': 3, 'every': 9, 'w': .12})
    for a, b in ((6, 150), (1210, 2480), (5960, 6150)): L.append({'fromM': a, 'toM': b, 'lat': -4.3, 'on': 3, 'every': 9, 'w': .12})
    for a, b in ((6200, 8200), (8350, 10330)): L += [{'fromM': a, 'toM': b, 'lat': l, 'on': 4, 'every': 12, 'w': .13} for l in (-3.2, -6.4, 2.9)]
    L += [{'fromM': 6200, 'toM': 8200, 'lat': l, 'on': 10, 'every': 10, 'w': .12} for l in (-9.36, -9.64)]      # (the two unbroken lines between the ways)
    # ---- the ground: held to the streets' own height, no hump through a pavement
    T = S['terrainBuild']; ride = [s for s in range(6, int(END) - 4, 14) if not 6735 < s < 9785]
    # ("maxCutM" also keeps each cut near its own piece of road: without it a point's side runs on to the edge of the map, and the low quays took the ridge down to 5 m)
    T['openSides'] = [{'points': [[*M.ll(*M.at(s)), round(M.y(s), 2), round(float(sd * M.right(s)[0]), 3), round(float(-sd * M.right(s)[1]), 3)] for s in run], 'outM': w, 'slope': .05, 'maxCutM': 90} for run in ([s for s in ride if s < 6735], [s for s in ride if s > 9785]) for sd, w in ((1, 46), (-1, 44))]
    pv = lambda a, b, r=30, c='#a59e93', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': 'plain', 'cellM': 5, **o}
    S['paving'] = [pv(0, 214, 62), pv(214, 600), pv(700, 1112, 12), pv(4150, 4306, 13), pv(4640, 5905), pv(5905, 6160, 14), pv(10352, 11440), pv(11440, 11752, 9), pv(11752, 12196), pv(12196, 12640, 9), pv(12640, 13390), dict(pv(13390, 13806, 74), mesh=False), pv(13806, 13850, 46), pv(13850, 14040, 26), dict(pv(14040, END + 9, 175), mesh=False)]
    grass = lambda a, b, r: dict(pv(a, b, r, '#6f9142'), pattern='lawn')      # (lawn over the map's bare or cobbled ground)
    for q in S['paving']: q['mesh'] = False      # (the ground itself takes the colour, and the lamps' light: the mesh of flags over it stays dark at night)
    S['paving'] += [grass(1112, 1212, 70), grass(3850, 3962, 60), grass(8206, 8332, 46), grass(9880, 10010, 34)]
    S['treeTileM'] = 640; from .sights import CLEAR; S['viewLanes'] = [*({'lat': la, 'lon': lo, 'widthM': r} for la, lo, r in CLEAR), {'fromM': 1850, 'toM': 3450, 'widthM': 13}, {'fromM': 12200, 'toM': 12620, 'widthM': 60}, {'fromM': 13350, 'toM': END, 'widthM': 70}]
    # ---- the old streets
    gaps = [[q['s'] - q['hw'] - 2.6, q['s'] + q['hw'] + 2.6, 'left' if q['side'] < 0 else 'right'] for q in A['streets']]; O = S['oldTown']; O['kit'] = ['models/town/town-rk.json', 'models/town/town-things.json']; O.update(dressed=True, wear=.15, reachM=520, thinShadow=True, seed=77, stretches=[])
    O['trims'] = [['#24402e', '#6b2a24'], ['#f0ece0', '#24402e'], ['#2a3a36', '#c9a24a'], ['#efe9da', '#7a2f2a'], ['#3a2a22', '#e6dcc8'], ['#26384a', '#c9a24a']]
    for a, b, sides, k, w, names, walls in OLD:
        for sd in sides: side = 'left' if sd == 'L' else 'right'; O['stretches'].append({'fromM': a, 'toM': b, 'sides': [side], 'roadM': k, 'walkM': w, 'slabs': False, 'pave': False, 'houses': names, **({'even': True} if names == ['market'] else {}), 'gaps': [[round(max(a, x), 1), round(min(b, y), 1), side] for x, y, d in gaps if d == side and y > a and x < b], **({'walls': walls} if walls else {})})
    for c in S['raceDay']['crowd']:      # (where the other pass runs on the left, nobody stands between the two)
        if shared((c['fromM'] + c['toM']) / 2) or shared(c['fromM']) or shared(c['toM'] - 1): c['sides'] = 'right'
    # ---- every other house: off the map
    S['places'].update(buildingsM=430, trimM=11.5)
    Q = lambda a, b, kind, **o: {'fromM': a, 'toM': b, 'kind': kind, **o}
    S['cityBlocks'] = {'seat': True, 'fine': True, 'dusk': .25, 'streetLight': 0, 'reliefM': 30, 'chunkM': 440, 'reachM': 700, 'reachFree': [[1200, 4100], [6500, 9900], [12200, 12620]], 'live': True, 'sky': {'top': '#3f78bc', 'horizon': '#f3dcb8'}, 'areas': [], 'special': [], 'sights': [], 'open': [z(1690, 2500, side='right', outM=300), z(1690, 2500, side='left', outM=300), z(2620, 3440, side='right', outM=300), z(2620, 3400, side='left', outM=300)], 'zones': [
        Q(0, 600, 'au-city'), Q(600, 1200, 'au-civic'), Q(1200, 3950, 'au-civic'), Q(3950, 4400, 'au-city', side='right'), Q(3950, 4400, 'au-civic', side='left'), Q(4400, 6190, 'au-city'), Q(6190, 7000, 'au-rocks'), Q(7000, 9500, 'au-flats'), Q(9500, 10352, 'au-rocks'), Q(10352, 10860, 'au-city'),
        Q(10860, 11760, 'au-terrace'), Q(11760, 12640, 'au-wharf'), Q(12640, 13400, 'au-rocks'), Q(13400, END + 1, 'au-city')]}
    # (what the map has over or on the ridden road: a station, a viaduct drawn as a house: gone, or the ride goes through its rooms)
    drop = S['cityBlocks']['areas']; line = [(s, M.off(s, l)) for s in range(0, int(END), 6) for l in (-kerb(s, -1) * .8, 0, kerb(s, 1) * .9)]; P = np.array([p for _, p in line])
    for x, z, pts, r in C.houses(M):
        near = np.nonzero(np.hypot(P[:, 0] - x, P[:, 1] - z) < r + 4)[0]
        hung = (lambda f: (11640 < f[0] < 11760 and 14 < f[1] < 92 or 11425 < f[0] < 11530 and 20 < f[1] < 40) and r > 20 or 11595 < f[0] < 11625 and f[1] < -60)(M.find(x, z))      # (houses on the lip of the cutting: their feet hung in the air)
        if (hung or any(C.inside(*P[i], pts) for i in near)) and (r < 75 or not any(a['pts'] == [] for a in drop)): drop.append({'pts': [M.ll(x + (a - x) * .7, z + (b - z) * .7)[:2] for a, b in pts] if hung else [M.ll(x + i, z + j)[:2] for i, j in ((-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5))], 'drop': True}); print(f'  off the road: a house {r / 1.5:.0f} m wide by', [round(float(v)) for v in M.find(x, z)])

"""The land and what grows on it: which trees stand in which chapter, the rock of the cliffs, the great wall and its waterfall, the painted floor of the valley. The ground itself: ground.py, once."""
import json, os
from . import plan, way

SEEN = json.load(open(os.path.join(os.path.dirname(__file__), 'seen.json')))
CH = dict(thorn=(0, 3250), ramps=(3250, 7150), red=(7150, 12450), tambach=(12450, 16050), terraces=(16050, 19280), wall=(19280, 21950), wood=(21950, 26300), iten=(26300, 28200))


def beside(m, lat, x=0.):
    """a place beside the road, also past its end (the road's last direction goes on)"""
    if m <= way.END: return way.at(m, lat)
    i = len(way.M) - 1; fx, fz = way.FX[i], way.FZ[i]; d = m - way.END; X, Z = way.X[i] + fx * d - fz * lat, way.Z[i] + fz * d + fx * lat; return way.latlon(X, Z)


def apply(S, api):
    END = api['END']; Z = S['vegetation']['zones']; V = S['vegetation']
    S['packs'] = ['savanna', 'kaap', 'italia', 'alps', 'andes', 'cordillera']
    # each height its own trees
    mix = {'thorn': {'umbrellathorn': .82, 'euphorbia': .18}, 'ramps': {'euphorbia': .62, 'umbrellathorn': .38}, 'red': {'umbrellathorn': .45, 'guamo': .40, 'euphorbia': .15}, 'tambach': {'gualanday': .42, 'guamo': .38, 'eucalipto': .20}, 'terraces': {'guamo': .6, 'umbrellathorn': .4}, 'wall': {'fevertree': .62, 'guamo': .38}, 'wood': {'pino': .62, 'cipresso': .38}, 'iten': {'gualanday': .35, 'roble': .45, 'cipresso': .20}}
    Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 900 if k != 'wood' else 700, 'share': .97, 'mix': mix[k]} for k, (a, b) in CH.items()]
    Z['bands'] = [{'maxM': 1330, 'mix': mix['thorn']}, {'maxM': 1620, 'mix': mix['ramps']}, {'maxM': 1980, 'mix': mix['red']}, {'maxM': 2090, 'mix': {'guamo': .6, 'umbrellathorn': .4}}, {'mix': mix['wood']}]; Z['broadleafMaxM'] = 0; Z['town'] = {'gualanday': .5, 'guamo': .5}
    Z['roles']['giants'] = 'umbrellathorn|euphorbia|eucalipto|fevertree|pino|cipresso|guamo'
    for f in ('alpineflowers', 'paintbrush', 'glacierlily', 'lupine', 'arnica', 'aster', 'fireweed', 'monkeyflower', 'beargrass', 'huckleberry', 'agapant', 'varklelie', 'botterblom', 'vygie', 'erica', 'ericawit'): Z['swap'][f] = 'geelgras'
    V['cover'] = ['geelgras', 'karoobos', 'geelgras', 'geelgras', 'karoobos', 'geelgras']; V['forestDensity'] = .46; S['keepClear'] = True
    S['scrub'] = {'kinds': {'thorn': 3, 'sage': 1}, 'perHa': 60, 'stones': .6, 'tufts': .5, 'tuftTint': [.92, .76, .44]}
    # no lone boxes in the grass: every house beside this road is placed by hand (places.py)      (python3 tools/drop_houses.py iten)
    S['homes'].update(map=False, villages=[], fields=[]); S['places']['none'] = [[.6042, 35.534, 60000]]; S['places']['lanes'] = False; S['places']['buildingsM'] = 60
    S['landPaint'] = {'file': 'textures/land/iten.webp', 'box': [.7480, .4680, 35.4900, 35.8000], 'dry': True, 'nearM': 3.9}
    # the cliffs: the road on a ledge of red rock, then hung over the two great drops
    RED, D1, D2 = plan.RED[0], plan.DROPS[0], plan.DROPS[1]
    BANDS = ('#9a5038', '#ad6444', '#8c4632', '#a8654a', '#a4583c', '#a86246', '#945038', '#ac6c50'); lay = []; y, k = 1400, 0
    while y < 2300: lay.append([y, BANDS[(k * 3) % 8]]); y += (9, 5, 13, 4, 11, 7, 15, 3)[k % 8]; k += 1      # (beds of red, rust and pale sandstone that run on level from one leg of the road to the next)
    S['rockCuts'] = [{'fromM': a, 'toM': b, 'side': 'left' if sd < 0 else 'right', 'footM': 6.6, 'maxM': h + 6, 'minM': .5, 'backM': 12, 'bedM': 1.7, 'jointM': 8, 'deepM': .8, 'color': '#8a4030', 'color2': '#b56a46', 'wet': 0, 'phone': .13, 'seed': i, 'wander': 1.2, 'bands': [q for q in lay if way.ele(a) - 20 < q[0] < way.ele(b) + h + 20]} for i, (a, b, sd, h) in enumerate(plan.ROCK)]
    S['rockCuts'][0]['plain'] = True; S.pop('ledge', None); S.pop('ledgeRock', None)
    # the great wall over the farms, and the water that comes down it
    a, b = plan.WALL; step = 430; W = []
    for k, m in enumerate(range(a, b - 60, step)):
        m1 = min(b, m + step + 30); h = way.head((m + m1) / 2); W.append({'from': list(way.at(m, -96)), 'to': list(way.at(m1, -96)), 'into': round((h - 90) % 360), 'reachM': 330, 'low': round(way.ele(m) + 60), 'high': round(way.ele(m) + 335), 'seed': 30 + k, 'wet': .15, 'color': '#864632', 'color2': '#b86c4a', 'rim': '#94503a', 'steep': 1.15, 'bare': True, 'merge': .5, 'bedM': 5.2, 'jointM': 19, 'deepM': 1.8, 'stepM': 4})
    for q in W: q['steep'] = 1.0
    # (the bluff that steps out after the fall stands nearer the road, and its near side looks down the road: rock left and right of the water)
    for k, m in enumerate((20965, 21235)): h = way.head(m + 140); W.append({'from': list(way.at(m, -38)), 'to': list(way.at(m + 300, -38)), 'into': round((h - 90) % 360), 'reachM': 150, 'low': round(way.ele(m) + 14), 'high': round(way.ele(m) + 335), 'seed': 50 + k, 'wet': .12, 'color': '#864632', 'color2': '#b86c4a', 'rim': '#94503a', 'steep': 1.0, 'bare': True, 'merge': .5, 'bedM': 5.2, 'jointM': 17, 'deepM': 1.9, 'stepM': 4})
    for k, (l0, l1) in enumerate(((-56, -104), (-157, -240))): h = way.head(plan.FALL); W.append({'from': list(way.at(plan.FALL - 50, l0)), 'to': list(way.at(plan.FALL - 50, l1)), 'into': round(h), 'reachM': 110, 'low': round(way.ele(plan.FALL) + 14), 'high': round(way.ele(plan.FALL) + 325), 'seed': 60 + k, 'wet': .3, 'color': '#864632', 'color2': '#b86c4a', 'rim': '#94503a', 'steep': 1.0, 'bare': True, 'merge': .4, 'bedM': 5.2, 'jointM': 14, 'deepM': 1.8, 'stepM': 3.6})
    W[0]['phone'] = .22; S['cliffFaces'] = W; q = SEEN['fall']; i = way.idx(plan.FALL); h = way.head(plan.FALL); L = [p for p in q['line'] if p[1] > q['line'][-1][1] + 24]; pts = [L[0]] + [p for j, p in enumerate(L[1:-1], 1) if j % 3 == 0] + [L[-1]]; n = len(pts)
    S['veilWall'] = [{'at': list(way.at(q['lipM'] + 2, -plan.FALL_LAT)), 'bearing': round((h + 180) % 360, 1), 'line': [[round(p[0] + (1.5 if k else -2), 1), p[1], round(12 + 17 * (k / (n - 1)) ** .8, 1)] for k, p in enumerate(pts)] + [[round(pts[-1][0] + 4.5, 1), round(q['line'][-1][1] - 26, 1), 31]]      # (its foot stands deep in the scree: no underside to be seen)
        , 'beds': 26, 'bankM': 20, 'jointM': 6, 'deepM': .9, 'color': '#6e4030', 'color2': '#a8694c', 'full': .95, 'fine': 1.45, 'seed': 9, 'phone': .26}]
    S['groundSteam'] = {'windDeg': 100, 'sunDeg': [44, 152], 'color': '#eef4f6', 'vents': [{'atM': round(q['lipM'] - pts[-1][0] - 6 + d), 'side': 'left', 'lat': plan.FALL_LAT + l, 'highM': 24, 'wideM': 20, 'thick': .55, 'puffs': 16, 'upM': 3} for d, l in ((0, -14), (-4, 2), (0, 16))], 'bursts': []}
    # the highland forest stands close: planted rows, a clearing at each farm and at the drop
    W_ = lambda a, b, side, lat, to, every, sp, sc=1.: {'fromM': a, 'toM': b, 'sides': side, 'lateralM': lat, 'latToM': to, 'everyM': every, 'species': sp, 'gap': .2, 'scale': sc}
    S['treeRows'] = [W_(21980, 24240, 'left', 10, 34, 9, ['pino0', 'cipresso0', 'pino1']), W_(21980, 24240, 'right', 15, 42, 9, ['pino0', 'pino1', 'cipresso1']), W_(25700, 26330, 'left', 10, 30, 10, ['pino0', 'cipresso0']), W_(12480, 13640, 'left', 9.5, 24, 34, ['gualanday0', 'guamo0'], .9), W_(12480, 13640, 'right', 9.5, 24, 38, ['guamo0', 'gualanday0'], .9), W_(27060, 27300, 'left', 24, 40, 24, ['roble0', 'gualanday0'], .9), W_(27100, 27700, 'left', 41, 74, 26, ['roble0', 'gualanday0', 'guamo0'], .8), W_(27100, 27700, 'right', 41, 74, 26, ['guamo0', 'roble0', 'gualanday0'], .8)]; S['treeTileM'] = 512
    # earth tracks that leave the road for a farm or the fields; and two rivers of sand, dry till the rains, that the road crosses on the plain
    T = lambda m, sd, reach, turn, w=3.4: {'atM': m, 'widthM': w, 'reachM': reach, 'roadM': 3.6, 'turn': turn, 'sides': [sd], 'bends': [[2.5, 23, m % 5]], 'color': '#a8664a', 'edge': '#7c5238', 'liftM': .06}
    S['dryCreeks'] = [{'atM': m, 'widthM': w, 'reachM': 230, 'roadM': 4.6, 'bends': [[14, 62, m % 3], [5, 24, 1]], 'color': '#dcb489', 'edge': '#9a5a3e', 'liftM': .08} for m, w in plan.SANDS] + [T(*q) for q in plan.TRACKS]
    # rails: low stone walls at the real drops, no steel
    S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'dropM': 2.5, 'openAtBuildingsM': 10, 'stones': ['#a88a6e', '#8f735a', '#7c6048'], 'hairpins': False, 'minRunM': 40} for a, b in ((3250, 7230), (RED[0], RED[1]), (12600, 14780), (D1[0] - 60, D1[1] + 60), (D2[0] - 60, D2[1] + 80), (26250, 26560))]
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((6980, 7280, 70), (9600, 9860, 95), (11180, 11380, 95), (13690, 14010, 120), (14120, 14380, 120), (plan.TOWN[0] - 60, plan.TOWN[1] + 60, 26), (D1[0] - 200, D1[1] + 120, 130), (20180, 20860, 60), (D2[0] - 120, D2[1] + 120, 130), (25660, 26360, 60), (26380, 26960, 130), (27040, 27700, 40))]
    from .ground_view import view; S['viewLanes'] += view()

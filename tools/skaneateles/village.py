"""The village: the blue inn over the lake, a brick street wall to wall, a park with the gazebo and the long white pier, the stone church, columned houses behind hedges on the shore; opposite, houses in a row behind picket fences."""
import math

from . import LAKE, shore
from .layout import BIG, HOMES, SHOPS

END_V = 1480


def kit(S):
    S.setdefault('roadKit', {'kit': 'models/skaneateles/street.json', 'lie': {'stonewall': 5, 'picket': 5, 'boardfence': 5, 'postfence': 5, 'hedge': 5}, 'items': []}); T = S['roadKit']['items']
    return lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 2), **o})


def edge(it, asset, a, b, side, lat, gaps=(), step=5.0, rot=0, **o):
    """pieces that meet, from a to b, none within gaps [(m, half width)]"""
    n = max(1, round((b - a) / step))
    for k in range(n):
        m = a + (b - a) * (k + .5) / n
        if not any(abs(m - g) < h for g, h in gaps): it(asset, m, side, lat, **({'rot': rot} if rot else {}), **o)


def big(it, a, b):
    for n, m, sd, lat, _, _, t, k in BIG:
        if a <= m < b: it(n, m, sd, lat, **({'rot': t} if t else {}), **({'scale': k} if k != 1 else {}), foot=False)


def homes(a, b): return [{'asset': n, 'atM': m, 'side': sd, 'offM': o, 'turn': 0} for m, sd, n, o in HOMES if a <= m < b]


def apply(S, api):
    it = kit(S); big(it, 0, END_V); [it(n, m, sd, 8.4 + 6.5, foot=False) for n, m, sd in SHOPS]
    # the pier, its water at y 0; boats at their buoys round it
    it('pier', 224, 'right', shore(224) - 3, y=LAKE, foot=False)
    for m, l, r in ((20, 150, 40), (52, 190, -30), (120, 118, 65), (150, 168, 20), (176, 96, -50), (262, 128, 75), (300, 175, 10), (360, 148, -35), (430, 130, 50), (500, 118, 25)): it('mooring', m, 'right', l, y=LAKE, rot=r, foot=False)
    it('heron', 196, 'right', shore(196) + 3, y=LAKE - .55, rot=100, foot=False, scale=.6); it('dock', 480, 'right', shore(480) - 3, y=LAKE, foot=False); it('dockb', 700, 'right', shore(700) - 3, y=LAKE, foot=False)
    from . import way
    W = way(); h = math.radians(W.head(4)); x, y = W.xy(0); la, lo = W.ll(x - math.sin(h) * 8.6, y - math.cos(h) * 8.6); it('startroad', 0, 'right', 0, ll=[la, lo], yaw=round(-math.degrees(h), 1), y=round(W.ele(0) - .02, 2), foot=False)
    # the park on the shore
    it('flagpole', 104, 'right', 13); it('hydrangeas', 104, 'right', 11); [it('hydrangeas', m, 'right', 9.6) for m in (20, 180, 300, 458, 540)]
    for m in (28, 88, 172, 206, 300, 370, 470, 500, 530): it('bench', m, 'right', 10.2, rot=180)
    for m in (40, 120, 200, 455, 515, 545): it('adirondack', m, 'right', max(14, shore(m) - 9))
    # lamps with their flower baskets down both sides
    for k, m in enumerate(range(16, 560, 24)): it('lamp', m, ('left', 'right')[k % 2], 4.4)
    for k, m in enumerate(range(590, END_V, 44)): it('lamp', m, ('left', 'right')[k % 2], 4.4)
    # the houses' edges: pickets and hedges on the left, hedges, walls and gates on the shore
    door = lambda sd: [(m, 2.6) for m, s, *_ in HOMES if s == sd]
    for a, b, k in ((444, 610, 'picket'), (650, 900, 'hedge'), (916, 1140, 'picket'), (1140, 1330, 'stonewall'), (1330, 1440, 'hedge')): edge(it, k, a, b, 'left', 8.6, door('left'))
    G = [(m, 3.6) for n, m, sd, *_ in BIG if sd == 'right' and 600 < m < END_V]; [it('gate', m, 'right', 9.0) for m, _ in G]
    for a, b, k in ((612, 712, 'hedge'), (712, 790, 'stonewall'), (790, 870, 'picket'), (966, 1050, 'stonewall'), (1050, 1150, 'hedge'), (1160, 1240, 'picket'), (1240, 1330, 'hedge'), (1330, 1380, 'picket')): edge(it, k, a, b, 'right', 9.0, [(m, 5.2) for m, _ in G] + door('right'))
    edge(it, 'boardfence', 872, 964, 'right', 9.4)      # between them the lawn lies open: the lake
    it('mailboxes', 905, 'left', 6.6); it('mailboxes', 1335, 'left', 6.6)
    # pavements
    av = [{'fromM': a, 'toM': b, 'left': 3.05, 'right': 3.05, 'walkL': l, 'walkR': r, 'beyondL': bl, 'beyondR': 'bank'} for a, b, l, r, bl in ((0, 215, 3.6, 2.8, 'bank'), (215, 315, 5.0, 2.8, 'none'), (315, 440, 5.0, 5.0, 'none'), (440, END_V, 2.2, 2.2, 'bank'))]
    S['avenue'] = {'smooth': 1, 'chunkM': 640, 'openEnd': 1, 'asphalt': '#6f6e6b', 'walk': '#a86a54', 'kerb': '#c9c5ba', 'stone': '#b9b4a8', 'lawn': '#5f8236', 'junctions': [], 'crossings': [212, 318, 436, 604], 'streets': [], 'stops': [0, END_V, 21790], 'stretches': av}
    S.pop('oldTown', None); S['paving'] = []; S['frontRow'] = {'sets': []}; S['streetFurniture'] = False; S['andenes'] = {'zones': []}
    S['homes']['place'] = homes(0, 99999); S['homes'].pop('map', None); S['homes'].update(walls=['#f3f1ea', '#dfe6e6', '#efe4c4', '#b9c9d2', '#f6f3ea', '#c9d4c0', '#ecd9b0', '#f3f1ea', '#a9bcc6'], wear=.02, yards=False)
    row = api['row']; mp = ('amaple0', 'amaple1')
    S['treeRows'] = [row(452, 1470, 10.6, 'left', mp, 27, scale=.8), row(620, 870, 12.5, 'right', ('aoak0', 'amaple0'), 39, scale=.85), row(975, 1470, 12.5, 'right', ('amaple1', 'aoak0'), 41, scale=.85), row(0, 210, 40, 'left', ('amaple0', 'aoak0', 'sycamore0'), 14), row(460, 1470, 46, 'left', ('amaple0', 'aoak0', 'tulip0'), 15), row(640, 1400, 62, 'right', ('sycamore0', 'amaple1'), 74),
                     row(152, 212, 21, 'right', ('sycamore0',), 45, scale=.8), row(446, 560, 14, 'right', ('amaple0',), 54, scale=.7)]

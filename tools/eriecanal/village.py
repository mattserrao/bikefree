"""Camillus, a canal village: brick and clapboard shops wall to wall on the bend, the white church, the mill and the canal warehouse closing each short street, boats in the basin; then porches, an octagon house and a cobblestone one under gold maples, corn shocks and pumpkins at the gates."""
import math
from . import WATER, ahead, way
from .layout import BIG, ENDS, HOMES, SHOPS
from .water import BASIN, kit
END_V = 1500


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
def doors(sd, a, b): return [(m, 3.4) for m, s, *_ in HOMES if s == sd and a <= m <= b]


def yards(it, a, b, side, lat=8.4):
    """each house its own front: a picket, a hedge, a stone wall by turns, open at the gate, something of the season beside it"""
    H = sorted((m, n) for m, s, n, o in HOMES if s == side and a <= m <= b)
    for i, (m, n) in enumerate(H):
        lo = max(a, (H[i - 1][0] + m) / 2 if i else m - 17); hi = min(b, (H[i + 1][0] + m) / 2 if i + 1 < len(H) else m + 17); lo, hi = max(lo, m - 19), min(hi, m + 19); k = ('picket', 'hedge', 'picket', 'stonewall')[(i + (side == 'left')) % 4]; edge(it, k, lo, hi, side, lat, [(m, 2.6)])
        if i % 2 == 0: it('porchdress', m + 3.6, side, lat + .4, rot=(i * 40) % 90 - 45)
        if i % 5 == 3: it('scarecrow', m - 4.5, side, lat + 2.2)


def apply(S, api):
    it = kit(S); big(it, 0, END_V + 300); W = way(); [it(n, m, sd, 8.4 + 6.5, foot=False) for n, m, sd in SHOPS]
    for n, m, d, r, _, _, t, k in ENDS: (la, lo), yaw = ahead(m, d, r, t); it(n, m, 'right', 0, ll=[la, lo], yaw=yaw, y=round(W.ele(m + 25) - .1, 2), foot=False)
    (la, lo), yaw = ahead(236, 60, -4.9); it('millwheel', 236, 'right', 0, ll=[la, lo], yaw=yaw, spin={'rpm': 3.2, 'axis': 'z', 'up': 2.2}, foot=False)
    h = math.radians(W.head(4)); x, y = W.xy(0); la, lo = W.ll(x - math.sin(h) * 8.6, y - math.cos(h) * 8.6); it('startroad', 0, 'right', 0, ll=[la, lo], yaw=round(-math.degrees(h), 1), y=round(W.ele(0) - .02, 2), foot=False)
    # the boat basin: a stone quay, two boats for the festival, barrels
    for k in range(6): it('quay', 303 + k * 10, 'right', 8.9, y=round(BASIN + 1.15, 2), foot=False)
    it('boathay', 318, 'right', 13.4, face='along', y=BASIN, foot=False); it('boatpumpkin', 342, 'right', 20.5, face='along', y=BASIN, foot=False); it('mule', 288, 'right', 10.6, rot=30); it('hayrack', 296, 'right', 17, rot=-20); edge(it, 'boardfence', 304, 366, 'right', 31); it('shocks', 350, 'right', 34); it('porchdress', 310, 'right', 29)
    # lamps, benches, pavements
    for k, m in enumerate(range(22, 300, 22)): it('lamp', m, ('left', 'right')[k % 2], 4.5 if m != 176 else 5.0)
    for k, m in enumerate(range(400, END_V, 46)): it('lamp', m, ('left', 'right')[k % 2], 4.5)
    for m in (54, 92, 128): it('bench', m, 'right', 7.4)
    for m in (70, 112): it('bench', m, 'left', 7.4)
    for m in (308, 330): it('bench', m, 'right', 6.6, rot=180)
    it('flagpole', 196, 'left', 9.5); [it('flagline', m, 'right', 6.4) for m in (196, 208, 220)]; it('porchdress', 188, 'right', 9.5); it('hayrack', 214, 'left', 12, rot=20); it('stallcider', 226, 'right', 11); it('stallpumpkin', 236, 'right', 11.4)
    edge(it, 'boardfence', 176, 246, 'left', 9.0, [(214, 7)]); yards(it, 276, 376, 'left'); yards(it, 404, 1480, 'left'); yards(it, 476, 1480, 'right'); edge(it, 'picket', 432, 474, 'right', 8.6, [(452, 3)]); [it('porchdress', m, 'right', 9.4) for m in (447, 1006)]; it('porchdress', 516, 'left', 9.0); it('mailboxes', 912, 'left', 6.5); it('mailboxes', 1408, 'left', 6.5)
    for a, b in ((612, 668), (984, 1036)): edge(it, 'stonewall', a, b, 'right', 9, [(640, 3.6), (1010, 3.4)])
    [it('hydrangeas', m, sd, 4.4, scale=.8) for m in (1498.6, 1500.4) for sd in ('left', 'right')]
    # past the last house: the farm by the lane down to the canal
    edge(it, 'boardfence', 1500, 1640, 'right', 8.6, [(1590, 5)] ); edge(it, 'postfence', 1500, 1590, 'left', 8.4); [it('goldbale', m, 'right', l, rot=r, scale=1.15) for m, l, r in ((1690, 17, 20), (1704, 26, 70), (1722, 16, 40))]; it('shocks', 1760, 'left', 13); it('shocks', 1784, 'left', 20)
    av = [{'fromM': a, 'toM': b, 'left': 3.05, 'right': 3.05, 'walkL': l, 'walkR': r, 'beyondL': bl, 'beyondR': br} for a, b, l, r, bl, br in ((0, 160, 5.0, 5.0, 'none', 'none'), (160, 295, 2.8, 4.0, 'bank', 'bank'), (295, 370, 2.8, 5.0, 'bank', 'none'), (370, END_V, 2.2, 2.2, 'bank', 'bank'))]
    S['avenue'] = {'smooth': 1, 'chunkM': 640, 'openEnd': 1, 'asphalt': '#6f6e6b', 'walk': '#a5755c', 'kerb': '#c9c5ba', 'stone': '#b08a72', 'lawn': '#7a8238', 'junctions': [], 'crossings': [30, 164, 300, 396], 'streets': [], 'stops': [0, END_V, 24060], 'stretches': av}
    S.pop('oldTown', None); S['paving'] = []; S['frontRow'] = {'sets': []}; S['streetFurniture'] = False; S['andenes'] = {'zones': []}
    S['homes']['place'] = homes(0, 99999); S['homes'].pop('map', None); S['homes'].update(walls=['#f3f1ea', '#efe4c4', '#d9c9a0', '#b9c9d2', '#f6f3ea', '#c9d4c0', '#ecd9b0', '#c98a5a', '#a9bcc6'], wear=.02, yards=False)
    row = api['row']; mp = ('amaple0', 'tulip0', 'amaple1')
    S['treeRows'] = [row(404, 1470, 10.6, 'left', mp, 29, scale=.8), row(490, 1470, 10.6, 'right', ('tulip0', 'amaple0'), 33, scale=.8), row(400, 1470, 46, 'left', ('amaple0', 'aoak0', 'tulip0'), 17), row(500, 1470, 48, 'right', ('aoak0', 'amaple1', 'awalnut0'), 18), row(170, 290, 34, 'left', ('amaple0', 'tulip0'), 12), row(300, 366, 40, 'right', ('amaple1', 'tulip0', 'amaple0'), 13, latToM=52), row(0, 26, 24, 'both', ('amaple0', 'aoak0'), 9), row(1500, 1760, 40, 'left', ('aoak0', 'amaple0'), 20), row(1700, 1880, 10, 'left', ('amaple1', 'amaple0'), 22)]

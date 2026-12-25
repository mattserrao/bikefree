"""Where the large things stand: (model, metre, side, how far its middle lies from the road's middle, half its width, half its depth, degrees turned, scale). ground.py levels a seat under each; village.py, lakeside.py and hills.py put them there."""
from . import way

W_ = {'shopa': 9.0, 'shopb': 7.2, 'shopc': 10.4, 'shopd': 7.8, 'shope': 8.4, 'shopf': 9.6, 'shopg': 8.0, 'shoph': 7.4}
FRONT = 8.4      # the shops' front wall


def rowof(names, m0, m1, side):
    """shops wall to wall along the bend, from m0 on, none past m1 → [(name, metre)]"""
    import math
    w = way(); s = 1 if side == 'right' else -1; out = []; m = m0; prev = None; k = 0
    while True:
        n = names[k % len(names)]
        if prev:
            need = (W_[prev] + W_[n]) / 2 + .02; p = w.xy(out[-1][1], s * FRONT); m = out[-1][1] + 2
            while math.hypot(w.xy(m, s * FRONT)[0] - p[0], w.xy(m, s * FRONT)[1] - p[1]) < need or m - out[-1][1] < 3: m += .1
        if m + W_[n] / 2 > m1: return out
        out.append((n, round(m, 1))); prev = n; k += 1


SHOPS = [(n, m, 'left') for n, m in rowof(['shopa', 'shopd', 'shopb', 'shopc', 'shoph', 'shopg', 'shopf', 'shope'], 224, 436, 'left')] + [(n, m, 'right') for n, m in rowof(['shopf', 'shope', 'shopa'], 318, 350, 'right') + rowof(['shoph', 'shopc', 'shopd', 'shopb', 'shopg'], 388, 440, 'right')]
def _ends(q):      # the first and last house of a row show their painted end walls
    out = []
    for i, (n, m, sd) in enumerate(q): lone = any(j < 0 or j >= len(q) or q[j][2] != sd or abs(q[j][1] - m) > 14 for j in (i - 1, i + 1)); out.append((n + 'end' if lone and n in ('shopa', 'shopf', 'shoph', 'shopg') else n, m, sd))
    return out


SHOPS = _ends(SHOPS)
BIG = [
    # the village
    ('inn', 112, 'left', 23, 16, 13, 0, 1), ('gazebo', 142, 'right', 17.5, 5.4, 6, 0, 1), ('icecream', 262, 'right', 13.5, 4, 4, 0, 1), ('stjames', 585, 'right', 25, 10, 13, 0, 1),
    ('templehouse', 672, 'right', 31, 15, 11, 0, 1), ('towerhouse', 752, 'right', 29, 9, 9, 0, 1), ('cupolahouse', 828, 'right', 30, 8.5, 9, 0, 1), ('towerhouse', 1006, 'right', 32, 9, 9, 0, 1.08), ('templehouse', 1096, 'right', 34, 15, 11, 0, 1), ('cupolahouse', 1282, 'right', 32, 8.5, 9, 0, 1.05),
    # summer houses: the great ones down at the water, seen over their lawns; others across the road
    ('templehouse', 1770, 'right', 225, 15, 11, 0, 1.25), ('cupolahouse', 2420, 'right', 200, 8.5, 9, 0, 1.3), ('towerhouse', 2880, 'right', 190, 9, 9, 0, 1.3), ('cupolahouse', 3620, 'right', 170, 8.5, 9, 0, 1.2),
    ('cupolahouse', 1905, 'left', 32, 8.5, 9, 0, 1), ('templehouse', 2570, 'left', 36, 15, 11, 0, 1), ('towerhouse', 3010, 'left', 30, 9, 9, 0, 1), ('dairybarn', 3720, 'left', 44, 12, 16, 58, .72),
    # Field Days: the village's fair on the lawn below the last houses
    ('ferrislegs', 1672, 'right', 58, 9, 6, 62, 1), ('carouseltop', 1716, 'right', 40, 7, 7, 0, 1),
    # the water's edge
    ('dinghies', 4800, 'right', 17, 10, 3, 0, 1.15), ('dinghies', 4826, 'right', 27, 10, 3, 0, 1.15), ('marquee', 2130, 'right', 34, 12, 6, 0, 1.2), ('cottage', 4870, 'right', 32, 5, 7, 0, 1.1), ('cottage', 4620, 'left', 22, 5, 7, 0, 1), ('cottage', 4668, 'left', 23, 5, 7, 0, 1), ('cottage', 5130, 'right', 24, 5, 7, 0, 1), ('cottage', 5178, 'right', 24, 5, 7, 0, 1), ('towerhouse', 5290, 'left', 30, 9, 9, 0, 1), ('cottage', 5760, 'right', 26, 5, 7, 0, 1), ('cottage', 5806, 'right', 28, 5, 7, 0, 1), ('cottage', 6170, 'right', 26, 5, 7, 0, 1), ('cottage', 6290, 'left', 24, 5, 7, 0, 1), ('cupolahouse', 5985, 'left', 32, 8.5, 9, 0, 1),
    # vineyards
    ('tasting', 7060, 'left', 38, 11, 17, 24, 1), ('cupolahouse', 7730, 'left', 40, 8.5, 9, 0, 1.1), ('honeyhouse', 8330, 'left', 26, 5, 7, 20, .9), ('cottage', 9010, 'left', 24, 5, 7, 0, 1),
    # farms and Borodino
    ('dairybarn', 10960, 'left', 42, 14, 18, 40, 1), ('silos', 10986, 'left', 62, 9, 5, 0, 1), ('dairybarn', 12080, 'right', 46, 14, 18, -40, .9), ('silos', 12050, 'right', 62, 9, 5, 0, .9), ('hamletchurch', 13235, 'left', 23, 5, 8, 0, 1.25), ('shope', 13200, 'right', 17, 5, 8, 0, 1), ('shopb', 13290, 'right', 17, 4.5, 8, 0, 1),
    ('dairybarn', 14330, 'left', 44, 12, 16, 50, .8), ('silos', 14352, 'left', 60, 8, 5, 0, .8),
    # orchard, maples, Bacon Hill
    ('dairybarn', 16960, 'left', 40, 12, 15, 36, .75), ('sugarhouse', 18930, 'left', 24, 6, 8, 18, 1.15), ('dairybarn', 20260, 'left', 46, 14, 18, 40, .95), ('silos', 20290, 'left', 66, 9, 5, 0, 1), ('dairybarn', 21480, 'left', 52, 14, 18, 30, .9)]
# the region's own houses (models/homes ne_*): metre, side, model, how far its front stands from the road
HOMES = [(m, 'left', n, o) for m, n, o in ((470, 'ne_victorian', 13), (498, 'ne_colonial', 14), (526, 'ne_capecod', 13), (556, 'ne_victorian', 14), (584, 'ne_farmhouse', 13), (664, 'ne_colonial', 15), (694, 'ne_victorian', 14), (724, 'ne_capecod', 14), (752, 'ne_farmhouse', 14), (782, 'ne_colonial', 15), (812, 'ne_victorian', 14), (842, 'ne_capecod', 14), (872, 'ne_farmhouse', 14),
         (930, 'ne_colonial', 15), (962, 'ne_victorian', 14), (994, 'ne_farmhouse', 14), (1026, 'ne_capecod', 14), (1058, 'ne_colonial', 15), (1090, 'ne_victorian', 14), (1122, 'ne_farmhouse', 14), (1154, 'ne_capecod', 14), (1186, 'ne_colonial', 15), (1218, 'ne_victorian', 14), (1250, 'ne_farmhouse', 14), (1282, 'ne_capecod', 14), (1314, 'ne_colonial', 15))] + [
    (632, 'left', 'ne_church', 17), (1180, 'right', 'ne_colonial', 22), (1214, 'right', 'ne_victorian', 22), (1352, 'right', 'ne_farmhouse', 20),
    (1560, 'left', 'ne_farmhouse', 18), (1596, 'left', 'ne_victorian', 18), (1632, 'left', 'ne_colonial', 19), (2230, 'left', 'ne_colonial', 20), (2268, 'left', 'ne_capecod', 19), (3300, 'left', 'ne_victorian', 19), (3338, 'left', 'ne_farmhouse', 19), (3690, 'left', 'ne_farmhouse', 18), (4120, 'left', 'ne_colonial', 20),
    (4960, 'left', 'ne_capecod', 18), (4996, 'left', 'ne_victorian', 18), (5560, 'left', 'ne_farmhouse', 18), (6480, 'left', 'ne_colonial', 20), (8310, 'left', 'ne_farmhouse', 0), (9300, 'left', 'ne_colonial', 19),
    (10910, 'left', 'ne_farmhouse', 19), (11480, 'left', 'ne_colonial', 19), (12130, 'right', 'ne_farmhouse', 19), (12600, 'left', 'ne_capecod', 18), (12636, 'left', 'ne_victorian', 18),
    (13130, 'left', 'ne_capecod', 13), (13160, 'left', 'ne_colonial', 13), (13192, 'left', 'ne_store', 12), (13282, 'left', 'ne_victorian', 14), (13312, 'left', 'ne_farmhouse', 13), (13140, 'right', 'ne_victorian', 13), (13170, 'right', 'ne_farmhouse', 13), (13318, 'right', 'ne_colonial', 14),
    (13880, 'left', 'ne_farmhouse', 20), (14290, 'left', 'ne_farmhouse', 19), (15420, 'left', 'ne_colonial', 20), (16905, 'left', 'ne_farmhouse', 19), (17560, 'left', 'ne_victorian', 19), (18160, 'left', 'ne_farmhouse', 20), (19620, 'left', 'ne_colonial', 20), (20210, 'left', 'ne_farmhouse', 20), (21060, 'left', 'ne_capecod', 19)]
HOMES = [q for q in HOMES if q[3]]
FALLS = (9785, 'left', 13.5)      # the brook's foot
VIEW = 15010      # the overlook


def YARD():
    """the farm behind the finish line: where its barn and silos stand, which way they face (back to the rider)"""
    import math; W = way(); E = 21788; x, y = W.xy(E, 0); h = math.radians(W.head(E)); s, c = math.sin(h), math.cos(h); la0, lo0 = W.at(E, 0); f = lambda a, r: (la0 + (a * c - r * s) / 111195, lo0 + (a * s + r * c) / 111195 / math.cos(math.radians(la0)))
    return {'xy': [(x + a * s + r * c, y + a * c - r * s, h) for a, r in ((88, -6), (96, 17))], 'll': f(88, -6), 'silo': f(96, 17), 'mid': f(55, -3), 'near': f(28, 0), 'yaw': round(math.degrees(math.atan2(s, -c)), 1)}

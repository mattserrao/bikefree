"""The helpers all parts share."""
import math, random
from . import plan as P, way as W
KIT = 'models/rastro/street.json'
LIE = {'cerca': 4, 'taipa': 4, 'ripas': 4, 'balaustre': 3, 'calcada': 4}


def kit(S): return S.setdefault('roadKit', {'kit': KIT, 'walls': True, 'live': True, 'fade': True, 'lie': LIE, 'shadow': {'none': ['mirante']}, 'items': []})['items']
def adder(S):
    T = kit(S); return lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': round(float(m), 1), 'side': sd, 'lat': round(float(lat), 2), **o})
def people(S, *Q):      # (metre, side, lat [from, to], along, how many, pose, face)
    S.setdefault('roadsidePeople', []).extend({'atM': m, 'side': sd, 'lat': l, 'alongM': a, 'count': n, 'pose': p, 'face': f, 'look': {'shorts': .2, 'caps': .25, 'packs': .05}} for m, sd, l, a, n, p, f in Q)
def other(sd): return 'left' if sd == 'right' else 'right'
def sg(sd): return 1 if sd == 'right' else -1
def fence(it, a, b, sd, l, kind='cerca', holes=()):
    """4 m pieces laid to end on end by the length they have beside the bend"""
    m = float(a)
    while m < b - 1:
        q = W.pos(m, sg(sd) * l); e = m
        while math.dist(q, W.pos(e, sg(sd) * l)) < 4 and e < m + 9: e += .25
        if not any(x < (m + e) / 2 < y for x, y in holes): it(kind, (m + e) / 2, sd, l, foot=False, **({'up': .16} if kind == 'calcada' else {}))
        m = e
def level(m, sd, lat, r, most=1.7):
    """does a thing of radius r stand there on fairly level ground, clear of every leg of the road?"""
    x, y = W.pos(m, sg(sd) * lat); h = [W.ground(x + r * math.cos(a), y + r * math.sin(a)) for a in (0, 1.05, 2.09, 3.14, 4.19, 5.24)]; return max(h) - min(h) < most and float(W.near([x], [y])[0][0]) > r + 4.3
def row(a, b, every, lat, side, kinds, k=1., to=None, gap=.2): return {'fromM': a, 'toM': b, 'everyM': every, 'lateralM': lat, **({'latToM': to} if to else {}), 'sides': side, 'species': kinds, 'scale': k, 'gap': gap}

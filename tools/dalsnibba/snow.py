"""The snow of early June: worn patches in the hollows from km 12.6, rags beside the road from km 16.6, a cut wall on the hill's side from km 17; over a rider's head on both sides from km 19.3 on, until both walls stop at the last bend and the edge lies open."""
import math, random
from . import way

# metre: (hill side, falling side) in metres
HIGH = [(16600, 0, 0), (16640, .9, 0), (16700, 1.0, 0), (16780, 1.4, 0), (16850, 1.2, 0), (16930, 1.7, 0), (17020, 1.9, 0), (17150, 2.1, 0), (17330, 2.1, 0), (17500, 2.0, 0), (17700, 2.4, 0), (17900, 2.6, 0), (18060, 2.2, 0), (18200, 2.7, .6), (18420, 3.0, 0), (18650, 3.4, 0), (18900, 3.8, 0), (19080, 4.2, .9), (19230, 4.4, 1.4),
        (19330, 4.8, 3.0), (19420, 5.2, 4.4), (19550, 5.6, 5.2), (19700, 6.0, 5.8), (19840, 6.2, 6.2), (19880, 6.2, 6.2), (19892, 5.8, 5.8), (19902, 3.6, 4.6), (19910, .8, 3.8), (19920, 0, 3.0), (19940, 0, 2.0), (19960, 0, 1.0), (19980, 0, 0), (19990, 0, 0)]
NICHES = [(18236, 'left', 9, 9.5), (18990, 'left', 4, 8.2), (18990, 'right', 4, 8.2)]      # where something stands in front of the snow: (metre, side, half as long, how far back the wall steps)
FROM, STEP = 16600, 10


def lerp(m, k):
    for a, b in zip(HIGH, HIGH[1:]):
        if a[0] <= m <= b[0]: u = (m - a[0]) / (b[0] - a[0]); return a[k] * (1 - u) + b[k] * u
    return 0


def foot(m, side):
    d = 4.6
    for q, sd, half, l in NICHES:
        if sd == side: k = max(0, min(1, (half + 12 - abs(m - q)) / 12)); d = max(d, 4.6 + (l - 4.6) * k * k * (3 - 2 * k))
    if m > 19905 and side == 'left': d = max(d, 4.6 + 6.4 * min(1, (m - 19905) / 14))      # (behind the finish crowd)
    return d


def tall(m, right):
    turn = (way.head(m + 16) - way.head(m - 16) + 180) % 360 - 180
    if m < 19840 and abs(turn) > 38 and (turn > 0) == right: return 0      # (none on the inside of a tight bend: it would fold)
    s = sum(way.beside(m + q, 14) - way.beside(m + q, -14) for q in (-15, 0, 15)) / 3; w = max(0, min(1, .5 + s / 5)); up, dn = lerp(m, 1), lerp(m, 2)
    if m >= 19840: return up if right else dn      # (the last bend: the right-hand wall stops first, there the fjord lies)
    h = dn + (up - dn) * (w if right else 1 - w); l = foot(m, 'right' if right else 'left'); fall = min(way.beside(m + q, (l + o) * (1 if right else -1)) for q in (-8, 0, 8) for o in (2, 5, 8)); return h if m > 19340 else h * max(0, min(1, (fall + 3.6) / 2.2))      # (none where the land falls away behind it)


def patches():
    R = random.Random(613); out = []
    for m in range(12620, 17000, 62):
        for sd in ('left', 'right'):
            if R.random() > .30 + .5 * (m - 12600) / 4400: continue
            s = 1 if sd == 'right' else -1; lat = R.choice((13, 18, 26, 40)) + R.uniform(-3, 3); q = m + R.uniform(-30, 30)
            if 15480 < q < 15900 or (sd == 'left' and 12240 < q < 14990 and lat < 28): lat += 16
            if abs(way.beside(q, s * (lat + 6)) - way.beside(q, s * (lat - 6))) > 9: continue
            k = R.uniform(.7, 1.25) * (1 + .35 * (m - 12600) / 4400); out.append({'atM': round(q), 'side': sd, 'lat': round(lat, 1), 'longM': round(38 * k), 'wideM': round(14 * k), 'deepM': round(.75 * k, 2), 'turn': round(R.uniform(-14, 14)), 'seed': len(out)})
    return out


def apply(S, api):
    ms = range(FROM, HIGH[-1][0] + 1, STEP); dm = lambda f: [round(10 * f(m)) for m in ms]
    S['mountainRoad']['snowWalls'] = {'fromM': FROM, 'stepM': STEP, 'left': dm(lambda m: tall(m, False)), 'right': dm(lambda m: tall(m, True)), 'latL': dm(lambda m: foot(m, 'left')), 'latR': dm(lambda m: foot(m, 'right')), 'backM': 12, 'crisp': 1, 'ragsToM': 16960, 'seed': 13}
    P = S['place']; P[:] = [p for p in P if p['asset'] != 'no_snokant']; S['mountainRoad'].pop('snowbanks', None); S['snowPatches'] = patches(); S['verge']['debris'] = [{'fromM': 11000, 'toM': 16600, 'density': .35}]
    pin = lambda a, m, r, up=0., rot=0., **o: P.append({'asset': a, 'lat': way.at(m, r)[0], 'lon': way.at(m, r)[1], 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'clearM': 0, 'keep': True, 'rot': round(-way.head(m) + rot, 1), 'yAbs': round(way.h(m) + up, 2), **o})
    for m in range(17060, 19880, 42):      # stakes along the crest: how high it is, one sees by them
        for right in (True, False):
            h = tall(m, right)
            if h > 1.2: pin('gk_stange', m, (1 if right else -1) * (foot(m, 'right' if right else 'left') + 1.3), h - .1)
    pin('gk_fraese', 18236, -7.0, -.02, 180, overRoad=True); pin('gk_ski', 19905, -8.4, 2.6); pin('gk_schneemann', 17130, (1 if way.uphill(17130) == 'left' else -1) * 7.6, .1, 90 if way.uphill(17130) == 'left' else -90, scale=1.1)
    S['snowLineM'] = 1215; S['vegetation']['maxSlope'] = .95

"""The farms above the fjord made whole: a rail fence or a stone wall toward the road, a track in at the gate, birches in the yard; the summer farm with goats on its roof; the old touring car before Hotel Union."""
import math, random
from . import houses, way


def rows():
    """[(from, to, side, metres off)]: runs of the map's houses beside the road between km 0.45 and km 9"""
    B = []
    for la, lo, *_ in houses.standing():
        m, d, r = way.metre(la, lo)
        if 560 < m < 9000 and 9 < d < 46: B.append((m, 'right' if r > 0 else 'left', d))
    out = []
    for sd in ('left', 'right'):
        for m, _, d in sorted(b for b in B if b[1] == sd):
            if out and out[-1][2] == sd and m - 16 - out[-1][1] < 34: out[-1][1] = m + 16
            else: out.append([m - 16, m + 16, sd])
    return [(round(a), round(b), sd) for a, b, sd in out if not any(a < q and b > p for p, q in ((930, 1080), (3260, 3560)))]


def apply(S, api):
    P, R, B = S['place'], random.Random(1888), houses.standing(); put = api['put']; Y = rows(); S['kits'] = S['kits'] + ['models/norge/troll.json']; P[:] = [q for q in P if q['asset'] not in ('no_skigard', 'no_sau', 'no_stabbur', 'no_postkasse') and not (q['asset'].startswith('no_hus') and q.get('atM', 0) > 100)]
    gates = [(a + (b - a) * (k + .5) / max(1, round((b - a) / 80)), sd) for a, b, sd in Y for k in range(max(1, round((b - a) / 80)))]; near = lambda m, sd, d: any(g == sd and abs(m - q) < d for q, g in gates)
    for i, (a, b, sd) in enumerate(Y):
        wall = i % 3 == 1; L = 6.35 if wall else 4.0; s = 1 if sd == 'right' else -1
        for k in range(int((b - a) / L)):
            m = a + (k + .5) * L; q = 8.4 if way.beside(m, s * 11) < 2.2 else 0
            along = [way.beside(m + e, s * 8.4) + way.h(m + e) for e in (-L / 2, 0, L / 2)]; bump = abs(along[0] - 2 * along[1] + along[2]); here = way.at(m, s * 8.4)
            if q and not near(m, sd, L * .5 + 2.6) and max(along) - min(along) < (1.0 if wall else .75) and bump < .3 and abs(way.beside(m, s * 10) - way.beside(m, s * 7)) < 1.3 and not any(math.hypot((b[0] - here[0]) * way.K, (b[1] - here[1]) * way.KX) < 11 for b in B): P.append(put('no_steingard' if wall else 'no_skigard', round(m, 1), sd, q, facing='along', rot=90, unlessBuilt=2))
    P += [put('no_postkasse', round(m - 4.4, 1), sd, 6.6, unlessBuilt=1) for m, sd in gates[::2] if abs(way.beside(m - 4.4, 6.6 if sd == 'right' else -6.6)) < .7]
    P[:] = [q for q in P if not (q['asset'] in ('no_naust', 'no_vaffel') and q.get('atM', 999) < 200)]
    S['dryCreeks'] = S.get('dryCreeks', []) + [dict(atM=round(m, 1), widthM=2.8, reachM=20, bends=[[1.4, 9, round(R.random() * 6, 3)]], color='#6a675e', edge='#565a3c', roadM=4.2, turn=round(R.uniform(-9, 9)), sides=[1 if sd == 'right' else -1], liftM=.07) for m, sd in gates if abs(way.beside(m, (1 if sd == 'right' else -1) * 14)) < 3.2]
    S['treeRows'] = S.get('treeRows', []) + [dict(fromM=a, toM=b, everyM=21, lateralM=13, sides=sd, species=['bjork0', 'rogn0'], scale=.9, note='the birches in the farmyards') for a, b, sd in Y if b - a > 50 and not 2500 < a < 3600]; S['treeTileM'] = 640
    # sheep and lambs on the meadows, a storehouse on its stone feet here and there
    level = lambda m, sd, lat, r: way.level(m, sd, lat, r, 60, 2.4, 14)
    S['herdSpots'] = []
    for m, sd, lat, n in ((1330, 'right', 20, 8), (2150, 'left', 22, 9), (2880, 'right', 20, 8), (4560, 'left', 20, 9), (5290, 'right', 20, 8), (6060, 'left', 18, 7)):
        q = level(m, sd, lat, 6)
        if q: S['herdSpots'].append({'atM': round(q[0]), 'side': sd, 'lat': round(q[1]), 'kind': 'sheep', 'count': n, 'spreadM': 6, 'walk': .1, 'scale': 1.1})
    for m, sd, lat, a, k, r in ((1560, 'left', 20, 'no_stabbur', 1, 0), (2960, 'right', 20, 'no_stabbur', 1, 0), (4760, 'left', 20, 'no_stabbur', 1, 0), (5440, 'right', 19, 'db_seter', 1.15, 8), (6650, 'right', 19, 'db_seter', 1.1, -10), (8420, 'right', 18, 'no_stabbur', 1, 0)):
        q = level(m, sd, lat, 5)
        if q: P.append(put(a, round(q[0]), sd, round(q[1], 1), rot=r, clearM=11, scale=k, keep=True))
        else: print('   no level ground for', a, m)
    for m, sd, n in ((5395, 'right', 9), (6590, 'right', 7), (7600, 'right', 6), (10480, 'left', 7)):      # goats: by the summer farms and on the way up
        q = level(m, sd, 11, 3)
        if q: S['herdSpots'].append({'atM': round(q[0]), 'side': sd, 'lat': round(q[1]), 'kind': 'goatWhite', 'count': n - n // 2, 'spreadM': 4, 'walk': .3, 'scale': 1.1}); S['herdSpots'].append({'atM': round(q[0]) + 3, 'side': sd, 'lat': round(q[1]) + 2, 'kind': 'goatBrown', 'count': n // 2, 'spreadM': 4, 'walk': .3, 'scale': 1.15})
    P.append(put('db_bil', 1090, 'right', 6.9, facing='along', rot=180, clearM=4, keep=True, scale=1.15)); S['roadsidePeople'] = S.get('roadsidePeople', []) + [{'atM': 1098, 'side': 'right', 'lat': [8.2, 9.6], 'alongM': 3, 'count': 3, 'pose': 'photo', 'face': 'road'}]

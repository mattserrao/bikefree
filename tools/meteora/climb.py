"""Km 2.7-5: planes and oaks between the towers, hermits' caves with their ladders, climbers, the monk at the beam, the net that goes up to Roussanou."""
import math
import numpy as np
from meteora import put_ll, kit, people
from meteora.rock_kit import skin, SHAPES


def on_rock(t, compass, above, out=.15):
    """a point on a tower's own skin: the way it looks (compass) and its height over the tower's zero → lat, lon, metres above the sea, compass way out"""
    from meteora.towers import W
    q = SHAPES[t['n']]; P, _ = skin(q, 144, 80); d = (compass - t['yaw']) % 360; u = int(round(d / 360 * 144)) % 144; col = P[:, u]; j = int(np.argmin(np.abs(col[:, 1] - above / t['k']))); p = col[j] * t['k']; a = math.radians(t['yaw'])      # (model: x right, −z front)
    e, n = p[0] * math.cos(a) - p[2] * math.sin(a), -p[0] * math.sin(a) - p[2] * math.cos(a); l, r = P[j, (u - 3) % 144], P[j, (u + 3) % 144]; tx, tz = r[0] - l[0], r[2] - l[2]; nx, nz = tz, -tx; ne, nn = nx * math.cos(a) - nz * math.sin(a), -nx * math.sin(a) - nz * math.cos(a)
    if ne * e + nn * n < 0: ne, nn = -ne, -nn
    L = math.hypot(ne, nn); ne, nn = ne / L, nn / L; la, lo = W.ll(t['x'] + e + ne * out, t['yy'] + n + nn * out); return la, lo, t['y'] + p[1], math.degrees(math.atan2(ne, nn)) % 360


def tower_at(m, side):
    from meteora.towers import TOWERS, ROWS
    return min((t for t, r in zip(TOWERS, ROWS) if len(r[2]) == 3 and (r[2][1] < 0) == (side == 'left')), key=lambda t: abs(t.setdefault('m', next(r[2][0] for u, r in zip(TOWERS, ROWS) if u is t)) - m))


def apply(S, api):
    from meteora.towers import HOUSES, W
    # hermits' caves: seen from the road, each where the light falls on it
    for m, side, seen, highs in ((3180, 'right', 3090, (17, 27)), (3560, 'left', 3480, (16,)), (4395, 'left', 4310, (15, 24)), (2800, 'left', 2730, (22,)), (7190, 'left', 7110, (15,))):
        t = tower_at(m, side); x, y = W.pos(seen); way = math.degrees(math.atan2(x - t['x'], y - t['yy'])) % 360
        for i, h in enumerate(highs): la, lo, z, c = on_rock(t, way + (-13, 16)[i % 2], h, .1); put_ll(S, 'spilia', la, lo, c, y=round(z - 1.2, 1), scale=.95, foot=False)
    # climbers on the spires
    for m, side, seen, highs in ((3455, 'right', 3370, (22, 31)), (6330, 'left', 6240, (24, 35))):
        t = tower_at(m, side); x, y = W.pos(seen); way = math.degrees(math.atan2(x - t['x'], y - t['yy'])) % 360
        for i, h in enumerate(highs): la, lo, z, c = on_rock(t, way + (6, -4)[i % 2], h, .1); put_ll(S, 'anavatis', la, lo, c, y=round(z, 1), scale=1.2, foot=False)
    # the net: up Roussanou's face, from below the road to the winch house, as the rider climbs towards it
    t = HOUSES['Rousanou']; a = math.radians(t['yaw']); k = t['k']; px, pz = -18 * k, -30.6 * k; e, n = px * math.cos(a) - pz * math.sin(a), -px * math.sin(a) - pz * math.cos(a); la, lo = W.ll(t['x'] + e, t['yy'] + n); S['hoists'] = [{'lat': round(float(la), 7), 'lon': round(float(lo), 7), 'footM': round(W.ele(4884) + 3, 1), 'topM': round(t['top'] + 2.6, 1), 'riseM': [4570, 4770], 'sizeK': 3}]
    I = kit(S); I += [{'asset': 'simantro', 'atM': 3268, 'side': 'left', 'lat': 9.5, 'rot': 14, 'scale': 1.15}, {'asset': 'vrysi', 'atM': 3905, 'side': 'left', 'lat': 8.6}]
    people(S, (3030, 'right', [6, 7.5], 8, 5, 'cheer', 'road'), (4850, 'right', [6.4, 9], 9, 7, 'mixed', 'around'))
    S['boards'] = [b for b in S['boards'] if b['atM'] > 100]
    for b in S['boards']: b['front'] = True
    # planes and oaks beside the road, thick between the towers; they stand back where a monastery shows (viewLanes, glances)
    T = lambda a, b, side, lat, every, sp, scale=.95, to=None: {'fromM': a, 'toM': b, 'lateralM': lat, 'everyM': every, 'side': side, 'species': list(sp), 'gap': .22, 'scale': scale, **({'latToM': to} if to else {})}
    OAK, PLANE = ('roverella0', 'roverella1', 'fieldmaple0'), ('platane1', 'platane1', 'platane0')
    S['treeRows'] = [t for t in S['treeRows'] if not (2300 < t['fromM'] < 7780)] + [T(2470, 2790, 'right', 11, 15, PLANE, 1., 20), T(2500, 2760, 'left', 14, 17, OAK, .9, 26), T(3130, 3300, 'right', 12, 14, PLANE, 1., 24), T(3350, 3700, 'left', 11, 14, OAK, .95, 24), T(3500, 3960, 'right', 11, 17, PLANE, .9, 22), T(3760, 4100, 'left', 10.5, 13, OAK, .95, 24), T(4040, 4480, 'right', 11, 16, OAK, .85, 24), T(4170, 4360, 'left', 11, 14, PLANE, .95, 22),
                      T(4600, 4690, 'right', 13, 15, OAK, .9, 28), T(4960, 5100, 'right', 12, 14, OAK, .9, 26), T(5150, 5700, 'left', 13, 16, OAK, .85, 30), T(5320, 5560, 'right', 13, 15, OAK, .9, 26), T(6120, 6320, 'left', 14, 18, OAK, .8, 30), T(6980, 7180, 'left', 14, 16, OAK, .85, 28)]

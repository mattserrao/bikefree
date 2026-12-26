"""Fujiyoshida: one dead straight street at the cone, shops wall to wall, a copper gate over it with the mountain in its frame."""
import math, random
from . import GATE, STREET, way
from .build import kit, lean, put
SIZE = {'fu_pan': 7.4, 'fu_sake': 9.6, 'fu_meshi': 6.8, 'fu_tabako': 4.6, 'fu_rihatsu': 5.6, 'fu_shashin': 7.0, 'fu_kusuri': 6.6, 'fu_yaoya': 7.8, 'fu_denki': 6.2, 'fu_jitensha': 8.2, 'fu_ryokan': 11.0, 'fu_shimete': 6.0, 'fu_soba': 5.8, 'fu_ie0': 8, 'fu_ie1': 9.5, 'fu_ie2': 7}
SHOPS = [k for k in SIZE if not k.startswith('fu_ie')]; HOMES = ['fu_ie0', 'fu_ie1', 'fu_ie2', 'fu_soba', 'fu_ryokan', 'fu_shimete']
TORII = 560
A, B = -30, STREET - 8      # the street
LANES = {1: (118, 262, 418, 612, 790, 968), -1: (66, 204, 346, 500, 690, 872, 1052)}      # where side lanes go off


def apply(S, api):
    R = random.Random(17); W = 3.62
    for sd in (1, -1):
        m, last, L = 2., [], [q for q in LANES[sd]]
        while m < B:
            if L and m > L[0] - 1:      # a lane between two houses: its floor, what closes it, a lamp, the backs of the next street
                q = m + 3.4; L.pop(0); put(S, 'fu_roji', q, sd * 7.0, up=.12, lean=lean(q, 3, sd)); put(S, 'fu_kado', q, sd * 22.4, up=.15); m += 6.85; last = []; continue
            pick = [k for k in (SHOPS if m < 900 or R.random() < .35 else HOMES) if k not in last[-5:]]; k = R.choice(pick); w = SIZE[k]
            if L and m + w > L[0] + 6: w0 = [q for q in SIZE if SIZE[q] <= L[0] + 6 - m and q not in last[-2:]]; k = R.choice(w0) if w0 else k; w = SIZE[k]
            if m + w > B: break
            c = m + w / 2; put(S, k, c, sd * (7.05 + (R.choice((0, 0, .25)))), up=.2); last.append(k); m += w + .04
        # the houses behind, seen over the lanes and between the roofs
        for row, l in ((0, 27.5), (1, 45.)):
            m = 6. + 5 * row
            while m < B - 6: k = R.choice(('fu_ie0', 'fu_ie1', 'fu_ie2')); w = SIZE[k]; (not any(abs(m + w / 2 - q - 3.4) < 9 for q in LANES[sd]) or row) and R.random() < .86 and put(S, k, m + w / 2, sd * (l + R.uniform(-1.5, 2.5)), face=R.choice(('road', 'away'))); m += w + R.uniform(1.5, 7)
        for m in range(5, int(B) + 4, 10): put(S, 'fu_hodo', m, sd * (W + 1.7), up=.13, lean=lean(m, 5, sd))
        put(S, 'fu_hodo_owari' if sd > 0 else 'fu_hodo_owari2', m + 7.5, sd * (W + 1.7), up=.13, lean=lean(m + 7, 3, sd)); put(S, 'fu_ueki', m + 4.2, sd * 6.6, up=.14, scale=1.4)
        for m in range(18 if sd > 0 else 34, int(B), 32):
            if abs(m - TORII) > 9 and not any(-1 < m - q < 7.6 for q in LANES[sd]): put(S, 'fu_suzuran', m, sd * 4.15, up=.13)
    # the town thins out: houses behind garden walls, one here and one there
    for m, sd, k, l in ((1212, 1, 'fu_ie1', 13.5), (1209, -1, 'fu_ie0', 12.5), (1234, -1, 'fu_ie1', 15), (1246, 1, 'fu_ie2', 14), (1272, -1, 'fu_ie2', 16), (1291, 1, 'fu_ie0', 17), (1318, -1, 'fu_ie1', 18)): put(S, k, m, sd * l, up=.25); put(S, 'fu_kado', m, sd * 8.2, up=-.05); (m < 1300) and put(S, 'fu_kado', m + 8, sd * 8.2, up=.25)
    for m in (1222, 1262, 1302): put(S, 'fu_suzuran', m, 5.2, up=-.05)
    # lamps at the mouths of the lanes
    for sd in (1, -1): [put(S, 'fu_suzuran', q + 6.0, sd * 9.4, up=.12) for q in LANES[sd]]
    for m in range(12, int(B) - 20, 30): put(S, 'fu_denchu', m, 6.55, up=.1)
    # what stands before the doors
    things = ('fu_chari', 'fu_ueki', 'fu_ueki', 'fu_chari', 'fu_baiku', 'fu_ueki')
    for i, m in enumerate(range(24, int(B) - 10, 13)):
        sd = (1, -1)[i % 2]; k = things[(i * 5 + i // 7) % 6]
        if abs(m - TORII) > 8 and not any(-2 < m - q < 9 for q in LANES[sd]): put(S, k, m, sd * (4.55 if k != 'fu_ueki' else 6.5), up=.14, rot=0 if k != 'fu_ueki' else 0)
    for k, m, sd in (('fu_post', 96, 1), ('fu_denwa', 188, -1), ('fu_post', 486, -1), ('fu_denwa', 640, 1), ('fu_post', 830, 1)): put(S, k, m, sd * (4.6 if k == 'fu_post' else 5.0), up=.13)
    for m in (150, 176, 330, 356, 382, 700, 726, 752): put(S, 'fu_fuda', m, .01, up=.05, face='along')
    put(S, 'fu_kanadorii', TORII, .01, up=-.1, face='along', rot=180)
    # behind the start line the street goes on: its asphalt, pavement, two houses on either side
    x0, z0 = way.plan(4); h = way.head(4); la = math.radians(h); fx, fz = math.sin(la), -math.cos(la)
    def back(asset, d, r, up, turn=0): x, z = x0 + fx * (-4 - d) - fz * r, z0 + fz * (-4 - d) + fx * r; kit(S)['items'].append({'asset': asset, 'atM': 0, 'side': 'right', 'lat': 1, 'll': list(way.latlon(x, z)), 'y': round(way.ele(0) + up, 3), 'yaw': round(-h + turn, 2)})
    back('fu_michi', 8.6, 0, .02)
    for sd, a, b in ((1, 'fu_soba', 'fu_ie1'), (-1, 'fu_shimete', 'fu_ie0')): [back('fu_hodo', d, sd * (W + 1.7), .1, sd * 90) for d in (5, 15)]; back(a, 3.4, sd * 7.05, .1, sd * 90); back(b, 11.2, sd * 7.05, .0, sd * 90)
    kit(S)['bare'] = [[0, 0, 24]] + [[m, sd * 6.2, 5] for m in range(0, int(B) + 6, 6) for sd in (1, -1)]
    S['raceDay']['floors'] = [[0, int(B), s, .13, True] for s in (-1, 1)]
    S['streetPeople'] = {'seed': 12, 'zones': []}
    kit(S).setdefault('lie', {})

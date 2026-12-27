"""Ramboda's falls in their wall, the blue train and its viaduct, the factory on its spur."""
import math
import numpy as np
from . import plan as P, way as W
at = lambda x, y: [round(v, 6) for v in W.ll(x, y)]
fall = lambda s, u: at(*P.fall_xy(s, u))


def falls(S):
    b = P.FALL['bearing']; S['veilWall'] = [{'at': at(*P.LIP), 'bearing': b, 'line': P.LINE, 'beds': 21, 'bankM': 24, 'jointM': 5.5, 'deepM': 1.3, 'color': '#121210', 'color2': '#2a2822', 'full': .78, 'seed': 8}]
    o = {'into': (b + 180) % 360, 'reachM': 300, 'steep': 1.25, 'bare': False, 'merge': .4, 'bedM': 3.0, 'jointM': 7, 'deepM': 1.5, 'wet': .6, 'color': '#1b1a18', 'color2': '#3a382f', 'rim': '#3c4230', 'stepM': 2, 'low': 1094, 'high': 1246}
    S['cliffFaces'] = [{**o, 'from': fall(120, -230), 'to': fall(120, -34), 'seed': 31}, {**o, 'from': fall(120, 34), 'to': fall(120, 190), 'seed': 32}]
    F = lambda s, y, wide, n, size, rise, thick, drift: {'along': s, 'y': y, 'n': n, 'wide': wide, 'size': size, 'rise': rise, 'thick': thick, 'drift': [drift, 0], 'rate': .07, 'across': 0}; E = lambda s, h, w: [s, h, w, w + 5, w + 5, 0]
    S['stepFalls'] = [{'name': 'Ramboda, its foot', 'at': at(*P.LIP), 'bearing': b, 'rock': False, 'line': [E(42, 1097.6, 37), E(47, 1097.3, 37), E(56, 1097.0, 34), E(66, 1096.8, 27), E(78, 1096.6, 15), E(88, 1096.3, 6)], 'bedM': 3, 'pool': '#3f6058', 'foam': 1, 'flood': .7, 'foamM': 34, 'seed': 5, 'tuck': True,
                       'spray': [F(18, 1172, 46, 9, 9, 12, .08, 6), F(34, 1128, 60, 12, 11, 14, .09, 10), F(52, 1098, 78, 34, 14, 24, .13, 18)], 'bow': {'sun': [15, 78], 'along': 86, 'y': 1136, 'across': 0, 'size': 300, 'from': W.at(1250), 'nearM': 900, 'strength': .30, 'footY': 1096}}]
    from .height import at as h, at_xy; pts = [P.fall_xy(84, 0), P.fall_xy(104, -10), P.fall_xy(122, -26)]; l = 24.      # (from the pool down to the valley's floor, then along it beside the road)
    for m in range(1524, 1040, -26): q = min(np.arange(16, 78, 2.), key=lambda v: h(m, v) + .035 * abs(v - l)); l = l + .55 * (q - l); pts.append(W.xy(m, l))
    S['streams'] = [{'name': 'Puna Oya', 'path': [at(*q) for q in pts], 'widthM': 4.2, 'beck': 1, 'bedM': .9, 'bank': False, 'roadKeepM': 8}]


def brooks(S):
    from .height import at as h
    for m, sd, foot, H in P.BROOKS:
        e, top = W.ele(m), foot + 9; a, b = W.xy(m, sd * top), W.xy(m, sd * 5); y0 = e - 1.2; bear = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360; L = [[-20, e + H + 7, 1.0], [-7, e + H + 2.0, 1.5], [0, e + H, 1.9], [3.0, e + H * .66, 2.5], [4.4, e + H * .56, 3.0], [7.4, e + H * .16, 3.4], [8.8, y0, 3.9]]; place = {'name': f'Brook {m}', 'at': at(*a), 'bearing': round(bear, 1)}
        S['veilWall'].append({**place, 'line': [[q, round(y, 2), w] for q, y, w in L], 'beds': 14, 'bankM': 18, 'jointM': 5.5, 'deepM': 2.4, 'color': '#141412', 'color2': '#2f2c25', 'fine': 5, 'seed': 11 + m % 7})
        S['stepFalls'].append({**place, 'rock': False, 'line': [[8.8 + q, round(y0 + y, 2), w, w + 1.6, w + 1.6, 0] for q, y, w in ((-1.2, .5, 3.6), (.6, .42, 3.6), (2.2, .3, 3.2), (4, .1, 2.2), (6, -.2, 1.5))], 'pool': '#3f5a50', 'foam': 1, 'foamM': 14, 'seed': 3, 'tuck': True, 'spray': [{'along': 9, 'y': round(y0 + 1, 1), 'n': 8, 'wide': 7, 'size': 3, 'rise': 3.6, 'thick': .12, 'drift': [3, 0], 'rate': .1, 'across': 0}]})
        S['streams'].append({'name': f'Brook {m}', 'path': [[round(v, 6) for v in W.at(m + 1.6 * math.sin(q / 7), sd * q)] for q in (foot - 1, foot - 4, 9, 6.5, 0, -7, -13, -22, -34, -50, -70, -95)], 'widthM': 2.2, 'beck': 1, 'bedM': .6, 'bank': False, 'roadKeepM': 9.5})


def train(S):
    R, s = P.RAIL, P.RAIL_S; keep = [[7700, 124], [7850, 176], [8290, 592], [8400, 668], [8500, 756], [8640, 846], [8720, 884], [8780, 930], [8870, 1040], [8960, 1140]]; e = float(s[-1])
    S['linesideTrain'] = {'fromM': 7726, 'toM': 8900, 'side': 'right', 'lat': P.RAIL_LAT, 'path': [[*(round(v, 7) for v in W.ll(x, y)), round(float(z), 2)] for x, y, z in R], 'keep': keep, 'bridge': [round(v, 1) for v in P.BRIDGE], 'setOutM': 7790, 'standM': 7700, 'leaveM': 8850, 'leadM': 0, 'maxMps': 15,
                          'cars': [['nu_loco', 15.6]] + [[('nu_coach', 'nu_coachb')[i % 2], 14.9] for i in range(5)], 'chimney': [0, 3.9, 2.0], 'smoke': False, 'gaugeM': 1.67, 'bed': '#8b8174', 'sleeper': '#574a3e', 'rail': '#8a7f76', 'slope': '#6f7a48'}
    def on(q): i = min(range(len(s)), key=lambda k: abs(s[k] - q)); a, b = R[max(0, i - 1)], R[min(len(R) - 1, i + 1)]; return (*W.ll(R[i][0], R[i][1]), float(R[i][2]), math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360, R[i])
    o = lambda a, la, lo, y, rot, **k: {'asset': a, 'lat': round(la, 7), 'lon': round(lo, 7), 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': round(rot % 360, 1), 'yAbs': round(y, 2), 'clearM': 6, **k}; L = []
    la, lo, z, h, _ = on(12); L.append(o('nu_portalstack_ashlar', la, lo, z, -h)); la, lo, z, h, _ = on(e - 40); L.append(o('nu_portalstack_ashlar', la, lo, z, -(h + 180)))
    la, lo, z, h, p = on(92); a = math.radians(h + 90); L.append(o('nu_halt', *W.ll(p[0] + math.sin(a) * 1.75, p[1] + math.cos(a) * 1.75), z, -(h - 90), clearM=16)); x, y, z = P.BRIDGE_MID; L.append(o('nu_viaduct_ashlar', *W.ll(x, y), z, 0, clearM=0)); S['place'] += L; S['placeReachM'].update(nu_viaduct_ashlar=2600, nu_portalstack_ashlar=700, nu_halt=600)


def factory(S):
    q = P.FACTORY; S['place'].append({'asset': 'nu_factory', 'lat': W.ll(*q['xy'])[0], 'lon': W.ll(*q['xy'])[1], 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': round((-(q['along'] - 90)) % 360, 1), 'yAbs': q['y'], 'clearM': 58}); S['placeReachM']['nu_factory'] = 2600


def apply(S, api):
    falls(S); brooks(S); train(S); factory(S); f = P.fall_xy(30, 0); la, lo = W.ll(*f); fa = W.ll(*P.FACTORY['xy']); ho = W.ll(*P.HOTEL['xy']); v = W.ll(*P.BRIDGE_MID[:2])
    S['sights'] = [{'name': 'Ramboda falls', 'lat': la, 'lon': lo, 'topM': 1237, 'heightM': 139, 'wideM': 80, 'minDeg': 8}, {'name': 'The viaduct', 'lat': v[0], 'lon': v[1], 'topM': round(P.BRIDGE_MID[2] + 1), 'heightM': 24, 'wideM': 200, 'minDeg': 4}, {'name': 'The tea factory at Labookellie', 'lat': fa[0], 'lon': fa[1], 'heightM': 18, 'wideM': 78, 'minDeg': 4}, {'name': 'The hill club', 'lat': ho[0], 'lon': ho[1], 'heightM': 17, 'wideM': 50, 'minDeg': 4}]
    # nothing grows in the lines to them
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((980, 1420, 70), (1740, 1940, 60), (7740, 8860, 60), (8940, 9160, 30), (9420, 9640, 40), (10280, 10460, 30), (13000, 13500, 34), (19960, 20430, 60))] + [{'lat': W.at(m, l)[0], 'lon': W.at(m, l)[1], 'widthM': w} for m, l, w in ((1500, 90, 120), (8600, 90, 150), (8800, 160, 120), (9260, -120, 90))]

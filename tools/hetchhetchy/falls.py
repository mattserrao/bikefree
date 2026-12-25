"""Tueeulala and Wapama in spring flood. The survey's cliffs hold no water, and Wapama's own gorge hides it from everywhere but the bridge: here both come over the front of the wall, half as wide again as life, where the dam, the road to them and the road home can see them.
Each LINE is the one shape that the drawing (js/world/toolbox/landscape/step-falls.js) and the ground under it (ground.py) share: along the water (m, 0 at the road), height over the sea, half its width, the rock's reach left and right, how far its rim curves forward."""
import json, math, os
import numpy as np
from . import way as W

WAPAMA = dict(name='Wapama Falls', atM=3362, bearing=184, line=[
    (-420, 1646, 7, 18, 18, 0), (-372, 1640, 11, 24, 24, 6), (-364, 1566, 17, 50, 50, 12), (-346, 1562, 17, 66, 66, 12), (-316, 1554, 12, 66, 66, 12), (-309, 1502, 19, 60, 60, 14), (-298, 1498, 18, 60, 60, 14), (-262, 1470, 15, 62, 62, 14), (-250, 1466, 15, 62, 62, 14), (-214, 1438, 15, 64, 64, 14), (-202, 1434, 15, 64, 64, 14),
    (-168, 1410, 16, 66, 66, 16), (-157, 1338, 23, 66, 66, 16), (-142, 1333, 21, 66, 66, 16), (-120, 1322, 17, 64, 64, 16), (-112, 1238, 24, 62, 62, 14), (-96, 1235, 25, 60, 60, 12), (-74, 1229, 17, 56, 56, 8), (-66, 1213, 18, 52, 52, 6), (-44, 1206, 15, 46, 46, 4), (-36, 1194, 16, 42, 42, 2), (-14, 1190.5, 14, 34, 34, 0), (8, 1189, 13, 30, 30, 0),
    (17, 1187, 13, 32, 32, 2), (23, 1172, 15, 34, 34, 3), (34, 1169, 15, 34, 34, 2), (40, 1158, 16, 34, 34, 2), (56, 1154.6, 17, 32, 32, 0), (74, 1152, 18, 28, 28, 0)])
TUEEULALA = dict(name='Tueeulala Falls', atM=2806, bearing=163, line=[
    (-262, 1566, 4, 26, 26, 0), (-196, 1556, 6, 44, 44, 5), (-187, 1424, 9, 50, 50, 10), (-178, 1420, 8, 50, 50, 10), (-170, 1306, 13, 52, 52, 12), (-156, 1303, 13, 50, 50, 10), (-138, 1296, 8, 46, 46, 8), (-130, 1276, 9, 42, 42, 6), (-104, 1266, 7, 38, 38, 4), (-96, 1251, 8, 34, 34, 4), (-62, 1238, 6, 30, 30, 2), (-54, 1226, 7, 28, 28, 2),
    (-22, 1212.5, 6, 24, 24, 0), (10, 1210.5, 6, 22, 22, 0), (22, 1203, 7, 22, 22, 0), (46, 1194, 6, 20, 20, 0), (54, 1182, 7, 20, 20, 0), (84, 1170, 6, 18, 18, 0), (92, 1158, 7, 18, 18, 0), (112, 1152, 7, 16, 16, 0)])
RANCHERIA = dict(name='Rancheria Falls', atM=9960, bearing=184, line=[
    (-190, 1448, 5, 24, 24, 0), (-142, 1424, 8, 40, 40, 4), (-133, 1362, 11, 46, 46, 8), (-116, 1356, 10, 46, 46, 8), (-107, 1304, 13, 46, 46, 8), (-88, 1297, 11, 44, 44, 8), (-80, 1256, 14, 42, 42, 6), (-60, 1249, 11, 38, 38, 4), (-53, 1225, 13, 34, 34, 3), (-34, 1218, 11, 30, 30, 2), (-27, 1206, 12, 28, 28, 0), (-10, 1202.5, 10, 24, 24, 0), (10, 1200, 10, 24, 24, 0),
    (18, 1188, 12, 24, 24, 0), (32, 1184, 11, 22, 22, 0), (39, 1169, 12, 22, 22, 0), (52, 1163, 12, 20, 20, 0), (59, 1154.5, 13, 20, 20, 0), (78, 1152, 13, 18, 18, 0)])
# the Tuolumne at the head of the lake: snowmelt over boulders, under the road, into still water
def _rapids():
    """many small drops, no two alike"""
    out, a, y, k = [], -336., 1187., 0
    while a < 0:
        run, drop, w = min((17, 27, 12, 33, 21, 14, 38)[k % 7], 14 - a), (1.9, .9, 2.6, 1.3, 3.0, 1.1, 2.2)[k % 7], (12, 15, 9.5, 13, 10.5, 16, 11.5)[k % 7]; out += [(a, round(y, 2), w, 34, 34, (k % 3 - 1) * 5), (a + run, round(y - .05 * run, 2), w + 1.5, 34, 34, (k % 3 - 1) * 4)]; a += run + 3 + drop * 1.6; y -= .05 * run + drop; k += 1
    return out, a, y


_r, _a, _y = _rapids()
TUOLUMNE = dict(name='Tuolumne River', atM=15668, bearing=262, line=[(a, round(1157 + (y - _y) * (30 / (1187 - _y)), 2), w, l, r, b) for a, y, w, l, r, b in _r] + [(22, 1156.6, 14, 34, 34, 0), (27, 1154.6, 17, 34, 34, 0), (56, 1153.4, 18, 30, 30, 0), (84, 1152, 20, 26, 26, 0)])
for _f, _k, _r in ((WAPAMA, 1.45, 14), (TUEEULALA, 1.6, 8)): _f['line'] = [(a, y, round(w * _k, 1), l + _r, r + _r, b) for a, y, w, l, r, b in _f['line']]      # (larger than life: the owner's choice)


def creek(name, m, k, wide):
    """a creek that jumps down the slope beside the road, under it and on into the lake; k: how high it begins (1: 158 m over the road)"""
    e = W.ele(m); lake = 1153 - e; up = [(-150, 158, .7), (-138, 146, 1), (-122, 112, 1.3), (-117, 109, 1.2), (-100, 76, 1.5), (-94, 72, 1.3), (-76, 44, 1.5), (-70, 40, 1.2), (-52, 19, 1.4), (-46, 16, 1.2), (-22, 4, 1.3)]; dn = [(-8, -2.6, 1), (9, -4.4, 1), (16, lake * .38, 1.2), (25, lake * .42, 1.1), (32, lake * .80, 1.3), (42, lake * .84, 1.1), (49, lake + 1.4, 1.3), (66, lake - 1, 1.4)]
    return dict(name=name, atM=m, bearing=round(W.head(m) + 90) % 360, line=[(a, round(e + y * k, 1), round(wide * w, 1), 24, 24, 2 if a < -40 else 0) for a, y, w in up] + [(a, round(e + y, 1), round(wide * w, 1), 20, 20, 0) for a, y, w in dn])


DOME, CEDAR = creek('Dome Creek', 4480, .86, 5.5), creek('Cedar Creek', 20360, 1., 6)
ALL = (WAPAMA, TUEEULALA, RANCHERIA, TUOLUMNE, DOME, CEDAR)


def frame(f):
    """along(x, y) → (metres down the water, metres to its right), plan(s, u) → (x, y), on way.xy's plan"""
    a = math.radians(f['bearing']); fx, fy = math.sin(a), math.cos(a); x0, y0 = W.xy(*W.at(f['atM']))
    return (lambda x, y: ((x - x0) * fx + (y - y0) * fy, (x - x0) * fy - (y - y0) * fx)), (lambda s, u: (x0 + fx * s + fy * u, y0 + fy * s - fx * u))


def point(f, s, u=0.): return W.ll(*frame(f)[1](s, u))


def puff(along, y, n, wide, size, rise, thick=.14, drift=(8, 0), rate=.08, across=0): return dict(along=along, y=y, n=n, wide=wide, size=size, rise=rise, thick=thick, drift=list(drift), rate=rate, across=across)


def scene(f, **o): return {'name': f['name'], 'at': list(W.at(f['atM'])), 'bearing': f['bearing'], 'line': [list(q) for q in f['line']], 'bedM': 3.6, 'jointM': 11, 'deepM': 1.3, 'color': '#4b4a48', 'color2': '#77746e', 'pool': '#1d3a3c', 'foam': .85, 'flood': .85, **o}


def apply(S, api):
    wap = scene(WAPAMA, seed=5, spray=[puff(-360, 1566, 26, 34, 11, 26), puff(-303, 1502, 26, 38, 11, 26), puff(-151, 1338, 34, 56, 11, 26, .10, (18, 0)), puff(-106, 1238, 44, 64, 9, 20, .12, (26, 0), .07), puff(-60, 1213, 26, 40, 7, 10, .12, (18, 0)),
        # the set piece: what the last leap throws up blows across the bridges, thickest at its western end
        puff(-34, 1196, 62, 52, 10, 15, .095, (36, -12), .08), puff(-14, 1193, 66, 72, 8, 10, .085, (30, -18), .09, 14), puff(24, 1175, 24, 32, 6, 12, .15, (14, 0)), puff(42, 1160, 24, 34, 6, 10, .15, (12, 0))],
        # the rainbow, in the sun's own place opposite it (js/engine/routes.js: 27 degrees high, 245): over the bridges, as the rider comes up to them
        bow={'sun': [27, 245], 'along': -40, 'y': 1212, 'across': -46, 'size': 240, 'from': list(W.at(3270)), 'nearM': 170, 'strength': .9})
    tue = scene(TUEEULALA, seed=9, spray=[puff(-184, 1424, 14, 20, 8, 14, .10), puff(-165, 1306, 34, 30, 8, 20, .13, (14, 0)), puff(-128, 1277, 14, 18, 6, 10, .11), puff(-52, 1227, 12, 14, 5, 8, .10)])
    ran = scene(RANCHERIA, seed=14, spray=[puff(-130, 1362, 12, 24, 8, 14, .10), puff(-104, 1304, 14, 26, 8, 14, .10), puff(-77, 1256, 16, 28, 7, 12, .11), puff(-50, 1225, 16, 24, 6, 9, .11), puff(-24, 1206, 14, 22, 5, 7, .11), puff(21, 1188, 12, 22, 5, 8, .12), puff(42, 1169, 12, 22, 5, 8, .12)])
    tuo = scene(TUOLUMNE, seed=21, foam=1, foamM=60, bedM=2.4, jointM=5, deepM=.7, spray=[puff(a, y, 7, 24, 3.5, 3, .10, (6, 0)) for a, y in [(q[0], q[1] + .6) for q in TUOLUMNE['line'][2::4]]])
    more = [scene(f, seed=30 + i, spray=[puff(q[0] + 4, q[1] + 1, 9, 13, 5, 7, .10) for q in f['line'][2:12:2]]) for i, f in enumerate((DOME, CEDAR))]; S['stepFalls'] = [wap, tue, ran, tuo, *more]; land = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'land.json'))); S['mountainRoad']['waterfalls'] = []
    # thin water down the hollows of the walls over the lake (the six furthest from the road: near by a strand is a stripe), for a day or two after rain: never one line, always a handful of strands of uneven length that part and meet
    for i, (a, b, u, d, w) in enumerate(land['threads'][k] for k in (0, 1, 4, 7, 8, 13)):
        m = W.near(np.array([a]), np.array([b]))[1]; h = math.radians(W.head(float(np.ravel(m)[0])))
        for k, (o, up, k_w, bold) in enumerate(((0, 1, .8, 0), (19, .72, .55, 0), (-15, .55, .5, 0), (38, .40, .45, 0), (-34, .30, .4, 0))): S['mountainRoad']['waterfalls'].append(dict(name=f'Storm water {i + 1}{"abcde"[k]}', lat=round(a + math.cos(h) * o / 110540, 6), lon=round(b + math.sin(h) * o / (111320 * math.cos(math.radians(a))), 6), upM=round(u * up), downM=d, widthM=round(w * k_w, 1)))

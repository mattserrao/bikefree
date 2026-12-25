"""Tueeulala and Wapama in spring flood. The survey's cliffs hold no water, and Wapama's own gorge hides it from everywhere but the bridge: here both come over the front of the wall, half as wide again as life, where the dam, the road to them and the road home can see them.
Each LINE is the one shape that the drawing (js/world/toolbox/landscape/step-falls.js) and the ground under it (ground.py) share: along the water (m, 0 at the road), height over the sea, half its width, the rock's reach left and right, how far its rim curves forward."""
import math
import numpy as np
from . import way as W

WAPAMA = dict(name='Wapama Falls', atM=3362, bearing=184, line=[
    (-420, 1646, 7, 40, 40, 0), (-372, 1640, 11, 58, 58, 6), (-364, 1566, 17, 66, 66, 12), (-346, 1562, 17, 66, 66, 12), (-316, 1554, 12, 66, 66, 12), (-308, 1478, 19, 68, 68, 14), (-290, 1474, 18, 68, 68, 14), (-236, 1458, 13, 68, 68, 14), (-186, 1446, 13, 66, 66, 14),
    (-166, 1438, 15, 66, 66, 16), (-157, 1338, 23, 66, 66, 16), (-142, 1333, 21, 66, 66, 16), (-120, 1322, 17, 64, 64, 16), (-112, 1238, 24, 62, 62, 14), (-96, 1235, 25, 60, 60, 12), (-74, 1229, 17, 56, 56, 8), (-66, 1213, 18, 52, 52, 6), (-44, 1206, 15, 46, 46, 4), (-36, 1194, 16, 42, 42, 2), (-14, 1190.5, 14, 34, 34, 0), (8, 1189, 13, 30, 30, 0),
    (17, 1187, 13, 32, 32, 2), (23, 1172, 15, 34, 34, 3), (34, 1169, 15, 34, 34, 2), (40, 1158, 16, 34, 34, 2), (56, 1154.6, 17, 32, 32, 0), (74, 1152, 18, 28, 28, 0)])
TUEEULALA = dict(name='Tueeulala Falls', atM=2806, bearing=163, line=[
    (-262, 1566, 4, 26, 26, 0), (-196, 1556, 6, 44, 44, 5), (-187, 1424, 9, 50, 50, 10), (-178, 1420, 8, 50, 50, 10), (-170, 1306, 13, 52, 52, 12), (-156, 1303, 13, 50, 50, 10), (-138, 1296, 8, 46, 46, 8), (-130, 1276, 9, 42, 42, 6), (-104, 1266, 7, 38, 38, 4), (-96, 1251, 8, 34, 34, 4), (-62, 1238, 6, 30, 30, 2), (-54, 1226, 7, 28, 28, 2),
    (-22, 1212.5, 6, 24, 24, 0), (10, 1210.5, 6, 22, 22, 0), (22, 1203, 7, 22, 22, 0), (46, 1194, 6, 20, 20, 0), (54, 1182, 7, 20, 20, 0), (84, 1170, 6, 18, 18, 0), (92, 1158, 7, 18, 18, 0), (112, 1152, 7, 16, 16, 0)])
for _f, _k, _r in ((WAPAMA, 1.45, 14), (TUEEULALA, 1.6, 8)): _f['line'] = [(a, y, round(w * _k, 1), l + _r, r + _r, b) for a, y, w, l, r, b in _f['line']]      # (larger than life: the owner's choice)
BOTH = (WAPAMA, TUEEULALA)


def frame(f):
    """along(x, y) → (metres down the water, metres to its right), plan(s, u) → (x, y), on way.xy's plan"""
    a = math.radians(f['bearing']); fx, fy = math.sin(a), math.cos(a); x0, y0 = W.xy(*W.at(f['atM']))
    return (lambda x, y: ((x - x0) * fx + (y - y0) * fy, (x - x0) * fy - (y - y0) * fx)), (lambda s, u: (x0 + fx * s + fy * u, y0 + fy * s - fx * u))


def point(f, s, u=0.): return W.ll(*frame(f)[1](s, u))


def puff(along, y, n, wide, size, rise, thick=.14, drift=(8, 0), rate=.08, across=0): return dict(along=along, y=y, n=n, wide=wide, size=size, rise=rise, thick=thick, drift=list(drift), rate=rate, across=across)


def scene(f, **o): return {'name': f['name'], 'at': list(W.at(f['atM'])), 'bearing': f['bearing'], 'line': [list(q) for q in f['line']], 'bedM': 3.6, 'jointM': 11, 'deepM': 1.3, 'color': '#4b4a48', 'color2': '#77746e', 'pool': '#1d3a3c', 'foam': .85, 'flood': .85, **o}


def apply(S, api):
    wap = scene(WAPAMA, seed=5, spray=[puff(-360, 1566, 26, 34, 11, 26), puff(-303, 1478, 26, 38, 11, 26), puff(-151, 1338, 34, 56, 11, 26, .10, (18, 0)), puff(-106, 1238, 44, 64, 9, 20, .12, (26, 0), .07), puff(-60, 1213, 26, 40, 7, 10, .12, (18, 0)),
        # the set piece: what the last leap throws up blows across the bridges, thickest at its western end
        puff(-34, 1196, 54, 40, 6, 13, .20, (34, -10), .10), puff(-14, 1193, 60, 54, 5, 10, .17, (26, -16), .12, 14), puff(24, 1175, 24, 32, 6, 12, .15, (14, 0)), puff(42, 1160, 24, 34, 6, 10, .15, (12, 0))],
        # the rainbow, in the sun's own place opposite it (js/engine/routes.js: 27 degrees high, 245): over the bridges, as the rider comes up to them
        bow={'sun': [27, 245], 'along': -40, 'y': 1212, 'across': -46, 'size': 240, 'from': list(W.at(3270)), 'nearM': 170, 'strength': .9})
    tue = scene(TUEEULALA, seed=9, spray=[puff(-184, 1424, 14, 20, 8, 14, .10), puff(-165, 1306, 34, 30, 8, 20, .13, (14, 0)), puff(-128, 1277, 14, 18, 6, 10, .11), puff(-52, 1227, 12, 14, 5, 8, .10)])
    S['stepFalls'] = [wap, tue]; S['mountainRoad']['waterfalls'] = []

"""Pizzo Lucendro, stood straight ahead of the finish across the lake: a great pyramid of grey granite with one long shoulder, a snow gully down its middle and a small hanging ice field. The shaping is the Ortler's (tools/stelvio/ortler.py), read afresh with this mountain's own lines.
Frame: metres left (x) and towards the finish (y) of the summit, as seen from the pass."""
import importlib.util, math, os
import numpy as np
from . import way
_s = importlib.util.spec_from_file_location('tremola_lucendro_shape', os.path.join(way.ROOT, 'tools/stelvio/ortler.py')); shape = importlib.util.module_from_spec(_s); _s.loader.exec_module(shape)
BEARING, FAR, HIGH = 316., 3500., 3310.      # really south-west of the pass, 2,963 m, and hidden by nearer ridges
E0 = way.xy(way.END); PX, PY = E0[0] + math.sin(math.radians(BEARING)) * FAR, E0[1] + math.cos(math.radians(BEARING)) * FAR; PEAK = (*way.ll(PX, PY), HIGH)
T = math.radians(BEARING); FY = (-math.sin(T), -math.cos(T)); FX = (-math.cos(T), math.sin(T)); ROT = 180 - BEARING
def local(x, y): u, v = np.asarray(x) - PX, np.asarray(y) - PY; return u * FX[0] + v * FX[1], u * FY[0] + v * FY[1]
def world(a, b): return PX + np.asarray(a) * FX[0] + np.asarray(b) * FY[0], PY + np.asarray(a) * FX[1] + np.asarray(b) * FY[1]
shape.PEAK = PEAK; shape.BOX = (-2100, 2300, -800, 2300); shape.MIDY = 2600.; BOX, MIDY, CELL = shape.BOX, shape.MIDY, shape.CELL
shape.CRESTS = [[(0, 0, 3310, 8), (-150, 10, 3165, 6), (-270, 25, 3100, 5), (-370, 40, 3120, 5), (-520, 70, 2960, 8), (-760, 170, 2800, 10), (-900, 240, 2815, 6), (-1100, 380, 2650, 14), (-1500, 720, 2440, 24), (-2000, 1200, 2230, 40)],      # the left ridge: steps
                [(0, 0, 3310, 8), (130, -10, 3200, 10), (300, -20, 3125, 34), (560, 0, 3090, 44), (800, 40, 3040, 34), (960, 80, 2930, 10), (1060, 100, 2965, 6), (1200, 170, 2810, 10), (1500, 380, 2640, 20), (1850, 760, 2430, 30), (2200, 1200, 2240, 40)],      # the long shoulder on the right
                [(0, 0, 3310, 8), (-20, 180, 3090, 6), (-50, 380, 2900, 8), (-60, 470, 2885, 6), (-110, 760, 2690, 10), (-170, 1120, 2500, 16), (-230, 1600, 2300, 30)],      # the front pillar
                [(560, 0, 3090, 44), (600, 280, 2880, 8), (650, 440, 2860, 6), (720, 760, 2650, 12), (800, 1150, 2460, 20), (860, 1600, 2280, 36)],
                [(-760, 170, 2800, 10), (-740, 480, 2620, 8), (-760, 820, 2460, 16), (-800, 1300, 2290, 34)],
                [(300, 330, 2850, 120), (305, 400, 2835, 110), (310, 450, 2760, 60)],      # (the wall under the hanging ice)
                [(0, 0, 3310, 8), (20, -400, 3000, 40), (20, -780, 2700, 60)]]
shape.CAP = [(300, 60, 3075, 150), (302, 180, 2980, 170), (305, 300, 2905, 160), (308, 390, 2862, 140)]
shape.FLOW = [(320, 590, 2640, 90), (325, 760, 2560, 140), (320, 960, 2475, 150), (310, 1160, 2395, 110), (300, 1300, 2345, 70)]
shape.SIDE = [(-330, 420, 2780, 60), (-370, 620, 2660, 100), (-400, 840, 2540, 100), (-430, 1050, 2440, 60)]
shape.WEST = [(1000, 420, 2680, 50), (1030, 600, 2570, 90), (1060, 800, 2470, 80), (1080, 960, 2400, 50)]

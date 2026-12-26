"""The Galenstock, stood straight ahead of the finish: a white dome between two ridges of granite teeth, its ice cap breaking off over a wall, a glacier running down to the pass. The shaping is the Ortler's (tools/stelvio/ortler.py), read afresh with this mountain's own lines.
Frame: metres left (x) and towards the finish (y) of the summit, as seen from the pass."""
import importlib.util, math, os
import numpy as np
from . import way
_s = importlib.util.spec_from_file_location('furka_galenstock_shape', os.path.join(way.ROOT, 'tools/stelvio/ortler.py')); shape = importlib.util.module_from_spec(_s); _s.loader.exec_module(shape)
BEARING, FAR, HIGH = 47., 3850., 3640.      # really 2 degrees and 4.4 km off, 3,586 m, and hidden by the slope beside the pass
E0 = way.xy(way.END); PX, PY = E0[0] + math.sin(math.radians(BEARING)) * FAR, E0[1] + math.cos(math.radians(BEARING)) * FAR; PEAK = (*way.ll(PX, PY), HIGH)
T = math.radians(BEARING); FY = (-math.sin(T), -math.cos(T)); FX = (-math.cos(T), math.sin(T)); ROT = 180 - BEARING      # towards the finish; to the left as seen from it
def local(x, y): u, v = np.asarray(x) - PX, np.asarray(y) - PY; return u * FX[0] + v * FX[1], u * FY[0] + v * FY[1]
def world(a, b): return PX + np.asarray(a) * FX[0] + np.asarray(b) * FY[0], PY + np.asarray(a) * FX[1] + np.asarray(b) * FY[1]
shape.PEAK = PEAK; shape.BOX = (-2300, 2300, -900, 2500); shape.MIDY = 2850.; BOX, MIDY, CELL = shape.BOX, shape.MIDY, shape.CELL
shape.CRESTS = [[(0, 0, 3640, 70), (-300, -40, 3560, 46), (-560, 10, 3420, 18), (-760, 60, 3310, 8), (-880, 90, 3385, 6), (-1010, 130, 3250, 8), (-1140, 180, 3305, 5), (-1340, 290, 3090, 10), (-1700, 560, 2820, 20), (-2150, 1000, 2520, 40)],
                [(0, 0, 3640, 70), (280, -30, 3545, 40), (520, 30, 3370, 14), (690, 70, 3410, 6), (820, 110, 3270, 8), (980, 150, 3330, 5), (1100, 200, 3180, 8), (1230, 240, 3225, 5), (1500, 430, 2980, 12), (1800, 760, 2720, 24), (2150, 1200, 2480, 40)],
                [(-250, 40, 3520, 20), (-390, 330, 3300, 8), (-420, 520, 3320, 5), (-470, 740, 3060, 8), (-540, 1080, 2800, 14), (-600, 1560, 2520, 30)],
                [(330, 40, 3480, 16), (440, 330, 3230, 8), (480, 500, 3255, 5), (520, 720, 3010, 8), (590, 1080, 2760, 14), (640, 1520, 2500, 30)],
                [(40, 520, 3260, 190), (45, 620, 3250, 170), (50, 690, 3160, 100), (55, 760, 3060, 50)],
                [(0, 0, 3640, 70), (0, -420, 3380, 60), (0, -850, 3000, 60)]]
shape.CAP = [(0, -40, 3632, 220), (15, 180, 3530, 240), (32, 400, 3415, 240), (45, 600, 3312, 220)]
shape.FLOW = [(55, 840, 2975, 120), (58, 1060, 2870, 190), (55, 1310, 2745, 235), (45, 1600, 2610, 225), (30, 1900, 2490, 180), (20, 2180, 2400, 120)]
shape.SIDE = [(860, 380, 3080, 80), (840, 660, 2920, 140), (830, 960, 2760, 150), (840, 1260, 2610, 90)]
shape.WEST = [(-830, 380, 3080, 90), (-850, 660, 2920, 150), (-890, 980, 2750, 160), (-930, 1300, 2590, 100)]

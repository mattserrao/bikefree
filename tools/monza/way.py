"""The ridden line as the app has it: its metres (counted on an earth of 6,371,008.8 m) and its map (laid out on one of 6,378,137 m). m(p): a metre of plan.py -> the ride's; x east, z south from the scene's own middle. [monza, after monaco and tools/venice/way.py]"""
import math, os, re
import numpy as np
from . import plan
RIDE = plan.RIDE
_g = open(os.path.join(plan.ROOT, 'routes/parks/monza.gpx')).read(); LL = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', _g)])
XY = np.array([plan.xy(a, b) for a, b in LL]); D = np.r_[0, np.cumsum(np.hypot(*np.diff(XY, axis=0).T))] * RIDE; END = float(D[-1])
_P = np.array([plan.find(*q, d / RIDE - 60, d / RIDE + 60) for q, d in zip(LL, D)]); _P[-1] = plan.END; _P[0] = 0; _P = np.maximum.accumulate(_P)      # (looked for near its own metre only: the lap meets itself at the bridge; each metre of the plan goes to the ride's metre at the same place)
m = lambda p: round(float(np.interp(p, _P, D)), 1)
ll = lambda x, y: [round(v, 7) for v in plan.ll(x, y)]
LA0, LO0 = (LL[:, 0].min() + LL[:, 0].max()) / 2, (LL[:, 1].min() + LL[:, 1].max()) / 2; _k = plan.R * math.pi / 180; _kx = _k * math.cos(math.radians(LA0))
def scene_xz(x, y):
    """a place of the plan in the scene's own metres: east, south of the middle of the route"""
    a, o = plan.ll(x, y); return round((o - LO0) * _kx, 2), round(-(a - LA0) * _k, 2)

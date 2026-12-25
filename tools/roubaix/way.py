"""The ridden line as the app has it: m(p), a metre of plan.py → the ride's (counted on the smaller earth); its map, x east and z south of the middle of the route. [roubaix treatment, 25 Dec 2026]"""
import math, os, re
import numpy as np
from . import plan
_g = open(os.path.join(plan.ROOT, 'routes/parks/roubaix.gpx')).read(); LL = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', _g)])
XY = np.array([plan.xy(a, b) for a, b in LL]); D = np.r_[0, np.cumsum(np.hypot(*np.diff(XY, axis=0).T))] * plan.RIDE; END = float(D[-1])
m = lambda p: round(float(p) * plan.RIDE, 1)
ll = lambda x, y: [round(float(v), 7) for v in plan.ll(x, y)]
LA0, LO0 = (LL[:, 0].min() + LL[:, 0].max()) / 2, (LL[:, 1].min() + LL[:, 1].max()) / 2; _k = plan.R * math.pi / 180; _kx = _k * math.cos(math.radians(LA0))
def scene_xz(x, y): a, o = plan.ll(x, y); return round((o - LO0) * _kx, 2), round(-(a - LA0) * _k, 2)

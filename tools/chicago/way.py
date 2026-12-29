"""The ridden line as the app has it: its metres (counted on an earth of 6,371,008.8 m) and its map (laid out on one of 6,378,137 m). m(p): a metre of plan.py -> the ride's; x east, z south from the scene's own middle. [chicago, after tools/venice/way.py]"""
import json, math, os, re
import numpy as np
from . import plan
RIDE = plan.RIDE
_g = open(os.path.join(plan.ROOT, 'routes/parks/chicago.gpx')).read(); LL = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', _g)])
XY = np.array([plan.xy(a, b) for a, b in LL]); D = np.r_[0, np.cumsum(np.hypot(*np.diff(XY, axis=0).T))] * RIDE; END = float(D[-1])
_P = [0.0]      # (the road file has a point every 10 m and cuts its bends a little: each metre of the plan goes to the ride's metre at the same place)
for _q in XY[1:]: _P.append(plan.find(*_q, _P[-1] + 2, _P[-1] + 26))
_P[-1] = plan.END; _P = np.array(_P)
m = lambda p: round(float(np.interp(p, _P, D)), 1)
back = lambda r: float(np.interp(r, D, _P))      # the ride's metre -> the plan's
ll = lambda x, y: [round(v, 7) for v in plan.ll(x, y)]
LA0, LO0 = (LL[:, 0].min() + LL[:, 0].max()) / 2, (LL[:, 1].min() + LL[:, 1].max()) / 2; _k = plan.R * math.pi / 180; _kx = _k * math.cos(math.radians(LA0))
def scene_xz(x, y):
    """a place of the plan in the scene's own metres: east, south of the middle of the route"""
    a, o = plan.ll(x, y); return round((o - LO0) * _kx, 2), round(-(a - LA0) * _k, 2)
if __name__ == '__main__': print('end', END, plan.END, 'most drift plan metre - ride metre', max(abs(_P - D)).round(1))

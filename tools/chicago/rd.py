"""The road as the game rides it (ridden.json, written out of the running game): everything beside it is laid by this line, in the ride's own metres, so that nothing drifts. A place on the map stays plan.py's: metres east, north. [chicago, after tools/monaco/rd.py]"""
import json, math, os
import numpy as np
from shapely.geometry import LineString, Polygon
from . import plan, way as W
_d = json.load(open(os.path.join(plan.ROOT, 'tools/chicago/ridden.json'))); END = _d['end']; _q = np.array(_d['q'], float)
_ox, _oz = W.scene_xz(0, 0); _sx = (W.scene_xz(1000, 0)[0] - _ox) / 1000; _sz = (W.scene_xz(0, 1000)[1] - _oz) / 1000
xz = lambda x, y: (round(_ox + x * _sx, 3), round(_oz + y * _sz, 3))
L = np.c_[(_q[:, 0] - _ox) / _sx, (_q[:, 1] - _oz) / _sz]; Y = _q[:, 2]; N = len(L); S = np.arange(N, dtype=float); _r = np.c_[_q[:, 3] / _sx, _q[:, 4] / _sz]; _r /= np.hypot(*_r.T)[:, None]
_i = lambda A, m: np.array([np.interp(m, S, A[:, k]) for k in range(2)])
at = lambda m: _i(L, m)
def right(m): r = _i(_r, m); return r / np.hypot(*r)
def way(m): r = right(m); return np.array((-r[1], r[0]))
def off(m, d=0, along=0): return at(m) + d * right(m) + along * way(m)
height = lambda m: float(np.interp(m, S, Y))
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
ROAD = LineString(L)
pm = lambda p: find(*plan.at(p), max(0, W.m(p) - 40), W.m(p) + 40)      # a metre of plan.py -> the ride's
for _n in 'DRIVE MONROE MOUTH OAK OFF WELLS LTRACKS KINZIE1 WBRIDGE WACKER1 VANBUREN WABASH LAKE MICHLAKE1 RAMP FOOT UNDER STATE1 CLARK LASALLE WACKER2 FBRIDGE KINZIE KINZIE2 STATE2 OHIO MICH MBRIDGE OVER MICHLAKE2 CONGRESS'.split(): globals()[_n] = round(pm(getattr(plan, _n)))
def line(a, b, d=0, step=2): return LineString([tuple(off(m, d)) for m in np.arange(a, b + .1, step)])
def strip(a, b, l, r, step=2): m = np.append(np.arange(a, b, step), b); return Polygon([tuple(off(x, l)) for x in m] + [tuple(off(x, r)) for x in m[::-1]]).buffer(0)
if __name__ == '__main__':
    print('ridden', END, 'heights', Y.min(), Y.max(), 'off the plan by at most', round(max(np.hypot(*(at(m) - plan.at(W.back(m)))) for m in range(0, int(END), 10)), 2)); print({k: v for k, v in globals().items() if k.isupper() and isinstance(v, int)})

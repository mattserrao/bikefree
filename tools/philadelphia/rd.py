"""The road as the game rides it (ridden.json, written out of the running game by tools/philadelphia/ridden.sh): everything beside it is laid by this line, in the ride's own metres, so that nothing drifts. A place on the map stays plan.py's: metres east, north. [philadelphia, 30 Dec 2026, after tools/guanajuato/rd.py]"""
import json, math, os
import numpy as np
from shapely.geometry import LineString, Polygon
from . import plan, way as W
_f = os.path.join(plan.ROOT, 'tools/philadelphia/ridden.json')
_ox, _oz = W.scene_xz(0, 0); _sx = (W.scene_xz(1000, 0)[0] - _ox) / 1000; _sz = (W.scene_xz(0, 1000)[1] - _oz) / 1000      # the map's own middle in the scene
xz = lambda x, y: (round(_ox + x * _sx, 3), round(_oz + y * _sz, 3))
if os.path.exists(_f): _d = json.load(open(_f)); END = _d['end']; _q = np.array(_d['q'], float)
else:      # (before the game has ever run the route: the plan's own line)
    END = W.END; _m = np.interp(np.arange(int(END) + 1), W.D, W._P); _p = np.array([plan.at(v) for v in _m]); _u = np.array([plan.way(v) for v in _m]); _q = np.c_[_ox + _p[:, 0] * _sx, _oz + _p[:, 1] * _sz, [plan.height(v) for v in _m], _u[:, 1], _u[:, 0]]
L = np.c_[(_q[:, 0] - _ox) / _sx, (_q[:, 1] - _oz) / _sz]; Y = _q[:, 2]; N = len(L); S = np.arange(N, dtype=float)
_r = np.c_[_q[:, 3] / _sx, _q[:, 4] / _sz]; _r /= np.hypot(*_r.T)[:, None]
_i = lambda A, m: np.array([np.interp(m, S, A[:, k]) for k in range(A.shape[1])])
def right(m): r = _i(_r, m); return r / np.hypot(*r)
def way(m): r = right(m); return np.array((-r[1], r[0]))
def at(m): p = _i(L, m); return p + max(0, m - S[-1]) * way(S[-1]) + min(0, m) * way(0)      # (it goes on straight past its ends)
def off(m, d=0, along=0): return at(m) + d * right(m) + along * way(m)
height = lambda m: float(np.interp(m, S, Y))
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
ROAD = LineString(L)
pm = lambda p: find(*plan.at(p), max(0, W.m(p) - 60), W.m(p) + 60)      # a metre of plan.py -> the ride's
for _n in plan.MARKS: globals()[_n] = round(pm(getattr(plan, _n)))
# a metre of the ride as it was first built (30 Dec 2026) -> the same place now, in proportion between two named places
_WAS = {'FITZWATER': 1969, 'CHESTNUT': 2986, 'HALL6': 3390, 'FRONT1': 4106, 'DELAWARE': 4213, 'BFB': 4803, 'GARDEN': 5603, 'FRANKFORD': 6142, 'ELIN': 6763, 'ELOUT': 7452, 'AMERICAN': 7914, 'GIRARD': 8671, 'BROAD1': 10362, 'COLLEGE': 11358, 'COLLEGE2': 12017, 'BREWERY': 13116, 'KELLY': 13398, 'BOATS': 14081, 'SEDGLEY': 14391, 'FAIRMOUNT': 14845, 'CREST': 15957, 'BROAD2': 16631, 'HALLIN': 18109, 'HALLOUT': 18308, 'PARKWAY': 18456, 'LOGANIN': 18843, 'LOGANOUT': 19028, 'OVAL': 19754, 'RAMP0': 20033, 'LASTSTEP': 20112}
_wk = {**_WAS, 'LASTSTEP': 20033 + LASTSTEP - RAMP0}
was = lambda m: round(float(np.interp(m, [1019, *_wk.values()], [0, *(globals()[n] for n in _wk)])))
PK0 = AMERICAN + 320; PK1 = PK0 + 96      # the packing house, ridden through
def line(a, b, d=0, step=2): return LineString([tuple(off(m, d)) for m in np.arange(a, b + .1, step)])
def strip(a, b, l, r, step=2): m = np.append(np.arange(a, b, step), b); return Polygon([tuple(off(x, l)) for x in m] + [tuple(off(x, r)) for x in m[::-1]]).buffer(0)
if __name__ == '__main__':
    print('ridden', END, 'heights', Y.min(), Y.max(), 'off the plan by at most', round(max(np.hypot(*(at(m) - plan.at(np.interp(m, W.D, W._P)))) for m in range(0, int(END), 10)), 2)); print({k: globals()[k] for k in plan.MARKS})

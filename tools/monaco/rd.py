"""The road as the game rides it (ridden.json, written out of the running game): everything beside it is laid by this line, in the ride's own metres, so that nothing drifts. A place on the map stays plan.py's: metres east, north. [monaco, 27 Dec 2026]"""
import json, math, os
import numpy as np
from shapely.geometry import LineString, Polygon
from . import plan, way as W
_d = json.load(open(os.path.join(plan.ROOT, 'tools/monaco/ridden.json'))); END = _d['end']; _q = np.array(_d['q'], float)
_ox, _oz = W.scene_xz(0, 0)      # the map's own middle in the scene
_sx = (W.scene_xz(1000, 0)[0] - _ox) / 1000; _sz = (W.scene_xz(0, 1000)[1] - _oz) / 1000
xz = lambda x, y: (round(_ox + x * _sx, 3), round(_oz + y * _sz, 3))
L = np.c_[(_q[:, 0] - _ox) / _sx, (_q[:, 1] - _oz) / _sz]; Y = _q[:, 2]; N = len(L); S = np.arange(N, dtype=float)
_r = np.c_[_q[:, 3] / _sx, _q[:, 4] / _sz]; _r /= np.hypot(*_r.T)[:, None]
_i = lambda A, m: np.array([np.interp(m % END, np.r_[S, END], np.r_[A[:, k], A[0, k]]) for k in range(A.shape[1])])
at = lambda m: _i(L, m)
def right(m): r = _i(_r, m); return r / np.hypot(*r)
def way(m): r = right(m); return np.array((-r[1], r[0]))
def off(m, d=0, along=0): return at(m) + d * right(m) + along * way(m)
height = lambda m: float(np.interp(m % END, np.r_[S, END], np.r_[Y, Y[0]]))
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
ROAD = LineString(np.r_[L, L[:1]])
pm = lambda p: find(*plan.at(p), max(0, W.m(p) - 60), W.m(p) + 60)      # a metre of plan.py -> the ride's
DEVOTE, MASSENET, SQUARE, MIRABEAU, HAIRPIN, PORTIER, TUN0, TUN1, CHICANE, TABAC, POOL, RASCASSE, LAST = (round(pm(p)) for p in (plan.DEVOTE, plan.MASSENET, plan.SQUARE, plan.MIRABEAU, plan.HAIRPIN, plan.PORTIER, plan.TUN0, plan.TUN1, plan.CHICANE, plan.TABAC, plan.POOL, plan.RASCASSE, plan.LAST))
def line(a, b, d=0, step=2): return LineString([tuple(off(m, d)) for m in np.arange(a, b + .1, step)])
def strip(a, b, l, r, step=2): m = np.arange(a, b + .1, step); return Polygon([tuple(off(x, l)) for x in m] + [tuple(off(x, r)) for x in m[::-1]]).buffer(0)
if __name__ == '__main__':
    print('ridden', END, 'heights', Y.min(), Y.max(), 'off the plan by at most', round(max(np.hypot(*(at(m) - plan.at(np.interp(m, W.D, W._P)))) for m in range(0, 3330, 5)), 2))
    print({k: (globals()[k], round(height(globals()[k]), 1)) for k in 'DEVOTE MASSENET SQUARE MIRABEAU HAIRPIN PORTIER TUN0 TUN1 CHICANE TABAC POOL RASCASSE LAST'.split()})
    h = np.unwrap(np.arctan2(_r[:, 0], _r[:, 1])); c = np.abs(np.gradient(h)); print('tightest', [(i, round(1 / c[i], 1)) for i in range(8, N - 8) if c[i] > 1 / 20 and c[i] == c[max(0, i - 12):i + 12].max()])
    for m in (1160, 1180, 1200, 1220, 1240, 1260, 1280, 1300, 1320): p = at(m); k = np.abs(S - m) > 60; q = np.hypot(*(L[k] - p).T); j = q.argmin(); print(m, 'h', round(height(m), 1), 'nearest other leg', round(q[j], 1), 'm', int(S[k][j]), 'h', round(Y[k][j], 1))

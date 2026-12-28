"""The road as the game rides it (ridden.json, written out of the running game by tools/guanajuato/ridden.sh): everything beside it is laid by this line, in the ride's own metres, so that nothing drifts. A place on the map stays plan.py's: metres east, north. [guanajuato, 28 Dec 2026, after tools/monaco/rd.py]"""
import json, math, os
import numpy as np
from shapely.geometry import LineString, Polygon
from . import plan, way as W
_f = os.path.join(plan.ROOT, 'tools/guanajuato/ridden.json')
_ox, _oz = W.scene_xz(0, 0); _sx = (W.scene_xz(1000, 0)[0] - _ox) / 1000; _sz = (W.scene_xz(0, 1000)[1] - _oz) / 1000      # the map's own middle in the scene
xz = lambda x, y: (round(_ox + x * _sx, 3), round(_oz + y * _sz, 3))
if os.path.exists(_f): _d = json.load(open(_f)); END = _d['end']; _q = np.array(_d['q'], float)
else:      # (before the game has ever run the route: the plan's own line)
    END = W.END; _m = np.interp(np.arange(int(END) + 1), W.D, W._P); _p = np.array([plan.at(v) for v in _m]); _u = np.array([plan.way(v) for v in _m]); _q = np.c_[_ox + _p[:, 0] * _sx, _oz + _p[:, 1] * _sz, [plan.height(v) for v in _m], _u[:, 1], _u[:, 0]]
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
THEATRE, UNDER0, MID0, MID1, UNDER1, MARKET, RAVINE, LOOKOUT, RIDGE, DAM, PASEO, GARDENS, CANDLE0, CANDLE1 = (round(pm(getattr(plan, n))) for n in 'THEATRE UNDER0 MID0 MID1 UNDER1 MARKET RAVINE LOOKOUT RIDGE DAM PASEO GARDENS CANDLE0 CANDLE1'.split())
BORES = [(UNDER0, MID0), (MID1, UNDER1), (CANDLE0, CANDLE1)]      # where there is a roof over the rider; between the first two an open cut under little bridges
SUNK = [(UNDER0 - 62, UNDER1 + 60), (CANDLE0 - 60, CANDLE1 + 14)]      # the whole length that lies between walls
def line(a, b, d=0, step=2): return LineString([tuple(off(m, d)) for m in np.arange(a, b + .1, step)])
def strip(a, b, l, r, step=2): m = np.arange(a, b + .1, step); return Polygon([tuple(off(x, l)) for x in m] + [tuple(off(x, r)) for x in m[::-1]]).buffer(0)
within = lambda m, G, e=0: any(a - e <= m <= b + e for a, b in G)
ROOF = 8.6      # the street above lies so far over the road below
def over(m):
    """how high the town's own ground stands over the road at m: nothing in the open, ROOF over the sunk streets, a ramp between"""
    for (a, b), (c, d) in ((SUNK[0], (UNDER0, UNDER1)), (SUNK[1], (CANDLE0, CANDLE1))):
        if a < m < b: k = min(1, (m - a) / (c - a), (b - m) / (b - d)); k = max(0, k); return ROOF * k * k * (3 - 2 * k)
    return 0.0
SH = find(-104, 104, 0, 400)      # (the places below were first counted from the middle of the square: K moves them)
K = lambda m: m + SH
if __name__ == '__main__':
    print('ridden', END, 'heights', Y.min(), Y.max(), 'off the plan by at most', round(max(np.hypot(*(at(m) - plan.at(np.interp(m, W.D, W._P)))) for m in range(0, int(END), 5)), 2)); print({k: (globals()[k], round(height(globals()[k]), 1)) for k in 'THEATRE UNDER0 MID0 MID1 UNDER1 MARKET RAVINE LOOKOUT RIDGE DAM PASEO GARDENS CANDLE0 CANDLE1'.split()})

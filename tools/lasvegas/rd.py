"""The road as the game rides it (ridden.json, written out of the running game): everything beside it is laid by this line, in the ride's own metres. A place on the map stays plan.py's: metres east, north. [lasvegas, 28 Dec 2026, after monaco]"""
import json, math, os
import numpy as np
from shapely.geometry import LineString, Polygon
from . import plan, way as W
_d = json.load(open(os.path.join(plan.ROOT, 'tools/lasvegas/ridden.json'))); END = _d['end']; _q = np.array([q[:3] for q in _d['q']], float)
_ox, _oz = W.scene_xz(0, 0); _sx = (W.scene_xz(1000, 0)[0] - _ox) / 1000; _sz = (W.scene_xz(0, 1000)[1] - _oz) / 1000
xz = lambda x, y: (round(_ox + x * _sx, 3), round(_oz + y * _sz, 3))
L = np.c_[(_q[:, 0] - _ox) / _sx, (_q[:, 1] - _oz) / _sz]; Y = _q[:, 2]; N = len(L); S = np.arange(N, dtype=float)
_w = np.roll(L, -2, 0) - np.roll(L, 2, 0); _w /= np.hypot(*_w.T)[:, None]; _r = np.c_[_w[:, 1], -_w[:, 0]]
_i = lambda A, m: np.array([np.interp(m % END, np.r_[S, END], np.r_[A[:, k], A[0, k]]) for k in range(A.shape[1])])
at = lambda m: _i(L, m)
def right(m): r = _i(_r, m); return r / np.hypot(*r)
def way(m): r = right(m); return np.array((-r[1], r[0]))
def off(m, d=0, along=0): return at(m) + d * right(m) + along * way(m)
height = lambda m: float(np.interp(m % END, np.r_[S, END], np.r_[Y, Y[0]]))
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
ROAD = LineString(np.r_[L, L[:1]])
_c = np.convolve(np.r_[(q := np.gradient(np.unwrap(np.arctan2(_w[:, 0], _w[:, 1]))))[-12:], q, q[:12]], np.ones(25) / 25, 'same')[12:-12]
turn = lambda m: float(_c[int(m) % N])      # how fast the road turns there (1/m, + to the right)
def strip(a, b, l, r, step=2): m = np.arange(a, b + .1, step); return Polygon([tuple(off(x, l)) for x in m] + [tuple(off(x, r)) for x in m[::-1]]).buffer(0)
if __name__ == '__main__':
    print('ridden', END, 'heights', Y.min(), Y.max(), 'off the plan by at most', round(max(math.dist(at(m), plan.at(m)) for m in range(0, int(END), 5)), 2))

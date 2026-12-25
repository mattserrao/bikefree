"""[cairo, 25 Dec 2026] The town plan beside the line, in one place: how wide each street and square is, where the canals run, how broad the avenue's apron. Known to the floors (ways.py) and to whoever stands on them (city.py, country.py, giza.py). plan.py's metres."""
import numpy as np
from . import plan as P
from .plan import END, L, S, at, find, height, off, way
LANE = 5.95      # from the road's middle to the house fronts
# squares and wider places: from, to, left, right (metres from the middle to the fronts)
WIDER = [(0, 70, 13, 13), (300, 356, 5.95, 17), (610, 716, 20, 5.95), (985, 1040, 5.95, 13), (1236, 1330, 16, 5.95), (1530, 1580, 5.95, 14), (P.GATE - 64, P.GATE - 16, 17, 17), (P.GATE + 22, P.GATE + 80, 15, 15), (2380, 2440, 5.95, 16)]
CITY1 = P.QUAY - 18      # where the lanes open to the river
def wide(m, sd):
    w = LANE
    for a, b, l, r in WIDER:
        if a <= m <= b: w = max(w, l if sd < 0 else r)
    if abs(m - P.GATE - 7) < 9: w = 4.6
    return w
def floors(): return [(0, CITY1, 0, 0)]
_sm = np.arange(P.QUAY - 40, P.BR0 + 40, 2.0)
def _bank():      # metres right of the road to the river's edge
    o = []
    for m in _sm:
        d = 60.
        for k in np.arange(3, 60, .5):
            p = off(m, k); c, w = P.nile(p[1])
            if abs(p[0] - c) < w: d = k; break
        o.append(d)
    o = np.minimum(np.array(o), 13.0); return np.convolve(np.pad(o, 8, mode='edge'), np.ones(17) / 17, 'valid')
_bk = _bank()
def bank(m): return float(np.interp(m, _sm, _bk))
F0 = P.BR1
CANALS = [(F0 + 330, F0 + 900, 13.5, 6.0), (F0 + 1040, F0 + 1800, -14.0, 6.5), (F0 + 2090, F0 + 2520, 14.0, 6.0)]      # from, to, middle (right of the road), width of water
V1, V2 = (find(4700, -1620) - 130, find(4700, -1620) + 260), (find(4880, -2380) + 20, find(4880, -2380) + 430)      # the two villages
def apron(m):
    if m < P.TEMPLE0 - 8: return 9 + 9 * np.clip((m - P.TEMPLE0 + 40) / 32, 0, 1)
    if m < P.TEMPLE1 + 12: return 17.5
    if m < P.SPHINXM - 70: return 10.5
    return 10.5 + 14 * np.clip((m - P.SPHINXM + 70) / 60, 0, 1)

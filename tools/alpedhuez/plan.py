"""Every place and measure of the treatment, in metres of the ride. BAYS: the platforms at the outside of the 21 bends."""
import functools, json, math, os
import numpy as np
from . import BENDS, way
AT = {21 - k: m for k, m in enumerate(BENDS)}; CLIMB = (113950, 125080)
TOWN = (111020, 113210); RESORT = (125940, 126930); ORANGE = (120560, 121130); GORGE = (40760, 43500)


def turn(m, r=24): return sum((way.head(m + a + 2) - way.head(m + a) + 180) % 360 - 180 for a in range(-r, r, 2))      # (+: to the right)
OUTER = {n: 'left' if turn(m) > 0 else 'right' for n, m in AT.items()}
INNER = {n: 'left' if o == 'right' else 'right' for n, o in OUTER.items()}
sign = lambda sd: 1 if sd == 'right' else -1


def _room(m, sd, out, half):      # as far as a platform can swing out without coming near another leg
    s = np.arange(len(way.A)) * way.STEP; k = (np.abs(s - m) > 60) & (np.abs(s - m) < 3000); X = way.XY[k]
    while out > 8:
        P = [way.at(m + a, sign(sd) * l) for a in range(-half - 8, half + 9, 4) for l in (out * .5, out * .75, out)]; d = min(np.hypot((lo - way.LO0) * way.KX - X[:, 0], (la - way.LA0) * way.K - X[:, 1]).min() for la, lo in P)
        if d > 9.5: return out
        out -= .5
    return 0


WANT = {n: (13.5, 13) for n in AT}; WANT.update({21: (15, 15), 16: (17, 16), 12: (16, 14), 10: (15, 13), 8: (17, 15), 7: (21, 26), 6: (15, 14), 5: (17, 16), 3: (16, 14), 1: (18, 16)})      # (how far out, how long each way)
WIDE = {n: (_room(AT[n], OUTER[n], o, h), h) for n, (o, h) in WANT.items()}; WIDE = {n: q for n, q in WIDE.items() if q[0]}
BAYS = [(AT[n], OUTER[n], h, o) for n, (o, h) in WIDE.items()]
def legs(a, b):      # between the bends: at a bend and its platform the ground stays level with the road, right across
    marks = [(a - 7, 7), *[(m, WIDE.get(n, (0, 0))[1] + 12) for n, m in sorted(AT.items(), key=lambda q: q[1]) if a < m < b], (b + 7, 7)]; return [(p + s, q - e) for (p, s), (q, e) in zip(marks, marks[1:]) if q - e - p - s > 20]


def hill(side, a, b):      # the metres with the mountain on this side: no wall there
    out = []
    for m in range(a, b, 5):
        if way.uphill(m) == side and min(abs(m - q) for q in BENDS) > 26:
            if out and m - out[-1][1] <= 5: out[-1][1] = m
            else: out.append([m, m])
    return [[p - 4, q + 4] for p, q in out if q - p > 15]

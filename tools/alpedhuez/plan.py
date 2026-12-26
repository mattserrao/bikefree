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


def _seen(p, m, back):      # where a thing stands in the rider's picture from so many metres before the bend: degrees to the right, metres away
    e = way.at(m - back, 1.2); dx, dy = (p[1] - e[1]) * way.KX, (p[0] - e[0]) * way.K; return (math.degrees(math.atan2(dx, dy)) - way.head(m - back) + 180) % 360 - 180, math.hypot(dx, dy)


def _stone(n):      # the spot for the number where the rider has it beside his picture's middle, not behind his own back, as he comes up to the bend
    m = AT[n]; best = None
    for al in range(-26, 11, 2):
        for sd in ((OUTER[n], INNER[n]) if n != 10 else (OUTER[n],)):
            for l in (6.8, 7.6, 9, 10.5, 12):
                if sd == OUTER[n] and abs(al) < WIDE[n][1]:
                    if l > WIDE[n][0] - 1.6: continue
                elif l > 8: continue
                p = way.at(m + al, sign(sd) * l); up = way.ground(*p) - way.h(m + al)
                if not -.5 < up < 1.6 or way.beside(m + al, sign(sd) * l) is None: continue
                j = np.hypot((p[1] - way.LO0) * way.KX - way.XY[:, 0], (p[0] - way.LA0) * way.K - way.XY[:, 1]).min()
                if j < 6.3: continue
                cost = (1.5 if sd != OUTER[n] else 0) + abs(up) * .6
                for back, w in ((48, 1), (36, 1.4), (26, 1)):
                    a, d = _seen(p, m, back); a = abs(a); cost += w * (max(0, 8 - a) * .5 + max(0, a - 17) * .16 + max(0, d - 40) * .05 + max(0, 12 - d) * .3)
                if best is None or cost < best[0]: best = (cost, al, sd, l, p)
    return best
STONES = {n: _stone(n) for n in AT}

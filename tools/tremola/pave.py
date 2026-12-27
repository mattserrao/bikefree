"""The pavements of Airolo as they are drawn: pieces of some 24 m, each modelled on the road's own line and height, flush with the setts, so that band and flags run on without a step; deeper where a square opens. street_kit.py bakes them, airolo.py sets them down."""
import numpy as np
from . import way
TO = 704.; LAT, TOP = 3.12, .095                      # where they begin, how high over the road
WIDER = {'right': [(196, 254, 16.4), (430, 472, 13.), (550, 612, 11.6)], 'left': [(206, 264, 15.6), (328, 378, 13.6)]}
def back(m, sd): return next((w for a, b, w in WIDER[sd] if a <= m < b), 9.2 if m < 178 else 7.4)


def cuts(sd): return sorted({0., 178., TO, *(float(q) for a, b, _ in WIDER[sd] for q in (a, b))})
def sections():
    """[(asset, from, to, side, how deep)]"""
    out = []
    for sd in ('left', 'right'):
        C = cuts(sd)
        for a, b in zip(C, C[1:]): n = max(1, round((b - a) / 26)); out += [(f'tr_lastre{sd[0]}{int(a + (b - a) * i / n)}', a + (b - a) * i / n, a + (b - a) * (i + 1) / n, sd, back((a + b) / 2, sd)) for i in range(n)]
    # the forecourt of Motto Bartola: inn and fort on one side, the barracks on the other
    for sd, a0, a1, deep in (('right', 5376., 5464., 12.5), ('left', 5354., 5424., 9.4)): n = round((a1 - a0) / 18); out += [(f'tr_lastrem{sd[0]}{i}', a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n, sd, deep) for i in range(n)]
    return out


SILLS = {'tr_soglia0': 745., 'tr_soglia1': 6998.}      # a row of long granite stones across the road where the setts begin or end
def sill(M, rgb, at_):
    def f(far):
        m = M(int(at_)); o = at(at_, 0, 0); e = np.linspace(-3.25, 3.25, 8)
        for l0, l1 in zip(e, e[1:]): p = [tuple(at(at_ + d, l, TOP + .012 + .075 * (1 - (l / 3.25) ** 2)) - o) for d, l in ((-.34, l0 + .015), (.34, l0 + .015), (.34, l1 - .015), (-.34, l1 - .015))]; g = np.cross(np.subtract(p[1], p[0]), np.subtract(p[3], p[0])); m.add(p if g[1] > 0 else p[::-1], [(0, 1, 0)] * 4, rgb('#a39f95') * m.R.uniform(.93, 1.07), [0, 1, 2, 0, 2, 3])
        return m
    return f


def at(m, r, h): x, y = way.xy(m, r); return np.array((x, way.h(m) + h, -y))
def origin(a, b): return at((a + b) / 2, 0, 0)


def model(M, rgb, a, b, sd, deep):
    def f(far):
        m = M(int(a) + (900 if sd == 'right' else 1900)); s = 1 if sd == 'right' else -1; o = origin(a, b); P = lambda q, l, h: tuple(at(q, s * l, h) - o); R = m.R
        def flat(u, v, l0, l1, h, c): p = [P(u, l0, h), P(v, l0, h), P(v, l1, h), P(u, l1, h)]; g = np.cross(np.subtract(p[1], p[0]), np.subtract(p[3], p[0])); m.add(p if g[1] > 0 else p[::-1], [(0, 1, 0)] * 4, c, [0, 1, 2, 0, 2, 3])
        n = max(1, round((b - a) / (4 if not far else 9))); e = np.linspace(a, b, n + 1)
        for u, v in zip(e, e[1:]): flat(u, v, LAT, deep, TOP - .03, rgb('#55534e')); flat(u, v, LAT, LAT + .34, TOP + .01, rgb('#b5b1a6') * R.uniform(.95, 1.04)); m.quad(P(u, deep, TOP), P(v, deep, TOP), P(v, deep, -.6), P(u, deep, -.6), '#6c6a65', both=True)
        rows = max(2, round((deep - LAT - .34) / (.95 if not far else 2.4))); L = np.linspace(LAT + .36, deep, rows + 1)
        for l0, l1 in zip(L, L[1:]):
            w = 1.45 if not far else 6.; q = a - R.uniform(0, w)
            while q < b:
                r = q + w * R.uniform(.7, 1.35); u, v = max(a, q) + .02, min(b, r) - .02; q = r
                if v - u > .1: flat(u, v, l0 + .02, l1 - .02, TOP, rgb(('#85837c', '#92908a', '#7a7872', '#9b988f')[int(R.integers(4))]) * R.uniform(.92, 1.08))
        return m
    return f

"""The pavements of Masca's streets as they are drawn: pieces of some 24 m, each modelled on the road's own line and height (kit.py bakes them, build.py sets them down), so that kerb and flags run through every bend without a step."""
import numpy as np
from . import way as W
LAT, BACK = 3.62, 8.25
STREETS = [(0, 330, 'left'), (0, 330, 'right'), (5046, 5172, 'left'), (5046, 5172, 'right'), (5862, 5994, 'left'), (5862, 5994, 'right'), (7212, 7278, 'right'), (12412, 12640, 'left'), (12412, 12640, 'right'), (12932, 13322, 'left'), (12932, 13322, 'right'), (15884, 16334, 'left'), (15884, 16334, 'right'), (20894, 22078, 'left'), (20894, 22078, 'right')]


def sections():
    """[(asset, from, to, side)]"""
    out = []
    for a, b, sd in STREETS: n = max(1, round((b - a) / 24)); out += [(f'mc_paso{int(a)}{sd[0]}{i}', a + (b - a) * i / n, a + (b - a) * (i + 1) / n, sd, i == 0, i == n - 1) for i in range(n)]
    return out


def model(m, a, b, sd, first, last, far, rgb, tint):
    s = 1 if sd == 'right' else -1; mid = (a + b) / 2; x0, z0 = W.plan(mid); y0 = float(np.interp(mid, W.M, W.Y)); L = lambda v, k: float(np.interp(v, W.M, k))
    def P(q, lat, h): return (L(q, W.X) - L(q, W.FZ) * s * lat - x0, L(q, W.Y) - .02 + h - y0, L(q, W.Z) + L(q, W.FX) * s * lat - z0)
    def quad(p, n, c): v = np.array(p); g = np.cross(v[1] - v[0], v[3] - v[0]); m.add(p, [n] * 4, rgb(c), [0, 1, 2, 0, 2, 3] if g @ np.array(n) > 0 else [0, 2, 1, 0, 3, 2])
    R = np.random.default_rng(int(a) + (s > 0)); UP = (0, 1, 0); step = 2.4 if not far else 8; n = max(1, round((b - a) / step)); e = np.linspace(a, b, n + 1); k = 0
    for u, v in zip(e, e[1:]):
        t = (-(L((u + v) / 2, W.FZ)) * s, 0, L((u + v) / 2, W.FX) * s); quad([P(u, 3.86, .15), P(v, 3.86, .15), P(v, BACK, .15), P(u, BACK, .15)], UP, '#6a635a')
        quad([P(u, LAT, .18), P(v, LAT, .18), P(v, 3.9, .18), P(u, 3.9, .18)], UP, '#c9c1b2'); quad([P(u, LAT, .18), P(v, LAT, .18), P(v, LAT, -.45), P(u, LAT, -.45)], tuple(-q for q in t), '#b9b1a2'); quad([P(u, BACK, .15), P(v, BACK, .15), P(v, BACK, -.5), P(u, BACK, -.5)], t, '#6a635a')
    lats = np.linspace(3.92, BACK, 4 if not far else 2)
    for l0, l1 in zip(lats, lats[1:]):
        w = 1.9 if not far else 9; q = a - R.uniform(0, w)
        while q < b:
            r = q + w * R.uniform(.75, 1.3); u, v = max(a, q) + .015, min(b, r) - .015; q = r
            if v - u > .1: quad([P(u, l0 + .015, .165), P(v, l0 + .015, .165), P(v, l1 - .015, .165), P(u, l1 - .015, .165)], UP, tint(('#8a8278', '#978e82', '#7f776e', '#90877b')[int(R.integers(4))], R.uniform(.92, 1.1)))
    for on, q, d in ((first, a, -1), (last, b, 1)):
        if on: quad([P(q, LAT, .18), P(q, BACK, .165), P(q, BACK, -.5), P(q, LAT, -.45)], (d * L(q, W.FX), 0, d * L(q, W.FZ)), '#b9b1a2')
    return m

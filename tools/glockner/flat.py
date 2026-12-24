"""What lies along the road's own line, laid in true metres so that it follows bend and gradient: Ferleiten's forecourt with its kerbs, bend 12's number in the snow, the parapets of the meltwater bridge."""
import math
import numpy as np
import way
from pittsburgh_kit import M, rgb
STONE, KERB, SETT, ASPH, WHITE = '#8e9089', '#b4b2aa', '#8b8780', '#5a5b5c', '#eceae2'
K = 6378137 * math.pi / 180


def frame(m0):      # a pinned thing's own axes: x east, y up from the road there, z south
    la, lo = way.at(m0); y0 = way.h(m0); kx = K * math.cos(math.radians(la))
    def f(m, right, up=0): a, b = way.at(m, right); return np.array(((b - lo) * kx, way.h(m) + up - y0, -(a - la) * K))
    return f


def strip(m, f, a, b, inn, out, up, col, step=2.5, down=0, fall=.0):      # ground beside the road from metre a to b, between inn(m) and out(m) metres right of its middle; down: a kerb's face on its outer edge
    n = max(1, round((b - a) / step)); inn = inn if callable(inn) else (lambda q, v=inn: v); out = out if callable(out) else (lambda q, v=out: v)
    for i in range(n):
        s, t = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; g = lambda q, l: f(q, l, up - abs(l) * fall); v = [g(s, inn(s)), g(t, inn(t)), g(t, out(t)), g(s, out(s))]; q = np.cross(v[1] - v[0], v[3] - v[0]); m.quad(*(v if q[1] > 0 else v[::-1]), col)
        if down:
            for e in (inn, out): w = [g(s, e(s)), g(t, e(t)), g(t, e(t)) - (0, down, 0), g(s, e(s)) - (0, down, 0)]; m.quad(*w, col, both=True)


smooth = lambda u: (lambda k: k * k * (3 - 2 * k))(max(0., min(1., u)))
A0, A1, MAUT = 7008, 7146, 7078      # Ferleiten: the forecourt's ends, the hall
def bay(m): return 3.35 + 6.6 * smooth((m - A0) / 34) * smooth((A1 - m) / 34)      # how far the lanes reach


def platz(far):
    m = M(1); f = frame(MAUT); st = (2.0, 4.0, 8.0)[far]
    for sg in (-1, 1):
        strip(m, f, A0, A1, sg * 3.30, lambda q: sg * bay(q), .025, ASPH, st, fall=.004)
        strip(m, f, A0, A1, lambda q: sg * bay(q), lambda q: sg * (bay(q) + .30), .15, KERB, st, down=.45)
    # right: the inn's terrace of small setts, a kerb round it
    side = lambda q: bay(q) + .30
    strip(m, f, 7020, 7064, side, lambda q: 17.2, .13, SETT, st); strip(m, f, 7020, 7064, 17.2, 17.5, .17, KERB, st, down=.7)
    for q in (7020, 7064): strip(m, f, q - .15, q + .15, side, 17.5, .17, KERB, 1, down=.7)
    # left: the bus bay's platform
    strip(m, f, 7026, 7062, lambda q: -side(q), -13.6, .13, SETT, st); strip(m, f, 7026, 7062, -13.6, -13.9, .17, KERB, st, down=.7)
    for q in (7026, 7062): strip(m, f, q - .15, q + .15, lambda q: -side(q), -13.9, .17, KERB, 1, down=.7)
    if far < 2:      # arrows and lane lines on the approach
        for sg in (-1, 1):
            for q in range(7034, 7066, 5): strip(m, f, q, q + 2.6, sg * 5.09, sg * 5.21, .035, WHITE, 2.6)
            for q in range(7092, 7122, 5): strip(m, f, q, q + 2.6, sg * 5.09, sg * 5.21, .035, WHITE, 2.6)
    return m


def zwoelf(far):      # bend 12's number, as high as two riders, cut into the wall: blue in the depth, its upper edges in shade
    from kit import glyphs
    m = M(2); C = 19004; f = frame(C); out = 4.62; P = glyphs('12', 3.0); foot = 1.5
    def put(c, col, deep): 
        V = [f(C + p[0], -SIDE * -1 * (out + deep + .035 * (foot + p[1])), foot + p[1]) for p in c]; n = np.cross(V[1] - V[0], V[2] - V[0]); n /= np.linalg.norm(n) + 1e-9; mid = f(C, 0, foot + 1.5) - V[0]; V = V if n @ mid > 0 else V[::-1]; n = n if n @ mid > 0 else -n; m.add(V, [n] * 3, rgb(col), [0, 1, 2])
    for c in P * (1 if SIDE > 0 else 1): put(c, '#5f7f9e', -.05)
    for c in P: put([(p[0] - .07, p[1] + .08) for p in c], '#3f5d7c', -.03)
    return m


SIDE = 1
KIT = {'gk_platz': platz}

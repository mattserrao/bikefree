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
    side = lambda q: bay(q) + .30
    def edge(a, b, w, more=0., sg=1): return lambda q: sg * (side(q) + (w - side(q)) * smooth((q - a) / 15) * smooth((b - q) / 15) + more)      # (its corners run out in a curve)
    for sg in (-1, 1): strip(m, f, A0, A1, sg * 3.30, sg * 3.62, .045, KERB, st)      # a gutter of setts between the old road and the lanes
    # right: the inn's terrace of small setts, a kerb round it
    strip(m, f, 7006, 7078, side, edge(7006, 7078, 17.2), .13, SETT, min(st, 4)); strip(m, f, 7006, 7078, edge(7006, 7078, 17.2), edge(7006, 7078, 17.2, .3), .17, KERB, min(st, 4), down=.7)
    # left: the bus bay's platform
    strip(m, f, 7012, 7076, lambda q: -side(q), edge(7012, 7076, 17.2, 0, -1), .13, SETT, min(st, 4)); strip(m, f, 7012, 7076, edge(7012, 7076, 17.2, 0, -1), edge(7012, 7076, 17.2, .3, -1), .17, KERB, min(st, 4), down=.7)
    if far < 2:      # arrows and lane lines on the approach
        for sg in (-1, 1):
            for q in range(7034, 7066, 5): strip(m, f, q, q + 2.6, sg * 5.09, sg * 5.21, .035, WHITE, 2.6)
            for q in range(7092, 7122, 5): strip(m, f, q, q + 2.6, sg * 5.09, sg * 5.21, .035, WHITE, 2.6)
    return m


BR = 15010      # the meltwater bridge between bends 7 and 8


def bruecke(far):      # two parapets of hewn stone that follow the road, an arch's ring on the valley's side
    import __main__ as kit; beam, STONEL, STONED = kit.beam, kit.STONEL, kit.STONED
    m = M(3); f = frame(BR); n = (18, 8, 4)[far]; L = 11.
    for sg in (-1, 1):
        for i in range(n):
            a, b = BR - L + 2 * L * i / n, BR - L + 2 * L * (i + 1) / n; beam(m, f(a, sg * 4.35, .16), f(b, sg * 4.35, .16), .50, 1.35, ('#8f897c', '#888277', '#968f83')[(i * 2 + sg) % 3]); beam(m, f(a - .03, sg * 4.35, .90), f(b + .03, sg * 4.35, .90), .68, .16, '#aaa497')
        for e in (-L, L): p = f(BR + e, sg * 4.35, -.6); m.box(*p, .8, 1.72, .8, '#8f897c')
        if far < 2:
            V = [f(BR + math.cos(t) * 3.4, sg * 4.66, -3.6 + math.sin(t) * 3.0) for t in np.linspace(0, math.pi, 13)]
            for a, b in zip(V, V[1:]): beam(m, a, b, .16, .5, STONEL)
            for j in range(12): q = [V[j], V[j + 1], V[j + 1] * (1, 0, 1) + (0, f(BR, 0, -4.2)[1], 0), V[j] * (1, 0, 1) + (0, f(BR, 0, -4.2)[1], 0)]; m.quad(*q, '#2c3236', both=True)
    return m


def sockel(far):      # the gallery's floor beside the road: a concrete gutter, the wall's foot stained with damp
    m = M(4); f = frame(4716); st = (4., 8., 16.)[far]
    strip(m, f, 4674, 4758, -4.75, -3.45, .07, '#77786f', st, down=.3); strip(m, f, 4674, 4758, 3.45, 4.35, .07, '#77786f', st, down=.3); return m


KIT = {'gk_platz': platz, 'gk_bruecke': bruecke, 'gk_sockel': sockel}

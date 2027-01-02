"""Monaco's yachts, second make: hulls with a fine bow, a turn to their sides and a boot line; decks wrapped in one ribbon of dark glass under rounded roofs that fly out aft, swept wings between them; portholes, sofas, a pool on the foredeck. A bow looks along +x, y 0 is the water. [monaco 3, 2 Jan 2027: "yachts simple close up"]"""
from .forms import *
from .forms import V, tint, rgb
TEAK, HULL, NAVY, GLASSY = '#c79a62', '#fbfaf6', '#22304a', '#1d2831'
WARM, CREAM_, FOUL, AQUA = '#c99a5e', '#f3ead8', '#3c4650', '#45c3d6'


def loft(m, G, col, glow=0, gloss=0, out=(0, 0, 0)):
    """a smooth skin through a grid of points, its face turned away from `out`"""
    G = np.asarray(G, float); r, c = G.shape[:2]; n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); l = np.linalg.norm(n, axis=-1, keepdims=True); n = n / np.maximum(l, 1e-9)
    for j in range(c):      # (where a side runs into a point it has no slope of its own)
        for i in range(r):
            if l[i, j, 0] < 1e-7: n[i, j] = n[i, j - 1] if j else n[i, min(c - 1, j + 1)]
    back = float(np.sum(n * (G - np.asarray(out, float)))) < 0; n = -n if back else n; I = []
    for i in range(r - 1):
        for j in range(c - 1): a, b, d, e = i * c + j, (i + 1) * c + j, (i + 1) * c + j + 1, i * c + j + 1; I += [a, d, b, a, e, d] if back else [a, b, d, a, d, e]
    m.add(G.reshape(-1, 3), n.reshape(-1, 3), rgb(col) if isinstance(col, str) else col, I, glow, gloss)


def hull(m, L, B, h, col, z0=0, bow=.34, seg=14, flare=.18, y=0, deck=TEAK, stripe=None, line=None, ports=0):
    """a boat's body, its waterline at y; the deck's outline comes back as [(x, half the beam)]"""
    far = seg < 10; T = 1 - (1 - np.linspace(0, 1, seg + 1)) ** 1.25; T = T * 2 - 1; half = lambda t: B / 2 * (1 - max(0, (t - (1 - 2 * bow)) / (2 * bow)) ** 2.2) * (1 - .07 * max(0, -t - .55) / .45); P = [(float(t * L / 2), float(half(t))) for t in T]
    sheer = lambda t: h * (1 + .34 * max(0, t) ** 2.0 + .05 * max(0, -t) ** 2)
    def S(t, k, s, e=0.):      # k: 0 half a metre under the water, 1 the rail; e: so far outside the skin
        H = sheer(t) + .5; w = (1 - flare) + flare * math.sin(min(1, k * 1.12) * math.pi / 2); w -= .34 * max(0, t) ** 1.5 * (1 - k) ** 1.2; return (t * L / 2 - L * .075 * (1 - k) ** 1.3 * max(0, (t - .2) / .8) ** 2, y - .5 + H * k, s * (max(0, half(t)) * w + e))
    kw = lambda v: (v + .5) / (h + .5); K0, K1 = kw(.06), kw(.06 + min(.34, h * .18)); st = .80, .87
    bands = [((0, K0), FOUL if line else col), ((K0, K1), line or col)]; hi = [K1, *([.45, .64] if not far else []), st[0]]; bands += [(hi, col), (st, stripe or col), ((st[1], 1), col)]
    if far: bands = [((0, K1), line or col), ((K1, 1), col)]
    for s in (-1, 1):
        for ks, c in bands: loft(m, [[S(t, k, s) for t in T] for k in ks], c, 0, .45, out=(0, y + h * .5, 0))
        if ports and not far:
            n = max(3, int(L / 4.4)); dt = (.9 if L > 30 else .42) / (L / 2)
            for i in range(n):
                t = -.62 + 1.12 * i / (n - 1); g = .7 if m.R.random() < .5 else 0; k0, k1 = (.50, .64) if L > 30 else (.50, .66); q = [S(t - dt, k0, s, .035), S(t + dt, k0, s, .035), S(t + dt, k1, s, .035), S(t - dt, k1, s, .035)]; m.quad(*(q if s > 0 else q[::-1]), WARM if g else GLASSY, g, .8)
        if not far:      # the rail's teak cap, and the bulwark seen from the deck
            a = [S(t, 1, s) for t in T]; b = [(p[0], p[1], s * max(0, abs(p[2]) - .16)) for p in a]; loft(m, [[(p[0], p[1] + .03, p[2]) for p in a], [(p[0], p[1] + .03, p[2]) for p in b]], tint(TEAK, .92), out=(0, -99, 0)); loft(m, [b, [(p[0], p[1] - .27, p[2]) for p in b]], col, out=(0, h, s * 99))
    loft(m, [[(x, y + sheer(t) - .25, s * b * .985) for (x, b), t in zip(P, T)] for s in (-1, 1)], deck, out=(0, -99, 0))
    b = [S(-1, k, -1) for k in (0, K0, K1, 1)], [S(-1, k, 1) for k in (0, K0, K1, 1)]
    for i, c in enumerate((FOUL if line else col, line or col, col)): m.quad(b[0][i], b[1][i], b[1][i + 1], b[0][i + 1], c, 0, .4)
    return P


def plan_(a, b, w, n, grow=0.):
    """half a deck house seen from above, from its aft corner round to the middle of its front, and the other half back"""
    r = min((b - a) * .5, w * 1.7); th = np.linspace(0, math.pi / 2, n + 1); H = [(a, w)] + [(b - r + r * math.sin(t) ** .92, w * math.cos(t) ** .62) for t in th]; H = [(x + grow * (1 if x > a + .1 else 0), z + grow * (z > .05)) for x, z in H]; return H + [(x, -z) for x, z in H[-2::-1]]
def deckhouse(m, a, b, B, y, h, col, far, aft=.12, p=.55, top=False, L=30):
    w, l = B / 2, b - a; n = 3 if far else 7; lo = plan_(a, b, w, n); long = max(1, round((b - a - min(l * .5, w * 1.7)) / 2.6)) if not far else 1
    lo = [(lo[0][0] + (lo[1][0] - lo[0][0]) * i / long, w) for i in range(long)] + lo[1:-1] + [(lo[0][0] + (lo[1][0] - lo[0][0]) * i / long, -w) for i in range(long, -1, -1)]
    lean = .62 * h; at_ = lambda q, k, e=0.: (q[0] - lean * k * max(0, (q[0] - a) / l) ** 2.4 + e * max(0, (q[0] - (b - w)) / w), y + h * k, q[1] * (1 - .055 * k) + math.copysign(e, q[1]) * (abs(q[1]) > .05)); mid = ((a + b) / 2, y + h / 2, 0); G0, G1 = (.27, .86)
    loft(m, [[at_(q, k) for q in lo] for k in (0, G0)], col, 0, .35, mid); loft(m, [[at_(q, k, -.05) for q in lo] for k in (G0, G1)], GLASSY, 0, .9, mid); loft(m, [[at_(q, k) for q in lo] for k in (G1, 1)], col, 0, .35, mid)
    for q0, q1 in zip(lo, lo[1:]):      # the panes with a lamp behind them
        if m.R.random() < p:
            mix = lambda u, k: tuple(np.array(at_(q0, k, .0)) * (1 - u) + np.array(at_(q1, k, .0)) * u); q = [mix(.03, G0 + .03), mix(.97, G0 + .03), mix(.97, G1 - .02), mix(.03, G1 - .02)]; nn = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); g = m.R.uniform(.5, .8); m.quad(*(q if nn @ (np.array(q[0]) - mid) > 0 else q[::-1]), tint(WARM, m.R.uniform(.85, 1.1)), g, .8)
    W_ = w * .97; m.quad((a, y, -w), (a, y, w), (a, y + h, W_), (a, y + h, -W_), col, 0, .3); m.quad((a - .03, y + .06, -w * .84), (a - .03, y + .06, w * .84), (a - .03, y + h * .88, w * .84), (a - .03, y + h * .88, -w * .84), GLASSY, 0, .9)
    for j in range(4):
        if j != int(y * 7) % 4: z0, z1 = (w * .84 * (-1 + .5 * (j + e)) for e in (.03, .97)); m.quad((a - .06, y + .1, z0), (a - .06, y + .1, z1), (a - .06, y + h * .86, z1), (a - .06, y + h * .86, z0), tint(WARM, .95), .55, .7)
    # the roof over it, round at its rim
    out = plan_(a, b - lean * .55, w, n, .32); A = a - L * aft; out = [(A, w * .90), (A + .5, w + .20)] + out[1:-1] + [(A + .5, -w - .20), (A, -w * .90)]; c = ((a + b) / 2, y + h + .12, 0); rim = [(0, -.10), (.10, .0), (.13, .0), (.24, -.10)] if not far else [(0, 0), (.24, -.04)]; cx = (A + b) / 2
    grow = lambda q, e: (q[0] + e * (1 if q[0] > cx else -1) * (abs(q[1]) < w * .8 or q[0] < cx and q[0] <= A + .01), q[1] + e * math.copysign(1, q[1]) * (abs(q[1]) > .05)); loft(m, [[(*[grow(q, e)[0]], y + h + k, grow(q, e)[1]) for q in out] for k, e in rim], col, 0, .3, c); m.quad((A - (-.10 if not far else 0), y + h, -w * .88), (A - (-.10 if not far else 0), y + h, w * .88), (A, y + h + .24, w * .88), (A, y + h + .24, -w * .88), col, 0, .3)
    N_ = len(out); m.add([(x, y + h + .24, z) for x, z in out], [(0, 1, 0)] * N_, rgb(col), [v for i in range(1, N_ - 1) for v in (0, i, i + 1)] + [v for i in range(1, N_ - 1) for v in (0, i + 1, i)], 0, .2); far or m.add([(x, y + h, z) for x, z in out], [(0, -1, 0)] * N_, rgb('#e0c79c'), [v for i in range(1, N_ - 1) for v in (0, i, i + 1)] + [v for i in range(1, N_ - 1) for v in (0, i + 1, i)], .16)
    if not top: m.quad((A + .35, y + h + .26, w * .82), (a + L * .04, y + h + .26, w * .82), (a + L * .04, y + h + .26, -w * .82), (A + .35, y + h + .26, -w * .82), TEAK)      # the next deck's own floor
    if not far:      # a swept wing each side, from the roof's end down to the deck below
        for s in (-1, 1):
            c0 = [(a + .25 - (L * aft * .86) * u ** 1.7, y + h * (1 - (1 - u) ** 1.25)) for u in np.linspace(0, 1, 7)]; th = L * .035 + .35; z = s * (w + .10)
            wd = [th * (1 + .6 * u) for u in np.linspace(0, 1, 7)]
            for (x0, y0), (x1, y1), t0, t1 in zip(c0, c0[1:], wd, wd[1:]): m.quad((x0, y0, z), (x0 + t0, y0, z), (x1 + t1, y1, z), (x1, y1, z), col, 0, .35, both=True)
    return A


def motor(L, B, decks, col=HULL, stripe=None, mast=True, lights=True, line='#2f5f8a', trim=HULL):
    def f(far):
        m = V(200 + int(L)); h = L * .062 + .6; P = hull(m, L, B, h, col, seg=6 if far else 18, stripe=stripe, line=line, ports=L > 16); y = h - .2; a, b = -L * .27, L * .22; dh = 2.1 + L * .006; y0 = y
        for k in range(decks):
            A = deckhouse(m, a, b, B * (.84 - .085 * k), y, dh, trim, far, aft=.15 if k < decks - 1 else .07, top=k == decks - 1, L=L)
            if not far and k < decks - 1:      # a rail round the open deck above
                w = B * (.84 - .085 * k) / 2 * .98; yr = y + dh + .24
                for s in (-1, 1): m.rod((A + .3, yr + .85, s * w), (a + L * .05, yr + .85, s * w), .03, .03, 4, STEEL); [m.rod((x, yr, s * w), (x, yr + .85, s * w), .02, .02, 3, STEEL) for x in np.linspace(A + .3, a + L * .05, 4)]
                m.rod((A + .3, yr + .85, -w), (A + .3, yr + .85, w), .03, .03, 4, STEEL); m.box(A + 1.3, yr, 0, .7, .42, w * 1.1, CREAM_); m.box(A + 1.0, yr + .42, 0, .22, .36, w * 1.1, '#2f5f8a')
            y += dh + .20; a += L * .045; b -= L * .095
        if mast:      # the swept arch with its radar domes, a windscreen before it, loungers
            x = (a + b) / 2 - L * .02; ht = 1.7
            for s in (-1, 1):
                c0 = [(x + L * .012 - L * .034 * u ** 1.4, y + ht * u, s * B * (.25 - .09 * u)) for u in np.linspace(0, 1, 2 if far else 5)]; cw = L * .034
                for p, q in zip(c0, c0[1:]): m.quad((p[0] - cw, p[1], p[2]), p, (q[0], q[1], q[2]), (q[0] - cw * .8, q[1], q[2]), trim, 0, .3, both=True)
            m.box(x - L * .034, y + ht, 0, L * .040, .20, B * .42, trim); m.lathe(x - L * .034, y + ht + .2, 0, [(.10, 0), (.05, L * .05)], 5, trim); m.box(x - L * .034, y + ht + .45, 0, .16, .12, 1.3, trim)
            for s in (-1, 1): m.lathe(x - L * .034, y + ht + .2, s * B * .15, [(.16, 0), (.16, .12), (.36, .22), (.42, .46), (.34, .74), (.04, .88)], 6 if far else 12, trim, 0, .35)
            if not far:
                q = plan_(x + L * .03, b - dh * .4, B * .22, 5); loft(m, [[(X, y, z) for X, z in q], [(X - .35, y + .62, z * .94) for X, z in q]], GLASSY, 0, .9, (x, y, 0)); [(m.box(x + L * .055, y + .04, z, 1.8, .26, .66, CREAM_), m.box(x + L * .055 - .75, y + .3, z, .4, .26, .62, '#2f5f8a')) for z in (-.55, .55)]
        if not far:
            hs = lambda X: h * (1 + .34 * max(0, X / L * 2) ** 2 + .05 * max(0, -X / L * 2) ** 2); hb = lambda X: float(np.interp(X, [p[0] for p in P], [p[1] for p in P])) - .10
            X = np.linspace(-L * .46, L * .47, max(7, int(L / 2.6)))
            for s in (-1, 1):      # the rail follows the side right to the bow
                for x0, x1 in zip(X, X[1:]): m.rod((x0, hs(x0), s * hb(x0)), (x0, hs(x0) + .8, s * hb(x0)), .022, .022, 3, STEEL); m.rod((x0, hs(x0) + .8, s * hb(x0)), (x1, hs(x1) + .8, s * hb(x1)), .028, .028, 4, STEEL)
            xa = -L * .385; d = h - .17; ww = B * .33      # aft: a sofa round a table
            m.box(-L * .47 + .5, d, 0, .8, .42, ww * 2, CREAM_); m.box(-L * .47 + .18, d + .42, 0, .22, .36, ww * 2, '#2f5f8a'); [m.box(xa - L * .02, d, s * ww, L * .07, .42, .7, CREAM_) for s in (-1, 1)]; m.box(xa, d, 0, .16, .62, .16, STEEL); m.box(xa, d + .62, 0, 1.5, .07, 1.1, TEAK)
            xb = L * .30; yb = hs(xb) - .25; m.box(xb, yb, 0, L * .07, .34, B * .40, trim); m.box(xb, yb + .34, 0, L * .062, .12, B * .36, '#2f5f8a'); m.box(L * .42, hs(L * .42) - .25, 0, .8, .34, .7, trim)
            if L > 30: r = B * .15; m.lathe(L * .375, hs(L * .375) - .25, 0, [(r + .35, 0), (r + .35, .62), (r, .66), (r, .48)], 14, trim); m.lathe(L * .375, hs(L * .375) + .20, 0, [(r, 0), (.01, .02)], 14, AQUA, .35, .9)
            from . import things; yp = d
            for X_, z in ((xa + 1.4, .9), (xa + 1.9, -.5)) if L > 20 else (): things.person(m, X_, yp, z, m.R)
            m.box(-L * .5 - .5, .35, 0, 1.3, .16, B * .78, TEAK); m.box(-L * .5 - 1.0, .22, 0, .1, .10, B * .6, '#9fe0ff', glow=.8); [m.box(-L * .5 - .12, .5 + .28 * i, s * B * .30, .5 - .12 * i, .1, .8, TEAK) for s in (-1, 1) for i in range(3)]
            m.lathe(-L * .49, h, 0, [(.05, 0), (.03, 2.6)], 4, '#d8d8d8'); m.quad((-L * .49, h + 1.5, 0), (-L * .49 - 1.5, h + 1.3, .2), (-L * .49 - 1.5, h + 2.2, .2), (-L * .49, h + 2.4, 0), RED_, both=True); m.quad((-L * .49, h + 1.95, .01), (-L * .49 - 1.5, h + 1.75, .21), (-L * .49 - 1.5, h + 1.3, .21), (-L * .49, h + 1.5, .01), WHITE_, both=True)
        if lights:      # a string of lamps from bow to mast to stern, for the night
            top = np.array(((a + b) / 2, y + 1.9 + L * .05, 0)); n = 7 if far else 14
            for e in (np.array((L * .47, h * 1.3 + .4, 0)), np.array((-L * .48, h + 1.0, 0))):
                for i in range(1, n): p = e + (top - e) * i / n; p[1] -= math.sin(i / n * math.pi) * L * .02; w = .09 if not far else .3; m.box(p[0], p[1], p[2], w, w, w, '#ffe9bf', glow=1)
                if not far: W_ = [e + (top - e) * i / 7 - np.array((0, math.sin(i / 7 * math.pi) * L * .02 - .05, 0)) for i in range(8)]; [m.rod(tuple(p), tuple(q), .014, .014, 3, '#8a9094') for p, q in zip(W_, W_[1:])]
        return m
    return f

"""[cairo, 25 Dec 2026] The temple the road runs through, the avenue, the Great Sphinx, the chapels and boats at the pyramids' feet, and the finds hidden in the ruin."""
from .models import *
from . import statues
from .sculpt import limb, skin, stone
K = 'giza'; C, C2, OLD = '#e0c394', '#c9a878', ['#a8483a', '#3a6a8a', '#c9963a', '#4a7a5a']


def glyphs(m, x0, x1, y0, y1, z, seed, far, col=None, k=1.0):
    """rows of signs cut in the stone, a trace of paint in some: birds, reeds, water, suns, eyes, boats, feathers (and here and there a bicycle)"""
    if far: return
    R = np.random.default_rng(seed); s = .62 * k; c0 = col or tint(C, .58)
    for r in range(int((y1 - y0) / (s * 1.35))):
        y = y1 - (r + .8) * s * 1.35; x = x0 + s * .7
        while x < x1 - s * .5:
            c = OLD[int(R.integers(0, 4))] if R.random() < .4 else c0; t = int(R.integers(0, 9)); B = lambda a, b, w, h: m.F(x + (a - w / 2) * s, x + (a + w / 2) * s, y + (b - h / 2) * s, y + (b + h / 2) * s, z, c); D = lambda a, b, r_, n=7: m.poly([(x + (a + r_ * math.cos(q)) * s, y + (b + r_ * math.sin(q)) * s) for q in np.linspace(0, 6.283, n + 1)[:-1]], z, c)
            if t == 0: D(0, 0, .30)
            elif t == 1: [B(-.3 + .2 * i, .1 * (-1) ** i, .22, .10) for i in range(4)]
            elif t == 2: B(0, 0, .12, .9); B(.12, .3, .2, .28)
            elif t == 3: m.poly([(x + a * s, y + b * s) for a, b in ((-.35, .1), (-.1, .32), (.05, .1), (.4, -.15), (0, -.2), (-.1, 0))], z, c); B(-.02, -.34, .06, .28)
            elif t == 4: m.poly([(x + a * s, y + b * s) for a, b in ((-.45, .05), (.45, .05), (.28, -.2), (-.28, -.2))], z, c); B(0, .22, .06, .34)
            elif t == 5: B(0, .3, .7, .1); B(-.3, 0, .1, .6); B(.3, 0, .1, .6)
            elif t == 6: m.poly([(x + a * s, y + b * s) for a, b in ((-.42, 0), (0, .2), (.42, 0), (0, -.2))], z, c); B(-.1, -.3, .07, .22)
            elif t == 7: B(0, -.2, .5, .12); B(0, .12, .12, .6)
            else: B(0, .05, .5, .5)
            x += s * 1.05
def wheelman(m, x, y, z, k, col, mono=False):
    """the find in the wall: a rider in the old style, from the side, on two spoked wheels"""
    ring = lambda cx, cy, r, w: [m.quad((x + (cx + (r - w) * math.cos(a)) * k, y + (cy + (r - w) * math.sin(a)) * k, z), (x + (cx + r * math.cos(a)) * k, y + (cy + r * math.sin(a)) * k, z), (x + (cx + r * math.cos(b)) * k, y + (cy + r * math.sin(b)) * k, z), (x + (cx + (r - w) * math.cos(b)) * k, y + (cy + (r - w) * math.sin(b)) * k, z), col, .12, both=True) for a, b in zip(np.linspace(0, 6.2832, 19), np.linspace(0, 6.2832, 19)[1:])]
    def bar(a, b, w, c=col): c = col if mono else c; a, b = np.array(a), np.array(b); d = (b - a) / np.hypot(*(b - a)); n = np.array((-d[1], d[0])) * w / 2; m.quad(*[(x + p[0] * k, y + p[1] * k, z - .004) for p in (a - n, a + n, b + n, b - n)], c, .12, both=True)
    [ring(cx, .5, .5, .06) for cx in (-.8, .8)]; [bar((-.8, .5), p, .05) for p in ((-.25, 1.1), (0, .5))]; bar((0, .5), (-.3, 1.2), .05); bar((-.25, 1.1), (.55, 1.1), .05); bar((0, .5), (.55, 1.1), .05); bar((.8, .5), (.5, 1.3), .05); bar((.5, 1.3), (.75, 1.35), .05)
    s = '#9a4a32'; bar((-.3, 1.28), (.15, 1.95), .30, '#e8dcc0'); bar((.1, 1.85), (.62, 1.42), .10, s); bar((-.25, 1.3), (.25, 1.0), .17, s); bar((.25, 1.0), (.05, .42), .12, s); bar((.18, 2.05), (.32, 2.32), .24, s); bar((.02, 2.22), (.30, 2.46), .22, '#3a6a8a'); bar((.05, 2.2), (-.12, 1.9), .16, '#3a6a8a')
SIGNS = [[(.30 * math.cos(q), .30 * math.sin(q)) for q in np.linspace(0, 6.2832, 10)[:-1]], [(-.40, .02), (-.12, .30), (.04, .10), (.42, -.16), (.05, -.22), (.03, -.46), (-.05, -.46), (-.06, -.18), (-.2, .05)], [(-.46, .06), (-.30, -.20), (.30, -.20), (.46, .06), (.06, -.04), (.05, .40), (-.05, .40), (-.05, -.04)], [(-.42, 0), (0, .22), (.42, 0), (0, -.20)], [(-.07, -.48), (.07, -.48), (.08, .10), (.26, .30), (.06, .48), (-.08, .44)], [(-.45, -.08), (-.30, .12), (-.15, -.04), (0, .12), (.15, -.04), (.30, .12), (.45, -.08), (.45, -.20), (.30, 0), (.15, -.16), (0, 0), (-.15, -.16), (-.30, 0), (-.45, -.20)], [(-.34, -.42), (-.34, .30), (0, .46), (.34, .30), (.34, -.42), (.22, -.42), (.22, .22), (-.22, .22), (-.22, -.42)]]      # sun, bird, boat, eye, reed, water, shrine
def sign(m, k, rr, a, y, s, c):
    """a sign cut round a column of radius rr, its middle at angle a"""
    import mapbox_earcut as ec
    P = np.array(SIGNS[k]); T = ec.triangulate_float64(P, np.array([len(P)], np.uint32)).reshape(-1, 3); b = a - P[:, 0] * s / rr; V_ = np.c_[rr * np.cos(b), y + P[:, 1] * s, rr * np.sin(b)]; N = np.c_[np.cos(b), 0 * b, np.sin(b)]; q = np.einsum('ij,ij->i', np.cross(V_[T[:, 1]] - V_[T[:, 0]], V_[T[:, 2]] - V_[T[:, 0]]), N[T[:, 0]]); T = np.where(q[:, None] > 0, T, T[:, ::-1]); m.add(V_, N, rgb(c), T.ravel().tolist())
def column(H, r, kind, broken=1.0, seed=0):
    """kind 0: closed papyrus bud, 1: open bell; broken: how much of it still stands"""
    def f(far):
        m = V(500 + seed); s = 12 if far else 26; h = H * broken; m.lathe(0, -.6, 0, [(r * 1.35, 0), (r * 1.35, 1.1), (r * 1.15, 1.3)], s, C2); P = [(r * .86, .7), (r * 1.02, 1.9), (r, H * .34), (r * .86, H * .74)]
        if broken < 1: P = [(a, b) for a, b in P if b < h] + [(r * .93, h)]; m.lathe(0, 0, 0, P, s, C); m.lathe(0, h, 0, [(r * .93, 0), (r * .5, .25), (.02, .1)], s, tint(C, .9))
        else:
            m.lathe(0, 0, 0, P, s, C); [m.lathe(0, H * .74 + .22 * i, 0, [(r * .9, 0), (r * .9, .16)], s, c) for i, c in enumerate(('#a8483a', '#3a6a8a', '#c9963a', '#a8483a'))]
            y = H * .74 + .9; m.lathe(0, y, 0, [(r * .86, 0), (r * 1.12, H * .05), (r * 1.02, H * .13), (r * .74, H * .185)] if not kind else [(r * .84, 0), (r * .95, H * .07), (r * 1.35, H * .14), (r * 1.75, H * .172), (r * 1.72, H * .185), (r * .8, H * .185)], s, tint(C, 1.04)); m.box(0, y + H * .185, 0, r * 1.7, H * .06, r * 1.7, C)
            if not far: [m.quad(*[(rr * math.cos(a + e), y + H * q, rr * math.sin(a + e)) for e, q, rr in ((-.13, .01, r * (.90 if kind else .95)), (.13, .01, r * (.90 if kind else .95)), (.02, .12, r * (1.25 if kind else 1.10)), (-.02, .12, r * (1.25 if kind else 1.10)))], ['#3a7a6a', '#a8483a'][i % 2], .02, both=True) for i, a in enumerate(np.linspace(0, 6.283, 13)[:-1])]
        if not far:      # figures and signs in rings round the shaft
            R = np.random.default_rng(seed + 3)
            for y in np.arange(2.6, min(h - 1.2, H * .70), 1.25):
                rr = np.interp(y, [1.9, H * .34, H * .74], [r * 1.02, r, r * .86]) + .015; m.lathe(0, y - .16, 0, [(rr, 0), (rr, .08)], s, tint(C, .66))
                g = int(round((y - 2.6) / 1.25)); n = 9 if g % 3 else 18
                for i in range(n): a = i * 6.2832 / n + g * .3; sign(m, int(R.integers(0, 7)) if g % 3 else 4, rr, a, y + .50, .82, (OLD[int(R.integers(0, 4))] if R.random() < .3 else tint(C, .58)) if g % 3 else ['#a8583a', '#4a6f7a', '#b98f42'][i % 3])      # (every third ring painted reeds)
        return m
    return f
for n, a in (('tm_col0', (17, 1.55, 1)), ('tm_col1', (13.5, 1.25, 0)), ('tm_stub0', (13.5, 1.25, 0, .42, 5)), ('tm_stub1', (17, 1.55, 1, .66, 6))): thing(n, K, 4, 4, 1700)(column(*a))
@thing('tm_beam', K, reach=1700)
def beam(far): m = V(510); m.box(0, 0, 0, 7.4, 1.5, 2.1, C); m.box(0, 0, 0, 7.44, .22, 2.14, '#3a6a8a'); glyphs(m, -3.5, 3.5, .3, 1.4, -1.07, 5, far); return m
@thing('tm_cross', K, reach=1700)
def crossbeam(far):      # stone from column to column over the road, 18 m: only every third still lies there
    m = V(511); m.box(0, 0, 0, 18.6, 1.7, 2.2, C); m.box(0, 1.7, 0, 19.0, .4, 2.6, tint(C, 1.05)); m.box(0, .05, 0, 18.64, .3, 2.26, '#c9963a'); glyphs(m, -8.8, 8.8, .4, 1.7, -1.12, 6, far); return m
@thing('tm_drum', K, reach=500, foot=1.5)
def drum(far): m = V(512); [m.lathe(x, 1.15 * k, z, [(.02, -1.0 * k), (1.15 * k, -1.0 * k), (1.15 * k, 1.0 * k), (.02, 1.0 * k)], 10 if far else 20, tint(C, .95), axis=ax) for x, z, k, ax in ((0, 0, 1.1, (1, 0, .3)), (2.9, .8, 1.0, (.5, 0, 1)))]; m.box(-2.4, 0, .4, 1.5, 1.0, 1.2, C2, yaw=.5); return m
@thing('tm_pylon', K, 56, 12, 6000, glow=[22, '#ffcf9a', .8, 8])
def pylon(far):
    """the temple's front: two sloping towers 27 m high with a gate between, four masts with long pennants"""
    m = V(515); H = 27; t = 3.0; D = 11
    for q in (-1, 1):
        x0, x1 = 5.2, 28; A = [(q * x0, 0), (q * x1, 0), (q * (x1 - t), H), (q * (x0 + .8), H)]
        F = lambda z0, z1, s: m.grad(*[(a, b - 1, (z0 if b == 0 else z1)) for a, b in (A if (q < 0) == (s < 0) else [A[1], A[0], A[3], A[2]])], tint(C, .78), tint(C, 1.04), up=.35)
        F(0, t * .7, -1); F(D, D - t * .7, 1)
        for (a, b), (c, d), s in ((A[1], A[2], 1), (A[0], A[3], -1)): m.quad((a, b - 1, 0), (c, d - 1, t * .7), (c, d - 1, D - t * .7), (a, b - 1, D), tint(C, .9 if s > 0 else .8), .05, both=True)
        m.box(q * (x0 + .8 + x1 - t) / 2, H - 1.05, D / 2, x1 - t - x0 - .8, .3, D - 1.4 * t, C); m.box(q * (x0 + .8 + x1 - t) / 2, H - 1, D / 2, x1 - t - x0 + .6, 1.0, D - 1.4 * t + 1.4, tint(C, 1.05)); m.box(q * (x0 + .8 + x1 - t) / 2, H, D / 2, x1 - t - x0 + 1.4, .7, D - 1.4 * t + 2.2, '#c9963a')
        lean = lambda y: (y + 1) / H * t * .7 - .06
        if not far:      # great figures cut in the wall: a king with raised arm, his captives small; rows of signs above
            for y in np.arange(1.2, H - 2, 2.1): m.quad((q * (x0 + .1), y, lean(y)), (q * (x1 - t * (y + 1) / H), y, lean(y)), (q * (x1 - t * (y + 1) / H), y + .09, lean(y)), (q * (x0 + .1), y + .09, lean(y)), tint(C, .66), both=True)
            for cx, k in ((11.5, 1.0), (20.0, .8)):
                def P(pts, c): X = np.array(pts, float); ctr = X.mean(0); [m.add([(q * (cx + a[0] * k), 2 + a[1] * k, lean(2 + a[1] * k) - .03) for a in (ctr, u, v)], [(0, 0, -1)] * 3, rgb(c), [0, 1, 2, 0, 2, 1], .02) for u, v in zip(X, np.r_[X[1:], X[:1]])]
                sk, kl = '#a85a40', '#e6d6b4'; P([(-1.0, 0), (-.2, 0), (.3, 5.2), (-.9, 5.2)], sk); P([(1.6, 0), (2.4, 0), (1.0, 5.2), (0, 5.2)], sk); P([(-1.2, 4.6), (1.5, 4.6), (.9, 7.4), (-.8, 7.4)], kl); P([(-.8, 7.4), (.9, 7.4), (1.9, 11.4), (-1.9, 11.4)], sk); P([(-1.9, 11.2), (-1.2, 11.4), (-3.4, 15.4), (-4.1, 14.8)], sk); P([(1.2, 11.4), (1.9, 11.0), (4.6, 9.2), (4.4, 8.4)], sk); P([(-.6, 11.4), (.7, 11.4), (1.0, 13.8), (-.7, 13.8)], sk); P([(-1.2, 13.0), (.9, 13.4), (1.2, 16.4), (-.3, 17.2), (-1.3, 15)], '#3a6a8a'); P([(-4.6, 14.6), (-3.2, 15.8), (-5.2, 18.4), (-6.0, 17.6)], '#c9963a')
            glyphs_y = 21; R = np.random.default_rng(8 + q); [m.quad(*[(q * (x + a), y + b, lean(y + b) - .03) for a, b in ((0, 0), (.6, 0), (.6, .9), (0, .9))], OLD[int(R.integers(0, 4))] if R.random() < .5 else tint(C, .6), .02, both=True) for y in (20.4, 22.4) for x in np.arange(x0 + 1.4, x1 - 4, 1.5) if R.random() < .8]
        for x in (9.2, 22.6): m.rod((q * x, -1, -1.1), (q * x, 34, -.5), .34, .16, 5 if far else 9, '#7a4a2a'); m.lathe(q * x, 34, -.5, [(.26, 0), (.02, .9)], 6, GOLD, .2, .6); [m.quad((q * x, 33.4 - .35 * i, -.6 - .4 * math.sin(i * .9)) if 0 else (q * x + (.55 * i), 33.6 - .10 * i * i * .3, -.6 + .35 * math.sin(i * 1.1)), (q * x + .55 * (i + 1), 33.6 - .10 * (i + 1) ** 2 * .3, -.6 + .35 * math.sin((i + 1) * 1.1)), (q * x + .55 * (i + 1), 32.2 - .10 * (i + 1) ** 2 * .3, -.6 + .35 * math.sin((i + 1) * 1.1)), (q * x + .55 * i, 32.2 - .10 * i * i * .3, -.6 + .35 * math.sin(i * 1.1)), ['#c8452f', '#2f6f8a'][x > 12], .04, both=True) for i in range(9)]
        m.box(q * 5.6, -1, D / 2 - 1, 1.7, 15.4, D + 1.6, tint(C, .98)); far or [glyphs(m, q * 5.6 - .8, q * 5.6 + .8, .6, 12.8, -1.92, 21 + q, far, k=.9)]
    m.box(0, 12.2, D / 2 - 1, 11.6, 3.0, D + 1.7, C); m.box(0, 15.2, D / 2 - 1, 13.6, .9, D + 2.4, '#c9963a'); m.lathe(0, 13.7, -1.95, [(.02, 0), (.95, .05), (1.0, .25)], 10 if far else 24, '#e08a3a', .35, .5, axis=(0, 0, -1)); [m.quad((s * .9, 14.3, -2.0), (s * 5.0, 14.6, -2.0), (s * 5.2, 13.3, -2.0), (s * .9, 13.2, -2.0), '#3a6a8a', .06, both=True) for s in (-1, 1)]; [m.quad((s * .9, 13.6, -2.02), (s * 5.1, 13.8, -2.02), (s * 5.15, 13.5, -2.02), (s * .9, 13.3, -2.02), '#c9963a', .08, both=True) for s in (-1, 1)]
    return m
@thing('tm_exit', K, 24, 6, 6000, glow=[16, '#ffcf9a', .7, 6])
def exitgate(far):      # the way out: one tall plain gate that frames the pyramid
    m = V(516); [m.box(q * 7.7, -1, 2, 4.4, 17.4, 4.6, C) for q in (-1, 1)]; [m.box(q * 7.7, 16.4, 2, 4.9, .8, 5.2, '#c9963a') for q in (-1, 1)]; [(glyphs(m, q * 7.7 - 2, q * 7.7 + 2, 1, 15.6, -.33, 31 + q, far, k=1.25), glyphs(m, q * 7.7 - 2, q * 7.7 + 2, 1, 15.6, -.33, 41 + q, True)) for q in (-1, 1)]; [m.box(q * 10.6, -1, 2, 1.6, 9 + 2 * q, 4.4, tint(C, .92)) for q in (-1, 1)]; return m
@thing('tm_wall', K, 12, 2, 1500)
def wall(far): m = V(517); m.box(0, -1, 1, 12.02, 8.0, 2, tint(C, .97)); m.box(-2.6, 7.0, 1, 6.8, 1.5, 2, C); m.box(1.8, 7, 1, 1.9, .8, 2, C); far or [m.box(0, y, .98, 12.04, .06, 2.02, tint(C, .68)) for y in np.arange(.6, 7, 1.15)]; glyphs(m, -5.6, 5.6, 1.0, 6.6, -.015, 51, far, k=1.25); return m
@thing('tm_wallbike', K, 12, 2, 1500, glow=[9, '#ffb868', .9, 3])
def wallbike(far): m = V(518); m.box(0, -1, 1, 12.02, 8.6, 2, tint(C, 1.02)); m.F(-3.6, 3.6, .9, 6.9, -.012, '#ecd8b0', .10); wheelman(m, 0, 1.2, -.03, 2.15, '#3a2c24'); m.box(0, 6.9, -.1, 7.4, .2, .3, '#c9963a'); glyphs(m, -5.8, -3.8, 1.0, 6.8, -.02, 57, far, k=1.1); glyphs(m, 3.8, 5.8, 1.0, 6.8, -.02, 58, far, k=1.1); return m
@thing('tm_king', K, 6, 8, 3500, glow=[12, '#ffd0a0', .7, 3])
def giant(far): m = V(520); statues.seated(m, 800 if far else 5200, .26 if far else .125, 1.18); return m.flood(.35, 7)
@thing('tm_obelisk', K, 4, 4, 5000, glow=[13, '#ffc080', .9, 4])
def obelisk(far): m = V(521); G = '#c98a6c'; m.box(0, -1, 0, 4.4, 2.4, 4.4, C2); P = [(1.35, 1.4), (.92, 23.0), (.02, 25.6)]; [m.lathe(0, 0, 0, [(a[0] * 1.414, a[1]), (b[0] * 1.414, b[1])], 4, c, g, .4) for a, b, c, g in ((P[0], P[1], G, 0), (P[1], P[2], GOLD, .3))]; m.V = [np.array((v[0] * .7071 - v[2] * .7071, v[1], v[0] * .7071 + v[2] * .7071)) if abs(v[1] - .2) > 1.21 else v for v in m.V]; m.N = [np.array((n[0] * .7071 - n[2] * .7071, n[1], n[0] * .7071 + n[2] * .7071)) for n in m.N]; far or [m.box(0, y, -1.36 + .43 * (y - 1.4) / 21.6 - .01, .5, .7, .05, ['#4a2a20', '#d9a84a'][i % 3 == 0]) for i, y in enumerate(np.arange(3, 21.5, 1.15))]; return m
@thing('tm_falcon', K, 3, 3, 900)
def falcon(far): m = V(522); m.box(0, -1, .1, 2.6, 2.6, 3.4, C2); q = V(1); statues.falcon(q, 260 if far else 1500, .1 if far else .06, 1.25); q.V = [v + np.array((0, 1.6, 0)) for v in q.V]; join(m, q); return m
@thing('tm_cat', K, 2, 2, 500, glow=[4, '#ffd070', .5, 1.5])
def catbig(far): m = V(523); m.box(0, -1, .1, 1.6, 2.0, 1.9, C2); q = V(1); statues.cat(q, 260 if far else 1300, .06 if far else .035, 1.15); q.V = [v + np.array((0, 1.0, 0)) for v in q.V]; join(m, q); m.lathe(0, 3.32, -.14, [(.36, 0), (.35, .10), (.20, .22), (.02, .25)], 8 if far else 14, '#f0ece0'); m.box(0, 3.33, -.52, .42, .03, .26, '#c8452f'); [m.box(0, 3.36 + .0, z, .66, .20, .05, '#c8452f') for z in (-.14,)]; return m      # (a racing cap)
def join(m, q): i = len(m.V); m.V += q.V; m.N += q.N; m.C += q.C; m.K += q.K; m.I += [i + j for j in q.I]
@thing('tm_mummy', K, 3, 2, 420, glow=[7, '#ffd08a', 1.0, 2])
def mummywalk(far): m = V(524); statues.mummy(m, 500 if far else 3200, .035 if far else .018, 0, 1.22); return m
@thing('tm_mummywave', K, 3, 4, 420, glow=[7, '#ffd08a', 1.0, 2])
def mummywave(far):      # sitting up is hard work: he stands in his open coffin and waves
    m = V(525); W = [(-.55, 0), (-.75, .8), (-.95, 1.7), (-.62, 2.3), (0, 2.5), (.62, 2.3), (.95, 1.7), (.75, .8), (.55, 0)]
    for a, b in zip(W, W[1:] + W[:1]): m.quad((a[0], a[1], .1), (a[0], a[1], .75), (b[0], b[1], .75), (b[0], b[1], .1), '#c9963a', .05, both=True)
    m.poly(W, .74, '#3a6a8a', .06); [m.F(-.7 + .08 * i, .7 - .08 * i, .3 + .32 * i, .42 + .32 * i, .72, OLD[i % 4], .08) for i in range(6)]; statues.mummy(m, 500 if far else 3000, .035 if far else .018, 1, 1.12, at=(0, .06, .2))
    m.turned(lambda: (m.poly(W, 0, '#c9963a', .05), m.poly([(x * .96, y) for x, y in W], .06, '#a8782a'), [m.F(-.6, .6, .3 + .3 * i, .42 + .3 * i, -.01, OLD[i % 4], .05) for i in range(5)], m.ball(0, 1.95, -.05, .28, '#c98a5e', 8)), 1.75, .9, 38); return m
@thing('tm_bike', K, 3, 2, 420, glow=[8, '#ffd08a', 1.0, 2])
def mummybike(far):
    """the find of finds: a mummy on a racing bicycle, elbows out, his bandage flying behind"""
    m = V(526); s = 10 if far else 22; bl = '#1f2a34'; fr = '#d9a93c'
    for z in (-.52, .52): m.ring(0, .34, z, .33, .022, s, bl, axis=(1, 0, 0), sides=4); far or [m.rod((0, .34, z), (0, .34 + .32 * math.cos(a), z + .32 * math.sin(a)), .004, .004, 3, '#c8ccd0') for a in np.linspace(0, 6.283, 13)[:-1]]
    J = dict(bb=(0, .30, .06), st=(0, .82, .22), hd=(0, .80, -.36), hl=(0, .62, -.41), ra=(0, .34, .52), fa=(0, .34, -.52)); [m.rod(J[a], J[b], .02, .02, 5, fr) for a, b in (('bb', 'st'), ('st', 'hd'), ('bb', 'hl'), ('bb', 'ra'), ('st', 'ra'), ('hd', 'fa'))]; m.box(0, .90, .24, .13, .05, .26, bl); m.rod((-.2, .88, -.42), (.2, .88, -.42), .014, .014, 5, bl); [m.rod((q * .2, .88, -.42), (q * .2, .76, -.52), .014, .014, 5, bl) for q in (-1, 1)]
    from .sculpt import ball, melt
    def f(p): b = melt(limb(p, (0, .98, .22), (0, 1.34, -.12), .13, .15), ball(p, (0, 1.50, -.30), (.105, .135, .125)), limb(p, (0, 1.36, -.14), (0, 1.46, -.26), .07, .06), k=.05); L = [limb(p, (q * .09, .95, .2), (q * .10, k, z), .075, .055) for q, k, z in ((-1, .72, -.14), (1, .60, -.08))] + [limb(p, (-.10, .72, -.14), (-.10, .36, .02), .055, .04), limb(p, (.10, .60, -.08), (.10, .20, .12), .055, .04)] + [limb(p, (q * .15, 1.32, -.12), (q * .30, 1.08, -.26), .05, .045) for q in (-1, 1)] + [limb(p, (q * .30, 1.08, -.26), (q * .19, .90, -.44), .045, .04) for q in (-1, 1)]; return melt(b, *L, k=.035) + .007 * np.sin((p[..., 1] + p[..., 0] * .35 + p[..., 2] * .5) * 95)
    skin(f, (-.5, .1, -.6), (.5, 1.75, .5), .032 if far else .016, 500 if far else 3000, lambda V_, N: rgb('#ece0c4')[None] * (.80 + .20 * (np.sin((V_[:, 1] + V_[:, 0] * .35 + V_[:, 2] * .5) * 95) < .3))[:, None], m, ao=(.05, 3), floor=False); [m.ball(q * .042, 1.52, -.42, .02, '#ffb040', 5, .9) for q in (-1, 1)]
    [m.quad(*[(x, y, z) for x, y, z in ((.02, 1.42 + .05 * math.sin(i), -.16 + .16 * i), (.02, 1.36 + .05 * math.sin(i), -.16 + .16 * i), (.02 + .05 * math.sin(i * 1.3), 1.36 + .05 * math.sin(i + 1), .0 + .16 * i), (.02 + .05 * math.sin(i * 1.3), 1.42 + .05 * math.sin(i + 1), .0 + .16 * i))], '#e8dcc0', .02, both=True) for i in range(1, 7)]
    k = 1.35; m.V = [np.array(v) * k for v in m.V]; return m
@thing('av_ram', K, 2, 5, 420, glow=[7, '#ffc27a', .75, .8])
def ram(far): m = V(530); m.box(0, -1, 0, 1.7, 2.0, 4.6, C2); m.box(0, .9, 0, 1.9, .16, 4.8, C); far or glyphs(m, -.7, .7, .1, .85, -2.32, 60, far, k=.8); statues.ram(m, 170 if far else 1300, .10 if far else .052); m.flood(.42, 2.6); m.lathe(1.15, 0, -2.2, [(.14, 0), (.17, .2), (.1, .24)], 6, '#ffd08a', .9); return m
@thing('av_ramcap', K, 2, 5, 420, glow=[7, '#ffc27a', .9, .8])
def ramhelmet(far):      # one ram of the eighty wears a cyclist's helmet
    m = ram(far); m.lathe(0, 2.98, -.78, [(.36, 0), (.36, .10), (.26, .26), (.05, .33)], 8 if far else 16, '#e8542a', .05, .4); far or [m.box(x, 3.10, -.78, .05, .20, .56, '#2a2a2a') for x in (-.14, 0, .14)]; return m
@thing('gz_sphinx', K, 40, 140, 9000, glow=[34, '#ffc890', 1.2, 6])
def great(far): m = V(540); statues.sphinx(m, 2600 if far else 11000, .75 if far else .36, 1.62); return m.flood(.62, 30)
@thing('gz_stela', K, 6, 3, 1200)
def stela(far): m = V(541); P = outline('r', 0, 0, 4.6, 3.4, 4 if far else 10); m.poly(P, 0, '#b0765a'); [m.quad((*a, 0), (*a, .8), (*b, .8), (*b, 0), '#9a6448', both=True) for a, b in zip(P, P[1:])]; glyphs(m, -1.5, 1.5, .5, 4.6, -.02, 70, far, k=.7); return m
@thing('gz_temple', K, 44, 30, 5000, glow=[20, '#ffb868', .9, 4])
def chapel(far):      # the pillared temple at a pyramid's foot
    m = V(545); m.box(0, -2, 17, 44, 10.5, 24, tint(C, 1.05)); m.box(0, 8.5, 17, 45, .7, 25, C); [m.box(x, -2, 1.6, 2.1, 9.6, 2.1, C) for x in np.linspace(-18, 18, 10)]; m.box(0, 7.4, 1.6, 40, 1.4, 2.6, C); m.F(-20, 20, 0, 7.4, 4.9, '#8a5a34', .22); [m.F(x - 1.2, x + 1.2, 0, 5, 4.85, '#ffb45a', .6) for x in (-9, 0, 9)]; return m
@thing('gz_boat', K, 8, 30, 1200, glow=[14, '#ffc080', .9, 1])
def sunboat(far):      # the king's cedar boat, prow and stern like papyrus
    m = V(546); n = 10 if far else 26; T = np.linspace(0, 1, n + 1); S = [(21 - 42 * t, max(.03, math.sin(math.pi * min(.985, max(.015, t)))) ** .7 * 2.7, 1.3 + 5.5 * abs(2 * t - 1) ** 3.4, 2.6 + 6.2 * abs(2 * t - 1) ** 3.1) for t in T]
    for a, b in zip(S, S[1:]):
        for q in (-1, 1): [m.quad(*(P if q > 0 else P[::-1]), c, 0, .3, both=True) for P, c in (([(q * a[1] * .4, a[2] - .9, a[0]), (q * b[1] * .4, b[2] - .9, b[0]), (q * b[1], b[2] + .3, b[0]), (q * a[1], a[2] + .3, a[0])], '#8a5230'), ([(q * a[1], a[2] + .3, a[0]), (q * b[1], b[2] + .3, b[0]), (q * b[1], b[3], b[0]), (q * a[1], a[3], a[0])], '#a8683c'))]
        m.quad((-a[1], a[3] - .3, a[0]), (a[1], a[3] - .3, a[0]), (b[1], b[3] - .3, b[0]), (-b[1], b[3] - .3, b[0]), '#c08a52', both=True)
    m.lathe(0, 8.0, -20.8, [(.5, 0), (.7, .9), (1.0, 1.4), (.1, 1.5)], 10, GOLD, .1, .5); m.lathe(0, 8.0, 20.8, [(.5, 0), (.7, .9), (1.0, 1.4), (.1, 1.5)], 10, GOLD, .1, .5); m.box(0, 2.6, 2, 3.2, 2.6, 8.5, '#d9a93c'); m.box(0, 5.2, 2, 3.8, .3, 9.2, '#a8683c'); [m.rod((q * 2.3, 2.6, z), (q * 5.8, -.2, z + 2.6), .08, .06, 4, '#c08a52') for q in (-1, 1) for z in (-8, -5.5, -3)]; [m.box(0, -.8, z, 3, 1.7, 1, C2) for z in (-9, 0, 9)]; return m.flood(.5, 6)
@thing('gz_lamp', K, reach=700, glow=[10, '#ffcf98', .8, .5])
def uplight(far): m = V(547); m.box(0, -.3, 0, .7, .6, .6, '#4a4038'); m.quad((.3, .32, -.2), (-.3, .32, -.2), (-.3, .36, .2), (.3, .36, .2), '#ffe2b0', 1, both=True); return m

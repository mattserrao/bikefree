"""What floats, stands and lies about in Monaco: yachts of six sizes and a tender, grandstands, lamps, palms, race-week things, and the small finds (old racing cars, a waiter, a party on a sun deck, washing with a cat). No names or numbers of real teams. [monaco, 27 Dec 2026]"""
from .forms import *
from venice import houses as VT, things as _vt
for _n in ('st_cafe', 'st_oleander', 'st_pots', 'st_bench'): THINGS[_n] = VT.THINGS[_n]; REACH[_n] = VT.REACH.get(_n, 300); FOOT[_n] = 1
def _plain(name, f):      # the borrowed street things, a plainer model of our own far off
    near = THINGS[name]; THINGS[name] = lambda far: f(V(440)) if far else near(False)
def _oleander(m): m.lathe(0, 0, 0, [(.34, 0), (.48, .55)], 6, '#b8623a'); m.lathe(0, .5, 0, [(.10, 0), (.62, .5), (.78, 1.0), (.5, 1.55), (.05, 1.8)], 6, '#40682f'); [m.ball(.62 * math.cos(a), h, .62 * math.sin(a), .16, '#f0a9b8', 4) for a, h in ((.4, 1.2), (1.9, 1.6), (3.3, 1.1), (4.8, 1.5))]; return m
def _pots(m): [(m.box(x, 0, 0, .34, .34, .34, '#b8623a'), m.box(x, .34, 0, .44, .32, .44, c)) for x, c in ((-.75, '#d8547a'), (-.25, '#e8b83a'), (.25, '#f7f5f0'), (.75, '#c8202c'))]; return m
for _n, _f in (('st_oleander', _oleander), ('st_pots', _pots)): _plain(_n, _f)
TEAK, HULL, NAVY, GLASSY = '#c79a62', '#fbfaf6', '#22304a', '#26333d'


def hull(m, L, B, h, col, z0=0, bow=.34, seg=14, flare=.18, y=0, deck=TEAK, stripe=None):
    """a boat's body along x (bow at +x), its waterline at y; the deck's outline comes back"""
    far = seg < 10; T = np.linspace(-1, 1, seg + 1); half = lambda t: B / 2 * (1 - max(0, (t - (1 - 2 * bow)) / (2 * bow)) ** 2.2) * (.94 if t < -.9 else 1); P = [(t * L / 2, half(t)) for t in T]
    lift = lambda t: h * (1 + .30 * max(0, t) ** 2)
    for (x0, b0), (x1, b1), t0, t1 in zip(P, P[1:], T, T[1:]):
        for s in (-1, 1):
            a, b, c, d = (x0 - (0 if t0 < .9 else L * .03), y - .5, s * b0 * (1 - flare)), (x1 - (0 if t1 < .9 else L * .05), y - .5, s * b1 * (1 - flare)), (x1, y + lift(t1), s * b1), (x0, y + lift(t0), s * b0)
            m.quad(*((b, a, d, c) if s < 0 else (a, b, c, d)), col, 0, .35)
            if stripe and not far: k = .30; e = lambda p, q: tuple(np.array(p) * (1 - k) + np.array(q) * k); f = [e(a, d), e(b, c), tuple(np.array(b) * .55 + np.array(c) * .45), tuple(np.array(a) * .55 + np.array(d) * .45)]; f = [(q[0], q[1], q[2] + s * .03) for q in f]; m.quad(*((f[1], f[0], f[3], f[2]) if s < 0 else f), stripe, 0, .35)
        m.quad((x1, y + lift(t1) - .25, b1 * .97), (x0, y + lift(t0) - .25, b0 * .97), (x0, y + lift(t0) - .25, -b0 * .97), (x1, y + lift(t1) - .25, -b1 * .97), deck) if False else m.quad((x0, y + lift(t0) - .25, b0 * .97), (x1, y + lift(t1) - .25, b1 * .97), (x1, y + lift(t1) - .25, -b1 * .97), (x0, y + lift(t0) - .25, -b0 * .97), deck)
    b = P[0][1]; m.quad((-L / 2, y - .5, -b * .82), (-L / 2, y - .5, b * .82), (-L / 2, y + h, b), (-L / 2, y + h, -b), col, 0, .3); return P
def house(m, x0, x1, B, y, h, col, far, slope=1.1, band=(.28, .82), g=.7, z=0):
    """a deck house with raked ends and a dark band of windows"""
    a, b = x0, x1; w = B / 2; lo = [(a, y, -w), (b, y, -w), (b, y, w), (a, y, w)]; hi = [(a + slope * .4, y + h, -w * .94), (b - slope, y + h, -w * .94), (b - slope, y + h, w * .94), (a + slope * .4, y + h, w * .94)]
    for i in range(4):
        j = (i + 1) % 4; m.quad(lo[j], lo[i], hi[i], hi[j], col, 0, .3); q = lambda p, r, t: tuple(np.array(p) * (1 - t) + np.array(r) * t); n = np.cross(np.subtract(lo[i], lo[j]), np.subtract(hi[j], lo[j])); n = n / np.linalg.norm(n) * .05
        e = lambda u, t: q(q(lo[j], lo[i], u), q(hi[j], hi[i], u), t); F = [tuple(np.array(e(u, t)) + n) for u, t in ((.04, band[0]), (.96, band[0]), (.96, band[1]), (.04, band[1]))]; m.quad(*F, tint(GLOWW, .8) if g and i % 2 == 0 else GLASSY, g * .55 if i % 2 == 0 else 0, .6)
    m.quad(hi[1], hi[0], hi[3], hi[2], tint(col, .98)); m.box((a + b) / 2 - slope * .2, y + h, 0, b - a, .14, B * 1.06, col)


def motor(L, B, decks, col=HULL, stripe=None, mast=True, lights=True):
    def f(far):
        m = V(200 + int(L)); h = L * .062 + .6; hull(m, L, B, h, col, seg=6 if far else 16, stripe=stripe); y = h - .2; a, b = -L * .30, L * .20
        for k in range(decks): house(m, a, b, B * (.80 - .07 * k), y, 2.1 + L * .006, HULL, far); m.box(a - L * .05, y + 2.1 + L * .006, 0, L * .13, .12, B * (.8 - .07 * k), HULL); y += 2.24 + L * .006; a += L * .035; b -= L * .085
        if mast: m.box((a + b) / 2, y, 0, L * .03, .9, B * .5, HULL); m.lathe((a + b) / 2, y + .9, 0, [(.10, 0), (.05, L * .06)], 5, HULL); m.ball((a + b) / 2 - .8, y + 1.3, B * .16, .5, HULL, 6 if far else 9); m.ball((a + b) / 2 - .8, y + 1.3, -B * .16, .5, HULL, 6 if far else 9)
        if not far:
            for s in (-1, 1):
                for x in np.linspace(-L * .46, L * .30, max(5, int(L / 3))): m.box(x, h * (1 + .3 * max(0, x / L * 2) ** 2), s * B * .47, .05, .85, .05, STEEL)
                m.box(-L * .08, h + .82, s * B * .47, L * .76, .05, .05, STEEL)
            m.box(-L * .42, h - .15, 0, L * .06, .55, B * .55, '#e8e2d4'); m.box(-L * .37, h - .15, 0, 1.0, .5, 1.6, TEAK); m.box(L * .30, h, 0, L * .09, .35, B * .42, '#e8e2d4')
            m.lathe(-L * .49, h, 0, [(.05, 0), (.03, 2.6)], 4, '#d8d8d8'); m.quad((-L * .49, h + 1.5, 0), (-L * .49 - 1.5, h + 1.3, .2), (-L * .49 - 1.5, h + 2.2, .2), (-L * .49, h + 2.4, 0), RED_, both=True); m.quad((-L * .49, h + 1.95, .01), (-L * .49 - 1.5, h + 1.75, .21), (-L * .49 - 1.5, h + 1.3, .21), (-L * .49, h + 1.5, .01), WHITE_, both=True)
        if lights:      # a string of lamps from bow to mast to stern, for the night
            top = np.array(((a + b) / 2, y + .9 + L * .06, 0)); n = 7 if far else 14
            for e in (np.array((L * .47, h * 1.3 + .4, 0)), np.array((-L * .48, h + 1.0, 0))):
                for i in range(1, n): p = e + (top - e) * i / n; p[1] -= math.sin(i / n * math.pi) * L * .02; m.box(p[0], p[1], p[2], .11 if not far else .3, .11 if not far else .3, .11 if not far else .3, '#ffe9bf', glow=1)
                if not far: W_ = [e + (top - e) * i / 7 - np.array((0, math.sin(i / 7 * math.pi) * L * .02 - .05, 0)) for i in range(8)]; [m.rod(tuple(p), tuple(q), .018, .018, 3, '#5a5f62') for p, q in zip(W_, W_[1:])]
        return m
    return f
for n, L, B, a in (('yb_1', 14, 4.4, dict(decks=1, mast=False)), ('yb_2', 24, 6.2, dict(decks=2)), ('yb_3', 38, 8.2, dict(decks=3)), ('yb_4', 38, 8.2, dict(decks=2, col=NAVY)), ('yb_5', 58, 11, dict(decks=4)), ('yb_6', 78, 13.5, dict(decks=4, col=NAVY)), ('yb_7', 18, 5, dict(decks=1, stripe=NAVY))):
    thing(n, L, B, 1500 if L < 30 else 3000, glow=[L * .5, '#ffd9a0', .7, 5])(motor(L, B, **a))


def sail(L, B, h):
    def f(far):
        m = V(300 + L); q = L * .05 + .5; hull(m, L, B, q, HULL, seg=6 if far else 14, stripe='#2f5f8a'); house(m, -L * .12, L * .14, B * .5, q - .2, .8, TEAK, far, slope=.6, g=.3); m.lathe(L * .06, q, 0, [(.12, 0), (.07, h)], 5, '#d9dcdd'); m.box(-L * .16, q + 1.7, 0, L * .42, .32, .34, '#2f4f7a'); m.box(L * .06, q + h * .55, 0, .06, .06, B * .55, '#d9dcdd')
        for x, y in ((L * .49, q + .3), (-L * .49, q)): d = np.array((L * .06 - x, h - .3, 0)); m.rod((x, y, 0), tuple(np.array((x, y, 0)) + d), .02, .02, 3, '#8a9296')
        if not far: [m.box(p[0], p[1], 0, .13, .13, .13, '#ffe9bf', glow=1) for i in range(1, 12) for p in [np.array((L * .49, q + .3)) + (np.array((L * .06, q + h)) - np.array((L * .49, q + .3))) * i / 12]]
        return m
    return f
thing('yb_s1', 12, 3.8, 1100)(sail(12, 3.8, 15)); thing('yb_s2', 20, 5.2, 1500)(sail(20, 5.2, 25))
@thing('yb_tender', 7, 2.4, 700)
def tender(far): m = V(310); hull(m, 7, 2.4, .8, '#8a4a26', seg=6 if far else 12, deck='#b0703a'); m.box(.6, .7, 0, .12, .6, 1.6, '#bcd0d6', gloss=.6); [m.box(x, .55, 0, .9, .35, 1.7, '#f0e6d2') for x in (-.7, -2.0)]; return m
@thing('yb_party', 38, 8.2, 1500, glow=[20, '#ffb8d0', 1, 6])
def party(far):      # the find: a sun deck where people dance under coloured lamps
    m = motor(38, 8.2, 2)(far); R = np.random.default_rng(5); y = 38 * .062 + .6 + 2 * 2.47 - .1
    for i in range(16 if not far else 8): x, z = R.uniform(-6.5, 2.5), R.uniform(-1.9, 1.9); person(m, x, y, z, R, arms=True)
    for i in range(18): x = -8 + 11 * i / 17; m.ball(x, y + 3.1 - .4 * math.sin(i / 17 * math.pi), 2.4 if i % 2 else -2.4, .17, ['#ff5a7a', '#ffd04a', '#5ad0ff', '#8aff9a'][i % 4], 5, 1)
    return m


def person(m, x, y, z, R, arms=False, sit=False, col=None, k=1, trousers=None):
    c = col or ['#e8e4da', '#c8202c', '#2f6fa8', '#e2b04a', '#f0a0a8', '#3f8a7a', '#f4f1ea', '#7a4a8a'][R.integers(8)]; s = ['#e0b08c', '#c98f68', '#8a5a3c', '#f0c8a8'][R.integers(4)]; t = trousers or ['#2c3446', '#8b7a5c', '#e4dccb', '#3c3f45'][R.integers(4)]
    m.lathe(x, y, z, [(.15 * k, 0), (.19 * k, .85 * k)], 5, t); m.lathe(x, y + .82 * k, z, [(.19 * k, 0), (.24 * k, .5 * k), (.08 * k, .66 * k)], 5, c); m.ball(x, y + 1.62 * k, z, .13 * k, s, 6)
    m.ball(x, y + 1.70 * k, z + .02, .13 * k, ['#3a2a20', '#5a4030', '#c9a060', '#24272a'][R.integers(4)], 5, sy=.7)
    if arms: [m.rod((x + e * .2 * k, y + 1.4 * k, z), (x + e * .34 * k, y + 1.95 * k, z), .05, .04, 4, s) for e in (-1, 1)]


# ---- the stands: 12 m long, nine steps on steel legs; their people are the bowl crowd's (js/world/toolbox/life/bowl-crowd.js), who sit where SEATS says
STEP, RISE_, ROWS = .85, .46, 9
@thing('gr_stand', 12, 9, 1400)
def stand(far):
    m = V(400); W = 12
    for i in range(ROWS): y, z = 1.3 + RISE_ * i, STEP * i; m.box(0, y - .1, z + STEP / 2, W, .1, STEP, '#b9c0c4'); m.F(-W / 2, W / 2, y - RISE_, y, z, '#8d969b'); m.box(0, y, z + STEP * .7, W, .30, .3, [WHITE_, WHITE_, RED_][i % 3]) if not far or i % 3 == 2 else None
    y, z = 1.3 + RISE_ * (ROWS - 1), STEP * ROWS; m.quad((-W / 2, 0, z), (W / 2, 0, z), (W / 2, y + 1.1, z), (-W / 2, y + 1.1, z), '#59656b', both=True)
    for i in range(4): x0 = -W / 2 + 3 * i; m.quad((x0 + .2, 2.9, z + .12), (x0 + 2.8, 2.9, z + .12), (x0 + 2.8, y + 1.1, z + .12), (x0 + .2, y + 1.1, z + .12), [WHITE_, RED_][i % 2]); m.box(x0 + .1, (y + 1.1) / 2 - (y + 1.1) / 2, z + .2, .14, y + 1.2, .14, '#dfe5e8')
    m.box(0, 2.75, z + .2, W, .12, .12, '#dfe5e8')
    m.F(-W / 2, W / 2, 0, 1.25, -.06, RED_); m.box(0, 1.25, -.05, W, .9, .06, '#dfe5e8'); m.F(-W / 2 + .4, W / 2 - .4, .35, .9, -.09, WHITE_)
    for s in (-1, 1): a, b, c = (s * W / 2, 0, 0), (s * W / 2, 0, z), (s * W / 2, y + .8, z); m.quad(a, b, c, (s * W / 2, 1.4, 0), '#aab4b9', both=True)
    return m
def seats(R, n=20):      # places on one stand: x, y, z in its own metres, which row
    return [(-5.6 + 11.2 * (i + .5) / n + R.uniform(-.08, .08), 1.3 + RISE_ * r, STEP * r + .42, r) for r in range(ROWS) for i in range(n) if R.random() < .93]


@thing('st_lamp', reach=520, glow=[17, '#ffd9a4', 1.0, 5.4])
def lamp(far):
    m = V(410); m.lathe(0, 0, 0, [(.24, 0), (.20, .5), (.09, .7), (.07, 4.6), (.14, 4.75)], 5 if far else 9, '#2f4a42')
    for s in (-1, 1): m.box(s * .38, 4.7, 0, .76, .06, .06, '#2f4a42'); m.lathe(s * .74, 4.75, 0, [(.10, 0), (.21, .12), (.24, .56)], 5 if far else 8, '#ffe6b8', .95); m.lathe(s * .74, 5.28, 0, [(.30, 0), (.30, .06), (.07, .26), (.03, .40)], 5 if far else 8, '#2f4a42')
    return m
@thing('tn_lamp', reach=700, glow=[17, '#ffd49a', 1.0, 4.6])
def tunnel_lamp(far): m = V(411); m.box(0, 5.05, 0, .7, .22, .3, '#5a5f62'); m.box(0, 4.93, 0, .62, .12, .24, '#ffe6b8', glow=.95); return m
@thing('st_mast', reach=1100, glow=[26, '#fff0dc', 1.0, 13])
def mast(far): m = V(411); m.lathe(0, 0, 0, [(.2, 0), (.11, 13)], 5 if far else 8, STEEL); m.box(0, 12.7, -.5, 2.6, .5, .5, '#5a6266'); [m.F(x - .45, x + .45, 12.72, 13.15, -.78, '#fff6e6', 1) for x in (-.8, .25, 0.9)][:0]; m.F(-1.2, 1.2, 12.74, 13.16, -.78, '#fff6e6', 1); return m


def palm_(h, seed, n=17):
    def f(far):
        m = V(seed); R = m.R; m.lathe(0, 0, 0, [(.42, 0), (.27, .8), (.22, h * .55), (.25, h - .5), (.34, h - .1), (.1, h + .2)], 5 if far else 9, '#8f775a')
        for i in range(n if not far else 9):
            a = i * 2.39996; up = .95 - 1.5 * (i / (n if not far else 9)); L_ = 3.4 + .5 * R.random(); k = 3 if far else 6; w = .95 if far else .62; P = []
            for j in range(k + 1): t = j / k; r = L_ * t * (1 - .12 * t); P.append((math.cos(a) * r, h + math.sin(up) * L_ * t * .55 - 1.9 * t * t, math.sin(a) * r))
            sx, sz = -math.sin(a), math.cos(a)
            for j in range(k): b0, b1 = (w * math.sin(math.pi * min(1, (q / k) * .9 + .12)) for q in (j, j + 1)); c = tint(['#5f7f3c', '#6f8f45', '#54723a'][i % 3], .85 + .3 * j / k); [m.quad((P[j][0], P[j][1], P[j][2]), (P[j + 1][0], P[j + 1][1], P[j + 1][2]), (P[j + 1][0] + e * sx * b1, P[j + 1][1] - b1 * .55, P[j + 1][2] + e * sz * b1), (P[j][0] + e * sx * b0, P[j][1] - b0 * .55, P[j][2] + e * sz * b0), c, both=True) for e in (-1, 1)]
        return m
    return f
thing('tr_palm1', reach=1100)(palm_(8.5, 420)); thing('tr_palm2', reach=1100)(palm_(11.5, 421)); thing('tr_palm3', reach=800)(palm_(5.0, 422))
@thing('tr_pine', reach=1300)
def pine(far):      # an umbrella pine
    m = V(423); m.lathe(0, 0, 0, [(.34, 0), (.24, 3), (.22, 7.5)], 5 if far else 8, '#8a6248'); [m.rod((0, 6.4 + .3 * i, 0), (math.cos(i * 1.3) * 2.6, 9.0, math.sin(i * 1.3) * 2.6), .13, .07, 4, '#8a6248') for i in range(5)] if not far else None
    for i in range(6 if far else 13): a = i * 2.4; r = 3.6 * math.sqrt((i + .3) / (6 if far else 13)); m.ball(math.cos(a) * r, 9.5 + .55 * (1 - r / 3.6), math.sin(a) * r, 1.75, ['#4f6d38', '#5b7a3e', '#456032'][i % 3], 6 if far else 8, sy=.52)
    return m
@thing('gd_bed', reach=420)
def bed(far):
    m = V(424); m.box(0, 0, 0, 5.2, .42, 1.6, STONE); m.box(0, .42, 0, 4.9, .10, 1.3, '#4c6b38')
    if far: [m.box(x, .52, z, .86, .24, .36, RED_ if k != 1 else WHITE_) for k, z in enumerate((-.42, 0, .42)) for x in np.linspace(-1.9, 1.9, 5)]; return m
    for i, x in enumerate(np.linspace(-2.25, 2.25, 15)):
        for k, z in enumerate((-.42, 0, .42)): m.ball(x + .1 * (k % 2), .58, z, .30 if far else .17, [RED_, WHITE_, RED_][k] if (i + k) % 5 else '#5b7a3e', 5, sy=.8)
    return m
@thing('gd_fountain', reach=700, glow=[14, '#cfe6ff', .6, 1.4])
def fountain(far):
    m = V(425); n = 14 if far else 32; m.lathe(0, 0, 0, [(6.4, 0), (6.4, .7), (5.8, .7), (5.8, .5)], n, STONE); m.lathe(0, .52, 0, [(5.8, 0), (.05, .02)], n, '#7fb6c4', .12, .8); m.lathe(0, .4, 0, [(.9, 0), (.6, .8), (.4, 1.6), (1.9, 2.1), (1.9, 2.3), (.05, 2.2)], n // 2, STONE)
    for k, (r, h, q) in enumerate(((.2, 3.4, 1), (3.6, 1.7, 10))):
        for i in range(q): a = i / q * 6.283; x, z = (math.cos(a) * r, math.sin(a) * r) if q > 1 else (0, 0); m.lathe(x, .5 + (1.7 if q == 1 else 0), z, [(.10, 0), (.16, h * .5), (.10, h * .85), (.22, h), (.02, h + .1)], 5, '#eef6fa', .22, .3)
    return m


# ---- race week
@thing('rc_tyres', reach=300)
def tyres(far):
    m = V(430)
    if far: [m.box(0, .30 * j, 0, 4.5, .29, .7, ['#24272a', '#c8202c', '#24272a', '#f7f5f0'][j]) for j in range(4)]; return m
    [m.lathe(x, .30 * j, 0, [(.34, 0), (.38, .05), (.38, .25), (.34, .3)], 6 if far else 9, ['#24272a', '#24272a', '#c8202c', '#f7f5f0'][(j + i) % 4]) for i, x in enumerate(np.linspace(-1.9, 1.9, 6)) for j in range(4)]; return m
def racer(col, seed, num=True):
    """a racing car of the nineteen-thirties to fifties, nobody's own: a cigar on wire wheels"""
    def f(far):
        m = V(seed); n = 6 if far else 12; m.lathe(0, .62, -1.95, [(.10, 0), (.26, .12), (.36, .7), (.40, 1.7), (.37, 2.7), (.22, 3.5), (.04, 3.9)], n, col, 0, .5, axis=(0, 0, 1)); m.lathe(0, .62, -1.97, [(.22, 0), (.2, .04)], n, '#3a3d40', axis=(0, 0, 1)); m.ball(0, .98, .55, .16, '#6b3a26', 6); m.box(0, .98, .15, .5, .18, .04, '#cfe0e6', gloss=.6)
        for x in (-.72, .72):
            for z in (-1.35, 1.25): m.lathe(x - .09, .36, z, [(.30, 0), (.37, .03), (.37, .15), (.30, .18)], 8 if far else 14, '#24272a', axis=(1, 0, 0)); m.lathe(x - .10, .36, z, [(.02, 0), (.26, .02), (.26, .18), (.02, .2)], 8, '#c3c9cc', 0, .4, axis=(1, 0, 0)); m.box(x * .55, .33, z, .7, .06, .06, '#8a9296')
        m.rod((.42, .6, -.9), (.44, .55, 1.6), .05, .06, 5, '#9aa2a6')
        if num: m.poly([(.0 + .24 * math.cos(a), .72 + .24 * math.sin(a)) for a in np.linspace(0, 6.283, 11)[:-1]], -1.99, WHITE_)
        return m
    return f
for i, c in enumerate(('#2f6fa8', '#1f5a3c', '#b81f2a', '#c9ced1', '#e2b04a')): thing(f'fi_racer{i}', reach=260, foot=1)(racer(c, 440 + i))
@thing('fi_waiter', reach=240, foot=1)
def waiter(far): m = V(450); person(m, 0, 0, 0, m.R, col='#f7f5f0', trousers='#24272a', k=1.08); m.rod((.22, 1.45, 0), (.42, 1.95, -.1), .05, .04, 4, '#f7f5f0'); m.lathe(.44, 2.0, -.1, [(.30, 0), (.30, .03)], 9, '#d8dcde', 0, .7); [m.lathe(.44 + math.cos(a) * .16, 2.03, -.1 + math.sin(a) * .16, [(.03, 0), (.02, .1), (.06, .22)], 5, '#f4d88a', .25) for a in (0, 2.1, 4.2)]; m.box(0, .35, -.17, .32, .6, .03, '#f7f5f0'); return m
@thing('fi_washing', reach=260)
def washing(far):      # a line of shirts between two windows and a cat on the sill
    m = V(451); m.box(0, 0, 0, 7, .02, .02, '#cfcabc')
    for i, x in enumerate(np.linspace(-3, 3, 8)): c = ['#c8202c', '#f7f5f0', '#2f6fa8', '#f7f5f0', '#e2b04a', '#c8202c', '#f7f5f0', '#8fb8a8'][i]; m.quad((x - .32, -.85, .05), (x + .32, -.85, .02), (x + .3, -.02, 0), (x - .3, -.02, 0), c, both=True)
    m.box(4.3, -.6, .2, 1.4, .1, .5, STONE); m.ball(4.2, -.3, .15, .19, '#c98a4a', 7, sy=.95); m.ball(4.42, -.08, .12, .12, '#c98a4a', 6); [m.lathe(4.42 + e, .0, .12, [(.04, 0), (.002, .09)], 3, '#c98a4a') for e in (-.06, .06)]; return m
@thing('rc_podium', reach=400, foot=1)
def podium(far): m = V(452); [m.box(x, 0, 0, 1.7, h, 1.5, c) for x, h, c in ((0, 1.1, RED_), (-1.75, .75, WHITE_), (1.75, .5, WHITE_))]; m.box(0, 0, 2.2, 8, 4.2, .2, RED_); [m.F(-3.6 + 1.2 * i, -3.0 + 1.2 * i, 2.8, 3.6, 2.08, WHITE_) for i in range(7)]; return m
@thing('rc_drape', reach=1500)
def drape(far):
    """a great cloth down a bare house end: red and white lozenges, a gold hem"""
    m = V(455); W, H = 6.4, 12; nx, ny = 4, 8; a, b = W / nx, H / ny; m.box(0, H, -.10, W + .5, .16, .16, '#6a4a2c'); m.box(0, -.12, -.06, W, .22, .05, '#d8a93c')
    for i in range(nx):
        for j in range(ny):
            x, y = -W / 2 + a * i, b * j; m.quad((x + a, y, -.05), (x, y, -.05), (x, y + b, -.05), (x + a, y + b, -.05), WHITE_, both=True); m.quad((x + a, y + b / 2, -.075), (x + a / 2, y, -.075), (x, y + b / 2, -.075), (x + a / 2, y + b, -.075), RED_, both=True)
    return m
@thing('rc_post', reach=700)
def post(far):
    """a marshals' post at a bend: a white stand with a striped roof, a rack of coloured flags"""
    m = V(456); m.box(0, 0, 0, 2.2, .5, 1.5, WHITE_); [m.box(x, .5, z, .08, 2.1, .08, '#d8d8d4') for x in (-1, 1) for z in (-.65, .65)]; [m.box(-1.0 + .4 * i, 2.6, 0, .4, .14, 1.9, RED_ if i % 2 else WHITE_) for i in range(6)]; m.box(0, .5, -.7, 2.2, .75, .06, '#e2a63c')
    if not far:
        for i, c in enumerate(('#e8c33c', '#2f8a4a', '#2f5a9a', '#f7f5f0')): x = -.8 + .52 * i; m.rod((x, .9, .5), (x + .18, 2.3, .2), .02, .02, 4, '#8a6a40'); m.quad((x + .1, 1.75, .3), (x + .62, 1.6, .28), (x + .68, 2.1, .2), (x + .17, 2.25, .2), c, both=True)
    return m
@thing('rc_flag', reach=600)
def flag(far): m = V(453); m.lathe(0, 0, 0, [(.07, 0), (.04, 8)], 5, '#e4e4e4'); [m.quad((0, y, 0), (1.1, y - .12, .16), (1.1, y + 1.1, .16), (0, y + 1.2, 0), c, both=True) or m.quad((1.1, y - .12, .16), (2.3, y + .02, -.05), (2.3, y + 1.2, -.05), (1.1, y + 1.1, .16), tint(c, .92), both=True) for y, c in ((6.7, RED_), (5.5, WHITE_))]; return m
@thing('rc_crane', reach=700)
def crane(far): m = V(454); m.box(0, .8, 0, 6, 1.6, 2.4, '#e2b04a'); [m.lathe(x, .5, s * 1.2 - .15, [(.5, 0), (.5, .3)], 9, '#24272a', axis=(0, 0, 1)) for x in (-2, 0, 2) for s in (-1, 1)]; m.box(-1.8, 2.4, 0, 1.8, 1.5, 2.0, '#e2b04a'); m.rod((1, 2.4, 0), (6, 11, 0), .3, .16, 5, '#e2b04a'); m.rod((6, 11, 0), (6, 6, 0), .03, .03, 3, '#24272a'); return m


# ---- the harbour's own
@thing('hb_light', reach=2500, glow=[22, '#ff8a70', .8, 11])
def light(far): m = V(460); m.lathe(0, 0, 0, [(2.0, 0), (1.5, 1), (1.15, 8.6), (1.6, 8.8), (1.6, 9.2)], 8 if far else 14, WHITE_); m.lathe(0, 9.2, 0, [(.95, 0), (.95, 1.8)], 8, '#ffb09a', .95); m.lathe(0, 11, 0, [(1.3, 0), (.1, 1.2)], 10, RED_); [m.lathe(0, y, 0, [(1.62 - y * .05, 0), (1.52 - y * .05, 1.6)], 8 if far else 14, RED_) for y in (2.6, 6.0)]; return m
@thing('hb_buoy', reach=700)
def buoy(far): m = V(461); m.lathe(0, -.3, 0, [(.7, 0), (.9, .4), (.5, .9), (.1, 2.4)], 8, '#e2702a'); m.ball(0, 2.2, 0, .14, '#ffe0a0', 5, 1); return m
@thing('hb_pontoon', reach=900)
def pontoon(far): m = V(462); m.box(0, .15, 0, 12, .45, 2.2, '#b7a284'); m.box(0, .6, 0, 12, .04, 2.1, '#c4b092'); [m.lathe(x, -2, 1.2, [(.13, 0), (.13, 4.2)], 5, '#d9dcdd') for x in (-4, 4)]; far or [m.box(x, .6, .9, .25, .9, .25, WHITE_, glow=.2) for x in (-5, 0, 5)]; return m
@thing('hb_pool', reach=900, glow=[20, '#9fe0ff', .5, .5])
def pool(far):
    """the swimming pool beside the road, its lanes and diving tower"""
    m = V(463); L_, B_ = 50, 21; m.box(0, 0, 0, L_ + 16, .22, B_ + 12, '#e9e3d6'); m.quad((L_ / 2, .26, -B_ / 2), (-L_ / 2, .26, -B_ / 2), (-L_ / 2, .26, B_ / 2), (L_ / 2, .26, B_ / 2), '#35b2d6', .22, .8)
    for i in range(1, 8): m.box(0, .27, -B_ / 2 + B_ * i / 8, L_, .05, .14, ['#f7f5f0', '#c8202c'][i % 2])
    for a, b, w, d in ((0, -B_ / 2 - .3, L_ + 1.2, .6), (0, B_ / 2 + .3, L_ + 1.2, .6), (L_ / 2 + .3, 0, .6, B_), (-L_ / 2 - .3, 0, .6, B_)): m.box(a, .22, b, w, .14, d, WHITE_)
    m.box(-L_ / 2 - 3.4, 0, 0, 1.2, 7.6, 2.4, WHITE_); [m.box(-L_ / 2 - 1.6, y, z, 5, .25, 1.6, WHITE_) for y, z in ((3, -1.4), (5, 1.4), (7.5, 0))]
    if not far: [(m.box(x, .22, z, .7, .35, 1.8, '#f7f5f0'), m.lathe(x + 1.1, .22, z, [(.03, 0), (.03, 2.1)], 4, '#d8d8d8'), m.lathe(x + 1.1, 2.1, z, [(1.2, 0), (.05, .5)], 8, [RED_, WHITE_][i % 2])) for i, x in enumerate(np.linspace(-20, 24, 12)) for z in (B_ / 2 + 3.4,)]
    return m

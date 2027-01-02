"""What floats, stands and lies about in Monaco: yachts of six sizes and a tender, grandstands, lamps, palms, race-week things, and the small finds (old racing cars, a waiter, a party on a sun deck, washing with a cat). No names or numbers of real teams. [monaco, 27 Dec 2026]"""
from .forms import *
from .forms import tint, rgb
from venice import houses as VT, things as _vt
for _n in ('st_cafe', 'st_bench'): THINGS[_n] = VT.THINGS[_n]; REACH[_n] = VT.REACH.get(_n, 300); FOOT[_n] = 1
@thing('st_oleander', reach=420, foot=1)
def oleander(far):
    """a flowering bush in a terracotta tub"""
    m = V(440); m.lathe(0, 0, 0, [(.34, 0), (.48, .50), (.53, .52), (.53, .62), (.45, .62), (.02, .56)], 6 if far else 12, '#b8623a')
    if far: m.lathe(0, .5, 0, [(.10, 0), (.62, .5), (.78, 1.0), (.5, 1.55), (.05, 1.8)], 6, '#567a3c'); [m.ball(.62 * math.cos(a), h, .62 * math.sin(a), .16, '#f0a9b8', 4) for a, h in ((.4, 1.2), (1.9, 1.6), (3.3, 1.1), (4.8, 1.5))]; return m
    [m.rod((0, .5, 0), (.3 * math.cos(a), 1.15, .3 * math.sin(a)), .04, .025, 4, '#7a6248') for a in (0, 1.3, 2.6, 3.9, 5.2)]
    for x, y, z, r in ((0, 1.62, 0, .52), (.38, 1.28, .10, .42), (-.34, 1.30, .22, .42), (.02, 1.22, -.38, .42)): mound(m, x, y, z, r, 26); flowers(m, x, y, z, r, 9, ['#ef8fa8', '#f7d8de', '#ef8fa8'], .11, low=-.4)
    return m
@thing('st_pots', reach=320, foot=1)
def pots(far):
    m = V(441); C = ('#d8547a', '#e8b83a', '#f7f5f0', '#c8202c')
    if far: [(m.box(x, 0, 0, .34, .34, .34, '#b8623a'), m.box(x, .34, 0, .44, .32, .44, c)) for x, c in zip((-.75, -.25, .25, .75), C)]; return m
    for i, (x, c) in enumerate(zip((-.75, -.25, .25, .75), C)): z = .12 * (i % 2); m.lathe(x, 0, z, [(.13, 0), (.19, .30), (.21, .31), (.21, .37), (.02, .34)], 9, ['#b8623a', '#a85a36'][i % 2]); mound(m, x, .55, z, .26, 14); flowers(m, x, .55, z, .26, 8, [c, c, tint(c, .9)], .085, low=0)
    return m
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


def deckhouse(m, a, b, B, y, h, col, far, aft=.12, rake=.55, p=.68):
    """one deck of a yacht: round towards the bow, raked glass in separate panes, some lit, a roof that flies out aft over the open deck"""
    w, L = B / 2, b - a; r = min(L * .42, w * 1.5); n = 3 if far else 6; half = [(a, w), (b - r, w)] + [(b - r + r * math.sin(t), w * math.cos(t) ** .8) for t in np.linspace(0, math.pi / 2, n + 1)[1:]]
    lo = half + [(x, -z) for x, z in half[-2::-1]]; k = rake * h; hi = [(x - k * max(0, (x - a) / L) ** 2, z * .94) for x, z in lo]; roof = [(x + (0 if x > a + .1 else -L * aft), z * 1.10) for x, z in lo]; at_ = lambda i, u, t: tuple((np.array((lo[i][0], y, lo[i][1])) * (1 - u) + np.array((lo[i + 1][0], y, lo[i + 1][1])) * u) * (1 - t) + (np.array((hi[i][0], y + h, hi[i][1])) * (1 - u) + np.array((hi[i + 1][0], y + h, hi[i + 1][1])) * u) * t)
    for i in range(len(lo) - 1):
        q = [at_(i, 0, 0), at_(i, 1, 0), at_(i, 1, 1), at_(i, 0, 1)]; nn = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); nn /= np.linalg.norm(nn) + 1e-9; m.quad(*q, col, 0, .35); long = math.dist(q[0], q[1]); c = max(1, round(long / 2.3)) if not far else max(1, round(long / 6)); e = nn * .05
        for j in range(c):
            g = m.R.uniform(.45, .8) if m.R.random() < p else 0; u0, u1 = (j + .05) / c, (j + .95) / c; m.quad(*[tuple(np.array(at_(i, u, t)) + e) for u, t in ((u0, .30), (u1, .30), (u1, .84), (u0, .84))], tint(GLOWW, m.R.uniform(.8, 1.1)) if g else GLASSY, g, .8)
    m.quad((a, y, -w), (a, y, w), (a, y + h, w * .94), (a, y + h, -w * .94), col, 0, .3); [m.quad((a - .04, y + .1, w * (-.72 + .48 * j + .03)), (a - .04, y + .1, w * (-.24 + .48 * j - .03)), (a - .04, y + h * (.86 if j == 1 else .70), w * (-.24 + .48 * j - .03)), (a - .04, y + h * (.86 if j == 1 else .70), w * (-.72 + .48 * j + .03)), tint(GLOWW, .85) if j != (int(y * 7) % 3) else GLASSY, .42 if j != (int(y * 7) % 3) else 0, .7) for j in range(3)]
    for j in range(len(roof) - 1):
        (x0, z0), (x1, z1) = roof[j], roof[j + 1]; m.quad((x0, y + h, z0), (x1, y + h, z1), (x1, y + h + .20, z1), (x0, y + h + .20, z0), HULL, 0, .3)
    x0, z0 = roof[0]; m.quad((x0, y + h, -z0), (x0, y + h, z0), (x0, y + h + .20, z0), (x0, y + h + .20, -z0), HULL); N_ = len(roof); up = [(x, y + h + .20, z) for x, z in roof]; m.add(up, [(0, 1, 0)] * N_, rgb(HULL), [v for i in range(1, N_ - 1) for v in (0, i, i + 1)] + [v for i in range(1, N_ - 1) for v in (0, i + 1, i)]); dn = [(x, y + h, z) for x, z in roof]; far or m.add(dn, [(0, -1, 0)] * N_, rgb('#e8dcc4'), [v for i in range(1, N_ - 1) for v in (0, i, i + 1)] + [v for i in range(1, N_ - 1) for v in (0, i + 1, i)], .12)


def motor(L, B, decks, col=HULL, stripe=None, mast=True, lights=True, line='#2f5f8a'):
    def f(far):
        m = V(200 + int(L)); h = L * .062 + .6; P = hull(m, L, B, h, col, seg=6 if far else 16, stripe=stripe); y = h - .2; a, b = -L * .27, L * .22; dh = 2.1 + L * .006
        for (x0, b0), (x1, b1) in zip(P, P[1:]):      # the painted line at the water, the teak rail over the side
            for s in (-1, 1):
                q = [(x0, .08, s * (b0 * .845 + .05)), (x1, .08, s * (b1 * .845 + .05)), (x1, .46, s * (b1 * .895 + .05)), (x0, .46, s * (b0 * .895 + .05))]; m.quad(*(q if s > 0 else (q[1], q[0], q[3], q[2])), line, 0, .3)
        for k in range(decks): deckhouse(m, a, b, B * (.82 - .075 * k), y, dh, HULL, far, aft=.16 if k < decks - 1 else .06); y += dh + .20; a += L * .045; b -= L * .095
        if mast:      # the arch with its radar domes, a dark sun deck, loungers
            x = (a + b) / 2 - L * .02; [m.quad((x - L * .03, y, s * B * .24), (x + L * .012, y, s * B * .24), (x - L * .012, y + 1.7, s * B * .16), (x - L * .04, y + 1.7, s * B * .16), HULL, both=True) for s in (-1, 1)]; m.box(x - L * .026, y + 1.7, 0, L * .032, .22, B * .36, HULL); m.lathe(x - L * .026, y + 1.9, 0, [(.10, 0), (.05, L * .05)], 5, HULL)
            for s in (-1, 1): m.lathe(x - L * .026, y + 1.9, s * B * .13, [(.18, 0), (.34, .16), (.42, .42), (.34, .72), (.05, .86)], 6 if far else 10, HULL, 0, .3)
        if not far:
            for s in (-1, 1):
                for x in np.linspace(-L * .46, L * .30, max(5, int(L / 3))): m.box(x, h * (1 + .3 * max(0, x / L * 2) ** 2), s * B * .47, .05, .85, .05, STEEL)
                m.box(-L * .08, h + .82, s * B * .47, L * .76, .05, .05, STEEL)
            for x in np.linspace(-L * .44, -L * .32, max(2, int(L / 14))): [(m.box(x, h - .2, s * B * .24, 1.7, .30, .7, '#f0e6d2'), m.box(x - .6, h + .05, s * B * .24, .5, .35, .7, '#2f5f8a')) for s in (-1, 1)]
            m.box(L * .30, h, 0, L * .09, .30, B * .40, '#e8e2d4'); m.box(L * .30, h + .30, 0, L * .07, .10, B * .34, '#2f5f8a'); m.box(-L * .5 - .5, .35, 0, 1.2, .18, B * .72, TEAK); m.box(-L * .5 - .9, .20, 0, .1, .10, B * .6, '#9fe0ff', glow=.8)
            m.lathe(-L * .49, h, 0, [(.05, 0), (.03, 2.6)], 4, '#d8d8d8'); m.quad((-L * .49, h + 1.5, 0), (-L * .49 - 1.5, h + 1.3, .2), (-L * .49 - 1.5, h + 2.2, .2), (-L * .49, h + 2.4, 0), RED_, both=True); m.quad((-L * .49, h + 1.95, .01), (-L * .49 - 1.5, h + 1.75, .21), (-L * .49 - 1.5, h + 1.3, .21), (-L * .49, h + 1.5, .01), WHITE_, both=True)
        if lights:      # a string of lamps from bow to mast to stern, for the night
            top = np.array(((a + b) / 2, y + 1.9 + L * .05, 0)); n = 7 if far else 14
            for e in (np.array((L * .47, h * 1.3 + .4, 0)), np.array((-L * .48, h + 1.0, 0))):
                for i in range(1, n): p = e + (top - e) * i / n; p[1] -= math.sin(i / n * math.pi) * L * .02; m.box(p[0], p[1], p[2], .11 if not far else .3, .11 if not far else .3, .11 if not far else .3, '#ffe9bf', glow=1)
                if not far: W_ = [e + (top - e) * i / 7 - np.array((0, math.sin(i / 7 * math.pi) * L * .02 - .05, 0)) for i in range(8)]; [m.rod(tuple(p), tuple(q), .018, .018, 3, '#5a5f62') for p, q in zip(W_, W_[1:])]
        return m
    return f
for n, L, B, a in (('yb_1', 14, 4.4, dict(decks=1, mast=False, line=RED_)), ('yb_2', 24, 6.2, dict(decks=2)), ('yb_3', 38, 8.2, dict(decks=3, stripe='#c9a45c')), ('yb_4', 38, 8.2, dict(decks=2, col=NAVY, line=RED_)), ('yb_5', 58, 11, dict(decks=4, stripe='#2f5f8a')), ('yb_6', 78, 13.5, dict(decks=4, col='#1f4a44', line='#c9a45c')), ('yb_7', 18, 5, dict(decks=1, stripe=NAVY))):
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
    m = motor(38, 8.2, 2)(far); R = np.random.default_rng(5); y = 38 * .062 + .6 - .2 + 2 * (2.1 + 38 * .006 + .2)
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
def _front(m, far):      # the race's name along the foot of the stand, two old riders beside it
    from . import art
    if not far: board(m, [(art.box(0, 0, 11, .92), '#f7f5f0'), (art.box(0, 0, 11, .06), RED_), (art.affinity.translate(art.words('CRITERIUM DU ROCHER', .50, 'poster', .07)[0], 2.6, .21), RED_), *art.rider(.75, .06, .52, RED_, '#24282c'), *art.rider(1.70, .06, .52, '#1e3354', '#24282c'), *art.rider(9.8, .06, .52, '#e2a63c', '#24282c')], 11, .92, 5.5, 1.22, -.11, step=20)
def stand(back):
  def f(far):
    from . import art
    m = V(400); W = 12
    for i in range(ROWS): y, z = 1.3 + RISE_ * i, STEP * i; m.box(0, y - .1, z + STEP / 2, W, .1, STEP, '#b9c0c4'); m.F(-W / 2, W / 2, y - RISE_, y, z, '#8d969b'); m.box(0, y, z + STEP * .7, W, .30, .3, [WHITE_, WHITE_, RED_][i % 3]) if not far or i % 3 == 2 else None
    y, z = 1.3 + RISE_ * (ROWS - 1), STEP * ROWS; m.quad((-W / 2, 0, z), (W / 2, 0, z), (W / 2, y + 1.1, z), (-W / 2, y + 1.1, z), '#59656b', both=True)
    for i in range(4): x0 = -W / 2 + 3 * i; m.box(x0 + .1, (y + 1.1) / 2 - (y + 1.1) / 2, z + .2, .14, y + 1.2, .14, '#dfe5e8')
    S_ = art.POSTERS[back](3); k = W / 3      # its back, seen from the other street: a great old poster on cloth
    for _, c, ar, t in art.cells(art.flatten(3, art.H, S_, .02 if far else .006), 3, 30):
        if far and ar < .01: continue
        q = [(-W / 2 + u * k, 2.9 + v * 3.55, z + .12) for u, v in t]; a = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]); m.add(q if a > 0 else [q[0], q[2], q[1]], [(0, 0, 1)] * 3, rgb(c), [0, 1, 2])
    m.box(0, 2.75, z + .2, W, .12, .12, '#dfe5e8')
    m.F(-W / 2, W / 2, 0, 1.25, -.06, RED_); m.box(0, 1.25, -.05, W, .9, .06, '#dfe5e8'); m.F(-W / 2 + .4, W / 2 - .4, .35, .9, -.09, WHITE_); _front(m, far)
    for s in (-1, 1): a, b, c = (s * W / 2, 0, 0), (s * W / 2, 0, z), (s * W / 2, y + .8, z); m.quad(a, b, c, (s * W / 2, 1.4, 0), '#aab4b9', both=True)
    return m
  return f
for _n, _b in (('gr_stand', 0), ('gr_standb', 6), ('gr_standc', 2)): thing(_n, 12, 9, 1400)(stand(_b))
@thing('rc_mural', 9, .3, 900)
def mural(far):
    from . import art
    m = V(465); m.box(0, -1.3, .15, 9.4, 6.9, .2, WHITE_); board(m, art.wheel(3.2), 3.2, art.H, 4.3, .5, -.02, k=2.69, step=40); return m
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


def palm_(h, seed, n=26):
    """a date palm: a ringed trunk, feathered leaves that rise, arch and hang, each with its rib and its rows of leaflets"""
    def f(far):
        m = V(seed); R = m.R; G = ['#5b7d3a', '#6b8f42', '#4e7034', '#779a4c']
        if far: m.lathe(0, 0, 0, [(.42, 0), (.27, .8), (.22, h * .55), (.25, h - .5), (.34, h - .1), (.1, h + .2)], 5, '#8f775a')
        else:
            k = int(h / .42); prof = [(.44, 0), (.34, .35)]
            for i in range(1, k): y = i * h / k; r = .27 - .05 * math.sin(math.pi * i / k); prof += [(r + .035, y), (r, y + h / k * .75)]
            m.lathe(0, 0, 0, prof + [(.36, h - .15), (.30, h + .15), (.05, h + .4)], 9, '#8f775a'); [m.box(.33 * math.cos(a), h - .55 + .1 * (i % 3), .33 * math.sin(a), .13, .5, .09, '#a5845c', yaw=-a) for i, a in enumerate(np.linspace(0, 6.0, 9))]; [m.ball(.42 * math.cos(a), h - .55, .42 * math.sin(a), .17, '#c8862c', 6, sy=1.5) for a in (.5, 2.6, 4.6)]
        N_ = n if not far else 11
        for i in range(N_):
            a = i * 2.39996; t_ = i / N_; up = 1.12 - 1.75 * t_; L_ = (3.1 + .7 * R.random()) * (.86 if t_ < .2 else 1); k = 4 if far else 9; w = .66 if far else .58; P = []
            for j in range(k + 1): t = j / k; r = L_ * t * (1 - .16 * t); P.append(np.array((math.cos(a) * r * math.cos(up * .5), h + .15 + math.sin(up) * L_ * t * .72 - (1.55 + .5 * t_) * t * t, math.sin(a) * r * math.cos(up * .5))))
            s = np.array((-math.sin(a), 0, math.cos(a))); col = G[i % 4]
            if far:
                for j in range(k): b0, b1 = (w * math.sin(math.pi * min(1, (q / k) * .9 + .12)) for q in (j, j + 1)); [m.quad(P[j], P[j + 1], P[j + 1] + e * s * b1 - (0, b1 * .55, 0), P[j] + e * s * b0 - (0, b0 * .55, 0), tint(col, .85 + .3 * j / k), both=True) for e in (-1, 1)]
                continue
            for j in range(k):
                d = P[j + 1] - P[j]; d /= np.linalg.norm(d)
                m.quad(P[j] + s * .025, P[j + 1] + s * .02, P[j + 1] - s * .02, P[j] - s * .025, '#a8a860', both=True)
                for q in (0, .5):
                    p = P[j] + (P[j + 1] - P[j]) * q; u = (j + q) / k; b = w * (.35 + math.sin(math.pi * min(1, u * .82 + .16))) * .88
                    if u < .08: continue
                    for e in (-1, 1): tip = p + e * s * b + d * b * .62 - np.array((0, b * (.34 + .5 * u), 0)); m.add([p + d * .10, p - d * .06, tip], [(0, .9, 0) + e * s * .3 + d * .2] * 3, np.array([rgb(tint(col, .72)), rgb(tint(col, .72)), rgb(tint(col, 1.0 + .28 * u))]), [0, 1, 2, 0, 2, 1])
        return m
    return f
thing('tr_palm1', reach=1100)(palm_(8.5, 420)); thing('tr_palm2', reach=1100)(palm_(11.5, 421)); thing('tr_palm3', reach=800)(palm_(5.0, 422))
@thing('tr_pine', reach=1300)
def pine(far):      # an umbrella pine
    m = V(423); m.lathe(0, 0, 0, [(.34, 0), (.24, 3), (.22, 7.5)], 5 if far else 8, '#8a6248'); [m.rod((0, 6.4 + .3 * i, 0), (math.cos(i * 1.3) * 2.6, 9.0, math.sin(i * 1.3) * 2.6), .13, .07, 4, '#8a6248') for i in range(5)] if not far else None
    for i in range(6 if far else 13): a = i * 2.4; r = 3.6 * math.sqrt((i + .3) / (6 if far else 13)); m.ball(math.cos(a) * r, 9.5 + .55 * (1 - r / 3.6), math.sin(a) * r, 1.75, ['#4f6d38', '#5b7a3e', '#456032'][i % 3], 6 if far else 8, sy=.52); far or mound(m, math.cos(a) * r, 9.5 + .55 * (1 - r / 3.6), math.sin(a) * r, 1.72, 30, ('#4f7038', '#5f8240', '#6d9048', '#456032'), sy=.46, long=.20, core=False)
    return m
@thing('gd_bed', reach=420)
def bed(far):
    m = V(424); m.box(0, 0, 0, 5.2, .42, 1.6, STONE); m.box(0, .42, 0, 4.9, .10, 1.3, '#4c6b38')
    if far: [m.box(x, .52, z, .86, .24, .36, RED_ if k != 1 else WHITE_) for k, z in enumerate((-.42, 0, .42)) for x in np.linspace(-1.9, 1.9, 5)]; return m
    for i, x in enumerate(np.linspace(-2.2, 2.2, 10)):
        for k, z in enumerate((-.42, 0, .42)): h = .60 + .10 * (k == 1); mound(m, x + .2 * (k % 2), h, z, .27, 7, sy=.75); flowers(m, x + .2 * (k % 2), h, z, .27, 6, [('#d8303c', '#f7f5f0', '#f0b83a')[k]], .11, sy=.75, low=.1)
    return m
COLS3 = [('#d8303c', '#f7f5f0'), ('#d8547a', '#f3b8c8'), ('#f0b83a', '#d8303c')]
def trough(cols, seed):
    def f(far):      # a trough of flowers hung on a rail
        m = V(seed); m.box(0, 0, 0, 2.4, .26, .30, '#a85a36')
        if far: m.box(0, .26, 0, 2.3, .24, .32, cols[0]); return m
        for i in range(6): x, y = -1.0 + .4 * i, .29 + m.R.uniform(-.02, .04); mound(m, x, y, 0, .23, 11); flowers(m, x, y, 0, .23, 8, cols, .085, low=-.05)
        return m
    return f
for i, c in enumerate(COLS3): thing(f'gd_trough{i}', reach=520, foot=0)(trough(c, 470 + i))
def ribbon(col, seed):
    def f(far):      # 2.4 m of a flower ribbon in a lawn
        m = V(seed)
        if far: m.box(0, 0, 0, 2.42, .32, .8, col); return m
        m.box(0, -.1, 0, 2.42, .2, .8, '#4c5a34')
        for i in range(4):
            for z in (-.2, .2): x = -.9 + .6 * i + .3 * (z > 0) - .15; mound(m, x, .16, z, .30, 7, sy=.7, core=False); flowers(m, x, .16, z, .30, 7, [col, col, '#f7f5f0'], .12, sy=.7, low=.05, lite=True)
        return m
    return f
for i, c in enumerate(('#d8303c', '#f3b8c8', '#f0b83a', '#f7f5f0')): thing(f'gd_ribbon{i}', reach=600)(ribbon(c, 475 + i))
def fall(seed):
    def f(far):      # bougainvillea hanging over a coping: y 0 its top
        m = V(seed); R = m.R; C = ['#d0407c', '#e05a94', '#b8306a']; n = 22; prof = [(1.9, -.1), (1.5, -.8), (.9, -1.6), (.45, -2.3)]
        if far: [m.F(-w, w, y - .85, y, -.2, C[k % 3]) for k, (w, y) in enumerate(prof)]; return m
        for j in range(n): x = R.uniform(-1.9, 1.9); L = 2.7 * R.random() ** 1.5 * (1 - abs(x) / 2.7); p = (x, -L, -.12 - .16 * R.random()); mound(m, *p, .34, 7, sy=.9, core=j % 2 == 0); c = C[(j + seed) % 3]; flowers(m, *p, .34, 9, [c, c, tint(c, 1.15)], .13, low=-.6, lite=True)
        return m
    return f
for i in range(3): thing(f'gd_fall{i}', reach=700)(fall(480 + i))
@thing('gd_fountain', reach=700, glow=[14, '#cfe6ff', .6, 1.4])
def fountain(far):
    m = V(425); n = 14 if far else 32; m.lathe(0, 0, 0, [(6.4, 0), (6.4, .7), (5.8, .7), (5.8, .5)], n, STONE); m.lathe(0, .52, 0, [(5.8, 0), (.05, .02)], n, '#7fb6c4', .12, .8); m.lathe(0, .4, 0, [(.9, 0), (.6, .8), (.4, 1.6), (1.9, 2.1), (1.9, 2.3), (.05, 2.2)], n // 2, STONE)
    return m      # (its water moves: life.py fountainJets)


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
def tourer(col, trim, seed):
    """an open touring car of the nineteen-thirties: long bonnet, swept wings, wire wheels, leather seats; no maker's"""
    def f(far):
        m = V(seed); n = 6 if far else 12; HW = .62
        body = [(-2.15, .52, .30), (-1.9, .86, .40), (-.55, .94, .60), (-.40, .98, HW), (.95, .96, HW), (1.75, .82, .50), (2.15, .56, .30)]      # (z along, the bonnet's height, half its width; the front at -z)
        for (z0, h0, w0), (z1, h1, w1) in zip(body, body[1:]):
            for s in (-1, 1): q = ((s * w0, .38, z0), (s * w1, .38, z1), (s * w1 * .93, h1, z1), (s * w0 * .93, h0, z0)); m.quad(*(q if s < 0 else (q[1], q[0], q[3], q[2])), col, 0, .7)
            if not (z0 >= -.41 and z1 <= .96): m.quad((-w0 * .93, h0, z0), (-w1 * .93, h1, z1), (w1 * .93, h1, z1), (w0 * .93, h0, z0), col, 0, .8)
        m.box(0, .55, .30, HW * 1.8, .08, 1.34, trim); m.box(0, .60, .62, HW * 1.7, .26, .55, trim); m.box(0, .80, .88, HW * 1.7, .34, .16, tint(trim, .9)); m.quad((-.52, .98, -.42), (.52, .98, -.42), (.48, 1.34, -.24), (-.48, 1.34, -.24), '#cfe0e6', 0, .9, both=True)
        m.box(0, .46, -2.17, .46, .42, .08, '#dfe4e7', gloss=.9); [m.ball(s * .42, .78, -1.98, .13, '#fff2d0', 5 if far else 8, .55) for s in (-1, 1)]; m.box(0, .34, -2.34, 1.5, .10, .08, '#dfe4e7', gloss=.9); m.box(0, .36, 2.24, 1.4, .10, .08, '#dfe4e7', gloss=.9)
        for s in (-1, 1):
            for z in (-1.45, 1.42): m.lathe(s * .76 - .09, .36, z, [(.30, 0), (.36, .03), (.36, .15), (.30, .18)], 8 if far else 16, '#24272a', axis=(1, 0, 0)); m.lathe(s * .76 - .10, .36, z, [(.02, 0), (.25, .02), (.25, .18), (.02, .2)], 8 if far else 12, '#dfe4e7', 0, .8, axis=(1, 0, 0))
            W_ = [(-2.12, .50), (-1.86, .78), (-1.45, .86), (-1.02, .72), (-.70, .40), (.62, .36), (.98, .70), (1.42, .86), (1.86, .74), (2.14, .46)]      # (one swept line from wing to wing)
            for (z0, h0), (z1, h1) in zip(W_, W_[1:]): m.quad((s * .56, h0, z0), (s * .56, h1, z1), (s * .92, h1 - .04, z1), (s * .92, h0 - .04, z0), tint(col, .92), 0, .8, both=True)
        return m
    return f
for i, (c, t_) in enumerate((('#8a1f2a', '#d9c4a0'), ('#1f4a3c', '#b8783c'), ('#f0e6d0', '#8a3a2a'), ('#24344f', '#c9a878'), ('#c9ced1', '#7a2a2a'), ('#3a3d42', '#b8783c'))): thing(f'fi_tour{i}', reach=420, foot=1)(tourer(c, t_, 446 + i))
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
POOL_DECK, POOL_W = 1.62, 1.46      # how high the pool's deck and its water stand over the road: over the barrier the rider sees the water
TOWERS = ((-15, 10.0), (-5, 7.0), (14, 8.5))      # the diving towers: along the pool, how high their platforms over the road
@thing('hb_pool', reach=1300, glow=[24, '#9fe0ff', .7, 2.2])
def pool(far):
    """the swimming pool on its raised deck beside the road: a tiled wall, water with lanes, diving towers on its far side, deck chairs and parasols"""
    from . import art
    m = V(463); L_, B_ = 50, 21; D_, W_ = POOL_DECK, POOL_W; X, Z = L_ / 2 + 7, B_ / 2
    for a, b, w, d in ((0, -Z - 3, 2 * X, 6), (0, Z + 4, 2 * X, 8), (L_ / 2 + 3.5, 0, 7, B_), (-L_ / 2 - 3.5, 0, 7, B_)): m.box(a, -.6, b, w, D_ + .6, d, '#ddd0b6')
    m.quad((L_ / 2, W_, -Z), (-L_ / 2, W_, -Z), (-L_ / 2, W_, Z), (L_ / 2, W_, Z), '#2fb4d8', .30, .8)
    for i in range(1, 8): m.box(0, W_ + .01, -Z + B_ * i / 8, L_, .07, .18, ['#f7f5f0', '#c8202c'][i % 2])
    for a, b, w, d in ((0, -Z - .35, L_ + 1.4, .7), (0, Z + .35, L_ + 1.4, .7), (L_ / 2 + .35, 0, .7, B_), (-L_ / 2 - .35, 0, .7, B_)): m.box(a, D_, b, w, .07, d, WHITE_)
    z = -Z - 6.03; S_ = [(art.box(0, 0, 2 * X, 1.5), '#1f7f9c'), *[(art.wave(2 * X, 1.05 - .28 * j, .07, 20), c) for j, c in enumerate(('#2c9fb4', '#55bcc4', '#d9eef0'))], *[s for q in range(14) for s in art.boat(2.4 + 4.5 * q, 1.0, .42, '#f7f5f0', '#c8202c')[:3] if q % 3 == 0]]; board(m, S_, 2 * X, 1.5, X, .08, z, step=20); m.box(0, D_ - .05, z + .1, 2 * X + .3, .14, .5, WHITE_)
    for s in (-1, 1): [m.quad(*((s * (X + .03), y0, -Z - 6), (s * (X + .03), y0, Z + 8), (s * (X + .03), y1, Z + 8), (s * (X + .03), y1, -Z - 6))[::s], c, both=True) for y0, y1, c in ((0, .42, '#d9eef0'), (.42, .74, '#55bcc4'), (.74, 1.06, '#2c9fb4'), (1.06, 1.56, '#1f7f9c'))]
    for x, h in TOWERS:      # a slim white tower with a stair, its platform out over the water
        zz = Z + 2.6
        for s in (-1, 1): m.box(x + s * 1.1, D_, zz + 1.2, .5, h - D_, .5, WHITE_)
        m.box(x, h - .3, zz - 1.9, 2.5, .3, 6.8, WHITE_); m.box(x, h, zz - 1.9, 2.1, .05, 6.7, '#2fa6b8'); [m.box(x + s * 1.2, h + .5 * k, zz - .6, .07, .07, 4.2, RED_) for s in (-1, 1) for k in (1, 2)]
        for i in range(0 if far else int((h - D_) / .42)): m.box(x, D_ + .42 * i, zz + 1.7 + (.55 if i % 2 else 0), 1.7, .07, .5, '#c9d2d6')
        m.box(x, h - 1.4, zz + 1.5, 2.4, .9, .12, RED_)
    if not far:
        for i, x in enumerate(np.linspace(-26, 26, 14)): m.box(x, D_, -Z - 3.6, .75, .35, 1.9, '#f7f5f0'); m.box(x, D_ + .3, -Z - 2.9, .75, .5, .2, ['#2fa6b8', RED_][i % 2]); i % 2 or (m.lathe(x + 1.2, D_, -Z - 3.2, [(.04, 0), (.04, 2.3)], 4, '#d8d8d8'), m.lathe(x + 1.2, D_ + 2.2, -Z - 3.2, [(1.35, 0), (.05, .55)], 10, [RED_, WHITE_][i // 2 % 2]))
    else: [m.lathe(x + 1.2, D_ + 2.2, -Z - 3.2, [(1.35, 0), (.05, .55)], 6, [RED_, WHITE_][i % 2]) for i, x in enumerate(np.linspace(-26, 26, 14)[::2])]
    return m
@thing('hb_mole', reach=1500, glow=[16, '#ffd9a0', .7, 3])
def mole(far):
    """a stone mole that runs out along -z from the quay, 66 m, steps and lamps on it"""
    m = V(464); m.quad((-3.4, -2, 0), (-3.4, -2, -66), (-2.8, 1.9, -66), (-2.8, 1.9, 0), '#c4b698', 0, .05); m.quad((3.4, -2, -66), (3.4, -2, 0), (2.8, 1.9, 0), (2.8, 1.9, -66), '#c4b698', 0, .05); m.quad((2.8, 1.9, 0), (-2.8, 1.9, 0), (-2.8, 1.9, -66), (2.8, 1.9, -66), '#ddd0b4', 0, .16); m.lathe(0, -2, -66, [(5.6, 0), (5.0, 3.9), (4.9, 4.1), (.1, 4.1)], 9 if far else 18, '#d3c5a4')
    for s in (-1, 1): m.box(s * 2.75, 1.9, -33, .45, .34, 66, '#eadfc6')
    for i, z in enumerate(np.arange(-5, -62, -9.5)): m.lathe((-1) ** i * 2.2, 1.9, z, [(.08, 0), (.05, 3.0)], 5, '#2f4a42'); m.lathe((-1) ** i * 2.2, 4.9, z, [(.10, 0), (.24, .15), (.24, .55), (.04, .7)], 6, '#ffe0a8', .95)
    return m



# ---- the fair on the quay
@thing('hb_wheel', reach=5000, glow=[34, '#ffc890', .9, .5])
def wheel(far):
    """the big wheel, its hub at 0: two rims, spokes strung with lamps, twenty round cabins; it turns (life.py)"""
    m = V(490); r = 17.0; n = 20 if not far else 20; C = ['#c8202c', '#f7f5f0', '#e2a63c', '#2f8fa8']; P = lambda a, q, z=0: (q * math.cos(a), q * math.sin(a), z)
    for z in (-1.0, 1.0):
        for i in range(n): a, b = i / n * 6.28319, (i + 1) / n * 6.28319; m.rod(P(a, r, z), P(b, r, z), .11, .11, 4, WHITE_); far or m.rod(P(a, r - 1.7, z), P(b, r - 1.7, z), .06, .06, 4, WHITE_); (i % 2 == 0 or not far) and m.rod(P(a, .8, z * .7), P(a, r, z), .06, .06, 4, WHITE_)
    for i in range(n):
        a = i / n * 6.28319
        for z in (-1.0, 1.0):
            for k in range(3 if far else 8): q = 2.2 + 14.4 * k / (2 if far else 7); m.box(*P(a, q, z + .16 * np.sign(z)), .42 if far else .24, .42 if far else .24, .42 if far else .24, ['#ffd88a', '#ff9a6a', '#ffe9c0', '#8ad8ff'][(i // 2 + k) % 4], glow=1)
        for k in range(2 if not far else 1): b = a + k * .157; [m.box(*P(b, r + .1, z), .45 if far else .28, .45 if far else .28, .24, '#fff0cc', glow=1) for z in (-1.15, 1.15)]
        x, y, _ = P(a + .157, r + .1); c = C[i % 4]; m.ball(x, y, 0, 1.12, c, 7 if far else 12, sy=1); m.lathe(x, y - .22, 0, [(1.13, 0), (1.13, .5)], 7 if far else 12, '#fff0c8', .6); m.rod((x, y, -1.05), (x, y, 1.05), .07, .07, 4, STEEL)
    m.lathe(0, 0, -1.3, [(1.1, 0), (1.1, 2.6)], 12, RED_, 0, .3, axis=(0, 0, 1)); m.lathe(0, 0, -1.36, [(.8, 0), (.01, .01)], 12, '#fff0c8', .8, axis=(0, 0, -1)); return m
@thing('hb_wheelfoot', reach=3000, glow=[18, '#ffd9a4', 1.0, 3])
def wheelfoot(far):
    m = V(491); H = 19.2; m.box(0, 0, 0, 20, .7, 9, '#d8cdb8'); m.box(0, .7, 0, 19, .10, 8, '#a88a60')
    for z in (-2.1, 2.1): [m.rod((s * 8.2, .7, z * 1.7), (0, H, z), .34, .24, 6, WHITE_) for s in (-1, 1)]; m.rod((-4.4, 9.2, z * 1.32), (4.4, 9.2, z * 1.32), .13, .13, 4, WHITE_)
    m.rod((0, H, -2.4), (0, H, 2.4), .34, .34, 8, STEEL); m.box(7.2, .8, -3.2, 2.6, 2.6, 2.0, RED_); m.F(6.1, 8.3, 1.9, 3.0, -4.23, '#ffe0a0', .8); m.box(7.2, 3.4, -3.2, 3.2, .25, 2.7, WHITE_)
    for x in np.linspace(-9.4, 9.4, 11 if not far else 4): m.box(x, .8, -4.2, .06, 1.0, .06, WHITE_); m.ball(x, 1.9, -4.2, .11, '#ffe6b0', 5, 1)
    m.box(0, 1.75, -4.2, 18.8, .06, .06, WHITE_); return m
def horse(m, x, y, z, yaw, c, trim):
    def f():
        m.ball(0, .62, 0, .21, c, 8, sy=.95); m.ball(0, .62, -.26, .19, c, 8); m.ball(0, .63, .26, .20, c, 8); m.rod((0, .70, -.36), (0, 1.12, -.58), .12, .08, 6, c); m.ball(0, 1.14, -.68, .10, c, 7); m.rod((0, 1.14, -.68), (0, 1.02, -.88), .08, .05, 5, c); m.box(0, .82, .02, .30, .06, .34, trim); m.box(0, .95, -.46, .04, .34, .12, trim)
        for dx, dz, k in ((-.10, -.30, -.28), (.10, -.30, -.10), (-.10, .30, .30), (.10, .30, .12)): m.rod((dx, .52, dz), (dx, .28, dz + k * .5), .055, .04, 4, c); m.rod((dx, .28, dz + k * .5), (dx, .04, dz + k), .04, .03, 4, c)
        m.rod((0, .72, .42), (0, .36, .62), .06, .02, 5, trim); m.box(0, -.2, 0, .045, 2.9, .045, '#e2b85a', gloss=.6)
    m.turned(f, x, z, yaw, y)
@thing('hb_carousel', reach=1400, glow=[17, '#ffcf90', 1.1, 2.6])
def carousel(far):
    """a merry-go-round: a striped tent under lamps, twelve horses on brass poles; it turns (life.py)"""
    m = V(492); n = 12; R0 = 4.6; m.lathe(0, 0, 0, [(R0, 0), (R0, .34), (.05, .36)], 20 if not far else 12, '#a5703c'); m.lathe(0, .34, 0, [(1.1, 0), (1.1, 3.1)], 12, '#f3e6c8', .12); [m.box(1.12 * math.cos(a), .9, 1.12 * math.sin(a), .5, 1.6, .06, '#fff0c8', yaw=-a + math.pi / 2, glow=.7) for a in np.linspace(0, 6.283, 7)[:-1]]
    for i in range(24):
        a, b = i / 24 * 6.28319, (i + 1) / 24 * 6.28319; c = RED_ if i % 2 else '#f7f0e0'; p = lambda t, r, y: (r * math.cos(t), y, r * math.sin(t)); m.quad(p(a, R0 + .35, 3.45), p(b, R0 + .35, 3.45), p(b, .1, 5.5), p(a, .1, 5.5), c, both=True); m.quad(p(a, R0 + .35, 2.95), p(b, R0 + .35, 2.95), p(b, R0 + .35, 3.45), p(a, R0 + .35, 3.45), '#e2a63c' if i % 2 else '#1f5a48', both=True); m.ball(*p(a, R0 + .42, 3.2), .10 if not far else .18, '#ffe9b8', 5, 1)
    m.lathe(0, 5.4, 0, [(.22, 0), (.05, .5), (.16, .7), (.01, 1.0)], 8, '#e2b85a')
    for i in range(n):
        a = i / n * 6.28319; r = 3.7 if i % 2 else 2.4; x, z = r * math.cos(a), r * math.sin(a); c = ['#f7f5f0', '#3a3230', '#c98a4a', '#e8dcc8'][i % 4]
        if far: m.ball(x, 1.35, z, .42, c, 5); continue
        horse(m, x, .55 + .28 * math.sin(i * 2.1), z, math.degrees(-a), c, [RED_, '#e2a63c', '#2f8fa8'][i % 3]); i % 3 == 0 and person(m, x, 1.05 + .28 * math.sin(i * 2.1), z, m.R, k=.82, arms=True)
    return m
@thing('gd_band', reach=1100, glow=[15, '#ffd9a4', 1.0, 3])
def band(far):
    """a bandstand of white iron with a copper roof, five players under it"""
    m = V(493); m.lathe(0, 0, 0, [(4.4, 0), (4.4, 1.0), (.05, 1.02)], 8, STONE); m.lathe(0, .98, 0, [(4.55, 0), (4.55, .12)], 8, '#e2d6bd'); m.lathe(0, 4.6, 0, [(4.9, 0), (4.9, .25), (4.2, .6), (2.4, 1.5), (.7, 2.3), (.5, 3.1), (.9, 3.2), (.05, 4.1)], 8, COPPER, 0, .2); m.lathe(0, 4.5, 0, [(4.7, 0), (.05, .02)], 8, '#f3ead8', .25)
    for i in range(8):
        a = (i + .0) / 8 * 6.28319; x, z = 4.1 * math.cos(a), 4.1 * math.sin(a); m.lathe(x, 1.05, z, [(.12, 0), (.07, .3), (.06, 3.2), (.16, 3.5)], 7, WHITE_); m.ball(x * 1.12, 4.45, z * 1.12, .13, '#ffe9b8', 6, 1); b = (i + 1) / 8 * 6.28319; p, q = np.array((x, 0, z)), np.array((4.1 * math.cos(b), 0, 4.1 * math.sin(b)))
        if i != 6: m.rod((*p[:1], 1.95, p[2]), (q[0], 1.95, q[2]), .04, .04, 4, WHITE_); far or [m.box(*(p + (q - p) * k / 9 + (0, 1.05, 0)), .03, .9, .03, WHITE_) for k in range(1, 9)]
    for i in range(5):
        a = -.9 + i * .9; x, z = 2.2 * math.cos(a), 2.2 * math.sin(a); person(m, x, 1.05, z, m.R, col='#c8202c' if i % 2 else '#f7f5f0', trousers='#24282c')
        if i in (0, 2): m.lathe(x * 1.2, 2.2, z * 1.2, [(.04, 0), (.05, .45), (.17, .62)], 8, '#e2b85a', .1, .7, axis=(math.cos(a), .35, math.sin(a)))
        elif i == 1: m.lathe(x * 1.25, 1.35, z * 1.25, [(.42, 0), (.42, .4)], 12, WHITE_, axis=(math.cos(a), 0, math.sin(a)))
        else: m.box(x * 1.18, 2.05, z * 1.18, .22, .5, .12, '#a5583a', yaw=-a)
    return m
def stall(c0, goods, seed):
    def f(far):      # a market stall under a striped cloth
        m = V(seed); [m.box(x, 0, z, .07, 2.3 + (.4 if z > 0 else 0), .07, '#8a6a48') for x in (-1.5, 1.5) for z in (-.8, .8)]; m.box(0, .82, 0, 3.0, .07, 1.5, '#a5825a'); m.F(-1.5, 1.5, .1, .84, -.76, '#f3e6c8')
        for i in range(9): x0, x1 = -1.7 + 3.4 * i / 9, -1.7 + 3.4 * (i + 1) / 9; c = c0 if i % 2 == 0 else '#f7f0e0'; m.quad((x1, 2.25, -1.15), (x0, 2.25, -1.15), (x0, 2.8, .95), (x1, 2.8, .95), c, both=True); m.quad((x1, 2.0, -1.15), (x0, 2.0, -1.15), (x0, 2.25, -1.15), (x1, 2.25, -1.15), tint(c, .92), both=True)
        m.box(0, 2.18, -.2, 1.6, .06, .10, '#fff0cc', glow=.9)
        for i in range(5):
            x = -1.2 + .6 * i; c = goods[i % len(goods)]; m.box(x, .89, -.2, .52, .16, .95, '#c8a060')
            if far: m.box(x, 1.05, -.2, .46, .14, .85, c)
            else: [m.ball(x - .16 + .16 * a, 1.08 + .05 * ((a + b) % 2), -.55 + .17 * b, .085, tint(c, .9 + .2 * m.R.random()), 6) for a in range(3) for b in range(5)]
        person(m, .4, 0, 1.15, m.R, k=1.05); return m
    return f
for i, (c, g) in enumerate((('#c8202c', ('#f0b83a', '#d8502c', '#8fb04a')), ('#2f7f96', ('#d8303c', '#f0c83c', '#7a4a8a')), ('#3f7f4c', ('#e8709a', '#f7f5f0', '#f0b83a')))): thing(f'gd_stall{i}', reach=700, foot=1, glow=[8, '#ffe0b0', .7, 1.6])(stall(c, g, 495 + i))

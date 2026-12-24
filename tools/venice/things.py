"""What stands in the streets and lies on the water: lamps of rose glass, gondolas, painted boats and sails, mooring posts, huts on stilts, laundry, café tables, carnival figures."""
from .forms import *
from .houses import thing, WHITE
ROSE, TEAL, RED = '#ffc4b4', '#2c4a4a', '#b8322a'


def hull(m, L, W, H, sec, far, col, inner='#5a3a26', rim=None, painted=False, n=None, y=0, trim=None):
    """a boat along z, its bow at −z. sec(t) for t 0 (stern) … 1 (bow) → half beam 0–1, sheer (m over y), keel (m over y)"""
    n = n or (8 if far else 18); T = np.linspace(0, 1, n + 1); S = [(z, *sec(t)) for z, t in zip(L / 2 - T * L, T)]
    def side(c, f0, f1, o=0):
        for (z0, b0, s0, k0), (z1, b1, s1, k1) in zip(S, S[1:]):
            for q in (-1, 1): P = lambda z, b, s_, k, f: (q * W / 2 * b * (.52 + .48 * f ** .6) + q * o, y + k + (s_ - k) * f, z); m.quad(P(z0, b0, s0, k0, f0), P(z1, b1, s1, k1, f0), P(z1, b1, s1, k1, f1), P(z0, b0, s0, k0, f1), c, 0, .35, both=True)
    go = lambda: (side(col, 0, .5), side(col, .5, 1)); m.paint(go) if painted else go()
    if trim: side(trim, .80, .93, .015)
    for (z0, b0, s0, k0), (z1, b1, s1, k1) in zip(S, S[1:]):
        for q in (-1, 1): w0, w1 = W / 2 * b0, W / 2 * b1; m.quad((q * w0, y + s0 + .03, z0), (q * w1, y + s1 + .03, z1), (q * max(0, w1 - .1), y + s1 + .03, z1), (q * max(0, w0 - .1), y + s0 + .03, z0), rim or tint(inner, 1.4), both=True)
        d0, d1 = k0 + (s0 - k0) * .45, k1 + (s1 - k1) * .45; m.quad((-W / 2 * b0 * .8, y + d0, z0), (W / 2 * b0 * .8, y + d0, z0), (W / 2 * b1 * .8, y + d1, z1), (-W / 2 * b1 * .8, y + d1, z1), inner, both=True)
def rower(m, x, y, z, far, shirt='#f2efe6', stripe=RED, hat=True, oar=1, leg='#22262b', deg=0, lean=.0, k=1.0, L=4.4):
    """a standing oarsman, his long oar over one side"""
    def f():
        for a in (-.13, .13): m.rod((a, 0, a * 1.6), (a * .7, .92, 0), .085, .105, 5 if far else 7, leg)
        P = [(.17, .88), (.20, 1.05), (.18, 1.2), (.23, 1.42), (.12, 1.56)]
        if far or not stripe: m.lathe(0, 0, 0, P, 7, shirt)
        else:
            q = np.linspace(.88, 1.56, 12); r = np.interp(q, [b for _, b in P], [a for a, _ in P]); [m.lathe(0, 0, 0, [(r[i], q[i]), (r[i + 1], q[i + 1])], 9, stripe if i % 2 else shirt) for i in range(11)]
        m.ball(0, 1.72, 0, .125, '#c98f6a', 6 if far else 9, sy=1.2)
        if hat: m.lathe(0, 1.78, 0, [(.30, 0), (.29, .02), (.135, .03), (.13, .12), (.02, .13)], 7 if far else 14, '#e6cf96'); m.lathe(0, 1.805, 0, [(.14, 0), (.137, .045)], 8, stripe or RED)
        else: m.ball(0, 1.77, .02, .13, '#3a2a20', 7)
        hx = oar * .42; [m.rod((s * .21, 1.40, 0), (hx * .8, 1.16 + .1 * s, -.30 - .12 * s), .055, .045, 5, shirt) for s in (-1, 1)]
        if oar: m.rod((hx * .4, 1.42, .1), (oar * 1.55, -.55, -L * .28), .025, .035, 4, '#c9a26a'); m.quad((oar * 1.42, -.40, -L * .25), (oar * 1.56, -.36, -L * .27), (oar * 1.86, -1.05, -L * .36), (oar * 1.72, -1.09, -L * .34), '#c9a26a', both=True)
    m.turned(f, x, z, deg, y, k)


def gsec(t): b = max(.0, math.sin(math.pi * min(1, max(0, t * .94 + .03))) ** .62); e = abs(t - .46) / .54; return b, .50 + .62 * e ** 3.2, .02 + .52 * e ** 3.4
def gondola(far, man=True, lights=False, felze=False):
    m = V(201); hull(m, 11, 1.45, .6, gsec, far, '#15171a', '#241a16', rim='#2a2d31'); z = -5.5; F = [(-.0, .95), (.05, 1.62), (-.02, 1.75), (-.22, 1.68), (-.30, 1.48), (-.16, 1.36)]      # the toothed iron at the bow
    m.quad((0, .55, z + .5), (0, .95, z - .02), (0, 1.55, z - .10), (0, 1.0, z + .55), '#d9dde0', 0, .9, both=True); m.quad((0, 1.45, z - .10), (0, 1.86, z - .02), (0, 1.80, z - .34), (0, 1.52, z - .40), '#d9dde0', 0, .9, both=True)
    if not far: [m.box(0, .80 + .13 * i, z - .22 + .02 * i, .02, .07, .32, '#d9dde0', gloss=.9) for i in range(6)]
    m.box(0, .32, .9, 1.02, .22, .55, RED); m.box(0, .5, 1.25, 1.05, .62, .12, RED); m.box(0, .32, -.6, .9, .18, .5, '#1a1c20'); m.quad((-.4, .33, -3.2), (.4, .33, -3.2), (.5, .33, 2.4), (-.5, .33, 2.4), '#8a1f24', both=True)
    if not far: [m.lathe(s * .66, .56, 1.5, [(.05, 0), (.07, .1), (.02, .3), (.05, .36)], 6, GOLD, .1, .6) for s in (-1, 1)]; m.lathe(.66, .55, 3.3, [(.05, 0), (.05, .3), (.10, .42), (.04, .62)], 6, WOOD)
    if felze or lights:
        for s in (-1, 1): [m.rod((s * .55, .5, zz), (s * .55, 1.95, zz), .03, .03, 4, GOLD) for zz in (-1.2, 1.4)]
        m.paint(lambda: [m.quad((-.75, 1.9, -1.4), (.75, 1.9, -1.4), (.6, 2.15, .1), (-.6, 2.15, .1), WHITE, .1, both=True), m.quad((-.6, 2.15, .1), (.6, 2.15, .1), (.75, 1.9, 1.6), (-.75, 1.9, 1.6), WHITE, .1, both=True)])
    if lights:      # paper lanterns, bow to stern
        for i in range(7 if not far else 4):
            zz = -4.2 + 8.4 * i / (6 if not far else 3); yy = 2.05 + .35 * (abs(zz) / 4.2) ** 2; m.lathe(0, yy, zz, [(.07, -.2), (.19, -.1), (.21, .05), (.17, .17), (.07, .22)], 6 if far else 10, ['#ffb35a', '#ff8a6a', '#ffd27a'][i % 3], .95)
        [m.rod((0, .9, zz), (0, 2.5, zz), .025, .025, 4, GOLD) for zz in (-4.3, 4.3)]
    if man: rower(m, 0, .62, 3.9, far, deg=0)
    return m
thing('go_gondola', reach=420)(gondola); thing('go_moored', reach=380)(lambda far: gondola(far, False)); thing('go_lights', reach=700, glow=[8, '#ffc07a', .8, 1.5])(lambda far: gondola(far, True, True))
def bsec(t): b = min(1, 1.05 * math.sin(math.pi * min(1, .20 + t * .80)) ** .55) if t < .999 else .02; e = abs(t - .4) / .6; return b, .62 + .55 * max(0, t - .45) ** 1.6 * 2 + .1 * (t < .1), .0 + .55 * max(0, t - .72) * 2.2
@thing('bo_sandolo', reach=420)
def sandolo(far):      # the lagoon's flat-bottomed rowing boat, painted
    m = V(210); hull(m, 6.4, 1.5, .6, bsec, far, WHITE, '#7a5636', painted=True, trim='#f4efe2'); [m.box(0, .42, z, 1.25, .06, .28, '#a9845a') for z in (-1.0, .9, 2.4)]
    if not far: m.rod((.3, .5, -2.4), (.45, .62, 2.6), .03, .03, 5, '#c9a26a'); m.lathe(-.25, .3, 1.6, [(.22, 0), (.26, .12), (.10, .14)], 8, '#c9b48a')
    return m
@thing('bo_topo', reach=520)
def topo(far):      # a fishing boat with a small cabin
    m = V(211); hull(m, 8.6, 2.3, .8, bsec, far, WHITE, '#8a6a48', painted=True, trim='#f0e8d4'); m.box(0, .6, 1.3, 1.5, 1.35, 1.7, '#f4efe2'); m.box(0, 1.95, 1.3, 1.8, .1, 2.0, '#2f5a6a'); m.box(0, 1.25, .42, 1.2, .5, .05, '#33444c', gloss=.6)
    if not far: [m.box(s * .78, 1.25, 1.3, .05, .5, 1.1, '#33444c', gloss=.6) for s in (-1, 1)]; [m.box(-.4 + .8 * (i % 2), .55, -1.2 - .55 * (i // 2), .6, .4, .45, ['#c9743a', '#3f7a8a', '#d9b04a', '#c9743a'][i]) for i in range(4)]; m.lathe(.5, .55, 2.9, [(.35, 0), (.4, .25), (.05, .3)], 8, '#3f6a4a')
    return m
@thing('bo_taxi', reach=520)
def taxi(far):      # a varnished launch
    m = V(212); hull(m, 8.8, 2.2, .8, bsec, far, '#7a3f1e', '#a86a38', trim='#f4efe2'); m.box(0, .75, 1.2, 1.7, 1.0, 2.9, '#8a4a24', gloss=.6); m.box(0, 1.1, 1.2, 1.74, .5, 2.6, '#2e3e46', gloss=.8); m.box(0, 1.75, 1.2, 1.8, .1, 3.0, '#f4efe2'); m.quad((-.75, .85, -.9), (.75, .85, -.9), (.65, 1.4, -.4), (-.65, 1.4, -.4), '#6a8088', 0, .9, both=True); return m


SAILS = [('#d9542f', '#f2c14a', 0), ('#c23b3a', '#f4e8d0', 1), ('#e8a02c', '#7a2f2a', 2), ('#2f7a7a', '#f2c14a', 3), ('#b8452f', '#2f5a8a', 4), ('#f0c860', '#c23b3a', 5)]
def sailboat(col, mark, k):
    """the lagoon's old rig: a tall four-cornered sail on a yard, dyed and painted with a family's sign, and a small jib"""
    def f(far):
        m = V(220 + k); hull(m, 8.0, 2.1, .8, bsec, far, ['#2f4a3a', '#7a2a24', '#23405a', '#efe6d2', '#5a3a26', '#3a5a6a'][k], '#8a6a48', trim='#f0e8d4'); m.rod((0, .4, -.9), (.15, 8.4, -.9), .09, .06, 5, '#a97a48')
        N = 3 if far else 9; A, B_, C, D = [np.array(q, float) for q in ((.15, 1.5, -2.3), (.15, 1.35, 3.5), (.15, 10.6, 2.2), (.15, 5.6, -2.9))]; bel = lambda u, v: 1.15 * math.sin(math.pi * u) * math.sin(math.pi * (.12 + .8 * v)); P = lambda u, v: (A * (1 - u) + B_ * u) * (1 - v) + (D * (1 - u) + C * u) * v + np.array((bel(u, v), 0, 0))
        def sign(u, v):
            if k == 0: return (u - .5) ** 2 + ((v - .55) * 1.6) ** 2 < .055
            if k == 1: return abs(u - .5) < .10 or abs(v - .5) < .07
            if k == 2: return v < .34 or v > .78
            if k == 3: return (int(v * 6) % 2 == 0)
            if k == 4: return u > v * .9
            return (u - .5) ** 2 + ((v - .5) * 1.6) ** 2 < .09 and (u - .5) ** 2 + ((v - .5) * 1.6) ** 2 > .03
        for i in range(N):
            for j in range(N):
                u, v = i / N, j / N; q = [P(u, v), P(u + 1 / N, v), P(u + 1 / N, v + 1 / N), P(u, v + 1 / N)]; c = mark if sign(u + .5 / N, v + .5 / N) else col; c = tint(c, .94 + .1 * m.R.random()); n = np.cross(q[1] - q[0], q[3] - q[0]); n /= np.linalg.norm(n); [m.add(q, [n * s] * 4, rgb(c), [0, 1, 2, 0, 2, 3] if s > 0 else [0, 2, 1, 0, 3, 2], .16) for s in (1, -1)]
        m.rod(D + (0, -.15, -.2), C + (0, .15, .2), .06, .05, 5, '#a97a48'); m.rod(A, B_, .05, .05, 5, '#a97a48'); J = [np.array(q, float) for q in ((0, 1.2, -4.9), (.5, 1.4, -1.6), (.12, 6.6, -1.1))]; n = np.cross(J[1] - J[0], J[2] - J[0]); n /= np.linalg.norm(n); [m.add(J, [n * s] * 3, rgb(mark), [0, 1, 2] if s > 0 else [0, 2, 1], .16) for s in (1, -1)]; m.rod((0, 1.0, -3.6), (0, 1.25, -5.0), .06, .04, 4, '#a97a48')
        rower(m, .2, .45, 2.8, far, shirt=['#f2efe6', '#2f5a8a', '#c23b3a'][k % 3], stripe=None, oar=0); return m
    return f
for i, (a, b, k) in enumerate(SAILS): thing(f'sv_vela{i}', reach=2400)(sailboat(a, b, k))


def parade(col, gold, k):
    """a gilded parade boat of the historic regatta: a carved figure at the bow, a canopy, eight oarsmen in one livery"""
    def f(far):
        m = V(240 + k); L = 15; sec = lambda t: (max(.03, math.sin(math.pi * min(1, .06 + t * .9)) ** .5), .72 + .9 * max(0, abs(t - .5) - .3) * 2.6, .02 + .9 * max(0, abs(t - .5) - .38) * 3); hull(m, L, 2.1, .8, sec, far, col, '#6a4a30', rim=gold, trim=gold)
        m.lathe(0, 1.35, -7.3, [(.42, 0), (.55, .5), (.36, 1.1), (.5, 1.7), (.12, 2.2)], 6 if far else 10, gold, .1, .7); [m.quad((0, 1.7, -7.1), (s * .5, 2.4, -6.2), (s * 1.5, 3.3, -5.3), (0, 2.6, -6.3), gold, .1, .7, both=True) for s in (-1, 1)]; m.lathe(0, 1.4, 7.0, [(.5, 0), (.6, .5), (.3, 1.4), (.45, 2.0), (.05, 2.8)], 6 if far else 10, gold, .1, .7)
        for s in (-1, 1): [m.rod((s * .8, .7, z), (s * .8, 2.7, z), .05, .05, 5, gold) for z in (3.4, 5.6)]
        m.lathe(0, 2.7, 4.5, [(1.5, 0), (1.3, .35), (.7, .8), (.05, 1.2)], 4 if far else 12, col, .06); m.lathe(0, 2.6, 4.5, [(1.55, 0), (1.55, .16)], 4 if far else 12, gold, .1); m.box(0, .8, 4.5, 1.0, .9, .8, RED); m.rod((0, 1.4, 6.6), (0, 4.6, 6.9), .04, .03, 4, gold); m.quad((0, 4.5, 6.9), (0, 3.4, 6.85), (.3, 3.3, 8.8), (.3, 4.4, 9.1), RED, .06, both=True)
        for i in range(8 if not far else 5): z = -4.6 + 7.0 * i / (7 if not far else 4); rower(m, (-1) ** i * .42, .5, z, far, shirt=[WHITE, '#f4e8d0'][k % 2], stripe=col if not far else None, hat=False, oar=(-1) ** i, leg=col, L=5)
        return m
    return f
for i, (c, g) in enumerate((('#1f3f7a', GOLD), (RED, GOLD), ('#2f6a4a', GOLD), ('#6a2f6a', GOLD))): thing(f're_parade{i}', reach=900)(parade(c, g, i))
def racer(col, k):
    def f(far):
        m = V(250 + k); sec = lambda t: (max(.02, math.sin(math.pi * t) ** .55), .42 + .4 * abs(t - .5) ** 3 * 8, .02 + .3 * abs(t - .5) ** 3 * 8); hull(m, 10.5, 1.2, .5, sec, far, col, '#8a6a48', trim=WHITE); rower(m, .1, .3, -2.4, far, shirt=WHITE, stripe=col, hat=False, oar=1, leg=WHITE); rower(m, -.1, .35, 2.9, far, shirt=WHITE, stripe=col, hat=False, oar=-1, leg=WHITE); return m
    return f
for i, c in enumerate(('#e07a2a', '#d94a7a', '#3f8ac0', '#4f9a4a', '#e8c23a', '#8a4aa0')): thing(f're_racer{i}', reach=700)(racer(c, i))


# ---------------------------------------------------------------------------------------------------------------- posts and lamps
@thing('po_palina', reach=420)
def palina(far):      # a striped mooring post before a palace
    m = V(260); H, r = 5.4, .13; n = 6 if far else 12; T = 7; k = 14 if not far else 7
    for j in range(k):
        y0, y1 = -2.4 + (H + 2.0) * j / k, -2.4 + (H + 2.0) * (j + 1) / k
        for i in range(n):
            a, b = i / n * 6.2832, (i + 1) / n * 6.2832; w = (i / n + j / k * T * .5) % 1 < .5; P = lambda t, y: (r * math.cos(t), y, r * math.sin(t)); f = lambda: m.add([P(a, y0), P(b, y0), P(b, y1), P(a, y1)], [(math.cos(a), 0, math.sin(a)), (math.cos(b), 0, math.sin(b))] * 2, rgb(WHITE if w else '#f4efe4'), [0, 2, 1, 0, 3, 2]); m.paint(f) if w else f()
    m.lathe(0, H - .42, 0, [(.13, 0), (.19, .08), (.12, .16), (.17, .32), (.02, .5)], 8, GOLD, .1, .6); return m
@thing('po_bricola', reach=900)
def bricola(far):      # three oak trunks bound together, a channel's mark
    m = V(261)
    for i in range(3): a = i * 2.094 + .4; c, s = math.cos(a), math.sin(a); m.lathe(c * .52, -3, s * .52, [(.23, 0, '#4a3f2e'), (.22, 3.2, '#4d5238'), (.22, 3.5, '#6b5440'), (.20, 5.9, '#8a7058'), (.05, 6.15, '#a08a70')], 5 if far else 8, WOOD, axis=(-c * .10, 1, -s * .10))
    m.lathe(0, 2.1, 0, [(.60, 0), (.60, .28)], 6 if far else 12, '#3a3632'); m.box(.45, 1.7, .2, .3, .22, .06, '#e8dcc0'); return m
@thing('po_light', reach=1200, glow=[10, '#ffd8a0', .9, 4])
def lightpost(far): m = bricola(far); m.rod((0, 2.6, 0), (0, 4.6, 0), .05, .05, 5, IRON); m.lathe(0, 4.6, 0, [(.1, 0), (.24, .08), (.28, .5), (.1, .7)], 6 if far else 10, '#ffd8a0', .95); m.lathe(0, 5.28, 0, [(.32, 0), (.05, .22)], 8, IRON); return m
@thing('po_pole', reach=260)
def pole(far): m = V(262); m.lathe(0, -2.4, 0, [(.12, 0, '#4d5238'), (.11, 2.2, '#5a5038'), (.10, 3.5, '#8a7058'), (.03, 3.6)], 5 if far else 7, WOOD); return m


@thing('la_lamp', reach=520, foot=.5, glow=[15, '#ffcfae', 1.0, 3.6])
def lamp(far):      # an iron post, three lanterns of rose glass
    m = V(270); n = 6 if far else 12; m.lathe(0, 0, 0, [(.42, 0), (.42, .22), (.30, .3), (.28, .75), (.16, .95), (.10, 1.2), (.075, 3.0), (.12, 3.08), (.07, 3.2), (.06, 3.75)], n, TEAL, 0, .4)
    def lan(x, y, k=1): m.lathe(x, y, 0, [(.10 * k, 0), (.19 * k, .06), (.25 * k, .48 * k)], 4 if far else 8, ROSE, .98); m.lathe(x, y + .48 * k, 0, [(.29 * k, 0), (.20 * k, .12 * k), (.05, .2 * k), (.03, .34 * k)], 6 if far else 8, TEAL, 0, .4)
    lan(0, 3.75, 1.15)
    for s in (-1, 1): m.rod((0, 2.9, 0), (s * .55, 3.02, 0), .035, .03, 5, TEAL); m.rod((s * .55, 3.02, 0), (s * .62, 3.2, 0), .03, .03, 5, TEAL); lan(s * .62, 3.2); not far and m.ring(s * .28, 2.76, 0, .16, .018, 10, 4, TEAL) if False else None
    return m
@thing('la_cause', reach=620, foot=.4, glow=[16, '#ffd9a8', 1.0, 4.4])
def causelamp(far):      # the causeway's own: a taller post with two arms
    m = V(271); n = 6 if far else 10; m.lathe(0, 0, 0, [(.34, 0), (.34, .3), (.2, .42), (.09, .9), (.07, 4.6), (.12, 4.7), (.02, 5.2)], n, TEAL, 0, .4)
    for s in (-1, 1): m.rod((0, 4.3, 0), (s * .9, 4.62, 0), .035, .03, 5, TEAL); m.lathe(s * .9, 4.05, 0, [(.08, 0), (.20, .1), (.24, .42), (.12, .55)], n, '#ffe2b4', .98); m.lathe(s * .9, 4.58, 0, [(.27, 0), (.04, .16)], n, TEAL)
    return m


# ---------------------------------------------------------------------------------------------------------------- the lagoon
def hut(k):
    def f(far):
        m = V(280 + k); W, D = (6.2, 4.8) if k == 0 else (5.0, 4.4); H = 2.7; [m.rod((x, -3.2, z), (x, 2.4, z), .14, .13, 5 if far else 7, '#5a4a38') for x in np.linspace(-W / 2, W / 2, 3) for z in (0, D)]; m.box(0, 2.3, D / 2 - .7, W + 1.6, .16, D + 2.6, '#8a7058'); m.paint(lambda: m.box(0, 2.45, D / 2, W, H, D, WHITE)); not far and [m.box(x, 2.45, -.03, .05, H, .05, '#c9bfae') for x in np.arange(-W / 2, W / 2 + .1, .42)]
        for s in (-1, 1): a, b = D / 2 + 1.0, H + 2.45; m.quad((-(W / 2 + .4), b - .1, D / 2 + s * a), (W / 2 + .4, b - .1, D / 2 + s * a), (W / 2 + .4, b + 1.5, D / 2), (-(W / 2 + .4), b + 1.5, D / 2), '#a5654a' if k == 0 else '#7a7468', both=True)
        [m.add([(s * W / 2, H + 2.45, 0), (s * W / 2, H + 2.45, D), (s * W / 2, H + 3.8, D / 2)], [(s, 0, 0)] * 3, rgb('#e8dcc8'), [0, 1, 2, 0, 2, 1]) for s in (-1, 1)]; m.F(-.55, .55, 2.5, 4.5, -.06, '#4a6a6a'); [m.F(x - .45, x + .45, 3.2, 4.2, -.07, '#ffdca4', .55) for x in (-1.9, 1.9)]
        [m.rod((x, 2.4, -1.9), (x, 3.4, -1.9), .05, .05, 4, WOOD) for x in np.linspace(-W / 2 - .6, W / 2 + .6, 6)]; m.box(0, 3.36, -1.9, W + 1.3, .07, .08, WOOD); [m.box(W / 2 + .5, 2.2 - .38 * i, -1.2 - .1 * i, .6, .06, .2, WOOD) for i in range(7)]
        # the great square net on its long poles
        P = np.array((-W / 2 - 6.2, 4.6, -5.6)); s = 4.6; T = np.array((-W / 2, 7.2, -1.6)); m.rod((-W / 2, 2.4, -1.4), T, .11, .09, 5, WOOD); m.rod(T, P + (0, 3.2, 0), .10, .06, 5, WOOD); C = [P + np.array((a * s, 0, b * s)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for c in C: m.rod(P + (0, 3.2, 0), c, .05, .035, 4, WOOD)
        N = 4 if far else 10; g = lambda u, v: (C[0] * (1 - u) + C[1] * u) * (1 - v) + (C[3] * (1 - u) + C[2] * u) * v - np.array((0, 2.0 * math.sin(math.pi * u) * math.sin(math.pi * v), 0))
        for i in range(N + 1):
            for j in range(N):
                for a, b in ((g(i / N, j / N), g(i / N, (j + 1) / N)), (g(j / N, i / N), g((j + 1) / N, i / N))): d = np.array((.03, .02, .03)); m.quad(a - d, b - d, b + d, a + d, '#d8c8a0', .05, both=True)
        return m
    return f
thing('lg_hut0', reach=1300)(hut(0)); thing('lg_hut1', reach=1300)(hut(1))
@thing('lg_nets', reach=420)
def nets(far):      # nets hung to dry between stakes
    m = V(284); [m.rod((x, -1.5, 0), (x + .05, 2.6, 0), .06, .05, 5, WOOD) for x in np.arange(-6, 6.1, 2.4)]
    for i in range(5):
        x0 = -6 + 2.4 * i; c = ['#7a4a3a', '#3f6a6a', '#a8783a'][i % 3]
        for k in range(4): a, b = k / 4, (k + 1) / 4; sg = lambda t: 2.4 - .7 * math.sin(math.pi * t); m.quad((x0 + 2.4 * a, .35 + .3 * a, .02), (x0 + 2.4 * b, .35 + .3 * b, .02), (x0 + 2.4 * b, sg(b), 0), (x0 + 2.4 * a, sg(a), 0), tint(c, .9 + .1 * (k % 2)), .02, both=True)
    return m
def reed(k):
    def f(far):
        m = V(286 + k); R = m.R
        for i in range(16 if far else 46): a, r = R.uniform(0, 6.28), 1.6 * R.random() ** .5; x, z = r * math.cos(a), r * math.sin(a); h = R.uniform(1.2, 2.3); w = .05 if not far else .1; dx, dz = R.normal(size=2) * .25; c = ['#9aa05a', '#b8a868', '#7f8f4a', '#c9b47a'][R.integers(4)]; m.quad((x - w, -.6, z), (x + w, -.6, z), (x + dx + w * .3, h, z + dz), (x + dx - w * .3, h, z + dz), c, .03, both=True)
        return m
    return f
thing('lg_reed0', reach=420)(reed(0)); thing('lg_reed1', reach=420)(reed(1))
@thing('lg_flamingo', reach=420)
def flamingo(far):
    m = V(289); c = '#f0a0a0'; [m.rod((s * .06, -.4, 0), (s * .05, .95, 0), .02, .025, 4, '#e07a80') for s in (-1, 1)]; m.lathe(0, 1.2, .38, [(.02, 0), (.17, .16), (.24, .42), (.19, .68), (.05, .86)], 6 if far else 9, c, axis=(0, .15, -1))
    P = [(0, 1.32, -.42), (0, 1.6, -.66), (0, 1.9, -.58), (0, 2.12, -.62), (0, 2.12, -.80)]; [m.rod(a, b, .055, .05, 5, c) for a, b in zip(P, P[1:])]; m.ball(0, 2.1, -.82, .08, c, 6); m.rod((0, 2.08, -.88), (0, 1.94, -1.02), .035, .02, 4, '#2a2422'); m.quad((-.18, 1.3, .3), (.18, 1.3, .3), (.05, 1.24, .62), (-.05, 1.24, .62), '#d9505a', both=True); return m


# ---------------------------------------------------------------------------------------------------------------- the streets
CLOTH = ['#f4f1ea', '#e8505a', '#4f8ac0', '#f2c14a', '#f4f1ea', '#5a9a6a', '#e88a9a', '#f4f1ea', '#8a6ab0', '#e07a3a']
def laundry(W, k, prop=False):
    """a line of washing across a lane or before a house, W m long, along x at its own height 0"""
    def f(far):
        m = V(300 + k); sag = lambda x: -.35 * (1 - (2 * x / W) ** 2); x = -W / 2 + .5; i = k; X = np.linspace(-W / 2, W / 2, 9); [m.quad((a, sag(a) - .012, 0), (b, sag(b) - .012, 0), (b, sag(b) + .012, 0), (a, sag(a) + .012, 0), '#e8e4da', both=True) for a, b in zip(X, X[1:])]
        while x < W / 2 - .7:
            w, h, c = [(1.5, 1.7), (.55, .75), (.7, .9), (.9, 1.2), (.5, .6), (.65, 1.1)][i % 6] + (CLOTH[(i * 7 + k) % 10],); y = sag(x + w / 2); s = .10 * math.sin(i * 2.3)
            if i % 6 == 2 and not far: m.quad((x + .15, y - h, s), (x + w - .15, y - h, s), (x + w - .15, y, 0), (x + .15, y, 0), c, .03, both=True); [m.quad((x + e, y - .42, s * .3), (x + e + .2, y - .36, s * .3), (x + e + .2, y, 0), (x + e, y, 0), c, .03, both=True) for e in (-.05, w - .15)]
            elif i % 6 == 5 and not far: [m.quad((x + e, y - h, s), (x + e + .26, y - h, s), (x + e + .30, y, 0), (x + e, y, 0), c, .03, both=True) for e in (0, .32)]
            else: m.quad((x, y - h, s), (x + w, y - h, s * .6), (x + w, y, 0), (x, y, 0), c, .03, both=True)
            x += w + .16; i += 1
        if prop: m.rod((0, sag(0) - 4.6, .05), (0, sag(0) + .05, 0), .03, .03, 4, WOOD)
        return m
    return f
for k, W in enumerate((7.0, 9.5, 12.0, 15.5)): thing(f'wa_line{k}', reach=420)(laundry(W, k))
@thing('st_cafe', reach=300, foot=.3)
def cafe(far):      # two tables under a cream umbrella
    m = V(310); m.lathe(0, 0, 0, [(.3, 0), (.3, .08), (.03, .1), (.03, 2.5)], 6, WOOD); m.paint(lambda: ([m.add([(1.8 * math.cos(a), 2.12, 1.8 * math.sin(a)), (1.8 * math.cos(b), 2.12, 1.8 * math.sin(b)), (0, 2.78, 0)], [(math.cos((a + b) / 2) * .35 * q, .94 * q, math.sin((a + b) / 2) * .35 * q)] * 3, rgb(WHITE if q > 0 else '#cfc8ba'), [0, 2, 1] if q > 0 else [0, 1, 2]) for a, b in [(i * .7854, i * .7854 + .7854) for i in range(8)] for q in (1, -1)], [m.quad((1.8 * math.cos(a), 1.92, 1.8 * math.sin(a)), (1.8 * math.cos(b), 1.92, 1.8 * math.sin(b)), (1.8 * math.cos(b), 2.12, 1.8 * math.sin(b)), (1.8 * math.cos(a), 2.12, 1.8 * math.sin(a)), '#efe9dc', both=True) for a, b in [(i * .7854, i * .7854 + .7854) for i in range(8)]]))
    for x in (-1.15, 1.15):
        m.lathe(x, 0, 0, [(.22, 0), (.04, .06), (.04, .72), (.38, .74), (.38, .77), (.01, .78)], 6 if far else 12, '#e8e2d4')
        if not far: m.lathe(x + .1, .78, .05, [(.04, 0), (.05, .12)], 6, '#e8902a', .2); m.lathe(x - .12, .78, -.05, [(.05, 0), (.04, .1)], 6, WHITE)
        for s in (-1, 1): m.box(x, .42, s * .72, .42, .05, .42, '#8a5a34'); m.box(x, .47, s * .92, .42, .45, .05, '#8a5a34'); [m.rod((x + a, 0, s * .72 + b), (x + a, .43, s * .72 + b), .02, .02, 4, '#6a4428') for a in (-.18, .18) for b in (-.18, .18)]
    return m
@thing('st_pozzo', reach=300, foot=.8)
def pozzo(far): m = V(311); m.lathe(0, 0, 0, [(1.35, 0), (1.35, .2), (1.0, .21), (.86, .3), (.80, .95), (.98, 1.15), (.98, 1.28)], 8 if far else 16, ISTRIA2); m.lathe(0, 1.28, 0, [(.98, 0), (.7, .01), (.68, .05), (.01, .16)], 8 if far else 16, '#3f5a50', 0, .3); return m
@thing('st_oleander', reach=300, foot=.8)
def oleander(far):
    m = V(312); m.lathe(0, 0, 0, [(.32, 0), (.45, .1), (.5, .58), (.44, .6)], 8, BRICK); R = m.R
    for i in range(9 if far else 24): a, y = R.uniform(0, 6.28), R.uniform(.9, 2.3); r = .62 * math.sin((y - .6) / 1.9 * math.pi * .9) + .1; m.ball(r * math.cos(a), y, r * math.sin(a), .36 if far else .27, tint('#4f7040', .8 + .4 * R.random()), 5)
    for i in range(6 if far else 26): a, y = R.uniform(0, 6.28), R.uniform(1.1, 2.5); r = .85 * math.sin((y - .6) / 2.05 * math.pi * .9) + .12; m.ball(r * math.cos(a), y, r * math.sin(a), .11, ['#f08aa0', '#f4c0cc', '#f8f0ee'][R.integers(3)], 4)
    return m
@thing('st_pots', reach=200, foot=.5)
def pots(far):
    m = V(313); R = m.R
    for x in (-.8, -.25, .3, .85): h = R.uniform(.25, .42); m.lathe(x, 0, 0, [(.14, 0), (.2, h), (.17, h + .02)], 7, tint(BRICK, .9 + .2 * R.random())); c = ['#e0405a', '#f07a90', '#f2c14a', '#f4f0ee'][R.integers(4)]; [m.ball(x + R.uniform(-.13, .13), h + R.uniform(.1, .38), R.uniform(-.12, .12), .12, c if j > 2 else '#527a3c', 5) for j in range(3 if far else 8)]
    return m
@thing('st_market', reach=320, foot=.6)
def market(far):      # a fruit stall under a striped roof
    m = V(314); [m.rod((x, 0, z), (x, 2.5, z), .035, .035, 4, WOOD) for x in (-1.5, 1.5) for z in (-.7, .7)]; m.box(0, .3, 0, 3.0, .55, 1.4, '#7a5a3c'); C = ['#e8903a', '#d8403a', '#8ab04a', '#f2d04a', '#7a3a6a', '#e8b0a0']
    for i in range(6):
        x = -1.25 + .5 * i; m.box(x, .86, 0, .46, .12, 1.3, '#a98458'); [m.ball(x + R1, 1.0, z, .09, C[i], 4 if far else 6) for z in np.linspace(-.5, .5, 3 if far else 6) for R1 in (-.12, .1)]
    k = 8
    for i in range(k): x0, x1 = -1.8 + 3.6 * i / k, -1.8 + 3.6 * (i + 1) / k; c = WHITE if i % 2 else '#f4efe2'; f = lambda: (m.quad((x1, 2.3, -1.2), (x0, 2.3, -1.2), (x0, 2.8, 0), (x1, 2.8, 0), c, .03, both=True), m.quad((x0, 2.3, 1.2), (x1, 2.3, 1.2), (x1, 2.8, 0), (x0, 2.8, 0), c, .03, both=True)); m.paint(f) if i % 2 else f()
    return m
@thing('st_masks', reach=320, foot=.6, glow=[6, '#ffd8a0', .5, 2])
def masks(far):      # a stand of carnival masks, feathers and gold
    m = V(315); m.box(0, 0, .1, 2.6, 2.7, .2, '#5a2430'); m.box(0, 2.7, .1, 2.9, .2, .5, GOLD, glow=.15); C = ['#f8f4ea', GOLD, '#b8322a', '#2f5a9a', '#f0e0b0', '#5a2f6a', '#f8f4ea', '#2f7a6a']
    for i in range(12):
        x, y = -1.0 + .66 * (i % 4), .75 + .75 * (i // 4); c = C[i % 8]; m.lathe(x, y, -.02, [(.21, 0), (.17, .08), (.05, .13)], 6 if far else 12, c, .22, .4, axis=(0, 0, -1)); 
        if far: continue
        [m.lathe(x + s * .08, y + .04, -.12, [(.04, 0), (.03, .02)], 6, '#1a1618', axis=(0, 0, -1)) for s in (-1, 1)]
        if i % 3 == 0: [m.quad((x + .05 * j, y + .16, -.04), (x + .05 * j + .04, y + .16, -.04), (x + .13 * j + .06, y + .48, -.05), (x + .13 * j - .02, y + .48, -.05), C[(i + j + 3) % 8], .15, both=True) for j in (-2, -1, 0, 1, 2)]
        if i % 3 == 1: m.rod((x, y - .02, -.12), (x, y - .16, -.42), .05, .015, 5, c)
    return m
def mask(k):
    """a carnival figure: cloak or wide gown, a white mask, a hat"""
    def f(far):
        m = V(330 + k); n = 8 if far else 18; G = [('#7a1f2e', GOLD), ('#1c1e26', '#f4f0e6'), ('#2f4f8a', '#e8e0f0'), ('#b8862e', '#7a2430'), ('#3a6a5a', GOLD), ('#6a3f7a', '#f0d0e0')][k]; a, b = G; gown = k in (0, 2, 3, 5)
        if gown: m.lathe(0, 0, 0, [(.92, 0, a), (.95, .08, b), (.90, .12, a), (.74, .5, a), (.42, .92, a), (.17, 1.10, a), (.19, 1.3, b), (.24, 1.44, a), (.1, 1.54, a)], n, a, .03, .2); [m.lathe(0, y, 0, [(r, 0), (r + .03, .05), (r - .02, .1)], n, b, .05, .3) for y, r in ((.34, .82), (.62, .66))]
        else: m.lathe(0, 0, 0, [(.50, 0), (.46, .3), (.36, .95), (.34, 1.25), (.27, 1.44), (.1, 1.55)], n, a, .02, .2); m.quad((-.09, .1, -.48), (.09, .1, -.48), (.07, 1.45, -.27), (-.07, 1.45, -.27), b, .05, both=True)
        m.lathe(0, 1.47, 0, [(.26, 0), (.30, .06), (.12, .12)], n, b, .05); m.ball(0, 1.70, 0, .135, '#2a2026' if k % 2 else '#f0e8dc', 8 if far else 12, sy=1.2); m.ball(0, 1.695, -.045, .122, '#fbf7ee', 8 if far else 14, .08, .4, sy=1.32); not far and ([m.poly([(s * .048 + .026 * math.cos(t), 1.722 + .012 * math.sin(t)) for t in np.linspace(0, 6.283, 9)[:-1]], -.166, '#141014') for s in (-1, 1)], [m.quad((s * .02, 1.748, -.163), (s * .085, 1.752, -.150), (s * .085, 1.760, -.148), (s * .02, 1.756, -.161), b, .1, both=True) for s in (-1, 1)], m.rod((0, 1.715, -.165), (0, 1.672, -.186), .010, .016, 5, '#f4efe4'), m.poly([(.026 * math.cos(t), 1.632 + .010 * math.sin(t)) for t in np.linspace(0, 6.283, 9)[:-1]], -.160, '#b8322a'))
        if k in (1, 4): m.lathe(0, 1.79, .01, [(.13, 0), (.33, .0), (.34, .03), (.155, .05), (.145, .19), (.01, .21)], 8 if far else 18, '#16171c', .02, .3); m.lathe(0, 1.845, .01, [(.158, 0), (.152, .05)], 8 if far else 18, b, .05); m.rod((0, 1.69, -.14), (0, 1.60, -.42), .045, .012, 5, '#fbf7ee') if k == 4 else None
        else:      # feathers and a tall powdered head
            m.lathe(0, 1.78, .03, [(.155, 0), (.17, .08), (.12, .17), (.02, .2)], n, ['#5a3020', '', '#e8e0f0', '#f4e4c0', '', '#3a2020'][k] or b)
            if k == 3:      # a gilded sun round the face
                for j in range(7 if far else 13): t = -.35 + j / (6 if far else 12) * 3.84; c, s = math.cos(t), math.sin(t); r1 = .44 if j % 2 else .36; m.add([(.17 * c - .035 * s, 1.72 + .17 * s + .035 * c, -.02), (.17 * c + .035 * s, 1.72 + .17 * s - .035 * c, -.02), (r1 * c, 1.72 + r1 * s, -.01)], [(0, 0, -1)] * 3, rgb(GOLD), [0, 1, 2, 0, 2, 1], .2, .6)
            else: m.lathe(0, 1.90, .02, [(.44, 0), (.42, .035), (.20, .03), (.18, .15), (.02, .17)], n, a, .03, .2); m.lathe(0, 1.93, .02, [(.21, 0), (.20, .05)], n, b, .06); [m.quad((.16, 1.95, .02), (.16, 2.02, .02), (-.18 - .10 * j, 2.16 + .05 * j, .16 + .05 * j), (-.20 - .10 * j, 2.02 + .03 * j, .18 + .05 * j), b, .08, both=True) for j in (0, 1, 2)]
        for s in (-1, 1): m.rod((s * .22, 1.38, 0), (s * .44, 1.05, -.16), .075, .06, 5 if far else 7, a); m.rod((s * .44, 1.05, -.16), (s * .38, 1.12, -.36), .05, .035, 5, b)
        if k in (0, 5) and not far: P = [(.38 + .30 * math.cos(t), 1.16 + .30 * math.sin(t), -.40) for t in np.linspace(.3, 2.8, 7)]; [m.add([(.38, 1.14, -.40), p, q], [(0, 0, -1)] * 3, rgb(b), [0, 1, 2, 0, 2, 1], .08) for p, q in zip(P, P[1:])]
        return m
    return f
for k in range(6): thing(f'ma_figure{k}', reach=260, foot=.7)(mask(k))
@thing('fi_lacemaker', reach=260, foot=.6)
def lacemaker(far):      # an old woman on a straw chair at her door, the lace pillow in her lap
    m = V(350); n = 8 if far else 14; m.box(0, .42, .1, .5, .05, .5, '#c9a25a'); m.box(0, .47, .33, .5, .55, .05, '#8a5a34'); [m.rod((a, 0, b), (a, .43, b), .025, .025, 4, '#8a5a34') for a in (-.22, .22) for b in (-.12, .32)]
    m.lathe(0, .04, -.32, [(.34, 0), (.36, .2), (.30, .46)], n, '#3f4f6a', axis=(0, 1, .1)); m.box(0, .44, -.12, .52, .16, .5, '#3f4f6a'); m.lathe(0, .5, .12, [(.24, 0), (.22, .25), (.25, .52), (.09, .66)], n, '#8a3a4a'); m.ball(0, 1.32, .06, .14, '#d8a582', n); m.ball(0, 1.38, .12, .15, '#e8e4de', n); m.ball(0, 1.46, .24, .08, '#e8e4de', 6)
    m.lathe(-.27, .72, -.22, [(.13, 0), (.16, .1), (.16, .44), (.13, .54)], n, '#5a8a9a', axis=(1, 0, 0)); m.poly([(.2 * math.cos(t), .86 + .1 * math.sin(t)) for t in np.linspace(0, 6.283, 9)[:-1]], -.39, '#ffffff', .1); [m.rod((s * .24, 1.05, .1), (s * .14, .84, -.26), .06, .045, 6, '#8a3a4a') for s in (-1, 1)]; m.quad((-.3, .60, -.42), (.3, .60, -.42), (.34, .2, -.52), (-.34, .2, -.52), '#ffffff', .06, both=True)
    m.lathe(.7, 0, 0, [(.2, 0), (.26, .28), (.24, .3)], n, '#c9a25a'); not far and [m.ball(.7 + e, .33, .05 * e, .08, c, 6) for e, c in ((-.1, '#ffffff'), (.06, '#e88a9a'), (.12, '#ffffff'))]; return m
@thing('gl_furnace', 11, 9, 700, 0, [14, '#ff9a4a', 1.4, 2])
def furnace(far):
    """the glassworks with its doors thrown open: the furnace white and orange inside, a man turning a glowing gather, shelves of coloured glass"""
    m = V(360); W, D, H = 11, 9, 7.4; B = '#a8553c'; [m.box(x, 0, D / 2, w, H, D, B) for x, w in ((-4.6, 1.8), (4.6, 1.8))]; m.box(0, 5.0, .3, 7.4, H - 5.0, .6, B); m.box(0, 0, D - .2, W, H, .4, B); m.F(-3.7, 3.7, 0, 5, D - .5, '#7a3a24', .34); m.box(0, 5.0, D / 2, 7.4, .2, D, '#5a3020', glow=.12); [m.quad((s * 3.7, 0, 0), (s * 3.7, 0, D), (s * 3.7, 5, D), (s * 3.7, 5, 0), '#9a4a30', .32, both=True) for s in (-1, 1)]; m.quad((-3.7, .02, D), (3.7, .02, D), (3.7, .02, -.5), (-3.7, .02, -.5), '#8a5a40', .2, both=True)
    A = outline('r', 0, 0, 3.4, 7.4, 6 if far else 14); m.band(A, outline('r', 0, 0, 3.4, 7.4, 6 if far else 14, .5), -.12, ISTRIA) if False else m.box(0, 5.0, -.1, 8.0, .4, .3, ISTRIA)
    m.lathe(0, 0, 5.6, [(2.0, 0), (2.0, 1.2), (1.7, 2.4), (.9, 3.3), (.6, 3.4), (.5, 5)], 8 if far else 18, '#c08a68', .22); m.poly(outline('r', 0, 1.0, 1.6, 1.3, 8), 3.62, '#fff2c0', 1); m.poly(outline('r', 0, .9, 1.6, 1.7, 8), 3.64, '#ff8a2a', 1)
    rower(m, -1.1, 0, 1.6, far, shirt='#e8e0d0', stripe=None, hat=False, oar=0, leg='#3a4a5a', deg=-60); m.rod((-.9, 1.2, 1.4), (.7, 1.0, .9), .03, .03, 5, IRON); m.ball(.85, .98, .85, .26, '#ffb03a', 8 if far else 14, 1)
    C = ['#3fa0c0', '#e0508a', '#f2b03a', '#5ab06a', '#8a5ac0', '#e8603a', '#7ad0d8']
    for y in (1.0, 1.9, 2.8):
        for s in (-1, 1):
            m.box(s * 3.35, y, 1.9, .5, .06, 3.0, WOOD)
            for i in range(3 if far else 7): z = .6 + i * (.43 if not far else 1.0); h = .3 + .3 * m.R.random(); m.lathe(s * 3.35, y + .06, z, [(.07, 0), (.13, h * .4), (.05, h * .75), (.09, h)], 5 if far else 8, C[m.R.integers(7)], .6, .6)
    for i in range(5): m.lathe(-3 + 1.5 * i, 4.3, .5, [(.02, .6), (.2, .3), (.26, .1), (.08, -.1)], 6 if far else 10, C[i], .8, .6)
    m.box(0, H, D / 2, W + .6, .3, D + .6, ISTRIA2); roof(m, W, D, H + .3, far, 1.7, .2); m.lathe(2.6, H, 6, [(.8, 0), (.65, 5.2), (.8, 5.6)], 8, B); return m
@thing('gl_lighthouse', 8, 8, 4500, 0, [30, '#fff0d0', .6, 20])
def lighthouse(far): m = V(361); n = 10 if far else 26; m.lathe(0, -1, 0, [(4.4, 0), (4.4, 3.4), (3.2, 3.6), (2.5, 29), (3.5, 29.6), (3.5, 30.4)], n, MARBLE); m.lathe(0, 13, 0, [(2.98, 0), (2.88, 3.4)], n, '#3a3f44'); m.lathe(0, 29.4, 0, [(1.6, 0), (1.6, 2.6)], n, '#ffedc4', .8, .5); m.lathe(0, 32, 0, [(1.9, 0), (1.6, .8), (.2, 1.7), (.05, 3)], n, '#3f6a5a'); return m
@thing('ba_gonfalon', reach=700)
def gonfalon(far):      # a tall pole with a long crimson banner, gold at its foot
    m = V(370); m.lathe(0, 0, 0, [(1.0, 0), (1.0, .4), (.7, .5), (.62, 1.4), (.72, 1.6), (.2, 1.8)], 6 if far else 12, '#8a6a3a', 0, .5); m.rod((0, 1.6, 0), (0, 17, 0), .14, .07, 6, RED); m.ball(0, 17.2, 0, .3, GOLD, 8, .2); N = 4 if far else 10
    for i in range(N):
        a, b = i / N, (i + 1) / N; w = lambda t: .35 * math.sin(t * 5.2) * t; f = lambda t, y: (.1 + 4.6 * t, y - .35 * t, w(t)); m.quad(f(a, 10.4), f(b, 10.4), f(b, 16.4), f(a, 16.4), RED, .06, both=True); m.quad(tuple(np.array(f(a, 10.4)) + (0, 0, .02)), tuple(np.array(f(b, 10.4)) + (0, 0, .02)), tuple(np.array(f(b, 11.0)) + (0, 0, .02)), tuple(np.array(f(a, 11.0)) + (0, 0, .02)), GOLD, .1, both=True); m.quad(tuple(np.array(f(a, 10.4)) - (0, 0, .02)), tuple(np.array(f(b, 10.4)) - (0, 0, .02)), tuple(np.array(f(b, 11.0)) - (0, 0, .02)), tuple(np.array(f(a, 11.0)) - (0, 0, .02)), GOLD, .1, both=True)
    m.turned(lambda: lion(m, 0, 0, 0, .9), 2.6, -.12, 0, 12.6); m.turned(lambda: lion(m, 0, 0, 0, .9), 2.2, .3, 180, 12.6); return m
from .sights import lion      # noqa: E402
@thing('st_bench', reach=200, foot=.6)
def bench(far): m = V(371); [m.box(x, 0, 0, .3, .42, .5, ISTRIA2) for x in (-.8, .8)]; m.box(0, .42, 0, 2.2, .12, .56, ISTRIA); return m
@thing('st_crates', reach=200, foot=.7)
def crates(far): m = V(372); [m.box(x, y, z, .8, .42, .5, c) for x, y, z, c in ((-.5, 0, 0, '#c9743a'), (.4, 0, .1, '#3f7a8a'), (-.1, .42, .05, '#d9b04a'))]; m.lathe(1.2, 0, .1, [(.4, 0), (.42, .2), (.15, .24)], 8, '#3f6a4a'); m.ball(1.2, .3, .1, .13, '#e8803a', 6); return m


# ---- the garden island: vines in rows, a flowering edge, the monks' cloister
@thing('gd_vine', reach=300)
def vine(far):      # ten metres of a row, along x: posts, wire, leaves in the first gold of the year, dark grapes
    m = V(380); R = m.R; [m.rod((x, 0, 0), (x, 1.75, 0), .05, .045, 4, '#7a6248') for x in (-5, 0, 5)]
    if far: m.lathe(-5, 1.25, 0, [(.1, 0)] + [(.42 + .12 * (i % 2), 1 + 2 * i, ['#6f8a3a', '#8a9a40', '#5a7a34'][i % 3]) for i in range(5)] + [(.1, 10)], 5, '#6f8a3a', axis=(1, 0, 0)); return m
    for i in range(20): x = -5 + 10 * (i + .5) / 20; m.ball(x, 1.12 + .3 * R.random(), R.uniform(-.1, .1), R.uniform(.42, .56), ['#6f8a3a', '#8a9a40', '#5a7a34', '#a89a3a'][R.integers(4)], 5, sy=.9)
    if not far: [m.ball(R.uniform(-4.8, 4.8), R.uniform(.62, .95), s * .3, .1, '#4a2a5a', 4, sy=1.6) for s in (-1, 1) for _ in range(5)]; [m.rod((x, 0, 0), (x + .08, .8, 0), .045, .035, 4, '#5a4632') for x in np.arange(-4.4, 5, 1.1)]
    return m
@thing('gd_bed', reach=300)
def bed(far):      # six metres of lavender and roses along the pavement
    m = V(381); R = m.R; n = 8 if far else 26
    for i in range(n): x = -3 + 6 * (i + .5) / n; m.ball(x, .22, R.uniform(-.22, .22), .42 if far else .30, tint('#66804a', .85 + .3 * R.random()), 5)
    for i in range(n * (1 if far else 4)): x, z = R.uniform(-3, 3), R.uniform(-.42, .42); m.ball(x, .52 + .2 * R.random(), z, .16 if far else .085, ['#8a6ac0', '#a58ad8', '#7a5ab4', '#f09ab0', '#f6e6ea'][R.integers(5)], 4)
    return m
@thing('gd_convento', 46, 34, 1800)
def convento(far):      # the cloister: a long arcade of white stone, a plain rose church front in its middle, a tower behind
    m = V(382); W, D, H = 46, 30, 6.2; n = 11; p = W / n; ro = '#d99a80'; m.box(0, -.5, D / 2 + 2, W, H + .5, D - 4, ro)
    for i in range(n):
        x = -W / 2 + (i + .5) * p
        if abs(x) < 5: continue
        k = 4 if far else 8; A = outline('r', x, 0, 2.6, p * .74, k); T = [(x - p / 2, 0)] + [(x - p / 2 + p * j / (len(A) - 3), 4.7) for j in range(len(A) - 2)] + [(x + p / 2, 0)]; m.band(A, T, 0, ISTRIA, 0); m.poly(A, 2.0, '#8a6a58', .06); [m.quad((*a, 2.0), (*a, 0), (*b, 0), (*b, 2.0), '#e4d2bc', both=True) for a, b in zip(A, A[1:])]; far or m.lathe(x - p / 2, 0, -.1, [(.3, 0), (.24, .25), (.22, 2.5), (.34, 2.8)], 7, MARBLE)
    m.F(-W / 2, W / 2, 4.7, H, 0, ro); m.box(0, 4.6, -.1, W, .3, .4, ISTRIA); m.quad((W / 2 + .4, H - .1, -.6), (-W / 2 - .4, H - .1, -.6), (-W / 2 - .4, H + 2.6, 7), (W / 2 + .4, H + 2.6, 7), TILE, both=True); m.quad((W / 2 + .4, H + 2.6, 7), (-W / 2 - .4, H + 2.6, 7), (-W / 2 - .4, H - .1, 14), (W / 2 + .4, H - .1, 14), TILE, both=True)
    C = 9.6; h = 12.4; m.box(0, 0, 14, C, h, 29, '#e6b8a0'); m.box(0, h, -.3, C + .7, .6, 1.0, ISTRIA); a = C / 2 + .4; m.add([(-a, h + .6, -.6), (a, h + .6, -.6), (0, h + 4, -.6)], [(0, 0, -1)] * 3, rgb('#f0dccc'), [0, 2, 1]); [m.quad((q * a, h + .6, -.8), (0, h + 4.3, -.8), (0, h + 4.3, 28), (q * a, h + .6, 28), TILE, both=True) for q in (-1, 1)]
    [m.box(x, 0, -.7, .8, h, .5, ISTRIA) for x in (-4.4, 4.4)]; m.turned(lambda: (door(m, 0, 2.2, 4.4, far, col='#5a4030'), m.poly([(1.1 * math.cos(t), 8.6 + 1.1 * math.sin(t)) for t in np.linspace(0, 6.283, 17)[:-1]], -.12, '#4a555c', .1, .4)), z=-.55)
    m.box(9.5, 0, 19, 4.6, 23, 4.6, '#cf8a70'); [m.box(9.5 + x, 17.4, 19 + z, 1.5 if x == 0 else .1, 3.6, .1 if x == 0 else 1.5, '#3a3230') for x, z in ((0, -2.32), (0, 2.32), (-2.32, 0), (2.32, 0))]; m.box(9.5, 22.4, 19, 5.4, .7, 5.4, ISTRIA); m.lathe(9.5, 23.1, 19, [(3.3, 0, TILE), (.12, 6.4, TILE), (.05, 8.4, GOLD)], 4 if far else 8, TILE); return m

@thing('ba_arrivo', reach=700)
def arrivo(far):      # the finish: two tall striped masts, a slim crimson cloth between them high over the road, a gold lion on it
    from .sights import lion; m = V(383); H, X = 13.2, 7.6
    for s in (-1, 1):
        for i in range(11): m.lathe(s * X, i * 1.2, 0, [(.17, 0), (.17, 1.2)], 6 if far else 12, '#9a2430' if i % 2 else '#f4efe2')
        m.lathe(s * X, 0, 0, [(.7, 0), (.7, .25), (.4, .5), (.34, .9), (.2, 1.0)], 8 if far else 14, ISTRIA); m.ball(s * X, H + .25, 0, .36, GOLD, 8, .1, .5)
    n = 6 if far else 20; Y = lambda x: H - .5 - .7 * (1 - (x / X) ** 2)
    for i in range(n):
        a, c = -X + 2 * X * i / n, -X + 2 * X * (i + 1) / n
        for z, f in ((-.03, 1), (.03, -1)): p, q = (c, a)[::f]; m.quad((p, Y(p) - 1.5, z), (q, Y(q) - 1.5, z), (q, Y(q), z), (p, Y(p), z), '#9a2430', .06); m.quad((p, Y(p) - 1.62, z * 1.4), (q, Y(q) - 1.62, z * 1.4), (q, Y(q) - 1.36, z * 1.4), (p, Y(p) - 1.36, z * 1.4), GOLD, .1, .4)
    lion(m, 0, H - 2.55, -.12, .42)
    return m
@thing('ba_line', reach=300)
def line_(far):      # the chequered line on the stones
    m = V(384); [m.quad((-3.4 + .4 * (i + 1), 0, .4 * j), (-3.4 + .4 * i, 0, .4 * j), (-3.4 + .4 * i, 0, .4 * j + .4), (-3.4 + .4 * (i + 1), 0, .4 * j + .4), '#f4efe2' if (i + j) % 2 else '#1c1c20', both=True) for i in range(17) for j in (0, 1)]; return m

@thing('gd_sun', reach=300)
def sunrow(far):      # ten metres of sunflowers
    m = V(385); R = m.R; n = 9 if far else 22
    if far: m.lathe(-5, .7, 0, [(.1, 0), (.42, 1), (.42, 9), (.1, 10)], 5, '#5a7a34', axis=(1, 0, 0))
    for i in range(n):
        x = -5 + 10 * (i + .5) / n; z = R.uniform(-.18, .18); y = R.uniform(1.35, 1.75); k = .30 if far else .22
        if not far: m.rod((x, 0, z), (x, y, z), .03, .025, 4, '#5a7a34'); [m.quad((x, .5 + .4 * j, z), (x + s * .34, .66 + .4 * j, z - .1), (x + s * .5, .5 + .4 * j, z), (x + s * .3, .42 + .4 * j, z + .1), '#4f7a30', both=True) for j, s in ((0, 1), (1, -1))]
        m.poly([(x + k * math.cos(t), y + k * math.sin(t)) for t in np.linspace(0, 6.283, 7 if far else 11)[:-1]], z - .08, '#f2b81e', .04); m.poly([(x + k * .45 * math.cos(t), y + k * .45 * math.sin(t)) for t in np.linspace(0, 6.283, 7)[:-1]], z - .11, '#5a3418')
        m.quad((x - k, y - k, z - .05), (x + k, y - k, z - .05), (x + k, y + k, z - .05), (x - k, y + k, z - .05), '#6f8a3a') if not far else None
    return m
@thing('gd_pergola', reach=700)
def pergola(far):      # one bay of a vine pergola over the road, twelve metres of it along z
    m = V(386); R = m.R; X, H = 5.6, 5.0
    for s in (-1, 1):
        for z in (-6, 0): m.lathe(s * X, 0, z, [(.34, 0), (.34, .3), (.24, .4), (.22, H - .3), (.32, H - .1), (.32, H)], 6 if far else 12, '#e9dcc6')
        m.box(s * X, H, 0, .2, .24, 12.1, '#7a5a3c')
    for z in np.arange(-6, 6, 2.0 if not far else 4.0): m.box(0, H + .24, z, 2 * X + 1.6, .16, .14, '#8a6846')
    n = 60 if far else 210
    for i in range(n):
        x, z = R.uniform(-X - .6, X + .6), R.uniform(-6, 6); e = abs(x) / X; m.ball(x, H + .44 + R.uniform(-.06, .16) - max(0, e - .9) * 3, z, (.62 if far else .40) * R.uniform(.8, 1.15), ['#6f8a3a', '#8a9a40', '#5a7a34', '#a8a03e'][R.integers(4)], 5, sy=.45)
    if not far:
        for i in range(34): x, z = R.uniform(-X + .4, X - .4), R.uniform(-6, 6); m.lathe(x, H - .42, z, [(.02, 0), (.10, .2), (.13, .44), (.04, .56)], 5, ['#4a2a5a', '#5a2f6a', '#7a3a5a'][R.integers(3)])
        for s in (-1, 1):
            for z in (-6, 0): [m.ball(s * X + R.uniform(-.3, .3), .3 + .5 * j, z + R.uniform(-.3, .3), R.uniform(.22, .34), '#64803c', 5) for j in range(9)]
    return m
@thing('gd_cart', reach=260, foot=.7)
def cart(far):      # the harvest: a hand cart full of grapes, baskets beside it
    m = V(387); m.box(0, .55, 0, 1.3, .5, 2.0, '#8a5a34'); [m.lathe(s * .74, .45, .2, [(.45, 0), (.45, .08)], 8 if far else 16, '#5a3c26', axis=(1, 0, 0)) for s in (-1, 1)]; [m.ball(m.R.uniform(-.45, .45), 1.1 + .12 * m.R.random(), m.R.uniform(-.8, .8), .2, ['#4a2a5a', '#7a3a5a', '#8a9a40'][m.R.integers(3)], 6) for _ in range(8 if far else 26)]; [m.rod((s * .4, .7, -1.0), (s * .4, .9, -2.1), .04, .04, 4, '#6a4a30') for s in (-1, 1)]
    for x, z in ((1.5, -.5), (1.7, .5), (-1.5, .6)): m.lathe(x, 0, z, [(.24, 0), (.34, .4), (.30, .42)], 8, '#b08a4a'); m.ball(x, .42, z, .27, '#5a2f6a', 7, sy=.5)
    return m

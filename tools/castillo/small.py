"""[castillo treatment, 24 Dec 2026] The small things of the road: silver trunks the old fires left lying, a pair of huemules, the woodpecker on its snag, stones of the pass."""
import math
import numpy as np
from silverton.kit import rgb
SILVER, SILVER_D, CHAR = '#b9b4aa', '#8f897e', '#4a4541'


def tube(m, a, b, r0, r1, col, n=8):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / (np.linalg.norm(b - a) + 1e-9); s = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); t = np.cross(d, s)
    m.solid(lambda u, v: tuple(a + (b - a) * v + (s * math.cos(u * math.tau) + t * math.sin(u * math.tau)) * (r0 + (r1 - r0) * v)), n, 4, col, .05)
def limb(m, P, r, col, n=9):
    """A bent branch through the points P, its thickness r along it: one closed skin, no joints to be seen."""
    P = np.array(P, float); q = np.linspace(0, 1, len(P)); at = lambda v: np.array([np.interp(v, q, P[:, k]) for k in range(3)]); rr = lambda v: float(np.interp(v, np.linspace(0, 1, len(r)), r))
    def f(u, v): c = at(v); d = at(min(1, v + .02)) - at(max(0, v - .02)); d /= np.linalg.norm(d) + 1e-9; s = np.cross(d, (.13, .21, .97)); s /= np.linalg.norm(s); t = np.cross(d, s); a = u * math.tau; k = rr(v) * (1 + .10 * math.sin(a * 3 + v * 6)); return tuple(c + (s * math.cos(a) + t * math.sin(a)) * k)
    m.solid(f, n, 4 * len(P), col, .07, seed=len(P))
def blob(m, x, y, z, a, b, c, col, nu=12, nv=8, yaw=0., var=.04, seed=0, lump=0.):
    ca, sa = math.cos(yaw), math.sin(yaw)
    def f(u, v): t, q = v * math.pi, u * math.tau; k = 1 + lump * (math.sin(q * 3 + seed) * math.sin(t * 2 + seed) + .6 * math.sin(q * 5 + seed * 2 + t * 4)); e = max(.03, min(math.pi - .03, t)); p, r = a * math.sin(e) * math.cos(q) * k, c * math.sin(e) * math.sin(q) * k; return (x + p * ca + r * sa, y - b * math.cos(t) * k, z - p * sa + r * ca)
    m.solid(f, nu, nv, col, var, seed)


def log(seed, L):
    """A silver trunk lying where it fell: its root plate at one end, a few broken boughs."""
    def f(m):
        R = np.random.default_rng(seed); P = [(-L / 2, .55, 0), (-L / 4, .42, .12), (0, .34, -.05), (L / 4, .30, .16), (L / 2, .38, .02)]; limb(m, P, [.40, .33, .28, .21, .09], SILVER, 10)
        for k in range((7, 5, 3)[m.l]): a = k * .9 + .3; l = R.uniform(.55, 1.05); limb(m, [(-L / 2 + .05, .55, 0), (-L / 2 - .22, .55 + .5 * l * math.sin(a), .5 * l * math.cos(a)), (-L / 2 - .10, .55 + l * math.sin(a), l * math.cos(a))], [.20, .12, .03], SILVER_D, 6)
        for k in range((5, 3, 2)[m.l]): x = -L * .2 + L * .15 * k; s = (-1) ** k; h = R.uniform(.7, 1.5); limb(m, [(x, .36, 0), (x + .35, .36 + h * .45, s * h * .4), (x + .95, .36 + h * .8, s * h * .62)], [.11, .07, .02], SILVER, 6)
    return f


def deer(m, x, z, yaw, buck, head):
    """A huemul: low, thick-set, a coarse grey-brown coat, large ears; the buck with short forked antlers. head: 1 up and watching, 0 down in the grass."""
    COAT, D, PALE, NOSE = '#94795a', '#75593c', '#cdb999', '#231c18'; c, s = math.cos(yaw), math.sin(yaw); w = lambda p: (x + p[0] * c + p[2] * s, p[1], z - p[0] * s + p[2] * c); T = lambda a, b, r0, r1, col, n=8: tube(m, w(a), w(b), r0, r1, col, n); B = lambda px, py, pz, a, b, q, col, t=0., nu=12, nv=8: blob(m, *w((px, py, pz)), a, b, q, col, nu, nv, yaw + t)
    B(0, .92, 0, .60, .27, .23, COAT, 0, 16, 10); B(-.46, .95, 0, .27, .28, .23, COAT); B(.42, .94, 0, .27, .29, .21, COAT); B(-.72, .98, 0, .07, .11, .07, PALE)
    for px in (-.50, .44):
        for q in (-1, 1): o = .05 * q * (1 if px > 0 else -1); T((px, .82, q * .12), (px + o - .03, .42, q * .12), .10, .05, COAT); T((px + o - .03, .44, q * .12), (px + o, .03, q * .12), .045, .034, D); B(px + o + .02, .04, q * .12, .06, .05, .045, NOSE, 0, 8, 6)
    nk = [(.55, 1.05, 0), (.74, 1.30, 0), (.86, 1.50, 0)] if head else [(.58, .98, 0), (.86, .74, 0), (1.04, .42, 0)]; limb(m, [w(p) for p in nk], [.19, .135, .11], COAT, 10); hx, hy, _ = nk[-1]; dx, dy = (.26, -.05) if head else (.13, -.24)
    limb(m, [w((hx - .05, hy + .02, 0)), w((hx + dx * .5, hy + dy * .5 + .02, 0)), w((hx + dx, hy + dy, 0))], [.115, .10, .05], COAT, 10); B(hx + dx, hy + dy, 0, .05, .045, .045, NOSE, 0, 8, 6)
    for q in (-1, 1):
        limb(m, [w((hx - .03, hy + .08, q * .07)), w((hx - .08, hy + .19, q * .17)), w((hx - .10, hy + .30, q * .22))], [.035, .055, .01], PALE, 6); B(hx + dx * .35, hy + dy * .35 + .055, q * .085, .02, .02, .014, NOSE, 0, 6, 5)
        if buck: limb(m, [w((hx - .02, hy + .10, q * .045)), w((hx - .06, hy + .27, q * .09)), w((hx - .14, hy + .44, q * .12))], [.022, .017, .006], '#b3a083', 5); limb(m, [w((hx - .05, hy + .22, q * .08)), w((hx + .05, hy + .33, q * .10)), w((hx + .09, hy + .41, q * .11))], [.015, .011, .004], '#b3a083', 5)
def huemules(m): deer(m, 0, 0, .25, 1, 1); deer(m, 1.9, 1.3, 2.5, 0, 0)


def snag(m):
    """A dead lenga left standing, silver, its crown broken off, and on it the black woodpecker with the red head, a third over its size so that it is seen."""
    limb(m, [(0, -.6, 0), (.06, .5, 0), (-.02, 1.6, .04), (.10, 2.9, .05), (.34, 4.2, 0), (.30, 5.4, .10), (.62, 6.6, .06)], [.40, .28, .215, .185, .15, .11, .05], '#a29b8f', 12)
    for k in range(5): a = k * 1.26 + .4; limb(m, [(0, .25, 0), (.32 * math.cos(a), .05, .32 * math.sin(a)), (.62 * math.cos(a), -.35, .62 * math.sin(a))], [.17, .12, .05], SILVER_D, 6)
    for y, a, l in ((3.3, .4, 2.0), (3.9, 3.4, 2.3), (4.5, 1.9, 1.7), (5.0, 5.0, 1.6), (5.5, 2.9, 1.3), (5.9, .3, 1.1)): limb(m, [(.26, y, 0), (.26 + l * .45 * math.cos(a), y + .22, l * .45 * math.sin(a)), (.26 + l * .8 * math.cos(a + .2), y + .75, l * .8 * math.sin(a + .2)), (.26 + l * math.cos(a), y + 1.5, l * math.sin(a))], [.10, .07, .045, .012], '#a29b8f', 6)
    for y in (2.35, 2.75, 1.9): blob(m, .05, y - .75, -.185, .075, .12, .018, CHAR, 8, 6)      # (its holes)
    K, RD = '#17171b', '#c8251c'; limb(m, [(.05, 2.50, -.27), (.07, 2.80, -.29), (.08, 3.06, -.29)], [.07, .135, .085], K, 10); blob(m, .08, 3.15, -.30, .10, .11, .12, RD, 12, 8); limb(m, [(.08, 3.22, -.32), (.08, 3.36, -.38), (.08, 3.40, -.46)], [.06, .04, .008], RD, 6); limb(m, [(.08, 3.15, -.22), (.10, 3.13, -.10)], [.028, .012], '#8f897e', 6); limb(m, [(.05, 2.55, -.27), (.04, 2.22, -.21)], [.06, .03], K, 6)
    for q in (-1, 1): blob(m, .08 + q * .085, 3.17, -.33, .018, .02, .018, '#f2ead0', 6, 5); blob(m, .07 + q * .10, 2.72, -.33, .03, .12, .05, '#efece4' if q > 0 else K, 8, 6)


def stones(seed, n):
    """Broken blocks half sunk in the pass, sharp-edged, lichen on their backs."""
    def f(m):
        R = np.random.default_rng(seed)
        for k in range((n, max(3, n * 2 // 3), max(2, n // 2))[m.l]):
            a, d, w = R.uniform(0, 6.28), R.uniform(0, 1) ** .7 * n * .34, R.uniform(.35, 1.15) * (1.5 if k == 0 else 1); x, z = d * math.cos(a), d * math.sin(a); t = R.uniform(0, 3); h = w * R.uniform(.55, .95); c = rgb(('#77736c', '#6a665f', '#84807a')[k % 3]); lean = R.uniform(-.25, .25, 2); L = [(w * (.62 + .42 * R.uniform()) * math.cos(t + q * math.tau / 7), w * (.55 + .4 * R.uniform()) * math.sin(t + q * math.tau / 7)) for q in range(7)]
            foot = [(x + p * 1.12, -.6, z + r * 1.12) for p, r in L]; top = [(x + p * .72 + lean[0] * h, h * (.62 + .30 * R.uniform()), z + r * .72 + lean[1] * h) for p, r in L]; mid = (x + lean[0] * h, h * .92, z + lean[1] * h)
            for q in range(7): b = (q + 1) % 7; m.quad(foot[q], top[q], top[b], foot[b], c * R.uniform(.78, 1.05), both=True); m.quad(top[q], mid, mid, top[b], c * R.uniform(1.0, 1.2), both=True)
    return f


def chimney(m):
    """All that the great fires left of a settler's house: a stone chimney with its hearth, charred posts, a few beams."""
    R = np.random.default_rng(6); y, k, u = -.45, 0, (1, 1.5, 2.4)[m.l]; m.box(0, -.5, .06, .62, 6.0, .55, '#5f5a53')
    while y < 5.6:      # (field stones, course on course, no two alike)
        w = 1.85 - 1.0 * min(1, max(0, (y - 1.4) / 1.5)); h = R.uniform(.30, .42) * u; q = max(2, round(w / (.44 * u))); k += 1
        for i in range(q):
            x = -w / 2 + w * (i + .5) / q
            for z in (-.30, .34):
                if z < 0 and abs(x) < .42 and y < 1.0: continue
                blob(m, x + R.uniform(-.03, .03), y + h / 2, z, w / q * .74, h * .78, .40, ('#8a837a', '#756e66', '#9a9287', '#7f7567')[(i + k * 3) % 4], 7, 5, R.uniform(-.1, .1), .05, i + k, .05)
        y += h
    m.box(0, .10, -.50, .95, .95, .14, '#231f1d'); m.box(0, 1.05, -.52, 1.35, .22, .30, '#6d5f50')
    for x, z, h, lean in ((-3.1, -2.4, 2.2, .1), (-3.2, 2.2, 1.3, -.15), (2.9, -2.5, .9, .2), (3.0, 2.3, 2.7, -.08), (0, -2.6, .6, 0)): limb(m, [(x, -.5, z), (x + lean * h * .5, h * .5, z), (x + lean * h, h, z + .1)], [.15, .13, .07], CHAR, 7)
    for a, b in (((-3.1, .22, -2.0), (1.0, .30, -3.2)), ((-1.2, .25, 2.3), (2.9, 1.0, 1.2)), ((-3.6, .2, .4), (-1.3, .32, 2.6))): limb(m, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .05, (a[2] + b[2]) / 2), b], [.14, .13, .10], CHAR if a[0] < -3.3 else SILVER_D, 7)
    for k in range((9, 5, 3)[m.l]): a = k * 2.4; blob(m, 1.7 * math.cos(a) + .3, .05, 1.5 * math.sin(a), .30, .2, .25, '#857e74', 7, 5, a, .1, k, .12)
def sawmill(m):
    """A settler's sawmill: an open tin roof on poles, a log on the bench, boards stacked to dry with sticks between."""
    for x in (-3.6, 0, 3.6):
        for z in (-2.0, 2.0): m.box(x, -.5, z, .22, (3.1 if z < 0 else 3.6) + .5, .22, '#7a6a55')
    m.roof(-4.3, 4.3, -2.8, 2.8, 3.05, 3.75, '#a9583e'); m.box(0, .62, 0, 6.2, .16, .9, '#8f7a5c'); [m.box(x, -.4, 0, .16, 1.05, .8, '#7a6a55') for x in (-2.6, 0, 2.6)]
    limb(m, [(-2.4, 1.10, 0), (0, 1.12, .02), (2.5, 1.09, 0)], [.36, .33, .30], '#8d7a62', 11); m.box(.4, .78, -.38, .05, .95, .05, '#6e7378')
    for s, (x0, z0) in enumerate(((-6.6, .2), (6.7, -.6))):
        for k in range((7, 4, 2)[m.l]): q = 7 / (7, 4, 2)[m.l]; m.box(x0, -.1 + k * .24 * q, z0, 2.5, .15 * q, 3.9, ('#c9a878', '#b8966a', '#d2b487')[(k + s) % 3])
    for k in range((8, 5, 3)[m.l]): a = k * .7; limb(m, [(-3 + k * .8, .25 + .42 * (k % 2), 4.3), (-3 + k * .8, .27 + .42 * (k % 2), 6.6), (-3 + k * .8, .25 + .42 * (k % 2), 8.6)], [.27, .25, .22], ('#85745f', '#75654f')[k % 2], 8)
    blob(m, 2.6, .1, -3.6, 1.5, .75, 1.2, '#d0ac74', 12, 6, .3, .06, 2, .06)
def windsock(m):
    """A windsock at the pass, stretched out stiff: red and white, on a pole stayed with wire."""
    tube(m, (0, -.6, 0), (0, 5.6, 0), .07, .05, '#d8d5cc', 8); P = [(0, 5.4, 0), (.7, 5.42, 0), (1.5, 5.34, .04), (2.3, 5.20, -.03), (3.0, 5.00, .03)]; r = [.38, .35, .30, .25, .20]
    for k in range(4): limb(m, [P[k], tuple((np.array(P[k]) + P[k + 1]) / 2), P[k + 1]], [r[k], (r[k] + r[k + 1]) / 2, r[k + 1]], ('#d2341f', '#f1ede2')[k % 2], 12)
    for a in (.4, 2.5, 4.6): tube(m, (0, 3.9, 0), (1.7 * math.cos(a), -.1, 1.7 * math.sin(a)), .012, .012, '#8d9094', 4)
def snowpoles(m):
    """Two tall poles that show the ploughs the road's edge, banded red and yellow, a little out of true from the wind."""
    for x, l in ((-6, .10), (6, .06)):
        for k in range(6): a, b = k * .48, (k + 1) * .48; tube(m, (x + l * a, a - (.5 if k == 0 else 0), 0), (x + l * b, b, 0), .055, .055, ('#d23a22', '#f0c52e')[k % 2], 7)


def church(m):
    """The village's church: weathered boards, a steep iron roof, a square tower over the door with a small spire, tall windows, steps and a swept path with a low fence."""
    W_, T_, R_, G_ = '#e4dcc8', '#8a5a3c', '#8c3b2c', '#39464f'; m.box(0, -.8, 4.2, 7.4, 1.15, 12.4, '#8b857b'); m.box(0, .35, 4.2, 7, 4.0, 12, W_); n = 14
    for s in (-1, 1):
        for i in range(n): a, b = -2.2 + 12.8 * i / n, -2.2 + 12.8 * (i + 1) / n; m.quad((s * 4.1, 4.15, a), (0, 7.9, a), (0, 7.9, b), (s * 4.1, 4.15, b), rgb(R_) * (.90 + .14 * (i % 2)), both=True)
    for z in (-1.8, 10.2): m.quad((-3.5, 4.35, z), (0, 7.55, z), (0, 7.55, z), (3.5, 4.35, z), W_, both=True)
    for s in (-1, 1):
        if m.l < 2: [m.box(s * 3.51, .35, -1.5 + k * .75, .05, 4.0, .07, '#cfc6b0') for k in range(16)]      # (battens over the joints of the boards)
        for z in (.6, 3.2, 5.8, 8.4): m.box(s * 3.52, 1.55, z, .10, 1.9, .95, T_); m.box(s * 3.55, 1.65, z, .10, 1.7, .72, G_); m.box(s * 3.58, 2.45, z, .08, .07, .72, T_); m.box(s * 3.58, 1.65, z, .08, 1.7, .06, T_)
    m.box(0, -.8, -2.6, 3.0, 9.4, 3.0, W_); m.box(0, 8.45, -2.6, 3.4, .22, 3.4, T_); Q = ((-1.75, -1.75), (1.75, -1.75), (1.75, 1.75), (-1.75, 1.75))
    for a in range(4): p, q = Q[a], Q[(a + 1) % 4]; m.quad((p[0], 8.67, p[1] - 2.6), (0, 12.6, -2.6), (0, 12.6, -2.6), (q[0], 8.67, q[1] - 2.6), rgb(R_) * (.88 + .08 * a), both=True)
    m.box(0, 12.4, -2.6, .10, 1.5, .10, '#3a3632'); m.box(0, 13.2, -2.6, .75, .10, .10, '#3a3632')
    m.box(0, 6.2, -4.13, 1.1, 1.6, .08, T_); [m.box(0, 6.35 + k * .33, -4.17, .95, .16, .08, '#4a4038') for k in range(4)]      # (the bell's louvres)
    for s in (-1, 1): m.box(s * 1.53, 6.2, -2.6, .08, 1.6, 1.1, T_); [m.box(s * 1.57, 6.35 + k * .33, -2.6, .08, .16, .95, '#4a4038') for k in range(4)]
    m.box(0, .30, -4.14, 1.75, 2.75, .10, T_); m.box(0, .32, -4.19, 1.45, 2.5, .08, '#5e3524'); m.box(0, .32, -4.24, .05, 2.5, .04, '#2f1d15'); [m.box(s * .36, .55 + k * 1.15, -4.24, .48, .9, .04, '#764630') for s in (-1, 1) for k in (0, 1)]; m.box(0, 4.2, -4.14, .8, 1.3, .08, T_); m.box(0, 4.3, -4.18, .6, 1.1, .08, G_)
    for s in (-1, 1): m.quad((s * 1.3, 3.1, -5.2), (0, 3.95, -5.2), (0, 3.95, -4.1), (s * 1.3, 3.1, -4.1), R_, both=True); m.box(s * 1.12, .1, -5.1, .13, 3.05, .13, T_)
    for k in range(3): m.box(0, -.8, -4.6 - .42 * k, 2.6, 1.05 - .28 * k, .84, '#9a9388')
    m.box(0, -.75, -10.4, 1.9, .82, 10.2, '#a89c84'); N = (26, 13, 7)[m.l]
    for s in (-1, 1): [m.box(s * 1.5, -.3, -15.2 + k * 9.4 / N, .06, 1.1, .11, '#efeae0') for k in range(N)]; m.box(s * 1.5, .22, -10.6, .05, .09, 9.4, '#efeae0'); m.box(s * 1.5, .58, -10.6, .05, .09, 9.4, '#efeae0')


KIT = {'cs_iglesia': church, 'cs_chimenea': chimney, 'cs_aserradero': sawmill, 'cs_manga': windsock, 'cs_balizas': snowpoles, 'cs_tronco': log(3, 6.4), 'cs_huemules': huemules, 'cs_carpintero': snag, 'cs_piedra': stones(2, 7), 'cs_piedrab': stones(11, 4)}

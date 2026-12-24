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
    COAT, D, PALE, NOSE = '#6f5a45', '#57452f', '#a08c72', '#231c18'; c, s = math.cos(yaw), math.sin(yaw); w = lambda p: (x + p[0] * c + p[2] * s, p[1], z - p[0] * s + p[2] * c); T = lambda a, b, r0, r1, col, n=8: tube(m, w(a), w(b), r0, r1, col, n); B = lambda px, py, pz, a, b, q, col, t=0., nu=12, nv=8: blob(m, *w((px, py, pz)), a, b, q, col, nu, nv, yaw + t)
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
    limb(m, [(0, -.6, 0), (.05, .5, 0), (.02, 2.2, .05), (.16, 4.0, 0), (.10, 5.6, .10), (.22, 6.9, .06)], [.46, .34, .27, .22, .17, .11], SILVER, 12)
    for k in range(5): a = k * 1.26 + .4; limb(m, [(0, .25, 0), (.32 * math.cos(a), .05, .32 * math.sin(a)), (.62 * math.cos(a), -.35, .62 * math.sin(a))], [.17, .12, .05], SILVER_D, 6)
    for y, a, l in ((3.1, .4, 1.5), (4.2, 3.4, 1.7), (5.0, 1.7, 1.2), (5.9, 5.0, 1.1), (6.3, 2.6, .7)): limb(m, [(.1, y, 0), (.1 + l * .55 * math.cos(a), y + .30, l * .55 * math.sin(a)), (.1 + l * math.cos(a), y + .95, l * math.sin(a))], [.11, .07, .02], SILVER, 6)
    for y in (2.35, 2.75, 1.9): blob(m, .0, y, -.25, .10, .15, .05, CHAR, 8, 6)      # (its holes)
    K, RD = '#17171b', '#c8251c'; limb(m, [(.02, 2.50, -.46), (.03, 2.80, -.47), (.03, 3.06, -.42)], [.07, .135, .085], K, 10); blob(m, .03, 3.15, -.42, .10, .11, .12, RD, 12, 8); limb(m, [(.03, 3.22, -.36), (.03, 3.36, -.30), (.03, 3.40, -.20)], [.06, .04, .008], RD, 6); limb(m, [(.03, 3.15, -.34), (.03, 3.13, -.24)], [.028, .012], '#8f897e', 6); limb(m, [(.02, 2.55, -.44), (.02, 2.26, -.36)], [.06, .03], K, 6)
    for q in (-1, 1): blob(m, .03 + q * .085, 3.17, -.46, .018, .02, .018, '#f2ead0', 6, 5); blob(m, .03 + q * .09, 2.72, -.48, .03, .12, .05, '#efece4' if q > 0 else K, 8, 6)


def stones(seed, n):
    """Broken blocks half sunk in the pass, sharp-edged, lichen on their backs."""
    def f(m):
        R = np.random.default_rng(seed)
        for k in range((n, max(3, n * 2 // 3), max(2, n // 2))[m.l]):
            a, d, w = R.uniform(0, 6.28), R.uniform(0, 1) ** .7 * n * .34, R.uniform(.35, 1.15) * (1.5 if k == 0 else 1); x, z = d * math.cos(a), d * math.sin(a); t = R.uniform(0, 3); h = w * R.uniform(.55, .95); c = rgb(('#77736c', '#6a665f', '#84807a')[k % 3]); lean = R.uniform(-.25, .25, 2); L = [(w * (.62 + .42 * R.uniform()) * math.cos(t + q * math.tau / 7), w * (.55 + .4 * R.uniform()) * math.sin(t + q * math.tau / 7)) for q in range(7)]
            foot = [(x + p * 1.12, -.6, z + r * 1.12) for p, r in L]; top = [(x + p * .72 + lean[0] * h, h * (.62 + .30 * R.uniform()), z + r * .72 + lean[1] * h) for p, r in L]; mid = (x + lean[0] * h, h * .92, z + lean[1] * h)
            for q in range(7): b = (q + 1) % 7; m.quad(foot[q], top[q], top[b], foot[b], c * R.uniform(.78, 1.05), both=True); m.quad(top[q], mid, mid, top[b], c * R.uniform(1.0, 1.2), both=True)
    return f


KIT = {'cs_tronco': log(3, 6.4), 'cs_troncob': log(8, 4.6), 'cs_huemules': huemules, 'cs_carpintero': snag, 'cs_piedra': stones(2, 7), 'cs_piedrab': stones(11, 4)}

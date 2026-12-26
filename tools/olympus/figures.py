"""Statues: a standing, striding or throwing figure as a distance field (tools/cairo/sculpt.py), draped or in armour, 1.8 high before it is scaled; fronts look along −z, feet at y 0. The gods' are white marble with gold, the dead warriors' grey stone. Needs scikit-image and fast-simplification when the kits are built, not for the scene."""
import numpy as np
from pittsburgh_kit import rgb
from cairo.sculpt import ball, box, limb, ln, melt, cut, skin, facet
MARBLE, GOLD, STONE = '#efe7d8', '#dca63a', '#8f8d86'
A = lambda *v: np.array(v, float)
STAND = dict(l=[(-.20, 1.43, 0), (-.27, 1.13, .02), (-.23, .88, -.10)], r=[(.20, 1.43, 0), (.27, 1.13, .02), (.23, .88, -.10)], kl=[(-.09, .93, 0), (-.10, .50, -.03), (-.11, .07, .02)], kr=[(.09, .93, 0), (.12, .50, -.05), (.14, .07, -.03)])      # (l, r: shoulder, elbow, hand; kl, kr: hip, knee, ankle)


def folds(p, n, amp, twist=0., seed=0.): a = np.arctan2(p[..., 0], p[..., 2]); return amp * (np.sin(a * n + p[..., 1] * twist + seed) + .5 * np.sin(a * (n * 1.7) - p[..., 1] * twist * .6 + seed * 2.1))


def body(p, J, robe='long', cloak=True, lean=0.):
    """skin and cloth in one: → distance"""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; q = p.copy(); q[..., 0] = np.abs(x); q[..., 2] = z + lean * np.maximum(y - .95, 0); J = {**STAND, **J}
    t = melt(ball(q, (0, 1.32, 0), (.185, .185, .125)), ball(q, (.085, 1.36, -.055), (.105, .085, .085)), ball(q, (0, 1.12, 0), (.140, .15, .105)), ball(q, (0, .97, .005), (.160, .115, .125)), ball(q, (.175, 1.425, 0), (.078, .070, .078)), k=.05); t = melt(t, limb(q, (0, 1.42, .01), (0, 1.58, -.005), .062, .054), k=.045)
    r = p.copy(); r[..., 2] = q[..., 2]
    for k in 'lr':
        a, b, c = J[k]; arm = melt(limb(r, a, b, .062, .048), limb(r, b, c, .047, .032), k=.02); d = A(*c) - A(*b); d /= np.linalg.norm(d); hand = ball(r, A(*c) + d * .045, (.042, .042, .042)); t = melt(t, arm, hand, k=.025)
    for k in ('kl', 'kr'):
        a, b, c = J[k]; leg = melt(limb(p, a, b, .092, .060), limb(p, b, c, .058, .036), ball(p, (np.array(b) + np.array(c)) / 2 + A(0, .06, .022), (.050, .11, .048)), k=.03); f = J.get(k + 'f', (0, 0, -1)); foot = limb(p, (c[0], .045, c[2] + .02), (c[0] + f[0] * .16, .032, c[2] + f[2] * .16), .042, .034); t = melt(t, melt(leg, foot, k=.02), k=.035)
    if robe:
        lo, w0, w1 = (.035, .275, .165) if robe == 'long' else (.62, .235, .160); kl, kr = J['kl'], J['kr']; u = np.clip((1.05 - y) / (1.05 - lo), 0, 1); knee = np.clip(1 - np.abs(y - .5) / .5, 0, 1); off = ((kl[1][0] + kr[1][0]) / 2 * knee, (kl[1][2] + kr[1][2]) / 2 * knee * .8); spread = abs(kl[1][2] - kr[1][2]) * .5 * knee; c = np.stack([x - off[0], y, z - off[1]], -1); R_ = w1 + (w0 - w1) * u ** .8
        d = (np.sqrt((c[..., 0] / 1.0) ** 2 + (c[..., 2] / (.80 + spread * 2)) ** 2) - R_ - folds(c, 9, .013 * (.4 + u), 1.4)) * .8; d = np.maximum(np.maximum(d, y - 1.07), lo - y); t = melt(t, d, k=.03); belt = np.maximum(np.abs(np.sqrt(x ** 2 + (q[..., 2] / .80) ** 2) - .150) - .020, np.abs(y - 1.075) - .024); t = np.minimum(t, belt)
    if cloak:      # a cloak over the left shoulder, across the chest, down the back
        s = (x * .72 + (y - 1.22) * .70); band = np.maximum(ball(q, (0, 1.24, .0), (.212, .34, .156)) - .010 - .009 * np.sin(s * 62), np.abs(s + .02) - .105); back = np.maximum(np.abs(q[..., 2] - .145 - .06 * np.clip(1.4 - y, 0, 1) + 1.9 * x * x) - .016 - .011 * np.sin(x * 44 + y * 2.2 + 1.5 * np.sin(y * 4)), np.maximum(np.abs(x) - .185 - .05 * (1.4 - y), np.abs(y - .87) - .60)); t = np.minimum(melt(t, band, k=.012), back)
    return t


def head(p, hair='curls', beard=False, helmet=False, at=(0, 1.665, -.010), k=1.0, turn=0.):
    q = (p - A(*at)) / k; t = np.radians(turn); x = q[..., 0] * np.cos(t) + q[..., 2] * np.sin(t); q = np.stack([x, q[..., 1], -q[..., 0] * np.sin(t) + q[..., 2] * np.cos(t)], -1); m = q.copy(); m[..., 0] = np.abs(m[..., 0]); y = q[..., 1]
    f = melt(ball(m, (0, .022, .004), (.077, .098, .094)), ball(m, (0, -.050, -.034), (.054, .058, .052)), k=.028); f = melt(f, ball(m, (.040, -.018, -.058), (.026, .024, .022)), k=.02); f = cut(f, ball(m, (.031, .008, -.089), (.021, .012, .013)), k=.010); f = melt(f, ball(m, (.031, .006, -.074), (.016, .010, .012)), k=.003); f = melt(f, limb(m, (.008, .024, -.088), (.052, .021, -.070), .0075, .006), k=.007); f = melt(f, limb(m, (0, .018, -.090), (0, -.026, -.108), .009, .0135), k=.009); f = melt(f, ball(m, (0, -.049, -.086), (.021, .0055, .010)), ball(m, (0, -.061, -.083), (.017, .0060, .010)), k=.004); f = melt(f, ball(m, (0, -.092, -.066), (.022, .017, .017)), k=.014)
    if beard: f = melt(f, np.maximum(ball(m, (0, -.098, -.046), (.068, .085, .062)) - .006 * np.sin(q[..., 0] * 170 + 2 * np.sin(y * 70)), y + .040 + .55 * np.abs(q[..., 2] + .09) * 0), k=.008)
    if hair:
        c = melt(ball(m, (0, .040, .022), (.093, .096, .100)), ball(m, (.070, -.02, .030), (.030, .070, .055)), k=.02) - .0065 * np.sin(q[..., 0] * 95 + 3 * np.sin(y * 60)) * np.sin(y * 105 + q[..., 2] * 60); c = np.maximum(c, -ball(m, (0, -.030, -.105), (.068, .098, .062))); c = c if hair != 'bun' else melt(c, ball(m, (0, .045, .125), (.042, .042, .045)), k=.02); f = melt(f, c, k=.005)
    if helmet:
        h = np.maximum(ball(m, (0, .028, .006), (.101, .124, .122)), -ball(m, (.034, -.000, -.120), (.024, .016, .05))); h = np.maximum(h, -np.maximum(np.maximum(m[..., 0] - .013 - .05 * np.clip(-y - .05, 0, 1), y + .012), q[..., 2] + .04)); h = np.maximum(h, -.118 - y); crest = np.maximum(np.abs(q[..., 0]) - .013, np.maximum(np.abs(np.sqrt((y - .03) ** 2 + (q[..., 2] - .02) ** 2) - .165) - .042 - .004 * np.sin(np.arctan2(y, q[..., 2]) * 60), -(y + .35 * q[..., 2] - .02))); f = np.minimum(f, np.minimum(h, crest))
    return f * k


def tone(col, dirt=.10, foot=.5, gold=None):
    """marble or stone, darker in its folds by itself; gold(V) → which corners are gilded"""
    b = rgb(col).astype(float)
    def f(V, N):
        y = V[:, 1]; k = 1 + dirt * (.5 * np.sin(y * 9 + 2 * np.sin(V[:, 0] * 7)) * np.sin(V[:, 2] * 11 + y * 3)) - dirt * np.clip(1 - y / foot, 0, 1); C = b[None] * k[:, None]
        if gold is not None: g = gold(V); C[g] = rgb(GOLD) * k[g][:, None]
        return C
    return f


def carve(m, f, hd, tris, cell, col, lo=(-.62, 0, -.55), hi=(.62, 1.60, .55), scale=1., at=(0, 0, 0), yaw=0, head_at=(0, 1.665, -.010), hk=1.0, gold=None, gold_head=None):
    """the body in one skin, the head in a finer one"""
    skin(f, lo, hi, cell, int(tris * .72), tone(col, gold=gold), m, ao=(.05, 4), scale=scale, at=at, yaw=yaw, dark=.42); h = A(*head_at); R = .215 * hk
    skin(lambda p: np.maximum(hd(p), h[1] - .20 * hk - p[..., 1] if hd(p[:1]) is not None else 0), h - R, h + R, cell * .42, int(tris * .28), tone(col, foot=.1, gold=gold_head), m, ao=(.02, 4), scale=scale, at=at, yaw=yaw, floor=False, dark=.45)


def spear(m, x, z, h, r, s, at=(0, 0, 0), col=GOLD): X, Y, Z = at; m.lathe(X + x * s, Y, Z + z * s, [(r * s, 0), (r * s, h * s)], 7, col, gloss=.4); m.lathe(X + x * s, Y + h * s, Z + z * s, [(r * 1.2 * s, 0), (r * 3.0 * s, .06 * s), (.001, .24 * s)], 4, GOLD, gloss=.5)
def shield(m, c, r, s, at=(0, 0, 0), col=GOLD, face='#b98a34', axis=(0, 0, -1)): X, Y, Z = at; m.lathe(X + c[0] * s, Y + c[1] * s, Z + c[2] * s, [(r * s, -.03 * s, col), (r * s, .01 * s, col), (r * .88 * s, .02 * s, face), (r * .5 * s, .07 * s, face), (r * .30 * s, .085 * s, col), (.001, .10 * s, col)], 20, col, gloss=.4, axis=axis)
HI = lambda J: (max(.62, *(abs(v[0]) + .09 for k in 'lr' for v in J.get(k, [(0, 0, 0)]))), max(1.60, *(v[1] + .09 for k in 'lr' for v in J.get(k, [(0, 0, 0)]))), .60)
def statue(m, J=None, tris=5000, cell=.018, robe='long', cloak=True, col=MARBLE, scale=1., at=(0, 0, 0), yaw=0, gold=None, gold_head=None, lean=0., **h):
    J = J or {}; hi = HI(J); carve(m, lambda p: body(p, J, robe, cloak, lean), lambda p: head(p, at=(0, 1.665, -.010 - lean * .72), **h), tris, cell, col, (-hi[0], 0, -.62), hi, scale, at, yaw, (0, 1.665, -.010 - lean * .72), 1., gold, gold_head)

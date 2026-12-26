"""[cairo, 25 Dec 2026] The carved figures: the Great Sphinx, the avenue's ram-headed sphinxes, seated kings, falcons, cats, the bridge's lions, the mummy. Fronts look along −z, feet at y 0. Built with sculpt.py."""
import math
import numpy as np
from pittsburgh_kit import rgb
from .sculpt import ball, beds, box, cut, facet, limb, ln, melt, mirror, skin, stone
SAND, PALE, ROSE, GRAN, DARK, BLUE, GOLD, RED = '#d9b27c', '#e6cda0', '#c08a6c', '#8d7a70', '#3a3634', '#2f5f9a', '#e0b040', '#b5523a'
wedge = lambda p, w, z0, z1, y0, y1: np.maximum.reduce([np.abs(p[..., 0]) - w(p[..., 1]), z0 - p[..., 2], p[..., 2] - z1, y0 - p[..., 1], p[..., 1] - y1]) * .86


# ---------------------------------------------------------------- a king's head with its striped cloth, chin at y 0, face at −z, about 7 high
def king(q, p):
    skull = ball(q, (0, 3.6, .6), (2.75, 3.7, 2.9)); jaw = ball(q, (0, 1.5, -.9), (2.1, 2.0, 1.8)); f = melt(skull, jaw, k=.8)
    f = melt(f, ball(q, (1.45, 2.4, -1.35), (.9, .9, .7)), k=.6)                                                     # cheeks
    f = cut(f, ball(q, (1.12, 3.85, -2.75), (.78, .46, .55)), k=.25); f = melt(f, ball(q, (1.12, 3.80, -1.98), (.62, .34, .50)), k=.08)      # eyes in their hollows
    f = melt(f, limb(q, (.35, 4.55, -2.30), (1.95, 4.45, -1.75), .16, .13), k=.14)                                       # brows
    f = melt(f, limb(q, (0, 4.2, -2.30), (0, 2.75, -3.05), .26, .42), limb(q, (.0, 2.65, -2.80), (.42, 2.60, -2.45), .26, .22), k=.16)      # the nose
    f = melt(f, limb(q, (0, 1.74, -2.80), (.92, 1.86, -2.36), .25, .10), k=.10); f = melt(f, limb(q, (0, 1.20, -2.74), (.74, 1.38, -2.40), .28, .11), k=.10)      # lips
    f = melt(f, ball(q, (0, .45, -2.0), (.8, .6, .6)), k=.35); ear = melt(ball(q, (2.95, 3.3, -.55), (.32, 1.0, .62)), ball(q, (3.0, 2.6, -.6), (.28, .4, .3)), k=.2)
    cap = melt(ball(q, (0, 5.0, .9), (3.35, 3.0, 3.6)), wedge(q, lambda y: 3.1 + .40 * np.clip(6.6 - y, 0, 9), -.15, 3.0, -1.6, 6.4), k=.7); band = np.maximum(ball(q, (0, 5.0, .75), (3.48, 3.1, 3.72)), np.abs(p[..., 1] - 5.35 + .12 * p[..., 2]) - .32)
    lap = box(q, (2.75, -1.9, -.9), (1.05, 2.5, .55), .35); cobra = melt(limb(q, (0, 5.4, -2.85), (0, 6.7, -3.25), .30, .34), ball(q, (0, 7.0, -3.35), (.42, .5, .36)), k=.2)
    cap = np.maximum(cap, -ball(q, (0, 2.7, -3.2), (2.75, 3.0, 2.6))); cap = melt(cap, lap, k=.4) - .055 * np.sign(rib(p)) * np.minimum(1, np.abs(rib(p)) * 2.2)
    return f, ear, cap, band, cobra
rib = lambda p: np.where(np.abs(p[..., 0]) > 1.6, np.sin((p[..., 1] + np.abs(p[..., 0]) * .28) * 6.283 / .92), np.where(p[..., 1] > 5, np.sin(np.arctan2(p[..., 0], p[..., 2] - .9) * 13), np.sin(p[..., 1] * 6.283 / .92)))      # the cloth's pleats
def kingcol(p, k, face, w):
    """which part a corner belongs to: the cloth striped in blue and gold"""
    q = mirror(p); f, ear, cap, band, cobra = king(q, p); i = np.argmin(np.stack([f, ear, cap, band, cobra]), 0); y = p[..., 1]; s = rib(p) > 0
    C = np.where((i < 2)[:, None], rgb(face), np.where((i == 2)[:, None], np.where(s[:, None], rgb('#c9a24a'), rgb('#456a94')), rgb('#d9ac48'))).astype(float); eye = ball(q, (1.12, 3.80, -1.98), (.70, .40, .58)) < .03; C = np.where((eye & (i == 0))[:, None], np.where((ln(q[..., :2] - np.array([1.08, 3.82])) < .25)[:, None], rgb('#2a2622'), rgb('#f0e6d0')), C)
    lid = (np.abs(ball(q, (1.12, 3.80, -1.98), (.76, .47, .6))) < .06) & (i == 0); return np.where(lid[:, None], rgb('#4a3a30'), C)


def sphinx(m, tris, cell, s=1.62):
    """the Great Sphinx, 73 m long before it is scaled: the body in its beds of stone, the painted head of its own, finer"""
    H = (0, 13.6, -6.4); K = 1.24
    def body(p):
        q = mirror(p); y = p[..., 1]; b = box(q, (0, 5.4, 20), (4.6, 4.6, 26), 3.2); b = melt(b, ball(q, (0, 7.2, -1.5), (4.7, 7.4, 6.0)), k=2.4); b = melt(b, ball(q, (4.2, 5.3, 38), (3.2, 5.7, 8.5)), k=1.0); b = melt(b, limb(q, (4.4, 7.4, 0), (4.3, 2.2, -5), 2.5, 1.7), k=1.2); b = cut(b, limb(q, (8.0, 5.0, 11), (8.0, 6.4, 27), 3.0), k=1.6)
        b = melt(b, limb(q, (0, 10, -3.6), (0, 15, -5.4), 4.0, 3.2), k=1.8); leg = box(q, (4.2, 1.85, -15), (1.75, 1.85, 15), 1.0); b = melt(b, leg, k=.7); paw = melt(ball(q, (4.2, 1.6, -30), (2.2, 1.75, 2.9)), *[limb(q, (4.2 + d, 1.45, -31), (4.2 + d, 1.0, -33.2), .64, .5) for d in (-1.35, -.45, .45, 1.35)], k=.18); b = melt(b, paw, k=.5)
        b = melt(b, box(q, (6.2, 1.2, 30), (1.5, 1.2, 8.5), .8), k=.5); b = melt(b, limb(q, (6.9, 1.0, 46), (8.0, 1.4, 31), .7, .6), k=.3); return b + .10 * np.exp(-(((y + .4 * np.sin(p[..., 2] * .13)) % 1.5) / .16) ** 2) * (y > 2) + .05 * np.sin(p[..., 2] * .9) * np.sin(y * 1.3)
    far = tris < 4000; back = lambda p: np.maximum(body(p), np.maximum(-p[..., 2] - 7.0, .0 - p[..., 1])); front = lambda p: np.maximum(body(p), np.maximum(p[..., 2] + 6.4, p[..., 1] - 5.5))
    beds(back, (-9.6, 0, -8), (9.6, 17.2, 49), m, ['#d9b27c', '#cfa56c', '#e2bf8c', '#c79a62', '#dcb884'], (1.0, 1.7) if far else (.45, .95), .8 if far else .5, .55 if far else .34, s, 7, .16)      # (the body as wind and sand have left it, bed by bed)
    base = stone('#dcb67e', .05, 3, 1.5, 3); k = skin(front, (-7.5, -.3, -35), (7.5, 5.6, -6), cell, 400 if far else 2600, base, m, ao=(.5, 4), scale=s)
    if not far: [m.box(s * (sd * 4.2), s * y, s * z, s * 3.62, .10, s * .07, '#a07a4c') for sd in (-1, 1) for y in (.9, 1.8, 2.7) for z in ()]
    def h(p): return np.minimum.reduce(king(mirror(p), p))
    return k + skin(h, (-6.2, -5, -4.4), (6.2, 8.6, 4.8), cell * .36, 1100 if far else 3700, lambda V, N: kingcol(V, 1, '#c98a5e', 1), m, ao=(.35, 4), scale=s * K, at=tuple(s * v for v in H), floor=False)
def ram(m, tris, cell):
    """a ram-headed sphinx on its plinth, 2.9 m high: the avenue's own"""
    def f(p):
        q = mirror(p); b = box(q, (0, .62, .55), (.42, .48, 1.35), .36); b = melt(b, ball(q, (0, .86, -.55), (.50, .72, .55)), ball(q, (.36, .52, 1.45), (.30, .54, .62)), k=.18); b = melt(b, box(q, (.34, .14, -1.25), (.15, .14, .85), .1), limb(q, (0, 1.1, -.62), (0, 1.55, -.86), .34, .27), k=.14)
        h = melt(limb(q, (0, 1.72, -.80), (0, 1.52, -1.36), .27, .15), ball(q, (0, 1.74, -.78), (.29, .30, .33)), k=.12); a = np.arctan2(q[..., 1] - 1.66, q[..., 2] + .80); horn = np.sqrt((ln((q - np.array([0, 1.66, -.80]))[..., 1:]) - .30) ** 2 + (q[..., 0] - .34 - .05 * np.sin(a)) ** 2) - .095; small = limb(q, (0, .30, -1.05), (0, .92, -1.0), .13, .12); return np.minimum(melt(b, h, k=.10), np.minimum(horn, np.minimum(small, ball(q, (0, 1.02, -1.02), .13))))
    base = stone(PALE, .08, 5, .5); return skin(f, (-.75, 0, -2.3), (.75, 2.15, 2.2), cell, tris, base, m, ao=(.09, 3), at=(0, 1.0, 0), scale=1.0)
def seated(m, tris, cell, s=1.0):
    """a king on his throne, about 12 m: hands on his knees"""
    H = (0, 9.0, -.35); K = .42
    def body(p):
        q = mirror(p); t = box(q, (0, 7.2, .35), (1.45, 1.5, .85), .7); t = melt(t, ball(q, (1.55, 8.15, .35), (.75, .62, .7)), k=.4); t = melt(t, box(q, (0, 5.3, .25), (1.1, 1.0, .85), .6), k=.5); arm = melt(limb(q, (1.95, 8.0, .35), (2.0, 5.9, .25), .50, .42), limb(q, (2.0, 5.85, .2), (1.15, 5.15, -2.5), .40, .30), k=.2); hand = np.minimum(box(q, (1.0, 5.12, -2.75), (.38, .14, .35), .1), np.minimum.reduce([limb(q, (.73 + .18 * i, 5.12, -3.0), (.73 + .18 * i, 5.02, -3.62), .085, .07) for i in range(4)]))
        th = limb(q, (.85, 4.4, .3), (.92, 4.35, -2.8), .78, .62); sh = limb(q, (.92, 4.2, -2.85), (.92, .8, -2.7), .60, .40); ft = np.minimum(box(q, (.92, .32, -3.2), (.42, .32, .85), .2), np.minimum.reduce([limb(q, (.63 + .19 * i, .22, -3.7), (.61 + .20 * i, .17, -4.5 + .09 * i), .12, .10) for i in range(4)])); kilt = box(q, (0, 4.3, -1.5), (1.50, .78, 1.72), .22) + .035 * np.sign(np.sin(p[..., 0] * 13)) * (p[..., 1] < 5.02); return np.minimum(melt(melt(t, arm, k=.25), th, sh, kilt, k=.22), np.minimum(hand, ft))
    chair = lambda p: np.minimum(box(p, (0, 2.0, .9), (1.85, 2.0, 1.75), .06), np.minimum(box(p, (0, 4.6, 2.3), (1.5, 4.4, .35), .06), box(p, (0, .0, -.6), (2.0, .16, 4.2), .04)))
    far = tris < 2000; base = stone(ROSE, .05, 9, 2.2, 2)
    def paint(V, N):      # what is left of the paint: a broad collar
        C = base(V, N); y, z, x = V[:, 1], V[:, 2], np.abs(V[:, 0]); c = (y > 7.75) & (x < 1.5) & (z < 0); C[c] = np.where((np.floor((y[c] - 7.75) / .22) % 2 > 0)[:, None], rgb('#3f6f96'), rgb('#d0a040')); return C
    n = skin(body, (-2.8, 0, -4.9), (2.8, 9.0, 1.4), cell, int(tris * .30), paint, m, ao=(.3, 4), scale=s, dark=.45); far or facet(m)
    skin(lambda p: np.minimum.reduce(king(mirror(p), p)), (-6.2, -5, -4.4), (6.2, 8.6, 4.8), .55 if far else .24, int(tris * .32), lambda V, N: .6 * kingcol(V, 1, '#c79272', 1) + .4 * base(V, N), m, ao=(.35, 4), scale=s * K, at=tuple(s * v for v in H), floor=False)
    B = lambda x, y, z, w, h, d, c: m.box(x * s, y * s, z * s, w * s, h * s, d * s, c); B(0, 0, .9, 3.7, 4.0, 3.5, '#b67f62'); B(0, 0, 2.35, 3.1, 9.0, .75, '#a87258'); B(0, 0, -.7, 4.2, .28, 8.6, '#a06a50')
    if not far:
        for q in (-1, 1):
            for y, c in ((.45, '#3a6a8a'), (3.45, '#c9963a')): B(q * 1.86, y, .9, .06, .22, 3.3, c)
            for k in range(4): B(q * 1.86, 1.0 + .58 * k, .9, .05, .10, 2.9, '#8a5a44')
            for z in (-.55, .9, 2.35): B(q * 1.86, .7, z, .07, 2.75, .14, '#8a5a44')
    return n
def falcon(m, tris, cell, s=1.0):
    def f(p):
        q = mirror(p); b = melt(limb(q, (0, 1.0, .35), (0, 2.6, -.05), .62, .55), ball(q, (0, 3.25, -.12), (.50, .52, .56)), k=.3); b = melt(b, limb(q, (0, 3.18, -.55), (0, 2.92, -.82), .20, .05), k=.1); w = ball(q, (.50, 1.75, .38), (.22, 1.25, .55)); b = melt(b, w, k=.1); b = melt(b, box(q, (0, .7, 1.05), (.38, .10, .75), .08, pitch=-38), k=.12); leg = limb(q, (.26, .9, -.1), (.27, .1, -.25), .24, .17); return melt(b, leg, *[limb(q, (.27 + d, .1, -.3), (.27 + d * 1.5, .07, -.66), .09, .06) for d in (-.11, 0, .11)], k=.08)
    [(m.ball(e * .37 * s, 3.38 * s, -.45 * s, .15 * s, GOLD, 6, .25), m.ball(e * .42 * s, 3.38 * s, -.52 * s, .085 * s, '#141210', 5)) for e in (-1, 1)]; m.lathe(0, 3.16 * s, -.56 * s, [(.17 * s, 0), (.13 * s, .14 * s), (.02 * s, .34 * s)], 6, GOLD, axis=(0, -.55, -1)); col = stone(DARK, .1, 2, .6)
    return skin(f, (-.95, 0, -1.1), (.95, 3.95, 1.75), cell, tris, col, m, ao=(.12, 3), scale=s)
def cat(m, tris, cell, s=1.0):
    def f(p):
        q = mirror(p); b = melt(ball(q, (0, .62, .28), (.34, .60, .46)), ball(q, (0, 1.12, .02), (.25, .46, .28)), limb(q, (0, 1.35, -.02), (0, 1.62, -.08), .17, .16), k=.16); h = melt(ball(q, (0, 1.82, -.14), (.27, .24, .26)), ball(q, (0, 1.74, -.36), (.12, .10, .10)), k=.08); ear = limb(q, (.17, 1.96, -.08), (.21, 2.26, -.06), .10, .02); leg = limb(q, (.13, 1.0, -.16), (.13, .08, -.24), .10, .075); paw = ball(q, (.13, .06, -.32), (.09, .07, .14)); hb = ball(q, (.27, .28, .22), (.17, .30, .34)); tail = limb(p, (.30, .07, .55), (.40, .07, -.25), .06, .05); return melt(melt(b, h, k=.08), ear, leg, paw, hb, tail, k=.05)
    def col(V, N): C = stone('#2f2c2e', .06, 2, .4)(V, N); q = mirror(V); return C
    [m.ball(e * .115 * s, 1.86 * s, -.355 * s, .058 * s, '#ffd040', 6, .8) for e in (-1, 1)]; m.lathe(0, 1.40 * s, 0, [(.255 * s, 0), (.275 * s, .05 * s), (.245 * s, .1 * s)], 10, GOLD, .1, .6)
    return skin(f, (-.55, 0, -.6), (.55, 2.35, .95), cell, tris, col, m, ao=(.07, 3), scale=s)
def lion(m, tris, cell, s=1.0):
    def f(p):
        q = mirror(p); b = box(q, (0, .95, .7), (.62, .62, 1.7), .5); b = melt(b, ball(q, (.5, .75, 1.9), (.42, .75, .8)), ball(q, (0, 1.3, -.75), (.78, .95, .75)), k=.25); leg = box(q, (.48, .24, -1.5), (.24, .24, 1.1), .18); b = melt(b, leg, ball(q, (.48, .24, -2.6), (.29, .25, .34)), k=.12); mane = melt(ball(q, (0, 2.0, -1.0), (.88, .98, .72)), ball(q, (0, 1.4, -1.0), (.7, .8, .6)), k=.2); h = melt(ball(q, (0, 2.12, -1.45), (.50, .54, .50)), box(q, (0, 1.92, -1.90), (.25, .20, .26), .12), k=.12); h = cut(h, ball(q, (.21, 2.27, -1.96), .09), k=.05); return melt(b, melt(mane, h, k=.06), ball(q, (.52, 2.66, -1.2), (.18, .2, .1)), limb(q, (.9, .2, 2.4), (.95, .16, .9), .1, .09), k=.08)
    return skin(f, (-1.2, 0, -3.1), (1.2, 3.1, 2.8), cell, tris, stone('#6a5a44', .08, 4, 1.1), m, ao=(.16, 3), scale=s)
def mummy(m, tris, cell, pose=0, s=1.0, at=(0, 0, 0), yaw=0):
    """the temple's own: arms out (0), waving (1), leaning back on nothing (2)"""
    def f(p):
        q = mirror(p); R, L = p[..., 0] > 0, 0; b = melt(limb(p, (0, 1.05, 0), (0, 1.42, 0), .17, .20), ball(p, (0, 1.74, -.02), (.125, .165, .145)), limb(p, (0, 1.45, 0), (0, 1.6, 0), .08, .07), k=.05); leg = np.minimum(limb(p, (.09, 1.0, 0), (.13, .08, -.20), .10, .07), limb(p, (-.09, 1.0, 0), (-.12, .08, .20), .10, .07)); feet = np.minimum(ball(p, (.13, .06, -.28), (.06, .06, .14)), ball(p, (-.12, .06, .12), (.06, .06, .14)))
        if pose == 0: arm = np.minimum(limb(p, (.20, 1.42, 0), (.20, 1.36, -.58), .062, .05), limb(p, (-.20, 1.42, 0), (-.22, 1.30, -.60), .062, .05))
        else: arm = np.minimum(np.minimum(limb(p, (.20, 1.42, 0), (.46, 1.46, -.05), .062, .055), limb(p, (.46, 1.46, -.05), (.52, 1.86, -.10), .055, .06)), np.minimum(limb(p, (-.20, 1.42, 0), (-.34, 1.12, -.08), .062, .05), limb(p, (-.34, 1.12, -.08), (-.18, .96, -.14), .05, .05)))
        tail = limb(p, (-.25, 1.25, -.35), (-.34, .72, -.30), .022, .012) if pose == 0 else limb(p, (.50, 1.55, -.08), (.62, 1.05, .10), .022, .012); w = .011 * np.sin((p[..., 1] * 1.0 + p[..., 0] * .35 + p[..., 2] * .5) * 62); return np.minimum(melt(b, leg, feet, arm, k=.05) + w, tail)
    def col(V, N): w = np.sin((V[:, 1] + V[:, 0] * .35 + V[:, 2] * .5) * 62); C = rgb('#e8dcc0') * (.80 + .20 * (w < .3))[:, None]; return C
    t = math.radians(yaw); [m.ball(at[0] + s * (e * .05 * math.cos(t) - .150 * math.sin(t)), at[1] + s * 1.775, at[2] + s * (-e * .05 * math.sin(t) - .150 * math.cos(t)), .026 * s, '#ffb040', 5, .9) for e in (-1, 1)]
    return skin(f, (-.75, 0, -.8), (.75, 2.0, .5), cell, tris, col, m, ao=(.06, 3), scale=s, at=at, yaw=yaw)

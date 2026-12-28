"""The resorts: ten invented houses, each one readable idea with its own colour, outline, sign and forecourt. None is, or looks like, a real one. [lasvegas, 28 Dec 2026]"""
import math
import numpy as np
from .forms import *


def slab(m, x0, x1, z0, z1, h, col, far, bay=3.6, floor=3.3, lit=.58, base=6, cols=WARM, sides=(-1, 1), roof='#5a5058', fins=None, up=1.0):
    """a hotel wing: a lit base, windows floor by floor, slim fins, a parapet. z0 its front"""
    m.grad((x1, 0, z0), (x0, 0, z0), (x0, h, z0), (x1, h, z0), tint(col, 1.1), col, 0, .85 * up); m.grad((x0, 0, z0), (x0, 0, z1), (x0, h, z1), (x0, h, z0), tint(col, .95), tint(col, .85), 0, .5 * up); m.grad((x1, 0, z1), (x1, 0, z0), (x1, h, z0), (x1, h, z1), tint(col, .95), tint(col, .85), 0, .5 * up)
    m.quad((x0, 0, z1), (x1, 0, z1), (x1, h, z1), (x0, h, z1), tint(col, .7)); m.quad((x1, h, z0), (x0, h, z0), (x0, h, z1), (x1, h, z1), roof); k = 2 if far else 1
    m.windows(x0 + 1.2, x1 - 1.2, base, h - 1.6, z0 - .06, bay * k, floor * k, lit, cols=cols)
    for s in sides: x = x0 if s < 0 else x1; m.windows(z0 + 1.2, z1 - 1.2, base, h - 1.6, x + s * .06, bay * k, floor * k, lit * .8, cols=cols, side=s)
    if not far:
        n = max(1, round((x1 - x0 - 2.4) / bay))
        for i in range(n + 1): m.box(x0 + 1.2 + (x1 - x0 - 2.4) * i / n, base - .6, z0 - .16, .34, h - base, .3, fins or tint(col, 1.08))
    m.box((x0 + x1) / 2, h, z0 + .2, x1 - x0 + .5, 1.0, .5, tint(col, 1.1)); [m.box(x, h, (z0 + z1) / 2, .5, 1.0, z1 - z0, tint(col, 1.04)) for x in (x0, x1)]


def doors(m, x, w, far, z=0, h=4.6, col='#ffdca6'):
    """a wall of lit glass doors under a deep canopy with a bright soffit"""
    m.F(x - w / 2, x + w / 2, 0, h, z - .05, col, .72); n = 3 if far else max(4, round(w / 2.2))
    for i in range(n + 1): m.box(x - w / 2 + w * i / n, 0, z - .12, .16, h, .18, '#5a4634')
    if not far: m.box(x, h * .62, z - .12, w, .12, .16, '#5a4634')


@thing('lv_jukebox', 118, 44, 2600)
def jukebox(far):
    """a jukebox grown to twenty storeys: a round-headed body with bands of coloured glass, a record that turns behind its window, wings like loudspeakers"""
    m = M(41); W, H = 52, 66; r = W / 2; y0 = H - r; n = 10 if far else 22; D = 30; BODY, TRIM = '#8a3058', '#f0d098'
    for s in (-1, 1): a, b = sorted((s * 24, s * 57)); slab(m, a, b, 9, 34, 41 if s < 0 else 34, '#a84a68', far, cols=['#ffc078', '#ffb0a0', '#ffd9a4'])
    P = [(-r, 0)] + [(x, y) for x, y, _ in arc(0, y0, r, math.pi, 0, n, 0)] + [(r, 0)]; m.poly(P, 0, BODY, .16)
    for (a, b), (c, d) in zip(P, P[1:]): m.quad((a, b, 0), (a, b, D), (c, d, D), (c, d, 0), tint(BODY, .9 + .3 * max(0, (b + d) / 2 / H)), both=True)
    m.poly(P, D, tint(BODY, .7)); O = [(-r - 2, 0)] + [(x, y) for x, y, _ in arc(0, y0, r + 2, math.pi, 0, n, 0)] + [(r + 2, 0)]; I = [(-r + 1, 0)] + [(x, y) for x, y, _ in arc(0, y0, r - 1, math.pi, 0, n, 0)] + [(r - 1, 0)]; m.band(I, O, -1.2, TRIM, glow=.10)
    for (a, b), (c, d) in zip(O, O[1:]): m.quad((a, b, -1.2), (a, b, 3), (c, d, 3), (c, d, -1.2), tint(TRIM, .8), both=True)
    # the bands of coloured glass, one inside the other, each with its tubes
    for k, (q, col) in enumerate(((22.6, '#ff7a30'), (18.6, '#ff3f8c'), (14.6, '#7a4cff'))):
        A = [(-q, 8)] + [(x, y) for x, y, _ in arc(0, y0, q, math.pi, 0, n, 0)] + [(q, 8)]; B = [(-q + 2.6, 8)] + [(x, y) for x, y, _ in arc(0, y0, q - 2.6, math.pi, 0, n, 0)] + [(q - 2.6, 8)]; m.band(B, A, -.9, col, glow=.42)
        c = (AMBER, HOT, VIOLET)[k]
        for e in (0, 2.6): m.tube([(-q + e, 8, -1.3)] + arc(0, y0, q - e, math.pi, 0, 26, -1.3) + [(q - e, 8, -1.3)], c, .16, RUN if e else STILL, k * .3, .02)
        m.bulbs([(-q + 1.3, 8, -1.35)] + arc(0, y0, q - 1.3, math.pi, 0, 26, -1.35) + [(q - 1.3, 8, -1.35)], '#ffe6b4', 1.7, .30, RUN, k * .33, .10)
    # the window with its record, the rows of songs below it
    R, cy = 10.4, y0 - .5; m.poly([(x, y) for x, y, _ in ring(0, cy, R + .8, 24, 0)], -.5, TRIM, .1); m.poly([(x, y) for x, y, _ in ring(0, cy, R, 24, 0)], -.7, '#17131a', 0, .5); m.poly([(x, y) for x, y, _ in ring(0, cy, 3.6, 16, 0)], -.8, '#ff4a5a', .7)
    for i, q in enumerate((9.2, 7.8, 6.4, 5.0)): m.tube(arc(0, cy, q, 0, 2 * math.pi, 28, -1.0), (AQUA, PINK, GOLD, AQUA)[i], .10, RUN, i * .25, 1 / (2 * math.pi * q), .9)
    for j in range(5):
        for i in range(4): x = -7.5 + 5 * i; y = 13 + 4.1 * j; m.F(x - 2.1, x + 2.1, y, y + 2.7, -.7, ['#ffd9a4', '#ffc0b0', '#c8f0e8'][(i + j) % 3], .5 if (i * 3 + j) % 4 else .25); None if far else m.box(x, y - .3, -.8, 4.5, .22, .3, TRIM)
    m.box(0, 8, -2.6, 46, 1.5, 7, TRIM); m.quad((-23, 7.98, -6), (23, 7.98, -6), (23, 7.98, 0), (-23, 7.98, 0), '#ffe2b0', .85); [m.lathe(x, 0, -5.4, [(.6, 0), (.6, .5), (.38, .8), (.38, 7.4), (.7, 8)], 8, TRIM) for x in (-21, -10.5, 10.5, 21)]; doors(m, 0, 40, far, -.3, 6.2)
    m.bulbs([(-23, 8.7, -6.2), (23, 8.7, -6.2)], '#ffe0a0', .9, .2); m.word('HI-FI', 0, 9.6, -6.0, 5.0, '#ffd0e4', 'black', HOT, WAVE, pw=.75)
    for s in (-1, 1):      # the loudspeakers' cloth and rings on the wings
        x, h = s * 41, 41 if s < 0 else 34; [m.tube(ring(x, h + 5.5, q, 24, 9.4), (AMBER, HOT, GOLD)[i], .16, WAVE, i * .3, 0, close=True) for i, q in enumerate((4.6, 3.0, 1.4))]; m.poly([(a, b) for a, b, _ in ring(x, h + 5.5, 5.4, 20, 0)], 9.6, '#3a1c2c'); m.poly([(a, b) for a, b, _ in ring(x, h + 5.5, 5.4, 20, 0)][::-1], 10.4, '#3a1c2c'); m.box(x, h, 10, 1.4, 1.4, .8, TRIM); m.tube([(x - 15.5, h + .6, 8.9), (x + 15.5, h + .6, 8.9)], AMBER, .16)
    return m


@thing('lv_glasshouse', 124, 62, 2600)
def glasshouse(far):
    """a palm house of white iron as tall as a tower, open to the night, with flowers of light grown to the size of trees inside it"""
    m = M(42); IRON_, r, D = '#eaf2ea', 22, 46; n = 8 if far else 14; HB = 15
    slab(m, -61, 61, 50, 62, 30, '#5f9a80', far, cols=['#ffe6c0', '#e8f0c0', '#ffd9a4']); m.quad((-60, .06, 2), (60, .06, 2), (60, .06, 50), (-60, .06, 50), '#3f6a44', .10)
    def vault(x, r, hb, z0, z1, ribs):
        for k, z in enumerate(np.linspace(z0, z1, ribs)):
            P = [(x - r, 0, z), (x - r, hb, z)] + arc(x, hb, r, math.pi, 0, n, z, r * 1.18)[1:-1] + [(x + r, hb, z), (x + r, 0, z)]; w = .5 if k in (0, ribs - 1) else .3
            for a, b in zip(P, P[1:]): _bar(m, a, b, w, IRON_, .16)
            if k in (0, ribs - 1) or not far and k % 2 == 0: m.tube([(a[0], a[1], a[2] - (.4 if k == 0 else 0)) for a in P], LIME if k else '#d8ffd0', .14 if k == 0 else .08, STILL if k == 0 else WAVE, k * .15, .01, .9 if k == 0 else .6)
        for t in np.linspace(math.pi, 0, 5 if far else 9): a = (x + r * math.cos(t), hb + r * 1.18 * math.sin(t)); _bar(m, (*a, z0), (*a, z1), .24, IRON_, .12)
        for y in (0, hb * .5): [_bar(m, (x + s * r, y, z0), (x + s * r, y, z1), .22, IRON_, .10) for s in (-1, 1)]
        for q in np.linspace(-.8, .8, 3 if far else 7): c = x + r * q; _bar(m, (c, 0, z0), (c, hb + r * 1.18 * math.sqrt(max(0, 1 - q * q)), z0), .2, IRON_, .12)
        _bar(m, (x - r, hb, z0), (x + r, hb, z0), .4, IRON_, .14)
    vault(0, 25, 17, 0, D, 5 if far else 9); [vault(s * 42.5, 16.5, 9, 6, 42, 4 if far else 7) for s in (-1, 1)]
    m.lathe(0, 17 + 25 * 1.18, 6, [(1.6, 0), (1.6, 1.4), (.5, 2.2), (.18, 7)], 8, '#ffe6a0', .6); m.bulbs(arc(0, 17, 25.4, math.pi, 0, 30, -.5, 25.4 * 1.18), '#fff0c8', 1.6, .26, RUN, 0, .1)
    for x, z, h, R, c, t in ((0, 16, 27, 9.5, '#ff5a9c', HOT), (-13, 26, 19, 7, '#ff9a48', AMBER), (13.5, 27, 21, 7, '#a070ff', VIOLET), (-42, 18, 14, 7, '#ffd048', GOLD), (42, 18, 15, 7, '#48d8d0', AQUA), (-8, 9, 9, 4, '#ffe070', GOLD), (9, 10, 10.5, 4.4, '#ff7ab0', PINK), (-36, 11, 7, 3.4, '#ff6a8c', HOT), (36, 11, 7, 3.4, '#ffb050', AMBER)): _flower(m, x, z, h, R, c, t, far)
    m.box(0, 5.6, -3.2, 26, 1.1, 6, IRON_); m.quad((-13, 5.55, -6.2), (13, 5.55, -6.2), (13, 5.55, -.2), (-13, 5.55, -.2), '#fff0c8', .85); [m.lathe(x, 0, -5.6, [(.34, 0), (.24, .5), (.24, 5.0), (.5, 5.6)], 7, IRON_) for x in (-12, -4, 4, 12)]
    m.word('VERBENA', 0, 7.0, -6.2, 4.4, '#e8ffd8', 'swing', LIME, STILL, pw=.7, wide=25)
    return m
def _bar(m, a, b, w, col, glow=0):      # a square iron bar from a to b
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / (np.linalg.norm(b - a) + 1e-9); s = np.cross(u, (0, 0, 1) if abs(u[2]) < .9 else (0, 1, 0)); s /= np.linalg.norm(s); t = np.cross(u, s); C = [(s * i + t * j) * w / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): p, q = C[i], C[(i + 1) % 4]; n = p + q; c = tint(col, .82 + .18 * max(-1, min(1, float(n[1] / (np.linalg.norm(n) + 1e-9))))); m.quad(a + p, a + q, b + q, b + p, c, glow, both=True)
def _flower(m, x, z, h, R, col, neon, far):
    """a flower of light on a tall stem: two rings of petals that open upwards, a glowing heart, two leaves"""
    m.lathe(x, 0, z, [(.55, 0), (.34, h * .5), (.42, h)], 6, '#3f8a4c', .22)
    for s in (-1, 1): a = s * 1.1 + x; m.quad((x, h * .28, z), (x + s * R * .42, h * .42, z - 1.2), (x + s * R * .8, h * .52, z), (x + s * R * .38, h * .36, z + 1.2), '#4aa058', .26, both=True)
    for k, (N, lean, L, c) in enumerate(((9, .62, 1.0, col), (7, .28, .78, tint(col, 1.2)))):
        for i in range(N):
            a = 2 * math.pi * (i + .5 * k) / N; u = np.array((math.cos(a), 0, math.sin(a))); t = np.array((-u[2], 0, u[0])); o = np.array((x, h, z)); W = R * .30
            P = [(o + u * R * .10, W * .35), (o + u * R * .55 * (lean + .35) + (0, R * .34 * L, 0), W), (o + u * R * (lean + .38) + (0, R * .74 * L, 0), W * .72), (o + u * R * (lean + .52) + (0, R * .92 * L, 0), .05)]
            for j, ((p, w0), (q, w1)) in enumerate(zip(P, P[1:])): m.quad(p - t * w0, p + t * w0, q + t * w1, q - t * w1, tint(c, .72 + .16 * j), .34 + .16 * j, both=True)
            if not k or not far: m.tube([p - t * w for p, w in P] + [p + t * w for p, w in P[::-1]], neon, .07 * R / 7, WAVE, i / N, 0, .8)
    m.ball(x, h + R * .22, z, R * .17, '#fff0b0', 8 if not far else 5); m.bulbs([(x + R * .2 * math.cos(a), h + R * .42, z + R * .2 * math.sin(a)) for a in np.linspace(0, 6.283, 9)], '#fff4c8', R * .13, R * .035, GLIMMER, x * .1, .3)


def pylon(name, W, H, body, draw, foot='#c8a888'):
    """a resort's tall sign at the kerb, looking at the riders who come: a slim body on a planted foot, edged with tubes and running bulbs; draw(m) puts the sign on it"""
    @thing(name, W, 2, 1300)
    def f(far):
        m = M(len(name)); m.box(0, 0, .8, W + 1.4, 1.1, 3.4, foot); m.box(0, 1.1, .8, W + .8, .25, 2.8, '#5c8258'); m.box(0, 1.1, .8, W, H - 1.1, 1.3, body); m.box(0, H, .8, W + .5, .4, 1.8, tint(body, 1.3))
        Q = [(-W / 2 + .25, 2.0, .05), (W / 2 - .25, 2.0, .05), (W / 2 - .25, H - .3, .05), (-W / 2 + .25, H - .3, .05)]; m.F(-W / 2 + .3, W / 2 - .3, 2.1, H - .4, .12, tint(body, .8), .12); draw(m, W, H, Q); return m
    return f
def _hifi(m, W, H, Q):
    m.tube(Q, HOT, .10, STILL, close=True); m.bulbs([(x * 1.12, y, z) for x, y, z in Q], '#ffe6b4', .55, .12, RUN, close=True); m.word('HI-FI', 0, 4.6, -.02, 2.1, '#ffe0ec', 'black', HOT, STILL, down=True)
    [m.tube(ring(0, H - 3.0, q, 20, -.03), (GOLD, AQUA, PINK)[i], .10, RUN, i * .3, 1 / (6.28 * q), close=True) for i, q in enumerate((1.9, 1.35, .8))]; m.word('MUSIC', 0, 2.5, -.02, .95, '#ffe8c0', 'round', None, STILL, pw=.9)
pylon('sg_jukebox', 4.6, 21, '#6a2448', _hifi)
def _verbena(m, W, H, Q):
    m.tube(Q, LIME, .10, WAVE, close=True); m.word('VERBENA', 0, 2.9, -.02, 1.45, '#f0ffe0', 'black', LIME, STILL, down=True)
    for k, (R, c) in enumerate(((3.0, HOT), (1.9, GOLD))):
        for i in range(8): a = 2 * math.pi * (i + .5 * k) / 8; u, v = math.cos(a), math.sin(a); m.tube([(0, H + 1.4, -.1), (u * R * .6 - v * R * .22, H + 1.4 + v * R * .6 + u * R * .22, -.1), (u * R, H + 1.4 + v * R, -.1), (u * R * .6 + v * R * .22, H + 1.4 + v * R * .6 - u * R * .22, -.1), (0, H + 1.4, -.1)], c, .09, FILL, i / 8, 0)
    m.lathe(0, H + 1.4, .5, [(.01, -.5), (.6, 0), (.01, .5)], 10, '#fff0b0', .9, axis=None)
pylon('sg_glasshouse', 4.2, 17, '#2c5a48', _verbena)

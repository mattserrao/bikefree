#!/usr/bin/env python3
"""The Blue Ridge's own models, in numpy: the white manor on its hill, a log cabin with a porch, split-rail fences, a boardwalk on the rocks, granite boulders, a canoe with a dog in it, a dock,
a black bear and her cub up an old apple tree. Three levels each, in the placed models' format.
  python3 tools/linncove/kit.py      → models/linncove/linncove.json      (and models/life/hangglider.json, for life.movers)"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls'), os.path.join(ROOT, 'tools', 'pghoakland')]
from pittsburgh_kit import M, rgb
from kit import lump, cards, pack, hexed, mix, SCALE      # Falls Creek's helpers (tools/falls/kit.py)

WHITE, CREAM, SHADE, SLATE, SLATED, GLASS, GLASSL = '#f3f1ea', '#e6e2d6', '#cfcabc', '#59625f', '#434b49', '#2e3c46', '#55707e'
LOG, LOGD, CHINK, SHAKE, SHAKED, STONE, STONED = '#8a6f55', '#5f4a38', '#d8cfbd', '#8f8475', '#6a6156', '#8f8b84', '#6b6862'
GREENS = '#2f4a3c'
RAIL, RAILD, GRAN, GRAND, LICH, HEATH = '#a59b8c', '#7b7164', '#9a978f', '#77746d', '#a9ab8f', '#8c3f26'
hue = lambda a, b, k: hexed(mix(a, b, k))
R01 = lambda k: (k * .6180339 + .137) % 1


def window(m, x, y, z, w, h, far, face=-1, turn=0, frame=WHITE, shut=None):      # on a wall facing −z (face −1) or +z; turn 1: on a wall facing x, face its side
    e = .05; P = (lambda a, b, c: (x + a, y + b, z + face * c)) if not turn else (lambda a, b, c: (x + face * c, y + b, z + a)); f = -1 if (face < 0) != bool(turn) else 1
    q = lambda a0, a1, b0, b1, c, col, gl=0: m.quad(*([P(a1, b0, c), P(a0, b0, c), P(a0, b1, c), P(a1, b1, c)] if f > 0 else [P(a0, b0, c), P(a1, b0, c), P(a1, b1, c), P(a0, b1, c)][::1]), col, 0, gl, both=True)
    q(-w / 2 - .14, w / 2 + .14, -.14, h + .2, e * .5, frame); q(-w / 2, w / 2, 0, h, e, GLASS, .6)
    if shut:
        for s in (-1, 1): q(s * (w / 2 + .42) - .28, s * (w / 2 + .42) + .28, -.05, h + .05, e * .9, shut)
    if far == 0:
        q(-w / 2, w / 2, h * .52, h, e * 1.15, GLASSL, .5); q(-.035, .035, 0, h, e * 1.5, frame); q(-w / 2, w / 2, h * .49, h * .53, e * 1.6, frame)
        for k in (-.25, .25): q(w * k - .02, w * k + .02, h * .53, h, e * 1.5, frame)


def column(m, x, y, z, h, r, far):
    s = (12, 8, 5)[far]; m.box(x, y, z, r * 2.9, .22, r * 2.9, WHITE); m.lathe(x, y + .22, z, [(r * 1.18, 0), (r, .18), (r * .98, h * .35), (r * .84, h - .62), (r * 1.05, h - .5), (r * 1.25, h - .40)], s, WHITE); m.box(x, y + h - .24, z, r * 2.9, .24, r * 2.9, WHITE)


def balustrade(m, a, b, y, far, h=.85):      # along x or z between two points
    (x0, z0), (x1, z1) = a, b; L = math.hypot(x1 - x0, z1 - z0); along = abs(x1 - x0) > abs(z1 - z0); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; box = lambda t, y0, w, hh, d, c: m.box(x0 + (x1 - x0) * t, y0, z0 + (z1 - z0) * t, *((w, hh, d) if along else (d, hh, w)), c)
    m.box(cx, y + h - .10, cz, *((L, .10, .16) if along else (.16, .10, L)), WHITE); m.box(cx, y + .10, cz, *((L, .08, .12) if along else (.12, .08, L)), WHITE); n = max(1, round(L / 3.2))
    for k in range(n + 1): box(k / n, y, .22, h + .06, .22, WHITE)
    if far == 0:
        for k in range(int(L / .28)): box((k + .5) / int(L / .28), y + .16, .07, h - .26, .07, CREAM)
    elif far == 1: m.quad((x0, y + .15, z0), (x1, y + .15, z1), (x1, y + h - .1, z1), (x0, y + h - .1, z0), CREAM, both=True)


def slope(m, a, b, c, d, col, dark, far, rows=9):      # a shingled roof plane a-b eaves, d-c ridge, in courses
    a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); n = np.cross(b - a, d - a); n = n / (np.linalg.norm(n) + 1e-9); n = n if n[1] > 0 else -n; rows = (rows, max(3, rows // 2), 1)[far]
    for k in range(rows):
        t0, t1 = k / rows, (k + 1) / rows; p, q, r, s = a + (d - a) * t0, b + (c - b) * t0, b + (c - b) * t1, a + (d - a) * t1; up = n * (.07 if far == 0 else 0); m.quad(p + up, q + up, r, s, hue(col, dark, .15 + .5 * R01(k)), both=True)
        if far == 0: m.quad(p, q, q + up, p + up, dark, both=True)


def manor(far):      # front −z: two tall storeys in white boards on a stone foot, a veranda round the front on paired columns, a bowed portico in the middle, a grey hipped roof with dormers and a railed deck, four chimneys
    m = M(4); W, D, H, G = 27., 15., 8.4, 1.3
    m.box(0, -2.5, 0, W + .3, 2.5 + G, D + .3, STONE); m.box(0, G, 0, W, H, D, '#ece8dd'); m.quad((W / 2, G, -D / 2 - .012), (-W / 2, G, -D / 2 - .012), (-W / 2, G + 3.9, -D / 2 - .012), (W / 2, G + 3.9, -D / 2 - .012), '#a9b0ae', both=True)      # (the wall under the veranda lies in its shade)
    if far == 0:
        for k in range(1, 24): y = G + H * k / 24; [m.box(0, y, sd * (D / 2 + .01), W + .03, .035, .03, SHADE) for sd in (-1, 1)]; [m.box(sd * (W / 2 + .01), y, 0, .03, .035, D + .03, SHADE) for sd in (-1, 1)]
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(sx * W / 2, G, sz * D / 2, .55, H, .55, WHITE)
    m.box(0, G + H, 0, W + 1.3, .45, D + 1.3, WHITE); m.box(0, G + H - .55, 0, W + .5, .55, D + .5, CREAM)
    n = 28 if far == 0 else 0
    for k in range(n): x = -W / 2 + W * (k + .5) / n; [m.box(x, G + H - .22, sd * (D / 2 + .42), .20, .22, .42, WHITE) for sd in (-1, 1)]
    # the roof: hipped, a flat deck with a rail on top
    y0, y1, ex, ez, tx, tz = G + H + .45, G + H + 5.0, W / 2 + .65, D / 2 + .65, W / 2 - 5.6, 2.1
    slope(m, (-ex, y0, -ez), (ex, y0, -ez), (tx, y1, -tz), (-tx, y1, -tz), SLATE, SLATED, far, 14); slope(m, (ex, y0, ez), (-ex, y0, ez), (-tx, y1, tz), (tx, y1, tz), SLATE, SLATED, far, 14)
    slope(m, (ex, y0, -ez), (ex, y0, ez), (tx, y1, tz), (tx, y1, -tz), SLATE, SLATED, far, 14); slope(m, (-ex, y0, ez), (-ex, y0, -ez), (-tx, y1, -tz), (-tx, y1, tz), SLATE, SLATED, far, 14)
    m.box(0, y1 - .1, 0, 2 * tx + .3, .22, 2 * tz + .3, WHITE)
    for a, b in (((-tx, -tz), (tx, -tz)), ((-tx, tz), (tx, tz)), ((-tx, -tz), (-tx, tz)), ((tx, -tz), (tx, tz))): balustrade(m, a, b, y1 + .1, far, 1.0)
    for x, z in ((-8.6, -3.2), (8.6, -3.2), (-8.6, 3.2), (8.6, 3.2)): m.box(x, y0 + 1.2, z, 1.35, 5.9, 1.0, '#a5614a'); m.box(x, y0 + 7.1, z, 1.7, .3, 1.35, CREAM)
    # dormers: three in front, three behind
    for sd in (-1, 1):
        for x in (-7.4, 0, 7.4):
            w = 2.9 if x == 0 else 2.2; z = sd * (ez - 2.1); m.box(x, y0 + .7, z + sd * -.9, w, 2.1, 2.6, WHITE); window(m, x, y0 + 1.0, z + sd * .4, w * .62, 1.45, far, sd); t = y0 + 2.8; zf, zb = z + sd * .75, z - sd * 3.0
            slope(m, (x - w / 2 - .3, t, zf), (x - w / 2 - .3, t, zb), (x, t + 1.05, zb), (x, t + 1.05, zf), SLATE, SLATED, max(1, far), 4); slope(m, (x + w / 2 + .3, t, zb), (x + w / 2 + .3, t, zf), (x, t + 1.05, zf), (x, t + 1.05, zb), SLATE, SLATED, max(1, far), 4)
            zz = z + sd * .42; m.add([(x - w / 2 - .1, t, zz), (x + w / 2 + .1, t, zz), (x, t + 1.0, zz)], [(0, 0, sd)] * 3, rgb(WHITE), [0, 1, 2, 0, 2, 1])
    # windows: tall ones below, smaller above, on all four sides
    for sd in (-1, 1):
        for x in (-11.2, -8.0, -4.9, 4.9, 8.0, 11.2): window(m, x, G + .75, sd * (D / 2 + .015), 1.35, 2.5, far, sd, 0, WHITE, GREENS); window(m, x, G + 5.0, sd * D / 2, 1.3, 2.0, far, sd, 0, WHITE, GREENS)
        window(m, 0, G + 4.8, sd * D / 2, 2.7, 2.35, far, sd)
        for z in (-5, -1.7, 1.7, 5): window(m, sd * W / 2, G + .75, z, 1.25, 2.4, far, sd, 1, WHITE, GREENS); window(m, sd * W / 2, G + 5.0, z, 1.25, 2.0, far, sd, 1, WHITE, GREENS)
    window(m, 0, G + .05, -D / 2 - .015, 2.5, 3.1, far, -1); window(m, 0, G + .05, D / 2, 2.0, 2.9, far, 1)
    # the veranda, 3.6 m deep, along the front; its middle bows forward on eight columns
    V, z0 = 3.7, -D / 2; m.box(0, G - .28, z0 - V / 2, W + 2.6, .28, V, SHADE); m.box(0, -2.5, z0 - V / 2, W + 2.2, 2.5 + G - .28, V - .3, STONED); hv = 3.9; yb = G + hv
    m.box(0, yb, z0 - V / 2, W + 3.0, .5, V + .5, WHITE); m.box(0, yb + .5, z0 - V / 2, W + 3.3, .14, V + .8, CREAM); xs = [-13.4, -12.3, -9.5, -8.4, -5.9, 5.9, 8.4, 9.5, 12.3, 13.4]
    for x in xs: column(m, x, G, z0 - V + .35, hv, .21, far)
    seg = (12, 8, 6)[far]; Q = [(4.7 * math.sin(a), z0 - V - 2.5 * math.cos(a) + .3) for a in np.linspace(-1.45, 1.45, seg + 1)]
    for (ax, az), (bx, bz) in zip(Q, Q[1:]):
        for lo, hi, c, k in ((-2.5, G, STONED, 1.0), (yb, yb + .5, WHITE, 1.05), (yb + .5, yb + .64, CREAM, 1.09)): m.quad((ax * k, lo, (az - z0 + V) * k + z0 - V), (bx * k, lo, (bz - z0 + V) * k + z0 - V), (bx * k, hi, (bz - z0 + V) * k + z0 - V), (ax * k, hi, (az - z0 + V) * k + z0 - V), c, both=True)
        for y, c, u in ((G, SHADE, 1), (yb + .64, CREAM, 1.09), (yb, SHADE, 1)): m.add([(0, y, z0 - V + .4), (ax * u, y, (az - z0 + V) * u + z0 - V), (bx * u, y, (bz - z0 + V) * u + z0 - V)], [(0, 1 if y != yb else -1, 0)] * 3, rgb(c), [0, 1, 2, 0, 2, 1])
        if far < 2: balustrade(m, (ax * .98, az), (bx * .98, bz), yb + .64, max(1, far), .8)
    for a in (-1.3, -1.02, -.45, .45, 1.02, 1.3): column(m, 4.45 * math.sin(a), G, z0 - V - 2.3 * math.cos(a) + .3, hv, .24, far)
    for a, b in ((-13.4, -4.8), (4.8, 13.4)): balustrade(m, (a, z0 - V + .3), (b, z0 - V + .3), yb + .64, far, .8); balustrade(m, (a, z0 - V + .35), (b, z0 - V + .35), G, max(1, far), .8)
    for k in range(7): m.box(0, G - .19 * (k + 1), z0 - V - 2.6 - .34 * k, 5.2 + .1 * k, .19, .40, CREAM)
    for sd in (-1, 1): m.box(sd * 2.9, -1.4, z0 - V - 3.6, .5, 2.7, 2.6, STONE); m.ball(sd * 2.9, 1.75, z0 - V - 4.4, .55, '#4a6a34', (10, 7, 5)[far])
    return m


def cabin(far):      # front −z: squared logs with pale chinking, a shake roof over a deep porch, a stone chimney, a quilt over the rail
    m = M(6); W, D, H = 7.6, 5.4, 2.7; n = 9
    if far < 2:
        m.box(0, 0, 0, W - .1, H, D - .1, CHINK)
        for k in range(n):
            y = .15 + k * H / n; c = hue(LOG, LOGD, R01(k)); o = .32 if k % 2 else .12
            for sd in (-1, 1): m.box(0, y, sd * D / 2, W + o * 2, H / n * .80, .20, c); m.box(sd * W / 2, y + .02, 0, .20, H / n * .80, D + (.44 - o) * 2, hue(LOG, LOGD, R01(k + 5)))
    else: m.box(0, 0, 0, W + .2, H, D + .2, hue(LOG, LOGD, .3))
    for x in (-W / 2 + .3, 0, W / 2 - .3): m.box(x, -1.2, -D / 2 - 2.0, .4, 1.3, .4, STONED); m.box(x, -1.2, D / 2, .6, 1.3, .5, STONED)
    m.box(0, -.12, -D / 2 - 1.1, W + .2, .14, 2.4, RAILD); R = 2.5; ov = .45
    for s in (-1, 1):      # gable ends
        x = s * (W / 2 - .02); m.add([(x, H, -D / 2), (x, H, D / 2), (x, H + R * .93, 0)], [(s, 0, 0)] * 3, rgb(LOGD), [0, 1, 2, 0, 2, 1])
    slope(m, (-W / 2 - .5, H - .30, D / 2 + ov), (W / 2 + .5, H - .30, D / 2 + ov), (W / 2 + .5, H + R, 0), (-W / 2 - .5, H + R, 0), SHAKE, SHAKED, far, 10)
    slope(m, (W / 2 + .5, H - .02, -D / 2 - .1), (-W / 2 - .5, H - .02, -D / 2 - .1), (-W / 2 - .5, H + R, 0), (W / 2 + .5, H + R, 0), SHAKE, SHAKED, far, 9); slope(m, (W / 2 + .5, H - .75, -D / 2 - 2.6), (-W / 2 - .5, H - .75, -D / 2 - 2.6), (-W / 2 - .5, H - .02, -D / 2 - .1), (W / 2 + .5, H - .02, -D / 2 - .1), SHAKE, SHAKED, far, 7)
    for x in (-W / 2 + .2, -1.3, 1.3, W / 2 - .2): m.box(x, 0, -D / 2 - 2.2, .17, H - .62, .17, LOGD)
    m.box(0, H - .74, -D / 2 - 2.2, W + .3, .18, .18, LOGD)
    for a, b in ((-W / 2 + .2, -1.3), (1.3, W / 2 - .2)):
        for y in (.42, .86): m.rod((a, y, -D / 2 - 2.2), (b, y, -D / 2 - 2.2), .045, .045, 5, RAILD)
    m.quad((-.5, 0, -D / 2 - .13), (.5, 0, -D / 2 - .13), (.5, 2.0, -D / 2 - .13), (-.5, 2.0, -D / 2 - .13), '#4c3626', both=True)
    for x in (-2.4, 2.4): window(m, x, 1.0, -D / 2 - .11, .9, .95, far, -1, 0, '#cfc6b2')
    c = (8, 6, 5)[far]      # the chimney, field stone
    for k in range(13 if far < 2 else 5):
        kk = k if far < 2 else k * 2.6; w = 1.15 - .035 * kk; lump(m, (W / 2 + .62 + .04 * math.sin(k * 2), -.6 + kk * .46, .04 * math.cos(k * 3)), (.42 + .02 * (k % 3), .30 if far < 2 else .75, w * .72), 40 + k, c, hue(STONE, STONED, R01(k)), None, .10)
    if far < 2:      # the quilt, two rockers
        cs = ('#b23a34', '#e8dcc2', '#2f5a7c', '#d9a23a', '#5a7a44'); x0 = 1.65
        for i in range(6):
            for j in range(4): c = cs[(i * 2 + j * 3) % 5]; m.quad((x0 + i * .24, .90 - (j + 1) * .19, -D / 2 - 2.27 - .012 * j), (x0 + (i + 1) * .24, .90 - (j + 1) * .19, -D / 2 - 2.27 - .012 * j), (x0 + (i + 1) * .24, .90 - j * .19, -D / 2 - 2.27), (x0 + i * .24, .90 - j * .19, -D / 2 - 2.27), c, both=True)
    return m


def barn(far):      # front −z (its gable): red boards on a stone foot, a gambrel roof, big white-crossed doors, a hay door above, a silo at the back
    m = M(9); W, D, H = 10.4, 15.6, 4.6; red, dk, roof, roofd = '#a23a2c', '#7c2a21', '#6f7472', '#565b5a'
    m.box(0, -2.2, 0, W + .3, 3.0, D + .3, STONE); m.box(0, .8, 0, W, H - .8, D, red); P = [(W / 2, H), (W / 2 - 1.9, H + 3.5), (0, H + 5.1)]
    for sd in (-1, 1):      # the gable ends, five-sided
        z = sd * D / 2; V = [(-P[0][0], P[0][1], z), (-P[1][0], P[1][1], z), (0, P[2][1], z), (P[1][0], P[1][1], z), (P[0][0], P[0][1], z)]
        for a, b, c in ((0, 1, 3), (0, 3, 4), (1, 2, 3)): m.add([V[a], V[b], V[c]], [(0, 0, sd)] * 3, rgb(red), [0, 1, 2, 0, 2, 1])
    if far == 0:
        for k in range(1, 26):
            x = -W / 2 + W * k / 26; [m.box(x, .8, sd * (D / 2 + .01), .05, H - .8 + min(P[2][1] - H, (W / 2 - abs(x)) * 1.84 if abs(x) > P[1][0] else 3.5 + (P[1][0] - abs(x)) * .48), .03, dk) for sd in (-1, 1)]
        for k in range(1, 40): z = -D / 2 + D * k / 40; [m.box(sx * (W / 2 + .01), .8, z, .03, H - .8, .05, dk) for sx in (-1, 1)]
    o, e = .55, .35
    for sx in (-1, 1):
        a, b = (-D / 2 - o, D / 2 + o) if sx > 0 else (D / 2 + o, -D / 2 - o)
        slope(m, (sx * (P[0][0] + e), P[0][1] - .55, a), (sx * (P[0][0] + e), P[0][1] - .55, b), (sx * P[1][0], P[1][1] + .1, b), (sx * P[1][0], P[1][1] + .1, a), roof, roofd, far, 6); slope(m, (sx * P[1][0], P[1][1] + .1, a), (sx * P[1][0], P[1][1] + .1, b), (0, P[2][1] + .15, b), (0, P[2][1] + .15, a), roof, roofd, far, 5)
    z = -D / 2 - .06
    for sx in (-1, 1): m.box(sx * W / 2, .8, -D / 2, .30, H - .8, .30, WHITE); m.box(sx * W / 2, .8, D / 2, .30, H - .8, .30, WHITE)
    for x0, x1, y0, y1 in ((-1.9, -.05, .1, 3.5), (.05, 1.9, .1, 3.5), (-.95, .95, 5.3, 7.2)):      # doors: frame and cross
        m.box((x0 + x1) / 2, y0, z, x1 - x0, y1 - y0, .10, dk)
        for y in (y0, y1 - .16): m.box((x0 + x1) / 2, y, z - .06, x1 - x0, .16, .08, WHITE)
        for x in (x0 + .08, x1 - .08): m.box(x, y0, z - .06, .16, y1 - y0, .08, WHITE)
        for a, b in (((x0, y0), (x1, y1)), ((x0, y1), (x1, y0))): m.rod((a[0], a[1], z - .08), (b[0], b[1], z - .08), .075, .075, 4, WHITE)
    for x in (-3.6, 3.6): window(m, x, 1.7, -D / 2 - .02, .9, 1.1, far)
    for sx in (-1, 1):
        for q in (-5, -1.7, 1.7, 5): window(m, sx * (W / 2 + .02), 2.0, q, .8, .9, far, sx, 1)
    n = (20, 12, 8)[far]; m.rod((W / 2 + 2.6, -1.5, D / 2 - 2.6), (W / 2 + 2.6, 10.6, D / 2 - 2.6), 2.1, 2.1, n, '#b9b5aa'); m.rod((W / 2 + 2.6, 10.6, D / 2 - 2.6), (W / 2 + 2.6, 12.4, D / 2 - 2.6), 2.2, .3, n, '#8c9496')
    return m


def person(m, x, z, yaw, far, coat, legs, hat, sit=0, y=0., arms=()):      # a plain clean figure facing −z before the turn; arms: where each hand is
    c, s = math.cos(yaw), math.sin(yaw); T = lambda p: (x + p[0] * c - p[2] * s, y + p[1], z + p[0] * s + p[2] * c); n = (10, 7, 5)[far]; h = .52 if sit else .92; skin = '#d9a07a'
    for q in (-.11, .11):
        if sit: m.rod(T((q, h, 0)), T((q * 1.3, h, -.46)), .095, .08, n, legs); m.rod(T((q * 1.3, h, -.46)), T((q * 1.3, .06, -.50)), .08, .06, n, legs); m.ball(*T((q * 1.3, .07, -.58)), .085, '#3a2a20', n, sy=.7)
        else: m.rod(T((q, h, 0)), T((q * 1.25, .06, .02 * q)), .10, .07, n, legs); m.ball(*T((q * 1.25, .07, -.06)), .09, '#3a2a20', n, sy=.7)
    m.rod(T((0, h - .08, 0)), T((0, h + .34, 0)), .175, .20, n, coat); m.rod(T((0, h + .34, 0)), T((0, h + .55, 0)), .20, .10, n, coat); m.ball(*T((0, h + .76, -.01)), .145, skin, n + 2)
    m.lathe(*T((0, h + .82, 0)), [(.25, 0), (.25, .025), (.14, .03), (.125, .15), (.001, .16)], n + 2, hat)
    for q, hand in zip((-1, 1), arms): e = ((q * .30 + hand[0]) / 2 + q * .06, h + .28, hand[2] * .4); m.rod(T((q * .20, h + .46, 0)), T(e), .062, .055, n, coat); m.rod(T(e), T(hand), .055, .042, n, coat); m.ball(*T(hand), .055, skin, 6)
    return T


def band(far):      # a string band on a plank stage beside the road: double bass, banjo, fiddle, guitar; bales to sit on, a string of lamps
    m = M(8); n = 22 if far == 0 else 6; W, D = 6.2, 3.0
    for k in range(n): m.box(-W / 2 + (k + .5) * W / n, .36, 0, W / n * .93, .07, D, hue('#b08a5c', '#8a6840', R01(k)))
    m.box(0, -1.2, -D / 2 + .05, W, 1.56, .10, '#6f4f30'); m.box(0, -1.2, D / 2 - .05, W, 1.56, .10, '#6f4f30')
    for sx in (-1, 1): m.box(sx * (W / 2 - .05), -1.2, 0, .10, 1.56, D, '#6f4f30'); m.rod((sx * (W / 2 - .15), .4, D / 2 - .15), (sx * (W / 2 - .15), 3.3, D / 2 - .15), .06, .05, 6, '#7a5a3a')
    for k in range(12): u = k / 11; y = 3.2 - .55 * math.sin(math.pi * u); m.ball(-W / 2 + .15 + (W - .3) * u, y - .10, D / 2 - .15, .075, '#ffd98a', 6, glow=.9); 
    P = [(-W / 2 + .15 + (W - .3) * u, 3.2 - .55 * math.sin(math.pi * u), D / 2 - .15) for u in np.linspace(0, 1, (12, 7, 3)[far])]
    for a, b in zip(P, P[1:]): m.rod(a, b, .012, .012, 3, '#3a3026')
    for x in (-1.0, 1.15): m.box(x, .43, .35, 1.05, .46, .55, '#d2ab54'); m.box(x - .3, .43, .35, .04, .47, .56, '#a07a34'); m.box(x + .3, .43, .35, .04, .47, .56, '#a07a34')
    y = .43; wood, dk = '#a5561f', '#3a2012'
    T = person(m, -2.35, .30, -.25, far, '#2f4f7a', '#3a3f48', '#4a3a2c', 0, y, ((-.20, 1.42, -.30), (.24, .95, -.36)))      # the double bass
    c = np.array(T((-.02, 0, -.42))); m.add(*body(c, -.25, 1.18, .38, .24, far), rgb(wood), body_i(far)); m.rod(T((-.02, 1.05, -.52)), T((-.02, 1.92, -.44)), .04, .035, 6, dk); m.ball(*T((-.02, 1.95, -.43)), .075, wood, 6)
    T = person(m, -1.0, .30, .05, far, '#b23a2c', '#4a5668', '#d9c08a', 1, y + .0, ((-.42, .96, -.34), (.12, .74, -.32)))      # the banjo
    q = T((.10, .74, -.28)); m.rod(q, T((.085, .74, -.36)), .20, .20, 16 if far == 0 else 8, '#efe8d8'); m.rod(T((.0, .77, -.33)), T((-.68, 1.05, -.36)), .028, .022, 5, dk); m.ring(*T((.085, .74, -.36)), .20, .02, 14, '#b8b8b0', axis=np.array(T((.1, 0, -1))) - np.array(T((0, 0, 0))))
    T = person(m, .15, .05, -.05, far, '#e0b040', '#2f3a4a', '#2f2a26', 0, y, ((-.34, 1.40, -.34), (.30, 1.28, -.34)))      # the fiddle
    c = T((-.10, 1.40, -.24)); m.ball(*c, .13, '#8a3f18', 10, sy=.45); m.rod(c, T((-.42, 1.42, -.38)), .02, .018, 5, dk); m.rod(T((.34, 1.22, -.40)), T((-.22, 1.52, -.28)), .010, .010, 4, '#e8dcc0')
    T = person(m, 1.15, .30, -.10, far, '#4a7a52', '#5a4a3a', '#7a5a3a', 1, y, ((-.48, .98, -.34), (.10, .80, -.36)))      # the guitar
    for x, r_ in ((.16, .22), (-.06, .165)): m.rod(T((x, .76 + (.16 - x) * .2, -.24)), T((x, .76 + (.16 - x) * .2, -.36)), r_, r_, 14 if far == 0 else 7, '#c98a3a')
    m.rod(T((.14, .765, -.365)), T((.14, .765, -.37)), .065, .065, 8, dk); m.rod(T((-.1, .81, -.34)), T((-.76, 1.02, -.36)), .030, .024, 5, dk)
    T = person(m, 2.45, .20, .35, far, '#8a4a7a', '#8a4a7a', '#c8a070', 0, y, ((-.10, 1.28, -.34), (.10, 1.28, -.34)))      # and one who sings
    m.rod(T((0, 0, -.42)), T((0, 1.38, -.42)), .016, .014, 5, '#30343a'); m.ball(*T((0, 1.42, -.40)), .045, '#30343a', 6); return m


def _bass(far):      # a double bass's outline, waisted, as one closed shell
    n = (20, 12, 8)[far]; a = np.linspace(0, 2 * np.pi, n, endpoint=False); yy = np.sin(a); w = np.cos(a) * (1 - .30 * np.exp(-((yy - .10) / .22) ** 2)) * (1 - .22 * np.clip(yy, 0, 1)); return w, yy
def body(at, yaw, high, wide, deep, far):
    w, y = _bass(far); n = len(w); V, N = [], []
    for z, nz in ((-deep / 2, -1), (deep / 2, 1)): V += [(w[i] * wide, high * .5 * (y[i] + 1) + .10, z) for i in range(n)] + [(0, high * .5 + .1, z * 1.35)]; N += [(w[i] * .5, y[i] * .5, nz) for i in range(n)] + [(0, 0, nz)]
    V, N = np.array(V), np.array(N); N /= np.linalg.norm(N, axis=1)[:, None]; c, s = math.cos(yaw), math.sin(yaw); T = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); return V @ T + at, N @ T
def body_i(far):
    n = len(_bass(far)[0]); I = []
    for i in range(n): j = (i + 1) % n; I += [i, n, j, n + 1 + i, n + 1 + j, 2 * n + 1, i, j, n + 1 + j, i, n + 1 + j, n + 1 + i, i, n + 1 + j, j, i, n + 1 + i, n + 1 + j]
    return I


def mill(far):      # a grist mill of weathered boards on a tall stone foot, a shake roof, a big overshot wheel on its road side (−z) with water falling from a flume
    m = M(10); W, D, F, H = 10.5, 7.6, 3.4, 5.6; bd, bdd = '#9a4a34', '#743526'
    m.box(0, -4.5, 0, W + .4, 4.5 + F, D + .4, STONE); r = random_(8)
    if far == 0:
        for k in range(70): sd = r.integers(0, 2); x = r.uniform(-W / 2, W / 2 - .3); yy = r.uniform(-.4, F - .3); m.box(x, yy, -D / 2 - .21, r.uniform(.5, 1.1), r.uniform(.25, .42), .07, hue(STONE, STONED, r.uniform()))
    m.box(0, F, 0, W, H, D, bd); Rf = 3.6
    if far == 0:
        for k in range(1, 30): x = -W / 2 + W * k / 30; [m.box(x, F, sd * (D / 2 + .01), .05, H, .03, bdd) for sd in (-1, 1)]
        for k in range(1, 20): z = -D / 2 + D * k / 20; [m.box(sx * (W / 2 + .01), F, z, .03, H + Rf * (1 - abs(z) / (D / 2)) * .96, .05, bdd) for sx in (-1, 1)]
    for sx in (-1, 1): x = sx * W / 2; m.add([(x, F + H, -D / 2), (x, F + H, D / 2), (x, F + H + Rf, 0)], [(sx, 0, 0)] * 3, rgb(bd), [0, 1, 2, 0, 2, 1])
    for sz in (-1, 1): a, b = (-W / 2 - .6, W / 2 + .6) if sz > 0 else (W / 2 + .6, -W / 2 - .6); slope(m, (a, F + H - .45, sz * (D / 2 + .5)), (b, F + H - .45, sz * (D / 2 + .5)), (b, F + H + Rf, 0), (a, F + H + Rf, 0), SHAKE, SHAKED, far, 9)
    for x in (-3.7, -1.2, 1.3, 3.8):
        for y in (F + 1.0, F + 3.6): window(m, x, y, -D / 2 - .02, .95, 1.2, far)
    for sx in (-1, 1):
        for z in (-1.8, 1.8): window(m, sx * (W / 2 + .02), F + 1.0, z, .95, 1.2, far, sx, 1)
        window(m, sx * (W / 2 + .02), F + 5.2, 0, .9, 1.1, far, sx, 1)
    for sx in (-1, 1): m.box(sx * W / 2, F, -D / 2, .28, H, .28, WHITE)
    # the wheel
    cx, cy, cz, Rw, n = 1.6, 2.3, -D / 2 - 1.35, 3.5, (20, 14, 8)[far]; wd, wdd = '#6a4a30', '#4a3322'
    for z in (cz - .62, cz + .62):
        m.ring(cx, cy, z, Rw, .13, n, wd, axis=(0, 0, 1)); m.ring(cx, cy, z, Rw * .72, .08, n, wd, axis=(0, 0, 1))
        for k in range(8): a = k * math.pi / 4 + .2; m.rod((cx, cy, z), (cx + math.cos(a) * Rw, cy + math.sin(a) * Rw, z), .09, .07, 4, wd)
    for k in range(n): a = 2 * math.pi * k / n; m.box(cx + math.cos(a) * Rw * .88, cy + math.sin(a) * Rw * .88 - .04, cz, .85 * abs(math.cos(a)) + .09, .85 * abs(math.sin(a)) + .09, 1.24, hue(wd, wdd, R01(k)))
    m.rod((cx, cy, cz - .95), (cx, cy, -D / 2), .20, .20, 8, wdd)
    # the flume and the water off its end
    fy = cy + Rw + .35
    for dz in (-.62, .62): m.box(5.9, fy, cz + dz, 9.6, .55, .08, wd)
    m.box(5.9, fy, cz, 9.6, .08, 1.24, wdd); m.box(5.9, fy + .30, cz, 9.6, .05, 1.12, '#7fa3ad', gloss=.8)
    for x in (4.4, 7.4, 10.3): [m.rod((x, -4, cz + dz * 1.4), (x, fy, cz + dz), .13, .11, 5, wd) for dz in (-.55, .55)]; m.rod((x, .3, cz - .7), (x, fy - .3, cz + .6), .07, .07, 4, wd)
    m.box(11.6, -4.5, cz - .2, 2.6, fy + 5.0, 3.4, STONE); m.box(11.6, fy + .5, cz - .2, 2.9, .22, 3.7, STONED); m.box(12.9, -4.5, cz + 2.6, 5.2, fy + 4.4, 5.6, STONED)      # the race comes out of the hillside through a stone head
    m.box(cx, -1.75, cz, 9.0, .10, 3.2, '#4f7480', gloss=.8)      # the wheel turns in a walled pit of water
    for zz in (cz - 1.75, cz + 1.0): m.box(cx, -4.5, zz, 9.6, 3.35, .38, hue(STONE, STONED, .4))
    for xx in (cx - 4.7, cx + 4.7): m.box(xx, -4.5, cz - .3, .38, 3.35, 3.1, hue(STONE, STONED, .6))
    P = [(1.10, fy + .32), (.55, fy + .18), (.05, fy - .55), (-.55, cy + 2.0), (-1.35, cy + .2), (-1.75, cy - 2.4), (-1.75, -1.6)]      # over the top of the wheel and down its far side
    for (x0, y0), (x1, y1) in zip(P, P[1:]): m.quad((x0, y0, cz - .56), (x1, y1, cz - .56), (x1, y1, cz + .56), (x0, y0, cz + .56), '#dfeaee', glow=.12, both=True); m.quad((x0 - .05, y0, cz - .60), (x1 - .05, y1, cz - .60), (x1 + .22, y1, cz - .60), (x0 + .22, y0, cz - .60), '#eef5f6', glow=.15, both=True)
    m.box(W / 2 - 1.6, F, -D / 2 - .06, 1.3, 2.3, .08, bdd); return m


def chapel(far):      # a white country chapel, front −z: clapboard, pointed windows, a red door up two steps, an open belfry and a small spire
    m = M(12); W, D, H, F = 6.6, 11.0, 4.2, .7; R = 3.6
    m.box(0, -2.5, 0, W + .25, 2.5 + F, D + .25, STONE); m.box(0, F, 0, W, H, D, '#ece9e0')
    if far == 0:
        for q in range(1, 14): y = F + H * q / 14; [m.box(0, y, sd * (D / 2 + .01), W + .02, .03, .03, SHADE) for sd in (-1, 1)]; [m.box(sd * (W / 2 + .01), y, 0, .03, .03, D + .02, SHADE) for sd in (-1, 1)]
    for sd in (-1, 1): z = sd * D / 2; m.add([(-W / 2, F + H, z), (W / 2, F + H, z), (0, F + H + R, z)], [(0, 0, sd)] * 3, rgb('#ece9e0'), [0, 1, 2, 0, 2, 1])
    for sx in (-1, 1): a, b = (-D / 2 - .4, D / 2 + .4) if sx > 0 else (D / 2 + .4, -D / 2 - .4); slope(m, (sx * (W / 2 + .4), F + H - .40, a), (sx * (W / 2 + .4), F + H - .40, b), (0, F + H + R, b), (0, F + H + R, a), SLATE, SLATED, far, 9)
    for sx in (-1, 1):
        for z in (-3.4, 0, 3.4): window(m, sx * (W / 2 + .02), F + 1.0, z, .85, 2.0, far, sx, 1, WHITE); m.add([(sx * (W / 2 + .06), F + 3.05, z - .5), (sx * (W / 2 + .06), F + 3.05, z + .5), (sx * (W / 2 + .06), F + 3.75, z)], [(sx, 0, 0)] * 3, rgb(WHITE), [0, 1, 2, 0, 2, 1])
    z = -D / 2; m.box(0, F, z - .06, 1.7, 2.7, .10, WHITE); m.box(-.38, F, z - .12, .72, 2.45, .06, '#a5281f'); m.box(.38, F, z - .12, .72, 2.45, .06, '#a5281f'); m.box(0, F - .25, z - .7, 2.4, .25, 1.4, STONE); m.box(0, F - .5, z - 1.0, 2.8, .25, 2.0, STONED)
    window(m, 0, F + 4.4, z - .03, .9, 1.1, far)
    y, tz = F + H + R - 1.5, z + 1.5; m.box(0, y, tz, 2.3, 2.3, 2.3, '#ece9e0'); m.box(0, y + 2.3, tz, 2.6, .16, 2.6, WHITE)
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(sx * .95, y + 2.4, tz + sz * .95, .26, 1.5, .26, WHITE)
    m.lathe(0, y + 2.65, tz, [(.10, 1.0), (.26, .85), (.36, .35), (.46, .12), (.02, .10)], 10, '#b08a3a', gloss=.7); m.box(0, y + 3.9, tz, 2.6, .16, 2.6, WHITE)
    p = [(-1.35, y + 4.0, tz - 1.35), (1.35, y + 4.0, tz - 1.35), (1.35, y + 4.0, tz + 1.35), (-1.35, y + 4.0, tz + 1.35)]; t = np.array((0, y + 8.6, tz))
    for q in range(4): a, b = np.array(p[q]), np.array(p[(q + 1) % 4]); n = np.cross(t - a, b - a); n /= np.linalg.norm(n); n = n if n[1] > 0 else -n; m.add([a, b, t], [n] * 3, rgb(SLATE), [0, 1, 2, 0, 2, 1])
    m.rod(t - [0, .2, 0], t + [0, .9, 0], .05, .04, 6, '#d8b04a'); m.box(0, y + 9.0, tz, .5, .08, .08, '#d8b04a'); return m


def gazebo(far):      # the green's bandstand: eight white posts, a rail, a red shingled roof, cornstalks and pumpkins at the steps
    m = M(8); n = 8; R_ = 2.7; r = random_(6); P = [(math.cos((q + .5) * math.pi / 4) * R_, math.sin((q + .5) * math.pi / 4) * R_) for q in range(n)]
    m.lathe(0, -1.0, 0, [(R_ + .25, 0), (R_ + .25, 1.55), (.01, 1.56)], 8, '#a9a294')
    for q, (x, z) in enumerate(P):
        m.box(x, .55, z, .17, 2.6, .17, WHITE); a, b = P[q], P[(q + 1) % n]
        if q != 5:
            for y in (.75, 1.45): m.rod((a[0], y, a[1]), (b[0], y, b[1]), .045, .045, 5, WHITE)
            for t in range(1, (7, 4, 0)[far]): u = t / (7, 4, 1)[far]; m.rod((a[0] + (b[0] - a[0]) * u, .75, a[1] + (b[1] - a[1]) * u), (a[0] + (b[0] - a[0]) * u, 1.45, a[1] + (b[1] - a[1]) * u), .022, .022, 4, WHITE)
        m.rod((a[0], 3.12, a[1]), (b[0], 3.12, b[1]), .10, .10, 5, WHITE)
    for q in range(n):
        a, b = [np.array((math.cos((e + .5) * math.pi / 4) * 3.3, 3.05, math.sin((e + .5) * math.pi / 4) * 3.3)) for e in (q, q + 1)]; t = np.array((0, 5.0, 0)); nn = np.cross(t - a, b - a); nn /= np.linalg.norm(nn); nn = nn if nn[1] > 0 else -nn; m.add([a, b, t], [nn] * 3, rgb(hue('#8f3a2c', '#7a2f24', q % 2)), [0, 1, 2, 0, 2, 1])
    m.rod((0, 4.9, 0), (0, 5.7, 0), .09, .03, 6, WHITE)
    for sx in (-1, 1):
        for q in range((9, 5, 2)[far]): x = sx * 1.5 + r.uniform(-.18, .18); m.rod((x, 0, -R_ - .3), (x + r.uniform(-.25, .25), r.uniform(1.7, 2.3), -R_ - .3 + r.uniform(-.2, .2)), .035, .02, 4, hue('#c9a24a', '#a8842f', r.uniform()))
        for q in range((5, 3, 2)[far]): m.ball(sx * 1.6 + r.uniform(-.6, .6), .2, -R_ - .75 + r.uniform(-.2, .2), r.uniform(.17, .27), hue('#e0701c', '#d98a2a', r.uniform()), 9 if far == 0 else 6, sy=.8)
    return m


def firetower(far):      # an old steel lookout tower, a white cab with windows all round under a low red roof, a flag
    m = M(6); H = 21.0; s = '#8c9296'; B, T = 3.2, 1.35; L = (6, 4, 2)[far]; w = lambda y: B + (T - B) * y / H
    for sx in (-1, 1):
        for sz in (-1, 1): m.rod((sx * B, -5 , sz * B), (sx * T, H, sz * T), .15, .11, 5, s)
    for q in range(L):
        y0, y1 = H * q / L, H * (q + 1) / L; a, b = w(y0), w(y1)
        for c, d in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            m.rod((c[0] * b, y1, c[1] * b), (d[0] * b, y1, d[1] * b), .07, .07, 4, s); m.rod((c[0] * a, y0, c[1] * a), (d[0] * b, y1, d[1] * b), .05, .05, 4, s); m.rod((d[0] * a, y0, d[1] * a), (c[0] * b, y1, c[1] * b), .05, .05, 4, s)
    if far < 2:
        for q in range(6): y0, y1, sd = H * q / 6, H * (q + 1) / 6, (-1) ** q; e = w(y1) * .6; m.rod((-e * sd, y0, .3), (e * sd, y1, .3), .09, .09, 4, '#6f7579')
    m.box(0, H, 0, 4.4, .18, 4.4, '#7a6a58'); m.box(0, H + .18, 0, 3.4, 1.0, 3.4, WHITE); m.box(0, H + 1.18, 0, 3.3, 1.15, 3.3, GLASS, gloss=.7)
    for sx in (-1, 0, 1):
        for sd in (-1, 1): m.box(sx * 1.62, H + 1.18, sd * 1.67, .12, 1.15, .10, WHITE); m.box(sd * 1.67, H + 1.18, sx * 1.62, .10, 1.15, .12, WHITE)
    m.box(0, H + 2.33, 0, 3.6, .14, 3.6, WHITE); t = np.array((0, H + 3.9, 0)); e = 2.3; p = [(-e, H + 2.45, -e), (e, H + 2.45, -e), (e, H + 2.45, e), (-e, H + 2.45, e)]
    for q in range(4): a, b = np.array(p[q]), np.array(p[(q + 1) % 4]); n = np.cross(t - a, b - a); n /= np.linalg.norm(n); n = n if n[1] > 0 else -n; m.add([a, b, t], [n] * 3, rgb('#a5382a'), [0, 1, 2, 0, 2, 1])
    for sd in (-1, 1): m.rod((-2.2, H + 1.1, sd * 2.2), (2.2, H + 1.1, sd * 2.2), .04, .04, 4, s); m.rod((sd * 2.2, H + 1.1, -2.2), (sd * 2.2, H + 1.1, 2.2), .04, .04, 4, s)
    m.rod(t, t + [0, 2.6, 0], .045, .03, 5, '#d8d8d0'); return m


def tobacco(far):      # a tall old log barn of the hills: dark squared logs, pale chinking, open sheds on both sides, leaves hung to dry under them
    m = M(6); W, D, H = 7.0, 7.0, 6.2; n = 15
    if far < 2:
        m.box(0, 0, 0, W - .1, H, D - .1, CHINK)
        for k in range(n):
            y = .1 + k * H / n; c = hue('#6a5442', '#4c3b2e', R01(k)); o = .30 if k % 2 else .12
            for sd in (-1, 1): m.box(0, y, sd * D / 2, W + o * 2, H / n * .78, .20, c); m.box(sd * W / 2, y + .02, 0, .20, H / n * .78, D + (.42 - o) * 2, hue('#6a5442', '#4c3b2e', R01(k + 7)))
    else: m.box(0, 0, 0, W + .2, H, D + .2, '#5d4a3a')
    m.box(0, -1.5, 0, W + .3, 1.6, D + .3, STONED); R = 3.0
    for sd in (-1, 1): z = sd * (D / 2 - .02); m.add([(-W / 2, H, z), (W / 2, H, z), (0, H + R, z)], [(0, 0, sd)] * 3, rgb('#5d4a3a'), [0, 1, 2, 0, 2, 1])
    t1, t2 = '#8a5a48', '#6f463a'
    for sx in (-1, 1):
        a, b = (-D / 2 - .5, D / 2 + .5) if sx > 0 else (D / 2 + .5, -D / 2 - .5)
        slope(m, (sx * (W / 2 + .35), H - .30, a), (sx * (W / 2 + .35), H - .30, b), (0, H + R, b), (0, H + R, a), t1, t2, far, 8); slope(m, (sx * (W / 2 + 3.4), 2.7, a), (sx * (W / 2 + 3.4), 2.7, b), (sx * W / 2, 4.6, b), (sx * W / 2, 4.6, a), t1, t2, far, 5)
        for z in (-D / 2, 0, D / 2): m.rod((sx * (W / 2 + 3.1), -1, z), (sx * (W / 2 + 3.1), 2.85, z), .12, .11, 6, '#6a5442')
        m.rod((sx * (W / 2 + 3.1), 2.7, -D / 2 - .3), (sx * (W / 2 + 3.1), 2.7, D / 2 + .3), .09, .09, 5, '#6a5442')
        for k in range((14, 7, 3)[far]):
            z = -D / 2 + .4 + k * (D - .8) / ((14, 7, 3)[far] - 1); m.lathe(sx * (W / 2 + 1.7), 1.75, z, [(.05, 0), (.24, .25), (.16, .9), (.03, 1.25)], 6 if far == 0 else 4, hue('#c28a3a', '#8f5f26', R01(k)))
    m.box(0, 0, -D / 2 - .12, 1.9, 2.5, .08, '#3f3026'); return m


def pumpkins(far):      # a strip of pumpkin field, 9 m of it: two rows of vines, leaves in low mounds, pumpkins lying between
    m = M(3); r = random_(21)
    for z in (-1.0, 1.0):
        for q in range((11, 8, 5)[far]):
            x = -4.5 + 9 * (q + .5) / (11, 8, 5)[far] + r.uniform(-.2, .2); w = r.uniform(.42, .62) * (1, 1.2, 1.6)[far]; m.ball(x, .10, z + r.uniform(-.2, .2), w, hue('#55692c', '#7a7a34', r.uniform()), (9, 7, 5)[far], sy=.42)
            for p in range((5, 0, 0)[far]): a = r.uniform(0, 6.28); d = w * .75; m.lathe(x + math.cos(a) * d, .16, z + math.sin(a) * d, [(.01, .10), (.20, .04), (.24, -.05)], 6, hue('#5f7430', '#8a8a3c', r.uniform()))
    for q in range((15, 12, 7)[far]):
        x, z, w = r.uniform(-4.4, 4.4), (-1.0, 1.0)[q % 2] + r.uniform(-.75, .75), r.uniform(.20, .36); n = (12, 8, 5)[far]
        m.lathe(x, 0, z, [(w * .35, .02), (w * .92, w * .25), (w, w * .62), (w * .82, w * 1.08), (w * .28, w * 1.26), (.03, w * 1.20)], n, hue('#e0701c', '#cf5c18', r.uniform())); m.rod((x, w * 1.18, z), (x + .04, w * 1.6, z), .035, .02, 5, '#5a6a30')
    return m


def firs(far):      # a strip of a Christmas-tree farm, 9 m of it: five young firs in line, clipped to neat cones
    m = M(4); r = random_(33); n = (10, 7, 5)[far]
    for q in range(5):
        x, h = -3.6 + 1.8 * q + r.uniform(-.1, .1), r.uniform(1.7, 2.5); m.rod((x, 0, 0), (x, .35, 0), .06, .06, 5, '#5a4636'); T = (4, 3, 2)[far]
        for t in range(T): u = t / T; y0 = .22 + h * u * .92; w = (.72 - .56 * u) * h * .46; m.lathe(x, y0, 0, [(.02, .10), (w, 0), (w * .93, .06), (w * .42, h * .30), (.02, h * (.42 if t == T - 1 else .34))], n, hue('#35522a', '#577a3a', r.uniform() * .6 + u * .4))
    return m


def haywagon(far):      # an old farm wagon heaped with pumpkins and corn
    m = M(4); n = (16, 10, 6)[far]; r = random_(4); wd = '#8a3a28'
    m.box(0, .85, 0, 3.6, .12, 1.7, '#8a6840')
    for sd in (-1, 1): m.box(0, .97, sd * .85, 3.7, .45, .07, wd); m.box(sd * 1.83, .97, 0, .07, .45, 1.7, wd)
    for x in (-1.2, 1.2):
        for z in (-1.0, 1.0):
            m.ring(x, .56, z, .50, .055, n, '#5a4030', axis=(0, 0, 1)); m.rod((x, .56, z - .1), (x, .56, z + .1), .10, .10, 6, '#3f2c20')
            for k in range(8): a = k * math.pi / 4; m.rod((x, .56, z), (x + math.cos(a) * .5, .56 + math.sin(a) * .5, z), .03, .025, 4, '#5a4030')
    for k in range((26, 16, 8)[far]): x, z = r.uniform(-1.6, 1.6), r.uniform(-.65, .65); q = r.uniform(.2, .32); m.ball(x, 1.15 + .35 * (1 - (x / 1.7) ** 2) * r.uniform(.4, 1.2), z, q, hue('#e0701c', '#d98a2a', r.uniform()), n // 2 + 2, sy=.8)
    m.rod((-1.8, .75, 0), (-4.2, .35, 0), .06, .05, 5, '#8a6840'); return m


def worm(far, L=7.2):      # split rails laid zigzag, no post, no nail; along x, two panels, its ends meet the next
    m = M(2); r = random_(3); s = (5, 4, 3)[far]; n = (6, 5, 3)[far]
    for p in range(2):
        a, b = -L / 2 + p * L / 2, -L / 2 + (p + 1) * L / 2; z0, z1 = (-.55, .55) if p % 2 == 0 else (.55, -.55)
        for k in range(n):
            y = .10 + k * (1.24 / n) + (p % 2) * .62 / n; e = .22; j = r.uniform(-.03, .03); d = np.array([b - a, 0, z1 - z0]) / math.hypot(b - a, z1 - z0) * e
            m.rod((a - d[0], y + j, z0 - d[2]), (b + d[0], y - j, z1 + d[2]), .082 + .012 * (k % 2), .070, s, hue(RAIL, RAILD, R01(k + p * 7)))
    if far < 2:
        for x, z in ((-L / 2, -.55), (0, .55)): m.rod((x - .1, 0, z - .45), (x + .06, 1.55, z + .18), .06, .05, s, RAILD); m.rod((x + .1, 0, z + .45), (x - .06, 1.55, z - .18), .06, .05, s, RAILD)
    return m


def random_(s): return np.random.default_rng(s)


def pastrail(far, L=6.0):      # the estate's pasture fence: posts and three white boards; along x
    m = M(2)
    for x in (-L / 2, 0) if far < 2 else (-L / 2,): m.box(x, -.4, 0, .15, 1.75, .15, WHITE); m.box(x, 1.35, 0, .20, .05, .20, CREAM)
    for y in (.32, .74, 1.14): m.box(0, y, -.09, L, .15, .035, hue(WHITE, SHADE, .2))
    return m


def boardwalk(far, L=6.0):      # grey planks on posts over the rock, a rail on the valley side; along x, the valley at −z
    m = M(3); n = (24, 8, 2)[far]
    for k in range(n): m.box(-L / 2 + (k + .5) * L / n, .62, 0, L / n * (.90 if far == 0 else 1), .06, 1.7, hue(RAIL, RAILD, R01(k) * .7))
    for z in (-.7, .7): m.box(0, .44, z, L, .18, .10, RAILD)
    for x in (-L / 2 + .1, 0):
        for z in (-.8, .8): m.box(x, -2.4, z, .13, 3.0 + (1.15 if z < 0 else 0), .13, RAILD)
    for y in (1.05, 1.40, 1.72): m.box(0, y, -.82, L, .11, .05, hue(RAIL, RAILD, .3))
    return m


def boulder(kind):
    def f(far):
        m = M(5); s = (24, 14, 8)[far]
        if kind == 0: lump(m, (0, 1.5, 0), (3.6, 2.5, 2.7), 4, s, GRAN, LICH, .20, topfrom=.55); lump(m, (3.6, .5, .9), (1.6, 1.2, 1.3), 7, s, GRAND, LICH, .22, topfrom=.6); lump(m, (-3.2, .3, -1.0), (1.2, .9, 1.1), 10, s, GRAN, LICH, .22, topfrom=.6)
        elif kind == 1: lump(m, (0, .9, 0), (3.1, 1.5, 2.3), 13, s, GRAND, LICH, .24, topfrom=.6); lump(m, (-.5, 2.35, .2), (2.3, 1.15, 1.8), 14, s, GRAN, LICH, .24, topfrom=.6); lump(m, (2.7, .5, -.7), (1.5, 1.0, 1.2), 16, s, GRAN, LICH, .24, topfrom=.6)
        else: [lump(m, (x, y, z), r, sd, max(6, s - 6), c, LICH, .22, topfrom=.6) for x, y, z, r, sd, c in ((0, .35, 0, (1.3, .85, 1.1), 19, GRAN), (1.7, .2, .5, (.8, .6, .7), 22, GRAND), (-1.5, .15, -.4, (.9, .55, .8), 25, GRAN), (.4, .1, 1.3, (.55, .42, .5), 28, GRAND))]
        return m
    return f


STEP = [(k * 2.35 - .3, k * 2.75, 5.6 - .45 * k, .5 * math.sin(k * 1.9)) for k in range(6)]      # a little cascade down a bank: each ledge's top, how far back, half its width, how far to one side
def ledges(far):
    m = M(5); s = (20, 12, 7)[far]
    for k, (y, z, w, x) in enumerate(STEP):
        for j, (dx, r_, c) in enumerate(((0, 1.0, GRAN), (-.62, .78, GRAND), (.62, .84, GRAND))): lump(m, (x + dx * w, y - .55 + .45 * abs(dx), z + 1.5 + .5 * abs(dx)), (w * .60 * r_, 1.55, 2.3), 31 + k * 3 + j, s, c, '#5f6b3c', .16, topfrom=.55)
    for k, (x, z, r_) in enumerate(((-4.2, -.8, .9), (3.9, -.9, 1.1), (-2.3, -1.9, .6), (2.0, -2.0, .55))): lump(m, (x, .1, z), (r_ * 1.2, r_ * .8, r_), 60 + k, max(6, s - 6), GRAND, '#5f6b3c', .2, topfrom=.5)
    return m


def veil(far):      # its water, unbroken from the top ledge to the pool: smooth over each ledge, then down in strands of white and grey-blue
    m = M(7); r = random_(17); n = (11, 6, 3)[far]; low = lambda k: (STEP[k - 1][0] + 1.22, STEP[k - 1][3]) if k else (.12, 0)
    for k, (y, z, w, x) in enumerate(STEP):
        top = y + 1.25; y0, x0 = low(k); W, W0 = 1.05 + .10 * (5 - k), 1.05 + .10 * (6 - k); zb = z - 1.15; nx = STEP[k + 1][3] if k < 5 else x
        for j in range(n):
            a, b = -1 + 2 * j / n, -1 + 2 * (j + 1) / n; q = r.uniform(); c = hue('#f1f6f6', '#9dbac3', q * .75); bow = .18 * (1 - a * a)
            m.quad((nx + a * W, top + .02, z + 3.2), (nx + b * W, top + .02, z + 3.2), (x + b * W, top, z - .35), (x + a * W, top, z - .35), hue('#8fb0b8', '#b9d0d5', q), gloss=.7, both=True)
            P = [(x + a * W, x + b * W, top, z - .35), (x + a * W, x + b * W, top - .16, z - .72 - bow), (x + (x0 - x) * .4 + a * W * 1.03, x + (x0 - x) * .4 + b * W * 1.03, (top + y0) / 2, zb + .12 - bow), (x0 + a * W0, x0 + b * W0, y0, zb - bow)]
            for (a0, b0, h0, z0), (a1, b1, h1, z1) in zip(P, P[1:]): m.quad((a0, h0, z0), (b0, h0, z0), (b1, h1, z1), (a1, h1, z1), c, glow=.06, both=True)
        for j in range((14, 6, 0)[far]): m.ball(x0 + r.uniform(-W0, W0), y0 + .03, zb - .2 + r.uniform(-.3, .25), r.uniform(.12, .24), '#f4f8f8', 6, glow=.08, sy=.45)
    m.lathe(0, .02, -1.9, [(.01, .08), (2.6, .08), (3.1, -.1)], (20, 12, 8)[far], '#5f8288', gloss=.8); return m


def hull(m, L, B, H, col, inner, n, k=9):      # an open boat along z, pointed at both ends
    S = [[(math.sin(a) * B / 2 * (1 - abs(t) ** 2.6), .02 + H * (1 - math.cos(a)) ** 1.1 + .30 * abs(t) ** 4 * (1 - math.cos(a)), t * L / 2) for a in np.linspace(-math.pi / 2, math.pi / 2, k)] for t in np.linspace(-1, 1, n)]
    for A, C in zip(S, S[1:]):
        for i in range(k - 1): m.quad(A[i], A[i + 1], C[i + 1], C[i], col, gloss=.5); u = lambda p: (p[0] * .95, p[1] + .025, p[2] * .99); m.quad(u(C[i]), u(C[i + 1]), u(A[i + 1]), u(A[i]), inner)
    for i in (0, k - 1): P = [s[i] for s in S]; [m.rod(a, b, .022, .022, 4, '#d9b98a') for a, b in zip(P, P[1:])]


def canoe(dog=True):
    def f(far):      # a red canoe, a paddle across it, a brown dog on the bow seat looking out
        m = M(3); hull(m, 4.9, .92, .40, '#b8261c', '#caa06c', (15, 9, 5)[far], (11, 7, 5)[far])
        for z in (-1.35, 1.35): m.box(0, .27, z, .78, .035, .24, '#d9b98a')
        m.rod((-.5, .46, .2), (.62, .46, 1.0), .018, .018, 5, '#d9b98a'); m.box(.72, .43, 1.07, .30, .03, .17, '#d9b98a', yaw=-.62)
        if dog:
            s = (12, 8, 6)[far]; F, D_, L_ = '#8a5a30', '#5d3a1e', '#c99a62'; o = (0, .30, -1.30)
            lump(m, (0, o[1] + .28, o[2] + .10), (.145, .26, .17), 31, s, F, None, .04); lump(m, (0, o[1] + .13, o[2] + .20), (.17, .15, .20), 33, s, F, None, .04); m.rod((0, o[1] + .42, o[2] + .04), (0, o[1] + .66, o[2] - .07), .095, .075, s, F)
            lump(m, (0, o[1] + .72, o[2] - .11), (.098, .095, .12), 35, s, F, None, .02); m.rod((0, o[1] + .69, o[2] - .18), (0, o[1] + .67, o[2] - .32), .052, .036, s, L_); m.ball(0, o[1] + .685, o[2] - .325, .020, '#1a1512', 5)
            for x in (-.09, .09): m.rod((x, o[1] + .30, o[2] - .04), (x, o[1] + .01, o[2] - .09), .042, .034, 5, F); lump(m, (x * 1.12, o[1] + .70, o[2] - .06), (.022, .085, .05), 37, 6, D_, None, .02); not far and m.ball(x * .55, o[1] + .755, o[2] - .20, .012, '#15110d', 5, gloss=.8)
            m.ring(0, o[1] + .54, o[2] - .02, .092, .016, 10, '#2f6aa8', (0, .9, -.45), 4)
        return m
    return f


def dock(far):      # a little pier with three canoes drawn up on a rack beside it; along −z into the lake
    m = M(3); n = (22, 8, 2)[far]
    for k in range(n): m.box(0, .38, -4.6 + (k + .5) * 9 / n - 0, 2.2, .06, 9 / n * (.9 if far == 0 else 1), hue(RAIL, RAILD, R01(k) * .8))
    for z in (-4.4, -1.6, 1.4, 4.2):
        for x in (-1.05, 1.05): m.rod((x, -1.6, z), (x, .85 if z < 0 else .45, z), .09, .08, 6, RAILD)
    for x0, c, y in ((3.4, '#b8261c', .55), (3.4, '#2f6a4a', 1.20), (4.7, '#d9a23a', .55), (4.7, '#2f5a8c', 1.20)):
        q = M(1); hull(q, 4.6, .86, .36, c, '#caa06c', (9, 7, 4)[far], (7, 5, 4)[far]); V = np.array(q.V) * [1, -1, 1] + [x0, y + .36, 2.4]; N = np.array(q.N) * [1, -1, 1]; I = q.I; m.add(V, N, np.array(q.C), [i for t in range(0, len(I), 3) for i in (I[t], I[t + 2], I[t + 1])])
    for z in (1.0, 3.8):
        for x in (2.8, 4.05, 5.3): m.box(x, 0, z, .1, 1.75, .1, RAILD)
        for y in (.48, 1.13): m.box(4.05, y, z, 2.6, .08, .08, RAILD)
    return m


def leafball(m, at, R, n, size, cols, seed):      # a clump of leaves, each a small bent card
    r = random_(seed); at = np.array(at, float)
    for k in range(n):
        d = r.normal(size=3); d /= np.linalg.norm(d); p = at + d * R * np.array([1, .75, 1]) * r.uniform(.6, 1.02); t = np.cross(d, r.normal(size=3)); t /= np.linalg.norm(t) + 1e-9; b = np.cross(d, t); s = size * r.uniform(.7, 1.2); N = d * .8 + np.array([0, .45, 0]); c = rgb(cols[k % len(cols)]) * (.62 + .42 * (d[1] * .5 + .5))
        V = [p - t * s, p + b * s * .55, p + t * s, p - b * s * .55]; m.add(V, [N] * 4, c, [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])


def bearbody(m, at, k, far, pose, yaw=0):      # smooth, black, a brown muzzle; facing −z before the turn
    from magic_kit import Blob
    B = Blob(.10)
    if pose == 'sit': B.ball((0, .46, .12), (.36, .44, .36)).ball((0, .82, .02), (.29, .30, .27)).limb([(0, .95, -.05, .20), (0, 1.12, -.14, .19)]).ball((0, 1.20, -.18), (.205, .195, .21)).limb([(0, 1.15, -.34, .105), (0, 1.12, -.49, .070)]); B.both(lambda q: B.limb([(q * .24, .88, -.06, .13), (q * .30, .62, -.34, .10), (q * .20, .74, -.55, .085)]).limb([(q * .24, .26, -.02, .19), (q * .30, .20, -.42, .13), (q * .30, .12, -.58, .10)]).ball((q * .17, 1.37, -.13), (.07, .07, .035)))
    else: B.limb([(0, .30, .10, .27), (0, .85, .02, .25), (0, 1.12, -.02, .19)]).ball((0, 1.32, -.05), (.18, .18, .19)).limb([(0, 1.36, -.20, .095), (0, 1.40, -.33, .065)]); B.both(lambda q: B.limb([(q * .20, 1.02, -.10, .11), (q * .27, 1.30, -.38, .085), (q * .20, 1.44, -.46, .075)]).limb([(q * .18, .28, .02, .15), (q * .28, .22, -.30, .11), (q * .22, .08, -.42, .085)]).ball((q * .15, 1.49, .0), (.062, .062, .032)))
    V, N, F, _ = B.mesh((.055, .10, .19)[far], 0, 1); C = np.tile(rgb('#2a2523'), (len(V), 1)); hy = 1.13 if pose == 'sit' else 1.38; mz = V[:, 2] < (-.37 if pose == 'sit' else -.22); my = np.abs(V[:, 1] - hy) < .13; C[mz & my & (np.abs(V[:, 0]) < .11)] = rgb('#9a6f48'); C *= (.78 + .42 * np.clip(N[:, 1:2] * .5 + .5, 0, 1))
    c, s = math.cos(yaw), math.sin(yaw); T = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]); m.add(V @ T * k + at, N @ T, C, list(F.ravel()))
    e = [(q * .085, hy + .11, -.345 if pose == 'sit' else -.215) for q in (-1, 1)] + [(0, hy + .025, -.555 if pose == 'sit' else -.39)]
    if far < 2:
        for j, p in enumerate(e): p = np.array(p) @ T * k + at; m.ball(*p, (.019 if j < 2 else .034) * k, '#0c0a09', 6, gloss=.9)


def beartree(far):      # an old apple tree hung with red fruit; a black bear sits in the grass before it, her cub climbs the trunk
    m = M(9); s = (9, 6, 4)[far]; B, BD = '#7a6a5c', '#54483e'; r = random_(12)
    m.rod((0, -.5, 0), (.12, 1.1, .02), .36, .27, s, B); m.rod((.12, 1.1, .02), (.05, 1.95, 0), .27, .25, s, B); tips = []
    for a, l, up in ((.2, 2.7, 1.5), (1.35, 2.5, 1.9), (2.6, 2.9, 1.3), (3.7, 2.4, 2.1), (4.9, 2.8, 1.6), (5.7, 2.2, 2.4)):
        p, q = np.array([.05, 1.9, 0]), np.array([math.cos(a) * l * .55, 2.05 + up * .45, math.sin(a) * l * .55]); e = np.array([math.cos(a + .25) * l, 2.1 + up, math.sin(a + .25) * l]); m.rod(p, q, .17, .115, s, B); m.rod(q, e, .115, .05, s, BD); tips += [e, q * .35 + e * .65 + [0, .35, 0]]
        for j in (-1, 1): t = q + np.array([math.cos(a + j * 1.0), .75, math.sin(a + j * 1.0)]) * .95; m.rod(q, t, .065, .03, 4, BD); tips.append(t)
    for k, t in enumerate(tips):
        if t[2] < -.7 and abs(t[0]) < 1.25 and t[1] < 3.6: continue      # the side toward the road stays open: she is to be seen
        leafball(m, t, .78, (70, 26, 11)[far], (.15, .24, .38)[far], ('#8f8f2e', '#b3942f', '#a8762a', '#6f7f2c'), 60 + k)
        if far < 2:
            for j in range(4): d = r.normal(size=3); d /= np.linalg.norm(d); d[2] = -abs(d[2]); m.ball(*(t + d * .74 * [1, .8, 1]), .085, '#c0261c', 6, gloss=.5)
    if far < 2:
        for j in range(16): a = r.uniform(0, 6.28); d = r.uniform(.8, 3.2); m.ball(math.cos(a) * d, .06, math.sin(a) * d, .08, ('#c0261c', '#a83a20')[j % 2], 5)
    bearbody(m, np.array([-1.35, .0, -2.15]), 1.30, far, 'sit', .30); bearbody(m, np.array([.16, .70, -.46]), .72, far, 'climb', math.pi - .35); return m


def baskets(far):      # the orchard: a ladder, crates and baskets of red apples
    m = M(3); r = random_(5)
    for x in (-.28, .28): m.rod((x, 0, .9), (x * .55, 3.4, 0), .035, .03, 5, '#b99a6a')
    for k in range(9): t = (k + .7) / 9.6; m.rod((-.28 + .126 * t, 3.4 * t, .9 - .9 * t), (.28 - .126 * t, 3.4 * t, .9 - .9 * t), .018, .018, 4, '#b99a6a')
    for x, z in ((1.0, .4), (1.65, .1), (1.3, -.5)):
        m.lathe(x, 0, z, [(.24, 0), (.32, .36), (.30, .36), (.25, .3)], (12, 8, 5)[far], '#b08a55'); [m.ball(x + r.uniform(-.19, .19), .35 + r.uniform(0, .06), z + r.uniform(-.19, .19), .06, ('#c0261c', '#d0482a', '#c9a02e')[j % 3], 5) for j in range((13, 5, 2)[far])]
    m.box(-1.2, 0, .2, 1.0, .38, .6, '#a98456'); m.box(-1.15, .38, .25, .95, .34, .55, '#b8946a'); return m


def hangglider(far):      # life.movers: a wide bent wing in red, white and gold, its pilot lying under it; flies toward −z
    m = M(2); S = 5.2; cs = ('#c8322a', '#f2ede0', '#e2a52e', '#f2ede0', '#c8322a', '#2f5a8c'); n = 6 if far < 2 else 2
    for sd in (-1, 1):
        for k in range(n):
            a, b = k / n, (k + 1) / n; f = lambda t: (sd * S * t, .55 * t + .12 * math.sin(t * 3.1), -1.5 + 2.15 * t); g = lambda t: (sd * S * t, .55 * t + .02, .95 + .95 * t - .5 * math.sin(t * 3.1) * (1 - t)); m.quad(f(a), f(b), g(b), g(a), cs[k * 6 // n], both=True)
        m.rod((0, 0, -1.5), (sd * S, .55, .65), .04, .03, 5, '#3a3d40')
    m.rod((0, 0, -1.6), (0, 0, 1.3), .035, .035, 5, '#3a3d40'); [m.rod((0, 0, -.1), (sd * .62, -1.35, -.35), .022, .022, 4, '#3a3d40') for sd in (-1, 1)]; m.rod((-.62, -1.35, -.35), (.62, -1.35, -.35), .022, .022, 4, '#3a3d40')
    s = (10, 7, 5)[far]; m.rod((0, -1.02, -.45), (0, -1.0, 1.15), .19, .12, s, '#2f5a8c'); m.ball(0, -1.0, -.66, .15, '#f2ede0', s); [m.rod((sd * .17, -1.0, -.38), (sd * .3, -1.33, -.36), .055, .045, 5, '#2f5a8c') for sd in (-1, 1)]; return m


KIT = {'lc_manor': manor, 'lc_cabin': cabin, 'lc_barn': barn, 'lc_wornrockf': ledges, 'lc_veil': veil, 'lc_band': band, 'lc_mill': mill, 'lc_firs': firs, 'lc_chapel': chapel, 'lc_gazebo': gazebo, 'lc_firetower': firetower, 'lc_tobacco': tobacco, 'lc_pumpkins': pumpkins, 'lc_haywagon': haywagon, 'lc_worm': worm, 'lc_pastrail': pastrail, 'lc_boardwalk': boardwalk, 'lc_wornrocka': boulder(0), 'lc_wornrockb': boulder(1), 'lc_wornrockc': boulder(2), 'lc_canoe': canoe(True), 'lc_canoeb': canoe(False), 'lc_dock': dock, 'lc_beartree': beartree, 'lc_baskets': baskets}


def write(path, kit, note):
    A = {}
    for k, f in kit.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    p = os.path.join(ROOT, 'models', path); os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': note, 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(path, os.path.getsize(p) // 1024, 'kB', {k: v['triangles'] for k, v in A.items() if '-lod' not in k})


if __name__ == '__main__':
    write('linncove/linncove.json', KIT, 'The Blue Ridge Parkway: the manor, a cabin, split rails, a boardwalk, a bear — tools/linncove/kit.py'); write('life/hangglider.json', {'mv_hangglider': hangglider}, 'A hang glider for life.movers — tools/linncove/kit.py')

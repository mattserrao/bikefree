#!/usr/bin/env python3
"""[london treatment, 23 Dec 2026] What stands in London's streets and lies on its river, a street kit (helpers: tools/pittsburgh_kit.py, tools/london/kit.py; placed by tools/london/life.py). All look out along −z, boats sail along −z.
  li_wall 12 m of the river wall, li_pier its end · li_lamp the river's lamp, li_twin a street's · li_flag a mast with its flag · li_bus, li_cab, li_phone, li_post · li_pub · li_sentry, li_guard, li_warder · li_raven · li_box flowers · li_stop, li_beacon, li_signal
  li_boat, li_barge, li_steamer, li_ship      python3 tools/london/street_kit.py      → models/london/street.json"""
import base64, gzip, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import london.kit as L
from london.kit import GILT, IRON, LITW, M, PALE, P, STONE, WHITE, fig, keep, lx, pane, rgb, turn
GRAN, BLK, RED, NAVY, TEAK = '#a9a69e', '#1d2023', '#b3202a', '#1f2c44', '#7a5232'
L.ASSETS.clear(); L.REACH.clear(); L.FOOT.clear(); L.GLOW.clear()


def wall(far):      # granite, a broad coping, a moulded face down to the water
    m = M(1); lx(m, -6.05, 6.05, -.2, 1.0, -.34, .34, GRAN); lx(m, -6.05, 6.05, 1.0, 1.24, -.48, .48, '#bcb9b0'); m.quad((-6.05, -.2, .34), (-6.05, -7, 1.1), (6.05, -7, 1.1), (6.05, -.2, .34), '#8f8c84', both=True)
    lx(m, -.8, .8, -.2, 1.5, -.6, .6, '#bcb9b0'); lx(m, -1, 1, 1.5, 1.72, -.75, .75, '#c6c3ba')
    if not far: [lx(m, x - .02, x + .02, 0, 1.0, -.36, -.33, '#87847c') for x in (-4.5, -3, -1.8, 1.8, 3, 4.5)]; m.ring(0, -1.6, .72, .34, .07, 10, '#5a4a2c', axis=(0, 0, 1)); m.ball(0, -1.1, .7, .3, '#6b5a34', 7)
    return m
def pier(far): m = M(2); lx(m, -1.4, 1.4, -7, 2.4, -1.4, 1.4, '#bcb9b0'); lx(m, -1.7, 1.7, 2.4, 2.8, -1.7, 1.7, '#c6c3ba'); m.lathe(0, 2.8, 0, [(1.0, 0), (.9, .3), (.2, 1.2), (.1, 1.4)], 8, GRAN); return m
def lampglobe(m, y, r=.36): m.lathe(0, y - .1, 0, [(.2, 0), (.34, .12)], 8, BLK); m.ball(0, y + r, 0, r, '#fff0cf', 10, 1); m.lathe(0, y + 2 * r - .02, 0, [(.2, 0), (.12, .12), (.05, .34)], 6, BLK)
def lamp(far):      # two great fish wound about the foot of the post
    m = M(3); s = 8 if not far else 5; m.lathe(0, 1.7, 0, [(.62, 0), (.62, .18), (.34, .3), (.17, .7), (.12, 1.4), (.1, 4.1), (.16, 4.3)], s, BLK)
    if not far:
        for q in (0, 3.14159):
            p = [(math.cos(q + t * 5.2) * (.44 - .22 * t), 2.0 + 1.9 * t, math.sin(q + t * 5.2) * (.44 - .22 * t)) for t in np.linspace(0, 1, 9)]; [m.rod(a, b, .2 * (1 - i / 9) + .04, .2 * (1 - (i + 1) / 9) + .04, 6, '#2b3034') for i, (a, b) in enumerate(zip(p, p[1:]))]; m.ball(*p[0], .27, '#2b3034', 7)
    lampglobe(m, 6.0, .42); return m
def twin(far):
    m = M(4); s = 7 if not far else 5; m.lathe(0, 0, 0, [(.34, 0), (.34, .5), (.2, .7), (.13, 1.3), (.09, 5.4), (.14, 5.5)], s, BLK); m.rod((-.85, 5.5, 0), (.85, 5.5, 0), .05, .05, 5, BLK)
    for x in (-.85, .85): m.lathe(x, 4.5, 0, [(.1, 0, BLK), (.17, .06, BLK)], 6, BLK); m.lathe(x, 4.56, 0, [(.16, 0), (.27, .62)], 6, '#fff0cf', 1); m.lathe(x, 5.18, 0, [(.32, 0), (.16, .2), (.04, .42)], 6, BLK)
    return m
def union(u, v):      # the flag's colour at u (0–1 along), v (0–1 up)
    x, y = (u - .5) * 2, v - .5
    if abs(y) < .1 or abs(x) < .1: return '#c0202e'
    if abs(y) < .17 or abs(x) < .17: return WHITE
    d = abs(abs(y) - abs(x) * .5); return '#c0202e' if d < .035 else WHITE if d < .1 else '#1f2f6b'
def cloth(m, x, y, w, h, far, k=1):
    nx, ny = (26, 15) if not far else (10, 6); z = lambda u: math.sin(u * 6.5) * .16 * k * w / 3
    for i in range(nx):
        for j in range(ny): u0, u1, v0, v1 = i / nx, (i + 1) / nx, j / ny, (j + 1) / ny; m.quad((x + u1 * w, y + v0 * h - .12 * u1 * w, z(u1)), (x + u0 * w, y + v0 * h - .12 * u0 * w, z(u0)), (x + u0 * w, y + v1 * h - .12 * u0 * w, z(u0)), (x + u1 * w, y + v1 * h - .12 * u1 * w, z(u1)), union((u0 + u1) / 2, (v0 + v1) / 2), .14, both=True)
def flag(far):
    m = M(5); m.lathe(0, 0, 0, [(.24, 0), (.2, .8), (.09, 1.0), (.07, 9.6)], 7 if not far else 4, WHITE); m.ball(0, 9.8, 0, .2, GILT, 7, .3); m.lathe(0, 9.9, 0, [(.05, 0), (.26, .25), (.2, .4), (.02, .62)], 7, GILT, .3); cloth(m, .1, 7.0, 4.4, 2.5, far); return m
def wheels(m, xs, zs, r=.48): [m.lathe(x - .13 * (1 if x > 0 else -1), r, z, [(.02, -.12), (r, -.12), (r, .12), (.02, .13)], 10, '#17181a', axis=(1, 0, 0)) for x in xs for z in zs]
def bus(far):      # a double-decker, closed at the back
    m = M(6); W, D = 2.5, 10.6; lx(m, -W / 2, W / 2, .35, 4.25, -D / 2, D / 2, RED); lx(m, -W / 2 + .12, W / 2 - .12, 4.25, 4.4, -D / 2 + .3, D / 2 - .3, '#d9d6cf'); wheels(m, (-1.12, 1.12), (-3.3, 3.2))
    for q in (-1, 1):
        def s():
            for k in range(6): [(pane(m, -4.2 + 1.68 * k, y, 1.5, 1.0, -.02, '#46525a', .10), pane(m, -4.2 + 1.68 * k, y + .74, 1.4, .2, -.03, '#ffdca4', .8)) for y in (1.35, 3.0)]
            lx(m, -D / 2, D / 2, 2.48, 2.62, -.03, 0, '#e9e2cc')
        n = len(m.V); s(); turn(m, n, 90 * q, -q * W / 2, 0, 0)
    pane(m, 0, 1.3, 2.1, 1.25, -D / 2 - .02, '#2b3a44', .08); pane(m, 0, 3.05, 2.1, 1.0, -D / 2 - .02, '#46525a', .1); pane(m, 0, 2.62, 1.5, .36, -D / 2 - .03, '#ffb53a', .8); [m.box(x, .75, -D / 2 - .02, .3, .2, .05, '#fff4d8', glow=1) for x in (-.9, .9)]; [m.box(x, .8, D / 2 + .02, .2, .3, .05, '#ff3a2a', glow=.9) for x in (-1, 1)]; k = len(m.V); pane(m, 0, 3.05, 1.9, .95, -D / 2 - .02, '#46525a', .1); pane(m, 0, 1.35, 1.7, .95, -D / 2 - .02, '#46525a', .1); lx(m, -1.0, 1.0, 2.45, 2.75, -D / 2 - .03, -D / 2, '#e9e2cc'); lx(m, -1.25, 1.25, .35, .6, -D / 2 - .06, -D / 2, '#2a2c30'); turn(m, k, 180); return m
def cab(far):
    m = M(7); lx(m, -.88, .88, .3, 1.0, -2.25, 2.25, '#262b33'); m.quad((-.8, 1.0, -1.0), (.8, 1.0, -1.0), (.68, 1.82, -.35), (-.68, 1.82, -.35), '#2a3640', .05, .9, both=True); lx(m, -.7, .7, 1.78, 1.86, -.4, 1.7, '#262b33'); [m.quad((x, 1.0, -1.0), (x, 1.0, 1.95), (x * .86, 1.82, 1.6), (x * .86, 1.82, -.35), '#2a3640', .05, .9, both=True) for x in (-.82, .82)]; m.quad((.8, 1.0, 1.95), (-.8, 1.0, 1.95), (-.68, 1.82, 1.6), (.68, 1.82, 1.6), '#2a3640', .05, .9, both=True)
    m.box(0, 1.86, -.2, .6, .17, .22, '#ffb53a', glow=1); m.box(0, .62, -2.27, .7, .34, .06, '#c9ccce', gloss=.6); wheels(m, (-.8, .8), (-1.4, 1.35), .36); [m.ball(x, .82, -2.24, .13, '#fff4d8', 7, .9) for x in (-.6, .6)]; [m.box(x, .7, 2.26, .14, .2, .04, '#ff3a2a', glow=.8) for x in (-.7, .7)]; return m
def phone(far):
    m = M(8); lx(m, -.46, .46, 0, .14, -.46, .46, '#5a5a5a'); [lx(m, i * .4 - .07, i * .4 + .07, .14, 2.25, k * .4 - .07, k * .4 + .07, RED) for i in (-1, 1) for k in (-1, 1)]; lx(m, -.47, .47, 2.2, 2.5, -.47, .47, RED); m.lathe(0, 2.5, 0, [(.56, 0), (.42, .12), (.02, .2)], 4, RED)
    for a in (0, 90, 180, 270):
        n = len(m.V); pane(m, 0, .5, .7, 1.66, -.39, '#ffe9bf', .55); [lx(m, -.36, .36, y, y + .035, -.41, -.38, RED) for y in np.linspace(.5, 2.15, 9 if not far else 4)]; [lx(m, x - .018, x + .018, .5, 2.2, -.41, -.38, RED) for x in (-.22, .22)]; lx(m, -.36, .36, .14, .5, -.4, -.37, RED); pane(m, 0, 2.27, .66, .16, -.48, '#fff6e2', .8); turn(m, n, a)
    return m
def post(far): m = M(9); m.lathe(0, 0, 0, [(.27, 0, BLK), (.27, .16, BLK), (.23, .17, RED), (.23, 1.25, RED), (.3, 1.3, RED), (.3, 1.4, RED), (.12, 1.56, RED), (.01, 1.6, RED)], 12 if not far else 7, RED); m.box(0, 1.08, -.22, .22, .05, .05, BLK); return m
def pub(far):      # a corner house of the old sort: dark green front, gilded fascia, lamps, hanging flowers
    m = M(10); G, H = '#1f3a30', 13.2; W, D = 11, 9; lx(m, -W / 2, W / 2, 0, H, .3, D, '#7d4c3f'); lx(m, -W / 2, W / 2, 0, 4.1, 0, .4, G)
    for x in np.linspace(-W / 2 + .3, W / 2 - .3, 6): lx(m, x - .22, x + .22, 0, 3.4, -.22, .1, '#2b4d40'); m.box(x, 3.1, -.12, .5, .3, .26, GILT, glow=.2)
    for i in range(5):
        x = -W / 2 + .3 + (W - .6) * (i + .5) / 5
        if i == 2: pane(m, x, .1, 1.3, 2.8, -.03, '#3a2418', .1); pane(m, x, 1.4, .9, 1.2, -.05, '#ffd08a', .8)
        else: lx(m, x - .85, x + .85, .3, 1.0, -.1, 0, '#2b4d40'); pane(m, x, 1.05, 1.7, 1.95, -.03, '#ffcf8a', .85); [lx(m, x + e - .03, x + e + .03, 1.05, 3, -.06, 0, G) for e in (-.42, 0, .42)] if not far else None
    lx(m, -W / 2 - .1, W / 2 + .1, 3.4, 4.2, -.34, .1, '#16261f'); lx(m, -W / 2, W / 2, 3.52, 3.58, -.37, -.3, GILT, .35); lx(m, -W / 2, W / 2, 4.04, 4.1, -.37, -.3, GILT, .35); lx(m, -W / 2 - .2, W / 2 + .2, 4.2, 4.42, -.5, .1, PALE)
    for j, y in enumerate((5.3, 8.6)):
        for i in range(4): x = -W / 2 + W * (i + .5) / 4; lx(m, x - .85, x + .85, y - .22, y, .1, .3, PALE); lx(m, x - .85, x + .85, y + 2.1, y + 2.4, .1, .3, PALE); pane(m, x, y, 1.25, 2.1, .26, LITW, .55 if (i + j) % 3 else .08); lx(m, x - .62, x + .62, y + 1.02, y + 1.09, .2, .28, WHITE)
    lx(m, -W / 2 - .2, W / 2 + .2, 11.9, 12.4, -.1, .4, PALE); lx(m, -W / 2, W / 2, H - .2, H + .2, 0, D, '#4a525a'); [lx(m, x - .7, x + .7, H, H + 1.8, 5, 6, '#7d4c3f') for x in (-3.8, 3.8)]
    R = np.random.default_rng(5); C = ('#d6336c', '#e8590c', '#f1c40f', '#c2255c', '#8e44ad', '#ffffff')
    for x in (-4.4, -2.2, 2.2, 4.4): m.rod((x, 4.7, .2), (x, 4.7, -.9), .03, .03, 3, BLK); [m.ball(x + R.normal() * .22, 4.1 + R.normal() * .16, -.85 + R.normal() * .2, .16, C[R.integers(6)] if R.random() < .6 else '#4f7a3a', 5) for _ in range(20 if not far else 6)]
    for x in (-3.3, 0, 3.3): m.lathe(x, 4.55, -.55, [(.12, 0), (.24, .5)], 6, '#ffe2a8', 1); m.lathe(x, 5.05, -.55, [(.28, 0), (.05, .3)], 6, BLK); m.rod((x, 4.5, 0), (x, 4.5, -.55), .03, .03, 3, BLK)
    m.rod((5.2, 6.6, .2), (5.2, 6.6, -1.5), .05, .05, 4, BLK); lx(m, 5.15, 5.25, 5.2, 6.5, -1.45, -.35, '#2b4d8f'); m.lathe(5.1, 5.85, -.9, [(.36, 0), (.36, .24)], 12, GILT, .3, axis=(1, 0, 0)); return m
def sentry(far): m = M(11); [lx(m, a, b, 0, 2.5, c, d, '#3a4650') for a, b, c, d in ((-.6, -.5, -.5, .5), (.5, .6, -.5, .5), (-.6, .6, .4, .5))]; lx(m, -.6, .6, 0, .08, -.5, .5, '#6b7278'); L.pyramid(m, 0, 2.5, 0, 1.4, 1.2, .8, .3, .2, '#3a4650'); lx(m, -.5, .5, .1, 2.5, .36, .4, '#1d2023'); return m
def guard(far):
    m = M(12); s = 8 if not far else 5; [m.rod((x, 0, 0), (x, .86, 0), .1, .11, 6, '#141618') for x in (-.12, .12)]; m.lathe(0, .82, 0, [(.24, 0), (.2, .2), (.27, .55), (.12, .68)], s, '#c0202e'); lx(m, -.23, .23, 1.0, 1.07, -.21, .21, WHITE); m.ball(0, 1.6, 0, .12, '#d9a88a', s); m.lathe(0, 1.62, .02, [(.15, 0), (.19, .14), (.17, .34), (.05, .45)], s, '#141618')
    m.rod((-.3, 1.4, 0), (-.3, .85, 0), .07, .06, 5, '#c0202e'); m.rod((.3, 1.4, 0), (.34, 1.0, -.1), .07, .06, 5, '#c0202e'); m.rod((.34, 1.0, -.12), (.3, .98, -.3), .055, .05, 5, '#c0202e'); m.rod((.32, .75, -.28), (.28, 1.95, -.14), .025, .02, 4, '#3a2a20'); return m
def warder(far):
    m = M(13); s = 8 if not far else 5; m.lathe(0, 0, 0, [(.34, 0, NAVY), (.33, .06, RED), (.27, .75, NAVY), (.25, .8, RED), (.25, .86, RED), (.29, 1.35, NAVY), (.13, 1.5, NAVY)], s, NAVY); m.ball(0, 1.62, 0, .12, '#d9a88a', s); m.lathe(0, 1.68, 0, [(.24, 0, NAVY), (.24, .03, RED), (.13, .05, NAVY), (.13, .2, NAVY), (.01, .24, NAVY)], s, NAVY); m.rod((.34, 0, -.16), (.36, 2.3, -.1), .025, .02, 4, '#6b4a2a'); m.lathe(.36, 2.3, -.1, [(.05, 0), (.09, .15), (.01, .45)], 5, '#b9bec2'); [m.rod((x, 1.36, 0), (x * 1.1, .95, -.14), .07, .06, 5, NAVY) for x in (-.3, .3)]; return m
def raven(far):
    m = M(14); K = '#15171c'; m.lathe(0, .24, .2, [(.02, 0), (.09, .1), (.12, .24), (.08, .4), (.03, .46)], 7, K, axis=(0, .5, -1), gloss=.35); m.ball(0, .5, -.24, .075, K, 7); m.lathe(0, .49, -.29, [(.035, 0), (.005, .13)], 5, '#23262c', axis=(0, -.12, -1)); m.quad((-.05, .26, .2), (.05, .26, .2), (.08, .2, .5), (-.08, .2, .5), K, both=True); [m.rod((x, 0, 0), (x, .22, 0), .012, .012, 3, K) for x in (-.05, .05)]; return m
def box(far):
    m = M(15); R = np.random.default_rng(8); lx(m, -.9, .9, 0, .62, -.4, .4, '#3a4650'); lx(m, -.95, .95, .56, .66, -.45, .45, '#4a5660'); [m.ball(R.uniform(-.75, .75), .72 + R.uniform(0, .22), R.uniform(-.28, .28), .16, ('#c0202e', '#ffffff', '#3f62b0', '#5b8a45', '#4f7a3a')[R.integers(5)], 5) for _ in range(26 if not far else 9)]; return m
def stop(far): m = M(16); m.rod((1.9, 0, 0), (1.9, 3, 0), .05, .05, 5, '#c9ccce'); lx(m, 1.5, 2.3, 2.5, 3.0, -.03, .03, RED); [m.rod((x, 0, z), (x, 2.4, z), .04, .04, 4, '#3a4046') for x in (-1.5, 1.2) for z in (-.5, .6)]; lx(m, -1.7, 1.4, 2.4, 2.52, -.7, .8, RED); m.quad((-1.5, .4, .6), (1.2, .4, .6), (1.2, 2.3, .6), (-1.5, 2.3, .6), '#7f98a6', .1, .8, both=True); lx(m, -1.3, 1.0, .5, .56, .2, .5, '#9a3028'); pane(m, 1.22, .6, .9, 1.6, -.52, '#ffeccb', .6); return m
def beacon(far): m = M(17); [m.lathe(0, .5 * i, 0, [(.055, 0), (.055, .5)], 6, WHITE if i % 2 else BLK) for i in range(6)]; m.ball(0, 3.2, 0, .24, '#ffab2e', 9, 1); return m
def signal(far): m = M(18); m.lathe(0, 0, 0, [(.08, 0), (.06, 2.2)], 6, BLK); lx(m, -.2, .2, 2.1, 3.1, -.12, .14, BLK); [m.ball(0, 2.95 - .3 * i, -.12, .1, c, 7, g) for i, (c, g) in enumerate((('#ff3a2a', 1), ('#5a4418', 0), ('#1f4a34', 0)))]; return m


def hull(m, L_, W, H, col, deck, y0=-.8, bow=.42, sheer=.0, n=12):      # bow at −z; its deck at H
    zs = np.linspace(-L_ / 2, L_ / 2, n + 1); half = lambda z: W / 2 * min(1, ((z + L_ / 2) / (L_ * bow) + .02)) ** .6 * (1 - .22 * max(0, (z - L_ * .3) / (L_ * .2))); top = lambda z: H + sheer * (abs(z) / (L_ / 2)) ** 2
    for a, b in zip(zs, zs[1:]):
        for q in (-1, 1): p = [(q * half(a) * .72, y0, a + (L_ * .03 if a == zs[0] else 0)), (q * half(b) * .72, y0, b), (q * half(b), top(b), b), (q * half(a), top(a), a)]; m.quad(*(p if q > 0 else p[::-1]), col, both=True)
        m.quad((-half(a), top(a) - .3, a), (half(a), top(a) - .3, a), (half(b), top(b) - .3, b), (-half(b), top(b) - .3, b), deck, both=True)
    b = zs[-1]; m.quad((-half(b) * .72, y0, b), (half(b) * .72, y0, b), (half(b), top(b), b), (-half(b), top(b), b), col, both=True); return half, top
def boat(far):      # the river's fast ferry
    m = M(19); [hull(turnless := m, 34, 9, 2.0, '#f2f3f1', '#c9ccce')]; lx(m, -3.9, 3.9, 1.8, 4.6, -8, 14, '#f2f3f1'); lx(m, -3.95, 3.95, 2.6, 3.8, -7.9, 13.6, '#9a8a66', .55); m.quad((-3.8, 4.6, -8), (3.8, 4.6, -8), (2.4, 2.2, -11.4), (-2.4, 2.2, -11.4), '#2a3640', .1, .9, both=True); lx(m, -2.2, 2.2, 4.6, 6.2, -5, 1, '#f2f3f1'); lx(m, -2.25, 2.25, 5.1, 5.8, -5.05, .6, '#2a3640', .1); lx(m, -4.6, 4.6, .9, 1.3, -7, 16.6, '#2b5fa8'); m.box(0, 6.2, 0, .1, 2, .1, WHITE); m.ball(0, 8.3, 0, .16, WHITE, 5, 1); return m
def barge(far): m = M(20); hull(m, 40, 8, 1.6, '#3a4046', '#5a4a3a', bow=.12); lx(m, -3.4, 3.4, 1.4, 2.6, -16, 10, '#8a4a3a'); lx(m, -2.6, 2.6, 1.4, 5, 13, 18, '#e4ddcd'); lx(m, -2.65, 2.65, 3.4, 4.5, 12.9, 17.6, '#ffd694', .4); return m
def steamer(far):      # a paddle steamer that has not moved for years: lit decks, a tall funnel
    m = M(21); hull(m, 58, 9.4, 2.6, '#1f2c44', '#8a6a48', sheer=.6); lx(m, -4, 4, 2.4, 4.8, -14, 20, '#efe9dc'); [pane(m, 0, 0, .01, .01, 0) for _ in range(0)]
    for q in (-1, 1):
        n = len(m.V); [pane(m, x, 3.0, 1.0, 1.1, -.02, LITW, .7) for x in np.arange(-15, 17, 2)]; turn(m, n, 90 * q, -q * 4.0, 0, 3); m.lathe(q * 4.4, 2.6, 2, [(3.0, 0), (3.0, 1.5), (2.7, 1.6)], 14 if not far else 8, '#efe9dc', axis=(q, 0, 0))
    lx(m, -4.4, 4.4, 4.8, 5.0, -15, 21, '#8a6a48'); [m.rod((q * 4.3, 5, z), (q * 4.3, 6.1, z), .04, .04, 3, WHITE) for q in (-1, 1) for z in np.arange(-15, 21, 2.4)]; [lx(m, q * 4.3 - .04, q * 4.3 + .04, 6.05, 6.13, -15, 21, WHITE) for q in (-1, 1)]; m.lathe(0, 5, -3, [(1.2, 0, '#c9a24a'), (1.15, 6, '#c9a24a'), (1.2, 6.1, BLK), (1.15, 8, BLK)], 12 if not far else 8, '#c9a24a'); lx(m, -2, 2, 5, 7.2, -10, -7, TEAK); [m.lathe(0, 2.4, z, [(.2, 0), (.1, 15)], 5, TEAK) for z in (-20, 16)]
    p = [(0, 4, -28)] + [(0, 17.3 - 3 * (1 - ((z + 2) / 18) ** 2), z) for z in np.linspace(-20, 16, 13)] + [(0, 4, 28)]; [m.ball(*(np.array(a) + (np.array(b) - a) * t), .13, '#ffe0a0', 4, 1) for a, b in zip(p, p[1:]) for t in ((0, .5) if not far else (0,))]; return m
def ship(far):      # a three-master under topsails
    m = M(22); half, top = hull(m, 50, 9.6, 3.6, '#23262b', '#a5794e', sheer=1.3); 
    for q in (-1, 1): [m.quad(*(p if q > 0 else p[::-1]), '#e9dfc6', both=True) for a, b in zip(np.linspace(-22, 24, 10), np.linspace(-22, 24, 10)[1:]) for p in [[(q * half(a) * 1.01, top(a) - 1.5, a), (q * half(b) * 1.01, top(b) - 1.5, b), (q * half(b) * 1.015, top(b) - .7, b), (q * half(a) * 1.015, top(a) - .7, a)]]]
    m.rod((0, 4.4, -23), (0, 8.4, -36), .32, .14, 6, TEAK); lx(m, -3.2, 3.2, 3.2, 5.4, 15, 23, TEAK); lx(m, -2, 2, 3.2, 4.8, -4, 4, TEAK)
    for z, h in ((-13, 36), (1, 40), (14, 33)):
        m.lathe(0, 3, z, [(.42, 0), (.34, h * .5), (.12, h)], 7 if not far else 4, TEAK)
        n0 = len(m.V)
        for k, (y, w) in enumerate(((.30, 8.6), (.52, 7.4), (.72, 5.8), (.88, 4.0))):
            Y = 3 + h * y; m.rod((-w, Y, z - .4), (w, Y, z - .4), .15, .15, 4, TEAK)
            if k:      # the sail between this yard and the one below, blown forward
                w0, y0 = ((8.6, .30), (7.4, .52), (5.8, .72))[k - 1]; Y0 = 3 + h * y0 + .3; nx, ny = (6, 4) if not far else (3, 2); p = lambda i, j: ((i / nx - .5) * 2 * (w0 + (w - w0) * j / ny) * .94, Y0 + (Y - Y0 - .2) * j / ny, z - .5 - 1.9 * math.sin(j / ny * 3.14159) * (1 - ((i / nx - .5) * 2) ** 2 * .6)); [m.quad(p(i + 1, j), p(i, j), p(i, j + 1), p(i + 1, j + 1), '#efe3c8' if (i + j) % 2 else '#e8dabc', .16, both=True) for i in range(nx) for j in range(ny)]
        c, s_ = math.cos(.75), -math.sin(.75)      # (her yards are braced round: from the bank the sails show their faces, not their edges)
        for i in range(n0, len(m.V)): u, v, w_ = m.V[i]; w_ -= z; m.V[i] = np.array([u * c + w_ * s_, v, w_ * c - u * s_ + z]); u, v, w_ = m.N[i]; m.N[i] = np.array([u * c + w_ * s_, v, w_ * c - u * s_])
        [m.rod((q * 4.7, 3.8, z + e), (0, 3 + h * .62, z), .05, .04, 3, '#2a2622') for q in (-1, 1) for e in ((-1.4, 0, 1.4) if not far else (0,))]
    for z0, y0, z1, y1 in ((-35, 8.2, -13, 27), (-30, 6.8, -13, 21)): m.add([(0, y0, z0), (0, y1, z1), (.5, y0 + 2.4, z1 - .6)], [(1, 0, 0)] * 3, rgb('#efe3c8'), [0, 1, 2, 0, 2, 1], .16)
    n = len(m.V); cloth(m, 0, 11, 5, 2.8, far); turn(m, n, 90, 0, 0, 25.2); m.rod((0, 5, 25), (0, 14.2, 25.6), .08, .06, 4, TEAK); [m.ball(x, 5.2, z, .2, '#ffe0a0', 5, 1) for x, z in ((-3.4, 18), (3.4, 18), (0, -22))]; return m


def main():
    for n, f, r, o in (('wall', wall, 620, {}), ('pier', pier, 620, {}), ('lamp', lamp, 520, {'glow': [17, '#ffdca8', 1.1]}), ('twin', twin, 460, {'glow': [17, '#ffdca8', 1.05]}), ('flag', flag, 760, {}), ('bus', bus, 460, {'foot': 1}), ('cab', cab, 340, {'foot': 1}), ('phone', phone, 260, {'foot': 1, 'glow': [5, '#ffdfae', .7]}), ('post', post, 200, {'foot': 1}),
                       ('pub', pub, 620, {'glow': [13, '#ffc880', 1.1]}), ('sentry', sentry, 260, {'foot': 1}), ('guard', guard, 260, {'foot': 1}), ('warder', warder, 260, {'foot': 1}), ('raven', raven, 110, {'foot': .6}), ('box', box, 240, {'foot': 1}), ('stop', stop, 260, {'glow': [6, '#ffe6c0', .7]}), ('beacon', beacon, 260, {'glow': [6, '#ffb04a', .7]}), ('signal', signal, 240, {}),
                       ('boat', boat, 2200, {}), ('barge', barge, 1800, {}), ('steamer', steamer, 2000, {'glow': [26, '#ffd694', .8]}), ('ship', ship, 3000, {})): keep(f'li_{n}', f, r, **o)
    was = json.load(open(P('models/paris/street.json')))      # (plain things any city has, as Paris drew them: tools/paris/street_kit.py)
    for n in ('hatch', 'sedan', 'suv', 'bikes', 'cafe', 'scooter', 'bench', 'borne'): L.ASSETS[n], L.REACH[n], L.FOOT[n] = was['assets'][n], was['reach'].get(n, 220), was.get('foot', {}).get(n, 1); L.GLOW.update({n: was['glow'][n]} if n in was.get('glow', {}) else {})
    os.makedirs(P('models/london'), exist_ok=True); out = P('models/london/street.json'); json.dump({'format': 'street-kit-2', 'note': "London's streets and river: tools/london/street_kit.py", 'assets': L.ASSETS, 'glow': L.GLOW, 'reach': L.REACH, 'foot': L.FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, q in L.ASSETS.items(): print(f'{n:12}', *[len(base64.b64decode(w.get('i') or w['j'])) // 6 for w in q], end='  |  ')
    print('\n', os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), mtime=0)) // 1024, 'KB zipped')

    from pack_kit import pack; pack(out)


if __name__ == '__main__': main()

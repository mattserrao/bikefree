#!/usr/bin/env python3
"""Everything old that stands beside the road, in numpy, two levels each, as one street kit (scene roadKit: one draw). y up, front −z. Our own designs, from what is known of Dutch farms on the Hudson. [sleepy hollow, 28 Dec 2026]
  python3 tools/sleepyhollow/street_kit.py [-v]      → models/sleepyhollow/street.json"""
import colorsys, gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools/pghoakland')]
from pittsburgh_kit import M, rgb, two, grow
EXTRA, REACH, FOOT, GLOW = {}, {}, {}, {}
def thing(name, reach=300, foot=0.0):
    def d(f): EXTRA[name] = f; REACH[name] = reach; FOOT[name] = foot; return f
    return d
tint = lambda h, k: '#%02x%02x%02x' % tuple(int(max(0, min(255, v * k))) for v in rgb(h))
mix = lambda a, b, t: '#%02x%02x%02x' % tuple(int(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))
STONE, STONED, WHITE, CREAM, RED, BLUE, SHAKE, SHAKED, WOOD, WOODD, LIT, TRIM = '#9a8f7e', '#6f665a', '#ded8c8', '#cfc3a6', '#7a3a2c', '#51626a', '#6a6054', '#4f473e', '#8a7a66', '#5f5344', '#ffa040', '#e8e2d2'
_quad = M.quad
def _safe(s, a, b, c, d, *o, **k):      # (a triangle given as a quad whose last corner is its first had no normal and shone white)
    if tuple(a) == tuple(d) or tuple(a) == tuple(b): a, b, c, d = b, c, d, a
    _quad(s, a, b, c, d, *o, **k)
M.quad = _safe
R01 = lambda k: (k * .6180339 + .137) % 1


def window(m, x, y, z, w, h, far, lit=.9, turn=0, shut=None, face=-1):
    """a sash of small panes in a wall that faces −z (turn 0) or ±x (turn 1, face its side)"""
    B = (lambda a, b, c, W, H_, D, col, **o: m.box(x + a, y + b, z + face * c, W, H_, D, col, **o)) if not turn else (lambda a, b, c, W, H_, D, col, **o: m.box(x + face * c, y + b, z + a, D, H_, W, col, **o))
    B(0, -.07, .02, w + .2, h + .14, .06, TRIM); B(0, 0, .05, w, h, .04, LIT if lit else '#28303a', glow=lit)
    if not far:
        for k in (-.25, 0, .25): B(k * w, 0, .08, .035, h, .02, WOODD)
        for k in (.25, .5, .75): B(0, k * h - .015, .08, w, .03, .02, WOODD)
    if shut: [B(s * (w * .75 + .06), -.04, .05, w * .46, h + .08, .05, shut) for s in (-1, 1)]
def splitdoor(m, x, z, far, col, open_=False, lit=1):
    m.box(x, 0, z - .03, 1.35, 2.3, .08, TRIM); m.box(x, .08, z - .07, 1.08, .98, .06, col); m.box(x, 1.12, z - .06, 1.08, .92, .05, LIT if open_ else col, glow=.95 if open_ else 0); m.box(x, 2.08, z - .07, 1.08, .20, .05, LIT, glow=lit); m.box(x, 1.04, z - .10, 1.12, .06, .06, WOODD); m.box(x, -.25, z - .75, 2.0, .3, 1.3, STONE)
    if open_ and not far: m.box(x - .95, 1.12, z - .32, .06, .92, .6, col)
def roof(m, W, D, H, far, up=1.0, flare=.9, col=SHAKE):
    """a Dutch gambrel along x: steep below, low above, its foot flared out over the front"""
    d = D / 2; P = [(-d - flare, H - .22), (-d - .15, H + .12), (-d * .52, H + 2.35 * up), (0, H + 3.25 * up), (d * .52, H + 2.35 * up), (d + .15, H + .12), (d + flare * .7, H - .22)]; w = W / 2 + .28
    for i, ((a, b), (c, e)) in enumerate(zip(P, P[1:])):
        n = 1 if far else max(1, int(math.hypot(c - a, e - b) / .42))
        for j in range(n):
            t0, t1 = j / n, (j + 1) / n; k = .90 + .15 * R01(i * 9 + j); lift = 0 if far else .035
            m.quad((-w, b + (e - b) * t0 + lift, a + (c - a) * t0), (-w, b + (e - b) * t1, a + (c - a) * t1), (w, b + (e - b) * t1, a + (c - a) * t1), (w, b + (e - b) * t0 + lift, a + (c - a) * t0), tint(col, k), both=True)
    return P
def gables(m, W, D, H, far, col, up=1.0, lit=1):
    d = D / 2; w = W / 2; Q = [(-d, H), (-d * .52, H + 2.27 * up), (0, H + 3.17 * up), (d * .52, H + 2.27 * up), (d, H)]
    for s in (-1, 1):
        for (a, b), (c, e) in zip(Q, Q[1:]): m.quad((s * w, H, a), (s * w, H, c), (s * w, e, c), (s * w, b, a), col, both=True)
        for q in (-.28, .28): window(m, s * w, H + .55, q * D, .7, 1.0, far, lit if q > 0 else 0, turn=1, face=s)
        if not far: [m.box(s * (w + .012), H + .28 * j, 0, .02, .03, 2 * (d - .29 * j * .55 - .1), tint('#8a8474', .8)) for j in range(1, 8)]
def chimney(m, x, y, h=1.7): m.box(x, y, 0, .9, h, .75, '#7d5a48'); m.box(x, y + h, 0, 1.05, .16, .9, '#6a4a3a')
def coursed(m, W, H, D, far, a=STONE, b=STONED, y0=-1.2, seed=1):
    """a wall of rough stone: every stone its own size and tone, on the front and both ends"""
    m.box(0, y0, 0, W, H - y0, D, a)
    if far: return
    R = np.random.default_rng(seed)
    for side in range(3):
        L = W if side == 0 else D; y = 0.0
        while y < H - .12:
            h = min(H - y, R.uniform(.26, .44)); x = -L / 2
            while x < L / 2 - .05:
                w = min(L / 2 - x, R.uniform(.35, .95)); c = mix(a, b, R.uniform(0, .75)); e = R.uniform(.02, .05); u = x + w / 2
                if side == 0: m.quad((x + .015, y + .015, -D / 2 - e), (x + .015, y + h - .015, -D / 2 - e), (x + w - .015, y + h - .015, -D / 2 - e), (x + w - .015, y + .015, -D / 2 - e), c, both=True)
                else: s = 1 if side == 1 else -1; m.quad((s * (W / 2 + e), y + .015, x + .015), (s * (W / 2 + e), y + h - .015, x + .015), (s * (W / 2 + e), y + h - .015, x + w - .015), (s * (W / 2 + e), y + .015, x + w - .015), c, both=True)
                x += w
            y += h
def boards(m, W, H, D, far, col):
    m.box(0, -1.2, 0, W, H + 1.2, D, col); m.box(0, -1.2, 0, W + .16, 1.55, D + .16, STONED)
    if not far:
        for j in range(int(H / .24)): y = .36 + j * .24; [m.box(0, y, -D / 2 - .012, W, .025, .03, tint(col, .78)), m.box(-W / 2 - .012, y, 0, .03, .025, D, tint(col, .78)), m.box(W / 2 + .012, y, 0, .03, .025, D, tint(col, .78))] if y < H else None
def house(kind):
    W, D, H, stone, col, door, shut = [(12.5, 8.2, 3.0, 1, STONE, '#33483c', '#33483c'), (10.5, 7.6, 2.9, 0, WHITE, '#6a2a22', '#3b4a52'), (9.0, 7.4, 2.9, 0, '#8d4a38', '#33483c', None), (11.0, 7.8, 3.0, 1, '#a49a88', '#3b4a52', '#6a2a22'), (9.6, 7.2, 2.9, 0, '#8f8468', '#39424a', '#39424a')][kind]
    def f(far):
        m = M(40 + kind); coursed(m, W, H, D, far, col, STONED, seed=kind + 3) if stone else boards(m, W, H, D, far, col); gables(m, W, D, H, far, tint(WHITE, .9) if stone else col); roof(m, W, D, H, far); chimney(m, -W / 2 + .7, H + 2.2); chimney(m, W / 2 - .7, H + 2.2) if kind in (0, 3) else None
        splitdoor(m, 0 if kind != 2 else -1.6, -D / 2, far, door, open_=kind in (0, 1))
        for x in ((-W * .36, -W * .19, W * .19, W * .36) if W > 10 else (-W * .34, W * .20, W * .37)): window(m, x, .95, -D / 2, .95, 1.4, far, 1 if R01(kind * 7 + x) > .25 else 0, shut=shut)
        for s in (-1, 1): window(m, s * W / 2, .95, 0, .95, 1.4, far, .9, turn=1, face=s)
        for x in (-W * .27, W * .27):      # dormers' small lit eyes in the roof
            m.box(x, H + .55, -D / 2 + .62, 1.2, 1.25, 1.3, WHITE); m.quad((x - .75, H + 1.75, -D / 2 - .15), (x, H + 2.25, -D / 2 - .15), (x, H + 2.25, -D / 2 + 1.6), (x - .75, H + 1.75, -D / 2 + 1.6), SHAKED, both=True); m.quad((x + .75, H + 1.75, -D / 2 - .15), (x, H + 2.25, -D / 2 - .15), (x, H + 2.25, -D / 2 + 1.6), (x + .75, H + 1.75, -D / 2 + 1.6), SHAKED, both=True); window(m, x, H + .72, -D / 2 - .03, .7, .9, far, .85)
        return m
    return f
for i, n in enumerate(('sh_stonehouse', 'sh_whitehouse', 'sh_redhouse', 'sh_greyhouse', 'sh_tanhouse')): thing(n, 900, 1.0)(house(i))
@thing('sh_barn', 900, 1.0)
def barn(far):
    """the Dutch barn: low walls, a great roof, wagon doors in its gable wide open and lit"""
    m = M(60); W, D, H = 13.5, 14.5, 3.2; col = '#6e4a38'; m.box(0, -1.2, 0, W, H + 1.2, D, col); P = [(-W / 2 - .5, H - .3), (0, H + 7.2), (W / 2 + .5, H - .3)]
    for (a, b), (c, e) in zip(P, P[1:]):
        n = 1 if far else 14
        for j in range(n): t0, t1 = j / n, (j + 1) / n; m.quad((a + (c - a) * t0, b + (e - b) * t0 + .03, -D / 2 - .5), (a + (c - a) * t1, b + (e - b) * t1, -D / 2 - .5), (a + (c - a) * t1, b + (e - b) * t1, D / 2 + .5), (a + (c - a) * t0, b + (e - b) * t0 + .03, D / 2 + .5), tint(SHAKE, .90 + .14 * R01(j)), both=True)
    for s in (-1, 1): m.quad((-W / 2, H, s * D / 2), (0, H + 6.9, s * D / 2), (0, H + 6.9, s * D / 2), (W / 2, H, s * D / 2), col, both=True)
    z = -D / 2
    if not far: [m.box(x, 0, z - .02, .04, H + (1 - abs(x) / (W / 2)) * 6.7, .05, tint(col, .76)) for x in np.arange(-W / 2 + .45, W / 2, .55) if abs(x) > 2.1 or True]
    m.box(0, 0, z - .06, 4.2, 4.2, .10, LIT, glow=.62); m.box(0, 4.2, z - .10, 4.7, .28, .16, WOODD); [m.box(s * 3.2, 0, z - .16, 2.1, 4.2, .12, '#54382a') for s in (-1, 1)]; [m.box(s * .9, 0, z - .10, .16, 4.2, .06, '#7a5030') for s in (-1, 1)]; m.box(0, 2.6, z - .10, 4.2, .14, .06, '#7a5030')
    [m.ball(-1.4 + .7 * i, .35 + .22 * (i % 2), z - .5, .36, '#c9a24a', 7) for i in range(5)]; m.box(0, H + 3.2, z - .06, 1.1, 1.1, .08, '#2a2420'); return m
@thing('sh_manor', 1400, 1.0)
def manor(far):
    """the stone manor house by the mill: three storeys of whitewashed rubble, small windows"""
    m = M(61); W, D, H = 17.0, 9.5, 6.4; coursed(m, W, H, D, far, '#cfc8b6', '#a59d8a', seed=8); d = D / 2
    for (a, b), (c, e) in zip([(-d - .5, H - .1), (0, H + 4.2)], [(0, H + 4.2), (d + .5, H - .1)]): m.quad((-W / 2 + 0, b, a), (-W / 2 + 2.4 * (1 if e > b else 0) + (2.4 if b > e else 0) * 0, e, c), (W / 2 - (2.4 if e > b else 0), e, c), (W / 2, b, a), SHAKE, both=True) if e > b else m.quad((-W / 2 + 2.4, b, a), (-W / 2, e, c), (W / 2, e, c), (W / 2 - 2.4, b, a), SHAKE, both=True)
    for s in (-1, 1): k = len(m.V); m.quad((s * W / 2, H - .1, -d - .5), (s * (W / 2 - 2.4), H + 4.2, 0), (s * (W / 2 - 2.4), H + 4.2, 0), (s * W / 2, H - .1, d + .5), SHAKE, both=True); chimney(m, s * 4.6, H + 3.2, 2.2)
    for j, y in enumerate((.9, 3.8)):
        for i in range(6): window(m, -W * .41 + i * W * .164, y, -d, .95, 1.5, far, 1 if (i * 3 + j) % 4 else 0) if not (j == 0 and i in (2, 3)) else None
        [window(m, s * W / 2, y, q, .9, 1.4, far, 1, turn=1, face=s) for s in (-1, 1) for q in (-2.2, 2.2)]
    splitdoor(m, 0, -d, far, '#33483c', open_=True); m.box(0, 2.6, -d - .9, 3.2, .16, 2.0, WOODD); [m.box(s * 1.4, 0, -d - 1.7, .18, 2.6, .18, TRIM) for s in (-1, 1)]; return m
@thing('sh_mill', 1200, 1.0)
def mill(far):
    """the grist mill: grey boards on a stone foot, its door and hoist to the road; the wheel turns on its right end (sh_wheel)"""
    m = M(62); W, D, H = 9.5, 11.0, 6.2; boards(m, W, H, D, far, '#8c8576'); coursed(m, W + .5, 1.5, D + .5, far, seed=5, y0=-3.0); w = W / 2
    for a, b, c, e in ((-w - .5, H - .3, 0, H + 4.4), (0, H + 4.4, w + .5, H - .3)):
        n = 1 if far else 12
        for j in range(n): t0, t1 = j / n, (j + 1) / n; m.quad((a + (c - a) * t0, b + (e - b) * t0 + .03, -D / 2 - .6), (a + (c - a) * t1, b + (e - b) * t1, -D / 2 - .6), (a + (c - a) * t1, b + (e - b) * t1, D / 2 + .5), (a + (c - a) * t0, b + (e - b) * t0 + .03, D / 2 + .5), tint(SHAKE, .90 + .14 * R01(j)), both=True)
    for s in (-1, 1): m.quad((-w, H, s * D / 2), (0, H + 4.1, s * D / 2), (0, H + 4.1, s * D / 2), (w, H, s * D / 2), '#8c8576', both=True)
    splitdoor(m, 0, -D / 2 - .26, far, '#5a3a2a', open_=True); [window(m, x, y, -D / 2, .9, 1.2, far, 1) for x, y in ((-2.8, 1.6), (2.8, 1.6), (-2.3, 4.2), (2.3, 4.2))]; [window(m, s * w, y, q, .9, 1.2, far, 1, turn=1, face=s) for s in (-1, 1) for y in (1.7, 4.2) for q in (-3, 1)]
    m.box(0, 4.0, -D / 2 - .05, 1.3, 1.9, .10, LIT, glow=.6); m.box(0, H + 3.0, -D / 2 - .9, .2, .22, 1.8, WOODD); m.rod((0, H + 3.0, -D / 2 - 1.6), (0, 3.4, -D / 2 - 1.6), .025, .025, 4, '#b9a888'); m.ball(0, 3.1, -D / 2 - 1.6, .42, '#cbb98f', 7); return m
@thing('sh_wheel', 900)
def wheel(far):
    """turns in the plane it faces: 5.4 m across, buckets round its rim, wet"""
    m = M(63); r, w, n = 2.7, 1.3, 12 if far else 22; col = '#5b5040'
    for s in (-1, 1):
        for i in range(n): a, b = i / n * 6.2832, (i + 1) / n * 6.2832; m.rod((math.cos(a) * r, math.sin(a) * r, s * w / 2), (math.cos(b) * r, math.sin(b) * r, s * w / 2), .11, .11, 4, col)
        for i in range(8): a = i / 8 * 6.2832; m.rod((0, 0, s * w / 2), (math.cos(a) * r, math.sin(a) * r, s * w / 2), .08, .07, 4, col)
    for i in range(n): a = i / n * 6.2832; c, q = math.cos(a), math.sin(a); m.quad((c * r, q * r, -w / 2), (c * r, q * r, w / 2), (math.cos(a + .16) * (r - .5), math.sin(a + .16) * (r - .5), w / 2), (math.cos(a + .16) * (r - .5), math.sin(a + .16) * (r - .5), -w / 2), tint('#7d7260', .8 + .4 * R01(i)), both=True)
    m.rod((0, 0, -w), (0, 0, w), .20, .20, 8, '#3a332a'); return m
@thing('sh_school', 900, 1.0)
def school(far):
    """"a low building of one large room, rudely constructed of logs; the windows partly glazed, and partly patched with leaves of old copybooks" """
    m = M(64); W, D, H = 9.0, 6.4, 2.7
    m.box(0, -1, 0, W - .1, H + 1, D - .1, '#4a4034')
    for j in range(9):
        y = .15 + j * .30; c = tint('#7c6a54', .82 + .3 * R01(j)); [m.rod((-W / 2 - .3, y, s * D / 2), (W / 2 + .3, y, s * D / 2), .16, .15, 5 if far else 8, c) for s in (-1, 1)]; [m.rod((s * W / 2, y + .13, -D / 2 - .3), (s * W / 2, y + .13, D / 2 + .3), .15, .16, 5 if far else 8, c) for s in (-1, 1)]
    d = D / 2
    for a, b, c, e in ((-d - .7, H - .2, 0, H + 2.5), (0, H + 2.5, d + .6, H - .2)):
        n = 1 if far else 7
        for j in range(n): t0, t1 = j / n, (j + 1) / n; m.quad((-W / 2 - .5, b + (e - b) * t0 + .05, a + (c - a) * t0), (-W / 2 - .5, b + (e - b) * t1, a + (c - a) * t1), (W / 2 + .5, b + (e - b) * t1, a + (c - a) * t1), (W / 2 + .5, b + (e - b) * t0 + .05, a + (c - a) * t0), tint(SHAKE, .88 + .16 * R01(j + 4)), both=True)
    for s in (-1, 1): m.quad((s * W / 2, H, -d), (s * W / 2, H + 2.35, 0), (s * W / 2, H + 2.35, 0), (s * W / 2, H, d), '#6a5a48', both=True)
    m.box(0, 0, -d - .14, 1.15, 2.1, .10, '#4a3a2c'); [window(m, x, .95, -d - .13, 1.15, 1.0, far, .75 if x < 0 else 0) for x in (-2.7, 2.7)]; m.box(2.95, 1.0, -d - .24, .45, .5, .02, '#d8cfb4'); m.box(W / 2 - .9, 0, d * .2, 1.1, H + 3.0, 1.1, STONED); m.lathe(0, H + 2.4, 0, [(.02, 1.0), (.18, .85), (.24, .55), (.34, .42)], 8, '#8a7a4a'); return m
@thing('sh_churchlit', 2600, 1.0)
def churchlit(far):
    import importlib.util; s = importlib.util.spec_from_file_location('sh_kit', os.path.join(ROOT, 'tools/sleepyhollow/kit.py')); k = importlib.util.module_from_spec(s); s.loader.exec_module(k); return k.church(far)


# ---- what makes a farm, a lane, a churchyard
@thing('sh_rail', 420)
def rail(far):
    """6 m of split-rail fence, its posts leaning a little"""
    m = M(70); [m.box(x, -.5, 0, .16, 1.85 + .1 * R01(i), .14, tint('#8d8371', .8 + .25 * R01(i)), yaw=.2 * R01(i)) for i, x in enumerate((-3, 0))]
    for j, y in enumerate((.38, .74, 1.08)):
        for a in (-3, 0): k = .05 * (R01(j * 3 + a) - .5); m.rod((a - .1, y + k, .03), (a + 3.1, y - k, -.03), .065, .05, 4 if far else 6, tint('#9a907d', .82 + .3 * R01(j * 2 + a + 5)))
    return m
def chunk(m, x, y, z, w, h, d, col, R, n=6):
    """one field stone: six sides, none like the next, its edges worn round"""
    a0 = R.uniform(0, 6.28); A = [a0 + (k + R.uniform(-.28, .28)) / n * 6.2832 for k in range(n)]; f = [R.uniform(.90, 1.10) for _ in A]; tilt = R.uniform(-.10, .10); sq = lambda c: math.copysign(abs(c) ** .62, c)
    ring = lambda k, v: [(x + sq(math.cos(a)) * w / 2 * q * k, y + h * v + tilt * math.cos(a) * h * (v > .5), z + sq(math.sin(a)) * d / 2 * q * k) for a, q in zip(A, f)]
    L = [ring(.84, 0), ring(1, .30), ring(.98, .72), ring(.70, 1.0)]
    for P, Q in zip(L, L[1:]):
        for k in range(n): e = (k + 1) % n; m.quad(P[e], P[k], Q[k], Q[e], tint(col, .93 + .14 * R01(k + int(a0 * 9))))
    T = L[-1]; c = tuple(np.mean(T, 0) + (0, h * .04, 0)); [m.quad(T[(k + 1) % n], T[k], c, c, tint(col, 1.06)) for k in range(n)]
FIELD = ('#8a8070', '#7c7568', '#94897a', '#6f6a60', '#857560', '#7a7e74')
def drywall(m, R, high, long=5.0):
    """stones laid by hand, each on what lies under it, as high as high(x)"""
    X = np.linspace(-long / 2, long / 2, 101); H = np.full(101, -.32)
    for row in range(9):
        x = -long / 2 - R.uniform(0, .25); done = True
        while x < long / 2 - .10:
            w = R.uniform(.30, .74); w = min(w, long / 2 + .06 - x); i = (X >= x) & (X <= x + w); c = x + w / 2
            if i.any() and w > .14:
                b = float(H[i].mean()); h = R.uniform(.19, .31)
                if b < high(c) - .10: chunk(m, c, b - .015, R.uniform(-.04, .04), w * 1.03, h, .60 - .03 * row + R.uniform(-.07, .07), tint(FIELD[int(R.integers(6))], R.uniform(.80, 1.12)), R); H[i] = b + h * .96; done = False
            x += w
        if done: break
@thing('sh_wall', 420)
def wall(far):
    """5 m of dry-laid field stone"""
    m = M(71); R = np.random.default_rng(3)
    if far: m.box(0, -.6, 0, 5.02, 1.48, .54, '#7a7365'); return m
    m.box(0, -.6, 0, 5.0, 1.30, .36, '#3a362f'); drywall(m, R, lambda x: .92 + .05 * math.sin(x * 2.1)); return m
@thing('sh_shock', 420, .6)
def shock(far):
    """a corn shock tied at its waist"""
    m = M(72); n = 9 if far else 26
    for i in range(n): a = i * 2.4; r = .75 * math.sqrt((i + .5) / n) + .1; b = (math.cos(a) * r, 0, math.sin(a) * r); t = (math.cos(a) * r * .34, 1.55, math.sin(a) * r * .34); e = (math.cos(a) * r * .85, 2.35 + .2 * R01(i), math.sin(a) * r * .85); c = tint('#b59a5c', .74 + .4 * R01(i)); m.rod(b, t, .10, .06, 4, c); m.rod(t, e, .06, .012, 3, c)
    m.lathe(0, 0, 0, [(.72, 0), (.33, 1.5), (.38, 1.7), (.05, 2.1)], 7, '#9c8450'); m.lathe(0, 1.42, 0, [(.40, 0), (.40, .14)], 8, '#6e5a34'); return m
def pumpkin(m, x, y, z, r, far, col='#a34c14', face=0, yaw=0):
    s = 8 if far else 20; V, N, C, I, K = [], [], [], [], []; L = 5 if far else 9
    for j in range(L + 1):
        t = math.pi * j / L
        for i in range(s): a = i / s * 6.2832; rib = 1 - .09 * abs(math.cos(a * 5)) ** 4; q = math.sin(t) * r * rib; V.append((x + math.sin(a) * q, y + r * .78 - math.cos(t) * r * .78, z - math.cos(a) * q)); N.append((math.sin(a) * math.sin(t), -math.cos(t), -math.cos(a) * math.sin(t))); C.append(rgb(col) * (.8 + .3 * rib - .12 * (j / L)))
    for j in range(L):
        for i in range(s): a, b, c, d = j * s + i, j * s + (i + 1) % s, (j + 1) * s + i, (j + 1) * s + (i + 1) % s; I += [a, b, c, b, d, c]
    m.add(V, N, np.array(C), I); m.rod((x, y + r * 1.5, z), (x + r * .15, y + r * 1.85, z), r * .10, r * .07, 5, '#5a5a30')
    if face:      # cut through: two eyes, a nose, a toothed grin, the candle's light in them
        ca, sa = math.cos(yaw), math.sin(yaw); E = lambda a, b, d=1.0: (lambda q: (x + (math.sin(a) * q) * ca - (-math.cos(a) * q) * sa, y + r * .78 + b * r * .78, z + (math.sin(a) * q) * sa + (-math.cos(a) * q) * ca))(r * math.sqrt(max(0, 1 - b * b)) * 1.015 * d)
        T = [((-.62, .14), (-.18, .14), (-.36, .55)), ((.18, .14), (.62, .14), (.36, .55)), ((-.09, -.08), (.09, -.08), (0, .10))]
        for t in T: p = [E(*q) for q in t]; m.quad(p[0], p[2], p[2], p[1], LIT, glow=1, both=True)
        for k in range(8): a, b = -.8 + k * .2, -.6 + k * .2; low = lambda u: -.52 + .30 * u * u; top = -.20 if k % 2 else -.30; m.quad(E(a, low(a)), E(a, top + .1 * a * a), E(b, top + .1 * b * b), E(b, low(b)), LIT, glow=1, both=True)
@thing('sh_pumpkins', 260, .4)
def pumpkins(far):
    m = M(73); [pumpkin(m, x, 0, z, r, far, c) for x, z, r, c in ((0, 0, .34, '#a34c14'), (.62, .12, .26, '#ad5a1c'), (-.58, .1, .29, '#964312'), (.2, .55, .30, '#a34c14'), (-.25, -.48, .22, '#b56c28'), (.55, -.42, .20, '#994816'))]; pumpkin(m, .05, .48, .18, .24, far, '#ad5a1c'); return m
@thing('sh_jack', 260, .3)
def jack(far): m = M(74); pumpkin(m, 0, 0, 0, .36, far, face=1); return m
@thing('sh_jacks', 260, .3)
def jacks(far):
    m = M(75); m.box(0, 0, .1, 1.9, .55, .7, WOODD); [pumpkin(m, x, y, z, r, far, c, 1, w) for x, y, z, r, c, w in ((-.55, .55, 0, .30, '#a34c14', .2), (.18, .55, .05, .24, '#cfc3a0', -.1), (.70, .55, .05, .21, '#d9cfae', -.3), (-1.35, 0, .1, .38, '#994816', .3))]; return m
@thing('sh_lantern', 420, .15)
def lantern(far):
    """a pierced tin lantern on a post of split oak"""
    m = M(76); m.box(0, -.5, 0, .13, 2.75, .13, WOODD, yaw=.3); m.rod((0, 2.15, 0), (0, 2.2, -.5), .035, .03, 5, WOODD); m.lathe(0, 1.62, -.48, [(.13, 0), (.13, .32)], 8, LIT, glow=1); m.lathe(0, 1.94, -.48, [(.16, 0), (.02, .16)], 8, '#3a342c'); m.lathe(0, 1.58, -.48, [(.15, 0), (.15, .05)], 8, '#3a342c'); return m
@thing('sh_handlamp', 300)
def handlamp(far): m = M(77); m.lathe(0, 0, 0, [(.10, 0), (.10, .24)], 8, LIT, glow=1); m.lathe(0, .24, 0, [(.13, 0), (.02, .12)], 8, '#3a342c'); m.lathe(0, -.03, 0, [(.12, 0), (.12, .04)], 8, '#3a342c'); return m
@thing('sh_table', 260, .5)
def table(far):
    """the harvest table: "a ruddy abundance": bread, pies, apples, jugs, a candle or two"""
    m = M(78); R = np.random.default_rng(9); L = 5.2; m.box(0, .72, 0, L, .07, 1.0, '#9a7a52'); m.box(0, .79, 0, L * .96, .015, .84, '#e6dcc4'); [m.box(x, 0, z, .10, .72, .10, WOODD) for x in (-2.3, 0, 2.3) for z in (-.38, .38)]; [m.box(0, .40, s * .95, L, .06, .30, '#8a6a44') for s in (-1, 1)]; [m.box(x, 0, s * .95, .08, .40, .24, WOODD) for x in (-2.2, 2.2) for s in (-1, 1)]
    if far: return m
    for i in range(22):
        x, z = -2.3 + i * .22, R.uniform(-.28, .28); k = i % 6
        if k == 0: m.lathe(x, .80, z, [(.17, 0), (.20, .05), (.02, .09)], 10, '#c08a48')
        elif k == 1: m.ball(x, .87, z, .12, '#a8703a', 8, sy=.7)
        elif k == 2: [m.ball(x + dx, .85, z + dz, .055, '#a8322a', 6) for dx, dz in ((0, 0), (.09, .03), (.03, .09))]
        elif k == 3: m.lathe(x, .80, z, [(.07, 0), (.10, .1), (.05, .2), (.06, .24)], 8, '#6f6a72')
        elif k == 4: m.lathe(x, .80, z, [(.03, 0), (.03, .22)], 6, '#efe6cc'); m.ball(x, 1.06, z, .035, LIT, 5, 1, sy=1.8)
        else: pumpkin(m, x, .80, z, .10, 1)
    return m
@thing('sh_wagon', 420, .8)
def wagon(far):
    m = M(79); m.box(0, .95, 0, 1.7, .10, 3.6, WOOD); [m.box(s * .85, 1.05, 0, .07, .55, 3.6, '#7d5a3a') for s in (-1, 1)]; m.box(0, 1.05, 1.8, 1.7, .55, .07, '#7d5a3a'); m.rod((0, .85, -1.8), (0, .35, -4.0), .06, .05, 5, WOODD)
    for z, r in ((-1.1, .52), (1.15, .66)):
        for s in (-1, 1):
            x = s * 1.02; n = 10 if far else 18; m.ring(x, r, z, r, .055, n, '#5f4a34', axis=(1, 0, 0), sides=4); [m.rod((x, r, z), (x, r + math.cos(a) * r, z + math.sin(a) * r), .03, .025, 4, '#6f583e') for a in np.linspace(0, 6.283, 9 if not far else 5)[:-1]]; m.ball(x, r, z, .10, WOODD, 6)
    R = np.random.default_rng(2); [m.ball(R.uniform(-.55, .55), 1.35 + .5 * R.random(), R.uniform(-1.5, 1.5), R.uniform(.38, .55), tint('#b89a54', R.uniform(.85, 1.15)), 6 if far else 8, sy=.7) for _ in range(9 if far else 20)]; return m
@thing('sh_well', 420, .6)
def well(far):
    m = M(80); n = 8 if far else 14; [m.box(math.cos(a) * .85, j * .28, math.sin(a) * .85, .30, .27, 6.283 * .85 / n * .96, tint('#8a857a', .78 + .4 * R01(i + j * 5)), yaw=-a) for j in range(3) for i, a in enumerate(np.linspace(0, 6.283, n + 1)[:-1] + j * .2)]
    m.lathe(0, .5, 0, [(.72, 0), (.01, .01)], 10, '#0e1216'); m.box(1.9, -.3, 0, .20, 4.4, .20, WOODD); m.rod((3.4, 3.2, 0), (-.1, 5.5, 0), .08, .05, 5, WOOD); m.rod((-.05, 5.45, 0), (-.05, 1.4, 0), .02, .02, 4, '#b9a888'); m.lathe(-.05, 1.05, 0, [(.13, 0), (.17, .32)], 8, '#7d5a3a'); return m
def stone_(kind):
    def f(far):
        m = M(90 + kind); w, h = [(.62, .95), (.52, .75), (.74, 1.15), (.45, .60)][kind]; c = ['#a5a096', '#8a6a5c', '#b5afa2', '#8f8b82'][kind]; T = .11; tilt = [.05, -.09, .03, .12][kind]; P = [(-w / 2, -.3), (-w / 2, h * .74)] + [(-w / 2 + w * t, h * (.74 + (.26 if kind != 1 else .18) * math.sin(math.pi * t) ** .7 + (.06 if kind == 2 and .3 < t < .7 else 0))) for t in np.linspace(.08, .92, 4 if far else 11)] + [(w / 2, h * .74), (w / 2, -.3)]
        S = lambda x, y, z: (x - y * tilt * .5, y, z + y * tilt); R = np.random.default_rng(kind)
        for (a, b), (d, e) in zip(P, P[1:]): m.quad(S(a, -.3, -T / 2), S(a, b, -T / 2), S(d, e, -T / 2), S(d, -.3, -T / 2), c, both=True); m.quad(S(a, -.3, T / 2), S(a, b, T / 2), S(d, e, T / 2), S(d, -.3, T / 2), c, both=True); m.quad(S(a, b, -T / 2), S(a, b, T / 2), S(d, e, T / 2), S(d, e, -T / 2), tint(c, 1.12), both=True)
        for s in (-1, 1): m.quad(S(s * w / 2, -.3, -T / 2), S(s * w / 2, h * .74, -T / 2), S(s * w / 2, h * .74, T / 2), S(s * w / 2, -.3, T / 2), tint(c, .8), both=True)
        if not far: [m.quad(S(-w * .33, y, -T / 2 - .004), S(-w * .33, y + .022, -T / 2 - .004), S(w * (.33 - .2 * R.random()), y + .022, -T / 2 - .004), S(w * (.33 - .2 * R.random()), y, -T / 2 - .004), tint(c, .62), both=True) for y in np.arange(h * .22, h * .62, .075)]
        return m
    return f
for i in range(4): thing(f'sh_grave{i}', 260, .3)(stone_(i))
@thing('sh_milestone', 260, .3)
def milestone(far):
    """an owl on a milestone, twice life size"""
    m = M(95); m.box(0, -.4, 0, .60, 1.45, .32, '#a5a096'); m.lathe(0, .95, 0, [(.30, 0), (.24, .14), (.02, .24)], 10, '#a5a096'); y = 1.16; b = '#8a7556'
    m.lathe(0, y, 0, [(.05, 0), (.17, .08), (.21, .28), (.19, .46), (.10, .56)], 8 if far else 14, b); m.ball(0, y + .62, 0, .185, '#a08a68', 8 if far else 14); [m.ball(s * .075, y + .65, -.135, .062, LIT, 8, .8) for s in (-1, 1)]; [m.ball(s * .075, y + .65, -.185, .026, '#14100c', 6) for s in (-1, 1)]; m.rod((0, y + .60, -.17), (0, y + .54, -.20), .028, .008, 4, '#3a3024'); [m.rod((s * .10, y + .74, 0), (s * .15, y + .88, 0), .045, .008, 4, b) for s in (-1, 1)]
    if not far: [m.box((i % 4 - 1.5) * .07, y + .14 + (i // 4) * .08, -.19 + .01 * (i // 4), .045, .03, .02, '#5f4e38') for i in range(12)]; [m.rod((s * .19, y + .42, .02), (s * .12, y + .02, .10), .07, .03, 5, '#6a573e') for s in (-1, 1)]
    return m
@thing('sh_scarecrow', 420, .3)
def scarecrow(far, turned=0):
    m = M(96); m.box(0, -.4, 0, .12, 3.2, .12, WOODD); m.rod((-1.25, 2.05, 0), (1.25, 2.15, 0), .055, .055, 5, WOODD); c = '#4a5560'
    m.lathe(0, 1.05, 0, [(.46, 0), (.34, .35), (.30, .75), (.33, 1.0), (.12, 1.16)], 7 if far else 12, c); [m.rod((s * .2, 2.12, 0), (s * 1.05, 2.02 + .06 * s, 0), .15, .19, 6 if far else 9, tint(c, 1.1)) for s in (-1, 1)]; [m.rod((s * 1.05, 2.02 + .06 * s, 0), (s * (1.30 + .05 * k), 1.86 + .06 * k, (k - 1.5) * .07), .03, .004, 3, '#c9ae62') for s in (-1, 1) for k in range(5)]; [m.rod(((k - 3) * .11, 1.1, .02 * k), ((k - 3) * .14, .62 + .1 * R01(k), 0), .035, .006, 3, '#c9ae62') for k in range(7)]
    pumpkin(m, 0, 2.18, 0, .30, far, '#d9c49a', 1, turned); m.lathe(0, 2.62, 0, [(.52, 0), (.50, .03), (.25, .06), (.21, .34), (.05, .40)], 8 if far else 14, '#3d342a'); return m
thing('sh_scarecrow2', 420, .3)(lambda far: scarecrow(far, 1.35))
@thing('sh_gate', 420)
def gate(far): m = M(97); [m.box(s * 2.0, -.6, 0, .28, 2.5, .28, WOODD) for s in (-1, 1)]; [m.box(0, y, 0, 3.7, .13, .06, WOOD) for y in (.25, .6, .95, 1.3)]; m.rod((-1.8, .3, -.03), (1.8, 1.35, -.03), .05, .05, 4, WOOD); return m
@thing('sh_tree', 1400, 2.2)
def greattree(far):
    """"an enormous tulip-tree, which towered like a giant above all the other trees; its limbs were gnarled and fantastic, large enough to form trunks for ordinary trees, twisting down almost to the earth, and rising again into the air" """
    m = M(98); R = np.random.default_rng(21); bark, dark = '#4a4138', '#241f1a'
    def limb(P, r0, r1, seg):
        P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(3, int(d[-1] / (3.2 if far else 1.1))); Q = []
        for t in np.linspace(0, 1, n): i = min(len(P) - 2, max(0, np.searchsorted(d / d[-1], t) - 1)); u = (t - d[i] / d[-1]) / ((d[i + 1] - d[i]) / d[-1]); a = P[max(0, i - 1)]; b, c = P[i], P[i + 1]; e = P[min(len(P) - 1, i + 2)]; Q.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u ** 3))
        V, N, C, I = [], [], [], []; X = np.array([1., .1, .05])
        for k, q in enumerate(Q):
            t = k / (n - 1); g = Q[min(n - 1, k + 1)] - Q[max(0, k - 1)]; g /= np.linalg.norm(g); X = X - g * (X @ g); X /= np.linalg.norm(X); Y = np.cross(g, X); r = r0 + (r1 - r0) * t ** .8
            for j in range(seg): a = j / seg * 6.2832; f = 1 + .10 * math.sin(a * 3 + k * .5) + .06 * math.sin(a * 7 + k * .9); o = X * math.cos(a) + Y * math.sin(a); V.append(q + o * r * f); N.append(o); C.append(rgb(dark) + (rgb(bark) - rgb(dark)) * (.35 + .65 * (.5 + .5 * math.sin(a * 7 + k * .9))))
        for k in range(n - 1):
            for j in range(seg): a, b, c, e = k * seg + j, k * seg + (j + 1) % seg, (k + 1) * seg + j, (k + 1) * seg + (j + 1) % seg; I += [a, b, c, b, e, c]
        m.add(V, N, np.array(C), I); return Q
    s = 7 if far else 16; V, N, C, I = [], [], [], []; H = [(-1, 3.6), (0, 2.75), (.6, 2.15), (1.6, 1.75), (3.5, 1.5), (6, 1.42), (8.5, 1.5), (10, 1.1)]; n = 10 if far else 36
    for y, r in H:
        for j in range(n): a = j / n * 6.2832; root = max(0, 1 - y / 2.6); f = 1 + root * .42 * math.cos(a * 5 + .6) + .05 * math.sin(a * 9 + y); V.append((math.cos(a) * r * f + .06 * y, y, math.sin(a) * r * f)); N.append((math.cos(a), .15 * root, math.sin(a))); C.append(rgb(dark) + (rgb(bark) - rgb(dark)) * (.3 + .7 * (.5 + .5 * math.sin(a * 14 + y * .4))))
    for k in range(len(H) - 1):
        for j in range(n): a, b, c, e = k * n + j, k * n + (j + 1) % n, (k + 1) * n + j, (k + 1) * n + (j + 1) % n; I += [a, c, b, b, c, e]
    m.add(V, N, np.array(C), I)
    BIG = [[(0, 8, 0), (-4, 9.5, -1), (-9, 6.0, -2), (-13, 3.2, -1), (-17, 5.8, 1), (-20, 9.8, 0)], [(0, 8.5, 0), (4, 11, 1), (9, 8.6, 2), (13, 5.0, 3), (16.5, 6.6, 2), (19, 11, 3)], [(0, 9, 0), (1, 14, -3), (-2, 19, -5), (2, 25, -4), (0, 31, -6)], [(0, 9, 0), (-2, 13, 3), (-7, 17, 5), (-8, 22, 8), (-13, 26, 8)], [(0, 9, 0), (3, 14, 2), (8, 17, 1), (10, 23, 4), (15, 27, 3)], [(0, 7.5, 0), (1, 9, -5), (3, 6.5, -9.5), (5, 8.2, -13), (4, 12.5, -16)], [(0, 7.5, 0), (-1, 9, 5), (1, 7, 10), (-1, 9.5, 14), (0, 14, 16)]]
    for i, P in enumerate(BIG):
        Q = limb(P, 1.0 if i in (2, 3, 4) else .82, .10, 5 if far else 11)
        for k in range(2, len(Q), 1 if not far else 3):
            for w in range(1 if far else 2):
                a = R.uniform(0, 6.283); L = R.uniform(2.4, 5.0) * (1 - .4 * k / len(Q)); q = np.array(Q[k]); d = np.array((math.cos(a), R.uniform(.1, .9), math.sin(a))); e = q + d * L * .5; f = e + (d + [R.uniform(-.5, .5), .55, R.uniform(-.5, .5)]) * L * .5; m.rod(q, e, .16 * (1 - .6 * k / len(Q)), .09, 4, bark); m.rod(e, f, .09, .025, 3, bark)
                if not far: [m.rod(f - (f - e) * t, f - (f - e) * t + np.array((R.uniform(-1, 1), R.uniform(.2, 1), R.uniform(-1, 1))) * L * .34, .035, .008, 3, bark) for t in (0, .25, .5, .75)]
    if not far: m.ball(-.2, 4.6, -1.42, .55, '#1c1814', 9, sy=1.5)
    return m
@thing('sh_sloop', 2600)
def sloop(far):
    """a Hudson river sloop at anchor, sails furled, lamps lit; its water line at 0"""
    m = M(99); L = 18.0; n = 7 if far else 15; V, N, C, I = [], [], [], []; X = np.linspace(-1, 1, n)
    for x in X:
        w = 2.7 * max(.03, (1 - max(0, -x) ** 2.4 * .98) * (1 - max(0, x) ** 5 * .35)); up = 1.35 + .75 * x * x
        for y, k in ((-.8, .55), (.25, .93), (up, 1.0), (up, .93), (up - .45, .90)):
            for s in (-1, 1): V.append((s * w * k, y, x * L / 2)); N.append((s, .1, 0)); C.append(rgb('#3a3a34') if y < .3 else rgb('#c9b98f') if k == 1.0 else rgb('#7a6448'))
    for i in range(n - 1):
        for j in range(4):
            for s in (0, 1): a, b, c, d = i * 10 + j * 2 + s, i * 10 + j * 2 + 2 + s, (i + 1) * 10 + j * 2 + s, (i + 1) * 10 + j * 2 + 2 + s; I += [a, b, c, b, d, c, a, c, b, b, c, d]
        a, b, c, d = i * 10 + 8, i * 10 + 9, (i + 1) * 10 + 8, (i + 1) * 10 + 9; I += [a, b, c, b, d, c, a, c, b, b, c, d]
    m.add(V, N, np.array(C), I); e = (n - 1) * 10; [m.quad((-1.7, y0, L / 2), (-1.7, y1, L / 2), (1.7, y1, L / 2), (1.7, y0, L / 2), c, both=True) for y0, y1, c in ((-.6, .3, '#3a3a34'), (.3, 2.0, '#a08a60'))]
    m.box(0, .9, 3.6, 2.6, 1.25, 3.4, '#8a7452'); [m.box(s * 1.32, 1.35, 3.6 + q, .05, .42, .55, LIT, glow=1) for s in (-1, 1) for q in (-.8, .5)]; m.rod((0, .5, -2.2), (0, 21, -1.9), .20, .09, 6, '#a58d62'); m.rod((0, 2.6, -2.0), (0, 3.6, 9.4), .13, .10, 5, '#a58d62'); m.rod((0, 1.9, -8), (0, 4.0, -14.2), .15, .07, 5, '#a58d62')
    for i in range(10 if not far else 5): t = i / (9 if not far else 4); m.ball(0, 2.95 + 1.0 * t, -1.7 + 10.6 * t, .36 - .10 * t, tint('#d2c6a4', .9 + .15 * R01(i)), 6, sy=.8)
    for a, b in (((0, 20.5, -1.9), (0, 4, -14)), ((0, 17, -1.9), (0, 2.1, -8.4)), ((0, 17, -1.9), (2.5, 1.6, .5)), ((0, 17, -1.9), (-2.5, 1.6, .5)), ((0, 20.5, -1.9), (0, 3.8, 9.3))): m.rod(a, b, .03, .03, 3, '#4a4236')
    m.lathe(0, 5.6, -2.0, [(.20, 0), (.20, .5)], 6, LIT, glow=1); m.lathe(0, 3.0, 8.6, [(.18, 0), (.18, .42)], 6, LIT, glow=1); return m
@thing('sh_dock', 900)
def dock(far): m = M(100); [m.box(0, 0, z, 2.6, .12, .46, tint('#8a7c66', .8 + .35 * R01(i))) for i, z in enumerate(np.arange(-9, 9, .5))]; [m.box(s * 1.25, -3, z, .24, 3.9, .24, WOODD) for s in (-1, 1) for z in (-8.6, -4.3, 0, 4.3, 8.6)]; m.lathe(1.25, 1.2, -8.6, [(.15, 0), (.15, .4)], 7, LIT, glow=1); return m
@thing('sh_slab', 1600)
def slab(far): m = M(101); [m.box(x + .03 * R01(i), -.2, z, 1.42 + .05 * R01(i + 3), .24 + .015 * R01(i + 1), 1.42, tint('#8f887a', .82 + .28 * R01(i * 3))) for i, (x, z) in enumerate([(x, z) for x in (-1.5, 0, 1.5) for z in (-1.5, 0, 1.5)])]; return m
@thing('sh_signpost', 300, .2)
def signpost(far): m = M(102); m.box(0, -.5, 0, .16, 3.3, .16, WOODD); m.box(.55, 2.2, 0, 1.2, .30, .06, WOOD); m.box(-.5, 1.8, 0, 1.1, .28, .06, WOOD); return m


@thing('sh_broken', 420)
def broken(far):
    """5 m of an old wall come down here and there, its stones in the grass"""
    m = M(71); R = np.random.default_rng(6); up = lambda x: .12 + .72 * (.5 + .5 * math.sin(x * 1.7 + 1)) ** 1.4
    if far: [m.box(x, -.6, 0, .92, .6 + up(x), .46, '#6a665a') for x in (-2, -1, 0, 1, 2)]; return m
    drywall(m, R, up); [chunk(m, R.uniform(-2.3, 2.3), -.10 - .08 * R.random(), R.choice((-1, 1)) * R.uniform(.42, 1.05), R.uniform(.26, .48), .24, .32, tint(FIELD[int(R.integers(6))], R.uniform(.75, 1.05)), R) for _ in range(9)]; return m
@thing('sh_ruin', 900, .8)
def ruin(far):
    """a cabin nobody lives in: two stone ends, a chimney, bare rafters against the sky"""
    m = M(65); W, D, H = 7.5, 5.6, 2.6
    for s in (-1, 1):
        for i in range(4 if far else 12): z0 = -D / 2 + i * D / (4 if far else 12); w = D / (4 if far else 12); h = H + max(0, (1 - abs(z0 + w / 2) / (D / 2)) * 2.4) * (1 if s > 0 else .75) - .5 * R01(i * 3 + s); m.box(s * W / 2, -.8, z0 + w / 2, .55, h + .8, w, tint('#8a857a', .78 + .3 * R01(i + 3 * s)))
    m.box(W / 2 + .2, -.8, 0, 1.0, 7.0, 1.3, '#7a7468'); m.box(W / 2 + .2, 6.2, 0, 1.2, .25, 1.5, '#5e594f')
    for i in range(6): m.box(-W / 2 + .8 + i * 1.15, -.8, -D / 2, 1.05, 1.5 + 1.2 * R01(i * 5 + 1), .45, tint('#8a857a', .8 + .3 * R01(i)))
    for i in range(6): x = -W / 2 + .5 + i * 1.3; [m.rod((x, H, z * D / 2), (x + .1, H + 2.5, 0), .09, .07, 4, WOODD) for z in ((-1, 1) if i not in (1, 4) else (1,))]
    m.rod((-W / 2, H + 2.5, 0), (W / 2, H + 2.55, 0), .11, .10, 5, WOODD); return m
def darkhouse(far): 
    global LIT; was = LIT; LIT = '#2b3440'; kitlit = M.add; 
    def dull(s, v, n, c, i, glow=0, gloss=0): kitlit(s, v, n, c, i, 0, .5 if glow else gloss)
    M.add = dull
    try: return house(4)(far)
    finally: M.add = kitlit; LIT = was
thing('sh_darkhouse', 900, 1.0)(darkhouse)
@thing('sh_wallfaces', 420, .4)
def wallfaces(far):
    """7 m of wall with a row of candle-lit turnips and pumpkins on it"""
    m = M(75); R = np.random.default_rng(12); m.box(0, -.6, 0, 7.0, 1.5, .55, '#7f7a70')
    if not far:
        for j in range(4):
            x = -3.5
            while x < 3.47: w = min(3.5 - x, R.uniform(.34, .8)); m.box(x + w / 2, -.18 + j * .27, 0, w - .025, .255, .66, tint('#8a857a', R.uniform(.74, 1.14))); x += w
    for i in range(7): pumpkin(m, -3 + i * 1.0, .90, -.04, (.34, .25, .30, .38, .26, .33, .28)[i], far, ('#a34c14', '#d6cba6', '#994816', '#ad5a1c', '#ded3b0', '#a34c14', '#d6cba6')[i], 1, (-.3, .1, -.1, .2, -.2, .1, .3)[i])
    return m
@thing('sh_cat', 260)
def cat(far):
    """a black cat sitting up before a lit pane, twice life size, on a gatepost"""
    m = M(94); b = '#16130f'; m.box(0, -.5, 0, .55, 1.75, .5, '#8a857a'); m.box(0, 1.25, 0, .66, .10, .60, '#a09a8d'); y = 1.35; s = 7 if far else 12
    m.lathe(0, y, .03, [(.05, 0), (.21, .05), (.20, .22), (.13, .42), (.10, .52)], s, b); m.ball(0, y + .62, -.06, .145, b, s); [m.rod((q * .08, y + .72, -.05), (q * .11, y + .86, -.05), .05, .005, 4, b) for q in (-1, 1)]; [m.ball(q * .055, y + .645, -.185, .030, '#ffd76a', 6, 1) for q in (-1, 1)]; [m.rod((q * .07, y + .32, -.10), (q * .07, y + .02, -.17), .045, .04, 5, b) for q in (-1, 1)]
    Q = [(.15, .05, .12), (.34, .04, .06), (.42, .14, 0), (.40, .34, -.02), (.33, .42, 0)]; [m.rod((a[0], y + a[1], a[2]), (c[0], y + c[1], c[2]), .04, .035, 5, b) for a, c in zip(Q, Q[1:])]; return m


def tube(m, P, r, seg, col, flat=1.0):
    """a smooth limb through points, its radius at each; flat: narrower across x"""
    P = [np.array(p, float) for p in P]; V, N, C, I = [], [], [], []
    for k, p in enumerate(P):
        d = P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]; d /= np.linalg.norm(d); X = np.array([1., 0, 0]); X = X - d * (X @ d); X /= np.linalg.norm(X); Y = np.cross(d, X)
        for j in range(seg): a = j / seg * 6.2832; V.append(p + X * math.cos(a) * r[k] * flat + Y * math.sin(a) * r[k]); N.append(X * math.cos(a) + Y * math.sin(a)); C.append(rgb(col) * (.88 + .20 * float((X * math.cos(a) + Y * math.sin(a))[1])))
    for k in range(len(P) - 1):
        for j in range(seg): a, b, c, e = k * seg + j, k * seg + (j + 1) % seg, (k + 1) * seg + j, (k + 1) * seg + (j + 1) % seg; I += [a, b, c, b, e, c, a, c, b, b, c, e]
    m.add(V, N, np.array(C), I)
@thing('sh_master', 420, .8)
def master(far):
    """Ichabod Crane on borrowed Gunpowder: a tall lank man with his elbows out like a grasshopper's, on a bony plough horse that would rather go home"""
    m = M(110); s = 7 if far else 12; h, dk = '#8a7258', '#4a3a2c'; coat, br, skin = '#23252a', '#6a5a44', '#c99a78'
    tube(m, [(0, 1.22, 1.02), (0, 1.32, .80), (0, 1.24, .30), (0, 1.20, -.20), (0, 1.27, -.62), (0, 1.22, -.86)], [.10, .27, .29, .31, .25, .12], s, h, .78); [m.ball(x * .16, 1.44, .70, .10, h, 6) for x in (-1, 1)]
    if not far: [m.ring(0, 1.22, z, .275, .018, 14, '#6e5a44', axis=(0, 0, 1), sides=3) for z in (.30, .14, -.02, -.18)]
    tube(m, [(0, 1.30, -.66), (0, 1.42, -.98), (0, 1.34, -1.30), (0, 1.16, -1.46)], [.20, .14, .115, .10], s, h, .7); tube(m, [(0, 1.20, -1.38), (0, 1.02, -1.60), (0, .84, -1.76), (0, .78, -1.80)], [.13, .105, .075, .05], s, h, .85); [m.rod((x * .06, 1.24, -1.36), (x * .10, 1.40, -1.34), .035, .006, 4, h) for x in (-1, 1)]; [m.quad((0, 1.50 - .02 * i, -.80 - .09 * i), (.03, 1.30 - .02 * i, -.78 - .09 * i), (.05, 1.24 - .02 * i, -.90 - .09 * i), (0, 1.48 - .02 * i, -.92 - .09 * i), dk, both=True) for i in range(6)]
    for x, z, k in ((-.16, -.62, .06), (.16, -.66, -.10), (-.17, .80, -.08), (.17, .78, .10)): hind = z > 0; tube(m, [(x, 1.20, z), (x, .70, z + k + (.06 if hind else 0)), (x, .34, z + k * .5 + (.12 if hind else 0)), (x, .06, z + k)], [.13 if hind else .10, .068, .042, .055], max(5, s - 5), h)
    tube(m, [(0, 1.28, 1.02), (.02, 1.14, 1.16), (.03, .74, 1.20), (.02, .50, 1.16)], [.05, .075, .07, .015], 6, dk); m.box(0, 1.50, .06, .46, .07, .52, '#5a3a28')
    # he: long shanks, short stirrups, coat-tails, a tiny hat, a nose like a weathercock's
    for x in (-1, 1): tube(m, [(x * .12, 1.60, .08), (x * .34, 1.50, -.34), (x * .33, 1.08, -.10), (x * .33, .98, -.16)], [.085, .068, .048, .05], 7, br); m.box(x * .33, .90, -.22, .10, .10, .30, '#1c1814'); tube(m, [(x * .15, 2.16, .04), (x * .50, 1.98, .02), (x * .22, 1.82, -.36)], [.065, .052, .04], 7, coat); m.ball(x * .20, 1.82, -.40, .05, skin, 6); tube(m, [(x * .12, 1.70, .16), (x * .22, 1.44, .40), (x * .26, 1.14, .52)], [.14, .11, .05], 6, coat, .6)
    tube(m, [(0, 1.56, .10), (0, 1.86, .06), (0, 2.14, .00), (0, 2.24, -.02)], [.15, .145, .165, .07], s, coat, 1.05); m.lathe(0, 2.20, -.02, [(.062, 0), (.055, .14)], 7, skin); m.lathe(0, 2.19, -.02, [(.10, 0), (.075, .07)], 8, '#e4dcc8'); m.ball(0, 2.45, -.04, .115, skin, 9, sy=1.25); m.rod((0, 2.46, -.13), (0, 2.41, -.27), .030, .010, 5, skin); [m.ball(x * .115, 2.46, -.03, .040, skin, 5) for x in (-1, 1)]; [m.ball(x * .045, 2.49, -.145, .020, '#dff0d8', 5, .35) for x in (-1, 1)]; m.lathe(0, 2.55, -.03, [(.17, 0), (.165, .02), (.095, .03), (.085, .14), (.02, .16)], 9, '#1c1814'); tube(m, [(0, 2.36, .08), (0, 2.18, .16)], [.03, .012], 5, dk); m.rod((.22, 1.82, -.40), (.34, 2.42, -.62), .012, .008, 4, '#7a6a48')
    return m
@thing('sh_corn', 420)
def corn(far):
    """six metres of standing dry corn, two rows deep: stalks, drooping blades, a few cobs, tassels"""
    m = M(113); R = np.random.default_rng(31); n = 9 if far else 24
    for i in range(n):
        x, z = -2.9 + 5.8 * (i + .5) / n + R.uniform(-.08, .08), (-.42 if i % 2 else .42) + R.uniform(-.15, .15); h = R.uniform(2.1, 2.75); lean = R.uniform(-.14, .14); c = tint('#b39a62', R.uniform(.72, 1.15)); top = np.array((x + lean, h, z + R.uniform(-.1, .1))); m.rod((x, -.1, z), top, .035 if far else .022, .014, 3, c)
        for k in range(3 if far else 5):
            t = .28 + .6 * k / (3 if far else 5) + R.uniform(-.04, .04); p = np.array((x, 0, z)) * (1 - t) + top * t; a = R.uniform(0, 6.283); d = np.array((math.cos(a), 0, math.sin(a))); L = R.uniform(.45, .8); w = np.array((-d[2], 0, d[0])) * (.075 if far else .05); q = p + d * L * .5 + (0, .16, 0); e = p + d * L + (0, -.22 - .2 * R.random(), 0); c2 = tint('#bda36a', R.uniform(.66, 1.12)); m.quad(p - w * .5, q - w, q + w, p + w * .5, c2, both=True); m.quad(q - w, e, e, q + w, c2, both=True)
        if not far and i % 3 == 0: m.lathe(x + .05, h * .48, z, [(.03, 0), (.045, .06), (.03, .22), (.006, .30)], 6, '#cf9a3c')
        [m.rod(top, top + (R.uniform(-.12, .12), .22, R.uniform(-.12, .12)), .010, .004, 3, '#c9b27a') for _ in range(1 if far else 3)]
    return m
@thing('sh_fallen', 700, 1.0)
def fallen(far):
    """an old tree that came down long ago, its root plate standing up, moss along its back"""
    m = M(114); s = 7 if far else 14; tube(m, [(-5.4, .55, .2), (-2.5, .72, 0), (1.2, .80, .1), (3.9, 1.0, 0)], [.34, .52, .66, .82], s, '#4a4138'); R = np.random.default_rng(8)
    for i in range(6 if far else 15): a = i / (6 if far else 15) * 6.283; L = R.uniform(1.0, 2.1); tube(m, [(3.8, 1.0, 0), (4.3, 1.0 + math.sin(a) * L * .6, math.cos(a) * L * .6), (4.5 + R.uniform(0, .5), 1.0 + math.sin(a) * L, math.cos(a) * L)], [.30, .16, .03], 5, '#3b322a')
    for x, a, L in ((-1.6, .9, 2.0), (-3.4, 2.1, 1.7), (.4, 1.6, 1.5)): tube(m, [(x, .8, 0), (x - .3, .8 + L * .7, math.cos(a) * L * .6), (x - .9, .8 + L, math.cos(a) * L)], [.17, .10, .02], 5, '#4a4138')
    [m.ball(-4.6 + i * .8, 1.12 + .06 * (i % 3) + i * .02, .06 * (i % 2), .30, '#56613a', 6, sy=.42) for i in range(5 if far else 10)]; return m
@thing('sh_boulders', 600, .8)
def boulders(far):
    m = M(115); R = np.random.default_rng(12)
    for x, z, r in ((0, 0, 1.35), (1.9, .5, .95), (-1.7, .4, 1.05), (.7, -1.4, .6), (-.8, -1.2, .45), (2.7, -.7, .4)):
        s, L = (7, 5) if far else (13, 9); V, N, C, I = [], [], [], []; ph = R.uniform(0, 6, 4)
        for j in range(L + 1):
            t = math.pi * j / L
            for i in range(s): a = i / s * 6.2832; k = r * (1 + .13 * math.sin(a * 2 + ph[0]) + .10 * math.sin(a * 3 + t * 4 + ph[1]) + .07 * math.sin(t * 5 + ph[2])); n = np.array((math.sin(t) * math.cos(a), -math.cos(t), math.sin(t) * math.sin(a))); V.append(np.array((x, r * .42, z)) + n * k * (1, .74, 1)); N.append(n); C.append(rgb('#8b877c') * (.72 + .22 * n[1]) if n[1] < .55 + .2 * math.sin(a * 3) else rgb('#646d44') * .9)
        for j in range(L):
            for i in range(s): a, b, c, d = j * s + i, j * s + (i + 1) % s, (j + 1) * s + i, (j + 1) * s + (i + 1) % s; I += [a, c, b, b, c, d]
        m.add(V, N, np.array(C), I)
    return m
def owl(m, x, y, z, k, s, b='#8a7556'):
    m.lathe(x, y, z, [(.05 * k, 0), (.17 * k, .08 * k), (.21 * k, .28 * k), (.19 * k, .46 * k), (.10 * k, .56 * k)], s, b); m.ball(x, y + .62 * k, z, .185 * k, '#a08a68', s); [m.ball(x + q * .075 * k, y + .65 * k, z - .135 * k, .062 * k, LIT, 7, .8) for q in (-1, 1)]; [m.ball(x + q * .075 * k, y + .65 * k, z - .185 * k, .026 * k, '#14100c', 5) for q in (-1, 1)]; m.rod((x, y + .60 * k, z - .17 * k), (x, y + .54 * k, z - .20 * k), .028 * k, .008 * k, 4, '#3a3024'); [m.rod((x + q * .10 * k, y + .74 * k, z), (x + q * .15 * k, y + .88 * k, z), .045 * k, .008 * k, 4, b) for q in (-1, 1)]
@thing('sh_snag', 600, .8)
def snag(far):
    """a dead stub of a tree with an owl on its broken arm and one looking out of its hollow"""
    m = M(116); s = 7 if far else 13; tube(m, [(0, -.5, 0), (.05, 1.4, 0), (-.08, 3.0, .05), (.06, 4.6, 0)], [.62, .44, .37, .26], s, '#5a5046'); [tube(m, [(.06, 4.4, 0), (.06 + .16 * math.cos(a), 5.0, .16 * math.sin(a)), (.1 + .2 * math.cos(a), 5.3 + .3 * R01(a), .2 * math.sin(a))], [.12, .07, .01], 4, '#5a5046') for a in (0, 2, 4)]
    tube(m, [(0, 3.1, 0), (.8, 3.35, -.1), (1.5, 3.25, -.15), (2.0, 3.6, -.1)], [.17, .13, .10, .03], 6, '#5a5046'); tube(m, [(-.1, 2.4, 0), (-.8, 3.0, .1), (-1.1, 3.9, .1)], [.13, .08, .02], 5, '#5a5046'); owl(m, 1.25, 3.42, -.13, 1.15, 7 if far else 12); m.ball(-.03, 2.35, -.33, .22, '#17130f', 8, sy=1.4); [m.ball(-.03 + q * .07, 2.40, -.51, .045, LIT, 6, .9) for q in (-1, 1)]; return m
@thing('sh_cordwood', 420, .8)
def cordwood(far):
    m = M(117); n = 0; [m.box(x, -.3, 0, .12, 1.9, .12, WOODD) for x in (-1.75, 1.75)]
    for j in range(6):
        for i in range(12 - (j % 2)): m.rod((-1.6 + .28 * i + .14 * (j % 2), .15 + .24 * j, -.55), (-1.6 + .28 * i + .14 * (j % 2), .15 + .24 * j, .55), .135, .135, 5 if far else 7, tint('#7a6650', .72 + .5 * R01(j * 13 + i)))
    if not far: [m.lathe(-1.6 + .28 * i + .14 * (j % 2), .15 + .24 * j, -.555, [(.12, 0), (.001, .004)], 7, tint('#c2a474', .8 + .3 * R01(j * 5 + i)), axis=(0, 0, -1)) for j in range(6) for i in range(12 - (j % 2))]
    m.lathe(2.7, 0, .2, [(.36, 0), (.33, .55)], 9, '#7a6650'); m.rod((2.7, .5, .2), (3.05, 1.15, .1), .025, .025, 4, WOODD); return m
@thing('sh_ladder', 300, .4)
def ladder(far):
    m = M(118); [m.rod((q * .25, 0, -.5), (q * .16, 3.4, .55), .035, .03, 4, WOOD) for q in (-1, 1)]; [m.rod((-.23 + .01 * i, .35 + .42 * i, -.40 + .13 * i), (.23 - .01 * i, .35 + .42 * i, -.40 + .13 * i), .02, .02, 3, WOOD) for i in range(7)]
    for x, z in ((.8, -.4), (1.25, .1)): m.lathe(x, 0, z, [(.20, 0), (.27, .30)], 9, '#a5834e'); [m.ball(x + .14 * math.cos(a) * q, .32 + .05 * (1 - q), z + .14 * math.sin(a) * q, .065, '#a8322a', 5) for q in (0, 1) for a in range(0, 6)]
    return m
@thing('sh_rick', 1200, 1.0)
def rick(far):
    """a hayrick under its thatched cap on a pole"""
    m = M(111); s = 9 if far else 18; m.lathe(0, 0, 0, [(1.7, 0), (2.15, .9), (2.3, 1.9), (2.0, 2.7), (.9, 3.9), (.06, 4.5)], s, '#a58a4e'); m.lathe(0, 2.75, 0, [(2.25, 0), (1.95, .25), (.9, 1.45), (.05, 2.0)], s, '#7d6a42'); m.rod((0, 4.3, 0), (0, 5.4, 0), .06, .05, 5, WOODD); return m
@thing('sh_steps', 420)
def steps(far):
    """six metres of broad flagged path, 3.2 deep: one laid after the other they go up a slope as low steps"""
    m = M(112); R = np.random.default_rng(4); m.box(0, -.7, 0, 5.9, .66, 3.2, '#5d574c')
    for j in range(3):
        x = -2.95
        while x < 2.9: w = min(2.95 - x, R.uniform(.7, 1.3)); m.box(x + w / 2, -.7, -1.06 + 1.066 * j, w - .035, .70 + .012 * R.random(), 1.03, tint('#8f887a', R.uniform(.78, 1.12))); x += w
    return m
def ropelamps(span, high):
    def f(far):
        """tin lanterns on a rope between two poles"""
        m = M(103); [m.rod((x, -.6, 0), (x * .985, high + .25, 0), .10, .075, 5 if far else 8, WOODD) for x in (-span / 2, span / 2)]; n = max(3, int(span / 1.75)); Y = lambda t: high - 4 * t * (1 - t) * span * .045
        for i in range(n): a, b = i / n, (i + 1) / n; m.rod((span * (a - .5), Y(a), 0), (span * (b - .5), Y(b), 0), .018, .018, 3, '#6d5c42')
        for i in range(1, n): t = i / n; x, y = span * (t - .5), Y(t) - .42; m.lathe(x, y, 0, [(.10, 0), (.10, .24)], 6 if far else 8, LIT, glow=1); m.lathe(x, y + .24, 0, [(.135, 0), (.02, .14)], 6 if far else 8, '#3a342c'); m.lathe(x, y - .04, 0, [(.12, 0), (.12, .05)], 6, '#3a342c')
        return m
    return f
thing('sh_rope', 500, 0)(ropelamps(11.0, 3.6)); thing('sh_overroad', 700, 0)(ropelamps(14.4, 5.9))
@thing('sh_logpile', 300, 1.2)
def logpile(far): m = M(104); [m.rod((math.cos(a) * .95, 0, math.sin(a) * .95), (math.cos(a + .3) * .10, 1.5, math.sin(a + .3) * .10), .11, .08, 5, '#3a2a1e') for a in np.linspace(0, 6.283, 10)[:-1]]; m.lathe(0, .02, 0, [(.75, 0), (.25, .5), (.02, .7)], 8, '#ff8a2a', glow=1); [m.ball(math.cos(a) * 1.45, .08, math.sin(a) * 1.45, .2, '#6f6a60', 5) for a in np.linspace(0, 6.283, 13)[:-1]]; return m



sys.modules['sleepyhollow_street'] = sys.modules[__name__]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import town_kit      # Main Street, the houses of 1900, the cemetery

def main():
    T = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    d = {'format': T['format'], 'note': 'Sleepy Hollow about 1900: tools/sleepyhollow/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; out = os.path.join(ROOT, 'models/sleepyhollow/street.json'); json.dump(d, open(out, 'w'), separators=(',', ':'))
    from pack_kit import pack
    pack(out); print(len(A), 'things')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})
if __name__ == '__main__': main()

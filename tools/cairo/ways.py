"""[cairo, 25 Dec 2026] What is laid along the road as models of its own, some 100 m each (method: tools/venice/ways.py): the lanes' and squares' stone floors, the river wall and its railing, the long bridge, the fields' canals, the temple's and the avenue's paving. A piece keeps the compass: x east, z south, y the height over the sea; PIECES says where each stands."""
import json, math, os
import numpy as np
from .models import *
from . import plan as P, layout as Y
from .plan import at, height, off, way
PIECES, pieces = {}, {}


class Piece:
    def __init__(s, name, x, y): s.o = np.array((x, y)); s.m = {False: V(1), True: V(1)}; PIECES[name] = (x, y)
    def P(s, p, h): return (p[0] - s.o[0], h, -(p[1] - s.o[1]))
    def q(s, want, a, b, c, d, col, glow=0, gloss=0, far=True, near=True):      # a face that looks the way it should
        n = np.cross(np.subtract(b, a), np.subtract(d, a)); n = n if np.any(n) else np.cross(np.subtract(c, b), np.subtract(d, b)); Q = (a, b, c, d) if float(np.dot(n, want)) >= 0 else (b, a, d, c)
        for f, m in s.m.items():
            if far if f else near: m.quad(*Q, col, glow, gloss)
def cell(kind, m, size=100):
    k = (kind, int(min(m, P.END) // size))
    if k not in pieces: p = at(min(P.END, (k[1] + .5) * size)); pieces[k] = Piece(f'{kind}{k[1]}', float(p[0]), float(p[1]))
    return pieces[k]
UPW = (0, 1, 0)
def band(kind, a, b, l0, l1, col, y=0.0, step=4.0, joints=None, skirt=0, size=100, tone=.06, seed=1, near=True, far=True, gloss=0, edge=None):
    """a strip beside the road from l0 to l1 metres right of its middle (numbers, or functions of the metre); joints: how far apart its cross lines are; skirt: how deep its edge toward the road goes down"""
    yy = y if callable(y) else (lambda m: y); f0 = l0 if callable(l0) else (lambda m: l0); f1 = l1 if callable(l1) else (lambda m: l1); R = np.random.default_rng(seed); M = np.arange(a, b, step)
    for m in M:
        e = min(b, m + step); C = cell(kind, m, size); h0, h1 = float(height(m)) + yy(m), float(height(e)) + yy(e); A, B = f0(m), f0(e); D, E = f1(m), f1(e)
        if abs(D - A) < .05 and abs(E - B) < .05: continue
        c = tint(col, 1 + tone * R.uniform(-1, 1)); C.q(UPW, C.P(off(m, A), h0), C.P(off(e, B), h1), C.P(off(e, E), h1), C.P(off(m, D), h0), c, 0, gloss, near=near, far=far)
        if joints:
            w = abs(D - A); n = max(1, round(w / joints)); [C.q(UPW, *[C.P(off(q, A + (D - A) * i / n + o), (h0 if q == m else h1) + .006) for q, o in ((m, -.02), (e, -.02), (e, .02), (m, .02))], tint(col, .68), far=False) for i in range(1, n)]; k = max(1, round(step / joints)); [C.q(UPW, *[C.P(off(m + step * j / k + d, l), h0 + (h1 - h0) * j / k + .006) for d, l in ((-.02, A), (.02, A), (.02, D), (-.02, D))], tint(col, .68), far=False) for j in range(k)]
        if skirt: sg = -1 if abs(A) < abs(D) and A > 0 else 1; u = way(m); r = np.array((u[1], -u[0])) * (-1 if A > 0 else 1); C.q((r[0], 0, -r[1]), C.P(off(m, A), h0), C.P(off(e, B), h1), C.P(off(e, B), h1 - skirt), C.P(off(m, A), h0 - skirt), edge or tint(col, 1.12))


def rail(kind, a, b, lat, y=0.0, h=1.0, col='#e6d6b4', step=4.0, post=8.0):
    """a stone railing along the road"""
    for m in np.arange(a, b - .1, step):
        e = min(b, m + step); C = cell(kind, m); h0, h1 = float(height(m)) + y, float(height(e)) + y; u = way((m + e) / 2); r = np.array((u[1], -u[0])); T = lambda q, d, z: C.P(off(q, lat + d), (h0 if q == m else h1) + z)
        for z0, z1, w in ((h - .16, h, .17), (0, .18, .15)): [C.q((s * r[0], 0, -s * r[1]), T(m, s * w, z0), T(e, s * w, z0), T(e, s * w, z1), T(m, s * w, z1), col) for s in (-1, 1)]; C.q(UPW, T(m, -w, z1), T(e, -w, z1), T(e, w, z1), T(m, w, z1), tint(col, 1.06))
        [C.q((s * r[0], 0, -s * r[1]), T(m, s * .02, .18), T(e, s * .02, .18), T(e, s * .02, h - .16), T(m, s * .02, h - .16), tint(col, .66), near=False) for s in (-1, 1)]
        n = 7
        for i in range(n):      # little arches: uprights near, a plain band far off
            q = m + (e - m) * (i + .5) / n; p = C.P(off(q, lat), h0 + (h1 - h0) * (i + .5) / n + .18); C.m[False].box(p[0], p[1], p[2], .16, h - .34, .16, tint(col, .94), yaw=math.atan2(u[1], u[0]))
        if abs(m / post - round(m / post)) < .01: p = C.P(off(m, lat), h0); [q.box(p[0], p[1] - .1, p[2], .46, h + .34, .46, tint(col, 1.05), yaw=math.atan2(u[1], u[0])) for q in C.m.values()]


def city():
    for a, b, l, r in Y.floors():
        band('fl', a, b, -3.62, lambda m, l=l: -Y.wide(m, -1), '#c9b190', .10, 4, 1.4, .5, seed=2, edge='#e6d8ba'); band('fl', a, b, 3.62, lambda m: Y.wide(m, 1), '#c9b190', .10, 4, 1.4, .5, seed=3, edge='#e6d8ba')
def river():
    a, b = P.QUAY - 18, P.BR0 - 6; edge = lambda m: Y.bank(m); band('rv', a, b, 3.62, lambda m: edge(m) - .1, '#d2bd98', .12, 4, 2.0, .5, seed=4, edge='#e6d8ba'); band('rv', a, b, -3.62, -9.5, '#cdb692', .12, 4, 2.0, .5, seed=5, edge='#e6d8ba')
    for m in np.arange(a, b, 4.0):      # the wall down into the water
        e = min(b, m + 4); C = cell('rv', m); h0, h1 = float(height(m)) + .12, float(height(e)) + .12; u = way(m); r = (u[1], 0, u[0]); [C.q(r, C.P(off(m, edge(m)), z0 if z0 > 0 else z0), C.P(off(e, edge(e)), z0), C.P(off(e, edge(e)), z1 if z1 < 9 else h1), C.P(off(m, edge(m)), z1 if z1 < 9 else h0), c) for z0, z1, c in ((-1.6, .5, '#6a6a50'), (.5, 99, '#bfa680'))]
    for m in np.arange(a, b - .1, 8.0): rail_at('rv', m, min(b, m + 8), edge)
def rail_at(kind, m, e, f):
    C = cell(kind, m); u = off(e, f(e)) - off(m, f(m)); L = np.hypot(*u); u = u / L; r = np.array((u[1], -u[0])); h0, h1 = float(height(m)) + .12, float(height(e)) + .12; p0, p1 = off(m, f(m) - .25), off(e, f(e) - .25); T = lambda k, d, z: C.P((p0 if k == 0 else p1) + r * d, (h0 if k == 0 else h1) + z); col = '#e9dab8'
    for z0, z1, w in ((.86, 1.02, .19), (0, .18, .16)): [C.q((s * r[0], 0, -s * r[1]), T(0, s * w, z0), T(1, s * w, z0), T(1, s * w, z1), T(0, s * w, z1), col) for s in (-1, 1)]; C.q(UPW, T(0, -w, z1), T(1, -w, z1), T(1, w, z1), T(0, w, z1), tint(col, 1.06))
    [C.q((s * r[0], 0, -s * r[1]), T(0, s * .02, .18), T(1, s * .02, .18), T(1, s * .02, .86), T(0, s * .02, .86), tint(col, .66), near=False) for s in (-1, 1)]
    x, y, z = C.P(p0, h0 - .1); [q.box(x, y, z, .5, 1.36, .5, tint(col, 1.05), yaw=math.atan2(u[1], u[0])) for q in C.m.values()]


def bridge():
    """870 m of pale stone and iron: low arches on round-nosed piers, broad walks, a railing of iron lotus"""
    a, b = P.BR0 - 8, P.BR1 + 4; S = '#dcc8a0'; W = 5.35; span = 43.5; n = round((b - a - 30) / span); piers = [a + 15 + (b - a - 30) * i / n for i in range(n + 1)]
    for sd in (-1, 1): band('br', a, b, sd * 3.62, sd * W, '#d2bd98', .13, 4, 1.3, .3, seed=6, edge='#ece0c4')
    def under(m):      # how high over the river the arch stands here
        i = max(0, min(n - 1, int((m - piers[0]) / (piers[1] - piers[0])))); t = (m - piers[i]) / (piers[i + 1] - piers[i]); top = float(height(m)) - 1.15
        return -2.0 if not 0.045 < t < .955 or m < piers[0] or m > piers[-1] else max(-2.0, 1.2 + (top - 1.2) * (1 - (2 * t - 1) ** 2) ** .5)
    for m in np.arange(a, b - .1, 2.9):
        e = min(b, m + 2.9); C = cell('br', m); u = way(m); r = np.array((u[1], -u[0])); z0, z1 = under(m), under(e); h0, h1 = float(height(m)) + .13, float(height(e)) + .13
        for s in (-1, 1): C.q((s * r[0], 0, -s * r[1]), C.P(off(m, s * W), z0), C.P(off(e, s * W), z1), C.P(off(e, s * W), h1), C.P(off(m, s * W), h0), S); C.q((s * r[0], 0, -s * r[1]), C.P(off(m, s * (W + .16)), h0 - .5), C.P(off(e, s * (W + .16)), h1 - .5), C.P(off(e, s * (W + .16)), h1 - .1), C.P(off(m, s * (W + .16)), h0 - .1), tint(S, 1.1)); C.q(UPW, C.P(off(m, s * W), h0 - .1), C.P(off(e, s * W), h1 - .1), C.P(off(e, s * (W + .16)), h1 - .1), C.P(off(m, s * (W + .16)), h0 - .1), tint(S, 1.12), far=False)
        C.q((0, -1, 0), C.P(off(m, -W), z0), C.P(off(e, -W), z1), C.P(off(e, W), z1), C.P(off(m, W), z0), tint(S, .62))
    for m in piers:
        C = cell('br', m)
        for s in (-1, 1): x, y, z = C.P(off(m, s * (W + .4)), -2.5); [q.lathe(x, y, z, [(2.0, 0), (2.0, 4.6), (1.2, 5.6), (.1, 5.9)], 9 if f else 18, tint(S, 1.03)) for f, q in C.m.items()]
    G = '#2f4a44'
    for sd in (-1, 1):
        for m in np.arange(a, b - .1, 4.35):
            e = min(b, m + 4.35); C = cell('br', m); u = way(m); r = np.array((u[1], -u[0])); T = lambda q, d, z: C.P(off(q, sd * (W - .16) + d), float(height(q)) + .13 + z); yaw = math.atan2(u[1], u[0])
            C.q((-sd * r[0], 0, sd * r[1]), T(m, 0, 1.0), T(e, 0, 1.0), T(e, 0, 1.1), T(m, 0, 1.1), G, near=False)      # (the iron itself is nl_rail, stood along it by country.py)
            p = T(m, 0, -.05); [q.box(*p, .34, 1.32, .34, tint(S, 1.08), yaw=yaw) for q in C.m.values()]
def canals():
    """still water in straight cuts beside the road, mud banks, a stone sluice at each end"""
    for a, b, l, w in Y.CANALS:
        still = float(min(height(np.arange(a, b, 4)))) - 1.15; lo = lambda m: still; rr = np.random.default_rng(int(a))
        for m in np.arange(a, b, 8.0):
            e = min(b, m + 8); C = cell('cl', m); Q = lambda l0, l1, z0, z1, c, g=0: C.q(UPW, C.P(off(m, l0), lo(m) + z0), C.P(off(e, l0), lo(e) + z0), C.P(off(e, l1), lo(e) + z1), C.P(off(m, l1), lo(m) + z1), c, 0, g); Q(l - w / 2, l + w / 2, 0, 0, '#2c5054', .62); up = float(height(m)) - 1.15 - still; Q(l - w / 2 - 1.7, l - w / 2, 1.0 + up, -.06, tint('#7a6238', .9 + .2 * rr.random())); Q(l + w / 2, l + w / 2 + 1.7, -.06, 1.0 + up, tint('#7a6238', .9 + .2 * rr.random())); Q(l - w / 2 - 2.3, l - w / 2 - 1.7, .98 + up, 1.0 + up, '#5f7a36'); Q(l + w / 2 + 1.7, l + w / 2 + 2.3, 1.0 + up, .98 + up, '#5f7a36')
            for sd in (-1, 1):      # a grassy lip out over the cut's edge
                i, o = l + sd * (w / 2 + 2.3), l + sd * (w / 2 + 6.6); o = math.copysign(max(abs(o), 6.0), o); lo_, hi_ = sorted((i, o)); za, zb = (1.06, .96) if i < o else (.96, 1.06); Q(lo_, hi_, za + up, zb + up, tint('#6f8a3a', .88 + .2 * rr.random()))
def giza():
    a, b = P.TEMPLE0 - 40, P.END + 2; f = lambda m: Y.apron(m)
    for sd in (-1, 1): band('av', a, b, sd * 3.62, lambda m, sd=sd: sd * f(m), '#cfb68c', .06, 5, 2.5, .5, seed=8, tone=.09, edge='#e2cfa6')
    from . import way as W; e = min(W.END / W.RIDE, P.END) - .2; band('av', e - 6, P.END + 2, -3.62, 3.62, '#cfb68c', lambda m: float(np.interp(m, (e - .6, e, e + 1.5), (-.4, .03, .06))), .5, seed=13, tone=.06)      # (the stones go on where the race's own surface ends)
    band('av', P.END + 1.9, P.END + 74, -24.5, 24.5, '#cfb68c', .06, 4, 1.7, seed=9, tone=.09); R = np.random.default_rng(12); C = cell('ct', 0); C.o[:] = (0, -300); PIECES['ct0'] = (0, -300)      # and beyond it the great court at the pyramids' feet, softly lit from its own lamps: a paved way to each
    def slab(x0, x1, y0, y1, h, col, glow): C.q(UPW, C.P((x0, y0), h), C.P((x1, y0), h), C.P((x1, y1), h), C.P((x0, y1), h), col, glow)
    y0 = float(at(P.END + 74)[1]); h = float(height(P.END)) + .05
    for x in np.arange(-440, 520, 20):
        for y in np.arange(y0 - 90, -20, 20):
            if y < y0 and abs(x + 10) < 40: continue
            d = min(abs(x + 10), abs(x + 10 - 355), abs(x + 10 + 335)); slab(x, x + 19.7, y, y + 19.7, h - .02, tint('#c9ae82', R.uniform(.88, 1.08)), .13 + .16 * math.exp(-d / 26) + .10 * math.exp(-(-20 - y) / 60))
    for cx in (0, 355, -335):
        for y in np.arange(y0, -24, 8): slab(cx - 7, cx + 7, y, y + 7.8, h + .03, tint('#ead6ac', R.uniform(.94, 1.05)), .34)
def build():
    PIECES.clear(); pieces.clear(); city(); river(); bridge(); canals(); giza(); A = {}; reach = {}
    for (k, i), q in pieces.items(): n = f'{k}{i}'; A[n] = [q.m[False].pack()] + ([q.m[True].pack()] if k in ('fl', 'av') else []); reach[n] = {'ct': 2600, 'fl': 420, 'rv': 1500, 'br': 3000, 'cl': 900, 'av': 900}[k]
    json.dump({n: [round(v, 2) for v in p] for n, p in PIECES.items()}, open(os.path.join(ROOT, 'tools/cairo/pieces.json'), 'w'), separators=(',', ':')); return A, reach

"""What is laid along the ridden line, the railway and the river, as models of their own in pieces of about 90 m: the elevated railway, the lower road with the street above it, river walls, bridges, kerbs. A piece keeps the compass: x east, z south, y the height over the lake; PIECES says where each stands. [chicago, 28 Dec 2026, after tools/monaco/ways.py]"""
import math
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.prepared import prep
from .forms import *
from . import land, plan, rd, road
from .rd import CONGRESS, END, FBRIDGE, FOOT, KINZIE, LAKE, LTRACKS, MBRIDGE, MICH, OFF, OVER, RAMP, ROAD, STATE1, UNDER, VANBUREN, WABASH, WACKER1, WACKER2, WBRIDGE, WELLS, at, height, off, way
from . import way as W
PIECES, pieces = {}, {}
QTOP = .16; UP, DOWN = (0, 1, 0), (0, -1, 0)
_WD = [(rd.pm(a) if a else 0, END if b is None else rd.pm(b), h, l, r) for a, b, h, l, r in road.WIDTHS]
def half(m): return next((h for a, b, h, *_ in _WD if m < b), _WD[-1][2])
def walk(m, sd): return next(((l if sd < 0 else r) for a, b, h, l, r in _WD if m < b), 4)
DECK = {k: tuple(rd.pm(v) for v in ab) for k, ab in land.DECKS.items()}


class Piece:
    def __init__(s, name, x, y): s.o = np.array((x, y)); s.m = {False: V(1), True: V(1)}; PIECES[name] = (x, y)
    def P(s, p, h): return (p[0] - s.o[0], h, -(p[1] - s.o[1]))
    def look(s, want, a, b, c, d, col, glow=0, gloss=0, near=True, far=True):      # a face that looks the way it should, however its corners were named
        n = np.cross(np.subtract(b, a), np.subtract(d, a)); q = (a, b, c, d) if float(np.dot(n, want)) >= 0 else (b, a, d, c)
        for f, m in s.m.items():
            if (far if f else near): m.quad(*q, col, glow, gloss)
    def slab(s, p, u, y, w, h, d, col, glow=0, gloss=0, near=True, far=True, under=False):      # a box with its middle at the map place p, w along u, d across it
        x, _, z = s.P(p, 0); yaw = math.atan2(u[1], u[0])
        for f, m in s.m.items():
            if (far if f else near):
                m.box(x, y, z, w, h, d, col, yaw=yaw, glow=glow, gloss=gloss)
                if under: v = np.array((-u[1], u[0])); q = [s.P(np.array(p) + np.array(u) * a * w / 2 + v * b * d / 2, y) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); q = q if n[1] < 0 else [q[1], q[0], q[3], q[2]]; m.quad(*q, tint(col, .8), glow)
def cell(kind, p, size=90):
    k = (kind, int(p[0] // size), int(p[1] // size))
    if k not in pieces: pieces[k] = Piece(f'{kind}{k[1]}_{k[2]}'.replace('-', 'n'), (k[1] + .5) * size, (k[2] + .5) * size)
    return pieces[k]
E3 = lambda v: (v[0], 0, -v[1])
class Ride:      # the ridden line as a curve
    at, right, way, off, h = map(staticmethod, (at, rd.right, way, off, height)); len = END
def band(kind, C, a, b, d0, d1, h0, h1, col, step=3.0, want=UP, **k):
    """a strip along a curve from d0 to d1 m right of it, h0 and h1 over it there (numbers, or functions of the metre giving a height over the lake)"""
    M = np.append(np.arange(a, b - step * .3, step), b); H = lambda h, m: h(m) if callable(h) else C.h(m) + h; D = lambda d, m: d(m) if callable(d) else d
    for m0, m1 in zip(M, M[1:]):
        c = cell(kind, C.at(m0)); w = want(m0) if callable(want) else want; col_ = col(m0) if callable(col) else col
        c.look(w, c.P(C.off(m0, D(d0, m0)), H(h0, m0)), c.P(C.off(m1, D(d0, m1)), H(h0, m1)), c.P(C.off(m1, D(d1, m1)), H(h1, m1)), c.P(C.off(m0, D(d1, m0)), H(h1, m0)), col_, **k)
side = lambda C, sd: (lambda m: E3(C.right(m) * sd))
def beam(kind, C, a, b, d, w, h0, h1, col, step=3.0, near=True, far=True, faces='lrtb', **k):
    """a girder that runs along a curve: both sides, top and underside"""
    o = dict(step=step, near=near, far=far, **k)
    if 'l' in faces: band(kind, C, a, b, d - w / 2, d - w / 2, h0, h1, col, want=side(C, -1), **o)
    if 'r' in faces: band(kind, C, a, b, d + w / 2, d + w / 2, h0, h1, tint(col, .94), want=side(C, 1), **o)
    if 't' in faces: band(kind, C, a, b, d - w / 2, d + w / 2, h1, h1, tint(col, 1.1), **o)
    if 'b' in faces: band(kind, C, a, b, d - w / 2, d + w / 2, h0, h0, tint(col, .72), want=DOWN, **o)


# ---- the elevated railway -----------------------------------------------------------------------------------------------
CLEAR = 5.35      # from the street to the underside of a cross girder
def _street(x, y):
    m = rd.find(x, y, LTRACKS - 60, RAMP); return height(m) if math.hypot(*(at(m) - (x, y))) < 60 else 6.2
def _track(P, r=25):
    q = rounded(P, r); C = Curve(q, _street); from scipy.ndimage import gaussian_filter1d as g, maximum_filter1d as mx
    C.H = g(mx(C.H, 41, mode='nearest'), 34, mode='nearest') + CLEAR + .95; return C      # (h: the underside of the long girders)
_a, _b, _c, _d = tuple(at(rd.find(-996, 505, 7000, 8200))), (-969, -904.5), (-337.5, -893.5), (-355, 85.5)
TRACK = _track([(-1520, 508), (_a[0], 507), tuple(at(7950)), tuple(at(8300)), tuple(at(8800)), _b, _c, tuple(at(10300)), _d, (-700, 84.6), (-1560, 83)])
TS = lambda x, y, a=0, b=1e9: float(TRACK.S[(k := np.flatnonzero((TRACK.S >= a) & (TRACK.S <= b)))[np.argmin(np.hypot(*(TRACK.P[k] - (x, y)).T))]])
T_IN, T_BR0, T_BR1 = TS(*at(LTRACKS)), TS(*at(DECK['wells'][0])), TS(*at(DECK['wells'][1])); T_VB, T_WA = TS(*_b), TS(*_c); T_OUT = TS(*_d); T_X = TS(-989.6, 84, 0, T_VB)
def paint(s): return '#6b5546' if s < T_BR0 - 20 else '#7a4636' if s < T_BR1 + 8 else '#6b5546' if s < T_VB - 20 else '#58685a' if s < T_WA - 20 else '#c8a868' if s < T_OUT + 20 else '#6b5546'
HALFT = 4.35
def free(p, more=0): m = rd.find(*p); return math.hypot(*(at(m) - p)) > half(m) + .42 + more
NODECK = [(T_X - 5.5, T_X + 5.5)]


def railway():
    C, k = TRACK, 'el'; a, b = 6, C.len - 6; shown = lambda s: T_IN - 330 < s < T_OUT + 640
    S0, S1 = max(a, T_IN - 330), min(b, T_OUT + 640); st = 3.0
    for s0 in np.arange(S0, S1 - 30, 30):      # long girders, ties, rails, footways
        s1 = min(S1, s0 + 30); col = paint(s0)
        for d in (-3.15, -1.05, 1.05, 3.15): beam(k, C, s0, s1, d, .32, 0, .78, col, step=st, far=abs(d) > 2, faces='lrb')
        band(k, C, s0, s1, -HALFT, HALFT, .97, .97, tint(TIE, .92), step=6, near=False); band(k, C, s0, s1, -HALFT, HALFT, .8, .8, tint(TIE, .55), step=6, near=False, want=DOWN)
        for d in (-2.82, -1.38, 1.38, 2.82): band(k, C, s0, s1, d - .05, d + .05, 1.13, 1.13, RAIL, step=6, far=False, gloss=.6); band(k, C, s0, s1, d + (.05 if d > 0 else -.05), d + (.05 if d > 0 else -.05), .97, 1.13, '#7a5a48', step=6, far=False, want=side(C, 1 if d > 0 else -1))
        for sd in (-1, 1):
            e = sd * (HALFT + .75); beam(k, C, s0, s1, e, .10, .55, 1.05, tint(col, 1.05), step=st, faces='lrb'); band(k, C, s0, s1, sd * HALFT, e, 1.02, 1.02, '#7a6850', step=6); band(k, C, s0, s1, sd * (HALFT + .1), e, .9, .9, tint(TIE, .7), step=6, want=DOWN)
            for y in (1.55, 2.08): beam(k, C, s0, s1, e, .055, y, y + .055, col, step=6, faces='lr', far=y > 2)
    for i, s in enumerate(np.arange(S0, S1, .72)):      # the ties: light falls between them
        c = cell(k, C.at(s)); u, r, h = C.way(s), C.right(s), C.h(s); q = [C.at(s) + r * d + u * e for d, e in ((-HALFT, -.13), (HALFT, -.13), (HALFT, .13), (-HALFT, .13))]; t = TIE if i % 5 else '#66574a'
        c.look(UP, *[c.P(p, h + .97) for p in q], t, far=False); c.look(DOWN, *[c.P(p, h + .78) for p in q], tint(t, .62), far=False)
        if i % 3 == 0:
            for sd in (-1, 1): p = C.off(s, sd * (HALFT + .75)); c.look(E3(r * sd), c.P(p - u * .04, h + 1.02), c.P(p + u * .04, h + 1.02), c.P(p + u * .04, h + 2.1), c.P(p - u * .04, h + 2.1), paint(s), far=False); c.look(E3(-r * sd), c.P(p - u * .04, h + 1.02), c.P(p + u * .04, h + 1.02), c.P(p + u * .04, h + 2.1), c.P(p - u * .04, h + 2.1), paint(s), far=False)
    n = 0
    for s in np.arange(S0 + 4, S1 - 4, 12.4):      # the bents: two posts at the kerbs, a girder across
        if T_BR0 - 1 < s < T_BR1 + 1: continue
        c = cell(k, C.at(s)); u, r, h = C.way(s), C.right(s), C.h(s); col = paint(s); g = _street(*C.at(s)); D = []
        for sd in (-1, 1):
            for e in np.arange(5.1, 11, .3):
                p = C.off(s, sd * e)
                if free(p): D.append(sd * e); break
        if len(D) < 2: continue
        x0, x1 = D[0] - .35, D[1] + .35; mid = C.off(s, (x0 + x1) / 2)
        c.slab(mid, r, h - .95, x1 - x0, .95, .34, col, under=True); c.slab(mid, r, h - .99, x1 - x0, .07, .62, tint(col, 1.08), far=False, under=True); c.slab(mid, r, h - .06, x1 - x0, .07, .62, tint(col, 1.08), far=False)
        for d in D:
            p = C.off(s, d); f = g + QTOP - .3; c.slab(p, r, f, .42, h - .95 - f, .12, col); c.slab(p, r, f, .12, h - .95 - f, .40, tint(col, .92)); c.slab(p, r, f, .62, .75, .62, CONC); n += 1
            for q in (-1, 1): c.slab(C.off(s, d + q * .21), r, f + .7, .07, h - 1.65 - f, .42, tint(col, 1.06), far=False)
            for t, w in ((1.1, .5), (1.6, .9)):      # knees under the girder
                e = -1 if d > 0 else 1; c.slab(C.off(s, d + e * w / 2), r, h - 1.45 + (t - 1.1), w, .5, .12, tint(col, .98), far=False)
        if (int(s / 12.4) % 2) == 0:      # a warm lamp under the girder, over each kerb
            for d in (D[0] * .62, D[1] * .62): p = C.off(s, d); c.slab(p, r, h - 1.22, .5, .16, .26, '#ffd9a0', glow=1); c.slab(p, r, h - 1.08, .7, .1, .42, '#3a3c3a', far=False)
    # three stretches of their own: pennants over Van Buren Street, strings of bulbs over Wabash Avenue
    PEN = ['#d0303c', '#f8f0e0']
    for m in np.arange(VANBUREN + 40, WABASH - 30, 12.4):
        c = cell(k, at(m)); r, u = rd.right(m), way(m); y = height(m) + 5.32; N = 13
        for j in range(N):
            d = -5.4 + 10.8 * (j + .5) / N; yy = y - .28 * (1 - (d / 5.4) ** 2); p = off(m, d); A, B, T_ = c.P(p - r * .3, yy), c.P(p + r * .3, yy), c.P(p, yy - .62); col = PEN[j % 2]
            for w in (1, -1): c.look(E3(u * w), A, B, T_, T_, col, .12, far=False)
    for i, m in enumerate(np.arange(WABASH + 26, LAKE - 20, 6.2)):
        z0, z1 = (-5.2, 5.2) if i % 2 else (5.2, -5.2)
        for j in range(9): t = (j + .5) / 9; mm = m + 6.2 * t; p = off(mm, z0 + (z1 - z0) * t); c = cell(k, p); c.slab(p, way(mm), height(mm) + 5.0 - .3 * math.sin(math.pi * t) + .12, .17, .2, .17, ('#ffe0a0', '#ffca70', '#fff0d0')[j % 3], glow=1, far=j % 2 == 0)
    # bunting from house to house over Division Street and Wells Street, in the chapter's two colours
    for a, b in ((OFF + 40, WELLS - 40), (WELLS + 40, LTRACKS - 40)):
        for i, m in enumerate(np.arange(a, b, 21.0)):
            c = cell('bu', at(m)); e = half(m) + walk(m, 1) - .1; N = 26; ch = road.chapter(m); sg = 1 if i % 2 else -1
            for j in range(N):
                t0 = (j + .5) / N; d = -e + 2 * e * t0; mm = m + sg * 5 * (t0 - .5); yy = height(mm) + 7.4 - 1.0 * (1 - (2 * t0 - 1) ** 2); p = off(mm, d); r = rd.right(mm); u = way(mm); A, B, T_ = c.P(p - r * .24, yy), c.P(p + r * .24, yy), c.P(p, yy - .55)
                for w in (1, -1): c.look(E3(u * w), A, B, T_, T_, ch[3] if j % 2 else ch[4], .06, far=False)
                c.look(E3(-u), c.P(p - r * e / N, yy - .01), c.P(p + r * e / N, yy - .01), c.P(p + r * e / N, yy + .03), c.P(p - r * e / N, yy + .03), '#d8d0c0')
    print('  railway', round(S1 - S0), 'm, posts', n)


STATIONS = [('MADISON', at(8620)), ('QUINCY ROW', at(9010)), ('STATE', at(9480)), ('ADAMS', at(9990)), ('WASHINGTON', at(10480))]
def stations():
    """wooden platforms on both sides of the tracks, a low roof on iron posts, lamps, the street's name"""
    C, k = TRACK, 'es'
    for nm, p in STATIONS:
        s0 = TS(*p) - 34; s1 = s0 + 68
        for sd in (-1, 1):
            i, o = sd * (HALFT + .1), sd * (HALFT + 3.3); m = (i + o) / 2
            for a in np.arange(s0, s1 - 1, 17):
                b = min(s1, a + 17); band(k, C, a, b, i, o, 1.95, 1.95, '#a08058', step=4.25); band(k, C, a, b, i, o, 1.72, 1.72, '#4b3d30', step=4.25, want=DOWN); band(k, C, a, b, i, i, 1.72, 1.95, '#e8c24a', step=4.25, want=side(C, -sd)); band(k, C, a, b, o, o, 1.2, 3.0, '#4f6a5c', step=4.25, want=side(C, sd)); band(k, C, a, b, o, o, 1.95, 3.0, '#6a8474', step=4.25, want=side(C, -sd), far=False); band(k, C, a, b, o - sd * .02, o + sd * .1, 3.0, 3.0, '#d8c79a', step=4.25)
                for q0, q1, y0, y1, w, cl in ((i - sd * .5, m, 5.0, 5.5, UP, '#8c3f34'), (m, o + sd * .7, 5.5, 4.9, UP, '#7a372e')): band(k, C, a + (3 if a == s0 else 0), b - (3 if b == s1 else 0), q0, q1, y0, y1, cl, step=5); band(k, C, a + (3 if a == s0 else 0), b - (3 if b == s1 else 0), q0, q1, y0 - .1, y1 - .1, '#c9b48c', step=5, want=DOWN, glow=.10)
                band(k, C, a + (3 if a == s0 else 0), b - (3 if b == s1 else 0), i - sd * .5, i - sd * .5, 4.72, 5.02, '#e6d8b4', step=5, want=side(C, -sd)); band(k, C, a + (3 if a == s0 else 0), b - (3 if b == s1 else 0), o + sd * .7, o + sd * .7, 4.6, 4.92, '#e6d8b4', step=5, want=side(C, sd))
            for s in np.arange(s0 + 4, s1 - 2, 6.0):
                c = cell(k, C.at(s)); h = C.h(s); u = C.way(s); c.slab(C.off(s, m), u, h + 1.95, .14, 3.5, .14, '#4f6a5c'); c.slab(C.off(s, m), u, h + 5.05, .5, .14, .9, '#ffe2ae', glow=1); c.slab(C.off(s, o - sd * .4), u, h - .1, .22, 1.9, .22, paint(s), far=False)
    return


# ---- the lower road and the street above it ------------------------------------------------------------------------------
TOPL = plan.UPPER      # the upper street's level over the lake
DOWN0 = next(m for m in range(RAMP, FOOT + 80) if height(m) < TOPL - 1.0 - 4.7); DOWN1 = STATE1 + 9      # from where the street above lies over the ride, to where the river opens
A_ = lambda v: (lambda m: v)      # a height over the lake, not over the road
LW, RW = 7.4, 6.6; CEIL = TOPL - .55      # the wall on the left; the row of columns towards the river; the ceiling between the beams
def _bankd(m):      # how far to the right the river's wall stands
    p, r = at(m), rd.right(m)
    for d in np.arange(6, 40, .4):
        if land.RIVER.contains(Point(*(p + r * d))): return d
    return 13.4
_BK = {}
def bank(m): k = round(m / 4) * 4; _BK.setdefault(k, _bankd(k)); return min(_BK[k], 26)


def lower():
    C, k, a, b = Ride, 'lo', DOWN0, DOWN1; ce = lambda m: CEIL; f = lambda m: height(m)
    in_ = side(C, 1); out = side(C, -1)
    # the ramp down, open to the sky, between walls that grow
    r0 = RAMP - 46; topw = lambda m: max(height(m) + .95, TOPL - 2.5 + min(1, max(0, (m - r0) / 60)) * 2.5 + .95)
    for sd, d in ((-1, LW), (1, LW)):
        band(k, C, r0, a, sd * d, sd * d, lambda m: height(m) - .3, topw, CONC, want=side(C, -sd), step=3); band(k, C, r0, a, sd * d, sd * (d + .45), topw, topw, LIME2, step=3); band(k, C, r0, a, sd * (d + .45), sd * (d + .45), lambda m: height(m) - .5, topw, CONC, want=side(C, sd), step=3)
        band(k, C, r0, a, sd * (d - .03), sd * (d - .03), lambda m: height(m) + .16, lambda m: height(m) + .9, CONC2, want=side(C, -sd), step=3, far=False)
    # the walls of the ramp are painted from end to end: on the left the lake with its waves, on the right a skyline of our own; piers between the bays
    m0, m1 = r0 + 12, a - 1.5; top = lambda m: topw(m) - .45
    import random as _r; R = _r.Random(1871)
    for sd, sky in ((-1, ('#f0c27a', '#e8975a', '#c8604a')), (1, ('#e8a860', '#d87a58', '#7a4a6a'))):
        d = sd * (LW - .05); H = lambda v: (lambda m: min(top(m), height(m) + v(m))); q = dict(want=side(C, -sd), step=2.0)
        for i, c_ in enumerate(sky): band(k, C, m0, m1, d, d, H((lambda i: lambda m: 1.0 + 2.1 * i)(i)), H((lambda i: lambda m: 1.0 + 2.1 * (i + 1) if i < 2 else 30)(i)), c_, **q)
        if sd < 0:
            for j, (y, A, w, c_) in enumerate(((3.5, .55, 5.2, '#8fc4b8'), (2.7, .5, 4.1, '#3f8f98'), (1.9, .42, 3.3, '#245f7c'), (1.1, .3, 2.6, '#17405c'))): band(k, C, m0, m1, d - sd * .015 * (j + 1), d - sd * .015 * (j + 1), H(lambda m: .3), H((lambda y, A, w, j: lambda m: y + A * math.sin(m / w + j * 1.7))(y, A, w, j)), c_, **{**q, 'step': 1.4})
        else:
            for j, (lo_, hi, c_, w_) in enumerate(((2.6, 5.0, '#9a5a66', 3.1), (1.6, 3.9, '#5a3f5e', 2.6), (.8, 2.4, '#2c2f4a', 2.2))):
                for m in np.arange(m0, m1 - w_, w_):
                    y = R.uniform(lo_, hi); band(k, C, m, m + w_, d - sd * .015 * (j + 1), d - sd * .015 * (j + 1), H(lambda m: .3), H((lambda y: lambda m: y)(y)), c_, **{**q, 'step': w_})
                    if j == 2: band(k, C, m + .6, m + 1.6, d - sd * .07, d - sd * .07, H((lambda y: lambda m: max(.35, y - .8))(y)), H((lambda y: lambda m: max(.36, y - .45))(y)), '#ffd88a', far=False, glow=.35, **{**q, 'step': 1.0})
        for m in np.arange(m0 - 4, m1 + .2, 15.0): c = cell(k, at(m)); c.slab(off(m, sd * (LW - .16)), way(m), height(m) - .2, .9, top(m) + .2 - height(m) + .2, .34, LIME)
    # the left wall, bay by bay, tiles below and lamps above
    band(k, C, a, b, -LW, -LW, lambda m: f(m) + .1, ce, '#8b8880', want=in_); band(k, C, a, b, -LW + .05, -LW + .05, lambda m: f(m) + .12, lambda m: f(m) + 2.5, '#cfcab9', want=in_, gloss=.35, glow=.03); band(k, C, a, b, -LW + .07, -LW + .07, lambda m: f(m) + 2.5, lambda m: f(m) + 2.68, GREEN, want=in_); band(k, C, a, b, -LW + .06, -LW + .06, lambda m: f(m) + .12, lambda m: f(m) + .5, '#4a5450', want=in_)
    # the ceiling: beams across, the slab between them; its edge to the river
    band(k, C, a, b, -LW, bank, ce, ce, '#6f6c66', want=DOWN, step=4); edge = lambda m: bank(m) + .3
    band(k, C, a, b, edge, edge, A_(CEIL - .5), A_(TOPL + .1), LIME2, want=side(C, 1), step=4); band(k, C, a, b, lambda m: bank(m) - .3, edge, A_(CEIL - .5), A_(CEIL - .5), tint(LIME2, .6), want=DOWN, step=4); band(k, C, a, b, lambda m: bank(m) - .3, lambda m: bank(m) - .3, A_(CEIL - .5), ce, '#7a766e', want=side(C, -1), step=4)
    for i, m in enumerate(np.arange(a + 2, b - 1, 7.0)):
        c = cell(k, at(m)); u, r = way(m), rd.right(m); bd = bank(m); y = CEIL - .62; w = bd + LW; c.slab(off(m, (bd - LW) / 2), r, y, w, .62, .5, '#77736c', under=True); base = min(f(m), 3.4)
        for d in ((RW, bd - .25) if bd > RW + 3.2 else (max(RW, bd - .25),)):      # columns: a fat one at the kerb, a slim one at the water
            fat = d == RW; w_ = .78 if fat else .6; c.slab(off(m, d), r, f(m) - .3, w_, y - f(m) + .3, w_, '#a39e93'); c.slab(off(m, d), r, y - .5, w_ + .4, .5, w_ + .4, '#8f8a80'); c.slab(off(m, d), r, f(m) - .1, w_ + .2, .7, w_ + .2, '#8f8a80', far=False)
            if fat: c.slab(off(m, d - w_ / 2 - .012), r, f(m) + .62, .03, 1.0, w_ * .98, '#e2b04a'); [c.slab(off(m, d - w_ / 2 - .03), r, f(m) + .78 + .32 * j, .03, .14, w_ * .98, DARK, far=False) for j in range(3)]
        c.slab(off(m, -LW + .16), r, f(m) + .1, .34, y - f(m) - .1, .6, '#9a968b')
        if i % 2 == 0:      # lamps: amber over the lane's left, green towards the river, by turns
            col = SODIUM if (i // 2) % 3 else '#a8f0b8'; q = off(m + 3.5, -3.3 if (i // 2) % 2 else 3.0); c.slab(q, u, CEIL - .34, 1.9, .14, .42, col, glow=1, under=True); c.slab(q, u, CEIL - .22, 2.1, .2, .6, '#4a4c4a', far=False)
    # the floor beside the lane to the river's parapet, and the parapet: pale stone with openings
    band(k, C, a, b, 5.9, lambda m: bank(m) + .1, .14, .14, '#8f8c85', step=4); band(k, C, a, b, -LW, -5.4, .14, .14, '#8a8780', step=4)
    band(k, C, a, b, lambda m: bank(m) - .05, lambda m: bank(m) - .05, .1, 1.05, LIME2, want=side(C, -1), step=4); band(k, C, a, b, lambda m: bank(m) + .32, lambda m: bank(m) + .32, .1, 1.05, LIME, want=side(C, 1), step=4); band(k, C, a, b, lambda m: bank(m) - .12, lambda m: bank(m) + .38, 1.05, 1.05, LIME, step=4)
    # the upper street: what a rider sees of it from the river and from Michigan Avenue
    aw = half(OVER) + walk(OVER, 1) + .55; u0, u1 = UNDER - aw, UNDER + aw      # (Michigan Avenue goes across: there the upper street has no edge)
    for a_, b_ in ((a, u0), (u1, b)):
        q = dict(step=4); band(k, C, a_, b_, -LW - 14, lambda m: bank(m) - 4.4, lambda m: TOPL - .04, lambda m: TOPL - .04, '#75736f', **q); band(k, C, a_, b_, lambda m: bank(m) - 4.4, edge, lambda m: TOPL + .11, lambda m: TOPL + .11, '#a9a69e', **q)
        band(k, C, a_, b_, lambda m: bank(m) - 4.4, lambda m: bank(m) - 4.4, lambda m: TOPL - .05, lambda m: TOPL + .11, '#c9c6bc', want=side(C, -1), **q)
        for y0, y1 in ((TOPL + .1, TOPL + .32), (TOPL + .98, TOPL + 1.14)):
            Y0, Y1 = (lambda y: lambda m: y)(y0), (lambda y: lambda m: y)(y1); band(k, C, a_, b_, lambda m: bank(m) + .22, lambda m: bank(m) + .22, Y0, Y1, LIME, want=side(C, 1), **q); band(k, C, a_, b_, lambda m: bank(m) - .12, lambda m: bank(m) - .12, Y0, Y1, LIME, want=side(C, -1), **q); band(k, C, a_, b_, lambda m: bank(m) - .12, lambda m: bank(m) + .22, Y1, Y1, LIME, **q)
        for m in np.arange(a_ + .5, b_, 1.1): c = cell(k, at(m)); c.slab(off(m, bank(m) + .05), way(m), TOPL + .3, .22, .7, .2, LIME2, far=False)
    # the mouth onto the river: a stone arch-front, its face to the evening
    m = b; c = cell(k, at(m)); u = way(m); wv = E3(u); Q = lambda d0, d1, y0, y1, col, o=0: c.look(wv, c.P(off(m, d0, o), y0), c.P(off(m, d1, o), y0), c.P(off(m, d1, o), y1), c.P(off(m, d0, o), y1), col); bd = bank(m)
    Q(-LW - 14, bd + .3, CEIL - .6, TOPL + .95, LIME); Q(-LW - 14, -LW, 0, CEIL - .5, LIME2); Q(-LW - .6, bd + .3, CEIL - .75, CEIL - .55, tint(LIME, 1.05), .06); c.slab(off(m, (bd - LW) / 2, .1), rd.right(m), TOPL + .95, bd + LW + 1.4, .22, .9, LIME)
    # past the mouth: the street above stands on an arcade until the road has climbed up to it; lit cellars behind its arches
    w0, w1 = b, next(m for m in np.arange(b + 60, b + 400, 2) if height(m) > TOPL - .7); d_ = -(half(b + 60) + walk(b + 60, -1) + 4.55); UPT = TOPL + .1
    band(k, C, w0, w1, d_, d_, lambda m: height(m) - .8, A_(UPT), LIME2, want=side(C, 1)); band(k, C, w0, w1, d_ + .3, d_ + .3, A_(UPT - .55), A_(UPT), LIME, want=side(C, 1)); band(k, C, w0, w1, d_ - .8, d_ + .3, A_(UPT), A_(UPT), LIME); band(k, C, w0, w1, d_, d_ + .3, A_(UPT - .55), A_(UPT - .55), tint(LIME, .7), want=DOWN)
    band(k, C, w0, w1, d_ - .1, -8.3, .13, .13, '#a09a8c'); band(k, C, b - 1, b + 46, 8.8, lambda m: bank(m) + .1, .12, .12, '#a09a8c'); band(k, C, b - 1, b + 30, -d_ * 0 - 8.6, -5.0, .11, .11, '#a09a8c'); band(k, C, b - 1, b + 30, 5.0, 9.2, .11, .11, '#a09a8c')
    for i, m in enumerate(np.arange(w0 + 3.2, w1 - 4, 6.4)):
        h0 = height(m) + .13; H = UPT - .75 - h0; c = cell(k, at(m)); c.slab(off(m - 3.2, d_ + .2), way(m), h0 - .6, .9, H + .6, .5, LIME)
        if H < 1.7: continue
        hh = min(H - .25, 4.6); w_ = 2.05; F_ = E3(rd.right(m)); y1 = h0 + max(.4, hh - w_ * .8); g = ('#ffcf86', '#ffb95e', '#f2a24c')[i % 3]
        X = lambda e, y, o: c.P(off(m + e, d_ + o), y); c.look(F_, X(-w_ - .3, h0, .05), X(w_ + .3, h0, .05), X(w_ + .3, y1, .05), X(-w_ - .3, y1, .05), '#6f6a62'); c.look(F_, X(-w_, h0 + .05, .08), X(w_, h0 + .05, .08), X(w_, y1, .08), X(-w_, y1, .08), g, .5)
        n = 7
        for j in range(n):      # the round head
            a0, a1 = .03 + (math.pi - .06) * j / n, .03 + (math.pi - .06) * (j + 1) / n; r_ = w_ * .8
            for e_, o_, col, gl in ((1 + .3 / w_, .05, '#6f6a62', 0), (1, .08, g, .5)): c.look(F_, X(w_ * e_ * math.cos(a0), y1, o_), X(w_ * e_ * math.cos(a0), y1 + r_ * e_ * math.sin(a0), o_), X(w_ * e_ * math.cos(a1), y1 + r_ * e_ * math.sin(a1), o_), X(w_ * e_ * math.cos(a1), y1, o_), col, gl)
        for e in (-w_ / 3, w_ / 3): c.slab(off(m + e, d_ + .1), way(m), h0, .09, y1 - h0 + .9, .09, '#33413a', far=False)
        c.slab(off(m, d_ + .1), way(m), y1 - .05, 2 * w_, .1, .1, '#33413a', far=False)
    # the mouth of the way down
    m = a; c = cell(k, at(m)); wv = E3(-way(m)); Q(-LW - 14, bank(m) + .3, CEIL - .6, TOPL + .95, LIME); Q(LW, bank(m) + .3, f(m) - .3, CEIL, CONC)


def crossing():
    """Michigan Avenue where it lies over the lower road and over the river: its deck, parapets and the bridge's steel"""
    k, C = 'mb', Ride; a, b = DECK['michigan']; h = half(MBRIDGE); w = h + walk(MBRIDGE, 1); river0, river1 = a, next(m for m in range(int(MBRIDGE), int(b) + 40) if not land.RIVER.buffer(2).contains(Point(*at(m))))
    e0, e1 = a - 4, b + 26; band(k, C, e0, e1, -h, h, -.3, -.3, '#3b3a3c')
    for sd in (-1, 1):
        band(k, C, e0, e1, sd * h, sd * (w + .5), .16, .16, '#96928a'); band(k, C, e0, e1, sd * h, sd * h, 0, .17, '#cfcbc0', want=side(C, -sd))
        band(k, C, e0, e1, sd * (w + .5), sd * (w + .5), -1.0, .3, '#6e4a3a', want=side(C, sd))
        for y0, y1, t in ((.16, .4, .3), (1.0, 1.16, .34)): beam(k, C, e0, e1, sd * (w + .3), t, y0, y1, '#7a4c3a')
        for m in np.arange(e0, e1, 1.25):
            c = cell(k, at(m)); c.slab(off(m, sd * (w + .3)), way(m), height(m) + .38, .09, .64, .09, '#7a4c3a', far=False)
        for m in np.arange(e0 + 4, e1, 15.0): c = cell(k, at(m)); c.slab(off(m, sd * (w + .3)), way(m), height(m) + .16, .5, 1.25, .5, '#8a5844')
        # the lattice under the roadway: deep at the banks, slim in the middle
        L_ = river1 - river0; dp = lambda m: 1.3 + 3.6 * abs(2 * (min(max(m, river0), river1) - river0) / L_ - 1) ** 1.8; F = lambda q: (lambda m: height(m) - .9 - dp(m) * q)
        for q in (0, 1): beam(k, C, river0, river1, sd * w, .4, (lambda q: lambda m: height(m) - 1.25 - dp(m) * q)(q), (lambda q: lambda m: height(m) - .85 - dp(m) * q)(q), '#7a4636')
        for i, m in enumerate(np.arange(river0, river1 - 3, 4.0)):
            c = cell(k, at(m)); p0, p1 = (m, m + 4) if i % 2 else (m + 4, m)
            for s_ in (sd, -sd): c.look(E3(rd.right(m) * s_), c.P(off(p0, sd * w), F(1)(p0)), c.P(off(p0 + .35, sd * w), F(1)(p0)), c.P(off(p1 + .35, sd * w), F(0)(p1)), c.P(off(p1, sd * w), F(0)(p1)), '#84503e')
    band(k, C, e0, e1, -w - .5, w + .5, -.55, -.55, '#5d5a55', want=DOWN)
    for m in np.arange(e0 + 2, e1, 6): c = cell(k, at(m)); c.slab(at(m), rd.right(m), height(m) - 1.1, 2 * w, .5, .35, '#6e4a3a', far=False, under=True)


def bridges():
    """the other bridges the ride goes over: the double-deck one with the railway on its back, and the Drive's over the river's mouth"""
    C, k = Ride, 'br'
    a, b = DECK['wells']; h = half(WBRIDGE); w = h + 3.4; e0, e1 = a - 6, b + 1; col = '#7a4636'; T = lambda m: TRACK.h(TS(*at(m), T_BR0 - 40, T_BR1 + 40))
    band(k, C, e0, b + 6, -h, h, -.3, -.3, '#3b3a3c'); band(k, C, e0, e1, -w - .4, w + .4, -.7, -.7, '#4a3a32', want=DOWN)
    for sd in (-1, 1):
        band(k, C, e0, e1, sd * h, sd * w, .16, .16, '#8a7660'); band(k, C, e0, e1, sd * h, sd * h, 0, .17, '#cfcbc0', want=side(C, -sd)); band(k, C, e0, e1, sd * (w + .4), sd * (w + .4), -1.6, .2, tint(col, .9), want=side(C, sd))
        x = sd * (h + .75); beam(k, C, a, b, x, .5, .2, .75, col); beam(k, C, a, b, x, .5, lambda m: T(m) - 1.0, lambda m: T(m) - .1, col)      # the great trusses between road and pavement carry the tracks
        n = 12; P = np.linspace(a, b, n + 1)
        for i, (m0, m1) in enumerate(zip(P, P[1:])):
            c = cell(k, at(m0)); c.slab(off(m0, x), way(m0), height(m0), .42, T(m0) - 1 - height(m0), .42, col)
            for r_ in (sd, -sd):
                y0, y1 = height(m0) + .5, T(m0) - .8; p, q = ((m0, y0), (m1, y1)) if i < n / 2 else ((m0, y1), (m1, y0)); c.look(E3(rd.right(m0) * r_), c.P(off(p[0], x), p[1]), c.P(off(p[0] + .5, x), p[1]), c.P(off(q[0], x), q[1]), c.P(off(q[0] - .5, x), q[1]), tint(col, 1.08))
        for y0, y1 in ((.3, .4), (1.05, 1.16)): beam(k, C, e0, e1, sd * (w + .2), .1, y0, y1, col)
        for m in np.arange(e0, e1, 1.4): cell(k, at(m)).slab(off(m, sd * (w + .2)), way(m), height(m) + .2, .08, .9, .08, col, far=False)
        for m, e in ((a - 5, 1),):      # a keeper's house at each corner, copper on its roof
            c = cell(k, at(m)); p = off(m, sd * (w + 3.4)); u = way(m); c.slab(p, u, -1, 5.2, height(m) + 1.4, 5.2, LIME2); c.slab(p, u, height(m) + .4, 4.6, 4.8, 4.6, LIME); [c.slab(p, u, height(m) + 1.4, a_, 2.6, b_, '#e6b47a', glow=.5) for a_, b_ in ((4.64, 2.4), (2.4, 4.64))]; c.slab(p, u, height(m) + 5.2, 5.4, .4, 5.4, LIME); x_, _, z_ = c.P(p, 0); [M_.lathe(x_, height(m) + 5.6, z_, [(3.7, 0), (2.2, 1.9), (.1, 3.0)], 4, '#6f9a86') for M_ in c.m.values()]
    a, b = DECK['drive']; h = half(rd.MOUTH); w = h + 3; band(k, C, a - 6, b + 6, -h, h, -.3, -.3, '#3b3a3c'); band(k, C, a - 6, b + 6, -w - .5, w + .5, -1.4, -1.4, '#8d8a83', want=DOWN)
    for sd in (-1, 1):
        band(k, C, a - 6, b + 6, sd * h, sd * (w + .5), .16, .16, '#96928a'); band(k, C, a - 6, b + 6, sd * h, sd * h, 0, .17, '#cfcbc0', want=side(C, -sd)); arch = lambda m: height(m) - 1.4 - 3.6 * (2 * (min(max(m, a), b) - a) / (b - a) - 1) ** 2; band(k, C, a - 6, b + 6, sd * (w + .5), sd * (w + .5), arch, lambda m: height(m) + .2, LIME2, want=side(C, sd))
        for y0, y1, t_ in ((.16, .4, .42), (1.0, 1.2, .46)): beam(k, C, a - 6, b + 6, sd * (w + .25), t_, y0, y1, LIME)
        for m in np.arange(a - 6, b + 6, 1.1): cell(k, at(m)).slab(off(m, sd * (w + .25)), way(m), height(m) + .38, .3, .64, .24, LIME2, far=False)
        for m in np.arange(a - 4, b + 5, 17): cell(k, at(m)).slab(off(m, sd * (w + .25)), way(m), height(m) + .16, .8, 1.35, .7, LIME)


def quays():
    """the river's walls and the lake's: pale stone, a dark line at the water, a coping"""
    near = prep(ROAD.buffer(700)); n = 0; low_ = LineString([at(m) for m in np.arange(RAMP, STATE1 + 30, 6)]); water = [(land.RIVER.union(land.SOUTHBR), 'r'), (box(-3000, -4300, 3900, 4500).difference(land.CITY_S.union(land.CITY_N).union(land.POINT).union(land.PIER).union(land.RIVER)), 'l')]; beach = land.BEACH.buffer(8)
    for W_, kd in water:
        for g in getattr(W_, 'geoms', [W_]):
            for ring in [g.exterior, *g.interiors]:
                q = list(ring.simplify(.25).coords); P = []
                for a, b in zip(q, q[1:]): j = max(1, math.ceil(math.dist(a, b) / 14)); P += [(a[0] + (b[0] - a[0]) * i / j, a[1] + (b[1] - a[1]) * i / j) for i in range(j)]
                P.append(P[0])
                for a, b in zip(P, P[1:]):
                    mid = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    if not near.contains(mid) or beach.contains(mid) or mid.x < -2600: continue
                    if kd == 'l' and land.RIVER.buffer(1).contains(mid): continue
                    a_, b_ = np.array(a), np.array(b); u = (b_ - a_) / (np.hypot(*(b_ - a_)) + 1e-9); o = np.array((u[1], -u[0])); o = o if g.contains(Point(*((a_ + b_) / 2 + o * .5))) else -o; c = cell('qu', (a_ + b_) / 2); w = E3(o)
                    if g.contains(Point(*((a_ + b_) / 2 - o * .5))): continue
                    m = rd.find(mid.x, mid.y, STATE1 - 40, WACKER2 + 160); d = math.hypot(*(at(m) - (mid.x, mid.y))); up = kd == 'r' and mid.y < 262 and d < 32; low = kd == 'r' and mid.y < 420 and not up and ROAD.distance(mid) < 34 and -470 < mid.x < 140
                    t0 = t1 = 1.75 if kd == 'l' else 5.6
                    if up: t0, t1 = (height(rd.find(*v, STATE1 - 40, WACKER2 + 160)) + QTOP for v in (a, b))
                    if low: t0 = t1 = 3.4
                    if ROAD.distance(mid) < 9.5: h_ = min(height(rd.find(mid.x, mid.y)) - .9, 5.6 if not up else 99); t0 = t1 = h_      # under a bridge the wall stays below its deck
                    Q = lambda p, e, h: c.P(p + o * e, h); n += 1
                    c.look(w, Q(a_, 0, -1.5), Q(b_, 0, -1.5), Q(b_, 0, .45), Q(a_, 0, .45), '#4f5a50'); c.look(w, Q(a_, 0, .45), Q(b_, 0, .45), Q(b_, 0, t1 - .35), Q(a_, 0, t0 - .35), LIME2); c.look(w, Q(a_, .16, t0 - .38), Q(b_, .16, t1 - .38), Q(b_, .16, t1), Q(a_, .16, t0), LIME); c.look(UP, Q(a_, .16, t0), Q(b_, .16, t1), Q(b_, -1.3, t1), Q(a_, -1.3, t0), LIME)
                    if up and ROAD.distance(mid) > 9.2:      # the river walk goes right up to the wall, an iron rail on it
                        c.look(UP, Q(a_, -1.2, t0 - .03), Q(b_, -1.2, t1 - .03), Q(b_, -max(1.4, d - 8.9), t1 - .03), Q(a_, -max(1.4, d - 8.9), t0 - .03), '#a09a8c'); L_ = math.dist(a, b); k_ = max(1, round(L_ / 2.6))
                        for y_ in (.52, 1.0): c.look(-np.array(w), Q(a_, -.3, t0 + y_), Q(b_, -.3, t1 + y_), Q(b_, -.3, t1 + y_ + .07), Q(a_, -.3, t0 + y_ + .07), '#33413a'); c.look(w, Q(a_, -.24, t0 + y_), Q(b_, -.24, t1 + y_), Q(b_, -.24, t1 + y_ + .07), Q(a_, -.24, t0 + y_ + .07), '#33413a')
                        for i_ in range(k_): q_ = a_ + (b_ - a_) * i_ / k_ - o * .27; c.slab(q_, u, t0 + (t1 - t0) * i_ / k_, .09, 1.1, .09, '#33413a', far=False)
                    if kd == 'r' and not up and ROAD.distance(mid) > 9.5 and low_.distance(mid) > 24:      # a paved quay along the wall, so that no lawn hangs over it
                        c.look(UP, Q(a_, -1.3, t0 - .05), Q(b_, -1.3, t1 - .05), Q(b_, -9.5, t1 - .05), Q(a_, -9.5, t0 - .05), '#a09a8c')
                        if low: c.look(w, Q(a_, -9.4, 3.3), Q(b_, -9.4, 3.3), Q(b_, -9.4, 5.7), Q(a_, -9.4, 5.7), LIME2); c.look(UP, Q(a_, -9.3, 5.7), Q(b_, -9.3, 5.7), Q(b_, -12, 5.7), Q(a_, -12, 5.7), LIME)
                    if t0 > 4:
                        for y in np.arange(1.6, min(t0, t1) - .7, 1.15): c.look(w, Q(a_, .02, y), Q(b_, .02, y), Q(b_, .02, y + .07), Q(a_, .02, y + .07), tint(LIME2, .82), far=False)
    print('  river and lake walls', n)


class Walk:      # a path across the park from p to q, on the lawn
    def __init__(s, p, q): s.p, s.u = np.array(p, float), np.subtract(q, p) / math.dist(p, q); s.len = math.dist(p, q); s.n = np.array((s.u[1], -s.u[0]))
    at = lambda s, m: s.p + s.u * m; right = lambda s, m: s.n; way = lambda s, m: s.u; off = lambda s, m, d: s.at(m) + s.n * d; h = lambda s, m: land.ground(*s.at(m)) + .1
FX, FY = plan.FOUNTAIN
PATHS = [((-126, -150), (-126, -500)), ((-126, -625), (-126, -1000)), ((-126, -1052), (-126, -1700)), ((20, -150), (20, -1010)), ((20, -1042), (20, -1700)), *[((-176, y), (330, y)) for y in (-250, -420, -700, -860, -1200, -1380, -1560)], *[((FX + 66 * math.cos(a), FY + 66 * math.sin(a)), (FX + 150 * math.cos(a), FY + 150 * math.sin(a))) for a in (math.radians(v) for v in (215, 250, 290, 325, 40, 140))]]
def park():
    """paths of pale gravel across the park, and a round one about the fountain"""
    for p, q in PATHS:
        C = Walk(p, q); N = [m for m in np.arange(0, C.len - 6, 6) if ROAD.distance(Point(*C.at(m + 3))) > 11]
        for m in N: band('pk', C, m, m + 6, -2.4, 2.4, 0, 0, '#b9ab8c', step=6)
    n = 40
    for i in range(n):
        a, b = i * math.tau / n, (i + 1) * math.tau / n; C = Walk((FX + 66 * math.cos(a), FY + 66 * math.sin(a)), (FX + 66 * math.cos(b), FY + 66 * math.sin(b)))
        if ROAD.distance(Point(*C.at(5))) > 9: band('pk', C, 0, C.len, -3, 3, 0, 0, '#b9ab8c', step=11)


ON = []      # where the ride turns off, the street it leaves goes on: (from, to) on the map
def _on():
    for m, L in ((5326, 420), (6150, 520), (9143, 330), (9762, 118), (10744, 96), (13606, 300), (13956, 360), (14278, 420), (16098, 520)):
        u = way(m - 26); u = np.array((round(u[0]), round(u[1])), float) if max(abs(u)) > .985 else u; p = at(m - 4) + u * 10; q = p + u * L; ON.append((tuple(p), tuple(q)))
_on()
PAST = (tuple(at(END - 1) - way(END - 1) * 13), tuple(at(END - 1) + way(END - 1) * 170))      # and past the finish line the drive runs on through the park
def onward():
    """those streets themselves: asphalt, a yellow line, kerbs and pavements"""
    for p, q in ON:
        C = Walk(p, q); far_ = [m for m in np.arange(0, C.len - 8, 8)]
        for m in far_:
            if land.RIVER.buffer(3).contains(Point(*C.at(m + 4))): break
            e = 0 if m > 14 else .03; band('on', C, m, m + 8, -4.6, 4.6, .02 - e, .02 - e, '#4b4a4d', step=8); band('on', C, m, m + 8, -.16, .16, .05, .05, '#d8a83e', step=8, far=False)
            for sd in (-1, 1): band('on', C, m, m + 8, sd * 4.6, sd * 9, .17, .17, '#a9a69e', step=8); band('on', C, m, m + 8, sd * 4.6, sd * 4.6, -.1, .18, '#c9c6bc', want=side(C, -sd), step=8)

    C = Walk(*PAST); z = lambda m: max(land.ground(*C.at(m)) + .12, height(END - 1) + .035 - .012 * max(0, m - 13)); q = dict(step=6)
    band('pk', C, 0, 181, lambda m: -max(5.6, 7.4 - m * .1), lambda m: max(5.6, 7.4 - m * .1), z, z, '#4b4a4d', **q)
    for sd in (-1, 1): band('pk', C, 0, 168, sd * 5.6, sd * 9, lambda m: z(m) + .15, lambda m: z(m) + .15, '#a9a69e', **q); band('pk', C, 0, 168, sd * 5.6, sd * 5.6, lambda m: z(m) - .1, lambda m: z(m) + .16, '#c9c6bc', want=side(C, -sd), **q); band('pk', C, 0, 168, sd * 9, sd * 9, lambda m: z(m) - .8, lambda m: z(m) + .15, '#a9a69e', want=side(C, sd), **q)



SAND = Polygon([tuple(off(m, 11.2)) for m in range(4360, 5296, 8)] + [tuple(off(m, 230)) for m in range(5290, 4350, -30)]).buffer(0).intersection(land.LAND.buffer(6)).union(land.BEACH.buffer(4)).difference(ROAD.buffer(11.1))      # all the shore at the curve
def beach():
    """pale sand from the walk down to the lake at the curve"""
    from shapely.prepared import prep as pr
    g = SAND; P_ = pr(g); x0, y0, x1, y1 = g.bounds; h = lambda x, y: max(land.ground(x, y) + .17, -.5); k = 6
    for x in np.arange(x0, x1, k):
        for y in np.arange(y0, y1, k):
            if P_.contains(Point(x + k / 2, y + k / 2)): c = cell('sa', (x, y)); c.look(UP, c.P((x, y), h(x, y)), c.P((x + k, y), h(x + k, y)), c.P((x + k, y + k), h(x + k, y + k)), c.P((x, y + k), h(x, y + k)), '#e6d3a2')


def build(only=None):
    for f in (beach, railway, stations, lower, crossing, bridges, quays, park, onward):
        if only is None or f.__name__ in only: f()
    A = {}
    for k, p in pieces.items(): name = f'{k[0]}{k[1]}_{k[2]}'.replace('-', 'n'); A[name] = (p.m[False], p.m[True])
    print('  pieces', len(A), 'corners', sum(len(a.V) for a, _ in A.values()), 'far', sum(len(b.V) for _, b in A.values()), 'largest', max((len(a.V), n) for n, (a, _) in A.items())); return A

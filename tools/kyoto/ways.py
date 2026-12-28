"""The walls of the canals and rivers and the four bridges, laid along the road as models of their own, about 100 m each. A piece keeps the compass: x east, z south, y the height over the sea; PIECES says where each stands. (method: tools/venice/ways.py)"""
import math
import numpy as np
from shapely.geometry import Point
from .forms import V, tint, rgb
from . import land, plan
from .plan import at, find, height, off, river, way
PIECES, pieces = {}, {}
S1, S2, COPE, TIMBER = '#8f897c', '#7d776b', '#b4ac9c', '#6a4a34'


class Piece:
    def __init__(s, name, x, y): s.o = np.array((x, y)); s.m = {False: V(1), True: V(1)}; PIECES[name] = (x, y); pieces[name] = s; [setattr(m, 'fine', 100) for m in s.m.values()]
    def P(s, p, h): return (p[0] - s.o[0], h, -(p[1] - s.o[1]))
    def look(s, want, a, b, c, d, col, far=True, near=True, glow=0, gloss=0):      # a face that looks the way it should, however its corners were named
        n = np.cross(np.subtract(b, a), np.subtract(d, a)); n = n if np.linalg.norm(n) > 1e-9 else np.cross(np.subtract(c, b), np.subtract(d, b)); q = (a, b, c, d) if float(np.dot(n, want)) >= 0 else (b, a, d, c)
        for f, m in s.m.items():
            if (far if f else near): m.quad(*q, col, glow, gloss)
def cell(p, kind, size=120):
    n = f'wy_{kind}{int(p[0] // size)}_{int(p[1] // size)}'.replace('-', 'n'); return pieces.get(n) or Piece(n, (p[0] // size + .5) * size, (p[1] // size + .5) * size)
at_road = lambda p: land.ROAD.distance(Point(*p)) < 230
unit = lambda v: np.array(v, float) / (np.hypot(*v) + 1e-9)


def wall(P, tops, foot, out, kind='ed', batter=.06, cope=.55, bands=3, glow=.03, rail=None):
    """a stone wall along the points P (its top edge), out (+1 left of the line, −1 right): where the water is; tops: the height at each point"""
    P = [np.array(p, float) for p in P]; r = np.random.default_rng(int(abs(P[0][0]) + abs(P[0][1])))
    for i, (a, b) in enumerate(zip(P, P[1:])):
        u = unit(b - a); n = np.array((-u[1], u[0])) * out; c = cell((a + b) / 2, kind); ta, tb = tops[i], tops[i + 1]; o3 = (n[0], 0, -n[1]); W = lambda p, d, h: c.P(p + n * d, h); H = max(.4, min(ta, tb) - foot)
        c.look(o3, W(a, batter * H, foot), W(b, batter * H, foot), W(b, 0, tb - .22), W(a, 0, ta - .22), S1, near=False)
        L = math.dist(a, b); k = max(1, round(L / 1.7)); rows = max(2, round(H / .62))
        for j in range(rows):      # courses of stones, each its own grey
            y0, y1 = j / rows, (j + 1) / rows; sh = .5 * (j % 2)
            for q in range(k + 1):
                t0, t1 = max(0, (q - sh) / k), min(1, (q + 1 - sh) / k)
                if t1 - t0 < .02: continue
                f = lambda t, y: c.P(a + (b - a) * t + n * batter * H * (1 - y), foot + ((ta + (tb - ta) * t - .22) - foot) * y); c.look(o3, f(t0, y0), f(t1, y0), f(t1, y1), f(t0, y1), tint([S1, S2, '#989184', '#857f70'][r.integers(4)], r.uniform(.86, 1.1) * (.62 + .38 * min(1, (y0 * H) / .7))), far=False, glow=glow)
        c.look(o3, W(a, .08, ta - .24), W(b, .08, tb - .24), W(b, .08, tb + .06), W(a, .08, ta + .06), COPE, glow=glow); c.look((0, 1, 0), W(a, .08, ta + .06), W(b, .08, tb + .06), W(b, -cope, tb + .06), W(a, -cope, ta + .06), tint(COPE, 1.05), glow=glow); c.look((-o3[0], 0, -o3[2]), W(a, -cope, ta - .3), W(b, -cope, tb - .3), W(b, -cope, tb + .06), W(a, -cope, ta + .06), S2, glow=glow)
        if rail: rails(c, a - n * .2, b - n * .2, ta + .06, tb + .06, rail)
    for e, i in ((0, 0), (-1, -1)):      # its two ends
        u = unit(P[1] - P[0]) if e == 0 else unit(P[-1] - P[-2]); n = np.array((-u[1], u[0])) * out; c = cell(P[e], kind); s = -1 if e == 0 else 1; t = tops[i]; c.look((s * u[0], 0, -s * u[1]), c.P(P[e] + n * .2, foot), c.P(P[e] - n * cope, foot), c.P(P[e] - n * cope, t + .06), c.P(P[e] + n * .08, t + .06), S2, glow=glow)


def rails(c, A, B, y0, y1, kind='wood', h=.92):
    L = math.dist(A, B); u = unit(B - A); n = np.array((-u[1], u[0])); col = {'wood': TIMBER, 'stone': '#a8a294', 'red': '#a8402c', 'low': '#5a4a3a'}[kind]; h = .5 if kind == 'low' else h
    def slab(t0, t1, lo, hi, w, far=True, col=col):
        P = lambda t, y, s: c.P(A + (B - A) * t + n * w * s, y0 + (y1 - y0) * t + y)
        for s in (-1, 1): c.look((n[0] * s, 0, -n[1] * s), P(t0, lo, s), P(t1, lo, s), P(t1, hi, s), P(t0, hi, s), col, far=far, glow=.06)
        c.look((0, 1, 0), P(t0, hi, -1), P(t1, hi, -1), P(t1, hi, 1), P(t0, hi, 1), tint(col, 1.12), far=far, glow=.08)
    slab(0, 1, h - .1, h + .03, .075); (kind != 'low') and slab(0, 1, h * .46, h * .55, .05); k = max(1, round(L / (2.0 if kind != 'low' else 1.6))); w = .075
    for i in range(k + 1): t = i / k; slab(max(0, t - w / L), min(1, t + w / L), -.1, h + (.16 if i % 4 == 0 and kind != 'low' else 0), w, far=i % 2 == 0)


def bridge(b, kind, deep, rail, half=5.05):
    M, H = b['m'], b['half']; c = Piece(f"wy_br{int(M)}", *at(M)); T = np.linspace(-H, H, max(5, int(2 * H / 2.0) + 1)); foot = b['foot']; col = {'timber': '#5f4432', 'stone': '#a39c8e', 'slab': '#9c9587'}[kind]; q = lambda t, d: off(M + t, d); y = lambda t: height(M + t)
    for s in (-1, 1):
        for t0, t1 in zip(T, T[1:]):
            r = off(M + t0, 1) - off(M + t0, 0); f3 = (s * r[0], 0, -s * r[1]); a, e, a1, e1 = q(t0, s * half), q(t1, s * half), q(t0, s * (half + .14)), q(t1, s * (half + .14)); h0, h1 = y(t0) + .02, y(t1) + .02
            c.look(f3, c.P(a, h0 - deep), c.P(e, h1 - deep), c.P(e, h1), c.P(a, h0), col, glow=.05); c.look(f3, c.P(a1, h0 - .2), c.P(e1, h1 - .2), c.P(e1, h1 + .34), c.P(a1, h0 + .34), tint(col, 1.2), glow=.07); i0, i1 = q(t0, s * (half - .5)), q(t1, s * (half - .5)); c.look((0, 1, 0), c.P(i0, h0 + .34), c.P(i1, h1 + .34), c.P(e1, h1 + .34), c.P(a1, h0 + .34), tint(col, 1.25), glow=.07); c.look((-f3[0], 0, -f3[2]), c.P(i0, h0 + .2), c.P(i1, h1 + .2), c.P(i1, h1 + .34), c.P(i0, h0 + .34), col, glow=.05)
            if s > 0: m0, m1 = q(t0, -half), q(t1, -half); c.look((0, -1, 0), c.P(m0, h0 - deep), c.P(m1, h1 - deep), c.P(e, h1 - deep), c.P(a, h0 - deep), tint(col, .6), glow=.03)
            rails(c, q(t0, s * (half - .12)), q(t1, s * (half - .12)), h0 + .34, h1 + .34, rail, .86)
        for t in (-H, H): u = way(M + t) * (-1 if t < 0 else 1); [c.look((u[0], 0, -u[1]), c.P(q(t, s * (half - .5)), y(t) - deep), c.P(q(t, s * (half + .14)), y(t) - deep), c.P(q(t, s * (half + .14)), y(t) + .34), c.P(q(t, s * (half - .5)), y(t) + .34), col)]
    step = {'timber': 11.5, 'stone': 15.5, 'slab': 99}[kind]; n = int(2 * (H - 6) / step)
    for i in range(n + 1 if kind != 'slab' else 0):      # the piers
        t = -n * step / 2 + i * step; top = y(t) - deep
        for m in c.m.values():
            far = m is c.m[True]
            if kind == 'timber':
                for d in (-4.3, -1.5, 1.5, 4.3): p = c.P(q(t, d), foot); m.lathe(p[0], p[1], p[2], [(.27, 0), (.23, top - foot)], 7 if not far else 4, '#54402f', .05)
                A, B = c.P(q(t, -4.9), top - .45), c.P(q(t, 4.9), top - .45); m.rod(A, B, .26, .26, 5, '#5f4a38'); A, B = c.P(q(t, -4.4), foot + 3.4), c.P(q(t, 4.4), foot + 3.4); m.rod(A, B, .13, .13, 4, '#5f4a38')
            else:
                p = c.P(q(t, 0), foot); yaw = math.atan2(-way(M + t)[1], way(M + t)[0]); m.box(p[0], p[1], p[2], 1.8, top - foot, 10.4, '#8f887a', yaw=-yaw if False else yaw, glow=.05); [m.lathe(*c.P(q(t, d), foot), [(.9, 0), (.9, top - foot - .4), (.2, top - foot)], 8 if not far else 5, '#8a8375', .05) for d in (-5.2, 5.2)]


def build():
    pieces.clear(); PIECES.clear(); T = lambda m: height(m) + .27; seg = lambda a, b, st=6: np.unique(np.r_[np.arange(a, b, st), b])
    # the willow canal: the street's side, the teahouses' side, and on past both ends
    a, b = plan.SHIRA[0], plan.SHIRA[1] - 30; ms = seg(a, b); c1 = land.CROSS['shira']; wall([off(m, -6.3) for m in ms], [T(m) for m in ms], plan.W_SHIRA - 1.2, 1, rail='low'); ends = (np.array(land._a) - land._u * 60, np.array(land._b) + land._u * 130); n = np.array((-land._u[1], land._u[0]))
    for s in (-1, 1): p = [np.array(land._a) - land._u * d + n * s * 5.1 for d in (60, 45, 30, 15, 0)]; wall(p if s > 0 else p, [T(a)] * 5, plan.W_SHIRA - 1.2, -s)
    wall([off(m, -16.5) for m in ms], [T(m) for m in ms], plan.W_SHIRA - 1.2, -1); u = land._u
    under = lambda p, t: min(t, height(find(*p, plan.SHIRA[1] - 60, plan.HEIAN[0] + 60)) - .8) if land.ROAD.distance(Point(*p)) < 6.6 else t      # [28 Dec 2026] where the street goes over the canal, the wall stays below its bridge (its coping lay across the lane)
    for s in (-1, 1): p = [np.array(land._b) + u * d + n * s * 5.1 for d in np.arange(0, 131, 2.5)]; wall(p, [under(q, max(T(b), 51.75)) for q in p], plan.W_SHIRA - 1.2, -s)
    # the cherry canal
    a, b = land.PATH0 - 4, plan.PATH[1] - 10; ms = seg(a, b); wall([off(m, -6.3) for m in ms], [T(m) for m in ms], plan.W_PATH - 1.2, 1); wall([off(m, -16.5) for m in ms], [T(m) for m in ms], plan.W_PATH - 1.2, -1); p0, q0 = np.array(land._p), np.array(land._q); n = np.array((-q0[1], q0[0]))
    for s in (-1, 1): p = [p0 + q0 * d + n * s * 5.1 for d in np.arange(0, 91, 5)]; far_ = [q for q in p if land.ROAD.distance(Point(*q)) > 5.0]; k = next((i for i, (u_, v_) in enumerate(zip(far_, far_[1:]), 1) if np.hypot(*(v_ - u_)) > 5.5), len(far_)); [wall(g, [59.85] * len(g), plan.W_PATH - 1.2, -s) for g in (far_[:k], far_[k:]) if len(g) > 1]
    e = [off(a, -17), off(a, -5.9)]; wall(e, [T(a)] * 2, plan.W_PATH - 1.2, 1)
    # the Kamo beside its bank road, and the wall on the far shore by the bridge
    ms = seg(plan.BANK[0] - 14, plan.BANK[1] + 4); wall([off(m, 6.2) for m in ms], [T(m) for m in ms], plan.W_KAMO - 1.6, -1, batter=.16)
    # the river at Arashiyama: the quay on its north bank, the road on its south bank
    ms = seg(plan.QUAY[0] - 26, plan.QUAY[1] + 4); wall([off(m, 6.1) for m in ms], [T(m) for m in ms], plan.W_OI - 1.4, -1, batter=.3, rail='low'); ms = seg(plan.FARB[0] - 6, plan.FARB[1]); wall([off(m, 6.0) for m in ms], [T(m) for m in ms], plan.W_OI - 1.4, -1, batter=.3, rail='low')
    # soft banks: a rim of mown earth round the flooded fields and the two ponds, so that the water ends in a clean line
    from .ground import ground_at
    for name, poly, lv in [w for w in land.WATERS if 'Paddy' in w[0] or w[0] in ('Hirosawa', 'Kyōko-chi')]:
        pad = 'Paddy' in name; wide, back = (4.6, 1.0) if pad else (8.0, 1.5); g = poly.buffer(-back - (2 if pad else 4)).buffer(2 if pad else 4); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); L = g.exterior; n = max(12, int(L.length / 3.2)); ring = [np.array(L.interpolate(k / n, normalized=True).coords[0]) for k in range(n)]; T = []
        for k in range(n):
            t = unit(ring[(k + 1) % n] - ring[k - 1]); o = np.array((t[1], -t[0])); o = o if not g.contains(Point(*(ring[k] + o * .5))) else -o; w = min(wide, land.ROAD.distance(Point(*ring[k])) - 4.7); T.append(None if w < .8 else (ring[k], ring[k] + o * w * .3, ring[k] + o * w, o, max(lv + .3, ground_at(*(ring[k] + o * w)) + .05), max(lv + .22, ground_at(*ring[k]) + .1), max(lv + .42, ground_at(*(ring[k] + o * w * .3)) + .14)))
        for k in range(n):
            a, b = T[k], T[(k + 1) % n]
            if a is None or b is None or not at_road(a[0]): continue
            c = cell((a[0] + b[0]) / 2, 'bk'); q = (-a[3][0], 0, a[3][1]); col = tint('#3d4c28', .94 + .12 * ((k * 7) % 10) / 10); c.look(q, c.P(a[0], lv - .7), c.P(b[0], lv - .7), c.P(b[0], b[5]), c.P(a[0], a[5]), '#4a4030'); c.look((0, 1, 0), c.P(a[0], a[5]), c.P(b[0], b[5]), c.P(b[1], b[6]), c.P(a[1], a[6]), col); c.look((0, 1, 0), c.P(a[1], a[6]), c.P(b[1], b[6]), c.P(b[2], b[4]), c.P(a[2], a[4]), col)
    foot = {'Tatsumi-bashi': plan.W_SHIRA, 'Sakura-bashi': plan.W_PATH, 'Kamo-Ōhashi': plan.W_KAMO, 'Togetsukyō': plan.W_OI}
    for b in plan.BR: b['foot'] = foot[b['name']] - 2.6; bridge(b, *{'slab': ('slab', .5, 'red'), 'stone': ('stone', .9, 'stone'), 'timber': ('timber', .75, 'wood')}[b['kind']])
    print(f'  {len(pieces)} lengths of wall and bridge'); return {n: (lambda far, p=p: p.m[bool(far)]) for n, p in pieces.items() if p.m[False].V}, {n: 2200 for n in pieces}

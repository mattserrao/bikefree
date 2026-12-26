"""The old velodrome, one place in its own metres: x east, −z north of the middle of its field, y over the track. A bank of worn concrete round the 500 m, terraces behind it all the way round, an old roofed stand over the finish and a smaller one across the field, the cut the gate's road comes in through, the gatehouse, the masts.
seats() gives everyone in it a place: js/world/toolbox/life/bowl-crowd.js. [roubaix treatment, 25 Dec 2026]"""
import math
import numpy as np
from . import plan
from .plan import LS, RB, track
from .forms import *
LAP = 2 * LS + 2 * math.pi * RB; O0, O1, O2 = 2.2, 10.4, 11.3      # the bank from … to; the first step
G = [plan.at(m) for m in np.arange(plan.IN - 150, plan.IN + .1, 1.0)]; GP = np.array(G); GM = np.arange(plan.IN - 150, plan.IN + .1, 1.0); HALF = 5.7      # the road that comes in, half as wide as its cut
P3 = lambda m, o, y: (lambda p: (p[0], y, -p[1]))(track(m, o)[0])
def cutd(m, o): p = track(m, o)[0]; return float(np.min(np.hypot(*(GP - p).T)))
def ease(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
def bank(m):      # how high the bank's lip stands
    m %= LAP; b = math.pi * RB; e = min(((m - c + LAP / 2) % LAP) - LAP / 2 for c in (0,)) if False else 0
    def into(a, z): return min(m - a, z - m) if a <= m <= z else -min((a - m) % LAP, (m - z) % LAP)
    return 1.5 + 2.9 * max(ease((into(LS, LS + b) + 16) / 34), ease((into(2 * LS + b, LAP) + 16) / 34))
def lip(o, m): t = max(0, (o - O0) / (O1 - O0)); return bank(m) * t ** 1.45 * open_(m)
_OP = {}
def open_(m):      # 0 where the road comes in over it, 1 a good way off: there the bank flattens out
    k = round(m % LAP, 2)
    if k not in _OP: _OP[k] = ease((min(cutd(k, o) for o in (6.5, 8.5, O1)) - HALF + .4) / 15.)
    return _OP[k]
HOME, BACK = (47., 117.), (LS + math.pi * RB + 22, LS + math.pi * RB + 100)      # the two stands with roofs
def tiers(m):      # steps, rise, depth
    m %= LAP
    return (23, .47, .86) if HOME[0] <= m <= HOME[1] else (17, .47, .86) if BACK[0] <= m <= BACK[1] else (13, .43, .86)
def back(m): n, r, d = tiers(m); return O2 + n * d, bank(m) + .45 + n * r
def grid(step, near=1.0):
    q, m = [], 0.
    while m < LAP - .01: q.append(m); d = min(cutd(m, o) for o in (4, 10, 17, 24)); m += near if d < 14 else step
    return q + [LAP]
EDGES = [*HOME, *BACK]
def snapped(Q): return sorted(set([round(v, 3) for v in Q if min(abs(v - e) for e in EDGES) > .8] + [round(e, 3) for e in EDGES]))


@thing('vd_track', reach=1600)
def vtrack(far):
    m = K(700); Q = grid(4 if far else 2); OO = [O0, 4.0, 5.6, 7.3, 9.0, O1] if not far else [O0, 5.6, O1]; R = np.random.default_rng(3)
    for a, b in zip(Q, Q[1:]):
        k = .985 + .03 * R.random(); mid = (a + b) / 2
        for o, p in zip(OO, OO[1:]):
            t = tint(CONC, k * (1.0 - .10 * (p - O0) / 8)); m.face(P3(a, o, lip(o, a) + .025), P3(b, o, lip(o, b) + .025), P3(b, p, lip(p, b) + .025), P3(a, p, lip(p, a) + .025), t, (0, 1, 0))
        for o, p in ((-4.6, -1.2), (-1.2, O0)): m.face(P3(a, o, .035), P3(b, o, .035), P3(b, p, .035), P3(a, p, .035), tint(CONC, k * (1.0 if o < -2 else 1.02)), (0, 1, 0))
        m.face(P3(a, -4.6, -.9), P3(b, -4.6, -.9), P3(b, -4.6, .035), P3(a, -4.6, .035), tint(CONC2, .8), tuple(np.array((track(mid, -5)[0] - track(mid, -4)[0])[[0, 0, 1]]) * (1, 0, -1)))      # (its inner edge goes down into the grass)      # (the flat the riders use, over the road's own surface)
        if cutd(mid, 10.6) > HALF:      # the lip: a white rail over a low wall with painted boards
            h0, h1 = bank(a), bank(b); l0, l1 = lip(O1, a) - .05, lip(O1, b) - .05; c = [WHITE, '#22408c', '#c8283a', WHITE, '#f2cf1c', '#2f6fc0'][int(mid // 8) % 6]; q = lambda s_, o, y: P3(s_, o, y)
            inn = np.array(track(mid, 0)[0] - track(mid, 1)[0]); to = (inn[0], 0, -inn[1])
            m.face(q(a, O1, h0), q(b, O1, h1), q(b, O1, h1 + .95), q(a, O1, h0 + .95), c, to); (h0 - l0 > .12 or h1 - l1 > .12) and m.face(q(a, O1, l0), q(b, O1, l1), q(b, O1, h1), q(a, O1, h0), CONC2, to); m.face(q(a, O1 + .12, h0), q(b, O1 + .12, h1), q(b, O1 + .12, h1 + .95), q(a, O1 + .12, h0 + .95), tint(CONC2, .9), (-to[0], 0, -to[2])); m.face(q(a, O1 - .02, h0 + .95), q(b, O1 - .02, h1 + .95), q(b, O1 + .16, h1 + .95), q(a, O1 + .16, h0 + .95), WHITE, (0, 1, 0))
        for o, w, c in ((-3.1, .95, '#5a93c4'), (-2.45, .10, '#2b2b2b'), (-.35, .07, '#2b2b2b'), (O0 - .1, .13, '#b4382e'), (6.4, .11, '#3a63a8')):      # the painted lines: the blue band inside, the black, the red, the stayers'
            y = lambda s_, q_: (lip(q_, s_) if q_ > O0 else 0) + (.055 if o > -2 else .05); m.face(P3(a, o - w / 2, y(a, o - w / 2)), P3(b, o - w / 2, y(b, o - w / 2)), P3(b, o + w / 2, y(b, o + w / 2)), P3(a, o + w / 2, y(a, o + w / 2)), c, (0, 1, 0))
    # the finish: a white band and a black line from the grass to the lip
    f = plan.LINE_Y + LS / 2
    for o, p in zip([-3.6, *OO[:-1]], OO):
        yy = lambda o_, e: (lip(o_, f) if o_ > O0 else .01) + e
        for u, v, c, e in ((-.9, .9, WHITE, .065), (-.09, .09, '#1c1c1e', .075)): m.face(P3(f + u, o, yy(o, e)), P3(f + v, o, yy(o, e)), P3(f + v, p, yy(p, e)), P3(f + u, p, yy(p, e)), c, (0, 1, 0))
    return m


def terraces(part, parts):
    def f(far):
        m = K(710 + part); Q = snapped(grid(4)); R = np.random.default_rng(5 + part); lo, hi = LAP * part / parts, LAP * (part + 1) / parts
        for a, b in zip(Q, Q[1:]):
            mid = (a + b) / 2
            if not lo <= mid < hi: continue
            n, r, d = tiers(mid); inn = np.array(track(mid, 0)[0] - track(mid, 1)[0]); to = (inn[0], 0, -inn[1]); out = (-to[0], 0, -to[2]); h0, h1 = bank(a) + .45, bank(b) + .45; k = .92 + .1 * R.random()
            if cutd(mid, 10.8) > HALF: m.face(P3(a, O1 + .1, h0), P3(b, O1 + .1, h1), P3(b, O2, h1), P3(a, O2, h0), tint(CONC2, k), (0, 1, 0))
            for i in range(n):
                o = O2 + i * d
                if cutd(mid, o + d / 2) < HALF: continue
                y = (i + 1) * r; m.face(P3(a, o, h0 + y - r), P3(b, o, h1 + y - r), P3(b, o, h1 + y), P3(a, o, h0 + y), tint(CONC2, k * .82), to); m.face(P3(a, o, h0 + y), P3(b, o, h1 + y), P3(b, o + d, h1 + y), P3(a, o + d, h0 + y), tint(CONC, k * .96), (0, 1, 0))
            # the wall behind, brick, with pilasters and blind arches; its parapet
            o = O2 + n * d
            if cutd(mid, o) < HALF + .4: continue
            t0, t1 = h0 + n * r, h1 + n * r; e = o + .5; i0 = len(m.C); m.face(P3(a, e, -.6), P3(b, e, -.6), P3(b, e, t1 + 1.25), P3(a, e, t0 + 1.25), tint(BRICK, .92 + .12 * R.random()), out); m.C[i0:] = [c * (.7 if v[1] < 0 else 1) for c, v in zip(m.C[i0:], m.V[i0:])]
            m.face(P3(a, o, t0), P3(b, o, t1), P3(b, o, t1 + 1.25), P3(a, o, t0 + 1.25), BRICK2, to); m.face(P3(a, o - .06, t0 + 1.25), P3(b, o - .06, t1 + 1.25), P3(b, e + .1, t1 + 1.25), P3(a, e + .1, t0 + 1.25), STONE, (0, 1, 0)); m.face(P3(a, e + .1, t0 + .95), P3(b, e + .1, t1 + .95), P3(b, e + .1, t1 + 1.25), P3(a, e + .1, t0 + 1.25), STONE, out)
            if b - a > 2.5:
                g = e + .06; w = 1.15; hh = min(t0, t1); y0, y1 = hh * .30, hh * .72; u = lambda s_, y: P3(mid + s_, g, y); m.face(u(-w, y0), u(w, y0), u(w, y1), u(-w, y1), '#3a2a28', out); m.tri(u(-w, y1), u(w, y1), u(0, y1 + .75), '#3a2a28', out)
                for s_ in (-w - .12, w + .12): m.face(P3(mid + s_ - .12, g + .03, y0 - .2), P3(mid + s_ + .12, g + .03, y0 - .2), P3(mid + s_ + .12, g + .03, y1 + .2), P3(mid + s_ - .12, g + .03, y1 + .2), STONE, out)
                m.face(P3(a - .3, e + .22, -.5), P3(a + .3, e + .22, -.5), P3(a + .3, e + .22, t0 + .95), P3(a - .3, e + .22, t0 + .95), BRICK3, out); [m.face(P3(a + z, e, -.5), P3(a + z, e + .22, -.5), P3(a + z, e + .22, t0 + .95), P3(a + z, e, t0 + .95), BRICK2, (track(a + z * 9, e)[0][0] - track(a, e)[0][0], 0, -(track(a + z * 9, e)[0][1] - track(a, e)[0][1]))) for z in (-.3, .3)]
        # where a higher stand ends, its side closes it
        for e_ in EDGES:
            if not lo <= e_ < hi: continue
            nA, rA, d = tiers(e_ + .5); nB, rB, _ = tiers(e_ - .5); hi_, lo_ = ((nA, rA), (nB, rB)) if nA > nB else ((nB, rB), (nA, rA)); sg = -1 if nA > nB else 1; p, q = track(e_, 0)[0], track(e_ + sg, 0)[0]; to = (q[0] - p[0], 0, -(q[1] - p[1])); h = bank(e_) + .45
            for i in range(hi_[0]):
                o = O2 + i * d; y0 = h + min(i + 1, lo_[0]) * lo_[1] if i < lo_[0] else -.5; y1 = h + (i + 1) * hi_[1]
                if y1 > y0: m.face(P3(e_, o, y0), P3(e_, o + d, y0), P3(e_, o + d, y1), P3(e_, o, y1), tint(BRICK2, 1.0), to); m.face(P3(e_, o, y1), P3(e_, o + d, y1), P3(e_, o + d, y1 + .95), P3(e_, o, y1 + .95), WHITE, to)
            o = O2 + hi_[0] * d; m.face(P3(e_, o - .1, -.5), P3(e_, o + .5, -.5), P3(e_, o + .5, h + hi_[0] * hi_[1] + 1.25), P3(e_, o - .1, h + hi_[0] * hi_[1] + 1.25), BRICK2, to)
        return m
    return f
for _p in range(4): thing(f'vd_terr{_p}', reach=1600)(terraces(_p, 4))


@thing('vd_cut', reach=900)
def cutwalls(far):
    """the walls either side of the road that comes in through the terraces, as high as the steps beside them; the gatehouse at its outer end"""
    m = K(720)
    def ohere(p):      # how far outside the ridden line a place lies on the south end of the home straight or in the bend before it
        x, y = p
        if y >= -LS / 2: return y + LS / 2, x - RB
        r = math.hypot(x, y + LS / 2); a = math.atan2(x, -(y + LS / 2)); return (math.pi / 2 - a) * -RB, r - RB
    def top(p):
        s_, o = ohere(p)
        if o < O1 - .15: return None
        n, r, d = tiers(s_); i = min(n, max(0, int((o - O2) / d) + 1)); return bank(s_) + .45 + i * r + 1.05 if o < O2 + n * d + .6 else None
    N = np.c_[np.gradient(GP[:, 1]), -np.gradient(GP[:, 0])]; N /= np.hypot(*N.T)[:, None]
    for sd in (-1, 1):
        W = GP + N * sd * HALF; T = [top(p) or (5.2 if gate_at() + 1.5 < GM[i] < plan.IN - 34 else None) for i, p in enumerate(W)]; to = lambda i: (-N[i][0] * sd, 0, N[i][1] * sd)
        for i in range(len(W) - 1):
            if T[i] is None or T[i + 1] is None: continue
            a, b = W[i], W[i + 1]; h = max(T[i], T[i + 1]); q = lambda p, y, e=0: (p[0] + N[i][0] * sd * e, y, -(p[1] + N[i][1] * sd * e)); c = tint(CONC2 if (i // 6) % 2 else CONC, .95)
            m.face(q(a, -.3), q(b, -.3), q(b, h), q(a, h), c, to(i)); m.face(q(a, h, -.05), q(b, h, -.05), q(b, h, .35), q(a, h, .35), WHITE, (0, 1, 0)); m.face(q(a, h - .22, -.05), q(b, h - .22, -.05), q(b, h, -.05), q(a, h, -.05), WHITE, to(i)); m.face(q(a, -.3, .35), q(b, -.3, .35), q(b, h, .35), q(a, h, .35), tint(CONC2, .8), tuple(-v for v in to(i)))
            if h > 3.4 and not far:
                for lo, hi, cc in ((-.2, .95, '#22408c'), (.95, 1.12, WHITE), (3.05, 3.22, WHITE), (3.22, 3.62, '#c8283a')): m.face(q(a, lo, -.02), q(b, lo, -.02), q(b, hi, -.02), q(a, hi, -.02), cc, to(i))
            if h > 3.4 and i % 6 == 3: m.face(q(a - (b - a) * .1, 1.32, -.025), q(b + (b - a) * 1.7, 1.32, -.025), q(b + (b - a) * 1.7, 2.88, -.025), q(a - (b - a) * .1, 2.88, -.025), WHITE, to(i))
            if h > 3.4 and i % 6 == 3: m.face(q(a, 1.42, -.05), q(W[min(i + 1, len(W) - 1)] * 2 - a, 1.0, -.03) if False else q(b + (b - a) * 1.6, 1.42, -.05), q(b + (b - a) * 1.6, 2.78, -.05), q(a, 2.78, -.05), ['#22408c', '#c8283a', '#f2cf1c', '#2f8a5a'][(i // 6) % 4], to(i))
            if h > 3.4 and i % 6 == 3 and not far:      # a white wheel painted on each
                v = to(i); g_ = lambda e: q((a + b) / 2 + (b - a) * .8, 2.1, e)
                for r_, e, cc in ((.56, -.07, WHITE), (.45, -.085, ['#22408c', '#c8283a', '#f2cf1c', '#2f8a5a'][(i // 6) % 4]), (.10, -.10, WHITE)): m.lathe(*g_(e), [(r_, 0), (.01, .004)], 16, cc, axis=v)
    # its floor: concrete slabs from the gate to the track
    for i in range(0, len(GP) - 3, 3):
        if GM[i] < gate_at() - 9: continue
        a, b = GP[i], GP[i + 3]; q = lambda p, j, w: (p[0] + N[j][0] * w, .012, -(p[1] + N[j][1] * w)); far_ = min(HALF + .1, 9)
        for w0, w1 in ((-far_, 0), (0, far_)):
            c = [(p[0] + N[j][0] * w, p[1] + N[j][1] * w) for p, j, w in ((a, i, w0), (b, i + 3, w0), (b, i + 3, w1), (a, i, w1))]
            if max(ohere(v)[1] for v in c) < O1: continue
            m.face(q(a, i, w0), q(b, i + 3, w0), q(b, i + 3, w1), q(a, i, w1), tint(CONC, .97), (0, 1, 0))
    F = np.array([plan.at(v) for v in np.arange(gate_at() - 9, plan.IN + 12.1, 3.0)]); U = np.gradient(F, axis=0); U /= np.hypot(*U.T)[:, None]; M_ = np.c_[U[:, 1], -U[:, 0]]
    for i in range(len(F) - 1):      # and under it and the track's cut edge a second one, so that no gap opens on the way in
        q = lambda j, w: (F[j][0] + M_[j][0] * w, -.012, -(F[j][1] + M_[j][1] * w)); m.face(q(i, -6.5), q(i + 1, -6.5), q(i + 1, 7.2), q(i, 7.2), tint(CONC, .97), (0, 1, 0))
    return m
def gate_at():
    """where the gatehouse stands: the metre at which the road leaves the terraces' outer wall behind, seen from inside"""
    for i in range(len(GP)):
        x, y = GP[i]; r = math.hypot(x, y + LS / 2) if y < -LS / 2 else x
        if r - RB < O2 + 13 * .86 + 4.2: return float(GM[i])


@thing('vd_gate', reach=1800)
def gate(far):
    """the gatehouse: two square brick towers with flags, a wide arch between them, the name in white letters, lamps"""
    m = K(721); W, H, D = 5.6, 8.6, 5.0      # half its opening … its height, its depth
    for s_ in (-1, 1):
        x = s_ * (W + 2.5); m.box(x, -.6, 0, 5.0, 14.6, D, BRICK); m.box(x, 14.0, 0, 5.6, .5, D + .6, STONE); m.box(x, 14.5, 0, 4.4, 1.5, D - .6, BRICK2); m.box(x, 16.0, 0, 5.0, .4, D, STONE); m.lathe(x, 16.4, 0, [(2.6, 0), (2.2, .8), (.9, 2.4), (.12, 3.4), (.08, 9.2)], 4 if far else 8, SLATE)
        for z, t in ((-D / 2, -1), (D / 2, 1)):
            for y in (3.0, 7.0, 10.6): m.face((x - .75, y, z + t * .04), (x + .75, y, z + t * .04), (x + .75, y + 2.0, z + t * .04), (x - .75, y + 2.0, z + t * .04), LIT, (0, 0, t), .55); m.box(x, y + 2.0, z + t * .06, 2.0, .28, .16, STONE); m.box(x, y - .2, z + t * .06, 1.9, .2, .2, STONE)
            for e in (-2.35, 2.35): m.box(x + e, -.4, z + t * .06, .5, 14.2, .24, BRICK3)
            m.box(x, .6, z + t * .06, 5.1, .3, .14, STONE)
    n = 8 if far else 18; A = [(-W * math.cos(t), 4.4 + 3.6 * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]
    for z, t in ((-D / 2 + .3, -1), (D / 2 - .3, 1)):
        for (a, b), (c, d) in zip(A, A[1:]): m.face((a, b, z), (c, d, z), (c, 12.2, z), (a, 12.2, z), BRICK, (0, 0, t)); r = lambda q: (q[0] * 1.09, 4.4 + (q[1] - 4.4) * 1.13); e, f = r((a, b)), r((c, d)); m.face((a, b, z + t * .08), (c, d, z + t * .08), (f[0], f[1], z + t * .08), (e[0], e[1], z + t * .08), STONE, (0, 0, t))
        m.box(0, 12.2, z, 2 * W + .4, .5, 1.0, STONE); m.box(0, 9.1, z + t * .10, 10.4, 2.15, .12, '#22408c'); m.word('VÉLODROME', 0, 9.55, z + t * .18, 1.05, WHITE, back=t > 0, glow=.45)
        for x in (-W + .1, W - .1): m.box(x, 0, z, .5, 4.5, .6, STONE)
    for (a, b), (c, d) in zip(A, A[1:]): m.face((a, b, -D / 2 + .3), (c, d, -D / 2 + .3), (c, d, D / 2 - .3), (a, b, D / 2 - .3), tint(BRICK2, .8), (0, -1, 0))
    m.box(0, 12.7, 0, 2 * W + .2, 1.1, 1.2, BRICK2); m.box(0, 13.8, 0, 2 * W + .4, .3, 1.6, STONE)
    return m


def canopy(span, high, cols):
    def f(far):
        """a stand's old roof: riveted trusses on posts at the back, corrugated iron, a white fringe of boards, lamps under it"""
        m = K(730 + int(high)); a, b = span; Q = np.linspace(a, b, cols); n, r, d = tiers((a + b) / 2); ob = O2 + n * d; h = lambda s_: bank(s_) + .45 + n * r
        inn = np.array(track((a + b) / 2, 0)[0] - track((a + b) / 2, 1)[0]); to = (inn[0], 0, -inn[1]); of = O2 + 1.6
        top = max(h(a), h(b)) + 3.9; front = top + 1.5
        for s_ in Q:
            m.rod(P3(s_, ob - .2, h(s_)), P3(s_, ob - .2, top + .2), .16, .16, 6, '#3d5a50'); m.rod(P3(s_, ob - .2, top), P3(s_, of, front), .13, .10, 5, '#3d5a50'); m.rod(P3(s_, ob - .2, top - 2.2), P3(s_, of + 1.2, front - .1), .11, .09, 5, '#3d5a50')
            if not far:
                for t in np.linspace(.12, .86, 6): p = np.array(P3(s_, ob - .2 + (of - ob) * t, top + (front - top) * t)); q = np.array(P3(s_, ob - .2 + (of + 1.2 - ob) * min(1, t + .08), top - 2.2 + (front - .1 - top + 2.2) * min(1, t + .08))); m.rod(p, q, .05, .05, 3, '#3d5a50')
            m.ball(*P3(s_, of + 2.2, front - .55), .22, '#fff0d0', 6, .95)
        w0, w1 = a - 1.4, b + 1.4; seg = np.linspace(w0, w1, 13)
        for i, (u, v) in enumerate(zip(seg, seg[1:])):
            c = tint('#6d7f78', .94 + .1 * (i % 3) / 2); m.face(P3(u, ob + 1.1, top + .28), P3(v, ob + 1.1, top + .28), P3(v, of - .7, front + .42), P3(u, of - .7, front + .42), c, (0, 1, 0)); m.face(P3(u, ob + 1.1, top + .20), P3(v, ob + 1.1, top + .20), P3(v, of - .7, front + .34), P3(u, of - .7, front + .34), '#a89c86', (0, -1, 0))
        z = of - .72; m.face(P3(w0, z, front - .75), P3(w1, z, front - .75), P3(w1, z, front + .5), P3(w0, z, front + .5), WHITE, to); L_ = b - a
        for i in range(int(L_ / 2.4)): s_ = a + 1.2 + i * 2.4; m.tri(P3(s_ - 1.2, z, front - .75), P3(s_ + 1.2, z, front - .75), P3(s_, z, front - 1.25), WHITE, to)
        o = ob - .1; m.face(P3(a, o, h(a) + 1.2), P3(b, o, h(b) + 1.2), P3(b, o, top + .1), P3(a, o, top + .1), '#5c4a3c', to); m.face(P3(a, ob + .55, h(a) + 1.2), P3(b, ob + .55, h(b) + 1.2), P3(b, ob + .55, top + .1), P3(a, ob + .55, top + .1), BRICK, tuple(-v for v in to))
        for s_ in (a, b): sg = -1 if s_ == a else 1; m.tri(P3(s_, ob, top + .2), P3(s_, ob, top - 2.2), P3(s_, of + .4, front + .2), '#6d7f78', (0, 0, -sg if abs(track(a, 0)[1]) < 1 else sg))
        # flags' poles and a clock on the ridge
        s_ = (a + b) / 2; p = np.array(P3(s_, of + .3, front + .4)); m.box(p[0], p[1], p[2], .5 if abs(to[0]) > .5 else 3.4, 3.2, 3.4 if abs(to[0]) > .5 else .5, WHITE); c = p + np.array((np.sign(to[0]) * .29, 1.65, 0)); m.lathe(*c, [(1.25, 0), (1.25, .06), (.01, .06)], 18, '#f7f2e4', .35, axis=to); m.rod(c + np.array((np.sign(to[0]) * .1, 0, 0)), c + np.array((np.sign(to[0]) * .1, .85, 0)), .05, .05, 4, '#1c1c1e'); m.rod(c + np.array((np.sign(to[0]) * .1, 0, 0)), c + np.array((np.sign(to[0]) * .1, .2, -.6)), .06, .06, 4, '#1c1c1e')
        return m
    return f
thing('vd_roof0', reach=1800)(canopy((HOME[0] + 1, HOME[1] - 1), 1, 11)); thing('vd_roof1', reach=1800)(canopy((BACK[0] + 1, BACK[1] - 1), 2, 11))


@thing('vd_mast', reach=2600)
def mast(far):      # a floodlight mast, its bank of lamps lit
    m = K(740); m.lattice((0, -.5, 0), (0, 40, 0), (3.2, 1.2), 7 if far else 13, '#5d6a6c', .13); m.box(0, 40, 0, 7.4, .3, 1.6, STEEL)
    for i in range(5):
        for j in range(4): x, y = -2.9 + i * 1.45, 40.7 + j * 1.3; m.box(x, y, 0, 1.25, 1.1, .5, '#39424a'); m.F(x - .52, x + .52, y + .1, y + 1.0, -.27, '#fff6e0', 1)
    return m


@thing('vd_board', reach=900)
def board(far):      # the great board over the bend: the last lap
    m = K(741); [m.lattice((x, 0, .6), (x, 7.2, .6), (1.2, .9), 4, '#5d6a6c', .09) for x in (-7, 7)]; m.box(0, 7.0, .3, 18.6, 6.4, .7, '#1e2a3a'); m.box(0, 6.7, .3, 19.2, .3, 1.0, WHITE); m.box(0, 13.4, .3, 19.2, .3, 1.0, WHITE)
    m.word('ROUBAIX', 0, 10.3, -.08, 1.95, '#ffd46a', glow=.95, bold=.17); m.word('ALLEZ ALLEZ', 0, 7.75, -.08, 1.6, WHITE, glow=.75, bold=.17)
    return m


def seats():
    """everyone's place: [x, y, z, heading of his front (three's yaw), how near the rail 0–1] (own metres)"""
    R = np.random.default_rng(1896); out = []
    for i in range(23):
        s_ = 0.
        while s_ < LAP:
            n, r, d = tiers(s_)
            if i < n:
                o = O2 + (i + .52) * d; step = .60 * RB / (RB + o) if not (s_ < LS or LS + math.pi * RB < s_ < 2 * LS + math.pi * RB) else .60
                if R.random() < (.97 if i < 9 else .93) and cutd(s_, o) > HALF + .75 and min(abs(s_ - e) for e in EDGES) > .45 and not (s_ % 38. < 1.1 and i > 0):      # (a stair up through the crowd every 38 m)
                    p = track(s_ + R.uniform(-.10, .10), o + R.uniform(-.14, .14))[0]; q = track(s_ + R.uniform(-6, 6), 0)[0] - p; out.append((p[0], bank(s_) + .45 + (i + 1) * r, -p[1], math.atan2(q[0], -q[1]), i / n))
                s_ += step * R.uniform(.92, 1.12)
            else: s_ += 1.
    return np.array(out)


def flags():
    """[x, y, z, pole, cloth, paint, swung]: poles round the rim, and great flags swung in the crowd"""
    R = np.random.default_rng(77); out = []
    for i, s_ in enumerate(np.arange(5, LAP, 13.5)):
        n, r, d = tiers(s_); o = O2 + n * d + .25
        if cutd(s_, o) < HALF + 3 or HOME[0] - 3 < s_ < HOME[1] + 3 or BACK[0] - 3 < s_ < BACK[1] + 3: continue
        p = track(s_, o)[0]; out.append([round(p[0], 2), round(bank(s_) + .45 + n * r + 1.2, 2), round(-p[1], 2), 6.2, 2.7, i % 5, 0])
    for i in range(110):
        s_ = R.uniform(0, LAP); n, r, d = tiers(s_); k = int(R.integers(0, n)); o = O2 + (k + .5) * d
        if cutd(s_, o) < HALF + 1.5: continue
        roof = HOME[0] < s_ < HOME[1] or BACK[0] < s_ < BACK[1]; p = track(s_, o)[0]; out.append([round(p[0], 2), round(bank(s_) + .45 + (k + 1) * r + 1.3, 2), round(-p[1], 2), 1.9 if roof else 3.0, 1.2 if roof else 1.75, int(R.choice([0, 0, 0, 1, 2, 3, 4])), 1])
    return out

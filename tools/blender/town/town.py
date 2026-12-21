"""Old-town houses with real depth, and what stands in an old street. [finish pilot, 19 Dec 2026]
(owner's target picture: arches, deep doors and windows with stone surrounds, open shutters, balconies, eaves, pipes, cables, junction boxes, stairs, wall lamps, ivy)

    python3.11 tools/blender/town/town.py [name …]        → models/town/town-it.json, town-things.json (what stands in any old street)

Axes: Blender's. A house's front is the plane y = 0 looking +Y, its foot at z 0 (walls run 1.6 m below), the middle of the front at x 0; written out as three's (x, z, −y).
Each corner: position, normal, colour with baked shade (a ray count over the house and the pavement), and four numbers: glow · what paint it takes (0 its own, 1 the wall's, 2 the shutters', 3 the cloth's) ·
gloss (1: glass) · which surface of town-surfaces.webp. Three levels, each built for itself (l 0, 1, 2). Drawn by js/world/toolbox/city/old-town.js.
"""
import base64, json, math, os, random, struct, sys, time
import bpy   # noqa: F401
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PL, BR, BL, GR, WD, TI, SL, IR, AD, IN, HO, ZN = range(12)      # the surfaces
rgb = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4))
STONE, STONE2, IRON, GLASS, ZINC, OAK, DARK, TILE = '#8f8a80', '#7b776f', '#1c1e20', '#1b2126', '#59605f', '#5a3a26', '#141210', '#a5694a'
Z = Vector((0, 0, 1))


class M:
    def __init__(s, l, seed=1): s.l, s.f, s.r, s.lamps = l, [], random.Random(seed), []
    def face(s, pts, n, col, mat=IR, paint=0, gloss=0, glow=0, ao=1, smooth=None):
        p = [Vector(q) for q in pts]; N = Vector()
        for i in range(1, len(p) - 1): N += (p[i] - p[0]).cross(p[i + 1] - p[0])
        if N.length < 1e-8: return
        sm = list(smooth) if smooth else None
        if N.dot(Vector(n)) < 0: p.reverse(); N = -N; sm and sm.reverse()
        s.f.append((p, N.normalized(), rgb(col) if isinstance(col, str) else col, mat, paint, gloss, glow, ao, sm))
    def box(s, x0, x1, y0, y1, z0, z1, col, mat=IR, skip='', **k):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        for c, q, n in (('f', [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)), ('b', [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)), ('l', [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)),
                        ('r', [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)), ('t', [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)), ('u', [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1))):
            if c not in skip: s.face(q, n, col, mat, **k)
    def bar(s, a, b, r, col, n=6, r1=None, mat=IR, caps=False, **k):
        a, b = Vector(a), Vector(b); d = (b - a)
        if d.length < 1e-5: return
        d.normalize(); u = d.cross(Z if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); v = d.cross(u); r1 = r if r1 is None else r1; P = [u * math.cos(math.tau * i / n) + v * math.sin(math.tau * i / n) for i in range(n)]
        for i in range(n): p, q = P[i], P[(i + 1) % n]; s.face([a + p * r, a + q * r, b + q * r1, b + p * r1], p + q, col, mat, smooth=[p, q, q, p], **k)
        if caps: s.face([b + p * r1 for p in P], d, col, mat, **k); s.face([a + p * r for p in P], -d, col, mat, **k)
    def line(s, pts, r, col, n=5, **k): [s.bar(a, b, r, col, n, **k) for a, b in zip(pts, pts[1:])]
    def ball(s, c, r, col, sq=1, n=7, m=4, **k):
        D = lambda i, j: Vector((math.cos(math.tau * i / n) * math.cos(math.pi * (j / m - .5)), math.sin(math.tau * i / n) * math.cos(math.pi * (j / m - .5)), math.sin(math.pi * (j / m - .5)))); P = lambda d: Vector(c) + Vector((d.x * r, d.y * r, d.z * r * sq))
        for i in range(n):
            for j in range(m):
                q = [D(i, j), D(i + 1, j), D(i + 1, j + 1), D(i, j + 1)]; q = q[1:] if j == 0 else q[:3] if j == m - 1 else q; s.face([P(d) for d in q], sum(q, Vector()), col, smooth=q, **k)
    def leaves(s, n, at, cols, size=.16, out=(0, 1, .25), spread=.9):
        """n leaf clusters, each two crossed-ish quads turned about `out`; at(r) → a place"""
        n = int(n * (1, .4, .12)[s.l]); size *= (1, 1.5, 2.6)[s.l]; R = s.r; o = Vector(out)
        for _ in range(n):
            c = Vector(at(R)); d = (o + Vector((R.gauss(0, spread), R.gauss(0, spread * .5), R.gauss(0, spread)))).normalized(); u = d.cross(Vector((R.random() - .5, R.random() - .5, R.random() - .5))).normalized(); v = d.cross(u); a, b = size * R.uniform(.6, 1.1), size * R.uniform(.35, .7); h = rgb(R.choice(cols)); g = R.uniform(.72, 1.2); N = (o.normalized() * .6 + d * .6).normalized()
            s.face([c - u * a, c - v * b + d * .02, c + u * a, c + v * b + d * .02], d, tuple(min(1, x * g) for x in h), IR, ao=R.uniform(.55, 1), smooth=[N] * 4)


def arc(w, rise, n): return [(-w / 2 + w * i / n, rise * math.sqrt(max(0, 1 - (2 * i / n - 1) ** 2)) if rise >= w / 2 - .01 else (lambda R, x: math.sqrt(max(0, R * R - x * x)) - (R - rise))((w * w / 4 + rise * rise) / (2 * rise), -w / 2 + w * i / n)) for i in range(n + 1)]
def pointed(w, rise, n):
    R = (w * w / 4 + rise * rise) / w; P = []
    for i in range(n + 1): x = -w / 2 + w * i / n; P.append((x, math.sqrt(max(0, R * R - (abs(x) + R - w / 2) ** 2))))
    return P


class O:
    """an opening: middle x, foot z, width, height to the crown; rise: how much of it is the arch; kind 'r' straight, 'a' round or segment, 'p' pointed"""
    def __init__(s, x, z, w, h, rise=0, kind=None, d=.22, **k): s.x, s.z, s.w, s.h, s.rise, s.d, s.k = x, z, w, h, rise, d, k; s.kind = kind or ('a' if rise else 'r'); s.x0, s.x1, s.z1 = x - w / 2, x + w / 2, z + h
    def top(s, n): return [(s.x + x, s.z1 - s.rise + y) for x, y in (pointed if s.kind == 'p' else arc)(s.w, s.rise, n)] if s.rise else [(s.x0, s.z1), (s.x1, s.z1)]


def wall(m, x0, x1, z0, z1, y, ops, col, mat, paint, step=1.3, reveal=None, splits=()):
    """a front with its openings cut in, their sides going back into the wall"""
    U = {x0, x1}; V = {z0, z1, *[z for z in splits if z0 < z < z1]}
    for o in ops: U |= {o.x0, o.x1}; V |= {o.z, o.z1}
    def fine(S):
        S = sorted(v for v in S); out = [S[0]]
        for v in S[1:]:
            if v - out[-1] < 1e-4: continue
            n = max(1, math.ceil((v - out[-1]) / (step if m.l == 0 else 99))); a = out[-1]; out += [a + (v - a) * i / n for i in range(1, n + 1)]
        return out
    U, V = fine(U), fine(V)
    for a, b in zip(U, U[1:]):
        for c, d in zip(V, V[1:]):
            if not any(o.x0 - 1e-4 < (a + b) / 2 < o.x1 + 1e-4 and o.z < (c + d) / 2 < o.z1 for o in ops): m.face([(a, y, c), (b, y, c), (b, y, d), (a, y, d)], (0, 1, 0), col, mat, paint)
    n = (12, 6, 4)[m.l]
    for o in ops:
        T = o.top(n)
        if o.rise:
            for (a, p), (b, q) in zip(T, T[1:]): m.face([(a, y, p), (b, y, q), (b, y, o.z1), (a, y, o.z1)], (0, 1, 0), col, mat, paint)
        rc, rm, rp = reveal or (col, mat, paint)
        if m.l < 2 or o.d > .5:
            for x, s in ((o.x0, 1), (o.x1, -1)): zt = T[0][1]; m.face([(x, y, o.z), (x, y - o.d, o.z), (x, y - o.d, zt), (x, y, zt)], (s, 0, 0), rc, rm, rp)
            for (a, p), (b, q) in zip(T, T[1:]): m.face([(a, y, p), (b, y, q), (b, y - o.d, q), (a, y - o.d, p)], Vector((o.x - (a + b) / 2, 0, (o.z1 - o.rise) - (p + q) / 2)) if o.rise else (0, 0, -1), rc, rm, rp)
            m.face([(o.x0, y, o.z), (o.x1, y, o.z), (o.x1, y - o.d, o.z), (o.x0, y - o.d, o.z)], (0, 0, 1), STONE2 if o.d < .5 else '#6f6a62', GR if o.d < .5 else SL)


def surround(m, o, y, b=.15, p=.05, col=STONE, sill=True, key=False, foot=False):
    """a cut-stone frame round an opening"""
    if m.l == 2: p = .02
    n = (12, 6, 4)[m.l]; T = o.top(n); zt = T[0][1]
    for x, s in ((o.x0, -1), (o.x1, 1)):
        m.box(x, x + s * b, y - .04, y + p, o.z, zt, col, GR, skip='bu' + ('' if not o.rise else 't'))
        if foot and m.l < 2: m.box(x - s * .01, x + s * (b + .04), y - .04, y + p + .04, o.z, o.z + .42, col, GR, skip='bu')
    if o.rise:
        c = (o.x, o.z1 - o.rise); r = lambda q: Vector((q[0] - c[0], 0, q[1] - c[1])).normalized(); O_ = [(a + r((a, z)).x * b, z + r((a, z)).z * b) for a, z in T]; O_[0] = (T[0][0] - b, zt); O_[-1] = (T[-1][0] + b, zt)
        for i in range(len(T) - 1):
            a, b_, e, f = T[i], T[i + 1], O_[i + 1], O_[i]; m.face([(a[0], y + p, a[1]), (b_[0], y + p, b_[1]), (e[0], y + p, e[1]), (f[0], y + p, f[1])], (0, 1, 0), col, GR)
            if m.l < 2: m.face([(f[0], y + p, f[1]), (e[0], y + p, e[1]), (e[0], y - .02, e[1]), (f[0], y - .02, f[1])], r(((e[0] + f[0]) / 2, (e[1] + f[1]) / 2)), col, GR); m.face([(a[0], y + p, a[1]), (b_[0], y + p, b_[1]), (b_[0], y - .02, b_[1]), (a[0], y - .02, a[1])], -r(((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2)), col, GR)
        if key and m.l < 2: m.box(o.x - .11, o.x + .11, y, y + p + .05, o.z1 - .03, o.z1 + b + .08, col, GR, skip='b')
    else: m.box(o.x0 - b - (.03 if m.l < 2 else 0), o.x1 + b + (.03 if m.l < 2 else 0), y - .04, y + p + .02, o.z1, o.z1 + b * 1.1, col, GR, skip='b')
    if sill: m.box(o.x0 - b - .05, o.x1 + b + .05, y - .04, y + p + .09, o.z - .09, o.z, col, GR, skip='b')


def glazing(m, o, y, frame='#cfc8b8', bars=2, leaf=2, lit=.0, curtain=True, deep=None):
    """a window's timber and its panes, at the back of its reveal"""
    d = y - (deep or o.d) + .02; n = (12, 6, 4)[m.l]; T = o.top(n); zt = T[0][1]; poly = [(o.x0, d, o.z), (o.x1, d, o.z)] + [(a, d, z) for a, z in reversed(T)]; cen = Vector((o.x, d, zt))
    m.face([(o.x0, d, o.z), (o.x1, d, o.z), (o.x1, d, zt), (o.x0, d, zt)], (0, 1, 0), GLASS, IR, 0, 1, lit)
    if o.rise: [m.face([cen, (a, d, p), (b, d, q)], (0, 1, 0), GLASS, IR, 0, 1, lit) for (a, p), (b, q) in zip(T, T[1:])]
    if m.l == 2: return
    f = .055; F = d + .045
    for x in (o.x0, o.x1 - f): m.box(x, x + f, d, F, o.z, zt, frame, WD, skip='bu')
    m.box(o.x0, o.x1, d, F, o.z, o.z + f * 1.3, frame, WD, skip='blr'); m.box(o.x0, o.x1, d, F, zt - f, zt, frame, WD, skip='blr')
    for i in range(1, leaf): x = o.x0 + o.w * i / leaf; m.box(x - f * .75, x + f * .75, d, F + .012, o.z, zt, frame, WD, skip='but')
    for i in range(1, bars + 1): z = o.z + (zt - o.z) * i / (bars + 1); m.box(o.x0, o.x1, d, d + .025, z - .013, z + .013, frame, WD, skip='blr' if m.l == 0 else 'blrtu')
    if o.rise: m.bar((o.x, d + .01, zt), (o.x, d + .01, o.z1), .02, frame, 4)
    if curtain and m.l == 0 and m.r.random() < .6:
        w = o.w * m.r.uniform(.16, .4)
        for x, s in ((o.x0 + f, 1), (o.x1 - f, -1)): m.face([(x, d + .004, o.z + .08), (x + s * w * .7, d + .004, o.z + .08), (x + s * w, d + .004, zt - f), (x, d + .004, zt - f)], (0, 1, 0), '#8d887c', IR, 0, .55, lit * .13, ao=.8)


def shutters(m, o, y, how=None, louvre=True, b=.15):
    """two leaves hinged at the opening's sides: open flat, half open or shut"""
    R = m.r
    if how is None: how = R.choice(('flat', 'flat', 'flat', 'half', 'shut', 'mix'))
    if o.rise and how != 'shut': h = o.h - o.rise * .35
    else: h = o.h
    for s in (-1, 1):
        k = R.choice(('flat', 'half', 'shut')) if how == 'mix' else how; A = {'flat': R.uniform(3, 9), 'half': R.uniform(30, 75), 'shut': 178}[k] * math.pi / 180; w = o.w / 2 - .01; hx = o.x + s * (o.w / 2 + (b * .2 if k != 'shut' else 0)); hy = y + (.075 if k != 'shut' else .005); ux, uy = s * math.cos(A), math.sin(A); P = lambda u, t, z: (hx + ux * u - uy * s * t * s, hy + uy * u + (ux * s) * t, z)
        n = Vector((-uy * s, ux * s, 0)); n = n if n.y >= 0 or k == 'half' else -n; T = .035
        def slab(u0, u1, z0, z1, t0, t1, mat=WD, ends=True):
            c = [P(u0, t0, z0), P(u1, t0, z0), P(u1, t1, z0), P(u0, t1, z0)]; d = [P(u0, t0, z1), P(u1, t0, z1), P(u1, t1, z1), P(u0, t1, z1)]; N = Vector(P(0, 1, 0)) - Vector(P(0, 0, 0)); U_ = Vector((ux, uy, 0))
            m.face([c[3], c[2], d[2], d[3]], N, '#ffffff', mat, 2); m.face([c[0], c[1], d[1], d[0]], -N, '#ffffff', mat, 2)
            if ends: m.face([c[0], c[3], d[3], d[0]], -U_, '#ffffff', mat, 2); m.face([c[1], c[2], d[2], d[1]], U_, '#ffffff', mat, 2); m.l == 0 and (m.face(d, Z, '#ffffff', mat, 2), m.face(c, -Z, '#ffffff', mat, 2))
        z0, z1 = o.z + .01, o.z + h - .01
        if m.l == 0 and louvre:
            e = .07
            slab(0, e, z0, z1, 0, T); slab(w - e, w, z0, z1, 0, T); slab(e, w - e, z0, z0 + e, 0, T, ends=False); slab(e, w - e, z1 - e, z1, 0, T, ends=False); zm = (z0 + z1) / 2; slab(e, w - e, zm - e * .5, zm + e * .5, 0, T, ends=False)
            for a, c in ((z0 + e, zm - e * .5), (zm + e * .5, z1 - e)):
                q = max(2, round((c - a) / .085))
                for i in range(q): za = a + (c - a) * i / q; zb = za + (c - a) / q * 1.15; m.face([P(e, .032, za), P(w - e, .032, za), P(w - e, .006, zb), P(e, .006, zb)], Vector(P(0, 1, .5)) - Vector(P(0, 0, 0)), '#ffffff', IR, 2); m.face([P(e, .028, za), P(w - e, .028, za), P(w - e, .002, zb), P(e, .002, zb)], Vector(P(0, -1, -.5)) - Vector(P(0, 0, 0)), '#ffffff', IR, 2)
        else: slab(0, w, z0, z1, 0, T, ends=m.l < 2)


def window(m, o, y, sh=True, lit=None, sur=STONE, louvre=True, how=None, box=False, frame='#cfc8b8', b=.14):
    lit = (.85 if m.r.random() < .16 else 0) if lit is None else lit; surround(m, o, y, b, col=sur); glazing(m, o, y, frame, lit=lit)
    if sh: shutters(m, o, y, how, louvre, b)
    if box and m.l < 2: flowerbox(m, o.x, y + .2, o.z + .02, o.w)


def flowerbox(m, x, y, z, w, cols=('#b53a3a', '#c9575f', '#d98aa0')):
    m.box(x - w / 2, x + w / 2, y - .11, y + .11, z, z + .17, '#7c5440', GR, skip='u'); m.leaves(34 * w, lambda R: (x + R.uniform(-w / 2, w / 2), y + R.uniform(-.1, .16), z + .17 + R.uniform(-.14, .16)), ('#4f6a38', '#3f5a30', '#66803f', *cols), .085, (0, 1, .6))


def door(m, o, y, col=OAK, studs=False, glass=False, paint=0):
    """a panelled door of two leaves (or one), in its arch if it has one"""
    d = y - o.d + .03; n = (12, 6, 4)[m.l]; T = o.top(n); zt = T[0][1]; c = Vector((o.x, d, zt))
    m.face([(o.x0, d, o.z), (o.x1, d, o.z), (o.x1, d, zt), (o.x0, d, zt)], (0, 1, 0), col, WD, paint, .15)
    if o.rise:
        for (a, p), (b, q) in zip(T, T[1:]): m.face([c, (a, d, p), (b, d, q)], (0, 1, 0), GLASS if glass else col, IR if glass else WD, 0 if glass else paint, 1 if glass else .15, .5 if glass else 0)
    if m.l == 2: return
    two = o.w > 1.15; L = [(o.x0, o.x), (o.x, o.x1)] if two else [(o.x0, o.x1)]; k = .07
    if o.rise: m.box(o.x0, o.x1, d, d + .06, zt - .05, zt + .05, col, WD, skip='blr', paint=paint)
    for a, b in L:
        rows = 4 if m.l == 0 else 2; H = (zt - o.z - .12)
        for i in range(rows):
            z0, z1 = o.z + .12 + H * i / rows + .05, o.z + .12 + H * (i + 1) / rows - .05; x0, x1 = a + k, b - k
            if glass and i >= 1: m.face([(x0, d + .004, z0), (x1, d + .004, z0), (x1, d + .004, z1), (x0, d + .004, z1)], (0, 1, 0), GLASS, IR, 0, 1, .55); continue
            t = .028; e = .035; m.face([(x0 + e, d + t, z0 + e), (x1 - e, d + t, z0 + e), (x1 - e, d + t, z1 - e), (x0 + e, d + t, z1 - e)], (0, 1, 0), col, WD, paint, .15)
            for q, nn in (([(x0, z0), (x1, z0), (x1 - e, z0 + e), (x0 + e, z0 + e)], (0, .6, -1)), ([(x0, z1), (x1, z1), (x1 - e, z1 - e), (x0 + e, z1 - e)], (0, .6, 1)), ([(x0, z0), (x0, z1), (x0 + e, z1 - e), (x0 + e, z0 + e)], (-1, .6, 0)), ([(x1, z0), (x1, z1), (x1 - e, z1 - e), (x1 - e, z0 + e)], (1, .6, 0))): m.face([(x, d + (0 if j < 2 else t), z) for j, (x, z) in enumerate(q)], nn, col, WD, paint, .15)
            if studs and m.l == 0: [m.ball((x, d + t, z), .018, '#2a2623', 1, 5, 2) for x in (x0 + e * 2, x1 - e * 2) for z in (z0 + e * 2, z1 - e * 2)]
    m.box(o.x - .016, o.x + .016, d, d + .04, o.z, zt, col, WD, skip='but', paint=paint) if two else None; hx = o.x + .09 if two else o.x1 - .12; m.ball((hx, d + .06, o.z + 1.05), .032, '#a5843f', 1, 6, 3, gloss=.6)


def balcony(m, x, z, w, y, dp=.85, plants=True):
    m.box(x - w / 2, x + w / 2, y, y + dp, z - .13, z, STONE, GR, skip='b'); 
    if m.l < 2:
        for bx in (x - w / 2 + .16, x + w / 2 - .16): m.face([(bx - .07, y, z - .13), (bx - .07, y + dp * .75, z - .13), (bx - .07, y, z - .6)], (-1, 0, 0), STONE, GR); m.face([(bx + .07, y, z - .13), (bx + .07, y + dp * .75, z - .13), (bx + .07, y, z - .6)], (1, 0, 0), STONE, GR); m.face([(bx - .07, y + dp * .75, z - .13), (bx + .07, y + dp * .75, z - .13), (bx + .07, y, z - .6), (bx - .07, y, z - .6)], (0, 1, -1), STONE, GR)
    e, h = dp - .05, 1.0; C = [(x - w / 2 + .05, y), (x - w / 2 + .05, y + e), (x + w / 2 - .05, y + e), (x + w / 2 - .05, y)]
    for (a, c), (b, d) in zip(C, C[1:]):
        m.bar((a, c, z + h), (b, d, z + h), .024, IRON, 5 if m.l == 0 else 4); m.bar((a, c, z + .1), (b, d, z + .1), .014, IRON, 4); n = max(2, round(math.hypot(b - a, d - c) / (.115 if m.l == 0 else .23)))
        if m.l == 2: continue
        for i in range(n + 1): t = i / n; px, py = a + (b - a) * t, c + (d - c) * t; m.bar((px, py, z), (px, py, z + h), .0095 if m.l == 0 else .014, IRON, 4 if m.l == 0 else 3)
    if plants and m.l < 2: flowerbox(m, x, y + dp + .06, z + .55, w * .55)


def eaves(m, W, H, D, out=.75, pitch=.32, raft=.5, gutter=True, col=TILE):
    """a low tiled roof falling to the street, its rafters and boards seen from below, half-round tiles at its edge"""
    x0, x1 = -W / 2 - .02, W / 2 + .02; P = lambda y, t=0: H + .1 + (out - y) * pitch + t; mid = -D / 2; m.face([(x0, out, P(out)), (x1, out, P(out)), (x1, mid, P(mid)), (x0, mid, P(mid))], (0, pitch, 1), '#ffffff' if 0 else col, TI)
    m.face([(x0, -D - .3, P(out) + .1), (x1, -D - .3, P(out) + .1), (x1, mid, P(mid)), (x0, mid, P(mid))], (0, -pitch, 1), col, TI); m.face([(x0, out, P(out) - .06), (x1, out, P(out) - .06), (x1, -.02, P(0) - .06), (x0, -.02, P(0) - .06)], (0, 0, -1), '#7a5a44', WD)
    zb = P(mid) + (P(out) + .1 - P(mid)) * (D / 2) / (D / 2 + .3)
    for x, s in ((x0, -1), (x1, 1)): m.face([(x, 0, H - .02), (x, -D, H - .02), (x, -D, zb), (x, mid, P(mid)), (x, 0, P(0))], (s, 0, 0), '#ffffff', PL, 1); m.face([(x, out, P(out) - .06), (x, out, P(out) + .03), (x, 0, P(0) + .03), (x, 0, P(0) - .06)], (s, 0, 0), '#6b4a36', WD)
    # [route QC, 20 Dec 2026] the roof sits 0.3 m over the walls' top: close the band between (front, under the eave's boards; back, under the slope),
    # and give the back's overhang its underside. Before, a slot ran the whole width at both, and from the road the roof looked lifted off the house
    # (Chicamocha: Pescadero, Aratoca), with the sky through it from a road above; the gables now reach the back slope too
    m.face([(x0, 0, H - .02), (x1, 0, H - .02), (x1, 0, P(0) - .05), (x0, 0, P(0) - .05)], (0, 1, 0), '#ffffff', PL, 1)
    m.face([(x0, -D, H - .02), (x1, -D, H - .02), (x1, -D, zb), (x0, -D, zb)], (0, -1, 0), '#ffffff', PL, 1)
    m.face([(x0, -D, zb - .01), (x1, -D, zb - .01), (x1, -D - .3, P(out) + .09), (x0, -D - .3, P(out) + .09)], (0, 0, -1), '#7a5a44', WD)
    if m.l == 2: m.box(x0, x1, out - .03, out, P(out) - .08, P(out) + .03, '#6b4a36', WD, skip='b'); return
    n = round(W / raft)
    for i in range(n + 1 if m.l == 0 else 0):
        x = x0 + .06 + (W - .08) * i / n
        for a, b, nn in (((x - .05, x - .05), None, (-1, 0, 0)), ((x + .05, x + .05), None, (1, 0, 0))): m.face([(a[0], 0, P(0) - .19), (a[0], out - .08, P(out) - .16), (a[0], out - .08, P(out) - .06), (a[0], 0, P(0) - .06)], nn, '#5f4330', WD)
        m.face([(x - .05, 0, P(0) - .19), (x + .05, 0, P(0) - .19), (x + .05, out - .08, P(out) - .16), (x - .05, out - .08, P(out) - .16)], (0, 0, -1), '#5f4330', WD); m.face([(x - .05, out - .08, P(out) - .16), (x + .05, out - .08, P(out) - .16), (x + .05, out - .08, P(out) - .06), (x - .05, out - .08, P(out) - .06)], (0, 1, 0), '#5f4330', WD)
    k = round(W / .2); R = m.r
    for i in range(k if m.l == 0 else 0):     # the edge tiles
        x = x0 + (i + .5) * (x1 - x0) / k; g = R.uniform(.8, 1.15); c = tuple(min(1, v * g) for v in rgb(col)); o = out + R.uniform(.02, .07); q = [(x - .085 * math.cos(math.pi * j / 4), .085 * math.sin(math.pi * j / 4)) for j in range(5)]
        for (a, p), (b, r) in zip(q, q[1:]): m.face([(a, o, P(o) + p - .005), (b, o, P(o) + r - .005), (b, o - .42, P(o - .42) + r), (a, o - .42, P(o - .42) + p)], (a + b - 2 * x, 0, p + r), c, GR)
        m.face([(a, o, P(o) + p - .005) for a, p in q], (0, 1, 0), tuple(v * .32 for v in c), GR)
    if gutter:
        q = [(math.cos(math.pi * (1 + j / 4)) * .075, math.sin(math.pi * (1 + j / 4)) * .075) for j in range(5)] if m.l == 0 else [(-.075, 0), (0, -.075), (.075, 0)]
        for (a, p), (b, r) in zip(q, q[1:]): m.face([(x0, out + .07 + a, P(out) - .03 + p), (x1, out + .07 + a, P(out) - .03 + p), (x1, out + .07 + b, P(out) - .03 + r), (x0, out + .07 + b, P(out) - .03 + r)], (0, a + b, p + r), ZINC, gloss=.35)


def chimney(m, x, y, z, h=1.3): m.box(x - .32, x + .32, y - .28, y + .28, z - 1.2, z + h, '#ffffff', PL, skip='u', paint=1); m.box(x - .4, x + .4, y - .36, y + .36, z + h, z + h + .09, TILE, GR); m.l < 2 and (m.box(x - .3, x - .24, y - .26, y + .26, z + h + .09, z + h + .4, TILE, GR), m.box(x + .24, x + .3, y - .26, y + .26, z + h + .09, z + h + .4, TILE, GR), m.box(x - .42, x + .42, y - .36, y + .36, z + h + .4, z + h + .47, TILE, GR))


def downpipe(m, x, H, out=.75):
    if m.l == 2: return
    n = 8 if m.l == 0 else 5; m.line([(x, out + .07, H + .06), (x, out + .07, H - .12), (x, .1, H - .75), (x, .1, 1.9)], .048, ZINC, n, gloss=.35); m.bar((x, .1, 1.95), (x, .1, 0), .058, '#3d3a37', n, gloss=.2)
    if m.l == 0: [m.bar((x, .1, z), (x, .1, z + .035), .062, '#3a3d3e', n) or m.box(x - .012, x + .012, 0, .06, z, z + .03, '#3a3d3e') for z in [2.2 + i * 2.3 for i in range(int((H - 3) / 2.3) + 1)]]


def cables(m, W, z, box=None, drop=None):
    """the wires that run along every old front, pinned here and there, and the grey box they come from"""
    if m.l: return
    R = m.r
    for k in range(3):
        n = 5; q = [(-W / 2 + W * i / n, .035 + .012 * k, z + .05 * k + R.uniform(-.03, .03)) for i in range(n + 1)]; P = []
        for a, b in zip(q, q[1:]): P += [a, ((a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2 - .055)]
        m.line(P + [q[-1]], .009, '#1a1a1b', 3)
    if box is not None:
        m.box(box - .16, box + .16, 0, .13, z - .62, z - .18, '#6d706c', gloss=.1, skip='b'); m.box(box - .13, box + .13, .13, .138, z - .59, z - .21, '#7a7d78'); m.line([(box - .06, .04, z - .18), (box - .06, .04, z)], .012, '#1a1a1b', 4); m.line([(box + .05, .04, z - .62), (box + .05, .04, .25)], .016, '#4a4c4b', 5)
    if drop is not None: m.line([(drop, .03, z), (drop + .03, .03, z - 1.2), (drop, .03, z + 3.4)], .009, '#1a1a1b', 3); m.line([(drop, .03, z), (drop, .03, z + 5.2)], .009, '#1a1a1b', 3)


def lamp(m, x, z, r=.72):
    """a street lantern on a curled iron arm"""
    m.lamps.append([round(x, 2), round(r, 2), round(z, 2)])
    if m.l == 2: m.box(x - .13, x + .13, r - .13, r + .13, z - .46, z - .04, '#ffcf8a', glow=1); return
    n = 6; m.box(x - .05, x + .05, 0, .03, z - .35, z + .3, IRON); m.line([(x, .02, z + .12), (x, r * .5, z + .2), (x, r, z + .12)], .018, IRON, n); A = [(x, r * (.04 + .8 * t), z - .28 + .42 * math.sin(t * math.pi / 2)) for t in [i / 6 for i in range(7)]]; m.l == 0 and m.line(A, .012, IRON, 5); m.bar((x, r, z + .12), (x, r, z - .02), .012, IRON, 5)
    for k in range(6):
        a, b = math.tau * k / 6, math.tau * (k + 1) / 6; p = lambda t, q, h: (x + math.cos(t) * q, r + math.sin(t) * q, z + h); N = (math.cos((a + b) / 2), math.sin((a + b) / 2), -.2)
        m.face([p(a, .085, -.46), p(b, .085, -.46), p(b, .145, -.1), p(a, .145, -.1)], N, '#ffd089', glow=1, gloss=.4); m.face([p(a, .175, -.1), p(b, .175, -.1), p(b, .03, .03), p(a, .03, .03)], (N[0], N[1], 1), IRON); m.bar(p(a, .088, -.46), p(a, .15, -.1), .008, IRON, 3)
    m.bar((x, r, z - .5), (x, r, z - .45), .1, IRON, 6, caps=True); m.ball((x, r, z + .05), .03, IRON, 1, 5, 3)


def ivy(m, x0, x1, z0, z1, n=420, cols=('#4a6233', '#3d5429', '#5d7539', '#6f8444', '#7a6a3a'), y=.06):
    cx = (x0 + x1) / 2; R0 = random.Random(5); S = [(R0.uniform(x0, x1), R0.uniform(.25, 1)) for _ in range(7)]
    def at(R): c, h = R.choice(S); t = R.random() ** .75; z = z0 + (z1 - z0) * h * t; return (c + R.gauss(0, (x1 - x0) * .11 * (1.15 - t * .55)), y + abs(R.gauss(0, .07)), z)
    m.leaves(n, at, cols, .14); m.l == 0 and [m.line([(c, .03, z0), (c + .1, .03, z0 + (z1 - z0) * h * .4), (c - .05, .03, z0 + (z1 - z0) * h * .85)], .014, '#4a3c2c', 4) for c, h in S]


def awning(m, x0, x1, z, dp=1.5, drop=.55, stripes=8):
    n = stripes if m.l < 2 else 3
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; w = i % 2; c, p = ('#e9e2d0', 0) if w else ('#ffffff', 3); m.face([(a, .06, z), (b, .06, z), (b, dp, z - drop), (a, dp, z - drop)], (0, drop, dp), c, IR, p); m.face([(a, .06, z - .012), (b, .06, z - .012), (b, dp, z - drop - .012), (a, dp, z - drop - .012)], (0, -drop, -dp), tuple(v * .8 for v in rgb(c)), IR, p); m.face([(a, dp, z - drop), (b, dp, z - drop), (b, dp + .01, z - drop - .2), ((a + b) / 2, dp + .01, z - drop - .26), (a, dp + .01, z - drop - .2)], (0, 1, 0), c, IR, p); m.face([(a, dp - .005, z - drop), (b, dp - .005, z - drop), (b, dp + .005, z - drop - .2), ((a + b) / 2, dp + .005, z - drop - .26), (a, dp + .005, z - drop - .2)], (0, -1, 0), c, IR, p)
    if m.l == 0: m.bar((x0, dp, z - drop), (x1, dp, z - drop), .02, '#8a8d8c', 5); [m.line([(x, .04, z - .75), (x, dp * .55, z - drop * .9), (x, dp, z - drop)], .014, '#8a8d8c', 4) for x in (x0 + .05, x1 - .05)]


def pot(m, x, y, r=.26, h=.42, tall=.9, cols=('#4f6a38', '#5d7a42', '#3f5a30')): n = 12 if m.l == 0 else 6; m.bar((x, y, 0), (x, y, h), r * .72, '#a3603f', n, r, GR); m.bar((x, y, h), (x, y, h + .07), r * 1.1, '#a3603f', n, r * 1.1, GR); m.face([(x + math.cos(math.tau * i / n) * r, y + math.sin(math.tau * i / n) * r, h + .04) for i in range(n)], Z, '#33271d'); m.leaves(70, lambda R: (x + R.gauss(0, r * .55), y + R.gauss(0, r * .55), h + .1 + abs(R.gauss(0, tall * .4))), cols, .1, (0, .3, 1)) 


def steps(m, x, w, n=4, y=0, tread=.3, rise=.165, side=True, col=STONE2):
    """stone steps up to a door, between low side walls"""
    for i in range(n): m.box(x - w / 2, x + w / 2, y, y + tread * (n - i), -.5 if i == 0 else rise * i, rise * (i + 1), col, GR, skip='bu')
    if side:
        L = tread * n + .12; h = rise * n
        for s in (-1, 1):
            a, b = sorted((x + s * w / 2, x + s * (w / 2 + .24))); P = [(y, -.5), (y + L, -.5), (y + L, .34), (y, h + .42)]
            for X, N in ((a, -1), (b, 1)): m.face([(X, p, q) for p, q in P], (N, 0, 0), STONE, BL)
            m.face([(a, y + L, -.5), (b, y + L, -.5), (b, y + L, .34), (a, y + L, .34)], (0, 1, 0), STONE, GR); m.face([(a - .03, y + L + .03, .34), (b + .03, y + L + .03, .34), (b + .03, y, h + .42), (a - .03, y, h + .42)], (0, .4, 1), STONE, GR)
            if m.l < 2: m.face([(a - .03, y + L + .03, .26), (b + .03, y + L + .03, .26), (b + .03, y + L + .03, .34), (a - .03, y + L + .03, .34)], (0, 1, 0), STONE, GR); [m.face([(X, y + L + .03, .26), (X, y + L + .03, .34), (X, y, h + .42), (X, y, h + .34)], (N, 0, 0), STONE, GR) for X, N in ((a - .03, -1), (b + .03, 1))]


def body(m, W, H, D, ops, col='#ffffff', mat=PL, paint=1, base=None, ground=None, string=(), reveal=None):
    """front (its ground floor may be of another stuff), sides, back; a plinth"""
    g = ground[0] if ground else None; splits = [.35, 1.0, *( [g] if g else [])]
    if g: wall(m, -W / 2, W / 2, -1.6, g, 0, [o for o in ops if o.z < g], ground[1], ground[2], ground[3], reveal=reveal, splits=splits); wall(m, -W / 2, W / 2, g, H, 0, [o for o in ops if o.z >= g], col, mat, paint, reveal=reveal)
    else: wall(m, -W / 2, W / 2, -1.6, H, 0, ops, col, mat, paint, reveal=reveal, splits=splits)
    for x, s in ((-W / 2, -1), (W / 2, 1)): m.face([(x, 0, -1.6), (x, -D, -1.6), (x, -D, H), (x, 0, H)], (s, 0, 0), col, mat, paint)
    m.face([(-W / 2, -D, -1.6), (W / 2, -D, -1.6), (W / 2, -D, H), (-W / 2, -D, H)], (0, -1, 0), col, mat, paint)
    sides(m, W, H, D)
    if base:
        X = -W / 2; cuts = sorted((o.x0 - .17, o.x1 + .17) for o in ops if o.z < base)
        for a, b in cuts + [(W / 2, W / 2)]:
            if a > X + .02: m.box(X, a, 0, .05, -1.6, base, STONE, BL, skip='bu')
            X = max(X, b)
    for z in string: m.box(-W / 2, W / 2, 0, .085, z - .07, z + .07, STONE, GR, skip='blr'); m.l == 0 and m.box(-W / 2, W / 2, 0, .045, z - .13, z - .07, STONE, GR, skip='blr')


def sides(m, W, H, D):
    """a few shuttered windows on the flanks: where a lane or a square opens beside the house, no blank wall"""
    for i in range(1, int((H - 1.2) / 3.1)):
        z = 2.2 + i * 3.1
        if z + 1.6 > H - .5: break
        for y in ((-2.6, -D + 2.6) if (i + m.l * 0) % 2 else (-D * .5,)):
            for s in (-1, 1):
                x = s * W / 2; q = lambda a, b, c, d, o, col, mat, paint=0, gloss=0: m.face([(x + s * o, y + a, z + c), (x + s * o, y + b, z + c), (x + s * o, y + b, z + d), (x + s * o, y + a, z + d)], (s, 0, 0), col, mat, paint, gloss, ao=.9)
                q(-.62, .62, -.12, 1.62, .02, STONE, GR); q(-.48, .48, 0, 1.5, .025, GLASS, IR, 0, 1); q(-.48, 0, 0, 1.5, .05, '#ffffff', WD, 2) if i % 2 else None; m.l < 2 and (q(-1.06, -.5, 0, 1.5, .05, '#ffffff', WD, 2), q(.5, 1.06, 0, 1.5, .05, '#ffffff', WD, 2), m.box(x, x + s * .14, y - .7, y + .7, z - .16, z - .08, STONE, GR))


def recess(m, o, W, col='#ffffff', mat=PL, paint=1):
    """what is behind an open arch: back wall, with whatever is set on it"""
    y = -o.d; m.face([(o.x0, y, o.z), (o.x1, y, o.z), (o.x1, y, o.z1), (o.x0, y, o.z1)], (0, 1, 0), col, mat, paint, ao=.75)


H_ = {}
META = {}
def house(W, H, floors, **meta): return lambda f: (META.__setitem__(f.__name__, meta), H_.setdefault(f.__name__, (f, W, H, floors))) and f      # meta: rare (0–1), things [[asset, u, out, turn]]


def rows(xs, z, w, h, **k): return [O(x, z, w, h, **k) for x in xs]


@house(9.6, 13.4, 4)
def arcata(m):
    W, H, D = 9.6, 13.4, 10; A = [O(x, 0, 3.1, 3.75, 1.55, d=2.4) for x in (-2.35, 2.35)]; F = rows((-3.1, 0, 3.1), 5.1, 1.05, 1.75) + rows((-3.1, 3.1), 8.15, 1.0, 1.6) + rows((-3.1, 0, 3.1), 11.0, .95, 1.25); B = O(0, 7.75, 1.05, 2.3, d=.22)
    body(m, W, H, D, A + F + [B], string=(4.55,), ground=(4.4, '#b7b0a2', BL, 0))
    for o in A: recess(m, o, W); surround(m, o, 0, .34, .07, STONE2, sill=False, key=True, foot=True)
    d1 = O(-2.35, 0, 1.3, 2.9, .65, d=.12); door(m, d1, -2.4 + .16, OAK); surround(m, d1, -2.4 + .02, .16, .05, sill=False)
    w1 = O(2.35, .9, 1.7, 1.7); surround(m, w1, -2.38, .14); glazing(m, O(2.35, .9, 1.7, 1.7, d=.02), -2.36, '#4d3626', 2, 3, lit=.8)
    for o in F: window(m, o, 0)
    surround(m, B, 0, sill=False); glazing(m, B, 0, lit=.85); shutters(m, B, 0, 'flat'); balcony(m, 0, 7.72, 2.5, 0); eaves(m, W, H, D); downpipe(m, -W / 2 + .22, H); cables(m, W, 4.85, 1.0); lamp(m, -4.45, 3.9); lamp(m, 2.35, 3.2, -1.4) if m.l == 0 else None; chimney(m, 2.2, -3.2, H + 1.2)
    if m.l < 2: m.box(1.35, 3.35, -2.2, -1.8, .42, .48, '#6b4a33', WD); [m.box(x - .05, x + .05, -2.15, -1.85, 0, .42, IRON) for x in (1.6, 3.1)]; pot(m, -3.6, -.35)


@house(8.2, 13.0, 4)
def portale(m):
    W, H, D = 8.2, 13.0, 10; d = O(-.6, .66, 1.7, 3.35, .85, d=.42); F = rows((-3.0, 2.6), 5.2, 1.1, 1.8) + [O(-.2, 5.2, 1.1, 1.8)] + rows((-3.0, -.2, 2.6), 8.4, 1.05, 1.65) + rows((-3.0, -.2, 2.6), 11.15, .85, .95); G = [O(2.35, 1.35, .95, 1.15), O(-3.05, 1.5, .8, .9)]
    body(m, W, H, D, [d] + F + G, base=.75, string=(4.72,)); surround(m, d, 0, .3, .1, STONE, sill=False, key=True, foot=True); door(m, d, 0, '#6b2f1c', True); steps(m, -.6, 2.5)
    m.l < 2 and m.box(-1.9, .7, 0, .42, 4.22, 4.36, STONE, GR, skip='b')
    for o in F: window(m, o, 0, box=o.z < 6 and o.x < -1)
    for o in G:
        surround(m, o, 0); glazing(m, o, 0, bars=1)
        if m.l < 2: [m.bar((o.x0 + o.w * i / 5, .03, o.z), (o.x0 + o.w * i / 5, .03, o.z1), .012, IRON, 4) for i in range(1, 5)]; [m.bar((o.x0, .03, o.z + o.h * q), (o.x1, .03, o.z + o.h * q), .012, IRON, 4) for q in (.3, .7)]
    eaves(m, W, H, D); downpipe(m, W / 2 - .2, H); cables(m, W, 4.45, 3.3, -1.9); lamp(m, 1.15, 3.75); chimney(m, -2, -3.4, H + 1.2); m.l == 0 and (m.box(.75, .98, 0, .03, 1.75, 1.95, '#e4e2d8', gloss=.3), pot(m, 1.6, .4, .22, .36))


@house(5.8, 19.5, 6)
def torre(m):
    W, H, D = 5.8, 19.5, 7; a = O(-.5, 0, 1.75, 3.2, .87, d=.75); F = [O(1.45, 4.9, .8, 1.5, .4), O(-1.2, 7.6, .75, 1.3), O(1.2, 10.3, .8, 1.5, .4), O(-1.2, 13.2, .75, 1.3), O(0, 16.3, .95, 1.7, .47)]
    body(m, W, H, D, [a] + F, '#a59a88', BL, 0); surround(m, a, 0, .28, .05, STONE2, sill=False, key=True); door(m, a, 0, '#4d3626', True)
    for o in F: surround(m, o, 0, .12, .03, STONE2); glazing(m, o, 0)
    for s in range(-2, 3): m.box(s * 1.2 - .33, s * 1.2 + .33, -.45, .12, H, H + 1.0, '#a59a88', BL, skip='u')
    m.box(-W / 2 - .1, W / 2 + .1, -D, .12, H - .3, H, STONE2, GR, skip='b')
    if m.l < 2: [m.box(x - .1, x + .1, 0, .22, H - .62, H - .3, STONE2, GR, skip='b') for x in [-2.6 + .65 * i for i in range(9)]]
    m.face([(-W / 2, 0, H + .02), (W / 2, 0, H + .02), (W / 2, -D, H + .02), (-W / 2, -D, H + .02)], Z, TILE, TI); cables(m, W, 4.3, 2.3); lamp(m, 1.0, 3.7); ivy(m, -2.8, -.9, 3.2, 8.5, 260)


@house(8.8, 10.4, 3)
def bottega(m):
    W, H, D = 8.8, 10.4, 10; s1, s2, d = O(-2.55, .62, 2.5, 2.35, d=.3), O(.45, 0, 1.15, 2.97, d=.3), O(3.1, 0, 1.15, 2.9, .57, d=.35); F = rows((-3.0, 0, 3.0), 4.6, 1.1, 1.8) + rows((-3.0, 0, 3.0), 7.75, 1.0, 1.5)
    body(m, W, H, D, [s1, s2, d] + F, base=.6, string=(3.95,)); surround(m, d, 0, .16, sill=False); door(m, d, 0, '#33473c')
    c = '#4a2f22'; m.box(-4.0, 1.25, 0, .09, 2.98, 3.5, c, WD, skip='b'); [m.box(x, x + .16, 0, .09, 0, 2.98, c, WD, skip='bu') for x in (-4.0, -1.28, -.3, 1.05)]; m.box(-3.84, -1.28, 0, .1, .1, .6, c, WD, skip='b')
    for o in (s1, s2): glazing(m, o, 0, c, 0 if o is s1 else 1, 2 if o is s1 else 1, .9, False)
    if m.l == 0:
        R = m.r
        for k in range(3): m.box(-3.75, -1.35, -.28, -.05, .68 + k * .62, .71 + k * .62, '#6b4a33', WD); [m.ball((-3.6 + i * .2 + R.uniform(-.03, .03), -.15, .78 + k * .62), R.uniform(.05, .085), R.choice(('#a33a2a', '#c98a3a', '#e0cf9a', '#6b7a3a', '#7a3a2a', '#d8c9a8')), R.uniform(.8, 1.5), 6, 3, glow=.12) for i in range(11)]
    awning(m, -4.05, 1.3, 3.5); [window(m, o, 0, box=i == 1) for i, o in enumerate(F)]; eaves(m, W, H, D); downpipe(m, W / 2 - .2, H); cables(m, W, 4.2, None, 1.5); lamp(m, 2.1, 3.5); chimney(m, 3, -3, H + 1.1)
    if m.l < 2: pot(m, 4.1, .35); m.box(-3.7, -2.5, .25, .75, 0, .45, '#8a6a48', WD); m.box(-2.4, -1.4, .25, .75, 0, .32, '#8a6a48', WD); m.leaves(60, lambda R: (R.uniform(-3.6, -1.5), R.uniform(.3, .7), .48), ('#5d7a42', '#b5532f', '#d9a441', '#7a9a4a'), .09, (0, .4, 1))


@house(12.4, 15.2, 4)
def palazzo(m):
    """a brick palace: stone below, pointed double windows above, little arches under its top"""
    W, H, D = 12.4, 15.2, 12; p = O(0, .16, 2.3, 4.0, 1.4, 'p', d=.6); G = [O(x, 1.5, 1.2, 1.5) for x in (-4.4, 4.4)]; X = (-4.4, -1.5, 1.5, 4.4); B1 = [O(x, 6.0, 1.7, 2.75, 1.0, 'p', d=.26) for x in X]; B2 = [O(x, 10.6, 1.55, 2.5, .9, 'p', d=.26) for x in X]
    body(m, W, H, D, [p] + G + B1 + B2, '#b98e74', BR, 0, ground=(4.9, '#a89f90', BL, 0), string=(5.0, 9.7)); surround(m, p, 0, .34, .09, STONE, sill=False, foot=True); door(m, p, 0, '#3f2a1d', True); m.box(-1.8, 1.8, 0, .55, -.5, .16, STONE2, GR, skip='bu')
    for o in G: surround(m, o, 0, .2, .07); glazing(m, o, 0, '#4d3626', 1); m.l < 2 and [m.bar((o.x0 + o.w * i / 6, .06, o.z - .05), (o.x0 + o.w * i / 6, .06, o.z1 + .05), .014, IRON, 4) for i in range(1, 6)]
    for o in B1 + B2:
        surround(m, o, 0, .2, .05); glazing(m, O(o.x, o.z, o.w, o.h, o.rise, 'p', d=.26), 0, '#5a4636', 1, 2, lit=.85 if m.r.random() < .25 else 0)
        if m.l < 2:
            zt = o.z1 - o.rise; m.bar((o.x, -.06, o.z), (o.x, -.06, zt - .1), .055, '#cfc7b6', 8 if m.l == 0 else 5, mat=GR); m.box(o.x - .1, o.x + .1, -.15, .03, zt - .14, zt, '#cfc7b6', GR); n = 8 if m.l == 0 else 4
            for s in (-1, 1):      # the stone screen: two small pointed arches
                c = o.x + s * o.w / 4; T = [(c + a, zt + b * .8) for a, b in pointed(o.w / 2 - .06, .42, n)]
                for (a, q), (b, r) in zip(T, T[1:]):
                    tp = lambda x: o.z1 - o.rise + math.sqrt(max(0, ((o.w ** 2 / 4 + o.rise ** 2) / o.w) ** 2 - (abs(x - o.x) + (o.w ** 2 / 4 + o.rise ** 2) / o.w - o.w / 2) ** 2)); m.face([(a, -.05, q), (b, -.05, r), (b, -.05, max(r, tp(b))), (a, -.05, max(q, tp(a)))], (0, 1, 0), '#c2b9a6', GR)
    n = 16
    if m.l < 2:
        for i in range(n):
            x = -W / 2 + W * (i + .5) / n; w = W / n; T = arc(w * .7, w * .35, 6 if m.l == 0 else 3); z = H - .75
            for (a, q), (b, r) in zip(T, T[1:]): m.face([(x + a, .22, z + q), (x + b, .22, z + r), (x + b, .22, H - .25), (x + a, .22, H - .25)], (0, 1, 0), '#b98e74', BR); m.face([(x + a, .22, z + q), (x + b, .22, z + r), (x + b, 0, z + r), (x + a, 0, z + q)], (0, 0, -1), '#8f6a55', BR)
            for s in (-1, 1): e0, e1 = sorted((x + s * w * .35, x + s * w * .5)); m.box(e0, e1, 0, .22, z - .3, H - .25, '#b98e74', BR, skip='bt')
    m.box(-W / 2, W / 2, -.1, .3, H - .25, H, STONE, GR, skip='b'); eaves(m, W, H, D, .6, .28, .6); cables(m, W, 4.6, 3.1); lamp(m, -2.2, 4.0); lamp(m, 2.2, 4.0)
    if m.l == 0:
        for x in (-3.0, 3.0): m.ball((x, .1, 2.2), .05, IRON); m.line([(x + .12 * math.cos(t * math.tau / 8), .13, 2.07 + .12 * math.sin(t * math.tau / 8)) for t in range(9)], .013, IRON, 4)


@house(6.2, 14.2, 4)
def stretta(m):
    W, H, D = 6.2, 14.2, 10; d = O(-1.6, .33, 1.15, 2.75, .57, d=.35); g = O(1.3, 1.1, 1.3, 1.6); b = O(-1.4, 5.0, 1.05, 2.35); F = [O(1.5, 5.3, 1.05, 1.75)] + rows((-1.4, 1.5), 8.6, 1.05, 1.7) + rows((-1.4, 1.5), 11.8, .95, 1.4)
    body(m, W, H, D, [d, g, b] + F, base=.9, string=(4.3,)); surround(m, d, 0, .18, sill=False, key=True); door(m, d, 0, '#3c4b55'); steps(m, -1.6, 1.5, 2, side=False); window(m, g, 0, how='half'); surround(m, b, 0, sill=False); glazing(m, b, 0); shutters(m, b, 0, 'flat'); balcony(m, -1.4, 4.98, 1.9, 0, .7)
    for o in F: window(m, o, 0)
    eaves(m, W, H, D); downpipe(m, W / 2 - .2, H); cables(m, W, 4.05, 2.55, .2); lamp(m, -.35, 3.4); chimney(m, 1, -3, H + 1.2)
    if m.l < 2:      # the washing
        m.line([(.7, .5, 8.1), (2.6, .5, 8.1)], .006, '#cfcfc8', 3); [(m.face([(x, .5, 8.1), (x + w, .5, 8.1), (x + w, .5 + .03, 8.1 - h), (x, .5 + .03, 8.1 - h)], (0, 1, 0), c), m.face([(x, .495, 8.1), (x + w, .495, 8.1), (x + w, .525, 8.1 - h), (x, .525, 8.1 - h)], (0, -1, 0), c)) for x, w, h, c in ((.8, .5, .7, '#d8d6cc'), (1.4, .35, .55, '#7f95a5'), (1.85, .6, .8, '#c9b9a0'))]


@house(9.0, 12.4, 3)
def loggia(m):
    W, H, D = 9.0, 12.4, 10; d = O(-2.9, .16, 1.5, 3.2, .75, d=.4); G = rows((.1, 2.9), 1.15, 1.05, 1.65); F = rows((-2.9, .1, 2.9), 5.1, 1.1, 1.95); L = [O(x, 9.35, 1.45, 2.1, .72, d=1.7) for x in (-3.3, -1.65, 0, 1.65, 3.3)]
    body(m, W, H, D, [d] + G + F + L, base=.9, string=(4.4, 8.95)); surround(m, d, 0, .24, .08, sill=False, key=True, foot=True); door(m, d, 0, '#5a3a26'); m.box(-4.0, -1.8, 0, .4, -.5, .16, STONE2, GR, skip='bu')
    for o in G + F: window(m, o, 0)
    for o in L: recess(m, o, W, '#ffffff'); surround(m, o, 0, .1, .04, '#b98e74', sill=False)
    if m.l < 2: [m.bar((x, .03, 9.35), (x, .03, 10.75), .085, '#b5ab98', 8, mat=GR) for x in (-2.475, -.825, .825, 2.475)]; [m.bar((x - .7, .02, 9.35 + .95), (x + .7, .02, 9.35 + .95), .018, IRON, 4) for x in (-3.3, -1.65, 0, 1.65, 3.3)]; m.leaves(120, lambda R: (R.choice((-3.3, 1.65)) + R.uniform(-.6, .6), .1 + R.uniform(-.1, .15), 9.4 + R.uniform(-.5, .4)), ('#4f6a38', '#66803f', '#b5532f', '#c9575f'), .11)
    eaves(m, W, H, D, .9); downpipe(m, -W / 2 + .2, H, .9); cables(m, W, 4.1, -1.35, 1.5); lamp(m, 1.5, 3.6); chimney(m, 3, -3.5, H + 1.3)


@house(8.4, 13.2, 4)
def osteria(m):
    W, H, D = 8.4, 13.2, 10; A = [O(x, 0, 1.9, 3.1, .95, d=.35) for x in (-2.75, 0, 2.75)]; F = rows((-2.8, 0, 2.8), 4.9, 1.05, 1.75) + rows((-2.8, 0, 2.8), 8.0, 1.0, 1.65) + rows((-2.8, 0, 2.8), 11.05, .9, 1.1)
    body(m, W, H, D, A + F, ground=(4.0, '#b39a80', BR, 0), string=(4.05,))
    for i, o in enumerate(A): surround(m, o, 0, .2, .05, STONE, sill=False); door(m, o, 0, '#2f4038', glass=True)
    for o in F: window(m, o, 0, box=o.z < 6)
    m.box(-1.5, 1.5, .02, .09, 3.35, 3.82, '#24332c', WD, skip='b'); [m.box(x - .42, x + .42, .09, .096, 3.5, 3.68, '#d9c48a', glow=.15, skip='b') for x in (-.9, 0, .9)] if m.l == 0 else None
    eaves(m, W, H, D); downpipe(m, -W / 2 + .18, H); cables(m, W, 4.4, None, -1.4); lamp(m, -1.38, 3.35); lamp(m, 1.38, 3.35); ivy(m, 2.2, 4.1, .1, 11, 620); chimney(m, -2.4, -3, H + 1.2)


@house(7.4, 16.6, 5)
def alta(m):
    W, H, D = 7.4, 16.6, 10; d = O(2.3, .16, 1.2, 2.75, d=.35); G = [O(-2.2, 1.2, 1.1, 1.6), O(0, 1.2, 1.1, 1.6)]; F = [o for z, h in ((4.7, 1.8), (7.8, 1.75), (10.9, 1.65), (13.8, 1.35)) for o in rows((-2.2, 0, 2.3), z, 1.05 if z < 13 else .95, h)]
    body(m, W, H, D, [d] + G + F, base=1.0, string=(4.0,)); surround(m, d, 0, .2, .07, sill=False); door(m, d, 0, '#41563f'); m.box(1.5, 3.1, 0, .35, -.5, .16, STONE2, GR, skip='bu')
    for o in G + F: window(m, o, 0, box=m.r.random() < .12)
    eaves(m, W, H, D); downpipe(m, -W / 2 + .2, H); m.l < 2 and m.line([(1.15, .07, 0), (1.15, .07, H)], .03, '#7d7a72', 6); cables(m, W, 3.75, 1.5, -1.1); cables(m, W, 10.4); lamp(m, 1.05, 3.4); chimney(m, 0, -3.4, H + 1.2); m.l == 0 and pot(m, 3.35, .5, .2, .34)


@house(7.8, 10.0, 3)
def rimessa(m):
    W, H, D = 7.8, 10.0, 9; g = O(-1.3, 0, 3.0, 3.35, .55, d=.4); w = O(2.6, 1.6, .9, 1.1); F = rows((-2.6, 0, 2.6), 4.8, 1.0, 1.6) + rows((-2.6, 2.6), 7.7, .85, 1.05)
    body(m, W, H, D, [g, w] + F, '#a39a8b', BL, 0); surround(m, g, 0, .3, .05, STONE2, sill=False, key=True); door(m, g, 0, '#4a5a4c', True); window(m, w, 0, False)
    for o in F: window(m, o, 0, louvre=False)
    eaves(m, W, H, D); downpipe(m, W / 2 - .2, H); cables(m, W, 4.2, 1.4); lamp(m, .95, 3.6); ivy(m, 1.9, 3.8, 0, 9.5, 560); chimney(m, -2, -3, H + 1.1)
    if m.l < 2: [m.box(x - .14, x + .14, .05, .4, 0, .55, STONE2, GR, skip='bu') for x in (-3.0, .4)]


@house(5.0, 12.6, 4)
def voltone(m):
    """a deep arched entry under the house, its gate at the back"""
    W, H, D = 5.0, 12.6, 9; a = O(0, 0, 3.0, 3.7, 1.5, d=2.2); F = rows((-1.2, 1.2), 5.2, 1.0, 1.7) + rows((-1.2, 1.2), 8.2, 1.0, 1.6) + rows((-1.2, 1.2), 10.9, .85, .95)
    body(m, W, H, D, [a] + F, reveal=('#a3988a', BR, 0)); surround(m, a, 0, .3, .06, STONE2, sill=False, key=True, foot=True); recess(m, a, W, '#a39a8b', BL, 0); g = O(0, 0, 2.5, 3.2, 1.0, d=.02); surround(m, g, -2.16, .2, .04, STONE2, sill=False); door(m, g, -2.14, '#4d3626', True)
    for o in F: window(m, o, 0)
    eaves(m, W, H, D); cables(m, W, 4.6, None, 0); lamp(m, 1.95, 3.7)


@house(7.0, 4.0, 1)
def giardino(m):
    """a garden behind its wall: an iron gate, a wisteria, the tops of what grows inside"""
    W, H, D = 7.0, 3.4, 8; g = O(-1.5, 0, 1.7, 3.0, .85, d=.45); wall(m, -W / 2, W / 2, -1.6, H, 0, [g], '#a39a8b', BL, 0); m.box(-W / 2, W / 2, -.5, .06, H, H + .14, STONE, GR); m.face([(-W / 2, -.45, 0), (W / 2, -.45, 0), (W / 2, -.45, H), (-W / 2, -.45, H)], (0, -1, 0), '#a39a8b', BL) if 0 else None; surround(m, g, 0, .24, .06, STONE, sill=False, key=True, foot=True)
    if m.l < 2: [m.bar((g.x0 + g.w * i / 11, -.25, .05), (g.x0 + g.w * i / 11, -.25, 2.15 + .8 * math.sqrt(max(0, 1 - (2 * i / 11 - 1) ** 2))), .012, IRON, 4) for i in range(12)]; [m.bar((g.x0, -.25, z), (g.x1, -.25, z), .016, IRON, 4) for z in (.2, 1.2, 2.15)]
    C = ('#4f6a38', '#3f5a30', '#5d7a42', '#6f8a4a'); m.leaves(520, lambda R: (R.uniform(-3.4, 3.4), -1.4 + R.gauss(0, .8), 3.4 + abs(R.gauss(0, .9))), C, .26, (0, .7, .7)); m.leaves(260, lambda R: (R.uniform(.2, 3.4), .05 + abs(R.gauss(0, .1)), 3.5 - abs(R.gauss(0, .7))), ('#8a7aa5', '#a595bd', '#5d7a42', '#4f6a38'), .13)
    for x in (2.3,): m.bar((x, -3, -.5), (x, -3, 4.2), .16, '#5a4636', 7, .11, WD)
    R = random.Random(3); S = [(2.3 + R.gauss(0, .9), -3 + R.gauss(0, .9), 5.6 + R.gauss(0, .7)) for _ in range(9)]; m.leaves(900, lambda R: (lambda c: (c[0] + R.gauss(0, .55), c[1] + R.gauss(0, .55), c[2] + R.gauss(0, .42)))(R.choice(S)), ('#6f7f5a', '#5f7050', '#82906a', '#4f6044'), .24, (0, .3, .9)); lamp(m, .1, 3.0)


# ---------------------------------------------------------------------------------------------- what stands in the street (their front +Y)
def thing(f): H_[f.__name__] = (f, 0, 0, 0); return f
@thing
def tavolini(m):
    """two café tables, each with two chairs, under nothing but the morning"""
    for x in (-.95, .95):
        m.bar((x, 0, .02), (x, 0, .72), .025, IRON, 6); m.bar((x, 0, 0), (x, 0, .03), .2, IRON, 10, caps=True); m.bar((x, 0, .72), (x, 0, .75), .32, '#8f8a80', 14, caps=True, mat=GR)
        for s in (-1, 1):
            c = x + s * .55; m.box(c - .2, c + .2, -.2, .2, .44, .47, '#7a5236', WD); [m.bar((c + a, b, 0), (c + a * .85, b * .85, .45), .013, IRON, 4) for a in (-.18, .18) for b in (-.18, .18)]; [m.bar((c + s * .18, b, .45), (c + s * .24, b, .86), .013, IRON, 4) for b in (-.18, .18)]; m.box(c + s * .2, c + s * .235, -.19, .19, .62, .84, '#7a5236', WD)
        if m.l == 0: m.bar((x + .05, .05, .75), (x + .05, .05, .83), .03, '#e8e4d8', 8, caps=True); m.bar((x - .1, -.08, .75), (x - .1, -.08, .9), .035, '#7a3a2a', 8, .04, GR); m.leaves(14, lambda R: (x - .1 + R.gauss(0, .04), -.08 + R.gauss(0, .04), .95), ('#4f6a38', '#c9575f'), .05, (0, .3, 1))
@thing
def vasi(m): pot(m, -.5, 0, .3, .48, 1.1); pot(m, .25, .08, .22, .34, .6, ('#4f6a38', '#c9575f', '#b53a3a')); pot(m, .75, -.05, .18, .3, .5, ('#66803f', '#d9a441'))
@thing
def limoni(m):
    m.bar((0, 0, 0), (0, 0, .55), .3, '#a3603f', 14 if m.l == 0 else 7, .4, GR); m.bar((0, 0, .55), (0, 0, .64), .44, '#a3603f', 14 if m.l == 0 else 7, .44, GR, caps=True); m.bar((0, 0, .6), (0, 0, 1.35), .035, '#5a4636', 6); m.leaves(300, lambda R: (lambda d: (d.x * .52, d.y * .52, 1.75 + d.z * .5))(Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized() * R.uniform(.7, 1)), ('#3f5a30', '#4f6a38', '#5d7a42'), .13, (0, .3, .8)); m.l == 0 and [m.ball((math.cos(a) * .5, math.sin(a) * .5, 1.55 + .3 * math.sin(a * 3)), .05, '#d9b441', 1.2, 6, 3) for a in (0, 1, 2.1, 3, 4.2, 5.3)]
@thing
def cestino(m): m.bar((0, 0, .05), (0, 0, .85), .21, '#33403a', 14 if m.l == 0 else 8, .23); m.bar((0, 0, .85), (0, 0, .9), .25, '#2a3430', 14 if m.l == 0 else 8, .25, caps=True); m.face([(math.cos(math.tau * i / 10) * .17, math.sin(math.tau * i / 10) * .17, .902) for i in range(10)], Z, '#0d0f0e'); m.bar((0, 0, 0), (0, 0, .05), .16, '#2a3430', 10)
@thing
def panca(m): [m.box(x - .12, x + .12, -.22, .22, 0, .4, STONE, GR, skip='u') for x in (-.7, .7)]; m.box(-.95, .95, -.26, .26, .4, .52, STONE, GR)
@thing
def colonnino(m): n = 12 if m.l == 0 else 6; m.bar((0, 0, 0), (0, 0, .72), .13, STONE2, n, .105, GR); m.ball((0, 0, .72), .115, STONE2, .8, n, 6 if m.l == 0 else 3, mat=GR)
@thing
def vespa(m):
    c = '#ffffff'; k = dict(paint=3, gloss=.7)
    for y in (-.55, .62): m.bar((-.05, y, .22), (.05, y, .22), .22, '#17181a', 16 if m.l == 0 else 8, caps=True); m.bar((-.055, y, .22), (.055, y, .22), .12, '#b9bec2', 10 if m.l == 0 else 6, caps=True, gloss=.6)
    m.ball((0, -.42, .5), .33, c, .72, 10, 6, **k); m.ball((.14, -.45, .46), .22, c, .9, 8, 5, **k); m.ball((-.14, -.45, .46), .22, c, .9, 8, 5, **k); m.box(-.14, .14, -.2, .42, .24, .3, c, **k); m.face([(-.2, .42, .28), (.2, .42, .28), (.17, .58, .92), (-.17, .58, .92)], (0, -1, 0), c, **k); m.face([(-.2, .44, .28), (.2, .44, .28), (.17, .6, .92), (-.17, .6, .92)], (0, 1, 0), c, **k); m.ball((0, .63, .34), .17, c, 1, 8, 5, **k); m.bar((0, .6, .35), (0, .52, 1.0), .035, c, 6, **k)
    m.box(-.13, .13, -.72, -.02, .72, .8, '#2a211c', gloss=.2); m.bar((-.3, .48, 1.02), (.3, .48, 1.02), .016, '#33373a', 5); m.ball((0, .56, 1.03), .095, c, .9, 8, 5, **k); m.ball((0, .645, 1.03), .06, '#e9e4d0', .9, 6, 4, gloss=.8); [m.bar((s * .2, .5, 1.02), (s * .3, .46, 1.22), .006, '#b9bec2', 3) or m.ball((s * .3, .46, 1.24), .05, '#33373a', .7, 6, 3) for s in (-1, 1)]
@thing
def bici(m):
    for y in (-.52, .52): [m.bar((0, y + math.cos(math.tau * i / 16) * .33, .34 + math.sin(math.tau * i / 16) * .33), (0, y + math.cos(math.tau * (i + 1) / 16) * .33, .34 + math.sin(math.tau * (i + 1) / 16) * .33), .014, '#17181a', 4) for i in range(16)]; m.l == 0 and [m.bar((0, y, .34), (0, y + math.cos(math.pi * i / 5) * .32, .34 + math.sin(math.pi * i / 5) * .32), .003, '#9aa0a2', 3) or m.bar((0, y, .34), (0, y - math.cos(math.pi * i / 5) * .32, .34 - math.sin(math.pi * i / 5) * .32), .003, '#9aa0a2', 3) for i in range(5)]
    for a, b in (((0, -.52, .34), (0, -.1, .3)), ((0, -.1, .3), (0, -.22, .85)), ((0, -.1, .3), (0, .38, .8)), ((0, -.2, .75), (0, .38, .82)), ((0, -.52, .34), (0, -.2, .75)), ((0, .38, .98), (0, .52, .34))): m.bar(a, b, .016, '#ffffff', 5, paint=3, gloss=.5)
    m.box(-.07, .07, -.35, -.1, .86, .91, '#2a211c'); m.line([(-.26, .3, 1.0), (0, .38, 1.02), (.26, .3, 1.0)], .012, '#9aa0a2', 4); m.box(-.16, .16, .48, .74, .8, 1.02, '#8a6a48', WD, skip='t')
@thing
def ciuffo(m): m.leaves(26, lambda R: (R.gauss(0, .16), R.gauss(0, .05), R.uniform(.02, .12)), ('#6f7f42', '#5d6f38', '#8a8a4a', '#4f6035'), .1, (0, .35, .5), .6)
@thing
def ciuffi(m):
    n = (46, 16, 5)[m.l]; R = m.r
    for _ in range(n): x, y = R.gauss(0, .5), R.gauss(0, .06); h = R.uniform(.1, .34); d = R.uniform(-.12, .12); e = R.uniform(-.08, .1); w = .012 * (1, 1.7, 3)[m.l]; g = R.uniform(.7, 1.2); c = tuple(min(1, v * g) for v in rgb(R.choice(('#7f8a4a', '#6a7a3c', '#95955a', '#586a34')))); m.face([(x - w, y, 0), (x + w, y, 0), (x + d + w * .3, y + e, h), (x + d - w * .3, y + e, h)], (0, 1, .3), c, ao=.9); m.face([(x - w, y, 0), (x + w, y, 0), (x + d + w * .3, y + e, h), (x + d - w * .3, y + e, h)], (0, -1, .3), c, ao=.9)


@thing
def costales(m):
    """coffee: four full sacks and an open one"""
    for x, y, z, a in ((-.45, 0, 0, 1), (.12, .05, 0, 1), (-.18, .02, .5, .92), (.62, .1, 0, .86)): m.ball((x, y, z + .3 * a), .34 * a, '#a98b60', .95, 9 if m.l == 0 else 6, 6 if m.l == 0 else 3, mat=IR); m.bar((x, y, z + .56 * a), (x + .03, y, z + .72 * a), .07 * a, '#97794f', 7, .1 * a)
    m.bar((.62, .1, .5), (.62, .1, .6), .24, '#a98b60', 9, .27); m.face([(.62 + math.cos(math.tau * i / 9) * .25, .1 + math.sin(math.tau * i / 9) * .25, .585) for i in range(9)], Z, '#4a2c1a')
@thing
def mecedora(m):
    """two rocking chairs by a door"""
    for x in (-.5, .5):
        c = '#8a5a34'
        for s in (-1, 1): m.line([(x + s * .24, -.42 + .84 * i / 6, .02 + .10 * (2 * i / 6 - 1) ** 2) for i in range(7)], .018, c, 5, mat=WD); m.bar((x + s * .24, .2, .05), (x + s * .24, .2, .66), .02, c, 5, mat=WD); m.bar((x + s * .24, -.2, .05), (x + s * .22, -.36, 1.12), .02, c, 5, mat=WD); m.bar((x + s * .24, .24, .65), (x + s * .24, -.28, .68), .022, c, 5, mat=WD)
        m.box(x - .23, x + .23, -.22, .24, .4, .44, '#c9a15f', WD); [m.box(x - .21, x + .21, -.30 - k * .025, -.28 - k * .025, .56 + k * .14, .65 + k * .14, '#c9a15f', WD) for k in range(4)]
@thing
def carreta(m):
    """a fruit seller's barrow under its awning"""
    m.box(-.8, .8, -.42, .42, .62, .78, '#ffffff', WD, paint=2); [m.box(x - .03, x + .03, y - .03, y + .03, 0 if x > 0 else .3, 2.1, '#7a5a3c', WD) for x in (-.74, .74) for y in (-.36, .36)]; awning(m, -.95, .95, 2.25, .62, .16, 6); m.face([(-.95, .06, 2.25), (.95, .06, 2.25), (.95, -.5, 2.1), (-.95, -.5, 2.1)], (0, -.2, 1), '#ffffff', IR, 3)
    for y in (-.46, .46): m.bar((-.5, y - .03, .34), (-.5, y + .03, .34), .33, '#4a3322', 14 if m.l == 0 else 8, caps=True, mat=WD)
    R = m.r
    for i in range((46, 18, 6)[m.l]): m.ball((R.uniform(-.7, .7), R.uniform(-.34, .36), R.uniform(.8, .95)), R.uniform(.06, .11), R.choice(('#d9962e', '#c9462e', '#e0bf3a', '#7a9a3a', '#b5532f', '#8f3a4a')), R.uniform(.85, 1.3), 6, 3)


# ---------------------------------------------------------------------------------------------- shade and packing
DIRS = []
for i in range(40): z = 1 - (i + .5) / 40; z = math.sqrt(z); a = i * 2.39996; r = math.sqrt(max(0, 1 - z * z)); DIRS.append((r * math.cos(a), r * math.sin(a), z))
def bake(m, street):
    V, I, ix, P, F = [], [], {}, [], []
    for f in m.f: b = len(P); P += [tuple(q) for q in f[0]]; F += [tuple(range(b + i, b + i + 1)) and (b, b + i, b + i + 1) for i in range(1, len(f[0]) - 1)]
    if street: b = len(P); P += [(-9, -30, 0), (9, -30, 0), (9, 14, 0), (-9, 14, 0), (-14, 13.2, 0), (14, 13.2, 0), (14, 13.2, 11), (-14, 13.2, 11)]; F += [(b, b + 1, b + 2), (b, b + 2, b + 3), (b + 4, b + 5, b + 6), (b + 4, b + 6, b + 7)]      # the pavement, and the houses opposite
    else: b = len(P); P += [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)]; F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    T = BVHTree.FromPolygons(P, F); seen = {}; far = 3.2; rays = DIRS if m.l == 0 else DIRS[::2]
    def shade(p, n):
        k = (round(p.x, 2), round(p.y, 2), round(p.z, 2), round(n.x, 1), round(n.y, 1), round(n.z, 1))
        if k in seen: return seen[k]
        u = n.cross(Z if abs(n.z) < .9 else Vector((1, 0, 0))).normalized(); v = n.cross(u); o = p + n * .012; t = 0
        for a, b, c in rays:
            h = T.ray_cast(o, u * a + v * b + n * c, far); t += 1 if h[3] is None else min(1, (h[3] / far) ** .7)
        seen[k] = (t / len(rays)); return seen[k]
    for p, n, c, mat, paint, gloss, glow, ao, sm in m.f:
        q = []
        for i, co in enumerate(p):
            N = Vector(sm[i]).normalized() if sm else n; mid = sum(p, Vector()) / len(p); a = ao * (.22 + .78 * shade(co + (mid - co) * .04, n if not sm else (N + n * .5).normalized())); k = (round(co.x, 4), round(co.y, 4), round(co.z, 4), round(N.x, 2), round(N.y, 2), round(N.z, 2), tuple(round(x, 3) for x in c), mat, paint, gloss, glow, round(a, 2))
            if k not in ix: ix[k] = len(V); V.append((co, N, c, a, glow, paint, gloss, mat))
            q.append(ix[k])
        I += [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
    return V, I


def pack(V, I):
    S = 1000 if max(max(abs(c) for c in v[0]) for v in V) < 32 else 500; b = lambda f, x: base64.b64encode(struct.pack(f'<{len(x)}{f}', *x)).decode(); cl = lambda x: max(0, min(255, round(x * 255))); p, n, c, k = [], [], [], []
    for co, N, col, a, glow, paint, gloss, mat in V: p += [round(co.x * S), round(co.z * S), round(-co.y * S), 0]; n += [round(N.x * 127), round(N.z * 127), round(-N.y * 127), 0]; c += [cl(x) for x in col] + [cl(a)]; k += [cl(glow), paint * 80, cl(gloss), mat * 16 + 8]
    assert len(V) < 65536; out = {'s': S, 'n': len(V), 'p': b('h', p), 'm': b('b', n), 'c': b('B', c), 'k': b('B', k), 'i': b('H', [i for t in I for i in t])}
    backs(out); return out


def backs(lod):
    """[route QC, 20 Dec 2026] a back for every face a rider can see from behind (a slot under a roof, an awning from below): tools/qc/two_sided.py"""
    sys.path.insert(0, os.path.join(ROOT, 'tools/qc')); import two_sided; two_sided.fix_lod(lod)


def write(path, names, note, only=()):
    F = os.path.join(ROOT, path); D = json.load(open(F)) if only and os.path.exists(F) else {'format': 'bikefree-town-1', 'note': note, 'surfaces': 'models/town/town-surfaces.webp', 'assets': {}}
    for name in names:
        if only and name not in only: continue
        f, W, H, fl = H_[name]; t = time.time(); L = []; N = []; lamps = []
        for l in range(3): m = M(l, sum(map(ord, name))); f(m); lamps = lamps or m.lamps; V, I = bake(m, W > 0); L.append(pack(V, I)); N.append(len(I))
        D['assets'][name] = {'w': W, 'h': H, 'floors': fl, 'lods': L, 'triangles': N, 'lamps': lamps, **META.get(name, {})}; print(f'{name:10s} {N}  {time.time() - t:.0f}s', flush=True)
    json.dump(D, open(F, 'w'), separators=(',', ':')); print(path, os.path.getsize(F) // 1024, 'KB')


if __name__ == '__main__':
    only = sys.argv[1:]; write('models/town/town-it.json', [n for n, h in H_.items() if h[1]], 'An Italian old town: tools/blender/town/town.py', only); write('models/town/town-things.json', [n for n, h in H_.items() if not h[1]], 'What stands in an old street, any country: tools/blender/town/town.py', only)

"""Houses that stand free, seen from all four sides, with the old towns' finish. [building sets, 20 Dec 2026]
(owner: "house and building models … region appropriate and available in the toolbox"; finish: the old streets', on all four sides)

Built on ../town/town.py: its walls' openings, windows, doors, surfaces and baked shade. What is new here: a volume with four walls and a real roof, put together from
smaller ones (porch, wing, dormer), and walls in corrugated iron, lapped boards, shingles, logs, plaster or stone. A set is one file beside this one (homes_pt.py) → models/homes/homes-<set>.json,
the same format as models/town/*.json, so an old street can use the houses too. Placed by js/world/toolbox/city/homes.js (scene "homes").

Axes: Blender's. A building's front is the plane y = 0 looking +Y, its foot z 0, the middle of the front x 0; it reaches back to y = −d.
Paint: 1 the wall's (a colour each house), 2 joinery, 3 the roof (the set's pairs: homes.js, SETS).
"""
import json, math, os, sys, time
from contextlib import contextmanager
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'town'))
import town as T
from town import AD, BL, BR, GLASS, GR, IN, IR, IRON, O, OAK, PL, SL, STONE, STONE2, WD, ZINC, ZN, Z, Vector, glazing, rgb, rows   # noqa: F401
W_, WHITE, CONC, SOOT = '#ffffff', '#ece8dd', '#8d8a82', '#2a2927'
# a wall's stuff: colour, surface, paint, how it is laid (None: one sheet; a number: lapped courses that high; 'sh': shingles)
ROOF = {'tin': (W_, ZN, 3, .09), 'shingle': ('#6f5c49', WD, 0, .09), 'tile': ('#a5694a', T.TI, 0, .1), 'slate': ('#55595f', SL, 0, .08), 'kawara': ('#5a5e62', T.TI, 0, .12), 'thatch': ('#8f7a52', WD, 0, .38),
        'stone': ('#857f76', BL, 0, .16), 'turf': ('#5f6a3a', IR, 0, .3), 'paint': (W_, IR, 3, .08), 'flat': (CONC, GR, 0, .1)}
KIND = {'zinc': (W_, ZN, 1, None), 'board': (W_, WD, 1, None), 'lap': (W_, IR, 1, .2), 'shingle': ('#8a7560', IR, 0, 'sh'), 'plaster': (W_, PL, 1, None), 'stone': ('#9a9488', IN, 0, None), 'block': ('#9d968a', BL, 0, None),
        'brick': ('#b98e74', BR, 0, None), 'wood': ('#8a6240', WD, 0, None), 'dark': ('#5a4433', WD, 0, None), 'concrete': (CONC, GR, 0, None), 'iron': ('#a3a8a8', ZN, 0, None), 'adobe': ('#b08a68', AD, 0, None), 'mud': (W_, PL, 1, None), 'white': (W_, PL, 1, None), 'lime': ('#f2efe6', PL, 0, None), 'rubble': ('#9a9286', BL, 0, None), 'inca': ('#8f8a80', IN, 0, None),
        'hollow': ('#b2704e', T.HO, 0, None), 'log': ('#7a5636', IR, 0, .26), 'redboard': ('#9a4436', IR, 0, .2), 'whiteboard': ('#ece8dd', IR, 0, .2), 'paintboard': (W_, IR, 1, .2), 'cedar': ('#8a6a4a', IR, 0, 'sh'), 'timber': ('#7a5a3a', WD, 0, None)}


@contextmanager
def moved(m, f, turn):
    """what is added inside is moved: f a place, turn a direction"""
    i = len(m.f); yield
    for j in range(i, len(m.f)):
        p, n, *r, sm = m.f[j]; m.f[j] = ([Vector(f(q)) for q in p], Vector(turn(n)), *r, [Vector(turn(Vector(s))) for s in sm] if sm else None)


def side(m, box, k):
    """one wall of a volume as if it were a front: x along it from its middle, y outward"""
    x0, x1, y0, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    R = {'f': lambda x, y: (x, y), 'b': lambda x, y: (-x, -y), 'r': lambda x, y: (y, -x), 'l': lambda x, y: (-y, x)}[k]; at = {'f': (cx, y1), 'b': (cx, y0), 'r': (x1, cy), 'l': (x0, cy)}[k]
    def f(q): a, b = R(q[0], q[1]); return (at[0] + a, at[1] + b, q[2])
    return moved(m, f, lambda n: (*R(n[0], n[1]), n[2]))


def clip(P, top):
    """a piece of wall cut off at the roof's line (straight over this piece): P (x, z)"""
    out = []
    for (a, p), (b, q) in zip(P, P[1:] + P[:1]):
        da, db = top(a) - p, top(b) - q
        if da >= -1e-6: out.append((a, p))
        if (da > 1e-6 and db < -1e-6) or (da < -1e-6 and db > 1e-6): t = da / (da - db); out.append((a + (b - a) * t, p + (q - p) * t))
    return out


def skin(m, w, line, ops, kind, z0=-1.2):
    """a wall w wide up to `line` [(x, z) …], its openings cut in"""
    col, mat, paint, lay = KIND[kind] if isinstance(kind, str) else kind; l = m.l; X = [p[0] for p in line]
    def top(x):
        for (a, p), (b, q) in zip(line, line[1:]):
            if a - 1e-6 <= x <= b + 1e-6: return p + (q - p) * (x - a) / (b - a)
        return line[0][1]
    zt = max(p[1] for p in line); U = set(X) | {-w / 2, w / 2}; V = {z0, zt} | ({0} if z0 < 0 else set())
    for o in ops: U |= {o.x0, o.x1}; V |= {o.z, o.z1}
    if l == 2: lay = None
    h = .22 if lay == 'sh' else lay; h = h * (2 if l == 1 else 1) if h else None
    def fine(S, step):
        S = sorted(S); out = [S[0]]
        for v in S[1:]:
            if v - out[-1] < 1e-4: continue
            n = max(1, math.ceil((v - out[-1]) / step)); a = out[-1]; out += [a + (v - a) * i / n for i in range(1, n + 1)]
        return out
    U = fine(U, (1.6 if not h else 3.2) if l == 0 else 99)
    if h: V = sorted({z0} | {v for v in V if v <= 0} | {o.z for o in ops} | {o.z1 for o in ops} | {i * h for i in range(int(zt / h) + 2) if i * h > z0}); V = [v for i, v in enumerate(V) if not i or v - V[i - 1] > 1e-4]
    else: V = fine(V | ({.4, 1.1} if l < 2 and mat == PL else set()), 1.6 if l == 0 else 99)
    inside = lambda x, z: any(o.x0 - 1e-4 < x < o.x1 + 1e-4 and o.z < z < o.z1 for o in ops)
    for a, b in zip(U, U[1:]):
        for c, d in zip(V, V[1:]):
            if inside((a + b) / 2, (c + d) / 2): continue
            cuts = [a, b]
            if lay == 'sh' and l == 0 and c >= 0: n = max(1, round((b - a) / .5)); cuts = [a] + sorted(a + (b - a) * (i + m.r.uniform(-.3, .3)) / n for i in range(1, n)) + [b]
            for e, f in zip(cuts, cuts[1:]):
                P = clip([(e, c), (f, c), (f, d), (e, d)], top)
                if len(P) < 3: continue
                g = m.r.uniform(.74, 1.18) if lay == 'sh' and c >= 0 else 1; k = tuple(min(1, v * g) for v in rgb(col)); out = (lambda z: .026 * (d - z) / (d - c)) if h and c >= 0 else (lambda z: 0)
                m.face([(x, out(z), z) for x, z in P], (0, 1, 0), k, mat, paint)
                if h and l == 0 and c >= 0 and d < zt:       # the shadow under the next course
                    S = clip([(e, d - .022), (f, d - .022), (f, d), (e, d)], top)
                    if len(S) > 2: m.face([(x, .012, z) for x, z in S], (0, 1, 0), k, mat, paint, ao=.42)
    for o in ops:
        if l < 2 or o.d > .5:
            for x, s in ((o.x0, 1), (o.x1, -1)): m.face([(x, 0, o.z), (x, -o.d, o.z), (x, -o.d, o.z1), (x, 0, o.z1)], (s, 0, 0), col, mat, paint)
            m.face([(o.x0, 0, o.z1), (o.x1, 0, o.z1), (o.x1, -o.d, o.z1), (o.x0, -o.d, o.z1)], (0, 0, -1), col, mat, paint); m.face([(o.x0, 0, o.z), (o.x1, 0, o.z), (o.x1, -o.d, o.z), (o.x0, -o.d, o.z)], (0, 0, 1), WHITE, WD)


def slab(m, P, t=.09, col=W_, mat=ZN, paint=3, edge=WHITE, under='#8a7256', ep=0):
    if mat == WD and t > .2: edge = col
    """a roof's plane: its corners as seen from above (any order that goes round), thick, its edge boards and the boards seen from below"""
    P = [Vector(p) for p in P]; n = (P[1] - P[0]).cross(P[2] - P[0]).normalized(); n = -n if n.z < 0 else n; up = [p + n * t for p in P]
    m.face(up, n, col, mat, paint); m.face(P, -n, under, WD)
    c = sum(P, Vector()) / len(P)
    # (every level: without its edges a far roof is two sheets with a slot between them, open to the sky under the eaves [route QC, 20 Dec 2026])
    [m.face([a, b, b + n * t, a + n * t], ((a + b) / 2 - c) - n * ((a + b) / 2 - c).dot(n), edge, WD, ep) for a, b in zip(P, P[1:] + P[:1])]


def ridge(m, F, Ra, Rb, z, s, t, col, mat, paint, hip=None):
    """[route QC, 20 Dec 2026] ridge tiles over the line where two slopes meet. Each slope's top lies t above its underside, so the two tops stop short
    of each other at the ridge and leave a slit open to the sky; seen from a road above (Chicamocha) the roof looks cut in two. A low cap closes it,
    at every level of detail; on a hip roof the four hips get one too."""
    c = math.sqrt(1 + s * s); top = z + t * c; w = max(.16, t * 1.6); lift = .025
    for q in (1, -1): m.face([F(Ra - .04, q * w, top - s * w + lift * .4), F(Rb + .04, q * w, top - s * w + lift * .4), F(Rb + .04, 0, top + lift), F(Ra - .04, 0, top + lift)], (0, 0, 1), col, mat, paint)
    if hip:
        A, B, v, e = hip
        for r, u in ((Ra, A), (Rb, B)):
            for q in (1, -1): m.bar(F(r, 0, top), F(u, q * v, e + t * c), max(.08, t * .9), col, 4, mat=mat, paint=paint)


def roof(m, box, H, h, axis='x', out=.45, gab=.3, kind='tin', edge=WHITE, ep=0, hip=0, rc=None):
    """a pitched roof over a volume. axis: the way its ridge runs; hip: how far the ridge is drawn in at each end; kind tin | shingle | tile"""
    x0, x1, y0, y1 = box; col, mat, paint, t = ROOF[kind]; col = rc or col; k = dict(col=col, mat=mat, paint=paint, edge=edge, ep=ep, t=t, under=col if kind in ('thatch', 'turf') else '#8a7256')
    if axis == 'x': half, cm = (y1 - y0) / 2, (y0 + y1) / 2; F = lambda u, v, z: (u, cm + v, z); a, b = x0, x1
    else: half, cm = (x1 - x0) / 2, (x0 + x1) / 2; F = lambda u, v, z: (cm + v, u, z); a, b = y0, y1
    s = h / half; e = H - out * s; g = gab if not hip else out; A, B = a - g, b + g; Ra, Rb = (A, B) if not hip else (a + hip, b - hip)
    for q in (1, -1): slab(m, [F(A, q * (half + out), e), F(B, q * (half + out), e), F(Rb, 0, H + h), F(Ra, 0, H + h)], **k)
    if hip:
        for u, r in ((A, Ra), (B, Rb)): slab(m, [F(u, half + out, e), F(u, -half - out, e), F(r, 0, H + h)], **k)
    ridge(m, F, Ra, Rb, H + h, s, k['t'], col, mat, paint, hip and (A, B, half + out, e))
    if kind == 'turf' and m.l < 2:
        def at(R): u, v = R.uniform(A, B), R.uniform(-half - out, half + out); return F(u, v, e + k['t'] + (H + h - e) * (1 - abs(v) / (half + out)) + .02)
        m.leaves(int((B - A) * half * 6), at, ('#5f6a3a', '#6f7a40', '#55602f', '#7f8a4a'), .22, (0, 0, 1), .5)
    if m.l < 2 and kind == 'tin':
        for q in (1, -1): m.face([F(Ra, 0, H + h + .15), F(Rb, 0, H + h + .15), F(Rb, q * .2, H + h + .15 - .2 * s), F(Ra, q * .2, H + h + .15 - .2 * s)], F(0, q * s, 1) if 0 else (0, q * s, 1) if axis == 'x' else (q * s, 0, 1), W_, IR, 3, .15)
    if m.l == 0:       # gutters and what they run into
        for q in (1, -1): p0, p1 = F(A + .05, q * (half + out + .05), e + .02), F(B - .05, q * (half + out + .05), e + .02); m.bar(p0, p1, .05, ZINC, 5, gloss=.3)


def vol(m, box, H, kind='zinc', ops=None, h=0, axis='x', base=.35, corner=None, z0=-1.2, gk=None, skip='', bk=CONC, mono=0, **r):
    """a volume: four walls with their openings (ops {'f': […], 'b': …}), gables, its foot, its roof. Returns the openings' sides for dressing"""
    ops = ops or {}; x0, x1, y0, y1 = box; W, D = x1 - x0, y1 - y0
    for k in 'fblr':
        if k in skip: continue
        w = W if k in 'fb' else D; g = h and not r.get('hip') and ((axis == 'x') == (k in 'lr')); line = [(-w / 2, H), (0, H + h), (w / 2, H)] if g else [(-w / 2, H), (w / 2, H)]
        if mono: line = {'f': [(-w / 2, H), (w / 2, H)], 'b': [(-w / 2, H + mono), (w / 2, H + mono)], 'r': [(-w / 2, H), (w / 2, H + mono)], 'l': [(-w / 2, H + mono), (w / 2, H)]}[k]
        with side(m, box, k):
            o = ops.get(k, [])
            if g and gk:       # the gable in another stuff
                skin(m, w, [(-w / 2, H), (w / 2, H)], [q for q in o if q.z < H], kind, z0)
                with moved(m, lambda q: (q[0], q[1] + .03, q[2]), lambda n: n): skin(m, w, line, [q for q in o if q.z >= H], gk, H - .02)
                m.l < 2 and m.box(-w / 2, w / 2, 0, .07, H - .09, H + .07, WHITE, WD, skip='b')
            else: skin(m, w, line, o, kind, z0)
            if base:
                X = -w / 2 - .04
                for a, b in sorted((q.x0, q.x1) for q in o if q.z < base) + [(w / 2 + .04, 0)]: a > X + .02 and m.box(X, a, 0, .045, z0, base, bk, BL if bk != CONC else GR, skip='bu'); X = b
            if corner and m.l < 2: [m.box(s * (w / 2 - .07) - .085, s * (w / 2 - .07) + .085, 0, .05, max(base or 0, z0), H - .02, corner, WD, skip='bu') for s in (-1, 1)]
    rk = r.pop('rk', 'tin')
    if h: roof(m, box, H, h, axis, kind=rk, **r)
    if mono: o = r.get('out', .35); slab(m, [(x0 - o, y1 + o, H - o * mono / D), (x1 + o, y1 + o, H - o * mono / D), (x1 + o, y0 - o, H + mono + o * mono / D), (x0 - o, y0 - o, H + mono + o * mono / D)], **{k: v for k, v in (('col', ROOF[rk][0] if not r.get('rc') else r['rc']), ('mat', ROOF[rk][1]), ('paint', ROOF[rk][2]), ('edge', r.get('edge', WHITE)))})


def win(m, o, trim=WHITE, tp=0, bars=1, leaf=2, frame='#e6e1d4', lit=None, b=.11, head=.0, curtain=True):
    """a window in a boarded or iron wall: flat boards round it, a sill, a drip over it"""
    lit = (.8 if m.r.random() < .14 else 0) if lit is None else lit; p = .05
    if m.l < 2:
        for x, s in ((o.x0, -1), (o.x1, 1)): e0, e1 = sorted((x, x + s * b)); m.box(e0, e1, -.02, p, o.z, o.z1, trim, WD, skip='bu', paint=tp)
        m.box(o.x0 - b, o.x1 + b, -.02, p + .01, o.z1, o.z1 + b * 1.15, trim, WD, skip='b', paint=tp); m.box(o.x0 - b - .03, o.x1 + b + .03, -.02, p + .05, o.z - .07, o.z, trim, WD, skip='b', paint=tp)
        head and m.box(o.x0 - b - .05, o.x1 + b + .05, -.02, p + .09, o.z1 + b * 1.15, o.z1 + b * 1.15 + .045, trim, WD, skip='b', paint=tp)
    else: m.face([(o.x0 - b, .015, o.z - .06), (o.x1 + b, .015, o.z - .06), (o.x1 + b, .015, o.z1 + b), (o.x0 - b, .015, o.z1 + b)], (0, 1, 0), trim, WD, tp); m.face([(o.x0, .03, o.z), (o.x1, .03, o.z), (o.x1, .03, o.z1), (o.x0, .03, o.z1)], (0, 1, 0), GLASS, IR, 0, 1, lit); return
    glazing(m, o, 0, frame, bars, leaf, lit, curtain)


def entry(m, o, trim=WHITE, tp=0, paint=2, glass=True, steps=0, col=W_):
    m.l < 2 and [m.box(a, b, -.02, .05, o.z, o.z1, trim, WD, skip='bu', paint=tp) for a, b in ((o.x0 - .11, o.x0), (o.x1, o.x1 + .11))]; m.l < 2 and m.box(o.x0 - .11, o.x1 + .11, -.02, .06, o.z1, o.z1 + .13, trim, WD, skip='b', paint=tp)
    if m.l == 2: m.face([(o.x0, .02, o.z), (o.x1, .02, o.z), (o.x1, .02, o.z1), (o.x0, .02, o.z1)], (0, 1, 0), col, WD, paint)
    else:
        T.door(m, o, 0, col, False, False, paint)
        if glass: y = -o.d + .065; a, b, c, d = o.x0 + .2, o.x1 - .2, o.z + 1.2, o.z1 - .25; m.box(a - .04, b + .04, y - .02, y + .012, c - .04, d + .04, WHITE, WD, skip='b'); m.face([(a, y + .016, c), (b, y + .016, c), (b, y + .016, d), (a, y + .016, d)], (0, 1, 0), GLASS, IR, 0, 1, .25)
    for i in range(steps): m.box(o.x0 - .25, o.x1 + .25, 0, .32 * (steps - i), -.6, o.z * (i + 1) / steps - .01, CONC, GR, skip='bu')


def flue(m, x, y, z0, z1, r=.085): n = 8 if m.l == 0 else 5; m.bar((x, y, z0), (x, y, z1), r, '#9aa0a1', n, gloss=.35); m.bar((x, y, z1 + .04), (x, y, z1 + .2), r * 1.9, '#7f8586', n, r * .4, gloss=.3); m.l == 0 and m.bar((x, y, z0 + .5), (x, y, z0 + .56), r * 1.25, '#7f8586', n)


def chimney(m, x, y, z0, z1, kind='brick', s=.36): col, mat, paint, _ = KIND[kind]; m.box(x - s, x + s, y - s, y + s, z0, z1, col, mat, skip='u', paint=paint); m.box(x - s - .07, x + s + .07, y - s - .07, y + s + .07, z1, z1 + .1, CONC, GR); m.l < 2 and m.bar((x, y, z1 + .1), (x, y, z1 + .45), .12, '#8a5a44', 6, .1, GR)


def rail(m, x0, x1, y, z, h=.95, col=WHITE, every=.14, mat=WD, paint=0):
    m.box(x0, x1, y - .04, y + .04, z + h - .07, z + h, col, mat, paint=paint); m.box(x0, x1, y - .025, y + .025, z + .1, z + .16, col, mat, paint=paint)
    if m.l < 2: n = max(2, round((x1 - x0) / (every if m.l == 0 else every * 2))); [m.box(x - .02, x + .02, y - .018, y + .018, z + .16, z + h - .07, col, mat, skip='ud' if 0 else 'u', paint=paint) for x in [x0 + (x1 - x0) * i / n for i in range(n + 1)]]


def lace(m, x0, x1, y, z, n, d=.2, col=WHITE):
    """a cut board under an eave: pointed teeth"""
    if m.l == 2: return
    m.box(x0, x1, y - .015, y + .015, z - .08, z, col, WD); n = n if m.l == 0 else n // 2; w = (x1 - x0) / n
    for i in range(n): a = x0 + w * i; [m.face([(a + .015, y + s * .012, z - .08), (a + w - .015, y + s * .012, z - .08), (a + w / 2, y + s * .012, z - .08 - d)], (0, s, 0), col, WD) for s in (1, -1)]


def letters(m, x0, x1, y, z0, z1, col='#efe4c2', glow=.1, seed=3):
    """the look of a painted name, no word"""
    if m.l: return
    n = max(4, round((x1 - x0) / ((z1 - z0) * 1.25))); w = (x1 - x0) / n; [m.box(x0 + w * i, x0 + w * (i + .55 + .2 * ((i * seed) % 3) / 2), y, y + .012, z0, z1, col, glow=glow, skip='b') for i in range(n) if (i * 7 + seed) % 6 != 4]


SET = {}
def kit(k, W, D, H, floors, cls, **meta):
    """cls: house · row (wall to wall too) · out (shed, barn) · centre (one to a village) · yard (what stands round a house) · farm (fields, rows, walls along them)
    role (yards and farms): fence gate wall drive garage woodshed shed greenhouse wood washing bottles flowers boat pots bench · vines orchard crop terrace hay paddy tea rows pen fieldfence"""
    def add(f): T.H_[f.__name__] = (f, W, H, floors); SET.setdefault(k, []).append(f.__name__); T.META[f.__name__] = {'d': D, 'cls': cls, **meta}; return f
    return add


def write(k, note, only=()):
    """as town.write, with the shade's ground under the whole plan"""
    F = os.path.join(T.ROOT, f'models/homes/homes-{k}.json'); os.makedirs(os.path.dirname(F), exist_ok=True); D = json.load(open(F)) if only and os.path.exists(F) else {'format': 'bikefree-town-1', 'note': note, 'surfaces': 'models/town/town-surfaces.webp', 'assets': {}}
    for name in SET[k]:
        if only and name not in only: continue
        f, W, H, fl = T.H_[name]; meta = T.META[name]; t = time.time(); L, N = [], []; dy = meta['d'] / 2 if meta['cls'] != 'yard' else 0
        for l in range(3):
            m = T.M(l, sum(map(ord, name)))
            with moved(m, lambda q: (q[0], q[1] + dy, q[2]), lambda n: n): f(m)
            V, I = T.bake(m, False); V = [(co - Vector((0, dy, 0)), *r) for co, *r in V]; L.append(T.pack(V, I)); N.append(len(I))
        D['assets'][name] = {'w': W, 'h': H, 'floors': fl, 'lods': L, 'triangles': N, 'lamps': [], **meta}; print(f'{name:14s} {N}  {time.time() - t:.0f}s', flush=True)
    D['assets'] = {n: D['assets'][n] for n in SET[k] if n in D['assets']}; json.dump(D, open(F, 'w'), separators=(',', ':')); print(F, os.path.getsize(F) // 1024, 'KB')


INFO = {}
def region(key, name, **info):
    """a set's facts for the game: name (scene \"homes.set\"), native countries or route ids, walls, trims [[joinery, roof] …], farm (default field pieces), wear"""
    INFO[key] = {'name': name, **info}


def listed():
    """js/world/toolbox/city/home-models.js: what the game and the checks need to know of every model without loading it"""
    D = os.path.join(T.ROOT, 'models/homes'); out = ['// Generated by tools/blender/homes (homelib.listed): the free-standing houses, by set. w along the road, d deep, h high (m); cls: house · row (stands wall to wall too) ·',
        '// out (shed, barn) · centre (one to a village) · yard (what stands round a house); ell: an L-shaped plan; rare: 0 often … 1 seldom; tri: triangles by distance.', 'export const HOME_MODELS = {']
    for f in sorted(os.listdir(D)):
        if f.startswith('homes-') and f.endswith('.json'):
            for n, a in json.load(open(os.path.join(D, f)))['assets'].items(): out.append(f"  {n}: " + json.dumps({'set': f[6:-5], 'cls': a['cls'], 'w': a['w'], 'd': a['d'], 'h': a['h'], 'floors': a['floors'], **({'ell': 1} if a.get('ell') else {}), **({'role': a['role']} if a.get('role') else {}), 'rare': a.get('rare', .05), 'tri': a['triangles']}) + ',')
    F = os.path.join(D, 'sets.json'); S = json.load(open(F)) if os.path.exists(F) else {}; S.update(INFO); json.dump(S, open(F, 'w'), indent=1, sort_keys=True)
    out += ['};', '', '// Generated with them: each set\'s facts (name: scene "homes.set"), from the region scripts\' region() calls (models/homes/sets.json).', 'export const HOME_SET_INFO = ' + json.dumps(S, sort_keys=True) + ';']
    open(os.path.join(T.ROOT, 'js/world/toolbox/city/home-models.js'), 'w').write('\n'.join(out) + '\n')


# ============================================================================================ one call for most houses
def flat(m, box, H, par=.55, col=None, kind='plaster'):
    """a flat roof behind a low parapet, its coping, a drain"""
    x0, x1, y0, y1 = box; c, mat, paint, _ = KIND[kind]; c = col or c; m.face([(x0, y0, H + .05), (x1, y0, H + .05), (x1, y1, H + .05), (x0, y1, H + .05)], Z, CONC, GR)
    for a, b, q, r in ((x0, x1, y1 - .22, y1), (x0, x1, y0, y0 + .22), (x0, x0 + .22, y0, y1), (x1 - .22, x1, y0, y1)): m.box(a, b, q, r, H, H + par, c, mat, paint=paint, skip='u')
    m.l < 2 and m.box(x0 - .04, x1 + .04, y1 - .26, y1 + .04, H + par, H + par + .06, '#d8d2c4', GR)


def openings(w, n, z, ww, wh, d, skip=(), margin=.9):
    if n <= 0: return []
    S = (w - 2 * margin) / n; return [O(-w / 2 + margin + S * (i + .5), z, ww, wh, d=d) for i in range(n) if not any(abs(-w / 2 + margin + S * (i + .5) - a) < b for a, b in skip)]


def dress(m, o, ws, trim, tp, sur, lit=None):
    """a window in its region's way"""
    if m.l == 2:      # far: the pane, its frame and (if it has them) the open shutters as flat cards
        m.face([(o.x0, -.02, o.z), (o.x1, -.02, o.z), (o.x1, -.02, o.z1), (o.x0, -.02, o.z1)], (0, 1, 0), GLASS, IR, 0, 1, .8 if m.r.random() < .12 else 0)
        if ws in ('shutter', 'plainsh'): [m.face([(a, .02, o.z), (b, .02, o.z), (b, .02, o.z1), (a, .02, o.z1)], (0, 1, 0), '#ffffff', WD, 2) for a, b in ((o.x0 - o.w / 2, o.x0), (o.x1, o.x1 + o.w / 2))]
        elif ws not in ('deep', 'grille'): m.face([(o.x0 - .1, .015, o.z - .08), (o.x1 + .1, .015, o.z - .08), (o.x1 + .1, .015, o.z), (o.x0 - .1, .015, o.z)], (0, 1, 0), trim, WD, tp)
        return
    m.nwin = getattr(m, 'nwin', 0) + 1
    if ws == 'shutter': T.window(m, o, 0, True, lit, sur, louvre=m.nwin <= 10 or m.l, b=.13)
    elif ws == 'plainsh': T.surround(m, o, 0, .1, .03, col=sur); glazing(m, o, 0, '#e8e2d2', 1, 2); T.shutters(m, o, 0, 'flat', False)
    elif ws == 'frame': T.surround(m, o, 0, .12, .04, col=sur); glazing(m, o, 0, '#e8e2d2', 2, 2, lit if lit is not None else (.8 if m.r.random() < .15 else 0))
    elif ws in ('deep', 'grille'):
        glazing(m, o, 0, trim, 1, 2 if o.w > .9 else 1, .8 if m.r.random() < .12 else 0)
        if ws == 'grille' and m.l < 2: [m.bar((o.x0 + o.w * i / 5, .02, o.z), (o.x0 + o.w * i / 5, .02, o.z1), .012, IRON, 4) for i in range(1, 5)]
    elif ws == 'sash': win(m, o, trim, tp, 3, 2, head=1)
    else: win(m, o, trim, tp, 1 if ws == 'case' else 0, 2)


def house(m, W, D, lift=0, floors=1, fh=2.9, wall='plaster', ground=None, roof_='gable', axis='x', pitch=.55, out=.45, gab=.3, rk='tile', rc=None, win_=None, ws='shutter', ww=1.0, wh=1.35, dx=0, dw=1.0, door='panel',
          dc=OAK, trim=WHITE, tp=0, sur=STONE, base=.35, bk=CONC, corner=None, gk=None, wd=None, y=0, hip=0, extras=(), H=None, chim=(), side_win=None, back_win=None, mono=.0, par=.55, edge=WHITE, ep=0, gw=False, steps=0):
    """a house: W along its front, D deep, floors of fh; win_ windows on the front per floor (a number, or a list from the ground up); ws: their way (shutter · plainsh · frame · deep · grille · sash · case · board);
    extras: chimney balcony wbalcony veranda porch gallery stoep stair dome arcade band quoins flowers awning shop"""
    if lift: L = lift; lift = 0; return lifted(m, L, W, D, lambda: house(m, W, D, 0, floors, fh, wall, ground, roof_, axis, pitch, out, gab, rk, rc, win_, ws, ww, wh, dx, dw, door, dc, trim, tp, sur, 0, bk, corner, gk, wd, y, hip, extras, H, chim, side_win, back_win, mono, par, edge, ep, gw, steps), y=y)
    B = (-W / 2, W / 2, y - D, y); H = H or floors * fh; d = wd or (.3 if wall in ('rubble', 'stone', 'adobe', 'inca', 'lime', 'white') else .12)
    half = (D if axis == 'x' else W) / 2; h = 0 if roof_ in ('flat', 'mono') else pitch * half
    nf = win_ if win_ is not None else max(1, round((W - 1.6) / 2.6)); nf = nf if isinstance(nf, (list, tuple)) else [nf] * floors; ns = side_win if side_win is not None else max(0, round((D - 2.4) / 3.4)); nb = back_win if back_win is not None else nf
    door_o = O(dx, .16 if base else .02, dw, 2.2 if dw < 1.3 else 2.6, rise=dw / 2 if door == 'arch' else 0, d=max(d, .14) if door != 'arch' else max(d, .3), door=1)
    P = {k: [] for k in 'fblr'}
    for i in range(floors):
        z = .95 if i == 0 else i * fh + .82; hh = wh if i < floors - 1 or floors == 1 else wh * .92
        P['f'] += openings(W, nf[i] if i < len(nf) else nf[-1], z, ww, hh, d, [(dx, dw / 2 + ww / 2 + .35)] if i == 0 else ())
        P['b'] += openings(W, (nb[i] if isinstance(nb, (list, tuple)) else nb) if i or not isinstance(nb, (list, tuple)) else nb[0], z, ww, hh, d)
        for k in 'lr': P[k] += openings(D, ns, z, ww * .9, hh, d)
    if 'shop' in extras: P['f'] = [o for o in P['f'] if o.z > 1.5] + [O(x, .45, min(2.4, W / 3), 2.15, d=.2, door=1) for x in (-W / 3.4, W / 3.4) if abs(x - dx) > dw]
    if 'arcade' in extras: P['f'] = [o for o in P['f'] if o.z > 1.5] + [O(-W / 2 + W * (i + .5) / max(2, round(W / 3.2)), 0, W / max(2, round(W / 3.2)) - .7, 3.2, W / max(2, round(W / 3.2)) / 2 - .35, d=2.0, door=1) for i in range(max(2, round(W / 3.2)))]; door_o = None
    if door_o: P['f'].append(door_o)
    kw = dict(out=out, gab=gab, rk=rk, rc=rc, hip=hip, edge=edge, ep=ep)
    if roof_ == 'hip' and not hip: kw['hip'] = min(W, D) / 2 * .98 if axis == 'x' else min(W, D) / 2 * .98
    if roof_ == 'pyramid': kw['hip'] = (W if axis == 'x' else D) / 2 - .01
    if ground and floors > 1:
        lo = {k: [o for o in L if o.z < fh] for k, L in P.items()}; up = {k: [o for o in L if o.z >= fh] for k, L in P.items()}
        vol(m, B, fh, ground, lo, base=base, bk=bk, corner=corner); vol(m, B, H, wall, up, h=h, axis=axis, base=0, z0=fh, corner=corner, gk=gk, mono=mono if roof_ == 'mono' else 0, **kw)
    else: vol(m, B, H, wall, P, h=h, axis=axis, base=base, bk=bk, corner=corner, gk=gk, mono=mono if roof_ == 'mono' else 0, **kw)
    if roof_ == 'flat': flat(m, B, H, par, kind=wall if wall in KIND else 'plaster')
    for k, L in P.items():
        with side(m, B, k):
            for o in L:
                if o.k.get('door') and o.w > 1.6 and o.rise: T.recess(m, o, W, '#ffffff', PL, 1); T.surround(m, o, 0, .3, .06, sur, sill=False, key=True); continue
                if o.k.get('door') and o.w > 1.6:
                    if 'shop' in extras: from_shop(m, [o])
                    else: m.face([(o.x0, -o.d + .01, o.z), (o.x1, -o.d + .01, o.z), (o.x1, -o.d + .01, o.z1), (o.x0, -o.d + .01, o.z1)], (0, 1, 0), '#1c1915', IR, ao=.4); m.l < 2 and m.box(o.x0 - .1, o.x1 + .1, -.02, .06, o.z1, o.z1 + .2, '#6b4f36', WD, skip='b')
                    continue
                if o.k.get('door'):
                    if door == 'arch': T.surround(m, o, 0, .2, .06, sur, sill=False, key=True); T.door(m, o, 0, dc, True)
                    elif door == 'board': entry(m, o, trim, tp, 2 if dc == W_ else 0, False, steps, dc)
                    else: entry(m, o, trim, tp, 2 if dc == W_ else 0, True, steps, dc)
                    continue
                dress(m, o, ws, trim, tp, sur)
                if 'flowers' in extras and m.l < 2 and o.z < 4 and k == 'f' and m.r.random() < .6: T.flowerbox(m, o.x, .2, o.z + .02, o.w)
    if gw and h > 1.6 and m.l < 2:
        for k in ('lr' if axis == 'x' else 'fb'):
            with side(m, B, k): o = O(0, H + .25, .7, min(1.0, h * .45), d=.08); m.face([(o.x0, .03, o.z), (o.x1, .03, o.z), (o.x1, .03, o.z1), (o.x0, .03, o.z1)], (0, 1, 0), GLASS, IR, 0, 1); m.box(o.x0 - .08, o.x1 + .08, 0, .05, o.z - .08, o.z1 + .08, trim, WD, skip='b') if m.l == 0 else None
    for e in extras: EXTRA.get(e, lambda *a: None)(m, dict(W=W, D=D, H=H, h=h, floors=floors, fh=fh, B=B, P=P, axis=axis, wall=wall, trim=trim, tp=tp, sur=sur, dx=dx, y=y, rk=rk, rc=rc))
    for cx, cy in chim: chimney(m, cx, cy, H, H + h + .6, 'plaster' if wall in ('plaster', 'white', 'lime') else 'brick' if wall == 'brick' else 'stone' if wall in ('stone', 'rubble', 'inca') else 'brick', .3)
    return B, P


def _balcony(m, c):
    if c['floors'] < 2: return
    for i in range(1, c['floors']):
        with side(m, c['B'], 'f'): [(T.balcony(m, o.x, o.z - .02, o.w + .8, 0, .7) if m.l < 2 else m.box(o.x - o.w / 2 - .4, o.x + o.w / 2 + .4, 0, .7, o.z - .15, o.z, STONE, GR)) for o in c['P']['f'] if abs(o.z - (i * c['fh'] + .82)) < .1 and abs(o.x) < c['W'] * .3][:1]


def _wbalcony(m, c):
    W, D, fh = c['W'], c['D'], c['fh']
    for i in range(1, c['floors']):
        z = i * fh; pc, pp = (W_, 2) if c['tp'] == 2 else ('#7a5c40', 0); m.box(-W / 2, W / 2, c['y'], c['y'] + 1.3, z - .12, z, '#6b4f36', WD); rail(m, -W / 2 + .05, W / 2 - .05, c['y'] + 1.25, z, 1.0, pc, .14, paint=pp)
        if m.l < 2: [m.line([(x, c['y'] + .02, z - .9), (x, c['y'] + 1.2, z - .14)], .05, '#5f4632', 4, mat=WD) for x in (-W / 2 + .3, W / 2 - .3)]


def _gallery(m, c):
    _wbalcony(m, c); W, D, fh = c['W'], c['D'], c['fh']
    for k in 'lr':
        with side(m, c['B'], k): z = fh; m.box(-D / 2, D / 2, 0, 1.0, z - .12, z, '#6b4f36', WD); rail(m, -D / 2 + .05, D / 2 - .05, .95, z, 1.0, '#7a5c40', .14)


def _veranda(m, c, d=2.2, lace_=False, h=2.6):
    W, y = c['W'], c['y']; slab(m, [(-W / 2 - .1, y + d + .2, h - .05), (W / 2 + .1, y + d + .2, h - .05), (W / 2 + .1, y, h + .45), (-W / 2 - .1, y, h + .45)], .06, W_ if c['rk'] == 'tin' else ROOF[c['rk']][0], ROOF[c['rk']][1], 3 if c['rk'] == 'tin' else 0)
    m.box(-W / 2, W / 2, y, y + d, -.5, .3, '#8a7a66', GR, skip='u'); n = max(2, round(W / 2.6))
    for i in range(n + 1): x = -W / 2 + .15 + (W - .3) * i / n; m.box(x - .07, x + .07, y + d - .15, y + d - .01, .3, h - .05, c['trim'], WD, skip='u', paint=c['tp'])
    lace_ and lace(m, -W / 2, W / 2, y + d - .08, h - .1, int(W * 3), .14, c['trim'])


def _porch(m, c):
    x, y = c['dx'], c['y']; slab(m, [(x - 1.2, y + 1.5, 2.55), (x + 1.2, y + 1.5, 2.55), (x + 1.2, y, 2.85), (x - 1.2, y, 2.85)], .06, ROOF[c['rk']][0] if not c['rc'] else c['rc'], ROOF[c['rk']][1], ROOF[c['rk']][2]); [m.box(q - .06, q + .06, y + 1.3, y + 1.42, 0, 2.55, c['trim'], WD, skip='u', paint=c['tp']) for q in (x - 1.05, x + 1.05)]; m.box(x - 1.2, x + 1.2, y, y + 1.5, -.5, .18, CONC, GR, skip='u')


def _stoep(m, c): W, y = c['W'], c['y']; m.box(-W / 2, W / 2, y, y + 1.8, -.8, .38, '#8f857a', BL, skip='bu'); m.box(-W / 2 - .02, W / 2 + .02, y, y + 1.85, .38, .43, '#a59a8a', GR, skip='bu')


def _stair(m, c):
    """an outside stair up the side to the upper floor's door"""
    if c['floors'] < 2: return
    fh, D = c['fh'], c['D']
    with side(m, c['B'], 'r'):
        n = 12; [m.box(-D / 2 + .2 + i * .28, -D / 2 + .48 + i * .28, 0, 1.0, -.3, fh * (i + 1) / n, W_ if c['wall'] in ('white', 'plaster', 'lime') else '#9a9286', PL if c['wall'] in ('white', 'plaster', 'lime') else BL, paint=1 if c['wall'] in ('white', 'plaster') else 0, skip='u') for i in range(n)]
        m.box(-D / 2 + .2, -D / 2 + .2 + 12 * .28, .9, 1.02, fh * .1, fh + .9, W_, PL, paint=1); m.box(-D / 2 + 3.6, -D / 2 + 4.8, 0, 1.0, -.3, fh, W_, PL, paint=1); o = O(-D / 2 + 4.2, fh + .02, .9, 2.0, d=.15); entry(m, o, WHITE, 0, 2, False)


def _band(m, c):
    for i in range(1, c['floors']):
        for k in 'fblr':
            w = c['W'] if k in 'fb' else c['D']
            with side(m, c['B'], k): m.box(-w / 2 - .02, w / 2 + .02, 0, .07, i * c['fh'] - .1, i * c['fh'] + .08, c['sur'], GR, skip='b')


def _quoins(m, c):
    if m.l == 2: return
    for k in 'fb':
        with side(m, c['B'], k):
            for s in (-1, 1):
                for j in range(int(c['H'] / .55)): z = .3 + j * .55; a, b = sorted((s * c['W'] / 2, s * (c['W'] / 2 - (.55 if j % 2 else .35)))); m.box(a, b, 0, .04, z, z + .5, c['sur'], GR, skip='b')


def _awning(m, c):
    with side(m, c['B'], 'f'): T.awning(m, -c['W'] / 2 + .3, c['W'] / 2 - .3, 3.25, 1.4, .5)


def _dome(m, c):
    """a white dome on a drum, a cross; blue if the trims say so"""
    W, D, H, y = c['W'], c['D'], c['H'], c['y']; cx, cy = 0, y - D / 2; r = min(W, D) * .32; n = 14 if m.l == 0 else 8
    m.bar((cx, cy, H - .2), (cx, cy, H + .9), r, W_, n, mat=PL, paint=1); k = 5 if m.l == 0 else 3
    for j in range(k):
        a, b = math.pi / 2 * j / k, math.pi / 2 * (j + 1) / k
        for i in range(n): t, u = math.tau * i / n, math.tau * (i + 1) / n; P = lambda t, a: (cx + math.cos(t) * r * math.cos(a), cy + math.sin(t) * r * math.cos(a), H + .9 + r * math.sin(a)); m.face([P(t, a), P(u, a), P(u, b), P(t, b)], (math.cos((t + u) / 2), math.sin((t + u) / 2), math.sin(a)), W_, PL, 3)
    m.box(-.03, .03, cy - .03, cy + .03, H + .9 + r, H + 1.9 + r, IRON); m.box(-.25, .25, cy - .03, cy + .03, H + 1.55 + r, H + 1.62 + r, IRON)


EXTRA = {'balcony': _balcony, 'wbalcony': _wbalcony, 'gallery': _gallery, 'veranda': _veranda, 'lace': lambda m, c: _veranda(m, c, 2.3, True), 'porch': _porch, 'stoep': _stoep, 'stair': _stair, 'band': _band, 'quoins': _quoins, 'awning': _awning, 'dome': _dome}


def bell(m, x, y, H, w=1.6, h=2.2, col=W_, paint=1):
    """a bell gable on a roof's end"""
    m.box(x - w / 2, x + w / 2, y - .35, y, H, H + h, col, PL, paint=paint); o = O(x, H + .4, w * .5, h * .55, w * .25, d=.4); m.face([(o.x0, y - .36, o.z), (o.x1, y - .36, o.z), (o.x1, y - .36, o.z1), (o.x0, y - .36, o.z1)], (0, 1, 0), '#2a2622'); m.l < 2 and m.ball((x, y - .18, H + .9), .22, '#6f5a3a', 1.2, 8, 4, gloss=.4)


# ============================================================================================ quick registration, and buildings every region has
def reg(key, name, cls, W, D, fn=None, rare=.05, role=None, ell=0, Hm=None, _d=None, **kw):
    kw = {**(_d or {}), **kw}   # (a region's defaults, which what the call says overrides)
    """a model from house(): W, D and the keywords; fn(m) adds what is the region's own"""
    floors, fh, roof_ = kw.get('floors', 1), kw.get('fh', 2.9), kw.get('roof_', 'gable'); half = (D if kw.get('axis', 'x') == 'x' else W) / 2
    Hh = Hm or kw.get('H') or floors * fh; Hh += 0 if roof_ in ('flat', 'mono') else kw.get('pitch', .55) * half
    def f(m): house(m, W, D, **kw); fn and fn(m)
    f.__name__ = f'{key}_{name}'; kit(key, W, D, round(Hh + .4, 1), floors, cls, rare=rare, **({'role': role} if role else {}), **({'ell': 1} if ell else {}))(f); return f


def model(key, name, cls, W, D, H, floors=1, **meta):
    """a model drawn by hand: @model('jv', 'jinja', 'centre', 6, 8, 7) def _(m): …"""
    def add(fn): fn.__name__ = f'{key}_{name}'; kit(key, W, D, H, floors, cls, **meta)(fn); return fn
    return add


def gambrel(m, box, H, h1, h2, axis='x', out=.35, rk='tin', rc=None, edge=WHITE):
    """a barn's roof: steep below, shallow above"""
    x0, x1, y0, y1 = box; col, mat, paint, t = ROOF[rk]; col = rc or col
    if axis == 'x': half, c = (y1 - y0) / 2, (y0 + y1) / 2; F = lambda u, v, z: (u, c + v, z); a, b = x0, x1
    else: half, c = (x1 - x0) / 2, (x0 + x1) / 2; F = lambda u, v, z: (c + v, u, z); a, b = y0, y1
    k = half * .42
    for q in (1, -1): slab(m, [F(a - .2, q * (half + out), H - out), F(b + .2, q * (half + out), H - out), F(b + .2, q * k, H + h1), F(a - .2, q * k, H + h1)], t, col, mat, paint, edge); slab(m, [F(a - .2, q * k, H + h1), F(b + .2, q * k, H + h1), F(b + .2, 0, H + h1 + h2), F(a - .2, 0, H + h1 + h2)], t, col, mat, paint, edge)


def barn(m, W, D, H=4.2, kind='redboard', rk='tin', rc=None, door=True, gam=False, pitch=.6, loft=True, axis='y', base=.3, bk=CONC):
    """a barn: its big doors at the gable end, a loft door above"""
    B = (-W / 2, W / 2, -D, 0); d = O(0, .02, min(3.6, W * .42), min(3.4, H * .78), d=.1, door=1); P = {'f': [d] + ([O(0, H + .4, 1.2, 1.3, d=.08, door=1)] if loft else []), 'l': openings(D, max(1, round(D / 4)), 1.6, .9, .7, .08), 'r': openings(D, max(1, round(D / 4)), 1.6, .9, .7, .08)}
    if gam: vol(m, B, H, kind, P, h=0, base=base, bk=bk); gambrel(m, B, H, W * .32, W * .16, 'y', rk=rk, rc=rc); [skin_g(m, B, k, W, H, W * .32, W * .16, kind) for k in 'fb']
    else: vol(m, B, H, kind, P, h=pitch * W / 2, axis=axis, out=.35, gab=.3, base=base, bk=bk, rk=rk, rc=rc)
    with side(m, B, 'f'):
        m.face([(d.x0, -.09, d.z), (d.x1, -.09, d.z), (d.x1, -.09, d.z1), (d.x0, -.09, d.z1)], (0, 1, 0), '#1a1712', IR); m.box(d.x0, d.x1, .02, .08, d.z, d.z1, KIND[kind][0] if kind in KIND else W_, KIND[kind][1] if kind in KIND else WD, paint=KIND[kind][2] if kind in KIND else 0) if door else None
        m.l < 2 and [m.box(d.x0, d.x1, .08, .11, z, z + .14, WHITE, WD, skip='b') for z in (d.z + .1, (d.z + d.z1) / 2, d.z1 - .2)] and m.l == 0 and [m.line([(d.x0 + .1, .1, d.z + .2), (d.x1 - .1, .1, d.z1 - .3)], .05, WHITE, 4, mat=WD)]
        loft and m.box(-.6, .6, .02, .07, H + .4, H + 1.7, W_, WD, paint=2)
    for k in 'lr':
        with side(m, B, k): [win(m, o, WHITE, 0, 1, 1) for o in P[k]]


def skin_g(m, B, k, W, H, h1, h2, kind):
    with side(m, B, k): q = W / 2 * .42; skin(m, W, [(-W / 2, H), (-q, H + h1), (0, H + h1 + h2), (q, H + h1), (W / 2, H)], [], kind, H - .01)


def church(m, W, D, wall='white', rk='tile', rc=None, tower='front', th=None, spire=0, dome=False, sur=STONE, dc=OAK, base=.4, pitch=.5, win_h=2.2, arch=True, tcol=None, wk=None, belfry=True):
    """a village church: nave, its door at the front, tall windows down the sides; a tower in front or at the side, a bell gable, or a dome"""
    B = (-W / 2, W / 2, -D, -(2.6 if tower == 'front' else 0)); y1 = B[3]; Hn = max(5.5, W * .7); n = max(2, round(D / 3.6)); S = [O(-D / 2 + D * (i + .5) / n, 1.8, .95, win_h, .47 if arch else 0, d=.3) for i in range(n)]
    d = O(0, .3, 1.6, 3.0, .8 if arch else 0, d=.4, door=1); P = {'l': S, 'r': S, 'b': [O(0, 2.5, 1.2, 1.6, .6 if arch else 0, d=.3)], 'f': [] if tower == 'front' else [d, O(0, Hn - .6, 1.0, 1.0, .5, d=.25)]}
    vol(m, B, Hn, wall, P, h=0 if dome else pitch * W / 2, axis='y', out=.4, gab=.35, base=base, rk=rk, rc=rc, edge=KIND[wall][0] if wall in KIND else WHITE)
    for k, L in P.items():
        with side(m, B, k):
            for o in L:
                if o.k.get('door'): T.surround(m, o, 0, .25, .06, sur, sill=False, key=arch); T.door(m, o, 0, dc, True)
                elif m.l == 2: m.face([(o.x0, -.02, o.z), (o.x1, -.02, o.z), (o.x1, -.02, o.z1 - o.rise * .3), (o.x0, -.02, o.z1 - o.rise * .3)], (0, 1, 0), GLASS, IR, 0, 1)
                else: T.surround(m, o, 0, .15, .04, sur); glazing(m, o, 0, '#4d3626', 2, 2, .0, False)
    if dome: _dome(m, dict(W=W, D=D, H=Hn, y=y1))
    if tower in ('front', 'side'):
        tw = max(2.8, W * .38); th = th or Hn + 6; x = 0 if tower == 'front' else W / 2 + tw / 2 - .1; ty1 = 0 if tower == 'front' else -D * .25; TB = (x - tw / 2, x + tw / 2, ty1 - tw, ty1); tk = wk or wall
        tp = {'f': [d if tower == 'front' else O(0, 1.4, .5, 1.1, .25, d=.25), O(0, th * .55, .55, 1.2, .27, d=.25)]}; bel = O(0, th - 2.2, tw * .4, 1.6, tw * .2, d=.5)
        if belfry: tp = {k: tp.get(k, []) + [bel] for k in 'fblr'}
        vol(m, TB, th, tk, tp, base=base)
        m.face([(TB[0], TB[2], th - .03), (TB[1], TB[2], th - .03), (TB[1], TB[3], th - .03), (TB[0], TB[3], th - .03)], (0, 0, -1), '#3a342c', IR)      # the belfry's ceiling (from below, through its arches, the sky showed) [route QC]
        for k, L in tp.items():
            with side(m, TB, k):
                for o in L:
                    if o.k.get('door'): T.surround(m, o, 0, .25, .06, sur, sill=False, key=arch); T.door(m, o, 0, dc, True)
                    elif o is bel: m.face([(o.x0, -o.d + .05, o.z), (o.x1, -o.d + .05, o.z), (o.x1, -o.d + .05, o.z1), (o.x0, -o.d + .05, o.z1)], (0, 1, 0), '#221f1b', IR); T.surround(m, o, 0, .12, .04, sur, sill=False)
                    elif m.l == 2: m.face([(o.x0, -.02, o.z), (o.x1, -.02, o.z), (o.x1, -.02, o.z1), (o.x0, -.02, o.z1)], (0, 1, 0), GLASS, IR, 0, 1)
                    else: T.surround(m, o, 0, .1, .03, sur); glazing(m, o, 0, '#4d3626', 0, 1)
        m.l < 2 and [m.box(TB[0] - .08, TB[1] + .08, TB[2] - .08, TB[3] + .08, z, z + .16, sur, GR) for z in (th - .2, th * .5)]
        cx, cy = x, ty1 - tw / 2; tc = tcol or ROOF[rk][0]
        if spire: [slab(m, [(*a, th), (*b, th), (cx, cy, th + spire)], .06, rc or tc, ROOF[rk][1], ROOF[rk][2]) for a, b in zip(*(lambda C: (C, C[1:] + C[:1]))([(TB[0] - .15, TB[3] + .15), (TB[1] + .15, TB[3] + .15), (TB[1] + .15, TB[2] - .15), (TB[0] - .15, TB[2] - .15)]))]
        else: flat(m, TB, th, .5, kind=tk if tk in KIND else 'plaster')
        m.box(cx - .04, cx + .04, cy - .04, cy + .04, th + spire, th + spire + 1.3, IRON); m.box(cx - .35, cx + .35, cy - .03, cy + .03, th + spire + .8, th + spire + .88, IRON)
    elif tower == 'bell': bell(m, 0, y1, Hn + pitch * W / 2 * .6, 2.0, 2.6, KIND[wall][0] if wall in KIND else W_, KIND[wall][2] if wall in KIND else 0)


def lifted(m, L, W, D, fn, posts=None, col='#6b5a48', mat=WD, y=0):
    """a building on posts or stumps L high: fn draws it as if on the ground"""
    with moved(m, lambda q: (q[0], q[1], q[2] + L), lambda n: n): fn()
    P = posts or [(x, yy) for x in (-W / 2 + .2, 0, W / 2 - .2) for yy in (y - .2, y - D / 2, y - D + .2)]
    for x, yy in P: m.box(x - .12, x + .12, yy - .12, yy + .12, -.6, L + .05, col, mat, skip='u')


def granary(m, W, D, H, L=1.2, kind='timber', rk='slate', rc=None, stones=True, pitch=.7, axis='x', pillars=None):
    """a store on pillars with flat stones on top against the mice (hórreo, raccard, stabbur)"""
    P = pillars or [(-W / 2 + .3, -.3), (W / 2 - .3, -.3), (-W / 2 + .3, -D + .3), (W / 2 - .3, -D + .3)]
    for x, y in P:
        m.box(x - .2, x + .2, y - .2, y + .2, -.5, L - .25, '#9a9488', GR, skip='u')
        stones and m.box(x - .42, x + .42, y - .42, y + .42, L - .25, L - .08, '#8f8a80', GR)
    B = (-W / 2, W / 2, -D, 0); o = O(0, L + .1, .8, 1.6, d=.08, door=1); vol(m, B, L + H, kind, {'f': [o]}, h=pitch * (D if axis == 'x' else W) / 2, axis=axis, out=.5, gab=.35, base=0, z0=L, rk=rk, rc=rc, edge='#5a4433')
    with side(m, B, 'f'): m.face([(o.x0, -.06, o.z), (o.x1, -.06, o.z), (o.x1, -.06, o.z1), (o.x0, -.06, o.z1)], (0, 1, 0), '#3a2c20', WD)
    m.box(-W / 2 - .05, W / 2 + .05, -D - .05, .05, L - .08, L + .02, '#6b4f36', WD); m.l < 2 and m.box(-.6, .6, .1, 1.1, -.5, L - .4, '#9a9488', GR, skip='u')


def shopfront(W, z=.4):
    """openings for a shop's ground floor: two windows and the door"""
    return [O(-W / 4 - .2, z + .2, W / 2 - 1.2, 2.0, d=.2, door=1), O(W / 4 + .4, z + .2, W / 2 - 1.6, 2.0, d=.2, door=1)]


def from_shop(m, L, y=0, lit=.2):
    """shop windows: big panes in white frames, the room behind"""
    for o in L:
        glazing(m, o, y, '#e9e4d6', 0 if o.w > 2 else 1, max(1, round(o.w / 1.5)), lit, False)
        if m.l < 2: m.box(o.x0 - .1, o.x1 + .1, y - .02, y + .05, o.z - .1, o.z, WHITE, WD, skip='b'); [m.box(x - .07, x + .07, y - .02, y + .05, o.z, o.z1, WHITE, WD, skip='bu') for x in (o.x0, o.x1)]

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
KIND = {'zinc': (W_, ZN, 1, None), 'board': (W_, WD, 1, None), 'lap': (W_, IR, 1, .2), 'shingle': ('#8a7560', IR, 0, 'sh'), 'plaster': (W_, PL, 1, None), 'stone': ('#9a9488', IN, 0, None), 'block': ('#9d968a', BL, 0, None),
        'brick': ('#b98e74', BR, 0, None), 'wood': ('#8a6240', WD, 0, None), 'dark': ('#5a4433', WD, 0, None), 'concrete': (CONC, GR, 0, None), 'iron': ('#a3a8a8', ZN, 0, None)}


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
    """a roof's plane: its corners as seen from above (any order that goes round), thick, its edge boards and the boards seen from below"""
    P = [Vector(p) for p in P]; n = (P[1] - P[0]).cross(P[2] - P[0]).normalized(); n = -n if n.z < 0 else n; up = [p + n * t for p in P]
    m.face(up, n, col, mat, paint); m.face(P, -n, under, WD)
    c = sum(P, Vector()) / len(P)
    if m.l < 2: [m.face([a, b, b + n * t, a + n * t], ((a + b) / 2 - c) - n * ((a + b) / 2 - c).dot(n), edge, WD, ep) for a, b in zip(P, P[1:] + P[:1])]


def roof(m, box, H, h, axis='x', out=.45, gab=.3, kind='tin', edge=WHITE, ep=0, hip=0):
    """a pitched roof over a volume. axis: the way its ridge runs; hip: how far the ridge is drawn in at each end; kind tin | shingle | tile"""
    x0, x1, y0, y1 = box; col, mat, paint = {'tin': (W_, ZN, 3), 'shingle': ('#6f5c49', WD, 0), 'tile': ('#a5694a', T.TI, 0)}[kind]; k = dict(col=col, mat=mat, paint=paint, edge=edge, ep=ep)
    if axis == 'x': half, cm = (y1 - y0) / 2, (y0 + y1) / 2; F = lambda u, v, z: (u, cm + v, z); a, b = x0, x1
    else: half, cm = (x1 - x0) / 2, (x0 + x1) / 2; F = lambda u, v, z: (cm + v, u, z); a, b = y0, y1
    s = h / half; e = H - out * s; g = gab if not hip else out; A, B = a - g, b + g; Ra, Rb = (A, B) if not hip else (a + hip, b - hip)
    for q in (1, -1): slab(m, [F(A, q * (half + out), e), F(B, q * (half + out), e), F(Rb, 0, H + h), F(Ra, 0, H + h)], **k)
    if hip:
        for u, r in ((A, Ra), (B, Rb)): slab(m, [F(u, half + out, e), F(u, -half - out, e), F(r, 0, H + h)], **k)
    if m.l < 2 and kind == 'tin':
        for q in (1, -1): m.face([F(Ra, 0, H + h + .15), F(Rb, 0, H + h + .15), F(Rb, q * .2, H + h + .15 - .2 * s), F(Ra, q * .2, H + h + .15 - .2 * s)], F(0, q * s, 1) if 0 else (0, q * s, 1) if axis == 'x' else (q * s, 0, 1), W_, IR, 3, .15)
    if m.l == 0:       # gutters and what they run into
        for q in (1, -1): p0, p1 = F(A + .05, q * (half + out + .05), e + .02), F(B - .05, q * (half + out + .05), e + .02); m.bar(p0, p1, .05, ZINC, 5, gloss=.3)


def vol(m, box, H, kind='zinc', ops=None, h=0, axis='x', base=.35, corner=None, z0=-1.2, gk=None, skip='', bk=CONC, **r):
    """a volume: four walls with their openings (ops {'f': […], 'b': …}), gables, its foot, its roof. Returns the openings' sides for dressing"""
    ops = ops or {}; x0, x1, y0, y1 = box; W, D = x1 - x0, y1 - y0
    for k in 'fblr':
        if k in skip: continue
        w = W if k in 'fb' else D; g = h and not r.get('hip') and ((axis == 'x') == (k in 'lr')); line = [(-w / 2, H), (0, H + h), (w / 2, H)] if g else [(-w / 2, H), (w / 2, H)]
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
    if h: roof(m, box, H, h, axis, **r)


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
    """cls: house · row (wall to wall too) · out (shed, barn) · centre (one to a village) · yard (what stands round a house)"""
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


def listed():
    """js/world/toolbox/city/home-models.js: what the game and the checks need to know of every model without loading it"""
    D = os.path.join(T.ROOT, 'models/homes'); out = ['// Generated by tools/blender/homes (homelib.listed): the free-standing houses, by set. w along the road, d deep, h high (m); cls: house · row (stands wall to wall too) ·',
        '// out (shed, barn) · centre (one to a village) · yard (what stands round a house); ell: an L-shaped plan; rare: 0 often … 1 seldom; tri: triangles by distance.', 'export const HOME_MODELS = {']
    for f in sorted(os.listdir(D)):
        if f.endswith('.json'):
            for n, a in json.load(open(os.path.join(D, f)))['assets'].items(): out.append(f"  {n}: " + json.dumps({'set': f[6:-5], 'cls': a['cls'], 'w': a['w'], 'd': a['d'], 'h': a['h'], 'floors': a['floors'], **({'ell': 1} if a.get('ell') else {}), 'rare': a.get('rare', .05), 'tri': a['triangles']}) + ',')
    open(os.path.join(T.ROOT, 'js/world/toolbox/city/home-models.js'), 'w').write('\n'.join(out) + '\n};\n')

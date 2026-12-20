"""The front row's building kit: houses with real depth — openings cut into the walls, frames, shutters, sills, balconies, shopfronts, verandas,
tiled and iron roofs with eaves — built from a few lines of layout each (fronts.py), at three explicit LODs, with baked occlusion (Blender's ray tree).
[route polish 4, 17 Dec 2026]

Axes: Blender's (Z up, metres); the front faces +Y, the origin is the middle of the plan on the ground. Walls run below the ground (a plinth of 1 m).
A facade is written as text, a floor a string from the ground up, a letter a bay:
    w window · W wide window · t tall (French) window · d door · D double door · g garage or barn door · s shopfront · a open arch (dark) · A glazed arch
    b balcony door with a balcony · B a balcony along the whole floor (windows behind) · v small vent window · . blank wall
Each corner carries: position, normal, colour, the trim sheet's cell and stain (osTrim), and `fx`: 0 plain · 1 takes the instance's colour · 2 the same,
in clapboards · 3 the same, in upright boards · 4 corrugated iron · 5 boards, own colour · 6 iron that takes the roof colour… · 8–255 a window pane (its
number, for which are lit at night).
"""
import base64, json, math, os, random, struct
import bpy   # noqa: F401  (brings mathutils)
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CELL = dict(none=0, brick=1, sandstone=2, plaster=3, timber=4, pantile=5, slate=6, stone=15)
GLASS, SHOP, DARK = '#46525c', '#6f6a5c', '#23262a'
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def shade(h, k): return tuple(min(1, c * k) for c in (rgb(h) if isinstance(h, str) else h))


class M:
    def __init__(s, lod, seed=1): s.l, s.f, s.r, s.pane = lod, [], random.Random(seed), 8
    def quad(s, pts, n, col, cell=0, fx=0, stain=None):
        p = [Vector(q) for q in pts]; N = (p[1] - p[0]).cross(p[2] - p[0]); n = Vector(n)
        if N.length < 1e-7 and len(p) > 3: N = (p[2] - p[0]).cross(p[3] - p[0])
        if N.length < 1e-7: return
        if N.dot(n) < 0: p.reverse(); N = -N
        s.f.append((p, N.normalized(), rgb(col) if isinstance(col, str) else col, CELL[cell] if isinstance(cell, str) else cell, fx, stain))
    def box(s, x0, x1, y0, y1, z0, z1, col, cell=0, fx=0, skip=''):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        for k, q, n in (('f', [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)), ('b', [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
                        ('l', [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)), ('r', [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
                        ('t', [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)), ('u', [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1))):
            if k not in skip: s.quad(q, n, col, cell, fx)
    def bar(s, a, b, r, col, n=5, fx=0):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); v = d.cross(u)
        P = [u * math.cos(2 * math.pi * i / n) * r + v * math.sin(2 * math.pi * i / n) * r for i in range(n)]
        for i in range(n): p, q = P[i], P[(i + 1) % n]; s.quad([a + p, a + q, b + q, b + p], p + q, col, 0, fx)
    def ball(s, c, r, col, n=6, sq=1):
        P = lambda i, j: (c[0] + r * math.cos(2 * math.pi * i / n) * math.cos(math.pi * (j / 4 - .5)), c[1] + r * math.sin(2 * math.pi * i / n) * math.cos(math.pi * (j / 4 - .5)), c[2] + r * sq * math.sin(math.pi * (j / 4 - .5)))
        for i in range(n):
            for j in range(4): q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; m = sum((Vector(x) for x in q), Vector()) / 4; s.quad(q if j else [q[0], q[2], q[3]], m - Vector(c), col)


class Face:
    """One wall: u runs along it, z up, o outward."""
    def __init__(s, m, O, u, n, L): s.m, s.O, s.u, s.n, s.L = m, Vector(O), Vector(u), Vector(n), L
    def P(s, u, z, o=0): q = s.O + s.u * u + s.n * o; return (q.x, q.y, z)
    def q(s, u0, u1, z0, z1, o, col, cell=0, fx=0, stain=None): s.m.quad([s.P(u0, z0, o), s.P(u1, z0, o), s.P(u1, z1, o), s.P(u0, z1, o)], s.n, col, cell, fx, stain)
    def bx(s, u0, u1, z0, z1, o0, o1, col, cell=0, fx=0, back=False):
        s.q(u0, u1, z0, z1, o1, col, cell, fx); U, N, Z = s.u, s.n, Vector((0, 0, 1))
        for uu, sg in ((u0, -1), (u1, 1)): s.m.quad([s.P(uu, z0, o0), s.P(uu, z0, o1), s.P(uu, z1, o1), s.P(uu, z1, o0)], U * sg, col, cell, fx)
        for zz, sg in ((z0, -1), (z1, 1)): s.m.quad([s.P(u0, zz, o0), s.P(u1, zz, o0), s.P(u1, zz, o1), s.P(u0, zz, o1)], Z * sg, col, cell, fx)
        if back: s.m.quad([s.P(u0, z0, o0), s.P(u1, z0, o0), s.P(u1, z1, o0), s.P(u0, z1, o0)], -N, col, cell, fx)
    def bar(s, a, b, r, col, n=4): s.m.bar(s.P(*a), s.P(*b), r, col, n)


DEF = dict(wall='#efe6d6', cell='plaster', fx=1, base=None, baseH=.6, fh=3.0, win=(1.05, 1.45, .9), wide=(2.1, 1.5, .85), tall=(1.15, 2.2, .06), bars=(2, 2), frame='#f4f1e8', shut=None, shutw='leaf',
           sur=None, surW=.13, sill='#d8d2c4', door='#5b4030', doorW=1.05, doorH=2.15, barn='#6b5138', shop='#2f5f48', awn=None, sign=None, rail='iron', railc='#2b2c2e', rev=.16, flowers=False,
           curtain=.5, ground=None, archc=None, string=None, cornice=None, quoins=None, lintel=None)


def opening(F, S, k, u, z, fl):
    """→ (u0, u1, z0, z1, arch) and draws what fills it."""
    m, l = F.m, F.m.l
    w, h, s0 = dict(w=S['win'], W=S['wide'], t=S['tall'], b=S['tall'], v=(.6, .5, 1.6), d=(S['doorW'], S['doorH'], .02), D=(1.7, 2.4, .02), g=(2.6, 2.5, .02), a=(2.3, 2.6, 0), A=(1.2, 2.2, .3))[k]
    h = min(h, S['fh'] - s0 - .28); u0, u1, z0, z1 = u - w / 2, u + w / 2, z + s0, z + s0 + h; arch = k in 'aA' or (k in 'dD' and S.get('archDoor')); rise = min(w / 2, .55 * w) if arch else 0
    glaz = k in 'wWtbvA'; dep = S['rev'] if k != 'a' else 1.6; o = -dep if l == 0 else (.03 if l == 1 else .07); col = {'d': S['door'], 'D': S['door'], 'g': S['barn']}.get(k, GLASS)
    if l == 0 or k == 'a' and l == 1:
        if l == 1: o = .02; col = DARK
        n = 6 if arch else 0; zt = z1 - rise
        if l == 0:
            wc = S['sur'] or S['wall']; fx = 0 if S['sur'] else S['fx'] if S['fx'] in (1,) else 0; cw = shade(wc, .93)
            for uu, sg in ((u0, 1), (u1, -1)): m.quad([F.P(uu, z0, 0), F.P(uu, z0, o), F.P(uu, zt, o), F.P(uu, zt, 0)], F.u * sg, cw, 0, fx)
            m.quad([F.P(u0, z0, 0), F.P(u1, z0, 0), F.P(u1, z0, o), F.P(u0, z0, o)], (0, 0, 1), cw, 0, fx)
            if not arch: m.quad([F.P(u0, z1, 0), F.P(u1, z1, 0), F.P(u1, z1, o), F.P(u0, z1, o)], (0, 0, -1), cw, 0, fx)
            else:
                A = [(u - math.cos(math.pi * i / n) * w / 2, zt + math.sin(math.pi * i / n) * rise) for i in range(n + 1)]
                for (a, b), (c, d) in zip(A, A[1:]): m.quad([F.P(a, b, 0), F.P(c, d, 0), F.P(c, d, o), F.P(a, b, o)], (0, 0, -1), cw, 0, fx)
        if k == 'a': F.q(u0, u1, z0, z1, o, DARK)
    if k == 'a': return u0, u1, z0, z1, rise
    fx = 0
    if glaz: m.pane += 1; fx = 8 + (m.pane * 37) % 240
    if l and arch and not glaz: pass
    F.q(u0, u1, z0, z1, o, col, 0, fx if glaz else (5 if k in 'gD' else 0), 255 if glaz else None)
    if glaz and l == 0:
        c, (nx, ny) = S['frame'], S['bars'] if k != 'v' else (1, 1); nx = nx * 2 if k == 'W' else nx; t = .055
        e = o + .05
        for a, b, p, q in ((u0, u0 + t, z0, z1), (u1 - t, u1, z0, z1), (u0 + t, u1 - t, z0, z0 + t), (u0 + t, u1 - t, z1 - t, z1)): F.q(a, b, p, q, e, c)
        for i in range(1, nx): x = u0 + w * i / nx; F.bx(x - .03, x + .03, z0 + t, z1 - t, o, e + .015, c)
        for j in range(1, ny): y = z0 + h * j / ny; F.q(u0 + t, u1 - t, y - .022, y + .022, e, c)
        if m.r.random() < S['curtain']:
            cc = m.r.choice(('#d9d4c6', '#cfc6b4', '#c8ccd0')); g = w * m.r.choice((.2, .28)); F.q(u0 + t, u0 + g, z0 + t, z1 - t, o + .02, cc); F.q(u1 - g, u1 - t, z0 + t, z1 - t, o + .02, cc)
    if glaz and l == 1: F.q(u - .04, u + .04, z0, z1, o + .02, S['frame']); F.q(u0, u1, z0 + h * .5 - .03, z0 + h * .5 + .03, o + .02, S['frame'])
    if k in 'dD' and l == 0:   # panels, a handle, a light over the door
        half = [(u0, u1)] if k == 'd' else [(u0, u - .01), (u + .01, u1)]; dc = shade(col, .78)
        for a, b in half:
            for p, q in ((.15, .85), (1.0, z1 - z0 - .18 - rise * .6)): F.bx(a + .13, b - .13, z0 + p, z0 + q, o, o + .035, shade(col, 1.12))
        F.bx(u + (w * .34 if k == 'd' else .06), u + (w * .34 if k == 'd' else .06) + .05, z0 + .95, z0 + 1.15, o, o + .08, '#c9b37a')
    if k == 'g' and l == 0:
        for i in range(1, 4): F.bx(u0 + .05, u1 - .05, z0 + h * i / 4 - .05, z0 + h * i / 4 + .05, o, o + .05, shade(col, .8))
    if S['sur'] and l < 2:
        t, c, p = S['surW'], S['sur'], .05; B = F.bx if l == 0 else (lambda a, b, q, r, _, o1, cc, *z: F.q(a, b, q, r, .025, cc))
        B(u0 - t, u0, z0, z1 + (0 if arch else t), 0, p, c); B(u1, u1 + t, z0, z1 + (0 if arch else t), 0, p, c); not arch and B(u0, u1, z1, z1 + t, 0, p, c)
    if S['lintel'] and l == 0: F.bx(u0 - .18, u1 + .18, z1 + .02, z1 + .24, 0, .05, S['lintel'])
    if k in 'wWA' and S['sill'] and l == 0: F.bx(u0 - .1, u1 + .1, z0 - .09, z0, 0, .12, S['sill'])
    if S['shut'] and k in 'wtb' and l < 2:
        sw = w / 2 + .02; c = S['shut']
        for a in (u0 - sw - .05, u1 + .05):
            if l == 0:
                F.bx(a, a + sw, z0, z1, .01, .06, c)
                if S['shutw'] == 'leaf':
                    for j in range(int((h - .2) / .14)): F.q(a + .07, a + sw - .07, z0 + .12 + j * .14, z0 + .12 + j * .14 + .07, .066, shade(c, .72))
                else: [F.bx(a + .04, a + sw - .04, z0 + h * q - .05, z0 + h * q + .05, .06, .085, shade(c, .8)) for q in (.2, .8)]
            else: F.q(a, a + sw, z0, z1, .04, c)
    if S['flowers'] and k in 'w' and l < 2 and m.r.random() < .75: flowerbox(F, u0, u1, z0 - .02)
    if k == 'b' and l < 2: balcony(F, S, u0 - .45, u1 + .45, z)
    return u0, u1, z0, z1, rise


def oct8(m, c, r, col):
    P = [(c[0] + r, c[1], c[2]), (c[0], c[1] + r, c[2]), (c[0] - r, c[1], c[2]), (c[0], c[1] - r, c[2])]; T = (c[0], c[1], c[2] + r)
    for i in range(4): a, b = P[i], P[(i + 1) % 4]; m.quad([a, b, T], (a[0] + b[0] - 2 * c[0], a[1] + b[1] - 2 * c[1], r), col)


def flowerbox(F, u0, u1, z, o=.06):
    F.bx(u0, u1, z - .22, z, o, o + .24, '#6b4a33')
    if F.m.l == 0:
        n = max(3, int((u1 - u0) / .2))
        for i in range(n): x = u0 + (u1 - u0) * (i + .5) / n; c = F.m.r.choice(('#c8322e', '#d8456a', '#e8ded0', '#4f7a3a', '#5c8a42', '#b8283a')); q = F.P(x, z + .07, o + .13); oct8(F.m, q, .14, c)
    else: F.q(u0, u1, z, z + .16, o + .2, '#a8413c')


def railing(F, S, u0, u1, z, o, ends=True, o0=0):
    m, c, h = F.m, S['railc'], 1.0
    if S['rail'] == 'wood' or S['rail'] == 'solid' or S['rail'] == 'glass':
        if S['rail'] == 'solid': F.bx(u0, u1, z, z + h, o - .1, o, S['railc'], 'plaster' if m.l == 0 else 0, 0, True); [F.m.quad([F.P(u, z, o0), F.P(u, z, o), F.P(u, z + h, o), F.P(u, z + h, o0)], F.u * sg, S['railc']) for u, sg in ((u0, -1), (u1, 1))]; return
        if S['rail'] == 'glass': F.q(u0, u1, z + .1, z + h, o, '#8fa6ac', 0, 0, 255); F.bx(u0, u1, z + h, z + h + .05, o - .04, o + .02, c); return
        F.bx(u0, u1, z + h - .1, z + h, o - .12, o + .02, c, 0, 0, True); F.bx(u0, u1, z + .08, z + .16, o - .06, o, c)
        if m.l == 0:
            n = max(2, int((u1 - u0) / .2)); [F.q(u0 + (u1 - u0) * (i + .5) / n - .065, u0 + (u1 - u0) * (i + .5) / n + .065, z + .1, z + h - .08, o - .03, shade(c, .85 + .3 * ((i * 7) % 5) / 5), 0, 0) for i in range(n)]
        else: F.q(u0, u1, z + .1, z + h - .08, o - .03, shade(c, .9))
        return
    if m.l: F.q(u0, u1, z + h - .07, z + h, o, c); F.q(u0, u1, z + .45, z + .5, o, c); return
    F.bx(u0, u1, z + h - .05, z + h, o - .05, o, c); F.bx(u0, u1, z + .08, z + .12, o - .04, o, c); n = max(3, int((u1 - u0) / .16))
    lace = S['rail'] == 'lace'
    for i in range(n + 1): x = u0 + (u1 - u0) * i / n; F.q(x - .012, x + .012, z + .1, z + h - .05, o - .02, c)
    if lace:
        for i in range(n): x = u0 + (u1 - u0) * (i + .5) / n; [F.m.quad([F.P(x - .07, zz, o - .015), F.P(x, zz - .1, o - .015), F.P(x + .07, zz, o - .015), F.P(x, zz + .1, o - .015)], F.n, c) for zz in (z + .34, z + .68)]
    if ends:
        for u in (u0, u1):
            k = 4
            for i in range(k): q = o0 + (o - o0) * i / k; F.bar((u, z + .08, q), (u, z + h, q), .012, c, 3)
            F.bar((u, z + h, o0), (u, z + h, o), .022, c, 3)


def balcony(F, S, u0, u1, z, dep=.95):
    c = S.get('slab') or '#cfc8ba'; F.bx(u0, u1, z - .16, z, 0, dep, c if S['rail'] != 'wood' else S['railc']); railing(F, S, u0 + .03, u1 - .03, z, dep - .03)
    if F.m.l == 0 and S['rail'] != 'wood': [F.m.quad([F.P(u - .06, z - .16, .02), F.P(u - .06, z - .16, dep * .7), F.P(u - .06, z - .55, .02)], F.u * -1, shade(c, .85)) or F.m.quad([F.P(u + .06, z - .16, .02), F.P(u + .06, z - .16, dep * .7), F.P(u + .06, z - .55, .02)], F.u, shade(c, .85)) or F.m.quad([F.P(u - .06, z - .16, dep * .7), F.P(u + .06, z - .16, dep * .7), F.P(u + .06, z - .55, .02), F.P(u - .06, z - .55, .02)], (0, 0, -1), shade(c, .8)) for u in (u0 + .2, u1 - .2)]
    if S['flowers'] and F.m.l < 2: flowerbox(F, u0 + .1, u1 - .1, z + 1.02, dep - .02)


def shopfront(F, S, u0, u1, z, H):
    """A glazed front between pilasters under a fascia, its door to one side, goods in the window, an awning."""
    m, l, c = F.m, F.m.l, S['shop']; t = z + min(H - .12, 3.6 if H >= 4.1 else 3.05); g = t - .55; d = 1.0
    if l == 2: F.q(u0, u1, z, g, .07, SHOP, 0, 9, 238); F.q(u0, u1, g, t, .08, c); return u0, u1, z, t, 0
    o = -.3 if l == 0 else .03
    if l == 0:
        for uu, sg in ((u0, 1), (u1, -1)): m.quad([F.P(uu, z, 0), F.P(uu, z, o), F.P(uu, t, o), F.P(uu, t, 0)], F.u * sg, shade(c, .8))
        m.quad([F.P(u0, t, 0), F.P(u1, t, 0), F.P(u1, t, o), F.P(u0, t, o)], (0, 0, -1), shade(c, .7)); m.quad([F.P(u0, z + .03, 0), F.P(u1, z + .03, 0), F.P(u1, z + .03, o), F.P(u0, z + .03, o)], (0, 0, 1), '#8d8a82')
    F.bx(u0, u1, g, t, o, .1, c); F.bx(u0 - .04, u1 + .04, t, t + .1, 0, .18, shade(c, 1.2))
    du = u1 - .35 - d; F.q(du, du + d, z, g, o, SHOP, 0, 9, 238); m.pane += 1
    F.bx(u0, du - .1, z, z + .5, o, o + .12, c); n = max(1, round((du - .1 - u0) / 1.5)); m.pane += 1
    F.q(u0, du - .1, z + .5, g, o, SHOP, 0, 10 + m.pane % 200, 238)
    if l == 0:
        for i in range(n + 1): x = u0 + (du - .1 - u0) * i / n; F.bx(x - .045, x + .045, z + .5, g, o, o + .08, c)
        for x in (du, du + d): F.bx(x - .05, x + .05, z, g, o, o + .08, c)
        F.bx(du, du + d, z, z + .35, o, o + .05, c); F.bx(du + .1, du + .16, z + .9, z + 1.3, o, o + .1, '#c9b37a'); F.q(u0, u1, g - .07, g, o + .09, c)
        x = u0 + .15   # goods on two steps behind the glass
        while x < du - .35:
            w = m.r.uniform(.16, .38); h = m.r.uniform(.18, .5); F.q(x, x + w, z + .56, z + .56 + h, o + .02, m.r.choice(('#b8482f', '#d9a441', '#e8e0cf', '#54708a', '#6c8a52', '#8a5a78', '#c9c2b0')), 0, 0)
            if m.r.random() < .5: F.q(x, x + w * .8, z + 1.25, z + 1.25 + h * .6, o + .02, m.r.choice(('#d9c9a1', '#93a8b4', '#c86f4a', '#efe9da')))
            x += w + m.r.uniform(.05, .3)
        for i in range(7):   # lettering: a row of strokes, no words
            w0 = min(.2, (u1 - u0) / 14); x = (u0 + u1) / 2 + (i - 3) * w0 * 1.55; F.q(x - w0 / 2, x + w0 / 2, g + .19, g + .37, .105, '#f2ead6') if i != 3 else None
    if S['awn']:
        a, b = S['awn']; n = max(4, int((u1 - u0) / .45)) if l == 0 else max(4, int((u1 - u0) / .45)); z1, z2, oo = g + .05, g - .42, 1.35
        for i in range(n):
            x, y = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; cc = (a, b)[i % 2]; q = [F.P(x, z1, .12), F.P(y, z1, .12), F.P(y, z2, oo), F.P(x, z2, oo)]; m.quad(q, F.n + Vector((0, 0, 1)), cc); m.quad(q, -F.n - Vector((0, 0, 1)), shade(cc, .7)); F.q(x, y, z2 - .2, z2, oo, cc); m.quad([F.P(x, z2 - .2, oo - .01), F.P(y, z2 - .2, oo - .01), F.P(y, z2, oo - .01), F.P(x, z2, oo - .01)], -F.n, shade(cc, .7))
    return u0, u1, z, t, 0


def facade(F, S, rows, z0=0, top=None, foot=1.0):
    """The wall with its openings cut out; rows: a string a floor."""
    m, l, L, fh = F.m, F.m.l, F.L, S['fh']; H = top or len(rows) * fh; ops = []; z = 0; hs = []
    for f, row in enumerate(rows):
        row = row or '.'
        h = S['ground'] or fh if f == 0 else fh; n = len(row); pad = min(.5, L * .05); full = row.strip('B') == '' and row
        if full: row = 't' * max(1, round(L / 3)); n = len(row)
        x = pad
        ws = [(3.6 if c == 's' else 1) for c in row]; tot = sum(ws); span = (L - 2 * pad) / tot
        for c, w in zip(row, ws):
            u = x + span * w / 2; x += span * w
            if c == '.': continue
            S2 = dict(S, fh=h)
            if c == 's': ops.append(shopfront(F, S2, u - span * w / 2 + .1, u + span * w / 2 - .1, z, h)); continue
            need = dict(W=S['wide'][0], g=2.6, a=2.3, D=1.7).get(c, 1.1)
            if need > span - .25: c = 'w' if c == 'W' else 'd' if c in 'gD' else 'A' if c == 'a' else c
            ops.append(opening(F, S2, c, u, z, f))
        if full and l < 2: balcony(F, S, .08, L - .08, z, 1.15)
        z += h; hs.append(z)
    cell = S['cell'] if l < 2 or S['cell'] in ('brick', 'stone') else 'plaster' if S['cell'] == 'plaster' else 0
    rects = [(0, L, -foot, H)]
    if l == 0 or any(o[4] and 0 for o in ops):
        bb = sorted({0, L, *(round(o[0], 4) for o in ops), *(round(o[1], 4) for o in ops)}); rects = []
        for a, b in zip(bb, bb[1:]):
            if b - a < 1e-3: continue
            cut = sorted((o[2], o[3]) for o in ops if o[0] < (a + b) / 2 < o[1]); y = -foot
            for p, q in cut:
                if p > y + 1e-3: rects.append((a, b, y, p))
                y = max(y, q)
            if y < H - 1e-3: rects.append((a, b, y, H))
        for u0, u1, p, q, r in ops:   # an arch's shoulders
            if r:
                n = 6; u = (u0 + u1) / 2; w = u1 - u0; zt = q - r
                for i in range(n):
                    a, b = (u - math.cos(math.pi * i / n) * w / 2, zt + math.sin(math.pi * i / n) * r), (u - math.cos(math.pi * (i + 1) / n) * w / 2, zt + math.sin(math.pi * (i + 1) / n) * r); m.quad([F.P(a[0], a[1]), F.P(b[0], b[1]), F.P(b[0], q), F.P(a[0], q)], F.n, S['wall'], cell, S['fx'])
                    if S['sur'] or S['archc']: k = 1.16; c = S['archc'] or S['sur']; A = lambda t, kk: (u - math.cos(math.pi * t / n) * w / 2 * kk, zt + math.sin(math.pi * t / n) * r * kk); m.quad([F.P(*A(i, 1), .04), F.P(*A(i + 1, 1), .04), F.P(*A(i + 1, k), .04), F.P(*A(i, k), .04)], F.n, c)
    split = []
    for a, b, p, q in rects:   # long walls in pieces, for the baked shade
        if l == 0:
            na, nq = max(1, round((b - a) / 3)), 1 + (q - p > 2.2); split += [(a + (b - a) * i / na, a + (b - a) * (i + 1) / na, p + (q - p) * j / nq, p + (q - p) * (j + 1) / nq) for i in range(na) for j in range(nq)]
        else: split.append((a, b, p, q))
    for a, b, p, q in split: F.q(a, b, p, q, 0, S['wall'], cell, S['fx'])
    if S['base'] and l < 2:
        e = [(0, L)]
        for o in ops:
            if o[2] < S['baseH'] - .05: e = [x for a, b in e for x in ((a, min(b, o[0] - .05)), (max(a, o[1] + .05), b)) if x[1] - x[0] > .05]
        for a, b in e: F.bx(a - (.05 if a == 0 else 0), b + (.05 if b == L else 0), -foot, S['baseH'], 0, .06, S['base'], 'stone' if l == 0 else 0)
    if S['string'] and l < 2:
        for h in hs[:-1]: F.bx(0, L, h - .12, h + .04, 0, .08, S['string'])
    if S['cornice'] and l < 2: F.bx(-.12, L + .12, H - .3, H, 0, .2, S['cornice']); l == 0 and F.bx(-.22, L + .22, H - .12, H, 0, .32, S['cornice'])
    if S['quoins'] and l < 2:
        k = 0; zz = 0
        while zz < H - .3:
            w = (.5, .32)[k % 2]
            if l == 0: F.bx(-.03, w, zz, zz + .3, 0, .04, S['quoins']); F.bx(L - w, L + .03, zz, zz + .3, 0, .04, S['quoins'])
            else: F.q(0, .4, zz, zz + .3, .03, S['quoins']); F.q(L - .4, L, zz, zz + .3, .03, S['quoins'])
            zz += .34; k += 1
    return ops


def body(m, W, D, S, front, side='', back='', left=None, x=0, y=0, H=None, foot=1.0, party=False):
    """Four walls; → the wall height. side/back/left: rows as the front's (missing floors are blank)."""
    n = len(front); H = H or (S['ground'] or S['fh']) + (n - 1) * S['fh']; pad = lambda r: ([*r] if not isinstance(r, str) else [r] * n) + ['.'] * n
    sd, bk, lf = pad(side or '.')[:n], pad(back or side or '.')[:n], pad(side if left is None else left or '.')[:n]
    if party and not side: sd = ['.'] + [('.w.w.' if D > 11 else 'w.w' if D > 7 else 'w') if f % 2 or n < 5 else ('.w..' if D > 9 else 'w') for f in range(1, n)]; lf = sd if left is None else lf   # (a row's end house: a few windows on its open side)
    fs = [Face(m, (x - W / 2, y + D / 2, 0), (1, 0, 0), (0, 1, 0), W), Face(m, (x + W / 2, y + D / 2, 0), (0, -1, 0), (1, 0, 0), D), Face(m, (x + W / 2, y - D / 2, 0), (-1, 0, 0), (0, -1, 0), W), Face(m, (x - W / 2, y - D / 2, 0), (0, 1, 0), (-1, 0, 0), D)]
    S3 = dict(S, shut=None, awn=None, cornice=S['cornice'] if not party else None, flowers=False) if party else S
    facade(fs[0], S, front, 0, H, foot); facade(fs[1], S3, sd, 0, H, foot); facade(fs[2], dict(S, awn=None), bk, 0, H, foot); facade(fs[3], S3, lf, 0, H, foot)
    return H, fs


# ---------------------------------------------------------------- roofs
def slab(m, a, b, c, d, n, col, cell, fx, t=.14, edge=None):
    """A roof plane a-b (eave) c-d (ridge) with thickness; n roughly outward."""
    m.quad([a, b, c, d], n, col, cell, fx)
    if m.l == 2: return
    e = edge or shade(col, .7); D = Vector((0, 0, -t)); P = [Vector(q) for q in (a, b, c, d)]; mid = sum(P, Vector()) / 4
    m.quad([q + D for q in P], -Vector(n), shade(e, .75))
    for i in range(4):
        p, q = P[i], P[(i + 1) % 4]
        if (p - q).length < .05: continue
        o = (p + q) / 2 - mid; o.z = 0; m.quad([p, q, q + D, p + D], o, e)


def gable(m, W, D, H, pitch, S, over=.45, axis='x', col='#b5593a', cell='pantile', fx=0, x=0, y=0, wall=True, ridge=True, rows='', endover=None, edge=None):
    """Ridge along `axis`; → the ridge height. rows: the gable ends' windows (one row)."""
    if axis == 'y': W, D = D, W
    R = lambda a, b, z: (x + a, y + b, z) if axis == 'x' else (x + b, y + a, z); N = lambda a, b, z: Vector((a, b, z)) if axis == 'x' else Vector((b, a, z))
    r = D / 2 * pitch; z = H + r; e = over * pitch; oe = over if endover is None else endover; hw = W / 2 + oe; hd = D / 2 + over
    k = 1 if m.l else 2
    for sg in (-1, 1):
        for i in range(k): a, b = -hw + 2 * hw * i / k, -hw + 2 * hw * (i + 1) / k; slab(m, R(a, sg * hd, H - e + .06), R(b, sg * hd, H - e + .06), R(b, 0, z + .06), R(a, 0, z + .06), N(0, sg * pitch, 1), col, cell, fx, edge=edge)
    if wall:
        for sg in (-1, 1): m.quad([R(sg * W / 2, -D / 2, H), R(sg * W / 2, D / 2, H), R(sg * W / 2, 0, z)], N(sg, 0, 0), S['wall'], S['cell'], S['fx'])
        if rows and m.l < 2:
            w, h, _ = S['win']; h = min(h, r * .5)
            for sg in (-1, 1):
                F = Face(m, R(sg * W / 2, 0, 0), N(0, 1, 0), N(sg, 0, 0), 0); zz = H + r * .12
                F.q(-w / 2, w / 2, zz, zz + h, .03, GLASS, 0, 8 + m.pane % 200, 255); m.pane += 1; t = .1; c = S['sur'] or S['frame']
                for a, b, p, q in ((-w / 2 - t, w / 2 + t, zz - t, zz), (-w / 2 - t, w / 2 + t, zz + h, zz + h + t), (-w / 2 - t, -w / 2, zz, zz + h), (w / 2, w / 2 + t, zz, zz + h), (-.03, .03, zz, zz + h)): F.bx(a, b, p, q, 0, .07, c) if m.l == 0 else F.q(a, b, p, q, .05, c)
                if S['shut']: [F.q(a, a + w / 2, zz, zz + h, .06, S['shut']) for a in (-w - .12, w / 2 + .12)]
    if ridge and m.l == 0: a, b = R(-hw, 0, z + .08), R(hw, 0, z + .08); m.bar(a, b, .12, shade(col, .85), 6)
    if m.l == 0:   # gutters
        for sg in (-1, 1): m.bar(R(-hw, sg * (hd + .05), H - e - .02), R(hw, sg * (hd + .05), H - e - .02), .06, '#8d9088', 5)
    return z


def hip(m, W, D, H, pitch, over=.5, col='#b5593a', cell='pantile', fx=0, x=0, y=0, cut=0, soffit='#e6dfd0'):
    """Hipped; cut > 0: the ridge kept longer (a half hip)."""
    hw, hd = W / 2 + over, D / 2 + over; r = min(hw, hd); z0 = H - .02; z = z0 + r * pitch; a, b = (hw - r, 0) if hw >= hd else (0, hd - r); t = .16
    R = lambda p, q, zz: (x + p, y + q, zz); E = [R(-hw, -hd, z0), R(hw, -hd, z0), R(hw, hd, z0), R(-hw, hd, z0)]; T = [R(-a, -b, z), R(a, -b, z), R(a, b, z), R(-a, b, z)]
    for i, n in ((0, (0, -pitch, 1)), (1, (pitch, 0, 1)), (2, (0, pitch, 1)), (3, (-pitch, 0, 1))):
        j = (i + 1) % 4; q = [E[i], E[j], T[j], T[i]]
        if (Vector(T[i]) - Vector(T[j])).length < .02: q = q[:3]
        m.quad(q, n, col, cell, fx)
        if m.l < 2: p, o = Vector(E[i]), Vector(E[j]); m.quad([p, o, o - Vector((0, 0, t)), p - Vector((0, 0, t))], (n[0], n[1], 0), shade(col, .62))
        if m.l == 0: m.bar(E[i], T[i], .1, shade(col, .85), 5); g = Vector((n[0], n[1], 0)).normalized() * .06 - Vector((0, 0, .1)); m.bar(Vector(E[i]) + g, Vector(E[j]) + g, .06, '#8d9088', 5)
    if m.l < 2: m.quad([tuple(Vector(e) - Vector((0, 0, t))) for e in E], (0, 0, -1), soffit)
    if m.l == 0 and (a or b): m.bar(T[0], T[1] if a else T[3], .12, shade(col, .85), 6)
    return z


def flat(m, W, D, H, S, par=.7, col='#a9a498', x=0, y=0, cap=None, t=.22):
    """A flat roof behind a parapet."""
    c = cap or shade(S['wall'], .92); m.quad([(x - W / 2, y - D / 2, H), (x + W / 2, y - D / 2, H), (x + W / 2, y + D / 2, H), (x - W / 2, y + D / 2, H)], (0, 0, 1), col)
    if par:
        for x0, x1, y0, y1 in ((-W / 2, W / 2, D / 2 - t, D / 2), (-W / 2, W / 2, -D / 2, -D / 2 + t), (-W / 2, -W / 2 + t, -D / 2 + t, D / 2 - t), (W / 2 - t, W / 2, -D / 2 + t, D / 2 - t)): m.box(x + x0, x + x1, y + y0, y + y1, H, H + par, S['wall'], S['cell'] if m.l < 2 else 0, S['fx'], 'u')
        if m.l == 0: [m.box(x + x0, x + x1, y + y0, y + y1, H + par, H + par + .08, c) for x0, x1, y0, y1 in ((-W / 2 - .05, W / 2 + .05, D / 2 - t - .03, D / 2 + .05), (-W / 2 - .05, W / 2 + .05, -D / 2 - .05, -D / 2 + t), (-W / 2 - .05, -W / 2 + t + .03, -D / 2, D / 2), (W / 2 - t - .03, W / 2 + .05, -D / 2, D / 2))]
    return H + par


def shed(m, W, D, H, rise, S, over=.4, col='#8d9492', cell=0, fx=4, x=0, y=0, front=True):
    """One slope: high at the front (front=True) or the back."""
    s = 1 if front else -1; hw, hd = W / 2 + over, D / 2 + over; e = over * rise / D
    slab(m, (x - hw, y - s * hd, H - e + .05), (x + hw, y - s * hd, H - e + .05), (x + hw, y + s * hd, H + rise + e + .05), (x - hw, y + s * hd, H + rise + e + .05), (0, -s * rise / D, 1), col, cell, fx)
    m.quad([(x - W / 2, y + s * D / 2, H), (x + W / 2, y + s * D / 2, H), (x + W / 2, y + s * D / 2, H + rise), (x - W / 2, y + s * D / 2, H + rise)], (0, s, 0), S['wall'], S['cell'], S['fx'])
    for sg in (-1, 1): m.quad([(x + sg * W / 2, y - s * D / 2, H), (x + sg * W / 2, y + s * D / 2, H), (x + sg * W / 2, y + s * D / 2, H + rise)], (sg, 0, 0), S['wall'], S['cell'], S['fx'])
    return H + rise


def mansard(m, W, D, H, S, col='#5d6870', h=2.6, inn=.9, n=4, zinc='#8f999e'):
    """A Paris roof: a steep slate slope with dormers, low zinc above."""
    a, b = W / 2 + .1, D / 2 + .1; c, d = a - inn, b - inn
    for q, nn in (([(-a, b, H), (a, b, H), (c, d, H + h), (-c, d, H + h)], (0, 1, .3)), ([(-a, -b, H), (a, -b, H), (c, -d, H + h), (-c, -d, H + h)], (0, -1, .3)), ([(a, b, H), (a, -b, H), (c, -d, H + h), (c, d, H + h)], (1, 0, .3)), ([(-a, b, H), (-a, -b, H), (-c, -d, H + h), (-c, d, H + h)], (-1, 0, .3))): m.quad(q, nn, col, 'slate')
    z = H + h + .9
    for q, nn in (([(-c, d, H + h), (c, d, H + h), (c * .6, 0, z), (-c * .6, 0, z)], (0, .4, 1)), ([(-c, -d, H + h), (c, -d, H + h), (c * .6, 0, z), (-c * .6, 0, z)], (0, -.4, 1)), ([(c, d, H + h), (c, -d, H + h), (c * .6, 0, z)], (.4, 0, 1)), ([(-c, d, H + h), (-c, -d, H + h), (-c * .6, 0, z)], (-.4, 0, 1))): m.quad(q, nn, zinc, 0, 4)
    if m.l < 2:
        for i in range(n):
            x = -a + 2 * a * (i + .5) / n; F = Face(m, (x, b, 0), (1, 0, 0), (0, 1, 0), 0); m.pane += 1
            m.box(x - .7, x + .7, d - .2, b - .05, H + .15, H + 2.0, '#d9d2c2', 0, 0, 'ub'); F.q(-.45, .45, H + .4, H + 1.75, -.03, GLASS, 0, 8 + m.pane * 31 % 240, 255); m.box(x - .8, x + .8, d - .3, b + .06, H + 2.0, H + 2.14, zinc)
            if m.l == 0: F.q(-.03, .03, H + .4, H + 1.75, -.01, S['frame']); F.q(-.45, .45, H + 1.05, H + 1.1, -.01, S['frame'])
        for x in (-a * .75, a * .7): m.box(x - .3, x + .3, -1.6, 1.6, H + h, z + 1.1, '#c7b79d', 'plaster'); m.l == 0 and [m.bar((x, -1.2 + i * .6, z + 1.1), (x, -1.2 + i * .6, z + 1.5), .1, '#b5593a', 5) for i in range(5)]
    return z


# ---------------------------------------------------------------- what hangs on a house
def chimney(m, x, y, z0, z1, col='#b4674a', w=.6, cell='brick', pot=True):
    if m.l == 2: return m.box(x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z1, col, 0, 0, 'u')
    m.box(x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z1, col, cell, 0, 'u'); m.box(x - w / 2 - .07, x + w / 2 + .07, y - w / 2 - .07, y + w / 2 + .07, z1 - .18, z1, shade(col, .85))
    if pot and m.l == 0: m.bar((x, y, z1), (x, y, z1 + .35), .13, '#a85a3c', 6)


def veranda(m, x0, x1, y0, dep, z, rise=.5, n=4, roof='#8d9492', post='#f2eee2', floor='#8f7a5c', lace=None, rail=None, fx=4, cell=0, fz=.3, pw=.12, y1=None, deck=True):
    """A roof on posts in front of the wall at y0, over a boarded (or stone) floor."""
    y1 = y0 + dep; l = m.l
    up = fz > 1   # (an upper gallery: a floor on the posts below, open under it)
    if deck: m.box(x0, x1, y0, y1, fz - .2 if up else -.9, fz, floor, 0, 5 if fx == 4 else 0, 'b'); up and l < 2 and [m.box(x0 + .02 + (x1 - x0 - .2) * i / (n - 1), x0 + .16 + (x1 - x0 - .2) * i / (n - 1), y1 - .16, y1 - .02, -.9, fz - .2, post, 0, 0, 'tu') for i in range(n)]; l < 2 and not up and m.box((x0 + x1) / 2 - .9, (x0 + x1) / 2 + .9, y1, y1 + .35, -.9, fz * .5, shade(floor, .9), 0, 0, 'b')
    slab(m, (x0 - .2, y1 + .25, z), (x1 + .2, y1 + .25, z), (x1 + .2, y0, z + rise), (x0 - .2, y0, z + rise), (0, .3, 1), roof, cell, fx, t=.08)
    if l == 2: return
    F = Face(m, (x0, y1, 0), (1, 0, 0), (0, 1, 0), x1 - x0); xs = [.08 + (x1 - x0 - .16) * i / (n - 1) for i in range(n)]
    for u in xs: F.bx(u - pw / 2, u + pw / 2, fz, z - .02, -.14, -.14 + pw, post, 0, 0, True); l == 0 and F.bx(u - pw * .8, u + pw * .8, fz, fz + .25, -.18, -.1 + pw, post)
    F.bx(0, x1 - x0, z - .22, z - .02, -.12, -.03, post, 0, 0, True)
    for u, v in zip(xs, xs[1:]):
        if lace and l == 0:   # iron lace: a fringe and corner brackets
            k = max(3, int((v - u) / .22))
            for i in range(k): a = u + (v - u) * (i + .5) / k; m.quad([F.P(a - .1, z - .22, -.07), F.P(a + .1, z - .22, -.07), F.P(a, z - .46, -.07)], F.n, lace); m.quad([F.P(a - .1, z - .22, -.08), F.P(a + .1, z - .22, -.08), F.P(a, z - .46, -.08)], -F.n, lace)
            for a, sg in ((u + pw / 2, 1), (v - pw / 2, -1)): [m.quad([F.P(a, z - .22, -.07), F.P(a + sg * .5, z - .22, -.07), F.P(a, z - .75, -.07)], nn, lace) for nn in (F.n, -F.n)]
        if rail and abs((u + v) / 2 - (x1 - x0) / 2) > .9: railing(F, dict(rail=rail[0], railc=rail[1]), u, v, fz, -.06, False)


def steps(m, x, y, n=3, w=1.6, col='#b8b0a0', d=.3, h=.17):
    if m.l < 2: [m.box(x - w / 2, x + w / 2, y, y + d * (n - i), -.8, h * (i + 1) - .02, col, 0, 0, 'bu') for i in range(n)]


def dormer(m, x, yw, zb, w=1.5, h=1.3, S=DEF, col='#b5593a', cell='pantile', dep=2.4, fx=0):
    """A gabled dormer whose face is at y = yw, its foot at zb."""
    if m.l == 2: return m.box(x - w / 2, x + w / 2, yw - dep, yw, zb, zb + h + .3, S['wall'], 0, S['fx'], 'ub')
    F = Face(m, (x, yw, 0), (1, 0, 0), (0, 1, 0), 0); m.box(x - w / 2, x + w / 2, yw - dep, yw, zb, zb + h, S['wall'], S['cell'], S['fx'], 'utb'); r = w * .42; m.quad([(x - w / 2, yw, zb + h), (x + w / 2, yw, zb + h), (x, yw, zb + h + r)], (0, 1, 0), S['wall'], S['cell'], S['fx']); m.pane += 1
    F.q(-w / 2 + .25, w / 2 - .25, zb + .3, zb + h - .02, .03, GLASS, 0, 8 + m.pane * 31 % 240, 255); c = S['frame']
    for a, b, p, q in ((-w / 2 + .15, w / 2 - .15, zb + .2, zb + .3), (-w / 2 + .15, w / 2 - .15, zb + h - .02, zb + h + .08), (-w / 2 + .15, -w / 2 + .25, zb + .3, zb + h), (w / 2 - .25, w / 2 - .15, zb + .3, zb + h), (-.03, .03, zb + .3, zb + h)): F.bx(a, b, p, q, 0, .08, c) if m.l == 0 else F.q(a, b, p, q, .05, c)
    for sg in (-1, 1): e = w / 2 + .2; slab(m, (x + sg * e, yw + .25, zb + h - .12), (x + sg * e, yw - dep, zb + h - .12), (x, yw - dep, zb + h + r + .06), (x, yw + .25, zb + h + r + .06), (sg * .8, 0, 1), col, cell, fx, t=.08)


def ac(m, x, y, z, n=(0, 1, 0)): m.l == 0 and (m.box(x - .42, x + .42, y, y + .32, z, z + .6, '#dcdcd6'), m.box(x - .28, x + .2, y + .32, y + .335, z + .07, z + .53, '#8f9492'))
def pipe(m, x, y, z1, col='#8d9088'): m.l == 0 and m.bar((x, y, 0), (x, y, z1), .05, col, 5)
def dish(m, x, y, z): m.l == 0 and (m.bar((x, y, z), (x, y, z + .7), .03, '#8d9088', 4), m.ball((x, y + .1, z + .85), .3, '#d8d8d2', 7, 1))
def tank(m, x, y, z, col='#2e3236', r=.6, h=1.3): m.bar((x, y, z), (x, y, z + h), r, col, 9 if m.l == 0 else 6); m.quad([(x + r * math.cos(i * 2 * math.pi / 6), y + r * math.sin(i * 2 * math.pi / 6), z + h) for i in range(6)], (0, 0, 1), shade(col, 1.2))
def pots(m, xs, y, z=0):
    if m.l == 0: [(m.bar((x, y, z), (x, y, z + .38), .2, '#b0603c', 7), m.ball((x, y, z + .58), .32, m.r.choice(('#4f7a3a', '#5f8a44', '#6b7f3c')), 6, 1.1)) for x in xs]


# ---------------------------------------------------------------- city blocks: towers, corners [18 Dec 2026]
def gridwall(F, S, z0, nf, nb, fh=3.4, pier=.5, span=.9, glass='#5b7383', wall=None, deep=.32, balc=0, top=.5, every=1):
    """A wall of piers and floor bands in front of its glass: real depth at a few triangles a window (no openings cut). balc > 0: the floor bands
    run out as balconies. → its height above z0."""
    m, l, L = F.m, F.m.l, F.L; c, cell, fx = wall or S['wall'], S['cell'] if F.m.l == 0 else 0, S['fx']; H = nf * fh + top; bw = L / nb
    if l == 2:
        rows, cols = max(3, min(7, nf // 2)), max(2, min(3, nb // 2)); F.q(0, L, z0, z0 + H, 0, c, 0, fx); h, w = nf * fh / rows, L / cols; k = 1 - span / fh; kk = 1 - pier / bw
        for i in range(rows):
            for j in range(cols): m.pane += 1; F.q(w * (j + .5 - kk / 2), w * (j + .5 + kk / 2), z0 + h * (i + 1 - k) , z0 + h * (i + 1), .06, glass, 0, 8 + m.pane * 37 % 240, 255)
        return H
    o, ob = (deep, deep * .6) if l == 0 else (.1, .06)
    for f in range(nf):
        a, b = z0 + f * fh + span, z0 + (f + 1) * fh
        for j in range(nb):
            m.pane += 1; F.q(j * bw + pier / 2, (j + 1) * bw - pier / 2, a, b, 0, glass, 0, 8 + m.pane * 37 % 240, 255)
            if l == 0 and bw > 2.2: n = int(bw / 1.5); [F.q(j * bw + bw * i / n - .03, j * bw + bw * i / n + .03, a, b, .03, S['frame']) for i in range(1, n)]
        if balc and l == 0: F.bx(.15, L - .15, a - .42, a - .22, 0, balc, c, 0, fx); railing(F, S, .2, L - .2, a - .25, balc - .05, False)
        elif balc: F.q(.15, L - .15, a - .42, a - .2, .12, c, 0, fx); F.q(.2, L - .2, a - .2, a + .75, .14, '#8fa6ac' if S['rail'] == 'glass' else S['railc'], 0, 0)
        if l == 0:
            F.q(0, L, a - span, a, ob, c, cell, fx); U, Z = F.u, Vector((0, 0, 1)); m.quad([F.P(0, a, 0), F.P(L, a, 0), F.P(L, a, ob), F.P(0, a, ob)], Z, shade(c, .9), 0, fx); m.quad([F.P(0, a - span, 0), F.P(L, a - span, 0), F.P(L, a - span, ob), F.P(0, a - span, ob)], -Z, shade(c, .6), 0, fx)
        else: F.q(0, L, a - span, a, ob, c, cell, fx)
    F.q(0, L, z0 + nf * fh, z0 + H, ob, c, cell, fx); m.quad([F.P(0, z0 + H, -.3), F.P(L, z0 + H, -.3), F.P(L, z0 + H, ob), F.P(0, z0 + H, ob)], (0, 0, 1), c, 0, fx)
    for j in range(0, nb + 1, every):
        u = j * bw; p, q = max(-o if j == 0 else -9, u - pier / 2), min(L + o if j == nb else 999, u + pier / 2)
        if l == 0:
            F.q(p, q, z0, z0 + H, o, c, cell, fx)
            for uu, sg in ((p, -1), (q, 1)): m.quad([F.P(uu, z0, 0), F.P(uu, z0, o), F.P(uu, z0 + H, o), F.P(uu, z0 + H, 0)], F.u * sg, c, cell, fx)
        else: F.q(p, q, z0, z0 + H, o, c, cell, fx)
    return H


def ring(pts):
    """A convex plan (counter-clockwise from above, its front edge first along +x at +Y) → its walls as Faces-to-be: (start, along, out, length)."""
    c = sum((Vector((*p, 0)) for p in pts), Vector()) / len(pts); out = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        a, b = Vector((*a, 0)), Vector((*b, 0)); u = (b - a).normalized(); n = Vector((u.y, -u.x, 0)); n = -n if n.dot(a - c) < 0 else n; out.append((a, u, n, (b - a).length))
    return out


def rect(W, D, x=0, y=0): return [(x - W / 2, y + D / 2), (x + W / 2, y + D / 2), (x + W / 2, y - D / 2), (x - W / 2, y - D / 2)]
def cutrect(W, D, cut, x=0, y=0): return [(x - W / 2, y + D / 2), (x + W / 2 - cut, y + D / 2), (x + W / 2, y + D / 2 - cut), (x + W / 2, y - D / 2), (x - W / 2, y - D / 2)]
def faces(m, pts): return [Face(m, (a.x, a.y, 0), u, n, L) for a, u, n, L in ring(pts)]
def inset(pts, d):
    """The plan drawn in by d (out when negative)."""
    R = ring(pts); out = []
    for i in range(len(R)):
        (a, u, n, _), (b, v, k, _) = R[i - 1], R[i]; p, q = a - n * d, b - k * d; den = u.x * v.y - u.y * v.x; t = ((q.x - p.x) * v.y - (q.y - p.y) * v.x) / den; out.append((p.x + u.x * t, p.y + u.y * t))
    return out


def lid(m, pts, z, col='#a9a498', par=.8, S=DEF, cap=None, t=.25):
    """A flat roof behind a parapet, over any convex plan."""
    m.quad([(*p, z) for p in pts], (0, 0, 1), col)
    if not par: return z
    inn = inset(pts, t)
    for i in range(len(pts)):
        j = (i + 1) % len(pts); n = ring(pts)[i][2]
        m.quad([(*pts[i], z), (*pts[j], z), (*pts[j], z + par), (*pts[i], z + par)], n, S['wall'], S['cell'] if m.l < 2 else 0, S['fx']); m.quad([(*pts[i], z + par), (*pts[j], z + par), (*inn[j], z + par), (*inn[i], z + par)], (0, 0, 1), cap or shade(S['wall'], .92)); m.l < 2 and m.quad([(*inn[i], z), (*inn[j], z), (*inn[j], z + par), (*inn[i], z + par)], -n, S['wall'], 0, S['fx'])
    return z + par


def capped(m, pts, z, rise, inn, col, cell='pantile', over=.45, top=.5, topcol=None, fx=0):
    """A sloping roof over any convex plan: eaves out by `over`, up to the plan drawn in by `inn`, then low to the middle (a hip, or a mansard)."""
    E, T = inset(pts, -over), inset(pts, inn); c = (sum(p[0] for p in T) / len(T), sum(p[1] for p in T) / len(T), z + rise + top); topcol = topcol or col
    for i, (a, u, n, L) in enumerate(ring(pts)):
        j = (i + 1) % len(pts); up = n * (rise / (inn + over)) + Vector((0, 0, 1)); m.quad([(*E[i], z), (*E[j], z), (*T[j], z + rise), (*T[i], z + rise)], up, col, cell, fx); m.quad([(*T[i], z + rise), (*T[j], z + rise), c], Vector((0, 0, 1)) + n * .1, topcol, cell if topcol == col else 0, fx)
        if over and m.l < 2: m.quad([(*E[i], z - .15), (*E[j], z - .15), (*E[j], z), (*E[i], z)], n, shade(col, .6))
        if m.l == 0: m.bar((*E[i], z + .02), (*T[i], z + rise + .02), .1, shade(col, .85), 5)
    if over and m.l < 2: m.quad([(*p, z - .15) for p in E], (0, 0, -1), '#e6dfd0')
    return z + rise + top


def cbody(m, W, D, cut, S, front, corner, side, back='', y=0, foot=1.0, party=True):
    """A corner house: the front, the cut corner, the side street's front, the back, and a blank wall to the neighbour. → height, plan, faces"""
    P = cutrect(W, D, cut, 0, y); Fs = faces(m, P); n = len(front); H = (S['ground'] or S['fh']) + (n - 1) * S['fh']; pad = lambda r: ([*r] if not isinstance(r, str) else [r] * n) + ['.'] * n
    for F, r, s in ((Fs[0], front, S), (Fs[1], corner, dict(S, awn=None)), (Fs[2], side, S), (Fs[3], pad(back or '.')[:n], dict(S, awn=None)), (Fs[4], ['.'] + ['.w.w' if D > 11 else 'w.w'] * (n - 1), dict(S, cornice=None, string=None, base=None, shut=None, flowers=False))): facade(F, s, [*r], 0, H, foot)
    return H, P, Fs


def tower(m, W, D, floors, S, bays=(6, 5), fh=3.4, base=None, baseH=None, setb=1.2, y=0, crown=2.6, plant='#8d9294', bside=None, **g):
    """A city tower: a street base with shops (openings cut), a shaft of gridwalls set back from it, a crown and its plant room."""
    B = base or S; r = B.get('baserows', 1); bh = baseH or (B['ground'] or B['fh']) + (r - 1) * B['fh']
    nb = max(2, round(W / 9)); up = ['w' * max(3, round(W / 3.2))] * (r - 1); us = ['w' * max(3, round(D / 3.2))] * (r - 1)
    H, _ = body(m, W, D, dict(B, baserows=None), ['s' * (nb // 2) + 'D' + 's' * (nb - nb // 2), *up], bside or ['s' + 'w' * max(1, round(D / 5) - 1) + 's', *us], y=y, H=bh); P = rect(W, D, 0, y); lid(m, P, bh, '#a39e92', .5, B)
    Q = rect(W - 2 * setb, D - 2 * setb, 0, y); n = floors - r; h = 0
    for i, F in enumerate(faces(m, Q)): h = gridwall(F, S, bh, n, bays[i % 2], fh, **{**g, 'balc': g.get('balc', 0) if i % 2 == 0 else 0})
    z = lid(m, Q, bh + h - .02, '#9d988c', .5, S); x = min(W, D) * .28; crown and m.box(-x, x, y - x, y + x, z - .6, z + crown, plant); m.l == 0 and [m.box(-x + .4 + i * 1.6, -x + 1.5 + i * 1.6, y + x, y + x + .04, z + .3, z + crown - .5, shade(plant, .7)) for i in range(int(2 * x / 1.6))]
    return z


def flip(fn):
    """The same model, mirrored left to right (a corner on the other hand)."""
    def out(m): fn(m); m.f = [([Vector((-q.x, q.y, q.z)) for q in reversed(p)], Vector((-n.x, n.y, n.z)), *r) for p, n, *r in m.f]
    return out


# ---------------------------------------------------------------- export
_D = []
for _i in range(14): _z = (_i + .5) / 14; _r = math.sqrt(1 - _z * _z); _a = _i * 2.399963; _D.append((_r * math.cos(_a), _r * math.sin(_a), _z))


def bake(m):
    """Triangles with the shade baked in: (position, normal, colour, trim byte, fx) a corner."""
    V, T = [], []
    for p, n, *_ in m.f: i = len(V); V += [tuple(q) for q in p]; T += [(i, i + j, i + j + 1) for j in range(1, len(p) - 1)]
    g = len(V); V += [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)]; T += [(g, g + 1, g + 2), (g, g + 2, g + 3)]
    tree = BVHTree.FromPolygons(V, T); out = []; memo = {}
    ray = lambda o, t, b, n: 1 - sum(1 - h[3] / 5 for d in _D for h in [tree.ray_cast(o, t * d[0] + b * d[1] + n * d[2], 5.)] if h[0] is not None) / len(_D)
    isw = lambda p, n, fx: abs(n.z) < .3 and fx in (0, 1, 2, 3) and len(p) == 4 and min((p[1] - p[0]).length, (p[2] - p[1]).length) > .4; plane = lambda q, n: (round(n.x, 1), round(n.y, 1), round(q.dot(n), 1)); ext = {}
    for p, n, c, cell, fx, st in m.f:
        if isw(p, n, fx): t = n.cross(Vector((0, 0, 1))).normalized(); ext.setdefault(plane(p[0], n), []).extend(q.dot(t) for q in p)
    for p, n, c, cell, fx, st in m.f:
        s = []
        big = max((a - b).length for a in p for b in p) > .5; t = n.cross(Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((1, 0, 0))).normalized(); b = n.cross(t); mid = sum(p, Vector()) / len(p)
        wall = isw(p, n, fx)   # (a wall's shade goes by the height alone, the middle of five places along it: its own sills and shutters would darken the strip between two windows)
        for q in p:
            if not big or m.l == 2: s.append((1., 0.)); continue
            o = q + (mid - q) * .04 + n * .04; o.z = max(o.z, .05); k = (round(o.x, 1), round(o.y, 1), round(o.z, 1), round(n.x, 1), round(n.y, 1))
            if wall:
                e = ext[plane(q, n)]; lo, hi = min(e), max(e); z = min(max(q.z, .05), 99); k = (*plane(q, n), round(z, 1))
                if k not in memo: memo[k] = sorted(ray(Vector((0, 0, z)) + t * (lo + (hi - lo) * f) + n * (q.dot(n) + .3), t, b, n) for f in (.1, .3, .5, .7, .9))[2]
            if k not in memo:
                hit = sum(1 - h[3] / 5 for d in _D for h in [tree.ray_cast(o, t * d[0] + b * d[1] + n * d[2], 5.)] if h[0] is not None) / len(_D); memo[k] = 1 - hit
            s.append((memo[k], max(0., min(.85, .5 * (1 - memo[k]) + (.14 if abs(n.z) < .5 and q.z < .8 else 0.)))))
        for j in range(1, len(p) - 1):
            for k in (0, j, j + 1):
                ao, sn = s[k]; kk = .7 + .3 * ao; nib = 15 if st == 255 else 14 if st else int(min(13, sn * 15)); out.append((p[k], n, tuple(x * kk for x in c), (cell & 15) | nib << 4, fx))
    return out


def export(path, builds, note=''):
    """builds: {name: fn(lod) → M}. Writes the kit; → {name: (triangles by LOD, half sizes)}."""
    b64 = lambda b: base64.b64encode(bytes(b)).decode(); out = {'format': 'bikefree-scenery-1', 'positionScale': 100, 'note': note, 'assets': {}}; st = {}
    for name, fn in builds.items():
        tr = []
        for l in range(3):
            m = M(l, sum(map(ord, name))); fn(m); P = bake(m); pos, nor, col, ot, fx = bytearray(), bytearray(), bytearray(), bytearray(), bytearray()
            for p, n, c, o, f in P: pos += struct.pack('<hhh', round(p.x * 100), round(p.z * 100), round(-p.y * 100)); nor += struct.pack('<bbb', round(n.x * 127), round(n.z * 127), round(-n.y * 127)); col += bytes(max(0, min(255, round(v * 255))) for v in c); ot.append(o); fx.append(f)
            out['assets'][name + ('' if l == 0 else f'-lod{l}')] = dict(position=b64(pos), normal=b64(nor), color=b64(col), osTrim=b64(ot), fx=b64(fx), triangles=len(P) // 3); tr.append(len(P) // 3)
            if l == 0: h = max(p[0].z for p in P)
        st[name] = (tr, round(h, 1))
    full = os.path.join(ROOT, path); os.makedirs(os.path.dirname(full), exist_ok=True); json.dump(out, open(full, 'w'), separators=(',', ':'))
    print(f'  kit {path}: ' + ', '.join(f'{k} {v[0]}' for k, v in st.items()) + f' · {os.path.getsize(full) / 1e6:.2f} MB'); return st

"""The next regions' houses: the Canary Islands, Vietnam (the plains and the far north), Tucson and Summerhaven, Bogotá. [new regions, 22 Dec 2026]
    python3 tools/blender/homes/homes_new.py [set …]      → models/homes/homes-<set>.json
From general knowledge of how these places are built, not from a survey."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
TILE, TIN = '#a5694a', '#9aa0a1'
KIND['cal'] = (W_, IR, 1, None)      # fresh limewash: no stains (the shared plaster's blotches read as dirt on pure white)
dark = lambda c, k: '#' + ''.join(f'{min(255, round(int(c[i:i + 2], 16) * k)):02x}' for i in (1, 3, 5))
less = lambda d, *k: {a: b for a, b in d.items() if a not in k}


def posts_gate(k, c, mat, h, leaf):
    """the source of a set's own yard gate, for exec in a region's script: two piers and a leaf"""
    return f"@model('{k}', 'puerta', 'yard', 3.4, .4, {h + .2}, role='gate')\ndef _(m): [m.box(s * 1.45 - .2, s * 1.45 + .2, -.2, .2, -.4, {h}, '{c}', {mat}, skip='u') for s in (-1, 1)]; [m.box(-1.2, 1.2, -.04, .04, z, z + .12, '{leaf}', WD) for z in (.2, .6, 1.0)]; [m.box(x - .05, x + .05, -.05, .05, .15, 1.15, '{leaf}', WD) for x in (-1.1, 0, 1.1)]; m.l < 2 and m.line([(-1.1, .06, .25), (1.1, .06, 1.05)], .035, '{leaf}', 4, mat=WD)\n"


def swept(m, box, H, h, out=1.2, lift=.7, ridge=.45, rk='tile', rc=None, axis='x', horns=True, sag=1.5):
    """a roof of the East: hipped, hollow in its slope, its four corners swept up, a ridge with turned ends. ridge: the ridge's share of the length"""
    x0, x1, y0, y1 = box; x0 -= out; x1 += out; y0 -= out; y1 += out; col, mat, paint, _ = ROOF[rk]; col = rc or col; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    rx, ry = (hx * ridge, 0) if axis == 'x' else (0, hy * ridge); N, K = (8, 6) if m.l == 0 else (4, 3) if m.l == 1 else (2, 2); zf = H - out * .25
    def P(side_, u, t):      # u −1…1 along the eave, t 0 the eave … 1 the ridge
        c = [(u * hx, hy), (hx, -u * hy), (-u * hx, -hy), (-hx, u * hy)][side_]; r = [(u * rx, ry), (rx, -u * ry), (-u * rx, -ry), (-rx, u * ry)][side_]
        z = zf + (h + H - zf) * t ** sag + lift * abs(u) ** 3 * (1 - t) ** 2; return Vector((cx + c[0] + (r[0] - c[0]) * t, cy + c[1] + (r[1] - c[1]) * t, z))
    D = Vector((0, 0, -.16))
    for s in range(4):
        for i in range(N):
            a, b = -1 + 2 * i / N, -1 + 2 * (i + 1) / N; n0 = [(0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1)][s]
            for j in range(K): m.face([P(s, a, j / K), P(s, b, j / K), P(s, b, (j + 1) / K), P(s, a, (j + 1) / K)], n0, col, mat, paint)
            m.face([P(s, a, 0) + D, P(s, b, 0) + D, P(s, b, 0), P(s, a, 0)], (*n0[:2], 0), '#5a3a28', WD)
            m.face([P(s, a, 0) + D, P(s, b, 0) + D, P(s, b, .5) + D, P(s, a, .5) + D], (0, 0, -1), '#5a4030', WD)
    if m.l < 2:
        for s in range(4): m.line([P(s, 1, j / K) + Vector((0, 0, .05)) for j in range(K + 1)], .11, col, 5, mat=mat, paint=paint)
    top = zf + (h + H - zf); a, b = (Vector((cx - rx, cy - ry, top)), Vector((cx + rx, cy + ry, top))); d = (b - a).normalized() if (b - a).length > .1 else Vector((1, 0, 0))
    m.bar(a - d * .2, b + d * .2, .2, col, 6, mat=mat, paint=paint)
    if horns and m.l < 2: [m.line([p, p + q * .5 + Vector((0, 0, .25)), p + q * .7 + Vector((0, 0, .8))], .1, col, 5, mat=mat, paint=paint) for p, q in ((a, -d), (b, d))]


def tank(m, x, y, z, r=.55, L=1.5):
    """a steel water tank on its side, on a little frame: every roof in Vietnam has one"""
    if m.l == 2: m.box(x - L / 2, x + L / 2, y - r, y + r, z + .4, z + .4 + r * 1.8, '#c4c9cb', ZN); return
    m.bar((x - L / 2, y, z + .5 + r), (x + L / 2, y, z + .5 + r), r, '#ccd1d3', 12 if m.l == 0 else 7, mat=ZN, caps=True, gloss=.5); [m.box(x + s * L * .35 - .04, x + s * L * .35 + .04, y - r * .8, y + r * .8, z, z + .6, '#5a6a72', IR) for s in (-1, 1)]


# ---------------------------------------------------------------------------------------------- the Canary Islands (Lanzarote's white cubes; Tenerife's stone and balconies)
region('gc', 'canaries', native=['teide', 'masca', 'timanfaya'], walls=['#ffffff', '#fbfaf4', '#ffffff', '#f8f5ea', '#ffffff', '#f6efdc'], trims=[['#2f6a45', TILE], ['#2f6a45', TILE], ['#3a7a52', TILE], ['#2f6aa0', TILE], ['#6a4a30', TILE]], farm=['fm_zoco', 'fm_fascia', 'fm_platanos', 'fm_muro', 'fm_tuna'], wear=.08, under={'color': '#4a4440', 'surface': 2})
GC = dict(wall='cal', roof_='flat', ws='plainsh', sur='#f4f0e4', tp=2, door='board', dc=W_, base=.25, bk='#4c4642', par=.4, trim=W_, ww=.9, wh=1.2, wd=.3)
GT = dict(wall='rubble', rk='tile', ws='plainsh', sur='#8a7c6c', tp=2, door='board', dc=W_, base=.1, bk='#5a5048', pitch=.42, out=.4, trim=W_, ww=.85, wh=1.1)
def onion(m, x, y, H):
    """Lanzarote's chimney: a white shaft, its smoke holes, an onion on top"""
    m.box(x - .42, x + .42, y - .42, y + .42, H, H + 1.0, W_, IR, paint=1, skip='u'); n = (12, 7, 5)[m.l]; m.bar((x, y, H + 1.0), (x, y, H + 1.45), .34, W_, n, mat=IR, paint=1)
    if m.l < 2: [m.face([(x - .12, y + s * .43, H + .45), (x + .12, y + s * .43, H + .45), (x + .12, y + s * .43, H + .8), (x - .12, y + s * .43, H + .8)], (0, s, 0), '#2a2622') for s in (-1, 1)]
    m.ball((x, y, H + 1.75), .5, W_, .95, n, 5 if m.l == 0 else 3, mat=IR, paint=1); m.bar((x, y, H + 2.1), (x, y, H + 2.65), .16, W_, n, .02, mat=IR, paint=1)
def annex(m, B, H, kind, K, bk, par=.4):
    """a lower room against the house: one window in front, one at its side, a flat roof"""
    o, q = O(0, .95, K.get('ww', 1), K.get('wh', 1.2), d=.3), O(0, .95, .8, 1.1, d=.3); vol(m, B, H, kind, {'f': [o], 'r': [q]}, base=.25, bk=bk); flat(m, B, H, par, kind=kind)
    for k, w in (('f', o), ('r', q)):
        with side(m, B, k): dress(m, w, K['ws'], K['trim'], K['tp'], K['sur'])
def bellg(m, x, y, H, w=1.9, h=2.6, mat=IR):
    """a bell gable with its arch open to the front, the bell in it, a stepped top"""
    m.box(x - w / 2, x + w / 2, y - .4, y, H, H + h, W_, mat, paint=1); m.box(x - w * .3, x + w * .3, y - .4, y, H + h, H + h + .45, W_, mat, paint=1); n = 8 if m.l == 0 else 4; a = w * .26; z0 = H + h * .3; z1 = H + h * .62
    for yy, s in ((y + .01, 1), (y - .41, -1)): m.face([(x - a, yy, z0), (x + a, yy, z0)] + [(x + a * math.cos(math.pi * i / n), yy, z1 + a * math.sin(math.pi * i / n)) for i in range(n + 1)], (0, s, 0), '#2a2622')
    m.l < 2 and m.ball((x, y + .02, z1), .26, '#8a6f42', 1.15, 8, 5, gloss=.4)
def cactus(m, x, y, s=1.):
    if m.l == 2: return
    R = m.r
    for i in range(9): a = R.uniform(0, math.tau); r = R.uniform(0, .35) * s; h = R.uniform(.7, 1.7) * s; m.bar((x + math.cos(a) * r, y + math.sin(a) * r, 0), (x + math.cos(a) * r * 1.4, y + math.sin(a) * r * 1.4, h), .085 * s, '#5f7a4a', 6, .06 * s)
def lava_wall(m, x0, x1, y0, y1, h=.7, col='#3f4246'):
    n = max(1, round(max(x1 - x0, y1 - y0) / (.5 if m.l == 0 else 1.2 if m.l == 1 else 4))); R = m.r; X = x1 - x0 > y1 - y0
    for i in range(n):
        a, b = i / n, (i + 1) / n; q = h * R.uniform(.8, 1.15); c = R.choice((col, dark(col, 1.15), dark(col, .85), dark(col, 1.3)))
        m.box(x0 + (x1 - x0) * a, x0 + (x1 - x0) * b, y0, y1, -.4, q, c, BL, skip='u') if X else m.box(x0, x1, y0 + (y1 - y0) * a, y0 + (y1 - y0) * b, -.4, q, c, BL, skip='u')
@model('gc', 'cubo', 'house', 13, 11, 6.2, ell=1)
def _(m):
    """two white boxes in an L, the kitchen's chimney, a cactus and a low lava wall before the door"""
    house(m, 8, 7, y=-3.5, win_=2, side_win=1, back_win=1, extras=(), **GC); B = (-6.5, -2.0, -11, -1.2); 
    with moved(m, lambda q: (q[0] - 4.2, q[1], q[2]), lambda n: n): house(m, 4.6, 6, y=-1.4, win_=1, dx=1.4, side_win=1, back_win=0, H=3.4, **GC)
    onion(m, 2.8, -9.2, 3.0); cactus(m, 3.2, -1.6); cactus(m, 4.4, -2.2, .8); lava_wall(m, -1.6, 6.5, -.4, 0, .6)
@model('gc', 'dos', 'house', 11, 10, 7.6, 2)
def _(m):
    """two floors and a lower room at the side"""
    house(m, 7, 9, floors=2, fh=3.0, win_=[1, 2], side_win=2, back_win=1, **GC); annex(m, (3.4, 7.0, -8, -2), 2.9, 'cal', GC, '#4c4642'); onion(m, -2.3, -7.5, 6.0)
reg('gc', 'casita', 'house', 9, 7, win_=2, side_win=1, back_win=1, fn=lambda m: (onion(m, 2.6, -5.4, 2.9), cactus(m, -3.0, .5, .8)), Hm=5.2, _d=GC)
reg('gc', 'calle', 'row', 7, 10, floors=2, fh=2.9, win_=[1, 2], fn=lambda m: onion(m, 2.0, -7, 5.8), Hm=8, _d=GC)
@model('gc', 'balcon', 'row', 10, 10, 9, 2)
def _(m):
    """La Orotava's way: painted plaster, a tile roof, the long carved balcony of dark pine"""
    K = less(GC, 'roof_', 'ws', 'bk') | {'rk': 'tile', 'pitch': .4, 'out': .6, 'ws': 'frame', 'sur': '#4a3222', 'trim': '#4a3222', 'tp': 0, 'dc': '#4a3222', 'bk': '#5a5048'}
    house(m, 10, 10, floors=2, fh=3.4, win_=[2, 3], extras=('quoins',), **{**K, 'sur': '#6a5a4e'}); z = 3.35; c = '#4a3222'
    m.box(-3.6, 3.6, 0, 1.2, z - .16, z, c, WD); rail(m, -3.55, 3.55, 1.15, z, 1.0, c, .13 if m.l == 0 else .3); [m.box(x - .07, x + .07, 1.05, 1.18, z, z + 2.45, c, WD) for x in (-3.5, -1.2, 1.2, 3.5)]
    [m.box(s * 3.55 - .05, s * 3.55 + .05, 0, 1.15, z, z + 1.0, c, WD) for s in (-1, 1)]; m.box(-3.7, 3.7, 1.0, 1.2, z + 2.4, z + 2.58, c, WD); slab(m, [(-3.9, 1.5, z + 2.5), (3.9, 1.5, z + 2.5), (3.9, 0, z + 3.05), (-3.9, 0, z + 3.05)], .1, TILE, T.TI, 0, '#5a3a28')
    m.l < 2 and [m.line([(x, .02, z - .9), (x, 1.1, z - .18)], .07, c, 4, mat=WD) for x in (-3.3, 0, 3.3)]
@model('gc', 'masca', 'house', 12, 7, 6)
def _(m):
    """Masca's: dark stone, small windows, one long low roof of old tiles, a dragon-green door"""
    house(m, 10, 6, y=-1, win_=2, side_win=0, back_win=1, H=2.9, **GT); lava_wall(m, -6, 6, -.45, 0, .55, '#6a5d50'); cactus(m, -5.3, -1.4)
reg('gc', 'piedra', 'house', 8, 7, floors=2, fh=2.7, win_=[1, 2], side_win=1, extras=('stair',), _d=GT)
reg('gc', 'pajar', 'out', 7, 5, H=2.5, win_=0, side_win=0, back_win=0, role='shed', _d=GT)
@model('gc', 'aljibe', 'out', 6, 5, 2.4, role='woodshed')
def _(m):
    """a cistern: a low white vault half in the ground, its catch-floor before it"""
    n = (10, 6, 4)[m.l]; P = [(2.2 * math.cos(math.pi * i / n), 1.9 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (a, z), (b, w) in zip(P, P[1:]): m.face([(a, -5, z), (b, -5, w), (b, -1.5, w), (a, -1.5, z)], (a + b, 0, z + w), W_, IR, 1)
    for y, s in ((-1.5, 1), (-5, -1)): m.face([(a, y, z) for a, z in P], (0, s, 0), W_, IR, 1)
    m.face([(-.45, -1.48, .1), (.45, -1.48, .1), (.45, -1.48, 1.2), (-.45, -1.48, 1.2)], (0, 1, 0), W_, WD, 2); m.box(-2.6, 2.6, -1.5, 0, -.3, .12, '#e8e4d8', GR, skip='u')
@model('gc', 'gofio', 'out', 8, 8, 12, role='greenhouse')
def _(m):
    """a gofio mill: a white round tower under a dark cap, six arms with their lattice"""
    n = (16, 9, 6)[m.l]; m.bar((0, -4, -.4), (0, -4, 6.6), 2.9, W_, n, 2.2, IR, paint=1); m.bar((0, -4, 6.6), (0, -4, 8.6), 2.5, '#5a4232', n, .25, WD); m.bar((0, -2.6, 7.2), (0, -.9, 7.4), .12, '#4a3426', 5, mat=WD)
    for i in range(6):
        a = math.tau * i / 6 + .3; c, s = math.cos(a), math.sin(a); F = lambda r, w: (c * r - s * w, -.95, 7.4 + s * r + c * w); m.line([F(0, 0), F(4.4, 0)], .06, '#5a4232', 4, mat=WD)
        if m.l < 2: [m.line([F(1.1, w), F(4.3, w)], .03, '#5a4232', 3, mat=WD) for w in (-.4, .4)]; [m.line([F(r, -.4), F(r, .4)], .025, '#5a4232', 3, mat=WD) for r in ([1.1 + .4 * j for j in range(9)] if m.l == 0 else [1.1, 2.7, 4.3])]
    m.face([(-.5, -1.12, 0), (.5, -1.12, 0), (.5, -1.2, 2.0), (-.5, -1.2, 2.0)], (0, 1, 0), W_, WD, 2)
@model('gc', 'ermita', 'centre', 9, 15, 11)
def _(m):
    """the village chapel: white with dark stone corners and door, a bell gable, a tile roof"""
    K = less(GC, 'roof_', 'bk') | {'rk': 'tile', 'pitch': .5, 'out': .3, 'bk': '#4c4642', 'sur': '#5a504a', 'door': 'arch', 'dc': '#2f6a45', 'dw': 1.6}
    house(m, 8, 14, y=-1, axis='y', H=5.2, win_=0, side_win=2, back_win=0, extras=('quoins',), **K); bellg(m, 0, -.9, 6.6); m.box(-3, 3, -1, 0, -.4, .15, '#5a504a', GR, skip='u'); m.box(-.05, .05, -1.15, -1.05, 9.6, 10.6, IRON); m.box(-.3, .3, -1.15, -1.05, 10.15, 10.25, IRON)
@model('gc', 'bodega', 'centre', 15, 11, 6)
def _(m):
    """a wine house: a long white front, an arcade, the press beam in the yard"""
    house(m, 14, 9, y=-2, win_=[0], side_win=2, H=3.9, extras=('arcade',), **less(GC, 'par') | {'par': .5}); onion(m, 5.4, -8, 3.9); lava_wall(m, -7.5, -2, -.4, 0, .6); lava_wall(m, 2, 7.5, -.4, 0, .6); [m.bar((x, -1.2, 0), (x, -1.2, .95), .33, '#7a5436', (12, 7, 5)[m.l], .33, WD) for x in (-5.8, -5.0, 5.4)]
reg('gc', 'bar', 'centre', 9, 9, floors=2, fh=3.0, win_=[0, 2], extras=('shop', 'awning'), _d=GC)
@model('gc', 'tapia', 'yard', 3, .5, .9, role='fence')
def _(m): lava_wall(m, -1.5, 1.5, -.22, .22, .75)
@model('gc', 'blanca', 'yard', 3, .3, 1.5, role='wall')
def _(m): m.box(-1.5, 1.5, -.12, .12, -.4, 1.2, W_, IR, paint=1, skip='u'); m.box(-1.5, 1.5, -.16, .16, 1.2, 1.28, '#e8e4d8', GR)

# ---------------------------------------------------------------------------------------------- Vietnam: the plains and the coast (Hanoi, Ninh Bình, the Hải Vân pass)
region('vn', 'vietnam', native=['hanoi', 'ninhbinh', 'haivan'], walls=['#f0dca0', '#e8c878', '#f4f0e4', '#b8d4d0', '#f0c8b0', '#c8d8b8', '#e8e0d0', '#a8c4d8', '#f4e4c0'], trims=[['#3f6a5a', '#9a4a36'], ['#5a3a28', '#9a4a36'], ['#e8e4da', '#3f6a8a'], ['#2f5a6a', '#9a4a36'], ['#6a4a30', '#5a7a5a']], farm=['fm_risaia', 'fm_risaia', 'fm_platanos', 'fm_bambu', 'fm_mais'], wear=.4, under={'color': '#9a8f84', 'surface': 2})
VN = dict(wall='plaster', roof_='flat', ws='frame', sur='#f2eee2', trim=W_, tp=2, door='panel', dc=W_, base=.15, bk='#8f8a80', par=.7, ww=1.3, wh=1.6, side_win=0, back_win=1)
def bays(W, fh, floors, first=1, dp=.95):
    """a tube house's front: a balcony the whole width at each floor, its rail, a moulding, pots"""
    def f(m):
        for i in range(first, floors):
            z = i * fh; m.box(-W / 2, W / 2, 0, dp, z - .16, z, W_, PL, paint=1); m.box(-W / 2 - .03, W / 2 + .03, dp - .05, dp + .05, z - .22, z + .06, '#f2eee2', GR)
            if m.l < 2:
                rail(m, -W / 2 + .06, W / 2 - .06, dp - .06, z, .95, '#e8e4da' if i % 2 else '#3a4a4a', .15 if m.l == 0 else .4, IR, 0); [m.box(s * (W / 2 - .06) - .03, s * (W / 2 - .06) + .03, 0, dp, z, z + .95, '#cfcabd', IR) for s in (-1, 1)]
                m.l == 0 and [m.leaves(26, lambda R, x=x, z=z: (x + R.gauss(0, .14), dp - .3 + R.gauss(0, .1), z + .35 + abs(R.gauss(0, .25))), ('#4f7a3a', '#5d8a42', '#c9576f'), .12, (0, .6, .6), .7) for x in (-W * .32, W * .28)]
            else: m.box(-W / 2 + .06, W / 2 - .06, dp - .1, dp - .04, z, z + .9, '#cfcabd', IR)
    return f
def shed_roof(m, W, H, D, back=-4.5, col=3):
    """the tin roof over the top terrace, its thin posts, the tank behind"""
    B = (-W / 2 + .1, W / 2 - .1, back, -.4); [m.bar((x, y, H), (x, y, H + 2.3), .04, '#8a9294', 4) for x in (B[0] + .1, B[1] - .1) for y in (back + .2, -.6)]
    slab(m, [(B[0], -.1, H + 2.3), (B[1], -.1, H + 2.3), (B[1], back, H + 2.8), (B[0], back, H + 2.8)], .05, W_, ZN, 3); tank(m, 0, back - 1.6, H + .05)
def tube(name, W, D, n, cls='row', fh=3.3, fn=None, rare=.05, **kw): return reg('vn', name, cls, W, D, floors=n, fh=fh, win_=[0] + [1 if W < 4.6 else 2] * (n - 1), extras=('shop',), fn=lambda m: (bays(W, fh, n)(m), (fn or (lambda m: shed_roof(m, W, n * fh, D)))(m)), Hm=n * fh + 2.8, rare=rare, _d={**VN, **kw})
tube('ong', 4.2, 14, 3); tube('ongcao', 4.0, 15, 4); tube('ongrong', 5.4, 13, 3)
def crown(W, H):
    def f(m):      # a little French gable and two urns over the cornice
        m.box(-W / 2 - .1, W / 2 + .1, -.3, .25, H + .5, H + .75, '#f2eee2', GR); m.face([(-W * .32, .12, H + .75), (W * .32, .12, H + .75), (0, .12, H + 1.9)], (0, 1, 0), W_, PL, 1); m.face([(-W * .32, -.2, H + .75), (W * .32, -.2, H + .75), (0, -.2, H + 1.9)], (0, -1, 0), W_, PL, 1)
        for s in (-1, 1): m.face([(s * W * .32, .12, H + .75), (0, .12, H + 1.9), (0, -.2, H + 1.9), (s * W * .32, -.2, H + .75)], (s, 0, 1), '#f2eee2', GR); m.l < 2 and m.ball((s * W * .43, 0, H + 1.05), .2, '#f2eee2', 1.4, 7, 4, mat=GR)
        tank(m, 0, -7, H + .05)
    return f
tube('ongphap', 4.6, 14, 4, fn=crown(4.6, 13.2), rare=.25, ww=1.1)
reg('vn', 'phoco', 'row', 5, 14, floors=2, fh=3.0, win_=[0, 1], extras=('shop',), roof_='gable', rk='tile', rc='#8a4a38', pitch=.22, out=.5, gab=.05, rare=.0, fn=lambda m: (m.box(-2.4, 2.4, 0, .05, 3.05, 3.3, '#6a4a30', WD), rail(m, -1.2, 1.2, .3, 3.5, .7, '#5a3a28', .16)) if m.l < 2 else None, _d=less(VN, 'roof_'))      # Hanoi's old quarter: two low floors, a long tile roof
@model('vn', 'bietthu', 'house', 11, 11, 11.5, 2)
def _(m):
    """a garden villa: two floors, a deep porch on columns, a steep painted roof with dormers"""
    house(m, 10, 9, y=-1.8, floors=2, fh=3.4, win_=[2, 3], roof_='hip', rk='tile', rc='#9a4a36', pitch=.62, out=.7, extras=('band',), **less(VN, 'roof_', 'side_win') | {'side_win': 2}); m.box(-2.2, 2.2, -1.8, .1, 3.3, 3.5, W_, PL, paint=1); [m.bar((x, -.1, 0), (x, -.1, 3.3), .17, '#f2eee2', (12, 7, 4)[m.l], mat=GR) for x in (-1.95, 1.95)]
    rail(m, -2.1, 2.1, .02, 3.5, .9, '#f2eee2', .22 if m.l == 0 else .5); m.box(-2.4, 2.4, -1.8, .3, -.4, .2, '#b8a898', GR, skip='u')
@model('vn', 'nhangoi', 'house', 13, 8, 5.6)
def _(m):
    """a village house: three bays, a long veranda under old red tiles, a paved yard before it"""
    house(m, 12, 6, y=-2, win_=2, side_win=0, H=3.0, roof_='gable', rk='tile', rc='#9a5038', pitch=.6, out=.5, gab=.35, **less(VN, 'roof_', 'side_win')); slab(m, [(-6.2, .1, 2.5), (6.2, .1, 2.5), (6.2, -2, 3.0), (-6.2, -2, 3.0)], .1, '#9a5038', T.TI, 0); [m.box(x - .08, x + .08, -.2, -.05, .1, 2.5, '#6a4a30', WD) for x in (-5.8, -2, 2, 5.8)]
    m.box(-6.2, 6.2, -2, .3, -.4, .12, '#b08a70', BR, skip='u'); m.l == 0 and [T.pot(m, x, -.4, .25, .35, .8) for x in (-3.2, 3.2)]
reg('vn', 'nhavuon', 'house', 9, 9, floors=1, fh=3.4, win_=2, extras=(), rc='#4a7a9a', roof_='hip', rk='tin', pitch=.4, out=.7, side_win=1, _d=less(VN, 'roof_', 'side_win'))
@model('vn', 'quan', 'out', 6, 6, 3.6, role='garage')
def _(m):
    """a roadside café: a tin roof on poles, a counter, low plastic stools, a hammock"""
    [m.bar((x, y, -.2), (x, y, 2.9 if y > -3 else 2.5), .05, '#7a6a52', 5, mat=WD) for x in (-2.8, 2.8) for y in (-.3, -5.6)]; slab(m, [(-3.1, .2, 3.0), (3.1, .2, 3.0), (3.1, -5.9, 2.5), (-3.1, -5.9, 2.5)], .05, W_, ZN, 3)
    m.box(-2.8, 2.8, -5.7, -5.6, 0, 2.4, '#8f8a5a', WD); m.box(-2.4, .4, -4.4, -3.8, 0, .95, '#5a8aa0', IR); m.box(-2.5, .5, -4.5, -3.7, .95, 1.0, '#e8e4da', IR); m.box(-3.1, 3.1, -6, .3, -.3, .06, '#a89c8c', GR, skip='u')
    if m.l < 2:
        for x, y, c in ((-1.7, -1.2, '#c0392b'), (-.9, -1.9, '#c0392b'), (.8, -1.3, '#2f6aa8'), (1.7, -1.9, '#2f6aa8'), (1.9, -.9, '#c0392b')): m.bar((x, y, .06), (x, y, .36), .17, c, 8 if m.l == 0 else 5, .14, caps=True)
        for x in (-1.3, 1.2): m.box(x - .3, x + .3, -1.85, -1.25, .42, .47, '#d8d4c8', IR); m.box(x - .05, x + .05, -1.6, -1.5, .06, .42, '#8a8a84', IR)
        m.line([(2.7, -5.4, 1.5), (2.2, -4.4, .8), (2.0, -3.4, .75), (2.6, -.5, 1.5)], .12, '#4a8a6a', 5)
@model('vn', 'dinh', 'centre', 18, 14, 9.5)
def _(m):
    """the village's communal house: a low hall of dark posts under one great swept roof, a paved court"""
    m.box(-8.4, 8.4, -13, -2.5, -.4, .55, '#9a9084', GR, skip='u'); B = (-7, 7, -12, -4.2); vol(m, B, 2.9, 'plaster', {'f': [O(x, .6, 2.6, 2.1, d=.3, door=1) for x in (-4.4, 0, 4.4)]}, base=0, bk='#9a9084')
    [m.face([(x - 1.3, -4.45, .6), (x + 1.3, -4.45, .6), (x + 1.3, -4.45, 2.7), (x - 1.3, -4.45, 2.7)], (0, 1, 0), '#4a2a1e', WD) for x in (-4.4, 0, 4.4)]; [m.bar((x, -2.9, .5), (x, -2.9, 3.0), .16, '#5a3426', (10, 6, 4)[m.l], mat=WD) for x in (-6.8, -2.3, 2.3, 6.8)]
    swept(m, (-7.2, 7.2, -12, -2.8), 3.1, 4.8, 1.2, .9, .6, 'tile', '#8a4636'); m.box(-7, 7, -2.5, 0, -.4, .1, '#a88a74', BR, skip='u'); m.box(-1.6, 1.6, -2.6, -1.9, -.3, .35, '#8f867a', GR, skip='u')
@model('vn', 'cong', 'centre', 7, 2.5, 7)
def _(m):
    """a village gate: a masonry arch, a little roofed storey on top, two lamps"""
    n = 10 if m.l == 0 else 5 if m.l == 1 else 3; r_ = 1.4; zc = 2.3; A = [(r_ * math.cos(math.pi * i / n), zc + r_ * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for a, b in ((-3, -r_), (r_, 3)): m.box(a, b, -2.2, -.2, -.6, 4.4, W_, PL, paint=1, skip='u'); m.box(a - .05, b + .05, -2.25, -.15, -.6, .5, '#8f867a', BL, skip='u')
    for (a, z), (b, w) in zip(A, A[1:]):
        for y, s_ in ((-.2, 1), (-2.2, -1)): m.face([(a, y, z), (b, y, w), (b, y, 4.4), (a, y, 4.4)], (0, s_, 0), W_, PL, 1)
        m.face([(a, -.2, z), (b, -.2, w), (b, -2.2, w), (a, -2.2, z)], (-(a + b), 0, zc * 2 - z - w), '#e0d0a8', PL, ao=.8)
        m.l < 2 and m.face([(a * 1.02, -.17, zc + (z - zc) * 1.02), (b * 1.02, -.17, zc + (w - zc) * 1.02), (b * 1.16, -.17, zc + (w - zc) * 1.16), (a * 1.16, -.17, zc + (z - zc) * 1.16)], (0, 1, 0), '#a83428', PL)
    m.box(-3.15, 3.15, -2.35, -.05, 4.4, 4.62, '#e8dcc0', GR); vol(m, (-1.5, 1.5, -1.9, -.5), 5.7, 'plaster', {}, base=0, z0=4.6); swept(m, (-1.5, 1.5, -1.9, -.5), 5.7, .9, .5, .35, .5, 'tile', '#8a4636'); m.box(-1.1, 1.1, -.5, -.44, 4.9, 5.4, '#a83428', IR)
@model('vn', 'nhatho', 'centre', 12, 24, 24)
def _(m): church(m, 12, 24, 'plaster', 'tile', tower='front', th=17, spire=5, sur='#f2eee2', dc='#5a3a28', tcol='#8a4636', pitch=.6)
@model('vn', 'cho', 'centre', 16, 10, 5)
def _(m):
    """the market: an open hall, a tin roof, stalls with their heaps of fruit under parasols"""
    [m.bar((x, y, -.2), (x, y, 3.6), .1, '#6a7a7e', 6) for x in (-7.5, -2.5, 2.5, 7.5) for y in (-3, -9.5)]; [slab(m, [(-8, y0, 3.6), (8, y0, 3.6), (8, -6.2, 4.7), (-8, -6.2, 4.7)], .06, W_, ZN, 3) for y0 in (-2.4, -10)]; m.box(-8, 8, -10, 0, -.3, .1, '#a89c8c', GR, skip='u'); R = m.r
    for x in range(-6, 8, 3):
        for y in (-4.4, -7.8): m.box(x - 1, x + 1, y - .5, y + .5, .1, .8, R.choice(('#7a5a3a', '#4a7a8a', '#8a8a5a')), WD); m.l < 2 and [m.ball((x + R.uniform(-.8, .8), y + R.uniform(-.3, .3), .86), .15, R.choice(('#d9a632', '#c0392b', '#5f8a3a', '#e8c83a', '#d9622f')), .8, 6, 3) for _ in range(14 if m.l == 0 else 5)]
    for x, c in ((-5, '#c0392b'), (0, '#2f6aa8'), (4.6, '#3f8a5a')): m.bar((x, -1.2, 0), (x, -1.2, 2.5), .03, '#c8c4b8', 4); m.bar((x, -1.2, 2.2), (x, -1.2, 2.7), 1.3, c, (10, 8, 5)[m.l], .04)

# ---------------------------------------------------------------------------------------------- Vietnam's far north (Đồng Văn, Mã Pí Lèng)
region('hg', 'hagiang', native=['mapileng'], walls=['#c8985a', '#b8864c', '#d0a468', '#c08e54', '#b07e48'], trims=[['#4a3424', '#5a5a58'], ['#5a4030', '#5a5a58'], ['#3a4a50', '#6a6660']], farm=['fm_mais', 'fm_mais', 'fm_fascia', 'fm_muro', 'fm_risaia'], wear=.45, under={'color': '#a87a48', 'surface': 8})
HG = dict(wall='mud', rk='kawara', rc='#5c5a57', ws='board', sur='#6a5040', trim='#4a3424', door='board', dc='#4a3424', base=.6, bk='#8a857c', pitch=.55, out=.9, gab=.6, ww=.8, wh=.9, side_win=0, back_win=0)
def corn(m, x0, x1, y, z):
    """maize drying under the eave"""
    if m.l == 2: m.box(x0, x1, y - .1, y + .1, z - .5, z, '#d9a632', IR); return
    n = round((x1 - x0) / (.16 if m.l == 0 else .4)); [m.bar((x0 + (x1 - x0) * i / n, y, z), (x0 + (x1 - x0) * i / n, y, z - m.r.uniform(.35, .6)), .06 if m.l == 0 else .1, m.r.choice(('#d9a632', '#e0b548', '#c98f2a')), 5, .03) for i in range(n)]
def drystone(m, x0, x1, y, h=1.1, dp=.5):
    n = max(1, round((x1 - x0) / (.45 if m.l == 0 else 1.1 if m.l == 1 else 4))); R = m.r
    for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; m.box(a, b, y - dp / 2, y + dp / 2, -.4, h * R.uniform(.85, 1.1), R.choice(('#8f8a80', '#9a958c', '#858077', '#a09a8e')), BL, skip='u')
@model('hg', 'trinhtuong', 'house', 15, 12, 7)
def _(m):
    """the Hmong house: yellow rammed earth, one door and two small windows, grey tiles, its dry stone wall and gate"""
    house(m, 12, 7, y=-5, win_=2, H=3.6, **HG); corn(m, 1.4, 4.6, -4.6, 3.1); drystone(m, -7.5, -1.0, -.3); drystone(m, 1.0, 7.5, -.3); [m.box(s * 1.0 - .15, s * 1.0 + .15, -.5, -.1, -.3, 2.2, '#8a857c', BL) for s in (-1, 1)]
    slab(m, [(-1.6, .3, 2.2), (1.6, .3, 2.2), (1.6, -.3, 2.6), (-1.6, -.3, 2.6)], .1, '#5c5a57', T.TI, 0); slab(m, [(-1.6, -.9, 2.2), (1.6, -.9, 2.2), (1.6, -.3, 2.6), (-1.6, -.3, 2.6)], .1, '#5c5a57', T.TI, 0)
reg('hg', 'nho', 'house', 9, 7, win_=2, dx=-2.6, H=3.3, fn=lambda m: corn(m, 1.2, 3.2, .35, 2.9), _d=HG)
@model('hg', 'gac', 'house', 12, 9, 9, 2)
def _(m):
    """Đồng Văn's old street: two floors of earth, a timber gallery along the upper one, red lanterns"""
    house(m, 11, 7, y=-1.6, floors=2, fh=3.0, win_=[2, 3], **HG); z = 3.0; c = '#4a3424'; m.box(-5.5, 5.5, -1.6, -.1, z - .14, z, c, WD); rail(m, -5.4, 5.4, -.18, z, .95, c, .15 if m.l == 0 else .4); [m.box(x - .08, x + .08, -.3, -.12, -.2, 5.7, c, WD) for x in (-5.4, -1.8, 1.8, 5.4)]
    slab(m, [(-6.1, .5, 5.2), (6.1, .5, 5.2), (6.1, -1.6, 6.1), (-6.1, -1.6, 6.1)], .1, '#5c5a57', T.TI, 0); [m.ball((x, .1, 2.45), .24, '#c0302a', 1.1, 8, 5, glow=.25) for x in (-3.6, 0, 3.6)] if m.l < 2 else None
@model('hg', 'phodongvan', 'row', 7, 10, 8.4, 2)
def _(m): house(m, 7, 9, y=-1, floors=2, fh=3.0, win_=[1, 2], **HG); m.box(-3.5, 3.5, -1, 0, 2.9, 3.02, '#4a3424', WD); rail(m, -3.4, 3.4, -.1, 3.0, .9, '#4a3424', .15 if m.l == 0 else .4); corn(m, -2.8, 2.8, -.4, 5.6)
@model('hg', 'nhasan', 'house', 12, 9, 8.5)
def _(m):
    """the Tày house on stilts: a dark timber room over an open floor, a great roof of palm leaf, a ladder"""
    lifted(m, 2.1, 11, 8, lambda: house(m, 11, 8, y=-1, win_=3, H=2.3, side_win=1, back_win=2, **less(HG, 'wall', 'rk', 'rc', 'base', 'pitch', 'side_win', 'back_win', 'out') | {'wall': 'timber', 'rk': 'thatch', 'base': 0, 'pitch': .85, 'hip': 2.4, 'out': 1.1}), y=-1)
    [m.line([(x, -.9, 2.05), (x, .75, -.1)], .05, '#5a3e28', 4, mat=WD) for x in (-.5, .5)]; n = 8; [m.box(-.5, .5, -1 + 1.6 * i / n, -.8 + 1.6 * i / n, 2.05 - 2.0 * i / n, 2.12 - 2.0 * i / n, '#6a4a30', WD) for i in range(n)]
reg('hg', 'chuong', 'out', 6, 5, wall='timber', rk='thatch', H=2.2, win_=0, role='shed', _d=less(HG, 'wall', 'rk', 'rc'))
@model('hg', 'kho', 'out', 4, 4, 5, role='woodshed')
def _(m): granary(m, 3, 3, 1.8, 1.3, 'timber', 'kawara', '#5c5a57', False, .8); corn(m, -1.4, 1.4, .3, 2.9)
@model('hg', 'cho', 'centre', 20, 12, 7)
def _(m):
    """Đồng Văn's old market: stone posts, a long grey roof, open all round"""
    [m.box(x - .3, x + .3, y - .3, y + .3, -.3, 3.3, '#8f8a80', BL, skip='u') for x in (-9, -4.5, 0, 4.5, 9) for y in (-2, -10)]; roof(m, (-9.6, 9.6, -10.4, -1.6), 3.3, 2.6, 'x', .7, .5, 'kawara', rc='#5c5a57'); m.box(-9.6, 9.6, -10.4, 0, -.3, .15, '#9a948a', GR, skip='u')
    for x in (-7, -2.5, 2.2, 6.8): m.box(x - 1.2, x + 1.2, -5.2, -4.2, .15, .9, '#6a4a30', WD); m.l < 2 and [m.box(x - 1.1 + .4 * i, x - .8 + .4 * i, -5.1, -4.3, .9, 1.0 + m.r.uniform(0, .25), m.r.choice(('#2f3a6a', '#c0302a', '#d9a632', '#3f7a5a', '#7a3a7a')), IR) for i in range(6)]
@model('hg', 'truong', 'centre', 20, 10, 6.5)
def _(m):
    """the school: yellow walls, a veranda of square posts, the red flag on its pole"""
    house(m, 18, 7, y=-3, win_=5, H=3.4, **{**HG, 'wall': 'plaster', 'rc': '#8a4636', 'ws': 'frame', 'sur': '#f0e8d0', 'trim': '#3f6a5a', 'dc': '#3f6a5a', 'pitch': .45, 'ww': 1.2, 'wh': 1.4}); slab(m, [(-9.3, -.8, 2.9), (9.3, -.8, 2.9), (9.3, -3, 3.5), (-9.3, -3, 3.5)], .1, '#8a4636', T.TI, 0); [m.box(x - .13, x + .13, -1.1, -.84, 0, 2.9, '#f0e8d0', PL) for x in (-9, -4.5, 0, 4.5, 9)]
    m.bar((6, -.2, 0), (6, -.2, 6.2), .05, '#c8ccd0', 6); m.face([(6.05, -.2, 5.0), (7.7, -.2, 5.0), (7.7, -.2, 6.1), (6.05, -.2, 6.1)], (0, 1, 0), '#c8281e', IR); m.face([(6.05, -.21, 5.0), (7.7, -.21, 5.0), (7.7, -.21, 6.1), (6.05, -.21, 6.1)], (0, -1, 0), '#c8281e', IR); S = lambda r, a: (6.88 + r * math.sin(a), 5.55 + r * math.cos(a)); P = [S(.34 if i % 2 == 0 else .13, math.pi * i / 5) for i in range(10)]
    [m.face([(6.88, y, 5.55), (P[i][0], y, P[i][1]), (P[(i + 1) % 10][0], y, P[(i + 1) % 10][1])], (0, s, 0), '#f0c820', IR) for y, s in ((-.185, 1), (-.225, -1)) for i in range(10)] if m.l < 2 else None
@model('hg', 'dada', 'yard', 3, .6, 1.2, role='fence')
def _(m): drystone(m, -1.5, 1.5, 0, 1.05)

@model('hg', 'puerta', 'yard', 3.4, 0.4, 1.7, role='gate')
def _(m): [m.box(s * 1.45 - .2, s * 1.45 + .2, -.2, .2, -.4, 1.5, '#8a857c', BL, skip='u') for s in (-1, 1)]; [m.box(-1.2, 1.2, -.04, .04, z, z + .12, '#5a4030', WD) for z in (.2, .6, 1.0)]; [m.box(x - .05, x + .05, -.05, .05, .15, 1.15, '#5a4030', WD) for x in (-1.1, 0, 1.1)]; m.l < 2 and m.line([(-1.1, .06, .25), (1.1, .06, 1.05)], .035, '#5a4030', 4, mat=WD)
@model('hg', 'tuong', 'yard', 3, 0.6, 1.2, role='wall')
def _(m): drystone(m, -1.5, 1.5, 0, 1.2, .55)

# ---------------------------------------------------------------------------------------------- Tucson (the foot of Mount Lemmon) and Summerhaven (its top)
region('tu', 'tucson', native=['lemmon'], walls=['#c8a07a', '#d8b48c', '#b88a64', '#c49a78', '#e0c8a4', '#a87a5a'], trims=[['#3f6a6a', TILE], ['#6a4030', TILE], ['#2f5a7a', TILE], ['#5a4a3a', TILE]], farm=['fm_corral', 'fm_tuna', 'fm_muro'], wear=.1, under={'color': '#a8805a', 'surface': 8})
TU = dict(wall='plaster', roof_='flat', ws='deep', sur='#a87a5a', trim=W_, tp=2, door='panel', dc=W_, base=.1, bk='#b89a7c', par=.6, wd=.3)
def vigas(W, H, n=8): return lambda m: m.l < 2 and [m.bar((-W / 2 + W * (i + .5) / n, -.2, H - .35), (-W / 2 + W * (i + .5) / n, .45, H - .35), .1, '#6a4a30', 6, mat=WD, caps=True) for i in range(n)]
@model('tu', 'pueblo', 'house', 18, 13, 5, ell=1)
def _(m):
    """the desert house: earth-coloured boxes at two heights, beam ends, a covered porch, a cactus or two"""
    house(m, 11, 10, y=-3, win_=3, H=3.2, **TU); annex(m, (4.0, 9.0, -12, -1), 3.9, 'plaster', {**TU, 'ww': 1.6, 'wh': 1.4}, '#b89a7c', .6)
    with moved(m, lambda q: (q[0] + 6.5, q[1] - 1, q[2]), lambda n: n): vigas(5, 3.9, 5)(m)
    m.box(-5.5, 3.5, -3, -.4, 2.7, 2.9, '#6a4a30', WD); [m.bar((x, -.7, 0), (x, -.7, 2.7), .13, '#6a4a30', 7 if m.l < 2 else 4, mat=WD) for x in (-5.2, -1, 3.2)]; m.l < 2 and [m.bar((-5.3 + 8.6 * i / 9, -3, 2.62), (-5.3 + 8.6 * i / 9, -.1, 2.62), .07, '#6a4a30', 5, mat=WD) for i in range(10)]
    for x, h in ((-7.2, 3.2), (-6.4, 1.7)): m.bar((x, -.9, 0), (x, -.9, h), .22, '#5f7a4e', (10, 7, 5)[m.l], .2); m.ball((x, -.9, h), .2, '#5f7a4e', 1, 8, 4)
reg('tu', 'ranch', 'house', 17, 10, win_=4, rk='tile', pitch=.28, out=.8, hip=3, extras=('porch',), roof_='gable', _d=less(TU, 'roof_') | {'wall': 'brick', 'ws': 'case'})
reg('tu', 'casa', 'house', 10, 9, win_=2, H=3.4, fn=vigas(10, 3.4), _d=TU)
reg('tu', 'barrio', 'row', 9, 11, win_=2, H=3.9, wh=1.7, par=.5, _d=TU)
reg('tu', 'cochera', 'out', 7, 7, H=2.9, win_=0, side_win=0, back_win=0, dw=4.4, door='board', role='garage', _d=less(TU, 'door'))
reg('tu', 'tienda', 'centre', 13, 11, win_=0, H=4.0, extras=('shop', 'awning'), _d=TU)
@model('tu', 'mision', 'centre', 11, 20, 13)
def _(m): church(m, 11, 20, 'white', 'tile', tower='bell', dc='#5a3a26', sur='#b88a64', pitch=.28)

@model('tu', 'puerta', 'yard', 3.4, 0.4, 1.7, role='gate')
def _(m): [m.box(s * 1.45 - .2, s * 1.45 + .2, -.2, .2, -.4, 1.5, '#c49a78', PL, skip='u') for s in (-1, 1)]; [m.box(-1.2, 1.2, -.04, .04, z, z + .12, '#4a3a2e', WD) for z in (.2, .6, 1.0)]; [m.box(x - .05, x + .05, -.05, .05, .15, 1.15, '#4a3a2e', WD) for x in (-1.1, 0, 1.1)]; m.l < 2 and m.line([(-1.1, .06, .25), (1.1, .06, 1.05)], .035, '#4a3a2e', 4, mat=WD)
@model('tu', 'barda', 'yard', 3, 0.35, 1.3, role='wall')
def _(m): m.box(-1.5, 1.5, -.15, .15, -.4, 1.15, '#cfa680', PL, skip='u'); m.box(-1.5, 1.5, -.19, .19, 1.15, 1.24, '#b8875e', GR)
@model('tu', 'ocotillo', 'yard', 3, 0.3, 1.6, role='fence')
def _(m): [m.bar((-1.45 + 2.9 * i / N, m.r.uniform(-.03, .03), -.3), (-1.45 + 2.9 * i / N + m.r.uniform(-.05, .05), 0, m.r.uniform(1.25, 1.6)), .035, m.r.choice(('#7a6a52', '#8a7a60', '#6a5a46')), 4, mat=WD) for N in ((26, 13, 6)[m.l],) for i in range(N + 1)]; [m.bar((-1.5, .05, z), (1.5, .05, z), .02, '#5a4a3a', 4) for z in (.4, 1.0)]

region('sm', 'summerhaven', native=['lemmon'], walls=['#7a5636', '#8a6440', '#5f4a38', '#6a6a5a', '#9a7a56', '#5a6a5e'], trims=[['#2e4a3a', '#3f5a4a'], ['#e8e0cc', '#7a3428'], ['#6a2a20', '#5a5e62'], ['#e8e0cc', '#4a5a5e']], farm=['fm_staccionata'], wear=.15)
SM = dict(wall='board', rk='tin', ws='case', trim=W_, tp=2, door='board', dc=W_, base=.5, bk='#8a7f74', pitch=.85, out=.7, gab=.7, axis='y')
def gwin(m, z, y=0, w=1.0, h=1.0, x=0):
    if m.l == 2: return
    m.box(x - w / 2 - .1, x + w / 2 + .1, y, y + .05, z - .1, z + h + .1, W_, WD, paint=2, skip='b'); m.face([(x - w / 2, y + .06, z), (x + w / 2, y + .06, z), (x + w / 2, y + .06, z + h), (x - w / 2, y + .06, z + h)], (0, 1, 0), GLASS, IR, 0, 1); m.box(x - .03, x + .03, y + .05, y + .08, z, z + h, W_, WD, paint=2, skip='b')
def deck(W, y0=0, dp=2.6, z=1.0, under=True):
    def f(m):
        c = '#7a5a3c'; m.box(-W / 2, W / 2, y0, y0 + dp, z - .14, z, c, WD); rail(m, -W / 2 + .05, W / 2 - .05, y0 + dp - .06, z, .95, c, .16 if m.l == 0 else .5); [m.box(x - .09, x + .09, y0 + dp - .3, y0 + dp - .12, -1.2, z, '#5a4430', WD) for x in (-W / 2 + .2, 0, W / 2 - .2)]
        [m.box(W / 2 - 1.3, W / 2 - .2, y0 + dp + .28 * i, y0 + dp + .28 * (i + 1), -.3, z * (3 - i) / 4, c, WD, skip='u') for i in range(3)]
    return f
def on_deck(m, W, D, z, dp, **kw):
    with moved(m, lambda q: (q[0], q[1], q[2] + z), lambda n: n): house(m, W, D, y=-dp, **kw)
    m.box(-W / 2 + .1, W / 2 - .1, -dp - D + .1, -dp - .1, -1.2, z + .1, '#8a7f74', BL, skip='ut'); deck(W, -dp, dp, z)(m)
@model('sm', 'cabin', 'house', 8, 12, 8.6)
def _(m): on_deck(m, 8, 9, 1.0, 2.8, win_=2, side_win=2, back_win=1, H=3.0, chim=((3.2, -8),), **{**SM, 'base': 0}); gwin(m, 4.9, -2.8)
@model('sm', 'dosplantas', 'house', 9, 13, 11, 2)
def _(m): on_deck(m, 9, 10, 1.3, 2.8, floors=2, fh=2.8, win_=[2, 2], side_win=3, back_win=2, chim=((-3.6, -9),), **{**SM, 'base': 0, 'pitch': .75}); gwin(m, 7.7, -2.8)
@model('sm', 'aframe', 'house', 9, 12, 9.5)
def _(m):
    """an A-frame: the roof to the ground, a front of glass, a deck"""
    z = 1.0; H = 7.6; y0, y1 = -11.5, -2.4; [slab(m, [(s * 4.4, y1 + .7, z - .2), (0, y1 + .7, z + H), (0, y0 - .4, z + H), (s * 4.4, y0 - .4, z - .2)], .14, W_, ZN, 3) for s in (-1, 1)]
    for y, s in ((y1, 1), (y0, -1)): m.face([(-4.1, y, z), (4.1, y, z), (0, y, z + H - .3)], (0, s, 0), W_, WD, 1)
    y = y1 + .03; W2 = lambda h: 4.1 * (1 - h / (H - .3)); m.box(-4.1, 4.1, y0, y1, -1.2, z, '#8a7f74', BL, skip='u')
    for a, b in ((-2.9, -1.0), (-.9, .9), (1.0, 2.9)): m.face([(a, y, z + .1), (b, y, z + .1), (b, y, z + 2.2), (a, y, z + 2.2)] if abs(a + b) < 1 else ([(a, y, z + .1), (b, y, z + .1), (b, y, z + 2.2), (-W2(2.2) + .25, y, z + 2.2)] if a < 0 else [(a, y, z + .1), (b, y, z + .1), (W2(2.2) - .25, y, z + 2.2), (a, y, z + 2.2)]), (0, 1, 0), GLASS, IR, 0, 1)
    m.face([(-2.2, y, z + 2.7), (2.2, y, z + 2.7), (0, y, z + 6.3)], (0, 1, 0), GLASS, IR, 0, 1); m.box(-3.4, 3.4, y1, y1 + .12, z + 2.35, z + 2.6, '#7a5a3c', WD); m.box(-.07, .07, y1, y1 + .1, z, z + 6.4, '#7a5a3c', WD); deck(8.4, y1 + .1, 2.3, z)(m); flue(m, 1.6, -8, z + 4, z + 8.2, .12)
reg('sm', 'casita', 'house', 7, 8, win_=1, extras=('porch',), H=2.8, chim=((2.6, -5),), fn=lambda m: gwin(m, 3.7), _d=SM)
reg('sm', 'fila', 'row', 8, 10, floors=2, fh=2.8, win_=[1, 2], extras=('wbalcony',), fn=lambda m: gwin(m, 6.4), _d=SM)
@model('sm', 'store', 'centre', 14, 14, 9)
def _(m):
    """the general store: a timber front, a long porch with benches, a carved sign board, firewood"""
    house(m, 13, 11, y=-2.8, win_=0, H=3.8, extras=('shop',), **{**SM, 'pitch': .6}); z = .4; m.box(-7, 7, -2.8, 0, -.5, z, '#7a5a3c', WD, skip='u'); slab(m, [(-7.2, .2, 3.0), (7.2, .2, 3.0), (7.2, -2.8, 3.8), (-7.2, -2.8, 3.8)], .08, W_, ZN, 3); [m.bar((x, -.3, z), (x, -.3, 3.0), .13, '#6a4a30', 7 if m.l < 2 else 4, mat=WD) for x in (-6.6, -2.4, 2.4, 6.6)]
    m.box(-2.6, 2.6, -2.74, -2.62, 4.4, 5.3, '#4a3424', WD); m.box(-2.3, 2.3, -2.62, -2.58, 4.7, 5.0, '#e0c890', WD) if m.l < 2 else None; m.l < 2 and [m.bar((-6.4 + .22 * i, -2.6, z + .12 + .2 * j), (-6.4 + .22 * i, -2.1, z + .12 + .2 * j), .1, '#9a7450', 6, mat=WD, caps=True) for i in range(8) for j in range(4)]
@model('sm', 'fire', 'centre', 15, 12, 8)
def _(m):
    """the fire station: two red doors, stone to the sill"""
    B = (-7.5, 7.5, -11, 0); D2 = [O(x, .02, 3.6, 3.4, d=.2, door=1) for x in (-4.6, -.4)]; w = O(4.6, 1.2, 2.0, 1.4, d=.12); vol(m, B, 4.4, 'board', {'f': D2 + [w], 'l': openings(11, 3, 1.3, 1.1, 1.2, .1), 'r': openings(11, 3, 1.3, 1.1, 1.2, .1)}, h=2.6, axis='x', out=.7, gab=.5, rk='tin', base=.9, bk='#8f867a')
    for o in D2: m.box(o.x0, o.x1, -.2, -.12, o.z, o.z1, '#a82a22', IR); m.l < 2 and [m.box(o.x0, o.x1, -.12, -.1, z, z + .04, '#7a1e18', IR) for z in (.7, 1.4, 2.1, 2.8)]
    dress(m, w, 'case', W_, 2, STONE)
    for k in 'lr':
        with side(m, B, k): [dress(m, o, 'case', W_, 2, STONE) for o in openings(11, 3, 1.3, 1.1, 1.2, .1)]
reg('sm', 'lena', 'out', 5, 5, H=2.3, win_=0, side_win=0, back_win=0, dw=1.6, role='shed', _d={**SM, 'pitch': .6})

@model('sm', 'puerta', 'yard', 3.4, 0.4, 1.5999999999999999, role='gate')
def _(m): [m.box(s * 1.45 - .2, s * 1.45 + .2, -.2, .2, -.4, 1.4, '#6a4a30', WD, skip='u') for s in (-1, 1)]; [m.box(-1.2, 1.2, -.04, .04, z, z + .12, '#7a5a3c', WD) for z in (.2, .6, 1.0)]; [m.box(x - .05, x + .05, -.05, .05, .15, 1.15, '#7a5a3c', WD) for x in (-1.1, 0, 1.1)]; m.l < 2 and m.line([(-1.1, .06, .25), (1.1, .06, 1.05)], .035, '#7a5a3c', 4, mat=WD)
@model('sm', 'muro', 'yard', 3, 0.6, 0.9, role='wall')
def _(m): [m.box(-1.5 + a, -1.5 + b, -.25, .25, -.4, .7 * m.r.uniform(.85, 1.1), m.r.choice(('#9a8a76', '#8a7c6a', '#a89880')), BL, skip='u') for N in ((6, 3, 1)[m.l],) for a, b in [(3 * i / N, 3 * (i + 1) / N) for i in range(N)]]
@model('sm', 'cerca', 'yard', 3, 0.4, 1.2, role='fence')
def _(m): [m.box(x - .09, x + .09, -.09, .09, -.4, 1.15, '#6a5440', WD, skip='u') for x in (-1.45, 1.45)]; [m.bar((-1.55, .05, z + m.r.uniform(-.04, .04)), (1.55, .05, z + m.r.uniform(-.04, .04)), .065, '#8a7258', 6 if m.l == 0 else 4, mat=WD) for z in (.4, .75, 1.05)]

# ---------------------------------------------------------------------------------------------- Bogotá and La Calera (Alto de Patios)
region('bo', 'bogota', native=['patios'], walls=['#f2ece0', '#e8dcc8', '#f0e4d0', '#d8c8b0'], trims=[['#3a2a20', '#8a4a34'], ['#e8e0d0', '#7a4030'], ['#2f4a3a', '#8a4a34']], farm=['fm_staccionata', 'fm_corral', 'fm_agrumi'], wear=.15, under={'color': '#a86a50', 'surface': 1})
BO = dict(wall='brick', rk='tile', rc='#8a4a34', ws='case', trim=W_, tp=2, sur='#d8c8b0', door='panel', dc='#4a3020', base=.3, bk='#8a7a6c', pitch=.6, out=.45, ww=1.2, wh=1.4)
reg('bo', 'rosales', 'house', 12, 11, floors=2, fh=2.9, win_=[2, 3], hip=2, chim=((4.4, -4),), extras=('porch',), _d={**BO, 'pitch': .8})
@model('bo', 'inglesa', 'house', 13, 11, 11.5, 2)
def _(m):
    """the English-looking house of the northern hills: brick, a steep front gable half-timbered, a tall stack"""
    house(m, 12, 9, y=-2, floors=2, fh=2.9, win_=[2, 3], dx=-2.5, chim=((5.2, -5),), **{**BO, 'pitch': .85}); B = (.6, 5.6, -7, 0); vol(m, B, 5.6, 'brick', {'f': [O(0, .9, 2.2, 1.5, d=.12), O(0, 3.6, 1.8, 1.4, d=.12)]}, h=3.2, axis='y', out=.4, gab=.35, rk='tile', rc='#8a4a34', gk=('#f2efe6', IR, 0, None), base=.3, bk='#8a7a6c')
    with side(m, B, 'f'):
        [dress(m, o, 'case', W_, 2, STONE) for o in (O(0, .9, 2.2, 1.5, d=.12), O(0, 3.6, 1.8, 1.4, d=.12))]; m.l < 2 and [m.box(x - .07, x + .07, 0, .05, 5.6, 5.6 + 3.1 * (1 - abs(x) / 2.5), '#3a2a20', WD, skip='b') for x in (-1.6, -.8, 0, .8, 1.6)]; m.box(-2.5, 2.5, 0, .07, 5.5, 5.7, '#3a2a20', WD, skip='b')
reg('bo', 'campestre', 'house', 16, 11, win_=4, wall='lime', extras=('veranda',), hip=3, chim=((5, -5),), _d=less(BO, 'wall'))
def flats(W, D, n, fh=2.75):
    def f(m):
        for i in range(1, n): m.box(-W / 2 - .02, W / 2 + .02, 0, .1, i * fh - .12, i * fh + .06, '#d8c8b0', GR, skip='b')
        if m.l < 2: [m.box(x - 1.3, x + 1.3, 0, 1.0, i * fh - .1, i * fh + .85, '#b07a60', BR, skip='') for i in range(1, n) for x in (-W * .3, W * .3)]
        m.box(-1.6, 1.6, -D + 2, -D + 5, n * fh, n * fh + 2.6, '#b98e74', BR, skip='u')
    return f
reg('bo', 'edificio', 'row', 16, 14, floors=5, fh=2.75, win_=[2, 4, 4, 4, 4], side_win=1, back_win=2, roof_='flat', par=.8, rare=.1, fn=flats(16, 14, 5), Hm=16.4, _d=BO)
reg('bo', 'apartamentos', 'house', 18, 16, floors=6, fh=2.75, win_=[2, 3, 3, 3, 3, 3], ww=1.9, side_win=0, back_win=2, roof_='flat', par=.8, rare=.3, fn=flats(18, 16, 6), Hm=19.2, _d=BO)
reg('bo', 'fila', 'row', 7, 10, floors=2, fh=2.8, win_=[1, 2], _d=BO)
@model('bo', 'asadero', 'centre', 16, 13, 7)
def _(m):
    """the roadside grill on the climb: a thatch-dark timber roof, log posts, long tables, the smoking chimney"""
    m.box(-8, 8, -12.5, -.5, -.4, .25, '#a8765c', BR, skip='u'); roof(m, (-7.6, 7.6, -12, -1), 3.0, 3.2, 'x', .8, .6, 'tile', rc='#8a4a34'); [m.bar((x, y, .2), (x, y, 3.1), .16, '#6a4a30', 7 if m.l < 2 else 4, mat=WD) for x in (-7.2, -3.6, 0, 3.6, 7.2) for y in (-1.4, -7)]; vol(m, (-7.5, 7.5, -12, -7.6), 3.0, 'brick', {}, base=0, z0=0); chimney(m, 5, -9, 2.9, 7.0, 'brick', .5)
    for x in (-5.4, -1.8, 1.8, 5.4): m.box(x - .45, x + .45, -5.6, -2.6, .95, 1.03, '#8a6240', WD); m.l < 2 and [m.box(x + s * .8 - .16, x + s * .8 + .16, -5.5, -2.7, .65, .72, '#8a6240', WD) for s in (-1, 1)]; [m.box(x - .06, x + .06, y - .06, y + .06, .25, .95, '#5a4030', WD) for y in (-5.2, -3)]
reg('bo', 'tienda', 'centre', 9, 9, floors=2, fh=3.0, win_=[0, 2], extras=('shop', 'awning'), _d=BO)
@model('bo', 'capilla', 'centre', 10, 17, 15)
def _(m): church(m, 10, 17, 'lime', 'tile', rc='#8a4a34', tower='bell', dc='#4a3020', sur='#b98e74', pitch=.6)
reg('bo', 'garaje', 'out', 6, 6, win_=0, side_win=0, back_win=0, dw=2.8, door='board', role='garage', _d=less(BO, 'door'))

@model('bo', 'puerta', 'yard', 3.4, 0.4, 1.8, role='gate')
def _(m): [m.box(s * 1.45 - .2, s * 1.45 + .2, -.2, .2, -.4, 1.6, '#a8705a', BR, skip='u') for s in (-1, 1)]; [m.box(-1.2, 1.2, -.04, .04, z, z + .12, '#2f3a34', WD) for z in (.2, .6, 1.0)]; [m.box(x - .05, x + .05, -.05, .05, .15, 1.15, '#2f3a34', WD) for x in (-1.1, 0, 1.1)]; m.l < 2 and m.line([(-1.1, .06, .25), (1.1, .06, 1.05)], .035, '#2f3a34', 4, mat=WD)
@model('bo', 'muro', 'yard', 3, 0.35, 1.5, role='wall')
def _(m): m.box(-1.5, 1.5, -.13, .13, -.4, 1.3, '#b98e74', BR, skip='u'); m.box(-1.5, 1.5, -.17, .17, 1.3, 1.38, '#d8c8b0', GR)

if __name__ == '__main__':
    only = sys.argv[1:]; NOTE = 'tools/blender/homes/homes_new.py'
    for k in INFO:
        if not only or k in only: write(k, f'{INFO[k]["name"]}: {NOTE}')
    listed()

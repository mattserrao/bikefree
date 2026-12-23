"""Farmland, any region: vines, olives, orchards, fields, hay, rice, tea, coffee, terraces, and the walls and fences along them. [building sets, 20 Dec 2026]
(owner: "Expand to include farmland pieces")
    python3 tools/blender/homes/homes_farm.py        → models/homes/homes-fm.json
A piece's front is +Y, its middle on the ground at the origin; rows run along x, so a field is pieces side by side (homes.js "fields").
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
k = lambda *a, **q: kit('fm', *a, **q)
SOIL, DRY, GRASS = '#7a5e44', '#a08a6a', '#6f7f42'


def ground(m, w, d, col=SOIL, z=.02): m.face([(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z)], Z, col, GR, ao=.9)


def tree(m, x, y, trunk, h, r, cols, n=260, sq=.8, lean=0, tcol='#5a4a3a', blob=None):
    """a small tree: a crooked trunk, a crown of leaves round a few hearts"""
    R = m.r; m.line([(x, y, 0), (x + lean * .4, y, h * .45), (x + lean, y + R.uniform(-.1, .1), h * .7)], trunk, tcol, 6 if m.l == 0 else 4, mat=WD)
    C = [(x + lean + R.gauss(0, r * .45), y + R.gauss(0, r * .45), h * .72 + R.gauss(0, r * .3 * sq)) for _ in range(5)]
    m.l == 2 and m.ball((x + lean, y, h * .75), r * .95, cols[0], sq, 6, 3)
    m.leaves(n, lambda R: (lambda c: (c[0] + R.gauss(0, r * .5), c[1] + R.gauss(0, r * .5), c[2] + R.gauss(0, r * .4 * sq)))(R.choice(C)), cols, .16 * (r / 1.2) ** .4, (0, .3, 1), .7)
    blob and m.l == 0 and [m.ball((lambda c: (c[0] + R.gauss(0, r * .55), c[1] + R.gauss(0, r * .55), c[2] + R.gauss(0, r * .35)))(R.choice(C)), .05, blob, 1, 5, 2) for _ in range(30)]


# ---------------------------------------------------------------------------------------------- rows
@k(10.0, 2.4, 1.8, 0, 'farm', role='vines')
def fm_vigna(m):
    """a row of vines on wires, 10 m"""
    ground(m, 10, 2.4, '#7a6a4e'); P = [-4.9 + 9.8 * i / 4 for i in range(5)]; [m.bar((x, 0, -.3), (x, 0, 1.7), .045, '#7a6a52', 5, mat=WD) for x in P]
    m.l < 2 and [m.bar((-4.9, 0, z), (4.9, 0, z), .005, '#8f9290', 3) for z in (.7, 1.1, 1.5)]
    for i in range(12 if m.l < 2 else 0): x = -4.6 + 9.2 * i / 11; m.line([(x, 0, 0), (x + .05, 0, .5), (x - .04, 0, .72)], .035, '#5a4632', 4, mat=WD)
    m.leaves((520, 200, 60)[m.l], lambda R: (R.uniform(-4.9, 4.9), R.gauss(0, .2), R.uniform(.7, 1.65)), ('#5a7a34', '#6a8a3a', '#4e6a2e', '#7a8a3a', '#8a7a30'), .13, (0, 1, .4), .5)
    m.l == 2 and [m.face([(-4.9, s * .22, .7), (4.9, s * .22, .7), (4.9, s * .22, 1.6), (-4.9, s * .22, 1.6)], (0, s, 0), '#5f7a36', IR) for s in (-1, 1)]


@k(10.0, 2.0, 1.0, 0, 'farm', role='vines')
def fm_alberello(m):
    """bush vines, each its own low cup, no wires (the dry south: Cyclades, Provence, Mallorca)"""
    ground(m, 10, 2.0, DRY)
    for i in range(7): x = -4.3 + 8.6 * i / 6; R = m.r; m.line([(x, 0, 0), (x, 0, .3)], .06, '#5a4632', 4, mat=WD); m.leaves((70, 30, 8)[m.l], lambda R: (x + R.gauss(0, .4), R.gauss(0, .35), .2 + abs(R.gauss(0, .3))), ('#6a8a3a', '#7a9a40', '#5a7a34'), .14, (0, 0, 1), .6)


@k(12.0, 12.0, 4.5, 0, 'farm', role='orchard')
def fm_ulivi(m):
    """two old olive trees on dry ground, a stone wall behind"""
    tree(m, -3, 1, .2, 3.8, 1.9, ('#7f8a66', '#8f9a74', '#6f7a5a', '#a0a882'), 520, .6, .6, '#6a5e4e'); tree(m, 3.2, -2, .17, 3.2, 1.6, ('#7f8a66', '#8f9a74', '#6f7a5a'), 420, .6, -.4, '#6a5e4e')


@k(12.0, 5.0, 3.6, 0, 'farm', role='orchard')
def fm_meli(m):
    """a row of three apple trees, fruit on them"""
    [tree(m, x, 0, .1, 3.0, 1.3, ('#4f6a34', '#5d7a3c', '#6a8a42'), 300, .8, 0, '#5a4a3a', '#b5302a') for x in (-4, 0, 4)]


@k(12.0, 5.0, 3.2, 0, 'farm', role='orchard')
def fm_agrumi(m):
    """lemons or oranges: round dark trees, the fruit showing"""
    [tree(m, x, 0, .09, 2.6, 1.3, ('#2f4a28', '#3a5a2e', '#466a34'), 340, .9, 0, '#4a3e32', '#e0b52a') for x in (-4, 0, 4)]


@k(10.0, 6.0, .8, 0, 'farm', role='rows')
def fm_lavanda(m):
    """lavender in its rows"""
    ground(m, 10, 6, '#9a8466')
    for j in range(4): y = -2.25 + 1.5 * j; m.box(-4.8, 4.8, y - .3, y + .3, 0, .25, '#7a8a6a', IR) if m.l == 2 else m.leaves((260, 110, 0)[m.l], lambda R: (R.uniform(-4.8, 4.8), y + R.gauss(0, .2), .1 + abs(R.gauss(0, .25))), ('#7a68a8', '#8a74b8', '#6a5a98', '#7f8a6a'), .1, (0, 0, 1), .8)


@k(10.0, 8.0, 2.4, 0, 'farm', role='crop')
def fm_mais(m):
    """maize, high in summer"""
    ground(m, 10, 8)
    for j in range(8 if m.l < 2 else 0):
        y = -3.5 + j
        for i in range((16, 8)[m.l]): x = -4.7 + 9.4 * i / ((16, 8)[m.l] - 1) + m.r.uniform(-.1, .1); h = m.r.uniform(1.9, 2.4); m.bar((x, y, 0), (x, y, h), .02, '#8a9a4a', 3); m.leaves((5, 3)[m.l], lambda R: (x + R.gauss(0, .2), y + R.gauss(0, .2), R.uniform(.5, h)), ('#6a8a3a', '#7a9a40', '#8a9a4a', '#b0a050'), .18, (0, 0, .3), 1)
    m.l == 2 and [m.face([(-5, s * 4, 0), (5, s * 4, 0), (5, s * 4, 2.2), (-5, s * 4, 2.2)], (0, s, 0), '#7a8a40', IR) for s in (-1, 1)] and m.face([(-5, -4, 2.2), (5, -4, 2.2), (5, 4, 2.2), (-5, 4, 2.2)], Z, '#8a9a4a', IR)


@k(6.0, 5.0, 1.6, 0, 'farm', role='hay')
def fm_rotoballe(m):
    """round bales left in the field"""
    n = 16 if m.l == 0 else 8
    for x, y, a in ((-1.8, .8, .2), (.4, -.6, 1.1), (2.2, 1.0, -.4)):
        u, v = math.cos(a), math.sin(a); c = lambda t, s: (x + u * s * .65 + v * math.cos(t) * .0, y + v * s * .65, .75 + math.sin(t) * .75)
        for i in range(n): t, q = math.tau * i / n, math.tau * (i + 1) / n; P = lambda t, s: (x + u * s * .65 - v * math.cos(t) * .75, y + v * s * .65 + u * math.cos(t) * .75, .75 + math.sin(t) * .75); m.face([P(t, -1), P(q, -1), P(q, 1), P(t, 1)], (-v * math.cos((t + q) / 2), u * math.cos((t + q) / 2), math.sin((t + q) / 2)), '#c9b27a', WD)
        for s in (-1, 1): m.face([(lambda t: (x + u * s * .65 - v * math.cos(t) * .75, y + v * s * .65 + u * math.cos(t) * .75, .75 + math.sin(t) * .75))(math.tau * i / n) for i in range(n)], (u * s, v * s, 0), '#b8a066', WD)


@k(4.0, 3.0, 2.0, 0, 'farm', role='hay')
def fm_balle(m):
    """small square bales stacked under a tarpaulin"""
    for j in range(3):
        for i in range(4 - j): x = -1.5 + i + j * .5; m.box(x - .48, x + .48, -1.2, 1.2, j * .5, j * .5 + .48, m.r.choice(('#c9b27a', '#bca56c', '#d2bc86')), WD)
    m.l < 2 and m.face([(-1.6, 1.25, 1.45), (1.6, 1.25, 1.45), (1.6, -1.25, 1.45), (-1.6, -1.25, 1.45)], Z, '#3f5a6a', IR, 0, .2)


@k(3.0, 3.0, 4.2, 0, 'farm', role='hay')
def fm_pagliaio(m):
    """a haystack round its pole (Andes, Alps, the Balkans)"""
    n = 12 if m.l == 0 else 6; m.bar((0, 0, 0), (0, 0, 4.2), .05, '#6a5640', 4, mat=WD); P = [(0, 1.3), (1.5, 1.35), (2.8, .9), (3.6, .3), (3.8, .05)]
    for (z, r), (q, s) in zip(P, P[1:]):
        for i in range(n): a, b = math.tau * i / n, math.tau * (i + 1) / n; m.face([(math.cos(a) * r, math.sin(a) * r, z), (math.cos(b) * r, math.sin(b) * r, z), (math.cos(b) * s, math.sin(b) * s, q), (math.cos(a) * s, math.sin(a) * s, q)], (math.cos((a + b) / 2), math.sin((a + b) / 2), (r - s) / (q - z + .01)), '#b8a066', WD)


@k(8.0, 1.2, 2.2, 0, 'farm', role='hay')
def fm_hesje(m):
    """hay hung to dry on wires between poles (Norway, the Alps)"""
    [m.bar((x, 0, -.3), (x + .1 * (x > 0), 0, 2.1), .05, '#6a5640', 4, mat=WD) for x in (-3.9, -1.3, 1.3, 3.9)]
    for z0 in (.35, 2.0) if m.l == 2 else ():
        pass
    for s in (-1, 1): m.face([(-3.9, s * .12, .3), (3.9, s * .12, .3), (3.9, s * .05, 2.0), (-3.9, s * .05, 2.0)], (0, s, .1), '#9a8a50', WD, ao=.8)
    m.l < 2 and m.leaves((300, 120)[m.l], lambda R: (R.uniform(-3.9, 3.9), R.choice((-.14, .14)), R.uniform(.3, 2.0)), ('#a09050', '#8a8040', '#b0a060'), .12, (0, 1, 0), .3)


@k(12.0, 9.0, .6, 0, 'farm', role='paddy')
def fm_risaia(m):
    """a rice field: water between earth banks, the rice in rows"""
    m.face([(-5.6, -4.1, .0), (5.6, -4.1, .0), (5.6, 4.1, .0), (-5.6, 4.1, .0)], Z, '#6f7f6a', IR, 0, .85)
    for a, b, q, r in ((-6, 6, -4.5, -4.1), (-6, 6, 4.1, 4.5), (-6, -5.6, -4.1, 4.1), (5.6, 6, -4.1, 4.1)): m.box(a, b, q, r, -.3, .28, '#7a6a4e', GR, skip='u'); m.leaves((40, 10, 0)[m.l], lambda R: (R.uniform(a, b), R.uniform(q, r), .3), ('#6f7f42', '#8a8a4a'), .12, (0, 0, 1), .6)
    for j in range(16 if m.l < 2 else 0):
        y = -3.7 + j * .5
        for i in range((22, 11)[m.l]): x = -5.3 + 10.6 * i / ((22, 11)[m.l] - 1); m.leaves(2, lambda R: (x + R.gauss(0, .03), y + R.gauss(0, .03), .18), ('#7a9a40', '#8aa848', '#6a8a3a'), .15, (0, 0, 1), .5)


@k(10.0, 6.0, 1.3, 0, 'farm', role='tea')
def fm_te(m):
    """tea clipped into rounded rows"""
    ground(m, 10, 6, '#6a5a42')
    for j in range(4):
        y = -2.25 + j * 1.5; n = 10 if m.l == 0 else 5
        for i in range(n): a, b = math.pi * i / n, math.pi * (i + 1) / n; m.face([(-4.8, y + math.cos(a) * .55, math.sin(a) * 1.1), (4.8, y + math.cos(a) * .55, math.sin(a) * 1.1), (4.8, y + math.cos(b) * .55, math.sin(b) * 1.1), (-4.8, y + math.cos(b) * .55, math.sin(b) * 1.1)], (0, math.cos((a + b) / 2), math.sin((a + b) / 2)), '#3f5f2e', IR)
        m.l == 0 and m.leaves(160, lambda R: (R.uniform(-4.8, 4.8), y + R.uniform(-.5, .5), 1.0 + R.uniform(0, .15)), ('#5a8a3a', '#6a9a40', '#4a7a34'), .1, (0, 0, 1), .4)


@k(10.0, 6.0, 4.5, 0, 'farm', role='rows')
def fm_cafe(m):
    """coffee under plantain: shrubs in rows, broad leaves over them"""
    ground(m, 10, 6, '#5a4632')
    for j in range(3):
        y = -2 + 2 * j
        for i in range(5): x = -4 + 2 * i + (j % 2) * .8; m.leaves((70, 30, 8)[m.l], lambda R: (x + R.gauss(0, .45), y + R.gauss(0, .45), .3 + R.uniform(0, 1.4)), ('#2f4a28', '#3a5a2e', '#466a34', '#8a2a20'), .11, (0, 0, .4), .8)
    banana(m, -2.8, 1.2)


def banana(m, x, y, h=4.0):
    m.bar((x, y, 0), (x, y, h * .7), .12, '#7a8a54', 6, .08); n = (8, 5, 3)[m.l]
    for i in range(n):
        a = math.tau * i / n + .3; d = (math.cos(a), math.sin(a)); L = 1.8; P = [(x + d[0] * L * t, y + d[1] * L * t, h * .7 + .9 * math.sin(math.pi * t * .8)) for t in (0, .5, 1)]; w = (-d[1] * .3, d[0] * .3, 0)
        for p, q in zip(P, P[1:]): m.face([(p[0] - w[0], p[1] - w[1], p[2]), (q[0] - w[0], q[1] - w[1], q[2]), (q[0] + w[0], q[1] + w[1], q[2]), (p[0] + w[0], p[1] + w[1], p[2])], (0, 0, 1), '#5f8a36', IR); m.face([(p[0] + w[0], p[1] + w[1], p[2] - .01), (q[0] + w[0], q[1] + w[1], q[2] - .01), (q[0] - w[0], q[1] - w[1], q[2] - .01), (p[0] - w[0], p[1] - w[1], p[2] - .01)], (0, 0, -1), '#4f7a2e', IR)


@k(6.0, 6.0, 4.5, 0, 'farm', role='orchard')
def fm_platanos(m):
    """a stand of plantain (the tropics)"""
    [banana(m, x, y, h) for x, y, h in ((-1.6, -1, 4.2), (.8, .9, 3.6), (1.9, -1.6, 4.5), (-.4, 2.0, 3.0))]


@k(10.0, 6.0, 3.2, 0, 'farm', role='crop')
def fm_cana(m):
    """sugar cane (Valle del Cauca)"""
    ground(m, 10, 6)
    for j in range(6 if m.l < 2 else 0):
        y = -2.5 + j
        for i in range((14, 7)[m.l]): x = -4.7 + 9.4 * i / ((14, 7)[m.l] - 1) + m.r.uniform(-.15, .15); h = m.r.uniform(2.6, 3.2); m.bar((x, y, 0), (x + m.r.uniform(-.2, .2), y, h), .025, '#9a9a52', 3); m.leaves((4, 2)[m.l], lambda R: (x + R.gauss(0, .3), y + R.gauss(0, .3), R.uniform(h * .6, h)), ('#5a8a3a', '#7a9a40', '#9aa850'), .25, (0, 0, .2), 1)
    m.l == 2 and m.box(-5, 5, -3, 3, 0, 3.0, '#6a8a3a', IR)


@k(12.0, 4.0, 2.2, 0, 'farm', role='terrace')
def fm_fascia(m):
    """a terrace: its dry stone wall to the front, crops on the shelf it holds (Liguria, the Andes, Japan)"""
    m.box(-6, 6, -.4, 0, -.6, 1.6, '#8f897e', BL, skip='u'); m.face([(-6, -4, 1.6), (6, -4, 1.6), (6, -.4, 1.6), (-6, -.4, 1.6)], Z, SOIL, GR)
    m.l < 2 and m.box(-6.02, 6.02, -.45, .03, 1.55, 1.68, '#9a9488', GR)
    for j in range(3): y = -1 - j; m.leaves((150, 60, 12)[m.l], lambda R: (R.uniform(-5.8, 5.8), y + R.gauss(0, .15), 1.65 + abs(R.gauss(0, .25))), ('#5d7a42', '#6f8a46', '#4f6a38', '#8a9a4a'), .12, (0, 0, 1), .6)


@k(12.0, 4.0, 2.2, 0, 'farm', role='terrace')
def fm_andenes(m):
    """an Inca terrace: fitted stone, battered, maize and potatoes above"""
    m.face([(-6, .3, -.6), (6, .3, -.6), (6, 0, 1.8), (-6, 0, 1.8)], (0, 1, .12), '#8f8a80', IN); [m.face([(x, .3, -.6), (x, 0, 1.8), (x, -4, 1.8), (x, -4, -.6)], (s, 0, 0), '#8f8a80', IN) for x, s in ((-6, -1), (6, 1))]; m.face([(-6, -4, 1.8), (6, -4, 1.8), (6, 0, 1.8), (-6, 0, 1.8)], Z, '#6a5440', GR)
    for j in range(3): y = -.8 - 1.1 * j; m.leaves((140, 60, 12)[m.l], lambda R: (R.uniform(-5.8, 5.8), y + R.gauss(0, .15), 1.85 + abs(R.gauss(0, .2))), ('#5d7a42', '#7a8a4a', '#8a6a3a', '#a04a3a'), .12, (0, 0, 1), .6)


@k(10.0, 6.0, 1.2, 0, 'farm', role='crop')
def fm_quinoa(m):
    """quinoa, red and gold, on the altiplano"""
    ground(m, 10, 6, '#8a7458')
    for j in range(5): y = -2.4 + 1.2 * j; m.leaves((180, 70, 14)[m.l], lambda R: (R.uniform(-4.8, 4.8), y + R.gauss(0, .2), .2 + abs(R.gauss(0, .5))), ('#a03a2a', '#c05a2a', '#c99a3a', '#8a7a3a', '#6f7a3a'), .12, (0, 0, .6), .8)


@k(5.0, 1.4, 1.8, 0, 'farm', role='fieldfence')
def fm_tuna(m):
    """a hedge of prickly pear (Morocco, the Andes, the Cape)"""
    R = m.r
    for i in range((12, 6, 3)[m.l]):
        x = -2.3 + 4.6 * i / ((12, 6, 3)[m.l] - 1); z = 0
        for j in range(3): w = .32 - .04 * j; a = R.uniform(-.5, .5); c = (x + math.sin(a) * .2, R.uniform(-.2, .2), z + .3 + j * .5); n = 7 if m.l < 2 else 4; m.face([(c[0] + math.cos(math.tau * q / n) * w * math.cos(a), c[1] + R.uniform(-.02, .02), c[2] + math.sin(math.tau * q / n) * w * 1.2) for q in range(n)], (0, 1, 0), R.choice(('#6f8a4a', '#7a9a52', '#5f7a40')), IR); m.face([(c[0] + math.cos(math.tau * q / n) * w * math.cos(a), c[1] - .04, c[2] + math.sin(math.tau * q / n) * w * 1.2) for q in range(n)][::-1], (0, -1, 0), '#5f7a40', IR)


@k(5.0, 1.4, 1.3, 0, 'farm', role='fieldfence')
def fm_terraplen(m):
    """an earth bank faced with stone, a hedge on top (Isle of Man, the Basque hills, Asturias)"""
    m.face([(-2.5, .7, -.3), (2.5, .7, -.3), (2.5, .35, 1.0), (-2.5, .35, 1.0)], (0, 1, .3), '#8a8274', BL); m.face([(2.5, -.7, -.3), (-2.5, -.7, -.3), (-2.5, -.35, 1.0), (2.5, -.35, 1.0)], (0, -1, .3), '#7a7a5a', GR); m.face([(-2.5, -.35, 1.0), (2.5, -.35, 1.0), (2.5, .35, 1.0), (-2.5, .35, 1.0)], Z, '#5a6a3a', IR)
    m.leaves((260, 100, 20)[m.l], lambda R: (R.uniform(-2.5, 2.5), R.gauss(0, .3), 1.0 + abs(R.gauss(0, .5))), ('#4f6a34', '#5d7a3c', '#6a7a3a', '#c9b030'), .14, (0, .2, 1), .6)


@k(5.0, .3, 1.3, 0, 'farm', role='fieldfence')
def fm_staccionata(m):
    """a split-rail fence (the mountains, the US)"""
    [m.bar((x, 0, -.3), (x, 0, 1.25), .07, '#7a6a56', 5, mat=WD) for x in (-2.4, 0, 2.4)]; [m.bar((-2.5, 0, z), (2.5, 0, z + .03), .05, '#8a7a62', 5, mat=WD) for z in (.45, 1.0)]


@k(5.0, .6, .9, 0, 'farm', role='fieldfence')
def fm_muro(m):
    """a field's dry stone wall"""
    m.box(-2.5, 2.5, -.28, .28, -.5, .7, '#8f897e', BL, skip='u'); m.l < 2 and [m.box(-2.5 + .5 * i, -2.0 + .5 * i, -.24, .24, .7, .78 + .08 * m.r.random(), '#8a847a', GR) for i in range(10)]


@k(9.0, 9.0, 1.3, 0, 'farm', role='pen')
def fm_corral(m):
    """a round stone pen"""
    n = (20, 12, 8)[m.l]
    for i in range(n):
        if i == 0: continue
        a, b = math.tau * i / n, math.tau * (i + 1) / n; P = lambda t, r, z: (math.cos(t) * r, math.sin(t) * r, z)
        for r, s in ((4.3, 1), (3.8, -1)): m.face([P(a, r, -.3), P(b, r, -.3), P(b, r, 1.1), P(a, r, 1.1)], (math.cos((a + b) / 2) * s, math.sin((a + b) / 2) * s, 0), '#8f897e', BL)
        m.face([P(a, 3.8, 1.1), P(b, 3.8, 1.1), P(b, 4.3, 1.1), P(a, 4.3, 1.1)], Z, '#9a9488', GR)


@k(3.0, 1.0, .7, 0, 'farm', role='pen')
def fm_abbeveratoio(m):
    """a stone trough, water in it"""
    m.box(-1.4, 1.4, -.45, .45, 0, .65, '#9a9488', GR, skip='u'); m.face([(-1.3, -.35, .6), (1.3, -.35, .6), (1.3, .35, .6), (-1.3, .35, .6)], Z, '#3a4a4a', IR, 0, .9)


@k(4.0, 4.0, 8.5, 0, 'farm', role='pen')
def fm_mulino(m):
    """a windpump on its tower, its tank (the Pampas, the Karoo, the outback)"""
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.bar((a * 1.2, b * 1.2, 0), (a * .15, b * .15, 7.2), .04, '#8f9593', 4)
    for z in (1.5, 3.5, 5.5): s = 1.2 - z / 7.2 * 1.05; [m.bar((a * s, b * s, z), (c * s, d * s, z), .02, '#8f9593', 3) for (a, b), (c, d) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))] if m.l < 2 else None
    n = (16, 8, 6)[m.l]
    for i in range(n): a = math.tau * i / n; m.face([(0, .3, 7.6), (math.cos(a) * 1.5, .3, 7.6 + math.sin(a) * 1.5), (math.cos(a + .25) * 1.5, .35, 7.6 + math.sin(a + .25) * 1.5)], (0, 1, 0), '#c9ccc8', IR, gloss=.3)
    m.box(-.1, .1, -1.6, .3, 7.5, 7.7, '#8f9593', IR); m.face([(-.02, -1.6, 7.3), (-.02, -.6, 7.3), (-.02, -.6, 8.1), (-.02, -1.6, 7.8)], (1, 0, 0), '#c9ccc8', IR); m.bar((2.6, 0, 0), (2.6, 0, 1.4), 1.0, '#9aa0a0', 12 if m.l == 0 else 6, mat=ZN)


@k(5.0, 5.0, 12.0, 0, 'farm', role='pen')
def fm_silo(m):
    """a steel silo"""
    n = 18 if m.l == 0 else 8; m.bar((0, 0, 0), (0, 0, 10), 2.2, '#c9ccc8', n, mat=ZN); m.bar((0, 0, 10), (0, 0, 11.8), 2.25, '#b8bcb8', n, .3, ZN); m.l < 2 and m.line([(2.25, 0, 0), (2.25, 0, 11)], .03, '#8f9593', 4)


@k(4.2, 2.0, 2.6, 0, 'farm', role='pen', rare=.4)
def fm_trattore(m):
    """an old tractor left at the field's edge"""
    m.box(-.8, 1.4, -.45, .45, .7, 1.4, '#a03a2a', IR, gloss=.2); m.box(-1.2, -.3, -.6, .6, .75, 1.75, '#8a3020', IR, gloss=.2); m.box(-1.25, -.25, -.65, .65, 2.4, 2.48, '#a03a2a', IR); [m.box(x - .04, x + .04, s * .6, s * .6 + .04 * s, 1.75, 2.4, '#333333', IR) for x in (-1.2, -.3) for s in (-1, 1)] if m.l < 2 else None
    n = 14 if m.l == 0 else 7; [m.bar((x, s * w, r), (x, s * (w + t), r), r, '#1d1d1c', n, caps=True) for x, r, w, t in ((-1.0, .75, .55, .38), (1.1, .42, .45, .22)) for s in (-1, 1)]; m.bar((1.0, 0, 1.4), (1.0, 0, 2.2), .05, '#333333', 5)


@k(3.0, 1.2, .9, 0, 'farm', role='pen', rare=.3)
def fm_arnie(m):
    """beehives on a bench"""
    m.box(-1.4, 1.4, -.4, .4, .3, .36, '#7a6248', WD); [m.box(x - .3, x + .3, -.25, .25, .36, .9, c, WD) for x, c in ((-.9, '#e6dcc0'), (0, '#9ab0c0'), (.9, '#e0c070'))]


@k(5.0, 5.0, 4.0, 0, 'farm', role='orchard')
def fm_bambu(m):
    """a clump of bamboo (Japan, Colombia's guadua)"""
    R = m.r
    for i in range((18, 9, 5)[m.l]): x, y = R.gauss(0, .8), R.gauss(0, .8); h = R.uniform(4, 7); lx = x * .5 + R.uniform(-.6, .6); m.line([(x, y, 0), (x + lx * .4, y, h * .6), (x + lx, y, h)], .05, R.choice(('#8a9a52', '#7a8a48', '#9aa860')), 4)
    m.leaves((400, 160, 40)[m.l], lambda R: (R.gauss(0, 1.5), R.gauss(0, 1.5), R.uniform(2.5, 6.5)), ('#6a8a3a', '#7a9a40', '#5a7a34'), .18, (0, 0, .2), 1)


@k(12.0, 12.0, 9.0, 0, 'farm', role='orchard')
def fm_palmeral(m):
    """date palms round an irrigated plot (the Sahara's edge)"""
    ground(m, 12, 12, '#6a5a3a'); R = m.r
    for x, y, h in ((-3.5, -2, 8), (2.5, 2.8, 9), (3.6, -3.5, 7), (-2, 3.4, 6)):
        m.line([(x, y, 0), (x + .3, y, h * .5), (x + .6, y + .2, h)], .2, '#7a6a52', 6 if m.l == 0 else 4, mat=WD); n = (14, 8, 5)[m.l]
        for i in range(n): a = math.tau * i / n; d = (math.cos(a), math.sin(a)); L = 2.6; P = [(x + .6 + d[0] * L * t, y + .2 + d[1] * L * t, h + 1.0 * math.sin(math.pi * t) - 1.6 * t * t) for t in (0, .5, 1)]; w = (-d[1] * .22, d[0] * .22); [m.face([(p[0] - w[0], p[1] - w[1], p[2]), (q[0] - w[0], q[1] - w[1], q[2]), (q[0] + w[0], q[1] + w[1], q[2]), (p[0] + w[0], p[1] + w[1], p[2])], (0, 0, 1), '#6a7a3a', IR) for p, q in zip(P, P[1:])]
    m.leaves((200, 80, 20)[m.l], lambda R: (R.uniform(-5.5, 5.5), R.uniform(-5.5, 5.5), .1 + abs(R.gauss(0, .2))), ('#6f8a46', '#5d7a42', '#8a9a4a'), .14, (0, 0, 1), .6)


@k(16.0, 14.0, 1.2, 0, 'farm', role='vines')
def fm_zoco(m):
    """Lanzarote's wine: pits in black cinder, a vine in each, a half ring of lava stones against the wind [new regions, 22 Dec 2026]"""
    B, D = '#2b2726', '#383231'; n = (18, 10, 6)[m.l]; R = m.r; C = [(x + (2.6 if j % 2 else 0) - 1.3, y) for j, y in enumerate((-4.7, 0, 4.7)) for x in (-5.2, 0, 5.2)]; ground(m, 16, 14, B, .03)
    for x, y in C:
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n; p = lambda t, r, z: (x + math.cos(t) * r, y + math.sin(t) * r, z)
            m.face([p(a, 2.25, .06), p(b, 2.25, .06), p(b, 1.7, .3), p(a, 1.7, .3)], (math.cos(a), math.sin(a), 1), D, GR); m.face([p(a, 1.7, .3), p(b, 1.7, .3), (x, y, .05)], (-math.cos(a) * .3, -math.sin(a) * .3, 1), B, GR, ao=.75)
        q = (13, 8, 4)[m.l]
        for i in range(q):
            t = math.pi * (.02 + .96 * i / (q - 1)) + .25; c, s = math.cos(t) * 1.95, math.sin(t) * 1.95; w = math.pi * 1.95 / q * .56; h = .72 * R.uniform(.85, 1.15); u = Vector((-math.sin(t), math.cos(t), 0)); v = Vector((math.cos(t), math.sin(t), 0)); o = Vector((x + c, y + s, 0)); col = R.choice(('#3f4246', '#494c51', '#34373b', '#565a5f'))
            P = [o + u * a * w + v * b * .2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; top = [k_ + Vector((0, 0, h)) for k_ in P]; m.face(top, Z, col, BL)
            for g in range(4): m.face([P[g], P[(g + 1) % 4], top[(g + 1) % 4], top[g]], tuple((P[g] + P[(g + 1) % 4]) / 2 - o), col, BL)
        m.leaves((110, 130, 120)[m.l], lambda R: (x + R.gauss(0, .5), y + R.gauss(0, .5), .2 + abs(R.gauss(0, .22))), ('#6f9a3a', '#7fa844', '#5d8632'), .17, (0, 0, 1), .6)


@k(12.0, 8.0, 1.5, 0, 'farm', role='hay')
def fm_rullur(m):
    """hay in white plastic: round bales left where the machine dropped them (Iceland)"""
    n = (14, 9, 6)[m.l]; R = m.r
    for x, y, a in ((-4.2, -1.6, .2), (-1.0, 1.8, 1.2), (2.4, -2.2, .5), (4.6, 1.4, 1.9)):
        c = R.choice(('#eceeec', '#eceeec', '#dfe6e2', '#b8d0b8')); d = Vector((math.cos(a), math.sin(a), 0)) * .62; o = Vector((x, y, .68)); m.bar(o - d, o + d, .7, c, n, caps=True, gloss=.35)


if __name__ == '__main__': write('fm', 'Farmland pieces for any region: tools/blender/homes/homes_farm.py', sys.argv[1:]); listed()

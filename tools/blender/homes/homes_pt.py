"""Patagonia and Tierra del Fuego: houses, sheds, yards and the middle of a village. [building sets, 20 Dec 2026]

    python3 tools/blender/homes/homes_pt.py [name …]        → models/homes/homes-pt.json      (pip install bpy)

What the towns there are made of: timber frames clad in corrugated iron or boards, steep painted iron roofs that shed snow, a closed porch against the wind, wood stacked for the stove, a greenhouse in
the yard; shingles in Aysén, white estancia houses with red roofs, newer chalets of stone and timber. (From general knowledge of the region, not from a survey.)
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
k = lambda *a, **q: kit('pt', *a, **q)
GREEN = ('#4f6a38', '#5d7a42', '#3f5a30', '#66803f')


def porch(m, x, w, d, H=2.3, h=.7, kind='zinc', wins=True, y=0):
    """the closed porch that keeps the wind out"""
    B = (x - w / 2, x + w / 2, y, y + d); o = O(0, .16, .9, 2.0, d=.1); s = O(0, 1.0, min(.9, d * .5), .95, d=.08); vol(m, B, H, kind, {'f': [o], 'l': [s] if wins else [], 'r': [s] if wins else []}, h=h, axis='y', out=.22, gab=.25, base=.16, corner=WHITE, skip='b')
    with side(m, B, 'f'): entry(m, o); m.box(-.75, .75, 0, .6, -.5, .12, CONC, GR, skip='bu')
    if wins:
        for q in 'lr':
            with side(m, B, q): win(m, s, b=.08, bars=0, leaf=1)


def wins(m, box, ops, **kw):
    for q, L in ops.items():
        with side(m, box, q): [win(m, o, **kw) for o in L if o.k.get('door') is None]


@k(7.2, 8.4, 6.2, 1, 'house', rare=0)
def pt_chapa(m):
    """the small iron house: its gable to the street, a closed porch, a stove pipe"""
    B = (-3.6, 3.6, -9.9 + 1.5, 0 - 1.5 + 0); P = {'f': [O(2.2, 1.0, 1.25, 1.25, d=.1), O(0, 3.6, .95, 1.05, d=.1)], 'r': rows((-2, 1.4), 1.0, 1.2, 1.2, d=.1), 'l': rows((-1.6, 2.1), 1.0, 1.2, 1.2, d=.1), 'b': [O(-1.8, 1.0, 1.1, 1.2, d=.1), O(1.6, .2, .85, 2.0, d=.1, door=1)]}
    vol(m, B, 2.9, 'zinc', P, h=3.0, axis='y', out=.4, gab=.35, corner=WHITE); wins(m, B, P)
    with side(m, B, 'b'): entry(m, P['b'][1], steps=1)
    porch(m, -1.5, 1.9, 1.5, y=-1.5); flue(m, 1.5, -5.4, 4.2, 6.6)


@k(10.4, 9.0, 8.6, 2, 'house')
def pt_pionero(m):
    """a pioneer's house of 1910: two floors in pressed iron, a bay window, a gable over the door with cut boards"""
    B = (-5.2, 5.2, -9, -1.1); F = [O(-3.2, .85, 1.0, 1.7, d=.1), O(-3.2, 3.95, .95, 1.5, d=.1), O(0, 3.95, 1.0, 1.5, d=.1), O(3.2, 3.95, .95, 1.5, d=.1)]; S = rows((-2.2, 1.6), .95, .95, 1.6, d=.1) + rows((-2.2, 1.6), 3.95, .9, 1.45, d=.1); P = {'f': F, 'l': S, 'r': S, 'b': rows((-3, 3), .95, 1, 1.5, d=.1) + rows((-3, 0, 3), 3.95, .9, 1.4, d=.1) + [O(0, .2, .9, 2.1, d=.1, door=1)]}
    vol(m, B, 5.9, 'zinc', P, h=2.3, hip=2.6, out=.5, corner=WHITE); wins(m, B, P, head=1)
    with side(m, B, 'b'): entry(m, P['b'][-1], steps=1)
    G = (-1.55, 1.55, -4.6, -.95); g = {'f': [O(0, 6.25, .7, .85, d=.06)]}; vol(m, G, 6.0, 'lap', g, h=1.55, axis='y', out=.25, gab=.35, base=0, z0=5.4, skip='b'); wins(m, G, g, bars=0)
    Y = (2.1, 4.3, -1.1, 0); b = {'f': [O(-.5, .95, .8, 1.6, d=.07), O(.5, .95, .8, 1.6, d=.07)], 'l': [O(0, .95, .6, 1.6, d=.07)], 'r': [O(0, .95, .6, 1.6, d=.07)]}; vol(m, Y, 3.0, 'lap', b, h=0, skip='b', corner=WHITE); wins(m, Y, b, leaf=1, b=.07); slab(m, [(1.95, .16, 3.0), (4.45, .16, 3.0), (4.45, -1.1, 3.4), (1.95, -1.1, 3.4)])
    porch(m, 0, 2.1, 1.1, 2.55, .8, 'lap'); lace(m, -1.75, 1.75, -.62, 6.1, 14, .16); m.l < 2 and [m.box(q * 1.55 - .05, q * 1.55 + .05, -.95, -.6, 5.6, 5.7, WHITE, WD) for q in (-1, 1)]; chimney(m, -2.2, -5.2, 7, 9.0); m.box(-5.25, 5.25, -1.1, -1.03, 3.28, 3.42, WHITE, WD, skip='b')


@k(12.6, 7.4, 5.2, 1, 'house')
def pt_larga(m):
    """a long low house in painted boards, its roof along the street, a porch off the middle"""
    B = (-6.3, 6.3, -7.4, -1.3); P = {'f': [O(-4.3, .95, 1.6, 1.25, d=.1), O(2.4, .95, 1.3, 1.25, d=.1), O(4.8, 1.25, .75, .9, d=.1)], 'l': [O(0, .95, 1.2, 1.2, d=.1)], 'r': [O(0, .95, 1.2, 1.2, d=.1)], 'b': rows((-4.4, -1.6, 4.2), .95, 1.2, 1.2, d=.1) + [O(1.4, .2, .9, 2, d=.1, door=1)]}
    vol(m, B, 2.75, 'lap', P, h=2.0, out=.5, gab=.35, corner=WHITE, gk='board'); wins(m, B, P, leaf=2, bars=0)
    with side(m, B, 'b'): entry(m, P['b'][-1], steps=1)
    porch(m, -1.5, 2.2, 1.3, 2.25, .75, 'lap', y=-1.3); flue(m, 3.4, -3.9, 4, 5.8); chimney(m, -5.0, -4.3, 3.4, 5.5, 'stone')


@k(8.6, 8.6, 7.4, 2, 'house')
def pt_tejuela(m):
    """Aysén: shingled walls gone silver and brown, a steep roof with a dormer, a wooden gallery"""
    B = (-4.3, 4.3, -8.6, -1.7); d = O(-1.0, .42, .95, 2.05, d=.1, door=1); P = {'f': [O(1.9, 1.05, 1.5, 1.3, d=.1), O(-3.0, 1.15, .9, 1.1, d=.1), d], 'l': [O(-1.4, 1.05, 1.1, 1.25, d=.1), O(1.4, 1.05, 1.1, 1.25, d=.1), O(0, 4.0, 1.0, 1.1, d=.1)], 'r': [O(1.2, 1.05, 1.1, 1.25, d=.1), O(0, 4.0, 1.0, 1.1, d=.1)], 'b': rows((-2, 2), 1.05, 1.1, 1.2, d=.1)}
    vol(m, B, 3.1, 'shingle', P, h=3.6, out=.45, gab=.4, bk='#9a9488'); wins(m, B, P, trim=W_, tp=2)
    with side(m, B, 'f'): entry(m, d, W_, 2)
    G = (.6, 3.0, -4.2, -2.0); g = {'f': [O(0, 4.0, 1.1, 1.0, d=.08)]}; vol(m, G, 5.2, 'shingle', g, h=1.0, axis='y', out=.2, gab=.25, base=0, z0=3.1, skip='b'); wins(m, G, g, trim=W_, tp=2)
    m.box(-4.3, 4.3, -1.7, 0, .28, .4, '#7a5c40', WD); [m.box(x - .07, x + .07, -.14, 0, -1, 2.55, '#6b4f36', WD, skip='u') for x in (-4.2, -1.9, .1, 2.2, 4.2)]; slab(m, [(-4.6, .2, 2.5), (4.6, .2, 2.5), (4.6, -1.7, 3.1), (-4.6, -1.7, 3.1)]); m.box(-4.3, 4.3, -.13, -.01, 2.42, 2.56, '#6b4f36', WD)
    [rail(m, a, b, -.07, .4, .85, '#7a5c40', .16) for a, b in ((-4.15, -1.95), (.15, 2.15), (2.25, 4.15))]; m.box(-1.7, -.1, 0, .34, -.5, .2, '#7a5c40', WD, skip='b'); flue(m, -2.2, -5.4, 4.9, 7.6)


@k(11.0, 9.6, 8.2, 2, 'house')
def pt_chalet(m):
    """a newer house for guests: stone below, dark timber above, a balcony the width of the gable"""
    B = (-5.5, 5.5, -9.6, -1.5); d = O(-3.6, .12, 1.1, 2.2, d=.15, door=1); P = {'f': [d, O(.1, .75, 2.6, 1.65, d=.15), O(3.7, .75, 1.7, 1.65, d=.15), O(-2.4, 3.35, 1.1, 2.1, d=.1), O(0, 3.35, 2.0, 2.1, d=.1), O(2.4, 3.35, 1.1, 2.1, d=.1), O(0, 6.1, 1.1, .9, d=.08)], 'l': rows((-2, 2), .95, 1.2, 1.3, d=.15) + rows((-2, 2), 3.5, 1.1, 1.2, d=.1), 'r': rows((-2, 2), .95, 1.2, 1.3, d=.15) + rows((0,), 3.5, 1.1, 1.2, d=.1), 'b': rows((-3, 0, 3), .95, 1.2, 1.2, d=.15) + rows((-3, 3), 3.5, 1.1, 1.2, d=.1)}
    low = {q: [o for o in L if o.z < 3] for q, L in P.items()}; up = {q: [o for o in L if o.z > 3] for q, L in P.items()}; vol(m, B, 2.95, 'stone', low, base=0); vol(m, B, 4.9, 'dark', up, h=3.0, axis='y', out=.7, gab=1.3, base=0, z0=2.95, edge='#5a4433')
    wins(m, B, low, trim='#6b4f36', bars=0, frame='#4d3a2a'); wins(m, B, up, trim='#6b4f36', bars=0, frame='#4d3a2a')
    with side(m, B, 'f'): entry(m, d, '#6b4f36', col='#7a4a2a', paint=0)
    m.box(-5.5, 5.5, -1.5, -.15, 3.0, 3.16, '#6b4f36', WD); rail(m, -5.45, 5.45, -.22, 3.16, 1.0, '#7a5c40', .17); [m.box(x - .1, x + .1, -.35, -.15, -1, 3.0, '#5f4632', WD, skip='u') for x in (-5.3, -1.8, 1.8, 5.3)]
    m.l < 2 and [(m.bar((s * 5.5, -.4, 4.6), (0, -.4, 7.55), .07, '#5f4632', 4), m.bar((s * 1.7, -.4, 4.5), (s * 1.7, -.4, 6.6), .06, '#5f4632', 4)) for s in (-1, 1)]; chimney(m, 3.0, -6.4, 5.4, 8.5, 'stone', .42); T.flowerbox(m, 0, -.1, 3.95, 3.2) if m.l < 2 else None


@k(8.2, 9.4, 6.6, 2, 'row', rare=0)
def pt_obra(m):
    """built as the money came: a plastered ground floor with a garage, an iron floor on top that stands out over it"""
    B = (-4.1, 4.1, -9.4, -.7); g = O(-1.9, .02, 2.7, 2.25, d=.12, door=1); d = O(1.0, .12, .95, 2.1, d=.12, door=1); P = {'f': [g, d, O(2.8, 1.15, 1.2, 1.1, d=.12)], 'l': rows((-1.5, 2), 1.2, 1.0, 1.0, d=.12), 'r': rows((-1.5, 2), 1.2, 1.0, 1.0, d=.12), 'b': rows((-2, 2), 1.1, 1.2, 1.1, d=.12)}
    vol(m, B, 2.85, 'plaster', P, base=.25); wins(m, B, P, leaf=2, bars=0)
    with side(m, B, 'f'):
        entry(m, d); m.box(g.x0, g.x1, -.1, -.06, g.z, g.z1, '#b9bcb8', WD); m.l < 2 and [m.box(g.x0, g.x1, -.06, -.04, g.z + .55 * i, g.z + .55 * i + .04, '#8f9390', WD, skip='b') for i in range(1, 4)]
    U = (-4.1, 4.1, -9.4, 0); u = {'f': [O(-2.1, 3.75, 2.1, 1.25, d=.1), O(1.9, 3.75, 1.6, 1.25, d=.1)], 'l': rows((-2, 2), 3.8, 1.1, 1.1, d=.1), 'r': rows((-2, 2), 3.8, 1.1, 1.1, d=.1), 'b': rows((-2, 2), 3.8, 1.2, 1.1, d=.1)}; vol(m, U, 5.3, 'zinc', u, h=1.25, out=.35, gab=.12, base=0, z0=2.85, corner=WHITE); wins(m, U, u, leaf=2, bars=0); m.face([(-4.1, 0, 2.86), (4.1, 0, 2.86), (4.1, -.7, 2.86), (-4.1, -.7, 2.86)], (0, 0, -1), '#8a7256', WD)
    flue(m, 2.6, -3, 5.2, 7.3); m.l == 0 and (m.box(3.2, 3.6, -.69, -.5, .5, 1.0, '#c9ccc8', IR), m.line([(3.4, -.6, .5), (3.4, -.6, 0)], .02, '#b08a3a', 4))


@k(13.2, 11.0, 6.0, 1, 'house', ell=1)
def pt_ele(m):
    """an L-shaped house: a wing toward the street, the door in the corner"""
    A = (-6.6, 6.6, -11, -4.4); B = (-6.6, -1.0, -5, 0); d = O(1.2, .16, .95, 2.05, d=.1, door=1); P = {'f': [d, O(3.9, .95, 1.9, 1.3, d=.1)], 'l': [O(1.2, .95, 1.1, 1.2, d=.1)], 'r': [O(0, .95, 1.2, 1.25, d=.1), O(0, 3.3, .8, .8, d=.08)], 'b': rows((-4.4, -1.4, 3.8), .95, 1.2, 1.2, d=.1)}; Q = {'f': [O(-1.1, .9, 1.1, 1.4, d=.1), O(1.1, .9, 1.1, 1.4, d=.1), O(0, 3.4, .85, .9, d=.08)], 'l': [O(0, .95, 1.2, 1.2, d=.1)], 'r': [O(-.6, .95, 1.1, 1.2, d=.1)]}
    vol(m, A, 2.8, 'board', P, h=2.5, out=.45, gab=.35, corner=WHITE); vol(m, B, 2.8, 'board', Q, h=2.35, axis='y', out=.4, gab=.35, corner=WHITE, skip='b'); wins(m, A, P); wins(m, B, Q)
    with side(m, A, 'f'): entry(m, d)
    m.box(-1.0, 6.6, -4.4, -2.9, -.6, .12, '#7a5c40', WD, skip='u'); slab(m, [(-1.0, -2.75, 2.45), (2.9, -2.75, 2.45), (2.9, -4.4, 2.8), (-1.0, -4.4, 2.8)]); [m.box(x - .06, x + .06, -2.95, -2.83, 0, 2.42, WHITE, WD, skip='u') for x in (.2, 2.75)]; flue(m, 4.6, -7.2, 4.6, 6.4); chimney(m, -3.8, -8.4, 4.4, 6.1)


@k(15.6, 10.4, 6.4, 1, 'house', rare=.25)
def pt_estancia(m):
    """the estancia's house: white boards, a red hipped roof, a glazed gallery to the north"""
    B = (-7.8, 7.8, -10.4, -2.2); P = {'l': rows((-2, 2), .95, 1.0, 1.6, d=.1), 'r': rows((-2, 2), .95, 1.0, 1.6, d=.1), 'b': rows((-5.6, -2.8, 2.8, 5.6), .95, 1.0, 1.5, d=.1) + [O(0, .2, .95, 2.1, d=.1, door=1)]}
    vol(m, B, 3.2, (WHITE, IR, 0, .2), P, h=2.7, hip=3.6, out=.5, corner='#f4f1e8', skip='f'); wins(m, B, P, trim=W_, tp=2)
    with side(m, B, 'b'): entry(m, P['b'][-1], steps=1)
    G = (-6.2, 6.2, -2.2, 0); g = [O(x, .85, 1.02, 1.55, d=.06) for x in [-5.5 + 1.1 * i for i in range(11)] if abs(x) > .7]; d = O(0, .16, 1.3, 2.25, d=.08, door=1); e = {'f': g + [d], 'l': [O(0, .85, 1.5, 1.55, d=.06)], 'r': [O(0, .85, 1.5, 1.55, d=.06)]}; vol(m, G, 2.6, (WHITE, IR, 0, None), e, skip='b')
    wins(m, G, e, b=.04, leaf=1, bars=2, trim='#f4f1e8', curtain=False, lit=0)
    with side(m, G, 'f'): entry(m, d, '#f4f1e8', steps=1)
    slab(m, [(-6.5, .3, 2.55), (6.5, .3, 2.55), (6.5, -2.2, 3.25), (-6.5, -2.2, 3.25)]); vol(m, (-7.8, 7.8, -2.6, -2.2), 3.2, (WHITE, IR, 0, .2), {}, skip='b'); chimney(m, -3.2, -6.3, 5, 6.7); chimney(m, 3.2, -6.3, 5, 6.7); [T.pot(m, x, .5, .24, .4, .7, (*GREEN, '#b53a3a', '#d9a441')) for x in (-1.2, 1.2)]


@k(9.4, 11.0, 8.4, 2, 'row')
def pt_centro(m):
    """a shop on the main street, a flat above it: boards, big windows, a false front"""
    B = (-4.7, 4.7, -11, 0); s1, d, s2 = O(-2.6, .5, 3.2, 2.1, d=.2, door=1), O(.1, .14, 1.1, 2.46, d=.35, door=1), O(2.8, .5, 3.0, 2.1, d=.2, door=1); F = rows((-3, 0, 3), 4.35, 1.2, 1.6, d=.1); S = rows((-3, 1), 4.4, 1.0, 1.3, d=.1); P = {'f': [s1, d, s2] + F, 'l': S, 'r': S, 'b': rows((-3, 3), 1.1, 1.1, 1.2, d=.1) + rows((-3, 0, 3), 4.4, 1.0, 1.3, d=.1)}
    vol(m, B, 6.6, 'lap', P, h=1.7, axis='y', out=.2, gab=-.3, corner=WHITE); wins(m, B, P, head=1); from_shop(m, (s1, d, s2))
    m.box(-4.8, 4.8, -.25, .08, 6.5, 8.1, W_, IR, skip='', paint=1); m.box(-4.95, 4.95, -.3, .25, 8.1, 8.28, WHITE, WD); m.l < 2 and [m.box(x - .07, x + .07, .08, .24, 7.75, 8.1, WHITE, WD, skip='b') for x in [-4.6 + 1.15 * i for i in range(9)]]; m.box(-4.7, 4.7, 0, .16, 2.72, 3.3, W_, WD, skip='b', paint=2); letters(m, -2.4, 2.4, .16, 2.86, 3.16)
    slab(m, [(-4.8, 1.5, 3.2), (4.8, 1.5, 3.2), (4.8, .1, 3.62), (-4.8, .1, 3.62)], .06); m.l < 2 and [m.bar((x, 1.4, 3.22), (x, .1, 4.2), .022, IRON, 4) for x in (-4.5, 0, 4.5)]


def from_shop(m, L, y=0, lit=.2):
    for o in L:
        glazing(m, o, y, '#e9e4d6', 0 if o.w > 2 else 1, max(1, round(o.w / 1.5)), lit, False)
        if m.l < 2: m.box(o.x0 - .1, o.x1 + .1, y - .02, y + .05, o.z - .1, o.z, WHITE, WD, skip='b'); [m.box(x - .07, x + .07, y - .02, y + .05, o.z, o.z1, WHITE, WD, skip='bu') for x in (o.x0, o.x1)]


@k(14.4, 12.0, 11.4, 3, 'row', rare=.1)
def pt_hotel(m):
    """a hotel of three floors: a stone foot, boards above, two gables to the street"""
    B = (-7.2, 7.2, -12, -.3); d = O(0, .14, 1.9, 2.6, d=.35, door=1); G = [O(-4.6, .8, 3.0, 1.9, d=.15, door=1), O(4.6, .8, 3.0, 1.9, d=.15, door=1)]; F = [o for z in (4.1, 6.95) for o in rows((-5.6, -3.6, -1.0, 1.0, 3.6, 5.6), z, 1.05, 1.6, d=.1)]; S = [o for z in (4.1, 6.95) for o in rows((-3.6, 0, 3.6), z, 1.0, 1.5, d=.1)]
    vol(m, B, 3.35, 'stone', {'f': [d] + G, 'b': rows((-4, 0, 4), 1.1, 1.2, 1.2, d=.15), 'l': rows((-3, 3), 1.1, 1.2, 1.2, d=.15), 'r': rows((-3, 3), 1.1, 1.2, 1.2, d=.15)}, base=0); P = {'f': F, 'l': S, 'r': S, 'b': [o for z in (4.1, 6.95) for o in rows((-5, -2, 2, 5), z, 1.0, 1.5, d=.1)]}; vol(m, B, 9.0, 'lap', P, h=2.3, out=.5, gab=.2, base=0, z0=3.35, corner=WHITE); wins(m, B, P, trim=WHITE, head=1); wins(m, B, {'b': rows((-4, 0, 4), 1.1, 1.2, 1.2, d=.15), 'l': rows((-3, 3), 1.1, 1.2, 1.2, d=.15), 'r': rows((-3, 3), 1.1, 1.2, 1.2, d=.15)})
    with side(m, B, 'f'): from_shop(m, G + [d])
    for x in (-4.6, 4.6): q = (x - 2.1, x + 2.1, -5, -.05); g = {'f': [O(0, 9.35, .9, .95, d=.07)]}; vol(m, q, 9.1, 'board', g, h=1.9, axis='y', out=.35, gab=.4, base=0, z0=8.7, skip='b'); wins(m, q, g, bars=0)
    m.box(-7.25, 7.25, -.3, -.18, 3.3, 3.55, WHITE, WD, skip='b'); slab(m, [(-1.9, 1.5, 3.0), (1.9, 1.5, 3.0), (1.9, -.2, 3.5), (-1.9, -.2, 3.5)]); [m.box(x - .09, x + .09, 1.2, 1.38, 0, 3.0, '#6b4f36', WD, skip='u') for x in (-1.7, 1.7)]; m.box(-1.9, 1.9, 0, 1.4, -.5, .1, CONC, GR, skip='b'); letters(m, -2.1, 2.1, -.2, 6.02, 6.5, '#5a3a26', 0, 5); chimney(m, 0, -6.2, 10.6, 12.3, 'brick', .42)


# ---------------------------------------------------------------------------------------------- sheds and barns
@k(18.0, 10.0, 7.2, 1, 'out', rare=.2)
def pt_galpon(m):
    """the shearing shed: red iron, a raised middle that lets the light in, big sliding doors, sheep ramps"""
    R = ('#a04a38', ZN, 0, None); B = (-9, 9, -10, 0); d = O(-4.5, .02, 3.4, 3.3, d=.1, door=1); w = [O(x, 1.6, 1.0, .8, d=.08) for x in (1, 3.4, 5.8, 8)]; P = {'f': [d] + w, 'b': [O(x, 1.6, 1.0, .8, d=.08) for x in (-7, -3.5, 0, 3.5, 7)], 'l': rows((0,), 1.4, 1.0, .9, d=.08), 'r': [O(0, .02, 2.8, 3.1, d=.1, door=1)]}
    vol(m, B, 3.7, R, P, h=2.4, out=.35, gab=.2, base=.2); wins(m, B, P, b=.08, bars=1)
    for q, o in (('f', d), ('r', P['r'][0])):
        with side(m, B, q):
            m.face([(o.x0, -.09, o.z), (o.x1, -.09, o.z), (o.x1, -.09, o.z1), (o.x0, -.09, o.z1)], (0, 1, 0), '#17150f', IR); s = o.w * .62; m.box(o.x0 + s, o.x1 + s, .05, .11, .05, o.z1 + .08, '#8c3f30', ZN); m.box(o.x0 - .1, o.x1 + o.w + .05, .03, .15, o.z1 + .08, o.z1 + .2, '#4a4642', IR); m.l < 2 and [m.box(o.x0 + s, o.x1 + s, .11, .14, z, z + .12, WHITE, WD, skip='b') for z in (.1, 1.6, 3.0)]
    q = (-5.5, 5.5, -6.2, -3.8); vol(m, q, 6.6, R, {'f': [O(x, 6.0, 1.3, .45, d=.04) for x in (-4, -2, 0, 2, 4)]}, h=.55, out=.25, gab=.2, base=0, z0=5.3); wins(m, q, {'f': [O(x, 6.0, 1.3, .45, d=.04) for x in (-4, -2, 0, 2, 4)]}, b=.05, bars=0)
    if m.l < 2: [m.box(x, x + .12, 0, 2.2, 1.0, 1.08, '#7a6248', WD) for x in (4.6, 6.2)]; m.face([(4.6, 2.3, 0), (6.3, 2.3, 0), (6.3, 0, .9), (4.6, 0, .9)], (0, .4, 1), '#7a6248', WD); [m.box(x, x + .1, y, y + .1, -.3, 1.1, '#7a6248', WD, skip='u') for x in (4.6, 6.2) for y in (.2, 1.2, 2.1)]


@k(4.4, 6.2, 3.8, 1, 'out')
def pt_garaje(m):
    B = (-2.2, 2.2, -6.2, 0); d = O(0, .02, 2.8, 2.2, d=.08, door=1); P = {'f': [d], 'r': [O(-.5, 1.2, .9, .7, d=.08)], 'l': []}; vol(m, B, 2.5, 'zinc', P, h=1.2, axis='y', out=.25, gab=.2, base=.12, corner=WHITE); wins(m, B, P, bars=0)
    m.box(d.x0, d.x1, -.07, -.03, .02, d.z1, W_, WD, paint=2); m.l < 2 and ([m.box(x - .04, x + .04, -.03, 0, .02, d.z1, WHITE, WD, skip='b') for x in (d.x0 + .04, 0, d.x1 - .04)], [m.line([(a, -.01, .1), (b, -.01, d.z1 - .1)], .035, WHITE, 4, mat=WD) for a, b in ((-1.3, -.1), (1.3, .1))])


@k(4.6, 2.6, 2.6, 1, 'out')
def pt_lenera(m):
    """the wood store: open to the front, stacked to the roof"""
    for x in (-2.2, -.05, 2.1): [m.box(x, x + .12, y, y + .12, -.6, 2.05 + (0 if y < -1 else .3), '#7a6248', WD, skip='u') for y in (-.2, -2.4)]
    slab(m, [(-2.5, .3, 2.5), (2.5, .3, 2.5), (2.5, -2.7, 2.05), (-2.5, -2.7, 2.05)]); n = 6 if m.l else 9; m.face([(-2.2, -2.35, 0), (2.2, -2.35, 0), (2.2, -2.35, 2.1), (-2.2, -2.35, 2.1)], (0, -1, 0), '#7a6248', WD); [m.face([(x, -.2, 0), (x, -2.4, 0), (x, -2.4, 2.1), (x, -.2, 2.3)], (s, 0, 0), '#7a6248', WD) for x, s in ((-2.2, -1), (2.2, 1))]
    logs(m, -2.0, -.15, -.35, .1, 1.95); logs(m, .12, 2.0, -.45, .1, 1.5)


def logs(m, x0, x1, y, z0, z1, deep=.9, r=.085):
    """a stack of split logs, their ends to the front"""
    m.box(x0, x1, y - deep, y - .06, z0, z1 - .04, '#6a5038', WD, skip='u')
    if m.l == 2: m.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, 1, 0), '#a5835a', WD); return
    r = r if m.l == 0 else r * 1.9; n = max(1, int((x1 - x0) / (2 * r))); rows_ = max(1, int((z1 - z0) / (1.8 * r)))
    for j in range(rows_):
        for i in range(n):
            R = m.r; x = x0 + r + (x1 - x0 - 2 * r) * (i + .5 * (j % 2)) / n + .01; z = z0 + r + 1.8 * r * j; q = r * R.uniform(.82, 1.1); c = R.choice(('#c09a68', '#b08a5a', '#a67c4e', '#cdab7c')); k = 5; a = R.random() * 6; Y = y + R.uniform(-.05, .05); P = [(x + math.cos(a + math.tau * t / k) * q, z + math.sin(a + math.tau * t / k) * q) for t in range(k)]
            m.face([(u, Y, v) for u, v in P], (0, 1, 0), c, WD); [m.face([(u, Y, v), (s, Y, t), (s, Y - .2, t), (u, Y - .2, v)], ((u + s) / 2 - x, 0, (v + t) / 2 - z), '#5f4632', WD) for (u, v), (s, t) in zip(P, P[1:] + P[:1])] if m.l == 0 else None


@k(3.2, 2.6, 2.7, 1, 'out')
def pt_cobertizo(m):
    """the smallest shed, of old boards"""
    B = (-1.6, 1.6, -2.6, 0); d = O(-.4, .05, .85, 1.85, d=.06, door=1); vol(m, B, 2.05, ('#8a7258', WD, 0, None), {'f': [d], 'r': []}, h=.65, axis='y', out=.2, gab=.15, base=0); m.box(d.x0, d.x1, -.05, -.01, .05, d.z1, '#6f5a44', WD); m.l < 2 and [m.box(d.x0, d.x1, -.01, .02, z, z + .1, '#5f4c3a', WD, skip='b') for z in (.35, 1.5)]
    m.l < 2 and (m.bar((1.2, .1, 0), (1.35, .04, 1.5), .018, '#8a6a44', 5), m.box(1.1, 1.3, .08, .13, 0, .3, '#5a5d5c', IR))


@k(6.4, 3.4, 2.7, 1, 'out', rare=.1)
def pt_invernadero(m):
    """the greenhouse every yard has: a timber frame under milky sheet, green behind it"""
    c = '#cfd8cf'; X = [-3.2 + 6.4 * i / 5 for i in range(6)]; n = 6 if m.l == 0 else 3; A = [(-1.7 + 1.7 * (1 - math.cos(math.pi * i / n)), 2.5 * math.sin(math.pi * i / n) ** .7) for i in range(n + 1)]; A = [(y - 1.7, z) for y, z in A]
    for (a, p), (b, q) in zip(A, A[1:]): m.face([(-3.2, a, p), (3.2, a, p), (3.2, b, q), (-3.2, b, q)], (0, (a + b) / 2 + 1.7, (p + q) / 2), c, IR, 0, .45); m.l < 2 and [m.bar((x, a, p + .02), (x, b, q + .02), .025, '#8a7258', 4) for x in X]
    for x, s in ((-3.2, -1), (3.2, 1)): m.face([(x, a, p) for a, p in A], (s, 0, 0), c, IR, 0, .45); m.box(*sorted((x, x + s * .03)), -2.1, -1.3, 0, 1.9, '#8a7258', WD)
    m.box(-3.25, 3.25, -.03, .05, -.4, .35, '#7a6248', WD); m.box(-3.25, 3.25, -3.45, -3.37, -.4, .35, '#7a6248', WD); m.leaves(70, lambda R: (R.uniform(-3, 3), .03, R.uniform(.35, .95)), ('#9ab08a', '#86a078', '#aebd9a'), .2, (0, 1, .1), .2)


# ---------------------------------------------------------------------------------------------- yards (middle on the ground at the origin, front +Y)
@k(3.0, .3, 1.2, 0, 'yard')
def pt_cerco(m):
    """3 m of picket fence"""
    [m.box(x - .05, x + .05, -.05, .05, -.5, 1.05, WHITE, WD, skip='u') for x in (-1.45, 0)]; [m.box(-1.5, 1.5, -.02, .02, z, z + .07, WHITE, WD) for z in (.25, .78)]; n = (20, 10, 0)[m.l]
    for i in range(n): x = -1.5 + 3 * (i + .5) / n; w = .045 * (1 if n == 20 else 1.8); h = 1.0 + m.r.uniform(-.02, .02); [m.face([(x - w, y, .06), (x + w, y, .06), (x + w, y, h), (x, y, h + .08), (x - w, y, h)], (0, s, 0), WHITE, WD) for y, s in ((.04, 1), (.02, -1))]
    if m.l == 2: [m.face([(-1.5, y, .1), (1.5, y, .1), (1.5, y, 1.0), (-1.5, y, 1.0)], (0, s, 0), '#c4c2b4', WD) for y, s in ((.03, 1), (-.03, -1))]


@k(3.0, .3, 1.3, 0, 'yard')
def pt_portillo(m):
    """the gate in it, with a rail fence on either side of the opening"""
    [m.box(x - .07, x + .07, -.07, .07, -.5, 1.3, WHITE, WD, skip='u') for x in (-.6, .6)]; [m.box(a, b, -.02, .02, z, z + .07, WHITE, WD) for a, b in ((-1.5, -.6), (.6, 1.5)) for z in (.25, .78)]
    if m.l < 2: [m.box(x - .04, x + .04, .02, .04, .06, 1.02, WHITE, WD) for x in (-1.42, -1.27, -1.12, -.97, -.82, .82, .97, 1.12, 1.27, 1.42)]
    with moved(m, lambda q: (-.53 + (q[0] + .53) * .8 - q[1] * .6, (q[0] + .53) * .6 + q[1] * .8, q[2]), lambda n: (n[0] * .8 - n[1] * .6, n[0] * .6 + n[1] * .8, n[2])): [m.box(-.52, .52, -.02, .02, z, z + .07, W_, WD, paint=2) for z in (.2, .85)]; m.l < 2 and [m.box(x - .035, x + .035, .02, .04, .1, 1.0, W_, WD, paint=2) for x in (-.48, -.32, -.16, 0, .16, .32, .48)]


@k(4.0, .6, 1.0, 0, 'yard')
def pt_pirca(m):
    """4 m of dry stone wall"""
    m.box(-2, 2, -.26, .26, -.5, .72, '#8f897e', IN, skip='u'); R = m.r; n = (9, 5, 1)[m.l]
    for i in range(n): x0 = -2 + 4 * i / n; h = .72 + R.uniform(.04, .2); m.box(x0 + .01, x0 + 4 / n - .01, -.22 - R.uniform(0, .06), .22 + R.uniform(0, .06), .7, h, R.choice(('#8f897e', '#7f7a70', '#9a9488')), GR, skip='u')


@k(2.6, .9, 1.4, 0, 'yard')
def pt_lena(m):
    """firewood stacked between two posts, a tin sheet on it"""
    logs(m, -1.2, 1.2, .25, .05, 1.15, .6); [m.box(x - .05, x + .05, -.3, .25, -.4, 1.3, '#7a6248', WD, skip='u') for x in (-1.28, 1.28)]; slab(m, [(-1.5, .45, 1.22), (1.5, .45, 1.22), (1.5, -.55, 1.34), (-1.5, -.55, 1.34)], .02, '#9aa0a0', ZN, 0)


@k(4.4, 1.0, 2.0, 0, 'yard')
def pt_tendedero(m):
    """the washing, in the wind"""
    for x in (-2.1, 2.1): m.box(x - .05, x + .05, -.05, .05, -.5, 1.95, '#8a7258', WD, skip='u'); m.box(x - .04, x + .04, -.5, .5, 1.85, 1.93, '#8a7258', WD)
    for y in (-.42, .42): m.l < 2 and m.bar((-2.1, y, 1.9), (2.1, y, 1.86), .007, '#d0d0c8', 3)
    for y, x, w, h, c in ((.42, -1.8, .9, 1.1, '#e4e2da'), (.42, -.75, .5, .7, '#8fa8b8'), (.42, -.1, .5, .75, '#b8584a'), (.42, .65, 1.0, 1.15, '#dcd3bd'), (-.42, -1.5, .45, .9, '#4a5a70'), (-.42, -.9, .45, .6, '#d9b45a'), (-.42, .2, 1.1, 1.0, '#e8e6e0')):
        n = 4 if m.l == 0 else 1; q = [(1.87 - h * i / n, y + .22 * (i / n) ** 1.6) for i in range(n + 1)]
        for (z, a), (u, b) in zip(q, q[1:]): [m.face([(x, a, z), (x + w, a, z), (x + w, b, u), (x, b, u)], (0, s, .2 * s), c) for s in (1, -1)]


@k(1.6, .9, 1.5, 0, 'yard')
def pt_tubos(m):
    """gas bottles and a rain barrel"""
    n = 10 if m.l == 0 else 6; [(m.bar((x, 0, .05), (x, 0, 1.15), .17, c, n, gloss=.3), m.ball((x, 0, 1.15), .17, c, .7, n, 4, gloss=.3), m.bar((x, 0, 1.2), (x, 0, 1.38), .06, '#8f8c80', 6, caps=True)) for x, c in ((-.5, '#c9c6b8'), (-.12, '#b8b5a8'))]; m.bar((.5, 0, 0), (.5, 0, .9), .29, '#3f5f7a', n, gloss=.2); m.face([(.5 + .27 * math.cos(math.tau * i / n), .27 * math.sin(math.tau * i / n), .86) for i in range(n)], Z, '#1b2628', gloss=.6)


@k(3.4, 1.0, 1.1, 0, 'yard')
def pt_lupinos(m):
    """a bed of lupins"""
    R0 = random.Random(8); S = [(R0.uniform(-1.6, 1.6), R0.gauss(0, .24), R0.uniform(.55, 1.05), R0.choice(('#7a5aa8', '#9a6ab8', '#c86a9a', '#5a68b0', '#e0c8d8'))) for _ in range((34, 20, 11)[m.l])]; m.leaves(260, lambda R: (R.uniform(-1.7, 1.7), R.gauss(0, .3), R.uniform(.05, .45)), GREEN, .1, (0, .4, .9))
    for x, y, h, c in S: n, w = ((5, .055), (4, .06), (3, .075))[m.l]; m.bar((x, y, h * .4), (x, y, h), w, c, n, .012)


@k(3.2, 6.0, .1, 0, 'yard')
def pt_huella(m):
    """a gravel drive: two worn tracks, grass between"""
    n = (6, 3, 1)[m.l]; R = m.r; E = [[x + (R.uniform(-.12, .12) if 0 < i < n else 0) for x in (-1.5, 1.5)] for i in range(n + 1)]
    for i in range(n): a, b = -6 * i / n, -6 * (i + 1) / n; m.face([(E[i][0], a, .03), (E[i][1], a, .03), (E[i + 1][1], b, .03), (E[i + 1][0], b, .03)], Z, '#8b8375', GR); [m.face([(x - .28, a, .04), (x + .28, a, .04), (x + .28, b, .04), (x - .28, b, .04)], Z, '#a39a8a', GR) for x in (-.8, .8)]
    m.leaves(60, lambda R: (R.gauss(0, .2), R.uniform(-5.8, -.2), .08), ('#6f7f42', '#8a8a4a', '#5d6f38'), .12, (0, .3, .8))


@k(5.2, 2.0, 1.9, 0, 'yard', rare=.5)
def pt_bote(m):
    """a fishing boat on its trailer"""
    n = 8 if m.l == 0 else 4; X = [-2.3 + 4.6 * i / n for i in range(n + 1)]; w = lambda x: .85 * max(.03, 1 - max(0, (x + .2) / 2.55) ** 2.2); kz = lambda x: .62 + .25 * max(0, (x) / 2.3) ** 2; tz = lambda x: 1.35 + .22 * max(0, x / 2.3) ** 2
    for a, b in zip(X, X[1:]):
        for s in (-1, 1): m.face([(a, s * w(a), tz(a)), (b, s * w(b), tz(b)), (b, s * w(b) * .62, kz(b) + .12), (a, s * w(a) * .62, kz(a) + .12)], (.2, s, -.3), W_, WD, 2); m.face([(a, s * w(a) * .62, kz(a) + .12), (b, s * w(b) * .62, kz(b) + .12), (b, 0, kz(b)), (a, 0, kz(a))], (0, s * .3, -1), '#e4e0d4', WD); m.face([(a, s * w(a) * .93, tz(a)), (b, s * w(b) * .93, tz(b)), (b, s * w(b) * .6, kz(b) + .2), (a, s * w(a) * .6, kz(a) + .2)], (0, -s, .4), '#cfc8b4', WD); m.face([(a, s * w(a), tz(a)), (b, s * w(b), tz(b)), (b, s * w(b) * .93, tz(b)), (a, s * w(a) * .93, tz(a))], Z, WHITE, WD)
        m.face([(a, w(a) * .6, kz(a) + .2), (b, w(b) * .6, kz(b) + .2), (b, -w(b) * .6, kz(b) + .2), (a, -w(a) * .6, kz(a) + .2)], Z, '#a89a80', WD)
    m.face([(-2.3, -.85, tz(-2.3)), (-2.3, .85, tz(-2.3)), (-2.3, .52, .74), (-2.3, 0, .62), (-2.3, -.52, .74)], (-1, 0, 0), W_, WD, 2); [m.box(x, x + .22, -.75, .75, 1.12, 1.16, '#9a7a54', WD) for x in (-1.3, 0)]; [m.bar((-2.2, s * .5, .5), (2.9, s * .12, .5), .04, '#7d8484', 4) for s in (-1, 1)]; [m.bar((-.5, s * .86, .3), (-.5, s * 1.04, .3), .3, '#1d1d1c', 12 if m.l == 0 else 7, caps=True) for s in (-1, 1)]; m.bar((2.8, 0, 0), (2.8, 0, .55), .035, '#7d8484', 4)


# ---------------------------------------------------------------------------------------------- the middle of a village
@k(7.4, 13.0, 11.6, 1, 'centre')
def pt_iglesia(m):
    """a small church in boards and iron, its tower over the door"""
    B = (-3.7, 3.7, -13, -2); S = [O(x, 1.4, .9, 2.0, d=.1) for x in (-3.6, -1.2, 1.2, 3.6)]; P = {'l': S, 'r': S, 'b': [O(0, 1.6, 1, 1.8, d=.1)]}; vol(m, B, 4.0, (WHITE, IR, 0, .2), P, h=3.4, axis='y', out=.35, gab=.25, corner='#f4f1e8'); wins(m, B, P, trim=W_, tp=2, bars=3)
    Q = (-1.5, 1.5, -2.6, 0); d = O(0, .3, 1.4, 2.6, d=.15, door=1); q = {'f': [d, O(0, 4.0, .8, 1.4, d=.1)], 'l': [O(0, 4.0, .6, 1.3, d=.1)], 'r': [O(0, 4.0, .6, 1.3, d=.1)]}; vol(m, Q, 7.4, (WHITE, IR, 0, .2), q, corner='#f4f1e8'); wins(m, Q, q, trim=W_, tp=2)
    with side(m, Q, 'f'): entry(m, d, W_, 2, glass=False, steps=2)
    m.box(-1.7, 1.7, -2.8, .2, 7.35, 7.5, WHITE, WD); L = (-1.25, 1.25, -2.55, -.05); o = [O(0, 7.75, .95, 1.1, d=.12)]; vol(m, L, 9.1, (WHITE, IR, 0, .2), {a: o for a in 'fblr'}, base=0, z0=7.5)
    for a in 'fblr':
        with side(m, L, a): m.face([(-.475, -.1, 7.75), (.475, -.1, 7.75), (.475, -.1, 8.85), (-.475, -.1, 8.85)], (0, 1, 0), '#2c2a26', IR); m.l < 2 and [m.box(-.475, .475, -.08, -.03, 7.8 + .15 * i, 7.85 + .15 * i, WHITE, WD, skip='b') for i in range(7)]
    c = (0, -1.3); C = [(-1.6, .3), (1.6, .3), (1.6, -2.9), (-1.6, -2.9)]; [slab(m, [(*a, 9.0), (*b, 9.0), (*c, 11.6)], .05) for a, b in zip(C, C[1:] + C[:1])]; m.box(-.035, .035, -1.335, -1.265, 11.5, 12.5, IRON); m.box(-.28, .28, -1.33, -1.27, 12.05, 12.12, IRON)


@k(19.0, 9.0, 6.0, 1, 'centre')
def pt_escuela(m):
    """the school: long, plastered, a row of big windows, a blue band, a flag on its pole"""
    B = (-9.5, 9.5, -9, -1.4); g = [O(x, .95, 1.9, 1.5, d=.14) for x in (-7.8, -5.3, -2.8, 2.8, 5.3, 7.8)]; P = {'f': g, 'b': g, 'l': [O(0, .95, 1.4, 1.4, d=.14)], 'r': [O(0, .95, 1.4, 1.4, d=.14)]}; K = ('#ddd6c4', PL, 0, None); vol(m, B, 3.2, K, P, h=2.1, out=.55, gab=.3, base=.5); wins(m, B, P, leaf=3, bars=1, lit=.0)
    Q = (-1.9, 1.9, -1.8, 0); d = O(0, .14, 1.7, 2.3, d=.2, door=1); vol(m, Q, 3.0, K, {'f': [d]}, h=1.2, axis='y', out=.35, gab=.4, base=.4)
    with side(m, Q, 'f'): entry(m, d); letters(m, -1.1, 1.1, .03, 2.68, 2.92, '#3f5f7a', 0)
    for a, b in ((-9.5, -1.9), (1.9, 9.5)): m.box(a, b, -1.4, -1.34, .5, .78, '#4f7596', PL, skip='b')
    m.bar((4.6, 1.2, -.5), (4.6, 1.2, 6.4), .045, '#c9ccc9', 6, .03, gloss=.3); flue(m, -6, -5.6, 4.4, 5.9); m.l < 2 and [m.box(a, a + .3, .6, .9, 0, .45, CONC, GR) for a in (5.4, 7.2)] and m.box(5.2, 7.7, .5, 1.0, .45, .52, '#7a5c40', WD)


@k(16.0, 12.0, 5.2, 1, 'centre')
def pt_surtidor(m):
    """a filling station: a canopy on two posts over the pumps, the shop behind it"""
    B = (-6, 6, -12, -6.6); s = [O(-3.4, .5, 3.6, 2.0, d=.15, door=1), O(0, .1, 1.5, 2.4, d=.2, door=1), O(3.4, .5, 3.6, 2.0, d=.15, door=1)]; P = {'f': s, 'l': [O(0, 1.2, 1.4, 1.1, d=.1)], 'r': [O(0, 1.2, 1.4, 1.1, d=.1)], 'b': rows((-3, 3), 1.7, 1, .6, d=.1)}; vol(m, B, 3.2, ('#dfdccf', PL, 0, None), P, h=0, base=.3); wins(m, B, P)
    with side(m, B, 'f'): from_shop(m, s)
    m.box(-6.2, 6.2, -12.2, -6.4, 3.2, 3.85, W_, ZN, paint=3); m.box(-6.22, 6.22, -6.45, -6.36, 3.42, 3.62, WHITE, IR, skip='b'); letters(m, -1.6, 1.6, -6.36, 3.36, 3.72)
    m.box(-6.5, 6.5, -5.4, 0, 4.3, 4.95, W_, IR, paint=3); m.box(-6.53, 6.53, -5.43, .03, 4.5, 4.62, WHITE, IR); m.face([(-6.5, 0, 4.29), (6.5, 0, 4.29), (6.5, -5.4, 4.29), (-6.5, -5.4, 4.29)], (0, 0, -1), '#d8d8d0', IR); [m.box(x - .7, x + .7, -2.9, -2.5, 4.26, 4.29, '#fff6dc', IR, glow=.35) for x in (-4, 0, 4)] if m.l < 2 else None
    for x in (-3.4, 3.4):
        m.box(x - 1.5, x + 1.5, -3.2, -2.2, -.4, .16, '#b5b1a6', GR, skip='u'); m.box(x - .16, x + .16, -2.86, -2.54, .16, 4.3, WHITE, IR, skip='ud' if 0 else 'u')
        for p in (-.85, .85): m.box(x + p - .33, x + p + .33, -2.95, -2.45, .16, 1.75, WHITE, IR, gloss=.1, skip='u'); m.box(x + p - .34, x + p + .34, -2.96, -2.44, 1.45, 1.8, W_, IR, paint=3); m.l < 2 and [m.box(x + p - .22, x + p + .22, *sorted((y, y + t * .012)), 1.05, 1.35, '#20282a', IR, gloss=.8) or m.line([(x + p + .34, y, 1.1), (x + p + .5, y, .6), (x + p + .36, y, .35), (x + p + .35, y, 1.0)], .016, '#1b1b1a', 4) for y, t in ((-2.45, 1), (-2.95, -1))]
    m.bar((7.3, -1.0, -.5), (7.3, -1.0, 5.2), .07, '#b5b8b4', 8 if m.l == 0 else 5); m.box(6.75, 7.85, -1.1, -.9, 3.6, 5.2, W_, IR, paint=3); [(m.box(6.85, 7.75, y, y + .01, z, z + .22, '#eee8d6', IR, glow=.1)) for z in (3.75, 4.1, 4.45) for y in (-.9, -1.11)] if m.l < 2 else None


@k(9.0, 8.0, 5.4, 1, 'centre')
def pt_panaderia(m):
    """the bakery and café: boards, a wide window, benches and barrels before it"""
    B = (-4.5, 4.5, -8, -1.8); s = [O(-2.2, .7, 3.4, 1.7, d=.15, door=1), O(1.1, .16, 1.05, 2.24, d=.2, door=1), O(3.1, .9, 1.4, 1.4, d=.12, door=1)]; P = {'f': s, 'l': rows((-1.4, 1.4), 1, 1.1, 1.2, d=.1), 'r': rows((0,), 1, 1.1, 1.2, d=.1), 'b': rows((-2, 2), 1, 1, 1.1, d=.1)}; vol(m, B, 2.95, 'wood', P, h=2.2, out=.45, gab=.4); wins(m, B, P)
    with side(m, B, 'f'): from_shop(m, s)
    slab(m, [(-4.8, .1, 2.5), (4.8, .1, 2.5), (4.8, -1.8, 2.95), (-4.8, -1.8, 2.95)]); m.box(-4.5, 4.5, -1.8, 0, -.4, .14, '#7a5c40', WD, skip='u'); [m.box(x - .08, x + .08, -.2, -.04, .1, 2.5, '#5f4632', WD, skip='u') for x in (-4.3, -1.5, 1.5, 4.3)]
    m.box(-1.9, 1.9, -.02, .04, 2.62, 3.2, W_, WD, paint=2); letters(m, -1.6, 1.6, .04, 2.76, 3.06); chimney(m, 2.4, -5, 4, 5.9, 'brick')
    if m.l < 2: n = 10 if m.l == 0 else 6; [(m.box(x - .7, x + .7, -1.5, -1.1, .55, .61, '#8a6240', WD), m.box(x - .6, x - .5, -1.45, -1.15, .14, .55, '#8a6240', WD), m.box(x + .5, x + .6, -1.45, -1.15, .14, .55, '#8a6240', WD)) for x in (-3.2, -1.6)]; m.bar((3.2, -.9, .14), (3.2, -.9, .95), .3, '#7a5636', n, .3, WD, caps=True); T.pot(m, 4.0, .3, .26, .42, .7, (*GREEN, '#c9575f')); T.pot(m, -4.0, .3, .26, .42, .7, (*GREEN, '#d9a441'))


@k(4.0, 1.8, 2.6, 1, 'centre')
def pt_parada(m):
    """a bus shelter closed against the wind"""
    m.box(-2, 2, -1.8, .1, -.4, .08, CONC, GR, skip='u'); B = (-2, 2, -1.75, -.1); vol(m, B, 2.15, 'board', {'l': [O(0, 1, .7, .8, d=.06)], 'r': [O(0, 1, .7, .8, d=.06)]}, h=0, base=0, skip='f'); [m.face([(a, -.1, 0), (b, -.1, 0), (b, -.1, 2.15), (a, -.1, 2.15)], (0, 1, 0), W_, WD, 1) for a, b in ((-2, -1.2), (1.2, 2))]
    m.face([(-1.95, -1.7, .08), (1.95, -1.7, .08), (1.95, -1.7, 2.15), (-1.95, -1.7, 2.15)], (0, 1, 0), '#b59a74', WD); [m.face([(x, -.1, .08), (x, -1.7, .08), (x, -1.7, 2.15), (x, -.1, 2.15)], (s, 0, 0), '#b59a74', WD) for x, s in ((-1.95, 1), (1.95, -1))]; m.box(-1.7, 1.7, -1.65, -1.2, .48, .55, '#8a6240', WD); [m.box(x - .05, x + .05, -1.6, -1.25, .08, .48, '#8a6240', WD) for x in (-1.4, 1.4)] if m.l < 2 else None
    slab(m, [(-2.3, .25, 2.5), (2.3, .25, 2.5), (2.3, -2.0, 2.15), (-2.3, -2.0, 2.15)]); m.bar((2.5, .2, -.4), (2.5, .2, 2.7), .035, '#8f9593', 6); m.box(2.25, 2.75, .18, .22, 2.2, 2.7, '#3f6a94', IR)


ROLES = dict(pt_cerco='fence', pt_portillo='gate', pt_pirca='wall', pt_lena='wood', pt_tendedero='washing', pt_tubos='bottles', pt_lupinos='flowers', pt_huella='drive', pt_bote='boat', pt_garaje='garage', pt_lenera='woodshed', pt_cobertizo='shed', pt_invernadero='greenhouse')
for n, r in ROLES.items(): T.META[n]['role'] = r

if __name__ == '__main__': write('pt', 'Houses, sheds, yards and village pieces of Patagonia: tools/blender/homes/homes_pt.py', sys.argv[1:]); listed()

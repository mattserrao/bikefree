"""The next regions' houses, second batch: Iceland, Kenya's Rift Valley, Kigali, the redwood towns. [new regions, 22 Dec 2026]
    python3 tools/blender/homes/homes_new2.py [set …]      → models/homes/homes-<set>.json
From general knowledge of how these places are built, not from a survey."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
from homes_new import less, dark, posts_gate, gwin, tank, bellg
TILE, TIN = '#a5694a', '#9aa0a1'
KEYS = ('ih', 'rv', 'kg', 'rt')
ROOF['redtin'] = ('#a8322a', ZN, 0, .09)      # a roof that is always red
n3 = lambda m, a, b, c: (a, b, c)[m.l]
def pole(m, x, y, z0, z1, r=.08, col='#6a4a30'): m.bar((x, y, z0), (x, y, z1), r, col, 7 if m.l < 2 else 4, mat=WD)
def shutfront(m, W, z=.1, n=None, h=2.3, cols=('#3a5a7a', '#7a3a2a', '#3f6a4a')):
    """steel doors along a shop row, one a bay, each its own colour, a painted band over them (no lettering)"""
    n = n or max(1, round(W / 3.2)); b = W / n
    for i in range(n): x = -W / 2 + b * (i + .5); c = cols[i % len(cols)]; m.box(x - b * .33, x + b * .33, 0, .05, z, z + h, c, IR, skip='b'); m.l == 0 and [m.box(x + q - .015, x + q + .015, .05, .07, z, z + h, dark(c, .7), IR, skip='b') for q in (-b * .16, 0, b * .16)]; m.box(x - b * .46, x + b * .46, 0, .06, z + h + .2, z + h + .75, dark(c, 1.35), IR, skip='b')

# ---------------------------------------------------------------------------------------------- Iceland
region('ih', 'iceland', native=['vik', 'dynjandi', 'jokulsarlon'], walls=['#f2f0ea', '#f2f0ea', '#e8e0c8', '#b83a2e', '#4a6a86', '#d8d8d4', '#5a7a62', '#c8b088'], trims=[['#f2f0ea', '#a8322a'], ['#f2f0ea', '#a8322a'], ['#f2f0ea', '#3a5a4a'], ['#f2f0ea', '#33383c'], ['#f2f0ea', '#2f5a86'], ['#f2f0ea', '#8a9094']], farm=['fm_rullur', 'fm_rullur', 'fm_staccionata', 'fm_corral'], wear=.08)
IH = dict(wall='zinc', rk='tin', ws='case', trim='#f4f2ec', door='panel', dc='#f4f2ec', base=.6, bk='#a8a49c', pitch=.8, out=.25, gab=.2, ww=1.1, wh=1.2, edge='#f4f2ec')
IC = less(IH, 'wall') | {'wall': ('#ffffff', IR, 1, None), 'pitch': .5, 'out': .35}
reg('ih', 'hus', 'house', 9, 8, win_=2, H=3.0, fn=lambda m: [dormer(m, x, 3.3) for x in (-2.2, 2.2)], extras=('porch',), _d=IH)
def dormer(m, x, z, y=-1.4, w=1.7):
    if m.l == 2: return
    B = (x - w / 2, x + w / 2, y - 2.2, y); vol(m, B, z + 1.5, 'zinc', {'f': [O(x * 0, z + .35, 1.0, 1.0, d=.08)]}, h=.7, axis='y', base=0, z0=z - .4, rk='tin', out=.15, gab=.12, edge='#f4f2ec')
    with side(m, B, 'f'): win(m, O(0, z + .35, 1.0, 1.0, d=.08), '#f4f2ec', 0, 1, 2)
reg('ih', 'tvilyft', 'house', 9, 9, floors=2, fh=2.7, win_=[2, 3], _d={**IH, 'pitch': .7})
reg('ih', 'steinhus', 'house', 13, 9, win_=3, H=3.0, side_win=2, extras=('porch',), _d=IC)
reg('ih', 'steinhus2', 'house', 11, 9, floors=2, fh=2.8, win_=[2, 3], _d=IC)
reg('ih', 'lina', 'row', 8, 9, floors=2, fh=2.7, win_=[1, 2], _d={**IH, 'pitch': .6})
def turf(m, x0, x1, y0, y1, h, sd=1):
    """a turf wall with its grass on top: battered, soft-edged, sods in a slanting lay"""
    b = .28; P = [(x0 - b, y0 - b, -.4), (x1 + b, y0 - b, -.4), (x1 + b, y1 + b, -.4), (x0 - b, y1 + b, -.4)]; Q = [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)]
    k = n3(m, 5, 3, 1); L = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
    for i, nn in enumerate(((0, -1, .2), (1, 0, .2), (0, 1, .2), (-1, 0, .2))):
        for j in range(k): m.face([L(P[i], Q[i], j / k), L(P[(i + 1) % 4], Q[(i + 1) % 4], j / k), L(P[(i + 1) % 4], Q[(i + 1) % 4], (j + 1) / k), L(P[i], Q[i], (j + 1) / k)], nn, m.r.choice(('#6a5a3e', '#5f5238', '#6f6a3e', '#5a5a34')), IR)
    m.face(Q, Z, '#6f8038', IR); m.l < 2 and m.leaves(max(20, int((x1 - x0) * (y1 - y0) * 26)), lambda R: (R.uniform(x0, x1), R.uniform(y0, y1), h + abs(R.gauss(0, .12))), ('#73863a', '#85964a', '#5f7030', '#9a9a52'), .16, (0, .2, 1), .5)
def turfroof(m, x0, x1, y0, y1, H, h):
    c = (x0 + x1) / 2; k = n3(m, 6, 3, 1)
    for s, xe in ((-1, x0 - .35), (1, x1 + .35)):
        for j in range(k): a, b = y0 + (y1 - y0) * j / k, y0 + (y1 - y0) * (j + 1) / k; m.face([(xe, a, H), (xe, b, H), (c, b, H + h), (c, a, H + h)], (s, 0, 1), m.r.choice(('#6a7c36', '#75863c', '#647532')), IR)
        m.l < 2 and m.leaves(int(abs(xe - c) * (y1 - y0) * 26), lambda R, s=s, xe=xe: (lambda t, y: (xe + (c - xe) * t, y, H + h * t + abs(R.gauss(0, .1))))(R.random(), R.uniform(y0, y1)), ('#73863a', '#85964a', '#5f7030', '#a0a058'), .17, (s * .5, 0, 1), .5)
@model('ih', 'torfbaer', 'house', 17, 11, 6)
def _(m):
    """a turf farm: three black timber gables with white boards, thick sod walls between, grass on every roof"""
    for x, w in ((-5.4, 3.4), (0, 4.0), (5.4, 3.4)):
        B = (x - w / 2, x + w / 2, -10, -.6); H = 2.3; h = 1.9; d = O(0 if x == 0 else .6, .1, .95, 1.95, d=.1, door=1); w1 = O(-.75, .95, .75, .85, d=.08); ops = [d] if x == 0 else [d, w1] if w < 3.6 else [d]; ops = ops + [O(0, 2.45, .7, .75, d=.08)]
        vol(m, B, H, 'dark', {'f': ops}, h=0, axis='y', base=.15, skip='lrb', bk='#7a756c')
        with side(m, B, 'f'):
            skin(m, w, [(-w / 2, H), (0, H + h), (w / 2, H)], [o for o in ops if o.z > H - .2], 'dark', H - .01)
            for o in ops: (entry(m, o, '#f4f2ec', 0, 0, False, 0, '#7a2a20') if o.k.get('door') else win(m, o, '#f4f2ec', 0, 1, 2))
            [m.face([(s * (w / 2 + .12), .06, H - .15), (s * (w / 2 - .12), .06, H - .15), (0, .06, H + h - .1), (0, .06, H + h + .18)], (0, 1, 0), '#f4f2ec', WD) for s in (-1, 1)]
        turfroof(m, x - w / 2, x + w / 2, -10, -.7, H, h)
    for a, b in ((-8.5, -7.3), (-3.5, -2.2), (2.2, 3.5), (7.3, 8.5)): turf(m, a, b, -10.4, -.9, 2.35)
    turf(m, -8.4, 8.4, -10.9, -10.0, 2.2); m.box(-1.2, 1.2, -.6, .4, -.3, .1, '#7d786e', BL, skip='u')
reg('ih', 'sumarhus', 'house', 7, 7, win_=1, dx=-1.6, H=2.6, extras=('porch',), _d={**IH, 'wall': 'dark', 'pitch': .7})
@model('ih', 'skemma', 'out', 11, 14, 6.4, role='shed')
def _(m):
    """a round-roofed iron shed"""
    n = n3(m, 12, 7, 4); r = 5.3; P = [(r * math.cos(math.pi * i / n), 5.8 * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
    for (a, z), (b, w) in zip(P, P[1:]): m.face([(a, -14, z), (b, -14, w), (b, 0, w), (a, 0, z)], (a + b, 0, z + w), '#b8bcbd', ZN)
    for y, s in ((0, 1), (-14, -1)): m.face([(a, y, z) for a, z in P], (0, s, 0), W_, ZN, 1)
    m.box(-2, 2, 0, .1, 0, 3.8, W_, ZN, paint=3, skip='b'); m.box(2.8, 3.7, 0, .08, 0, 2.1, '#f4f2ec', IR, skip='b')
@model('ih', 'fjos', 'out', 18, 11, 7, role='woodshed')
def _(m):
    """the cattle house: long, white, a red roof, a strip of windows, big doors"""
    B = (-9, 9, -11, 0); L = [O(x, 1.5, 1.6, .8, d=.1) for x in (-7, -4.6, -2.2, 6.6)]; D_ = O(2.4, .02, 3.2, 3.0, d=.1, door=1); K_ = (W_, IR, 1, None); vol(m, B, 3.5, K_, {'f': L + [D_]}, h=2.7, axis='x', out=.4, gab=.3, rk='tin', base=.5, bk='#a8a49c', edge='#f4f2ec'); m.box(D_.x0, D_.x1, -.08, 0, 0, 3.0, W_, ZN, paint=3)
    [win(m, o, '#f4f2ec', 0, 0, 2) for o in L]
@model('ih', 'kirkja', 'centre', 8, 15, 14)
def _(m):
    """the village church: white iron or board, a red roof, a small square steeple over the door"""
    vol(m, (-3.4, 3.4, -14, -1.6), 4.0, 'zinc', {'l': (S := [O(x, 1.4, .9, 1.7, .45, d=.1) for x in (-4, -1.2, 1.6, 4.4)]), 'r': S}, h=3.0, axis='y', out=.25, gab=.2, rk='tin', base=.5, bk='#8a867e', edge='#f4f2ec')
    for k in 'lr':
        with side(m, (-3.4, 3.4, -14, -1.6), k): [win(m, o, '#f4f2ec', 0, 2, 2) for o in S]
    TB = (-1.35, 1.35, -2.9, -.2); d = O(0, .4, 1.2, 2.3, d=.12, door=1); vol(m, TB, 7.6, 'zinc', {'f': [d, O(0, 4.4, .7, 1.1, .35, d=.1)]}, base=.5, bk='#8a867e')
    with side(m, TB, 'f'): entry(m, d, '#f4f2ec', 0, 2, False, 0, '#f4f2ec'); win(m, O(0, 4.4, .7, 1.1, .35, d=.1), '#f4f2ec', 0, 1, 2)
    for a, b in (((-1.6, .05), (1.6, .05)), ((1.6, .05), (1.6, -3.15)), ((1.6, -3.15), (-1.6, -3.15)), ((-1.6, -3.15), (-1.6, .05))): m.face([(*a, 7.55), (*b, 7.55), (0, -1.55, 12.2)], (a[0] + b[0], a[1] + b[1] + 3.1, 1), W_, ZN, 3)
    m.box(-.04, .04, -1.59, -1.51, 12.1, 13.3, IRON); m.box(-.3, .3, -1.59, -1.51, 12.75, 12.83, IRON)
@model('ih', 'vikurkirkja', 'centre', 13, 24, 21)
def _(m):
    """the church on its hill: white render, a steep red roof, the tower in front with its red spire"""
    K_ = ('#f4f2ec', IR, 0, None); B = (-5, 5, -23, -3.8); S = [O(x, 2.0, 1.1, 2.6, .55, d=.25) for x in (-7, -3.5, 0, 3.5, 7)]; vol(m, B, 5.6, K_, {'l': S, 'r': S, 'b': [O(0, 3, 1.4, 2.4, .7, d=.25)]}, h=5.2, axis='y', out=.4, gab=.3, rk='redtin', base=.5, bk='#a8a49c', edge='#f4f2ec')
    for k in 'lr':
        with side(m, B, k): [win(m, o, '#f4f2ec', 0, 2, 2) for o in S]
    TB = (-2.1, 2.1, -4.4, -.2); d = O(0, .5, 1.7, 2.9, .85, d=.25, door=1); bl = O(0, 9.4, 1.0, 1.7, .5, d=.25); vol(m, TB, 12.2, K_, {'f': [d, O(0, 5.4, .8, 1.6, .4, d=.2), bl], 'l': [bl], 'r': [bl], 'b': [bl]}, h=0, base=.5, bk='#a8a49c')
    for k in 'fblr':
        with side(m, TB, k): m.face([(bl.x0, -.24, bl.z), (bl.x1, -.24, bl.z), (bl.x1, -.24, bl.z1), (bl.x0, -.24, bl.z1)], (0, 1, 0), '#2a2c2e')
    with side(m, TB, 'f'): T.door(m, d, 0, '#7a2a20', True); win(m, O(0, 5.4, .8, 1.6, .4, d=.2), '#f4f2ec', 0, 1, 2)
    C = [(-2.4, .1), (2.4, .1), (2.4, -4.7), (-2.4, -4.7)]; [m.face([(*a, 12.4), (*b, 12.4), (0, -2.3, 19.2)], ((a[0] + b[0]), (a[1] + b[1] + 4.6), 1.2), '#a8322a', ZN) for a, b in zip(C, C[1:] + C[:1])]; m.box(-.05, .05, -2.35, -2.25, 19, 20.6, IRON); m.box(-.4, .4, -2.35, -2.25, 19.9, 20.0, IRON); m.box(-1.5, 1.5, -.2, 1.2, -.5, .4, '#9a968e', GR, skip='u')
@model('ih', 'sjoppa', 'centre', 16, 12, 5.5)
def _(m):
    """the filling station and its shop: a flat canopy, two pumps, big panes"""
    house(m, 14, 7, y=-5, win_=0, H=3.6, roof_='flat', extras=('shop',), **less(IC, 'pitch') | {'par': .5}); m.box(-5, 5, -4.4, 0, 3.9, 4.4, W_, IR, paint=3); m.box(-4.9, 4.9, -4.3, -.1, 3.85, 3.9, '#f4f2ec', IR); [m.box(x - .12, x + .12, -2.3, -2.06, -.3, 3.9, '#d8d8d4', IR) for x in (-3.6, 3.6)]
    m.box(-4.4, 4.4, -2.7, -1.6, -.2, .16, '#b0aca4', GR, skip='u'); [(m.box(x - .35, x + .35, -2.4, -1.95, .16, 1.75, '#e8e6e0', IR), m.box(x - .28, x + .28, -1.95, -1.93, 1.1, 1.55, '#26282a', IR)) for x in (-1.6, 1.6)]
reg('ih', 'gisti', 'centre', 20, 9, win_=5, H=3.0, extras=('veranda',), _d={**IH, 'wall': 'dark', 'pitch': .55})
exec(posts_gate('ih', '#e8e6e0', 'IR', 1.3, '#d8d6d0'))
@model('ih', 'virgirding', 'yard', 3, .3, 1.2, role='fence')
def _(m): [m.bar((x, 0, -.3), (x, 0, 1.15), .05, '#8a8476', 5, mat=WD) for x in (-1.45, 0, 1.45)]; m.l < 2 and [m.bar((-1.5, .03, z), (1.5, .03, z), .012, '#9a9e9f', 3) for z in (.2, .4, .6, .85, 1.08)]
@model('ih', 'gardur', 'yard', 3, .7, 1.0, role='wall')
def _(m): turf(m, -1.5, 1.5, -.25, .25, .75)

# ---------------------------------------------------------------------------------------------- Kenya's Rift Valley (Iten, the Kerio Valley, Naivasha)
region('rv', 'riftvalley', native=['iten', 'hellsgate'], walls=['#4a8ab0', '#e8c860', '#5a9a6a', '#d88a5a', '#e8e0cc', '#c85a4a', '#b8d0c0', '#d8b8a0'], trims=[['#2f4a6a', TIN], ['#6a3a2a', TIN], ['#3a5a3a', '#8a4a38'], ['#e8e0cc', TIN], ['#3a3a3a', '#7a5a48']], farm=['fm_mais', 'fm_mais', 'fm_corral', 'fm_platanos', 'fm_staccionata'], wear=.35, under={'color': '#a8603c', 'surface': 8})
RV = dict(wall='plaster', rk='tin', ws='case', trim=W_, tp=2, door='board', dc=W_, base=.25, bk='#8a7a6c', pitch=.4, out=.6, gab=.4, ww=.9, wh=1.0, sur='#c8b8a0')
reg('rv', 'mabati', 'house', 9, 6, win_=2, H=2.7, _d={**RV, 'wall': 'iron'})
@model('rv', 'nyumba', 'house', 11, 8, 5.4)
def _(m):
    """the family house: a painted wall, its lower third another colour, a tin roof with a porch, the rain tank"""
    house(m, 10, 7, y=-1.2, win_=2, H=3.0, extras=('porch',), **RV); [m.box(-5.02, a, -1.2, -1.17, .25, .95, '#7a4a34', PL, skip='b') if s < 0 else m.box(a, 5.02, -1.2, -1.17, .25, .95, '#7a4a34', PL, skip='b') for s, a in ((-1, -.6), (1, .6))]
    n = n3(m, 12, 8, 5); m.box(4.2, 5.4, -.95, .2, -.2, .5, '#8a7a6c', BL, skip='u'); m.bar((4.8, -.4, .5), (4.8, -.4, 2.1), .55, '#2a2c2e', n, .55, caps=True); m.l < 2 and m.bar((4.8, -.6, 2.6), (4.8, -.45, 2.05), .05, '#8a9294', 5)
@model('rv', 'nyasi', 'house', 7, 7, 5)
def _(m):
    """a round house: mud wall, a cone of thatch in rings, a low door"""
    n = n3(m, 18, 10, 6); r = 2.7; cy = -3.5; m.bar((0, cy, -.3), (0, cy, 2.0), r, '#a8764e', n, mat=PL); R = [(3.5, 1.75), (2.9, 2.35), (2.0, 3.2), (1.1, 3.95), (.12, 4.7)]
    for (a, z), (b, w) in zip(R, R[1:]): m.bar((0, cy, z - .1), (0, cy, w), a, m.r.choice(('#9a8450', '#8a7446', '#a48e5a')), n, b, WD)
    m.face([(3.5 * math.cos(math.tau * i / n), cy + 3.5 * math.sin(math.tau * i / n), 1.66) for i in range(n)], (0, 0, -1), '#5a4a30', WD); m.box(-.45, .45, cy + r - .1, cy + r + .06, 0, 1.7, '#5a3a26', WD); m.box(1.0, 1.5, cy + r - .42, cy + r - .2, .9, 1.3, '#3a2a1c', WD)
@model('rv', 'maduka', 'row', 10, 9, 5)
def _(m):
    """the shop row: a stepped front in one bright colour, steel doors, a tin veranda on poles"""
    B = (-5, 5, -9, -1.8); vol(m, B, 3.2, 'plaster', {}, base=.3, bk='#8a7a6c', mono=-.5, rk='tin', out=.05); m.box(-5, 5, -2.0, -1.78, 0, 4.3, W_, PL, paint=1, skip='u')
    with moved(m, lambda q: (q[0], q[1] - 1.78, q[2]), lambda n: n): shutfront(m, 10, .2, 3)
    m.box(-5, 5, -1.8, 0, -.4, .18, '#b0a08c', GR, skip='u'); slab(m, [(-5.1, .1, 2.75), (5.1, .1, 2.75), (5.1, -1.8, 3.2), (-5.1, -1.8, 3.2)], .05, W_, ZN, 3); [pole(m, x, -.15, .18, 2.75, .06) for x in (-4.8, -1.6, 1.6, 4.8)]
@model('rv', 'hoteli', 'row', 9, 11, 8, 2)
def _(m):
    """two floors of rendered block on the main street: shops below, a balcony along the rooms above"""
    house(m, 9, 9.5, y=-1.3, floors=2, fh=3.2, win_=[0, 3], roof_='flat', side_win=0, **{**less(RV, 'pitch'), 'par': .9})
    with moved(m, lambda q: (q[0], q[1] - 1.27, q[2]), lambda n: n): shutfront(m, 9, .15, 3, 2.1, ('#2f6a8a', '#8a3a2a', '#c8942a'))
    m.box(-4.5, 4.5, -1.3, 0, 3.05, 3.2, '#c8c0b0', GR); m.box(-4.5, 4.5, -.14, 0, 3.2, 4.15, W_, PL, paint=1); [m.box(x - .14, x + .14, -.28, 0, 0, 3.05, W_, PL, paint=1) for x in (-4.3, 0, 4.3)]; m.box(-4.5, 4.5, -1.3, 0, -.4, .12, '#b0a08c', GR, skip='u'); tank(m, 2, -7, 6.45, .6, 1.4)
@model('rv', 'kibanda', 'out', 4, 3, 3, role='garage')
def _(m):
    """a wooden kiosk, its hatch propped open, a shelf of goods"""
    K_ = 'board'; B = (-1.5, 1.5, -2.8, -.6); vol(m, B, 2.3, K_, {'f': [O(0, 1.0, 2.2, 1.0, d=.1)]}, base=.15, bk='#7a6a5a', mono=-.3, rk='tin', out=.35); m.face([(-1.1, -.75, 1.0), (1.1, -.75, 1.0), (1.1, -.75, 2.0), (-1.1, -.75, 2.0)], (0, 1, 0), '#2a2420'); slab(m, [(-1.1, .3, 2.25), (1.1, .3, 2.25), (1.1, -.58, 2.0), (-1.1, -.58, 2.0)], .04, W_, WD, 1); m.box(-1.2, 1.2, -.6, -.2, .92, 1.0, '#8a6a48', WD)
    m.l < 2 and [m.box(-1 + .25 * i, -.82 + .25 * i, -.5, -.32, 1.0, 1.0 + m.r.uniform(.12, .3), m.r.choice(('#d9a632', '#c0392b', '#3f7a5a', '#e8e4da', '#2f5a9a')), IR) for i in range(8)]
@model('rv', 'ghala', 'out', 3.4, 3.4, 4, role='woodshed')
def _(m):
    """the maize store: a woven basket on legs under a thatch cap"""
    n = n3(m, 12, 8, 5); [pole(m, x, y, -.3, .8, .07) for x in (-.8, .8) for y in (-.9, -2.5)]; m.bar((0, -1.7, .75), (0, -1.7, 2.3), 1.1, '#a88a58', n, 1.3, WD); m.bar((0, -1.7, 2.25), (0, -1.7, 3.7), 1.8, '#94804e', n, .06, WD)
@model('rv', 'kanisa', 'centre', 10, 15, 8)
def _(m):
    """a tin-roofed church: rendered, a cross in blocks over the door, tall side windows"""
    house(m, 9, 14, y=-.6, axis='y', H=4.0, win_=2, side_win=4, back_win=0, dw=1.6, wh=1.7, **less(RV, 'dw', 'wh', 'axis')); m.box(-.12, .12, -.62, -.5, 3.9, 5.3, '#f2efe6', PL); m.box(-.5, .5, -.62, -.5, 4.7, 4.95, '#f2efe6', PL)
@model('rv', 'shule', 'centre', 24, 9, 6)
def _(m):
    """the school: a long block, blue below and cream above, a veranda, the flagpole"""
    house(m, 22, 7, y=-2, win_=6, H=3.1, **{**RV, 'wall': ('#efe6cc', PL, 0, None), 'trim': '#3a6a9a', 'tp': 0, 'dc': '#3a6a9a'}); m.box(-11.02, -.7, -2, -1.97, .2, .92, '#3a6a9a', PL, skip='b'); m.box(.7, 11.02, -2, -1.97, .2, .92, '#3a6a9a', PL, skip='b'); slab(m, [(-11.4, .1, 2.6), (11.4, .1, 2.6), (11.4, -2, 3.1), (-11.4, -2, 3.1)], .05, W_, ZN, 3); [pole(m, x, -.1, 0, 2.6, .07, '#3a6a9a') for x in (-11, -7.3, -3.7, 0, 3.7, 7.3, 11)]
    m.box(-11, 11, -2, 0, -.4, .12, '#b0a08c', GR, skip='u')
@model('rv', 'soko', 'centre', 14, 9, 4)
def _(m):
    """market day: rough tables under tarpaulins and tin, heaps of tomatoes, bananas, maize, sacks"""
    R = m.r
    for i, (x, c) in enumerate(((-5, '#3a6a9a'), (0, '#c8602f'), (5, '#8a9294'))):
        for y in (-2, -6.4):
            [pole(m, x + a, y + b, -.2, 2.4 if b < 0 else 2.7, .045) for a in (-1.9, 1.9) for b in (-1.2, 1.2)]; m.face([(x - 2.1, y - 1.4, 2.4), (x + 2.1, y - 1.4, 2.4), (x + 2.1, y + 1.4, 2.72), (x - 2.1, y + 1.4, 2.72)], Z, c, IR); m.face([(x - 2.1, y - 1.4, 2.38), (x + 2.1, y - 1.4, 2.38), (x + 2.1, y + 1.4, 2.7), (x - 2.1, y + 1.4, 2.7)], (0, 0, -1), dark(c, .6), IR); m.box(x - 1.7, x + 1.7, y - .6, y + .6, .65, .75, '#7a5a3a', WD); [pole(m, x + a, y, 0, .65, .06) for a in (-1.5, 1.5)]
            if m.l < 2: [m.ball((x + R.uniform(-1.5, 1.5), y + R.uniform(-.4, .4), .8), R.uniform(.1, .17), R.choice(('#c0392b', '#d9a632', '#6a8a3a', '#e8c83a', '#d9622f')), .8, 6, 3) for _ in range(n3(m, 16, 6, 0))]; m.ball((x + 1.9, y + 1.0, .35), .4, '#d8ccb0', 1.2, 7, 4)
exec(posts_gate('rv', '#8a7a6c', 'BL', 1.6, '#4a5a6a'))
@model('rv', 'fito', 'yard', 3, .3, 1.4, role='fence')
def _(m): N = n3(m, 22, 11, 5); [m.bar((-1.45 + 2.9 * i / N, 0, -.3), (-1.45 + 2.9 * i / N + m.r.uniform(-.06, .06), 0, m.r.uniform(1.1, 1.45)), .035, m.r.choice(('#7a6448', '#8a7454', '#6a563e')), 4, mat=WD) for i in range(N + 1)]; [m.bar((-1.5, .05, z), (1.5, .05, z), .03, '#6a563e', 4, mat=WD) for z in (.4, .95)]
@model('rv', 'ua', 'yard', 3, 1.0, 1.7, role='wall')
def _(m): m.box(-1.5, 1.5, -.3, .3, -.2, 1.0, '#3f5a2c', IR); m.leaves(560, lambda R: (R.uniform(-1.5, 1.5), R.gauss(0, .3), R.uniform(.05, 1.35)), ('#4f7032', '#5a7836', '#3f5a2a', '#6a7a3a'), .095, (0, .8, .5), .6)

# ---------------------------------------------------------------------------------------------- Kigali
region('kg', 'kigali', native=['kigali'], walls=['#e8d8b8', '#d8b890', '#f0e8d8', '#c89a70', '#e0c8a0', '#d0a888'], trims=[['#5a3a26', '#a8553c'], ['#e8e0d0', '#a8553c'], ['#5a3a26', '#8a4a38'], ['#3a4a50', '#9a4a34']], farm=['fm_platanos', 'fm_cafe', 'fm_te', 'fm_mais'], wear=.15, under={'color': '#a8603c', 'surface': 1})
KG = dict(wall='cal', rk='tile', rc='#a8553c', ws='case', trim=W_, tp=2, door='panel', dc=W_, base=.4, bk='#8a6a54', pitch=.42, out=.7, gab=.5, ww=1.3, wh=1.3, sur='#e8dcc4')
KB = {**KG, 'wall': 'brick'}
reg('kg', 'inzu', 'house', 12, 9, win_=2, H=3.0, hip=3, extras=('porch',), _d=KB)
reg('kg', 'inzu2', 'house', 11, 9, win_=2, H=3.0, hip=2.6, extras=('veranda',), _d=KG)
reg('kg', 'ibati', 'house', 8, 7, win_=1, dx=-2.2, H=2.7, _d=less(KG, 'rk', 'rc') | {'rk': 'tin', 'ww': 1.0, 'pitch': .3})
@model('kg', 'umudugudu', 'house', 14, 11, 9.5, 2)
def _(m):
    """a hillside villa: two floors, stone below, a deep balcony on round columns, hipped tiles"""
    house(m, 13, 9, y=-2, floors=2, fh=3.0, win_=[2, 4], roof_='hip', ground='brick', **KG); m.box(-6.5, 1.5, -2, 0, 2.85, 3.05, '#e8dcc4', GR); rail(m, -6.4, 1.4, -.08, 3.05, .95, '#3a3e40', .16 if m.l == 0 else .5, IR); [m.bar((x, -.3, 0), (x, -.3, 5.5), .2, '#f0e8d8', n3(m, 12, 7, 4), mat=GR) for x in (-6.2, -2.4, 1.3)]
@model('kg', 'iduka', 'row', 9, 11, 7.4, 2)
def _(m):
    """shops on the avenue: an arcade below, offices with strip windows above, a sheet-metal cornice"""
    house(m, 9, 9.3, y=-1.6, floors=2, fh=3.3, win_=[0, 3], extras=('shop',), roof_='flat', side_win=0, back_win=2, **{**less(KG, 'rk', 'rc', 'pitch'), 'ww': 1.9, 'par': .8}); m.box(-4.5, 4.5, -1.6, 0, 3.15, 3.35, '#e8dcc4', GR); [m.box(x - .17, x + .17, -.36, -.02, 0, 3.15, W_, IR, paint=1) for x in (-4.3, -1.45, 1.45, 4.3)]; m.box(-4.5, 4.5, -1.6, 0, -.4, .15, '#b8a890', GR, skip='u'); m.box(-4.4, 4.4, -.06, 0, 3.35, 3.85, '#2f5a7a', IR)
def slabs(W, n, fh, D):
    return lambda m: [m.box(-W / 2 - .3, W / 2 + .3, -.05, 1.1, i * fh - .14, i * fh + .04, '#e8dcc4', GR) for i in range(1, n)] and [m.box(-W / 2 - .3, W / 2 + .3, 1.0, 1.08, i * fh, i * fh + .9, W_, IR, paint=1) for i in range(1, n)] and m.box(-1.5, 1.5, -D + 2, -D + 5, n * fh, n * fh + 2.4, W_, IR, paint=1, skip='u')
reg('kg', 'amagorofa', 'house', 17, 14, floors=4, fh=3.0, win_=[3, 4, 4, 4], roof_='flat', side_win=1, back_win=3, rare=.15, fn=slabs(17, 4, 3.0, 14), Hm=14.4, _d=less(KG, 'rk', 'rc', 'pitch') | {'par': .8})
@model('kg', 'ibiro', 'house', 20, 16, 26, 7, rare=.3)
def _(m):
    """an office block of the new city: blue-green glass between pale fins, a recessed foot, a sloping top"""
    W, D, H, fh = 18, 14, 24.5, 3.5; m.box(-W / 2 + 1, W / 2 - 1, -D + 1, -1, -.6, 4, '#3a4a50', IR, gloss=.8); m.box(-W / 2, W / 2, -D, 0, 4, H, '#3f6a72', IR, gloss=.9)
    for i in range(1, 7): m.box(-W / 2 - .15, W / 2 + .15, -D - .15, .15, i * fh + .5, i * fh + .95, '#e4e0d6', GR)
    if m.l < 2: [m.box(-W / 2 + W * i / 8 - .12, -W / 2 + W * i / 8 + .12, *y, 4, H, '#e4e0d6', GR) for i in range(9) for y in ((0, .35), (-D - .35, -D))]; [m.box(*x, -D + D * i / 6 - .12, -D + D * i / 6 + .12, 4, H, '#e4e0d6', GR) for i in range(1, 6) for x in ((-W / 2 - .3, -W / 2), (W / 2, W / 2 + .3))]
    m.box(-W / 2 - .3, W / 2 + .3, -D - .3, .3, H, H + .5, '#e4e0d6', GR); m.box(-4, 5, -D + 2, -4, H + .5, H + 2.4, '#b8b4aa', IR); [m.box(x - .3, x + .3, -.7, -.1, -.4, 4, '#e4e0d6', GR) for x in (-7.5, -2.5, 2.5, 7.5)]
@model('kg', 'kiliziya', 'centre', 13, 22, 15)
def _(m): church(m, 13, 22, 'brick', 'tile', rc='#a8553c', tower='side', th=13, sur='#e8dcc4', dc='#5a3a26', pitch=.5)
@model('kg', 'isoko', 'centre', 18, 12, 6)
def _(m):
    """the covered market: brick piers, a tin roof in two lifts, heaps on tiled counters"""
    [m.box(x - .25, x + .25, y - .25, y + .25, -.3, 3.4, '#a8705a', BR, skip='u') for x in (-8.4, -2.8, 2.8, 8.4) for y in (-1.2, -11)]; [slab(m, [(-9, y0, 3.4), (9, y0, 3.4), (9, y1, 4.4), (-9, y1, 4.4)], .06, '#a8553c', ZN, 0) for y0, y1 in ((-.6, -4.6), (-11.6, -7.6))]; [slab(m, [(-9, y0, 4.9), (9, y0, 4.9), (9, -6.1, 5.5), (-9, -6.1, 5.5)], .06, '#a8553c', ZN, 0) for y0 in (-4.0, -8.2)]; m.box(-9, 9, -11.6, -.3, -.4, .12, '#b8a890', GR, skip='u'); R = m.r
    for x in (-6, -2, 2, 6):
        for y in (-3, -9): m.box(x - 1.4, x + 1.4, y - .5, y + .5, .12, .85, '#e4dccc', GR); m.l < 2 and [m.ball((x + R.uniform(-1.2, 1.2), y + R.uniform(-.35, .35), .92), .15, R.choice(('#e8c83a', '#6a8a3a', '#c0392b', '#d9822f', '#7a4a7a')), .8, 6, 3) for _ in range(n3(m, 13, 5, 0))]
@model('kg', 'lisansi', 'centre', 16, 12, 6)
def _(m):
    """the filling station: a wide canopy on two posts, pumps, a glass shop"""
    house(m, 10, 5, y=-7, win_=0, H=3.4, roof_='flat', extras=('shop',), **less(KG, 'rk', 'rc', 'pitch') | {'par': .4}); m.box(-7.5, 7.5, -6, 0, 4.6, 5.3, '#f4f2ec', IR); m.box(-7.55, 7.55, -6.05, .05, 4.75, 5.0, '#c0392b', IR); [m.box(x - .2, x + .2, -3.2, -2.8, -.3, 4.6, '#e8e6e0', IR) for x in (-4.5, 4.5)]; [(m.box(x - 1.3, x + 1.3, -3.6, -2.4, -.2, .16, '#b8b0a0', GR, skip='u'), m.box(x - .4, x + .4, -3.25, -2.75, .16, 1.8, '#c0392b', IR)) for x in (-2.2, 2.2)]
reg('kg', 'igaraje', 'out', 6, 6, H=2.7, win_=0, side_win=0, back_win=0, dw=3.0, door='board', dc='#5a3a26', role='garage', _d=less(KB, 'door', 'dc') | {'pitch': .3})
reg('kg', 'ububiko', 'out', 5, 4, H=2.4, win_=0, side_win=1, back_win=0, door='board', role='shed', _d=less(KB, 'door', 'rk', 'rc') | {'rk': 'tin', 'pitch': .25})
exec(posts_gate('kg', '#a8705a', 'BR', 2.0, '#3a4a50'))
@model('kg', 'urukuta', 'yard', 3, .4, 2.0, role='wall')
def _(m): m.box(-1.5, 1.5, -.13, .13, -.4, 1.5, '#a8705a', BR, skip='u'); m.box(-1.5, 1.5, -.18, .18, 1.5, 1.6, '#e8dcc4', GR); m.leaves(130, lambda R: (R.uniform(-1.5, 1.5), .16 + abs(R.gauss(0, .1)), R.uniform(1.0, 1.9)), ('#4f7a32', '#5f8a3a', '#c23a7a', '#3f6a2a'), .15, (0, .8, .5), .6)
@model('kg', 'uruzitiro', 'yard', 3, .8, 1.6, role='fence')
def _(m): m.box(-1.5, 1.5, -.25, .25, -.2, 1.1, '#3a5a28', IR); m.leaves(560, lambda R: (R.uniform(-1.5, 1.5), R.gauss(0, .26), R.uniform(.05, 1.3)), ('#4a7030', '#527634', '#3a5a28'), .09, (0, .8, .5), .5)

# ---------------------------------------------------------------------------------------------- the redwood towns (Phillipsville, Myers Flat, Weott, Pepperwood)
region('rt', 'redwoodtown', native=['giants'], walls=['#8a5236', '#7a4a32', '#a06a48', '#e8e0cc', '#6a7a6a', '#8a9a9a', '#c8b48a', '#9a4a3a'], trims=[['#e8e0cc', '#4a4640'], ['#2e4a3a', '#5a4a3c'], ['#e8e0cc', '#3f5a4a'], ['#6a2a20', '#4a4640']], farm=['fm_staccionata', 'fm_meli', 'fm_rotoballe'], wear=.3, under={'color': '#7a5a40', 'surface': 4})
RT = dict(wall='board', rk='shingle', ws='sash', trim=W_, tp=2, door='panel', dc=W_, base=.5, bk='#8a8276', pitch=.7, out=.6, gab=.5, ww=1.0, wh=1.4)
reg('rt', 'cabin', 'house', 8, 9, axis='y', win_=2, H=2.9, extras=('porch',), chim=((3.4, -5),), fn=lambda m: gwin(m, 3.7), _d=RT)
@model('rt', 'craftsman', 'house', 11, 12, 7.8)
def _(m):
    """the bungalow: a low broad gable to the road, a deep porch on tapered posts over stone"""
    house(m, 10, 9, y=-2.8, axis='y', win_=2, H=3.0, side_win=3, chim=((4.6, -6),), **{**RT, 'pitch': .5, 'out': .9}); gwin(m, 3.7, -2.8, 1.6, .8); vol_ = (-4.2, 4.2, -2.8, 0); roof(m, vol_, 2.7, 1.7, 'y', .6, .5, 'shingle'); m.face([(-4.2, -.1, 2.7), (4.2, -.1, 2.7), (0, -.1, 4.4)], (0, 1, 0), W_, WD, 1); m.box(-4.2, 4.2, -2.8, 0, -.5, .5, '#7a5a3c', WD, skip='u'); m.box(-4.2, 4.2, -.3, -.1, 2.45, 2.72, W_, WD, paint=2)
    for x in (-3.8, 3.8): m.box(x - .4, x + .4, -.75, .05, -.5, 1.3, '#8f887c', BL, skip='u'); m.bar((x, -.35, 1.3), (x, -.35, 2.5), .32, W_, 4, .22, WD, paint=2)
    rail(m, -3.4, -.8, -.2, .5, .85, W_, .16 if m.l == 0 else .5, WD, 2); rail(m, .8, 3.4, -.2, .5, .85, W_, .16 if m.l == 0 else .5, WD, 2); m.box(-.8, .8, 0, .5, -.5, .22, '#7a5a3c', WD, skip='u')
@model('rt', 'victoria', 'house', 11, 12, 11, 2)
def _(m):
    """an old lumber family's house: two floors, a bay under its own gable, fish-scale shingles, a turned porch"""
    house(m, 10, 10, y=-1.8, floors=2, fh=3.1, win_=[1, 1], dx=2.6, axis='x', **{**RT, 'wall': 'paintboard', 'pitch': .8}); B = (-4.4, -.4, -5, -.7); vol(m, B, 6.2, 'paintboard', {'f': (S := [O(0, 1.0, 1.7, 1.7, d=.1), O(0, 4.1, 1.7, 1.5, d=.1)]), 'l': (Q := [O(1.2, 1.0, .8, 1.7, d=.1), O(1.2, 4.1, .8, 1.5, d=.1)])}, h=2.6, axis='y', out=.45, gab=.4, rk='shingle', gk='shingle', base=.5, bk='#8a8276')
    with side(m, B, 'f'): [win(m, o, W_, 2, 3, 2, head=1) for o in S]; gwin(m, 6.9, 0, .8, .8)
    with side(m, B, 'l'): [win(m, o, W_, 2, 3, 2, head=1) for o in Q]
    slab(m, [(.0, .2, 2.75), (5.2, .2, 2.75), (5.2, -1.8, 3.2), (.0, -1.8, 3.2)], .07, *ROOF['shingle'][:3]); [m.box(x - .07, x + .07, -.1, .04, .5, 2.75, W_, WD, paint=2) for x in (.2, 1.8, 3.5, 5.0)]; lace(m, .1, 5.1, 0, 2.6, n3(m, 20, 8, 3), .18, '#f2ece0'); m.box(0, 5.2, -1.8, .1, -.5, .5, '#8a7a6a', WD, skip='u'); m.box(1.9, 3.3, .1, .6, -.5, .22, '#8a7a6a', WD, skip='u')
def false(name, W, D, h, step, cls='row', **kw):
    def f(m):
        house(m, W, D - 2.4, y=-2.4, axis='y', win_=0, side_win=1, back_win=1, H=3.6, extras=('shop',), **{**RT, 'pitch': .45, 'out': .2, 'gab': .05, 'wall': kw.get('wall', 'board')}); K_ = KIND[kw.get('wall', 'board')]
        m.box(-W / 2 - .05, W / 2 + .05, -2.2, -1.98, 2.95, h, K_[0], K_[1], paint=K_[2]); step and m.box(-W * .27, W * .27, -2.2, -1.98, h, h + .7, K_[0], K_[1], paint=K_[2]); [m.box(a, b, -2.25, -1.8, z, z + .2, W_, WD, paint=2) for a, b, z in ([(-W / 2 - .15, W / 2 + .15, h)] if not step else [(-W / 2 - .15, -W * .27, h), (W * .27, W / 2 + .15, h), (-W * .27 - .1, W * .27 + .1, h + .7)])]
        m.box(-W * .33, W * .33, -1.98, -1.92, 4.2, h - .25, '#4a3424', WD); slab(m, [(-W / 2 - .1, .1, 2.9), (W / 2 + .1, .1, 2.9), (W / 2 + .1, -2, 3.4), (-W / 2 - .1, -2, 3.4)], .07, *ROOF['shingle'][:3]); [m.box(x - .08, x + .08, -.16, 0, .2, 2.9, '#6a4a34', WD) for x in ([-W / 2 + .2 + (W - .4) * i / 3 for i in range(4)])]; m.box(-W / 2, W / 2, -2, 0, -.5, .2, '#7a5a3c', WD, skip='u')
        kw.get('fn') and kw['fn'](m)
    kit('rt', W, D, h + 1, 1, cls)(named(f, f'rt_{name}'))
def named(f, n): f.__name__ = n; return f
false('front', 8, 12, 5.6, True); false('front2', 7, 12, 5.2, False, wall='paintboard')
def bear(m, x, y, s=1., col='#6a4228'):
    """a bear cut from a log with a chainsaw"""
    n = n3(m, 9, 6, 4); m.bar((x, y, 0), (x, y, .3 * s), .42 * s, '#8a5a38', n, .4 * s, WD); m.ball((x, y, .95 * s), .42 * s, col, 1.35, n, 5 if m.l == 0 else 3, mat=WD); m.ball((x, y + .06 * s, 1.68 * s), .27 * s, col, .95, n, 4, mat=WD); m.l < 2 and (m.ball((x, y + .3 * s, 1.62 * s), .12 * s, '#a87a50', .8, 6, 3, mat=WD), [m.ball((x + q * .2 * s, y + .02, 1.92 * s), .09 * s, col, 1, 5, 3, mat=WD) for q in (-1, 1)], [m.line([(x + q * .34 * s, y + .1, 1.2 * s), (x + q * .3 * s, y + .45 * s, .95 * s)], .11 * s, col, 5, mat=WD) for q in (-1, 1)])
false('burl', 11, 13, 5.4, True, 'centre', fn=lambda m: (bear(m, -4.6, -.9, 1.1), bear(m, 4.7, -.8, .8, '#7a5236'), [m.bar((x, -.7, .2), (x, -.7, .62), .42, '#8a5a38', n3(m, 12, 7, 5), .46, WD, caps=True) for x in (-2.6, 2.4)]))
@model('rt', 'motel', 'centre', 26, 10, 5.4)
def _(m):
    """the motor court: six doors in a row under one long roof, a chair by each, an office at the end"""
    B = (-13, 13, -9, -2); D_ = [O(-10.8 + 4.3 * i, .3, .95, 2.1, d=.1, door=1) for i in range(6)]; W2 = [O(-9.1 + 4.3 * i, 1.0, 1.4, 1.3, d=.1) for i in range(6)]; vol(m, B, 3.0, 'board', {'f': D_ + W2}, h=1.9, axis='x', out=.3, gab=.4, rk='shingle', base=.3, bk='#8a8276')
    with moved(m, lambda q: (q[0], q[1] - 2, q[2]), lambda n: n): [entry(m, o, W_, 2, 2, False, 0, W_) for o in D_]; [win(m, o, W_, 2, 1, 2) for o in W2]
    slab(m, [(-13.4, .1, 2.6), (13.4, .1, 2.6), (13.4, -2.1, 3.05), (-13.4, -2.1, 3.05)], .07, *ROOF['shingle'][:3]); [pole(m, x, -.1, .15, 2.6, .1, '#7a5236') for x in (-12.8, -8.6, -4.3, 0, 4.3, 8.6, 12.8)]; m.box(-13, 13, -2, 0, -.4, .15, '#a8a094', GR, skip='u')
@model('rt', 'gas', 'centre', 14, 12, 5.4)
def _(m):
    """an old filling station: a peaked little office, its roof carried out over two round-topped pumps"""
    house(m, 7, 6, y=-6, axis='y', win_=2, H=3.0, **{**RT, 'wall': 'whiteboard', 'pitch': .5}); roof(m, (-3.4, 3.4, -6, -.4), 3.0, 1.7, 'y', .3, .3, 'shingle'); m.face([(-3.4, -.45, 3.0), (3.4, -.45, 3.0), (0, -.45, 4.7)], (0, 1, 0), '#ece8dd', WD); [m.box(x - .13, x + .13, -.9, -.64, -.3, 3.0, '#ece8dd', WD) for x in (-3.1, 3.1)]
    for x in (-.8, .8): m.box(x - .24, x + .24, -2.3, -1.86, .12, 1.7, '#a82a22', IR); m.ball((x, -2.08, 1.98), .24, '#f2efe6', 1, n3(m, 10, 6, 4), 4, glow=.2)
    m.box(-1.5, 1.5, -2.6, -1.5, -.2, .12, '#a8a094', GR, skip='u')
@model('rt', 'chapel', 'centre', 8, 14, 13)
def _(m): church(m, 8, 14, 'whiteboard', 'shingle', tower='front', th=8.4, spire=3.6, sur='#ece8dd', dc='#5a3a26', pitch=.9, win_h=1.8)
@model('rt', 'mill', 'out', 13, 15, 9.5, role='shed')
def _(m): barn(m, 13, 15, 4.6, 'board', 'tin', pitch=.55)
@model('rt', 'watertower', 'out', 4.4, 4.4, 9, role='woodshed')
def _(m):
    """a redwood tank on its tall frame, a cone lid"""
    n = n3(m, 14, 9, 6); [m.bar((x * 1.7, -2.2 + y * 1.7, -.3), (x * 1.2, -2.2 + y * 1.2, 5), .12, '#6a4a34', 5, mat=WD) for x in (-1, 1) for y in (-1, 1)]; m.box(-1.6, 1.6, -3.8, -.6, 5, 5.2, '#6a4a34', WD); m.bar((0, -2.2, 5.2), (0, -2.2, 7.6), 1.5, '#8a5a40', n, 1.42, WD); m.l < 2 and [m.bar((0, -2.2, z), (0, -2.2, z + .07), 1.54, '#4a4640', n) for z in (5.6, 6.3, 7.1)]; m.bar((0, -2.2, 7.6), (0, -2.2, 8.7), 1.75, '#5a4a3c', n, .05, WD)
    m.l < 2 and [m.line([(a * 1.55, -2.2 + b * 1.55, 1.2), (c * 1.3, -2.2 + d * 1.3, 4.4)], .05, '#6a4a34', 4, mat=WD) for a, b, c, d in ((-1, 1, 1, 1), (1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1))]
exec(posts_gate('rt', '#6a4632', 'WD', 1.5, '#7a5236'))
@model('rt', 'rails', 'yard', 3, .5, 1.2, role='fence')
def _(m): [m.box(x - .1, x + .1, -.1, .1, -.4, 1.2, '#6a4a38', WD, skip='u') for x in (-1.4, 1.4)]; [m.bar((-1.55, .04 * (-1) ** i, z), (1.55, .04, z + m.r.uniform(-.04, .04)), .08, '#8a6248', n3(m, 6, 4, 4), mat=WD) for i, z in enumerate((.35, .7, 1.05))]
@model('rt', 'pickets', 'yard', 3, .2, 1.1, role='wall')
def _(m): N = n3(m, 20, 10, 1); [m.box(-1.5 + 3 * i / N + .03, -1.5 + 3 * (i + 1) / N - .03, 0, .03, .05, 1.05, '#e8e2d4', WD) for i in range(N)]; [m.box(-1.5, 1.5, -.05, 0, z, z + .08, '#e8e2d4', WD) for z in (.25, .8)]

if __name__ == '__main__':
    only = sys.argv[1:]; NOTE = 'tools/blender/homes/homes_new2.py'
    for k in KEYS:
        if not only or k in only: write(k, f'{INFO[k]["name"]}: {NOTE}')
    listed()

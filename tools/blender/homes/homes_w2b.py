"""Houses of Sri Lanka's hill country and of the Bay of Kotor. [new regions 2, 22 Dec 2026]
    python3 tools/blender/homes/homes_w2b.py [set …]      → models/homes/homes-<set>.json
From general knowledge of how these places are built, not from a survey."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
from homes_new import less, dark, posts_gate, gwin
from homes_new3 import n3, shift, stack, pots, fieldwall, bellcote, ends, ROOF as _R
for q in ('sl', 'mn'): SET.pop(q, None)
KEYS = ('sl', 'mn')
KIND['cal'] = (W_, IR, 1, None); KIND['chalk'] = ('#efe9da', IR, 0, None); KIND['redbrick'] = ('#a85a42', BR, 0, None); KIND['boka'] = ('#c3bdae', BL, 0, None); KIND['karst'] = ('#b2b0a8', BL, 0, None)
ROOF['ptin'] = (W_, ZN, 3, .09); ROOF['coppi'] = ('#b4694a', T.TI, 0, .13); ROOF['oldcoppi'] = ('#a0664a', T.TI, 0, .13); ROOF['slab'] = ('#a39d90', BL, 0, .16)

# ---------------------------------------------------------------------------------------------- Sri Lanka's hill country (Ramboda, Labookellie, Nuwara Eliya)
region('sl', 'teacountry', native=['nuwaraeliya'], walls=['#f2efe4', '#e4ecd8', '#f3dfc0', '#cfe0dc', '#f0cfc0', '#dfe4ee', '#f4e8a8', '#ece6da'],
       trims=[['#2f5a44', '#a8452f'], ['#7a2f26', '#8f8f8a'], ['#2f4f7a', '#a0522f'], ['#5a3a26', '#7f9088'], ['#e8e4d8', '#8a3a2e'], ['#3a6a5a', '#98a09c']], farm=['fm_huerta' if 0 else 'fm_te', 'fm_te'], wear=.3)
SL = dict(wall='cal', rk='ptin', ws='case', trim=W_, tp=2, door='board', dc=W_, base=.3, bk='#7a3a2e', sur='#d8d2c4', pitch=.42, out=.6, gab=.4, ww=1.1, wh=1.1, edge='#e8e2d4')
def porch_line(m, W, y, d, h, post=W_, every=2.8, rk='ptin', low=.85, wall=True):
    """a verandah along a front: its roof, square posts, a low wall between them"""
    slab(m, [(-W / 2 - .15, y + d + .25, h - .1), (W / 2 + .15, y + d + .25, h - .1), (W / 2 + .15, y, h + .5), (-W / 2 - .15, y, h + .5)], .07, *ROOF[rk][:3]); m.box(-W / 2, W / 2, y, y + d, -.8, .2, '#7a3a2e', GR, skip='u'); n = max(2, round(W / every))
    for i in range(n + 1): x = -W / 2 + .14 + (W - .28) * i / n; m.box(x - .1, x + .1, y + d - .22, y + d - .02, .2, h - .02, post, PL, skip='ud'); wall and i < n and i != n // 2 and m.box(x + .1, x + (W - .28) / n - .1, y + d - .18, y + d - .06, .2, low, post, PL, paint=1, skip='u')
reg('sl', 'house', 'house', 9, 7, floors=1, fh=3.0, win_=2, fn=lambda m: porch_line(m, 9, 0, 1.8, 2.5), Hm=5.0, _d=SL)
reg('sl', 'house2', 'house', 8, 8, floors=2, fh=2.9, win_=[2, 2], extras=('wbalcony',), Hm=8.2, _d={**SL, 'roof_': 'gable'}, dx=-2.2)
reg('sl', 'flat', 'house', 7.5, 8, floors=2, fh=3.0, win_=[1, 2], extras=('balcony',), Hm=6.9, _d={**SL, 'roof_': 'flat', 'par': .7}, dx=1.6)
reg('sl', 'small', 'house', 6.5, 6, floors=1, fh=2.8, win_=1, dx=-1.4, Hm=4.3, _d=SL)
@model('sl', 'lines', 'house', 25, 7.5, 4.8)
def _(m):
    """the estate workers' line: eight rooms under one long iron roof, a door and a window each, the doors in bright paint"""
    W = 24; B = (-W / 2, W / 2, -6.6, -1.6); N = 8; P = []
    for i in range(N): x = -W / 2 + 3 * i + 1.5; P += [O(x - .6, .22, .9, 2.0, d=.12, door=1), O(x + .65, 1.0, .8, .95, d=.12)]
    vol(m, B, 2.9, 'cal', {'f': P, 'b': [O(-W / 2 + 3 * i + 1.5, 1.2, .7, .7, d=.12) for i in range(N)]}, h=1.25, axis='x', out=.5, gab=.35, rk='ptin', base=.3, bk='#7a3a2e')
    with side(m, B, 'f'):
        for i, o in enumerate(P): (m.box(o.x0, o.x1, -.1, -.05, o.z, o.z1, ('#2f7a8a', '#3a7a4a', '#b8562f', '#2f5a9a', '#c8983a')[(i // 2) % 5], WD) if o.k.get('door') else win(m, o, W_, 0, 1, 2))
    porch_line(m, W, -1.6, 1.5, 2.35, W_, 3, low=.7, wall=False)
    if m.l == 0: [m.box(x, x + .5, -.25, -.2, 1.15, 1.8, c, WD) for x, c in ((-9.2, '#c8402f'), (-8.6, '#e8c84a'), (-8.0, '#3a7aa8'), (3.4, '#e8e4d8'), (4.0, '#c8568a'))]; m.line([(-10.4, -.22, 1.82), (-7.4, -.22, 1.82)], .015, '#4a4a44', 3); m.line([(1.6, -.22, 1.82), (4.6, -.22, 1.82)], .015, '#4a4a44', 3)
def timbered(m, x0, x1, y, z0, z1, peak, dx=.95, col='#3a2c22'):
    """black boards on a white gable: posts, rails and two braces, up to the roof's line"""
    if m.l == 2: [m.box(x - .08, x + .08, y, y + .03, z0, z1 + peak * (1 - abs(2 * (x - (x0 + x1) / 2) / (x1 - x0))) - .15, col, WD, skip='b') for x in [x0 + (x1 - x0) * i / 4 for i in range(1, 4)]]; return
    n = max(3, round((x1 - x0) / dx)); c = (x0 + x1) / 2; top = lambda x: z1 + peak * (1 - abs(2 * (x - c) / (x1 - x0))) - .12
    for i in range(n + 1): x = min(x1 - .08, max(x0 + .08, x0 + (x1 - x0) * i / n)); m.box(x - .075, x + .075, y, y + .05, z0, max(z0 + .1, top(x)), col, WD, skip='b')
    for z in (z0, z1): m.box(x0, x1, y, y + .06, z - .09, z + .09, col, WD, skip='b')
    [m.bar((c + s * .3, y + .03, z1 + .1), (c + s * (x1 - x0) * .3, y + .03, z0 + .15), .07, col, 4, mat=WD) for s in (-1, 1)]
TUD = {**SL, 'wall': 'chalk', 'rk': 'tile', 'ws': 'sash', 'tp': 0, 'trim': '#efe9dc', 'base': .7, 'bk': '#8a5a48', 'pitch': .8, 'out': .5, 'gab': .4, 'ww': 1.2, 'wh': 1.35, 'edge': '#3a2c22', 'dc': '#4a3424'}
def tudor(m, W, D, wings, n=5, fh=3.0):
    """a planter's house: brick below, white and black boards above, steep tiled gables to the front, tall chimneys"""
    house(m, W, D, y=-1.6, floors=2, fh=fh, win_=[n, n], ground='redbrick', **TUD)
    for x, w in wings:
        B = (x - w / 2, x + w / 2, -3.6, 0); S = [O(0, .95, w * .46, 1.5, d=.15), O(0, fh + .75, w * .42, 1.35, d=.15)]; vol(m, B, fh, 'redbrick', {'f': S[:1]}, base=0); vol(m, B, 2 * fh, 'chalk', {'f': S[1:]}, h=w * .52, axis='y', out=.4, gab=.45, rk='tile', base=0, z0=fh, edge='#3a2c22')
        with side(m, B, 'f'): timbered(m, -w / 2, w / 2, .01, fh, 2 * fh, w * .52); [(win(m, o, '#3a2c22', 0, 1, 3) if m.l < 2 else m.face([(o.x0, .07, o.z), (o.x1, .07, o.z), (o.x1, .07, o.z1), (o.x0, .07, o.z1)], (0, 1, 0), GLASS, IR, 0, 1)) for o in S]
    h = TUD['pitch'] * D / 2; [stack(m, s * (W / 2 - 1.3), -1.6 - D / 2, 2 * fh + h - 1.0, 2 * fh + h + 1.4, 1.1, .8, 'redbrick', 3) for s in (-1, 1)]
@model('sl', 'tudor', 'house', 14, 10.5, 12, 2, rare=.2)
def _(m): tudor(m, 13.4, 8.6, [(-3.6, 4.6)])
@model('sl', 'hotel', 'centre', 25, 12, 13, 2)
def _(m): tudor(m, 24, 10, [(-8.2, 5.2), (8.2, 5.2), (0, 4.2)], 8); m.box(-2.4, 2.4, 0, 2.6, 2.7, 2.95, '#3a2c22', WD); [m.box(x - .12, x + .12, 2.2, 2.45, -.2, 2.7, '#3a2c22', WD) for x in (-2.1, 2.1)]
@model('sl', 'bungalow', 'house', 17, 12, 6.6, rare=.12)
def _(m):
    """the bungalow: low and wide, a hipped roof of red tiles, a deep verandah on white pillars, a bay at one end"""
    K = {**SL, 'wall': 'cal', 'rk': 'tile', 'roof_': 'hip', 'ws': 'sash', 'tp': 2, 'pitch': .5, 'base': .5, 'out': .5, 'ww': 1.3, 'wh': 1.6}; house(m, 16, 9, y=-2.4, floors=1, fh=3.4, win_=4, dx=0, **K); n = n3(m, 8, 8, 4)
    slab(m, [(-8.4, .2, 2.75), (8.4, .2, 2.75), (8.0, -2.4, 3.4), (-8.0, -2.4, 3.4)], .1, *ROOF['tile'][:3]); m.box(-8.1, 8.1, -2.4, 0, -.8, .5, '#8a5a48', BR, skip='u'); [m.bar((x, -.25, .5), (x, -.25, 2.8), .15, W_, n3(m, 9, 6, 4), .12, PL, paint=1) for x in [-7.8 + 15.6 * i / n for i in range(n + 1)]]; m.box(-1.2, 1.2, 0, .8, -.6, .22, '#8a8478', GR, skip='u'); stack(m, 5, -7, 4.6, 7.0, 1.0, .8, 'redbrick', 2)
def shophouse(name, W, floors, cls, sign, bal=False, **kw):
    def f(m):
        K = {**SL, 'ws': 'case', 'pitch': .35, **kw}; house(m, W, 9, y=-1.4, floors=floors, fh=3.1, win_=[0] + [max(2, round(W / 2.6))] * (floors - 1), extras=('shop',), **K); slab(m, [(-W / 2, .35, 2.75), (W / 2, .35, 2.75), (W / 2, -1.4, 3.15), (-W / 2, -1.4, 3.15)], .06, *ROOF['ptin'][:3])
        m.box(-W / 2 + .1, W / 2 - .1, -1.38, -1.26, 3.2, 3.95, sign, WD); letters(m, -W / 2 + .7, W / 2 - .7, -1.255, 3.4, 3.75); m.box(-W / 2, W / 2, -1.4, .1, -.6, .12, '#9a9488', GR, skip='u')
        if m.l < 2: [m.box(-W / 2 + .3 + i * .62, -W / 2 + .8 + i * .62, -1.0, -.5, .12, .55 + .1 * (i % 2), c, WD) for i, c in enumerate(('#c8783a', '#7a9a3a', '#c84a2f', '#d8b83a')[:3 if W < 6 else 4])]; [m.ball((W / 2 - .5, -.6, 2.2 - .3 * i), .17, '#d8b83a', 1.4, 6, 3) for i in range(3 if m.l == 0 else 1)]
    return kit('sl', W, 9, 3.1 * floors + 2, floors, cls)(setname(f, f'sl_{name}'))
def setname(f, n): f.__name__ = n; return f
shophouse('shop', 9, 1, 'centre', '#b8322a'); shophouse('shop2', 8, 2, 'centre', '#2f5a9a', roof_='flat', par=.6); shophouse('row', 5.6, 2, 'row', '#2f7a4a', roof_='flat', par=.7); shophouse('row2', 5.6, 2, 'row', '#c8982a')
@model('sl', 'church', 'centre', 11, 20, 14)
def _(m): church(m, 9, 19, 'chalk', 'tile', tower='front', th=10.5, spire=0, sur='#d8d0c0', dc='#4a3424', pitch=.9, win_h=2.0)
@model('sl', 'store', 'out', 7, 5, 4, role='shed')
def _(m): vol(m, (-3.2, 3.2, -4.6, 0), 2.7, 'zinc', {'f': [O(-1, .02, 1.6, 2.1, d=.08, door=1)]}, h=.9, axis='x', rk='ptin', base=0); m.box(-1.8, -.2, -.05, .02, 0, 2.1, W_, WD, paint=2)
@model('sl', 'glass', 'out', 8, 6, 3.6, role='greenhouse')
def _(m):
    """a flower grower's tunnel: hoops under white sheet"""
    n = n3(m, 9, 6, 4); P = [(-2.7 + 5.4 * i / n) for i in range(n + 1)]; Q = [(p, 2.9 * math.sqrt(max(0, 1 - (p / 2.75) ** 2)) ** .8) for p in P]
    [m.face([(-3.8, a - 3, p), (3.8, a - 3, p), (3.8, b - 3, q), (-3.8, b - 3, q)], (0, a + b, abs(p + q)), '#dfe6e2', IR, gloss=.3) for (a, p), (b, q) in zip(Q, Q[1:])]; [m.face([(s * 3.8, a - 3, z) for a, z in Q], (s, 0, 0), '#cfd8d4', IR) for s in (-1, 1)]
@model('sl', 'hedge', 'yard', 3, 1, 1.4, role='fence')
def _(m):
    """a hedge clipped square"""
    m.box(-1.5, 1.5, -.36, .36, -.2, 1.15, '#3f5f2a', IR, skip='u'); G = ('#4c7030', '#5a803a', '#3f6028', '#68903f')
    m.leaves(150, lambda R: (R.uniform(-1.5, 1.5), .38, R.uniform(.05, 1.15)), G, .09, (0, 1, .2), .5); m.leaves(150, lambda R: (R.uniform(-1.5, 1.5), -.38, R.uniform(.05, 1.15)), G, .09, (0, -1, .2), .5); m.leaves(120, lambda R: (R.uniform(-1.5, 1.5), R.uniform(-.36, .36), 1.17), G, .09, (0, 0, 1), .5)
@model('sl', 'wall', 'yard', 3, .4, 1.2, role='wall')
def _(m): m.box(-1.5, 1.5, -.14, .14, -.4, .95, W_, PL, paint=1, skip='u'); m.box(-1.5, 1.5, -.19, .19, .95, 1.06, '#a8a296', GR); m.box(-1.5, -1.2, -.2, .2, -.4, 1.15, W_, PL, paint=1, skip='u')
exec(posts_gate('sl', '#e8e4d8', 'PL', 1.5, '#4a5a50'))

# ---------------------------------------------------------------------------------------------- the Bay of Kotor and the karst above it (Škaljari, Kotor, Njeguši)
region('mn', 'boka', native=['kotor', 'Montenegro'], walls=['#ece7da', '#ddd5c4', '#efeadf', '#e2d3b8', '#e9dfd2', '#d8d1c2'],
       trims=[['#2f5a40', '#a8623f'], ['#3a5a4a', '#a8623f'], ['#2f4f5f', '#a8623f'], ['#5a3a28', '#a8623f'], ['#4a6a50', '#a8623f']], farm=['fm_muro', 'fm_muro', 'fm_fascia', 'fm_corral'], wear=.3)
MN = dict(wall='boka', rk='coppi', ws='plainsh', trim=W_, tp=2, door='board', dc=W_, base=0, sur='#ddd2b8', pitch=.48, out=.25, gab=.1, ww=.95, wh=1.35, wd=.3, edge='#b8a888')
NJ = {**MN, 'wall': 'karst', 'rk': 'oldcoppi', 'sur': '#cfc8b8', 'ws': 'deep', 'trim': '#6a5644', 'dc': '#5a4030', 'ww': .75, 'wh': .95, 'pitch': .6, 'out': .15}
reg('mn', 'bay', 'house', 10, 8, floors=2, fh=2.9, win_=[2, 3], Hm=8.2, _d=MN); reg('mn', 'captain', 'house', 12, 9, floors=3, fh=3.0, win_=[4, 5, 5], extras=('balcony',), roof_='hip', Hm=11, _d=MN, rare=.12)
reg('mn', 'plaster', 'house', 11, 9, floors=2, fh=2.9, win_=[3, 3], extras=('balcony',), roof_='hip', Hm=8.2, _d={**MN, 'wall': 'plaster', 'wd': .15}); reg('mn', 'modern', 'house', 9, 9, floors=3, fh=2.9, win_=[1, 2, 2], extras=('balcony',), dx=-2.6, Hm=10.8, _d={**MN, 'wall': 'plaster', 'wd': .15})
reg('mn', 'tall', 'row', 6, 9, floors=3, fh=3.0, win_=[1, 2, 2], dx=-1.4, Hm=11, _d=MN); reg('mn', 'tall4', 'row', 7, 10, floors=4, fh=3.0, win_=[2, 2, 2, 2], extras=('balcony',), Hm=14.2, _d=MN); reg('mn', 'pink', 'row', 6.4, 9, floors=3, fh=3.0, win_=[1, 2, 2], dx=1.5, Hm=11, _d={**MN, 'wall': 'plaster', 'wd': .2})
@model('mn', 'palace', 'centre', 17, 12, 14, 3)
def _(m):
    """a captain's palace: three floors of cut stone, a long balcony on consoles, a lantern storey on the roof"""
    house(m, 16, 11, floors=3, fh=3.4, win_=[4, 5, 5], extras=('band',), roof_='hip', door='arch', dw=1.5, **{**less(MN, 'door'), 'wh': 1.7, 'ww': 1.05}); m.box(-3.6, 3.6, 0, 1.0, 3.32, 3.5, '#ddd2b8', GR); n = n3(m, 16, 8, 0); [m.bar((-3.45 + 6.9 * i / n, .88, 3.5), (-3.45 + 6.9 * i / n, .88, 4.35), .06, '#ddd2b8', n3(m, 6, 4, 3), mat=GR) for i in range(n + 1)] if n else m.box(-3.6, 3.6, .84, .9, 3.5, 4.35, '#cfc4aa', GR); m.box(-3.6, 3.6, .78, .98, 4.35, 4.47, '#ddd2b8', GR); [m.box(x - .14, x + .14, 0, .8, 2.95, 3.32, '#cfc4aa', GR) for x in (-3, -1.4, 1.4, 3)]
    B = (-2.2, 2.2, -7.6, -3.6); S = [O(0, 11.6, 1.6, 1.1, d=.15)]; vol(m, B, 13.0, 'boka', {'f': S, 'b': S}, h=.9, axis='x', rk='coppi', base=0, z0=10.6, out=.2, gab=.1)
    [(lambda o: m.face([(o.x0, .01, o.z), (o.x1, .01, o.z), (o.x1, .01, o.z1), (o.x0, .01, o.z1)], (0, 1, 0), GLASS, IR, 0, 1))(S[0]) for k in 'f' for _ in [0]] if 0 else None
def low(name, W, D, H, win_, cls='house', floors=1, **kw): reg('mn', name, cls, W, D, floors=floors, win_=win_, H=H, Hm=H + .3 * D + .9, fn=lambda m: chimney(m, W / 2 - 1.2, -D / 2, H + .2 * D, H + .3 * D + .9, 'stone', .32), _d={**NJ, **kw})
low('njegos', 10, 6.5, 3.2, 2); low('njegos2', 11, 7, 5.6, [2, 3], floors=2, fh=2.8); low('hut', 7, 5.5, 2.8, 1, dx=-1.4)
@model('mn', 'stairhouse', 'house', 10, 8.5, 8, 2)
def _(m):
    """a karst house: beasts and barrels below behind a round arch, stone steps up to the door above"""
    house(m, 9.5, 7, y=-1.5, floors=2, fh=2.7, win_=[0, 3], dx=-2.6, dw=1.7, door='arch', **less(NJ, 'door')); n = n3(m, 10, 6, 3); [m.box(4.6 - 3.2 * (i + 1) / n, 4.6 - 3.2 * i / n, -1.5, -.25, -.4, 2.7 * (i + 1) / n, '#aaa496', BL, skip='u') for i in range(n)]; m.box(.2, 1.4, -1.5, -.25, -.4, 2.7, '#aaa496', BL, skip='u'); m.box(.3, 1.2, -1.5, -1.42, 2.7, 4.7, '#5a4030', WD)
@model('mn', 'smokehouse', 'out', 8, 6, 5.6, role='shed')
def _(m):
    """the smokehouse: thick walls, slits for the smoke under the eaves and in the gable, a low door, smoke-black timber"""
    B = (-3.8, 3.8, -5.6, 0); d = O(-1.2, .02, 1.1, 1.9, d=.4, door=1); S = [O(x, 2.5, .22, .7, d=.35) for x in (.6, 1.5, 2.4)]; G = [O(x, 3.4, .22, .6, d=.35) for x in (-.7, 0, .7)]; vol(m, B, 3.4, 'karst', {'f': [d] + S, 'b': [O(x, 2.5, .22, .7, d=.35) for x in (-2, -1, 0, 1, 2)], 'l': G, 'r': G}, h=1.8, axis='x', out=.15, gab=.05, rk='slab', base=0, edge='#8f897c')
    for k, L in (('f', [d] + S), ('l', G), ('r', G)):
        with side(m, B, k): [m.face([(o.x0, -.32, o.z), (o.x1, -.32, o.z), (o.x1, -.32, o.z1), (o.x0, -.32, o.z1)], (0, 1, 0), '#3a2c22' if o is d else '#1a1816', WD) for o in L]
    m.l < 2 and [m.box(-3.1 + i * .42, -2.8 + i * .42, .06, .5, 0, .9, '#8a6a4a', WD) for i in range(3)]
@model('mn', 'barn', 'out', 9, 6.5, 5.4, role='shed')
def _(m): B = (-4.3, 4.3, -6, 0); d = O(0, .02, 2.2, 2.4, 1.1, d=.4, door=1); vol(m, B, 3.0, 'karst', {'f': [d, O(3, 1.6, .5, .6, d=.35)]}, h=1.9, axis='x', out=.15, gab=.05, rk='oldcoppi', base=0, edge='#8f897c'); T.surround(m, d, 0, .25, .05, '#cfc8b8', sill=False); m.face([(-1.1, -.36, 0), (1.1, -.36, 0), (1.1, -.36, 2.4), (-1.1, -.36, 2.4)], (0, 1, 0), '#5a4030', WD)
@model('mn', 'crkva', 'centre', 7.4, 13, 9)
def _(m): church(m, 6.6, 12, 'karst', 'slab', tower='none', sur='#d8d2c4', dc='#5a4030', pitch=.7, win_h=1.3); bellcote(m, 0, 7.4, '#b9b3a4', 1.9, 1.9)
@model('mn', 'tavern', 'centre', 12, 11, 7.4, 2)
def _(m):
    """the inn: stone, a vine on its frame in front with tables under it"""
    house(m, 11, 7, y=-3.6, floors=2, fh=2.8, win_=[2, 4], **{**MN, 'wall': 'karst', 'rk': 'oldcoppi'}); [m.box(x - .07, x + .07, y - .07, y + .07, -.3, 2.6, '#6a5040', WD, skip='u') for x in (-5, -1.7, 1.7, 5) for y in (-.3,)]; [m.box(-5.3, 5.3, y - .05, y + .05, 2.6, 2.72, '#6a5040', WD) for y in (-3.4, -1.9, -.3)]; [m.box(x - .04, x + .04, -3.6, 0, 2.72, 2.8, '#6a5040', WD) for x in [-5 + i for i in range(11)]] if m.l < 2 else None
    m.leaves(420, lambda R: (R.uniform(-5.2, 5.2), R.uniform(-3.5, 0), 2.85 + abs(R.gauss(0, .12))), ('#5a7a32', '#6a8a3a', '#4c6a2a'), .2, (0, 0, 1), .5); m.l == 2 and m.face([(-5.2, -3.5, 2.84), (5.2, -3.5, 2.84), (5.2, 0, 2.84), (-5.2, 0, 2.84)], Z, '#5a7a32', IR)
    m.l < 2 and [(m.box(x - .7, x + .7, -2.1, -1.3, .7, .76, '#8a6a4a', WD), [m.box(x + s * .55 - .04, x + s * .55 + .04, -1.75, -1.65, 0, .7, '#5a4030', WD) for s in (-1, 1)], [m.box(x - .7, x + .7, y, y + .3, .42, .47, '#8a6a4a', WD) for y in (-2.6, -1.0)]) for x in (-3.4, 0, 3.4)]
@model('mn', 'zid', 'yard', 3, .7, 1.2, role='wall')
def _(m): fieldwall(m, ('#c4bfb2', '#b4aea0', '#a8a294', '#cfcabd'), 1.0, .6, False)
@model('mn', 'zid2', 'yard', 3, .6, 1.0, role='fence')
def _(m): fieldwall(m, ('#c4bfb2', '#b4aea0', '#a8a294', '#cfcabd'), .85, .5, False)
exec(posts_gate('mn', '#c4bfb2', 'BL', 1.3, '#6a5040'))

if __name__ == '__main__':
    only = sys.argv[1:]
    for k in KEYS:
        if not only or k in only: write(k, f'{INFO[k]["name"]}: tools/blender/homes/homes_w2b.py')
    listed()

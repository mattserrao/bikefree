"""Africa, Asia, Oceania and the United States. [building sets, 20 Dec 2026]
    python3 tools/blender/homes/homes_world.py [set …]      → models/homes/homes-<set>.json
From general knowledge of how these places are built, not from a survey."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
TILE, TIN = '#a5694a', '#9a9f9e'

# ---------------------------------------------------------------------------------------------- the Cape: coast and winelands (Chapman's Peak, Cape Point, Franschhoek)
region('cw', 'cape', native=['chapmans', 'capepoint', 'franschhoek'], walls=['#f6f3ea', '#f4f0e6', '#f2ede2', '#e8e0d0', '#efe6d4'], trims=[['#2e4a3a', '#7a6a50'], ['#3a3a3a', TIN], ['#f2eee4', '#5a5e62']], farm=['fm_vigna', 'fm_ulivi', 'fm_muro', 'fm_staccionata'], wear=.15)
def gable(m, W=4.6, H=3.7, h=3.0, y=.06):
    from town_cape import gable as g; g(m, 0, W, H, h, y)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'town'))
CW = dict(wall='white', rk='thatch', ws='sash', trim='#f2eee4', tp=2, door='panel', dc=W_, base=.4, bk='#8f857a', pitch=.9, out=.45)
reg('cw', 'opstal', 'house', 15, 8, win_=4, extras=('stoep',), chim=((-7, -4), (7, -4)), fn=lambda m: gable(m, 4.6, 2.9, 3.1), _d=CW)
reg('cw', 'woning', 'house', 11, 8, win_=2, extras=('stoep',), chim=((-5, -4),), fn=lambda m: gable(m, 3.6, 2.9, 2.6), _d=CW)
reg('cw', 'villa', 'house', 14, 11, floors=2, fh=3.2, roof_='flat', win_=[3, 3], ww=2.0, wh=2.0, ws='frame', sur='#f2eee4', par=.3, wall='white', door='panel', dc='#3a3a3a', base=.3, fn=lambda m: slab(m, [(-7.5, 1.5, 3.25), (7.5, 1.5, 3.25), (7.5, -2, 3.3), (-7.5, -2, 3.3)], .1, '#e8e4dc', GR, 0))
reg('cw', 'vissershuis', 'row', 7, 9, win_=2, rk='tin', pitch=.5, extras=('lace',), wall='white', ws='sash', trim='#f2eee4', tp=2, door='panel', dc=W_, base=.3)
reg('cw', 'kelder', 'out', 16, 10, win_=0, side_win=2, back_win=0, dw=2.6, door='arch', role='shed', fn=lambda m: gable(m, 5.0, 2.9, 3.2), _d={**CW, 'pitch': .8})
reg('cw', 'padstal', 'centre', 10, 8, win_=0, extras=('shop', 'veranda'), rk='tin', pitch=.3, wall='white', ws='sash', trim='#f2eee4', tp=2, door='panel', dc=W_, base=.3)
@model('cw', 'kerk', 'centre', 11, 22, 26)
def _(m): church(m, 11, 22, 'lime', 'slate', tower='front', th=16, spire=8, sur='#e8e2d4', dc='#3a3a3a', pitch=.8)
@model('cw', 'werf', 'yard', 4, .5, 1.6, role='wall')
def _(m): m.box(-2, 2, -.2, .2, -.4, 1.2, '#f6f3ea', PL, skip='u'); m.box(-2.05, 2.05, -.25, .25, 1.2, 1.32, '#f2eee4', PL); m.l < 2 and [m.ball((x, 0, 1.45), .15, '#f6f3ea', 1, 7, 3, mat=PL) for x in (-2, 2)]

# ---------------------------------------------------------------------------------------------- the Karoo (the Swartberg, Prince Albert)
region('kr', 'karoo', native=['swartberg'], walls=['#f2ede2', '#e8dcc4', '#efe6d4', '#d8c8a8'], trims=[['#2e4a3a', TIN], ['#6a2a20', '#8a3a2e'], ['#3a4a5a', TIN]], farm=['fm_mulino', 'fm_corral', 'fm_muro', 'fm_staccionata'], wear=.3, under={'color': '#b8a688', 'surface': 8})
reg('kr', 'platdak', 'house', 10, 8, roof_='mono', mono=.3, win_=2, wall='white', ws='sash', trim='#f2eee4', tp=2, door='panel', dc=W_, base=.4, extras=('stoep',), out=.2)
reg('kr', 'stoep', 'house', 11, 9, win_=2, rk='tin', pitch=.4, extras=('lace',), wall='white', ws='sash', trim='#f2eee4', tp=2, door='panel', dc=W_, base=.4, chim=((-4.5, -4.5),))
reg('kr', 'opstal', 'house', 14, 9, win_=3, rk='tin', hip=3, pitch=.5, extras=('veranda',), wall='white', ws='sash', trim='#f2eee4', tp=2, door='panel', dc=W_, base=.4, chim=((-5, -4.5), (5, -4.5)))
reg('kr', 'skeerhok', 'out', 16, 9, wall='iron', rk='tin', win_=0, side_win=2, back_win=0, dw=3.0, pitch=.3, door='board', base=.3, role='shed')
reg('kr', 'winkel', 'centre', 11, 10, win_=0, extras=('shop', 'lace'), rk='tin', pitch=.3, wall='white', ws='sash', trim='#f2eee4', tp=2, door='panel', dc=W_, base=.4)
@model('kr', 'kerk', 'centre', 12, 24, 28)
def _(m): church(m, 12, 24, 'lime', 'slate', tower='front', th=18, spire=9, sur='#e8e2d4', dc='#3a3a3a', pitch=.8)

# ---------------------------------------------------------------------------------------------- the High Atlas (the Tichka, the Dadès)
region('ht', 'atlas', native=['tichka', 'dades'], walls=['#b88a64', '#c8986e', '#a87a58', '#c4a07a', '#9a7050'], trims=[['#2f5a8a', '#8a6a4a'], ['#3a6a4a', '#8a6a4a'], ['#6a4a30', '#8a6a4a']], farm=['fm_fascia', 'fm_mais', 'fm_tuna', 'fm_ulivi'], wear=.7, under={'color': '#a07a58', 'surface': 8})
HT = dict(wall='mud', roof_='flat', ws='grille', trim='#5a3a26', tp=2, door='board', dc=W_, base=.3, bk='#9a8a74', par=.5, ww=.6, wh=.8, wd=.35)
def merlons(W, D, H):
    def f(m):
        if m.l == 2: return
        for k in 'fblr':
            w = W if k in 'fb' else D
            with side(m, (-W / 2, W / 2, -D, 0), k): [m.box(x - .2, x + .2, -.22, 0, H + .5, H + 1.0, W_, PL, paint=1) for x in [-w / 2 + .3 + i * (w - .6) / max(1, round(w / 1.2)) for i in range(round(w / 1.2) + 1)]]
    return f
reg('ht', 'tigmmi', 'house', 10, 9, floors=2, fh=3.0, win_=[1, 2], fn=merlons(10, 9, 6.0), _d=HT)
reg('ht', 'dar', 'house', 8, 8, win_=1, _d=HT)
@model('ht', 'tighremt', 'house', 9, 9, 13, 3)
def _(m):
    """a fortified house: four towers at its corners, tapering, patterns cut at the top"""
    house(m, 9, 9, floors=3, fh=3.1, win_=[0, 1, 2], **HT)
    for x, y in ((-4.5, 0), (4.5, 0), (-4.5, -9), (4.5, -9)):
        B = (x - 1.2, x + 1.2, y - 1.2, y + 1.2); vol(m, B, 11.6, 'mud', {}, base=0); flat(m, B, 11.6, .6, kind='mud')
        m.l < 2 and [m.face([(x - .8 + .4 * i, y + 1.21, 10.2), (x - .6 + .4 * i, y + 1.21, 10.6), (x - .4 + .4 * i, y + 1.21, 10.2)], (0, 1, 0), '#5a3a26') for i in range(4)]
reg('ht', 'ighrem', 'out', 8, 7, win_=0, side_win=0, back_win=0, role='shed', _d=HT)
reg('ht', 'hanout', 'centre', 8, 7, win_=0, extras=('shop',), _d={**HT, 'wall': 'plaster'})
@model('ht', 'jamaa', 'centre', 12, 14, 15)
def _(m):
    """a village mosque: plastered, its square minaret"""
    house(m, 12, 14, win_=2, H=4.5, **{**HT, 'wall': 'plaster'}); B = (3, 6, -3, 0); vol(m, B, 13, 'plaster', {'f': [O(0, 10.5, .6, 1.0, .3, d=.3)], 'l': [O(0, 10.5, .6, 1.0, .3, d=.3)]}, base=0); flat(m, B, 13, .7)
    m.box(3.8, 5.2, -2.2, -.8, 13.7, 15.0, '#e8e0d0', PL); m.ball((4.5, -1.5, 15.1), .3, '#c9a040', 1, 6, 3, gloss=.5)

# ---------------------------------------------------------------------------------------------- the Sahara's edge (Merzouga)
region('sh', 'sahara', native=['merzouga'], walls=['#c8885a', '#b8784e', '#d0946a', '#c07a50'], trims=[['#2f5a8a', '#8a6a4a'], ['#6a3a20', '#8a6a4a']], farm=['fm_palmeral', 'fm_mais', 'fm_muro'], wear=.8, under={'color': '#a8704a', 'surface': 8})
SH = dict(wall='mud', roof_='flat', ws='grille', trim='#5a3a26', tp=2, door='arch', dc=W_, base=.2, bk='#a8704a', par=.6, ww=.6, wh=.8, wd=.4, sur='#b8784e')
reg('sh', 'ksar', 'house', 9, 9, floors=2, fh=3.0, win_=[0, 2], fn=merlons(9, 9, 6.0), _d=SH)
reg('sh', 'dar', 'house', 8, 8, win_=1, _d=SH)
reg('sh', 'auberge', 'centre', 16, 12, floors=2, fh=3.2, win_=[3, 4], fn=merlons(16, 12, 6.4), _d=SH)
reg('sh', 'hanout', 'centre', 7, 7, win_=0, extras=('shop', 'awning'), _d=SH)
reg('sh', 'zriba', 'out', 6, 5, win_=0, side_win=0, back_win=0, role='shed', rk='thatch', roof_='gable', pitch=.4, _d={k: v for k, v in SH.items() if k != 'roof_'})
@model('sh', 'saguia', 'yard', 4, .8, 2.4, role='wall')
def _(m): m.box(-2, 2, -.3, .3, -.4, 2.2, '#c07a50', PL, skip='u'); m.l < 2 and [m.leaves(40, lambda R: (R.uniform(-2, 2), R.uniform(-.3, .3), 2.25), ('#8a7a4a', '#6a5a3a'), .2, (0, 0, 1), .5)]

# ---------------------------------------------------------------------------------------------- Japanese villages and suburbs (Fuji, the Shimanami)
region('jv', 'japan', native=['fuji', 'shimanami'], walls=['#e8e4dc', '#d8d0c0', '#c8c0b0', '#f0ece4', '#b8b4ac', '#e0d8c8'], trims=[['#3a3a38', '#5a5e62'], ['#6a4a30', '#3f4a5a'], ['#e8e4dc', '#4a6a8a']], farm=['fm_risaia', 'fm_te', 'fm_bambu', 'fm_staccionata'], wear=.1)
JV = dict(wall='paintboard', rk='kawara', ws='frame', sur='#e8e4dc', trim='#3a3a38', door='panel', dc='#5a5a58', base=.5, bk='#8f8a80', pitch=.45, out=.6)
def ac(m, W, y=0):
    if m.l: return
    with side(m, (-W / 2, W / 2, -10, 0), 'r'): m.box(-1, -.3, 0, .3, .2, .8, '#e8e8e2', IR); m.bar((-.65, .31, .5), (-.65, .32, .5), .2, '#9a9a94', 10)
reg('jv', 'jutaku', 'house', 9, 8, floors=2, fh=2.8, win_=[2, 2], extras=('balcony',), fn=lambda m: ac(m, 9), _d=JV)
reg('jv', 'heya', 'house', 8, 9, floors=2, fh=2.8, win_=[1, 2], roof_='mono', mono=1.0, fn=lambda m: ac(m, 8), _d={**JV, 'rk': 'tin', 'wall': 'plaster'})
reg('jv', 'noka', 'house', 13, 10, floors=2, fh=3.0, ground='plaster', wall='timber', win_=[3, 3], hip=3.5, pitch=.5, extras=('porch',), _d={k: v for k, v in JV.items() if k not in ('wall',)})
reg('jv', 'minka', 'house', 12, 9, win_=3, rk='thatch', pitch=1.1, hip=2.5, out=.8, wall='timber', ws='frame', sur='#e8e4dc', trim='#3a3a38', door='panel', dc='#5a4a3a', base=.5, bk='#8f8a80')
reg('jv', 'kura', 'out', 6, 6, floors=2, fh=2.7, wall='lime', rk='kawara', win_=[0, 1], side_win=0, back_win=0, ws='deep', trim='#2a2a28', door='board', dc='#2a2a28', pitch=.55, base=.8, bk='#3a3a38', role='shed')
reg('jv', 'konbini', 'centre', 14, 12, roof_='flat', win_=0, extras=('shop',), wall='plaster', ws='frame', sur='#e8e8e2', door='panel', dc='#8a8a86', par=.8, base=.2, fn=lambda m: m.box(-7, 7, -.02, .08, 3.2, 3.9, '#2e8a5a', IR, glow=.2, skip='b'))
@model('jv', 'jinja', 'centre', 8, 10, 7)
def _(m):
    """a village shrine: the hall on its stone base, the gate before it"""
    m.box(-3, 3, -9, -3, -.4, .6, '#9a9488', GR, skip='u'); house(m, 5, 5, y=-3.5, win_=0, side_win=0, back_win=0, door='board', dc='#7a2a20', wall='timber', rk='kawara', pitch=.7, out=1.0, base=.6, bk='#9a9488', ws='frame', H=3.0)
    for x in (-1.5, 1.5): m.bar((x, 0, -.3), (x, 0, 4.0), .14, '#c0392b', 10 if m.l == 0 else 6)
    m.box(-2.3, 2.3, -.18, .18, 4.0, 4.3, '#2a2a28', WD); m.box(-1.9, 1.9, -.12, .12, 3.3, 3.5, '#c0392b', WD); m.face([(-2.6, -.2, 4.3), (2.6, -.2, 4.3), (2.6, .2, 4.3), (-2.6, .2, 4.3)], Z, '#2a2a28')
@model('jv', 'hei', 'yard', 3, .3, 1.5, role='fence')
def _(m): m.box(-1.5, 1.5, -.1, .1, -.3, .5, '#8f8a80', BL); [m.bar((x, 0, .5), (x, 0, 1.5), .03, '#9a9a52', 4) for x in [-1.45 + .1 * i for i in range(30)]] if m.l < 2 else m.box(-1.5, 1.5, -.05, .05, .5, 1.5, '#9a9a52', IR); m.box(-1.5, 1.5, -.06, .06, 1.1, 1.15, '#6a5a3a', WD)

# ---------------------------------------------------------------------------------------------- Taiwan's mountains (Taroko, Wuling)
region('tw', 'taiwan', native=['wuling', 'taiwan'], walls=['#e8e4dc', '#d8d4cc', '#c8c4bc', '#e0d8c8', '#b8c8d0', '#d8c8a8'], trims=[['#3a3a38', '#5a7a9a'], ['#6a6a66', '#9a9f9e'], ['#2a4a6a', '#5a7a9a']], farm=['fm_te', 'fm_bambu', 'fm_fascia', 'fm_meli'], wear=.3, under={'color': '#9a9690', 'surface': 2})
TW = dict(wall='plaster', roof_='flat', ws='grille', sur='#e8e4dc', trim='#5a5a58', door='panel', dc='#6a6a66', base=.2, par=.9)
def topper(W, H, D=12):
    def f(m):
        B = (-W / 2 + .3, W / 2 - .3, -D + .3, -1.5); vol(m, B, H + 2.6, 'iron', {}, base=0, z0=H); slab(m, [(B[0] - .2, B[3] + .2, H + 2.6), (B[1] + .2, B[3] + .2, H + 2.6), (B[1] + .2, B[2] - .2, H + 3.2), (B[0] - .2, B[2] - .2, H + 3.2)], .06, W_, ZN, 3)
        m.bar((W / 2 - 1, -D + 1, H + .05), (W / 2 - 1, -D + 1, H + 1.6), .6, '#c8c8c0', 10 if m.l == 0 else 6, gloss=.4)
    return f
reg('tw', 'toutian', 'row', 6, 14, floors=3, fh=3.2, win_=[0, 2, 2], extras=('shop', 'balcony'), fn=topper(6, 9.6, 14), _d=TW)
reg('tw', 'loufang', 'house', 9, 11, floors=3, fh=3.0, win_=[2, 2, 2], extras=('balcony',), fn=topper(9, 9.0, 11), _d=TW)
@model('tw', 'sanheyuan', 'house', 22, 18, 7, ell=1)
def _(m):
    """the courtyard house: red brick, a curved-ridge tile roof, two wings forward"""
    K = dict(wall='brick', rk='tile', rc='#9a4a32', ws='frame', sur='#c8b8a0', door='panel', dc='#7a2a20', base=.5, bk='#8f8a80', pitch=.4, out=.6)
    house(m, 14, 7, y=-11, win_=4, **K)
    for x in (-8.5, 8.5): B = (x - 2.5, x + 2.5, -18, -4); vol(m, B, 3.2, 'brick', {'f': [O(0, .2, 1, 2.1, d=.15, door=1)], 'l' if x > 0 else 'r': openings(14, 3, 1.0, 1.0, 1.3, .15)}, h=1.0, axis='y', out=.6, gab=.3, rk='tile', rc='#9a4a32', base=.5, bk='#8f8a80')
    m.face([(-6, -11, .05), (6, -11, .05), (6, -4, .05), (-6, -4, .05)], Z, '#a59a8a', GR)
reg('tw', 'dian', 'centre', 7, 12, floors=2, fh=3.4, win_=[0, 2], extras=('shop', 'awning'), fn=topper(7, 6.8, 12), _d=TW)
@model('tw', 'miao', 'centre', 12, 14, 9)
def _(m):
    """a temple: red columns, a roof with swept-up ends and figures on its ridge"""
    K = dict(wall='plaster', rk='tile', rc='#c8902a', ws='frame', sur='#c0392b', door='panel', dc='#c0392b', base=.8, bk='#8f8a80', pitch=.35, out=1.2, gab=.9); house(m, 12, 10, y=-3, win_=2, H=4.5, extras=(), **K)
    for x in (-5, -1.8, 1.8, 5): m.bar((x, -.3, .8), (x, -.3, 4.6), .2, '#c0392b', 10 if m.l == 0 else 6)
    slab(m, [(-6.8, .6, 4.4), (6.8, .6, 4.4), (6.8, -3, 5.4), (-6.8, -3, 5.4)], .12, '#c8902a', T.TI, 0); m.box(-6, 6, -9, -7.4, 7.3, 7.7, '#c0392b', PL)
    if m.l < 2:
        for s in (-1, 1): m.line([(s * 6, -8.2, 7.6), (s * 7.2, -8.2, 8.0), (s * 7.7, -8.2, 8.8)], .12, '#c0392b', 5); m.ball((s * 2, -8.2, 8.0), .3, '#2e8a5a', 1.4, 6, 3); m.ball((0, -8.2, 8.1), .4, '#e0b020', 1, 8, 4, gloss=.4)
    m.box(-1, 1, -.2, 1.5, -.4, .8, '#8f8a80', GR, skip='u'); m.bar((0, 2.5, 0), (0, 2.5, 1.0), .5, '#a8a090', 8)
reg('tw', 'gongliao', 'out', 7, 6, wall='iron', rk='tin', roof_='mono', mono=.5, win_=0, side_win=1, back_win=0, dw=3, door='board', base=.2, role='garage')

# ---------------------------------------------------------------------------------------------- New Zealand's South Island (Queenstown, the Crown Range, Aoraki, Milford)
region('sz', 'southisland', native=['newzealand'], walls=['#f2efe6', '#e8e4d8', '#d8dcd4', '#c8d4d8', '#e8dcc4', '#b8c0b0', '#d8c8a8'], trims=[['#f2efe6', '#8a3a2e'], ['#f2efe6', '#3f5a4a'], ['#2a2a28', '#4a4e52'], ['#f2efe6', '#9a9f9e']], farm=['fm_rotoballe', 'fm_staccionata', 'fm_corral', 'fm_vigna', 'fm_silo'], wear=.1)
SZ = dict(wall='paintboard', rk='tin', ws='sash', trim='#f2efe6', tp=0, door='panel', dc=W_, base=.5, bk='#8f8a80', pitch=.55, out=.45, corner='#f2efe6')
reg('sz', 'villa', 'house', 12, 11, win_=2, hip=3, extras=('veranda',), chim=((-3, -5.5), (3, -5.5)), _d=SZ)
reg('sz', 'bach', 'house', 8, 7, win_=2, roof_='mono', mono=.7, extras=('porch',), _d={**SZ, 'pitch': .3})
reg('sz', 'schist', 'house', 9, 7, win_=2, wall='rubble', chim=((-4.2, -3.5),), _d={k: v for k, v in SZ.items() if k not in ('wall', 'corner')})
reg('sz', 'bungalow', 'house', 12, 10, win_=3, extras=('porch',), axis='y', _d={**SZ, 'wall': 'brick', 'rk': 'tile', 'corner': None, 'pitch': .45})
reg('sz', 'lodge', 'centre', 16, 12, floors=2, fh=3.0, win_=[4, 5], extras=('wbalcony',), axis='y', _d={**SZ, 'wall': 'timber', 'ws': 'frame', 'sur': '#5a4433', 'pitch': .7, 'out': .9})
reg('sz', 'woolshed', 'out', 16, 10, wall='iron', rk='tin', win_=0, side_win=2, back_win=0, dw=3, pitch=.45, door='board', base=.3, role='shed')
reg('sz', 'store', 'centre', 10, 12, win_=0, extras=('shop', 'veranda'), _d=SZ)
@model('sz', 'church', 'centre', 8, 16, 18)
def _(m): church(m, 8, 16, ('#f2efe6', IR, 0, .2), 'tin', tower='front', th=10, spire=5, sur='#f2efe6', dc='#8a3a2e', pitch=.9, arch=False, rc='#8a3a2e')

# ---------------------------------------------------------------------------------------------- outback Australia (Silverton, Broken Hill)
region('ob', 'outback', native=['silverton'], walls=['#c0745a', '#b8a080', '#d8c8a8', '#a86a50', '#c8b8a0'], trims=[['#f2efe6', TIN], ['#2e4a3a', '#8a3a2e'], ['#7a2a20', TIN]], farm=['fm_mulino', 'fm_corral', 'fm_staccionata'], wear=.6, under={'color': '#a86a50', 'surface': 2})
OB = dict(wall='rubble', rk='tin', ws='sash', trim='#f2efe6', tp=2, door='panel', dc=W_, base=.3, bk='#8a6a50', pitch=.4, out=.4)
reg('ob', 'stone', 'house', 11, 9, win_=2, hip=3, extras=('veranda',), chim=((-3, -4.5),), _d=OB)
reg('ob', 'iron', 'house', 9, 8, win_=2, extras=('veranda',), wall='iron', chim=((3, -4),), _d={k: v for k, v in OB.items() if k != 'wall'})
reg('ob', 'miner', 'house', 7, 7, win_=1, extras=('porch',), wall='zinc', _d={k: v for k, v in OB.items() if k != 'wall'})
reg('ob', 'pub', 'centre', 16, 12, floors=2, fh=3.4, win_=[3, 4], extras=('lace', 'band'), hip=4, _d=OB)
reg('ob', 'shed', 'out', 9, 7, wall='iron', rk='tin', win_=0, side_win=1, back_win=0, dw=3.2, pitch=.3, door='board', base=.2, role='garage')
@model('ob', 'tank', 'yard', 3.4, 3.4, 4.2, role='bottles')
def _(m): n = 18 if m.l == 0 else 8; m.bar((0, -1.7, 0), (0, -1.7, 2.8), 1.6, '#c9ccc8', n, mat=ZN); m.bar((0, -1.7, 2.8), (0, -1.7, 3.3), 1.65, '#b8bcb8', n, .2, ZN); m.box(-1.8, 1.8, -3.5, .1, -.4, .1, '#8a7a66', GR, skip='u')
@model('ob', 'church', 'centre', 8, 15, 11)
def _(m): church(m, 8, 15, 'rubble', 'tin', tower='bell', sur='#c8b8a0', dc='#6a4a30', pitch=.6)

# ---------------------------------------------------------------------------------------------- Victoria: coast and high country (the Twelve Apostles, Falls Creek)
region('vi', 'victoria', native=['apostles', 'falls'], walls=['#f2efe6', '#e8e0c8', '#c8d4c8', '#d8c8b0', '#b8c4cc', '#e0d0b8'], trims=[['#f2efe6', '#8a3a2e'], ['#2e4a3a', '#3f5a4a'], ['#f2efe6', TIN]], farm=['fm_rotoballe', 'fm_staccionata', 'fm_silo', 'fm_mulino'], wear=.15)
VI = dict(wall='paintboard', rk='tin', ws='sash', trim='#f2efe6', tp=0, door='panel', dc=W_, base=.5, bk='#8f8a80', pitch=.55, out=.45, corner='#f2efe6')
reg('vi', 'federation', 'house', 13, 12, win_=2, hip=3.5, extras=('lace',), chim=((-3, -6), (3, -6)), _d={**VI, 'wall': 'brick', 'rk': 'tile', 'corner': None})
reg('vi', 'weatherboard', 'house', 11, 10, win_=2, extras=('veranda',), hip=3, chim=((3, -5),), _d=VI)
reg('vi', 'brickveneer', 'house', 14, 11, win_=3, hip=4, pitch=.4, extras=('porch',), _d={**VI, 'wall': 'brick', 'rk': 'tile', 'rc': '#7a6a60', 'corner': None, 'ws': 'frame', 'sur': '#e8e4dc'})
@model('vi', 'aframe', 'house', 9, 10, 9)
def _(m):
    """an alpine lodge of the 1960s: an A-frame, glass in its gable"""
    B = (-4.5, 4.5, -10, 0); vol(m, B, .8, 'timber', {}, base=.8, bk='#8f8a80'); roof(m, B, .8, 7.8, 'y', .6, .5, 'tin', '#5a4433')
    for k in 'fb':
        with side(m, B, k): skin(m, 9, [(-4.5, .8), (0, 8.6), (4.5, .8)], [O(0, .8, 4.4, 5.0, d=.1)] if k == 'f' else [O(0, .9, 1.2, 1.4, d=.1)], ('#7a5a3a', WD, 0, None), 0); glazing(m, O(0, .8, 4.4, 5.0, d=.1), 0, '#5a4433', 3, 3, .3) if k == 'f' else win(m, O(0, .9, 1.2, 1.4, d=.1))
    m.box(-4.5, 4.5, 0, 1.4, .7, .8, '#6b4f36', WD)
reg('vi', 'dairy', 'out', 14, 9, wall='iron', rk='tin', win_=0, side_win=2, back_win=0, dw=3, pitch=.3, door='board', base=.3, role='shed')
reg('vi', 'store', 'centre', 11, 12, win_=0, extras=('shop', 'veranda'), _d=VI)
@model('vi', 'church', 'centre', 9, 17, 16)
def _(m): church(m, 9, 17, 'stone', 'slate', tower='bell', sur='#d8d0c0', dc='#5a3a26', pitch=.9, wk=('#b8b0a0', BL, 0, None))

# ---------------------------------------------------------------------------------------------- Sydney's suburbs
region('sd', 'sydney', native=['sydney'], walls=['#ffffff', '#f0e0d0', '#e8d8c0', '#f2efe6', '#e8e4dc'], trims=[['#f2efe6', '#9a4a32'], ['#2e4a3a', '#7a3a2a'], ['#3a3a3a', '#5a5e62']], farm=['fm_agrumi', 'fm_staccionata'], wear=.25)
SD = dict(wall='brick', rk='tile', rc='#9a4a32', ws='sash', trim='#f2efe6', tp=2, door='panel', dc=W_, base=.4, bk='#6a5a50', pitch=.5, out=.4)
reg('sd', 'semi', 'house', 10, 12, win_=2, extras=('lace',), hip=3, chim=((-2.5, -6),), _d=SD)
reg('sd', 'terrace', 'row', 6, 12, floors=2, fh=3.0, win_=[1, 2], extras=('lace', 'balcony'), _d={**SD, 'wall': 'plaster', 'rk': 'tin', 'rc': None, 'pitch': .3})
reg('sd', 'fibro', 'house', 9, 8, win_=2, extras=('porch',), wall='whiteboard', rk='tin', pitch=.3, ws='frame', sur='#f2efe6', door='panel', dc='#4a6a8a', base=.5, bk='#8f8a80')
reg('sd', 'walkup', 'row', 14, 14, floors=3, fh=2.9, roof_='hip', win_=[2, 4, 4], extras=('balcony',), _d={**SD, 'pitch': .35, 'rc': '#7a3a2a', 'ws': 'frame', 'sur': '#e8d8c0'})
reg('sd', 'garage', 'out', 4, 6, wall='brick', rk='tin', roof_='mono', mono=.3, win_=0, side_win=0, back_win=0, dw=2.6, door='board', base=.2, role='garage')
reg('sd', 'shop', 'centre', 8, 12, floors=2, fh=3.2, win_=[0, 2], extras=('shop', 'veranda'), _d={**SD, 'roof_': 'flat'})
@model('sd', 'church', 'centre', 11, 20, 22)
def _(m): church(m, 11, 20, 'stone', 'slate', tower='front', th=14, spire=7, sur='#d8c8a8', dc='#5a3a26', wk=('#d8c09a', BL, 0, None), pitch=.9)

# ---------------------------------------------------------------------------------------------- Hawaii (Haleakalā's slopes, Kula, Makawao)
region('hi', 'hawaii', native=['haleakala'], walls=['#f2efe6', '#c8d8c0', '#e8d8a8', '#b8d0d8', '#e8c8b8', '#d8d8d0'], trims=[['#f2efe6', '#8a3a2e'], ['#2e4a3a', '#3f5a4a'], ['#f2efe6', TIN]], farm=['fm_platanos', 'fm_staccionata', 'fm_corral', 'fm_cafe'], wear=.2)
HI = dict(wall='paintboard', rk='tin', ws='case', trim='#f2efe6', tp=0, door='panel', dc=W_, base=0, pitch=.45, out=.6)
reg('hi', 'plantation', 'house', 9, 8, lift=.8, win_=2, extras=('veranda',), hip=2.5, _d=HI)
reg('hi', 'ranch', 'house', 13, 10, win_=3, extras=('veranda',), hip=3, _d={**HI, 'base': .4})
reg('hi', 'single', 'house', 7, 7, lift=.7, win_=2, extras=('porch',), _d=HI)
reg('hi', 'store', 'centre', 11, 12, win_=0, extras=('shop', 'veranda'), fn=lambda m: m.box(-5.5, 5.5, -.2, .1, 2.9, 4.6, W_, IR, paint=1), _d={**HI, 'base': .3})
reg('hi', 'barn', 'out', 10, 12, wall='redboard', rk='tin', win_=0, side_win=2, back_win=0, dw=3.4, pitch=.6, door='board', base=.3, axis='y', role='shed')
@model('hi', 'church', 'centre', 8, 15, 15)
def _(m): church(m, 8, 15, ('#f2efe6', IR, 0, .2), 'tin', tower='front', th=8.5, spire=4, sur='#f2efe6', dc='#2e4a3a', pitch=.8, arch=False, rc='#8a3a2e')

# ---------------------------------------------------------------------------------------------- California: coast and Sierra (Big Sur, Hetch Hetchy)
region('ca', 'california', native=['bigsur', 'hetchhetchy'], walls=['#e8dcc4', '#c8b898', '#f2ece0', '#b8a080', '#d8c8b0', '#a8b0a0'], trims=[['#4a3424', '#5a5e62'], ['#2e4a3a', '#7a6a5a'], ['#f2efe6', TILE]], farm=['fm_staccionata', 'fm_rotoballe', 'fm_vigna', 'fm_ulivi'], wear=.2)
CA = dict(wall='cedar', rk='shingle', ws='case', trim='#4a3424', tp=0, door='panel', dc='#6b4a30', base=.5, bk='#8f8a80', pitch=.45, out=.7)
reg('ca', 'craftsman', 'house', 11, 12, win_=2, axis='y', extras=('porch',), chim=((-5.6, -6),), _d={**CA, 'wall': 'paintboard', 'trim': '#f2efe6'})
reg('ca', 'ranch', 'house', 17, 9, win_=4, pitch=.3, hip=3, extras=('porch',), _d={**CA, 'wall': 'plaster', 'rk': 'flat' if 0 else 'shingle'})
reg('ca', 'redwood', 'house', 9, 8, floors=2, fh=2.8, win_=[2, 2], extras=('wbalcony',), _d=CA)
reg('ca', 'mission', 'house', 12, 10, win_=3, rk='tile', pitch=.3, wall='white', ws='deep', trim='#4a3424', door='arch', dc='#6b4a30', base=.3, extras=('porch',), sur='#e8dcc4')
reg('ca', 'barn', 'out', 10, 12, wall='timber', rk='tin', win_=0, side_win=2, back_win=0, dw=3.4, pitch=.6, door='board', base=.3, axis='y', role='shed')
reg('ca', 'store', 'centre', 10, 12, win_=0, extras=('shop', 'porch'), fn=lambda m: m.box(-5, 5, -.2, .1, 2.9, 4.8, '#8a6a4a', WD), _d=CA)
@model('ca', 'chapel', 'centre', 8, 15, 15)
def _(m): church(m, 8, 15, ('#f2efe6', IR, 0, .2), 'shingle', tower='front', th=8.5, spire=4, sur='#f2efe6', dc='#6b4a30', pitch=.8, arch=False)

# ---------------------------------------------------------------------------------------------- the Rockies (Going-to-the-Sun)
region('rk', 'rockies', native=['goingtothesun'], walls=['#7a5636', '#6a4a30', '#8a6440', '#a8a090'], trims=[['#2e4a3a', '#3f5a4a'], ['#7a2a20', '#5a5e62'], ['#f2efe6', '#5a4433']], farm=['fm_staccionata', 'fm_rotoballe', 'fm_corral'], wear=.2)
RK = dict(wall='log', rk='shingle', ws='case', trim='#2e4a3a', tp=2, door='board', dc=W_, base=.8, bk='#8f8a80', pitch=.55, out=.8)
reg('rk', 'cabin', 'house', 8, 7, win_=2, extras=('porch',), chim=((-3.8, -3.5),), _d=RK)
reg('rk', 'ranch', 'house', 14, 10, win_=4, extras=('veranda',), _d={**RK, 'wall': 'paintboard', 'trim': '#f2efe6', 'tp': 0, 'rk': 'tin', 'pitch': .45})
reg('rk', 'lodge', 'centre', 20, 14, floors=3, fh=3.0, ground='stone', wall='timber', win_=[4, 6, 6], extras=('wbalcony',), axis='y', _d={k: v for k, v in RK.items() if k != 'wall'} | {'pitch': .7, 'out': 1.2, 'gab': 1.0})
reg('rk', 'chalet', 'house', 10, 10, floors=2, fh=2.8, ground='stone', wall='timber', win_=[2, 3], extras=('wbalcony',), axis='y', _d={k: v for k, v in RK.items() if k != 'wall'})
@model('rk', 'barn', 'out', 12, 14, 11, role='shed')
def _(m): barn(m, 12, 14, 4.4, 'redboard', 'tin', gam=True, base=.4)
reg('rk', 'station', 'centre', 12, 9, win_=0, extras=('shop', 'porch'), _d={**RK, 'wall': 'paintboard', 'trim': '#f2efe6', 'tp': 0, 'rk': 'tin', 'pitch': .4})

# ---------------------------------------------------------------------------------------------- the Northeast's farm country (for maps to come)
region('ne', 'northeast', native=['usa'], walls=['#f2efe6', '#f2efe6', '#e8e0c8', '#c8d0c8', '#d8c0a8', '#b8c4cc', '#e8dcc4'], trims=[['#2a2a28', '#4a4e52'], ['#3f5a3a', '#4a4e52'], ['#7a2a20', '#5a5e62']], farm=['fm_mais', 'fm_rotoballe', 'fm_muro', 'fm_silo', 'fm_meli'], wear=.12)
NE = dict(wall='paintboard', rk='shingle', rc='#4a4e52', ws='sash', trim='#f2efe6', tp=0, door='panel', dc=W_, base=.5, bk='#8f8a80', pitch=.75, out=.35, corner='#f2efe6')
def shutters_(m):
    pass
reg('ne', 'farmhouse', 'house', 11, 9, floors=2, fh=2.9, win_=[2, 3], extras=('porch',), chim=((0, -4.5),), _d={**NE, 'ws': 'shutter', 'sur': '#f2efe6'})
reg('ne', 'capecod', 'house', 11, 9, win_=2, chim=((0, -4.5),), gw=True, extras=('porch',), _d={**NE, 'ws': 'shutter', 'sur': '#f2efe6'})
reg('ne', 'colonial', 'house', 13, 10, floors=2, fh=3.0, win_=[4, 5], chim=((-6, -5), (6, -5)), _d={**NE, 'ws': 'shutter', 'sur': '#f2efe6', 'pitch': .55})
reg('ne', 'victorian', 'house', 10, 12, floors=2, fh=3.1, win_=[2, 2], axis='y', extras=('veranda',), chim=((3, -6),), _d={**NE, 'pitch': .9})
@model('ne', 'barn', 'out', 12, 18, 12, role='shed')
def _(m): barn(m, 12, 18, 4.8, 'redboard', 'tin', rc='#5a5e62', gam=True, base=.6, bk='#8f8a80')
reg('ne', 'store', 'centre', 12, 13, floors=2, fh=3.2, win_=[0, 3], extras=('shop', 'veranda'), _d={**NE, 'pitch': .6})
@model('ne', 'church', 'centre', 11, 20, 30)
def _(m): church(m, 11, 20, ('#f2efe6', IR, 0, .2), 'shingle', tower='front', th=15, spire=10, sur='#f2efe6', dc='#2a2a28', pitch=.7, arch=False, rc='#4a4e52')
@model('ne', 'picket', 'yard', 3, .3, 1.2, role='fence')
def _(m):
    [m.box(x - .05, x + .05, -.05, .05, -.5, 1.05, WHITE, WD, skip='u') for x in (-1.45, 0)]; [m.box(-1.5, 1.5, -.02, .02, z, z + .07, WHITE, WD) for z in (.25, .78)]; n = (20, 10, 0)[m.l]
    for i in range(n): x = -1.5 + 3 * (i + .5) / n; w = .045 * (1 if n == 20 else 1.8); [m.face([(x - w, y, .06), (x + w, y, .06), (x + w, y, 1.0), (x, y, 1.08), (x - w, y, 1.0)], (0, s, 0), WHITE, WD) for y, s in ((.04, 1), (.02, -1))]

# ---------------------------------------------------------------------------------------------- the Canadian Rockies (the Icefields Parkway) [toolbox regions, 21 Dec 2026]
region('cn', 'canadianrockies', native=['icefields'], walls=['#6a4a30', '#7a5636', '#8a8478', '#5a4433', '#e8e0d0'], trims=[['#2e4a3a', '#3a3e42'], ['#7a2a20', '#3a3e42'], ['#f2efe6', '#4a4e52']], farm=['fm_staccionata', 'fm_rotoballe', 'fm_corral'], wear=.15)
CN = dict(wall='timber', ground='stone', rk='shingle', rc='#3a3e42', ws='case', trim='#2e4a3a', tp=2, door='board', dc=W_, base=.8, bk='#8f8a80', pitch=.8, out=1.0, gab=.8, axis='y')
reg('cn', 'cabin', 'house', 8, 7, win_=2, extras=('porch',), chim=((-3.8, -3.5),), _d={**CN, 'wall': 'log', 'ground': None})
reg('cn', 'chalet', 'house', 11, 10, floors=2, fh=2.9, win_=[2, 3], extras=('wbalcony',), _d=CN)
reg('cn', 'lodge', 'centre', 22, 14, floors=3, fh=3.0, win_=[4, 6, 6], extras=('wbalcony',), _d={**CN, 'pitch': .85, 'out': 1.3})
reg('cn', 'warden', 'house', 10, 9, win_=3, extras=('porch',), _d={**CN, 'wall': 'paintboard', 'trim': '#2e4a3a', 'ground': None, 'pitch': .6})
reg('cn', 'station', 'centre', 12, 9, win_=0, extras=('shop', 'porch'), _d={**CN, 'wall': 'paintboard', 'trim': '#f2efe6', 'tp': 0, 'ground': None, 'rk': 'tin', 'pitch': .4})
@model('cn', 'shed', 'out', 7, 6, 5, role='shed')
def _(m): barn(m, 7, 6, 3.0, 'timber', 'shingle', pitch=.8)

if __name__ == '__main__':
    only = sys.argv[1:]; NOTE = 'tools/blender/homes/homes_world.py'
    for k in INFO:
        if not only or k in only: write(k, f'{INFO[k]["name"]}: {NOTE}')
    listed()

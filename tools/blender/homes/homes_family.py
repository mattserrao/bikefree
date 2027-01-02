"""Family sets: houses for whole families of country that had none of their own, so an uploaded route there is built from its neighbours and not from the plain floor.
[gpx upload, stage 5, 2 Jan 2027]  In the order of the benchmark's ranking (tools/compiler/benchmark/report-before.md):
    python3 tools/blender/homes/homes_family.py [key …]   → models/homes/homes-ce.json  Central Europe (Germany, Poland, Czechia)
                                                            homes-ua.json  the United States' Midwest, South and Texas
                                                            homes-an.json  Turkey and the Middle East
                                                            homes-ea.json  Korea and China
                                                            homes-se.json  Thailand, Indonesia and their neighbours
                                                            homes-mx.json  Mexico and Central America
                                                            homes-hd.json  India
                                                            homes-eb.json  lowland Britain and Ireland
Each set: three houses, a house that stands wall to wall, a shop, a garage or store, a barn, and the place of worship or hall of that country. A family's look in broad strokes and clean
shapes (steep red roofs; low wide ranch houses; flat roofs and a dome), not one town's: the region table (tools/compiler/regions.json) reaches them by country. From general knowledge, not a survey."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T

WH = '#ece8dd'
CLEAN = (W_, T.IR, 1, None)      # (a painted wall without the plaster's weathering: clean)
def less(d, *k): return {a: b for a, b in d.items() if a not in k}
def also(d, **k): return {**d, **k}
def family_set(key, name, native, walls, trims, farm, houses, barn_, hall_, wear=.1, under=None):
    """houses: { name: (cls, W, D, keywords) }; barn_ and hall_: keywords of barn() and church()"""
    region(key, name, native=native, walls=walls, trims=trims, farm=farm, wear=wear, **({'under': under} if under else {}))
    for n, (cls, W, D, kw) in houses.items(): reg(key, n, cls, W, D, **less(kw, '_d'), _d=kw.get('_d', {}))
    if barn_: model(key, 'barn', 'out', barn_.get('W', 11), barn_.get('D', 14), barn_.get('Hm', 8), role='shed')(lambda m: barn(m, barn_.get('W', 11), barn_.get('D', 14), **less(barn_, 'W', 'D', 'Hm')))
    if hall_: model(key, 'hall', 'centre', hall_.get('W', 9), hall_.get('D', 17), hall_.get('Hm', 14))(lambda m: church(m, hall_.get('W', 9), hall_.get('D', 17), **less(hall_, 'W', 'D', 'Hm')))


def openings_(m, B, P, sur, dc):
    """the doors and arched windows of a plain hall (as church() draws them)"""
    for k, L in P.items():
        with side(m, B, k):
            for o in L:
                if o.k.get('door'): T.surround(m, o, 0, .22, .06, sur, sill=False, key=True); T.door(m, o, 0, dc, True)
                elif m.l == 2: m.face([(o.x0, -.02, o.z), (o.x1, -.02, o.z), (o.x1, -.02, o.z1 - o.rise * .3), (o.x0, -.02, o.z1 - o.rise * .3)], (0, 1, 0), GLASS, IR, 0, 1)
                else: T.surround(m, o, 0, .13, .04, sur); glazing(m, o, 0, '#4d3626', 2, 2, .0, False)
def dome_(m, cx, cy, z, r, col, mat=ZN, drum=.8, squash=1.0):
    """a dome on a low drum, nothing on top but what the caller puts there"""
    n = 16 if m.l == 0 else 9; k = 5 if m.l == 0 else 3; m.bar((cx, cy, z - .2), (cx, cy, z + drum), r, '#efe9dc', n, mat=IR)
    for j in range(k):
        a, b = math.pi / 2 * j / k, math.pi / 2 * (j + 1) / k
        for i in range(n): t, u = math.tau * i / n, math.tau * (i + 1) / n; Q = lambda t, a: (cx + math.cos(t) * r * math.cos(a), cy + math.sin(t) * r * math.cos(a), z + drum + r * squash * math.sin(a)); m.face([Q(t, a), Q(u, a), Q(u, b), Q(t, b)], (math.cos((t + u) / 2) * math.cos(a), math.sin((t + u) / 2) * math.cos(a), math.sin(a) + .2), col, mat)
    return z + drum + r * squash

# ---------------------------------------------------------------- Central Europe: rendered walls, steep red tile roofs clipped at the gable, two floors
RED, DKRED, ANTH = '#a4553c', '#8a4a38', '#4a4d52'
S = dict(wall=CLEAN, rk='tile', rc=RED, pitch=1.05, out=.3, gab=.18, hip=1.3, ws='plainsh', sur='#dcd6c8', trim=WH, door='panel', dc=W_, base=.5, bk='#8a867c')
family_set('ce', 'central-europe', ['Germany, Poland, Czechia: general'], ['#f1ecdf', '#ead9b0', '#e6dccb', '#f4efe2', '#dcc9a4', '#e9e0cf', '#d6dcc9'],
           [['#3f5a48', RED], ['#5a3a2a', DKRED], [WH, ANTH], ['#6a2f28', RED], ['#34506a', ANTH]], ['fm_rotoballe', 'fm_meli', 'fm_staccionata', 'fm_mais', 'fm_vigna'],
           {'haus': ('house', 10, 9.5, dict(floors=2, win_=[2, 3], dx=-2.2, side_win=2, back_win=2, chim=((3, -4.6),), extras=('flowers',), _d=S)),
            'breit': ('house', 13.5, 9.5, dict(floors=2, win_=[3, 4], dx=1.4, side_win=2, back_win=3, chim=((-4.2, -4.6),), rare=.15, _d=S)),
            'klein': ('house', 9, 8, dict(win_=3, dx=-1.5, side_win=1, back_win=2, chim=((2.8, -4),), _d=also(S, pitch=1.15))),
            'reihe': ('row', 7, 9.5, dict(floors=2, win_=[1, 2], dx=-1.8, side_win=0, back_win=2, _d=also(S, hip=0))),
            'laden': ('centre', 11.5, 10, dict(floors=2, win_=[0, 3], dx=0, side_win=1, back_win=2, extras=('shop', 'band'), _d=also(S, hip=0))),
            'garage': ('out', 6, 6.2, dict(H=2.7, win_=0, side_win=0, back_win=0, dw=3.1, door='board', role='garage', _d=less(also(S, pitch=.5, hip=0), 'door', 'ws')))},
           dict(W=12, D=16, H=4.8, kind='timber', rk='tile', rc=DKRED, pitch=.9, base=.8, bk='#8a867c'), dict(wall='white', rk='slate', tower='front', th=15, spire=9, sur='#dcd6c8', pitch=1.1))

# ---------------------------------------------------------------- the United States inland: low wide houses of lapped boards and brick, shingle roofs, porches, a red barn
SHIN, SHIN2 = '#5c5a56', '#6a5a4c'
R = dict(wall='lap', rk='shingle', rc=SHIN, pitch=.42, out=.45, gab=.3, ws='frame', sur=WH, trim=WH, door='panel', dc=WH, base=.45, bk='#8a8780')
BRK = also(R, wall='brick', hip=2.0)
family_set('ua', 'us-interior', ['United States: Midwest, South, Texas: general'], ['#ece8dd', '#d9d2bd', '#c2ccd2', '#b9c4b0', '#e6dcc0', '#cdbfa6', '#a9b6bd', '#f3efe6'],
           [[WH, SHIN], ['#2f4a3c', SHIN], ['#5a2f26', SHIN2], ['#2f3f55', SHIN], [WH, SHIN2]], ['fm_mais', 'fm_silo', 'fm_rotoballe', 'fm_staccionata'],
           {'ranch': ('house', 16, 9, dict(win_=4, dx=-2.2, side_win=2, back_win=3, chim=((5, -4.5),), _d=R)),
            'brick': ('house', 14.5, 9, dict(win_=3, dx=1.8, side_win=2, back_win=3, rare=.15, _d=BRK)),
            'farmhouse': ('house', 9.5, 9, dict(floors=2, win_=[2, 3], dx=-2.3, side_win=2, back_win=2, chim=((3, -4.5),), extras=('porch',), _d=also(R, pitch=.7))),
            'bungalow': ('row', 9, 11, dict(win_=2, dx=-2.2, side_win=2, back_win=2, extras=('porch',), _d=also(R, axis='y', pitch=.5))),
            'store': ('centre', 12, 12, dict(floors=2, win_=[0, 3], dx=0, side_win=0, back_win=2, extras=('shop', 'awning'), ws='sash', _d=less(also(BRK, roof_='flat', par=.9, hip=0), 'ws'))),
            'garage': ('out', 7, 7, dict(H=2.7, win_=0, side_win=0, back_win=0, dw=4.6, door='board', role='garage', _d=less(R, 'door', 'ws')))},
           dict(W=12, D=16, H=5.0, kind='redboard', rk='tin', gam=True, base=.5), dict(wall=('#ece8dd', IR, 0, .2), rk='shingle', rc=SHIN, tower='front', th=12, spire=7, sur=WH, pitch=.9, arch=False))

# ---------------------------------------------------------------- Turkey and the Middle East: pale stone and render, low hipped tile roofs and flat ones, balconies, a domed mosque with its minaret
TT, STN = '#b0684a', '#cfc2a6'
A = dict(wall=CLEAN, rk='tile', rc=TT, pitch=.36, out=.55, gab=.2, hip=3.0, ws='frame', sur='#ddd3bf', trim='#e6e0d2', door='panel', dc=W_, base=.4, bk='#a89c88')
AF = less(also(A, roof_='flat', par=.5, wall='stone'), 'hip')
family_set('an', 'anatolia', ['Turkey and the Middle East: general'], ['#efe8d8', '#e6d8b8', '#dccaa6', '#f3eee2', '#d4c4a8', '#e9dcc4'],
           [['#6a4a30', TT], ['#3f6a68', TT], ['#34506a', '#a8684a'], ['#7a3a2a', TT]], ['fm_vigna', 'fm_muro', 'fm_ulivi', 'fm_alberello'],
           {'ev': ('house', 10, 9, dict(floors=2, win_=[2, 3], dx=-2.2, side_win=2, back_win=2, extras=('wbalcony',), _d=A)),
            'genis': ('house', 13, 9.5, dict(floors=2, win_=[3, 4], dx=1.5, side_win=2, back_win=3, extras=('balcony',), rare=.15, _d=A)),
            'tas': ('house', 10, 8, dict(win_=3, dx=-1.6, side_win=1, back_win=2, _d=AF)),
            'sira': ('row', 7.5, 9, dict(floors=2, win_=[1, 2], dx=-1.9, side_win=0, back_win=2, _d=also(AF, wall=CLEAN))),
            'dukkan': ('centre', 11, 9, dict(floors=2, win_=[0, 3], dx=0, side_win=1, back_win=2, extras=('shop', 'awning'), _d=also(AF, wall=CLEAN))),
            'depo': ('out', 6, 6, dict(H=2.8, win_=0, side_win=0, back_win=0, dw=3.0, door='board', role='garage', _d=less(AF, 'door', 'ws')))},
           dict(W=9, D=11, H=3.6, kind='rubble', rk='tile', rc='#a8684a', pitch=.32, base=0, loft=False), None, under={'color': '#a89a84', 'surface': 8})
LEAD, PALE = '#8f989b', '#efe9dc'   # (clean paint, not the weathered plaster: the owner's "clean")
@model('an', 'hall', 'centre', 14, 12, 19)
def _(m):
    """a village mosque: a square prayer hall under one dome, a porch of three arches, a slender minaret with its balcony and a pointed cap"""
    W, D, H = 11, 11, 6.2; B = (-W / 2, W / 2, -D - 2.2, -2.2); S = [O(x, 1.6, 1.0, 2.6, .5, d=.3) for x in (-3, 0, 3)]
    P = {'l': S, 'r': S, 'b': S, 'f': [O(0, .3, 1.6, 3.0, .8, d=.4, door=1), O(-3.4, 1.6, 1.0, 2.4, .5, d=.3), O(3.4, 1.6, 1.0, 2.4, .5, d=.3)]}
    vol(m, B, H, (PALE, IR, 0, None), P, base=.5, bk=STN); [m.box(a, b, q, r, H, H + .5, PALE, IR, skip='u') for a, b, q, r in ((B[0], B[1], B[3] - .22, B[3]), (B[0], B[1], B[2], B[2] + .22), (B[0], B[0] + .22, B[2], B[3]), (B[1] - .22, B[1], B[2], B[3]))]; m.face([(B[0], B[2], H + .05), (B[1], B[2], H + .05), (B[1], B[3], H + .05), (B[0], B[3], H + .05)], (0, 0, 1), '#8d8a82', GR); openings_(m, B, P, STN, '#5a3a26')
    top = dome_(m, 0, -2.2 - D / 2, H + .3, 4.1, LEAD); m.bar((0, -2.2 - D / 2, top), (0, -2.2 - D / 2, top + 1.1), .07, '#b89a3a', 5, .01, gloss=.5)
    # the porch: a flat roof on four piers across the front
    m.box(-W / 2, W / 2, -2.2, .1, 3.7, 4.0, PALE, IR); [m.box(x - .22, x + .22, -.25, .1, -.3, 3.7, PALE, IR, skip='u') for x in (-W / 2 + .22, -1.9, 1.9, W / 2 - .22)]
    # the minaret, at the right of the front
    x, y, n = W / 2 + 1.1, -3.2, 12 if m.l == 0 else 7
    m.box(x - 1.0, x + 1.0, y - 1.0, y + 1.0, -.6, 3.2, PALE, IR, skip='b'); m.bar((x, y, 3.2), (x, y, 13.0), .72, PALE, n, mat=IR)
    m.bar((x, y, 11.6), (x, y, 11.95), 1.18, '#e2dccd', n, mat=IR, caps=True); m.l < 2 and m.bar((x, y, 11.95), (x, y, 12.8), 1.12, '#cfc8b8', n, 1.12, mat=IR)
    m.bar((x, y, 13.0), (x, y, 14.1), .6, PALE, n, mat=IR); m.bar((x, y, 14.1), (x, y, 17.4), .78, LEAD, n, .03, mat=ZN); m.bar((x, y, 17.4), (x, y, 18.3), .05, '#b89a3a', 5, .01, gloss=.5)

# ---------------------------------------------------------------- Korea and China: grey tiled roofs with wide eaves, white walls on a dark frame, low and broad
KW, FRAME = '#565b60', '#4a3a2c'
E = dict(wall=CLEAN, rk='kawara', rc=KW, pitch=.5, out=.95, gab=.55, hip=2.6, ws='frame', sur=FRAME, trim=FRAME, door='board', dc=FRAME, base=.55, bk='#8f8d86')
EF = less(also(E, roof_='flat', par=.45, sur='#d8d4c8', trim=WH, door='panel', dc=W_), 'hip')
family_set('ea', 'east-asia', ['Korea and China: general'], ['#f1eee4', '#e9e4d6', '#f4f1e8', '#ded8c8', '#e6dcc4'],
           [[FRAME, KW], ['#5a4634', KW], ['#3f4f4a', '#4d5358'], ['#6a3a2a', KW]], ['fm_risaia', 'fm_bambu', 'fm_te', 'fm_muro'],
           {'jip': ('house', 12, 8, dict(win_=4, dx=-1.8, side_win=1, back_win=2, _d=E)),
            'keun': ('house', 15, 8.5, dict(win_=5, dx=1.9, side_win=2, back_win=3, rare=.15, _d=E)),
            'icheung': ('house', 10, 9, dict(floors=2, win_=[2, 3], dx=-2.2, side_win=2, back_win=2, _d=also(EF, roof_='gable', rk='kawara', rc=KW, pitch=.45, out=.6, hip=2.2))),
            'yeon': ('row', 7.5, 9, dict(floors=2, win_=[1, 2], dx=-1.9, side_win=0, back_win=2, _d=EF)),
            'gage': ('centre', 11, 9, dict(floors=2, win_=[0, 3], dx=0, side_win=1, back_win=2, extras=('shop', 'awning'), _d=EF)),
            'changgo': ('out', 6, 6, dict(H=2.7, win_=0, side_win=0, back_win=0, dw=3.0, door='board', role='garage', _d=less(also(E, out=.5, hip=0), 'door', 'ws')))},
           dict(W=9, D=11, H=3.4, kind='dark', rk='kawara', rc=KW, pitch=.45, base=.5, loft=False, bk='#8f8d86'), dict(W=12, D=10, Hm=9, wall=('#8a3a2e', IR, 0, None), rk='kawara', rc=KW, tower=None, sur=FRAME, dc=FRAME, pitch=.62, arch=False, base=.9))

# ---------------------------------------------------------------- Thailand, Indonesia and their neighbours: orange tiled hips with deep eaves, verandas, a house on posts, shophouses
OT, RUST = '#b5623c', '#8a3a2e'
P = dict(wall=CLEAN, rk='tile', rc=OT, pitch=.62, out=.9, gab=.5, hip=2.4, ws='frame', sur='#e6e0d2', trim=WH, door='panel', dc=W_, base=.5, bk='#9a968c')
PF = less(also(P, roof_='flat', par=.5), 'hip')
family_set('se', 'southeast-asia', ['Thailand, Indonesia, Malaysia, the Philippines: general'], ['#efe9d8', '#b9d2c4', '#e6c99a', '#a9c4d6', '#f3eedf', '#d9a98a', '#c4d6a8', '#e2d4b4'],
           [['#2f5a4a', OT], ['#34506a', OT], ['#7a3a2a', RUST], [WH, OT], ['#5a4634', '#9a5638']], ['fm_risaia', 'fm_platanos', 'fm_bambu', 'fm_palmeral'],
           {'rumah': ('house', 11, 8.5, dict(win_=3, dx=-1.7, side_win=1, back_win=2, extras=('veranda',), _d=P)),
            'besar': ('house', 14, 9, dict(win_=4, dx=1.6, side_win=2, back_win=3, extras=('veranda',), rare=.15, _d=P)),
            'panggung': ('house', 9, 7.5, dict(lift=1.7, win_=3, dx=-1.5, side_win=1, back_win=2, extras=('stair',), _d=also(P, wall='board', rk='tin', rc=RUST, base=0))),
            'ruko': ('row', 6.5, 11, dict(floors=2, win_=[1, 2], dx=-1.7, side_win=0, back_win=2, extras=('awning',), _d=PF)),
            'toko': ('centre', 11, 10, dict(floors=2, win_=[0, 3], dx=0, side_win=1, back_win=2, extras=('shop', 'awning'), _d=PF)),
            'gudang': ('out', 6, 6, dict(H=2.7, win_=0, side_win=0, back_win=0, dw=3.0, door='board', role='garage', _d=less(also(P, rk='tin', rc=RUST, out=.5, hip=0), 'door', 'ws')))},
           dict(W=9, D=10, H=3.2, kind='board', rk='tin', rc=RUST, pitch=.5, base=.3, loft=False), dict(W=10, D=14, Hm=11, wall='white', rk='tile', rc=OT, tower=None, sur='#e6e0d2', pitch=1.0, arch=False, base=.9))

# ---------------------------------------------------------------- Mexico and Central America: low flat-roofed houses in strong colours, grilles, a white church with a bell gable
M = dict(wall=CLEAN, roof_='flat', par=.55, ws='grille', sur='#e6dccb', trim=WH, door='board', dc=W_, base=.3, bk='#a89c88', ww=.9, wh=1.2)
family_set('mx', 'mexico', ['Mexico and Central America: general'], ['#e8a24a', '#d9694a', '#e9d9a8', '#4f8f9a', '#f1ead8', '#c9567a', '#7fae7a', '#e6c04a', '#b5c9d6'],
           [['#6a3a2a', '#a89c88'], ['#2f5a6a', '#a89c88'], [WH, '#a89c88'], ['#3f6a48', '#a89c88']], ['fm_tuna', 'fm_mais', 'fm_corral', 'fm_muro'],
           {'casa': ('house', 10, 9, dict(win_=2, dx=-1.8, side_win=1, back_win=2, _d=M)),
            'ancha': ('house', 13, 9, dict(win_=3, dx=1.6, side_win=1, back_win=3, rare=.15, _d=M)),
            'alta': ('house', 9, 9, dict(floors=2, win_=[2, 2], dx=-2.2, side_win=1, back_win=2, extras=('wbalcony',), _d=M)),
            'calle': ('row', 7, 9.5, dict(win_=1, dx=-1.7, side_win=0, back_win=2, _d=M)),
            'tienda': ('centre', 10.5, 9, dict(win_=0, dx=0, side_win=0, back_win=2, extras=('shop', 'awning'), _d=also(M, fh=3.4))),
            'bodega': ('out', 6, 6, dict(H=2.8, win_=0, side_win=0, back_win=0, dw=3.0, door='board', role='garage', _d=less(M, 'door', 'ws')))},
           dict(W=9, D=10, H=3.4, kind='adobe', rk='tin', rc='#9aa0a1', pitch=.18, base=0, loft=False), dict(W=10, D=18, wall='white', rk='tile', rc='#b5704a', tower='bell', sur='#e6dccb', pitch=.4), under={'color': '#a89a84', 'surface': 8})

# ---------------------------------------------------------------- India: flat-roofed houses of two floors in pale washes, a stair to the roof, balconies, a temple with a stepped tower
I = dict(wall=CLEAN, roof_='flat', par=.7, ws='frame', sur='#e4dccb', trim=WH, door='panel', dc=W_, base=.35, bk='#a89c88')
family_set('hd', 'india', ['India: general'], ['#f1ead8', '#e8d0a0', '#b9d2d6', '#e6b8a0', '#d6dcb4', '#f4efe2', '#c9b8d6', '#e9c98a'],
           [['#34506a', '#a89c88'], ['#6a3a2a', '#a89c88'], ['#2f5a4a', '#a89c88'], [WH, '#a89c88']], ['fm_risaia', 'fm_cana', 'fm_muro', 'fm_palmeral'],
           {'ghar': ('house', 9.5, 9, dict(floors=2, win_=[2, 2], dx=-2.2, side_win=1, back_win=2, extras=('wbalcony',), _d=I)),
            'bada': ('house', 12.5, 9.5, dict(floors=2, win_=[3, 3], dx=1.6, side_win=2, back_win=3, extras=('balcony', 'stair'), rare=.15, _d=I)),
            'chhota': ('house', 9, 8, dict(win_=2, dx=-1.7, side_win=1, back_win=2, extras=('stair',), _d=I)),
            'gali': ('row', 6.5, 10, dict(floors=2, win_=[1, 2], dx=-1.7, side_win=0, back_win=2, extras=('wbalcony',), _d=I)),
            'dukan': ('centre', 10.5, 9, dict(floors=2, win_=[0, 3], dx=0, side_win=0, back_win=2, extras=('shop', 'awning'), _d=I)),
            'godam': ('out', 6, 6, dict(H=2.8, win_=0, side_win=0, back_win=0, dw=3.0, door='board', role='garage', _d=less(I, 'door', 'ws')))},
           dict(W=8, D=9, H=3.2, kind='block', rk='tin', rc='#9aa0a1', pitch=.2, base=0, loft=False), None)
SAND, GOLD = '#e6d3b0', '#c9a23a'
@model('hd', 'hall', 'centre', 9, 15, 15)
def _(m):
    """a village temple: an open pillared hall in front, the shrine behind it under a tower that steps in as it rises, a gilt finial; all on a plinth"""
    m.box(-4.5, 4.5, -15, 0, -.8, .7, '#cdbb9a', GR, skip='b'); [m.box(-1.6, 1.6, .0 + i * .35, .35 + i * .35, -.8, .7 - (i + 1) * .23, '#cdbb9a', GR, skip='b') for i in range(3)]
    # the hall: a flat roof with a low parapet on eight square pillars
    m.box(-3.9, 3.9, -7.2, -.5, 3.9, 4.3, SAND, IR); m.box(-4.1, 4.1, -7.4, -.3, 4.3, 4.5, '#d9c49c', IR)
    [m.box(x - .24, x + .24, y - .24, y + .24, .7, 3.9, SAND, IR, skip='bu') for x in (-3.5, -1.2, 1.2, 3.5) for y in (-.9, -6.8)]; m.l < 2 and [m.box(x - .3, x + .3, y - .3, y + .3, z, z + .18, '#d9c49c', IR) for x in (-3.5, -1.2, 1.2, 3.5) for y in (-.9, -6.8) for z in (.7, 3.72)]
    # the shrine and its tower
    B = (-3.2, 3.2, -14.2, -7.8); P = {'f': [O(0, .7, 1.3, 2.4, .65, d=.4, door=1)]}; vol(m, B, 4.6, (SAND, IR, 0, None), P, base=0, z0=.7); openings_(m, B, P, '#d9c49c', '#6a3a22')
    z, r = 4.6, 3.2
    for i in range(7 if m.l < 2 else 4): h = 1.15 if m.l < 2 else 2.0; m.box(-r, r, -11 - r, -11 + r, z, z + h, SAND if i % 2 == 0 else '#dcc7a0', IR, skip='b'); m.l == 0 and m.box(-r - .08, r + .08, -11 - r - .08, -11 + r + .08, z + h - .14, z + h, '#d9c49c', IR); z += h; r *= .8 if m.l < 2 else .66
    m.ball((0, -11, z + .35), .75, GOLD, .55, 10, 4, gloss=.5); m.bar((0, -11, z + .6), (0, -11, z + 1.8), .09, GOLD, 5, .01, gloss=.5)

# ---------------------------------------------------------------- lowland Britain and Ireland: brick and pale render, tiled and slate roofs, chimneys at the gables, a church with a square tower
BR, SL, CLAY = '#a35a44', '#4f545a', '#a4553c'
Bt = dict(wall='brick', rk='tile', rc=CLAY, pitch=.9, out=.25, gab=.15, ws='sash', sur='#e8e2d4', trim=WH, door='panel', dc=W_, base=.3, bk='#8a867c')
Rn = also(Bt, wall=CLEAN, rk='slate', rc=SL)
family_set('eb', 'lowland-britain', ['England, Wales and Ireland below the hills: general'], ['#f1ecdf', '#e9dfc8', '#f4efe2', '#e6d9c2', '#dcd6c6', '#efe4cf'],
           [['#2f4a3c', CLAY], ['#34506a', SL], ['#6a2f28', CLAY], [WH, SL], ['#1f2a33', CLAY]], ['fm_rotoballe', 'fm_staccionata', 'fm_meli', 'fm_mais'],
           {'cottage': ('house', 10, 7.5, dict(floors=2, win_=[2, 3], dx=0, side_win=1, back_win=2, chim=((-4.4, -3.7), (4.4, -3.7)), extras=('flowers',), _d=Rn)),
            'villa': ('house', 9.5, 9, dict(floors=2, win_=[2, 2], dx=-2.3, side_win=2, back_win=2, chim=((4.1, -4.5),), rare=.15, _d=Bt)),
            'bungalow': ('house', 12, 8.5, dict(win_=3, dx=1.6, side_win=1, back_win=2, chim=((-4.5, -4.2),), _d=also(Rn, rk='tile', rc=CLAY, pitch=.6, hip=2.2))),
            'terrace': ('row', 5.6, 9, dict(floors=2, win_=[1, 2], dx=-1.5, side_win=0, back_win=2, chim=((2.2, -4.5),), _d=Bt)),
            'shop': ('centre', 10.5, 9, dict(floors=2, win_=[0, 3], dx=0, side_win=1, back_win=2, extras=('shop', 'band'), _d=Bt)),
            'garage': ('out', 5.6, 6, dict(H=2.6, win_=0, side_win=0, back_win=0, dw=3.0, door='board', role='garage', _d=less(also(Bt, pitch=.5), 'door', 'ws')))},
           dict(W=10, D=15, H=4.4, kind='dark', rk='tile', rc=CLAY, pitch=.8, base=.5, bk='#8a867c'), dict(wall='stone', rk='slate', tower='front', th=13, spire=0, sur='#d8d2c2', pitch=.95))

if __name__ == '__main__':
    keys = [k for k in sys.argv[1:] if k in INFO] or [*INFO]
    for k in keys: write(k, f'{INFO[k]["name"]}: tools/blender/homes/homes_family.py', [])
    listed()

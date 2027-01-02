"""Family sets: houses for whole families of country that had none of their own, so an uploaded route there is built from its neighbours and not from the plain floor.
[gpx upload, stage 5, 2 Jan 2027]  In the order of the benchmark's ranking (tools/compiler/benchmark/report-before.md):
    python3 tools/blender/homes/homes_family.py [key …]   → models/homes/homes-ce.json  Central Europe (Germany, Poland, Czechia)
                                                            homes-ua.json  the United States' Midwest, South and Texas
                                                            homes-an.json  Turkey and the Middle East
                                                            homes-ea.json  Korea and China
                                                            homes-se.json  Thailand, Indonesia and their neighbours
                                                            homes-mx.json  Mexico and Central America
                                                            homes-hd.json  India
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
    model(key, 'hall', 'centre', hall_.get('W', 9), hall_.get('D', 17), hall_.get('Hm', 14))(lambda m: church(m, hall_.get('W', 9), hall_.get('D', 17), **less(hall_, 'W', 'D', 'Hm')))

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

# ---------------------------------------------------------------- Turkey and the Middle East: pale stone and render, low hipped tile roofs and flat ones, balconies, a domed mosque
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
           dict(W=9, D=11, H=3.6, kind='rubble', rk='tile', rc='#a8684a', pitch=.32, base=0, loft=False), dict(W=11, D=12, Hm=19, wall='lime', rk='tile', rc=TT, tower='side', th=18, spire=5, dome=True, sur=STN, pitch=.3), under={'color': '#a89a84', 'surface': 8})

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

# ---------------------------------------------------------------- India: flat-roofed houses of two floors in pale washes, a stair to the roof, balconies, a temple with a tower
I = dict(wall=CLEAN, roof_='flat', par=.7, ws='frame', sur='#e4dccb', trim=WH, door='panel', dc=W_, base=.35, bk='#a89c88')
family_set('hd', 'india', ['India: general'], ['#f1ead8', '#e8d0a0', '#b9d2d6', '#e6b8a0', '#d6dcb4', '#f4efe2', '#c9b8d6', '#e9c98a'],
           [['#34506a', '#a89c88'], ['#6a3a2a', '#a89c88'], ['#2f5a4a', '#a89c88'], [WH, '#a89c88']], ['fm_risaia', 'fm_cana', 'fm_muro', 'fm_palmeral'],
           {'ghar': ('house', 9.5, 9, dict(floors=2, win_=[2, 2], dx=-2.2, side_win=1, back_win=2, extras=('wbalcony',), _d=I)),
            'bada': ('house', 12.5, 9.5, dict(floors=2, win_=[3, 3], dx=1.6, side_win=2, back_win=3, extras=('balcony', 'stair'), rare=.15, _d=I)),
            'chhota': ('house', 9, 8, dict(win_=2, dx=-1.7, side_win=1, back_win=2, extras=('stair',), _d=I)),
            'gali': ('row', 6.5, 10, dict(floors=2, win_=[1, 2], dx=-1.7, side_win=0, back_win=2, extras=('wbalcony',), _d=I)),
            'dukan': ('centre', 10.5, 9, dict(floors=2, win_=[0, 3], dx=0, side_win=0, back_win=2, extras=('shop', 'awning'), _d=I)),
            'godam': ('out', 6, 6, dict(H=2.8, win_=0, side_win=0, back_win=0, dw=3.0, door='board', role='garage', _d=less(I, 'door', 'ws')))},
           dict(W=8, D=9, H=3.2, kind='block', rk='tin', rc='#9aa0a1', pitch=.2, base=0, loft=False), dict(W=8, D=10, Hm=17, wall='lime', rk='flat', tower='front', th=12, spire=7, sur='#e4dccb', pitch=.12, arch=True, belfry=False))

if __name__ == '__main__':
    keys = [k for k in sys.argv[1:] if k in INFO] or [*INFO]
    for k in keys: write(k, f'{INFO[k]["name"]}: tools/blender/homes/homes_family.py', [])
    listed()

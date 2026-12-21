"""Europe: Italy, the Alps, France, Spain, Greece, Norway, the Isle of Man. [building sets, 20 Dec 2026]
    python3 tools/blender/homes/homes_eu.py [set …]      → models/homes/homes-<set>.json
From general knowledge of how these places are built, not from a survey."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
TILE, SLATE = '#a5694a', '#55595f'
GREENSH = [['#3f5a3a', TILE], ['#5a6a4a', TILE], ['#6a4a30', TILE], ['#3a4a5a', TILE], ['#8a8a7a', TILE]]

# ---------------------------------------------------------------------------------------------- Tuscany (the Crete Senesi)
region('ts', 'tuscany', native=['siena'], walls=['#d8b98a', '#e0c49a', '#c8a478', '#e8d4b0', '#d0a880', '#c4a88a'], trims=GREENSH, farm=['fm_vigna', 'fm_ulivi', 'fm_rotoballe', 'fm_muro', 'fm_balle'], wear=.45, under={'color': '#b98e74', 'surface': 1})
TS = dict(wall='plaster', rk='tile', ws='shutter', sur='#c8bca8', door='arch', dc='#5a3a26', base=.4, pitch=.32, out=.55)
reg('ts', 'colonica', 'house', 14, 10, floors=2, fh=3.1, win_=[3, 4], hip=4, extras=('stair', 'band'), chim=((3, -5),), _d=TS)
@model('ts', 'colombaia', 'house', 13, 10, 12.5, 2)
def _(m):
    """the farmhouse with its dovecote tower in the middle of the roof"""
    house(m, 13, 10, floors=2, fh=3.1, win_=[3, 4], hip=4, extras=('band', 'quoins'), **{**TS, 'wall': 'rubble', 'sur': '#b8ac96'})
    B = (-1.8, 1.8, -6.8, -3.2); vol(m, B, 9.6, 'rubble', {k: [O(0, 7.8, .6, .9, .3, d=.25)] for k in 'fblr'}, h=1.0, hip=1.7, out=.4, rk='tile', base=0, z0=6.0)
    for k in 'fblr':
        with side(m, B, k): T.surround(m, O(0, 7.8, .6, .9, .3, d=.25), 0, .1, .03, '#b8ac96'); m.face([(-.3, -.24, 7.8), (.3, -.24, 7.8), (.3, -.24, 8.7), (-.3, -.24, 8.7)], (0, 1, 0), '#221f1b')
reg('ts', 'pietra', 'house', 11, 9, floors=2, fh=3.0, win_=[2, 3], _d={**TS, 'wall': 'rubble', 'sur': '#b8ac96', 'pitch': .35})
reg('ts', 'casetta', 'house', 9, 8, win_=2, extras=('porch',), chim=((-2, -4),), _d=TS)
reg('ts', 'paese', 'row', 7, 11, floors=3, fh=3.0, win_=[1, 2, 2], _d=TS)
reg('ts', 'fienile', 'out', 10, 7, wall='brick', rk='tile', win_=0, side_win=0, back_win=0, dw=2.8, pitch=.32, door='board', base=.3, fn=lambda m: [m.l < 2 and [m.box(x - .05, x + .05, -.02, .03, 3.0, 3.8, '#3a2a20') for x in (-3.5, -3.1, -2.7, 2.7, 3.1, 3.5)]], role='shed')
@model('ts', 'pieve', 'centre', 12, 22, 22)
def _(m): church(m, 12, 22, 'stone', 'tile', tower='side', th=18, sur='#c8bca8', dc='#4a3424', wk=('#b8a88a', BL, 0, None), pitch=.32)
reg('ts', 'bottega', 'centre', 9, 11, floors=2, fh=3.2, win_=[0, 2], extras=('shop', 'awning'), _d=TS)

# ---------------------------------------------------------------------------------------------- Liguria (the Riviera's hills)
region('lg', 'liguria', native=['cipressapoggio'], walls=['#e8b870', '#e0a080', '#f0d490', '#d89070', '#e8c8a0', '#f0b890', '#c8a070'], trims=[['#3f6a3a', SLATE], ['#4a6a4a', SLATE], ['#3a5a4a', TILE]], farm=['fm_fascia', 'fm_ulivi', 'fm_agrumi', 'fm_muro'], wear=.3, under={'color': '#b8a68a', 'surface': 2})
LG = dict(wall='plaster', rk='slate', ws='shutter', sur='#f4efe4', door='arch', dc='#3f5a3a', base=.3, pitch=.38, out=.45)
reg('lg', 'alta', 'row', 7, 10, floors=4, fh=3.0, win_=[1, 2, 2, 2], extras=('band',), _d=LG)
reg('lg', 'villa', 'house', 12, 11, floors=3, fh=3.2, win_=[2, 3, 3], hip=4.5, _d={**LG, 'extras': ('band', 'balcony', 'quoins')})
reg('lg', 'casa', 'house', 10, 9, floors=2, fh=3.0, win_=[2, 3], extras=('band',), _d=LG)
reg('lg', 'contadina', 'house', 8, 8, floors=2, fh=2.8, win_=[1, 2], extras=('stair',), _d={**LG, 'wall': 'rubble', 'sur': '#a8a090', 'rk': 'tile'})
reg('lg', 'magazzino', 'out', 7, 5, wall='rubble', rk='tile', roof_='mono', mono=.9, win_=0, side_win=0, back_win=0, door='board', dc='#5a4632', base=.2, role='shed')
reg('lg', 'bottega', 'centre', 8, 10, floors=3, fh=3.0, win_=[0, 2, 2], _d={**LG, 'extras': ('band', 'shop', 'awning')})
@model('lg', 'chiesa', 'centre', 12, 22, 24)
def _(m): church(m, 12, 22, 'plaster', 'slate', tower='side', th=19, spire=3, sur='#f4efe4', dc='#3f5a3a', wk=('#e8c8a0', PL, 0, None), pitch=.35)

# ---------------------------------------------------------------------------------------------- the Lombard lakes (Bellagio, the Ghisallo)
region('lb', 'lakes', native=['ghisallo'], walls=['#e8c890', '#e0b888', '#d8b0a0', '#f0e0c0', '#c8b898', '#e8a878'], trims=[['#4a5a3a', TILE], ['#6a4a30', TILE], ['#3a4a3a', '#8a8a86']], farm=['fm_vigna', 'fm_meli', 'fm_rotoballe', 'fm_muro'], wear=.35, under={'color': '#9a9488', 'surface': 2})
LB = dict(wall='plaster', rk='tile', ws='shutter', sur='#c8c0b0', door='arch', dc='#4a3a2a', base=.4, pitch=.34, out=.6)
reg('lb', 'villa', 'house', 13, 11, floors=3, fh=3.2, win_=[3, 3, 3], hip=4.5, extras=('balcony', 'band', 'quoins'), _d=LB)
reg('lb', 'loggia', 'house', 11, 9, floors=2, fh=3.0, win_=[2, 3], extras=('wbalcony',), _d={**LB, 'wall': 'rubble', 'sur': '#a8a090'})
reg('lb', 'casa', 'row', 8, 10, floors=3, fh=3.0, win_=[1, 2, 2], _d=LB)
reg('lb', 'cascina', 'house', 15, 9, floors=2, fh=3.0, win_=[3, 4], extras=('arcade',), _d=LB)
reg('lb', 'rustico', 'out', 8, 6, wall='rubble', rk='stone', win_=0, side_win=0, back_win=0, door='board', dc='#5a4632', pitch=.5, base=.2, role='shed')
reg('lb', 'albergo', 'centre', 14, 12, floors=4, fh=3.1, win_=[2, 4, 4, 4], extras=('balcony', 'band', 'awning'), hip=5, _d=LB)
@model('lb', 'chiesa', 'centre', 11, 20, 22)
def _(m): church(m, 11, 20, 'plaster', 'tile', tower='side', th=18, spire=2.5, sur='#c8c0b0', dc='#4a3a2a', wk=('#a8a090', BL, 0, None), pitch=.35)

# ---------------------------------------------------------------------------------------------- South Tyrol and the Dolomites (Stelvio, Tre Cime)
region('dl', 'dolomites', native=['stelvio', 'trecime'], walls=['#f2eee4', '#ece4d2', '#f4f0e6', '#e8dcc4'], trims=[['#4a6a3a', '#5a5e62'], ['#7a2a20', '#5a5e62'], ['#6b4a30', '#4a4e52']], farm=['fm_hesje', 'fm_staccionata', 'fm_meli', 'fm_rotoballe'], wear=.15)
DL = dict(wall='plaster', rk='shingle', ws='shutter', sur='#e8e0d0', door='panel', dc='#6b4a30', base=.6, bk='#9a9488', pitch=.48, out=1.0, gab=.9, edge='#6b4f36')
reg('dl', 'maso', 'house', 13, 12, floors=3, fh=2.8, ground='rubble', wall='timber', win_=[2, 3, 3], extras=('wbalcony', 'flowers'), axis='y', _d={k: v for k, v in DL.items() if k != 'wall'})
reg('dl', 'stube', 'house', 11, 10, floors=2, fh=2.9, win_=[3, 3], extras=('wbalcony', 'flowers'), axis='y', _d=DL)
reg('dl', 'hotel', 'centre', 16, 13, floors=4, fh=2.9, win_=[3, 5, 5, 5], extras=('wbalcony', 'flowers'), axis='y', _d=DL)
reg('dl', 'casa', 'row', 9, 11, floors=3, fh=2.9, win_=[2, 3, 3], axis='y', extras=('flowers',), _d={**DL, 'rk': 'slate'})
@model('dl', 'stadel', 'out', 12, 10, 9, role='shed')
def _(m):
    """the hay barn: a stone stable below, a timber barn above with a ramp to its door"""
    B = (-6, 6, -10, 0); vol(m, B, 2.8, 'rubble', {'f': [O(x, .02, 1.1, 2.0, d=.3, door=1) for x in (-3, 3)] + [O(0, 1.2, .6, .5, d=.3)]}, base=0)
    with side(m, B, 'f'): [m.face([(x - .55, -.29, .02), (x + .55, -.29, .02), (x + .55, -.29, 2.02), (x - .55, -.29, 2.02)], (0, 1, 0), '#4a3a2a', WD) for x in (-3, 3)]
    vol(m, B, 5.6, 'timber', {'b': [O(0, 2.85, 3.0, 2.8, d=.1, door=1)]}, h=3.6, axis='y', out=.9, gab=.8, base=0, z0=2.8, rk='shingle', edge='#6b4f36')
    m.l < 2 and [m.box(-6.02, 6.02, -10.02, .02, z, z + .04, '#2a2018', WD) for z in (3.4, 4.2, 5.0)]
    m.face([(-1.6, -14, -.4), (1.6, -14, -.4), (1.6, -10, 2.85), (-1.6, -10, 2.85)], (0, -.6, 1), '#7a6248', WD)
@model('dl', 'chiesa', 'centre', 10, 18, 24)
def _(m): church(m, 10, 18, 'lime', 'slate', tower='side', th=17, spire=6, sur='#d8d0c0', dc='#6b4a30', tcol='#3f4a3a', rc=SLATE, pitch=.6)
@model('dl', 'bildstock', 'yard', 1.4, 1.4, 3.2, role='bench')
def _(m): m.box(-.35, .35, -.35, .35, -.3, 2.0, W_, PL, paint=0); m.face([(-.22, .36, 1.3), (.22, .36, 1.3), (.22, .36, 1.8), (-.22, .36, 1.8)], (0, 1, 0), '#6a3a2a'); roof(m, (-.55, .55, -.55, .55), 2.0, .6, 'x', .15, .15, 'shingle', '#6b4f36'); m.box(-.03, .03, -.03, .03, 2.6, 3.1, IRON)

# ---------------------------------------------------------------------------------------------- the Swiss Alps in timber (Valais, Uri: the Furka)
region('sw', 'swissalps', native=['furka'], walls=['#7a5636', '#6a4a30', '#8a6440'], trims=[['#f2eee4', '#7f7b74'], ['#7a2a20', '#7f7b74'], ['#3f5a3a', '#6a6660']], farm=['fm_staccionata', 'fm_rotoballe', 'fm_muro', 'fm_hesje'], wear=.2)
SW = dict(wall='log', rk='stone', ws='case', trim='#f2eee4', tp=0, door='board', dc='#4a3424', base=.9, bk='#9a9488', pitch=.5, out=.7, gab=.6, edge='#4a3424', axis='y', ground='rubble')
reg('sw', 'chalet', 'house', 10, 10, floors=3, fh=2.6, win_=[2, 3, 3], extras=('wbalcony', 'flowers'), _d=SW)
reg('sw', 'haus', 'house', 9, 9, floors=2, fh=2.6, win_=[2, 3], extras=('flowers',), _d=SW)
reg('sw', 'gasthaus', 'centre', 14, 12, floors=3, fh=2.7, win_=[3, 5, 5], extras=('wbalcony', 'flowers'), _d={**SW, 'wall': 'plaster', 'rk': 'slate', 'ws': 'shutter', 'sur': '#e0d8c8'})
@model('sw', 'raccard', 'out', 5, 5, 6.5, role='shed')
def _(m): granary(m, 5, 5, 3.0, 1.3, 'log', 'stone', pitch=.55)
@model('sw', 'stall', 'out', 9, 8, 7, role='woodshed')
def _(m): barn(m, 9, 8, 3.6, 'timber', 'stone', pitch=.5, base=.6, bk='#9a9488')
@model('sw', 'kapelle', 'centre', 7, 11, 13)
def _(m): church(m, 7, 11, 'lime', 'stone', tower='bell', sur='#d8d0c0', dc='#4a3424', pitch=.7)

# ---------------------------------------------------------------------------------------------- Ticino in stone (the Tremola, the Leventina)
region('tc', 'ticino', native=['tremola'], walls=['#a8a090', '#9a9286', '#b0a898', '#f0e8d8'], trims=[['#4a3424', '#7f7b74'], ['#3f5a3a', '#7f7b74']], farm=['fm_fascia', 'fm_vigna', 'fm_muro', 'fm_staccionata'], wear=.6)
TC = dict(wall='rubble', rk='stone', ws='deep', trim='#4a3424', door='board', dc='#5a4030', base=0, pitch=.6, out=.35, gab=.25, axis='y')
reg('tc', 'rustico', 'house', 7, 8, floors=2, fh=2.6, win_=[1, 2], _d=TC)
reg('tc', 'casa', 'row', 8, 10, floors=3, fh=2.8, win_=[1, 2, 2], extras=('wbalcony',), _d=TC)
reg('tc', 'stalla', 'out', 8, 6, floors=1, win_=0, side_win=0, back_win=0, dw=2.0, role='shed', _d=TC)
reg('tc', 'villa', 'house', 11, 10, floors=2, fh=3.1, win_=[2, 3], wall='plaster', rk='tile', ws='shutter', sur='#d8d0c0', door='arch', dc='#3f5a3a', hip=4, pitch=.38, extras=('balcony',))
@model('tc', 'chiesa', 'centre', 9, 16, 22)
def _(m): church(m, 9, 16, 'lime', 'stone', tower='side', th=17, spire=2.0, sur='#c8c0b0', dc='#4a3424', wk=('#9a9286', BL, 0, None), pitch=.55)
reg('tc', 'grotto', 'centre', 8, 7, wall='rubble', rk='stone', win_=1, extras=('porch',), door='board', dc='#5a4030', pitch=.55, base=0, ws='deep')

# ---------------------------------------------------------------------------------------------- Lavaux's wine villages
region('lx', 'lavaux', native=['lavaux'], walls=['#efe6d2', '#e8dcc0', '#f2ead8', '#e0d0b0', '#d8c8a8'], trims=[['#3f5a3a', TILE], ['#7a4a2a', TILE], ['#4a5a6a', TILE]], farm=['fm_fascia', 'fm_vigna', 'fm_muro'], wear=.25)
LX = dict(wall='plaster', rk='tile', ws='shutter', sur='#c8bca8', door='arch', dc='#4a3a2a', base=.4, pitch=.75, out=.7, gab=.5)
reg('lx', 'vigneron', 'house', 11, 11, floors=3, fh=3.0, win_=[1, 3, 3], dw=2.6, extras=('band',), axis='y', _d=LX)
reg('lx', 'maison', 'row', 8, 11, floors=3, fh=3.0, win_=[1, 2, 2], axis='y', _d=LX)
reg('lx', 'villa', 'house', 13, 11, floors=2, fh=3.3, win_=[3, 4], hip=4.5, extras=('balcony', 'quoins'), _d={**LX, 'pitch': .55})
reg('lx', 'pressoir', 'out', 9, 8, win_=0, side_win=1, back_win=0, dw=2.8, role='shed', _d={**LX, 'wall': 'rubble'})
reg('lx', 'caveau', 'centre', 10, 9, floors=2, fh=3.0, win_=[0, 3], extras=('shop', 'awning'), _d=LX)
@model('lx', 'temple', 'centre', 10, 18, 22)
def _(m): church(m, 10, 18, 'plaster', 'tile', tower='front', th=16, spire=5, sur='#c8bca8', dc='#4a3a2a', pitch=.7)

# ---------------------------------------------------------------------------------------------- Salzburg's mountains (the Grossglockner)
region('sb', 'salzburg', native=['glockner'], walls=['#f4f0e6', '#f2ece0', '#ece4d4'], trims=[['#6b4a30', '#5a5e62'], ['#3f5a3a', '#7a3a2a'], ['#7a2a20', '#5a5e62']], farm=['fm_hesje', 'fm_staccionata', 'fm_rotoballe', 'fm_meli'], wear=.12)
SB = dict(wall='plaster', rk='shingle', ws='shutter', sur='#e0d8c8', door='panel', dc='#6b4a30', base=.5, bk='#9a9488', pitch=.42, out=1.1, gab=1.0, edge='#6b4f36', axis='y')
reg('sb', 'hof', 'house', 14, 13, floors=3, fh=2.8, wall='timber', ground='plaster', win_=[3, 4, 4], extras=('gallery', 'flowers'), _d={k: v for k, v in SB.items() if k != 'wall'})
reg('sb', 'haus', 'house', 10, 10, floors=2, fh=2.8, win_=[2, 3], extras=('wbalcony', 'flowers'), _d=SB)
reg('sb', 'pension', 'centre', 15, 12, floors=4, fh=2.8, win_=[3, 5, 5, 5], extras=('wbalcony', 'flowers'), _d=SB)
reg('sb', 'zuhaus', 'row', 9, 11, floors=3, fh=2.8, win_=[2, 3, 3], extras=('flowers',), _d={**SB, 'rk': 'slate'})
@model('sb', 'stadl', 'out', 8, 7, 7, role='shed')
def _(m): barn(m, 8, 7, 3.4, 'timber', 'shingle', pitch=.55)
@model('sb', 'kirche', 'centre', 10, 18, 26)
def _(m): church(m, 10, 18, 'lime', 'slate', tower='front', th=18, spire=7, sur='#d8d0c0', dc='#6b4a30', tcol='#5a6a6a', pitch=.6)
@model('sb', 'kapelle', 'centre', 5, 7, 8)
def _(m): church(m, 5, 7, 'lime', 'shingle', tower='bell', sur='#d8d0c0', dc='#6b4a30', pitch=.8, win_h=1.4)

# ---------------------------------------------------------------------------------------------- Provence (the Ventoux)
region('pv', 'provence', native=['ventoux'], walls=['#e0c8a0', '#e8d4b4', '#d8b890', '#f0e0c4', '#c8a888', '#e8c8a8'], trims=[['#6a8a9a', TILE], ['#8a9a7a', TILE], ['#c8b8a0', TILE], ['#5a7a8a', TILE]], farm=['fm_lavanda', 'fm_alberello', 'fm_ulivi', 'fm_vigna', 'fm_muro'], wear=.4, under={'color': '#b8ac96', 'surface': 2})
PV = dict(wall='plaster', rk='tile', ws='plainsh', sur='#d8ccb4', door='arch', dc='#6a8a9a', base=.3, pitch=.28, out=.5)
reg('pv', 'mas', 'house', 15, 10, floors=2, fh=3.0, win_=[3, 4], _d={**PV, 'wall': 'rubble', 'sur': '#c8bca8'}, chim=((4, -5),))
reg('pv', 'bastide', 'house', 13, 11, floors=3, fh=3.1, win_=[3, 3, 3], hip=4.5, extras=('band',), _d=PV)
reg('pv', 'village', 'row', 7, 10, floors=3, fh=2.9, win_=[1, 2, 2], _d=PV)
reg('pv', 'cabanon', 'out', 5, 4.5, wall='rubble', rk='tile', roof_='mono', mono=.7, win_=0, side_win=0, back_win=0, door='board', dc='#8a9a7a', base=0, role='shed')
reg('pv', 'cave', 'centre', 12, 10, floors=2, fh=3.2, win_=[0, 3], dw=2.6, extras=('shop',), _d=PV)
@model('pv', 'chapelle', 'centre', 7, 12, 11)
def _(m): church(m, 7, 12, 'rubble', 'tile', tower='bell', sur='#c8bca8', dc='#6a5a4a', pitch=.3)
@model('pv', 'borie', 'out', 4, 4, 4, role='woodshed')
def _(m):
    """a dry stone hut, corbelled to a point"""
    n = (12, 8, 6)[m.l]; P = [(0, 2), (1.2, 2), (2.2, 1.7), (3.1, 1.0), (3.7, .3), (3.9, 0)]
    for (z, r), (q, s) in zip(P, P[1:]): [m.face([(math.cos(a) * r, -2 + math.sin(a) * r, z), (math.cos(b) * r, -2 + math.sin(b) * r, z), (math.cos(b) * s, -2 + math.sin(b) * s, q), (math.cos(a) * s, -2 + math.sin(a) * s, q)], (math.cos((a + b) / 2), math.sin((a + b) / 2), .3), '#9a9286', BL) for a, b in ((math.tau * i / n, math.tau * (i + 1) / n) for i in range(n))]
    m.face([(-.4, .02, 0), (.4, .02, 0), (.4, .02, 1.4), (-.4, .02, 1.4)], (0, 1, 0), '#221f1b')

# ---------------------------------------------------------------------------------------------- the Dauphiné Alps (Oisans, Alpe d'Huez)
region('dp', 'dauphine', native=['alpedhuez'], walls=['#c8c0b0', '#d8d0c0', '#b8b0a0', '#e8e0d0'], trims=[['#6b4a30', SLATE], ['#4a5a4a', SLATE], ['#8a8a7a', SLATE]], farm=['fm_staccionata', 'fm_rotoballe', 'fm_muro', 'fm_meli'], wear=.35, under={'color': '#9a9488', 'surface': 2})
DP = dict(wall='rubble', rk='slate', ws='case', trim='#6b4a30', tp=2, sur='#b8b0a0', door='board', dc='#6b4a30', base=0, pitch=.85, out=.4, gab=.3, axis='y')
reg('dp', 'ferme', 'house', 12, 11, floors=2, fh=2.9, win_=[2, 3], dw=2.4, extras=('wbalcony',), _d=DP)
reg('dp', 'maison', 'house', 9, 9, floors=2, fh=2.9, win_=[2, 2], _d={**DP, 'wall': 'plaster', 'ws': 'plainsh', 'sur': '#e0d8c8'})
reg('dp', 'village', 'row', 8, 11, floors=3, fh=2.9, win_=[1, 2, 2], _d={**DP, 'wall': 'plaster', 'ws': 'plainsh', 'sur': '#e0d8c8'})
reg('dp', 'chalet', 'house', 11, 10, floors=3, fh=2.7, ground='rubble', wall='timber', win_=[2, 3, 3], extras=('wbalcony', 'flowers'), _d={k: v for k, v in DP.items() if k != 'wall'} | {'pitch': .5, 'out': .9})
reg('dp', 'grange', 'out', 10, 9, win_=0, side_win=0, back_win=0, dw=3.0, role='shed', _d=DP)
@model('dp', 'eglise', 'centre', 10, 18, 22)
def _(m): church(m, 10, 18, 'rubble', 'slate', tower='front', th=15, spire=6, sur='#b8b0a0', dc='#6b4a30', pitch=.8)
reg('dp', 'auberge', 'centre', 13, 11, floors=3, fh=2.9, win_=[2, 4, 4], extras=('awning', 'shop'), _d={**DP, 'wall': 'plaster', 'ws': 'plainsh', 'sur': '#e0d8c8'})

# ---------------------------------------------------------------------------------------------- northern France (the Pévèle, Roubaix)
region('nf', 'flanders', native=['roubaix'], walls=['#ffffff', '#f0e8e0', '#ffffff', '#e8e0d8'], trims=[['#f2eee4', '#7a3a2a'], ['#3f4a3a', '#4a4e52'], ['#6a2a20', '#7a3a2a']], farm=['fm_mais', 'fm_rotoballe', 'fm_balle', 'fm_meli'], wear=.5)
NF = dict(wall='brick', rk='tile', rc='#9a4a32', ws='frame', sur='#e8e0d0', door='panel', dc='#3f4a3a', base=.35, bk='#5a5650', pitch=.85, out=.3, gab=.15, trim='#f2eee4')
reg('nf', 'maison', 'house', 10, 8, win_=3, gw=True, chim=((3.5, -4),), _d=NF)
reg('nf', 'rangee', 'row', 6, 10, floors=2, fh=2.8, win_=[1, 2], _d=NF)
reg('nf', 'bourgeoise', 'house', 11, 10, floors=2, fh=3.1, win_=[2, 3], extras=('band',), hip=3, _d={**NF, 'rc': '#4a4e52', 'rk': 'slate'})
@model('nf', 'ferme', 'house', 22, 9, 8, ell=1)
def _(m):
    """a farm round its yard: the house, a barn at right angles"""
    house(m, 14, 9, win_=4, gw=True, chim=((-4, -4.5),), **NF); B = (7, 13, -20, 0); vol(m, B, 3.6, 'brick', {'f': [O(0, .02, 2.6, 3.0, d=.2, door=1)], 'l': openings(20, 4, 1.8, .8, .6, .2)}, h=2.5, axis='y', out=.3, gab=.15, rk='tile', rc='#9a4a32', base=.3, bk='#5a5650')
    with side(m, B, 'f'): m.box(-1.3, 1.3, -.2, -.14, .02, 3.0, '#3f4a3a', WD)
reg('nf', 'estaminet', 'centre', 10, 10, floors=2, fh=3.0, win_=[0, 3], extras=('shop', 'awning'), _d=NF)
reg('nf', 'hangar', 'out', 12, 9, wall='iron', rk='tin', win_=0, side_win=0, back_win=0, dw=4, pitch=.25, door='board', base=.2, role='garage')
@model('nf', 'eglise', 'centre', 12, 24, 30)
def _(m): church(m, 12, 24, 'brick', 'slate', tower='front', th=18, spire=9, sur='#c8bca8', dc='#3f4a3a', pitch=.9, tcol='#4a4e52')

# ---------------------------------------------------------------------------------------------- the Basque Country (Jaizkibel)
region('bq', 'basque', native=['jaizkibel'], walls=['#f6f3ea', '#f4f0e6', '#f2ece0'], trims=[['#7a2a20', TILE], ['#2e5a3a', TILE], ['#2f4a6a', TILE]], farm=['fm_meli', 'fm_terraplen', 'fm_rotoballe', 'fm_alambre' if 0 else 'fm_staccionata'], wear=.15)
BQ = dict(wall='white', rk='tile', ws='plainsh', sur='#d8d0c0', door='arch', dc=W_, tp=2, base=.5, bk='#9a9488', pitch=.36, out=.7, gab=.5, axis='y')
def frame_(W, H):
    def f(m):
        if m.l == 2: return
        with side(m, (-W / 2, W / 2, -12, 0), 'f'):
            for x in (-W / 2 + .1, -W / 4, W / 4, W / 2 - .1): m.box(x - .09, x + .09, 0, .06, 2.9, H, W_, WD, paint=2, skip='b')
            for z in (2.9, H - .1): m.box(-W / 2, W / 2, 0, .06, z - .09, z + .09, W_, WD, paint=2, skip='b')
    return f
reg('bq', 'caserio', 'house', 14, 12, floors=3, fh=2.9, win_=[2, 3, 3], dw=2.2, extras=('wbalcony', 'quoins'), fn=frame_(14, 8.6), _d=BQ)
reg('bq', 'etxea', 'house', 10, 10, floors=2, fh=2.9, win_=[2, 3], extras=('wbalcony',), fn=frame_(10, 5.7), _d=BQ)
reg('bq', 'herria', 'row', 8, 11, floors=3, fh=2.9, win_=[1, 2, 2], extras=('balcony',), _d=BQ)
reg('bq', 'borda', 'out', 8, 7, wall='rubble', rk='tile', win_=0, side_win=0, back_win=0, dw=2.2, door='board', dc='#5a4030', pitch=.4, base=0, axis='y', role='shed')
reg('bq', 'sagardotegi', 'centre', 12, 14, floors=2, fh=3.2, win_=[1, 3], dw=2.8, extras=('quoins',), fn=frame_(12, 6.3), _d=BQ)
@model('bq', 'eliza', 'centre', 12, 22, 22)
def _(m): church(m, 12, 22, 'stone', 'tile', tower='front', th=18, sur='#a8a090', dc='#4a3424', wk=('#a8a090', BL, 0, None), pitch=.35)
@model('bq', 'fronton', 'centre', 10, 30, 10)
def _(m):
    """the pelota wall: the village's square ends in it"""
    m.box(-5, 5, -.8, 0, -.5, 9.5, '#f2ece0', PL); m.face([(-4.9, .01, .9), (4.9, .01, .9), (4.9, .01, 1.0), (-4.9, .01, 1.0)], (0, 1, 0), '#7a2a20'); m.box(-5.2, 5.2, -1.0, .2, 9.5, 9.7, '#a8a090', GR); m.box(-5, -4.2, -30, 0, -.5, 6, '#f2ece0', PL)
    m.face([(-4.2, 0, .02), (5, 0, .02), (5, -30, .02), (-4.2, -30, .02)], Z, '#9a9690', GR)

# ---------------------------------------------------------------------------------------------- Asturias (the Angliru)
region('at', 'asturias', native=['angliru'], walls=['#f2eee4', '#e8dcc4', '#d8c8a8', '#f0e0c8', '#e0c8b0'], trims=[['#6b4a30', TILE], ['#2e5a3a', TILE], ['#f2eee4', TILE]], farm=['fm_terraplen', 'fm_meli', 'fm_rotoballe', 'fm_muro'], wear=.3, under={'color': '#9a9488', 'surface': 2})
AT = dict(wall='plaster', rk='tile', ws='case', trim='#6b4a30', tp=2, sur='#c8c0b0', door='board', dc=W_, base=.5, bk='#9a9488', pitch=.4, out=.6)
def galeria(W, fh):
    def f(m):
        with side(m, (-W / 2, W / 2, -12, 0), 'f'):
            m.box(-W / 2 + .5, W / 2 - .5, 0, 1.2, fh - .12, fh, '#6b4f36', WD); B = (-W / 2 + .5, W / 2 - .5, 0, 1.2); vol(m, B, fh + 2.4, ('#f2eee4', WD, 0, None), {'b': [O(x, fh + .9, 1.1, 1.4, d=.05) for x in [-W / 2 + 1.4 + i * 1.25 for i in range(int((W - 2) / 1.25))]]}, base=0, z0=fh, skip='f')
            [glazing(m, O(-x, fh + .9, 1.1, 1.4, d=.05), 1.2, W_, 2, 2, 0, False) for x in [-W / 2 + 1.4 + i * 1.25 for i in range(int((W - 2) / 1.25))]]; slab(m, [(-W / 2 + .4, 1.4, fh + 2.35), (W / 2 - .4, 1.4, fh + 2.35), (W / 2 - .4, 0, fh + 2.6), (-W / 2 + .4, 0, fh + 2.6)], .06, TILE, T.TI, 0)
    return f
reg('at', 'casona', 'house', 13, 11, floors=2, fh=3.0, win_=[3, 2], hip=4, extras=('quoins',), fn=galeria(13, 3.0), _d=AT)
reg('at', 'casa', 'house', 9, 8, floors=2, fh=2.8, win_=[1, 2], extras=('wbalcony',), _d={**AT, 'wall': 'rubble', 'sur': '#a8a090'})
reg('at', 'aldea', 'row', 8, 10, floors=2, fh=2.9, win_=[2, 2], extras=('wbalcony',), _d=AT)
@model('at', 'horreo', 'out', 6, 6, 7, role='shed')
def _(m): granary(m, 6, 6, 2.4, 1.8, ('#7a5a3a', WD, 0, None), 'tile', pitch=.5, axis='x')
reg('at', 'cuadra', 'out', 9, 7, wall='rubble', rk='tile', win_=0, side_win=1, back_win=0, dw=2.0, door='board', dc='#5a4030', pitch=.4, base=0, role='woodshed')
reg('at', 'chigre', 'centre', 10, 10, floors=2, fh=3.0, win_=[0, 3], extras=('shop', 'wbalcony'), _d=AT)
@model('at', 'capilla', 'centre', 7, 11, 11)
def _(m): church(m, 7, 11, 'lime', 'tile', tower='bell', sur='#c8c0b0', dc='#6b4a30', pitch=.4)

# ---------------------------------------------------------------------------------------------- Mallorca's mountains (Sa Calobra, the Tramuntana)
region('ml', 'mallorca', native=['sacalobra'], walls=['#c8b08a', '#d8c09a', '#b8a080', '#e0d0b0'], trims=[['#3f6a3a', TILE], ['#4a6a4a', TILE], ['#5a7a5a', TILE]], farm=['fm_fascia', 'fm_ulivi', 'fm_agrumi', 'fm_muro'], wear=.5, under={'color': '#a89880', 'surface': 2})
ML = dict(wall='rubble', rk='tile', ws='plainsh', sur='#c8b898', door='arch', dc='#3f6a3a', tp=2, base=0, pitch=.3, out=.4)
reg('ml', 'possessio', 'house', 16, 11, floors=2, fh=3.2, win_=[3, 5], dw=2.4, _d=ML)
reg('ml', 'casa', 'house', 9, 9, floors=2, fh=2.9, win_=[1, 2], extras=('porch',), _d=ML)
reg('ml', 'poble', 'row', 7, 10, floors=3, fh=2.9, win_=[1, 2, 2], _d={**ML, 'wall': 'plaster'})
reg('ml', 'caseta', 'out', 5, 4, roof_='mono', mono=.6, win_=0, side_win=0, back_win=0, door='board', role='shed', _d={k: v for k, v in ML.items() if k != 'door'})
@model('ml', 'moli', 'out', 5, 5, 11, role='woodshed')
def _(m):
    """a stone windmill, its sails"""
    n = (14, 8, 6)[m.l]; m.bar((0, -2.5, -.3), (0, -2.5, 7.0), 2.2, '#c8b08a', n, 1.8, BL); m.l < 2 and m.ball((0, -2.5, 7.0), 1.85, '#9a8a70', .6, n, 3)
    for i in range(4): a = math.tau * i / 4 + .4; m.box(-.06, .06, -.55, -.45, 7.0, 7.0, '#6a5a4a', WD); m.line([(0, -.45, 7.0), (math.cos(a) * 4.2, -.45, 7.0 + math.sin(a) * 4.2)], .06, '#6a5a4a', 4, mat=WD); m.face([(math.cos(a) * 1.0 - math.sin(a) * .1, -.42, 7 + math.sin(a) * 1.0 + math.cos(a) * .1), (math.cos(a) * 4.1 - math.sin(a) * .1, -.42, 7 + math.sin(a) * 4.1 + math.cos(a) * .1), (math.cos(a) * 4.1 + math.sin(a) * .7, -.42, 7 + math.sin(a) * 4.1 - math.cos(a) * .7), (math.cos(a) * 1.0 + math.sin(a) * .7, -.42, 7 + math.sin(a) * 1.0 - math.cos(a) * .7)], (0, 1, 0), '#e8e0d0', IR)
    m.face([(-.5, -.25, 0), (.5, -.25, 0), (.5, -.25, 2.0), (-.5, -.25, 2.0)], (0, 1, 0), '#3f6a3a', WD)
reg('ml', 'celler', 'centre', 11, 10, floors=2, fh=3.2, win_=[0, 3], extras=('shop', 'awning'), _d={**ML, 'wall': 'plaster'})
@model('ml', 'esglesia', 'centre', 11, 20, 22)
def _(m): church(m, 11, 20, 'stone', 'tile', tower='side', th=17, sur='#c8b898', dc='#4a3424', wk=('#c8b08a', BL, 0, None), pitch=.3)

# ---------------------------------------------------------------------------------------------- the Cyclades (Santorini)
region('ck', 'cyclades', native=['santorini'], walls=['#ffffff', '#fbfbf6', '#ffffff', '#f6f2e6', '#ffffff', '#f2e6d0', '#e8a080'], trims=[['#2f6aa8', '#2f6aa8'], ['#1f5a9a', '#2a5a9a'], ['#3a8a6a', '#2f6aa8'], ['#a83a2a', '#2f6aa8']], farm=['fm_alberello', 'fm_muro', 'fm_ulivi'], wear=.05, under={'color': '#d8d0c0', 'surface': 2})
CK = dict(wall='white', roof_='flat', ws='plainsh', sur='#ffffff', tp=2, door='board', dc=W_, base=.2, bk='#ffffff', par=.35, trim=W_)
reg('ck', 'kyvos', 'house', 8, 8, win_=2, _d=CK)
reg('ck', 'diplo', 'house', 9, 9, floors=2, fh=2.8, win_=[1, 2], extras=('stair',), _d=CK)
reg('ck', 'tholos', 'house', 7, 9, H=3.6, win_=1, extras=('dome',), door='arch', _d={k: v for k, v in CK.items() if k != 'door'})
reg('ck', 'skala', 'row', 7, 10, floors=2, fh=2.7, win_=[1, 2], extras=('balcony',), _d=CK)
reg('ck', 'kafeneio', 'centre', 10, 9, win_=0, extras=('shop', 'awning'), _d=CK)
@model('ck', 'ekklisia', 'centre', 8, 12, 12)
def _(m): house(m, 8, 12, win_=0, side_win=2, H=4.6, extras=('dome',), door='arch', **{k: v for k, v in CK.items() if k != 'door'}); bell(m, 2.4, 0, 4.6, 1.8, 2.2, W_, 1)
@model('ck', 'peristeriona', 'out', 5, 5, 7, role='shed')
def _(m):
    """a dovecote: its upper walls a lattice of stone triangles"""
    house(m, 5, 5, H=6, win_=0, side_win=0, back_win=0, **CK)
    if m.l < 2:
        for k in 'fblr':
            with side(m, (-2.5, 2.5, -5, 0), k):
                for j in range(3):
                    for i in range(5): x = -2 + i * 1.0; z = 3.5 + j * .7; m.face([(x - .25, .02, z), (x + .25, .02, z), (x, .02, z + .45)], (0, 1, 0), '#2a2622'); m.face([(x - .35, .03, z - .08), (x + .35, .03, z - .08), (x + .35, .03, z - .02), (x - .35, .03, z - .02)], (0, 1, 0), '#d8d0c0', GR)

# ---------------------------------------------------------------------------------------------- the Greek mainland's villages (Meteora, Olympus)
region('gm', 'greekvillage', native=['meteora', 'olympus'], walls=['#c8bca8', '#b8ac98', '#f2ece0', '#e8dcc8', '#d8c8b0'], trims=[['#6b4a30', TILE], ['#3a5a6a', TILE], ['#7a2a20', TILE]], farm=['fm_ulivi', 'fm_alberello', 'fm_muro', 'fm_balle'], wear=.4, under={'color': '#a8a090', 'surface': 2})
GM = dict(wall='rubble', rk='tile', ws='case', trim='#6b4a30', tp=2, sur='#b8ac98', door='board', dc='#6b4a30', base=0, pitch=.35, out=.7)
reg('gm', 'archontiko', 'house', 12, 10, floors=3, fh=2.9, ground='rubble', wall='plaster', win_=[1, 3, 4], hip=4, extras=('wbalcony',), _d={k: v for k, v in GM.items() if k != 'wall'})
reg('gm', 'spiti', 'house', 9, 8, floors=2, fh=2.8, win_=[1, 2], extras=('wbalcony',), _d=GM)
reg('gm', 'petrino', 'house', 8, 7, win_=2, _d={**GM, 'rk': 'stone', 'pitch': .45})
reg('gm', 'chorio', 'row', 8, 10, floors=2, fh=2.9, win_=[2, 2], extras=('balcony',), _d={**GM, 'wall': 'plaster', 'ws': 'plainsh'})
reg('gm', 'apothiki', 'out', 6, 5, win_=0, side_win=0, back_win=0, dw=1.4, role='shed', _d={**GM, 'pitch': .3})
reg('gm', 'kafeneio', 'centre', 10, 10, floors=2, fh=3.0, win_=[0, 3], extras=('shop', 'awning', 'wbalcony'), _d={**GM, 'wall': 'plaster', 'ws': 'plainsh'})
@model('gm', 'ekklisia', 'centre', 10, 16, 13)
def _(m): church(m, 10, 16, 'rubble', 'tile', tower='side', th=11, sur='#b8ac98', dc='#6b4a30', pitch=.35, dome=False)

# ---------------------------------------------------------------------------------------------- Athens and Attica (the Marathon road)
region('ah', 'attica', native=['athens'], walls=['#f2ece0', '#e8dcc8', '#f0e6d0', '#e0d0b8', '#d8d4cc', '#ece0c8'], trims=[['#4a6a5a', TILE], ['#8a6a4a', TILE], ['#3a4a5a', TILE]], farm=['fm_ulivi', 'fm_alberello', 'fm_agrumi', 'fm_muro'], wear=.25, under={'color': '#9a9690', 'surface': 2})
AH = dict(wall='plaster', roof_='flat', ws='frame', sur='#e8e4dc', door='panel', dc='#4a4a4a', base=.3, par=.9, trim='#e8e4dc')
def tents(W, H):
    def f(m):
        if m.l == 2: return
        with side(m, (-W / 2, W / 2, -12, 0), 'f'): [slab(m, [(x - 1.4, 1.5, H - .5), (x + 1.4, 1.5, H - .5), (x + 1.4, .05, H), (x - 1.4, .05, H)], .02, '#d8c890' if i % 2 else '#7a9a6a', IR, 0) for i, x in enumerate((-W / 4, W / 4))]
        [m.bar((x, -2, H + .9), (x, -2, H + 1.8), .014, '#6a4030', 3) for x in (-W / 2 + .3, W / 2 - .3)]
    return f
reg('ah', 'polykatoikia', 'row', 12, 14, floors=4, fh=3.0, win_=[1, 3, 3, 3], extras=('balcony',), fn=lambda m: [tents(12, z)(m) for z in (5.6, 8.6, 11.6)], _d=AH)
reg('ah', 'monokatoikia', 'house', 10, 10, floors=2, fh=3.0, win_=[2, 3], extras=('balcony',), fn=tents(10, 5.6), _d=AH)
reg('ah', 'keramidi', 'house', 10, 9, win_=3, roof_='hip', rk='tile', pitch=.35, extras=('veranda',), _d={k: v for k, v in AH.items() if k not in ('roof_', 'par')})
reg('ah', 'neoklassiko', 'house', 11, 10, floors=2, fh=3.4, win_=[3, 3], ww=1.0, wh=2.0, extras=('balcony', 'band', 'quoins'), roof_='hip', rk='tile', pitch=.3, _d={k: v for k, v in AH.items() if k not in ('roof_', 'par', 'ws')}, ws='plainsh')
reg('ah', 'magazi', 'centre', 12, 12, floors=2, fh=3.4, win_=[0, 3], extras=('shop', 'awning'), _d=AH)
reg('ah', 'apothiki', 'out', 6, 5, roof_='flat', win_=0, side_win=0, back_win=0, dw=2.6, door='board', dc='#6a6a66', role='garage', _d={k: v for k, v in AH.items() if k not in ('door', 'dc')})
@model('ah', 'periptero', 'centre', 2.6, 2.2, 3.2)
def _(m):
    """the kiosk on the pavement: papers, drinks, a striped roof"""
    m.box(-1.1, 1.1, -1.9, -.3, -.2, 2.3, '#3a5a4a', IR); m.box(-1.3, 1.3, -2.1, -.1, 2.3, 2.5, '#e8e0d0', IR); m.box(-1.0, 1.0, -.31, -.25, .9, 2.1, '#d8c890', IR, glow=.15); [m.box(-1.0 + .4 * i, -.7 + .4 * i, -.28, -.2, 1.0, 1.8, c, IR) for i, c in enumerate(('#c0392b', '#2e6a9a', '#e0b020', '#2e8a4a', '#e8e0d0'))] if m.l < 2 else None; m.box(-.5, .5, -.3, .5, 0, .9, '#c8c8c0', IR, gloss=.3)
@model('ah', 'ekklisia', 'centre', 12, 16, 15)
def _(m): church(m, 12, 16, 'brick', 'tile', tower='none', dome=True, sur='#d8c8a8', dc='#5a3a26', pitch=.3)

# ---------------------------------------------------------------------------------------------- the Norwegian fjords (Trollstigen, Geiranger, the Atlantic Road)
region('fj', 'fjords', native=['trollstigen', 'dalsnibba', 'atlantic'], walls=['#9a3428', '#f2efe6', '#e8d490', '#a83a2a', '#ece8dd', '#4a4a44', '#d8c088'], trims=[['#f2efe6', '#3a3c3e'], ['#f2efe6', '#5a2a22'], ['#2a2a28', '#3a3c3e']], farm=['fm_hesje', 'fm_rotoballe', 'fm_staccionata', 'fm_muro'], wear=.1)
FJ = dict(wall='paintboard', rk='slate', ws='sash', trim='#f2efe6', door='panel', dc=W_, tp=0, base=.6, bk='#8f8a80', pitch=.75, out=.45, corner='#f2efe6')
reg('fj', 'hus', 'house', 10, 8, floors=2, fh=2.8, win_=[3, 3], gw=True, extras=('porch',), chim=((0, -4),), _d=FJ)
reg('fj', 'sveitser', 'house', 10, 9, floors=2, fh=2.9, win_=[2, 3], axis='y', extras=('wbalcony',), _d={**FJ, 'out': .9, 'gab': .8, 'pitch': .6})
reg('fj', 'enebolig', 'house', 11, 9, floors=1, win_=3, extras=('veranda',), _d={**FJ, 'pitch': .5, 'rk': 'flat' if 0 else 'slate'})
reg('fj', 'hytte', 'house', 6, 6, rk='turf', wall='log', ws='case', trim='#e8e4d8', door='board', dc='#4a3424', pitch=.45, out=.4, base=.5, bk='#8f8a80', win_=1)
@model('fj', 'laave', 'out', 12, 14, 10, role='shed')
def _(m):
    """the barn: a ramp to its upper floor"""
    barn(m, 12, 14, 5.0, 'redboard', 'slate', pitch=.75, base=.8, bk='#8f8a80'); m.face([(-1.8, 5, -.3), (1.8, 5, -.3), (1.8, 0, 2.0), (-1.8, 0, 2.0)], (0, .5, 1), '#6a5a48', WD); m.box(-2, 2, -.2, 1.0, -.5, 2.0, '#8f8a80', BL, skip='u')
@model('fj', 'stabbur', 'out', 5, 5, 7, role='woodshed')
def _(m): granary(m, 5, 5, 2.6, 1.0, 'log', 'turf', stones=False, pitch=.6)
reg('fj', 'landhandel', 'centre', 12, 10, floors=2, fh=3.0, win_=[0, 4], extras=('shop',), _d=FJ)
@model('fj', 'kirke', 'centre', 9, 18, 22)
def _(m): church(m, 9, 18, ('#f2efe6', IR, 0, .2), 'slate', tower='front', th=12, spire=8, sur='#e8e4d8', dc='#7a2a20', pitch=.8, arch=False)

# ---------------------------------------------------------------------------------------------- Lofoten
region('lf', 'lofoten', native=['lofoten'], walls=['#9a3428', '#a83a2a', '#e8d490', '#f2efe6', '#8a2e24'], trims=[['#f2efe6', '#3a3c3e'], ['#f2efe6', '#2a2a28']], farm=['fm_hesje', 'fm_staccionata', 'fm_rotoballe'], wear=.1)
reg('lf', 'rorbu', 'house', 7, 9, lift=1.6, wall='redboard', rk='turf', ws='sash', trim='#f2efe6', door='panel', dc='#f2efe6', pitch=.65, axis='y', win_=1, side_win=1, base=0, corner='#f2efe6')
reg('lf', 'hus', 'house', 9, 8, floors=2, fh=2.7, win_=[2, 3], gw=True, chim=((0, -4),), _d=FJ)
reg('lf', 'brygge', 'centre', 10, 14, floors=2, fh=3.0, lift=1.4, wall='paintboard', rk='slate', ws='sash', trim='#f2efe6', door='board', dc=W_, pitch=.8, axis='y', win_=[1, 2], dw=2.0, base=0)
@model('lf', 'hjell', 'yard', 10, 4, 4.5, role='washing')
def _(m):
    """the racks where cod hangs to dry"""
    for x in (-4.8, -1.6, 1.6, 4.8): [m.bar((x, y, -.3), (x, y, 4.0), .06, '#7a6a56', 4, mat=WD) for y in (-1.6, 1.6)]; m.bar((x, -1.6, 3.4), (x, 1.6, 4.1), .05, '#7a6a56', 4, mat=WD)
    [m.bar((-5, y, z), (5, y, z), .04, '#8a7a62', 4, mat=WD) for y, z in ((-1.2, 3.5), (0, 3.7), (1.2, 3.95))]
    if m.l < 2: [m.box(x - .07, x + .07, y - .04, y + .04, z - .9, z - .05, '#c8b898', IR) for y, z in ((-1.2, 3.5), (0, 3.7), (1.2, 3.95)) for x in [-4.6 + .32 * i for i in range(29)]]
reg('lf', 'naust', 'out', 6, 9, wall='redboard', rk='slate', win_=0, side_win=0, back_win=0, dw=3.0, pitch=.8, axis='y', door='board', base=.3, role='garage')

# ---------------------------------------------------------------------------------------------- the Isle of Man (Snaefell)
region('im', 'manx', native=['isleofman', 'snaefell'], walls=['#f6f3ea', '#f2ede2', '#ece4d4', '#dcd4c4'], trims=[['#2a2a28', SLATE], ['#3f5a3a', SLATE], ['#7a2a20', SLATE]], farm=['fm_terraplen', 'fm_rotoballe', 'fm_muro', 'fm_balle'], wear=.25, under={'color': '#8f8a80', 'surface': 2})
IM = dict(wall='lime', rk='slate', ws='sash', trim='#f2eee4', door='panel', dc='#2a2a28', base=.3, pitch=.75, out=.2, gab=.1)
reg('im', 'cottage', 'house', 10, 6, win_=2, chim=((-4.6, -3), (4.6, -3)), _d=IM)
reg('im', 'farmhouse', 'house', 11, 8, floors=2, fh=2.8, win_=[2, 3], chim=((-5.1, -4), (5.1, -4)), extras=('porch',), _d=IM)
reg('im', 'terrace', 'row', 6, 9, floors=2, fh=2.8, win_=[1, 1], chim=((0, -4.5),), _d={**IM, 'wall': 'plaster'})
reg('im', 'villa', 'house', 11, 10, floors=2, fh=3.1, win_=[2, 3], extras=('band',), hip=3, chim=((-3, -5),), _d={**IM, 'wall': 'plaster', 'pitch': .55})
reg('im', 'byre', 'out', 9, 6, wall='rubble', rk='slate', win_=0, side_win=1, back_win=0, dw=2.0, pitch=.6, door='board', dc='#5a4030', base=0, role='shed')
reg('im', 'shop', 'centre', 8, 10, floors=2, fh=3.0, win_=[0, 2], extras=('shop',), chim=((0, -5),), _d={**IM, 'wall': 'plaster'})
@model('im', 'chapel', 'centre', 8, 14, 11)
def _(m): church(m, 8, 14, 'lime', 'slate', tower='bell', sur='#c8c0b0', dc='#2a2a28', pitch=.8)

# ---------------------------------------------------------------------------------------------- the Pyrenees (the Tourmalet) [toolbox regions, 21 Dec 2026]
region('py', 'pyrenees', native=['tourmalet'], walls=['#8f8a80', '#9a9488', '#a8a296', '#e8e2d4', '#857f76'], trims=[['#4a3a2a', SLATE], ['#5a6a5a', SLATE], ['#7a3a2a', SLATE], ['#8a8a7a', SLATE]], farm=['fm_staccionata', 'fm_rotoballe', 'fm_muro', 'fm_meli'], wear=.35, under={'color': '#8f8a80', 'surface': 2})
PY = dict(wall='rubble', rk='slate', ws='case', trim='#4a3a2a', tp=2, sur='#a8a296', door='board', dc='#4a3a2a', base=0, pitch=.95, out=.35, gab=.25, axis='y')
reg('py', 'maison', 'house', 10, 9, floors=2, fh=2.8, win_=[2, 3], _d=PY)
reg('py', 'ferme', 'house', 13, 11, floors=2, fh=2.9, win_=[2, 3], dw=2.4, chim=((3, -4),), _d=PY)
reg('py', 'chaulee', 'house', 9, 9, floors=2, fh=2.8, win_=[2, 2], _d={**PY, 'wall': 'lime', 'sur': '#e8e2d4'})
reg('py', 'bourg', 'row', 8, 11, floors=3, fh=2.8, win_=[1, 2, 2], extras=('balcony',), _d={**PY, 'wall': 'plaster', 'ws': 'plainsh', 'sur': '#e0dace'})
reg('py', 'grange', 'out', 9, 8, win_=0, side_win=0, back_win=0, dw=2.8, role='shed', _d={**PY, 'pitch': 1.05})
@model('py', 'eglise', 'centre', 10, 18, 22)
def _(m): church(m, 10, 18, 'rubble', 'slate', tower='front', th=16, spire=7, sur='#a8a296', dc='#4a3a2a', pitch=.9)
reg('py', 'auberge', 'centre', 12, 10, floors=3, fh=2.9, win_=[2, 4, 4], extras=('awning', 'shop'), _d={**PY, 'wall': 'plaster', 'ws': 'plainsh', 'sur': '#e0dace'})

# ---------------------------------------------------------------------------------------------- the Southern Carpathians (the Transfăgărășan's north foot) [toolbox regions, 21 Dec 2026]
region('ro', 'carpathia', native=['transfagarasan'], walls=['#e8d8a8', '#a8c0d0', '#d8e0c0', '#f0e4d0', '#e0c8a8', '#c8d0d8'], trims=[['#5a4030', TILE], ['#3f5a3a', TILE], ['#6a3a2a', TILE], ['#4a5a6a', TILE]], farm=['fm_staccionata', 'fm_rotoballe', 'fm_pagliaio', 'fm_meli', 'fm_mais'], wear=.3, under={'color': '#b8ac96', 'surface': 2})
RO = dict(wall='plaster', rk='tile', ws='case', trim='#5a4030', tp=2, sur='#f2ece0', door='panel', dc='#5a4030', base=.5, bk='#9a9488', pitch=.85, out=.4, gab=.35, axis='y')
reg('ro', 'casa', 'house', 8, 13, floors=1, fh=3.0, win_=[2], extras=('band',), _d=RO)
reg('ro', 'gospodarie', 'house', 9, 15, floors=2, fh=2.9, win_=[2, 2], _d=RO)
reg('ro', 'sat', 'row', 8, 12, floors=1, fh=3.1, win_=[2], extras=('band',), _d=RO)
reg('ro', 'cabana', 'house', 9, 8, floors=2, fh=2.7, ground='rubble', wall='timber', win_=[2, 2], extras=('wbalcony',), _d={k: v for k, v in RO.items() if k != 'wall'} | {'rk': 'shingle', 'pitch': .7})
@model('ro', 'sura', 'out', 10, 8, 7.5, role='shed')
def _(m): barn(m, 10, 8, 3.6, 'timber', 'tile', pitch=.8)
@model('ro', 'biserica', 'centre', 10, 20, 26)
def _(m): church(m, 10, 20, 'lime', 'tile', tower='front', th=20, spire=8, sur='#e8e2d4', dc='#5a4030', tcol='#5a6a6a', pitch=.7)
reg('ro', 'magazin', 'centre', 10, 10, floors=1, fh=3.2, win_=[0], extras=('shop', 'awning'), _d={**RO, 'axis': 'x'})
@model('ro', 'curte', 'house', 18, 9, 8, ell=1)
def _(m):
    """a Saxon farm round its yard: the house to the street, the timber barn back along the yard [toolbox regions, 21 Dec]"""
    house(m, 12, 9, floors=1, fh=3.1, win_=3, extras=('band',), **{**RO, 'axis': 'x'}); B = (6, 12, -18, 0); vol(m, B, 3.8, 'timber', {'f': [O(0, .02, 2.8, 3.0, d=.2, door=1)], 'l': openings(18, 3, 1.8, .8, .6, .2)}, h=2.8, axis='y', out=.4, gab=.2, rk='tile', rc='#9a4a32', base=.4, bk='#8a8478')
reg('ro', 'conac', 'house', 15, 12, floors=2, fh=3.1, win_=[4, 5], extras=('band', 'quoins'), _d={**RO, 'axis': 'x', 'pitch': .7})
reg('ro', 'grajd', 'out', 16, 9, wall='timber', ground='rubble', rk='tile', win_=0, side_win=0, back_win=0, dw=3.2, door='board', pitch=.75, base=.4, role='shed')
reg('ro', 'bloc', 'row', 20, 11, floors=3, fh=2.8, win_=[5, 5, 5], rare=.25, _d={**RO, 'axis': 'x', 'pitch': .35, 'ws': 'plainsh', 'sur': '#e8e4dc'})

# ---------------------------------------------------------------------------------------------- Campania (the Amalfi Coast) [toolbox regions, 21 Dec 2026]
region('cm', 'campania', native=['amalfi'], walls=['#f2e0b0', '#f0c8a0', '#f6f0e0', '#e8b8a0', '#f4d8c0', '#ffffff', '#e8d0a0'], trims=[['#3f6a3a', TILE], ['#2f5a7a', TILE], ['#6a4a30', TILE], ['#f2efe6', TILE]], farm=['fm_fascia', 'fm_agrumi', 'fm_vigna', 'fm_muro'], wear=.25, under={'color': '#c8b8a0', 'surface': 2})
CM = dict(wall='plaster', roof_='flat', ws='shutter', sur='#f6f0e0', door='arch', dc='#3f6a3a', base=.3, bk='#c8bca8', par=.4)
reg('cm', 'casa', 'house', 9, 8, floors=2, fh=3.0, win_=[2, 2], extras=('balcony',), _d=CM)
reg('cm', 'villa', 'house', 12, 10, floors=3, fh=3.2, win_=[2, 3, 3], extras=('balcony', 'band'), _d=CM)
reg('cm', 'volta', 'house', 8, 8, H=4.4, win_=1, extras=('dome',), _d=CM)
reg('cm', 'scala', 'row', 7, 10, floors=3, fh=3.0, win_=[1, 2, 2], extras=('balcony',), _d=CM)
reg('cm', 'limonaia', 'out', 8, 6, H=2.6, win_=0, side_win=0, back_win=0, door='board', role='shed', _d={**CM, 'wall': 'rubble', 'sur': '#b8ac96'})
@model('cm', 'chiesa', 'centre', 11, 20, 22)
def _(m): church(m, 11, 20, 'white', 'tile', tower='side', th=17, dome=True, sur='#f6f0e0', dc='#3f6a3a', pitch=.3)
reg('cm', 'bottega', 'centre', 9, 10, floors=2, fh=3.2, win_=[0, 2], extras=('shop', 'awning'), _d=CM)

if __name__ == '__main__':
    only = sys.argv[1:]; NOTE = 'tools/blender/homes/homes_eu.py'
    for k in INFO:
        if not only or k in only: write(k, f'{INFO[k]["name"]}: {NOTE}')
    listed()

"""South America: coffee country, the Cauca valley, Santander, the Caribbean coast, the Sacred Valley, the altiplano, the Yungas. [building sets, 20 Dec 2026]
    python3 tools/blender/homes/homes_sa.py [set …]      → models/homes/homes-<set>.json      (Patagonia: homes_pt.py)
From general knowledge of how these places are built, not from a survey."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
GREEN = ('#4f6a38', '#5d7a42', '#3f5a30', '#66803f')
BRIGHT = [['#2f6a9a', '#a5694a'], ['#c0392b', '#a5694a'], ['#2e8b57', '#a5694a'], ['#e0a020', '#a5694a'], ['#7a3f9a', '#a5694a'], ['#1f9a9a', '#a5694a']]

# ---------------------------------------------------------------------------------------------- coffee country (Salento, Filandia, Herveo)
region('cf', 'coffee', native=['cocora', 'letras'], walls=['#f4f1ea', '#f4f1ea', '#f1ece0', '#efe6d0', '#f6efe4'], trims=BRIGHT, farm=['fm_cafe', 'fm_platanos', 'fm_bambu', 'fm_staccionata'], wear=.3)
CF = dict(wall='white', rk='tile', ws='plainsh', trim=W_, tp=2, sur='#f2efe6', dc=W_, door='board', base=.3)
reg('cf', 'casa', 'house', 9, 9, win_=2, extras=('flowers',), pitch=.45, _d=CF)
reg('cf', 'balcon', 'row', 8, 10, floors=2, fh=3.0, win_=[2, 3], extras=('wbalcony', 'flowers'), pitch=.42, _d=CF)
reg('cf', 'esquina', 'row', 9, 11, floors=2, fh=3.1, win_=[0, 3], extras=('wbalcony', 'shop'), pitch=.42, _d=CF)
reg('cf', 'finca', 'house', 13, 10, win_=3, extras=('veranda',), pitch=.45, hip=4, chim=((3, -5),), _d=CF)
reg('cf', 'bareque', 'house', 7, 8, win_=1, wall='paintboard', rk='tin', ws='board', trim=W_, tp=2, dc=W_, door='board', pitch=.4, extras=('porch',))
@model('cf', 'secadero', 'out', 10, 7, 4.6, role='shed')
def _(m):
    """a coffee drying shed: the beans on racks under an iron roof that rolls back"""
    vol(m, (-5, 5, -7, 0), 1.0, 'timber', {}, base=.2); [m.box(x - .08, x + .08, y - .08, y + .08, 1, 3.4, '#6b4f36', WD, skip='u') for x in (-4.8, 0, 4.8) for y in (-.2, -6.8)]
    m.face([(-4.9, -6.9, 1.02), (4.9, -6.9, 1.02), (4.9, -.1, 1.02), (-4.9, -.1, 1.02)], Z, '#6a4a2a', WD); m.leaves((300, 100, 0)[m.l], lambda R: (R.uniform(-4.8, 4.8), R.uniform(-6.8, -.2), 1.05), ('#7a4a2a', '#8a5a30', '#5f3a22'), .08, (0, 0, 1), .1)
    roof(m, (-5, 5, -7, 0), 3.4, 1.2, 'x', .4, .3, 'tin')
reg('cf', 'tienda', 'centre', 9, 10, floors=2, fh=3.1, win_=[0, 2], extras=('awning', 'shop', 'wbalcony'), pitch=.42, _d=CF)
@model('cf', 'iglesia', 'centre', 12, 22, 19)
def _(m): church(m, 12, 22, 'lime', 'tile', tower='front', th=15, spire=3, sur='#e8e2d4', dc='#2f6a9a')
@model('cf', 'guadua', 'yard', 3, .3, 1.3, role='fence')
def _(m): [m.bar((x, 0, -.3), (x, 0, 1.25), .06, '#8a8a52', 6 if m.l == 0 else 4) for x in (-1.45, 0, 1.45)]; [m.bar((-1.5, 0, z), (1.5, 0, z), .045, '#9a9a5a', 5) for z in (.4, .85)]; m.l < 2 and [m.bar((x, 0, .1), (x + .8, 0, 1.15), .03, '#9a9a5a', 4) for x in (-1.4, -.4, .6)]

# ---------------------------------------------------------------------------------------------- the Cauca valley and Cali's hills (KM18, Pico de Águila)
region('vc', 'cauca', native=['km18', 'picodeaguila'], walls=['#e8d27a', '#7ab0c8', '#e8a0a0', '#b8d89a', '#f0e8d8', '#e09a5a', '#c8b8e0', '#d8d0c0'], trims=[['#f0ece0', '#9a9f9e'], ['#3a3a3a', '#a5694a'], ['#2f6a9a', '#9a9f9e']], farm=['fm_cana', 'fm_platanos', 'fm_mais'], wear=.2, under={'color': '#b2704e', 'surface': 10})
VC = dict(wall='plaster', ws='grille', trim=W_, tp=0, sur='#ddd8cc', dc='#4a4a4a', door='board', base=.25)
def rebar(m, W, H, y=0, D=8):
    if m.l == 2: return
    for x in (-W / 2 + .2, W / 2 - .2):
        for yy in (y - .2, y - D + .2): [m.bar((x + dx, yy, H + .5), (x + dx, yy, H + 1.4), .012, '#6a4030', 3) for dx in (-.08, .08)]
reg('vc', 'bloque', 'house', 8, 8, roof_='flat', win_=2, par=.4, fn=lambda m: rebar(m, 8, 2.9), _d=VC)
reg('vc', 'dos', 'row', 7, 10, floors=2, fh=2.8, roof_='flat', win_=[1, 2], extras=('balcony',), par=.5, fn=lambda m: rebar(m, 7, 5.6, D=10), _d=VC)
reg('vc', 'lata', 'house', 7, 7, wall='hollow', rk='tin', roof_='mono', mono=.8, win_=1, ws='grille', trim='#6a6a6a', dc='#7a5c40', door='board', base=.15, out=.5)
reg('vc', 'finca', 'house', 14, 10, win_=3, extras=('veranda',), hip=4.5, pitch=.4, wall='white', rk='tile', ws='plainsh', tp=2, trim=W_, sur='#f2efe6', dc=W_, door='board')
reg('vc', 'tienda', 'centre', 8, 9, roof_='flat', win_=1, extras=('awning', 'shop'), fn=lambda m: rebar(m, 8, 2.9, D=9), _d=VC)
reg('vc', 'garaje', 'out', 4.5, 6, roof_='mono', mono=.4, win_=0, side_win=0, back_win=0, dw=2.8, wall='hollow', rk='tin', door='board', dc='#6b6b69', base=.15, role='garage')
@model('vc', 'estadero', 'centre', 12, 9, 5.5)
def _(m):
    """a roadside restaurant: open on three sides under a long roof, the kitchen at the back"""
    vol(m, (-6, 6, -9, -6), 2.6, 'plaster', {'f': [O(-2, .1, .9, 2.0, d=.15, door=1)]}, base=.2); m.box(-6, 6, -9, 0, -.4, .12, '#a59a8a', GR, skip='u'); [m.box(x - .1, x + .1, y - .1, y + .1, .12, 2.8, '#7a5c40', WD, skip='u') for x in (-5.8, -2, 2, 5.8) for y in (-.3, -4.5)]
    roof(m, (-6, 6, -9, 0), 2.8, 2.0, 'x', .7, .4, 'tile'); n = 4 if m.l < 2 else 0
    for i in range(n): x = -4.5 + 3 * i; m.box(x - .6, x + .6, -3.5, -2.3, .72, .78, '#e8e0d0', WD); [m.box(x + a - .2, x + a + .2, -3.0 + b - .2, -3.0 + b + .2, .12, .45, '#c0392b', IR) for a, b in ((-.9, 0), (.9, 0))]
@model('vc', 'capilla', 'centre', 10, 18, 16)
def _(m): church(m, 10, 18, 'lime', 'tile', tower='side', th=13, sur='#e8e2d4', dc='#6b2f1c', arch=True)
@model('vc', 'reja', 'yard', 3, .3, 1.4, role='fence')
def _(m): m.box(-1.5, 1.5, -.12, .12, -.4, .55, W_, PL, paint=1); m.box(-1.5, 1.5, -.02, .02, 1.35, 1.4, IRON); m.l < 2 and [m.bar((x, 0, .55), (x, 0, 1.4), .012, IRON, 4) for x in [-1.45 + .13 * i for i in range(23)]]

# ---------------------------------------------------------------------------------------------- Santander (Barichara, Aratoca, the Chicamocha)
region('st', 'santander', native=['chicamocha'], walls=['#f4f1ea', '#f2ede2', '#efe9dc'], trims=[['#4a3424', '#a5694a'], ['#2f5a3a', '#a5694a'], ['#2f4a6a', '#a5694a'], ['#7a2a20', '#a5694a']], farm=['fm_tuna', 'fm_mais', 'fm_corral', 'fm_muro'], wear=.4, under={'color': '#b39a74', 'surface': 8})
ST = dict(wall='white', rk='tile', ws='plainsh', trim='#4a3424', tp=2, sur='#e8e2d4', dc=W_, door='board', base=.45, bk='#b8a688', pitch=.38, out=.7)
reg('st', 'casa', 'house', 10, 9, win_=2, _d=ST)
reg('st', 'esquina', 'row', 9, 11, floors=2, fh=3.0, win_=[2, 3], extras=('wbalcony',), _d=ST)
reg('st', 'larga', 'house', 15, 7, win_=4, extras=('veranda',), _d=ST)
reg('st', 'finca', 'house', 12, 11, win_=3, hip=4, extras=('veranda',), chim=((-3, -5),), _d=ST)
reg('st', 'tienda', 'centre', 9, 10, win_=0, extras=('shop', 'awning'), _d=ST)
reg('st', 'establo', 'out', 9, 6, wall='adobe', rk='tile', win_=0, side_win=1, back_win=0, ws='deep', door='board', dc='#6b5a48', pitch=.35, dw=2.2, role='shed')
@model('st', 'iglesia', 'centre', 13, 24, 20)
def _(m): church(m, 13, 24, 'stone', 'tile', tower='front', th=16, sur='#c9b98f', dc='#4a3424', wk=('#c9b88e', BL, 0, None))
@model('st', 'tapia', 'yard', 4, .5, 1.6, role='wall')
def _(m): m.box(-2, 2, -.22, .22, -.4, 1.35, '#f2ede2', PL, skip='u'); slab(m, [(-2.05, .35, 1.32), (2.05, .35, 1.32), (2.05, 0, 1.5), (-2.05, 0, 1.5)], .05, '#a5694a', T.TI, 0); slab(m, [(2.05, -.35, 1.32), (-2.05, -.35, 1.32), (-2.05, 0, 1.5), (2.05, 0, 1.5)], .05, '#a5694a', T.TI, 0)

# ---------------------------------------------------------------------------------------------- the Caribbean coast (Cartagena's edge)
region('cr', 'caribbean', native=['cartagena'], walls=['#f2c84b', '#e8724a', '#6ab8c8', '#e85a7a', '#8ac86a', '#f0e8d8', '#b87ad8', '#4a9ad8'], trims=[['#f4f1ea', '#a5694a'], ['#2f5a8a', '#a5694a'], ['#2e7a4a', '#9a9f9e'], ['#8a3a2a', '#a5694a']], farm=['fm_platanos', 'fm_cana', 'fm_bambu'], wear=.25)
CR = dict(wall='plaster', rk='tile', ws='plainsh', trim=W_, tp=2, sur='#f4f1ea', dc=W_, door='board', base=.3)
reg('cr', 'casita', 'house', 8, 9, win_=2, extras=('porch',), pitch=.35, _d=CR)
reg('cr', 'azotea', 'house', 8, 9, roof_='flat', win_=2, par=.7, _d={**CR, 'ws': 'grille'})
reg('cr', 'balcon', 'row', 8, 12, floors=2, fh=3.4, win_=[2, 2], ww=1.1, wh=2.0, extras=('wbalcony', 'band'), pitch=.35, _d=CR)
reg('cr', 'madera', 'house', 7, 7, lift=1.0, wall='paintboard', rk='tin', ws='board', trim=W_, tp=0, dc=W_, door='board', win_=2, pitch=.45, extras=('porch',), base=0)
reg('cr', 'kiosco', 'centre', 7, 8, win_=0, extras=('shop', 'awning'), roof_='flat', _d=CR)
reg('cr', 'bodega', 'out', 7, 6, wall='hollow', rk='tin', roof_='mono', mono=.7, win_=0, side_win=1, back_win=0, ws='grille', door='board', dc='#6b6b69', dw=2.4, role='garage')
@model('cr', 'iglesia', 'centre', 12, 20, 18)
def _(m): church(m, 12, 20, 'plaster', 'tile', tower='front', th=14, sur='#f4f1ea', dc='#6b2f1c', wk=('#f2c84b', PL, 0, None))

# ---------------------------------------------------------------------------------------------- the Sacred Valley (Urubamba, Pisac, Ollantaytambo)
region('sg', 'sacredvalley', native=['vallesagrado', 'machupicchu'], walls=['#b08a68', '#a8805e', '#f2ede2', '#c09a74', '#f0e6d4'], trims=[['#2f5a8a', '#a5694a'], ['#2e6a4a', '#a5694a'], ['#5a3a26', '#a5694a']], farm=['fm_andenes', 'fm_mais', 'fm_quinoa', 'fm_pagliaio', 'fm_corral'], wear=.5, under={'color': '#a08060', 'surface': 8})
SG = dict(wall='adobe', rk='tile', ws='deep', trim='#4a3424', tp=2, sur='#9a8a74', dc=W_, door='board', base=.6, bk='#8f8a80', pitch=.5, out=.6)
reg('sg', 'adobe', 'house', 9, 7, win_=1, _d=SG)
reg('sg', 'balcon', 'row', 9, 9, floors=2, fh=2.9, ground='inca', win_=[1, 2], extras=('wbalcony',), _d=SG)
reg('sg', 'blanca', 'house', 10, 8, floors=2, fh=2.8, win_=[2, 2], _d={**SG, 'wall': 'white', 'ws': 'plainsh', 'sur': '#e8e2d4'})
reg('sg', 'ichu', 'out', 5, 4.4, rk='thatch', win_=0, side_win=0, back_win=0, pitch=1.1, out=.5, wall='adobe', door='board', dc='#5a4632', base=.4, bk='#8f8a80', role='shed')
reg('sg', 'casona', 'house', 14, 11, floors=2, fh=3.0, win_=[3, 4], extras=('wbalcony',), hip=4, ground='inca', chim=((4, -5),), _d=SG)
@model('sg', 'chicha', 'centre', 8, 8, 6.5)
def _(m):
    """a chichería: an adobe house selling maize beer, a red flag on a pole by the door"""
    house(m, 8, 8, win_=1, extras=('porch',), **SG); m.bar((2.6, .6, -.3), (2.6, .6, 4.2), .03, '#6b5a48', 4, mat=WD); m.face([(2.6, .6, 4.2), (3.4, .6, 4.0), (3.0, .6, 3.6), (2.6, .6, 3.7)], (0, 1, 0), '#c0302a', IR); m.face([(2.6, .58, 3.7), (3.0, .58, 3.6), (3.4, .58, 4.0), (2.6, .58, 4.2)], (0, -1, 0), '#c0302a', IR)
@model('sg', 'iglesia', 'centre', 12, 24, 19)
def _(m): church(m, 12, 24, 'lime', 'tile', tower='side', th=15, sur='#b0a58e', dc='#5a3a26', wk=('#9a9488', IN, 0, None), base=1.2)
@model('sg', 'pirca', 'yard', 4, .7, 1.4, role='wall')
def _(m): m.box(-2, 2, -.3, .3, -.4, 1.1, '#9a8a74', IN, skip='u'); m.box(-2.05, 2.05, -.33, .33, 1.1, 1.22, '#a8805e', AD); m.leaves((60, 20, 0)[m.l], lambda R: (R.uniform(-2, 2), R.uniform(-.3, .3), 1.24), ('#9a8a4a', '#b0a050'), .14, (0, 0, 1), .4)

# ---------------------------------------------------------------------------------------------- the altiplano (Colchani, the salt flat's edge)
region('ap', 'altiplano', native=['uyuni'], walls=['#b8987a', '#a8886a', '#e8e4da', '#c8aa8a'], trims=[['#2f5a8a', '#9a9f9e'], ['#7a2a20', '#9a9f9e'], ['#4a4a4a', '#8a8f8e']], farm=['fm_quinoa', 'fm_corral', 'fm_muro'], wear=.6, under={'color': '#a08060', 'surface': 8})
AP = dict(wall='adobe', rk='tin', ws='deep', trim='#4a4a4a', tp=2, sur='#9a8a74', dc=W_, door='board', base=.3, bk='#8f8a80')
reg('ap', 'adobe', 'house', 8, 6, roof_='mono', mono=.6, win_=1, side_win=0, _d=AP)
reg('ap', 'sal', 'house', 8, 7, win_=1, pitch=.35, _d={**AP, 'wall': ('#e6e2d6', BL, 0, None), 'trim': '#3a3a3a'})
reg('ap', 'paja', 'out', 5, 4.5, rk='thatch', win_=0, side_win=0, back_win=0, pitch=.9, wall='adobe', door='board', dc='#5a4632', base=.3, role='shed')
reg('ap', 'dos', 'row', 8, 9, floors=2, fh=2.7, wall='hollow', roof_='flat', win_=[1, 2], par=.3, ws='grille', trim='#5a5a5a', dc='#6a4a2a', door='board', base=.2)
reg('ap', 'tienda', 'centre', 8, 7, roof_='mono', mono=.5, win_=0, extras=('shop',), _d={**AP, 'wall': 'plaster'})
@model('ap', 'iglesia', 'centre', 9, 16, 13)
def _(m): church(m, 9, 16, 'lime', 'tin', tower='side', th=10, sur='#c8bca8', dc='#5a3a26', arch=True, rc='#9a9f9e')
@model('ap', 'tapial', 'yard', 4, .6, 1.4, role='wall')
def _(m): m.box(-2, 2, -.25, .25, -.3, 1.2, '#b8987a', AD, skip='u'); m.box(-2.05, 2.05, -.3, .3, 1.2, 1.3, '#a8886a', AD)

# ---------------------------------------------------------------------------------------------- the Yungas (Coroico, Yolosa)
region('yg', 'yungas', native=['deathroad'], walls=['#7ab0c8', '#e8d27a', '#f0e8d8', '#b8d89a', '#e8a07a', '#d0c8b8'], trims=[['#f0ece0', '#9a9f9e'], ['#2f5a8a', '#8a3a2e'], ['#3a5a3a', '#9a9f9e']], farm=['fm_fascia', 'fm_platanos', 'fm_cafe'], wear=.3, under={'color': '#b2704e', 'surface': 10})
reg('yg', 'madera', 'house', 7, 7, lift=1.4, wall='paintboard', rk='tin', ws='board', trim=W_, tp=0, dc=W_, door='board', win_=2, pitch=.4, extras=('veranda',), base=0)
reg('yg', 'ladrillo', 'house', 8, 8, floors=2, fh=2.7, wall='hollow', rk='tin', win_=[1, 2], ws='grille', trim='#5a5a5a', door='board', dc='#6a4a2a', pitch=.3, base=.2)
reg('yg', 'pintada', 'house', 9, 8, wall='plaster', rk='tin', win_=2, ws='frame', sur='#f0ece0', door='board', dc=W_, tp=0, extras=('veranda',), pitch=.35, base=.3)
reg('yg', 'choza', 'out', 5, 5, rk='thatch', wall='timber', win_=0, side_win=0, back_win=0, pitch=.9, door='board', dc='#5a4632', base=.2, role='shed')
reg('yg', 'tienda', 'centre', 8, 8, wall='plaster', rk='tin', win_=0, extras=('shop', 'awning'), pitch=.3, door='board', base=.3)
@model('yg', 'capilla', 'centre', 8, 13, 10)
def _(m): church(m, 8, 13, 'lime', 'tin', tower='bell', sur='#e0d8c8', dc='#2f5a8a', rc='#8a3a2e')

if __name__ == '__main__':
    only = sys.argv[1:]; NOTE = 'tools/blender/homes/homes_sa.py'
    for k in INFO:
        if not only or k in only: write(k, f'{INFO[k]["name"]}: {NOTE}')
    listed()

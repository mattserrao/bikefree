"""The floor: plain houses for anywhere, one set for each kind of country, so that no uploaded route is without houses where its own region has no set and no neighbour's fits.
[gpx upload, stage 4, 2 Jan 2027]
    python3 tools/blender/homes/homes_plain.py [key …]     → models/homes/homes-pa.json (temperate), -pm (mediterranean), -ph (alpine), -pb (boreal), -pd (desert), -pr (tropical), -pp (steppe and prairie)
                                                             and homes-ev.json: what stands at the edge of any town (halls, a workshop, a supermarket, a filling station, offices), scene "homes": { "halls": true }
Each set: three houses, a house that also stands wall to wall, a barn, a garage, a shop, a church or hall. Deliberately without a country's own marks: the region table
(tools/compiler/regions.json, "floor") falls back on them by biome. From general knowledge of how such places are built, not from a survey."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T

WH = '#ece8dd'
CLEAN = (W_, T.IR, 1, None)      # (a painted wall without the plaster surface's weathering, which reads as stains on pale walls: the owner's "clean")
def less(d, *k): return {a: b for a, b in d.items() if a not in k}
def floor_set(key, name, biome, S, walls, trims, barn_, church_, farm, veranda=(), low=None, wear=.1, under=None):
    """one plain set from a style S (house() keywords): the same eight buildings in that country's materials"""
    region(key, name, native=[f'anywhere: {biome}'], floor=biome, walls=walls, trims=trims, farm=farm, wear=wear, **({'under': under} if under else {}))
    L = low or S
    reg(key, 'one', 'house', 10, 8, win_=3, dx=-1.6, side_win=1, back_win=2, chim=((3.2, -4),), extras=veranda, _d=L)
    reg(key, 'wide', 'house', 14, 9, win_=4, dx=1.2, side_win=2, back_win=3, chim=((-4.4, -4.5),), extras=veranda, rare=.15, _d=L)
    reg(key, 'two', 'house', 9.5, 8.5, floors=2, win_=[2, 3], dx=-2.2, side_win=2, back_win=2, chim=((3, -4.2),), _d=S)
    reg(key, 'row', 'row', 7, 9, floors=2, win_=[1, 2], dx=-1.8, side_win=0, back_win=2, _d=S)
    reg(key, 'shop', 'centre', 11, 9, floors=2, win_=[0, 3], dx=0, side_win=1, back_win=2, extras=('shop', 'awning'), _d=S)
    reg(key, 'garage', 'out', 6, 6, H=2.7, win_=0, side_win=0, back_win=0, dw=3.1, door='board', role='garage', _d=less(S, 'door', 'ws'))
    model(key, 'barn', 'out', barn_.get('W', 11), barn_.get('D', 14), barn_.get('Hm', 8), role='shed')(lambda m: barn(m, barn_.get('W', 11), barn_.get('D', 14), **less(barn_, 'W', 'D', 'Hm')))
    model(key, 'hall', 'centre', church_.get('W', 9), church_.get('D', 17), church_.get('Hm', 14))(lambda m: church(m, church_.get('W', 9), church_.get('D', 17), **less(church_, 'W', 'D', 'Hm')))

TILE, BROWN, GREY, RUST = '#9c5a40', '#7a5240', '#5a5e62', '#8a3a2e'
floor_set('pa', 'plain', 'temperate', dict(wall=CLEAN, rk='tile', rc=TILE, pitch=.85, out=.35, gab=.2, ws='plainsh', sur='#d8d2c4', trim=WH, door='panel', dc=W_, base=.45, bk='#8f8a80'),
          ['#efe9dc', '#e4dccb', '#d9cfba', '#f3efe6', '#cfc7b6', '#e8dcc4'], [['#3f5a48', TILE], ['#5a3a2a', BROWN], [WH, GREY], ['#34506a', TILE], ['#6a2f28', BROWN]],
          dict(H=4.4, kind='timber', rk='tile', rc=BROWN, pitch=.8, base=.6, bk='#8f8a80'), dict(wall='white', rk='slate', tower='front', th=13, spire=7, sur='#d8d2c4', pitch=.95), ['fm_rotoballe', 'fm_staccionata', 'fm_mais', 'fm_meli'])
floor_set('pm', 'plain-south', 'mediterranean', dict(wall=CLEAN, rk='tile', rc='#b5704a', pitch=.38, out=.3, gab=.12, ws='shutter', sur='#e4dccb', trim='#e6e0d2', door='panel', dc=W_, base=.3, bk='#a89c88'),
          ['#f2ece0', '#ead9b8', '#e8c9a0', '#f4f0e8', '#d9b994', '#efe2c8'], [['#3f6a58', '#b5704a'], ['#6a4a30', '#a8684a'], ['#34506a', '#b5704a'], ['#7a3a2a', '#a8684a']],
          dict(W=10, D=12, H=3.8, kind='rubble', rk='tile', rc='#a8684a', pitch=.4, base=0), dict(wall='white', rk='tile', rc='#b5704a', tower='bell', sur='#e4dccb', pitch=.5), ['fm_ulivi', 'fm_vigna', 'fm_muro', 'fm_alberello'])
floor_set('ph', 'plain-mountain', 'alpine', dict(wall='dark', ground=CLEAN, rk='shingle', rc='#5f5348', pitch=.42, out=.9, gab=.7, ws='shutter', sur='#d8d2c4', trim='#e6e0d2', door='board', dc='#5a3a26', base=.6, bk='#8f8a80'),
          ['#efe9dc', '#e6dfd0', '#f3efe6', '#ddd5c4'], [['#3f5a48', '#5f5348'], ['#6a2f28', '#5f5348'], ['#5a3a2a', '#55595f']],
          dict(W=10, D=11, H=4.0, kind='dark', rk='shingle', pitch=.45, base=.9, bk='#8f8a80'), dict(wall='white', rk='shingle', tower='front', th=12, spire=9, sur='#d8d2c4', pitch=1.0), ['fm_staccionata', 'fm_rotoballe', 'fm_hesje', 'fm_muro'],
          low=dict(wall='dark', ground=CLEAN, rk='shingle', rc='#5f5348', pitch=.42, out=.9, gab=.7, ws='shutter', sur='#d8d2c4', trim='#e6e0d2', door='board', dc='#5a3a26', base=.6, bk='#8f8a80', extras=('flowers',)))
floor_set('pb', 'plain-north', 'boreal', dict(wall='paintboard', rk='paint', rc='#3a3d40', pitch=.75, out=.35, gab=.25, ws='frame', sur=WH, trim=WH, door='panel', dc=WH, base=.55, bk='#8a8780'),
          ['#9a3a30', '#e2c060', '#ece8dd', '#5a7a8a', '#8a2f28', '#c9b183', '#6f8a7a'], [[WH, '#3a3d40'], [WH, '#5a2f26'], ['#2f4a3c', '#3a3d40']],
          dict(H=4.6, kind='redboard', rk='paint', rc='#3a3d40', pitch=.7, base=.7, bk='#8a8780'), dict(wall=('#ece8dd', IR, 0, .2), rk='paint', rc='#3a3d40', tower='front', th=12, spire=8, sur=WH, pitch=.95, arch=False), ['fm_rotoballe', 'fm_staccionata', 'fm_hesje'], veranda=('porch',))
floor_set('pd', 'plain-dry', 'desert', dict(wall='mud', roof_='flat', ws='grille', sur='#d9c8a8', trim='#e6e0d2', door='board', dc=W_, base=.25, bk='#a89c88', par=.6, ww=.85, wh=1.1),
          ['#d9c3a0', '#c9a87e', '#e6d8bc', '#b89670', '#efe4cf', '#c2a486'], [['#6a4a30', '#a89c88'], ['#3f6a68', '#a89c88'], ['#8a5a3a', '#a89c88'], ['#34506a', '#a89c88']],
          dict(W=9, D=10, H=3.4, kind='adobe', rk='tin', rc='#9aa0a1', pitch=.18, base=0, loft=False), dict(wall='mud', rk='tin', rc='#9aa0a1', tower='bell', sur='#d9c8a8', pitch=.3), ['fm_corral', 'fm_muro', 'fm_tuna'], under={'color': '#a89a84', 'surface': 8})
floor_set('pr', 'plain-tropic', 'tropical', dict(wall=CLEAN, rk='tin', rc=RUST, pitch=.5, out=.85, gab=.5, hip=2.4, ws='frame', sur='#e6e0d2', trim=WH, door='panel', dc=W_, base=.5, bk='#9a968c'),
          ['#e8e2d0', '#b9d2c4', '#e6c99a', '#a9c4d6', '#f0ead8', '#d9a98a', '#c4d6a8'], [['#2f5a4a', RUST], ['#34506a', '#6f777a'], ['#7a3a2a', RUST], [WH, '#4a6a52']],
          dict(W=9, D=10, H=3.4, kind='board', rk='tin', rc=RUST, pitch=.45, base=.3, loft=False), dict(wall='white', rk='tin', rc=RUST, tower='front', th=10, spire=4, sur='#e6e0d2', pitch=.7), ['fm_platanos', 'fm_mais', 'fm_bambu', 'fm_staccionata'], veranda=('veranda',))
floor_set('pp', 'plain-prairie', 'steppe', dict(wall='lap', rk='shingle', rc='#5c5a56', pitch=.6, out=.4, gab=.3, ws='frame', sur=WH, trim=WH, door='panel', dc=WH, base=.5, bk='#8a8780'),
          ['#ece8dd', '#e6dcc0', '#c9d2d6', '#d9c9a8', '#b9c4b0', '#f3efe6'], [[WH, '#5c5a56'], ['#2f4a3c', '#5c5a56'], ['#5a2f26', '#4a4d50']],
          dict(W=12, D=16, H=5.0, kind='redboard', rk='tin', gam=True, base=.5), dict(wall=('#ece8dd', IR, 0, .2), rk='shingle', tower='front', th=11, spire=6, sur=WH, pitch=.9, arch=False), ['fm_mais', 'fm_silo', 'fm_rotoballe', 'fm_staccionata'], veranda=('porch',))

# ---------------------------------------------------------------- what stands at the edge of any town (scene "homes": { "halls": true })
# (a shared kit like the yards' and the fields': no region of its own)
STEEL, ROLL, GLASSD, TAR_ = '#aeb3b5', '#7d8488', '#27313a', '#3c3d40'
def shed_hall(m, W, D, H, rise, col=W_, doors=2, strip=True):
    """a steel-clad hall: low roof, roller doors in its front, a strip of rooflights, a door for people"""
    B = (-W / 2, W / 2, -D, 0); vol(m, B, H, (col, ZN, 1, None) if col is W_ else (col, ZN, 0, None), {}, h=rise, axis='y', rk='paint', rc='#8d9296', out=.15, gab=.1, base=.5, bk='#8f8d88')
    gap = W / (doors + 1)
    for i in range(doors): x = -W / 2 + gap * (i + 1); m.box(x - 2.1, x + 2.1, 0, .06, .05, min(4.4, H - .8), ROLL, ZN, skip='b'); m.l < 2 and [m.box(x - 2.1, x + 2.1, .06, .08, z, z + .04, '#6a7074', ZN, skip='b') for z in (1.1, 2.2, 3.3) if z < H - 1]
    m.box(W / 2 - 2.2, W / 2 - 1.2, 0, .05, .05, 2.15, '#4a5a68', WD, skip='b')
    if strip and m.l < 2: m.box(-W / 2 + 1, W / 2 - 1, .0, .04, H - .7, H - .2, GLASSD, IR, skip='b')
@model('ev', 'workshop', 'out', 14, 10, 6.2, role='hall')
def _(m): shed_hall(m, 14, 10, 4.6, 1.1, doors=1)
@model('ev', 'hall', 'out', 24, 16, 8.4, role='hall')
def _(m): shed_hall(m, 24, 16, 6.4, 1.6)
@model('ev', 'depot', 'out', 40, 24, 10.6, role='hall', rare=.2)
def _(m): shed_hall(m, 40, 24, 8.2, 2.0, col='#c2c6c4', doors=4)
@model('ev', 'market', 'out', 34, 24, 6.4, role='hall', rare=.1)
def _(m):
    """a supermarket with no name: a low box, a glass front under a canopy, trolleys' shelter"""
    B = (-17, 17, -24, 0); vol(m, B, 5.4, 'plaster', {}, base=.3, bk='#8f8d88'); flat(m, B, 5.4, .7, kind='plaster')
    m.box(-12, 12, 0, .08, .3, 3.3, GLASSD, IR, skip='b', gloss=1) if 0 else m.box(-12, 12, 0, .08, .3, 3.3, GLASSD, IR, skip='b')
    m.box(-13, 13, 0, 3.2, 3.5, 3.8, '#8d9296', ZN); [m.box(x - .09, x + .09, 3.0, 3.18, -.3, 3.5, '#8d9296', ZN, skip='u') for x in (-12.5, -6, 0, 6, 12.5)]
    m.box(-15.5, -13.8, 0, .3, 4.0, 5.1, W_, IR, paint=2)
    if m.l < 2: [m.box(x - .03, x + .03, .08, .1, .3, 3.3, '#8d9296', ZN, skip='b') for x in range(-11, 12, 2)]; m.box(13.5, 16.5, .3, 2.4, 2.2, 2.3, '#8d9296', ZN); [m.box(x - .05, x + .05, .3 + y, .4 + y, -.3, 2.2, '#8d9296', ZN, skip='u') for x in (13.6, 16.4) for y in (0, 2)]
@model('ev', 'fuel', 'centre', 18, 12, 5.6)
def _(m):
    """a filling station with no name: a flat canopy on four posts over two islands of pumps, a kiosk behind"""
    m.box(-8, 8, 2.0, 9.0, 4.7, 5.3, WH, ZN); m.box(-8.05, 8.05, 1.95, 9.05, 4.85, 5.15, W_, IR, paint=2, skip='bu')
    [m.box(x - .16, x + .16, y - .16, y + .16, -.4, 4.7, '#8d9296', ZN, skip='u') for x in (-5.5, 5.5) for y in (3.6, 7.4)]
    for x in (-5.5, 5.5):
        m.box(x - 2.6, x + 2.6, 5.0, 6.0, -.3, .16, '#a9a59b', GR)
        for d in (-1.3, 1.3): m.box(x + d - .34, x + d + .34, 5.25, 5.75, .16, 1.75, WH, ZN); m.l < 2 and m.box(x + d - .28, x + d + .28, 5.23, 5.77, 1.1, 1.55, GLASSD, IR, skip='bu')
    B = (-5, 5, -6, 0); vol(m, B, 3.2, 'plaster', {}, base=.3, bk='#8f8d88'); flat(m, B, 3.2, .5, kind='plaster'); m.box(-3.6, 3.6, 0, .07, .5, 2.6, GLASSD, IR, skip='b'); m.box(3.9, 4.7, 0, .05, .05, 2.1, '#4a5a68', WD, skip='b')
@model('ev', 'office', 'out', 20, 12, 8.2, 2, role='hall', rare=.25)
def _(m):
    """offices of two floors: bands of windows, a flat roof, a glass door"""
    B = (-10, 10, -12, 0); vol(m, B, 7.2, 'plaster', {}, base=.4, bk='#8f8d88'); flat(m, B, 7.2, .6, kind='plaster')
    for z in (1.0, 4.4): m.box(-9, 9, 0, .06, z, z + 1.7, GLASSD, IR, skip='b'); m.l < 2 and [m.box(x - .05, x + .05, .06, .09, z, z + 1.7, '#d8d8d2', ZN, skip='b') for x in range(-9, 10, 3)]
    for k, s in (('l', -1), ('r', 1)):
        with side(m, B, k): [m.box(-5, 5, 0, .06, z, z + 1.7, GLASSD, IR, skip='b') for z in (1.0, 4.4)]
    m.box(-1.2, 1.2, 0, .1, .05, 2.5, '#1f2a33', IR, skip='b'); m.box(-1.8, 1.8, 0, 1.4, 2.7, 2.85, '#8d9296', ZN)

if __name__ == '__main__':
    keys = [k for k in sys.argv[1:] if k in INFO or k == 'ev'] or [*INFO, 'ev']
    for k in keys: write(k, f'{INFO[k]["name"] if k in INFO else "everyday"}: tools/blender/homes/homes_plain.py', [])
    listed()

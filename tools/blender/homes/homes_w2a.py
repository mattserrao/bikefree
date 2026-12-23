"""Houses for Hunza (Gojal, northern Pakistan) and the Naryn valley (Kyrgyzstan). [new regions 2, 22 Dec 2026]
    python3 tools/blender/homes/homes_w2a.py [hz | nr]      → models/homes/homes-<set>.json
From general knowledge of how these places are built, not from a survey. No carved or painted patterns: plain walls, plain colours."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
from homes_new import less, posts_gate, gwin, tank
from homes_new3 import fieldwall, n3
KEYS = ('hz', 'nr'); LIN = '#7a5c40'

# ---------------------------------------------------------------------------------------------- Hunza: flat roofs of poplar poles and earth, field stone or mud plaster with timber laid in the wall
region('hz', 'hunza', native=['hunza'], walls=['#c8ae8c', '#bfa27c', '#d6c2a2', '#b89874', '#cdb898', '#e4dac6', '#d9cdb8'], trims=[['#6b4a30', '#7f8f92'], ['#3f6f8a', '#8a4a38'], ['#4f7a5c', '#5f7f6a'], ['#e4ddcc', '#5a7a90'], ['#7a3f2c', '#8c9294']], farm=['fm_fascia', 'fm_meli', 'fm_mais', 'fm_muro', 'fm_pagliaio'], wear=.4, under={'color': '#a08a70', 'surface': 8})
HZ = dict(wall='mud', roof_='flat', ws='plainsh', sur='#8a6a4a', trim=W_, tp=2, door='board', dc=W_, base=.5, bk='#958b7c', par=.12, ww=.95, wh=1.15, wd=.3)
def poles(m, W, H, y=0, n=9, D=None, side_=True):
    """the ends of the roof's poplar poles under its edge, and the brown earth on top, a little proud of the wall"""
    m.box(-W / 2 - .28, W / 2 + .28, y - (D or 6) - .28, y + .28, H + .02, H + .24, '#9a8468', AD); m.box(-W / 2 - .3, W / 2 + .3, y - (D or 6) - .3, y + .3, H - .06, H + .03, LIN, WD)
    if m.l < 2: [m.bar((x, y - .1, H - .14), (x, y + .42, H - .14), .075, '#8a6c4c', 6 if m.l == 0 else 4, mat=WD, caps=True) for x in (-W / 2 + W * (i + .5) / n for i in range(n))]
def lacing(m, box, H, step=1.15, col=LIN):
    """timbers laid flat in the wall, all round (they let it move in an earthquake)"""
    if m.l == 2: return
    for k in 'fblr':
        w = box[1] - box[0] if k in 'fb' else box[3] - box[2]
        with side(m, box, k):
            z = .55
            while z < H - .3:
                if k != 'f' or z < .6 or z > 2.35: m.box(-w / 2 - .02, w / 2 + .02, 0, .035, z, z + .1, col, WD, skip='b')
                z += step
def trays(m, x, y, z, n=2, col='#d9782a'):
    """apricots drying on wicker trays"""
    for i in range(n):
        a = x + i * 1.5; m.box(a - .62, a + .62, y - .42, y + .42, z, z + .07, '#a8865a', WD)
        if m.l < 2: m.box(a - .55, a + .55, y - .35, y + .35, z + .07, z + .1, col, IR); m.l == 0 and [m.ball((a + m.r.uniform(-.5, .5), y + m.r.uniform(-.3, .3), z + .11), .055, m.r.choice(('#e08a34', '#c9641e', '#e89a48')), .8, 5, 3) for _ in range(16)]
        else: m.box(a - .55, a + .55, y - .35, y + .35, z + .07, z + .1, col, IR)
def hay(m, x, y, z, r=1.1): m.ball((x, y, z + r * .28), r, '#c2a862', .72, 9 if m.l == 0 else 6, 4); m.l == 0 and m.leaves(60, lambda R: (x + R.gauss(0, r * .55), y + R.gauss(0, r * .55), z + r * .75 + R.uniform(-.25, .2)), ('#c8ae68', '#b89c54'), .16, (0, 0, 1), .8)
def stacked(m, x0, x1, y, z, h=.8): m.box(x0, x1, y - .3, y + .3, z, z + h, '#8a6c4c', WD) if m.l else [m.bar((x0 + .1 + i * .19 + (j % 2) * .09, y - .32, z + .09 + j * .17), (x0 + .1 + i * .19 + (j % 2) * .09, y + .32, z + .09 + j * .17), .085, m.r.choice(('#8a6c4c', '#7a5c40', '#9a7c5a')), 6, mat=WD, caps=True) for j in range(int(h / .17)) for i in range(int((x1 - x0) / .19))]

@model('hz', 'pathar', 'house', 11, 9, 4.6)
def _(m):
    """field stone laced with timber, one door, two small windows, apricots drying on the roof"""
    B, _p = house(m, 10, 7.4, y=-1, win_=2, H=2.9, side_win=1, back_win=1, **{**HZ, 'wall': 'rubble', 'base': 0}); lacing(m, B, 2.9); poles(m, 10, 2.9, -1, 9, 7.4); trays(m, -3.4, -3.2, 3.14, 3); hay(m, 3.3, -5.4, 3.14); stacked(m, 2.4, 4.8, -.62, 0, 1.0)
@model('hz', 'mitti', 'house', 12, 10, 4.4)
def _(m):
    """mud plaster, an open porch on poplar posts along the front"""
    house(m, 11, 7.2, y=-2.6, win_=2, H=2.95, side_win=1, **HZ); poles(m, 11, 2.95, -2.6, 10, 7.2); m.box(-5.5, 5.5, -2.6, -.1, -.5, .28, '#a08a6c', AD, skip='u'); m.box(-5.7, 5.7, -2.5, .1, 2.72, 2.95, '#9a8468', AD); m.box(-5.6, 5.6, -.35, -.12, 2.5, 2.72, LIN, WD)
    [m.bar((x, -.24, .28), (x, -.24, 2.52), .1, '#8a6c4c', n3(m, 9, 6, 4), mat=WD) for x in (-5.2, -2.6, 0, 2.6, 5.2)]; m.l < 2 and [m.box(x - .38, x + .38, -.33, -.15, 2.38, 2.52, LIN, WD) for x in (-5.2, -2.6, 0, 2.6, 5.2)]; m.l < 2 and m.box(2.0, 4.0, -2.3, -1.5, .28, .72, '#8a5a3c', WD)
@model('hz', 'domanzil', 'house', 10, 10, 7.2, 2)
def _(m):
    """two floors: stone below, plaster and a timber gallery above, the family's hay on the roof"""
    house(m, 9, 7.6, y=-1.7, floors=2, fh=2.85, ground='rubble', win_=[1, 3], dx=-2.6, side_win=1, extras=('wbalcony',), **HZ); poles(m, 9, 5.7, -1.7, 8, 7.6); [m.bar((x, -.5, 2.85), (x, -.5, 5.6), .08, '#8a6c4c', 6 if m.l == 0 else 4, mat=WD) for x in (-4.3, -1.45, 1.45, 4.3)]; m.box(-4.6, 4.6, -1.7, -.3, 5.55, 5.72, '#8a7458', WD); hay(m, -2.2, -6.4, 5.94, 1.3); trays(m, 1.2, -3.8, 5.94, 2)
@model('hz', 'seedhi', 'house', 13, 11, 6.6, 2)
def _(m):
    """a house that climbs its slope: a low room in front, its roof the terrace of the one behind"""
    house(m, 12, 4.4, y=-.6, win_=3, H=2.7, dx=2.2, side_win=0, back_win=0, **{**HZ, 'wall': 'rubble', 'base': 0}); poles(m, 12, 2.7, -.6, 11, 4.4); B, _p = house(m, 8.4, 5.4, y=-5, floors=2, fh=2.75, win_=[0, 3], side_win=1, dx=0, **HZ); poles(m, 8.4, 5.5, -5, 8, 5.4)
    m.box(-.5, .5, -5, -4.9, 2.94, 4.9, W_, WD, paint=2); n = n3(m, 9, 6, 3); [m.box(-5.9, -5.0, -.6 - 3.4 * (i + 1) / n, -.6 - 3.4 * i / n, -.4, 2.94 * (i + 1) / n, '#958b7c', BL, skip='u') for i in range(0)]; [m.bar((-4.4 + s * .22, -.2, 0), (-4.4 + s * .22, -.75, 3.4), .05, '#8a6c4c', 5, mat=WD) for s in (-1, 1)]; m.l < 2 and [m.bar((-4.62, -.22 - .055 * i, .35 * i + .3), (-4.18, -.22 - .055 * i, .35 * i + .3), .035, '#8a6c4c', 4, mat=WD) for i in range(9)]; trays(m, 1.6, -2.6, 2.94, 3); stacked(m, -4.0, -2.0, -4.6, 2.94, .8)
@model('hz', 'naya', 'house', 12, 10, 5.4)
def _(m):
    """the newer house: rendered block, a porch on two square piers, a hipped tin roof"""
    house(m, 11, 8.6, y=-1.2, win_=2, H=3.1, side_win=2, roof_='hip', rk='tin', pitch=.42, out=.6, extras=('porch',), **{**less(HZ, 'roof_', 'ws', 'wall'), 'wall': 'plaster', 'ws': 'case', 'ww': 1.3, 'wh': 1.35})
@model('hz', 'pakka', 'house', 11, 10, 7.4, 2)
def _(m):
    """two floors of painted block, a slab balcony, rods and a tank on the flat roof"""
    house(m, 10, 8.4, y=-1.2, floors=2, fh=3.1, win_=[1, 3], dx=-2.8, side_win=1, **{**HZ, 'wall': 'plaster', 'par': .75, 'ws': 'case', 'ww': 1.3, 'wh': 1.4}); m.box(-5, 5, -1.2, 0, 2.96, 3.1, CONC, GR); rail(m, -4.95, 4.95, -.05, 3.1, .95, W_, .16 if m.l == 0 else .5, IR, 2); [m.box(s * 4.7 - .14, s * 4.7 + .14, -.3, -.02, -.4, 2.96, '#d8d0c0', PL, skip='u') for s in (-1, 1)]; m.box(-.6, .6, -1.22, -1.14, 3.12, 5.3, W_, WD, paint=2); tank(m, 2.6, -6.4, 6.3, .5, 1.5)
@model('hz', 'galli', 'row', 6, 7, 4.2)
def _(m): house(m, 6, 6.6, y=-.3, win_=1, dx=-1.5, H=2.9, side_win=0, back_win=1, **HZ); poles(m, 5.6, 2.9, -.3, 5, 6.6); trays(m, .4, -2.4, 3.14, 1)
@model('hz', 'galli2', 'row', 7, 7.4, 6.8, 2)
def _(m): house(m, 7, 7, y=-.3, floors=2, fh=2.8, ground='rubble', win_=[1, 2], dx=1.9, side_win=0, back_win=1, **HZ); poles(m, 6.6, 5.6, -.3, 6, 7); m.l < 2 and m.box(-3.5, 3.5, -.3, -.24, 2.74, 2.9, LIN, WD)
@model('hz', 'dukan', 'centre', 15, 9, 4.6)
def _(m):
    """four small shops under one roof, their shutters up, baskets and sacks in front, a tin awning"""
    house(m, 14, 6.6, y=-2.2, win_=0, H=3.4, dx=1.75, side_win=0, back_win=0, **{**HZ, 'wall': 'plaster', 'par': .6}); C = ('#c8622a', '#d9a83a', '#7a4a30', '#e0d0a8', '#a83a28')
    for i in range(4):
        x = -5.25 + 3.5 * i; m.face([(x - 1.35, -2.17, .15), (x + 1.35, -2.17, .15), (x + 1.35, -2.17, 2.55), (x - 1.35, -2.17, 2.55)], (0, 1, 0), '#2a221b', IR, 0, .12); m.box(x - 1.42, x + 1.42, -2.2, -1.98, 2.55, 2.9, W_, IR, paint=2 + i % 2); m.box(x - 1.3, x + 1.3, -2.16, -2.12, 1.1, 1.16, '#8a6a48', WD); m.box(x - 1.3, x + 1.3, -2.16, -2.12, 1.75, 1.81, '#8a6a48', WD)
        if m.l < 2: [m.box(x - 1.2 + .4 * j, x - .88 + .4 * j, -2.15, -2.05, z, z + .24, C[(i + j + int(z)) % 5], IR) for j in range(6) for z in (1.16, 1.81)]; [(m.bar((x - .9 + .6 * j, -1.5, .1), (x - .9 + .6 * j, -1.5, .5), .2, '#b8a078', 8 if m.l == 0 else 5, .26, WD), m.ball((x - .9 + .6 * j, -1.5, .5), .24, C[(i * 2 + j) % 5], .5, 7, 3)) for j in range(4)]
    slab(m, [(-7.2, .1, 2.85), (7.2, .1, 2.85), (7.2, -2.2, 3.25), (-7.2, -2.2, 3.25)], .05); m.box(-7, 7, -2.2, -.2, -.5, .1, CONC, GR, skip='u'); [m.bar((x, 0, 0), (x, 0, 2.84), .05, '#7a8488', 5) for x in (-6.9, -3.5, 0, 3.5, 6.9)]
@model('hz', 'sarai', 'centre', 17, 12, 10.6, 3)
def _(m):
    """the guest house: three floors, a balcony to every room, a glazed dining room below"""
    house(m, 16, 10, y=-1.6, floors=3, fh=3.1, win_=[4, 5, 5], side_win=2, **{**HZ, 'wall': 'plaster', 'par': .8, 'ws': 'case', 'ww': 1.5, 'wh': 1.5}); [(m.box(-8, 8, -1.6, 0, z - .14, z, '#d8d0c0', GR), rail(m, -7.9, 7.9, -.06, z, .95, W_, .2 if m.l == 0 else .6, IR, 2), m.l < 2 and [m.box(x - .08, x + .08, -1.6, -.05, z, z + 2.9, '#d8d0c0', PL) for x in (-4.8, -1.6, 1.6, 4.8)]) for z in (3.1, 6.2)]; [m.box(x - .15, x + .15, -.34, -.04, -.4, 9.2, '#d8d0c0', PL, skip='u') for x in (-7.8, -2.6, 2.6, 7.8)]; m.box(-8.2, 8.2, -1.6, .15, 9.2, 9.36, '#c8c0b0', GR); tank(m, 4, -8, 10.1, .6, 1.8)
@model('hz', 'jamat', 'centre', 17, 13, 9)
def _(m):
    """the village's hall of worship and meeting, plain and well kept: white walls, tall plain windows, a green hipped roof, a lantern of glass on top, a deep porch"""
    house(m, 16, 11, y=-2.4, win_=6, H=4.4, side_win=4, back_win=4, dw=2.0, roof_='hip', rk='tin', rc='#4f7f68', pitch=.42, out=.9, **{**less(HZ, 'roof_', 'ws', 'wall', 'ww', 'wh', 'door', 'dc'), 'wall': 'lime', 'ws': 'case', 'ww': 1.1, 'wh': 2.4, 'door': 'panel', 'dc': '#5a4030', 'trim': '#e8e2d2', 'tp': 0}); m.box(-1.4, 1.4, -9.3, -6.5, 6.3, 7.6, GLASS, IR); [m.box(x - .07, x + .07, y - .07, y + .07, 6.3, 7.6, '#e8e2d2', WD) for x in (-1.4, 0, 1.4) for y in (-9.3, -6.5)]; T_ = (0, -7.9, 8.8); C = [(-1.7, -6.2, 7.6), (1.7, -6.2, 7.6), (1.7, -9.6, 7.6), (-1.7, -9.6, 7.6)]; [slab(m, [a, b, T_], .06, '#4f7f68', ZN, 0) for a, b in zip(C, C[1:] + C[:1])]
    slab(m, [(-4.6, .1, 3.3), (4.6, .1, 3.3), (4.6, -2.4, 3.9), (-4.6, -2.4, 3.9)], .08, '#4f7f68', ZN, 0); [m.box(x - .16, x + .16, -.3, .02, -.4, 3.3, '#eee8da', PL, skip='u') for x in (-4.3, -1.5, 1.5, 4.3)]; m.box(-4.6, 4.6, -2.4, .2, -.4, .3, '#b8b0a0', GR, skip='u')
@model('hz', 'school', 'centre', 22, 9, 5.6)
def _(m): house(m, 21, 6.4, y=-2.3, win_=6, H=3.2, side_win=0, roof_='gable', rk='tin', pitch=.4, extras=('veranda',), **{**less(HZ, 'roof_', 'ws', 'wall'), 'wall': 'lime', 'ws': 'case', 'ww': 1.4, 'wh': 1.3})
@model('hz', 'mawesh', 'out', 7, 6, 3.4, role='shed')
def _(m): B, _p = house(m, 6.4, 5.2, y=-.4, win_=0, side_win=0, back_win=0, H=2.3, dw=1.4, door='board', dc='#6b4f36', **{**less(HZ, 'wall', 'base', 'door', 'dc'), 'wall': 'rubble', 'base': 0}); poles(m, 6.4, 2.3, -.4, 6, 5.2); hay(m, -1, -3, 2.54, 1.5); hay(m, 1.4, -2.6, 2.54, 1.2)
@model('hz', 'diwar', 'yard', 3, .7, 1.2, role='wall')
def _(m): fieldwall(m, ('#9a9184', '#a89e8e', '#8a8276', '#b0a696', '#8f8a80'), 1.05, .6, False)
@model('hz', 'baar', 'yard', 3, .4, 1.5, role='fence')
def _(m):
    """poplar poles laid through forked posts, thorn on top"""
    [m.bar((x, 0, -.3), (x, 0, 1.25), .06, '#7a6048', 6 if m.l == 0 else 4, mat=WD) for x in (-1.4, 0, 1.4)]; [m.bar((-1.55, .04, z), (1.55, -.03, z + .06), .045, '#9a8468', 5 if m.l == 0 else 3, mat=WD) for z in (.3, .65, 1.0)]; m.leaves(n3(m, 120, 50, 20), lambda R: (R.uniform(-1.5, 1.5), R.gauss(0, .12), 1.12 + abs(R.gauss(0, .14))), ('#8a7a5c', '#6f6048', '#a08c68'), .13, (0, .4, 1), .7)
exec(posts_gate('hz', '#9a9184', 'BL', 1.5, '#5f7f8c'))

# ---------------------------------------------------------------------------------------------- the Naryn valley: whitewashed herders' cottages, blue frames, slate-grey roofs
region('nr', 'naryn', native=['songkul'], walls=['#f1eee4', '#ece8dc', '#f4f1ea', '#e6e6de', '#dfe6e6', '#ede4d0'], trims=[['#3f7fb4', '#8c9290'], ['#4a8cc0', '#7f8688'], ['#3a74a8', '#8a5a48'], ['#5a98c4', '#949a98']], farm=['fm_pagliaio', 'fm_staccionata', 'fm_corral'], wear=.3, under={'color': '#b49a78', 'surface': 8})
NR = dict(wall='mud', rk='tin', ws='plainsh', sur='#4a8cc0', trim=W_, tp=2, door='board', dc=W_, base=.45, bk='#8f8a80', pitch=.62, out=.45, gab=.35, ww=.95, wh=1.2, wd=.25)
@model('nr', 'uy', 'house', 11, 8, 6.2)
def _(m): house(m, 10, 6.6, y=-.8, win_=3, dx=-3.4, H=2.8, side_win=1, chim=((2.6, -4.1),), gk='wood', **NR); stacked(m, 3.2, 5.0, -.42, 0, .9)
@model('nr', 'uy2', 'house', 12, 9, 6)
def _(m):
    """a hipped roof and a glazed blue porch"""
    house(m, 11, 7, y=-1.9, win_=4, dx=1.0, H=2.8, side_win=2, roof_='hip', chim=((-2, -5.2),), **NR); B = (-1.9, 1.5, -1.9, -.1); vol(m, B, 2.5, ('#ffffff', WD, 2, None), {'f': [O(-.55, .95, 1.5, 1.2, d=.08)], 'r': [O(0, .95, 1.1, 1.2, d=.08)]}, base=.4, bk='#8f8a80', mono=.35); 
    with side(m, B, 'f'): glazing(m, O(-.55, .95, 1.5, 1.2, d=.08), 0, '#f2efe6', 3, 2); m.box(.55, 1.45, .0, .06, .1, 2.15, '#f2efe6', WD)
@model('nr', 'uy3', 'house', 9, 8, 5.6)
def _(m): house(m, 8, 6.2, y=-.9, win_=2, dx=2.8, H=2.6, axis='y', side_win=2, chim=((0, -4.6),), gk='wood', **NR); gwin(m, 3.4, -.9, .7, .7)
@model('nr', 'katar', 'row', 7, 7, 5.6)
def _(m): house(m, 7, 6.4, y=-.5, win_=1, dx=-1.8, H=2.7, side_win=0, **NR)
@model('nr', 'dukon', 'centre', 10, 9, 6)
def _(m): house(m, 9, 7.4, y=-1.4, win_=2, H=3.0, side_win=1, **{**NR, 'pitch': .5}); slab(m, [(-1.9, .1, 2.5), (1.9, .1, 2.5), (1.9, -1.4, 2.8), (-1.9, -1.4, 2.8)], .06); [m.bar((x, 0, 0), (x, 0, 2.5), .05, '#4a8cc0', 6) for x in (-1.7, 1.7)]; m.box(-1.9, 1.9, -1.4, 0, -.4, .2, CONC, GR, skip='u'); m.box(-4.0, -2.2, -1.1, -.6, .42, .5, '#4a8cc0', WD); [m.box(x - .05, x + .05, -1.1, -.6, 0, .42, '#4a8cc0', WD) for x in (-3.8, -2.4)]
@model('nr', 'saray', 'out', 11, 8, 5.4, role='shed')
def _(m): barn(m, 10, 7.4, 2.8, 'mud', 'tin', None, pitch=.45, loft=False, axis='x', base=.4, bk='#8f8a80')
@model('nr', 'kampa', 'out', 4.4, 4, 3.6, role='woodshed')
def _(m): house(m, 4, 3.4, y=-.3, win_=0, H=2.1, side_win=0, back_win=0, **{**NR, 'wall': 'wood', 'pitch': .5}); stacked(m, 1.1, 1.9, -.05, 0, .7)
@model('nr', 'shtaket', 'yard', 3, .2, 1.2, role='fence')
def _(m): N = n3(m, 17, 9, 1); [m.box(-1.5 + 3 * i / N + .04, -1.5 + 3 * (i + 1) / N - .04, 0, .03, .08, 1.05 + (.05 if i % 2 else 0), W_, WD, paint=2) for i in range(N)]; [m.box(-1.5, 1.5, -.05, 0, z, z + .07, '#cfd4d2', WD) for z in (.28, .8)]
@model('nr', 'duval', 'yard', 3, .5, 1.3, role='wall')
def _(m): m.box(-1.5, 1.5, -.2, .2, -.4, 1.05, '#c8b494', AD, skip='u'); m.box(-1.5, 1.5, -.25, .25, 1.05, 1.17, '#b09a78', AD)
exec(posts_gate('nr', '#e6e2d6', 'PL', 1.5, '#4a8cc0'))

if __name__ == '__main__':
    only = sys.argv[1:]; NOTE = 'tools/blender/homes/homes_w2a.py'; INFO_ = {k: INFO[k] for k in KEYS}; INFO.clear(); INFO.update(INFO_)
    for k in KEYS:
        if not only or k in only: write(k, f'{INFO[k]["name"]}: {NOTE}')
    listed()

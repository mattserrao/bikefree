"""East Flanders' houses: low whitewashed farmhouses with a tarred foot and red pantiles, square farms, brick village rows, an inn, a stone church with a needle spire, a wayside chapel, a pigeon loft. [flanders treatment, 24 Dec 2026]
    python3 tools/blender/homes/homes_vl.py      → models/homes/homes-vl.json      (scene "homes": { "set": "eastflanders" })
From general knowledge of how these places are built, not from a survey."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
n3 = lambda m, a, b, c: (a, b, c)[m.l]
RED, RED2, TAR, SILL, SLATE_, OAKG = '#8f4836', '#7d4030', '#2e2c2b', '#e6dfd0', '#4b5056', '#3f4a3a'
region('vl', 'eastflanders', native=['flanders'], walls=['#f7f4ec', '#f4efe2', '#f8f6f0', '#f1ead9', '#f6f0e4'], trims=[['#2f5a42', '#7a3a2a'], ['#f2eee4', '#7a3a2a'], ['#2f4f6a', '#7a3a2a'], ['#7a2a24', '#7a3a2a'], ['#3a3f3c', '#7a3a2a']], farm=['fm_mais', 'fm_rotoballe', 'fm_balle', 'fm_meli'], wear=.12)
LIME = (W_, T.IR, 1, None)      # (fresh whitewash: the plaster surface has a weathering that reads as mould on white)
WIT = dict(wall=LIME, wd=.25, rk='tile', rc=RED, ws='plainsh', sur=SILL, trim='#f2eee4', door='panel', dc=W_, base=.62, bk=TAR, pitch=.98, out=.32, gab=.12, ww=.95, wh=1.3)
STEEN = dict(wall='brick', rk='tile', rc=RED2, ws='frame', sur=SILL, trim='#f2eee4', door='panel', dc=W_, base=.4, bk='#4c4946', pitch=.95, out=.28, gab=.12)
def nm(f, n): f.__name__ = n; return f
def model(n, cls, W, D, H, fl=1, **o): return lambda f: kit('vl', W, D, H, fl, cls, **o)(nm(f, f'vl_{n}'))
def dormer(m, x, y, z, w=1.3, h=1.35, col=RED, wall=W_, paint=1):
    """a little window standing in the roof's slope, its own small gable"""
    m.box(x - w / 2, x + w / 2, y - 2.2, y, z - .5, z + h, wall, IR if paint else BR, paint=paint, skip='bu'); m.face([(x - w / 2, y, z + h), (x + w / 2, y, z + h), (x, y, z + h + .7)], (0, 1, 0), wall, IR if paint else BR, paint)
    for s in (-1, 1): m.face([(x + s * (w / 2 + .15), y + .14, z + h - .1), (x + s * (w / 2 + .15), y - 2.4, z + h - .1), (x, y - 2.4, z + h + .76), (x, y + .14, z + h + .76)], (s, 0, .9), col, T.TI)
    m.face([(x - w * .32, y + .03, z + .15), (x + w * .32, y + .03, z + .15), (x + w * .32, y + .03, z + h - .1), (x - w * .32, y + .03, z + h - .1)], (0, 1, 0), GLASS, IR, 0, 1); m.l < 2 and [m.box(a, b, y, y + .06, z + .1, z + h - .05, '#f2eee4', WD, skip='b') for a, b in ((x - w * .36, x - w * .29), (x + w * .29, x + w * .36), (x - .03, x + .03))]
def great(m, B, w=3.2, h=3.4, col=OAKG, k='f', x=0):
    """a barn's great doors, a pair, braced"""
    with side(m, B, k):
        m.box(x - w / 2 - .2, x + w / 2 + .2, -.02, .05, .02, h + .22, SILL, GR, skip='bu'); m.box(x - w / 2, x + w / 2, .03, .11, .05, h, col, WD, skip='bu')
        if m.l < 2: m.box(x - .03, x + .03, .1, .14, .05, h, '#22261f', WD, skip='bu'); [m.box(x + s * w / 4 - w * .22, x + s * w / 4 + w * .22, .11, .14, z, z + .14, '#2f382c', WD, skip='b') for s in (-1, 1) for z in (.6, h - .7)]
def vents(m, B, k, n, z, L):      # a barn's slits
    with side(m, B, k): [m.box(-L / 2 + L * (i + .5) / n - .07, -L / 2 + L * (i + .5) / n + .07, .0, .02, z, z + .8, '#1f1a17', IR, skip='b') for i in range(n)]


@model('hoeve', 'house', 17, 8, 7.4)
def _(m): house(m, 17, 7.6, win_=5, dx=-1.4, side_win=2, back_win=3, gw=True, chim=((-5.4, -3.8), (4.6, -3.8)), **WIT); dormer(m, 1.6, -1.5, 3.9); T.pot(m, -2.5, .4); T.pot(m, -.3, .4)
@model('laag', 'house', 10.5, 7, 6.6)
def _(m): house(m, 10.5, 7, win_=3, dx=.4, side_win=2, back_win=2, gw=True, chim=((3.6, -3.5),), extras=('flowers',), **WIT)
@model('vierkant', 'house', 25, 21, 8.4, ell=1)
def _(m):
    """a square farm: the white house to the road, brick barns round its yard, the gate between"""
    with moved(m, lambda q: (q[0] - 4.6, q[1], q[2]), lambda n: n): house(m, 15.6, 7.6, win_=4, dx=.9, side_win=2, back_win=3, gw=True, chim=((-4.6, -3.8), (5.2, -3.8)), **WIT); dormer(m, -2.2, -1.5, 3.9)
    kw = dict(rk='tile', rc=RED2, out=.3, gab=.12, base=.4, bk='#4c4946'); B = (6.9, 12.4, -20.5, -.6); vol(m, B, 3.9, 'brick', {}, h=2.9, axis='y', **kw); great(m, B, 3.4, 3.4); great(m, B, 3.2, 3.2, k='l', x=-3); vents(m, B, 'r', 7, 2.2, 19)
    C = (-12.4, 6.9, -20.5, -14.6); vol(m, C, 3.6, 'brick', {}, h=2.9, axis='x', **kw); great(m, C, 3.2, 3.1, x=-4); vents(m, C, 'b', 6, 2.0, 18)
    [m.box(x - .32, x + .32, -1.1, -.46, -.5, 3.3, '#a8604a', BR, skip='u') for x in (3.65, 6.45)]; m.box(3.3, 6.8, -1.15, -.4, 3.3, 3.75, '#a8604a', BR); m.box(3.2, 6.9, -1.22, -.33, 3.75, 3.9, SILL, GR); m.box(4.0, 6.1, -.85, -.75, .1, 2.6, OAKG, WD)
@model('rij', 'row', 6.4, 9, 8.8, 2)
def _(m): house(m, 6.4, 9, floors=2, fh=2.75, win_=[1, 2], dx=-1.7, side_win=1, back_win=2, chim=((2.4, -4.5),), **STEEN)
@model('rijwit', 'row', 7.6, 8.5, 8.4, 2)
def _(m): house(m, 7.6, 8.5, floors=2, fh=2.7, win_=[2, 3], dx=1.9, side_win=1, back_win=2, chim=((-2.9, -4.2),), **{**WIT, 'pitch': .9})
@model('heren', 'house', 11.5, 9.5, 10.4, 2)
def _(m): house(m, 11.5, 9.5, floors=2, fh=3.15, win_=[4, 5], dx=0, side_win=2, extras=('band',), hip=3.4, chim=((-3.6, -4.7), (3.6, -4.7)), **{**STEEN, 'rk': 'slate', 'rc': SLATE_, 'ws': 'plainsh', 'pitch': .8}); m.l < 2 and T.steps(m, 0, 1.6, 2)
@model('schuur', 'out', 14, 9, 8.2, role='shed')
def _(m): B = (-7, 7, -9, 0); vol(m, B, 4.0, 'brick', {}, h=4.1, axis='x', rk='tile', rc=RED2, out=.3, gab=.12, base=.4, bk='#4c4946'); great(m, B, 3.6, 3.6, x=-1.5); vents(m, B, 'f', 6, 2.6, 13); vents(m, B, 'b', 6, 2.2, 13); [vents(m, B, k, 3, 2.4, 7) for k in 'lr']
@model('stal', 'out', 9.5, 6, 5.6, role='garage')
def _(m): B = (-4.75, 4.75, -6, 0); vol(m, B, 2.7, 'brick', {}, h=2.8, axis='x', rk='tile', rc=RED, out=.3, gab=.12, base=.4, bk='#4c4946'); great(m, B, 2.4, 2.25, x=1.8); great(m, B, 1.1, 2.1, x=-1.6); vents(m, B, 'f', 5, 1.4, 9) if 0 else None; m.l < 2 and m.box(-3.9, -2.9, -.01, .04, 1.2, 1.9, GLASS, IR, skip='b')
@model('herberg', 'centre', 12.5, 9, 8.8, 2)
def _(m):
    house(m, 12.5, 9, floors=2, fh=2.8, win_=[0, 5], dx=0, side_win=2, back_win=3, extras=('shop', 'awning'), chim=((-4.6, -4.5), (4.6, -4.5)), **{**WIT, 'pitch': .85})
    m.l < 2 and (m.box(-6.0, -5.92, .1, 1.1, 5.0, 5.06, IRON), m.box(-6.0, -5.92, .3, 1.05, 4.15, 4.95, W_, WD, paint=2))
@model('kapel', 'yard', 3.6, 4.4, 5.6, role='shrine')
def _(m): B = (-1.8, 1.8, -4, 0); d = O(0, .1, 1.3, 2.3, .65, d=.25); vol(m, B, 2.9, LIME, {'f': [d]}, h=2.2, axis='y', rk='tile', rc=RED, out=.2, gab=.15, base=.45, bk=TAR); T.surround(m, d, 0, .16, .05, SILL, sill=False, key=True); T.door(m, d, 0, W_, False, True, 2); m.box(-.03, .03, -.1, -.04, 5.1, 5.9, IRON); m.box(-.2, .2, -.1, -.04, 5.55, 5.61, IRON)
@model('duiventil', 'yard', 3.2, 2.6, 4.4, role='loft')
def _(m):
    """a pigeon fancier's loft: green boards on posts, a white slatted front with its landing board"""
    [m.box(x - .09, x + .09, y - .09, y + .09, -.4, 1.2, '#5a4a38', WD, skip='u') for x in (-1.4, 1.4) for y in (-.2, -2.3)]; B = (-1.6, 1.6, -2.5, 0); m.box(*B, 1.2, 3.1, '#3f6a50', WD); m.box(-1.45, 1.45, 0, .05, 1.35, 2.95, '#f2eee4', WD, skip='b')
    if m.l < 2: [m.box(x - .24, x + .24, .05, .07, z, z + .45, '#1f2420', IR, skip='b') for x in (-1.05, -.35, .35, 1.05) for z in (1.6, 2.35)]; m.box(-1.6, 1.6, 0, .55, 1.28, 1.34, '#f2eee4', WD); [m.box(-1.5 + .12 * i, -1.46 + .12 * i, .06, .09, 1.55, 2.85, '#f2eee4', WD, skip='bu') for i in range(26 if m.l == 0 else 9)]
    for s in (-1, 1): slab(m, [(-1.9, -1.25 + s * 1.65, 3.0), (1.9, -1.25 + s * 1.65, 3.0), (1.9, -1.25, 3.95), (-1.9, -1.25, 3.95)], .07, RED, T.TI, 0)
    [m.face([(x, 0, 3.1), (x, -2.5, 3.1), (x, -1.25, 3.85)], (s, 0, 0), '#3f6a50', WD) for x, s in ((-1.6, -1), (1.6, 1))]
@model('kerk', 'centre', 13, 27, 38)
def _(m): church(m, 12.5, 26, 'stone', 'slate', tower='front', th=19, spire=17, sur='#d8ccb2', dc=OAKG, pitch=1.05, tcol=SLATE_, wk=None)
@model('muur', 'yard', 3, .4, 1.3, role='wall')
def _(m): m.box(-1.5, 1.5, -.15, .15, -.5, 1.12, '#a8604a', BR, skip='u'); m.box(-1.5, 1.5, -.21, .21, 1.12, 1.22, '#8a4a38', T.TI if 0 else GR); m.l == 0 and m.box(-1.5, 1.5, -.17, .17, -.5, .25, '#4c4946', GR, skip='u')
@model('hek', 'yard', 3.4, .3, 1.3, role='gate')
def _(m):
    [m.box(x - .2, x + .2, -.2, .2, -.4, 1.45, W_, IR, paint=1, skip='u') for x in (-1.6, 1.6)]; [m.box(x - .26, x + .26, -.26, .26, 1.45, 1.56, SILL, GR) for x in (-1.6, 1.6)]
    [m.box(-1.4, 1.4, -.03, .03, z, z + .1, W_, WD, paint=2) for z in (.25, .6, .95)]; m.l < 2 and [m.box(x - .05, x + .05, -.035, .035, .2, 1.1, W_, WD, paint=2) for x in (-1.35, -.02, .02, 1.35)]

if __name__ == '__main__':
    write('vl', f'{INFO["vl"]["name"]}: tools/blender/homes/homes_vl.py', sys.argv[1:]); listed()

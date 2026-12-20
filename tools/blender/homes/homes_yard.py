"""What stands round a house, in any region: hedges, walls, gates, a drive, the bins, the washing, pots, a bench, a dog's house, a garden. [building sets, 20 Dec 2026]
    python3 tools/blender/homes/homes_yard.py        → models/homes/homes-yd.json      (a region's own pieces of the same role come first: homes.js)"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
k = lambda *a, **q: kit('yd', *a, **q)
GREEN = ('#4f6a38', '#5d7a42', '#3f5a30', '#66803f')


@k(3.0, .9, 1.3, 0, 'yard', role='fence')
def yd_seto(m):
    """3 m of clipped hedge"""
    m.box(-1.5, 1.5, -.38, .38, 0, 1.2, '#3f5a30', IR, skip='u'); m.leaves((260, 120, 40)[m.l] // (1 if m.l == 0 else 1), lambda R: (R.uniform(-1.5, 1.5), R.choice((-.4, .4)) * R.uniform(.9, 1.05), R.uniform(.05, 1.2)), ('#3f5a30', '#4a6634', '#56723a', '#355028'), .12, (0, 1, .2), .2)
    m.leaves((120, 50, 0)[m.l], lambda R: (R.uniform(-1.5, 1.5), R.uniform(-.38, .38), 1.21), ('#4a6634', '#56723a'), .12, (0, 0, 1), .2)


@k(3.0, .4, 1.1, 0, 'yard', role='fence')
def yd_murete(m):
    """a low plastered garden wall, painted as the house's own"""
    m.box(-1.5, 1.5, -.15, .15, -.4, .95, W_, PL, paint=1, skip='u'); m.box(-1.55, 1.55, -.2, .2, .95, 1.05, '#c9c2b2', GR)


@k(3.0, .4, 1.6, 0, 'yard', role='gate')
def yd_verja(m):
    """an iron gate between two plastered piers"""
    for x in (-1.3, 1.3): m.box(x - .2, x + .2, -.2, .2, -.4, 1.5, W_, PL, paint=1, skip='u'); m.box(x - .25, x + .25, -.25, .25, 1.5, 1.6, '#c9c2b2', GR)
    m.box(-1.1, 1.1, -.02, .02, 1.25, 1.3, IRON); m.box(-1.1, 1.1, -.02, .02, .12, .17, IRON); m.l < 2 and [m.bar((x, 0, .12), (x, 0, 1.38), .012, IRON, 4) for x in [-1.05 + .15 * i for i in range(15)]]


@k(3.0, .5, 1.2, 0, 'yard', role='fence')
def yd_alambre(m):
    """post and wire"""
    [m.bar((x, 0, -.4), (x, 0, 1.15), .05, '#7a6248', 5, mat=WD) for x in (-1.45, 0, 1.45)]; m.l < 2 and [m.bar((-1.5, 0, z), (1.5, 0, z + .01), .006, '#8f9290', 3) for z in (.35, .65, .95)]


@k(4.0, .6, .9, 0, 'yard', role='wall')
def yd_piedra(m):
    """4 m of dry stone wall"""
    m.box(-2, 2, -.26, .26, -.5, .66, '#8f897e', BL, skip='u'); R = m.r
    for i in range((9, 5, 1)[m.l]): n = (9, 5, 1)[m.l]; x0 = -2 + 4 * i / n; h = .66 + R.uniform(.04, .18); m.box(x0 + .01, x0 + 4 / n - .01, -.22 - R.uniform(0, .06), .22 + R.uniform(0, .06), .64, h, R.choice(('#8f897e', '#7f7a70', '#9a9488')), GR, skip='u')


@k(2.4, 1.2, 1.2, 0, 'yard', role='bottles')
def yd_cubos(m):
    """two bins on wheels"""
    for x, c in ((-.4, '#3f5a3a'), (.4, '#4a4d50')): m.box(x - .3, x + .3, -.35, .35, .05, 1.0, c, IR, gloss=.1); m.box(x - .33, x + .33, -.4, .38, 1.0, 1.06, c, IR, gloss=.1); m.l < 2 and [m.bar((x + s * .22, -.36, .05), (x + s * .22, -.36, .1), .06, '#1b1b1a', 6) for s in (-1, 1)]


@k(2.2, 1.4, 1.0, 0, 'yard', role='flowers')
def yd_macetas(m):
    """pots by the door"""
    T.pot(m, -.6, 0, .3, .48, 1.0, (*GREEN, '#c9575f')); T.pot(m, .1, .15, .24, .38, .7, (*GREEN, '#d9a441')); T.pot(m, .7, -.1, .2, .32, .5, ('#66803f', '#b53a3a', '#e8e0d0'))


@k(1.9, .7, .9, 0, 'yard', role='bench')
def yd_banco(m):
    m.box(-.9, .9, -.22, .22, .44, .5, '#8a6240', WD); m.box(-.9, .9, .18, .24, .5, .9, '#8a6240', WD); [m.box(x - .05, x + .05, -.2, .2, 0, .44, '#3a3836', IR) for x in (-.75, .75)]


@k(1.2, 1.4, 1.1, 0, 'yard', role='pots')
def yd_perro(m):
    """a dog's house"""
    vol(m, (-.5, .5, -.6, .6), .7, ('#8a6a4a', WD, 0, None), {'f': [O(0, .05, .4, .45, d=.05)]}, h=.35, axis='y', out=.08, gab=.06, base=0, z0=0, rk='paint')


@k(4.0, 3.0, .6, 0, 'yard', role='flowers')
def yd_huerta(m):
    """a kitchen garden: raised beds, beans on canes"""
    for i in range(3):
        y = -1 + i; m.box(-1.8, 1.8, y - .35, y + .35, 0, .25, '#7a5c40', WD, skip='u'); m.face([(-1.75, y - .3, .24), (1.75, y - .3, .24), (1.75, y + .3, .24), (-1.75, y + .3, .24)], Z, '#4e3b2a', GR)
        m.leaves((90, 40, 14)[m.l], lambda R: (R.uniform(-1.7, 1.7), y + R.uniform(-.25, .25), .3 + R.uniform(0, .25)), ('#5d7a42', '#6f8a46', '#4f6a38', '#8a9a4a'), .1, (0, 0, 1), .5)
    if m.l < 2: [m.bar((x, -1.3, .25), (x + .05, -1.1, 1.9), .012, '#9a8a60', 3) for x in (-1.6, -1.0, -.4, .2, .8, 1.4)]; m.leaves((80, 30, 0)[m.l], lambda R: (R.uniform(-1.6, 1.4), -1.2, R.uniform(.4, 1.8)), GREEN, .09, (0, 1, .3), .4)


if __name__ == '__main__': write('yd', 'Yard pieces for any region: tools/blender/homes/homes_yard.py', sys.argv[1:]); listed()

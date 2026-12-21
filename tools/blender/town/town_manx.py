"""The Isle of Man's town streets: Ramsey, Onchan, Laxey, Peel. [toolbox regions, 21 Dec 2026]
(owner: "fix the remaining identified issues"; Snaefell's old streets read continental — red brick, stone arches — on the Basque and Nord kits)

    python3.11 tools/blender/town/town_manx.py [im]
        im  a whitewashed cottage under slate with a stack at each gable, Victorian terraces with a canted bay, a terrace with its shop front,
            a pub with its dark-painted ground floor, a Methodist chapel gable-end to the street with round-headed windows      → models/town/town-im.json

Paint: 1 the wall's (whitewash, cream, pale pastels: scene "oldTown.walls"), 2 doors, frames and the pub's front (scene "oldTown.trims": the pairs).
Roofs are slate, stacks rendered with clay pots. Axes and everything else: town.py.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
from town import GLASS, GR, IR, O, PL, SL, WD, body, door, glazing, house, lamp, pot, rows
from town_cape import pitched
from town_medi import shop
SETS = {}
def kit(k, W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); SETS.setdefault(k, []).append(f.__name__); return f
    return add
W_, SLATE, SILL, CREAM = '#ffffff', '#4f5459', '#e6e2d8', '#f2ede2'


def stack(m, x, y, z, h=1.1, w=.9):
    """a rendered chimney stack on the ridge, its clay pots"""
    m.box(x - w / 2, x + w / 2, y - .35, y + .35, z - 1.0, z + h, W_, PL, skip='u', paint=1); m.box(x - w / 2 - .06, x + w / 2 + .06, y - .41, y + .41, z + h, z + h + .1, SILL, GR)
    if m.l < 2: [m.bar((x + q, y, z + h + .1), (x + q, y, z + h + .45), .1, '#a3603f', 6 if m.l == 0 else 4, mat=GR) for q in (-w * .25, w * .25)]


def sash(m, o, y=0):
    """a painted sash window: a stone-coloured sill, a plain painted surround, two by two panes"""
    m.l < 2 and m.box(o.x0 - .1, o.x1 + .1, y - .02, y + .1, o.z - .1, o.z, SILL, GR, skip='b')
    m.l < 2 and [m.box(a, b, y - .02, y + .04, o.z, o.z1 + .08, W_, WD, skip='bu', paint=2) for a, b in ((o.x0 - .08, o.x0), (o.x1, o.x1 + .08))]
    m.l < 2 and m.box(o.x0 - .08, o.x1 + .08, y - .02, y + .04, o.z1, o.z1 + .1, W_, WD, skip='b', paint=2)
    glazing(m, o, y, W_, 2 if m.l == 0 else 1, 2, .7 if m.r.random() < .2 else 0)


def bay(m, x, w, z0, z1, y=0, d=.7):
    """a canted bay window on the ground floor, a slate lid"""
    a, b = x - w / 2, x + w / 2; s = w * .22
    P = [(a, y), (a + s, y + d), (b - s, y + d), (b, y)]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = (-(y1 - y0), x1 - x0, 0); m.face([(x0, y0, z0), (x1, y1, z0), (x1, y1, z0 + .7), (x0, y0, z0 + .7)], n, W_, PL, 1)
        zc = z0 + .7 + (z1 - z0 - .7) * .55      # (net curtains in the lower part, the glass above)
        m.face([(x0, y0, z0 + .7), (x1, y1, z0 + .7), (x1, y1, zc), (x0, y0, zc)], n, '#f4eee0', IR, 0, 0, .35)
        m.face([(x0, y0, zc), (x1, y1, zc), (x1, y1, z1), (x0, y0, z1)], n, GLASS, IR, 0, 1, 0)
        m.l < 2 and m.bar((x0, y0, zc), (x1, y1, zc), .03, W_, 4, paint=2, mat=WD)
        m.l < 2 and m.bar((x0, y0, z0 + .7), (x0, y0, z1), .045, W_, 4, paint=2, mat=WD)
    m.face([(a - .1, y - .02, z1 + .25), (b + .1, y - .02, z1 + .25), (b - s + .05, y + d + .12, z1), (a + s - .05, y + d + .12, z1)], (0, .4, 1), SLATE, SL)
    m.face([(a, y, z1), (a + s, y + d, z1), (b - s, y + d, z1), (b, y, z1)], (0, 0, -1), W_, PL, 1)


def slate(m, W, H, D, h=2.4, out=.3):
    pitched(m, W, H, D, SLATE, SL, out, h, W_)


# ============================================================================================== im
@kit('im', 9.0, 6.0, 1, things=[['vasi', .4, 1.0]])
def bwaane(m):
    """a whitewashed cottage: thick walls, small sashes, the door in the middle, a slate roof with a stack at each gable"""
    W, H, D = 9.0, 3.2, 7; d = O(0, .2, .95, 2.05, d=.38); F = rows((-2.6, 2.6), 1.0, .8, 1.05, d=.38); body(m, W, H, D, [d] + F, W_, PL, 1); [sash(m, o) for o in F]; door(m, d, 0, W_, False, False, 2)
    slate(m, W, H, D, 2.6); [stack(m, s * (W / 2 - .5), -D / 2, H + 2.6, 1.0) for s in (-1, 1)]; m.box(-.7, .7, 0, .45, -.3, .14, '#8f8a80', GR, skip='bu')


@kit('im', 6.2, 9.2, 2)
def terrace(m):
    """a Victorian terrace house: a canted bay below, two sashes above, a panelled door with its fanlight"""
    W, H, D = 6.2, 6.4, 10; d = O(1.9, .2, 1.0, 2.6, d=.3); F = rows((-.9, 1.9), 3.7, .95, 1.6, d=.2); body(m, W, H, D, [d] + F, W_, PL, 1, base=.4)
    bay(m, -1.1, 3.0, .15, 2.6); [sash(m, o) for o in F]; door(m, d, 0, W_, False, True, 2); m.l < 2 and m.box(d.x0 - .14, d.x1 + .14, -.02, .1, d.z1, d.z1 + .16, SILL, GR, skip='b')
    m.box(-W / 2, W / 2, 0, .12, H - .3, H - .12, SILL, GR, skip='b'); slate(m, W, H, D, 2.6); stack(m, -W / 2 + .45, -D / 2, H + 2.6, 1.2, 1.1)


@kit('im', 6.6, 9.2, 2, things=[['panca', .3, 1.0]])
def siop(m):
    """a terrace with its shop front: a fascia over the window, pilasters, the house door beside it"""
    W, H, D = 6.6, 6.6, 11; G = [O(-.7, .12, 3.6, 2.7, d=.3), O(2.35, .12, .95, 2.5, d=.3)]; F = rows((-1.4, 1.4), 3.9, .95, 1.6, d=.2); body(m, W, H, D, G + F, W_, PL, 1)
    shop(m, G[0], 0, .9); door(m, G[1], 0, W_, False, True, 2); [sash(m, o) for o in F]; m.box(-W / 2 + .1, W / 2 - .1, -.02, .16, 3.0, 3.5, W_, WD, skip='b', paint=2)
    slate(m, W, H, D, 2.5); stack(m, W / 2 - .45, -D / 2, H + 2.5, 1.2, 1.1); lamp(m, 1.2, 3.3, .45)


@kit('im', 11.0, 9.6, 2, rare=.2, things=[['tavolini', -.3, 1.2]])
def thie_oast(m):
    """the pub: its ground floor painted dark with gold lettering on the fascia, cream render above, a hanging lamp"""
    W, H, D = 11.0, 6.8, 11; G = [O(-3.4, .4, 2.0, 1.7, d=.25), O(0, .12, 1.2, 2.5, d=.3), O(3.4, .4, 2.0, 1.7, d=.25)]; F = rows((-3.4, 0, 3.4), 4.0, 1.0, 1.6, d=.2)
    body(m, W, H, D, G + F, CREAM, PL, 1, ground=(3.2, '#24302a', WD, 2)); [glazing(m, o, 0, '#e8e2d2', 2, 3, .9) for o in (G[0], G[2])]; door(m, G[1], 0, '#24302a', False, True, 2); [sash(m, o) for o in F]
    m.l < 2 and m.box(-W / 2 + .2, W / 2 - .2, -.02, .12, 2.55, 3.05, '#24302a', WD, skip='b', paint=2); m.l == 0 and [m.box(x - .12, x + .12, .12, .13, 2.68, 2.92, '#c9a24a', IR, skip='b') for x in [-3 + .45 * i for i in range(14)]]
    slate(m, W, H, D, 2.8); [stack(m, s * (W / 2 - .5), -D / 2, H + 2.8, 1.2) for s in (-1, 1)]; lamp(m, -1.2, 3.4, .55)


@kit('im', 10.0, 11.0, 1, rare=.4)
def chapel(m):
    """a Methodist chapel, gable-end to the street: round-headed windows, a date stone, slate"""
    W, H, D = 10.0, 6.6, 16; d = O(0, .2, 1.6, 3.2, rise=.8, d=.35); F = [O(x, 1.6, 1.3, 3.6, rise=.65, d=.3) for x in (-3.0, 3.0)]; body(m, W, H, D, [d] + F, W_, PL, 1, base=.5)
    [glazing(m, o, 0, W_, 3 if m.l == 0 else 1, 2, .3) for o in F]; door(m, d, 0, '#5a3a26', False, False, 0)
    h = 4.2
    for s in (-1, 1): m.face([(s * (W / 2 + .3), .3, H - .1), (s * (W / 2 + .3), -D - .3, H - .1), (0, -D - .3, H + h), (0, .3, H + h)], (s * h, 0, W / 2), SLATE, SL)
    m.face([(-W / 2, 0, H), (W / 2, 0, H), (0, 0, H + h)], (0, 1, 0), W_, PL, 1)
    m.l < 2 and [m.box(a, b, -.02, .14, z0, z1, SILL, GR, skip='b') for a, b, z0, z1 in ((-W / 2 - .1, W / 2 + .1, H - .2, H), (-.7, .7, H + 1.2, H + 1.9))]


NOTE = {'im': 'The Isle of Man\'s town streets'}
if __name__ == '__main__':
    for k in sys.argv[1:] or SETS: T.write(f'models/town/town-{k}.json', SETS[k], f'{NOTE[k]}: tools/blender/town/town_manx.py')

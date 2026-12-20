"""The old streets of the Cape, with the depth of the Italian one: town.py's walls, openings and shade, other carpentry. [south africa finish, 20 Dec 2026]
(owner: "South Africa as an action item")

    python3.11 tools/blender/town/town_cape.py [za]
        za  Franschhoek, Simon's Town, Prince Albert: white gables under thatch, iron lace verandas, shops with posts on the pavement, flat-roofed Karoo houses, garden walls   → models/town/town-za.json

Paint: 1 the wall's, 2 doors and shutters, 3 iron roofs, posts and lace (scene "oldTown.trims": the pairs). Axes and everything else: town.py.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
from town import BL, GLASS, GR, IR, IRON, O, PL, STONE, TI, WD, ZN, Z, body, chimney, door, flowerbox, glazing, house, ivy, lamp, pot, recess, rows, shutters, steps, wall
from town_medi import shop
SETS = {}
def kit(k, W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); SETS.setdefault(k, []).append(f.__name__); return f
    return add
W_, LIME, THATCH, STEEN = '#ffffff', '#ece8dc', '#7a6a50', '#8f857a'


def gable(m, x, w, H, h, y=.06, style=0, depth=.45, window=True):
    """a baroque gable in white plaster: scrolls, steps and a small pediment"""
    P = [(1, 0), (.98, .1), (.80, .16), (.70, .30), (.72, .44), (.60, .52), (.44, .58), (.40, .74), (.36, .82), (.22, .90), (.08, 1.0)] if style == 0 else [(1, 0), (.94, .22), (.74, .34), (.70, .52), (.48, .60), (.44, .80), (.20, .86), (.14, 1.0)] if style == 1 else [(1, 0), (.86, .3), (.62, .42), (.58, .66), (.30, .78), (.02, 1.0)]
    P = P[::1 if m.l == 0 else 2] + ([P[-1]] if m.l and (len(P) - 1) % 2 else []); L = [(x - w / 2 * a, H + h * b) for a, b in P] + [(x + w / 2 * a, H + h * b) for a, b in reversed(P)]
    for (a, za), (b, zb) in zip(L, L[1:]):
        if abs(b - a) > .002:
            a_, b_ = min(a, b), max(a, b); m.face([(a, y, H - .3), (b, y, H - .3), (b, y, zb), (a, y, za)], (0, 1, 0), LIME, PL); m.face([(a, y - depth, H - .3), (b, y - depth, H - .3), (b, y - depth, zb), (a, y - depth, za)], (0, -1, 0), LIME, PL)
        N = (-(zb - za), 0, b - a); m.face([(a, y, za), (b, y, zb), (b, y - depth, zb), (a, y - depth, za)], N, LIME, PL)
        if m.l == 0: q = .09; L_ = math.hypot(b - a, zb - za) or 1; nx, nz = -(zb - za) / L_ * q, (b - a) / L_ * q; m.face([(a, y + .06, za), (b, y + .06, zb), (b - nx, y + .06, zb - nz), (a - nx, y + .06, za - nz)], (0, 1, 0), '#f6f3ea', PL); m.face([(a, y + .06, za), (b, y + .06, zb), (b, y, zb), (a, y, za)], N, '#f6f3ea', PL)
    m.l < 2 and m.box(x - w * .24, x + w * .24, y, y + .07, H - .02, H + .1, '#f6f3ea', PL, skip='b')
    if window and m.l < 2: o = O(x, H + h * .16, w * .19, h * .34, d=.0); m.box(o.x0 - .08, o.x1 + .08, y, y + .05, o.z - .08, o.z1 + .08, '#f6f3ea', PL, skip='b'); m.face([(o.x0, y + .055, o.z), (o.x1, y + .055, o.z), (o.x1, y + .055, o.z1), (o.x0, y + .055, o.z1)], (0, 1, 0), GLASS, IR, 0, 1); m.box(x - .02, x + .02, y + .05, y + .075, o.z, o.z1, '#f6f3ea', WD, skip='b')


def pitched(m, W, H, D, col=THATCH, mat=WD, out=.45, h=2.9, ends=LIME):
    """a steep roof along the street"""
    mid = -D / 2; m.face([(-W / 2 - .1, out, H - .12), (W / 2 + .1, out, H - .12), (W / 2 + .1, mid, H + h), (-W / 2 - .1, mid, H + h)], (0, h, D / 2), col, mat, 3 if mat == ZN else 0); m.face([(-W / 2 - .1, -D - out, H - .12), (W / 2 + .1, -D - out, H - .12), (W / 2 + .1, mid, H + h), (-W / 2 - .1, mid, H + h)], (0, -h, D / 2), col, mat, 3 if mat == ZN else 0); m.box(-W / 2 - .1, W / 2 + .1, out - .12, out, H - .34, H - .1, col if mat == WD else W_, mat if mat == WD else WD, skip='b', paint=3 if mat == ZN else 0)
    for x, s in ((-W / 2, -1), (W / 2, 1)): m.face([(x, 0, H), (x, -D, H), (x, mid, H + h)], (s, 0, 0), ends, PL)
    m.box(-W / 2 - .1, W / 2 + .1, mid - .16, mid + .16, H + h - .12, H + h + .1, '#b8ae9c' if mat == WD else '#8a9094', GR, skip='u')


def sash(m, o, y=0, sh=True):
    """a tall sash window of small panes in a thick white frame, half shutters"""
    m.l < 2 and m.box(o.x0 - .12, o.x1 + .12, y - .02, y + .07, o.z - .12, o.z, LIME, PL, skip='b'); [m.box(x - .05, x + .05, y - .02, y + .04, o.z, o.z1, '#f0ece0', WD, skip='bu') for x in (o.x0, o.x1)] if m.l < 2 else None; m.l < 2 and m.box(o.x0 - .1, o.x1 + .1, y - .02, y + .05, o.z1, o.z1 + .1, '#f0ece0', WD, skip='b'); glazing(m, o, y, '#f0ece0', 4 if m.l == 0 else 2, 3, .8 if m.r.random() < .2 else 0); sh and shutters(m, o, y, 'flat', False, .12)


def stoep(m, W, d=1.7, h=.36, gap=None, col=STEEN):
    """the raised terrace before the house, a bench of plaster at each end"""
    m.box(-W / 2, W / 2, 0, d, -.8, h, col, BL, skip='bu'); m.box(-W / 2 - .02, W / 2 + .02, 0, d + .05, h, h + .05, '#a59a8a', GR, skip='bu'); gap is not None and [m.box(gap - .9, gap + .9, d, d + .32 * (2 - i), -.4, h * (i + 1) / 2 - .02, col, GR, skip='bu') for i in range(2)]
    if m.l < 2: [m.box(s * W / 2 - s * .5, s * W / 2, .1, d - .05, h, h + .55, LIME, PL, skip='u') for s in (-1, 1)]


def lace(m, x0, x1, y, z0, z1, posts, roof=None, rail=False, d=0):
    """cast-iron posts with lace between them, a curved iron roof"""
    P = [x0 + .08 + (x1 - x0 - .16) * i / posts for i in range(posts + 1)]; [m.bar((x, y, z0), (x, y, z1), .05, W_, 6 if m.l == 0 else 4, paint=3, mat=IR) for x in P]; m.box(x0, x1, y - .04, y + .04, z1 - .1, z1, W_, IR, skip='b' if 0 else '', paint=3)
    if m.l == 2: m.face([(x0, y, z1 - .4), (x1, y, z1 - .4), (x1, y, z1 - .1), (x0, y, z1 - .1)], (0, 1, 0), W_, IR, 3, ao=.75); return
    n = round((x1 - x0) / (.14 if m.l == 0 else .3))
    for i in range(n): x = x0 + (i + .5) * (x1 - x0) / n; b = .2 + .12 * abs(math.cos(math.pi * i * posts / n)); m.bar((x, y, z1 - .1), (x, y, z1 - .1 - b), .012, W_, 3, paint=3); m.l == 0 and m.ball((x, y, z1 - .12 - b), .03, W_, 1, 5, 3, paint=3)
    m.box(x0, x1, y - .012, y + .012, z1 - .24, z1 - .215, W_, IR, paint=3)
    if m.l == 0: [m.face([(x, y, z1 - .85), (x + s * .5, y, z1 - .22), (x, y, z1 - .22)], (0, q, 0), W_, IR, 3, ao=.8) for x in P for s in (-1, 1) if x0 < x + s * .4 < x1 for q in (1, -1)] if 0 else None
    if rail:
        zr = z0 + (.95 if not isinstance(rail, float) else rail); m.bar((x0, y, zr), (x1, y, zr), .028, W_, 4, paint=3); m.bar((x0, y, z0 + .1), (x1, y, z0 + .1), .018, W_, 4, paint=3); k = round((x1 - x0) / (.13 if m.l == 0 else .3)); [m.bar((x0 + (x1 - x0) * i / k, y, z0 + .1), (x0 + (x1 - x0) * i / k, y, zr), .011, W_, 3, paint=3) for i in range(k + 1)]


def sink(m, x0, x1, y0, y1, z0, z1):
    """a curved corrugated roof over a veranda"""
    Q = [(0, 1), (.35, .93), (.7, .66), (1, 0)] if m.l < 2 else [(0, 1), (1, 0)]; S = [(y0 + (y1 - y0) * a, z0 + (z1 - z0) * b) for a, b in Q]
    for (a, p), (b, q) in zip(S, S[1:]): m.face([(x0, a, p), (x1, a, p), (x1, b, q), (x0, b, q)], (0, p - q + .01, b - a), W_, ZN, 3); m.face([(x0, a, p - .03), (x1, a, p - .03), (x1, b, q - .03), (x0, b, q - .03)], (0, -(p - q) - .01, -(b - a)), '#c9c4b8', ZN)


# ============================================================================================== za
@kit('za', 13.6, 7.2, 1, rare=.1, things=[['vasi', -.3, 2.2]])
def opstal(m):
    """a homestead: thatch, the great gable over the door, green shutters, the stoep"""
    W, H, D = 13.6, 3.7, 8; d = O(0, .36, 1.5, 2.6, d=.3); F = rows((-5.2, -2.7, 2.7, 5.2), 1.0, 1.15, 2.0, d=.2); body(m, W, H, D, [d] + F, LIME, PL, 0); [sash(m, o) for o in F]; door(m, d, 0, W_, False, True, 2); m.l < 2 and [m.box(d.x0 + a, d.x0 + b, -.02, .08, d.z, d.z1 + .12, '#f0ece0', PL, skip='b') for a, b in ((-.18, 0), (1.5, 1.68))]
    pitched(m, W, H, D, h=3.3); gable(m, 0, 4.6, H, 3.1); stoep(m, W, 1.8, .36, 0); [chimney(m, x, -D / 2, H + 3.1, .8) for x in (-6.2, 6.2)]; pot(m, -1.4, 1.2, .28, .46, 1.0); pot(m, 1.4, 1.2, .28, .46, 1.0)


@kit('za', 8.4, 7.4, 1)
def gewel(m):
    """a town house with its gable to the street"""
    W, H, D = 8.4, 4.0, 10; d = O(0, .3, 1.3, 2.6, .0, d=.28); F = rows((-2.6, 2.6), .95, 1.3, 2.1, d=.2); body(m, W, H, D, [d] + F, W_, PL, 1); [sash(m, o) for o in F]; door(m, d, 0, W_, False, True, 2); pitched(m, W, H, D, '#ffffff', ZN, .35, 2.2, W_); gable(m, 0, 6.8, H, 3.0, style=1); stoep(m, W, 1.5, .3, 0); m.l < 2 and m.box(-W / 2, W / 2, 0, .06, H - .34, H - .1, '#f6f3ea', PL, skip='b'); pot(m, 1.2, 1.0, .24, .4, .8); lamp(m, -.95, 2.75, .45)


@kit('za', 9.6, 5.4, 1, things=[['vasi', .46, 2.0]])
def broekie(m):
    """a Victorian cottage: iron lace along the stoep, a bay window, an iron roof"""
    W, H, D = 9.6, 3.9, 9; d = O(.2, .36, 1.2, 2.5, .0, d=.25); F = rows((-2.9, 3.2), .95, 1.5, 2.1, d=.2); body(m, W, H, D, [d] + F, W_, PL, 1); [sash(m, o, sh=o.x > 0) for o in F]; door(m, d, 0, W_, False, True, 2); pitched(m, W, H, D, '#ffffff', ZN, .3, 2.2, W_); stoep(m, W, 2.0, .36, .2); sink(m, -W / 2, W / 2, 0, 2.05, 2.95, 3.55); lace(m, -W / 2, W / 2, 1.92, .41, 2.96, 4); chimney(m, -3.6, -D / 2, H + 2.0, .8)
    m.l < 2 and [m.box(x - .9, x + .9, .15, .6, .78, .84, '#6b4a30', WD) or [m.box(x + q, x + q + .07, .2, .55, .41, .78, '#6b4a30', WD) for q in (-.85, .78)] for x in (-2.9,)]; ivy(m, 3.9, 4.7, .4, 3.4, 220)


@kit('za', 10.4, 6.6, 1, things=[['tavolini', -.28, 1.2], ['tavolini', .3, 1.2]])
def winkel(m):
    """shops behind a pavement veranda on posts, a parapet with the year on it"""
    W, H, D = 10.4, 5.6, 10; G = [O(-3.4, .16, 2.7, 2.6, d=.35), O(-.9, .16, 1.2, 2.6, d=.35), O(2.6, .16, 3.8, 2.6, d=.35)]; body(m, W, H, D, G, W_, PL, 1); [shop(m, o, 0, .95) for o in G]; sink(m, -W / 2, W / 2, 0, 2.5, 3.45, 4.15); lace(m, -W / 2, W / 2, 2.4, .1, 3.46, 4); m.box(-W / 2, W / 2, 0, .12, 4.75, 4.95, '#f6f3ea', PL, skip='b'); m.face([(-W / 2, 0, H - .6), (W / 2, 0, H - .6), (W / 2, -D, H - .6), (-W / 2, -D, H - .6)], (0, 0, 1), '#9a9284', ZN)
    gable(m, 0, 4.6, H, 1.3, style=2, window=False); m.box(-W / 2, W / 2, -.3, .08, H - .1, H + .06, '#f6f3ea', PL, skip='u'); [m.box(x - .2, x + .2, -.25, .12, H - .1, H + .5, '#f6f3ea', PL, skip='u') for x in (-W / 2 + .2, W / 2 - .2)]; m.l == 0 and [m.box(x - .07, x + .07, .07, .1, H + .25, H + .55, '#8a8070', PL, skip='b') for x in (-.45, -.15, .15, .45)]


@kit('za', 8.8, 8.4, 2)
def admiral(m):
    """a seafront house of Simon's Town: two floors, lace on both, a stone foot"""
    W, H, D = 8.8, 7.3, 10; G = [O(-2.8, .14, 2.4, 2.6, d=.35), O(0, .14, 1.2, 2.6, d=.3), O(2.8, .14, 2.4, 2.6, d=.35)]; F = rows((-2.8, 0, 2.8), 4.1, 1.15, 2.3, d=.2); body(m, W, H, D, G + F, W_, PL, 1, ground=(3.35, '#a39a8a', BL, 0)); shop(m, G[0], 0); shop(m, G[2], 0); door(m, G[1], 0, W_, False, True, 2); [sash(m, o, sh=True) for o in F]
    m.box(-W / 2, W / 2, 0, 1.75, 3.55, 3.72, '#8a6a48', WD, skip='b'); lace(m, -W / 2, W / 2, 1.68, .1, 3.56, 3); lace(m, -W / 2, W / 2, 1.68, 3.72, 6.4, 3, rail=True); sink(m, -W / 2, W / 2, 0, 1.85, 6.4, 7.0); pitched(m, W, H, D, '#ffffff', ZN, .35, 1.9, W_); gable(m, 0, 3.4, H, 2.0, style=2); chimney(m, 3.6, -D / 2, H + 1.8, .7)


@kit('za', 9.2, 4.8, 1)
def karoo_(m):
    """a flat-roofed house of the dry interior: a moulded parapet, deep shade, a vine"""
    W, H, D = 9.2, 4.6, 9; d = O(0, .34, 1.2, 2.5, d=.3); F = rows((-2.8, 2.8), 1.0, 1.05, 1.8, d=.25); body(m, W, H, D, [d] + F, W_, PL, 1); [sash(m, o) for o in F]; door(m, d, 0, W_, paint=2); stoep(m, W, 1.6, .3, 0); m.box(-W / 2, W / 2, 0, .14, H - .5, H - .34, '#f6f3ea', PL, skip='b'); m.box(-W / 2, W / 2, -.25, .1, H, H + .14, '#f6f3ea', PL, skip='u'); [m.box(x - .24, x + .24, -.25, .1, H + .14, H + .42, '#f6f3ea', PL, skip='u') for x in (-W / 2 + .24, 0, W / 2 - .24)]
    m.face([(-W / 2, 0, H - .3), (W / 2, 0, H - .3), (W / 2, -D, H - .3), (-W / 2, -D, H - .3)], (0, 0, 1), '#a39884', ZN); [m.box(x - .05, x + .05, 1.5, 1.6, .3, 2.7, '#6b5036', WD, skip='u') for x in (-4.3, -1.5, 1.5, 4.3)]; m.box(-4.4, 4.4, 1.5, 1.6, 2.7, 2.8, '#6b5036', WD); m.l < 2 and [m.box(x - .03, x + .03, 0, 1.75, 2.8, 2.86, '#6b5036', WD) for x in [-4.2 + 1.2 * i for i in range(8)]]; m.leaves(420, lambda R: (R.uniform(-4.4, 4.4), R.uniform(.1, 1.8), 2.9 + R.gauss(0, .1)), ('#6f8a40', '#5d7a36', '#8a9c4a', '#4f6a30'), .17, (0, .3, 1))


@kit('za', 8.0, 2.4, 1, rare=.3)
def tuinmuur(m):
    """a white garden wall with a moulded gate, roses along it and an oak behind"""
    W, H, D = 8.0, 1.35, 8; wall(m, -W / 2, -.75, -1.2, H, 0, [], LIME, PL, 0); wall(m, .75, W / 2, -1.2, H, 0, [], LIME, PL, 0); m.face([(-W / 2, -.3, -1.2), (W / 2, -.3, -1.2), (W / 2, -.3, H), (-W / 2, -.3, H)], (0, -1, 0), LIME, PL); [m.box(a, b, -.36, .06, H, H + .1, '#f6f3ea', PL, skip='u') for a, b in ((-W / 2, -.75), (.75, W / 2))]
    for x in (-.95, .95): m.box(x - .24, x + .24, -.4, .1, -1.2, 2.2, LIME, PL, skip='u'); m.box(x - .3, x + .3, -.46, .16, 2.2, 2.32, '#f6f3ea', PL); m.ball((x, -.15, 2.5), .2, LIME, 1, 8, 5, mat=PL)
    m.l < 2 and [m.box(x - .025, x + .025, -.16, -.12, .05, 1.3 - .25 * abs(x), W_, WD, paint=2) for x in [-.65 + .13 * i for i in range(11)]]; m.leaves(420, lambda R: (R.choice((-1, 1)) * R.uniform(1.4, 3.9), -.1 + R.gauss(0, .16), H + .1 + R.gauss(0, .26)), ('#4f6a38', '#5d7a42', '#e6dcd0', '#d98aa0', '#c9485a'), .12, (0, .6, .6))
    R = random.Random(4); m.line([(-1.6, -4, -.5), (-1.5, -4, 2.8), (-1.2, -3.8, 4.4)], .26, '#6b5a48', 8, mat=WD); S = [(-1.4 + R.gauss(0, 1.2), -4 + R.gauss(0, 1.1), 5.6 + R.gauss(0, .9)) for _ in range(13)]; m.leaves(1100, lambda R: (lambda c: (c[0] + R.gauss(0, .65), c[1] + R.gauss(0, .65), c[2] + R.gauss(0, .5)))(R.choice(S)), ('#4f6a34', '#5f7a3c', '#435c2e', '#6f8a46'), .24, (0, .5, .8))


NOTE = {'za': 'Old towns of the Cape'}
if __name__ == '__main__':
    for k in sys.argv[1:] or SETS: T.write(f'models/town/town-{k}.json', SETS[k], f'{NOTE[k]}: tools/blender/town/town_cape.py')

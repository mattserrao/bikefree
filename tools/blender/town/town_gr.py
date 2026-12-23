"""Athens on the marathon road: the polykatoikia rows of the avenues, the neoclassical houses of the old quarters, a kafeneio, a Marathon village house. [run 2, 20 Dec 2026]
(owner: "Athens and Sydney" first in run 2; Athens's weakness was flat walls with plain windows and villas standing loose in the grass)

    python3.11 tools/blender/town/town_gr.py        → models/town/town-gr.json

A polykatoikia: shops behind a deep ground floor, then a balcony slab across the whole front on every floor, the rail half solid half aluminium,
canvas awnings let down from the slab above, pot plants and an air-conditioner on each, the top floor set back, water heaters on the roof.
Paint: 1 the wall's, 2 doors and shutters, 3 the awnings (scene "oldTown.trims": the pairs). Axes and everything else: town.py.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
from town import BR, DARK, GLASS, GR, IR, IRON, O, PL, SL, STONE, STONE2, TI, TILE, WD, ZINC, awning, body, cables, door, downpipe, eaves, flowerbox, glazing, house, lamp, pot, shutters, steps, surround
SETS = {}
def kit(k, W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); SETS.setdefault(k, []).append(f.__name__); return f
    return add
W_, SLAB, ALU, MARBLE = '#ffffff', '#d9d4c8', '#b9bcbd', '#e6e2d8'


def shopfront(m, o, lit=.9):
    """an aluminium shop front: glass to the floor, a fascia board, a steel roller box over it"""
    glazing(m, o, 0, '#9a9d9e', 1, max(2, round(o.w / 1.4)), lit, False)
    if m.l == 2: return
    m.box(o.x0 - .12, o.x1 + .12, -.02, .08, o.z1, o.z1 + .55, W_, WD, skip='b', paint=2); m.box(o.x0 - .1, o.x1 + .1, .0, .24, o.z1 + .55, o.z1 + .78, '#8f9294', IR, skip='b')
    if m.l == 0: [m.box(o.x - o.w * .32 + o.w * .64 * i / 9, o.x - o.w * .32 + o.w * .64 * i / 9 + .2, .08, .09, o.z1 + .14, o.z1 + .42, '#f2eee4', glow=.15, skip='b') for i in range(10) if i % 4 != 3]


def rail(m, x0, x1, z, y, solid=False, h=1.0):
    """a balcony's edge: a low plastered wall, or an aluminium rail with its uprights"""
    if solid: m.box(x0, x1, y - .14, y, z, z + h, W_, IR, skip='bu', paint=1); m.box(x0 - .02, x1 + .02, y - .17, y + .03, z + h, z + h + .06, MARBLE, GR); return
    m.bar((x0, y - .05, z + h), (x1, y - .05, z + h), .03, ALU, 4, gloss=.4); m.l < 2 and m.bar((x0, y - .05, z + .12), (x1, y - .05, z + .12), .015, ALU, 4)
    if m.l < 2:
        n = max(2, round((x1 - x0) / (.22 if m.l == 0 else .6)))
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; m.bar((x, y - .05, z + .12), (x, y - .05, z + h), .01 if m.l == 0 else .016, ALU, 3)


def aircon(m, x, y, z):
    if m.l == 2: return
    m.box(x - .42, x + .42, y - .3, y, z, z + .58, '#eeece6', IR, skip='u'); m.l == 0 and m.bar((x + .1, y + .002, z + .29), (x + .1, y + .002, z + .29 + .001), .2, '#9a9c9c', 10)


def heaters(m, W, H, D, n=3):
    """flat roof: the solar water heaters (a white tank over a dark panel), aerials"""
    for i in range(n):
        x = -W / 2 + 1.6 + (W - 3.2) * (i + .5) / n; y = -D * (.35 + .25 * (i % 2))
        m.face([(x - .9, y + .8, H + .25), (x + .9, y + .8, H + .25), (x + .9, y - .4, H + 1.2), (x - .9, y - .4, H + 1.2)], (0, .6, 1), '#2b3440', IR, gloss=.6)
        m.bar((x - 1.0, y - .6, H + 1.45), (x + 1.0, y - .6, H + 1.45), .3, '#e6e3dc', 8 if m.l == 0 else 5, caps=True); m.l < 2 and [m.bar((x + s * .8, y - .6, H), (x + s * .8, y - .6, H + 1.2), .03, ALU, 3) for s in (-1, 1)]
    if m.l == 0: m.bar((W / 2 - 1.2, -2, H), (W / 2 - 1.2, -2, H + 3.2), .025, ALU, 3); [m.bar((W / 2 - 1.2 - .6, -2, H + 2.4 + k * .35), (W / 2 - 1.2 + .6, -2, H + 2.4 + k * .35), .012, ALU, 3) for k in range(3)]


def polykatoikia(m, W, floors, n, gf=4.0, fh=3.05, setback=True, solid=(), erker=None, aw=.6, D=12, cols=None):
    """n bays; floors above a ground floor of shops; balconies across the front; the top floor drawn back"""
    R = m.r; H = gf + fh * floors; X = [-W / 2 + W * (i + .5) / n for i in range(n)]; bw = W / n; entry = R.randrange(n)
    G = [O(x, .05, 1.3, 2.6, d=.35) if i == entry else O(x, .15, bw - .5, gf - 1.1, d=.5) for i, x in enumerate(X)]
    up = floors - (1 if setback else 0); F = [[O(x, gf + fh * f + .05, 1.5 if (i + f) % 3 else 1.0, 2.35 if (i + f) % 3 else 1.3, d=.2) for i, x in enumerate(X)] for f in range(up)]
    for f, Rw in enumerate(F):
        for o in Rw:
            if o.w < 1.2: o.z += 1.0; o.z1 = o.z + o.h      # (a window, sill high)
    body(m, W, gf + fh * up, D, G + sum(F, []), W_, IR, 1, ground=(gf, '#c9c2b4', GR, 0))
    for i, o in enumerate(G):
        if i == entry: door(m, o, 0, '#4a4f52', False, True, 2); m.l < 2 and m.box(o.x0 - .3, o.x1 + .3, 0, 1.1, o.z1 + .05, o.z1 + .2, MARBLE, GR)
        else: shopfront(m, o, .9 if R.random() < .8 else 0)
    m.box(-W / 2, W / 2, 0, .9, gf - .15, gf + .05, SLAB, GR, skip='b')      # (the canopy over the pavement)
    for f, Rw in enumerate(F):
        z = gf + fh * f; y = 1.35
        for o in Rw: glazing(m, o, 0, '#d8d6d0', 1 if o.w > 1.2 else 2, 2, (.75 if R.random() < .12 else 0)); o.w < 1.2 and shutters(m, o, 0, R.choice(('flat', 'half', 'shut')), True, .1)
        if erker is not None and f >= 1:
            x0, x1 = X[erker] - bw / 2 + .2, X[erker] + bw / 2 - .2; m.box(x0, x1, 0, 1.0, z - .1, z + fh - .1, W_, IR, skip='bu', paint=1); m.l < 2 and m.box(x0 + .25, x1 - .25, 1.0, 1.01, z + .9, z + 2.3, GLASS, IR, gloss=1, skip='b')
        m.box(-W / 2, W / 2, 0, y, z - .2, z, SLAB, GR, skip='b'); m.l < 2 and m.box(-W / 2, W / 2, y - .02, y + .03, z - .26, z + .02, '#e6e2d8', GR, skip='b')
        segs = [(-W / 2 + .05, W / 2 - .05)] if erker is None or f < 1 else [(-W / 2 + .05, X[erker] - bw / 2 + .2), (X[erker] + bw / 2 - .2, W / 2 - .05)]
        for k, (a, b) in enumerate(segs):
            if b - a < .4: continue
            rail(m, a, b, z, y, solid=(f in solid) or (f + k) % 3 == 1)
            m.l < 2 and [m.box(a, a + .06, 0, y, z, z + 1.06, W_, IR, skip='bu', paint=1)]
        if m.l < 2:
            for i, o in enumerate(Rw):
                if R.random() < .55: pot(m, o.x + R.choice((-1, 1)) * (o.w / 2 + .35), y - .45, .2, .35, .7) if m.l == 0 else None
                if R.random() < .22: aircon(m, o.x - o.w / 2 - .55, .45, z)
                if R.random() < aw + .15 and f < up - 1 or (f == up - 1 and setback and R.random() < aw):
                    awning(m, o.x - bw / 2 + .15, o.x + bw / 2 - .15, z + fh - .3, y + .1, 1.05, 1)
    Z = gf + fh * up
    if setback:
        d = 2.2; F2 = [O(x, Z + .05, 1.5, 2.35, d=.2) for x in X[1:-1]]
        T.wall(m, -W / 2 + .6, W / 2 - .6, Z, Z + fh, -d, [o for o in F2], W_, IR, 1); [glazing(m, o, -d, '#d8d6d0', 1, 2, 0) for o in F2]
        for s in (-1, 1): m.face([(s * (W / 2 - .6), -d, Z), (s * (W / 2 - .6), -D, Z), (s * (W / 2 - .6), -D, Z + fh), (s * (W / 2 - .6), -d, Z + fh)], (s, 0, 0), W_, IR, 1)
        m.face([(-W / 2, 0, Z), (W / 2, 0, Z), (W / 2, -d, Z), (-W / 2, -d, Z)], (0, 0, 1), '#cfc8ba', GR); rail(m, -W / 2 + .05, W / 2 - .05, Z, .0, solid=True, h=.9)
        m.l < 2 and [awning(m, x - bw / 2 + .2, x + bw / 2 - .2, Z + fh - .2, 1.2 - d + 1.0, .8, 1) for x in X[1:-1] if R.random() < .5]
        top = Z + fh; m.box(-W / 2 + .6, W / 2 - .6, -D, -d, top - .05, top + .5, W_, IR, skip='u', paint=1)
    else: top = Z; m.box(-W / 2, W / 2, -D, .1, top, top + .5, W_, IR, skip='u', paint=1)
    m.face([(-W / 2 + .7, -.2, top + .3), (W / 2 - .7, -.2, top + .3), (W / 2 - .7, -D + .3, top + .3), (-W / 2 + .7, -D + .3, top + .3)], (0, 0, 1), '#a8a294', GR)
    heaters(m, W, top + .3, D, max(1, n // 2)); downpipe(m, W / 2 - .15, top); cables(m, W, gf + .45)
    return X


@kit('gr', 12.6, 20.4, 6, things=[['vasi', .4, .6]])
def polykatoikia5(m): polykatoikia(m, 12.6, 5, 4, aw=.65)
@kit('gr', 15.0, 23.4, 7)
def polykatoikia6(m): polykatoikia(m, 15.0, 6, 5, erker=2, aw=.5, solid=(2,))
@kit('gr', 9.6, 17.3, 5, things=[['tavolini', .3, 1.2]])
def stenokatoikia(m): polykatoikia(m, 9.6, 4, 3, gf=4.1, aw=.7)
@kit('gr', 18.0, 16.6, 5, rare=.4)
def megaro(m): polykatoikia(m, 18.0, 4, 6, gf=4.4, setback=False, solid=(0, 1, 2, 3), aw=.25)


def neoclassic(m, W, H, D, floors, n, col, pedi=True):
    """an Athenian house of the 1880s: pilasters, a marble balcony on its consoles, tall windows in mouldings, a cornice with its acroteria"""
    R = m.r; gf = 4.2; fh = (H - gf - .9) / max(1, floors - 1); X = [-W / 2 + W * (i + .5) / n for i in range(n)]; mid = n // 2
    G = [O(x, .3, 1.4, 3.0, d=.35) if i == mid else O(x, .9, 1.15, 2.4, d=.3) for i, x in enumerate(X)]
    F = [[O(x, gf + fh * f + .2, 1.15, 2.45, d=.3) for x in X] for f in range(floors - 1)]
    body(m, W, H - .9, D, G + sum(F, []), W_, IR, 1); X0 = -W / 2
    for o in sorted(G, key=lambda o: o.x0) + [O(W / 2 + .5, 0, .01, 1)]: (o.x0 - .1 > X0) and m.box(X0, o.x0 - .1, 0, .05, -.3, .9, MARBLE, GR, skip='b'); X0 = max(X0, o.x1 + .1)
    m.box(-W / 2 - .1, W / 2 + .1, 0, .3, gf - .25, gf, MARBLE, GR, skip='b')
    for i, o in enumerate(G):
        surround(m, o, 0, .16, .07, MARBLE, sill=i != mid, key=i == mid)
        if i == mid: door(m, o, 0, '#3f4a3c', False, True, 2); steps(m, o.x, 2.0, 3, 0, side=False, col=MARBLE)
        else: glazing(m, o, 0, '#d8d4c8', 2, 2); shutters(m, o, 0, R.choice(('flat', 'shut', 'half')), True, .16)
    for f, Rw in enumerate(F):
        for i, o in enumerate(Rw):
            surround(m, o, 0, .17, .08, MARBLE); glazing(m, o, 0, '#d8d4c8', 3, 2, .7 if R.random() < .1 else 0); shutters(m, o, 0, None, True, .17)
            if m.l < 2: m.box(o.x0 - .3, o.x1 + .3, 0, .26, o.z1 + .2, o.z1 + .3, MARBLE, GR, skip='b'); m.l == 0 and m.face([(o.x0 - .2, .2, o.z1 + .3), (o.x1 + .2, .2, o.z1 + .3), (o.x, .2, o.z1 + .7)], (0, 1, 0), MARBLE, GR)
        z = gf + fh * f; x0, x1 = X[mid] - 1.3, X[mid] + 1.3
        if f == 0 or R.random() < .5:
            m.box(x0, x1, 0, .95, z - .05, z + .1, MARBLE, GR, skip='b')
            if m.l < 2: [m.box(x - .1, x + .1, 0, .7, z - .6, z - .05, MARBLE, GR, skip='bt') for x in (x0 + .25, x1 - .25)]
            C = [(x0 + .05, 0), (x0 + .05, .9), (x1 - .05, .9), (x1 - .05, 0)]
            for (a, c), (b, d) in zip(C, C[1:]):
                m.bar((a, c, z + 1.0), (b, d, z + 1.0), .022, IRON, 4)
                if m.l < 2:
                    L = math.hypot(b - a, d - c); k = max(2, round(L / (.16 if m.l == 0 else .45)))
                    for j in range(k + 1): t = j / k; m.bar((a + (b - a) * t, c + (d - c) * t, z + .1), (a + (b - a) * t, c + (d - c) * t, z + 1.0), .009, IRON, 3)
    for s in (-1, 1): m.box(s * W / 2 - s * .55, s * W / 2, 0, .12, 1.0, H - .9, MARBLE if pedi else W_, GR if pedi else GR, skip='b', **({} if pedi else {'paint': 1}))
    m.box(-W / 2 - .2, W / 2 + .2, 0, .55, H - 1.0, H - .75, MARBLE, GR, skip='b'); m.box(-W / 2 - .3, W / 2 + .3, 0, .7, H - .75, H - .6, MARBLE, GR, skip='b'); m.box(-W / 2, W / 2, -.1, .14, H - .6, H + .1, W_, IR, paint=1)
    if m.l < 2: [m.box(x - .06, x + .06, 0, .4, H - 1.25, H - 1.0, MARBLE, GR, skip='bt') for x in [-W / 2 + .2 + i * .5 for i in range(int(W / .5))]]
    if pedi and m.l < 2: m.face([(-1.6, .1, H + .1), (1.6, .1, H + .1), (0, .1, H + 1.1)], (0, 1, 0), MARBLE, GR); [m.face([(x - .25, .12, H + .1), (x + .25, .12, H + .1), (x, .12, H + .75)], (0, 1, 0), '#d5d0c4', GR) for x in (-W / 2 + .3, W / 2 - .3, -1.6, 1.6)]
    m.face([(-W / 2, -.1, H + .1), (W / 2, -.1, H + .1), (W / 2, -D, H + .1), (-W / 2, -D, H + .1)], (0, 0, 1), '#a8a294', GR)
    eaves(m, W - .2, H + .1, D * .8, .1, .35, .2, gutter=False) if not pedi else None
    downpipe(m, -W / 2 + .3, H); cables(m, W, 4.6)


@kit('gr', 11.4, 10.2, 2, things=[['vasi', -.35, .5], ['vasi', .35, .5]])
def neoklassiko(m): neoclassic(m, 11.4, 10.2, 11, 2, 3, W_)
@kit('gr', 8.4, 13.8, 3)
def archontiko(m): neoclassic(m, 8.4, 13.8, 10, 3, 3, W_, pedi=False)


@kit('gr', 9.0, 7.6, 2, things=[['tavolini', -.3, 1.6], ['tavolini', .1, 1.8], ['tavolini', .38, 1.5]])
def kafeneio(m):
    """a kafeneio: a deep shopfront, a balcony over it, a pergola of reed on iron posts over the pavement, a vine (posts 2.05 m from the wall: pavements are 2.4 m and up, and at more than four they stood in the lane)"""
    W, H, D = 9.0, 7.6, 10; R = m.r; G = [O(-2.5, .1, 2.6, 2.9, d=.45), O(.8, .1, 1.2, 2.6, d=.35), O(3.0, .1, 1.9, 2.9, d=.45)]; F = [O(x, 4.2, 1.3, 2.3, d=.24) for x in (-2.6, 0, 2.6)]
    body(m, W, H, D, G + F, W_, IR, 1, ground=(3.9, W_, IR, 1)); shopfront(m, G[0]); door(m, G[1], 0, '#3a4f5a', False, True, 2); shopfront(m, G[2])
    for o in F: glazing(m, o, 0, '#d8d4c8', 2, 2); shutters(m, o, 0, 'flat', True, .14)
    m.box(-W / 2, W / 2, 0, 1.1, 3.9, 4.08, SLAB, GR, skip='b'); rail(m, -W / 2 + .05, W / 2 - .05, 4.08, 1.1)
    if m.l < 2:
        for x in (-W / 2 + .3, 0, W / 2 - .3): m.bar((x, 2.05, 0), (x, 2.05, 2.9), .045, IRON, 5)
        m.bar((-W / 2 + .3, 2.05, 2.9), (W / 2 - .3, 2.05, 2.9), .04, IRON, 4); m.l == 0 and [m.bar((x, 0, 3.1), (x, 2.05, 2.9), .02, IRON, 3) for x in (-W / 2 + .3, -1.5, 1.5, W / 2 - .3)]
        m.face([(-W / 2 + .3, 0, 3.12), (W / 2 - .3, 0, 3.12), (W / 2 - .3, 2.05, 2.93), (-W / 2 + .3, 2.05, 2.93)], (0, 0, 1), '#c9b78c', WD)
        m.leaves(230, lambda R: (R.uniform(-W / 2 + .3, W / 2 - .3), R.uniform(.2, 2.1), 3.05 + min(.4, abs(R.gauss(0, .15)))), ('#5d7a3a', '#4f6a32', '#6f8a44', '#7a8a3e'), .22, (0, 0, 1))
        m.leaves(120, lambda R: (W / 2 - .3 + R.gauss(0, .1), 2.05, R.uniform(.3, 2.9)), ('#5d7a3a', '#4f6a32'), .18, (0, 1, 0))
    m.box(-W / 2, W / 2, -D, .1, H, H + .4, W_, IR, skip='u', paint=1); heaters(m, W, H + .05, D, 1); lamp(m, -W / 2 + .5, 3.2, .6); cables(m, W, 3.6)


@kit('gr', 10.2, 7.4, 2, things=[['vasi', .3, .4]])
def spiti(m):
    """a house of Marathon or Nea Makri: two floors, a balcony on concrete consoles, a low wall and a gate, an orange tree"""
    W, H, D = 10.2, 6.4, 10; R = m.r; G = [O(-2.8, .9, 1.2, 1.5, d=.22), O(0, .1, 1.1, 2.3, d=.25), O(2.8, .9, 1.2, 1.5, d=.22)]; F = [O(x, 3.6, 1.5, 2.3, d=.22) for x in (-2.8, 0, 2.8)]
    body(m, W, H, D, G + F, W_, IR, 1); door(m, G[1], 0, '#6b4a33', False, False, 2)
    for o in G[::2] + F: glazing(m, o, 0, '#d8d4c8', 2, 2); shutters(m, o, 0, None, True, .12)
    m.box(-W / 2 + .4, W / 2 - .4, 0, 1.3, 3.4, 3.6, SLAB, GR, skip='b'); rail(m, -W / 2 + .45, W / 2 - .45, 3.6, 1.3); m.l < 2 and awning(m, -W / 2 + .6, W / 2 - .6, 6.0, 1.4, .9, 1)
    m.box(-W / 2, W / 2, -D, .15, H, H + .45, W_, IR, skip='u', paint=1); heaters(m, W, H + .1, D, 1)
    if m.l < 2:
        flowerbox(m, -2.8, .12, 3.62, 1.2); flowerbox(m, 2.8, .12, 3.62, 1.2, ('#d85a8a', '#b53a6a', '#e6a0b8'))
    cables(m, W, 3.0)


if __name__ == '__main__':
    T.write('models/town/town-gr.json', SETS['gr'], 'Athens on the marathon road: tools/blender/town/town_gr.py')

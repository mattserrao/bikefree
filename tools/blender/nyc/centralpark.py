"""Central Park's finish and its carousel, for the route (models/nyc/finish.json). [central park, 19 Dec 2026]
  cp_carousel   the Friedsam Memorial Carousel (1951): an octagon of banded brick, open bays with striped awnings, a ring of horses on brass poles inside, a tent roof
  cp_tent       a white peaked race pavilion, 6 × 6 m
  cp_flags      a row of five flag poles, 9 m: plain invented flags and the city's blue, white and orange
  cp_stand      a covered grandstand, 16 m, its bench rows in blue
Front: −Y here (three's +z), as the other NYC kits.     python3 tools/blender/nyc/centralpark.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
tau = math.tau; BRICK, BAND, ROOF, CREAM, BRASS = '#a0523c', '#d8c6a4', '#6f3a30', '#f1e8d6', '#c9a13e'


def carousel():
    o, R, H = [], 13.5, 4.6; at = lambda r, a: (r * math.cos(a), r * math.sin(a))
    o.append(K.cylinder((0, 0, 0), R + .9, .22, '#8f887c', 8, name='plinth')); o.append(K.cylinder((0, 0, .22), R - .4, .1, '#7b6a58', 32, name='floor'))
    for k in range(8):
        a0, a1 = (k + .5) / 8 * tau, (k + 1.5) / 8 * tau; (x0, y0), (x1, y1) = at(R, a0), at(R, a1); L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = uy, -ux
        W = lambda u, n, z: (x0 + ux * u + nx * n, y0 + uy * u + ny * n, z)
        def slab(u0, u1, z0, z1, t, col): o.append(K.from_pydata([W(u0, -t, z0), W(u1, -t, z0), W(u1, t, z0), W(u0, t, z0), W(u0, -t, z1), W(u1, -t, z1), W(u1, t, z1), W(u0, t, z1)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], col, 'slab'))
        for c in (.75, L / 2, L - .75): slab(c - .7, c + .7, .2, H, .28, BRICK)
        for z in (1.0, 1.9, 2.8, 3.7): [slab(c - .72, c + .72, z, z + .14, .31, BAND) for c in (.75, L / 2, L - .75)]
        slab(0, L, H - .9, H, .3, BRICK); slab(0, L, H, H + .3, .45, BAND)
        for c in (L * .25 + .18, L * .75 - .18):      # an awning of stripes over each open bay
            w = L / 2 - 2.0
            for i in range(8):
                u0, u1 = c - w / 2 + w * i / 8, c - w / 2 + w * (i + 1) / 8; o.append(K.from_pydata([W(u0, .3, H - .8), W(u1, .3, H - .8), W(u1, 1.7, H - 1.55), W(u0, 1.7, H - 1.55), W(u1, 1.7, H - 1.8), W(u0, 1.7, H - 1.8)], [(0, 1, 2, 3), (3, 2, 1, 0), (3, 2, 4, 5), (5, 4, 2, 3)], ('#b3262e', CREAM)[i % 2], 'stripe'))
        (p, q), (s, t) = at(R + 1.2, a0), at(R + 1.2, a1); (e, f), (g, h) = at(4.2, a0), at(4.2, a1)
        o.append(K.from_pydata([(p, q, H + .25), (s, t, H + .25), (g, h, H + 4.4), (e, f, H + 4.4)], [(0, 1, 2, 3)], ROOF, 'roof')); o.append(K.from_pydata([(e, f, H + 5.6), (g, h, H + 5.6), (0, 0, H + 8.2)], [(0, 1, 2)], ROOF, 'cap')); o.append(K.from_pydata([(e, f, H + 4.4), (g, h, H + 4.4), (g, h, H + 5.6), (e, f, H + 5.6)], [(0, 1, 2, 3)], CREAM, 'lantern'))
    o.append(K.cylinder((0, 0, H + 8), .12, 1.6, BRASS, 8, r_top=.03)); o.append(K.cylinder((0, 0, .3), 3.1, 3.7, '#e6d3a8', 16, name='drum')); o.append(K.cylinder((0, 0, 3.9), 10.6, .5, '#e9d9b4', 32, name='canopy'))
    for i in range(24):
        a, r = i / 24 * tau, (6.6, 9.2)[i % 2]; x, y = at(r, a); col = ('#f2ece0', '#8a5a3a', '#3a302a', '#c9a27a')[i % 4]; z = 1.15 + .25 * math.sin(i * 2.1); dx, dy = -math.sin(a), math.cos(a)
        o.append(K.cylinder((x, y, .3), .035, 3.6, BRASS, 6)); o.append(K.sphere((x, y, z), .42, col, 2, (1.5 if abs(dx) > .7 else .75, 1.5 if abs(dy) > .7 else .75, .8))); o.append(K.beam((x + dx * .5, y + dy * .5, z + .1), (x + dx * .85, y + dy * .85, z + .75), .2, .26, col)); o.append(K.beam((x + dx * .8, y + dy * .8, z + .72), (x + dx * 1.2, y + dy * 1.2, z + .5), .17, .2, col)); o.append(K.box((x, y, z + .36), (.5, .5, .1), ('#b3262e', '#1f5fa8', '#2e6b3a')[i % 3]))
        for s in (-1, 1): o.append(K.beam((x + dx * .4 * s, y + dy * .4 * s, z - .15), (x + dx * .75 * s, y + dy * .75 * s, z - .62), .09, .11, col))
    for ob in o: K.dirt(ob, .14)
    return o


def tent():
    o, s, h = [], 3, 2.5
    for x in (-s, s):
        for y in (-s, s): o.append(K.cylinder((x, y, 0), .05, h, '#d7dadc', 8))
    ring = [(-s, -s), (0, -s), (s, -s), (s, 0), (s, s), (0, s), (-s, s), (-s, 0)]; mid = [(x * .45, y * .45) for x, y in ring]
    for i in range(8):
        (a, b), (c, d), (e, f), (g, j) = ring[i], ring[(i + 1) % 8], mid[(i + 1) % 8], mid[i]
        for F in ((0, 1, 2, 3), (3, 2, 1, 0)): o.append(K.from_pydata([(a, b, h), (c, d, h), (e, f, h + .75), (g, j, h + .75)], [F], '#f6f7f5', 'skirt')); o.append(K.from_pydata([(g, j, h + .75), (e, f, h + .75), (0, 0, h + 2.3)], [(0, 1, 2) if F[0] == 0 else (2, 1, 0)], '#f6f7f5', 'peak')); o.append(K.from_pydata([(a, b, h), (c, d, h), (c, d, h - .35), (a, b, h - .35)], [F], '#1f5fa8', 'valance'))
    o.append(K.box((0, 1.2, .75), (3.6, .8, .06), '#e8e6e0')); o.append(K.box((0, .82, .38), (3.6, .04, .74), '#1f5fa8')); return o


def flags():
    o = []; F = [('#1d4f91', '#f4f5f0', '#e8762d'), ('#2e7d4f', '#f4f5f0', '#c93a36'), ('#f2c230', '#1f4fa0', '#b3262e'), ('#b3262e', '#f4f5f0', '#1f4fa0'), ('#f4f5f0', '#5aa0d8', '#f4f5f0')]
    for i, cols in enumerate(F):
        x = (i - 2) * 3.2; o.append(K.cylinder((x, 0, 0), .07, 9, '#e4e6e6', 8, r_top=.045)); o.append(K.sphere((x, 0, 9.05), .1, BRASS, 1))
        for k, c in enumerate(cols):      # upright stripes, hanging in a light wind
            X = [x + .07 + (k + j / 2) * .62 for j in range(3)]; Y = [.12 * math.sin((k + j / 2) * 1.9 + i) for j in range(3)]
            for j in range(2):
                q = [(X[j], Y[j], 7.5 - .05 * k), (X[j + 1], Y[j + 1], 7.5 - .05 * k), (X[j + 1], Y[j + 1], 8.85 - .05 * k), (X[j], Y[j], 8.85 - .05 * k)]; o.append(K.from_pydata(q, [(0, 1, 2, 3)], c, 'flag')); o.append(K.from_pydata(q, [(3, 2, 1, 0)], c, 'flag'))
    return o


def stand():
    o, L = [], 16
    for r in range(6): y, z = r * .85, .55 + r * .42; o.append(K.box((0, y, z - .1), (L, .85, .08), '#9aa0a4')); o.append(K.box((0, y + .12, z + .3), (L, .36, .07), '#1f5fa8')); o.append(K.box((0, y + .42, z - .28), (L, .03, .36), '#7c8286'))
    o.append(K.box((0, -.5, .55), (L, .05, 1.1), '#1f5fa8')); o.append(K.box((0, -.53, .95), (L, .02, .16), '#f4f5f0'))
    for k in range(5):
        x = -L / 2 + .1 + k * (L - .2) / 4; o.append(K.cylinder((x, 4.9, 0), .07, 6.2, '#c9cdd0', 8)); o.append(K.beam((x, 4.9, 6.1), (x, -.9, 6.9), .1, .16, '#c9cdd0')); o.append(K.beam((x, -.4, .1), (x, 4.9, 2.6), .08, .12, '#8a9094')); o.append(K.beam((x, 4.9, 3.6), (x, 2.2, 6.4), .07, .09, '#c9cdd0'))
    o.append(K.from_pydata([(-L / 2 - .3, 5.2, 6.1), (L / 2 + .3, 5.2, 6.1), (L / 2 + .3, -1.2, 7.0), (-L / 2 - .3, -1.2, 7.0)], [(0, 1, 2, 3)], '#f1f3f2', 'roof')); o.append(K.from_pydata([(-L / 2 - .3, 5.2, 6.05), (-L / 2 - .3, -1.2, 6.95), (L / 2 + .3, -1.2, 6.95), (L / 2 + .3, 5.2, 6.05)], [(0, 1, 2, 3)], '#dfe3e3', 'under')); o.append(K.box((0, -1.22, 6.85), (L + .6, .05, .5), '#e8762d'))
    for x in (-L / 2, L / 2): o.append(K.box((x, 2, 2.2), (.05, 5.4, 1.0), '#c2c7ca'))
    return o


def house(o, cx, cy, L, W, H, rise, wall, trim, roof, along='x', eave=.55, boards=True, gable=None):
    """A gabled block of timber: boarded walls, corner boards, a steep roof with eaves and verge boards."""
    R = (lambda x, y, z: (cx + x, cy + y, z)) if along == 'x' else (lambda x, y, z: (cx - y, cy + x, z)); Q = lambda p, c, n='q': o.append(K.from_pydata([R(*v) for v in p], [tuple(range(len(p)))], c, n)); l, w = L / 2, W / 2
    def both(p, c): Q(p, c); Q(p[::-1], c)
    for s in (-1, 1):
        n = int(H / .3) if boards else 1
        for i in range(n):      # the boards, each with its shadow line
            z0, z1 = .5 + (H - .5) * i / n, .5 + (H - .5) * (i + 1) / n; both([(-l, s * (w + .03), z0), (l, s * (w + .03), z0), (l, s * w, z1), (-l, s * w, z1)], wall if i % 4 else K.shade(wall, .9) if hasattr(K, 'shade') else wall); both([(s * (l + .03), -w, z0), (s * (l + .03), w, z0), (s * l, w, z1), (s * l, -w, z1)], wall)
        both([(s * l, -w, H), (s * l, w, H), (s * l, 0, H + rise)], gable or wall)
        both([(-l - eave, s * (w + eave), H - eave * rise / w), (l + eave, s * (w + eave), H - eave * rise / w), (l + eave, 0, H + rise), (-l - eave, 0, H + rise)], roof); both([(-l - eave, s * (w + eave), H - eave * rise / w - .16), (l + eave, s * (w + eave), H - eave * rise / w - .16), (l + eave, 0, H + rise - .16), (-l - eave, 0, H + rise - .16)], trim)
        for e in (-1, 1):
            o.append(K.beam(R(e * (l + eave), s * (w + eave), H - eave * rise / w - .08), R(e * (l + eave), 0, H + rise - .08), .08, .26, trim)); o.append(K.beam(R(e * l, s * w, .5), R(e * l, s * w, H), .2, .2, trim))
    o.append(K.box(R(0, 0, .25), (L + .3, W + .3, .5) if along == 'x' else (W + .3, L + .3, .5), '#8b857a')); o.append(K.beam(R(-l - eave, 0, H + rise + .03), R(l + eave, 0, H + rise + .03), .22, .12, trim)); return R


def window(o, R, x, y, z, w, h, face, frame='#efe6d0', glass='#33424a', bars=(2, 3)):
    """face: (dx, dy) the way it looks; a frame standing proud, dark glass, glazing bars."""
    dx, dy = face; T = lambda u, d, v: R(x + (dy and u) + dx * d, y + (dx and u) + dy * d, z + v)
    def slab(u0, u1, v0, v1, d, c): p = [T(u0, d, v0), T(u1, d, v0), T(u1, d, v1), T(u0, d, v1)]; o.append(K.from_pydata(p, [(0, 1, 2, 3)], c, 'w')); o.append(K.from_pydata(p, [(3, 2, 1, 0)], c, 'w'))
    slab(-w / 2 - .14, w / 2 + .14, -.14, h + .18, .06, frame); slab(-w / 2, w / 2, 0, h, .08, glass)
    for i in range(1, bars[0]): u = -w / 2 + w * i / bars[0]; slab(u - .03, u + .03, 0, h, .1, frame)
    for i in range(1, bars[1]): v = h * i / bars[1]; slab(-w / 2, w / 2, v - .03, v + .03, .1, frame)


def cottage():
    """The Swedish Cottage (1876): a schoolhouse of dark Baltic fir, two gabled wings crossed, pale carved frames, a gallery over the porch, a shingle roof."""
    o, WALL, TRIM, ROOF = [], '#7a4a2c', '#4c2f20', '#5a5650'
    R = house(o, 0, 0, 17, 8.4, 4.6, 4.6, WALL, TRIM, ROOF, gable='#8a5634'); C = house(o, 0, -2.2, 12.2, 6.2, 4.9, 4.2, WALL, TRIM, ROOF, along='y', gable='#8a5634')
    for x in (-6.8, -4.6, 4.6, 6.8): window(o, R, x, -4.2, 1.3, 1.15, 1.9, (0, -1)); window(o, R, x, 4.2, 1.3, 1.15, 1.9, (0, 1))
    for y in (-2.2, 0, 2.2):
        for s in (-1, 1): window(o, R, s * 8.5, y, 1.3, 1.05, 1.8, (s, 0))
    for s in (-1, 1): window(o, R, s * 8.5, 0, 5.3, 1.5, 1.7, (s, 0), bars=(3, 3))
    D = lambda x, y, z: (x, y - 2.2, z)      # the front wing looks to −Y: the porch, its gallery, the great gable window
    for x in (-2, 2): window(o, D, x, -6.1, 1.3, 1.0, 1.9, (0, -1))
    window(o, D, 0, -6.1, 5.6, 2.2, 2.1, (0, -1), bars=(4, 3)); o.append(K.box(D(0, -6.2, 1.7), (1.5, .1, 2.5), '#4c2f20')); o.append(K.box(D(0, -6.27, 1.9), (1.1, .06, 1.7), '#c9a86a'))
    o.append(K.box(D(0, -7.1, 4.75), (7, 2, .16), TRIM)); o.append(K.box(D(0, -7.1, .3), (7, 2.1, .3), '#8b857a')); o.append(K.box(D(0, -8.4, .15), (3, .7, .2), '#8b857a'))
    for x in (-3.3, -1.1, 1.1, 3.3): o.append(K.beam(D(x, -8, .4), D(x, -8, 4.7), .18, .18, '#9a6a42')); [o.append(K.beam(D(x, -8, 4.0), D(x + s * .6, -8, 4.65), .1, .12, '#9a6a42')) for s in (-1, 1)]
    for z in (4.95, 5.7): o.append(K.beam(D(-3.4, -8, z), D(3.4, -8, z), .1, .1, '#9a6a42'))
    for i in range(23): o.append(K.box(D(-3.3 + i * .3, -8, 5.32), (.09, .05, .7), '#9a6a42'))
    o.append(K.box((3.5, 1.2, 9.2), (.9, .9, 2.4), '#9a5a44')); o.append(K.box((3.5, 1.2, 10.45), (1.15, 1.15, .18), '#c9bfae'))
    for ob in o: K.dirt(ob, .2)
    return o


def boathouse():
    """The Loeb Boathouse (1954): a long low house of brick with white pilasters and round-headed windows, a hipped copper-green roof, a middle pavilion with a pediment and a lantern, the terrace under its white posts."""
    o, BR, WH, CU = [], '#a5614a', '#efe9dc', '#6f8f7c'; L, W, H = 46, 12, 4.4; Q = lambda p, c, n='q': (o.append(K.from_pydata(p, [tuple(range(len(p)))], c, n)), o.append(K.from_pydata(p, [tuple(range(len(p)))[::-1]], c, n)))
    def block(x0, x1, y0, y1, h, rise, over=.8):
        o.append(K.box(((x0 + x1) / 2, (y0 + y1) / 2, h / 2), (x1 - x0, y1 - y0, h), BR)); o.append(K.box(((x0 + x1) / 2, (y0 + y1) / 2, .3), (x1 - x0 + .2, y1 - y0 + .2, .6), '#8b857a')); o.append(K.box(((x0 + x1) / 2, (y0 + y1) / 2, h - .15), (x1 - x0 + .5, y1 - y0 + .5, .5), WH))
        a, b, c, d, w = x0 - over, x1 + over, y0 - over, y1 + over, (y1 - y0) / 2 + over; m = (c + d) / 2; z0, z1 = h + .1, h + rise; r0, r1 = a + w, b - w
        Q([(a, c, z0), (b, c, z0), (r1, m, z1), (r0, m, z1)], CU); Q([(b, d, z0), (a, d, z0), (r0, m, z1), (r1, m, z1)], CU); Q([(a, d, z0), (a, c, z0), (r0, m, z1)], K.shade(CU, .9) if hasattr(K, 'shade') else CU); Q([(b, c, z0), (b, d, z0), (r1, m, z1)], CU); o.append(K.beam((r0, m, z1), (r1, m, z1), .2, .14, '#587565'))
        n = int((b - a) / 1.1)
        for i in range(1, n):      # the standing seams
            x = a + (b - a) * i / n; t = min(1, (x - a) / w, (b - x) / w); o.append(K.beam((x, c, z0 + .03), (x, c + (m - c) * t, z0 + (z1 - z0) * t + .03), .05, .07, '#5f7f6d'))
    block(-L / 2, L / 2, -W / 2, W / 2, H, 2.9); block(-7, 7, -W / 2 - 2.2, W / 2 + 1, H + 1.2, 3.1)
    def arch(x, y, w, h, s, z=.9):
        T = lambda u, v, d: (x + u, y + s * d, z + v); r = w / 2; pts = [(-r, 0), (r, 0)] + [(r * math.cos(t / 8 * math.pi), h - r + r * math.sin(t / 8 * math.pi)) for t in range(9)]; big = [(-r - .18, -.1), (r + .18, -.1)] + [((r + .18) * math.cos(t / 8 * math.pi), h - r + (r + .18) * math.sin(t / 8 * math.pi)) for t in range(9)]
        Q([T(u, v, .05) for u, v in big], WH); Q([T(u, v, .08) for u, v in pts], '#3a4a50')
        for u in (-r / 3, r / 3): o.append(K.box(T(u, (h - .2) / 2, .11), (.06, .04, h - .25), WH))
        for v in (h * .3, h * .6): o.append(K.box(T(0, v, .11), (w, .04, .06), WH))
    for s in (-1, 1):
        for k in range(6):
            for e in (-1, 1): x = e * (9.2 + k * 2.5); arch(x, s * W / 2, 1.5, 2.7, s); o.append(K.box((x + e * 1.25, s * (W / 2 + .08), H / 2 + .2), (.35, .2, H - .5), WH))
    y = -W / 2 - 2.2
    for x in (-4.6, 4.6): arch(x, y, 1.7, 3.2, -1)
    o.append(K.box((0, y - .08, 1.9), (2.6, .2, 3.4), WH)); o.append(K.box((0, y - .2, 1.7), (1.9, .1, 2.9), '#2f4a40')); Q([(-3.4, y - .5, H + .6), (3.4, y - .5, H + .6), (0, y - .5, H + 2.5)], WH); o.append(K.box((0, y - .25, H + .45), (7.2, .9, .4), WH))
    for x in (-3, -1.6, 1.6, 3): o.append(K.cylinder((x, y - .5, .3), .17, H, WH, 10))
    o.append(K.box((0, -.6, H + 4.6), (2, 2, 1.5), WH)); o.append(K.box((0, -.6, H + 4.7), (2.06, 1.2, .9), '#3a4a50')); o.append(K.box((0, -.6, H + 4.7), (1.2, 2.06, .9), '#3a4a50')); o.append(K.cylinder((0, -.6, H + 5.35), 1.55, 1.3, CU, 8, r_top=.05))
    o.append(K.box((0, W / 2 + 4.6, .25), (L, 7, .5), '#a39a8a'))      # the terrace on the water
    for k in range(13): x = -L / 2 + 1 + k * (L - 2) / 12; o.append(K.cylinder((x, W / 2 + 7.6, .5), .12, 3.2, WH, 8))
    Q([(-L / 2, W / 2 + .3, 4.1), (L / 2, W / 2 + .3, 4.1), (L / 2, W / 2 + 8, 3.7), (-L / 2, W / 2 + 8, 3.7)], '#e9e4d6')
    for ob in o: K.dirt(ob, .12)
    return o


if __name__ == '__main__':
    A = {}
    for n, f in (('cp_carousel', carousel), ('cp_tent', tent), ('cp_flags', flags), ('cp_stand', stand), ('cp_cottage', cottage), ('cp_boathouse', boathouse)): A[n] = f
    import inspect; print(inspect.signature(K.export)); K.reset(1); K.export('models/nyc/finish.json', {n: f() for n, f in A.items()}, lods=(1.0, .5, .2), scale=100, note='Central Park: the carousel and the finish (tools/blender/nyc/centralpark.py)')

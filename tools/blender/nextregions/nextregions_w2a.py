"""Landmarks of Hunza and Song-Kul. [new regions 2, 22 Dec 2026] → models/nextregions/{hunza,songkul}.json
Same helpers, axes and rules as nextregions.py beside it: +Y is the front, a piece along the road runs along x; lettering is left blank; from general knowledge, not a survey. No traditional patterns.

  hunza    kk_pul (the rope-and-plank bridge, 180 m along x, its ends at z 0), kk_tunnel (the last tunnel's mouth: the road starts in it), kk_parapet (8 m of white blocks and rails along the drop), kk_gabion (6 m of wire baskets), kk_truck, kk_truckb (cargo trucks, tall prow, plain
           bright panels), kk_jeep, kk_naav (a wooden lake boat), kk_ghat (a landing stage), kk_dukan (dried fruit at the roadside), kk_chai (rope beds and a kettle), kk_khubani (apricots drying on trays), kk_drishya (the viewpoint's rail), kk_board (a green sign, blank), kk_mile (a kilometre stone), kk_khamba (a power pole),
           kk_burj (a watch-house of stone and timber on its rock), kk_gilas (a glacier's tongue at a tenth of its size, grey with rubble, rising 235 m with its valley: place with scale 10 and yAbs the ground's height at its snout), kk_cairn, kk_bench
  songkul  sk_boz (a white felt yurt, a plain red strip), sk_boz2 (a grey one, its stovepipe), sk_kerege (a yurt going up: lattice, roof poles, ring), sk_vagon (the herder's blue and white wagon), sk_kashaa (a round corral, 18 m), sk_at (four saddled horses at a rail), sk_at1 (one saddled horse), sk_chabandes (three herders on horseback), sk_tash, sk_tash2 (broken outcrops), sk_shagyl, sk_shagyl2 (15 m of a stream's stones and gravel, along x), sk_koprue (a plank bridge's rails and
           beams, 14 m along y: the road runs through), sk_ashuu (the pass's marker), sk_dasturkon (a low table laid out on the grass), sk_tezek (a stack of dried fuel under a sheet), sk_gaz (an old blue lorry), sk_ural (a motorcycle and sidecar), sk_bak (a churn, a trough, a wash stand), sk_board (a blue sign, blank), sk_kazyk (a wooden road post), sk_cairn, sk_aara (beehives)

    python3 tools/blender/nextregions/nextregions_w2a.py [kit]        look: python3 tools/polish/models.py models/nextregions/hunza.json out.jpg kk_truck,40,10 …
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nextregions import *
from nextregions import K, tau, new, mix, dim, rock, boulders, wall, parasol
from nextregions2 import cyl_x, L2
FELT, FELT2, WOODL, RED_ = '#efece2', '#c9c4b6', '#a8845a', '#a83a2c'
GREY = ('#8f8a82', '#9c968c', '#7f7b74', '#a8a298')


def loft(M, rings, col, n, cap=True):
    """a smooth body through ovals: rings [((x, y, z) its middle, across, up, tilt in the x–z plane)], running along x"""
    P = []
    for (x, y, z), a, b, t in rings: P.append([(x - math.sin(t) * b * math.sin(k / n * tau), y + a * math.cos(k / n * tau), z + math.cos(t) * b * math.sin(k / n * tau)) for k in range(n)])
    for i, (A, B_) in enumerate(zip(P, P[1:])):
        c = col[min(i, len(col) - 1)] if isinstance(col, list) else col
        for k in range(n): q = (k + 1) % n; M.quad(A[q], A[k], B_[k], B_[q], dim(c, .90 + .10 * math.sin((k + .5) / n * tau)))
    if cap: M.face(P[0], col[0] if isinstance(col, list) else col); M.face(P[-1][::-1], col[-1] if isinstance(col, list) else col)
def cone_(M, a, b, ra, rb, c, n):
    """a tapering limb from a to b"""
    d = [b[i] - a[i] for i in range(3)]; L = math.dist(a, b) or 1; d = [v / L for v in d]; s = (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0); u = (d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0]); m = math.hypot(*u); u = [v / m for v in u]; w = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    R = lambda p, r: [tuple(p[i] + r * (math.cos(k / n * tau) * u[i] + math.sin(k / n * tau) * w[i]) for i in range(3)) for k in range(n)]; A, B_ = R(a, ra), R(b, rb); [M.quad(A[k], A[(k + 1) % n], B_[(k + 1) % n], B_[k], dim(c, .92 + .08 * math.cos(k / n * tau))) for k in range(n)]; M.face(B_, c)


# ------------------------------------------------------------------ Hunza
def pul(lod):
    """180 m of cables, hangers and planks with gaps between them, sagging to the river; a stone and timber anchor at each end"""
    M = new('pul', lod); X = 90; sag = 9.5; f = lambda x: -sag * (1 - (x / X) ** 2); n = L2(lod, 40, 16); R = random.Random(5); hw = .75
    for s in (-1, 1):
        for i in range(n): a, b = -X + 2 * X * i / n, -X + 2 * X * (i + 1) / n; bar(M, (a, s * hw, f(a)), (b, s * hw, f(b)), .035, '#5a5650', 3); bar(M, (a, s * (hw + .2), f(a) + 1.15 + .5 * (a / X) ** 2), (b, s * (hw + .2), f(b) + 1.15 + .5 * (b / X) ** 2), .04, '#6a665e', 3)
    N = L2(lod, 230, 70)
    for i in range(N):
        x = -X + 2 * X * (i + .5) / N
        if R.random() < .06: continue
        w = R.uniform(.13, .2) * (1 if lod < 2 else 2.4); y0 = R.uniform(-.12, .12); c = R.choice(('#9a8468', '#8a7458', '#a8927a', '#7a6850')); z = f(x); M.quad((x - w, -hw - .1 + y0, z + .05), (x + w, -hw - .1 + y0, z + .05), (x + w, hw + .1 + y0, z + .05), (x - w, hw + .1 + y0, z + .05), c); M.quad((x - w, hw + .1 + y0, z), (x + w, hw + .1 + y0, z), (x + w, -hw - .1 + y0, z), (x - w, -hw - .1 + y0, z), dim(c, .7))
        if i % L2(lod, 6, 5) == 0: [bar(M, (x, s * hw, z), (x, s * (hw + .2), z + 1.15 + .5 * (x / X) ** 2), .018, '#6a665e', 3) for s in (-1, 1)]
    for s in (-1, 1):
        [bx(M, s * X - .22, s * X + .22, y - .2, y + .2, -9, 2.6, '#8a8478') for y in (-1.25, 1.25)]; bx(M, s * X - .2, s * X + .2, -1.6, 1.6, 2.6, 2.9, '#6a4c34'); [bar(M, (s * X, y, 2.0), (s * (X + 7), y * 1.5, -.4), .05, '#6a665e', 4) for y in (-1.0, 1.0)]; bx(M, *sorted((s * X, s * (X + 4))), -1.5, 1.5, -3, .06, '#9a9284'); boulders(M, [(s * (X + 3), 2.6, 1.0), (s * (X + 2), -2.8, 1.2), (s * (X + 5), -2.0, .8)], GREY, 7 + s, lod)
    return M
def tunnel(lod):
    """a concrete mouth with a round arch and short wing walls, the dark behind it"""
    M = new('tunnel', lod); r, sp, W, H = 4.9, 2.4, 9.5, 9.6; n = L2(lod, 18, 9); A = [(r * math.cos(math.pi * k / n), sp + r * math.sin(math.pi * k / n)) for k in range(n + 1)]; C = '#b8b2a6'
    for y, s in ((.6, 1), (-6, -1)):
        for (a, b), (c, d) in zip(A, A[1:]): q = [(a, y, b), (a, y, H), (c, y, H), (c, y, d)]; M.face(q[::-1] if s > 0 else q, C)
        for s2 in (-1, 1): a, b = sorted((s2 * r, s2 * W)); q = [(a, y, -1), (b, y, -1), (b, y, H), (a, y, H)]; M.face(q[::-1] if s > 0 else q, C)
    [M.quad((c, .6, d), (a, .6, b), (a, -6, b), (c, -6, d), '#57534d') for (a, b), (c, d) in zip(A, A[1:])]; [M.quad(*[(s * r, y, z) for y, z in ((.6, -.5), (.6, sp), (-6, sp), (-6, -.5))][::-s], '#57534d') for s in (-1, 1)]
    q = [(r, -5.6, -.5), *[(a, -5.6, b) for a, b in A], (-r, -5.6, -.5)]; M.face(q[::-1], '#0c0c0d'); M.quad((-W, .6, H), (W, .6, H), (W, -6, H), (-W, -6, H), dim(C, 1.05)); [M.quad(*[(s * W, y, z) for y, z in ((.6, -1), (-6, -1), (-6, H), (.6, H))][::-s], dim(C, .9)) for s in (-1, 1)]
    bx(M, -W - .3, W + .3, .6, .95, H - .5, H + .7, '#c8c2b6'); [M.quad((a * 1.09, .72, sp + (b - sp) * 1.09), (c * 1.09, .72, sp + (d - sp) * 1.09), (c, .72, d), (a, .72, b), '#d8d2c4') for (a, b), (c, d) in zip(A, A[1:])]
    [wall(M, *sorted((s * W, s * (W + 9))), .2, .8, GREY, 3 + s, *L2(lod, (1.2, 5), (4, 2)), h=0) if 0 else bx(M, *sorted((s * W, s * (W + 5))), .0, .7, -1.5, 5.4, '#a8a296') for s in (-1, 1)]; boulders(M, [(-14, 1.5, 1.6), (13.6, 2, 1.3), (-12, 3, .9), (15.4, .5, 1.9)], GREY, 9, lod); return M
def parapet(lod):
    M = new('parapet', lod); [(bx(M, x - .55, x + .55, -.2, .2, -.5, .72, '#ece8dc'), bx(M, x - .55, x + .55, .2, .215, .30, .52, '#c23a2a') if i % 2 else None) for i, x in enumerate((-3.2, -1.1, 1.1, 3.2))]; [bar(M, (-4, 0, z), (4, 0, z), .05, '#a8acae', L2(lod, 6, 4)) for z in (.42,)]; return M
def gabion(lod):
    M = new('gabion', lod); R = random.Random(4)
    for z, y0, n in ((0, -.5, 3), (.95, -.25, 3)):
        for i in range(n):
            x0 = -3 + 2 * i; k = L2(lod, (6, 4), (2, 2))
            for a in range(k[0]):
                for b in range(k[1]): bx(M, x0 + .03 + 1.94 * a / k[0], x0 + .03 + 1.94 * (a + 1) / k[0], y0 + R.uniform(-.04, .04), y0 + 1, z + .92 * b / k[1] - (.4 if z == 0 and b == 0 else 0), z + .92 * (b + 1) / k[1], R.choice(GREY))
            lod < 2 and [bar(M, (x0 + .03, y0 + 1.03, z + h), (x0 + 1.97, y0 + 1.03, z + h), .014, '#c0c4c4', 3) for h in (.05, .48, .9)]
    return M
def truck_(name, lod, c0, c1, c2, load, sd):
    """a big old cargo truck: a high rounded prow over the cab, a tall plank body in plain painted panels, chains along the bumper"""
    M = new(name, lod); W = 1.28; R = random.Random(sd); [cyl_x(M, s * 1.05, y, .53, .53, .34, '#1c1d1f', L2(lod, 14, 7)) for s in (-1, 1) for y in (3.1, -1.7, -3.0)]; lod < 2 and [cyl_x(M, s * 1.23, y, .53, .26, .04, dim(c1, .95), 9) for s in (-1, 1) for y in (3.1, -1.7, -3.0)]
    bx(M, -.6, .6, -4.4, 4.2, .62, .9, '#2c2e30'); bx(M, -W, W, 2.0, 4.0, .75, 1.9, c0); bx(M, -W + .06, W - .06, 2.0, 3.75, 1.9, 2.75, GLASS); [bx(M, s * (W - .08) - .08, s * (W - .08) + .08, y - .06, y + .06, 1.9, 2.75, c0) for s in (-1, 1) for y in (2.05, 3.72)]; bx(M, -.05, .05, 3.7, 3.78, 1.9, 2.75, c0); bx(M, -W, W, 1.95, 3.85, 2.75, 2.92, c1)
    # the bonnet, lamps, bumper
    bx(M, -.98, .98, 4.0, 4.75, .8, 1.75, c0); bx(M, -.72, .72, 4.75, 4.8, .95, 1.62, '#c8ccce'); [cyl(M, s * .84, 4.84, 1.1, 1.36, .15, '#f4efdc', 8) for s in (-1, 1)]; bx(M, -1.35, 1.35, 4.7, 5.02, .5, .84, c1); bx(M, -.6, .6, 4.1, 4.8, .55, .82, '#2c2e30'); lod < 2 and [bar(M, (x, 4.96, .5), (x, 4.96, .2), .016, '#c8ccce', 3) for x in [-1.25 + 2.5 * i / 18 for i in range(19)]]
    # the prow over the cab
    n = L2(lod, 10, 5); P = [(-W - .02 + (2 * W + .04) * k / n, 3.55 + .75 * math.sin(math.pi * k / n)) for k in range(n + 1)]; top = [(x, 4.5 + 1.0 * math.sin(math.pi * k / n) ** .8) for k, (x, y) in enumerate(P)]
    for k in range(n):
        (a, ya), (b, yb) = P[k], P[k + 1]; za, zb = top[k][1] - .6, top[k + 1][1] - .6; m = lambda z0, z1, t: z0 + (z1 - z0) * t; o = 1.0
        for t0, t1, c in ((0, .22, c1), (.22, .74, (c2, c0)[k % 2] if lod < 2 else c2), (.74, 1, c1)): M.quad((b, yb + t0 * .35 * o, m(2.92, zb, t0)), (a, ya + t0 * .35 * o, m(2.92, za, t0)), (a, ya + t1 * .35 * o, m(2.92, za, t1)), (b, yb + t1 * .35 * o, m(2.92, zb, t1)), c)
        M.quad((a, ya + .35, za), (a, 2.0, 3.5), (b, 2.0, 3.5), (b, yb + .35, zb), dim(c1, .8)); M.quad((a, 2.0, 2.92), (a, ya, 2.92), (b, yb, 2.92), (b, 2.0, 2.92), '#3a3432')
    [M.face(q if s > 0 else q[::-1], c1) for s in (-1, 1) for q in ([(s * (W + .02), 2.0, 2.92), (s * (W + .02), 2.0, 3.5), (s * (W + .02), 3.9, 3.9), (s * (W + .02), 3.55, 2.92)][::-1],)]
    # the body: panels between posts
    bx(M, -W - .02, W + .02, -4.5, 1.85, .95, 1.15, '#5a4030'); H = 3.4; bx(M, -W + .02, W - .02, -4.45, 1.8, 1.15, H - .1, '#6a4a34'); J = L2(lod, 6, 3)
    for s in (-1, 1):
        for i in range(J):
            a, b = -4.45 + 6.25 * i / J + .06, -4.45 + 6.25 * (i + 1) / J - .06
            for z0, z1, c in ((1.2, 1.75, (c1, c2)[i % 2]), (1.82, 2.62, (c0, c1)[i % 2]), (2.69, H - .12, (c2, c0)[i % 2])):
                bx(M, *sorted((s * W, s * (W + .05))), a, b, z0, z1, c)
                if lod < 2: q = .16; bx(M, *sorted((s * (W + .05), s * (W + .062))), a + q, b - q, z0 + .13, z1 - .13, mix(c, '#ffffff', .55))
        bx(M, *sorted((s * W, s * (W + .1))), -4.5, 1.85, H - .1, H + .04, c1)
    [bx(M, -W + .1 + (2 * W - .2) * i / 3 + .03, -W + .1 + (2 * W - .2) * (i + 1) / 3 - .03, -4.56, -4.5, z0, z1, (c0, c1, c2)[(i + j) % 3]) for i in range(3) for j, (z0, z1) in enumerate(((1.2, 2.2), (2.27, H - .1)))]; bx(M, -W, W, -4.5, -4.44, 1.15, H, '#5a4030')
    if load: [bx(M, x - .5, x + .5, y - .5, y + .5, H - .1 + .42 * k, H + .3 + .42 * k, R.choice(('#c8b48a', '#b8a478', '#d0bc92', '#a8946c'))) for k in range(2) for x in (-.62, .55) for y in (-3.8, -2.7, -1.6, -.5, .6) if k == 0 or R.random() < .7]
    else: M.quad((-W, -4.5, H), (0, -4.5, H + .55), (0, 1.85, H + .55), (-W, 1.85, H), '#6a7a5a'); M.quad((0, -4.5, H + .55), (W, -4.5, H), (W, 1.85, H), (0, 1.85, H + .55), '#728262'); M.face([(-W, 1.85, H), (0, 1.85, H + .55), (W, 1.85, H)][::-1], '#5a6a4a'); M.face([(-W, -4.5, H), (0, -4.5, H + .55), (W, -4.5, H)], '#5a6a4a')
    return M
truck = lambda l: truck_('truck', l, '#c8392c', '#e8b030', '#2f7fae', True, 3)
truckb = lambda l: truck_('truckb', l, '#2f8a72', '#f0ece0', '#e07a2c', False, 5)
def jeep(lod):
    M = new('jeep', lod); W = .82; C = '#5a7a5c'; [cyl_x(M, s * .76, y, .38, .38, .24, '#1c1d1f', L2(lod, 13, 7)) for s in (-1, 1) for y in (1.2, -1.2)]; bx(M, -W, W, -1.85, .5, .5, 1.12, C); bx(M, -.62, .62, .5, 1.95, .55, 1.12, C); [bx(M, *sorted((s * .62, s * .92)), .75, 1.75, .86, .94, C) for s in (-1, 1)]; bx(M, -.55, .55, 1.95, 1.99, .65, 1.05, '#3a4a3c'); [cyl(M, s * .42, 2.0, .8, 1.0, .1, '#f4efdc', 8) for s in (-1, 1)]; bx(M, -.85, .85, 1.9, 2.12, .45, .62, '#c8ccce'); bx(M, -.76, .76, .42, .47, 1.12, 1.68, GLASS)
    [bx(M, s * .78 - .03, s * .78 + .03, y - .03, y + .03, 1.12, 1.78, '#4a4a48') for s in (-1, 1) for y in (.45, -.7, -1.8)]; bx(M, -W, W, -1.85, .55, 1.78, 1.86, '#b8a888'); bx(M, -W, W, -1.87, -1.83, 1.12, 1.78, '#a89878'); cyl_x(M, 0, -1.98, .36, .3, .2, '#1c1d1f', 9) if 0 else None; bx(M, -.36, .36, -2.05, -1.87, .7, 1.35, '#222426'); return M
def naav(lod):
    """a long wooden lake boat, painted, with a canopy on four posts"""
    M = new('naav', lod); n = L2(lod, 14, 7); L_ = 4.6; w = lambda t: 1.15 * (1 - abs(t) ** 2.6) ** .6 + .06; zt = lambda t: .72 + .55 * abs(t) ** 3; T = [-1 + 2 * i / n for i in range(n + 1)]
    for a, b in zip(T, T[1:]):
        for s in (-1, 1):
            q = [(a * L_, s * w(a) * .55, -.12), (b * L_, s * w(b) * .55, -.12), (b * L_, s * w(b), zt(b)), (a * L_, s * w(a), zt(a))]; M.face(q if s < 0 else q[::-1], '#2f8f9a'); r = [(x, y * .94, z) for x, y, z in q]; M.face(r[::-1] if s < 0 else r, '#a8845a'); g = [(a * L_, s * w(a), zt(a)), (b * L_, s * w(b), zt(b)), (b * L_, s * w(b) * .9, zt(b) + .07), (a * L_, s * w(a) * .9, zt(a) + .07)]; M.face(g if s < 0 else g[::-1], '#e8e0cc')
        M.quad((a * L_, -w(a) * .6, .08), (b * L_, -w(b) * .6, .08), (b * L_, w(b) * .6, .08), (a * L_, w(a) * .6, .08), '#8a6a48')
    [bx(M, x - .16, x + .16, -.95, .95, .5, .56, '#b8925e') for x in (-2.6, -1.2, .2, 1.6)]; [bar(M, (x, y, .3), (x, y, 2.05), .035, '#e8e0cc', 5) for x in (-2.2, 1.8) for y in (-.95, .95)]; k = L2(lod, 6, 3)
    for i in range(k): a, b = -1.1 + 2.2 * i / k, -1.1 + 2.2 * (i + 1) / k; f = lambda y: 2.05 + .32 * (1 - (y / 1.1) ** 2); M.quad((-2.4, a, f(a)), (2.0, a, f(a)), (2.0, b, f(b)), (-2.4, b, f(b)), '#d9782a'); M.quad((-2.4, b, f(b) - .02), (2.0, b, f(b) - .02), (2.0, a, f(a) - .02), (-2.4, a, f(a) - .02), '#a85a20')
    return M
def ghat(lod): M = new('ghat', lod); [bx(M, -1.2, 1.2, -1 + 1.0 * i + .02, -.02 + 1.0 * i, .3, .38, ('#9a8468', '#8a7458', '#a8927a')[i % 3]) for i in range(10)]; [bar(M, (x, y, -3), (x, y, .85 if y > 2 else .3), .09, '#6a5440', 6) for x in (-1.1, 1.1) for y in (-.5, 3, 6, 8.6)]; [bx(M, x - .07, x + .07, -1, 9, .15, .3, '#6a5440') for x in (-.9, .9)]; return M
def bowl(M, x, y, z, r, c, lod): cyl(M, x, y, z, z + r * .55, r * .72, '#a8865a', L2(lod, 9, 6), r); dome(M, x, y, z + r * .5, [(r * .93, 0), (r * .62, r * .32), (0, r * .46)], c, L2(lod, 9, 6))
def dukan(lod):
    """a roadside stall: poplar poles and a cloth roof, trays and sacks of dried apricots, walnuts, almonds, a bench"""
    M = new('dukan', lod); [bar(M, (x, y, -.3), (x, y, h), .06, '#8a6c4c', 6) for x in (-2.4, 0, 2.4) for y, h in ((-1.3, 2.7), (1.1, 2.35))]; n = L2(lod, 8, 3)
    for i in range(n): a, b = -2.7 + 5.4 * i / n, -2.7 + 5.4 * (i + 1) / n; f = lambda x: -.10 * math.sin((x + 2.7) / 5.4 * tau * 1) ** 2; c = '#e8dcc0' if i % 2 else '#d9822c'; M.quad((a, 1.4, 2.3 + f(a)), (b, 1.4, 2.3 + f(b)), (b, -1.5, 2.76 + f(b)), (a, -1.5, 2.76 + f(a)), c); M.quad((a, -1.5, 2.74 + f(a)), (b, -1.5, 2.74 + f(b)), (b, 1.4, 2.28 + f(b)), (a, 1.4, 2.28 + f(a)), dim(c, .6))
    bx(M, -2.3, 2.3, .1, 1.0, .72, .8, '#a8845a'); bx(M, -2.3, 2.3, .95, 1.0, .1, .72, '#b8b0a0'); bx(M, -2.3, 2.3, -1.4, -1.35, .1, 1.9, '#9a8a74'); C = ('#e0862c', '#c9641e', '#8a5a34', '#c8a870', '#e8a84a', '#5a3424')
    [bowl(M, -1.95 + .78 * i, .35 + .42 * j, .8, .3, C[(i + 2 * j) % 6], lod) for i in range(6) for j in range(2 if lod < 2 else 1)]; [(cyl(M, x, 1.45, -.1, .5, .26, '#d8c8a4', 8, .3), dome(M, x, 1.45, .5, [(.29, 0), (0, .16)], C[k % 6], 8)) for k, x in enumerate((-1.9, -1.25, -.6, 1.3, 1.9))]; [bx(M, -2.2 + .5 * i, -1.85 + .5 * i, -1.3, -1.1, z, z + .3, C[(i + int(z * 2)) % 6]) for i in range(9) for z in (1.0, 1.5)]; [bx(M, -2.3, 2.3, -1.35, -1.05, z, z + .04, '#8a6c4c') for z in (.96, 1.46)]; return M
def chai(lod):
    M = new('chai', lod)
    for x, a in ((-1.6, 0), (1.5, .25)):
        c, s = math.cos(a), math.sin(a); q = lambda u, v, z: (x + u * c - v * s, v * c + u * s, z); [bar(M, q(u, v, -.05), q(u, v, .52), .045, '#7a4a30', 5) for u in (-1, 1) for v in (-.45, .45)]; [bar(M, q(-1.05, v, .45), q(1.05, v, .45), .04, '#7a4a30', 5) for v in (-.45, .45)]; [bar(M, q(u, -.45, .45), q(u, .45, .45), .04, '#7a4a30', 5) for u in (-1, 1)]; P = [q(-1, -.43, .47), q(1, -.43, .47), q(1, .43, .47), q(-1, .43, .47)]; M.face(P, '#d8c8a0'); M.face(P[::-1], '#a89870'); [M.face([q(u0, -.42, .485), q(u1, -.42, .485), q(u1, .42, .485), q(u0, .42, .485)], col) for u0, u1, col in ((-1, -.55, '#b8452e'), (.1, .45, '#e8dcc0'))]
    bx(M, -.35, .35, 1.1, 1.6, .38, .44, '#8a6c4c'); [bx(M, s * .3 - .03, s * .3 + .03, y - .03, y + .03, 0, .38, '#6a4c34') for s in (-1, 1) for y in (1.15, 1.55)]; cyl(M, 0, 1.35, .44, .62, .1, '#b8bcbe', 8, .07); [cyl(M, x, 1.25, .44, .52, .035, '#f0ece0', 6) for x in (-.22, .22)]; [bx(M, .6 + a, .6 + b, 1.7, 2.3, 0, .5, '#7a746a') for a, b in ((0, .15), (.55, .7))]; bx(M, .75, 1.15, 1.75, 2.25, .05, .12, '#d85a20'); cyl(M, .95, 2.0, .5, .78, .2, '#3a3c3e', 9, .16); return M
def khubani(lod):
    M = new('khubani', lod); R = random.Random(6)
    for i, x in enumerate((-2.4, -.8, .8, 2.4)):
        z0, z1 = .34, .9; P = [(x - .7, .9, z0), (x + .7, .9, z0), (x + .7, -.7, z1), (x - .7, -.7, z1)]; M.face(P, ('#e0862c', '#d9742a', '#e8983c', '#cf6a24')[i]); M.face(P[::-1], '#8a6c4c'); [bar(M, P[a], P[(a + 1) % 4], .04, '#a8845a', 4) for a in range(4)]; [bar(M, (x + s * .6, -.6, z1), (x + s * .6, -.75, -.1), .035, '#7a5c40', 4) for s in (-1, 1)]; [bar(M, (x + s * .6, .85, z0), (x + s * .6, .9, -.1), .035, '#7a5c40', 4) for s in (-1, 1)]
        if lod < 2:
            for _ in range(22): u, v = R.uniform(-.6, .6), R.uniform(.05, .95); dome(M, x + u, .9 - 1.6 * v, z0 + (z1 - z0) * v + .01, [(.07, 0), (0, .06)], R.choice(('#f0a050', '#d9681c', '#e88a30')), 5)
    [bowl(M, x, 1.5, 0, .34, '#e0862c', lod) for x in (-1.6, 1.7)]; return M
def drishya(lod): M = new('drishya', lod); [bx(M, x - .1, x + .1, -.1, .1, -.4, 1.05, '#ece8dc') for x in (-4, -2, 0, 2, 4)]; [bar(M, (-4, 0, z), (4, 0, z), .045, '#2f8f9a', L2(lod, 6, 4)) for z in (.45, .95)]; return M
def board_(name, lod, c): M = new(name, lod); [bar(M, (x, 0, -.4), (x, 0, 3.0), .06, '#a8acae', 6) for x in (-1.15, 1.15)]; bx(M, -1.8, 1.8, .05, .1, 1.6, 3.05, c); bx(M, -1.7, 1.7, .1, .115, 1.7, 2.95, '#eeece4'); bx(M, -1.62, 1.62, .115, .13, 1.78, 2.87, c); return M
def mile(lod): M = new('mile', lod); bx(M, -.3, .3, -.12, .12, -.3, .62, '#f0ece0'); n = L2(lod, 8, 4); P = [(.3 * math.cos(math.pi * k / n), .62 + .3 * math.sin(math.pi * k / n)) for k in range(n + 1)]; M.face([(x, .12, z) for x, z in P][::-1], '#e0b02c'); M.face([(x, -.12, z) for x, z in P], '#e0b02c'); [M.quad((a, .12, b), (a, -.12, b), (c, -.12, d), (c, .12, d), '#e0b02c') for (a, b), (c, d) in zip(P, P[1:])]; return M
def khamba(lod): M = new('khamba', lod); bar(M, (0, 0, -.5), (0, 0, 8.2), .13, '#b0aaa0', L2(lod, 7, 5)); [bx(M, -1.1, 1.1, -.05, .05, z, z + .1, '#7a5c40') for z in (7.4, 6.7)]; [cyl(M, x, 0, z, z + .18, .05, '#e8e4da', 5) for z in (7.5, 6.8) for x in (-1, -.4, .4, 1)]; return M
def burj(lod):
    """an old watch-house: stone laced with timber in bands, small openings, a flat roof, on its own outcrop"""
    M = new('burj', lod); R = random.Random(8); rock(M, 0, -2, [(-4, 11), (0, 9.4), (4, 7.8), (7.4, 6.2), (8, 5.2)], [(4, '#7f7a72'), (9, '#96907f')], 12, L2(lod, 22, 12), 2, .14, .85, joints=6, joint=.18, ragged=0)
    z = 8.0; n = L2(lod, 11, 5)
    for i in range(n): h = 9.0 / n; k = 3.0 - .5 * i / n; c = '#7a5638' if i % 2 else R.choice(('#a89e8c', '#b0a694', '#9c927f')); a = h * (.35 if i % 2 else 1.65); bx(M, -k, k, -2 - k, -2 + k, z - (1 if i == 0 else 0), z + a, c); z += a
    bx(M, -3.1, 3.1, -5.1, 1.1, z, z + .25, '#6a4c34'); bx(M, -2.9, 2.9, -4.9, .9, z + .25, z + .45, '#a08a6c'); [bx(M, x - .35, x + .35, .55, .72, 13.4, 14.6, '#1c1814') for x in (-1.2, 1.2)]; bx(M, -.5, .5, .85, 1.02, 8.3, 10.0, '#4a3424'); [bx(M, -.5 + q, .5 + q, 1.0, 1.5 + .4 * j, 7.6 - .5 * j, 8.1 - .5 * j, '#9c927f') for j, q in enumerate((0, 0, .3))]; return M
def gilas(lod):
    """the last kilometre of a valley glacier at a tenth of its size (110 long, 44 wide): cracked blue-white ice in the middle, grey rubble along both sides and over the snout; the snout is the front"""
    M = new('gilas', lod); nx, ny = L2(lod, (34, 54), (15, 22)); R = random.Random(9); ph = [R.uniform(0, 6) for _ in range(8)]; P = []
    for j in range(ny + 1):
        v = j / ny; y = 55 - 110 * v; end = min(1, v / .16) ** .55; row = []
        for i in range(nx + 1):
            u = i / nx * 2 - 1; w = (15 + 7 * v) * (.35 + .65 * end); x = u * w + 3.2 * math.sin(v * 4 + ph[0]); crest = 1 - abs(u) ** 2.6; e = abs(u); mor = math.exp(-((e - .86) / .09) ** 2); crack = (.5 + .5 * math.sin(v * 95 + 5 * u * u + 2 * math.sin(u * 5 + ph[1]))) * (.5 + .5 * math.sin(u * 17 + ph[2] + v * 6))
            h = 23.5 * v - 1.5 + end * 6.2 * (.30 + .70 * crest) + mor * 1.5 * end - crack * 1.5 * end * (1 - mor) * (e < .8) + R.uniform(-.25, .25) * end; row.append((x, y, (23.5 * v - 5 if j else -4) if (i in (0, nx) or j == 0) else h))
        P.append(row)
    for j in range(ny):
        for i in range(nx):
            u = (i + .5) / nx * 2 - 1; v = (j + .5) / ny; e = abs(u); a, b, c, d = P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]; dirt = max(0, min(1, (e - .52 + .10 * math.sin(v * 13 + ph[3])) * 6)); dirt = max(dirt, max(0, min(1, (.17 - v + .06 * math.sin(u * 7 + ph[4])) * 9)), .75 * math.exp(-((u - .1 - .06 * math.sin(v * 5)) / .05) ** 2)); low = min(p[2] for p in (a, b, c, d)); hi = (a[2] + b[2] + c[2] + d[2]) / 4; ice = mix('#dfe8ea', '#a9c8d2', max(0, min(1, (hi - low) * .9))); k = mix(ice, R.choice(('#7f7b74', '#8c877e', '#726e67')), dirt * .93); M.face([a, c, b], k); M.face([a, d, c], dim(k, R.uniform(.95, 1.05)))
    return M
def cairn_(name, lod, cloth=False):
    M = new(name, lod); R = random.Random(5); n = L2(lod, 7, 5); z = 0
    for r, h in ((.85, .32), (.72, .28), (.6, .26), (.48, .24), (.36, .22), (.26, .2), (.16, .22)): rock(M, R.uniform(-.06, .06), R.uniform(-.06, .06), [(-.05, r * .9), (h * .4, r), (h, r * .82)], [(9, R.choice(GREY))], R.random(), n, 1, .14, .92, R.uniform(0, 6), joints=2, z0=z); z += h
    boulders(M, [(1.1, .3, .3), (-1.0, .6, .24), (.3, 1.2, .2)], GREY, 4, lod); return M
def bench(lod): M = new('bench', lod); [bx(M, x - .22, x + .22, -.25, .25, -.3, .42, '#9a9284') for x in (-.9, .9)]; bx(M, -1.3, 1.3, -.28, .28, .42, .5, '#8a6c4c'); return M


# ------------------------------------------------------------------ Song-Kul
def yurt_(name, lod, felt, strip, pipe=False, door='#b8552e', old=0.):
    """felt over its lattice: a straight wall that leans out a hair, a domed roof, the round smoke hole and its flap, two girths of rope, a wooden door"""
    M = new(name, lod); n = L2(lod, 32, 16); r = 3.0; R = random.Random(4); wv = [1 + .008 * math.sin(k * 2.1) for k in range(n)]; prof = [(-.15, r * .985), (.1, r), (.75, r * 1.01), (1.42, r * 1.005), (1.62, r * 1.02), (1.72, r * 1.0), (2.05, r * .86), (2.42, r * .66), (2.74, r * .45), (2.96, r * .25)]
    ring = lambda z, q: [(q * wv[k] * math.cos(tau * (k + .5) / n), q * wv[k] * math.sin(tau * (k + .5) / n), z + (.012 * math.sin(k * 1.3) if z > 1.5 else 0)) for k in range(n)]; P = [ring(*p) for p in prof]
    for j in range(len(P) - 1):
        for k in range(n):
            q = (k + 1) % n; a = tau * (k + 1) / n
            if j in (1, 2) and abs(a - math.pi / 2) < .20 + .001: continue
            c = strip if j == 3 else felt; c = dim(c, (.97 + .03 * math.sin(k * tau / n * 8)) * (1 - old * .12 * R.random())); M.quad(P[j][k], P[j][q], P[j + 1][q], P[j + 1][k], c)
    nn = L2(lod, 16, 9); top = 2.96; q = lambda rr, z: [(rr * math.cos(tau * k / nn), rr * math.sin(tau * k / nn), z) for k in range(nn)]; A, B_, C = q(r * .25, top), q(r * .23, top + .16), q(r * .13, top + .25); [M.quad(A[k], A[(k + 1) % nn], B_[(k + 1) % nn], B_[k], '#8a5a38') for k in range(nn)]; [M.quad(B_[k], B_[(k + 1) % nn], C[(k + 1) % nn], C[k], '#6a4630') for k in range(nn)]; M.face(C, '#2a2420'); fl = [(-.72, -.75, top + .10), (.72, -.75, top + .10), (.66, .05, top + .29), (-.66, .05, top + .29)]; M.face(fl, dim(felt, .95)); M.face(fl[::-1], dim(felt, .7))
    for z in (.5, 1.1): [bar(M, (r * 1.02 * wv[k] * math.cos(tau * (k + .5) / n), r * 1.02 * wv[k] * math.sin(tau * (k + .5) / n), z), (r * 1.02 * wv[(k + 1) % n] * math.cos(tau * (k + 1.5) / n), r * 1.02 * wv[(k + 1) % n] * math.sin(tau * (k + 1.5) / n), z), .018, '#8a7a60', 3) for k in range(n) if lod < 2 and not abs(tau * (k + 1) / n - math.pi / 2) < .2]
    # ropes from the roof to pegs
    m = L2(lod, 10, 0); [bar(M, (r * .5 * math.cos(a), r * .5 * math.sin(a), 2.70), (r * 1.03 * math.cos(a), r * 1.03 * math.sin(a), 1.64), .014, '#a89a80', 3) or bar(M, (r * 1.03 * math.cos(a), r * 1.03 * math.sin(a), 1.64), (r * 1.22 * math.cos(a), r * 1.22 * math.sin(a), 0), .014, '#a89a80', 3) for a in [tau * (i + .3) / max(1, m) for i in range(m)] if abs(a - math.pi / 2) > .4]
    w = .60; y = r * .955; [bx(M, s * w - .07, s * w + .07, y - .15, y + .12, -.1, 1.5, '#7a4a2e') for s in (-1, 1)]; bx(M, -w - .07, w + .07, y - .15, y + .12, 1.42, 1.56, '#7a4a2e'); [bx(M, *sorted((s * .02, s * (w - .07))), y - .05, y + .02, .02, 1.42, door) for s in (-1, 1)]; lod < 2 and [bx(M, *sorted((s * .1, s * (w - .16))), y + .02, y + .04, a, b, mix(door, '#ffffff', .16)) for s in (-1, 1) for a, b in ((.14, .66), (.78, 1.3))]; bx(M, -w, w, y, y + .4, -.1, .06, '#8a6c4c')
    if pipe: cyl(M, .55, -.6, 2.5, 3.9, .07, '#6a6e70', 7); cyl(M, .55, -.6, 3.9, 4.02, .13, '#5a5e60', 7, .03)
    return M
boz = lambda l: yurt_('boz', l, FELT, RED_)
boz2 = lambda l: yurt_('boz2', l, '#d2ccbd', '#8a8474', True, '#5a7a94', 1.)
def kerege(lod):
    """a yurt going up: crossed willow lattice, the door frame, the ring held on its poles"""
    M = new('kerege', lod); r = 2.95; n = L2(lod, 44, 20); C = '#b0502e'; P = lambda a, z: (r * math.cos(a), r * math.sin(a), z); m = 3
    for k in range(n):
        a0 = tau * k / n
        for s in (-1, 1):
            q = [P(a0 + s * tau / n * 2.4 * i / m, 1.5 * i / m) for i in range(m + 1)]
            if any(abs((math.atan2(p[1], p[0]) - math.pi / 2)) < .2 for p in q): continue
            [bar(M, u, v, .022, C, 3) for u, v in zip(q, q[1:])]
    N = L2(lod, 36, 18); [bar(M, P(tau * (k + .5) / N, 1.46), (.72 * math.cos(tau * (k + .5) / N), .72 * math.sin(tau * (k + .5) / N), 2.98), .028, C, 3) for k in range(N)]; [bar(M, (.72 * math.cos(tau * k / 14), .72 * math.sin(tau * k / 14), 3.0), (.72 * math.cos(tau * (k + 1) / 14), .72 * math.sin(tau * (k + 1) / 14), 3.0), .06, '#8a3a24', 5) for k in range(14)]; [bar(M, (-.7, y, 3.02), (0, y, 3.2), .025, '#8a3a24', 3) or bar(M, (0, y, 3.2), (.7, y, 3.02), .025, '#8a3a24', 3) for y in (-.15, .15)]
    [bx(M, s * .6 - .07, s * .6 + .07, 2.75, 2.98, -.1, 1.55, '#7a4a2e') for s in (-1, 1)]; bx(M, -.67, .67, 2.75, 2.98, 1.45, 1.6, '#7a4a2e'); k = L2(lod, 10, 6)
    for i in range(k):      # felt already round the back
        a, b = math.pi * 1.08 + 1.7 * i / k, math.pi * 1.08 + 1.7 * (i + 1) / k; q = [(1.03 * r * math.cos(t), 1.03 * r * math.sin(t), z) for t, z in ((a, 0), (b, 0), (b, 1.5), (a, 1.5))]; M.face(q, FELT); M.face([(x * .985, y * .985, z) for x, y, z in q][::-1], '#c8c2b2')
    [cyl_x(M, 3.9, y, .3, .3, 1.7, FELT2, L2(lod, 10, 6)) for y in (1.0, 1.65)]; cyl_x(M, 3.9, 1.32, .84, .28, 1.6, FELT, L2(lod, 10, 6)); return M
def vagon(lod):
    """the herders' and beekeepers' wagon: a box on four wheels, white above and blue below, a rounded roof, a ladder to its door"""
    M = new('vagon', lod); L_, W = 3.2, 1.2; BL_, WH = '#4a8cc0', '#ece8dc'; [cyl_x(M, 0, 0, .1, .1, .1, '#222426', 5) if 0 else None]; n = L2(lod, 12, 7)
    for x in (-2.1, 2.1):
        for y in (-1.02, 1.02): q = [(x + .46 * math.cos(tau * k / n), .46 + .46 * math.sin(tau * k / n)) for k in range(n)]; [M.face([(u, y + .11, v) for u, v in q][::-1], '#232527'), M.face([(u, y - .11, v) for u, v in q], '#232527')]; [M.quad((a[0], y - .11, a[1]), (a[0], y + .11, a[1]), (b[0], y + .11, b[1]), (b[0], y - .11, b[1]), '#1c1d1f') for a, b in zip(q, q[1:] + q[:1])]; s = 1 if y > 0 else -1; h = [(x + .2 * math.cos(tau * k / 8), y + s * .12, .46 + .2 * math.sin(tau * k / 8)) for k in range(8)]; M.face(h[::-1] if s > 0 else h, '#c8ccca')
        bar(M, (x, -1, .46), (x, 1, .46), .06, '#3a3c3e', 5)
    bx(M, -L_, L_, -W + .1, W - .1, .72, .9, '#5a4030'); bx(M, -L_, L_, -W, W, .9, 1.75, BL_); bx(M, -L_, L_, -W, W, 1.75, 2.85, WH); bx(M, -L_ - .02, L_ + .02, -W - .02, W + .02, 1.72, 1.79, '#f4f1ea'); lod < 2 and [bx(M, x - .012, x + .012, y0, y1, .9, 2.85, dim(WH, .8)) for x in [-L_ + 2 * L_ * i / 13 for i in range(1, 13)] for y0, y1 in ((W, W + .008), (-W - .008, -W))]
    k = L2(lod, 9, 5); f = lambda t: (W + .14) * math.cos(math.pi * t); g = lambda t: 2.82 + .5 * math.sin(math.pi * t); X = L_ + .15
    for i in range(k): a, b = i / k, (i + 1) / k; M.quad((-X, f(a), g(a)), (-X, f(b), g(b)), (X, f(b), g(b)), (X, f(a), g(a)), '#8c9290'); [M.face(q[::-1] if s > 0 else q, WH) for s in (-1, 1) for q in ([(s * L_, f(a) * .9, g(a) - .04), (s * L_, 0, 2.8), (s * L_, f(b) * .9, g(b) - .04)],)]
    M.quad((X, W + .14, 2.8), (X, -W - .14, 2.8), (-X, -W - .14, 2.8), (-X, W + .14, 2.8), '#6a6e6c')
    for x in (-2.1, 2.0): bx(M, x - .5, x + .5, W, W + .05, 1.75, 2.55, '#f4f1ea'); bx(M, x - .42, x + .42, W + .05, W + .06, 1.83, 2.47, GLASS); bx(M, x - .02, x + .02, W + .06, W + .075, 1.83, 2.47, '#f4f1ea'); [bx(M, *sorted((x + s * .52, x + s * .92)), W, W + .04, 1.75, 2.55, BL_) for s in (-1, 1)]
    bx(M, -.42, .42, W, W + .05, .95, 2.7, '#3f7aa8'); bx(M, -.25, .25, W + .05, W + .06, 1.95, 2.45, GLASS); [bar(M, (s * .3, W + .05, .9), (s * .3, W + .75, 0), .035, '#8a6c4c', 4) for s in (-1, 1)]; [bx(M, -.32, .32, W + .1 + .18 * i, W + .26 + .18 * i, .72 - .23 * i, .76 - .23 * i, '#a8845a') for i in range(4)]; cyl(M, -1.4, -.3, 3.2, 4.0, .08, '#5a5e60', 7); bar(M, (L_, 0, .8), (L_ + 1.6, 0, .35), .05, '#3a3c3e', 5); return M
def kashaa(lod):
    M = new('kashaa', lod); r = 9; n = L2(lod, 22, 14); R = random.Random(6); C = ('#8a7a64', '#9a8a72', '#7a6a56')
    for k in range(n):
        a, b = tau * k / n + math.pi / 2 + .1, tau * (k + 1) / n + math.pi / 2 + .1; p, q = (r * math.cos(a), r * math.sin(a)), (r * math.cos(b), r * math.sin(b)); bar(M, (*p, -.5), (*p, 1.7), .08, C[k % 3], L2(lod, 6, 4))
        if k == n - 1: continue
        [bar(M, (p[0] * 1.01, p[1] * 1.01, z + R.uniform(-.06, .06)), (q[0] * 1.01, q[1] * 1.01, z + R.uniform(-.06, .06)), .05, R.choice(C), L2(lod, 5, 3)) for z in (.45, .85, 1.25, 1.55)]
    q = (r * math.cos(math.pi / 2 + .1), r * math.sin(math.pi / 2 + .1)); [bar(M, (q[0], q[1], z), (q[0] + 1.6, q[1] + 1.9, z), .05, '#a8947a', 5) for z in (.4, .8, 1.2)]; return M
def horse(M, x0, y0, turn, coat, lod, saddle='#7a3a26', cloth='#a83a2c', mane='#241c18', graze=0.):
    """one horse standing: a lofted body, neck and head, four jointed legs, mane and tail, a plain saddle over a plain cloth"""
    n = L2(lod, 12, 7); S = K.Mesh('h') if 0 else M; i0 = None; F = []
    class Q:      # (collects, then turned and set down)
        def face(self, p, c): F.append((p, c))
        def quad(self, a, b, c, d, col): F.append(([a, b, c, d], col))
    q = Q(); B_ = [((-.86, 0, 1.12), .12, .16, 0), ((-.78, 0, 1.12), .25, .29, 0), ((-.52, 0, 1.12), .31, .34, 0), ((-.1, 0, 1.05), .30, .33, 0), ((.3, 0, 1.06), .29, .34, 0), ((.6, 0, 1.12), .25, .34, .1), ((.78, 0, 1.18), .16, .24, .3)]; loft(q, B_, coat, n)
    d = graze; hd = lambda t: t; N0, N1, N2 = (.62, 0, 1.24), (.98, 0, 1.52 - .55 * d), (1.2, 0, 1.80 - 1.15 * d); loft(q, [(N0, .17, .30, .75), (((N0[0] + N1[0]) / 2, 0, (N0[2] + N1[2]) / 2), .13, .235, .8), (N1, .105, .18, .82), (N2, .09, .13, .75)], coat, n)
    e = (N2[0] + .02, 0, N2[2] + .03); hz = (e[0] + .42, 0, e[2] - .30 - .12 * d); loft(q, [((e[0] - .08, 0, e[2] + .02), .07, .11, .3), ((e[0] + .06, 0, e[2] - .03), .10, .145, .35), ((e[0] + .24, 0, e[2] - .15), .075, .105, .5), ((hz[0] - .06, 0, hz[2] + .03), .06, .075, .5), (hz, .05, .06, .5)], [coat, coat, coat, dim(coat, .62)], n)
    [cone_(q, (e[0] - .04, s * .06, e[2] + .10), (e[0] - .03, s * .075, e[2] + .27), .035, .004, coat, 4) for s in (-1, 1)]
    for lx, back in ((.52, 0), (-.62, 1)):
        for s in (-1, 1): y = s * .15; f = .05 * s; k = (lx + f + (-.07 if back else .02), y, .58); a = (lx + f - (.02 if back else 0), y, .14); cone_(q, (lx + f, y, 1.0), k, .13 if back else .105, .058, coat, L2(lod, 7, 5)); cone_(q, k, a, .055, .04, mix(coat, mane, .5), L2(lod, 6, 4)); cone_(q, a, (a[0] + .04, y, 0), .045, .065, '#2a2420', L2(lod, 6, 4))
    m = L2(lod, 7, 3)
    for i in range(m): t = i / (m - 1); p = [N0[j] + (N2[j] - N0[j]) * t for j in range(3)]; h = .30 - .15 * t; b = (p[0] - .72 * h, 0, p[2] + .74 * h); cone_(q, b, (b[0] - .02, .10, b[2] - .24), .055, .012, mane, 4)
    [cone_(q, (-.84, 0, 1.28), (-1.0, 0, 1.0), .05, .075, mane, 5), cone_(q, (-1.0, 0, 1.0), (-.98, 0, .45), .075, .015, mane, 5)]
    k = L2(lod, 8, 5); arc = lambda u, r, a: (u, r * .31 * math.cos(a) * 1.05, 1.06 + r * .35 * math.sin(a))
    for i in range(k): a, b = -.15 + (math.pi + .3) * i / k, -.15 + (math.pi + .3) * (i + 1) / k; q.quad(arc(.26, 1.05, a), arc(.26, 1.05, b), arc(-.36, 1.05, b), arc(-.36, 1.05, a), cloth); 0 < i < k - 1 and q.quad(arc(.14, 1.12, a), arc(.14, 1.12, b), arc(-.24, 1.12, b), arc(-.24, 1.12, a), saddle)
    cone_(q, (.15, 0, 1.42), (.18, 0, 1.58), .06, .045, saddle, 6); loft(q, [((-.28, 0, 1.45), .17, .03, 0), ((-.22, 0, 1.50), .19, .06, 0), ((-.12, 0, 1.45), .15, .03, 0)], saddle, 8); [cone_(q, (.0, s * .34, 1.15), (.02, s * .37, .68), .015, .015, '#3a2a20', 3) for s in (-1, 1)]; [bar_(q, (.02 + u, s * .37, .66), (.02 + u + .02, s * .37, .66)) for s in (-1, 1) for u in (-.06,)] if 0 else None
    c, s = math.cos(turn), math.sin(turn); [M.face([(x0 + p[0] * c - p[1] * s, y0 + p[0] * s + p[1] * c, p[2]) for p in P_], col) for P_, col in F]
    return (x0 + hz[0] * c, y0 + hz[0] * s, hz[2])
def at_(lod):
    M = new('at', lod); [bar(M, (x, 2.0, -.4), (x, 2.0, 1.25), .07, '#8a7a64', 6) for x in (-3.4, 0, 3.4)]; bar(M, (-3.7, 2.0, 1.15), (3.7, 2.0, 1.2), .06, '#9a8a72', 6)
    for x, a, c, m, cl in ((-2.7, 1.45, '#7a4a2c', '#241a14', '#a83a2c'), (-1.0, 1.62, '#4a3226', '#1c1612', '#3f6f94'), (.95, 1.5, '#b8b2a8', '#6a665e', '#8a5a34'), (2.6, 1.66, '#9a5a30', '#c8a070', '#a83a2c')): h = horse(M, x, .1, a, c, lod, cloth=cl, mane=m); bar(M, h, (h[0] + .1, 2.0, 1.17), .012, '#5a4a38', 3)
    return M
def at1(lod): M = new('at1', lod); horse(M, 0, 0, .3, '#7a4a2c', lod, graze=.9); return M
def chabandes(lod):
    """three herders come on horseback to watch: plain coats and caps"""
    M = new('chabandes', lod); n = L2(lod, 9, 6)
    for x, y, a, c, m, coat, cap, cl in ((-2.5, .3, 1.35, '#7a4a2c', '#241a14', '#3a4f6a', '#e8e2d2', '#8a5a34'), (.2, -.4, 1.62, '#b0a898', '#6a665e', '#6a4030', '#2f3438', '#3f6f94'), (2.8, .4, 1.85, '#5a3626', '#1c1612', '#5f6a48', '#e8e2d2', '#a83a2c')):
        horse(M, x, y, a, c, lod, cloth=cl, mane=m); u = lambda f, s, z: (x + f * math.cos(a) - s * math.sin(a), y + f * math.sin(a) + s * math.cos(a), z); cone_(M, u(-.06, 0, 1.40), u(-.04, 0, 1.72), .19, .20, coat, n); cone_(M, u(-.04, 0, 1.72), u(-.02, 0, 2.02), .20, .10, coat, n); cone_(M, u(-.01, 0, 2.02), u(0, 0, 2.10), .06, .06, '#b88a68', 6)
        hx, hy, hz = u(.01, 0, 2.08); dome(M, hx, hy, hz, [(.06, 0), (.105, .07), (.11, .14), (.09, .21)], '#b88a68', n); dome(M, hx, hy, hz + .17, [(.13, 0), (.12, .06), (.08, .13), (0, .15)], cap, n)
        for s in (-1, 1): cone_(M, u(-.04, s * .10, 1.46), u(.26, s * .33, 1.20), .10, .075, '#3a3630', 6); cone_(M, u(.26, s * .33, 1.20), u(.16, s * .37, .76), .075, .06, '#2a2420', 6); cone_(M, u(-.02, s * .20, 1.92), u(.10, s * .27, 1.62), .065, .055, coat, 6); cone_(M, u(.10, s * .27, 1.62), u(.32, s * .09, 1.52), .05, .04, coat, 6)
    return M
def shagyl_(name, sd):
    def f(lod):
        """15 m of a stream's edge, along x: stones on both sides, low bars of pale gravel"""
        M = new(name, lod); R = random.Random(sd); boulders(M, [(R.uniform(-7.5, 7.5), s * R.uniform(1.3, 3.0), r) for s in (-1, 1) for r in ((.62, .45, .38, .3, .26, .22) if lod < 2 else (.55, .4))] + [(R.uniform(-7, 7), R.uniform(-.9, .9), R.uniform(.18, .34)) for _ in range(L2(lod, 3, 1))], ('#8f887c', '#a39b8c', '#7d776d', '#b0a897'), sd, 2)
        for s, x, L_, w in ((-1, -3.5, 5, 1.3), (1, 2.5, 6, 1.6), (-1, 5, 3.4, 1.0)): k = L2(lod, 10, 6); P = [(x + L_ * .5 * math.cos(tau * i / k) * R.uniform(.85, 1.1), s * 2.2 + w * math.sin(tau * i / k) * R.uniform(.8, 1.1)) for i in range(k)]; [M.face([(*P[i], -.35), (*P[(i + 1) % k], -.35), (x, s * 2.2, .26)], R.choice(('#b8ae9a', '#c2b8a4', '#aea48f'))) for i in range(k)]
        return M
    return f
def tash_(name, sd, big):
    def f(lod):
        """a broken outcrop: a few big angular blocks, smaller ones fallen round them"""
        M = new(name, lod); R = random.Random(sd); C = ('#8b8478', '#9b9386', '#7b7469')
        for x, y, r, h in big: rock(M, x, y, [(-.8, r * 1.15), (h * .25, r), (h * .7, r * .86), (h, r * .5)], [(h * .5, R.choice(C)), (99, R.choice(C))], R.random(), 13 if lod < 2 else 8, 2 if lod < 2 else 1, .16, R.uniform(.65, .95), R.uniform(0, 6), (R.uniform(-.12, .12), R.uniform(-.1, .1)), .05, 4, .2, ragged=.3, sides=5)
        boulders(M, [(R.uniform(-5.5, 5.5), R.uniform(-3.5, 3.5), R.uniform(.25, .8)) for _ in range(L2(lod, 12, 5))], C, sd + 1, lod); return M
    return f
def koprue(lod):
    M = new('koprue', lod); R = random.Random(3)
    for s in (-1, 1): bar(M, (s * 3.5, -7, -.3), (s * 3.5, 7, -.3), .24, '#6a5440', L2(lod, 8, 5)); [bx(M, s * 3.55 - .09, s * 3.55 + .09, y - .09, y + .09, -.5, 1.05, '#7a6450') for y in (-6.6, -3.3, 0, 3.3, 6.6)]; [bar(M, (s * 3.55, -6.9, z), (s * 3.55, 6.9, z), .07, '#9a8468', L2(lod, 6, 4)) for z in (.5, .98)]; bx(M, s * 3.2 - .12, s * 3.2 + .12, -7, 7, .02, .2, '#8a7458')
    N = L2(lod, 44, 14); [bx(M, -3.3 + R.uniform(-.1, .1), 3.3 + R.uniform(-.1, .1), -7 + 14 * i / N + .015, -7 + 14 * (i + 1) / N - .015, -.12, .025 + R.uniform(0, .012), R.choice(('#9a8468', '#8a7458', '#a8927a', '#82705a'))) for i in range(N)]; [wall(M, -3.9, 3.9, *sorted((s * 7, s * 8)), -.1, GREY, 5 + s, *L2(lod, (.9, 3), (3, 2))) if 0 else bx(M, -3.9, 3.9, *sorted((s * 6.9, s * 7.8)), -3, -.14, '#8f8a80') for s in (-1, 1)]; return M
def ashuu(lod):
    """the pass's marker: a tapered white pillar with a blue band and a blank plate, on two steps, stones heaped round"""
    M = new('ashuu', lod); bx(M, -1.5, 1.5, -1.5, 1.5, -.5, .22, '#b0aaa0'); bx(M, -1.05, 1.05, -1.05, 1.05, .22, .48, '#c0bab0'); q = lambda r, z: [(r, -r * .7, z), (r, r * .7, z), (-r, r * .7, z), (-r, -r * .7, z)]
    for (z0, r0), (z1, r1), c in (((.48, .62), (2.6, .5), '#f0ece2'), ((2.6, .5), (3.0, .478), '#3f7fb4'), ((3.0, .478), (4.4, .40), '#f0ece2')): A, B_ = q(r0, z0), q(r1, z1); [M.quad(A[k], A[(k + 1) % 4], B_[(k + 1) % 4], B_[k], dim(c, 1 if k % 2 else .94)) for k in range(4)]
    M.face([(.40, -.28, 4.4), (.40, .28, 4.4), (0, 0, 4.85)], '#e0dcd0'); M.face([(.40, .28, 4.4), (-.40, .28, 4.4), (0, 0, 4.85)], '#e8e4d8'); M.face([(-.40, .28, 4.4), (-.40, -.28, 4.4), (0, 0, 4.85)], '#e0dcd0'); M.face([(-.40, -.28, 4.4), (.40, -.28, 4.4), (0, 0, 4.85)], '#d8d4c8'); bx(M, -.36, .36, .36, .44, 1.2, 2.1, '#8a8f92')
    R = random.Random(4); boulders(M, [(1.9 * math.cos(a) * R.uniform(.95, 1.3), 1.9 * math.sin(a) * R.uniform(.95, 1.3), R.uniform(.22, .5)) for a in [tau * i / 15 for i in range(15)]], GREY, 5, lod); return M
def dasturkon(lod):
    M = new('dasturkon', lod); M.quad((-1.9, -1.4, .03), (1.9, -1.4, .03), (1.9, 1.4, .03), (-1.9, 1.4, .03), '#8a3a2c'); M.quad((-1.7, -1.2, .04), (1.7, -1.2, .04), (1.7, 1.2, .04), (-1.7, 1.2, .04), '#b8563a'); bx(M, -1.1, 1.1, -.5, .5, .3, .36, '#a8845a'); [bx(M, x - .04, x + .04, y - .04, y + .04, .03, .3, '#7a5c40') for x in (-1, 1) for y in (-.42, .42)]; bx(M, -.8, .8, -.36, .36, .36, .37, '#f0ece2'); cyl(M, 0, 0, .37, .6, .1, '#c8a040', 9, .07); [cyl(M, x, y, .37, .44, .05, '#f4f1ea', 7, .07) for x in (-.6, -.3, .35, .65) for y in (-.2, .2)]; [dome(M, x, 0, .37, [(.14, 0), (.13, .05), (0, .08)], '#c88a44', 8) for x in (-.42, .5)]; [bx(M, x - .4, x + .4, y - .28, y + .28, .04, .16, c) for x, y, c in ((-1.0, .9, '#3f6f94'), (.2, .95, '#d9a03a'), (1.1, -.9, '#4f7a5c'), (-.3, -.95, '#c8603a'))]; return M
def tezek(lod): M = new('tezek', lod); R = random.Random(7); k = L2(lod, (9, 5), (4, 2)); [bx(M, -1.6 + 3.2 * i / k[0] + .01, -1.6 + 3.2 * (i + 1) / k[0] - .01, -.55 + R.uniform(-.05, .05), .55 + R.uniform(-.05, .05), 1.2 * j / k[1], 1.2 * (j + 1) / k[1] - .015, R.choice(('#4a3c2c', '#54442f', '#5e4c36', '#443628'))) for i in range(k[0]) for j in range(k[1])]; M.quad((-1.7, -.7, 1.2), (1.7, -.7, 1.2), (1.7, 0, 1.42), (-1.7, 0, 1.42), '#6f8a94'); M.quad((-1.7, 0, 1.42), (1.7, 0, 1.42), (1.7, .7, 1.2), (-1.7, .7, 1.2), '#7a96a0'); [bx(M, x - .16, x + .16, .3, .6, 1.25, 1.5, GREY[1]) for x in (-1.2, .1, 1.3)]; return M
def gaz(lod):
    M = new('gaz', lod); C, W = '#4f86ae', 1.0; [cyl_x(M, s * .9, y, .45, .45, .28, '#1c1d1f', L2(lod, 13, 7)) for s in (-1, 1) for y in (1.9, -1.6)]; bx(M, -.5, .5, -3.0, 2.8, .55, .8, '#2c2e30'); bx(M, -W, W, .4, 1.7, .8, 1.55, C); bx(M, -W + .05, W - .05, .45, 1.55, 1.55, 2.2, GLASS); [bx(M, s * (W - .06) - .06, s * (W - .06) + .06, y - .05, y + .05, 1.55, 2.2, C) for s in (-1, 1) for y in (.45, 1.5)]; bx(M, -W, W, .35, 1.65, 2.2, 2.34, C); bx(M, -.62, .62, 1.7, 2.85, .8, 1.5, C); [bx(M, *sorted((s * .62, s * 1.02)), 1.35, 2.5, .95, 1.06, C) for s in (-1, 1)]; bx(M, -.5, .5, 2.85, 2.9, .85, 1.4, '#e4e0d4'); [cyl(M, s * .8, 2.45, 1.06, 1.3, .13, '#f4efdc', 8) for s in (-1, 1)]; bx(M, -1.05, 1.05, 2.75, 3.02, .55, .78, '#c8ccca')
    bx(M, -1.15, 1.15, -3.1, .3, .95, 1.1, '#6a5440'); [bx(M, *sorted((s * 1.1, s * 1.15)), -3.1, .3, z, z + .2, '#9aa8a0') for s in (-1, 1) for z in (1.12, 1.36, 1.6)]; [bx(M, -1.15, 1.15, y - .025, y + .025, z, z + .2, '#9aa8a0') for y in (-3.08, .28) for z in (1.12, 1.36, 1.6)]; dome(M, 0, -1.4, 1.1, [(1.0, 0), (1.05, .5), (.7, 1.0), (0, 1.25)], '#c2a862', L2(lod, 12, 7)); return M
def ural(lod):
    M = new('ural', lod); C = '#3f6a4a'; n = L2(lod, 14, 8)
    def wh(x, y, r=.33): q = [(y + r * math.cos(tau * k / n), r + r * math.sin(tau * k / n)) for k in range(n)]; [bar(M, (x, *a), (x, *b), .055, '#1c1d1f', 4) for a, b in zip(q, q[1:] + q[:1])]; [bar(M, (x, y, r), (x, *q[k]), .01, '#b8bcbe', 3) for k in range(0, n, 2)] if lod < 2 else None
    wh(0, .75); wh(0, -.7); wh(1.05, -.35, .3); bar(M, (0, .75, .33), (0, .45, 1.0), .03, '#c8ccce', 5); bar(M, (-.35, .35, 1.08), (.35, .35, 1.08), .02, '#c8ccce', 4); loft_y = [(.4, .1, .82), (.2, .17, .86), (-.1, .15, .84)]; [bx(M, -w, w, y - .14, y + .14, z - .14, z + .1, C) for y, w, z in loft_y]; bx(M, -.14, .14, -.65, -.12, .78, .9, '#2a2622'); bx(M, -.2, .2, -.1, .35, .35, .68, '#7a7e80'); cyl(M, 0, .52, .88, 1.06, .1, '#f4efdc', 8); bx(M, -.09, .09, -1.0, -.45, .66, .7, C)
    k = L2(lod, 8, 4); P = [(.62, .34, .55), (1.0, .36, .62)]; prof = [(.95, .06, .06), (.7, .2, .2), (.2, .3, .28), (-.5, .3, .3), (-.75, .24, .26)]; m = L2(lod, 10, 6); rr = [[(.68 + a * math.cos(tau * j / m), y, .56 + b * math.sin(tau * j / m)) for j in range(m)] for y, a, b in prof]; [M.quad(A[j], A[(j + 1) % m], B_[(j + 1) % m], B_[j], C) for A, B_ in zip(rr, rr[1:]) for j in range(m)]; M.face(rr[-1], C); bx(M, .5, .86, -.45, .05, .78, .88, '#2a2622'); bar(M, (0, -.2, .35), (1.05, -.35, .3), .03, '#5a5e60', 4); return M
def bak(lod): M = new('bak', lod); [(cyl(M, x, 0, 0, .52, .17, '#c0c4c4', L2(lod, 10, 7)), cyl(M, x, 0, .52, .62, .17, '#c0c4c4', L2(lod, 10, 7), .1), cyl(M, x, 0, .62, .72, .11, '#aab0b0', 8)) for x in (-1.5, -1.08)]; bx(M, -.4, 1.9, -.3, .3, .15, .5, '#8a7a64'); bx(M, -.32, 1.82, -.22, .22, .5, .505, '#5a8a9a'); [bx(M, x - .06, x + .06, -.34, .34, -.1, .2, '#6a5a48') for x in (-.1, 1.6)]; [bar(M, (x, -1.2, -.2), (x, -1.2, 1.6), .035, '#8a7a64', 5) for x in (-.7, .1)]; bx(M, -.75, .15, -1.3, -1.1, 1.0, 1.04, '#8a7a64'); cyl(M, -.3, -1.15, 1.05, 1.4, .14, '#4a8cc0', 8); cyl(M, -.3, -1.05, .7, .82, .14, '#e8e4da', 9, .22); return M
def kazyk(lod): M = new('kazyk', lod); bx(M, -.08, .08, -.08, .08, -.4, 1.25, '#e8e4da'); bx(M, -.085, .085, -.085, .085, .85, 1.05, '#c23a2a'); return M
def aara(lod): M = new('aara', lod); [(bx(M, x - .28, x + .28, y - .25, y + .25, .18, .72, c), bx(M, x - .33, x + .33, y - .3, y + .3, .72, .8, '#b8bcbc'), [bx(M, x + s * .2 - .03, x + s * .2 + .03, y - .2, y + .2, -.1, .18, '#6a5440') for s in (-1, 1)], bx(M, x - .16, x + .16, y + .25, y + .27, .24, .3, '#2a2420')) for i in range(L2(lod, 5, 5)) for j in range(2) for x, y, c in ((-2.6 + 1.3 * i, -1.0 * j, ('#4a8cc0', '#ece8dc', '#d9b23a', '#5f9a7a')[(i + j * 2) % 4]),)]; return M


KITS = {'hunza': ('kk', dict(pul=pul, tunnel=tunnel, parapet=parapet, gabion=gabion, truck=truck, truckb=truckb, jeep=jeep, naav=naav, ghat=ghat, dukan=dukan, chai=chai, khubani=khubani, drishya=drishya, board=lambda l: board_('board', l, '#1f6a4a'), mile=mile, khamba=khamba, burj=burj, gilas=gilas, cairn=lambda l: cairn_('cairn', l), bench=bench)),
        'songkul': ('sk', dict(boz=boz, boz2=boz2, kerege=kerege, vagon=vagon, kashaa=kashaa, at=at_, at1=at1, chabandes=chabandes, tash=tash_('tash', 5, ((-1.4, 0, 1.7, 2.6), (1.6, .5, 1.3, 1.9), (.2, -1.6, 1.0, 1.3))), tash2=tash_('tash2', 9, ((0, 0, 2.4, 3.8), (3.0, .8, 1.5, 2.2), (-2.9, -.4, 1.6, 2.5), (1.2, 2.4, 1.0, 1.2))), shagyl=shagyl_('shagyl', 3), shagyl2=shagyl_('shagyl2', 8), koprue=koprue, ashuu=ashuu, dasturkon=dasturkon, tezek=tezek, gaz=gaz, ural=ural, bak=bak, board=lambda l: board_('sboard', l, '#2f6aa8'), kazyk=kazyk, cairn=lambda l: cairn_('scairn', l), aara=aara))}


def main():
    for kit, (pre, fns) in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        K.export_lods(f'models/nextregions/{kit}.json', {f'{pre}_{n}': tuple([f(l).obj()] for l in (0, 2)) for n, f in fns.items()}, scale=50, note=f'The next regions ({kit}) — tools/blender/nextregions/nextregions_w2a.py')


if __name__ == '__main__': main()

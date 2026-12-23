"""Landmarks of two far places. [new regions 2, 22 Dec 2026] → models/nextregions/{emirates,denali}.json
Same helpers, axes and rules as nextregions.py beside it: +Y is the front, a piece along the road runs along x; lettering is left blank; from general knowledge, not a survey.

  emirates  ae_deckpark (the viewing decks: three round-ended terraces under shade sails, hung over the drop on -Y), ae_sail, ae_kiosk, ae_kioskb (container kiosks), ae_zipline (the launch tower; its cables run off to -Y), ae_shade (a folded steel shade),
            ae_gabion, ae_retain (8 m of wall each), ae_rockfence (10 m of rock-fall net), ae_suv, ae_suvb, ae_pickup, ae_lamp, ae_bench, ae_bin, ae_km, ae_arrow, ae_sign (blank), ae_tank, ae_trough, ae_tent (an awning), ae_falaj (a water channel), ae_wadiwall, ae_goatpen,
            ae_boulder, ae_boulderb, ae_slabs (bedded limestone), ae_cairn
  denali    dn_truss (14.5 m of the steel truss bridge; the road runs through), dn_trussend (its portal and abutment), dn_girder (12 m of the East Fork bridge with a pier), dn_plank (9.3 m of a timber bridge): all with z 0 at the road, lateralM 0, roadYM 0, overRoad,
            dn_bus, dn_rangertruck, dn_shelter, dn_toilets, dn_cabin, dn_woodpile, dn_parksign (blank), dn_wayside, dn_milepost, dn_picnic, dn_bearbox, dn_tors, dn_spires, dn_rockfall (Polychrome's coloured rock), dn_erratic, dn_erraticb, dn_drift, dn_log, dn_burl, dn_antlers, dn_cairn

    python3 tools/blender/nextregions/nextregions_w2c.py [kit]
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nextregions import *
from nextregions import K, tau, new, mix, dim, rock, boulders, wall
from nextregions2 import cyl_x, L2
from nextregions3 import busbody

HAJ = ('#97928a', '#a98d69', '#7b6a5d', '#bcae98', '#8f8577')
STEEL, CORTEN, SAIL, ORANGE = '#8d9499', '#8a4f34', '#efe6d2', '#d9682e'
def tri(M, a, b, c, col): M.face([a, b, c], col); M.face([a, c, b], dim(col, .8))
def two(M, P, col, under=.72): M.face(P, col); M.face(P[::-1], dim(col, under))


def bedded(M, x, y, r, h, sd, lod, squash=.8, turn=0., cols=HAJ):
    """a block of limestone: a few slabs of one stack, their edges stepping in and out, broken square"""
    R = random.Random(sd); z = -.4; n = L2(lod, 9, 6); k = max(2, round(h / .38) if lod < 2 else round(h / .9)); base = [(tau * i / n + R.uniform(-.16, .16), R.uniform(.82, 1.12)) for i in range(n)]
    for j in range(k):
        t = (j + 1) / k; q = (h + .4) / k * R.uniform(.8, 1.2); s = r * (1.05 - .42 * t ** 2.2) * R.uniform(.90, 1.06); ox, oy = R.uniform(-.06, .06) * r, R.uniform(-.06, .06) * r; c = R.choice(cols)
        P = [(x + ox + s * w * math.cos(a + turn), y + oy + s * w * math.sin(a + turn) * squash) for a, w in base]
        for i in range(n): a, b = P[i], P[(i + 1) % n]; M.quad((*a, z), (*b, z), (*b, z + q), (*a, z + q), dim(c, R.uniform(.88, 1.06)))
        M.face([(*p, z + q) for p in P], dim(c, 1.1)); z += q

# ------------------------------------------------------------------ the Emirates
def stadium(cx, cy, L, r, n):
    """a long shape with round ends, along x"""
    P = [(cx + L / 2 + r * math.cos(a), cy + r * math.sin(a)) for a in [-math.pi / 2 + math.pi * i / n for i in range(n + 1)]]; return P + [(2 * cx - x, 2 * cy - y) for x, y in P]
def deck(M, cx, cy, L, r, z, foot, lod, wood='#a08058'):
    n = L2(lod, 10, 5); P = stadium(cx, cy, L, r, n); Q = stadium(cx, cy, L, r - .35, n); N = len(P)
    M.face([(*p, z) for p in Q], wood); [M.quad((*P[i], z), (*P[(i + 1) % N], z), (*Q[(i + 1) % N], z), (*Q[i], z), '#d8d2c6') for i in range(N)]
    for i in range(N): a, b = P[i], P[(i + 1) % N]; M.quad((*a, z - .55), (*b, z - .55), (*b, z), (*a, z), '#e4ded2')
    M.face([(*p, z - .55) for p in P[::-1]], '#8a8478')
    if lod < 2: [bx(M, x - .02, x + .02, cy - r * .92, cy + r * .92, z, z + .015, dim(wood, .8)) for x in [cx - L / 2 + L * i / 16 for i in range(17)]]
    st = 1 if lod < 2 else 3
    for i in range(0, N, st):
        a, b = Q[i], Q[(i + st) % N]; bar(M, (*a, z), (*a, z + 1.12), .035, STEEL, 4); bar(M, (*a, z + 1.12), (*b, z + 1.12), .045, '#b98a5a', 4); M.face([(*a, z + .12), (*b, z + .12), (*b, z + 1.02), (*a, z + 1.02)], '#9fb4ba'); M.face([(*b, z + .12), (*a, z + .12), (*a, z + 1.02), (*b, z + 1.02)], '#9fb4ba')
    for x in (cx - L * .4, cx, cx + L * .4):
        for y in (cy - r * .5, cy + r * .5): cyl(M, x, y, foot, z - .5, .34, '#c8c0b2', L2(lod, 9, 6))
def sail(M, A, B, C, D, col, lod, sag=.9):
    """a stretched cloth between four points, its middle lower than its high corners"""
    n = L2(lod, 6, 2); g = lambda u, v: tuple((A[i] * (1 - u) * (1 - v) + B[i] * u * (1 - v) + C[i] * u * v + D[i] * (1 - u) * v) - (sag * 4 * (u * (1 - u) + v * (1 - v)) * .5 if i == 2 else 0) + ((.5 - (u if i == 0 else v)) * 0) for i in range(3))
    pin = lambda u, v: (lambda p: (p[0] + (cx - p[0]) * .16 * 4 * (v * (1 - v) if u in (0, 1) else u * (1 - u) if v in (0, 1) else 0), p[1] + (cy - p[1]) * .16 * 4 * (v * (1 - v) if u in (0, 1) else u * (1 - u) if v in (0, 1) else 0), p[2]))(g(u, v)); cx, cy = (A[0] + B[0] + C[0] + D[0]) / 4, (A[1] + B[1] + C[1] + D[1]) / 4
    for i in range(n):
        for j in range(n): a, b, c, d = pin(i / n, j / n), pin((i + 1) / n, j / n), pin((i + 1) / n, (j + 1) / n), pin(i / n, (j + 1) / n); two(M, [a, b, c], dim(col, .97 + .05 * ((i + j) % 2)), .8); two(M, [a, c, d], col, .8)
def mast(M, x, y, z0, z1, lx, ly, lod): bar(M, (x, y, z0), (x + lx, y + ly, z1), .11, '#e8e6e0', L2(lod, 8, 5)); return (x + lx, y + ly, z1)
def deckpark(lod):
    M = new('deckpark', lod); bx(M, -27, 27, 5.2, 11, -1.5, .02, '#b8ab96')      # (the paved edge the decks leave from)
    for cx, cy, L, r, z in ((-17, -1.5, 13, 5.2, .3), (2, -7.5, 15, 6.2, -.35), (20, -.5, 9, 5.0, .75)):
        deck(M, cx, cy, L, r, z, -26, lod); bx(M, cx - 1.6, cx + 1.6, cy + r - .8, 6.0, z - .4, z + .01, '#c8b89c'); [bar(M, (cx + s * 1.6, cy + r - .3, z + 1.1), (cx + s * 1.6, 5.8, 1.1), .04, STEEL, 4) for s in (-1, 1)]
        for x in (cx - L * .3, cx + L * .3): bx(M, x - 1.3, x + 1.3, cy - .35, cy + .35, z, z + .45, '#d8d0c0'); bx(M, x - 1.3, x + 1.3, cy - .32, cy + .32, z + .45, z + .5, '#a08058')
        (cyl(M, cx, cy - r + .9, z, z + 1.25, .06, IRON, 6), bar(M, (cx - .05, cy - r + 1.15, z + 1.3), (cx + .05, cy - r + .5, z + 1.42), .12, '#4a6a78', 7))
    a = [mast(M, x, y, z, h, lx, ly, lod) for x, y, z, h, lx, ly in ((-24.6, 2.4, .3, 5.2, -.6, .5), (-9.6, 2.4, .3, 6.6, .5, .5), (-9.8, -5.6, .3, 4.6, .5, -.6), (-24.4, -5.6, .3, 6.4, -.5, -.6))]; sail(M, *a, SAIL, lod)
    a = [mast(M, x, y, z, h, lx, ly, lod) for x, y, z, h, lx, ly in ((-6.6, -3.0, -.35, 6.2, -.5, .6), (10.6, -3.0, -.35, 4.8, .5, .6), (10.4, -12.4, -.35, 6.6, .5, -.6), (-6.4, -12.4, -.35, 4.7, -.5, -.6))]; sail(M, *a, '#e2b27a', lod)
    a = [mast(M, x, y, z, h, lx, ly, lod) for x, y, z, h, lx, ly in ((14.8, 3.4, .75, 5.4, -.5, .5), (25.6, 3.2, .75, 6.8, .5, .5), (25.4, -4.4, .75, 5.0, .5, -.6), (14.8, -4.4, .75, 6.6, -.5, -.6))]; sail(M, *a, SAIL, lod); return M
def sailstand(lod): M = new('sail', lod); a = [mast(M, x, y, -.3, h, x * .06, y * .08, lod) for x, y, h in ((-5, 3, 3.4), (5, 3, 4.8), (5, -3, 3.3), (-5, -3, 4.9))]; sail(M, *a, '#e2b27a', lod, .7); [(bx(M, x - .9, x + .9, -.4, .4, .7, .78, '#a08058'), cyl(M, x, 0, 0, .7, .08, IRON, 6), [bx(M, x - .8, x + .8, *sorted((s * .75, s * 1.05)), .4, .46, '#a08058') for s in (-1, 1)]) for x in (-2.2, 2.2)]; return M
def container(M, c0, lod, L=6.06, W=2.44, H=2.6):
    bx(M, -L / 2, L / 2, -W, 0, .12, H, c0); n = L2(lod, 20, 0)
    for i in range(n): x = -L / 2 + .2 + (L - .4) * i / max(1, n - 1); bx(M, x - .06, x + .06, -W - .035, -W, .3, H - .2, dim(c0, .9), skip='b')
    for s in (-1, 1): [bx(M, *sorted((s * L / 2, s * (L / 2 + .035))), -W + .15 + (W - .3) * i / 7 - .05, -W + .15 + (W - .3) * i / 7 + .05, .3, H - .2, dim(c0, .9)) for i in range(L2(lod, 8, 0))]; [bx(M, s * (L / 2 - .08) - .1, s * (L / 2 - .08) + .1, y - .1, y + .1, .1, H + .03, dim(c0, .72)) for y in (-W + .06, -.06)]
    bx(M, -L / 2 - .02, L / 2 + .02, -W - .02, .02, H - .12, H + .04, dim(c0, .78)); bx(M, -L / 2 - .2, L / 2 + .2, -W - .2, .4, -.4, .12, '#b8ab96')
def kiosk_(name, c0, c1, lod):
    M = new(name, lod); container(M, c0, lod); bx(M, -2.2, 1.0, .0, .03, 1.05, 2.2, '#2a2623'); bx(M, -2.3, 1.1, 0, .5, .98, 1.06, '#c9a878'); two(M, [(-2.3, .03, 2.28), (1.1, .03, 2.28), (1.1, 1.5, 2.75), (-2.3, 1.5, 2.75)][::-1], c1); [bar(M, (x, .05, 1.7), (x, 1.4, 2.68), .02, IRON, 4) for x in (-2.2, 1.0)]
    bx(M, 1.6, 2.5, .0, .04, .14, 2.15, '#4a5054'); bx(M, -1.9, .7, .04, .06, 1.1, 1.5, '#d8c8a0'); bx(M, -2.6, 2.6, -.3, -.2, 2.64, 3.25, c1); [cyl(M, x, 2.4, 0, .74, .04, IRON, 5) or cyl(M, x, 2.4, .72, .77, .45, '#c9a878', L2(lod, 12, 7)) for x in (-1.6, .8)]; [cyl(M, x + dx, 2.4 + dy, 0, .46, .19, c1, 7) for x in (-1.6, .8) for dx, dy in ((.75, .1), (-.7, -.2))]; return M
def kiosk(lod): return kiosk_('kiosk', CORTEN, '#e8dcc4', lod)
def kioskb(lod): return kiosk_('kioskb', '#e6e0d2', ORANGE, lod)
def zipline(lod):
    """the launch tower: a steel frame with stairs, its platform out over the edge, four cables gone into the void"""
    M = new('zipline', lod); W_ = '#e8e6e0'; zp = 5.2; F = [(-4, 3), (4, 3), (4, -4), (-4, -4)]; bx(M, -5.4, 5.4, -3, 5, -2, .03, '#b8ab96')
    for x, y in F: bar(M, (x, y, -14 if y < 0 else -1), (x, y, 10.6 if y < 0 else 8.6), .17, W_, L2(lod, 8, 5))
    for a, b in zip(F, F[1:] + F[:1]): [bar(M, (*a, z), (*b, z), .1, W_, 5) for z in (zp - .25, 8.5)]; bar(M, (*a, .1), (*b, zp - .3), .06, STEEL, 4); bar(M, (*b, .1), (*a, zp - .3), .06, STEEL, 4)
    bx(M, -4.4, 4.4, -8.6, 3.4, zp - .12, zp, '#8e8578'); [bx(M, x - .12, x + .12, -8.6, 3.4, zp - .5, zp - .12, W_) for x in (-3.8, 0, 3.8)]; [bar(M, (x, -8.2, zp - .4), (x, -4, zp - 3.6), .1, W_, 5) for x in (-3.8, 3.8)]
    for x in (-4.3, 4.3): [bar(M, (x, -8.5, zp + h), (x, 3.3, zp + h), .035, ORANGE, 4) for h in (.55, 1.1)]; [bar(M, (x, y, zp), (x, y, zp + 1.1), .035, ORANGE, 4) for y in (-8.5, -5.5, -2.5, .5, 3.3)]
    two(M, [(-5, 4.2, 8.8), (5, 4.2, 8.8), (5, -5.4, 10.9), (-5, -5.4, 10.9)][::-1], '#e9dcc0'); [bar(M, (x, 4.2, 8.7), (x, -5.4, 10.8), .09, W_, 5) for x in (-4.9, 0, 4.9)]
    for x in (-3, -1, 1, 3): bar(M, (x, -3.8, 9.4), (x * 1.4, -240, -58), .035, '#4a4e52', 3)
    bar(M, (-4.2, -3.8, 9.4), (4.2, -3.8, 9.4), .13, ORANGE, 6); N = L2(lod, 14, 5)
    for i in range(N): t = i / N; bx(M, 4.6, 6.0, 4.6 - 8.4 * t - 8.4 / N, 4.6 - 8.4 * t, zp * t, zp * t + .06 if lod < 2 else zp * (t + 1 / N), '#8e9498')
    [bar(M, (x, 4.6, 1.1), (x, -3.8, zp + 1.1), .04, ORANGE, 4) for x in (4.6, 6.0)]; [bar(M, (x, 4.6, .1), (x, -3.8, zp + .1), .09, W_, 5) for x in (4.6, 6.0)]; return M
def shade(lod):
    """a folded plate of steel on leaning legs"""
    M = new('shade', lod); c = '#b0764a'; P = [(-5.6, 2.6, 2.5), (-1.8, 3.0, 3.7), (1.8, 2.7, 2.7), (5.6, 3.1, 3.9)]; Q = [(-5.4, -2.4, 3.3), (-1.6, -2.8, 2.7), (2.0, -2.5, 3.6), (5.4, -2.9, 2.9)]
    for i in range(3):
        for F, k in (([P[i], P[i + 1], Q[i + 1]], 1.0), ([P[i], Q[i + 1], Q[i]], .86)): M.face([(x, y, z + .1) for x, y, z in F][::-1], dim(c, k)); M.face(F, dim(c, k * .7))
    for A in (P, Q): [bar(M, a, b, .07, dim(c, .8), 5) for a, b in zip(A, A[1:])]
    [bar(M, P[i], Q[i], .07, dim(c, .8), 5) for i in range(4)]
    for (x, y, z), (a, b) in ((P[1], (-2.8, 1.6)), (Q[1], (-2.8, -1.4)), (P[2], (2.8, 1.5)), (Q[2], (2.8, -1.4)), (P[0], (-4.6, 1.2)), (Q[3], (4.6, -1.3))): bar(M, (a, b, -.4), (x, y, z), .09, '#6a5040', L2(lod, 7, 4)); cyl(M, a, b, -.3, .12, .28, CONC, 7)
    bx(M, -5.8, 5.8, -3.0, 3.2, -.5, .04, '#b8ab96'); bx(M, -4, 4, -1.9, -1.3, .04, .5, '#cfc5b2'); bx(M, -4, 4, -1.9, -1.3, .5, .56, '#a08058'); [bx(M, x - .8, x + .8, .2, .9, .74, .8, '#cfc5b2') or bx(M, x - .15, x + .15, .4, .7, .04, .74, '#b8ab96') for x in (-2, 2)]; return M
def stones(M, x0, x1, y, z0, z1, sd, cols, w, h, lod, batter=0., gap=.03, proud=.05):
    """a face of fitted stones looking +Y: a darker back, each stone a little proud and its edge turned"""
    R = random.Random(sd); yy = lambda z: y - batter * (z - z0); M.quad((x1, yy(z0), z0), (x0, yy(z0), z0), (x0, yy(z1), z1), (x1, yy(z1), z1), dim(cols[2], .55))
    if lod == 2: w, h = w * 3.2, h * 2
    z = z0
    while z < z1 - .05:
        q = min(z1, z + h * R.uniform(.8, 1.2)); q = z1 if z1 - q < h * .4 else q; x = x0
        while x < x1 - .02:
            b = min(x1, x + w * R.uniform(.6, 1.4)); b = x1 if x1 - b < w * .4 else b; p = proud * R.uniform(.5, 1.4); c = dim(R.choice(cols), R.uniform(.9, 1.08)); A = [(b - gap, z + gap), (x + gap, z + gap), (x + gap, q - gap), (b - gap, q - gap)]
            if lod < 2:
                j = [(a + (-.03 if i in (0, 3) else .03) * R.uniform(.5, 1.6), t + (.02 if i < 2 else -.02) * R.uniform(.5, 1.6)) for i, (a, t) in enumerate(A)]; M.face([(a, yy(t) + p, t) for a, t in j], c); [M.quad((A[i][0], yy(A[i][1]), A[i][1]), (A[(i + 1) % 4][0], yy(A[(i + 1) % 4][1]), A[(i + 1) % 4][1]), (j[(i + 1) % 4][0], yy(j[(i + 1) % 4][1]) + p, j[(i + 1) % 4][1]), (j[i][0], yy(j[i][1]) + p, j[i][1]), dim(c, .82)) for i in range(4)]
            else: M.face([(a, yy(t) + p, t) for a, t in A], c)
            x = b
        z = q
def gabion(lod):
    M = new('gabion', lod); M.quad((-4, -1.5, -.6), (4, -1.5, -.6), (4, -1.5, 3), (-4, -1.5, 3), '#8f877b')
    for k, (y, z0, z1) in enumerate(((.5, -.6, 1.0), (.0, 1.0, 2.0), (-.5, 2.0, 3.0))):
        stones(M, -4, 4, y, z0, z1, 5 + k, ('#97928a', '#a0988b', '#8c857b', '#a69e90', '#928b80'), .34, .26, lod, 0, .02, .05); M.quad((4, y, z1), (-4, y, z1), (-4, y - 1, z1), (4, y - 1, z1), '#a39a8c'); [M.quad(*[(s * 4, a, b) for a, b in ((-1.5, z0), (y, z0), (y, z1), (-1.5, z1))][::s], '#8f877b') for s in (-1, 1)]
        if lod < 2: [bar(M, (x, y + .09, z0), (x, y + .09, z1 + .01), .016, '#b4b8ba', 3) for x in (-4, -2, 0, 2, 4)]; [bar(M, (-4, y + .09, z), (4, y + .09, z), .016, '#b4b8ba', 3) for z in (max(z0, 0), z1)]
    return M
def retain(lod):
    M = new('retain', lod); M.quad((-4, -.7, -.6), (4, -.7, -.6), (4, -.7, 4.2), (-4, -.7, 4.2), '#8f877b'); stones(M, -4, 4, .6, -.6, 4.2, 9, ('#a59b8c', '#b3a690', '#8f8577', '#bcae98', '#9c8a72'), .62, .36, lod, .14, .018, .04); bx(M, -4, 4, -.7, .06, 4.2, 4.42, '#c4b9a6'); [M.quad(*[(s * 4, a, b) for a, b in ((-.7, -.6), (.6, -.6), (-.07, 4.2), (-.7, 4.2))][::s], '#8f877b') for s in (-1, 1)]
    [bx(M, x - .07, x + .07, .3, .62, z, z + .14, '#3a3632') for x, z in ((-2.4, .8), (0, .8), (2.4, .8), (-1.2, 2.2), (1.2, 2.2))]; return M
def rockfence(lod):
    M = new('rockfence', lod); [(bx(M, x - .09, x + .09, -.09, .09, -.6, 3.3, '#7d8488'), bar(M, (x, -.05, 3.2), (x, -3.0, -.2), .025, '#5a6064', 3)) for x in (-5, 0, 5)]; [bar(M, (-5, .1, z), (5, .1, z), .024, '#5a6064', 3) for z in ((.15, 1.2, 2.2, 3.2) if lod < 2 else (.15, 1.7, 3.2))]; n = L2(lod, 26, 8); H = 3.05
    for i in range(n + 1):
        for s in (-1, 1):      # a net of wide diamonds
            x0 = -5 + 10 * i / n; x1 = x0 + s * H; t = 1 if abs(x1) <= 5 else (s * 5 - x0) / (s * H); bar(M, (x0, .1, .15), (x0 + s * H * t, .1, .15 + H * t), .011 if lod < 2 else .016, '#6c7276', 3)
    boulders(M, [(-3.2, -.8, .45), (1.4, -.7, .35), (3.6, -.9, .5)], HAJ, 4, lod); return M
def car(M, c, lod, L=4.7, W=1.92, H=1.86, bed=False):
    """a big desert car: body with cut corners, dark glass set into a narrower cabin, wheels in arches"""
    w = W / 2; b = L / 2; B_ = [(-b, .55), (-b + .06, .42), (b - .1, .42), (b, .60), (b, .98), (b - .14, 1.12), (b - 1.25, 1.18), (-b + .02, 1.16)]; [M.face([(s * w, y, z) for y, z in (B_ if s > 0 else B_[::-1])], c) for s in (-1, 1)]; [M.quad((-w, q[0], q[1]), (w, q[0], q[1]), (w, p[0], p[1]), (-w, p[0], p[1]), dim(c, 1.04)) for p, q in zip(B_, B_[1:] + B_[:1])]
    y0 = -.55 if bed else -b + .12; T = [(b - 1.3, 1.17), (b - 1.95, H - .04), (y0 + .34, H), (y0, 1.16)]; v = w - .17; lo = [(s * (w - .03), y, z) for s in (-1, 1) for y, z in (T[0], T[3])]
    P = lambda s, i: (s * ((w - .03) if i in (0, 3) else v), *T[i])
    for s in (-1, 1): F = [P(s, i) for i in (3, 0, 1, 2)]; M.face(F if s > 0 else F[::-1], c); g = lambda u, t: tuple(a + (d - a) * t for a, d in zip([p + (q - p) * u for p, q in zip(P(s, 3), P(s, 0))], [p + (q - p) * u for p, q in zip(P(s, 2), P(s, 1))])); [(lambda G: M.face([(x + s * .04, y, z) for x, y, z in (G if s > 0 else G[::-1])], '#1f262b'))([g(u0, .14), g(u1, .14), g(u1, .86), g(u0, .86)]) for u0, u1 in (((.05, .46), (.50, .93)) if bed else ((.05, .30), (.34, .62), (.66, .94)))]
    M.quad(P(-1, 1), P(1, 1), P(1, 2), P(-1, 2), dim(c, 1.06)) if 0 else M.quad(P(1, 1), P(-1, 1), P(-1, 2), P(1, 2), dim(c, 1.06)); M.quad(P(1, 0), P(-1, 0), P(-1, 1), P(1, 1), '#1f262b'); M.quad(P(-1, 3), P(1, 3), P(1, 2), P(-1, 2), '#1f262b')
    if bed: bx(M, -w + .12, w - .12, -b + .1, y0 - .06, 1.12, 1.17, '#2a2c2e'); [bx(M, *sorted((s * w, s * (w - .1))), -b + .02, y0, 1.12, 1.32, c) for s in (-1, 1)]; bx(M, -w, w, -b, -b + .08, 1.1, 1.32, c)
    for s in (-1, 1):
        for y in (-b + .92, b - .88): cyl_x(M, s * (w - .10), y, .40, .40, .26, '#1c1d1f', seg(lod, 16, 11, 7)); cyl_x(M, s * (w + .03), y, .40, .23, .03, '#a4a9ac', seg(lod, 10, 8, 6))
        bx(M, s * (w - .24) - .16, s * (w - .24) + .16, b - .02, b + .02, .78, .95, '#f2f0e4'); bx(M, s * (w - .12) - .08, s * (w - .12) + .08, -b - .015, -b + .02, .75, 1.05, '#a8241e'); bx(M, *sorted((s * w, s * (w + .16))), b - 1.5, b - 1.36, 1.16, 1.32, dim(c, .8))
    bx(M, -.55, .55, b - .01, b + .03, .62, .92, '#2a2d30'); bx(M, -w + .05, w - .05, b - .05, b + .06, .40, .58, '#3a3d40'); bx(M, -w + .05, w - .05, -b - .06, -b + .05, .42, .60, '#3a3d40')
def suv(lod): M = new('suv', lod); car(M, '#eeece6', lod); return M
def suvb(lod): M = new('suvb', lod); car(M, '#b9a88c', lod, 4.9, 1.96, 1.9); return M
def pickup(lod): M = new('pickup', lod); car(M, '#e8e4da', lod, 5.2, 1.86, 1.80, True); [boulders(M, [(.3, -1.6, .25)], ('#c8b48a',), 3, lod, 1.2)]; return M
def lamp(lod): M = new('lamp', lod); cyl(M, 0, 0, -.3, .3, .24, CONC, 7); bar(M, (0, 0, .2), (0, 0, 6.6), .075, '#e8e6e0', L2(lod, 8, 5)); bar(M, (0, 0, 6.3), (0, 1.5, 6.6), .045, '#e8e6e0', 5); bx(M, -.14, .14, 1.2, 1.9, 6.54, 6.64, '#d0d2d2'); two(M, [(-.6, -.75, 6.75), (.6, -.75, 6.75), (.6, .25, 7.3), (-.6, .25, 7.3)], '#1f2f4a'); return M
def bench(lod): M = new('bench', lod); [bx(M, x - .16, x + .16, -.28, .28, -.2, .42, '#cfc5b2') for x in (-.8, .8)]; [bx(M, -1.15, 1.15, y - .09, y + .09, .42, .49, '#a08058') for y in (-.2, 0, .2)]; return M
def bin_(lod): M = new('bin', lod); cyl(M, 0, 0, -.1, .95, .3, CORTEN, L2(lod, 12, 7)); cyl(M, 0, 0, .95, 1.02, .33, '#6a4030', L2(lod, 12, 7)); cyl(M, 0, 0, 1.02, 1.03, .2, '#1c1a18', 8); return M
def km(lod): M = new('km', lod); bar(M, (0, 0, -.3), (0, 0, 2.0), .035, '#a8acae', 5); bx(M, -.26, .26, .03, .06, 1.35, 2.05, '#0f6a48'); bx(M, -.15, .15, .06, .1, 1.55, 1.85, '#f2efe6'); return M
def arrow(lod):
    M = new('arrow', lod); [bar(M, (x, 0, -.3), (x, 0, 1.9), .04, '#a8acae', 5) for x in (-.5, .5)]; bx(M, -.75, .75, .03, .07, .95, 1.85, '#e8b81e')
    for x in (-.38, .12): P = [(x, 1.05), (x + .18, 1.05), (x + .42, 1.4), (x + .18, 1.75), (x, 1.75), (x + .24, 1.4)]; [M.face([(a, .12, z) for a, z in q][::-1], '#1a1a1a') for q in ([P[0], P[1], P[2], P[5]], [P[5], P[2], P[3], P[4]])]
    return M
def sign(lod): M = new('sign', lod); [bar(M, (x, 0, -.3), (x, 0, 2.7), .05, '#a8acae', 6) for x in (-.9, .9)]; bx(M, -1.4, 1.4, .05, .09, 1.5, 2.75, '#f2efe6'); bx(M, -1.33, 1.33, .09, .13, 1.57, 2.68, '#6b4426'); [bx(M, -1.05, .8 - .5 * i, .13, .17, 2.28 - .34 * i, 2.4 - .34 * i, '#f2efe6') for i in range(2)]; return M
def tank(lod): M = new('tank', lod); [bx(M, x - .2, x + .2, y - .2, y + .2, -.4, 1.5, '#a8a094') for x in (-1.1, 1.1) for y in (-1.1, 1.1)]; bx(M, -1.5, 1.5, -1.5, 1.5, 1.5, 1.68, '#b8b0a4'); n = L2(lod, 18, 9); cyl(M, 0, 0, 1.68, 3.3, 1.2, '#e6dcc4', n); [cyl(M, 0, 0, z, z + .08, 1.24, '#d8ccb0', n) for z in ((2.0, 2.5, 3.0) if lod < 2 else (2.5,))]; dome(M, 0, 0, 3.3, [(1.2, 0), (.7, .28), (.3, .36), (.3, .5), (0, .52)], '#e6dcc4', n); bar(M, (1.3, .3, 1.6), (1.3, .3, -.2), .04, '#4a6a78', 5); return M
def trough(lod): M = new('trough', lod); [bx(M, *q, -.3, .55, '#b8b0a2') for q in ((-1.8, 1.8, -.5, -.36), (-1.8, 1.8, .36, .5), (-1.8, -1.66, -.36, .36), (1.66, 1.8, -.36, .36))]; bx(M, -1.66, 1.66, -.36, .36, .3, .42, '#4f6a68'); boulders(M, [(2.4, .4, .35), (-2.3, -.3, .3)], HAJ, 7, lod); return M
def tent(lod): M = new('tent', lod); a = [(-3, 2.2, 2.0), (3, 2.2, 2.2), (3, -2.2, 2.6), (-3, -2.2, 2.4)]; [bar(M, (x, y, -.2), (x, y, z), .04, '#7a5c40', 5) for x, y, z in a]; sail(M, *a, '#c8b490', lod, .35); two(M, [(-3, -2.2, 2.4), (3, -2.2, 2.6), (3, -2.5, .1), (-3, -2.5, .1)], '#a8916c'); bx(M, -2.6, 2.6, -2.0, 1.5, .02, .06, '#8a3a2e'); [bx(M, x - .5, x + .5, -1.9, -1.4, .06, .34, c) for x, c in ((-1.8, '#c8a878'), (-.6, '#8a5a3c'), (.6, '#c8a878'), (1.8, '#8a5a3c'))]; bx(M, 1.6, 2.4, 2.8, 3.4, 0, .5, '#3f6a8a'); return M
def falaj(lod): M = new('falaj', lod); [stones(M, -5, 5, s_, -.3, .5, 3 + i, HAJ, .5, .26, lod) if s_ > 0 else None for i, s_ in enumerate((.55,))]; bx(M, -5, 5, .28, .52, -.3, .5, '#a89c88'); bx(M, -5, 5, -.52, -.28, -.3, .5, '#a89c88'); bx(M, -5, 5, -.28, .28, .1, .28, '#4f7472'); return M
def wadiwall(lod): M = new('wadiwall', lod); R = random.Random(8); st = L2(lod, .55, 1.8); n = round(9 / st); [[bx(M, -4.5 + 9 * i / n, -4.5 + 9 * (i + 1) / n - .02, -.28 - R.uniform(0, .06), .28 + R.uniform(0, .06), -.3 + .36 * k, .06 + .36 * k + R.uniform(-.04, .02), dim(R.choice(HAJ), R.uniform(.9, 1.06))) for i in range(n) if not (k == 2 and R.random() < .35)] for k in range(3)]; boulders(M, [(4.9, .6, .4), (-4.7, -.5, .35), (1.5, .8, .25)], HAJ, 6, lod); return M
def goatpen(lod):
    M = new('goatpen', lod); C = [(-4, 3), (4, 3), (4, -3), (-4, -3)]; [bar(M, (*p, -.3), (*p, 1.5), .06, '#7a6248', 5) for p in C + [(0, 3), (0, -3), (4, 0), (-4, 0)]]
    for a, b in zip(C, C[1:] + C[:1]): [bar(M, (*a, z), (*b, z), .022, '#8a8f90', 3) for z in (.3, .7, 1.1, 1.4)]
    two(M, [(-4, -.4, 1.7), (0, -.4, 1.7), (0, -3.1, 1.35), (-4, -3.1, 1.35)][::-1], '#a8a298'); [bar(M, (x, -.4, 0), (x, -.4, 1.7), .05, '#7a6248', 5) for x in (-4, 0)]; bx(M, 1.2, 2.8, -2.4, -1.9, 0, .35, '#9a9284'); bx(M, 1.3, 2.7, -2.32, -1.98, .3, .36, '#b89c58'); return M
def bboulder(lod): M = new('boulder', lod); bedded(M, 0, 0, 1.7, 2.0, 3, lod); bedded(M, 2.3, .7, .8, .8, 5, lod); bedded(M, -1.9, .9, .6, .5, 6, lod); return M
def bboulderb(lod): M = new('boulderb', lod); bedded(M, 0, 0, 1.1, 1.0, 13, lod, .7); bedded(M, -1.7, -.3, .75, 1.2, 15, lod); bedded(M, 1.4, .8, .5, .4, 16, lod); return M
def slabs(lod): M = new('slabs', lod); bedded(M, 0, -1, 2.8, 2.6, 23, lod, .6); bedded(M, 3.4, .1, 1.5, 1.4, 25, lod, .8); bedded(M, -3.2, .3, 1.7, 1.0, 26, lod, .7); bedded(M, .8, 1.7, .7, .5, 27, lod); return M
def ccairn(lod, name='cairn', cols=HAJ):
    M = new(name, lod); R = random.Random(5); z = -.1
    for i in range(7): r = .62 * (1 - i / 8.5); q = R.uniform(.16, .26); rock(M, R.uniform(-.05, .05), R.uniform(-.05, .05), [(0, r * .9), (q * .5, r), (q, r * .8)], [(9, R.choice(cols))], 40 + i, L2(lod, 8, 6), 1, .1, .85, R.uniform(0, 3), joints=1, z0=z); z += q * .95
    return M

# ------------------------------------------------------------------ Denali
WS, WS_D, LOGC, LOGD, PBR = '#74503c', '#5c4030', '#8a6242', '#6a4830', '#5a3a22'
def ibeam(M, a, b, w, h, c):
    """a flat-sided member from a to b in the x-z plane at one y: w across y, h deep"""
    (x0, y, z0), (x1, _, z1) = a, b; L = math.hypot(x1 - x0, z1 - z0); ux, uz = (x1 - x0) / L, (z1 - z0) / L; nx, nz = -uz * h / 2, ux * h / 2; P = [(x0 + nx, z0 + nz), (x1 + nx, z1 + nz), (x1 - nx, z1 - nz), (x0 - nx, z0 - nz)]
    M.face([(p, y + w / 2, q) for p, q in P], c); M.face([(p, y - w / 2, q) for p, q in P[::-1]], c); M.quad((P[0][0], y - w / 2, P[0][1]), (P[1][0], y - w / 2, P[1][1]), (P[1][0], y + w / 2, P[1][1]), (P[0][0], y + w / 2, P[0][1]), dim(c, 1.12)); M.quad((P[3][0], y + w / 2, P[3][1]), (P[2][0], y + w / 2, P[2][1]), (P[2][0], y - w / 2, P[2][1]), (P[3][0], y - w / 2, P[3][1]), dim(c, .7))
def truss(lod):
    """one bay, 14.5 m: chords, two diagonals to the top's middle, hangers, floor beams, deck edges, rails, bracing over the road"""
    M = new('truss', lod); X, Y, B0, T0 = 7.25, 4.35, -.95, 7.6
    for y in (-Y, Y):
        ibeam(M, (-X, y, B0), (X, y, B0), .46, .62, WS); ibeam(M, (-X, y, T0), (X, y, T0), .46, .56, WS); ibeam(M, (-X, y, B0), (0, y, T0), .34, .40, mix(WS, WS_D, .3)); ibeam(M, (X, y, B0), (0, y, T0), .34, .40, mix(WS, WS_D, .3)); bx(M, -.14, .14, y - .15, y + .15, B0, T0, WS_D); bx(M, -X - .14, -X + .14, y - .15, y + .15, B0, T0, WS_D)
        for x, z, s in ((0, T0, -1), (-X, B0, 1), (0, B0, 1), (-X, T0, -1)):      # the plates at the joints
            for q in (-1, 1): F = [(x - .8, z - s * .3), (x + .8, z - s * .3), (x + .55, z + s * .75), (x - .55, z + s * .75)]; F = [(a, y + q * .245, b) for a, b in F]; M.face(F if (q > 0) == (s < 0) else F[::-1], dim(WS, .92))
        g = y - math.copysign(.75, y)
        for x in [-X + 1.8125 * (i + .5) for i in range(8)]: bx(M, x - .07, x + .07, g - .07, g + .07, -.3, .95, WS_D)
        [bx(M, -X, X, g - .05, g + .05, z, z + .22, '#8d8f8e') for z in (.35, .72)]; bx(M, -X, X, *sorted((g - math.copysign(.12, y), y)), -.42, .1, '#a8a49a')
    bx(M, -X, X, -Y + .8, Y - .8, -.45, -.04, '#9c988e'); [bx(M, x - .13, x + .13, -Y, Y, B0 - .15, -.45, WS_D) for x in (-X, -3.6, 0, 3.6)]; [bx(M, -X, X, y - .1, y + .1, -.85, -.45, WS_D) for y in (-2.2, 0, 2.2)]
    [bx(M, x - .13, x + .13, -Y, Y, T0 - .1, T0 + .2, WS) for x in (-X, 0)]; [bar(M, (a, -Y, T0), (b, Y, T0), .09, WS_D, 4) for a, b in ((-X, 0), (0, -X), (0, X), (X, 0))]
    for x in (-X, 0): [bar(M, (x, s * Y, T0 - 1.5), (x, s * (Y - 1.7), T0 - .05), .08, WS_D, 4) for s in (-1, 1)]
    return M
def trussend(lod):
    M = new('trussend', lod); Y = 4.35; [bx(M, -.3, .3, y - .28, y + .28, -1.2, 7.9, WS) for y in (-Y, Y)]; bx(M, -.3, .3, -Y, Y, 6.7, 7.9, WS); [bx(M, -.32, .32, -Y + .3 + 8.1 * i / 7, -Y + .55 + 8.1 * i / 7, 6.85, 7.75, WS_D) for i in range(8)]; bx(M, -1.6, 1.6, -6, 6, -5.5, -.12, '#a29d92'); [bx(M, -2.2, 2.2, *sorted((s * 4.9, s * 6)), -5.5, .5, '#aaa59a') for s in (-1, 1)]; return M
def girder(lod):
    M = new('girder', lod); X = 6; bx(M, -X, X, -3.75, 3.75, -.42, -.04, '#a09a8e'); [bx(M, -X, X, *sorted((s * 3.45, s * 3.75)), -.04, .22, '#aaa498') for s in (-1, 1)]
    for y in (-2.5, 0, 2.5): bx(M, -X, X, y - .07, y + .07, -1.55, -.42, '#7f6a58'); bx(M, -X, X, y - .22, y + .22, -1.62, -1.52, '#7f6a58')
    for s in (-1, 1): [bx(M, x - .06, x + .06, *sorted((s * 3.55, s * 3.67)), 0, 1.05, '#8a9094') for x in [-5.25 + 1.5 * i for i in range(8)]]; [bx(M, -X, X, *sorted((s * 3.5, s * 3.58)), z, z + .2, '#a4a9ab') for z in (.48, .82)]
    bx(M, -.55, .55, -3.4, 3.4, -2.3, -1.62, '#a8a296'); [cyl(M, 0, y, -11, -2.3, .48, '#9c968a', L2(lod, 12, 7)) for y in (-2.1, 2.1)]; return M
def plank(lod):
    M = new('plank', lod); X = 4.65; n = L2(lod, 24, 6); [bx(M, -X + 2 * X * i / n + .01, -X + 2 * X * (i + 1) / n - .01, -3.6, 3.6, -.2, -.04, dim('#8a7660', .9 + .16 * ((i * 7) % 5) / 4)) for i in range(n)]; [bx(M, -X, X, y - .16, y + .16, -.75, -.2, '#6a5544') for y in (-2.9, -1, 1, 2.9)]
    for s in (-1, 1): [bx(M, x - .12, x + .12, *sorted((s * 3.45, s * 3.7)), -.8, 1.0, '#7a6048') for x in (-4.4, -1.5, 1.5, 4.4)]; [bx(M, -X, X, *sorted((s * 3.32, s * 3.45)), z, z + .24, '#8a6c50') for z in (.3, .72)]
    bx(M, -.3, .3, -3.6, 3.6, -1.1, -.75, '#6a5544'); [cyl(M, 0, y, -5, -1.1, .2, '#6a5544', 7) for y in (-2.8, 0, 2.8)]; return M
def bus(lod): M = new('bus', lod); busbody(M, 11.6, 2.46, 3.05, .42, '#3f6048', '#3f6048', lod); bx(M, -1.28, 1.28, -5.85, 5.75, .72, .98, '#e4dfcf'); bx(M, -1.2, 1.2, -5.7, 5.7, 3.03, 3.14, '#e4dfcf'); bx(M, -.85, .85, 5.8, 6.35, .5, 1.55, '#3f6048'); bx(M, -.55, .55, 6.35, 6.38, .7, 1.35, '#22282a'); [bx(M, s * .7 - .1, s * .7 + .1, 6.35, 6.39, .95, 1.2, '#f2efe0') for s in (-1, 1)]; [bar(M, (s * 1.25, 5.6, 2.2), (s * 1.62, 6.0, 2.2), .02, IRON, 3) or bx(M, s * 1.62 - .1, s * 1.62 + .1, 5.97, 6.03, 1.9, 2.4, '#22282a') for s in (-1, 1)]; return M
def rangertruck(lod): M = new('rangertruck', lod); car(M, '#e9e8e2', lod, 5.3, 1.9, 1.86, True); [bx(M, *sorted((s * .95, s * .99)), -2.4, 1.9, .82, .94, '#2f6a45') for s in (-1, 1)]; bx(M, -.5, .5, .1, .3, 1.86, 1.95, '#c8a020'); return M
def logs(M, a, b, z0, z1, r, col, lod, over=.35):
    """a wall of logs from a to b (x, y)"""
    n = max(2, round((z1 - z0) / (2 * r * .92))); d = math.dist(a, b); u = ((b[0] - a[0]) / d * over, (b[1] - a[1]) / d * over); [bar(M, (a[0] - u[0], a[1] - u[1], z0 + r + (z1 - z0 - 2 * r) * i / (n - 1)), (b[0] + u[0], b[1] + u[1], z0 + r + (z1 - z0 - 2 * r) * i / (n - 1)), r, dim(col, .88 + .2 * ((i * 5) % 7) / 6), L2(lod, 7, 4)) for i in range(n)]
def pitched(M, x0, x1, y0, y1, z, h, out, col, lod, gab=None, ribs=0):
    """a thick two-sided roof, its ridge along x"""
    ym = (y0 + y1) / 2; s = h / ((y1 - y0) / 2); X0, X1 = x0 - out, x1 + out
    for q in (-1, 1):
        ye = ym + q * ((y1 - y0) / 2 + out); ze = z - out * s; A = [(X0, ye, ze), (X1, ye, ze), (X1, ym, z + h), (X0, ym, z + h)]; F = A if q < 0 else A[::-1]; M.face([(a, b, c + .14) for a, b, c in F], col); M.face(F[::-1], dim('#8a6a4a', .7)); M.quad(*[(a, b, c) for a, b, c in ((X0, ye, ze), (X1, ye, ze), (X1, ye, ze + .14), (X0, ye, ze + .14))][::1 if q < 0 else -1], dim(col, .7))
        for x, t in ((X0, -1), (X1, 1)): G = [(x, ye, ze), (x, ym, z + h), (x, ym, z + h + .14), (x, ye, ze + .14)]; two(M, G, '#6a4830', 1)
        if ribs and lod < 2: [bar(M, (x, ye, ze + .15), (x, ym, z + h + .15), .022, dim(col, 1.12), 3) for x in [X0 + (X1 - X0) * i / ribs for i in range(ribs + 1)]]
    if gab: [two(M, [(x, y0, z), (x, y1, z), (x, ym, z + h)], gab, .9) for x in (x0, x1)]
def shelter(lod):
    M = new('shelter', lod); bx(M, -5.4, 5.4, -3.4, 3.4, -.8, .06, '#a09a8e'); [bar(M, (x, y, 0), (x, y, 2.7), .19, LOGC, L2(lod, 9, 5)) for x in (-4.6, 0, 4.6) for y in (-2.7, 2.7)]; [bar(M, (-5.2, y, 2.8), (5.2, y, 2.8), .2, LOGC, L2(lod, 8, 5)) for y in (-2.7, 2.7)]; [bar(M, (x, -3.1, 2.98), (x, 3.1, 2.98), .16, LOGC, 6) for x in (-4.6, 0, 4.6)]; pitched(M, -4.9, 4.9, -2.8, 2.8, 3.05, 1.9, .8, '#4d5a50', lod, '#7a5a40', 26)
    [bar(M, (x, s * 2.7, 1.9), (x + d, s * 2.7, 2.7), .1, LOGC, 5) for x, d in ((-4.6, .8), (0, .8), (0, -.8), (4.6, -.8)) for s in (-1, 1)]; stones(M, -4.5, 4.5, -2.4, -.1, 1.1, 4, ('#8a827a', '#97897a', '#7a706a', '#a59a8c'), .5, .3, lod); bx(M, -4.5, 4.5, -2.8, -2.4, -.1, 1.2, '#8a8078'); [(bx(M, x - 1.1, x + 1.1, -.4, .4, .72, .8, LOGC), [bx(M, x - 1.1, x + 1.1, *sorted((s * .65, s * .95)), .4, .48, LOGC) for s in (-1, 1)], [bx(M, x + q - .06, x + q + .06, -.85, .85, .06, .72, LOGD) for q in (-.7, .7)]) for x in (-2.4, 2.4)]; return M
def toilets(lod): M = new('toilets', lod); bx(M, -4, 4, -2.4, 2.4, -.8, .05, '#a09a8e'); bx(M, -3.6, 3.6, -2, 2, 0, 2.7, '#7a5a40'); [bx(M, -3.62, 3.62, *q, z, z + .03, '#5f4430') for q in ((2, 2.02), (-2.02, -2)) for z in ([.3 + .3 * i for i in range(8)] if lod < 2 else [])]; pitched(M, -3.6, 3.6, -2, 2, 2.7, 1.3, .6, '#4d5a50', lod, '#7a5a40', 18); [(bx(M, x - .5, x + .5, 2.0, 2.05, .05, 2.15, '#3f4a42'), bx(M, x + .75, x + 1.05, 2.0, 2.04, 1.35, 1.65, '#e8e2d2')) for x in (-2.5, -.8, .9, 2.4)]; [bar(M, (x, -1.2, 3.0), (x, -1.2, 5.0), .12, '#3a3d3e', 7) for x in (-1.7, 1.7)]; return M
def cabin(lod):
    """a patrol cabin: low log walls, crossed corners, a deep porch, shutters with nails out against bears, a food cache on legs behind"""
    M = new('cabin', lod); r = .15; W, D = 3.4, 2.6; [logs(M, a, b, 0, 2.35, r, LOGC, lod) for a, b in (((-W, -D), (W, -D)), ((-W, D), (W, D)))]; [logs(M, a, b, .14, 2.45, r, LOGC, lod) for a, b in (((-W, -D), (-W, D)), ((W, -D), (W, D)))]; bx(M, -W, W, -D, D, 0, 2.3, dim(LOGD, .8)); bx(M, -3.9, 3.9, -3, 4.9, -.7, -.02, '#7a756c'); bx(M, -3.6, 3.6, D, 4.6, -.1, .1, LOGD)
    pitched(M, -W, W, -D, 4.5, 2.5, 1.5, .5, '#8a4434', lod, LOGD, 20); [bar(M, (x, 4.4, .1), (x, 4.4, 2.5), .13, LOGC, 7) for x in (-3.3, -1.1, 1.1, 3.3)]; bar(M, (-3.6, 4.4, 2.45), (3.6, 4.4, 2.45), .13, LOGC, 7); bx(M, -.5, .5, D + .1, D + .2, .1, 2.0, '#4a5a48')
    for x in (-2.1, 2.1): bx(M, x - .45, x + .45, D + .12, D + .2, .95, 1.75, '#e8e2d2'); bx(M, x - .37, x + .37, D + .2, D + .22, 1.02, 1.68, GLASS); [bx(M, *sorted((x + s * .47, x + s * .95)), D + .14, D + .2, .93, 1.77, '#4a5a48') for s in (-1, 1)]
    bar(M, (2.2, -.8, 3.2), (2.2, -.8, 4.9), .13, '#3a3d3e', 8); cyl(M, 2.2, -.8, 4.9, 5.05, .22, '#3a3d3e', 8)
    cx, cy = -7.2, -2.2; [bar(M, (cx + a * 1.0, cy + b * .9, -.4), (cx + a * .8, cy + b * .7, 3.4), .13, LOGC, 7) for a in (-1, 1) for b in (-1, 1)]; [cyl(M, cx + a * .85, cy + b * .75, 2.2, 2.7, .17, '#a4a9ab', 7) for a in (-1, 1) for b in (-1, 1)]; bx(M, cx - 1.4, cx + 1.4, cy - 1.2, cy + 1.2, 3.4, 3.55, LOGD); [logs(M, (cx - 1, cy + s * .85), (cx + 1, cy + s * .85), 3.55, 4.9, .12, LOGC, lod, .2) for s in (-1, 1)]; [logs(M, (cx + s * 1, cy - .85), (cx + s * 1, cy + .85), 3.6, 4.95, .12, LOGC, lod, .2) for s in (-1, 1)]; bx(M, cx - 1, cx + 1, cy - .85, cy + .85, 3.55, 4.9, LOGD)
    q = [(a + cx, b + cy) for a, b in ((-1.5, -1.3), (1.5, -1.3), (1.5, 1.3), (-1.5, 1.3))]; pitched(M, cx - 1.1, cx + 1.1, cy - 1.0, cy + 1.0, 4.95, .8, .35, '#6a7a4a', lod, LOGD); [bar(M, (cx + 1.4 + .3 * s, cy + 2.6, 0), (cx + .3 + .3 * s, cy + 1.3, 3.5), .05, LOGC, 4) for s in (-1, 1)]; return M
def woodpile(lod): M = new('woodpile', lod); R = random.Random(4); n, k = L2(lod, (12, 6), (5, 3)); [(lambda a, b, r, c: (bar(M, a, b, r, c, 6), ends(M, a, b, r, dim('#c8a478', R.uniform(.85, 1.05)))))((-1.8 + 3.6 * (i + .5 * (j % 2)) / n, -.5, .15 + j * 1.3 / k), (-1.8 + 3.6 * (i + .5 * (j % 2)) / n, .5, .15 + j * 1.3 / k), 1.8 / n * R.uniform(.9, 1), dim(R.choice((LOGC, '#a8845c', LOGD)), R.uniform(.9, 1.1))) for i in range(n) for j in range(k)]; [bar(M, (x, 0, -.2), (x, 0, 1.7), .08, LOGD, 5) for x in (-2.0, 1.95)]; return M
def parksign(lod): M = new('parksign', lod); [(bx(M, x - .16, x + .16, -.16, .16, -.4, 2.3, PBR), bx(M, x - .2, x + .2, -.2, .2, 2.3, 2.38, dim(PBR, .8))) for x in (-1.75, 1.75)]; [bx(M, -1.6, 1.6, -.07, .07, .75 + .42 * i, 1.155 + .42 * i, dim(PBR, 1.08 + .1 * (i % 2))) for i in range(3)]; [bx(M, -1.2, 1.1 - .5 * i, .07, .12, 1.62 - .38 * i, 1.76 - .38 * i, '#efe6cc') for i in range(2)]; stones(M, -2.1, 2.1, .4, -.3, .4, 6, ('#8a827a', '#97897a', '#7a706a', '#a59a8c'), .5, .3, lod); bx(M, -2.1, 2.1, -.4, .4, -.3, .42, '#8a8078'); return M
def wayside(lod): M = new('wayside', lod); [bx(M, x - .06, x + .06, -.05, .05, -.3, .85, PBR) for x in (-.6, .6)]; two(M, [(-.85, .28, .78), (.85, .28, .78), (.85, -.3, 1.12), (-.85, -.3, 1.12)], '#e6e0cc', .5); two(M, [(-.78, .23, .82), (.1, .23, .82), (.1, -.24, 1.095), (-.78, -.24, 1.095)], '#5f7f94', .5); return M
def milepost(lod): M = new('milepost', lod); bx(M, -.09, .09, -.09, .09, -.4, 1.15, PBR); M.face([(-.09, .09, 1.15), (-.09, -.09, 1.3), (.09, -.09, 1.3), (.09, .09, 1.15)][::-1], dim(PBR, 1.2)); [M.face([(s * .09, .09, 1.15), (s * .09, -.09, 1.3), (s * .09, -.09, 1.15)][::s], PBR) for s in (-1, 1)]; bx(M, -.06, .06, .09, .13, .8, 1.02, '#efe6cc'); return M
def picnic(lod): M = new('picnic', lod); bx(M, -1.2, 1.2, -.42, .42, .72, .8, LOGC); [bx(M, -1.2, 1.2, *sorted((s * .62, s * .95)), .42, .5, LOGC) for s in (-1, 1)]; [(bx(M, x - .05, x + .05, -.9, .9, .34, .42, LOGD), [bar(M, (x, s * .75, 0), (x, s * .3, .72), .06, LOGD, 4) for s in (-1, 1)]) for x in (-.8, .8)]; return M
def bearbox(lod): M = new('bearbox', lod); bx(M, -.9, .9, -.45, .45, .25, 1.35, '#6a5a44'); [bx(M, x - .42, x + .42, .45, .48, .33, 1.27, '#7a6a52') for x in (-.45, .45)]; [bx(M, x - .05, x + .05, .48, .53, .75, .9, '#2a2c2e') for x in (-.12, .12)]; [bx(M, x - .08, x + .08, y - .08, y + .08, -.2, .25, '#3a3834') for x in (-.75, .75) for y in (-.35, .35)]; return M
POLY = [(2.5, '#a4603c'), (5, '#c89a5c'), (7, '#7e5f66'), (9.5, '#dcc7a0'), (12, '#b0683e'), (15, '#8a6e70'), (40, '#cfa468')]
def tor(M, x, y, h, r, sd, lod, shift=0): R = random.Random(sd); rock(M, x, y, [(-2.5, r * 1.35), (h * .12, r * 1.18), (h * .4, r * .95), (h * .7, r * .66), (h * .9, r * .36), (h, r * .10)], [(a * h / 13, POLY[(i + shift) % len(POLY)][1]) for i, (a, _) in enumerate(POLY)], sd, L2(lod, 16, 8), L2(lod, 3, 1), .15, R.uniform(.65, .95), R.uniform(0, 6), (R.uniform(-.06, .06), R.uniform(-.06, .06)), .06, 6, .2, ragged=.3, sides=6)
def tors(lod): M = new('tors', lod); [tor(M, x, y, h, r, 60 + i, lod, i) for i, (x, y, h, r) in enumerate(((0, 0, 15, 5.2), (-8, 1.5, 9.5, 4.2), (8.5, 1, 11, 4.4), (-15, 3, 6, 3.6), (15.5, 2.5, 7, 3.4), (2.5, 6, 5.5, 3.2)))]; boulders(M, [(-5, 8, 1.3), (7, 8, 1.6), (12, 7, 1.0), (-11, 7, .9)], ('#a4603c', '#c89a5c', '#8a6e70'), 3, lod); return M
def spires(lod): M = new('spires', lod); [tor(M, x, y, h, r, 80 + i, lod, i + 3) for i, (x, y, h, r) in enumerate(((0, 0, 11, 2.3), (-4, 1, 7.5, 1.9), (3.8, .5, 8.5, 2.0), (7.4, 1.6, 5, 1.7), (-7.4, 2, 4.4, 1.8)))]; boulders(M, [(-2, 4, .8), (4, 4.6, 1.0)], ('#c89a5c', '#a4603c'), 5, lod); return M
def rockfall(lod): M = new('rockfall', lod); boulders(M, [(0, 0, 1.0), (1.8, .6, .6), (-1.6, .5, .7), (.7, 1.5, .4), (-.6, 1.6, .3), (2.7, -.3, .45), (-2.6, -.2, .4)], ('#a4603c', '#c89a5c', '#8a6e70', '#dcc7a0', '#9a5a3c'), 14, lod); return M
ERR = ('#8a8680', '#9a958c', '#7c7872', '#a09684')
def erratic(lod): M = new('erratic', lod); rock(M, 0, 0, [(-.6, 1.7), (.4, 1.95), (1.4, 1.7), (2.2, 1.0), (2.5, .4)], [(1.4, ERR[0]), (9, ERR[1])], 31, L2(lod, 14, 8), 2, .13, .82, joints=4); boulders(M, [(2.5, .8, .5), (-2.3, .9, .4)], ERR, 5, lod); return M
def erraticb(lod): M = new('erraticb', lod); boulders(M, [(0, 0, 1.05), (1.6, .3, .7), (-1.3, .6, .5), (.5, 1.3, .35)], ERR, 9, lod); return M
def ends(M, a, b, r, c, n=6):
    """the two cut ends of a log"""
    d = [(b[i] - a[i]) / max(.01, math.dist(a, b)) for i in range(3)]; u = (-d[1], d[0], 0) if abs(d[2]) < .95 else (1, 0, 0); l = math.hypot(*u); u = [v / l for v in u]; v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    for p, s in ((a, -1), (b, 1)): P = [tuple(p[i] + r * 1.02 * (math.cos(tau * k / n) * u[i] + math.sin(tau * k / n) * v[i]) + s * d[i] * .012 for i in range(3)) for k in range(n)]; M.face(P[::s], c)
def bough(M, a, b, r, c, lod): bar(M, a, b, r, c, L2(lod, 7, 5)); r > .06 and ends(M, a, b, r, dim(c, 1.15), L2(lod, 7, 5))
def drift(lod):
    M = new('drift', lod); R = random.Random(6); G = ('#b4aca0', '#a39a8c', '#8f8678', '#c0b8aa')
    for i in range(9): x, y, a, L = R.uniform(-2.6, 2.6), R.uniform(-1, 1), R.uniform(-.5, .5) + (1.2 if i % 4 == 0 else 0), R.uniform(2.2, 5.2); z = .12 + .16 * (i % 3); bough(M, (x - L / 2 * math.cos(a), y - L / 2 * math.sin(a), z), (x + L / 2 * math.cos(a), y + L / 2 * math.sin(a), z + R.uniform(-.1, .5)), R.uniform(.07, .19), R.choice(G), lod)
    [bough(M, (2.6, .2, .4), (3.3 + .4 * math.cos(t), .2 + .7 * math.sin(t), .5 + .6 * math.cos(t * 1.7)), .06, G[1], lod) for t in (0, 1.2, 2.4, 3.6, 4.8)]; boulders(M, [(-2.8, .9, .3), (1.2, 1.4, .25)], ERR, 3, lod); return M
def log(lod): M = new('log', lod); bough(M, (-3.4, 0, .22), (3.2, .3, .28), .23, '#9a9082', lod); [bough(M, (x, .1, .3), (x + .5 * s, .5 * s, .9 + .2 * s), .05, '#8a8072', lod) for x, s in ((-1.6, 1), (.2, -1), (1.7, 1))]; [bough(M, (-3.4, 0, .25), (-3.9 - .2 * math.cos(t), .7 * math.sin(t), .3 + .6 * math.cos(t)), .07, '#7a7064', lod) for t in (0, 1.1, 2.2, 4.1, 5.2)]; return M
def burl(lod): M = new('burl', lod); cyl(M, 0, 0, -.2, 1.7, .22, '#8a7a68', L2(lod, 9, 6)); dome(M, .1, .05, .55, [(.22, 0), (.44, .15), (.48, .35), (.38, .55), (.2, .68)], '#7a6450', L2(lod, 10, 6)); bough(M, (0, 0, 1.6), (.3, .1, 2.9), .13, '#8a7a68', lod); [bough(M, (.1, 0, z), (.1 + .8 * math.cos(a), .8 * math.sin(a), z + .25), .035, '#8a7a68', lod) for a, z in ((.4, 1.5), (2.4, 1.9), (4.2, 1.7), (5.4, 2.3))]; return M
def antlers(lod):
    """a shed pair of caribou antlers and a skull on a low stone"""
    M = new('antlers', lod); C = '#c8b89c'; boulders(M, [(0, 0, .5)], ERR, 8, lod); bx(M, -.09, .09, .1, .45, .42, .58, '#e6dcc8')
    for s in (-1, 1):
        P = [(s * .06, .1, .58), (s * .38, -.15, .85), (s * .62, -.32, 1.25), (s * .6, -.2, 1.7), (s * .4, .02, 2.0)]; [bough(M, a, b, r, C, lod) for a, b, r in zip(P, P[1:], (.04, .036, .03, .024))]; [bough(M, a, b, .02, C, lod) for a, b in ((P[1], (s * .3, .25, .95)), (P[0], (s * .1, .42, .78)), (P[2], (s * .85, -.5, 1.4)), (P[3], (s * .82, -.12, 1.95)), (P[4], (s * .5, .16, 2.25)), (P[4], (s * .22, .05, 2.2)))]
    return M
def dcairn(lod): return ccairn(lod, 'cairn', ERR)


KITS = {'emirates': ('ae', dict(deckpark=deckpark, sail=sailstand, kiosk=kiosk, kioskb=kioskb, zipline=zipline, shade=shade, gabion=gabion, retain=retain, rockfence=rockfence, suv=suv, suvb=suvb, pickup=pickup, lamp=lamp, bench=bench, bin=bin_, km=km, arrow=arrow, sign=sign, tank=tank, trough=trough, tent=tent, falaj=falaj, wadiwall=wadiwall, goatpen=goatpen, boulder=bboulder, boulderb=bboulderb, slabs=slabs, cairn=ccairn)),
        'denali': ('dn', dict(truss=truss, trussend=trussend, girder=girder, plank=plank, bus=bus, rangertruck=rangertruck, shelter=shelter, toilets=toilets, cabin=cabin, woodpile=woodpile, parksign=parksign, wayside=wayside, milepost=milepost, picnic=picnic, bearbox=bearbox, tors=tors, spires=spires, rockfall=rockfall, erratic=erratic, erraticb=erraticb, drift=drift, log=log, burl=burl, antlers=antlers, cairn=dcairn))}


def main():
    for kit, (pre, fns) in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        K.export_lods(f'models/nextregions/{kit}.json', {f'{pre}_{n}': tuple([f(l).obj()] for l in (0, 2)) for n, f in fns.items()}, scale=50, note=f'New regions 2 ({kit}) — tools/blender/nextregions/nextregions_w2c.py')


if __name__ == '__main__': main()

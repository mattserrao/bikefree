"""The next regions' landmarks, third batch. [new regions, 22 Dec 2026] → models/nextregions/{brasil,britain,london}.json
Same helpers, axes and rules as nextregions.py beside it: +Y is the front, a piece along the road runs along x; lettering is left blank; from general knowledge, not a survey.
The statue on Corcovado is left out on purpose (a sculptor's work still in copyright): the peak carries its terraces and lookout only. The City's glass towers are made up.

  brasil    bz_acucar (Sugarloaf with the lower hill beside it), bz_irmaos (the two brothers), bz_corcovado: place these three with scale 10; bz_calcadao (12 m of the wave pavement), bz_bondinho (the cable car on 60 m of its cable), bz_quiosque, bz_guardasol (three
            parasols), bz_posto (a lifeguard post), bz_rede (a volleyball court), bz_vista (the Chinese pavilion), bz_mureta (8 m of the serra's road wall), bz_poste (its lamp), bz_mirante (the lookout's deck), bz_paredao (50 m of wet cliff), bz_placa (a green sign, blank), bz_onibus, bz_caminhao
  britain   gb_buttertubs (the limestone shafts), gb_trig (a trig pillar), gb_finger (a fingerpost, blank), gb_grid (a cattle grid, the road runs over), gb_phone (a red telephone box), gb_postbox, gb_packhorse (a packhorse bridge), gb_fort (the Roman fort's walls, 116 m square), gb_fold (a sheepfold),
            gb_snowpole, gb_passing (a passing-place pole), gb_kerb (6 m of old stones along a drop), gb_buttress (70 m of terraced red sandstone), gb_toposcope, gb_boat, gb_stile
  london    ld_clock (the clock tower), ld_parliament (180 m of river front), ld_towerbridge (240 m along x), ld_palace (the palace front, 108 m), ld_memorial (before it), ld_admiralty (the arch on the Mall: the road runs through), ld_nelson, ld_stpauls, ld_whitetower (with a stretch of outer wall), ld_monument,
            ld_needle, ld_wheel (a big wheel), ld_city1 … 4 (made-up glass towers for the far City), ld_redbus, ld_blackcab, ld_lamp, ld_flag (a flag of the Mall), ld_sentry

    python3 tools/blender/nextregions/nextregions3.py [kit]
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nextregions import *
from nextregions import K, tau, new, mix, dim, rock, boulders, wall, parasol, archwall, courses
from nextregions2 import cyl_x, columns, L2, fern


def smoothhill(M, x, y, prof, sd, lod, sq=1., turn=0., green=.3, cols=('#7e7f7a', '#62645f', '#96968e'), n=None, amp=.07):
    """a bald granite dome: a smooth skin, dark water streaks down it, forest round the foot and on ledges"""
    R = random.Random(sd); n = n or L2(lod, 40, 20); sub = L2(lod, 4, 2); ph = [R.uniform(0, tau) for _ in range(8)]; Z = []; H = prof[-1][0]
    for (h0, r0), (h1, r1) in zip(prof, prof[1:]): Z += [(h0 + (h1 - h0) * i / sub, r0 + (r1 - r0) * (i / sub)) for i in range(sub)]
    Z.append(prof[-1]); P = [[(x + (c := r * (1 + amp * (math.sin(2 * a + ph[0] + h / H) + .6 * math.sin(3 * a + ph[1] - h / H * 2) + .35 * math.sin(5 * a + ph[2])))) * math.cos(a + turn), y + c * math.sin(a + turn) * sq, h) for a in [tau * k / n for k in range(n)]] for h, r in Z]
    for j in range(len(P) - 1):
        for k in range(n):
            q = (k + 1) % n; a = tau * k / n; t = Z[j][0] / H; st = .5 + .5 * math.sin(a * 11 + ph[3] + .8 * math.sin(t * 6 + ph[4])); slope = abs(Z[j + 1][1] - Z[j][1]) / max(.01, Z[j + 1][0] - Z[j][0]); c = mix(cols[0], cols[1], st * .8); c = mix(c, cols[2], .35 * (.5 + .5 * math.sin(a * 4 + ph[5])))
            g = max(0, min(1, (green - t + .10 * math.sin(a * 3 + ph[6]) + .05 * math.sin(a * 9 + ph[7])) * 9 + (slope - 1.5) * .8)); c = mix(c, mix('#3f5a2a', '#567038', .5 + .5 * math.sin(a * 13 + t * 21)), g); c = dim(c, R.uniform(.96, 1.04)); M.face([P[j][k], P[j][q], P[j + 1][q]], c); M.face([P[j][k], P[j + 1][q], P[j + 1][k]], dim(c, R.uniform(.98, 1.02)))
    t = P[-1]; M.face(t, mix(cols[0], '#567038', .4))

# ------------------------------------------------------------------ Brazil (the three peaks at a tenth of their size)
def acucar(lod):
    M = new('acucar', lod); smoothhill(M, 0, 0, [(-3, 24), (2, 20.5), (8, 17.6), (16, 15.8), (24, 13.8), (31, 10.6), (36, 6.6), (38.6, 3.4), (39.6, 1.2)], 3, lod, .72, .3, .16); smoothhill(M, 44, -4, [(-3, 24), (3, 19), (9, 15.5), (15, 12.6), (19, 9), (21.4, 5), (22, 2)], 5, lod, .8, 1, .42)
    bx(M, -1.0, .9, -.6, .6, 39.2, 40.1, '#d8d4c8'); bx(M, 42.6, 45, -4.8, -3.4, 21.6, 22.6, '#d8d4c8'); bar(M, (43, -4, 22.6), (.8, 0, 39.9), .05, IRON, 3); return M
def irmaos(lod): M = new('irmaos', lod); smoothhill(M, 0, 0, [(-4, 34), (6, 28), (18, 21), (30, 15.5), (42, 10), (50, 5), (53.3, 1.5)], 7, lod, .7, .4, .34); smoothhill(M, 33, 6, [(-4, 28), (5, 21), (14, 16), (24, 11), (32, 6), (36, 2)], 8, lod, .75, 0, .45); return M
def corcovado(lod): M = new('corcovado', lod); smoothhill(M, 0, 0, [(-4, 62), (10, 48), (26, 34), (42, 22), (54, 14), (63, 7.5), (69, 3.2), (70.6, 1.6)], 9, lod, .62, .5, .66); cyl(M, 0, 0, 70.0, 70.9, 1.9, '#d8d2c4', 12); bx(M, -.5, .5, -1.9, -1.2, 69.2, 70.4, '#d8d2c4'); [bar(M, (1.85 * math.cos(a), 1.85 * math.sin(a), 70.9), (1.85 * math.cos(a + .4), 1.85 * math.sin(a + .4), 71.0), .03, '#e8e4da', 3) for a in [tau * i / 15 for i in range(15)]]; return M
def calcadao(lod):
    M = new('calcadao', lod); W, D = 6, 2.1; M.quad((-W, -D, .04), (W, -D, .04), (W, D, .04), (-W, D, .04), '#e8e6de'); n = L2(lod, 40, 16); f = lambda x, k: -D + .35 + .7 * k + .3 * math.sin(x / 12 * tau * 4)      # the old Lisbon wave, black in white
    for k in range(6):
        for i in range(n):
            a, b = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n; w = .19; p = [(a, f(a, k) - w * (1 + .5 * math.cos(a / 12 * tau * 4))), (b, f(b, k) - w * (1 + .5 * math.cos(b / 12 * tau * 4))), (b, f(b, k) + w), (a, f(a, k) + w)]; M.face([(x, max(-D, min(D, y)), .08) for x, y in p], '#2a2b2d')
    bx(M, -W, W, D, D + .15, -.3, .1, '#b8b4aa'); bx(M, -W, W, -D - .15, -D, -.3, .1, '#b8b4aa'); return M
def bondinho(lod):
    M = new('bondinho', lod); [bar(M, (-30, y, 13.5), (30, y, 19.5), .05, IRON, 4) for y in (-.5, .5)]; z = 16.5; bx(M, -.9, .9, -.6, .6, z - .2, z + .25, '#5a6064'); [bar(M, (s * .6, 0, z), (s * .5, 0, z - 2.0), .07, '#5a6064', 5) for s in (-1, 1)]; n = seg(lod, 16, 10, 7); prof = [(1.2, -5.0), (1.75, -4.5), (1.95, -3.7), (1.9, -2.6), (1.45, -2.05), (0, -1.95)]
    for (r0, z0), (r1, z1), c in zip(prof, prof[1:], ('#e8e8e4', '#e8e8e4', GLASS, '#e8e8e4', '#d0d2d2')): [M.face([(1.5 * r * math.cos(t), r * math.sin(t), z + q) for r, q, t in ((r0, z0, a), (r0, z0, b), (r1, z1, b), (r1, z1, a))][:4 if r1 else 3], c) for a, b in [(tau * k / n, tau * (k + 1) / n) for k in range(n)]]
    M.face([(1.5 * 1.2 * math.cos(-tau * k / n), 1.2 * math.sin(-tau * k / n), z - 5) for k in range(n)], '#8a9094'); return M
def quiosque(lod):
    M = new('quiosque', lod); n = 8; cyl(M, 0, 0, -.3, .15, 4.4, '#c8b89a', n); cyl(M, 0, 0, .15, 1.15, 2.2, '#e8e4da', n); cyl(M, 0, 0, 1.15, 1.25, 2.6, '#8a6a48', n); cyl(M, 0, 0, 1.25, 2.6, 1.6, '#3a4a50', n); [bar(M, (2.4 * math.cos(tau * k / n), 2.4 * math.sin(tau * k / n), .15), (2.4 * math.cos(tau * k / n), 2.4 * math.sin(tau * k / n), 2.7), .06, WHITE, 5) for k in range(n)]; cyl(M, 0, 0, 2.6, 2.8, 3.6, WHITE, n); cyl(M, 0, 0, 2.8, 3.7, 3.5, '#d9622f', n, .4)
    [parasol(M, 5.6 * math.cos(a), 5.6 * math.sin(a), 1.2, 2.3, ('#e0b020', WHITE), lod) for a in (.6, 2.2, 3.9, 5.4)]; [(cyl(M, 5.6 * math.cos(a), 5.6 * math.sin(a), 0, .7, .05, '#8a8e90', 5), cyl(M, 5.6 * math.cos(a), 5.6 * math.sin(a), .68, .73, .45, WHITE, 8)) for a in (.6, 2.2, 3.9, 5.4)]; [dome(M, 1.9 * math.cos(a), 1.9 * math.sin(a), 1.25, [(.13, 0), (.16, .14), (0, .3)], '#5f8a3a', 6) for a in (.2, .5, .8, 1.1)]; return M
def chair(M, x, y, c, a=0.):
    q = lambda u, v, z: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z)
    for P in ([q(-.27, -.25, .22), q(.27, -.25, .22), q(.27, .3, .3), q(-.27, .3, .3)], [q(-.27, -.25, .22), q(-.27, -.6, .85), q(.27, -.6, .85), q(.27, -.25, .22)]): M.face(P, c); M.face(P[::-1], c)
    [bar(M, q(s * .27, .28, .3), q(s * .27, -.3, 0), .015, '#c8ccce', 3) for s in (-1, 1)]; [bar(M, q(s * .27, -.35, .4), q(s * .27, .25, 0), .015, '#c8ccce', 3) for s in (-1, 1)]
def guardasol(lod): M = new('guardasol', lod); [(parasol(M, x, y, 1.15, 2.1, c, lod), chair(M, x - .9, y + .6, c[0], .3), chair(M, x + .8, y + .7, c[0], -.2)) for x, y, c in ((-3.4, 0, ('#c0392b', WHITE)), (0, .8, ('#e0b020', '#2f6aa8')), (3.4, -.3, ('#2f6aa8', WHITE)))]; return M
def posto(lod):
    M = new('posto', lod); bx(M, -1.6, 1.6, -1.6, 1.6, -.3, 3.4, '#e8e4da'); bx(M, -2.1, 2.1, -2.1, 2.1, 3.4, 3.7, '#d9622f'); bx(M, -1.5, 1.5, -1.5, 1.5, 3.7, 6.0, GLASS); [bx(M, s * 1.5 - .1, s * 1.5 + .1, t * 1.5 - .1, t * 1.5 + .1, 3.7, 6.0, '#e8e4da') for s in (-1, 1) for t in (-1, 1)]; bx(M, -2.3, 2.3, -2.3, 2.3, 6.0, 6.4, '#e8e4da'); [bar(M, (a, b, z), (c, d, z), .035, WHITE, 4) for z in (4.1, 4.6) for a, b, c, d in ((-2, -2, 2, -2), (2, -2, 2, 2), (2, 2, -2, 2), (-2, 2, -2, -2))]; bx(M, -.5, .5, 1.6, 1.64, 0, 2.1, '#2f5a7a'); bx(M, -1.2, 1.2, 1.6, 1.63, 2.5, 3.1, '#d9622f'); bar(M, (0, 0, 6.4), (0, 0, 9), .04, WHITE, 5); return M
def rede(lod):
    M = new('rede', lod); [bar(M, (s * 4.6, 0, -.3), (s * 4.6, 0, 2.6), .06, '#2f6aa8', 6) for s in (-1, 1)]; [bar(M, (-4.6, 0, z), (4.6, 0, z), .025, WHITE, 4) for z in (1.55, 2.45)]; N = L2(lod, 24, 0); [bar(M, (-4.6 + 9.2 * i / N, 0, 1.55), (-4.6 + 9.2 * i / N, 0, 2.45), .006, '#2a2c2e', 3) for i in range(1, N)] if N else None; N and [bar(M, (-4.6, 0, z), (4.6, 0, z), .006, '#2a2c2e', 3) for z in (1.75, 1.95, 2.15, 2.3)]; [bar(M, (*a, .02), (*b, .02), .03, '#2f6aa8', 3) for a, b in (((-4, -8), (4, -8)), ((4, -8), (4, 8)), ((4, 8), (-4, 8)), ((-4, 8), (-4, -8)))]; dome(M, 1.4, 2.6, .02, [(.07, 0), (.11, .1), (.07, .2), (0, .22)], '#e8c83a', 7); return M
def upturned(M, W, D, z, rise, over, lift, col, lod, top=.3):
    """a hipped roof with its corners swept up (Chinese way), about the origin"""
    N, KK = L2(lod, (8, 5), (4, 2)); hx, hy = W / 2 + over, D / 2 + over
    def P(s, u, t): c = [(u * hx, hy), (hx, -u * hy), (-u * hx, -hy), (-hx, u * hy)][s]; k = 1 - (1 - top) * t; return (c[0] * k, c[1] * k, z + rise * t ** 1.5 + lift * abs(u) ** 3 * (1 - t) ** 2)
    for s in range(4):
        for i in range(N):
            a, b = -1 + 2 * i / N, -1 + 2 * (i + 1) / N
            for j in range(KK): M.quad(P(s, b, j / KK), P(s, a, j / KK), P(s, a, (j + 1) / KK), P(s, b, (j + 1) / KK), dim(col, .92 + .12 * (i % 2)))
            q = lambda u, t: (lambda p: (p[0], p[1], p[2] - .14))(P(s, u, t)); M.quad(P(s, a, 0), P(s, b, 0), q(b, 0), q(a, 0), dim(col, .6)); M.quad(q(a, 0), q(b, 0), q(b, .5), q(a, .5), dim(col, .5))
        [bar(M, P(s, 1, j / KK), P(s, 1, (j + 1) / KK), .07, dim(col, 1.15), 4) for j in range(KK)]
    e = hx * top, hy * top; M.face([(-e[0], -e[1], z + rise), (e[0], -e[1], z + rise), (e[0], e[1], z + rise), (-e[0], e[1], z + rise)], col)
def vista(lod):
    """a pavilion of masonry shaped as bamboo: two swept roofs, open all round, on its stone terrace"""
    M = new('vista', lod); B_, R_ = '#d8c48a', '#6f8a6a'; bx(M, -9, 9, -7, 7, -3, .1, '#b8ae9a'); bx(M, -5, 5, -4, 4, .1, .5, '#c8bea8'); C = [(-4, -3), (-1.4, -3), (1.4, -3), (4, -3), (4, 3), (1.4, 3), (-1.4, 3), (-4, 3)]; [([bar(M, (x + a, y + b, .5), (x + a, y + b, 4.2), .11, B_, L2(lod, 6, 4)) for a, b in ((-.1, 0), (.1, 0), (0, .12))], lod < 2 and [cyl(M, x, y, z, z + .07, .26, dim(B_, .85), 7) for z in (1.3, 2.1, 2.9, 3.7)]) for x, y in C]
    [bar(M, (*a, z), (*b, z), .09, B_, 5) for z in (3.7, 4.2) for a, b in zip(C, C[1:] + C[:1])]; [bar(M, (*a, z), (*b, z), .06, B_, 4) for z in (.95, 1.3) for a, b in zip(C, C[1:] + C[:1]) if not (a[1] == 3 == b[1] and abs(a[0]) < 2 and abs(b[0]) < 2)]; upturned(M, 8, 6, 4.2, 1.5, 1.4, .8, R_, lod, .42); bx(M, -2, 2, -1.5, 1.5, 5.6, 6.7, B_); upturned(M, 4, 3, 6.7, 1.7, .9, .6, R_, lod, .05); dome(M, 0, 0, 8.3, [(.12, 0), (.24, .25), (.1, .55), (.16, .75), (0, 1.2)], B_, 7)
    [wall(M, *a, .1, .85, ('#b8ae9a', '#c4baa6', '#a89e8a'), 3, *L2(lod, (.8, 2), (4, 1))) for a in ((-9, 9, -7, -6.6), (-9, -8.6, -6.6, 7), (8.6, 9, -6.6, 7))]; return M
def mureta(lod):
    M = new('mureta', lod); P = [(-.3, -.5), (-.3, .12), (-.12, .35), (-.09, .85), (.09, .85), (.12, .35), (.3, .12), (.3, -.5)]; n = L2(lod, 4, 1)
    for i in range(n):
        a, b = -4 + 8 * i / n, -4 + 8 * (i + 1) / n; [M.quad((b, *p), (a, *p), (a, *q), (b, *q), dim(CONC, 1.04 if i % 2 else .97)) for p, q in zip(P, P[1:])]
    [M.face([(s * 4, *p) for p in (P if s < 0 else P[::-1])], CONC) for s in (-1, 1)]; [bx(M, x - .35, x + .35, .1, .115, .5, .68, '#e0b020') for x in (-3, -1, 1, 3)]; return M
def poste(lod): M = new('poste', lod); cyl(M, 0, 0, -.4, .25, .3, CONC, 7); bar(M, (0, 0, .2), (0, 0, 7.6), .08, '#a8acae', 7); bar(M, (0, 0, 7.5), (0, 1.6, 8.1), .05, '#a8acae', 5); bx(M, -.16, .16, 1.4, 2.2, 8.02, 8.16, '#8a8e90'); bx(M, -.12, .12, 1.45, 2.15, 7.99, 8.02, '#fff2c8'); return M
def mirante(lod):
    M = new('mirante', lod); bx(M, -12, 12, -5, 7, -4, .1, '#b0a898'); [bx(M, x - .12, x + .12, -5.3, -5.06, -1.5, 1.15, '#8a9094') for x in range(-12, 13, 3)]; [bar(M, (-12, -5.15, z), (12, -5.15, z), .04, '#a8b0b4', 5) for z in (.45, .8, 1.15)]; [[bx(M, x - .16, x + .16, y - .16, y + .16, .1, 3.0, WOOD_D) for x in (-9, -5, -1)] for y in (0, 4)]; [bx(M, -9.6, -.4, y - .1, y + .1, 3.0, 3.22, WOOD_D) for y in (0, 4)]; [bx(M, x - .07, x + .07, -.7, 4.7, 3.22, 3.4, WOOD) for x in [-9.4 + .9 * i for i in range(L2(lod, 11, 5))]]
    [bx(M, x - 1.1, x + 1.1, 1.7, 2.3, .1, .55, WOOD) for x in (-7, -3)]; bx(M, 4, 10, 2, 6, .1, 3.2, '#8a7f72'); bx(M, 3.6, 10.4, 1.6, 6.4, 3.2, 3.45, OFF); bx(M, 5, 9, 1.94, 2, 1, 2.6, GLASS); [cyl(M, x, -3.6, .1, 1.3, .06, IRON, 6) or bar(M, (x, -3.6, 1.35), (x, -4.0, 1.5), .11, '#5a6a72', 7) for x in (2, 8)]; return M
def paredao(lod):
    M = new('paredao', lod); R = random.Random(4); nx, nz = L2(lod, (40, 22), (16, 9)); X, H = 27, 34; ph = [R.uniform(0, 6) for _ in range(6)]; P = []
    for j in range(nz + 1):
        z = -3 + (H + 3) * j / nz; row = []
        for i in range(nx + 1): x = -X + 2 * X * i / nx; e = abs(x) / X; f = (z / 5.5 + .5 * math.sin(x * .12 + ph[0])) % 1; row.append((x, 4.5 - 6.5 * max(0, z) / H - 9 * e ** 4 + 1.4 * math.sin(x * .3 + ph[1]) + .8 * math.sin(x * .8 + z * .2 + ph[2]) - 1.1 * f + R.uniform(-.2, .2), z * (1 - .25 * e ** 3) + (1.6 * math.sin(x * .25 + ph[3]) if j == nz else 0)))
        P.append(row)
    for j in range(nz):
        for i in range(nx):
            a, b, c, d = P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]; wet = math.exp(-((a[0] - 5 - math.sin(a[2] * .2)) / 1.5) ** 2); g = max(0, min(1, .5 + .5 * math.sin(a[0] * .5 + ph[4]) * math.cos(a[2] * .33 + ph[5]) + .5 * a[2] / H - .45)) ; k = mix(mix('#50534e', '#6e716a', .5 + .5 * math.sin(a[2] * 1.1 + a[0] * .15 + ph[3])), '#46622e', g * .9); k = mix(k, '#c8d4d8', wet * .8); M.face([a, c, b], k); M.face([a, d, c], dim(k, R.uniform(.96, 1.04)))
    bk = [(p[0], p[1] - 14, p[2] + 1) for p in P[-1]]; [M.quad(P[-1][i], bk[i], bk[i + 1], P[-1][i + 1], '#4f6a34') for i in range(nx)]; [fern(M, R.uniform(-22, 22), 5 + R.uniform(0, 1.5), 0, R.uniform(.9, 1.6), lod, R) for _ in range(L2(lod, 14, 6))]; return M
def placa(lod): M = new('placa', lod); [bar(M, (x, 0, -.3), (x, 0, 3.0), .06, '#a8acae', 6) for x in (-1.1, 1.1)]; bx(M, -1.7, 1.7, .05, .1, 1.7, 3.0, '#1f6a5a'); bx(M, -1.62, 1.62, .1, .14, 1.78, 2.92, '#e8e8e4'); bx(M, -1.56, 1.56, .14, .18, 1.84, 2.86, '#1f6a5a'); [bx(M, -1.2, 1.0 - .6 * i, .18, .22, 2.5 - .4 * i, 2.62 - .4 * i, '#e8e8e4') for i in range(2)]; return M
def busbody(M, L, W, H, z0, c0, c1, lod, decks=1, door='r'):
    """a plain bus: body, a stripe, windows deck by deck, front along +Y"""
    a, b = -L / 2, L / 2; w = W / 2; bx(M, -w, w, a, b, z0, H, c0); bx(M, -w - .02, w + .02, a - .02, b + .02, z0 + .12, z0 + .5, c1); h = (H - z0) / decks
    for d in range(decks):
        z = z0 + h * d + (.95 if d == 0 else .75); q = z + h * .40; N = L2(lod, 7, 1); [bx(M, *sorted((s * w, s * (w + .04))), a + .35 + (L - 1.0) * i / N + .06, a + .35 + (L - 1.0) * (i + 1) / N - .06, z, q, GLASS) for s in (-1, 1) for i in range(N)]; bx(M, -w + .12, w - .12, b, b + .04, z - (.15 if d == 0 else 0), q + .1, GLASS); bx(M, -w + .3, w - .3, a - .04, a, z, q, GLASS)
    [cyl_x(M, s * (w - .1), y, .48, .48, .28, '#1e1f21', seg(lod, 14, 9, 6)) for s in (-1, 1) for y in (a + 2.2, b - 2.3)]; [bx(M, s * (w - .3) - .16, s * (w - .3) + .16, b, b + .03, z0 + .25, z0 + .45, '#f2efe0') for s in (-1, 1)]; [bx(M, s * (w - .2) - .08, s * (w - .2) + .08, a - .03, a, z0 + .4, z0 + .8, '#a82a22') for s in (-1, 1)]
def onibus(lod): M = new('onibus', lod); busbody(M, 11.2, 2.5, 3.1, .35, '#e8e8e4', '#2f6aa8', lod); bx(M, -.9, .9, -1.5, 1.5, 3.1, 3.3, '#c8ccce'); bx(M, -.9, .9, 5.6, 5.63, 2.7, 3.0, '#22262a'); return M
def caminhao(lod):
    M = new('caminhao', lod); [cyl_x(M, s * .98, y, .5, .5, .3, '#1e1f21', seg(lod, 12, 9, 6)) for s in (-1, 1) for y in (3.0, -1.6, -2.8)]; bx(M, -1.15, 1.15, 2.0, 4.2, .6, 2.9, '#c8942a'); bx(M, -1.0, 1.0, 4.2, 4.22, 1.7, 2.6, GLASS); [bx(M, *sorted((s * 1.15, s * 1.165)), 2.7, 3.9, 1.7, 2.6, GLASS) for s in (-1, 1)]; bx(M, -1.15, 1.15, 4.2, 4.35, .5, .9, '#5a5e60'); bx(M, -1.2, 1.2, -4.2, 1.8, .95, 1.15, '#5a4030'); [bx(M, *sorted((s * 1.15, s * 1.22)), -4.2, 1.8, z, z + .22, WOOD) for s in (-1, 1) for z in (1.2, 1.5, 1.8)]; R = random.Random(2); [bx(M, x - .5, x + .5, y - .45, y + .45, 1.15 + .5 * k, 1.63 + .5 * k, R.choice(('#c8b48a', '#b8a478', '#d0bc92'))) for k in range(3) for x in (-.55, .55) for y in (-3.6, -2.6, -1.6, -.6, .4, 1.3)]; return M

# ------------------------------------------------------------------ Britain
LIME = ('#b8b4a8', '#a8a498', '#c4c0b4', '#989488')
def buttertubs(lod):
    M = new('buttertubs', lod); R = random.Random(6); cx = [(0, 0, 4.2, 3.0), (7.5, 2.0, 2.6, 2.2), (-7, 1.5, 2.8, 2.0)]; n = L2(lod, 26, 12)
    for x, y, rx, ry in cx:
        E = [(x + rx * (1 + .14 * math.sin(k * 1.7 + x) + R.uniform(-.06, .06)) * math.cos(tau * k / n), y + ry * (1 + .14 * math.sin(k * 1.7 + x)) * math.sin(tau * k / n)) for k in range(n)]; up = [R.uniform(.18, .42) for _ in range(n)]
        for k in range(n):      # the lip stands a little proud of the moor; fluted walls, then the dark
            a, b = E[k], E[(k + 1) % n]; o = lambda p, s: (x + (p[0] - x) * s, y + (p[1] - y) * s); f = .93 if k % 2 else 1.0; g = 1.0 if k % 2 else .93; c = R.choice(LIME); M.quad((*o(b, g * .97), up[(k + 1) % n]), (*o(a, f * .97), up[k]), (*o(a, f * .9), .06), (*o(b, g * .9), .06), dim(c, .82)); M.quad((*o(a, 1.28), -.3), (*o(b, 1.28), -.3), (*o(b, g * .97), up[(k + 1) % n]), (*o(a, f * .97), up[k]), mix(c, '#6f8a44', .25 + .4 * R.random()))
        M.face([(*(x + (p[0] - x) * .92, y + (p[1] - y) * .92), .07) for p in E], '#1c211c'); [columns_(M, x + rx * .5 * math.cos(t), y + ry * .4 * math.sin(t), .5, R.uniform(.5, 1.0), R.choice(LIME), R) for t in ((.8, 3.6) if rx > 4 else (2.2,))]; [fern(M, x + rx * .8 * math.cos(t), y + ry * .8 * math.sin(t), .3, .7, lod, R) for t in (.4, 2.5, 4.4)]
    [(bar(M, (a, -5.2, -.3), (a, -5.2, 1.15), .06, '#6a5a48', 5)) for a in range(-12, 13, 3)]; [bar(M, (-12, -5.2, z), (12, -5.2, z), .015, '#9a9e9f', 3) for z in (.4, .7, 1.0)]; return M
def columns_(M, x, y, r, h, c, R): n = 7; P = [(x + r * R.uniform(.7, 1.1) * math.cos(tau * k / n), y + r * R.uniform(.7, 1.1) * math.sin(tau * k / n)) for k in range(n)]; [M.quad((*P[k], .05), (*P[(k + 1) % n], .05), (*P[(k + 1) % n], h), (*P[k], h), dim(c, .8 + .06 * (k % 4))) for k in range(n)]; M.face([(*p, h) for p in P], mix(c, '#6f8a44', .5))
def trig(lod): M = new('trig', lod); q = lambda r, z: [(r, -r, z), (r, r, z), (-r, r, z), (-r, -r, z)]; A, B_ = q(.32, 0), q(.19, 1.22); [M.quad(A[k], A[(k + 1) % 4], B_[(k + 1) % 4], B_[k], '#eceae2') for k in range(4)]; M.face(B_, '#dcd8cc'); bx(M, -.55, .55, -.55, .55, -.4, .03, '#8f8a7e'); boulders(M, [(.9, .5, .3), (-.8, .7, .25), (-.6, -.9, .35), (.7, -.8, .22)], ('#8f8a7e', '#9a968a'), 3, lod); cyl(M, 0, 0, 1.22, 1.25, .06, '#8a7a4a', 6); return M
def finger(lod):
    M = new('finger', lod); [bx(M, -.06, .06, -.06, .06, a, b, c) for a, b, c in ((-.3, .4, '#22262a'), (.4, 1.1, WHITE), (1.1, 1.5, '#22262a'), (1.5, 2.75, WHITE))]; cyl(M, 0, 0, 2.75, 2.95, .13, WHITE, 8)
    for a, z in ((0, 2.35), (2.4, 2.1), (4.0, 2.5)):
        c, s = math.cos(a), math.sin(a); q = lambda u, v, w: (u * c - v * s, u * s + v * c, w); P = [(.05, 0), (1.05, 0), (1.2, .1), (1.05, .2), (.05, .2)]
        for t in (-1, 1): F = [q(u, t * .02, z + w) for u, w in P]; M.face(F[::-1] if t > 0 else F, WHITE); F = [q(u, t * .06, z + w) for u, w in ((.15, .08), (.85, .08), (.85, .12), (.15, .12))]; M.face(F[::-1] if t > 0 else F, '#22262a')
    return M
def grid(lod):
    M = new('grid', lod); [bar(M, (-3.4, y, -.02), (3.4, y, -.02), .045, '#7a7e80', L2(lod, 6, 4)) for y in [-1.1 + 2.2 * i / 13 for i in range(14)]]; M.quad((-3.4, -1.2, -.05), (3.4, -1.2, -.05), (3.4, 1.2, -.05), (-3.4, 1.2, -.05), '#1a1a1a'); [bx(M, -3.6, 3.6, s * 1.3 - .12, s * 1.3 + .12, -.3, .01, CONC) for s in (-1, 1)]
    for s in (-1, 1): [bx(M, s * 3.75 - .07, s * 3.75 + .07, y - .07, y + .07, -.3, 1.2, WHITE) for y in (-1.3, 1.3)]; [bar(M, (s * 3.75, -1.3, z), (s * 3.75, 1.3, z), .035, WHITE, 5) for z in (.4, .75, 1.1)]; [bar(M, (s * 4.2, y, z), (s * 6.6, y, z), .035, '#8a8478', 5) for y in (0,) for z in (.3, .6, .9, 1.15)]; [bx(M, x - .08, x + .08, -.08, .08, -.3, 1.4, '#6a5a48') for x in (s * 4.1, s * 6.7)]
    return M
def phone(lod):
    M = new('phone', lod); R_ = '#b8201c'; bx(M, -.46, .46, -.46, .46, -.2, .12, '#8a1a16'); bx(M, -.44, .44, -.44, .44, .12, 2.15, R_); bx(M, -.47, .47, -.47, .47, 2.15, 2.42, R_); [dome(M, 0, 0, 2.42, [(.5, 0), (.4, .1), (.2, .17), (0, .19)], R_, L2(lod, 12, 8))]; bx(M, -.32, .32, .47, .48, 2.2, 2.36, '#f4efdc'); bx(M, -.32, .32, -.48, -.47, 2.2, 2.36, '#f4efdc')
    for a in range(3):      # three glazed sides
        for i in range(3):
            for j in range(L2(lod, 6, 2)): J = L2(lod, 6, 2); u0, u1 = [(-.30, -.17), (-.14, .14), (.17, .30)][i]; z0, z1 = .5 + 1.5 * j / J + .02, .5 + 1.5 * (j + 1) / J - .02; bx(M, u0, u1, .44, .452, z0, z1, '#3a4448') if a == 0 else bx(M, *sorted(((1 if a == 1 else -1) * .44, (1 if a == 1 else -1) * .452)), u0, u1, z0, z1, '#3a4448')
    return M
def postbox(lod): M = new('postbox', lod); n = L2(lod, 16, 9); R_ = '#b8201c'; cyl(M, 0, 0, -.2, .2, .24, '#1e1f21', n); cyl(M, 0, 0, .2, 1.32, .22, R_, n); cyl(M, 0, 0, 1.32, 1.42, .26, R_, n); dome(M, 0, 0, 1.42, [(.26, 0), (.18, .08), (0, .13)], R_, n); bx(M, -.13, .13, .19, .235, 1.12, 1.18, '#1a1a1a'); bx(M, -.09, .09, .2, .228, .82, 1.0, WHITE); return M
def packhorse(lod):
    M = new('packhorse', lod); n = L2(lod, 18, 8); Lh = 8.5; f = lambda x: .5 + 2.5 * math.cos(x / Lh * math.pi / 2) ** 1.4 if abs(x) < Lh else .5; r = 3.1; g = lambda x: -1.2 + 3.3 * math.sqrt(max(0, 1 - (x / r) ** 2)) if abs(x) < r else -1.6; C = ('#8a8578', '#7c776b', '#969083', '#6f6b61'); R = random.Random(4); xs = sorted({-Lh + 2 * Lh * i / n for i in range(n + 1)} | {-r + .01, r - .01})
    for a, b in zip(xs, xs[1:]):
        for s in (-1, 1): q = [(a, s * 1.05, g(a)), (b, s * 1.05, g(b)), (b, s * 1.05, f(b) + .42), (a, s * 1.05, f(a) + .42)]; m = [((q[0][0]), s * 1.05, (q[0][2] + q[3][2]) / 2), (b, s * 1.05, (q[1][2] + q[2][2]) / 2)]; [M.face(F[::-1] if s > 0 else F, R.choice(C)) for F in ([q[0], q[1], m[1], m[0]], [m[0], m[1], q[2], q[3]])]; q = [(a, s * .82, f(a)), (b, s * .82, f(b)), (b, s * .82, f(b) + .42), (a, s * .82, f(a) + .42)]; M.face(q if s > 0 else q[::-1], R.choice(C)); t = [(a, s * .82, f(a) + .42), (b, s * .82, f(b) + .42), (b, s * 1.1, f(b) + .42), (a, s * 1.1, f(a) + .42)]; M.face(t if s > 0 else t[::-1], '#8f8a7e')
        M.quad((a, -.82, f(a)), (b, -.82, f(b)), (b, .82, f(b)), (a, .82, f(a)), '#9a9282')
        if abs(a) < r and abs(b) < r: M.quad((a, 1.05, g(a)), (b, 1.05, g(b)), (b, -1.05, g(b)), (a, -1.05, g(a)), '#7f7a6e')
    [M.quad(*[(s * Lh, y, z) for y, z in ((-1.05, -1.6), (1.05, -1.6), (1.05, .92), (-1.05, .92))][::s], C[0]) for s in (-1, 1)]; return M
SLATE = ('#6b7276', '#7a8185', '#5f666b', '#7f8478')
def lowwall(M, a, b, h, w, C, sd, st, lod, gap=()):
    R = random.Random(sd); d = [b[0] - a[0], b[1] - a[1]]; Ln = math.hypot(*d); d = [v / Ln for v in d]; q = (-d[1] * w / 2, d[0] * w / 2); n = max(1, round(Ln / st))
    for i in range(n):
        t0, t1 = Ln * i / n, Ln * (i + 1) / n
        if any(g0 < (t0 + t1) / 2 < g1 for g0, g1 in gap): continue
        hh = h * R.uniform(.72, 1.1); p0, p1 = (a[0] + d[0] * t0, a[1] + d[1] * t0), (a[0] + d[0] * t1, a[1] + d[1] * t1); A = [(p0[0] - q[0], p0[1] - q[1]), (p1[0] - q[0], p1[1] - q[1]), (p1[0] + q[0], p1[1] + q[1]), (p0[0] + q[0], p0[1] + q[1])]; c = R.choice(C); [M.quad((*A[j], -.5), (*A[(j + 1) % 4], -.5), (*A[(j + 1) % 4], hh), (*A[j], hh), dim(c, .9 + .05 * j)) for j in range(4)]; M.face([(*p, hh) for p in A], mix(c, '#7a8a48', .55 * R.random()))
def fort(lod):
    M = new('fort', lod); s = 57; st = L2(lod, 2.4, 9); C = [(-s, -s), (s, -s), (s, s), (-s, s)]; r = 9; cut = lambda a, b: ((a[0] + (b[0] - a[0]) * r / (2 * s), a[1] + (b[1] - a[1]) * r / (2 * s)), (b[0] - (b[0] - a[0]) * r / (2 * s), b[1] - (b[1] - a[1]) * r / (2 * s)))
    for i in range(4): a, b = cut(C[i], C[(i + 1) % 4]); lowwall(M, a, b, 1.5, 1.6, SLATE, i, st, lod, [(46, 52)]); c, _ = cut(C[(i + 1) % 4], C[(i + 2) % 4]); lowwall(M, b, c, 1.5, 1.6, SLATE, 10 + i, st, lod); [lowwall(M, (b[0] * .9 - 0, b[1] * .9), (b[0] * .9 + (3 if b[0] < 0 else -3), b[1] * .9), 1.1, .9, SLATE, 30 + i, 1.5, lod)]
    for k, (x0, y0, x1, y1) in enumerate(((-9, -12, 9, 12), (-30, -13, -16, 11), (16, -14, 34, -5), (16, 0, 34, 9))): Q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; [lowwall(M, Q[i], Q[(i + 1) % 4], .8, .9, SLATE, 50 + k * 4 + i, st * .8, lod, [(4, 6.5)] if i == 0 else ()) for i in range(4)]
    return M
def fold(lod): M = new('fold', lod); n = 14; P = [(6 * math.cos(tau * i / n), 6 * math.sin(tau * i / n)) for i in range(n)]; [lowwall(M, P[i], P[(i + 1) % n], 1.4, .55, SLATE, i, L2(lod, .7, 3), lod) for i in range(n) if i != 3]; lowwall(M, (6, 0), (13, 1.5), 1.3, .55, SLATE, 77, L2(lod, .7, 3), lod); return M
def snowpole(lod): M = new('snowpole', lod); [bar(M, (0, 0, a), (0, 0, b), .045, c, 6) for a, b, c in ((-.3, .6, '#1e2022'), (.6, 1.1, WHITE), (1.1, 1.6, '#1e2022'), (1.6, 2.1, WHITE), (2.1, 2.6, '#a82a22'))]; return M
def passing(lod): M = new('passing', lod); [bar(M, (0, 0, a), (0, 0, b), .045, c, 6) for a, b, c in ((-.3, .5, '#1e2022'), (.5, 1.0, WHITE), (1.0, 1.5, '#1e2022'), (1.5, 2.2, WHITE))]; bx(M, -.32, .32, .04, .07, 1.9, 2.54, '#f4f2ec'); bx(M, -.24, .24, .07, .11, 2.18, 2.28, '#22262a'); return M
def kerb(lod): M = new('kerb', lod); R = random.Random(3); [bx(M, -2.8 + 1.1 * i, -2.1 + 1.1 * i + R.uniform(-.1, .1), -.25, .25, -.4, R.uniform(.4, .62), R.choice(('#8f8078', '#9a8d84', '#d8d4ca'))) for i in range(5)]; return M
TOR = ('#7d6458', '#6e574d', '#8a7063', '#645048')
def buttress(lod):
    """Torridonian sandstone: level beds in giant steps, grass on each ledge, gullies between the noses"""
    M = new('buttress', lod); R = random.Random(8); X = 36; nb = 9; nx = L2(lod, 34, 14); ph = [R.uniform(0, 6) for _ in range(5)]; H = [0]
    for i in range(nb): H.append(H[-1] + R.uniform(5.5, 9))
    nose = lambda x: 6 * abs(math.sin(x * .085 + ph[0])) ** .7 + 1.6 * math.sin(x * .4 + ph[1]) - 14 * (abs(x) / X) ** 4; jit = [[R.uniform(-.6, .6) for _ in range(nx + 1)] for _ in range(nb * 3 + 1)]; xs = [-X + 2 * X * i / nx for i in range(nx + 1)]; dp = lambda x, b: nose(x) - b * 3.4 * (1 + .15 * math.sin(x * .2 + b)); top = lambda x, b: H[b] * (1 - .22 * (abs(x) / X) ** 3)
    for b in range(nb):
        for i in range(nx):
            a, c = xs[i], xs[i + 1]; m = L2(lod, 3, 1)
            for j in range(m):
                z = lambda x, t: top(x, b) + (top(x, b + 1) - top(x, b)) * t - (4 if b == 0 and t == 0 else 0); y = lambda k, t, jj: dp(xs[k], b) - 1.0 * t + jit[b * 3 + jj][k]; M.quad((c, y(i + 1, j / m, j), z(c, j / m)), (a, y(i, j / m, j), z(a, j / m)), (a, y(i, (j + 1) / m, j + (1 if j < 2 else 0)), z(a, (j + 1) / m)), (c, y(i + 1, (j + 1) / m, j + (1 if j < 2 else 0)), z(c, (j + 1) / m)), dim(mix(TOR[(b * 2 + j) % 4], TOR[(b + 1) % 4], .5 + .5 * math.sin(a * .12 + b)), (.86 + .08 * j) * R.uniform(.97, 1.03)))
            e = lambda k: (xs[k], dp(xs[k], b) - 1.0 + jit[b * 3 + (min(m, 3) if m > 1 else 1) - (1 if m == 3 else 0)][k], top(xs[k], b + 1)); g = lambda k: (xs[k], dp(xs[k], b + 1) + (jit[(b + 1) * 3][k] if b < nb - 1 else -16), top(xs[k], b + 1) + (.8 if b < nb - 1 else -3)); M.quad(e(i + 1), e(i), g(i), g(i + 1), R.choice(('#6f7a40', '#7d7f46', '#65703a')))
    boulders(M, [(-20, 8, 2.2), (-6, 11, 1.6), (9, 10, 2.6), (22, 6, 1.8), (2, 14, 1.2)], TOR, 5, lod); return M
def toposcope(lod): M = new('toposcope', lod); n = L2(lod, 14, 8); [wall_ring(M, r0, r1, z0, z1, n, sd) for r0, r1, z0, z1, sd in ((.75, .7, -.2, .5, 1), (.7, .62, .5, 1.0, 2))]; cyl(M, 0, 0, 1.0, 1.06, .72, '#8f8a7e', n); cyl(M, 0, 0, 1.06, 1.08, .5, '#a8955a', n); return M
def wall_ring(M, r0, r1, z0, z1, n, sd): R = random.Random(sd); [M.quad((r0 * math.cos(a), r0 * math.sin(a), z0), (r0 * math.cos(b), r0 * math.sin(b), z0), (r1 * math.cos(b), r1 * math.sin(b), z1), (r1 * math.cos(a), r1 * math.sin(a), z1), R.choice(TOR + ('#8f8580',))) for a, b in [(tau * k / n, tau * (k + 1) / n) for k in range(n)]]
def boat(lod):
    M = new('boat', lod); n = L2(lod, 12, 6); Ln = 7.2; w = lambda t: 1.15 * (1 - max(0, t) ** 2.4) * (.82 + .18 * min(1, (1 + t) * 3)); z = lambda t: .75 + .55 * max(0, t) ** 2 + .1 * t * t; T = [-1 + 2 * i / n for i in range(n + 1)]
    for a, b in zip(T, T[1:]):
        for s in (-1, 1): q = [(s * w(a), a * Ln / 2, z(a)), (s * w(b), b * Ln / 2, z(b)), (s * w(b) * .45, b * Ln / 2, -.35 + .5 * max(0, b) ** 3), (s * w(a) * .45, a * Ln / 2, -.35 + .5 * max(0, a) ** 3)]; M.face(q[::-1] if s > 0 else q, '#2f5a7a'); bar(M, (s * w(a), a * Ln / 2, z(a)), (s * w(b), b * Ln / 2, z(b)), .05, WHITE, 4)
        M.quad((-w(a) * .95, a * Ln / 2, z(a) - .3), (w(a) * .95, a * Ln / 2, z(a) - .3), (w(b) * .95, b * Ln / 2, z(b) - .3), (-w(b) * .95, b * Ln / 2, z(b) - .3), '#a8a090')
    M.quad((-w(-1), -Ln / 2, z(-1)), (-w(-1) * .45, -Ln / 2, -.35), (w(-1) * .45, -Ln / 2, -.35), (w(-1), -Ln / 2, z(-1)), '#2f5a7a'); bx(M, -.6, .6, .2, 1.6, .5, 1.95, WHITE); bx(M, -.62, .62, .5, 1.63, 1.35, 1.8, GLASS); bx(M, -.7, .7, .1, 1.7, 1.95, 2.02, '#2f5a7a'); bar(M, (0, .9, 2), (0, .9, 3.6), .035, WOOD, 5); [bx(M, x - .22, x + .22, y - .3, y + .3, .5, .85, c) for x, y, c in ((-.5, -1.6, '#d9622f'), (.1, -1.7, '#3f7a5a'), (-.3, -2.4, '#3a5a8a'))]; dome(M, .8, -.8, .75, [(.14, 0), (.2, .15), (.14, .32), (0, .38)], '#d9622f', 7); return M
def stile(lod): M = new('stile', lod); wall(M, -3, 3, -.28, .28, -.4, 1.15, LIME, 5, *L2(lod, (.45, 5), (3, 1))); [bx(M, -.9 + .55 * i, -.35 + .55 * i, .1, .62, .2 + .3 * i, .28 + .3 * i, '#c4c0b4') for i in range(3)]; [bx(M, -.9 + .55 * i, -.35 + .55 * i, -.62, -.1, .8 - .3 * i, .88 - .3 * i, '#c4c0b4') for i in range(3)]; return M

# ------------------------------------------------------------------ London
PST, PST_D, HON, HON_D, LEAD, GOLD, SLT = '#e2ddd0', '#c8c2b4', '#c9b488', '#a89468', '#7f898e', '#d0a83e', '#55595f'
def windows(M, face, u0, u1, n, zs, w, col=GLASS, e=.04, arch_=False):
    """n windows between u0 and u1 on a wall. face: (axis, where the wall stands, which way it looks); zs: [(foot, height) …]"""
    ax, at, s = face
    for i in range(n):
        u = u0 + (u1 - u0) * (i + .5) / n
        for z, h in zs:
            P = [(u - w / 2, z), (u + w / 2, z), (u + w / 2, z + h), (u, z + h + w * .6), (u - w / 2, z + h)] if arch_ else [(u - w / 2, z), (u + w / 2, z), (u + w / 2, z + h), (u - w / 2, z + h)]; F = [(a, at + s * e, b) if ax == 'x' else (at + s * e, a, b) for a, b in P]; M.face(F[::-1] if (ax == 'x') == (s > 0) else F, col)
def four(cx, cy, w, d): return (('x', cy + d / 2, 1), ('x', cy - d / 2, -1), ('y', cx + w / 2, 1), ('y', cx - w / 2, -1))
def pinnacle(M, x, y, z, w, h, c=HON): bx(M, x - w / 2, x + w / 2, y - w / 2, y + w / 2, z, z + h * .45, c, skip=('b',)); cyl(M, x, y, z + h * .45, z + h, w * .62, c, 4, .02)
def clock(lod):
    M = new('clock', lod); w = 12; bx(M, -6, 6, -6, 6, -2, 55, HON)
    for ax, at, s in four(0, 0, 12, 12):
        for u in (-5.6, -2.9, 0, 2.9, 5.6): a, b = (u - .35, u + .35); lo, hi = sorted((at, at + s * .35)); bx(M, a, b, lo, hi, -2, 55, HON_D) if ax == 'x' else bx(M, lo, hi, a, b, -2, 55, HON_D)
        lod < 2 and windows(M, (ax, at, s), -5.2, 5.2, 4, [(4 + 6.2 * i, 3.6) for i in range(8)], .9, '#4a4438', .05, True)
    bx(M, -6.7, 6.7, -6.7, 6.7, 55, 56.5, HON_D); bx(M, -6.4, 6.4, -6.4, 6.4, 56.5, 66, HON); n = L2(lod, 24, 12)
    for ax, at, s in four(0, 0, 12.8, 12.8):
        q = lambda u, z, e: (u, at + s * e, z) if ax == 'x' else (at + s * e, u, z); fl = (ax == 'x') == (s > 0); disc = lambda r, e, c: M.face((lambda F: F[::-1] if fl else F)([q(r * math.cos(tau * k / n), 61.2 + r * math.sin(tau * k / n), e) for k in range(n)]), c); disc(4.0, .06, GOLD); disc(3.65, .1, '#f4f1e4'); disc(.35, .22, '#22303a')
        for ang, ln, wd in ((.52, 2.2, .17), (-1.05, 3.2, .11)): d = (math.sin(ang), math.cos(ang)); p = (d[1] * wd, -d[0] * wd); F = [q(a * d[0] + b * p[0], 61.2 + a * d[1] + b * p[1], .18) for a, b in ((-.5, -1), (ln, -.4), (ln, .4), (-.5, 1))]; M.face(F, '#22303a'); M.face(F[::-1], '#22303a')
        lod < 2 and [M.face((lambda F: F[::-1] if fl else F)([q(r * math.cos(t + w_), 61.2 + r * math.sin(t + w_), .14) for r, w_ in ((3.0, -.03), (3.5, -.03), (3.5, .03), (3.0, .03))]), '#22303a') for t in [tau * k / 12 for k in range(12)]]
    bx(M, -6.8, 6.8, -6.8, 6.8, 66, 67.2, HON_D); [pinnacle(M, s * 6.2, t * 6.2, 67, 1.3, 6.5) for s in (-1, 1) for t in (-1, 1)]; bx(M, -5.4, 5.4, -5.4, 5.4, 67.2, 72, HON); [windows(M, f, -4.6, 4.6, 5, [(68, 2.6)], 1.0, '#3a342a', .05, True) for f in four(0, 0, 10.8, 10.8)]
    tap = lambda r0, z0, r1, z1, c: [M.quad(*[(r * a, r * b, z) for r, z, (a, b) in ((r0, z0, A), (r0, z0, B_), (r1, z1, B_), (r1, z1, A))], c) for A, B_ in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), ((1, -1), (1, 1), (-1, 1), (-1, -1)))]
    tap(5.7, 72, 2.9, 80, '#5f666a'); tap(3.2, 80, 3.2, 80.6, GOLD); tap(2.6, 80.6, 2.6, 84, HON); [windows(M, f, -2.2, 2.2, 3, [(81, 1.9)], .9, '#3a342a', .05, True) for f in four(0, 0, 5.2, 5.2)]; tap(3.1, 84, 3.1, 84.6, GOLD); tap(2.8, 84.6, .15, 95, '#5f666a'); dome(M, 0, 0, 94.6, [(.3, 0), (.5, .4), (.2, .9), (0, 1.8)], GOLD, 7); return M
def parliament(lod):
    M = new('parliament', lod); Lh = 90; D = 26      # the river front, the big square tower at one end, the central spire; the clock tower is its own piece
    bx(M, -Lh, Lh, -D, 0, -4, 21, HON); bx(M, -Lh, Lh, -.01, .5, 20.4, 21.4, HON_D); nb = L2(lod, 46, 14)
    for i in range(nb + 1): x = -Lh + 2 * Lh * i / nb; bx(M, x - .4, x + .4, 0, .8, -4, 21.5, HON_D); pinnacle(M, x, .4, 21.5, .8, 3.6)
    windows(M, ('x', 0, 1), -Lh, Lh, nb, [(2, 2.6), (6.6, 4.6), (13.8, 4)], 2 * Lh / nb * .5, '#454236', .05, True); windows(M, ('x', -D, -1), -Lh, Lh, nb // 2, [(4, 5), (12, 5)], 1.6, '#454236', .05, True); gable(M, -Lh, Lh, -D + 4, -4, 21, 6, .3, '#5f666a', HON, 'x')
    for x, w in ((-Lh + 8, 16), (Lh - 8, 16), (-26, 11), (26, 11)): bx(M, x - w / 2, x + w / 2, -14, 2, -4, 30, HON); windows(M, ('x', 2, 1), x - w / 2, x + w / 2, 3, [(3, 3), (8, 5), (15, 4), (23, 4)], 1.6, '#454236', .05, True); [pinnacle(M, x + s * w / 2, y, 30, 1.2, 6) for s in (-1, 1) for y in (-14, 2)]; hip(M, x - w / 2, x + w / 2, -14, 2, 30, 6, .2, '#5f666a')
    t = 23; x, y = -Lh + 6, -D - 14; bx(M, x - t / 2, x + t / 2, y - t / 2, y + t / 2, -4, 88, HON); [windows(M, f, (x if f[0] == 'x' else y) - t / 2 + 2, (x if f[0] == 'x' else y) + t / 2 - 2, 3, [(24, 9), (38, 9), (54, 11), (70, 13)], 3.2, '#454236', .05, True) for f in four(x, y, t, t)]; [(cyl(M, x + s * t / 2, y + q * t / 2, -4, 92, 2.2, HON_D, 8), cyl(M, x + s * t / 2, y + q * t / 2, 92, 101, 2.0, HON, 8, .1)) for s in (-1, 1) for q in (-1, 1)]; [bx(M, x - t / 2 - .3, x + t / 2 + .3, y - t / 2 - .3, y + t / 2 + .3, z, z + .8, HON_D) for z in (20, 50, 86)]; bar(M, (x, y, 88), (x, y, 112), .3, IRON, 5)
    cyl(M, 6, -D - 6, 18, 48, 6.5, HON, 8); cyl(M, 6, -D - 6, 48, 60, 5.4, HON, 8, 4); cyl(M, 6, -D - 6, 60, 91, 3.8, HON_D, 8, .1); lod < 2 and [pinnacle(M, 6 + 6.3 * math.cos(a), -D - 6 + 6.3 * math.sin(a), 48, 1, 8) for a in [tau * i / 8 for i in range(8)]]; return M
def towerbridge(lod):
    """along x: two granite towers with their turrets, the high walks, the raised-road halves lying level, blue-and-white side spans hung from chains, the shore gates"""
    M = new('towerbridge', lod); B1, WH, G_ = '#5f9ab8', '#eceae2', '#c9c0ac'; T = 38; n = L2(lod, 14, 6); w = 9
    for s in (-1, 1):
        x = s * T; bx(M, x - 13, x + 13, -13, 13, -14, -1.5, '#a89f8c'); [M.face([(x + a * 13, y, z) for a, y, z in ()] or [(x - 13, q * 13, -14), (x + 13, q * 13, -14), (x, q * 21, -14)][::q], '#a89f8c') for q in (-1, 1)]; [M.face(([(x - 13, q * 13, -1.5), (x, q * 21, -1.5), (x + 13, q * 13, -1.5)] if q < 0 else [(x + 13, 13, -1.5), (x, 21, -1.5), (x - 13, 13, -1.5)]), '#b8af9c') for q in (-1, 1)]; [M.quad(*([(x + a * 13, q * 13, -14), (x, q * 21, -14), (x, q * 21, -1.5), (x + a * 13, q * 13, -1.5)][::(1 if a * q < 0 else -1)]), '#a89f8c') for a in (-1, 1) for q in (-1, 1)]
        for q in (-1, 1): bx(M, x - 6, x + 6, *sorted((q * 4.2, q * 8)), -1.5, 11, G_)      # the road goes through under the tower
        bx(M, x - 6, x + 6, -8, 8, 9.5, 42, G_); [windows(M, f, (x if f[0] == 'x' else 0) - 4.6, (x if f[0] == 'x' else 0) + 4.6, 3, [(13, 4), (20.5, 4.6), (29, 4), (36, 3.2)], 1.5, '#3a444a', .05, True) for f in four(x, 0, 12, 16)]; [bx(M, x - 6.3, x + 6.3, -8.3, 8.3, z, z + .6, '#d8d0bc') for z in (11, 18.5, 27, 41.4)]
        [(cyl(M, x + a * 6, q * 8, -1.5, 45, 1.7, '#d4ccb8', L2(lod, 8, 6)), cyl(M, x + a * 6, q * 8, 45, 54, 1.8, SLT, L2(lod, 8, 6), .1), dome(M, x + a * 6, q * 8, 53.8, [(.12, 0), (.25, .3), (0, 1.2)], GOLD, 5)) for a in (-1, 1) for q in (-1, 1)]; hip(M, x - 5.5, x + 5.5, -7.5, 7.5, 42, 13, .2, SLT); [gable(M, x - 2.4, x + 2.4, min(q * 5, q * 8.2), max(q * 5, q * 8.2), 42, 5, .2, SLT, G_, 'y') for q in (-1, 1)]; cyl(M, x, 0, 54.5, 58, .5, GOLD, 6, .05)
        for q in (-1, 1):      # the side span: a deck, its parapet, a chain in two parts
            X0, X1 = s * (T + 6), s * 114; m = s * 96; y = q * w; f = lambda t: 34 - 31.5 * math.sin(t * math.pi / 2) ** .9; P = [(X0 + (m - X0) * i / n, f(i / n)) for i in range(n + 1)] + [(m + (X1 - m) * i / 4, 2.5 + 9 * (i / 4) ** 1.3) for i in range(1, 5)]; [bar(M, (a, y, b), (c, y, d), .42, B1, 5) for (a, b), (c, d) in zip(P, P[1:])]; [bar(M, (a, y, max(1.4, b - 2.4 * math.sin(min(1, i / n) * math.pi))), (c, y, max(1.4, d - 2.4 * math.sin(min(1, (i + 1) / n) * math.pi))), .25, WH, 4) for i, ((a, b), (c, d)) in enumerate(zip(P, P[1:]))]; [bar(M, (a, y, b), (a, y, 0), .1, WH, 4) for a, b in P[1:-1]]; bx(M, *sorted((X0, X1)), *sorted((y - .3, y + .3)), -.9, 1.3, B1); bx(M, *sorted((X0, X1)), *sorted((y - .35, y + .35)), .1, .5, WH)
        bx(M, *sorted((s * (T + 6), s * 122)), -w, w, -1.4, 0, '#8a8e90'); x = s * 116; [bx(M, x - 4, x + 4, *sorted((q * 5, q * 10.5)), -14, 14, G_) for q in (-1, 1)]; bx(M, x - 4, x + 4, -5, 5, 9.5, 14, G_); hip(M, x - 4, x + 4, -10.5, 10.5, 14, 5, .3, SLT); [cyl(M, x + a * 4, q * 10.5, -14, 18, 1.0, '#d4ccb8', 6) or cyl(M, x + a * 4, q * 10.5, 18, 22, 1.1, SLT, 6, .05) for a in (-1, 1) for q in (-1, 1)]
    for q in (-1, 1):
        y = q * 5; [bar(M, (-T + 6, y + a, z), (T - 6, y + a, z), .28, B1, 5) for a in (-1.4, 1.4) for z in (32, 36.5)]; m = L2(lod, 18, 8); [bar(M, (-T + 6 + (2 * T - 12) * i / m, y + q * 1.4, 32 if i % 2 else 36.5), (-T + 6 + (2 * T - 12) * (i + 1) / m, y + q * 1.4, 36.5 if i % 2 else 32), .14, WH, 4) for i in range(m)]; bx(M, -T + 6, T - 6, y - 1.4, y + 1.4, 31.8, 32.1, '#8a9094'); bx(M, -T + 6, T - 6, y - 1.4, y + 1.4, 36.5, 36.8, '#8a9094'); bx(M, -T + 6, T - 6, q * 7 - .25, q * 7 + .25, -.6, 1.2, B1)
        for s in (-1, 1): N = L2(lod, 8, 4); [M.quad(*[(s * (T - 6) * (1 - t), q * 6.9, z) for t, z in ((i / N, -.6), ((i + 1) / N, -.6), ((i + 1) / N, -.6 - 5.5 * (1 - (i + 1) / N) ** 2), (i / N, -.6 - 5.5 * (1 - i / N) ** 2))][::(-1 if s * q > 0 else 1)], B1) for i in range(N)]
    bx(M, -T - 6, T + 6, -4.2, 4.2, -.8, 0, '#6a6e70'); bx(M, -T + 6, T - 6, -7, 7, -.8, -.02, '#6a6e70'); return M
def palace(lod):
    M = new('palace', lod); W, D = 54, 22; bx(M, -W, W, -D, 0, -.5, 21, PST); bx(M, -W - .1, W + .1, -D, .5, 6.2, 7.0, PST_D); bx(M, -W - .3, W + .3, -D, .9, 19.2, 20.2, PST_D); bx(M, -W, W, -.6, -.2, 21, 22.4, PST_D); n = L2(lod, 23, 12); windows(M, ('x', 0, 1), -W + 1, W - 1, n, [(1.8, 2.8), (8.6, 4.2), (14.6, 2.4)], 1.7); windows(M, ('x', -D, -1), -W + 1, W - 1, n // 2, [(8.6, 4.2), (14.6, 2.4)], 1.7)
    for x, w, k in ((0, 21, 5), (-W + 7, 14, 3), (W - 7, 14, 3)):
        bx(M, x - w / 2, x + w / 2, 0, 3, -.5, 21.5, PST); bx(M, x - w / 2 - .4, x + w / 2 + .4, 0, 4.4, 19.4, 20.6, PST_D); bx(M, x - w / 2 - .3, x + w / 2 + .3, 0, 3.8, 6.4, 7.2, PST_D); [cyl(M, x - w / 2 + w * (i + .0) / k if k else 0, 3.5, 7.2, 19.4, .62, PST, L2(lod, 10, 6), .54) for i in range(k + 1)]; windows(M, ('x', 3, 1), x - w / 2, x + w / 2, k, [(8.8, 4.2), (14.8, 2.4)], 1.7, GLASS, .05); windows(M, ('x', 3, 1), x - w / 2, x + w / 2, k, [(.4, 4.0)], 2.0, '#2a3034', .05, True); M.face([(x + w / 2 + .4, 4.2, 20.6), (x - w / 2 - .4, 4.2, 20.6), (x, 4.2, 25.2)], PST); M.face([(x - w / 2 - .4, 0, 20.6), (x + w / 2 + .4, 0, 20.6), (x, 0, 25.2)], PST); [M.quad(*([(x + s * (w / 2 + .4), 0, 20.6), (x + s * (w / 2 + .4), 4.2, 20.6), (x, 4.2, 25.2), (x, 0, 25.2)][::s]), LEAD) for s in (-1, 1)]
    bx(M, -4.5, 4.5, 3, 5.2, 6.6, 7.0, PST_D); m = L2(lod, 18, 6); [bx(M, -4.4 + 8.8 * i / m - .1, -4.4 + 8.8 * i / m + .1, 4.9, 5.1, 7.0, 7.9, PST) for i in range(m + 1)]; bx(M, -4.5, 4.5, 4.85, 5.15, 7.9, 8.05, PST_D); bar(M, (0, -4, 21), (0, -4, 36), .12, WHITE, 5); unionflag(M, .15, -4, 32.4, 5.4, 2.9, lod); hip(M, -W + 1, W - 1, -D + 1, -1, 21, 3.4, 0, SLT)
    G_ = '#1c1e20'; N = L2(lod, 96, 26); [bar(M, (-46 + 92 * i / N, 26, 0), (-46 + 92 * i / N, 26, 3.4), .045, G_, 3) for i in range(N + 1) if abs(-46 + 92 * i / N) > .3]; [bar(M, (-46, 26, z), (46, 26, z), .06, G_, 4) for z in (.5, 2.9)]; [(bx(M, x - .7, x + .7, 25.3, 26.7, -.5, 4.2, PST), bx(M, x - .9, x + .9, 25.1, 26.9, 4.2, 4.5, PST_D), dome(M, x, 26, 4.5, [(.3, 0), (.42, .5), (.2, 1.0), (0, 1.3)], GOLD, 7)) for x in (-30, -20, -4.5, 4.5, 20, 30)]; M.quad((-46, .6, .01), (46, .6, .01), (46, 25.8, .01), (-46, 25.8, .01), '#c08a6a'); return M
def unionflag(M, x, y, z, w, h, lod):
    """the flag: blue, white saltire and cross, red on both, both sides, lifted a little by the wind"""
    q = lambda u, v, e: (x + w * u, y + .06 * w * math.sin(u * 5) + e, z + h * v); n = L2(lod, 6, 2)
    def poly(P, c, e):      # cut to strips so it follows the wave
        for i in range(n):
            a, b = i / n, (i + 1) / n; C = [p for p in P]; 
            for k, lim, sg in ((0, a, 1), (0, b, -1)):
                O_ = []
                for p, r_ in zip(C, C[1:] + C[:1]):
                    dp_, dr = sg * (p[0] - lim), sg * (r_[0] - lim)
                    if dp_ >= -1e-9: O_.append(p)
                    if dp_ * dr < -1e-12: t = dp_ / (dp_ - dr); O_.append((p[0] + (r_[0] - p[0]) * t, p[1] + (r_[1] - p[1]) * t))
                C = O_
            if len(C) > 2: ar = sum(p[0] * r_[1] - r_[0] * p[1] for p, r_ in zip(C, C[1:] + C[:1])); C = C if ar > 0 else C[::-1]; M.face([q(u, v, -e) for u, v in C], c); M.face([q(u, v, e) for u, v in C[::-1]], c)
    B_, W_, R_ = '#1f2f6a', '#f2f0ea', '#b8202c'; poly([(0, 0), (1, 0), (1, 1), (0, 1)], B_, .0); k = .10
    if lod < 2: [poly(P, c, e) for d, c, e in ((k, W_, .03), (k * .42, R_, .05)) for P in ([(0, 0), (d * .5, 0), (1, 1 - d), (1, 1), (1 - d * .5, 1), (0, d)], [(0, 1), (0, 1 - d), (1 - d * .5, 0), (1, 0), (1, d), (d * .5, 1)])]
    [poly(P, c, e) for d, c, e in ((.085, W_, .07), (.05, R_, .09)) for P in ([(.5 - d, 0), (.5 + d, 0), (.5 + d, 1), (.5 - d, 1)], [(0, .5 - d * 2), (1, .5 - d * 2), (1, .5 + d * 2), (0, .5 + d * 2)])]
def memorial(lod):
    M = new('memorial', lod); n = L2(lod, 28, 14); MB = '#e8e6e0'; [cyl(M, 0, 0, -.5 + .35 * i, -.15 + .35 * i, 16 - 1.1 * i, '#d8d4ca', n) for i in range(4)]; cyl(M, 0, 0, .9, 1.7, 9.5, MB, n); cyl(M, 0, 0, 1.7, 1.72, 9.0, '#7fa0ac', n); cyl(M, 0, 0, 1.0, 3.2, 5.6, MB, n); bx(M, -2.6, 2.6, -2.6, 2.6, 3.2, 11.5, MB); bx(M, -3.1, 3.1, -3.1, 3.1, 11.5, 12.2, '#d8d4ca'); [bx(M, *a, 3.2, 7.5, MB) for a in ((-1.6, 1.6, 2.6, 4), (-1.6, 1.6, -4, -2.6), (2.6, 4, -1.6, 1.6), (-4, -2.6, -1.6, 1.6))]; [dome(M, *p, 7.5, [(.9, 0), (1.0, .8), (.7, 1.9), (.45, 2.4), (.5, 2.9), (0, 3.3)], MB, L2(lod, 9, 6)) for p in ((0, 3.3), (0, -3.3), (3.3, 0), (-3.3, 0))]
    cyl(M, 0, 0, 12.2, 15.5, 1.7, MB, L2(lod, 12, 8), 1.3); dome(M, 0, 0, 15.5, [(1.0, 0), (.6, .2), (.7, .6), (0, 1.0)], GOLD, 9); dome(M, 0, 0, 16.4, [(.55, 0), (.62, .7), (.42, 1.6), (.3, 2.1), (.33, 2.6), (0, 3.0)], GOLD, 9)      # a gilded figure with raised wings, no more than its outline
    for s in (-1, 1): P = [(s * .25, -.2, 17.6), (s * 1.5, -.5, 18.4), (s * 2.1, -.6, 20.4), (s * 1.1, -.45, 19.4), (s * .3, -.25, 18.6)]; M.face(P, GOLD); M.face(P[::-1], GOLD)
    bar(M, (.35, .1, 18.2), (.75, .3, 20.6), .12, GOLD, 5); [boulders(M, [(12.4 * math.cos(a), 12.4 * math.sin(a), .01)], ('#d8d4ca',), 1, lod) for a in ()]; return M
def admiralty(lod):
    """the arch at the end of the Mall: three tall gates under a curved front of offices; the road runs through the middle one, along y"""
    M = new('admiralty', lod); n = L2(lod, 12, 6); R0 = 62; H = 24; F = lambda x, d: (x, -(x * x) / (2 * R0) + d); W = 30
    def bay(a, b, z0, z1, c=PST): p, q, r_, s = F(a, 5), F(b, 5), F(b, -7), F(a, -7); M.quad((*q, z0), (*p, z0), (*p, z1), (*q, z1), c); M.quad((*s, z0), (*r_, z0), (*r_, z1), (*s, z1), c); return p, q, r_, s
    A = [(-10.5, 3.3), (0, 4.6), (10.5, 3.3)]; edges = sorted({-W, W} | {x + s * r for x, r in A for s in (-1, 1)} | {-22, 22}); zt = 13.2
    for a, b in zip(edges, edges[1:]):
        m = (a + b) / 2; hit = [(x, r) for x, r in A if x - r < m < x + r]
        if not hit: bay(a, b, -.5, zt); continue
        x, r = hit[0]; sp = 11.6 - r * .98; N = n; P = [(x - r + 2 * r * i / N, sp + math.sqrt(max(0, r * r - (-r + 2 * r * i / N) ** 2)) * (11.6 - sp) / r) for i in range(N + 1)]
        for (u, z), (v, w) in zip(P, P[1:]):
            p, q, r_, s = F(u, 5), F(v, 5), F(v, -7), F(u, -7); M.quad((*q, w), (*p, z), (*p, zt), (*q, zt), PST); M.quad((*s, z), (*r_, w), (*r_, zt), (*s, zt), PST); M.quad((*p, z), (*q, w), (*r_, w), (*s, z), PST_D)
        for u, s_ in ((x - r, 1), (x + r, -1)): p, s = F(u, 5), F(u, -7); Q = [(*p, -.5), (*s, -.5), (*s, sp), (*p, sp)]; M.face(Q if s_ < 0 else Q[::-1], PST_D)
    xs = [-W + 2 * W * i / L2(lod, 24, 10) for i in range(L2(lod, 24, 10) + 1)]
    for a, b in zip(xs, xs[1:]):
        p, q, r_, s = bay(a, b, zt, H); e = .5; bx_ = lambda z0, z1, o: (M.quad((*F(b, 5 + o), z0), (*F(a, 5 + o), z0), (*F(a, 5 + o), z1), (*F(b, 5 + o), z1), PST_D), M.quad((*F(a, 5 + o), z1), (*F(a, 5), z1), (*F(b, 5), z1), (*F(b, 5 + o), z1), PST_D), M.quad((*F(a, 5), z0), (*F(a, 5 + o), z0), (*F(b, 5 + o), z0), (*F(b, 5), z0), PST_D)); bx_(13.2, 14.4, .7); bx_(22.6, 23.6, .9); M.quad((*p, H), (*s, H), (*r_, H), (*q, H), LEAD); m = (a + b) / 2
        for z, h in ((15.2, 2.6), (19.2, 2.0)): c0, c1 = F(m - .6, 5.06), F(m + .6, 5.06); M.quad((*c1, z), (*c0, z), (*c0, z + h), (*c1, z + h), GLASS); c0, c1 = F(m - .6, -7.06), F(m + .6, -7.06); M.quad((*c0, z), (*c1, z), (*c1, z + h), (*c0, z + h), GLASS)
    for x in (-W, W): p, s = F(x, 5), F(x, -7); Q = [(*p, -.5), (*s, -.5), (*s, H), (*p, H)]; M.face(Q[::-1] if x < 0 else Q, PST)
    [cyl(M, *F(x, 5.7), 0, 13.2, .62, PST, L2(lod, 10, 6), .54) for x in (-15.4, -6, 6, 15.4)]; [windows(M, ('x', F(x, 5)[1] - .2, 1), x - 3.5, x + 3.5, 2, [(2, 3), (7.4, 3)], 1.4, GLASS, .5) for x in (-19, 19)]; bx(M, -9, 9, -5.5, 3.5, H, H + 5, PST); windows(M, ('x', 3.5, 1), -9, 9, 5, [(H + 1.2, 2.4)], 1.4); bx(M, -9.4, 9.4, -5.9, 3.9, H + 5, H + 5.8, PST_D); return M
def nelson(lod):
    M = new('nelson', lod); G_ = '#b8b0a2'; [bx(M, -w, w, -w, w, a, b, G_) for w, a, b in ((9, -.5, .5), (8, .5, 1), (7, 1, 1.6), (3.4, 1.6, 9.5), (3.8, 9.5, 10.3))]; [bx(M, *a, 3, 7.4, '#5a4a38') for a in ((-2.5, 2.5, 3.4, 3.46), (-2.5, 2.5, -3.46, -3.4), (3.4, 3.46, -2.5, 2.5), (-3.46, -3.4, -2.5, 2.5))]; n = L2(lod, 20, 9); cyl(M, 0, 0, 10.3, 11.2, 2.1, G_, n, 1.8); cyl(M, 0, 0, 11.2, 43, 1.6, '#c4bcae', n, 1.4); cyl(M, 0, 0, 43, 45.4, 1.5, '#6a5a44', n, 2.3); bx(M, -2.3, 2.3, -2.3, 2.3, 45.4, 46, G_); cyl(M, 0, 0, 46, 47.4, 1.1, G_, 9); dome(M, 0, 0, 47.4, [(.75, 0), (.8, 1.2), (.62, 2.4), (.8, 3.3), (.4, 4.0), (.34, 4.6), (0, 5.2)], '#a8a090', 9); bx(M, -.62, .62, -.28, .28, 52.3, 52.6, '#a8a090')
    for s in (-1, 1):      # the four couched lions on their plinths, in outline
        for t in (-1, 1): x, y = s * 7.4, t * 7.4; bx(M, x - 1.7, x + 1.7, y - 1.7, y + 1.7, 1, 3.6, G_); c = '#4a4438'; q = 1 / math.sqrt(2); bar(M, (x - s * 1.3 * q, y - t * 1.3 * q, 4.3), (x + s * 1.1 * q, y + t * 1.1 * q, 4.6), .72, c, L2(lod, 8, 5)); dome(M, x + s * 1.2 * q, y + t * 1.2 * q, 4.3, [(.7, 0), (.95, .7), (.7, 1.5), (0, 1.9)], c, L2(lod, 9, 6)); [bar(M, (x + s * 1.0 * q + a * t * .5, y + t * 1.0 * q - a * s * .5, 3.85), (x + s * 2.5 * q + a * t * .5, y + t * 2.5 * q - a * s * .5, 3.8), .25, c, 5) for a in (-1, 1)]
    return M
def stpauls(lod):
    M = new('stpauls', lod); n = L2(lod, 32, 16)      # its west front looks along +Y
    bx(M, -18, 18, -150, -4, -1, 32, PST); bx(M, -38, 38, -92, -58, -1, 32, PST); bx(M, -26, 26, -26, -4, -1, 32, PST); [windows(M, f, a, b, k, [(4, 6), (19, 7)], 2.6, '#4a5054', .06, True) for f, a, b, k in ((('y', 18, 1), -58, -26, L2(lod, 5, 3)), (('y', -18, -1), -58, -26, L2(lod, 5, 3)), (('y', 18, 1), -148, -92, L2(lod, 8, 4)), (('y', -18, -1), -148, -92, L2(lod, 8, 4)), (('y', 38, 1), -91, -59, 3), (('y', -38, -1), -91, -59, 3))]
    [bx(M, *a, z, z + .9, PST_D) for z in (15.5, 31.4) for a in ((-18.5, 18.5, -150.5, -4), (-38.5, 38.5, -92.5, -57.5), (-26.5, 26.5, -26.5, -4))]
    [cyl(M, x, 1.5, 1, 15.5, 1.0, PST, L2(lod, 10, 6), .86) for x in (-15, -12, -7.5, -4.5, 4.5, 7.5, 12, 15)]; [cyl(M, x, 1.5, 17, 30, .85, PST, L2(lod, 10, 6), .74) for x in (-10, -7, -3.5, 3.5, 7, 10)]; bx(M, -17, 17, -4, 3, 15.5, 17, PST_D); bx(M, -12, 12, -4, 3, 30, 31.6, PST_D); bx(M, -17, 17, -4, 3.5, -1, 1, PST_D); [bx(M, -16, 16, 3.5 + i * .6, 4.1 + i * .6, -1, 1 - .3 * (i + 1), PST_D) for i in range(5)]; M.face([(12, 2.8, 31.6), (-12, 2.8, 31.6), (0, 2.8, 38)], PST); [M.quad(*([(s * 12, -4, 31.6), (s * 12, 2.8, 31.6), (0, 2.8, 38), (0, -4, 38)][::s]), LEAD) for s in (-1, 1)]; bx(M, -14, 14, -4.02, -3.9, 1, 14, '#3a3c3c')
    for s in (-1, 1): x = s * 21.5; bx(M, x - 5.5, x + 5.5, -14, -2.5, 32, 42, PST); [windows(M, f, (x if f[0] == 'x' else -8.2) - 4, (x if f[0] == 'x' else -8.2) + 4, 1, [(34, 5)], 3, '#3a3c3c', .06, True) for f in four(x, -8.25, 11, 11.5)]; [cyl(M, x + 4.2 * math.cos(a), -8.2 + 4.2 * math.sin(a), 42, 52, .6, PST, 6) for a in [tau * i / L2(lod, 12, 8) for i in range(L2(lod, 12, 8))]]; cyl(M, x, -8.2, 42, 52, 3.0, PST_D, n // 2); cyl(M, x, -8.2, 52, 53.2, 5.2, PST_D, n // 2); dome(M, x, -8.2, 53.2, [(4.4, 0), (4.2, 1.8), (2.8, 3.8), (1.6, 5.2), (1.4, 7.6), (.5, 9.4), (0, 12)], LEAD, n // 2)
    y = -75; cyl(M, 0, y, 32, 42, 19.5, PST, n); cyl(M, 0, y, 42, 43.5, 21, PST_D, n); cyl(M, 0, y, 43.5, 56, 16.4, PST, n); c = L2(lod, 32, 16); [cyl(M, 19.2 * math.cos(tau * i / c), y + 19.2 * math.sin(tau * i / c), 43.5, 55, .8, PST, L2(lod, 7, 5)) for i in range(c)]; cyl(M, 0, y, 55, 56.6, 20.6, PST_D, n); cyl(M, 0, y, 56.6, 57.8, 20.2, PST, n); cyl(M, 0, y, 57.8, 63.5, 16.6, PST, n); lod < 2 and [M.quad(*[(16.65 * math.cos(a + w) , y + 16.65 * math.sin(a + w), z) for w, z in ((-.05, 59), (.05, 59), (.05, 62), (-.05, 62))], '#4a5054') for a in [tau * i / 24 for i in range(24)]]; cyl(M, 0, y, 63.5, 64.4, 17.4, PST_D, n)
    dome(M, 0, y, 64.4, [(16.8, 0), (16.6, 3.5), (15.4, 8), (13, 12.4), (9.6, 16), (6, 18.4), (3.4, 19.4)], LEAD, n); lod < 2 and [[bar(M, (r0 * math.cos(a), y + r0 * math.sin(a), 64.4 + z0), (r1 * math.cos(a), y + r1 * math.sin(a), 64.4 + z1), .22, '#93a0a6', 3) for (r0, z0), (r1, z1) in zip(((16.9, 0), (16.7, 3.5), (15.5, 8), (13.1, 12.4), (9.7, 16)), ((16.7, 3.5), (15.5, 8), (13.1, 12.4), (9.7, 16), (6.1, 18.4)))] for a in [tau * i / 16 for i in range(16)]]
    cyl(M, 0, y, 83.6, 85, 4.4, GOLD, n // 2); cyl(M, 0, y, 85, 93, 2.6, PST, 12); [cyl(M, 3.3 * math.cos(tau * i / 8), y + 3.3 * math.sin(tau * i / 8), 85, 91.5, .4, PST, 5) for i in range(8)]; cyl(M, 0, y, 91.5, 92.6, 4.0, PST_D, 12); dome(M, 0, y, 93, [(2.4, 0), (2.0, 2.4), (.9, 4.4), (0, 5)], LEAD, 12); dome(M, 0, y, 97.6, [(.4, 0), (1.1, 1), (1.1, 1.8), (.4, 2.7), (0, 2.9)], GOLD, 9); bar(M, (0, y, 100), (0, y, 107), .22, GOLD, 5); bar(M, (-1.8, y, 104.6), (1.8, y, 104.6), .22, GOLD, 5); [gable(M, *a, 32, 5, 0, LEAD, PST, d) for a, d in (((-16, 16, -148, -94), 'y'), ((-16, 16, -57, -5), 'y'))]; return M
def whitetower(lod):
    M = new('whitetower', lod); C = '#dcd4c0'; w, d = 18, 16.5; bx(M, -w, w, -d, d, -2, 27, C); [bx(M, x - .8, x + .8, *sorted((s * d, s * (d + .5))), -2, 27, '#cfc6b0') for x in (-10.8, -3.6, 3.6, 10.8) for s in (-1, 1)]; [bx(M, *sorted((s * w, s * (w + .5))), y - .8, y + .8, -2, 27, '#cfc6b0') for y in (-9.9, -3.3, 3.3, 9.9) for s in (-1, 1)]; [windows(M, f, -(14.4 if f[0] == 'x' else 13.2), 14.4 if f[0] == 'x' else 13.2, 4, [(7, 2.4), (14, 3), (20.5, 2.6)], 1.5, '#3a3c3c', .06, True) for f in four(0, 0, 2 * w, 2 * d)]
    for x, y in ((-w, -d), (w, -d), (w, d), (-w, d)): r = 3.3; cyl(M, x, y, -2, 32, r, C, 4 if (x, y) != (w, d) else L2(lod, 14, 8)); cyl(M, x, y, 32, 33.2, r * 1.06, '#cfc6b0', 8); dome(M, x, y, 33, [(r * .9, 0), (r * .95, 1.6), (r * .6, 3.6), (r * .16, 4.6), (0, 6)], LEAD, 10); bar(M, (x, y, 38.6), (x, y, 41.6), .07, GOLD, 4)
    m = L2(lod, 11, 5); [(bx(M, -w + 3.6 + 28.8 * i / m, -w + 3.6 + 28.8 * (i + .5) / m, *sorted((s * d, s * (d - .7))), 27, 28.4, C), bx(M, *sorted((s * w, s * (w - .7))), -d + 3.6 + 25.8 * i / m, -d + 3.6 + 25.8 * (i + .5) / m, 27, 28.4, C)) for i in range(m) for s in (-1, 1)]; gable(M, -w + 1, 0, -d + 1, d - 1, 26, 3, 0, LEAD, C); gable(M, 0, w - 1, -d + 1, d - 1, 26, 3, 0, LEAD, C)
    y = 52; S = '#b0a690'; bx(M, -60, 60, y - 1.4, y + 1.4, -3, 8.5, S); m = L2(lod, 40, 14); [bx(M, -60 + 120 * i / m, -60 + 120 * (i + .55) / m, y + .5, y + 1.4, 8.5, 9.8, S) for i in range(m)]
    for x in (-60, -20, 20, 60): r = 5.5; n = L2(lod, 14, 9); cyl(M, x, y, -3, 13, r, S, n); [cyl(M, x + r * .93 * math.cos(tau * k / 9), y + r * .93 * math.sin(tau * k / 9), 13, 14.3, .75, S, 4) for k in range(9)]; lod < 2 and [bx(M, x + q - .18, x + q + .18, y + r - .06, y + r + .02, 5, 7.4, '#2a2a28') for q in (0,)]
    return M
def monument(lod): M = new('monument', lod); n = L2(lod, 20, 10); bx(M, -4.2, 4.2, -4.2, 4.2, -.5, .8, PST_D); bx(M, -3.3, 3.3, -3.3, 3.3, .8, 11.5, PST); bx(M, -3.8, 3.8, -3.8, 3.8, 11.5, 12.6, PST_D); cyl(M, 0, 0, 12.6, 13.8, 2.7, PST_D, n); cyl(M, 0, 0, 13.8, 47, 2.25, PST, n, 2.0); cyl(M, 0, 0, 47, 48.4, 2.1, PST_D, n, 2.9); bx(M, -3, 3, -3, 3, 48.4, 49, PST_D); [bar(M, (a, b, 50.2), (c, d, 50.2), .08, IRON, 4) for a, b, c, d in ((-2.9, -2.9, 2.9, -2.9), (2.9, -2.9, 2.9, 2.9), (2.9, 2.9, -2.9, 2.9), (-2.9, 2.9, -2.9, -2.9))]; cyl(M, 0, 0, 49, 54, 1.4, PST, n); dome(M, 0, 0, 54, [(1.4, 0), (.8, .9), (.7, 2), (1.5, 3.4), (1.1, 4.4)], '#b89a5a', n); dome(M, 0, 0, 57.8, [(1.5, 0), (1.6, .9), (.8, 2.4), (0, 3.6)], GOLD, 9); return M
def needle(lod):
    M = new('needle', lod); G_ = '#b8967c'; bx(M, -5, 5, -4, 4, -3, .3, '#c8c2b4'); bx(M, -2.2, 2.2, -2.2, 2.2, .3, 4.0, '#c8c2b4'); q = lambda r, z: [(r, -r, z), (r, r, z), (-r, r, z), (-r, -r, z)]; A, B_, C = q(1.2, 4), q(.78, 22.5), (0, 0, 24.4); [(M.quad(A[k], A[(k + 1) % 4], B_[(k + 1) % 4], B_[k], G_), M.face([B_[k], B_[(k + 1) % 4], C], '#a8886e')) for k in range(4)]; R = random.Random(5)
    lod < 2 and [(lambda t, u, w, h: [bx(M, u - w, u + w, s * (1.2 - .42 * t) - (.0 if s > 0 else .02), s * (1.2 - .42 * t) + (.02 if s > 0 else 0), 4 + 18.5 * t, 4 + 18.5 * t + h, '#8f7058') for s in (-1, 1)])(i / 26, R.uniform(-.35, .35), R.uniform(.08, .24), R.uniform(.14, .4)) for i in range(1, 25)]
    for s in (-1, 1): x = s * 7.6; bx(M, x - 1.3, x + 1.3, -3, 3, -3, 1.1, '#c8c2b4'); c = '#3a3a34'; bar(M, (x, -2, 1.9), (x, 1.5, 1.9), .7, c, L2(lod, 9, 6)); dome(M, x, 1.6, 1.6, [(.6, 0), (.75, .7), (.7, 1.6), (0, 2.1)], c, 8); [bar(M, (x + a, 1.2, 1.35), (x + a, 2.9, 1.3), .2, c, 5) for a in (-.45, .45)]
    return M
def wheel_(lod):
    M = new('wheel', lod); R0 = 60; zc = 67; n = L2(lod, 48, 24); W_ = '#e8eaec'; P = [(R0 * math.cos(tau * k / n), zc + R0 * math.sin(tau * k / n)) for k in range(n)]; I = [((R0 - 3.4) * math.cos(tau * k / n), zc + (R0 - 3.4) * math.sin(tau * k / n)) for k in range(n)]
    for k in range(n): a, b, c, d = P[k], P[(k + 1) % n], I[k], I[(k + 1) % n]; [bar(M, (a[0], y, a[1]), (b[0], y, b[1]), .3, W_, 4) for y in (-1.8, 1.8)]; bar(M, (c[0], 0, c[1]), (d[0], 0, d[1]), .3, W_, 4); [bar(M, (a[0], y, a[1]), (c[0], 0, c[1]), .14, W_, 3) for y in (-1.8, 1.8)]; lod < 2 and [bar(M, (a[0], y, a[1]), (d[0], 0, d[1]), .1, W_, 3) for y in (-1.8, 1.8)]
    [bar(M, (0, (3 if k % 2 else -3), zc), (I[k * n // L2(lod, 24, 12)][0], 0, I[k * n // L2(lod, 24, 12)][1]), .07, '#c8ccd0', 3) for k in range(L2(lod, 24, 12))]; bar(M, (0, -6, zc), (0, 9, zc), 1.7, W_, L2(lod, 12, 7)); [bar(M, (s * 14, 24, -2), (0, 8, zc), 1.3, W_, L2(lod, 9, 5), ) for s in (-1, 1)]; [bar(M, (s * 6, 44, -2), (0, 9, zc), .25, '#c8ccd0', 4) for s in (-1, 1)]
    m = 32; [dome(M, (R0 + 3.2) * math.cos(tau * k / m), -.0, zc + (R0 + 3.2) * math.sin(tau * k / m) - 1.9, [(1.2, 0), (2.1, .9), (2.3, 1.9), (2.1, 2.9), (1.2, 3.8), (0, 4)], '#9ab4c0' if k % 1 == 0 else W_, L2(lod, 8, 5)) for k in range(m)]; bx(M, -22, 22, 2, 14, -3, 1.2, '#c8ccd0'); return M
def glasstower(name, lod, shape, fl, cols, fin=WHITE):
    """a made-up tower: rings of its plan drawn up floor by floor, bands of glass in two or three tones"""
    M = new(name, lod); st = L2(lod, 1, 3); Z = list(range(0, fl + 1, st)); Z = Z if Z[-1] == fl else Z + [fl]; R = random.Random(fl); rng = [shape(z / fl) for z in Z]; n = len(rng[0]); tone = [R.random() for _ in range(n)]
    for (i, A), B_, z0, z1 in zip(enumerate(rng), rng[1:], Z, Z[1:]):
        for k in range(n): q = (k + 1) % n; a, b, c, d = (*A[k], z0 * 4 - (10 if i == 0 else 0)), (*A[q], z0 * 4 - (10 if i == 0 else 0)), (*B_[q], z1 * 4), (*B_[k], z1 * 4); c_ = mix(cols[0], cols[1], .55 * tone[k] + .45 * R.random()); m = lambda p, r_, t: tuple(p[j] + (r_[j] - p[j]) * t for j in range(3)); M.quad(a, b, m(b, c, .82), m(a, d, .82), c_); M.quad(m(a, d, .82), m(b, c, .82), c, d, cols[2])
    M.face([(*p, fl * 4) for p in rng[-1]], '#8a9094'); return M
def poly_(n, r, sq=1., tw=0.): return [(r * math.cos(tau * (k + .5) / n + tw), r * sq * math.sin(tau * (k + .5) / n + tw)) for k in range(n)]
city1 = lambda l: glasstower('city1', l, lambda t: [(x * (1 - .55 * t), y * (1 - .35 * t) - 6 * t) for x, y in ((-20, -16), (20, -16), (20, 16), (-20, 16))], 52, ('#5a7a8a', '#8aa8b4', '#3a4e5a'))
city2 = lambda l: glasstower('city2', l, lambda t: [(x + (5 if t > .72 and x < 0 else 0), y) for x, y in ((-17, -17), (17, -17), (17, 17), (-17, 17))], 44, ('#4a6472', '#7a96a2', '#c8ccce'))
city3 = lambda l: glasstower('city3', l, lambda t: poly_(L2(l, 14, 9), 17 + 3 * math.sin(math.pi * min(1, t * 1.1)) - 5 * t ** 4, .8, .9 * t), 36, ('#3f6a72', '#8ab4b8', '#d8dcde'))
city4 = lambda l: glasstower('city4', l, lambda t: [(x * (1 if t < .5 else .72), y * (1 if t < .78 else .7)) for x, y in ((-22, -14), (22, -14), (22, 14), (-22, 14))], 30, ('#6a7a84', '#9aaab2', '#e0dcd0'))
def bus(lod):
    M = new('bus', lod); busbody(M, 10.4, 2.5, 4.35, .32, '#b8201c', '#a01814', lod, 2); bx(M, -.95, .95, 5.2, 5.23, 2.42, 2.78, '#1e2022'); bx(M, -1.27, 1.27, -5.22, 5.22, 2.36, 2.44, '#e8e0cc'); bx(M, -1.31, -1.25, 2.6, 4.0, .4, 2.3, GLASS); return M
def cab(lod):
    M = new('cab', lod); K_ = '#16181a'; w = .87; P = [(-2.2, .35), (2.25, .35), (2.3, .85), (1.5, 1.0), (.95, 1.75), (-1.35, 1.82), (-1.95, 1.2), (-2.25, 1.05)]; [M.face([(s * w, y, z) for y, z in (P if s > 0 else P[::-1])], K_) for s in (-1, 1)]; [M.quad((-w, b, d), (w, b, d), (w, a, c), (-w, a, c), K_) for (a, c), (b, d) in zip(P, P[1:] + P[:1])]
    [cyl_x(M, s * (w - .06), y, .33, .33, .2, '#1e1f21', seg(lod, 14, 9, 6)) for s in (-1, 1) for y in (-1.4, 1.45)]
    for s in (-1, 1): Q = [(s * (w + .04), y, z) for y, z in ((-1.75, 1.18), (1.2, 1.1), (.85, 1.65), (-1.3, 1.7))]; M.face(Q if s > 0 else Q[::-1], GLASS); [bx(M, *sorted((s * (w + .03), s * (w + .07))), y - .035, y + .035, 1.1, 1.72, K_) for y in (-.95, .1)]; bx(M, s * .62 - .13, s * .62 + .13, 2.26, 2.32, .62, .84, '#f2efe0'); bx(M, s * .7 - .08, s * .7 + .08, -2.27, -2.22, .75, 1.0, '#a82a22')
    M.quad((.74, 1.5, 1.09), (-.74, 1.5, 1.09), (-.68, 1.05, 1.69), (.68, 1.05, 1.69), GLASS); bx(M, -.3, .3, .55, .75, 1.76, 1.92, '#e8a02f'); bx(M, -.35, .35, 2.26, 2.31, .5, .9, '#c8ccce'); return M
def lamp(lod): M = new('lamp', lod); I_ = '#1c1e20'; n = L2(lod, 10, 7); cyl(M, 0, 0, -.2, .5, .42, '#c8c2b4', 8); cyl(M, 0, 0, .5, 1.3, .3, I_, n, .14); [bar(M, (.3 * math.cos(a), .3 * math.sin(a), .55), (.13 * math.cos(a), .13 * math.sin(a), 1.7), .09, I_, 5) for a in (0, tau / 3, 2 * tau / 3)]; bar(M, (0, 0, 1.3), (0, 0, 4.3), .09, I_, n); [cyl(M, 0, 0, z, z + .1, .16, I_, n) for z in (2.0, 3.0, 4.0)]; cyl(M, 0, 0, 4.3, 4.45, .22, I_, n); dome(M, 0, 0, 4.45, [(.2, 0), (.36, .25), (.38, .5), (.25, .78), (.1, .9)], '#fff2cf', n); dome(M, 0, 0, 5.32, [(.16, 0), (.08, .14), (0, .3)], I_, 6); return M
def mallflag(lod): M = new('flag', lod); cyl(M, 0, 0, -.2, .6, .16, WHITE, 7); bar(M, (0, 0, .5), (0, 0, 10.4), .07, WHITE, 7); dome(M, 0, 0, 10.4, [(.14, 0), (.22, .18), (.12, .36), (0, .5)], GOLD, 7); bar(M, (0, 0, 9.9), (.0, 0, 10.0), .1, WHITE, 5); unionflag(M, .1, 0, 7.3, 3.6, 2.1, lod); return M
def sentry(lod): M = new('sentry', lod); C = '#e4e2dc'; bx(M, -.55, .55, -.5, .5, -.1, .12, '#c8c2b4'); bx(M, -.5, .5, -.45, -.38, .12, 2.3, C); [bx(M, *sorted((s * .5, s * .43)), -.45, .45, .12, 2.3, C) for s in (-1, 1)]; bx(M, -.43, .43, -.38, -.36, .12, 2.3, '#4a5054'); bx(M, -.5, .5, .38, .45, 2.0, 2.3, C); hip(M, -.55, .55, -.5, .5, 2.3, .6, .06, '#5a6468'); dome(M, 0, 0, 2.86, [(.06, 0), (.1, .1), (0, .22)], '#5a6468', 6); return M


KITS = {'brasil': ('bz', dict(acucar=acucar, irmaos=irmaos, corcovado=corcovado, calcadao=calcadao, bondinho=bondinho, quiosque=quiosque, guardasol=guardasol, posto=posto, rede=rede, vista=vista, mureta=mureta, poste=poste, mirante=mirante, paredao=paredao, placa=placa, onibus=onibus, caminhao=caminhao)),
        'britain': ('gb', dict(buttertubs=buttertubs, trig=trig, finger=finger, grid=grid, phone=phone, postbox=postbox, packhorse=packhorse, fort=fort, fold=fold, snowpole=snowpole, passing=passing, kerb=kerb, buttress=buttress, toposcope=toposcope, boat=boat, stile=stile)),
        'london': ('ld', dict(clock=clock, parliament=parliament, towerbridge=towerbridge, palace=palace, memorial=memorial, admiralty=admiralty, nelson=nelson, stpauls=stpauls, whitetower=whitetower, monument=monument, needle=needle, wheel=wheel_, city1=city1, city2=city2, city3=city3, city4=city4, redbus=bus, blackcab=cab, lamp=lamp, flag=mallflag, sentry=sentry))}


def main():
    for kit, (pre, fns) in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        K.export_lods(f'models/nextregions/{kit}.json', {f'{pre}_{n}': tuple([f(l).obj()] for l in (0, 2)) for n, f in fns.items()}, scale=50, note=f'The next regions ({kit}) — tools/blender/nextregions/nextregions3.py')


if __name__ == '__main__': main()

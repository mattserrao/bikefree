"""Landmarks of Sri Lanka's tea country and of the Bay of Kotor. [new regions 2, 22 Dec 2026] → models/nextregions/{tea,boka}.json
Same helpers, axes and rules as nextregions.py beside it: +Y is the front, a piece along the road runs along x; lettering is left blank; from general knowledge, not a survey.

  tea   te_factory (the long white and pale-green tea factory, five floors of windows), te_factory2 (a smaller silver one), te_postoffice (the red-brick post office and its clock), te_falls (Ramboda's falls, for Classic: the engine draws its own),
        te_stall (vegetables), te_teashop, te_tuktuk, te_tuktukb, te_tuktukg, te_bus (a red bus), te_weigh (the leaf shed with its scales), te_baskets (pickers with their baskets), te_shelter (a bus halt), te_kmpost, te_arch (an estate's gate posts and sign, blank),
        te_lawn (clipped hedges and a flower bed), te_boats (rowing boats on the lake), te_rows (24 × 10 m of tea, for Classic), te_lamp, te_drain (6 m of stone bank and drain)
  boka  kt_cathedral (the two-towered cathedral), kt_clock (the clock tower), kt_wall (24 m of sea wall), kt_gate (the sea gate in its wall), kt_bastion (a round corner), kt_zid (12 m of the wall that climbs the cliff), kt_kula (a small tower on it),
        kt_fort (the fortress on top), kt_chapel (the chapel half way), kt_quay (30 m of quay), kt_ship (a cruise ship, 290 m), kt_yacht (a sailing boat), kt_boat, kt_austro (a ruined Austrian battery), kt_stall (ham, cheese and honey), kt_stog (a haystack on its pole),
        kt_table (a stone table under a tree's ring), kt_telescope (the look-out's rail and telescope), kt_kilometar (an old stone marker), kt_car (a small old hatchback), kt_oleander (tubs in flower), kt_well (a cistern's head)

    python3 tools/blender/nextregions/nextregions_w2b.py [kit]
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nextregions import *
from nextregions import K, tau, new, mix, dim, rock, boulders, wall, parasol, archwall, courses
from nextregions2 import cyl_x, L2, fern
from nextregions3 import busbody, boat as _boat
PEOPLE = {}      # piece → [[x, y (up), z, degrees, 's' | 'c'], …] in the game's axes (z = −y here), added to the kit after it is written: the game's own figures stand there


def panes(M, x0, x1, Y, z0, z1, n, col, frame, s=1, share=.7, bars=1, sill=None):
    """a row of n windows on the wall y = Y that faces s: a pane, its frame's cross, a sill"""
    w = (x1 - x0) / n
    for i in range(n):
        a = x0 + w * (i + .5 - share / 2); b = a + w * share; P = [(a, Y + s * .03, z0), (b, Y + s * .03, z0), (b, Y + s * .03, z1), (a, Y + s * .03, z1)]; M.face(P if s < 0 else P[::-1], col)
        if bars: [bx(M, *sorted((q - .04, q + .04)), *sorted((Y + s * .03, Y + s * .07)), z0, z1, frame, ('b', 't')) for q in [a + (b - a) * k / (bars + 1) for k in range(1, bars + 1)]]; bx(M, a, b, *sorted((Y + s * .03, Y + s * .07)), (z0 + z1) / 2 - .04, (z0 + z1) / 2 + .04, frame, ('e', 'w'))
        if sill: bx(M, a - .08, b + .08, *sorted((Y, Y + s * .12)), z0 - .12, z0, sill, ('b',))
def panes_x(M, y0, y1, X, z0, z1, n, col, frame, s=1, share=.7):
    w = (y1 - y0) / n
    for i in range(n): a = y0 + w * (i + .5 - share / 2); b = a + w * share; P = [(X + s * .03, a, z0), (X + s * .03, b, z0), (X + s * .03, b, z1), (X + s * .03, a, z1)]; M.face(P if s > 0 else P[::-1], col); bx(M, *sorted((X + s * .03, X + s * .07)), (a + b) / 2 - .04, (a + b) / 2 + .04, z0, z1, frame, ('b', 't'))
def ribs(M, x0, x1, y0, y1, z0, z1, col, step, r=.05):
    """the ribs of an iron roof down one slope"""
    n = max(1, round((x1 - x0) / step)); [bar(M, (x0 + (x1 - x0) * (i + .5) / n, y0, z0), (x0 + (x1 - x0) * (i + .5) / n, y1, z1), r, col, 3) for i in range(n)]

# ------------------------------------------------------------------ Sri Lanka's tea country
CREAM, MINT, TINR, TIND, BANDG = '#eef0e6', '#bcd6bf', '#9aa8a2', '#7f8e88', '#5f8f74'
def factoryblock(M, x0, x1, y0, y1, fl, fh, lod, wallc, bandc, roofc, nx, ny, rise=3.4):
    """a tea factory: floors of windows between pale bands, an iron roof, its ridge of vents"""
    H = fl * fh; bx(M, x0, x1, y0, y1, -3, H, wallc)
    for f in range(fl):
        z = f * fh; [bx(M, x0 - .06, x1 + .06, Y - .06, Y + .06, z + fh - .42, z + fh - .08, bandc) for Y in (y0, y1)]; [bx(M, X - .06, X + .06, y0, y1, z + fh - .42, z + fh - .08, bandc) for X in (x0, x1)]; b = L2(lod, 1, 0)
        panes(M, x0 + .5, x1 - .5, y1, z + .95, z + fh - .62, nx, '#3f5a62', WHITE, 1, .66, b, None); panes(M, x0 + .5, x1 - .5, y0, z + .95, z + fh - .62, L2(lod, nx // 2, nx // 3), '#3f5a62', WHITE, -1, .66, 0); [panes_x(M, y0 + .5, y1 - .5, X, z + .95, z + fh - .62, ny, '#3f5a62', WHITE, s, .6) for X, s in ((x0, -1), (x1, 1))]
    gable(M, x0, x1, y0, y1, H, rise, .7, roofc, wallc, 'x'); m = (y0 + y1) / 2; k = L2(lod, 2.0, 6.0); [ribs(M, x0 - .6, x1 + .6, m, Y, H + rise + .2, H - .1, dim(roofc, 1.14), k) for Y in (y0 - .7, y1 + .7)]
    bx(M, x0 + 5, x1 - 5, m - 1.1, m + 1.1, H + rise - .5, H + rise + 1.0, dim(wallc, .9)); gable(M, x0 + 4.6, x1 - 4.6, m - 1.4, m + 1.4, H + rise + 1.0, .7, .2, roofc, wallc, 'x'); panes(M, x0 + 5.3, x1 - 5.3, m + 1.1, H + rise + .1, H + rise + .8, L2(lod, 16, 6), '#4a5a58', WHITE, 1, .8, 0)
def factory(lod):
    M = new('factory', lod); factoryblock(M, -30, 30, -8, 8, 4, 3.5, lod, CREAM, MINT, TINR, 22, 5)
    bx(M, -44, -30, -7, 6, -3, 7.0, CREAM); panes(M, -43.5, -30.5, 6, 1.0, 2.9, 5, '#3f5a62', WHITE, 1, .66, L2(lod, 1, 0)); panes(M, -43.5, -30.5, 6, 4.5, 6.3, 5, '#3f5a62', WHITE, 1, .66, L2(lod, 1, 0)); bx(M, -44.06, -30, 5.94, 6.06, 3.1, 3.5, MINT); gable(M, -44, -30, -7, 6, 7.0, 2.6, .5, TINR, CREAM, 'x')
    bx(M, -7, 7, 8, 12.5, -2, 4.0, CREAM); bx(M, -7.5, 7.5, 8, 13, 4.0, 4.35, BANDG); bx(M, -2.2, 2.2, 12.5, 12.56, .1, 3.0, '#4a6a58'); panes(M, -6.8, -2.6, 12.5, 1.0, 3.0, 2, '#3f5a62', WHITE, 1, .7, 1); panes(M, 2.6, 6.8, 12.5, 1.0, 3.0, 2, '#3f5a62', WHITE, 1, .7, 1)
    bx(M, -13, 13, 8.06, 8.2, 14.1, 15.6, BANDG); n = seg(lod, 12, 8, 6); cyl(M, 34, -4, -2, 19, 1.0, '#b87a5a', n, .75); cyl(M, 34, -4, 19, 19.6, 1.0, '#8a5a44', n); bx(M, 31, 39, -9, 1, -3, 4.4, dim(CREAM, .95)); gable(M, 31, 39, -9, 1, 4.4, 1.8, .4, TIND, CREAM, 'x')
    bx(M, -30, 30, 8, 26, -3, .05, '#a8a296'); [bx(M, x - .15, x + .15, 25.7, 26, 0, 1.1, WHITE) for x in range(-28, 29, 4)]; [bar(M, (-28, 25.85, z), (28, 25.85, z), .05, WHITE, 4) for z in (.5, .95)]; return M
def factory2(lod):
    M = new('factory2', lod); factoryblock(M, -18, 18, -6, 6, 3, 3.3, lod, '#d9e2dc', '#8fb09a', '#a8b4b0', 13, 4, 2.8); bx(M, 18, 27, -6, 4, -3, 4.2, '#d9e2dc'); gable(M, 18, 27, -6, 4, 4.2, 1.8, .4, '#8a5a48', '#d9e2dc', 'x'); panes(M, 18.4, 26.6, 4, 1.0, 2.9, 3, '#3f5a62', WHITE, 1, .7, 1); bx(M, -2, 2, 6, 6.06, 0, 3.0, '#4a6a58'); bx(M, -3, 3, 6, 8.4, 3.1, 3.3, '#8fb09a'); [bar(M, (s * 2.8, 8.2, -1), (s * 2.8, 8.2, 3.1), .08, WHITE, 6) for s in (-1, 1)]; n = seg(lod, 10, 7, 5); cyl(M, 23, -3, 4, 13, .6, '#8a8e8c', n, .5); return M
PINKB, PINKD, TRIM = '#b4523f', '#8f3f32', '#ece4d4'
def postoffice(lod):
    """red brick and white trim, two floors, steep roofs of flat tiles, a square clock tower with a spire over the door"""
    M = new('postoffice', lod); H = 6.6; bx(M, -13, 13, -9, 0, -2, H, PINKB); bx(M, -13.1, 13.1, -9.1, .1, 3.2, 3.45, TRIM); bx(M, -13.1, 13.1, -9.1, .1, -2, .5, '#8a8478'); gable(M, -13, 13, -9, 0, H, 4.6, .5, '#9a4a38', PINKB, 'x')
    b = L2(lod, 2, 0); [(panes(M, a, c, 0, z, z + 1.7, n, '#33464e', TRIM, 1, .6, b, TRIM)) for a, c, n in ((-12.4, -5.6, 4), (5.6, 12.4, 4)) for z in (1.1, 4.3)]; panes(M, -12, 12, -9, 1.1, 2.8, 8, '#33464e', TRIM, -1, .5, 0); panes(M, -12, 12, -9, 4.3, 5.9, 8, '#33464e', TRIM, -1, .5, 0); [panes_x(M, -8.6, -.4, X, z, z + 1.6, 3, '#33464e', TRIM, s, .5) for X, s in ((-13, -1), (13, 1)) for z in (1.1, 4.3)]
    for x in (-9, 9): bx(M, x - 2.9, x + 2.9, 0, 1.2, -2, H, PINKB); bx(M, x - 3.0, x + 3.0, 0, 1.3, 3.2, 3.45, TRIM); panes(M, x - 2.6, x + 2.6, 1.2, 1.1, 2.8, 3, '#33464e', TRIM, 1, .7, b, TRIM); panes(M, x - 2.6, x + 2.6, 1.2, 4.3, 5.9, 3, '#33464e', TRIM, 1, .7, b, TRIM); gable(M, x - 2.9, x + 2.9, -4.5, 1.2, H, 3.3, .35, '#9a4a38', TRIM, 'y'); [bar(M, (x + s * 2.6, 1.25, H + .1), (x, 1.25, H + 3.0), .1, PINKD, 4) for s in (-1, 1)]; bar(M, (x, 1.25, H), (x, 1.25, H + 3.0), .09, PINKD, 4)
    # the tower
    t = 2.1; bx(M, -t, t, -2.6, 1.6, -2, 12.6, PINKB); [bx(M, -t - .1, t + .1, -2.7, 1.7, z, z + .25, TRIM) for z in (3.2, 6.6, 9.3, 12.4)]; [bx(M, sx * t - .22, sx * t + .22, (-.5 + sy * 2.1) - .22, (-.5 + sy * 2.1) + .22, .5, 12.4, TRIM) for sx in (-1, 1) for sy in (-1, 1)] if lod < 2 else None
    n = seg(lod, 18, 12, 8)
    for s, Y in ((1, 1.6), (-1, -2.6)): D = [(1.25 * math.cos(tau * k / n), Y + s * .12, 10.95 + 1.25 * math.sin(tau * k / n)) for k in range(n)]; R_ = [(1.5 * math.cos(tau * k / n), Y + s * .08, 10.95 + 1.5 * math.sin(tau * k / n)) for k in range(n)]; M.face(R_ if s < 0 else R_[::-1], PINKD); M.face(D if s < 0 else D[::-1], '#f6f2e6'); bar(M, (0, Y + s * .16, 10.95), (.55, Y + s * .16, 11.5), .05, '#1e2022', 4); bar(M, (0, Y + s * .16, 10.95), (-.25, Y + s * .16, 11.95), .04, '#1e2022', 4)
    for s, X in ((1, t), (-1, -t)): D = [(X + s * .12, -.5 + 1.25 * math.cos(tau * k / n), 10.95 + 1.25 * math.sin(tau * k / n)) for k in range(n)]; M.face(D if s > 0 else D[::-1], '#f6f2e6'); bar(M, (X + s * .16, -.5, 10.95), (X + s * .16, .05, 11.5), .05, '#1e2022', 4)
    hip(M, -t, t, -2.6, 1.6, 12.65, 5.2, .5, '#8a4434'); bar(M, (0, -.5, 17.7), (0, -.5, 19.4), .05, IRON, 5); bx(M, -1.1, 1.1, 1.6, 1.66, .3, 2.9, '#4a3428'); bx(M, -1.5, 1.5, 1.6, 2.4, 2.95, 3.2, TRIM); bx(M, -1.7, 1.7, 1.6, 3.0, -2, .28, '#a8a094'); panes(M, -1.4, 1.4, 1.6, 4.4, 6.0, 2, '#33464e', TRIM, 1, .7, b, TRIM); panes(M, -1.0, 1.0, 1.6, 7.3, 8.8, 1, '#33464e', TRIM, 1, .7, b, TRIM)
    [bx(M, x - .5, x + .5, -6.6, -5.6, H + 2, H + 6.2, PINKB) for x in (-6, 6)]; [bx(M, x - .6, x + .6, -6.7, -5.5, H + 6.2, H + 6.45, TRIM) for x in (-6, 6)]; bx(M, 4.2, 4.75, 2.6, 3.15, -.3, 1.5, '#b8201c'); cyl(M, 4.475, 2.875, 1.5, 1.72, .36, '#b8201c', 8, .1); return M
def falls_(lod):
    """Ramboda's falls for Classic: a dark wet cliff in steps, the water white down its middle"""
    M = new('falls', lod); R = random.Random(8); nx, nz = L2(lod, (30, 22), (16, 12)); W, H = 74, 78; cols = ('#5a5a4c', '#4c5044', '#66644f', '#3f5a30', '#4a6a36')
    y = lambda x, z: -(z / H) ** 1.4 * 22 - 10 * max(0, abs(x) / (W / 2) - .55) ** 1.5 * 2 + 2.2 * math.sin(x * .3 + z * .13) + 1.6 * math.sin(z * .55 + x * .1); top = lambda x: H * (1 - .38 * (abs(x) / (W / 2)) ** 2)
    P = [[(-W / 2 + W * i / nx, y(-W / 2 + W * i / nx, top(-W / 2 + W * i / nx) * j / nz), -6 + (top(-W / 2 + W * i / nx) + 6) * j / nz) for i in range(nx + 1)] for j in range(nz + 1)]
    for j in range(nz):
        for i in range(nx): x = abs(P[j][i][0]); c = R.choice(cols[:3] if x < 11 or R.random() < .45 else cols[3:]); M.quad(P[j][i + 1], P[j][i], P[j + 1][i], P[j + 1][i + 1], dim(c, R.uniform(.85, 1.1)))
    [M.quad(P[nz][i + 1], P[nz][i], (P[nz][i][0], P[nz][i][1] - 26, P[nz][i][2] - 8), (P[nz][i + 1][0], P[nz][i + 1][1] - 26, P[nz][i + 1][2] - 8), '#4a6a36') for i in range(nx)]
    w = lambda z: 2.6 + 2.6 * (1 - z / H) + .5 * math.sin(z * .4); N = L2(lod, 26, 12); Z = [(H - 1) * k / N for k in range(N + 1)]
    for a, b in zip(Z, Z[1:]):
        for s0, s1, c in ((-1, -.4, '#dfe8ea'), (-.4, .35, '#f6fafa'), (.35, 1, '#e4ecee')): M.quad((s1 * w(a), y(0, a) + 1.5, a), (s0 * w(a), y(0, a) + 1.5, a), (s0 * w(b), y(0, b) + 1.5, b), (s1 * w(b), y(0, b) + 1.5, b), c)
    boulders(M, [(R.uniform(-14, 14), R.uniform(3, 9), R.uniform(1, 2.6)) for _ in range(L2(lod, 14, 6))], cols[:3], 3, lod, -1); return M
VEG = (('#d8622a', .11), ('#c8302a', .10), ('#e8e4d8', .11), ('#5a8a2e', .13), ('#8a3a6a', .11), ('#e0b83a', .10), ('#3f7a34', .12))
def stall(lod):
    """the vegetable stall: leeks, carrots, beets, cabbages and strawberries in heaps on a stepped counter, under blue sheet"""
    M = new('stall', lod); R = random.Random(5); [bar(M, (x, y, -.2), (x, y, h), .05, '#8a6a4a', 5) for x in (-2.6, 0, 2.6) for y, h in ((-1.6, 2.35), (1.1, 2.75))]; M.quad((-2.9, 1.5, 2.72), (2.9, 1.5, 2.72), (2.9, -1.9, 2.3), (-2.9, -1.9, 2.3), '#3a74a8'); M.quad((-2.9, -1.9, 2.29), (2.9, -1.9, 2.29), (2.9, 1.5, 2.71), (-2.9, 1.5, 2.71), '#2f5f8c')
    for j, (y, z) in enumerate(((.7, .55), (.05, .85), (-.6, 1.15))):
        bx(M, -2.6, 2.6, y - .32, y + .32, z - .5, z, '#9a7a54'); n = 7
        for i in range(n):
            x = -2.25 + 4.5 * i / (n - 1); c, r = VEG[(i * 3 + j * 2) % 7]; bx(M, x - .33, x + .33, y - .28, y + .28, z, z + .07, '#b08a5a')
            for q in range(L2(lod, 6, 1)): a, b_ = R.uniform(-.2, .2), R.uniform(-.16, .16); rr = r * (1 if lod < 2 else 2.2); dome(M, x + (a if lod < 2 else 0), y + (b_ if lod < 2 else 0), z + .07 + (.1 if q > 3 else 0), [(rr, 0), (rr * .8, rr), (0, rr * 1.5)], dim(c, R.uniform(.85, 1.1)), 5)
    [bar(M, (-2.2 + .5 * i, 1.0, 2.6), (-2.2 + .5 * i, 1.0, 2.0), .07, ('#6a9a3a', '#e8e4d8')[i % 2], 4) for i in range(9)] if lod < 2 else None; bx(M, 1.6, 2.4, -1.6, -1.0, -.1, .5, '#4a6a8a'); return M
PEOPLE['te_stall'] = [[-.8, 0, 1.35, 0, 's'], [1.2, 0, 1.35, 0, 's'], [.3, 0, -1.9, 180, 's']]
def teashop(lod):
    """a roadside tea shop: green boards, an iron roof, a counter with urns, benches"""
    M = new('teashop', lod); G_ = '#5f9a78'; bx(M, -3, 3, -4, -.8, -.6, 2.8, G_); bx(M, -3.05, 3.05, -4.05, -.75, -.6, .3, '#8a4a3a'); [bx(M, *sorted((s * 3, s * 2.85)), -.8, 1.0, -.5, 1.0, G_) for s in (-1, 1)]; bx(M, -2.85, 2.85, .75, 1.0, -.5, 1.0, '#e8e2d0'); bx(M, -3, 3, .6, 1.15, 1.0, 1.08, '#8a6a48'); [bar(M, (s * 2.9, .95, 1), (s * 2.9, .95, 2.75), .06, WHITE, 5) for s in (-1, 1)]
    M.quad((-3.5, 1.9, 2.65), (3.5, 1.9, 2.65), (3.5, -4.4, 3.3), (-3.5, -4.4, 3.3), '#a4aca8'); M.quad((-3.5, -4.4, 3.27), (3.5, -4.4, 3.27), (3.5, 1.9, 2.62), (-3.5, 1.9, 2.62), '#5f6a66'); lod < 2 and [bar(M, (x, 1.9, 2.67), (x, -4.4, 3.32), .035, '#c0c8c4', 3) for x in [-3.3 + .55 * i for i in range(13)]]; bx(M, -2.9, 2.9, 1.86, 1.95, 2.75, 3.5, '#b8322a'); bx(M, -.9, .9, -.8, -.76, .3, 2.3, '#2f3a34')
    n = seg(lod, 9, 7, 5); [cyl(M, x, .85, 1.08, 1.55, .17, '#c8ccce', n) for x in (-1.6, -1.1)]; [dome(M, x, .85, 1.08, [(.13, 0), (.14, .2), (.05, .26), (0, .28)], c, 6) for x, c in ((.2, '#c8783a'), (.6, '#e0b83a'), (1.0, '#c8302a'), (1.4, '#e8e4d8'))]; [(bx(M, x - .9, x + .9, 2.5, 2.85, .4, .46, '#8a6a48'), [bx(M, x + s * .7 - .04, x + s * .7 + .04, 2.55, 2.8, -.3, .4, '#6a5038') for s in (-1, 1)]) for x in (-1.7, 1.7)]; return M
PEOPLE['te_teashop'] = [[.6, 0, .1, 0, 's'], [-1.9, 0, -2.6, 0, 'c'], [1.5, 0, -2.6, 0, 'c']]
def tuk(name, lod, col):
    """the three-wheeler: a round nose, a black hood, open sides"""
    M = new(name, lod); w = .62; D_ = '#1c1e20'; P = [(-1.35, .35), (1.05, .35), (1.3, .62), (1.22, .95), (.95, 1.05), (.35, .75), (-.25, .75), (-.3, 1.05), (-1.3, 1.05)]
    for s in (-1, 1): Q = [(s * w, y, z) for y, z in P]; M.face(Q if s > 0 else Q[::-1], col)
    for (a, c), (b, d) in zip(P, P[1:] + P[:1]): M.quad((-w, b, d), (w, b, d), (w, a, c), (-w, a, c), col)
    T = [(-1.38, 1.0), (-1.42, 1.45), (-1.2, 1.78), (-.2, 1.88), (.75, 1.82), (.98, 1.68)]
    for (a, c), (b, d) in zip(T, T[1:]): M.quad((w + .04, a, c), (w + .04, b, d), (-w - .04, b, d), (-w - .04, a, c), D_); M.quad((-w, a + .02, c - .05), (-w, b + .02, d - .05), (w, b + .02, d - .05), (w, a + .02, c - .05), '#3a3c3e')
    M.quad((-w * .95, .98, 1.02), (w * .95, .98, 1.02), (w * .9, .9, 1.68), (-w * .9, .9, 1.68), GLASS); M.quad((w * .95, .97, 1.02), (-w * .95, .97, 1.02), (-w * .9, .89, 1.68), (w * .9, .89, 1.68), GLASS); [bar(M, (s * w, .97, 1.0), (s * w * .97, .92, 1.75), .03, D_, 4) for s in (-1, 1)]; [bar(M, (s * w, -.35, 1.0), (s * w, -.35, 1.82), .03, D_, 4) for s in (-1, 1)]
    bx(M, -w + .05, w - .05, -1.2, -.6, .75, .95, '#2a2624'); bx(M, -w + .05, w - .05, -1.28, -1.12, .95, 1.5, '#2a2624'); bx(M, -.25, .25, 0, .35, .75, .92, '#2a2624'); n = seg(lod, 12, 8, 6); [cyl_x(M, x, y, .24, .24, .12, '#1e1f21', n) for x, y in ((-.55, -.85), (.55, -.85), (0, 1.0))]; bx(M, -.2, .2, .75, 1.28, .3, .5, col); [cyl(M, s * .28, 1.24, .68, .7, .09, '#f4f0dc', 6) for s in (-1, 1)]; bx(M, -.24, .24, 1.29, 1.33, .72, .86, '#f4f0dc'); bx(M, -.3, .3, -1.42, -1.38, .45, .6, '#e8c83a'); return M
tuktuk, tuktukb, tuktukg = (lambda l: tuk('tuktuk', l, '#c0281f')), (lambda l: tuk('tuktukb', l, '#2458a4')), (lambda l: tuk('tuktukg', l, '#2f8a4a'))
def redbus(lod): M = new('bus', lod); busbody(M, 10.6, 2.5, 3.1, .4, '#b8201c', '#e8e0cc', lod, 1); bx(M, -1.0, 1.0, -4, 3, 3.1, 3.3, '#c8ccce'); [bar(M, (s * 1.0, y, 3.3), (s * 1.0, y, 3.55), .03, '#c8ccce', 4) for s in (-1, 1) for y in (-4, -1.6, .8, 3)]; bx(M, -1.05, 1.05, 5.3, 5.36, 2.5, 2.85, '#f2efe0'); return M
def weigh(lod):
    """the leaf shed: a roof on posts, the scales, sacks and baskets of green leaf"""
    M = new('weigh', lod); [bar(M, (x, y, -.4), (x, y, 2.7), .08, '#7a5a3c', 6) for x in (-3, 0, 3) for y in (-1.7, 1.7)]; gable(M, -3.2, 3.2, -1.9, 1.9, 2.7, 1.2, .5, '#9aa8a2', None, 'x'); bx(M, -3.2, 3.2, -1.9, 1.9, -.5, .08, '#a8a094'); bar(M, (-1, 0, 3.3), (-1, 0, 2.2), .03, IRON, 4); cyl(M, -1, .02, 1.9, 2.2, .18, '#c8ccce', 10); R = random.Random(3)
    for x, y in ((1.0, .4), (1.7, -.3), (2.3, .5), (.6, -.6)): dome(M, x, y, .08, [(.34, 0), (.42, .35), (.36, .7)], '#c8b48a', seg(lod, 9, 7, 5)); dome(M, x, y, .7, [(.36, 0), (.3, .18), (0, .3)], '#7a9a34', seg(lod, 9, 7, 5))
    bx(M, -2.8, -1.8, -1.2, .6, .08, .85, '#8a6a48'); dome(M, -2.3, -.3, .85, [(.5, 0), (.4, .25), (0, .42)], '#86a83a', 9); return M
PEOPLE['te_weigh'] = [[-1.2, .08, -.9, 0, 's'], [.2, .08, -1.3, 200, 's'], [2.2, .08, 1.2, 120, 's']]
def baskets(lod):
    """a halt among the tea: pickers' baskets of green leaf set down in a row, a water can, a stick to keep the table level"""
    M = new('baskets', lod); n = seg(lod, 12, 8, 6)
    for i, (x, y) in enumerate(((-1.9, .1), (-.9, -.15), (.2, .15), (1.3, -.05))): z = 0; dome(M, x, y, z, [(.24, 0), (.30, .25), (.35, .62)], '#a8824e', n); cyl(M, x, y, z + .6, z + .66, .37, '#8a6a3c', n); dome(M, x, y, z + .64, [(.34, 0), (.26, .14), (0, .24)], ('#86a83a', '#7a9c34', '#94b444')[i % 3], n); lod < 2 and [cyl(M, x, y, z + h, z + h + .03, .27 + h * .13, '#7a5c34', n) for h in (.15, .3, .45)]
    cyl(M, 2.1, .2, 0, .42, .15, '#3a6a9a', 8); bar(M, (-2.6, .3, .1), (2.4, .5, .16), .02, '#c8b48a', 4); return M
PEOPLE['te_baskets'] = [[-1.6, 0, -.9, 20, 's'], [-.3, 0, .9, 170, 's'], [1.1, 0, -.8, -30, 's'], [2.6, 0, .7, 200, 's']]
def shelter(lod): M = new('shelter', lod); bx(M, -2.2, 2.2, -1.5, -1.35, -.4, 2.5, '#e8e2d0'); [bx(M, *sorted((s * 2.2, s * 2.05)), -1.5, .6, -.4, 2.5, '#e8e2d0') for s in (-1, 1)]; bx(M, -2.5, 2.5, -1.8, 1.0, 2.5, 2.68, '#b8322a'); bx(M, -2.0, 2.0, -1.35, -.9, .4, .5, '#8a6a48'); bx(M, -2.2, 2.2, -1.5, .6, -.4, .06, '#b0aa9c'); bx(M, -2.21, 2.21, -1.36, -1.33, -.1, .9, '#4a8a6a'); return M
PEOPLE['te_shelter'] = [[-.9, .06, 1.0, 0, 'c'], [.8, .06, .2, 20, 's']]
def kmpost(lod): M = new('kmpost', lod); bx(M, -.2, .2, -.12, .12, -.3, .75, '#f2efe6'); cyl(M, 0, 0, .75, .8, .18, '#f2efe6', 8); bx(M, -.2, .2, .12, .13, .45, .7, '#e0b83a'); return M
def arch_(lod):
    M = new('arch', lod)      # an estate's gate posts and the board between: blank
    for s in (-1, 1): bx(M, s * 4 - .45, s * 4 + .45, -.45, .45, -.6, 2.6, '#eee8da'); bx(M, s * 4 - .55, s * 4 + .55, -.55, .55, 2.6, 2.8, '#5f8f74'); dome(M, s * 4, 0, 2.8, [(.25, 0), (.36, .3), (.2, .6), (0, .7)], '#eee8da', seg(lod, 10, 8, 6)); wall(M, *sorted((s * 4.5, s * 8.5)), -.25, .25, -.5, .8, ('#a8a094', '#9a9284', '#b4ac9e'), 4 + s, .6, 3)
    bx(M, -3.6, 3.6, -.06, .06, 2.9, 3.8, '#2f6a4a'); bx(M, -3.45, 3.45, -.08, .08, 3.0, 3.7, '#e8e2ce'); [bar(M, (s * 3.7, 0, 2.6), (s * 3.7, 0, 3.8), .06, '#2f6a4a', 5) for s in (-1, 1)]; return M
def lawn(lod):
    """a hill-station garden's edge: hedges clipped square, a round bed in flower, a white bench"""
    M = new('lawn', lod); R = random.Random(9); H_ = ('#48702f', '#52803a', '#3f6428')
    def hedge(x0, x1, y0, y1, h): bx(M, x0, x1, y0, y1, -.3, h, H_[0]); [(lambda x, y: dome(M, x, y, h - .05, [(.16, 0), (.1, .08), (0, .11)], R.choice(H_), 5))(R.uniform(x0, x1), R.uniform(y0, y1)) for _ in range(L2(lod, int((x1 - x0) * (y1 - y0) * 12), 0))]
    hedge(-7, 7, -3.6, -2.8, 1.3); hedge(-7, -6.2, -2.8, 2.6, .9); hedge(6.2, 7, -2.8, 2.6, .9); [dome(M, x, -3.2, 1.25, [(.7, 0), (.75, .5), (.5, 1.0), (0, 1.3)], H_[1], seg(lod, 12, 9, 6)) for x in (-6.6, 0, 6.6)]
    cyl(M, 0, 0, -.2, .18, 2.0, '#a8a094', seg(lod, 18, 12, 8)); dome(M, 0, 0, .18, [(1.8, 0), (1.3, .22), (0, .4)], '#4a6a30', seg(lod, 16, 10, 7))
    for k in range(L2(lod, 70, 14)): a, r = R.uniform(0, tau), 1.7 * math.sqrt(R.random()); dome(M, r * math.cos(a), r * math.sin(a), .22 + .35 * (1 - r / 1.8), [(.12, 0), (.09, .1), (0, .13)], ('#d8425a', '#e8b83a', '#f2eee4', '#c8568a')[int(r * 2.3) % 4], 5)
    for x in (-4.2, 4.2): bx(M, x - .8, x + .8, -1.9, -1.5, .42, .48, WHITE); bx(M, x - .8, x + .8, -1.95, -1.9, .5, .95, WHITE); [bx(M, x + s * .7 - .04, x + s * .7 + .04, -1.9, -1.5, -.2, .42, WHITE) for s in (-1, 1)]
    return M
def rowboats(lod):
    M = new('boats', lod); n = L2(lod, 8, 4)
    for i, (x, y, c) in enumerate(((-4, 0, '#c8402f'), (0, 1.2, '#2f6aa8'), (4.2, -.4, '#e0b83a'), (8, .8, '#3f8a5a'))):
        w = lambda t: .72 * (1 - abs(t) ** 2.6); T = [-1 + 2 * k / n for k in range(n + 1)]
        for a, b in zip(T, T[1:]):
            for s in (-1, 1): q = [(x + s * w(a), y + a * 2.1, .42 + .1 * a * a), (x + s * w(b), y + b * 2.1, .42 + .1 * b * b), (x + s * w(b) * .55, y + b * 1.9, -.12), (x + s * w(a) * .55, y + a * 1.9, -.12)]; M.face(q[::-1] if s > 0 else q, c); M.face(q if s > 0 else q[::-1], '#e8e2d0')
            M.quad((x - w(a) * .6, y + a * 1.9, -.02), (x + w(a) * .6, y + a * 1.9, -.02), (x + w(b) * .6, y + b * 1.9, -.02), (x - w(b) * .6, y + b * 1.9, -.02), '#c8b48a')
        [bx(M, x - .6, x + .6, y + q - .13, y + q + .13, .24, .3, '#8a6a48') for q in (-.8, .3)]
    return M
def rows(lod):
    """tea for Classic: eight rows along x, rounded tops"""
    M = new('rows', lod); R = random.Random(4); n = L2(lod, 12, 4); G_ = ('#6f962e', '#7ba436', '#628826', '#88ae40')
    for j in range(8):
        y = -4.55 + 1.3 * j; prev = None
        for i in range(n + 1):
            x = -12 + 24 * i / n; k = R.uniform(.9, 1.08); q = [(x, y - .56, -.5), (x, y - .52, .45 * k), (x, y - .3, .78 * k), (x, y + .3, .78 * k), (x, y + .52, .45 * k), (x, y + .56, -.5)]
            if prev: [M.quad(prev[a], q[a], q[a + 1], prev[a + 1], dim(R.choice(G_), .75 if a in (0, 4) else 1)) for a in range(5)]
            else: M.face(q, G_[2])
            prev = q
        M.face(prev[::-1], G_[2])
    return M
def lamp_(lod): M = new('lamp', lod); I_ = '#2f4a3c'; n = seg(lod, 8, 6, 5); cyl(M, 0, 0, -.2, .5, .17, I_, n, .1); bar(M, (0, 0, .5), (0, 0, 3.6), .055, I_, n); [bar(M, (0, 0, 3.4), (s * .5, 0, 3.75), .03, I_, 4) for s in (-1, 1)]; [(dome(M, s * .5, 0, 3.55, [(.08, 0), (.19, .18), (.15, .36), (0, .44)], '#fff2cf', n), cyl(M, s * .5, 0, 3.97, 4.03, .14, I_, n)) for s in (-1, 1)]; return M
def drain(lod): M = new('drain', lod); wall(M, -3, 3, -.5, 0, -.6, 1.15, ('#8f8a7c', '#7f7a6c', '#9a9484', '#6f7a5a'), 6, .62, L2(lod, 4, 2)); R = random.Random(2); lod < 2 and [fern(M, R.uniform(-2.8, 2.8), -.25, 1.1, R.uniform(.35, .6), lod, R) for _ in range(5)]; bx(M, -3, 3, 0, .5, -.6, -.12, '#8a857a'); return M

# ------------------------------------------------------------------ the Bay of Kotor
HON, HON_D, HON_L, ROOF_, KAR, KAR_D = '#c2bbab', '#a8a192', '#d6d0c2', '#b0603f', '#bdb8aa', '#a09a8c'
def rosette(M, x, Y, z, r, lod, s=1):
    n = seg(lod, 18, 12, 8); D = [(x + r * math.cos(tau * k / n), Y + s * .06, z + r * math.sin(tau * k / n)) for k in range(n)]; F = [(x + r * 1.25 * math.cos(tau * k / n), Y + s * .03, z + r * 1.25 * math.sin(tau * k / n)) for k in range(n)]; M.face(F if s < 0 else F[::-1], HON_L); M.face(D if s < 0 else D[::-1], '#2a2e34'); lod < 2 and [bar(M, (x, Y + s * .1, z), (x + r * math.cos(tau * k / 8), Y + s * .1, z + r * math.sin(tau * k / 8)), .05, HON_L, 4) for k in range(8)]
def arched(M, x, Y, z, w, h, lod, col='#2a2622', frame=HON_L, s=1):
    n = L2(lod, 8, 4); r = w / 2
    for q, c, k in ((.18, frame, .03), (0, col, .06)): P = [(x - r - q, Y + s * k, z), (x + r + q, Y + s * k, z)] + [(x + (r + q) * math.cos(math.pi * i / n), Y + s * k, z + h - r + (r + q) * math.sin(math.pi * i / n)) for i in range(n + 1)]; M.face(P[::-1] if s > 0 else P, c)
def cathedral(lod):
    """two square towers joined by an arch over the door, a rose window behind it, a long nave, an apse"""
    M = new('cathedral', lod)
    for sx in (-1, 1):
        x = sx * 6.4; w = 2.9; bx(M, x - w, x + w, -6, 0, -2, 25, HON); [bx(M, x - w - .12, x + w + .12, -6.12, .12, z, z + .28, HON_L) for z in (6.5, 12.5, 18.5, 24.8)]; courses(M, x - w, x + w, 0, .5, 24, HON_D, lod, 1.6)
        for z in (8.4, 14.4): arched(M, x, 0, z, 1.0, 2.6, lod)
        [arched(M, x + q, 0, 20.0, 1.3, 3.4, lod) for q in (-1.2, 1.2)]; [arched(M, x + q, -6, 20.0, 1.3, 3.4, lod, s=-1) for q in (-1.2, 1.2)]
        for X, s in ((x - w, -1), (x + w, 1)):
            for y in (-4.2, -1.8): P = [(X + s * .05, y - .65, 20), (X + s * .05, y + .65, 20), (X + s * .05, y + .65, 22.8), (X + s * .05, y, 23.4), (X + s * .05, y - .65, 22.8)]; M.face(P if s > 0 else P[::-1], '#2a2622')
        hip(M, x - w, x + w, -6, 0, 25.1, 3.2, .3, ROOF_); n = seg(lod, 8, 6, 5); cyl(M, x, -3, 28.2, 28.8, .25, HON_L, n); bar(M, (x, -3, 28.8), (x, -3, 30.2), .05, IRON, 4)
    archwall(M, -3.5, 3.5, -5.6, -.6, 0, 11.5, 5.0, 4.6, HON, lod, HON_D); bx(M, -3.7, 3.7, -5.8, -.4, 11.5, 11.8, HON_L); [bx(M, -3.5 + .7 * i, -3.2 + .7 * i, -.62, -.42, 11.8, 12.7, HON_L) for i in range(11)] if lod < 2 else None; bx(M, -3.6, 3.6, -.62, -.4, 12.7, 12.95, HON_L)
    bx(M, -3.5, 3.5, -6.6, -6, 0, 20, HON); gable(M, -3.6, 3.6, -7, -5.9, 19.6, 2.2, .1, ROOF_, HON, 'y'); rosette(M, 0, -5.98, 15.6, 2.0, lod); arched(M, 0, -5.98, .2, 2.4, 4.4, lod, '#5a3a26')
    bx(M, -9, 9, -34, -6, -2, 8.5, HON); bx(M, -4.6, 4.6, -34, -6, 8.5, 14.5, HON)
    for s in (-1, 1): P = [(s * 9.4, -34.3, 8.3), (s * 9.4, -5.9, 8.3), (s * 4.5, -5.9, 10.9), (s * 4.5, -34.3, 10.9)]; M.face(P if s > 0 else P[::-1], ROOF_)
    gable(M, -4.6, 4.6, -34, -6.2, 14.5, 2.5, .4, ROOF_, HON, 'y')
    for y in range(-31, -7, 4):
        for s in (-1, 1): [M.face(P if s > 0 else P[::-1], '#2a2e34') for P in ([(s * 9.05, y - .5, 3), (s * 9.05, y + .5, 3), (s * 9.05, y + .5, 5.4), (s * 9.05, y, 6), (s * 9.05, y - .5, 5.4)], [(s * 4.65, y - .4, 11.6), (s * 4.65, y + .4, 11.6), (s * 4.65, y + .4, 13.2), (s * 4.65, y, 13.6), (s * 4.65, y - .4, 13.2)])]
    n = seg(lod, 12, 8, 6); cyl(M, 0, -34, -2, 9.5, 3.4, HON, n); cyl(M, 0, -34, 9.5, 11.6, 3.7, ROOF_, n, .02); return M
def clock(lod):
    M = new('clock', lod); bx(M, -2.4, 2.4, -4.8, 0, -1, 14, HON); [bx(M, -2.55, 2.55, -4.95, .15, z, z + .3, HON_L) for z in (4.5, 9.4, 13.8)]; courses(M, -2.4, 2.4, 0, .4, 13.6, HON_D, lod, 1.1); arched(M, 0, 0, 0, 1.6, 3.2, lod, '#4a3424'); n = seg(lod, 16, 10, 8)
    D = [(1.15 * math.cos(tau * k / n), .1, 11.4 + 1.15 * math.sin(tau * k / n)) for k in range(n)]; M.face(D[::-1], '#f4f0e4'); bar(M, (0, .14, 11.4), (.5, .14, 11.9), .05, '#1e2022', 4); bar(M, (0, .14, 11.4), (0, .14, 12.4), .04, '#1e2022', 4); [archwall(M, -1.5, 1.5, a, b, 14.3, 17.6, 1.5, 15.9, HON, lod, HON_D) for a, b in ((-.9, -.5), (-3.9, -3.5))]; [bx(M, *sorted((s * 1.5, s * 1.1)), -3.5, -.9, 14.3, 17.6, HON) for s in (-1, 1)]; hip(M, -1.6, 1.6, -4, -.4, 17.7, 1.4, .3, ROOF_); panes(M, -1.2, 1.2, 0, 6.0, 7.6, 1, '#2a2e34', HON_L, 1, .5, 0); return M
def battered(M, x0, x1, Y, D_, z0, z1, b, col, top, lod, sd, crown=True):
    """a rampart along x: its outer face leaning in, courses, a rounded string, a parapet"""
    R = random.Random(sd); n = max(2, round((x1 - x0) / L2(lod, 1.7, 5))); J = L2(lod, 7, 3)
    for j in range(J):
        a, c = j / J, (j + 1) / J
        for i in range(n): p, q = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; ya, yc = Y + b * (1 - a), Y + b * (1 - c); M.quad((q, ya, z0 + (z1 - z0) * a), (p, ya, z0 + (z1 - z0) * a), (p, yc, z0 + (z1 - z0) * c), (q, yc, z0 + (z1 - z0) * c), dim(col, R.uniform(.88, 1.08)))
    M.quad((x0, Y - D_, z0), (x1, Y - D_, z0), (x1, Y - D_, z1), (x0, Y - D_, z1), dim(col, .92)); [M.face(P, dim(col, .95)) for P in ([(x0, Y - D_, z0), (x0, Y - D_, z1), (x0, Y, z1), (x0, Y + b, z0)], [(x1, Y + b, z0), (x1, Y, z1), (x1, Y - D_, z1), (x1, Y - D_, z0)])]; M.quad((x0, Y - D_, z1), (x1, Y - D_, z1), (x1, Y, z1), (x0, Y, z1), top)
    if crown: bx(M, x0, x1, Y - .05, Y + .22, z1 - 1.1, z1 - .8, HON_L); bx(M, x0, x1, Y - .6, Y, z1, z1 + 1.2, col)
def seawall(lod): M = new('wall', lod); battered(M, -12, 12, 0, 6, -4, 10, 1.6, '#aca698', '#8f8a70', lod, 3); return M
def gate(lod):
    """the sea gate: a rusticated door between pairs of columns, under a cornice, in its wall"""
    M = new('gate', lod); battered(M, -16, -3.2, 0, 6, -4, 10, 1.6, '#aca698', '#8f8a70', lod, 5); battered(M, 3.2, 16, 0, 6, -4, 10, 1.6, '#aca698', '#8f8a70', lod, 6); archwall(M, -3.4, 3.4, -6, 1.8, -.5, 10.4, 2.9, 2.6, HON, lod, HON_D); courses(M, -3.4, -1.5, 1.8, 0, 6, HON_D, lod, .7); courses(M, 1.5, 3.4, 1.8, 0, 6, HON_D, lod, .7); n = seg(lod, 9, 7, 5)
    for x in (-3.0, -2.2, 2.2, 3.0): cyl(M, x, 2.15, 0, 5.6, .26, HON_L, n, .22); bx(M, x - .34, x + .34, 1.8, 2.5, -.5, .3, HON_L); bx(M, x - .32, x + .32, 1.8, 2.45, 5.6, 5.9, HON_L)
    bx(M, -3.6, 3.6, 1.8, 2.55, 5.9, 6.6, HON_L); P = [(-3.6, 2.4, 6.6), (3.6, 2.4, 6.6), (0, 2.4, 8.2)]; M.face(P[::-1], HON_L); bx(M, -1.3, 1.3, 1.8, 1.95, 6.9, 7.9, HON_D); [bx(M, *sorted((s * 1.45, s * .3)), -.6, -.5, 0, 3.4, '#5a4030') for s in (-1, 1)]; return M
def bastion(lod):
    M = new('bastion', lod); n = seg(lod, 22, 14, 9); R = random.Random(2)
    for j in range(L2(lod, 6, 3)): J = L2(lod, 6, 3); r = lambda t: 13 + 1.6 * (1 - t); z = lambda t: -4 + 14.5 * t; [M.quad((r(j / J) * math.cos(tau * k / n), r(j / J) * math.sin(tau * k / n), z(j / J)), (r(j / J) * math.cos(tau * (k + 1) / n), r(j / J) * math.sin(tau * (k + 1) / n), z(j / J)), (r((j + 1) / J) * math.cos(tau * (k + 1) / n), r((j + 1) / J) * math.sin(tau * (k + 1) / n), z((j + 1) / J)), (r((j + 1) / J) * math.cos(tau * k / n), r((j + 1) / J) * math.sin(tau * k / n), z((j + 1) / J)), dim('#aca698', R.uniform(.88, 1.08))) for k in range(n)]
    cyl(M, 0, 0, 9.4, 9.7, 13.3, HON_L, n); cyl(M, 0, 0, 9.7, 11.6, 13.0, '#aca698', n); cyl(M, 0, 0, 11.6, 11.65, 11.6, '#7f8a5c', n); return M
def zid(lod):
    """12 m of the climbing wall: tall below, crenels above; its foot goes far down, for the slope it stands on"""
    M = new('zid', lod); R = random.Random(7); n = L2(lod, 7, 3); J = L2(lod, 4, 2)
    for s in (-1, 1):
        for j in range(J):
            for i in range(n): a, b = -6.1 + 12.2 * i / n, -6.1 + 12.2 * (i + 1) / n; z0, z1 = (-9 if j == 0 else 4.8 * j / J), 4.8 * (j + 1) / J; P = [(b, s * .9, z0), (a, s * .9, z0), (a, s * .9, z1), (b, s * .9, z1)]; M.face(P if s > 0 else P[::-1], dim('#b3aea2', R.uniform(.86, 1.08)))
    [M.quad((X, .9, -9), (X, -.9, -9), (X, -.9, 4.8), (X, .9, 4.8), '#a29d92') if X < 0 else M.quad((X, -.9, -9), (X, .9, -9), (X, .9, 4.8), (X, -.9, 4.8), '#a29d92') for X in (-6.1, 6.1)]; M.quad((-6.1, -.9, 4.8), (6.1, -.9, 4.8), (6.1, .9, 4.8), (-6.1, .9, 4.8), '#9a958a'); [bx(M, x - .7, x + .7, .45, .9, 4.8, 6.0, '#b3aea2') for x in (-5.2, -2.6, 0, 2.6, 5.2)]; return M
def kula(lod): M = new('kula', lod); bx(M, -3.2, 3.2, -3.2, 3.2, -9, 7.6, '#b3aea2'); bx(M, -3.4, 3.4, -3.4, 3.4, 7.2, 7.6, HON_L); [bx(M, x - .6, x + .6, y - .6, y + .6, 7.6, 8.8, '#b3aea2') for x in (-2.7, 0, 2.7) for y in (-2.7, 0, 2.7) if x or y]; courses(M, -3.2, 3.2, 3.2, .4, 7, '#9a958a', lod, 1.1); [arched(M, 0, 3.2, 2.6, .7, 1.7, lod), arched(M, 0, -3.2, 2.6, .7, 1.7, lod, s=-1)]; return M
def fort(lod):
    """the fortress on its crag: walls stepping round the top, a keep, a flagstaff"""
    M = new('fort', lod); C = '#b3aea2'
    for a, b, c, d, h in ((-26, 26, 9, 12, 8), (-26, -23, -12, 9, 7), (23, 26, -14, 9, 9), (-26, 26, -15, -12, 10), (-12, 10, -12, 3, 12)): bx(M, a, b, c, d, -14, h, C); X = abs(b - a) > abs(d - c); L_ = abs(b - a) if X else abs(d - c); k = max(2, int(L_ / 3)); [bx(M, *((a + (b - a) * (i + .2) / k, a + (b - a) * (i + .75) / k, d - .6, d) if X else (b - .6, b, c + (d - c) * (i + .2) / k, c + (d - c) * (i + .75) / k)), h, h + 1.3, C) for i in range(k)]
    bx(M, -5, 4, -10, -2, 12, 18, C); [bx(M, -5 + 3 * i, -3.6 + 3 * i, -2.6, -2, 18, 19.2, C) for i in range(3)]; [arched(M, x, 3, 6, 1.4, 3, lod) for x in (-8, -1, 6)]; courses(M, -12, 10, 3, 0, 11, '#9a958a', lod, 2.2); n = seg(lod, 12, 9, 6); cyl(M, -24, 11, -14, 9.4, 4.6, C, n); cyl(M, -24, 11, 9.4, 10.6, 4.9, C, n); cyl(M, 25, 11, -14, 8, 4.0, C, n); bar(M, (0, -6, 18), (0, -6, 27), .12, WHITE, 6); M.quad((0, -6, 24.2), (4.6, -6.4, 24.0), (4.6, -6.4, 26.6), (0, -6, 26.8), '#c40308'); M.quad((4.6, -6.42, 24.0), (0, -6.02, 24.2), (0, -6.02, 26.8), (4.6, -6.42, 26.6), '#c40308'); return M
def chapel(lod): M = new('chapel', lod); bx(M, -3.6, 3.6, -11, 0, -8, 6, HON); gable(M, -3.6, 3.6, -11, 0, 6, 2.4, .25, ROOF_, HON, 'y'); arched(M, 0, 0, 0, 1.5, 3.0, lod, '#5a3a26'); rosette(M, 0, 0, 5.4, .6, lod); bx(M, 3.6, 7.0, -8.6, -5.2, -8, 13, HON); [bx(M, 3.5, 7.1, -8.7, -5.1, z, z + .25, HON_L) for z in (5.6, 9.2, 12.8)]; arched(M, 5.3, -5.2, 10, 1.3, 2.4, lod); arched(M, 5.3, -8.6, 10, 1.3, 2.4, lod, s=-1); hip(M, 3.6, 7.0, -8.6, -5.2, 13.05, 2.6, .2, ROOF_); bx(M, -7, 7.6, 0, 6, -8, .02, KAR_D); return M
def quay(lod): M = new('quay', lod); wall(M, -15, 15, -.6, 0, -3, 1.3, ('#c8c0ae', '#b8b09c', '#d4ccba'), 4, 1.2, 3); bx(M, -15, 15, -8, -.4, -3, 1.3, '#c4bcaa'); n = seg(lod, 9, 7, 5); [(cyl(M, x, -1.0, 1.3, 1.75, .18, IRON, n), cyl(M, x, -1.0, 1.75, 1.85, .28, IRON, n)) for x in (-12, -4, 4, 12)]; [(bar(M, (x, -6.6, 1.3), (x, -6.6, 5.2), .07, '#2f3a38', 6), dome(M, x, -6.6, 5.1, [(.1, 0), (.25, .2), (.2, .45), (0, .55)], '#fff2cf', n)) for x in (-10, 10)]; return M
def ship(lod):
    """a cruise ship at anchor, 290 m: a white hull, decks of balconies, a pool deck, a funnel; made up, no line's colours"""
    M = new('ship', lod); L_ = 145; hw = lambda t: 17 * (1 - max(0, (t - .55) / .45) ** 2.2) * (1 - .12 * max(0, (-t - .8) / .2)); n = L2(lod, 22, 12); T = [-1 + 2 * i / n for i in range(n + 1)]
    for a, b in zip(T, T[1:]):
        for s in (-1, 1):
            for z0, z1, k0, k1, c in ((-2, 1.2, .86, .92, '#8a2f28'), (1.2, 12, .92, 1, '#f2f3f1'), (12, 15, 1, 1, '#1f3f66')):
                q = [(a * L_ + (3 if a > .9 else 0) * z0 / 12, s * hw(a) * k0, z0), (b * L_ + (6 if b > .9 else 0) * z0 / 12, s * hw(b) * k0, z0), (b * L_ + (6 if b > .9 else 0) * z1 / 12, s * hw(b) * k1, z1), (a * L_ + (3 if a > .9 else 0) * z1 / 12, s * hw(a) * k1, z1)]; M.face(q if s < 0 else q[::-1], c)
        M.quad((a * L_, -hw(a), 15), (b * L_, -hw(b), 15), (b * L_, hw(b), 15), (a * L_, hw(a), 15), '#c8b48a')
    M.quad((-L_, hw(-1), -2), (-L_, -hw(-1), -2), (-L_, -hw(-1), 15), (-L_, hw(-1), 15), '#e8eae8')
    D_ = 9; x0, x1 = -138, 88
    for d in range(D_):
        z = 15 + 3 * d; a, b = x0 + 1.5 * d, x1 - 3.2 * d; w = 16.6 - (.0 if d < 7 else 1.5); bx(M, a, b, -w + 1.4, w - 1.4, z, z + 3, '#3a4a56'); bx(M, a - .3, b + .6, -w, w, z + 2.55, z + 3.0, '#f6f7f5'); k = L2(lod, 24, 0); k and [bx(M, a + (b - a) * i / k - .15, a + (b - a) * i / k + .15, *sorted((s * (w - 1.4), s * (w - .1))), z, z + 2.6, '#f0f1ef', ('b', 't')) for i in range(k + 1) for s in (-1, 1)]; [bx(M, a, b, *sorted((s * (w - .15), s * w)), z, z + 1.0, '#e4e8e8') for s in (-1, 1)]
    z = 42; bx(M, 40, 62, -17.5, 17.5, 39, 42.4, '#f6f7f5'); bx(M, 42, 62.3, -17.8, 17.8, 40.2, 41.6, '#22303c'); bx(M, -40, 20, -8, 8, z, z + .4, '#3aa0b8'); bx(M, -100, -62, -10, 10, z, z + 5, '#f2f3f1'); M.quad((-98, 7, 47), (-74, 7, 47), (-80, 6, 60), (-98, 6, 60), '#1f3f66'); M.quad((-74, -7, 47), (-98, -7, 47), (-98, -6, 60), (-80, -6, 60), '#1f3f66'); M.quad((-74, -7, 47), (-74, 7, 47), (-80, 6, 60), (-80, -6, 60), '#2a4f7c'); M.quad((-98, 7, 47), (-98, -7, 47), (-98, -6, 60), (-98, 6, 60), '#1a3556'); M.quad((-98, -6, 60), (-80, -6, 60), (-80, 6, 60), (-98, 6, 60), '#22262a'); n = seg(lod, 12, 8, 6); dome(M, 30, 0, 42, [(4, 0), (3.6, 2.4), (2, 4), (0, 4.6)], '#f2f3f1', n); bar(M, (52, 0, 42), (52, 0, 56), .5, WHITE, 5)
    [(bx(M, x - 5, x + 5, *sorted((s * 16.8, s * 19.2)), 16.2, 18.6, '#d9682a')) for x in range(-110, 70, 26) for s in (-1, 1)]; return M
def yacht(lod):
    M = new('yacht', lod); n = L2(lod, 10, 5); Ln = 6.2; w = lambda t: 1.75 * (1 - max(0, t) ** 2.2) * (.85 + .15 * min(1, (1 + t) * 3)); T = [-1 + 2 * i / n for i in range(n + 1)]
    for a, b in zip(T, T[1:]):
        for s in (-1, 1): q = [(s * w(a), a * Ln, 1.15 + .25 * max(0, a)), (s * w(b), b * Ln, 1.15 + .25 * max(0, b)), (s * w(b) * .55, b * Ln * .95, -.4), (s * w(a) * .55, a * Ln * .95, -.4)]; M.face(q[::-1] if s > 0 else q, '#f4f5f3')
        M.quad((-w(a), a * Ln, 1.12), (w(a), a * Ln, 1.12), (w(b), b * Ln, 1.12 + .2 * max(0, b)), (-w(b), b * Ln, 1.12 + .2 * max(0, b)), '#c8a878')
    bx(M, -1.0, 1.0, -1.5, 2.4, 1.1, 1.75, '#f0f1ee'); [bx(M, *sorted((s * 1.0, s * 1.03)), -1.2, 2.0, 1.35, 1.6, GLASS) for s in (-1, 1)]; bar(M, (0, 1.2, 1.1), (0, 1.2, 15), .08, '#d8dcde', 6); bar(M, (0, 1.2, 2.5), (0, -4.6, 2.6), .07, '#d8dcde', 5); bar(M, (0, -4.6, 2.9), (0, 1.0, 2.85), .16, '#2f5a8a', 6); [bar(M, (0, y, 1.3), (0, 1.2, 14.8), .02, '#9aa0a2', 3) for y in (6.0, -6.0)]; [bar(M, (s * 1.6, 1.0, 1.2), (0, 1.2, 10), .02, '#9aa0a2', 3) for s in (-1, 1)]; return M
def austro(lod):
    """an Austrian battery in ruin: grey cut stone, a row of gun ports, a broken top"""
    M = new('austro', lod); R = random.Random(12); n = 9
    for i in range(n): a, b = -13 + 26 * i / n, -13 + 26 * (i + 1) / n; h = 6.4 - (R.uniform(.4, 2.4) if i in (0, 6, 7, 8) else 0); bx(M, a, b, -8, 0, -4, h, dim('#a8a498', R.uniform(.92, 1.05))); i % 2 and bx(M, a + .8, b - .8, 0, .05, 2.4, 3.4, '#1e1f20'); i % 2 and bx(M, a + .5, b - .5, 0, .12, 3.4, 3.8, '#bdb8aa')
    bx(M, -13.2, 13.2, -8.2, .2, 4.6, 4.9, '#bdb8aa'); archwall(M, -2, 2, -.2, .35, -1, 4.6, 2.2, 2.0, '#bdb8aa', lod); bx(M, -1.1, 1.1, .2, .3, 0, 3.0, '#1e1f20'); boulders(M, [(9, 2, .6), (11, 1.4, .9), (-12, 2, .5), (12.4, 2.6, .5)], ('#a8a498', '#b8b4a8'), 2, lod); return M
def hamstall(lod):
    """a stall of Njeguši: hams hung from the beam, wheels of cheese, jars of honey"""
    M = new('stall', lod); n = seg(lod, 9, 7, 5); [bar(M, (x, y, -.2), (x, y, 2.5), .07, '#6a5038', 5) for x in (-1.9, 1.9) for y in (-.9, .8)]; gable(M, -2.0, 2.0, -1.0, .9, 2.5, .7, .35, '#8a6a48', None, 'x'); bx(M, -1.8, 1.8, .2, .9, .0, .95, '#8a6a48'); bx(M, -1.9, 1.9, .1, 1.0, .95, 1.02, '#a88a60')
    for i in range(7): x = -1.5 + .5 * i; bar(M, (x, .3, 2.45), (x, .3, 2.15), .015, '#3a3026', 3); dome(M, x, .3, 1.55, [(.05, 0), (.15, .16), (.13, .34), (.05, .6)], ('#7a3a26', '#8a4a2e')[i % 2], n)
    [cyl(M, -1.45 + .36 * i, .6, 1.02 + .1 * j, 1.11 + .1 * j, .16, '#e4cf94', n) for i in range(4) for j in range(3 - i % 2)]; [cyl(M, .3 + .2 * i, .5 + .2 * j, 1.02, 1.2, .07, ('#c8862a', '#a8621a')[i % 2], 6) for i in range(7) for j in range(2)]; return M
PEOPLE['kt_stall'] = [[-.2, 0, .5, 0, 's'], [.9, 0, -1.9, 170, 's']]
def stog(lod): M = new('stog', lod); n = seg(lod, 14, 9, 6); dome(M, 0, 0, -.2, [(1.7, 0), (2.1, .8), (1.9, 2.0), (1.2, 3.4), (.3, 4.6)], '#c8a85c', n); bar(M, (0, 0, 3), (0, 0, 5.6), .06, '#6a5038', 5); lod < 2 and [bar(M, (2.0 * math.cos(a), 2.0 * math.sin(a), .3), (.9 * math.cos(a), .9 * math.sin(a), 3.7), .04, '#a88a44', 3) for a in [tau * k / 9 for k in range(9)]]; return M
def table(lod): M = new('table', lod); cyl(M, 0, 0, -.2, .7, .3, KAR_D, 8); cyl(M, 0, 0, .7, .84, 1.0, KAR, seg(lod, 14, 9, 6)); [bx(M, 1.7 * math.cos(a) - .5, 1.7 * math.cos(a) + .5, 1.7 * math.sin(a) - .22, 1.7 * math.sin(a) + .22, -.2, .45, KAR) for a in (math.pi / 2, -math.pi / 2)]; [bx(M, s * 1.7 - .22, s * 1.7 + .22, -.5, .5, -.2, .45, KAR) for s in (-1, 1)]; return M
def telescope(lod): M = new('telescope', lod); wall(M, -4, 4, -.25, .25, -.8, .75, ('#c4bfb2', '#b4aea0', '#cfcabd'), 6, .7, 3); bx(M, -4, 4, -.32, .32, .75, .88, '#cfcabd'); cyl(M, 1.4, -1.0, -.3, 1.15, .07, '#4a5a68', 7); bx(M, 1.15, 1.65, -1.2, -.8, 1.15, 1.45, '#4a5a68'); bar(M, (1.4, -1.35, 1.3), (1.4, -.5, 1.34), .1, '#5a6a78', 8); bx(M, -3, -1.4, -1.5, -1.1, .38, .46, '#8a6a48'); [bx(M, x - .05, x + .05, -1.45, -1.15, -.3, .38, IRON) for x in (-2.8, -1.6)]; return M
def kilometar(lod): M = new('kilometar', lod); bx(M, -.22, .22, -.16, .16, -.3, .62, '#d4cfc2'); n = 6; P = [(.22 * math.cos(math.pi * i / n), .62 + .22 * math.sin(math.pi * i / n)) for i in range(n + 1)]; M.face([(x, .16, z) for x, z in P[::-1]], '#d4cfc2'); M.face([(x, -.16, z) for x, z in P], '#d4cfc2'); [M.quad((a, -.16, b), (a, .16, b), (c, .16, d), (c, -.16, d), '#c4bfb2') for (a, b), (c, d) in zip(P[::-1], P[::-1][1:])]; return M
def car(lod):
    """a small square hatchback of the eighties, sun-faded"""
    M = new('car', lod); C = '#c8b04a'; w = .77; P = [(-1.72, .3), (1.72, .3), (1.76, .72), (.85, .84), (.45, 1.36), (-1.2, 1.4), (-1.68, .85)]
    for s in (-1, 1): Q = [(s * w, y, z) for y, z in P]; M.face(Q if s > 0 else Q[::-1], C)
    [M.quad((-w, b, d), (w, b, d), (w, a, c), (-w, a, c), C) for (a, c), (b, d) in zip(P, P[1:] + P[:1])]; [M.face(Q if s > 0 else Q[::-1], GLASS) for s in (-1, 1) for Q in ([(s * (w + .02), y, z) for y, z in ((-1.42, .88), (-.42, .88), (-.42, 1.3), (-1.18, 1.3))], [(s * (w + .02), y, z) for y, z in ((-.34, .88), (.68, .88), (.4, 1.3), (-.34, 1.3))])]
    M.quad((.68, .80, .92), (-.68, .80, .92), (-.64, .50, 1.33), (.64, .50, 1.33), GLASS); M.quad((-.66, -1.62, .94), (.66, -1.62, .94), (.62, -1.26, 1.35), (-.62, -1.26, 1.35), GLASS); n = seg(lod, 12, 8, 6); [cyl_x(M, s * (w - .06), y, .28, .28, .16, '#1e1f21', n) for s in (-1, 1) for y in (-1.1, 1.12)]; bx(M, -.72, .72, 1.74, 1.82, .34, .48, '#2a2c2e'); bx(M, -.72, .72, -1.8, -1.7, .34, .48, '#2a2c2e'); [bx(M, *sorted((s * .68, s * .42)), 1.73, 1.78, .54, .70, '#f4f0dc') for s in (-1, 1)]; [bx(M, *sorted((s * .7, s * .5)), -1.74, -1.68, .54, .72, '#a82a22') for s in (-1, 1)]; return M
def oleander(lod):
    M = new('oleander', lod); R = random.Random(6)
    for x, c in ((-2.4, '#d8527a'), (0, '#f2e6e4'), (2.4, '#d8527a')):
        cyl(M, x, 0, -.1, .5, .36, '#a8603f', seg(lod, 10, 8, 6), .44); [bar(M, (x, 0, .4), (x + .35 * math.cos(a), .35 * math.sin(a), 1.3), .025, '#6a5a3a', 3) for a in (0, 2, 4)]
        for k in range(L2(lod, 90, 16)): a, r, z = R.uniform(0, tau), .75 * math.sqrt(R.random()), R.uniform(.9, 2.1); r *= 1 - .5 * abs(z - 1.4); g = R.random() < .34; q = (.09 if g else .15) * (1 if lod < 2 else 2.2); dome(M, x + r * math.cos(a), r * math.sin(a), z, [(q, 0), (q * .6, q * .6), (0, q)], c if g else R.choice(('#4a6a34', '#587a3e', '#3f5c2c')), 4)
    return M
def well(lod): M = new('well', lod); n = seg(lod, 8, 8, 6); cyl(M, 0, 0, -.3, .9, .9, KAR, n); cyl(M, 0, 0, .9, 1.02, 1.0, HON_L, n); cyl(M, 0, 0, 1.02, 1.04, .55, '#1e1f20', n); bx(M, -2.2, 2.2, -2.2, 2.2, -.5, .02, KAR_D); [bar(M, (s * .85, 0, .9), (s * .85, 0, 2.3), .05, IRON, 5) for s in (-1, 1)]; bar(M, (-.85, 0, 2.3), (.85, 0, 2.3), .05, IRON, 5); return M

KITS = {'tea': ('te', dict(factory=factory, factory2=factory2, postoffice=postoffice, falls=falls_, stall=stall, teashop=teashop, tuktuk=tuktuk, tuktukb=tuktukb, tuktukg=tuktukg, bus=redbus, weigh=weigh, baskets=baskets, shelter=shelter, kmpost=kmpost, arch=arch_, lawn=lawn, boats=rowboats, rows=rows, lamp=lamp_, drain=drain)),
        'boka': ('kt', dict(cathedral=cathedral, clock=clock, wall=seawall, gate=gate, bastion=bastion, zid=zid, kula=kula, fort=fort, chapel=chapel, quay=quay, ship=ship, yacht=yacht, boat=_boat, austro=austro, stall=hamstall, stog=stog, table=table, telescope=telescope, kilometar=kilometar, car=car, oleander=oleander, well=well))}


def main():
    for kit, (pre, fns) in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        F = f'models/nextregions/{kit}.json'; K.export_lods(F, {f'{pre}_{n}': tuple([f(l).obj()] for l in (0, 2)) for n, f in fns.items()}, scale=50, note=f'The next regions ({kit}) — tools/blender/nextregions/nextregions_w2b.py')
        P = os.path.join(os.path.dirname(os.path.dirname(B)), F); D = json.load(open(P)); [D['assets'][k].__setitem__('people', v) for k, v in PEOPLE.items() if k in D['assets']]; json.dump(D, open(P, 'w'), separators=(',', ':')); print({k: a.get('triangles') for k, a in D['assets'].items() if '-lod' not in k and '-far' not in k})


if __name__ == '__main__': main()

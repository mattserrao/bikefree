"""The World Classics row's Blender kits (models/icone/stelvio.json, haleakala.json, wuling.json, snaefell.json: a route loads only its own).
[iconic, 17 Dec 2026]

Built on the Alps, Norway, New Zealand, Spain and France kits' helpers (kitlib: Z up, metres, real scale, vertex colours, three explicit LODs) and
placed by tools/iconic_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y. Lit parts: `<name>-glow`.

  Stelvio      the Alps kit's chalets, barns, snow walls, stalls … (al_*), and: ic_passhotel, ic_passhotelb (the pass' tall hotels), ic_tibet (the round
               hut above the last bend), ic_franzen (the old hotel at the foot of the hairpin wall), ic_forte (Gomagoi's grey fort), ic_tornante (a white
               bend stone), ic_maglie (a stall hung with jerseys), ic_stele (a stone to the road's builder), ic_turm (a village church with a needle spire)
  Haleakalā    ha_* (the summit house, the domes, silverswords, geese …)
  Wuling       wu_* (the pass stone, the lodge, the tunnel, the tea stall …)
  Snaefell     sn_* (the inn, the mountain tram, walls, bales, the grandstand …)

    python3 tools/blender/icone/icone.py [kit]        (a Python with the Blender module: pip install bpy)
"""
import math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('alpen', 'norge', 'aotearoa', 'ellada', 'nippon', 'espana', 'france', 'italia'): sys.path.insert(0, os.path.join(B, d))
import alpen as A
from alpen import K, NO, NZ, ES, bar, bx, cyl, gable, hip, dome, seg, DARK, GLASS, IRON, box_, planks, person, horse, WEI, WEI_D, HOLZ, HOLZ_D, HOLZ_L, ROT, ROT_D, GEL, STE, STE_D, STE_L, DACH, DACH_D, GRU, SNO, GOL, LYS

def glow(*a, **k): A.glow(*a, **k)
def win(*a, **k): A.win(*a, **k)
def disc(M, x, y, z, r, col, n, axis='y', s=1):
    P = [(math.cos(math.tau * k / n) * r, math.sin(math.tau * k / n) * r) for k in range(n)]; q = [(x + a, y, z + b) if axis == 'y' else (x, y + a, z + b) for a, b in P]; M.face(q[::-1] if (s > 0) == (axis == 'y') else q, col)
def rubble(M, x0, x1, Y, z0, z1, n, cols, seed, s=1):
    """Single stones standing a few centimetres out of a wall's face."""
    R = random.Random(seed)
    for _ in range(n): w, h = R.uniform(.22, .5), R.uniform(.12, .24); x, z = R.uniform(x0 + w, x1 - w), R.uniform(z0, z1 - h); bx(M, x - w, x + w, *sorted((Y, Y + s * .05)), z, z + h, R.choice(cols))


# ================================================================ Stelvio
OCRE, ROSA, PUTZ = '#e6c98a', '#dba488', '#ece4d2'
def passhotel(lod, wall=PUTZ, trim=ROT_D, w=13, fl=5, roof='#7d4a3a', base=STE):
    """A tall hotel on the pass: a stone ground floor of shops, rows of shuttered windows, a timber attic under wide eaves, balconies to the sun."""
    M = K.Mesh(f'passhotel-{lod}'); d = 6.2; H = 3.6 + 2.8 * (fl - 1); bx(M, -w, w, -d, d, -3, 3.6, base); bx(M, -w, w, -d, d, 3.6, H, wall); bx(M, -w - .06, w + .06, -d - .06, d + .06, H - 2.8, H, HOLZ); gable(M, -w - .06, w + .06, -d - .06, d + .06, H, 3.4, 1.3, roof, HOLZ, 'x')
    n = (8, 8, 5)[lod]; X = [-w + 1.6 + (2 * w - 3.2) * i / (n - 1) for i in range(n)]
    for f in range(1, fl):
        z = 3.6 + 2.8 * (f - 1) + .85
        for i, x in enumerate(X): win(M, x, d + (.06 if f == fl - 1 else 0), z, 1, 1.35, (i * 3 + f * 5) % 5 == 0, shut=trim); win(M, x, -d - (.06 if f == fl - 1 else 0), z, 1, 1.35, False, -1)
        for s in (-1, 1): [bx(M, *sorted((s * w, s * (w + .08))), y - .5, y + .5, z, z + 1.35, '#34444e') for y in (-3, 0, 3)]
    for f in (2, 3):   # balconies across the middle
        z = 3.6 + 2.8 * (f - 1); bx(M, -w * .55, w * .55, d, d + 1.2, z - .12, z + .04, HOLZ_D); bx(M, -w * .55, w * .55, d + 1.12, d + 1.2, z + .04, z + .95, HOLZ_L); lod < 2 and [box_(M, x, d + 1.1, z + 1.15, 1.5) for x in (-w * .4, 0, w * .4)]
    for k in range(5):   # the shops: wide panes, striped awnings
        x = -w + 2.4 + (2 * w - 4.8) * k / 4; bx(M, x - 1.7, x + 1.7, d, d + .06, .5, 2.6, WEI_D); glow(x - 1.55, x + 1.55, d + .06, d + .09, .6, 2.5, LYS); m = 6 if lod < 2 else 2
        for j in range(m): a, b = x - 1.8 + 3.6 * j / m, x - 1.8 + 3.6 * (j + 1) / m; q = [(a, d, 3.15), (b, d, 3.15), (b, d + 1.3, 2.6), (a, d + 1.3, 2.6)]; c = ((trim, WEI)[j % 2], (GRU, WEI)[j % 2])[k % 2]; M.face(q[::-1], c); M.face(q, c)
    bx(M, -w + .4, w - .4, d, d + .1, 3.2, 3.6, trim); [bx(M, x - .5, x + .5, -1, 0, H + 1.2, H + 4.2, STE) for x in (-w * .5, w * .45)]; return M
def passhotelb(lod): M = passhotel(lod, OCRE, GRU, 10.5, 6, '#5f5850', '#b8a88c'); M.name = f'passhotelb-{lod}'; return M
def passhotelc(lod): M = passhotel(lod, ROSA, '#5a3822', 8.5, 4, '#6a5a4e', STE_L); M.name = f'passhotelc-{lod}'; return M


def tibet(lod):
    """The hut over the last bend: two round towers of banded stone and red timber under stepped conical roofs, a long terrace on its rock."""
    M = K.Mesh(f'tibet-{lod}'); n = seg(lod, 18, 12, 8)
    for x, y, r, h in ((-4.6, 0, 4.6, 8.4), (4.8, -.6, 3.6, 10.6)):
        cyl(M, x, y, -4, 3.2, r, STE, n); cyl(M, x, y, 3.2, 3.5, r + .25, WEI, n); cyl(M, x, y, 3.5, h - .4, r - .1, '#9c3c2c', n); cyl(M, x, y, h - .4, h, r + .3, GEL, n); cyl(M, x, y, h, h + 1.5, r + .9, DACH_D, n, r * .62); cyl(M, x, y, h + 1.5, h + 1.9, r * .62, GEL, n); cyl(M, x, y, h + 1.9, h + 4, r * .72, DACH_D, n, .06); bar(M, (x, y, h + 3.9), (x, y, h + 5.2), .07, GOL, 5)
        if lod < 2:
            for k in range(n):
                a = math.tau * (k + .5) / n; c, s = math.cos(a), math.sin(a)
                for z0, z1, rr in ((1.2, 2.4, r), (4.4, 5.9, r - .1)):
                    q = [(x + c * (rr + .05) + u * -s * .42, y + s * (rr + .05) + u * c * .42, z) for u, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))]; M.face(q, '#34444e' if k % 3 else LYS); e = [(x + c * (rr + .03) + u * -s * .52, y + s * (rr + .03) + u * c * .52, z) for u, z in ((-1, z0 - .1), (1, z0 - .1), (1, z1 + .1), (-1, z1 + .1))]; M.face(e, WEI)
    bx(M, -.8, 2, -3, 3.4, -4, 5, STE_L); bx(M, -1, 2.2, -3.2, 3.6, 5, 5.3, DACH_D); bx(M, -10, 10, 3.6, 8.4, -4, .2, STE); [bar(M, (-10, 8.3, z), (10, 8.3, z), .05, HOLZ, 4) for z in (.75, 1.25)]; [bx(M, x - .07, x + .07, 8.2, 8.4, .2, 1.3, HOLZ_D) for x in range(-10, 11, 2)]
    for x, c in ((-7, ROT), (-2.4, GEL), (2.4, ROT), (7, GEL)): cyl(M, x, 6.4, .2, 2.6, .04, IRON, 4); cyl(M, x, 6.4, 2.3, 2.9, 1.5, c, seg(lod, 8, 8, 5), .05); cyl(M, x, 6.4, .8, .9, .6, HOLZ_L, seg(lod, 8, 8, 5))
    return M


def franzen(lod):
    """The old hotel under the hairpin wall: a long white house of three floors with two gabled wings, grey shingles, green shutters, a flag, a sun terrace."""
    M = K.Mesh(f'franzen-{lod}'); C = '#f0eadc'; bx(M, -14, 14, -4.5, 4, -2.5, 8.8, C); gable(M, -14, 14, -4.5, 4, 8.8, 3, .8, DACH_D, C, 'x')
    for s in (-1, 1): x0, x1 = sorted((s * 14.2, s * 7.6)); bx(M, x0, x1, -5, 6, -2.5, 9.4, C); gable(M, x0, x1, -5, 6, 9.4, 3.6, .9, DACH_D, HOLZ, 'y'); bx(M, x0 - .05, x1 + .05, -5.05, 6.05, -2.5, .6, STE); [win(M, (x0 + x1) / 2 + u, 6, 1.1 + 2.9 * f, 1, 1.4, (u > 0) == (f == 1), shut=GRU) for u in (-1.6, 1.6) for f in range(3)]; win(M, (x0 + x1) / 2, 6, 9.8, .9, 1.1, True)
    k = (6, 6, 4)[lod]; [win(M, -6 + 12 * i / (k - 1), 4, 1.1 + 2.9 * f, 1, 1.4, (i + f * 2) % 4 == 0, shut=GRU) for i in range(k) for f in range(3)]; [win(M, -12.5 + 25 * i / 7, -4.5, 1.1 + 2.9 * f, 1, 1.4, False, -1) for i in range(8) for f in range(3) if lod < 2]
    bx(M, -7.4, 7.4, 4, 10, -2.5, .15, STE); bx(M, -7.4, 7.4, 9.9, 10, .15, .95, HOLZ); cyl(M, 0, 9, .1, 11, .07, WEI, 6); bx(M, .08, 2.4, 8.97, 9.03, 9.2, 10.8, ROT); bx(M, .08, 2.4, 8.965, 9.035, 9.75, 10.25, WEI)
    for x, c in ((-5, ROT), (-1.8, WEI), (2.6, ROT), (5.6, WEI)): cyl(M, x, 7, .15, 2.6, .04, IRON, 4); cyl(M, x, 7, 2.3, 2.9, 1.5, c, seg(lod, 8, 8, 5), .05); cyl(M, x, 7, .75, .85, .6, HOLZ_L, seg(lod, 8, 8, 5))
    [bx(M, x - .5, x + .5, -1, 0, 10.5, 13.2, STE) for x in (-5, 5)]; return M


def forte(lod):
    """A grey road fort of the 1860s: dressed granite, three rows of gun slits, a shallow roof, an arched gate, a ditch wall."""
    M = K.Mesh(f'forte-{lod}'); C, D = '#9b978c', '#7f7b71'; bx(M, -11, 11, -6, 6, -3, 10.4, C); bx(M, -11.2, 11.2, -6.2, 6.2, -3, 1.4, D); bx(M, -11.3, 11.3, -6.3, 6.3, 10.4, 11, D); hip(M, -11, 11, -6, 6, 11, 1.6, .2, '#6b655c')
    for z in (2.8, 5.6, 8.2):
        for i in range(8): x = -9.6 + 19.2 * i / 7; [(bx(M, x - .55, x + .55, *sorted((s * 6, s * 6.08)), z - .15, z + 1.25, D), bx(M, x - .16, x + .16, *sorted((s * 6.08, s * 6.1)), z, z + 1.1, DARK)) for s in ((1, -1) if lod < 2 else (1,))]
        for y in (-3.6, 0, 3.6): [bx(M, *sorted((s * 11, s * 11.1)), y - .16, y + .16, z, z + 1.1, DARK) for s in (-1, 1)]
    bx(M, -1.6, 1.6, 6.15, 6.3, 0, 3, D); bx(M, -1.15, 1.15, 6.3, 6.34, 0, 2.6, DARK); cyl(M, 0, 6.2, 2.4, 2.9, 1.2, D, seg(lod, 12, 8, 6))
    if lod < 2: [rubble(M, -11, 11, s * 6, 1.5, 10.2, 46, ('#a8a499', '#8e8a7f', '#b2aea2'), 5 + s, s) for s in (1, -1)]
    [bx(M, x0, x1, 9, 9.5, -3, 1.1, D) for x0, x1 in ((-12, -2.2), (2.2, 12))]; return M


def tornante(lod): M = K.Mesh(f'tornante-{lod}'); bx(M, -.55, .55, -.3, .3, -.4, 1.35, '#e9e5da'); dome(M, 0, 0, 1.35, [(.62, 0), (.45, .18), (0, .3)], '#e9e5da', 4); bx(M, -.42, .42, .3, .33, .55, 1.2, '#f8f6f0'); bx(M, -.3, .3, .33, .345, .68, .78, DARK); bx(M, -.3, .3, .33, .345, .94, 1.04, DARK); bx(M, -.75, .75, -.45, .45, -.4, .12, STE); return M


def maglie(lod):
    """A souvenir stall: racing jerseys on a rail, caps, a rack of postcards, sausages on the side."""
    M = K.Mesh(f'maglie-{lod}'); bx(M, -2.6, 2.6, -1.4, .9, 0, 2.6, HOLZ_L); gable(M, -2.6, 2.6, -1.4, .9, 2.6, .9, .6, ROT_D, HOLZ_L, 'x'); bx(M, -2.2, 2.2, .9, .94, .9, 2.3, DARK); glow(-2.1, 2.1, .94, .96, 1.2, 2.2, LYS); bx(M, -2.5, 2.5, .9, 1.5, .85, .97, HOLZ); bar(M, (-2.8, 1.9, 2.1), (2.8, 1.9, 2.1), .03, IRON, 4); [bar(M, (x, 1.9, 0), (x, 1.9, 2.1), .03, IRON, 4) for x in (-2.8, 2.8)]
    for k, c in enumerate(('#f0a0b8', WEI, '#2f6fb0', GEL, ROT, GRU, '#f0a0b8')): x = -2.4 + .8 * k; q = [(x - .3, 1.92, 1.3), (x + .3, 1.92, 1.3), (x + .3, 1.92, 2.05), (x - .3, 1.92, 2.05)]; M.face(q, c); M.face(q[::-1], c); [M.face(r, c) or M.face(r[::-1], c) for s in (-1, 1) for r in ([(x + s * .3, 1.92, 2.05), (x + s * .48, 1.92, 1.72), (x + s * .38, 1.92, 1.64), (x + s * .3, 1.92, 1.8)],)]
    cyl(M, 3.4, 1.4, 0, 1.6, .05, IRON, 5); [bx(M, 3.4 + .22 * math.cos(a) - .12, 3.4 + .22 * math.cos(a) + .12, 1.4 + .22 * math.sin(a) - .02, 1.4 + .22 * math.sin(a) + .02, z, z + .3, c) for a, c in ((0, '#7fb0d0'), (2.1, '#d0c080'), (4.2, '#a0c890')) for z in (.7, 1.1)]; person(M, -.9, 2.8, 0, '#f0a0b8', n=seg(lod, 7, 6, 4)); person(M, 1.2, 2.6, 0, '#2f4f8a', n=seg(lod, 7, 6, 4)); return M


def _neve(name, lod, H, sd):
    """6.3 m of cut snow bank: a rough face in layers, a dirty foot where the spray froze, an overhung crumbling lip."""
    M = K.Mesh(f'{name}-{lod}'); R = random.Random(sd); n = (16, 8, 3)[lod]; X = [-3.15 + 6.3 * k / n for k in range(n + 1)]; a0, a1 = R.uniform(0, 6), R.uniform(0, 6)
    h = [H + (.14 * math.sin(x * math.tau / 6.3 + a0) + .08 * math.sin(x * 2 * math.tau / 6.3 + a1)) for x in X]; Z = (-.5, .28, .3 * H, .42 * H, .7 * H, .78 * H, None); C = ('#a9b2b4', '#e3eaef', '#c9d6e0', '#eaf0f5', '#d6e0e9', '#f3f7fa')
    Y = lambda k, z: .05 * math.sin(X[k] * math.tau / 3.15 + z * 2.1) - .06 * z
    for k in range(n):
        for j, c in enumerate(C): za, zb0, zb1 = Z[j], (h[k] if Z[j + 1] is None else Z[j + 1]), (h[k + 1] if Z[j + 1] is None else Z[j + 1]); M.face([(X[k], Y(k, za), za), (X[k + 1], Y(k + 1, za), za), (X[k + 1], Y(k + 1, zb1), zb1), (X[k], Y(k, zb0), zb0)][::-1], c)
        P = [(Y(q, h[q]), h[q]) for q in (k, k + 1)]
        for (y0, d0), (y1, d1) in (((None, 0), (-.5, .16)), ((-.5, .16), (-1.8, .1)), ((-1.8, .1), (-5.2, -1.7))): M.face([(X[k], P[0][0] if y0 is None else y0, h[k] + d0), (X[k + 1], P[1][0] if y0 is None else y0, h[k + 1] + d0), (X[k + 1], y1, h[k + 1] + d1), (X[k], y1, h[k] + d1)][::-1], '#f6f9fc')
    if lod == 0: [dome(M, R.uniform(-3, 3), .25 + R.random() * .3, -.1, [(r, 0), (r * .8, r * .5), (0, r * .9)], '#e6edf2', 5) for r in (.16, .1, .2)]
    return M
def neve(lod): return _neve('neve', lod, 2.7, 31)
def neveb(lod): return _neve('neveb', lod, 2.2, 47)
def nevec(lod): return _neve('nevec', lod, 1.5, 59)


def stele(lod): M = K.Mesh(f'stele-{lod}'); bx(M, -1.6, 1.6, -1.1, 1.1, -.5, .35, STE); bx(M, -1.1, 1.1, -.7, .7, .35, .7, STE_L); bx(M, -.8, .8, -.35, .35, .7, 3.1, '#c9c4b8'); bx(M, -.95, .95, -.45, .45, 3.1, 3.35, STE_L); bx(M, -.55, .55, .35, .38, 1.2, 2.6, '#8a6a3a'); [dome(M, x, .95, .35, [(.16, 0), (.2, .1), (0, .26)], c, 5) for x, c in ((-.9, ROT), (-.4, WEI), (.4, ROT), (.9, WEI))]; return M


def turm(lod):
    """A South Tyrolean village church: white nave, a square tower with paired bell windows and a needle spire of red shingles."""
    M = K.Mesh(f'turm-{lod}'); n = seg(lod, 8, 8, 4); bx(M, -4.2, 4.2, -11, 4.5, -1.5, 7, WEI); gable(M, -4.2, 4.2, -11, 4.5, 7, 4.8, .5, DACH_D, WEI, 'y'); cyl(M, 0, -11, -1.5, 6.8, 3.6, WEI, n); cyl(M, 0, -11, 6.8, 10, 3.9, DACH_D, n, .1)
    bx(M, 4.4, 8.6, -2.4, 1.8, -1.5, 19, WEI); cx, cy = 6.5, -.3; bx(M, 4.2, 8.8, -2.6, 2, 13.4, 13.7, STE_L); bx(M, 4.2, 8.8, -2.6, 2, 18.8, 19.1, STE_L); cyl(M, cx, cy, 19, 33, 2.9, '#8f3f2e', n, .05); bar(M, (cx, cy, 32.8), (cx, cy, 34.6), .06, GOL, 4); bar(M, (cx - .45, cy, 34), (cx + .45, cy, 34), .06, GOL, 4)
    for z in (14.4, 16.6): [bx(M, cx + u - .35, cx + u + .35, *sorted((y, y + t * .05)), z, z + 1.5, DARK) for u in (-.75, .75) for y, t in ((1.8, 1), (-2.4, -1))]; [bx(M, *sorted((x, x + t * .05)), cy + u - .35, cy + u + .35, z, z + 1.5, DARK) for u in (-.75, .75) for x, t in ((8.6, 1), (4.4, -1))]
    disc(M, cx, 1.86, 11.6, 1, '#f4f0e0', seg(lod, 14, 10, 6)); bar(M, (cx, 1.9, 11.6), (cx, 1.9, 12.3), .05, DARK, 3); bar(M, (cx, 1.9, 11.6), (cx + .5, 1.9, 11.5), .05, DARK, 3); bx(M, -1, 1, 4.5, 4.62, 0, 2.9, HOLZ_D); disc(M, 0, 4.56, 5.4, .9, '#34444e', seg(lod, 12, 8, 6))
    for s in (-1, 1): [glow(*sorted((s * 4.2, s * 4.25)), y - .45, y + .45, 2, 5.2, LYS) for y in (-8.6, -5.2, -1.8, 1.6)]
    return M


# ================================================================ Haleakalā
AA, AA_D, AA_L, CIN, CIN_D, SAG, NPS = '#5a504a', '#463e3a', '#6e625a', '#8a5240', '#6f4234', '#6f7a5a', '#5a3a22'
def lava(M, x0, x1, y0, y1, z0, z1, n, seed, lod): bx(M, x0, x1, y0, y1, z0, z1, AA); lod < 2 and [rubble(M, x0, x1, Y, z0 + .1, z1 - .05, n, (AA_D, AA_L, '#7a5a4c', '#64584f'), seed + s, s) for Y, s in ((y1, 1), (y0, -1))]


def ulaula(lod):
    """The summit's shelter: an eight-sided room of glass on a lava-stone base under a low roof, on its round terrace."""
    M = K.Mesh(f'ulaula-{lod}'); n = 8; r = 5.4; cyl(M, 0, 0, -3, 0, 9.5, AA_L, seg(lod, 20, 14, 8)); cyl(M, 0, 0, 0, .12, 9.3, '#a89c8c', seg(lod, 20, 14, 8)); cyl(M, 0, 0, 0, 1.15, r, AA, n); cyl(M, 0, 0, 1.15, 1.3, r + .12, '#8a7d70', n); cyl(M, 0, 0, 1.3, 2.9, r - .12, '#3c505c', n); cyl(M, 0, 0, 2.9, 3.25, r + .7, NPS, n); cyl(M, 0, 0, 3.25, 4.7, r + .7, '#6a5a4a', n, 1.2); cyl(M, 0, 0, 4.7, 5.0, 1.25, NPS, n)
    for k in range(n):
        a = math.tau * k / n; x, y = math.cos(a) * r, math.sin(a) * r; bar(M, (x, y, 1.2), (x, y, 3), .12, '#7a6450', 4); b = math.tau * (k + 1) / n; u, v = math.cos(b) * r, math.sin(b) * r
        for t in (.33, .67): bar(M, (x + (u - x) * t, y + (v - y) * t, 1.25), (x + (u - x) * t, y + (v - y) * t, 2.95), .05, '#8a745e', 4)
    bx(M, -1.1, 1.1, 4.7, 5.5, 0, 2.5, NPS); bx(M, -.9, .9, 5.5, 5.54, .1, 2.35, '#3c505c')
    for k in range(seg(lod, 16, 10, 0)): a = math.tau * (k + .5) / seg(lod, 16, 10, 1); abs(a - math.pi / 2) > .35 and bar(M, (math.cos(a) * 9, math.sin(a) * 9, 0), (math.cos(a) * 9, math.sin(a) * 9, 1.05), .05, '#7a6450', 4)
    return M


def visitor(lod):
    """The visitor centre on the crater's rim: a long low house of lava stone, a wide window wall, a flat deep-eaved roof."""
    M = K.Mesh(f'visitor-{lod}'); lava(M, -11, 11, -4, 4, -2.5, 1.2, 60, 301, lod); bx(M, -10.8, 10.8, -3.8, 3.8, 1.2, 3.2, '#8c7a66'); bx(M, -12, 12, -5.2, 5.4, 3.2, 3.5, NPS); bx(M, -12, 12, -5.2, 5.4, 3.5, 3.62, '#8a8074'); lava(M, -11.4, -8.2, -4.3, 4.3, -2.5, 4.3, 46, 311, lod)
    for k in range(7): x = -7.2 + 2.6 * k; bx(M, x - 1.1, x + 1.1, 3.8, 3.86, 1.3, 3, '#32424c'); glow(x - 1, x + 1, 3.87, 3.89, 1.4, 2.2, LYS); bx(M, x - 1.1, x + 1.1, -3.86, -3.8, 1.3, 3, '#32424c')
    bx(M, 8.6, 10.2, 3.8, 3.88, 0, 2.7, NPS); bx(M, -12, 12, 4, 8, -2.5, .06, '#a89c8c'); cyl(M, 10.8, 7.4, 0, 9, .07, '#d8d4c8', 6); usflag(M, 10.8, 7.4, 9); return M
def usflag(M, x, y, z):
    w = lambda u: .12 * math.sin(u * 2.6) * u; n = 10
    for i in range(n):
        a, b = 2.6 * i / n, 2.6 * (i + 1) / n
        for j in range(13): c = '#f3efe4' if j % 2 else '#b22234'; c = '#2f3f78' if i < 4 and j >= 6 else c; q = [(x + a, y + w(a), z - 1.55 + j * .115), (x + b, y + w(b), z - 1.55 + j * .115), (x + b, y + w(b), z - 1.55 + (j + 1) * .115), (x + a, y + w(a), z - 1.55 + (j + 1) * .115)]; M.face(q, c); M.face(q[::-1], c)
    [bx(M, x + .16 + .24 * k, x + .22 + .24 * k, y - .06, y + .1, z - .28 - .2 * j, z - .22 - .2 * j, '#f3efe4') for k in range(4) for j in range(3)]


def kalahaku(lod):
    """The overlook's shelter: a plain flat roof on stone piers, glass to the crater."""
    M = K.Mesh(f'kalahaku-{lod}'); bx(M, -5.5, 5.5, -3, 3, -3, .06, '#8f8274'); [lava(M, *p, -3, 2.7, 10, 320 + k, lod) for k, p in enumerate(((-5, -4, -2.4, 2.2), (4, 5, -2.4, 2.2)))]; lava(M, -4, 4, -2.4, -2, -3, 1, 34, 331, lod); bx(M, -4, 4, -2.25, -2.15, 1, 2.7, '#4a626e'); [bx(M, x - .05, x + .05, -2.35, -2.05, 1, 2.7, NPS) for x in (-2, 0, 2)]
    bx(M, -5.9, 5.9, -3.2, 3.2, 2.7, 3, NPS); bx(M, -5.9, 5.9, -3.2, 3.2, 3, 3.1, '#8a8074'); bx(M, -2.4, 2.4, -.5, .1, .06, .5, NPS); return M


def obs(lod):
    """Science City on the next cinder cone: three white domes on drums, a long white house and the tall stepped tower of the sun telescope."""
    M = K.Mesh(f'obs-{lod}'); W, G = '#f2f2ee', '#c9ccca'; n = seg(lod, 20, 14, 8)
    for x, y, r, h in ((-24, 2, 7, 7), (-6, 8, 4.6, 5), (6, -6, 5.6, 8)):
        cyl(M, x, y, -8, h, r * .94, W, n); cyl(M, x, y, h, h + .5, r * 1.05, G, n); dome(M, x, y, h + .5, [(r * math.cos(t * math.pi / 2 / 6), r * math.sin(t * math.pi / 2 / 6)) for t in range(6)] + [(0, r)], W, n)
        [bar(M, (x + r * 1.01 * math.cos(t), y + u, h + .5 + r * 1.01 * math.sin(t)), (x + r * 1.01 * math.cos(t + .24), y + u, h + .5 + r * 1.01 * math.sin(t + .24)), .12, G, 4) for t in [.1 + .24 * q for q in range(7)] for u in (-r * .16, r * .16) if lod < 2]
    for z0, z1, r in ((-8, 16, 10.5), (16, 27, 9.4)): cyl(M, 26, 2, z0, z1, r, W, seg(lod, 12, 12, 8)); cyl(M, 26, 2, z1 - .5, z1, r + .25, G, seg(lod, 12, 12, 8))
    cyl(M, 26, 2, 27, 37, 9.2, W, seg(lod, 12, 12, 8), 7.4); cyl(M, 26, 2, 37, 39, 7.4, G, seg(lod, 12, 12, 8), 3); bx(M, 22.5, 29.5, 9.5, 11.4, 28, 36, G); bx(M, -18, 14, -16, -9, -8, 5, W); bx(M, -18.4, 14.4, -16.4, -8.6, 5, 5.4, G); [bx(M, -16 + 4 * k, -14 + 4 * k, -9, -8.94, 2, 3.4, '#3c505c') for k in range(8)]
    bar(M, (40, -10, -8), (40, -10, 24), .5, '#c8382c', 4); [bar(M, (40, -10, z), (40, -10, z + 4), .54, W, 4) for z in (-4, 4, 12, 20)]; return M


def hq(lod):
    """Park headquarters: a brown timber ranger station with a green-grey gabled roof on a lava-stone foot, a deep porch, the flag."""
    M = K.Mesh(f'hq-{lod}'); lava(M, -8, 8, -4.5, 3.5, -2, .9, 46, 341, lod); bx(M, -7.9, 7.9, -4.4, 3.4, .9, 3.4, '#7a5a40'); planks(M, -7.9, 7.9, 3.4, .9, 3.4, 8, '#64482f'); gable(M, -8, 8, -4.5, 3.5, 3.4, 2.6, .9, '#5f6a58', '#7a5a40', 'x'); bx(M, -5, 5, 3.5, 6.6, -2, .15, '#9a8c7c'); gable(M, -5, 5, 2.4, 6.6, 2.9, 1.1, .4, '#5f6a58', None, 'x'); [bar(M, (x, 6.3, 0), (x, 6.3, 3), .12, NPS, 5) for x in (-4.6, -1.6, 1.6, 4.6)]
    [win(M, x, 3.4, 1.2, 1.6, 1.4, k % 2 == 0, frame='#e6dcc4') for k, x in enumerate((-6.4, -3.2, 3.2, 6.4))]; [win(M, x, -4.4, 1.2, 1.6, 1.4, False, -1, '#e6dcc4') for x in (-5, 0, 5)]; bx(M, -.7, .7, 3.4, 3.48, .15, 2.6, '#3a2a1e'); cyl(M, 11, 5, -1, 9, .07, '#d8d4c8', 6); usflag(M, 11, 5, 9); return M


def gate(lod):
    """The entrance: two booths under one shingled roof on lava piers."""
    M = K.Mesh(f'gate-{lod}'); [(lava(M, x - 1.3, x + 1.3, -1.6, 1.6, -1, 1, 16, 351 + int(x), lod), bx(M, x - 1.25, x + 1.25, -1.55, 1.55, 1, 2.9, '#7a5a40'), bx(M, x - 1, x + 1, 1.55, 1.6, 1.15, 2.5, '#3c505c'), glow(x - .8, x + .8, 1.6, 1.62, 1.3, 2.3, LYS)) for x in (-2.6, 2.6)]; gable(M, -4.6, 4.6, -2.2, 2.2, 2.9, 1.5, .6, '#6a5a4a', '#7a5a40', 'x'); return M
def sign(lod): M = K.Mesh(f'sign-{lod}'); lava(M, -3.6, 3.6, -.6, .6, -1, .9, 26, 361, lod); [lava(M, x - .45, x + .45, -.7, .7, -1, 2.5, 8, 365 + int(x), lod) for x in (-3.3, 3.3)]; bx(M, -2.9, 2.9, -.14, .14, .95, 2.25, NPS); [bx(M, -2.6, 2.6, *sorted((s * .14, s * .17)), z, z + .08, '#e6dcc4') for s in (1, -1) for z in (1.05, 2.08)]; [bx(M, -2.2, 2.2 - .9 * k, *sorted((s * .14, s * .17)), 1.65 - .34 * k, 1.83 - .34 * k, '#e6dcc4') for k in (0, 1) for s in (1, -1)]; return M


def blades(M, x, y, z, r, n, lod):
    """A silversword: a globe of narrow silver leaves."""
    cyl(M, x, y, z, z + r * .9, r * .45, '#aebdb4', 6, .05)
    for k in range((n, n // 2, n // 4)[lod]):
        t = math.acos(1 - 1.2 * (k + .5) / (n, n // 2, n // 4)[lod]); a = k * 2.399; d = (math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)); w = r * .1 * (1, 1.4, 2.2)[lod]; b = (x + d[0] * r * .2, y + d[1] * r * .2, z + r * .42 + d[2] * r * .2); e = (x + d[0] * r, y + d[1] * r, max(z + .02, z + r * .42 + d[2] * r)); p = (-math.sin(a) * w, math.cos(a) * w, 0)
        q = [(b[0] - p[0], b[1] - p[1], b[2]), (b[0] + p[0], b[1] + p[1], b[2]), e]; c = ('#c3cfc6', '#dde5dd', '#b4c2b9', '#eaefe8')[k % 4]; M.face(q, c); M.face(q[::-1], c)
def silver(lod): M = K.Mesh(f'silver-{lod}'); [blades(M, x, y, 0, r, 110, lod) for x, y, r in ((0, 0, .52), (1.3, .5, .4), (-1.1, .8, .44), (.4, 1.6, .32), (-.5, -1.2, .36))]; ROCKS(M, 2.2, 7, 371, lod); return M
def silverb(lod):
    """One in flower: once in its life, a spire as tall as a rider, hung with maroon heads."""
    M = K.Mesh(f'silverb-{lod}'); n = seg(lod, 9, 7, 5); blades(M, 0, 0, 0, .55, 110, lod); blades(M, 1.4, .6, 0, .4, 90, lod); cyl(M, 0, 0, .4, 2.3, .27, '#8f9c84', n, .07); m = (90, 40, 14)[lod]; w = (1, 1.5, 2.4)[lod]
    for k in range(m): t = k / m; a = k * 2.399; q = .36 * (1 - t * .72); cyl(M, math.cos(a) * q, math.sin(a) * q, .55 + 1.8 * t, .55 + 1.8 * t + .09 * w, .06 * w, ('#8a2f4a', '#a8445e', '#742640', '#c8a04a')[k % 4], 5, .035 * w)
    ROCKS(M, 1.8, 6, 381, lod); return M
def ROCKS(M, r, n, sd, lod, cols=(AA, CIN, AA_D, CIN_D)):
    R = random.Random(sd)
    for k in range((n, n, n // 2)[lod]): a, d, s = R.uniform(0, 6.28), R.uniform(.4, 1) * r, R.uniform(.12, .34); dome(M, math.cos(a) * d, math.sin(a) * d, -.1, [(s, 0), (s * .85, s * .6), (0, s * .95)], cols[k % len(cols)], 5)


def nene(lod):
    """Two nēnē, the island's goose: grey-brown barred backs, buff cheeks, black caps."""
    M = K.Mesh(f'nene-{lod}')
    for x, y, a, dn in ((0, 0, .5, 0), (1.1, .5, -.4, 1)):
        c, s = math.cos(a), math.sin(a); p = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z); n = seg(lod, 8, 6, 4); bar(M, p(-.3, 0, .34), p(.2, 0, .4), .15, '#7d6f5c', n); bar(M, p(-.5, 0, .36), p(-.2, 0, .36), .09, '#3a3530', n); bar(M, p(.16, 0, .42), p(.3, 0, .46), .1, '#b8a88c', n); lod < 2 and [bar(M, p(-.25 + .13 * k, -.15, .4), p(-.25 + .13 * k, .15, .4), .03, '#a89a84', 4) for k in range(4)]
        e = p(.42, 0, .2) if dn else p(.36, 0, .72); bar(M, p(.26, 0, .48), e, .05, '#c8b48c', 5); bar(M, e, (e[0] + .1 * c, e[1] + .1 * s, e[2] + (.0 if dn else .03)), .06, '#26221f', 5); [bar(M, p(0, v, 0), p(0, v, .28), .02, '#26221f', 3) for v in (-.07, .07)]
    return M


def watch(lod):
    """People wrapped in blankets at the rail, watching the sun come up."""
    M = K.Mesh(f'watch-{lod}'); [bar(M, (x, -1.4, 0), (x, -1.4, 1.05), .05, NPS, 4) for x in (-4, -2, 0, 2, 4)]; [bar(M, (-4.2, -1.4, z), (4.2, -1.4, z), .045, NPS, 4) for z in (.55, 1.05)]; n = seg(lod, 8, 6, 4)
    for k, (x, y, c) in enumerate(((-3.3, -.7, '#c8382c'), (-2.6, -.6, '#3a6a8a'), (-1.1, -.8, '#d9a832'), (.2, -.6, '#6a4f8a'), (.8, -.7, '#4a7a5a'), (2.4, -.8, '#d8d0bc'), (3.1, -.5, '#b8583a'))): cyl(M, x, y, 0, .5, .16, '#33383e', n); cyl(M, x, y, .45, 1.45, .34, c, n, .17); cyl(M, x, y, 1.44, 1.7, .12, ('#e0b392', '#a8754e', '#c99468')[k % 3], n); dome(M, x, y, 1.64, [(.14, 0), (.13, .1), (0, .18)], ('#2a2420', '#c8382c', '#4a3826')[k % 3], n)
    return M
def tentx(M, c0, c1, lod):
    [bar(M, (x, y, 0), (x, y, 2.1), .04, '#c9cdcf', 4) for x in (-1.5, 1.5) for y in (-1.5, 1.5)]; A_ = [(-1.6, -1.6), (1.6, -1.6), (1.6, 1.6), (-1.6, 1.6)]
    for k in range(4): a, b = A_[k], A_[(k + 1) % 4]; q = [(*a, 2.15), (*b, 2.15), (0, 0, 3.1)]; c = (c0, c1)[k % 2]; M.face(q, c); M.face(q[::-1], c); v = [(*a, 1.9), (*b, 1.9), (*b, 2.15), (*a, 2.15)]; M.face(v, c); M.face(v[::-1], c)
def aid(lod): M = K.Mesh(f'aid-{lod}'); tentx(M, '#2f6f9a', '#f3efe4', lod); bx(M, -1.4, 1.4, 1, 1.6, .7, .78, '#d8d0bc'); [cyl(M, -1.2 + .22 * k, 1.3, .78, .95, .05, ('#f0a03a', '#f3efe4')[k % 2], 5) for k in range(11)]; bx(M, 1.8, 2.5, .8, 1.3, 0, .5, '#c8382c'); [person(M, x, y, 0, c, n=seg(lod, 7, 6, 4)) for x, y, c in ((-.6, .4, '#2f6f9a'), (.6, .5, '#f0a03a'), (2.4, 2, '#4a7a5a'))]; return M
def suv(lod, c='#5f7482'): M = ES.furgo(lod); M.name = f'suv-{lod}'; return recol(M, {'#e6e1d4': c, '#8c3a30': AA_D})
def suvb(lod): M = suv(lod, '#a83a2c'); M.name = f'suvb-{lod}'; return M
def car(lod): M = ES.coche(lod, '#dfe2e0'); M.name = f'car-{lod}'; return M
def carb(lod): M = ES.coche(lod, '#3f5f6f'); M.name = f'carb-{lod}'; return M
def recol(M, m):
    for a in ('c', 'cols', 'col', 'colors'):
        if hasattr(M, a): L = getattr(M, a); q = {K.rgb(a_): b_ for a_, b_ in m.items()}; L[:] = [K.rgb(q[x]) if x in q else x for x in L]
    return M
def bus(lod):
    """The sunrise tour's small coach, white with an orange stripe."""
    M = K.Mesh(f'bus-{lod}'); n = seg(lod, 12, 8, 6); bx(M, -1.15, 1.15, -3.8, 3.8, .5, 2.9, '#f3efe4'); bx(M, -1.17, 1.17, -3.82, 3.82, 1.02, 1.25, '#e8862c'); bx(M, -1.17, 1.17, -3.4, 3.4, 1.6, 2.5, GLASS); bx(M, -1, 1, 3.8, 3.84, 1.35, 2.6, GLASS); bx(M, -1, 1, -3.84, -3.8, 1.7, 2.5, GLASS); [ES.tyre(M, s * 1.05, y, .42, .42, .13, n) for s in (-1, 1) for y in (-2.4, 2.5)]; [cyl(M, s * .8, 3.84, .7, .9, .12, '#f4efd8', 6) for s in (-1, 1)]; return M
def aacrag(lod): M = K.Mesh(f'aacrag-{lod}'); NZ.cragm(M, 9, 6, 6, 91, lod, (AA, AA_D, AA_L, CIN_D), moss=False); return M
def aacragb(lod): M = K.Mesh(f'aacragb-{lod}'); NZ.cragm(M, 5.5, 3.2, 4.5, 93, lod, (CIN, CIN_D, AA), moss=False); return M
def bench(lod): M = K.Mesh(f'bench-{lod}'); lava(M, -1.2, -.8, -.3, .3, -.4, .42, 4, 391, lod); lava(M, .8, 1.2, -.3, .3, -.4, .42, 4, 392, lod); bx(M, -1.4, 1.4, -.35, .35, .42, .52, NPS); return M
def feather(lod):
    """A tall sail flag in sunrise bands."""
    M = K.Mesh(f'feather-{lod}'); bar(M, (0, 0, 0), (0, 0, 4.4), .04, '#c9cdcf', 4); C = ('#6a3a6a', '#c8445a', '#e8862c', '#f2c24a', '#f7e6b4'); P = [(1.0, .05), (1.06, .8), (1.0, 1.6), (.86, 2.4), (.6, 3.0), (.08, 3.3)]
    for k, ((a, z0), (b, z1)) in enumerate(zip(P, P[1:])): q = [(.05, 0, 1.05 + z0), (a, .1, 1.05 + z0), (b, .1, 1.05 + z1), (.05, 0, 1.05 + z1)]; M.face(q, C[k]); M.face(q[::-1], C[k])
    return M


# ================================================================ Wuling
SLT, SLT_D, SLT_L, CON, RED_T, TEAL, BLU_T = '#6f7276', '#585b60', '#8a8d8f', '#c4c1b8', '#b5342a', '#2f7a74', '#3f7fae'
def portal(lod):
    """The mouth of the tunnel at Dayuling, where the old highway goes on west: coursed slate, a concrete arch, dark within, a name stone over it."""
    M = K.Mesh(f'portal-{lod}'); n = seg(lod, 14, 10, 6); P = [(math.cos(math.pi * k / n) * 3.6, 2.2 + math.sin(math.pi * k / n) * 3.2) for k in range(n + 1)]; P = [(3.6, 0), *P, (-3.6, 0)]
    M.face([(x, -1.2, z) for x, z in P][::-1], '#17191b'); [M.quad((a, .6, b), (a, -1.2, b), (c, -1.2, d), (c, .6, d), '#4a4d50') for (a, b), (c, d) in zip(P, P[1:])]
    Q = [(x * 1.16, z * 1.08 + .1) for x, z in P]; [M.quad((a, .62, b), (c, .62, d), (g, .62, h_), (e, .62, f_), CON) for (a, b), (c, d), (e, f_), (g, h_) in zip(P, P[1:], Q, Q[1:])]
    for s in (-1, 1): bx(M, *sorted((s * 4.1, s * 9.5)), -2, .5, -2, 7.4, SLT); lod < 2 and rubble(M, *sorted((s * 4.2, s * 9.4)), .5, .2, 7.2, 54, (SLT_D, SLT_L, '#7d8084'), 400 + s)
    bx(M, -4.2, 4.2, -2, .5, 5.9, 7.4, SLT); bx(M, -9.8, 9.8, -2.2, .8, 7.4, 8, CON); bx(M, -2.2, 2.2, .5, .62, 6.05, 7.1, '#e6e1d4'); [bx(M, x - .28, x + .28, .62, .66, 6.3, 6.85, RED_T) for x in (-1.3, -.45, .45, 1.3)]; return M


def swoop(M, x0, x1, y0, y1, z, rise, over, col, lod, ridge=RED_T):
    """A temple roof: two slopes with a sag and a ridge curling up at the ends."""
    n = (10, 6, 3)[lod]; m = (y0 + y1) / 2; X = [x0 - over + (x1 - x0 + 2 * over) * k / n for k in range(n + 1)]; c = (x0 + x1) / 2; w = (x1 - x0) / 2 + over; lift = lambda x: .55 * (abs(x - c) / w) ** 3
    for a, b in zip(X, X[1:]):
        for s, ye in ((1, y1 + over), (-1, y0 - over)):
            p = lambda x: [(x, ye, z - .25 + lift(x)), (x, (ye + m) / 2, z + rise * .38 + lift(x)), (x, m, z + rise + lift(x))]; A_, B_ = p(a), p(b)
            for i in (0, 1): q = [A_[i], B_[i], B_[i + 1], A_[i + 1]]; q = q if s > 0 else q[::-1]; M.face(q, col); M.face(q[::-1], '#7a4a34')
        M.quad((a, m - .12, z + rise + lift(a)), (b, m - .12, z + rise + lift(b)), (b, m - .12, z + rise + .35 + lift(b) * 1.5), (a, m - .12, z + rise + .35 + lift(a) * 1.5), ridge); M.quad((b, m + .12, z + rise + lift(b)), (a, m + .12, z + rise + lift(a)), (a, m + .12, z + rise + .35 + lift(a) * 1.5), (b, m + .12, z + rise + .35 + lift(b) * 1.5), ridge)
def shrine(lod):
    """A roadside earth-god shrine: a small red-pillared hall with an upswept orange roof, lanterns, an incense burner."""
    M = K.Mesh(f'shrine-{lod}'); bx(M, -2.6, 2.6, -2, 2.6, -1.5, .35, SLT_L); bx(M, -1.9, 1.9, -1.6, .4, .35, 2.5, '#d8cdb8'); bx(M, -1.2, 1.2, .4, .42, .5, 2.2, '#3a1a14'); glow(-1, 1, .43, .45, .6, 1.4, '#ffb060'); [cyl(M, x, 1.7, .35, 2.5, .12, RED_T, 6) for x in (-1.8, 1.8)]; swoop(M, -2, 2, -1.7, 1.9, 2.6, 1, .35, '#d07a34', lod)
    for x in (-1.1, 1.1): dome(M, x, 1.75, 1.75, [(.08, 0), (.24, .12), (.24, .3), (.08, .42)], '#d8322a', 8); glow(x - .1, x + .1, 1.68, 1.98, 1.85, 2.05, '#ffb060')
    cyl(M, 0, 2.2, .35, .9, .26, '#8a6a34', 7, .32); return M


def station(lod, w=9, wall='#d9d2c2', base=SLT):
    """The park station at Xiaofengkou: two floors, slate below, pale render above, broad brown roofs."""
    M = K.Mesh(f'station-{lod}'); bx(M, -w, w, -5, 5, -4, 3.3, base); lod < 2 and [rubble(M, -w, w, s * 5, -.5, 3.2, 70, (SLT_D, SLT_L, '#7d8084'), 410 + s, s) for s in (1, -1)]; bx(M, -w, w, -5, 5, 3.3, 6.3, wall); gable(M, -w, w, -5, 5, 6.3, 3, 1, '#7a4a38', wall, 'x'); bx(M, -2.6, 2.6, 5, 7.4, -4, 5.6, wall); gable(M, -2.6, 2.6, 4.4, 7.4, 5.6, 2, .5, '#7a4a38', wall, 'y')
    k = (6, 6, 4)[lod]
    for z, f in ((.9, 0), (4, 1)): [win(M, -w + 1.6 + (2 * w - 3.2) * i / (k - 1), 5, z, 1.5, 1.5, (i + f) % 2 == 0, frame='#8a5a3a') for i in range(k) if abs(-w + 1.6 + (2 * w - 3.2) * i / (k - 1)) > 3.4]; [win(M, -w + 1.6 + (2 * w - 3.2) * i / (k - 1), -5, z, 1.5, 1.5, False, -1, '#8a5a3a') for i in range(k)]
    bx(M, -1.2, 1.2, 7.4, 7.46, 0, 2.6, '#34444e'); glow(-1, 1, 7.47, 7.49, .2, 2.4, LYS); bx(M, -1.8, 1.8, 7.4, 7.5, 3.1, 3.9, '#6b3f22'); [bx(M, x - .2, x + .2, 7.5, 7.53, 3.3, 3.7, '#f3efe4') for x in (-1.2, -.6, 0, .6, 1.2)]; bx(M, -w, w, 5, 9, -4, .05, SLT_L); return M
def lodge(lod):
    """Songxue Lodge: a long mountain hotel, three floors of slate and timber, a steep brown roof with dormers, lit windows."""
    M = K.Mesh(f'lodge-{lod}'); w = 17; bx(M, -w, w, -6, 6, -5, 3.4, SLT); lod < 2 and rubble(M, -w, w, 6, 0, 3.2, 90, (SLT_D, SLT_L, '#7d8084'), 420); bx(M, -w, w, -6, 6, 3.4, 9.6, '#b08a62'); [bx(M, x - .14, x + .14, 6, 6.12, 3.4, 9.6, '#6b4630') for x in range(-17, 18, 3)]; gable(M, -w, w, -6, 6, 9.6, 5.4, 1.2, '#5f4438', '#b08a62', 'x'); k = (11, 11, 6)[lod]
    for f, z in enumerate((.8, 4.1, 7.1)): [win(M, -w + 1.5 + (2 * w - 3) * i / (k - 1), 6, z, 1.6, 1.7, (i * 2 + f) % 3 != 0, frame='#e0d4bc') for i in range(k)]; [win(M, -w + 1.5 + (2 * w - 3) * i / (k - 1), -6, z, 1.6, 1.7, False, -1, '#e0d4bc') for i in range(k) if lod < 2]
    for x in (-10, 0, 10): bx(M, x - 1.5, x + 1.5, 2.6, 6.3, 9.6, 12, '#b08a62'); gable(M, x - 1.5, x + 1.5, 2, 6.3, 12, 1.5, .4, '#5f4438', '#b08a62', 'y'); win(M, x, 6.3, 10.1, 1.5, 1.4, True, frame='#e0d4bc')
    bx(M, -4, 4, 6, 9.4, -5, .1, SLT_L); bx(M, -4.4, 4.4, 6, 9.6, 3.2, 3.5, '#5f4438'); [cyl(M, x, 9.2, .1, 3.2, .2, '#6b4630', 6) for x in (-4, 4)]; return M
def cafe(lod):
    """The old lodge at the bend, now a café: a tall A-frame of brown shingles with glass to the valley, a terrace, umbrellas."""
    M = K.Mesh(f'cafe-{lod}'); bx(M, -7, 7, -4.5, 4.5, -4, 1, SLT)
    for s in (-1, 1): q = [(-7.4, s * 5.6, .8), (7.4, s * 5.6, .8), (7.4, 0, 9.2), (-7.4, 0, 9.2)]; q = q if s > 0 else q[::-1]; M.face(q, '#6a4636'); M.face(q[::-1], '#4a3228')
    for x, s in ((7, 1), (-7, -1)): q = [(x, -4.6, 1), (x, 4.6, 1), (x, 0, 8.4)]; M.face(q if s > 0 else q[::-1], '#3c505c'); [bar(M, (x + s * .05, y, 1), (x + s * .05, y, 8.4 - abs(y) * 1.6), .08, '#e0d4bc', 4) for y in (-3, -1.5, 0, 1.5, 3)]; bar(M, (x + s * .05, -3.2, 3.2), (x + s * .05, 3.2, 3.2), .08, '#e0d4bc', 4); glow(*sorted((x, x + s * .04)), -2.8, 2.8, 1.2, 2.9, LYS)
    for x in (-3.6, 0, 3.6): bx(M, x - 1.1, x + 1.1, 3.6, 5.2, 1.6, 3.9, '#e0d4bc'); bx(M, x - .9, x + .9, 5.2, 5.24, 1.8, 3.6, '#34444e'); glow(x - .8, x + .8, 5.25, 5.27, 1.9, 3.5, LYS); bx(M, x - 1.3, x + 1.3, 3, 5.4, 3.9, 4.05, '#4a3228')
    bx(M, -9, 9, 5.6, 11, -4, .1, '#a08668'); [cyl(M, x, 8.6, .1, 2.5, .04, IRON, 4) or cyl(M, x, 8.6, 2.2, 2.8, 1.5, c, seg(lod, 8, 8, 5), .05) or cyl(M, x, 8.6, .8, .88, .6, HOLZ_L, 6) for x, c in ((-6, TEAL), (-2, '#f0e6d0'), (2, TEAL), (6, '#f0e6d0'))]; return M


def stone(lod):
    """The pass stone: a tall slab of grey marble on a stepped base, its name cut in red down the face."""
    M = K.Mesh(f'stone-{lod}'); bx(M, -2.2, 2.2, -1.4, 1.4, -1, .25, SLT_L); bx(M, -1.6, 1.6, -.9, .9, .25, .55, SLT); P = [(-.85, .55), (.85, .55), (.95, 2.2), (.8, 3.3), (.25, 3.75), (-.45, 3.6), (-.9, 2.9), (-.95, 1.6)]; M.face([(x, .28, z) for x, z in P][::-1], '#d8d6d0'); M.face([(x, -.28, z) for x, z in P], '#c4c2bc'); [M.quad((a, -.28, b), (a, .28, b), (c, .28, d), (c, -.28, d), '#b4b2ac') for (a, b), (c, d) in zip(P, P[1:] + P[:1])]
    S = lambda x, z, u, v: bar(M, (x, .3, z), (u, .3, v), .032, RED_T, 4)
    if lod < 2:   # (two characters and the height: strokes, not a font)
        for a in ((-.4, 3.1, .25, 3.1), (-.3, 2.85, .1, 2.85), (-.28, 2.7, -.28, 2.35), (-.06, 2.85, -.06, 2.35), (-.06, 2.6, .12, 2.6), (-.45, 2.32, .12, 2.38), (.12, 3.3, .42, 2.35), (.42, 2.35, .48, 2.5), (.36, 3.2, .44, 3.08)): S(*a)
        for a in ((0, 2.15, 0, 1.98), (-.25, 2.1, -.25, 1.98), (.25, 2.1, .25, 1.98), (-.25, 1.98, .25, 1.98), (-.25, 1.88, -.45, 1.7), (-.25, 1.88, -.05, 1.72), (-.38, 1.62, -.12, 1.62), (-.25, 1.62, -.25, 1.3), (.02, 1.86, .46, 1.86), (.08, 1.74, .4, 1.74), (.08, 1.74, .08, 1.42), (.4, 1.74, .4, 1.42), (.08, 1.58, .4, 1.58), (.08, 1.42, .4, 1.42), (.14, 1.4, .02, 1.28), (.32, 1.4, .46, 1.28)): S(*a)
        bx(M, -.5, .5, .28, .31, .8, 1.02, RED_T)
    return M
def deck(lod): M = K.Mesh(f'deck-{lod}'); bx(M, -7, 7, -3, 3, -.1, .25, '#9a7a5a'); [bx(M, x - .15, x + .15, y - .15, y + .15, -4, -.1, '#6b4630') for x in (-6.5, 0, 6.5) for y in (-2.6, 2.6)]; [bar(M, (x, -2.9, .25), (x, -2.9, 1.35), .06, '#6b4630', 4) for x in range(-7, 8, 2)]; [bar(M, (-7, -2.9, z), (7, -2.9, z), .05, '#6b4630', 4) for z in (.8, 1.35)]; n = seg(lod, 8, 6, 4); [person(M, x, -2.2, .25, c, h=h_, n=n) for x, c, h_ in ((-5, '#d8432f', '#e0b392'), (-4.2, '#2f7a74', '#d8a884'), (-1.2, '#f0c23a', '#e0b392'), (1.6, '#f3efe4', '#d8a884'), (2.4, '#3f7fae', '#e0b392'), (5.2, '#8a5aa0', '#d8a884'))]; return M
def block(lod): M = K.Mesh(f'block-{lod}'); [(bx(M, x - .55, x + .55, -.14, .14, -.5, .56, '#d4d1c6'), [bx(M, x - .55 + .37 * k, x - .37 + .37 * k, *sorted((s * .14, s * .152)), .24, .46, '#26221f' if k % 2 else '#eab42a') for k in range(3) for s in (1, -1)]) for x in (-2, 0, 2)]; return M


def tea(lod):
    """A hot-food van at the roadside: a blue truck with its side up, steamers, tea eggs, a red-and-yellow awning."""
    M = K.Mesh(f'tea-{lod}'); n = seg(lod, 12, 8, 6); truck_(M, n); bx(M, -2.6, 1, -.9, .9, .85, 2.5, '#e6e1d4'); bx(M, -2.4, .8, .9, .94, 1.3, 2.4, DARK); glow(-2.3, .7, .94, .96, 1.9, 2.35, LYS); m = 8
    for k in range(m): a, b = -2.7 + 3.8 * k / m, -2.7 + 3.8 * (k + 1) / m; q = [(a, .9, 2.55), (b, .9, 2.55), (b, 2.3, 2.15), (a, 2.3, 2.15)]; c = (RED_T, '#f2c24a')[k % 2]; M.face(q, c); M.face(q[::-1], c)
    bx(M, -2.5, .9, .95, 1.5, 1.15, 1.22, '#b9bdbf'); [(cyl(M, x, 1.22, 1.22, 1.5, .24, '#c99a5a', n), cyl(M, x, 1.22, 1.5, 1.56, .25, '#a87a42', n)) for x in (-2.1, -1.5)]; cyl(M, -.6, 1.22, 1.22, 1.55, .26, '#8a8d8f', n); dome(M, -.6, 1.22, 1.5, [(.24, 0), (.2, .06), (0, .1)], '#6a4630', n); [person(M, x, y, 0, c, n=seg(lod, 7, 6, 4)) for x, y, c in ((-1.8, 2.5, '#d8432f'), (-.4, 2.7, '#2f7a74'), (1.8, 2.1, '#f3efe4'))]; return M
def truck_(M, n, col='#3f7fae'):
    """The island's little blue truck, along x, its cab at +x."""
    bx(M, 1.1, 2.7, -.85, .85, .5, 1.25, col); P = [(1.1, 1.25), (1.2, 1.95), (2.1, 1.95), (2.7, 1.25)]
    for s in (-1, 1): q = [(x, s * .82, z) for x, z in P]; M.face(q if s < 0 else q[::-1], GLASS)
    for (a, b), (c, d) in zip(P, P[1:]): M.quad((a, -.82, b), (a, .82, b), (c, .82, d), (c, -.82, d), col if b > 1.9 and d > 1.9 else GLASS)
    bx(M, -2.7, 1.05, -.9, .9, .72, .85, '#2f5f86'); bx(M, -2.6, 2.6, -.75, .75, .42, .6, DARK); [cyl(M, 2.7, y, .78, .96, .1, '#f4efd8', 6) for y in (-.6, .6)]
    for x in (-1.7, 1.9):
        for y in (-.8, .8): q = [(x + math.cos(t) * .36, y + (.1 if y > 0 else -.1), .36 + math.sin(t) * .36) for t in [math.tau * k / n for k in range(n)]]; M.face(q if y < 0 else q[::-1], '#26221f'); r_ = [(x + math.cos(t) * .18, y + (.11 if y > 0 else -.11), .36 + math.sin(t) * .18) for t in [math.tau * k / n for k in range(n)]]; M.face(r_ if y < 0 else r_[::-1], '#c4c6c6'); bar(M, (x, y - .09, .36), (x, y + .09, .36), .36, '#26221f', n)
def truck(lod): M = K.Mesh(f'truck-{lod}'); truck_(M, seg(lod, 12, 8, 6)); [bx(M, -2.7, 1.05, *sorted((s * .86, s * .9)), .85, 1.2, '#3f7fae') for s in (-1, 1)]; bx(M, -2.7, -2.66, -.9, .9, .85, 1.2, '#3f7fae'); R = random.Random(5); [bx(M, x - .3, x + .3, y - .25, y + .25, .85, .85 + R.uniform(.25, .6), c) for x, y, c in ((-2.2, -.4, '#8aa05a'), (-2.2, .4, '#d8c9a0'), (-1.4, 0, '#8aa05a'), (-.6, -.4, '#c86a3a'), (-.5, .4, '#d8c9a0'), (.3, 0, '#8aa05a'))]; return M
def scooters(lod):
    """Five scooters leaning in a row, helmets on the seats."""
    M = K.Mesh(f'scooters-{lod}'); n = seg(lod, 9, 7, 5)
    for k, c in enumerate(('#d8432f', '#f3efe4', '#2f7a74', '#3a3f44', '#f0c23a')):
        x = -1.6 + .8 * k; [bar(M, (x - .05, y, .25), (x + .05, y, .25), .25, '#26221f', n) for y in (-.62, .62)]; bx(M, x - .16, x + .16, -.85, -.05, .4, .75, c); bx(M, x - .14, x + .14, -.8, -.1, .75, .85, '#26221f'); bx(M, x - .16, x + .16, -.1, .4, .28, .38, '#3a3f44'); q = [(x - .2, .42, .3), (x + .2, .42, .3), (x + .16, .55, 1), (x - .16, .55, 1)]; M.face(q, c); M.face(q[::-1], c); bar(M, (x, .62, .3), (x, .5, 1.08), .04, '#3a3f44', 4); bar(M, (x - .32, .46, 1.08), (x + .32, .46, 1.08), .025, '#26221f', 4); bx(M, x - .08, x + .08, .52, .6, .85, 1, '#f4efd8'); dome(M, x, -.4, .85, [(.15, 0), (.14, .1), (0, .2)], ('#f3efe4', '#d8432f')[k % 2], 6)
    return M
def coach(lod):
    M = K.Mesh(f'coach-{lod}'); n = seg(lod, 12, 8, 6); bx(M, -1.2, 1.2, -5.2, 5.2, .5, 3.2, '#f3efe4'); bx(M, -1.22, 1.22, -5.22, 5.22, .9, 1.35, TEAL); bx(M, -1.22, 1.22, -4.8, 4.8, 1.75, 2.75, GLASS); bx(M, -1.05, 1.05, 5.2, 5.24, 1.3, 2.85, GLASS); bx(M, -1.05, 1.05, -5.24, -5.2, 1.9, 2.7, GLASS); [ES.tyre(M, s * 1.1, y, .46, .46, .13, n) for s in (-1, 1) for y in (-3.3, 3.4)]; [cyl(M, s * .85, 5.24, .7, .9, .12, '#f4efd8', 6) for s in (-1, 1)]; return M
def kar(lod): M = ES.coche(lod, '#eeeeea'); M.name = f'kar-{lod}'; return M
def karb(lod): M = ES.coche(lod, '#8a9298'); M.name = f'karb-{lod}'; return M
def taxi(lod): M = ES.coche(lod, '#f0b81e'); M.name = f'taxi-{lod}'; bx(M, -.28, .28, -.5, -.3, 1.45, 1.6, '#f3efe4'); return M
def shimen(lod): M = K.Mesh(f'shimen-{lod}'); NZ.cragm(M, 11, 8, 7, 97, lod, (SLT, SLT_D, SLT_L, '#7c7a70'), moss=False); return M
def shimenb(lod): M = K.Mesh(f'shimenb-{lod}'); NZ.cragm(M, 6, 3.6, 4.5, 99, lod, (SLT_D, SLT, '#7c7a70'), moss=False); return M
def mast(lod): M = K.Mesh(f'mast-{lod}'); bx(M, -2.4, 2.4, -2, 2, -2, 2.8, '#e6e1d4'); bx(M, -2.7, 2.7, -2.3, 2.3, 2.8, 3, SLT); win(M, 0, 2, 1, 1.3, 1.2, True); cyl(M, 4, 0, -1, 10, .12, '#d8d6d0', 5, .05); [bar(M, (4 - .7, 0, z), (4 + .7, 0, z), .03, '#8a8d8f', 4) for z in (9.6, 7.5)]; [dome(M, 4 + u, 0, 9.6, [(.12, 0), (.1, .1), (0, .14)], '#3a3f44', 6) for u in (-.7, .7)]; return M
def memo(lod): M = K.Mesh(f'memo-{lod}'); bx(M, -2.6, 2.6, -2.6, 2.6, -2, .3, SLT_L); bx(M, -1.7, 1.7, -1.7, 1.7, .3, .9, SLT); bx(M, -.8, .8, -.8, .8, .9, 1.8, '#d8d6d0'); cyl(M, 0, 0, 1.8, 7.4, .78, '#d8d6d0', 4, .42); cyl(M, 0, 0, 7.4, 8, .42, '#d8d6d0', 4, .02); bx(M, -.5, .5, .8, .84, 1, 1.7, RED_T); return M
def bannr(lod):
    """A tall cloth banner, teal and cloud-white."""
    M = K.Mesh(f'bannr-{lod}'); bar(M, (0, 0, 0), (0, 0, 4), .04, '#c9cdcf', 4); bar(M, (0, 0, 3.9), (.9, 0, 3.9), .025, '#c9cdcf', 4)
    for k, c in enumerate((TEAL, '#f3efe4', '#e88fb0', '#f3efe4', TEAL)): q = [(.05, .05 * math.sin(k), 3.85 - .55 * k), (.85, .12, 3.85 - .55 * k), (.85, .12, 3.3 - .55 * k), (.05, .05 * math.sin(k + 1), 3.3 - .55 * k)]; M.face(q, c); M.face(q[::-1], c)
    return M
def bencht(lod): M = K.Mesh(f'bencht-{lod}'); bx(M, -1.2, 1.2, -.25, .25, .4, .5, '#9a7a5a'); [bx(M, x - .1, x + .1, -.2, .2, -.3, .4, SLT) for x in (-.9, .9)]; return M


# ================================================================ Snaefell
WHT_, BLK, TRAM_R, SLAT, GRN_, STRAW = '#f4f2ea', '#26282a', '#9c2f2a', '#62686c', '#2f5f44', '#d8b862'
def inn(lod):
    """The white inn on the outside of the corner: two floors, black window frames, a slate roof with big end chimneys, benches on the bank, a balcony for the race."""
    M = K.Mesh(f'inn-{lod}'); bx(M, -11, 11, -5, 5, -3, 6, WHT_); gable(M, -11, 11, -5, 5, 6, 3.4, .5, SLAT, WHT_, 'x'); bx(M, -11.05, 11.05, -5.05, 5.05, -3, .6, BLK); bx(M, 5, 11.6, 5, 9, -3, 6.2, WHT_); gable(M, 5, 11.6, 4, 9, 6.2, 2.6, .4, SLAT, WHT_, 'y'); bx(M, 4.95, 11.65, 4.95, 9.05, -3, .6, BLK)
    for f, z in enumerate((1.1, 3.9)): [win(M, x, 5, z, 1.2, 1.5, (k + f) % 2 == 0, frame=BLK) for k, x in enumerate((-9.2, -6.4, -3.6, 2.4)) if not (f == 1 and k in (1, 2))]; [win(M, x, 9, z, 1.4, 1.5, k == f, frame=BLK) for k, x in enumerate((6.8, 9.8))]; [win(M, x, -5, z, 1.2, 1.5, False, -1, BLK) for x in (-8, -4, 0, 4, 8) if lod < 2]
    bx(M, -8.4, -1.4, 5, 7.2, 3.3, 3.5, '#8a8d8f'); [bar(M, (x, 7.1, 3.5), (x, 7.1, 4.5), .04, BLK, 4) for x in (-8.3, -6.6, -4.9, -3.2, -1.5)]; bar(M, (-8.4, 7.1, 4.5), (-1.4, 7.1, 4.5), .05, BLK, 4); [bar(M, (x, 7, 0), (x, 7, 3.3), .09, BLK, 5) for x in (-8.2, -1.6)]
    bx(M, -.5, .9, 5, 5.1, .0, 2.3, TRAM_R); bx(M, -10.6, -.8, 5.02, 5.08, 2.75, 3.15, BLK); [bx(M, -9.8 + .85 * k, -9.35 + .85 * k, 5.08, 5.11, 2.83, 3.06, '#e8c860') for k in range(10)]
    for x in (-9.6, 9.6): bx(M, x - 1, x + 1, -.6, .6, 8, 11, WHT_); [cyl(M, x + u, 0, 11, 11.6, .17, '#b0583a', 6) for u in (-.5, 0, .5)]
    for x in (-9, -6, -3): bx(M, x - .9, x + .9, 9.6, 10.1, .68, .76, HOLZ_L); [bx(M, x - .9, x + .9, y, y + .28, .4, .46, HOLZ_L) for y in (9, 10.4)]; [person(M, x + u, y, .05, c, n=seg(lod, 7, 6, 4)) for u, y, c in ((-.5, 9.1, TRAM_R), (.4, 10.6, '#2f5f8a'))]
    return M
def cottage(lod):
    """A white Manx cottage, low under slate, a red door."""
    M = K.Mesh(f'cottage-{lod}'); bx(M, -5.5, 5.5, -2.8, 2.8, -2, 2.9, WHT_); gable(M, -5.5, 5.5, -2.8, 2.8, 2.9, 2.3, .25, SLAT, WHT_, 'x'); bx(M, -.5, .5, 2.8, 2.88, 0, 2, TRAM_R); [win(M, x, 2.8, .9, 1, 1.1, x < 0, frame=GRN_) for x in (-3.5, 3.5, 1.8, -1.8)]; [win(M, x, -2.8, .9, 1, 1.1, False, -1, GRN_) for x in (-3, 3)]; [(bx(M, x - .5, x + .5, -.45, .45, 4.4, 6, WHT_), cyl(M, x, 0, 6, 6.5, .16, '#b0583a', 6)) for x in (-5, 5)]; return M


def track(M, x0, x1, y, lod):
    bx(M, x0, x1, y - 1.5, y + 1.5, -1.2, .02, '#8a857c'); [bx(M, x0, x1, y + s * .53 - .04, y + s * .53 + .04, .08, .2, '#8f8a84') for s in (-1, 1)]; bx(M, x0, x1, y - .06, y + .06, .08, .24, '#7a5a44'); m = int((x1 - x0) / (.8, 1.6, 4)[lod]); [bx(M, x0 + (x1 - x0) * (k + .5) / m - .12, x0 + (x1 - x0) * (k + .5) / m + .12, y - 1, y + 1, .0, .09, '#5f4c3c') for k in range(m)]
def tram(lod):
    """The electric tram up the mountain: a cream and crimson car with a clerestory and two trolley bows, on its own track under its wire."""
    M = K.Mesh(f'tram-{lod}'); track(M, -20, 20, 0, lod); n = seg(lod, 10, 7, 5); CRM = '#efe2bc'; bx(M, -5.6, 5.6, -1.1, 1.1, .75, 1.75, TRAM_R); bx(M, -5.62, 5.62, -1.12, 1.12, 1.7, 1.8, '#d8b24a'); bx(M, -5.6, 5.6, -1.08, 1.08, 1.8, 2.85, GLASS); bx(M, -6, 6, -1.2, 1.2, 2.85, 3.05, CRM); bx(M, -4.8, 4.8, -.65, .65, 3.05, 3.4, CRM); bx(M, -4.9, 4.9, -.75, .75, 3.4, 3.46, '#8a8d8f')
    for s in (-1, 1): [bx(M, x - .07, x + .07, *sorted((s * 1.08, s * 1.13)), 1.8, 2.85, CRM) for x in [-5.5 + 1.1 * k for k in range(11)]]
    [bx(M, *sorted((s * 5.6, s * 5.64)), -.9, .9, 1.8, 2.75, GLASS) for s in (-1, 1)]; [bx(M, *sorted((s * 5.6, s * 5.63)), -1, 1, .8, 1.7, CRM) for s in (-1, 1)]
    for x in (-3.8, -2.4, 2.4, 3.8): [bar(M, (x, y - .05, .5), (x, y + .05, .5), .34, BLK, n) for y in (-.55, .55)]
    bx(M, -4.6, -1.6, -.7, .7, .45, .75, BLK); bx(M, 1.6, 4.6, -.7, .7, .45, .75, BLK); [(bar(M, (x, -.6, 3.45), (x + .4, -.6, 5.3), .03, '#3a3f44', 4), bar(M, (x, .6, 3.45), (x + .4, .6, 5.3), .03, '#3a3f44', 4), bar(M, (x + .4, -.9, 5.3), (x + .4, .9, 5.3), .03, '#3a3f44', 4)) for x in (-3, 3)]
    bar(M, (-20, 0, 5.35), (20, 0, 5.35), .02, '#3a3f44', 3); [(bar(M, (x, 2.3, -1), (x, 2.3, 6), .1, GRN_, 6), bar(M, (x, 2.3, 5.6), (x, 0, 5.6), .05, GRN_, 4)) for x in (-18, 0, 18)]; return M
def halt(lod):
    """The mountain halt: a green and cream timber shelter on a low platform, a name board, waiting people."""
    M = K.Mesh(f'halt-{lod}'); bx(M, -9, 9, -3, 3, -1.5, .3, '#a8a397'); bx(M, -5, 5, -2.4, .4, .3, 2.9, '#e9e0c4'); bx(M, -5.04, 5.04, -2.44, .44, .3, 1.2, GRN_); gable(M, -5, 5, -2.4, .4, 2.9, 1.2, .7, TRAM_R, '#e9e0c4', 'x'); [win(M, x, .4, 1.3, 1.3, 1.1, x == 0, frame=GRN_) for x in (-3.3, 0, 3.3)]; bx(M, 6, 8.6, -.06, .06, 1.6, 2.2, GRN_); bx(M, 6.2, 8.4, .06, .08, 1.82, 1.98, '#f4f2ea'); [bar(M, (x, 0, .3), (x, 0, 1.6), .05, GRN_, 4) for x in (6.2, 8.4)]; [person(M, x, 1.6, .3, c, n=seg(lod, 7, 6, 4)) for x, c in ((-6.4, TRAM_R), (-5.8, '#2f5f8a'), (-2, '#d8b24a'), (2.2, '#6a4f8a'), (5.4, '#4a7a5a'))]; return M


def stands(lod):
    """The long covered stand: green steel, raked seats full of people, a clock on the gable, flags along the roof."""
    M = K.Mesh(f'stands-{lod}'); w = 22; R = random.Random(41); C = (TRAM_R, '#f4f2ea', '#2f5f8a', '#e8862c', '#4a7a5a', '#d8b24a', '#3a3f44', '#c86aa8'); n = (9, 9, 5)[lod]
    for r in range(8): bx(M, -w, w, 4 - 1.1 * (r + 1), 4 - 1.1 * r, -2, .5 + .55 * r, '#b4b2aa'); m = (46, 26, 12)[lod]; [bx(M, x - .2 * 46 / m * .8, x + .2 * 46 / m * .8, 4 - 1.1 * r - .75, 4 - 1.1 * r - .35, .5 + .55 * r, 1.35 + .55 * r, R.choice(C)) for x in [-w + (k + .5) * 2 * w / m for k in range(m)] if R.random() < .86]; lod == 0 and [bx(M, x - .1, x + .1, 4 - 1.1 * r - .66, 4 - 1.1 * r - .44, 1.36 + .55 * r, 1.62 + .55 * r, '#d8a884') for x in [-w + (k + .5) * 2 * w / 46 for k in range(46)]]
    bx(M, -w - .3, w + .3, -5.4, -4.9, -2, 9, GRN_); q = [(-w - .6, 5, 7.4), (w + .6, 5, 7.4), (w + .6, -5.6, 9.4), (-w - .6, -5.6, 9.4)]; M.face(q, '#3c6f54'); M.face([(a, b, c - .2) for a, b, c in q][::-1], '#dcd8cc'); bx(M, -w - .6, w + .6, 4.95, 5.05, 6.7, 7.5, '#f4f2ea'); [bx(M, -w + 4.4 * k + .6, -w + 4.4 * k + 3.8, 5.05, 5.08, 6.9, 7.3, GRN_) for k in range(10)]
    [bar(M, (x, 3.6, 0), (x, 3.6, 7.5), .1, GRN_, 5) for x in range(-22, 23, 11)]; bx(M, -1.4, 1.4, 4.7, 5.2, 7.5, 10.2, '#f4f2ea'); disc(M, 0, 5.22, 8.9, 1, '#26282a', seg(lod, 16, 10, 6)); disc(M, 0, 5.24, 8.9, .88, '#f7f4ea', seg(lod, 16, 10, 6)); bar(M, (0, 5.27, 8.9), (0, 5.27, 9.6), .05, BLK, 3); bar(M, (0, 5.27, 8.9), (.45, 5.27, 8.7), .05, BLK, 3)
    for k in range(9): x = -20 + 5 * k; bar(M, (x, 0, 8.4), (x, 0, 10.8), .04, '#c9cdcf', 4); q = [(x, 0, 10.7), (x + 1.5, .2, 10.6), (x + 1.5, .2, 9.8), (x, 0, 9.8)]; c = (TRAM_R, '#f4f2ea', '#2f5f8a')[k % 3]; M.face(q, c); M.face(q[::-1], c)
    return M
def bales(lod):
    """Six metres of straw bales in a row, one here and there on top, twine round each."""
    M = K.Mesh(f'bales-{lod}'); C = ('#bfa262', '#b3965a', '#c9ae70'); X = [(-2.5 + 1.2 * i, 0, i) for i in range(5)] + [(-.7, .46, 1), (1.9, .46, 2)]
    for x, z, i in X: bx(M, x - .56, x + .56, -.27, .27, z - .15, z + .44, C[i % 3]); lod < 2 and [bx(M, x + u - .014, x + u + .014, -.28, .28, z - .15, z + .45, '#6f5a34') for u in (-.28, .28)]
    return M
def kerb(lod): M = K.Mesh(f'kerb-{lod}'); [M.quad((x, -.3, .02), (x + 1, -.3, .02), (x + 1, .3, .1), (x, .3, .1), ('#c8322a', '#f4f2ea')[k % 2]) or M.quad((x + 1, .3, -.3), (x, .3, -.3), (x, .3, .1), (x + 1, .3, .1), ('#962420', '#d4d2c8')[k % 2]) for k, x in enumerate(range(-3, 3))]; return M
def dry(lod):
    """Six metres of drystone slate wall, uprights along the top."""
    M = K.Mesh(f'dry-{lod}'); R = random.Random(61); bx(M, -3.05, 3.05, -.28, .28, -.6, .95, '#787b7a')
    if lod < 2: [rubble(M, -3, 3, s * .28, 0, .92, 30, ('#8b8f8e', '#686c6c', '#9a988c', '#7a8268'), 62 + s, s) for s in (1, -1)]
    for k in range((20, 14, 6)[lod]): t = 6.1 / (20, 14, 6)[lod]; x = -3.05 + t * k; h = R.uniform(.16, .34); bx(M, x + .02, x + t - .02, -.22, .22, .95, .95 + h, R.choice(('#8b8f8e', '#6c7070', '#9a988c')))
    return M
def sheep(lod): M = NO.sau(lod); M.name = f'sheep-{lod}'; return M
def loaghtan(lod): M = ES.herd('loaghtan', lod, 6, .8, ('#6a4a34', '#7a5640', '#5a3e2c'), 5, 73, '#3a2a20', False, 0); M.name = f'loaghtan-{lod}'; return M
def phone(lod): M = K.Mesh(f'phone-{lod}'); C = '#c01f22'; bx(M, -.48, .48, -.48, .48, 0, 2.35, C); [bx(M, *q, .55, 2, GLASS) for q in ((-.36, .36, .48, .5), (-.36, .36, -.5, -.48), (.48, .5, -.36, .36), (-.5, -.48, -.36, .36))]; [bx(M, -.36, .36, .5, .515, .55 + .24 * k, .58 + .24 * k, C) for k in range(7)]; bx(M, -.52, .52, -.52, .52, 2.35, 2.5, C); dome(M, 0, 0, 2.5, [(.62, 0), (.4, .14), (0, .2)], C, 4); bx(M, 1.1, 1.14, 0, .04, 0, .1, C); cyl(M, 1.5, 0, 0, 1.4, .26, C, seg(lod, 10, 8, 5)); dome(M, 1.5, 0, 1.4, [(.3, 0), (.28, .08), (0, .18)], C, seg(lod, 10, 8, 5)); bx(M, 1.36, 1.64, .25, .28, 1.12, 1.17, BLK); return M
def marshal(lod): M = K.Mesh(f'marshal-{lod}'); bx(M, -1.3, 1.3, -1, 1, -.5, 2.2, '#f4f2ea'); gable(M, -1.3, 1.3, -1, 1, 2.2, .6, .2, '#e8862c', '#f4f2ea', 'x'); bx(M, -.8, .5, 1, 1.03, 1, 1.9, '#34444e'); n = seg(lod, 8, 6, 4); [person(M, x, y, 0, '#f07a1e', hat=BLK, n=n) for x, y in ((2, .9), (2.8, 1.2), (-2, 1.1))]; bar(M, (2.8, 1.45, 1.2), (3.4, 1.7, 2.2), .025, '#c9cdcf', 4); q = [(3.4, 1.7, 2.2), (4, 1.8, 2), (3.9, 1.75, 1.5), (3.25, 1.64, 1.8)]; M.face(q, '#f0c81e'); M.face(q[::-1], '#f0c81e'); return M
def tower(lod):
    """The square granite tower on the headland over Ramsey, battlemented, a stair turret at its side."""
    M = K.Mesh(f'tower-{lod}'); bx(M, -2.6, 2.6, -2.6, 2.6, -3, 12, '#8f8c84'); lod < 2 and [rubble(M, -2.5, 2.5, s * 2.6, 0, 11.6, 50, ('#9c9990', '#7e7b73', '#a8a498'), 81 + s, s) for s in (1, -1)]; bx(M, -2.9, 2.9, -2.9, 2.9, 12, 12.5, '#a8a498'); [bx(M, x - .45, x + .45, y - .25, y + .25, 12.5, 13.4, '#8f8c84') for x in (-2.4, -.8, .8, 2.4) for y in (-2.65, 2.65)]; [bx(M, x - .25, x + .25, y - .45, y + .45, 12.5, 13.4, '#8f8c84') for y in (-.8, .8) for x in (-2.65, 2.65)]; bx(M, 1.4, 3.1, 1.4, 3.1, -3, 15, '#9c9990'); bx(M, 1.2, 3.3, 1.2, 3.3, 15, 15.5, '#a8a498')
    bx(M, -.6, .6, 2.6, 2.66, 0, 2.2, HOLZ_D); [bx(M, -.4, .4, 2.6, 2.64, z, z + 1.5, '#34444e') for z in (4, 7.6)]; return M
def masts(lod):
    """The top of Snaefell: the round café, two lattice masts, a trig point."""
    M = K.Mesh(f'masts-{lod}'); bx(M, -8, 8, -5, 5, -6, 4, WHT_); hip(M, -8, 8, -5, 5, 4, 2, .4, SLAT); [win(M, x, 5, 1.4, 1.6, 1.4, True, frame=GRN_) for x in (-6, -3, 0, 3, 6)]
    for x, h in ((-22, 34), (20, 27)): [bar(M, (x + a, b, -6), (x + a * .3, b * .3, h), .16, '#c9cdcf', 4) for a, b in ((-1.6, -1), (1.6, -1), (0, 1.8))]; [bar(M, (x + a * t, b * t, z), (x + c * t, d * t, z), .08, '#c8322a', 3) for z in range(2, h, (4, 6, 12)[lod]) for t in [1 - .7 * z / h] for (a, b), (c, d) in (((-1.6, -1), (1.6, -1)), ((1.6, -1), (0, 1.8)), ((0, 1.8), (-1.6, -1)))]; [cyl(M, x + 1, 0, z, z + 1.6, .9, '#f4f2ea', 8) for z in (h * .5, h * .7)]
    return M
def marquee(lod): M = K.Mesh(f'marquee-{lod}'); bx(M, -6, 6, -3.5, 3.5, 0, 2.5, '#f4f2ea'); bx(M, -5.6, 5.6, 3.5, 3.52, .1, 2.3, '#3a3a36'); gable(M, -6, 6, -3.5, 3.5, 2.5, 2.2, .3, '#fbfaf4', '#f4f2ea', 'x'); [bx(M, x - 1, x + 1, 3.7, 4.3, .75, .82, HOLZ_L) for x in (-4, 0, 4)]; [person(M, x, 3.4, 0, c, n=seg(lod, 7, 6, 4)) for x, c in ((-4.2, GRN_), (-.4, TRAM_R), (3.8, '#2f5f8a'))]; [person(M, x, 5, 0, c, n=seg(lod, 7, 6, 4)) for x, c in ((-3.5, '#e8862c'), (.5, '#6a4f8a'), (1.2, '#d8b24a'), (4.4, '#3a3f44'))]; return M
def ices(lod):
    """An ice-cream van, pink and cream, a cone on the roof, a queue."""
    M = ES.furgo(lod); M.name = f'ices-{lod}'; recol(M, {'#e6e1d4': '#f6e6ea', '#8c3a30': '#e07a9a'}); bx(M, .95, .99, -1.6, .6, 1.2, 1.95, DARK); bx(M, .95, 1.4, -1.7, .7, 1.95, 2.02, '#e07a9a'); cyl(M, 0, -.6, 2.05, 2.9, .05, '#d8a04a', 7, .34); dome(M, 0, -.6, 2.9, [(.36, 0), (.36, .2), (.2, .45), (0, .55)], '#fbf4ec', 8); [person(M, 1.9 + .7 * k, -.6 + .1 * k, 0, c, n=seg(lod, 7, 6, 4)) for k, c in enumerate((TRAM_R, '#2f5f8a', '#4a7a5a', '#d8b24a'))]; return M
def flagm(lod):
    """The island's flag: three running legs on red, in the wind."""
    M = K.Mesh(f'flagm-{lod}'); cyl(M, 0, 0, 0, 8, .06, '#f4f2ea', seg(lod, 8, 6, 4), .04); L, H, z0 = 3.2, 1.9, 5.9; w = lambda x: .24 * math.sin(x * 2.2) * x / L; n = 12
    for i in range(n): a, b = L * i / n, L * (i + 1) / n; q = [(a + .05, w(a), z0), (b + .05, w(b), z0), (b + .05, w(b), z0 + H), (a + .05, w(a), z0 + H)]; M.face(q, '#cf142b'); M.face(q[::-1], '#cf142b')
    for s in (-1, 1):
        for k in range(3): t = math.tau * k / 3 + .5; c = (1.65, z0 + H / 2); p = [c, (c[0] + .42 * math.cos(t), c[1] + .42 * math.sin(t)), (c[0] + .42 * math.cos(t) + .42 * math.cos(t - 1.9), c[1] + .42 * math.sin(t) + .42 * math.sin(t - 1.9)), (c[0] + .42 * math.cos(t) + .42 * math.cos(t - 1.9) + .16 * math.cos(t - .5), c[1] + .42 * math.sin(t) + .42 * math.sin(t - 1.9) + .16 * math.sin(t - .5))]; [bar(M, (a + .05, w(a) + s * .03, b), (d + .05, w(d) + s * .03, e), .06, ('#f4f2ea', '#f4f2ea', '#f0c81e')[j], 3) for j, ((a, b), (d, e)) in enumerate(zip(p, p[1:]))]
    return M
def mile(lod): M = K.Mesh(f'mile-{lod}'); bx(M, -.28, .28, -.14, .14, -.3, .85, '#f4f2ea'); dome(M, 0, 0, .85, [(.3, 0), (.2, .12), (0, .16)], '#f4f2ea', 4); bx(M, -.2, .2, .14, .15, .4, .72, BLK); return M
def gatem(lod): M = K.Mesh(f'gatem-{lod}'); [bx(M, x - .2, x + .2, -.2, .2, -.4, 1.7, '#8b8f8e') for x in (-2.3, 2.3)]; [bar(M, (-2.1, 0, z), (2.1, 0, z), .045, WHT_, 4) for z in (.3, .55, .8, 1.05, 1.3)]; bar(M, (-2.1, 0, .3), (2.1, 0, 1.3), .045, WHT_, 4); return M
def carm(lod): M = ES.coche(lod, '#2f5f44'); M.name = f'carm-{lod}'; return M
def carn(lod): M = ES.coche(lod, '#b8bfc4'); M.name = f'carn-{lod}'; return M
def carr(lod): M = ES.coche(lod, '#a8322c'); M.name = f'carr-{lod}'; return M
def camperm(lod): M = NZ.camper(lod); M.name = f'camperm-{lod}'; return M
def crag(lod): M = K.Mesh(f'crag-{lod}'); NZ.cragm(M, 8, 4.4, 5.5, 103, lod, ('#7b7f80', '#666b6c', '#8d8f8a')); return M
def benchm(lod): M = NZ.picnic(lod); M.name = f'benchm-{lod}'; return M


KITS = {
    'stelvio': (A.ALL + [A.maut, A.gasthof, A.fraese, A.marmot, A.geroell, A.wehrstein, A.madonna], [passhotel, passhotelb, passhotelc, tibet, franzen, forte, tornante, maglie, stele, turm, neve, neveb, nevec], 'ic'),
    'haleakala': ([], [ulaula, visitor, kalahaku, obs, hq, gate, sign, silver, silverb, nene, watch, aid, suv, suvb, car, carb, bus, aacrag, aacragb, bench, feather], 'ha'),
    'wuling': ([], [portal, shrine, station, lodge, cafe, stone, deck, block, tea, truck, scooters, coach, kar, karb, taxi, shimen, shimenb, mast, memo, bannr, bencht], 'wu'),
    'snaefell': ([], [inn, cottage, tram, halt, stands, bales, kerb, dry, sheep, loaghtan, phone, marshal, tower, masts, marquee, ices, flagm, mile, gatem, carm, carn, carr, camperm, crag, benchm], 'sn'),
}


# (on a mountainside a house's downhill corner stands metres over the ground: these reach this much farther down)
DEEP = {**{k: 5 for k in 'passhotel passhotelb passhotelc franzen forte turm gasthof stadel chalet chaletb kapelle lodge station cafe portal shimen shimenb aacrag aacragb crag visitor kalahaku hq inn cottage tower halt stands'.split()}, 'tibet': 8, 'stand': 3, 'maglie': 3, 'shrine': 2, 'tea': 1, 'marquee': 2, 'marshal': 2, 'mast': 3, 'deck': 4}
def deepen(M):
    by = DEEP.get(M.name.split('-')[0])
    if by and M.v: z = min(p[2] for p in M.v); M.v[:] = [(a, b, c - by) if c < z + .05 else (a, b, c) for a, b, c in M.v]
    return M


def main():
    for kit, (shared, own, pre) in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f, p in [(f, 'al') for f in shared] + [(f, pre) for f in own]:
            lods = []
            for l in range(3):
                A.G = NO.G = K.Mesh('g'); lods.append([deepen(f(l)).obj()])
                if l == 0: g = A.G
            assets[f'{p}_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'{p}_{f.__name__}-glow'] = ([g.obj()],)
        A.G = NO.G = None
        K.export_lods(f'models/icone/{kit}.json', assets, scale=50, note=f'The World Classics row ({kit}) — tools/blender/icone/icone.py')


if __name__ == '__main__': main()

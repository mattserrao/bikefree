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


KITS = {
    'stelvio': (A.ALL + [A.maut, A.gasthof, A.fraese, A.marmot, A.geroell, A.wehrstein, A.madonna], [passhotel, passhotelb, passhotelc, tibet, franzen, forte, tornante, maglie, stele, turm, neve, neveb, nevec], 'ic'),
}


def main():
    for kit, (shared, own, pre) in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f, p in [(f, 'al') for f in shared] + [(f, pre) for f in own]:
            lods = []
            for l in range(3):
                A.G = NO.G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = A.G
            assets[f'{p}_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'{p}_{f.__name__}-glow'] = ([g.obj()],)
        A.G = NO.G = None
        K.export_lods(f'models/icone/{kit}.json', assets, scale=50, note=f'The World Classics row ({kit}) — tools/blender/icone/icone.py')


if __name__ == '__main__': main()

"""The Morocco row's Blender kits (models/maghreb/merzouga.json, dades.json, tichka.json, marrakech.json: a route loads only its own).
[morocco, 17 Dec 2026]

Built on the Australia, South Africa, Alps, New Zealand, Spain and Greece kits' helpers (kitlib: Z up, metres, real scale, vertex colours, three explicit
LODs) and placed by tools/morocco_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y. Lit parts: `<name>-glow`.

  Everywhere   ma_kar, ma_karb, ma_taxi, ma_4x4, ma_lorry (an old lorry piled high), ma_flag, ma_borne (a kilometre stone), ma_stall (an awning, oranges, tagines),
               ma_donkey (a loaded donkey and its driver), ma_goats, ma_lantern, ma_palmgrove wall: ma_pise (6 m of earth wall), ma_maison, ma_maisonb, ma_maisonc (earth houses)
  Merzouga     ma_bab (a town gate with tilework), ma_caravan (camels on a rope), ma_tent (a black nomad tent), ma_well, ma_auberge (a kasbah inn), ma_dune (a crest of
               sand), ma_kasbah, ma_ksar (a walled village), ma_fossils (a fossil stall)
  Dadès        ma_kasbah, ma_kasbahb (a ruined one), ma_fingers (the "monkey fingers"), ma_inn (an inn on the gorge's edge), ma_rugs, ma_wall (the hairpins' wall)
  Tichka       ma_hut (a stone mountain house), ma_marabout (a white shrine), ma_mosque (a village mosque), ma_summit (the pass's hut and sign), ma_minerals, ma_coach
  Marrakech    ma_koutoubia (the great minaret and its mosque), ma_rampart (12 m of red wall), ma_tower (a square bastion), ma_babmar (a great gate), ma_menara (the
               pavilion by its basin), ma_foodstall (a night kitchen, smoking), ma_caleche, ma_storks (a nest on a wall), ma_palace, ma_fountain

    python3 tools/blender/maghreb/maghreb.py [kit]        (a Python with the Blender module: pip install bpy)
"""
import math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('southern', 'kaap', 'alpen', 'norge', 'aotearoa', 'ellada', 'nippon', 'espana', 'france', 'italia'): sys.path.insert(0, os.path.join(B, d))
from france import K, bar, bx, cyl, gable, hip, dome, seg, DARK, GLASS, IRON
import espana as ES
import aotearoa as NZ
import norge as NO
import kaap as ZA
import southern as AU
from kaap import poly, disc

WHT, WOOD, WOOD_D, GREEN, TEAL, BLUE, SAF, RED = '#f4eee0', '#8a6844', '#5c4028', '#2f7a52', '#2f8f88', '#2456a8', '#eaa62c', '#b8322a'
PIS, PIS_D, PIS_L, PIS_R = '#b97a52', '#9c6240', '#cf9468', '#a4553a'
MAR, MAR_D, MAR_L = '#c4775a', '#a65f46', '#d68f70'
SAND, SAND_D, SAND_L, LYS = '#d28a4c', '#b06a34', '#dc9858', '#ffcf86'
G = None


def glow(*a, **k): G is not None and bx(G, *a, **k)
def merlons(M, x0, x1, y0, y1, z, step, w, h, c):
    """Stepped merlons round a rectangle's top."""
    n = max(1, int((x1 - x0) / step)); [(bx(M, x0 + (x1 - x0) * (i + .5) / n - w / 2, x0 + (x1 - x0) * (i + .5) / n + w / 2, *sorted((y, y - s * .35)), z, z + h * .6, c), bx(M, x0 + (x1 - x0) * (i + .5) / n - w / 4, x0 + (x1 - x0) * (i + .5) / n + w / 4, *sorted((y, y - s * .35)), z + h * .6, z + h, c)) for i in range(n) for y, s in ((y0, -1), (y1, 1))]
    n = max(1, int((y1 - y0) / step)); [(bx(M, *sorted((x, x - s * .35)), y0 + (y1 - y0) * (i + .5) / n - w / 2, y0 + (y1 - y0) * (i + .5) / n + w / 2, z, z + h * .6, c), bx(M, *sorted((x, x - s * .35)), y0 + (y1 - y0) * (i + .5) / n - w / 4, y0 + (y1 - y0) * (i + .5) / n + w / 4, z + h * .6, z + h, c)) for i in range(n) for x, s in ((x0, -1), (x1, 1))]
def horseshoe(cx, w, z0, zs, n=12):
    """The outline of a horseshoe arch's opening: (x, z) from the left foot over the top to the right foot."""
    r = w * .56; a0 = math.asin(min(.99, (w / 2) / r)); P = [(cx - w / 2, z0)]; cz = zs + r * math.cos(a0)
    for k in range(n + 1): a = math.pi + (math.pi / 2 - a0) - (math.pi + 2 * (math.pi / 2 - a0)) * k / n; P.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return P + [(cx + w / 2, z0)]
def arch(M, cx, y, w, z0, zs, c, n=12, g=False):
    P = horseshoe(cx, w, z0, zs, n); m = len(P) // 2; T = G if g and G is not None else M
    for i in range(m): a, b, d, e = P[i], P[i + 1], P[-2 - i], P[-1 - i]; a != e and poly(T, [(a[0], y, a[1]), (e[0], y, e[1]), (d[0], y, d[1]), (b[0], y, b[1])] if b != d else [(a[0], y, a[1]), (e[0], y, e[1]), (b[0], y, b[1])], c)
def tiles(M, x0, x1, y, z0, z1, cols, lod, s=1, cell=.5):
    """A band of invented star tilework: diamonds in turn on a pale ground."""
    Y = y + s * .03; bx(M, x0, x1, *sorted((y, Y)), z0, z1, cols[0]); n = max(1, int((x1 - x0) / cell)); r = min(cell, z1 - z0) * .42
    if lod < 2: [poly(M, [(x, Y + s * .012, z - r), (x + r, Y + s * .012, z), (x, Y + s * .012, z + r), (x - r, Y + s * .012, z)], cols[1 + i % (len(cols) - 1)]) for i in range(n) for x, z in ((x0 + (x1 - x0) * (i + .5) / n, (z0 + z1) / 2),)]


# ---------------------------------------------------------------- everywhere
def kar(lod): return ES.coche(lod, '#d9d2bf')
def karb(lod): return ES.coche(lod, '#8f9ea4')
def taxi(lod): M = ES.coche(lod, '#d8a24a'); M.name = f'taxi-{lod}'; bx(M, -.25, .25, -.15, .15, 1.45, 1.6, WHT); return M
def quatre(lod): M = NZ.ute(lod); M.name = f'quatre-{lod}'; return M
def flag(lod):
    """The flag of Morocco on a 9 m pole: red, a green star in outline."""
    M = K.Mesh(f'flag-{lod}'); cyl(M, 0, 0, 0, 9, .07, WHT, seg(lod, 8, 6, 4), .04); L, H = 3.6, 2.4; n = (14, 8, 4)[lod]; w = lambda x: .24 * math.sin(x * 2) * x / L; z0 = 8.8 - H
    for i in range(n): a, b = L * i / n, L * (i + 1) / n; poly(M, [(a + .06, w(a), z0), (b + .06, w(b), z0), (b + .06, w(b), z0 + H), (a + .06, w(a), z0 + H)], '#c1272d')
    S = [(L / 2 + .06 + .62 * math.sin(math.tau * k * 2 / 5), z0 + H / 2 + .62 * math.cos(math.tau * k * 2 / 5)) for k in range(6)]
    for (a, c), (b, d) in zip(S, S[1:]): m = 4; [bar(M, (a + (b - a) * t / m, w(a + (b - a) * t / m), c + (d - c) * t / m), (a + (b - a) * (t + 1) / m, w(a + (b - a) * (t + 1) / m), c + (d - c) * (t + 1) / m), .055, '#0f6b3c', 4) for t in range(m)]
    return M
def borne(lod):
    """A kilometre stone: white, a round yellow head."""
    M = K.Mesh(f'borne-{lod}'); bx(M, -.3, .3, -.16, .16, -.2, .6, WHT); n = seg(lod, 8, 6, 4); P = [(math.cos(math.pi * k / n) * .3, .6 + math.sin(math.pi * k / n) * .3) for k in range(n + 1)]; [poly(M, [(a, y, b) for a, b in P], SAF) for y in (-.16, .16)]; [poly(M, [(a, -.16, b), (c, -.16, d), (c, .16, d), (a, .16, b)], SAF) for (a, b), (c, d) in zip(P, P[1:])]; return M


def stall(lod, cloth=('#b8322a', '#f4eee0')):
    """A market stall: a striped awning on poles, pyramids of oranges, a row of tagines, its keeper in a djellaba."""
    M = K.Mesh(f'stall-{lod}'); n = seg(lod, 8, 6, 4); [bar(M, (x, y, 0), (x, y, 2.4 if y > 0 else 2.9), .045, WOOD, 5) for x in (-2, 2) for y in (-1.3, 1.5)]; m = 10
    for k in range(m): a, b = -2.2 + 4.4 * k / m, -2.2 + 4.4 * (k + 1) / m; poly(M, [(a, 1.8, 2.3), (b, 1.8, 2.3), (b, -1.5, 2.95), (a, -1.5, 2.95)], cloth[k % 2]); poly(M, [(a, 1.8, 2.3), (b, 1.8, 2.3), ((a + b) / 2, 1.8, 2.02)], cloth[k % 2])
    bx(M, -1.9, 1.9, .5, 1.5, 0, .8, WOOD); bx(M, -1.95, 1.95, .45, 1.55, .8, .86, WOOD_D); r = .1
    for q, (cx, c) in enumerate(((-1.4, '#f08a1e'), (-.6, '#f0a032'), (.15, '#c8d04a'))):
        for l in range(3 if lod < 2 else 1):
            for i in range(3 - l):
                for j in range(3 - l): dome(M, cx - .2 + (i + l * .5) * .2, .8 + (j + l * .5) * .2, .84 + l * .15, [(r * .7, 0), (r, r), (r * .7, r * 1.6), (0, r * 2)], c, 5)
    for k in range(3): x = .8 + .42 * k; dome(M, x, 1, .86, [(.17, 0), (.19, .06), (.08, .24), (.03, .36), (.05, .4), (0, .44)], ('#b4583a', TEAL, '#8f4a30')[k], n)
    ZA.person(M, -.2, -.4, 0, '#d8cdb4', '#d8cdb4', n, '#a8744e'); dome(M, -.2, -.4, 0, [(.36, 0), (.3, .7), (.22, 1.35), (0, 1.5)], '#d8cdb4', n); return M
def pottery(lod): return stall(lod, (BLUE, '#f4eee0'))


def donkey(lod):
    """A donkey under two panniers of mint, its driver behind."""
    M = K.Mesh(f'donkey-{lod}'); n = seg(lod, 9, 7, 5); C = '#8a7c6e'; bar(M, (-.5, 0, 1.0), (.5, 0, 1.0), .27, C, n); bar(M, (.5, 0, 1.05), (.85, 0, 1.45), .14, C, n); bar(M, (.8, 0, 1.45), (1.15, 0, 1.2), .12, C, n); [bar(M, (.8, s * .07, 1.5), (.76, s * .12, 1.8), .04, C, 4) for s in (-1, 1)]; [bar(M, (x, y, .85), (x, y, 0), .06, C, 4) for x in (-.42, .42) for y in (-.15, .15)]
    for s in (-1, 1): bx(M, -.35, .35, *sorted((s * .25, s * .68)), .65, 1.15, '#b08a54'); dome(M, 0, s * .47, 1.12, [(.34, 0), (.36, .16), (.18, .32), (0, .36)], '#4f8a3a', 6)
    bx(M, -.4, .3, -.3, .3, 1.24, 1.34, RED); x = -1.5; dome(M, x, .2, 0, [(.34, 0), (.28, .75), (.22, 1.4), (0, 1.5)], '#6f5c44', n); dome(M, x, .2, 1.42, [(.1, 0), (.14, .12), (.1, .26), (0, .34)], '#a8744e', n); dome(M, x, .2, 1.6, [(.22, 0), (.12, .08), (0, .14)], '#e0c48a', n); return M


def goats(lod):
    """A dozen goats and a herdsman in a brown cloak."""
    M = K.Mesh(f'goats-{lod}'); r = random.Random(9); n = seg(lod, 7, 6, 4)
    for k in range((12, 9, 6)[lod]):
        x, y, f = r.uniform(-4.5, 4.5), r.uniform(-2.5, 2.5), r.uniform(0, 6.28); a, b = math.cos(f), math.sin(f); c = r.choice(('#2c2622', '#4a3a2e', '#d8cdb8', '#7a5a40')); P = lambda u, v, z: (x + a * u - b * v, y + b * u + a * v, z); e = r.random() < .5
        bar(M, P(-.28, 0, .52), P(.28, 0, .54), .16, c, n); h = P(.52, 0, .78) if e else P(.55, 0, .25); bar(M, P(.26, 0, .58), h, .075, c, 4); bar(M, h, P(.7, 0, h[2] - .06), .06, c, 4); bar(M, (h[0], h[1], h[2] + .05), P(.42, 0, h[2] + .22), .02, '#c8b898', 3); [bar(M, P(u, v, .45), P(u, v, 0), .03, c, 3) for u in (-.22, .22) for v in (-.09, .09)]
    dome(M, 5.2, 0, 0, [(.4, 0), (.32, .8), (.22, 1.42), (0, 1.75)], '#6a5038', n); bar(M, (5.6, .2, 0), (5.5, .1, 1.6), .025, WOOD, 4); return M


def lantern(lod):
    """A street lantern of pierced metal on a wrought post."""
    M = K.Mesh(f'lantern-{lod}'); n = seg(lod, 8, 6, 4); cyl(M, 0, 0, 0, .5, .16, '#3a322a', n, .1); cyl(M, 0, 0, .5, 3.9, .055, '#3a322a', n); T = G if G is not None else M; dome(T, 0, 0, 3.95, [(.12, 0), (.24, .16), (.2, .42), (.08, .56)], '#ffc878', 6); dome(M, 0, 0, 4.48, [(.2, 0), (.1, .12), (.02, .3), (0, .34)], '#8a6a34', 6); return M
def pise(lod): M = K.Mesh(f'pise-{lod}'); bx(M, -3.05, 3.05, -.22, .22, -.6, 1.7, PIS); r = random.Random(2); [bx(M, -3 + .75 * k, -2.35 + .75 * k, -.24, .24, 1.7, 1.78 + r.random() * .18, PIS_D) for k in range(8)]; lod < 2 and [bx(M, -3.05, 3.05, *sorted((s * .22, s * .235)), z, z + .05, PIS_D) for z in (.5, 1.1) for s in (-1, 1)]; return M


# ---------------------------------------------------------------- earth building
def turret(M, x, y, w, h, c, lod, d=PIS_D, taper=.16):
    """A tapering earth tower: pierced lozenges and blind arches in its top third, stepped horns at the corners."""
    t = w * (1 - taper); P = lambda q, z: [(x - q, y - q, z), (x + q, y - q, z), (x + q, y + q, z), (x - q, y + q, z)]; A, T = P(w, -1.5), P(t, h); [poly(M, [A[i], A[(i + 1) % 4], T[(i + 1) % 4], T[i]], c if i % 2 else PIS_L if c == PIS else c) for i in range(4)]; M.face(T, d)
    [bx(M, x + a * t - .32, x + a * t + .32, y + b * t - .32, y + b * t + .32, h - .1, h + 1.1, c) for a in (-.82, .82) for b in (-.82, .82)]; [bx(M, x + a * t - .17, x + a * t + .17, y + b * t - .17, y + b * t + .17, h + 1.1, h + 1.7, c) for a in (-.82, .82) for b in (-.82, .82)]
    if lod < 2:
        q = lambda z: w + (t - w) * (z + 1.5) / (h + 1.5)
        for s in (1, -1):
            for row, z in enumerate((h * .68, h * .8, h * .9)):
                m = 4 if row != 1 else 5; yy = y + s * (q(z) + .03); [poly(M, [(x + u, yy, z - .28), (x + u + .17, yy, z), (x + u, yy, z + .28), (x + u - .17, yy, z)], d) for u in [-q(z) * .7 + q(z) * 1.4 * k / (m - 1) for k in range(m)]]; xx = x + s * (q(z) + .03); [poly(M, [(xx, y + u, z - .28), (xx, y + u + .17, z), (xx, y + u, z + .28), (xx, y + u - .17, z)], d) for u in [-q(z) * .7 + q(z) * 1.4 * k / (m - 1) for k in range(m)]]
    for s in (1, -1): z = h * .45; bx(M, x - .25, x + .25, *sorted((y + s * (w * .92), y + s * (w * .95))), z, z + .8, DARK)
def kasbah(lod, c=PIS, ruin=False):
    """A kasbah: a tall earth house between four decorated towers, small windows, a carved door, a palm-trunk roof terrace."""
    M = K.Mesh(f'kasbah-{lod}'); bx(M, -6, 6, -6, 6, -1.5, 10.5, PIS_L if c == PIS else c); merlons(M, -6, 6, -6, 6, 10.5, 1.5, .8, .9, c)
    H = (15, 14.4, 15.2, 14.6) if not ruin else (15, 8, 12.5, 5.5); [turret(M, sx * 7, sy * 7, 2.5, h, c, lod) for (sx, sy), h in zip(((-1, 1), (1, 1), (1, -1), (-1, -1)), H)]
    for s in (1, -1):
        [bx(M, x - .35, x + .35, *sorted((s * 6, s * 6.05)), z, z + 1.1, DARK if (x + z) % 2 < 1 or G is None else DARK) for x in (-2.6, 0, 2.6) for z in (4.6, 7.6)]; [glow(x - .3, x + .3, *sorted((s * 6.05, s * 6.07)), z + .05, z + 1.05, LYS) for x, z in ((-2.6, 7.6), (2.6, 4.6))]
    arch(M, 0, 6.06, 2, 0, 2.1, WOOD_D); bx(M, -1.7, 1.7, 6, 6.03, 0, 4, c if c != PIS else PIS_D); return M
def maison(lod, c=PIS, d=BLUE, w=5, h=5.8, sd=1):
    """An earth house of the valley: two flat-roofed blocks, few small windows in pale surrounds, a painted door, beam ends, straw on the roof."""
    M = K.Mesh(f'maison-{lod}'); bx(M, -w, w, -4, 3.4, -2, h, c); bx(M, -w - .15, w + .15, -4.15, 3.55, h, h + .55, PIS_D if c != PIS_D else PIS); bx(M, w * sd - 2 if sd > 0 else -w - 3, w + 3 if sd > 0 else -w + 2, -3, 2.2, -2, h * .58, PIS_L if c != PIS_L else PIS); lod < 2 and [bar(M, (x, 3.3, h - .35), (x, 3.85, h - .35), .07, WOOD, 4) for x in [-w + .6 + 1.1 * k for k in range(int(2 * w / 1.1))]]
    bx(M, -.95, .95, 3.4, 3.44, -.2, 2.5, '#ecdcc0'); bx(M, -.65, .65, 3.44, 3.48, -.2, 2.2, d)
    for x, z in ((-w + 1.4, .9), (-w + 1.6, 3.6), (0, 3.7), (w - 1.6, 3.6), (w - 1.4, .9)): bx(M, x - .5, x + .5, 3.4, 3.43, z - .1, z + 1.15, '#ecdcc0'); (glow if z > 3 and x > 0 else lambda *q: bx(M, *q))(x - .32, x + .32, 3.43, 3.46, z + .05, z + 1, LYS if z > 3 and x > 0 else DARK)
    dome(M, -w * .4, -1, h + .5, [(1.2, 0), (1, .4), (0, .7)], '#d8b86a', 7); return M
def maisonb(lod): M = maison(lod, PIS_L, GREEN, 4, 3.6, -1); M.name = f'maisonb-{lod}'; return M
def maisonc(lod): M = maison(lod, PIS_R, WOOD_D, 6, 8.2, 1); M.name = f'maisonc-{lod}'; return M
def kasbahb(lod): M = kasbah(lod, PIS_R, True); M.name = f'kasbahb-{lod}'; return M
def ksar(lod):
    """A walled village of earth: a long wall with towers, the roofs stepping up behind, a minaret."""
    M = K.Mesh(f'ksar-{lod}'); r = random.Random(17); bx(M, -42, 42, 14, 15, -2, 6.5, PIS); bx(M, -42, -41, -26, 14, -2, 6, PIS_D); bx(M, 41, 42, -26, 14, -2, 6, PIS_D); [turret(M, x, 15, 2, 9.5, PIS, max(1, lod)) for x in (-42, -25, -9, 9, 25, 42)]; arch(M, 0, 15.06, 4, 0, 3.6, WOOD_D)
    for j in range(5):
        for i in range(9 if lod < 2 else 5): x = (-36 + 9 * i if lod < 2 else -36 + 16 * i) + r.uniform(-1.5, 1.5); y = 8 - 8.2 * j; w, h = r.uniform(3.4, 4.6) * (1 if lod < 2 else 1.6), 4.5 + j * 1.1 + r.uniform(-1, 1.6); bx(M, x - w, x + w, y - 3.6, y + 3.6, -2, h, r.choice((PIS, PIS_L, PIS_R, '#c08a62'))); lod < 2 and [bx(M, x + u - .3, x + u + .3, y + 3.6, y + 3.64, h - 1.9, h - 1.1, DARK) for u in (-1.8, 1.4)]; r.random() < .4 and glow(x - 2.1, x - 1.5, y + 3.64, y + 3.66, h - 1.9, h - 1.1, LYS)
    bx(M, 14, 17, -12, -9, -2, 20, '#cf9a70'); merlons(M, 14, 17, -12, -9, 20, 1, .5, .6, PIS); bx(M, 14.9, 16.1, -11.1, -9.9, 20, 23, '#cf9a70'); dome(M, 15.5, -10.5, 23, [(.6, 0), (.5, .5), (0, .9)], WHT, 6); return M


# ---------------------------------------------------------------- Merzouga
def bab(lod):
    """A town gate of the south: three horseshoe arches between towers, tilework in blue, green and saffron over them. The road passes through the middle one."""
    M = K.Mesh(f'bab-{lod}'); C, D = '#c98a5c', '#b07248'
    for x0, x1 in ((-13, -9), (-5.6, -4.6), (4.6, 5.6), (9, 13)): bx(M, x0, x1, -2, 2, -1, 12 if abs(x0) < 6 and abs(x1) < 6 else 13.5, C)
    bx(M, -5, 5, -2, 2, 8.2, 12, C); [bx(M, *sorted((s * 5, s * 9.2)), -1.8, 1.8, 5.6, 10.5, C) for s in (-1, 1)]; merlons(M, -13, -9, -2, 2, 13.5, 1, .6, .8, D); merlons(M, 9, 13, -2, 2, 13.5, 1, .6, .8, D); merlons(M, -5.6, 5.6, -2, 2, 12, 1.1, .6, .8, D); n = (12, 8, 5)[lod]
    for s in (1, -1):
        y = s * 2
        for cx, w, zs, top in ((0, 9.2, 4.2, 8.3), ):   # the spandrel over the road's arch
            P = [(x, z) for x, z in horseshoe(cx, w, 0, zs, n)][1:-1]; P = [(x, min(z, top + .6)) for x, z in P if z > zs - .1]; [poly(M, [(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y, 12), (a[0], y, 12)], C) for a, b in zip(P, P[1:]) if abs(a[0]) <= 4.7 or abs(b[0]) <= 4.7]
        tiles(M, -4.5, 4.5, s * 2.02, 10.2, 11.3, ('#f1e8d2', BLUE, GREEN, SAF, TEAL), lod, s, .9); [tiles(M, *sorted((t * 9.3, t * 12.7)), s * 2, 8, 12, ('#f1e8d2', BLUE, GREEN, SAF), lod, s, .85) for t in (-1, 1)]; [arch(M, t * 11, s * 2.06, 2, 1, 3.4, '#f1e8d2', 8) for t in (-1, 1)]
    return M
def camelone(M, x, y, f, c, n, load=True):
    a, b = math.cos(f), math.sin(f); P = lambda u, v, z: (x + a * u - b * v, y + b * u + a * v, z); bar(M, P(-.75, 0, 1.55), P(.75, 0, 1.55), .4, c, n); dome(M, *P(0, 0, 1.8), [(.48, 0), (.32, .3), (0, .52)], c, n); bar(M, P(.75, 0, 1.5), P(1.25, 0, 1.4), .2, c, n); bar(M, P(1.25, 0, 1.4), P(1.62, 0, 2.3), .13, c, n); bar(M, P(1.56, 0, 2.32), P(2.0, 0, 2.2), .13, c, 5); [bar(M, P(u, v, 1.3), P(u + .05, v, 0), .085, c, 4) for u in (-.65, .6) for v in (-.22, .22)]; bar(M, P(-1.1, 0, 1.5), P(-1.22, 0, .85), .04, c, 4)
    if load: bar(M, P(-.45, 0, 2.0), P(.45, 0, 2.0), .4, ('#b8322a', '#2456a8', '#eaa62c')[int(abs(x)) % 3], n); [bar(M, P(-.3, s * .5, 1.5), P(.3, s * .5, 1.5), .22, '#d8c8a0', 5) for s in (-1, 1)]
def caravan(lod):
    """Five camels on one rope, a man in blue leading."""
    M = K.Mesh(f'caravan-{lod}'); n = seg(lod, 9, 7, 5); [camelone(M, -7 + 3.6 * k, .3 * math.sin(k * 2), 0, ('#b8925e', '#a07c4e', '#c8a470')[k % 3], n) for k in range(5)]; [bar(M, (-5.2 + 3.6 * k, 0, 2.1), (-4.6 + 3.6 * k, 0, 1.7), .02, WOOD_D, 3) for k in range(4)]; x = 10.8; dome(M, x, 0, 0, [(.38, 0), (.32, .8), (.22, 1.42), (0, 1.55)], '#2a5a9a', n); dome(M, x, 0, 1.45, [(.12, 0), (.18, .12), (.17, .3), (0, .4)], '#2a5a9a', n); bar(M, (9.4, 0, 2.1), (10.6, 0, 1.1), .02, WOOD_D, 3); return M
def camels(lod): M = K.Mesh(f'camels-{lod}'); n = seg(lod, 9, 7, 5); [camelone(M, x, y, f, c, n, False) for x, y, f, c in ((0, 0, .4, '#b8925e'), (3.6, 2, 2.8, '#a07c4e'), (-3, 2.6, 5, '#d0b080'))]; return M
def tent(lod):
    """A nomad tent of black goat hair, low and wide, its sides rolled up, rugs inside, tea on the fire."""
    M = K.Mesh(f'tent-{lod}'); n = (10, 6, 4)[lod]; z = lambda u, v: (2.5 - 1.5 * abs(v) ** 1.3) * (1 - .35 * abs(u) ** 2) + .25 * math.cos(u * 7) * (1 - abs(v)); Q = lambda i, j: (lambda u, v: (u * 5, v * 3.2, z(u, v)))(-1 + 2 * i / n, -1 + 2 * j / 6)
    for i in range(n):
        for j in range(6): poly(M, [Q(i, j), Q(i + 1, j), Q(i + 1, j + 1), Q(i, j + 1)], ('#33291f', '#41352a', '#33291f', '#54442f')[(j + i // 3) % 4])
    [bar(M, (x, y, 0), (x, y, 2.3 if y == 0 else 1.2), .05, WOOD, 4) for x in (-3.6, 0, 3.6) for y in (-3, 0, 3)]; [bar(M, (s * 5, y, .9), (s * 7.2, y * 1.6, 0), .02, WOOD_D, 3) for s in (-1, 1) for y in (-2.6, 2.6)]; bx(M, -3.4, 3.4, -2, 1.6, .02, .1, RED); [bx(M, -3 + 1.5 * k, -2.2 + 1.5 * k, -1.7, -1, .1, .42, (SAF, TEAL, BLUE, '#f4eee0')[k % 4]) for k in range(4)]; bx(M, -.7, .7, -.4, .4, .1, .4, '#b08a3a'); glow(1.9, 2.4, 4, 4.5, .02, .22, '#ff8a3a'); [bar(M, (2.15 + a, 4.25 + b, 0), (2.15, 4.25, .8), .025, DARK, 3) for a, b in ((-.4, -.3), (.4, -.3), (0, .45))]; return M
def well(lod): M = K.Mesh(f'well-{lod}'); n = seg(lod, 12, 8, 6); cyl(M, 0, 0, -.3, .85, 1.1, PIS_L, n); cyl(M, 0, 0, .85, .9, .85, DARK, n); [bar(M, (s * 1.5, 0, -.2), (s * .9, 0, 2.6), .12, WOOD, 5) for s in (-1, 1)]; bar(M, (-1.1, 0, 2.5), (1.1, 0, 2.5), .1, WOOD, 5); bar(M, (0, 0, 2.4), (0, 0, 1.1), .02, WOOD_D, 3); cyl(M, 0, 0, .95, 1.3, .18, '#3a342c', 6); bx(M, 1.8, 4.4, -.5, .5, -.1, .5, PIS_L); bx(M, 1.95, 4.25, -.35, .35, .5, .52, '#4a8a94'); return M
def auberge(lod):
    """An inn at the foot of the dunes: earth walls, corner towers, a horseshoe door with tiles, a terrace of rugs, a palm-frond shade."""
    M = K.Mesh(f'auberge-{lod}'); C = '#cf8f5e'; bx(M, -14, 14, -8, 5, -1.5, 5, C); merlons(M, -14, 14, -8, 5, 5, 1.6, .9, .9, PIS); [turret(M, x, 5, 1.9, 8.6, C, lod, PIS_D) for x in (-14, -4, 4, 14)]; bx(M, -3, 3, 5, 5.3, -1, 6.6, PIS_L); merlons(M, -3, 3, 5, 5.3, 6.6, 1, .6, .7, PIS); tiles(M, -2.6, 2.6, 5.3, 4.6, 5.6, ('#f1e8d2', BLUE, GREEN, SAF), lod, 1, .8); arch(M, 0, 5.34, 2.4, 0, 2.3, '#f6c070', 10, True); arch(M, 0, 5.32, 3, 0, 2.3, WOOD_D, 10)
    for x in (-11.5, -9, -6.8, 6.8, 9, 11.5): arch(M, x, 5.04, 1.1, 1.2, 2.4, '#ffcf86', 8, True); arch(M, x, 5.02, 1.4, 1.0, 2.4, PIS_D, 8)
    bx(M, -13, -5, 7.5, 12, 2.7, 2.8, '#b89a5a'); [bar(M, (x, y, 0), (x, y, 2.7), .07, WOOD, 4) for x in (-12.6, -5.4) for y in (7.8, 11.7)]; bx(M, -12.4, -5.6, 8, 11.4, .02, .08, RED); [bx(M, -11.6 + 2.6 * k, -10.4 + 2.6 * k, 9, 10.2, .08, .45, WOOD) for k in range(3)]; return M
def dune(lod):
    """A crest of the Erg Chebbi: a long knife-edged dune, one side sunlit, one in shade, 150 m along x, 24 m high."""
    M = K.Mesh(f'dune-{lod}'); n = (36, 20, 10)[lod]; m = (6, 4, 2)[lod]; H = lambda t: 24 * math.sin(math.pi * t) ** .8 * (1 + .16 * math.sin(t * 9)); Y = lambda t: 13 * math.sin(t * 6.4); X = lambda t: -75 + 150 * t
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for t0, t1 in ((a, b),):   # (its foot goes on down, so it sits in uneven sand)
            F = lambda t, g: (X(t), Y(t) + g * (1.6 * math.sin(math.pi * t) ** .5 + .25), -26); S_ = lambda t: (X(t), Y(t) + 62 * math.sin(math.pi * t) ** .5, -1.2); L_ = lambda t: (X(t), Y(t) - 36 * math.sin(math.pi * t) ** .5, -1.2); M.face([F(t1, 70), F(t0, 70), S_(t0), S_(t1)], SAND); M.face([F(t0, -42), F(t1, -42), L_(t1), L_(t0)], SAND_D)
        for j in range(m):
            p, q = j / m, (j + 1) / m; s = lambda t, u: (X(t), Y(t) + 62 * (1 - u) ** 1.25 * math.sin(math.pi * t) ** .5, H(t) * u - 1.2); l = lambda t, u: (X(t), Y(t) - 36 * (1 - u) * math.sin(math.pi * t) ** .5, H(t) * u - 1.2); M.face([s(b, p), s(a, p), s(a, q), s(b, q)], (SAND_L, SAND)[(i * 7 + j) % 5 == 0]); M.face([l(a, p), l(b, p), l(b, q), l(a, q)], (SAND_D, '#b27238')[(i + j) % 3 == 0])
    return M
def fossils(lod):
    M = stall(lod, ('#8a5a34', '#e8d8b4')); M.name = f'fossils-{lod}'
    for k in range(5): x = -3.6 + 1.8 * k; cyl(M, x, 2.6, .0, .16, .42, '#3a3632', seg(lod, 10, 7, 5)); cyl(M, x, 2.6, .16, .2, .26, '#a8a098', seg(lod, 10, 7, 5)); cyl(M, x, 2.6, .2, .23, .12, '#3a3632', 6)
    return M


# ---------------------------------------------------------------- the Dadès
def fingers(lod):
    """The "monkey fingers" of the Dadès: a wall of tall, round, red columns weathered out of the cliff, 70 m along x."""
    M = K.Mesh(f'fingers-{lod}'); r = random.Random(23); n = (10, 7, 5)[lod]
    for k in range(34 if lod < 2 else 18):
        x = -34 + 68 * (k + .5) / (34 if lod < 2 else 18) + r.uniform(-1, 1); y = r.uniform(-9, 5); w = r.uniform(2.6, 4.6) * (1 if lod < 2 else 1.4); h = r.uniform(13, 30) * (1 - .35 * abs(x) / 36) * (1.15 if y < -2 else .8); c = r.choice(('#b06a4c', '#a25e42', '#bc7a58', '#98563c')); dome(M, x, y, -2, [(w * 1.1, 0), (w * .94, h * .3), (w * 1.02, h * .55), (w * .9, h * .8), (w * .6, h * .95), (0, h)], c, n)
    return M
def inn(lod):
    """An inn over the gorge: three earth storeys with arcaded balconies, blue shutters, a terrace café."""
    M = K.Mesh(f'inn-{lod}'); C = '#c27c58'; bx(M, -11, 11, -6, 4, -6, 10, C); merlons(M, -11, 11, -6, 4, 10, 1.6, .9, .9, PIS_R); [turret(M, x, 4, 1.7, 12.4, C, lod) for x in (-11, 11)]
    for z in (3.4, 6.7):
        bx(M, -9, 9, 4, 5.8, z - .25, z, WOOD_D); bx(M, -9, 9, 5.7, 5.8, z, z + .9, PIS_L); [bx(M, x - .16, x + .16, 5.6, 5.8, z, z + 2.8, PIS_L) for x in range(-9, 10, 3)]; [(arch(M, x, 4.06, 1.2, z, z + 1.5, '#ffcf86' if (x + int(z)) % 2 else BLUE, 8, (x + int(z)) % 2 == 1)) for x in (-7, -4, -1, 2, 5, 8)]
    arch(M, 0, 4.06, 2, 0, 1.9, WOOD_D, 10); [(bar(M, (x, 8.5, 0), (x, 8.5, 2.3), .03, WHT, 4), dome(M, x, 8.5, 2.2, [(1.3, 0), (.5, .4), (0, .6)], (SAF, TEAL, RED)[k], 8), cyl(M, x, 8.5, .7, .76, .5, WOOD, 8)) for k, x in enumerate((-6, 0, 6))]; return M
def rugs(lod):
    """Rugs hung out for sale on lines by the road, one man beside them."""
    M = K.Mesh(f'rugs-{lod}'); r = random.Random(8); [bar(M, (x, 0, 0), (x, 0, 2.5), .05, WOOD, 4) for x in (-5, -1.7, 1.7, 5)]; bar(M, (-5, 0, 2.4), (5, 0, 2.4), .02, WOOD_D, 3); P = [RED, SAF, BLUE, TEAL, '#f1e8d2', '#7a2f3a', GREEN]
    for k in range(5):
        x = -4.6 + 1.9 * k; a, b, c = r.sample(P, 3); bx(M, x, x + 1.6, -.03, .03, .45, 2.4, a); m = 4 if lod < 2 else 0
        for j in range(m): z = .7 + .44 * j; [poly(M, [(x + .8 + u * .42, s * .04, z - .16), (x + .8 + u * .42 + .18, s * .04, z), (x + .8 + u * .42, s * .04, z + .16), (x + .8 + u * .42 - .18, s * .04, z)], b if (j + u) % 2 else c) for u in (-1, 0, 1) for s in (-1, 1)]
        bx(M, x, x + 1.6, -.035, .035, .45, .56, b)
    dome(M, 6, .5, 0, [(.36, 0), (.3, .75), (.22, 1.4), (0, 1.5)], '#d8d0bc', 7); dome(M, 6, .5, 1.42, [(.1, 0), (.14, .12), (.12, .3), (0, .36)], '#a8744e', 6); return M
def wall(lod): M = K.Mesh(f'wall-{lod}'); r = random.Random(5); n = (9, 6, 3)[lod]; [bx(M, -3.1 + 6.2 * k / n, -3.1 + 6.2 * (k + 1) / n, -.25 - r.random() * .05, .25 + r.random() * .05, -3, .62 + r.random() * .1, r.choice((PIS_R, '#b4684a', PIS_D))) for k in range(n)]; return M


# ---------------------------------------------------------------- the Tizi n'Tichka
def hut(lod):
    """A mountain house: stone below, earth above, a flat roof with wood stacked on it, blue door, firewood, a satellite dish."""
    M = K.Mesh(f'hut-{lod}'); bx(M, -5, 5, -4, 3, -1.5, 2.8, '#a08a74'); bx(M, -5, 1.5, -4, 3, 2.8, 5.6, PIS); bx(M, -5.3, 1.8, -4.3, 3.3, 5.6, 5.85, PIS_D); bx(M, 1.5, 5.3, -4.3, 3.3, 2.8, 3.05, PIS_D); [bar(M, (x, 2.8, 5.45), (x, 3.7, 5.45), .07, WOOD, 4) for x in range(-5, 2)]; bx(M, -.6, .6, 3, 3.06, 0, 2.1, '#2f6f9a'); [(bx(M, x - .45, x + .45, 3, 3.05, z, z + .9, '#2f6f9a'), glow(x - .35, x + .35, 3.05, 3.07, z + .1, z + .8, LYS)) for x, z in ((-3.2, 1.2), (-3.2, 3.8), (-.8, 3.8))]; bx(M, 2.6, 3.5, 3, 3.05, 1.2, 2.1, '#2f6f9a'); [bar(M, (2 + .3 * (k % 8), 1.5 - (k // 8) * .1, 3.15 + .22 * (k // 8)), (2 + .3 * (k % 8), -2.4, 3.15 + .22 * (k // 8)), .11, WOOD, 4) for k in range(16 if lod < 2 else 8)]; dome(M, -4.2, 1, 6.2, [(.5, 0), (.45, .12), (0, .2)], '#d8dcdc', 8); return M
def marabout(lod): M = K.Mesh(f'marabout-{lod}'); n = seg(lod, 16, 10, 7); bx(M, -2.6, 2.6, -2.6, 2.6, -1.2, 3, WHT); merlons(M, -2.6, 2.6, -2.6, 2.6, 3, 1, .5, .6, WHT); dome(M, 0, 0, 3, [(2.1, 0), (2, .9), (1.5, 1.8), (.7, 2.4), (.1, 2.7), (.14, 3), (0, 3.4)], '#ece6d6', n); arch(M, 0, 2.64, 1.1, 0, 1.5, GREEN, 8); return M
def mosque(lod, C='#c88a66'):
    """A village mosque: a low hall, a square minaret with green tiles at its top, a small lantern, three golden globes."""
    M = K.Mesh(f'mosque-{lod}'); bx(M, -9, 9, -7, 5, -1.5, 5, C); hip(M, -9, 5, -7, 5, 5, 2, .2, '#3f7a56'); bx(M, 5.4, 9.4, 1.4, 5.4, -1.5, 18, C); tiles(M, 5.5, 9.3, 5.4, 15.6, 17.2, ('#f1e8d2', GREEN, BLUE, TEAL), lod, 1, .9); merlons(M, 5.4, 9.4, 1.4, 5.4, 18, 1, .5, .7, C); bx(M, 6.6, 8.2, 2.6, 4.2, 18, 21.5, C); dome(M, 7.4, 3.4, 21.5, [(.8, 0), (.7, .6), (0, 1.1)], '#3f7a56', 8); [dome(M, 7.4, 3.4, 22.6 + .5 * k, [(.05, 0), (.22 - .05 * k, .2), (0, .42)], '#d8a83a', 6) for k in range(3)]
    arch(M, 7.4, 5.44, 1.1, 10, 12, '#f6c070', 8, True); arch(M, -2, 5.04, 2, 0, 2, GREEN, 10); [arch(M, x, 5.03, 1, 1.4, 2.6, '#f6c070', 8, True) for x in (-7, -5, 1, 3)]; return M
def summit(lod):
    """The top of the pass: a long stone store, a big painted sign, flags."""
    M = K.Mesh(f'summit-{lod}'); bx(M, -9, 9, -4, 3, -1, 3.6, '#a08a74'); bx(M, -9.4, 9.4, -4.4, 4.6, 3.6, 3.85, PIS_D); [bx(M, x - .12, x + .12, 4.2, 4.44, 0, 3.6, WOOD) for x in (-9, -4.5, 0, 4.5, 9)]; [arch(M, x, 3.05, 1.8, 0, 1.8, '#f6c070', 8, True) for x in (-6.5, -2.2, 2.2, 6.5)]; [arch(M, x, 3.03, 2.3, 0, 1.8, '#2f6f9a', 8) for x in (-6.5, -2.2, 2.2, 6.5)]; [bx(M, x - .6, x + .6, 4.8, 5.6, 0, .8, WOOD) for x in (-6, -2, 2, 6)]; r = random.Random(3); [dome(M, x + r.uniform(-.5, .5), 5.2 + r.uniform(-.3, .3), .8, [(.1, 0), (.14, .1), (0, .24)], r.choice(('#8f5aa8', '#e8a83a', '#4f9ab0', '#d8dce0')), 5) for x in (-6, -2, 2, 6) for _ in range(6 if lod < 2 else 2)]
    [bar(M, (x, 7, 0), (x, 7, 6.5), .05, WHT, 4) for x in (-8, 8)]; [poly(M, [(x, 7, 5.4), (x + 1.5, 7.1, 5.4), (x + 1.5, 7.1, 6.4), (x, 7, 6.4)], '#c1272d') for x in (-8, 8)]; return M
def minerals(lod):
    M = K.Mesh(f'minerals-{lod}'); r = random.Random(6); [bx(M, -2, 2, -.2 + .6 * k, .4 + .6 * k, 0, 1.1 - .35 * k, WOOD) for k in range(3)]
    for k in range(20 if lod < 2 else 9): x = r.uniform(-1.8, 1.8); q = k % 3; dome(M, x, .1 + .6 * q, 1.1 - .35 * q, [(.13, 0), (.17, .12), (.06, .28), (0, .34)], r.choice(('#8f5aa8', '#c83a5a', '#e8a83a', '#4f9ab0', '#e8e4dc', '#3f8a5a')), 5)
    dome(M, 2.6, -.3, 0, [(.36, 0), (.3, .75), (.22, 1.4), (0, 1.5)], '#6f5c44', 7); dome(M, 2.6, -.3, 1.42, [(.1, 0), (.14, .12), (.12, .3), (0, .36)], '#a8744e', 6); return M
def coach(lod): import alpen; M = alpen._bus(K.Mesh(f'coach-{lod}'), lod); return M
def lorry(lod):
    """An old lorry, painted, its load roped twice as high as its cab."""
    M = K.Mesh(f'lorry-{lod}'); n = seg(lod, 10, 7, 5); bx(M, 2, 3.8, -1.15, 1.15, .7, 2.6, '#2f6f9a'); bx(M, 3.8, 4.5, -1, 1, .7, 1.7, '#2f6f9a'); bx(M, 3.78, 3.84, -1, 1, 1.75, 2.45, GLASS); bx(M, -4.2, 1.9, -1.2, 1.2, .9, 2.2, SAF); bx(M, -4.2, 1.9, -1.23, 1.23, 1.4, 1.6, RED); r = random.Random(4)
    for k in range(18 if lod < 2 else 8): x, y, z = r.uniform(-3.8, 1.5), r.uniform(-.9, .9), r.uniform(2.2, 4); bx(M, x - .5, x + .5, y - .4, y + .4, z - .3, z + .4, r.choice(('#c8b48a', '#a88a5c', '#7a9a6a', '#b8584a')))
    [(bar(M, (x, s * .8, .48), (x, s * 1.15, .48), .48, DARK, n), disc(M, x, s * 1.14, .48, .22, '#b8bcb8', n)) for x in (-3, -1.9, 3.2) for s in (-1, 1)]; return M


# ---------------------------------------------------------------- Marrakech
def koutoubia(lod):
    """The great minaret, 77 m of rose sandstone: each face a different lattice of arches, a band of turquoise tile, a lantern, three golden globes; its low mosque behind."""
    M = K.Mesh(f'koutoubia-{lod}'); C, D, L = '#cf8a64', '#b06c4a', '#dda27c'; w = 6.4; bx(M, -w, w, -w, w, -2, 58, C); n = (12, 8, 5)[lod]
    def face(s, ax):   # s: side, ax 0: faces ±y, 1: faces ±x
        T = K.Mesh('t'); y = w
        for z0, z1 in ((8, 16), (19, 28), (31, 40)): bx(T, -4.6, 4.6, y, y + .12, z0, z1, L); m = 3 if z0 != 19 else 2; [arch(T, -4.6 + 9.2 * (k + .5) / m, y + .16, 9.2 / m * .62, z0 + .6, z0 + (z1 - z0) * .5, D, n) for k in range(m)]
        for k in range(-4, 5) if lod < 2 else ():
            for j in range(5): poly(T, [(k * 1.1 + (j % 2) * .55, y + .1, 43.2 + j * 1.3), (k * 1.1 + (j % 2) * .55 + .42, y + .1, 43.85 + j * 1.3), (k * 1.1 + (j % 2) * .55, y + .1, 44.5 + j * 1.3), (k * 1.1 + (j % 2) * .55 - .42, y + .1, 43.85 + j * 1.3)], D)
        bx(T, -w, w, y, y + .14, 51.4, 55.2, '#3fa8a4'); lod < 2 and [poly(T, [(x, y + .17, 52), (x + .5, y + .17, 53.3), (x, y + .17, 54.6), (x - .5, y + .17, 53.3)], '#f1e8d2') for x in [-5.6 + 1.4 * k for k in range(9)]]
        a = {(1, 0): 0, (-1, 0): math.pi, (1, 1): -math.pi / 2, (-1, 1): math.pi / 2}[(s, ax)]; c_, s_ = math.cos(a), math.sin(a); return T, (lambda p: (p[0] * c_ - p[1] * s_, p[0] * s_ + p[1] * c_, p[2]))
    for s in (1, -1):
        for ax in (0, 1): T, R = face(s, ax); [M.face([R(T.v[i]) for i in f], T.c[q] if hasattr(T, 'c') else C) for q, f in enumerate(T.f)]
    merlons(M, -w, w, -w, w, 58, 1.8, 1, 1.5, C); bx(M, -3.3, 3.3, -3.3, 3.3, 58, 68, C); [arch(M, 0, s * 3.36, 2.4, 60, 63, '#f6c070', n, True) for s in (1, -1)]; bx(M, -3.4, 3.4, -3.4, 3.4, 65.4, 67, '#3fa8a4'); merlons(M, -3.3, 3.3, -3.3, 3.3, 68, 1.3, .7, 1, C); dome(M, 0, 0, 68, [(2.9, 0), (2.9, 1.2), (2.2, 2.8), (.8, 3.8), (0, 4.1)], L, n); bar(M, (0, 0, 72), (0, 0, 78), .1, '#d8a83a', 5); [dome(M, 0, 0, 72.2 + q, [(.1, 0), (rr, rr), (0, rr * 2)], '#e8b83a', n) for q, rr in ((0, .9), (1.8, .65), (3.1, .42))]
    bx(M, 8, 68, -32, 24, -2, 8.5, C); merlons(M, 8, 68, -32, 24, 8.5, 2, 1.1, 1.1, C); [hip(M, 10 + 8 * k, 17 + 8 * k, -30, 22, 8.5, 2.6, .1, '#4a8460') for k in range(7)]; [arch(M, 12 + 6 * k, 24.06, 2.4, 0, 3.2, '#f6c070' if k % 2 else WOOD_D, n, k % 2 == 1) for k in range(9)]; return M


def rampart(lod):
    """12 m of the red city wall: rammed earth, putlog holes in rows, stepped merlons."""
    M = K.Mesh(f'rampart-{lod}'); bx(M, -6.05, 6.05, -1, 1, -2.5, 7.2, MAR); bx(M, -6.05, 6.05, .62, 1.02, 7.2, 7.5, MAR_D); m = 8; [(bx(M, -6 + 12 * (k + .5) / m - .45, -6 + 12 * (k + .5) / m + .45, .6, 1, 7.5, 8.3, MAR), bx(M, -6 + 12 * (k + .5) / m - .22, -6 + 12 * (k + .5) / m + .22, .6, 1, 8.3, 8.8, MAR)) for k in range(m)]; lod < 1 and [bx(M, -5.4 + 1.2 * k - .08, -5.4 + 1.2 * k + .08, *sorted((s * 1, s * 1.02)), z, z + .16, '#6f3a2a') for k in range(10) for z in (1.8, 3.6, 5.4) for s in (1, -1)]; lod < 2 and [bx(M, -6.05, 6.05, *sorted((s * 1, s * 1.012)), z, z + .05, MAR_D) for z in (.9, 2.7, 4.5, 6.3) for s in (1, -1)]; return M
def tower(lod): M = K.Mesh(f'tower-{lod}'); bx(M, -3.6, 3.6, -3.2, 3.2, -2.5, 10, MAR); merlons(M, -3.6, 3.6, -3.2, 3.2, 10, 1.5, .9, 1.2, MAR); lod < 2 and [bx(M, -2.7 + 1.35 * k - .08, -2.7 + 1.35 * k + .08, 3.2, 3.22, z, z + .16, '#6f3a2a') for k in range(5) for z in (2, 4, 6, 8)]; return M
def babmar(lod):
    """A great gate of the old city: blue-grey stone carved in shells round a deep horseshoe arch, between red towers."""
    M = K.Mesh(f'babmar-{lod}'); S, D = '#9aa09c', '#7c8480'; [(bx(M, *sorted((s * 7, s * 13)), -4, 4, -2, 13, MAR), merlons(M, *sorted((s * 7, s * 13)), -4, 4, 13, 1.5, .9, 1.2, MAR)) for s in (-1, 1)]; bx(M, -7, 7, -3, 3, -2, 12, MAR); bx(M, -6.6, 6.6, 3, 3.5, -1, 11.4, S); merlons(M, -7, 7, -3, 3, 12, 1.5, .9, 1.2, MAR); n = (14, 9, 6)[lod]
    for q, (w, c) in enumerate(((7.6, D), (6.6, S), (5.6, D), (4.6, '#4a2c20'))): arch(M, 0, 3.54 + .05 * q, w, -.2, 3.1, c, n)
    glow(-.18, .18, 4, 4.3, 5.4, 6, '#ffc878'); tiles(M, -6, 6, 3.5, 10, 11, ('#f1e8d2', TEAL, GREEN, BLUE), lod, 1, .9); [arch(M, s * 10, 4.06, 1.4, 5, 6.6, '#4a2c20', 8) for s in (-1, 1)]; return M
def menara(lod):
    """The pavilion by its basin: two storeys, a balcony of three arches, a green pyramid roof."""
    M = K.Mesh(f'menara-{lod}'); C = '#e0a47c'; bx(M, -6, 6, -6, 6, -1, 8.6, C); hip(M, -6, 6, -6, 6, 8.6, 5, .6, '#3f7a56'); bx(M, -5, 5, 6, 7.6, 4, 4.3, WHT); bx(M, -5, 5, 7.5, 7.6, 4.3, 5.2, WHT); [arch(M, x, 6.06, 2.2, 4.3, 5.9, '#f6c070', 10, True) for x in (-3, 0, 3)]; [arch(M, x, 6.04, 1.8, 0, 1.8, WOOD_D, 10) for x in (-3, 0, 3)]; bx(M, -50, 50, 9, 10, -.5, .7, '#d8b48c'); bx(M, -50, 50, 10, 84, -.4, .35, '#4a7a84'); bx(M, -50, 50, 84, 85, -.5, .7, '#d8b48c'); [bx(M, *sorted((s * 50, s * 51)), 9, 85, -.5, .7, '#d8b48c') for s in (-1, 1)]; return M
def foodstall(lod):
    """A night kitchen of the great square: a white canvas roof, hot lamps, smoking grills, benches, cooks in white."""
    M = K.Mesh(f'foodstall-{lod}'); n = seg(lod, 8, 6, 4); [bar(M, (x, y, 0), (x, y, 2.6), .04, '#b8bcb8', 4) for x in (-3, 3) for y in (-2, 2)]; [poly(M, [(-3.3, s * 2.3, 2.5), (3.3, s * 2.3, 2.5), (3.3, 0, 3.5), (-3.3, 0, 3.5)], '#f2ecdc') for s in (-1, 1)]; bx(M, -2.6, 2.6, -.5, .5, 0, .95, '#c8ccca'); bx(M, -2.5, 2.5, -.4, .4, .95, 1.0, DARK); glow(-2.3, 2.3, -.3, .3, 1.0, 1.03, '#ff7a2a'); [glow(x - .12, x + .12, -.12, .12, 2.5, 2.75, '#ffe8b0') for x in (-2, 0, 2)]
    [bar(M, (-2.2 + .4 * k, -.35, 1.1), (-2.2 + .4 * k, .35, 1.1), .04, '#8a4a2c', 4) for k in range(12 if lod < 2 else 4)]; [(bx(M, -2.8, 2.8, *sorted((s * 1.5, s * 1.8)), .45, .5, WOOD), bx(M, -2.8, 2.8, *sorted((s * 1.0, s * 1.35)), .72, .78, RED)) for s in (-1, 1)]
    for k, x in enumerate((-1.2, 1.1)): ZA.person(M, x, -.75, 0, WHT, WHT, n, '#a8744e')
    [ZA.person(M, -2.4 + 1.2 * k, 1.65, -.35, c, None, n, '#c08a62') for k, c in enumerate((BLUE, SAF, '#7a9a8a', RED, '#d8cdb4'))]; return M
def caleche(lod):
    """A horse-drawn calèche: green carriage, black hood, two horses, its driver."""
    M = K.Mesh(f'caleche-{lod}'); n = seg(lod, 12, 8, 6)
    for y in (-.45, .45): bar(M, (1.9, y, 1.15), (3.1, y, 1.2), .27, '#8a6a4c', 7); bar(M, (3.1, y, 1.25), (3.6, y, 1.85), .15, '#8a6a4c', 5); bar(M, (3.55, y, 1.85), (3.95, y, 1.6), .11, '#8a6a4c', 5); [bar(M, (u, y + v, 1), (u, y + v, 0), .06, '#6a4e38', 4) for u in (2, 3) for v in (-.14, .14)]
    bx(M, -1.6, .6, -.75, .75, .8, 1.35, GREEN); bx(M, -1.6, -1.4, -.75, .75, 1.35, 2.1, '#2a2826'); P = [(-1.5 + 1.2 * math.sin(t), 1.2 + 1.25 * math.cos(t)) for t in (-.2, .3, .8)]; [poly(M, [(a, -.78, b), (c, -.78, d), (c, .78, d), (a, .78, b)], '#2a2826') for (a, b), (c, d) in zip(P, P[1:])]; bx(M, -1.3, -.6, -.65, .65, 1.35, 1.55, RED); bx(M, .6, 1.1, -.5, .5, 1.3, 1.5, WOOD); ZA.person(M, .85, 0, .9, '#d8cdb4', None, 6, '#a8744e')
    for x, r in ((-1.2, .62), (.7, .48)): [(disc(M, x, s * .9, r, r, '#b8322a', n), disc(M, x, s * .905, r, r * .8, '#2a2826', n), disc(M, x, s * .91, r, r * .2, SAF, 6)) for s in (-1, 1)]
    [bar(M, (1, s * .2, .9), (3, s * .2, .95), .04, WOOD_D, 4) for s in (-1, 1)]; return M
def storks(lod): M = K.Mesh(f'storks-{lod}'); n = seg(lod, 9, 7, 5); dome(M, 0, 0, 0, [(.7, 0), (.9, .3), (.8, .5), (0, .42)], '#7a624a', n); [(dome(M, x, y, 1.0, [(.06, 0), (.2, .12), (.17, .34), (0, .46)], WHT, n), bar(M, (x - .15, y, 1.2), (x - .42, y, 1.05), .07, DARK, 4), bar(M, (x + .12, y, 1.35), (x + .22, y, 1.75), .04, WHT, 4), dome(M, x + .22, y, 1.72, [(.05, 0), (.07, .05), (0, .12)], WHT, 5), bar(M, (x + .27, y, 1.78), (x + .6, y, 1.7), .02, '#d0402a', 3), bar(M, (x, y, 1.05), (x, y, .4), .02, '#d0402a', 3)) for x, y in ((0, 0), (.3, .4))]; return M
def palace(lod):
    """A palace hotel behind its garden wall: long rose arcades, a green tiled roof, lanterns."""
    M = K.Mesh(f'palace-{lod}'); C = '#d08a68'; bx(M, -26, 26, -8, 5, -1.5, 9.5, C); hip(M, -26, 26, -8, 5, 9.5, 2.6, .5, '#3f7a56'); [(bx(M, x - 3, x + 3, 4, 6.4, -1.5, 13, C), hip(M, x - 3, x + 3, 0, 6.4, 13, 2.2, .4, '#3f7a56')) for x in (-23, 0, 23)]; arch(M, 0, 6.46, 3.2, 0, 3.4, '#f6c070', 12, True); arch(M, 0, 6.44, 4, -.1, 3.4, TEAL, 12)
    for x in range(-18, 19, 3): abs(x) > 3 and [arch(M, x, 5.05, 1.8, z, z + 1.8, '#f6c070' if (x // 3 + int(z)) % 2 else '#6a3c2c', 8, (x // 3 + int(z)) % 2 == 1) for z in (.2, 5.2)]
    tiles(M, -3, 3, 6.4, 9, 10.2, ('#f1e8d2', BLUE, GREEN, SAF), lod, 1, .9); return M
def fountain(lod): M = K.Mesh(f'fountain-{lod}'); n = seg(lod, 8, 8, 8); cyl(M, 0, 0, -.2, .7, 3.2, '#d8c8a4', n); cyl(M, 0, 0, .7, .72, 2.8, '#4a8a94', n); cyl(M, 0, 0, .5, 1.6, .35, '#d8c8a4', n); cyl(M, 0, 0, 1.6, 1.8, 1.1, TEAL, n); [poly(M, [(math.cos(a) * 3.0, math.sin(a) * 3.0, .12), (math.cos(b) * 3.0, math.sin(b) * 3.0, .12), (math.cos(b) * 3.0, math.sin(b) * 3.0, .62), (math.cos(a) * 3.0, math.sin(a) * 3.0, .62)], (BLUE, GREEN)[k % 2]) for k in range(8) for a, b in ((math.tau * k / 8 + .1, math.tau * (k + 1) / 8 - .1),)]; return M


ALL = [kar, karb, taxi, lorry, flag, borne, stall, pottery, donkey, goats, lantern, pise, maison, maisonb, maisonc]
KITS = {'merzouga': ALL + [bab, caravan, camels, tent, well, auberge, kasbah, ksar, fossils, quatre, mosque],
        'dades': ALL + [kasbah, kasbahb, ksar, fingers, inn, rugs, wall, quatre, tent, mosque],
        'tichka': ALL + [hut, marabout, mosque, summit, minerals, coach, kasbah, rugs, wall, ksar],
        'marrakech': [kar, taxi, flag, stall, pottery, donkey, lantern, koutoubia, rampart, tower, babmar, menara, foodstall, caleche, storks, palace, fountain, rugs, mosque, marabout]}


def earth(path, names, k=.3):
    """The Tafilalet's dry earth [route polish]: the walls' browns drawn this much nearer to grey; in a low sun they were orange."""
    import base64, json; d = json.load(open(path))
    for n, a in d['assets'].items():
        if n.split('-')[0] not in names or n.endswith('-glow'): continue
        b = bytearray(base64.b64decode(a['color']))
        for i in range(0, len(b), 3):
            r, g, l = b[i:i + 3]
            if r > g >= l and 40 < r - l < 130: y = .3 * r + .59 * g + .11 * l; b[i:i + 3] = bytes(round(min(255, (v + (y - v) * k) * 1.04)) for v in (r, g, l))
        a['color'] = base64.b64encode(bytes(b)).decode()
    json.dump(d, open(path, 'w'), separators=(',', ':'))


def main():
    global G
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}; KL = sys.modules[K.export_lods.__module__]; KL.TRIM_OVERRIDE = {f'ma_{f.__name__}': 'plaster' for f in fns if f in (pise, maison, maisonb, maisonc, bab, auberge, kasbah, ksar, mosque, well)} if kit == 'merzouga' else {}   # ([route polish] earth, not orange brick: the walls' browns were read as brick)
        for f in fns:
            lods = []
            for l in range(3):
                G = NO.G = NZ.G = ZA.G = AU.G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = G
            assets[f'ma_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'ma_{f.__name__}-glow'] = ([g.obj()],)
        G = NO.G = NZ.G = ZA.G = AU.G = None
        K.export_lods(f'models/maghreb/{kit}.json', assets, scale=50, note=f'The Morocco row ({kit}) — tools/blender/maghreb/maghreb.py')
        if kit == 'merzouga': earth(f'models/maghreb/{kit}.json', KL.TRIM_OVERRIDE)


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()

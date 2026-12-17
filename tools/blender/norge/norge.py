"""The Norway row's Blender kits (models/norge/atlanter.json, troll.json, geiranger.json, lofoten.json: a route loads only its own).
[norway, 17 Dec 2026]

Built on the New Zealand, Greece and Spain kits' helpers (kitlib: Z up, metres, real scale, vertex colours, three explicit LODs) and placed
by tools/norway_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y. Lit parts: `<name>-glow`.

  Everywhere   no_bil, no_bilb, no_bobil (parked), no_flagg (the flag), no_postkasse (mailboxes), no_benk, no_vaffel (a waffle stall), no_hus, no_husb (wooden
               houses), no_stabbur (a storehouse on pillars), no_naust (a boathouse), no_skigard (6 m of slanting rail fence), no_sau (sheep), no_kyrkje
  Atlantic     no_fyr (a red-and-white lighthouse), no_holme, no_holmeb (skerries in their surf), no_brenning (a breaking wave), no_skoyte (a fishing boat
               rolling in the swell), no_gangbru (the viewing walk over the rocks), no_fiskehjell
  Trollstigen  no_troll (a stone troll), no_senter (the visitor centre in its water), no_plattform (the viewing platform), no_varde (cairns), no_skilt (the
               troll warning sign), no_tog (a train at the station), no_tind (a crag)
  Geiranger    no_cruise (a cruise ship), no_ferje (a car ferry), no_hotell (the old hotel), no_atte (an eight-sided white church), no_bom (the toll gate),
               no_skywalk (the platform on the summit), no_hytte (a turf-roofed lodge), no_snokant (6 m of ploughed snow wall)
  Lofoten      no_rorbu, no_rorbub (fishing cabins on stilts), no_rorburad (a row of five), no_hjell (racks of drying cod), no_sjark (a small boat),
               no_brygge (the quay's warehouse), no_snomann, no_spark (kick sleds), no_lykt (a lamp), no_baal (a bonfire and its circle)

    python3 tools/blender/norge/norge.py [kit]        (a Python with the Blender module: pip install bpy)
"""
import math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('aotearoa', 'ellada', 'nippon', 'espana', 'france', 'italia'): sys.path.insert(0, os.path.join(B, d))
from france import K, bar, bx, cyl, gable, hip, dome, seg, DARK, GLASS, IRON
import espana as ES
import nippon as NP
import aotearoa as NZ
from ellada import log, ring

ROD, ROD_D, HVT, HVT_D, OKR, OKR_D = '#a5342a', '#7c241e', '#f1efe8', '#d6d3c8', '#d9a63c', '#b5862a'
TRE, TRE_D, TRE_L, SKI, SKI_D, TORV = '#7a6248', '#544232', '#b0946c', '#5a6468', '#454e52', '#6f8a46'
GNE, GNE_D, GNE_L, SNO, SNO_B, ISB, LYS = '#85888a', '#686c6f', '#a3a6a6', '#f3f7fb', '#dbe6f0', '#1f6f86', '#ffcf86'
G = None


def glow(*a, **k): G is not None and bx(G, *a, **k)
def win(M, x, Y, z, w, h, lit=True, s=1, frame=HVT, d=.06):
    a = sorted((Y, Y + s * d)); bx(M, x - w / 2 - .1, x + w / 2 + .1, a[0], a[1], z - .1, z + h + .1, frame); b = sorted((Y + s * d, Y + s * (d + .03)))
    (glow if lit else lambda *q: bx(M, *q))(x - w / 2, x + w / 2, b[0], b[1], z, z + h, LYS if lit else '#33434e'); c = sorted((Y + s * (d + .03), Y + s * (d + .045))); bx(M, x - .03, x + .03, c[0], c[1], z, z + h, frame); bx(M, x - w / 2, x + w / 2, c[0], c[1], z + h * .55, z + h * .55 + .05, frame)
def door(M, x, Y, w=1, h=2.1, col=ROD_D, s=1): a = sorted((Y, Y + s * .07)); bx(M, x - w / 2 - .1, x + w / 2 + .1, a[0], a[1], 0, h + .1, HVT); b = sorted((Y + s * .07, Y + s * .11)); bx(M, x - w / 2, x + w / 2, b[0], b[1], 0, h, col)
def name(M, lod): M.name = f'{sys._getframe(1).f_code.co_name}-{lod}'; return M
def boards(M, x0, x1, Y, z0, z1, col, n, s=1): [bx(M, x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * k / n + .05, *sorted((Y, Y + s * .03)), z0, z1, col) for k in range(n + 1)]


# ---------------------------------------------------------------- everywhere
def bil(lod): return name(ES.coche(lod, '#3f4a52'), lod)
def bilb(lod): return name(ES.coche(lod, '#b8c2c6'), lod)
def bobil(lod): return name(NZ.camper(lod), lod)
def sau(lod): return name(ES.herd('sau', lod, 8, .78, ('#efeade', '#e4dccb', '#5a4e44', '#f3efe4'), 5, 51, '#3a322c', False, 0), lod)
def benk(lod): return name(NZ.picnic(lod), lod)


def flagg(lod):
    """The flag: red, a blue cross edged in white, on a white pole with a gilt knob."""
    M = K.Mesh(f'flagg-{lod}'); cyl(M, 0, 0, 0, 9, .07, HVT, seg(lod, 8, 6, 4), .04); dome(M, 0, 0, 9, [(.09, 0), (.1, .08), (0, .18)], '#d9b24a', 6); L, H, z0 = 3.3, 2.4, 6.5; w = lambda x: .22 * math.sin(x * 2.2) * x / L
    U = [0, 6, 7, 9, 10, 22]; V = [0, 6, 7, 9, 10, 16]
    for i in range(5):
        for j in range(5):
            c = '#1b2f63' if i == 2 or j == 2 else HVT if i in (1, 3) or j in (1, 3) else '#c22a30'; m = 3 if i == 4 and lod < 2 else 1
            for k in range(m): a, b = U[i] + (U[i + 1] - U[i]) * k / m, U[i] + (U[i + 1] - U[i]) * (k + 1) / m; a, b = a / 22 * L, b / 22 * L; q = [(a + .06, w(a), z0 + V[j] / 16 * H), (b + .06, w(b), z0 + V[j] / 16 * H), (b + .06, w(b), z0 + V[j + 1] / 16 * H), (a + .06, w(a), z0 + V[j + 1] / 16 * H)]; M.face(q, c); M.face(q[::-1], c)
    return M


def postkasse(lod): M = K.Mesh(f'postkasse-{lod}'); [bx(M, x - .05, x + .05, -.05, .05, 0, 1.3, TRE) for x in (-.8, .8)]; bx(M, -1.1, 1.1, -.2, .1, 1.35, 1.4, TRE_D); [(bx(M, x - .17, x + .17, .0, .22, .85, 1.3, c), bx(M, x - .19, x + .19, -.02, .25, 1.3, 1.34, DARK)) for x, c in ((-.75, '#2f6a4a'), (-.37, ROD), (.01, DARK), (.39, '#2f6a4a'), (.77, OKR))]; return M


def vaffel(lod):
    """A waffle stall: a red hut with its hatch up, a heart on the sign, benches, a string of lamps."""
    M = K.Mesh(f'vaffel-{lod}'); bx(M, -1.8, 1.8, -1.2, 1, 0, 2.4, ROD); gable(M, -1.8, 1.8, -1.2, 1, 2.4, .9, .35, SKI, ROD, 'x'); bx(M, -1.2, 1.2, 1, 1.04, 1, 2.1, DARK); glow(-1.1, 1.1, 1.04, 1.06, 1.3, 2.0, LYS); bx(M, -1.35, 1.35, 1, 1.5, .9, 1, TRE_L); q = [(-1.3, 1, 2.15), (1.3, 1, 2.15), (1.3, 2.1, 2.5), (-1.3, 2.1, 2.5)]; M.face(q, HVT); M.face(q[::-1], HVT)
    bx(M, -.9, .9, 1.1, 1.16, 2.65, 3.25, HVT); [bx(M, x - .14, x + .14, 1.16, 1.18, 2.9, 3.12, ROD) for x in (-.12, .12)]; bx(M, -.13, .13, 1.16, 1.18, 2.78, 2.95, ROD)
    for x in (-2.6, 2.6): bx(M, x - .4, x + .4, 2.6, 4.4, .7, .76, TRE_L); [bx(M, x + s * .75 - .15, x + s * .75 + .15, 2.6, 4.4, .42, .47, TRE_L) for s in (-1, 1)]; [bx(M, x - .35, x + .35, y - .05, y + .05, 0, .7, TRE) for y in (2.8, 4.2)]
    [bar(M, (x, 5, 0), (x, 5, 2.8), .04, TRE, 4) for x in (-3.6, 3.6)]; [glow(-3.6 + .9 * k - .05, -3.6 + .9 * k + .05, 4.95, 5.05, 2.35 + .022 * (k - 4) ** 2, 2.47 + .022 * (k - 4) ** 2, LYS) for k in range(9)]; return M


def hus(lod, wall=HVT, roof=SKI, dr=ROD_D, trim=HVT):
    """A wooden house: two floors of weatherboard, a steep slate roof, white trim, a small porch."""
    M = K.Mesh(f'hus-{lod}'); bx(M, -4.6, 4.6, -3.4, 3.4, -1, .5, GNE); bx(M, -4.5, 4.5, -3.3, 3.3, .5, 5.2, wall); gable(M, -4.5, 4.5, -3.3, 3.3, 5.2, 3.2, .45, roof, wall, 'x'); bx(M, .9, 1.7, -.5, .3, 7, 9.4, '#9a5a48')
    [win(M, x, 3.3, z, 1, 1.3, (x * 3 + z) % 3 < 2.2, frame=trim) for x in (-3.2, 3.2) for z in (1.4, 3.7)]; win(M, 0, 3.3, 3.7, 1, 1.3, True, frame=trim); bx(M, -1.3, 1.3, 3.3, 4.8, -.5, .55, GNE); [bx(M, x - .07, x + .07, 4.6, 4.74, .55, 2.9, trim) for x in (-1.2, 1.2)]; gable(M, -1.4, 1.4, 3.3, 4.9, 2.9, .9, .15, roof, wall, 'y'); bx(M, -.5, .5, 3.36, 3.42, .55, 2.6, dr)
    for x in (-4.5, 4.5): bx(M, x - .06, x + .06, 3.28, 3.38, .5, 5.2, trim)
    if lod < 1: boards(M, -4.4, 4.35, 3.3, .55, 5.2, HVT_D if wall == HVT else ROD_D if wall == ROD else OKR_D, 30)
    return M
def husb(lod): M = hus(lod, ROD, '#4a5256', HVT); M.name = f'husb-{lod}'; return M
def husc(lod): M = hus(lod, OKR, '#6a4a3e', ROD_D); M.name = f'husc-{lod}'; return M


def stabbur(lod):
    """A log storehouse on stone pillars, its upper floor jutting out, turf on the roof."""
    M = K.Mesh(f'stabbur-{lod}'); [bx(M, x - .25, x + .25, y - .25, y + .25, -.5, .8, GNE) for x in (-1.9, 0, 1.9) for y in (-1.9, 1.9)]; bx(M, -2.2, 2.2, -2.2, 2.2, .8, 3, TRE); bx(M, -2.7, 2.7, -2.7, 2.7, 3, 5, TRE_D); gable(M, -2.7, 2.7, -2.7, 2.7, 5, 1.9, .45, TORV, TRE_D, 'x'); bx(M, -.5, .5, 2.2, 2.28, .8, 2.7, TRE_D)
    if lod < 2: [bx(M, -2.24 - .05, 2.24 + .05, *sorted((s * 2.2, s * 2.26)), .85 + .36 * k, 1.08 + .36 * k, TRE_L if k % 2 else TRE) for k in range(6) for s in (1, -1)]; [cyl(M, x, y, 6.3, 6.6, .1, '#8aa458', 4, .02) for x, y in ((-1.8, .4), (.6, -.5), (1.7, .3))]
    return M


def naust(lod): M = K.Mesh(f'naust-{lod}'); bx(M, -2.5, 2.5, -4.5, 3.5, -1, 2.6, ROD); gable(M, -2.5, 2.5, -4.5, 3.5, 2.6, 1.9, .35, SKI, ROD, 'y'); bx(M, -1.6, 1.6, 3.5, 3.58, -.6, 2.4, DARK); [bx(M, x - .05, x + .05, 3.58, 3.64, -.6, 2.4, HVT) for x in (-1.65, 0, 1.65)]; [log(M, x, 3.6, 10, -.5 - 0, .12, TRE_D, seg(lod, 6, 5, 4)) for x in (-.9, .9)]; return M


def skigard(lod):
    """A roundpole fence, 6 m along x: slanting split rails between paired stakes."""
    M = K.Mesh(f'skigard-{lod}')
    for x in (-3, -1.5, 0, 1.5): [bar(M, (x + o, s * .09, -.3), (x + o, s * .09, 1.45), .035, TRE_D, 4) for o, s in ((0, 1), (.12, -1))][:2 if lod < 2 else 1]
    for k in range((13, 9, 5)[lod]): x = -3.8 + 7.6 * k / (13, 9, 5)[lod]; bar(M, (max(-3.1, x - .6), 0, .12 if x > -2.5 else .4), (min(3.1, x + 1.5), 0, 1.25 if x < 1.6 else .8), .038 if lod < 2 else .06, ('#8d8676', '#7a7364', '#9a9484')[k % 3], 4)
    return M


def kyrkje(lod):
    """A white wooden church: nave, a west tower with a slate spire."""
    M = K.Mesh(f'kyrkje-{lod}'); bx(M, -4.4, 4.4, -13, 5, -1, .6, GNE); bx(M, -4.2, 4.2, -12.8, 5, .6, 5.6, HVT); gable(M, -4.2, 4.2, -12.8, 5, 5.6, 4.6, .4, SKI, HVT, 'y'); bx(M, -2.2, 2.2, 5, 9.2, -1, 10.6, HVT); bx(M, -2.4, 2.4, 4.8, 9.4, 10.6, 10.9, HVT_D); cyl(M, 0, 7.1, 10.9, 19.5, 2.7, SKI, seg(lod, 8, 8, 4), .05); bar(M, (0, 7.1, 19.4), (0, 7.1, 21), .06, '#d9b24a', 4); bar(M, (-.4, 7.1, 20.4), (.4, 7.1, 20.4), .05, '#d9b24a', 4); door(M, 0, 9.2, 1.6, 2.8, ROD_D); win(M, 0, 9.2, 6.8, 1, 1.6, True)
    for s in (1, -1):
        for y in (-10.4, -7.2, -4, -.8, 2.4): x = sorted((s * 4.2, s * 4.28)); bx(M, *x, y - .65, y + .65, 1.6, 4.4, HVT_D); glow(*sorted((s * 4.28, s * 4.31)), y - .5, y + .5, 1.8, 4.2, LYS)
    return M


# ---------------------------------------------------------------- the Atlantic Road
def fyr(lod):
    """A skerry lighthouse: a white tower with red bands, its lantern lit, the keeper's red-roofed house."""
    M = K.Mesh(f'fyr-{lod}'); n = seg(lod, 14, 9, 6); R = lambda z: 2.6 - z * .06
    for k in range(5): z = 2.6 * k; cyl(M, 0, 0, z - (1.5 if k == 0 else 0), z + 2.6, R(z), (HVT, '#b8322a')[k % 2], n, R(z + 2.6))
    cyl(M, 0, 0, 13, 13.4, 2.5, DARK, n); cyl(G or M, 0, 0, 13.4, 15.2, 1.3, '#fff1c4', n); [bar(M, (math.cos(a) * 1.4, math.sin(a) * 1.4, 13.4), (math.cos(a) * 1.4, math.sin(a) * 1.4, 15.2), .05, DARK, 4) for a in [math.tau * k / 8 for k in range(8)]]; dome(M, 0, 0, 15.2, [(1.6, 0), (1.2, .7), (.3, 1.2), (0, 1.9)], '#b8322a', n)
    bx(M, 4, 13, -3.4, 3.4, -1.5, 4.2, HVT); gable(M, 4, 13, -3.4, 3.4, 4.2, 2.6, .35, '#b8322a', HVT, 'x'); [win(M, x, 3.4, 1.4, 1, 1.4, True) for x in (5.6, 8.5, 11.4)]; return M


def surf(M, R0, R1, n, sd, z=.15):
    R = random.Random(sd); J = [R.uniform(.82, 1.2) for _ in range(n)]
    for k in range(n):
        a, b = math.tau * k / n, math.tau * (k + 1) / n; u, v = J[k], J[(k + 1) % n]; p = lambda r, t, h: (math.cos(t) * r, math.sin(t) * r * .62, h)
        M.face([p(R0, a, z + .25), p(R1 * u, a, z), p(R1 * v, b, z), p(R0, b, z + .25)], ('#f2f7f8', '#dcebee', '#f7fafa')[k % 3])
def holme(lod, r=16, h=4.5, sd=3):
    """A skerry: a low whaleback of grey gneiss, weed-dark at the waterline, white water all round it."""
    M = K.Mesh(f'holme-{lod}'); n = seg(lod, 16, 10, 7); R = random.Random(sd); J = [[R.uniform(.84, 1.14) for _ in range(n)] for _ in range(5)]; L = [(r * 1.04, -3, '#2f3330'), (r, .5, '#3c403a'), (r * .86, h * .45, GNE_D), (r * .55, h * .85, GNE), (r * .18, h, GNE_L)]
    P = lambda i, k: (math.cos(math.tau * k / n) * L[i][0] * J[i][k % n], math.sin(math.tau * k / n) * L[i][0] * .62 * J[i][k % n], L[i][1] * (1 if i < 2 else J[i][(k + 2) % n]))
    for i in range(4): [M.face([P(i, k), P(i, k + 1), P(i + 1, k + 1), P(i + 1, k)], (L[i][2], L[i + 1][2])[(k * 3 + i) % 2]) for k in range(n)]
    M.face([P(4, k) for k in range(n)], '#8f9a72'); surf(M, r * .97, r * 1.3, n, sd + 1); return M
def holmeb(lod): M = holme(lod, 8, 2.4, 8); M.name = f'holmeb-{lod}'; return M


def brenning(lod):
    """A wave breaking on rock: a fan of white water 9 m high, spray thrown off its top."""
    M = K.Mesh(f'brenning-{lod}'); R = random.Random(6); n = (34, 18, 8)[lod]
    for k in range(n):
        a = -1.25 + 2.5 * (k + .5) / n; h = 8.5 * math.cos(a * .9) * R.uniform(.55, 1.05); x = math.sin(a) * 7 + R.uniform(-.6, .6); s = (1, 1.4, 2.2)[lod]; y = R.uniform(-1.2, 1.2)
        dome(M, x * .6, y, -.6, [(1.2 * s, 0), (1.25 * s, h * .18), (.9 * s, h * .42), (.35 * s, h * .62), (0, h * .7)], ('#e8f1f3', '#f6fafa', '#d6e6ea')[k % 3], seg(lod, 6, 4, 3)); dome(M, x * .85, y * 1.3, h * .55, [(.55 * s, 0), (.8 * s, .5), (.4 * s, 1.2), (0, 1.5)], ('#f7fbfb', '#e8f1f3')[k % 2], seg(lod, 5, 4, 3))
        lod < 2 and [dome(M, x + R.uniform(-1.4, 1.4), y * 2, h * R.uniform(.75, 1.2), [(.12, 0), (.2, .15), (0, .35)], '#f7fbfb', 4) for _ in range(2)]
    surf(M, 2, 9, seg(lod, 14, 9, 6), 4, .05); return M


def skoyte(lod, hullc='#2f5f7a'):
    """A coastal fishing boat, 14 m, pitched up on a swell, its deck lights on."""
    M = K.Mesh(f'skoyte-{lod}'); ES.hull(M, 0, 0, -.3, 14, 4.4, 2.2, TRE_L, hullc, n=seg(lod, 10, 7, 5)); bx(M, -1.5, 1.5, -5, -1, 1.7, 4.6, HVT); bx(M, -1.7, 1.7, -5.2, -.8, 4.6, 4.8, ROD); [glow(x - .5, x + .5, -1, -.95, 3.4, 4.2, LYS) for x in (-.8, .8)]; bar(M, (0, -3, 4.8), (0, -3, 9), .09, HVT, 5); bar(M, (0, 1.8, 1.8), (0, 1.8, 7), .1, OKR, 5); bar(M, (0, 1.8, 6.6), (0, 6, 3), .04, DARK, 3); bar(M, (0, -3, 8.8), (0, 1.8, 6.9), .03, DARK, 3); glow(-.12, .12, -3.12, -2.88, 8.6, 8.85, '#fff1c4'); [dome(M, x, y, 1.7, [(.3, 0), (.34, .3), (.2, .55), (0, .6)], c, 6) for x, y, c in ((-1, .6, '#e2702a'), (-.6, 1.2, '#e2702a'), (1, .3, OKR))]; return M
def skoyteb(lod): M = skoyte(lod, ROD); M.name = f'skoyteb-{lod}'; return M


def gangbru(lod):
    """The viewing walk: 30 m of steel path curving over the rocks on thin legs, a mesh rail."""
    M = K.Mesh(f'gangbru-{lod}'); n = (14, 9, 5)[lod]; p = lambda t: (-15 + 30 * t, 4 * math.sin(t * math.pi), 1.1 + .7 * math.sin(t * math.pi))
    for k in range(n):
        (x0, y0, z0), (x1, y1, z1) = p(k / n), p((k + 1) / n); q = [(x0, y0 - 1, z0), (x1, y1 - 1, z1), (x1, y1 + 1, z1), (x0, y0 + 1, z0)]; M.face(q, '#a9b2b5'); M.face(q[::-1], SKI)
        for s in (-1, 1): bar(M, (x0, y0 + s, z0 + 1.1), (x1, y1 + s, z1 + 1.1), .04, IRON, 4); lod < 2 and [bar(M, (x0, y0 + s, z0 + h), (x1, y1 + s, z1 + h), .015, IRON, 3) for h in (.35, .7)]; bar(M, (x0, y0 + s, z0), (x0, y0 + s, z0 + 1.1), .03, IRON, 4)
        k % 2 == 0 and [bar(M, (x0, y0 + s * .8, z0), (x0, y0 + s * .8, -1.2), .05, '#8a5a3c', 4) for s in (-1, 1)]
    return M


# ---------------------------------------------------------------- Trollstigen
def stones(M, n, R0, smin, smax, cols, sd, lod):
    R = random.Random(sd)
    for k in range(n): a, d = R.uniform(0, math.tau), R0 * math.sqrt(R.random()); s = R.uniform(smin, smax); dome(M, math.cos(a) * d, math.sin(a) * d, 0, [(s * .9, -.4 * s), (s, .15 * s), (s * .7, .55 * s), (0, .78 * s)], cols[k % len(cols)], (7, 6, 5)[lod])


def troll(lod):
    """A stone troll, sitting: 5 m of lichened gneiss, a great nose, moss for hair, a small pine on his head, a walking stick."""
    M = K.Mesh(f'troll-{lod}'); n = seg(lod, 10, 7, 5); S, D, L = '#84877f', '#6a6e66', '#9a9d92'
    stones(M, 7, 2.6, .5, 1.1, (S, D), 3, lod); dome(M, 0, 0, .2, [(1.7, 0), (1.9, .9), (1.6, 2), (1.2, 2.8), (0, 3)], S, n)
    for s in (-1, 1): dome(M, s * 1.1, 1.3, .1, [(.8, 0), (.85, .7), (.55, 1.4), (0, 1.6)], D, n); bar(M, (s * 1.1, 1.5, .6), (s * 1.25, 2.6, .25), .42, S, n); dome(M, s * 1.3, 2.9, 0, [(.5, 0), (.55, .3), (.3, .6), (0, .65)], D, n); bar(M, (s * 1.35, .1, 2.6), (s * 1.75, 1.2, 1.6), .33, S, n); dome(M, s * 1.75, 1.4, 1.35, [(.2, 0), (.36, .2), (.28, .5), (0, .6)], D, n)
    dome(M, 0, .3, 2.7, [(.9, 0), (1.2, .5), (1.1, 1.2), (.6, 1.8), (0, 2)], L, n); bar(M, (0, 1.1, 3.6), (0, 2.1, 3.2), .34, D, n); dome(M, 0, 2.1, 2.95, [(.2, 0), (.38, .2), (.28, .5), (0, .6)], D, n)
    for s in (-1, 1): dome(M, s * .42, 1.2, 3.75, [(.1, 0), (.2, .12), (.12, .3), (0, .34)], '#efe9d2', 6); dome(M, s * .42, 1.38, 3.82, [(.04, 0), (.08, .06), (0, .14)], '#1e2220', 5); bx(M, s * .42 - .28, s * .42 + .28, 1.12, 1.42, 4.1, 4.24, D); bar(M, (s * 1.05, .3, 3.5), (s * 1.6, .1, 3.9), .22, S, 6)
    bx(M, -.55, .55, 1.2, 1.34, 3.0, 3.08, '#3c403a'); [dome(M, math.cos(a) * .7, .1 + math.sin(a) * .6, 4.2, [(.45, 0), (.5, .2), (.2, .5), (0, .55)], ('#6f8a46', '#5f7a3c')[i % 2], 6) for i, a in enumerate((0, 1.2, 2.4, 3.6, 4.9))]
    cyl(M, .1, 0, 4.6, 5.1, .05, TRE_D, 5); [cyl(M, .1, 0, 4.9 + .4 * k, 5.6 + .4 * k, .42 - .1 * k, '#4a6a48', 6, .02) for k in range(3)]; bar(M, (2.0, 1.5, -.1), (1.8, 1.4, 4.2), .1, TRE, 5); return M


def senter(lod):
    """The visitor centre: long folded concrete roofs like the peaks behind, walls of glass, a still pool in front."""
    M = K.Mesh(f'senter-{lod}')
    for x0, x1, y, h, p in ((-22, -2, -2, 5.5, 5.5), (0, 16, 1, 5, 4)):
        bx(M, x0, x1, y - 6, y + 5, -1.5, h * .6, '#a7a59d'); m = (x0 + x1) / 2 + 3; A, Bk = [(x0 - 1, y + 6, h * .55), (m, y + 6, h + p), (x1 + 1, y + 6, h * .6)], [(x0 - 1, y - 7, h * .55), (m, y - 7, h + p * .8), (x1 + 1, y - 7, h * .6)]
        for a, b, c, d in ((A[0], A[1], Bk[1], Bk[0]), (A[1], A[2], Bk[2], Bk[1])): M.face([a, b, c, d], '#8c8a82'); M.face([a, b, c, d][::-1], '#bab7ac')
        M.face([(x0, y + 5, h * .58), (x1, y + 5, h * .62), (m, y + 5, h + p - .4)], GLASS); M.face([(x0, y - 6, h * .58), (m, y - 6, h + p * .8 - .4), (x1, y - 6, h * .62)], '#a7a59d'); k = (7, 7, 4)[lod]; [glow(x0 + (x1 - x0) * i / k + .15, x0 + (x1 - x0) * (i + 1) / k - .15, y + 5, y + 5.06, .2, h * .57, LYS) for i in range(k)]
    bx(M, -24, 18, 8, 19, -.4, .02, '#8fb4be'); bx(M, -24.6, 18.6, 7.4, 8, -1, .3, '#a7a59d'); bx(M, -24.6, 18.6, 19, 19.6, -1, .3, '#a7a59d'); return M


def plattform(lod):
    """The viewing platform: a rust-red steel deck out over the drop (+y), glass at its lip."""
    M = K.Mesh(f'plattform-{lod}'); C = '#8f4a30'; q = [(-3.5, 0, .3), (3.5, 0, .3), (5, 11, .5), (-2.5, 13, .5)]; M.face(q, '#a85a3a'); M.face([(x, y, z - .5) for x, y, z in q][::-1], C); P = q + q[:1]
    for (a, b, c), (d, e, f) in list(zip(P, P[1:]))[1:]: M.face([(a, b, c - .5), (d, e, f - .5), (d, e, f), (a, b, c)], C); g = [(a, b, c), (d, e, f), (d, e, f + 1.15), (a, b, c + 1.15)]; M.face(g, '#b9d2d8' if b > 10 else C); M.face(g[::-1], '#b9d2d8' if b > 10 else C)
    for x, y in ((-2, 8), (3.4, 8)): bar(M, (x, y, 0), (x * .8, y - 5, -9), .22, C, 5)
    return M


def varde(lod):
    M = K.Mesh(f'varde-{lod}'); R = random.Random(9); n = seg(lod, 7, 6, 5)
    for x, y, h in ((0, 0, 1.7), (1.6, .8, .9), (-1.5, .5, 1.1), (.6, -1.5, .7), (-2.8, -.6, .6)):
        z = -.1; r = h * .36
        while z < h: t = R.uniform(.14, .22); dome(M, x + R.uniform(-.05, .05), y + R.uniform(-.05, .05), z, [(r * .9, 0), (r, t * .5), (r * .8, t)], (GNE, GNE_D, GNE_L)[int(z * 9) % 3], n); z += t; r *= .86
    return M


def skilt(lod):
    """The road sign that warns of trolls: a red triangle, a black troll."""
    M = K.Mesh(f'skilt-{lod}'); cyl(M, 0, 0, 0, 3.4, .05, '#b8bcbc', 6); T = lambda r, y: [(math.cos(a) * r, y, 2.7 + math.sin(a) * r) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]; M.face(T(.78, .08)[::-1], '#c22a30'); M.face(T(.78, .06), '#8a8f90'); M.face(T(.56, .09)[::-1], HVT)
    for q in ((-.14, .14, 2.42, 2.78), (-.1, .1, 2.78, 2.98), (-.24, -.14, 2.5, 2.72), (.14, .24, 2.5, 2.72), (.08, .22, 2.84, 2.9), (-.13, -.04, 2.3, 2.42), (.04, .13, 2.3, 2.42)): bx(M, q[0], q[1], .095, .105, q[2], q[3], '#1c1e20')
    bx(M, -.5, .5, .06, .09, 1.6, 2.0, HVT); bx(M, -.4, .4, .09, .1, 1.76, 1.84, '#1c1e20'); return M


def tog(lod):
    """A train at the platform: three cars, dark red over grey, windows lit; 54 m along x."""
    M = K.Mesh(f'tog-{lod}'); bx(M, -28, 28, 2.1, 5.5, -.3, .75, '#a3a198')
    for i in range(3):
        x0 = -27 + 18.2 * i; x1 = x0 + 17.6; bx(M, x0, x1, -1.45, 1.45, .5, 3.6, '#8f2a2c'); bx(M, x0, x1, -1.46, 1.46, .5, 1.3, '#5f666a'); bx(M, x0 + .1, x1 - .1, -1.2, 1.2, 3.6, 3.9, '#5f666a'); bx(M, x0 + .6, x1 - .6, -1.2, 1.2, .05, .5, DARK); bx(M, x0 + 1, x1 - 1, 1.45, 1.48, 1.75, 2.85, '#2a3238'); m = (9, 9, 4)[lod]; [glow(x0 + 1.2 + (x1 - x0 - 2.4) * k / m + .12, x0 + 1.2 + (x1 - x0 - 2.4) * (k + 1) / m - .12, 1.48, 1.5, 1.85, 2.75, LYS) for k in range(m)]
    for s in (1, -1): q = [(s * 27.9 if s > 0 else -27, -1.45, .5), (s * 27.9 if s > 0 else -27, 1.45, .5), (s * 27.2 if s > 0 else -26.6, 1.45, 3.6), (s * 27.2 if s > 0 else -26.6, -1.45, 3.6)]; M.face(q if s > 0 else q[::-1], '#8f2a2c')
    [bx(M, -30, 30, y - .05, y + .05, -.05, .08, '#7a726a') for y in (-.75, .75)]; return M


def tind(lod): M = K.Mesh(f'tind-{lod}'); NZ.cragm(M, 15, 19, 10, 71, lod, (GNE, GNE_D, '#777b7c')); return M


# ---------------------------------------------------------------- Geiranger and Dalsnibba
def cruise(lod):
    """A cruise ship, 190 m: white, eight lit decks of balconies, a blue hull band, a raked funnel."""
    M = K.Mesh(f'cruise-{lod}'); L, W = 95, 13; n = (12, 8, 4)[lod]; w = lambda t: W * (1 if t < .7 else max(.04, 1 - ((t - .7) / .3) ** 2))
    for i in range(n):
        a, b = i / n, (i + 1) / n; x0, x1 = -L + 2 * L * a, -L + 2 * L * b; u, v = w(a), w(b); f0, f1 = 11 + 5 * max(0, a - .7) * 3, 11 + 5 * max(0, b - .7) * 3
        for s in (1, -1):
            for z0, z1, q0, q1, c in ((-3, 1.4, .86, .95, '#1f3f66'), (1.4, None, .95, 1, HVT)): h0, h1 = (z1 or f0), (z1 or f1); p = [(x0, s * u * q0, z0), (x1, s * v * q0, z0), (x1, s * v * q1, h1), (x0, s * u * q1, h0)]; M.face(p[::-1] if s > 0 else p, c)
        M.face([(x0, -u, f0), (x1, -v, f1), (x1, v, f1), (x0, u, f0)], '#b5a88c')
    M.face([(-L, 11.2, -3), (-L, -11.2, -3), (-L, -13, 11), (-L, 13, 11)], HVT_D)
    for k in range(7):
        a, b = -90 + 2.5 * k, 54 - 5 * k; z = 11 + 3 * k; y = 12.6 - .25 * k; bx(M, a, b, -y, y, z, z + 2.7, HVT); bx(M, a - .5, b + .8, -y - .5, y + .5, z + 2.7, z + 3, '#dfe4e6'); m = int((b - a) / (4, 8, 20)[lod])
        for j in range(m): x = a + 1 + j * (4, 8, 20)[lod]; (j * 7 + k * 3) % 5 < 3 and [glow(x, x + (2.4, 4.8, 12)[lod], *sorted((s * (y + .5 if lod else y), s * ((y + .5 if lod else y) + .08))), z + .7, z + 2.1, LYS) for s in (1, -1)]
    q = [(-34, 32), (-14, 32), (-20, 46), (-36, 44)]; [M.face([(x, s * 4, z) for x, z in (q if s < 0 else q[::-1])], '#1f3f66') for s in (1, -1)]; [M.face([(a, -4, b), (a, 4, b), (c, 4, d), (c, -4, d)][::-1], '#1f3f66' if i % 2 else '#2a5286') for i, ((a, b), (c, d)) in enumerate(zip(q, q[1:] + q[:1]))]; bar(M, (20, 0, 31), (18, 0, 44), .5, HVT, 5); dome(M, 8, 0, 32, [(2.4, 0), (2.8, 1.6), (1.6, 3.4), (0, 4)], HVT, seg(lod, 10, 7, 5)); return M


def ferje(lod):
    """A double-ended car ferry, 60 m: white, a green band, its bridge across the middle."""
    M = K.Mesh(f'ferje-{lod}'); pts = [(-30, 3), (-24, 6), (24, 6), (30, 3), (30, -3), (24, -6), (-24, -6), (-30, -3)]
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]): M.face([(a, b, -1.5), (c, d, -1.5), (c, d, 1.2), (a, b, 1.2)][::-1], '#1f5a4a'); M.face([(a, b, 1.2), (c, d, 1.2), (c, d, 3.4), (a, b, 3.4)][::-1], HVT)
    M.face([(a, b, 2.2) for a, b in pts][::-1], '#6f7678'); [bx(M, -17, 17, *sorted((s * 3.6, s * 5.8)), 2.2, 6.6, HVT) for s in (-1, 1)]; bx(M, -16, 16, -5.8, 5.8, 6.6, 9.2, HVT); bx(M, -17, 17, -6.2, 6.2, 9.2, 9.4, HVT_D); bx(M, -5, 5, -6.6, 6.6, 9.4, 11.8, HVT); bx(M, -5.5, 5.5, -7, 7, 11.8, 12, HVT_D); bar(M, (0, 0, 12), (0, 0, 17), .15, HVT, 5); [glow(-15 + 3 * k, -13 + 3 * k, *sorted((s * 5.8, s * 5.86)), 7.3, 8.5, LYS) for k in range(10) for s in (1, -1)]; [glow(-4.6, 4.6, *sorted((s * 6.6, s * 6.66)), 10.2, 11.4, LYS) for s in (1, -1)]; return M


def hotell(lod):
    """The old fjord hotel: four floors of cream timber, two corner towers with spires, verandahs along the front."""
    M = K.Mesh(f'hotell-{lod}'); C, D = '#f0e3bf', '#c9b88c'; bx(M, -20, 20, -8, 6, -2, .6, GNE); bx(M, -20, 20, -8, 6, .6, 12.6, C); gable(M, -20, 20, -8, 6, 12.6, 5, .8, SKI, C, 'x')
    for s in (-1, 1): bx(M, s * 20 - 3.2, s * 20 + 3.2, 1.5, 8, -2, 14.6, C); cyl(M, s * 20, 4.75, 14.6, 22.5, 4.3, SKI, seg(lod, 8, 8, 4), .08); [win(M, s * 20 + o, 8, z, 1.1, 1.7, True) for o in (-1.4, 1.4) for z in (1.6, 4.6, 7.6, 10.8)]
    k = (11, 11, 6)[lod]
    for f in range(4): [win(M, -15.5 + 31 * i / (k - 1), 6, 1.4 + 3 * f, 1.2, 1.7, (i * 5 + f * 3) % 4 < 3) for i in range(k)]; f and (bx(M, -14, 14, 6, 8.2, .55 + 3 * f, .72 + 3 * f, D), bar(M, (-14, 8.1, 1.6 + 3 * f), (14, 8.1, 1.6 + 3 * f), .06, HVT, 4))
    [bx(M, x - .12, x + .12, 8, 8.24, .6, 9.7, HVT) for x in range(-14, 15, 4)]; gable(M, -4.5, 4.5, 2, 6.4, 12.6, 4.6, .4, SKI, C, 'y'); win(M, 0, 6.4, 13.3, 1.6, 1.8, True); return M


def atte(lod):
    """An eight-sided white church of 1842: a wide slate roof to a lantern and its spire."""
    M = K.Mesh(f'atte-{lod}'); a0 = math.pi / 8; P = lambda r, k, z: (math.cos(a0 + k * math.pi / 4) * r, math.sin(a0 + k * math.pi / 4) * r, z)
    for r0, z0, r1, z1, c in ((8.3, -1.5, 8.3, .5, GNE), (8, .5, 8, 6, HVT), (9, 5.7, 2.2, 11.5, SKI), (2, 11.3, 2, 14, HVT), (2.5, 13.9, .1, 19, SKI)): [M.face([P(r0, k, z0), P(r0, k + 1, z0), P(r1, k + 1, z1), P(r1, k, z1)], c) for k in range(8)]
    bar(M, (0, 0, 18.8), (0, 0, 20.6), .06, '#d9b24a', 4); bar(M, (-.4, 0, 20), (.4, 0, 20), .05, '#d9b24a', 4); bx(M, -1.8, 1.8, 7, 9.6, -1, 3.6, HVT); gable(M, -1.8, 1.8, 7, 9.8, 3.6, 1.6, .2, SKI, HVT, 'y'); door(M, 0, 9.6, 1.4, 2.5, '#4a5a66')
    for k in (0, 2, 3, 5, 7): t = a0 + (k + .5) * math.pi / 4; c, s = math.cos(t), math.sin(t); d = 8 * math.cos(math.pi / 8) + .05; f = lambda u, z, o, T: T.face([(c * (d + o) - s * a, s * (d + o) + c * a, b) for a, b in ((-u, 1.8), (u, 1.8), (u, z), (-u, z))], LYS if T is not M else HVT_D); f(1.0, 4.9, 0, M); G and f(.8, 4.7, .03, G)
    return M


def bom(lod): M = K.Mesh(f'bom-{lod}'); bx(M, -1.2, 1.2, -1, 1, 0, 2.6, TRE_D); gable(M, -1.2, 1.2, -1, 1, 2.6, .9, .4, TORV, TRE_D, 'x'); win(M, 0, 1, 1, 1.2, 1, True); cyl(M, 2.2, .6, 0, 1.2, .16, OKR, 8); bar(M, (2.2, .6, 1.1), (3.4, .6, 6.6), .08, HVT, 5); [bar(M, (2.35 + .24 * k, .6, 1.8 + 1.1 * k), (2.47 + .24 * k, .6, 2.35 + 1.1 * k), .095, ROD, 5) for k in range(5)]; bx(M, -3.2, -1.8, 0, .08, 1.2, 2.2, '#1f5f9a'); bx(M, -3.1, -1.9, .08, .1, 1.6, 1.8, HVT); [bx(M, x - .04, x + .04, 0, .08, 0, 1.2, IRON) for x in (-3, -2)]; return M


def skywalk(lod):
    """The platform at the top: a steel grid floor out over the edge (+y), glass walls, a wooden lip to lean on."""
    M = K.Mesh(f'skywalk-{lod}'); bx(M, -7, 7, -3, 9, .1, .35, '#8f989b'); [bx(M, x - .05, x + .05, -3, 9, .35, .37, SKI) for x in range(-6, 7, 1 if lod < 2 else 3)]
    for x0, x1, y0, y1 in ((-7, 7, 8.9, 9), (-7, -6.9, 0, 9), (6.9, 7, 0, 9)): bx(M, x0, x1, y0, y1, .35, 1.4, '#c2d9de')
    bx(M, -7.1, 7.1, 8.8, 9.15, 1.4, 1.5, TRE_L); [bx(M, *sorted((s * 6.85, s * 7.15)), 0, 9, 1.4, 1.5, TRE_L) for s in (-1, 1)]; [bar(M, (x, 7, .1), (x, 1, -7), .2, SKI, 5) for x in (-5.5, 0, 5.5)]; [bar(M, (x, 2, .1), (x, 1, -6), .16, SKI, 5) for x in (-5.5, 0, 5.5)]; return M


def hytte(lod):
    """A mountain lodge: tarred logs on a stone foot, a thick turf roof, white-framed windows, skis by the door."""
    M = K.Mesh(f'hytte-{lod}'); bx(M, -11, 11, -5, 5, -1.5, .9, GNE); bx(M, -10.8, 10.8, -4.8, 4.8, .9, 3.8, TRE_D); gable(M, -10.8, 10.8, -4.8, 4.8, 3.8, 3.4, .8, TORV, TRE_D, 'x'); bx(M, -5.5, -4.1, -.8, .6, 5, 9, GNE_D); [win(M, x, 4.8, 1.7, 1.2, 1.3, True) for x in (-9, -6.6, -4.2, 4.2, 6.6, 9)]; bx(M, -2.6, 2.6, 4.8, 6.6, -1, .9, GNE); gable(M, -2.2, 2.2, 3.6, 6.6, 3.4, 1.7, .3, TORV, TRE_D, 'y'); [log(M, x, 6.4, 6.6, 1.1, .12, TRE, 5) for x in (-2, 2)]; [bx(M, x - .1, x + .1, 6.3, 6.5, .9, 3.4, TRE) for x in (-2, 2)]; bx(M, -.55, .55, 4.86, 4.92, .9, 3.1, ROD_D)
    if lod < 2: R = random.Random(5); [cyl(M, R.uniform(-10, 10), (o := R.uniform(-4, 4)), 3.8 + 3.4 * (1 - abs(o) / 5.6) + .1, 3.8 + 3.4 * (1 - abs(o) / 5.6) + .55, .12, R.choice(('#8aa458', '#7a9448', '#c9bc6a')), 4, .02) for _ in range(40)]; [bar(M, (x, 6.7, .9), (x + .1, 6.5, 3), .035, c, 3) for x, c in ((1.2, ROD), (1.35, ROD), (1.7, OKR))]
    return M


def snokant(lod):
    """A ploughed snow wall, 6 m along x, 2.6 m high: a sheer cut face with its winter's layers, a rounded top."""
    M = K.Mesh(f'snokant-{lod}'); n = (8, 5, 3)[lod]; R = random.Random(4); H = [2.5 + R.uniform(-.3, .3) for _ in range(n + 1)]; H[-1] = H[0]
    for k in range(n):
        x0, x1 = -3.05 + 6.1 * k / n, -3.05 + 6.1 * (k + 1) / n; h0, h1 = H[k], H[k + 1]; Z = (-.4, .7, 1.1, 1.7, 1)
        for i, c in enumerate((SNO_B, '#c6d6e2', SNO, '#d3e0ea')): a0, a1 = (Z[i], Z[i]) , ((h0, h1) if i == 3 else (Z[i + 1], Z[i + 1])); M.face([(x1, .0 + .03 * i, a0[1]), (x0, .0 + .03 * i, a0[0]), (x0, .03 * (i + 1), a1[0]), (x1, .03 * (i + 1), a1[1])][::-1] if 0 else [(x0, 0, a0[0]), (x1, 0, a0[1]), (x1, 0, a1[1]), (x0, 0, a1[0])][::-1], c)
        for y0, y1, d0, d1 in ((0, -1.4, 0, .1), (-1.4, -5, .1, -1.7)): M.face([(x0, y0, h0 + d0), (x1, y0, h1 + d0), (x1, y1, h1 + d1), (x0, y1, h0 + d1)][::-1], SNO)
    return M


# ---------------------------------------------------------------- Lofoten
def rorbu(lod, wall=ROD, trim=HVT, snow=True, x=0, M=None):
    """A fisherman's cabin on stilts: weatherboard, white corners, snow on the roof, its windows lit."""
    M = M or K.Mesh(f'rorbu-{lod}'); bx(M, x - 3, x + 3, -4, 3, 1, 3.7, wall); gable(M, x - 3, x + 3, -4, 3, 3.7, 2.3, .35, SNO if snow else SKI, wall, 'y'); bx(M, x - 3.4, x + 3.4, 3, 5.2, .85, 1, TRE_L); [cyl(M, x + a, b, -3.5, .95, .13, TRE_D, seg(lod, 6, 5, 4)) for a in (-2.8, 0, 2.8) for b in (-3.6, -.4, 2.8, 5)]
    for a in (-1.8, 1.8): win(M, x + a, 3, 1.9, 1, 1.1, True, frame=trim)
    bx(M, x - .5, x + .5, 3.04, 3.1, 1, 3.1, trim); bx(M, x - .4, x + .4, 3.1, 3.13, 1, 3, ROD_D if wall != ROD else '#2f4a5c'); win(M, x, 3, 4.2, .8, .8, True, frame=trim); [bx(M, x + a - .07, x + a + .07, 2.96, 3.06, 1, 3.7, trim) for a in (-2.97, 2.97)]; bx(M, x + .9, x + 1.5, -1.5, -.9, 5, 6.9, '#8f5a48'); snow and bx(M, x + .85, x + 1.55, -1.55, -.85, 6.9, 7.05, SNO); lod < 2 and [bar(M, (x - 3.3, 5.1, z), (x + 3.3, 5.1, z), .04, trim, 4) for z in (1.5, 1.95)]
    if lod < 1: boards(M, x - 2.9, x + 2.85, 3, 1.05, 3.7, ROD_D if wall == ROD else OKR_D, 20)
    return M
def rorbub(lod): M = rorbu(lod, OKR); M.name = f'rorbub-{lod}'; return M
def rorburad(lod):
    M = K.Mesh(f'rorburad-{lod}')
    for i, c in enumerate((ROD, ROD, OKR, ROD, ROD)): rorbu(max(lod, 1), c, HVT, True, -15.6 + 7.8 * i, M)
    bx(M, -19.6, 19.6, 5.2, 7.4, .8, .95, TRE_L); [cyl(M, x, 7, -3.5, .9, .13, TRE_D, seg(lod, 6, 5, 4)) for x in range(-18, 19, 4)]; return M


def hjell(lod):
    """Racks for stockfish: pole trestles 12 m long under rows of split cod hung by the tail."""
    M = K.Mesh(f'hjell-{lod}')
    for x in (-6, -2, 2, 6): [bar(M, (x, s * 2.6, -.3), (x, 0, 5.2), .07, '#8d8676', 4) for s in (-1, 1)]; bar(M, (x, -1.9, 1.9), (x, 1.9, 1.9), .06, '#8d8676', 4); bar(M, (x, -1.1, 3.4), (x, 1.1, 3.4), .06, '#8d8676', 4)
    R = random.Random(3); n = (34, 18, 8)[lod]
    for y, z in ((-1.7, 2), (-.6, 2), (.6, 2), (1.7, 2), (-.9, 3.5), (0, 3.5), (.9, 3.5), (0, 5.1)):
        bar(M, (-6.3, y, z), (6.3, y, z), .05, '#9a9484', 4)
        for k in range(n): x = -6 + 12 * (k + .5) / n; l = R.uniform(.6, .85); c = R.choice(('#cfc4a4', '#bdb08c', '#d9d0b4', '#a89a78')); w = 6 / n * .62; a, b = (x - w * .3, y, z - .02), (x + w * .3, y, z - .02); q = [a, b, (x + w, y, z - l * .7), (x, y, z - l), (x - w, y, z - l * .7)]; M.face(q, c); M.face(q[::-1], c)
    return M


def sjark(lod, c='#2f6f86'): M = K.Mesh(f'sjark-{lod}'); ES.hull(M, 0, 0, -.2, 9, 3.1, 1.5, TRE_L, c, n=seg(lod, 9, 7, 5)); bx(M, -1, 1, .2, 2.6, 1.1, 3.3, HVT); bx(M, -1.1, 1.1, .1, 2.8, 3.3, 3.45, SNO); glow(-.8, .8, 2.6, 2.63, 2.2, 3, LYS); [glow(*sorted((s * 1, s * 1.03)), .6, 2.2, 2.2, 3, LYS) for s in (1, -1)]; bar(M, (0, 1, 3.4), (0, 1, 6.4), .06, HVT, 5); glow(-.1, .1, .9, 1.1, 6.3, 6.5, '#fff1c4'); bar(M, (0, -3, 1), (0, -3, 3.4), .05, OKR, 4); return M
def sjarkb(lod): M = sjark(lod, HVT); M.name = f'sjarkb-{lod}'; return M


def brygge(lod):
    """A quay warehouse: three floors of red board over the water, a hoist beam, the fish hall's lit doors."""
    M = K.Mesh(f'brygge-{lod}'); bx(M, -9, 9, -7, 5, 1, 8.5, ROD); gable(M, -9, 9, -7, 5, 8.5, 4, .4, SNO, ROD, 'x'); bx(M, -11, 11, 5, 8.5, .7, 1, TRE_L); [cyl(M, x, y, -4, .8, .18, TRE_D, seg(lod, 7, 5, 4)) for x in (-10, -5, 0, 5, 10) for y in (-6, 0, 4.6, 8)]; [win(M, x, 5, z, 1.1, 1.3, (x + z) % 3 < 2) for x in (-7, -3.6, 3.6, 7) for z in (2, 5.4)]; bx(M, -1.6, 1.6, 5, 5.06, 1, 4, HVT); glow(-1.4, 1.4, 5.06, 5.09, 1.1, 3.8, LYS); gable(M, -2, 2, 2, 5.4, 8.5, 3, .25, SNO, ROD, 'y'); bar(M, (0, 5, 9.6), (0, 7.2, 9.6), .12, TRE, 5); bar(M, (0, 7, 9.6), (0, 7, 5), .02, DARK, 3)
    [bx(M, x - .07, x + .07, 4.98, 5.08, 1, 8.5, HVT) for x in (-8.95, 8.95)]; lod < 1 and boards(M, -8.8, 8.75, 5, 1.05, 8.5, ROD_D, 44); return M


def snomann(lod): M = K.Mesh(f'snomann-{lod}'); n = seg(lod, 10, 7, 5); S = lambda z, r: dome(M, 0, 0, z, [(r * .5, 0), (r * .95, r * .55), (r, r), (r * .7, r * 1.65), (0, r * 1.95)], SNO, n); S(-.1, .62); S(.9, .45); S(1.62, .32); bar(M, (0, .28, 1.95), (0, .62, 1.92), .045, '#e07a2a', 5); [bx(M, x - .03, x + .03, .28, .33, 2.02, 2.08, DARK) for x in (-.1, .1)]; cyl(M, 0, 0, 1.6, 1.72, .36, ROD, n, .34); cyl(M, 0, 0, 2.14, 2.42, .24, '#1f3f66', n, .12); dome(M, 0, 0, 2.4, [(.08, 0), (.1, .08), (0, .18)], HVT, 5); [bar(M, (s * .4, 0, 1.35), (s * 1.05, .1, 1.75), .025, TRE_D, 4) for s in (-1, 1)]; return M
def spark(lod):
    M = K.Mesh(f'spark-{lod}')
    for x, c in ((-.8, ROD), (.3, '#2f5f8a'), (1.4, TRE_L)): [bar(M, (x + s * .2, -1, .06), (x + s * .2, .9, .06), .02, IRON, 4) for s in (-1, 1)]; [bar(M, (x + s * .2, .9, .06), (x + s * .2, 1.1, .3), .02, IRON, 4) for s in (-1, 1)]; [bar(M, (x + s * .2, 0, .06), (x + s * .2, -.1, 1), .025, c, 4) for s in (-1, 1)]; bar(M, (x - .3, -.1, 1), (x + .3, -.1, 1), .025, c, 4); bx(M, x - .2, x + .2, .05, .5, .45, .5, c); bar(M, (x, .45, .46), (x, .5, .08), .03, c, 4)
    return M


def lykt(lod): M = K.Mesh(f'lykt-{lod}'); n = seg(lod, 8, 6, 4); cyl(M, 0, 0, 0, 4.4, .07, '#2c3438', n, .05); bar(M, (0, 0, 4.3), (0, .9, 4.5), .04, '#2c3438', 4); cyl(M, 0, .9, 4.32, 4.5, .26, '#2c3438', n, .08); glow(-.14, .14, .76, 1.04, 4.14, 4.32, LYS); bx(M, -.13, .13, -.13, .13, 4.4, 4.47, SNO); return M


def baal(lod):
    """A bonfire on the snow: logs and flame, six people round it on reindeer-brown skins."""
    M = K.Mesh(f'baal-{lod}'); n = seg(lod, 7, 6, 4); [bar(M, (math.cos(a) * .9, math.sin(a) * .9, .05), (math.cos(a + .4) * .1, math.sin(a + .4) * .1, 1.1), .09, TRE_D, 5) for a in [math.tau * k / 7 for k in range(7)]]; T = G or M
    for x, y, r, h, c in ((0, 0, .5, 1.9, '#ff9a2e'), (.2, .1, .3, 1.4, '#ffd25a'), (-.25, .05, .28, 1.2, '#ff7a1e'), (.05, -.2, .24, 1.6, '#ffe08a')): cyl(T, x, y, .2, .2 + h, r, c, n, .02)
    ring(M, 1.2, 1.6, -.1, .2, seg(lod, 12, 9, 6), GNE_D)
    for k, c in enumerate((ROD, '#2f5f8a', OKR, '#4a6a48', '#8a3f5a', '#3f4a52')): a = math.tau * (k + .5) / 6; x, y = math.cos(a) * 3, math.sin(a) * 3; bx(M, x - .4, x + .4, y - .4, y + .4, 0, .4, '#8a6a4a'); cyl(M, x, y, .4, 1.1, .28, c, n, .2); cyl(M, x, y, 1.12, 1.38, .13, '#e0b392', n); cyl(M, x, y, 1.3, 1.5, .15, (HVT, ROD, '#1f3f66')[k % 3], n, .08); d = .62; bar(M, (x * (1 - .05), y * (1 - .05), .5), (x * (1 - d * .33), y * (1 - d * .33), .35), .14, '#2f3840', 5)
    return M


ALL = [bil, bilb, bobil, flagg, postkasse, benk, vaffel, hus, husb, husc, naust, sau]
KITS = {'atlanter': ALL + [stabbur, skigard, kyrkje, fyr, holme, holmeb, brenning, skoyte, skoyteb, gangbru],
        'troll': ALL + [stabbur, skigard, kyrkje, troll, senter, plattform, varde, skilt, tog, tind],
        'geiranger': ALL + [stabbur, skigard, cruise, ferje, hotell, atte, bom, skywalk, hytte, varde, snokant, tind, skoyteb],
        'lofoten': ALL + [kyrkje, rorbu, rorbub, rorburad, hjell, sjark, sjarkb, brygge, snomann, spark, lykt, baal, skoyte, holmeb]}


def main():
    global G
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f in fns:
            lods = []
            for l in range(3):
                G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = G
            assets[f'no_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'no_{f.__name__}-glow'] = ([g.obj()],)
        G = None
        K.export_lods(f'models/norge/{kit}.json', assets, scale=50, note=f'The Norway row ({kit}) — tools/blender/norge/norge.py')


if __name__ == '__main__': main()

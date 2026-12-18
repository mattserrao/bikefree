"""The Norway row's Blender kits (models/norge/atlanter.json, troll.json, geiranger.json, lofoten.json: a route loads only its own).
[norway, 17 Dec 2026]

Built on the New Zealand, Greece and Spain kits' helpers (kitlib: Z up, metres, real scale, vertex colours, three explicit LODs) and placed
by tools/norway_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y. Lit parts: `<name>-glow`.

  Everywhere   no_bil, no_bilb, no_bobil (parked), no_flagg (the flag), no_postkasse (mailboxes), no_benk, no_vaffel (a waffle stall), no_hus, no_husb (wooden
               houses), no_stabbur (a storehouse on pillars), no_naust (a boathouse), no_skigard (6 m of slanting rail fence), no_sau (sheep), no_kyrkje
  Atlantic     no_fyr (a red-and-white lighthouse), no_brenning (a breaking wave), no_skoyte (a fishing boat rolling in the swell);
   (18 Dec)    no_laan, no_laanb (long farmhouses), no_fjos (the barn with its ramp), no_hustadkyrkje (with its churchyard), no_steingard (6 m of field wall), no_baller
               (silage bales), no_traktor, no_svarock (bare gneiss), no_skjerrock, no_skjerrockb (skerries in their surf; "rock" in a name keeps
               the building textures off it), no_sjohus (a quay warehouse), no_naustrad (three boathouses), no_robat, no_kolonne, no_kapitel (the marble column
               at Vevang), no_eldhus, no_svevesti (Eldhusoya's service house and floating path), no_fiskebru, no_fiskebrub (the anglers' walk), no_haholmen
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
    """A wave breaking on rock: a fan of spray 9 m high, flung up and over to leeward in ragged jets, drops torn off its top, white water round it."""
    M = K.Mesh(f'brenning-{lod}'); R = random.Random(6); n = (30, 16, 8)[lod]; w = (1, 1.35, 2)[lod]
    for k in range(n):
        u = (k + .5) / n * 2 - 1 + R.uniform(-.06, .06); h = 9.5 * (1 - .72 * u * u) * R.uniform(.55, 1.05); y = R.uniform(-1.3, 1.3); a, m, t = (u * 4.2, y, -.5), (u * 5.6, y + .5, h * .55), (u * 7.4 + R.uniform(-.7, .7), y + 1.2 + h * .12, h); r = R.uniform(.5, .95) * w; c = ('#f7fbfb', '#e6f0f2', '#fbfdfd', '#d9e7ea')[k % 4]
        for (p, r0), (q, r1) in (((a, r), (m, r * .62)), ((m, r * .62), (t, .02))): e = [[(p[0] + math.cos(g) * r0, p[1] + math.sin(g) * r0 * .7, p[2]), (q[0] + math.cos(g) * r1, q[1] + math.sin(g) * r1 * .7, q[2])] for g in (.4 + k, 2.5 + k, 4.6 + k)]; [M.face([e[i][0], e[(i + 1) % 3][0], e[(i + 1) % 3][1], e[i][1]], shade(c, (1, .97, .94)[i])) for i in range(3)]
        for _ in range((3, 1, 0)[lod]): x, v, z, d = t[0] + R.uniform(-1.3, 1.3), t[1] + R.uniform(-.6, 1.8), h * R.uniform(.7, 1.15), R.uniform(.08, .2); cyl(M, x, v, z, z + d * 1.6, d, '#f7fbfb', 3, 0); cyl(M, x, v, z - d, z, .001, '#e8f1f3', 3, d)
    surf(M, 2, 9, seg(lod, 16, 10, 6), 4, .05); return M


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


# ---------------------------------------------------------------- the Atlantic Road, deep polish [18 Dec 2026]: the coast's own farms and quays, bare gneiss, and what stands along the road's islands
PANE, PANE_L, GARD, BLEKT = '#33434e', '#8ea4ae', '#e9e4d6', '#8f8676'   # window glass below and above, a curtain, silvered timber


def shade(c, k): r = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return '#' + ''.join(f'{max(0, min(255, round(v * k))):02x}' for v in r)


def clad(M, x0, x1, y0, y1, z0, z1, col, lod, step=.42):
    """Walls in lying boards: strips, each a little lighter or darker than the last, with a shadow under every lap."""
    n = max(1, round((z1 - z0) / step)) if lod < 1 else 1
    for k in range(n): a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n; o = .02 * (k % 2); bx(M, x0 - o, x1 + o, y0 - o, y1 + o, a, b, shade(col, (1, .955, 1.02, .97)[k % 4]), skip=('t', 'b'))


NIGHT = False   # (lit windows are a draw call of their own for every kind of house: only for a route that is ridden at dusk)


def rute(M, x, Y, z, w, h, lod, s=1, axis='x', frame=HVT, lit=False, bars=2):
    """A window set proud of its wall (axis x: on the wall y = Y; axis y: on the wall x = Y): frame, dark glass that holds the sky in its upper half, curtains, bars."""
    def b(u0, u1, d0, d1, z0, z1, c): d = sorted((Y + s * d0, Y + s * d1)); bx(M, *((u0, u1, *d) if axis == 'x' else (*d, u0, u1)), z0, z1, c, skip=('b',))
    b(x - w / 2 - .13, x + w / 2 + .13, 0, .05, z - .13, z + h + .13, frame)
    if lit and G is not None and NIGHT: g = G; d = sorted((Y + s * .05, Y + s * .07)); bx(g, *((x - w / 2, x + w / 2, *d) if axis == 'x' else (*d, x - w / 2, x + w / 2)), z, z + h, LYS)
    else: b(x - w / 2, x + w / 2, .05, .07, z, z + h, PANE)
    if lod < 2: b(x - w / 2 + .06, x + w / 2 - .06, .07, .075, z + h * .55, z + h * .97, PANE_L)
    if lod < 1:
        for k in (-1, 1): b(x + k * w * .4 - w * .09, x + k * w * .4 + w * .09, .075, .08, z + .05, z + h - .05, GARD)
        b(x - w / 2, x + w / 2, .08, .11, z + h * .5 - .03, z + h * .5 + .03, frame); [b(x - w / 2 + w * k / bars - .03, x - w / 2 + w * k / bars + .03, .08, .11, z, z + h, frame) for k in range(1, bars)]; b(x - w / 2 - .2, x + w / 2 + .2, 0, .14, z - .2, z - .12, frame)


def pipe(M, x, y, z0, z1, w=.75, col='#9a5a48'): bx(M, x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z1, col); bx(M, x - w / 2 - .08, x + w / 2 + .08, y - w / 2 - .08, y + w / 2 + .08, z1 - .25, z1, shade(col, .8)); bx(M, x - .2, x + .2, y - .2, y + .2, z1, z1 + .3, '#7a4636')


def laan(lod, wall=HVT, roof='#4c5254', trim=HVT, dr='#3f5f52', L=16.5):
    """A Nordmøre farmhouse (a 'lån'): long and narrow, two low floors under a steep slate roof, a row of windows, a gabled porch, two chimneys, a stone foot."""
    M = K.Mesh(f'laan-{lod}'); X, Y, H = L / 2, 3.2, 4.9; bx(M, -X - .1, X + .1, -Y - .1, Y + .1, -1.6, .55, GNE); clad(M, -X, X, -Y, Y, .55, H, wall, lod); gable(M, -X, X, -Y, Y, H, 3.3, .45, roof, wall, 'x'); n = 6; xs = [-X + L * (k + .5) / n for k in range(n)]
    for i, x in enumerate(xs):
        for s in (1, -1):
            if not (s == 1 and i in (2, 3)): rute(M, x, s * Y, 1.35, 1.05, 1.35, lod if s > 0 else lod + 1, s, frame=trim, lit=(i * 3 + s) % 7 == 2)
            lod < 2 and rute(M, x, s * Y, 3.45, .95, 1.0, lod if s > 0 else lod + 1, s, frame=trim, lit=False)
    for s in (1, -1):
        rute(M, 0, s * X, 5.4, .9, 1.15, lod, s, 'y', trim); lod < 2 and [rute(M, y, s * X, z, .95, 1.2, lod, s, 'y', trim) for y in (-1.6, 1.6) for z in (1.4, 3.4)]
        for q in (1, -1): bx(M, s * X - .1, s * X + .1, q * Y - .1, q * Y + .1, .5, H, trim)
    for s in (1, -1): bar(M, (s * (X + .47), -Y - .4, H - .35), (s * (X + .47), 0, H + 3.4), .1, trim, 4); bar(M, (s * (X + .47), Y + .4, H - .35), (s * (X + .47), 0, H + 3.4), .1, trim, 4)
    bx(M, -1.7, 1.7, Y, Y + 2.2, -1.2, .5, GNE); clad(M, -1.5, 1.5, Y, Y + 1.9, .5, 3.1, wall, lod); gable(M, -1.5, 1.5, Y - .6, Y + 1.9, 3.1, 1.2, .3, roof, wall, 'y'); bx(M, -.55, .55, Y + 1.9, Y + 1.97, .55, 2.65, trim); bx(M, -.43, .43, Y + 1.97, Y + 2.0, .55, 2.5, dr); [rute(M, s * 1.05, Y + 1.9, 1.5, .45, .9, lod, 1, frame=trim, bars=1) for s in (1, -1)]
    for k in range(3): bx(M, -1.0, 1.0, Y + 2.2, Y + 2.2 + .35 * (3 - k), -1, .17 * k + .05, GNE_L)
    pipe(M, -L * .2, 0, H + 2.6, H + 4.4); pipe(M, L * .24, 0, H + 2.6, H + 4.4); return M
def laanb(lod): M = laan(lod, '#d8b04e', '#8a4a3a', HVT, '#6a3a2c', 13.5); M.name = f'laanb-{lod}'; return M


def fjos(lod):
    """The barn: red boards on a whitewashed byre wall, a long slate roof with two vents, the stone ramp up to its great doors, hay showing, a silo at the end."""
    M = K.Mesh(f'fjos-{lod}'); X, Y, H = 11, 5, 6.2; bx(M, -X, X, -Y, Y, -1.8, 2.4, '#e4e0d4'); clad(M, -X - .08, X + .08, -Y - .08, Y + .08, 2.4, H, ROD, lod, .5); gable(M, -X, X, -Y, Y, H, 4.4, .5, '#5b6266', ROD, 'x')
    for s in (1, -1): [rute(M, x, s * Y, .95, 1.1, .8, lod, s, bars=3) for x in ((-9, -6.6, -4.2, 4.4, 6.8, 9.2) if s == 1 else (-8, -4, 0, 4, 8))]; [bx(M, s * X - .14, s * X + .14, q * Y - .14, q * Y + .14, 2.4, H, HVT) for q in (1, -1)]; rute(M, 0, s * (X + .08), 7.4, 1.2, 1.2, lod, s, 'y')
    P = [(-2.6, 13, -1.2), (2.6, 13, -1.2), (2.6, 5, 2.5), (-2.6, 5, 2.5)]; M.face(P, '#8a8d6a')
    for s in (1, -1): q = [(s * 2.6, 13, -1.2), (s * 2.6, 13, -1.6), (s * 2.6, 5, -1.6), (s * 2.6, 5, 2.5)]; M.face(q if s < 0 else q[::-1], GNE); lod < 2 and [bx(M, s * 2.6 - .3, s * 2.6 + .3, 5.4 + 1.5 * k, 6.5 + 1.5 * k, 1.0 - .68 * k, 2.75 - .68 * k, (GNE_L, GNE)[k % 2]) for k in range(5)]
    bx(M, -2.3, 2.3, Y + .05, Y + .14, 2.5, 5.9, HVT); bx(M, -2.1, 2.1, Y + .14, Y + .17, 2.5, 5.7, '#2c2420'); bx(M, -1.9, 1.2, Y + .17, Y + .4, 2.5, 4.1, '#c2a85a'); bx(M, -4.3, -2.2, Y + .16, Y + .24, 2.5, 5.75, ROD_D); lod < 2 and [bar(M, (-4.2, Y + .28, a), (-2.3, Y + .28, b), .07, HVT, 4) for a, b in ((2.6, 5.6), (5.6, 2.6))]
    for x in (-5, 5): bx(M, x - .7, x + .7, -.7, .7, H + 3.8, H + 5.2, ROD); gable(M, x - .7, x + .7, -.7, .7, H + 5.2, .6, .2, '#5b6266', ROD, 'x')
    n = seg(lod, 12, 8, 6); cyl(M, X + 2.4, -2, -1.5, 9.4, 1.9, '#b9bdb6', n); dome(M, X + 2.4, -2, 9.4, [(1.95, 0), (1.4, .7), (0, 1.1)], '#7f8a8c', n); lod < 2 and [ring(M, 1.88, 1.96, z, z + .12, n, '#8d9391', cx=X + 2.4, cy=-2) for z in (1, 3, 5, 7)]; return M


def hustadkyrkje(lod):
    """Hustad church (1874): a white timber long church, tall paired windows, the tower at its west end with a louvred belfry, four little gables and a thin copper-green spire."""
    M = K.Mesh(f'hustadkyrkje-{lod}'); gr = '#6f9486'; bx(M, -5, 5, -15, 5, -1.8, .7, GNE); clad(M, -4.8, 4.8, -14.8, 5, .7, 6.4, HVT, lod, .45); gable(M, -4.8, 4.8, -14.8, 5, 6.4, 5.2, .5, '#565c60', HVT, 'y'); bx(M, -3.2, 3.2, -18.8, -14.8, -1.8, .7, GNE); clad(M, -3, 3, -18.6, -14.8, .7, 5.2, HVT, lod, .45); gable(M, -3, 3, -18.6, -14.6, 5.2, 3.4, .4, '#565c60', HVT, 'y')
    def lancet(x, Yy, z, w, h, s, axis):
        rute(M, x, Yy, z, w, h, lod, s, axis, HVT_D, bars=2); d = sorted((Yy, Yy + s * .05)); T = [(x - w / 2 - .13, z + h + .13), (x + w / 2 + .13, z + h + .13), (x, z + h + .95)]; q = [((a, Yy + s * .05, b) if axis == 'x' else (Yy + s * .05, a, b)) for a, b in T]; flip = (axis == 'x') == (s > 0); M.face(q[::-1] if flip else q, HVT_D)
        T = [(x - w / 2, z + h + .13), (x + w / 2, z + h + .13), (x, z + h + .75)]; q = [((a, Yy + s * .07, b) if axis == 'x' else (Yy + s * .07, a, b)) for a, b in T]; M.face(q[::-1] if flip else q, PANE)
    for s in (1, -1): [lancet(y, s * 4.82, 2.0, 1.15, 2.5, s, 'y') for y in (-12.6, -9.2, -5.8, -2.4, 1.0)]; [bx(M, s * 4.8 - .13, s * 4.8 + .13, y - .13, y + .13, .7, 6.4, HVT_D) for y in (-14.8, 5)]
    bx(M, -2.7, 2.7, 5, 10.2, -1.8, .7, GNE); clad(M, -2.5, 2.5, 5, 10, .7, 12.6, HVT, lod, .45); bx(M, -2.75, 2.75, 4.75, 10.25, 8.8, 9.05, HVT_D); bx(M, -2.75, 2.75, 4.75, 10.25, 12.6, 12.9, HVT_D)
    for s in (1, -1): [bx(M, s * 2.5 - .13, s * 2.5 + .13, y - .13, y + .13, .7, 12.6, HVT_D) for y in (5.1, 10)]
    for k in range(5 if lod < 2 else 0): bx(M, -.8, .8, 10, 10.1, 9.7 + .46 * k, 9.98 + .46 * k, BLEKT); [bx(M, *sorted((s * 2.5, s * 2.62)), 6.7, 8.3, 9.7 + .46 * k, 9.98 + .46 * k, BLEKT) for s in (1, -1)]
    lancet(0, 10.02, 5.2, 1.0, 1.9, 1, 'x'); bx(M, -1.35, 1.35, 10, 10.12, .6, 3.9, HVT_D); bx(M, -1.1, 1.1, 10.12, 10.17, .7, 3.6, '#4d6a5e'); bx(M, -.03, .03, 10.17, 10.2, .7, 3.6, DARK); bx(M, -1.9, 1.9, 10, 12.2, -1.8, .6, GNE_L); bx(M, -1.6, 1.6, 12.2, 12.7, -1.8, .3, GNE_L)
    for a in range(4): c, d = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2); f = lambda u, v, z: (u * c - v * d, 7.5 + u * d + v * c, z); M.face([f(-2.1, -2.62, 12.9), f(2.1, -2.62, 12.9), f(0, -2.62, 15.2)], HVT); [M.face(q, gr) for q in ([f(2.3, -2.75, 12.85), f(0, -.3, 15.5), f(0, -2.75, 15.5)], [f(-2.3, -2.75, 12.85), f(0, -2.75, 15.5), f(0, -.3, 15.5)])]
    P = [(math.cos(math.pi / 4 + k * math.pi / 2) * 2.9, 7.5 + math.sin(math.pi / 4 + k * math.pi / 2) * 2.9, 13.1) for k in range(4)]; R = [(math.cos(k * math.pi / 4) * 1.35, 7.5 + math.sin(k * math.pi / 4) * 1.35, 16.2) for k in range(8)]
    for k in range(4): a = 2 * k + 1; M.face([P[k], R[(a + 1) % 8], R[a]], gr); M.face([P[k], R[a], R[(a - 1) % 8]], shade(gr, .92)); M.face([P[k], P[(k + 1) % 4], R[(a + 1) % 8]], shade(gr, 1.06))
    for k in range(8): M.face([R[k], R[(k + 1) % 8], (0, 7.5, 24.5)], shade(gr, (1, .9)[k % 2]))
    dome(M, 0, 7.5, 24.2, [(.12, 0), (.24, .2), (0, .5)], '#d9b24a', 6); bar(M, (0, 7.5, 24.5), (0, 7.5, 26.3), .06, '#d9b24a', 4); bar(M, (-.5, 7.5, 25.6), (.5, 7.5, 25.6), .06, '#d9b24a', 4); Y = gravlund(lod)
    for dx, dy in ((-9.5, 8), (9.5, 8), (10, -3)): [M.face([(Y.v[i][0] + dx, Y.v[i][1] + dy, Y.v[i][2]) for i in f], c) for f, c in zip(Y.f, Y.c)]
    return M


def gravlund(lod):
    """A corner of the churchyard: three rows of old headstones, one iron cross, flowers."""
    M = K.Mesh(f'gravlund-{lod}'); R = random.Random(5); lod = max(1, lod)
    for k in range(15):
        x, y = (k % 5) * 2.1 - 4.2 + R.uniform(-.25, .25), (k // 5) * 2.6 - 2.6; w, h, c = R.uniform(.32, .45), R.uniform(.7, 1.25), (GNE, GNE_D, GNE_L, '#55595c')[R.randrange(4)]
        if k == 7: bx(M, x - .05, x + .05, y - .05, y + .05, -.6, 1.6, DARK); bx(M, x - .45, x + .45, y - .05, y + .05, 1.05, 1.15, DARK); continue
        bx(M, x - w, x + w, y - .1, y + .1, -.6, h, c); M.face([(x - w, y + .1, h), (x + w, y + .1, h), (x, y + .1, h + .28)][::-1], c); M.face([(x - w, y - .1, h), (x + w, y - .1, h), (x, y - .1, h + .28)], c); M.face([(x + w, y - .1, h), (x + w, y + .1, h), (x, y + .1, h + .28), (x, y - .1, h + .28)], GNE_L); M.face([(x - w, y + .1, h), (x - w, y - .1, h), (x, y - .1, h + .28), (x, y + .1, h + .28)], GNE_L)
        lod < 2 and [dome(M, x + o, y + .42, -.05, [(.2, 0), (0, .35)], c, 4) for o, c in ((-.2, ('#c8406a', '#e8c23a', '#f2efe6')[k % 3]), (.18, '#5f8a42'))]
    return M


def steingard(lod, n=6.4):
    """6 m of dry-stone field wall, grey and lichened, uneven along its top."""
    M = K.Mesh(f'steingard-{lod}'); R = random.Random(17); x = -3.2
    if lod == 2: bx(M, -3.2, 3.2, -.4, .4, -.5, .95, GNE); return M
    for r, (z0, z1, t) in enumerate(((-.5, .42, .52), (.36, .78, .42), (.72, 1.08, .33))[:3 if lod < 1 else 2]):
        x = -3.2 - R.uniform(0, .3)
        while x < 3.1:
            w = R.uniform(.55, 1.05) * (1 if lod < 1 else 1.6); j = [R.uniform(-.07, .07) for _ in range(8)]; a, b = x + .02, min(3.3, x + w); c = (GNE, GNE_L, '#94958c', GNE_D, '#a8a48e')[R.randrange(5)]; zt = z1 + (.18 if lod else 0)
            B = [(a, -t + j[0], z0), (b, -t + j[1], z0), (b, t + j[2], z0), (a, t + j[3], z0)]; T = [(a + .09, -t + .1 + j[3], zt + j[4]), (b - .09, -t + .1 + j[2], zt + j[5]), (b - .09, t - .1 + j[1], zt + j[6]), (a + .09, t - .1 + j[0], zt + j[7])]
            for k in range(4): M.face([B[k], B[(k + 1) % 4], T[(k + 1) % 4], T[k]], shade(c, (.94, 1, 1.05, .9)[k]))
            M.face(T, ('#b3b09a', '#a9ab9c', '#b9a95e')[R.randrange(3)] if r else c); x += w
    return M


def baller(lod):
    """Silage in the field: seven round bales in white wrap, one in pink, two stacked on top."""
    M = K.Mesh(f'baller-{lod}'); n = seg(lod, 14, 10, 7)
    for k, (x, y, z, c) in enumerate(((-3.3, 0, 0, '#eef0ec'), (-1.95, .1, 0, '#e6e9e6'), (-.6, -.05, 0, '#f2f3ef'), (.75, .1, 0, '#e8a8b8'), (2.1, 0, 0, '#eceeea'), (-1.3, .05, 1.12, '#f2f3ef'), (.1, 0, 1.12, '#e9ebe8'), (4.6, 1.5, 0, '#eef0ec'))):
        p = [(x + math.cos(math.tau * i / n) * .68, z + .62 + math.sin(math.tau * i / n) * .68) for i in range(n)]
        for (a, b), (d, e) in zip(p, p[1:] + p[:1]): M.face([(a, y - .6, b), (d, y - .6, e), (d, y + .6, e), (a, y + .6, b)][::-1], shade(c, .78 + .22 * max(0, min(1, (b - z) / 1.2))))
        for s in (1, -1): q = [(x + (a - x) * .8, y + s * .7, z + .62 + (b - z - .62) * .8) for a, b in p]; M.face(q[::-1] if s > 0 else q, shade(c, .95)); [M.face(f if s < 0 else f[::-1], shade(c, .86)) for f in [[(p[i][0], y + s * .6, p[i][1]), (p[(i + 1) % n][0], y + s * .6, p[(i + 1) % n][1]), q[(i + 1) % n], q[i]] for i in range(n)]]
    return M


def traktor(lod):
    """An old red tractor on its own wheels, a bale on the fork."""
    M = K.Mesh(f'traktor-{lod}'); n = seg(lod, 16, 10, 7); C = '#b03a2c'
    def wheel(x, y, r, w): [cyl_x(M, x, y, r, r * a, w * b, c, n) for a, b, c in ((1, 1, '#26282a'), (.6, 1.06, '#d8c39a'), (.2, 1.14, DARK))]
    [wheel(s * .95, -.9, .82, .42) for s in (1, -1)]; [wheel(s * .85, 1.35, .48, .28) for s in (1, -1)]
    bx(M, -.36, .36, .1, 2.0, .7, 1.45, C); bx(M, -.3, .3, 2.0, 2.06, .75, 1.4, DARK); bx(M, -.3, .3, -1.2, .2, .6, 1.0, '#3a3d3f'); [bx(M, s * .72, s * 1.2, -1.75, -.1, 1.55, 1.63, C) for s in (1, -1)]
    [bar(M, (sx * .62, y, 1.0), (sx * .55, y + .05, 2.55), .04, C, 4) for sx in (1, -1) for y in (-1.5, .1)]; bx(M, -.7, .7, -1.65, .3, 2.5, 2.62, HVT); bx(M, -.52, .52, .08, .11, 1.5, 2.45, PANE_L); bx(M, -.25, .25, -1.1, -.6, 1.25, 1.35, DARK); bar(M, (.25, 1.2, 1.4), (.25, 1.2, 2.3), .04, DARK, 5)
    [bar(M, (s * .45, .6, .9), (s * .45, 2.7, .5), .06, '#3a3d3f', 4) for s in (1, -1)]; p = [(math.cos(math.tau * i / n) * .66, math.sin(math.tau * i / n) * .66) for i in range(n)]
    for (a, b), (d, e) in zip(p, p[1:] + p[:1]): M.face([(-.6, 3.3 + a, 1.0 + b), (-.6, 3.3 + d, 1.0 + e), (.6, 3.3 + d, 1.0 + e), (.6, 3.3 + a, 1.0 + b)][::-1], '#eef0ec')
    [M.face([(s * .6, 3.3 + a, 1 + b) for a, b in (p if s > 0 else p[::-1])], '#dfe2de') for s in (1, -1)]; return M
def cyl_x(M, x, y, z, r, w, c, n):
    p = [(math.cos(math.tau * i / n) * r, math.sin(math.tau * i / n) * r) for i in range(n)]
    for (a, b), (d, e) in zip(p, p[1:] + p[:1]): M.face([(x - w / 2, y + a, z + b), (x - w / 2, y + d, z + e), (x + w / 2, y + d, z + e), (x + w / 2, y + a, z + b)][::-1], c)
    [M.face([(x + s * w / 2, y + a, z + b) for a, b in (p if s > 0 else p[::-1])], c) for s in (1, -1)]


def hump(M, cx, cy, rx, ry, h, n, rings, sd, yaw=0, base=-1.2, turf=0, tide=None):
    """One back of ice-worn gneiss: a long slope up from its weather end, a broken step at the lee end, ledges along it. One grey that lightens upward, turf at its
    foot and in its hollows (turf: how much), weed-black below `tide`. Triangles of uneven size, so that no net of squares shows."""
    R = random.Random(sd); c, s = math.cos(yaw), math.sin(yaw); w = [R.uniform(0, 6.28) for _ in range(6)]; J = [1 + .13 * math.sin(2 * math.tau * k / n + w[0]) + .09 * math.sin(3 * math.tau * k / n + w[1]) + R.uniform(-.07, .07) for k in range(n)]
    def height(u, v): r = min(1, math.hypot(u, v)); lee = max(0, u - .25) / .75; z = (1 - r ** 2.6) * (.72 + .28 * u) * (1 - .25 * lee); led = .13 * math.sin(v * 9 + u * 2 + w[2]) + .08 * math.sin(v * 17 - u * 3 + w[3]) + .07 * math.sin(u * 8 + w[4]); return h * max(0, z + led * (1 - r ** 4))
    V = []
    for i in range(rings):
        r = (1 - i / rings) ** .8; m = n if i < 2 else max(5, round(n * (1 - .62 * i / rings))); row = []
        for k in range(m):
            a = math.tau * (k + (.5 if i % 2 else 0) + (R.uniform(-.26, .26) if i else 0)) / m; q = r * (1 + (R.uniform(-.07, .07) if i else 0)); g = J[int(a / math.tau * n) % n]; u, v = math.cos(a) * q, math.sin(a) * q; row.append((a, u * g, v * g, height(u, v) if i else base))
        V.append(sorted(row))
    V.append([(0, .06, 0, height(.06, 0))]); pt = lambda p: (cx + p[1] * rx * c - p[2] * ry * s, cy + p[1] * rx * s + p[2] * ry * c, p[3])
    def tri(A, B, C, i):
        q = [pt(A), pt(B), pt(C)]; u, v = [q[1][j] - q[0][j] for j in range(3)], [q[2][j] - q[0][j] for j in range(3)]; N = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); L = math.sqrt(sum(x * x for x in N)) or 1; up = N[2] / L; z = sum(p[2] for p in q) / 3
        if tide is not None and z < tide: col = '#363b37'
        elif up > .8 and z < h * .5 and turf and R.random() < turf * 3: col = ('#6f7448', '#777a4e')[i % 2]
        else: t = min(1, max(0, .5 * up + .5 * z / h)); col = shade('#a3a196', .74 + .3 * t + R.uniform(-.025, .025))
        M.face(q, col)
    for i in range(rings):
        A, B = V[i], V[i + 1]; na, nb = len(A), len(B)
        if nb == 1: [tri(A[k], A[(k + 1) % na], B[0], i) for k in range(na)]; continue
        x, y = 0, min(range(nb), key=lambda j: abs((B[j][0] - A[0][0] + math.pi) % math.tau - math.pi)); X = Y = 0; y0 = y   # (two rings of different counts, zipped by angle)
        at = lambda S, k, m: S[k % m][0] + math.tau * (k // m)
        while X < na or Y < nb:
            if Y >= nb or X < na and at(A, X + 1, na) <= at(B, y0 + Y + 1, nb) - (math.tau if B[y0][0] - A[0][0] > math.pi else 0): tri(A[X % na], A[(X + 1) % na], B[(y0 + Y) % nb], i); X += 1
            else: tri(A[X % na], B[(y0 + Y + 1) % nb], B[(y0 + Y) % nb], i); Y += 1
def svarock(lod): M = K.Mesh(f'svarock-{lod}'); n, r = ((15, 5), (10, 4), (7, 3))[lod]; hump(M, 0, 0, 5.6, 2.9, 1.7, n, r, 3, .1, turf=.16); hump(M, 4.2, 1.4, 3.1, 2.0, 1.05, max(6, n - 4), r - 1, 8, -.3, turf=.2); lod < 2 and hump(M, -4.6, -1.5, 2.4, 1.5, .8, 8, 3, 12, .5, turf=.1); return M


def skjerrock(lod):
    """A skerry: three long backs of bare gneiss with a turf saddle between them, weed at the waterline, white water breaking round the seaward end."""
    M = K.Mesh(f'skjerrock-{lod}'); n, r = ((20, 6), (13, 4), (8, 3))[lod]; hump(M, 0, 0, 17, 8, 4.4, n, r, 41, .12, -3, .14, .75); hump(M, 15, 5, 9, 5.5, 2.9, max(7, n - 5), max(3, r - 1), 43, -.2, -3, .05, .75); hump(M, -15, -4, 10, 5, 2.3, max(7, n - 5), max(3, r - 1), 47, .35, -3, .05, .75)
    skum(M, ((0, 0, 17, 8), (15, 5, 9, 5.5), (-15, -4, 10, 5)), seg(lod, 22, 14, 8), 5); return M
def skjerrockb(lod): M = K.Mesh(f'skjerrockb-{lod}'); n, r = ((14, 5), (10, 4), (7, 3))[lod]; hump(M, 0, 0, 7.5, 4, 2.1, n, r, 53, .2, -3, 0, .7); hump(M, 7.5, 2.5, 4, 2.6, 1.1, 8, 3, 57, -.3, -3, 0, .7); skum(M, ((0, 0, 7.5, 4), (7.5, 2.5, 4, 2.6)), seg(lod, 16, 11, 7), 9); return M
def skum(M, E, n, sd):
    """The white water: a ragged collar that follows the rock's outline, thin in the lee, wide to windward (−Y)."""
    R = random.Random(sd); cx = sum(e[0] for e in E) / len(E); cy = sum(e[1] for e in E) / len(E)
    def out(a):
        d = 0
        for t in range(1, 80):
            x, y = cx + math.cos(a) * t * .5, cy + math.sin(a) * t * .5
            if any(((x - e[0]) / e[2]) ** 2 + ((y - e[1]) / e[3]) ** 2 < 1.02 for e in E): d = t * .5
        return d
    D = [out(math.tau * k / n) for k in range(n)]; W = [(.8 + 2.6 * max(0, -math.sin(math.tau * k / n))) * R.uniform(.5, 1.4) for k in range(n)]; p = lambda k, o, z: (cx + math.cos(math.tau * k / n) * (D[k % n] + o), cy + math.sin(math.tau * k / n) * (D[k % n] + o), z)
    for k in range(n): j = k + 1; M.face([p(k, -1.4, .55), p(k, W[k], .13), p(j, W[j % n], .13), p(j, -1.4, .55)], ('#f4f8f8', '#e2eef0', '#f8fbfb')[k % 3])


def sjohus(lod, wall=ROD):
    """A quayside warehouse on piles: boarded, a hoist beam over the loading doors, its quay in front with barrels, crates and a lamp."""
    M = K.Mesh(f'sjohus-{lod}'); clad(M, -5, 5, -8, 4, .9, 6.6, wall, lod, .5); gable(M, -5, 5, -8, 4, 6.6, 4.2, .45, '#565c60', wall, 'y'); bx(M, -5.6, 5.6, -8.4, 7.6, .65, .9, BLEKT); [bx(M, x - .16, x + .16, y - .16, y + .16, -3.5, .7, TRE_D) for x in (-5.2, -1.8, 1.8, 5.2) for y in (-8, -3, 2, 7.3)]
    for z in (.95, 4.0): bx(M, -1.15, 1.15, 4, 4.07, z, z + 2.3, HVT); bx(M, -1.0, 1.0, 4.07, 4.1, z, z + 2.15, '#3f5f52'); lod < 2 and [bar(M, (-.95, 4.13, z + a), (.95, 4.13, z + b), .05, HVT, 4) for a, b in ((.1, 2.0), (2.0, .1))]
    [rute(M, x, 4.02, z, .95, 1.1, lod, 1, lit=(x < 0) == (z > 3)) for x in (-3.1, 3.1) for z in (1.9, 4.6)]; rute(M, 0, 4.02, 8.0, .9, 1.0, lod); [rute(M, y, s * 5.02, z, .95, 1.1, max(lod, 1), s, 'y') for s in (1, -1) for y in (-6, -2.5, 1) for z in (1.9, 4.6)] if lod < 2 else None
    bar(M, (0, 3.5, 9.9), (0, 6, 9.9), .12, TRE_D, 4); bar(M, (0, 5.8, 9.9), (0, 5.8, 7.4), .03, DARK, 3); [bx(M, s * 5 - .12, s * 5 + .12, 3.9, 4.12, .9, 6.6, HVT) for s in (1, -1)]
    for x, y, c in ((-4.4, 5.4, '#2f5f7a'), (-3.6, 6.2, OKR), (-4.5, 6.5, '#2f5f7a')): cyl(M, x, y, .9, 1.8, .34, c, seg(lod, 9, 7, 5), .34)
    for x, y, z, c in ((3.7, 5.2, 0, '#d8d4c4'), (4.5, 5.3, 0, '#c86a3a'), (4.0, 5.2, .5, '#4a7f9a'), (3.8, 6.4, 0, '#c86a3a')): bx(M, x - .4, x + .4, y - .3, y + .3, .9 + z, 1.38 + z, c)
    bar(M, (-5.4, 7.4, .9), (-5.4, 7.4, 4.4), .07, TRE, 5); bx(M, -5.52, -5.28, 7.28, 7.52, 4.3, 4.6, LYS); return M


def naustrad(lod):
    """Three boathouses shoulder to shoulder over their slips: red, grey and ochre; one with its doors open on a boat, another boat drawn up, floats and pots by the wall."""
    M = K.Mesh(f'naustrad-{lod}'); n = seg(lod, 7, 5, 4)
    for x, c, r, d in ((-5.6, ROD, '#565c60', 0), (0, BLEKT, TORV, 1), (5.6, '#c79a44', '#565c60', 0)):
        y0, y1, h = -4.6 + (x > 0) * .7, 4.2 - abs(x) * .06, 3.0 + (x == 0) * .3; bx(M, x - 2.45, x + 2.45, y0, y1, -1.8, .3, GNE); clad(M, x - 2.4, x + 2.4, y0, y1, .3, h, c, lod, .4); gable(M, x - 2.4, x + 2.4, y0, y1, h, 2.3, .35, r, c, 'y'); bx(M, x - 1.6, x + 1.6, y1, y1 + .06, .1, 2.8, HVT)
        if d: bx(M, x - 1.45, x + 1.45, y1 + .06, y1 + .09, .1, 2.65, '#1e2224'); [bx(M, x + s * 1.5, x + s * 1.6, y1, y1 + 1.5, .1, 2.65, shade(c, .85)) for s in (1, -1)]; ES.hull(M, x, y1 + 1.2, .25, 5.4, 1.7, .75, '#f1efe8', TRE_L, n=seg(lod, 9, 6, 5))
        else: bx(M, x - 1.45, x + 1.45, y1 + .06, y1 + .09, .1, 2.65, shade(c, .74)); bx(M, x - .04, x + .04, y1 + .09, y1 + .12, .1, 2.65, HVT); lod < 2 and [bar(M, (x + s * .2, y1 + .12, .3), (x + s * 1.35, y1 + .12, 2.4), .05, HVT, 4) for s in (1, -1)]
        rute(M, x, y1, h + .75, .7, .7, lod); [bar(M, (x + s * .75, y1, .05), (x + s * .75, y1 + 8, -1.6), .1, TRE_D, 4) for s in (1, -1)]; lod < 2 and [bar(M, (x - 1, y1 + 1.2 + 1.5 * k, -.22 - .3 * k), (x + 1, y1 + 1.2 + 1.5 * k, -.22 - .3 * k), .08, TRE, 4) for k in range(4)]
    for k, (x, y, c) in enumerate(((2.75, 4.6, '#e0662e'), (3.0, 5.1, '#efd24a'), (2.6, 5.3, '#e0662e'), (-2.8, 4.7, '#e0662e'))): dome(M, x, y, .0, [(.12, 0), (.3, .22), (.2, .5), (0, .6)], c, n)
    for k in range(3): bx(M, -3.4 + .1 * k, -2.5 + .1 * k, 4.6, 5.5, -.1 + .42 * k, .28 + .42 * k, ('#4f6a5a', '#5f7a68')[k % 2])
    return M


def robat(lod): M = K.Mesh(f'robat-{lod}'); n = seg(lod, 11, 7, 5); ES.hull(M, 0, 0, .05, 5.2, 1.6, .75, HVT, TRE_L, n=n); bx(M, -.72, .72, -.15, .1, .5, .56, TRE); bx(M, -.6, .6, 1.2, 1.42, .52, .58, TRE); bar(M, (-.5, -1.8, .75), (-.35, 1.6, .7), .035, TRE_L, 4); bar(M, (1.0, -.6, .02), (.3, 2.6, .02), .035, TRE_L, 4); dome(M, .25, -1.6, .35, [(.15, 0), (.24, .2), (0, .42)], '#e0662e', 7); return M


def kolonne(lod):
    """A drum of the marble column that lies broken over the skerries (the artwork at Vevang): white, fluted, its ends grey-veined."""
    M = K.Mesh(f'kolonne-{lod}'); trommel(M, 0, 2.6, .85, lod, 1); return M
def trommel(M, x, L, r, lod, sd, z=None):
    n = (20, 12, 8)[lod]; z = r * .8 if z is None else z; R = random.Random(sd); rr = lambda k: r * (1 if k % 2 else .93); p = [(math.cos(math.tau * k / n) * rr(k), z + math.sin(math.tau * k / n) * rr(k)) for k in range(n)]; j = [R.uniform(-.16, .16) for _ in range(n)]
    for k in range(n): (a, b), (c, d), q = p[k], p[(k + 1) % n], (k + 1) % n; M.face([(x - L / 2 + j[k], a, b), (x - L / 2 + j[q], c, d), (x + L / 2 + j[-q], c, d), (x + L / 2 + j[-k], a, b)][::-1], ('#f6f4ee', '#dcdcd8')[k % 2])
    for s in (1, -1): [M.face(([(x + s * (L / 2 + .02), 0, z), (x + s * L / 2 + j[k if s < 0 else -k], *p[k]), (x + s * L / 2 + j[(k + 1) % n if s < 0 else -((k + 1) % n)], *p[(k + 1) % n])])[::-s], ('#cfd0cd', '#e2e2de')[k % 3 == 0]) for k in range(n)]
def kapitel(lod):
    """The column's head, come to rest on its edge, with two short drums against it."""
    M = K.Mesh(f'kapitel-{lod}'); trommel(M, 0, 1.5, .85, lod, 3); n = seg(lod, 16, 10, 8); [cyl_x(M, 1.0 + .28 * k, 0, .78 + .1 * k, .95 + .16 * k, .3, ('#f6f4ee', '#e6e5df')[k % 2], n) for k in range(3)]; bx(M, 1.72, 2.1, -1.45, 1.45, -.35, 2.5, '#f2f0ea'); trommel(M, -2.0, 1.3, .8, lod, 9, .55); return M


def eldhus(lod):
    """The service house on Eldhusøya: a long low wedge of silvered timber and glass that leans with the wind, grass on its roof, a deck on the sea side."""
    M = K.Mesh(f'eldhus-{lod}'); A = [(-13, -4.2), (12, -5.4), (14, 2.6), (-9, 4.4)]; h = [2.6, 4.6, 5.4, 3.0]; T = [(a * 1.05, b * 1.12) for a, b in A]; bx(M, -14, 15, -6.2, 8.6, -2.5, .12, '#a9a79e'); bx(M, -12, 14.5, 4.4, 8.4, .12, .24, BLEKT)
    for k in range(4):
        (x0, y0), (x1, y1), a, b = A[k], A[(k + 1) % 4], h[k], h[(k + 1) % 4]; L = math.hypot(x1 - x0, y1 - y0); n = (max(1, int(L / .55)), max(1, int(L / 1.6)), 1)[lod]; nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        for i in range(n):
            u, v = i / n, (i + 1) / n; p = lambda t, o=0: (x0 + (x1 - x0) * t + nx * o, y0 + (y1 - y0) * t + ny * o); o = .05 * (i % 2) if lod < 1 else 0; (ax, ay), (cx, cy) = p(u, o), p(v, o); M.face([(ax, ay, .1), (cx, cy, .1), (cx, cy, a + (b - a) * v), (ax, ay, a + (b - a) * u)], shade('#9a8f7c', (1, .9, 1.06, .95)[i % 4]))
        if k == 2 and lod < 2:
            for i in range(8):
                u, v = .06 + .1 * i, .06 + .1 * i + .085; p = lambda t, o: (x0 + (x1 - x0) * t + nx * o, y0 + (y1 - y0) * t + ny * o); (ax, ay), (cx, cy) = p(u, .12), p(v, .12); za, zb = a + (b - a) * u - .45, a + (b - a) * v - .45; mid = .55; M.face([(ax, ay, .2), (cx, cy, .2), (cx, cy, zb * mid), (ax, ay, za * mid)], '#3d5058'); M.face([(ax, ay, za * mid), (cx, cy, zb * mid), (cx, cy, zb), (ax, ay, za)], '#8fa8b0')
    tz = [z + .02 for z in h]; M.face([(x, y, z) for (x, y), z in zip(T, tz)], '#8d8c86')
    for k in range(4): q = (k + 1) % 4; M.face([(*T[k], tz[k]), (*T[q], tz[q]), (*T[q], tz[q] + .34), (*T[k], tz[k] + .34)], '#6e6656')
    m = (sum(p[0] for p in T) / 4, sum(p[1] for p in T) / 4, sum(tz) / 4 + .55); [M.face([(*T[k], tz[k] + .34), (*T[(k + 1) % 4], tz[(k + 1) % 4] + .34), m], ('#8a9450', '#95985a', '#7f8a4a', '#9a9a5c')[k]) for k in range(4)]
    for x in (-7, -2, 8): bx(M, x - .9, x + .9, 6.2, 7.0, .9, .97, TRE_L); [bx(M, x - .9, x + .9, y - .16, y + .16, .62, .68, TRE_L) for y in (5.7, 7.5)]; [bx(M, x + s * .6 - .05, x + s * .6 + .05, 5.7, 7.5, .24, .62, '#4a4f50') for s in (1, -1)]
    return M


def svevesti(lod, L=8.0):
    """8 m of the floating path over Eldhusøya: a pale grating deck between lattice rails of weathered steel, on thin legs that find the rock."""
    M = K.Mesh(f'svevesti-{lod}'); R_, R_L = '#8a8378', '#9d978b'; bx(M, -L / 2, L / 2, -.9, .9, -.1, 0, '#b4b6ae'); lod < 1 and [bx(M, -L / 2 + L * k / 16 - .03, -L / 2 + L * k / 16 + .03, -.88, .88, 0, .012, '#93968f', skip=('b',)) for k in range(17)]
    for s in (1, -1):
        y = s * 1.0; bx(M, -L / 2, L / 2, y - .05, y + .05, 1.08, 1.2, R_L); bx(M, -L / 2, L / 2, y - .06, y + .06, -.32, -.08, R_); n = (10, 5, 2)[lod]
        for k in range(n): a, b = -L / 2 + L * k / n, -L / 2 + L * (k + 1) / n; bar(M, (a, y, -.1), (b, y, 1.1), .028 if lod < 1 else .045, R_, 3); lod < 2 and bar(M, (b, y, -.1), (a, y, 1.1), .028 if lod < 1 else .045, R_L, 3)
        for x in (-L / 4, L / 4): bar(M, (x, s * .7, -.1), (x + .3, s * 1.05, -10), .065, R_, 4)
    return M


def fiskebru(lod, folk=False):
    """10 m of the anglers' walk along the bridge at Myrbærholmen: a grating deck hung outside the road's rail, lattice on the sea side, a leaning rail."""
    M = K.Mesh(f'fiskebru-{lod}'); C, D = '#a9b2b5', '#7f8a8e'; bx(M, -5, 5, -.9, .9, -.12, 0, '#b4b6ae'); [bx(M, -5, 5, y - .07, y + .07, -.45, -.12, D) for y in (-.8, .8)]; n = (10, 5, 2)[lod]
    bx(M, -5, 5, -1.22, -1.08, 1.12, 1.2, TRE_L); bar(M, (-5, .9, 1.1), (5, .9, 1.1), .035, C, 4); [bar(M, (-5, .9, h), (5, .9, h), .018, C, 3) for h in (.4, .75)] if lod < 2 else None
    for k in range(n): a, b = -5 + 10 * k / n, -5 + 10 * (k + 1) / n; bar(M, (a, -.9, -.1), (b, -1.12, 1.14), .026 if lod < 1 else .05, C, 3); bar(M, (b, -.9, -.1), (a, -1.12, 1.14), .026 if lod < 1 else .05, D, 3)
    for x in (-5, -2.5, 0, 2.5): bar(M, (x, .9, -.1), (x, .9, 1.1), .035, D, 4); bar(M, (x, -.9, -.2), (x, 1.2, -1.3), .07, D, 4)
    if folk:
        for x, c, t, h in ((-2.6, '#d9a63c', -.3, '#d9a63c'), (2.2, '#2f5f7a', .25, ROD)):
            n2 = seg(lod, 9, 6, 5); [cyl(M, x + s * .12, -.35, 0, .82, .1, '#2f3a42', n2, .11) for s in (1, -1)]; cyl(M, x, -.35, .78, 1.42, .23, c, n2, .19); cyl(M, x, -.35, 1.42, 1.5, .07, '#e0b392', n2); dome(M, x, -.35, 1.46, [(.08, 0), (.13, .1), (.1, .22), (0, .26)], '#e0b392', n2); cyl(M, x, -.35, 1.62, 1.66, .19, h, n2, .17); dome(M, x, -.35, 1.64, [(.14, 0), (.12, .1), (0, .16)], h, n2)
            [bar(M, (x + s * .2, -.36, 1.32), (x + t * .3 + s * .07, -.8, 1.12), .06, c, 5) for s in (1, -1)]; bar(M, (x + t * .3, -.7, 1.05), (x + t, -3.2, 2.9), .016, '#2c3032', 4); lod < 2 and bar(M, (x + t, -3.2, 2.9), (x + t * 1.2, -4.4, -4.5), .006, '#e8eef0', 3)
        cyl(M, .2, -.45, 0, .38, .17, '#f1efe8', seg(lod, 9, 7, 5), .2); bx(M, -.9, -.4, -.6, -.25, 0, .32, '#3f6f5a')
    return M
def fiskebrub(lod): M = fiskebru(lod, True); M.name = f'fiskebrub-{lod}'; return M


def haholmen(lod):
    """The old fishing station on its island, seen from the road: white and red warehouses round a little harbour, an ochre inn, quays, a flag, boats on their moorings."""
    M = K.Mesh(f'haholmen-{lod}'); n, r = ((24, 5), (16, 4), (10, 3))[lod]; hump(M, 0, -6, 62, 26, 5.2, n, r, 71, .05, -3, .5, .7); hump(M, 48, 8, 26, 15, 5.5, max(8, n - 8), max(3, r - 1), 73, .3, -3, .25, .7); hump(M, -50, 6, 24, 13, 3.6, max(8, n - 8), max(3, r - 1), 79, -.2, -3, .3, .7); skum(M, ((0, -6, 62, 26), (48, 8, 26, 15), (-50, 6, 24, 13)), seg(lod, 30, 20, 12), 3)
    H = ((-40, 10, 15, 8, 5.4, ROD, '#565c60', 0), (-25, 16, 10, 8, 6.2, HVT, '#4c5254', 1), (-12, 18, 10, 9, 6.6, HVT, '#4c5254', 1), (2, 18.5, 11, 9, 6.2, OKR, '#8a4a3a', 1), (16, 18, 9, 8, 5.2, ROD, '#565c60', 1), (30, 14, 16, 8, 5.2, HVT, '#4c5254', 0), (-30, -2, 10, 7, 5, HVT, TORV, 0), (-14, 2, 9, 7, 5, ROD, TORV, 0), (4, 1, 12, 7, 5.4, HVT, '#8a4a3a', 0), (22, 0, 9, 7, 4.6, ROD, '#565c60', 0), (46, 10, 8, 6, 4.4, OKR, '#565c60', 0))
    for x, y, w, d, h, c, rf, g in H:
        z = 3.6; bx(M, x - w / 2 - .1, x + w / 2 + .1, y - d / 2 - .1, y + d / 2 + .1, -2, z, GNE_D); bx(M, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h, c); gable(M, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z + h, (w if g else d) * .42, .4, rf, c, 'y' if g else 'x'); m = max(2, int(w / 2.6))
        for k in range(m if lod < 1 else 0): [rute(M, x - w / 2 + w * (k + .5) / m, y + d / 2, z + q, .95, 1.15, max(1, lod), lit=(k + int(x)) % 4 == 0) for q in (1.1, 3.4)[:1 if h < 5 else 2]]
    bx(M, -48, 38, 22.5, 27, 1.5, 1.8, BLEKT); lod < 2 and [bx(M, -47 + 6 * k - .2, -47 + 6 * k + .2, 26.4, 26.8, -2.5, 1.5, TRE_D) for k in range(15)]
    for x, c in ((-34, HVT), (-8, '#2f5f7a'), (12, ROD)): ES.hull(M, x, 30.5, -.2, 8, 2.6, 1.3, c, TRE_L, n=seg(lod, 8, 6, 4)); bx(M, x - .8, x + .8, 28, 30, .8, 2.3, HVT)
    bar(M, (-20, 6, 4), (-20, 6, 17), .12, HVT, 5); bx(M, -20, -16.2, 5.96, 6.04, 14, 16.8, '#c22a30'); bx(M, -20, -16.2, 5.9, 6.1, 15.1, 15.7, HVT); bx(M, -18.9, -18.2, 5.9, 6.1, 14, 16.8, HVT); bx(M, -20, -16.2, 5.86, 6.14, 15.25, 15.55, '#1b2f63'); bx(M, -18.72, -18.38, 5.86, 6.14, 14, 16.8, '#1b2f63'); return M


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
        x0, x1 = -3.15 + 6.3 * k / n, -3.15 + 6.3 * (k + 1) / n; h0, h1 = H[k], H[k + 1]; Z = (-.4, .7, 1.1, 1.7, 1)
        for i, c in enumerate((SNO_B, '#d3dfe9', '#e6eef5', SNO)): a0, a1 = (Z[i], Z[i]) , ((h0, h1) if i == 3 else (Z[i + 1], Z[i + 1])); M.face([(x1, .0 + .03 * i, a0[1]), (x0, .0 + .03 * i, a0[0]), (x0, .03 * (i + 1), a1[0]), (x1, .03 * (i + 1), a1[1])][::-1] if 0 else [(x0, 0, a0[0]), (x1, 0, a0[1]), (x1, 0, a1[1]), (x0, 0, a1[0])][::-1], c)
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
KITS = {'atlanter': [f for f in ALL if f not in (hus, husb, husc, naust, bilb)] + [stabbur, fyr, brenning, skoyte, laan, laanb, fjos, hustadkyrkje, steingard, baller, traktor, svarock, skjerrock, skjerrockb,
                     sjohus, naustrad, robat, kolonne, kapitel, eldhus, svevesti, fiskebru, fiskebrub, haholmen],
        'troll': ALL + [stabbur, skigard, kyrkje, troll, senter, plattform, varde, skilt, tog, tind],
        'geiranger': ALL + [stabbur, skigard, cruise, ferje, hotell, atte, bom, skywalk, hytte, varde, snokant, tind, skoyteb],
        'lofoten': ALL + [kyrkje, rorbu, rorbub, rorburad, hjell, sjark, sjarkb, brygge, snomann, spark, lykt, baal, skoyte, holmeb]}



WOODEN = ('laan', 'laanb', 'fjos', 'hustadkyrkje', 'sjohus', 'naustrad', 'eldhus', 'haholmen')
BARE = ('svarock', 'skjerrock', 'skjerrockb', 'kolonne', 'kapitel', 'brenning', 'robat', 'baller', 'traktor', 'skoyte', 'skoyteb', 'svevesti', 'fiskebru', 'fiskebrub', 'steingard', 'gravlund')   # rock, marble, paint, steel: no building texture

# (the Atlantic Road's kinds in two levels, not three: every level of every kind is a draw call wherever on the route one is in view; the small ones go
#  straight to their coarsest, which stands from 180 m out)
LEVELS = {k: (0, 2) for k in ('steingard', 'skigard', 'baller', 'traktor', 'robat', 'gravlund', 'kolonne', 'kapitel', 'fiskebru', 'fiskebrub', 'svarock', 'svevesti', 'flagg', 'sau', 'bil', 'bilb', 'bobil')}
LEVELS.update(postkasse=(0,), benk=(0,), haholmen=(0, 2), eldhus=(0,), vaffel=(0,))


def surfaces(path):
    """The surfaces of the boarded houses [18 Dec 2026]: a kit that names none has them guessed (city/kit-place.js autoTrim), and white boards were drawn as
    stained plaster. Here roofs are slate or tile, the stone feet rough stone, the boards plain paint. One byte a corner, `osTrim`: cell | stain << 4."""
    import base64, json, struct
    f = os.path.join(K.ROOT, path); d = json.load(open(f)); sc = d['positionScale']
    for nm, a in d['assets'].items():
        w = nm.removeprefix('no_').split('-')[0]
        if nm.endswith('-glow') or w not in WOODEN + BARE: continue
        if w in BARE: a['osTrim'] = base64.b64encode(bytes(len(base64.b64decode(a['color'])) // 3)).decode(); continue
        p = base64.b64decode(a['position']); P = [v / sc for v in struct.unpack(f'<{len(p) // 2}h', p)]; C = base64.b64decode(a['color']); n = len(P) // 9; H = max(P[1::3]); out = bytearray(n * 3)
        for t in range(n):
            q = [P[t * 9 + 3 * i:t * 9 + 3 * i + 3] for i in range(3)]; u, v = [q[1][i] - q[0][i] for i in range(3)], [q[2][i] - q[0][i] for i in range(3)]; N = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); A = math.sqrt(sum(x * x for x in N)) / 2
            if A < .35: continue
            up, (r, g, b) = N[1] / 2 / A, C[t * 9:t * 9 + 3]; hi, lo = max(r, g, b) / 255, min(r, g, b) / 255; sat = (hi - lo) / hi if hi else 0; y = sum(x[1] for x in q) / 3; c = 0
            if .2 < up < .97 and y > H * .3: c = 5 if r > g > b * .95 and sat > .32 else 6 if sat < .3 and hi < .75 else 0
            elif abs(up) < .2 and y < 1 and sat < .12 and .4 < hi < .7: c = 15
            if c: out[t * 3:t * 3 + 3] = bytes([c | 2 << 4]) * 3
        a['osTrim'] = base64.b64encode(bytes(out)).decode()
    json.dump(d, open(f, 'w'), separators=(',', ':'))


def main():
    global G
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f in fns:
            lods = []
            for l in (LEVELS.get(f.__name__, (0, 1)) if kit == 'atlanter' else (0, 1, 2)):
                G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = G
            assets[f'no_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'no_{f.__name__}-glow'] = ([g.obj()],)
        G = None
        K.export_lods(f'models/norge/{kit}.json', assets, scale=50, note=f'The Norway row ({kit}) — tools/blender/norge/norge.py')
        if kit == 'atlanter': surfaces(f'models/norge/{kit}.json')


if __name__ == '__main__': main()

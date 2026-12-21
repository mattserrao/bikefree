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
  Trollstigen  no_troll (the troll), no_senter (the visitor centre in its water), no_plattform (the viewing platform), no_varde (cairns), no_skilt (the
               troll warning sign), no_tog (a train at the station), no_mur, no_murb, no_murc (dry-stone walls 3, 6 and 12 m), no_murlinje (the same from afar), no_bergvegg (living rock), no_ur, no_urb
               (fallen blocks), no_bispen, no_kongen, no_trolltind (the summits), no_stigbru (the arch at Stigfossen), no_tunet, no_hytterad, no_telt (the camping),
               no_tindesenter, no_stasjon (Andalsnes); no_tind (a crag: Dalsnibba)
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
def murlinje(lod):
    """The terraces as the valley sees them: 12 m of pale wall, drawn only from far off (surfaces() files it as the third level); near by there is one buried triangle."""
    M = K.Mesh(f'murlinje-{lod}')
    if lod < 2: M.face([(-.1, 0, -6), (.1, 0, -6), (0, 0, -5.9)], GNE); return M
    for a, b, c in ((-6.2, 0, '#d9d5c6'), (0, 6.2, '#cfcbbd')): q = [(a, 0, -4.6), (b, 0, -4.6), (b, -.5, 1.0), (a, -.5, 1.0)]; M.face(q, c); M.face(q[::-1], c)
    return M


def noise(sd):
    R = random.Random(sd); T = [[R.random() for _ in range(64)] for _ in range(64)]
    def n(u, v): i, j = math.floor(u), math.floor(v); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); t = lambda p, q: T[p % 64][q % 64]; return (t(i, j) * (1 - a) + t(i + 1, j) * a) * (1 - b) + (t(i, j + 1) * (1 - a) + t(i + 1, j + 1) * a) * b
    return n


def svarock(lod):
    """Bare gneiss in the heath, 13 m along x: low whale-backs split by joints in which turf and heather sit, the rock mottled grey, buff and pink, lichen on its crown. [finer, 18 Dec]"""
    M = K.Mesh(f'svarock-{lod}'); R = random.Random(3); N = noise(12); nx, ny = ((34, 17), (14, 7), (9, 5))[min(lod, 2)]; B = ((-.6, .1, 5.2, 2.7, 1.55), (3.9, 1.1, 3.0, 2.0, 1.0), (-4.5, -1.2, 2.4, 1.6, .8))
    def top(x, y):
        z = max(h * (1 - min(1.6, math.hypot((x - a) / w, (y - b) / d)) ** 2.3) for a, b, w, d, h in B); z += .4 * (N(x * .7 + 9, y * .9 + 2) - .5) + .1 * (N(x * 2 + 1, y * 2.2) - .5); q = max(0, z) / .42; return (.75 * q + .25 * (math.floor(q) + min(1, (q - math.floor(q)) * 2.2))) * .42 - .05 if z > .1 else z * 1.5
    joint = lambda x, y: min(abs(((x * .34 + y * .12 + .5 * N(x * .4, y * .4)) % 1) - .5), abs(((y * .42 - x * .1 + .6 * N(x * .3 + 7, y * .5)) % 1) - .5))
    P = [[(x := -7.2 + 14.4 * i / nx + (R.uniform(-.08, .08) if 0 < i < nx else 0), y := -3.4 + 6.8 * j / ny + (R.uniform(-.07, .07) if 0 < j < ny else 0), max(-.9, top(x, y) - (.16 if joint(x, y) < .08 else 0))) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]
            for t in (((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))):
                a, b, c = [q[k] for k in t]
                if max(a[2], b[2], c[2]) < -.3: continue
                x, y, z = [(a[k] + b[k] + c[k]) / 3 for k in range(3)]; v = N(x * .8 + 3, y * .8 + 11); steep = max(a[2], b[2], c[2]) - min(a[2], b[2], c[2])
                if (joint(x, y) < .1) or z < .02: col = ('#767a48', '#6b7040', '#80804e', '#73703f')[R.randrange(4)]
                else: col = shade(('#94928a', '#9a968b', '#8d8b85', '#9b948a', '#919189')[int(N(x * .5 + 30, y * .6) * 4.99)], .88 + .2 * v - .08 * min(1, steep) + R.uniform(-.02, .02)); col = '#b0a46a' if R.random() < .03 and z > .7 else shade(col, .8) if N(x * 1.6, y * 1.4 + 40) > .78 else col
                M.face([a, b, c], col)
    return M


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
def _ball(sub):
    """A ball of 20 (sub 0) or 80 triangles: (points, faces)."""
    g = (1 + 5 ** .5) / 2; V = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(sub):
        mid, G2 = {}, []
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: mid[k] = len(V); V.append(tuple((p + q) / 2 for p, q in zip(V[a], V[b])))
            return mid[k]
        for a, b, c in F: x, y, z = m(a, b), m(b, c), m(c, a); G2 += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G2
    L = lambda p: math.sqrt(sum(q * q for q in p)); return [tuple(q / L(p) for q in p) for p in V], F


def stones(M, n, R0, smin, smax, cols, sd, lod):
    """Broken blocks in a ring: a ball cut by a few planes, its top in the sun's tone. [scenery run 1: they were five-sided domes]"""
    R = random.Random(sd); V, F = _ball(1 if lod == 0 else 0)
    for k in range(n):
        a, d = R.uniform(0, math.tau), R0 * math.sqrt(R.random()); s = R.uniform(smin, smax); x, y = math.cos(a) * d, math.sin(a) * d; Q = random.Random(sd * 977 + k); c = cols[k % len(cols)]; c = K.rgb(c) if isinstance(c, str) else c
        P = []
        for _ in range(7): q = [Q.gauss(0, 1) for _ in range(3)]; l = math.sqrt(sum(t * t for t in q)); P.append(([t / l for t in q], Q.uniform(.62, .92)))
        P.append(((Q.uniform(-.25, .25), Q.uniform(-.25, .25), .95), Q.uniform(.5, .75))); yaw = Q.uniform(0, math.tau); cy, sy = math.cos(yaw), math.sin(yaw); kx, ky, kz = Q.uniform(.95, 1.3), Q.uniform(.75, 1), Q.uniform(.7, .95); pts = []
        for v in V:
            r = min([1.1] + [h / max(.05, sum(g * t for g, t in zip(q, v))) for q, h in P if sum(g * t for g, t in zip(q, v)) > .05]); X, Y, Z = v[0] * r * kx * s, v[1] * r * ky * s, v[2] * r * kz * s
            pts.append((x + X * cy - Y * sy, y + X * sy + Y * cy, max(-.45 * s, Z + .12 * s)))
        for f in F:
            A, B, C = (pts[i] for i in f); u, w = [q - p for p, q in zip(A, B)], [q - p for p, q in zip(A, C)]; N = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]); l = math.sqrt(sum(t * t for t in N)); zc = (A[2] + B[2] + C[2]) / 3
            if l < 1e-6 or zc < -.35 * s: continue
            t = .9 + .13 * N[2] / l + Q.uniform(-.05, .05) - (.12 if zc < .12 * s else 0); M.face([A, B, C], tuple(min(1, q * t) for q in c))


def varde(lod):
    M = K.Mesh(f'varde-{lod}'); R = random.Random(9); n = seg(lod, 7, 6, 5)
    for x, y, h in ((0, 0, 1.7), (1.6, .8, .9), (-1.5, .5, 1.1), (.6, -1.5, .7), (-2.8, -.6, .6)):
        z = -.1; r = h * .36
        while z < h: t = R.uniform(.14, .22); dome(M, x + R.uniform(-.05, .05), y + R.uniform(-.05, .05), z, [(r * .9, 0), (r, t * .5), (r * .8, t)], (GNE, GNE_D, GNE_L)[int(z * 9) % 3], n); z += t; r *= .86
    return M


def tog(lod):
    """A train at the platform: three cars, dark red over grey, windows lit; 54 m along x."""
    M = K.Mesh(f'tog-{lod}'); bx(M, -28, 28, 2.1, 5.5, -.3, .75, '#a3a198')
    for i in range(3):
        x0 = -27 + 18.2 * i; x1 = x0 + 17.6; bx(M, x0, x1, -1.45, 1.45, .5, 3.6, '#8f2a2c'); bx(M, x0, x1, -1.46, 1.46, .5, 1.3, '#5f666a'); bx(M, x0 + .1, x1 - .1, -1.2, 1.2, 3.6, 3.9, '#5f666a'); bx(M, x0 + .6, x1 - .6, -1.2, 1.2, .05, .5, DARK); bx(M, x0 + 1, x1 - 1, 1.45, 1.48, 1.75, 2.85, '#2a3238'); m = (9, 9, 4)[lod]; [glow(x0 + 1.2 + (x1 - x0 - 2.4) * k / m + .12, x0 + 1.2 + (x1 - x0 - 2.4) * (k + 1) / m - .12, 1.48, 1.5, 1.85, 2.75, LYS) for k in range(m)]
    for s in (1, -1): q = [(s * 27.9 if s > 0 else -27, -1.45, .5), (s * 27.9 if s > 0 else -27, 1.45, .5), (s * 27.2 if s > 0 else -26.6, 1.45, 3.6), (s * 27.2 if s > 0 else -26.6, -1.45, 3.6)]; M.face(q if s > 0 else q[::-1], '#8f2a2c')
    [bx(M, -30, 30, y - .05, y + .05, -.05, .08, '#7a726a') for y in (-.75, .75)]; return M


def tind(lod): M = K.Mesh(f'tind-{lod}'); NZ.cragm(M, 15, 19, 10, 71, lod, (GNE, GNE_D, '#777b7c')); return M


# ---------------------------------------------------------------- the trolls' ladder [deep polish, 18 Dec 2026]
STEIN = ('#7d807d', '#8b8e89', '#6f7370', '#979a92', '#85857a', '#757a7c')
LAV, MOSE, MOSE_L, TUE = '#a9a878', '#6a7c3c', '#86934a', ('#6f8440', '#7c9048', '#65793a', '#8a9650')


def tuft(M, x, y, z, s, sd, n=4):
    """A handful of grass or fern over an edge: thin blades, two-sided."""
    R = random.Random(sd)
    for k in range(n): a = math.tau * k / n + R.uniform(-.5, .5); w, h = s * R.uniform(.12, .2), s * R.uniform(.6, 1.1); p = [(x - math.sin(a) * w, y + math.cos(a) * w, z), (x + math.sin(a) * w, y - math.cos(a) * w, z), (x + math.cos(a) * s * .55, y + math.sin(a) * s * .55, z + h)]; c = TUE[R.randrange(4)]; M.face(p, c); M.face(p[::-1], c)


def murhelt(M, H, lod, sd, L=8.2, back=6.5, rise=1.1, lean=.16):
    """Dry-stone retaining wall, 8 m along x, its face toward +y and leaning back into the bank: uneven courses of grey gneiss, ferns in the joints, and the turf of
    the bank carried on behind its top."""
    R = random.Random(sd); Y = lambda z: -z * lean; f = (1, 1.7, 0)[lod]
    if lod == 2:
        n = max(2, round(H / 2.2))
        for k in range(n): a, b = -1.2 + (H + 1.2) * k / n, -1.2 + (H + 1.2) * (k + 1) / n; [M.face([(x1, Y(a), a), (x0, Y(a), a), (x0, Y(b), b), (x1, Y(b), b)], shade(STEIN[(k * 2 + j) % 6], 1.42)) for j, (x0, x1) in enumerate(((-L / 2, 0), (0, L / 2)))]
    else:
        M.face([(L / 2, -.12 + Y(-1.2), -1.2), (-L / 2, -.12 + Y(-1.2), -1.2), (-L / 2, -.12 + Y(H), H - .1), (L / 2, -.12 + Y(H), H - .1)], '#4c4f4a'); z = -1.2
        while z < H - .12:
            h = min(H - z, R.uniform(.34, .58) * f * (1.25 if z < .6 else 1)); h = H - z if H - z - h < .22 else h; x = -L / 2
            while x < L / 2 - .02:
                w = R.uniform(.5, 1.35) * f; w = L / 2 - x if L / 2 - x - w < .4 else w; o = R.uniform(0, .16); g = .035; j = lambda: R.uniform(-.035, .035); c = shade(STEIN[R.randrange(6)], R.uniform(.92, 1.12)); c = '#99997f' if R.random() < .05 else c
                A = [(x + g + j(), z + g + j()), (x + w - g + j(), z + g + j()), (x + w - g + j(), z + h - g + j()), (x + g + j(), z + h - g + j())]; q = [(a, Y(b) + o, b) for a, b in A]; M.face(q[::-1], c)
                if lod < 1:
                    p = [(a, Y(b) - .12, b) for a, b in A]
                    for k, t in ((2, 1.16), (0, .62), (1, .85))[:3 if R.random() < .4 else 2]: i = (k + 1) % 4; M.face([q[k], q[i], p[i], p[k]][::-1], shade(c, t))
                    if R.random() < .07 and z > 0: tuft(M, x + g, Y(z + h) + .05, z + h - .05, .55, R.randrange(999), 3)
                x += w
            z += h
    for e in (1, -1):   # its ends, where a run stops
        for k in range(1 if lod == 2 else 4): a, b = -1.2 + (H + 1.2) * k / (1 if lod == 2 else 4), -1.2 + (H + 1.2) * (k + 1) / (1 if lod == 2 else 4); d = Y(H) - min(back, .9); q = [(e * L / 2, Y(a), a), (e * L / 2, d, a), (e * L / 2, d, b), (e * L / 2, Y(b), b)]; M.face(q if e < 0 else q[::-1], STEIN[(k * 2 + (e > 0)) % 6])
        if back > 3: q = [(e * L / 2, Y(H) - .9, H), (e * L / 2, Y(H) - .9, -1.2), (e * (L / 2 + (0, .5, 0)[lod] + (1.8 if lod < 1 else 0)), Y(H) - back * .6, -1.2), (e * L / 2, Y(H) + .1 - back, H + rise)]; M.face(q[:3] if e < 0 else q[:3][::-1], '#6a7c45'); M.face([q[0], q[2], q[3]] if e < 0 else [q[0], q[2], q[3]][::-1], '#71834a')
    # the coping stones and the turf behind
    n = (9, 5, 2)[lod]; xs = [-L / 2 + L * k / n for k in range(n + 1)]; zz = [R.uniform(-.06, .12) for _ in xs]; m = (3, 2, 1)[lod]; g = lambda i, j: (xs[i], Y(H) + .1 - back * j / m + (0 if j in (0, m) or i in (0, n) or back < 1 else R.uniform(-.4, .4)), H + zz[i] * (j == 0) + rise * j / m); P = [[g(i, j) for j in range(m + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(m): q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]; c = shade('#71834a', (1, .95, 1.05, .98)[(i * 3 + j * 5) % 4]); M.face([q[0], q[1], q[2]], c); M.face([q[0], q[2], q[3]], shade(c, .93))
    if lod < 1: [tuft(M, R.uniform(-L / 2, L / 2), Y(H) - R.uniform(0, 1.6), H + .05, R.uniform(.5, .9), k, 5) for k in range(9)]
    return M
def mur(lod): return murhelt(K.Mesh(f'mur-{lod}'), 2.9, lod, 7)
def murb(lod): return murhelt(K.Mesh(f'murb-{lod}'), 6.4, lod, 8, rise=0, back=.7, lean=.03)
def murc(lod): return murhelt(K.Mesh(f'murc-{lod}'), 12, lod, 9, rise=0, back=.7, lean=.03)


def svaberg(M, L, H, D, lod, sd, turf=.5):
    """A face of living rock, L m along x, toward +y: leaning ledges and blocks split along their joints, dark where water runs, lichen, turf and fern on every ledge."""
    R = random.Random(sd); N = noise(sd); nx, nz = (int(L / .52), int(H / .42)) if lod < 1 else (int(L / 1.5), int(H / 1.3)) if lod < 2 else (4, 2); P = []
    top = [H * (.62 + .5 * N(3 + i * 4.2 / nx, 1.5)) * min(1, .35 + 2.6 * min(i, nx - i) / nx) for i in range(nx + 1)]
    for i in range(nx + 1):
        x = -L / 2 + L * i / nx; row = []
        for j in range(nz + 1):
            t = j / nz; z = -1.3 + (top[i] + 1.3) * t; q = z * .62 + x * .16; led = math.floor(q) + min(1, (q - math.floor(q)) * 3.5); jo = math.floor(x * .42 + z * .12 + 9) ; y = -led * .55 - D * .12 * t + .9 * (N(jo * 1.7, led * .9) - .5) + .8 * (N(x * .5 + 20, z * .4) - .5); e = min(i, nx - i) / nx; y -= max(0, .2 - e) * 7
            row.append((x + (R.uniform(-.1, .1) if 0 < i < nx and lod < 2 else 0), y, z + (R.uniform(-.06, .06) if 0 < j < nz and lod < 2 else 0)))
        P.append(row)
    def tri(a, b, c, S=None):
        u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]; w = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); l = math.sqrt(sum(q * q for q in w)) or 1; up = w[2] / l; x, y, z = [(a[k] + b[k] + c[k]) / 3 for k in range(3)]; k = N(x * .9, z * .9 + 7)
        if S is None: return up
        if z > .2 and S > .6 - turf * .2 and N(x * .4 + 50, z * .45) > .6 - turf * .35: col = shade('#69754a', .92 + .14 * k)
        else: col = shade('#858781', .84 + .14 * k + .05 * up + .12 * (N(x * .3 + 60, z * .3) - .5)); col = shade(col, .84) if N(x * .9 + 31, z * .12) > .72 else shade('#97957f', .9 + .15 * k) if N(x * .8 + 70, z * .9) > .8 else col
        M.face([a, b, c], col)
    for i in range(nx):
        for j in range(nz):
            a, b, c, d = P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]
            T_ = ((b, a, d), (b, d, c)) if (i + j) % 2 else ((b, a, c), (a, d, c)); S_ = sum(tri(*t) for t in T_) / 2; [tri(*t, S_) for t in T_]
    m = (3, 2, 1)[lod]
    for i in range(nx):   # the top, carried back into the hill under turf
        for j in range(m): f = lambda p, t: (p[0], p[1] - D * t, p[2] + .55 * t * (1 - t) * 4 + .5 * t); a, b = P[i][nz], P[i + 1][nz]; q = [f(a, j / m), f(b, j / m), f(b, (j + 1) / m), f(a, (j + 1) / m)]; c = shade('#71834a', .95 + .12 * N(i * .6, j)); M.face(q[:3], c); M.face([q[0], q[2], q[3]], shade(c, .97))
    if lod < 1: [tuft(M, p[0], p[1] + .05, p[2], R.uniform(.5, 1), k, 4) for k, p in enumerate(R.choice(r)[:] if False else R.choice(R.choice(P)) if False else R.choice(P)[R.randrange(2, nz + 1)] for _ in range(16))]
    return M
def bergvegg(lod): return svaberg(K.Mesh(f'bergvegg-{lod}'), 13, 5.2, 5, lod, 21, .12)
def bergveggb(lod): return svaberg(K.Mesh(f'bergveggb-{lod}'), 10, 3.2, 5, lod, 22, .75)


def blokk(M, x, y, r, sd, lod, moss=.3):
    """One fallen block: a box knocked out of true, its corners broken off, moss or lichen on its top."""
    R = random.Random(sd); a = R.uniform(0, 6.28); n = 6 if lod < 2 else 5; sx, sy, h = r * R.uniform(.8, 1.15), r * R.uniform(.6, .9), r * R.uniform(.8, 1.25); tx, ty = R.uniform(-.3, .3), R.uniform(-.3, .3); col = STEIN[R.randrange(6)]; rad = [R.uniform(.85, 1.15) for _ in range(n)]; ca, sa = math.cos(a), math.sin(a)
    def ring_(k, z, j): return [(x + (u := math.cos(math.tau * i / n + j) * sx * k * rad[i]) * ca - (v := math.sin(math.tau * i / n + j) * sy * k * rad[i]) * sa, y + u * sa + v * ca, z + (tx * u + ty * v) * (z > 0)) for i in range(n)]
    G_ = [ring_(1.02, -r * .5, 0), ring_(1.0, h * .58, .1), ring_(.66, h, .25)] if lod < 2 else [ring_(1, -r * .4, 0), ring_(.75, h * .9, .1)]
    g = 3 if lod < 1 and r > .9 else 2 if lod < 1 and r > .5 else 1; top = MOSE if R.random() < moss else '#9c9c84' if R.random() < .25 else shade(col, 1.1); N = noise(sd % 97)
    def flate(a, b, c, d, base, up):   # one side, broken up: dents, streaks, moss creeping down from the top
        P = [[tuple((a[q] * (1 - u) + b[q] * u) * (1 - v) + (d[q] * (1 - u) + c[q] * u) * v + (R.uniform(-.06, .06) * r if 0 < i_ < g and 0 < j_ < g else 0) for q in range(3)) for j_ in range(g + 1) for v in (j_ / g,)] for i_ in range(g + 1) for u in (i_ / g,)]
        for i_ in range(g):
            for j_ in range(g):
                q = [P[i_][j_], P[i_ + 1][j_], P[i_ + 1][j_ + 1], P[i_][j_ + 1]]
                for t in ((0, 1, 2), (0, 2, 3)): z = sum(q[w][2] for w in t) / 3; k_ = N(q[t[0]][0] * 1.4 + q[t[1]][1], z * 1.6); M.face([q[w] for w in t], shade('#75834e', .9 + .2 * k_) if moss > .5 and z > h * .55 and k_ > .55 else shade(base, .84 + .3 * k_ + up))
    for A, B in zip(G_, G_[1:]):
        for i in range(n): k = (i + 1) % n; flate(A[i], A[k], B[k], B[i], shade(col, (.9, 1.0, .95, 1.04, .86, 1.0)[i % 6]), 0)
    M.face(G_[-1], top)


def ur(lod, sd=31, moss=.15, n=26, big=1.5):
    """Scree come to rest: blocks from a fist to a car, 12 m along x, bracken between them."""
    M = K.Mesh(f'ur-{lod}'); R = random.Random(sd); k = (n, n // 2, n // 4)[lod]; B = sorted(((R.uniform(-6, 6), R.uniform(-3.4, 3.2), R.uniform(.28, 1) ** 1.6 * big) for _ in range(n)), key=lambda b: -b[2])[:k]
    for i, (x, y, r) in enumerate(B): blokk(M, x, y - r * .3, r, sd * 50 + i, lod, moss)
    if lod < 1: [tuft(M, R.uniform(-6, 6), R.uniform(-3, 3.4), 0, R.uniform(.5, 1), i, 5) for i in range(16)]
    return M
def urb(lod): M = ur(lod, 37, .75, 15, 2.1); M.name = f'urb-{lod}'; return M


def tindtopp(M, rings, sd, lod, snow=.3):
    """A summit standing out of the mapped mountain: rings [(height, half width, half depth, shift x, shift y)] of dark gneiss, its ribs running up to the top, old snow lying in the
    gullies between them and on the ledges."""
    R = random.Random(sd); n = 40; N = noise(sd); V = []; Z = []
    for A, B in zip(rings, rings[1:]): Z += [tuple(A[q] + (B[q] - A[q]) * t / 2 for q in range(5)) for t in range(2)]
    Z.append(rings[-1]); rib = [.5 + .5 * math.cos(math.tau * (k * 9 / n + .8 * N(k * .35, 2))) for k in range(n)]; top, low = rings[-1][0], rings[0][0]
    for i, (z, a, b, sx, sy) in enumerate(Z):
        t = i / (len(Z) - 1); V.append([(sx + math.cos(w := math.tau * k / n) * a * (r := .84 + .24 * rib[k] + .22 * (N(k * .55, i * .55) - .5)), sy + math.sin(w) * b * r, z + (N(k * .5, i * 1.1 + 30) - .5) * (top - low) * .07 * (0 < i < len(Z) - 1)) for k in range(n)])
    for i in range(len(V) - 1):
        for k in range(n):
            j = (k + 1) % n; g = (rib[k] + rib[j]) / 2; q = [V[i][k], V[i][j], V[i + 1][j], V[i + 1][k]]; hold = g < .34 and N(k * .5 + 2, i * .6 + 4) < snow + .35 or (i % 4 == 2 and N(k * .4, i + 11) < snow * .8); c = shade('#757a7d', .8 + .34 * g + .16 * (N(k * .7 + 3, i * .8) - .5) + R.uniform(-.03, .03)); c = '#e9eef1' if hold else c; M.face(q[:3], c); M.face([q[0], q[2], q[3]], c if not hold or R.random() < .55 else '#70757a')
    M.face(V[-1], '#82847f'); return M
def bispen(lod): return tindtopp(K.Mesh(f'bispen-{lod}'), [(-330, 340, 310, -10, 0), (-160, 238, 205, -6, 0), (-30, 158, 130, 10, 4), (50, 112, 84, 22, 4), (100, 72, 50, 26, 4), (134, 34, 24, 16, 2), (150, 8, 8, 4, 0)], 61, lod, .4)
def kongen(lod): return tindtopp(K.Mesh(f'kongen-{lod}'), [(-480, 400, 340, 0, 0), (-200, 215, 185, 0, 0), (-60, 130, 108, -14, 4), (50, 72, 58, -26, 6), (130, 30, 24, -38, 6), (176, 7, 6, -42, 6)], 62, lod, .45)
def trolltind(lod):
    """A crest of Trolltindene, 380 m along x: five teeth over the Troll Wall, as they stand along the whole valley's east side."""
    M = K.Mesh(f'trolltind-{lod}'); R = random.Random(63); n = 10
    for k, (x, h, w) in enumerate(((-150, 66, 58), (-84, 118, 50), (-20, 84, 42), (44, 150, 62), (128, 78, 60))):
        s = R.uniform(-.25, .25) * w; N = noise(64 + k); Z = [(-330, 4.4), (-150, 2.5), (-40, 1.35), (h * .3, .72), (h * .62, .42), (h * .86, .17), (h, .03)]; V = [[(x + s * max(0, z / h) + math.cos(math.tau * i / n) * w * r * (1 + .5 * (N(i * .9, j * .7) - .5)), math.sin(math.tau * i / n) * w * .85 * r * (1 + .5 * (N(i * .9 + 9, j * .7) - .5)), z + (N(i * .8 + 3, j + 5) - .5) * h * .14 * (0 < j < 6)) for i in range(n)] for j, (z, r) in enumerate(Z)]
        for j in range(6):
            for i in range(n): q = [V[j][i], V[j][(i + 1) % n], V[j + 1][(i + 1) % n], V[j + 1][i]]; c = '#e9eef1' if j < 4 and i % 3 == 1 and N(i * 1.7, j * .6 + 20) < .72 else shade('#757a7d', (1.14, .84, 1.0)[i % 3] + R.uniform(-.05, .05)); M.face(q[:3], c); M.face([q[0], q[2], q[3]], c if R.random() < .7 else '#70757a')
    return M


LYSST = ('#bdb9aa', '#b1ad9e', '#c7c3b4', '#a9a698', '#b8b2a0', '#c1bfb4')


def stigbru(lod):
    """The bridge at Stigfossen (1936), x along the road (+x uphill), z = 0 its surface, the drop toward -y: pale natural stone, one great round arch over the falls with its ring of cut
    stones, buttressed piers, a string course and a parapet of set stones, and a paved bay outside the road where the walkers stand over the water."""
    M = K.Mesh(f'stigbru-{lod}'); R = random.Random(71)
    for X, A, ZC, y, s in ((17, 8, -9.7, -8.1, -1), (12.5, 6.6, -8.3, 5.5, 1)):
        arch = lambda x: ZC + math.sqrt(max(0, A * A - x * x)) if abs(x) < A else -99; n = (30, 18, 8)[lod]; rows = (22, 12, 4)[lod]; BOT = -24
        def f(q, c): M.face(q[::-1] if s > 0 else q, c)
        for i in range(24):   # the backing, so that no joint shows daylight
            a, b = -X + X * i / 12, -X + X * (i + 1) / 12; t = lambda x: max(BOT, arch(x)) if abs(x) < A - .05 else BOT; f([(a, y - s * .1, t(a)), (b, y - s * .1, t(b)), (b, y - s * .1, .2), (a, y - s * .1, .2)], '#6f6d64')
        for j in range(rows):
            z0, z1 = BOT + (-BOT) * j / rows, BOT + (-BOT) * (j + 1) / rows; x = -X - R.uniform(0, 1) * (lod < 2)
            while x < X - .05:
                w = R.uniform(.7, 1.6) * (1, 1.8, 4)[lod]; a, b = max(-X, x), min(X, x + w); x += w
                if b - a < .1: continue
                ins = lambda u: abs(u) < A and z0 < arch(u)
                za, zb = max(z0, arch(a)), max(z0, arch(b))
                if abs(a) < A and abs(b) < A and min(za, zb) >= z1 or (abs((a + b) / 2) < A - .4 and z0 < ZC): continue
                if z0 < ZC and (abs(a) < A or abs(b) < A): a, b = (max(a, A), b) if b > A else (a, min(b, -A))
                if b - a < .1: continue
                za, zb = (z0, z0) if z0 < ZC else (za, zb); o = s * (R.uniform(0, .13) if lod < 2 else 0); g = .03 if lod < 1 else 0; f([(a + g, y + o, min(za, z1) + g), (b - g, y + o, min(zb, z1) + g), (b - g, y + o, z1 - g), (a + g, y + o, z1 - g)], shade(LYSST[R.randrange(6)], R.uniform(.9, 1.06)))
        m = (17, 11, 7)[lod]
        for i in range(m):   # the ring of the arch
            p, q = math.pi * i / m, math.pi * (i + 1) / m; f([(math.cos(t) * r, y + s * .24, ZC + math.sin(t) * r) for t, r in ((p + .012, A - .06), (p + .012, A + 1.05), (q - .012, A + 1.05), (q - .012, A - .06))][::-1], shade('#dcd8c9', (1, .9)[i % 2]))
            M.face([(math.cos(p) * A, y, ZC + math.sin(p) * A), (math.cos(q) * A, y, ZC + math.sin(q) * A), (math.cos(q) * A, s * .5, ZC + math.sin(q) * A), (math.cos(p) * A, s * .5, ZC + math.sin(p) * A)][::s], shade('#8b887c', (1, .9)[i % 2]))
        for e in (1, -1): q = [(e * A, y, BOT), (e * A, y, ZC), (e * A, s * .5, ZC), (e * A, s * .5, BOT)]; M.face(q if e * s > 0 else q[::-1], '#7f7c71')
        for e in (1, -1): bx(M, *sorted((e * (A + 2.2), e * (A + 3.6))), *sorted((y, y + s * .5)), BOT, -.5, '#b7b3a4')   # buttresses
        bx(M, -X, X, *sorted((y - s * .25, y + s * .34)), -.42, -.1, '#cfcbbc')
        for i in range((17, 11, 1)[lod]):   # the parapet: upright stones, higher and lower
            k = (17, 11, 1)[lod]; a = -X + 2 * X * i / k; w = 2 * X / k; h = 1.02 if i % 2 or lod == 2 else .74; bx(M, a + .03, a + w - .03, y - .3, y + .3, -.1, h + R.uniform(-.04, .04), shade(LYSST[(i * 5) % 6], .84))
    M.face([(-14, -7.9, -.03), (14, -7.9, -.03), (14, -4.6, -.03), (-14, -4.6, -.03)], '#6d685c')
    for j in range((5, 3, 1)[lod]):   # the walkers' bay, in uneven flags
        k = (5, 3, 1)[lod]; u, v = -7.9 + 3.3 * j / k, -7.9 + 3.3 * (j + 1) / k; x = -14
        while x < 13.9: w = min(14 - x, R.uniform(.6, 1.5) * (1, 2, 7)[lod]); g = .03; M.face([(x + g, u + g, .0), (x + w - g, u + g, .0), (x + w - g, v - g, .0), (x + g, v - g, .0)], shade(('#9c9788', '#8f8b7e', '#a8a291')[R.randrange(3)], R.uniform(.86, 1.06))); x += w
    return M


CORT, CORT_D, CORT_L, BET, BET_D, BET_L = '#8a4a2e', '#6e3a26', '#a2603c', '#a3a29a', '#8b8a83', '#b8b6ac'


def skrin(M, pts, z0, z1, n, lod, cols, o=.03):
    """A standing wall of plates or boards along a line of points: `n` to each stretch, each in its own shade."""
    for (a, b), (c, d) in zip(pts, pts[1:]):
        L = math.hypot(c - a, d - b) or 1; nx, ny = (d - b) / L, -(c - a) / L; m = max(1, int(L / n)) if lod < 2 else 1
        for i in range(m):
            u, v = i / m, (i + 1) / m; q = o * (i % 2); h = lambda t: (z1[0] + (z1[1] - z1[0]) * t) if isinstance(z1, tuple) else z1; P = [(a + (c - a) * t + nx * q, b + (d - b) * t + ny * q) for t in (u, v)]; M.face([(*P[0], z0), (*P[1], z0), (*P[1], h(v)), (*P[0], h(u))], cols[i % len(cols)]); M.face([(*P[0], z0), (*P[1], z0), (*P[1], h(v)), (*P[0], h(u))][::-1], cols[(i + 1) % len(cols)])


def senter(lod):
    """The visitor centre on the plateau: long blades of board-marked concrete folded like the peaks behind, walls of raking glass between them, a rust-red steel pavilion, and the
    stream led past in broad still steps of water under a slab bridge. Front +y, 64 m along x."""
    M = K.Mesh(f'senter-{lod}')
    def blad(X0, X1, yb, yf, hb, hf, ridge, col, K_):   # one folded roof: up from the back to a ridge that breaks like a skyline, down to the front
        kz = lambda t: next(a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]) for a, b in zip(K_, K_[1:]) if t <= b[0] + 1e-6); ky = lambda t: next(a[2] + (b[2] - a[2]) * (t - a[0]) / (b[0] - a[0]) for a, b in zip(K_, K_[1:]) if t <= b[0] + 1e-6); ts = [a[0] for a in K_] if lod else sorted({round(a[0] + (b[0] - a[0]) * q, 4) for a, b in zip(K_, K_[1:]) for q in (0, .5, 1)}); m = len(ts) - 1
        for i in range(m):
            u, v = ts[i], ts[i + 1]; X = lambda t: X0 + (X1 - X0) * t; r = lambda t: (X(t), yb + (yf - yb) * ky(t), ridge * kz(t)); B = lambda t: (X(t), yb, hb * (1 - .25 * t)); F = lambda t: (X(t) + 1.2, yf, hf * (.7 + .5 * t))
            for q, s in (([B(u), B(v), r(v), r(u)], 1.0), ([r(u), r(v), F(v), F(u)], 1.12)): c = shade(col, s * (1, .93, 1.05, .97)[i % 4]); M.face(q[::-1], c); M.face([(a, b, z - .45) for a, b, z in q], shade(col, .6)); 
            q = [F(u), F(v)]; M.face([(q[1][0], q[1][1], q[1][2]), (q[0][0], q[0][1], q[0][2]), (q[0][0], q[0][1], q[0][2] - .45), (q[1][0], q[1][1], q[1][2] - .45)][::-1], BET_L)
            a, b = (X(u) + .9, yf - 1.6), (X(v) + .9, yf - 1.6); ha, hb_ = F(u)[2] - .1, F(v)[2] - .1; k = (3, 2, 1)[lod]
            for j in range(k):
                s0, s1 = j / k, (j + 1) / k; p = lambda t, h: (a[0] + (b[0] - a[0]) * t, a[1], h); h0, h1 = ha + (hb_ - ha) * s0, ha + (hb_ - ha) * s1; M.face([p(s1, .1), p(s0, .1), p(s0, h0 * .5), p(s1, h1 * .5)], '#34454f'); M.face([p(s1, h1 * .5), p(s0, h0 * .5), p(s0, h0), p(s1, h1)], ('#7f98a3', '#93a9b1')[j % 2]); lod < 2 and bar(M, (a[0] + (b[0] - a[0]) * s0, a[1] + .06, .1), (a[0] + (b[0] - a[0]) * s0 + .5, a[1] + .06, h0), .07, '#3a3f41', 4)
        for x, t in ((X0, 0), (X1, 1)): skrin(M, [(x, yb), (x, yf - 1)], -2, (hb * (1 - .25 * t), hf * (.7 + .5 * t)), .9, lod, (BET, BET_D, '#9a998f')); z = ridge * kz(t); ym = yb + (yf - yb) * ky(t); q = [(x, yb, hb * (1 - .25 * t)), (x, ym, z), (x, yf - 1, hf * (.7 + .5 * t))]; M.face(q, BET); M.face(q[::-1], BET_D)
        skrin(M, [(X0, yb), (X1, yb)], -2, (hb, hb * .75), 1.2, lod, (BET_D, BET, '#969588'))
    blad(-31, -8, -8, 4, 3.4, 3.0, 9.4, BET, ((0, .5, .3), (.34, 1, .45), (.6, .58, .7), (1, .78, .5))); blad(-6, 14, -10, 2.5, 4.2, 3.2, 12.2, '#aeaca2', ((0, .46, .6), (.42, .62, .35), (.68, 1, .5), (1, .42, .7)))
    # the steel pavilion: a leaning box of rusted plates
    P = [(17, -8), (31, -6.5), (29.5, 2), (18, 3)]; skrin(M, P + P[:1], -2, 4.2, .8, lod, (CORT, CORT_D, CORT_L, '#7d432b')); Q = [(16.5, -8.6, 4.2), (31.8, -7.2, 6.2), (30.2, 2.6, 5.4), (17.4, 3.6, 4.0)]; M.face([Q[0], Q[1], Q[2]], '#9a5a3a'); M.face([Q[0], Q[2], Q[3]], '#90502f'); [M.face([(*Q[i][:2], 3.6), (*Q[(i + 1) % 4][:2], 3.6), Q[(i + 1) % 4], Q[i]], CORT_L) for i in range(4)]
    bx(M, 20.5, 27, 2.2, 2.9, .4, 3.3, '#3d505a'); lod < 2 and [bx(M, x - .06, x + .06, 2.9, 2.98, .4, 3.3, CORT_D) for x in (20.5, 22.1, 23.8, 25.4, 27)]
    # the terrace, its joints, and three still pools that step down, each with its lip of falling water
    m = (12, 7, 3)[lod]; [M.face([(-33 + 66 * i / m, 2.6 + 1.9 * j, .12), (-33 + 66 * (i + 1) / m, 2.6 + 1.9 * j, .12), (-33 + 66 * (i + 1) / m, 4.5 + 1.9 * j, .12), (-33 + 66 * i / m, 4.5 + 1.9 * j, .12)], shade(BET, (1, .94, 1.05, .97, .91)[(i * 2 + j * 3) % 5])) for i in range(m) for j in range(2 if lod < 2 else 1)]
    for k, (a, b, z) in enumerate(((-33, -13, .34), (-13, 9, .2), (9, 33, .06))):
        m = (8, 5, 2)[lod]; [M.face([(a + (b - a) * i / m, 6.6, z), (a + (b - a) * (i + 1) / m, 6.6, z), (a + (b - a) * (i + 1) / m, 12.4, z), (a + (b - a) * i / m, 12.4, z)], ('#6d9aa8', '#7fabb6', '#639099', '#8ab6bf')[(i + k) % 4]) for i in range(m)]; bx(M, a, b, 12.4, 12.9, -1.5, z + .2, (BET, BET_D, BET)[k]); bx(M, a, b, 6.2, 6.6, -1.5, z + .16, BET_L); bx(M, b - .25, b + .05, 6.6, 12.4, -1.5, z - .01, '#e8f1f3')
    bx(M, -4, -.5, 2.6, 15, .42, .62, BET_L); [bx(M, *sorted((x, x + .08)), 6, 13, .62, 1.55, CORT, skip=()) for x in (-4, -.58)] if lod < 2 else None
    for i, (x, y) in enumerate(((-24, 4.6), (-19, 4.9), (4, 4.6), (12, 4.8))): lod < 2 and (bx(M, x - 1, x + 1, y - .25, y + .25, .12, .58, BET_L))
    return M


def plattform(lod):
    """The viewing platform: a prow of rusted steel out over the drop (+y), its deck of steel grating, boards for a rail, glass at the tip; a concrete step to it behind."""
    M = K.Mesh(f'plattform-{lod}'); q = [(-4, -6), (4, -6), (6.2, 8), (1, 15), (-3.4, 9)]; z = lambda y: .25 + .03 * y; m = (12, 6, 2)[lod]
    xl = lambda y: -4 + (y + 6) / 15 * .6 if y < 9 else -3.4 + (y - 9) / 6 * 4.4; xr = lambda y: 4 + (y + 6) / 14 * 2.2 if y < 8 else 6.2 - (y - 8) / 7 * 5.2
    for i in range(m): a, b = -6 + 21 * i / m, -6 + 21 * (i + 1) / m; M.face([(xl(a), a, z(a)), (xr(a), a, z(a)), (xr(b), b, z(b)), (xl(b), b, z(b))], shade('#8d7a68', (1, .9, 1.08, .95)[i % 4]))
    P = [(x, y) for x, y in q]
    for (a, b), (c, d) in list(zip(P, P[1:] + P[:1]))[1:]:
        for s0, s1, cols in ((-.75, 0, (CORT, CORT_D)),): skrin(M, [(a, b), (c, d)], min(z(b), z(d)) + s0, max(z(b), z(d)) + s1 + .06, 1.4, lod, cols)
        if b == -6 and d == -6 or (a, b) == P[4] and False: continue
        tip = b > 7 and d > 7; skrin(M, [(a, b), (c, d)], z(b), z((b + d) / 2) + 1.15, .5 if not tip else 1.5, lod, ('#a9c4cb', '#b9d2d8') if tip else (CORT, CORT_L, CORT_D, '#94533a'), .04); lod < 2 and bar(M, (a, b, z(b) + 1.2), (c, d, z(d) + 1.2), .07, '#8c6a48', 4)
    M.face([(x, y, z(y) - .7) for x, y in q][::-1], CORT_D); [bar(M, (x, 6, -.2), (x * .6, -3, -7), .28, CORT_D, 5) for x in (-2.6, 3.6)]
    bx(M, -5, 5, -10, -5.6, -1.6, .22, BET); bx(M, -5, -4.6, -10, -5.6, .22, 1.2, BET_D); return M


def skilt(lod):
    """The road sign that warns of trolls: a red-edged triangle with a hunched, long-nosed, tufted-tailed troll, and the plate below. Read from both ways."""
    M = K.Mesh(f'skilt-{lod}'); cyl(M, 0, 0, -.3, 3.9, .06, '#b8bcbc', 6)
    T = lambda r, y: [(math.cos(a) * r, y, 3.0 + math.sin(a) * r) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    S = [(-.17, -.4), (-.02, -.4), (0, -.2), (.08, -.2), (.1, -.4), (.25, -.4), (.22, -.05), (.3, .0), (.34, -.14), (.39, -.12), (.36, .1), (.22, .17), (.27, .24), (.4, .24), (.42, .3), (.27, .36), (.2, .46), (.05, .48), (-.1, .38), (-.2, .2), (-.24, 0), (-.36, -.1), (-.42, -.02), (-.46, -.06), (-.38, -.2), (-.22, -.14)]
    from kitlib import triangulate
    for s in (1, -1):
        for r, y, c in ((1.02, .075, '#c22a30'), (.76, .09, '#f3efe2')): t = T(r, s * y); M.face(t[::-1] if s > 0 else t, c)
        for t in triangulate([(x * .82, 0, 2.94 + z * .82) for x, z in S]): q = [(a, s * .105, b) for a, _, b in t]; u, v = (q[1][0] - q[0][0], q[1][2] - q[0][2]), (q[2][0] - q[0][0], q[2][2] - q[0][2]); ny = u[1] * v[0] - u[0] * v[1]; M.face(q if ny * s > 0 else q[::-1], '#17191b')
        bx(M, -.62, .62, *sorted((s * .07, s * .1)), 1.75, 2.2, '#f3efe2'); [bx(M, x, x + .11, *sorted((s * .1, s * .11)), 1.88, 2.07, '#1c1e20') for x in (-.48, -.32, -.16, 0, .16, .32)]
    M.face(T(1.02, 0), '#8a8f90'); return M


def troll(lod):
    """The troll of Isterdalen, 6 m of him, standing: a pear of a body in a moss-green coat, arms to his knees, a nose like a root, wild hair full of heather, one tooth, a tail."""
    M = K.Mesh(f'troll-{lod}'); n = seg(lod, 14, 9, 6); R = random.Random(8); SK, SK_D, SK_L, CO, CO_D, HA = '#9a7f62', '#806850', '#b0957a', '#5f6e3c', '#4b5830', '#4a3a2c'
    for k in range(5 if lod < 2 else 3): a = k * 1.25 + .4; blokk(M, math.cos(a) * 2.5, math.sin(a) * 2.2, R.uniform(.5, 1), 90 + k, lod, .6)
    for s in (-1, 1): dome(M, s * .85, .55, -.1, [(.75, 0), (.85, .25), (.6, .55), (.42, .8)], SK_D, n); [dome(M, s * .85 + o, 1.25, -.05, [(.2, 0), (.24, .16), (0, .34)], SK, 6) for o in (-.32, 0, .32)]; cyl(M, s * .75, .15, .4, 2.0, .46, SK, n, .56)
    dome(M, 0, 0, 1.3, [(1.15, 0), (1.55, .5), (1.68, 1.1), (1.5, 1.9), (1.15, 2.5), (.8, 2.8)], CO, n); lod < 2 and [dome(M, 0, .02, 1.3 + z, [(r + .03, 0), (r + .05, .12), (r, .2)], CO_D, n) for z, r in ((.05, 1.25), (1.15, 1.7))]
    M.face([(-.5, 1.45, 1.9), (-.5, 1.62, 2.7), (.5, 1.62, 2.7), (.5, 1.45, 1.9)][::-1], '#8a5a3a'); bx(M, -.16, .16, 1.64, 1.72, 2.3, 2.56, '#d0b060')
    for s in (-1, 1): bar(M, (s * 1.15, .1, 3.75), (s * 1.95, .45, 2.5), .42, CO, n); bar(M, (s * 1.95, .45, 2.55), (s * 1.8, 1.0, 1.35), .3, SK, n); dome(M, s * 1.8, 1.05, .95, [(.2, 0), (.4, .2), (.36, .45), (0, .6)], SK_D, n); [bar(M, (s * 1.8 + o, 1.2, 1.1), (s * 1.8 + o * 1.3, 1.35, .7), .09, SK_D, 5) for o in (-.2, 0, .2)]
    dome(M, 0, .35, 3.75, [(.75, 0), (1.12, .4), (1.18, .85), (.98, 1.4), (.6, 1.75), (0, 1.9)], SK, n); bar(M, (0, 1.25, 4.75), (.1, 2.3, 4.15), .27, SK_L, n); dome(M, .1, 2.3, 3.82, [(.2, 0), (.4, .18), (.36, .46), (0, .64)], '#b5846a', n)
    for s in (-1, 1): dome(M, s * .46, 1.22, 4.8, [(.14, 0), (.23, .13), (.17, .3), (0, .36)], '#f0ead2', 7); dome(M, s * .46, 1.42, 4.88, [(.05, 0), (.1, .07), (0, .16)], '#1d1f1c', 5); bar(M, (s * .16, 1.42, 5.16), (s * .8, 1.22, 5.3), .1, HA, 5); q = [(s * 1.05, .4, 4.5), (s * 1.95, .1, 5.1), (s * 1.08, .3, 5.0)]; M.face(q, SK_L); M.face(q[::-1], SK_D)
    bx(M, -.55, .55, 1.28, 1.44, 4.02, 4.12, '#4a2c26'); bx(M, .18, .34, 1.4, 1.48, 4.06, 4.32, '#f0ead2'); dome(M, 0, 1.15, 3.55, [(.2, 0), (.5, .15), (.45, .4), (0, .5)], SK_L, 7)
    for k in range((26, 14, 7)[lod]): a = R.uniform(.2, math.pi - .2) + math.pi; b = R.uniform(.2, 1); x, y, z = math.cos(a) * b, .25 + math.sin(a) * b * .9, 5.45 - b * .7; p = [(x - .16, y, z), (x + .16, y + .05, z), (x * 1.55 + R.uniform(-.2, .2), y * 1.5 - .25, z + R.uniform(-.75, .55))]; c = (HA, '#5d4a36', '#3f3226', '#6f7c3c')[k % 4]; M.face(p, c); M.face(p[::-1], shade(c, .9))
    for k in range((9, 6, 3)[lod]): a = math.tau * k / 9; p = [(math.cos(a) * .75, .3 + math.sin(a) * .7, 5.2), (math.cos(a + .7) * .75, .3 + math.sin(a + .7) * .7, 5.2), (math.cos(a + .35) * .5 + R.uniform(-.2, .2), .25 + math.sin(a + .35) * .5, 6.25 + R.uniform(-.2, .25))]; c = (HA, '#5d4a36')[k % 2]; M.face(p, c); M.face(p[::-1], c)
    [bar(M, a, b, .09, SK_D, 5) for a, b in (((0, -1.4, 1.5), (.9, -2.0, .6)), ((.9, -2, .6), (2.0, -1.5, .5)))]; dome(M, 2.15, -1.45, .35, [(.1, 0), (.28, .2), (.12, .5), (0, .7)], HA, 6); bar(M, (-2.1, 1.35, -.1), (-1.85, 1.2, 4.6), .11, TRE, 5); return M


def tre(M, x, y, z0, z1, w, col): bx(M, x - w, x + w, y - w, y + w, z0, z1, col)


def tunet(lod):
    """Trollstigen Gjestegård: the long log house under its turf roof, a glazed gable toward the road, a veranda with benches, dragon-heads on the barge-boards, steps, barrels of flowers."""
    M = K.Mesh(f'tunet-{lod}'); X, Y, H = 13, 5, 3.3; bx(M, -X - .2, X + .2, -Y - .2, Y + .2, -1.5, .5, GNE); k = (9, 5, 1)[lod]
    def vegg(x0, x1, y0, y1, z0, z1):
        bx(M, x0 + .02, x1 - .02, y0 + .02, y1 - .02, z0, z1, '#4a3826', skip=('t', 'b')) if lod < 2 else None
        for i in range(k): a, b = z0 + (z1 - z0) * i / k, z0 + (z1 - z0) * (i + 1) / k; o = .03 + .07 * (i % 2); bx(M, x0 - o, x1 + o, y0 - o, y1 + o, a, b, ('#7d5a3a', '#6d4d32', '#86623f')[i % 3], skip=('t', 'b'))
    def torv(x0, x1, y0, y1, z, h, o, ax, n):   # a turf roof in patches, its log edge
        L = (x1 - x0) if ax == 'x' else (y1 - y0)
        for s in (1, -1):
            for i in range(n):
                u, v = i / n, (i + 1) / n
                for j in range(2 if lod < 2 else 1):
                    m = 2 if lod < 2 else 1; P = lambda t, r: (((x0 - o) + (x1 - x0 + 2 * o) * t, (y0 + y1) / 2 + s * ((y1 - y0) / 2 + o) * (1 - r), z - o * h / ((y1 - y0) / 2) + (h + o * h / ((y1 - y0) / 2)) * r + .25) if ax == 'x' else ((x0 + x1) / 2 + s * ((x1 - x0) / 2 + o) * (1 - r), (y0 - o) + (y1 - y0 + 2 * o) * t, z - o * h / ((x1 - x0) / 2) + (h + o * h / ((x1 - x0) / 2)) * r + .25)); q = [P(u, j / m), P(v, j / m), P(v, (j + 1) / m), P(u, (j + 1) / m)]; q = q if (s > 0) != (ax == 'x') else q[::-1]; q = q[::-1] if ax == 'x' and False else q; a, b = [q[1][i_] - q[0][i_] for i_ in range(3)], [q[2][i_] - q[0][i_] for i_ in range(3)]; up = a[0] * b[1] - a[1] * b[0]; q = q if up > 0 else q[::-1]; c = shade('#748747', (1, .95, 1.05, .98, 1.03)[(i * 3 + j * 2 + (s > 0)) % 5]); M.face(q, c); M.face([(p[0], p[1], p[2] - .3) for p in q][::-1], '#5a4632')
                    if lod < 1 and (i + j) % 2: tuft(M, *P((u + v) / 2, (j + .5) / m), .7, i * 7 + j, 4)
            e = [P(0, 0), P(1, 0)]; bar(M, (e[0][0], e[0][1], e[0][2] - .12), (e[1][0], e[1][1], e[1][2] - .12), .17, '#8a6844', 5)
            for t in (0, 1): a, b = P(t, 0), P(t, 1); bar(M, (a[0], a[1], a[2] - .05), (b[0], b[1], b[2] + .1), .16, '#a8865a', 4)
    vegg(-X, X, -Y, Y, .5, H); T = lambda x: [(x, -Y, H), (x, Y, H), (x, 0, H + 3)]; M.face(T(X), '#7d5a3a'); M.face(T(-X)[::-1], '#7d5a3a'); torv(-X, X, -Y, Y, H, 3, .9, 'x', (12, 8, 3)[lod])
    vegg(-4.2, 4.2, Y, Y + 4, .5, H); bx(M, -4.4, 4.4, Y, Y + 4.2, -1.5, .5, GNE); torv(-4.2, 4.2, Y - 3.2, Y + 4, H, 3, .9, 'y', (5, 4, 2)[lod]); M.face([(4.2, Y + 4, H), (-4.2, Y + 4, H), (0, Y + 4, H + 3)], '#86623f')
    g = Y + 4.1; bx(M, -2.9, 2.9, g, g + .1, .9, 3.2, '#e4dcc8'); [bx(M, x - .62, x + .62, g + .1, g + .13, 1.0, 3.1, '#33434e') for x in (-2.1, -.7, .7, 2.1)]; [bx(M, x - .56, x + .56, g + .13, g + .14, 2.1, 3.05, '#8ea4ae') for x in (-2.1, -.7, .7, 2.1) if lod < 2]; M.face([(1.9, g + .02, 3.45), (-1.9, g + .02, 3.45), (0, g + .02, 4.95)], '#33434e')
    [(rute(M, x, Y + .08, 1.3, 1.3, 1.3, max(lod, 1), 1, frame='#e4dcc8')) for x in (-11, -8.6, -6.2, 6.2, 11)]; door(M, 8.6, Y + .1, 1.2, 2.5, '#6a2f24')
    bx(M, 5, X, Y, Y + 2.6, -1, .42, '#9a7a52'); [tre(M, x, Y + 2.4, .4, 3.1, .1, '#a8865a') for x in (5.4, 8, 10.4, 12.8)]; lod < 2 and [bx(M, a, b, Y + 2.34, Y + 2.46, 1.2, 1.32, '#a8865a') for a, b in ((5.4, 7.6), (9.6, 12.8))]
    for s, x, y in ((1, 0, Y + 5.0),): bar(M, (0, y, H + 3.3), (0, y + .5, H + 4.2), .16, '#a8865a', 5); bar(M, (0, y + .5, H + 4.2), (0, y + 1.0, H + 4.0), .12, '#a8865a', 5)
    bx(M, -2.6, -1.6, -.8, .6, 4.6, 7.6, GNE_D); bx(M, -2.75, -1.45, -.95, .75, 7.3, 7.6, GNE_L)
    if lod < 2: [(cyl(M, x, y, -.2, .75, .42, '#6d4d32', 8), [dome(M, x + a, y + b, .7, [(.2, 0), (.24, .14), (0, .3)], c, 5) for a, b, c in ((-.2, 0, '#c9405c'), (.18, .1, '#e8e0d0'), (0, -.2, '#d9a63c'))]) for x, y in ((-4.9, 9.8), (4.9, 9.8))]; [(bx(M, x - 1, x + 1, 11.2, 12, .7, .78, '#a8865a'), [bx(M, x - 1, x + 1, y, y + .3, .4, .46, '#a8865a') for y in (10.7, 12.2)], [bx(M, x + q - .06, x + q + .06, 10.8, 12.4, 0, .7, '#6d4d32') for q in (-.7, .7)]) for x in (-9, -5.5)]
    return M


def hytterad(lod):
    """Four log cabins for hire in a row, each with its turf roof, red door and little porch; a car, a drying line. 34 m along x."""
    M = K.Mesh(f'hytterad-{lod}')
    for i in range(4):
        x = -13.5 + 9 * i; y = (0, -1.2, .5, -.6)[i]; k = (6, 3, 1)[lod]; bx(M, x - 2.6, x + 2.6, y - 2.8, y + 3.8, -1.4, .35, GNE)
        lod < 2 and bx(M, x - 2.38, x + 2.38, y - 2.58, y + 2.38, .35, 2.45, '#4a3826', skip=('t', 'b'))
        for j in range(k): a, b = .35 + 2.1 * j / k, .35 + 2.1 * (j + 1) / k; o = .02 + .06 * (j % 2); bx(M, x - 2.4 - o, x + 2.4 + o, y - 2.6 - o, y + 2.4 + o, a, b, ('#7d5a3a', '#6d4d32', '#8a6642')[(j + i) % 3], skip=('t', 'b'))
        for s in (1, -1):
            for j in range((4, 3, 1)[lod]): m = (4, 3, 1)[lod]; u, v = y - 3.1 + 7.2 * j / m, y - 3.1 + 7.2 * (j + 1) / m; q = [(x + s * 2.95, u, 2.45), (x + s * 2.95, v, 2.45), (x, v, 4.35), (x, u, 4.35)]; M.face(q if s > 0 else q[::-1], shade('#748747', (1, .95, 1.05, .98, 1.03)[(i + j * 2 + (s > 0)) % 5])); M.face([(a, b, c - .25) for a, b, c in (q[::-1] if s > 0 else q)], '#5a4632'); lod < 1 and tuft(M, x + s * 1.5, (u + v) / 2, 3.4, .6, i * 5 + j, 4)
            bar(M, (x + s * 2.95, y + 4.12, 2.4), (x, y + 4.12, 4.45), .12, '#a8865a', 4); bar(M, (x + s * 2.98, y - 3.1, 2.35), (x + s * 2.98, y + 4.1, 2.35), .12, '#8a6844', 4); tre(M, x + s * 2.2, y + 3.7, .35, 2.5, .09, '#a8865a')
        M.face([(x + 2.4, y + 2.46, 2.4), (x - 2.4, y + 2.46, 2.4), (x, y + 2.46, 4.2)], '#86623f'); bx(M, x - 1.5, x - .5, y + 2.48, y + 2.56, .35, 2.35, '#8f2f24'); rute(M, x + 1.1, y + 2.48, 1.15, 1, .9, lod, 1, frame='#e4dcc8', bars=2)
    return M


def telt(lod):
    """The camping field: five tents among picnic blankets and bicycles, a fire ring with its smoke-black pot."""
    M = K.Mesh(f'telt-{lod}'); n = seg(lod, 8, 6, 5)
    for x, y, a, c, s in ((-7, 0, .4, '#c8602c', 1), (-2.5, -2.2, 1.9, '#3f7a6a', 1.15), (2.6, .6, 2.9, '#d9a63c', .95), (6.8, -2, .9, '#4a6f9c', 1.1), (9.6, 1.6, 2.2, '#a83a34', .9)):
        ca, sa = math.cos(a), math.sin(a); p = lambda u, v, w: (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s, w * s); m = 5
        for i in range(m):
            for j in range(4 if lod < 2 else 2):
                q = 4 if lod < 2 else 2; f = lambda i_, j_: (lambda t, r: p(-2 + 4 * t, math.cos(math.pi * r) * 1.15 * (.35 + .65 * math.sin(math.pi * (.12 + .76 * t))), math.sin(math.pi * r) * 1.35 * (.25 + .75 * math.sin(math.pi * (.12 + .76 * t)))))(i_ / m, j_ / q); M.face([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)][::-1], shade(c, (1, .88, 1.08, .94)[(i + j) % 4])); M.face([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], shade(c, .7))
    stones(M, 0, 1, .1, .2, ('#666',), 1, 2); [dome(M, .2 + math.cos(k) * .6, 3.4 + math.sin(k) * .6, 0, [(.18, 0), (.2, .1), (0, .24)], STEIN[k % 6], 5) for k in range(7)]; bar(M, (-.2, 3.1, .1), (.6, 3.7, .25), .07, TRE_D, 5); bar(M, (.6, 3.1, .1), (-.2, 3.7, .25), .07, TRE, 5); return M


def tindesenter(lod):
    """Norsk Tindesenter by the station: a mountain of pale boards and glass, its climbing tower leaning out over the quay, and the red train's platform before it."""
    M = K.Mesh(f'tindesenter-{lod}'); n = (9, 5, 1)[lod]
    def kropp(B, T, z, cols):   # a leaning body from its ground line to its roof line, boarded
        for i in range(len(B)):
            a, b, c, d = B[i], B[(i + 1) % len(B)], T[(i + 1) % len(B)], T[i]
            for k in range(n): u, v = k / n, (k + 1) / n; L = lambda p, q, t: tuple(p[m] + (q[m] - p[m]) * t for m in range(3)); M.face([L(a, b, u), L(a, b, v), L(d, c, v), L(d, c, u)], cols[k % len(cols)])
        M.face(T, '#6d7274')
    W = ('#cdbf9f', '#c0b190', '#d6c9ab'); kropp([(-18, -9, -1), (6, -9, -1), (6, 9, -1), (-18, 9, -1)], [(-19, -10, 6), (6, -10, 11), (6, 9, 13), (-19, 9, 7)], 0, W); kropp([(6, -6, -1), (15, -6, -1), (15, 5, -1), (6, 5, -1)], [(8, -5, 25), (17, -4, 21), (17, 4, 20), (8, 4, 27)], 0, ('#e4dfd2', '#d8d2c2', '#ece7da'))
    for k in range(6): x = -16 + 3.6 * k; M.face([(x + 3.2, 9.15, .5), (x, 9.15, .5), (x, 9.15, 4.4 + .75 * k), (x + 3.2, 9.15, 4.9 + .75 * k)], ('#4a606c', '#6d8894')[k % 2])
    M.face([(13.8, 4.6, 2), (8, 4.6, 2), (9.6, 4.3, 22), (13.8, 4.3, 19)], '#5f7a86'); bx(M, -20, 18, 9.4, 14, -1, .15, '#a9a79e'); return M


def stasjon(lod):
    """Åndalsnes station: a low yellow-ochre timber house with a slate roof and a clock, its canopy over the platform."""
    M = K.Mesh(f'stasjon-{lod}'); X, Y, H = 12, 4, 4.4; bx(M, -X - .1, X + .1, -Y - .1, Y + .1, -1.5, .5, GNE); clad(M, -X, X, -Y, Y, .5, H, '#d3b26a', lod); gable(M, -X, X, -Y, Y, H, 3, .7, '#4c5254', '#d3b26a', 'x'); clad(M, -3, 3, Y, Y + 1.2, .5, 6, '#d3b26a', lod); gable(M, -3, 3, Y - 2, Y + 1.2, 6, 2.2, .5, '#4c5254', '#d3b26a', 'y')
    [rute(M, x, Y, 1.5, 1.2, 1.7, lod) for x in (-10.4, -7.8, -5.2, 5.2, 7.8, 10.4)]; [rute(M, x, Y + 1.2, 4, .9, 1.2, lod) for x in (-1.2, 1.2)]; bx(M, -1, 1, Y + 1.2, Y + 1.3, .5, 3.1, '#5a3a2c'); n = seg(lod, 12, 8, 6); p = [(math.cos(math.tau * k / n) * .6, Y + 1.76, 7.0 + math.sin(math.tau * k / n) * .6) for k in range(n)]; M.face(p[::-1], '#f4f1e6'); bar(M, (0, Y + 1.8, 7), (0, Y + 1.8, 7.45), .04, DARK, 4); bar(M, (0, Y + 1.8, 7), (.3, Y + 1.8, 6.9), .04, DARK, 4)
    q = [(-X, Y + .1, 3.9), (X, Y + .1, 3.9), (X, Y + 3.4, 3.5), (-X, Y + 3.4, 3.5)]; M.face(q, '#565c60'); M.face(q[::-1], '#8a8f90'); [tre(M, x, Y + 3.2, -.4, 3.5, .08, HVT) for x in (-11, -6.6, 6.6, 11)]; bx(M, -X - 4, X + 4, Y, Y + 4.4, -1, .1, '#a3a198'); return M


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
def rorbu(lod, wall='#b03a2c', sd=2):
    """A fisherman's cabin on its own piles, lit, its windows broken up on the water in front."""
    M = K.Mesh(f'rorbu-{lod}'); hytta(M, 6, 8.2, 2.7, wall, lod, 2.3, 2, True, 1.8, sd); [speil(x, 6.6, .9, L, -.3, sd + i) for i, (x, L) in enumerate(((-1.9, 12), (1.9, 9)))]; return M
def rorbub(lod): M = rorbu(lod, '#e0a83e', 4); M.name = f'rorbub-{lod}'; return M


def hjell(lod):
    """Racks for stockfish: pole trestles 12 m long under rows of split cod hung by the tail."""
    M = K.Mesh(f'hjell-{lod}')
    for x in (-6, -2, 2, 6): [bar(M, (x, s * 2.6, -.3), (x, 0, 5.2), .07, '#8d8676', 4) for s in (-1, 1)]; bar(M, (x, -1.9, 1.9), (x, 1.9, 1.9), .06, '#8d8676', 4); bar(M, (x, -1.1, 3.4), (x, 1.1, 3.4), .06, '#8d8676', 4)
    R = random.Random(3); n = (34, 18, 8)[lod]
    for y, z in ((-1.7, 2), (-.6, 2), (.6, 2), (1.7, 2), (-.9, 3.5), (0, 3.5), (.9, 3.5), (0, 5.1)):
        bar(M, (-6.3, y, z), (6.3, y, z), .05, '#9a9484', 4)
        for k in range(n): x = -6 + 12 * (k + .5) / n; l = R.uniform(.6, .85); c = R.choice(('#cfc4a4', '#bdb08c', '#d9d0b4', '#a89a78')); w = 6 / n * .62; a, b = (x - w * .3, y, z - .02), (x + w * .3, y, z - .02); q = [a, b, (x + w, y, z - l * .7), (x, y, z - l), (x - w, y, z - l * .7)]; M.face(q, c); M.face(q[::-1], c)
    return M


def sjark(lod, c='#2f6f86', sd=2): M = K.Mesh(f'sjark-{lod}'); baat(M, 0, 0, 0, 0, lod, c, sd); [speil(x, y, w, L, .06, i) for i, (x, y, w, L) in enumerate(((0, 5.2, .9, 10), (3, -4, .6, 8), (-3, -3, .6, 8)))]; return M
def sjarkb(lod): M = sjark(lod, '#b03a2c', 5); M.name = f'sjarkb-{lod}'; return M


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


# ---------------------------------------------------------------- Lofoten, deep polish [18 Dec 2026]: clusters that fill the shore, their lights broken up on black water, dark rock under snow
NAT, GUL, ROD_N = '#2a3040', '#e0a83e', '#b03a2c'   # tarred timber, Sakrisoy's ochre, the cabins' red (a little lighter: it is seen by the moon)


def turn(M, S, x, y, yaw=0, z=0, g=None):
    """A part built round its own origin (S, and its lit faces g) set down in M at (x, y), turned by yaw (radians)."""
    c, s = math.cos(yaw), math.sin(yaw)
    for T, Q in ((M, S), (G, g)):
        if T is None or Q is None: continue
        for f, col in zip(Q.f, Q.c): T.face([(x + Q.v[i][0] * c - Q.v[i][1] * s, y + Q.v[i][0] * s + Q.v[i][1] * c, z + Q.v[i][2]) for i in f], col)


def part(fn, *a, **k):
    """Builds fn(S, …) as a part of its own: (the part, its lit faces)."""
    global G
    keep, S = G, K.Mesh('part'); G = K.Mesh('lit') if keep is not None else None; fn(S, *a, **k); g = G; G = keep; return S, g


def speil(x, y, w, L, z, sd, c=LYS, k=.5):
    """A light's reflection: a path of broken dashes on the water from y outward, wider gaps and dimmer the farther it runs."""
    if G is None: return
    R = random.Random(sd); v = y; i = 0
    while v < y + L: t = (v - y) / L; d = R.uniform(.12, .24) * (1 + t); q = w * R.uniform(.5, 1.35) * (1 - .45 * t) / 2; o = R.uniform(-.16, .16) * w * (1 + t); G.face([(x + o - q, v, z), (x + o + q, v, z), (x + o + q * .7, v + d, z), (x + o - q * .7, v + d, z)], shade(c, k * (1 - .72 * t))); v += d + R.uniform(.2, .42) * (1 + 1.8 * t); i += 1


def vindu(M, x, Y, z, w, h, lod, s=1, axis='x', lit=True, frame=HVT):
    """A lit window with its white frame and cross bars, on the wall y = Y (axis x) or x = Y (axis y)."""
    def b(T, u0, u1, d0, d1, z0, z1, c): d = sorted((Y + s * d0, Y + s * d1)); bx(T, *((u0, u1, *d) if axis == 'x' else (*d, u0, u1)), z0, z1, c, skip=('b',))
    b(M, x - w / 2 - .14, x + w / 2 + .14, 0, .05, z - .14, z + h + .14, frame)
    if lit and G is not None: b(G, x - w / 2, x + w / 2, .05, .08, z, z + h, LYS)
    elif not lit: b(M, x - w / 2, x + w / 2, .05, .07, z, z + h, '#2b3a48')
    if lod < 1: b(M, x - .035, x + .035, .08, .11, z, z + h, frame); b(M, x - w / 2, x + w / 2, .08, .11, z + h * .55, z + h * .55 + .06, frame)


def snotak(M, x0, x1, y0, y1, z, rise, wall, over=.4, along='y'): gable(M, x0, x1, y0, y1, z, rise, over, SNO, wall, along)


def hytta(M, W, L, H, wall, lod, rise=2.1, n=2, pier=True, porch=1.6, sd=1, loft=True, z0=1.1):
    """One rorbu, its front to +Y, floor at z0 on piles: boards, white corners and eaves, lit windows on the front and both long sides, a stove pipe, icicles under the eaves."""
    X, Y = W / 2, L / 2; clad(M, -X, X, -Y, Y, z0, z0 + H, wall, lod, .5); snotak(M, -X, X, -Y, Y, z0 + H, rise, wall)
    for a in (-X, X): [bx(M, a - .1, a + .1, b - .1, b + .1, z0, z0 + H, HVT) for b in (Y, -Y)]
    lod < 2 and [bar(M, (s * (X + .42), Y + .42, z0 + H - .42 * rise / X - .1), (0, Y + .42, z0 + H + rise - .1), .09, HVT, 4) for s in (1, -1)]
    xs = [-X + W * (k + .5) / (n + 1) for k in range(n + 1)]; d = (sd * 7) % (n + 1)
    for k, x in enumerate(xs):
        if k == d: bx(M, x - .58, x + .58, Y, Y + .06, z0, z0 + 2.25, HVT); bx(M, x - .45, x + .45, Y + .06, Y + .1, z0, z0 + 2.1, ('#2f4a5c', '#7c241e', '#3f5f52')[sd % 3]); glow(x - .22, x + .22, Y + .1, Y + .12, z0 + 1.35, z0 + 1.85, LYS)
        else: vindu(M, x, Y, z0 + .95, .95, 1.15, lod)
    if loft: vindu(M, 0, Y, z0 + H + .25, .75, .85, lod)
    for s in (1, -1): [vindu(M, y, s * X, z0 + .95, .9, 1.1, lod + (s < 0), s, 'y', (sd + k + s) % 3 != 0) for k, y in enumerate((-Y * .5, Y * .45))]
    cyl(M, X * .45, -Y * .3, z0 + H + .6, z0 + H + rise + .5, .22, '#4a4f55', seg(lod, 7, 5, 4))
    if porch: bx(M, -X - .2, X + .2, Y, Y + porch, z0 - .16, z0, '#b9a88c'); lod < 2 and [bar(M, (-X - .1, Y + porch - .1, z0 + q), (X * .4, Y + porch - .1, z0 + q), .04, HVT, 4) for q in (.5, .95)]
    if pier: [cyl(M, a, b, -4.2, z0 - .1, .14, NAT, seg(lod, 6, 4, 3)) for a in (-X + .25, 0, X - .25) for b in (-Y + .3, 0, Y + porch - .25)]
    lod < 1 and [M.face([(s * (X + .4), y, z0 + H - .42), (s * (X + .4), y + .12, z0 + H - .42), (s * (X + .4), y + .06, z0 + H - .42 - h)][::s], '#dcebf8') for s in (1, -1) for y, h in [(-Y + .35 * k, .18 + .3 * ((k * 13 + sd) % 5) / 5) for k in range(int(L / .35))]]


def dekk(M, x0, x1, y0, y1, z, lod, sd=1, snow=.5):
    """A boarded quay: planks of many greys, worn bare down the middle, trodden snow along its edges and in drifts."""
    R = random.Random(sd); n = max(2, round((x1 - x0) / (.55, 1.6, 5)[lod])); m = max(2, round((y1 - y0) / (.9, 1.6, 4)[lod])); bx(M, x0, x1, y0, y1, z - .28, z - .03, NAT)
    for i in range(n):
        for j in range(m):
            e = abs((j + .5) / m - .5) * 2; a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; c, d = y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m
            col = shade('#eef3fa', R.uniform(.9, 1)) if R.random() < snow * (.25 + 1.1 * e * e) else shade(('#8f8474', '#83796b', '#9a8e7c', '#776f64')[R.randrange(4)], R.uniform(.88, 1.1)); M.face([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], col)


def lampe(M, x, y, z, lod, h=4.2, arm=.9, sd=1, sea=None, L=13):
    """A quay lamp; the snow or boards under it warm; `sea`: the water's height, for its reflection."""
    cyl(M, x, y, z, z + h, .07, '#2c3438', seg(lod, 6, 5, 3), .05); bar(M, (x, y, z + h - .1), (x, y + arm, z + h + .1), .04, '#2c3438', 4); bx(M, x - .22, x + .22, y + arm - .25, y + arm + .25, z + h + .02, z + h + .16, '#2c3438'); glow(x - .17, x + .17, y + arm - .2, y + arm + .2, z + h - .12, z + h + .02, '#ffe0a8')
    if sea is not None: speil(x, y + arm + .6, .75, L, sea, sd, '#ffd690')


def kasser(M, x, y, z, sd, n=6):
    """Fish boxes in leaning stacks, a float or two."""
    R = random.Random(sd)
    for k in range(n): a, b = x + (k % 3) * .95, y + (k // 3) * .7; [bx(M, a - .4 + R.uniform(-.06, .06), a + .4, b - .28, b + .28, z + .32 * q, z + .32 * q + .28, ('#2f6f9a', '#d8dde0', '#c86a3a', '#3f8f7a')[(k + sd) % 4]) for q in range(1 + (k * 7 + sd) % 4)]
    dome(M, x - .8, y, z, [(.14, 0), (.32, .22), (.2, .5), (0, .6)], '#e0662e', 6)


def baat(M, x, y, yaw, z, lod, c='#2f6f86', sd=1, L=9.5):
    """A coast boat at her berth: sheer hull, white wheelhouse aft with lit panes, mast, boom and a masthead lamp, snow on her roof."""
    def b(S):
        ES.hull(S, 0, 0, -.15, L, 3.2, 1.6, HVT, c, n=seg(lod, 9, 7, 5)); bx(S, -1.05, 1.05, -L * .32, -L * .02, 1.0, 3.4, HVT); bx(S, -1.2, 1.2, -L * .34, L * .01, 3.4, 3.56, SNO); bx(S, -1.5, 1.5, -.5, .0, 1.55, 1.7, c)
        glow(-.85, .85, -L * .02, -L * .02 + .04, 2.35, 3.1, LYS); [glow(*sorted((s * 1.05, s * 1.09)), -L * .28, -L * .06, 2.35, 3.05, LYS) for s in (1, -1)]
        bar(S, (0, -L * .1, 3.5), (0, -L * .1, 6.8), .07, HVT, 4); bar(S, (0, L * .22, 1.3), (0, L * .22, 4.6), .06, OKR, 4); bar(S, (0, -L * .1, 4.4), (0, L * .3, 4.9), .05, OKR, 4); glow(-.14, .14, -L * .1 - .14, -L * .1 + .14, 6.75, 7.05, '#fff1c4')
        if lod < 2: bar(S, (0, -L * .1, 6.6), (0, L * .49, 2.1), .02, NAT, 3); bar(S, (0, -L * .1, 6.6), (0, -L * .48, 2.0), .02, NAT, 3); kasser(S, -.7, L * .12, .95, sd, 3)
    S, g = part(b); turn(M, S, x, y, yaw, z, g)


def vik(lod, name_, walls, sd, big):
    """A fishing village's water front, 46 m along x: cabins on piles round a boarded quay, no two alike or in line, a store house, boats alongside, lamps; every light broken up on the water."""
    M = K.Mesh(f'{name_}-{lod}'); R = random.Random(sd); z = 1.25; sea = -.32
    dekk(M, -22, 14, 3.2, 6.4, z, lod, sd); dekk(M, 12, 23, -1, 2.4, z, lod, sd + 1); dekk(M, -23.5, -20.5, 3.2, 13.5, z, lod, sd + 2, .3)
    for x, y, yaw, W, L, H, rise, n, w in ((-17.6, -1.6, .05, 5.8, 8, 2.6, 2.2, 2, 0), (-9.6, -2.6, -.07, 6.6, 9.5, 2.9, 2.6, 2, 1), (-1.9, -1.2, .1, 5.4, 7.6, 2.5, 2.1, 1, 2), (5.4, -2.2, -.04, 6.0, 8.6, 2.7, 2.3, 2, 3), (17.6, -6.3, -.16, 6.4, 9, 2.8, 2.5, 2, 4), (-13.4, -13.2, .22, 6.2, 8, 2.8, 2.4, 2, 5), (3.0, -13.8, -.2, 6.6, 8.6, 2.9, 2.5, 2, 6)):
        S, g = part(hytta, W, L, H, walls[w], min(2, lod + (w > 4)), rise, n, w < 5, 1.5 if w < 5 else 0, sd + w, z0=1.25 if w < 5 else 2.4 + w * .25); turn(M, S, x, y, yaw, 0, g)
        if w < 5: [speil(x + o, 8 + (w == 2) * 1.2 if x < 12 else 3.4, .9, R.uniform(8, 14), sea, sd * 9 + w * 3 + i) for i, o in enumerate((-W * .28, W * .3))]
    if big:   # the store house on its own quay, three floors
        def b(S): clad(S, -5, 5, -4.5, 4.5, 1.25, 8.2, walls[0], lod, .55); gable(S, -5, 5, -4.5, 4.5, 8.2, 3.4, .45, SNO, walls[0], 'x'); [vindu(S, x, 4.5, q, 1, 1.25, lod, lit=(x + q) % 2 < 1.2) for x in (-3.4, 3.4) for q in (2.2, 5.2)]; bx(S, -1.5, 1.5, 4.5, 4.56, 1.25, 4.3, HVT); glow(-1.3, 1.3, 4.56, 4.6, 1.3, 4.1, LYS); vindu(S, 0, 4.5, 5.4, 1.2, 1.5, lod); [vindu(S, y, q * 5, z, .95, 1.15, lod, q, 'y', (y + z + q) % 3 < 1.6) for q in (1, -1) for y in (-2.2, 1.8) for z in (2.3, 5.2)]; bar(S, (0, 4, 9.6), (0, 6.8, 9.6), .12, TRE_D, 4); [bx(S, a - .12, a + .12, 4.4, 4.62, 1.25, 8.2, HVT) for a in (-5, 5)]; [cyl(S, a, b, -4.2, 1.2, .18, NAT, seg(lod, 6, 4, 3)) for a in (-4.5, 0, 4.5) for b in (-4, 4)]
        S, g = part(b); turn(M, S, 30.5, -3.2, -.12, 0, g); dekk(M, 23, 36, 1.2, 4.4, z, lod, sd + 5, .35); [speil(30.5 + o, 5, 1.3, 15, sea, sd + 40 + o) for o in (-3.4, 0, 3.4)]
    for k, (x, y) in enumerate(((-12.6, 6.1), (9.2, 6.1), (-21.9, 13.2), (21, 2.1))): lampe(M, x, y, z, lod, 4.1 + k * .1, .9, sd + k, sea)
    baat(M, -5, 9.6, math.pi / 2 + .04, -.3, lod, ('#2f6f86', '#b03a2c')[sd % 2], sd); baat(M, -18.2, 11, .08, -.3, min(2, lod + 1), '#3f5f52', sd + 1, 7.6); kasser(M, -16, 4.2, z, sd); kasser(M, 2.2, 4.3, z, sd + 1); kasser(M, 14.5, .4, z, sd + 2, 4)
    if lod < 2:
        for k in range(11): x = -21 + 3.3 * k; cyl(M, x, 6.2, -4.2, z + .6, .15, NAT, seg(lod, 6, 4, 3)); k % 3 == 0 and cyl(M, x, 6.2, z + .6, z + .7, .2, SNO, 5)
        for k in range(3): cyl(M, -23.2, 4.5 + 4.2 * k, -4.2, z + .6, .15, NAT, 5); cyl(M, -20.8, 4.5 + 4.2 * k, -4.2, z + .6, .15, NAT, 5)
    return M
def rorbuvik(lod): return vik(lod, 'rorbuvik', (ROD_N, '#a5342a', '#b5402f', ROD_N, '#9a3026', '#a5342a', HVT), 3, True)
def gulvik(lod): return vik(lod, 'gulvik', (GUL, '#d89f3a', '#e6b24c', '#d49a34', GUL, '#e0a83e', ROD_N), 6, False)


def snowhjell(lod):
    """A drying ground in the cod season: two long A-frame racks, 24 m of poles in five tiers hung thick with split cod, a lamp on its pole, trodden snow and a sled of fish between them."""
    M = K.Mesh(f'snowhjell-{lod}'); R = random.Random(8); n = (44, 20, 9)[lod]; P = '#a89d88'
    for Y in (-5.2, 5.2):
        for k in range(7 if lod < 2 else 4): x = -12 + 24 * k / (6 if lod < 2 else 3); [bar(M, (x, Y + s * 3.4, -.8), (x + .1, Y - s * .25, 7.1), .1, P, 4) for s in (-1, 1)]
        for q, z in ((2.65, 1.9), (1.95, 3.3), (1.35, 4.6), (.7, 5.8)):
            for s in (-1, 1):
                y = Y + s * q * .92; bar(M, (-12.8, y, z), (12.8, y, z), .06, P, 3 if lod else 4)
                for k in range(n):
                    if R.random() < .07: continue
                    x = -12.3 + 24.6 * (k + .5) / n; l = R.uniform(.85, 1.15); w = 24.6 / n * .4; c = shade(('#d9cba4', '#c9b88e', '#e6dcbc', '#b5a47c')[R.randrange(4)], R.uniform(.9, 1.1)); t = [(x, y, z), (x - w, y + R.uniform(-.1, .1), z - l * .72), (x, y, z - l), (x + w, y, z - l * .72)]; M.face(t, c); M.face(t[::-1], shade(c, .9))
        bar(M, (-12.8, Y, 7.0), (12.8, Y, 7.0), .08, P, 4); lod < 1 and [bar(M, (-12.8 + 25.6 * k / 18, Y, 7.1), (-12.8 + 25.6 * (k + 1) / 18, Y, 7.1), .1, SNO, 4) for k in range(18) if k % 5]
    lampe(M, 0, -.4, -.6, lod, 5.6, .6); kasser(M, -3, .3, .05, 4)
    return M


def snowberg(lod, sd=5, e=((0, 0, 6.5, 3.4, 2.5), (4.8, 1.2, 3.4, 2.4, 1.5), (-5.2, -.8, 3, 2, 1.1)), sea=False, nm='snowberg'):
    """A back of dark gneiss breaking through the snow: wind-bared on its steep sides, snow lying on every ledge and shoulder (sea: tide-black below, ice along the waterline)."""
    M = K.Mesh(f'{nm}-{lod}'); N = noise(sd); R = random.Random(sd); x0, x1 = min(a - w for a, _, w, *_ in e) - .6, max(a + w for a, _, w, *_ in e) + .6; y0, y1 = min(b - d for _, b, _, d, _ in e) - .6, max(b + d for _, b, _, d, _ in e) + .6; st = (.62, 1.2, 2.2)[lod] * (1.5 if sea else 1); nx, ny = max(5, round((x1 - x0) / st)), max(4, round((y1 - y0) / st)); low = -2.2 if sea else -.9
    def top(x, y): z = max(h * (1 - min(1.7, math.hypot((x - a) / w, (y - b) / d)) ** 2.1) for a, b, w, d, h in e); z += (.5 + .12 * z) * (N(x * .55 + 9, y * .7 + 2) - .5) * 1.5 + .25 * (N(x * 1.7, y * 1.9) - .5); q = max(0, z) / .7; return max(low, (.55 * q + .45 * (math.floor(q) + min(1, (q - math.floor(q)) * 2.6))) * .7 if z > 0 else z * 1.6)
    P = [[(x := x0 + (x1 - x0) * (i + (R.uniform(-.22, .22) if 0 < i < nx else 0)) / nx, y := y0 + (y1 - y0) * (j + (R.uniform(-.22, .22) if 0 < j < ny else 0)) / ny, top(x, y)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]
            for t in (((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))):
                a, b, c = [q[k] for k in t]
                if max(a[2], b[2], c[2]) < (low + .05 if sea else -.35): continue
                u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); up = n[2] / (math.sqrt(sum(k * k for k in n)) or 1); x, y, z = [(a[k] + b[k] + c[k]) / 3 for k in range(3)]; w = N(x * .9 + 3, y * .9 + 11)
                if sea and z < .45: col = ('#2a3034', '#343a3c')[R.randrange(2)] if z < .2 else shade('#c4d6e4', .85 + .15 * w)
                elif up > .8 - .16 * w: col = shade(SNO, .93 + .07 * w)
                else: col = shade(('#5c6169', '#686c72', '#53585f', '#6f706f')[int(N(x * .5 + 30, y * .6) * 3.99)], .85 + .35 * w)
                M.face([a, b, c], col)
    return M
def snowbergb(lod): return snowberg(lod, 17, ((0, 0, 3.4, 2.2, 1.5), (2.6, -1, 2, 1.5, .9)), nm='snowbergb')
def holmsno(lod): return snowberg(lod, 23, ((0, 0, 15, 7, 4.6), (12, 3, 8, 5, 3), (-13, -3, 8, 4.6, 2.4)), True, 'holmsno')


def broyte(lod, sd=4, L=12.0, ende=False):
    """What the plough leaves: 12 m of bank along x, knee to waist high, steep toward the road (+Y), softly lumped (its normals are smoothed: surfaces())."""
    M = K.Mesh(f'broyte-{lod}'); N = noise(sd); n = (20, 9, 3)[lod]; pr = ((1.5, -.3), (1.02, .1), (.72, .5), (.2, .72), (-.45, .6), (-1.2, .2), (-2.1, -.3)) if lod < 2 else ((1.4, -.3), (.3, .7), (-2.0, -.3)); V = []
    for k in range(n + 1):   # (every piece ends in the same low profile, so that a row of them runs on unbroken; `ende` runs out to nothing both ways)
        x = -L / 2 + L * k / n; e = min(1, 3.5 * min(k / n, 1 - k / n)); f = (math.sin(math.pi * k / n) ** .7 if ende else 1); h = f * (.5 + e * (.42 * N(x * .5 + 20, 3) - .08)); V.append([(x, y * (.45 + .55 * f) + e * .4 * (N(x * .8, j * .9 + 5) - .5), (z * h if z > 0 else z) - .12 * (1 - f) + e * f * (.16 * (N(x * 1.3 + 8, j * 1.1) - .5) if 0 < j < len(pr) - 1 else 0)) for j, (y, z) in enumerate(pr)])
    for a, b in zip(V, V[1:]):
        for j in range(len(pr) - 1): c = shade(SNO, .97 if j == 0 else 1); M.face([a[j], a[j + 1], b[j + 1]], c); M.face([a[j], b[j + 1], b[j]], c)
    return M
def broyteb(lod): M = broyte(lod, 9, ende=True); M.name = f'broyteb-{lod}'; return M


def snowgard(lod):
    """A coast farm under the mountain: a white house with every other window lit, the red barn at an angle, a store house, the yard ploughed and lamp-lit, banks of snow round it."""
    M = K.Mesh(f'snowgard-{lod}'); l2 = min(2, lod + 1)
    def h(S):
        X, Y, H = 6.5, 3.6, 5.0; bx(S, -X - .1, X + .1, -Y - .1, Y + .1, -2, .5, GNE_D); clad(S, -X, X, -Y, Y, .5, H, HVT, lod, .5); gable(S, -X, X, -Y, Y, H, 3.2, .45, SNO, HVT, 'x')
        for i, x in enumerate((-5, -2.7, 2.7, 5)): [vindu(S, x, Y, z, 1, 1.25, lod, lit=(i + (z > 2)) % 3 != 1, frame='#3f5a6a') for z in (1.3, 3.3)]; [vindu(S, x, -Y, z, 1, 1.25, l2, -1, lit=(i + (z > 2)) % 2 == 0, frame='#3f5a6a') for z in (1.3, 3.3)]
        for s in (1, -1): [vindu(S, y, s * X, z, .95, 1.2, l2, s, 'y', lit=(y > 0) == (s > 0), frame='#3f5a6a') for y in (-1.7, 1.7) for z in (1.3, 3.3)]; vindu(S, 0, s * X, 5.6, .8, 1, l2, s, 'y', frame='#3f5a6a')
        bx(S, -1.4, 1.4, Y, Y + 1.8, -1.5, .5, GNE_D); clad(S, -1.2, 1.2, Y, Y + 1.5, .5, 2.9, HVT, l2); snotak(S, -1.2, 1.2, Y - .5, Y + 1.5, 2.9, 1.1, HVT, .3); bx(S, -.5, .5, Y + 1.5, Y + 1.56, .5, 2.6, '#3f5a6a'); glow(.62, .84, Y + 1.5, Y + 1.66, 2.2, 2.5, '#ffe0a8'); pipe(S, 2.2, 0, H + 2.6, H + 4.2)
    def f(S):
        X, Y, H = 8.5, 4.5, 5.2; bx(S, -X, X, -Y, Y, -2, 1.5, GNE_D); clad(S, -X - .06, X + .06, -Y - .06, Y + .06, 1.5, H, ROD, lod, .55); gable(S, -X, X, -Y, Y, H, 4, .5, SNO, ROD, 'x'); bx(S, -1.9, 1.9, Y + .06, Y + .13, .2, 4.3, HVT); bx(S, -1.7, 1.7, Y + .13, Y + .16, .2, 4.1, ROD_D); [vindu(S, x, Y + .06, 2.2, 1.1, .85, l2, lit=x > 0) for x in (-6.5, -4, 4, 6.5)]; [vindu(S, 0, s * (X + .06), 5.6, 1, 1.1, l2, s, 'y', False) for s in (1, -1)]; [bx(S, s * X - .12, s * X + .12, Y - .1, Y + .12, 1.5, H, HVT) for s in (1, -1)]
    for fn, x, y, yaw in ((h, -8, 0, .06), (f, 11, -6.5, -.5)): S, g = part(fn); turn(M, S, x, y, yaw, 0, g)
    S, g = part(hytta, 4, 4.6, 2.3, OKR, l2, 1.6, 1, False, 0, 2, False, .4); turn(M, S, -19.5, -4, .3, 0, g); lampe(M, 1.6, 5, -.5, lod, 5, .8)
    return M


def snowis(lod):
    """A frozen seep on the rock above the road, 17 m long: dark stepped gneiss, snow on its ledges, curtains of blue-white ice hung down it."""
    M = K.Mesh(f'snowis-{lod}'); N = noise(61); R = random.Random(61); nx, nz = ((26, 9), (13, 5), (7, 3))[lod]; H = lambda x: max(1.2, (6.8 - .055 * x * x) * (.8 + .45 * N(x * .3 + 5, 2)))
    def at(x, t): z = -1 + (H(x) + 1) * t; y = 1.6 - 2.9 * t + 1.3 * (N(x * .55, t * 4 + 3) - .5) - (math.floor(t * 4) * .32 if t < 1 else 1.9); return (x, y, z)
    G0 = [[at(-8.6 + 17.2 * i / nx, j / nz) for j in range(nz + 1)] + [(-8.6 + 17.2 * i / nx, -6.5, H(-8.6 + 17.2 * i / nx) + .6)] for i in range(nx + 1)]
    for a, b in zip(G0, G0[1:]):
        for j in range(nz + 1):
            for q in ([a[j], a[j + 1], b[j + 1]], [a[j], b[j + 1], b[j]]):
                u, v = [q[1][k] - q[0][k] for k in range(3)], [q[2][k] - q[0][k] for k in range(3)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); up = abs(n[2]) / (math.sqrt(sum(k * k for k in n)) or 1); x, z = q[0][0], q[0][2]
                M.face(q, SNO if j == nz or up > .62 else shade(('#5c6470', '#687080', '#525a66')[int(N(x * .6 + 30, z * .7) * 2.99)], .9 + .3 * N(x, z * 1.3)))
    for c, w, top in ((-5.6, 1.5, .7), (-2.1, 2.1, .95), (1.9, 1.3, .8), (5.0, 1.9, .75)):
        for k in range((9, 5, 2)[lod]):
            x = c + w * (2 * (k + .5) / (9, 5, 2)[lod] - 1) + R.uniform(-.12, .12); e = 1 - .55 * abs((x - c) / w) ** 2; t = top * R.uniform(.82, 1); z1 = -1 + (H(x) + 1) * t; z0 = z1 - (z1 + .4) * e * R.uniform(.72, 1.05); r = w / (9, 5, 2)[lod] * R.uniform(1.0, 1.45); _, y, _ = at(x, t); col = ('#a9d3ee', '#c9e6f6', '#8fc4e4', '#dff1fa')[R.randrange(4)]; g = seg(lod, 6, 5, 4); m = z0 + (z1 - z0) * .55; _, y2, _ = at(x, max(0, (m + 1) / (H(x) + 1))); T = G if k % 3 == 1 and G is not None else M; col = '#3a5a76' if T is G else col; cyl(T, x, max(y, y2) + .05, m, z1, r * .95, col, g, r * .6); cyl(T, x, max(y, y2) + .12, z0, m, r * (.25 if z0 > .4 else 1.35), shade(col, 1.04), g, r * .95)
    return M


def snowbjork(lod):
    """Seven mountain birches in the lee of a bank, bare and rimed: white stems, dark at the forks, twigs furred with frost."""
    M = K.Mesh(f'snowbjork-{lod}'); R = random.Random(12)
    for x, y, h in ((-6.2, .6, 5.2), (-4.1, -1.7, 6.4), (-1.6, .9, 5.8), (.7, -1.4, 7.2), (2.9, .7, 5.4), (4.9, -1.1, 6.6), (6.8, .8, 4.8)):
        lx = R.uniform(-.5, .5); top = (x + lx, y, h); bar(M, (x, y, -.5), (x + lx * .4, y, h * .5), .13, '#dfe3e4', seg(lod, 6, 4, 3)); bar(M, (x + lx * .4, y, h * .5), top, .08, '#cfd6da', seg(lod, 5, 3, 3))
        for k in range((11, 8, 5)[lod]):
            t = .25 + .68 * k / (11, 8, 5)[lod]; a = k * 2.4 + x; l = h * .36 * (1.15 - t); b = (x + lx * t, y, h * t); e = (b[0] + math.cos(a) * l, b[1] + math.sin(a) * l, b[2] + l * .95); bar(M, b, e, .045, '#59525a', 3)
            for q in range((4, 2, 1)[lod]): u = .4 + .6 * (q + .5) / (4, 2, 1)[lod]; m = [b[i] + (e[i] - b[i]) * u for i in range(3)]; d = a + (1, -1)[q % 2] * .9; f = l * .42; bar(M, m, (m[0] + math.cos(d) * f, m[1] + math.sin(d) * f, m[2] + f * .75), (.035, .05, .07)[lod], ('#dfeaf4', '#eef5fb')[q % 2], 3)
    return M


def snowplog(lod):
    """The plough waiting in a lay-by: an orange lorry, its blade down, cab lit, the amber beacon going, sand in the back."""
    M = K.Mesh(f'snowplog-{lod}'); O, OD = '#e8791e', '#b85a14'; bx(M, -1.25, 1.25, -4.2, 3.0, .75, 1.05, '#2b3038'); bx(M, -1.25, 1.25, 1.1, 3.4, 1.0, 2.2, O); bx(M, -1.2, 1.2, 1.1, 3.1, 2.2, 3.25, O); bx(M, -1.25, 1.25, 1.0, 3.2, 3.25, 3.4, SNO); glow(-1.05, 1.05, 3.1, 3.13, 2.3, 3.1, '#e8b870'); [glow(*sorted((q * 1.2, q * 1.23)), 1.5, 2.8, 2.35, 3.05, '#e8b870') for q in (1, -1)]
    bx(M, -1.25, 1.25, -4.2, .8, 1.05, 2.5, OD); bx(M, -1.15, 1.15, -4.0, .6, 2.5, 2.75, '#8a7a62'); [bx(M, q * 1.26 - .02, q * 1.26 + .02, -4.1, .7, 1.5, 1.7, HVT) for q in (1, -1)]; cyl(M, 0, 2, 3.4, 3.5, .16, '#2b3038', 6); cyl(G or M, 0, 2, 3.5, 3.78, .15, '#ff9a1e', 6); [glow(x - .2, x + .2, 3.4, 3.44, 1.35, 1.65, '#fff0c8') for x in (-.85, .85)]; [glow(x - .13, x + .13, -4.24, -4.2, 1.2, 1.4, '#d83a2a') for x in (-1, 1)]
    for x in (-1.05, 1.05): [cyl_x(M, x, y, .52, .52, .36, '#1c1f24', seg(lod, 12, 8, 6)) for y in (2.2, -2.2, -3.4)]
    q = [(-1.9, 4.9, .05), (1.9, 4.1, .05), (1.9, 4.45, 1.35), (-1.9, 5.25, 1.45)]; M.face(q, O); M.face(q[::-1], '#e9e4d8'); [bar(M, (x, 3.4, .9), (x, 4.5, .7), .09, '#2b3038', 4) for x in (-.6, .6)]; dome(M, -2.6, 5.4, -.2, [(1.1, 0), (.9, .5), (0, .9)], SNO, 7); return M


def snownaust(lod):
    """A pair of boathouses at the tide: red and tarred, snow to the eaves, one open and lit with a boat on its slip, a lamp at the corner."""
    M = K.Mesh(f'snownaust-{lod}')
    for x, c, h, o in ((-3.6, '#b03a2c', 3.0, 1), (3.4, '#7a6a58', 2.7, 0)):
        bx(M, x - 2.7, x + 2.7, -5, 4, -2.5, .25, GNE_D); clad(M, x - 2.6, x + 2.6, -5, 4, .25, h, c, lod, .42); snotak(M, x - 2.6, x + 2.6, -5, 4, h, 2.3, c); bx(M, x - 1.75, x + 1.75, 4, 4.07, .2, 2.75, HVT)
        if o: glow(x - 1.55, x + 1.55, 4.07, 4.1, .25, 2.6, '#c98a44'); [bx(M, x + q * 1.65, x + q * 1.78, 4, 5.6, .25, 2.6, shade(c, .85)) for q in (1, -1)]; ES.hull(M, x, 6.2, .1, 5.2, 1.6, .75, HVT, TRE_L, n=seg(lod, 9, 6, 5)); speil(x, 10.5, 2, 9, -.45, 3, '#d99a50')
        else: bx(M, x - 1.55, x + 1.55, 4.07, 4.1, .25, 2.6, shade(c, .7)); bx(M, x - .05, x + .05, 4.1, 4.14, .25, 2.6, HVT)
        vindu(M, x, 4, h + .5, .7, .8, lod, lit=bool(o)); [bar(M, (x + q * .8, 4, .1), (x + q * .8, 11, -1.6), .1, TRE_D, 4) for q in (1, -1)]; vindu(M, -1, x + (1 if x > 0 else -1) * 2.6, 1.3, .9, .9, lod, 1 if x > 0 else -1, 'y')
    lampe(M, 0, 4.3, -.2, lod, 4.4, .8, 4); kasser(M, 6.9, 2.4, .1, 3, 4); return M


def stikk(lod): M = K.Mesh(f'stikk-{lod}'); cyl(M, 0, 0, -.3, 2.3, .035, '#c8382a', (5, 3, 3)[lod], .028); lod < 1 and bx(M, -.045, .045, -.045, .045, 1.75, 1.95, '#f4f7fa'); return M


def snowport(lod):
    """The mouth of an avalanche gallery: a concrete front with its arch (9.8 m wide), a lamp over it, a metre of snow on its brow, and on the hill's side (−X) rock and snow falling to the road's edge."""
    M = K.Mesh(f'snowport-{lod}'); C = ('#9aa2ad', '#a4acb6', '#929aa6'); A = [(4.9 * math.cos(math.pi - math.pi * k / 12), 3.1 + 3.95 * math.sin(math.pi * k / 12)) for k in range(13)]; A = [(-4.9, -.8)] + A + [(4.9, -.8)]; T = 9.3
    for (a, b), (c, d) in zip(A, A[1:]):
        if abs(a - c) < .01: continue
        M.face([(c, 0, d), (a, 0, b), (a, 0, T), (c, 0, T)], C[int(abs(a) * 1.7) % 3]); M.face([(a, 0, b), (c, 0, d), (c, -1.4, d), (a, -1.4, b)], '#b4bac2')
    for q in (1, -1):
        for j in range(5): z0, z1 = -3 + 12.3 * j / 5, -3 + 12.3 * (j + 1) / 5; bx(M, q * 4.9, q * (7.4 if q > 0 else 8.6), -1.4, .0, z0, z1, C[(j + (q > 0)) % 3])
        bx(M, q * 4.9, q * 5.35, 0, .22, -1, 3.1, '#c2c8cf')
    for (a, b), (c, d) in zip(A[1:-1], A[2:-1]): e = lambda x, z: (x * 1.09, .22, 3.1 + (z - 3.1) * 1.115); M.face([(c, .22, d), (a, .22, b), e(a, b), e(c, d)], '#c2c8cf'); M.face([e(a, b), (e(a, b)[0], 0, e(a, b)[2]), (e(c, d)[0], 0, e(c, d)[2]), e(c, d)][::-1], '#aab1ba')
    n = seg(lod, 12, 8, 4); N = noise(77)
    for k in range(n): a, b = -8.8 + 16.6 * k / n, -8.8 + 16.6 * (k + 1) / n; f = lambda x: T + .75 + .5 * N(x * .5, 4); P = [[(x, .35, T - .1 - .3 * N(x * 2, 1)), (x, .25, f(x) - .25), (x, -.6, f(x)), (x, -5, f(x) + .8)] for x in (a, b)]; [M.face([P[0][j], P[1][j], P[1][j + 1], P[0][j + 1]][::-1], SNO) for j in range(3)]
    glow(-1.1, 1.1, .3, .5, 8.1, 8.3, '#ffe0a8'); bx(M, -1.2, 1.2, 0, .55, 8.3, 8.42, '#2c3438')
    nx, ny = ((20, 12), (10, 7), (6, 4))[lod]; hh = lambda x: 9.0 + .78 * (x - 5); V = []
    for i in range(nx + 1):
        x = 8.0 + 27 * i / nx; V.append([])
        for j in range(ny + 1): t = j / ny; h = hh(x); V[-1].append((-(x + 1.0 * (N(x * .4, j * .8) - .5)), -.8 + (4.5 + .42 * h) * t + .8 * (N(x * .5 + 9, j) - .5), h * (1 - t) ** 1.25 + (1.6 * (N(x * .45 + 3, j * .9 + 8) - .5) if j < ny else -2.5)))
    for a, b in zip(V, V[1:]):
        for j in range(ny):
            for q in ([a[j], a[j + 1], b[j + 1]], [a[j], b[j + 1], b[j]]):
                u, v = [q[1][k] - q[0][k] for k in range(3)], [q[2][k] - q[0][k] for k in range(3)]; m = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); up = m[2] / (math.sqrt(sum(k * k for k in m)) or 1); q = q if up >= 0 else q[::-1]; w = N(q[0][0] * .5 + 60, q[0][2] * .5); M.face(q, shade(SNO, .95 + .05 * w) if abs(up) > .5 + .25 * w else shade('#646c78', .85 + .35 * w))
    return M


ALL = [bil, bilb, bobil, flagg, postkasse, benk, vaffel, hus, husb, husc, naust, sau]
KITS = {'atlanter': [f for f in ALL if f not in (hus, husb, husc, naust, bilb)] + [stabbur, fyr, brenning, skoyte, laan, laanb, fjos, hustadkyrkje, steingard, baller, traktor, svarock, skjerrock, skjerrockb,
                     sjohus, naustrad, robat, kolonne, kapitel, eldhus, svevesti, fiskebru, fiskebrub, haholmen],
        'troll': [f for f in ALL if f not in (hus, husb, husc, naust)] + [stabbur, skigard, troll, senter, plattform, varde, skilt, tog, laan, fjos, steingard, baller, mur, murb, murc, murlinje, bergvegg, ur, urb, bispen, kongen, trolltind, stigbru, tunet, hytterad, telt, tindesenter, stasjon],
        'geiranger': ALL + [stabbur, skigard, cruise, ferje, hotell, atte, bom, skywalk, hytte, varde, snokant, tind, skoyteb],
        'lofoten': [f for f in ALL if f not in (sau, bobil, benk, hus, husb, husc, naust)] + [kyrkje, rorbu, rorbub, sjark, sjarkb, snomann, spark, lykt, baal, skoyte, rorbuvik, gulvik, snowhjell, snowberg, snowbergb, holmsno, broyte, broyteb, snowgard, snowis, snowbjork, snowplog, snownaust, stikk, snowport, fyr]}



WOODEN = ('laan', 'laanb', 'fjos', 'hustadkyrkje', 'sjohus', 'naustrad', 'eldhus', 'haholmen', 'stasjon', 'tunet', 'hytterad')
BARE = ('rorbuvik', 'gulvik', 'snowhjell', 'snowberg', 'snowbergb', 'holmsno', 'broyte', 'broyteb', 'snowgard', 'snowis', 'snowbjork', 'snowplog', 'snownaust', 'stikk', 'snowport', 'rorbu', 'rorbub', 'sjark', 'sjarkb', 'snomann', 'mur', 'murlinje', 'murb', 'murc', 'bergvegg', 'bergveggb', 'ur', 'urb', 'bispen', 'kongen', 'trolltind', 'stigbru', 'senter', 'plattform', 'troll', 'telt', 'tindesenter', 'varde', 'skilt', 'tog', 'skigard', 'svarock', 'skjerrock', 'skjerrockb', 'kolonne', 'kapitel', 'brenning', 'robat', 'baller', 'traktor', 'skoyte', 'skoyteb', 'svevesti', 'fiskebru', 'fiskebrub', 'steingard', 'gravlund')   # rock, marble, paint, steel: no building texture

# (the Atlantic Road's kinds in two levels, not three: every level of every kind is a draw call wherever on the route one is in view; from 180 m out
#  the coarsest stands, and what is only ever seen close has one)
LEVELS = {k: (0,) for k in ('postkasse', 'benk', 'eldhus', 'vaffel', 'flagg', 'robat', 'fiskebrub', 'bispen', 'kongen', 'trolltind', 'skilt', 'telt', 'tog')}
LEAN = ('atlanter', 'troll', 'lofoten')


def surfaces(path):
    """The surfaces of the boarded houses [18 Dec 2026]: a kit that names none has them guessed (city/kit-place.js autoTrim), and white boards were drawn as
    stained plaster. Here roofs are slate or tile, the stone feet rough stone, the boards plain paint. One byte a corner, `osTrim`: cell | stain << 4."""
    import base64, json, struct
    f = os.path.join(K.ROOT, path); d = json.load(open(f)); sc = d['positionScale']
    if 'no_murlinje-lod1' in d['assets']: d['assets']['no_murlinje-lod2'] = d['assets'].pop('no_murlinje-lod1')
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
    for nm, a in d['assets'].items():   # snow lies soft: banks smooth, rock only across its gentle edges (a face's normal averaged with its neighbours' within the angle)
        lim = {'broyte': -1, 'broyteb': -1, 'snowberg': .72, 'snowbergb': .72, 'holmsno': .72, 'snowis': .8, 'snowport': .75}.get(nm.removeprefix('no_').split('-')[0])
        if lim is None: continue
        raw = base64.b64decode(a['position']); P = struct.unpack(f'<{len(raw) // 2}h', raw); V = [P[i:i + 3] for i in range(0, len(P), 3)]; F, at = [], {}
        for t in range(0, len(V), 3):
            p, q, r = V[t:t + 3]; u, v = [q[i] - p[i] for i in range(3)], [r[i] - p[i] for i in range(3)]; F.append((u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])); [at.setdefault(V[t + i], []).append(t // 3) for i in range(3)]
        U = [tuple(x / (math.sqrt(sum(y * y for y in n)) or 1) for x in n) for n in F]; out = bytearray()
        for i, v in enumerate(V): n0 = U[i // 3]; w = [F[k] for k in at[v] if sum(x * y for x, y in zip(U[k], n0)) > lim]; n = [sum(x[j] for x in w) for j in range(3)]; l = math.sqrt(sum(x * x for x in n)) or 1; out += struct.pack('3b', *(round(127 * x / l) for x in n))
        a['normal'] = base64.b64encode(bytes(out)).decode()
    json.dump(d, open(f, 'w'), separators=(',', ':'))


def main():
    global G
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f in fns:
            lods = []
            for l in (LEVELS.get(f.__name__, (0, 2)) if kit in LEAN else (0, 1, 2)):
                G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = G
            assets[f'no_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'no_{f.__name__}-glow'] = ([g.obj()],)
        G = None
        K.export_lods(f'models/norge/{kit}.json', assets, scale=50, note=f'The Norway row ({kit}) — tools/blender/norge/norge.py')
        if kit in LEAN: surfaces(f'models/norge/{kit}.json')


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()

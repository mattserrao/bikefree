"""The Switzerland and Austria row's Blender kits (models/alpen/gotthard.json, furka.json, glockner.json, lavaux.json: a route loads only its own).
[alps, 17 Dec 2026]

Built on the Norway, New Zealand, Japan and Spain kits' helpers (kitlib: Z up, metres, real scale, vertex colours, three explicit LODs) and placed
by tools/alps_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y. Lit parts: `<name>-glow`.

  Everywhere   al_bil, al_bilb, al_bobil, al_motorrad (parked), al_flaggch, al_flaggat (flags), al_benk, al_brunnen (a hollowed-log trough), al_zaun
               (6 m of rail fence), al_chalet, al_chaletb (timber houses), al_stadel (a barn on staddle stones), al_kapelle (a white chapel), al_stand
               (a cheese-and-sausage stall), al_steinmann (cairns), al_tind (a crag), al_alphorn (three players), al_bus (a yellow mountain bus),
               al_holz (a stack of logs)
  Gotthard     al_ospizio (the old hospice on the pass), al_rustico (a Ticino stone house), al_wehrstein (6 m of granite kerb posts), al_kutsche (the
               mail coach and its horses), al_madonna (a wayside shrine), al_geroell (a boulder field)
  Furka        al_belvedere (the hotel in the hairpin), al_grandhotel (the hotel at Gletsch), al_dampfbahn (a steam rack train), al_eistor (the ice
               grotto's mouth), al_marmot (marmots)
  Glockner     al_maut (the toll gate), al_gasthof (a mountain inn), al_edelweiss (the hut and tower at the top), al_fraese (a snow blower),
               al_snokant (6 m of ploughed snow wall), al_kehre (a numbered bend stone)
  Lavaux       al_chillon (the castle in the lake), al_rebe, al_rebef (walled vine terraces, near and far), al_rebhaus (a winegrower's house), al_dampfer (a paddle steamer),
               al_segel (sailing boats), al_quai (6 m of balustrade with flowers), al_palace (a lakefront hotel), al_lampe (a quay lamp), al_zug (a red
               train), al_kirche (a village church), al_palme (a palm in a tub), al_pedalo (pedal boats at a jetty)

    python3 tools/blender/alpen/alpen.py [kit]        (a Python with the Blender module: pip install bpy)
"""
import math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B)
for d in ('norge', 'aotearoa', 'ellada', 'nippon', 'espana', 'france', 'italia'): sys.path.insert(0, os.path.join(B, d))
from france import K, bar, bx, cyl, gable, hip, dome, seg, DARK, GLASS, IRON
import espana as ES
import aotearoa as NZ
import norge as NO
from ellada import log, ring

WEI, WEI_D, HOLZ, HOLZ_D, HOLZ_L, ROT, ROT_D, GEL = '#f3efe4', '#d8d2c2', '#7a4e2e', '#5a3822', '#a8774a', '#c8322a', '#962420', '#f2c21e'
STE, STE_D, STE_L, DACH, DACH_D, GRU = '#8f8d86', '#73716b', '#adaaa1', '#6a5a4e', '#4e443c', '#3f6a44'
SNO, SNO_B, EIS, GOL, LYS = '#f3f7fb', '#dbe6f0', '#a9d4e4', '#d9b24a', '#ffd89a'
G = None


def glow(*a, **k): G is not None and bx(G, *a, **k)
def win(M, x, Y, z, w, h, lit=False, s=1, frame=WEI, shut=None):
    a = sorted((Y, Y + s * .06)); bx(M, x - w / 2 - .09, x + w / 2 + .09, *a, z - .09, z + h + .09, frame); b = sorted((Y + s * .06, Y + s * .09)); (glow if lit else lambda *q: bx(M, *q))(x - w / 2, x + w / 2, *b, z, z + h, LYS if lit else '#34444e'); c = sorted((Y + s * .09, Y + s * .105)); bx(M, x - .03, x + .03, *c, z, z + h, frame)
    if shut: [bx(M, *sorted((x + t * (w / 2 + .1), x + t * (w / 2 + .1 + w * .48))), *sorted((Y, Y + s * .08)), z - .05, z + h + .05, shut) for t in (-1, 1)]
def box_(M, x, Y, z, w, s=1): bx(M, x - w / 2, x + w / 2, *sorted((Y + s * .1, Y + s * .38)), z - .32, z - .1, HOLZ_D); [dome(M, x - w / 2 + w * (k + .5) / 4, Y + s * .24, z - .14, [(.16, 0), (.2, .1), (0, .24)], (ROT, '#e0586a', ROT, GRU)[k], 5) for k in range(4)]
def planks(M, x0, x1, Y, z0, z1, n, col, s=1): [bx(M, x0, x1, *sorted((Y, Y + s * .03)), z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * k / n + .04, col) for k in range(1, n)]


# ---------------------------------------------------------------- everywhere
def bil(lod): return ES.coche(lod, '#7a2a28')
def bilb(lod): return ES.coche(lod, '#c4cace')
def bobil(lod): return NZ.camper(lod)
def benk(lod): return NZ.picnic(lod)
def steinmann(lod): return NO.varde(lod)
def tind(lod): M = K.Mesh(f'tind-{lod}'); NZ.cragm(M, 15, 19, 10, 83, lod, ('#8f8b84', '#7c7973', '#a09c93')); return M


def flag(M, lod, paint, cross):
    """A flag on a 9 m white pole: `paint(i, j)` gives each cell's colour on a 16 x 12 grid."""
    cyl(M, 0, 0, 0, 9, .07, WEI, seg(lod, 8, 6, 4), .04); dome(M, 0, 0, 9, [(.09, 0), (.1, .08), (0, .18)], GOL, 6); L, H = cross; w = lambda x: .22 * math.sin(x * 2.2) * x / L; z0 = 8.8 - H; nx = (16, 16, 16)[lod]
    for i in range(nx):
        a, b = L * i / nx, L * (i + 1) / nx; r = []; j = 0
        while j < 12:
            c = paint(i, j); k = j
            while k < 12 and paint(i, k) == c: k += 1
            q = [(a + .06, w(a), z0 + j / 12 * H), (b + .06, w(b), z0 + j / 12 * H), (b + .06, w(b), z0 + k / 12 * H), (a + .06, w(a), z0 + k / 12 * H)]; M.face(q, c); M.face(q[::-1], c); j = k
    return M
def flaggch(lod): return flag(K.Mesh(f'flaggch-{lod}'), lod, lambda i, j: WEI if (3 <= i <= 12 and 5 <= j <= 6) or (6 <= i <= 9 and 2 <= j <= 9) else '#d8232a', (2.4, 2.4))
def flaggat(lod): return flag(K.Mesh(f'flaggat-{lod}'), lod, lambda i, j: WEI if 4 <= j <= 7 else '#c8102e', (3.2, 2.1))


def brunnen(lod): M = K.Mesh(f'brunnen-{lod}'); bx(M, -1.6, 1.6, -.45, .45, .15, .75, HOLZ); bx(M, -1.45, 1.45, -.32, .32, .6, .76, '#6fa8b8'); [bx(M, x - .15, x + .15, -.5, .5, 0, .2, STE_D) for x in (-1.1, 1.1)]; bx(M, -1.95, -1.6, -.18, .18, 0, 1.7, HOLZ_D); bar(M, (-1.7, 0, 1.25), (-1.05, 0, 1.15), .05, IRON, 5); bar(M, (-1.07, 0, 1.12), (-1.02, 0, .7), .03, '#cfe6ee', 4); gable(M, -2.1, -1.45, -.25, .25, 1.7, .2, .05, DACH, HOLZ_D, 'x'); return M
def zaun(lod): M = K.Mesh(f'zaun-{lod}'); [bx(M, x - .07, x + .07, -.07, .07, -.4, 1.15, HOLZ_D) for x in (-3, -1, 1)]; [bar(M, (-3.1, .1, z), (3.1, .1, z + .04), .06, (HOLZ_L, '#97846a')[k], (6, 5, 4)[lod]) for k, z in enumerate((.5, .95))]; return M
def holz(lod):
    M = K.Mesh(f'holz-{lod}'); n = seg(lod, 8, 6, 5)
    for r in range(4):
        for k in range(6 - r): y = -1.5 + .6 * k + .3 * r; a = (-2.6, y, .3 + .52 * r); bar(M, a, (2.6, y, .3 + .52 * r), .29, HOLZ_D, n); [M.face([(x, y + math.cos(t) * .27 * s, .3 + .52 * r + math.sin(t) * .27) for t in [math.tau * i / n for i in range(n)]], '#d4b284') for x, s in ((2.61, 1), (-2.61, -1))]
    return M


def chalet(lod, w=5, d=4.6, base=WEI, wood=HOLZ, shut=GRU):
    """A timber house on a white stone storey: wide eaves, a balcony with flowers, green shutters, a stone-weighted roof."""
    M = K.Mesh(f'chalet-{lod}'); bx(M, -w, w, -d, d, -1.2, 2.8, base); bx(M, -w - .05, w + .05, -d - .05, d + .05, 2.8, 6, wood); gable(M, -w - .05, w + .05, -d - .05, d + .05, 6, 2.6, 1.15, DACH, wood, 'y')
    Y = d + .05; bx(M, -w - .2, w + .2, d, d + 1.3, 2.85, 3, HOLZ_D); bx(M, -w - .2, w + .2, d + 1.22, d + 1.3, 3, 3.95, HOLZ_L); [bx(M, x - .08, x + .08, d + 1.14, d + 1.3, 2.9, 6.1, HOLZ_D) for x in (-w - .1, w + .1)]
    [win(M, x, Y, 3.5, 1, 1.25, k == 1, shut=shut) for k, x in enumerate((-w * .6, 0, w * .6))]; win(M, 0, Y, 6.5, 1, 1, True, shut=shut); [win(M, x, d, .9, 1, 1.2, True, shut=shut) for x in (-w * .6, w * .6)]; bx(M, -.55, .55, d, d + .08, 0, 2.2, HOLZ_D)
    n = (9, 5, 3)[lod]; [dome(M, -w + (k + .5) * 2 * w / n, d + 1.42, 3.65, [(.3, 0), (.36, .16), (0, .42)], (ROT, '#e0586a', ROT, WEI)[k % 4], 5) for k in range(n)]; bx(M, 1.6, 2.4, -2, -1.2, 7.2, 9.5, STE); bx(M, 1.5, 2.5, -2.1, -1.1, 9.5, 9.7, STE_D)
    if lod < 2: planks(M, -w, w, Y, 2.85, 6, 9, HOLZ_D); R = random.Random(4); [dome(M, s * (w + .6) * t, y, 6.1 + 2.5 * (1 - t) + .22, [(.18, 0), (.2, .12), (0, .24)], STE_L, 5) for s in (-1, 1) for t in (.25, .8) for y in (-4, -1.3, 1.4, 4)]
    for s in (-1, 1): [bx(M, *sorted((s * (w + .05), s * (w + .1))), y - .5, y + .5, z, z + 1.2, '#34444e') for y in (-2.4, 1.2) for z in (.9, 3.6)]
    return M
def chaletb(lod): M = chalet(lod, 6.2, 5.2, STE_L, '#8f6238', ROT); M.name = f'chaletb-{lod}'; return M


def stadel(lod):
    """A barn of black larch on staddle stones: round slabs under its corners against the mice."""
    M = K.Mesh(f'stadel-{lod}'); C = '#4a3020'; [(bx(M, x - .16, x + .16, y - .16, y + .16, -.5, .9, HOLZ_D), cyl(M, x, y, .9, 1.05, .5, STE_L, seg(lod, 10, 7, 5))) for x in (-2.3, 2.3) for y in (-2.1, 2.1)]; bx(M, -2.7, 2.7, -2.5, 2.5, 1.05, 4, C); gable(M, -2.7, 2.7, -2.5, 2.5, 4, 1.5, .8, STE_D, C, 'y'); bx(M, -.5, .5, 2.5, 2.56, 1.2, 3, HOLZ)
    if lod < 2: [bx(M, -3, 3, s * 2.5 - .1, s * 2.5 + .1, 1.1 + .48 * k, 1.36 + .48 * k, '#5c3e2a') for k in range(6) for s in (-1, 1)]
    return M


def kapelle(lod):
    """A whitewashed chapel: an apse, a bell in a small shingled turret, a red door."""
    M = K.Mesh(f'kapelle-{lod}'); n = seg(lod, 10, 8, 5); bx(M, -2.6, 2.6, -3.6, 3.6, -1, 3.8, WEI); cyl(M, 0, -3.6, -1, 3.6, 2.2, WEI, n); cyl(M, 0, -3.6, 3.6, 5.2, 2.5, DACH_D, n, .1); gable(M, -2.6, 2.6, -3.6, 3.6, 3.8, 2.5, .35, DACH_D, WEI, 'y'); bx(M, -.75, .75, 1.6, 3.1, 5, 8, WEI); cyl(M, 0, 2.35, 8, 11, 1.25, DACH_D, n, .04); bar(M, (0, 2.35, 10.9), (0, 2.35, 12), .04, GOL, 4); bar(M, (-.25, 2.35, 11.6), (.25, 2.35, 11.6), .04, GOL, 4); bx(M, -.4, .4, 3.1, 3.14, 6.6, 7.6, DARK); bx(M, -.6, .6, 3.6, 3.68, 0, 2.1, ROT_D); ring_ = [(math.cos(t) * .55, 3.66, 3 + math.sin(t) * .55) for t in [math.tau * k / 10 for k in range(10)]]; M.face(ring_[::-1], '#34444e')
    for s in (-1, 1): [glow(*sorted((s * 2.6, s * 2.64)), y - .35, y + .35, 1.3, 2.9, LYS) for y in (-1.8, .6)]
    return M


def person(M, x, y, z, c, h='#e0b392', hat=None, n=6): cyl(M, x, y, z, z + .82, .17, '#33383e', n, .15); cyl(M, x, y, z + .82, z + 1.42, .24, c, n, .18); cyl(M, x, y, z + 1.44, z + 1.7, .12, h, n); dome(M, x, y, z + 1.66, [(.2 if hat else .13, 0), (.13, .03), (.12, .14), (0, .18)], hat or '#4a3826', n)
def stand(lod):
    """A cheese-and-sausage stall: a plank hut, a red-and-white awning, wheels of cheese, a grill smoking."""
    M = K.Mesh(f'stand-{lod}'); bx(M, -2, 2, -1.2, 1, 0, 2.5, HOLZ); gable(M, -2, 2, -1.2, 1, 2.5, .8, .4, DACH, HOLZ, 'x'); bx(M, -1.5, 1.5, 1, 1.04, 1.05, 2.15, DARK); glow(-1.4, 1.4, 1.04, 1.06, 1.35, 2.05, LYS); bx(M, -1.7, 1.7, 1, 1.6, .92, 1.04, HOLZ_L); n = 8
    for k in range(n): a, b = -1.7 + 3.4 * k / n, -1.7 + 3.4 * (k + 1) / n; q = [(a, 1, 2.35), (b, 1, 2.35), (b, 2.2, 1.95), (a, 2.2, 1.95)]; c = (ROT, WEI)[k % 2]; M.face(q, c); M.face(q[::-1], c)
    [cyl(M, x, 1.3, 1.04, 1.2, .2, GEL, seg(lod, 10, 7, 5)) for x in (-1.2, -.7)]; cyl(M, -.95, 1.3, 1.2, 1.36, .2, '#e0a63a', seg(lod, 10, 7, 5)); cyl(M, 2.8, 1.3, .8, .95, .45, DARK, seg(lod, 10, 7, 5)); [bar(M, (2.8 + math.cos(a) * .3, 1.3 + math.sin(a) * .3, .85), (2.8 + math.cos(a) * .5, 1.3 + math.sin(a) * .5, 0), .03, DARK, 3) for a in (0, 2.1, 4.2)]; [bar(M, (2.5 + .15 * k, 1.1, .98), (2.6 + .15 * k, 1.45, .98), .035, '#a8502c', 4) for k in range(4)]
    for x in (-3.4, 4.4): cyl(M, x, 3, 0, 1.05, .05, IRON, 5); cyl(M, x, 3, 1.05, 1.12, .42, HOLZ_L, seg(lod, 10, 7, 5))
    return M


def alphorn(lod):
    """Three alphorn players in red waistcoats, their horns resting on the grass."""
    M = K.Mesh(f'alphorn-{lod}'); n = seg(lod, 7, 6, 4)
    for k, x in enumerate((-1.7, 0, 1.7)):
        person(M, x, 0, 0, ROT, hat='#2a2622', n=n); P = [(x, .24, 1.5), (x, 1.5, .62), (x, 2.7, .14), (x, 3.1, .12), (x, 3.35, .34)];
        for i, (a, b) in enumerate(zip(P, P[1:])): bar(M, a, b, (.03, .05, .08, .12)[i], HOLZ_L, n)
        cyl(M, x, 3.4, .34, .56, .12, HOLZ_L, n, .24); [bar(M, (x + s * .2, .02, 1.36), (x + s * .05, .5, 1.22), .05, WEI, 4) for s in (-1, 1)]
    return M


def motorrad(lod):
    M = K.Mesh(f'motorrad-{lod}'); n = seg(lod, 12, 8, 5)
    for y, c in ((0, '#2f4a6a'), (1.4, ROT), (2.8, '#4a4e50')):
        for x in (-.72, .72): [M.face([(x + math.cos(t) * .32, y + s * .06, .32 + math.sin(t) * .32) for t in [math.tau * k / n * s for k in range(n)]], DARK) for s in (1, -1)]; bar(M, (x, y - .06, .32), (x, y + .06, .32), .12, STE_L, 5)
        bx(M, -.3, .3, y - .14, y + .14, .3, .68, STE_D); dome(M, .12, y, .68, [(.26, 0), (.28, .14), (0, .28)], c, 6); bx(M, -.75, -.1, y - .13, y + .13, .72, .84, DARK); bar(M, (.72, y, .32), (.45, y, 1.02), .04, STE_L, 4); bar(M, (.45, y - .35, 1.05), (.45, y + .35, 1.05), .025, DARK, 4); bx(M, -1.0, -.55, y - .34, y + .34, .5, .84, '#8f9698')
    return M


def bus(lod): M = NO.K.Mesh(f'bus-{lod}'); return _bus(M, lod)
def _bus(M, lod):
    """A yellow mountain bus, 11 m, its three-note horn on the roof."""
    L, w = 5.5, 1.25; bx(M, -L, L, -w, w, .45, 1.35, GEL); bx(M, -L + .05, L - .05, -w + .03, w - .03, 1.35, 2.5, '#2c3a42'); bx(M, -L, L, -w, w, 2.5, 3.05, GEL); bx(M, -L, L, -w - .01, w + .01, 1.0, 1.1, ROT); n = seg(lod, 12, 8, 5)
    for s in (-1, 1):
        [bx(M, x - .06, x + .06, *sorted((s * (w - .03), s * (w + .01))), 1.35, 2.5, GEL) for x in (-5.4, -3.7, -2, -.3, 1.4, 3.1, 5.4)]
        for x in (-3.4, 3.5): M.face([(x + math.cos(t) * .5, s * (w + .03), .5 + math.sin(t) * .5) for t in [-math.tau * k / n * s for k in range(n)]], DARK); M.face([(x + math.cos(t) * .24, s * (w + .04), .5 + math.sin(t) * .24) for t in [-math.tau * k / n * s for k in range(n)]], STE_L)
    bx(M, L, L + .04, -w + .12, w - .12, 1.3, 2.5, '#2c3a42'); [bx(M, L, L + .05, y - .16, y + .16, .7, .9, '#fff6d8') for y in (-.9, .9)]; bx(M, L, L + .05, -.7, .7, 2.6, 2.9, DARK); [bar(M, (3.8, y, 3.15), (4.5, y, 3.15), .07, GOL, 5) for y in (-.25, 0, .25)]; return M


# ---------------------------------------------------------------- the Gotthard
def ospizio(lod):
    """The old hospice on the pass: five plain floors of grey-white render, rows of small windows, a steep split roof in grey stone."""
    M = K.Mesh(f'ospizio-{lod}'); bx(M, -11, 11, -7, 7, -2, 13.5, '#dcd6c8'); bx(M, -11.1, 11.1, -7.1, 7.1, -2, 1.2, STE); q = 3.4
    M.face([(-11.6, -7.6, 13.2), (11.6, -7.6, 13.2), (11.6, 2, 20), (-11.6, 2, 20)], STE_D); M.face([(11.6, 7.6, 13.2), (-11.6, 7.6, 13.2), (-11.6, 2, 18), (11.6, 2, 18)], STE_D); M.face([(-11.6, 2, 18), (11.6, 2, 18), (11.6, 2, 20), (-11.6, 2, 20)][::-1], STE)
    for s in (-1, 1): p = [(s * 11, -7, 13.4), (s * 11, 7, 13.4), (s * 11, 2, 18), (s * 11, 2, 19.8)]; M.face(p if s > 0 else p[::-1], '#dcd6c8')
    k = (8, 8, 5)[lod]
    for f in range(4):
        for i in range(k): x = -9.4 + 18.8 * i / (k - 1); win(M, x, 7, 2 + 2.9 * f, .9, 1.4, (i * 3 + f * 5) % 4 == 0, shut=ROT_D if f else None); win(M, x, -7, 2 + 2.9 * f, .9, 1.4, False, -1)
        for s in (-1, 1): [bx(M, *sorted((s * 11, s * 11.06)), y - .45, y + .45, 2 + 2.9 * f, 3.4 + 2.9 * f, '#34444e') for y in (-4, 0, 4)]
    bx(M, -1, 1, 7, 7.2, 0, 2.6, HOLZ_D); [bx(M, x - .5, x + .5, 0, 1, 17.5, 21, STE) for x in (-6, 6)]; return M


def rustico(lod):
    """A Ticino stone house: dry granite walls, a roof of granite slabs, one small balcony of chestnut."""
    M = K.Mesh(f'rustico-{lod}'); bx(M, -3.6, 3.6, -3, 3, -1.2, 5, STE); gable(M, -3.6, 3.6, -3, 3, 5, 2.4, .35, STE_D, STE, 'x'); R = random.Random(8); n = (46, 18, 0)[lod]
    for _ in range(n): x, z, s = R.uniform(-3.3, 3.3), R.uniform(-.1, 4.7), R.choice((1, -1)); w = R.uniform(.25, .55); bx(M, x - w, x + w, *sorted((s * 3, s * 3.05)), z, z + R.uniform(.15, .28), R.choice((STE_L, STE_D, '#9a958a')))
    [win(M, x, 3.03, z, .8, 1, True) for x, z in ((-2, 1), (2, 3.1))]; bx(M, 1.2, 2.2, 3, 3.1, 0, 2, HOLZ_D); bx(M, -3.2, .6, 3, 3.9, 2.7, 2.82, HOLZ); bx(M, -3.2, .6, 3.82, 3.9, 2.82, 3.6, HOLZ_L); bx(M, -1.9, -1, 3, 3.08, 2.82, 4.6, HOLZ_D); bx(M, 1.6, 2.2, -1, -.4, 6.4, 8.3, STE); return M


def wehrstein(lod): M = K.Mesh(f'wehrstein-{lod}'); [(bx(M, x - .16, x + .16, -.16, .16, -.5, .78, STE_L), dome(M, x, 0, .78, [(.2, 0), (.14, .1), (0, .14)], STE_L, 4)) for x in (-2, 0, 2)]; return M


def horse(M, x, y, c, lod, s=1):
    n = seg(lod, 7, 6, 4); bar(M, (x - .7, y, 1.2), (x + .65, y, 1.25), .34, c, n); bar(M, (x + .6, y, 1.35), (x + 1.15, y, 2.0), .2, c, n); bar(M, (x + 1.1, y, 2.02), (x + 1.6, y, 1.78), .13, c, n); [bar(M, (x + a, y + b, 1.1), (x + a + (.06 if a > 0 else -.05), y + b, 0), .075, c, 4) for a in (-.6, .6) for b in (-.18, .18)]; bar(M, (x - .95, y, 1.35), (x - 1.15, y, .7), .07, DARK, 4); bar(M, (x + .55, y, 1.62), (x + 1.05, y, 2.16), .06, DARK, 4)
def kutsche(lod):
    """The Gotthard mail coach: a yellow-and-black coach piled with trunks, five horses, a driver in blue."""
    M = K.Mesh(f'kutsche-{lod}'); n = seg(lod, 14, 9, 6); bx(M, -2.3, .5, -.8, .8, 1, 2.5, GEL); bx(M, -2.3, .5, -.82, .82, 1.65, 2.3, '#2a2622'); [bx(M, x, x + .7, *sorted((s * .82, s * .85)), 1.7, 2.25, '#8fb0bc') for x in (-2.05, -1.2, -.35) for s in (-1, 1)]; bx(M, -2.4, .6, -.88, .88, 2.5, 2.62, DARK); [bx(M, *q, HOLZ if k % 2 else '#8a5a34') for k, q in enumerate(((-2, -1.1, -.6, .5, 2.62, 3.1), (-1, -.2, -.5, .6, 2.62, 3.0), (-1.7, -.9, -.3, .4, 3.1, 3.45)))]; bx(M, .5, 1.5, -.7, .7, 1.2, 1.45, '#2a2622'); person(M, 1.0, .2, 1.4, '#2f4a7a', hat='#22262a', n=seg(lod, 7, 6, 4))
    for x, r in ((-1.7, .62), (1.1, .48)):
        for s in (-1, 1): bar(M, (x, 0, r), (x, s * .95, r), .06, DARK, 4); P = [(x + math.cos(math.tau * k / n) * r, s * .95, r + math.sin(math.tau * k / n) * r) for k in range(n + 1)]; [bar(M, a, b, .05, '#b8862e', 4) for a, b in zip(P, P[1:])]; lod < 2 and [bar(M, (x, s * .95, r), P[k], .025, '#b8862e', 3) for k in range(0, n, 2)]
    [horse(M, x, y, c, lod) for x, y, c in ((3.1, -.55, '#6a4630'), (3.1, .55, '#8a8478'), (5.9, -.9, '#5a3a28'), (5.9, 0, '#7a5236'), (5.9, .9, '#d8d2c6'))]; [bar(M, (1.4, s * .2, 1.0), (6.4, s * .45, 1.2), .03, DARK, 3) for s in (-1, 1)]; return M


def madonna(lod): M = K.Mesh(f'madonna-{lod}'); bx(M, -.7, .7, -.5, .5, -.4, 2.3, WEI); gable(M, -.7, .7, -.5, .5, 2.3, .6, .15, STE_D, WEI, 'y'); bx(M, -.42, .42, .5, .53, 1, 2.1, '#5f86a8'); cyl(M, 0, .56, 1.05, 1.7, .16, '#3f62a0', 6, .08); dome(M, 0, .56, 1.7, [(.07, 0), (.08, .08), (0, .18)], '#e8c8a8', 6); [dome(M, x, .7, .7, [(.12, 0), (.14, .1), (0, .22)], c, 5) for x, c in ((-.35, ROT), (0, WEI), (.35, '#e0a63a'))]; bx(M, -.6, .6, .5, .9, -.3, .7, STE_L); return M
def geroell(lod): M = K.Mesh(f'geroell-{lod}'); NO.stones(M, (26, 14, 7)[lod], 7, .5, 1.7, (STE, STE_D, STE_L, '#9a958a'), 14, lod); return M


# ---------------------------------------------------------------- the Furka
def belvedere(lod):
    """The hotel in the hairpin: a narrow block of five floors, cream with red shutters, a grey mansard with dormers, its name board left blank."""
    M = K.Mesh(f'belvedere-{lod}'); C = '#ece4d2'; bx(M, -10, 10, -5.5, 5.5, -2.5, .9, STE); bx(M, -10, 10, -5.5, 5.5, .9, 13.4, C); bx(M, -10.4, 10.4, -5.9, 5.9, 13.4, 13.8, WEI_D); q0, q1 = (-10.2, 10.2, -5.7, 5.7), (-8.4, 8.4, -3.9, 3.9)
    P = lambda q, z: [(q[0], q[2], z), (q[1], q[2], z), (q[1], q[3], z), (q[0], q[3], z)]; a, b = P(q0, 13.8), P(q1, 17.4); [M.face([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], '#6f767a') for i in range(4)]; M.face(b, '#5c6266'); k = (7, 7, 4)[lod]
    for f in range(4):
        for i in range(k): x = -8.6 + 17.2 * i / (k - 1); [win(M, x, s * 5.5, 1.9 + 3 * f, 1, 1.7, (i * 5 + f * 3) % 5 == 0, s, shut=ROT_D) for s in (1, -1)]
        for s in (-1, 1): [bx(M, *sorted((s * 10, s * 10.06)), y - .5, y + .5, 1.9 + 3 * f, 3.6 + 3 * f, '#34444e') for y in (-2.6, 2.6)]
    for x in (-6, -2, 2, 6): bx(M, x - .7, x + .7, 4.4, 5.4, 14, 16, WEI); gable(M, x - .7, x + .7, 3.6, 5.5, 16, .7, .15, '#6f767a', WEI, 'y'); bx(M, x - .4, x + .4, 5.4, 5.44, 14.4, 15.6, '#34444e')
    bx(M, -5, 5, 5.5, 5.62, 12.1, 13.2, ROT_D); bx(M, -4, 4, 5.5, 8, 0, .9, STE_L); [bx(M, x - .06, x + .06, 7.9, 8, .9, 1.9, IRON) for x in (-4, -2, 0, 2, 4)]; bx(M, -4, 4, 7.9, 8, 1.8, 1.9, IRON); return M


def grandhotel(lod): M = belvedere(lod); M.name = f'grandhotel-{lod}'; bx(M, 10, 24, -5, 5, -2.5, 10.4, '#e4dcc8'); hip(M, 10, 24, -5, 5, 10.4, 3.4, .5, '#6f767a'); k = (5, 5, 3)[lod]; [win(M, 11.8 + 10.4 * i / (k - 1), 5, 1.9 + 3 * f, 1, 1.7, (i + f) % 3 == 0, shut=GRU) for f in range(3) for i in range(k)]; return M


def dampfbahn(lod):
    """The steam rack train: a black tank engine pushing two red wooden coaches, 26 m along x, smoke standing over it."""
    M = K.Mesh(f'dampfbahn-{lod}'); n = seg(lod, 12, 8, 5); [bx(M, -15, 15, y - .05, y + .05, -.05, .1, '#7a726a') for y in (-.5, 0, .5)]; [bx(M, x - .1, x + .1, -1, 1, -.1, 0, HOLZ_D) for x in range(-15, 16, 1 if lod < 1 else 3)]
    bx(M, -13.4, -8.2, -1.1, 1.1, .5, .9, '#1e2226'); bar(M, (-13.2, 0, 1.75), (-9.6, 0, 1.75), .72, '#23282c', n); bx(M, -9.8, -7.9, -1.15, 1.15, .9, 3.1, '#23282c'); bx(M, -10, -7.7, -1.3, 1.3, 3.1, 3.25, '#14171a'); [bx(M, -9.5, -8.4, *sorted((s * 1.15, s * 1.18)), 2, 2.8, '#8fb0bc') for s in (-1, 1)]; cyl(M, -12.7, 0, 2.3, 3.5, .2, '#14171a', n, .28); dome(M, -11.2, 0, 2.4, [(.32, 0), (.3, .3), (0, .5)], GOL, n); [bx(M, -13, -10, *sorted((s * .75, s * 1.12)), 1, 2, '#2a3034') for s in (-1, 1)]; bx(M, -13.6, -13.4, -1.1, 1.1, .4, .9, ROT)
    for x in (-12.7, -11.3, -9.9): [bar(M, (x, s * .7, .42), (x, s * .98, .42), .42, ROT_D, n) for s in (-1, 1)]
    for x0 in (-7.2, 3.4): bx(M, x0, x0 + 9.8, -1.2, 1.2, .7, 1.9, ROT); bx(M, x0 + .1, x0 + 9.7, -1.15, 1.15, 1.9, 2.8, '#2c3a42'); bx(M, x0 - .2, x0 + 10, -1.35, 1.35, 2.8, 3.05, '#d8d2c2'); [bx(M, x0 + .1 + 1.6 * k, x0 + .22 + 1.6 * k, *sorted((s * 1.13, s * 1.21)), 1.9, 2.8, ROT) for k in range(7) for s in (-1, 1)]; bx(M, x0 + .5, x0 + 9.3, -.9, .9, .15, .7, DARK)
    for k, (x, z, r) in enumerate(((-12.6, 4.2, .5), (-12.1, 5.1, .8), (-11.3, 6.2, 1.1), (-10.1, 7.4, 1.5), (-8.5, 8.4, 1.7))): dome(M, x, 0, z - r * .6, [(r * .6, 0), (r, r * .5), (r * .8, r), (0, r * 1.4)], ('#e8e8e4', '#dcdcd8')[k % 2], seg(lod, 7, 6, 4))
    return M


def eistor(lod):
    """The ice grotto's mouth: blue ice round a tunnel, white blankets laid over it, a plank walk."""
    M = K.Mesh(f'eistor-{lod}'); R = random.Random(5); n = (9, 7, 5)[lod]
    for k in range(n): t = math.pi * (k + .5) / n; NO.dome(M, math.cos(t) * 4, -1.5, math.sin(t) * 3 - .6, [(1.7, 0), (2.0, .9), (1.3, 2), (0, 2.5)], (EIS, '#c4e2ee', '#8fc4da')[k % 3], seg(lod, 7, 6, 5))
    p = [(math.cos(math.pi * k / 10) * 1.6, .6, math.sin(math.pi * k / 10) * 2.6) for k in range(11)]; M.face(p[::-1], '#1f5a78'); [bar(M, a, b, .22, '#b8dcea', 5) for a, b in zip(p, p[1:])]
    for s in (-1, 1): q = [(s * 2.2, .4, 3), (s * 7, .2, 1.2), (s * 7.4, -4, 2.2), (s * 1.4, -4, 5)]; M.face(q, '#eceeec'); M.face(q[::-1], '#eceeec')
    bx(M, -1, 1, .6, 9, .05, .18, HOLZ_L); [(bar(M, (s * 1, .8, 1.1), (s * 1, 9, 1.1), .04, HOLZ, 4), [bar(M, (s * 1, y, 0), (s * 1, y, 1.1), .04, HOLZ, 4) for y in (1, 3.6, 6.2, 8.8)]) for s in (-1, 1)]; return M


def marmot(lod):
    M = K.Mesh(f'marmot-{lod}'); n = seg(lod, 7, 6, 4)
    for x, y, up in ((0, 0, 1), (.9, .3, 0), (-1.1, .5, 1), (.3, -1, 0)):
        c = '#8a6a48'
        if up: dome(M, x, y, 0, [(.13, 0), (.15, .14), (.1, .36), (.08, .42), (.09, .5), (0, .58)], c, n); bar(M, (x, y + .06, .48), (x, y + .15, .46), .035, '#5a4430', 4)
        else: bar(M, (x - .2, y, .13), (x + .14, y, .15), .13, c, n); dome(M, x + .26, y, .1, [(.07, 0), (.08, .07), (0, .15)], c, n); bar(M, (x - .3, y, .1), (x - .48, y, .06), .04, '#4a3826', 4)
    NO.stones(M, 5, 1.6, .2, .45, (STE, STE_L), 9, lod); return M


# ---------------------------------------------------------------- the Grossglockner
def maut(lod):
    """The toll gate at Ferleiten: three shingled booths under one timber roof across half the road's edge, barriers up."""
    M = K.Mesh(f'maut-{lod}'); [(bx(M, x - .9, x + .9, -1.6, 1.6, 0, 2.7, HOLZ), bx(M, x - .92, x + .92, -1.3, 1.3, 1.2, 2.2, '#2c3a42'), glow(x - .5, x + .5, 1.6, 1.63, 1.2, 2.2, LYS)) for x in (0, 4.6)]; gable(M, -1.8, 6.4, -3, 3, 4, 1.5, .5, DACH, HOLZ, 'x'); [bx(M, x - .12, x + .12, y - .12, y + .12, 0, 4, HOLZ_D) for x in (-1.6, 6.2) for y in (-2.6, 2.6)]
    cyl(M, -2.2, .8, 0, 1.1, .16, ROT, 8); bar(M, (-2.2, .8, 1.05), (-3.2, .8, 6.2), .08, WEI, 5); [bar(M, (-2.32 - .2 * k, .8, 1.7 + 1.03 * k), (-2.42 - .2 * k, .8, 2.2 + 1.03 * k), .095, ROT, 5) for k in range(5)]; return M


def gasthof(lod):
    """A mountain inn: three floors, white below, grey shingles above, red-and-white shutters, sun terrace with parasols."""
    M = K.Mesh(f'gasthof-{lod}'); bx(M, -9, 9, -5.5, 5.5, -1.5, 3.4, WEI); bx(M, -9.05, 9.05, -5.55, 5.55, 3.4, 9, '#8f8678'); gable(M, -9.05, 9.05, -5.55, 5.55, 9, 3.6, 1.1, DACH_D, '#8f8678', 'x'); k = (6, 6, 4)[lod]
    for f in range(3): [win(M, -7.4 + 14.8 * i / (k - 1), 5.5 + (.05 if f else 0), 1 + 2.9 * f, 1.1, 1.4, (i + f * 2) % 3 == 0, shut=ROT if f else None) for i in range(k)]
    lod < 2 and [bx(M, -9.1, 9.1, *sorted((s * 5.55, s * 5.6)), 3.5 + .45 * j, 3.54 + .45 * j, '#776f63') for j in range(12) for s in (1, -1)]; bx(M, -9, 9, 5.5, 11, -1.5, .3, STE); n = seg(lod, 8, 8, 5)
    for x, c in ((-6.5, ROT), (-2.2, GEL), (2.2, ROT), (6.5, GEL)): cyl(M, x, 8.4, .3, 2.7, .04, IRON, 4); cyl(M, x, 8.4, 2.4, 3, 1.6, c, n, .05); cyl(M, x, 8.4, .9, 1, .6, HOLZ_L, n); cyl(M, x, 8.4, .3, .9, .05, IRON, 4)
    bx(M, -9, 9, 10.9, 11, .3, 1.2, HOLZ); bx(M, 3, 4, -1, 0, 11, 14, WEI); return M


def edelweiss(lod):
    """The hut at the very top: a shingled lodge and its square stone look-out tower with a railed roof and a telescope."""
    M = K.Mesh(f'edelweiss-{lod}'); bx(M, -8, 4, -4.5, 4.5, -2, 3, STE_L); bx(M, -8.05, 4.05, -4.55, 4.55, 3, 6, HOLZ); gable(M, -8.05, 4.05, -4.55, 4.55, 6, 2.6, .9, DACH_D, HOLZ, 'x'); [win(M, x, 4.55, 3.6, 1.2, 1.4, x > -4, shut=ROT) for x in (-6.4, -3.4, -.4, 2.6)]; [win(M, x, 4.5, .8, 1.2, 1.3, True) for x in (-6.4, -3.4, 2.6)]; bx(M, -1, .4, 4.5, 4.6, 0, 2.2, HOLZ_D)
    bx(M, 4.4, 9.4, -2.5, 2.5, -2, 10.5, STE); bx(M, 4.1, 9.7, -2.8, 2.8, 10.5, 10.9, STE_D); [bar(M, (a[0], a[1], z), (b[0], b[1], z), .05, IRON, 4) for a, b in (((4.2, -2.7), (9.6, -2.7)), ((9.6, -2.7), (9.6, 2.7)), ((9.6, 2.7), (4.2, 2.7)), ((4.2, 2.7), (4.2, -2.7))) for z in (11.4, 11.95)]; [bar(M, (x, y, 10.9), (x, y, 11.95), .05, IRON, 4) for x in (4.2, 6.9, 9.6) for y in (-2.7, 2.7)]; [win(M, 6.9, 2.5, z, 1, 1.5, True) for z in (3, 6.5)]
    bar(M, (8.6, 1.8, 10.9), (8.6, 1.8, 12.1), .07, IRON, 5); bar(M, (8.3, 1.6, 12), (9.1, 2.2, 12.35), .12, '#5f7a8a', 6); R = random.Random(6); n = (40, 16, 0)[lod]
    for _ in range(n): x, z, s = R.uniform(4.7, 9.1), R.uniform(-.5, 10), R.choice((1, -1)); bx(M, x - .4, x + .3, *sorted((s * 2.5, s * 2.54)), z, z + .24, R.choice((STE_L, STE_D)))
    return M


def fraese(lod):
    """The road's rotary snow plough: an orange truck, its drum and chute in front, parked as a monument."""
    M = K.Mesh(f'fraese-{lod}'); O = '#e0701e'; n = seg(lod, 12, 8, 5); bx(M, -3, 2.2, -1.2, 1.2, .9, 2.1, O); bx(M, .4, 2.2, -1.15, 1.15, 2.1, 3.2, '#2c3a42'); bx(M, .3, 2.3, -1.2, 1.2, 3.2, 3.35, O); bx(M, -2.8, .2, -1, 1, 2.1, 2.8, '#c45c14'); [bar(M, (x, s * .85, .62), (x, s * 1.25, .62), .62, DARK, n) for x in (-2, 1.1) for s in (-1, 1)]
    bx(M, 3.4, 3.6, -1.6, 1.6, .15, 1.6, O); [bx(M, 3.4, 4.6, *sorted((s * 1.55, s * 1.65)), .15, 1.6, O) for s in (-1, 1)]; bar(M, (4.1, -1.5, .8), (4.1, 1.5, .8), .3, STE_D, n); [bar(M, (4.1 + math.cos(a) * .3, -1.4 + .23 * k, .8 + math.sin(a) * .3), (4.1 + math.cos(a) * .62, -1.4 + .23 * k, .8 + math.sin(a) * .62), .06, STE_L, 4) for k in range(13) for a in (k * .9,)]; bar(M, (3.5, 0, 1.6), (3.4, 0, 3.2), .25, O, n); bar(M, (3.4, 0, 3.1), (3.5, -1.1, 3.7), .24, O, n); bar(M, (2.2, 0, .9), (3.4, 0, .8), .2, DARK, 5); dome(M, 1.2, .6, 3.35, [(.12, 0), (.13, .15), (0, .24)], '#ffb01e', 6); return M


def snokant(lod, h=3.4):
    """A ploughed snow wall, 6.3 m along x and 3.4 m high: a sheer cut face with its winter's layers, a rounded top.
    [visual review, 21 Dec 2026] (owner: "blank white slabs" at Glockner km 16-20): the face is fluted by the blower's bites (each strip set
    back a little, so it catches the light in columns), the winter's snowfalls show as eight bands from blue-grey old snow at the foot to
    fresh white under the lip, with thin grey dust lines between some, and the top is lumpy and overhangs a hand's width."""
    M = K.Mesh(f'snokant-{lod}'); n = (12, 6, 3)[lod]; R = random.Random(12); H = [h + R.uniform(-.35, .3) for _ in range(n + 1)]; H[-1] = H[0]
    Y = [R.uniform(-.05, .14) for _ in range(n + 1)]; Y[-1] = Y[0]
    bands = 8 if lod == 0 else (4 if lod == 1 else 2)
    tone = ['#b9c8d6', '#c9d6e2', '#d6e1ea', '#cfd9e2', '#dfe8ef', '#e6eef4', '#eef3f7', SNO]
    dust = '#9aa1a3'
    for k in range(n):
        x0, x1 = -3.15 + 6.3 * k / n, -3.15 + 6.3 * (k + 1) / n; h0, h1 = H[k], H[k + 1]; y0, y1 = Y[k], Y[k + 1]
        zs = [-.4 + (min(h0, h1) - .2 + .4) * b / bands for b in range(bands)]
        for b in range(bands):
            a = zs[b]; top = b == bands - 1; c = tone[round(b * (len(tone) - 1) / max(1, bands - 1))]
            b0, b1 = (h0, h1) if top else (zs[b + 1], zs[b + 1])
            M.face([(x0, y0, a), (x1, y1, a), (x1, y1, b1), (x0, y0, b0)][::-1], c)
            if lod == 0 and b in (1, 3, 5) and not top: M.face([(x0, y0 - .005, b0 - .03), (x1, y1 - .005, b1 - .03), (x1, y1 - .005, b1 + .01), (x0, y0 - .005, b0 + .01)][::-1], dust)
        lip = .12 if lod < 2 else 0
        for ya, yb, d0, d1, c in ((min(y0, y1) - lip, -1.6, .06, .14, '#f4f7fa'), (-1.6, -5.4, .14, -2.1, SNO)):
            M.face([(x0, ya if c != SNO else ya, h0 + d0), (x1, ya, h1 + d0), (x1, yb, h1 + d1 + (R.uniform(-.05, .08) if lod == 0 else 0)), (x0, yb, h0 + d1)][::-1], c)
        if lip: M.face([(x0, y0, h0), (x1, y1, h1), (x1, min(y0, y1) - lip, h1 + .06), (x0, min(y0, y1) - lip, h0 + .06)][::-1], '#eef3f7')
    return M


def kehre(lod): M = K.Mesh(f'kehre-{lod}'); dome(M, 0, 0, -.2, [(.75, 0), (.8, .5), (.6, 1.2), (.3, 1.6), (0, 1.7)], STE, seg(lod, 8, 7, 5)); bx(M, -.55, .55, .58, .66, .45, 1.15, '#2f5f9a'); bx(M, -.45, .45, .66, .68, .72, .84, WEI); bx(M, -.25, .25, .66, .68, .54, .64, WEI); return M


# ---------------------------------------------------------------- Lavaux
def keep(M, x0, x1, y0, y1, h, lod, roof=4, col='#c9bfa8', top=True):
    bx(M, x0, x1, y0, y1, -4, h, col); bx(M, x0 - .35, x1 + .35, y0 - .35, y1 + .35, h - 1.4, h, '#bdb299'); hip(M, x0, x1, y0, y1, h, roof, .6, '#8a5a42')
    for s, Y in ((1, y1), (-1, y0)): [bx(M, x - .3, x + .3, *sorted((Y, Y + s * .4)), z, z + 1.3, '#3a3630') for x in ([x0 + (x1 - x0) * t for t in (.25, .5, .75)] if x1 - x0 > 8 else [(x0 + x1) / 2]) for z in (h * .35, h * .62)]
def chillon(lod):
    """The castle in the lake: an oval of walls and round towers on its rock, a tall square keep, tiled roofs, a covered wooden bridge (+y)."""
    M = K.Mesh(f'chillon-{lod}'); C, D = '#c9bfa8', '#8a5a42'; n = seg(lod, 12, 9, 6); R = random.Random(2)
    NO.stones(M, (26, 14, 8)[lod], 30, 3, 7, ('#8a8880', '#75736c', '#9a968c'), 5, lod); dome(M, 0, 0, -3, [(34, 0), (33, 2), (30, 4.2), (0, 4.4)], '#8f9a6a', 14)
    P = [(-32, -8), (-24, 11), (-6, 14), (14, 13), (30, 4), (26, -11), (6, -15), (-16, -14)]
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]): h = 9; q = [(a, b, -3), (c, d, -3), (c, d, h), (a, b, h)]; M.face(q, C); M.face(q[::-1], C); L = math.hypot(c - a, d - b); m = int(L / (2.6 if lod < 2 else 6)); [bx(M, a + (c - a) * t - .7, a + (c - a) * t + .7, b + (d - b) * t - .5, b + (d - b) * t + .5, h, h + 1.1, C) for t in [(k + .5) / m for k in range(m)]]
    for x, y, r, h in ((-24, 11, 3.6, 14), (-6, 14, 3.4, 13.5), (14, 13, 3.6, 14)): cyl(M, x, y, -3, h, r, C, n); cyl(M, x, y, h - 1.2, h, r + .4, '#bdb299', n); cyl(M, x, y, h, h + 5.4, r + .7, D, n, .05)
    keep(M, -5, 5, -4, 6, 23, lod, 4.5); keep(M, -22, -8, -11, -2, 15, lod, 5); keep(M, 8, 24, -11, -3, 14, lod, 5); keep(M, 18, 26, -2, 5, 17, lod, 4.5); keep(M, -30, -24, -7, 1, 16, lod, 4); keep(M, -18, -10, 1, 9, 12.5, lod, 3.6)
    bx(M, -1.8, 1.8, 13, 27, 1.4, 2, HOLZ_D); bx(M, -1.8, 1.8, 13, 27, 2, 3.1, HOLZ); gable(M, -1.8, 1.8, 13, 27, 5.2, 1.5, .4, D, HOLZ, 'y'); [bx(M, s * 1.7 - .1, s * 1.7 + .1, y - .1, y + .1, 3, 5.2, HOLZ_D) for s in (-1, 1) for y in (14, 17, 20, 23, 26)]; [cyl(M, x, 20, -4, 1.4, .8, STE, 6) for x in (-1, 1)]
    for x, z in ((-3, 8), (3, 12), (0, 17), (-18, 6), (-12, 9), (12, 6), (19, 8)): glow(x - .35, x + .35, 6.0 if abs(x) < 4 else (-2 if x < 0 else -3), 6.45 if abs(x) < 4 else (-1.55 if x < 0 else -2.55), z, z + 1.2, LYS)
    return M


from vines import hedge
REB = ('#5d7534', '#667f38', '#718b3e', '#7c9444', '#8a9648')
def rebe(lod, w=24):
    """A vine terrace, 24 m along x: a dry stone wall 2.2 m high, above it four rows of vines in leaf on their stakes, stone steps at one end."""
    M = K.Mesh(f'rebe-{lod}'); R = random.Random(21); n = (30, 14, 6)[lod]
    for k in range(n):
        x0, x1 = -w / 2 + w * k / n, -w / 2 + w * (k + 1) / n
        for j in range((5, 3, 2)[lod]): m = (5, 3, 2)[lod]; z0, z1 = -1 + 3.2 * j / m, -1 + 3.2 * (j + 1) / m; bx(M, x0 + .01, x1 - .01, -.6, -.04 - .05 * j + R.uniform(0, .06), z0, z1 - .02, R.choice(('#a8a08c', '#988f7c', '#b5ad98', '#8c8474')))
    M.face([(-w / 2, -.5, 2.2), (w / 2, -.5, 2.2), (w / 2, -10, 3.2), (-w / 2, -10, 3.2)], '#8f7f5c')
    for r in range(4):
        y = -1.8 - 2.2 * r; z = 2.3 + .11 * (-y); [bx(M, x - .04, x + .04, y - .04, y + .04, z - .3, z + 1.5, HOLZ_L) for x in range(-11, 12, 2 if lod < 2 else 5)]; hedge(M, -w / 2, w / 2, y, lod, R, (15, 5, 0)[lod], bx, z, REB)      # (leaves, not balls: tools/blender/vines.py)
    [bx(M, w / 2 - 1.2, w / 2, -.2 + .28 * (7 - k) - .3, -.2 + .28 * (7 - k), -.6, .28 * k + .2, STE_L) for k in range(8)]; return M


def rebef(lod):
    """A vine terrace for the hill above, 50 m along x, light enough for hundreds: a wall and three rows in long clumps."""
    M = K.Mesh(f'rebef-{lod}'); R = random.Random(31); n = (10, 6, 4)[lod]; [bx(M, -25 + 50 * k / n, -25 + 50 * (k + 1) / n, -.6, 0, -3, 1.9 + R.uniform(-.08, .08), R.choice(('#a8a08c', '#988f7c', '#b5ad98'))) for k in range(n)]; M.face([(-25, -.5, 1.9), (25, -.5, 1.9), (25, -9.5, 2.8), (-25, -9.5, 2.8)], '#86804e')
    for r in range(3): y = -2 - 2.8 * r; z = 2 + .1 * -y; hedge(M, -25, 25, y, lod, R, (4, 1, 0)[lod], bx, z - .3, REB)
    return M


def rebhaus(lod):
    """A winegrower's house: three tall storeys of ochre render, green shutters striped white, a steep tiled roof, a cellar door with an arch."""
    M = K.Mesh(f'rebhaus-{lod}'); C = '#e6d3a4'; bx(M, -5, 5, -4, 4, -2, 9, C); gable(M, -5, 5, -4, 4, 9, 3.6, .6, '#9a5f42', C, 'x'); [win(M, x, 4, 3.4 + 2.9 * f, 1, 1.5, (f + i) % 2 == 0, shut=GRU) for f in range(2) for i, x in enumerate((-3.2, 0, 3.2))]; p = [(math.cos(math.pi * k / 8) * 1.3 - 2, 4.05, 1.5 + math.sin(math.pi * k / 8) * 1.2) for k in range(9)] + [(-3.3, 4.05, 0), (-.7, 4.05, 0)]; M.face([(-3.3, 4.05, 0), *p[:9][::-1], (-.7, 4.05, 0)], HOLZ_D); win(M, 2.4, 4, .8, 1, 1.2, True); [cyl(M, x, 5, 0, 1, .42, HOLZ, seg(lod, 10, 7, 5), .36) for x in (.4, 4.2)]; box_(M, 0, 4, 3.3, 1.2); box_(M, 3.2, 4, 3.3, 1.2); bx(M, 1, 1.8, -1, -.2, 10.6, 13.4, C); return M


def dampfer(lod):
    """A Belle Epoque paddle steamer, 70 m along x: white, a gilded bow, paddle boxes amidships, a yellow black-topped funnel, the flag astern."""
    M = K.Mesh(f'dampfer-{lod}'); L, W = 35, 3.9; n = (14, 9, 5)[lod]; w = lambda t: W * max(.05, 1 - abs(2 * t - 1) ** 4); sh = lambda t: 2 + .9 * abs(2 * t - 1) ** 3
    for i in range(n):
        a, b = i / n, (i + 1) / n; x0, x1 = -L + 2 * L * a, -L + 2 * L * b
        for s in (1, -1):
            for z0, z1, q0, q1, c in ((-1.2, .25, .8, .93, '#2a5a7a'), (.25, None, .93, 1, WEI)): h0, h1 = (sh(a) if z1 is None else z1), (sh(b) if z1 is None else z1); p = [(x0, s * w(a) * q0, z0), (x1, s * w(b) * q0, z0), (x1, s * w(b) * q1, h1), (x0, s * w(a) * q1, h0)]; M.face(p[::-1] if s > 0 else p, c)
        M.face([(x0, -w(a), sh(a) - .1), (x1, -w(b), sh(b) - .1), (x1, w(b), sh(b) - .1), (x0, w(a), sh(a) - .1)], HOLZ_L)
    bx(M, -24, 22, -3.3, 3.3, 1.9, 4.2, WEI); bx(M, -26, 24, -3.8, 3.8, 4.2, 4.35, WEI_D); bx(M, -14, 12, -2.8, 2.8, 4.35, 6.5, WEI); bx(M, -25, 23, -3.8, 3.8, 6.5, 6.65, '#e8e0cc')
    for s in (-1, 1): [glow(-23 + 2.1 * k, -21.6 + 2.1 * k, *sorted((s * 3.3, s * 3.34)), 2.7, 3.7, LYS) for k in range(21)]; [glow(-13 + 2.1 * k, -11.6 + 2.1 * k, *sorted((s * 2.8, s * 2.84)), 4.9, 6, LYS) for k in range(12)]; p = [(math.cos(math.pi * k / 10) * 4.2, s * 6.1, 1 + math.sin(math.pi * k / 10) * 3.6) for k in range(11)]; M.face(p[::-1] if s > 0 else p, WEI); [M.face([(a[0], s * 3.4, a[2]), (b[0], s * 3.4, b[2]), b, a][::1 if s < 0 else -1], WEI_D) for a, b in zip(p, p[1:])]; q = [(math.cos(math.pi * k / 10) * 2.6, s * 6.14, 1.3 + math.sin(math.pi * k / 10) * 2.1) for k in range(11)]; M.face(q[::-1] if s > 0 else q, GOL)
    bar(M, (-1.5, 0, 6.5), (-2.3, 0, 12.4), .85, GEL, seg(lod, 12, 8, 6)); bar(M, (-2.2, 0, 11.6), (-2.35, 0, 12.8), .9, DARK, seg(lod, 12, 8, 6)); bx(M, 6, 8.6, -1.6, 1.6, 6.65, 8.9, HOLZ); bx(M, 8.6, 8.64, -1.4, 1.4, 7.7, 8.6, '#8fb0bc'); bar(M, (22, 0, 4.3), (21.5, 0, 12), .1, HOLZ_L, 5); bar(M, (-33.5, 0, 2.8), (-35.5, 0, 6), .06, WEI, 4); q = [(-34, 0, 3.8), (-36.6, .3, 4.2), (-37.2, .2, 6.4), (-35.4, 0, 6)]; M.face(q, '#d8232a'); M.face(q[::-1], '#d8232a')
    bx(M, 31.4, 33.6, -1, 1, 2.1, 2.7, GOL); return M


def segel(lod):
    M = K.Mesh(f'segel-{lod}')
    for x, y, c, h in ((0, 0, '#f7f5ee', 9), (14, 9, '#f0c24a', 8), (-12, 12, '#d8604a', 8.5)): ES.hull(M, x, y, -.2, 6.5, 2.1, 1, WEI, HOLZ_L, n=seg(lod, 9, 7, 5)); bar(M, (x, y + .6, .6), (x, y + .6, h), .05, WEI, 4); [(M.face(q, k), M.face(q[::-1], k)) for q, k in (([(x, y + .5, 1.3), (x + .5, y - 2.8, 1.4), (x, y + .55, h - .2)], c), ([(x, y + .8, h * .8), (x + .4, y + 1.2, 1), (x, y + 3, .9)], WEI))]
    return M


def quai(lod):
    """6 m of lakeside balustrade: an iron rail between stone piers, a trough of petunias along it."""
    M = K.Mesh(f'quai-{lod}'); bx(M, -3.1, 3.1, -.3, .3, -.6, .25, STE_L); [(bx(M, x - .22, x + .22, -.22, .22, .25, 1.15, STE_L), bx(M, x - .28, x + .28, -.28, .28, 1.15, 1.25, WEI_D)) for x in (-2.8,)]; [bar(M, (-2.8, 0, z), (3.2, 0, z), .035, IRON, 4) for z in (.45, 1.02)]; lod < 2 and [bar(M, (-2.4 + .42 * k, 0, .45), (-2.4 + .42 * k, 0, 1.02), .018, IRON, 3) for k in range(13)]; bx(M, -2.4, 2.9, .24, .5, .62, .84, HOLZ_D); R = random.Random(3); n = (14, 8, 4)[lod]; [dome(M, -2.2 + 4.9 * (k + .5) / n, .38, .82, [(.2, 0), (.24, .1), (0, .28)], R.choice(('#c84a94', '#e8e4ec', '#8a5ac0', ROT)), 5) for k in range(n)]; return M


def palace(lod):
    """A Belle Epoque lakefront hotel, 62 m: six floors of butter yellow, white balconies, yellow awnings on every window, two domed pavilions."""
    M = K.Mesh(f'palace-{lod}'); C, D, A = '#f3e2b0', '#d9c48c', '#f2b52e'; bx(M, -31, 31, -9, 7, -2, 21, C); bx(M, -31.4, 31.4, -9.4, 7.4, 21, 21.6, WEI); q0, q1 = (-31, 31, -9, 7), (-28.6, 28.6, -6.6, 4.6); P = lambda q, z: [(q[0], q[2], z), (q[1], q[2], z), (q[1], q[3], z), (q[0], q[3], z)]; a, b = P(q0, 21.6), P(q1, 25.6); [M.face([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], '#6a7478') for i in range(4)]; M.face(b, '#5a6468')
    for s in (-1, 1): bx(M, s * 24 - 5, s * 24 + 5, 7, 9.5, -2, 22.5, C); cyl(M, s * 24, 4.5, 22.5, 24, 5, D, seg(lod, 14, 9, 6)); dome(M, s * 24, 4.5, 24, [(5.2, 0), (4.8, 2), (3.4, 4), (1.2, 5.4), (0, 6.8)], '#6a7478', seg(lod, 14, 9, 6)); bar(M, (s * 24, 4.5, 30.4), (s * 24, 4.5, 33), .1, GOL, 5)
    k = (19, 13, 7)[lod]
    for f in range(6):
        z = .9 + 3.4 * f
        for i in range(k):
            x = -29.5 + 59 * i / (k - 1); Y = 9.5 if abs(abs(x) - 24) < 5 else 7; (glow if (i * 7 + f * 3) % 3 == 0 else lambda *q: bx(M, *q))(x - .65, x + .65, Y, Y + .05, z, z + 2, LYS if (i * 7 + f * 3) % 3 == 0 else '#46565e'); q = [(x - .85, Y + .04, z + 2.3), (x + .85, Y + .04, z + 2.3), (x + .85, Y + .95, z + 1.7), (x - .85, Y + .95, z + 1.7)]; f and (M.face(q, A), M.face(q[::-1], A))
        f and [bx(M, x0, x1, Y, Y + 1.1, z - .35, z - .2, WEI) for x0, x1, Y in ((-18.6, 18.6, 7), (-28.6, -19.4, 9.5), (19.4, 28.6, 9.5))]; f and [bx(M, x0, x1, Y + 1.02, Y + 1.1, z - .2, z + .7, '#e4e0d4') for x0, x1, Y in ((-18.6, 18.6, 7), (-28.6, -19.4, 9.5), (19.4, 28.6, 9.5))]
    bx(M, -6, 6, 7, 13, 3.6, 4.1, WEI); [cyl(M, x, 12.4, -.5, 3.6, .22, WEI, 8) for x in (-5.4, -1.8, 1.8, 5.4)]; return M


def lampe(lod): M = K.Mesh(f'lampe-{lod}'); n = seg(lod, 8, 6, 4); cyl(M, 0, 0, 0, .5, .16, '#24403a', n, .1); cyl(M, 0, 0, .5, 3.6, .06, '#24403a', n); bar(M, (-.5, 0, 3.4), (.5, 0, 3.4), .035, '#24403a', 4); [(G is not None and dome(G, x, 0, 3.5, [(.1, 0), (.19, .14), (.15, .32), (0, .4)], '#fff0cc', n)) for x in (-.5, .5)]; dome(M, 0, 0, 2.5, [(.2, 0), (.34, .12), (0, .4)], '#c84a94', 6); return M
def zug(lod): M = NO.tog(lod); M.name = f'zug-{lod}'; return M
def palme(lod):
    M = K.Mesh(f'palme-{lod}'); n = seg(lod, 8, 6, 4); cyl(M, 0, 0, 0, .7, .55, '#b5623c', n, .66); cyl(M, 0, 0, .7, 3.4, .17, '#7a6248', n, .14); m = (11, 8, 6)[lod]
    for k in range(m):
        a = math.tau * k / m; d = lambda r, z, o=0: (math.cos(a + o) * r, math.sin(a + o) * r, z); q = [d(.1, 3.4), d(1.1, 3.95, .24), d(1.9, 3.4), d(1.1, 3.95, -.24)]; M.face(q, ('#4f7a38', '#5f8a42')[k % 2]); M.face(q[::-1], '#4f7a38')
    [dome(M, math.cos(a) * .42, math.sin(a) * .42, .7, [(.14, 0), (.16, .1), (0, .24)], (ROT, WEI)[i % 2], 5) for i, a in enumerate((0, 1.6, 3.1, 4.7))]; return M


def kirche(lod):
    """A lakeside village church: rubble nave, a square tower with a stone spire and a clock."""
    M = K.Mesh(f'kirche-{lod}'); C = '#cdbf9c'; bx(M, -4, 4, -11, 5, -1.5, 6, C); gable(M, -4, 4, -11, 5, 6, 4, .4, '#9a5f42', C, 'y'); bx(M, -2.6, 2.6, 5, 10.2, -1.5, 14.5, C); bx(M, -2.8, 2.8, 4.8, 10.4, 14.5, 14.9, '#b5a684'); cyl(M, 0, 7.6, 14.9, 24, 3.4, '#a89a80', 4 if lod > 1 else 8, .05); bar(M, (0, 7.6, 23.9), (0, 7.6, 25.6), .05, GOL, 4); p = [(math.cos(t) * .9, 10.25, 12.2 + math.sin(t) * .9) for t in [math.tau * k / 12 for k in range(12)]]; M.face(p[::-1], '#f4f0e0'); bar(M, (0, 10.3, 12.2), (0, 10.3, 12.8), .05, DARK, 3); bar(M, (0, 10.3, 12.2), (.45, 10.3, 12.1), .05, DARK, 3); bx(M, -.9, .9, 10.2, 10.3, 0, 2.6, HOLZ_D); [bx(M, x - .4, x + .4, 10.2, 10.25, 8.6, 10.2, DARK) for x in (-.8, .8)]
    for s in (-1, 1): [glow(*sorted((s * 4, s * 4.05)), y - .4, y + .4, 1.8, 4.4, LYS) for y in (-8.4, -5.2, -2, 1.2)]
    return M


def pedalo(lod):
    M = K.Mesh(f'pedalo-{lod}'); bx(M, -.9, .9, -2, 14, .35, .5, HOLZ_L); [cyl(M, x, y, -2, .9, .09, HOLZ_D, 5) for x in (-.8, .8) for y in (1, 5, 9, 13)]
    for x, y, c in ((2.4, 5, GEL), (2.4, 9, ROT), (-2.4, 6.5, '#2f8ab0'), (-2.4, 10.5, WEI)): [bar(M, (x + s * .55, y - 1.3, 0), (x + s * .55, y + 1.3, 0), .26, c, seg(lod, 7, 5, 4)) for s in (-1, 1)]; bx(M, x - .6, x + .6, y - .7, y + .6, .2, .34, WEI); [bx(M, x + s * .3 - .2, x + s * .3 + .2, y - .6, y - .48, .34, .9, c) for s in (-1, 1)]
    return M


ALL = [bil, bilb, bobil, motorrad, flaggch, flaggat, benk, brunnen, zaun, chalet, chaletb, stadel, kapelle, stand, steinmann, tind, alphorn, bus, holz]
KITS = {'gotthard': ALL + [ospizio, rustico, wehrstein, kutsche, madonna, geroell, marmot],
        'furka': ALL + [belvedere, grandhotel, dampfbahn, eistor, marmot, wehrstein, geroell],
        'glockner': ALL + [maut, gasthof, edelweiss, fraese, snokant, kehre, marmot, geroell],
        'lavaux': [bil, bilb, flaggch, benk, brunnen, stand, bus, alphorn, chillon, rebe, rebhaus, dampfer, segel, rebef, quai, palace, lampe, zug, palme, kirche, pedalo]}


def main():
    global G
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f in fns:
            lods = []
            for l in range(3):
                G = NO.G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = G
            assets[f'al_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'al_{f.__name__}-glow'] = ([g.obj()],)
        G = NO.G = None
        K.export_lods(f'models/alpen/{kit}.json', assets, scale=50, note=f'The Switzerland and Austria row ({kit}) — tools/blender/alpen/alpen.py')


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()

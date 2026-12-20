"""The South Africa row's Blender kits (models/kaap/capepoint.json, franschhoek.json, swartberg.json, chapmans.json: a route loads only its own).
[south africa, 17 Dec 2026]

Built on the Alps, Norway, New Zealand and Spain kits' helpers (kitlib: Z up, metres, real scale, vertex colours, three explicit LODs) and placed
by tools/southafrica_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y. Lit parts: `<name>-glow`.

  Everywhere   za_kar, za_karb, za_bakkie (parked), za_vlag (the flag), za_benk (a picnic table), za_heining (6 m of wire fence), za_kraam (a stall:
               biltong, fruit, a drum braai), za_windpomp (a wind pump over its dam), za_klip (a boulder pile), za_plaashuis (a farmhouse)
  Cape Point   za_vuurtoring (the old lighthouse on its rock), za_pikkewyn (penguins), za_volstruis (ostriches), za_bobbejaan (baboons), za_bontebok,
               za_hek (the reserve's gate), za_walvis (a whale's back and tail), za_skuit (fishing boats), za_wrak (a wreck's ribs), za_trembaan (the
               funicular car), za_winkel (a Simon's Town shop front with its veranda)
  Franschhoek  za_opstal (a Cape Dutch manor), za_kelder (a cellar with a gable), za_wingerd, za_wingerdf (vine rows, near and far), za_monument (the
               three arches), za_vate (barrels), za_trem (a double-deck wine tram), za_trekker (a tractor and grape trailer), za_kerk (a white church),
               za_poort (estate gate posts)
  Swartberg    za_klipmuur (6 m of dry-stone walling), za_karoohuis (a flat-roofed Karoo cottage), za_koedoe (kudu), za_skaap (sheep), za_donkiekar (a
               donkey cart), za_ruine (the old toll house), za_krans (a folded red crag)
  Chapman's    za_galery (8 m of half-tunnel over the road), za_net (8 m of rock-catch fence), za_strandhuis (a glass-and-white villa), za_stadion (the
               stadium), za_rooiwit (the striped lighthouse), za_treiler (trawlers), za_palm, za_reling (6 m of promenade wall and rail), za_branders
               (surfers), za_sambreel (parasols), za_skip (a container ship), za_woonstel (a seafront block), za_lamp (a lamp)

    python3 tools/blender/kaap/kaap.py [kit]        (a Python with the Blender module: pip install bpy)
"""
import math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('alpen', 'norge', 'aotearoa', 'ellada', 'nippon', 'espana', 'france', 'italia'): sys.path.insert(0, os.path.join(B, d))
from france import K, bar, bx, cyl, gable, hip, dome, seg, DARK, GLASS, IRON
import espana as ES
import aotearoa as NZ
import norge as NO

WIT, WIT_D, HOUT, HOUT_D, RIET, RIET_D, GROEN, GROEN_D = '#f6f3ea', '#dcd8cb', '#8a5e38', '#5e3f26', '#8d7c5c', '#6f6148', '#2f5f4a', '#234a39'
ROOI, GEEL, BLOU, STE, STE_D, STE_L, SINK, LYS = '#c23a2a', '#f2b92e', '#2f6f9a', '#a39886', '#877d6c', '#bdb3a1', '#a9b0b2', '#ffd89a'
RKL, RKL_D, RKL_L = '#9c7560', '#80604e', '#b08c74'
G = None


def glow(*a, **k): G is not None and bx(G, *a, **k)
def poly(M, p, c): M.face(p, c); M.face(p[::-1], c)
def disc(M, x, y, z, r, c, n): poly(M, [(x + math.cos(math.tau * k / n) * r, y, z + math.sin(math.tau * k / n) * r) for k in range(n)], c)
def win(M, x, Y, z, w, h, lit=False, s=1, frame=WIT, shut=None, bars=True):
    a = sorted((Y, Y + s * .06)); bx(M, x - w / 2 - .08, x + w / 2 + .08, *a, z - .08, z + h + .08, frame); b = sorted((Y + s * .06, Y + s * .09)); (glow if lit else lambda *q: bx(M, *q))(x - w / 2, x + w / 2, *b, z, z + h, LYS if lit else '#34444e')
    c = sorted((Y + s * .09, Y + s * .11))
    if bars: bx(M, x - .025, x + .025, *c, z, z + h, frame); [bx(M, x - w / 2, x + w / 2, *c, z + h * k / 4 - .02, z + h * k / 4 + .02, frame) for k in (1, 2, 3)]
    if shut: [bx(M, *sorted((x + t * (w / 2 + .08), x + t * (w / 2 + .08 + w * .5))), *sorted((Y, Y + s * .08)), z - .04, z + h + .04, shut) for t in (-1, 1)]


# ---------------------------------------------------------------- everywhere
def kar(lod): return ES.coche(lod, '#e8e6df')
def karb(lod): return ES.coche(lod, '#2f5f86')
def bakkie(lod): return NZ.ute(lod)
def benk(lod): return NZ.picnic(lod)
def klip(lod): M = K.Mesh(f'klip-{lod}'); NO.stones(M, (18, 11, 6)[lod], 5.5, .6, 2.3, ('#b5aa98', '#a89d8a', '#978c79', '#c2b8a6'), 33, lod); return M


def vlag(lod):
    """The South African flag on a 9 m white pole: a green Y between gold and white edges, red above, blue below, black at the hoist."""
    M = K.Mesh(f'vlag-{lod}'); cyl(M, 0, 0, 0, 9, .07, WIT, seg(lod, 8, 6, 4), .04); L, H = 3.2, 2.1; nx, ny = 24, 24; z0 = 8.8 - H; w = lambda x: .22 * math.sin(x * 2.2) * x / L
    def paint(i, j):
        u, v = (i + .5) / nx * 1.5, abs((j + .5) / ny - .5)   # u in flag heights
        d = min(abs(v), 9) if u > .5 else 9; e = (v - (.5 - u)) * .7071 if u < .62 else 9; q = min(d if u > .42 else 9, abs(e))
        if q < .1: return '#1f7a4c'
        inside = u < .5 and v < .5 - u
        if q < .165: return GEEL if inside else WIT
        return '#26241f' if inside else ('#d23a28' if j >= ny / 2 else '#2a3f94')
    for i in range(nx):
        a, b = L * i / nx, L * (i + 1) / nx; j = 0
        while j < ny:
            c = paint(i, j); k = j
            while k < ny and paint(i, k) == c: k += 1
            q = [(a + .06, w(a), z0 + j / ny * H), (b + .06, w(b), z0 + j / ny * H), (b + .06, w(b), z0 + k / ny * H), (a + .06, w(a), z0 + k / ny * H)]; poly(M, q, c); j = k
    return M


def heining(lod): M = K.Mesh(f'heining-{lod}'); [bx(M, x - .05, x + .05, -.05, .05, -.4, 1.2, '#8a7a62') for x in (-3, 0)]; lod < 2 and [bx(M, x - .02, x + .02, -.02, .02, .1, 1.1, '#9a8c74') for x in (-2, -1, 1, 2)]; [bar(M, (-3.05, 0, z), (3.05, 0, z), .012, SINK, 3) for z in ((.3, .6, .85, 1.1) if lod < 2 else (.6, 1.1))]; return M
def person(M, x, y, z, c, hat=None, n=6, skin='#7a4f34'): cyl(M, x, y, z, z + .82, .17, '#33383e', n, .15); cyl(M, x, y, z + .82, z + 1.42, .24, c, n, .18); cyl(M, x, y, z + 1.44, z + 1.7, .12, skin, n); dome(M, x, y, z + 1.66, [(.22 if hat else .13, 0), (.13, .03), (.12, .14), (0, .18)], hat or '#1f1a16', n)


def kraam(lod):
    """A roadside stall: a tin roof on gum poles, crates of peaches, grapes and naartjies, strings of biltong, a half-drum braai smoking."""
    M = K.Mesh(f'kraam-{lod}'); [cyl(M, x, y, -.2, 2.6 + (.3 if y > 0 else 0), .07, HOUT_D, 6) for x in (-2.2, 2.2) for y in (-1.2, 1.4)]; poly(M, [(-2.6, 1.9, 2.95), (2.6, 1.9, 2.95), (2.6, -1.6, 2.5), (-2.6, -1.6, 2.5)], SINK)
    bx(M, -2, 2, .5, 1.3, 0, .9, HOUT); bx(M, -2.2, 2.2, -1.2, -1.1, 0, 2.3, GROEN); R = random.Random(3)
    for k, c in enumerate(('#f0923a', '#6f2f5a', '#f2c24a', '#c8402e')): x = -1.5 + k; bx(M, x - .42, x + .42, .55, 1.25, .9, 1.05, HOUT); lod < 2 and [dome(M, x + R.uniform(-.3, .3), .9 + R.uniform(-.25, .25), 1.03, [(.09, 0), (.1, .07), (0, .16)], c, 5) for _ in range((10, 5)[lod])]
    [bx(M, -1.8 + .3 * k, -1.72 + .3 * k, 1.45, 1.5, 1.9, 2.5, '#5a2a20') for k in range(12 if lod < 2 else 4)]; n = seg(lod, 10, 7, 5); bar(M, (3.1, .6, .85), (4.3, .6, .85), .36, '#2c2a28', n); bx(M, 3.1, 4.3, .24, .96, .86, .92, '#e0703a'); [bar(M, (x, .6 + s * .25, .8), (x, .6 + s * .4, 0), .03, DARK, 4) for x in (3.2, 4.2) for s in (-1, 1)]
    person(M, 3.7, -.3, 0, ROOI, WIT, n); person(M, .4, -.4, 0, GEEL, None, n); return M


def windpomp(lod):
    """A Karoo wind pump: a steel tower, a many-bladed wheel, a tail vane, and the round dam it fills."""
    M = K.Mesh(f'windpomp-{lod}'); H = 9; S = '#8f979a'
    for a in range(4):
        x, y = (1, 1, -1, -1)[a], (1, -1, -1, 1)[a]; x1, y1 = (1, -1, -1, 1)[a], (-1, -1, 1, 1)[a]; bar(M, (x * 1.3, y * 1.3, -.3), (x * .16, y * .16, H), .05, S, 4)
        for k in range((5, 3, 2)[lod]): m = (5, 3, 2)[lod]; z0, z1 = H * k / m, H * (k + 1) / m; r0, r1 = 1.3 - 1.14 * k / m, 1.3 - 1.14 * (k + 1) / m; bar(M, (x * r0, y * r0, z0), (x1 * r1, y1 * r1, z1), .022, S, 3); bar(M, (x * r1, y * r1, z1), (x1 * r1, y1 * r1, z1), .025, S, 3)
    n = (18, 14, 8)[lod]; bar(M, (0, -.6, H + .3), (0, .7, H + .3), .12, DARK, 6)
    for k in range(n): a = math.tau * k / n; c, s = math.cos(a), math.sin(a); c1, s1 = math.cos(a + .24), math.sin(a + .24); poly(M, [(c * .5, .7, H + .3 + s * .5), (c * 1.8, .62, H + .3 + s * 1.8), (c1 * 1.8, .8, H + .3 + s1 * 1.8), (c1 * .5, .76, H + .3 + s1 * .5)], ('#b9c0c2', '#a6aeb0')[k % 2])
    bar(M, (0, -.6, H + .3), (0, -2.1, H + .3), .03, S, 4); poly(M, [(0, -1.8, H - .1), (0, -3.1, H - .3), (0, -3.1, H + .9), (0, -1.8, H + .7)], ROOI); m = seg(lod, 18, 12, 8)
    cyl(M, 5, -1, -.2, 1.5, 2.6, '#b5aa98', m); cyl(M, 5, -1, 1.5, 1.52, 2.35, '#5f8f96', m); bar(M, (0, 0, .6), (3.2, -.7, 1.7), .04, S, 4); return M


def stoep(M, x0, x1, Y, d, z, roof, n, col=WIT, curve=.5):
    """A stoep: a bowed tin roof on posts over a polished red floor."""
    bx(M, x0, x1, Y, Y + d, -.6, .25, '#8f3d2e'); k = 5; P = [(Y + d * i / k, z - curve * (i / k) ** 2 * (1 if curve > 0 else 1)) for i in range(k + 1)]
    for (a, za), (b, zb) in zip(P, P[1:]):
        m = max(2, int((x1 - x0) / .9)); [poly(M, [(x0 + (x1 - x0) * i / m, a, za), (x0 + (x1 - x0) * (i + 1) / m, a, za), (x0 + (x1 - x0) * (i + 1) / m, b, zb), (x0 + (x1 - x0) * i / m, b, zb)], roof if isinstance(roof, str) else roof[i % len(roof)]) for i in range(m)]
    [bx(M, x - .06, x + .06, Y + d - .2, Y + d - .08, .25, P[-1][1], col) for x in [x0 + .15 + (x1 - x0 - .3) * i / (n - 1) for i in range(n)]]


def plaashuis(lod):
    """A whitewashed farmhouse under a green tin roof, a stoep all along the front, a water tank."""
    M = K.Mesh(f'plaashuis-{lod}'); bx(M, -7, 7, -4, 3, -1.2, 3.5, WIT); hip(M, -7, 7, -4, 3, 3.5, 2.3, .4, GROEN); stoep(M, -7, 7, 3, 2.4, 3.2, GROEN, 6); [win(M, x, 3, .9, 1.1, 1.6, x < 0, shut=GROEN_D) for x in (-5, -2.4, 2.4, 5)]; bx(M, -.55, .55, 3, 3.1, .25, 2.5, GROEN_D); bx(M, 3.4, 4.2, -1.4, -.6, 4.8, 7, WIT)
    [win(M, x, -4, .9, 1, 1.3, False, -1) for x in (-4, 0, 4)]; cyl(M, 8.4, -2, -.5, 2.4, 1.1, SINK, seg(lod, 14, 9, 6)); return M


# ---------------------------------------------------------------- Cape Point
def vuurtoring(lod):
    """The old lighthouse on the peak: a stubby white iron tower with a red lantern roof, a walled look-out round it, on a crag."""
    M = K.Mesh(f'vuurtoring-{lod}'); n = seg(lod, 16, 10, 7); NO.stones(M, (28, 16, 9)[lod], 9, 2, 4.5, ('#a89d8a', '#978c79', '#8a8070', '#b5aa98'), 12, lod); dome(M, 0, 0, -3, [(10.5, 0), (9.6, 3), (7.6, 5), (0, 5.2)], '#9a8f7c', 12)
    cyl(M, 0, 0, 2, 3.2, 5.4, WIT_D, n); cyl(M, 0, 0, 3.2, 3.22, 4.9, '#b9ac94', n); cyl(M, 0, 0, 3.2, 8.6, 2.1, WIT, n, 1.7); cyl(M, 0, 0, 8.6, 8.85, 2.3, WIT_D, n); [bar(M, (math.cos(a) * 2.2, math.sin(a) * 2.2, 8.85), (math.cos(a) * 2.2, math.sin(a) * 2.2, 9.7), .03, IRON, 4) for a in [math.tau * k / n for k in range(n)]]
    cyl(M, 0, 0, 8.85, 10.6, 1.25, '#33444c', n); G is not None and cyl(G, 0, 0, 9.1, 10.3, 1.3, LYS, n); dome(M, 0, 0, 10.6, [(1.5, 0), (1.2, .6), (.4, 1.1), (0, 1.2)], ROOI, n); bar(M, (0, 0, 11.7), (0, 0, 12.8), .05, DARK, 4); return M


def pikkewyn(lod):
    """African penguins: ten of them, some upright, some lying on the sand."""
    M = K.Mesh(f'pikkewyn-{lod}'); R = random.Random(7); n = seg(lod, 8, 6, 4); Z, W = '#26282c', '#f4f2ec'
    for k in range((10, 10, 6)[lod]):
        a = k * 2.399; d = .9 * math.sqrt(k + .3); x, y = math.cos(a) * d * 1.6, math.sin(a) * d; f = R.uniform(0, 6.28); c, s = math.cos(f), math.sin(f)
        if k % 5 == 4: bar(M, (x - c * .25, y - s * .25, .13), (x + c * .2, y + s * .2, .16), .13, Z, n); dome(M, x + c * .3, y + s * .3, .12, [(.07, 0), (.08, .07), (0, .15)], Z, n); continue
        dome(M, x, y, 0, [(.1, 0), (.15, .12), (.14, .34), (.08, .46), (0, .5)], Z, n); dome(M, x + c * .045, y + s * .045, .03, [(.09, 0), (.125, .12), (.115, .3), (.05, .4), (0, .42)], W, n)
        dome(M, x + c * .02, y + s * .02, .46, [(.07, 0), (.085, .07), (.05, .14), (0, .16)], Z, n); bar(M, (x + c * .07, y + s * .07, .54), (x + c * .18, y + s * .18, .52), .02, DARK, 4); [bar(M, (x - s * t * .13, y + c * t * .13, .38), (x - s * t * .2, y + c * t * .2, .14), .025, Z, 4) for t in (-1, 1)]
    NO.stones(M, (5, 4, 3)[lod], 3.4, .4, 1.1, ('#bfb5a5', '#b3a898'), 6, lod); return M


def volstruis(lod):
    """Three ostriches, one black-and-white cock, two grey hens, one with its head down."""
    M = K.Mesh(f'volstruis-{lod}'); n = seg(lod, 9, 7, 5)
    for x, y, c, down, f in ((0, 0, '#26231f', False, 0), (2.6, 1.2, '#8a7a66', True, .7), (-2.2, 1.8, '#7c6d5a', False, 2.6)):
        a, b = math.cos(f), math.sin(f); P = lambda u, z: (x + a * u, y + b * u, z); dome(M, x, y, 1.0, [(.2, 0), (.5, .2), (.55, .45), (.35, .75), (0, .85)], c, n); bar(M, P(-.45, 1.5), P(-.8, 1.65), .16, WIT if c[1] == '2' else c, 5); [bar(M, (x - b * s * .14, y + a * s * .14, 1.1), (x - b * s * .14 + a * .05, y + a * s * .14 + b * .05, 0), .05, '#c4998a', 4) for s in (-1, 1)]
        H = (P(1.0, .95), P(1.3, .35)) if down else (P(.55, 1.9), P(.6, 2.5)); bar(M, P(.35, 1.5), H[0], .08, '#c4a596', 5); bar(M, H[0], H[1], .055, '#c4a596', 5); dome(M, *H[1], [(.08, 0), (.1, .06), (0, .16)], '#8f7a68', 5)
    return M


def ape(M, x, y, c, n, f=0, s=1, baby=False):
    a, b = math.cos(f), math.sin(f); P = lambda u, v, z: (x + (a * u - b * v) * s, y + (b * u + a * v) * s, z * s); bar(M, P(-.32, 0, .5), P(.3, 0, .62), .17 * s, c, n); [bar(M, P(u, v, .5), P(u, v, 0), .05 * s, c, 4) for u in (-.28, .28) for v in (-.1, .1)]
    dome(M, *P(.45, 0, .6), [(.1 * s, 0), (.14 * s, .1 * s), (.1 * s, .22 * s), (0, .27 * s)], c, n); bar(M, P(.5, 0, .7), P(.68, 0, .63), .06 * s, '#3a322a', 4); bar(M, P(-.4, 0, .6), P(-.6, 0, .85), .025 * s, c, 4); bar(M, P(-.6, 0, .85), P(-.75, 0, .5), .025 * s, c, 4); baby and ape(M, *P(-.1, 0, 0)[:2], '#4a4034', 4, f, s * .4)
def bobbejaan(lod): M = K.Mesh(f'bobbejaan-{lod}'); n = seg(lod, 7, 6, 4); [ape(M, x, y, c, n, f, s) for x, y, c, f, s in ((0, 0, '#6f6248', .3, 1.15), (1.8, .9, '#7c6e52', 2.2, .95), (-1.7, .6, '#6f6248', 5, .95), (.8, -1.2, '#7c6e52', 1.2, .6), (-.6, 1.6, '#85775a', 3.6, .55))]; return M


def buck(M, x, y, f, s, c, lod, horns=.55, down=False, leg=WIT, face=WIT, spiral=False):
    n = seg(lod, 7, 6, 4); a, b = math.cos(f), math.sin(f); P = lambda u, v, z: (x + (a * u - b * v) * s, y + (b * u + a * v) * s, z * s); bar(M, P(-.6, 0, 1.0), P(.55, 0, 1.08), .27 * s, c, n); bar(M, P(-.62, 0, .95), P(-.45, 0, .95), .24 * s, leg, n); [bar(M, P(u, v, .95), P(u, v, 0), .05 * s, leg, 4) for u in (-.5, .48) for v in (-.14, .14)]
    h = P(1.0, 0, .55) if down else P(.85, 0, 1.6); bar(M, P(.5, 0, 1.12), h, .13 * s, c, n); m = P(1.22, 0, .22) if down else P(1.2, 0, 1.45); bar(M, h, m, .09 * s, face, 5)
    for v in (-1, 1):
        q = [h]; zz = 6 if spiral else 2
        for k in range(1, zz + 1): t = k / zz; q.append((h[0] + (-b * v * (.1 + .16 * t + (.1 * math.sin(t * 9) if spiral else 0)) - a * .25 * t) * s, h[1] + (a * v * (.1 + .16 * t + (.1 * math.sin(t * 9) if spiral else 0)) - b * .25 * t) * s, h[2] + horns * t * s))
        [bar(M, i, j, .035 * s * (1.2 - .6 * k / zz), '#3a322a', 4) for k, (i, j) in enumerate(zip(q, q[1:]))]
def bontebok(lod): M = K.Mesh(f'bontebok-{lod}'); [buck(M, x, y, f, .95, '#6b3a28', lod, down=d) for x, y, f, d in ((0, 0, .2, False), (2.6, 1.6, 2.4, True), (-2.4, 1.2, .9, True), (1, 3.4, 5.4, False))]; return M


def hek(lod):
    """The reserve's gate: two stone booths under one thatched roof, booms up."""
    M = K.Mesh(f'hek-{lod}'); [(bx(M, x - 1.2, x + 1.2, -1.8, 1.8, -.3, 2.8, STE), bx(M, x - 1.22, x + 1.22, -1.2, 1.2, 1.1, 2.2, '#2c3a42'), glow(x - .6, x + .6, 1.8, 1.83, 1.1, 2.1, LYS)) for x in (0, 5)]; hip(M, -2.4, 7.4, -3.2, 3.2, 3.3, 3, .5, RIET); [bar(M, (x, y, -.2), (x, y, 3.4), .12, HOUT_D, 6) for x in (-2.2, 2.5, 7.2) for y in (-3, 3)]
    cyl(M, -2.8, .8, 0, 1.1, .15, GROEN, 8); bar(M, (-2.8, .8, 1.05), (-3.8, .8, 6), .07, WIT, 5); [bar(M, (-2.92 - .2 * k, .8, 1.7 + 1 * k), (-3.02 - .2 * k, .8, 2.2 + 1 * k), .085, ROOI, 5) for k in range(5)]; return M


def walvis(lod):
    """A southern right whale: a long black back awash, and a second one's tail lifted from the water."""
    M = K.Mesh(f'walvis-{lod}'); n = seg(lod, 12, 9, 6); C = '#2c3036'; P = [(-7, -.9, .5), (-4, .1, 1.5), (0, .35, 1.9), (4, .05, 1.6), (6.6, -.5, 1)]; [bar(M, (a, 0, z0), (b, 0, z1), (r0 + r1) / 2, C, n) for (a, z0, r0), (b, z1, r1) in zip(P, P[1:])]; [dome(M, x, y, 1.1, [(.3, 0), (.2, .25), (0, .35)], '#cfc6b4', 5) for x, y in ((5.6, .3), (6.1, -.2), (5, -.4))]
    bar(M, (-13, 5, -1), (-12.5, 5, 2.4), .55, C, n); [poly(M, [(-12.5, 5, 2.3), (-12.6, 5 + s * 1.6, 3.5), (-12.9, 5 + s * 3, 3.6), (-12.3, 5 + s * 1.5, 2.9)], C) for s in (-1, 1)]
    for x, y, r in ((0, 0, 8), (-12.6, 5, 2.2)): m = 20; [poly(M, [(x + math.cos(a) * r, y + math.sin(a) * r * .35, .1), (x + math.cos(b) * r, y + math.sin(b) * r * .35, .1), (x + math.cos(b) * r * 1.12, y + math.sin(b) * r * .46, .08), (x + math.cos(a) * r * 1.12, y + math.sin(a) * r * .46, .08)], '#eaf2f2') for a, b in [(math.tau * k / m, math.tau * (k + .7) / m) for k in range(m)]]
    return M


def skuit(lod):
    M = K.Mesh(f'skuit-{lod}')
    for x, y, c in ((0, 0, ROOI), (7, 3, BLOU), (-6, 4, GEEL)): ES.hull(M, x, y, -.2, 6, 2, 1, c, WIT, n=seg(lod, 9, 7, 5)); bx(M, x - .6, x + .6, y - 1.2, y, .4, 1.7, WIT); bx(M, x - .62, x + .62, y - 1.1, y - .1, 1.1, 1.5, '#34444e')
    return M


def wrak(lod):
    """What the beach keeps of a steamer: rusted ribs, a boiler, plates half under the sand."""
    M = K.Mesh(f'wrak-{lod}'); C = ('#8a4a2c', '#6f3a24', '#a05a34'); n = seg(lod, 10, 8, 5)
    for k in range((9, 7, 5)[lod]): x = -8 + 2 * k * 9 / (9, 7, 5)[lod]; h = 1.2 + 1.5 * abs(math.sin(k * 1.9)); [(bar(M, (x, s * .6, -.6), (x, s * 2.1, h * .5), .12, C[k % 3], 4), bar(M, (x, s * 2.1, h * .5), (x + .1, s * 2.3, h), .1, C[(k + 1) % 3], 4)) for s in (-1, 1) if (k * 3 + s) % 5]
    bar(M, (-2, 0, .5), (1.8, 0, .6), 1.1, C[0], n); bar(M, (-9, 0, 0), (9, 0, .1), .2, C[1], 5); poly(M, [(4, 2.1, -.2), (8, 2.2, -.2), (7.6, 2.4, 1.4), (4.6, 2.3, 1)], C[2]); return M


def trembaan(lod):
    """The funicular's car, waiting on its rails."""
    M = K.Mesh(f'trembaan-{lod}'); [bar(M, (-9, y, .3), (9, y, 2.4), .07, IRON, 4) for y in (-.6, .6)]; [bx(M, x - .12, x + .12, -1, 1, -.4, .25 + (x + 9) / 18 * 2, STE) for x in range(-8, 9, 4)]
    bx(M, -3.6, 3.6, -1.2, 1.2, 1.4, 2.3, '#e0b22e'); bx(M, -3.5, 3.5, -1.16, 1.16, 2.3, 3.5, '#2c3a42'); bx(M, -3.7, 3.7, -1.3, 1.3, 3.5, 3.75, WIT); [bx(M, x - .07, x + .07, *sorted((s * 1.14, s * 1.22)), 2.3, 3.5, '#e0b22e') for x in (-3.5, -1.8, 0, 1.8, 3.5) for s in (-1, 1)]; return M


def winkel(lod, C='#ecdcb4', T=GROEN):
    """A Victorian shop in a naval town: a parapet front, a tin veranda over the pavement, cast-iron lace."""
    M = K.Mesh(f'winkel-{lod}'); bx(M, -5, 5, -6, 4, -1.2, 7.6, C); bx(M, -5.2, 5.2, 3.8, 4.2, 7.6, 8.5, WIT); bx(M, -2, 2, 3.8, 4.15, 8.5, 9.4, WIT); gable(M, -2, 2, 3.8, 4.15, 9.4, .7, 0, WIT, WIT, 'y'); stoep(M, -5, 5, 4, 2.6, 4, (T, WIT), 5, T, .6); [win(M, x, 4, 4.9, 1, 1.9, x != 0) for x in (-3.4, 0, 3.4)]
    [(glow(x - 1.3, x + 1.3, 4, 4.05, .8, 2.7, LYS), bx(M, x - 1.4, x + 1.4, 4, 4.03, .25, 2.8, T)) for x in (-3, 3)]; bx(M, -.6, .6, 4, 4.06, .25, 2.6, HOUT_D); lod < 2 and [bx(M, x - .03, x + .03, 6.4, 6.46, 3, 3.35, WIT) for x in [-4.8 + .3 * k for k in range(33)]]; return M
def winkelb(lod): M = winkel(lod, '#b9d0d4', '#8f3d2e'); M.name = f'winkelb-{lod}'; return M


# ---------------------------------------------------------------- Franschhoek
def holbol(M, x, Y, w, z0, h, d, lod, col=WIT):
    """A Cape Dutch gable w wide at its foot: convex and concave curves up to a small pediment, d thick, facing +y and -y."""
    H = [(1, 0), (.98, .18), (.8, .24), (.74, .34), (.8, .46), (.66, .56), (.46, .6), (.4, .72), (.44, .8), (.3, .84), (.26, .92), (0, 1)] if lod < 2 else [(1, 0), (.95, .2), (.74, .34), (.66, .56), (.42, .7), (.28, .88), (0, 1)]
    P = [(x - a * w / 2, z0 + b * h) for a, b in H]; P += [(x + a * w / 2, z0 + b * h) for a, b in H[::-1][1:]]; c = (x, z0)
    for (ax, az), (bx_, bz) in zip(P, P[1:]):
        M.face([(c[0], Y, c[1]), (ax, Y, az), (bx_, Y, bz)], col); M.face([(c[0], Y - d, c[1]), (ax, Y - d, az), (bx_, Y - d, bz)][::-1], col); q = [(ax, Y, az), (ax, Y - d, az), (bx_, Y - d, bz), (bx_, Y, bz)]; poly(M, q, WIT_D)
def opstal(lod):
    """A Cape Dutch manor: long whitewashed walls, a thatched roof, a curled gable over the door and one at each end, green shutters, a stoep with benches."""
    M = K.Mesh(f'opstal-{lod}'); bx(M, -13, 13, -4, 4, -1.5, 3.9, WIT); gable(M, -12.7, 12.7, -4, 4, 3.9, 4.6, .45, RIET, WIT, 'x'); bx(M, -12.6, 12.6, -.3, .3, 8.4, 8.75, RIET_D); gable(M, -2.8, 2.8, 0, 4.2, 3.9, 4, .1, RIET, WIT, 'y'); holbol(M, 0, 4.35, 6.4, 3.5, 5.6, .5, lod); bx(M, -3.2, 3.2, 3.9, 4.35, -1, 3.6, WIT)
    for s in (-1, 1):   # the end gables stand across the house
        H = [(4.2, 0), (4.1, 1), (3.3, 1.3), (3.2, 2.2), (2.2, 3.1), (1.9, 4), (.9, 4.6), (0, 5.4)]; P = [(-a, 3.6 + b) for a, b in H] + [(a, 3.6 + b) for a, b in H[::-1][1:]]
        for X in (s * 13.05, s * 12.6): [poly(M, [(X, 0, 3.6), (X, a, z), (X, b, w)], WIT) for (a, z), (b, w) in zip(P, P[1:])]
        [poly(M, [(s * 13.05, a, z), (s * 12.6, a, z), (s * 12.6, b, w), (s * 13.05, b, w)], WIT_D) for (a, z), (b, w) in zip(P, P[1:])]; bx(M, *sorted((s * 13, s * 13.08)), -.4, .4, 5, 6, '#34444e')
    [win(M, x, 4, .8, 1.5, 2.2, abs(x) < 9, shut=GROEN) for x in (-11, -8, -5, 5, 8, 11)]; bx(M, -.9, .9, 4.35, 4.45, 0, 2.6, GROEN_D); glow(-.8, .8, 4.45, 4.48, 2.05, 2.5, LYS); win(M, 0, 4.35, 5, 1, 1.3, True); bx(M, -13, 13, 4, 7, -1.5, .12, '#a5654a'); bx(M, -13, 13, 6.9, 7, .12, .5, WIT); bx(M, -1.4, 1.4, 6.8, 7.1, .12, .5, '#a5654a')
    [bx(M, s * 3.9 - .9, s * 3.9 + .9, 4.5, 5, .12, .6, WIT) for s in (-1, 1)]; [win(M, x, -4, .8, 1.2, 1.8, False, -1) for x in (-9, -3, 3, 9)]; return M


def kelder(lod):
    """The estate's cellar: a long white barn with a gable at its end, big arched doors, lanterns."""
    M = K.Mesh(f'kelder-{lod}'); bx(M, -5, 5, -14, 8, -1.5, 4.4, WIT); gable(M, -5, 5, -14, 7.8, 4.4, 4, .3, RIET, WIT, 'y'); holbol(M, 0, 8.3, 11, 4.2, 5.6, .5, lod); p = [(math.cos(math.pi * k / 8) * 1.7, 8.36, 2.2 + math.sin(math.pi * k / 8) * 1.5) for k in range(9)]; M.face([(1.7, 8.36, 0), *p, (-1.7, 8.36, 0)][::-1], GROEN_D); M.face([(1.7, 8.36, 0), *p, (-1.7, 8.36, 0)], GROEN_D)
    bx(M, -5, 5, 8, 8.3, -1, 4.3, WIT); glow(-2.6, -2.3, 8.35, 8.6, 2.4, 2.9, LYS); glow(2.3, 2.6, 8.35, 8.6, 2.4, 2.9, LYS); [glow(*sorted((s * 5, s * 5.04)), y - .3, y + .3, 2.2, 3.4, LYS) for s in (-1, 1) for y in (-11, -7, -3, 1, 5)]; win(M, 0, 8.3, 5.6, .9, 1.2, True); return M


LOOF = ('#5f7d30', '#6f8a38', '#7d9642', '#8aa24a', '#a39a44')
def hedge(M, x0, x1, y, lod, R, per):
    """[tree pilot, 20 Dec 2026] a row of vines in leaf: a thin dark heart, and over it leaves of their own, each at its own angle, with shoots standing out of the top (they were folded boxes)."""
    n = max(1, round((x1 - x0) / (2.4, 4, 12)[lod]))
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; w, t = (.12, 1.15) if lod < 2 else (.34, 1.4); bx(M, a, b, y - w, y + w, .5, t + R.uniform(-.06, .08), ('#56722d', '#56722d', '#66823a')[lod])
    if lod == 2: return
    for k in range(round((x1 - x0) * per)):
        x = R.uniform(x0, x1); u = R.random(); z = .48 + .95 * u ** .8 + (R.uniform(.05, .4) if R.random() < .12 else 0); s = R.choice((-1, 1)); d = s * (.1 + .24 * math.sin(math.pi * min(1, .15 + u * .8))) * R.uniform(.7, 1.2); L = (.29, .46)[lod] * R.uniform(.8, 1.3)
        yaw, tip = R.uniform(-.9, .9), R.uniform(-.5, .45); ux, uy, uz = math.cos(yaw), math.sin(yaw) * s, 0.; vx, vy, vz = -math.sin(yaw) * .3, s * math.cos(tip) * .55, -.8 + tip * .4; c = LOOF[min(4, int(u * 3.2 + R.random() * 1.4))]; p = (x, y + d, z)
        q = [(p[0] + (ux * a + vx * b) * L, p[1] + (uy * a + vy * b) * L, p[2] + (uz * a + vz * b) * L) for a, b in ((0, -.6), (.62, 0), (0, .85), (-.62, 0))]; M.face(q if s > 0 else q[::-1], c)


def vine(M, x0, x1, y, n, R, lod, post=True):
    post and [bx(M, x - .05, x + .05, y - .05, y + .05, -.4, 1.6, HOUT) for x in ([x0 + (x1 - x0) * k / 5 for k in range(6)] if lod < 2 else (x0, x1))]; lod < 2 and [bar(M, (x0, y, z), (x1, y, z), .012, SINK, 3) for z in (.9, 1.45)]
    hedge(M, x0, x1, y, lod, R, (15, 5, 0)[lod])
def wingerd(lod, w=24):
    """Six rows of trellised vines, 24 m along x and 12 m deep, a red rose at each row's end, grapes under the leaves."""
    M = K.Mesh(f'wingerd-{lod}'); R = random.Random(5); M.face([(-w / 2, .8, .04), (w / 2, .8, .04), (w / 2, -12.4, .04), (-w / 2, -12.4, .04)][::-1], '#a58c66')
    for r in range(6): y = -2.3 * r; vine(M, -w / 2, w / 2, y, 0, R, lod); lod < 2 and [dome(M, s * (w / 2 + .3), y, .5, [(.12, 0), (.2, .2), (0, .42)], ROOI, 5) for s in (-1, 1)]; lod < 1 and [dome(M, -w / 2 + 1.1 * k + .5, y + .2, .42, [(0, 0), (.08, .1), (.1, .22), (0, .28)], '#4a2348', 4) for k in range(20)]
    return M
def wingerdf(lod):
    """A block of vines for the slopes, 50 m along x and 22 m deep: long hedges of leaf, light enough for hundreds."""
    M = K.Mesh(f'wingerdf-{lod}'); R = random.Random(6); M.face([(-25, 1, .02), (25, 1, .02), (25, -21.5, .02), (-25, -21.5, .02)][::-1], '#a58c66')
    for r in range((9, 9, 5)[lod]): y = -2.4 * r * (1 if lod < 2 else 1.9); hedge(M, -25, 25, y, lod, R, (4, 1, 0)[lod])
    return M


def monument(lod):
    """The Huguenot memorial: three tall arches joined at the top, a colonnade curving behind, a figure before them on a globe, a pool."""
    M = K.Mesh(f'monument-{lod}'); C = '#d9d0bd'; n = (12, 8, 5)[lod]; A = [math.tau * k / 3 + math.pi / 2 for k in range(3)]
    for a in A:
        P = [(math.cos(a) * 5.2 * math.cos(t) ** .8, math.sin(a) * 5.2 * math.cos(t) ** .8, 1 + 11.5 * math.sin(t)) for t in [math.pi / 2 * .97 * k / n for k in range(n + 1)]]; [bar(M, p, q, .55, C, 6) for p, q in zip(P, P[1:])]
    dome(M, 0, 0, 12, [(1, 0), (.9, .6), (0, 1)], C, 8); bar(M, (0, 0, 12.8), (0, 0, 14.4), .09, GEEL, 5); bar(M, (-.5, 0, 13.9), (.5, 0, 13.9), .08, GEEL, 5); cyl(M, 0, 0, -.6, 1, 7, STE_L, seg(lod, 24, 16, 9)); dome(M, 0, 0, 1, [(.5, 0), (.95, .5), (.95, 1), (.5, 1.6), (0, 1.8)], '#b9ae98', 9); cyl(M, 0, 0, 2.7, 4.6, .45, '#cfc5b0', 8, .22); dome(M, 0, 0, 4.6, [(.18, 0), (.2, .2), (0, .45)], '#cfc5b0', 7)
    cyl(M, 0, 12, -.4, .35, 4.2, STE_L, seg(lod, 22, 14, 9)); cyl(M, 0, 12, .35, .37, 3.8, '#5f9ab0', seg(lod, 22, 14, 9)); m = (15, 11, 7)[lod]; Q = [(math.cos(t) * 17, math.sin(t) * 13 - 1) for t in [math.pi * (1.02 + .96 * k / (m - 1)) for k in range(m)]]
    [cyl(M, x, y, -.4, 4.2, .34, C, (8, 6, 4)[lod]) for x, y in Q]; [bar(M, (a[0], a[1], 4.5), (b[0], b[1], 4.5), .42, C, 4) for a, b in zip(Q, Q[1:])]; return M


def vate(lod):
    M = K.Mesh(f'vate-{lod}'); n = seg(lod, 12, 8, 6)
    for x, z in ((-1.5, .45), (-.5, .45), (.5, .45), (1.5, .45), (-1, 1.28), (0, 1.28), (1, 1.28), (-.5, 2.1), (.5, 2.1)): bar(M, (x, -.6, z), (x, .6, z), .44, HOUT, n); [disc(M, x, y, z, .43, '#b58a58', n) for y in (-.58, .58)]; [bar(M, (x, y - .04, z), (x, y + .04, z), .455, IRON, n) for y in (-.45, .45)]
    return M


def trem(lod):
    """The wine tram: a double-decker, dark green and cream, open above, 13 m along x."""
    M = K.Mesh(f'trem-{lod}'); C, W = '#234a39', '#efe6cc'; bx(M, -6, 6, -1.2, 1.2, .5, 1.5, C); bx(M, -5.9, 5.9, -1.16, 1.16, 1.5, 2.7, '#2c3a42'); bx(M, -6.1, 6.1, -1.25, 1.25, 2.7, 3.1, W); bx(M, -6.1, 6.1, -1.25, 1.25, 3.1, 3.7, C); bx(M, -6.2, 6.2, -1.35, 1.35, 5.3, 5.5, W); [bx(M, x - .05, x + .05, *sorted((s * 1.14, s * 1.24)), 1.5, 5.3, W) for x in (-5.9, -3.9, -1.9, 0, 1.9, 3.9, 5.9) for s in (-1, 1)]
    n = seg(lod, 12, 8, 5); [(bar(M, (x, s * .6, .42), (x, s * .85, .42), .42, DARK, n), disc(M, x, s * .84, .42, .4, '#4a4e50', n)) for x in (-4, -2.6, 2.6, 4) for s in (-1, 1)]; lod < 2 and [person(M, x, y, 2.9, c, None, 5, k) for x, y, c, k in ((-4, .5, ROOI, '#7a4f34'), (-2, -.5, GEEL, '#e0b392'), (1, .5, BLOU, '#e0b392'), (3, -.4, WIT, '#7a4f34'))]; [glow(x - .8, x + .8, *sorted((s * 1.16, s * 1.19)), 1.6, 2.6, LYS) for x in (-2.9, 1) for s in (-1, 1)]; return M


def trekker(lod): M = ES.F.tracteur(lod) if hasattr(ES, 'F') else __import__('france').tracteur(lod); M.name = f'trekker-{lod}'; return M


def kerk(lod):
    """A white Dutch Reformed church: gables with curls, tall pointed windows in green, a small belfry."""
    M = K.Mesh(f'kerk-{lod}'); bx(M, -5, 5, -12, 6, -1.5, 6.4, WIT); gable(M, -5, 5, -12, 5.6, 6.4, 5, .4, '#5c6266', WIT, 'y'); holbol(M, 0, 6.3, 11, 6, 6.6, .6, lod); bx(M, -5.2, 5.2, 6, 6.3, -1, 6.2, WIT); bx(M, -.9, .9, 5.6, 6.5, 12.2, 14.4, WIT); hip(M, -.9, .9, 5.6, 6.5, 14.4, 1.6, .2, '#5c6266'); bx(M, -1, 1, 6.3, 6.4, 0, 3, GROEN_D)
    [glow(x - .5, x + .5, 6.3, 6.36, 1.6, 4.8, LYS) for x in (-3.2, 3.2)]
    for s in (-1, 1): [glow(*sorted((s * 5, s * 5.05)), y - .55, y + .55, 1.6, 4.9, LYS) for y in (-10, -6.6, -3.2, .2, 3.6)]; [bx(M, *sorted((s * 5, s * 5.7)), y - .35, y + .35, -1, 4.6, WIT) for y in (-11.6, -8.3, -4.9, -1.5, 1.9, 5.3)]
    return M


def poort(lod):
    """An estate's gateway: white walls curving to two posts with urns, iron gates open."""
    M = K.Mesh(f'poort-{lod}')
    for s in (-1, 1):
        bx(M, s * 3 - .45, s * 3 + .45, -.45, .45, -.6, 2.9, WIT); bx(M, s * 3 - .6, s * 3 + .6, -.6, .6, 2.9, 3.1, WIT_D); dome(M, s * 3, 0, 3.1, [(.18, 0), (.4, .4), (.2, .8), (0, 1)], WIT, 8); P = [(s * (3.45 + .9 * k), -.14 * k * k, 2.2 - .28 * k) for k in range(6)]
        for (x, y, z), (a, b, c) in zip(P, P[1:]): [poly(M, [(x, y + d, -.6), (a, b + d, -.6), (a, b + d, c), (x, y + d, z)], WIT) for d in (-.15, .15)]; poly(M, [(x, y - .15, z), (a, b - .15, c), (a, b + .15, c), (x, y + .15, z)], WIT_D)
        [bar(M, (s * 2.5, -.2 * k - .2, .1), (s * 2.5, -.2 * k - .2, 2 - .04 * k), .025, DARK, 4) for k in range(10 if lod < 2 else 4)]; [bar(M, (s * 2.5, -.1, z), (s * 2.5, -2.1, z), .03, DARK, 4) for z in (.3, 1.5)]
    return M


# ---------------------------------------------------------------- the Swartberg
def wall(M, w, h, n, rows, R, cols, y0=-.35, y1=.35, z0=-1.6):
    for j in range(rows):
        a, b = z0 + (h - z0) * j / rows, z0 + (h - z0) * (j + 1) / rows; x = -w / 2
        while x < w / 2 - .05: q = min(w / 2, x + w / n * R.uniform(.7, 1.4)); o = R.uniform(-.05, .05); bx(M, x + .015, q - .015, y0 + o, y1 + o, a + .01, b - .01, R.choice(cols)); x = q
def klipmuur(lod): M = K.Mesh(f'klipmuur-{lod}'); wall(M, 6.1, .75, (9, 6, 3)[lod], (6, 4, 2)[lod], random.Random(9), (RKL, RKL_D, RKL_L, '#94806e', '#a89078')); return M


def karoohuis(lod):
    """A Karoo cottage: thick white walls, a flat roof behind a moulded parapet, blue-green shutters, a bowed tin stoep."""
    M = K.Mesh(f'karoohuis-{lod}'); bx(M, -6, 6, -4.5, 3.5, -1.2, 4.5, WIT); bx(M, -6.15, 6.15, -4.65, 3.65, 4.5, 4.75, WIT_D); bx(M, -5.8, 5.8, -4.3, 3.3, 4.75, 4.8, SINK); T = '#4f8f92'; stoep(M, -6, 6, 3.5, 2.4, 3.5, ('#8f3d2e', WIT), 5, WIT, .55); [win(M, x, 3.5, .8, 1.2, 1.8, x < 0, shut=T) for x in (-3.8, 3.8)]; bx(M, -.6, .6, 3.5, 3.6, .25, 2.7, T)
    [win(M, x, -4.5, .9, 1, 1.4, False, -1, shut=T) for x in (-3, 3)]; bx(M, 4, 5, -2, -1, 4.7, 6.3, WIT); [dome(M, x, 5.4, .25, [(.25, 0), (.32, .3), (.4, .7), (0, 1)], c, 6) for x, c in ((-5.2, ROOI), (-2, '#6d8450'), (2, '#e0409a'))]; return M


def koedoe(lod): M = K.Mesh(f'koedoe-{lod}'); buck(M, 0, 0, .4, 1.35, '#8f7a62', lod, 1.0, leg='#8f7a62', face='#6f5c48', spiral=True); buck(M, 2.6, 1.8, 2.3, 1.15, '#9c866c', lod, .02, down=True, leg='#9c866c', face='#7c6852'); buck(M, -2.3, 1.5, 1.2, 1.15, '#9c866c', lod, .02, leg='#9c866c', face='#7c6852'); lod < 2 and [bx(M, x - .012, x + .012, -.4, .4, 1.15, 1.72, WIT) for x in (-.5, -.2, .1, .4)]; return M
def skaap(lod): M = NZ.hipi(lod); M.name = f'skaap-{lod}'; return M


def donkiekar(lod):
    """A Karoo donkey cart: two donkeys, a flat cart on car wheels, a family aboard."""
    M = K.Mesh(f'donkiekar-{lod}'); n = seg(lod, 10, 8, 5); bx(M, -2.2, .6, -.8, .8, .7, .95, '#4f8f92'); [bx(M, -2.2, .6, *sorted((s * .75, s * .8)), .95, 1.35, '#4f8f92') for s in (-1, 1)]; [bar(M, (-.9, s * .85, .36), (-.9, s * 1.02, .36), .36, DARK, n) for s in (-1, 1)]; [disc(M, -.9, s * 1.0, .36, .35, '#6f6a62', n) for s in (-1, 1)]; [bar(M, (.5, s * .2, .8), (3.2, s * .35, .95), .04, HOUT_D, 4) for s in (-1, 1)]
    for y in (-.5, .5):
        c = ('#8a8074', '#74695c')[y > 0]; bar(M, (1.9, y, .95), (3, y, 1), .25, c, n); [bar(M, (x, y + v, .9), (x, y + v, 0), .055, c, 4) for x in (2, 2.9) for v in (-.12, .12)]; bar(M, (2.95, y, 1.1), (3.4, y, 1.5), .13, c, n); bar(M, (3.4, y, 1.5), (3.75, y, 1.3), .09, '#bdb3a1', 5); [bar(M, (3.35, y + s * .06, 1.55), (3.25, y + s * .12, 1.88), .03, c, 4) for s in (-1, 1)]
    [person(M, x, y, .55, c, h, n) for x, y, c, h in ((0, 0, ROOI, '#e0c48a'), (-1.1, .3, GEEL, None), (-1.6, -.35, '#4f8a5a', WIT))]; return M


def ruine(lod):
    """The old toll house: roofless stone walls, a chimney still standing."""
    M = K.Mesh(f'ruine-{lod}'); R = random.Random(4); C = (RKL, RKL_D, RKL_L, '#9a7a62')
    for x0, x1, y0, y1, h in ((-4, -1.2, 2.6, 3.1, 2.4), (.2, 4, 2.6, 3.1, 1.7), (-4, 4, -3.1, -2.6, 2.8), (-4.3, -3.8, -3, 3, 3), (3.8, 4.3, -3, 3, 1.6)):
        m, r = (int(max(x1 - x0, y1 - y0) / .6) if lod < 2 else 3), (6, 4, 2)[lod]
        for i in range(m):
            t0, t1 = i / m, (i + 1) / m; X = (x0 + (x1 - x0) * t0, x0 + (x1 - x0) * t1) if x1 - x0 > 1 else (x0, x1); Y = (y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1) if x1 - x0 <= 1 else (y0, y1); H = h * R.uniform(.75, 1.05); [bx(M, *X, *Y, -.6 + (H + .6) * j / r, -.6 + (H + .6) * (j + 1) / r - .02, R.choice(C)) for j in range(r)]
    bx(M, -4.6, -3.4, -.7, .7, 0, 5.2, RKL_D); NO.stones(M, (8, 5, 3)[lod], 4.5, .25, .6, (RKL, RKL_L), 3, lod); return M


def krans(lod): M = K.Mesh(f'krans-{lod}'); NZ.cragm(M, 14, 13, 9, 57, lod, (RKL, RKL_D, RKL_L), moss=False); return M


# ---------------------------------------------------------------- Chapman's Peak and the city
def galery(lod):
    """8.2 m (along x) of the half-tunnel: a concrete roof slab over the road, held by the cliff side (+y) wall, open to the sea, its outer edge a deep beam."""
    M = K.Mesh(f'galery-{lod}'); C, D = '#b9b2a4', '#9a9385'; w = 4.1; bx(M, -w, w, -5.6, 6.2, 5.6, 6.3, C); bx(M, -w, w, -6, -5.3, 5.2, 6.9, D); bx(M, -w, w, 5.6, 6.6, -1.5, 5.6, D); [bx(M, x - .22, x + .22, -5.6, 5.8, 5.2, 5.6, D) for x in (-2.7, 0, 2.7)]; poly(M, [(-w, 6.4, 6.3), (w, 6.4, 6.3), (w, 12, 11), (-w, 12, 11)], '#8f8672'); poly(M, [(-w, -5.4, 6.4), (w, -5.4, 6.4), (w, 6.4, 6.6), (-w, 6.4, 6.6)], '#a89d8a'); return M
def net(lod): M = K.Mesh(f'net-{lod}'); [bar(M, (x, 0, -.4), (x, -1, 4.4), .09, SINK, 5) for x in (-4, 0)]; [bar(M, (-4.05, -.95 * t, -.0 + 4.3 * t), (4.05, -.95 * t, 4.3 * t), .03, SINK, 3) for t in ((.1, .4, .7, 1) if lod < 2 else (.1, 1))]; lod < 2 and [bar(M, (x, -.1, .4), (x, -.95, 4.3), .018, SINK, 3) for x in [-4 + .8 * k for k in range((11, 5)[lod])]]; return M


def strandhuis(lod):
    """A villa over the Atlantic: white terraces stepped back, walls of glass, a pool's blue edge, palms in tubs."""
    M = K.Mesh(f'strandhuis-{lod}')
    for f, (w, y0, y1) in enumerate(((8, -6, 5), (7.4, -6, 3), (6, -6, 1))):
        z = 3.4 * f; bx(M, -w, w, y0, y1, z - (3 if f == 0 else 0), z + 3.1, '#e9e6de'); bx(M, -w - .4, w + .4, y0, y1 + 1.6, z + 3.1, z + 3.4, WIT); k = (6, 6, 3)[lod]; [(glow if (i + f) % 3 else lambda *q: bx(M, *q))(-w + .4 + (2 * w - .8) * i / k + .08, -w + .4 + (2 * w - .8) * (i + 1) / k - .08, y1, y1 + .05, z + .25, z + 2.8, LYS if (i + f) % 3 else '#4a6472') for i in range(k)]
        f < 2 and bx(M, -w - .3, w + .3, y1 + 1.5, y1 + 1.55, z + 3.4, z + 4.3, '#a9c8cf')
    bx(M, -6, 2, 6.8, 9.4, -2, .1, STE_L); bx(M, -5.7, 1.7, 7.1, 9.2, .1, .13, '#3fb0c4'); bx(M, -8, 8, 5, 10, -3, 0, WIT_D); return M
def woonstel(lod, C='#f0e8d8', T='#d8784a', f=7):
    """A seafront block of flats: curved balconies, rounded corners, its deck chairs pulled out."""
    M = K.Mesh(f'woonstel-{lod}'); H = 3.1 * f + 1; bx(M, -9, 9, -7, 5, -1.5, H, C); n = seg(lod, 12, 8, 5); cyl(M, -9, 1, -1.5, H, 4, C, n); k = (5, 5, 3)[lod]; bx(M, -9.2, 9.2, -7.2, 5.2, H, H + .5, T)
    for q in range(f):
        z = 1 + 3.1 * q; bx(M, -7, 8.6, 5, 6.4, z - .25, z, WIT); bx(M, -7, 8.6, 6.32, 6.4, z, z + .95, T if q % 2 else WIT_D); [(glow if (i * 3 + q) % 4 == 0 else lambda *a: bx(M, *a))(x - 1.1, x + 1.1, 5, 5.05, z + .1, z + 2.4, LYS if (i * 3 + q) % 4 == 0 else '#3a5562') for i, x in [(i, -5.6 + 12.8 * i / (k - 1)) for i in range(k)]]; cyl(M, -9, 1, z + .6, z + 2.2, 4.04, '#3a5562', n)
    return M
def woonstelb(lod): M = woonstel(lod, '#dfe8ea', '#4f8f9a', 9); M.name = f'woonstelb-{lod}'; return M


def stadion(lod):
    """The stadium at Green Point: a great oval bowl, 270 m long, in a pale wavy skin, lit from inside at dusk."""
    M = K.Mesh(f'stadion-{lod}'); n = (72, 40, 24)[lod]; P = lambda r, z, t: (math.cos(t) * 135 * r, math.sin(t) * 108 * r, z); T = [math.tau * k / n for k in range(n + 1)]; h = lambda t: 42 + 7 * math.cos(2 * t)
    rows = [(.9, -6), (.96, 8), (1, 22), (.985, 34)]
    for a, b in zip(T, T[1:]):
        q = [P(r, z, a) for r, z in rows] + [P(.94, h(a), a)]; w = [P(r, z, b) for r, z in rows] + [P(.94, h(b), b)]
        for i in range(len(q) - 1): (G if G is not None and i in (1, 2) and int(a * n / math.tau + .5) % 3 == 0 else M).face([q[i], w[i], w[i + 1], q[i + 1]], '#f2dcc0' if i in (1, 2) and int(a * n / math.tau + .5) % 3 == 0 else ('#e4e2dc', '#d6d6d2', '#e9e7e1', '#dcdad4')[i])
        poly(M, [P(.94, h(a), a), P(.94, h(b), b), P(.55, 33, b), P(.55, 33, a)], '#c9d2d4'); M.face([P(.55, 33, a), P(.55, 33, b), P(.5, 0, b), P(.5, 0, a)][::-1], '#8f9a9a')
    return M


def rooiwit(lod):
    """The lighthouse at Green Point: a stout square tower, its walls in slanting stripes of red and white, a balcony and a lantern."""
    M = K.Mesh(f'rooiwit-{lod}'); H, w = 16, 3.1; n = (14, 10, 7)[lod]; bx(M, -9, -3.1, -3.5, 3.5, -1, 4, WIT); hip(M, -9, -3.1, -3.5, 3.5, 4, 1.6, .3, ROOI)
    for s in range(4):   # each wall: slanted bands
        a = math.pi / 2 * s; c, d = math.cos(a), math.sin(a); X = lambda u, z: (c * u - d * w, d * u + c * w, z); m = (8, 5, 3)[lod]
        for i in range(m):
            u0, u1 = -w + 2 * w * i / m, -w + 2 * w * (i + 1) / m
            for j in range(n * 2 + 8):
                z0, z1 = [-4 + (j + e) * 1.45 for e in (0, 1)]; k0, k1 = u0 * .55, u1 * .55; q = [(u0, z0 + k0), (u1, z0 + k1), (u1, z1 + k1), (u0, z1 + k0)]; q = [X(u, max(-1, min(H, z))) for u, z in q]
                if q[2][2] - q[1][2] > .01 or q[3][2] - q[0][2] > .01: M.face(q[::-1], (ROOI, WIT)[j % 2])
    bx(M, -3.7, 3.7, -3.7, 3.7, H, H + .4, WIT); [bx(M, *q, H + .4, H + 1.4, WIT) for q in ((-3.7, 3.7, 3.6, 3.7), (-3.7, 3.7, -3.7, -3.6), (3.6, 3.7, -3.7, 3.7), (-3.7, -3.6, -3.7, 3.7))]; k = seg(lod, 12, 8, 6); cyl(M, 0, 0, H + .4, H + 3.4, 1.5, '#33444c', k); G is not None and cyl(G, 0, 0, H + 1.2, H + 3, 1.56, '#fff0c0', k); dome(M, 0, 0, H + 3.4, [(1.8, 0), (1.4, .8), (0, 1.5)], ROOI, k); return M


def treiler(lod): M = NO.skoyte(lod, '#b9432e'); M.name = f'treiler-{lod}'; return M
def treilerb(lod): M = NO.skoyte(lod, '#2f7a86'); M.name = f'treilerb-{lod}'; return M
def skip(lod):
    """A container ship at anchor in Table Bay, 180 m along x."""
    M = K.Mesh(f'skip-{lod}'); C = '#2f4a5f'; P = [(-90, -13), (70, -13), (92, 0), (70, 13), (-90, 13)]; Q = [(x * (.97 if x > 80 else 1), y * .92) for x, y in P]
    for (a, b), (c, d), (e, f), (g, h) in zip(P, P[1:] + P[:1], Q, Q[1:] + Q[:1]): M.face([(e, f, -2), (g, h, -2), (g, h, 2), (e, f, 2)], '#8f3d2e'); M.face([(e, f, 2), (g, h, 2), (c, d, 13), (a, b, 13)], C)
    M.face([(x, y, 13) for x, y in P], '#6f7a7c'); bx(M, -78, -66, -12, 12, 13, 38, WIT); [bx(M, -66, -65.9, -11, 11, z, z + 1.2, '#34444e') for z in (18, 22, 26, 30, 35)]; bx(M, -84, -80, -3, 3, 13, 36, ROOI); R = random.Random(8); w = (6.1, 6.1, 12.4)[lod]; x = -62
    while x < 62:
        for y in ((-11.5, -3.8, 3.9) if lod else [-11.5 + 2.6 * k for k in range(9)]): bx(M, x, x + w - .4, y, y + (7.4 if lod else 2.4), 13, 13 + 2.6 * R.randint(2, 5), R.choice((ROOI, BLOU, '#4f8a5a', '#d8784a', '#8f9a9a', GEEL, '#6f4a7a')))
        x += w
    return M


def palm(lod):
    M = K.Mesh(f'palm-{lod}'); n = seg(lod, 8, 6, 4); H = 9; P = [(.5 * (k / 5) ** 2, 0, H * k / 5) for k in range(6)]; [bar(M, a, b, .24 - .02 * k, ('#8a7358', '#7c664e')[k % 2], n) for k, (a, b) in enumerate(zip(P, P[1:]))]; m = (16, 11, 7)[lod]; T = P[-1]
    for k in range(m):
        a = math.tau * k / m * 1.0; e = .3 + .9 * ((k * 7) % m) / m; R_ = 2.9; d = lambda r, o=0: (T[0] + math.cos(a + o) * r, math.sin(a + o) * r); p1, p2 = d(R_ * .55), d(R_); z1, z2 = H + 1.1 * math.cos(e), H + .9 * math.cos(e) - 1.5 * e; l, r = d(R_ * .55, .2), d(R_ * .55, -.2)
        poly(M, [(T[0], 0, H), (*l, z1 - .2), (*p2, z2), (*p1, z1 + .12)], ('#5f8a42', '#527a3a')[k % 2]); poly(M, [(T[0], 0, H), (*p1, z1 + .12), (*p2, z2), (*r, z1 - .2)], ('#6d984c', '#5f8a42')[k % 2])
    dome(M, T[0], 0, H - .7, [(.2, 0), (.42, .3), (.3, .8), (0, 1)], '#9a7a4a', n); return M


def reling(lod): M = K.Mesh(f'reling-{lod}'); bx(M, -3.05, 3.05, -.3, .3, -2, .55, STE_L); bx(M, -3.05, 3.05, -.36, .36, .55, .65, WIT_D); [bx(M, x - .04, x + .04, -.04, .04, .65, 1.25, WIT) for x in ((-2.5, -1.5, -.5, .5, 1.5, 2.5) if lod < 2 else (-2, 2))]; [bar(M, (-3.05, 0, z), (3.05, 0, z), .03, WIT, 4) for z in (.95, 1.25)]; return M
def lamp(lod): M = K.Mesh(f'lamp-{lod}'); n = seg(lod, 8, 6, 4); cyl(M, 0, 0, 0, 6, .08, '#3a4a4c', n, .05); bar(M, (0, 0, 6), (0, 1, 6.35), .04, '#3a4a4c', 4); bx(M, -.13, .13, .7, 1.4, 6.3, 6.42, '#3a4a4c'); glow(-.1, .1, .75, 1.35, 6.25, 6.3, LYS); return M


def branders(lod):
    """Surfers: three on a long white wave, two paddling behind it."""
    M = K.Mesh(f'branders-{lod}'); n = seg(lod, 7, 6, 4); m = (14, 8, 5)[lod]
    for k in range(m):
        x0, x1 = -16 + 32 * k / m, -16 + 32 * (k + 1) / m; h = lambda x: 1.7 * max(.06, math.cos(x / 16 * math.pi / 2)); a, b = h(x0), h(x1)
        for (y0, z0), (y1, z1), c in (((-2.4, 0), (-.6, .7), '#4fa0a8'), ((-.6, .7), (0, 1), '#79c0c0'), ((0, 1), (.7, .75), '#f4f8f6'), ((.7, .75), (1.8, 0), '#e6f0f0')): poly(M, [(x0, y0, z0 * a), (x1, y0, z0 * b), (x1, y1, z1 * b), (x0, y1, z1 * a)], c)
    for x, y, z, c in ((-6, 1.2, .7, ROOI), (1, 1.1, .95, '#26282c'), (8, 1.3, .6, BLOU)): bar(M, (x - 1, y, z - .05), (x + 1, y + .2, z + .05), .14, WIT, 5); [bar(M, (x + t, y + .1, z + .1), (x, y + .1, z + .8), .08, '#26282c', 4) for t in (-.35, .35)]; cyl(M, x, y + .1, z + .75, z + 1.3, .17, c, n); dome(M, x, y + .1, z + 1.32, [(.1, 0), (.12, .1), (0, .24)], '#7a4f34', n); bar(M, (x - .6, y, z + 1.1), (x + .6, y + .25, z + 1.15), .05, '#7a4f34', 4)
    for x, y in ((-3, -7), (5, -9)): bar(M, (x, y - 1, .1), (x, y + 1, .12), .16, GEEL, 5); bar(M, (x, y - .7, .28), (x, y + .5, .32), .14, '#26282c', n); dome(M, x, y + .6, .25, [(.1, 0), (.11, .1), (0, .22)], '#4a3826', n)
    return M
def sambreel(lod):
    M = K.Mesh(f'sambreel-{lod}'); n = 8
    for x, y, a, b in ((0, 0, ROOI, WIT), (3.4, 1.4, GEEL, WIT), (-3.2, 1.8, BLOU, WIT), (1.2, 4.2, '#e0409a', WIT)):
        bar(M, (x, y, -.2), (x + .2, y, 2.2), .03, WIT, 4); T = [math.tau * k / n for k in range(n + 1)]; [poly(M, [(x + .2, y, 2.5), (x + .2 + math.cos(p) * 1.3, y + math.sin(p) * 1.3, 2), (x + .2 + math.cos(q) * 1.3, y + math.sin(q) * 1.3, 2)], (a, b)[k % 2]) for k, (p, q) in enumerate(zip(T, T[1:]))]; bx(M, x - .5, x + .3, y + .6, y + 2.4, .03, .08, a)
    return M


ALL = [kar, karb, bakkie, vlag, benk, heining, kraam, klip]
KITS = {'capepoint': ALL + [vuurtoring, pikkewyn, volstruis, bobbejaan, bontebok, hek, walvis, skuit, wrak, trembaan, winkel, winkelb, reling, lamp],
        'franschhoek': ALL + [windpomp, plaashuis, opstal, kelder, wingerd, wingerdf, monument, vate, trem, trekker, kerk, poort, skuit, skaap, bobbejaan],
        'swartberg': ALL + [windpomp, plaashuis, klipmuur, karoohuis, koedoe, skaap, donkiekar, ruine, krans, volstruis, bobbejaan, kerk],
        'chapmans': [f for f in ALL if f not in (klip, heining)] + [net, woonstel, woonstelb, stadion, rooiwit, treiler, treilerb, skip, reling, lamp, branders, sambreel, skuit, bobbejaan]   }


def main():
    global G
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f in fns:
            lods = []
            for l in range(3):
                G = NO.G = NZ.G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = G
            assets[f'za_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'za_{f.__name__}-glow'] = ([g.obj()],)
        G = NO.G = NZ.G = None
        K.export_lods(f'models/kaap/{kit}.json', assets, scale=50, note=f'The South Africa row ({kit}) — tools/blender/kaap/kaap.py')


if __name__ == '__main__': main()

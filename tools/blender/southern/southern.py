"""The Australia row's Blender kits (models/southern/apostles.json, silverton.json, falls.json, sydney.json: a route loads only its own).
[australia, 17 Dec 2026]

Built on the South Africa, Alps, Norway, New Zealand and Spain kits' helpers (kitlib: Z up, metres, real scale, vertex colours, three explicit LODs)
and placed by tools/australia_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y. Lit parts: `<name>-glow`.

  Everywhere   au_kar, au_karb, au_ute, au_van (parked), au_flag, au_bench, au_fence (6 m of post and wire), au_stall (a sausage sizzle), au_roo (kangaroos),
               au_rocks, au_sign (a yellow wildlife diamond)
  Apostles     au_stack, au_stackb, au_stackc (limestone sea stacks in their surf), au_arch (the arch at sea), au_boardwalk (a look-out), au_heli, au_cows,
               au_hay, au_pub (a seaside hotel), au_surfclub, au_jetty, au_surfers
  Silverton    au_hotel (an outback stone hotel), au_headframe (a mine's winding tower), au_spoil (the black line of lode), au_emu, au_windpump, au_turbine (a wind
               turbine), au_roadtrain, au_tank, au_ruin, au_church, au_camel, au_ironhouse, au_galah
  Falls Creek  au_lodge, au_lodgeb, au_powerhouse (Bogong's hydro station), au_penstock, au_snowpole, au_koala, au_logs, au_cabin, au_cockatoo, au_lift
  Sydney       au_opera (the Opera House), au_bridge (the Harbour Bridge: arch, deck, pylons, approaches), au_ferry, au_wharf, au_cathedral, au_tower (the
               needle over the city), au_townhall, au_office, au_officeb (towers), au_lamp, au_rail (6 m of quay rail), au_yacht, au_liner, au_bus, au_steps, au_ibis

    python3 tools/blender/southern/southern.py [kit]        (a Python with the Blender module: pip install bpy)
"""
import math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('kaap', 'alpen', 'norge', 'aotearoa', 'ellada', 'nippon', 'espana', 'france', 'italia'): sys.path.insert(0, os.path.join(B, d))
from france import K, bar, bx, cyl, gable, hip, dome, seg, DARK, GLASS, IRON
import espana as ES
import aotearoa as NZ
import norge as NO
import kaap as ZA
from kaap import poly, disc

WHT, WHT_D, WOOD, WOOD_D, GREEN, GREEN_D, RED, GOLD, BLUE = '#f5f2e8', '#dcd7c8', '#8f7352', '#63503a', '#2f5f48', '#22493a', '#b23a2a', '#f2b92e', '#1f3f78'
LIM, LIM_D, LIM_L, SND, SND_D, TIN, TIN_D, GLS, LYS = '#d2a873', '#b08650', '#e6c795', '#c9a271', '#a98454', '#b4bab8', '#8d9492', '#34505e', '#ffd89a'
G = None


def glow(*a, **k): G is not None and bx(G, *a, **k)
def win(M, x, Y, z, w, h, lit=False, s=1, frame=WHT): a = sorted((Y, Y + s * .06)); bx(M, x - w / 2 - .08, x + w / 2 + .08, *a, z - .08, z + h + .08, frame); b = sorted((Y + s * .06, Y + s * .09)); (glow if lit else lambda *q: bx(M, *q))(x - w / 2, x + w / 2, *b, z, z + h, LYS if lit else GLS); c = sorted((Y + s * .09, Y + s * .11)); bx(M, x - .03, x + .03, *c, z, z + h, frame); bx(M, x - w / 2, x + w / 2, *c, z + h / 2 - .03, z + h / 2 + .03, frame)
def veranda(M, x0, x1, Y, d, z, n, roof=TIN, post=WHT, floor=WOOD, rise=.7):
    """A deep outback veranda: a sloping iron roof on posts over boards."""
    bx(M, x0, x1, Y, Y + d, -.5, .25, floor); m = max(3, int((x1 - x0) / 1.1)); [poly(M, [(x0 + (x1 - x0) * i / m, Y, z + rise), (x0 + (x1 - x0) * (i + 1) / m, Y, z + rise), (x0 + (x1 - x0) * (i + 1) / m, Y + d + .2, z), (x0 + (x1 - x0) * i / m, Y + d + .2, z)], (roof, TIN_D if roof == TIN else roof)[i % 2]) for i in range(m)]
    [bx(M, x - .07, x + .07, Y + d - .2, Y + d - .06, .25, z + .05, post) for x in [x0 + .1 + (x1 - x0 - .2) * i / (n - 1) for i in range(n)]]; bx(M, x0, x1, Y + d - .16, Y + d - .1, z - .35, z - .05, post)


# ---------------------------------------------------------------- everywhere
def kar(lod): return ES.coche(lod, '#d8d6cc')
def karb(lod): return ES.coche(lod, '#7a2f2a')
def ute(lod): return NZ.ute(lod)
def van(lod): return NZ.camper(lod)
def bench(lod): return NZ.picnic(lod)
def fence(lod): return ZA.heining(lod)
def rocks(lod): M = K.Mesh(f'rocks-{lod}'); NO.stones(M, (16, 10, 6)[lod], 5, .5, 1.8, (LIM, LIM_D, LIM_L), 41, lod); return M
def sign(lod): M = K.Mesh(f'sign-{lod}'); bx(M, -.05, .05, -.05, .05, -.4, 2.3, TIN_D); [poly(M, [(0, .06 + d, 1.35 - e), (.68 + e, .06 + d, 2.03), (0, .06 + d, 2.71 + e), (-.68 - e, .06 + d, 2.03)], c) for d, e, c in ((0, .06, DARK), (.01, 0, GOLD))]; [bar(M, a, b, .05, DARK, 4) for a, b in (((-.2, .09, 1.75), (-.05, .09, 2.0)), ((-.05, .09, 2.0), (.1, .09, 2.3)), ((-.05, .09, 2.0), (-.35, .09, 1.95)), ((.1, .09, 2.3), (.2, .09, 2.25)))]; return M


def flag(lod):
    """The Australian flag on a 9 m white pole."""
    M = K.Mesh(f'flag-{lod}'); cyl(M, 0, 0, 0, 9, .07, WHT, seg(lod, 8, 6, 4), .04); L, H = 4, 2; nx, ny = 40, 20; z0 = 8.8 - H; w = lambda x: .22 * math.sin(x * 2) * x / L
    S = [(1, .5, .28, 7), (3, 1.72, .14, 7), (2.5, 1.1, .14, 7), (3.45, 1.22, .14, 7), (3, .33, .14, 7), (3.25, .85, .08, 5)]
    def paint(i, j):
        x, y = (i + .5) / nx * L, (j + .5) / ny * H
        for a, b, r, n in S:
            if math.hypot(x - a, y - b) < r * .95: return WHT
        if x < 2 and y > 1:
            u, v = x - 1, y - 1.5; d = min(abs(u * .5 - v), abs(u * .5 + v)) / 1.118
            if abs(u) < .1 or abs(v) < .1: return '#c8102e'
            if abs(u) < .18 or abs(v) < .18: return WHT
            if d < .045: return '#c8102e'
            if d < .12: return WHT
        return '#12246a'
    for i in range(nx):
        a, b = L * i / nx, L * (i + 1) / nx; j = 0
        while j < ny:
            c = paint(i, j); k = j
            while k < ny and paint(i, k) == c: k += 1
            q = [(a + .06, w(a), z0 + j / ny * H), (b + .06, w(b), z0 + j / ny * H), (b + .06, w(b), z0 + k / ny * H), (a + .06, w(a), z0 + k / ny * H)]; poly(M, q, c); j = k
    return M


def stall(lod):
    """A sausage sizzle: a striped marquee, a hotplate smoking, bread and onions, an esky, two volunteers in aprons."""
    M = K.Mesh(f'stall-{lod}'); n = seg(lod, 8, 6, 4); [cyl(M, x, y, 0, 2.3, .04, TIN, 5) for x in (-2, 2) for y in (-1.4, 1.4)]; m = 8
    for k in range(m):
        a, b = -2.1 + 4.2 * k / m, -2.1 + 4.2 * (k + 1) / m; c = (GREEN, GOLD)[k % 2]; [poly(M, [(a, s * 1.5, 2.3), (b, s * 1.5, 2.3), (b, 0, 3.2), (a, 0, 3.2)], c) for s in (-1, 1)]; poly(M, [(a, 1.5, 2.3), (b, 1.5, 2.3), (b, 1.5, 2.0), (a, 1.5, 2.0)], c)
    bx(M, -1.8, .4, .5, 1.2, .82, .9, WHT); [bar(M, (x, .85, 0), (x, .85, .82), .03, TIN_D, 4) for x in (-1.6, .2)]; bx(M, .7, 1.9, .5, 1.2, .5, .95, '#2c2a28'); bx(M, .75, 1.85, .55, 1.15, .95, .98, '#55504a'); lod < 2 and [bar(M, (.85 + .13 * k, .65, 1.01), (.85 + .13 * k, 1.0, 1.01), .03, '#8a4a2c', 4) for k in range(8)]
    bx(M, -1.7, -1.1, -.6, -.2, 0, .45, BLUE); bx(M, -1.72, -1.08, -.62, -.18, .45, .52, WHT); [cyl(M, -1.5 + .3 * k, .8, .9, 1.12, .04, c, 5) for k, c in enumerate((RED, GOLD, RED))]; ZA.person(M, 1.3, 0, 0, WHT, GREEN, n, '#d8a888'); ZA.person(M, -.7, 0, 0, '#7aa0b8', '#c8b48a', n, '#e0b392'); return M


def roo(lod):
    """Kangaroos: a tall grey standing guard, two grazing, one with a joey."""
    M = K.Mesh(f'roo-{lod}'); n = seg(lod, 8, 6, 4)
    for x, y, f, up, s, c in ((0, 0, .3, True, 1.0, '#8a7a68'), (2.4, 1.2, 2.4, False, .9, '#94826c'), (-2.1, .9, 5.2, False, .85, '#7e6e5c'), (.8, 3, 1.3, True, .85, '#9c8468')):
        a, b = math.cos(f), math.sin(f); P = lambda u, v, z: (x + (a * u - b * v) * s, y + (b * u + a * v) * s, z * s)
        if up: hip_, ch, hd = P(-.15, 0, .55), P(.08, 0, 1.15), P(.2, 0, 1.62)
        else: hip_, ch, hd = P(-.3, 0, .6), P(.35, 0, .62), P(.78, 0, .28)
        bar(M, hip_, ch, .2 * s, c, n); dome(M, hip_[0], hip_[1], hip_[2] - .28 * s, [(.12 * s, 0), (.29 * s, .22 * s), (.2 * s, .45 * s), (0, .5 * s)], c, n); bar(M, ch, hd, .1 * s, c, n); m = P(.42, 0, 1.56) if up else P(.98, 0, .12); bar(M, hd, m, .075 * s, c, 5); bar(M, hip_, P(-.75, 0, .14), .1 * s, c, n); bar(M, P(-.75, 0, .14), P(-1.35, 0, .05), .055 * s, c, 5)
        for v in (-1, 1): bar(M, P(-.15, v * .17, .5), P(.12, v * .18, .28), .1 * s, c, 5); bar(M, P(.12, v * .18, .28), P(-.12, v * .18, .06), .05 * s, c, 4); bar(M, P(-.15, v * .18, .04), P(.32, v * .18, .04), .045 * s, '#4a4036', 4); bar(M, (hd[0], hd[1], hd[2] + .05 * s), (hd[0] - b * v * .06 * s, hd[1] + a * v * .06 * s, hd[2] + .27 * s), .035 * s, c, 4); q = (ch[0] - b * v * .12 * s, ch[1] + a * v * .12 * s, ch[2]); bar(M, q, (q[0] + a * .22 * s, q[1] + b * .22 * s, q[2] - .25 * s), .035 * s, '#5a4c40', 4)
    return M


# ---------------------------------------------------------------- the Twelve Apostles
def stack(lod, H=45, R=11, sd=1, M=None, x=0, y=0):
    """A limestone stack: banded gold and grey, undercut at the waterline, ragged on top, white water round it."""
    M = M or K.Mesh(f'stack-{lod}'); r = random.Random(sd); n = (16, 11, 7)[lod]; m = (13, 8, 4)[lod]; J = [r.uniform(.8, 1.2) for _ in range(n)]; off = [r.uniform(0, 6.28) for _ in range(3)]
    def rad(t, a, i): w = .9 - .2 * t + (.22 * max(0, 1 - t * 7)) * -1 + .07 * math.sin(a * 3 + off[0] + t * 4) + .05 * math.sin(t * 31 + off[1]) + .1 * math.sin(a * 2 + off[2]); return R * w * (.9 + .1 * J[i])
    Z = [-3 + (H + 3) * k / m for k in range(m + 1)]; P = [[(x + math.cos(math.tau * i / n) * rad(k / m, math.tau * i / n, i) * 1.15, y + math.sin(math.tau * i / n) * rad(k / m, math.tau * i / n, i) * .88, Z[k] + (r.uniform(-1.6, 1.6) if k == m else 0)) for i in range(n)] for k in range(m + 1)]
    for k in range(m):
        c = ('#8f7a58', LIM_D, LIM, '#c59a62', LIM_L, '#b89060', LIM, '#dcb884')[min(7, k) if k < 2 else 1 + (k * 5 + sd) % 7]; [M.face([P[k][i], P[k][(i + 1) % n], P[k + 1][(i + 1) % n], P[k + 1][i]], c) for i in range(n)]
    M.face(P[m], '#8f9a5a'); NO.surf(M, R * 1.02, R * 1.55, n, sd, z=.2); return M
def stackb(lod): M = K.Mesh(f'stackb-{lod}'); stack(lod, 38, 14, 5, M); stack(lod, 22, 7, 8, M, 27, 8); return M
def stackc(lod): M = K.Mesh(f'stackc-{lod}'); stack(lod, 50, 8.5, 12, M); stack(lod, 11, 8, 17, M, -18, -9); stack(lod, 6, 5, 19, M, -27, 3); return M
def arch(lod):
    """The arch standing off the coast: two limestone legs under one thick beam of cliff top."""
    M = K.Mesh(f'arch-{lod}'); stack(lod, 24, 12, 23, M, -23); stack(lod, 24, 13, 29, M, 24); r = random.Random(7); n = (14, 9, 5)[lod]
    for i in range(n):
        a, b = -23 + 47 * i / n, -23 + 47 * (i + 1) / n; lo = lambda x: 13 + 8.5 * math.sqrt(max(0, 1 - ((x - .5) / 17) ** 2)) if abs(x - .5) < 17 else 13
        for y0, y1, s in ((-9, -9, -1), (9, 9, 1)):
            for j, c in ((0, LIM), (1, LIM_L)): q = [(a, y0, lo(a) + (25 - lo(a)) * j / 2), (b, y0, lo(b) + (25 - lo(b)) * j / 2), (b, y0, lo(b) + (25 - lo(b)) * (j + 1) / 2), (a, y0, lo(a) + (25 - lo(a)) * (j + 1) / 2)]; poly(M, q, c)
        poly(M, [(a, -9, lo(a)), (b, -9, lo(b)), (b, 9, lo(b)), (a, 9, lo(a))], LIM_D); M.face([(a, -9.4, 25), (b, -9.4, 25), (b, 9.4, 25), (a, 9.4, 25)], '#8f9a5a')
    return M


def boardwalk(lod):
    """A cliff-top look-out: a timber deck on posts, rails of wire, two visitors at the edge."""
    M = K.Mesh(f'boardwalk-{lod}'); bx(M, -6, 6, -3, 3, .5, .65, WOOD); bx(M, -1.2, 1.2, 3, 10, .3, .45, WOOD); [bx(M, x - .09, x + .09, y - .09, y + .09, -2.5, 1.75, WOOD_D) for x in (-6, -3, 0, 3, 6) for y in (-3, 3) if not (y > 0 and x == 0)]; [bar(M, a, b, .04, TIN_D, 4) for z in (1.1, 1.7) for a, b in (((-6, -3, z), (6, -3, z)), ((-6, -3, z), (-6, 3, z)), ((6, -3, z), (6, 3, z)), ((-6, 3, z), (-1.3, 3, z)), ((1.3, 3, z), (6, 3, z)))]
    lod < 2 and [bx(M, -6 + .5 * k, -5.97 + .5 * k, -3, 3, .65, .66, WOOD_D) for k in range(25)]; [ZA.person(M, x, -2.2, .65, c, h, 6, '#e0b392') for x, c, h in ((-2, BLUE, '#d8c49a'), (-1.2, RED, None))]; return M


def heli(lod):
    """A joy-flight helicopter."""
    M = K.Mesh(f'heli-{lod}'); n = seg(lod, 10, 8, 5); bar(M, (-1.3, 0, 1.3), (1.2, 0, 1.3), .85, RED, n); dome(M, 1.2, 0, .5, [(.5, 0), (.95, .5), (.8, 1.1), (0, 1.5)], GLS, n); bar(M, (-1.3, 0, 1.6), (-5.6, 0, 2), .2, RED, n); poly(M, [(-5.4, 0, 1.9), (-6.1, 0, 3.1), (-5.8, 0, 3.1), (-5, 0, 2)], WHT); cyl(M, 0, 0, 2.1, 2.7, .12, IRON, 5); [poly(M, [(0, -.12 * s, 2.7), (s * 4.8 * a, s * 4.8 * b - .12, 2.62), (s * 4.8 * a, s * 4.8 * b + .12, 2.62), (0, .12 * s, 2.7)], IRON) for s in (-1, 1) for a, b in ((.9, .42), (-.42, .9))]
    [(bar(M, (-1.6, s * .95, .1), (1.6, s * .95, .1), .06, IRON, 4), bar(M, (-.8, s * .95, .1), (-.6, s * .5, .7), .04, IRON, 4), bar(M, (.8, s * .95, .1), (.6, s * .5, .7), .04, IRON, 4)) for s in (-1, 1)]; return M


def cows(lod): M = ES.vacas(lod); M.name = f'cows-{lod}'; return M
def hay(lod): M = NZ.hay(lod); M.name = f'hay-{lod}'; return M
def pub(lod, C='#f0e6cc', T=GREEN):
    """A two-storey seaside hotel: a deep balcony on iron posts right round the front, lace under its rail, tall chimneys."""
    M = K.Mesh(f'pub-{lod}'); bx(M, -10, 10, -7, 4, -1.2, 7.6, C); hip(M, -10, 10, -7, 4, 7.6, 2.6, .4, TIN); bx(M, -10, 10, 4, 7, 3.75, 3.95, WOOD); veranda(M, -10.2, 10.2, 4, 3, 7, 8, TIN, WHT); bx(M, -10, 10, 6.85, 6.95, 4.75, 4.9, T); lod < 2 and [bx(M, x - .025, x + .025, 6.88, 6.93, 3.95, 4.8, WHT) for x in [-10 + .4 * k for k in range(51)]]
    [(win(M, x, 4, 1, 1.2, 1.9, True), win(M, x, 4, 4.5, 1.1, 2, k % 2 == 0)) for k, x in enumerate((-8, -5, 5, 8))]; [win(M, x, 4, 4.5, 1.1, 2, True) for x in (-1.8, 1.8)]; bx(M, -1.3, 1.3, 4, 4.08, .25, 2.9, T); bx(M, -3.6, 3.6, 7.02, 7.12, 2.9, 3.7, T); bx(M, -3.4, 3.4, 7.12, 7.14, 3.0, 3.6, GOLD); [bx(M, x - .5, x + .5, -3, -2, 8, 12, '#a8654a') for x in (-6, 6)]; return M


def surfclub(lod):
    """A surf life saving club: a pale two-storey box with a look-out and a wide deck, boards stacked below, the red-and-yellow flags."""
    M = K.Mesh(f'surfclub-{lod}'); bx(M, -8, 8, -5, 4, -1, 6.4, '#cfe0e0'); bx(M, -8.3, 8.3, -5.3, 6.8, 6.4, 6.7, WHT); bx(M, -8, 8, 4, 6.6, 3.1, 3.3, WOOD); [bx(M, x - .1, x + .1, 6.3, 6.5, 0, 6.4, WHT) for x in (-7.8, -2.6, 2.6, 7.8)]; bx(M, 2, 6, -4, 0, 6.7, 9.4, '#cfe0e0'); bx(M, 1.6, 6.4, -4.4, .4, 9.4, 9.6, RED); glow(2.3, 5.7, 0, .04, 7.4, 9, LYS); [glow(x - 1.1, x + 1.1, 4, 4.05, 3.6, 5.8, LYS) for x in (-6, -3, 0, 3, 6)]; [bx(M, x - 1.3, x + 1.3, 4, 4.05, .2, 2.6, BLUE) for x in (-5, 0, 5)]
    [bar(M, (-6 + .5 * k, 4.4, .3), (-6 + .5 * k, 4.7, 2.7), .14, c, 5) for k, c in enumerate((GOLD, RED, WHT, BLUE))]
    for x in (-10.5, 10.5): bar(M, (x, 8, 0), (x, 8, 3.2), .04, WHT, 4); poly(M, [(x, 8, 2.6), (x + 1, 8, 2.6), (x + 1, 8, 3.1), (x, 8, 3.1)], RED); poly(M, [(x, 8, 2.1), (x + 1, 8, 2.1), (x + 1, 8, 2.6), (x, 8, 2.6)], GOLD)
    return M


def jetty(lod): M = K.Mesh(f'jetty-{lod}'); bx(M, -1.8, 1.8, 0, 62, 1.9, 2.15, WOOD); [cyl(M, x, y, -5, 2.6, .2, WOOD_D, seg(lod, 7, 5, 4)) for x in (-1.6, 1.6) for y in range(2, 62, 5)]; bx(M, -4, 4, 54, 62, 1.9, 2.15, WOOD); bx(M, -1, 1, 57, 59, 2.15, 4.4, WHT); gable(M, -1, 1, 57, 59, 4.4, .8, .2, RED, WHT, 'y'); bar(M, (2.6, 60, 2.1), (2.6, 60, 5), .12, TIN_D, 6); bar(M, (2.6, 60, 5), (4.4, 61, 5.6), .09, TIN_D, 5); return M
def surfers(lod): M = ZA.branders(lod); M.name = f'surfers-{lod}'; return M


# ---------------------------------------------------------------- Broken Hill and Silverton
def hotel(lod):
    """An outback hotel: one long low storey of rendered stone, an iron roof, a veranda on rough posts, a bench, two barrels, a hitching rail."""
    M = K.Mesh(f'hotel-{lod}'); C = '#d9bf94'; bx(M, -9, 9, -5, 3, -1, 4, C); bx(M, -9.2, 9.2, 2.6, 3.2, 4, 5.4, C); bx(M, -3, 3, 2.6, 3.2, 5.4, 6.2, C); hip(M, -9, 9, -5, 2.6, 4, 1.9, .2, TIN); veranda(M, -9.2, 9.2, 3.2, 3, 3.1, 7, TIN, WOOD, '#a98c68', .5); bx(M, -2.7, 2.7, 3.2, 3.28, 4.25, 5.2, '#7a3a2c'); bx(M, -2.5, 2.5, 3.28, 3.3, 4.4, 5.05, '#f0dca6')
    [win(M, x, 3.2, 1, 1.1, 1.6, k % 2 == 0) for k, x in enumerate((-7.2, -4.4, 4.4, 7.2))]; bx(M, -.8, .8, 3.2, 3.28, .25, 2.6, GREEN); [ZA.cyl(M, x, 5.4, .25, 1.2, .35, WOOD, seg(lod, 9, 7, 5)) for x in (-8, 8.2)]; bx(M, 1.6, 3.6, 4.2, 4.7, .6, .7, WOOD_D); bar(M, (-6, 8.2, 1), (-2, 8.2, 1), .07, WOOD_D, 5); [bar(M, (x, 8.2, -.2), (x, 8.2, 1), .07, WOOD_D, 5) for x in (-6, -4, -2)]; bx(M, 5.4, 6.4, -3, -2, 4.6, 7, '#a8654a'); return M


def headframe(lod):
    """A mine's winding tower: a steel lattice on four legs, two big sheave wheels, its back-stays and engine house."""
    M = K.Mesh(f'headframe-{lod}'); C = '#7a5a48'; H = 26; n = seg(lod, 16, 10, 7)
    for x, y in ((-3, -3), (3, -3), (3, 3), (-3, 3)): bar(M, (x, y, -1), (x * .55, y * .55, H), .25, C, 4)
    for k in range((6, 4, 2)[lod]):
        m = (6, 4, 2)[lod]; a, b = k / m, (k + 1) / m; q = lambda t, i: ((-3, 3, 3, -3)[i % 4] * (1 - .45 * t), (-3, -3, 3, 3)[i % 4] * (1 - .45 * t), H * t); [(bar(M, q(a, i), q(b, i + 1), .11, C, 3), bar(M, q(b, i), q(b, i + 1), .13, C, 3)) for i in range(4)]
    [bar(M, (s * 1.5, -1.6, H - 1), (s * 4, -17, 0), .24, C, 4) for s in (-1, 1)]; bx(M, -2.4, 2.4, -2.4, 2.4, H, H + .3, TIN_D)
    for s in (-1, 1): T = [(s * .9, math.cos(math.tau * k / n) * 2, H + 2.4 + math.sin(math.tau * k / n) * 2) for k in range(n + 1)]; [bar(M, a, b, .13, IRON, 4) for a, b in zip(T, T[1:])]; [bar(M, (s * .9, 0, H + 2.4), T[k], .05, IRON, 3) for k in range(0, n, 2)]; bar(M, (s * .9, -1.6, H + 1.4), (s * .9, -24, 6), .04, IRON, 3)
    bx(M, -6, 6, -34, -24, -1, 7, TIN); gable(M, -6, 6, -34, -24, 7, 3, .4, '#9a6a54', TIN, 'y'); return M


def spoil(lod):
    """The line of lode: a long dark ridge of mine waste, terraced, 120 m along x."""
    M = K.Mesh(f'spoil-{lod}'); n = (18, 11, 6)[lod]; r = random.Random(3); H = [(6 + 15 * math.sin(math.pi * k / n) ** .5 * r.uniform(.8, 1.1)) if 0 < k < n else 0 for k in range(n + 1)]; C = ('#5a5048', '#4c433c', '#665a50', '#73645a')
    for k in range(n):
        a, b = -60 + 120 * k / n, -60 + 120 * (k + 1) / n
        for s in (-1, 1): [M.face([(a, s * y0, H[k] * t0 - 1), (b, s * y0, H[k + 1] * t0 - 1), (b, s * y1, H[k + 1] * t1 - 1), (a, s * y1, H[k] * t1 - 1)][::-s], C[(k * 3 + j) % 4]) for j, (y0, t0, y1, t1) in enumerate(((30, 0, 19, .55), (19, .55, 15, .57), (15, .57, 7, 1)))]
        M.face([(a, -7, H[k] - 1), (b, -7, H[k + 1] - 1), (b, 7, H[k + 1] - 1), (a, 7, H[k] - 1)], C[k % 4])
    return M


def emu(lod):
    """Three emus, shaggy and brown, one striding, one looking straight at you."""
    M = K.Mesh(f'emu-{lod}'); n = seg(lod, 9, 7, 5)
    for x, y, f, c, st in ((0, 0, 0, '#5f5144', .28), (2.8, 1.4, .5, '#6c5c4c', .05), (-2.2, 2.2, 2.2, '#57493d', .15)):
        a, b = math.cos(f), math.sin(f); P = lambda u, v, z: (x + a * u - b * v, y + b * u + a * v, z); dome(M, x, y, .85, [(.22, 0), (.48, .16), (.52, .4), (.34, .66), (0, .76)], c, n); bar(M, P(-.3, 0, 1.25), P(-.72, 0, .95), .24, c, 5); bar(M, P(.35, 0, 1.3), P(.55, 0, 1.75), .1, '#4a3f36', 5); bar(M, P(.55, 0, 1.75), P(.56, 0, 2.0), .055, '#7a96a4', 5); dome(M, *P(.6, 0, 1.97), [(.07, 0), (.09, .06), (0, .16)], '#2c2622', 5); bar(M, P(.62, 0, 2.03), P(.78, 0, 2.0), .025, '#2c2622', 4)
        for s in (-1, 1): k = P(s * st * .5 + .05, s * .13, .5); bar(M, P(0, s * .13, .95), k, .055, '#6f6256', 4); bar(M, k, P(s * st, s * .13, 0), .04, '#8a7c6c', 4)
    return M


def windpump(lod): M = ZA.windpomp(lod); M.name = f'windpump-{lod}'; return M
def turbine(lod):
    """A wind turbine on the Barrier Ranges: a 110 m tower, three 65 m blades."""
    M = K.Mesh(f'turbine-{lod}'); n = seg(lod, 12, 8, 5); cyl(M, 0, 0, -3, 110, 2.3, WHT, n, 1.4); bx(M, -2, 2, -7, 4, 109.5, 113.5, WHT); dome(M, 0, 4, 109.8, [(1.2, 0), (1.9, 1.7), (1.2, 3.4), (0, 3.6)], WHT_D, n)
    for k in range(3): a = math.tau * k / 3 + .4; d = lambda r, w, y: (math.cos(a) * r - math.sin(a) * w, y, 111.6 + math.sin(a) * r + math.cos(a) * w); [poly(M, [d(2, -.9, 5 + o), d(14, -1.9, 5.2 + o), d(65, -.2, 6 + o), d(65, .2, 6 + o), d(14, 2.1, 5.2 + o), d(2, .9, 5 + o)], WHT) for o in (0, .4)]
    return M


def roadtrain(lod):
    """A road train: a bonneted prime mover and three trailers, 42 m along x."""
    M = K.Mesh(f'roadtrain-{lod}'); n = seg(lod, 10, 7, 5); bx(M, 15.5, 20, -1.1, 1.1, 1, 2.3, RED); bx(M, 13, 15.6, -1.2, 1.2, 1, 3.6, RED); bx(M, 15.5, 15.65, -1, 1, 2.4, 3.3, GLS); bx(M, 20, 20.3, -1.2, 1.2, .6, 2, TIN); [cyl(M, 12.9, s * 1.1, 1, 4.4, .1, TIN, 5) for s in (-1, 1)]
    for x0 in (-22, -10.6, .8): bx(M, x0, x0 + 11, -1.25, 1.25, 1.1, 1.4, IRON); bx(M, x0, x0 + 11, -1.25, 1.25, 1.4, 4, ('#b4a48c', '#a08e76', '#b4a48c')[int((x0 + 22) / 11)]); lod < 2 and [bx(M, x0 + .9 * k, x0 + .1 + .9 * k, *sorted((s * 1.25, s * 1.3)), 1.4, 4, '#8a7860') for k in range(13) for s in (-1, 1)]
    for x in (-20.5, -19.2, -12.8, -11.6, -9, -7.8, -1.6, -.4, 2.4, 3.6, 10, 11.2, 13.8, 18.6): [(bar(M, (x, s * .75, .5), (x, s * 1.15, .5), .5, DARK, n), disc(M, x, s * 1.14, .5, .24, TIN, n)) for s in (-1, 1)]
    return M


def tank(lod): M = K.Mesh(f'tank-{lod}'); n = seg(lod, 16, 10, 7); [bar(M, (x, y, -.5), (x * .9, y * .9, 6), .14, WOOD_D, 4) for x in (-1.7, 1.7) for y in (-1.7, 1.7)]; bx(M, -2.2, 2.2, -2.2, 2.2, 6, 6.2, WOOD); [cyl(M, 0, 0, 6.2 + .5 * k, 6.7 + .5 * k, 2 + .05 * (k % 2), (TIN, TIN_D)[k % 2], n) for k in range(6)]; cyl(M, 0, 0, 9.2, 9.9, 2.15, TIN_D, n, .1); return M
def ruin(lod): M = ZA.ruine(lod); M.name = f'ruin-{lod}'; return M
def church(lod):
    """A small stone church under an iron roof, alone on the red plain."""
    M = K.Mesh(f'church-{lod}'); C = '#b8936a'; bx(M, -3, 3, -7, 3, -1, 3.6, C); gable(M, -3, 3, -7, 3, 3.6, 3.4, .3, TIN, C, 'y'); bx(M, -1.2, 1.2, 3, 5, -1, 2.8, C); gable(M, -1.2, 1.2, 3, 5, 2.8, 1.4, .2, TIN, C, 'y'); bx(M, -.5, .5, 5, 5.06, 0, 2.1, GREEN); bx(M, -.35, .35, 2.4, 3, 7, 8, C); bar(M, (0, 2.7, 8), (0, 2.7, 9), .05, IRON, 4); bar(M, (-.3, 2.7, 8.65), (.3, 2.7, 8.65), .05, IRON, 4); r = random.Random(5)
    [glow(*sorted((s * 3, s * 3.05)), y - .35, y + .35, 1.1, 2.9, LYS) for s in (-1, 1) for y in (-5.4, -2.2, 1)]; lod < 1 and [bx(M, x - .25, x + .25, *sorted((s * 3.0, s * 3.04)), z, z + .2, '#a07e58') for x, z, s in [(0, 0, 1)]]; return M


def camel(lod):
    """Two camels, one couched."""
    M = K.Mesh(f'camel-{lod}'); n = seg(lod, 9, 7, 5); C = '#b08a5c'
    for x, y, f, up in ((0, 0, .2, True), (3.4, 1.2, 2.7, False)):
        a, b = math.cos(f), math.sin(f); z0 = 0 if up else -1.05; P = lambda u, v, z: (x + a * u - b * v, y + b * u + a * v, max(.05, z + z0)); bar(M, P(-.75, 0, 1.5), P(.75, 0, 1.5), .42, C, n); q = P(0, 0, 1.75); dome(M, *q, [(.5, 0), (.34, .3), (0, .55)], C, n); bar(M, P(.75, 0, 1.5), P(1.25, 0, 1.45), .2, C, n); bar(M, P(1.25, 0, 1.45), P(1.6, 0, 2.3), .14, C, n); bar(M, P(1.55, 0, 2.3), P(2.0, 0, 2.2), .14, C, 5)
        [bar(M, P(u, v, 1.3), P(u if up else u + .5, v, 0), .09, C, 4) for u in (-.65, .6) for v in (-.22, .22)]; bar(M, P(-1.1, 0, 1.5), P(-1.25, 0, .8), .04, C, 4)
    return M


def ironhouse(lod):
    """An outback cottage: corrugated iron walls and roof, a closed-in veranda, a rainwater tank."""
    M = K.Mesh(f'ironhouse-{lod}'); C = '#b9c0bc'; bx(M, -5, 5, -4, 3, -.6, 3, C); hip(M, -5, 5, -4, 3, 3, 1.9, .3, '#9a5a44'); veranda(M, -5, 5, 3, 2.3, 2.6, 5, '#9a5a44', WHT, WOOD, .4); lod < 2 and [bx(M, -5 + .5 * k, -4.92 + .5 * k, *sorted((s, s + (.03 if s > 0 else -.03))), 0, 3, '#a2aaa6') for k in range(21) for s in (3, -4)]; [win(M, x, 3, .9, 1.1, 1.4, x < 0) for x in (-3, 3)]; bx(M, -.5, .5, 3, 3.06, .25, 2.3, GREEN); cyl(M, 6.3, -2, -.3, 2.2, 1, TIN, seg(lod, 12, 8, 6)); return M


# ---------------------------------------------------------------- Falls Creek
def lodge(lod, w=9, f=3, C='#8a6a4a', R='#4a5654'):
    """A ski lodge: a stone base, dark timber above, balconies, a steep iron roof broken by dormers."""
    M = K.Mesh(f'lodge-{lod}'); bx(M, -w, w, -6, 5, -2, 2.8, '#9a9488'); bx(M, -w - .05, w + .05, -6.05, 5.05, 2.8, 2.8 + 2.9 * (f - 1), C); H = 2.8 + 2.9 * (f - 1); gable(M, -w - .05, w + .05, -6.05, 5.05, H, 5.6, 1, R, C, 'x'); k = max(3, int(w / 1.5))
    for q in range(f):
        z = .9 + 2.9 * q; [win(M, -w + 1.3 + (2 * w - 2.6) * i / (k - 1), 5.05 if q else 5, z, 1.3, 1.5, (i * 3 + q) % 2 == 0, frame='#3c3028') for i in range(k)]
        if q: bx(M, -w, w, 5.05, 6.4, z - .95, z - .8, WOOD_D); bx(M, -w, w, 6.3, 6.4, z - .8, z + .15, WOOD)
    for x in (-w * .55, 0, w * .55): bx(M, x - .9, x + .9, 2, 4.4, H + .6, H + 2.5, C); gable(M, x - .9, x + .9, 1, 4.5, H + 2.5, 1.1, .3, R, C, 'y'); glow(x - .6, x + .6, 4.4, 4.44, H + 1, H + 2.2, LYS)
    bx(M, w * .7, w * .7 + 1.2, -2, -.8, H + 2, H + 7, '#8a8478'); return M
def lodgeb(lod): M = lodge(lod, 13, 4, '#6f7a70', '#8a3a2e'); M.name = f'lodgeb-{lod}'; return M


def powerhouse(lod):
    """Bogong's power station: a long concrete hall with tall windows, transformers in its yard, two pipes down the hill behind."""
    M = K.Mesh(f'powerhouse-{lod}'); C = '#c9c2b0'; bx(M, -17, 17, -7, 7, -2, 13, C); bx(M, -17.4, 17.4, -7.4, 7.4, 13, 14, '#b0a894'); [glow(x - 1.1, x + 1.1, 7, 7.05, 2.5, 11, LYS) for x in range(-14, 15, 4)]; [bx(M, x - .35, x + .35, 7, 7.5, -1, 13, '#b8b09c') for x in range(-16, 17, 4)]; [bar(M, (s * 5, -7, 2), (s * 5, -46, 27), 1.1, '#7a8a80', seg(lod, 10, 8, 5)) for s in (-1, 1)]
    for x in (-22, -27): bx(M, x - 1.4, x + 1.4, -2, 2, 0, 3.2, '#8a9490'); [cyl(M, x + d, 0, 3.2, 4.6, .12, '#7a4a34', 5) for d in (-.8, 0, .8)]
    return M


def snowpole(lod): M = K.Mesh(f'snowpole-{lod}'); n = seg(lod, 6, 5, 4); [cyl(M, 0, 0, -.3 + .7 * k, .4 + .7 * k, .06, ('#e0641e', WHT)[k % 2], n) for k in range(5)]; return M
def koala(lod):
    """A koala asleep in the fork of a bare gum."""
    M = K.Mesh(f'koala-{lod}'); n = seg(lod, 9, 7, 5); K_ = '#cfc6b2'; bar(M, (0, 0, -.4), (.1, 0, 4.4), .24, K_, n); bar(M, (.1, 0, 4.4), (1.5, .3, 8), .16, K_, n); bar(M, (.1, 0, 4.4), (-1.1, -.2, 7.6), .15, K_, n); bar(M, (1.0, .2, 6.6), (1.1, -.9, 8.4), .08, K_, 5)
    for x, y, z in ((1.6, .3, 8.2), (-1.2, -.2, 7.9), (1.1, -1, 8.6), (.7, .5, 8.7), (-.6, .3, 8.4)): dome(M, x, y, z - .4, [(.5, 0), (.85, .4), (.6, .9), (0, 1.1)], ('#6f8558', '#7d9264')[int(z * 10) % 2], 6)
    g = '#8f9296'; dome(M, .12, .28, 4.35, [(.18, 0), (.34, .25), (.28, .6), (0, .78)], g, n); dome(M, .12, .34, 4.98, [(.16, 0), (.25, .16), (.18, .36), (0, .42)], g, n); [dome(M, .12 + s * .25, .32, 5.16, [(.09, 0), (.14, .09), (0, .2)], '#b9bcbe', 6) for s in (-1, 1)]; dome(M, .12, .57, 5.1, [(.05, 0), (.06, .06), (0, .14)], '#2a2826', 5); [bar(M, (.12 + s * .25, .25, 4.7), (.05 + s * .1, -.05, 4.85), .08, g, 5) for s in (-1, 1)]; return M


def logs(lod): M = NO.K.Mesh(f'logs-{lod}'); import alpen; N = alpen.holz(lod); N.name = f'logs-{lod}'; return N
def cabin(lod):
    """A cattlemen's hut: slab walls, a rusted iron roof, a stone chimney, a rail for the horses."""
    M = K.Mesh(f'cabin-{lod}'); C = '#7d6a54'; bx(M, -3.6, 3.6, -2.6, 2, -.5, 2.4, C); lod < 2 and [bx(M, -3.6 + .4 * k, -3.55 + .4 * k, 2, 2.04, 0, 2.4, WOOD_D) for k in range(19)]; gable(M, -3.6, 3.6, -2.6, 2, 2.4, 1.8, .4, '#9a6248', C, 'x'); veranda(M, -3.6, 3.6, 2, 2, 2.1, 4, '#9a6248', WOOD_D, WOOD, .35); bx(M, 3.6, 5, -1.2, .4, -.5, 5, '#928a7c'); win(M, -2, 2, .9, .8, .9, True); bx(M, .2, 1.1, 2, 2.06, .1, 2, WOOD_D); return M


def birds(M, spots, body, crest, n):
    for x, y, z, f in spots: a, b = math.cos(f), math.sin(f); dome(M, x, y, z, [(.05, 0), (.11, .08), (.1, .22), (0, .34)], body, n); dome(M, x + a * .05, y + b * .05, z + .28, [(.05, 0), (.075, .05), (0, .14)], body, n); bar(M, (x + a * .1, y + b * .1, z + .34), (x + a * .17, y + b * .17, z + .31), .025, DARK, 4); crest and bar(M, (x + a * .03, y + b * .03, z + .4), (x - a * .08, y - b * .08, z + .52), .025, crest, 4); bar(M, (x - a * .06, y - b * .06, z + .1), (x - a * .25, y - b * .25, z + .02), .05, body, 4)
def cockatoo(lod): M = K.Mesh(f'cockatoo-{lod}'); r = random.Random(4); birds(M, [(r.uniform(-2.6, 2.6), r.uniform(-1.5, 1.5), 0, r.uniform(0, 6.28)) for _ in range((9, 8, 5)[lod])], WHT, '#f2d43a', seg(lod, 7, 5, 4)); return M
def galah(lod): M = K.Mesh(f'galah-{lod}'); r = random.Random(9); birds(M, [(r.uniform(-2.8, 2.8), r.uniform(-1.6, 1.6), 0, r.uniform(0, 6.28)) for _ in range((10, 8, 5)[lod])], '#d8808e', '#e8d0cc', seg(lod, 7, 5, 4)); return M
def ibis(lod):
    M = K.Mesh(f'ibis-{lod}'); n = seg(lod, 7, 6, 4)
    for x, y, f in ((0, 0, .4), (1.3, .7, 3.6), (-.9, 1.1, 5)): a, b = math.cos(f), math.sin(f); dome(M, x, y, .3, [(.07, 0), (.17, .08), (.13, .22), (0, .3)], WHT, n); [bar(M, (x, y + s * .04, .32), (x, y + s * .05, 0), .015, DARK, 3) for s in (-1, 1)]; bar(M, (x + a * .12, y + b * .12, .48), (x + a * .2, y + b * .2, .72), .03, DARK, 4); dome(M, x + a * .2, y + b * .2, .69, [(.04, 0), (.05, .04), (0, .09)], DARK, 5); bar(M, (x + a * .22, y + b * .22, .73), (x + a * .42, y + b * .42, .62), .014, DARK, 3); bar(M, (x - a * .12, y - b * .12, .45), (x - a * .24, y - b * .24, .4), .06, DARK, 4)
    return M


def lift(lod): M = K.Mesh(f'lift-{lod}'); cyl(M, 0, 0, -.5, 10, .4, GREEN, seg(lod, 9, 7, 5), .28); bx(M, -3, 3, -.25, .25, 9.9, 10.3, GREEN); [bar(M, (x, -12, 10.2), (x, 12, 10.2), .04, IRON, 3) for x in (-2.8, 2.8)]; [(bar(M, (x, y, 10.2), (x, y, 8.2), .04, TIN_D, 4), bx(M, x - .9, x + .9, y - .25, y + .25, 7.7, 7.8, GOLD), bx(M, x - .9, x + .9, y - .3, y - .22, 7.8, 8.5, GOLD)) for x, y in ((-2.8, -7), (2.8, 5))]; return M


# ---------------------------------------------------------------- Sydney
def sail(M, c, yaw, H, W, L, back, lod, flip=1):
    """One shell: two curved halves meeting at a ridge that leans out to its tip over the mouth; glass set back inside the mouth."""
    a, b = math.cos(yaw), math.sin(yaw); Q = lambda u, v, z: (c[0] + a * u - b * v, c[1] + b * u + a * v, c[2] + z); n, m = ((14, 8), (8, 5), (4, 3))[lod]
    ridge = lambda t: (-back + (L + back) * t, 0, H * math.sin(t * math.pi * .5) ** .82)
    for s in (-1, 1):
        g = lambda t, u: (lambda r: Q(r[0] * u, s * W * (1 - u) + s * W * .34 * math.sin(math.pi * u) * (.55 + .45 * t), r[2] * u + H * .05 * math.sin(math.pi * u)))(ridge(t))
        for i in range(n):
            for j in range(m):
                q = [g(i / n, j / m), g((i + 1) / n, j / m), g((i + 1) / n, (j + 1) / m), g(i / n, (j + 1) / m)]; q = q if j else q[1:]; k = '#f4f0e4' if (i + j) % 2 else '#ece7d8'; M.face(q, k); M.face(q[::-1], '#e2dccb')
    E = [(lambda r: (r[0] * u * .8, W * (1 - u) * .96 + W * .3 * math.sin(math.pi * u), r[2] * u * .9))(ridge(1)) for u in [j / m for j in range(m + 1)]]
    for j in range(m): q = [Q(E[j][0], E[j][1], E[j][2]), Q(E[j + 1][0], E[j + 1][1], E[j + 1][2]), Q(E[j + 1][0], -E[j + 1][1], E[j + 1][2]), Q(E[j][0], -E[j][1], E[j][2])]; poly(G if G is not None else M, q, '#f0bc74')
def opera(lod):
    """The Opera House: a broad podium of pink granite, two processions of shells and the little pair on the south-west; its bows face +y."""
    M = K.Mesh(f'opera-{lod}'); P = [(-58, -92), (58, -92), (60, 40), (46, 88), (12, 94), (-14, 94), (-48, 84), (-60, 36)]
    for z0, z1, k, c in ((-6, 5, 1, '#b08c78'), (5, 12.5, .9, '#bd9a86')):
        R = [(x * k, y * k) for x, y in P]; [M.face([(x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)], c) for (x0, y0), (x1, y1) in zip(R, R[1:] + R[:1])]; M.face([(x, y, z1) for x, y in R], '#c9a894')
    n = (14, 8, 4)[lod]; [bx(M, -44, 44, -92 - 26 + 26 * k / n, -92 + 2, -6, -5 + 16 * (k + 1) / n - 1, '#c4a28e') for k in range(n)]
    up = math.pi / 2
    for x, tw, s in ((-21, .09, 1.0), (23, -.1, .86)):
        d = up + tw
        for y, H, W, L, bk, f in ((-18, 40, 17, 14, 17, 0), (12, 55, 21, 21, 23, 0), (42, 45, 17, 17, 19, 0), (64, 27, 12, 13, 13, 0), (-46, 30, 14, 12, 14, 1)): sail(M, (x + (y - 12) * -tw, y, 11.5), d + (math.pi if f else 0), H * s, W * s, L * s, bk * s, lod)
    sail(M, (-44, -62, 11), up + .12, 13, 8, 8, 8, lod); sail(M, (-43, -74, 11), up + .12 + math.pi, 10, 6, 6, 6, lod); return M


def bridge(lod):
    """The Harbour Bridge, 990 m along x, its origin at sea level under the crown: the two-hinged steel arch, 503 m, its hangers, the deck, four granite-faced pylons and the approach spans."""
    M = K.Mesh(f'bridge-{lod}'); C, D, S = '#6f7a80', '#5c666c', '#cdb893'; T_ = ((-900, 47.6), (-874, 47.8), (-694, 51.2), (-574, 52.2), (-334, 54.0), (-94, 55.9), (0, 56.2), (25, 56.2), (145, 54.9), (325, 52.9), (546, 50.0), (600, 49))
    def deck(x):   # just under the ridden road's own height (GPX), so the two meet
        a, b = next((p, q) for p, q in zip(T_, T_[1:]) if p[0] <= x <= q[0]); return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    n = (28, 28, 14)[lod]; A = 251.5; lo = lambda x: 9 + 107 * (1 - (x / A) ** 2); hi = lambda x: 64 + 70 * (1 - (x / A) ** 2); X = [-A + 2 * A * k / n for k in range(n + 1)]; w = 15
    m = (46, 24, 12)[lod]
    for k in range(m):
        a, b = -640 + 990 * k / m, -640 + 990 * (k + 1) / m; [poly(M, [(a, s * 24.5, deck(a)), (b, s * 24.5, deck(b)), (b, s * 24.5, deck(b) - 3.2), (a, s * 24.5, deck(a) - 3.2)], C) for s in (-1, 1)]; M.face([(a, -24.5, deck(a)), (b, -24.5, deck(b)), (b, 24.5, deck(b)), (a, 24.5, deck(a))], '#8d9296'); M.face([(a, -24.5, deck(a) - 3.2), (b, -24.5, deck(b) - 3.2), (b, 24.5, deck(b) - 3.2), (a, 24.5, deck(a) - 3.2)][::-1], D)
        for s in (-1, 1): bar(M, (a, s * 24.3, deck(a) + 1.3), (b, s * 24.3, deck(b) + 1.3), .09, C, 4); lod < 2 and poly(M, [(a, s * 24.35, deck(a) + .1), (b, s * 24.35, deck(b) + .1), (b, s * 24.35, deck(b) + 1.1), (a, s * 24.35, deck(a) + 1.1)], '#818c92')
    for s in (-1, 1):
        y = s * w
        for a, b in zip(X, X[1:]): bar(M, (a, y, lo(a)), (b, y, lo(b)), 1.15, C, 4); bar(M, (a, y, hi(a)), (b, y, hi(b)), .95, C, 4)
        for k, a in enumerate(X):
            bar(M, (a, y, lo(a)), (a, y, hi(a)), .6, C, 4); k < n and bar(M, (a, y, hi(a) if a < -1 else lo(a)), (X[k + 1], y, lo(X[k + 1]) if a < -1 else hi(X[k + 1])), .5, C, 4)
            if lo(a) > deck(a) + 2: bar(M, (a, y, lo(a)), (a, y, deck(a)), .32, D, 4)
            elif lo(a) < deck(a) - 5 and hi(a) > deck(a): pass
    for k, a in enumerate(X): k % (2 if lod else 1) == 0 and bar(M, (a, -w, hi(a)), (a, w, hi(a)), .45, D, 4); lod < 2 and k < n and lo(a) > deck(a) + 8 and bar(M, (a, -w, lo(a)), (X[k + 1], w, lo(X[k + 1])), .35, D, 4)
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = sx * 268, sy * 27; bx(M, x - 8, x + 8, y - 6, y + 6, -4, 62, S); bx(M, x - 6.8, x + 6.8, y - 4.8, y + 4.8, 62, 83, S); bx(M, x - 5.6, x + 5.6, y - 3.8, y + 3.8, 83, 88, '#bda67f'); [bx(M, x - 1.2, x + 1.2, *sorted((y + t * 4.8, y + t * 5)), 66, 80, '#8a7656') for t in (-1, 1)]; bx(M, x - 8.4, x + 8.4, y - 6.4, y + 6.4, 60.6, 62, '#bda67f')
        bx(M, sx * 268 - 8, sx * 268 + 8, -21, 21, -4, 36, S)
        for j in range(1, 7 if sx < 0 else 2): x = sx * (268 + 55 * j); [bx(M, x - 2.4, x + 2.4, y - 4, y + 4, -4, deck(x) - 3.2, S) for y in (-16, 16)]; [bar(M, (x, y, deck(x) - 3), (x - sx * 27, y, deck(x) - 10), .5, C, 4) for y in (-20, 20) if lod < 2]; [bar(M, (x - sx * 27, y, deck(x) - 10), (x - sx * 55, y, deck(x) - 3), .5, C, 4) for y in (-20, 20) if lod < 2]
    if G is not None: [bx(G, x - .25, x + .25, s * 23.6 - .25, s * 23.6 + .25, deck(x) + 5.8, deck(x) + 6.2, '#fff0c0') for x in range(-620, 345, 40) for s in (-1, 1)]; [bx(G, x - .5, x + .5, s * w - .3, s * w + .3, hi(x) + 1, hi(x) + 1.6, '#ffd89a') for x in X[::2] for s in (-1, 1)]
    return M


def ferry(lod):
    """A harbour ferry: green below, cream above, double-ended, two funnels, 70 m along x."""
    M = K.Mesh(f'ferry-{lod}'); L, W = 35, 6; n = (14, 9, 5)[lod]; w = lambda t: W * max(.08, 1 - abs(2 * t - 1) ** 3.4)
    for i in range(n):
        a, b = i / n, (i + 1) / n; x0, x1 = -L + 2 * L * a, -L + 2 * L * b
        for s in (1, -1): q = [(x0, s * w(a), -.6), (x1, s * w(b), -.6), (x1, s * w(b), 2.6), (x0, s * w(a), 2.6)]; poly(M, q, GREEN); q = [(x0, s * w(a), 2.6), (x1, s * w(b), 2.6), (x1, s * w(b), 3.1), (x0, s * w(a), 3.1)]; poly(M, q, GOLD)
        M.face([(x0, -w(a), 3), (x1, -w(b), 3), (x1, w(b), 3), (x0, w(a), 3)], WOOD)
    C = '#f0e2b8'; bx(M, -27, 27, -5, 5, 3, 5.8, C); bx(M, -28, 28, -5.6, 5.6, 5.8, 6, WHT); bx(M, -21, 21, -4.2, 4.2, 6, 8.6, C); bx(M, -22, 22, -5, 5, 8.6, 8.8, WHT); [bx(M, x - 2, x + 2, -2, 2, 8.8, 11, C) for x in (-18, 18)]; [bar(M, (x, 0, 8.8), (x, 0, 12.8), .9, C, seg(lod, 10, 8, 5)) for x in (-7, 7)]; [bar(M, (x, 0, 12.4), (x, 0, 13.2), .95, DARK, seg(lod, 10, 8, 5)) for x in (-7, 7)]
    for s in (-1, 1): [glow(x - 1.1, x + 1.1, *sorted((s * 5, s * 5.04)), 3.8, 5.1, LYS) for x in range(-25, 26, 3)]; [glow(x - 1.1, x + 1.1, *sorted((s * 4.2, s * 4.24)), 6.8, 8, LYS) for x in range(-19, 20, 3)]
    return M


def wharf(lod):
    """A ferry wharf at the Quay: a long shed on piles with a curved roof, its gangway, lit inside."""
    M = K.Mesh(f'wharf-{lod}'); bx(M, -6, 6, 0, 60, .9, 1.4, '#8f8a80'); [cyl(M, x, y, -5, 1, .35, WOOD_D, 6) for x in (-5, 5) for y in range(4, 60, 8)]; k = 6; P = [(-6.6 + 13.2 * i / k, 4.6 + 1.6 * math.sin(math.pi * i / k)) for i in range(k + 1)]; [poly(M, [(a, 2, z), (b, 2, w), (b, 58, w), (a, 58, z)], '#c9d0d0') for (a, z), (b, w) in zip(P, P[1:])]
    [bx(M, s * 5.6 - .1, s * 5.6 + .1, y - .1, y + .1, 1.4, 4.7, GREEN) for s in (-1, 1) for y in range(4, 60, 6)]; glow(-4.6, 4.6, 8, 50, 4.35, 4.45, LYS); bx(M, -2, 2, 14, 40, 1.4, 3.6, '#d8cfba'); [glow(*sorted((s * 2, s * 2.04)), 15, 39, 1.9, 3.1, LYS) for s in (-1, 1)]; return M


def cathedral(lod):
    """The sandstone cathedral by the park: a long Gothic nave, twin spired towers at its south front (+y), a crossing tower."""
    M = K.Mesh(f'cathedral-{lod}'); C, D, R = '#cfa672', '#b38c5a', '#6f767a'; bx(M, -9, 9, -70, 24, -2, 17, C); gable(M, -9, 9, -70, 24, 17, 10, .4, R, C, 'y'); [(bx(M, *sorted((s * 9, s * 14)), -68, 20, -2, 9, C), poly(M, [(s * 9, -68, 13), (s * 9, 20, 13), (s * 14.3, 20, 9), (s * 14.3, -68, 9)], R)) for s in (-1, 1)]; bx(M, -22, 22, -38, -22, -2, 16, C); gable(M, -22, 22, -38, -22, 16, 9, .3, R, C, 'x'); bx(M, -6, 6, -36, -24, 16, 44, C); [bx(M, x - .7, x + .7, y - .7, y + .7, 44, 48, D) for x in (-5.4, 5.4) for y in (-35.4, -24.6)]
    n = seg(lod, 8, 8, 6)
    for s in (-1, 1): x = s * 12; bx(M, x - 5, x + 5, 22, 32, -2, 44, C); cyl(M, x, 27, 44, 75, 4.9, '#b9905e', n, .1); [bx(M, x + a - .6, x + a + .6, y - .6, y + .6, 44, 49, D) for a in (-4.4, 4.4) for y in (22.6, 31.4)]; [glow(x - 1, x + 1, 32, 32.06, z, z + 6, LYS) for z in (12, 26)]
    bx(M, -7, 7, 24, 28, -2, 24, C); gable(M, -7, 7, 24, 28, 24, 8, .2, R, C, 'y'); cyl(M, 0, 28, 15, 15.1, 0, C, 4); p = [(math.cos(math.tau * k / 12) * 3.2, 28.08, 17 + math.sin(math.tau * k / 12) * 3.2) for k in range(12)]; poly(G if G is not None else M, p, '#ffc884'); bx(M, -2, 2, 28, 28.1, 0, 7, WOOD_D); [glow(*sorted((s * 14, s * 14.05)), y - 1, y + 1, 2, 7.6, LYS) for s in (-1, 1) for y in range(-64, 18, 8)]; return M


def tower(lod):
    """The needle over the city: a thin shaft braced by cables, a golden turret, a spire, 300 m."""
    M = K.Mesh(f'tower-{lod}'); n = seg(lod, 16, 12, 8); bx(M, -22, 22, -22, 22, -2, 58, '#9fb0b6'); cyl(M, 0, 0, 58, 235, 3.4, '#d8d4c8', n); Q = (14, 10, 6)[lod]
    for k in range(Q): a = math.tau * k / Q; b = a + 1.5; bar(M, (math.cos(a) * 14, math.sin(a) * 14, 58), (math.cos(b) * 4, math.sin(b) * 4, 232), .22, '#b8bcb8', 3); bar(M, (math.cos(a) * 14, math.sin(a) * 14, 58), (math.cos(a - 1.5) * 4, math.sin(a - 1.5) * 4, 232), .22, '#b8bcb8', 3)
    for z0, z1, r0, r1, c in ((232, 238, 6, 13, '#c99a3a'), (238, 252, 13.5, 14.5, '#e0b04a'), (252, 258, 14.5, 9, '#c99a3a')): cyl(M, 0, 0, z0, z1, r0, c, n, r1)
    G is not None and [cyl(G, 0, 0, z, z + 1.6, 14.4, '#ffe0a0', n) for z in (240.5, 245.5)]; cyl(M, 0, 0, 258, 272, 3, WHT_D, n, 1.4); bar(M, (0, 0, 272), (0, 0, 305), .5, WHT_D, 5); return M


def townhall(lod):
    """The Town Hall: a layered sandstone pile with a clock tower and a columned porch."""
    M = K.Mesh(f'townhall-{lod}'); C, D = '#d2ac78', '#b89260'; bx(M, -17, 17, -24, 8, -1, 15, C); bx(M, -17.5, 17.5, -24.5, 8.5, 15, 16.2, D); hip(M, -15, 15, -22, 6, 16.2, 5, .2, '#6f767a'); bx(M, -6, 6, 8, 13, -1, 12, C); gable(M, -6, 6, 8, 13, 12, 3, .3, D, C, 'y'); [cyl(M, x, 13.6, 0, 9, .5, C, seg(lod, 8, 6, 4)) for x in (-5, -2.5, 2.5, 5)]; [win(M, x, 8, z, 1.3, 3, (int(x) + int(z)) % 2 == 0) for x in (-14.5, -11.5, -8.5, 8.5, 11.5, 14.5) for z in (2, 8.6)]
    bx(M, -4, 4, -2, 6, 16, 34, C); bx(M, -4.5, 4.5, -2.5, 6.5, 34, 35, D); bx(M, -3.1, 3.1, -1.1, 5.1, 35, 44, C); dome(M, 0, 2, 44, [(3.6, 0), (3.3, 2.5), (1.9, 5), (.7, 6.4), (.6, 8.5), (0, 12)], '#8a9a86', seg(lod, 12, 8, 6)); [poly(G if G is not None else M, [(math.cos(math.tau * k / 12) * 1.7, y, 30 + math.sin(math.tau * k / 12) * 1.7) for k in range(12)], '#fff0c8') for y in (6.06,)]; return M


def office(lod, H=118, w=17, d=15, C='#54707e', L='#8fa6b0', crown=True):
    """An office tower: glass between pale fins, windows lit here and there, a set-back crown."""
    M = K.Mesh(f'office-{lod}'); bx(M, -w, w, -d, d, -3, H, C); n = (9, 7, 4)[lod]; r = random.Random(int(H)); f = int(H / 4)
    for s in (-1, 1): [bx(M, x - .25, x + .25, *sorted((s * d, s * (d + .5))), 6, H + 2, L) for x in [-w + 2 * w * k / n for k in range(n + 1)]]; [bx(M, *sorted((s * w, s * (w + .5))), y - .25, y + .25, 6, H + 2, L) for y in [-d + 2 * d * k / n for k in range(n + 1)]]
    for q in range(2, f, (1, 2, 4)[lod]):
        for k in range(n):
            for s in (-1, 1):
                if r.random() < .34: a = -w + 2 * w * k / n + .4; glow(a, a + 2 * w / n - .8, *sorted((s * d, s * (d + .08))), 4 * q, 4 * q + 2.8, r.choice((LYS, '#ffe8c0', '#d8e8f0')))
                if r.random() < .34: a = -d + 2 * d * k / n + .4; glow(*sorted((s * w, s * (w + .08))), a, a + 2 * d / n - .8, 4 * q, 4 * q + 2.8, r.choice((LYS, '#ffe8c0')))
    bx(M, -w - 2, w + 2, -d - 2, d + 2, -3, 6, '#b8a88c'); glow(-w, w, d + 2, d + 2.06, 1, 4.6, LYS); crown and bx(M, -w * .6, w * .6, -d * .6, d * .6, H, H + 8, L); return M
def officeb(lod): M = office(lod, 152, 15, 19, '#7a8890', '#c9c4b4'); M.name = f'officeb-{lod}'; return M
def officec(lod): M = office(lod, 88, 19, 13, '#8a7a64', '#d8c49c', False); M.name = f'officec-{lod}'; return M


def lamp(lod): M = K.Mesh(f'lamp-{lod}'); n = seg(lod, 8, 6, 4); cyl(M, 0, 0, 0, .6, .17, '#2a3a34', n, .1); cyl(M, 0, 0, .6, 4.4, .07, '#2a3a34', n); G is not None and dome(G, 0, 0, 4.4, [(.14, 0), (.27, .2), (.2, .45), (0, .55)], '#fff0c8', n); G is None and dome(M, 0, 0, 4.4, [(.14, 0), (.27, .2), (.2, .45), (0, .55)], WHT, n); return M
def rail(lod): M = K.Mesh(f'rail-{lod}'); bx(M, -3.05, 3.05, -.35, .35, -2.5, .25, SND); [cyl(M, x, 0, .25, 1.15, .05, '#2a3a34', 5) for x in ((-2.6, -1.3, 0, 1.3, 2.6) if lod < 2 else (-2, 2))]; [bar(M, (-3.05, 0, z), (3.05, 0, z), .03, '#2a3a34', 4) for z in (.7, 1.15)]; return M
def yacht(lod):
    M = K.Mesh(f'yacht-{lod}')
    for x, y, c, s in ((0, 0, WHT, 1.2), (17, 8, '#f2b92e', 1), (-15, 13, '#d8604a', 1.1)): ES.hull(M, x, y, -.2, 8 * s, 2.3 * s, 1.1, WHT, WOOD, n=seg(lod, 9, 7, 5)); bar(M, (x, y + .4, .6), (x, y + .4, 11.5 * s), .07, TIN, 4); poly(M, [(x + .1, y + .2, 1.5), (x + .7, y - 3.4 * s, 1.5), (x + .1, y + .3, 11 * s)], c); poly(M, [(x + .1, y + .6, 1.2), (x + .6, y + 3.7 * s, 1.1), (x + .1, y + .5, 9.4 * s)], WHT)
    return M
def liner(lod): M = NO.cruise(lod); M.name = f'liner-{lod}'; return M
def bus(lod): import alpen; M = alpen._bus(K.Mesh(f'bus-{lod}'), lod); return M


ALL = [kar, karb, ute, van, flag, bench, fence, stall, roo, rocks, sign]
KITS = {'apostles': ALL + [stack, stackb, stackc, arch, boardwalk, heli, cows, hay, pub, surfclub, jetty, surfers, cockatoo, lamp],
        'silverton': ALL + [hotel, headframe, spoil, emu, windpump, turbine, roadtrain, tank, ruin, church, camel, ironhouse, pub, galah, lamp],
        'falls': ALL + [lodge, lodgeb, powerhouse, snowpole, koala, logs, cabin, cockatoo, lift, cows, lamp],
        'sydney': [kar, karb, flag, bench, stall, opera, bridge, ferry, wharf, cathedral, tower, townhall, office, officeb, officec, lamp, rail, yacht, liner, bus, ibis, cockatoo, pub]}


def main():
    global G
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f in fns:
            lods = []
            for l in range(3):
                G = NO.G = NZ.G = ZA.G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = G
            assets[f'au_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'au_{f.__name__}-glow'] = ([g.obj()],)
        G = NO.G = NZ.G = ZA.G = None
        K.export_lods(f'models/southern/{kit}.json', assets, scale=50, note=f'The Australia row ({kit}) — tools/blender/southern/southern.py')


if __name__ == '__main__': main()

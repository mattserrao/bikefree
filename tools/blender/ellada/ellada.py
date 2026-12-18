"""The Greece row's Blender kits (models/ellada/thira.json, meteora.json, olympos.json, athina.json: a route loads only its own).
[greece, 16 Dec 2026]

Built on the Spain and Japan kits' helpers (tools/blender/espana/espana.py, nippon.py; kitlib: Z up, metres, real scale, vertex
colours, three explicit LODs) and placed by tools/greece_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the
front faces +Y. A model with lit parts also exports them as `<name>-glow`.

  Everywhere   gr_proskynitari (a roadside shrine), gr_taverna (blue chairs under a reed roof), gr_periptero (a kiosk), gr_simaia (the flag),
               gr_pithoi (clay jars), gr_amaxi, gr_amaxib, gr_agrotiko (parked: invented), gr_elies (an olive plot)
  Santorini    gr_ekklisia (a blue-domed church), gr_ekklisiab (a small one), gr_kampana (its bell wall), gr_mylos (a windmill), gr_geitonia,
               gr_geitoniab (white quarters climbing a slope above the road), gr_kaldera (one hung down the caldera's side: its top street at the
               origin, its back doors to the road), gr_oia (the village over the finish), gr_toichos (6 m of white wall), gr_ampeli (a strip of
               basket vines behind a lava wall), gr_pezoula (an old field terrace), gr_kanava (a cave winery), gr_limani (Athinios's quay: ticket
               office, cafe, coach, lorries), gr_gourounes (hired quad bikes), gr_kantina (a canteen van), gr_plio (the ferry), gr_kaiki (a fishing boat), gr_gaidouri (donkeys),
               gr_bougainvillea (a garden wall and gate)
  Meteora      gr_vrachos, gr_vrachosb, gr_vrachosc (bare rock pillars), gr_megalo (the Great Meteoron on its rock), gr_varlaam, gr_rousanou,
               gr_triada, gr_nikolaos, gr_stefanos (monasteries on theirs), gr_petra (boulders), gr_dichty (the old net and winch)
  Olympus      gr_katafygio (a mountain refuge), gr_xoklisi (a stone chapel), gr_monidion (Saint Dionysios's monastery), gr_pigi (a spring), gr_xyla
               (stacked logs), gr_agriogida (wild goats), gr_pylon (the park gate), gr_thronos (the Throne of Zeus, a crag), gr_prionia (the lodge)
  Athens       gr_stadio (the Panathenaic Stadium), gr_akropoli (the Parthenon and its temples on their rock), gr_tymvos (the Marathon tomb), gr_floga
               (the flame), gr_afetiria (the start's marble stand), gr_lykavittos (the hilltop chapel), gr_megaro (a marble mansion), gr_evzonos
               (a guard and his box), gr_taxi, gr_leoforeio (a trolleybus), gr_metro, gr_fanari (a street lamp), gr_stili (a ruined column)

    python3 tools/blender/ellada/ellada.py [kit]        (a Python with the Blender module: pip install bpy)
"""
import math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('nippon', 'espana', 'france', 'italia'): sys.path.insert(0, os.path.join(B, d))
from france import K, arch, bar, bx, cyl, gable, hip, wheel, window, dome, seg, DARK, GLASS, IRON
import nippon as NP
import espana as ES

ASP, ASP_S, ASP_D, BLE, BLE_D = '#f7f4ec', '#e9e4d8', '#d6cfc0', '#2f66b0', '#24508c'
MAR, MAR_S, MAR_D, KER, KER_D = '#f0e6d2', '#ddd0b6', '#c2b496', '#b5653f', '#9a5233'
PET, PET_D, PET_L, VR, VR_D, VR_L = '#a89a82', '#8b7e69', '#c0b296', '#8f877b', '#6f6a62', '#a89f8e'
XY, XY_D, PRA, PRA_D, FOS = '#7a5636', '#553a24', '#6f8a48', '#566f38', '#ffd48a'
G = None


def glow(*a, **k): G is not None and bx(G, *a, **k)
def pane(M, x, Y, z, w, h, lit=True, s=1, frame=BLE, d=.06):
    """A window or door on a +Y (s=1) or -Y wall: its frame, then a lit pane."""
    a = sorted((Y, Y + s * d)); bx(M, x - w / 2 - .1, x + w / 2 + .1, a[0], a[1], z - .1, z + h + .1, frame)
    b = sorted((Y + s * d, Y + s * (d + .03))); (glow if lit else lambda *q: bx(M, *q))(x - w / 2, x + w / 2, b[0], b[1], z, z + h, FOS if lit else '#2c3a48')
def ring(M, R0, R1, z0, z1, n, col, a0=0, a1=math.tau, cx=0, cy=0, top=True):
    for k in range(n):
        a, b = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n; p = lambda r, t, z: (cx + math.cos(t) * r, cy + math.sin(t) * r, z)
        M.face([p(R1, a, z0), p(R1, b, z0), p(R1, b, z1), p(R1, a, z1)], col); M.face([p(R0, b, z0), p(R0, a, z0), p(R0, a, z1), p(R0, b, z1)], col)
        if top: M.face([p(R0, a, z1), p(R1, a, z1), p(R1, b, z1), p(R0, b, z1)], col)


def log(M, x, y0, y1, z, r, col, n, cut='#c9a878'):
    P = [(x + math.cos(i / n * math.tau) * r, z + math.sin(i / n * math.tau) * r) for i in range(n)]
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]): M.face([(a, y1, b), (a, y0, b), (c, y0, d), (c, y1, d)][::-1], col)
    M.face([(a, y1, b) for a, b in P][::-1], cut); M.face([(a, y0, b) for a, b in P], cut)


# ---------------------------------------------------------------- everywhere
def proskynitari(lod):
    M = K.Mesh(f'proskynitari-{lod}'); bx(M, -.3, .3, -.3, .3, 0, 1.1, ASP_S); bx(M, -.42, .42, -.42, .42, 1.1, 1.2, ASP_D); bx(M, -.36, .36, -.36, .36, 1.2, 1.85, ASP); pane(M, 0, .36, 1.3, .4, .42)
    dome(M, 0, 0, 1.85, [(.36, 0), (.3, .2), (.16, .33), (0, .38)], BLE, seg(lod, 10, 7, 5)); bx(M, -.02, .02, -.02, .02, 2.2, 2.5, '#d9b64a'); bx(M, -.09, .09, -.02, .02, 2.36, 2.4, '#d9b64a'); return M


def chairset(M, x, y, lod, col=BLE, cloth='#f4f1e6'):
    bx(M, x - .4, x + .4, y - .4, y + .4, .7, .75, cloth); bx(M, x - .05, x + .05, y - .05, y + .05, 0, .7, XY_D)
    for a, b in ((-.75, 0), (.75, 0), (0, -.75), (0, .75))[:4 if lod < 2 else 2]:
        bx(M, x + a - .2, x + a + .2, y + b - .2, y + b + .2, .4, .46, '#d9b878'); u, v = (a > 0) - (a < 0), (b > 0) - (b < 0)
        bx(M, x + a + u * .18 - (.2 if v else .03), x + a + u * .18 + (.2 if v else .03), y + b + v * .18 - (.2 if u else .03), y + b + v * .18 + (.2 if u else .03), .46, .95, col)
        if lod < 2: [bx(M, x + a + i - .025, x + a + i + .025, y + b + j - .025, y + b + j + .025, 0, .4, col) for i in (-.16, .16) for j in (-.16, .16)]


def taverna(lod):
    """Six tables of blue chairs under a reed pergola, lamps on its beam, a menu board."""
    M = K.Mesh(f'taverna-{lod}')
    for x in (-4.4, 0, 4.4):
        for y in (-1.9, 1.9): bx(M, x - .08, x + .08, y - .08, y + .08, 0, 2.7, ASP)
    for y in (-1.9, 1.9): bx(M, -4.8, 4.8, y - .07, y + .07, 2.6, 2.76, BLE)
    n = (26, 13, 5)[lod]; R = random.Random(4)
    for k in range(n): x = -4.7 + 9.4 * k / n; bx(M, x, x + 9.4 / n * (.8 if lod < 2 else 1), -2.3, 2.3, 2.76, 2.82, R.choice(('#c9ad72', '#b99a60', '#d6bd86')))
    for x in (-3, 0, 3):
        for y in (-.95, .95): chairset(M, x, y, lod, BLE, ('#f4f1e6', '#7fa8d6')[int(x * y > 0)])
    for k in range(7): glow(-4.2 + 1.4 * k, -4.06 + 1.4 * k, 1.84, 1.96, 2.36, 2.5, FOS)
    bx(M, 5.1, 5.16, 1, 1.7, .3, 1.5, '#2c3a34'); return M


def periptero(lod):
    M = K.Mesh(f'periptero-{lod}'); bx(M, -1.2, 1.2, -1, 1, 0, 1.1, '#d8b23c'); bx(M, -1.15, 1.15, -.95, .95, 1.1, 2.5, '#3a4148'); bx(M, -2, 2, -1.8, 1.8, 2.5, 2.62, '#e9e4d8'); bx(M, -1.6, 1.6, -1.4, 1.4, 2.62, 3.05, '#d8b23c')
    R = random.Random(2)
    for k in range((12, 8, 4)[lod]): x = -1.05 + 2.1 * k / (12, 8, 4)[lod]; bx(M, x, x + .15, 1, 1.12, .3, 1.5, R.choice(('#c8382c', '#2f6fb5', '#f0ead8', '#3f8a4a', '#e2a032')))
    glow(-1, 1, .96, 1, 1.6, 2.4, FOS); bx(M, 1.3, 2.1, .2, 1, 0, 1.6, '#c8e0ea'); return M


def simaia(lod):
    """The flag: nine stripes and the white cross."""
    M = K.Mesh(f'simaia-{lod}'); cyl(M, 0, 0, 0, 9, .07, '#e2e2de', seg(lod, 8, 6, 4), .05); L, H, s = 3.3, 2.2, 2.2 / 9; n = (6, 3, 1)[lod]
    w = lambda x: .22 * math.sin(x * 2.4) * x / L
    for k in range(9):
        z0 = 6.6 + H - (k + 1) * s; c = BLE if k % 2 == 0 else '#f6f6f2'; a = 5 * s if k < 5 else 0
        for i in range(n):
            x0, x1 = a + (L - a) * i / n, a + (L - a) * (i + 1) / n; q = [(x0 + .06, w(x0), z0), (x1 + .06, w(x1), z0), (x1 + .06, w(x1), z0 + s), (x0 + .06, w(x0), z0 + s)]; M.face(q, c); M.face(q[::-1], c)
    z0 = 6.6 + 4 * s
    for a, b, c, d, e in ((0, 5, 0, 2, BLE), (0, 5, 3, 5, BLE), (0, 5, 2, 3, '#f6f6f2'), (2, 3, 0, 5, '#f6f6f2')):
        y = .012 if e != BLE else 0; q = [(a * s + .06, -y, z0 + c * s), (b * s + .06, -y + w(b * s), z0 + c * s), (b * s + .06, -y + w(b * s), z0 + d * s), (a * s + .06, -y, z0 + d * s)]; M.face(q, e); M.face([(p[0], p[1] + 2 * y, p[2]) for p in q][::-1], e)
    return M


def pithoi(lod):
    M = K.Mesh(f'pithoi-{lod}'); n = seg(lod, 10, 7, 5)
    for x, y, s, f in ((0, 0, 1, 1), (1.2, .2, .7, 0), (-1, .3, .8, 1)):
        dome(M, x, y, 0, [(.22 * s, 0), (.48 * s, .5 * s), (.5 * s, .75 * s), (.3 * s, 1.1 * s), (.34 * s, 1.2 * s)], KER if f else '#c07a50', n)
        if f: cyl(M, x, y, 1.15 * s, 1.9 * s, .4 * s, PRA, n, .12); cyl(M, x, y, 1.5 * s, 1.85 * s, .42 * s, '#d8467e', n, .2)
    return M


def amaxi(lod): M = ES.coche(lod, '#e9e7e0'); M.name = f'amaxi-{lod}'; return M
def amaxib(lod): M = ES.coche(lod, '#6f9ab8'); M.name = f'amaxib-{lod}'; return M
def agrotiko(lod): M = NP.keitora(lod); M.name = f'agrotiko-{lod}'; return M


def elies(lod):
    """An olive plot, 24 m square: twelve old trees, gnarled stems and silver-green heads on tilled earth."""
    M = K.Mesh(f'elies-{lod}'); R = random.Random(9); n = seg(lod, 8, 6, 4)
    for i in range(4):
        for j in range(3):
            x, y, s = -9 + 6 * i + R.uniform(-.9, .9), -7 + 7 * j + R.uniform(-.9, .9), R.uniform(.85, 1.2); cyl(M, x, y, -.4, 1.1 * s, .32 * s, '#7d7263', n, .2 * s)
            for k in range((5, 3, 1)[lod]):
                a = k * 2.4 + i; r = 1.0 * s if k else 0; c = ('#8d9a6c', '#7f8e62', '#9aa67c', '#75855a')[(k + j) % 4]
                if k: bar(M, (x, y, 1 * s), (x + math.cos(a) * r * .8, y + math.sin(a) * r * .8, 2 * s), .1, '#7d7263', 4)
                dome(M, x + math.cos(a) * r, y + math.sin(a) * r, 1.5 * s + (k % 2) * .4, [(.5 * s, 0), (1.25 * s, .5 * s), (1.2 * s, 1.1 * s), (.6 * s, 1.7 * s), (0, 1.9 * s)], c, n)
    return M


# ---------------------------------------------------------------- Santorini
def belfry(M, x, y, w, z, tiers, lod, col=ASP):
    """A stepped bell wall: rows of open arches, a bell in each, a cross on top."""
    for t, k in enumerate(tiers):
        W, h = w * k / tiers[0], 1.5; o = W / k
        for i in range(k + 1): bx(M, x - W / 2 + o * i - .13, x - W / 2 + o * i + .13, y - .25, y + .25, z, z + h, col)
        bx(M, x - W / 2 - .18, x + W / 2 + .18, y - .3, y + .3, z + h, z + h + .32, col)
        for i in range(k):
            cx = x - W / 2 + o * (i + .5); cyl(M, cx, y, z + .62, z + 1.1, .22, '#9a7a3c', seg(lod, 8, 6, 4), .1); bar(M, (cx, y, z + 1.1), (cx, y, z + h), .025, IRON, 3)
        z += h + .32
    bx(M, x - .04, x + .04, y - .04, y + .04, z, z + .75, col); bx(M, x - .24, x + .24, y - .04, y + .04, z + .42, z + .5, col)


def bdome(M, x, y, z, r, lod, col=BLE, drum=1.2):
    n = seg(lod, 18, 12, 8); cyl(M, x, y, z, z + drum, r * 1.02, ASP, n); cyl(M, x, y, z + drum, z + drum + .14, r * 1.1, ASP_S, n)
    for k in range(8 if lod < 2 else 4): a = k / (8 if lod < 2 else 4) * math.tau + .2; bar(M, (x + math.cos(a) * r * 1.03, y + math.sin(a) * r * 1.03, z + .3), (x + math.cos(a) * r * 1.03, y + math.sin(a) * r * 1.03, z + drum - .15), .14, '#2c3a48', 4)
    z += drum + .14; m = (6, 4, 3)[lod]; dome(M, x, y, z, [(r * math.cos(math.pi / 2 * i / m), r * 1.02 * math.sin(math.pi / 2 * i / m)) for i in range(m + 1)], col, n); t = z + r * 1.02
    cyl(M, x, y, t - .05, t + .3, .16, ASP, 6); bx(M, x - .04, x + .04, y - .04, y + .04, t + .3, t + 1.1, ASP); bx(M, x - .25, x + .25, y - .04, y + .04, t + .7, t + .78, ASP)


def vaultroof(M, x0, x1, y0, y1, z, lod, col=ASP, shade=ASP_S):
    """A barrel roof along Y."""
    n = (8, 5, 3)[lod]; r = (x1 - x0) / 2; cx = (x0 + x1) / 2; P = [(cx - r * math.cos(math.pi * i / n), z + r * .8 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (a, b), (c, d) in zip(P, P[1:]): M.face([(a, y0, b), (a, y1, b), (c, y1, d), (c, y0, d)][::-1], col)
    M.face([(a, y1, b) for a, b in P], shade); M.face([(a, y0, b) for a, b in P][::-1], shade)


def ekklisia(lod):
    """The big church: a long white nave, the blue dome on its drum, two apses, a three-tier bell wall, a terrace."""
    M = K.Mesh(f'ekklisia-{lod}'); bx(M, -8, 8, -9, 10, -4.5, .5, ASP_S); bx(M, -5, 5, -7, 5.5, .5, 6, ASP); bx(M, -7, 7, -3.6, 2.2, .5, 5, ASP); bx(M, -5.2, 5.2, -7.2, 5.7, 5.9, 6.3, ASP_S)
    vaultroof(M, -3, 3, -7, 5.5, 6.3, lod); bdome(M, 0, -1, 7.6, 3.4, lod, drum=1.7); cyl(M, 0, -7, .5, 4.6, 2.2, ASP, seg(lod, 12, 8, 6)); dome(M, 0, -7, 4.6, [(2.2, 0), (1.6, .9), (0, 1.5)], ASP, seg(lod, 12, 8, 6))
    # [polish] its sides and back are seen too: tall blue-framed lights, a vestry with its own door
    [shutwin(M, q, q * 7, y, 1.9, .7, 1.9, 'x') for q in (-1, 1) for y in (-2.2, .8)]; [shutwin(M, q, q * 5, y, 2.1, .6, 1.8, 'x') for q in (-1, 1) for y in (-5.4, 3.9)]
    bx(M, -4.9, -1.9, -10, -7, -2.5, 3.1, ASP); bx(M, -5.05, -1.75, -10.15, -7, 3.1, 3.4, ASP_S); bx(M, -3.9, -2.9, -10.07, -10, .5, 2.5, BLE); shutwin(M, -1, -9.2, 0, 2.2, .55, 1.4, 'y'); [shutwin(M, -1, -7, u, 3.4, .6, 1.3, 'y') for u in (3.6,)]
    pane(M, 0, 5.5, .5, 1.6, 3, False); [pane(M, x, 5.5, 1.6, .8, 1.7) for x in (-3.3, 3.3)]; belfry(M, 0, 5.2, 5.2, 8.2, (3, 2, 1), lod) if lod < 2 else [bx(M, -2.7 + .87 * k, 2.7 - .87 * k, 4.95, 5.45, 8.2 + 1.82 * k, 10.02 + 1.82 * k, ASP) for k in range(3)]
    [bx(M, x0, x1, y0, y1, .5, 1.3, ASP) for x0, x1, y0, y1 in ((-8, -7.7, -9, 10), (7.7, 8, -9, 10), (-8, -1.6, 9.7, 10), (1.6, 8, 9.7, 10))]; [glow(x - .12, x + .12, 9.78, 9.92, 1.3, 1.6, FOS) for x in (-7.8, -4.6, 4.6, 7.8)]; return M


def ekklisiab(lod):
    M = K.Mesh(f'ekklisiab-{lod}'); bx(M, -3, 3, -4, 4, -4, .3, ASP_S); bx(M, -2.2, 2.2, -3.4, 2.8, .3, 3.4, ASP); vaultroof(M, -2.2, 2.2, -3.4, 2.8, 3.4, lod, BLE, ASP); pane(M, 0, 2.8, .3, 1, 2.1, False); belfry(M, 0, 2.7, 1.7, 4.7, (1,), lod); pane(M, 1.5, 2.8, 1.4, .4, .7); return M


def kampana(lod): M = K.Mesh(f'kampana-{lod}'); bx(M, -2.4, 2.4, -.5, .5, -1.5, 3.2, ASP); arch(M, 0, .5, 0, 1.6, 2.4, '#3a5f94', lod); belfry(M, 0, 0, 4, 3.2, (3, 2, 1), lod); return M


def mylos(lod):
    """A windmill: the round white tower, the reed cap, twelve spars with their canvas."""
    M = K.Mesh(f'mylos-{lod}'); n = seg(lod, 16, 10, 7); cyl(M, 0, 0, -4, 6.8, 3.3, ASP, n, 2.7); cyl(M, 0, 0, 6.8, 9.4, 3.15, '#a98e62', n, .25); pane(M, 0, 2.95, 0, 1.1, 2.1, False); pane(M, 0, 2.75, 4, .7, .8)
    c = (0, 4.3, 7.6); bar(M, (0, 0, 7.6), (0, 4.8, 7.6), .16, XY_D, 5); m = (12, 12, 6)[lod]; R = 5.2
    for k in range(m):
        a, b = k / m * math.tau, (k + 1) / m * math.tau; p = (math.cos(a) * R, c[1], c[2] + math.sin(a) * R); q = (math.cos(b) * R * .8, c[1], c[2] + math.sin(b) * R * .8); bar(M, c, p, .05, XY, 3)
        if lod < 2: bar(M, p, (math.cos(b) * R, c[1], c[2] + math.sin(b) * R), .02, '#8a7a60', 3)
        if k % 2 == 0: s = .5; t = [(math.cos(a) * 1.6, c[1] + .05, c[2] + math.sin(a) * 1.6), (math.cos(a) * R * .95, c[1] + .05, c[2] + math.sin(a) * R * .95), (math.cos(a + s * .6) * R * .8, c[1] + .25, c[2] + math.sin(a + s * .6) * R * .8)]; M.face(t, '#f1ead8'); M.face(t[::-1], '#e3dac4')
    return M


def umbr(M, x, y, z, lod): bar(M, (x, y, z), (x, y, z + 2.2), .04, '#e6e0d0', 4); cyl(M, x, y, z + 2, z + 2.5, 1.2, '#f2ecdc', seg(lod, 8, 6, 4), .05)
def toichos(lod): M = K.Mesh(f'toichos-{lod}'); bx(M, -3, 3, -.22, .22, -1.4, .85, ASP, skip=('b',)); bx(M, -3, 3, -.28, .28, .85, .97, ASP_S); return M




def plio(lod):
    """An island ferry, 120 m: blue hull, white decks, a raked funnel, lit rows of windows."""
    M = K.Mesh(f'plio-{lod}'); L, W = 60, 10; n = (10, 6, 4)[lod]; w = lambda t: W * (1 if t < .62 else max(.04, 1 - ((t - .62) / .38) ** 1.8))
    for i in range(n):
        a, b = i / n, (i + 1) / n; x0, x1 = -L + 2 * L * a, -L + 2 * L * b; u, v = w(a), w(b); f0, f1 = 7 + 3 * max(0, a - .7) * 3, 7 + 3 * max(0, b - .7) * 3
        for s in (1, -1):
            for z0, z1, q0, q1, c in ((-3, 1, .86, .94, '#9a3a30'), (1, None, .94, 1, BLE)):
                h0, h1 = (z1 or f0), (z1 or f1); p = [(x0, s * u * q0, z0), (x1, s * v * q0, z0), (x1, s * v * q1, h1), (x0, s * u * q1, h0)]; M.face(p[::-1] if s > 0 else p, c)
        M.face([(x0, -u, f0), (x1, -v, f1), (x1, v, f1), (x0, u, f0)], '#7a8a92')
    M.face([(-L, 9.4, -3), (-L, -9.4, -3), (-L, -10, 7), (-L, 10, 7)], BLE_D)
    for k, (a, b) in enumerate(((-58, 34), (-56, 30), (-50, 24), (-30, 16))):
        z = 7 + 3 * k; y = 9.4 - .5 * k; bx(M, a, b, -y, y, z, z + 2.8, '#f4f4f0'); bx(M, a, b + 1, -y - .3, y + .3, z + 2.8, z + 3, '#dfe2e2')
        for j in range(int((b - a) / (3.2, 4.8, 9)[lod])): x = a + 1.4 + j * (3.2, 4.8, 9)[lod]; [(glow if (j * 5 + k * 3) % 7 < 2 else lambda *q: bx(M, *q[:-1], '#2f4152') if lod < 2 else None)(x, x + 1.6, *sorted((s * y, s * (y + .06))), z + 1, z + 2, FOS) for s in (1, -1)]
    bx(M, -34, -22, -4, 4, 19, 26, BLE); bx(M, -34.2, -21.8, -4.1, 4.1, 23, 24.4, '#f0c23c'); bar(M, (6, 0, 19), (6, 0, 30), .3, '#f4f4f0', 5); return M


def kaiki(lod, hullc='#f4f1e6', trim=BLE):
    M = K.Mesh(f'kaiki-{lod}'); ES.hull(M, 0, 0, 0, 8, 2.6, 1.25, hullc, '#b98a52', n=seg(lod, 9, 7, 5)); bx(M, -.9, .9, -2.4, -.4, 1, 2.6, '#f4f1e6'); bx(M, -1.05, 1.05, -2.6, -.2, 2.6, 2.72, trim); bar(M, (0, .8, 1), (0, .8, 4.4), .06, XY, 4); bar(M, (0, .8, 4.3), (0, 3.6, 1.4), .02, XY, 3); bx(M, -.75, .75, -.4, -.34, 1.7, 2.3, '#2c3a48'); return M


def gaidouri(lod):
    M = ES.herd('gaidouri', lod, 4, 1.15, ('#8f8478', '#7a6e62', '#a3978a', '#6a5a4c'), 2.6, 21, '#5a5048', False, 0); return M






# ---------------------------------------------------------------- Santorini, the polish pass (18 Dec 2026): the white quarters built to be seen from the road
LAVA, LAVA_D, LAVA_R, SUN, SEAGREEN = '#69615c', '#57514d', '#7a625b', '#f3ead6', '#5fc4c9'
WASH = [ASP] * 7 + [SUN, '#f3dccb', '#eecdb8', '#f4e6c2', '#e4ecf0']   # (whitewash, and one house in four or five in the island's pinks and ochres)


def arched(M, x, Y, z, w, h, lod, frame=BLE, fill='#2c3a48', lit=False):
    """An arched door or window on a +Y wall: its painted frame, then its pane."""
    def poly(m, r, z0, z1, d, col):
        n = (7, 4, 2)[lod]; P = [(x - r, Y + d, z0), (x + r, Y + d, z0)] + [(x + r * math.cos(math.pi * k / n), Y + d, z1 + r * math.sin(math.pi * k / n)) for k in range(n + 1)]; m.face(P[::-1], col)
    r = w / 2
    if lod < 2: poly(M, r + .13, z - .02, z + h - r, .05, frame)
    if not lit: poly(M, r, z, z + h - r, .08, fill)
    elif G is not None: poly(G, r, z, z + h - r, .08, FOS)


def shutwin(M, s, at, u, z, w, h, axis='x', col=BLE):
    """A small blue-shuttered window on a side (axis x: the wall faces ±X) or back wall (axis y: ±Y)."""
    for a, b, d, c in ((u - w / 2 - .34, u + w / 2 + .34, .05, col), (u - w / 2, u + w / 2, .08, '#2c3a48')):
        q = sorted((at, at + s * d)); bx(M, *((*q, a, b) if axis == 'x' else (a, b, *q)), z, z + h, c)


def mound(M, x, y, z, s, lod, R, cols=('#d23f86', '#c12f74', '#dd5f9a', '#b52a6c')):
    """A bougainvillea heaped on a wall, s across: many small lumps of two or three pinks, a little green among them."""
    n = seg(lod, 6, 5, 4); m = (int(9 + 5 * s), 4, 1)[lod]; q = (.2 + .07 * s, .2 * s, .42 * s)[lod]
    for k in range(m):
        a = k * 2.4; t = math.sqrt((k + .5) / m) if m > 1 else 0; u, v = math.cos(a) * t * s * .62, math.sin(a) * t * s * .3; e = q * (1.15 - .35 * t)
        dome(M, x + u, y + .12 * math.sin(k * 1.9), z + v + .1 * s, [(e * .6, -.1 * e), (e, .45 * e), (e * .7, 1.0 * e), (0, 1.25 * e)][(0 if lod < 2 else 1):], PRA_D if k % 6 == 3 else R.choice(cols), n)


def spiti(M, x, y, z, w, d, h, R, lod, kind, col, foot, back=False):
    """One house, its front wall on y, its body behind: 'v' a barrel vault (door, two windows, a lunette), 'c' a cube with a parapet, 'o' a cube under a low white cupola, '2' two storeys with a terrace."""
    f = R.choice((BLE, BLE, BLE, '#4f8f9a', '#7a4a36', '#2c6a8a')); H = h * 1.75 if kind == '2' else h; x0, x1 = x - w / 2, x + w / 2
    bx(M, x0, x1, y - d, y, z - foot, z + H, col, skip=('b',))
    if kind == 'v': vaultroof(M, x0, x1, y - d, y, z + H, lod, col, col)
    else:
        if lod < 1: [bx(M, *q, z + H, z + H + .38, ASP) for q in ((x0, x1, y - .2, y), (x0, x1, y - d, y - d + .2), (x0, x0 + .2, y - d, y), (x1 - .2, x1, y - d, y))]
        else: bx(M, x0 - .05, x1 + .05, y - d, y + .05, z + H, z + H + .3, ASP, skip=('b',))
        if kind == 'o': dome(M, x, y - d / 2, z + H, [(min(w, d) * .4, 0), (min(w, d) * .38, .5), (min(w, d) * .24, 1.25), (0, 1.6)], ASP, seg(lod, 12, 8, 6))
    g = w * .3; arched(M, x if kind == 'v' else x - g, y, z, 1.05, 2.15, lod, f, f if R.random() < .6 else '#2c3a48')
    for u in ((-g, g) if kind == 'v' else (g * .75,)): arched(M, x + u, y, z + .8, .72, 1.2, lod, f, lit=R.random() < .5)
    if kind == 'v': arched(M, x, y, z + H + .18, .7, .75, lod, f, lit=R.random() < .4)
    if kind == '2':
        for u in (-g, g): arched(M, x + u, y, z + h + .35, .8, 1.6, lod, f, lit=R.random() < .5)
    if R.random() < .6 and lod < 1 and kind != 'v': bx(M, x1 - .8, x1 - .3, y - d + .5, y - d + 1, z + H, z + H + 1.1, ASP); bx(M, x1 - .9, x1 - .2, y - d + .4, y - d + 1.1, z + H + 1.1, z + H + 1.22, ASP_D)
    if lod < 1: [shutwin(M, s, at, y - d / 2, z + 1, .7, .95, 'x', f) for s, at in ((-1, x0), (1, x1))]
    if back:
        shutwin(M, -1, y - d, x + g, z + 1, .75, 1, 'y', f); bx(M, x - g - .55, x - g + .55, y - d - .06, y - d, z, z + 2.15, f)
        if kind == '2': [shutwin(M, -1, y - d, x + u, z + h + .7, .75, 1.1, 'y', f) for u in (-g, g)]


def terrace(M, x0, x1, y, z, deep, foot, R, lod):
    """A row's terrace: its floor, the white wall at its edge with a step down in it, now and then a pool, a parasol, pots, a bougainvillea."""
    bx(M, x0, x1, y, y + deep, z - foot, z - .04, ASP, skip=('b',)); 
    if lod < 2: M.face([(x0, y, z + .01), (x1, y, z + .01), (x1, y + deep - .26, z + .01), (x0, y + deep - .26, z + .01)], '#d9cfbd'); bx(M, x0, x1, y + deep - .26, y + deep, z - .04, z + .62, ASP, skip=('b',))
    q = R.random(); c = (x0 + x1) / 2
    if q < .2 and x1 - x0 > 4: bx(M, c - 1.6, c + 1.6, y + .7, y + deep - .5, z, z + .06, SEAGREEN, skip=('b',)); bx(M, c - 1.85, c + 1.85, y + .5, y + deep - .3, z, z + .03, ASP, skip=('b',))
    elif q < .5:
        if lod < 1: umbr(M, c + R.uniform(-1, 1), y + deep * .5, z, lod)
    elif q < .68: mound(M, x0 + .8, y + .5, z + .5, 1.9, lod, R)
    if R.random() < .6 and lod == 0: dome(M, x1 - .6, y + deep - .7, z, [(.18, 0), (.32, .35), (.22, .62)], KER, 6); dome(M, x1 - .6, y + deep - .7, z + .6, [(.3, 0), (.34, .25), (0, .55)], PRA, 5)


def quarter(name, lod, W, rows, seed, step, deep, foot, up=1, church=None, solid=False, back=False, taper=0., tall=.16, terr=2.4):
    """A white quarter on a slope: rows of houses, each on its terrace, a stepped lane through them. up=1: the rows climb away behind the first
    (which stands at the origin); up=-1: the first stands on the rim at the origin and the rest go down the slope in front of it."""
    M = K.Mesh(f'{name}-{lod}'); R = random.Random(seed); lane = R.uniform(-W * .12, W * .12)
    for r in range(rows):
        y, z = (-r * deep, r * step) if up > 0 else (r * deep, -r * step); half = W / 2 * (1 - taper * r / max(1, rows - 1)) if up > 0 else W / 2 * (1 - taper * (r / max(1, rows - 1) if r else .15))
        ft = foot + (r * step if solid and up > 0 else 0); x = -half + R.uniform(0, 1.2); off = R.uniform(-.5, .5)
        while x < half - 3.2:
            w = R.uniform(3.9, 6.2); lx = lane + math.sin(r * 1.3) * 1.5
            if x < lx + 1 and x + w > lx - 1: x = lx + 1; continue
            c = x + w / 2; ch = next((q for q in church or () if q[0] == r and abs(c - q[1]) < 5.2), None)
            if ch is None:
                q = random.Random(R.random()); kd = '2' if q.random() < tall else q.choice('vvvcco'); yy = y + q.uniform(-.35, .35) + off; spiti(M, c, yy, z, w, deep - terr, q.uniform(2.7, 3.2), q, lod, kd, q.choice(WASH), ft, back and r == 0); terrace(M, x, x + w, yy, z, terr, ft, q, lod)   # (a house's own dice: the same house at every level of detail)
            x += w + R.choice((0, 0, .25, .6))
        if r < rows - 1 or up < 0:   # the lane's steps
            n = (9, 4, 1)[lod]; lx = lane + math.sin(r * 1.3) * 1.5; s = 1 if up > 0 else -1
            for k in range(n):
                a = y + terr - s * deep * k / n; b = a - s * deep / n; zz = z + (step * (k + 1) / n if up > 0 else -step * k / n); bx(M, lx - .95, lx + .95, min(a, b), max(a, b), zz - ft - .8, zz, ('#e6dccb', ASP)[k % 2], skip=('b',))
    for r, cx, rad, bell in church or ():
        y, z = (-r * deep, r * step) if up > 0 else (r * deep, -r * step); s = rad / 2.4; ft = foot + (r * step if solid and up > 0 else 0)
        bx(M, cx - 3.4 * s, cx + 3.4 * s, y - 6.4 * s, y + .4, z - ft, z + 3.5 * s, ASP, skip=('b',)); bx(M, cx - 3.55 * s, cx + 3.55 * s, y - 6.55 * s, y + .55, z + 3.3 * s, z + 3.6 * s, ASP_S); vaultroof(M, cx - 1.7 * s, cx + 1.7 * s, y - 6.4 * s, y + .4, z + 3.5 * s, lod)
        bdome(M, cx, y - 3 * s, z + 3.9 * s, rad, lod, drum=1.1 * s); arched(M, cx, y + .4, z, 1.2, 2.5, lod, BLE, BLE); [arched(M, cx + u, y + .4, z + 1.1, .6, 1.3, lod, BLE, lit=True) for u in (-2.1 * s, 2.1 * s)]
        if lod < 2: [shutwin(M, q, cx + q * 3.4 * s, y - 3 * s, z + 1.3, .6, 1.3, 'x') for q in (-1, 1)]
        if bell: belfry(M, cx + bell * 2.6 * s, y + .3, 2.5, z + 3.5 * s, (2, 1), lod)
        terrace(M, cx - 3.4 * s, cx + 3.4 * s, y + .4, z, terr, ft, random.Random(1), 2)
    return M


def geitonia(lod): return quarter('geitonia', lod, 36, 4, 12, 2.0, 7.4, 3.2, church=((2, 8, 2.2, -1),), taper=.35)
def geitoniab(lod): return quarter('geitoniab', lod, 26, 3, 29, 1.9, 7.4, 3.2, taper=.3, tall=.3)
def kaldera(lod): return quarter('kaldera', lod, 42, 4, 17, 2.0, 5.8, 4.6, up=-1, church=((0, -9, 2.7, 1), (1, 12, 1.9, 0)), back=True, taper=.45, tall=.3)
def oia(lod):
    """Oia as the rider meets it at the line: six terraces of white houses climbing the last ridge, three blue domes over them."""
    return quarter('oia', lod, 52, 6, 41, 3.0, 5.6, 8, church=((1, 13, 2.2, 1), (3, -9, 3.1, -1), (4, 9, 2.4, 1)), solid=True, taper=.5, tall=.12)


def limani(lod):
    """Athinios: the quay's concrete apron (x -64..55 along the road, its edge toward the road at y 19, 11 at its near end), the ticket office and the cafe under the awnings, a
    coach, two lorries waiting for the boat, bollards, a lamp mast, nets and crates."""
    M = K.Mesh(f'limani-{lod}'); R = random.Random(8); bx(M, -28, 55, -18, 19.2, -5, 0, '#a9a7a2', skip=('b',)); bx(M, -64, -28, -18, 11, -5, 0, '#a9a7a2', skip=('b',)); bx(M, -28, 55, -18, -17.2, 0, .5, '#8f867a')
    for k in range((9, 5, 0)[lod]): bx(M, -27 + 9 * k, -26.4 + 9 * k, -16.6, -16, 0, .7, '#3a3f44')
    for x0, x1, h, c, aw in ((-22, -8, 3.6, ASP, BLE), (-7, 8, 6.6, SUN, '#f4f1e6'), (9, 21, 3.6, ASP, BLE), (22, 34, 6.4, '#f0cdb4', BLE)):
        bx(M, x0, x1, -15, -7, -.5, h, c, skip=('b',)); bx(M, x0 - .15, x1 + .15, -15.15, -6.85, h, h + .4, ASP); m = int((x1 - x0) / 3.2); w = (x1 - x0) / m
        for k in range(m):
            cx = x0 + w * (k + .5); arched(M, cx, -7, .05, 1.7, 2.7, lod, BLE, lit=(k + int(x0)) % 3 != 0)
            if h > 5: arched(M, cx, -7, 3.9, 1.0, 1.8, lod, BLE, lit=k % 2 == 0)
        n = (10, 6, 3)[lod]
        for k in range(n): a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; q = [(a, -6.9, 3.35), (b, -6.9, 3.35), (b, -3.8, 2.75), (a, -3.8, 2.75)]; M.face(q[::-1], aw if k % 2 else '#f4f1e6'); M.face(q, '#cfc6b4')
        if lod < 2: [bar(M, (x, -3.85, 0), (x, -3.85, 2.75), .05, '#e2ddd0', 4) for x in (x0 + .2, x1 - .2)]
    if lod < 2: [chairset(M, x, y, lod, BLE) for x in (-5, -1.5, 2, 5.5) for y in (-5.3, -2.6)]
    # a coach and two lorries
    def lorry(x, y, cab, box):
        bx(M, x - 5, x + 2.4, y - 1.25, y + 1.25, .95, 3.7, box); bx(M, x + 2.7, x + 4.8, y - 1.2, y + 1.2, .6, 2.9, cab); bx(M, x + 4.8, x + 4.86, y - 1.05, y + 1.05, 1.7, 2.7, GLASS); bx(M, x - 5, x + 4.6, y - .9, y + .9, .55, .95, '#3a3f44')
        for wx in (-4, -2.8, 3.6): [NP_tyre(M, x + wx, y + s * 1.1, lod) for s in (-1, 1)]
    lorry(40, -2, '#d8d4c8', '#e9e4d8'); lorry(40, 3.4, '#b5483a', '#6f9ab8')
    bx(M, 14, 25.5, .2, 2.75, .45, 3.3, '#eef0ee'); bx(M, 14, 25.5, .16, 2.79, .45, 1.2, BLE); [bx(M, 14.4, 25.2, *q, 1.75, 2.75, GLASS) for q in ((.14, .2), (2.75, 2.81))]; bx(M, 25.5, 25.56, .4, 2.55, 1.3, 2.9, GLASS); [NP_tyre(M, x, y, lod) for x in (16, 23.2) for y in (.35, 2.6)]
    for x in (-25, 12, 50): cyl(M, x, 14.5, 0, 9, .13, '#8d9294', seg(lod, 7, 5, 4), .08); bar(M, (x, 14.5, 8.8), (x, 12.6, 9.2), .06, '#8d9294', 4); glow(x - .25, x + .25, 12.2, 12.9, 9.1, 9.2, '#ffe2ae')
    for k in range((10, 6, 2)[lod]): x, y = -16 + R.uniform(-5, 5), 3 + R.uniform(-3, 3); bx(M, x - .45, x + .45, y - .3, y + .3, 0, R.choice((.35, .7)), R.choice(('#3f86b8', '#d8702c', '#e9e4d8', '#c9a24a')))
    dome(M, -22, 5, 0, [(1.6, 0), (1.5, .35), (.8, .7), (0, .85)], '#d8a03c', seg(lod, 9, 7, 5)); dome(M, -19, 7.4, 0, [(1.2, 0), (1.1, .3), (0, .65)], '#4f8f7a', seg(lod, 9, 7, 5)); return M


def NP_tyre(M, x, y, lod):
    n = seg(lod, 10, 7, 5); P = [(x + math.cos(k / n * math.tau) * .48, .48 + math.sin(k / n * math.tau) * .48) for k in range(n)]
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]): M.face([(a, y - .16, b), (a, y + .16, b), (c, y + .16, d), (c, y - .16, d)], '#2a2d30')
    M.face([(a, y - .16, b) for a, b in P], '#4a4e52'); M.face([(a, y + .16, b) for a, b in P][::-1], '#4a4e52')


def drywall(M, x0, x1, y, z, h, lod, R, col=(LAVA, LAVA_D, '#7b736c', LAVA_R), foot=1.6):
    """A dry wall of black and red lava: uneven blocks in two or three courses."""
    n = max(1, int((x1 - x0) / (.9, 1.8, 5)[lod])); m = (3, 2, 1)[lod]; e = (x1 - x0) / n
    for j in range(m):
        for i in range(n):
            a = x0 + e * i + (e * .5 * (j % 2) if n > 1 else 0); b = min(x1, a + e * .97); q = R.uniform(-.07, .07)
            if b - a > .1: bx(M, a, b, y - .3 + q, y + .3 + q, z - (foot if j == 0 else 0) + h * j / m, z + h * (j + 1) / m + (R.uniform(-.05, .09) if j == m - 1 else 0), col[min(3, int(R.random() ** 1.6 * 4))], skip=('b',) if j else ('b',))


def kouloura(M, x, y, z, s, lod, R):
    """A basket vine: the old wood wound in a ring, the leaves over it, open in the middle."""
    c = R.choice(('#66763f', '#70804a', '#5c6c38', '#7a8852'))
    if lod == 2: P = [(x + math.cos(a) * .85 * s, y + math.sin(a) * .85 * s, z) for a in (0, 1.57, 3.14, 4.71)]; [M.face([u, v, (x, y, z + .6 * s)], c) for u, v in zip(P, P[1:] + P[:1])]; return
    n = seg(lod, 6, 4); P = [(.7, -.12), (.88, .16), (.62, .5), (.2, .26)][:(4, 3)[lod]]
    if lod < 1: cyl(M, x, y, z - 1.1, z + .02, .42 * s, '#4a423a', n, .62 * s)
    for (r0, z0), (r1, z1) in zip(P, P[1:]): cyl(M, x, y, z + z0 * s, z + z1 * s, r0 * s, c, n, r1 * s)


def ampeli(lod):
    """Santorini's vines, each wound into a basket on the pumice: a strip 14 m along the road and 7.5 m deep (strips stand one behind the other up a
    slope), a few dark stones turned out of the ground between them."""
    M = K.Mesh(f'ampeli-{lod}'); R = random.Random(5)
    for i in range(6):
        for j in range(3): x, y = -5.9 + i * 2.35 + (j % 2) * .9 + R.uniform(-.25, .25), 2.4 - j * 2.4 + R.uniform(-.25, .25); kouloura(M, x, y, 0, R.uniform(.85, 1.2), lod, R)
    if lod < 1: [dome(M, R.uniform(-6.5, 6.5), R.uniform(-3.4, 3.4), -.1, [(.28, 0), (.24, .2), (0, .32)], LAVA, 5) for _ in range(7)]
    return M


def kantina(lod):
    """A canteen van at a viewpoint: the hatch up and lit, a striped awning, a menu board, three stools and a crate of oranges."""
    M = K.Mesh(f'kantina-{lod}'); bx(M, -2.3, 2.3, -1.05, 1.05, .5, 2.75, '#f2efe6'); bx(M, -2.32, 2.32, -1.07, 1.07, .5, 1.15, '#4f8fb0'); bx(M, -3.5, -2.3, -1, 1, .5, 1.7, '#f2efe6'); bx(M, -3.3, -2.3, -.95, .95, 1.7, 2.4, GLASS); bx(M, -3.1, -2.3, -1, 1, 2.4, 2.5, '#f2efe6')
    bx(M, -1.5, 1.9, 1.05, 1.1, 1.3, 2.4, '#3a3530'); glow(-1.45, 1.85, 1.1, 1.12, 1.45, 2.35, '#ffd48a'); bx(M, -1.6, 2, 1.05, 1.45, 1.2, 1.28, '#d9cfbd'); [NP_tyre(M, x, y, lod) for x in (-2.8, 1.3) for y in (-.92, .92)]
    for k in range(6): a, b = -1.7 + k * .65, -1.7 + (k + 1) * .65; q = [(a, 1.05, 2.65), (b, 1.05, 2.65), (b, 2.5, 2.35), (a, 2.5, 2.35)]; M.face(q[::-1], (BLE, '#f4f1e6')[k % 2]); M.face(q, '#cfc6b4')
    if lod < 2: [(cyl(M, x, 2.1, .62, .7, .2, '#d9b878', 6), cyl(M, x, 2.1, 0, .62, .04, IRON, 4)) for x in (-1, .1, 1.2)]; bx(M, 2.6, 3.3, 1.2, 1.28, 0, 1.2, '#2c3a34'); bx(M, 2.5, 3.1, .2, .7, 0, .35, XY); [dome(M, 2.65 + .15 * (k % 3), .32 + .13 * (k // 3), .33, [(.07, 0), (.08, .07), (0, .14)], '#e08a2c', 5) for k in range(9)]
    return M


def pezoula(lod):
    """An old field terrace: 14 m of black and red lava dry wall, capers hanging from it, a gap where it has slipped."""
    M = K.Mesh(f'pezoula-{lod}'); R = random.Random(13); drywall(M, -7, 2.6, 0, 0, 1.35, lod, R); drywall(M, 2.6, 4, .1, 0, .6, lod, R); drywall(M, 4, 7, 0, 0, 1.25, lod, R)
    for x, z, s in ((-4.6, .8, 1), (-.6, 1, .8), (5.4, .7, 1.1)): mound(M, x, .35, z - .3, 1.5 * s, min(2, lod + 1), R, ('#7d8a5e', '#8a9668', '#707d52'))
    if lod < 2: [dome(M, x, .9 + q, -.15, [(.35, 0), (.4, .2), (.15, .45)], LAVA_R if q else LAVA, 5) for x, q in ((2.9, 0), (3.5, .5), (-6, .2))]
    return M


def kanava(lod):
    """A cave winery: five barrel vaults of lava and whitewash side by side behind a yard, big doors, casks, a pergola, a trodden press floor."""
    M = K.Mesh(f'kanava-{lod}'); R = random.Random(19); x = -15
    for k, w in enumerate((5.6, 6.4, 7.4, 6.0, 5.2)):
        h = (2.4, 2.6, 3.2, 2.6, 2.4)[k]; c = (ASP, '#f2dfae', ASP, '#e9b79a', ASP)[k]; bx(M, x, x + w, -9, 0, -2.5, h, c, skip=('b',)); vaultroof(M, x, x + w, -9, 0, h, lod, ASP, c); m = x + w / 2
        arched(M, m, 0, 0, 2.1 if k == 2 else 1.4, 3.0 if k == 2 else 2.3, lod, '#7a4a36', '#5c3a28'); [arched(M, m + u, 0, 1, .6, 1.1, lod, '#7a4a36', lit=True) for u in (-w * .33, w * .33)]; arched(M, m, 0, h + .5, .8, .85, lod, '#7a4a36', lit=k == 2); x += w
    drywall(M, -16, -5, 10, 0, .8, lod, R, foot=1); drywall(M, 4, 17, 10, 0, .8, lod, R, foot=1); bx(M, -15.4, 16, 0, 9.7, -2, -.02, '#cdbfa6', skip=('b',))
    for a in (-13, -10.4, -7.8):   # the pergola
        for b in (2.4, 6.4): bx(M, a - .12, a + .12, b - .12, b + .12, 0, 2.6, ASP)
    n = (12, 7, 3)[lod]; [bx(M, -13.6, -7.2, 2 + 4.8 * k / n, 2.2 + 4.8 * k / n, 2.6, 2.7, XY) for k in range(n)]; [mound(M, x, y, 2.5, 2.2, lod, R, ('#7f8c52', '#8b9660', '#748149')) for x, y in ((-12.4, 3), (-9.4, 5.4))]
    if lod < 2: [chairset(M, x, 4.4, lod, BLE) for x in (-12, -8.8)]
    for x, y, z in ((10, 2, .62), (11.4, 2, .62), (12.8, 2, .62), (10.7, 2, 1.75), (12.1, 2, 1.75)): log(M, x, y - .85, y + .85, z, .62, '#8a5f3c', seg(lod, 10, 7, 5), '#a87a4c'); [cyl_y(M, x, y + q, z, .645, .09, '#4a4e52', seg(lod, 10, 7, 5)) for q in (-.55, .55)] if lod < 2 else None
    mound(M, 3.4, .3, 2, 2.4, lod, R); return M


def cyl_y(M, x, y, z, r, w, col, n):
    P = [(x + math.cos(k / n * math.tau) * r, z + math.sin(k / n * math.tau) * r) for k in range(n)]
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]): M.face([(a, y - w / 2, b), (c, y - w / 2, d), (c, y + w / 2, d), (a, y + w / 2, b)][::-1], col)


def gourounes(lod):
    """Three hired quad bikes nosed in at a viewpoint: how most people see the island."""
    M = K.Mesh(f'gourounes-{lod}')
    for k, c in enumerate(('#c8382c', '#2f6fb5', '#e2a032')):
        x, y = -2.1 + 2.1 * k, (.1, -.15, .05)[k]
        for sx in (-.5, .5):
            for wy in (-.62, .62): P = [(y + wy + math.cos(i / 7 * math.tau) * .3, .3 + math.sin(i / 7 * math.tau) * .3) for i in range(7)]; [M.face([(x + sx - .12, a, b), (x + sx - .12, e, f), (x + sx + .12, e, f), (x + sx + .12, a, b)], '#2a2d30') for (a, b), (e, f) in zip(P, P[1:] + P[:1])]; M.face([(x + sx + .12, a, b) for a, b in P], '#4a4e52'); M.face([(x + sx - .12, a, b) for a, b in P][::-1], '#4a4e52')
        bx(M, x - .22, x + .22, y - .85, y + .85, .38, .68, '#3a3f44'); bx(M, x - .62, x + .62, y + .34, y + .95, .6, .72, c); bx(M, x - .62, x + .62, y - .95, y - .34, .6, .72, c); bx(M, x - .2, x + .2, y - .6, y + .2, .68, .86, '#26292c'); bx(M, x - .16, x + .16, y + .3, y + .8, .7, .95, c)
        bar(M, (x, y + .4, .8), (x, y + .25, 1.12), .04, '#8d9294', 4); bar(M, (x - .4, y + .18, 1.14), (x + .4, y + .18, 1.14), .035, '#26292c', 4)
    return M


def bougainvillea(lod):
    """A white garden wall and gate with a bougainvillea poured over it."""
    M = K.Mesh(f'bougainvillea-{lod}'); R = random.Random(3); bx(M, -3.2, -.75, -.25, .15, -1, 2.0, ASP); bx(M, .75, 3.2, -.25, .15, -1, 2.0, ASP); bx(M, -1.05, 1.05, -.3, .2, 2.35, 2.75, ASP); [bx(M, *q, -.3, .2, -1, 2.35, ASP) for q in ((-1.05, -.7), (.7, 1.05))]; bx(M, -.7, .7, -.1, -.02, -.2, 2.35, BLE)
    for x, z, s in ((-2.5, 1.7, 2.2), (-1.5, 2.2, 2.6), (-.2, 2.5, 2.0), (-2.2, .9, 1.5)): mound(M, x, .05, z - .3, s, lod, R)
    bar(M, (-2.6, .35, -.3), (-2.1, .2, 1.8), .09, XY_D, 5); return M


# ---------------------------------------------------------------- Meteora
def crag(M, H, rx, ry, seed, lod, top=.6, foot=1.35, col=(VR, VR_D, VR_L), green=True, x0=0, y0=0, z0=-30):
    """A pillar of river conglomerate: bulging rings, deep vertical gutters stained dark, bushes on its ledges. Returns the top's radii."""
    R = random.Random(seed); n, m = ((34, 18), (28, 13), (20, 9))[lod]; ph = [R.uniform(0, 6.28) for _ in range(6)]; kk = [R.randint(2, 4), R.randint(5, 7), R.randint(9, 12)]
    def rad(a, t):
        g = .10 * math.sin(kk[0] * a + ph[0] + t * .8) + .07 * math.sin(kk[1] * a + ph[1] - t) - .07 * max(0, math.sin(kk[2] * a + ph[2])) ** 3
        p = foot + (1 - foot) * min(1, t * 3.2) ** .7 if t < .3 else 1 - (1 - top) * ((t - .3) / .7) ** 2.4
        return p * (1 + g) * (1 + .045 * math.sin(t * 17 + ph[3] + 2 * a))
    def pt(i, j):
        t = j / m; a = i / n * math.tau; r = rad(a, t) * (1 if j < m else .8); return (x0 + math.cos(a) * rx * r, y0 + math.sin(a) * ry * r, z0 + (H - z0) * (t if j < m else 1) - (0 if j < m else 0))
    for j in range(m):
        for i in range(n):
            a = (i + .5) / n * math.tau; s = math.sin(kk[2] * a + ph[2]); c = col[1] if s > .55 else col[2] if R.random() < .25 else col[0]
            if green and j and lod < 2 and R.random() < (.07 if j < m - 2 else .25) and s < .3: c = R.choice(('#6f7d4a', '#5f6f3f', '#7b8a54'))
            M.face([pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)], c)
    M.face([pt(i, m) for i in range(n)], '#7d8a56'); R2 = random.Random(seed + 1)
    for k in range((14, 7, 0)[lod] if green else 0):
        a, q = R2.uniform(0, 6.28), R2.uniform(.35, .75); dome(M, x0 + math.cos(a) * rx * top * q, y0 + math.sin(a) * ry * top * q, H - .5, [(1.2, 0), (2.2, 1.2), (1.5, 3), (0, 4)], R2.choice(('#53683a', '#627844', '#4a5d34')), 6)
    return rx * top * .8, ry * top * .8


def vrachos(lod): M = K.Mesh(f'vrachos-{lod}'); crag(M, 95, 24, 19, 3, lod, .5); return M
def vrachosb(lod): M = K.Mesh(f'vrachosb-{lod}'); crag(M, 62, 30, 20, 8, lod, .62); crag(M, 84, 15, 14, 9, lod, .45, x0=24, y0=-6); return M
def vrachosc(lod): M = K.Mesh(f'vrachosc-{lod}'); crag(M, 120, 17, 15, 14, lod, .42); crag(M, 70, 13, 12, 15, lod, .5, x0=-20, y0=5); return M


def block(M, x0, x1, y0, y1, z, h, lod, floors=2, wall=PET_L, roof=KER, gallery=False, seed=1):
    """A monastery range: stone walls, small arched panes, a timber gallery over the drop, a hipped tile roof."""
    bx(M, x0, x1, y0, y1, z - 5, z + h, wall); hip(M, x0, x1, y0, y1, z + h, min(x1 - x0, y1 - y0) * .26, .7, roof); R = random.Random(seed)
    for f in range(floors):
        zz = z + h * (f + .3) / floors; n = max(1, int((x1 - x0) / (3, 4, 8)[lod]))
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5) / n
            for Y, s in ((y1, 1), (y0, -1)): pane(M, x, Y, zz, .9, 1.4, R.random() < .4, s, '#e6dcc6')
        for i in range(max(1, int((y1 - y0) / (3.4, 5, 9)[lod]))):
            y = y0 + (y1 - y0) * (i + .5) / max(1, int((y1 - y0) / (3.4, 5, 9)[lod])); [bx(M, *sorted((X, X + s * .08)), y - .5, y + .5, zz, zz + 1.4, '#3a3f44') for X, s in ((x1, 1), (x0, -1))]
    if gallery:
        bx(M, x0 + .5, x1 - .5, y1, y1 + 1.7, z + h * .5, z + h * .5 + .2, XY_D); bx(M, x0 + .3, x1 - .3, y1, y1 + 2, z + h * .93, z + h * .93 + .18, roof); bx(M, x0 + .5, x1 - .5, y1 + 1.6, y1 + 1.7, z + h * .5 + .2, z + h * .5 + 1.1, XY)
        for i in range((8, 5, 3)[lod]): x = x0 + .6 + (x1 - x0 - 1.2) * i / ((8, 5, 3)[lod] - 1); bx(M, x - .09, x + .09, y1 + 1.55, y1 + 1.72, z + h * .5, z + h * .93, XY_D); bar(M, (x, y1 + 1.5, z + h * .5), (x, y1, z + h * .5 - 1.6), .09, XY_D, 4)


def katholikon(M, x, y, z, s, lod, side=True):
    """The Byzantine church: banded brick and stone, tiled arms, the tall domed drum, small domes about it."""
    n = seg(lod, 12, 8, 6); bx(M, x - 6 * s, x + 6 * s, y - 4 * s, y + 4 * s, z - 3, z + 6 * s, PET_L)
    for k in range(4 if lod < 2 else 2): zz = z + s * (1 + 1.4 * k); bx(M, x - 6.06 * s, x + 6.06 * s, y - 4.06 * s, y + 4.06 * s, zz, zz + .22 * s, KER)
    gable(M, x - 6 * s, x + 6 * s, y - 4 * s, y + 4 * s, z + 6 * s, 1.6 * s, .5, KER, PET_L, 'x'); D = [(x, y, 2.1 * s, 3.4 * s, 6.8 * s)] + ([(x - 4.2 * s, y - 2 * s, .95 * s, 1.5 * s, 6.4 * s), (x - 4.2 * s, y + 2 * s, .95 * s, 1.5 * s, 6.4 * s), (x + 4.2 * s, y, 1.2 * s, 1.9 * s, 6.4 * s)] if side else [])
    for a, b, r, h, q in D:
        cyl(M, a, b, z + q, z + q + h, r, PET_L, n); cyl(M, a, b, z + q + h, z + q + h + r * .75, r * 1.18, KER, n, .05); bx(M, a - .05, a + .05, b - .05, b + .05, z + q + h + r * .7, z + q + h + r * .7 + 1.2, '#d9b64a'); bx(M, a - .3, a + .3, b - .05, b + .05, z + q + h + r * .7 + .7, z + q + h + r * .7 + .8, '#d9b64a')
        for k in range(8 if lod < 2 else 4): t = k / (8 if lod < 2 else 4) * math.tau; bar(M, (a + math.cos(t) * r * 1.01, b + math.sin(t) * r * 1.01, z + q + h * .25), (a + math.cos(t) * r * 1.01, b + math.sin(t) * r * 1.01, z + q + h * .85), r * .12, '#33383c', 4)


def naos(lod):
    """A town's church: the domed cross on its steps, a square bell tower beside the door."""
    M = K.Mesh(f'naos-{lod}'); bx(M, -7, 7, -10, 9, -2, .4, MAR_S); Q = K.Mesh('q'); katholikon(Q, 0, 0, .4, 1.05, lod); [M.face([(-y, x, z) for x, y, z in (Q.v[i] for i in f)], c) for f, c in zip(Q.f, Q.c)]
    pane(M, 0, 6.3, .4, 1.8, 3, False, frame=MAR); bx(M, 5, 8, 5, 8, -2, 11, PET_L); [arch(M, 6.5, 8, z, 1.3, 2.4, '#33383c', lod) for z in (4.2, 7.8)]; hip(M, 5, 8, 5, 8, 11, 1.8, .4, KER); return M


def mflag(M, x, y, z): bar(M, (x, y, z), (x, y, z + 7), .06, '#e6e2d6', 4); q = [(x, y, z + 5.2), (x + 2.4, y + .2, z + 5.2), (x + 2.4, y + .2, z + 6.8), (x, y, z + 6.8)]; M.face(q, BLE); M.face(q[::-1], BLE); q = [(a, b + .02, c) for a, b, c in ((x, y, z + 5.8), (x + 2.4, y + .2, z + 5.8), (x + 2.4, y + .2, z + 6.2), (x, y, z + 6.2))]; M.face(q, '#f6f6f2'); M.face([(a, b - .04, c) for a, b, c in q][::-1], '#f6f6f2')


def megalo(lod):
    """The Great Meteoron: the broadest rock, the great church among ranges of cells, galleries over the drop."""
    M = K.Mesh(f'megalo-{lod}'); crag(M, 110, 62, 44, 31, lod, .82, 1.25); z = 110; katholikon(M, 4, 0, z, 1.25, lod); block(M, -38, -18, -16, -4, z, 10, lod, 3, gallery=True, seed=1); block(M, -34, -12, 10, 21, z, 8.5, lod, 2, '#cabb9e', gallery=True, seed=2)
    block(M, 18, 40, 4, 15, z, 9, lod, 3, '#d6c8aa', gallery=True, seed=3); block(M, 14, 34, -22, -12, z, 7.5, lod, 2, seed=4); bx(M, -40, 42, 22, 23.2, z - 5, z + 1.4, PET); mflag(M, 40, 20, z); [cyl(M, x, y, z, z + 11, 1.3, '#3c5236', 7, .1) for x, y in ((-8, -12), (-5, -15), (12, 16), (-10, 4))]; return M


def varlaam(lod):
    M = K.Mesh(f'varlaam-{lod}'); crag(M, 125, 38, 30, 47, lod, .78, 1.3); z = 125; katholikon(M, 0, -4, z, 1.0, lod); block(M, -26, -9, -14, -2, z, 9, lod, 3, gallery=True, seed=5); block(M, -20, 4, 9, 18, z, 8.5, lod, 2, '#d6c8aa', gallery=True, seed=6); block(M, 12, 25, 2, 13, z, 11, lod, 3, '#cabb9e', gallery=True, seed=7)
    bx(M, 22, 27, 13, 18, z - 8, z + 6, PET_L); hip(M, 22, 27, 13, 18, z + 6, 2, .5, KER); bar(M, (24.5, 18, z + 3), (24.5, 21, z + 3), .2, XY_D, 5); bar(M, (24.5, 21, z + 3), (24.5, 21, z - 30), .05, '#7a6a50', 3); mflag(M, -24, 12, z); return M


def rousanou(lod):
    """Roussanou: it covers the whole top of its spire, the walls running on from the rock."""
    M = K.Mesh(f'rousanou-{lod}'); crag(M, 92, 21, 16, 53, lod, .86, 1.5); z = 92; block(M, -13, 13, -8, 8, z, 12, lod, 4, '#d0c1a2', gallery=True, seed=8); cyl(M, -3, 0, z + 14, z + 19, 2.4, PET_L, seg(lod, 12, 8, 6)); cyl(M, -3, 0, z + 19, z + 21, 2.9, KER, seg(lod, 12, 8, 6), .05); mflag(M, 10, 6, z + 13); bx(M, 12, 34, -1, 1, z - 2, z - 1.2, XY_D); bx(M, 12, 34, -1.1, -.95, z - 1.2, z - .2, XY); bx(M, 12, 34, .95, 1.1, z - 1.2, z - .2, XY); crag(M, 88, 12, 11, 54, lod, .7, 1.6, x0=40, y0=0); return M


def triada(lod):
    """Holy Trinity: a slim pillar standing alone, a hundred and forty metres of it."""
    M = K.Mesh(f'triada-{lod}'); crag(M, 140, 27, 23, 61, lod, .84, 1.45); z = 140; katholikon(M, 3, 0, z, .8, lod, False); block(M, -17, -5, -9, 3, z, 8, lod, 2, gallery=True, seed=9); block(M, -8, 12, 8, 15, z, 7, lod, 2, '#d6c8aa', gallery=True, seed=10); cyl(M, 12, -6, z, z + 8, 2.2, PET_L, seg(lod, 12, 8, 6)); cyl(M, 12, -6, z + 8, z + 10, 2.7, KER, seg(lod, 12, 8, 6), .05); mflag(M, -14, 10, z); [cyl(M, x, y, z, z + 9, 1.1, '#3c5236', 7, .1) for x, y in ((-2, -12), (16, 2))]; return M


def nikolaos(lod): M = K.Mesh(f'nikolaos-{lod}'); crag(M, 78, 17, 14, 71, lod, .82, 1.5); z = 78; block(M, -10, 10, -6, 6, z, 14, lod, 4, '#cabb9e', gallery=True, seed=11); block(M, -4, 8, 5, 10, z - 4, 8, lod, 2, '#d6c8aa', seed=12); cyl(M, 0, 0, z + 16, z + 19, 1.8, PET_L, seg(lod, 10, 8, 6)); cyl(M, 0, 0, z + 19, z + 20.6, 2.2, KER, seg(lod, 10, 8, 6), .05); mflag(M, 8, 4, z + 14); return M
def stefanos(lod): M = K.Mesh(f'stefanos-{lod}'); crag(M, 120, 48, 30, 83, lod, .84, 1.3); z = 120; katholikon(M, 8, 0, z, 1.1, lod); block(M, -32, -12, -8, 4, z, 10, lod, 3, '#d6c8aa', gallery=True, seed=13); block(M, -18, 14, 12, 20, z, 8, lod, 2, gallery=True, seed=14); block(M, 22, 36, -10, 6, z, 9, lod, 3, '#cabb9e', gallery=True, seed=15); mflag(M, 32, 12, z); return M


def petra(lod):
    M = K.Mesh(f'petra-{lod}'); n = (12, 8, 6)[lod]; R = random.Random(8)
    for x, y, r in ((0, 0, 3), (4, 1, 1.7), (-3.5, 1.4, 1.4), (1.5, 3.4, 1.1)): dome(M, x, y, -1, [(r * .9, 0), (r, r * .5), (r * .85, r * 1.1), (r * .4, r * 1.5), (0, r * 1.6)], R.choice((VR, VR_L, VR_D)), n)
    return M


def dichty(lod):
    """The old way up: a net on its rope, under a winch frame."""
    M = K.Mesh(f'dichty-{lod}'); [bar(M, (x, y, 0), (x * .3, 0, 5), .12, XY, 5) for x in (-1.6, 1.6) for y in (-1, 1)]; bar(M, (-1.8, 0, 4.7), (1.8, 0, 4.7), .16, XY_D, 6); bar(M, (0, 0, 4.7), (0, 0, 2.6), .04, '#b5a070', 3); n = seg(lod, 10, 7, 5); dome(M, 0, 0, .7, [(.1, 0), (.8, .5), (.85, 1), (.4, 1.6), (0, 2)], '#a08a5c', n); return M


# ---------------------------------------------------------------- Mount Olympus
def katafygio(lod):
    M = K.Mesh(f'katafygio-{lod}'); bx(M, -9, 9, -4.5, 4.5, -2.5, 3.4, PET); bx(M, -9.1, 9.1, -4.6, 4.6, 3.4, 6, XY); gable(M, -9, 9, -4.5, 4.5, 6, 3.8, 1, '#8a3a2c', XY_D, 'x'); bx(M, 4, 5.2, -1, .2, 7, 11, PET_D)
    [pane(M, x, 4.6, 4.2, 1.1, 1.2, True, frame='#f0e8d6') for x in (-7, -4.2, -1.4, 1.4, 4.2, 7)]; [pane(M, x, 4.5, 1, 1.1, 1.3, True, frame='#f0e8d6') for x in (-6.4, -3.2, 3.2, 6.4)]; pane(M, 0, 4.5, 0, 1.3, 2.3, False, frame=XY_D); bx(M, -9, 9, 4.5, 8, -2.5, -.05, PET_D); [chairset(M, x, 6.5, lod, XY, XY) for x in (-6, -2.4, 3)]; return M


def xoklisi(lod):
    M = K.Mesh(f'xoklisi-{lod}'); bx(M, -2.6, 2.6, -4, 3.4, -1.5, 3, PET); gable(M, -2.6, 2.6, -4, 3.4, 3, 1.8, .5, '#7d7a74', PET, 'y'); cyl(M, 0, -4, -1, 2.6, 1.5, PET_D, seg(lod, 10, 7, 5)); cyl(M, 0, -4, 2.6, 3.4, 1.8, '#7d7a74', seg(lod, 10, 7, 5), .1); pane(M, 0, 3.4, 0, 1.1, 2, False, frame=XY_D); belfry(M, 0, 3.2, 1.2, 4.6, (1,), lod, PET_L); return M


def monidion(lod):
    """Saint Dionysios's monastery in its clearing: walls round a court, a gate tower, the domed church."""
    M = K.Mesh(f'monidion-{lod}'); [block(M, *q, 0, 6.5, lod, 2, PET, KER_D, seed=20 + i) for i, q in enumerate(((-22, -15, -16, 16), (15, 22, -16, 16), (-15, 15, -16, -10)))]; bx(M, -15, -3, 14, 15.2, -2, 4, PET); bx(M, 3, 15, 14, 15.2, -2, 4, PET); bx(M, -3, 3, 11, 16, -2, 9, PET_L); hip(M, -3, 3, 11, 16, 9, 2.2, .6, KER_D); arch(M, 0, 16, 0, 2.4, 3.6, XY_D, lod); katholikon(M, 0, 0, 0, .8, lod); return M


def pigi(lod): M = K.Mesh(f'pigi-{lod}'); bx(M, -2, 2, -.5, .3, -.6, 2.4, PET); gable(M, -2, 2, -.5, .3, 2.4, .9, .25, PET_D, PET, 'y' if 0 else 'x'); arch(M, 0, .3, .5, 1.4, 1.5, PET_D, lod); bx(M, -1.6, 1.6, .3, 1.3, 0, .55, PET_D); bx(M, -1.4, 1.4, .45, 1.15, .55, .57, '#8fc2cc'); bar(M, (0, .3, 1.1), (0, .62, 1.05), .05, IRON, 5); bar(M, (0, .62, 1.05), (0, .7, .56), .035, '#cfe8ee', 4); return M


def xyla(lod):
    M = K.Mesh(f'xyla-{lod}'); n = seg(lod, 8, 6, 5)
    for r in range(4):
        for k in range(7 - r): x = -2.4 + .8 * k + .4 * r; z = .35 + .66 * r; log(M, x, -2.5, 2.5, z, .38, ('#8a6a48', '#7a5a3c', '#96764f')[(k + r) % 3], n)
    return M


def agriogida(lod): return ES.herd('agriogida', lod, 6, .85, ('#8a6a48', '#9a7a56', '#6f5238'), 5, 31, '#4a3626', True, .3)


def pylon(lod):
    """The national park's gate: stone piers, a timber beam, the board."""
    M = K.Mesh(f'pylon-{lod}'); [bx(M, x - .7, x + .7, -.7, .7, -1, 5.2, PET) for x in (-6.6, 6.6)]; [bx(M, x - .9, x + .9, -.9, .9, 5.2, 5.5, PET_D) for x in (-6.6, 6.6)]; bar(M, (-7.6, 0, 5.8), (7.6, 0, 5.8), .34, XY, 7); bar(M, (-7, 0, 6.8), (7, 0, 6.8), .26, XY, 7); bx(M, -3.6, 3.6, -.12, .12, 5.6, 7.2, XY_D); bx(M, -3.4, 3.4, .12, .16, 5.8, 7, '#e9dcc0'); bx(M, -2.8, 2.8, .16, .18, 6.45, 6.7, '#4a3626'); bx(M, -2, 2, .16, .18, 6.05, 6.22, '#4a3626'); return M


def thronos(lod): M = K.Mesh(f'thronos-{lod}'); C = ('#b8b2a8', '#938d85', '#cfc9be'); crag(M, 60, 46, 20, 91, lod, .34, 1.6, C, False); crag(M, 46, 26, 15, 92, lod, .3, 1.6, C, False, -44, 2); crag(M, 40, 24, 14, 93, lod, .3, 1.6, C, False, 44, 4); return M


def prionia(lod):
    """The lodge at Prionia, where the road ends and the summit path begins."""
    M = K.Mesh(f'prionia-{lod}'); bx(M, -7, 7, -5, 3, -2, 3.2, PET); gable(M, -7, 7, -5, 3, 3.2, 3, .9, '#8a3a2c', PET, 'x'); [bx(M, x - .12, x + .12, 6.6, 6.84, -1, 2.7, XY) for x in (-6.6, -2.2, 2.2, 6.6)]; M.face([(-7.4, 2.9, 3.6), (-7.4, 7.2, 2.7), (7.4, 7.2, 2.7), (7.4, 2.9, 3.6)], '#8a3a2c'); M.face([(-7.4, 2.9, 3.5), (7.4, 2.9, 3.5), (7.4, 7.2, 2.6), (-7.4, 7.2, 2.6)], XY_D)
    [pane(M, x, 3, .9, 1.3, 1.3, True, frame='#f0e8d6') for x in (-5, -2.4, 2.4, 5)]; pane(M, 0, 3, 0, 1.2, 2.2, False, frame=XY_D); [chairset(M, x, 5, lod, '#8a3a2c', '#f0e8d6') for x in (-4.4, 0, 4.4)]; bx(M, 3.6, 4.6, -2, -1, 4, 7.4, PET_D); return M


# ---------------------------------------------------------------- Athens
def stadio(lod, A=102, r0=16.7, T=24, tread=.95, rise=.42):
    """The Panathenaic Stadium, all marble: the long horseshoe of tiers, open toward +Y, the track's floor at z = 0. Origin: the mouth's centre."""
    M = K.Mesh(f'stadio-{lod}'); L = 196; m = (24, 12, 5)[lod]; q = T / m; n = (26, 16, 9)[lod]; tw, rs = tread * q * 1.45, rise * q * 1.45
    path = [(1, 0)] + [(0, 0)]
    def prof(k): return r0 + 1.4 + k * tw, 1.1 + k * rs
    def strip(Ra, za, Rb, zb, c, w=None):
        for s in (1, -1):
            p = [(s * Ra, 0, za), (s * Ra, -L, za), (s * Rb, -L, zb), (s * Rb, 0, zb)]; M.face(p if s > 0 else p[::-1], c)
        for i in range(n):
            a, b = math.pi + math.pi * i / n, math.pi + math.pi * (i + 1) / n; P = lambda R, t, z: (math.cos(t) * R, -L + math.sin(t) * R, z)
            M.face([P(Ra, a, za), P(Ra, b, za), P(Rb, b, zb), P(Rb, a, zb)][::-1] if 0 else [P(Ra, b, za), P(Ra, a, za), P(Rb, a, zb), P(Rb, b, zb)], c)
    strip(0.01, .02, r0 - 3.2, .02, '#4a4d52'); strip(r0 - 3.2, .03, r0, .03, '#d9c8a8'); strip(r0, 0, r0, 1.1, MAR_S); strip(r0, 1.1, r0 + 1.4, 1.1, MAR)
    for k in range(m):
        (Ra, za), (Rb, zb) = prof(k), prof(k + 1); strip(Ra, za, Ra, zb, MAR_D if k % 2 else MAR_S); strip(Ra, zb, Rb, zb, MAR if (k * q) % 12 > 1 else MAR_S)
    Re, ze = prof(m); strip(Re, ze, Re, ze + 1.2, MAR_S); strip(Re, ze + 1.2, Re + 3, ze + 1.2, MAR); strip(Re + 3, ze + 1.2, Re + 3, -8, '#7d8a56')
    for s in (1, -1):                                             # the wings' ends and the stairs between the wedges
        e = [(s * r0, 0, -3), (s * (Re + 3), 0, -3), (s * (Re + 3), 0, ze + 1.2), (s * Re, 0, ze + 1.2), (s * r0, 0, 1.1)]; M.face(e[::-1] if s > 0 else e, MAR_S)
        if lod < 2:
            for j in range(1, 8):
                y = -L * j / 8; p = [(s * (r0 + 1.5), y - .5, 1.5), (s * (r0 + 1.5), y + .5, 1.5), (s * Re, y + .5, ze + .35), (s * Re, y - .5, ze + .35)]; M.face(p[::-1] if s < 0 else p, MAR_D)
        bx(M, *sorted((s * 19, s * 23)), 1, 5, -2, 5.2, MAR); bx(M, *sorted((s * 18.6, s * 23.4)), .6, 5.4, 5.2, 5.7, MAR_S); [bx(M, s * 21 + d - .25, s * 21 + d + .25, 2.7, 3.3, 5.7, 8.4, MAR_S) for d in (-1, 1)]
    R = random.Random(6)
    for j in range((1500, 420, 60)[lod]):                           # the crowd on the tiers
        k = R.randrange(m); Ra, _ = prof(k); z = prof(k + 1)[1]; u = R.random(); w = (1, 1.7, 3)[lod]; c = R.choice(('#c8382c', BLE, '#f0ead8', '#e2a032', '#3f8a4a', '#7fb0de', '#d8467e', '#f6f6f2'))
        if u < .78: s = R.choice((1, -1)); x, y = s * (Ra + tw * .5), -R.uniform(4, L)
        else: a = math.pi + R.random() * math.pi; x, y = math.cos(a) * (Ra + tw * .5), -L + math.sin(a) * (Ra + tw * .5)
        bx(M, x - .25 * w, x + .25 * w, y - .25 * w, y + .25 * w, z, z + .75, c, skip=('b',)); bx(M, x - .14 * w, x + .14 * w, y - .14 * w, y + .14 * w, z + .75, z + 1.02, '#d9a883')
    return M


def temple(M, x0, x1, y0, y1, z, h, nx, ny, lod, roof=None, ruin=0, col=MAR):
    """A Doric temple: steps, colonnade, entablature, gables; ruin: the share of the long sides' middle that has fallen."""
    for k in range(3): bx(M, x0 - 1.5 + .5 * k, x1 + 1.5 - .5 * k, y0 - 1.5 + .5 * k, y1 + 1.5 - .5 * k, z + .5 * k - (2 if k == 0 else 0), z + .5 * k + .5, MAR_S)
    z += 1.5; r = h * .085; n = seg(lod, 10, 7, 5); P = [(x0 + (x1 - x0) * i / (nx - 1), y, i / (nx - 1)) for i in range(nx) for y in (y0, y1)] + [(x, y0 + (y1 - y0) * j / (ny - 1), j / (ny - 1)) for j in range(1, ny - 1) for x in (x0, x1)]
    L = x1 - x0 > y1 - y0
    for x, y, t in P[::(1, 1, 2)[lod]]:
        long = (y in (y0, y1)) == L
        if ruin and long and .5 - ruin / 2 < t < .5 + ruin / 2 and (y == y1 if L else x == x1): cyl(M, x, y, z, z + h * .3, r, col, n, r * .95); continue
        cyl(M, x, y, z, z + h * .92, r, col, n, r * .78); cyl(M, x, y, z + h * .92, z + h * .97, r * .78, col, n, r * 1.25); bx(M, x - r * 1.3, x + r * 1.3, y - r * 1.3, y + r * 1.3, z + h * .97, z + h, MAR_S)
    e = h * .27; w = r * 1.35
    for a, b, c, d, lg in ((x0 - w, x1 + w, y0 - w, y0 + w, 0), (x0 - w, x1 + w, y1 - w, y1 + w, 1), (x0 - w, x0 + w, y0 - w, y1 + w, 2), (x1 - w, x1 + w, y0 - w, y1 + w, 3)):
        if ruin and ((lg == 1 and L) or (lg == 3 and not L)):
            if L: m = (a + b) / 2; q = (b - a) * ruin / 2; bx(M, a, m - q, c, d, z + h, z + h + e, MAR); bx(M, m + q, b, c, d, z + h, z + h + e, MAR)
            else: m = (c + d) / 2; q = (d - c) * ruin / 2; bx(M, a, b, c, m - q, z + h, z + h + e, MAR); bx(M, a, b, m + q, d, z + h, z + h + e, MAR)
        else: bx(M, a, b, c, d, z + h, z + h + e, MAR)
    zz = z + h + e; s = (y1 - y0 if L else x1 - x0) / 2 + w; g = s * .26
    for E in ((x0 - w, x0 + w, 1), (x1 - w, x1 + w, 1)) if L else ((y0 - w, y0 + w, 0), (y1 - w, y1 + w, 0)):
        a, b, ax = E; m = (y0 + y1) / 2 if L else (x0 + x1) / 2; T = [(-s, 0), (s, 0), (0, g)] if not ruin else [(-s, 0), (s, 0), (s * .45, g * .55), (0, g), (-s * .5, g * .5)]
        f = (lambda q, c: (c, m + q[0], zz + q[1])) if ax else (lambda q, c: (m - q[0], c, zz + q[1])); M.face([f(q, b) for q in T], MAR_S); M.face([f(q, a) for q in T][::-1], MAR_S)
        for i in range(len(T)): q, p = T[i], T[(i + 1) % len(T)]; M.face([f(q, b), f(q, a), f(p, a), f(p, b)], MAR)
    if not ruin: gable(M, x0 - w, x1 + w, y0 - w, y1 + w, zz, g, .2, roof or KER, None, 'x' if L else 'y')
    bx(M, x0 + (x1 - x0) * .2, x1 - (x1 - x0) * .2, y0 + (y1 - y0) * .22, y1 - (y1 - y0) * .22, z, z + h * (.62 if ruin else 1), MAR_D)


def akropoli(lod):
    """The Acropolis on its rock: walls, the Parthenon, the Erechtheion, the Propylaia; lamps at the walls' foot. Long axis X, +X east."""
    M = K.Mesh(f'akropoli-{lod}'); n = (40, 24, 12)[lod]; R = random.Random(12); E = lambda i, kx, ky: (math.cos(i / n * math.tau) * kx * (1 + .07 * math.sin(i * 1.7) + .05 * math.cos(i * .9)), math.sin(i / n * math.tau) * ky * (1 + .07 * math.sin(i * 1.7) + .05 * math.cos(i * .9)))
    for (a, b, z0), (c, d, z1), cols in (((175, 105, -45), (150, 84, -8), ('#8f9a62', '#7f8c55', '#a09a78')), ((150, 84, -8), (138, 72, 14), ('#b3a488', '#9c8e74', '#c4b698')), ((138, 72, 14), (136, 70, 26), (MAR_D, '#b8a98a', '#cbbd9e'))):
        for i in range(n): p, q, u, v = E(i, a, b), E(i + 1, a, b), E(i + 1, c, d), E(i, c, d); M.face([(*p, z0), (*q, z0), (*u, z1), (*v, z1)], R.choice(cols))
    M.face([(*E(i, 136, 70), 25) for i in range(n)], '#c9bc9e')
    temple(M, -5, 64.5, -44, -13.1, 25, 10.4, 17, 8, lod, ruin=.34); temple(M, -2, 20, 26, 37, 25, 6.6, 6, 4, lod); bx(M, 2, 9, 18, 24, 25, 31, MAR); [cyl(M, x, 18, 25.8, 29, .45, MAR_S, 6) for x in (2.6, 4.5, 6.5, 8.4)]
    temple(M, -118, -98, -14, 10, 24, 8.6, 6, 5, lod); temple(M, -116, -108, -34, -28, 27, 4, 4, 2, lod)
    for k in range((22, 14, 6)[lod]): a = k / (22, 14, 6)[lod] * math.tau; x, y = math.cos(a) * 139, math.sin(a) * 73; glow(x - 1.2, x + 1.2, y - 1.2, y + 1.2, 14, 15.4, FOS)
    return M


def tymvos(lod):
    """The tomb of the Athenians: a grass mound nine metres high, a stone of the warrior by its path."""
    M = K.Mesh(f'tymvos-{lod}'); n = (32, 20, 12)[lod]; dome(M, 0, 0, -.5, [(25, 0), (20, 3.4), (13, 6.6), (6, 9), (0, 9.8)], '#93a05c', n); ring(M, 26.5, 27.1, 0, .5, n, MAR_S); bx(M, -1, 1, 29, 29.5, 0, .5, MAR_D); bx(M, -.6, .6, 29.1, 29.4, .5, 3.1, MAR); bx(M, -.28, .28, 29.4, 29.46, .8, 2.6, MAR_D); [cyl(M, x, y, 0, 8, 1.1, '#3c5236', seg(lod, 8, 6, 5), .1) for x, y in ((-30, 14), (-33, 4), (31, 10), (33, 0), (24, 24), (-23, 25))]; return M


def floga(lod): M = K.Mesh(f'floga-{lod}'); n = seg(lod, 14, 9, 6); [cyl(M, 0, 0, .4 * k, .4 * k + .4, 4 - .8 * k, (MAR, MAR_S, MAR)[k], n) for k in range(3)]; cyl(M, 0, 0, 1.2, 3.6, .55, MAR, n, .4); cyl(M, 0, 0, 3.6, 4.2, .4, '#b98a3a', n, 1.1); (dome(G, 0, 0, 4.1, [(.7, 0), (.85, .6), (.45, 1.5), (0, 2.4)], '#ff9a3c', n) if G is not None else None); return M


def afetiria(lod):
    """The start at Marathon: a small marble stand, a row of columns, two flags' masts."""
    M = K.Mesh(f'afetiria-{lod}'); [bx(M, -14, 14, -6 + 1.1 * k, 1.6, .5 * k, .5 * k + .5, (MAR, MAR_S)[k % 2]) if 0 else bx(M, -14, 14, -6, 1.6 - 1.1 * k, .5 * k, .5 * k + .5, (MAR, MAR_S)[k % 2]) for k in range(6)]
    for x in range(-12, 13, 4): cyl(M, x, -7, 0, 6.2, .42, MAR, seg(lod, 10, 7, 5), .34); bx(M, x - .6, x + .6, -7.6, -6.4, 6.2, 6.5, MAR_S)
    bx(M, -13, 13, -7.5, -6.5, 6.5, 7.4, MAR); R = random.Random(4)
    for j in range((46, 24, 8)[lod]): k = R.randrange(1, 6); x = R.uniform(-13, 13); y = 1.6 - 1.1 * (k - 1) - .6; bx(M, x - .24, x + .24, y - .22, y + .22, .5 * k, .5 * k + .75, R.choice((BLE, '#c8382c', '#f0ead8', '#e2a032', '#3f8a4a'))); bx(M, x - .13, x + .13, y - .13, y + .13, .5 * k + .75, .5 * k + 1, '#d9a883')
    return M


def lykavittos(lod): M = K.Mesh(f'lykavittos-{lod}'); C = ('#b8ab8e', '#9c9076', '#cabd9f'); crag(M, 26, 70, 48, 95, lod, .5, 1.7, C, True); z = 26; bx(M, -16, 16, -12, 12, z - 4, z + .6, MAR_S); bx(M, -4, 4, -7, 7, z, z + 6, ASP); bdome(M, 0, -2, z + 6, 2.6, lod, '#c9c2b0'); belfry(M, 0, 7, 3, z + 6, (2, 1), lod); [glow(x - .5, x + .5, 12, 12.4, z - 2, z - 1, FOS) for x in (-12, -4, 4, 12)]; return M


def megaro(lod):
    """A neoclassical mansion: ochre walls, a marble portico, palmettes along the eaves."""
    M = K.Mesh(f'megaro-{lod}'); bx(M, -13, 13, -8, 5, -1, 11, '#e6c98c'); bx(M, -13.3, 13.3, -8.3, 5.3, 10.6, 11.4, MAR); bx(M, -13.2, 13.2, -8.2, 5.2, 5.2, 5.5, MAR)
    for z, h in ((1.2, 2.6), (6.5, 2.9)): [pane(M, x, 5, z, 1.3, h, (x + z) % 3 < 1.8, frame=MAR, d=.14) for x in (-11, -8, -5, 5, 8, 11)]
    [cyl(M, x, 7.6, .6, 9.6, .5, MAR, seg(lod, 10, 7, 5), .42) for x in (-3.4, -1.15, 1.15, 3.4)]; bx(M, -4.4, 4.4, 5, 8.4, -1, .6, MAR_S); bx(M, -4.4, 4.4, 5, 8.4, 9.6, 10.6, MAR); gable(M, -4.4, 4.4, 5, 8.4, 10.6, 1.8, .2, KER, MAR, 'y'); pane(M, 0, 5, .6, 2, 4, True, frame=MAR, d=.12)
    if lod < 2: [bx(M, x - .16, x + .16, 5, 5.3, 11.4, 12.1, KER) for x in range(-12, 13, 2)]
    return M


def evzonos(lod):
    M = K.Mesh(f'evzonos-{lod}'); n = seg(lod, 10, 7, 5); bx(M, -.75, .75, -.8, -.7, 0, 2.5, BLE); [bx(M, *sorted((s * .68, s * .75)), -.8, .4, 0, 2.5, ('#f6f6f2', BLE)[0]) for s in (1, -1)]; gable(M, -.75, .75, -.8, .4, 2.5, .6, .12, BLE, '#f6f6f2', 'y')
    x, y = 1.5, .3; [cyl(M, x + d, y, 0, .78, .085, '#f6f6f2', n) for d in (-.12, .12)]; cyl(M, x, y, .72, 1.12, .42, '#f6f6f2', n, .2); cyl(M, x, y, 1.1, 1.62, .2, '#23304a', n, .17); cyl(M, x, y, 1.62, 1.88, .11, '#d9a883', n); cyl(M, x, y, 1.84, 2.0, .13, '#a52a2a', n, .1); bar(M, (x + .3, y + .1, .9), (x + .3, y + .05, 2.1), .03, XY_D, 4); [cyl(M, x + d, y + .16, 0, .12, .08, '#a52a2a', 5) for d in (-.12, .12)]; return M


def taxi(lod): M = ES.coche(lod, '#f0c21e'); M.name = f'taxi-{lod}'; bx(M, -.25, .25, -.15, .15, 1.48, 1.64, '#f6f2e0'); return M
def leoforeio(lod): M = NP.basu(lod, '#f2d23c', '#5a3f8a'); M.name = f'leoforeio-{lod}'; return M


def metro(lod): M = K.Mesh(f'metro-{lod}'); [bx(M, *q, MAR_S) for q in ((-1.6, -1.4, -2.6, 2.6, 0, 1.1), (1.4, 1.6, -2.6, 2.6, 0, 1.1), (-1.6, 1.6, -2.6, -2.4, 0, 1.1))]; bx(M, -1.4, 1.4, -2.4, 2.6, .01, .03, '#2c3236'); bar(M, (1.9, 2.6, 0), (1.9, 2.6, 3.4), .06, IRON, 5); bx(M, 1.35, 2.45, 2.53, 2.67, 2.6, 3.5, '#3f8a4a'); glow(1.5, 2.3, 2.67, 2.7, 2.75, 3.35, '#f6f6f2'); return M
def fanari(lod): M = K.Mesh(f'fanari-{lod}'); n = seg(lod, 8, 6, 4); cyl(M, 0, 0, 0, .8, .2, '#2f3a34', n, .12); cyl(M, 0, 0, .8, 4.6, .08, '#2f3a34', n, .06); [bar(M, (0, 0, 4.2), (x, 0, 4.4), .04, '#2f3a34', 4) for x in (-.65, .65)]; [(dome(G, x, 0, 4.4, [(.08, 0), (.24, .2), (.2, .44), (0, .56)], '#ffe2ae', n) if G is not None else None) for x in (-.65, 0, .65)]; return M
def stili(lod):
    M = K.Mesh(f'stili-{lod}'); n = seg(lod, 12, 8, 6); bx(M, -4, 4, -1.4, 1.4, -.5, .5, MAR_S); cyl(M, -2.4, 0, .5, 6.4, .62, MAR, n, .5); bx(M, -3.2, -1.6, -.8, .8, 6.4, 6.9, MAR_S); cyl(M, .4, 0, .5, 3.1, .62, MAR, n, .57); cyl(M, 2.8, .2, .5, 1.3, .62, MAR_S, n); log(M, 4.8, -.6, 2.4, .5, .6, MAR, n, MAR_S); return M


ALL = [naos, proskynitari, taverna, simaia, pithoi, amaxi, amaxib, agrotiko, elies]
KITS = {'thira': [f for f in ALL if f not in (naos, elies)] + [ekklisia, ekklisiab, kampana, mylos, geitonia, geitoniab, kaldera, oia, toichos, ampeli, pezoula, kanava, kantina, limani, gourounes, plio, kaiki, gaidouri, bougainvillea],
        'meteora': ALL + [vrachos, vrachosb, vrachosc, megalo, varlaam, rousanou, triada, nikolaos, stefanos, petra, dichty, xoklisi],
        'olympos': ALL + [katafygio, xoklisi, monidion, pigi, xyla, agriogida, pylon, thronos, prionia, petra],
        'athina': ALL + [periptero, ekklisiab, stadio, akropoli, tymvos, floga, afetiria, lykavittos, megaro, evzonos, taxi, leoforeio, metro, fanari, stili]}


def whitewashed(trim):
    """[polish] Fresh limewash: the surface pass streaks plaster with soot and rain, which is right for a northern town and wrong for walls painted every spring."""
    def f(name, P, N, C, bvh=None):
        C2, TR, b = trim(name, P, N, C, bvh); return C2, TR and [(c, int(st * .16)) if c == 3 else (c, st) for c, st in TR], b
    return f


def main():
    global G
    trim0 = K.trim_pass
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        K.trim_pass = whitewashed(trim0) if kit == 'thira' else trim0
        assets = {}
        for f in fns:
            lods = []
            for l in range(3):
                G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = G
            assets[f'gr_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'gr_{f.__name__}-glow'] = ([g.obj()],)
        G = None
        K.export_lods(f'models/ellada/{kit}.json', assets, scale=50, note=f'The Greece row ({kit}) — tools/blender/ellada/ellada.py')


if __name__ == '__main__': main()

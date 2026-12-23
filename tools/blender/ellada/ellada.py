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
  Meteora      gr_rocka (a broad dome), gr_rockb (a tower), gr_rockc (two towers), gr_rockd (the spindle), gr_rocke (a wall of four heads), gr_rockf, gr_rockg (rock at the
               roadside), gr_mandilas (the cave of the kerchiefs, hermits' ladders), gr_skalia (the steps and gate of a monastery), gr_megalo (the Great Meteoron on its rock),
               gr_varlaam, gr_rousanou, gr_triada, gr_nikolaos, gr_stefanos (monasteries on theirs), gr_dichty (the old net and winch), gr_magazia (souvenir shops), gr_xenodochio
               (a hotel), gr_spititown (a town house), gr_plateia (clock tower and fountain), gr_pagkoi (souvenir stalls), gr_poulman (the coach)
  Olympus      gr_katafygio (the refuge at Stavros), gr_xoklisi (a stone chapel), gr_monidion (Saint Dionysios's monastery, half a ruin), gr_pigi (a spring),
               gr_xyla (stacked logs), gr_agriogida (wild goats), gr_pylon (the park gate), gr_koryfes (the crest: Mytikas and the Throne of Zeus), gr_prionia (the log house
               at the road's end), gr_archontiko, gr_archontikob (Litochoro's stone and timber houses), gr_asvesti, gr_asvestib (limestone banks),
               gr_lithoi (boulders), gr_ypostego (a picnic shelter), gr_rema (a torrent), gr_xerolithia (14 m of old terrace wall), gr_sparta (broom in flower), gr_mantri (a sheepfold), gr_kormoi (fallen trunks), gr_moularia (mules)
  Athens       gr_stadio (the Panathenaic Stadium), gr_akropoli (the Parthenon and its temples on their rock), gr_tymvos (the Marathon tomb), gr_floga
               (the flame), gr_afetiria (the start's marble stand), gr_lykavittos (the hilltop chapel), gr_megaro (a marble mansion), gr_evzonos
               (a guard and his box), gr_taxi, gr_leoforeio (a trolleybus), gr_metro, gr_fanari (a street lamp), gr_stili (a ruined column)

    python3 tools/blender/ellada/ellada.py [kit]        (a Python with the Blender module: pip install bpy)
"""
import json, math, os, random, sys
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
    """An island ferry moored stern to the quay, 92 m: its stern at the origin, the ramp down on the quay (+Y), the bow out to sea (-Y). A white ship on a blue hull with a raked,
    flared bow, decks stepping back behind the bridge, a raked funnel, boats in their davits, rails, small round-cornered windows."""
    M = K.Mesh(f'plio-{lod}'); L, W = 92, 8.6; WH, WH_S, DK, GL, RAIL = '#f6f4ee', '#e3e2dc', '#7f9a96', '#3a4854', '#dfe3e2'; n = (14, 9, 5)[lod]
    def half(t, up): k = .60 if up else .50; return W * (1 if t < k else max(.02, 1 - ((t - k) / (1 - k)) ** (2.3 if up else 1.7)))   # (fine at the water, flared above it)
    yy = lambda t, z: -L * t * (1 + .006 * max(0, z) * (t > .7) * (t - .7) / .3 * 1.6); top = lambda t: 8.6 + 3.4 * max(0, t - .68) / .32
    cuts = lambda t: ((-2.5, 0), (.9, .25), (1.25, .3), (4.6, .65), (5.0, .7), (top(t), 1)); cols = ('#8f3a2e', WH, BLE_D, WH, BLE)   # (antifouling, boot-top, hull, a white line, hull)
    X = [(t, [(half(t, False) * (1 - f) + half(t, True) * f, yy(t, z), z) for z, f in cuts(t)]) for t in [i / n if i < n else 1 for i in range(n + 1)]]
    for (t0, P), (t1, Q) in zip(X, X[1:]):
        for (a, b, c, d, col) in zip(P, P[1:], Q[1:], Q, cols):
            for sg in (1, -1): q = [(sg * v[0], v[1], v[2]) for v in (a, d, c, b)]; M.face(q if sg > 0 else q[::-1], col)
        u, v = P[-1], Q[-1]; M.face([(-u[0], u[1], u[2] - .9), (-v[0], v[1], v[2] - .9), (v[0], v[1], v[2] - .9), (u[0], u[1], u[2] - .9)][::-1], DK)
    # the stern: two towers, the open car deck between them, the ramp
    for sg in (1, -1): bx(M, *sorted((sg * 5.4, sg * 8.6)), -.2, .5, -2.5, 8.6, BLE); bx(M, *sorted((sg * 5.4, sg * 8.62)), -.2, .54, 4.6, 5.0, WH); bx(M, *sorted((sg * 5.2, sg * 5.5)), .5, 8.2, 3.1, 3.5, '#c9a23a')
    bx(M, -5.4, 5.4, -.2, .4, -2.5, 3.2, BLE_D); bx(M, -5.4, 5.4, -9, -8.6, 3.2, 8.2, '#39444c'); M.face([(-5.4, -8.6, 3.22), (5.4, -8.6, 3.22), (5.4, .4, 3.22), (-5.4, .4, 3.22)], '#5d666b'); bx(M, -5.4, 5.4, -8.6, .3, 7.8, 8.6, WH); M.face([(-5.2, .3, 3.3), (5.2, .3, 3.3), (4.8, 9.2, 3.34), (-4.8, 9.2, 3.34)][::-1], '#6d757a')
    M.face([(-5.2, .3, 3.3), (5.2, .3, 3.3), (4.8, 9.2, 3.34), (-4.8, 9.2, 3.34)], '#6d757a')
    if lod < 2: [M.face([(x - .12, .6, 3.36), (x + .12, .6, 3.36), (x + .12, 8.8, 3.4), (x - .12, 8.8, 3.4)], '#e8c53c') for x in (-2.2, 2.2)]; [bx(M, -4.6 + 1.2 * k, -4 + 1.2 * k, 8.8, 9.2, 3.3, 3.42, ('#e8c53c', '#33383c')[k % 2]) for k in range(8)]
    # the decks, each shorter than the one under it, their fronts raked
    D = ((8.6, 2.7, -3, -61, 8.3), (11.4, 2.6, -8, -58, 7.8), (14.1, 2.5, -15, -55, 7.2), (16.7, 2.5, -44, -54, 6.6))
    for k, (z, h, y0, y1, w) in enumerate(D):
        rk = 1.6; c = (y0, y1); P = [(-w, y0, z), (w, y0, z), (w, y1, z), (w * .82, y1 - rk * 1.8, z), (-w * .82, y1 - rk * 1.8, z), (-w, y1, z)]; T = [(x, y + (rk if i in (3, 4) else .7 if i in (2, 5) else 0), z + h) for i, (x, y, _) in enumerate(P)]
        for i in range(6): j = (i + 1) % 6; M.face([P[j], P[i], T[i], T[j]], WH if i != 3 else WH_S)
        M.face(T[::-1], WH_S); bx(M, -w - .35, w + .35, y1 + .6, y0 + (2.2 if k else .2), z + h, z + h + .16, WH)
        s0 = (2.3, 3.9, 8)[lod]
        for j in range(int((y0 - y1 - 3) / s0)):   # (small windows, a lit one now and then)
            y = y0 - 1.8 - j * s0
            for sg in (1, -1):
                a, b = sorted((sg * w, sg * (w + .05))); (glow(a, b, y - .5, y + .5, z + 1.0, z + 1.85, FOS) if (j * 5 + k * 3 + sg) % 11 == 0 else bx(M, a, b, y - .5, y + .5, z + 1.0, z + 1.85, GL) if lod < 2 or k < 2 else None)
        if lod < 2:   # the rail along the deck above
            e = w + .3
            for sg in (1, -1): [bx(M, *sorted((sg * e, sg * (e - .07))), y1 + 1, y0 + (2 if k else 0), z + h + q, z + h + q + .07, RAIL) for q in (.6, 1.05)]; [bx(M, *sorted((sg * e, sg * (e - .07))), y1 + 1 + u, y1 + 1.08 + u, z + h + .1, z + h + 1.1, RAIL) for u in range(0, int(y0 - y1 - 1), (3, 6)[lod])]
    z = 16.7; yb = -54   # the bridge: a dark band of glass round its front, wings out to the ship's sides
    M.face([(-5.5, yb - 2.5, z + 1.1), (5.5, yb - 2.5, z + 1.1), (5.5, yb - 1.95, z + 2.0), (-5.5, yb - 1.95, z + 2.0)][::-1], GL); M.face([(-5.5, yb - 2.5, z + 1.1), (5.5, yb - 2.5, z + 1.1), (5.5, yb - 1.95, z + 2.0), (-5.5, yb - 1.95, z + 2.0)], GL); bx(M, -9.4, 9.4, yb - .2, yb + 2.4, z - .1, z + 1.1, WH); bx(M, -9.4, 9.4, yb - .2, yb + 2.4, z + 2.1, z + 2.3, WH)
    # the funnel, leaning aft, its band and black top; the mast; boats in their davits; winches and anchor on the bow
    def fun(z0, z1, col): f = lambda z, e: [(-2.3 + e, -24 + (z - 14) * .22), (2.3 - e, -24 + (z - 14) * .22), (2.3 - e, -31.5 + (z - 14) * .34), (-2.3 + e, -31.5 + (z - 14) * .34)]; a, b = f(z0, 0), f(z1, 0); [M.face([(*a[(i + 1) % 4], z0), (*a[i], z0), (*b[i], z1), (*b[(i + 1) % 4], z1)], col) for i in range(4)]; M.face([(*q, z1) for q in b][::-1], '#2b3034')
    fun(16.4, 19.6, BLE); fun(19.6, 21.4, '#f0c23c'); fun(21.4, 23.2, BLE); fun(23.2, 24.1, '#2b3034')
    bar(M, (0, -49, 19), (0, -47.6, 27), .2, WH, 5); bx(M, -2, 2, -48.4, -48.1, 23.4, 23.6, WH); bx(M, -1.2, 1.2, -48.6, -48, 25.2, 25.5, WH_S); bar(M, (0, -86, 10.5), (0, -86.5, 15), .12, WH, 4)
    for sg in (1, -1):
        for y in (-36, -44)[:(2, 2, 1)[lod]]: cyl(M, sg * 8.3, y, 14.6, 15.4, .8, '#e0702c', (7, 5, 4)[lod], 1.1); bx(M, *sorted((sg * 7.3, sg * 9.3)), y - 3, y + 3, 14.9, 15.7, '#e0702c'); bx(M, *sorted((sg * 7.5, sg * 9.1)), y - 2.6, y + 2.6, 15.7, 16.2, WH); (bar(M, (sg * 7.2, y - 2.6, 14.2), (sg * 8.6, y - 2.6, 17.4), .09, WH_S, 4), bar(M, (sg * 7.2, y + 2.6, 14.2), (sg * 8.6, y + 2.6, 17.4), .09, WH_S, 4)) if lod < 2 else None
        bx(M, *sorted((sg * 5.2, sg * 5.5)), -80.4, -79.2, 6.2, 7.5, '#2b3034') if lod < 2 else None
    for x in (-2, 2): cyl(M, x, -72, 8.3, 9.4, .6, '#8f9aa0', (7, 5, 4)[lod])
    S = simaia(min(2, lod + 1)); [M.face([(-S.v[i][1], -3.4 + S.v[i][0] * .6, 11.4 + S.v[i][2] * .55) for i in f], c) for f, c in zip(S.f, S.c)]
    return M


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


def apron(M, lod, R):
    """The quay's floor: bays of concrete poured at different times, patched, stained by oil and salt; the waiting lanes' lines, a zebra to the ticket office, drains. Its edge keeps 5.6 m from the road's middle."""
    E = ((-64, 8.2), (-59, 8.5), (-49, 10.2), (-40, 12.2), (-30, 13.9), (-20, 15.6), (-10, 17.3), (0, 17.8), (20, 17.1), (40, 16.4), (62, 15.5)); C = ('#c2ad8c', '#b7a281', '#cbb898', '#ab9777', '#bea986', '#b39e7d')
    edge = lambda x: next((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(E, E[1:]) if x <= b[0]), E[-1][1]); z = lambda x: min(0, .0045 * x); s = (4.5, 9, 18)[lod]; n = round(126 / s)
    quad = lambda x0, x1, y0, y1, h, c: M.face([(x0, y0, z(x0) + h), (x1, y0, z(x1) + h), (x1, y1, z(x1) + h), (x0, y1, z(x0) + h)], c)
    for i in range(n):
        x0, x1 = -64 + 126 * i / n, -64 + 126 * (i + 1) / n; e0, e1 = edge(x0), edge(x1); y = -18
        while y < min(e0, e1):
            t = y + s; hit = t >= min(e0, e1) - .6; M.face([(x0, y, z(x0)), (x1, y, z(x1)), (x1, e1 if hit else t, z(x1)), (x0, e0 if hit else t, z(x0))], R.choice(C)); y = 99 if hit else t
        M.face([(x1, e1, z(x1)), (x0, e0, z(x0)), (x0, e0, -5), (x1, e1, -5)][::-1], '#9a8a70'); M.face([(x1, e1, z(x1)), (x0, e0, z(x0)), (x0, e0, -5), (x1, e1, -5)], '#9a8a70')
    for a, b, c, d in (((-64, -18), (62, -18), 0, 0), ((-64, 8.2), (-64, -18), 0, 0), ((62, -18), (62, 15.5), 0, 0)): M.face([(*a, z(a[0])), (*b, z(b[0])), (*b, -5), (*a, -5)], '#9a8a70')
    if lod == 2: return
    for k in range((26, 12)[lod]):   # oil, tyre marks, a patch of newer concrete
        x, w = R.uniform(-58, 52), R.uniform(.5, 2.6); yy = R.uniform(-6, edge(x) - 3); m = 7; P = [(x + math.cos(j / m * math.tau) * w * R.uniform(.6, 1.1), yy + math.sin(j / m * math.tau) * w * .7 * R.uniform(.6, 1.1)) for j in range(m)]; M.face([(u, v, z(u) + .02) for u, v in P], R.choice(('#8f7c60', '#9b876a', '#d2c1a2', '#a08c6e')))
    for j in range(4): quad(8, 50, 6.6 + 2.9 * j, 6.75 + 2.9 * j, .03, '#ece6d4') if 6.7 + 2.9 * j < 16 else None
    for j in range(8): quad(-8 + 1.0 * j, -7.5 + 1.0 * j, 5, 9.5, .03, '#ece6d4')
    for j in range(11): quad(-55 + 5 * j, -52.4 + 5 * j, edge(-54 + 5 * j) - 1.5, edge(-54 + 5 * j) - 1.3, .03, '#e0b93a')
    for x in (-34, -6, 26): quad(x, x + 3.4, 1.2, 1.6, .03, '#4d4a46')


def limani(lod):
    """Athinios: the quay's concrete apron (x -64..62 along the road, its edge following the road's curve), poured bay by bay and worn, its lanes for the boat, the ticket office and the cafe under the awnings, a
    coach, two lorries waiting for the boat, bollards, a lamp mast, nets and crates."""
    M = K.Mesh(f'limani-{lod}'); R = random.Random(8); apron(M, lod, R); bx(M, -28, 55, -18, -17.2, 0, .5, '#8f867a')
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


def block(M, x0, x1, y0, y1, z, h, lod, floors=2, wall='#e9ddc2', roof='#ac4526', gallery=False, seed=1):
    """A monastery range: stone walls, small arched panes, a timber gallery over the drop, a hipped tile roof."""
    bx(M, x0, x1, y0, y1, z - 5, z + h, wall); hip(M, x0, x1, y0, y1, z + h, min(x1 - x0, y1 - y0) * (.62 if FINE > 1 or lod == 2 else .42), 1.2, roof); R = random.Random(seed)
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


def dichty(lod):
    """The old way up: a net on its rope, under a winch frame."""
    M = K.Mesh(f'dichty-{lod}'); [bar(M, (x, y, 0), (x * .3, 0, 5), .12, XY, 5) for x in (-1.6, 1.6) for y in (-1, 1)]; bar(M, (-1.8, 0, 4.7), (1.8, 0, 4.7), .16, XY_D, 6); bar(M, (0, 0, 4.7), (0, 0, 2.6), .04, '#b5a070', 3); n = seg(lod, 10, 7, 5); dome(M, 0, 0, .7, [(.1, 0), (.8, .5), (.85, 1), (.4, 1.6), (0, 2)], '#a08a5c', n); return M


# ---------------------------------------------------------------- Mount Olympus
def xoklisi(lod):
    M = K.Mesh(f'xoklisi-{lod}'); bx(M, -2.6, 2.6, -4, 3.4, -1.5, 3, PET); gable(M, -2.6, 2.6, -4, 3.4, 3, 1.8, .5, '#7d7a74', PET, 'y'); cyl(M, 0, -4, -1, 2.6, 1.5, PET_D, seg(lod, 10, 7, 5)); cyl(M, 0, -4, 2.6, 3.4, 1.8, '#7d7a74', seg(lod, 10, 7, 5), .1); pane(M, 0, 3.4, 0, 1.1, 2, False, frame=XY_D); belfry(M, 0, 3.2, 1.2, 4.6, (1,), lod, PET_L); return M


def xyla(lod):
    M = K.Mesh(f'xyla-{lod}'); n = seg(lod, 8, 6, 5)
    for r in range(4):
        for k in range(7 - r): x = -2.4 + .8 * k + .4 * r; z = .35 + .66 * r; log(M, x, -2.5, 2.5, z, .38, ('#8a6a48', '#7a5a3c', '#96764f')[(k + r) % 3], n)
    return M


def agriogida(lod): return ES.herd('agriogida', lod, 6, .85, ('#8a6a48', '#9a7a56', '#6f5238'), 5, 31, '#4a3626', True, .3)



# ---------------------------------------------------------------- Mount Olympus, the polish pass (18 Dec 2026)
# (the rocks take no wall surface: rough_rock() below leaves their own colours be)
LIM, LIM_D, LIM_L, LIM_W = '#aba392', '#8b8373', '#bbb3a2', '#a09480'
RUB, RUB_D, RUB_L, TIM, TIM_D, TIM_L, TEG, TEG_D, LASPI = '#a3957c', '#8a7d67', '#b9ab90', '#5a3f28', '#46301e', '#7d5a3a', '#b0603c', '#96502f', '#f1e8d4'


def rock(M, x, y, z, rx, ry, h, R, lod, cols=(LIM, LIM_D, LIM_L, LIM_W), tuft=0.):
    """A weathered limestone boulder: a lump widest low down, rounded over, every corner its own; darker at the foot, pale on top; tuft: a share of them with turf on the crown."""
    n = (9, 7, 5)[lod]; a0 = R.uniform(0, 6.28); w = [R.uniform(.8, 1.12) for _ in range(n)]; tl = R.uniform(-.2, .2), R.uniform(-.2, .2); P = []
    for t, k in (((0, .96), (.3, 1.06), (.64, .92), (.9, .56)), ((0, 1), (.42, 1.02), (.86, .62)), ((0, 1), (.7, .8)))[lod]:
        P.append([(x + math.cos(a0 + i / n * math.tau) * rx * k * w[i] * R.uniform(.94, 1.06), y + math.sin(a0 + i / n * math.tau) * ry * k * w[i] * R.uniform(.94, 1.06), z + h * t * (1 + tl[0] * math.cos(i / n * math.tau) + tl[1] * math.sin(i / n * math.tau)) - (.8 if not t else 0)) for i in range(n)])
    cap = R.random() < tuft; top = (x + R.uniform(-.15, .15) * rx, y + R.uniform(-.15, .15) * ry, z + h)
    for j, (lo, hi) in enumerate(zip(P, P[1:])):
        for i in range(n):
            c = cols[1] if j == 0 and R.random() < .6 else R.choice(cols); q = (lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]); M.face([q[0], q[1], q[2]], c); M.face([q[0], q[2], q[3]], c)
    for i in range(n): M.face([P[-1][i], P[-1][(i + 1) % n], top], '#6d7844' if cap else cols[2])


def tufts(M, pts, R, lod, cols=('#566b38', '#4b6034', '#667a44', '#5d7038')):
    for x, y, z, s in pts: dome(M, x, y, z - .15, [(.6 * s, 0), (.95 * s, .4 * s), (.6 * s, .95 * s), (0, 1.1 * s)][(0 if lod < 2 else 1):], R.choice(cols), (7, 5, 4)[lod])


def asvesti(lod, W=19, H=4.6, seed=3, name='asvesti', lean=.72):
    """A limestone bank beside the road, 19 m along it: four or five thick beds, tilted, their edges rounded by weather and undercut where the soft layer lies between, split by a few
    deep joints; pale and warm, stained dark and rust under the ledges, dry turf on them; stones at its foot."""
    M = K.Mesh(f'{name}-{lod}'); R = random.Random(seed); ph = [R.uniform(0, 6.28) for _ in range(9)]; beds = 4 if H < 6 else 5; n = (26, 15, 8)[lod]; per = (4, 3, 2)[lod]; m = beds * per; dip = R.choice((-1, 1)) * .07
    J = [-W / 2 + W * (k + R.uniform(.2, .8)) / 4 for k in range(4)]; th = [R.uniform(.7, 1.35) for _ in range(beds)]; Z = [sum(th[:k]) / sum(th) for k in range(beds + 1)]; push = [R.uniform(-.35, .45) for _ in range(beds)]
    nz = lambda a, b: .5 * math.sin(a * .83 + ph[0] + b * 2.1) + .3 * math.sin(a * 1.9 + ph[1] - b * 3.3) + .2 * math.sin(a * 3.7 + ph[2] + b * 5)
    env = lambda x: max(.04, 1 - (abs(x) / (W / 2)) ** 2.2) ** .62 * (1 + .2 * math.sin(x * .62 + ph[3]) + .1 * math.sin(x * 1.5 + ph[4]))
    def pt(i, j):
        x = -W / 2 + W * i / n; e = env(x); k = min(beds - 1, j // per); f = (j - k * per) / per; t = Z[k] + (Z[k + 1] - Z[k]) * f; bulge = math.sin(math.pi * min(1, f * .9 + .06)) ** .55
        y = -lean * H * t * e + (.62 * bulge + push[k] * .8 + .55 * nz(x, k * 1.3 + f * .5)) * min(1, e * 1.4) - .55 * sum(math.exp(-((x - q + .25 * k * dip) / .34) ** 2) for q in J) - (1 - e) * 1.2
        return (x + .22 * nz(x * 2 + 3, j), y, H * t * e + dip * x * t + (.18 * nz(x * 1.7, j) if j else -1.7))
    G_ = [[pt(i, j) for j in range(m + 1)] for i in range(n + 1)]; C = (LIM, LIM, LIM_L, '#b1a894', LIM_W)
    for i in range(n):
        for j in range(m):
            f = (j % per) / per; v = nz(i * W / n * 1.3, j * .9) + R.uniform(-.25, .25); c = ('#7c7362' if v < .1 else '#8f7c5e') if f == 0 and j and v < .5 else '#7f8050' if f >= .74 and v > .28 else LIM_D if v < -.5 else C[int(abs(v) * 7) % 5]; a, b_, c_, d = G_[i + 1][j], G_[i][j], G_[i][j + 1], G_[i + 1][j + 1]
            M.face([b_, a, d][::-1], c); M.face([b_, d, c_][::-1], c)
        a, b_ = G_[i][m], G_[i + 1][m]; q = [a, b_, (b_[0], b_[1] - 3.4, b_[2] - .3), (a[0], a[1] - 3.4, a[2] - .3)]; M.face(q[::-1], R.choice(('#7c8250', '#888a58', LIM_L)))
    T = [(G_[i][j][0], G_[i][j][1] - .1, G_[i][j][2], R.uniform(.35, .62)) for i, j in ((R.randrange(2, n - 1), per * R.randrange(1, beds + 1)) for _ in range(7))]; tufts(M, T[:(7, 4, 0)[lod]], R, max(1, lod))
    for k in range((8, 4, 0)[lod]): q = R.uniform(.25, .7); rock(M, R.uniform(-W * .42, W * .42), R.uniform(.9, 1.9), -.2, q * 1.2, q, q * R.uniform(.8, 1.2), R, 1 + (lod > 0))
    return M


def asvestib(lod): return asvesti(lod, 13, 6.4, 11, 'asvestib', .6)


def koryfes(lod):
    """The crest of Olympus as the road sees it from the north-east, 1.5 km of it: the pointed Mytikas, the Throne of Zeus (Stefani) with its saw of teeth beside it, the ridge running down on both sides;
    bare pale limestone in ribs, snow lying in the gullies between. Only ever seen from kilometres away: the three levels are nearly the same."""
    M = K.Mesh(f'koryfes-{lod}'); R = random.Random(33)
    P = ((-800, 40), (-660, 170), (-560, 215), (-470, 320), (-400, 335), (-350, 430), (-318, 545), (-296, 500), (-268, 570), (-246, 520), (-214, 590), (-190, 535), (-160, 575), (-130, 500), (-104, 530), (-70, 400), (-20, 375), (25, 450), (60, 540), (92, 612), (118, 560), (160, 455), (230, 400), (270, 440), (330, 330), (430, 300), (520, 325), (600, 220), (700, 130), (820, 20))
    X = sorted({x for x, _ in P} | {(a[0] + b[0]) / 2 for a, b in zip(P, P[1:])}); H = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(P, P[1:]) if x <= b[0]); m = (9, 8, 7)[lod]; rib = [(-1) ** i * R.uniform(14, 34) for i in range(len(X))]; off = [R.uniform(-9, 9) for _ in X]
    def pt(i, j): t = j / m; h = H(X[i]) + off[i] * (j == 0) * .4; return (X[i] + R.uniform(-5, 5) * (0 < j), 340 * t ** 1.25 + rib[i] * min(1, t * 3), h * (1 - t) ** .86 - 320 * t ** 2)
    G_ = [[pt(i, j) for j in range(m + 1)] for i in range(len(X))]
    for i in range(len(X) - 1):
        low = rib[i] + rib[i + 1]
        for j in range(m):
            a, b, c, d = G_[i][j], G_[i + 1][j], G_[i + 1][j + 1], G_[i][j + 1]; snow = (i % 4 == 1 and 0 < j < 6) or (i % 7 == 3 and j < 4 and H(X[i]) < 480); col = '#f3f6f8' if snow else R.choice(('#a9a297', '#948d82', '#b9b2a6', '#857e74') if j < 5 else ('#a39c91', '#8f887d', '#b3aca0')); M.face([a, c, d], col); M.face([a, b, c], col if not snow or R.random() < .7 else '#b3aca0')
        a, b = G_[i][0], G_[i + 1][0]; M.face([b, a, (a[0], a[1] - 200, -200), (b[0], b[1] - 200, -200)], '#aca69c')
    M.v = [(x / 2, y / 2, z / 2) for x, y, z in M.v]; return M   # (half size, placed at 2: a kit's numbers reach 655 m)


def lithoi(lod):
    """Boulders come down from the white summits: one as big as a car, others about it, shrubs between."""
    M = K.Mesh(f'lithoi-{lod}'); R = random.Random(5)
    for x, y, rx, ry, h in ((0, 0, 2.1, 1.7, 2.5), (2.9, .5, 1.3, 1.2, 1.4), (-2.5, .7, 1.2, 1.4, 1.1), (1.5, 1.9, .8, .7, .7), (-1.0, 2.0, .6, .6, .5), (-4.2, -.4, .8, .9, .7), (4.6, -.8, .7, .9, .9))[:(7, 5, 3)[lod]]: rock(M, x, y, -.3, rx, ry, h, R, lod, tuft=.3)
    tufts(M, ((1.7, -.4, 0, 1.1), (-1.5, 1.4, 0, .8), (3.9, 1.2, 0, .7))[:(3, 2, 0)[lod]], R, lod); return M


def shut(M, x, Y, z, w, h, lod, leaf=TIM_L, frame=TIM_D, s=1):
    """A window on a +Y (s=1) or -Y wall with its two board shutters folded back."""
    a = lambda d0, d1: sorted((Y + s * d0, Y + s * d1)); bx(M, x - w / 2 - .09, x + w / 2 + .09, *a(0, .05), z - .09, z + h + .09, frame); bx(M, x - w / 2, x + w / 2, *a(.05, .08), z, z + h, '#3b4753')
    if lod < 1: bx(M, x - .03, x + .03, *a(.08, .1), z, z + h, LASPI); bx(M, x - w / 2, x + w / 2, *a(.08, .1), z + h * .6, z + h * .6 + .05, LASPI)
    if lod < 2: [bx(M, x + q * (w * .75 + .12) - w * .23, x + q * (w * .75 + .12) + w * .23, *a(.02, .09), z - .02, z + h + .02, leaf) for q in (-1, 1)]


def balcony(M, x0, x1, Y, z, deep, lod, post=0., col=TIM, pots=True, seed=1):
    """A timber balcony on a +Y wall: joists, a board floor, turned rails, flower boxes; post: its posts carry on up to the eaves."""
    bx(M, x0, x1, Y, Y + deep, z - .14, z, TIM_D); R = random.Random(seed); n = max(2, int((x1 - x0) / 1.9))
    for k in range(n + 1): x = x0 + .07 + (x1 - x0 - .14) * k / n; bx(M, x - .07, x + .07, Y + deep - .14, Y + deep, z, z + (post or 1.0), col); (bar(M, (x, Y, z - .9), (x, Y + deep - .15, z - .14), .07, TIM_D, 4) if lod < 2 else None)
    for a, b in ((.92, 1.02), (.12, .18)): bx(M, x0, x1, Y + deep - .12, Y + deep - .03, z + a, z + b, col); [bx(M, *sorted((e, e + s * .08)), Y, Y + deep, z + a, z + b, col) for e, s in ((x0, 1), (x1, -1))]
    m = int((x1 - x0) / (.2, .5, 9)[lod])
    for k in range(m if lod < 2 else 0): x = x0 + (x1 - x0) * (k + .5) / m; bx(M, x - .03, x + .03, Y + deep - .1, Y + deep - .05, z + .18, z + .92, col, skip=('b', 't'))
    if lod == 2: M.face([(x1, Y + deep, z + .2), (x0, Y + deep, z + .2), (x0, Y + deep, z + .9), (x1, Y + deep, z + .9)][::-1], col)
    if pots and lod < 2:
        for k in range(n): x = x0 + (x1 - x0) * (k + .5) / n; bx(M, x - .5, x + .5, Y + deep, Y + deep + .2, z + .72, z + .92, '#a5522f'); [dome(M, x - .3 + .3 * j, Y + deep + .1, z + .9, [(.17, 0), (.2, .14), (0, .32)], R.choice(('#d2483a', '#e0588a', '#6d8a3c', '#f0e6da')), 5) for j in range(3)]


def brackets(M, x0, x1, Y, z, out, n):
    for k in range(n): x = x0 + (x1 - x0) * k / max(1, n - 1); bar(M, (x, Y, z - out * .9), (x, Y + out - .06, z), .09, TIM_D, 4)


def quoins(M, x0, x1, Y, z0, z1, lod):
    if lod == 0: [bx(M, *sorted((x, x + s * (.62 if k % 2 else .4))), Y, Y + .04, z0 + .42 * k + .02, min(z1, z0 + .42 * k + .4), RUB_L) for k in range(int((z1 - z0) / .42)) for x, s in ((x0, 1), (x1, -1))]


def chimney(M, x, y, z, h=1.7): bx(M, x - .38, x + .38, y - .32, y + .32, z, z + h, RUB); bx(M, x - .5, x + .5, y - .44, y + .44, z + h, z + h + .14, RUB_D); [bx(M, x + s * .34 - .06, x + s * .34 + .06, y - .3, y + .3, z + h + .14, z + h + .42, RUB) for s in (-1, 1)]; bx(M, x - .46, x + .46, y - .4, y + .4, z + h + .42, z + h + .54, TEG_D)


def archontiko(lod):
    """A Macedonian mansion of Litochoro: a stone ground floor, over it the plastered upper floor on timber brackets, its middle a closed bay (the sachnisi), long balconies at both sides of it, deep eaves, a tiled hip."""
    M = K.Mesh(f'archontiko-{lod}'); bx(M, -6.6, 6.6, -8.5, 0, -5, 3.2, RUB, skip=('b',)); bx(M, -6.75, 6.75, -8.65, .12, 3.2, 3.42, TIM_D); bx(M, -6.6, 6.6, -8.5, 0, 3.42, 6.5, LASPI, skip=('b',)); quoins(M, -6.6, 6.6, 0, 0, 3.2, lod)
    bx(M, -2.3, 2.3, 0, 1.15, 3.42, 6.5, LASPI, skip=('b',)); bx(M, -2.4, 2.4, 0, 1.25, 3.28, 3.5, TIM_D); brackets(M, -2, 2, 0, 3.3, 1.15, 4) if lod < 2 else None
    for x in (-2.3, 2.3): bx(M, x - .1, x + .1, 1.05, 1.2, 3.5, 6.5, TIM)
    bx(M, -2.3, 2.3, 1.13, 1.19, 4.1, 4.22, TIM); bx(M, -2.3, 2.3, 1.13, 1.19, 5.95, 6.07, TIM); [shut(M, x, 1.15, 4.35, .95, 1.45, 2 if lod else 1, frame=TIM_D) for x in (-1.45, 0, 1.45)]
    [balcony(M, a, b, 0, 3.5, 1.1, lod, post=3.0, seed=i) for i, (a, b) in enumerate(((-6.5, -2.45), (2.45, 6.5)))]; [shut(M, x, 0, 3.55, 1.0, 2.2, lod) for x in (-4.5, 4.5)]
    arch(M, 0, 0, 0, 1.7, 1.9, TIM, lod); [shut(M, x, 0, 1.0, .9, 1.4, lod) for x in (-4.6, -2.4, 2.4, 4.6)]
    for s in (-1, 1):
        for y in (-2.4, -6): q = sorted((s * 6.6, s * 6.67)); bx(M, *q, y - .5, y + .5, 4.4, 5.9, '#3b4753'); bx(M, *q, y - .5, y + .5, 1.1, 2.4, '#3b4753'); (bx(M, *sorted((s * 6.6, s * 6.7)), y + .52, y + .95, 4.35, 5.95, TIM_L), bx(M, *sorted((s * 6.6, s * 6.7)), y - .95, y - .52, 4.35, 5.95, TIM_L)) if lod < 2 else None
    bx(M, -7.4, 7.4, -9.3, 1.5, 6.5, 6.66, TIM_D); hip(M, -6.6, 6.6, -8.5, 1.0, 6.66, 2.5, .95, TEG); chimney(M, 3.2, -5.6, 7.4); bx(M, -1.2, 1.2, .1, .9, -.5, .16, RUB_L) if lod < 2 else None; return M


def archontikob(lod):
    """A tall stone house of the old quarter: three floors of rubble with timber lacing between, a balcony the whole width under the eaves, a vine over the door, a gabled roof end-on."""
    M = K.Mesh(f'archontikob-{lod}'); bx(M, -4.6, 4.6, -9.5, 0, -5, 8.3, RUB_L, skip=('b',)); quoins(M, -4.6, 4.6, 0, 0, 8.3, lod)
    for z in (2.9, 5.7): bx(M, -4.66, 4.66, -9.56, .06, z, z + .18, TIM)
    balcony(M, -4.5, 4.5, 0, 5.85, 1.25, lod, post=2.5, seed=4); balcony(M, -1.5, 1.5, 0, 3.05, .95, lod, seed=5)
    for z, h in ((3.1, 2.1), (5.9, 2.05)): shut(M, 0, 0, z, 1.1, h, lod, '#4f7486', '#33505e')
    for x in (-3, 3): [shut(M, x, 0, z, .85, 1.35, lod, '#4f7486', '#33505e') for z in (1.0, 3.75, 6.5)]
    arch(M, 0, 0, 0, 1.5, 1.8, '#33505e', lod); [bx(M, *sorted((s * 4.6, s * 4.67)), y - .42, y + .42, z, z + 1.3, '#3b4753') for s in (-1, 1) for y in (-2.6, -6.4) for z in (3.8, 6.5)]
    gable(M, -4.6, 4.6, -9.5, 1.3, 8.3, 2.1, .75, TEG, RUB_L, 'y'); chimney(M, -2.6, -6.5, 9)
    if lod < 2:   # the vine on its frame
        for x in (-2.6, 2.6): bar(M, (x, 2.5, 0), (x, 2.5, 2.5), .06, TIM, 4)
        R = random.Random(3); bx(M, -2.8, 2.8, .1, 2.7, 2.48, 2.56, TIM_D); tufts(M, [(R.uniform(-2.6, 2.6), R.uniform(.4, 2.5), 2.45, R.uniform(.45, .7)) for _ in range((11, 5)[lod])], R, 1, ('#65833a', '#587632', '#739044'))
    return M


def ypostego(lod):
    """A picnic place in the wood: a shelter of peeled logs under a shingle hip on a stone floor, its table and benches, another table in the open, a water trough of logs, a bin."""
    M = K.Mesh(f'ypostego-{lod}'); bx(M, -3.1, 3.1, -3.1, 3.1, -4.5, .12, RUB_D, skip=('b',)); n = (6, 5, 4)[lod]
    for x in (-2.6, 2.6):
        for y in (-2.6, 2.6): cyl(M, x, y, .1, 2.6, .15, TIM_L, n); [bar(M, (x, y, 1.9), (x - (x > 0) * .9 + (x < 0) * .9, y, 2.6), .08, TIM_L, 4)] if lod < 2 else None
    for s in (-2.6, 2.6): bar(M, (-3, s, 2.65), (3, s, 2.65), .14, TIM_L, n); bar(M, (s, -3, 2.7), (s, 3, 2.7), .14, TIM_L, n)
    hip(M, -2.8, 2.8, -2.8, 2.8, 2.78, 1.75, .65, '#6f5238'); bx(M, -2.5, 2.5, -2.7, -2.5, .1, 1.0, TIM_L)
    def table(x, y, r):
        w, d = (.85, .42) if r else (.42, .85); bx(M, x - w, x + w, y - d, y + d, .72, .8, '#a07c52'); bx(M, x - w * .6, x + w * .6, y - d * .6, y + d * .6, 0, .72, TIM_D)
        for s in (-1, 1): q = (x - w, x + w, y + s * .78 - .15, y + s * .78 + .15) if r else (x + s * .78 - .15, x + s * .78 + .15, y - d, y + d); bx(M, *q, .4, .47, '#a07c52'); bx(M, q[0] + .1, q[1] - .1, q[2] + .1, q[3] - .1, -.4, .4, TIM_D)
    table(0, .1, True); table(5.2, .6, False); table(-5.4, 1.2, True)
    cyl(M, 3.9, 2.9, -.4, .95, .3, '#5c7a4a', n); R = random.Random(6); [rock(M, x, y, -.2, .5, .45, .55, R, 2) for x, y in ((-3.7, 3.2), (-7, 2.4), (6.9, 1.9))] if lod < 2 else None; return M


def pigi(lod):
    """A mountain spring: a low stone front with a little gable, two spouts into a long trough, ferns, a tin cup on its chain."""
    M = K.Mesh(f'pigi-{lod}'); bx(M, -1.9, 1.9, -.6, .2, -1, 1.9, RUB); M.face([(-2.0, .24, 1.9), (2.0, .24, 1.9), (0, .24, 2.9)], RUB_L); M.face([(-2.0, -.6, 1.9), (2.0, -.6, 1.9), (0, -.6, 2.9)][::-1], RUB_L); [M.face(q if s > 0 else q[::-1], RUB_D) for s in (-1, 1) for q in ([(s * 2.15, -.7, 1.85), (s * 2.15, .34, 1.85), (0, .34, 3.02), (0, -.7, 3.02)],)]
    arch(M, 0, .2, .75, 1.3, 1.3, RUB_D, lod); bx(M, -2.3, 2.3, .2, 1.35, -.6, .62, RUB_L); bx(M, -2.1, 2.1, .4, 1.15, .62, .64, '#7fb6c2')
    for x in (-.35, .35): bar(M, (x, .2, 1.2), (x, .55, 1.16), .045, IRON, 5); bar(M, (x, .55, 1.16), (x, .66, .63), .03, '#d8edf2', 4)
    R = random.Random(2); tufts(M, ((-2.5, .6, 0, .6), (2.6, .9, 0, .7), (2.3, -.3, 0, .9), (-2.3, -.4, 0, .8))[:(4, 3, 0)[lod]], R, lod, ('#4a6a34', '#56763a')); [rock(M, x, y, -.2, .5, .4, .5, R, 2) for x, y in ((-2.9, 1.3), (3.1, 1.6))]; return M


def rema(lod):
    """A torrent coming down to the road off the white rock: five falls from pool to pool in a bed of boulders, the culvert's stone head where it goes under."""
    M = K.Mesh(f'rema-{lod}'); R = random.Random(14); W1, W2, F = '#5f9aa6', '#7fb8bd', '#eef6f6'; N = 5; B = [(3.1 - 2.5 * k, .1 + 1.3 * k, 1.25 - .06 * k + .3 * (k % 2)) for k in range(N + 1)]; cx = lambda k: .6 * math.sin(k * 1.7)
    for k, (y, z, w) in enumerate(B):
        y2 = y - 1.7; c = cx(k); n = cx(k + 1); M.face([(c - w, y2, z + .04), (c + w, y2, z + .04), (c + w, y + .2, z), (c - w, y + .2, z)], (W1, W2)[k % 2])
        if k < N:
            z2, w2 = B[k + 1][1], B[k + 1][2]; e = [(c - w * .75, y2 + .2, z - .02), (c + w * .75, y2 + .2, z - .02), (n + w2 * .8, y2 - .85, z2 + .02), (n - w2 * .8, y2 - .85, z2 + .02)]; M.face(e[::-1], F); M.face(e, F)
            for j in range((4, 2, 0)[lod]): a = c + w * R.uniform(-.65, .55); v = R.uniform(.05, .13); q = [(a - v, y2 + .26, z + .03), (a + v, y2 + .26, z + .03), (a + v, y2 - .8, z2 + .08), (a - v, y2 - .8, z2 + .08)]; M.face(q[::-1], W2); M.face(q, W2)
            if lod < 2 and k % 2: rock(M, c + R.uniform(-.5, .5), y2 - .1, z - .5, .42, .38, .95, R, 1)
        for sg in (-1, 1):
            for j in range((3, 2, 1)[lod]): q = R.uniform(.75, 1.45); rock(M, c + sg * (w + q * .55 + .8 * (j == 2)), y - .2 - j * .95, z - 1.9, q, q * .95, 2.1 + q * R.uniform(.3, .8), R, max(1, lod), tuft=.2)
    rock(M, 0, -11.6, 5.2, 2.6, 1.2, 2.4, R, max(1, lod), tuft=1)
    tufts(M, [(sg * R.uniform(2.7, 3.7), B[k][0] - 1, B[k][1] + .1, R.uniform(.6, 1.1)) for k in range(0, N + 1, 2) for sg in (-1, 1)][:(6, 4, 2)[lod]], R, max(1, lod), ('#4a6a34', '#56763a', '#425f30'))
    bx(M, -2.6, 2.6, 3.4, 3.95, -1.6, .75, RUB); bx(M, -2.8, 2.8, 3.3, 4.05, .75, .93, RUB_L); return M


def xerolithia(lod):
    """An old field terrace along the road, 14 m of dry stone, waist to chest high, a slump in its middle, ivy and a wild pear's sucker over it."""
    M = K.Mesh(f'xerolithia-{lod}'); R = random.Random(27); C = (RUB, RUB_D, RUB_L, '#97907f'); drywall(M, -7, -1.1, 0, -.1, 1.35, lod, R, C); drywall(M, 1.2, 7, .06, -.1, 1.2, lod, R, C); drywall(M, -1.2, 1.3, -.1, -.1, .62, lod, R, C)
    for x, y, q in ((-.6, .8, .45), (.5, .6, .36), (.1, 1.2, .3), (1.4, .9, .28))[:(4, 2, 0)[lod]]: rock(M, x, y, -.2, q, q * .8, q * 1.3, R, 1 + (lod > 0), C)
    tufts(M, ((-5.6, -.1, 1.2, .75), (-4.9, .2, .8, .6), (3.2, -.2, 1.0, .85), (6.2, 0, 1.05, .6), (.2, -.6, .5, .8))[:(5, 3, 1)[lod]], R, lod); return M


def sparta(lod):
    """Spanish broom in flower on the stony slope, with a rockrose or two: a low thicket of green rods under yellow."""
    M = K.Mesh(f'sparta-{lod}'); R = random.Random(8)
    for x, y, q in ((0, 0, 1.15), (1.7, .5, .85), (-1.6, .7, .95), (.7, 1.5, .6), (-.6, -1.2, .8))[:(5, 4, 3)[lod]]:
        dome(M, x, y, -.2, [(.5 * q, 0), (.95 * q, .7 * q), (.75 * q, 1.35 * q), (0, 1.6 * q)], R.choice(('#5f7a34', '#6f8438')), (7, 5, 4)[lod])
        for k in range((15, 7, 3)[lod]): a = k * 2.4; r = .9 * q * math.sqrt((k + .5) / (15, 7, 3)[lod]); e = (.28, .4, .55)[lod] * q; dome(M, x + math.cos(a) * r, y + math.sin(a) * r, (1.42 - .5 * (r / q) ** 2) * q - .25, [(e, 0), (e * .7, e * .8), (0, e)], R.choice(('#d8b634', '#c9aa36', '#8a9638', '#7a8a36', '#dcbf48')), (5, 4, 3)[lod])
    rock(M, 2.1, -1, -.2, .7, .6, .7, R, max(1, lod)); return M


def mantri(lod):
    """A shepherd's fold on the open shoulder: a ring of dry stone with thorn brushwood along its top, a low stone hut under a tin roof, a hurdle gate, a trough."""
    M = K.Mesh(f'mantri-{lod}'); R = random.Random(9); n = (26, 16, 9)[lod]; r = 7.2; gap = math.pi / 2
    for k in range(n):
        a, b = k / n * math.tau, (k + 1) / n * math.tau
        if abs((a + b) / 2 - gap) < .24: continue
        h = 1.15 + R.uniform(-.16, .16); P = lambda t, q, z: (math.cos(t) * q, math.sin(t) * q * .86, z); M.face([P(a, r + .3, -1.4), P(b, r + .3, -1.4), P(b, r + .18, h), P(a, r + .18, h)], R.choice((RUB, RUB_D, RUB_L, RUB))); M.face([P(b, r - .3, -1.4), P(a, r - .3, -1.4), P(a, r - .18, h), P(b, r - .18, h)], RUB_D); M.face([P(a, r - .18, h), P(a, r + .18, h), P(b, r + .18, h), P(b, r - .18, h)][::-1], RUB_L)
        if lod < 2 and k % (2 if lod == 0 else 3) == 0: q = P((a + b) / 2, r, h - .05); dome(M, *q, [(.3, 0), (.5, .16), (.26, .42), (0, .5)], R.choice(('#8a7a52', '#7a6a48', '#9a8a5c')), 5)
    bx(M, -6.2, -1.4, -5.9, -2.9, -1.2, 2.0, RUB); M.face([(-6.5, -2.6, 1.95), (-1.1, -2.6, 1.95), (-1.1, -6.2, 2.8), (-6.5, -6.2, 2.8)], '#8f9496'); M.face([(-6.5, -2.6, 1.9), (-1.1, -2.6, 1.9), (-1.1, -6.2, 2.75), (-6.5, -6.2, 2.75)][::-1], '#6f7476'); bx(M, -6.2, -1.4, -5.9, -5.6, 2, 2.7, RUB_D); bx(M, -3.6, -2.7, -2.9, -2.84, 0, 1.75, TIM_D)
    for s in (-1, 1): cyl(M, s * 1.5, 6.2, -.5, 1.5, .1, TIM, 5)
    [bx(M, -1.4, 1.4, 6.15, 6.22, z, z + .1, TIM_L) for z in (.3, .65, 1.0)]; bx(M, 1.2, 3.6, -3.2, -2.5, -.3, .5, TIM_L); bx(M, 1.35, 3.45, -3.1, -2.6, .5, .52, '#7fb6c2'); return M


def kormoi(lod):
    """Old trunks lying where the snow brought them down: one long beech with its root plate, another across it, moss on their backs, a split stump."""
    M = K.Mesh(f'kormoi-{lod}'); n = (8, 6, 4)[lod]; R = random.Random(4); bar(M, (-5.2, .4, .5), (5.4, -.6, .75), .46, '#8f8a80', n); bar(M, (-1.4, 2.4, .25), (2.2, -2.8, 1.35), .3, '#6f5a44', n); bar(M, (1.9, -.2, .9), (3.7, 1.3, 2.1), .13, '#8f8a80', 4); bar(M, (3.4, -.4, 1), (5.2, -2.2, 1.7), .11, '#8f8a80', 4)
    for k in range((9, 6, 4)[lod]): a = k / (9, 6, 4)[lod] * math.tau; bar(M, (-5.1, .4, .6), (-5.5 - .3 * (k % 2), .4 + math.cos(a) * 1.5, .75 + math.sin(a) * 1.35), .12, '#5c4a38', 3)
    cyl(M, -5.3, .4, -.2, .9, .5, '#5c4a38', n, .7); cyl(M, 4.4, 2.4, -.4, .75, .48, '#7a6248', n, .4)
    [bx(M, -3.6 + 1.7 * k, -2.5 + 1.7 * k, .1 - .16 * k, .5 - .16 * k, .9 + .04 * k, 1.03 + .04 * k, ('#6f8a3c', '#7d9648')[k % 2]) for k in range(4 if lod < 2 else 2)]; tufts(M, ((-2.6, 1.6, 0, .6), (3.2, .9, 0, .7), (.2, -2, 0, .6))[:(3, 2, 0)[lod]], R, 1, ('#4a6a34', '#56763a')); return M


def logwall(M, x0, x1, y0, y1, z0, z1, lod, col=('#8a6444', '#7c5839')):
    """Timber walls: courses of squared logs, every other one a shade darker and a finger out."""
    n = max(1, int((z1 - z0) / (.34, .68, 9)[lod])); h = (z1 - z0) / n
    for k in range(n): d = .05 * (k % 2); bx(M, x0 - d, x1 + d, y0 - d, y1 + d, z0 + h * k, z0 + h * (k + 1), col[k % 2], skip=('b',) if k else ())


def katafygio(lod):
    """The refuge at Stavros: stone below, squared logs above under a steep red roof with three dormers, a broad timber terrace toward the road, benches, the flag."""
    M = K.Mesh(f'katafygio-{lod}'); bx(M, -9, 9, -9, 0, -2.5, 3.0, RUB, skip=('b',)); logwall(M, -9.1, 9.1, -9.1, .1, 3.0, 5.5, lod); gable(M, -9, 9, -9, 0, 5.5, 4.0, 1.0, '#9a4030', '#7c5839', 'x'); chimney(M, 5.4, -6.4, 7.2, 3.0)
    for x in (-5.4, 0, 5.4): bx(M, x - 1.1, x + 1.1, -2.2, -.2, 6, 7.7, '#8a6444'); gable(M, x - 1.1, x + 1.1, -3.6, -.2, 7.7, .95, .3, '#9a4030', '#7c5839', 'y'); shut(M, x, -.2, 6.35, .95, 1.1, 2, frame=LASPI)
    for x in (-7, -4.2, -1.4, 1.4, 4.2, 7): shut(M, x, .12, 3.7, .95, 1.2, lod, '#9a4030', LASPI)
    [shut(M, x, 0, 1.0, 1.0, 1.3, lod, '#9a4030', LASPI) for x in (-7, -4.2, 4.2, 7)]; arch(M, 0, 0, .1, 1.5, 1.9, TIM_D, lod); [bx(M, *sorted((s * 9.1, s * 9.16)), y - .45, y + .45, z, z + 1.2, '#3b4753') for s in (-1, 1) for y in (-2.6, -6.4) for z in (1.1, 3.8)]
    bx(M, -9, 9, 0, 5.2, -2.5, .06, RUB_D, skip=('b',)); [bx(M, -9 + .0, 9, .05 + 1.03 * k, 1.0 + 1.03 * k, .06, .1, ('#a98a62', '#9c7d56')[k % 2], skip=('b',)) for k in range(5)]
    for x in range(-9, 10, 2): (bx(M, x - .07, x + .07, 5.05, 5.2, .1, 1.1, TIM_L) if abs(x) > 1 else None)
    [bx(M, a, b, 5.08, 5.17, z, z + .1, TIM_L) for a, b in ((-9, -2.9), (2.9, 9)) for z in (.55, 1.0)]
    for x in (-6.6, -3.9, 3.9, 6.6): bx(M, x - .9, x + .9, 2.3, 3.1, .8, .88, '#b08a5c'); bx(M, x - .6, x + .6, 2.55, 2.85, .1, .8, TIM_D); [bx(M, x - .9, x + .9, y - .14, y + .14, .5, .56, '#b08a5c') for y in (1.9, 3.5)]
    [(umbr(M, x, 2.7, .6, lod)) for x in (-6.6, 6.6)]; [bx(M, 9.3, 10.5, -8 + 1.2 * k, -7 + 1.2 * k, -.6, 1.5, ('#a98a62', '#8f7048')[k % 2]) for k in range((5, 5, 0)[lod])]; return M


def prionia(lod):
    """The refuge at Prionia, where the road ends: a long log house on a stone base, a veranda on posts under one brown roof, tables along it, firewood, the board of the summit paths."""
    M = K.Mesh(f'prionia-{lod}'); bx(M, -9, 9, -7, 0, -5, .9, RUB, skip=('b',)); logwall(M, -8.9, 8.9, -6.9, -.1, .9, 3.6, lod, ('#7d5a3c', '#6e4d32')); gable(M, -9, 9, -7, 0, 3.6, 2.7, .9, '#8f5d44', '#6e4d32', 'x'); chimney(M, -5, -4.6, 4.6, 2.6)
    q = [(-9.9, -.3, 3.75), (9.9, -.3, 3.75), (9.9, 4.6, 2.6), (-9.9, 4.6, 2.6)]; M.face(q[::-1], '#8f5d44'); M.face([(x, y, z - .12) for x, y, z in q], TIM_D); bx(M, -9.4, 9.4, -.1, 4.4, -5, .12, RUB_D, skip=('b',))
    [bx(M, -9.4, 9.4, .0 + 1.1 * k, 1.05 + 1.1 * k, .12, .16, ('#a98a62', '#9c7d56')[k % 2], skip=('b',)) for k in range(4)]
    for x in (-9, -5.4, -1.8, 1.8, 5.4, 9): cyl(M, x, 4.1, .1, 2.75, .13, TIM_L, (6, 5, 4)[lod]); (bar(M, (x, 4.1, 2), (x + (.8 if x < 8 else -.8), 4.1, 2.7), .07, TIM_L, 4) if lod < 2 else None)
    [bx(M, a, b, 4.05, 4.16, z, z + .09, TIM_L) for a, b in ((-9, -1.8), (1.8, 9)) for z in (.6, 1.05)]; [shut(M, x, -.08, 1.4, 1.2, 1.3, lod, '#4f6b3c', LASPI) for x in (-7, -4, 3.4, 6.6)]; bx(M, -.7, .7, -.1, 0, .16, 2.3, TIM_D)
    for x in (-7, -3.6, 3.6, 7): bx(M, x - .85, x + .85, 1.7, 2.45, .82, .9, '#b08a5c'); bx(M, x - .5, x + .5, 1.9, 2.25, .16, .82, TIM_D); [bx(M, x - .85, x + .85, y - .14, y + .14, .52, .58, '#b08a5c') for y in (1.3, 2.85)]
    if lod < 2: [log(M, 10.1 + .34 * (k % 3), -5, -3.4, .15 + .3 * (k // 3), .15, ('#9a7650', '#86643f')[k % 2], 5) for k in range(12)]
    for x in (-13.4, -11.2): bx(M, x - .08, x + .08, 2.9, 3.06, -.6, 2.4, TIM)
    bx(M, -13.6, -11, 2.94, 3.1, 1.0, 2.3, TIM_L); bx(M, -13.4, -11.2, 3.1, 3.13, 1.12, 2.18, '#e8dcc0'); bx(M, -13.1, -12.2, 3.13, 3.15, 1.3, 2.0, '#8fae6a'); bx(M, -12, -11.4, 3.13, 3.15, 1.4, 1.95, '#4f7486'); return M


def monidion(lod):
    """The old monastery of Saint Dionysios in its clearing: half of it still a ruin. A high wall round the court, its top broken; one range roofless, the sky in its windows; one
    roofed again in tile; the gate tower; the domed church made whole, pale scaffolding on the corner they are at."""
    M = K.Mesh(f'monidion-{lod}'); R = random.Random(19)
    def wall(p, q, h, t=1.1, ruin=0., holes=0):
        """A stone wall from p to q in pieces, its top as high as h or broken down; holes: window rows you see the sky through."""
        L = math.dist(p, q); n = max(1, int(L / (2.0, 3.4, 7)[lod])); ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; hh = h * (1 - ruin * R.random())
        for k in range(n):
            a, b = L * k / n, L * (k + 1) / n; hh = max(h * (1 - ruin), min(h, hh + R.uniform(-.34, .34) * h * ruin * 2)) if ruin else h; c = R.choice((RUB, RUB, RUB_L, RUB_D)); x0, x1 = p[0] + ux * a, p[0] + ux * b; y0, y1 = p[1] + uy * a, p[1] + uy * b
            box = (min(x0, x1) - abs(uy) * t / 2, max(x0, x1) + abs(uy) * t / 2, min(y0, y1) - abs(ux) * t / 2, max(y0, y1) + abs(ux) * t / 2)
            if holes and k % 2 and lod < 2:
                for z0, z1 in ((-4, 1.1), (2.7, 4.2), (5.8, 99)): (bx(M, *box, z0, min(z1, hh), c) if hh > z0 else None)
            else: bx(M, *box, -4, hh, c)
    wall((-23, 15), (-4, 15), 4.6, ruin=.25); wall((4, 15), (23, 15), 4.4, ruin=.45); wall((-23, -16), (-23, 15), 7.2, ruin=.12, holes=1); wall((-15, -8), (-15, 13), 6.6, ruin=.5, holes=1); wall((-23, -16), (-3, -16), 6.4, ruin=.4, holes=1)
    block(M, 15, 23.4, -16.4, 13, 0, 6.8, lod, 2, RUB_L, TEG, seed=21); block(M, -3, 15, -16.4, -9.5, 0, 6.8, lod, 2, RUB, TEG, seed=22) if lod < 2 else (bx(M, -3, 15, -16.4, -9.5, -4, 6.8, RUB), hip(M, -3, 15, -16.4, -9.5, 6.8, 1.8, .7, TEG))
    bx(M, -4, 4, 11.5, 17, -4, 9.4, RUB_L); hip(M, -4, 4, 11.5, 17, 9.4, 2.3, .6, TEG); arch(M, 0, 17, 0, 2.6, 3.2, TIM_D, lod); [arch(M, x, 17, 5.6, .9, 1.5, '#3b4753', lod) for x in (-1.6, 1.6)]
    katholikon(M, .5, 0, 0, .95, lod)
    if lod == 0:
        for x in (10.6, 12.8, 15): [bar(M, (x, y, 0), (x, y, 9.5), .05, '#c9cdd0', 3) for y in (13.5, 14.7)]
        for z in (2.4, 4.8, 7.2): bx(M, 10.4, 15.2, 13.4, 14.8, z, z + .07, '#b99a6a')
    for x, y, h in ((-19, 6, 9), (-18.6, -4, 8), (8.5, 6.5, 8.5)): cyl(M, x, y, -1, h, 1.0, '#3f5a34', (7, 6, 4)[lod], .08)
    return M


def pylon(lod):
    """The national park's gate: stone piers under little tiled caps, a pair of logs, a shingle roof over the carved board, the warden's hut on the right."""
    M = K.Mesh(f'pylon-{lod}'); [bx(M, x - .8, x + .8, -.8, .8, -2, 5.0, RUB) for x in (-7, 7)]; [hip(M, x - .8, x + .8, -.8, .8, 5.0, .7, .3, TEG) for x in (-7, 7)]; bar(M, (-7.2, 0, 5.4), (7.2, 0, 5.4), .26, TIM_L, (7, 6, 4)[lod]); bar(M, (-7.2, 0, 6.9), (7.2, 0, 6.9), .2, TIM_L, (7, 6, 4)[lod])
    [bar(M, (x, 0, 5.4), (x, 0, 6.9), .14, TIM_L, 5) for x in (-4, 4)]; bx(M, -3.8, 3.8, -.1, .1, 5.6, 6.8, TIM_D); gable(M, -4.6, 4.6, -.7, .7, 7.0, .6, .15, '#6f5238', None, 'x')
    for s in (-1, 1): bx(M, -3.6, 3.6, *sorted((s * .1, s * .14)), 5.7, 6.7, '#e9dcc0'); bx(M, -2.4, 2.4, *sorted((s * .14, s * .16)), 6.25, 6.5, '#4f6b3c'); bx(M, -1.7, 1.7, *sorted((s * .14, s * .16)), 5.85, 6.02, TIM_D); bx(M, -3.4, -2.8, *sorted((s * .14, s * .16)), 5.85, 6.5, '#7f9fb4')
    return M


def moularia(lod): return ES.herd('moularia', lod, 4, 1.5, ('#6a5240', '#54402f', '#7d6650', '#8f8478'), 3.4, 23, '#2f241c', False, 0)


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
    # [sights, 23 Dec 2026] the rock itself: scrubby slopes, then a ragged limestone cliff with buttresses and hollows under the straight wall (it was three smooth rings: a flowerpot)
    m = (96, 64, 48)[lod]; W = lambda a, k: sum(math.sin(a * f + p + k) * g for f, p, g in ((3, .4, .30), (5, 2.1, .26), (9, 1.2, .22), (14, 4.0, .22))); V = ((290, 208, -52, .13), (214, 150, -37, .12), (178, 118, -26, .11), (160, 99, -18, .13), (155, 92, -5, .15), (147, 83, 6, .11), (138.5, 71.5, 14, .012)); row = []
    for k, (kx, ky, z, w) in enumerate(V): row.append([(math.cos(a) * kx * (1 + w * W(a, k * .35)), math.sin(a) * ky * (1 + w * W(a, k * .35)), z + (3.4 * W(a * 2, k) if 0 < k < 6 else 0)) for a in [i / m * math.tau for i in range(m)]])
    for k in range(6):
        for i in range(m):
            q, p, u, v = row[k][i], row[k][(i + 1) % m], row[k + 1][(i + 1) % m], row[k + 1][i]; dent = W(i / m * math.tau, k * .35); c = R.choice(('#7f8658', '#8d9164', '#727b4e', '#a39d74') if k < 2 else ('#a3a07a', '#b9ad8c', '#8f8f66') if k == 2 else ('#c4b596', '#bcac8d', '#cbbd9e') if dent > .05 else ('#a8987a', '#9f8f72') if dent > -.3 else ('#857660', '#7c6e59'))
            M.face([q, p, u], c); M.face([q, u, v], c)
    n = m; E = lambda i, kx, ky: (math.cos(i / n * math.tau) * kx, math.sin(i / n * math.tau) * ky)
    for i in range(n): a, b = i, i + 1; M.face([(*E(a, 138, 71), 12), (*E(b, 138, 71), 12), (*E(b, 136, 70), 26.4), (*E(a, 136, 70), 26.4)], ('#cfc09f', '#c4b493', '#d8caab')[(i // 3) % 3])
    if lod < 2:
        for k in range((90, 40)[lod]): a = R.uniform(0, math.tau); f = R.uniform(.80, 1.0); x, y = math.cos(a) * 262 * f, math.sin(a) * 186 * f; cyl(M, x, y, -46 + (1 - f) * 95 - 4, -46 + (1 - f) * 95 + R.uniform(5, 10), R.uniform(1.8, 3.4), R.choice(('#4f6236', '#5d6f3e', '#3f5430')), 5, .5)
    M.face([(*E(i, 136, 70), 25) for i in range(n)], '#c9bc9e')
    lod = min(lod, 1)      # (seen from a kilometre and more, always: its columns must stand)
    temple(M, -5, 64.5, -44, -13.1, 25, 10.4, 17, 8, lod, ruin=.2); temple(M, -2, 20, 26, 37, 25, 6.6, 6, 4, lod); bx(M, 2, 9, 18, 24, 25, 31, MAR); [cyl(M, x, 18, 25.8, 29, .45, MAR_S, 6) for x in (2.6, 4.5, 6.5, 8.4)]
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


# ---------------------------------------------------------------- Meteora, the polish pass (18 Dec 2026)
PV, PV_D, PV_L, PV_R, PV_O, STREAK, HOLE, SCRUB = '#a19d97', '#74706c', '#c9c4ba', '#aa9c8c', '#ae8460', '#282726', '#1b1918', ('#53683a', '#627844', '#7b7a3e', '#4a5d34')


class Rocks(K.Mesh):
    """A Mesh that carries smooth rocks beside its flat-faced building: shared corners (so the light runs round them) and a colour to every corner."""
    def __init__(self, name): super().__init__(name); self.rock = []
    def obj(self):
        out = []
        for V, F, C in self.rock:
            o = K.from_pydata(V, F, '#ffffff', self.name + '-rock'); o['flat'] = False; a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
            for i, c in enumerate(C): a.data[i].color = (*c, 1)
            out.append(o)
        return out + ([super().obj()] if self.f else [])


def hx(c): return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
def blend(a, b, k): k = max(0., min(1., k)); return tuple(p + (q - p) * k for p, q in zip(a, b))
def wob(x, y, z, s):
    """Soft noise, -1 to 1."""
    return .5 * math.sin(x * 1.0 + 1.7 * math.sin(y * .7 + s) + s * 2.1) * math.cos(y * .9 - z * .6 + s) + .3 * math.sin(x * 2.1 - y * 1.7 + z * 1.3 + s * 3.7) + .2 * math.sin(z * 2.9 + x * 2.6 + y * 3.1 + s * 5.3)


FINE = 1.
def stone(M, H, rx, ry, seed, lod, x0=0, y0=0, z0=-12, flat=0., head=0., foot=1.25, lean=(0, 0), clefts=3, streaks=26, caves=5, green=1., fine=1., sq=2.4, bushes=9, knob=.009):
    """One of the Meteora rocks: river conglomerate worn smooth. Steep round sides that swell and draw in, a domed head (flat: how much of it is level, for a monastery), a few deep clefts,
    thin beds of pebbles running round it, black water streaks down from the top, rust under the overhangs, dark hollows, oak scrub on the crown and the ledges."""
    R = random.Random(seed); n, m = [max(8, int(q * fine * FINE)) for q in ((66, 28, 26)[lod], (25, 12, 12)[lod])]; s = R.uniform(0, 9); sc = 9 / max(rx, ry)
    CL = [(R.uniform(0, math.tau), R.uniform(.07, .15), R.uniform(.07, .15), R.uniform(-.5, .5)) for _ in range(clefts)]
    ST = [(R.uniform(0, math.tau), R.uniform(.035, .1), R.uniform(.25, 1.1), R.uniform(.5, 1.)) for _ in range(streaks)]
    CV = [(R.uniform(0, math.tau), R.uniform(.28, .78), R.uniform(.09, .17), R.uniform(.022, .042)) for _ in range(caves)]
    ang = lambda a, b: abs((a - b + math.pi) % math.tau - math.pi); sh = .74                                                  # (sh: where the shoulder begins)
    def rad(a, t):
        p = 1 + (foot - 1) * max(0, 1 - t / .22) ** 1.8 - head * math.sin(math.pi * min(1, t / .8)) * .9
        if t > sh: q = (t - sh) / (1 - sh); p *= (max(0, 1 - q ** sq)) ** (1 / sq) * (1 - flat) + flat * (1 - .10 * q ** 3)
        g = .085 * wob(math.cos(a) * 1.7, math.sin(a) * 1.7, t * 5, s) + .05 * wob(math.cos(a) * 3.4, math.sin(a) * 3.4, t * 9, s + 3) + .028 * math.sin(t * 52 + 3 * math.sin(a + s))
        for c, w, d, tw in CL: g -= d * math.exp(-(ang(a, c + tw * t) / w) ** 2)
        for c, u, w, h in CV: g -= .05 * math.exp(-(ang(a, c) / w) ** 2 - ((t - u) / h) ** 2)
        return p * (1 + g)
    def pt(a, t):
        r = rad(a, t); z = z0 + (H - z0) * t; ca, sa = math.cos(a), math.sin(a); k = (abs(ca) ** 2.6 + abs(sa) ** 2.6) ** (-1 / 2.6); return (x0 + ca * rx * r * k + lean[0] * t * t * H, y0 + sa * ry * r * k + lean[1] * t * t * H, z)
    c0, cd, cl, cr, co, cs, ch, cg = map(hx, (PV, PV_D, PV_L, PV_R, PV_O, STREAK, HOLE, '#757b45'))
    def colour(a, t):
        x, y = math.cos(a), math.sin(a); v = wob(x * 2.2, y * 2.2, t * 6, s + 1); c = blend(c0, cl if v > 0 else cd, abs(v) * 1.1); c = blend(c, cr, .4 * max(0, wob(x * 1.3, y * 1.3, t * 3, s + 6) + .25))
        c = blend(c, cl if math.sin(t * 52 + 3 * math.sin(a + s)) > 0 else cd, .34 + .16 * wob(x * 4, y * 4, t * 20, s)); c = blend(c, cl if R.random() < .5 else cd, R.uniform(0, .3 if knob < .015 else .5))                                       # the pebble beds
        c = blend(c, co, .55 * max(0, wob(x * 2.7, y * 2.7, t * 8, s + 8) - .28))
        k = 0
        for b, w, L, q in ST:
            d = ang(a, b + .05 * math.sin(t * 14 + b * 9)); top = 1.02 - t; k = max(k, q * math.exp(-(d / w) ** 2) * max(0, min(1, (L - top) / (L * .45))) * (1 if t < .97 or flat else .5))
        c = blend(c, cs, .93 * k)
        for b, w, d_, tw in CL: c = blend(c, cs, .8 * math.exp(-(ang(a, b + tw * t) / (w * .7)) ** 2))
        for b, u, w, h in CV: c = blend(c, ch, 1.15 * math.exp(-(ang(a, b) / (w * .8)) ** 2 - ((t - u) / h) ** 2))
        if t < .3: c = blend(c, cd, (1 - t / .3) * .25)
        top = max(0, (t - .965) / .035) if not flat else 0
        return blend(c, cg, green * max(top * .95, .75 * max(0, wob(x * 3, y * 3, t * 11, s + 11) - .42)))
    R3 = random.Random(seed + 7); pt0 = pt                                                                                    # (pebble by pebble: every corner a little in or out, a shade lighter or darker)
    def pt(a, t): x, y, z = pt0(a, t); q = 1 + (R3.uniform(-knob, knob) if t > .01 else 0); return (x0 + (x - x0) * q, y0 + (y - y0) * q, z)
    T = [j / m for j in range(m)] if flat else [(j / m) * .94 for j in range(m)] + [.972]; T += [] if not flat else [.985]; V, F, C = [], [], []
    for t in T:
        for i in range(n): a = i / n * math.tau; V.append(pt(a, t)); C.append(colour(a, t))
    for j in range(len(T) - 1):
        for i in range(n):
            a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i; F += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    k = len(V); L = V[-n:]; V.append((sum(q[0] for q in L) / n, sum(q[1] for q in L) / n, H - (.3 if flat else 0))); C.append(blend(cg, c0, .35)); F += [(k - n + i, k - n + (i + 1) % n, k) for i in range(n)]; M.rock.append((V, F, C))
    for q in range((bushes, bushes // 2, 0)[lod]):                                                                           # scrub: on the crown, and on the shoulder's ledges
        a = R.uniform(0, math.tau); t = R.uniform(.955, .99) if q % 3 else R.uniform(.8, .93); x, y, z = pt(a, t); u = R.uniform(.75, 1.25) * min(1.3, .3 + max(rx, ry) * .03); x, y = (x - x0) * .95 + x0, (y - y0) * .95 + y0
        flat or dome(M, x, y, z - .9 * u, [(1.5 * u, 0), (2.3 * u, 1.2 * u), (1.5 * u, 2.6 * u), (0, 3.4 * u)], R.choice(SCRUB), (7, 5, 5)[lod])


def on_rock(name, lod): return Rocks(f'{name}-{lod}')
def rocka(lod):
    """The broad dome, like the rock of the Holy Spirit over Kastraki."""
    M = on_rock('rocka', lod); stone(M, 108, 31, 25, 5, lod, sq=3.2, streaks=40, caves=9, bushes=12, clefts=5); stone(M, 46, 17, 15, 6, lod, x0=-31, y0=9, fine=.6, streaks=10, caves=2, bushes=5); return M
def rockb(lod):
    """A tall tower, drawn in at the middle and heavy at the head."""
    M = on_rock('rockb', lod); stone(M, 112, 21, 18, 12, lod, head=.16, sq=2.8, streaks=30, caves=5, lean=(.03, 0)); return M
def rockc(lod):
    """Two towers and a low one, with dark clefts between."""
    M = on_rock('rockc', lod); stone(M, 98, 21, 18, 23, lod, sq=3.2, streaks=26); stone(M, 78, 17, 16, 24, lod, x0=31, y0=5, fine=.8, streaks=18, head=.1, lean=(.05, 0)); stone(M, 40, 14, 13, 25, lod, x0=-25, y0=8, fine=.6, streaks=9, caves=1, bushes=4); return M
def rockd(lod):
    """The spindle (Adrachti): a slim finger that stands alone."""
    M = on_rock('rockd', lod); stone(M, 74, 10.5, 9.5, 31, lod, head=.24, sq=3., foot=1.9, streaks=14, caves=2, fine=.75, bushes=4, lean=(-.05, .02)); stone(M, 22, 9, 8, 32, lod, x0=12, y0=4, fine=.5, streaks=5, caves=0, bushes=3); return M
def rocke(lod):
    """A long wall of four joined heads."""
    M = on_rock('rocke', lod)
    for k, (x, y, h, a, b) in enumerate(((-46, 2, 62, 23, 19), (-14, -3, 92, 25, 21), (20, 2, 78, 22, 19), (49, 0, 50, 20, 16))): stone(M, h, a, b, 41 + k, lod, x0=x, y0=y, fine=.74, sq=(2.8, 3.2, 3., 2.6)[k], streaks=20, caves=3, bushes=6)
    return M
def whale(M, x, y, rx, ry, h, seed, lod, rot=0., fine=.55, **o):
    """A rounded back of the same rock breaking out of the ground, streaked and half buried."""
    Q = Rocks('w'); fine *= (1.6, 1.3, .6)[lod]; o.setdefault('knob', .022); stone(Q, h, rx, ry, seed, lod, z0=-h * .8, foot=1.1, sq=2.9, fine=fine, streaks=20, caves=3, clefts=6, bushes=o.pop('bushes', 2), **o); c, s = math.cos(rot), math.sin(rot); f = lambda p: (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, p[2])
    M.rock += [([f(p) for p in V], F, C) for V, F, C in Q.rock]; [M.face([f(Q.v[i]) for i in q], k) for q, k in zip(Q.f, Q.c)]
def rockf(lod):
    """Beside the road: two whalebacks and the boulders that fell from above, scrub between (20 m along it)."""
    M = on_rock('rockf', lod); whale(M, -3.5, -2, 8.5, 5, 7.4, 51, lod, .1, .52); whale(M, 6.5, -1, 5.5, 4, 3.8, 52, lod, -.3, .45); whale(M, 1.6, 4, 1.7, 1.3, 1.3, 53, min(2, lod + 1), .5, .6, bushes=0); whale(M, -7.5, 4.2, 1.2, 1, .9, 54, min(2, lod + 1), 1, .6, bushes=0); R = random.Random(4)
    tufts(M, [(a, b, 0, c) for a, b, c in ((-10.5, 2, 1.6), (2.4, 2.6, 1.3), (10.5, 2.6, 1.7), (-1.5, 3.8, .9), (9, -3, 2.1))][:(5, 3, 1)[lod]], R, lod, SCRUB); return M
def rockg(lod):
    """The foot of a pillar at the road: a smooth streaked face 15 m high and 26 m long."""
    M = on_rock('rockg', lod); whale(M, 0, -5, 14, 8, 15, 61, lod, .05, .62, bushes=5); whale(M, 12, -2, 6, 5, 6.5, 62, lod, .3, .45); whale(M, -12.5, .5, 3.6, 3, 2.8, 63, lod, .2, .4, bushes=1); R = random.Random(5)
    tufts(M, [(a, b, 0, c) for a, b, c in ((-8.5, 4, 1.7), (3, 4.2, 1.3), (17, 2.5, 1.9), (-16, 1, 1.4))][:(4, 3, 1)[lod]], R, lod, SCRUB); return M


def rung(M, a, b, w, lod, col='#8a6a44'):
    """A ladder from a to b."""
    ax = (b[0] - a[0], b[1] - a[1], b[2] - a[2]); L = math.sqrt(sum(q * q for q in ax)); [bar(M, (a[0] + e, a[1], a[2]), (b[0] + e, b[1], b[2]), .07, col, 4) for e in (-w, w)]; k = int(L / (.7, 1.6, 9)[lod])
    for i in range(1, k): t = i / k; bar(M, (a[0] - w + ax[0] * t, a[1] + ax[1] * t, a[2] + ax[2] * t), (a[0] + w + ax[0] * t, a[1] + ax[1] * t, a[2] + ax[2] * t), .05, col, 3)
def mandilas(lod):
    """Saint George of the kerchiefs: a round-headed hollow high in the face, hung from side to side with coloured cloths, the hermits' ladders and timber floors below it, smaller caves walled up with stone."""
    M = on_rock('mandilas', lod); stone(M, 64, 34, 20, 71, lod, y0=-20, foot=1.0, sq=2.3, streaks=30, caves=0, clefts=2, fine=1.1, bushes=10); R = random.Random(7); Y = .7; D = '#241f1c'
    def cave(x, z, w, h, Yc=Y): arch(M, x, Yc, z, w, h, D, lod, d=.5, frame=None); arch(M, x, Yc + .05, z + .2, w * .8, h * .84, '#14110f', lod, d=.5); bx(M, x - w / 2 - .3, x + w / 2 + .3, Yc - 3, Yc + 1.5, z - .5, z, PV_D)
    cave(0, 25, 15, 11); CL = ('#c8402f', '#e8b23a', '#2f66b0', '#f2ede0', '#3f8a5a', '#d86a9a', '#e07a2c', '#7a4f9a')
    for r in range(3):
        z = 34.2 - r * 2.5; w = (4.6, 6.4, 7.0)[r]; bar(M, (-w, Y + .9, z), (w, Y + .9, z), .05, '#d8cba8', 3); k = (13, 8, 4)[lod] + r
        for i in range(k): x = -w + 2 * w * (i + .5) / k; u = w / k * .86; d = R.uniform(1.2, 2.1); q = [(x - u, Y + .95, z), (x + u, Y + .95, z), (x + u * .8, Y + 1.15, z - d), (x - u * .7, Y + 1.1, z - d * R.uniform(.8, 1))]; c = R.choice(CL); M.face(q[::-1], c); M.face(q, c)
    for x, z, w, h in ((-13, 14, 5, 4), (12.5, 11, 6, 4.6), (-18.5, 27, 3.6, 3.2), (17.5, 23, 4, 3.6)): cave(x, z, w, h, Y - abs(x) * .1); bx(M, x - w / 2, x + w / 2, Y - abs(x) * .1 - 1, Y - abs(x) * .1 + .8, z, z + h * .42, PET_L); lod < 2 and [bar(M, (x + e, Y - abs(x) * .1 + .9, z - 1.6), (x + e, Y - abs(x) * .1 + 1.6, z - .3), .12, XY_D, 4) for e in (-w * .35, w * .35)]
    for a, b in (((-11, 4.2, 0), (-12.4, 1.2, 14)), ((-10.6, 1.4, 14.4), (-5, 2.2, 25)), ((11, 4.6, 0), (12, 1.6, 11)), ((14.4, 1.2, 11.4), (17, .8, 23))): rung(M, a, b, .45, lod)
    return M


def steps(M, pts, w, lod, col='#c9bda2', wall=PET_L, deep=3.2):
    """Broad steps with a low wall on the outer side, along a line of corners that climbs."""
    for (a, b, c), (d, e, f) in zip(pts, pts[1:]):
        L = math.hypot(d - a, e - b); ux, uy = (d - a) / L, (e - b) / L; nx, ny = -uy * w / 2, ux * w / 2; k = max(2, int(L / (.8, 1.8, 5)[lod]))
        for i in range(k):
            t0, t1 = i / k, (i + 1) / k; z = c + (f - c) * t1; P = [(a + (d - a) * t + nx * s, b + (e - b) * t + ny * s) for t, s in ((t0, 1), (t0, -1), (t1, -1), (t1, 1))]; M.face([(x, y, z) for x, y in P], col); zl = z - (f - c) / k
            M.face([(*P[0], zl), (*P[1], zl), (*P[1], z), (*P[0], z)][:: 1 if f > c else -1], '#a89c84')
        for s in (-1, 1):
            p, q = (a + nx * s, b + ny * s), (d + nx * s, e + ny * s); o = .28 * s; O = lambda r: (r[0] - uy * o, r[1] + ux * o); z0, z1 = c + .9, f + 1.05; A, B, Cc, Dd = p, q, O(q), O(p); lo = lambda z: max(-5, z - deep)
            for u, v in ((A, B), (Cc, Dd)): g = [(*u, lo(z0 if u in (A, Dd) else z1)), (*v, lo(z1 if v in (B, Cc) else z0)), (*v, z1 if v in (B, Cc) else z0), (*u, z0 if u in (A, Dd) else z1)]; M.face(g if s < 0 else g[::-1], wall)
            g = [(*A, z0), (*B, z1), (*Cc, z1), (*Dd, z0)]; M.face(g if s > 0 else g[::-1], '#d8ccb2')
def skalia(lod):
    """The way up to a monastery: a gate with a tiled hood, steps that turn up the streaked rock, a shrine on the landing, cypresses."""
    M = on_rock('skalia', lod); whale(M, 2, -9, 15, 7.5, 16, 81, lod, 0, .55, bushes=6); whale(M, -14, -5, 6, 5, 7, 82, lod, .3, .45); steps(M, [(-9, 3.4, 0), (-1, 2.4, 3.6), (8, 1.4, 7.2)], 2.2, lod, deep=20); steps(M, [(9, -1.2, 7.4), (2, -2.2, 11), (-4, -3.6, 14)], 2.0, lod); bx(M, 7.4, 11, -2.4, 2.6, -5, 7.4, PET_L)
    bx(M, -12.2, -11.1, 2.2, 5, -5, 3.6, PET_L); bx(M, -8.9 + .2, -7.8, 2.2, 5, -5, 3.6, PET_L); gable(M, -12.6, -7.4, 2, 5.2, 3.6, 1.3, .4, KER, PET_L, 'y'); arch(M, -9.95, 5.0, 0, 2.2, 3.2, '#4a3524', lod)
    for x, y, h in ((-14.5, 4, 9), (13, 3, 11), (15, 1.6, 8)): cyl(M, x, y, -.6, h * .45, .2, '#3f5634', (7, 5, 4)[lod], 1.15); cyl(M, x, y, h * .45, h, 1.15, '#3c5236', (7, 5, 4)[lod], .08)
    bx(M, 8.4, 9.6, -1.9, -.9, 7.4, 8.9, ASP); gable(M, 8.4, 9.6, -1.9, -.9, 8.9, .5, .15, KER, ASP, 'x'); return M


# ---- the monasteries again, on rocks of this kind
def tower(M, x, y, z, w, h, lod):
    """The winch tower: a hood over the drop, the rope and its net."""
    bx(M, x - w, x + w, y - w, y + w, z - 9, z + h, '#ecd9b4'); hip(M, x - w, x + w, y - w, y + w, z + h, w * 1.1, .6, '#b8502e'); bx(M, x - w * .8, x + w * .8, y + w, y + w + 2.4, z + h - 3.4, z + h - 3.1, XY_D); bx(M, x - w * .8, x + w * .8, y + w, y + w + 2.2, z + h - .9, z + h - .7, KER)
    for s in (-1, 1): bar(M, (x + s * w * .7, y + w + 2.1, z + h - 3.1), (x + s * w * .7, y + w + 2.1, z + h - .8), .12, XY_D, 4); bar(M, (x + s * w * .7, y + w, z + h - 6), (x + s * w * .7, y + w + 2.2, z + h - 3.4), .14, XY_D, 4)
    bar(M, (x, y + w + 1.6, z + h - 1), (x, y + w + 1.6, z - 26), .07, '#8a7a56', 3); dome(M, x, y + w + 1.6, z - 28.4, [(.1, 0), (1.1, .8), (1.1, 1.6), (.2, 2.8)], '#a08a5c', (7, 5, 4)[lod])
def cypress(M, P, lod, z): [cyl(M, x, y, z - .5, z + h * .4, .25, '#3f5634', (7, 5, 4)[lod], 1.3) or cyl(M, x, y, z + h * .4, z + h, 1.3, '#3c5236', (7, 5, 4)[lod], .08) for x, y, h in P]
def brow(M, rx, ry, z, lod, h=.3, n=26):
    """A low wall round the edge of the flat top."""
    n = (n, 14, 8)[lod]
    for i in range(n): a, b = i / n * math.tau, (i + 1) / n * math.tau; p = lambda t, r: ((lambda k: (math.cos(t) * rx * r * k, math.sin(t) * ry * r * k))((abs(math.cos(t)) ** 2.6 + abs(math.sin(t)) ** 2.6) ** (-1 / 2.6))); A, B, C, D = p(a, 1), p(b, 1), p(b, .97), p(a, .97); M.face([(*A, z - 5), (*B, z - 5), (*B, z + h), (*A, z + h)], PET_L); M.face([(*A, z + h), (*B, z + h), (*C, z + h), (*D, z + h)], MAR_S)
def megalo(lod):
    """The Great Meteoron: the broadest rock, the great church among ranges of cells, galleries over the drop."""
    M = on_rock('megalo', lod); z = 110; stone(M, z, 50, 34, 131, lod, flat=.86, streaks=48, caves=7, fine=1.15); brow(M, 42, 28, z, lod); katholikon(M, 4, -2, z, 2.0, lod); block(M, -38, -18, -16, -3, z, 17.4, lod, 4, gallery=True, seed=1); block(M, -34, -10, 12, 25, z, 14.5, lod, 3, '#ecd9b4', gallery=True, seed=2)
    block(M, 18, 40, 8, 21, z, 15.9, lod, 4, '#f3ead4', gallery=True, seed=3); block(M, 12, 34, -25, -14, z, 13.0, lod, 3, seed=4); tower(M, 3, 24, z, 2.8, 13, lod); mflag(M, 40, 4, z + 3); cypress(M, ((-8, -14, 12), (-5, -17, 10), (12, 13, 11), (-12, 5, 12)), lod, z); return M
def varlaam(lod):
    M = on_rock('varlaam', lod); z = 125; stone(M, z, 34, 25, 147, lod, flat=.86, streaks=40, caves=6); brow(M, 29, 21, z, lod); katholikon(M, 0, -4, z, 1.7, lod); block(M, -28, -11, -15, -2, z, 15.9, lod, 4, gallery=True, seed=5); block(M, -22, 5, 9, 19, z, 14.5, lod, 3, '#f3ead4', gallery=True, seed=6)
    block(M, 12, 27, -3, 10, z, 18.8, lod, 4, '#ecd9b4', gallery=True, seed=7); tower(M, 14, 17, z, 2.6, 13, lod); mflag(M, -26, 6, z + 2); cypress(M, ((12, -14, 10), (-8, 5, 9)), lod, z); return M
def rousanou(lod):
    """Roussanou: it covers the whole top of its thin pillar, the walls running on from the rock; a footbridge to the next one and steps down."""
    M = on_rock('rousanou', lod); z = 58; stone(M, z, 15, 12, 153, lod, flat=.9, streaks=26, caves=3, fine=.9, foot=1.5); block(M, -13.4, 13.4, -10, 9, z, 15, lod, 4, '#f3ead4', gallery=True, seed=8); block(M, -6, 9, 8, 11.6, z - 3, 9.5, lod, 2, '#ecd9b4', gallery=True, seed=18)
    cyl(M, -3, -1, z + 17, z + 22.5, 2.8, PET_L, seg(lod, 12, 8, 6)); cyl(M, -3, -1, z + 22.5, z + 25, 3.3, KER, seg(lod, 12, 8, 6), .05); mflag(M, 10, 2, z + 17); stone(M, z - 3, 8.5, 8, 154, lod, x0=33, y0=-2, flat=.75, streaks=12, caves=1, fine=.6, foot=1.6)
    bx(M, 13, 27, -2.8, -1.2, z - 2.3, z - 1.7, XY_D); [bx(M, 13, 27, y, y + .1, z - .9, z - .75, XY) for y in (-2.8, -1.3)]; [bx(M, x - .06, x + .06, y, y + .1, z - 1.7, z - .8, XY) for x in range(13, 28, (2, 4, 14)[lod]) for y in (-2.8, -1.3)]; [bar(M, (a, -2, z - 7), (b, -2, z - 2.3), .2, XY_D, 4) for a, b in ((13.6, 18), (26.4, 22))]
    block(M, 29.5, 36.5, -5, 1.5, z - 3, 5, lod, 1, seed=19); return M
def triada(lod):
    """Holy Trinity: a slim pillar standing alone, a hundred and forty metres of it."""
    M = on_rock('triada', lod); z = 140; stone(M, z, 24, 19, 161, lod, flat=.86, head=.08, streaks=32, caves=5); brow(M, 20.5, 16, z, lod); katholikon(M, 3, -3, z, 1.5, lod, False); block(M, -19, -6, -10, 3, z, 14.5, lod, 3, gallery=True, seed=9); block(M, -10, 14, 8, 16, z, 12.3, lod, 3, '#f3ead4', gallery=True, seed=10)
    cyl(M, 14, -7, z, z + 9, 2.6, PET_L, seg(lod, 12, 8, 6)); cyl(M, 14, -7, z + 9, z + 11.5, 3.1, KER, seg(lod, 12, 8, 6), .05); mflag(M, -15, 8, z + 1); cypress(M, ((-2, -13, 10), (18, 3, 10)), lod, z); return M
def nikolaos(lod):
    """Saint Nicholas Anapafsas: the rock is so small that it grew upward, floor on floor."""
    M = on_rock('nikolaos', lod); z = 52; stone(M, z, 14, 12, 171, lod, flat=.88, streaks=24, caves=3, fine=.9, foot=1.5); block(M, -11.5, 11.5, -8.5, 7.5, z, 18, lod, 4, '#ecd9b4', gallery=True, seed=11); block(M, -6, 10, 7, 11.5, z - 5, 10.5, lod, 2, '#f3ead4', gallery=True, seed=12); block(M, -10.5, -3, -5, 5, z + 18, 4, lod, 1, '#f3ead4', seed=20)
    cyl(M, 3, 0, z + 20, z + 24, 2.2, PET_L, seg(lod, 10, 8, 6)); cyl(M, 3, 0, z + 24, z + 26, 2.7, KER, seg(lod, 10, 8, 6), .05); mflag(M, 9, 3, z + 19); return M
def stefanos(lod):
    M = on_rock('stefanos', lod); z = 120; stone(M, z, 44, 25, 183, lod, flat=.86, streaks=44, caves=6, fine=1.1); brow(M, 38, 21, z, lod); katholikon(M, 8, -3, z, 1.8, lod); block(M, -35, -13, -10, 4, z, 17.4, lod, 4, '#f3ead4', gallery=True, seed=13); block(M, -20, 14, 11, 20, z, 14.5, lod, 3, gallery=True, seed=14); block(M, 22, 37, -10, 7, z, 15.9, lod, 4, '#ecd9b4', gallery=True, seed=15); mflag(M, 33, 12, z); cypress(M, ((18, 14, 11), (-5, -16, 11)), lod, z); return M


# ---- by the road: the towns' houses, the stalls, the orchards
def striped(M, x0, x1, Y, z, out, drop, lod, a, b='#f2ecdc', legs=False):
    n = max(2, int((x1 - x0) / (.55, 1.2, 4)[lod])); n += 1 - n % 2
    for k in range(n): u, v = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; q = [(u, Y, z), (v, Y, z), (v, Y + out, z - drop), (u, Y + out, z - drop)]; M.face(q[::-1], a if k % 2 == 0 else b); M.face(q, '#c9bfa8'); (M.face([(v, Y + out, z - drop), (u, Y + out, z - drop), (u, Y + out, z - drop - .28), (v, Y + out, z - drop - .28)][::-1], a if k % 2 == 0 else b) if lod < 2 else None)
    if legs: [bar(M, (x, Y + out - .1, 0), (x, Y + out - .1, z - drop), .05, '#e6e0d0', 4) for x in (x0 + .15, x1 - .15)]
def rail(M, x0, x1, Y, z, deep, lod, col='#3a4248'):
    """An iron balcony with geraniums."""
    bx(M, x0, x1, Y, Y + deep, z - .16, z, MAR_S); bx(M, x0, x1, Y + deep - .06, Y + deep, z + .95, z + 1.02, col); [bx(M, *sorted((e, e + s * .05)), Y, Y + deep, z + .95, z + 1.02, col) for e, s in ((x0, 1), (x1, -1))]
    for k in range(int((x1 - x0) / (.34, 1.6, 99)[lod])): x = x0 + .05 + k * (.34, 1.6)[lod]; bx(M, x - .015, x + .015, Y + deep - .05, Y + deep - .02, z, z + .95, col, skip=('b', 't'))
    if lod < 2: R = random.Random(int(x0 * 7 + z)); [(bx(M, x - .45, x + .45, Y + deep, Y + deep + .22, z + .55, z + .78, '#a5522f'), dome(M, x, Y + deep + .11, z + .74, [(.42, 0), (.46, .2), (0, .46)], R.choice(('#d2483a', '#e0588a', '#6d8a3c')), 6)) for x in (x0 + .8, (x0 + x1) / 2, x1 - .8)]
def goods(M, x, y, lod, R):
    """A souvenir table: icons in gold, woven rugs, jars, postcards."""
    bx(M, x - 1.1, x + 1.1, y - .45, y + .45, 0, .8, '#8a3a2c'); bx(M, x - 1.15, x + 1.15, y - .5, y + .5, .8, .86, '#d9b878')
    for k in range((7, 4, 0)[lod]): u = x - .95 + 1.9 * k / ((7, 4, 1)[lod] - 1); w = R.uniform(.1, .14); bx(M, u - w, u + w, y - .2, y - .12, .9, 1.32, '#d9a93a'); bx(M, u - w * .7, u + w * .7, y - .12, y - .1, .98, 1.24, R.choice(('#8a2f2a', '#2f4a7a', '#4a2f22')))
def shopfront(M, x0, x1, Y, lod, seed, aw, h=3.1):
    R = random.Random(seed); c = (x0 + x1) / 2; bx(M, x0 + .25, x1 - .25, Y, Y + .05, 0, h - .35, '#4a3524'); bx(M, x0 + .4, c - .5, Y + .05, Y + .08, .7, h - .55, '#8a7556'); bx(M, c + .5, x1 - .4, Y + .05, Y + .08, .7, h - .55, '#8a7556'); bx(M, c - .42, c + .42, Y + .05, Y + .08, .05, h - .55, '#3b4753'); glow(x0 + .5, x1 - .5, Y + .08, Y + .1, h - .75, h - .6, FOS); striped(M, x0 + .1, x1 - .1, Y + .05, h, 1.7, .55, lod, aw)
    if lod < 2: goods(M, x0 + 1.5, Y + 1.15, lod, R); [bx(M, x1 - 1.5 + .5 * k, x1 - 1.1 + .5 * k, Y + .1, Y + .16, .9, 2.4, R.choice(('#b5483a', '#2f66b0', '#e0b23a', '#3f7a5a'))) for k in range(2)]
def farhouse(name, w, d, h, wall, floors, aw, x0=None, rise=2.2, M=None):
    """A town house from far off: walls, roof, rows of dark windows, the awning."""
    M = M or K.Mesh(name); x0 = -w / 2 if x0 is None else x0; x1 = x0 + w; bx(M, x0, x1, -d, 0, -2, h, wall, skip=('b', 't')); hip(M, x0, x1, -d, 0, h, rise, .6, KER); n = max(2, int(w / 3.2))
    for f in range(floors):
        for i in range(n): c = x0 + w * (i + .5) / n; z = 3.9 + 3.2 * f; M.face([(c + .5, .05, z), (c - .5, .05, z), (c - .5, .05, z + 1.9), (c + .5, .05, z + 1.9)], '#3b4753')
    M.face([(x0 + .2, .05, 3.1), (x0 + .2, 1.8, 2.6), (x1 - .2, 1.8, 2.6), (x1 - .2, .05, 3.1)], aw); M.face([(x1 - .3, .04, 0), (x0 + .3, .04, 0), (x0 + .3, .04, 2.6), (x1 - .3, .04, 2.6)], '#5a4636'); return M
def magazia(lod):
    """Three souvenir shops in a row under one tiled roof: awnings, tables of icons, rugs on the wall; rooms above with iron balconies and a timber bay."""
    M = K.Mesh(f'magazia-{lod}'); R = random.Random(2)
    if lod == 2: [farhouse('', b - a, 9, h, w, 1, c, a, 1.9, M) for a, b, h, w, c in ((-11, -4, 6.6, '#f2d9a8', '#a5392c'), (-4, 4, 7.4, '#f4ecd8', '#2f5a86'), (4, 11, 6.4, '#e6b792', '#2f6a4a'))]; return M
    for i, (x0, x1, h, w) in enumerate(((-11, -4, 6.6, '#f2d9a8'), (-4, 4, 7.4, '#f4ecd8'), (4, 11, 6.4, '#e6b792'))):
        bx(M, x0, x1, -9, 0, -2, h, w, skip=('b',)); bx(M, x0, x1, 0, .08, 3.15, 3.35, MAR_S); shopfront(M, x0, (x0 + x1) / 2, 0, lod, i, ('#a5392c', '#2f5a86', '#2f6a4a')[i]); shopfront(M, (x0 + x1) / 2, x1, 0, lod, i + 5, ('#a5392c', '#2f5a86', '#2f6a4a')[i]); c = (x0 + x1) / 2
        if i == 1: bx(M, c - 1.9, c + 1.9, 0, 1.1, 3.6, 6.9, TIM_L); bx(M, c - 2, c + 2, 0, 1.2, 3.5, 3.65, TIM_D); [shut(M, c + u, 1.1, 4.4, .85, 1.5, 2) for u in (-1.2, 0, 1.2)]; [shut(M, c + u, 0, 4.2, .9, 1.6, lod, '#3f6f5a', ASP) for u in (-3, 3)]
        else: rail(M, x0 + .5, x1 - .5, 0, 3.7, 1.1, lod); [shut(M, c + u, 0, 3.75, 1.05, 2.1, lod, ('#8a5a38', '', '#3f6f8a')[i], ASP) for u in (-1.8, 1.8)]
        hip(M, x0, x1, -9, 0, h, 1.9, .6, (KER, KER_D, KER)[i])
    return M
def xenodochio(lod):
    """A four-storey hotel of the town: cream and ochre, balconies the whole width, a cafe under a long awning, a pergola and tiles on top."""
    if lod == 2: return farhouse('xenodochio-2', 20, 12, 13.5, '#f4e8cc', 3, '#2f6a4a')
    M = K.Mesh(f'xenodochio-{lod}'); bx(M, -10, 10, -12, 0, -2, 13.4, '#f4e8cc', skip=('b',)); bx(M, -3.2, 3.2, 0, .35, 3.6, 13.4, '#dd9c62'); bx(M, -10.1, 10.1, -12.1, .12, 3.3, 3.6, MAR_S); bx(M, -10, 10, 0, .06, 0, .7, PET)
    for f in range(3):
        z = 3.9 + 3.2 * f; rail(M, -9.7, -3.4, 0, z, 1.35, lod); rail(M, 3.4, 9.7, 0, z, 1.35, lod); [shut(M, x, 0, z + .03, 1.15, 2.15, lod, '#5c7f6a', ASP) for x in (-8, -5.1, 5.1, 8)]; [shut(M, x, .35, z + .5, .95, 1.5, 2, frame=ASP) for x in (-1.6, 1.6)]
        for s in (-1, 1): [bx(M, *sorted((s * 10, s * 10.06)), y - .55, y + .55, z + .6, z + 2, '#3b4753') for y in (-3, -6, -9)]
    for k in range(5): x = -8 + 4 * k; arch(M, x, 0, 0, 2.6, 2.9, '#8a7556' if k != 2 else '#4a3524', lod, frame=MAR_S); glow(x - 1, x + 1, .07, .09, 2.0, 2.15, FOS)
    striped(M, -9.8, -2.2, .1, 3.2, 3, .6, lod, '#2f6a4a', legs=True); striped(M, 2.2, 9.8, .1, 3.2, 3, .6, lod, '#2f6a4a', legs=True); lod < 2 and [chairset(M, x, 2.1, lod, '#7a5636', '#f4f1e6') for x in (-8, -5, 4.6, 7.8)]
    bx(M, -10.5, 10.5, -12.5, 1.5, 13.4, 13.65, MAR_S); hip(M, -10, 10, -12, 1, 13.65, 2.5, .6, KER); return M
def spititown(lod):
    """A town house of Kalambaka: ochre render, a stone foot, a shop on the corner, an outside balcony and a vine."""
    if lod == 2: return farhouse('spititown-2', 11, 9, 10, '#e8b27a', 2, '#c9902c')
    M = K.Mesh(f'spititown-{lod}'); bx(M, -5.5, 5.5, -9, 0, -2, 9.9, '#e8b27a', skip=('b',)); bx(M, -5.6, 5.6, -9.1, .07, -1, .9, PET); [bx(M, *sorted((s * 5.5, s * 5.1)), 0, .07, .9, 9.9, '#f4ecd8') for s in (-1, 1)]; bx(M, -5.6, 5.6, -9.1, .12, 3.3, 3.55, '#f4ecd8'); bx(M, -5.6, 5.6, -9.1, .12, 6.6, 6.8, '#f4ecd8')
    shopfront(M, -5.2, .6, 0, lod, 9, '#c9902c'); arch(M, 3, 0, 0, 1.5, 2.5, '#3f6f8a', lod, frame='#f4ecd8'); rail(M, -4.8, 4.8, 0, 3.75, 1.15, lod); rail(M, -1.6, 1.6, 0, 6.95, 1.0, lod)
    for z in (3.8, 7): [shut(M, x, 0, z, 1, 2, lod, '#3f6f8a', '#f4ecd8') for x in (-3.4, 0, 3.4)]
    for s in (-1, 1): [bx(M, *sorted((s * 5.5, s * 5.56)), y - .5, y + .5, z, z + 1.5, '#3b4753') for y in (-2.6, -6.2) for z in (4.3, 7.4)]
    bx(M, -6.1, 6.1, -9.6, .6, 9.9, 10.1, '#f4ecd8'); hip(M, -5.5, 5.5, -9, 0, 10.1, 2.2, .6, KER_D); chimney(M, 2.6, -5.5, 11); return M
def plateia(lod):
    """The square's middle: the clock tower, a round fountain, benches under two clipped planes."""
    M = K.Mesh(f'plateia-{lod}'); n = seg(lod, 18, 12, 8); bx(M, -2, 2, -5.5, -1.5, -.5, 1, PET); bx(M, -1.6, 1.6, -5.1, -1.9, 1, 12, '#e6d6b4'); [bx(M, -1.75, 1.75, -5.25, -1.75, z, z + .3, MAR_S) for z in (3.8, 8.2, 11.8)]; arch(M, 0, -1.9, 1, 1.5, 2.3, '#4a3524', lod, frame=MAR_S); cyl_y(M, 0, -1.85, 10, 1.1, .12, '#f7f4ec', n)
    bar(M, (0, -1.72, 10), (0, -1.72, 10.8), .07, '#2a2c30', 4); bar(M, (0, -1.72, 10), (.5, -1.72, 10.2), .08, '#2a2c30', 4); [arch(M, 0, -1.9, z, .8, 1.6, '#3b4753', lod) for z in (5.2,)]
    for s in (-1, 1): [bx(M, s * 1.4 - .25, s * 1.4 + .25, y - .25, y + .25, 12.1, 14.6, '#e6d6b4') for y in (-4.9, -2.1)]
    hip(M, -1.7, 1.7, -5.2, -1.8, 14.6, 1.8, .4, KER); dome(M, 0, -3.5, 12.4, [(.6, 0), (.5, .7), (.2, 1.1), (0, 1.2)], '#b98a3a', 8)
    ring(M, 2.6, 3, -.3, .7, n, MAR, cy=3.2); ring(M, 0, 2.6, .3, .45, n, '#6fa6b4', cy=3.2); cyl(M, 0, 3.2, .4, 1.9, .3, MAR_S, 8); cyl(M, 0, 3.2, 1.7, 1.95, .3, MAR, n, 1.2); cyl(M, 0, 3.2, 1.95, 3, .16, MAR_S, 6); lod < 2 and [bar(M, (math.cos(a) * .2, 3.2 + math.sin(a) * .2, 3), (math.cos(a) * 1.5, 3.2 + math.sin(a) * 1.5, 1.3), .04, '#dcecee', 3) for a in [k * .785 for k in range(8)]]
    for s in (-1, 1): cyl(M, s * 7, 0, -.5, 3.2, .34, '#a39880', seg(lod, 8, 6, 5), .26); R = random.Random(5 + s); [dome(M, s * 7 + math.cos(a) * r, math.sin(a) * r, 2.7 + q, [(1, 0), (2, .9), (1.8, 2.1), (0, 3)], c, seg(lod, 8, 6, 5)) for a, r, q, c in ((0, 0, .9, '#b59a3c'), (1.2, 1.5, 0, '#8d8f3e'), (3.3, 1.6, .2, '#c7a544'), (5.2, 1.5, .1, '#9b8a38'))]; bx(M, s * 7 - 1.1, s * 7 + 1.1, 2.4, 2.9, .4, .5, XY); bx(M, s * 7 - 1.1, s * 7 + 1.1, 2.35, 2.43, .5, 1, XY); [bx(M, s * 7 + u - .06, s * 7 + u + .06, 2.4, 2.9, 0, .4, IRON) for u in (-.9, .9)]
    return M
def pagkoi(lod):
    """Three souvenir stalls at a car park: striped canopies, tables of icons, rugs and kerchiefs on a line, honey jars."""
    M = K.Mesh(f'pagkoi-{lod}'); R = random.Random(6)
    for i, (x, c) in enumerate(((-4.4, '#a5392c'), (0, '#2f66b0'), (4.4, '#c9902c'))):
        [bar(M, (x + u, v, 0), (x + u, v, 2.35), .05, '#e6e0d0', 4) for u in (-1.9, 1.9) for v in (-1.4, 1.1)]; striped(M, x - 2, x + 2, -1.6, 2.9, 1.5, -.0, lod, c); striped(M, x - 2, x + 2, -.1, 2.9, 1.5, .55, lod, c); goods(M, x - .75, .7, lod, R); bx(M, x + .6, x + 1.7, .3, 1.1, 0, .75, XY)
        for k in range((6, 3, 1)[lod]): u = x - 1.7 + 3.4 * (k + .5) / (6, 3, 1)[lod]; w = 3.4 / (6, 3, 1)[lod] * .44; bx(M, u - w, u + w, -1.46, -1.42, .7 + .3 * (k % 2), 2.2, R.choice(('#b5483a', '#2f66b0', '#e0b23a', '#3f7a5a', '#f2ecdc', '#8a3f6a')))
        for k in range((4, 2, 0)[lod]): cyl(M, x + .75 + .25 * k, .8, .75, 1.0, .09, '#d08a2c', 6)
    return M
def poulman(lod):
    """The tour coach."""
    M = NP.basu(lod, '#f1f1ec', '#3f86b8'); M.name = f'poulman-{lod}'; return M
ALL = [naos, proskynitari, taverna, simaia, pithoi, amaxi, amaxib, agrotiko, elies]
KITS = {'thira': [f for f in ALL if f not in (naos, elies)] + [ekklisia, ekklisiab, kampana, mylos, geitonia, geitoniab, kaldera, oia, toichos, ampeli, pezoula, kanava, kantina, limani, gourounes, plio, kaiki, gaidouri, bougainvillea],
        'meteora': ALL + [rocka, rockb, rockc, rockd, rocke, rockf, rockg, mandilas, skalia, megalo, varlaam, rousanou, triada, nikolaos, stefanos, dichty, xoklisi, magazia, xenodochio, spititown, plateia, pagkoi, poulman],
        'olympos': ALL + [katafygio, xoklisi, monidion, pigi, xyla, agriogida, pylon, prionia, archontiko, archontikob, asvesti, asvestib, lithoi, ypostego, rema, xerolithia, sparta, koryfes, mantri, kormoi, moularia],
        'athina': ALL + [periptero, ekklisiab, stadio, akropoli, tymvos, floga, afetiria, lykavittos, megaro, evzonos, taxi, leoforeio, metro, fanari, stili]}


def whitewashed(trim):
    """[polish] Fresh limewash: the surface pass streaks plaster with soot and rain, which is right for a northern town and wrong for walls painted every spring."""
    def f(name, P, N, C, bvh=None):
        C2, TR, b = trim(name, P, N, C, bvh); return C2, TR and [(c, int(st * .16)) if c == 3 else (c, st) for c, st in TR], b
    return f


def rough_rock(trim):
    """[polish] The rocks keep their own colours: the surface pass would lay ashlar joints and soot on them."""
    def f(name, P, N, C, bvh=None): return (C, None, bvh) if any(q in name for q in ('asvesti', 'lithoi', 'rema', 'koryfes', 'sparta')) else trim(name, P, N, C, bvh)
    return f


def smooth_rock(trim):
    """[polish] Meteora's round rocks (three corners of a face with normals of their own) take the render's rain streaks and grain, no joints; the houses as ever."""
    def f(name, P, N, C, bvh=None):
        C2, TR, b = trim(name, P, N, C, bvh)
        if TR is None: return C, None, bvh
        for i in range(0, len(P), 3):
            if (N[i] - N[i + 1]).length + (N[i] - N[i + 2]).length > 1e-4:
                for j in range(3): C2[i + j] = C[i + j]; TR[i + j] = (3, 190)
        return C2, TR, b
    return f


def main():
    global G, FINE
    trim0 = K.trim_pass
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        K.trim_pass = whitewashed(trim0) if kit == 'thira' else rough_rock(trim0) if kit == 'olympos' else smooth_rock(trim0) if kit == 'meteora' else trim0
        assets = {}
        for f in fns:
            lods = []
            for l in range(3):
                far = f in (megalo, varlaam, triada, stefanos); FINE = (1.25, 1.7, 1.)[l] if far else 1.; q = (1, 2, 2)[l] if far else l   # (these four stand 250 m off and more)
                G = K.Mesh('g'); o = f(q).obj(); lods.append(o if isinstance(o, list) else [o])
                if l == 0: g = G
            assets[f'gr_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'gr_{f.__name__}-glow'] = ([g.obj()],)
        G = None
        K.export_lods(f'models/ellada/{kit}.json', assets, scale=50, note=f'The Greece row ({kit}) — tools/blender/ellada/ellada.py')
        if kit == 'meteora':   # (the rocks and small things: the near level to 600 m, then the far one — a draw call less each, a third of the file)
            p = f'models/ellada/{kit}.json'; d = json.load(open(p)); [d['assets'].pop(f'gr_{f.__name__}-lod1', None) for f in fns if f not in (xenodochio, taverna, elies, naos, rockf, rockg)]; json.dump(d, open(p, 'w'), separators=(',', ':'))


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()

"""Colombia's second set: the Blender kits (models/colombia/chicamocha.json, letras.json, cocora.json, cartagena.json: a route loads only its own).
[colombia 2, 17 Dec 2026]

Built on the Morocco, Spain, New Zealand and Italy kits' helpers (kitlib: Z up, metres, real scale, vertex colours, three explicit LODs) and placed by
tools/colombia_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y. Lit parts: `<name>-glow`. The colours are chosen so that
kitlib's trim pass reads render, clay tile, old timber and stone off them (the scenes draw the surface sheet: "placeTrim").

  Everywhere   co_bandera, co_renault (an old small car), co_chiva (a painted country bus), co_camion (a loaded lorry), co_moto2, co_vacas, co_fruta (a fruit stall),
               co_parador (a roadside restaurant), co_mojon (a kilometre post)
  Chicamocha   co_tapia, co_tapiab, co_tapiac (Santander's rammed-earth houses), co_tejar (a tobacco barn), co_cabras, co_condor (two condors wheeling), co_mirador
               (the canyon park's look-out), co_estacion (the cable car's station), co_obleas (a snack stall), co_peña (a sandstone stack), co_iglesiapiedra (Aratoca's
               church, after its type), co_muropiedra (6 m of dry wall), co_puentevia (the river bridge's truss)
  Letras       co_finca, co_fincab (coffee farmhouses), co_elda (a coffee-drying roof), co_cantinas (milk churns on their stand), co_iglesiapadua, co_portadafinca,
               co_fonda, co_letrero (the pass's board), co_antenas, co_establo, co_frailes (a thicket of frailejones), co_derrumbe (a landslip's heap)
  Cocora       co_calle0..co_calle5 (Salento's painted street houses), co_iglesiasalento, co_willys (the valley's jeep), co_caballos, co_truchera, co_guadual (a guadua
               shelter), co_cercaviva, co_puentemadera, co_plaza (the square's kiosk)
  Cartagena    co_reloj (the clock-tower gate), co_castillo (San Felipe, on its mapped outline), co_muralla (12 m of wall), co_garita, co_colonial0..5 (balconied houses),
               co_claver, co_catedral, co_trinidad, co_bovedas, co_torre0..4 (Bocagrande's towers), co_manga0..1 (Manga's republican villas), co_frutera (a fruit seller),
               co_coche (an open tourist carriage, electric), co_lancha, co_velero, co_muelle, co_farol, co_carpas, co_canon, co_macetas (pots of bougainvillea), co_mesas

    python3 tools/blender/colombia/colombia.py [kit ...]        (a Python with the Blender module: pip install bpy)
"""
import json, math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('maghreb', 'southern', 'kaap', 'alpen', 'norge', 'aotearoa', 'ellada', 'nippon', 'espana', 'france', 'italia'): sys.path.insert(0, os.path.join(B, d))
from france import K, bar, bx, cyl, gable, hip, dome, seg, DARK, GLASS, IRON
import espana as ES
import aotearoa as NZ
import norge as NO
import kaap as ZA
import southern as AU
from kaap import poly, disc
from espana import hull

WHT, CREAM, TEJA, TEJA_D, WOOD, WOOD_D = '#f2eee2', '#ece3cc', '#a8603f', '#944e33', '#8a6844', '#553a26'
STONE, STONE_D, STONE_L, CORAL, CORAL_D = '#a3987f', '#85795f', '#b8ad92', '#b9ab8c', '#998a6c'
GREEN, BLUE, RED, YEL, TEAL, ORG, PINK = '#2f6b48', '#2a5f9e', '#b03a2e', '#e6b12e', '#2f8a88', '#d8702c', '#c8407a'
LEAFG, LEAFD, BUG, BUG2, BUG3 = '#5a7f42', '#43682f', '#d8287a', '#e84a92', '#e8622a'
SKIN, SKIN2, LYS, ZINC = '#8a5a3c', '#a8744e', '#ffd794', '#9aa0a2'
PANE = '#3d4c58'
G = None
def glow(*a, **k): G is not None and bx(G, *a, **k)


def win(M, x, Y, z, w, h, c=WHT, lit=False, shut=None, bars=False, s=1):
    """A window on a wall facing s*Y: its frame, a pane (lit or sky), shutters or a projecting grille."""
    a = sorted((Y, Y + s * .05)); bx(M, x - w / 2 - .1, x + w / 2 + .1, *a, z - .1, z + h + .1, c); b = sorted((Y + s * .05, Y + s * .08))
    (glow if lit and G is not None else lambda *q: bx(M, *q))(x - w / 2, x + w / 2, *b, z, z + h, LYS if lit else PANE)
    if shut: [bx(M, *sorted((x + t * (w / 2 + .06), x + t * (w / 2 + .06 + w * .48))), *sorted((Y, Y + s * .1)), z - .05, z + h + .05, shut) for t in (-1, 1)]
    if bars: n = max(3, int(w / .16)); [bar(M, (x - w / 2 + w * k / (n - 1), Y + s * .2, z - .05), (x - w / 2 + w * k / (n - 1), Y + s * .2, z + h + .05), .014, WOOD_D, 4) for k in range(n)]; bx(M, x - w / 2 - .08, x + w / 2 + .08, *sorted((Y, Y + s * .26)), z - .14, z - .05, c); bx(M, x - w / 2 - .08, x + w / 2 + .08, *sorted((Y, Y + s * .26)), z + h + .05, z + h + .14, c)
def door(M, x, Y, w, h, c, frame=WHT, s=1, leafs=2):
    a = sorted((Y, Y + s * .05)); bx(M, x - w / 2 - .14, x + w / 2 + .14, *a, 0, h + .14, frame); b = sorted((Y + s * .05, Y + s * .09)); bx(M, x - w / 2, x + w / 2, *b, 0, h, c)
    for k in range(leafs): cx = x - w / 2 + w * (k + .5) / leafs; [bx(M, cx - w / leafs * .36, cx + w / leafs * .36, *sorted((Y + s * .09, Y + s * .115)), h * u, h * v, c) for u, v in ((.08, .44), (.52, .92))]
def roof(M, x0, x1, y0, y1, z, rise, over, along='x', c=TEJA, wall=WHT, lod=0):
    """A clay-tile roof with its ridge and eaves' ends; lod 0 adds the tiles' runs."""
    gable(M, x0, x1, y0, y1, z, rise, over, c, wall, along)
    if along == 'x': m = (y0 + y1) / 2; bar(M, (x0 - over, m, z + rise + .03), (x1 + over, m, z + rise + .03), .11, TEJA_D, 5)
    else: m = (x0 + x1) / 2; bar(M, (m, y0 - over, z + rise + .03), (m, y1 + over, z + rise + .03), .11, TEJA_D, 5)
    if lod == 0:
        if along == 'x': h = (y1 - y0) / 2 + over; n = int((x1 - x0 + 2 * over) / .55); sl = rise / ((y1 - y0) / 2); [bar(M, (x0 - over + .28 + .55 * k, m, z + rise + .02), (x0 - over + .28 + .55 * k, m + s * h, z + rise + .02 - h * sl), .06, TEJA_D if k % 4 == 0 else c, 3) for k in range(n) for s in (-1, 1)]
        else: h = (x1 - x0) / 2 + over; n = int((y1 - y0 + 2 * over) / .55); sl = rise / ((x1 - x0) / 2); [bar(M, (m, y0 - over + .28 + .55 * k, z + rise + .02), (m + s * h, y0 - over + .28 + .55 * k, z + rise + .02 - h * sl), .06, TEJA_D if k % 4 == 0 else c, 3) for k in range(n) for s in (-1, 1)]
def rail(M, x0, x1, y, z, c, lod, h=.95, side=None):
    """A "chambrana": the coffee country's timber balustrade, a lattice of crossed slats between two rails."""
    bx(M, x0, x1, y - .04, y + .04, z + h - .08, z + h, c); bx(M, x0, x1, y - .03, y + .03, z + .1, z + .17, c); n = max(1, int((x1 - x0) / .62)) if lod < 2 else 0; w = (x1 - x0) / max(1, n)
    for k in range(n): a = x0 + w * k; bx(M, a - .03, a + .03, y - .03, y + .03, z + .1, z + h, c); lod == 0 and [bar(M, (a, y, z + .17), (a + w, y, z + h - .08), .022, c, 3), bar(M, (a + w, y, z + .17), (a, y, z + h - .08), .022, c, 3)]
def pots(M, xs, y, z, n, cols=(BUG, RED, BUG3)): [(cyl(M, x, y, z, z + .28, .15, TEJA, 6, .19), dome(M, x, y, z + .24, [(.1, 0), (.28, .14), (.22, .34), (0, .42)], LEAFG, n), dome(M, x + .08, y + .06, z + .36, [(.06, 0), (.14, .1), (0, .22)], cols[k % len(cols)], 5)) for k, x in enumerate(xs)]
def vine(M, R, x0, x1, y, z0, z1, n, cols=(BUG, BUG2, BUG), s=.34):
    """Bougainvillea tumbling over a wall or a balcony."""
    for k in range(n): x, z = R.uniform(x0, x1), z0 + (z1 - z0) * R.random() ** .7; r = s * R.uniform(.6, 1.2); dome(M, x, y + R.uniform(-.1, .25), z - r * .5, [(r * .6, 0), (r, r * .45), (r * .6, r * .95), (0, r * 1.15)], R.choice(cols) if k % 4 else LEAFG, 5)
def wheel(M, s, x0, x1, y, z, r, n, hub='#c8ccca'):
    """A wheel: its tread, both faces, a hub cap outside."""
    bar(M, (s * x0, y, z), (s * x1, y, z), r, DARK, n)
    for x, f, q, c in ((x1, s, r, DARK), (x0, -s, r, DARK), (x1 + .012, s, r * .52, hub)): P = [(s * x, y + math.cos(math.tau * k / n) * q, z + math.sin(math.tau * k / n) * q) for k in range(n)]; poly(M, P if f > 0 else P[::-1], c)
def person(M, x, y, z, c, hat=None, n=6, skin=SKIN2): ZA.person(M, x, y, z, c, hat, n, skin)


# ---------------------------------------------------------------- everywhere
def renault(lod): M = ES.coche(lod, '#b8453a'); M.name = f'renault-{lod}'; return M
def renaultb(lod): M = ES.coche(lod, '#d8d2c2'); M.name = f'renaultb-{lod}'; return M
def taxi(lod): M = ES.coche(lod, '#f0bc1e'); M.name = f'taxi-{lod}'; bx(M, -.25, .25, -.15, .15, 1.46, 1.62, WHT); return M
def camioneta(lod): M = NZ.ute(lod); M.name = f'camioneta-{lod}'; return M
def bandera(lod):
    """The flag of Colombia on a 9 m pole."""
    M = K.Mesh(f'bandera-{lod}'); cyl(M, 0, 0, 0, 9, .07, WHT, seg(lod, 8, 6, 4), .04); L, H = 3.8, 2.5; n = (14, 8, 4)[lod]; w = lambda x: .26 * math.sin(x * 2) * x / L; z0 = 8.8 - H
    for i in range(n): a, b = L * i / n, L * (i + 1) / n; [poly(M, [(a + .06, w(a), z0 + H * u), (b + .06, w(b), z0 + H * u), (b + .06, w(b), z0 + H * v), (a + .06, w(a), z0 + H * v)], c) for u, v, c in ((.5, 1, '#fcd116'), (.25, .5, '#1f3f93'), (0, .25, '#ce1126'))]
    return M
def mojon(lod): M = K.Mesh(f'mojon-{lod}'); bx(M, -.16, .16, -.1, .1, -.2, .95, WHT); bx(M, -.165, .165, -.105, .105, .62, .8, '#f0bc1e'); bx(M, -.17, .17, -.11, .11, .95, 1.0, '#33383a'); return M
def chiva(lod):
    """A chiva: the painted, open-sided country bus, benches across, sacks and plantains on its roof."""
    M = K.Mesh(f'chiva-{lod}'); n = seg(lod, 12, 8, 6); bx(M, -1.15, 1.15, -4.6, 2.3, .75, 1.35, RED); bx(M, -1.18, 1.18, -4.62, 2.3, 1.0, 1.1, YEL); bx(M, -1.18, 1.18, -4.62, 2.3, .78, .86, BLUE); bx(M, -1.2, 1.2, -4.7, 2.6, 2.75, 2.9, YEL); bx(M, -1.22, 1.22, -4.72, 2.62, 2.66, 2.75, BLUE)
    for y in (-4.5, -3.3, -2.1, -.9, .3, 1.5, 2.25): [bx(M, s * 1.12 - .04, s * 1.12 + .04, y - .05, y + .05, 1.35, 2.7, (YEL, GREEN, RED)[int(y + 5) % 3]) for s in (-1, 1)]
    [bx(M, -1.05, 1.05, y - .25, y + .2, 1.35, 1.75, WOOD) for y in (-3.9, -2.7, -1.5, -.3, .9)]; bx(M, -1.05, 1.05, 2.3, 4.0, .75, 1.65, RED); bx(M, -.9, .9, 4.0, 4.06, .85, 1.5, '#c8ccca'); poly(M, [(-1.05, 2.3, 1.7), (1.05, 2.3, 1.7), (1.05, 2.15, 2.66), (-1.05, 2.15, 2.66)], PANE); bx(M, -1.1, 1.1, 4.05, 4.2, .55, .75, '#8d9294'); [cyl(M, s * .75, 4.02, 1.1, 1.35, .13, '#f6efd0', 7) for s in (-1, 1)]
    if lod < 2:
        for k in range(16): y = -4.4 + .43 * k; [poly(M, [(s * 1.19, y, 1.18), (s * 1.19, y + .2, 1.26), (s * 1.19, y + .4, 1.18), (s * 1.19, y + .2, 1.11)], (GREEN, WHT, BLUE)[k % 3]) for s in (-1, 1)]
    r = random.Random(3)
    for k in range(16 if lod < 2 else 7): x, y = r.uniform(-.8, .8), r.uniform(-4.2, 2); (dome(M, x, y, 2.9, [(.3, 0), (.36, .16), (.2, .36), (0, .42)], r.choice(('#c8b48a', '#b8a070', '#d8c8a0')), 6) if k % 3 else bar(M, (x - .3, y, 3.05), (x + .3, y + .2, 3.1), .17, '#7f9a3a', 5))
    [wheel(M, s, .82, 1.12, y, .48, .48, n, YEL) for y in (-3.3, 3.1) for s in (-1, 1)]; return M
def camion(lod):
    """A lorry with slatted sides, loaded with sacks under a tarpaulin."""
    M = K.Mesh(f'camion-{lod}'); n = seg(lod, 12, 8, 6); bx(M, -1.1, 1.1, 1.5, 3.3, .7, 2.45, '#2f6f9a'); bx(M, -1.0, 1.0, 3.3, 3.7, .7, 1.5, '#2f6f9a'); poly(M, [(-.98, 3.31, 1.55), (.98, 3.31, 1.55), (.98, 3.31, 2.35), (-.98, 3.31, 2.35)], PANE); [bx(M, *sorted((s * 1.1, s * 1.12)), 2.0, 2.9, 1.6, 2.25, PANE) for s in (-1, 1)]; bx(M, -1.2, 1.2, -4.4, 1.3, .9, 1.1, WOOD_D)
    [bx(M, *sorted((s * 1.15, s * 1.2)), -4.4, 1.3, z, z + .16, WOOD) for z in (1.15, 1.45, 1.75, 2.05, 2.35) for s in (-1, 1)]; [bx(M, -1.2, 1.2, y, y + .05, z, z + .16, WOOD) for z in (1.15, 1.45, 1.75, 2.05, 2.35) for y in (-4.4, 1.25)]; P = [(-1.15, 2.4), (-.8, 2.95), (0, 3.15), (.8, 2.95), (1.15, 2.4)]; [poly(M, [(a, -4.35, b), (c, -4.35, d), (c, 1.25, d), (a, 1.25, b)], '#4f6f52') for (a, b), (c, d) in zip(P, P[1:])]
    [wheel(M, s, .8, 1.12, y, .5, .5, n) for y in (-3.4, -2.3, 2.6) for s in (-1, 1)]; bx(M, -1.05, 1.05, 3.7, 3.82, .55, .75, '#8d9294'); return M
def vacas(lod): M = ES.herd('vacas', lod, 6, 1.4, ('#f0ece2', '#e8e0d0', '#2e2a28', '#b88a60'), 8, 14, '#2e2a28', True, .45); return M
def fruta(lod, cloth=('#e0503a', '#f4efe0'), name='fruta'):
    """A roadside fruit stall: a striped awning on poles, crates of pineapples, mangos, papayas and limes, plantains hung from the bar, its keeper."""
    M = K.Mesh(f'{name}-{lod}'); n = seg(lod, 8, 6, 4); r = random.Random(7); [bar(M, (x, y, -.1), (x, y, 2.3 if y > 0 else 2.75), .05, WOOD, 5) for x in (-2.3, 2.3) for y in (-1.3, 1.5)]; m = 12
    for k in range(m): a, b = -2.6 + 5.2 * k / m, -2.6 + 5.2 * (k + 1) / m; poly(M, [(a, 1.9, 2.2), (b, 1.9, 2.2), (b, -1.5, 2.82), (a, -1.5, 2.82)], cloth[k % 2]); poly(M, [(a, 1.9, 2.2), (b, 1.9, 2.2), ((a + b) / 2, 1.9, 1.96)], cloth[k % 2])
    for j, (y, z) in enumerate(((1.25, .55), (.65, .85), (.05, 1.15))): bx(M, -2.1, 2.1, y - .3, y + .3, 0 if j == 0 else z - .35, z, WOOD); [bx(M, x - .02, x + .02, y - .3, y + .3, z, z + .12, WOOD_D) for x in (-2.1, -1.05, 0, 1.05, 2.1)]
    F = ('#f0a32e', '#e8742a', '#8fa23a', '#d84a32', '#f2cc3a', '#6f8a34', '#e8b84a', '#c85a3a', '#7f9a3e', '#f08a3a', '#b8c84a', '#d8923a')
    for j, (y, z) in enumerate(((1.25, .55), (.65, .85), (.05, 1.15))):
        for k in range(4): c = F[(j * 4 + k) % 12]; cx = -1.57 + 1.05 * k; [dome(M, cx + r.uniform(-.38, .38), y + r.uniform(-.2, .2), z + .02 + r.random() * .1, [(.08, 0), (.12, .09), (.07, .2), (0, .23)], c, 5) for _ in range((11, 6, 2)[lod])]
    [dome(M, -1.9 + .42 * k, 1.35, 1.62, [(.04, 0), (.13, .1), (.11, .36), (0, .5)], ('#c8b83a', '#8fa23a')[k % 2], 5) for k in range(10 if lod < 2 else 4)]; person(M, 1.2, -.7, 0, ORG, '#e8dcb8', n); person(M, -1.3, -.8, 0, TEAL, None, n); return M
def obleas(lod): return fruta(lod, ('#2f8a88', '#f4efe0'), 'obleas')
def parador(lod, c=WHT, t=GREEN, name='parador', w=8.5):
    """A roadside restaurant: one long tiled room behind a deep porch on timber posts, plastic tables, hanging flower pots, a smoking wood stove's chimney, a painted board."""
    M = K.Mesh(f'{name}-{lod}'); n = seg(lod, 8, 6, 5); bx(M, -w, w, -5, 1.5, -1.2, 3.1, c); bx(M, -w - .02, w + .02, -5.02, 1.53, -1.2, .75, t); roof(M, -w, w, -5, 5.0, 3.1, 2.2, .7, 'x', TEJA, c, lod); bx(M, -w, w, 1.5, 4.9, -.6, .08, '#a8705a')
    [bx(M, x - .09, x + .09, 4.55, 4.73, 0, 3.05, t) for x in [-w + .2 + (2 * w - .4) * k / 5 for k in range(6)]]; door(M, 0, 1.53, 1.6, 2.3, t); [win(M, x, 1.53, .95, 1.5, 1.1, WHT, k % 2 == 0, t) for k, x in enumerate((-w * .72, -w * .36, w * .36, w * .72))]; rail(M, -w + .2, -1.4, 4.64, 0, t, max(1, lod)); rail(M, 1.4, w - .2, 4.64, 0, t, max(1, lod))
    pots(M, [-w * .85, -w * .5, -w * .18, w * .18, w * .5, w * .85], 4.8, 2.1, 6) if lod < 2 else None
    for x in (-w * .68, -w * .3, w * .3, w * .68): cyl(M, x, 3.1, .7, .75, .5, WHT, n); cyl(M, x, 3.1, .08, .7, .05, WHT, 4); lod < 2 and [(bx(M, x + a - .2, x + a + .2, 3.1 + b - .2, 3.1 + b + .2, .45, .5, RED), bx(M, x + a * 1.25 - .2 * abs(b) - .03, x + a * 1.25 + .2 * abs(b) + .03, 3.1 + b * 1.25 - .2 * abs(a) - .03, 3.1 + b * 1.25 + .2 * abs(a) + .03, .5, .95, RED)) for a, b in ((.8, 0), (-.8, 0), (0, .8), (0, -.8))]
    bx(M, -2.6, 2.6, 5.75, 5.83, 2.75, 3.55, t); bx(M, -2.45, 2.45, 5.83, 5.85, 2.87, 3.43, '#f6e8b8'); bx(M, w - 2, w - 1.2, -4, -3.2, 4.4, 6.3, '#b4643f'); return M


# ---------------------------------------------------------------- the canyon
def tapia(lod, c=WHT, t=GREEN, w=6.2, d=7, name='tapia', L=False):
    """A Santander farmhouse of rammed earth: thick white walls on a stone foot, a low clay roof, few small shuttered windows, a porch on stone-footed posts."""
    M = K.Mesh(f'{name}-{lod}'); bx(M, -w, w, -d / 2, d / 2 - 1.6, -1.5, 3.2, c); bx(M, -w - .08, w + .08, -d / 2 - .08, d / 2 - 1.52, -1.5, .5, STONE); roof(M, -w, w, -d / 2, d / 2 + .6, 3.2, 1.9, .55, 'x', TEJA, c, lod); Y = d / 2 - 1.6
    bx(M, -w, w, Y, d / 2 + .5, -1, .06, '#b07058'); [(bx(M, x - .17, x + .17, d / 2 + .1, d / 2 + .44, -.4, .55, STONE), bx(M, x - .09, x + .09, d / 2 + .18, d / 2 + .36, .55, 2.75, WOOD_D)) for x in (-w + .4, -w / 3, w / 3, w - .4)]
    door(M, -.9, Y, 1.1, 2.1, t); win(M, -w * .62, Y, 1.0, .85, 1.05, WHT, True, t); win(M, w * .5, Y, 1.0, .85, 1.05, WHT, False, t); [bx(M, *sorted((s * w, s * (w + .05))), -.4, .4, 1.3, 2.1, PANE) for s in (-1, 1)]; pots(M, (-w * .85, .4, w * .82), d / 2 + .2, .06, 6)
    if L: bx(M, w - 4, w, -d / 2 - 6, -d / 2, -1.5, 2.9, c); bx(M, w - 4.08, w + .08, -d / 2 - 6.08, -d / 2, -1.5, .5, STONE); roof(M, w - 4, w, -d / 2 - 6, -d / 2 + .5, 2.9, 1.3, .5, 'y', TEJA_D, c, lod)
    bx(M, w * .55, w * .55 + .6, -1.6, -1, 4, 5.6, '#b4643f'); return M
def tapiab(lod): return tapia(lod, '#e8d8a8', BLUE, 5, 6.4, 'tapiab')
def tapiac(lod): return tapia(lod, CREAM, WOOD_D, 7.6, 8, 'tapiac', True)
def tejar(lod):
    """A tobacco-curing barn: tall open bays of round posts, leaves hung in rows, a tiled roof."""
    M = K.Mesh(f'tejar-{lod}'); roof(M, -7, 7, -4, 4, 4.6, 2.6, .8, 'x', TEJA_D, WOOD, lod); [bar(M, (x, y, -.8), (x, y, 4.7), .13, WOOD_D, 6) for x in (-7, -3.5, 0, 3.5, 7) for y in (-4, 4)]; [bar(M, (-7, y, z), (7, y, z), .06, WOOD, 4) for y in (-4, -1.3, 1.3, 4) for z in (2.5, 4.4)]; r = random.Random(4)
    for y in (-2.6, 0, 2.6):
        for k in range((26, 14, 6)[lod]): x = -6.6 + 13.2 * k / (26, 14, 6)[lod]; w = (.22, .4, .9)[lod]; z = r.choice((2.45, 4.3)); poly(M, [(x - w, y, z), (x + w, y, z), (x + w * .5, y + .1, z - 1.2), (x - w * .5, y - .1, z - 1.2)], r.choice(('#8f7a3a', '#a8883e', '#7a6a34', '#6f7a3a')))
    return M
def cabras(lod): M = ES.herd('cabras', lod, 9, .8, ('#8a5a3a', '#2f2823', '#d8c8b0', '#b07a4c'), 5.5, 23, '#2a221c', True, .25); return M
def cabra(lod): M = ES.herd('cabra', lod, 2, .95, ('#e6dccb', '#c08a5a', '#f0e8da', '#a87850'), 1.1, 24, '#2a221c', True, .25); return M   # (two, for a slope: each pair on its own ground)
def condor(lod):
    """Two Andean condors on the wind: black, white collars, fingered wings."""
    M = K.Mesh(f'condor-{lod}')
    for x, y, z, f, tl in ((0, 0, 0, .4, .16), (9, 6, 3.6, 2.2, -.2)):
        a, b = math.cos(f), math.sin(f); P = lambda u, v, w: (x + a * u - b * v, y + b * u + a * v, z + w + v * tl); bar(M, P(-.5, 0, 0), P(.45, 0, .02), .16, '#22201f', 6); bar(M, P(.45, 0, .02), P(.62, 0, 0), .1, '#f2eee6', 5); bar(M, P(.6, 0, 0), P(.78, 0, -.05), .06, '#a8604c', 4)
        for s in (-1, 1):
            poly(M, [P(.28, 0, .04), P(.34, s * .85, .16), P(-.18, s * .85, .14), P(-.28, 0, .03)], '#22201f'); poly(M, [P(.34, s * .85, .16), P(.2, s * 1.35, .2), P(-.2, s * 1.3, .17), P(-.18, s * .85, .14)], '#2c2927'); poly(M, [P(-.02, s * .3, .115), P(-.0, s * 1.2, .205), P(-.18, s * 1.25, .195), P(-.2, s * .3, .105)], '#d8d4ca')
            [poly(M, [P(.2 - .09 * k, s * 1.3, .2), P(.14 - .09 * k, s * 1.3, .2), P(.12 - .12 * k, s * (1.72 - .05 * k), .3), P(.17 - .12 * k, s * (1.74 - .05 * k), .3)], '#22201f') for k in range(4)]
        poly(M, [P(-.45, -.1, 0), P(-.45, .1, 0), P(-.85, .22, 0), P(-.85, -.22, 0)], '#22201f')
    return M
def mirador(lod):
    """The canyon park's look-out: a stepped terrace of ochre stone, a cantilevered deck with a glass rail, a round tiled pavilion, flags."""
    M = K.Mesh(f'mirador-{lod}'); n = seg(lod, 16, 10, 7); O, O_D = '#c29a68', '#a67c50'; bx(M, -13, 13, -9, 3, -4, .5, O); bx(M, -11, 11, -9, 0, .5, 1.1, O_D); bx(M, -9, 9, 3, 9, -.1, .35, '#8d9294'); [bar(M, (x, 3, -4), (x, 8.6, -.1), .16, '#6f7678', 6) for x in (-8, -2.7, 2.7, 8)]
    [bx(M, x - .03, x + .03, 8.9, 8.96, .35, 1.45, '#8d9294') for x in [-9 + 1.5 * k for k in range(13)]]; bx(M, -9, 9, 8.92, 8.95, .5, 1.35, '#9cc0c8'); [bx(M, *sorted((s * 8.97, s * 9.0)), 3, 8.95, .5, 1.35, '#9cc0c8') for s in (-1, 1)]; bx(M, -9.05, 9.05, 8.88, 8.99, 1.4, 1.47, '#c8ccca')
    cyl(M, -5, -4.5, 1.1, 4, 3.2, O, n); [bx(M, -5 + math.cos(a) * 3.2 - .5, -5 + math.cos(a) * 3.2 + .5, -4.5 + math.sin(a) * 3.2 - .5, -4.5 + math.sin(a) * 3.2 + .5, 1.8, 3.1, PANE) for a in (.4, 1.1, 1.9, 2.7)]; cyl(M, -5, -4.5, 4, 5.9, 4.1, TEJA, n, .25); [bar(M, (4 + 2.6 * k, -5, 1.1), (4 + 2.6 * k, -5, 7.2), .05, WHT, 5) for k in range(3)]
    [poly(M, [(4 + 2.6 * k, -5, z), (5.7 + 2.6 * k, -4.85, z), (5.7 + 2.6 * k, -4.85, z + h), (4 + 2.6 * k, -5, z + h)], c) for k in range(3) for z, h, c in (((6.4, .6, '#fcd116'), (6.1, .3, '#1f3f93'), (5.8, .3, '#ce1126')) if k != 1 else ((5.8, .6, '#e6c12e'), (6.4, .6, GREEN)))]
    for k, (x, y) in enumerate(((-7, 6), (-2.5, 7.6), (1, 7.4), (5.5, 6.5), (6.3, 7.7))): person(M, x, y, .35, (RED, TEAL, YEL, WHT, BLUE)[k], '#e8dcb8' if k % 2 else None, 6)
    return M
def estacion(lod):
    """The cable car's upper station: a swept white roof over the bull wheel, a red cabin at the platform, ticket windows."""
    M = K.Mesh(f'estacion-{lod}'); n = seg(lod, 14, 9, 6); bx(M, -8, 8, -11, 8, -5, .4, '#a8a196'); P = [(-11.5, 5.2), (-7, 7.4), (0, 8.4), (7, 7.4), (11.5, 5.2)]; [poly(M, [(a, -12, b), (c, -12, d), (c, 10, d - .5), (a, 10, b - .5)], WHT) for (a, b), (c, d) in zip(P, P[1:])]; [bar(M, (x, y, .4), (x * 1.25, y, 6.4), .2, '#6f7678', 6) for x in (-7, 7) for y in (-9, 0, 7)]
    cyl(M, 0, -3, 5.0, 5.35, 2.8, '#8f3a2e', n); cyl(M, 0, -3, 5.35, 6.9, .4, '#6f7678', 8); bx(M, 2.0, 3.9, 2, 4, .7, 2.8, RED); bx(M, 1.97, 3.93, 1.97, 4.03, 1.6, 2.4, PANE); bar(M, (2.95, 3, 2.8), (2.95, 3, 5.1), .06, '#55595e', 5); bx(M, -7, -1, -10.5, -5, .4, 3.6, CREAM); [win(M, x, -5, 1.4, 1.1, 1.1, WHT, True) for x in (-6, -4, -2)]; return M
def pena(lod):
    """A weathered sandstone stack of the canyon's rim: hard ledges standing out over soft, undercut bands, its plan broken by joints."""
    M = K.Mesh(f'pena-{lod}'); r = random.Random(12); n = seg(lod, 15, 10, 6)
    for x, y, s, h in ((0, 0, 4.2, 13), (5.5, 2.5, 2.8, 8), (-5, 1.5, 3.2, 9.5), (1.5, -4.5, 3, 6)):
        N_ = [1 + .2 * math.sin(2 * 6.283 * t / n + x) + .13 * math.sin(5 * 6.283 * t / n + y) + r.uniform(-.1, .1) for t in range(n)]; z = -3; k = 0; lx = ly = 0
        ring = lambda w, z, j: [(x + lx + math.cos(6.283 * t / n) * w * N_[t] * (1 + j * r.uniform(-1, 1)), y + ly + math.sin(6.283 * t / n) * w * N_[t] * (1 + j * r.uniform(-1, 1)), z + r.uniform(-.07, .07)) for t in range(n)]
        while z < h:
            hard = k % 2 == 0; t = r.uniform(.7, 1.3) if hard else r.uniform(1.2, 2.2); w = s * (1 - .4 * (z + 3) / (h + 3)) * (1.1 if hard else .9); c = r.choice(('#c98d62', '#d0a276', '#c48a5c') if hard else ('#b8764e', '#a8663f', '#b06e48'))
            A, B = ring(w * (1 if hard else 1.04), z, .05), ring(w * (.95 if hard else .97), min(z + t, h + .6), .05); [poly(M, [A[q], A[(q + 1) % n], B[(q + 1) % n], B[q]], c) for q in range(n)]; poly(M, B, '#d8b088' if hard else c); poly(M, A[::-1], '#8a5236'); z += t; k += 1; lx += r.uniform(-.15, .15); ly += r.uniform(-.15, .15)
    for q in range((9, 5, 2)[lod]): a = r.uniform(0, 6.28); d = r.uniform(5, 9); s = r.uniform(.5, 1.4); dome(M, math.cos(a) * d, math.sin(a) * d, -.5, [(s, 0), (s * 1.05, s * .5), (s * .6, s * .95), (0, s * 1.05)], r.choice(('#b8764e', '#c98d62', '#a8663f')), 5)
    return M
def iglesiapiedra(lod):
    """A stone parish church of Santander: honey sandstone, two square belfries, a round-arched door, a tiled nave behind. (After the region's type.)"""
    M = K.Mesh(f'iglesiapiedra-{lod}'); C, D, L = '#c2a678', '#a68a60', '#d4bb92'; bx(M, -6.5, 6.5, -30, 0, -1.5, 9, C); roof(M, -6.5, 6.5, -30, 0, 9, 3.6, .6, 'y', TEJA, C, lod); flanks(M, 6.5, -29.4, -5.6, 9, C, L, lod, 2); bx(M, -10, 10, -5, 1, -1.5, 1, D)
    for s in (-1, 1): bx(M, *sorted((s * 5.2, s * 9.8)), -4.6, .6, -1.5, 13.5, C); bx(M, *sorted((s * 5, s * 10)), -4.8, .8, 13.5, 14, L); bx(M, *sorted((s * 5.6, s * 9.4)), -4.2, .2, 14, 18.5, C); bx(M, *sorted((s * 5.3, s * 9.7)), -4.5, .5, 18.5, 18.9, L); dome(M, s * 7.5, -2, 18.9, [(2.1, 0), (1.9, 1.0), (1.2, 2.0), (.3, 2.7), (.18, 3.6), (0, 4.4)], '#b89a6c', seg(lod, 12, 8, 6)); [ZA_arch(M, s * 7.5, y, 15, 1.5, 2.6, DARK, t) for y, t in ((.22, 1), (-4.22, -1))]; win(M, s * 7.5, .62, 5, .9, 1.8, L)
    bx(M, -5.2, 5.2, -.4, .35, 9, 11.4, C); poly(M, [(-5.2, .36, 11.4), (5.2, .36, 11.4), (0, .36, 14.6)], C); bx(M, -.18, .18, -.1, .1, 14.6, 16.6, L); bx(M, -.7, .7, -.1, .1, 15.6, 15.9, L); ZA_arch(M, 0, .38, 0, 2.8, 5.2, WOOD_D, 1, L); disc(M, 0, .42, 8.4, 1.25, L, 14); disc(M, 0, .45, 8.4, 1.0, '#3f5f7a', 14); [bx(M, s * 3.4 - .25, s * 3.4 + .25, .35, .75, 0, 9, L) for s in (-1, 1)]; return M
def ZA_arch(M, x, y, z, w, h, c, s=1, frame=None, n=8):
    """A round-headed opening on a wall facing s*Y; frame: its surround."""
    r = w / 2
    for k, (rr, cc, o) in enumerate(((r + .25, frame, .0), (r, c, .04)) if frame else ((r, c, 0),)): P = [(x - rr, y + s * o, z)] + [(x - math.cos(math.pi * t / n) * rr, y + s * o, z + h - r + math.sin(math.pi * t / n) * rr) for t in range(n + 1)] + [(x + rr, y + s * o, z)]; poly(M, P, cc)
def muropiedra(lod): M = K.Mesh(f'muropiedra-{lod}'); r = random.Random(5); n = (11, 7, 3)[lod]; [bx(M, -3.05 + 6.1 * k / n, -3.05 + 6.1 * (k + 1) / n, -.3 - r.random() * .06, .3 + r.random() * .06, -.8 + .55 * j, -.25 + .55 * j + r.random() * .06, r.choice(('#b89468', '#a8835a', '#c4a27a', '#9c7850'))) for k in range(n) for j in range(3)]; return M
def toro(lod):
    """A stall of clay pots and woven-fique bags by the road."""
    M = fruta(lod, ('#8a5a34', '#f0e2c0'), 'toro'); [dome(M, -3.4 + .5 * (k % 3), .4 + .55 * (k // 3), 0, [(.14, 0), (.26, .2), (.2, .44), (.1, .52), (.14, .6)], ('#b4583a', '#a04c30', '#c06a46')[k % 3], 7) for k in range(6)]; return M


# ---------------------------------------------------------------- the coffee country and the high pastures
def finca(lod, c=WHT, t=RED, t2=YEL, w=8, name='finca'):
    """A coffee farmhouse: two storeys of white bahareque, a timber gallery all along the upper floor, its doors and lattice rail painted, flower pots hung from the eaves."""
    M = K.Mesh(f'{name}-{lod}'); bx(M, -w, w, -4.5, 2, -2.2, 2.7, c); bx(M, -w, w, -4.5, 2, 2.7, 5.4, c); bx(M, -w - .03, w + .03, -4.53, 2.03, -2.2, .7, t); bx(M, -w - .1, w + .1, -4.6, 4.1, 2.62, 2.8, WOOD_D); hip(M, -w, w, -4.5, 4, 5.4, 2.5, .8, TEJA)
    if lod == 0: [bar(M, (x, 4.8, 5.4), (x * .62 if abs(x) > w - 4.2 else x, .3, 7.55), .055, TEJA_D, 3) for x in [-w + .5 + .6 * k for k in range(int(2 * w / .6))]]
    P = [-w + .1 + (2 * w - .2) * k / 6 for k in range(7)]; [bx(M, x - .08, x + .08, 3.85, 4.01, -.4, 5.4, t) for x in P]; rail(M, -w, w, 3.93, 2.8, t2, lod); bx(M, -w, w, 2, 4.1, -2.2, .04, '#a8705a')
    for k in range(5): x = -w * .8 + w * .4 * k; (door(M, x, 2.03, 1, 2.2, t) if k in (1, 3) else win(M, x, 2.03, .95, .95, 1.2, WHT, k == 2, t)); z = 2.8; bx(M, x - .6, x + .6, 2.0, 2.06, z, z + 2.3, WHT); bx(M, x - .48, x + .48, 2.06, 2.1, z, z + 2.15, t); k % 2 == 0 and glow(x - .3, x + .3, 2.1, 2.12, z + 1.3, z + 2.0, LYS)
    [bx(M, *sorted((s * w, s * (w + .05))), y - .45, y + .45, z, z + 1.1, PANE) for s in (-1, 1) for y, z in ((-2.5, 1), (0, 1), (-2.5, 3.6), (0, 3.6))]; pots(M, [x + .65 for x in P[:-1]], 3.95, 4.55, 6, (RED, BUG2, '#f4efe0')) if lod < 2 else None; return M
def fincab(lod): return finca(lod, '#f4efe0', GREEN, '#e8e0c8', 6.6, 'fincab')
def fincac(lod): return finca(lod, '#f2ead2', BLUE, '#e6b12e', 7.2, 'fincac')
def elda(lod):
    """A coffee-drying loft: a low store whose tin roof rolls back on rails, the beans spread golden in the sun."""
    M = K.Mesh(f'elda-{lod}'); bx(M, -5, 5, -3.5, 3.5, -1.2, 2.5, WHT); bx(M, -5.03, 5.03, -3.53, 3.53, -1.2, .6, GREEN); bx(M, -5.2, 5.2, -3.7, 3.7, 2.5, 2.65, WOOD_D); bx(M, -4.9, 4.9, -3.4, 3.4, 2.65, 2.72, '#c8a058'); gable(M, -4.9, 4.9, -3.4, 3.4, 3.0, 1.1, .2, ZINC, ZINC, 'x'); [bx(M, -5, 10.5, y - .06, y + .06, 2.85, 3.0, WOOD_D) for y in (-3.5, 3.5)]; [bar(M, (10.2, y, -1), (10.2, y, 2.9), .1, WOOD_D, 5) for y in (-3.5, 3.5)]; door(M, -2, 3.53, 1.2, 2, GREEN); win(M, 2, 3.53, 1, 1, 1, WHT, False, GREEN); return M
def cantinas(lod):
    """Milk churns waiting on their roadside stand under a little roof."""
    M = K.Mesh(f'cantinas-{lod}'); n = seg(lod, 10, 7, 5); bx(M, -1.5, 1.5, -.6, .6, .7, .8, WOOD); [bar(M, (x, y, -.2), (x, y, 2.2), .05, WOOD_D, 4) for x in (-1.45, 1.45) for y in (-.55, .55)]; poly(M, [(-1.8, -.9, 2.15), (1.8, -.9, 2.15), (1.8, .9, 2.5), (-1.8, .9, 2.5)], ZINC); [dome(M, -1.1 + .55 * k, .05 * (k % 2), .8, [(.17, 0), (.19, .42), (.1, .55), (.12, .62), (0, .68)], ('#c8ccd0', '#b8bcc0')[k % 2], n) for k in range(5)]; return M
def iglesiapadua(lod, c=WHT, t='#4f7f9a', name='iglesiapadua', tw=1):
    """A village church of the cordillera: a white gabled front, a single belfry with a pointed cap, a tiled nave."""
    M = K.Mesh(f'{name}-{lod}'); bx(M, -5, 5, -22, 0, -1.5, 7, c); roof(M, -5, 5, -22, -.3, 7, 3.2, .5, 'y', TEJA, c, lod); flanks(M, 5, -21.4, -1.2, 7, c, t, lod, 2); bx(M, -5.4, 5.4, -.4, .4, -1.5, 8, c); poly(M, [(-5.4, .4, 8), (5.4, .4, 8), (0, .4, 12)], c); poly(M, [(-5.4, -.4, 8), (5.4, -.4, 8), (0, -.4, 12)], c); [bx(M, x - .28, x + .28, .4, .62, 0, 8, t) for x in (-5.1, -2.2, 2.2, 5.1)]; bx(M, -5.5, 5.5, .4, .7, 7.8, 8.15, t)
    X = [0] if tw == 1 else [-4, 4]
    for x in X: bx(M, x - 1.7, x + 1.7, -3, .5, 8, 15.5, c); bx(M, x - 1.9, x + 1.9, -3.2, .7, 15.5, 15.9, t); [ZA_arch(M, x, y, 12, 1.3, 2.6, DARK, s) for y, s in ((.52, 1), (-3.02, -1))]; cyl(M, x, -1.25, 15.9, 21, 2.2, t, 4 if lod == 2 else 8, .06); bx(M, x - .06, x + .06, -1.31, -1.19, 21, 22.6, '#e8e2d0'); bx(M, x - .45, x + .45, -1.3, -1.2, 21.8, 21.95, '#e8e2d0')
    ZA_arch(M, 0, .42, 0, 2.2, 4.4, WOOD_D, 1, t); [ZA_arch(M, x, .42, 2.6, 1.1, 2.8, '#3f5f7a', 1, t) for x in (-3.6, 3.6)]; disc(M, 0, .45, 6.4, .85, t, 12); disc(M, 0, .48, 6.4, .68, '#3f5f7a', 12); bx(M, -4, 4, .4, 3, -1.5, 0, '#a8a196'); bx(M, -3.6, 3.6, 3, 4, -1.5, -.2, '#a8a196'); return M
def fonda(lod): return parador(lod, '#f2ead2', RED, 'fonda', 7)
def paradorb(lod): return parador(lod, WHT, BLUE, 'paradorb', 10)
def letrero(lod):
    """The pass's board: a brown panel on two posts over a stone foot, stickers on its edge."""
    M = K.Mesh(f'letrero-{lod}'); bx(M, -3, 3, -.5, .5, -.4, .5, '#8a857c'); [bx(M, x - .1, x + .1, -.1, .1, .5, 3.9, '#6f7678') for x in (-2.3, 2.3)]; bx(M, -2.8, 2.8, -.06, .06, 1.9, 4.0, '#6b4426'); [bx(M, -2.65, 2.65, *sorted((s * .06, s * .07)), a, b, '#f4efe2') for s in (-1, 1) for a, b in ((2.0, 2.05), (3.85, 3.9))]; return M
def antenas(lod): M = K.Mesh(f'antenas-{lod}'); [[bar(M, (x + a, b, 0), (x, 0, h), .07, c, 4) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, h, c in ((0, 26, '#c8483a'), (7, 18, '#d8d4ca'))]; [[bar(M, (x - 1 + z / h, s * (1 - z / h), z), (x + 1 - z / h, s * (1 - z / h), z + h / 9), .03, '#d8d4ca', 3) for s in (-1, 1)] for x, h in ((0, 26), (7, 18)) for z in [h * k / 9 for k in range(8)] if lod < 2]; [disc(M, 0, .5, z, .8, '#e8e6e0', 9) for z in (15, 19)]; bx(M, 2, 5, -4, -1, -.5, 2.6, '#c8c4b8'); return M
def establo(lod): M = K.Mesh(f'establo-{lod}'); gable(M, -7, 7, -4, 4, 3, 1.6, .7, ZINC, WOOD, 'x'); [bar(M, (x, y, -.8), (x, y, 3.1), .1, WOOD_D, 5) for x in (-6.8, -2.3, 2.3, 6.8) for y in (-3.9, 3.9)]; [bx(M, -6.8, 6.8, y - .04, y + .04, z, z + .16, WOOD) for y in (-3.9,) for z in (.3, .7, 1.1, 1.5, 1.9)]; bx(M, 2.3, 6.8, -3.9, 3.9, -.8, 2.2, '#c8bfae'); bx(M, -6, 1.5, -3, -2, 0, .6, WOOD); return M
def derrumbe(lod): M = K.Mesh(f'derrumbe-{lod}'); r = random.Random(9); [dome(M, r.gauss(0, 2.4), r.uniform(-1.6, 1.2), -.2, [(s * 1.1, 0), (s, s * .5), (s * .5, s * .9), (0, s)], r.choice(('#8a7560', '#7a6a58', '#9c8468', '#6f665c')), 6) for s in [r.uniform(.2, 1) for _ in range((30, 16, 7)[lod])]]; return M


# ---------------------------------------------------------------- Salento and Cocora
CALLE = (((WHT, BLUE, YEL), 1, 5.0), ((WHT, RED, GREEN), 2, 4.6), (('#f4ead0', GREEN, ORG), 1, 6.0), ((WHT, '#7a3f8a', YEL), 2, 5.4), (('#f2f0e6', TEAL, RED), 1, 4.4), ((WHT, ORG, BLUE), 2, 6.2))
# [polish] Santander's hill towns (Aratoca, Pescadero): the same street house in white and cream over a sandstone foot, green, brown or blue timber, plain white frames
SOLAR = (((WHT, GREEN, '#f4efe0'), 1, 5.4), ((CREAM, WOOD_D, WHT), 2, 5.0), ((WHT, BLUE, '#e8e0cc'), 1, 4.6), ((WHT, GREEN, '#e0d4b8'), 2, 6.2), (('#e8d2a0', '#6b3a26', WHT), 1, 5.8))
def solar(k): f = calle(k, SOLAR, 'solar', STONE); f.__name__ = f'solar{k}'; return f
def calle(k, CALLE=CALLE, nm='calle', foot=None):
    def f(lod):
        """A street house of Salento: white bahareque, its skirting, doors, shutters and balcony each painted a different bright colour, under wide eaves."""
        (c, t, u), fl, w = CALLE[k]; M = K.Mesh(f'{nm}{k}-{lod}'); H = 3.3 * fl; bx(M, -w, w, -9, 0, -2.6, H, c); bx(M, -w - .02, w + .02, -9.02, .03, -2.6, .85, foot or t); bx(M, -w - .03, w + .03, 0, .05, .85, .95, u); roof(M, -w, w, -9, 0, H, 2.3, .9, 'x', TEJA, c, lod); m = 3 if w < 5.6 else 4; st = 2 * w / m
        for i in range(m):
            x = -w + st * (i + .5); bx(M, x - .72, x + .72, .0, .07, 0, 2.62, u); bx(M, x - .56, x + .56, .07, .11, 0, 2.46, t); [bx(M, x + s * .28 - .2, x + s * .28 + .2, .11, .135, a, b, u) for s in (-1, 1) for a, b in ((.25, 1.0), (1.2, 1.75))]; i % 2 == 0 and glow(x - .44, x + .44, .12, .14, 1.85, 2.35, LYS)
            if fl == 2: z = 3.35; bx(M, x - .7, x + .7, .0, .07, z, z + 2.5, u); bx(M, x - .54, x + .54, .07, .11, z, z + 2.34, t); i % 2 and glow(x - .4, x + .4, .11, .13, z + 1.4, z + 2.1, LYS)
        if fl == 2: bx(M, -w, w, 0, 1.25, 3.2, 3.34, WOOD_D); rail(M, -w + .05, w - .05, 1.18, 3.34, u, lod); [bx(M, x - .07, x + .07, 1.1, 1.24, 3.34, H + .1, t) for x in (-w + .1, -w / 3, w / 3, w - .1)]; [bar(M, (x, 0, 2.7), (x, 1.15, 3.2), .05, WOOD_D, 4) for x in (-w + .1, -w / 3, w / 3, w - .1)]; pots(M, [-w * .8, -w * .4, 0, w * .4, w * .8], 1.4, 3.75, 6)
        else: pots(M, (-w * .92, -w + st, w - st), .25, 1.9, 6)
        bx(M, -w + .3, w - .3, .0, 1.5, -1.6, .0, '#a8a196'); return M
    f.__name__ = f'calle{k}'; return f
def iglesiasalento(lod): return iglesiapadua(lod, WHT, '#8a4a38', 'iglesiasalento', 1)
def willys(lod, c='#b8342a', name='willys', load=True):
    """The coffee country's Willys jeep: flat wings, round lamps, a canvas top, sacks, plantains and a rider on the back step."""
    M = K.Mesh(f'{name}-{lod}'); n = seg(lod, 12, 8, 6); bx(M, -.72, .72, -1.7, .55, .55, 1.12, c); bx(M, -.55, .55, .55, 1.65, .6, 1.12, c); [bx(M, *sorted((s * .55, s * .8)), .6, 1.62, .78, .86, c) for s in (-1, 1)]; [bx(M, x - .025, x + .025, 1.65, 1.67, .68, 1.0, DARK) for x in (-.24, -.12, 0, .12, .24)]; [disc(M, s * .42, 1.67, .9, .11, '#f6efd0', 9) for s in (-1, 1)]; bx(M, -.8, .8, 1.68, 1.78, .5, .62, '#8d9294')
    poly(M, [(-.68, .52, 1.12), (.68, .52, 1.12), (.66, .4, 1.62), (-.66, .4, 1.62)], PANE); [bar(M, (s * .7, y, 1.1), (s * .68, y * .98, 1.85), .025, '#33383a', 4) for s in (-1, 1) for y in (.4, -.6, -1.65)]; poly(M, [(-.78, .5, 1.84), (.78, .5, 1.84), (.78, -1.72, 1.84), (-.78, -1.72, 1.84)], '#b8a67c'); [bx(M, *sorted((s * .76, s * .79)), -1.72, .5, 1.7, 1.86, '#a8966c') for s in (-1, 1)]
    for y in (-1.15, 1.1): [wheel(M, s, .58, .84, y, .36, .37, n, '#e8e2d0') for s in (-1, 1)]
    if load: r = random.Random(2); [dome(M, r.uniform(-.5, .5), r.uniform(-1.5, .2), 1.86, [(.26, 0), (.3, .14), (.16, .32), (0, .36)], r.choice(('#c8b48a', '#d8c8a0', '#b8a070')), 6) for _ in range(7 if lod < 2 else 3)]; [bar(M, (x, -1.9, 2.05), (x + .1, -1.2, 2.2), .13, '#7f9a3a', 5) for x in (-.3, .2)]
    bar(M, (0, -1.72, .85), (0, -1.9, .85), .33, DARK, n); poly(M, [(math.cos(math.tau * k / n) * .33, -1.9, .85 + math.sin(math.tau * k / n) * .33) for k in range(n)], '#2c3032'); person(M, .2, .05, .42, WHT, '#e8dcb8', 6); return M
def willysb(lod): return willys(lod, '#2f6f9a', 'willysb', False)
def willysc(lod): return willys(lod, '#4f7a3e', 'willysc', True)
def caballos(lod):
    """Saddled horses at a rail, waiting for riders up to the palms."""
    M = K.Mesh(f'caballos-{lod}'); n = seg(lod, 9, 7, 5); [bar(M, (x, 1.6, -.2), (x, 1.6, 1.15), .07, WOOD_D, 5) for x in (-3.6, 0, 3.6)]; bar(M, (-3.8, 1.6, 1.05), (3.8, 1.6, 1.05), .06, WOOD, 5)
    for k, c in enumerate(('#6a4430', '#a8744a', '#3a2c24', '#d8cdb8')):
        x = -3 + 2 * k; bar(M, (x, -1.0, 1.15), (x, .35, 1.18), .31, c, n); bar(M, (x, .3, 1.25), (x, .85, 1.75), .17, c, n); bar(M, (x, .8, 1.78), (x, 1.25, 1.5), .13, c, n); [bar(M, (x + s * .15, y, 1.0), (x + s * .15, y, 0), .07, c, 4) for s in (-1, 1) for y in (-.85, .25)]; bar(M, (x, -1.25, 1.3), (x, -1.4, .6), .07, '#2a221c', 4); bar(M, (x, .28, 1.5), (x, .85, 1.95), .05, '#2a221c', 4); bx(M, x - .34, x + .34, -.65, .05, 1.3, 1.5, (RED, BLUE, YEL, TEAL)[k]); bx(M, x - .2, x + .2, -.55, -.05, 1.5, 1.6, WOOD_D)
    person(M, 4.6, .6, 0, WHT, '#e8dcb8', n); return M
def truchera(lod): return parador(lod, '#f4ead0', ORG, 'truchera', 9)
def guadual(lod):
    """A guadua shelter: bundled bamboo columns branching up to a wide thatch, a counter, stools."""
    M = K.Mesh(f'guadual-{lod}'); n = seg(lod, 12, 8, 6); C = '#b8a458'
    for a in range(6): t = math.tau * a / 6; x, y = math.cos(t) * 3, math.sin(t) * 3; [bar(M, (x + .1 * u, y + .1 * v, -.3), (x * (1 + .35 * u), y * (1 + .35 * v), 3.2), .07, C, 5) for u, v in ((0, 0), (1, 1), (-1, -1))]
    cyl(M, 0, 0, 2.9, 6, 5.2, '#a08a50', n, .3); cyl(M, 0, 0, 2.78, 2.9, 5.25, '#8a7644', n); cyl(M, 0, 0, 0, 1.05, 1.5, WOOD, n); cyl(M, 0, 0, 1.05, 1.12, 1.75, WOOD_D, n); [cyl(M, math.cos(t) * 2.3, math.sin(t) * 2.3, 0, .62, .18, WOOD, 6) for t in (.3, 1.3, 2.4, 3.5, 4.6, 5.6)]; return M
def cercaviva(lod): M = K.Mesh(f'cercaviva-{lod}'); [bar(M, (x, 0, -.3), (x + .04, 0, 1.35), .06, '#8a7a64', 5) for x in (-3, -1, 1, 3)]; [bar(M, (-3.05, 0, z), (3.05, 0, z), .012, '#6f7678', 3) for z in (.4, .75, 1.1)]; return M
def portadafinca(lod): M = K.Mesh(f'portadafinca-{lod}'); [bx(M, s * 2.6 - .3, s * 2.6 + .3, -.3, .3, -.5, 3.3, WHT) for s in (-1, 1)]; gable(M, -3.1, 3.1, -.6, .6, 3.3, .7, .25, TEJA, WHT, 'x'); bx(M, -2.2, 2.2, -.06, .06, 2.65, 3.15, WOOD_D); [bx(M, -2.2, 2.2, -.04, .04, z, z + .1, WHT) for z in (.3, .65, 1.0, 1.35)]; bar(M, (-2.2, 0, .3), (2.2, 0, 1.4), .04, WHT, 4); return M
def plaza(lod):
    """A village square's kiosk: an octagon on a stone step, turned posts, a tiled cap, benches round it."""
    M = K.Mesh(f'plaza-{lod}'); cyl(M, 0, 0, -.5, .6, 3.6, '#a8a196', 8); [cyl(M, math.cos(math.tau * k / 8) * 3, math.sin(math.tau * k / 8) * 3, .6, 3.6, .09, GREEN, 6) for k in range(8)]; cyl(M, 0, 0, 3.6, 5.2, 3.9, TEJA, 8, .3); dome(M, 0, 0, 5.2, [(.3, 0), (.36, .3), (.1, .7), (0, 1.1)], GREEN, 8); [bx(M, *sorted((s * 5.2, s * 5.8)), -1, 1, .4, .5, WOOD) for s in (-1, 1)]; return M


# ---------------------------------------------------------------- Cartagena
OCRE, OCRE_D, TRIMW = '#e0a83e', '#c08a2e', '#f4ecd8'
def reloj(lod):
    """The clock-tower gate: fifty metres of ochre wall with three round gates, pilasters and a white cornice, a tower of two stages over the middle one, its clock on four faces, a ribbed spire."""
    M = K.Mesh(f'reloj-{lod}'); n = (14, 9, 5)[lod]; C, W = OCRE, TRIMW; D = 7.5
    for x0, x1 in ((-25, -9.6), (-5.4, -2.3), (2.3, 5.4), (9.6, 25)): bx(M, x0, x1, -D, D, -1, 8, C)
    for cx, w, zs in ((0, 4.6, 3.4), (-7.5, 4.2, 3.0), (7.5, 4.2, 3.0)):
        r = w / 2; P = [(cx - r * math.cos(math.pi * t / n), zs + r * math.sin(math.pi * t / n)) for t in range(n + 1)]
        for (a, b), (c, d) in zip(P, P[1:]):
            M.quad((a, -D, b), (a, D, b), (c, D, d), (c, -D, d), '#c8b48a')   # (the vault)
            for s in (-1, 1): poly(M, [(a, s * D, b), (c, s * D, d), (c, s * D, 8), (a, s * D, 8)], C)
        M.quad((cx - r, -D, 8), (cx + r, -D, 8), (cx + r, D, 8), (cx - r, D, 8), C)
        for s in (-1, 1):
            for q in (-1, 1): bx(M, *sorted((cx + q * r, cx + q * (r + .5))), *sorted((s * D, s * (D + .22))), 0, zs, W)
            Q = [(cx - (r + .5) * math.cos(math.pi * t / n), zs + (r + .5) * math.sin(math.pi * t / n)) for t in range(n + 1)]; [poly(M, [(a[0], s * (D + .22), a[1]), (b[0], s * (D + .22), b[1]), (d[0], s * (D + .22), d[1]), (c[0], s * (D + .22), c[1])], W) for a, b, c, d in zip(P, P[1:], Q, Q[1:])]
    for s in (-1, 1):
        bx(M, -25.2, 25.2, *sorted((s * D, s * (D + .4))), 7.6, 8.2, W); bx(M, -25, 25, *sorted((s * (D - .6), s * D)), 8.2, 9.2, C); bx(M, -25.1, 25.1, *sorted((s * (D - .7), s * (D + .1))), 9.2, 9.4, W); [bx(M, x - .35, x + .35, *sorted((s * D, s * (D + .25))), 0, 7.6, W) for x in (-24, -19, -14.5, -10.4, 10.4, 14.5, 19, 24)]; [bx(M, x - .5, x + .5, *sorted((s * D, s * (D + .3))), 9.4, 10.4, W) for x in (-24, -14.5, -3.6, 3.6, 14.5, 24)]
        [ZA_arch(M, x, s * (D + .02), 1.2, 1.5, 3.2, '#6a4a34', s, W) for x in (-21.5, -17, -12.4, 12.4, 17, 21.5)]
    bx(M, -3.6, 3.6, -4.2, 4.2, 8, 13.5, C); bx(M, -4, 4, -4.6, 4.6, 13.5, 14.1, W); bx(M, -3, 3, -3.4, 3.4, 14.1, 20.6, C); bx(M, -3.4, 3.4, -3.8, 3.8, 20.6, 21.2, W); [bx(M, a * 3.2 - .4, a * 3.2 + .4, b * 3.8 - .4, b * 3.8 + .4, 8, 13.5, W) for a in (-1, 1) for b in (-1, 1)]; [bx(M, a * 2.7 - .32, a * 2.7 + .32, b * 3.1 - .32, b * 3.1 + .32, 14.1, 20.6, W) for a in (-1, 1) for b in (-1, 1)]
    cyl(M, 0, 0, 21.2, 23.4, 2.6, C, 8); cyl(M, 0, 0, 23.4, 23.8, 2.9, W, 8); cyl(M, 0, 0, 23.8, 30, 2.5, C, 8, .25); dome(M, 0, 0, 30, [(.3, 0), (.36, .3), (.1, .8), (.06, 2), (0, 2.4)], W, 6)
    for s in (-1, 1):
        ZA_arch(M, 0, s * 4.24, 9, 1.8, 3.4, '#6a4a34', s, W); T = G if G is not None else M; poly(T, [(math.cos(math.tau * k / 18) * 1.5, s * 3.5, 17.8 + math.sin(math.tau * k / 18) * 1.5) for k in range(18)], '#fbf4de'); poly(M, [(math.cos(math.tau * k / 18) * 1.8, s * 3.46, 17.8 + math.sin(math.tau * k / 18) * 1.8) for k in range(18)], W); bar(M, (0, s * 3.55, 17.8), (.5, s * 3.55, 18.7), .05, DARK, 4); bar(M, (0, s * 3.55, 17.8), (-.95, s * 3.55, 18.2), .04, DARK, 4)
        [bx(M, math.cos(a) * 1.28 - .06, math.cos(a) * 1.28 + .06, *sorted((s * 3.51, s * 3.54)), 17.8 + math.sin(a) * 1.28 - .06, 17.8 + math.sin(a) * 1.28 + .06, DARK) for a in [math.tau * k / 12 for k in range(12)] if lod < 2]; ZA_arch(M, s * 0 + 0, s * 2.62, 21.6, .9, 1.5, DARK, s); glow(-.8, .8, *sorted((s * (D + .25), s * (D + .3))), 2.2, 2.4, '#ffcf86')
    return M
def castillo(lod):
    """San Felipe de Barajas on its mapped outline: battered walls of grey coral stone rising in broad steps up the hill, parapets with gun ports, ramps, domed sentry boxes, the guardhouse and the great flag."""
    M = K.Mesh(f'castillo-{lod}'); J = json.load(open(os.path.join(B, '..', 'cartagena_walls.json'))); P = J['castle']; la0, lo0 = 10.42255, -75.53905; k = 111320 * math.cos(math.radians(la0)); R0 = [((b - lo0) * k, (a - la0) * 110950) for a, b in P][:-1]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(R0, R0[1:] + R0[:1])) < 0: R0 = R0[::-1]
    R0 = R0[::(1, 1, 2)[lod]]; cx, cy = sum(p[0] for p in R0) / len(R0), sum(p[1] for p in R0) / len(R0); S = lambda q, dx=0, dy=0: [(cx + dx + (x - cx) * q, cy + dy + (y - cy) * q) for x, y in R0]; z = -6; C = (CORAL, '#aa9c7e', '#c4b798')
    for j, (q0, q1, h) in enumerate(((1.0, .95, 13), (.74, .70, 8.5), (.5, .46, 7.5), (.28, .25, 6))):
        a, b = S(q0), S(q1); z1 = z + h; m = len(a)
        for i in range(m): u, v = a[i], a[(i + 1) % m]; s, t = b[i], b[(i + 1) % m]; M.quad((*u, z), (*v, z), (*t, z1), (*s, z1), C[(i * 7 + j) % 3])
        M.face([(*p, z1) for p in b], '#a89a72' if j < 3 else '#b8a884'); w = S(q1 - .012)
        for i in range(m):   # the parapet, broken by embrasures
            s, t, u, v = b[i], b[(i + 1) % m], w[i], w[(i + 1) % m]; L = math.dist(s, t); g = max(1, int(L / 5)) if lod == 0 else 1
            for e in range(g): f0, f1 = e / g + .06 * (g > 1), (e + 1) / g - .06 * (g > 1); I = lambda p, r, f: (p[0] + (r[0] - p[0]) * f, p[1] + (r[1] - p[1]) * f); A, D_, E, F_ = I(s, t, f0), I(s, t, f1), I(u, v, f1), I(u, v, f0); M.quad((*A, z1), (*D_, z1), (*D_, z1 + 1.5), (*A, z1 + 1.5), CORAL); M.quad((*E, z1), (*F_, z1), (*F_, z1 + 1.5), (*E, z1 + 1.5), CORAL_D); M.quad((*A, z1 + 1.5), (*D_, z1 + 1.5), (*E, z1 + 1.5), (*F_, z1 + 1.5), STONE_L)
        for i in range(0, m, max(3, m // 7)): p = b[i]; n = seg(lod, 10, 7, 5); cyl(M, *p, z1 - 1.4, z1 + 2.6, 1.0, CORAL, n); dome(M, *p, z1 + 2.6, [(1.15, 0), (1.0, .5), (.5, 1.0), (.12, 1.2), (0, 1.7)], STONE_L, n)
        z = z1 - .3
    bx(M, cx - 6, cx + 6, cy - 4, cy + 4, z, z + 4.2, CREAM); gable(M, cx - 6, cx + 6, cy - 4, cy + 4, z + 4.2, 1.8, .4, TEJA, CREAM, 'x'); X, Y = cx + 9, cy; cyl(M, X, Y, z, z + 22, .16, WHT, 6, .08); w = lambda t: .6 * math.sin(t * .9) * t / 9; n = (12, 6, 3)[lod]
    for i in range(n): a, b = 9 * i / n, 9 * (i + 1) / n; [poly(M, [(X + a, Y + w(a), z + 15.6 + 6 * u), (X + b, Y + w(b), z + 15.6 + 6 * u), (X + b, Y + w(b), z + 15.6 + 6 * v), (X + a, Y + w(a), z + 15.6 + 6 * v)], c) for u, v, c in ((.5, 1, '#fcd116'), (.25, .5, '#1f3f93'), (0, .25, '#ce1126'))]
    return M
def muralla(lod):
    """Twelve metres of the city wall: battered coral-stone courses, a cordon, a parapet with one gun port, the grassed walk behind."""
    M = K.Mesh(f'muralla-{lod}'); r = random.Random(31); n = (9, 5, 2)[lod]; m = (5, 3, 1)[lod]; H = 5.6; y = lambda z: 2.4 + .9 * (1 - z / H) if z > 0 else 3.3
    for j in range(m):
        z0, z1 = -1.6 + (H + 1.6) * j / m, -1.6 + (H + 1.6) * (j + 1) / m
        for i in range(n): x0, x1 = -6.03 + 12.06 * i / n, -6.03 + 12.06 * (i + 1) / n; M.quad((x1, y(z0), z0), (x0, y(z0), z0), (x0, y(z1), z1), (x1, y(z1), z1), r.choice((CORAL, '#aa9c7e', '#c4b798', '#b4a484')))
    bx(M, -6.03, 6.03, -3, 2.4, -1.6, H, CORAL_D); bx(M, -6.03, 6.03, 2.3, 2.6, H - .15, H + .12, STONE_L); bx(M, -6.03, 6.03, -3, 2.2, H, H + .06, '#b0a27a')
    for a, b in ((-6.03, -.7), (.7, 6.03)): bx(M, a, b, 1.0, 2.35, H, H + 1.35, CORAL); bx(M, a, b, .95, 2.4, H + 1.35, H + 1.5, STONE_L)
    bx(M, -.7, .7, 1.0, 2.35, H, H + .45, CORAL_D); return M
def garita(lod): M = K.Mesh(f'garita-{lod}'); n = seg(lod, 12, 8, 6); dome(M, 0, 0, -2.6, [(.15, 0), (.7, 1.4), (1.25, 2.4), (1.35, 2.6)], CORAL_D, n); cyl(M, 0, 0, 0, 2.5, 1.2, CORAL, n); cyl(M, 0, 0, 2.5, 2.7, 1.4, STONE_L, n); dome(M, 0, 0, 2.7, [(1.25, 0), (1.15, .55), (.7, 1.15), (.16, 1.4), (.2, 1.6), (0, 2.1)], CORAL, n); [bx(M, math.cos(a) * 1.2 - .12, math.cos(a) * 1.2 + .12, math.sin(a) * 1.2 - .12, math.sin(a) * 1.2 + .12, 1.0, 1.9, DARK) for a in (.6, 1.57, 2.5)]; return M
COLS = (('#dfb264', '#2f6b48', 2, 5.2), ('#c0765a', WHT, 2, 4.4), ('#5f86a8', WHT, 2, 4.8), (WHT, '#2a5f9e', 2, 6.2), ('#dc9a7e', '#5a3a2a', 3, 5.0), ('#d8c070', '#5a3a2a', 2, 7.2))
def colonial(k):
    def f(lod):
        """A house of the walled city: limewashed colour, a tall studded door in a stone frame, grilled windows on little sills, a long timber balcony under its own tiled roof, bougainvillea over the rail."""
        c, t, fl, w = COLS[k]; M = K.Mesh(f'colonial{k}-{lod}'); R = random.Random(40 + k); H = 4.4 + 4.0 * (fl - 1); bx(M, -w, w, -11, 0, -1, H, c); bx(M, -w - .02, w + .02, 0, .06, -1, .7, STONE_L); bx(M, -w - .05, w + .05, 0, .2, H - .3, H, WHT); roof(M, -w, w, -11, 0, H, 2.6, .55, 'x', TEJA, c, lod); dx = -w * .35 if k % 2 else w * .3
        bx(M, dx - 1.5, dx + 1.5, 0, .14, 0, 3.9, STONE_L); door(M, dx, .12, 2.1, 3.3, WOOD_D if t == WHT else t, STONE_L); lod == 0 and [bx(M, dx - .85 + .34 * i, dx - .79 + .34 * i, .2, .26, .4 + .45 * j, .46 + .45 * j, '#c8a24a') for i in range(6) for j in range(6)]
        for x in ([-w * .78, w * .2, w * .72] if k % 2 else [-w * .72, -w * .2, w * .8]):
            if abs(x - dx) > 1.9: win(M, x, .06, 1.1, 1.0, 1.9, WHT, x > 0, None, lod < 2)
        for q in range(1, fl):
            z = 4.4 + 4.0 * (q - 1); a, b = (-w + .4, w - .4) if q == 1 else (-w * .5, w * .5); bx(M, a, b, 0, 1.35, z - .18, z, WOOD_D); [bar(M, (x, 0, z - .75), (x, 1.2, z - .18), .07, WOOD_D, 4) for x in [a + .3 + (b - a - .6) * i / 4 for i in range(5)]]; N = int((b - a) / .24) if lod == 0 else int((b - a) / .6) if lod == 1 else 0; V = t if t != WHT else WHT
            [bar(M, (a + (b - a) * (i + .5) / N, 1.26, z), (a + (b - a) * (i + .5) / N, 1.26, z + .95), .03, V, 4) for i in range(N)]; bx(M, a, b, 1.2, 1.33, z + .93, z + 1.02, V); [bx(M, x - .06, x + .06, 1.2, 1.32, z, z + 2.9, V) for x in [a + .06 + (b - a - .12) * i / 4 for i in range(5)]]; poly(M, [(a - .3, 0, z + 3.45), (b + .3, 0, z + 3.45), (b + .3, 1.75, z + 2.85), (a - .3, 1.75, z + 2.85)], TEJA); bx(M, a - .3, b + .3, 1.68, 1.76, z + 2.78, z + 2.88, WOOD_D)
            for i in range(3 if w < 6 else 4): x = a + (b - a) * (i + .5) / (3 if w < 6 else 4); bx(M, x - .75, x + .75, 0, .08, z, z + 2.6, WHT); bx(M, x - .58, x + .58, .08, .12, z, z + 2.4, WOOD_D if t == WHT else t); i % 2 == 0 and glow(x - .42, x + .42, .12, .14, z + 1.2, z + 2.2, LYS)
            lod < 2 and k != 3 and vine(M, R, a + .2, a + (b - a) * .55, 1.3, z + .1, z + 1.5, (26, 12)[lod], (BUG, BUG2, BUG) if k % 2 else (BUG3, '#f07f3a', BUG))
        [cyl(M, x, .75, 0, .5, .24, TEJA, 7, .3) for x in (dx - 1.9, dx + 1.9)]; [dome(M, x + math.cos(q * 2.4) * .2, .75 + math.sin(q * 2.4) * .2, .45 + q * .9 / (12, 6, 2)[lod], [(.08, 0), (.2 + (lod == 2) * .12, .1), (.13, .24), (0, .32)], (LEAFG, LEAFD, '#6c9150')[q % 3] if q % 5 else BUG3, 5) for x in (dx - 1.9, dx + 1.9) for q in range((12, 6, 2)[lod])]; return M
    f.__name__ = f'colonial{k}'; return f
def flanks(M, W, y0, y1, H, c, t, lod, door=None):
    """[polish] A nave's long sides (they stand along the street): a stone foot, buttresses with sloped caps, high splayed windows with a grille, a cornice, a side door."""
    n = max(2, int((y1 - y0) / 5.2)); st = (y1 - y0) / n; X = lambda s, a, b: sorted((s * a, s * b))
    for s in (-1, 1):
        bx(M, *X(s, W, W + .12), y0, y1, -1.2, .9, '#b8ab8e'); bx(M, *X(s, W, W + .2), y0, y1, H - .45, H - .05, t)
        for k in range(n + 1):
            y = y0 + st * k; bx(M, *X(s, W, W + .5), y - .35, y + .35, -1.2, H * .66, c); poly(M, ([(s * (W + .5), y - .35, H * .66), (s * (W + .5), y + .35, H * .66), (s * W, y + .35, H * .66 + .7), (s * W, y - .35, H * .66 + .7)])[::s], t)
            if k < n and lod < 2:
                m = y + st / 2; d = door is not None and k == door
                if d: bx(M, *X(s, W, W + .16), m - 1.15, m + 1.15, 0, 3.5, t); bx(M, *X(s, W + .16, W + .2), m - .85, m + .85, 0, 3.1, WOOD_D)
                bx(M, *X(s, W, W + .12), m - .62, m + .62, H * .56, H * .56 + 1.9, t); bx(M, *X(s, W + .12, W + .15), m - .42, m + .42, H * .56 + .2, H * .56 + 1.7, PANE); lod == 0 and [bar(M, (s * (W + .2), m + q, H * .56 + .2), (s * (W + .2), m + q, H * .56 + 1.7), .02, WOOD_D, 3) for q in (-.21, 0, .21)]
def church(name, lod, c, t, W, L, H, towers, domeat=None, dc='#b8563a', th=20, flat=False):
    M = K.Mesh(f'{name}-{lod}'); n = seg(lod, 16, 10, 7); bx(M, -W, W, -L, 0, -1, H, c); roof(M, -W, W, -L, -.6, H, W * .55, .4, 'y', TEJA, c, lod); flanks(M, W, -L + .6, -1.6 if not towers else -2 * max(w for _, w in towers) - .4, H, c, t, lod, 1); bx(M, -W - .3, W + .3, -.8, .4, -1, H + 1.2, c); poly(M, [(-W - .3, .4, H + 1.2), (W + .3, .4, H + 1.2), (0, .4, H + 1.2 + W * .55)], c); poly(M, [(-W - .3, -.8, H + 1.2), (W + .3, -.8, H + 1.2), (0, -.8, H + 1.2 + W * .55)], c); bx(M, -W - .5, W + .5, .4, .75, H * .62, H * .62 + .45, t); bx(M, -W - .5, W + .5, .4, .75, H + .9, H + 1.3, t)
    [(cyl(M, s * x, .55, 0, H * .62, .34, t, 8), cyl(M, s * x, .55, H * .62 + .45, H + .9, .28, t, 8)) for x in (2.1, W - .4) for s in (-1, 1)]; ZA_arch(M, 0, .43, 0, 2.8, 5.4, WOOD_D, 1, t); ZA_arch(M, 0, .43, H * .62 + 1, 1.5, 3, '#3f5f7a', 1, t); [ZA_arch(M, s * (W * .62), .43, 2.2, 1.1, 2.6, '#6a4a34', 1, t) for s in (-1, 1)]
    for x, w in towers:
        bx(M, x - w, x + w, -2 * w + .4, .62, -1, th, c); bx(M, x - w - .3, x + w + .3, -2 * w + .1, .7, th - 5.6, th - 5.2, t); bx(M, x - w - .3, x + w + .3, -2 * w + .1, .7, th, th + .5, t); [ZA_arch(M, x, y, th - 4.6, w * .9, 3.6, DARK, s, t) for y, s in ((.65, 1), (-2 * w + .37, -1))]; y = -w + .5
        cyl(M, x, y, th + .5, th + 2.6, w * .85, c, 8); (dome(M, x, y, th + 2.6, [(w * .95, 0), (w * .86, w * .5), (w * .5, w), (.2, w * 1.25), (.12, w * 1.7), (0, w * 2)], dc, n) if not flat else cyl(M, x, y, th + 2.6, th + 9, w * .9, dc, 8, .1)); bar(M, (x, y, th + 2.6 + w * 1.6), (x, y, th + 4.4 + w * 1.6), .05, t, 4)
    if domeat: y, r = domeat; cyl(M, 0, y, H, H + 5.5, r, c, n); cyl(M, 0, y, H + 5.5, H + 6, r + .35, t, n); dome(M, 0, y, H + 6, [(r, 0), (r * .95, r * .4), (r * .75, r * .78), (r * .4, r * 1.02), (r * .16, r * 1.1)], dc, n); cyl(M, 0, y, H + 6 + r * 1.1, H + 8.2 + r * 1.1, r * .17, c, 8); dome(M, 0, y, H + 8.2 + r * 1.1, [(r * .2, 0), (r * .12, .5), (0, 1.4)], dc, 8); [ZA_arch(M, 0, y + s * (r + .02), H + 1.4, 1.4, 3, '#3f5f7a', s, t) for s in (-1, 1)]
    return M
def claver(lod): return church('claver', lod, '#b8ab8e', '#d0c4a6', 8.5, 40, 13, ((-7.2, 2.6), (7.2, 2.6)), (-28, 5.5), '#b86a48', 19)
def catedral(lod): return church('catedral', lod, '#dba24a', TRIMW, 9, 48, 12, ((-6.6, 3.2),), None, '#c8703f', 27)
def trinidad(lod): return church('trinidad', lod, '#e6b64e', WHT, 6.5, 30, 9, ((5.2, 2),), None, WHT, 13)
def bovedas(lod):
    """The vaults in the wall: a long yellow arcade of round arches under a flat white cornice, a craft shop's colours in each."""
    M = K.Mesh(f'bovedas-{lod}'); n = 10 if lod < 2 else 5; bx(M, -24, 24, -9, -3.4, -1, 6, '#e2b04a'); bx(M, -24.03, 24.03, -9.03, .03, 5.2, 6.04, '#e2b04a'); bx(M, -24.2, 24.2, 0, .25, 5.7, 6.2, WHT); m = 12; st = 48 / m
    for i in range(m):
        x = -24 + st * (i + .5); r = 1.5; P = [(x - r * math.cos(math.pi * t / n), 3.1 + r * math.sin(math.pi * t / n)) for t in range(n + 1)]; [poly(M, [(a, 0, b), (c, 0, d), (c, 0, 5.2), (a, 0, 5.2)], '#e2b04a') for (a, b), (c, d) in zip(P, P[1:])]; bx(M, x - st / 2, x - r, -.5, 0, -1, 5.2, '#e2b04a'); bx(M, x + r, x + st / 2, -.5, 0, -1, 5.2, '#e2b04a'); ZA_arch(M, x, -3.38, 0, 2, 3.2, (GREEN, BLUE, WOOD_D)[i % 3], 1, WHT); lod < 2 and [bx(M, x - 1 + .5 * j, x - .6 + .5 * j, -3.2, -3.1, 1 + (j % 2) * .6, 1.5 + (j % 2) * .6, (RED, YEL, TEAL, PINK)[(i + j) % 4]) for j in range(4)]; i % 3 == 0 and glow(x - .5, x + .5, -3.3, -3.25, 2.5, 2.9, LYS)
    return M
def torre(k):
    S = ((11, 9, 33, '#eef0ee', 2.8), (9, 9, 26, '#e6dfd0', 3.2), (14, 7, 19, '#f2f0ea', 3.0), (8, 8, 40, '#dfe6ea', 2.6), (12, 10, 14, '#ecd9c0', 3.4))[k]
    def f(lod):
        """A seafront tower of Bocagrande: white slabs, deep balconies with glass rails, tinted glazing, a crown."""
        w, d, fl, c, bay = S; M = K.Mesh(f'torre{k}-{lod}'); fh = 3.2; H = fl * fh + 6; T = '#5b7f8e'; bx(M, -w - 3, w + 3, -d - 2, d + 3, -1, 6, '#d8d2c4'); bx(M, -w - 2.4, w + 2.4, d + 3, d + 3.06, 1, 4.6, T); bx(M, -w, w, -d, d, 6, H, T); n = (fl, fl // 2, 0)[lod]; step = H - 6
        for i in range(n): z = 6 + step * i / n; bx(M, -w - 1.1, w + 1.1, -d - .2, d + 1.3, z, z + .32, c); lod == 0 and bx(M, -w - 1.1, w + 1.1, d + 1.24, d + 1.28, z + .32, z + 1.25, '#a8c4cc')
        m = max(2, int(2 * w / (bay * 2))); [bx(M, x - .3, x + .3, -d - .3, d + 1.1, 6, H, c) for x in [-w - .6 + (2 * w + 1.2) * i / m for i in range(m + 1)]]; [bx(M, *sorted((s * w, s * (w + 1.15))), -d * .35, d * .35, 6, H, c) for s in (-1, 1)]
        if lod == 2: [bx(M, -w - 1.05, w + 1.05, -d - .15, d + 1.2, 6 + step * i / 8, 6 + step * i / 8 + 1.2, c) for i in range(8)]
        bx(M, -w - 1.3, w + 1.3, -d - .5, d + 1.5, H, H + .9, c); bx(M, -w * .5, w * .5, -d * .5, d * .5, H + .9, H + 4.6, c); r = random.Random(70 + k)
        for i in range((60, 26, 8)[lod]): z = 6 + step * r.randrange(fl) / fl; x = r.uniform(-w + .8, w - .8); glow(x - .8, x + .8, d + .02, d + .06, z + .5, z + 2.6, '#ffdc9c')
        return M
    f.__name__ = f'torre{k}'; return f
def manga(k):
    def f(lod):
        """A republican villa of Manga: a raised ground floor, a columned porch, tall louvred windows, a corner turret, a balustraded roof, palms' urns."""
        c, t = ((WHT, '#4f8f8a'), ('#ecd29a', '#7a4a30'))[k]; M = K.Mesh(f'manga{k}-{lod}'); n = seg(lod, 12, 8, 6); bx(M, -9, 9, -8, 4, -1, 1, STONE_L); bx(M, -9, 9, -8, 4, 1, 9.4, c); bx(M, -9.4, 9.4, -8.4, 4.4, 9.4, 9.9, WHT); bx(M, -9.2, 9.2, 4.0, 4.3, 5.1, 5.4, WHT); [bx(M, x - .2, x + .2, 4, 4.25, 9.9, 10.8, WHT) for x in [-9 + 1.2 * i for i in range(16)]] if lod < 2 else None; bx(M, -9.2, 9.2, 3.9, 4.35, 10.8, 11, WHT)
        bx(M, -5, 5, 4, 8, -1, 1, STONE_L); bx(M, -5.3, 5.3, 4, 8.3, 5, 5.5, WHT); [cyl(M, x, 7.7, 1, 5, .24, WHT, n, .2) for x in (-4.6, -2.2, 2.2, 4.6)]; rail(M, -5, 5, 8.1, 5.5, WHT, max(1, lod)); [bx(M, -1.8, 1.8, 8 + .4 * i, 8.4 + .4 * i, -1, 1 - .25 * (i + 1), STONE_L) for i in range(3)]; door(M, 0, 4.0, 1.7, 3.2, t) if False else (bx(M, -1, 1, 4, 4.08, 1, 4.2, t), bx(M, -1.15, 1.15, 4, 4.04, 1, 4.4, WHT))
        for x in (-7.2, -3.6, 3.6, 7.2): [(bx(M, x - .75, x + .75, 4, 4.05, z - .1, z + 2.6, WHT), bx(M, x - .6, x + .6, 4.05, 4.1, z, z + 2.45, t), x * (z - 3) > 0 and glow(x - .4, x + .4, 4.1, 4.12, z + 1.5, z + 2.3, LYS)) for z in (1.6, 6)]
        bx(M, -1, 1, 4, 4.06, 5.9, 8.6, t); cyl(M, 7.6, 2.8, 9.9, 13.4, 2.3, c, 8); cyl(M, 7.6, 2.8, 13.4, 13.8, 2.6, WHT, 8); cyl(M, 7.6, 2.8, 13.8, 16.6, 2.5, TEJA, 8, .1); [bx(M, 7.6 - .4, 7.6 + .4, 2.8 + s * 2.15 - .05, 2.8 + s * 2.15 + .05, 10.9, 12.8, t) for s in (-1, 1)]; return M
    f.__name__ = f'manga{k}'; return f
def frutera(lod):
    """A fruit seller at her basin: a full bright dress, a headscarf, a wide bowl of papaya, pineapple and watermelon on a low table, a parasol."""
    M = K.Mesh(f'frutera-{lod}'); n = seg(lod, 12, 8, 6); dome(M, 0, 0, 0, [(.62, 0), (.5, .35), (.3, .95), (.24, 1.0)], '#f0c01e', n); dome(M, 0, 0, .12, [(.6, 0), (.56, .1)], '#ce1126', n); dome(M, 0, 0, .95, [(.24, 0), (.27, .3), (.2, .5), (.08, .58)], '#1f5fa8', n); dome(M, 0, 0, 1.5, [(.07, 0), (.13, .1), (.12, .25), (0, .32)], '#5a3826', n); dome(M, 0, 0, 1.64, [(.14, 0), (.15, .08), (0, .2)], '#ce1126', n); [bar(M, (s * .25, 0, 1.4), (s * .4, .3, 1.1), .055, '#5a3826', 5) for s in (-1, 1)]
    bx(M, -.1, 1.9, .6, 1.4, 0, .6, WOOD); dome(M, .9, 1.0, .6, [(.3, 0), (.62, .2), (.66, .26)], '#c8ccd0', n); r = random.Random(6); [dome(M, .9 + r.uniform(-.4, .4), 1 + r.uniform(-.3, .3), .74 + r.random() * .14, [(.09, 0), (.13, .1), (.07, .22), (0, .26)], r.choice(('#f08a2e', '#d8342e', '#f2cc3a', '#5a8a3a', '#e8622a')), 6) for _ in range((22, 12, 5)[lod])]; bar(M, (1.8, .4, 0), (1.8, .4, 2.5), .035, WHT, 5); m = 8; [poly(M, [(1.8, .4, 2.75), (1.8 + math.cos(math.tau * i / m) * 1.4, .4 + math.sin(math.tau * i / m) * 1.4, 2.25), (1.8 + math.cos(math.tau * (i + 1) / m) * 1.4, .4 + math.sin(math.tau * (i + 1) / m) * 1.4, 2.25)], (RED, YEL, BLUE, WHT)[i % 4]) for i in range(m)]; return M
def coche(lod):
    """An open tourist carriage, electric now: the old carriage's body, black hood and lamps on rubber tyres, no horse."""
    M = K.Mesh(f'coche-{lod}'); n = seg(lod, 12, 8, 6); bx(M, -.75, .75, -1.6, 1.5, .65, 1.05, '#4a2a22'); bx(M, -.75, .75, -1.6, -1.4, 1.05, 1.9, '#2a2826'); P = [(-1.5 + 1.2 * math.sin(t), 1.1 + 1.25 * math.cos(t)) for t in (-.2, .3, .8)]; [poly(M, [(-.78, a, b), (-.78, c, d), (.78, c, d), (.78, a, b)], '#2a2826') for (a, b), (c, d) in zip(P, P[1:])]; bx(M, -.65, .65, -1.35, -.7, 1.05, 1.3, RED); bx(M, -.65, .65, .55, 1.1, 1.05, 1.35, '#2a2826'); bx(M, -.7, .7, 1.45, 1.52, .65, 1.45, '#4a2a22'); [wheel(M, s, .78, .9, y, .42, .43, n, '#c8a24a') for y in (-1.1, 1.2) for s in (-1, 1)]; [glow(s * .82 - .07, s * .82 + .07, .9, 1.04, 1.35, 1.6, '#ffdca0') for s in (-1, 1)]; person(M, 0, .8, .65, WHT, '#e8dcb8', 6); person(M, -.3, -1, .55, TEAL, None, 6); person(M, .3, -1, .55, ORG, '#e8dcb8', 6); return M
def lancha(lod): M = K.Mesh(f'lancha-{lod}'); hull(M, 0, 0, 0, 8.5, 2.3, .8, WHT, '#cfd8dc', 9); bx(M, -.9, .9, -2.4, 1.2, 2.0, 2.08, BLUE); [bar(M, (s * .85, y, .7), (s * .85, y, 2.0), .03, '#c8ccd0', 4) for s in (-1, 1) for y in (-2.3, 1.1)]; [bx(M, -.8, .8, y, y + .4, .5, .75, ORG) for y in (-2, -1, 0)]; bx(M, -.3, .3, -4.5, -4.1, .4, 1.3, DARK); return M
def velero(lod): M = K.Mesh(f'velero-{lod}'); hull(M, 0, 0, 0, 12, 3.4, 1.1, WHT, '#d8c8a8', 9, .4); bx(M, -.9, .9, -2, 2.4, 1.0, 1.7, WHT); bx(M, -.92, .92, -1.6, 2.0, 1.25, 1.5, PANE); cyl(M, 0, 1.2, 1, 15, .08, '#c8ccd0', 6); bar(M, (0, 1.2, 2.4), (0, -4.4, 2.5), .1, BLUE, 6); bar(M, (0, 5.8, 1.5), (0, 1.2, 14.6), .015, '#8d9294', 3); bar(M, (0, -5.8, 1.5), (0, 1.2, 14.9), .015, '#8d9294', 3); return M
def muelle(lod): M = K.Mesh(f'muelle-{lod}'); bx(M, -1.5, 1.5, 0, 22, .35, .55, '#a89878'); [bar(M, (s * 1.4, y, -3), (s * 1.4, y, 1.2), .14, '#7a6a54', 6) for s in (-1, 1) for y in range(1, 22, 4)]; return M
def farol(lod): M = K.Mesh(f'farol-{lod}'); n = seg(lod, 8, 6, 4); cyl(M, 0, 0, 0, .6, .17, '#22282a', n, .1); cyl(M, 0, 0, .6, 3.7, .055, '#22282a', n); bar(M, (-.5, 0, 3.5), (.5, 0, 3.5), .03, '#22282a', 4); T = G if G is not None else M; [(dome(T, x, 0, 3.55, [(.1, 0), (.19, .36), (.17, .42)], '#ffdca0', 6), dome(M, x, 0, 3.95, [(.22, 0), (.08, .16), (0, .3)], '#22282a', 6)) for x in (-.5, .5)]; return M
def carpas(lod): M = K.Mesh(f'carpas-{lod}'); [(poly(M, [(x - 1.5, -1.5, 2.1), (x + 1.5, -1.5, 2.1), (x, 0, 2.7)], c), poly(M, [(x + 1.5, -1.5, 2.1), (x + 1.5, 1.5, 2.1), (x, 0, 2.7)], c), poly(M, [(x + 1.5, 1.5, 2.1), (x - 1.5, 1.5, 2.1), (x, 0, 2.7)], c), poly(M, [(x - 1.5, 1.5, 2.1), (x - 1.5, -1.5, 2.1), (x, 0, 2.7)], c), [bar(M, (x + a, b, -.2), (x + a, b, 2.1), .035, WHT, 4) for a in (-1.45, 1.45) for b in (-1.45, 1.45)], [bx(M, x + a - .3, x + a + .3, -.7, .7, .25, .33, WHT) for a in (-.7, .7)]) for x, c in ((-5.4, BLUE), (-1.8, YEL), (1.8, BLUE), (5.4, RED))]; return M
def canon(lod): M = K.Mesh(f'canon-{lod}'); n = seg(lod, 12, 8, 6); bar(M, (0, -1.1, .75), (0, 1.3, .95), .2, '#33383a', n); bar(M, (0, 1.3, .95), (0, 1.42, .96), .24, '#2a2e30', n); [bx(M, *sorted((s * .25, s * .4)), -1.2, .7, .2, .7, WOOD_D) for s in (-1, 1)]; [bar(M, (s * .4, y, .25), (s * .55, y, .25), .26, WOOD, n) for s in (-1, 1) for y in (-.8, .45)]; return M
def macetas(lod): M = K.Mesh(f'macetas-{lod}'); n = seg(lod, 10, 7, 5); r = random.Random(8); [(cyl(M, x, 0, 0, .7, .34, TEJA, n, .42), [dome(M, x + math.cos(q * 2.4) * .34 * (1 - q / 40), math.sin(q * 2.4) * .34 * (1 - q / 40), .55 + q * (1.25 / (22, 12, 5)[lod]), [(.1, 0), (.3, .14), (.2, .32), (0, .42)], (LEAFG, LEAFD, '#6c9150')[q % 3], 6) for q in range((22, 12, 5)[lod])], [dome(M, x + r.uniform(-.5, .5), r.uniform(-.45, .45), 1 + r.random() * .9, [(.08, 0), (.17, .12), (0, .26)], c, 5) for _ in range((22, 10, 4)[lod])]) for x, c in ((-1.4, BUG), (1.4, BUG3))]; return M
def mesas(lod): M = K.Mesh(f'mesas-{lod}'); n = seg(lod, 10, 7, 5); [(cyl(M, x, y, .7, .75, .45, WOOD, n), cyl(M, x, y, 0, .7, .04, DARK, 4), bar(M, (x, y, .75), (x, y, 2.4), .03, WHT, 4), cyl(M, x, y, 2.2, 2.75, 1.4, c, 8, .05), [bx(M, x + a - .2, x + a + .2, y + b - .2, y + b + .2, .4, .46, WOOD_D) for a, b in ((.8, 0), (-.8, 0), (0, .8))]) for x, y, c in ((-3, 0, CREAM), (0, .6, RED), (3, 0, CREAM))]; return M


ALL = [renault, renaultb, camioneta, bandera, mojon, chiva, camion, vacas, fruta, parador, muropiedra]
KITS = {'chicamocha': ALL + [tapia, tapiab, tapiac, tejar, cabras, cabra, condor, mirador, estacion, obleas, pena, iglesiapiedra, toro, fonda, cercaviva] + [solar(k) for k in range(5)],
        'letras': ALL + [finca, fincab, fincac, elda, cantinas, iglesiapadua, portadafinca, fonda, paradorb, letrero, antenas, establo, derrumbe, cercaviva, condor, obleas] + [calle(k) for k in (0, 1, 2, 3, 5)],
        'cocora': ALL + [calle(k) for k in range(6)] + [finca, fincab, fincac, elda, cantinas, iglesiasalento, willys, willysb, willysc, caballos, truchera, guadual, cercaviva, portadafinca, plaza, obleas, fonda],
        'cartagena': [taxi, bandera, fruta, obleas, renaultb, reloj, castillo, muralla, garita] + [colonial(k) for k in range(6)] + [claver, catedral, trinidad, bovedas] + [torre(k) for k in range(5)] + [manga(0), manga(1), frutera, coche, lancha, velero, muelle, farol, carpas, canon, macetas, mesas]}


def main():
    global G
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f in fns:
            lods = []
            for l in range(3):
                G = NO.G = NZ.G = ZA.G = AU.G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = G
            assets[f'co_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'co_{f.__name__}-glow'] = ([g.obj()],)
        G = NO.G = NZ.G = ZA.G = AU.G = None
        K.export_lods(f'models/colombia/{kit}.json', assets, scale=50, note=f'Colombia, the second set ({kit}) — tools/blender/colombia/colombia.py')


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()

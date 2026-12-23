"""The Patagonia row's Blender kits (models/austral/paine.json, chalten.json, castillo.json, ushuaia.json: a route loads only its own).
[patagonia, 18 Dec 2026] Built on the other rows' helpers (kitlib: Z up, metres, real scale, vertex colours) and placed by tools/patagonia_scenes.py.
Origin: the foot's centre on the ground; the front faces +Y. Lit parts: `<name>-glow`. Two levels of detail; the far mountains one.

  Everywhere   pt_camioneta, pt_auto, pt_camper, pt_alambrado (6 m of sheep fence), pt_piedras, pt_guanacos, pt_ovejas, pt_gaucho (riders and dogs), pt_galpon (a
               shearing shed), pt_estancia (a ranch house in its hedge), pt_casa, pt_casab, pt_casac (painted iron houses with their fence), pt_molino, pt_tranquera (a ranch's gate),
               pt_animita (a red-flagged shrine), pt_lenas, pt_asado (lamb on the cross), pt_mirador (a look-out of timber), pt_refugio, pt_condor, pt_mesa, pt_farol
  Mountains    (tools/blender/massif.py: the real ground, raised, with their towers; a twentieth of their size, placed with scale 20) pt_macizopaine, pt_macizofitz, pt_macizocastillo
  Paine        pt_hosteria (the red-roofed inn on its island), pt_catamaran, pt_porteria, pt_muelle
  Fitz Roy     pt_portal (the town's timber gate), pt_hostel, pt_cerveceria, pt_capilla, pt_visitantes
  Castillo     pt_iglesia, pt_tronco (the bleached trunks of the old fires), pt_almacen, pt_bus
  Ushuaia      pt_crucero, pt_velero, pt_faro (a striped lighthouse on its islet), pt_naufragio, pt_casona, pt_tren, pt_estacion, pt_castorera (a beaver dam), pt_fin (the end
               of the road's board), pt_pasarela, pt_correo (the post office at the end of the world), pt_muelle, pt_lobos (sea lions)

    /tmp/x/venv/bin/python tools/blender/austral/austral.py [kit]        (a Python with the Blender module: pip install bpy)
"""
import base64, json, math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('colombia', 'maghreb', 'southern', 'kaap', 'alpen', 'norge', 'aotearoa', 'ellada', 'nippon', 'espana', 'france', 'italia', 'andes'): sys.path.insert(0, os.path.join(B, d))
from france import K, bar, bx, cyl, gable, hip, dome, seg, DARK, GLASS, IRON
import espana as ES
import aotearoa as NZ
import norge as NO
import kaap as ZA
import colombia as CO
import andes as AN
from kaap import poly
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from sculpt import sculpt as _sculpt
def sculpt(M, *a, **k): _sculpt(lambda p, c: poly(M, p, c), *a, **k)
sys.path.insert(0, B); import massif

WHT, CRM, RED, RED_D, GRN, GRN_D, BLU, OCH, RST = '#f2eee2', '#e6d8b4', '#a8382c', '#7d2a22', '#3f6a4c', '#2f5039', '#5f8ea2', '#d2a548', '#b0563a'
TIN, TIN_D, WOOD, WOOD_D, WOOD_L, GRA, GRA_D, GRA_L, LYS = '#9aa4a6', '#79858a', '#8a6a4a', '#5f4833', '#b08c62', '#a39d94', '#86817a', '#bdb7ac', '#ffd89a'
G = None
def glow(*a, **k): G is not None and bx(G, *a, **k)
def new(n, lod): return K.Mesh(f'{n}-{lod}')
def named(M, n, lod): M.name = f'{n}-{lod}'; return M
def win(M, x, Y, z, w=1.0, h=1.15, s=1, frame=WHT, lit=False):
    a = sorted((Y, Y + s * .06)); b = sorted((Y + s * .06, Y + s * .09)); bx(M, x - w / 2 - .09, x + w / 2 + .09, *a, z - .09, z + h + .09, frame)
    (glow if lit else lambda *q: bx(M, *q))(x - w / 2, x + w / 2, *b, z, z + h, LYS if lit else GLASS); bx(M, x - .03, x + .03, b[0], b[1] + .02, z, z + h, frame)
def winx(M, X, y, z, w=1.0, h=1.15, s=1, frame=WHT): a = sorted((X, X + s * .06)); b = sorted((X + s * .06, X + s * .09)); bx(M, *a, y - w / 2 - .09, y + w / 2 + .09, z - .09, z + h + .09, frame); bx(M, *b, y - w / 2, y + w / 2, z, z + h, GLASS)
def door(M, x, Y, c=RED, w=.95, h=2.05, s=1): a = sorted((Y, Y + s * .08)); bx(M, x - w / 2 - .1, x + w / 2 + .1, a[0], a[1] - .02, 0, h + .1, WHT); bx(M, x - w / 2, x + w / 2, *a, 0, h, c)
def ribs(M, x0, x1, Y, z0, z1, c, n, s=1):
    """Corrugated iron or boards: upright lines on a wall."""
    a = sorted((Y, Y + s * .035)); [bx(M, x0 + (x1 - x0) * k / n - .03, x0 + (x1 - x0) * k / n + .03, *a, z0, z1, c) for k in range(1, n)]
def shade(c, k): r = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return '#' + ''.join(f'{max(0, min(255, round(v * k))):02x}' for v in r)
def picket(M, x0, x1, y, c, n, h=.95): bx(M, x0, x1, y - .02, y + .02, h * .35, h * .42, c); bx(M, x0, x1, y - .02, y + .02, h * .75, h * .82, c); [bx(M, x0 + (x1 - x0) * k / n - .045, x0 + (x1 - x0) * k / n + .045, y - .015, y + .03, -.2, h, c) for k in range(n + 1)]
def shrub(M, x, y, r, c, lod, sd=0):
    R = random.Random(sd); [dome(M, x + R.uniform(-.4, .4) * r, y + R.uniform(-.4, .4) * r, -.1, [(r * .62, 0), (r * .8, r * .35), (r * .5, r * .8), (0, r * .98)], shade(c, R.uniform(.88, 1.1)), seg(lod, 7, 6, 5)) for _ in range((3, 2, 1)[lod])]
def smoke_pipe(M, x, y, z0, z1): cyl(M, x, y, z0, z1, .11, TIN_D, 6); cyl(M, x, y, z1, z1 + .12, .18, DARK, 6)


# ---------------------------------------------------------------- everywhere
def camioneta(lod): return named(NZ.ute(lod), 'camioneta', lod)
def auto(lod): return named(ES.coche(lod, '#b9c4c8'), 'auto', lod)
def camper(lod): return named(NZ.camper(lod), 'camper', lod)
def alambrado(lod): return named(ZA.heining(lod), 'alambrado', lod)
def piedras(lod): M = new('piedras', lod); NO.stones(M, (15, 10, 6)[lod], 5, .4, 1.7, (GRA, GRA_D, GRA_L, '#96907f'), 61, lod); return M
def ovejas(lod): return named(ES.ovejas(lod), 'ovejas', lod)
def molino(lod): return named(ZA.windpomp(lod), 'molino', lod)
def condor(lod): return named(CO.condor(lod), 'condor', lod)
def lenas(lod):
    M = new('lenas', lod); n = seg(lod, 7, 6, 5); R = random.Random(5)
    for r in range((4, 3, 2)[lod]):
        for k in range((11, 8, 5)[lod]): x = -2.2 + k * 4.4 / (10, 7, 4)[lod]; s = R.uniform(.16, .21) * (1, 1.3, 2)[lod]; bar(M, (x, -.55, .2 + r * .36 * (1, 1.35, 2)[lod]), (x, .55, .2 + r * .36 * (1, 1.35, 2)[lod]), s, (WOOD_L, '#a07c55', WOOD)[R.randrange(3)], n)
    bx(M, -2.6, 2.6, -.75, .75, 1.75, 1.82, TIN); [bx(M, x - .06, x + .06, y - .06, y + .06, -.2, 1.78, WOOD_D) for x in (-2.5, 2.5) for y in (-.65, .65)]; return M
def guanacos(lod):
    """Five guanacos: cinnamon backs, white bellies, two grazing."""
    M = new('guanacos', lod)
    for x, y, a, s, down in ((0, 0, .5, 1.0, 0), (3.2, 1.6, 2.4, .96, 1), (-2.8, 1.9, -.6, 1.02, 0), (1.4, -2.6, 1.7, .92, 1), (-3.9, -1.5, 3.2, .6, 0)):
        AN.camelid(M, x, y, a, s, '#b9814e', lod, bool(down)); c, d = math.cos(a), math.sin(a); u = lambda px, py: (x + (px * c - py * d) * s, y + (px * d + py * c) * s); p, q = u(0, -.45), u(0, .45); bar(M, (*p, .76 * s), (*q, .78 * s), .2 * s, '#efe6d4', 6)
    return M
def gaucho(lod):
    """Two riders in berets and ponchos on the move, three sheepdogs."""
    M = new('gaucho', lod); n = seg(lod, 8, 6, 5)
    for x, y, c, p in ((-1.3, 0, '#7a4a2c', RED), (1.5, 1.4, '#4a3a30', '#3f4f6a')):
        bar(M, (x, y - .75, 1.25), (x, y + .7, 1.3), .3, c, n); [bar(M, (x + a, y + b, 1.2), (x + a, y + b + d, 0), .07, shade(c, .8), 4) for a in (-.17, .17) for b, d in ((-.65, -.1), (.6, .16))]
        bar(M, (x, y + .65, 1.35), (x, y + 1.15, 2.0), .17, c, n); bar(M, (x, y + 1.1, 2.02), (x, y + 1.55, 1.75), .11, c, n); bar(M, (x, y - .78, 1.35), (x, y - 1.0, .65), .07, '#2a221c', 4); dome(M, x, y - .05, 1.5, [(.36, 0), (.3, .06), (0, .1)], '#d9c9a4', n)
        cyl(M, x, y - .05, 1.55, 2.15, .3, p, n, .17); cyl(M, x, y - .05, 2.18, 2.42, .11, '#c08a64', n); dome(M, x + .03, y - .05, 2.4, [(.17, 0), (.19, .05), (0, .12)], '#22262a', n); [bar(M, (x + a, y, 1.6), (x + a * 1.5, y + .18, .95), .08, '#4a4234', 4) for a in (-.26, .26)]
    for x, y, c in ((-.2, 2.6, '#2a2624'), (.9, 3.4, '#8a5a34'), (-2.6, 1.7, '#d8d0c0')): bar(M, (x, y - .3, .42), (x, y + .25, .44), .12, c, 6); bar(M, (x, y + .25, .5), (x, y + .48, .58), .08, c, 5); [bar(M, (x + a, y + b, .4), (x + a, y + b, 0), .03, c, 3) for a in (-.07, .07) for b in (-.25, .2)]
    return M
def galpon(lod):
    """A shearing shed of red-roofed corrugated iron, 26 m long, its sheep pens in front."""
    M = new('galpon', lod); bx(M, -13, 13, -6, 5, -1, 4.2, '#c9c2ae'); gable(M, -13, 13, -6, 5, 4.2, 3.4, .5, RED, '#c9c2ae', 'x'); lod < 1 and ribs(M, -13, 13, 5, 0, 4.2, '#b4ad98', 44)
    for x in (-8, 0, 8): bx(M, x - 1.6, x + 1.6, 5, 5.1, 0, 3.1, RED_D); lod < 1 and [bar(M, (x - 1.5, 5.13, .1), (x + 1.5, 5.13, 3.0), .05, WHT, 4), bar(M, (x + 1.5, 5.13, .1), (x - 1.5, 5.13, 3.0), .05, WHT, 4)]
    [win(M, x, 5, 1.6, 1.1, .8) for x in (-4, 4, -11.3, 11.3)]; [bx(M, x - .5, x + .5, -1, 0, 7.3, 8.3, TIN) for x in (-6, 0, 6)]
    for x0, x1, y0, y1 in ((-13, 13, 12.5, 12.5), (-13, -13, 5, 12.5), (13, 13, 5, 12.5), (-4, -4, 5, 12.5), (5, 5, 5, 12.5)):
        [bar(M, (x0, y0, z), (x1, y1, z), .055, WOOD_L, 4) for z in ((.35, .7, 1.1), (.5, 1.1), (1,))[lod]]; m = 7; [bx(M, x0 + (x1 - x0) * i / m - .08, x0 + (x1 - x0) * i / m + .08, y0 + (y1 - y0) * i / m - .08, y0 + (y1 - y0) * i / m + .08, -.4, 1.3, WOOD_D) for i in range(m + 1)]
    R = random.Random(3); [(dome(M, x, y, .25, [(.42, 0), (.5, .28), (.36, .55), (0, .64)], '#ece4d0', 6), lod < 2 and bar(M, (x, y + .4, .6), (x, y + .72, .68), .1, '#3a342e', 4)) for x, y in [(R.uniform(-12, -5), R.uniform(6, 11.8)) for _ in range((11, 7, 4)[lod])]]; return M
def house(M, W, D, H, rise, wall, roof, dr, lod, al='x', lit=True, trim=WHT, porch=True):
    """A painted iron house with boarded corners, a porch and an iron stovepipe. Front +Y."""
    x, y = W / 2, D / 2; bx(M, -x - .05, x + .05, -y - .05, y + .05, -1.2, .25, GRA_D); bx(M, -x, x, -y, y, .25, H, wall); gable(M, -x, x, -y, y, H, rise, .45, roof, wall, al); lod < 1 and ribs(M, -x, x, y, .25, H, shade(wall, .9), int(W * 2.2))
    [bx(M, a - .09, a + .09, b - .09, b + .09, .25, H, trim) for a in (-x, x) for b in (-y, y)]; n = max(2, int(W / 2.6)); xs = [-x + W * (k + .5) / n for k in range(n)]; dk = n // 2
    for k, a in enumerate(xs): (door(M, a, y, dr) if k == dk else win(M, a, y, 1.0, 1.05, 1.15, lit=lit and k % 2 == 0))
    [winx(M, x, b, 1.0) for b in (-D / 4, D / 4)]; [winx(M, -x, b, 1.0, s=-1) for b in (-D / 4, D / 4)]; smoke_pipe(M, x * .5, -y * .3, H + rise * .4, H + rise + .9)
    if porch: a = xs[dk]; poly(M, [(a - 1.1, y, 2.9), (a + 1.1, y, 2.9), (a + 1.1, y + 1.4, 2.45), (a - 1.1, y + 1.4, 2.45)], roof); poly(M, [(a - 1.1, y + 1.4, 2.43), (a + 1.1, y + 1.4, 2.43), (a + 1.1, y, 2.88), (a - 1.1, y, 2.88)], roof); [bx(M, b - .05, b + .05, y + 1.25, y + 1.35, 0, 2.5, trim) for b in (a - 1, a + 1)]; bx(M, a - 1.1, a + 1.1, y, y + 1.5, -.6, .16, WOOD)
def plot(M, W, D, c, lod, sd):
    """Its front garden: a picket fence with a gate, shrubs, lupins, a woodpile."""
    y = D / 2 + 4.6; x = W / 2 + 1.6; n = (16, 9, 5)[lod]; picket(M, -x, -.7, y, c, n); picket(M, .7, x, y, c, n); bx(M, -.6, .6, D / 2, y, -.2, .05, '#a39a86'); R = random.Random(sd)
    for sx in (-x, x): bx(M, sx - .03, sx + .03, D / 2 - 1, y, .6, .7, c); lod < 2 and [bx(M, sx - .05, sx + .05, b - .05, b + .05, -.2, .95, c) for b in (D / 2 - .6, D / 2 + 1.2, D / 2 + 3)]
    for k in range((7, 4, 2)[lod]): a = R.uniform(1.2, x - .5) * R.choice((-1, 1)); shrub(M, a, R.uniform(D / 2 + .9, y - .7), R.uniform(.5, 1.0), R.choice(('#5f7a44', '#4f6a3c', '#7a8c4c')), lod, sd + k)
    if lod < 2: [cyl(M, a, b, .1, h, .05, c2, 4, .01) for a, b, h, c2 in [(R.uniform(-x + .3, x - .3), R.uniform(y - .9, y - .25), R.uniform(.6, 1.0), R.choice(('#6a58b8', '#c06ab0', '#e8e0f0', '#d8502e'))) for _ in range((26, 10)[lod])] if abs(a) > .8]
def casa(lod): M = new('casa', lod); house(M, 8, 6.4, 3.0, 2.3, OCH, RED, GRN_D, lod); plot(M, 8, 6.4, WHT, lod, 11); return M
def casab(lod): M = new('casab', lod); house(M, 7, 7.6, 3.1, 2.8, BLU, TIN_D, RED, lod, 'y'); plot(M, 7, 7.6, WHT, lod, 12); return M
def casac(lod): M = new('casac', lod); house(M, 9.6, 6.6, 2.9, 2.4, RST, GRN, WHT, lod); plot(M, 9.6, 6.6, CRM, lod, 13); lod < 2 and [M.f and None]; return M
def estancia(lod):
    """A ranch house: long, white, green-roofed, a glazed gallery, in clipped windbreak hedges."""
    M = new('estancia', lod); house(M, 17, 7, 3.2, 2.5, WHT, GRN, RED, lod, trim=GRN_D, porch=False); bx(M, -6, 6, 3.5, 5.6, -.5, .3, WOOD); poly(M, [(-6.2, 3.4, 3.2), (6.2, 3.4, 3.2), (6.2, 5.9, 2.6), (-6.2, 5.9, 2.6)], GRN); poly(M, [(-6.2, 5.9, 2.58), (6.2, 5.9, 2.58), (6.2, 3.4, 3.18), (-6.2, 3.4, 3.18)], GRN_D)
    [bx(M, x - .06, x + .06, 5.5, 5.62, .3, 2.65, WHT) for x in (-6, -4, -2, 2, 4, 6)]; [bx(M, x0, x1, 5.52, 5.6, .3, 1.0, WHT) for x0, x1 in ((-6, -2), (2, 6))]; glow(-5.8, -2.2, 5.54, 5.58, 1.1, 2.4, LYS)
    for s in (-1, 1): [shrub(M, s * 11.5, -3 + 2.2 * k, 1.5, '#4a5f38', lod, 30 + k) for k in range(5)]
    [shrub(M, -9 + 2.4 * k, 9.6, .85, '#5c7442', lod, 40 + k) for k in range(8) if k not in (3, 4)]; return M
def tranquera(lod):
    """A ranch's entrance: two thick posts, a beam with a carved board and a ram's skull, the gate standing open."""
    M = new('tranquera', lod); n = seg(lod, 8, 6, 5); [cyl(M, x, 0, -.6, 4.6, .26, WOOD_D, n, .2) for x in (-3.2, 3.2)]; bar(M, (-3.9, 0, 4.5), (3.9, 0, 4.5), .2, WOOD, n); bx(M, -1.7, 1.7, -.08, .08, 3.4, 4.15, WOOD_L); [bar(M, (x, 0, 4.4), (x, 0, 4.1), .03, IRON, 4) for x in (-1.3, 1.3)]
    lod < 2 and [bx(M, -1.4 + .34 * k, -1.22 + .34 * k, s * .085 - .01, s * .085 + .01, 3.62, 3.95, '#3a2a1c') for k in range(9) if k != 4 for s in (-1, 1)]
    for s in (-1, 1): [bar(M, (s * 3.1, .1, z), (s * 3.9, 3.0, z), .045, WOOD_L, 4) for z in (.3, .7, 1.1, 1.45)]; bar(M, (s * 3.1, .1, .3), (s * 3.9, 3.0, 1.45), .04, WOOD, 4); [bar(M, (s * 3.3, 0, z), (s * 9, 0, z), .05, WOOD_L, 4) for z in (.45, .9, 1.3)]; [bx(M, s * x - .09, s * x + .09, -.09, .09, -.4, 1.5, WOOD_D) for x in (5.2, 7.1, 9)]
    return M
def animita(lod):
    """A roadside shrine to the Gauchito: a little red house, red flags on canes, candles, bottles."""
    M = new('animita', lod); bx(M, -.7, .7, -.5, .5, -.2, 1.0, '#c0281e'); gable(M, -.7, .7, -.5, .5, 1.0, .5, .12, '#9a1e18', '#c0281e', 'y'); bx(M, -.42, .42, .5, .54, .2, .9, '#2a1c18'); glow(-.2, .2, .5, .56, .3, .6, LYS)
    for k, (x, y, h) in enumerate(((-1.3, -.2, 3.1), (1.2, -.4, 3.4), (-.9, .6, 2.6), (1.6, .5, 2.8), (0, -.9, 3.6))): bar(M, (x, y, -.2), (x + .05, y, h), .03, '#b8a878', 4); [poly(M, p, '#d42a20') for p in (((x, y, h), (x + 1.05, y + .1, h - .1), (x + 1.0, y - .05, h - .75), (x, y, h - .68)), ((x, y + .02, h - .68), (x + 1.0, y - .03, h - .75), (x + 1.05, y + .12, h - .1), (x, y + .02, h)))]
    return M
def person(M, x, y, lod, top, **k): NZ.person(M, x, y, lod, top, **k)
def asado(lod):
    """Lamb on the iron cross round a fire, a wind-break, a table, five people and a guitar."""
    M = new('asado', lod); [bar(M, (math.cos(a) * .2, math.sin(a) * .2, .1), (math.cos(a + 2) * .5, math.sin(a + 2) * .5, .22), .07, '#3a2a20', 5) for a in (0, 1.3, 2.6, 3.9, 5.2)]; dome(M, 0, 0, .1, [(.35, 0), (.25, .3), (0, .65)], '#f08a2a', 6); G is not None and dome(G, 0, 0, .12, [(.3, 0), (.2, .3), (0, .7)], '#ffb04a', 6)
    for a in (.4, 1.5, 2.6): c, s = math.cos(a), math.sin(a); bar(M, (c * 1.2, s * 1.2, -.1), (c * .75, s * .75, 1.7), .03, IRON, 4); bar(M, (c * .95 - s * .45, s * .95 + c * .45, 1.2), (c * .95 + s * .45, s * .95 - c * .45, 1.2), .03, IRON, 4); bar(M, (c * 1.05, s * 1.05, .55), (c * .82, s * .82, 1.45), .24, '#a8603a', 6)
    bx(M, 2.2, 4.2, -.5, .5, .7, .78, WOOD_L); [bx(M, x - .05, x + .05, y - .05, y + .05, -.1, .7, WOOD_D) for x in (2.4, 4.0) for y in (-.4, .4)]; lod < 2 and [cyl(M, 2.5 + .35 * k, .1 * (-1) ** k, .78, .98, .06, c, 5) for k, c in enumerate((GRN_D, RED, WHT, OCH, GRN_D))]
    [person(M, x, y, lod, c) for x, y, c in ((-1.6, .6, RED), (-1.5, -.9, '#3f5f7a'), (.9, -1.7, OCH), (2.6, 1.1, GRN), (3.8, -1.1, '#6a4a6a'))]; return M
def mirador(lod):
    """A look-out of lenga timber over the drop: a deck, rails, a bench, a board with the peaks' names, four people looking."""
    M = new('mirador', lod); bx(M, -6, 6, -2.2, 2.2, -.25, .0, WOOD_L); lod < 2 and [bx(M, -6, 6, -2.2 + .44 * k, -2.18 + .44 * k, 0, .012, WOOD_D) for k in range(1, 10)]; [cyl(M, x, y, -2.5, 0, .13, WOOD_D, 6) for x in (-5.6, 0, 5.6) for y in (-2, 2)]
    for a, b in (((-6, -2.1), (6, -2.1)), ((-6, -2.1), (-6, 2.1)), ((6, -2.1), (6, 2.1))): [bar(M, (*a, z), (*b, z), .045, WOOD, 4) for z in (.55, 1.05)]; m = 6 if a[1] == b[1] else 2; [bx(M, a[0] + (b[0] - a[0]) * i / m - .06, a[0] + (b[0] - a[0]) * i / m + .06, a[1] + (b[1] - a[1]) * i / m - .06, a[1] + (b[1] - a[1]) * i / m + .06, 0, 1.12, WOOD_D) for i in range(m + 1)]
    bx(M, 2.6, 5.0, -.2, .3, .4, .48, WOOD); [bx(M, x - .05, x + .05, -.15, .25, 0, .4, WOOD_D) for x in (2.8, 4.8)]; q = [(-4.6, -1.5, 1.35), (-2.4, -1.5, 1.35), (-2.4, -1.1, .95), (-4.6, -1.1, .95)]; poly(M, q, '#35608a'); poly(M, q[::-1], WOOD_D); [bx(M, x - .05, x + .05, -1.35, -1.25, 0, 1.1, WOOD_D) for x in (-4.4, -2.6)]
    [person(M, x, y, lod, c) for x, y, c in ((-1.2, -1.5, RED), (-.5, -1.4, OCH), (1.4, -1.5, '#3f7f8a'), (5.2, -1.4, '#e0762e'))]; return M
def refugio(lod):
    """A climbers' hut: stone below, dark boards above, a steep red roof, skis and packs at the door."""
    M = new('refugio', lod); bx(M, -4.5, 4.5, -3.2, 3.2, -1.2, 1.2, GRA_D); bx(M, -4.4, 4.4, -3.1, 3.1, 1.2, 3.0, WOOD_D); gable(M, -4.4, 4.4, -3.1, 3.1, 3.0, 3.4, .7, RED, WOOD_D, 'y'); door(M, 0, 3.2, RED); [win(M, x, 3.12, 1.5, .9, .9, lit=True) for x in (-2.6, 2.6)]; win(M, 0, 3.12, 3.9, 1.1, 1.0, lit=True); smoke_pipe(M, 2, -1, 4.5, 6.6)
    [bar(M, (x, 3.45, 0), (x + .15, 3.3, 1.8), .04, c, 3) for x, c in ((-3.9, RED), (-3.7, OCH), (3.6, BLU))]; NO.stones(M, (8, 5, 3)[lod], 6, .3, .7, (GRA, GRA_L), 8, lod); return M
def mesa(lod): return named(NZ.picnic(lod), 'mesa', lod)
def farol(lod): M = new('farol', lod); n = seg(lod, 8, 6, 4); cyl(M, 0, 0, 0, .5, .15, '#2a3440', n, .1); cyl(M, 0, 0, .5, 4.3, .06, '#2a3440', n); bar(M, (0, 0, 4.2), (.0, .7, 4.45), .035, '#2a3440', 4); cyl(M, 0, .7, 4.05, 4.4, .2, '#2a3440', n, .1); G is not None and cyl(G, 0, .7, 3.98, 4.08, .17, LYS, n); return M
def flagmodel(M, cols, lod, star):
    cyl(M, 0, 0, 0, 9, .07, WHT, seg(lod, 8, 6, 4), .04); L, H = 3.6, 2.2; m = (9, 5, 3)[lod]; w = lambda x: .22 * math.sin(x * 2) * x / L; z1 = 8.8
    for i in range(m):
        a, b = L * i / m, L * (i + 1) / m
        for u, v, c in cols: q = [(a + .06, w(a), z1 - H * v), (b + .06, w(b), z1 - H * v), (b + .06, w(b), z1 - H * u), (a + .06, w(a), z1 - H * u)]; poly(M, q, c); poly(M, q[::-1], c)
    x, z, r, c = star; [poly(M, p, c) for s in (-1, 1) for p in ([(x + math.cos(t) * r, w(x) + s * .02, z1 - z + math.sin(t) * r) for t in ([math.pi / 2 + s * k * 2 * math.pi / 5 for k in range(5)] if 0 else [s * k * math.tau / 10 for k in range(10)])],)]
def banderacl(lod): M = new('banderacl', lod); flagmodel(M, ((0, .5, WHT), (.5, 1, '#d52b1e')), lod, (.6, .55, .26, '#0039a6')); w = 1.15; [poly(M, q, '#0039a6') for q in ([(.07, .03, 8.8), (w, .07, 8.8), (w, .07, 7.7), (.07, .03, 7.7)], [(.07, -.03, 7.7), (w, .02, 7.7), (w, .02, 8.8), (.07, -.03, 8.8)])]; return M
def banderaar(lod): M = new('banderaar', lod); flagmodel(M, ((0, 1 / 3, '#75aadb'), (1 / 3, 2 / 3, WHT), (2 / 3, 1, '#75aadb')), lod, (1.8, 1.1, .3, '#f2b21c')); return M


# ---------------------------------------------------------------- the mountains, at a tenth of their size
PINK, PINK_D, PINK_L, ICE, ICE_B, SLATE, SLATE_D = '#c9a285', '#a8826a', '#dcbb9d', '#f3f7fa', '#d3e2ee', '#4a4a50', '#35363c'
def needle(M, x, y, z0, h, r, sd, cols, cap=None, capfrom=.8, snow=.25, lean=(0, 0), sharp=1.5, n=11, m=13, foot=1.5, squash=.7, ledge=.55):
    """A granite tower: steep ribbed walls in a few tall facets, ledges that hold snow, a sharp or a capped top."""
    R = random.Random(sd); A = [1 + R.uniform(-.2, .2) for _ in range(n)]; P = []
    for j in range(m + 1):
        t = j / m; rr = r * ((1 - t ** sharp) * .82 + .05 + (foot - 1) * max(0, 1 - t * 3.2) ** 2); step = R.uniform(-.06, .06) * r * (j % 3 == 0)
        P.append([(x + lean[0] * t * h + math.cos(k / n * math.tau) * max(.02 * r, rr * A[k] + step + R.uniform(-.05, .05) * r), y + lean[1] * t * h + math.sin(k / n * math.tau) * max(.02 * r, rr * A[k] + step) * squash, z0 + h * t + (R.uniform(-.25, .25) * h / m if 0 < j < m else 0)) for k in range(n)])
    for j in range(m):
        for k in range(n):
            q = (P[j][k], P[j][(k + 1) % n], P[j + 1][(k + 1) % n], P[j + 1][k]); t = (j + .5) / m; c = cols[(k * 2 + (j // 4)) % len(cols)]; flat = math.hypot(q[0][0] - q[3][0], q[0][1] - q[3][1]) / max(.01, abs(q[3][2] - q[0][2]))
            if cap and t > capfrom + .06 * math.sin(k * 1.7): c = cap[k % len(cap)]
            elif flat > ledge or (t < snow * (1 + .5 * math.sin(k * 2.3)) and flat > .28): c = (ICE, ICE_B)[(j + k) % 2]
            poly(M, [q[0], q[1], q[2]], c); poly(M, [q[0], q[2], q[3]], c)
    poly(M, P[-1], cap[0] if cap else cols[0])
def apron(M, x0, x1, y0, y1, z0, h, sd, cols, nx=22, ny=7):
    """The snow and scree under the towers: a ragged slope rising to the back's middle."""
    R = random.Random(sd); Z = [[z0 + h * (math.sin(math.pi * i / nx) ** .7) * (math.sin(math.pi * j / ny) ** .8) * R.uniform(.72, 1.1) for j in range(ny + 1)] for i in range(nx + 1)]; X = lambda i: x0 + (x1 - x0) * i / nx; Y = lambda j: y0 + (y1 - y0) * j / ny
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = (X(i), Y(j), Z[i][j]), (X(i + 1), Y(j), Z[i + 1][j]), (X(i + 1), Y(j + 1), Z[i + 1][j + 1]), (X(i), Y(j + 1), Z[i][j + 1])
            for q in ((a, b, c), (a, c, d)): poly(M, q, cols[R.randrange(len(cols))])
def tower(M, g, lat, lon, top, r, sd, cols, sink=260, **o):
    """A rock tower from the raised ground up to `top` m above the sea; r: half its width, m."""
    x, y, z = g.at(lat, lon, sink); needle(M, x, y, z, top / massif.S - z, r / massif.S, sd, cols, **{'snow': 0, 'ledge': 2.2, 'sharp': 1.9, 'n': 10, 'm': 12, 'foot': 2.1, 'squash': .8, **o})
def macizopaine(lod):
    """The whole Paine massif on its own ground: the pale Horns under their black caps, the three Towers behind, Almirante Nieto and the ice of Paine Grande."""
    M = new('macizopaine', lod); blk = (SLATE_D, SLATE, '#2c2d33'); pale = ('#d8c6ac', '#c4b095', '#e4d6be', '#b8a388'); C = (PINK, PINK_D, PINK_L, '#b8917a')
    g = massif.ground(M, -50.972, -73.03, 8000, 190, floor=330, peaks=[(-50.9785, -73.0230, 2500, 1300), (-50.9770, -73.0100, 2250, 900), (-50.9575, -73.0020, 2750, 1300), (-50.9915, -73.0964, 3150, 1500)], raised=1.22, snow=1250, lower=[(-50.9740, -72.9560, 3000, .5)], rock=('#77716c', '#6a6560', '#857e78', '#5f5b58'), seed=3)
    # [run 3] the Horns: pale granite walls under black caps whose beds dip to the east, two horns on Cuerno Principal; the Towers: three sheer split pillars (a little taller, as seen)
    pale = ('#a89a86', '#bfb09a', '#d2c4ac', '#e6dac4'); C = ('#8f7766', '#a8907c', '#bfa690', '#d2baa2'); blk = (SLATE_D, '#2c2d33', SLATE, '#3a3b42')
    for la, lo, top, r, sd, hn, tn in ((-50.9800, -73.0300, 4100, 820, 31, 2, .3), (-50.9775, -73.0150, 3850, 720, 32, 1, -.2), (-50.9755, -73.0020, 3200, 500, 33, 1, .1)):
        x, y, z = g.at(la, lo, 260); sculpt(M, x, y, z, top / massif.S - z, r / massif.S, sd, pale, cap=blk, capfrom=.66, tilt=.1, horns=hn, wall=.95, flutes=9, squash=.62, turn=tn)
    for la, lo, top, r, sd in ((-50.9650, -72.9960, 4300, 400, 21), (-50.9580, -73.0010, 4250, 390, 22), (-50.9505, -73.0060, 4000, 380, 23)):
        x, y, z = g.at(la, lo, 260); sculpt(M, x, y, z, top / massif.S - z, r / massif.S, sd, C, wall=1.1, flutes=6, crack=.16, squash=.8, ledges=(.3, .5, .7, .86))
    return M
def granite(M, g, peaks, cols, cell=62, snow=1500, seed=9):
    """[sights, 23 Dec 2026] A row of granite peaks as one wall, not towers stood on a hill: each a broad block (its summit slab, a sheer ribbed face, then a flaring foot), the highest at any place wins, so shoulders and notches
    come of themselves. peaks: (lat, lon, top m, half width m, foot m, how blocky 0–1, turn, squash). Pale where the light falls, dark in the cracks, snow where it can lie."""
    R = random.Random(seed); S = massif.S; Q = []
    for la, lo, top, w, foot, bl, tn, sq in peaks: x, y = g.xy(la, lo); Q.append((x * S, y * S, top, w, foot, bl, tn, sq, [R.uniform(0, math.tau) for _ in range(5)]))
    tri = lambda v: abs((v / math.pi) % 2 - 1) * 2 - 1; block, spire = ((0, 0), (.14, .05), (.27, .16), (.40, .56), (.58, .80), (1, 1), (1.7, 1.28)), ((0, 0), (.09, .16), (.26, .56), (.55, .84), (1, 1), (1.7, 1.25))
    def prof(P, t):
        for (a, u), (b, v) in zip(P, P[1:]):
            if t <= b: return u + (v - u) * (t - a) / (b - a)
        return P[-1][1] + (t - P[-1][0]) * .5
    def wall(x, y):
        best, crk = -1e9, 0
        for px, py, top, w, foot, bl, tn, sq, ph in Q:
            dx, dy = x - px, y - py; u, v = dx * math.cos(tn) + dy * math.sin(tn), (dy * math.cos(tn) - dx * math.sin(tn)) / sq; d = math.hypot(u, v) / w
            if d > 2: continue
            th = math.atan2(v, u); r1, r2 = tri(th * 4 + ph[0]), tri(th * 9 + ph[1] + d * .6); rib = 1 + (.15 * r1 + .10 * r2) * min(1, d * 3.2); t = d * rib + .02 * math.sin(d * 19 + ph[2])
            h = top - (top - foot) * (bl * prof(block, t) + (1 - bl) * prof(spire, t)) - (top - foot) * .05 * min(1, d * 6) * (.5 + .5 * math.cos(th - ph[3]))
            if h > best: best, crk = h, r2
        return best, crk
    xs, ys = [q[0] for q in Q], [q[1] for q in Q]; x0, x1, y0, y1 = min(xs) - 1700, max(xs) + 1700, min(ys) - 1300, max(ys) + 1300; nx, ny = int((x1 - x0) / cell), int((y1 - y0) / cell)
    P = [[(x0 + (i + R.uniform(-.28, .28)) * cell, y0 + (j + R.uniform(-.28, .28)) * cell) for j in range(ny + 1)] for i in range(nx + 1)]; H = [[wall(*q) for q in row] for row in P]; low = [[g.f(*q) - 30 for q in row] for row in P]
    for i in range(nx):
        for j in range(ny):
            I = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if all(H[a][b][0] < low[a][b] for a, b in I): continue
            c = [(*P[a][b], max(H[a][b][0], low[a][b] - 60)) for a, b in I]; alt = abs(c[0][2] - c[2][2]) > abs(c[1][2] - c[3][2])
            for t in (((c[0], c[1], c[3]), (c[1], c[2], c[3])) if alt else ((c[0], c[1], c[2]), (c[0], c[2], c[3]))):
                u, v = [t[1][m] - t[0][m] for m in range(3)], [t[2][m] - t[0][m] for m in range(3)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); sl = math.hypot(n[0], n[1]) / (abs(n[2]) or 1); z = sum(q[2] for q in t) / 3
                lit = .5 + .5 * (n[0] * .55 + n[1] * .83) / (math.hypot(n[0], n[1]) or 1); k = min(len(cols) - 1, max(0, int(lit * len(cols) + R.uniform(-.35, .35))))
                poly(M, [(q[0] / S, q[1] / S, q[2] / S) for q in t], R.choice((ICE, ICE_B, ICE)) if sl < 1.05 + .25 * lit * -1 + .2 and z > snow else '#7c6656' if H[i][j][1] < -.72 and sl > 1.6 else cols[k])


def macizofitz(lod):
    """Fitz Roy's whole wall on its own ground, and the Torre group's iced needles west of it."""
    M = new('macizofitz', lod); T = ('#b58a6e', '#a0775e', '#c89c7e')
    g = massif.ground(M, -49.287, -73.066, 7200, 180, floor=620, peaks=[(-49.2713, -73.0433, 3050, 1500), (-49.2800, -73.0400, 2500, 900), (-49.2610, -73.0420, 2350, 900), (-49.2945, -73.0985, 2500, 1100), (-49.2870, -73.0330, 2100, 900)], raised=1.22, snow=1450, rock=('#9a8674', '#8a7767', '#a8937f', '#7f7064'), screes=('#b0a08c', '#a39482'), seed=5)
    granite(M, g, [(-49.2713, -73.0433, 4500, 2050, 2050, .72, .3, 1.35), (-49.2762, -73.0425, 3420, 900, 2150, .6, .2, 1.1), (-49.2818, -73.0385, 3880, 1080, 1950, .3, .1, 1.1), (-49.2880, -73.0380, 3200, 800, 1850, .25, 0, 1), (-49.2930, -73.0390, 3050, 760, 1750, .3, .4, 1),
                   (-49.2628, -73.0440, 3560, 980, 2050, .7, .2, 1.2), (-49.2560, -73.0430, 3180, 860, 1950, .5, .1, 1.2), (-49.2495, -73.0410, 2780, 760, 1800, .4, 0, 1.1)], ('#8f7360', '#a5846b', '#bd9777', '#d2a986', '#e2bd98'))
    for la, lo, top, r, sd in ((-49.2929, -73.0985, 4250, 340, 51), (-49.2865, -73.0990, 3750, 300, 52), (-49.2805, -73.0995, 3480, 290, 53)): tower(M, g, la, lo, top, r, sd, T, cap=(ICE, ICE_B), capfrom=.86, sharp=2.3, n=9)
    return M
def macizocastillo(lod):
    """Cerro Castillo: a comb of black turrets over hanging ice, on its own ground."""
    M = new('macizocastillo', lod); C = (SLATE, SLATE_D, '#57555a', '#615d60'); R = random.Random(6)
    g = massif.ground(M, -46.064, -72.205, 5400, 150, floor=560, peaks=[(-46.0628, -72.2063, 2650, 900), (-46.0610, -72.1960, 2300, 800), (-46.0650, -72.2170, 2300, 800)], raised=1.2, snow=1500, rock=('#5c5a5c', '#4f4e52', '#6a6668', '#615d60'), screes=('#8d867c', '#7f796f'), seed=7)
    for k in range(13): t = (k - 6) / 6; tower(M, g, -46.0628 - .0012 * math.cos(k * 1.9), -72.2063 + t * .0135, 3250 - 700 * abs(t) ** 1.2 - 230 * (k % 2), 240 + 50 * (k % 3), 700 + k, C, sharp=1.8, n=8, m=10, snow=.25, sink=200)
    return M


# ---------------------------------------------------------------- Torres del Paine
def hosteria(lod):
    """The inn on its islet in Lake Pehoé: white walls, long red roofs, a footbridge to the shore."""
    M = new('hosteria', lod); dome(M, 0, 0, -4, [(34, 0), (31, 3), (24, 5), (0, 5.6)], '#7f8650', 18); NO.stones(M, (26, 14, 8)[lod], 30, 1, 3, (GRA, GRA_D, GRA_L), 14, lod)
    for x, y, w, d, h in ((-9, 2, 22, 8, 4.4), (10, -4, 18, 8, 3.6), (14, 8, 12, 7, 3.4)): bx(M, x - w / 2, x + w / 2, y - d / 2, y + d / 2, 0, h + 1.4, WHT); gable(M, x - w / 2, x + w / 2, y - d / 2, y + d / 2, h + 1.4, 3, .6, RED, WHT, 'x'); [win(M, x - w / 2 + 1.6 + 2.4 * k, y + d / 2, 2.2, 1.3, 1.5, lit=k % 3 == 0) for k in range(int((w - 2) / 2.4))]
    bx(M, -1.1, 1.1, 18, 92, 1.0, 1.25, WOOD_L); [bx(M, x - .08, x + .08, y - .08, y + .08, -5, 2.3, WHT) for x in (-1.1, 1.1) for y in range(20, 92, (4, 8, 16)[lod])]; [bar(M, (x, 18, 2.2), (x, 92, 2.2), .05, WHT, 4) for x in (-1.1, 1.1)]; [shrub(M, x, y, 1.8, '#5a6a3c', lod, k) for k, (x, y) in enumerate(((-24, 4), (-20, -9), (24, 2), (2, 12), (-4, -12), (20, -14)))]; return M
def catamaran(lod):
    M = new('catamaran', lod); [bar(M, (x, -9, .3), (x, 9.5, .5), .8, WHT, seg(lod, 8, 6, 5)) for x in (-2.6, 2.6)]; bx(M, -3.3, 3.3, -8, 7, 1.0, 1.5, WHT); bx(M, -2.9, 2.9, -6.5, 4.5, 1.5, 3.5, WHT); [bx(M, s * 2.92 - .04, s * 2.92 + .04, -6, 4, 2.1, 3.0, GLASS) for s in (-1, 1)]; bx(M, -2.4, 2.4, 4.5, 4.56, 2.0, 3.1, GLASS); bx(M, -3.0, 3.0, -7.5, 4.8, 3.5, 3.6, RED); bx(M, -1.3, 1.3, .8, 3.2, 3.6, 5.2, WHT); bx(M, -1.2, 1.2, 3.2, 3.26, 4.2, 5.0, GLASS); [bar(M, (-2.9, y, 4.6), (2.9, y, 4.6), .03, TIN, 4) for y in (-7.3, -3)]; [person(M, x, y, lod, c) for x, y, c in ()]; return M
def porteria(lod):
    """The park's gate house: lenga logs, a green roof, a barrier, a board."""
    M = new('porteria', lod); bx(M, -6, 6, -3.2, 3.2, -1, .3, GRA_D); bx(M, -5.8, 5.8, -3, 3, .3, 3.1, WOOD); lod < 2 and [bx(M, -5.84, 5.84, s * 3 - .04, s * 3 + .04, .3 + .35 * k, .36 + .35 * k, WOOD_D) for k in range(1, 8) for s in (-1, 1)]; gable(M, -5.8, 5.8, -3, 3, 3.1, 2.6, 1.0, GRN, WOOD, 'x'); door(M, 0, 3, GRN_D); [win(M, x, 3, 1.2, 1.3, 1.1, lit=True) for x in (-3.8, -2, 2, 3.8)]; smoke_pipe(M, 3, -1, 4, 6.4)
    bx(M, 7.4, 10.6, 2.8, 2.95, 1.1, 2.7, WOOD_L); bx(M, 7.6, 10.4, 2.95, 2.98, 1.3, 2.5, GRN_D); [bx(M, x - .08, x + .08, 2.8, 2.96, -.4, 2.9, WOOD_D) for x in (7.5, 10.5)]; NO.stones(M, (7, 4, 3)[lod], 8, .3, .7, (GRA, GRA_L), 31, lod); return M
def muelle(lod):
    M = new('muelle', lod); bx(M, -1.6, 1.6, 0, 42, .9, 1.12, WOOD_L); [cyl(M, x, y, -5, 1.6, .17, WOOD_D, 6) for x in (-1.5, 1.5) for y in range(2, 42, (5, 10, 20)[lod])]; bx(M, -4, 4, 36, 42, .9, 1.12, WOOD_L); [bar(M, (s * 1.5, 2, 1.95), (s * 1.5, 36, 1.95), .04, WOOD, 4) for s in (-1, 1)]; lod < 2 and [bx(M, s * 1.5 - .05, s * 1.5 + .05, y - .05, y + .05, 1.1, 2.0, WOOD_D) for s in (-1, 1) for y in range(2, 37, 5)]; return M


def flamencos(lod): return named(AN.flamencos(lod), 'flamencos', lod)


# ---------------------------------------------------------------- Fitz Roy
def portal(lod):
    """The town's gate: two leaning lenga trunks, a carved beam, the peaks cut out of a board over the road's edge."""
    M = new('portal', lod); n = seg(lod, 9, 7, 5); [bar(M, (s * 6.6, 0, -.6), (s * 6.0, 0, 7.4), .34, WOOD_D, n) for s in (-1, 1)]; bar(M, (-7.4, 0, 6.6), (7.4, 0, 6.6), .28, WOOD, n); bar(M, (-6.4, 0, 5.1), (6.4, 0, 5.1), .2, WOOD, n); bx(M, -4.4, 4.4, -.1, .1, 5.2, 6.4, WOOD_L); [bx(M, -3.9 + .72 * k, -3.45 + .72 * k, s * .11 - .01, s * .11 + .01, 5.5, 6.1, '#33241a') for k in range(11) if k != 2 for s in (-1, 1)]
    for s in (-1, 1): P = [(-3.6, 6.8), (-2.5, 7.6), (-2.1, 7.3), (-1.2, 8.3), (-.7, 8.0), (0, 9.7), (.6, 8.4), (1.2, 8.9), (1.7, 7.9), (2.3, 8.2), (3.6, 6.8)]; q = [(x, s * .06, z) for x, z in P]; [poly(M, [(0, s * .06, 6.8), q[k], q[k + 1]] if s < 0 else [(0, s * .06, 6.8), q[k + 1], q[k]], '#6f8ea2' if k % 2 else '#86a2b4') for k in range(10)]
    [NO.stones(M, 1, .1, .1, .1, (GRA,), 1, 2) for _ in ()]; [dome(M, s * 6.6, 0, -.3, [(1.4, 0), (1.2, .5), (.5, .9), (0, .95)], GRA, 8) for s in (-1, 1)]; return M
def hostel(lod):
    """A climbers' hostel: three floors of ochre iron, timber balconies, prayer flags, packs on the steps."""
    M = new('hostel', lod); house(M, 13, 8, 5.8, 3.0, '#c98a3c', TIN_D, RED, lod); n = 5; [win(M, -5.2 + 2.6 * k, 4, 3.6, 1.1, 1.2, lit=k % 2 == 1) for k in range(n)]; bx(M, -6.2, 6.2, 4, 5.3, 2.95, 3.1, WOOD_L); [bar(M, (-6.2, 5.2, z), (6.2, 5.2, z), .035, WOOD, 4) for z in (3.5, 4.0)]; [bx(M, x - .05, x + .05, 5.15, 5.25, 0, 4.05, WOOD) for x in (-6.1, -3, 0, 3, 6.1)]
    if lod < 2: [poly(M, [(-6 + 1.0 * k, 5.4, 2.7 - .25 * math.sin(math.pi * k / 12)), (-5.5 + 1.0 * k, 5.4, 2.7 - .25 * math.sin(math.pi * k / 12)), (-5.5 + 1.0 * k, 5.42, 2.3), (-6 + 1.0 * k, 5.42, 2.3)][::o], c) for k in range(12) for c in (('#2f6fb0', WHT, '#c8322a', '#3f8a4c', '#f2c22a')[k % 5],) for o in (1, -1)]
    plot(M, 13, 8, WOOD_L, lod, 21); return M
def cerveceria(lod):
    """The brew pub: black boards, a green sod roof, lights strung over tables and barrels."""
    M = new('cerveceria', lod); house(M, 11, 7, 3.2, 2.4, '#4a4038', '#6f7f42', OCH, lod, trim=WOOD_L); bx(M, -5.4, 5.4, 3.6, 8.6, -.4, .12, WOOD); n = seg(lod, 9, 7, 5)
    for x in (-3.8, -.2, 3.4): bx(M, x - .8, x + .8, 5.2, 6.2, .78, .86, WOOD_L); cyl(M, x, 5.7, .1, .8, .3, WOOD_D, n); [person(M, x + a, 5.7 + b, lod, c) for a, b, c in ((-1.1, .1, RED), (1.1, -.1, BLU))]
    [bx(M, x - .06, x + .06, 8.4, 8.52, 0, 3.3, WOOD_D) for x in (-5.2, 5.2)]; [bar(M, (-5.2 + 1.3 * k, 8.46, 3.2 - .5 * math.sin(math.pi * k / 8)), (-3.9 + 1.3 * k, 8.46, 3.2 - .5 * math.sin(math.pi * (k + 1) / 8)), .015, DARK, 3) for k in range(8)]; [glow(-5.25 + 1.3 * k, -5.1 + 1.3 * k, 8.4, 8.52, 2.95 - .5 * math.sin(math.pi * k / 8), 3.1 - .5 * math.sin(math.pi * k / 8), LYS) for k in range(9)]
    [cyl(M, x, 4.2, .1, 1.0, .34, WOOD, n) for x in (-5, 5)]; return M
def capilla(lod):
    """A small Alpine chapel in memory of climbers: white walls, a steep shingle roof, a cross, flowers."""
    M = new('capilla', lod); bx(M, -2.4, 2.4, -4, 3.4, -1, 2.6, WHT); gable(M, -2.4, 2.4, -4, 3.4, 2.6, 3.4, .5, '#6a4c38', WHT, 'y'); bx(M, -.6, .6, 2.2, 3.4, 5.0, 7.4, WHT); hip(M, -.6, .6, 2.2, 3.4, 7.4, 1.6, .2, '#6a4c38'); bar(M, (0, 2.8, 8.9), (0, 2.8, 10), .05, IRON, 4); bar(M, (-.35, 2.8, 9.6), (.35, 2.8, 9.6), .05, IRON, 4); door(M, 0, 3.4, WOOD_D, 1.3, 2.3); [winx(M, s * 2.4, y, 1.1, .6, 1.3, s=s) for s in (-1, 1) for y in (-2.6, -.4, 1.6)]; plot(M, 5, 7, WHT, lod, 25); return M
def visitantes(lod): return named(NZ.centre(lod), 'visitantes', lod)


# ---------------------------------------------------------------- Cerro Castillo
def iglesia(lod):
    """The village church: yellow boards, a stubby tower with a green iron spire."""
    M = new('iglesia', lod); bx(M, -3.6, 3.6, -9, 5, -1, 3.8, CRM); gable(M, -3.6, 3.6, -9, 5, 3.8, 3.0, .45, GRN, CRM, 'y'); lod < 1 and ribs(M, -3.6, 3.6, 5, .2, 3.8, shade(CRM, .9), 16); bx(M, -1.6, 1.6, 4, 7, -1, 8.4, CRM); cyl(M, 0, 5.5, 8.4, 12.6, 2.2, GRN, 4, .05); bar(M, (0, 5.5, 12.4), (0, 5.5, 13.8), .05, IRON, 4); bar(M, (-.4, 5.5, 13.3), (.4, 5.5, 13.3), .05, IRON, 4)
    door(M, 0, 7, GRN_D, 1.5, 2.6); win(M, 0, 7, 4.0, .9, 1.3); [bx(M, s * 1.61 - .03, s * 1.61 + .03, 4.9, 6.1, 6.2, 7.6, DARK) for s in (-1, 1)]; bx(M, -.6, .6, 6.98, 7.04, 6.2, 7.6, DARK); [winx(M, s * 3.6, y, 1.2, .8, 1.6, s=s) for s in (-1, 1) for y in (-7, -4, -1, 2)]; return M
def tronco(lod):
    """Bleached trunks left standing and lying from the settlers' great fires, young grass between."""
    M = new('tronco', lod); R = random.Random(17); n = seg(lod, 7, 6, 5)
    for k in range((7, 5, 3)[lod]): a, d, h = R.uniform(0, 6.28), R.uniform(.5, 6), R.uniform(4, 9.5); x, y = math.cos(a) * d, math.sin(a) * d; lx, ly = R.uniform(-.12, .12) * h, R.uniform(-.12, .12) * h; c = R.choice(('#b9b0a2', '#a39a8c', '#cbc3b4')); bar(M, (x, y, -.3), (x + lx, y + ly, h), .2, c, n); [bar(M, (x + lx * t, y + ly * t, h * t), (x + lx * t + math.cos(b) * 1.3, y + ly * t + math.sin(b) * 1.3, h * t + .9), .07, c, 4) for t, b in ((.55, a + 1), (.75, a + 3.4))[:(2, 1, 1)[lod]]]
    for x, y, a, L in ((-3, 2, .4, 8), (3.5, -2.5, 2.2, 9.5), (0, 4.8, 1.2, 6)): bar(M, (x, y, .28), (x + math.cos(a) * L, y + math.sin(a) * L, .4), .3, '#aca395', n)
    return M
def almacen(lod):
    """The general store: green iron, a false front with a painted sign, crates, a fuel drum, a hitching rail with a horse."""
    M = new('almacen', lod); house(M, 11, 8, 3.4, 2.3, '#6f9a78', RED, RED_D, lod, 'y', porch=False); bx(M, -5.7, 5.7, 4.0, 4.2, .25, 5.4, '#6f9a78'); bx(M, -4.4, 4.4, 4.2, 4.26, 3.9, 5.0, CRM); lod < 2 and [bx(M, -3.8 + .64 * k, -3.4 + .64 * k, 4.26, 4.28, 4.15, 4.75, RED_D) for k in range(12) if k != 7]; poly(M, [(-5.7, 4.2, 3.5), (5.7, 4.2, 3.5), (5.7, 6.4, 2.8), (-5.7, 6.4, 2.8)], TIN); poly(M, [(-5.7, 6.4, 2.78), (5.7, 6.4, 2.78), (5.7, 4.2, 3.48), (-5.7, 4.2, 3.48)], TIN_D)
    [bx(M, x - .07, x + .07, 6.2, 6.34, -.2, 2.85, WHT) for x in (-5.5, -1.9, 1.9, 5.5)]; [win(M, x, 4.2, .9, 1.9, 1.5, lit=True) for x in (-3.6, 3.6)]; door(M, 0, 4.2, RED_D, 1.2, 2.2); [bx(M, x, x + .7, 5.0, 5.6, 0, h, c) for x, h, c in ((-5.2, .5, WOOD_L), (-4.4, .8, WOOD), (4.3, .5, OCH))]; cyl(M, 2.2, 5.2, 0, .95, .3, BLU, 8); bar(M, (7, 7.5, 1.1), (10, 7.5, 1.1), .06, WOOD, 4); [bx(M, x - .06, x + .06, 7.44, 7.56, -.2, 1.15, WOOD_D) for x in (7.1, 9.9)]; return M
def autobus(lod): import alpen; return named(alpen._bus(new('autobus', lod), lod), 'autobus', lod)


# ---------------------------------------------------------------- Ushuaia
def crucero(lod): return named(NO.cruise(lod), 'crucero', lod)
def velero(lod): return named(CO.velero(lod), 'velero', lod)
def faro(lod):
    """The lighthouse at the end of the world: red, white and red on a bare islet with cormorants and surf."""
    M = new('faro', lod); n = seg(lod, 14, 10, 7); dome(M, 0, 0, -4, [(27, 0), (24, 3.2), (16, 5.6), (0, 7.2)], '#8a8274', 16); NO.stones(M, (24, 14, 8)[lod], 22, 1, 3.2, (GRA_D, '#6f6a60', GRA), 19, lod); R = random.Random(4)
    for z0, z1, c, r0, r1 in ((2.6, 6.4, '#c0281e', 1.75, 1.6), (6.4, 9.6, WHT, 1.6, 1.45), (9.6, 12.8, '#c0281e', 1.45, 1.3)): cyl(M, 0, 0, z0, z1, r0, c, n, r1)
    cyl(M, 0, 0, 12.8, 13.0, 1.9, DARK, n); cyl(M, 0, 0, 13.0, 14.6, 1.0, '#2a3440', n); G is not None and cyl(G, 0, 0, 13.2, 14.4, 1.08, LYS, n); dome(M, 0, 0, 14.6, [(1.2, 0), (.8, .5), (0, .9)], '#c0281e', n); door(M, 0, 1.72, WOOD_D, .8, 1.9)
    [(cyl(M, x, y, z, z + .55, .13, '#22262a', 5, .08), cyl(M, x, y + .06, z + .1, z + .4, .1, WHT, 5)) for x, y, z in [(R.uniform(-17, 17), R.uniform(-15, 15), 1.9) for _ in range((46, 22, 10)[lod])] if 4 < math.hypot(x, y) < 17]; return M
def naufragio(lod):
    """The rusted tug aground in the bay: a tilted hull, a wheelhouse, a funnel, a mast."""
    M = new('naufragio', lod); n = 10; H = [(-13, 1.0, 3.0), (-9, 3.4, 2.4), (-3, 4.2, 2.2), (4, 4.2, 2.5), (10, 2.8, 3.4), (14, .25, 4.6)]; C = ('#8a4a30', '#74402c', '#a05e3c', '#5f3a2c'); t = .12; Q = lambda x, y, z: (x, y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t))
    for k, (a, b) in enumerate(zip(H, H[1:])):
        for s in (-1, 1): q = [Q(a[0], s * a[1] * .7, -1.6), Q(b[0], s * b[1] * .7, -1.6), Q(b[0], s * b[1], b[2]), Q(a[0], s * a[1], a[2])]; poly(M, q[::s], C[(k + (s > 0)) % 4]); poly(M, q[::-s], C[3])
        poly(M, [Q(a[0], -a[1], a[2] - .5), Q(b[0], -b[1], b[2] - .5), Q(b[0], b[1], b[2] - .5), Q(a[0], a[1], a[2] - .5)], '#6a5040')
    bx(M, -2.5, 4, -2.2, 2.0, 1.9, 4.8, '#b8a890'); bx(M, 1.2, 3.8, -1.9, 1.6, 4.8, 7.0, '#a8583a'); [bx(M, x - .4, x + .4, 2.0, 2.05, 3.0, 4.0, DARK) for x in (-1.5, .3, 2.2)]; bx(M, 1.6, 3.5, 1.6, 1.65, 5.6, 6.5, DARK); cyl(M, -1.4, -.2, 4.8, 8.2, .85, '#74402c', n, .75); bar(M, (7, 0, 2.5), (7.4, .9, 12.5), .14, '#5f3a2c', 5); bar(M, (7.3, .6, 9.5), (2, .5, 6.8), .03, DARK, 3); return M
def casona(lod):
    """A grand painted house of the first settlers: two floors, a turret with a pointed green hat, white fretwork."""
    M = new('casona', lod); house(M, 12, 8, 5.9, 3.2, '#e2c98e', GRN, RED, lod); [win(M, -4.5 + 3 * k, 4, 3.7, 1.0, 1.3, lit=k == 1) for k in range(4)]; cyl(M, 6, 4, -.8, 6.8, 1.8, '#e2c98e', 8); cyl(M, 6, 4, 6.8, 7.0, 2.1, WHT, 8); cyl(M, 6, 4, 7.0, 10.6, 2.1, GRN, 8, .04); [(lambda a: bx(M, 6 + math.cos(a) * 1.72 - .4, 6 + math.cos(a) * 1.72 + .4, 4 + math.sin(a) * 1.72 - .1, 4 + math.sin(a) * 1.72 + .1, z, z + 1.3, GLASS))(1.2) for z in (1.2, 4.0)]; plot(M, 12, 8, WHT, lod, 41); return M
def tren(lod):
    """The little steam train of the end of the world: a green engine with a plume, three varnished cars, on 60 m of narrow track."""
    M = new('tren', lod); n = seg(lod, 12, 9, 6); bx(M, -30, 30, -.9, .9, -1.6, .05, '#8a8274'); [bx(M, -30, 30, s * .3 - .03, s * .3 + .03, .05, .17, IRON) for s in (-1, 1)]; lod < 2 and [bx(M, -29.7 + 1.2 * k, -29.5 + 1.2 * k, -.6, .6, .03, .1, WOOD_D) for k in range(50)]
    bar(M, (13, 0, 1.25), (17.4, 0, 1.25), .55, GRN_D, n); bx(M, 10.6, 13, -.8, .8, .5, 2.7, GRN_D); bx(M, 10.4, 13.2, -.95, .95, 2.7, 2.8, RED); cyl(M, 16.6, 0, 1.7, 2.8, .16, DARK, n, .26); cyl(M, 14.8, 0, 1.75, 2.2, .18, '#d8a23a', n); bx(M, 17.4, 17.7, -.75, .75, .3, .8, RED); [bar(M, (x, s * .55, .45), (x, s * .62, .45), .4, RED_D, n) for x in (11.4, 13.4, 14.8, 16.2) for s in (-1, 1)]; R = random.Random(2)
    [dome(M, 16.4 - 1.3 * k, .2 * math.sin(k), 3.0 + .55 * k, [(.35 + .17 * k, 0), (.5 + .2 * k, .4), (.3 + .12 * k, .9), (0, 1.1 + .1 * k)], ('#f2f3f2', '#e2e6e6')[k % 2], 7) for k in range((6, 4, 2)[lod])]
    for x in (4, -3.6, -11.2): bx(M, x - 3.4, x + 3.4, -.85, .85, .5, 1.3, '#8a3a24'); bx(M, x - 3.4, x + 3.4, -.8, .8, 1.3, 2.35, CRM); [bx(M, x - 2.9 + 1.2 * k, x - 2.0 + 1.2 * k, s * .81 - .02, s * .81 + .02, 1.4, 2.2, GLASS) for k in range(5) for s in (-1, 1)]; bx(M, x - 3.6, x + 3.6, -1.0, 1.0, 2.35, 2.5, GRN_D); [bar(M, (x + a, s * .5, .4), (x + a, s * .56, .4), .33, DARK, n) for a in (-2.5, 2.5) for s in (-1, 1)]
    return M
def estacion(lod):
    """The railway's timber station: deep eaves, a clock, a platform with milk churns and passengers."""
    M = new('estacion', lod); bx(M, -11, 11, -4, 7, -1, .35, GRA_D); bx(M, -9, 9, -3.4, 2.6, .35, 3.6, '#a8683c'); lod < 2 and [bx(M, -9.04, 9.04, 2.6, 2.64, .35 + .4 * k, .41 + .4 * k, WOOD_D) for k in range(1, 8)]; gable(M, -9, 9, -3.4, 2.6, 3.6, 3.0, 1.2, GRN, '#a8683c', 'x'); poly(M, [(-10, 2.6, 3.5), (10, 2.6, 3.5), (10, 6.4, 3.0), (-10, 6.4, 3.0)], GRN); poly(M, [(-10, 6.4, 2.96), (10, 6.4, 2.96), (10, 2.6, 3.46), (-10, 2.6, 3.46)], GRN_D); [bx(M, x - .09, x + .09, 6.1, 6.28, .3, 3.05, WHT) for x in (-9.6, -4.8, 0, 4.8, 9.6)]
    [win(M, x, 2.6, 1.3, 1.2, 1.4, lit=True) for x in (-7, -4.6, 4.6, 7)]; door(M, 0, 2.6, RED, 1.5, 2.4); [person(M, x, y, lod, c) for x, y, c in ((-6, 4.6, RED), (-5.2, 4.9, BLU), (2.4, 4.4, OCH), (7.6, 5, '#4a5a44'))]; [cyl(M, x, 5.4, .35, 1.0, .18, TIN, 7, .13) for x in (-8.6, -8.1)]; return M
def castorera(lod):
    """A beaver dam: a wall of sticks and mud, the drowned grey trees standing in the pond behind it, the lodge."""
    M = new('castorera', lod); R = random.Random(23); n = (90, 45, 20)[lod]; bx(M, -11, 11, -14, -.2, -.4, .55, '#4f6a6a'); dome(M, 0, 0, -.6, [(1, 0), (.8, .8), (0, 1)], '#5a4a38', 6)
    for k in range(n): x = R.uniform(-12, 12); a = R.uniform(-.5, .5); z = R.uniform(0, 1.0); bar(M, (x, -.7 + R.uniform(-.3, .3), z), (x + math.sin(a) * 2.4, .9 + R.uniform(-.4, .5), z - .5), R.uniform(.04, .09), R.choice(('#a39a8c', '#8a7c68', '#b8ac98', '#75664f')), 4)
    bx(M, -12, 12, -.6, .3, -.5, .6, '#6a5a44'); [bar(M, (x, y, -.2), (x + R.uniform(-.4, .4), y, R.uniform(3.5, 8)), .13, '#aea697', 5) for x, y in [(R.uniform(-10, 10), R.uniform(-13, -2)) for _ in range((15, 9, 5)[lod])]]; dome(M, 4, -7, .3, [(2.2, 0), (1.7, .8), (.7, 1.5), (0, 1.6)], '#7a6a52', 9); return M
def fin(lod):
    """The famous board where the road ends: carved timber, the bay behind it, people being photographed."""
    M = new('fin', lod); [bar(M, (x, 0, -.5), (x, 0, 3.3), .16, WOOD_D, 7) for x in (-2.3, 2.3)]; bx(M, -2.5, 2.5, -.09, .09, 1.0, 3.0, WOOD); gable(M, -2.8, 2.8, -.45, .45, 3.1, .5, .1, WOOD_D, WOOD_D, 'x'); [bx(M, -2.1, -2.1 + w, .09, .11, z, z + .16, CRM) for z, w in ((2.6, 4.2), (2.25, 3.4), (1.85, 4.0), (1.5, 2.8), (1.2, 3.6))]; [person(M, x, y, lod, c) for x, y, c in ((-1.2, 1.0, RED), (-.4, 1.1, OCH), (.6, 1.0, BLU), (.4, 4.6, GRN))]; return M
def pasarela(lod):
    """A boardwalk over the bog to the shore, 24 m, with a rail on one side."""
    M = new('pasarela', lod); bx(M, -12, 12, -.75, .75, .28, .38, WOOD_L); lod < 2 and [bx(M, -12 + .8 * k, -11.96 + .8 * k, -.75, .75, .38, .39, WOOD_D) for k in range(30)]; [bx(M, x - .07, x + .07, s * .65 - .07, s * .65 + .07, -1, .3 if s > 0 else 1.35, WOOD_D) for x in range(-12, 13, 3) for s in (-1, 1)]; [bar(M, (-12, -.65, z), (12, -.65, z), .04, WOOD, 4) for z in (.85, 1.3)]; return M
def correo(lod):
    """The post office at the end of the world: a tin hut on piles over the water, flags, stickers, a queue."""
    M = new('correo', lod); bx(M, -3.6, 3.6, -3, 5, .7, .9, WOOD_L); [cyl(M, x, y, -3, .8, .15, WOOD_D, 6) for x in (-3.3, 0, 3.3) for y in (-2.7, 1, 4.6)]; bx(M, -2.6, 2.6, -2.6, 1.6, .9, 3.3, '#c9a23a'); gable(M, -2.6, 2.6, -2.6, 1.6, 3.3, 1.2, .35, TIN, '#c9a23a', 'x'); lod < 1 and ribs(M, -2.6, 2.6, 1.6, .9, 3.3, '#ab8830', 14); bx(M, -.5, .5, 1.6, 1.68, .9, 2.95, RED); [win(M, x, 1.6, 1.8, .9, .9, lit=True) for x in (-1.6, 1.6)]; bx(M, -2.1, 2.1, 1.66, 1.72, 3.02, 3.3, BLU); [person(M, x, y, lod, c) for x, y, c in ()]; return M
def lobos(lod):
    """Sea lions hauled out on a rock."""
    M = new('lobos', lod); R = random.Random(8); dome(M, 0, 0, -3, [(13, 0), (11, 2.6), (7, 4.2), (0, 4.8)], '#857d70', 12); NO.stones(M, (12, 8, 5)[lod], 10, .8, 2, (GRA_D, GRA), 3, lod)
    for k in range((15, 9, 5)[lod]): a, d = R.uniform(0, 6.28), R.uniform(0, 7); x, y, b = math.cos(a) * d, math.sin(a) * d, R.uniform(0, 6.28); z = 1.7 - d * .1; c = R.choice(('#5a4234', '#7a5a42', '#8f6c4e')); s = R.uniform(.7, 1.3); bar(M, (x, y, z + .3), (x + math.cos(b) * 1.5 * s, y + math.sin(b) * 1.5 * s, z + .5), .34 * s, c, 6); bar(M, (x + math.cos(b) * 1.4 * s, y + math.sin(b) * 1.4 * s, z + .5), (x + math.cos(b) * 1.8 * s, y + math.sin(b) * 1.8 * s, z + 1.2 * s), .2 * s, c, 6)
    return M


ALL = [camioneta, auto, camper, alambrado, piedras, guanacos, ovejas, gaucho, animita, mirador, mesa, condor, lenas]
RANCH, TOWN = [galpon, estancia, molino, tranquera, asado], [casa, casab, casac, farol]
KITS = {'paine': ALL + RANCH + [banderacl, macizopaine, hosteria, catamaran, porteria, muelle, refugio, tronco, flamencos, casa],
        'chalten': ALL + RANCH + TOWN + [banderaar, tronco, macizofitz, portal, hostel, cerveceria, capilla, visitantes, refugio],
        'castillo': ALL + RANCH + TOWN + [banderacl, macizocastillo, iglesia, tronco, almacen, autobus, refugio],
        'ushuaia': ALL + TOWN + [banderaar, crucero, velero, faro, naufragio, casona, tren, estacion, castorera, fin, pasarela, correo, muelle, lobos, asado, autobus, tronco, refugio]}
FAR = ('macizopaine', 'macizofitz', 'macizocastillo')


def main():
    global G
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f in fns:
            lods = []
            for l in ((0,) if f.__name__ in FAR else (0, 2)):
                G = NO.G = NZ.G = ZA.G = CO.G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = G
            G = NO.G = NZ.G = ZA.G = CO.G = None; assets[f'pt_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'pt_{f.__name__}-glow'] = ([g.obj()],)
        path = f'models/austral/{kit}.json'; K.export_lods(path, assets, scale=50, note=f'The Patagonia row ({kit}) — tools/blender/austral/austral.py')
        full = os.path.join(K.ROOT, path); d = json.load(open(full))      # (rock and ice in their own colours: an osTrim of zeros)
        for n, a in d['assets'].items():
            if n.split('-')[0][3:] in FAR + ('piedras', 'faro', 'lobos', 'castorera', 'tronco', 'naufragio'): a['osTrim'] = base64.b64encode(bytes(a['triangles'] * 3)).decode()
        json.dump(d, open(full, 'w'), separators=(',', ':'))


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()

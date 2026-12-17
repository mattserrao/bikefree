"""The New Zealand row's Blender kits (models/aotearoa/aoraki.json, milford.json, crown.json, queens.json: a route loads only its own).
[new zealand, 16 Dec 2026]

Built on the Greece, Spain and Japan kits' helpers (kitlib: Z up, metres, real scale, vertex colours, three explicit LODs) and placed by
tools/newzealand_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y. Lit parts: `<name>-glow`.
Owner, 16 Dec: no Maori designs anywhere; silver fern, lupins, sheep and jade themes.

  Everywhere   nz_waka (a parked car), nz_ute, nz_camper (a campervan), nz_taiapa (7.2 m of post-and-wire fence), nz_hipi (sheep), nz_haki (a fern flag),
               nz_pouaka (a rural mailbox), nz_kawhe (a coffee cart and tables), nz_picnic
  Aoraki       nz_hut (a red mountain hut), nz_lodge (the long village hotel), nz_visitor (the stone-and-timber visitor centre), nz_boatshed, nz_lupins (a
               drift of them, 14 m), nz_tarn (a glacial boulder field), nz_hay (round bales), nz_yha (a lodge)
  Milford      nz_cruise (a two-masted cruise boat), nz_kayaks, nz_terminal (the boat terminal), nz_kea (a gang of keas), nz_homer (the tunnel's rock portal
               and avalanche canopy), nz_gate (the avalanche gate), nz_mosslog, nz_crag (a wet granite buttress)
  Crown        nz_cottage, nz_cottageb (miners' cottages), nz_shop, nz_shopb, nz_shopc (Arrowtown's verandah shopfronts), nz_church (schist), nz_woolshed (red
               iron), nz_vines (a vineyard block in gold), nz_summit (the summit cairn and board), nz_goldpan (a sluice)
  Queenstown   nz_steamer (a white lake steamer, one red funnel), nz_jet (a red jet boat), nz_wharf (a timber jetty), nz_gondola (the hill station and
               cars), nz_hotelq (a gabled lakefront hotel), nz_market (stalls), nz_lamp, nz_busker, nz_steps (the bay's stone steps)

    python3 tools/blender/aotearoa/aotearoa.py [kit]        (a Python with the Blender module: pip install bpy)
"""
import math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('ellada', 'nippon', 'espana', 'france', 'italia'): sys.path.insert(0, os.path.join(B, d))
from france import K, bar, bx, cyl, gable, hip, wheel, dome, seg, DARK, GLASS, IRON
import espana as ES
import nippon as NP
from ellada import log, ring

TIM, TIM_D, TIM_L, RED, RED_D = '#8a6a4a', '#5f4832', '#b08d64', '#a8382c', '#7f2a22'
SCH, SCH_D, SCH_L, WHT, WHT_D = '#8f877a', '#6f685d', '#aba294', '#f2efe6', '#d9d4c6'
IRN, IRN_D, GRN, CHA, JADE = '#8f9a9c', '#6c777a', '#4f6e58', '#3c4144', '#3f8a72'
GRA, GRA_D, GRA_L, MOS, LIT = '#6a6f68', '#51564f', '#858a80', '#5d7a42', '#ffd79a'
G = None


def glow(*a, **k): G is not None and bx(G, *a, **k)
def win(M, x, Y, z, w, h, lit=True, s=1, frame=WHT, d=.06):
    a = sorted((Y, Y + s * d)); bx(M, x - w / 2 - .09, x + w / 2 + .09, a[0], a[1], z - .09, z + h + .09, frame)
    b = sorted((Y + s * d, Y + s * (d + .03))); (glow if lit else lambda *q: bx(M, *q))(x - w / 2, x + w / 2, b[0], b[1], z, z + h, LIT if lit else '#31424e')
def door(M, x, Y, w=1, h=2.1, col=GRN, s=1): a = sorted((Y, Y + s * .07)); bx(M, x - w / 2 - .1, x + w / 2 + .1, a[0], a[1], 0, h + .1, WHT); b = sorted((Y + s * .07, Y + s * .11)); bx(M, x - w / 2, x + w / 2, b[0], b[1], 0, h, col)
def name(M, lod): M.name = f'{sys._getframe(1).f_code.co_name}-{lod}'; return M
def posts(M, xs, y, z, r, col): [bx(M, x - r, x + r, y - r, y + r, 0, z, col) for x in xs]


# ---------------------------------------------------------------- everywhere
def waka(lod): return name(ES.coche(lod, '#dfe3e4'), lod)
def wakab(lod): return name(ES.coche(lod, '#4f7f74'), lod)
def ute(lod):
    """A farm ute: a cab, a steel deck, a dog on the back."""
    M = K.Mesh(f'ute-{lod}'); c = '#e8e6de'; n = seg(lod, 12, 8, 6); bx(M, -.9, .9, -.2, 1.35, .55, 1.15, c); bx(M, -.85, .85, 1.35, 2.5, .55, 1.08, c); P = [(-.2, 1.15), (-.1, 1.78), (.85, 1.8), (1.35, 1.15)]
    for s in (-1, 1): q = [(s * .84, y, z) for y, z in P]; M.face(q if s < 0 else q[::-1], GLASS)
    for (a, b), (d, e) in zip(P, P[1:]): M.quad((.84, a, b), (.84, d, e), (-.84, d, e), (-.84, a, b), c if b > 1.7 and e > 1.7 else GLASS)
    bx(M, -.95, .95, -2.5, -.25, .8, .92, IRN_D); [bx(M, *q, .92, 1.25, IRN) for q in ((-.95, -.9, -2.5, -.25), (.9, .95, -2.5, -.25), (-.95, .95, -2.5, -2.45))]; bx(M, -.9, .9, -2.4, 2.4, .42, .6, DARK)
    [ES.tyre(M, s * .82, y, .37, .37, .12, n) for s in (-1, 1) for y in (-1.6, 1.65)]; [cyl(M, s * .62, 2.5, .78, .96, .1, '#f4efd8', 6) for s in (-1, 1)]
    if lod < 2: bx(M, -.2, .1, -1.6, -.9, 1.2, 1.5, '#2a2a2a'); bx(M, -.16, .06, -.98, -.7, 1.4, 1.72, '#2a2a2a'); bx(M, -.1, .0, -.72, -.6, 1.44, 1.56, '#f2efe6')
    return M


def camper(lod):
    """A hire campervan, pop-top up, a jade stripe; two chairs out."""
    M = K.Mesh(f'camper-{lod}'); n = seg(lod, 12, 8, 6); c = WHT; P = [(1.6, 2.2), (2.15, 1.35), (2.5, 1.2), (2.55, .45)]; w = 1.0; bx(M, -w, w, -2.5, 1.6, .45, 2.2, c); bx(M, -w - .01, w + .01, -2.51, 1.6, .95, 1.2, JADE)
    for k, ((a, b), (d, e)) in enumerate(zip(P, P[1:])): M.quad((w, a, b), (w, d, e), (-w, d, e), (-w, a, b), GLASS if k == 0 else c)
    for s in (-1, 1): q = [(s * w, 1.6, .45), *[(s * w, a, b) for a, b in P]]; M.face(q if s < 0 else q[::-1], c); bx(M, *sorted((s * w, s * (w + .03))), -1.9, 1.2, 1.35, 1.95, GLASS); [ES.tyre(M, s * .9, y, .35, .35, .11, n) for y in (-1.5, 1.7)]
    bx(M, -.8, .8, -1.8, .8, 2.2, 2.75, '#d8d2c0'); bx(M, -.85, .85, -1.85, .85, 2.75, 2.82, c)
    if lod < 2: [(bx(M, x - .28, x + .28, y - .28, y + .28, .42, .47, JADE), bx(M, x + .24, x + .28, y - .28, y + .28, .47, 1, JADE)) for x, y in ((1.9, -.9), (1.9, .2))]
    return M


def taiapa(lod):
    """Post and wire: 7.2 m of it along x."""
    M = K.Mesh(f'taiapa-{lod}'); [bx(M, x - .07, x + .07, -.07, .07, -.4, 1.25, TIM) for x in (-3.6, 0)]
    if lod < 2: [bx(M, x - .02, x + .02, -.03, .03, .1, 1.15, TIM_L) for x in (-2.7, -1.8, -.9, .9, 1.8, 2.7)]
    for z in ((.2, .42, .64, .86, 1.08), (.3, .7, 1.08), (.6, 1.05))[lod]: bar(M, (-3.6, 0, z), (3.6, 0, z), .012 if lod < 2 else .02, '#9aa09c', 3)
    return M


def hipi(lod): return name(ES.herd('hipi', lod, 9, .8, ('#ece6d6', '#e2dac6', '#f3eee0'), 6, 41, '#4a4038', False, 0), lod)


def haki(lod):
    """A black flag with a silver fern, on a tall pole."""
    M = K.Mesh(f'haki-{lod}'); cyl(M, 0, 0, 0, 8.6, .06, '#e2e2de', seg(lod, 8, 6, 4), .04); L, H, z0 = 3.3, 1.9, 6.5; n = (6, 3, 1)[lod]; w = lambda x: .2 * math.sin(x * 2.4) * x / L
    for i in range(n): a, b = L * i / n, L * (i + 1) / n; q = [(a + .05, w(a), z0), (b + .05, w(b), z0), (b + .05, w(b), z0 + H), (a + .05, w(a), z0 + H)]; M.face(q, '#1b1d1f'); M.face(q[::-1], '#1b1d1f')
    S = lambda t: (.55 + 2.3 * t, z0 + .45 + 1.05 * t ** .85)
    for k in range((12, 8, 5)[lod]):
        t = (k + .5) / (12, 8, 5)[lod]; x, z = S(t); l = .62 * (1 - t) ** .7 + .05
        for s in (-1, 1):
            a = .72 + s * 1.0; p, q = (x, z), (x + math.cos(a) * l, z + math.sin(a) * l); d = .055
            for o in (-.02, .02): y = w(x) + o; f = [(p[0] - d * .5, y, p[1] + d * .5), (p[0] + d * .5, y, p[1] - d * .5), (q[0], w(q[0]) + o, q[1])]; M.face(f, '#eef0f0'); M.face(f[::-1], '#eef0f0')
    return M


def pouaka(lod): M = K.Mesh(f'pouaka-{lod}'); [bx(M, x - .05, x + .05, -.05, .05, 0, 1.1, TIM) for x in (-.5, .5)]; bx(M, -.9, .9, -.06, .06, 1.02, 1.1, TIM); [(bx(M, x - .2, x + .2, -.28, .28, 1.1, 1.4, c), bx(M, x - .22, x + .22, -.3, .3, 1.4, 1.45, WHT_D), bx(M, x - .13, x + .13, .28, .3, 1.22, 1.28, DARK)) for x, c in ((-.5, JADE), (.02, WHT), (.54, RED))]; return M


def seat(M, x, y, lod, cloth=WHT):
    bx(M, x - .4, x + .4, y - .4, y + .4, .7, .75, cloth); bx(M, x - .05, x + .05, y - .05, y + .05, 0, .7, CHA)
    for a, b in ((-.8, 0), (.8, 0), (0, -.8), (0, .8))[:4 if lod < 2 else 2]: bx(M, x + a - .2, x + a + .2, y + b - .2, y + b + .2, .4, .46, TIM_L); lod < 2 and bx(M, x + a - .04, x + a + .04, y + b - .04, y + b + .04, 0, .4, CHA)


def kawhe(lod):
    """A coffee cart: a jade caravan with its hatch up, a striped awning, three tables, lamps on a string."""
    M = K.Mesh(f'kawhe-{lod}'); n = seg(lod, 12, 8, 6); bx(M, -2.1, 2.1, -1.1, .9, .5, 2.5, JADE); bx(M, -2.11, 2.11, -1.11, .91, 1.0, 1.12, WHT); bx(M, -2, 2, -1, .8, 2.5, 2.7, WHT); [ES.tyre(M, s * 1.0, y, .34, .34, .12, n) for s in (-1, 1) for y in (0,)]
    bx(M, -1.5, 1.2, .9, .94, 1.35, 2.2, DARK); glow(-1.4, 1.1, .94, .96, 1.6, 2.15, LIT); bx(M, -1.6, 1.3, .9, 1.35, 1.22, 1.32, TIM_L); k = (9, 6, 3)[lod]
    for i in range(k): a = -1.8 + 3.3 * i / k; b = a + 3.3 / k; c = (WHT, RED)[i % 2]; q = [(a, .92, 2.5), (b, .92, 2.5), (b, 2.2, 2.15), (a, 2.2, 2.15)]; M.face(q, c); M.face(q[::-1], c)
    [seat(M, x, 3.4, lod, c) for x, c in ((-2.6, WHT), (0, '#e8d8a8'), (2.6, WHT))]; [bar(M, (x, 4.9, 0), (x, 4.9, 2.9), .04, TIM, 4) for x in (-4, 4)]
    for j in range(9): t = j / 8; glow(-4 + 8 * t - .05, -4 + 8 * t + .05, 4.85, 4.95, 2.45 + 1.4 * (t - .5) ** 2, 2.57 + 1.4 * (t - .5) ** 2, LIT)
    return M


def picnic(lod): M = K.Mesh(f'picnic-{lod}'); bx(M, -.95, .95, -.4, .4, .72, .78, TIM_L); [bx(M, -.95, .95, *sorted((s * .62, s * .9)), .42, .47, TIM_L) for s in (-1, 1)]; [(bar(M, (x, -.8, 0), (x, .3, .74), .05, TIM, 4), bar(M, (x, .8, 0), (x, -.3, .74), .05, TIM, 4), bx(M, x - .04, x + .04, -.8, .8, .38, .43, TIM)) for x in (-.7, .7)]; return M


# ---------------------------------------------------------------- Aoraki / Mount Cook
def hut(lod):
    """A tramping hut: red iron, a deck, a water tank, a long-drop beyond."""
    M = K.Mesh(f'hut-{lod}'); bx(M, -3.4, 3.4, -2.4, 2.4, -.6, 2.5, RED); gable(M, -3.4, 3.4, -2.4, 2.4, 2.5, 1.5, .35, RED_D, RED, 'x'); bx(M, -3.6, 3.6, 2.4, 4.2, -.5, .12, TIM); [win(M, x, 2.4, .9, 1, .9, True) for x in (-2.1, 1.9)]; door(M, 0, 2.4, 1, 2, '#e8c24a'); cyl(M, 4.4, -1.2, -.3, 2, .85, GRN, seg(lod, 12, 8, 6)); cyl(M, -2.4, -.6, 3.2, 5, .13, CHA, 6); bx(M, -7.4, -6.2, -2.4, -1.2, -.3, 2.2, RED); gable(M, -7.4, -6.2, -2.4, -1.2, 2.2, .5, .15, RED_D, RED, 'x')
    if lod < 2:
        for k in range(17): bx(M, -3.36 + .42 * k, -3.32 + .42 * k, 2.4, 2.43, -.5, 2.5, RED_D)
    return M


def lodge(lod):
    """The village hotel under the mountain: a long five-floor wing bent in the middle, balconies, a wall of glass at one end."""
    M = K.Mesh(f'lodge-{lod}'); C, D = '#b9a890', '#8a7c6a'
    for x0, x1, y, h in ((-46, -12, -2, 15), (12, 46, -2, 15), (-12, 12, 0, 18.5)):
        bx(M, x0, x1, y - 8, y + 7, -2.5, h, C); gable(M, x0, x1, y - 8, y + 7, h, 3.4, 1, '#4f5d5c', D, 'x'); n = int((x1 - x0) / (3.4, 3.4, 6.8)[lod])
        for f in range(int(h / 3.05)):
            z = .7 + 3.05 * f; lod < 2 and bx(M, x0 + .4, x1 - .4, y + 7, y + 8.1, z - .5, z - .34, D)
            for k in range(n): x = x0 + (x1 - x0) * (k + .5) / n; win(M, x, y + 7, z, 2.2, 1.9, (k * 7 + f * 5) % 3 < 2, frame=D)
            if lod == 0: bar(M, (x0 + .4, y + 8.05, z + .5), (x1 - .4, y + 8.05, z + .5), .04, '#e8e4d8', 4)
    for k in range(6): x = -10.5 + 3.5 * k; glow(x, x + 3.1, 7.02, 7.1, .2, 6.4, LIT)
    bx(M, -7, 7, 7, 13, 4.2, 4.6, D); posts(M, (-6.4, 6.4), 12.4, 4.2, .3, SCH); return M


def visitor(lod):
    """The visitor centre: schist walls, big timber beams, a low split roof with glass between."""
    M = K.Mesh(f'visitor-{lod}'); bx(M, -15, 15, -7, 6, -1.5, 3.6, SCH); bx(M, -15.4, -13.6, 5.4, 7.2, -1.5, 4.8, SCH_D); bx(M, 13.6, 15.4, 5.4, 7.2, -1.5, 4.8, SCH_D)
    for s, z in ((1, 3.6), (-1, 4.9)): q = [(-16.4, s * 8.4 - .5, z), (16.4, s * 8.4 - .5, z), (16.4, -.5, z + 2.6), (-16.4, -.5, z + 2.6)]; M.face(q if s < 0 else q[::-1], '#59686a'); M.face(q[::-1] if s < 0 else q, TIM_D)
    glow(-14, 14, -.45, -.38, 6.1, 7.2, LIT); [glow(x, x + 3, 6.02, 6.1, .3, 3.1, LIT) for x in (-11.6, -8.2, -4.8, 1.8, 5.2, 8.6)]; [bar(M, (x, 6.4, 0), (x, 6.4, 3.7), .2, TIM, 6) for x in range(-12, 13, 4)]; door(M, 0, 6, 2, 2.6, TIM)
    if lod < 2:
        R = random.Random(5)
        for k in range(60): x, z = R.uniform(-14.8, 13.6), R.uniform(-1, 3.2); bx(M, x, x + R.uniform(.5, 1.3), -7.06, -7, z, z + .3, R.choice((SCH_L, SCH_D, '#9c8f7a')))
    return M


def boatshed(lod): M = K.Mesh(f'boatshed-{lod}'); bx(M, -2.6, 2.6, -4, 4, -.8, 2.7, GRN); gable(M, -2.6, 2.6, -4, 4, 2.7, 1.7, .4, IRN, GRN, 'y'); bx(M, -1.7, 1.7, 4, 4.08, 0, 2.5, WHT_D); bx(M, -.03, .03, 4.08, 4.1, 0, 2.5, TIM_D); bx(M, -1.2, 1.2, 4.2, 13, -.5, -.1, TIM); return M


def lupins(lod):
    """A drift of lupins, 14 m by 6: purple, pink, white, some yellow."""
    M = K.Mesh(f'lupins-{lod}'); R = random.Random(12); C = (('#6a4fb0', '#b9a6dc'), ('#7a5cc0', '#c8b8e4'), ('#d0609c', '#f0bcd4'), ('#3f5cb8', '#a3b4e4'), ('#f0ead8', '#f7f4ea'), ('#e27fb0', '#f4cfe0'), ('#e8bc3a', '#f2dc84'))
    for k in range((170, 80, 30)[lod]):
        x, y = R.uniform(-7, 7), R.gauss(0, 1.5); h = R.uniform(.6, 1.0); c, t = C[min(6, int(abs(R.gauss(0, 2.6)) + (x + 7) / 14 * 1.5))]; q = (1, 1.3, 2.2)[lod]; n = seg(lod, 4, 3, 3)
        cyl(M, x, y, h * .36, h * .74, .058 * q, c, n, .05 * q); cyl(M, x, y, h * .74, h * 1.02, .05 * q, c if k % 3 else t, n, .008)
        if lod < 2: cyl(M, x, y, .0, h * .38, .012, '#6b8a4a', 3)
        for j in range((2, 1, 1)[lod]): a = k * 1.7 + j * 2.1; d = .15 * q; dome(M, x + math.cos(a) * d, y + math.sin(a) * d, h * .1, [(.05 * q, 0), (.16 * q, .1), (0, .16)], ('#5d8a44', '#527c3e', '#6b9a4e')[(k + j) % 3], n)
    return M


def rocks(M, n, R0, smin, smax, cols, seedv, lod):
    R = random.Random(seedv)
    for k in range(n):
        a, d = R.uniform(0, math.tau), R0 * math.sqrt(R.random()); s = R.uniform(smin, smax); p = [(s * .9, -.4 * s), (s, .15 * s), (s * .72, .55 * s), (s * .2, .78 * s), (0, .8 * s)]; dome(M, math.cos(a) * d, math.sin(a) * d, 0, p, cols[k % len(cols)], (7, 6, 5)[lod])
def tarn(lod): M = K.Mesh(f'tarn-{lod}'); rocks(M, (30, 18, 8)[lod], 9, .35, 1.5, ('#9a9d9c', '#858988', '#abaeab'), 8, lod); return M


def hay(lod):
    M = K.Mesh(f'hay-{lod}'); n = seg(lod, 14, 9, 6)
    for x, y, r in ((-3, 0, 0), (-1.2, .2, 0), (.6, -.1, 0), (3.6, 2.4, 1)): log(M, x, y - .7, y + .7, .78, .8, '#c9ae62', n, '#dcc47c')
    return M


def yha(lod):
    M = K.Mesh(f'yha-{lod}'); bx(M, -9, 9, -5, 4, -1.2, 5.4, TIM); bx(M, -9.06, 9.06, -5.06, 4.06, -1.2, 1.0, SCH); gable(M, -9, 9, -5, 4, 5.4, 3.6, .9, GRN, TIM, 'x')
    for z in (1.3, 3.8): [win(M, x, 4, z, 1.5, 1.2, (x + z) % 2 < 1.4) for x in (-7.2, -4.6, -2, 2, 4.6, 7.2)]
    door(M, 0, 4.06, 1.6, 2.3, RED); bx(M, 4, 5.4, -2, -.6, 6, 10, SCH); return M


# ---------------------------------------------------------------- Milford Sound
def cruise(lod):
    """The overnight cruise boat, 40 m: white, three decks, two bare masts."""
    M = K.Mesh(f'cruise-{lod}'); L, W = 20, 4.6; n = (10, 6, 4)[lod]; w = lambda t: W * (1 if t < .6 else max(.05, 1 - ((t - .6) / .4) ** 2))
    for i in range(n):
        a, b = i / n, (i + 1) / n; x0, x1 = -L + 2 * L * a, -L + 2 * L * b; u, v = w(a), w(b); f0, f1 = 2.3 + 1.5 * max(0, a - .6) * 2, 2.3 + 1.5 * max(0, b - .6) * 2
        for s in (1, -1):
            for z0, z1, q0, q1, c in ((-1.2, .5, .84, .93, '#2f5f58'), (.5, None, .93, 1, WHT)): h0, h1 = (z1 or f0), (z1 or f1); p = [(x0, s * u * q0, z0), (x1, s * v * q0, z0), (x1, s * v * q1, h1), (x0, s * u * q1, h0)]; M.face(p[::-1] if s > 0 else p, c)
        M.face([(x0, -u, f0), (x1, -v, f1), (x1, v, f1), (x0, u, f0)], TIM_L)
    M.face([(-L, 3.9, -1.2), (-L, -3.9, -1.2), (-L, -4.6, 2.3), (-L, 4.6, 2.3)], WHT_D)
    for k, (a, b) in enumerate(((-18, 8), (-16, 5), (-9, 1))):
        z = 2.3 + 2.5 * k; y = 4.1 - .4 * k; bx(M, a, b, -y, y, z, z + 2.35, WHT); bx(M, a - .4, b + .6, -y - .3, y + .3, z + 2.35, z + 2.5, WHT_D)
        for j in range(int((b - a) / (2.2, 3.4, 6)[lod])): x = a + .8 + j * (2.2, 3.4, 6)[lod]; [glow(x, x + 1.3, *sorted((s * y, s * (y + .06))), z + .9, z + 1.8, LIT) for s in (1, -1)]
    for x, h in ((-4, 25), (10, 22)):
        cyl(M, x, 0, 2, h, .2, TIM_L, seg(lod, 7, 5, 4), .09); bar(M, (x, 0, h * .62), (x - 6, 0, h * .56), .12, TIM_L, 5)
        if lod < 2: [bar(M, (x, 0, h * .96), (x + d, s * 3.6, 3), .025, CHA, 3) for d in (-1.2, 1.2) for s in (-1, 1)]
    bar(M, (19, 0, 4), (25, 0, 5.4), .14, TIM_L, 5); bar(M, (10, 0, 21.5), (25, 0, 5.4), .025, CHA, 3); bar(M, (-4, 0, 24.5), (10, 0, 21.5), .025, CHA, 3); return M


def kayaks(lod):
    M = K.Mesh(f'kayaks-{lod}'); posts(M, (-1.8, 1.8), 0, 2.1, .06, TIM)
    for i, c in enumerate(('#e2a032', RED, JADE, '#2f6fa8')): z = .35 + .5 * i; n = (6, 4, 2)[lod]; [bx(M, -1.8 + x - .05, -1.8 + x + .05, -.5, .5, z - .06, z, TIM) for x in (0, 3.6)]; W = lambda t: .34 * max(.02, 1 - abs(2 * t - 1) ** 2.2); [(M.face([(-2.6 + 5.2 * k / n, -W(k / n), z + .12), (-2.6 + 5.2 * (k + 1) / n, -W((k + 1) / n), z + .12), (-2.6 + 5.2 * (k + 1) / n, 0, z + .3), (-2.6 + 5.2 * k / n, 0, z + .3)], c), M.face([(-2.6 + 5.2 * k / n, 0, z + .3), (-2.6 + 5.2 * (k + 1) / n, 0, z + .3), (-2.6 + 5.2 * (k + 1) / n, W((k + 1) / n), z + .12), (-2.6 + 5.2 * k / n, W(k / n), z + .12)], c), M.face([(-2.6 + 5.2 * k / n, W(k / n), z + .12), (-2.6 + 5.2 * (k + 1) / n, W((k + 1) / n), z + .12), (-2.6 + 5.2 * (k + 1) / n, -W((k + 1) / n), z), (-2.6 + 5.2 * k / n, -W(k / n), z)], c)) for k in range(n)]
    return M


def terminal(lod):
    """The boat terminal: a long hall of glass and timber under a sweeping roof, its quay rails."""
    M = K.Mesh(f'terminal-{lod}'); bx(M, -22, 22, -7, 6, -2, .3, '#9a978e'); bx(M, -20, 20, -6.5, 4.5, .3, 5.2, TIM_D)
    n = (12, 8, 4)[lod]; H = lambda t: 5.4 + 2.6 * (2 * t - 1) ** 2
    for i in range(n): a, b = i / n, (i + 1) / n; x0, x1 = -23 + 46 * a, -23 + 46 * b; q = [(x0, -8.5, H(a)), (x1, -8.5, H(b)), (x1, 7.5, H(b) + .8), (x0, 7.5, H(a) + .8)]; M.face(q, '#6f7c7e'); M.face(q[::-1], TIM_L)
    for k in range((16, 16, 8)[lod]): w = 38 / (16, 16, 8)[lod]; x = -19 + k * w; glow(x + .1, x + w - .1, 4.52, 4.6, .5, 4.9, LIT)
    posts(M, range(-21, 22, 6), 5.6, 6, .16, TIM); [bar(M, (-22, 6, z), (22, 6, z), .04, IRN, 4) for z in (.8, 1.2)]; return M


def keas(M, spots, lod):
    for x, y, z, a, s in spots:
        c, d = math.cos(a), math.sin(a); p = lambda u, v, w: (x + (u * c - v * d) * s, y + (u * d + v * c) * s, z + w * s)
        bar(M, p(0, -.12, .2), p(0, .1, .34), .085 * s, '#5f7a35', (7, 5, 4)[lod]); bar(M, p(0, .1, .36), p(0, .16, .47), .06 * s, '#6f8a3e', (6, 5, 4)[lod]); bar(M, p(0, .2, .46), p(0, .29, .4), .022 * s, '#3a3a36', 4); bar(M, p(0, -.12, .2), p(0, -.38, .1), .045 * s, '#4c6a3a', 4); bar(M, p(0, -.2, .22), p(0, -.3, .17), .05 * s, '#d8702c', 4); lod < 2 and [bar(M, p(u, 0, 0), p(u, 0, .2), .012 * s, '#55554e', 3) for u in (-.04, .04)]
def kea(lod): M = K.Mesh(f'kea-{lod}'); rocks(M, 3, .8, .3, .5, (GRA, GRA_L), 4, lod); keas(M, ((0, .1, .33, .4, 1.5), (.9, -.2, 0, 2.2, 1.5), (-.8, .5, 0, -1.2, 1.5), (.3, 1.0, 0, 3.4, 1.5)), lod); return M


def cragm(M, w, h, dp, sd, lod, cols, moss=True):
    """A buttress: stacked, jittered rings leaning back to the wall behind."""
    R = random.Random(sd); n, m = (12, 8, 6)[lod], (9, 6, 3)[lod]; J = [[R.uniform(-.16, .16) for _ in range(13)] for _ in range(m + 1)]
    def pt(i, k): t = i / m; a = k / n * math.tau; r = (1 - t * .62) * (1 + J[i][int(k * 12 / n) % 12]); return (math.cos(a) * w / 2 * r, math.sin(a) * dp / 2 * r - t * dp * .25, -4 + (h + 4) * t + (J[i][(k + 3) % 12]) * h * .12)
    for i in range(m):
        for k in range(n): c = cols[(i * 3 + k * 5) % len(cols)]; c = MOS if moss and (i * 7 + k * 3) % 5 == 0 else c; M.face([pt(i, k), pt(i, (k + 1) % n), pt(i + 1, (k + 1) % n), pt(i + 1, k)], c)
    M.face([pt(m, k) for k in range(n)], MOS if moss else cols[0])
def crag(lod): M = K.Mesh(f'crag-{lod}'); cragm(M, 17, 24, 11, 61, lod, (GRA, GRA_D, GRA_L)); return M
def cragb(lod): M = K.Mesh(f'cragb-{lod}'); cragm(M, 11, 14, 9, 62, lod, (GRA_D, GRA, '#74796f')); return M


def homer(lod):
    """Homer Tunnel's mouth: a rough rock face, a concrete collar over the road (along y, 7.6 m clear), an avalanche canopy."""
    M = K.Mesh(f'homer-{lod}')
    for s in (-1, 1):
        bx(M, *sorted((s * 4.1, s * 5.4)), -1.5, 7, -2, 6, '#a8a59b'); R = random.Random(7 + s)
        for k in range((7, 5, 3)[lod]): x, y, z = s * (6.5 + k * 1.9), -3 + R.uniform(-1, 1), 0; r = R.uniform(2.2, 3.4); dome(M, x, y, -1.5, [(r * 1.1, 0), (r, 3 + R.random()), (r * .75, 6 + 2 * R.random()), (r * .35, 9 + 2 * R.random()), (0, 10.5)], (GRA, GRA_D, GRA_L)[k % 3], (8, 6, 5)[lod])
    bx(M, -5.4, 5.4, -1.5, 7, 5.6, 6.6, '#b5b2a8'); bx(M, -5.8, 5.8, 6.2, 7.2, 5.2, 7.0, '#9c998f'); bx(M, -7, 7, -5, -1, 6.4, 11, GRA_D); bx(M, -2.6, 2.6, 7.2, 7.26, 5.6, 6.6, '#2f4a3c'); [glow(x - .2, x + .2, 6.9, 7.15, 5.0, 5.2, LIT) for x in (-3, 0, 3)]; return M


def gate(lod): M = K.Mesh(f'gate-{lod}'); [bx(M, x - .15, x + .15, -.15, .15, 0, 1.5, IRN) for x in (-4.6,)]; bar(M, (-4.6, 0, 1.2), (-4.0, 0, 5.8), .07, '#e8b52a', 5); [bar(M, (-4.55 + .09 * k, 0, 1.6 + .7 * k), (-4.5 + .09 * k, 0, 1.95 + .7 * k), .085, RED, 5) for k in range(6)]; bx(M, -6.6, -5.2, -.05, .05, 1.3, 2.7, '#f0c232'); bx(M, -6.4, -5.4, .05, .07, 1.5, 2.5, '#23282a'); posts(M, (-6.4, -5.4), 0, 1.4, .05, IRN); return M


def mosslog(lod):
    M = K.Mesh(f'mosslog-{lod}'); n = seg(lod, 9, 6, 5); log(M, 0, -4.5, 4.5, .5, .55, '#5a4a38', n, '#9a7a56'); bx(M, -.4, .4, -4.2, 3.8, .8, 1.08, MOS); rocks(M, 5, 3, .4, .8, (MOS, GRA_D, '#4f6b38'), 15, lod)
    if lod < 2: [cyl(M, math.cos(a) * .2, y, .9, 1.7, .04, '#6f9a4a', 3, .22) for y, a in ((-3, 0), (-1.4, 2), (.4, 4), (2.4, 1))]
    return M


# ---------------------------------------------------------------- Arrowtown and the Crown Range
def cottage(lod, wall=WHT, roof=IRN, dr=GRN):
    """A miner's cottage: one room deep, an iron roof, a verandah, a schist chimney, roses."""
    M = K.Mesh(f'cottage-{lod}'); bx(M, -4, 4, -2.6, 2.2, -.8, 2.5, wall); gable(M, -4, 4, -2.6, 2.2, 2.5, 1.7, .3, roof, wall, 'x'); bx(M, 4, 5.2, -1.2, .4, -.8, 5, SCH); bx(M, -4, 4, 2.2, 3.9, -.6, .08, TIM)
    q = [(-4.2, 2.1, 2.75), (4.2, 2.1, 2.75), (4.2, 4.05, 2.25), (-4.2, 4.05, 2.25)]; M.face(q[::-1], roof); M.face(q, WHT_D); posts(M, (-3.9, -1.3, 1.3, 3.9), 3.8, 2.3, .06, WHT); [win(M, x, 2.2, .85, .95, 1.1, True) for x in (-2.5, 2.5)]; door(M, 0, 2.2, .95, 2, dr)
    if lod < 2: [dome(M, x, 4.5, 0, [(.35, 0), (.45, .4), (.2, .8), (0, .9)], '#4f7a3a', 6) for x in (-3.4, -2.3, 2.3, 3.4)]; [bx(M, x - .09, x + .09, 4.8, 4.95, .5, .68, c) for x, c in ((-3.5, RED), (-2.2, '#f0c8d0'), (2.4, RED), (3.2, '#f6f0e0'))]
    return M
def cottageb(lod): M = cottage(lod, SCH_L, RED_D, RED); M.name = f'cottageb-{lod}'; return M


def shop(lod, wall='#d8c49a', trim=GRN, sign=GRN, w=4.2, tall=1.8):
    """An Arrowtown shopfront: a false front over a verandah on posts, lit windows, a bench."""
    M = K.Mesh(f'shop-{lod}'); bx(M, -w, w, -9, 2, -.6, 3.8, wall); gable(M, -w, w, -9, 1.8, 3.8, 1.6, .1, IRN, wall, 'y'); bx(M, -w, w, 1.8, 2.1, 3.8, 3.8 + tall, wall); bx(M, -w - .15, w + .15, 1.7, 2.3, 3.8 + tall, 4.1 + tall, trim); bx(M, -w * .4, w * .4, 1.75, 2.15, 4.1 + tall, 4.7 + tall, wall); bx(M, -w * .46, w * .46, 1.7, 2.2, 4.7 + tall, 4.85 + tall, trim)
    bx(M, -w * .7, w * .7, 2.1, 2.2, 4.4, 5.2, sign); bx(M, -w * .6, w * .6, 2.2, 2.22, 4.7, 4.9, '#e8d49a'); q = [(-w - .1, 2, 3.5), (w + .1, 2, 3.5), (w + .1, 5, 2.95), (-w - .1, 5, 2.95)]; M.face(q[::-1], IRN); M.face(q, WHT_D); posts(M, (-w + .1, 0, w - .1), 4.85, 3, .08, trim); bx(M, -w, w, 2, 5, -.5, .1, TIM)
    for x in (-w * .6, w * .6): win(M, x, 2, .7, w * .62, 1.7, True, frame=trim)
    door(M, 0, 2, 1.1, 2.3, trim); bx(M, -w * .9, -w * .4, 2.5, 2.9, .45, .52, TIM_L); return M
def shopb(lod): M = shop(lod, '#b8604a', WHT, '#2f3f4a', 4.6, 1.3); M.name = f'shopb-{lod}'; return M
def shopc(lod): M = shop(lod, SCH_L, '#33475a', '#33475a', 3.8, 2.2); M.name = f'shopc-{lod}'; return M


def church(lod):
    """A small schist church: lancet windows, a bellcote, a porch."""
    M = K.Mesh(f'church-{lod}'); bx(M, -3.4, 3.4, -8, 5, -1, 4, SCH); gable(M, -3.4, 3.4, -8, 5, 4, 3.6, .35, '#4f5658', SCH, 'y'); bx(M, -1.4, 1.4, 5, 7, -1, 2.6, SCH); gable(M, -1.4, 1.4, 5, 7, 2.6, 1.3, .2, '#4f5658', SCH, 'y'); door(M, 0, 7, 1.3, 2.2, TIM_D); bx(M, -.5, .5, 4.4, 5.1, 7.2, 8.6, SCH_L); gable(M, -.5, .5, 4.4, 5.1, 8.6, .6, .1, '#4f5658', SCH_L, 'y'); bx(M, -.2, .2, 4.6, 4.9, 7.6, 8.1, '#c9a24a'); glow(-.5, .5, 5.0, 5.06, 4.6, 6.3, LIT)
    for s in (1, -1):
        for y in (-6, -3.4, -.8, 1.8): glow(*sorted((s * 3.4, s * 3.46)), y, y + .7, 1.2, 3.2, LIT); bx(M, *sorted((s * 3.4, s * 3.9)), y - 1, y - .5, -1, 3, SCH_D)
    return M


def woolshed(lod):
    """A woolshed in faded red iron, its yards of rails in front."""
    M = K.Mesh(f'woolshed-{lod}'); bx(M, -9, 9, -6, 5, -1, 4, RED); gable(M, -9, 9, -6, 5, 4, 3, .4, IRN_D, RED, 'x'); bx(M, 9, 15, -6, 1, -1, 3, RED_D); q = [(9, -6.3, 3.9), (15.3, -6.3, 2.9), (15.3, 1.3, 2.9), (9, 1.3, 3.9)]; M.face(q, IRN_D); M.face(q[::-1], IRN_D); bx(M, -2, 2, 5, 5.08, 0, 3.2, TIM_D); [win(M, x, 5, 1.6, 1.2, 1, False) for x in (-6, 6)]
    if lod < 2: [bx(M, -8.9 + .6 * k, -8.86 + .6 * k, 5, 5.04, -1, 4, RED_D) for k in range(30)]
    for x0, x1, y0, y1 in ((-9, 9, 11, 11), (-9, -9, 5, 11), (9, 9, 5, 11), (0, 0, 5, 11)): [bar(M, (x0, y0, z), (x1, y1, z), .05, TIM_L, 4) for z in ((.4, .75, 1.1), (.5, 1.1), (1,))[lod]]; m = 6; [bx(M, x0 + (x1 - x0) * i / m - .07, x0 + (x1 - x0) * i / m + .07, y0 + (y1 - y0) * i / m - .07, y0 + (y1 - y0) * i / m + .07, -.4, 1.25, TIM) for i in range(m + 1)]
    return M


def vines(lod):
    """A vineyard block in April, 24 m by 16: seven rows on posts, gold going russet, nets down."""
    M = K.Mesh(f'vines-{lod}'); R = random.Random(21)
    for r in range(7):
        y = -8 + r * 2.7; [bx(M, x - .05, x + .05, y - .05, y + .05, -.3, 1.7, TIM_L) for x in (-12, -6, 0, 6, 12)]; n = (22, 12, 5)[lod]
        for k in range(n): x = -12 + 24 * (k + .5) / n; c = R.choice(('#d9a832', '#c98d2c', '#e4bc4a', '#b8702c', '#a9a03e')); bx(M, x - 12 / n * 1.06, x + 12 / n * 1.06, y - R.uniform(.16, .26), y + R.uniform(.16, .26), .75 + R.uniform(-.1, .1), 1.55 + R.uniform(0, .25), c); lod == 0 and bx(M, x - .03, x + .03, y - .03, y + .03, -.2, .8, TIM_D)
    return M


def summit(lod):
    """The road's summit: a schist cairn, the board, a telescope on a stone pad."""
    M = K.Mesh(f'summit-{lod}'); cyl(M, 0, 0, -.5, .25, 3.4, SCH_L, seg(lod, 16, 10, 7)); R = random.Random(3); n = seg(lod, 9, 7, 5); dome(M, -1.4, -.6, .2, [(.95, 0), (.85, .6), (.62, 1.2), (.4, 1.7), (0, 1.95)], SCH, n)
    if lod < 2: [bx(M, -1.4 + math.cos(a) * r - .22, -1.4 + math.cos(a) * r + .22, -.6 + math.sin(a) * r - .16, -.6 + math.sin(a) * r + .16, z, z + .18, R.choice((SCH_D, SCH_L, SCH))) for z, r in ((.3, .85), (.65, .76), (1.0, .64), (1.35, .48)) for a in [R.uniform(0, 6.28) + i * 1.2 for i in range(5)]]
    posts(M, (.5, 2.7), .6, 1.0, .09, TIM); bx(M, .3, 2.9, .52, .68, 1.0, 2.2, GRN); bx(M, .5, 2.7, .68, .7, 1.75, 1.95, WHT); bx(M, .9, 2.3, .68, .7, 1.3, 1.5, WHT); cyl(M, 2, -1.6, .2, 1.4, .07, IRN, 6); bar(M, (2, -1.85, 1.45), (2, -1.3, 1.6), .11, IRN_D, 7); return M


def goldpan(lod): M = K.Mesh(f'goldpan-{lod}'); [bx(M, x - .06, x + .06, y - .06, y + .06, 0, 1.3 - .12 * (x + 3), TIM) for x in (-3, 0, 3) for y in (-.35, .35)]; q = lambda z: [(-3.4, -.35, 1.35 + z), (3.4, -.35, .55 + z), (3.4, .35, .55 + z), (-3.4, .35, 1.35 + z)]; M.face(q(0), TIM_D); M.face(q(0)[::-1], TIM_D); M.face(q(.1), '#9fc4c4'); [bar(M, (-3.4, s * .37, 1.52), (3.4, s * .37, .72), .1, TIM_L, 4) for s in (-1, 1)]; cyl(M, 4.2, .9, 0, .12, .24, '#8c8f90', seg(lod, 12, 8, 6), .36); rocks(M, 6, 2, .2, .5, (SCH, SCH_L), 5, lod); return M


# ---------------------------------------------------------------- Queenstown
def steamer(lod):
    """A lake steamer of 1912, 50 m: white hull and upper works, green boot, one red black-topped funnel, two masts, smoke."""
    M = K.Mesh(f'steamer-{lod}'); L, W = 25, 3.7; n = (12, 8, 4)[lod]; w = lambda t: W * max(.05, 1 - abs(2 * t - 1) ** 3.4); sh = lambda t: 2.1 + 1.1 * abs(2 * t - 1) ** 2.4
    for i in range(n):
        a, b = i / n, (i + 1) / n; x0, x1 = -L + 2 * L * a, -L + 2 * L * b
        for s in (1, -1):
            for z0, z1, q0, q1, c in ((-1.2, .2, .8, .92, '#3f6a55'), (.2, None, .92, 1, WHT)): h0, h1 = (sh(a) if z1 is None else z1), (sh(b) if z1 is None else z1); p = [(x0, s * w(a) * q0, z0), (x1, s * w(b) * q0, z0), (x1, s * w(b) * q1, h1), (x0, s * w(a) * q1, h0)]; M.face(p[::-1] if s > 0 else p, c)
        M.face([(x0, -w(a), sh(a) - .1), (x1, -w(b), sh(b) - .1), (x1, w(b), sh(b) - .1), (x0, w(a), sh(a) - .1)], TIM_L)
    bx(M, -17, 13, -2.9, 2.9, 2, 4.3, WHT); bx(M, -18, 15, -3.5, 3.5, 4.3, 4.45, WHT_D); bx(M, -13, 6, -2.2, 2.2, 4.45, 6.5, WHT); bx(M, -14, 8, -2.9, 2.9, 6.5, 6.62, WHT_D); bx(M, 3, 6.4, -1.7, 1.7, 6.62, 8.6, TIM); bx(M, 2.7, 6.8, -2, 2, 8.6, 8.72, WHT)
    for z, a, b, y in ((2.8, -16, 12, 2.9), (5.1, -12, 5, 2.2)):
        for j in range(int((b - a) / (2, 3, 5)[lod])): x = a + .6 + j * (2, 3, 5)[lod]; [glow(x, x + 1, *sorted((s * y, s * (y + .05))), z, z + .9, LIT) for s in (1, -1)]
    k = seg(lod, 14, 9, 6); cyl(M, -2.6, 0, 6.6, 12.4, .95, '#c8372c', k, .88); cyl(M, -2.7, 0, 12.4, 13.5, .92, '#1f2224', k, .9)
    for x, h in ((14, 15), (-16, 14)): cyl(M, x, 0, 2, h, .13, TIM_L, 6, .06); bar(M, (x, 0, h), (-2.6, 0, 13), .02, CHA, 3)
    if lod < 2: [bar(M, (-18, s * 3.4, 5.4), (15, s * 3.4, 5.4), .03, WHT, 3) for s in (-1, 1)]; [(dome(M, x, s * 2.4, 6.9, [(.0, 0), (.5, .25), (.55, .6), (0, .75)], WHT, 6)) for x in (-11, -8) for s in (-1, 1)]
    return M


def jet(lod):
    """A red jet boat, its riders leaning in."""
    M = K.Mesh(f'jet-{lod}'); ES.hull(M, 0, 0, -.1, 6.4, 2.5, .95, '#d8261e', '#26292b', n=seg(lod, 9, 7, 5)); bx(M, -1, 1, .7, .78, .8, 1.3, GLASS); bx(M, -1.26, 1.26, -1.6, -1.5, .4, 1.4, '#f0c232')
    for k, (x, y) in enumerate([(a, b) for b in (.1, -.9, -1.8) for a in (-.7, 0, .7)][:9 if lod < 2 else 4]): cyl(M, x, y, .45, 1.1, .2, ('#26292b', '#d8261e', '#2f6fa8')[k % 3], 6, .16); cyl(M, x, y, 1.1, 1.36, .11, '#d9a883', 6)
    return M


def wharf(lod):
    """A timber jetty, 26 m out from its foot along +y."""
    M = K.Mesh(f'wharf-{lod}'); bx(M, -2.2, 2.2, 0, 26, .55, .75, TIM_L); [cyl(M, x, y, -4, 1.5, .18, TIM_D, seg(lod, 7, 5, 4)) for x in (-2.2, 2.2) for y in range(2, 27, (4, 4, 8)[lod])]
    if lod < 2: [bx(M, -2.2, 2.2, y, y + .05, .75, .77, TIM) for y in range(1, 26)]; [bar(M, (s * 2.1, 2, 1.45), (s * 2.1, 22, 1.45), .05, TIM, 4) for s in (-1, 1)]
    [(bar(M, (2, y, .7), (2, y, 3.3), .05, CHA, 5), glow(1.85, 2.15, y - .15, y + .15, 3.3, 3.6, LIT)) for y in (6, 15, 24)]; return M


def gondola(lod):
    """The gondola's top station on the hill, its cable and six cars down the slope (+y, falling 32 degrees)."""
    M = K.Mesh(f'gondola-{lod}'); bx(M, -16, 16, -12, 0, -8, 5, '#c9c2b2'); bx(M, -17, 17, -13, 1.5, 5, 5.5, '#5d686a'); bx(M, -10, 10, -10, -2, 5.5, 9, '#c9c2b2'); bx(M, -11, 11, -11, -.5, 9, 9.4, '#5d686a'); [glow(-15.4 + 3.1 * k, -12.8 + 3.1 * k, 0, .06, .4, 4.2, LIT) for k in range(10)]; [glow(-9.4 + 3.2 * k, -6.8 + 3.2 * k, -2, -1.94, 6, 8.4, LIT) for k in range(6)]
    S = 260; z = lambda y: 4 - y * .62
    for x in (-2.4, 2.4): bar(M, (x, 0, z(0)), (x, S, z(S)), .05, CHA, 3)
    for k in range(6): y = 22 + k * 42; x = (-2.4, 2.4)[k % 2]; bar(M, (x, y, z(y)), (x, y, z(y) - 1.6), .05, CHA, 4); bx(M, x - .9, x + .9, y - .9, y + .9, z(y) - 3.6, z(y) - 1.6, ('#c8372c', '#e8e6de')[k % 2]); bx(M, x - .92, x + .92, y - .92, y + .92, z(y) - 2.7, z(y) - 1.9, GLASS)
    for y in (75, 165): cyl(M, 0, y, z(y) - 24, z(y) + .3, .5, IRN, seg(lod, 8, 6, 4), .3); bx(M, -3, 3, y - .25, y + .25, z(y) + .1, z(y) + .5, IRN)
    return M


def hotelq(lod):
    """A gabled lakefront hotel: schist below, timber above, balconies, three gables."""
    M = K.Mesh(f'hotelq-{lod}'); bx(M, -15, 15, -8, 5, -1.5, 4, SCH); bx(M, -15, 15, -8, 4.6, 4, 11, '#d9cdb6'); gable(M, -15, 15, -8, 4.6, 11, 3.6, .8, '#4a5456', '#d9cdb6', 'x')
    for x in (-10, 0, 10): bx(M, x - 3, x + 3, 3, 6, 4, 11, '#e4dac6'); gable(M, x - 3, x + 3, 0, 6, 11, 3, .5, '#4a5456', '#e4dac6', 'y'); win(M, x, 6, 11.4, 1.4, 1.2, True, frame=TIM); [win(M, x, 6, z, 2.6, 1.9, (x + z) % 2 < 1.5, frame=TIM) for z in (4.8, 8.1)]; lod < 2 and [bar(M, (x - 2.8, 6.9, z), (x + 2.8, 6.9, z), .05, TIM, 4) for z in (5.4, 8.7)]; bx(M, x - 2.9, x + 2.9, 6, 7, 7.5, 7.65, TIM)
    for x in (-5, 5): [win(M, x, 4.6, z, 2.2, 1.7, True, frame=TIM) for z in (4.9, 8.2)]
    [glow(x, x + 3.4, 5, 5.06, .4, 3.2, LIT) for x in (-14, -9.4, -4.6, 1.2, 6, 10.6)]; return M


def market(lod):
    """A craft market: four stalls with peaked canopies."""
    M = K.Mesh(f'market-{lod}')
    for i, (x, c) in enumerate(((-6, JADE), (-2, '#f2e6c4'), (2, RED), (6, '#4a6f9a'))):
        [bar(M, (x + a, b, 0), (x + a, b, 2.2), .035, WHT, 4) for a in (-1.4, 1.4) for b in (-1.2, 1.2)]; hip(M, x - 1.6, x + 1.6, -1.4, 1.4, 2.2, 1.1, .05, c); bx(M, x - 1.3, x + 1.3, .3, 1.1, .75, .82, TIM_L); R = random.Random(i)
        [bx(M, x - 1.2 + .3 * k, x - 1.0 + .3 * k, .45, .85, .82, .95 + R.random() * .25, R.choice((JADE, '#e2a032', '#f0ead8', RED, '#6a4fb0', TIM))) for k in range((8, 5, 2)[lod])]; glow(x - .1, x + .1, .1, .3, 1.95, 2.15, LIT)
    return M


def lamp(lod): M = K.Mesh(f'lamp-{lod}'); n = seg(lod, 8, 6, 4); cyl(M, 0, 0, 0, .7, .16, '#2b3436', n, .1); cyl(M, 0, 0, .7, 4.2, .06, '#2b3436', n, .05); bar(M, (0, 0, 4.1), (0, .7, 4.35), .035, '#2b3436', 4); cyl(M, 0, .7, 4.2, 4.36, .24, '#2b3436', n, .08); glow(-.11, .11, .59, .81, 4.06, 4.2, LIT); bx(M, -.02, .02, -.6, -.1, 2.9, 3.7, JADE); return M


def person(M, x, y, lod, top, legs='#3a4250', h=1.74):
    n = seg(lod, 8, 6, 4); cyl(M, x, y, 0, h * .48, .13, legs, n, .15); cyl(M, x, y, h * .47, h * .82, .2, top, n, .17); cyl(M, x, y, h * .85, h, .1, '#d9a883', n); cyl(M, x, y, h * .95, h * 1.02, .11, '#4a382a', n, .07)
def busker(lod): M = K.Mesh(f'busker-{lod}'); person(M, 0, 0, lod, '#7a4a3a'); bx(M, -.45, .25, .2, .34, .85, 1.15, TIM_L); bar(M, (.2, .28, 1.05), (.85, .3, 1.35), .035, TIM_D, 4); bx(M, -.5, .5, .9, 1.25, 0, .1, '#26292b'); bx(M, -.45, .45, .95, 1.2, .1, .12, '#9a3a30'); [person(M, x, y, lod, c) for x, y, c in ((-1.6, 2.4, JADE), (.6, 2.8, '#e8c24a'), (1.9, 2.2, '#5a78a8'))]; return M


def steps(lod): M = K.Mesh(f'steps-{lod}'); [bx(M, -9, 9, .9 * k, .9 * k + .95, -2.5, .1 - .32 * k, (SCH_L, '#b8ae9e')[k % 2]) for k in range(6)]; return M


ALL = [waka, wakab, ute, camper, taiapa, hipi, haki, pouaka, kawhe, picnic]
KITS = {'aoraki': ALL + [hut, lodge, visitor, boatshed, lupins, tarn, hay, yha, kea],
        'milford': ALL + [cruise, kayaks, terminal, kea, homer, gate, mosslog, crag, cragb, hut, boatshed, wharf],
        'crown': ALL + [cottage, cottageb, shop, shopb, shopc, church, woolshed, vines, summit, goldpan, hay, lamp],
        'queens': ALL + [steamer, jet, wharf, gondola, hotelq, market, lamp, busker, steps, cottage, cottageb, shop, shopb, shopc, church, vines, boatshed, hay]}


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
            assets[f'nz_{f.__name__}'] = tuple(lods)
            if g.f: assets[f'nz_{f.__name__}-glow'] = ([g.obj()],)
        G = None
        K.export_lods(f'models/aotearoa/{kit}.json', assets, scale=50, note=f'The New Zealand row ({kit}) — tools/blender/aotearoa/aotearoa.py')


if __name__ == '__main__': main()

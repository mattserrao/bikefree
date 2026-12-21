"""The New Zealand row's Blender kits (models/aotearoa/aoraki.json, milford.json, crown.json, queens.json: a route loads only its own).
[new zealand, 16 Dec 2026]

Built on the Greece, Spain and Japan kits' helpers (kitlib: Z up, metres, real scale, vertex colours, three explicit LODs) and placed by
tools/newzealand_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y. Lit parts: `<name>-glow`.
Owner, 16 Dec: no Maori designs anywhere; silver fern, lupins, sheep and jade themes.

  Everywhere   nz_waka (a parked car), nz_ute, nz_camper (a campervan), nz_taiapa (7.2 m of post-and-wire fence), nz_hipi (sheep), nz_haki (a fern flag),
               nz_pouaka (a rural mailbox), nz_kawhe (a coffee cart and tables), nz_picnic
  Aoraki       nz_hut (a red mountain hut), nz_lodge (the long village hotel), nz_lupins (a
               drift of them, 14 m), nz_tarn (a glacial boulder field), nz_hay (round bales), nz_tussock and nz_scrub (patches of
               snow tussock and matagouri), nz_centre (Glentanner's park centre, its cabins), nz_airfield (hangar, helicopters, ski planes), nz_layby, nz_cairn
               (the lay-by's monument), nz_unwin (the alpine club's lodge), nz_motel and nz_mtlodge (the village)
  Milford      nz_cruise (a two-masted cruise boat), nz_kayaks, nz_terminal (the boat terminal), nz_kea (a gang of keas), nz_homer (the tunnel's rock portal
               and avalanche canopy), nz_gate (the avalanche gate), nz_mosslog, nz_crag (a wet granite buttress)
  Crown        nz_cottage, nz_cottageb (miners' cottages), nz_shop, nz_shopb, nz_shopc (Arrowtown's verandah shopfronts), nz_church (schist), nz_woolshed (red
               iron), nz_woolshedb (the terrace's grey one, sheep in its rails), nz_pub (the old two-storey hotel), nz_hedge (a front garden's hedge and
               pickets), nz_golfgreen, nz_vineyard, nz_schistwall, nz_rockstack (a tor), nz_cutstack (a rock cutting), nz_tuft (snow tussock), nz_briar (sweet briar in hip), nz_beltstack (a macrocarpa shelterbelt), nz_saddle
               (the summit lookout)
  Queenstown   nz_steamer (the white lake steamer, one red funnel), nz_jet (a red jet boat), nz_wharf (a timber jetty, its boats), nz_marinaboat, nz_yachts, nz_boathouse, nz_beachboats, nz_gondola (the hill
               station, the line and its cut), nz_hotelq (a gabled lakefront hotel), nz_lakehotel (the old white one), nz_stpeters (the stone church), nz_strip (Frankton's shops), nz_winery, nz_vinesg (vines in leaf),
               nz_oldbridge (Lower Shotover), nz_jetliner and nz_wirefence (the airport), nz_shelterbelt, nz_market (stalls), nz_lamp, nz_busker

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
    for s in (-1, 1):   # [route polish, 18 Dec] (the ends were blank): stone to the first floor, a stair window
        bx(M, *sorted((s * 46, s * 46.1)), -10, 5, -2.5, 3.4, SCH); bx(M, *sorted((s * 46, s * 46.12)), -3.6, -1.4, 3.8, 14.2, GLASS)
        if lod < 2: [bx(M, *sorted((s * 46, s * 46.08)), -10, 5, z - .3, z, D) for z in (6.6, 9.65, 12.7)]; [bx(M, *sorted((s * 46, s * 46.1)), y, y + 1.6, z, z + 1.6, GLASS) for y in (-8.6, 1.4) for z in (4.2, 7.25, 10.3)]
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
    """A drift of lupins, 14 m by 6, in clumps of one colour as they seed: purple and blue, pink, some white, a little yellow. Each spire is whorls of florets
    tapering to a pale bud over a ruff of leaves. [route polish, 18 Dec: they were plain pencils, and far drifts cost 720 triangles each: 360,000 along the road]"""
    M = K.Mesh(f'lupins-{lod}'); R = random.Random(12); C = (('#6a4fb0', '#8f78cc', '#c3b4e6'), ('#5a48a8', '#7f6cc4', '#b3a6de'), ('#c8609a', '#dc86b4', '#f2c6da'), ('#4a5cb0', '#7384cc', '#aebae6'), ('#e6dfd0', '#f2ecdf', '#f8f5ec'), ('#b0589c', '#cc80b8', '#ecc0dc'), ('#d8b24a', '#e6ca78', '#f2e2ac'))
    L = ('#5d8a44', '#527c3e', '#6b9a4e')
    if lod == 2:   # far off: a ragged strip of colour
        for k in range(22):
            x, y = -6.8 + 13.6 * k / 21 + R.uniform(-.4, .4), R.gauss(0, 1.3); h = R.uniform(.65, .95); c = C[(0, 1, 2, 0, 3, 4, 1, 5)[int((x + 7) * 1.1 + y * .6) % 8]]; w = R.uniform(.22, .4)
            for q in ([(x - w, y, .12), (x + w, y, .12), (x, y, h)],): M.face(q, c[1]); M.face(q[::-1], c[1])
            if k % 2: q = [(x - .7, y - .5, .03), (x + .7, y - .5, .03), (x, y + .7, .14)]; M.face(q, L[k % 3])
        return M
    clumps = [(R.uniform(-6.4, 6.4), R.gauss(0, 1.35), C[(0, 1, 2, 0, 3, 4, 1, 5, 0, 2, 1, 6)[i % 12]]) for i in range((31, 24)[lod])]
    for i, (cx, cy, c) in enumerate(clumps):
        for j in range((5, 3)[lod]):
            a, d = i + j * 2.4, .12 + .13 * j; x, y = cx + math.cos(a) * d, cy + math.sin(a) * d; h = R.uniform(.62, 1.02) * (1 - .06 * j); r = .078 * (1, 1.35)[lod]
            if lod == 0:
                cyl(M, x, y, 0, h * .34, .012, '#6b8a4a', 3)
                for z0, z1, q0, q1, col in ((.32, .46, .75, 1.08, 0), (.46, .6, 1.0, .86, 1), (.6, .78, .92, .62, 0), (.78, 1.04, .56, .06, 2)): cyl(M, x, y, h * z0, h * z1, r * q0, c[col], 5, r * q1)
            else: cyl(M, x, y, h * .3, h * .7, r * .9, c[0], 4, r * .95); cyl(M, x, y, h * .7, h * 1.02, r * .8, c[2], 3, .008)
        for j in range((7, 4)[lod]):   # the ruff: palmate leaves, flat and a little cupped
            a = i * 1.3 + j * math.tau / (7, 4)[lod]; d = R.uniform(.2, .34); z = R.uniform(.14, .3); x, y = cx + math.cos(a) * d, cy + math.sin(a) * d; w = (.17, .25)[lod]; P = [(x + math.cos(a + t) * w, y + math.sin(a + t) * w, z + .05 * math.cos(t)) for t in (0, 1.26, 2.51, 3.77, 5.03)]; M.face(P, L[(i + j) % 3])
    return M


def blade(M, x, y, z, a, lean, h, w, col, up=.55):
    """One arching grass blade: two pieces, seen from both sides."""
    c, s = math.cos(a), math.sin(a); p = (x + c * lean * .45, y + s * lean * .45, z + h * up + h * .25); t = (x + c * lean, y + s * lean, z + h * .72)
    for q in ([(x + s * w, y - c * w, z), (x - s * w, y + c * w, z), (p[0] - s * w * .8, p[1] + c * w * .8, p[2]), (p[0] + s * w * .8, p[1] - c * w * .8, p[2])], [(p[0] + s * w * .8, p[1] - c * w * .8, p[2]), (p[0] - s * w * .8, p[1] + c * w * .8, p[2]), t]): M.face(q, col); M.face(q[::-1], col)


def tussock(lod):
    """Snow tussock, a patch 14 m by 6: fountains of fine gold blades, pale at the tips, knee to waist high."""
    M = K.Mesh(f'tussock-{lod}'); R = random.Random(31); G1 = ('#c9a558', '#d8b86c', '#b98f48', '#e2c988')
    for i in range((15, 13, 7)[lod]):
        x, y, s = R.uniform(-6.8, 6.8), R.gauss(0, 1.5), R.uniform(.62, 1.1)
        if lod == 2:
            for a in (.3 * i,): c, d = math.cos(a) * s * .6, math.sin(a) * s * .6; q = [(x - c * .5, y - d * .5, 0), (x + c * .5, y + d * .5, 0), (x + c, y + d, s * .75), (x - c, y - d, s * .75)]; M.face(q, G1[i % 4]); M.face(q[::-1], G1[i % 4])
            continue
        n = (22, 9)[lod]
        for k in range(n): a = k * 2.399 + i; t = (k + .5) / n; blade(M, x + math.cos(a) * .07, y + math.sin(a) * .07, 0, a, s * (.2 + .85 * t), s * (1.05 - .5 * t), (.018, .036)[lod], G1[(k + i) % 4])
        cyl(M, x, y, 0, s * .2, .17 * s, '#8f7440', (6, 4)[lod], .1 * s)
    return M


def scrub(lod):
    """Matagouri on the old river flats, a thicket 9 m across: grey-brown, spiny, see-through, small stones under it."""
    M = K.Mesh(f'scrub-{lod}'); R = random.Random(17); W, V = ('#6f6656', '#7d7361', '#5f574a'), ('#5e6246', '#6c6d50', '#535840')
    for i in range((7, 7, 6)[lod]):
        x, y, s = R.uniform(-4, 4), R.uniform(-2.2, 2.2), R.uniform(.75, 1.55)
        if lod == 2: dome(M, x, y, -.1, [(s * .75, 0), (0, s * .95)], V[i % 3], 4)
        else: [dome(M, x + math.cos(i + q * 2.1) * s * .34, y + math.sin(i + q * 2.1) * s * .34, -.08, [(s * .4, 0), (s * .47, s * .3), (s * .3, s * (.58 + .12 * q)), (0, s * (.72 + .12 * q))], V[(i + q) % 3], (6, 5)[lod]) for q in range(3)]
        if lod == 2: continue
        for k in range((13, 6)[lod]): a, e = k * 2.399, R.uniform(.35, 1.3); r = s * R.uniform(.85, 1.12); bar(M, (x, y, 0), (x + math.cos(a) * math.cos(e) * r * .72, y + math.sin(a) * math.cos(e) * r * .72, s * .3 + math.sin(e) * r * .82), .016 * s, W[k % 3], 3)
    rocks(M, (7, 4, 0)[lod], 4.6, .14, .42, ('#9a9d9c', '#858988', '#abaeab'), 23, min(lod, 2)); return M


def cabin(lod):
    """A holiday cabin: one room and a porch under a steep iron roof."""
    M = K.Mesh(f'cabin-{lod}'); D = '#75604a'; bx(M, -3, 3, -3.4, 1.8, -2.8, 2.5, D); gable(M, -3, 3, -3.4, 3.6, 2.5, 2.3, .35, RED_D, D, 'y'); bx(M, -3, 3, 1.8, 3.5, -.6, .12, TIM_L); posts(M, (-2.85, 2.85), 3.4, 2.5, .07, TIM); win(M, -1.4, 1.8, .7, 1.6, 1.3, True); door(M, 1.3, 1.8, .95, 2.05, GRN)
    if lod == 0: bx(M, -2.3, -.9, 2.5, 2.9, .42, .5, TIM); [bx(M, -2.98 + .5 * k, -2.94 + .5 * k, 1.8, 1.83, 0, 2.5, '#665340') for k in range(13)]
    return M


def centre(lod):
    """The park centre under the pines: a long low lodge, dark boards, a green iron roof, a wall of windows to the mountain, a deck with sunshades."""
    M = K.Mesh(f'centre-{lod}'); D, D2 = '#6b5440', '#54412f'
    bx(M, -13, 5, -5, 4, -2.8, 3, D); gable(M, -13, 5, -5, 4, 3, 2.3, .8, GRN, D, 'x'); bx(M, 5, 12, -7, 5, -2.8, 3.2, SCH); gable(M, 5, 12, -7, 5, 3.2, 3.1, .8, GRN, D2, 'y')
    for k in range(6): win(M, -11.5 + 2.6 * k, 4, .5, 2.1, 2.1, k % 3 < 2, frame=D2)
    win(M, 7.2, 5, .5, 2.2, 2.3, True, frame=D2); win(M, 10, 5, .5, 2.2, 2.3, True, frame=D2); door(M, 3.2, 4, 1.5, 2.2, RED); bx(M, -13.5, 5, 4, 8.6, -.8, .14, TIM_L); bx(M, -6.8, -5.4, -1.6, -.4, 3.4, 6.4, SCH_D)
    if lod < 2:
        for k in range(24): bx(M, -12.95 + .75 * k, -12.9 + .75 * k, 4, 4.03, 2.65, 3, D2)
        [bx(M, x - .05, x + .05, 8.4, 8.5, .1, 1.05, TIM) for x in range(-13, 5, 2)]; bar(M, (-13.4, 8.45, 1.05), (1.6, 8.45, 1.05), .05, TIM, 4)
    for x, c in ((-11, '#e8d8a8'), (-7.4, JADE), (-3.8, '#e8d8a8')): seat(M, x, 6.4, min(lod, 1), WHT); bar(M, (x, 6.4, .7), (x, 6.4, 2.7), .035, TIM_L, 4); cyl(M, x, 6.4, 2.25, 2.85, 1.35, c, (8, 6, 5)[lod], .05)
    for x, y, a in ((24, -4, .2), (34, -2, .1), (44, -3, -.05), (29, -20, .25), (40, -21, 0)):   # its holiday cabins
        o = cabin(max(1, lod)); c, t = math.cos(a), math.sin(a); [M.face([(x + o.v[i][0] * c - o.v[i][1] * t, y + o.v[i][0] * t + o.v[i][1] * c, o.v[i][2]) for i in f], q) for f, q in zip(o.f, o.c)]
    return M


def hangar(lod):
    """An airfield hangar, 18 m by 15: ribbed grey iron, a low gable, its door half open on the dark inside, a jade band."""
    M = K.Mesh(f'hangar-{lod}'); bx(M, -9, 9, -8, 7, -1.5, 5.4, '#c3c8c6'); gable(M, -9, 9, -8, 7, 5.4, 1.9, .3, IRN, '#c3c8c6', 'y'); bx(M, -9.05, 9.05, -8.05, 7.05, 4.5, 5.0, JADE); bx(M, -7.4, 7.4, 7, 7.08, 0, 4.4, '#262b2d'); bx(M, -7.6, -1.2, 7.08, 7.2, 0, 4.5, '#dfe3e0'); bx(M, 5.2, 7.6, 7.08, 7.2, 0, 4.5, '#dfe3e0')
    if lod < 2: [bx(M, x - .05, x + .05, 7.2, 7.24, 0, 4.4, '#aab0ae') for x in (-7, -6, -5, -4, -3, -2, 5.8, 6.6)]; [bx(M, *sorted((s * 9, s * 9.04)), y, y + .08, -1, 5.4, '#a9afad') for s in (-1, 1) for y in range(-7, 7, 2)]
    return M


def heli(lod):
    """A red and white tour helicopter on its skids, the rotor at rest."""
    M = K.Mesh(f'heli-{lod}'); n = (9, 7, 5)[lod]; P = [(2.55, .95, .01), (2.2, 1.1, .5), (1.4, 1.3, .86), (.2, 1.42, .98), (-1.0, 1.5, .9), (-2.0, 1.75, .42), (-5.6, 2.05, .13)]   # (y, z of the axis, radius)
    for k, ((y0, z0, r0), (y1, z1, r1)) in enumerate(zip(P, P[1:])):
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n; p = lambda y, z, r, t: (math.cos(t) * r * .92, y, z + math.sin(t) * r); up = math.sin((a + b) / 2); c = GLASS if k in (1, 2) and up > -.15 else (WHT if up > .35 and k > 2 else RED)
            M.face([p(y0, z0, r0, a), p(y1, z1, r1, a), p(y1, z1, r1, b), p(y0, z0, r0, b)], c)
    bx(M, -.05, .05, -6.0, -5.45, 1.55, 2.75, WHT); bx(M, -.9, .9, -4.9, -4.55, 2.0, 2.06, WHT); bx(M, -.42, .42, -1.3, .7, 2.3, 2.62, RED_D); bar(M, (0, -.2, 2.6), (0, -.2, 3.05), .07, IRN_D, 5)
    for a in (.4, 2.49, 4.59): c, s = math.cos(a), math.sin(a); q = [(s * .13, -.2 - c * .13, 3.06), (c * 5.2 + s * .1, -.2 + s * 5.2 - c * .1, 2.98), (c * 5.2 - s * .1, -.2 + s * 5.2 + c * .1, 2.98), (-s * .13, -.2 + c * .13, 3.06)]; M.face(q, CHA); M.face(q[::-1], CHA)
    for s in (-1, 1): bar(M, (s * 1.05, -1.6, .08), (s * 1.05, 2.1, .08), .05, IRN, 4); [bar(M, (s * 1.05, y, .08), (s * .5, y, .75), .04, IRN, 4) for y in (-.9, 1.2)]
    return M


def skiplane(lod):
    """A high-winged ski plane on its skis: white, a red cheat line, red wing tips and tail."""
    M = K.Mesh(f'skiplane-{lod}'); n = (9, 7, 5)[lod]; P = [(4.1, 1.5, .34), (3.2, 1.5, .58), (1.9, 1.62, .76), (-.8, 1.66, .74), (-2.6, 1.62, .44), (-5.2, 1.72, .12)]
    for k, ((y0, z0, r0), (y1, z1, r1)) in enumerate(zip(P, P[1:])):
        for i in range(n): a, b = math.tau * i / n, math.tau * (i + 1) / n; p = lambda y, z, r, t: (math.cos(t) * r * .9, y, z + math.sin(t) * r); up = math.sin((a + b) / 2); M.face([p(y0, z0, r0, a), p(y1, z1, r1, a), p(y1, z1, r1, b), p(y0, z0, r0, b)], GLASS if k == 2 and .1 < up < .95 else RED if -.5 < up < .1 else WHT)
    M.face([(math.cos(math.tau * i / n) * .31, 4.1, 1.5 + math.sin(math.tau * i / n) * .34) for i in range(n)][::-1], IRN_D); bx(M, -6.4, 6.4, .1, 1.7, 2.36, 2.5, WHT); [bx(M, *sorted((s * 6.4, s * 7.3)), .2, 1.6, 2.37, 2.5, RED) for s in (-1, 1)]; [bar(M, (s * .6, .8, 1.15), (s * 3.2, .9, 2.38), .05, WHT, 4) for s in (-1, 1)]
    bx(M, -2.2, 2.2, -5.3, -4.5, 1.75, 1.83, WHT); M.face([(.05, -4.2, 1.8), (.05, -5.4, 1.8), (.05, -5.6, 3.3), (.05, -5.0, 3.3)], RED); M.face([(-.05, -4.2, 1.8), (-.05, -5.4, 1.8), (-.05, -5.6, 3.3), (-.05, -5.0, 3.3)][::-1], RED); bx(M, -.06, .06, 4.2, 4.26, .55, 2.45, CHA); cyl(M, 0, 4.2, 1.4, 1.6, .12, RED, 5)
    for s in (-1, 1): bx(M, *sorted((s * .85, s * 1.25)), -.1, 2.9, .06, .14, '#d8dcd8'); bar(M, (s * 1.05, 1.4, .1), (s * .5, 1.3, 1.05), .05, IRN, 4)
    bx(M, -.14, .14, 3.1, 4.5, .06, .13, '#d8dcd8'); bar(M, (0, 3.7, .1), (0, 3.6, 1.1), .045, IRN, 4); return M


def layby(lod):
    """A gravel lay-by, 44 m along x, its splayed ends and grassy skirt running into the ground; a low timber rail, an information panel, a bench, a table."""
    M = K.Mesh(f'layby-{lod}'); T = [(-22, 4), (-14, -3.6), (14, -3.6), (22, 4)]; B = [(-25, 4.0), (-15.4, -6), (15.4, -6), (25, 4.0)]; n = (11, 6, 1)[lod]; R = random.Random(4); C = ('#aba08a', '#b2a78f', '#a69b85')
    for i in range(n):   # (tones across the gravel)
        a, b = i / n, (i + 1) / n; M.face([(-14 + 28 * a, -3.6, 0), (-14 + 28 * b, -3.6, 0), (-22 + 44 * b, 4, 0), (-22 + 44 * a, 4, 0)], C[i % 3])
    for (a, b), (c, d) in zip(zip(T, T[1:]), zip(B, B[1:])): M.face([(*a, 0), (*c, -1.7), (*d, -1.7), (*b, 0)], '#7d7662')
    posts(M, [-13 + 3.25 * k for k in range(9)], -3.2, .78, .08, TIM); bx(M, -13.1, 13.1, -3.29, -3.11, .62, .8, TIM_L); posts(M, (-8.6, -7.0), -2.4, 1.0, .05, TIM_D); M.quad((-8.8, -2.2, .9), (-6.8, -2.2, .9), (-6.8, -2.7, 1.35), (-8.8, -2.7, 1.35), '#e6e2d2'); lod < 2 and M.quad((-8.7, -2.22, .93), (-7.6, -2.22, .93), (-7.6, -2.67, 1.33), (-8.7, -2.67, 1.33), '#7f9fb0')
    bx(M, 1.6, 3.8, -2.7, -2.25, .4, .48, TIM_L); [bx(M, x, x + .12, -2.65, -2.3, 0, .4, TIM_D) for x in (1.8, 3.5)]; bx(M, 7.6, 9.6, -2.4, -1.6, .7, .77, TIM_L); [bx(M, 7.6, 9.6, y, y + .28, .4, .46, TIM_L) for y in (-2.95, -1.35)]; [bx(M, x, x + .1, -2.9, -1.1, .3, .4, TIM) or bx(M, x, x + .1, -2.1, -1.9, 0, .7, TIM) for x in (7.9, 9.2)]
    if lod == 0: [dome(M, R.uniform(-20, 20), R.uniform(-5.2, -4.2), -.75, [(.22, 0), (.26, .12), (0, .3)], '#989a92', 5) for _ in range(14)]
    return M


def airfield(lod):
    """Glentanner's field: the hangar, two helicopters on their pads, two ski planes and the windsock on the grass: one model, one draw call."""
    M = K.Mesh(f'airfield-{lod}')
    def add(o, x, y, a):
        c, s = math.cos(a), math.sin(a)
        for f, col in zip(o.f, o.c): M.face([(x + o.v[i][0] * c - o.v[i][1] * s, y + o.v[i][0] * s + o.v[i][1] * c, o.v[i][2]) for i in f], col)
    add(hangar(lod), 4, -26, 0); add(heli(lod), -10, 2, .7); add(heli(lod), 9, 6, .45); add(skiplane(lod), -34, 12, -.5); add(skiplane(lod), -50, 4, -.7); add(sock(lod), -24, 26, .6); [bx(M, x - 4.6, x + 4.6, y - 4.6, y + 4.6, -.6, .05, '#9d9a8e') for x, y in ((-10, 2), (9, 6))]; return M


def sock(lod):
    """A windsock on its mast."""
    M = K.Mesh(f'sock-{lod}'); n = (8, 6, 4)[lod]; cyl(M, 0, 0, 0, 5.4, .06, WHT_D, n, .04); P = [(.34, 5.25), (.3, 5.2), (.25, 5.08), (.2, 4.9), (.14, 4.66)]
    for k, ((r0, z0), (r1, z1)) in enumerate(zip(P, P[1:])):
        for i in range(n): a, b = math.tau * i / n, math.tau * (i + 1) / n; x0, x1 = .15 + .62 * k, .15 + .62 * (k + 1); q = [(x0, math.cos(a) * r0, z0 + math.sin(a) * r0), (x1, math.cos(a) * r1, z1 + math.sin(a) * r1), (x1, math.cos(b) * r1, z1 + math.sin(b) * r1), (x0, math.cos(b) * r0, z0 + math.sin(b) * r0)]; c = ('#e8622a', WHT)[k % 2]; M.face(q, c); M.face(q[::-1], c)
    return M


def cairn(lod):
    """The lay-by's monument: a squat cairn of river stones with a plate, two benches of split log."""
    M = K.Mesh(f'cairn-{lod}'); n = (10, 8, 6)[lod]; C = ('#9a9d94', '#83877f', '#b0b2a8', '#75786f'); R = random.Random(9); dome(M, 0, 0, -.3, [(1.15, 0), (1.05, .9), (.85, 1.7), (.6, 2.25), (0, 2.4)], C[1], n)
    if lod < 2:
        for k in range((46, 22)[lod]): t = R.random(); a = k * 2.399; r = 1.1 - .42 * t; s = R.uniform(.14, .25); dome(M, math.cos(a) * r, math.sin(a) * r, t * 1.75 - .05, [(s * .8, -s * .6), (s, 0), (s * .6, s * .6), (0, s * .75)], C[k % 4], 5)
    bx(M, -.36, .36, .86, 1.2, .95, 1.45, '#4a4f4c'); bx(M, -.3, .3, 1.2, 1.215, 1.0, 1.4, '#b8954a'); [(bx(M, x - .9, x + .9, .4, .8, .34, .5, TIM_L), bx(M, x - .7, x - .5, .45, .75, -.3, .34, TIM), bx(M, x + .5, x + .7, .45, .75, -.3, .34, TIM)) for x in (-3, 3)]; return M


def unwin(lod):
    """The alpine club's lodge: a long low timber house on river stone, a rust-red iron roof, one tall chimney, skis by the door."""
    M = K.Mesh(f'unwin-{lod}'); D = '#80684e'; bx(M, -9.5, 9.5, -4.4, 4, -1.2, 3, D); bx(M, -9.56, 9.56, -4.46, 4.06, -1.2, .9, SCH); gable(M, -9.5, 9.5, -4.4, 4, 3, 2.9, .7, RED_D, D, 'x'); bx(M, 1.5, 7, 4, 6.6, -1, 2.9, D); gable(M, 1.5, 7, 2, 6.6, 2.9, 2.3, .5, RED_D, TIM_L, 'y'); [win(M, x, 4, 1.2, 1.5, 1.2, k % 3 < 2) for k, x in enumerate((-8, -5.8, -1.6, .4))]; win(M, 4.25, 6.6, .9, 3.2, 1.7, True); door(M, -3.7, 4, 1.1, 2.1, GRN); bx(M, -9.9, -8.7, -1.2, .4, -1, 7.2, SCH)
    if lod < 2: bx(M, -5.4, 1.2, 4, 5.6, -.8, .1, TIM_L); [bar(M, (x, 4.5, .1), (x, 4.12, 2.0), .04, c, 4) for x, c in ((-2.7, RED), (-2.55, RED), (-2.3, '#e2a032'), (-2.15, '#e2a032'))]; [bx(M, -9.5 + .8 * k, -9.46 + .8 * k, 4, 4.03, .9, 3, '#6c573f') for k in range(14)]
    return M


def motel(lod):
    """Four motel units side by side, 26 m: steep dark gables to the mountain, river-stone piers, a deck below and a balcony above each."""
    M = K.Mesh(f'motel-{lod}'); C = ('#7a6650', '#5f6a5c', '#8a7358', '#59625c')
    for k in range(4):
        x = -9.75 + 6.5 * k; y = (0, .9)[k % 2]; bx(M, x - 3.1, x + 3.1, -6, 2 + y, -1.2, 4.6, C[k]); gable(M, x - 3.1, x + 3.1, -6, 3.4 + y, 4.6, 3.5, .35, '#434d4c', C[k], 'y'); bx(M, x - 3.35, x - 2.95, -6, 3.5 + y, -1.2, 4.6, SCH); win(M, x, 2 + y, .25, 4, 2.15, True, frame=CHA); win(M, x, 2 + y, 3.05, 3.4, 1.9, k % 3 > 0, frame=CHA); bx(M, x - 2.95, x + 3.1, 2 + y, 3.4 + y, 2.65, 2.8, TIM_L); bx(M, x - 2.95, x + 3.1, 2 + y, 4.2 + y, -.8, .12, TIM_L)
        if lod < 2: bar(M, (x - 2.9, 3.35 + y, 3.75), (x + 3.05, 3.35 + y, 3.75), .05, TIM, 4); [bx(M, x - 2.9 + i * .74, x - 2.86 + i * .74, 3.33 + y, 3.37 + y, 2.8, 3.75, TIM) for i in range(9 if lod == 0 else 0)]
    return M


def motelb(lod):
    """The older motel wing, 26 m: one long low roof in rust red, five doors under a verandah, a lattice of stone piers."""
    M = K.Mesh(f'motelb-{lod}'); D = '#8f8064'; bx(M, -13, 13, -4, 3.2, -2, 2.8, D); gable(M, -13, 13, -4, 5.2, 2.8, 2.5, .5, RED_D, D, 'x'); bx(M, -13, 13, 3.2, 5, -1.6, .12, TIM_L); posts(M, [-12.8 + 5.12 * k for k in range(6)], 4.9, 2.8, .1, TIM)
    for k in range(5): x = -10.4 + 5.2 * k; win(M, x - .8, 3.2, .5, 2.1, 1.7, False, frame=CHA); door(M, x + 1.4, 3.2, .95, 2.1, (GRN, '#33475a')[k % 2])
    for x in (-13.05, -2.6, 7.8): bx(M, x, x + .5, -4.1, 4, -2, 3, SCH)
    return M


def mtlodge(lod):
    """The lodge and bar at the village turn: three storeys in dark board over stone, two big cross gables of glass, a long iron roof, a lit terrace."""
    M = K.Mesh(f'mtlodge-{lod}'); D, D2 = '#6a5140', '#4c3a2d'; bx(M, -19, 19, -6.5, 5.5, -1.5, 7.6, D); bx(M, -19.08, 19.08, -6.58, 5.58, -1.5, 2.5, SCH); gable(M, -19, 19, -6.5, 5.5, 7.6, 4.6, .9, '#4a5654', D, 'x')
    for x in (-10, 10): bx(M, x - 4.6, x + 4.6, 5.5, 8.2, -1.5, 7.4, D2); gable(M, x - 4.6, x + 4.6, 0, 8.2, 7.4, 4.9, .9, '#4a5654', TIM, 'y'); [win(M, x + d, 8.2, z, 2.3, 2, (d + z) % 2 < 1.5, frame=TIM_L) for d in (-2.8, 0, 2.8) for z in (.4, 3, 5.4)]; glow(x - 1.7, x + 1.7, 8.2, 8.26, 8.2, 9.7, LIT)
    for f, z in enumerate((.5, 3.2, 5.6)): [win(M, x, 5.5, z, 1.6, 1.5, (k + f) % 3 < 2, frame=TIM_L) for k, x in enumerate((-17.2, -4, -1.4, 1.4, 4, 17.2)) if not (f == 0 and abs(x) < 2)]
    door(M, 0, 5.5, 2.6, 2.5, '#8a3a2e'); bx(M, -3.4, 3.4, 5.5, 8, 2.75, 3.0, TIM_L); posts(M, (-3.2, 3.2), 7.8, 2.8, .13, TIM); bx(M, 13.4, 15, -2, -.4, 8, 14, SCH); bx(M, -16, 16, 8.2, 11.5, -1, .1, '#a8a296')
    if lod < 2: [(seat(M, x, 10, lod, c)) for x, c in ((-12.5, JADE), (-8.5, WHT), (8.5, WHT), (12.5, JADE))]; [bx(M, *q, 5.5, 5.53, 2.5, 7.6, D2) for q in [(-18.9 + .95 * k, -18.85 + .95 * k) for k in range(40)] if not any(abs(q[0] - x) < 4.7 for x in (-10, 10))]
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


# [route polish, 18 Dec 2026] the Crown Range's own: Arrowtown's front gardens and its two-storey hotel, McDonnell Road's golf, dry-stone schist, briar, tors, shelterbelts
def slab(M, x, y, z, w, d, h, a, tilt, col, top=None, nib=.12):
    """A tilted flat stone: w by d by h, turned by a, its bed dipping by tilt along its own x; corners nibbled so no two look sawn."""
    c, s, ct, st = math.cos(a), math.sin(a), math.cos(tilt), math.sin(tilt); P = lambda u, v, t: (x + (u * ct - t * st) * c - v * s, y + (u * ct - t * st) * s + v * c, z + u * st + t * ct)
    k = nib; Q = [(-w / 2, -d / 2 * (1 - k)), (-w / 2 * (1 - 2 * k), -d / 2), (w / 2 * (1 - k), -d / 2 * (1 - k / 2)), (w / 2, d / 2 * (1 - 2 * k)), (w / 2 * (1 - 2 * k), d / 2), (-w / 2 * (1 - k / 2), d / 2 * (1 - k))]
    T = [P(u, v, h) for u, v in Q]; B_ = [P(u * 1.04, v * 1.04, 0) for u, v in Q]; M.face(T, top or col); [M.face([B_[i], B_[(i + 1) % 6], T[(i + 1) % 6], T[i]], col) for i in range(6)]


SCHIST = ('#8c877d', '#969188', '#7f7a72', '#a09a90', '#868178', '#918c83')


def plate(M, x, y, z, w, d, h, a, tilt, R, col, top, n=9):
    """A plate of schist: a ragged outline of n corners, narrower above than below, its bed dipping along its own x."""
    c, s, ct, st = math.cos(a), math.sin(a), math.cos(tilt), math.sin(tilt); P = lambda u, v, t: (x + (u * ct - t * st) * c - v * s, y + (u * ct - t * st) * s + v * c, z + u * st + t * ct)
    Q = [(math.cos(i * math.tau / n) * R.uniform(.78, 1.08), math.sin(i * math.tau / n) * R.uniform(.75, 1.1), R.uniform(.8, 1.15)) for i in range(n)]; k = R.uniform(.8, .95)
    B_, T = [P(u * w / 2, v * d / 2, 0) for u, v, _ in Q], [P(u * w / 2 * k, v * d / 2 * k, h * t) for u, v, t in Q]; m = P(0, 0, h * 1.03)
    for i in range(n): j = (i + 1) % n; M.face([B_[i], B_[j], T[j], T[i]], col); M.face([T[i], T[j], m], top)


def rockstack(lod):   # ("stack": the game's surface rules leave it as rock)
    """A schist tor, 10 m long and 4 m high: plates of grey rock dipping one way, worn and split, lichen on their backs, blocks at the foot."""
    M = K.Mesh(f'rockstack-{lod}'); R = random.Random(72); n = (9, 7, 5)[lod]
    for cx, cy, w, k, dp, dip in ((-2.0, 0, 5.6, 8, 3.6, .3), (2.2, -.6, 4.6, 6, 3.0, .26), (4.8, .8, 2.8, 3, 2.0, .36), (-4.9, .9, 2.4, 2, 1.8, .22)):
        z = -.8; plate(M, cx, cy, -3.4, w, dp, 2.9, 0, .06, R, SCHIST[2], SCHIST[2], n); k = k if lod < 2 else (k + 1) // 2
        for i in range(k): q = (1 - .55 * (i / k) ** 1.4); t = R.uniform(.28, .8) * (1 if lod < 2 else 2); plate(M, cx + .13 * i + R.uniform(-.35, .35), cy + R.uniform(-.25, .25), z, w * q * R.uniform(.78, 1.1), dp * q * R.uniform(.8, 1.15), t, R.uniform(-.3, .3), dip, R, SCHIST[R.randrange(6)], ('#9a9684', '#a09a86', '#8f8e7c', '#a5a094')[R.randrange(4)], n); z += t * .84
    if lod < 2: [plate(M, math.cos(g * 2.4) * R.uniform(3, 6.2), math.sin(g * 2.4) * R.uniform(1.6, 3.2), -.4, R.uniform(.6, 1.6), R.uniform(.5, 1.1), R.uniform(.5, .95), R.uniform(0, 3), R.uniform(-.3, .3), R, SCHIST[g % 6], SCHIST[(g + 3) % 6], 6) for g in range((12, 6)[lod])]
    return M


def cutstack(lod):
    """A schist cutting, 24 m along x and 5 m high, for the foot of a bank that starts 10 m from the road's middle: split beds in ledges, dying away into the grass at both ends
    and behind. z = 0 is the road; the face looks +Y."""
    M = K.Mesh(f'cutstack-{lod}'); R = random.Random(44); n, m = ((26, 8), (15, 5), (8, 3))[lod]; hump = lambda u: max(.04, math.sin(math.pi * u) ** .55 * (.8 + .13 * math.sin(u * 9) + .09 * math.sin(u * 23 + 1)))
    G_ = []
    for i in range(n + 1):
        u = i / n; H = 5.2 * hump(u); col = []
        for j in range(m + 1): v = j / m; step = (j % 2) * .55 * (u > .05 and u < .95); col.append((-12 + 24 * u + (R.uniform(-.3, .3) if 0 < i < n else 0) + v * .9, 1.1 * hump(u) - v * 2.6 - step + R.uniform(-.3, .3) * hump(u), -.7 + (H + .7) * v + R.uniform(-.2, .2) * hump(u) + .9 * (u - .5) * v))
        G_.append(col + [(-12 + 24 * u, -4.6, H * .98 + R.uniform(-.1, .25)), (-12 + 24 * u, -9, H * .8 - .2)])
    L_ = ('#948f80', '#a19b88', '#8a8877', '#9c9474')
    for i in range(n):
        for j in range(len(G_[0]) - 1):
            A_, B_, C_, D_ = G_[i][j], G_[i + 1][j], G_[i + 1][j + 1], G_[i][j + 1]; c = L_[(i + j) % 4] if j >= m else SCHIST[(j * 2 + R.randrange(3)) % 6]
            if (i + j) % 2: M.face([B_, A_, D_], c); M.face([B_, D_, C_], c)
            else: M.face([B_, A_, C_], c); M.face([A_, D_, C_], c)
    if lod < 2: [plate(M, R.uniform(-10, 10), R.uniform(1.1, 2.0), -.3, R.uniform(.5, 1.5), R.uniform(.4, 1.0), R.uniform(.4, .8), R.uniform(0, 3), R.uniform(-.3, .3), R, SCHIST[g % 6], SCHIST[(g + 3) % 6], 6) for g in range((14, 7)[lod])]
    return M


def tuft(lod, leaf=None, tip=None):
    """Snow tussock for a hillside, 3.4 m across: four dense fountains of gold leaf bending over at pale tips, knee to waist high, rooted below the ground for a slope."""
    M = K.Mesh(f'tuft-{lod}'); R = random.Random(37); G1, TIP = ('#b3965a', '#bfa265', '#a3874e', '#c6ab70', '#977c48'), ('#d3bd88', '#dccaa0', '#cdb57c')
    G1, TIP = leaf or G1, tip or TIP
    for i in range(4):
        a0 = i * 2.4; x, y, s = math.cos(a0) * (.25 + .42 * i), math.sin(a0) * (.2 + .28 * i), R.uniform(.85, 1.25); n = (46, 20, 5)[lod]
        for k in range(n):
            a = k * 2.399 + i; t = (k + .5) / n; c, d = math.cos(a), math.sin(a); w = (.06, .11, .34)[lod] * s; e = 1.42 - 1.0 * t; L_ = s * (1.12 - .1 * t) * R.uniform(.85, 1.1); r0 = .17 * s * t; col = G1[(k * 2 + i) % 5]
            P0 = [(x + c * r0 + d * w * u, y + d * r0 - c * w * u, -.4) for u in (1, -1)]; rm, zm = r0 + L_ * .62 * math.cos(e), L_ * .68 * math.sin(e); P1 = [(x + c * rm + d * w * .8 * u, y + d * rm - c * w * .8 * u, zm) for u in (1, -1)]
            rt, zt = r0 + L_ * (math.cos(e) * 1.0 + .16), L_ * (math.sin(e) * .98 - .3 * t); T_ = (x + c * rt, y + d * rt, zt)
            if lod == 2: q = [*P0, T_]; M.face(q, G1[(i + k) % 4]); M.face(q[::-1], G1[(i + k) % 4]); continue
            for q, cl in (([P0[0], P0[1], P1[1], P1[0]], col), ([P1[0], P1[1], T_], TIP[k % 3])): M.face(q, cl); M.face(q[::-1], cl)
    return M


def schistwall(lod):
    """Dry-stone schist wall, 12 m along x, waist high: courses of long flat stones, uprights on edge along the top."""
    M = K.Mesh(f'schistwall-{lod}'); R = random.Random(5)
    if lod == 2: bx(M, -6, 6, -.3, .3, -.6, .95, SCHIST[0]); bx(M, -6, 6, -.24, .24, .95, 1.15, SCHIST[2]); return M
    bx(M, -5.95, 5.95, -.22, .22, -.6, .9, '#5f584e')
    for c in range((5, 3)[lod]):
        h = (.2, .33)[lod]; z = -.08 + c * h; x = -6 + R.uniform(0, .2)
        while x < 5.9:
            w = min(6 - x, R.uniform(.45, 1.25) * (1, 1.6)[lod]); o = R.uniform(.24, .31); bx(M, x + .02, x + w - .02, -o, o, z + .015, z + h - .015, R.choice(SCHIST)); x += w
    x = -5.95
    while x < 5.9: w = R.uniform(.13, .24) * (1, 2)[lod]; bx(M, x, x + w * .9, -.25, .25, .9, .9 + R.uniform(.17, .33), R.choice(SCHIST)); x += w
    return M


def briar(lod, leaf=None, hip='#a83a30'):
    """Sweet briar on the Zig Zag in April, 4.4 m across, rooted deep enough for a steep bank: russet and yellow leaf on arching canes, red hips all over it, dry grass between."""
    M = K.Mesh(f'briar-{lod}'); R = random.Random(29); L = leaf or ('#766543', '#857148', '#68623f', '#8a6c46', '#5f5d3d'); n = (4, 4, 3)[lod]   # (far off: three plain mounds)
    for i in range(n):
        x, y, s = -1.7 + 3.4 * (i + R.uniform(.2, .8)) / n, R.uniform(-.7, .7), R.uniform(1.0, 1.6); lod < 2 and dome(M, x, y, -1.1, [(s * .5, 0), (s * .72, 1.1), (0, 1.7)], L[4], 6 - lod)
        if lod == 2: dome(M, x, y, -.5, [(s * .85, 0), (s * .95, s * .7), (0, s * 1.4)], L[i % 5], 4); continue
        B_ = []
        for q in range((7, 4)[lod]):
            a = i + q * 2.4; r = s * (.12 + .1 * q) * (1, 1.5)[lod]; k = s * R.uniform(.3, .46); z = s * .06 + (s * .62 - r * .55) * (q % 2 or .35); B_.append((x + math.cos(a) * r, y + math.sin(a) * r, z, k)); dome(M, *B_[-1][:3], [(k * .6, 0), (k, k * .45), (k * .7, k * .95), (0, k * 1.25)], L[(i * 2 + q) % 5], 6 - lod)
        for k in range((6, 3)[lod]): a = k * 2.399 + i; r = s * R.uniform(.7, 1.05); bar(M, (x, y, .1), (x + math.cos(a) * r * .7, y + math.sin(a) * r * .7, s * R.uniform(.7, 1.05)), .018, '#6f5238', 3)
        if lod == 0:
            for k in range(9): bx_, by_, bz, kk = B_[k % 7]; a, u = R.uniform(0, math.tau), R.uniform(.45, 1.0); dome(M, bx_ + math.cos(a) * kk * u, by_ + math.sin(a) * kk * u, bz + kk * (1.2 - .8 * u * u), [(.035, 0), (.05, .045), (0, .09)] if hip == '#a83a30' else [(.06, 0), (.11, .05), (0, .07)], hip, 4)
    return M


def beltstack(lod):
    """A clipped macrocarpa shelterbelt, 36 m along x and 7.5 m high: dark green, fluted, a ragged top, bare legs under it."""
    M = K.Mesh(f'beltstack-{lod}'); R = random.Random(13); G_ = ('#2f4630', '#38523a', '#293d2b', '#425a3a'); n = (26, 14, 7)[lod]; X = [-18 + 36 * i / n for i in range(n + 1)]; H_ = [(.0, 1.0, .82), (.55, 1.12, .9), (.85, .82, 1.0)]
    Z = [1.0, 3.2, 5.6, 7.2] if lod < 2 else [.6, 7.0]; W = [1.5, 1.75, 1.5, .95] if lod < 2 else [1.6, 1.2]; J = [[(R.uniform(-.28, .28) + .22 * (-1) ** i, R.uniform(-.35, .5)) for _ in Z] for i in range(n + 1)]
    p = lambda i, j, s: (X[i], s * (W[j] + J[i][j][0]) * (.6 if i in (0, n) else 1), Z[j] + J[i][j][1] * (1 if j == len(Z) - 1 else .5))
    for i in range(n):
        for s in (-1, 1):
            for j in range(len(Z) - 1): q = [p(i, j, s), p(i + 1, j, s), p(i + 1, j + 1, s), p(i, j + 1, s)]; M.face(q if s < 0 else q[::-1], G_[(i * 2 + j + (s > 0)) % 4])
        t = len(Z) - 1; M.face([p(i, t, -1), p(i + 1, t, -1), p(i + 1, t, 1), p(i, t, 1)], G_[(i + 1) % 4])
    for e in (0, n):
        for j in range(len(Z) - 1): q = [p(e, j, 1), p(e, j, -1), p(e, j + 1, -1), p(e, j + 1, 1)]; M.face(q if e == 0 else q[::-1], G_[j % 4])
    if lod < 2: [cyl(M, x + R.uniform(-.3, .3), 0, -.6, 1.5, .2, '#5a4a3a', 5, .16) for x in range(-17, 18, (2, 4)[lod])]
    return M


def hedge(lod):
    """An Arrowtown front boundary, 16 m along x: a clipped laurel hedge, a white gate and pickets, roses and a low schist kerb."""
    M = K.Mesh(f'hedge-{lod}'); R = random.Random(3); C = ('#4e5b40', '#536045', '#4a573d', '#57644a')
    n = (12, 6, 2)[lod]; X = [-8 + 8.2 * i / n for i in range(n + 1)]; j = [(R.uniform(-.06, .06), R.uniform(-.05, .05)) for _ in X]; P = lambda i, y, z: (X[i], y + (j[i][0] if y else 0), z + (j[i][1] if z > 1 else 0))
    for i in range(n):
        for y0, z0, y1, z1 in ((-.5, -.3, -.55, .8), (-.55, .8, -.42, 1.5), (.42, 1.5, .55, .8), (.55, .8, .5, -.3), (-.42, 1.5, .42, 1.5)): q = [P(i, y0, z0), P(i + 1, y0, z0), P(i + 1, y1, z1), P(i, y1, z1)]; M.face(q, C[(i * 3 + int(z0 * 4)) % 4])
    for e in (0, n): q = [P(e, .5, -.3), P(e, -.5, -.3), P(e, -.55, .8), P(e, -.42, 1.5), P(e, .42, 1.5), P(e, .55, .8)]; M.face(q if e == 0 else q[::-1], C[1])
    if lod < 2:   # shoots standing out of the last clip: a hedge, not a box
        for k in range((90, 36)[lod]):
            x, f_ = R.uniform(-7.9, .1), R.random(); w = (.16, .26)[lod]; c = ('#5f6d4a', '#697650', '#55633f')[k % 3]
            q = [(x - w, .5, .2 + 1.2 * f_), (x + w, .5, .15 + 1.2 * f_), (x + R.uniform(-.1, .1), .72, .42 + 1.2 * f_)] if k % 3 else [(x - w, R.uniform(-.35, .35), 1.44), (x + w, R.uniform(-.35, .35), 1.44), (x, 0, 1.6 + .22 * f_)]
            M.face(q, c); M.face(q[::-1], c)
    for x in (.45, 1.85): bx(M, x - .16, x + .16, -.16, .16, -.4, 1.5, SCHIST[1]); bx(M, x - .22, x + .22, -.22, .22, 1.5, 1.6, SCHIST[3])
    step = (.19, .38, 1)[lod]; x = .66
    while x < 8:
        if not 1.6 < x < 2.1: bx(M, x, x + (.1, .2, .9)[lod], -.02, .02, .05, 1.0 if x > 2 else 1.1, WHT)
        x += step
    for a, b in ((.6, 1.7), (2.0, 8)): [bx(M, a, b, .02, .06, z, z + .08, WHT_D) for z in (.3, .75)]
    if lod < 2:
        for k in range((7, 4)[lod]): x = 2.7 + k * (.78, 1.4)[lod]; dome(M, x, -.75, -.1, [(.3, 0), (.42, .45), (.28, .85), (0, 1.0)], ('#55703c', '#637c42', '#4b6636')[k % 3], 6); [dome(M, x + math.cos(t * 2.1) * .36, -.75 + math.sin(t * 2.1) * .36, .5 + .14 * t, [(.07, 0), (.09, .06), (0, .12)], (RED, '#f0c8d0', '#f4ead8')[k % 3], 5) for t in range((4, 2)[lod])]
        bx(M, 2.25, 2.6, -.1, .3, .95, 1.2, GRN); bx(M, 2.38, 2.48, .05, .15, 0, .95, TIM)
    return M


def golfgreen(lod):
    """A golf green and the last of its fairway, 52 m along x: mown stripes, a collar, two pale bunkers with rolled lips, the flag. Its edge dives under the ground."""
    M = K.Mesh(f'golfgreen-{lod}'); R = random.Random(8); n = (30, 18, 10)[lod]
    def patch(cx, cy, rx, ry, top, cols, rings, skirt, wob, stripe=False):
        w = [1 + wob * math.sin(i * math.tau / n * 2 + cx) + wob * .6 * math.sin(i * math.tau / n * 3 + 1) for i in range(n)]; pt = lambda i, r, z: (cx + math.cos(math.tau * i / n) * rx * r * w[i % n], cy + math.sin(math.tau * i / n) * ry * r * w[i % n], z)
        RR = [(1, skirt), (.97, top * .25)] + [(1 - (k + 1) / rings, top * (.25 + .75 * (k + 1) / rings)) for k in range(rings)]
        for k in range(len(RR) - 1):
            (r0, z0), (r1, z1) = RR[k], RR[k + 1]
            for i in range(n):
                a, b, c, d = pt(i, r0, z0), pt(i + 1, r0, z0), pt(i + 1, r1, z1), pt(i, r1, z1); col = cols[int((a[0] + d[0] + 200) / 5.2) % 2] if stripe and k else cols[(i * 7 + k * 3) % len(cols)] if not stripe else '#6f774a'
                M.face([a, b, c] if r1 == 0 else [a, b, c, d], col)
    patch(-9, 1, 17, 7.5, .22, ('#6e7a4a', '#788452'), 3, -1.3, .07, True); patch(14, 0, 12.5, 9.5, .42, ('#7d8250', '#838856', '#777d4c'), 2, -1.3, .06); patch(14.5, -.4, 8.6, 6.4, .58, ('#7f9058', '#87985f'), 3, .25, .07, True)
    for x, y, rx, ry in ((3.6, 5.6, 3.6, 2.0), (21.5, 6.2, 2.8, 1.9)): patch(x, y, rx * 1.18, ry * 1.2, .62, ('#737b4a', '#7a8250'), 1, -.8, .1); patch(x, y + .15, rx, ry, .68, ('#cfc7ae', '#c7bfa6', '#d6cfb8'), 2, .5, .1)
    cyl(M, 15, -1, .5, 2.5, .03, WHT, 5); q = [(15, -1, 2.5), (15, -1, 1.95), (15.95, -1.12, 2.22)]; M.face(q, '#e2482e'); M.face(q[::-1], '#e2482e')
    if lod < 2: [dome(M, 25 + R.uniform(-1, 1), y, -.3, [(.5, 0), (.6, .5), (0, 1.0)], '#b89a4e', 5) for y in (-3, 0, 3)]
    return M


def vineyard(lod, leaf=None):
    """Pinot vines in April, 26 m along x: three leafy rows on posts and wires, gold going russet and wine red, bare earth and grass lanes."""
    M = K.Mesh(f'vineyard-{lod}'); R = random.Random(22); C = ('#d3a136', '#c4862c', '#b0602a', '#8f3a2c', '#a99a3c', '#dcb450')
    C = leaf or ('#97854c', '#8c7544', '#a08e56', '#85683f', '#7a6c40', '#80533c')
    for r in range(3):
        y = -2.7 + r * 2.7; n = (44, 18, 6)[lod]; [bx(M, x - .05, x + .05, y - .05, y + .05, -1.3, 1.85, '#9a8a70') for x in ((-13, -6.5, 0, 6.5, 13) if lod < 2 else (-13, 13))]
        if lod < 2: [bar(M, (-13, y, z), (13, y, z), .012, '#9aa09c', 3) for z in (.8, 1.75)]
        if lod == 2:
            for k in range(n): x = -13 + 26 * (k + .5) / n; w = 13 / n * 1.05; bx(M, x - w, x + w, y - .28, y + .28, .65, 1.65 + R.uniform(-.12, .18), C[(k + r) % 5])
            continue
        e = [[(-13 + 26 * k / n + R.uniform(-.18, .18) * (0 < k < n), s_ * o * R.uniform(.6, 1.35), z + R.uniform(-g, g)) for o, z, g in ((.1, .7, .16), (.36, 1.02, .1), (.3, 1.45, .1), (.08, 1.85, .2))] for s_ in (-1, 1) for k in range(n + 1)]   # one leafy strip a row: tattered below and above
        for side in (0, 1):
            E_ = e[side * (n + 1):(side + 1) * (n + 1)]
            for k in range(n):
                for j in range(3):
                    q = [(p[0], p[1] + y, p[2]) for p in (E_[k][j], E_[k + 1][j], E_[k + 1][j + 1], E_[k][j + 1])]; u = C[min(5, int(abs(R.gauss(1.2 + r * .5, 1.3))))]; v_ = C[min(5, int(abs(R.gauss(1.2 + r * .5, 1.3))))]; T1, T2 = (q[0], q[1], q[2]), (q[0], q[2], q[3])
                    if j == 2 and R.random() < .3: M.face(T1 if side == 0 else T1[::-1], u); continue   # (gaps in the top)
                    M.face(T1 if side == 0 else T1[::-1], u); M.face(T2 if side == 0 else T2[::-1], v_ if R.random() < .45 else u)
        if lod == 0:
            for k in range(1, n, 2): x = -13 + 26 * k / n; bar(M, (x, y, -1), (x + .05, y, .9), .035, TIM_D, 4); a = R.uniform(0, 6); M.face([(x + .1, y - .1, 1.75), (x + .32, y + .05, 2.0), (x + .2, y + .1, 2.25)], C[k % 5]); M.face([(x + .2, y + .1, 2.25), (x + .32, y + .05, 2.0), (x + .1, y - .1, 1.75)], C[k % 5])
    return M


def woolshedb(lod):
    """The Crown Terrace's old woolshed: weathered grey iron going to rust, a lean-to, sheep penned in the rails before it, a loading ramp."""
    M = K.Mesh(f'woolshedb-{lod}'); R = random.Random(6); W = ('#8d9488', '#989d92', '#838a80', '#a08a72'); U = ('#8f8f88', '#9a978c', '#a5745a', '#85877f')
    n = (18, 9, 1)[lod]
    for i in range(n):
        a, b = -9 + 18 * i / n, -9 + 18 * (i + 1) / n; c = W[R.randrange(4) if R.random() < .5 else i % 3]; M.face([(a, 5, -1), (b, 5, -1), (b, 5, 3.8), (a, 5, 3.8)][::-1], c); M.face([(a, -6, -1), (b, -6, -1), (b, -6, 3.8), (a, -6, 3.8)], c)
        u = U[R.randrange(4) if R.random() < .45 else i % 2]
        for s, y in ((1, 5.5), (-1, -6.5)): q = [(a - .02, y, 3.55), (b + .02, y, 3.55), (b + .02, -.5, 6.9), (a - .02, -.5, 6.9)]; M.face(q[::-s], u); M.face(q[::s], '#6b6a62')
    for x in (-9, 9): q = [(x, -6, -1), (x, 5, -1), (x, 5, 3.8), (x, -.5, 6.8), (x, -6, 3.8)]; M.face(q if x > 0 else q[::-1], W[1])
    bx(M, 9, 14.5, -5, 2, -1, 2.6, '#7f7666'); q = [(9, -5.3, 3.6), (14.9, -5.3, 2.6), (14.9, 2.3, 2.6), (9, 2.3, 3.6)]; M.face(q, U[2]); M.face(q[::-1], '#6b6a62')
    bx(M, -2.2, 2.2, 5, 5.07, 0, 3.0, '#4a4238'); bx(M, -2.2, .1, 5.06, 5.16, .1, 2.9, TIM); [win(M, x, 5, 1.5, 1.2, .9, False) for x in (-6, 6)]; [bx(M, 2.6, 4.8, 5.1, 7.6, z, z + .12, TIM_L) for z in ((.2, .55, .9) if lod < 2 else (.9,))]
    F = ((-10, 14, 13, 13), (-10, -10, 6, 13), (14, 14, 3, 13), (2, 2, 7.6, 13), (-10, 2, 9, 9))
    for x0, x1, y0, y1 in F:
        [bar(M, (x0, y0, z), (x1, y1, z), .055, '#a08f78', 4) for z in ((.35, .7, 1.1), (.5, 1.1), (.9,))[lod]]; m = max(2, int(math.hypot(x1 - x0, y1 - y0) / 2.4)); [bx(M, x0 + (x1 - x0) * i / m - .07, x0 + (x1 - x0) * i / m + .07, y0 + (y1 - y0) * i / m - .07, y0 + (y1 - y0) * i / m + .07, -.7, 1.3, TIM) for i in range(m + 1)]
    h = ES.herd('h', lod, (16, 12, 7)[lod], .8, ('#ece6d6', '#e2dac6', '#f3eee0'), 5, 12, '#4a4038', False, 0)
    for f_, col in zip(h.f, h.c): M.face([(h.v[i][0] * .95 - 4, h.v[i][1] * .42 + 11, h.v[i][2]) for i in f_], col)
    return M


def pub(lod):
    """Arrowtown's old hotel: two storeys of cream boards, a balcony on posts over the walk, green trim, lit windows, schist chimneys."""
    M = K.Mesh(f'pub-{lod}'); W, T = '#e6dcc0', '#3f5f4c'; bx(M, -7, 7, -8, 2, -.9, 6.8, W); hip(M, -7, 7, -8, 2, 6.8, 2.2, .45, RED_D) if True else None
    if lod < 2: [bx(M, -7.02, 7.02, 2, 2.03, .4 + .34 * k, .43 + .34 * k, '#cfc4a6') for k in range(19)]
    bx(M, -7, 7, 2, 5, -.9, .1, '#9a8a74'); bx(M, -7.1, 7.1, 2, 5.1, 3.35, 3.55, WHT); [bx(M, -7, 7, 4.92, 5.0, z, z + .07, WHT) for z in (3.75, 4.5)]; [bx(M, x - .025, x + .025, 4.93, 4.98, 3.8, 4.5, WHT) for x in [-7 + .35 * k for k in range(41)]] if lod == 0 else None
    posts(M, (-6.9, -3.5, 0, 3.5, 6.9), 4.95, 6.2, .08, T); q = [(-7.2, 1.9, 6.75), (7.2, 1.9, 6.75), (7.2, 5.3, 6.1), (-7.2, 5.3, 6.1)]; M.face(q[::-1], IRN); M.face(q, WHT_D); bx(M, -3.4, 3.4, 5.0, 5.1, 2.75, 3.35, T); bx(M, -2.7, 2.7, 5.1, 5.12, 2.95, 3.13, '#e8d49a')
    [win(M, x, 2, .9, 1.5, 1.7, True, frame=T) for x in (-5, -2.5, 2.5, 5)]; [win(M, x, 2, 4.3, 1.1, 1.6, True, frame=T) for x in (-5.2, -2.6, 2.6, 5.2)]; door(M, 0, 2, 1.3, 2.4, T); [bx(M, x - .45, x + .45, -4, -3, 6.5, 10, SCH) for x in (-5.5, 5.5)]
    if lod < 2: [(cyl(M, x, 4.2, .1, .8, .05, TIM_D, 5), cyl(M, x, 4.2, .8, .86, .45, TIM_L, 8)) for x in (-5.2, -3, 3, 5.2)]; [dome(M, x, 4.98, 3.75, [(.2, 0), (.28, .2), (0, .42)], ('#c8402e', '#d86a8a')[int(x) % 2], 6) for x in (-5.2, -1.8, 1.8, 5.2)]
    return M


def saddle(lod):
    """The Crown Saddle's lookout, 18 m along x: a curved schist wall over worn gravel, the summit stone with its plate, the board with the height, a bearing table, two benches."""
    M = K.Mesh(f'saddle-{lod}'); R = random.Random(14); n = (22, 12, 7)[lod]; A = [math.pi * (1.04 + .92 * i / n) for i in range(n + 1)]; C = ('#a89c86', '#b1a590', '#9f937e'); e = lambda a, r, z: (math.cos(a) * 9 * r, math.sin(a) * 7 * r + 3.5, z)
    for i in range(n):
        M.face([(0, 3.4, .08), e(A[i], .98, .08), e(A[i + 1], .98, .08)], C[i % 3])
        for k in range((4, 3, 1)[lod]): h = .95 / (4, 3, 1)[lod]; o = 0; c = R.choice(SCHIST); q = [e(A[i], 1.03 + o, .05 + k * h), e(A[i + 1], 1.03 + o, .05 + k * h), e(A[i + 1], 1.03 + o, .05 + k * h + h), e(A[i], 1.03 + o, .05 + k * h + h)]; M.face(q, c); q = [e(A[i], .97 + o, .05 + k * h), e(A[i + 1], .97 + o, .05 + k * h), e(A[i + 1], .97 + o, .05 + k * h + h), e(A[i], .97 + o, .05 + k * h + h)]; M.face(q[::-1], R.choice(SCHIST))
        M.face([e(A[i], 1.06, 1.0), e(A[i + 1], 1.06, 1.0), e(A[i + 1], .94, 1.04), e(A[i], .94, 1.04)], SCHIST[(i * 2 + 1) % 6]); M.face([e(A[i], 1.05, -2.6), e(A[i + 1], 1.05, -2.6), e(A[i + 1], 1.03, .1), e(A[i], 1.03, .1)], SCHIST[2])
    q = [e(A[0], .98, .08), (0, 3.4, .08), e(A[-1], .98, .08)]
    slab(M, -4.6, 1.2, -.3, 2.1, .9, 2.7, .1, .06, SCHIST[0], SCHIST[3], .16); bx(M, -5.1, -4.2, 1.64, 1.72, .9, 1.6, '#b8954a'); slab(M, -6.2, 1.5, -.2, 1.2, 1.0, .8, .5, .2, SCHIST[4], SCHIST[1])
    posts(M, (1.3, 5.3), -1.2, 3.1, .1, TIM); bx(M, 1.1, 5.5, -1.1, -.98, 1.35, 2.95, '#3d6a4e'); bx(M, 1.5, 5.1, -.98, -.96, 2.3, 2.6, WHT); bx(M, 2.2, 4.4, -.98, -.96, 1.65, 2.0, '#e8c86a'); cyl(M, -.9, -.2, 0, .95, .34, SCHIST[1], (10, 8, 5)[lod], .3); cyl(M, -.9, -.2, .95, 1.05, .62, '#b8954a', (12, 8, 5)[lod])
    [(bx(M, x - .9, x + .9, y, y + .4, .42, .5, TIM_L), bx(M, x - .7, x - .55, y + .05, y + .35, 0, .42, TIM), bx(M, x + .55, x + .7, y + .05, y + .35, 0, .42, TIM)) for x, y in ((-2.7, -1.6), (6.6, .8))]; return M


# ---------------------------------------------------------------- Queenstown
def steamer(lod):
    """The lake's steamer of 1912, 51 m: a white hull with a straight stem and a green boot, portholes, a promenade deck behind railings, lifeboats under canvas, the timber wheelhouse,
    one tall red funnel with a black top and coal smoke drifting aft. [route polish, 18 Dec: it was boxes]"""
    M = K.Mesh(f'steamer-{lod}'); L, W = 25.5, 3.75; n = (22, 12, 6)[lod]; w = lambda t: W * max(.04, min(1, (1 - t) * 3.4) ** .62 * min(1, .5 + t * 3) ** .6); sh = lambda t: 2.2 + 1.5 * max(0, t - .55) ** 1.4 * 2.2 + .5 * max(0, .25 - t)
    for i in range(n):
        a, b = i / n, (i + 1) / n; x0, x1 = -L + 2 * L * a, -L + 2 * L * b
        for s in (1, -1):
            for z0, z1, q0, q1, c in ((-1.2, .35, .78, .93, '#3a6650'), (.35, .55, .93, .94, RED), (.55, None, .94, 1, WHT), (None, 0, 1, 1.02, '#d9d4c6')):
                lo0, lo1 = (sh(a), sh(b)) if z0 is None else (z0, z0); h0, h1 = (sh(a), sh(b)) if z1 is None else (z1, z1)
                if z0 is None: h0, h1 = lo0 + .22, lo1 + .22
                p = [(x0, s * w(a) * q0, lo0), (x1, s * w(b) * q0, lo1), (x1, s * w(b) * q1, h1), (x0, s * w(a) * q1, h0)]; M.face(p[::-1] if s > 0 else p, c)
        M.face([(x0, -w(a), sh(a) - .05), (x1, -w(b), sh(b) - .05), (x1, w(b), sh(b) - .05), (x0, w(a), sh(a) - .05)], TIM_L)
    M.face([(-L, w(0), -1.2), (-L, -w(0), -1.2), (-L, -w(0), sh(0)), (-L, w(0), sh(0))], WHT)
    # the saloon, the promenade deck over it on posts, the upper house, the boat deck, the wheelhouse
    bx(M, -18, 13, -2.8, 2.8, 2, 4.5, WHT); bx(M, -20, 15.5, -3.55, 3.55, 4.5, 4.66, '#cfc8b4'); bx(M, -13.5, 7.5, -2.1, 2.1, 4.66, 6.75, WHT); bx(M, -15.5, 10.5, -3.1, 3.1, 6.75, 6.9, '#cfc8b4')
    bx(M, 5.4, 9, -1.75, 1.75, 6.9, 9.0, '#8a5a34'); bx(M, 5.1, 9.5, -2.1, 2.1, 9, 9.14, WHT); bx(M, 9, 9.04, -1.55, 1.55, 7.9, 8.75, GLASS); [bx(M, 5.8, 8.7, *sorted((s * 1.75, s * 1.79)), 7.9, 8.75, GLASS) for s in (-1, 1)]
    for z, a, b, y, h_ in ((2.95, -17, 12.4, 2.8, 1.05), (5.35, -12.8, 7, 2.1, .95)):
        st = (1.75, 2.6, 5.2)[lod]
        for j in range(int((b - a) / st)): x = a + j * st; [bx(M, x, x + st * .62, *sorted((s * y, s * (y + .05))), z, z + h_, GLASS) for s in (1, -1)]
    if lod < 2:
        for s in (-1, 1):
            for z, a, b, y in ((4.66, -20, 15.5, 3.48), (6.9, -15.5, 10.5, 3.02)):
                [bar(M, (a, s * y, z + k), (b, s * y, z + k), .03, WHT, 3) for k in (.55, 1.05)]; st = (1.5, 3.5)[lod]; [bar(M, (a + q * st, s * y, z), (a + q * st, s * y, z + (2.1 if z < 6 and q % 2 == 0 else 1.05)), .035, WHT, 3) for q in range(int((b - a) / st) + 1)]
            lod or [bar(M, (-19 + 4.8 * q, s * 3.45, 2.2), (-19 + 4.8 * q, s * 3.45, 4.5), .05, WHT, 4) for q in range(8)]
            for x in (-12, -7.4): dome(M, x, s * 2.35, 7.35, [(.02, -.35), (.75, 0), (.6, .3), (0, .42)], '#ece6d4', 8); bar(M, (x - 1.2, s * 2.35, 7.4), (x + 1.2, s * 2.35, 7.4), .42, WHT, 6); [bar(M, (x + q, s * 3, 6.9), (x + q, s * 2.7, 8.4), .05, WHT, 4) for q in (-1.3, 1.3)]
        if lod == 0: [cyl_side(M, x, s * (w((x + L) / 2 / L) * .985 + .01), 1.35, .22, s) for x in range(-20, 17, 3) for s in (-1, 1)]
    k = seg(lod, 16, 10, 7); cyl(M, -2.6, 0, 6.9, 13.4, 1.05, '#d23a2c', k, .95); cyl(M, -2.62, 0, 13.4, 14.9, 1.0, '#1f2224', k, .96); [cyl(M, -2.6 - .02 * q, 0, z, z + .14, 1.07, '#8f2219', k, 1.06) for q, z in enumerate((8.6, 11.2))]; bar(M, (-1.45, 0, 7), (-1.5, 0, 13.6), .09, '#c9a24a', 5)
    [cyl(M, x, y, 6.9, 8.0, .24, WHT, 7, .2) or dome(M, x + .1, y, 7.95, [(.2, 0), (.42, .25), (.3, .55), (0, .62)], '#d23a2c', 7) for x, y in ((1.4, 1.1), (1.4, -1.1), (-5.6, 1.2), (-5.6, -1.2))]
    for x, h, y in ((15, 17, 0), (-17, 15, 0)):
        cyl(M, x, 0, 2, h, .15, '#b08d64', 6, .07); [bar(M, (x, 0, h - .5), (x + d, q * 3.3, 4.7), .025, CHA, 3) for d in (-1.6, 1.6) for q in (-1, 1)] if lod < 2 else None
    bar(M, (15, 0, 16.6), (-17, 0, 14.6), .02, CHA, 3); bar(M, (15, 0, 16.6), (24.6, 0, 4.6), .02, CHA, 3)
    for q in ([(-26.2, 0, 5.8), (-28.4, .2, 5.7), (-28.3, .1, 4.5), (-26, 0, 4.6)],): M.face(q, '#26387a'); M.face(q[::-1], '#26387a')
    bar(M, (-25.3, 0, 2.4), (-26.2, 0, 6), .05, WHT, 4)
    return M


def pane(lod):
    """win() near; from the middle distance on a frame and a pane, one face each."""
    if lod == 0: return win
    def f(M, x, Y, z, w, h, lit=True, s=1, frame=WHT, d=.06):
        for e, y, c in ((.1, Y + s * .05, frame), (0, Y + s * .09, ('#4d6675', '#5c7786', '#425a68')[int(abs(x * 3 + z)) % 3])): q = [(x - w / 2 - e, y, z - e), (x + w / 2 + e, y, z - e), (x + w / 2 + e, y, z + h + e), (x - w / 2 - e, y, z + h + e)]; M.face(q[::-1] if s > 0 else q, c)
    return f


def cyl_side(M, x, y, z, r, s): q = [(x + math.cos(a) * r, y, z + math.sin(a) * r) for a in [math.tau * k / 7 for k in range(7)]]; M.face(q if s < 0 else q[::-1], '#33444e')


def jet(lod):
    """A red jet boat, its riders leaning in."""
    M = K.Mesh(f'jet-{lod}'); ES.hull(M, 0, 0, -.1, 6.4, 2.5, .95, '#d8261e', '#26292b', n=seg(lod, 9, 7, 5)); bx(M, -1, 1, .7, .78, .8, 1.3, GLASS); bx(M, -1.26, 1.26, -1.6, -1.5, .4, 1.4, '#f0c232')
    for k, (x, y) in enumerate([(a, b) for b in (.1, -.9, -1.8) for a in (-.7, 0, .7)][:9 if lod < 2 else 4]): cyl(M, x, y, .45, 1.1, .2, ('#26292b', '#d8261e', '#2f6fa8')[k % 3], 6, .16); cyl(M, x, y, 1.1, 1.36, .11, '#d9a883', 6)
    return M


def wharf(lod):
    """A timber jetty, 30 m out from its foot along +y, a head across its end; a red launch and a dinghy made fast, piles with rope, lamps, a steps down to the water."""
    M = K.Mesh(f'wharf-{lod}'); R = random.Random(11); P = ('#a58c6c', '#98805f', '#b0987a', '#8d7759')
    k = (30, 10, 3)[lod]
    for i in range(k): y0, y1 = 30 * i / k, 30 * (i + 1) / k; bx(M, -1.7, 1.7, y0 + .03, y1 - .02, .62, .76, P[R.randrange(4)])
    for i in range(max(2, k // 4)): x0, x1 = -6 + 12 * i / max(2, k // 4), -6 + 12 * (i + 1) / max(2, k // 4); bx(M, x0 + .02, x1 - .02, 30, 33.4, .62, .76, P[(i * 3) % 4])
    for x, y in [(s * 1.8, y) for s in (-1, 1) for y in range(2, 30, (4, 6, 14)[lod])] + [(x, y) for x in (-6, -2, 2, 6) for y in (30.2, 33.3)]: cyl(M, x, y, -4, R.uniform(1.2, 1.9), .17, R.choice(('#6a5a46', '#5f5140', '#75644e')), seg(lod, 7, 5, 4), .15)
    if lod < 2: [bar(M, (1.75, y, 1.5), (1.75, y + 4, 1.45), .035, '#c9b48a', 3) for y in range(2, 28, 4)]; [bx(M, x, x + .3, 30.4, 30.7, .76, 1.3, '#e8e4d8') for x in (-5, 4.6)]
    [(bar(M, (-1.5, y, .7), (-1.5, y, 3.2), .05, CHA, 5), bx(M, -1.65, -1.35, y - .15, y + .15, 3.2, 3.5, '#f2ead0')) for y in (8, 20)]
    launch(M, 4.1, 17, 0, '#b23a2e', lod); ES.hull(M, -3.2, 12, -.1, 4.2, 1.6, .7, '#f0ece0', '#a58c6c', n=seg(lod, 9, 7, 5)); ES.hull(M, -3.4, 22, -.1, 4.6, 1.7, .75, '#3f6f8f', '#a58c6c', n=seg(lod, 9, 7, 5)); return M


def launch(M, x, y, z, col, lod, up=WHT):
    """A lake launch, 8.5 m along y: a hull, a cabin with windows all round, a canopy over its stern."""
    ES.hull(M, x, y, z - .15, 8.5, 2.7, 1.25, col, '#b59a74', n=seg(lod, 11, 8, 5)); bx(M, x - .95, x + .95, y - .6, y + 2.2, z + .7, z + 2.35, up); bx(M, x - 1.1, x + 1.1, y - .8, y + 2.4, z + 2.35, z + 2.45, WHT_D)
    for s in (-1, 1): bx(M, *sorted((x + s * .95, x + s * .98)), y - .3, y + 1.9, z + 1.45, z + 2.1, GLASS)
    bx(M, x - .75, x + .75, y + 2.2, y + 2.23, z + 1.45, z + 2.1, GLASS); bx(M, x - 1.05, x + 1.05, y - 3, y - .8, z + 2.28, z + 2.34, '#33566e' if col != '#33566e' else RED)
    if lod < 2: [bar(M, (x + s * 1, y - 2.9, z + .9), (x + s * 1, y - 2.9, z + 2.3), .03, WHT, 4) for s in (-1, 1)]; bar(M, (x, y + 1, z + 2.4), (x, y + 1, z + 4.2), .03, WHT, 4)


def sloop(M, x, y, z, h, col, lod, sail=None, lean=0):
    """A yacht along y: hull, coachroof, mast and stays; `sail`: under sail, heeled by `lean`, else furled on its boom."""
    ES.hull(M, x, y, z - .2, 8.2, 2.5, 1.25, col, WHT, n=seg(lod, 11, 8, 5)); bx(M, x - .7, x + .7, y - .8, y + 1.8, z + .9, z + 1.5, WHT); top = (x + math.sin(lean) * h, y + .7, z + h); ft = (x, y + .7, z + .9); bar(M, ft, top, .06, '#d8d4c8', 5)
    if sail:
        for q, c in (([(x + lean * 1.2, y + .6, z + 1.8), (x + lean * 4, y - 3.6, z + 1.9), (top[0], y + .55, z + h - .3)], sail[0]), ([(x, y + 4.0, z + 1.1), (x + lean * 3.2, y + .9, z + 1.7), (x + (top[0] - x) * .86, y + .9, z + h * .86)], sail[1])): M.face(q, c); M.face(q[::-1], c)
        if lod < 2: a, b = (x + lean * 2.2, y - 1.5, z + h * .45), (x + lean * 2.6, y + .6, z + h * .45); bar(M, a, b, .025, '#c9c4b6', 3)
    else: bar(M, (x, y + .6, z + 1.9), (x, y - 2.9, z + 1.85), .16, '#33566e', 5)
    if lod < 2: [bar(M, top, e, .018, CHA, 3) for e in ((x, y + 4.0, z + 1.1), (x, y - 4.0, z + 1.1), (x - 1.15, y + .4, z + 1), (x + 1.15, y + .4, z + 1))]


def marinaboat(lod):
    """The Frankton Arm's marina, 58 m along x: a floating walkway with finger berths, launches and yachts in them, masts in a row."""
    M = K.Mesh(f'marinaboat-{lod}'); R = random.Random(19); C = ('#b0a690', '#a69c86', '#b9b09c')
    k = (29, 10, 3)[lod]; [bx(M, -29 + 58 * i / k + .03, -29 + 58 * (i + 1) / k, -1.2, 1.2, .25, .55, C[R.randrange(3)]) for i in range(k)]
    for i, x in enumerate(range(-26, 29, 6)):
        for s in (1, -1):
            bx(M, x - 3.3, x - 2.7, *sorted((s * 1.2, s * 10)), .28, .52, C[(i + s) % 3]); cyl(M, x - 3, s * 10, -3, 2.4, .16, '#75644e', seg(lod, 6, 5, 4))
            if (i * 7 + s * 2) % 9 == 4 or (lod == 2 and i % 3 == 1): continue
            if (i + (s > 0)) % 2: sloop(M, x, s * 6, 0, R.uniform(9.5, 12.5), ('#f2efe6', '#2f4f74', '#f2efe6', '#7f2a22')[i % 4], min(2, lod + 1))
            else: launch(M, x, s * 6, 0, ('#f2efe6', '#33566e', '#e2ddd0')[i % 3], min(2, lod + 1))
    return M


def yachts(lod):
    """Three yachts out on the lake with the afternoon wind in them, 70 m across."""
    M = K.Mesh(f'yachts-{lod}'); sloop(M, -30, 4, 0, 11.5, WHT, lod, ('#f8f5ec', '#f2eee2'), .2); sloop(M, 0, -9, 0, 12.5, '#2f4f74', lod, ('#f8f5ec', '#e0533a'), .17); sloop(M, 33, 8, 0, 10.5, '#7f2a22', lod, ('#f5f1e4', '#3f8a72'), .22); return M


def boathouse(lod):
    """A shed on piles at the water's edge, 22 m: tarred boards and a rust-red iron roof, double doors open on a ramp, a deck with a table, three dinghies drawn up on the shingle, oars against the wall. +y is the road's side."""
    M = K.Mesh(f'boathouse-{lod}'); R = random.Random(14); D, D2 = '#6d7f78', '#5d6f69'
    n = (13, 7, 1)[lod]
    for i in range(n):   # boards, weathered each its own way
        x0, x1 = -4 + 8 * i / n, -4 + 8 * (i + 1) / n; c = (D, D2, '#788a82')[R.randrange(3)]
        for y, f in ((4.5, 1), (-4.5, -1)): q = [(x0, y, -2), (x1, y, -2), (x1, y, 3), (x0, y, 3)]; M.face(q[::-f], c)
    for x, f in ((-4, 1), (4, -1)): q = [(x, -4.5, -2), (x, 4.5, -2), (x, 4.5, 3), (x, 0, 5.4), (x, -4.5, 3)]; M.face(q[::-f] if f > 0 else q, D2)
    for s in (1, -1): q = [(-4.6, s * 5.1, 2.72), (4.6, s * 5.1, 2.72), (4.6, 0, 5.6), (-4.6, 0, 5.6)]; M.face(q[::-s] if s > 0 else q, '#94463a'); M.face(q if s > 0 else q[::-1], '#5f4832')
    if lod < 2: [bar(M, (-4.6 + 9.2 * k / 9, s * 5.1, 2.76), (-4.6 + 9.2 * k / 9, 0, 5.64), .035, '#7f3a30', 3) for k in range(10) for s in (-1, 1)]
    bx(M, -1.6, 1.6, 4.5, 4.56, 0, 2.6, '#26302f'); [bx(M, *q, 4.56, 4.68, 0, 2.6, RED) for q in ((-3.1, -1.6), (1.6, 3.1))]; win(M, 0, 4.5, 3.4, .9, .8, False); win(M, -2.6, -4.5, 1, 1.4, 1.1, False, s=-1); win(M, 2.2, -4.5, 1, 1.4, 1.1, False, s=-1)
    bx(M, -5.2, 7.5, -9, -4.5, -.1, .06, '#a58c6c'); [cyl(M, x, y, -3, .1, .15, '#6a5a46', 5) for x in (-5, -1, 3, 7.2) for y in (-8.8, -5)]
    for x, y, a, c in ((6.2, 2.4, 0, '#3f6f8f'), (8.6, 1.4, 0, '#b23a2e'), (11, 3.0, 0, '#e8e0c8')): ES.hull(M, x, y, .05, 4.4, 1.6, .7, c, '#a58c6c', n=seg(lod, 9, 7, 5))
    if lod < 2: [bar(M, (4.1 + .02 * k, 2.6 - k * .35, 0), (4.05, 2.4 - k * .35, 2.7), .035, TIM_L, 4) for k in range(4)]; rocks(M, (16, 8)[lod], 9, .12, .35, ('#9a9d9c', '#858988', '#b5b0a2'), 5, 1)
    return M


def winery(lod):
    """The lake's winery, 34 m along x: two long schist halls with low iron roofs at an angle round a court, big glass doors, a pergola with vines over its tables, barrels, a schist gate wall, olive jars."""
    M = K.Mesh(f'winery-{lod}'); win = pane(lod); R = random.Random(33)
    def stone(x0, x1, y0, y1, z0, z1):
        bx(M, x0, x1, y0, y1, z0, z1, SCHIST[1])
        if lod == 2: return
        for s, y in ((1, y1), (-1, y0)):
            z = max(z0, -.1)
            while z < z1 - .2:
                h = R.uniform(.34, .62) * (1, 1.7)[lod]; x = x0 + R.uniform(0, .6)
                while x < x1 - .3: w_ = min(x1 - x, R.uniform(1, 2.6) * (1, 1.8)[lod]); bx(M, x, x + w_ - .05, *sorted((y, y + s * R.uniform(.02, .07))), z, min(z1, z + h - .04), R.choice(SCHIST)) if s > 0 and R.random() < .85 else None; x += w_
                z += h
    stone(-17, 3, -8, 1, -2.5, 3.6); gable(M, -17, 3, -8, 1, 3.6, 2.7, .9, '#5d686a', SCH, 'x'); stone(4.5, 14, -11, 5.5, -2.5, 3.9); gable(M, 4.5, 14, -11, 5.5, 3.9, 3.3, .9, '#5d686a', SCH, 'y')
    for x in (-14.6, -10.6, -6.6, -2.6): win(M, x, 1.08, .15, 3, 2.7, True, frame=CHA)
    win(M, 9.25, 5.58, .15, 4.6, 3, True, frame=CHA); win(M, 9.25, 5.5, 4.3, 2.6, 1.5, True, frame=CHA); bx(M, -11.9, -10.6, -5.4, -4.2, 4, 8, SCHIST[0]); bx(M, -17.5, 3.5, 1, 7.4, -1.2, .06, '#b3a78e')
    if lod < 2:
        for i in range(8): [bx(M, -17.2 + 2.6 * i, -14.8 + 2.6 * i, 1.2 + 2.06 * j, 3.14 + 2.06 * j, .06, .09, ('#b8ad95', '#a99d85', '#afa38a', '#beb39c')[R.randrange(4)]) for j in range(3)]
    [bar(M, (x, 6.9, 0), (x, 6.9, 2.9), .11, TIM, 5) for x in (-16.8, -10.4, -4, 2.4)]; bar(M, (-17.2, 6.9, 2.95), (2.9, 6.9, 2.95), .1, TIM, 4); k = (14, 7, 3)[lod]
    for i in range(k): x = -16.8 + 19.4 * i / (k - 1); bar(M, (x, 1.2, 3.1), (x, 7.5, 3.0), .06, TIM_L, 4); R.random() < .8 and dome(M, x + R.uniform(-.4, .4), R.uniform(2.4, 6.6), 2.9, [(.5, 0), (.85, .25), (.4, .6), (0, .7)], R.choice(('#5f8040', '#6d8c48', '#557539')), 6)
    if lod < 2: [seat(M, x, 4.3, lod, c) for x, c in ((-14.4, WHT), (-9.8, '#e8d8a8'), (-5.2, WHT), (-.6, '#e8d8a8'))]
    for i in range((6, 4, 2)[lod]): x = 5.6 + (i % 3) * 1.0; z = (i // 3) * .9; log(M, x, 5.9, 7.1, .45 + z, .44, '#8a6a4a', seg(lod, 10, 7, 5), '#b08d64')
    stone(-21, -18.4, 6.6, 7.4, -1, 1.5); stone(4.2, 15, 9.4, 10.1, -1.2, 1.1); bx(M, 4.1, 15.1, 9.3, 10.2, 1.1, 1.25, SCHIST[3]); return M


def oldbridge(lod):
    """The old Lower Shotover bridge, 108 m along x: tall grey concrete piers, timber trusses between them, a plank deck with white rails; walkers on it. z = 0 is its deck."""
    M = K.Mesh(f'oldbridge-{lod}'); R = random.Random(7); S = 18; T, T2 = '#8f8270', '#7d715f'; CN = ('#a9a79d', '#9e9c92', '#b2b0a6')
    for k in range(7):
        x = -54 + S * k
        for j in range((4, 2, 1)[lod]): m = (4, 2, 1)[lod]; z0, z1 = -13 + 12.4 * j / m, -13 + 12.4 * (j + 1) / m; f = 1.35 - .5 * (j + .5) / m; bx(M, x - f * .75, x + f * .75, -2.6 * f * .9, 2.6 * f * .9, z0, z1, CN[(k + j) % 3])
        bx(M, x - 1.2, x + 1.2, -2.8, 2.8, -.65, -.3, CN[2])
    n = (54, 18, 6)[lod]; [bx(M, -54 + 108 * i / n + .04, -54 + 108 * (i + 1) / n, -1.9, 1.9, -.28, 0, ('#a39582', '#968875', '#aea08c')[R.randrange(3)]) for i in range(n)]
    for s in (-1, 1):
        for k in range(6):
            x0 = -54 + S * k + .6; x1 = x0 + S - 1.2; bar(M, (x0, s * 2.1, -.15), (x1, s * 2.1, -.15), .17, T, 4); bar(M, (x0 + 3, s * 2.1, 3.1), (x1 - 3, s * 2.1, 3.1), .17, T, 4); bar(M, (x0, s * 2.1, -.1), (x0 + 3, s * 2.1, 3.1), .16, T2, 4); bar(M, (x1, s * 2.1, -.1), (x1 - 3, s * 2.1, 3.1), .16, T2, 4)
            for j in range(4 if lod < 2 else 0):
                a, b = x0 + 3 + 2.7 * j, x0 + 3 + 2.7 * (j + 1); bar(M, (a, s * 2.1, -.1), (a, s * 2.1, 3.1), .08, T2, 4) if lod < 2 else None; bar(M, (a, s * 2.1, (3.1, -.1)[j % 2]), (b, s * 2.1, (-.1, 3.1)[j % 2]), .1, T, 4)
        bar(M, (-54, s * 1.9, 1.15), (54, s * 1.9, 1.15), .05, WHT, 4); lod < 2 and bar(M, (-54, s * 1.9, .62), (54, s * 1.9, .62), .04, WHT, 3)
    if lod < 2: [(cyl(M, x, y, .02, .85, .17, a, 6, .14), cyl(M, x, y, .85, 1.5, .23, b, 6, .17), dome(M, x, y, 1.5, [(.05, 0), (.13, .12), (.1, .26), (0, .3)], '#d9a883', 6)) for x, y, a, b in ((-22, .6, '#33475a', RED), (-21.2, -.3, '#3c4144', '#e8d8a8'), (9, .9, '#6a5a46', JADE), (31, -.6, '#33475a', '#e2a032'))]
    return M


def stpeters(lod):
    """The stone church by the bay: rough schist with pale sills, a steep slate roof, a gabled porch, buttresses, lancets, a bellcote with its bell, a low wall and roses. The porch is +y's side; the nave runs along x."""
    M = K.Mesh(f'stpeters-{lod}'); R = random.Random(40); SL, PL = '#4a5257', '#cfc6b0'
    def blocks(x0, x1, y, s, z0, z1):
        if lod == 2: return
        z = z0
        while z < z1 - .25:
            h = R.uniform(.36, .6) * (1, 1.7)[lod]; x = x0 + R.uniform(0, .5)
            while x < x1 - .25: w_ = min(x1 - x, R.uniform(.8, 1.8) * (1, 1.8)[lod]); R.random() < .7 and bx(M, x, x + w_ - .04, *sorted((y, y + s * R.uniform(.02, .06))), z, min(z1, z + h - .04), R.choice(SCHIST)); x += w_
            z += h
    bx(M, -11, 9, -4.2, 4.2, -1.2, 4.6, SCHIST[1]); gable(M, -11, 9, -4.2, 4.2, 4.6, 5.6, .45, SL, SCHIST[0], 'x'); blocks(-10.9, 8.9, 4.2, 1, -.1, 4.5); bx(M, 9, 13.5, -3, 3, -1.2, 3.9, SCHIST[2]); gable(M, 9, 13.6, -3, 3, 3.9, 4, .35, SL, SCHIST[0], 'x')
    bx(M, -8.6, -5, 4.2, 7.4, -1, 2.9, SCHIST[1]); gable(M, -8.6, -5, 3.6, 7.4, 2.9, 2.3, .35, SL, SCHIST[3], 'y'); bx(M, -7.5, -6.1, 7.4, 7.48, 0, 2.3, '#7a3a2c'); bx(M, -7.75, -5.85, 7.38, 7.43, 0, 2.6, PL)
    for x in (-2.6, .6, 3.8, 7.0):
        for s in (1, -1): bx(M, x - .5, x + .5, *sorted((s * 4.2, s * 4.28)), 1.2, 3.7, PL); bx(M, x - .34, x + .34, *sorted((s * 4.28, s * 4.31)), 1.35, 3.55, ('#3f5f7c', '#6a4a5a', '#4f6f5c')[int(x + 3) % 3])
    for x in (-4.2, -1, 2.2, 5.4, 8.6): [(bx(M, x - .35, x + .35, *sorted((s * 4.2, s * 5.2)), -1, 2.4, SCHIST[4]), M.face([(x - .35, s * 4.2, 3.6), (x + .35, s * 4.2, 3.6), (x + .35, s * 5.2, 2.4), (x - .35, s * 5.2, 2.4)][::-s], PL)) for s in (1, -1)]
    bx(M, -11.08, -11, -1.5, 1.5, 2.2, 6.6, PL); bx(M, -11.12, -11.08, -1.25, 1.25, 2.4, 6.4, '#3f5f7c'); [bx(M, -11.16, -11.1, y - .06, y + .06, 2.4, 6.4, PL) for y in (-.45, .45)]
    [bx(M, -10.6, -9.8, *sorted((s * .55, s * .95)), 9.6, 11.6, SCHIST[3]) for s in (-1, 1)]; gable(M, -10.8, -9.6, -1.05, 1.05, 11.6, 1.1, .15, SL, SCHIST[3], 'x'); cyl(M, -10.2, 0, 10.6, 11.2, .34, '#b8954a', 7, .2); bar(M, (-10.2, 0, 12.7), (-10.2, 0, 14.0), .05, PL, 4); bar(M, (-10.2, -.35, 13.5), (-10.2, .35, 13.5), .05, PL, 4)
    if lod < 2:
        x = -15
        while x < 14: w_ = R.uniform(.5, 1.2); R.random() < .97 and not -8.2 < x < -5.6 and bx(M, x, x + w_ - .03, 9.8, 10.3, -.5, R.uniform(.72, .9), R.choice(SCHIST)); x += w_
        [dome(M, x, 9.1 + R.uniform(-.2, .2), -.1, [(.4, 0), (.55, .5), (.3, .95), (0, 1.1)], c, 6) for x, c in ((-3.6, '#5f8040'), (-1.8, '#6d8c48'), (.5, '#557539'), (3, '#5f8040'), (5.4, '#6d8c48'))]; [dome(M, x, y, z, [(.1, 0), (.13, .08), (0, .18)], c, 5) for x, y, z, c in ((-3.4, 9.5, .6, RED), (-1.6, 9.5, .7, '#f0c8d0'), (.7, 9.55, .6, RED), (3.2, 9.5, .7, '#f4ead8'), (5.2, 9.5, .6, RED))]
    else: bx(M, -15, 14, 9.8, 10.3, -.5, .8, SCHIST[0])
    return M


# the ground under the gondola's line, every 40 m down from its top station (the survey's, m)
GONDOLA = (0, -33.5, -69.1, -104.0, -130.1, -151.9, -181.4, -207.5, -232.8, -260.4)


def gondola(lod):
    """The gondola up Bob's Peak as it is seen from the bay, a kilometre off: the cut through the dark forest (its edges ragged), the pylons, the cables and red and white cars drawn large, the glass
    hill station on its terrace over it. The line falls along +y. One level of detail: nobody comes nearer. [route polish, 18 Dec: it was a station and a hair-thin cable, hidden in the trees]"""
    M = K.Mesh(f'gondola-{lod}'); R = random.Random(4); g = lambda y: GONDOLA[min(8, int(y // 40))] + (GONDOLA[min(9, int(y // 40) + 1)] - GONDOLA[min(8, int(y // 40))]) * (y % 40) / 40; n = 18; C = ('#8fa055', '#9aa95e', '#84964e', '#a5ad66')
    E_ = [(R.uniform(13, 19), R.uniform(13, 19)) for _ in range(n + 1)]; Y = [8 + 342 * i / n for i in range(n + 1)]
    for i in range(n):
        (a, b), (c, d) = E_[i], E_[i + 1]; y0, y1 = Y[i], Y[i + 1]; z0, z1 = g(y0) + 5, g(y1) + 5
        M.face([(-a, y0, z0), (0, y0, z0 + .6), (0, y1, z1 + .6), (-c, y1, z1)], C[R.randrange(4)]); M.face([(0, y0, z0 + .6), (b, y0, z0), (d, y1, z1), (0, y1, z1 + .6)], C[R.randrange(4)])
        for s_, u, v in ((-1, a, c), (1, b, d)): q = [(s_ * u, y0, z0), (s_ * u, y0, z0 - 12), (s_ * v, y1, z1 - 12), (s_ * v, y1, z1)]; M.face(q if s_ < 0 else q[::-1], '#6f7a44')
    bx(M, -30, 30, -22, 8, -26, 8, '#a59c8a'); bx(M, -34, 34, -24, 12, 8, 9.4, '#e6e0d0'); bx(M, -26, 26, -18, 6, 9.4, 19, '#d9d2c0'); bx(M, -29, 29, -20, 10, 19, 20.6, '#4f5d60'); bx(M, -14, 14, -16, 2, 20.6, 28, '#d9d2c0'); bx(M, -17, 17, -18, 6, 28, 29.6, '#4f5d60')
    for k in range(9): bx(M, -25 + 5.6 * k, -20.6 + 5.6 * k, 6, 6.4, 10.6, 18, ('#4d6675', '#5c7786')[k % 2])
    for k in range(5): bx(M, -13 + 5.4 * k, -8.6 + 5.4 * k, 2, 2.4, 21.6, 27, ('#5c7786', '#4d6675')[k % 2])
    T_ = [(0, 13)] + [(y, g(y) + 34) for y in (90, 180, 270)] + [(350, g(350) + 16)]
    for y, z in T_[1:-1]: cyl(M, 0, y, g(y) - 4, z, 1.5, '#d5d8d4', 6, .9); bx(M, -8, 8, y - .8, y + .8, z - .6, z + .8, '#d5d8d4')
    H = lambda y: next(a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(T_, T_[1:]) if y <= b[0])
    for x in (-6.5, 6.5):
        for a, b in zip(T_, T_[1:]): bar(M, (x, *a), (x, *b), .22, '#3c4144', 3)
    for k in range(9): y = 26 + 36 * k; x = (-6.5, 6.5)[k % 2]; z = H(y); bx(M, x - .2, x + .2, y - .2, y + .2, z - 3, z, CHA); c = ('#d23a2c', '#f2efe6')[(k // 2) % 2]; bx(M, x - 2.6, x + 2.6, y - 2.6, y + 2.6, z - 8.6, z - 3, c); bx(M, x - 2.7, x + 2.7, y - 2.7, y + 2.7, z - 6.6, z - 4.2, '#31424e')
    bx(M, -12, 12, 344, 366, g(350) - 8, g(350) + 14, '#c9c2b2'); bx(M, -14, 14, 342, 368, g(350) + 14, g(350) + 15.6, '#a8382c'); return M


def hotelq(lod):
    """A lakefront hotel, 30 m: a schist arcade with glass shopfronts under a verandah, two timber floors of balconies between three gables, dormers; its ends have bays and stairs of windows too. [route polish, 18 Dec]"""
    M = K.Mesh(f'hotelq-{lod}'); win = pane(lod); W, W2, SL = '#d8cfba', '#c4b79c', '#4a5456'; bx(M, -15, 15, -8, 4.4, -2.5, 4, SCHIST[1]); bx(M, -15, 15, -8, 4, 4, 10.6, W); gable(M, -15, 15, -8, 4, 10.6, 3.8, .8, SL, W, 'x')
    if lod < 1: [bx(M, -15.02, 15.02, -8.02, 4.02, z, z + .09, W2) for z in [4.5 + .62 * k for k in range(10)]]
    for x in (-10.4, 0, 10.4):
        bx(M, x - 3, x + 3, 3, 5.6, 4, 10.6, W); gable(M, x - 3, x + 3, -1, 5.6, 10.6, 3.3, .6, SL, W2, 'y'); win(M, x, 5.6, 10.9, 1.5, 1.4, True, frame=TIM)
        for z in (4.4, 7.7):
            win(M, x, 5.6, z, 3.4, 2.2, True, frame=TIM); bx(M, x - 3, x + 3, 5.6, 7, z - .3, z - .12, TIM_L); bar(M, (x - 2.9, 6.92, z + .9), (x + 2.9, 6.92, z + .9), .05, TIM, 4)
            if lod == 0: [bar(M, (x - 2.9 + .58 * i, 6.92, z - .1), (x - 2.9 + .58 * i, 6.92, z + .9), .022, TIM, 3) for i in range(11)]
    for x in (-5.2, 5.2): [win(M, x + d, 4, z, 1.3, 1.7, True, frame=TIM) for z in (4.7, 8) for d in (-1.1, 1.1)]
    for i in range(6): x = -12.6 + 5.05 * i; win(M, x, 4.4, .3, 3.7, 2.7, True, frame=(GRN, CHA, RED_D, CHA, GRN, CHA)[i]); bx(M, x - 1.9, x + 1.9, 4.5, 4.62, 3.15, 3.65, (GRN, '#33475a', RED_D, '#33475a', JADE, TIM)[i]); bx(M, x - 1.2, x + 1.2, 4.62, 4.64, 3.3, 3.5, '#e8d49a')
    q = [(-15.3, 4.4, 3.9), (15.3, 4.4, 3.9), (15.3, 8.0, 3.3), (-15.3, 8.0, 3.3)]; M.face(q[::-1], '#6c777a'); M.face(q, WHT_D); posts(M, [-15 + 5 * k for k in range(7)], 7.8, 3.35, .11, TIM)
    for s in (-1, 1): [bx(M, *sorted((s * 15, s * 15.06)), y - .75, y + .75, z - .1, z + 1.6, TIM) or bx(M, *sorted((s * 15.06, s * 15.1)), y - .6, y + .6, z, z + 1.5, '#4d6675') for y in (-5.6, -1.8, 1.8) for z in (1, 4.8, 8.1)]; bx(M, *sorted((s * 8.4, s * 7.2)), -4.6, -3.4, 12, 16, SCHIST[0])
    return M


def lakehotel(lod):
    """The old white hotel on the bay, 24 m along x: two storeys of plaster with a parapet and cornice, tall windows in shallow arches, quoins, a verandah with iron posts, tables out front, a schist chimney or two."""
    M = K.Mesh(f'lakehotel-{lod}'); win = pane(lod); W, T, CR = '#ece4d2', '#d0c6ae', '#f6f1e4'; bx(M, -12, 12, -10, 3, -1.5, 8, W); bx(M, -12.35, 12.35, -10.35, 3.35, 8, 8.35, CR); bx(M, -12.1, 12.1, -10.1, 3.1, 8.35, 9.3, W); bx(M, -12.3, 12.3, -10.3, 3.3, 9.3, 9.5, CR); bx(M, -3.4, 3.4, 2.6, 3.2, 9.5, 10.5, W); bx(M, -3.6, 3.6, 2.5, 3.35, 10.5, 10.7, CR)
    bx(M, -12.05, 12.05, -10.05, 3.05, 4.05, 4.3, T); bx(M, -12.05, 12.05, -10.05, 3.05, -1.5, .5, SCHIST[3])
    for i in range(8):
        x = -10.5 + 3 * i; win(M, x, 3, 4.9, 1.25, 2.2, True, frame=CR); bx(M, x - .85, x + .85, 3, 3.14, 7.25, 7.45, T); bx(M, x - .8, x + .8, 3, 3.2, 4.65, 4.8, T)
        if i in (3, 4): continue
        win(M, x, 3, .6, 1.7, 2.6, True, frame='#33475a')
    door(M, 0, 3.02, 2.4, 2.9, '#33475a')
    for s in (-1, 1):
        for y in (-8, -5, -2, 1): [bx(M, *sorted((s * 12, s * 12.06)), y - .75, y + .75, z - .1, z + h + .1, CR) or bx(M, *sorted((s * 12.06, s * 12.1)), y - .6, y + .6, z, z + h, '#4d6675') for z, h in ((.8, 2.2), (4.9, 2.1))]
        if lod < 2: [bx(M, *sorted((s * 11.4, s * 12.06)), 2.9, 3.08, z, z + .34, T) for z in [.6 + .8 * k for k in range(9)]]
    q = [(-12, 3, 3.95), (12, 3, 3.95), (12, 6.6, 3.45), (-12, 6.6, 3.45)]; M.face(q[::-1], '#33475a'); M.face(q, WHT_D); [cyl(M, x, 6.4, 0, 3.5, .07, '#33475a', seg(lod, 7, 5, 4)) for x in (-11.8, -7.1, -2.4, 2.4, 7.1, 11.8)]; [bx(M, x - .5, x + .5, -6, -5, 9, 11.4, SCHIST[1]) for x in (-9, 8)]
    if lod < 2: [seat(M, x, 5, lod, WHT) for x in (-9.4, -5, 5, 9.4)]; [(bx(M, x - .5, x + .5, 6.7, 7.5, 0, .6, '#9f9680'), dome(M, x, 7.1, .55, [(.45, 0), (.6, .35), (.3, .75), (0, .9)], '#5f8040', 7)) for x in (-12.3, -2.6, 2.6, 12.3)]
    return M


def strip(lod):
    """A row of six suburban shops at Frankton, 36 m: schist piers, timber battens, glass, a mono-pitch iron roof on a deep verandah, painted signs (no words), planters, bikes at a rail."""
    M = K.Mesh(f'strip-{lod}'); win = pane(lod); R = random.Random(8); bx(M, -18, 18, -9, 2, -1.8, 4.4, '#b9ad98'); q = [(-18.6, -9.6, 4.4), (18.6, -9.6, 4.4), (18.6, 5.6, 5.9), (-18.6, 5.6, 5.9)]; M.face(q, '#7b878a'); M.face(q[::-1], '#8f8a7e'); [M.face(f, '#a89a82') for f in ([(-18, 2, 4.4), (18, 2, 4.4), (18, 2, 5.5), (-18, 2, 5.5)][::-1], [(18, -9, 4.4), (18, 2, 5.5), (18, 2, 4.4)][::-1], [(-18, -9, 4.4), (-18, 2, 5.5), (-18, 2, 4.4)])]; bx(M, -18.6, 18.6, 5.5, 5.7, 5.35, 5.95, CHA)
    C = (JADE, '#c8642e', '#33566e', RED, '#e2b23a', GRN)
    for i in range(6):
        x = -15 + 6 * i; win(M, x - .9, 2, .35, 3.2, 2.6, True, frame=CHA); door(M, x + 1.7, 2, 1.1, 2.4, C[i]); bx(M, x - 2.5, x + 2.5, 2, 2.14, 3.3, 4.2, C[i]); bx(M, x - 1.5, x + 1.5, 2.14, 2.17, 3.6, 3.9, WHT)
        if lod < 2 and i % 2: [bx(M, x - 2.4 + .3 * k, x - 2.28 + .3 * k, 2.02, 2.1, 4.3, 5.3, TIM) for k in range(17)]
    for i in range(7): x = -18 + 6 * i; bx(M, x - .35, x + .35, 1.8, 2.6, -1.8, 4.6, SCHIST[i % 6]); bar(M, (x, 5.2, 0), (x, 5.2, 5.5), .09, TIM, 5)
    if lod < 2: [(bx(M, x - 1.2, x + 1.2, 5.8, 6.5, 0, .55, TIM), [dome(M, x + d, 6.15, .5, [(.3, 0), (.42, .3), (0, .7)], c, 6) for d, c in ((-.7, '#5f8040'), (.1, '#6d8c48'), (.8, '#7a4fa0'))]) for x in (-12, 0, 12)]
    for s in (-1, 1): bx(M, *sorted((s * 18, s * 18.06)), -6, -3, 1, 3, CHA); bx(M, *sorted((s * 18.06, s * 18.1)), -5.8, -3.2, 1.15, 2.85, '#4d6675')
    return M


def beachboats(lod):
    """The bay's shingle, 34 m along x: kayaks in a row of colours, two dinghies, rugs and sunshades, a driftwood log, the lifebuoy post. Its ground is the beach's own."""
    M = K.Mesh(f'beachboats-{lod}'); R = random.Random(23); n = seg(lod, 9, 7, 5)
    for i, c in enumerate(('#e2a032', '#d24a34', '#3f8a72', '#2f6fa8', '#e2a032', '#e8e0c8')): ES.hull(M, -14 + 1.5 * i, R.uniform(-.4, .4), .05, 4.6, .9, .42, c, '#2a3438', n=n)
    ES.hull(M, -2.6, -.6, .05, 4.4, 1.7, .75, '#f0ece0', '#a58c6c', n=n); ES.hull(M, 0, .4, .05, 4.4, 1.7, .75, '#33566e', '#a58c6c', n=n)
    for x, y, c, d in ((5, .5, '#d24a34', '#f2ead8'), (9.5, -.8, '#e2b23a', '#f2ead8'), (14, .7, '#3f8a72', '#f2ead8')):
        bar(M, (x, y, -.2), (x + .25, y, 2.3), .035, TIM_L, 4); k = (10, 8, 6)[lod]
        for i in range(k): a, b = math.tau * i / k, math.tau * (i + 1) / k; q = [(x + .25, y, 2.5), (x + .25 + math.cos(a) * 1.5, y + math.sin(a) * 1.5, 1.95), (x + .25 + math.cos(b) * 1.5, y + math.sin(b) * 1.5, 1.95)]; M.face(q, (c, d)[i % 2]); M.face(q[::-1], (c, d)[i % 2])
        bx(M, x - 1.6, x + .1, y + .4, y + 2.1, .03, .07, ('#7a4fa0', '#c8642e', '#33566e')[int(x) % 3]); lod < 2 and bx(M, x - 1.9, x - 1.5, y + .2, y + .6, .05, .4, '#c9b48a')
    log(M, 17, -1.8, 1.8, .18, .22, '#a59a88', n, '#b8ad9a'); bx(M, -16.6, -16.5, -.05, .05, 0, 1.7, WHT); cyl(M, -16.5, .08, 1.2, 1.3, .3, RED, 8); return M


def tuftg(lod): M = tuft(lod, ('#8f8f5e', '#9c9a68', '#83845a', '#a8a274', '#7a7c54'), ('#b9b088', '#c4bb96', '#aea67e')); M.name = f'tuftg-{lod}'; return M


def raupo(lod):
    """A bed of bulrush at the water's edge, 13 m by 4: dense leaning blades, brown heads standing out of them, two flaxes with their dark flower stalks."""
    M = K.Mesh(f'raupo-{lod}'); R = random.Random(52); C = ('#7f9a4c', '#8fa858', '#6c8740', '#a3ad66', '#5f7a3a')
    for i in range((190, 60, 24)[lod]):
        x, y = R.uniform(-6.4, 6.4), R.gauss(0, .85); h = R.uniform(1.3, 2.2) * max(.45, 1 - abs(y) * .2); a, w = R.uniform(0, math.tau), (.085, .14, .42)[lod]; c, t = math.cos(a), math.sin(a); d = R.uniform(.1, .45)
        q = [(x - c * w, y - t * w, -.5), (x + c * w, y + t * w, -.5), (x + t * d, y - c * d, h)]; k = C[i % 5]; M.face(q, k); M.face(q[::-1], k)
        if lod < 2 and i % 5 == 0: cyl(M, x, y, h * .78, h * .78 + .3, .045, '#6a4428', 4); lod or bar(M, (x, y, -.3), (x, y, h * .8), .014, '#8a8a50', 3)
    for x, y in ((-3.6, -1.6), (3.1, -1.9)):
        for k in range((20, 9, 3)[lod]): a = k * 2.399; blade(M, x, y, -.2, a, R.uniform(.5, 1.2), R.uniform(1.4, 2.0), (.06, .09, .3)[lod], ('#4f6c44', '#5d7a4c', '#44603c')[k % 3])
        if lod < 2: [(bar(M, (x, y, 0), (x + d, y, 2.9), .02, '#3f2f28', 3), [bx(M, x + d * z / 2.9 - .16, x + d * z / 2.9 + .16, y - .03, y + .03, z, z + .12, '#7a3428') for z in (2.0, 2.35, 2.7)]) for d in (-.4, .35)]
    return M


def shingle(lod):
    """A length of lake beach, 44 m along x, from the bank (+y, 2.4 m up) down under the water (-y): grey and tawny shingle in wave-worn bands, bigger stones, driftwood; its edges dive into the ground."""
    M = K.Mesh(f'shingle-{lod}'); R = random.Random(61); n = (22, 12, 6)[lod]; C = ('#a8a396', '#b3ab9a', '#9b978c', '#bab09a', '#a39c8a', '#948f84')
    Y = [(10.5, -1.0), (9.5, 2.0), (6.6, 1.5), (3.4, .85), (.6, .42), (-2.6, .02), (-6, -.6), (-9, -1.6)]; G_ = []
    for i in range(n + 1):
        u = i / n; e = min(1, min(u, 1 - u) * 5); G_.append([(-22 + 44 * u, y * (.75 + .25 * e) + 1.1 * math.sin(u * 9 + 1) * (j > 0), z - (1 - e) * 1.2 + (R.uniform(-.07, .07) if j else 0)) for j, (y, z) in enumerate(Y)])
    for i in range(n):
        for j in range(len(Y) - 1):
            a, b, c, d = G_[i][j], G_[i + 1][j], G_[i + 1][j + 1], G_[i][j + 1]; k = (j * 2 + R.randrange(3)) % 6; M.face([a, d, c], '#7d7a70' if j == 5 else C[k]); M.face([a, c, b], '#7d7a70' if j == 5 else C[(k + R.randrange(2)) % 6])
    for i in range((60, 22, 0)[lod]): x, y = R.uniform(-19, 19), R.uniform(-3.5, 7); z = .1 + max(0, y) * .2; r = R.uniform(.09, .34) * (1.5 if i % 9 == 0 else 1); dome(M, x, y, z - .05, [(r, 0), (r * .9, r * .45), (0, r * .65)], ('#8e8c84', '#9f9a8c', '#7d7c76', '#b5ad9a')[i % 4], 5)
    if lod < 2: bar(M, (-9, 3.8, 1.0), (-4.6, 2.6, .95), .17, '#b5a78f', 6); bar(M, (-6.4, 3.1, 1.1), (-5.4, 4.2, 1.7), .08, '#a59780', 4); bar(M, (10, 4.6, 1.2), (13, 5.4, 1.25), .14, '#a59780', 5)
    return M


def briarg(lod):
    """Sweet briar in November: green arching canes, pink flowers."""
    M = briar(lod, ('#5f7a42', '#6d864a', '#54703c', '#7a8c50', '#4c6438'), '#f0b8c8'); M.name = f'briarg-{lod}'; return M


def shelterbelt(lod):
    """Old macrocarpas in a row, 36 m along x and 14 m high: dark crowns grown into each other, flat-topped by the wind, heavy limbs and bare trunks under them."""
    M = K.Mesh(f'shelterbelt-{lod}'); R = random.Random(27); C = ('#34492f', '#3b5235', '#2f432b', '#40583a')
    for i in range(7):
        x = -15.6 + 5.2 * i; h = R.uniform(11.5, 14.5); c = C[i % 4]; lod < 2 and cyl(M, x, 0, -1, h * .55, .5, '#5a4a3c', 6, .3)
        B_ = ((0, 0, .2, 3.4), (-1.3, .9, .42, 3.0), (1.5, -.8, .48, 2.9), (.1, .4, .68, 2.5), (-.6, -1.1, .34, 2.8))[:(5, 4, 2)[lod]]
        for k, (dx, dy, z, r) in enumerate(B_):
            if lod == 2: z, r = (.22, .58)[k], (3.7, 2.9)[k]
            r *= R.uniform(.9, 1.15); z = z * h; dome(M, x + dx, dy, z, [(r * .55, -r * .35), (r, r * .25), (r * .72, r * .85), (0, r * 1.12)], C[(i + k) % 4] if k else c, (8, 6, 5)[lod])
    return M


def jetliner(lod):
    """A short-haul jet on the apron, 36 m, nose along +x: white over pale grey, a jade tail and engines (no airline's), steps at its door, a tug and two baggage carts."""
    M = K.Mesh(f'jetliner-{lod}'); n = (12, 8, 6)[lod]; P = [(18.2, 3.0, .05), (17.2, 3.1, .95), (15.2, 3.4, 1.65), (12.5, 3.6, 2.0), (-8.5, 3.6, 2.0), (-13.5, 4.1, 1.4), (-18.2, 4.7, .35)]
    for (x0, z0, r0), (x1, z1, r1) in zip(P, P[1:]):
        for i in range(n): a, b = math.tau * i / n, math.tau * (i + 1) / n; p = lambda x, z, r, t: (x, math.cos(t) * r, z + math.sin(t) * r); up = math.sin((a + b) / 2); M.face([p(x0, z0, r0, a), p(x0, z0, r0, b), p(x1, z1, r1, b), p(x1, z1, r1, a)], '#f4f3ee' if up > -.45 else '#b9c0c2')
    for s_ in (-1, 1):
        w = [(3.2, s_ * 1.8, 2.7), (-2.6, s_ * 1.8, 2.7), (-6.2, s_ * 17, 4.1), (-4.4, s_ * 17, 4.1)]; M.face(w if s_ < 0 else w[::-1], '#d3d8d8'); M.face(w[::-1] if s_ < 0 else w, '#aab2b4'); t = [(-4.4, s_ * 17, 4.1), (-6.2, s_ * 17, 4.1), (-7, s_ * 17.5, 6.3), (-6.1, s_ * 17.5, 6.3)]; M.face(t, JADE); M.face(t[::-1], JADE)
        h = [(-14, s_ * .8, 4.9), (-16.6, s_ * .8, 4.9), (-18.4, s_ * 6.2, 5.4), (-17.2, s_ * 6.2, 5.4)]; M.face(h, '#d3d8d8'); M.face(h[::-1], '#d3d8d8')
        bar(M, (4.2, s_ * 5.6, 1.75), (.4, s_ * 5.6, 1.85), 1.05, JADE, n); bar(M, (4.3, s_ * 5.6, 1.75), (4.2, s_ * 5.6, 1.75), .85, DARK, n); [ES.tyre(M, s_ * 0 - .9, s_ * 2.7, .55, .55, .3, 7)]; bar(M, (-.9, s_ * 2.7, .5), (-.9, s_ * 2.7, 2.2), .12, IRN, 4)
        if lod < 2: [bx(M, x, x + .36, *sorted((s_ * 1.9, s_ * 1.99)), 3.95, 4.45, GLASS) for x in [-9.5 + .82 * k for k in range(27)]]
        bx(M, -12, 13.4, *sorted((s_ * 1.97, s_ * 2.03)), 3.15, 3.4, JADE)
    for q in ([(-12.6, .12, 5.2), (-17.8, .12, 5.4), (-19.6, .12, 11.6), (-17.4, .12, 11.6)],): M.face(q, JADE); M.face(q[::-1], JADE); q = [(x, -.12, z) for x, _, z in q]; M.face(q, JADE); M.face(q[::-1], JADE)
    M.face([(16.3, -1.1, 3.9), (16.3, 1.1, 3.9), (15.4, 1.1, 4.8), (15.4, -1.1, 4.8)], GLASS); ES.tyre(M, 13, 0, .45, .45, .3, 7); bar(M, (13, 0, .4), (13, 0, 1.9), .1, IRN, 4)
    if lod < 2: [bx(M, 11 + .01 * k, 12.6, 2.1 + .55 * k, 2.65 + .55 * k, 0, 2.9 - .42 * k, '#e8e6de') for k in range(7)]; bx(M, 16.8, 19.6, 3.6, 5.2, .35, 1.4, '#e2b23a'); [bx(M, x, x + 2, 3.7, 5.1, .4, 1.5, c) for x, c in ((20.4, '#8f9a9c'), (23, '#a8382c'))]
    return M


def wirefence(lod):
    """The airfield's fence, 24 m along x: galvanised posts cranked over at the top, mesh and three strands, a yellow notice."""
    M = K.Mesh(f'wirefence-{lod}'); X = [-12 + 3 * k for k in range(8)] if lod < 2 else [-12, -4, 4]
    for x in X: bx(M, x - .05, x + .05, -.05, .05, -.5, 2.2, '#b9c0c0'); bar(M, (x, 0, 2.2), (x, .35, 2.6), .045, '#b9c0c0', 4)
    for z in ((.1, .5, .9, 1.3, 1.7, 2.1), (.1, 1.1, 2.1), (2.1,))[lod]: bar(M, (-12, 0, z), (12, 0, z), .022 if lod < 2 else .04, '#a9b1b1', 3)
    if lod == 0: [bar(M, (-12 + .75 * k, 0, .1), (-12 + .75 * k, 0, 2.1), .012, '#a9b1b1', 3) for k in range(32)]
    if lod < 2: [bar(M, (-12, .12 * k, 2.2 + .13 * k), (12, .12 * k, 2.2 + .13 * k), .014, '#a9b1b1', 3) for k in (1, 2, 3)]; bx(M, 2.2, 3.4, .06, .1, 1.1, 1.8, '#e8c02a')
    return M


def vinesg(lod): M = vineyard(lod, ('#5f7f3c', '#6d8c46', '#557536', '#7a9850', '#67853f', '#8aa25a')); M.name = f'vinesg-{lod}'; return M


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
KITS = {'aoraki': ALL + [hut, lodge, lupins, tarn, kea, tussock, scrub, centre, airfield, layby, cairn, unwin, motel, motelb, mtlodge, woolshed],
        'milford': ALL + [cruise, kayaks, terminal, kea, homer, gate, mosslog, crag, cragb, hut, boatshed, wharf],
        'crown': ALL + [cottage, cottageb, shop, shopb, shopc, church, woolshed, hay, lamp, tuft, rockstack, cutstack, schistwall, briar, beltstack, hedge, golfgreen, vineyard, woolshedb, pub, saddle],
        'queens': ALL + [steamer, jet, wharf, gondola, hotelq, market, lamp, busker, cottage, cottageb, shop, shopb, shopc, hay, pub, hedge, schistwall, golfgreen, shelterbelt, woolshedb, vinesg, jetliner, wirefence, lupins, tuftg, briarg, raupo, shingle, rockstack, marinaboat, yachts, boathouse, winery, oldbridge, stpeters, lakehotel, strip, beachboats]}

DAY = {'aoraki', 'crown', 'queens'}   # [route polish, 18 Dec] kits whose windows are not lit


TWO = {'hedge', 'jetliner', 'shelterbelt', 'lupins', 'tuftg', 'woolshedb', 'pub', 'golfgreen', 'rockstack', 'raupo', 'shingle', 'steamer', 'wharf', 'hotelq', 'marinaboat', 'boathouse', 'winery', 'oldbridge', 'stpeters', 'lakehotel', 'strip', 'beachboats', 'yachts'}   # in Queenstown's kit: near and far, no middle level


def main():
    global G
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f in fns:
            lods = []
            for l in range(3):
                G = K.Mesh('g'); M = f(l); day = kit in DAY
                if day: G.c = [K.rgb(('#4d6675', '#5c7786', '#425a68')[int(abs(G.v[q[0]][0] * 3 + G.v[q[0]][2])) % 3]) for q in G.f]; M.merge(G)   # (a clear morning: glass with the sky in it, and a draw call less a model)
                lods.append([M.obj()])
                if l == 0: g = G
            if f is gondola: lods = [lods[0]]
            if kit == 'queens' and f in (lupins, tuftg, shelterbelt, hedge): lods = [lods[1], lods[2], lods[2]]   # (whole banks of them here: the lighter one near too)
            assets[f'nz_{f.__name__}'] = tuple(lods) if len(lods) < 3 or kit != 'queens' or f.__name__ not in TWO else (lods[0], lods[2])
            if g.f and kit not in DAY: assets[f'nz_{f.__name__}-glow'] = ([g.obj()],)
        G = None
        K.export_lods(f'models/aotearoa/{kit}.json', assets, scale=50, note=f'The New Zealand row ({kit}) — tools/blender/aotearoa/aotearoa.py')


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()

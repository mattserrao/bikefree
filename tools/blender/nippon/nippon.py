"""The Japan row's Blender kits (models/nippon/shima.json, kyoto.json, fuji.json, tokyo.json: a route loads only its own).
[japan, 16 Dec 2026]

Built on the France kit's helpers (tools/blender/france/france.py, italia.py; kitlib: Z up, metres, real scale, vertex colours, three
explicit LODs) and placed by tools/japan_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y. A
model that has lit parts also exports them as `<name>-glow` (js/world/toolbox/city/kit-place.js draws those as their own light).

  Everywhere    jp_torii, jp_toriiishi (gates, red wood and grey stone), jp_toro (stone lanterns), jp_chochin (a rail of paper lanterns), jp_jihan
                (drinks machines), jp_nobori (banner flags), jp_yatai (a food stall), jp_jizo (roadside figures), jp_ishigaki (8 m of castle wall),
                jp_hanami (a picnic under the blossom), jp_keitora, jp_kei, jp_kuruma, jp_basu (parked: all invented), jp_ema (a prayer-board rack)
  Shimanami     jp_shiro (Imabari's white keep on its stone base), jp_yagura (a corner turret), jp_shiromon (its gatehouse), jp_gyosen (a fishing
                boat), jp_todai (a lighthouse), jp_kuren (a shipyard crane), jp_chari (a cyclists' rest stop), jp_teibo (6 m of sea wall), jp_mura, jp_murab,
                jp_murac (24 m of village: houses, walls, gardens, a net yard), jp_danbata, jp_danbatab (18 m of citrus terraces), jp_hausu (plastic houses
                and greens), jp_gyoko, jp_gyokob (fishing harbours), jp_ikesu (sea-bream cages), jp_naiko, jp_tanka, jp_feri, jp_gyosenw (vessels under way),
                jp_uzu (tide rips), jp_jitensha, jp_jitenshab, jp_hashito (24 m of the bridges' cycle way, their lamps), jp_rasen (the spiral ramp), jp_zosen,
                jp_zosenhei, jp_jibu, jp_koba (a building berth, the yard's fence, its crane, its plate shop), jp_champble, jp_champcolza, jp_taiyo (barley,
                rape in flower, sun panels), jp_yashiro (a shore shrine), jp_tera (a temple front)
  Kyoto         jp_romon (a vermilion two-storey gate), jp_senbon (6 m of torii tunnel), jp_goju (the five-storey pagoda), jp_otorii (the great
                red gate, 24 m), jp_nishimon (the shrine gate over its steps), jp_niomon (a temple's grand timber gate), jp_kinkaku (the golden
                pavilion), jp_takegaki (6 m of bamboo fence), jp_tsuiji (6 m of palace wall), jp_randen (a little tram), jp_jinrikisha, jp_chaya
                (a tea terrace), jp_machi, jp_machib, jp_machic (town houses), jp_togetsu (6 m of the bridge's timber rail), jp_yakata (a river boat)
  Mount Fuji    jp_fujitorii (the great torii at the trailhead), jp_gogome (the Fifth Station's row of shops), jp_unjo (its guest house), jp_komitake (its
                shrine), jp_ryokinjo (the toll gate, across the road), jp_sekkaku, jp_sekkakuiri (8 m of avalanche gallery, the way in), jp_osawa (the Fourth
                Station's rest house), jp_toire (a car park's wash house), jp_yogan, jp_kokeiwa
                (lava, bare and mossy), jp_zansetsu (old snow), jp_hokora (a wayside shrine), jp_fuketsu (a lava tube's
                mouth), jp_sawa (a stone-lined torrent), jp_kokekabe (14 m of mossy wall), jp_tozan (a walkers' crossing), jp_dobajo (a forestry landing),
                jp_tachigare (dead firs), jp_shajo (a car park's coach, machines and kerb), jp_kamoshika (serows)
  Tokyo         jp_tokyoeki (the red-brick station front), jp_tokei (the clock corner), jp_otemon, jp_fujimi (the palace gate and keep turret),
                jp_nijubashi (the stone bridge), jp_kokkai (the Diet), jp_tower (the red lattice tower on the skyline, lit
                amber), jp_vision (a corner with a big screen), jp_gaito (a street lamp), jp_takushi (a cab), jp_chika (a subway entrance)

    python3 tools/blender/nippon/nippon.py        (a Python with the Blender module: pip install bpy)
"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'france'))
from france import K, arch, bar, bx, cyl, gable, hip, wheel, window, dome, seg, tyre, DARK, GLASS, IRON, WHITE
from italia import umbrella

SHU, SHU_D, SUMI, KAWARA, KAWARA_D = '#cf3f27', '#a83220', '#2c2a2a', '#5b6166', '#474d52'
KI, KI_D, KI_L, SHIKKUI, SHIKKUI_D = '#6b4a32', '#4a3324', '#9a7450', '#f1ede2', '#d9d3c4'
ISHI, ISHI_D, ISHI_L, RENGA, RENGA_D = '#8f8b82', '#75716a', '#a9a59b', '#96584a', '#7d483c'
KIN, KIN_D, TAKE, TAKE_D, DO = '#d9ab3c', '#b98a2a', '#b7a765', '#8f8049', '#6f9a86'
LAMP, LAMP_R, LAMP_W, KOKE = '#ffd48a', '#ff6a3c', '#fff0cc', '#6b7f4a'
G = None                                                    # the lit parts' mesh while a model is being built


def glow(*a, **k): G is not None and bx(G, *a, **k)
def glowcyl(*a, **k): G is not None and cyl(G, *a, **k)


def kawara(M, x0, x1, y0, y1, z, rise, over, lod, col=KAWARA, lift=.35, kind='irimoya', under=KI_D, gcol=SHIKKUI, ridge=KAWARA_D):
    """A Japanese roof: concave slopes, corners turned up. irimoya: hip below, gable above; yosemune: all hip; hogyo: to a point."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; A, B = (x1 - x0) / 2 + over, (y1 - y0) / 2 + over; swap = B > A
    if swap: A, B = B, A
    n, m = ((5, 4, 2)[lod], (6, 4, 2)[lod]); cut = .5 if kind == 'irimoya' else 1
    ax = lambda t: A - B * min(t, cut) * (1 if kind != 'hogyo' else A / B); by = lambda t: B * (1 - t)
    h = lambda t: rise * (.5 * t + .5 * t * t)
    P = lambda x, y, t: (cx + y, cy + x, z + h(t) + lift * max(abs(x) / A, 0) ** 4 * (abs(y) / B) ** 2 * (1 - t) ** 2 + lift * .35 * ((abs(x) / A) ** 4 + (abs(y) / B) ** 4) * (1 - t) ** 3) if swap else (cx + x, cy + y, z + h(t) + lift * (abs(x) / A) ** 4 * (abs(y) / B) ** 2 * (1 - t) ** 2 + lift * .35 * ((abs(x) / A) ** 4 + (abs(y) / B) ** 4) * (1 - t) ** 3)
    f = lambda q, c: M.face(q if not swap else q[::-1], c)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; a0, a1, b0, b1 = ax(t0), ax(t1), by(t0), by(t1); c = col
        for k in range(m):
            u, v = -1 + 2 * k / m, -1 + 2 * (k + 1) / m
            f([P(u * a0, -b0, t0), P(v * a0, -b0, t0), P(v * a1, -b1, t1), P(u * a1, -b1, t1)] if b1 > 1e-6 or a1 > 1e-6 else [P(u * a0, -b0, t0), P(v * a0, -b0, t0), P(0, 0, t1)], c)
            f([P(v * a0, b0, t0), P(u * a0, b0, t0), P(u * a1, b1, t1), P(v * a1, b1, t1)] if b1 > 1e-6 or a1 > 1e-6 else [P(v * a0, b0, t0), P(u * a0, b0, t0), P(0, 0, t1)], c)
            if t0 < cut - 1e-6:
                e1 = b1 if b1 > 1e-6 else 0
                for s in (-1, 1):
                    q = [P(s * a0, s * u * b0, t0), P(s * a0, s * v * b0, t0), P(s * a1, s * v * e1, t1), P(s * a1, s * u * e1, t1)]
                    f(q[:3] if e1 == 0 else q, c)
    if kind == 'irimoya':
        a = ax(1) - .12
        for s in (-1, 1): q = [P(s * a, -by(cut), cut), P(s * a, by(cut), cut), P(s * a, 0, 1)]; f(q if s > 0 else q[::-1], gcol)
    e = [P(-A, -B, 0), P(A, -B, 0), P(A, B, 0), P(-A, B, 0)]; e = [(a, b, z - .12) for a, b, c in e]; f(e[::-1], under)
    if kind != 'hogyo':
        a = ax(1); p, q = P(-a - .1, 0, 1), P(a + .1, 0, 1); bar(M, (p[0], p[1], p[2] + .12), (q[0], q[1], q[2] + .12), max(.16, rise * .07), ridge, 5)
        for r in (p, q): bx(M, r[0] - .22, r[0] + .22, r[1] - .22, r[1] + .22, r[2] - .1, r[2] + max(.35, rise * .16), ridge)
    if lod < 2 and kind != 'hogyo':                        # the hip ridges
        for sx in (-1, 1):
            for sy in (-1, 1): t = cut if kind == 'irimoya' else 1; bar(M, P(sx * A, sy * B, 0), P(sx * ax(t), sy * by(t), t), max(.1, rise * .04), ridge, 4)


def posts(M, xs, ys, z0, z1, r, col, n=6): [cyl(M, x, y, z0, z1, r, col, n) for x in xs for y in ys]
def lattice(M, x0, x1, Y, z0, z1, lod, col=KI_D, back='#c9a878', step=.22, lit=True):
    bx(M, x0, x1, Y, Y + .03, z0, z1, back if not lit else '#d9bd88', skip=('s',)); lit and glow(x0 + .05, x1 - .05, Y + .03, Y + .035, z0 + .05, z1 - .05, '#c98f48', skip=('s', 'e', 'w', 't', 'b'))
    for k in range(int((x1 - x0) / step) + 1 if lod == 0 else 5 if lod == 1 else 0): x = x0 + k * (x1 - x0) / (int((x1 - x0) / step) if lod == 0 else 4); bx(M, x - .03, x + .03, Y + .03, Y + .08, z0, z1, col, skip=('s', 'b', 't'))


# ------------------------------------------------------------------ everywhere
def gate(M, w, h, r, col, lod, cap=SUMI, foot=SUMI, y=0, plaque=False):
    n = seg(lod, 12, 8, 5); lean = .05 * w
    for s in (-1, 1): bar(M, (s * w / 2, y, -.4), (s * (w / 2 - lean * .4), y, h), r, col, n); cyl(M, s * w / 2, y, -.4, r * 2.2, r * 1.3, foot, n, r * 1.15)
    bx(M, -w / 2 - r * 2.6, w / 2 + r * 2.6, y - r * .45, y + r * .45, h * .76, h * .76 + r * 1.9, col)
    m = 8 if lod < 2 else 4; W = w / 2 + w * .22                                     # the top beams, curving up at the ends
    c = lambda u: (abs(u) ** 2.2) * h * .07
    for k in range(m):
        u, v = -1 + 2 * k / m, -1 + 2 * (k + 1) / m
        for za, zb, e, k2 in ((h - r * .2, h + r * 1.7, .75, col), (h + r * 1.7, h + r * 2.9, 1.0, cap)):
            p, q = [(u * W, za + c(u)), (v * W, za + c(v))], [(u * W, zb + c(u)), (v * W, zb + c(v))]; d = r * e
            M.quad((p[0][0], y + d, p[0][1]), (q[0][0], y + d, q[0][1]), (q[1][0], y + d, q[1][1]), (p[1][0], y + d, p[1][1]), k2); M.quad((p[1][0], y - d, p[1][1]), (q[1][0], y - d, q[1][1]), (q[0][0], y - d, q[0][1]), (p[0][0], y - d, p[0][1]), k2)
            M.quad((q[0][0], y + d, q[0][1]), (q[0][0], y - d, q[0][1]), (q[1][0], y - d, q[1][1]), (q[1][0], y + d, q[1][1]), k2); M.quad((p[1][0], y + d, p[1][1]), (p[1][0], y - d, p[1][1]), (p[0][0], y - d, p[0][1]), (p[0][0], y + d, p[0][1]), k2)
    for s in (-1, 1): x = s * W; bx(M, x - .02, x + .02, y - r, y + r, h + c(1) - r * .2, h + c(1) + r * 2.9, cap)
    bx(M, -r * .7, r * .7, y - r * .5, y + r * .5, h * .76 + r * 1.9, h, col)
    if plaque: bx(M, -r * 1.4, r * 1.4, y + r * .5, y + r * 1.0, h * .76 + r * 2, h * .99, SUMI); bx(M, -r * 1.1, r * 1.1, y + r, y + r * 1.06, h * .76 + r * 2.3, h * .96, KIN)


def torii(lod): M = K.Mesh(f'torii-{lod}'); gate(M, 5.2, 5.4, .24, SHU, lod); return M
def toriiishi(lod): M = K.Mesh(f'toriiishi-{lod}'); gate(M, 4.4, 4.6, .24, ISHI_L, lod, ISHI, ISHI_D); return M
def otorii(lod): M = K.Mesh(f'otorii-{lod}'); gate(M, 18, 21.5, 1.8, SHU, lod, SUMI, ISHI, plaque=True); return M
def fujitorii(lod): M = K.Mesh(f'fujitorii-{lod}'); gate(M, 11, 15.5, .85, '#b8402c', lod, SUMI, ISHI, plaque=True); return M


def toro(lod):
    """Two stone lanterns, moss on the caps."""
    M = K.Mesh(f'toro-{lod}'); n = seg(lod, 8, 6, 5)
    for x, s in ((-1.1, 1), (1.1, .92)):
        for z0, z1, r, r1, c in ((-.3, .22, .42, .42, ISHI_D), (.22, 1.15, .17, .15, ISHI), (1.15, 1.35, .2, .4, ISHI), (1.35, 1.75, .26, .26, ISHI_L), (1.75, 2.05, .52, .1, KOKE), (2.05, 2.3, .1, .02, ISHI)): cyl(M, x, 0, z0 * s, z1 * s, r * s, c, n, r1 * s)
        glow(x - .13, x + .13, .2 * s, .27 * s, 1.42 * s, 1.68 * s, LAMP)
    return M


def lantern(x, y, z, r, col, lod, M, h=1.35):
    n = seg(lod, 10, 7, 5); t = G if G is not None else M
    for a, b, c, d in ((0, .25, .62, .96), (.25, .75, .96, .96), (.75, 1, .96, .62)): cyl(t, x, y, z + r * h * 2 * a, z + r * h * 2 * b, r * c, col, n, r * d)
    cyl(M, x, y, z - .05, z, r * .5, SUMI, n); cyl(M, x, y, z + r * h * 2, z + r * h * 2 + .05, r * .5, SUMI, n)


def chochin(lod):
    """A frame of festival lanterns, white and red, two rows of six."""
    M = K.Mesh(f'chochin-{lod}')
    for x in (-2.6, 2.6): bar(M, (x, 0, -.4), (x, 0, 3.9), .07, KI, 5)
    for z in (3.85, 2.85): bar(M, (-2.7, 0, z), (2.7, 0, z), .045, KI, 4)
    for k in range(6):
        for j, z in enumerate((3.05, 2.05)): lantern(-2.1 + k * .84, 0, z, .24, LAMP_W if (k + j) % 2 else '#ff8a5a', lod, M)
    return M


def jihan(lod):
    """Two drinks machines, rows of cans behind lit glass: invented colours, no maker."""
    M = K.Mesh(f'jihan-{lod}'); R = random.Random(4)
    for x, c in ((-.55, '#c8343a'), (.55, '#e9ecec')):
        bx(M, x - .5, x + .5, -.38, .36, 0, 1.85, c); bx(M, x - .42, x + .42, .36, .38, .95, 1.74, '#dfe8ea'); glow(x - .42, x + .42, .38, .385, .95, 1.74, '#cfe4ea', skip=('s', 'e', 'w', 't', 'b')); bx(M, x - .4, x + .1, .36, .4, .22, .42, DARK); bx(M, x + .2, x + .4, .36, .39, .55, .85, '#9aa4a8')
        for r in range(3 if lod < 2 else 0):
            for k in range(8 if lod == 0 else 4): w = .84 / (8 if lod == 0 else 4); u = x - .42 + (k + .5) * w; cyl(M, u, .4, 1.02 + r * .25, 1.2 + r * .25, w * .34, R.choice(('#c8343a', '#2f6fa8', '#3f8a4c', '#e2a82e', '#f2efe6', '#7a4a2e')), 5)
    bx(M, 1.2, 1.6, -.3, .2, 0, .9, '#5f7f9a'); return M


def nobori(lod):
    M = K.Mesh(f'nobori-{lod}')
    for k, (x, c, d) in enumerate(((-1.5, '#c8343a', WHITE), (0, '#f4efe2', '#c8343a'), (1.5, '#2f5f9a', WHITE))):
        bar(M, (x, 0, -.3), (x, 0, 3.4), .025, '#c9cdcf', 4); bar(M, (x, 0, 3.35), (x + .62, 0, 3.35), .02, '#c9cdcf', 4)
        for a, b, e in ((1.0, 1.8, .06), (1.8, 2.6, -.05), (2.6, 3.3, 0)): q = [(x + .04, 0, a), (x + .6, e, a), (x + .6, -e * .4, b), (x + .04, 0, b)]; M.face(q, c); M.face(q[::-1], c)
        for j in range(4 if lod < 2 else 0): z = 1.25 + j * .5; bx(M, x + .18, x + .46, -.075, .075, z, z + .3, d)
    return M


def yatai(lod):
    """A festival food stall: a striped awning, a counter, lanterns along the front."""
    M = K.Mesh(f'yatai-{lod}')
    for x in (-1.6, 1.6):
        for y in (-1, 1): bar(M, (x, y, 0), (x, y, 2.5 if y < 0 else 2.2), .04, '#b5b9bb', 4)
    bx(M, -1.6, 1.6, .55, 1.05, 0, .95, '#c8343a'); bx(M, -1.65, 1.65, .45, 1.15, .95, 1.0, KI_L)
    for k in range(8 if lod < 2 else 2):
        w = 3.6 / (8 if lod < 2 else 2); x = -1.8 + k * w; c = ('#c8343a', WHITE)[k % 2]; q = [(x, -1.2, 2.72), (x + w, -1.2, 2.72), (x + w, 1.5, 2.2), (x, 1.5, 2.2)]; M.face(q, c); M.face(q[::-1], c); bx(M, x, x + w, 1.48, 1.5, 1.85, 2.2, c)
    bx(M, -1.6, 1.6, -1, -.96, 0, 2.5, '#e9dcc0')
    for k in range(4): lantern(-1.35 + k * .9, 1.62, 1.6, .17, '#ff7a4a', lod, M)
    glow(-1.4, 1.4, .3, .4, 1.9, 1.98, LAMP)
    if lod < 2:
        R = random.Random(2)
        for k in range(9): cyl(M, -1.4 + k * .35, .8, 1.0, 1.14, .11, R.choice(('#e2a82e', '#c8703a', '#f4efe2', '#8a5a34')), 6)
        cyl(M, -.5, -.1, 0, 1.5, .22, '#2f4a7a', 7, .16); cyl(M, -.5, -.1, 1.5, 1.8, .13, '#e0b494', 7); cyl(M, -.5, -.1, 1.72, 1.84, .15, WHITE, 7)
    return M


def jizo(lod):
    """Five small stone figures under a lean-to, in red bibs."""
    M = K.Mesh(f'jizo-{lod}'); n = seg(lod, 9, 6, 5); bx(M, -1.9, 1.9, -.5, .5, -.3, .3, ISHI_D)
    for k in range(5): x = -1.4 + k * .7; cyl(M, x, 0, .3, .95, .22, ISHI, n, .13); cyl(M, x, 0, .95, 1.22, .13, ISHI_L, n, .1); cyl(M, x, 0, .72, .93, .21, '#c8343a', n, .15); cyl(M, x, 0, 1.12, 1.26, .13, '#c8343a', n, .05)
    for x in (-1.9, 1.9): bar(M, (x, -.5, 0), (x, -.5, 2.0), .06, KI, 4); bar(M, (x, .5, 0), (x, .5, 2.2), .06, KI, 4)
    kawara(M, -1.9, 1.9, -.6, .6, 2.15, .7, .35, 2, lift=.1); return M


def stonewall(M, x0, x1, h, lod, batter=.28, depth=3, seed=1, cap=True):
    """Fitted castle stone: the face leans back, courses of uneven blocks."""
    R = random.Random(seed); rows = max(2, int(h / .8)) if lod < 2 else 2; y = lambda z: (h - z) * batter * (1 - .25 * z / h)
    for r in range(rows):
        z0, z1 = r * h / rows, (r + 1) * h / rows; x = x0
        while x < x1 - .01:
            w = min(x1 - x, R.uniform(.8, 1.7) if lod < 2 else (x1 - x0) / 2); d = R.uniform(-.06, .06) if lod == 0 else 0; c = R.choice((ISHI, ISHI_L, ISHI_D, '#9a9488', '#858076'))
            z = z0 - (1.5 if r == 0 else 0); M.quad((x + w, y(z0) + d, z), (x, y(z0) + d, z), (x, y(z1) + d, z1), (x + w, y(z1) + d, z1), c); x += w
    if cap: M.quad((x0, 0, h), (x0, -depth, h), (x1, -depth, h), (x1, 0, h), '#7f9350')


def ishigaki(lod): M = K.Mesh(f'ishigaki-{lod}'); stonewall(M, -4, 4, 5.2, lod, seed=7); return M
def ishigakih(lod): M = K.Mesh(f'ishigakih-{lod}'); stonewall(M, -4, 4, 9.5, lod, seed=9, batter=.3, depth=5); return M


def person(M, x, y, z, c, hair=SUMI, sit=True, n=6):
    h = .52 if sit else .95
    if sit: bx(M, x - .18, x + .18, y - .1, y + .42, z, z + .16, '#4a5568')
    else: cyl(M, x, y, z, z + .8, .13, '#3d4656', n, .16); z += .75
    cyl(M, x, y, z, z + h, .2, c, n, .14); cyl(M, x, y, z + h, z + h + .25, .11, '#e6bd9c', n); cyl(M, x, y, z + h + .13, z + h + .3, .125, hair, n, .07)


def hanami(lod):
    """A blossom picnic: a blue sheet, friends round the boxes, shoes left at the edge."""
    M = K.Mesh(f'hanami-{lod}'); R = random.Random(6); bx(M, -2.2, 2.2, -1.6, 1.6, 0, .05, '#2f6fb5')
    for k in range(7 if lod < 2 else 3): a = k / 7 * math.tau; person(M, math.cos(a) * 1.6, math.sin(a) * 1.1, .05, R.choice(('#e9e0cc', '#c8505a', '#5f8a6a', '#e2b04a', '#4f6fa0', '#b58ac0')), R.choice((SUMI, '#3a2a22', '#8f8a86')), n=seg(lod, 7, 5, 4))
    for x, y, c in ((-.5, .1, SUMI), (.1, -.2, '#c8343a'), (.6, .2, SUMI)): bx(M, x - .2, x + .2, y - .15, y + .15, .05, .2, c); bx(M, x - .17, x + .17, y - .12, y + .12, .2, .22, '#e9d9a8')
    for k in range(5 if lod == 0 else 0): cyl(M, -.2 + k * .22, .5 - k * .12, .05, .28, .05, R.choice(('#3f7a4c', '#c9a24a', '#f2efe6')), 5)
    return M


def ema(lod):
    M = K.Mesh(f'ema-{lod}'); R = random.Random(8)
    for x in (-1.5, 1.5): bar(M, (x, 0, -.3), (x, 0, 1.9), .07, KI, 5)
    for z in (.8, 1.25, 1.7): bar(M, (-1.5, 0, z), (1.5, 0, z), .03, KI, 4)
    kawara(M, -1.6, 1.6, -.25, .25, 1.95, .45, .25, 2, KI_D, .05, ridge=KI_D)
    for z in (1.2, 1.65, .75):
        for k in range(14 if lod == 0 else 6 if lod == 1 else 3): w = 2.8 / (14 if lod == 0 else 6 if lod == 1 else 3); x = -1.4 + (k + .5) * w; bx(M, x - w * .42, x + w * .42, .04, .07 + R.uniform(0, .05), z - .32, z - .06, R.choice(('#d9b98a', '#cfa974', '#e4caa0')))
    return M


def body(M, L, w, prof, col, lod, glassk, wheels, r=.28, stripe=None):
    """A vehicle from its side profile [(y, z), …] (front +Y)."""
    for s in (-1, 1): q = [(s * w, y, z) for y, z in prof]; M.face(q if s < 0 else q[::-1], col)
    for k, ((a, b), (c, d)) in enumerate(zip(prof, prof[1:])): M.quad((w, a, b), (w, c, d), (-w, c, d), (-w, a, b), GLASS if k in glassk else col)
    for s in (-1, 1):
        for y in wheels: tyre(M, s * (w - .06), y, r, r, .09, seg(lod, 12, 8, 6))
        bx(M, s * (w - .28), s * (w - .06), L - .02, L + .03, .55, .72, '#f4efd8'); glow(s * (w - .28), s * (w - .06), L + .03, L + .04, .56, .71, '#ffe9b8'); bx(M, s * (w - .24), s * (w - .06), -L - .03, -L + .02, .6, .78, '#b3262e'); glow(s * (w - .24), s * (w - .06), -L - .04, -L - .03, .61, .77, '#c8281e')


def panes(M, w, qs):
    for s in (-1, 1):
        for P in qs: q = [(s * (w + .012), y, z) for y, z in P]; M.face(q if s < 0 else q[::-1], GLASS)


def keitora(lod):
    """A tiny white farm truck, crates in the bed."""
    M = K.Mesh(f'keitora-{lod}'); w = .72
    body(M, 1.65, w, [(.35, .38), (.35, 1.0), (.4, 1.72), (1.05, 1.74), (1.52, 1.05), (1.65, .95), (1.65, .38)], '#f2f1ec', lod, (3,), (-1.0, 1.15), .26); panes(M, w, [((.55, 1.05), (.55, 1.6), (1.02, 1.62), (1.4, 1.05))])
    bx(M, -w, w, -1.65, .33, .55, .66, '#e4e2da')
    for s in (-1, 1): bx(M, s * (w - .04), s * w, -1.65, .33, .66, .94, '#f2f1ec')
    bx(M, -w, w, -1.65, -1.61, .66, .94, '#f2f1ec'); R = random.Random(3)
    for x in (-.35, .35):
        for y in (-1.3, -.7, -.1): bx(M, x - .3, x + .3, y - .25, y + .25, .66, .95, R.choice(('#e08a2e', '#4f8a5a', '#d9a24a')))
    return M


def kei(lod, c='#a9c4b4'):
    M = K.Mesh(f'kei-{lod}'); w = .73; body(M, 1.68, w, [(-1.68, .36), (-1.68, 1.02), (-1.58, 1.68), (.72, 1.72), (1.22, 1.08), (1.66, .95), (1.68, .36)], c, lod, (1, 3), (-1.18, 1.2), .27)
    panes(M, w, [((-1.5, 1.08), (-1.44, 1.58), (-.5, 1.6), (-.5, 1.06)), ((-.42, 1.06), (-.42, 1.6), (.66, 1.62), (1.05, 1.06))]); return M


def kuruma(lod, c='#d9dcdd'):
    M = K.Mesh(f'kuruma-{lod}'); w = .85; body(M, 2.2, w, [(-2.2, .4), (-2.2, .9), (-1.6, .98), (-1.0, 1.42), (.25, 1.46), (1.0, 1.0), (2.1, .84), (2.2, .4)], c, lod, (2, 4), (-1.35, 1.4), .32)
    panes(M, w, [((-1.42, 1.0), (-.98, 1.36), (-.38, 1.39), (-.38, .99)), ((-.3, .99), (-.3, 1.39), (.22, 1.4), (.85, .99))]); return M


def takushi(lod):
    """A tall city cab in deep indigo, a lit lamp on the roof: no company."""
    M = K.Mesh(f'takushi-{lod}'); w = .86; body(M, 2.15, w, [(-2.15, .4), (-2.15, 1.0), (-1.9, 1.68), (.5, 1.75), (1.15, 1.12), (2.1, .95), (2.15, .4)], '#1f2742', lod, (1, 3), (-1.3, 1.35), .31)
    panes(M, w, [((-1.85, 1.08), (-1.75, 1.58), (-.75, 1.62), (-.75, 1.05)), ((-.67, 1.05), (-.67, 1.62), (.42, 1.65), (.95, 1.05))]); bx(M, -.25, .25, -.3, -.1, 1.75, 1.92, WHITE); glow(-.26, .26, -.31, -.09, 1.77, 1.9, '#ffb347'); glow(-.25, .1, 1.02, 1.03, 1.2, 1.32, '#ff5a3c'); return M


def basu(lod, c='#e9e4d4', d='#3f7a5a'):
    M = K.Mesh(f'basu-{lod}'); w, L, H = 1.22, 5.2, 3.0
    bx(M, -w, w, -L, L, .4, 1.35, c); bx(M, -w - .005, w + .005, -L, L, .8, 1.1, d); bx(M, -w + .03, w - .03, -L + .05, L - .03, 1.35, 2.5, GLASS); glow(-w + .02, w - .02, -L + .3, L - .4, 2.3, 2.42, '#d9c08a'); bx(M, -w, w, -L, L, 2.5, H, c)
    for k in range(7 if lod < 2 else 0): y = -L + .05 + k * (2 * L - .1) / 6; [bx(M, s * w - .03, s * w + .01, y - .06, y + .06, 1.35, 2.5, c) for s in (-1, 1)]
    bx(M, -.8, .8, L, L + .03, 2.55, 2.9, DARK); glow(-.75, .75, L + .03, L + .04, 2.6, 2.85, '#ffb04a')
    for s in (-1, 1): [tyre(M, s * (w - .08), y, .46, .46, .13, seg(lod, 12, 8, 6)) for y in (-2.9, 3.3)]; bx(M, s * .95, s * .7, L, L + .03, .65, .85, '#f4efd8')
    return M


# ------------------------------------------------------------------ Shimanami
def storey(M, X, Y, z, h, lod, win=3, band=SUMI, wall=SHIKKUI, lit=False):
    bx(M, -X, X, -Y, Y, z, z + h, wall, skip=('b', 't')); band and bx(M, -X - .04, X + .04, -Y - .04, Y + .04, z, z + h * .3, band, skip=('b', 't'))
    for k in range(win if lod < 2 else 0):
        x = -X + (k + .5) * 2 * X / win
        for s in (-1, 1): bx(M, x - .5, x + .5, s * Y, s * (Y + .07), z + h * .42, z + h * .78, SUMI)
        y = -Y + (k + .5) * 2 * Y / win
        for s in (-1, 1): bx(M, s * X, s * (X + .07), y - .45, y + .45, z + h * .42, z + h * .78, SUMI)


def stonebase(M, X, Y, h, lod, batter=.35):
    R = random.Random(5); n = 5 if lod < 2 else 2
    for r in range(n):
        z0, z1 = r * h / n, (r + 1) * h / n; a, b = (h - z0) * batter, (h - z1) * batter; m = 7 if lod < 2 else 2; z = z0 - (2 if r == 0 else 0)
        P = [(-X - a, -Y - a), (X + a, -Y - a), (X + a, Y + a), (-X - a, Y + a)]; Q = [(-X - b, -Y - b), (X + b, -Y - b), (X + b, Y + b), (-X - b, Y + b)]
        for i in range(4):
            j = (i + 1) % 4
            for k in range(m): u, v = k / m, (k + 1) / m; L = lambda A, B, t, zz: (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, zz); M.quad(L(P[i], P[j], u, z), L(P[i], P[j], v, z), L(Q[i], Q[j], v, z1), L(Q[i], Q[j], u, z1), R.choice((ISHI, ISHI_L, ISHI_D, '#9a9488')))
    M.quad((-X, -Y, h), (X, -Y, h), (X, Y, h), (-X, Y, h), ISHI_L)


def shiro(lod):
    """A white five-storey keep on a fanned stone base, its grey roofs stepping in."""
    M = K.Mesh(f'shiro-{lod}'); stonebase(M, 10.5, 9, 7, lod); z = 7
    for k, (X, Y, h) in enumerate(((10, 8.5, 4.2), (8.6, 7.2, 3.7), (7.2, 5.9, 3.5), (5.7, 4.6, 3.3), (4.2, 3.4, 3.4))):
        storey(M, X, Y, z, h, lod, 5 - (k > 1) - (k > 3), None if k < 4 else SUMI); z += h
        if k < 4: kawara(M, -X, X, -Y, Y, z - .5, 2.6, 1.5, max(lod, 1), lift=.5, kind='yosemune'); z += .55
        else: bx(M, -X - 1, X + 1, -Y - 1, Y + 1, z - h + .1, z - h + .25, KI_D); kawara(M, -X, X, -Y, Y, z - .2, 3.4, 1.5, lod, lift=.6); [bx(M, s * (X - .6), s * (X - .2), -.2, .2, z + 3.1, z + 4.5, KIN) for s in (-1, 1)]
    return M


def yagura(lod):
    M = K.Mesh(f'yagura-{lod}'); stonebase(M, 5.4, 4.6, 5.5, lod); storey(M, 5, 4.2, 5.5, 3.4, lod, 3, None); kawara(M, -5, 5, -4.2, 4.2, 8.6, 1.8, 1.2, lod, lift=.35, kind='yosemune'); storey(M, 3.7, 3, 9.4, 3, lod, 2, None); kawara(M, -3.7, 3.7, -3, 3, 12.2, 2.4, 1.2, lod, lift=.4); return M


def shiromon(lod):
    """A castle gatehouse: iron-bound doors under a long white upper storey."""
    M = K.Mesh(f'shiromon-{lod}'); [bx(M, s * 4.4, s * 11, -4, 4, -2, 5, ISHI) for s in (-1, 1)]
    for x in (-4, -1.4, 1.4, 4): bx(M, x - .4, x + .4, 2.4, 3.2, -.5, 4.6, KI_D)
    for x in (-2.7, 2.7): bx(M, x - 1.2, x + 1.2, 2.5, 2.7, 0, 4.3, '#3d2c22'); [bx(M, x - 1.2, x + 1.2, 2.7, 2.74, z, z + .12, IRON) for z in (.6, 1.8, 3.0, 4.0)]
    bx(M, -4.4, 4.4, 2, 3.2, 4.4, 5.1, KI_D); z = 5; bx(M, -11, 11, -3.6, 3.6, z, z + 3.6, SHIKKUI, skip=('b',)); bx(M, -11.05, 11.05, -3.65, 3.65, z, z + 1, KI_D, skip=('b', 't'))
    for k in range(9 if lod < 2 else 0): x = -9.6 + k * 2.4; bx(M, x - .55, x + .55, 3.6, 3.68, z + 1.7, z + 2.8, SUMI); bx(M, x - .02, x + .02, 3.68, 3.72, z + 1.7, z + 2.8, SHIKKUI)
    kawara(M, -11, 11, -3.6, 3.6, z + 3.5, 2.9, 1.4, lod, lift=.5); return M


def gyosen(lod):
    """A white island fishing boat, high bow, blue wheelhouse, squid lamps and buoys."""
    M = K.Mesh(f'gyosen-{lod}'); n = 11 if lod == 0 else 7 if lod == 1 else 4; L = 11; P = []
    for k in range(n): t = k / (n - 1) * 2 - 1; b = 1.5 * (1 - max(0, t) ** 2.6 * .97) * (1 if t > -.9 else .9); P.append((t * L / 2, b, 1.0 + max(0, t) ** 2 * 1.1, b * .6, .1 + max(0, t) ** 3 * .5))
    for (a, b, c, d, e), (a2, b2, c2, d2, e2) in zip(P, P[1:]):
        for s in (-1, 1): q = [(s * b, a, c), (s * d, a, e), (s * d2, a2, e2), (s * b2, a2, c2)]; q = q if s < 0 else q[::-1]; M.face(q, '#f2f1ec'); q2 = [(s * b * 1.01, a, c - .15), (s * b * .99, a, c - .4), (s * b2 * .99, a2, c2 - .4), (s * b2 * 1.01, a2, c2 - .15)]; M.face(q2 if s < 0 else q2[::-1], '#2f6fa8')
        M.quad((-b, a, c - .25), (b, a, c - .25), (b2, a2, c2 - .25), (-b2, a2, c2 - .25), '#7fa8b4'); M.quad((-d, a, e), (-d2, a2, e2), (d2, a2, e2), (d, a, e), '#a83a34')
    a, b, c, d, e = P[0]; M.quad((-b, a, c), (b, a, c), (d, a, e), (-d, a, e), '#f2f1ec')
    bx(M, -.9, .9, -3.2, -.8, .75, 2.9, '#f2f1ec'); bx(M, -.92, .92, -3.0, -.78, 2.0, 2.6, GLASS); bx(M, -1.05, 1.05, -3.4, -.5, 2.9, 3.0, '#2f6fa8'); bar(M, (0, -3, 3), (0, -3, 5.6), .06, '#c9cdcf', 5); bar(M, (0, 3.6, 1.2), (0, 3.6, 4.2), .06, '#c9cdcf', 5); bar(M, (0, -3, 5), (0, 3.6, 4), .02, IRON, 3)
    for k in range(5 if lod < 2 else 0): cyl(M, 0, -2 + k * 1.2, 4.35 - k * .12, 4.6 - k * .12, .13, '#f0e6c8', 6)
    for x, y, q in ((-1.0, 1, '#e08a2e'), (1.0, 1.6, '#e08a2e'), (.9, -4.2, '#c8343a')): cyl(M, x, y, 1.0, 1.4, .22, q, 7, .12)
    return M


def todai(lod):
    M = K.Mesh(f'todai-{lod}'); n = seg(lod, 16, 10, 7); cyl(M, 0, 0, -2, .8, 3, ISHI, n); cyl(M, 0, 0, .8, 9, 1.9, WHITE, n, 1.45); cyl(M, 0, 0, 9, 9.3, 2.1, WHITE, n); cyl(M, 0, 0, 9.3, 11, 1.1, GLASS, n); glowcyl(0, 0, 9.6, 10.7, .6, LAMP_W, 8); cyl(M, 0, 0, 11, 12.2, 1.4, '#c8343a', n, .15); bx(M, -.5, .5, 1.75, 1.95, .8, 2.9, '#5f7f9a')
    for k in range(n if lod < 2 else 0): a = k / n * math.tau; bar(M, (math.cos(a) * 2, math.sin(a) * 2, 9.3), (math.cos(a) * 2, math.sin(a) * 2, 10.2), .03, WHITE, 3)
    return M


def kuren(lod):
    """A shipyard's goliath crane: a red and white portal."""
    M = K.Mesh(f'kuren-{lod}'); c, d = '#c84a34', '#e9e6dc'
    for s in (-1, 1):
        for y in (-7, 7): bar(M, (s * 34, y, -2), (s * 32, y * .3, 46), 1.3, c, 5)
        bx(M, s * 33 - 1.4, s * 33 + 1.4, -9, 9, 0, 2, '#5f666a'); bar(M, (s * 33.5, -5.5, 14), (s * 33.5, 5.5, 14), .7, c, 4)
    for k in range(10): x0, x1 = -40 + k * 8, -32 + k * 8; bx(M, x0, x1, -2.2, 2.2, 46, 51, c if k % 2 else d)
    bx(M, 6, 12, -3, 3, 43, 46, '#8a9498'); bar(M, (9, 0, 43), (9, 0, 20), .12, IRON, 3); bx(M, 7.5, 10.5, -.6, .6, 18.5, 20, '#e2a82e'); return M


def chari(lod):
    """A cyclists' stop: a rack of bikes by a bench, a pump, a blue-lined map board."""
    M = K.Mesh(f'chari-{lod}'); bx(M, -3.4, 3.4, -.04, .04, .75, .82, '#8a9498')
    for x in (-3.3, 3.3): bx(M, x - .05, x + .05, -.5, .5, 0, .8, '#8a9498')
    for k, c in enumerate(('#2f6fa8', '#c8343a', '#f2efe6', '#3f8a5a')):
        x = -2.4 + k * 1.3
        for y in (-.5, .5): wheel(M, x, y, .34, .33, DARK, seg(lod, 12, 8, 6), .022)
        if lod < 2: bar(M, (x, -.5, .34), (x, -.15, .86), .022, c, 4); bar(M, (x, -.15, .86), (x, .38, .88), .024, c, 4); bar(M, (x, .0, .3), (x, .38, .85), .024, c, 4); bar(M, (x, 0, .3), (x, -.2, .95), .022, c, 4); bar(M, (x, .5, .34), (x, .38, .95), .022, c, 4); bar(M, (x - .2, .4, .96), (x + .2, .4, .96), .02, DARK, 4); bx(M, x - .06, x + .06, -.32, -.08, .94, .99, DARK)
    bx(M, 4.2, 4.3, -.9, .9, .8, 2.2, '#e9e6dc'); bx(M, 4.18, 4.2, -.8, .8, .95, 2.05, '#9ac4d8'); bx(M, 4.17, 4.18, -.8, .5, 1.4, 1.46, '#2f6fc8'); [bar(M, (4.25, y, 0), (4.25, y, .85), .05, '#8a9498', 4) for y in (-.8, .8)]; return M


def teibo(lod):
    """Six metres of sea wall: cast panels with open joints and tie holes between ribs, a worn coping, weep holes with their streaks, a kerb at the foot."""
    M = K.Mesh(f'teibo-{lod}'); C, D, L = '#a9a598', '#8e8b80', '#bcb8aa'; bx(M, -3, 3, -.35, .04, -2.5, .95, D, skip=('b',)); bx(M, -3, 3, -.47, .2, .95, 1.13, L)
    if lod == 2: return M
    for k in range(3):
        x = -3 + 2 * k; bx(M, x + .03, x + 1.97, .04, .1, -.6, .9, (C, '#b1ad9f', '#a29e92')[k]); bx(M, x - .07, x + .07, .04, .17, -.6, .95, D)
        bx(M, x + .9, x + 1.04, .1, .105, -.6, .26, '#7c7a6e'); bx(M, x + .03, x + 1.97, .1, .103, -.6, .02, '#8b8a72')
        if lod == 0: [bx(M, x + a - .035, x + a + .035, .1, .112, z - .035, z + .035, '#6f6d64') for a in (.4, 1.6) for z in (.28, .68)]; bx(M, x + .9, x + 1.04, .1, .16, .26, .36, '#5d5b54')
    bx(M, -3, 3, .04, .42, -.8, .07, '#9d9a8e'); return M


# ------------------------------------------------------------------ Kyoto
def romon(lod):
    """A vermilion two-storey shrine gate under cypress bark, white panels, a rope and lanterns."""
    M = K.Mesh(f'romon-{lod}'); X, Y = 5.4, 3.4; BARK = '#5f4c3c'; bx(M, -X - 1.5, X + 1.5, -Y - 1.5, Y + 1.5, -1.5, .7, ISHI_L)
    posts(M, (-X, -1.9, 1.9, X), (-Y, 0, Y), .7, 6.2, .3, SHU, seg(lod, 9, 6, 4)); [bx(M, s * 1.9, s * X, -.1, .1, .7, 5.6, SHIKKUI) for s in (-1, 1)]
    for z in (2.0, 4.9, 5.9): bx(M, -X - .3, X + .3, Y - .18, Y + .18, z if z > 3 else -9, z + .38 if z > 3 else -8.9, SHU) if z > 3 else [bx(M, s * 1.9, s * X, Y - .12, Y + .12, z, z + .3, SHU) for s in (-1, 1)]
    bx(M, -X - 1, X + 1, -Y - 1, Y + 1, 6.2, 6.5, SHU_D); kz = 6.5
    for k in range(15 if lod < 2 else 0): x = -X - .9 + k * (2 * X + 1.8) / 14; [bx(M, x - .05, x + .05, s * (Y + .9) - .05, s * (Y + .9) + .05, kz, kz + .9, SHU) for s in (-1, 1)]
    [bx(M, -X - 1, X + 1, s * (Y + .9) - .06, s * (Y + .9) + .06, kz + .85, kz + 1.0, SHU) for s in (-1, 1)]
    bx(M, -X + .5, X - .5, -Y + .5, Y - .5, 6.5, 9.2, SHIKKUI); posts(M, (-X + .5, -1.6, 1.6, X - .5), (-Y + .5, Y - .5), 6.5, 9.2, .24, SHU, seg(lod, 8, 6, 4)); bx(M, -X + .2, X - .2, Y - .7, Y - .35, 8.7, 9.2, SHU); bx(M, -1.3, 1.3, Y - .5, Y - .42, 6.9, 8.6, DO)
    for k in range(7 if lod < 2 else 0): x = -X + k * 2 * X / 6; bx(M, x - .3, x + .3, -Y - .3, Y + .3, 9.2, 9.6, SHU)
    kawara(M, -X + .3, X - .3, -Y + .3, Y - .3, 9.5, 4.2, 2.3, lod, BARK, .9, gcol=SHU_D, under=SHU, ridge=SUMI); [lantern(x, Y + .7, 4.0, .34, '#ffe2a8', lod, M) for x in (-3.6, 3.6)]
    bar(M, (-1.8, Y + .3, 4.7), (0, Y + .3, 4.35), .13, '#d9c48a', 5); bar(M, (0, Y + .3, 4.35), (1.8, Y + .3, 4.7), .13, '#d9c48a', 5); return M


def senbon(lod):
    """Six metres of the thousand gates: red posts almost touching, black at the foot. The tunnel runs along Y."""
    M = K.Mesh(f'senbon-{lod}')
    for k in range(10 if lod < 2 else 5):
        y = -2.8 + k * (5.6 / (9 if lod < 2 else 4)); c = (SHU, '#d8492e', '#c43a24')[k % 3]; n = 6 if lod == 0 else 4
        for s in (-1, 1): cyl(M, s * 1.25, y, .4, 2.75, .13, c, n); cyl(M, s * 1.25, y, -.3, .4, .15, SUMI, n)
        bx(M, -1.5, 1.5, y - .07, y + .07, 2.3, 2.5, c); bx(M, -1.75, 1.75, y - .11, y + .11, 2.75, 2.98, c); bx(M, -1.8, 1.8, y - .13, y + .13, 2.98, 3.06, SUMI)
    return M


def goju(lod):
    """The five-storey pagoda: dark timber and white panels, deep eaves one over another, a bronze spire; 46 m."""
    M = K.Mesh(f'goju-{lod}'); bx(M, -6, 6, -6, 6, -2, 1, ISHI); z = 1; BR = '#5a3f2e'
    for k in range(5):
        a = 3.25 - k * .22; h = 4.6 if k == 0 else 3.5; bx(M, -a, a, -a, a, z, z + h, SHIKKUI if k else '#cdbfa2', skip=('b', 't')); posts(M, (-a, -a * .36, a * .36, a), (-a, a), z, z + h, .17, BR, 5); posts(M, (-a, a), (-a * .36, a * .36), z, z + h, .17, BR, 5)
        for s in (-1, 1): bx(M, -a * .36, a * .36, s * a, s * (a + .06), z + .2, z + h * .7, BR); bx(M, s * a, s * (a + .06), -a * .36, a * .36, z + .2, z + h * .7, BR)
        if k and lod < 2: [bx(M, -a - .9, a + .9, s * (a + .85), s * (a + .95), z + .75, z + .85, BR) for s in (-1, 1)]; [bx(M, s * (a + .85), s * (a + .95), -a - .9, a + .9, z + .75, z + .85, BR) for s in (-1, 1)]; bx(M, -a - .95, a + .95, -a - .95, a + .95, z - .1, z + .1, BR)
        for t, o in ((.78, .45), (.89, .95)): bx(M, -a - o, a + o, -a - o, a + o, z + h * t, z + h * t + .35, BR)
        z += h; top = k == 4; kawara(M, -a, a, -a, a, z, 4.2 if top else 2.1, 3.1 - k * .12, lod, lift=.75, kind='hogyo' if top else 'yosemune', under=BR) if top else kawara_skirt(M, a, 3.1 - k * .12, z, 1.75, lod); z += 1.3 if not top else 4.1
    cyl(M, 0, 0, z - .2, z + .7, .7, DO, 8, .5); bar(M, (0, 0, z), (0, 0, z + 11.5), .12, DO, 5)
    for k in range(9): cyl(M, 0, 0, z + 1.5 + k * .85, z + 1.75 + k * .85, .72 - k * .04, DO, seg(lod, 10, 7, 5))
    cyl(M, 0, 0, z + 10.6, z + 11.6, .28, DO, 6, .02); return M


def kawara_skirt(M, a, over, z, rise, lod, col=KAWARA, under=KI_D, lift=.7):
    """The skirt roof round a tower's storey: a concave slope from the wall out to lifted corners."""
    n, m = (4, 3, 2)[lod], (6, 4, 2)[lod]; R = lambda t: a + over * (1 - t) - .3 * t; h = lambda t, u: z + rise * (.45 * t + .55 * t * t) + lift * abs(u) ** 4 * (1 - t) ** 2
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        for k in range(m):
            u, v = -1 + 2 * k / m, -1 + 2 * (k + 1) / m; q = [(u * R(t0), -R(t0), h(t0, u)), (v * R(t0), -R(t0), h(t0, v)), (v * R(t1), -R(t1), h(t1, v)), (u * R(t1), -R(t1), h(t1, u))]
            for s in range(4): c, d = (1, 0, -1, 0)[s], (0, 1, 0, -1)[s]; M.face([(x * c - y * d, x * d + y * c, e) for x, y, e in q], col)
    e = a + over; M.face([(-e, e, z - .1), (e, e, z - .1), (e, -e, z - .1), (-e, -e, z - .1)], under)


def nishimon(lod):
    """A shrine's western gate at the top of its steps: vermilion, side galleries, lanterns."""
    M = K.Mesh(f'nishimon-{lod}')
    for k in range(9): bx(M, -8, 8, 4 + 0, 9.5 - k * .6, -1.5 if k == 0 else k * .3 - .3, k * .3, ISHI_L if k % 2 else ISHI)
    z = 2.7; bx(M, -15, 15, -5, 4, -2, z, ISHI_D); [bx(M, s * 5.5, s * 14.5, -2, 2, z, z + 3, SHIKKUI) for s in (-1, 1)]; [kawara(M, min(s * 5, s * 14.5), max(s * 5, s * 14.5), -2, 2, z + 3, 1.6, 1.0, lod, lift=.25) for s in (-1, 1)]
    for s in (-1, 1):
        for k in range(5 if lod < 2 else 2): x = s * (6.2 + k * 1.95 * (1 if lod < 2 else 2)); cyl(M, x, 2.1, z, z + 3, .18, SHU, 6); bx(M, x + .25, x + 1.6, 2.0, 2.08, z + .8, z + 2.3, DO)
    posts(M, (-4.6, -1.7, 1.7, 4.6), (-2.6, 2.6), z, z + 5.4, .3, SHU, seg(lod, 9, 6, 4)); bx(M, -4.9, 4.9, 2.4, 2.8, z + 4.6, z + 5.2, SHU); [bx(M, s * 1.7, s * 4.6, 2.3, 2.5, z + .3, z + 4.4, SHIKKUI) for s in (-1, 1)]; [bx(M, s * 1.9, s * 4.4, 2.5, 2.56, z + .6, z + 3.6, DO) for s in (-1, 1)]
    bx(M, -5, 5, -3.1, 3.1, z + 5.4, z + 5.8, SHU_D); kawara(M, -4.8, 4.8, -2.8, 2.8, z + 5.8, 3.8, 1.9, lod, lift=.7, under=SHU, gcol=SHU_D); [lantern(x, 2.95, z + 3.5, .42, '#ffe6b4', lod, M) for x in (-.95, .95)]; return M


def niomon(lod):
    """A grand temple gate in bare weathered timber: two storeys, five bays, great tiled roof."""
    M = K.Mesh(f'niomon-{lod}'); X, Y, T = 11, 4.4, '#7a5f48'; bx(M, -X - 2, X + 2, -Y - 2, Y + 4, -2, 1.2, ISHI_L); [bx(M, -5, 5, Y + 2 + k * .5, Y + 6 - k * .0, -1, 1.0 - k * .22, ISHI) for k in range(4)]
    posts(M, [-X + k * 4.4 for k in range(6)], (-Y, 0, Y), 1.2, 8.2, .42, T, seg(lod, 10, 7, 5)); [bx(M, s * 6.6, s * X, -.15, Y - .4, 1.2, 7, '#c9b592') for s in (-1, 1)]; [bx(M, s * 6.9, s * (X - .3), Y - .4, Y - .34, 1.8, 6, KI_D) for s in (-1, 1)]
    for z in (3, 7.0, 8.0): bx(M, -X - .4, X + .4, Y - .22, Y + .22, z if z > 4 else 7.5, (z if z > 4 else 7.5) + .45, T)
    bx(M, -X - 1.4, X + 1.4, -Y - 1.4, Y + 1.4, 8.4, 8.8, KI)
    for s in (-1, 1): bx(M, -X - 1.4, X + 1.4, s * (Y + 1.25), s * (Y + 1.4), 9.6, 9.8, T); [bx(M, -X - 1.3 + k * (2 * X + 2.6) / 16 - .06, -X - 1.3 + k * (2 * X + 2.6) / 16 + .06, s * (Y + 1.27), s * (Y + 1.38), 8.8, 9.7, T) for k in range(17 if lod < 2 else 0)]
    bx(M, -X + .8, X - .8, -Y + .8, Y - .8, 8.8, 13, '#d9c9aa'); posts(M, [-X + .8 + k * (2 * X - 1.6) / 5 for k in range(6)], (-Y + .8, Y - .8), 8.8, 13, .32, T, seg(lod, 8, 6, 4)); [bx(M, -X + 2 + k * 4.08 - .9, -X + 2 + k * 4.08 + 1.4, Y - .8, Y - .72, 9.1, 12, KI_D) for k in range(5)]
    for t, o in ((12.6, .5), (13.1, 1.1)): bx(M, -X + .8 - o, X - .8 + o, -Y + .8 - o, Y - .8 + o, t, t + .45, T)
    kawara(M, -X + .8, X - .8, -Y + .8, Y - .8, 13.6, 6.2, 3.4, lod, lift=1.1, under=T, gcol='#cbb894'); return M


def kinkaku(lod):
    """The golden pavilion: a plain timber ground floor, two storeys in gold leaf, shingled roofs, a phoenix; its pond at the foot."""
    M = K.Mesh(f'kinkaku-{lod}'); n = seg(lod, 22, 14, 8); SH = '#6a5a4c'
    M.face([(math.cos(k / n * math.tau) * 34, 14 + math.sin(k / n * math.tau) * 24, .12) for k in range(n)], '#4f7468'); cyl(M, 0, 14, -2, .1, 35.5, '#7f8a5a', n, 34.4)
    for x, y, s in ((-16, 22, 3), (9, 26, 2.2), (20, 12, 2.6)): dome(M, x, y, 0, [(s, 0), (s * .8, .5), (s * .2, .8)], '#7d9350', 8); cyl(M, x, y, .6, 2.8, .12, KI, 4); dome(M, x, y, 2.2, [(1.6, 0), (1.3, .6), (.2, 1.1)], '#4a6d40', 7)
    bx(M, -7, 7, -5.5, 5.5, -1, .7, ISHI); bx(M, -6, 6, -4.4, 4.4, .7, 4.2, SHIKKUI); posts(M, [-6 + k * 2.4 for k in range(6)], (-4.6, 5.2), .7, 4.2, .15, KI_D, 5); bx(M, -6.6, 6.6, 4.4, 5.6, .7, .95, KI_D); bx(M, -5.6, 5.6, 4.4, 4.46, 1, 3.4, KI)
    for z, X, Y, h in ((4.3, 6, 4.4, 3.4), (9.3, 3.4, 3.4, 3.2)):
        bx(M, -X - 1.1, X + 1.1, -Y - 1.1, Y + 1.1, z, z + .25, KIN_D); bx(M, -X, X, -Y, Y, z, z + h, KIN, skip=('b',))
        for s in (-1, 1): bx(M, -X - 1.1, X + 1.1, s * (Y + 1), s * (Y + 1.08), z + .8, z + .92, KIN_D); bx(M, s * (X + 1), s * (X + 1.08), -Y - 1.1, Y + 1.1, z + .8, z + .92, KIN_D)
        m = 5 if z < 6 else 3; [bx(M, -X + (k + .5) * 2 * X / m - .55, -X + (k + .5) * 2 * X / m + .55, Y, Y + .05, z + .9, z + 2.6, KIN_D) for k in range(m)]
    kawara(M, -6, 6, -4.4, 4.4, 7.6, 1.9, 2.2, lod, SH, .6, 'yosemune', KIN_D, ridge=SH); kawara(M, -3.4, 3.4, -3.4, 3.4, 12.4, 3, 2.1, lod, SH, .7, 'hogyo', KIN_D); cyl(M, 0, 0, 15.3, 15.7, .35, KIN, 6); bx(M, -.1, .1, -.3, .4, 15.7, 16.4, KIN); [M.face(q, KIN) for q in ([(.1, 0, 16.1), (.9, -.2, 16.8), (.1, -.3, 16.3)], [(-.1, -.3, 16.3), (-.9, -.2, 16.8), (-.1, 0, 16.1)])]; return M


def takegaki(lod):
    """Six metres of bamboo and brushwood fence, the grove's path edge."""
    M = K.Mesh(f'takegaki-{lod}'); n = 38 if lod == 0 else 13 if lod == 1 else 5; R = random.Random(3)
    for k in range(n): x = -3 + (k + .5) * 6 / n; w = 3 / n * .96; bx(M, x - w, x + w, -.05, .05 + (k % 2) * .03, -.2, 1.75 + R.uniform(-.06, .06), R.choice((TAKE, TAKE_D, '#a3935a', '#c4b678')))
    for z in (.45, 1.0, 1.55): bar(M, (-3, .12, z), (3, .12, z), .045, '#c9bb80', 5)
    return M


def tsuiji(lod):
    """Six metres of a palace's earthen wall: ochre with five white lines, a stone gutter, a tiled cap."""
    M = K.Mesh(f'tsuiji-{lod}'); bx(M, -3, 3, -.7, .7, -1.2, .7, ISHI); bx(M, -3, 3, -.5, .5, .7, 3.4, '#d9bd88', skip=('b',)); [bx(M, -3, 3, .5, .52, .95 + k * .48, 1.03 + k * .48, WHITE) for k in range(5 if lod < 2 else 2)]
    for s in (-1, 1): q = [(-3, s * 1.0, 3.35), (3, s * 1.0, 3.35), (3, 0, 4.15), (-3, 0, 4.15)]; M.face(q if s < 0 else q[::-1], KAWARA); M.face(q[::-1] if s < 0 else q, KI_D)
    bar(M, (-3, 0, 4.2), (3, 0, 4.2), .16, KAWARA_D, 5); [bar(M, (x, 1.0, 3.38), (x, 0, 4.2), .05, KAWARA_D, 3) for x in [-2.75 + k * .5 for k in range(12)] if lod == 0]; return M


def randen(lod):
    """A one-car city tram, plum over cream."""
    M = K.Mesh(f'randen-{lod}'); w, L, c, d = 1.2, 7, '#6a3f5f', '#e9e0c8'
    bx(M, -w, w, -L, L, .7, 1.6, c); bx(M, -w + .02, w - .02, -L + .05, L - .05, 1.6, 2.7, GLASS); bx(M, -w, w, -L, L, 2.7, 3.2, d); bx(M, -w + .2, w - .2, -L + .5, L - .5, 3.2, 3.5, '#b5b2aa'); bx(M, -.9, .9, -L + 1, L - 1, .25, .7, DARK); glow(-w + .01, w - .01, -L + .4, L - .4, 2.45, 2.58, '#d9c08a')
    for k in range(9 if lod < 2 else 3): y = -L + .06 + k * (2 * L - .12) / (8 if lod < 2 else 2); [bx(M, s * w - .03, s * w + .01, y - .12, y + .12, 1.6, 2.7, d) for s in (-1, 1)]
    for e in (-1, 1): [bx(M, x - .05, x + .05, e * L - .04, e * L + .03, 1.6, 2.7, d) for x in (-.45, .45)]; cyl(M, 0, e * L, 2.8, 3.05, .13, '#f4efd8', 6)
    for a, b in (((0, -1, 3.5), (0, .6, 4.3)), ((0, .6, 4.3), (0, -.6, 5.0))): bar(M, a, b, .05, DARK, 4)
    bar(M, (-.8, -.6, 5.0), (.8, -.6, 5.0), .05, DARK, 4); return M


def jinrikisha(lod):
    M = K.Mesh(f'jinrikisha-{lod}')
    for s in (-1, 1): wheel(M, s * .62, 0, .62, .6, DARK, seg(lod, 16, 10, 7), .035); [bar(M, (s * .62, 0, .62), (s * .62, math.cos(a) * .58, .62 + math.sin(a) * .58), .015, '#8a7a5a', 3) for a in [k / 8 * math.tau for k in range(8)] if lod < 2]; bar(M, (s * .45, .3, .7), (s * .4, 2.3, .8), .03, SUMI, 4)
    bar(M, (-.4, 2.3, .8), (.4, 2.3, .8), .03, SUMI, 4); bx(M, -.5, .5, -.5, .35, .75, .9, SUMI); bx(M, -.5, .5, -.5, -.4, .9, 1.5, '#a82a2e'); bx(M, -.45, .45, -.4, .3, .9, 1.05, '#c8343a'); P = [(-.65, 1.5), (-.5, 2.0), (-.05, 2.2), (.4, 2.05)]
    for (a, b), (c, d) in zip(P, P[1:]): q = [(-.55, a, b), (.55, a, b), (.55, c, d), (-.55, c, d)]; M.face(q, '#2a2530'); M.face(q[::-1], '#a82a2e')
    person(M, 0, 2.0, 0, '#2a3558', sit=False); cyl(M, 0, 2.0, 1.95, 2.12, .36, '#d9c48a', 8, .03); return M


def chaya(lod):
    """A tea terrace: red felt benches, a great paper umbrella, a sweet-shop curtain."""
    M = K.Mesh(f'chaya-{lod}'); umbrella(M, -.2, 0, 2.9, 1.9, ('#c8343a', '#b82c32'), lod, 12)
    for x, y in ((-1.7, .5), (1.5, .6), (-.1, -1.1)): bx(M, x - .85, x + .85, y - .4, y + .4, .34, .44, '#c8343a'); [bx(M, x + a - .05, x + a + .05, y - .35, y + .35, 0, .34, KI_D) for a in (-.7, .7)]
    if lod < 2: person(M, -1.9, .5, .3, '#5f7fa8'); person(M, 1.3, .6, .3, '#d98aa0'); person(M, 1.9, .6, .3, '#e9e0cc'); [cyl(M, x, .5, .44, .54, .05, '#6f8a5a', 5) for x in (-1.3, 1.6)]
    return M


def machi(lod, w=6.2, floors=2, wall='#c9b48c', noren='#2a3a5f', boards=False):
    """A timber town house: lattice front, a split curtain, low eaves, bamboo blinds above, a tiled roof along the street."""
    M = K.Mesh(f'machi-{lod}'); X, Y = w / 2, 6; z1 = 2.9; H = 5.4 if floors == 2 else 3.2
    bx(M, -X, X, -Y, Y, -1, H, wall if not boards else '#5f4836', skip=('b',)); bx(M, -X - .02, X + .02, Y, Y + .04, -1, z1, KI_D, skip=('b',)); bx(M, -X, X, Y + .03, Y + .1, 0, .35, ISHI)
    lattice(M, -X + .25, -.75, Y + .05, .5, 2.35, lod); lattice(M, 1.15, X - .2, Y + .05, .5, 2.35, lod); bx(M, -.6, 1.0, Y + .04, Y + .06, 0, 2.2, '#2a211a'); glow(-.5, .9, Y + .06, Y + .065, .1, 1.5, '#a8733a', skip=('s', 'e', 'w', 't', 'b'))
    for k in range(4): x = -.58 + k * .4; bx(M, x, x + .36, Y + .25, Y + .28, 1.45, 2.2, noren)
    q = [(-X - .1, Y + 1.15, 2.55), (X + .1, Y + 1.15, 2.55), (X + .1, Y, 3.1), (-X - .1, Y, 3.1)]; M.face(q[::-1], KAWARA); M.face(q, KI_D)
    if floors == 2:
        for k in range(int(w / 1.5)): x = -X + .5 + k * (w - 1) / max(1, int(w / 1.5) - 1) if int(w / 1.5) > 1 else 0; bx(M, x - .5, x + .5, Y, Y + .05, 3.5, 4.9, '#b59a64' if k % 2 else KI_D); lod < 2 and bx(M, x - .54, x + .54, Y + .05, Y + .09, 3.42, 3.5, KI_D)
        bx(M, -X, X, Y + .05, Y + .12, 3.25, 3.4, KI_D)
    gable(M, -X, X, -Y, Y, H, 2.5, .75, KAWARA, wall, along='x'); bar(M, (-X - .7, 0, H + 2.65), (X + .7, 0, H + 2.65), .18, KAWARA_D, 5); lantern(-.9, Y + .75, 1.75, .2, '#ffd9a0', lod, M); [cyl(M, x, Y + .45, 0, .4, .17, '#4f5f6a', 6) or dome(M, x, Y + .45, .35, [(.2, 0), (.28, .25), (.05, .5)], '#5f8440', 6) for x in (1.6, X - .3) if lod < 2]; return M


def machib(lod): M = machi(lod, 5.2, 2, '#e6dcc6', '#7a2a2e', True); M.name = f'machib-{lod}'; return M
def machic(lod): M = machi(lod, 7.4, 1, '#d8c6a4', '#3f5a44'); M.name = f'machic-{lod}'; return M


def togetsu(lod):
    """Six metres of the old bridge's timber rail on its beam."""
    M = K.Mesh(f'togetsu-{lod}'); bx(M, -3, 3, -.25, .2, -1.0, .12, KI); [bx(M, x - .1, x + .1, -.1, .1, .1, 1.15, KI) for x in (-3, -1, 1)]; [bx(M, -3, 3, -.06, .06, z, z + .13, KI_L) for z in (.5, .95)]; [cyl(M, x, 0, 1.15, 1.22, .13, KI_D, 4) for x in (-3, -1, 1)]; return M


def yakata(lod):
    """A roofed pleasure boat with red lanterns."""
    M = K.Mesh(f'yakata-{lod}'); P = [(-5, .7, .9), (-3.6, 1.0, .55), (0, 1.1, .5), (3.6, .95, .55), (5.4, .25, 1.0)]
    for (a, b, c), (a2, b2, c2) in zip(P, P[1:]): [M.face((lambda q: q if s < 0 else q[::-1])([(s * b, a, c), (s * b * .7, a, -.1), (s * b2 * .7, a2, -.1), (s * b2, a2, c2)]), KI) for s in (-1, 1)]; M.quad((-b * .95, a, .35), (b * .95, a, .35), (b2 * .95, a2, .35), (-b2 * .95, a2, .35), KI_L)
    posts(M, (-.9, .9), (-3, -1, 1, 3), .4, 2.1, .05, KI_D, 4); P = [(-1.2, 2.05), (-.6, 2.35), (0, 2.45), (.6, 2.35), (1.2, 2.05)]
    for (a, b), (c, d) in zip(P, P[1:]): q = [(a, -3.4, b), (c, -3.4, d), (c, 3.4, d), (a, 3.4, b)]; M.face(q, '#c9b98a'); M.face(q[::-1], KI_D)
    for y in (-2, 0, 2): [lantern(s * 1.05, y, 1.5, .15, '#ff8a5a', lod, M) for s in (-1, 1)]; person(M, -.3, y + .4, .4, ('#5f7fa8', '#c8505a', '#e9e0cc')[y // 2 + 1]) if lod < 2 else None
    return M


# ------------------------------------------------------------------ Mount Fuji
def komitake(lod):
    """A small red shrine hall on its stone terrace, offering box, bell rope."""
    M = K.Mesh(f'komitake-{lod}'); bx(M, -6, 6, -5, 5, -2, .9, ISHI); [bx(M, -2, 2, 5, 6.4 - k * .4, -1, .25 + k * .22, ISHI_L) for k in range(3)]; bx(M, -4.2, 4.2, -3.6, 2.4, .9, 4.3, SHIKKUI); posts(M, (-4.2, -1.4, 1.4, 4.2), (-3.6, 2.4, 4.2), .9, 4.3, .18, SHU, 6); [bx(M, x - 1.1, x + 1.1, 2.4, 2.48, 1.1, 3.6, SHU_D) for x in (-2.8, 0, 2.8)]
    bx(M, -4.6, 4.6, 4.0, 4.4, 3.9, 4.3, SHU); kawara(M, -4.2, 4.2, -3.6, 4.2, 4.3, 3.3, 1.4, lod, '#6f8f84', .6, gcol=SHU_D, under=SHU, ridge=DO); bx(M, -.9, .9, 4.6, 5.2, .9, 1.6, KI); bar(M, (0, 4.5, 3.9), (0, 4.5, 1.7), .07, '#d9c48a', 5); [lantern(x, 4.6, 2.9, .26, '#ffd9a0', lod, M) for x in (-2.8, 2.8)]; return M


# ---- the mountain's own pieces [route polish, deep pass, 18 Dec 2026]
CREAM, CREAM_D, BENI, BENI_D, SUGIITA, SUGIITA_D, CONC, CONC_D, CONC_L = '#efe6d2', '#d8ccb4', '#8f4636', '#733628', '#7a5a42', '#5c4230', '#a9a69c', '#8d8a82', '#bdbab0'
LAVA, MOSS, SNOW, SNOW_D = ('#4a4342', '#564b48', '#3f3938', '#5f5450'), ('#6f8a44', '#7f9a50', '#5f7a3c'), '#f3f6fa', '#d5d9de'


def rock(M, x, y, r, h, R, n, sides=LAVA, top=None, z=0.):
    """One angular block: three uneven rings and a cap, `top` colours (moss, snow) on what faces the sky."""
    a0 = R.uniform(0, 6); U = [R.uniform(.78, 1.18) for _ in range(n)]; tilt, ta = R.uniform(0, .3), R.uniform(0, 6)
    P = []
    for q, f in ((-.5, 1.0), (.42, 1.02), (.86, .7)):
        P.append([(x + math.cos(a0 + k / n * math.tau) * r * U[k] * f, y + math.sin(a0 + k / n * math.tau) * r * U[k] * f, z + (h * q * (1 + tilt * math.cos(a0 + k / n * math.tau - ta)) if q > 0 else -.6)) for k in range(n)])
    for i in range(2):
        for k in range(n): j = (k + 1) % n; M.quad(P[i][k], P[i][j], P[i + 1][j], P[i + 1][k], R.choice(top) if top and i == 1 and R.random() < .75 else R.choice(sides))
    c = (x, y, z + h)
    for k in range(n): M.face([P[2][k], P[2][(k + 1) % n], c], R.choice(top) if top else R.choice(sides))


def yogan(lod):
    """Old lava beside the road: broken black and brown blocks, a little moss."""
    M = K.Mesh(f'yogan-{lod}'); R = random.Random(14); n = seg(lod, 7, 6, 5)
    for k in range((11, 8, 3)[lod]):
        a = R.uniform(0, math.tau); d = R.uniform(0, 3.2); s = R.uniform(.45, 1.35) * (1.25 - d / 5); rock(M, math.cos(a) * d * 1.3, math.sin(a) * d * .8, s, s * R.uniform(.7, 1.15), R, n, top=MOSS[2:] if k % 4 == 1 else None)
    return M


def kokeiwa(lod):
    """The Kenmarubi lava flow under its red pines: a low ridge of blocks deep in moss, a young pine in a crack."""
    M = K.Mesh(f'kokeiwa-{lod}'); R = random.Random(21); n = seg(lod, 8, 6, 5)
    for k in range(13 if lod < 2 else 5):
        x = R.uniform(-4.4, 4.4); y = R.uniform(-1.6, 1.2); s = R.uniform(.7, 1.7) * (1.15 - abs(x) / 8); rock(M, x, y, s, s * R.uniform(.55, .95), R, n, top=MOSS)
    if lod < 2:
        for x, y, h in ((-2.2, -.6, 2.3), (1.9, -.9, 1.7)):
            bar(M, (x, y, .4), (x + .1, y, h), .05, '#8a5a40', 4)
            for j in range(3): cyl(M, x + .05 * j, y, h * .45 + j * h * .22, h * .72 + j * h * .24, .62 - j * .16, ('#3f6a3c', '#4a7844')[j % 2], 6, .03)
    return M


def zansetsu(lod):
    """April's last snow in the ditch at the foot of the bank: a long soft heap, grit along its edge."""
    M = K.Mesh(f'zansetsu-{lod}'); R = random.Random(33); n = (14, 10, 7)[lod]; U = [R.uniform(.8, 1.15) for _ in range(n)]; a = [k / n * math.tau for k in range(n)]
    P = [[(math.cos(a[k]) * 3.7 * U[k] * f, math.sin(a[k]) * 1.15 * U[k] * f - (1 - f) * .35, z * (1 + .25 * math.sin(a[k] * 3)) if z > 0 else z) for k in range(n)] for f, z in ((1.12, -.9), (1.0, .1), (.84, .4), (.5, .62))]
    for i, c in enumerate((('#b5b0aa', '#a8a39d'), (SNOW_D, '#c9cbce'), (SNOW, '#e9eef4'))):
        for k in range(n): j = (k + 1) % n; M.quad(P[i][k], P[i][j], P[i + 1][j], P[i + 1][k], c[k % 2])
    for k in range(n): M.face([P[3][k], P[3][(k + 1) % n], (.2, -.2, .68)], SNOW)
    return M


def fujimark(M, x, y, z, s):
    """The cone and its snow cap, as a sign's emblem on a face toward +Y."""
    M.face([(x + 1.5 * s, y, z), (x - 1.5 * s, y, z), (x - .35 * s, y, z + s), (x + .35 * s, y, z + s)], '#3f5f94')
    M.face([(x + .72 * s, y + .012, z + .68 * s), (x + .3 * s, y + .012, z + .56 * s), (x, y + .012, z + .7 * s), (x - .3 * s, y + .012, z + .56 * s), (x - .72 * s, y + .012, z + .68 * s), (x - .35 * s, y + .012, z + s), (x + .35 * s, y + .012, z + s)], WHITE)


KANJI = {   # strokes in a unit square (u to the reader's right, v up)
    '五': [(.08, .95, .92, .95), (.2, .55, .8, .55), (.04, .05, .96, .05), (.46, .95, .34, .05), (.8, .55, .74, .05)],
    '合': [(.5, 1, .04, .58), (.5, 1, .96, .58), (.3, .58, .7, .58), (.2, .4, .8, .4), (.2, .4, .2, 0), (.8, .4, .8, 0), (.2, .02, .8, .02)],
    '目': [(.2, 1, .2, 0), (.8, 1, .8, 0), (.2, .97, .8, .97), (.2, .66, .8, .66), (.2, .34, .8, .34), (.2, .03, .8, .03)],
    '大': [(.05, .66, .95, .66), (.5, 1, .46, .5), (.46, .5, .06, 0), (.5, .58, .94, 0)],
    '沢': [(.05, .95, .18, .82), (.02, .64, .15, .52), (.04, .04, .22, .36), (.36, .93, .9, .93), (.9, .93, .9, .6), (.36, .6, .9, .6), (.38, .93, .34, .4), (.34, .4, .22, 0), (.6, .6, .98, 0)]}


def kanji(M, text, x, y, z, s, col, w=.075):
    """Characters on a face toward +Y, read from the front; x: where the first begins (the reader's left is +x)."""
    for k, ch in enumerate(text):
        for a, b, c, d in KANJI[ch]: X = lambda u: x - (k * 1.2 + u) * s; bar(M, (X(a), y, z + b * s), (X(c), y, z + d * s), w * s, col, 4)


def ryokinjo(lod):
    """The Subaru Line's toll gate: one long green roof over the whole road, booths on their islands, a lane outside each, the signal lamps over them.
    Stands across the road: x across it, +Y the way the rider looks at its back, so both faces carry the sign."""
    M = K.Mesh(f'ryokinjo-{lod}'); g, gd = '#4f7560', '#3a594a'
    for s in (-1, 1):
        bx(M, s * 5.0, s * 7.6, -7.5, 7.5, -.6, .22, CONC_L); bx(M, s * 5.0, s * 7.6, -7.6, -7.5, -.3, .23, '#e2b02e')
        bx(M, s * 5.35, s * 7.25, -1.9, 1.9, .22, 1.15, CREAM); bx(M, s * 5.4, s * 7.2, -1.85, 1.85, 1.15, 2.35, GLASS); bx(M, s * 5.3, s * 7.3, -1.95, 1.95, 2.35, 2.75, CREAM)
        for y in (-1.88, 0, 1.88): bx(M, s * 5.34, s * 5.44, y - .06, y + .06, 1.15, 2.35, CREAM_D); bx(M, s * 7.16, s * 7.26, y - .06, y + .06, 1.15, 2.35, CREAM_D)
        glow(s * 5.5, s * 7.1, -1.7, 1.7, 2.25, 2.34, LAMP_W)
        for y in (-3.4, 3.4): bx(M, s * 6.1, s * 6.5, y - .2, y + .2, .2, 5.2, CONC); cyl(M, s * 6.3, y * 1.75, .2, 1.15, .13, '#e2862e', 7); bx(M, s * 11.5, s * 11.9, y - .2, y + .2, -1, 5.2, CONC)
        bx(M, s * 10.9, s * 12.5, -5, 5, -1, .2, CONC_L)
        for k in range(7): a, b = .0 + k * .55, .55 + k * .55; bar(M, (s * 7.5, 2.6 + a * .12, 1.0 + a * .99), (s * 7.5, 2.6 + b * .12, 1.0 + b * .99), .05, ('#c8343a', WHITE)[k % 2], 4)     # the barrier, up
        bx(M, s * 7.35, s * 7.65, 2.4, 2.8, .2, 1.2, '#e2b02e')
        for sy in (-1, 1): bx(M, s * 8.6, s * 9.6, sy * 4.75, sy * 4.9, 4.35, 4.95, DARK); glow(s * 8.85, s * 9.35, sy * 4.9, sy * 4.92, 4.45, 4.85, '#4fe08a')
    bx(M, -13.2, 13.2, -4.8, 4.8, 5.2, 5.45, CONC_L); bx(M, -13.5, 13.5, -5.1, 5.1, 5.45, 6.15, gd)
    for sy in (-1, 1): bx(M, -13.5, 13.5, sy * 5.1, sy * 5.16, 5.55, 5.7, '#e9e4d4')
    hip(M, -13.5, 13.5, -5.1, 5.1, 6.15, 1.7, .55, g)
    if lod < 2: [bar(M, (x, sy * 5.6, 6.2), (x * .86, sy * .5, 7.75), .05, gd, 3) for x in range(-12, 13, 3) for sy in (-1, 1)]
    for sy in (-1, 1):                                                          # the sign: the cone, white on green
        bx(M, -4.6, 4.6, sy * 5.2, sy * 5.45, 5.5, 7.5, '#2f5f4a'); bx(M, -4.4, 4.4, sy * 5.45, sy * 5.48, 5.6, 7.4, '#e9e4d4'); bx(M, -4.25, 4.25, sy * 5.48, sy * 5.5, 5.75, 7.25, '#2f5f4a')
    T = K.Mesh('t'); fujimark(T, 0, 5.52, 5.85, 1.25)
    for f, c in zip(T.f, T.c): P = [T.v[i] for i in f]; M.face(P, c); M.face([(-x, -y, z) for x, y, z in P], c)
    for x in (-9.2, 0, 9.2): glow(x - 1.1, x + 1.1, -2.6, -2.2, 5.12, 5.19, LAMP_W); glow(x - 1.1, x + 1.1, 2.2, 2.6, 5.12, 5.19, LAMP_W)
    return M


def sekkaku(lod):
    """Eight metres of avalanche gallery (the road runs along x, its valley side +Y): a concrete wall against the mountain, ribs, a slab sloping out over the
    road, square columns and a parapet toward the view; old snow and scoria lie on the roof."""
    M = K.Mesh(f'sekkaku-{lod}'); L = 4.06; zi, zo = 6.3, 5.3; Z = lambda y: zi + (zo - zi) * (y + 5.2) / 11.2
    bx(M, -L, L, -5.9, -5.0, -1.5, zi, CONC, skip=('b',)); bx(M, -L, L, -5.0, -4.82, -.2, .9, CONC_D)
    M.quad((-L, -5.2, Z(-5.2)), (-L, 6.0, zo), (L, 6.0, zo), (L, -5.2, Z(-5.2)), '#5f5d59')                    # its underside
    M.quad((-L, -5.9, zi + .75), (L, -5.9, zi + .75), (L, 6.0, zo + .6), (-L, 6.0, zo + .6), CONC); bx(M, -L, L, 6.0, 6.25, zo - .5, zo + 1.0, CONC_L)
    for s in (-1, 1): q = [(s * L, -5.9, zi), (s * L, 6.0, zo), (s * L, 6.0, zo + .6), (s * L, -5.9, zi + .75)]; M.face(q if s > 0 else q[::-1], CONC_L)
    for x in (-2.0, 2.0):
        bx(M, x - .32, x + .32, 5.15, 5.85, -3, zo, CONC_L, skip=('b',)); q = [(x - .28, -5.0, Z(-5) - .55), (x - .28, 5.2, Z(5.2) - .45)]
        M.quad((x - .28, 5.2, Z(5.2) - .45), (x + .28, 5.2, Z(5.2) - .45), (x + .28, -5.0, Z(-5) - .55), (x - .28, -5.0, Z(-5) - .55), '#676560')
        for e, o in ((x - .28, 0), (x + .28, 1)): q = [(e, 5.2, Z(5.2) - .45), (e, -5.0, Z(-5) - .55), (e, -5.0, Z(-5)), (e, 5.2, Z(5.2))]; M.face(q[::-1] if o else q, CONC)
        M.quad((x - .3, -4.99, Z(-5) - 2.2), (x + .3, -4.99, Z(-5) - 2.2), (x + .3, -4.0, Z(-4) - .5), (x - .3, -4.0, Z(-4) - .5), CONC_D)
    bx(M, -L, L, 5.3, 5.7, -2, .55, CONC_L, skip=('b',))
    # the bank laid back on the roof, then the snow that came down with it
    b1, b2 = (-13, zi + .9), (-19, 1.2); M.quad((-L, *b1), (L, *b1), (L, -5.9, zi + .74), (-L, -5.9, zi + .74), '#6a5a52'); M.quad((-L, *b2), (L, *b2), (L, *b1), (-L, *b1), '#5f5049')
    for s in (-1, 1): q = [(s * L, -5.9, zi + .74), (s * L, *b1), (s * L, *b2), (s * L, -19, -3), (s * L, -5.9, -3)]; M.face(q if s < 0 else q[::-1], '#64554d')
    R = random.Random(5)
    if lod < 2:
        n = 6
        for k in range(n):
            x0, x1 = -L + k * 2 * L / n, -L + (k + 1) * 2 * L / n; w0, w1 = 2.6 + 1.1 * math.sin(k * 1.047), 2.6 + 1.1 * math.sin((k + 1) * 1.047); e = lambda w: zo + .6 + (6 - w) / 11.9 * (zi + .15 - zo)
            M.quad((x0, -12.8, zi + .95), (x1, -12.8, zi + .95), (x1, -7, zi + 1.75), (x0, -7, zi + 1.75), SNOW); M.quad((x0, -7, zi + 1.75), (x1, -7, zi + 1.75), (x1, w1, e(w1) + .08), (x0, w0, e(w0) + .08), (SNOW, '#e6ebf1')[k % 2])
    else: M.quad((-L, -12.8, zi + .95), (L, -12.8, zi + .95), (L, -7, zi + 1.75), (-L, -7, zi + 1.75), SNOW); M.quad((-L, -7, zi + 1.75), (L, -7, zi + 1.75), (L, 2.4, zo + 1.0), (-L, 2.4, zo + 1.0), SNOW)
    return M


def sekkakumon(lod):
    """The gallery's end: wing walls stepping down, a striped edge, a snow drift against the mountain side. x along the road, outward +X."""
    M = K.Mesh(f'sekkakumon-{lod}')
    for k, h in enumerate((6.9, 5.4, 3.9, 2.4)): bx(M, k * 1.5, k * 1.5 + 1.5, -6.6, -5.1, -1.5, h, (CONC, CONC_L)[k % 2])
    bx(M, -.1, .25, -5.9, 6.25, 5.15, 6.95, CONC_L); bx(M, -.1, .3, 5.0, 6.1, -3, 5.2, CONC_L)
    for k in range(9): bx(M, .3, .33, 5.0, 6.1, .2 + k * .45, .42 + k * .45, ('#e2b02e', DARK)[k % 2]) if k < 8 else None
    for k in range(5 if lod < 2 else 2): rock(M, 1.2 + k * 1.2, -7.4 - (k % 2), 1.5 - k * .12, 2.2 - k * .3, random.Random(k), 6, (SNOW_D, SNOW), (SNOW,))
    return M


def sekkakuiri(lod):
    """The other end (the way in): the same, outward -X."""
    T = sekkakumon(lod); M = K.Mesh(f'sekkakuiri-{lod}'); [M.face([(-x, y, z) for x, y, z in (T.v[i] for i in f)][::-1], c) for f, c in zip(T.f, T.c)]; return M


def lattice_rail(M, x0, x1, y, z, lod, col=SUGIITA_D, h=1.0):
    bx(M, x0, x1, y - .05, y + .05, z + h - .1, z + h, col); bx(M, x0, x1, y - .04, y + .04, z + .1, z + .2, col)
    n = max(2, int((x1 - x0) / (.62 if lod == 0 else 2.6))) if lod < 2 else 0
    for k in range(n + 1 if n else 0): x = x0 + (x1 - x0) * k / n; bx(M, x - .045, x + .045, y - .03, y + .03, z + .2, z + h - .1, col, skip=('t', 'b'))


def flowers(M, x0, x1, y, z, seed):
    bx(M, x0, x1, y, y + .28, z, z + .25, KI_D); R = random.Random(seed); n = max(2, int((x1 - x0) / .5))
    for k in range(n): cyl(M, x0 + (k + .5) * (x1 - x0) / n, y + .15, z + .2, z + .55, .26, R.choice(('#d8506a', '#f0b8c8', '#e9e0d8', '#c83a4a')), 4, 0)


def shopfront(M, x0, x1, Y, z, lod, noren='#2f4a7a'):
    """A souvenir shop's open front: lit shelves, goods on tables outside, a split curtain over the way in."""
    bx(M, x0, x1, Y, Y + .06, z, z + 2.7, '#8a7556'); glow(x0 + .2, x1 - .2, Y + .07, Y + .08, z + 1.3, z + 2.5, '#e8b468', skip=('s', 'e', 'w', 't', 'b'))
    n = max(2, round((x1 - x0) / 2.6)); R = random.Random(int(x0 * 7) + 90)
    for k in range(n + 1): x = x0 + (x1 - x0) * k / n; bx(M, x - .11, x + .11, Y, Y + .2, z, z + 2.8, SUGIITA_D)
    if lod: return
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n + .3, x0 + (x1 - x0) * (k + 1) / n - .3
        if k % 3 == 1: [bx(M, a + j * (b - a) / 4 + .04, a + (j + 1) * (b - a) / 4 - .04, Y + .2, Y + .23, z + 1.75, z + 2.6, noren) for j in range(4)]; continue
        bx(M, a, b, Y + .25, Y + 1.0, z, z + .8, KI_L)
        for j in range(5 if lod == 0 else 2): w = (b - a) / (5 if lod == 0 else 2); bx(M, a + j * w + .03, a + (j + 1) * w - .03, Y + .3, Y + .95, z + .8, z + .95 + R.uniform(0, .25), R.choice(('#c8343a', '#e2a82e', '#f2efe6', '#5f8a6a', '#3f6fa8', '#e9a3b8')))


def lodge(M, x0, x1, y0, y1, levels, rise, lod, wall=CREAM, roof=BENI, trim=SUGIITA, over=1.3, fh=3.2, cross=None, balcony=(), seed=1):
    """A mountain lodge on its lava-stone foot: shop below, windowed floors with timber galleries, a deep roof along x, and a cross gable (from, to)."""
    H = 3.4 + (levels - 1) * fh; bx(M, x0, x1, y0, y1, 0, H, wall, skip=('b', 't')); bx(M, x0 - .12, x1 + .12, y0 - .12, y1 + .12, -2.5, .35, LAVA[1], skip=('b',)); gable(M, x0, x1, y0, y1, H, rise, over, roof, wall, along='x')
    shopfront(M, x0 + .6, x1 - .6, y1, .35, lod); bx(M, x0 - .3, x1 + .3, y1, y1 + 1.7, 3.2, 3.36, BENI_D)
    for s in (x0, x1): bx(M, s - .14, s + .14, y1 - .1, y1 + .14, .3, H, trim)
    n = max(2, round((x1 - x0) / 3.1))
    for v in range(1, levels):
        z = 3.4 + (v - 1) * fh; bx(M, x0, x1, y1, y1 + .1, z - .12, z + .16, trim)
        for k in range(n): window(M, x0 + (k + .5) * (x1 - x0) / n, y1, z + 1.0, 1.6, 1.45, lod, None, trim) if lod < 2 else bx(M, x0 + (k + .5) * (x1 - x0) / n - .8, x0 + (k + .5) * (x1 - x0) / n + .8, y1, y1 + .05, z + 1.0, z + 2.45, GLASS, skip=('b', 's', 't', 'e', 'w'))
        for x, sx in ((x0, -1), (x1, 1)):
            for j in range(3 if lod < 2 else 0): y = y0 + (j + .5) * (y1 - y0) / 3; bx(M, x, x + sx * .06, y - .7, y + .7, z + 1.0, z + 2.4, GLASS)
        if v in balcony: bx(M, x0 + .2, x1 - .2, y1, y1 + 1.25, z - .06, z + .1, trim); lattice_rail(M, x0 + .2, x1 - .2, y1 + 1.2, z, lod); lod == 0 and [flowers(M, x - 1.1, x + 1.1, y1 + 1.24, z + .55, seed + k) for k, x in enumerate([x0 + (k + .5) * (x1 - x0) / n for k in range(0, n, 2)])]
    if cross:
        a, b = cross; Y = y1 + .9; m = (a + b) / 2; bx(M, a, b, y1 - 3, Y, 3.36, H, wall, skip=('b', 't')); gable(M, a, b, y0 + (y1 - y0) * .35, Y, H, (b - a) * .52, over, roof, wall)
        for v in range(1, levels): z = 3.4 + (v - 1) * fh; bx(M, a, b, Y, Y + .1, z - .12, z + .16, trim); [window(M, a + (k + .5) * (b - a) / 3, Y, z + .85, 1.9, 1.75, lod, None, trim) for k in range(3)]; bx(M, a - .1, b + .1, Y, Y + 1.2, z - .06, z + .1, trim); lattice_rail(M, a - .1, b + .1, Y + 1.15, z, lod)
        P = (b - a) * .52
        for s in (-1, 1): bar(M, (m + s * (b - a) / 2, Y + .06, H), (m, Y + .06, H + P), .17, trim, 4); lod < 2 and bar(M, (m + s * (b - a) / 4, Y + .06, H), (m + s * (b - a) / 4, Y + .06, H + P * .5), .1, trim, 4)
        bar(M, (a, Y + .06, H), (b, Y + .06, H), .15, trim, 4); bar(M, (m, Y + .06, H), (m, Y + .06, H + P), .12, trim, 4); window(M, m, Y + .04, H + .7, 1.7, 1.5, lod, None, trim)
    return H


def tsue(M, x, y):
    """A barrel of climbers' staffs, little flags on them: every shop at the Fifth Station has one."""
    cyl(M, x, y, 0, .75, .38, KI_L, 8, .42); R = random.Random(int(x * 9))
    for k in range(7): a = k / 7 * math.tau; bar(M, (x + math.cos(a) * .2, y + math.sin(a) * .2, .5), (x + math.cos(a) * .42, y + math.sin(a) * .42, 1.75), .03, '#d9b98a', 4)
    for k in range(3): a = k * 2.1; q = [(x + math.cos(a) * .4, y + math.sin(a) * .4, 1.72), (x + math.cos(a) * .4 + .34, y + math.sin(a) * .4, 1.66), (x + math.cos(a) * .4, y + math.sin(a) * .4, 1.5)]; c = ('#c8343a', WHITE, '#2f5fa0')[k]; M.face(q, c); M.face(q[::-1], c)


def gogome(lod):
    """The Fifth Station's row: the old rest house with its great gable, the plain timber lookout hall, the shrine-side shop under green copper."""
    M = K.Mesh(f'gogome-{lod}'); lodge(M, -37, -9, -15, 5, 3, 7, lod, cross=(-29.5, -16.5), balcony=(1, 2), seed=3)
    # the lookout hall: three open floors behind upright cedar slats, a flat roof to stand on
    bx(M, -7, 11, -12, 4.5, 0, 10.2, '#59483c', skip=('b',)); bx(M, -7.2, 11.2, -12.2, 4.7, -2.5, .35, LAVA[1], skip=('b',)); shopfront(M, -6.4, 10.4, 4.5, .35, lod, '#8f2f2a')
    for z in (3.5, 6.8, 10.1): bx(M, -7.4, 11.4, 3, 5.9, z, z + .3, CONC_L)
    for z in (3.9, 7.2): bx(M, -6.6, 10.6, 4.5, 4.56, z, z + 2.7, GLASS); glow(-6.3, 10.3, 4.57, 4.6, z + 2.2, z + 2.5, '#ffdca8', skip=('s', 'e', 'w', 't', 'b'))
    for k in range(25 if lod == 0 else 12 if lod == 1 else 6): x = -7.2 + k * 18.4 / (24 if lod == 0 else 11 if lod == 1 else 5); bx(M, x - .09, x + .09, 5.6, 5.85, 3.8, 10.1, '#a9825c', skip=('b', 't'))
    lattice_rail(M, -7.3, 11.3, 5.8, 10.4, lod, '#8a9498'); bx(M, -3, 4, -9, -4, 10.2, 12.8, '#6f5a4a')
    lodge(M, 13.5, 37, -13, 4, 2, 6, lod, wall='#8a6a50', roof='#5f8a78', trim=SUGIITA_D, cross=(20, 29), balcony=(1,), seed=8)
    for x in (-34, -12.5, 2, 16, 34) if not lod else (): tsue(M, x, 7.6)
    for x in (-23, 24.5): bx(M, x - 2.6, x + 2.6, 6.95, 7.1, 3.4, 4.9, '#2f2a28'); kanji(M, '五合目', x + 1.75, 7.12, 3.65, 1.0, '#f2e0b0')
    for k in range(0 if lod else 12): lantern(-35 + k * 6.35, 7.3, 2.45, .2, ('#ff8a5a', LAMP_W)[k % 2], 1, M)
    return M


def unjo(lod):
    """The big guest house across the square: four cream floors, two gabled ends, a board with the station's number and its height."""
    M = K.Mesh(f'unjo-{lod}'); H = lodge(M, -21, 21, -11, 5, 4, 5, lod, roof='#7d4a3c', trim='#8a5a40', balcony=(2,), seed=5); P = []
    for s in (-1, 1):
        a, b = sorted((s * 11.5, s * 20)); m = (a + b) / 2; Y = 6.6; bx(M, a, b, 0, Y, 3.36, H + .4, CREAM, skip=('b', 't')); bx(M, a, b, 5, Y, 3.2, 3.5, SUGIITA); gable(M, a, b, -3, Y, H + .4, 5.2, 1.1, '#7d4a3c', CREAM)
        for v in range(3): z = 3.4 + v * 3.2; [window(M, m + o, Y, z + .9, 1.7, 1.6, lod, None, '#8a5a40') for o in (-2, 2)]; bx(M, a, b, Y, Y + .1, z - .1, z + .18, '#8a5a40')
        for q in (-1, 1): bar(M, (m + q * 4.25, Y + .06, H + .4), (m, Y + .06, H + 5.6), .16, '#8a5a40', 4)
        for x in (a + 1, b - 1): bx(M, x - .3, x + .3, Y - 1, Y, -2, 3.4, LAVA[3])
    bx(M, -6.7, 6.7, 6.5, 7.0, 6.6, 9.4, '#2f2a28'); bx(M, -6.5, 6.5, 7.0, 7.03, 6.8, 9.2, '#f4efe2'); fujimark(M, 4.95, 7.06, 7.2, 1.0)
    kanji(M, '五合目', 3.4, 7.15, 7.15, 1.75, SHU)
    for x in (-15, -3, 9) if not lod else (): tsue(M, x, 7.9)
    return M


def osawa(lod):
    """Osawa's rest house at the Fourth Station: a long low roof, the kitchen's lit hatch, benches, the pay telescopes at the rail behind."""
    M = K.Mesh(f'osawa-{lod}'); bx(M, -12.5, 12.5, -5, 4, 0, 3.6, SUGIITA, skip=('b', 't')); bx(M, -12.7, 12.7, -5.2, 4.2, -4, .35, LAVA[1], skip=('b',)); gable(M, -12.5, 12.5, -5, 4, 3.6, 2.9, 1.9, '#55766a', SUGIITA_D, along='x')
    shopfront(M, -11.6, 5.4, 4, .35, lod); bx(M, 6.2, 11.8, 4, 4.05, 1.0, 2.6, GLASS); [bx(M, x - .07, x + .07, 4, 4.12, .9, 2.7, SUGIITA_D) for x in (6.2, 8.1, 10, 11.8)]
    for x in (-12.4, -6, 0, 6, 12.4): bx(M, x - .13, x + .13, 5.5, 5.76, 0, 3.0, SUGIITA_D)
    bx(M, -12.6, 12.6, 5.5, 5.76, 2.9, 3.15, SUGIITA_D); bx(M, -5.2, 1.2, 5.8, 5.95, 3.2, 4.4, '#e9dcc0'); fujimark(M, -3.9, 5.98, 3.42, .78)
    kanji(M, '大沢', -.3, 6.0, 3.38, .84, SUMI)
    for k in range(0 if lod else 8): lantern(-11 + k * 2.3, 5.9, 2.25, .19, '#ff8a5a', 1, M)
    for x in (-9.5, -4, 2.2): bx(M, x - 1.1, x + 1.1, 7.0, 7.45, .38, .46, KI_L); [bx(M, x + o - .06, x + o + .06, 7.05, 7.4, -.3, .38, KI_D) for o in (-.9, .9)]
    bx(M, 13.5, 24, -4.5, 5.5, -.2, .1, KI_L); lattice_rail(M, 13.5, 24, -4.4, .1, lod); posts(M, (14, 18.7, 23.6), (-4.2, 5.2), -6, -.1, .16, KI, 5)
    for x in (16, 20.5): cyl(M, x, -3.3, .1, 1.2, .07, '#7a8488', 6); bar(M, (x, -2.9, 1.28), (x, -3.8, 1.36), .13, '#3f6fa8', 7); bx(M, x - .22, x + .22, -3.5, -3.1, 1.1, 1.45, '#3f6fa8')
    tsue(M, 7.2, 6.3); cyl(M, -8, -2, 4.5, 7.2, .22, '#8a9498', 6); cyl(M, -8, -2, 7.2, 7.5, .38, '#6f777b', 6, .05); return M


def toire(lod):
    """The car park's little wash house: lava-stone foot, cedar boards, a hipped roof."""
    M = K.Mesh(f'toire-{lod}'); bx(M, -4.5, 4.5, -3, 3, -2, 1.1, LAVA[3], skip=('b',)); bx(M, -4.4, 4.4, -2.9, 2.9, 1.1, 3.1, SUGIITA, skip=('b',)); hip(M, -4.5, 4.5, -3, 3, 3.1, 2.1, .9, '#4f6a5c')
    bx(M, -3.6, -2.2, 2.9, 3.02, 0, 2.3, '#3d2f26'); bx(M, 2.2, 3.6, 2.9, 3.02, 0, 2.3, '#3d2f26'); bx(M, -1.5, 1.5, 2.9, 2.95, 1.6, 2.4, GLASS); bx(M, -3.1, -2.7, 3.02, 3.06, 2.4, 2.8, '#2f6fa8'); bx(M, 2.7, 3.1, 3.02, 3.06, 2.4, 2.8, '#c8343a')
    for x in (-4.3, 4.3): bx(M, x - .1, x + .1, 3.6, 3.8, -.5, 2.95, SUGIITA_D)
    bx(M, -1.2, 1.2, 3.3, 3.7, .4, .48, KI_L); bx(M, -1, -.85, 3.35, 3.65, -.3, .4, KI_D); bx(M, .85, 1, 3.35, 3.65, -.3, .4, KI_D); return M


def hokora(lod):
    """A wayside shrine up its steps: a small red gate, two lanterns, the stone figures in their bibs, a cedar hokora under moss."""
    M = K.Mesh(f'hokora-{lod}'); n = 7
    for k in range(n): bx(M, -1.5, 1.5, 3.2 - k * .55 - .6, 3.2 - k * .55, -1.6, .12 + k * .24, (ISHI, ISHI_L)[k % 2])
    for s in (-1, 1):
        for k in range(4): rock(M, s * 2.1, 2.6 - k * 1.05, .55, .5 + k * .42, random.Random(k + s), 6, (ISHI, ISHI_D), MOSS)
    bx(M, -4, 4, -5.2, -.9, -2.5, 1.72, ISHI_D, skip=('b',)); bx(M, -4.1, 4.1, -5.3, -.85, 1.62, 1.8, KOKE)
    T = K.Mesh('t'); gate(T, 2.9, 3.1, .13, SHU, max(lod, 1)); [M.face([(x, y + 3.5, z) for x, y, z in (T.v[i] for i in f)], c) for f, c in zip(T.f, T.c)]
    z = 1.8; bx(M, -1.1, 1.1, -4.4, -2.6, z, z + .5, ISHI_L); bx(M, -.8, .8, -4.2, -2.9, z + .5, z + 2.0, SUGIITA); bx(M, -.5, .5, -2.9, -2.86, z + .6, z + 1.8, '#3d2f26'); kawara(M, -.8, .8, -4.2, -2.7, z + 2.0, .95, .55, 2, KOKE, .12, ridge='#55663c', gcol=SUGIITA_D); bar(M, (-.8, -2.6, z + 1.85), (.8, -2.6, z + 1.85), .07, '#e2cf9a', 5)
    for k in range(3): x = -.45 + k * .45; M.face([(x - .08, -2.55, z + 1.82), (x + .08, -2.55, z + 1.82), (x + .12, -2.55, z + 1.4), (x - .04, -2.55, z + 1.4)][::-1], WHITE)
    for x in (-2.5, 2.5):
        for a, b, r, r1, c in ((0, .25, .36, .36, ISHI_D), (.25, 1.0, .14, .13, ISHI), (1.0, 1.2, .2, .33, ISHI), (1.2, 1.5, .22, .22, ISHI_L), (1.5, 1.8, .44, .08, KOKE)): cyl(M, x, -1.7, z + a, z + b, r, c, seg(lod, 8, 6, 5), r1)
        glow(x - .11, x + .11, -1.5, -1.46, z + 1.25, z + 1.45, LAMP)
    for k in range(3): x = 1.9 + k * .62; cyl(M, x, -3.6, z, z + .6, .2, ISHI, 6, .12); cyl(M, x, -3.6, z + .6, z + .86, .13, ISHI_L, 6, .1); cyl(M, x, -3.6, z + .38, z + .58, .19, '#c8343a', 6, .14)
    return M


def kamoshika(lod):
    """A Japanese serow standing still on a lava block, looking down at the road, its young one below."""
    M = K.Mesh(f'kamoshika-{lod}'); R = random.Random(44); n = seg(lod, 8, 6, 5); rock(M, 0, 0, 1.9, 1.5, R, 8, top=MOSS[2:]); rock(M, 2.3, .5, 1.0, .7, R, 7); rock(M, -2.0, -.3, 1.2, .9, R, 7, top=MOSS)
    def serow(x, y, z, s, c, d):
        def tube(P, col):                                                              # rings along y: (y, z, rx, rz)
            Q = [[(x + math.cos(k / n * math.tau) * rx * s, y + yy * s, z + zz * s + math.sin(k / n * math.tau) * rz * s) for k in range(n)] for yy, zz, rx, rz in P]
            for a, b in zip(Q, Q[1:]): [M.quad(a[k], b[k], b[(k + 1) % n], a[(k + 1) % n], col) for k in range(n)]
            M.face(Q[0], col); M.face(Q[-1][::-1], col)
        tube([(-.62, .74, .1, .14), (-.5, .74, .24, .27), (-.1, .72, .25, .28), (.3, .76, .24, .3), (.48, .84, .18, .24)], c)
        tube([(.36, .86, .2, .24), (.56, 1.06, .18, .2), (.68, 1.16, .14, .15)], d); tube([(.62, 1.2, .11, .13), (.78, 1.18, .1, .11), (.98, 1.1, .055, .06)], c)
        for q in (-1, 1):
            bar(M, (x + q * .06 * s, y + .66 * s, z + 1.3 * s), (x + q * .07 * s, y + .58 * s, z + 1.47 * s), .02 * s, SUMI, 4); bar(M, (x + q * .1 * s, y + .64 * s, z + 1.26 * s), (x + q * .24 * s, y + .6 * s, z + 1.34 * s), .04 * s, d, 4)
            for yy in (-.42, .3): bar(M, (x + q * .14 * s, y + yy * s, z + .6 * s), (x + q * .13 * s, y + yy * s, z), .06 * s, '#3a322e', 5)
    serow(.1, -.1, 1.36, 1.0, '#6a5f58', '#b5a894'); serow(2.3, .5, .6, .62, '#7a6e64', '#c2b6a2'); return M


def fuketsu(lod):
    """The mouth of a lava tube: a hump of old lava under moss, the dark arch, a sacred rope with its paper streamers, steps going down, a rope fence and a board."""
    M = K.Mesh(f'fuketsu-{lod}'); R = random.Random(52); n = (8, 6, 5)[lod]; D = '#121013'
    P = [(math.cos(a) * 3.6, .2 + math.sin(a) * 4.0) for a in [k / 8 * math.pi for k in range(9)]]
    M.face([(x, .3, z) for x, z in [(3.6, -.8)] + P + [(-3.6, -.8)]][::-1], D)
    for k in range(9):                                                                  # the arch, block by block
        a = k / 8 * math.pi; rock(M, math.cos(a) * 4.4, .5, 1.35, 1.6, R, n, top=MOSS if .6 < a < 2.5 else None, z=math.sin(a) * 4.2 - .5)
    for x, y, r, h in ((-6.3, -.6, 3.0, 3.3), (6.2, -.8, 3.1, 3.7), (-3.6, -3.4, 3.5, 5.0), (3.5, -3.6, 3.6, 5.3), (0, -4.2, 3.9, 6.0), (-8.6, -.2, 1.9, 1.7), (8.7, .2, 2.0, 1.9), (-6.5, -4.6, 2.8, 3.2), (6.8, -4.8, 2.8, 3.4), (5.2, 2.2, 1.0, .9), (-5.4, 2.4, 1.2, 1.1)): rock(M, x, y, r, h, R, n, top=MOSS)
    Q = [(-3.9 + k * 1.11, 2.0, 4.2 - .7 * math.sin(k / 7 * math.pi)) for k in range(8)]
    for p, q in zip(Q, Q[1:]): bar(M, p, q, .17, '#dcc48a', 6 if lod == 0 else 4)
    for k in range(1, 7):
        x, y, z = Q[k]; q = [(x - .16, y + .1, z - .1), (x + .16, y + .1, z - .1), (x + .24, y + .1, z - .5), (x + .06, y + .1, z - .5), (x + .16, y + .1, z - .95), (x - .14, y + .1, z - .95)]; M.face(q, WHITE); M.face(q[::-1], WHITE)
    for k in range(4): bx(M, -1.7, 1.7, 3.6 - k * .8, 4.4 - k * .8, -1.6, .12 - k * .2, (ISHI, ISHI_L)[k % 2])
    for s in (-1, 1):
        for k in range(4): bx(M, s * 2.3 - .08, s * 2.3 + .08, 2.5 + k * 1.1, 2.66 + k * 1.1, -.5, 1.05, KI)
        for z in (.55, .95): bar(M, (s * 2.3, 2.5, z), (s * 2.3, 5.9, z), .045, '#d8c9a0', 4)
    bx(M, 3.6, 6.2, 4.4, 4.52, .9, 2.4, KI_L); bx(M, 3.75, 6.05, 4.52, 4.55, 1.05, 2.25, '#f2ead6'); fujimark(M, 4.9, 4.57, 1.3, .55); [bx(M, x - .08, x + .08, 4.3, 4.45, -.5, 2.5, KI_D) for x in (3.8, 6.0)]
    return M


SAWA = .42
def sawa(lod):
    """A torrent's bed coming down the bank: stone-lined sides climbing the slope, boulders, a ribbon of melt water over its steps, a headwall and culvert at the road."""
    M = K.Mesh(f'sawa-{lod}'); R = random.Random(61); n = (7, 6, 5)[lod]; Z = lambda y: (3 - y) * SAWA - 1.0
    for k in range(7):                                                                  # the bed, step by step
        a, b = 3 - k * 3, -k * 3; z = Z(a) + .2; bx(M, -2.7, 2.7, b, a, z - 3, z, ('#6a645f', '#5c5652')[k % 2]); bx(M, -.9 + .5 * math.sin(k * 2), .8 + .5 * math.sin(k * 2), b, a + .04, z - .6, z + .05, '#8fb4c0'); bx(M, -.7 + .5 * math.sin(k * 2), .6 + .5 * math.sin(k * 2), a + .04, a + .12, z - 1.1, z + .06, '#e4eef0')
        for s in (-1, 1):
            for j in range(2 if lod < 2 else 1): rock(M, s * R.uniform(3.1, 3.5), a - .8 - j * 1.5, R.uniform(1.0, 1.35), R.uniform(1.6, 2.4), R, n, (ISHI, ISHI_D, ISHI_L), MOSS if R.random() < .6 else None, z=z)
        if k % 2 or lod == 0: rock(M, R.choice((-1.9, 1.8)), a - 1.2, R.uniform(.6, .95), R.uniform(.7, 1.1), R, n, z=z)
    for s in (-1, 1): rock(M, s * 4.9, 1.2, 1.5, 1.5, R, n, top=MOSS); rock(M, s * 4.6, -6, 1.4, 1.6, R, n, top=MOSS, z=Z(-6))
    bx(M, -4.2, 4.2, 3, 3.6, -3, .75, CONC); bx(M, -4.4, 4.4, 2.9, 3.7, .75, .95, CONC_L); bx(M, -1.2, 1.2, 3.6, 3.63, -1.2, .35, '#1b1a1c')
    return M


def kokekabe(lod):
    """Fourteen metres of old retaining wall in lava stone, leaning into the bank, deep in moss, ferns hanging over its edge."""
    M = K.Mesh(f'kokekabe-{lod}'); R = random.Random(71); rows, cols, H = 6, 13, 4.4; W = 14.1 / cols
    for r in range(rows):
        for c in range(cols + 1):
            x0 = max(-7.05, -7.05 + (c - (r % 2) * .5) * W); x1 = min(7.05, -7.05 + (c + 1 - (r % 2) * .5) * W)
            if x1 - x0 < .05: continue
            z0, z1 = (-1.5 if r == 0 else r * H / rows), (r + 1) * H / rows; d = R.uniform(0, .16); Y = lambda z: -z * .3 + d; moss = R.random() < .04 + .02 * r * r
            M.quad((x1 - .03, Y(z0), z0), (x0 + .03, Y(z0), z0), (x0 + .03, Y(z1), z1 - .03), (x1 - .03, Y(z1), z1 - .03), R.choice(('#667c44', '#6f864a', '#5c713e')) if moss else R.choice(('#746d68', '#7c7570', '#6b645f', '#827b75')))
    M.quad((7.05, -.12, -1.5), (-7.05, -.12, -1.5), (-7.05, -H * .3 - .12, H), (7.05, -H * .3 - .12, H), '#3a3533')
    M.quad((-7.05, -H * .3 + .25, H), (-7.05, -6.5, H + 1.7), (7.05, -6.5, H + 1.7), (7.05, -H * .3 + .25, H), MOSS[0]); M.quad((-7.05, -6.5, H + 1.7), (-7.05, -8, -1), (7.05, -8, -1), (7.05, -6.5, H + 1.7), MOSS[2])
    for s in (-1, 1): q = [(s * 7.05, 0, -1.5), (s * 7.05, -H * .3, H), (s * 7.05, -6.5, H + 1.7), (s * 7.05, -8, -1.5)]; M.face(q[::-1] if s > 0 else q, '#6b645f'); [rock(M, s * (7.2 + k * .5), -.9 - k * 1.5, 1.35, 3.6 - k * 1.0, R, 6, ('#746d68', '#6b645f'), MOSS) for k in range(3)]
    for k in range(15):                                                                 # ferns and moss over the edge
        x = -6.6 + k * .94; y = -H * .3 + .2; L = R.uniform(.5, 1.5); q = [(x - .42, y, H + .1), (x + .42, y, H + .1), (x + .12, y + .32, H - L), (x - .1, y + .32, H - L)]; c = ('#567a3c', '#678a44', '#4b6c36')[k % 3]; M.face(q, c); M.face(q[::-1], c)
    return M


def tozan(lod):
    """Where the old walkers' path crosses: log steps climbing the bank between rope rails, a tall marker stone, a signpost."""
    M = K.Mesh(f'tozan-{lod}'); R = random.Random(81)
    for k in range(13):
        y = 3 - k * 1.1; z = k * 1.1 * .42; bx(M, -1.5, 1.5, y - 1.1, y, z - 2.2, z + .02, '#8a755a'); bar(M, (-1.65, y, z + .02), (1.65, y, z + .02), .15, ('#a88460', '#96724e')[k % 2], 5)
    for s in (-1, 1):
        for k in range(5): y = 2.6 - k * 3.2; z = (3 - y) * .42; bx(M, s * 1.9 - .09, s * 1.9 + .09, y - .09, y + .09, z - 1, z + 1.25, KI); k < 4 and bar(M, (s * 1.9, y, z + 1.1), (s * 1.9, y - 3.2, z + 1.1 + 1.344), .05, '#e0d2a8', 4)
        for k in range(4): rock(M, s * (2.9 + (k % 2) * .5), 1.6 - k * 3.1, .95, 1.1, R, 6, top=MOSS, z=(1.4 + k * 3.1) * .42 - .3)
    bx(M, -3.9, -2.5, 3.0, 4.2, -.8, .35, ISHI_D); bx(M, -3.6, -2.8, 3.25, 3.95, .35, 3.3, ISHI_L); hip(M, -3.6, -2.8, 3.25, 3.95, 3.3, .35, 0, ISHI)
    for k in range(3): z = 2.45 - k * .78; bx(M, -3.42, -2.98, 3.95, 3.98, z, z + .1, SUMI); bx(M, -3.42, -2.98, 3.95, 3.98, z + .34, z + .42, SUMI); bx(M, -3.25, -3.15, 3.95, 3.98, z - .08, z + .52, SUMI)
    bx(M, 2.9, 3.1, 3.4, 3.6, -.8, 3.2, KI)
    for z, s, c in ((2.75, 1, '#e9dcc0'), (2.2, -1, '#e9dcc0')): q = [(3 - s * .25, 3.64, z), (3 + s * 1.5, 3.64, z), (3 + s * 1.85, 3.64, z + .2), (3 + s * 1.5, 3.64, z + .4), (3 - s * .25, 3.64, z + .4)]; q = q if s < 0 else q[::-1]; M.face(q, c); M.face(q[::-1], KI_L)
    return M


def dobajo(lod):
    """A forestry landing at the roadside: three high stacks of larch, their pale ends to the road, a small yellow loader with its grab, the white truck, bark underfoot."""
    M = K.Mesh(f'dobajo-{lod}'); R = random.Random(31); n = seg(lod, 7, 5, 4); bx(M, -12.5, 12.5, -5.5, 5.5, -1.6, .1, '#8f6f50')
    def log(x, z, r, y0, y1):
        P = [(x + math.cos(k / n * math.tau) * r, z + math.sin(k / n * math.tau) * r) for k in range(n)]; c = R.choice(('#8a6248', '#7a5640', '#96705a'))
        for (a, b), (e, f) in zip(P, P[1:] + P[:1]):
            if f + b > 2 * z - r or lod == 0: M.quad((a, y0, b), (a, y1, b), (e, y1, f), (e, y0, f), c)
        M.face([(a, y1, b) for a, b in P][::-1], R.choice(('#e8c690', '#d9b07a', '#eed2a4')))
    for cx, rows in ((-8.4, 6), (-2.6, 7), (9.0, 5)):
        for r in range(rows): [log(cx - (rows - r) * .31 + k * .62, .38 + r * .54, R.uniform(.26, .32), -4.2, .6 + R.uniform(-.15, .15)) for k in range(rows - r + 1)]
        for s in (-1, 1): bar(M, (cx + s * (rows * .31 + .6), -.6, -.3), (cx + s * (rows * .31 + .45), -.6, 2.2), .1, KI, 4)
    y, d = '#e2a52e', '#3a3a3c'                                                          # the loader
    for s in (-1, 1): bx(M, 3.9 + s * .95 - .28, 3.9 + s * .95 + .28, -2.6, .6, .1, .75, d)
    bx(M, 2.8, 5.0, -2.5, .2, .75, 1.7, y); bx(M, 2.8, 3.9, -1.4, .1, 1.7, 3.0, y); bx(M, 2.77, 3.93, -1.2, .13, 1.95, 2.8, GLASS); bar(M, (4.5, -.3, 1.6), (4.5, 1.2, 4.6), .17, y, 5); bar(M, (4.5, 1.2, 4.6), (4.5, 3.3, 3.5), .14, y, 5); bar(M, (4.5, 3.3, 3.5), (4.5, 3.3, 2.5), .06, d, 4)
    for s in (-1, 1): bar(M, (4.5, 3.3, 2.5), (4.5 + s * .5, 3.3, 2.0), .07, d, 4); bar(M, (4.5 + s * .5, 3.3, 2.0), (4.5 + s * .12, 3.3, 1.6), .07, d, 4)
    global G; g, G = G, None; T = keitora(lod); G = g; [M.face([(yy * 1.15 - 8, -x * 1.15 + 3.6, z * 1.15 + .1) for x, yy, z in (T.v[i] for i in f)], c) for f, c in zip(T.f, T.c)]
    return M


def tachigare(lod):
    """Dead firs left standing, silver white, broken at the top, stubs of branches; one fallen across the moss."""
    M = K.Mesh(f'tachigare-{lod}'); R = random.Random(91); C = ('#cfc8bc', '#bdb5a8', '#ddd7cc'); n = (7, 5, 4)[lod]
    for x, y, h, t in ((-3.4, -.6, 11.5, .5), (.4, -2.2, 14, -.4), (3.6, .2, 8.2, .9), (5.4, -2.6, 12, -.7)):
        c = R.choice(C); bar(M, (x, y, -.8), (x + t * .4, y, h * .4), .25, c, n); bar(M, (x + t * .4, y, h * .4 - .1), (x + t * .72, y, h * .72), .2, c, n); bar(M, (x + t * .72, y, h * .72 - .1), (x + t, y, h), .13, c, n); cyl(M, x, y, -.5, .7, .5, c, n, .27)
        for k in range((11, 6, 4)[lod]): f = R.uniform(.28, .95); a = R.uniform(0, math.tau); l = R.uniform(.7, 2.0) * (1.25 - f); p = (x + t * f, y, h * f); bar(M, p, (p[0] + math.cos(a) * l, y + math.sin(a) * l, p[2] - .1 + .25 * l), .055, c, 3)
    bar(M, (-6, 1.8, .3), (2.6, 2.8, .55), .26, C[1], n); rock(M, -4.6, 2.2, .9, .8, R, 6, top=MOSS); rock(M, 1.2, 2.2, .8, .6, R, 6, top=MOSS); return M


def shajo(lod):
    """What a mountain car park gathers along its back kerb: the coach, two drinks machines under a little roof, a bench, bins, bollards, a board. x along the road."""
    M = K.Mesh(f'shajo-{lod}'); bx(M, -12, 12, -2.2, -.2, -1.6, .2, '#b3ada2'); bx(M, -12, 12, -.2, 0, -1.6, .26, '#dcd8ce')
    for k in range(9): x = -11.6 + k * 2.9; bx(M, x - .09, x + .09, -2.1, -1.92, .2, 1.1, KI_D)
    for z in (.65, 1.0): bx(M, -11.7, 11.7, -2.06, -1.96, z, z + .12, KI)
    global G; g, G = G, None; T = basu(lod, '#f1efe8', '#b8442e'); [M.face([(y - 5.6, -x + 1.75, z) for x, y, z in (T.v[i] for i in f)], c) for f, c in zip(T.f, T.c)]
    T = jihan(max(1, lod)); G = g; [M.face([(x + 4.2, y - .9, z + .2) for x, y, z in (T.v[i] for i in f)], c) for f, c in zip(T.f, T.c)]
    for x in (2.6, 6.1): bx(M, x - .07, x + .07, -1.6, -1.46, .2, 2.7, KI_D); bx(M, x - .07, x + .07, -.35, -.21, .2, 2.5, KI_D)
    q = [(2.2, -1.9, 2.85), (6.5, -1.9, 2.85), (6.5, .1, 2.5), (2.2, .1, 2.5)]; M.face(q, '#4f7560'); M.face(q[::-1], KI_D)
    bx(M, 7.5, 9.3, -1.2, -.75, .6, .7, KI_L); bx(M, 7.7, 7.85, -1.15, -.8, .2, .6, KI_D); bx(M, 8.95, 9.1, -1.15, -.8, .2, .6, KI_D)
    for x, c in ((10.0, '#3f7a5a'), (10.6, '#3f6fa8')): bx(M, x - .25, x + .25, -1.2, -.7, .2, 1.05, c)
    bx(M, .1, 1.9, -1.3, -1.2, 1.1, 2.3, '#f2ead6'); fujimark(M, 1.0, -1.18, 1.35, .5); bx(M, .95, 1.05, -1.4, -1.3, .2, 2.4, KI_D)
    return M


# ------------------------------------------------------------------ Tokyo
def litgrid(M, x0, x1, Y, z0, z1, nx, nz, lod, p=.55, seed=1, face='y', s=1, wf=.6, hf=.55, dark='#33424c', cols=('#ffd9a0', '#ffe9c4', '#f4f0e0', '#ffc67a')):
    """Office windows on a wall: dark glass in the model, the lit ones in the glow mesh."""
    R = random.Random(seed); w, h = (x1 - x0) / nx, (z1 - z0) / nz
    if lod: bxf(M, x0, x1, Y, z0, z1, dark, face, s, .03) if lod == 2 else None
    for i in range(nx):
        for j in range(nz):
            a, b, c, d = x0 + (i + .5 - wf / 2) * w, x0 + (i + .5 + wf / 2) * w, z0 + (j + .5 - hf / 2) * h, z0 + (j + .5 + hf / 2) * h
            if lod < 2: bxf(M, a, b, Y, c, d, dark, face, s, .06)
            if R.random() < p and G is not None: bxf(G, a, b, Y, c, d, R.choice(cols), face, s, .09)


def bxf(M, a, b, Y, c, d, col, face, s, o):
    q = [(a, Y + s * o, c), (a, Y + s * o, d), (b, Y + s * o, d), (b, Y + s * o, c)] if face == 'y' else [(Y + s * o, b, c), (Y + s * o, b, d), (Y + s * o, a, d), (Y + s * o, a, c)]
    M.face(q if s > 0 else q[::-1], col)


def tokyoeki(lod):
    """The station's red-brick front, 300 m of it: white bands, slate mansards, the two domed halls."""
    M = K.Mesh(f'tokyoeki-{lod}'); B, W, S = RENGA, '#ece4d4', '#4c525b'; n = seg(lod, 16, 8, 8)
    for x0, x1, y, h in ((-150, -118, 10, 14), (-118, -82, 13, 15), (-82, -18, 9, 13), (-18, 18, 13, 15), (18, 82, 9, 13), (82, 118, 13, 15), (118, 150, 10, 14)):
        bx(M, x0, x1, -10, y, -2, h, B, skip=('b',)); [bx(M, x0 - .1, x1 + .1, y, y + .18, z, z + .45, W) for z in (1.0, 5.0, 9.2, h - .6)]
        m = int((x1 - x0) / 4)
        for f, z in enumerate((1.6, 5.7, 9.9)): litgrid(M, x0 + .4, x1 - .4, y, z, z + 2.9, m if lod < 2 else m // 2, 1, lod, .72, int(x0 + f * 7 + 999), wf=.42, hf=.86)
        [bx(M, x0 + k * (x1 - x0) / m - .16, x0 + k * (x1 - x0) / m + .16, y, y + .22, 1, h, W) for k in range(0, m + 1, 2) if lod < 2]
        P = [(y + .6, h), (y - 1.8, h + 5), (-7, h + 5.4), (-10.4, h)]; [M.quad((x1, a, b), (x0, a, b), (x0, c, d), (x1, c, d), S) for (a, b), (c, d) in zip(P, P[1:])]; [M.face((lambda q: q if s > 0 else q[::-1])([(x, a, b) for a, b in P]), S) for x, s in ((x0, -1), (x1, 1))]
        for k in range(m // 2 if lod < 2 else 0): x = x0 + (k + .5) * (x1 - x0) / (m // 2); bx(M, x - .7, x + .7, y - 1.6, y - .1, h + .8, h + 2.6, W); glow(x - .4, x + .4, y - .1, y - .06, h + 1.1, h + 2.2, '#ffd9a0')
    for s in (-1, 1):   # the two end walls: the same bands and bays (the south one stands by the road)
        X = s * 150; lo, hi = sorted((X, X + s * .16)); [bx(M, lo, hi, -10.1, 10.1, z, z + .45, W) for z in (1.0, 5.0, 9.2, 13.4)]
        for j in range(5):
            y0 = -8.6 + j * 3.6
            for f, z in enumerate((1.7, 5.8, 10.0)):
                bx(M, *sorted((X, X + s * .1)), y0 - .25, y0 + 2.05, z - .2, z + 2.7, W)
                (glow if (j * 3 + f * 5) % 4 else lambda *q, **k: bx(M, *q, **k))(*sorted((X + s * .11, X + s * .16)), y0, y0 + 1.8, z, z + 2.5, '#ffd9a0' if (j * 3 + f * 5) % 4 else '#2f3440')
    for cx in (-100, 100):
        for k, (r0, z0, r1, z1, c) in enumerate(((12.5, 15, 12.5, 20, B), (13, 20, 13, 20.8, W), (12.8, 20.8, 11.5, 27, S), (11.5, 27, 7, 32, S), (7, 32, 2.2, 34.5, S), (2.2, 34.5, 2.2, 37, W), (2.4, 37, .1, 40.5, S))): cyl(M, cx, 0, z0, z1, r0, c, 8, r1)
        for a in range(8): t = (a + .5) / 8 * math.tau; glowcyl(cx + math.cos(t) * 11.7, math.sin(t) * 11.7, 16.4, 18.8, .7, '#ffd9a0', 5)
    for s in (-1, 1): [cyl(M, s * 15, y, 15, 19, 2.6, B, 8) or cyl(M, s * 15, y, 19, 24, 2.9, S, 8, .1) for y in (10,)]
    gable(M, -7, 7, -8, 14, 15, 6, .3, S, B); bx(M, -5, 5, 13, 17, -1, 5, W); glow(-4, 4, 17, 17.05, .4, 4.2, '#ffdca8', skip=('s', 'e', 'w', 't', 'b')); return M


def tokei(lod):
    """The clock corner: a pale stone store with a curved prow, arcaded ground floor, a clock tower on the turn. The prow faces +Y."""
    M = K.Mesh(f'tokei-{lod}'); n = seg(lod, 12, 8, 4); W, W_D = '#ddd3bf', '#bfb49e'; R, H = 14, 27; P = [(-24, -22), (-24, 2)] + [(math.cos(math.pi * (1 - k / n)) * R * 1.0 + 0 if 0 else -24 + 48 * k / n, 2 + math.sin(math.pi * k / n) * R) for k in range(n + 1)][1:-1] + [(24, 2), (24, -22)]
    for k, ((a, b), (c, d)) in enumerate(zip(P, P[1:] + P[:1])):
        M.quad((c, d, -1), (a, b, -1), (a, b, H), (c, d, H), W); L = math.hypot(c - a, d - b); nx, ny = -(d - b) / L, (c - a) / L
        if k == len(P) - 1: continue
        for z, t in ((5.6, .9), (H - 1.4, 1.2)): q = [(a + nx * .5, b + ny * .5), (c + nx * .5, d + ny * .5)]; M.quad((q[1][0], q[1][1], z), (q[0][0], q[0][1], z), (q[0][0], q[0][1], z + t), (q[1][0], q[1][1], z + t), W_D); M.quad((a, b, z + t), (c, d, z + t), (q[1][0], q[1][1], z + t), (q[0][0], q[0][1], z + t), W)
        m = max(1, round(L / 4)); Rn = random.Random(k)
        for j in range(m):
            for z, h, hw in ((.4, 4.4, .42), (7.4, 3.2, .28), (11.8, 3.2, .28), (16.2, 3.2, .28), (20.8, 2.8, .28)):
                u, v = (j + .5 - hw) / m, (j + .5 + hw) / m; e = lambda t, o: (a + (c - a) * t + nx * o, b + (d - b) * t + ny * o); p, r = e(u, .08), e(v, .08); M.quad((r[0], r[1], z), (p[0], p[1], z), (p[0], p[1], z + h), (r[0], r[1], z + h), '#3a3a3c')
                if G is not None and (z < 1 or Rn.random() < .75): p, r = e(u, .12), e(v, .12); G.quad((r[0], r[1], z), (p[0], p[1], z), (p[0], p[1], z + h), (r[0], r[1], z + h), '#ffdca0' if z < 1 else '#e8b878')
    M.face([(a, b, H) for a, b in P][::-1], W_D); bx(M, -4.5, 4.5, 4, 13, H, H + 6, W); bx(M, -5, 5, 3.6, 13.4, H + 5.6, H + 6.4, W_D); bx(M, -3.2, 3.2, 5.5, 11.8, H + 6.4, H + 13, W); bx(M, -3.6, 3.6, 5.1, 12.2, H + 13, H + 13.8, W_D); cyl(M, 0, 8.6, H + 13.8, H + 16, 2.2, DO, 8, 1.4); cyl(M, 0, 8.6, H + 16, H + 18.6, .9, DO, 8, .05)
    for f in range(4):
        c, s = (1, 0, -1, 0)[f], (0, 1, 0, -1)[f]; T = lambda x, y, z: (x * c - y * s, 8.65 + x * s + y * c, z); Z = H + 9.8
        ring = lambda r, o: [T(math.cos(k / 20 * math.tau) * r, o, Z + math.sin(k / 20 * math.tau) * r) for k in range(20)]; M.face(ring(2.3, 3.3)[::-1], KIN); (G or M).face(ring(2.0, 3.36)[::-1], '#fff0cc'); t = G or M; [t.face([T(*q) for q in pts], SUMI) for pts in ([(-.1, 3.4, Z), (-.1, 3.4, Z + 1.7), (.1, 3.4, Z + 1.7), (.1, 3.4, Z)], [(0, 3.4, Z - .1), (0, 3.4, Z + .1), (1.2, 3.4, Z + .1), (1.2, 3.4, Z - .1)])]
    return M


def otemon(lod): M = shiromon(lod); M.name = f'otemon-{lod}'; return M


def fujimi(lod):
    """The palace's three-storey corner keep."""
    M = K.Mesh(f'fujimi-{lod}'); stonebase(M, 6.4, 6, 9, lod, .32); z = 9
    for k, (X, Y, h) in enumerate(((6, 5.6, 3.8), (4.8, 4.4, 3.2), (3.6, 3.2, 3.2))):
        storey(M, X, Y, z, h, lod, 3, None); z += h; kawara(M, -X, X, -Y, Y, z - .4, 2 if k < 2 else 2.8, 1.3, lod, lift=.45, kind='yosemune' if k < 2 else 'irimoya'); z += .5
    return M


def nijubashi(lod):
    """The stone bridge over the moat: two low arches, balustrade, globe lamps. The road runs along X."""
    M = K.Mesh(f'nijubashi-{lod}'); n = seg(lod, 12, 8, 4); C, D = '#cfc8b8', '#b5ad9b'
    for s in (-1, 1):
        y = s * 6
        for cx in (-9, 9):
            P = [(cx + math.cos(math.pi * (1 - k / n)) * 7.4, -2.4 + math.sin(math.pi * k / n) * 4.6) for k in range(n + 1)]
            for (a, b), (c, d) in zip(P, P[1:]): q = [(a, y, b), (a, y, 3.2), (c, y, 3.2), (c, y, d)]; M.face(q if s > 0 else q[::-1], C); s > 0 and (M.quad((a, -6, b), (c, -6, d), (c, 6, d), (a, 6, b), D))
        for x0, x1 in ((-24, -16.4), (-1.6, 1.6), (16.4, 24)): q = [(x0, y, -5), (x0, y, 3.2), (x1, y, 3.2), (x1, y, -5)]; M.face(q if s > 0 else q[::-1], C)
        bx(M, -24, 24, y - .3, y + .3, 3.2, 3.6, D); bx(M, -24, 24, y - .25, y + .25, 4.3, 4.55, C); [cyl(M, -23.5 + k * 1.0, y, 3.6, 4.3, .13, C, 5) for k in range(48 if lod == 0 else 0)]
        for x in (-23, 0, 23): bx(M, x - .6, x + .6, y - .6, y + .6, 3.2, 5, C); bar(M, (x, y, 5), (x, y, 7.4), .1, IRON, 5); glowcyl(x, y, 7.4, 8.1, .4, '#fff0cc', 7, .35)
    M.quad((-24, -6, 3.2), (24, -6, 3.2), (24, 6, 3.2), (-24, 6, 3.2), '#a9a59b'); return M


def kokkai(lod):
    """The Diet: long grey granite wings, a columned porch, the stepped pyramid over the middle."""
    M = K.Mesh(f'kokkai-{lod}'); C, D = '#c9c2b2', '#aaa393'
    for x0, x1, y, h in ((-103, -72, 14, 21), (-72, -22, 8, 19), (-22, 22, 16, 24), (22, 72, 8, 19), (72, 103, 14, 21)): bx(M, x0, x1, -40, y, -2, h, C, skip=('b',)); bx(M, x0 - .5, x1 + .5, -40.5, y + .6, h - 1.6, h, D); litgrid(M, x0 + 1, x1 - 1, y, 3, h - 3, int((x1 - x0) / 4), 3, lod, .3, int(x0 + 200), wf=.4, hf=.6)
    bx(M, -13, 13, 16, 22, 0, 20, C); [cyl(M, -10.5 + k * 4.2, 22.6, 2, 18, .9, '#ddd6c6', 8) for k in range(6)]; bx(M, -13, 13, 16, 24, 18, 21, D)
    bx(M, -14, 14, -14, 12, 24, 38, C); [bx(M, -11 + k * 5.5 - 1, -11 + k * 5.5 + 1, 12, 12.2, 26, 36, '#3a444a') for k in range(5)]; z = 38
    for k in range(7): a = 13 - k * 1.6; bx(M, -a, a, -1 - a, -1 + a, z, z + 2.4, C if k % 2 else D); z += 2.4
    bx(M, -2.4, 2.4, -3.4, 1.4, z, z + 5, C); hip(M, -2.4, 2.4, -3.4, 1.4, z + 5, 3, .4, D); return M


def tower(lod):
    """The red and white lattice tower on the skyline, 333 m, lit amber."""
    M = K.Mesh(f'tower-{lod}'); O, W = '#e0542e', '#efe9de'; half = lambda z: 44 * math.exp(-z / 78) + 2.0 * (1 - z / 260) + .6; lv = (0, 20, 42, 66, 92, 120, 138, 162, 188, 214, 240)
    for k, (a, b) in enumerate(zip(lv, lv[1:])):
        p, q = half(a), half(b); c = W if k in (5, 8) else O; A = [(-p, -p, a), (p, -p, a), (p, p, a), (-p, p, a)]; B = [(-q, -q, b), (q, -q, b), (q, q, b), (-q, q, b)]
        for i in range(4):
            j = (i + 1) % 4; t = G if G is not None else M; bar(M, A[i], B[i], 1.9 - a / 190, c, 4); bar(t, A[i], B[j], 1.5, '#ff9a48' if t is G else c, 3); bar(t, A[j], B[i], 1.5, '#ff9a48' if t is G else c, 3); t is G and [bar(t, tuple(v * 1.02 for v in A[i][:2]) + (A[i][2],), tuple(v * 1.02 for v in B[i][:2]) + (B[i][2],), 2.4 - a / 190, '#ffb868', 4), bar(t, B[i], B[j], 1.2, '#ffb060', 3)]; bar(M, B[i], B[j], .9, c, 4)
    bx(M, -13, 13, -13, 13, 120, 130, W); bx(M, -13.2, 13.2, -13.2, 13.2, 123, 127, '#4a4f56'); glow(-13.3, 13.3, -13.3, 13.3, 124, 126, '#ffd9a0'); cyl(M, 0, 0, 223, 231, 6, W, 8); glowcyl(0, 0, 225, 229, 6.2, '#ffc67a', 8); cyl(M, 0, 0, 240, 290, 1.6, O, 6, 1); cyl(M, 0, 0, 290, 333, .9, W, 5, .3); return M


def biru(lod, X=19, Y=17, H=150, c='#8f979c', podium=31, seed=1, p=.55, band=True):
    """An office tower on its old cornice-height base, floors lit at random."""
    M = K.Mesh(f'biru-{lod}'); P = podium; bx(M, -X - 7, X + 7, -Y - 7, Y + 7, -1, P, '#cfc8b8', skip=('b',)); bx(M, -X - 7.5, X + 7.5, -Y - 7.5, Y + 7.5, P - 1.2, P, '#b5ad9b')
    bx(M, -X, X, -Y, Y, P, H, c, skip=('b',)); band and bx(M, -X * .7, X * .7, -Y * .7, Y * .7, H, H + 7, '#6f777c')
    f = int((H - P) / (4.2 if lod == 0 else 8.4 if lod == 1 else 16)); nx = (12, 6, 3)[lod]
    for s in (-1, 1): litgrid(M, -X + .8, X - .8, s * Y, P + 1, H - 2, nx, f, lod, p, seed + s + 5, 'y', s, .78, .6); litgrid(M, -Y + .8, Y - .8, s * X, P + 1, H - 2, nx, f, lod, p, seed + s + 9, 'x', s, .78, .6)
    for s in (-1, 1): litgrid(M, -X - 6, X + 6, s * (Y + 7), 7, P - 3, nx, 5 if lod < 2 else 2, lod, .5, seed + s + 13, 'y', s, .5, .6); litgrid(M, -Y - 6, Y + 6, s * (X + 7), 7, P - 3, nx, 5 if lod < 2 else 2, lod, .5, seed + s + 17, 'x', s, .5, .6); [glow(-X - 6, X + 6, s * (Y + 7.02), s * (Y + 7.05), .6, 4.6, '#ffdca8'), glow(s * (X + 7.02), s * (X + 7.05), -Y - 6, Y + 6, .6, 4.6, '#ffdca8')]
    return M


def birub(lod): M = biru(lod, 23, 15, 176, '#6f7f8a', 31, 40, .48); M.name = f'birub-{lod}'; return M
def biruc(lod): M = biru(lod, 16, 16, 118, '#b5aa98', 31, 80, .5, False); M.name = f'biruc-{lod}'; return M


def vision(lod):
    """A slim corner block with a tall screen: drifting colour, no advertisement."""
    M = K.Mesh(f'vision-{lod}'); bx(M, -9, 9, -9, 9, -1, 42, '#59636a', skip=('b',)); t = G if G is not None else M; C = ('#2f6fd8', '#4f8fe8', '#8ab4f0', '#f0a8c4', '#f4c8d8', '#f7e0e8', '#f0a8c4', '#b57ad0')
    m, r = (8, 4, 2)[lod], (14, 7, 4)[lod]
    for i in range(m):
        for j in range(r): x0, x1, z0, z1 = -7.5 + i * 15 / m, -7.5 + (i + 1) * 15 / m, 12 + j * 24 / r, 12 + (j + 1) * 24 / r; bxf(t, x0, x1, 9, z0, z1, C[int((j / r + .12 * math.sin(i / m * 6)) * 7.5) % 8], 'y', 1, .15)
    litgrid(M, -8.5, 8.5, 9, 37, 41, 6, 1, lod, .9, 3); [litgrid(M, -8.5, 8.5, s * 9, 6, 40, 6, 9, lod, .6, 5 + s, 'x', s, .7, .6) for s in (-1, 1)]; glow(-8, 8, 9.1, 9.15, .5, 4.5, '#ffe2b0'); bx(M, -8.4, 8.4, 9, 10.4, 5, 5.5, '#c9cdcf'); return M


def gaito(lod):
    """A bronze street lamp, twin glass lanterns and a small banner."""
    M = K.Mesh(f'gaito-{lod}'); n = seg(lod, 8, 6, 4); cyl(M, 0, 0, -.3, .7, .2, '#3f4a44', n, .14); cyl(M, 0, 0, .7, 5.4, .085, '#3f4a44', n, .06); bar(M, (-.75, 0, 4.9), (.75, 0, 4.9), .04, '#3f4a44', 4)
    for x in (-.75, .75): (glowcyl(x, 0, 4.95, 5.5, .16, '#fff0cc', n, .22) if G is not None else cyl(M, x, 0, 4.95, 5.5, .16, '#fff0cc', n, .22)); cyl(M, x, 0, 5.5, 5.68, .26, '#3f4a44', n, .05)
    bx(M, .1, .55, -.015, .015, 2.9, 4.2, '#f0b8c8'); [cyl(M, .33, 0, 3.3 + k * .3, 3.42 + k * .3, .06, '#fdf2f5', 5) for k in range(3)]; return M


def chika(lod):
    """A subway stair: a glass-and-steel canopy, a lit sign band."""
    M = K.Mesh(f'chika-{lod}'); bx(M, -1.6, -1.45, -3, 3, -.3, 1.1, '#b5b2a8'); bx(M, 1.45, 1.6, -3, 3, -.3, 1.1, '#b5b2a8'); bx(M, -1.6, 1.6, -3, -2.85, -.3, 1.1, '#b5b2a8'); bx(M, -1.45, 1.45, -2.8, 3, -.2, .03, '#1f2224'); posts(M, (-1.55, 1.55), (-2.8, 2.8), 1, 2.9, .06, '#8a9498', 5)
    q = [(-1.9, -3.2, 2.9), (1.9, -3.2, 2.9), (1.9, 3.4, 3.3), (-1.9, 3.4, 3.3)]; M.face(q, '#a9b8bc'); M.face(q[::-1], '#8a9498'); bx(M, -1.6, 1.6, 3.2, 3.36, 2.75, 3.2, '#1f4f8a'); glow(-1.5, 1.5, 3.36, 3.37, 2.82, 3.12, '#8ac0ff'); glow(-1.2, 1.2, -2.5, 2.5, 2.72, 2.78, '#f4f0e0'); return M


# ------------------------------------------------------------------ Shimanami: the islands' villages, orchards, harbours, yards and bridges [deep polish, 18 Dec 2026]
YAKI, YAKI_L, CONC, CONC_D, CONC_LL = '#3a3531', '#4d4640', '#a6a59e', '#8d8c86', '#b8b7b0'
SEAW = -2.0                                                  # a harbour model's water under its apron (the shore road runs two metres over the sea)


def stamp(M, T, x=0, y=0, z=0, deg=0, s=1):
    """Another model's faces into this one, turned and set down."""
    c, d = math.cos(math.radians(deg)) * s, math.sin(math.radians(deg)) * s
    for f, col in zip(T.f, T.c): M.face([(x + a * c - b * d, y + a * d + b * c, z + e * s) for a, b, e in (T.v[i] for i in f)], col)


def slabs(M, x0, x1, y0, y1, z, cols, step, lod, seed=1, jit=.0):
    """A worn floor: cast bays, each its own shade, some of them patched or cracked through."""
    R = random.Random(seed); k = step * (1, 2, 4)[lod]; nx, ny = max(1, round((x1 - x0) / k)), max(1, round((y1 - y0) / k)); dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = x0 + i * dx, x0 + (i + 1) * dx, y0 + j * dy, y0 + (j + 1) * dy; col = R.choice(cols)
            if lod == 0 and R.random() < .3: e = a + dx * R.uniform(.3, .7); f = a + dx * R.uniform(.3, .7); M.face([(a, c, z), (e, c, z), (f, d, z), (a, d, z)], col); M.face([(e, c, z), (b, c, z), (b, d, z), (f, d, z)], R.choice(cols))
            else: M.face([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], col)


def oct8(M, x, y, z, r, col, f=1):
    p = [(x + r, y, z), (x, y + r, z), (x - r, y, z), (x, y - r, z)]; t, b = (x, y, z + r * f), (x, y, z - r * f)
    for k in range(4): M.face([p[k], p[(k + 1) % 4], t], col); M.face([p[(k + 1) % 4], p[k], b], col)


def niwaki(M, x, y, h, lod, seed=1, col=('#3f5f34', '#4a6d3a', '#375530')):
    """A clipped garden pine: a bent trunk, flat clouds of needles."""
    if lod == 2: bar(M, (x, y, -.3), (x, y, h * .7), .14, KI_D, 3); [oct8(M, x + o, y, h * t, h * .26, col[0], .3) for o, t in ((.4, .55), (-.4, .75), (0, .95))]; return
    R = random.Random(seed); n = seg(lod, 8, 6, 4); bar(M, (x, y, -.3), (x + .3, y, h * .5), .14, KI_D, 5); bar(M, (x + .3, y, h * .5), (x - .1, y + .1, h * .95), .1, KI_D, 4)
    for k in range(5 if lod < 2 else 3): a = k * 2.4; t = .45 + k * .14; r = (1.5 - k * .2) * h / 4.4; dome(M, x + math.cos(a) * (1.3 - t) * 1.2, y + math.sin(a) * (1.3 - t) * 1.2, h * t, [(r * .8, 0), (r, .22), (r * .55, .55), (0, .62)], R.choice(col), n)


def skirt(M, x0, x1, y0, y1, z, over, rise, col, lod):
    """A lean-to roof all round between two storeys."""
    a, b, c, d = x0 - over, x1 + over, y0 - over, y1 + over; i = .5; P = [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]; Q = [(x0 + i, y0 + i, z + rise), (x1 - i, y0 + i, z + rise), (x1 - i, y1 - i, z + rise), (x0 + i, y1 - i, z + rise)]
    for k in range(4): j = (k + 1) % 4; M.face([P[k], P[j], Q[j], Q[k]], col); lod < 2 and bar(M, P[k], Q[k], .11, KAWARA_D, 4)
    M.face([(x, y, z - .1) for x, y, _ in P][::-1], KI_D); [bx(M, *q, z - .12, z + .04, KAWARA_D) for q in ((a, b, d - .12, d), (a, b, c, c + .12), (a, a + .12, c, d), (b - .12, b, c, d))] if lod < 2 else None


def shoji(M, x0, x1, Y, z0, z1, lod, n=4, frame='#8a7a66', s=1):
    """Sliding windows: dark glass in a light frame, a rail under them."""
    bx(M, x0, x1, Y, Y + s * .05, z0, z1, '#53646c', skip=('s' if s > 0 else 'n',))
    if lod == 2: return
    for k in range(n + 1): x = x0 + (x1 - x0) * k / n; bx(M, x - .05, x + .05, Y, Y + s * .1, z0, z1, frame, skip=('b', 't'))
    for z in (z0, z1) if lod else (z0, z0 + (z1 - z0) * .45, z1): bx(M, x0 - .05, x1 + .05, Y, Y + s * .1, z - .05, z + .05, frame)


def minka(M, x0, x1, y0, y1, floors, lod, low=YAKI, up=SHIKKUI, roof=KAWARA, kind='irimoya', rise=2.3, front=1, porch=True):
    """An island house: charred cedar below, plaster above, a skirt of tiles between, the sea's low heavy roof on top."""
    h = 2.9; bx(M, x0 - .1, x1 + .1, y0 - .1, y1 + .1, -3, .4, ISHI_D, skip=('b',)); bx(M, x0, x1, y0, y1, .4, h, low, skip=('b', 't')); w = x1 - x0
    if lod == 0 and low == YAKI: [bx(M, x0 - .03, x1 + .03, s - .03 if s < 0 else s, s if s < 0 else s + .03, z, z + .06, YAKI_L) for s in (y0, y1) for z in (1.0, 1.75, 2.5)]
    Y = y1; shoji(M, x0 + w * .34, x1 - .5, Y, .5, 2.5, lod, 6); bx(M, x0 + w * .08, x0 + w * .26, Y, Y + .06, .4, 2.5, '#8a6a48'); shoji(M, x0 + 1, x1 - 1, y0, 1.2, 2.4, lod, 4, s=-1)
    if porch: bx(M, x0 + w * .32, x1 - .3, Y, Y + .95, .38, .5, KI_L); bx(M, x0 + w * .04, x0 + w * .3, Y, Y + 1.2, 0, .18, ISHI_L)
    if lod < 2:
        for s, X in ((-1, x0), (1, x1)): m = (y0 + y1) / 2; bx(M, X if s > 0 else X - .05, X + .05 if s > 0 else X, m - 1.2, m + 1.2, 1.2, 2.4, '#53646c'); bx(M, X if s > 0 else X - .08, X + .08 if s > 0 else X, m - 1.3, m + 1.3, 1.1, 1.2, '#8a7a66')
    if floors == 1: kawara(M, x0, x1, y0, y1, h, rise, 1.0, lod, roof, .22, kind); return h + rise
    skirt(M, x0, x1, y0, y1, h - .1, 1.0, .75, roof, lod); a, b, c, d = x0 + .5, x1 - .5, y0 + .5, y1 - .5; z = h + .5; bx(M, a, b, c, d, h, z + 2.4, up, skip=('b',)); bx(M, a - .03, b + .03, c - .03, d + .03, z + 2.2, z + 2.4, KI_D, skip=('b', 't'))
    shoji(M, a + .7, b - .7, d, z + .55, z + 1.9, lod, 6); shoji(M, a + 1, b - 1, c, z + .6, z + 1.8, lod, 4, s=-1)
    if lod < 2: bx(M, a + .5, b - .5, d + .1, d + .55, z + .3, z + .4, '#8a9498'); [bx(M, a + .5 + k * (b - a - 1) / 10 - .02, a + .5 + k * (b - a - 1) / 10 + .02, d + .5, d + .55, z + .3, z + 1.1, '#8a9498', skip=('b', 't')) for k in range(11 if lod == 0 else 0)]; bx(M, a + .5, b - .5, d + .48, d + .56, z + 1.05, z + 1.12, '#8a9498')
    kawara(M, a, b, c, d, z + 2.4, rise, 1.0, lod, roof, .25, kind); return z + 2.4 + rise


def blockwall(M, x0, x1, y, h, lod, kind='block'):
    """The wall to the lane: concrete blocks, or white plaster over boards under its own little roof."""
    if kind == 'block':
        bx(M, x0, x1, y - .08, y + .08, -2.5, h, CONC, skip=('b',)); bx(M, x0, x1, y - .12, y + .12, h, h + .1, CONC_D)
        if lod == 0: [bx(M, x0, x1, y + .08, y + .09, z, z + .03, CONC_D, skip=('s', 'e', 'w')) for z in (.35, .75, 1.15) if z < h]; [bx(M, x - .16, x + .16, y + .08, y + .1, h - .35, h - .05, '#6f6d64') for x in [x0 + 1 + k * 2.4 for k in range(int((x1 - x0 - 1) / 2.4) + 1)]]
    else:
        bx(M, x0, x1, y - .13, y + .13, -2.5, h, SHIKKUI, skip=('b',)); bx(M, x0, x1, y - .17, y + .17, -2.5, .75, YAKI if kind == 'yaki' else ISHI, skip=('b',)); z = h
        for s in (-1, 1): q = [(x0 - .1, y + s * .5, z), (x1 + .1, y + s * .5, z), (x1 + .1, y, z + .34), (x0 - .1, y, z + .34)]; M.face(q if s < 0 else q[::-1], KAWARA)
        bx(M, x0 - .1, x1 + .1, y - .46, y + .46, z - .06, z, KI_D); bar(M, (x0 - .12, y, z + .38), (x1 + .12, y, z + .38), .1, KAWARA_D, 5)


def tub(M, x, y, r, col, lod, z=0):
    cyl(M, x, y, z, z + r * 1.1, r * .8, '#a4684a', 6, r); oct8(M, x, y, z + r * 1.7, r * 1.1, col) if lod < 2 else None


def buoys(M, x, y, lod, seed=1, n=14):
    R = random.Random(seed)
    for k in range((n, n // 2, 2)[lod]): a, r = R.uniform(0, 6.28), R.uniform(0, 1.2); oct8(M, x + math.cos(a) * r, y + math.sin(a) * r, .25 + (1.25 - r) * .5, .28, R.choice(('#e0762a', '#e0762a', '#f0ece0', '#2f2f31', '#d9a12e')))


def crates(M, x, y, lod, seed=1, deg=0):
    R = random.Random(seed)
    for i in range(3):
        for j in range(2):
            for k in range(R.randrange(1, 5) if lod < 2 else 2): a = x + i * .85 - .85; b = y + j * .6; bx(M, a - .38, a + .38, b - .26, b + .26, k * .34, k * .34 + .3, R.choice(('#2f6fb0', '#2f6fb0', '#e2b23a', '#c8503a', '#dfe3e2')), skip=('b',))


def nets(M, x0, x1, y, lod, col='#3f7f86'):
    """Nets hung to dry over a rail, floats along their edge."""
    n = (8, 4, 2)[lod]; w = x1 - x0; [bar(M, (x, y, -.4), (x, y, 2.3), .06, KI, 4) for x in (x0, (x0 + x1) / 2, x1)]; bar(M, (x0, y, 2.3), (x1, y, 2.3), .05, KI_L, 4)
    for k in range(n):
        u, v = x0 + w * k / n, x0 + w * (k + 1) / n; f = lambda t: .42 + .12 * math.sin(t * 2.3) * (1 if lod < 2 else 0); g = lambda t: .25 + .25 * math.sin(t * 1.7 + 1)
        for s in (-1, 1): q = [(u, y + s * f(u), g(u)), (v, y + s * f(v), g(v)), (v, y, 2.36), (u, y, 2.36)]; q = q if s < 0 else q[::-1]; c = (col, '#35707a', '#4a8c90')[k % 3]; M.face(q, c); M.face(q[::-1], c)
        lod == 0 and [oct8(M, (u + v) / 2, y + s * (f(u) + .06), g(u) + .05, .11, '#e8e2d0') for s in (-1, 1)]


def shed(M, x0, x1, y0, y1, h, lod, wall='#8fa3a6', roof='#7a5a48', rust='#9a6a4a', open_=True):
    """A corrugated-iron net shed: patched sheets, open to the front."""
    n = (8, 4, 2)[lod]; R = random.Random(int(x0 * 7 + h * 3)); cs = (wall, wall, rust, '#a3b2b2')
    for k in range(n): a, b = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n; c = R.choice(cs); M.face([(x1, a, -1.5), (x1, b, -1.5), (x1, b, h), (x1, a, h)], c); c = R.choice(cs); M.face([(x0, b, -1.5), (x0, a, -1.5), (x0, a, h), (x0, b, h)], c)
    bx(M, x0, x1, y0, y0 + .1, -1.5, h, wall, skip=('b',)); bx(M, x0, x1, y1 - 1.2, y1 - 1.1, 2.4 if open_ else -1.5, h, rust if open_ else wall); bx(M, x0 + .1, x1 - .1, y0 + .1, y1 - .1, .02, .04, '#6f6a60')
    for k in range(n): a, b = x0 - .5 + (x1 - x0 + 1) * k / n, x0 - .5 + (x1 - x0 + 1) * (k + 1) / n; m = (y0 + y1) / 2; c = R.choice((roof, roof, '#8a6a54', '#6a5548')); M.face([(a, y1 + .6, h - .1), (a, m, h + 1.3), (b, m, h + 1.3), (b, y1 + .6, h - .1)][::-1], c); M.face([(a, y0 - .4, h - .1), (b, y0 - .4, h - .1), (b, m, h + 1.3), (a, m, h + 1.3)], c)
    for X, s in ((x0, -1), (x1, 1)): q = [(X, y0, h - .05), (X, y1, h - .05), (X, (y0 + y1) / 2, h + 1.2)]; M.face(q if s > 0 else q[::-1], wall)
    M.face([(x0 - .5, y0 - .4, h - .14), (x0 - .5, y1 + .6, h - .14), (x1 + .5, y1 + .6, h - .14), (x1 + .5, y0 - .4, h - .14)], '#4a443c')


YARD = (CONC, CONC_D, '#9d9a8d', '#b0aa98', '#989184')
EARTH = ('#a39578', '#968a70', '#ad9f82', '#9c9072')


def apron(M, x0, x1, y0, y1, lod, seed=1, fall=.15):
    """The worn concrete between a wall and the road: small bays and patches, no two quite alike, a kerb's face to the road."""
    R = random.Random(seed); n, m = ((20, 3), (8, 2), (2, 1))[lod]; z = lambda y: .04 - fall * (y - y0) / (y1 - y0); X = lambda i, j: x0 + (x1 - x0) * i / n + (R.uniform(-.3, .3) if 0 < i < n and lod == 0 else 0)
    G_ = [[(X(i, j), y0 + (y1 - y0) * j / m + (R.uniform(-.12, .12) if 0 < j < m and lod == 0 else 0)) for j in range(m + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(m): q = [G_[i][j], G_[i + 1][j], G_[i + 1][j + 1], G_[i][j + 1]]; M.face([(x, y, z(y)) for x, y in q], R.choice(('#a5a193', '#a19d8f', '#a9a597', '#9d998b', '#a39e8e', '#989486', '#a6a08f', '#8f8b7e')))
    M.face([(x1, y1, z(y1)), (x0, y1, z(y1)), (x0, y1, -1.3), (x1, y1, -1.3)][::-1], CONC_D)


def mura(lod):
    """A fisherman's house behind its plaster wall: two storeys of charred cedar and white, a storehouse, the garden pine over the lane."""
    M = K.Mesh(f'mura-{lod}'); bx(M, -12, 12, -8.5, 8.4, -3, .03, CONC_D, skip=('b', 't')); slabs(M, -12, 12, -8.5, 8.4, .03, EARTH, 2.4, lod, 3); apron(M, -12, 12, 8.4, 11, lod, 97)
    minka(M, -5.5, 5.5, -6.8, .6, 2, lod); bx(M, 7, 11.4, -6.6, .2, -2.5, 4.2, SHIKKUI, skip=('b',)); bx(M, 6.95, 11.45, -6.65, .25, -2.5, 1.5, YAKI, skip=('b', 't')); bx(M, 8.6, 9.8, .2, .34, .1, 2.3, KI_D); gable(M, 7, 11.4, -6.6, .2, 4.2, 1.7, .6, KAWARA, SHIKKUI, along='y')
    blockwall(M, -11.9, -2, 8.1, 1.9, lod, 'yaki'); blockwall(M, 1.2, 11.9, 8.1, 1.9, lod, 'yaki'); [bx(M, x - .16, x + .16, 7.9, 8.25, -1, 2.7, KI_D) for x in (-2, 1.2)]
    skirt(M, -2.1, 1.3, 7.7, 8.4, 2.65, .6, .75, KAWARA, 1 if lod < 2 else 2); slabs(M, -1.4, .6, .9, 8, .07, (ISHI_L, ISHI), 1.4, lod, 5)
    niwaki(M, 4.6, 5.6, 5.0, lod, 4); niwaki(M, -7.6, 4.4, 3.6, lod, 7); [lod < 2 and tub(M, x, 2.6, .3, c, lod) for x, c in ((-3.4, '#d8607a'), (-4.4, '#4f7a3a'), (3.0, '#e8c24a'))]
    for x, r in ((-10.2, 1.0), (-9, .8), (9.6, .9), (7.9, .75)): dome(M, x, 6.2, 0, [(r * .9, 0), (r, r * .6), (r * .6, r * 1.2), (0, r * 1.35)], '#4f7038', seg(lod, 8, 6, 4))
    if lod < 2:                                             # the washing out
        for y in (2.4,): [bar(M, (x, y, 0), (x, y, 2.2), .05, '#8a9498', 4) for x in (6.6, 11)]; bar(M, (6.6, y, 2.15), (11, y, 2.15), .03, '#c9cdcf', 4)
        for k, c in enumerate((WHITE, '#9ac0d8', WHITE, '#e8b0b8')): q = [(7 + k, 2.42, 1.1), (7.8 + k, 2.42, 1.1), (7.8 + k, 2.4, 2.12), (7 + k, 2.4, 2.12)]; M.face(q, c); M.face(q[::-1], c)
    return M


def murab(lod):
    """Two houses side by side behind a block wall, close as island lanes are: one low under brown tiles, one tall; pots along the lane, a little truck."""
    M = K.Mesh(f'murab-{lod}'); bx(M, -12, 12, -8.5, 8.4, -3, .03, CONC_D, skip=('b', 't')); slabs(M, -12, 12, -8.5, 8.4, .03, YARD, 2.4, lod, 8); apron(M, -12, 12, 8.4, 11, lod, 98)
    minka(M, -11, -2.4, -6.6, 1.4, 1, lod, low='#d8cbb0', roof='#5f5650', rise=2.5); minka(M, 1.6, 9.4, -7, .2, 2, lod, low='#cfc6b4', up='#6a5a48', roof='#555d66')
    bx(M, -11.6, -10.9, 1.6, 2.2, 0, 1.4, '#c9cdcf'); blockwall(M, -11.9, -3.4, 8.1, 1.3, lod); blockwall(M, 5.4, 11.9, 8.1, 1.3, lod)
    for k in range(6 if lod < 2 else 0): tub(M, -11 + k * 1.3, 8.75, .26, ('#d8607a', '#4f7a3a', '#e8c24a', '#f0e8f0', '#4f7a3a', '#e07a4a')[k], lod)
    lod < 2 and stamp(M, keitora(max(lod, 1)), 2.2, 5.4, .05, 0); niwaki(M, -6.4, 5.4, 4.2, lod, 11)
    [citrus(M, x, 5.2, .4, 1.2, lod, random.Random(int(x * 3)), 10) for x in (9.2, 11)]
    if lod < 2: [cyl(M, 9.9, -2 - k * .6, 0, 1.2, .22, '#b8bcc0', 7, .18) for k in (0, 1)]; bar(M, (9.6, -7.2, 7), (9.6, -7.2, 9.9), .04, '#8a9498', 3); [bar(M, (9.1, -7.2, z), (10.1, -7.2, z), .025, '#8a9498', 3) for z in (9.2, 9.5, 9.8)]
    return M


def murac(lod):
    """The net-mender's yard: an iron shed, nets over their rails, floats and crates, the low house at the back."""
    M = K.Mesh(f'murac-{lod}'); bx(M, -12, 12, -8.5, 8.4, -3, .03, CONC_D, skip=('b', 't')); slabs(M, -12, 12, -8.5, 8.4, .03, YARD, 2.4, lod, 15); apron(M, -12, 12, 8.4, 11, lod, 99)
    minka(M, -10.8, -.6, -7.6, -1, 1, lod, roof='#555d66', rise=2.6); shed(M, 2.4, 11, -7.4, .6, 3.4, lod); nets(M, -10.6, -3.6, 4.6, lod); nets(M, -9.8, -4.6, 6.9, lod, '#4a6a9a')
    if lod == 2: return M
    buoys(M, -1.2, 4.4, lod, 3, 18); crates(M, 2.8, 4.6, lod, 4); crates(M, 6, 6.2, lod, 9); crates(M, 4.6, -3, min(lod + 1, 2), 6)
    stamp(M, gyosen(max(lod, 1)), 9, 4.2, .35, 12, .62); [bx(M, 7.9, 10.1, y - .12, y + .12, 0, .5, KI_D) for y in (2.6, 5.6)]
    for k in range(9 if lod == 0 else 4 if lod == 1 else 0): cyl(M, 1.2 + (k % 3) * .5, 1.4 + (k // 3) * .5, .03, .5, .17, '#a4603e', 6, .21)                 # (octopus pots)
    return M


def citrus(M, x, y, z, r, lod, R, fruit=9):
    """An orange tree: a low round head of ragged leaf, every tuft its own green, the fruit small among them."""
    n, rings = ((11, 6), (8, 4), (5, 3))[lod]; lod < 2 and cyl(M, x, y, z - .5, z + .35, .12, KI, 4); P = []
    for j in range(rings + 1):
        t = j / rings; q = math.sin(math.pi * (.16 + .84 * t)) if t < 1 else 0; h = r * (.12 + 1.5 * (1 - math.cos(math.pi * (.12 + .88 * t))) / 2)
        P.append([(x + math.cos((k + .5 * (j % 2)) / n * math.tau) * r * q * (w := 1 + (R.uniform(-.17, .13) if lod < 2 else 0)), y + math.sin((k + .5 * (j % 2)) / n * math.tau) * r * q * w, z + h + (R.uniform(-.09, .09) * r if lod < 2 and 0 < j < rings else 0)) for k in range(n)])
    for j in range(rings):
        dk = ('#2c4f28', '#335a2d', '#3a6431') if j < rings * .4 else ('#3f6d35', '#4a7a3b', '#376230', '#568643') if j < rings * .75 else ('#54853f', '#628f48', '#497a39')
        for k in range(n):
            a, b, c, d = P[j][k], P[j][(k + 1) % n], P[j + 1][(k + 1) % n], P[j + 1][k]
            if j == rings - 1: M.face([a, b, d], R.choice(dk)); continue
            if j % 2: M.face([a, b, c], R.choice(dk)); M.face([a, c, d], R.choice(dk))
            else: M.face([a, b, d], R.choice(dk)); M.face([b, c, d], R.choice(dk))
    for _ in range((fruit, fruit // 2, 0)[lod]): a, t = R.uniform(0, math.tau), R.uniform(.3, .78); q = math.sin(math.pi * (.16 + .84 * t)) * r * 1.0; oct8(M, x + math.cos(a) * q, y + math.sin(a) * q, z + r * (.12 + 1.5 * (1 - math.cos(math.pi * (.12 + .88 * t))) / 2), .085, R.choice(('#d9822a', '#e0912f', '#cf7424')))


def danbata(lod):
    """Citrus terraces climbing away from the road: three dry-stone walls, a row of fruiting trees on each, grass paths."""
    M = K.Mesh(f'danbata-{lod}'); R = random.Random(31); H = ((5.8, 1.25), (1.2, 2.9), (-3.4, 4.6)); X = 9
    for i, (y, z) in enumerate(H):
        yb = H[i + 1][0] if i < 2 else -8.6; zf = H[i - 1][1] if i else -2.6; n = (11, 6, 1)[lod]; m = (3, 2, 1)[lod]; hh = z - max(zf, -.6)
        for k in range(n):
            for r in range(m):
                a, b = -X + 2 * X * k / n, -X + 2 * X * (k + 1) / n; o = .35 * (r % 2) if lod == 0 and 0 < k else 0; o2 = .35 * (r % 2) if lod == 0 and k < n - 1 else 0; z0, z1 = z - hh * (m - r) / m, z - hh * (m - r - 1) / m; z0 = zf if r == 0 else z0; e = lambda q: (z - q) * .16
                M.face([(b + o2, y + e(z0), z0), (a + o, y + e(z0), z0), (a + o, y + e(z1), z1), (b + o2, y + e(z1), z1)], R.choice((ISHI, ISHI_L, '#9a8f7a', '#a89c84', '#857c6c')))
        slabs(M, -X, X, yb, y, z, ('#8a9a50', '#95a35a', '#a39a68', '#7f914a'), 2.2, lod, 40 + i)
        u, v = (4, 4) if lod == 0 else (1, 1)                 # the ends: fitted stone too, a group's last one is seen from the side
        for s in (-1, 1):
            for e in range(u):
                for f in range(v): a, b, c, d = y + (yb - y) * e / u, y + (yb - y) * (e + 1) / u, -2.6 + (z + 2.6) * f / v, -2.6 + (z + 2.6) * (f + 1) / v; q = [(s * X, a, c), (s * X, b, c), (s * X, b, d), (s * X, a, d)]; M.face(q[::-1] if s > 0 else q, R.choice((ISHI, '#9a8f7a', '#a89c84', '#857c6c', '#8f8468')))
        for k in range(4):
            r = R.uniform(1.3, 1.62); citrus(M, -6.9 + k * 4.6 + R.uniform(-.4, .4), (y + yb) / 2 + R.uniform(-.3, .3), z, r, lod, R)
    return M


def danbatab(lod):
    """…and with the growers' monorail up through them: its rack, the little engine and its crates of fruit."""
    M = danbata(lod); M.name = f'danbatab-{lod}'; P = [(1.0, 7.4, .9), (1.0, 5.4, 1.9), (1.0, .6, 3.6), (1.0, -4.0, 5.3), (1.0, -8.4, 5.9)]
    for p, q in zip(P, P[1:]): bar(M, p, q, .07, '#8f9aa0', 4)
    for x, y, z in P: bar(M, (x, y, z), (x, y, z - 1.4), .05, '#7a868c', 4)
    bx(M, .6, 1.4, 4.2, 5.2, 2.25, 2.95, '#c8503a'); bx(M, .5, 1.5, 2.2, 4.0, 2.75, 2.85, '#5f666a'); [bx(M, .6 + i * .45, 1.0 + i * .45, 2.4 + j * .5, 2.82 + j * .5, 2.85 + .1 * (1 - j / 3), 3.25 + .1 * (1 - j / 3), '#b8944e') for i in (0, 1) for j in range(3)] if lod < 2 else None
    for k in range(6 if lod < 2 else 2): x = 2.6 + (k % 3) * .62; z = 1.25 + (k // 3) * .36; bx(M, x - .28, x + .28, 4.9, 5.35, z, z + .33, '#b8944e'); bx(M, x - .24, x + .24, 4.95, 5.3, z + .33, z + .38, '#cf7a2a')
    return M


def ship(M, x, y, z, L, B, hull, trim, lod, deg=0, house=WHITE, boot='#a3483a', cargo=None, free=1.6, aft=True):
    """A steel vessel of any size: raked bow, sheer, boot-topping, bulwark, a stepped house with its bridge windows, a funnel, masts. Bow to +y."""
    T = K.Mesh('s'); n = (14, 9, 6)[lod]; h, P = L / 2, []
    for k in range(n): t = k / (n - 1) * 2 - 1; b = B / 2 * (1 - max(0, (t - .35) / .65) ** 2.3) * (1 if t > -.82 else .9 + (t + 1) * .55); P.append((t * h * (1 + .0 * t), max(.02, b), free * (1 + .95 * max(0, t) ** 3 + .12 * max(0, -t) ** 2)))
    rake = lambda a, zz: a + max(0, a / h - .6) * L * .05 * zz / free
    for (a, b, s), (a2, b2, s2) in zip(P, P[1:]):
        for sd in (-1, 1):
            for z0, z1, w0, w1, c in ((-free * .6, free * .12, .8, .92, boot), (free * .12, free * .8, .92, 1, hull), (free * .8, None, 1, 1.02, trim)):
                zz, zz2 = (z1, z1) if z1 is not None else (s, s2); q = [(sd * b * w1, rake(a, zz), zz), (sd * b * w0, rake(a, z0), z0), (sd * b2 * w0, rake(a2, z0), z0), (sd * b2 * w1, rake(a2, zz2), zz2)]; T.face(q if sd < 0 else q[::-1], c)
        T.quad((-b, rake(a, s), s - free * .18), (b, rake(a, s), s - free * .18), (b2, rake(a2, s2), s2 - free * .18), (-b2, rake(a2, s2), s2 - free * .18), '#8a6a56' if cargo else '#9ab0b4')
    a, b, s = P[0]; T.quad((-b, a, s), (b, a, s), (b * .8, a, -free * .6), (-b * .8, a, -free * .6), hull)
    w = B * .42; y0, y1 = (-h * .92, -h * .55) if aft else (-h * .6, h * .35); lv = 3 if L > 40 else 1; q = free * .8; H = 2.6 if L > 30 else 2.2
    for k in range(lv): i = k * .6; bx(T, -w + i * .4, w - i * .4, y0 + i, y1 - i, q + k * H, q + (k + 1) * H, house, skip=('b',)); bx(T, -w + i * .4 - .05, w - i * .4 + .05, y0 + i - .05, y1 - i + .06, q + k * H + H * .45, q + k * H + H * .8, '#33424c', skip=('b', 't'))
    t = q + lv * H; bx(T, -w * 1.1, w * 1.1, y0 + lv * .5, y1 - lv * .5 + .3, t, t + .2, trim); m = (y0 + y1) / 2; cyl(T, 0, m - (y1 - y0) * .22, t, t + (H * 1.1 if L > 20 else .55), B * .09 + .15 if L > 20 else .16, trim, seg(lod, 8, 6, 5)); bar(T, (0, m + .6, t), (0, m + .6, t + H * 1.7), .07 + L * .001, '#c9cdcf', 4); bar(T, (0, h * .7, s), (0, h * .7, s + H * 2.4), .07 + L * .001, '#c9cdcf', 4)
    if cargo:
        for k in range(3): u = -h * .42 + k * h * .36; bx(T, -B * .33, B * .33, u, u + h * .31, free * .7, free * 1.55, cargo, skip=('b',)); lod < 2 and [bx(T, -B * .34, B * .34, u + h * .31 * j / 4 - .1, u + h * .31 * j / 4 + .1, free * 1.5, free * 1.6, trim) for j in range(5)]
    stamp(M, T, x, y, z, deg)


def boat(M, x, y, z, lod, deg, stripe='#2f6fa8', canopy=None):
    """A white island fishing boat at its mooring: high bow, coloured sheer, wheelhouse, lamps on a line."""
    T = K.Mesh('b'); ship(T, 0, 0, 0, 10.5, 2.9, '#f2f1ec', stripe, lod, free=1.0, house='#f2f1ec', boot='#3f6f5a' if stripe != '#3f8a5a' else '#a3483a')
    if lod < 2: bar(T, (0, -2.2, 4.1), (0, 3.6, 3.3), .03, IRON, 3); [oct8(T, 0, -1.5 + k * 1.2, 3.75 - k * .15, .16, '#f4ecd0') for k in range(5)]; [oct8(T, s * 1.5, yy, .55, .24, '#e0762a') for s in (-1, 1) for yy in (-2, .6)]
    if canopy: q = [(-1.3, -.5, 2.3), (1.3, -.5, 2.3), (1.2, 2.6, 2.1), (-1.2, 2.6, 2.1)]; T.face(q, canopy); T.face(q[::-1], canopy)
    stamp(M, T, x, y, z, deg)


def tetra(M, x, y, z, s, deg, c='#b0ada0'):
    a = math.radians(deg)
    for dx, dy, dz in ((0, 0, 1), (math.cos(a), math.sin(a), -.35), (math.cos(a + 2.09), math.sin(a + 2.09), -.35), (math.cos(a + 4.19), math.sin(a + 4.19), -.35)): bar(M, (x, y, z), (x + dx * s, y + dy * s, z + dz * s), s * .3, c, 5)


def gyoko(lod):
    """A fishing harbour: the worn quay along the road, boats on its piles, nets, floats, the ice house under its blue roof, and the breakwater's arm with
    its red light. Its apron at the road's height, the water two metres under it."""
    M = K.Mesh(f'gyoko-{lod}'); W = SEAW; bx(M, -27, 27, -5.5, 7, -7, 0, CONC_D, skip=('b', 't')); slabs(M, -27, 27, -5.5, 7, 0, YARD, 2.7, lod, 21); bx(M, -27, 27, -5.6, -5.0, -.02, .22, CONC_LL)
    for k in range((18, 9, 0)[lod]): x = -26 + k * 52 / (18 if lod == 0 else 9); bx(M, x - .22, x + .22, -5.85, -5.5, -1.5, -.15, '#2b2c2e')
    for k in range(7 if lod < 2 else 0): x = -24 + k * 8; cyl(M, x, -4.6, 0, .45, .16, '#5f666a', 6, .22)
    # the arm, its light, its blocks of concrete
    bx(M, 21, 25, -36, -5.5, -7, .9, CONC, skip=('b',)); bx(M, 24.2, 25.2, -36, -5.5, .9, 2.0, CONC_LL); bx(M, -6, 25, -40, -36, -7, .9, CONC_D, skip=('b',)); bx(M, -6, 25.2, -40.2, -39.2, .9, 2.0, CONC_LL)
    cyl(M, -4, -38, .9, 1.5, 1.1, CONC_LL, 8); cyl(M, -4, -38, 1.5, 6.2, .55, '#c8343a', seg(lod, 9, 7, 5), .42); cyl(M, -4, -38, 6.2, 6.4, .8, '#c8343a', 8); cyl(M, -4, -38, 6.4, 7.1, .32, WHITE, 6); cyl(M, -4, -38, 7.1, 7.5, .42, '#c8343a', 6, .08)
    R = random.Random(5)
    for k in range((26, 12, 0)[lod]): s = R.random() < .45; tetra(M, 27 + R.uniform(-.6, 1.8) if s else R.uniform(-6, 26), R.uniform(-38, -8) if s else -42 + R.uniform(-1.4, .6), W + R.uniform(0, .9), 1.5, R.uniform(0, 120), R.choice(('#b0ada0', '#a29f92', '#bcb9ad')))
    # the boats, stern to the quay
    for x, d, st, cp in ((-23, 180, '#2f6fa8', None), (-18.6, 183, '#3f8a5a', '#c9a45a'), (-13.8, 178, '#2f6fa8', None), (-4.6, 181, '#b8423a', None), (.4, 179, '#2f6fa8', '#5f8fb0'), (9.6, 182, '#3f8a5a', None), (14.4, 178, '#2f6fa8', None)): boat(M, x, -12.2, W, lod, d, st, cp)
    boat(M, 18.2, -24, W, lod, 2, '#b8423a')
    # on the quay
    shed(M, 12.4, 22, -2.4, 4.2, 3.6, lod, wall='#c3cccb', roof='#3f6f9a', rust='#b3bfbf'); nets(M, -25, -17.5, 1.2, lod); nets(M, -24, -18.6, 3.8, lod, '#4a6a9a'); buoys(M, -14.6, 1.6, lod, 8, 22); crates(M, -9.6, 1.2, lod, 2); crates(M, -5.4, 2.6, lod, 12); crates(M, 9.6, -.8, lod, 22); buoys(M, 5.6, 3.6, lod, 18, 14)
    cyl(M, 1.6, -3.6, 0, 3.2, .16, '#c8503a', 6); bar(M, (1.6, -3.6, 3.1), (1.6, -8.2, 4.6), .11, '#c8503a', 5); bar(M, (1.6, -8, 4.5), (1.6, -8, 1.4), .025, IRON, 3); stamp(M, keitora(max(lod, 1)), 6, .6, .02, 70)
    return M


def gyokob(lod):
    """A smaller landing: a stone-pitched slip with boats drawn up, a short mole, octopus pots, a net shed."""
    M = K.Mesh(f'gyokob-{lod}'); W = SEAW; bx(M, -17, 17, -4, 7, -7, 0, CONC_D, skip=('b', 't')); slabs(M, -17, 17, -4, 7, 0, YARD, 2.6, lod, 33)
    R = random.Random(9)
    for i in range((6, 3, 1)[lod]):                         # the slip down into the water
        n = (6, 3, 1)[lod]
        for j in range(n): a, b, c, d = -15 + 18 * i / ((6, 3, 1)[lod]), -15 + 18 * (i + 1) / ((6, 3, 1)[lod]), -4 - 10 * j / n, -4 - 10 * (j + 1) / n; z = lambda y: (y + 4) * .31; M.face([(a, d, z(d)), (b, d, z(d)), (b, c, z(c)), (a, c, z(c))], R.choice((ISHI, ISHI_L, ISHI_D, '#9a9488')) if j < n - 2 or lod else '#6a7a5a')
    for x in (-15, 3): q = [(x, -4, 0), (x, -14, -3.1), (x, -14, -7), (x, -4, -7)]; M.face(q, CONC_D); M.face(q[::-1], CONC_D)
    bx(M, 12, 15.4, -27, -4, -7, .7, CONC, skip=('b',)); bx(M, 14.8, 15.6, -27, -4, .7, 1.7, CONC_LL); cyl(M, 13.6, -25.6, .7, 4.6, .36, WHITE, 7, .28); cyl(M, 13.6, -25.6, 4.6, 5.2, .42, '#3f8a5a', 7, .1)
    stamp(M, gyosen(max(lod, 1)), -11, -7.6, -.85, 4); boat(M, -5.4, -8, -.75, lod, 177, '#3f8a5a'); boat(M, 7.6, -11, W, lod, 182, '#2f6fa8'); boat(M, 9, -20, W, lod, 5, '#b8423a', '#c9a45a'); boat(M, -2, -24, W, lod, 70, '#2f6fa8')
    shed(M, -16, -7.6, -1.6, 4.6, 3.2, lod, rust='#a8704e'); nets(M, -4.6, 2.6, 2.8, lod); buoys(M, 5.2, 1.8, lod, 4, 18); crates(M, 9, .6, lod, 5)
    for k in range(20 if lod == 0 else 8 if lod == 1 else 0): cyl(M, 12.2 + (k % 4) * .48, 1.4 + (k // 4) * .5, 0, .48, .17, R.choice(('#a4603e', '#9a5638', '#b06c48')), 6, .21)
    return M


def ikesu(lod):
    """Sea-bream cages: a raft of square frames on floats with nets over them, the feed hut, a tender alongside."""
    M = K.Mesh(f'ikesu-{lod}')
    for i in range(5):
        for j in range(2):
            x, y = -22 + i * 9, -5 + j * 9
            for a, b, c, d in ((x, x + 8.4, y, y + .7), (x, x + 8.4, y + 7.7, y + 8.4), (x, x + .7, y, y + 8.4), (x + 7.7, x + 8.4, y, y + 8.4)): bx(M, a, b, c, d, -.1, .45, ('#b8a684', '#a89670', '#c2b290')[(i + j) % 3], skip=('b',))
            for k in range(3 if lod == 0 else 0): [oct8(M, x + 1.6 + k * 2.6, yy, .1, .5, '#2f3a44') for yy in (y - .2, y + 8.6)]
            q = [(x + .7, y + .7, .3), (x + 7.7, y + .7, .3), (x + 7.7, y + 7.7, .3), (x + .7, y + 7.7, .3)]; M.face(q, ('#2f6670', '#35707a')[(i + j) % 2])
            if lod < 2: [bar(M, (x + u * 8 + .2, y + v * 8 + .2, .4), (x + u * 8 + .2, y + v * 8 + .2, 1.4), .05, '#e8e6dc', 4) for u in (0, 1) for v in (0, 1)]
    bx(M, 14.6, 19.6, -2, 3, .4, 3.0, '#cfd4d2', skip=('b',)); bx(M, 14.2, 20, -2.4, 3.4, 3, 3.2, '#3f6f9a'); bx(M, 14.55, 14.6, -.8, 1.2, .5, 2.5, '#53646c'); boat(M, 25.6, 4, 0, lod, 4, '#b8423a'); return M


def wake(M, L, B, lod):
    for s in (-1, 1):
        for k in range(5): a, b = L * (.42 - k * .42), L * (.42 - (k + 1) * .42); w = .9 + k * .55; o, o2 = B * .5 + max(0, .42 * L - a) * .13, B * .5 + max(0, .42 * L - b) * .13; q = [(s * o, a, .12), (s * (o + w), a - 1, .12), (s * (o2 + w), b - 1, .12), (s * o2, b, .12)]; M.face(q if s < 0 else q[::-1], ('#f4f8f8', '#e2eef0', '#cfe2e6', '#b4d2da', '#9ac2cc')[k])
    q = [(-B * .4, -L * .49, .1), (B * .4, -L * .49, .1), (B * .7, -L * 1.3, .1), (-B * .7, -L * 1.3, .1)]; M.face(q[::-1], '#cfe2e6')


def naiko(lod):
    """A coaster under way through the strait, its wake behind."""
    M = K.Mesh(f'naiko-{lod}'); ship(M, 0, 0, 0, 74, 12, '#2f4f74', '#e8e4d8', lod, house='#f0eee6', cargo='#8a4a3c', free=4.2); wake(M, 74, 12, lod); return M


def tanka(lod):
    """A little chemical tanker: a red-brown hull, pipes and a catwalk down her deck."""
    M = K.Mesh(f'tanka-{lod}'); ship(M, 0, 0, 0, 62, 10.5, '#8f3f34', '#e8e4d8', lod, house='#f4f1e8', free=3.6); wake(M, 62, 10.5, lod)
    for x in (-1.6, 0, 1.6): bar(M, (x, -12, 3.9), (x, 22, 4.0), .28, '#c8b27a', 5)
    bx(M, -.6, .6, -13, 24, 5, 5.15, '#d9dcd8'); [bx(M, -3.4, 3.4, y - .4, y + .4, 3, 4.6, '#5f8a7a') for y in (-6, 4, 14)]; return M


def feri(lod):
    """An island ferry: white over blue, the bridge forward, cars under her deck."""
    M = K.Mesh(f'feri-{lod}'); ship(M, 0, 0, 0, 46, 11, '#f4f3ee', '#2f6fb0', lod, house='#f4f3ee', boot='#2f5a8a', free=2.4, aft=False); bx(M, -5, 5, -19, 11, 2.2, 5.2, '#f4f3ee', skip=('b',)); bx(M, -5.05, 5.05, -17, 9, 3.2, 4.4, '#33424c', skip=('b', 't')); bx(M, -5.2, 5.2, -19.4, 11.6, 5.2, 5.5, '#2f6fb0'); wake(M, 46, 11, lod); return M


def gyosenw(lod):
    """Two fishing boats working the tide together."""
    M = K.Mesh(f'gyosenw-{lod}'); boat(M, 0, 0, 0, lod, 0); boat(M, 17, -12, 0, lod, 14, '#b8423a')
    T = K.Mesh('w'); wake(T, 11, 3, lod); stamp(M, T, 0, 0, 0, 0); stamp(M, T, 17, -12, 0, 14); return M


def uzu(lod):
    """The strait's tide rips: a whirlpool's broken rings and a long seam of white water."""
    M = K.Mesh(f'uzu-{lod}'); R = random.Random(17); n = 3 if lod < 2 else 2
    for arm in range(n):
        for k in range(16 if lod < 2 else 8):
            f = 1 if lod < 2 else 2; a, b = arm * math.tau / n + k * f * .33, arm * math.tau / n + (k + .92) * f * .33; r0, r1 = 3 + k * f * 1.5, 3 + (k + 1) * f * 1.5; w = .7 + .1 * k * f
            if R.random() < .12: continue
            M.face([(math.cos(a) * r0, math.sin(a) * r0, .3), (math.cos(a) * (r0 + w), math.sin(a) * (r0 + w), .3), (math.cos(b) * (r1 + w), math.sin(b) * (r1 + w), .3), (math.cos(b) * r1, math.sin(b) * r1, .3)], R.choice(('#eef6f6', '#d4e8ea', '#b9d9de')))
    for k in range(26 if lod < 2 else 12): x = -70 + k * 140 / (26 if lod < 2 else 12); y = 34 + 7 * math.sin(x * .05); l, w = R.uniform(3, 7), R.uniform(.5, 1.7); y += R.uniform(-4, 4); M.face([(x, y, .3), (x + l, y + R.uniform(-.6, .6), .3), (x + l * .9, y + w, .3), (x + l * .1, y + w, .3)], R.choice(('#eef6f6', '#d4e8ea')))
    cyl(M, 0, 0, .02, .2, 3.2, '#17526a', 10); return M


def jitensha(lod, w=1.9):
    """Twenty-four metres of the bridges' cycle way: a low steel rail beside the carriageway's gutter, warm worn asphalt with the blue line, joints, gullies. (Origin: the rail.)"""
    M = K.Mesh(f'jitensha-{lod}'); R = random.Random(3 + int(w * 10)); n = (8, 4, 2)[lod]
    for k in range(n):
        a, b = -12 + 24 * k / n, -12 + 24 * (k + 1) / n; M.face([(a, -w, .07), (b, -w, .07), (b, -.12, .07), (a, -.12, .07)], R.choice(('#8b8378', '#948b7e', '#857d73', '#8f877b'))); M.face([(a, .12, .03), (b, .12, .03), (b, .95, .03), (a, .95, .03)], R.choice(('#77797a', '#7f8080', '#707374')))
    bx(M, -12, 12, -w - .04, -w, -.35, .12, CONC_D, skip=('b',)); bx(M, -12, 12, -.12, .12, -.35, .2, CONC_LL, skip=('b',)); M.face([(-12, .95, -.3), (12, .95, -.3), (12, .95, .03), (-12, .95, .03)][::-1], CONC_D)
    M.face([(-12, -.62, .08), (12, -.62, .08), (12, -.4, .08), (-12, -.4, .08)], '#2f7fd0'); M.face([(-12, -w + .14, .08), (12, -w + .14, .08), (12, -w + .24, .08), (-12, -w + .24, .08)], '#e8e6dc')
    if lod == 2: return M
    bx(M, -12.06, -11.86, -w, .95, .03, .09, '#4f565a'); bx(M, -11.8, -11.72, -w, -.12, .06, .09, '#c9b27a')
    for k in range(8): x = -10.5 + k * 3; bx(M, x - .05, x + .05, -.05, .05, .2, .92, '#dfe3e0', skip=('b',)); lod == 0 and k % 4 == 1 and bx(M, x + 1.1, x + 1.7, .2, .5, .03, .045, '#3f4548')
    for z in (.52, .88): bx(M, -12, 12, -.04, .04, z, z + .07, '#dfe3e0')
    return M


def jitenshab(lod): M = jitensha(lod, 3.4); M.name = f'jitenshab-{lod}'; return M


def hausu(lod):
    """The market gardens of the reclaimed flats: three long plastic houses, rows of greens and turned earth beside them, a water tank."""
    M = K.Mesh(f'hausu-{lod}'); bx(M, -13, 13, -9, 8.6, -2.5, .03, '#8a7a5c', skip=('b', 't')); slabs(M, -13, 13, -9, 8.6, .03, ('#8f7f60', '#86765a', '#998a6a', '#8a8a58'), 2.4, lod, 81); n, m = (8, 6, 4)[lod], (8, 4, 1)[lod]
    for i in range(3):
        cx = -9.6 + i * 6.2; P = [(cx - 2.6 * math.cos(math.pi * k / n), .2 + 2.75 * math.sin(math.pi * k / n)) for k in range(n + 1)]
        for j in range(m):
            a, b = -8.4 + 15 * j / m, -8.4 + 15 * (j + 1) / m
            for (x0, z0), (x1, z1) in zip(P, P[1:]): M.face([(x0, a, z0), (x1, a, z1), (x1, b, z1), (x0, b, z0)][::-1], ('#dfe8e6', '#cfdcdb', '#e8eeea')[(i + j) % 3])
            lod < 2 and [bar(M, (x0, a, z0 + .03), (x1, a, z1 + .03), .045, '#8fa0a4', 3) for (x0, z0), (x1, z1) in zip(P, P[1:])]
        for y in (-8.4, 6.6): q = [(x, y, z) for x, z in P]; M.face(q[::-1] if y > 0 else q, '#c3d2d2'); q = [(cx - .8, y + .05 * (1 if y > 0 else -1), .05), (cx + .8, y + .05 * (1 if y > 0 else -1), .05), (cx + .8, y + .05 * (1 if y > 0 else -1), 2.1), (cx - .8, y + .05 * (1 if y > 0 else -1), 2.1)]; M.face(q[::-1] if y > 0 else q, '#8fa8ac')
    for k in range(5):
        x = 7.2 + k * 1.15; bx(M, x - .34, x + .34, -8, 7, .03, .2, '#6f5d44', skip=('b',))
        if lod < 2: [oct8(M, x, -7.4 + j * (1.0 if lod == 0 else 2), .34, .34, ('#5f8f3e', '#76a24a', '#4f7f38')[(j + k) % 3], .8) for j in range(15 if lod == 0 else 8)]
        else: bx(M, x - .3, x + .3, -8, 7, .2, .5, '#5f8f3e', skip=('b',))
    return M


def hashito(lod):
    """The bridges' lamp: a tapered steel mast, its arm out over the road, a small blue board with the metres to go over the sea."""
    M = K.Mesh(f'hashito-{lod}'); n = seg(lod, 8, 6, 4); bx(M, -.3, .3, -.3, .3, -.4, .35, '#9aa4a6'); cyl(M, 0, 0, .3, 8.6, .15, '#e3e7e4', n, .09); bar(M, (0, 0, 8.4), (0, 2.6, 9.3), .07, '#e3e7e4', 5); bx(M, -.16, .16, 2.3, 3.4, 9.22, 9.36, '#cfd5d4'); bx(M, -.12, .12, 2.5, 3.3, 9.18, 9.22, '#fff4d8'); return M


def buzai(M, x, y, lod, seed, deg=0):
    """A ship's block on its stools: frames, plate in red primer."""
    T = K.Mesh('z'); R = random.Random(seed); w, l, h = R.uniform(7, 10), R.uniform(8, 12), R.uniform(3.4, 5.6); c = R.choice(('#9c4a38', '#8a8f90', '#a3553f')); d = '#7d3c30' if c != '#8a8f90' else '#6f7577'
    [bx(T, sx * w * .35 - .5, sx * w * .35 + .5, sy * l * .35 - .5, sy * l * .35 + .5, 0, .9, '#c9b27a') for sx in (-1, 1) for sy in (-1, 1)]; bx(T, -w / 2, w / 2, -l / 2, l / 2, .9, 1.3, c); bx(T, -w / 2, -w / 2 + .25, -l / 2, l / 2, 1.3, h, c); bx(T, w / 2 - .25, w / 2, -l / 2, l / 2, 1.3, h, c); bx(T, -w / 2, w / 2, -l / 2, -l / 2 + .25, 1.3, h * .8, d)
    for k in range(6 if lod == 0 else 3 if lod == 1 else 0): yy = -l / 2 + (k + .7) * l / (6.4 if lod == 0 else 3.4); bx(T, -w / 2, w / 2, yy - .08, yy + .08, 1.3, 2.3, d); [bx(T, s * w / 2 - .35, s * w / 2 + .35, yy - .08, yy + .08, 1.3, h + .3, d) for s in (-1, 1)]
    stamp(M, T, x, y, 0, deg)


def staging(M, x, y0, y1, h, lod, s):
    """Scaffolding up a hull: poles, plank walks, green netting here and there."""
    n = (9, 5, 3)[lod]; R = random.Random(int(x * 3 + y0)); L = y1 - y0
    for k in range(n): y = y0 + L * k / (n - 1); [bar(M, (x + o, y, -.5), (x + o, y, h), .09, '#c9b27a', 3) for o in ((0, s * 1.5) if lod < 2 else (0,))]
    for z in [2.6 * (k + 1) for k in range(int(h / 2.6))]: bx(M, min(x, x + s * 1.5), max(x, x + s * 1.5), y0, y1, z, z + .12, '#b89a68')
    for k in range(n - 1):
        if R.random() < .4: a, b = y0 + L * k / (n - 1), y0 + L * (k + 1) / (n - 1); z = 2.6 * R.randrange(1, max(2, int(h / 2.6))); q = [(x + s * 1.6, a, z - 2.5), (x + s * 1.6, b, z - 2.5), (x + s * 1.6, b, z), (x + s * 1.6, a, z)]; c = R.choice(('#4f8a6a', '#3f7fa8', '#dfe3e0')); M.face(q, c); M.face(q[::-1], c)


def zosen(lod):
    """A shipyard's building berth, end-on to the road: a coaster on the blocks in red primer and grey plate inside her staging, hull blocks about her, worn plate floor."""
    M = K.Mesh(f'zosen-{lod}'); bx(M, -22, 22, -44, 14, -5, .02, CONC_D, skip=('b', 't')); slabs(M, -22, 22, -44, 14, .02, YARD + ('#8a7a6c', '#95816f'), 4, lod, 51)
    T = K.Mesh('h'); ship(T, 0, 0, 0, 72, 13.5, '#a04c3a', '#8d9294', lod, house='#dcd8cc', boot='#7d3c30', free=7.5); stamp(M, T, 0, -14, 5.6, 0)
    for k in range(9 if lod < 2 else 3): bx(M, -3, 3, -46 + k * (7.4 if lod < 2 else 24), -45 + k * (7.4 if lod < 2 else 24), 0, 1.4, '#8a6a48')
    staging(M, 7.3, -42, 6, 14, lod, 1); staging(M, -7.3, -42, 6, 14, lod, -1); buzai(M, 15.5, 5.5, lod, 2, 8); buzai(M, -15.6, 4, lod, 6, -6); buzai(M, 15.4, -12, lod, 9, 0); buzai(M, -15.5, -13, lod, 13, 90)
    for s in (-1, 1):
        for k in range(7 if lod == 0 else 3 if lod == 1 else 0): z = .1 + k * .14; bx(M, s * 8.5 - 1.6, s * 8.5 + 1.6, 9.5, 12.8, z, z + .09, ('#8a8f90', '#7a6a5e')[k % 2])
    return M


def jibu(lod):
    """A yard's level-luffing crane, forty metres up: striped tower on its travelling portal, the jib out over the berth."""
    M = K.Mesh(f'jibu-{lod}'); c, d = '#d8563a', '#efece2'
    for sx in (-1, 1):
        for sy in (-1, 1): bar(M, (sx * 4.5, sy * 4.5, 0), (sx * 1.8, sy * 1.8, 13), .5, c, 5); bx(M, sx * 4.5 - .7, sx * 4.5 + .7, sy * 4.5 - 1.3, sy * 4.5 + 1.3, -.6, 1.1, '#5f666a')
    for s in (-1, 1): bar(M, (s * 4.4, -4.4, 1.6), (s * 4.4, 4.4, 1.6), .28, c, 4); bar(M, (-3.2, s * 3.2, 6.4), (3.2, s * 3.2, 6.4), .25, c, 4)
    for k in range(4): cyl(M, 0, 0, 13 + k * 4, 17 + k * 4, 1.5, (d, c)[k % 2], seg(lod, 8, 6, 5))
    bx(M, -2.1, 2.1, -4.5, 2.6, 29, 32.4, d); bx(M, -2.15, 2.15, 1.4, 2.7, 30.2, 31.8, '#33424c'); A, B = (0, 2, 31.5), (0, 28, 46); n = (8, 5, 2)[lod]
    P = lambda t, o, q: (o, A[1] + (B[1] - A[1]) * t, A[2] + (B[2] - A[2]) * t + q)
    for o in (-.8, .8):
        for q in (0, 1.5): bar(M, P(0, o, q), P(1, o * .4, q * .3), .16, c, 4)
    for k in range(n if lod < 2 else 0): [bar(M, P(k / n, o * (1 - .6 * k / n), 0), P((k + 1) / n, o * (1 - .6 * (k + 1) / n), 1.5 * (1 - .7 * (k + 1) / n)), .07, d, 3) for o in (-.8, .8)]
    bar(M, (0, -3, 32), (0, -1, 39), .25, c, 4); bar(M, (0, -1, 39), B, .07, IRON, 3); bar(M, (0, -1, 39), (0, -4.3, 32), .07, IRON, 3); bar(M, B, (0, 28, 22), .06, IRON, 3); bx(M, -.5, .5, 27.5, 28.5, 20.8, 22, '#e2a82e'); return M


def zosenhei(lod):
    """Twelve metres of a yard's front: ribbed sheet panels in faded blue and white on a concrete foot, rust at their feet, the safety board's green cross."""
    M = K.Mesh(f'zosenhei-{lod}'); bx(M, -6, 6, -.12, .12, -2, .55, CONC, skip=('b',)); apron(M, -6, 6, .12, 2.9, lod, 5); n = (6, 4, 2)[lod]; R = random.Random(8)
    for k in range(n): a, b = -6 + 12 * k / n, -6 + 12 * (k + 1) / n; c = R.choice(('#8fb0bc', '#86a8b6', '#9ab8c2', '#e0e2dc')); bx(M, a, b, -.05, .05, .55, 2.0, c, skip=('b',)); lod < 2 and bx(M, a + .05, b - .05, .05, .06, .55, .55 + R.uniform(.12, .4), '#a8704e', skip=('s', 'b'))
    if lod < 2: [bx(M, x - .06, x + .06, .05, .12, .4, 2.06, '#6f7b80') for x in (-5.9, -3, 0, 3)]; bx(M, 3.6, 5.2, .06, .1, .8, 1.9, WHITE); bx(M, 4.28, 4.52, .1, .11, .95, 1.75, '#2f8a5a'); bx(M, 4.0, 4.8, .1, .11, 1.23, 1.47, '#2f8a5a')
    bx(M, -6, 6, -.08, .08, 2.0, 2.08, '#6f7b80'); return M


def koba(lod):
    """A shipyard's plate shop: a long shed of ribbed sheet in faded cream and blue, a sawtooth of roof lights, its great doors open on a lit hull block."""
    M = K.Mesh(f'koba-{lod}'); X, Y, H = 25, 9, 11; R = random.Random(12); n = (25, 13, 6)[lod]; bx(M, -X, X, -Y, Y, -5, .4, CONC, skip=('b', 't')); D = ((-17, -6.5), (5, 14))
    inD = lambda a, b: any(a < q - .1 and b > p + .1 for p, q in D)
    for k in range(n):
        a, b = -X + 2 * X * k / n, -X + 2 * X * (k + 1) / n; z0 = 7.6 if inD(a, b) else .4; M.face([(b, Y, z0), (a, Y, z0), (a, Y, 4.2 if z0 < 1 else H), (b, Y, 4.2 if z0 < 1 else H)], R.choice(('#8fa9b2', '#86a0aa', '#98b0b6')) if z0 < 1 else '#d5d0c0')
        if z0 < 1: M.face([(b, Y, 4.2), (a, Y, 4.2), (a, Y, H), (b, Y, H)], R.choice(('#d8d3c4', '#cfcabb', '#dedacd', '#c9c4b4')))
        if lod == 0: bx(M, a - .05, a + .05, Y, Y + .07, z0, H, '#b9b5a8', skip=('b', 't')); z0 < 1 and R.random() < .6 and bx(M, a + .2, b - .2, Y, Y + .02, .4, R.uniform(.7, 1.5), '#9a6a4a', skip=('s', 'b'))
    for s_ in (-1, 1): M.face([(s_ * X, -Y * s_, .4), (s_ * X, Y * s_, .4), (s_ * X, Y * s_, H), (s_ * X, -Y * s_, H)], '#c9c4b4'); bx(M, s_ * X - .03, s_ * X + .03, -5, 5, 5.5, 8, '#53646c')
    M.face([(-X, -Y, .4), (X, -Y, .4), (X, -Y, H), (-X, -Y, H)], '#b9b5a8'); bx(M, -X, X, Y, Y + .08, 8.4, 9.9, '#5f747c', skip=('b',)); bx(M, -X - .2, X + .2, Y - .1, Y + .25, H - .2, H + .25, '#6f7b80')
    for p, q in D:
        M.face([(p, Y - 7, .4), (q, Y - 7, .4), (q, Y - .05, .4), (p, Y - .05, .4)], '#7d766a'); M.face([(q, Y - 7, .4), (p, Y - 7, .4), (p, Y - 7, 7.6), (q, Y - 7, 7.6)], '#3a4146'); M.face([(p, Y, .4), (p, Y - 7, .4), (p, Y - 7, 7.6), (p, Y, 7.6)][::-1], '#3d464b'); M.face([(q, Y, .4), (q, Y - 7, .4), (q, Y - 7, 7.6), (q, Y, 7.6)], '#3d464b')
        m = (p + q) / 2; bx(M, m - 3.4, m + 3.4, Y - 6, Y - 1.4, 1.2, 4.6, '#a04c3a'); [bx(M, m - 3.4 + k * 1.36 - .08, m - 3.4 + k * 1.36 + .08, Y - 1.5, Y - 1.1, 1.2, 5.4, '#7d3c30') for k in range(6 if lod < 2 else 0)]; bx(M, q + .1, q + 4.6, Y + .12, Y + .3, .4, 7.8, '#5f8296'); lod < 2 and [bx(M, q + .1, q + 4.6, Y + .3, Y + .34, z, z + .2, '#d9a12e') for z in (.8, 1.4)]
    for k in range(5): a, b = -X + k * 10, -X + (k + 1) * 10; M.face([(a, Y, H), (b, Y, H + 2.6), (b, -Y, H + 2.6), (a, -Y, H)], ('#7a878a', '#84908f')[k % 2]); M.face([(b, -Y, H), (b, Y, H), (b, Y, H + 2.6), (b, -Y, H + 2.6)][::-1], '#a9c0c8'); M.face([(b, Y, H), (a, Y, H), (b, Y, H + 2.6)][::-1], '#cfcabb')
    if lod < 2: bx(M, -2.2, .2, Y + .08, Y + .14, 5, 7.4, WHITE); bx(M, -1.25, -.75, Y + .14, Y + .16, 5.3, 7.1, '#2f8a5a'); bx(M, -1.9, -.1, Y + .14, Y + .16, 5.95, 6.45, '#2f8a5a')
    apron(M, -X, X, Y, Y + 6, 1 if lod < 2 else 2, 9); return M


def field(name, lod, h, top, side):
    M = K.Mesh(f'{name}-{lod}'); R = random.Random(len(name)); nx, ny = ((13, 8), (6, 4), (3, 2))[lod]; z = [[h + (R.uniform(-.07, .07) if lod < 2 else 0) for _ in range(ny + 1)] for _ in range(nx + 1)]; P = lambda i, j: (-13 + 26 * i / nx, -8.5 + 17 * j / ny, z[i][j])
    for i in range(nx):
        for j in range(ny): M.face([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], R.choice(top))
        for j, f in ((0, 1), (ny, -1)): a, b = P(i, j), P(i + 1, j); q = [(a[0], a[1], -1.2), (b[0], b[1], -1.2), b, a]; M.face(q[::f], side)
    for j in range(ny):
        for i, f in ((0, -1), (nx, 1)): a, b = P(i, j), P(i, j + 1); q = [(a[0], a[1], -1.2), (b[0], b[1], -1.2), b, a]; M.face(q[::f], side)
    return M


def champble(lod): return field('champble', lod, .62, ('#8fa84e', '#9bb056', '#a8b45c', '#86a24a'), '#728c40')
def champcolza(lod): return field('champcolza', lod, .95, ('#e3cf3a', '#d9c636', '#ead94a', '#c9c040'), '#7f9a42')


def taiyo(lod):
    """A field of sun panels on the old salt pans: four tilted rows on galvanised legs, gravel under them, a mesh fence."""
    M = K.Mesh(f'taiyo-{lod}'); bx(M, -13, 13, -8.5, 8.5, -2, .02, '#8f8b7e', skip=('b', 't')); slabs(M, -13, 13, -8.5, 8.5, .02, ('#a09a88', '#969080', '#8c9468', '#a8a290'), 2.2, lod, 91); n = (13, 7, 1)[lod]
    for r in range(4):
        y = -6.6 + r * 4
        for k in range(n):
            a, b = -12.4 + 24.8 * k / n, -12.4 + 24.8 * (k + 1) / n - (.08 if lod < 2 else 0); q = [(a, y - 1.3, 1.9), (b, y - 1.3, 1.9), (b, y + 1.3, .7), (a, y + 1.3, .7)]; M.face(q[::-1] if False else q, ('#2c4468', '#324c74', '#283e60')[(k + r) % 3]); M.face([(x, yy, z - .05) for x, yy, z in q][::-1], '#9aa4a8')
            if lod == 0: M.face([(a, y - .03, 1.315), (b, y - .03, 1.315), (b, y + .03, 1.295), (a, y + .03, 1.295)], '#c9d0d4'); k % 2 == 0 and (bar(M, (a + .9, y - 1, -.2), (a + .9, y - 1, 1.72), .04, '#9aa4a8', 3), bar(M, (a + .9, y + 1, -.2), (a + .9, y + 1, .8), .04, '#9aa4a8', 3))
    if lod < 2: [bar(M, (-12.9 + k * 2.58, 8.4, 0), (-12.9 + k * 2.58, 8.4, 1.3), .035, '#7f9a86', 3) for k in range(11)]; [bar(M, (-12.9, 8.4, z), (12.9, 8.4, z), .02, '#7f9a86', 3) for z in (.3, .8, 1.28)]
    return M


def yashiro(lod):
    """A shore shrine: a stone gate on the road, lanterns and guardian dogs up a paved way, the hall under its heavy tiled roof, a rope and paper streamers, old pines."""
    M = K.Mesh(f'yashiro-{lod}'); bx(M, -9.5, 9.5, -13, 8.3, -4, .05, ISHI_D, skip=('b', 't')); slabs(M, -9.5, 9.5, -13, 8.3, .05, ('#b0a68c', '#a69c82', '#bab096', '#9c937a'), 2.4, lod, 61); slabs(M, -1.2, 1.2, -5, 8.3, .1, (ISHI_L, ISHI, '#b3afa4'), 1.2, lod, 62)
    T = K.Mesh('t'); gate(T, 4.0, 4.6, .24, ISHI_L, lod, ISHI, ISHI_D); stamp(M, T, 0, 6.6, 0)
    for a, b in ((-9.4, -2.9), (2.9, 9.4)): n = (7, 3, 1)[lod]; [bx(M, a + (b - a) * (k + .5) / n - .13, a + (b - a) * (k + .5) / n + .13, 7.75, 8.05, .0, 1.15, ISHI_L) for k in range(n)] if lod < 2 else None; bx(M, a, b, 7.7, 8.1, -1.5, .35, ISHI, skip=('b',)); bx(M, a, b, 7.8, 8.0, .85, 1.02, ISHI)
    for s in (-1, 1):
        x = s * 2.3
        for a, b, r, r1, c in ((0, .3, .42, .42, ISHI_D), (.3, 1.3, .17, .15, ISHI), (1.3, 1.5, .24, .4, ISHI), (1.5, 1.95, .27, .27, ISHI_L), (1.95, 2.35, .55, .1, ISHI_D)): cyl(M, x, 3.4, a, b, r, c, seg(lod, 8, 6, 5), r1)
        bx(M, x - .4, x + .4, -.6, .6, 0, .8, ISHI_D); bx(M, x - .2, x + .2, -.4, .3, .8, 1.35, ISHI_L); bx(M, x - .22, x + .22, .1, .55, 1.25, 1.75, ISHI_L); bar(M, (x, -.35, .9), (x, -.5, 1.5), .1, ISHI_L, 4)
    bx(M, -4.6, 4.6, -11.6, -4.6, -2, .8, ISHI, skip=('b',)); [bx(M, -1.6, 1.6, -4.6 + k * .4, -4.2 + k * .4, -1, .8 - .25 * (k + 1), ISHI_L) for k in range(3)]; bx(M, -3.6, 3.6, -11, -6.4, .8, 4.0, '#7a5a40', skip=('b',)); posts(M, (-3.6, -1.3, 1.3, 3.6), (-5.2,), .8, 4.0, .16, KI, 6)
    shoji(M, -3.2, -1.4, -6.4, 1.2, 3.2, lod, 3, KI_L); shoji(M, 1.4, 3.2, -6.4, 1.2, 3.2, lod, 3, KI_L); bx(M, -1.2, 1.2, -6.4, -6.35, .9, 3.4, '#3d2f26'); kawara(M, -3.8, 3.8, -11, -5, 4.0, 3.2, 1.3, lod, KAWARA, .45); bx(M, -.9, .9, -5.6, -4.9, .8, 1.5, KI_L)
    bar(M, (-1.9, -4.95, 3.5), (0, -4.95, 3.2), .13, '#e2cf9a', 5); bar(M, (0, -4.95, 3.2), (1.9, -4.95, 3.5), .13, '#e2cf9a', 5)
    for x in (-1.2, -.4, .4, 1.2) if lod < 2 else (): q = [(x - .1, -4.8, 3.2), (x + .1, -4.8, 3.2), (x + .16, -4.8, 2.5), (x - .04, -4.8, 2.5)]; M.face(q, WHITE); M.face(q[::-1], WHITE)
    for x, y, h, sd in ((-6.8, 2, 7.2, 3), (6.9, -2.5, 8.4, 9), (-7, -8.5, 6.4, 5)): niwaki(M, x, y, h, lod, sd, ('#36552f', '#3f6135', '#2f4c2a'))
    return M


def tera(lod):
    """A temple on the street of temples: its long white wall with five lines, the tiled gate, and the great hall's roof behind."""
    M = K.Mesh(f'tera-{lod}'); bx(M, -13, 13, -15, 4.3, -3, .04, ISHI_D, skip=('b', 't')); slabs(M, -13, 13, -15, 4.3, .04, ('#c2bba8', '#b8b19e', '#cbc4b2', '#b0a994'), 2.6, lod, 71); slabs(M, -1.3, 1.3, -5, 4.3, .09, (ISHI_L, ISHI), 1.3, lod, 72)
    for a, b in ((-12.9, -2.5), (2.5, 12.9)): blockwall(M, a, b, 3.9, 2.1, lod, 'ishi'); lod == 0 and [bx(M, a, b, 4.03, 4.05, z, z + .05, '#cfc9b8', skip=('s',)) for z in (1.0, 1.2, 1.4, 1.6, 1.8)]
    posts(M, (-2, 2), (2.9, 4.4), -.5, 3.4, .2, KI_D, 6); bx(M, -2.2, 2.2, 3.4, 3.8, 3.1, 3.5, KI_D); [bx(M, s * 1.2 - .75, s * 1.2 + .75, 3.3, 3.42, .2, 3, '#5f4736') for s in (-1, 1)]; kawara(M, -2.3, 2.3, 2.6, 4.7, 3.5, 1.5, .9, lod, KAWARA, .3)
    bx(M, -6.6, 6.6, -14, -5, -2, .9, ISHI, skip=('b',)); bx(M, -5.6, 5.6, -13, -6.6, .9, 4.6, SHIKKUI, skip=('b',)); posts(M, (-5.6, -3.4, -1.2, 1.2, 3.4, 5.6), (-5.8,), .9, 4.6, .19, KI_D, 6); bx(M, -5.8, 5.8, -6, -5.6, 4.3, 4.7, KI_D); [shoji(M, x - .95, x + .95, -6.6, 1.1, 3.9, lod, 3, KI) for x in (-4.5, -2.3, 0, 2.3, 4.5)]
    kawara(M, -5.8, 5.8, -13.2, -5.8, 4.7, 4.6, 1.8, lod, KAWARA, .6); niwaki(M, -8.4, .4, 5.6, lod, 2); niwaki(M, 9, -1.4, 4.6, lod, 6); R = random.Random(3)
    for k in range(10 if lod == 0 else 4 if lod == 1 else 0): x, y = 8 + (k % 5) * .95, -6 - (k // 5) * 1.6; bx(M, x - .3, x + .3, y - .3, y + .3, 0, .5, ISHI); bx(M, x - .17, x + .17, y - .17, y + .17, .5, 1.3 + R.uniform(0, .5), ISHI_L)
    return M


def rasen(lod):
    """The spiral by which cyclists climb to the bridge's deck: a turn and a half of slim concrete ramp on round piers, steel rails outside."""
    M = K.Mesh(f'rasen-{lod}'); n = (30, 18, 10)[lod]; R0, R1 = 15.5, 19.5; T = 1.5; H = 14; z = lambda t: 1 + H * t; p = lambda r, t: (math.cos(t * T * math.tau) * r, math.sin(t * T * math.tau) * r)
    for k in range(n):
        a, b = k / n, (k + 1) / n; z0, z1 = z(a), z(b); A0, A1, B0, B1 = p(R0, a), p(R1, a), p(R0, b), p(R1, b)
        M.face([(*A0, z0), (*A1, z0), (*B1, z1), (*B0, z1)], ('#8b8378', '#948b7e')[k % 2]); M.face([(*A0, z0 - .9), (*B0, z1 - .9), (*B1, z1 - .9), (*A1, z0 - .9)], CONC_D); M.face([(*A1, z0 - .9), (*B1, z1 - .9), (*B1, z1 + .25), (*A1, z0 + .25)], CONC_LL); M.face([(*B0, z1 - .9), (*A0, z0 - .9), (*A0, z0 + .25), (*B0, z1 + .25)], CONC)
        for r in (R0 + .1, R1 - .1): u, v = p(r, a), p(r, b); [bar(M, (*u, z0 + q), (*v, z1 + q), .05, '#dfe3e0', 3) for q in ((.75, 1.2) if lod == 0 else (1.2,))]; lod < 2 and bar(M, (*u, z0), (*u, z0 + 1.2), .045, '#dfe3e0', 3)
        L0, L1, N0, N1 = p(R0 + .7, a), p(R0 + .95, a), p(R0 + .7, b), p(R0 + .95, b); lod < 2 and M.face([(*L0, z0 + .03), (*L1, z0 + .03), (*N1, z1 + .03), (*N0, z1 + .03)], '#2f7fd0')
    for k in range(9): t = k / 9 + .04; x, y = p(17.5, t); cyl(M, x, y, -9, z(t) - .9, .65, CONC, seg(lod, 8, 6, 5))
    return M


COMMON = [torii, toriiishi, toro, chochin, jihan, nobori, yatai, jizo, ishigaki, hanami, keitora, kei, kuruma, basu]
KITS = {
    'shima': COMMON + [shiro, yagura, shiromon, gyosen, todai, kuren, chari, teibo, mura, murab, murac, danbata, danbatab, gyoko, gyokob, ikesu, naiko, tanka, feri, gyosenw, uzu, jitensha, jitenshab, hausu, hashito, zosen, jibu, zosenhei, koba, champble, champcolza, taiyo, yashiro, tera, rasen],
    'kyoto': COMMON + [romon, senbon, goju, otorii, nishimon, niomon, kinkaku, takegaki, tsuiji, randen, jinrikisha, chaya, machi, machib, machic, togetsu, yakata, ema],
    'fuji': [f for f in COMMON if f not in (torii, toriiishi, ishigaki, jizo, keitora, basu)] + [fujitorii, gogome, unjo, komitake, ryokinjo, sekkaku, sekkakuiri, osawa, toire, yogan, kokeiwa, zansetsu, hokora, kamoshika, fuketsu, sawa, kokekabe, tozan, dobajo, tachigare, shajo],
    'tokyo': [otemon, fujimi, nijubashi, kokkai, tower, chochin, yatai],   # (the streets, shops, lamps and cars are js/world/toolbox/city/city-blocks.js and tokyo-landmarks.js since 19 Dec)
}


TWO = [mura, murab, murac, danbata, danbatab, gyoko, gyokob, jitensha, jitenshab, hausu, zosen, koba, yashiro, tera, rasen]      # (Shimanami's: near and far)
ONE, FAR = [jibu, zosenhei, hashito, champble, champcolza, taiyo], [ikesu, naiko, tanka, feri, gyosenw, uzu]                                  # (one level: light; never near)


def floors(path):
    """The worn concrete underfoot: the yards', quays' and aprons' level faces take the trim sheet's slabs (kitlib names surfaces for walls and roofs only)."""
    import base64, json
    f = os.path.join(K.ROOT, path); d = json.load(open(f)); cols = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in YARD + ('#a5a193', '#a19d8f', '#a9a597', '#9d998b', '#a39e8e', '#989486', '#a6a08f', '#8f8b7e')]
    for nm, a in d['assets'].items():
        if nm.split('-')[0] not in ('jp_mura', 'jp_murab', 'jp_murac', 'jp_gyoko', 'jp_gyokob', 'jp_zosen', 'jp_zosenhei', 'jp_koba'): continue
        C, N = base64.b64decode(a['color']), base64.b64decode(a['normal']); n = len(C) // 3; T = bytearray(base64.b64decode(a['osTrim'])) if a.get('osTrim') else bytearray(n)
        for i in range(n):
            if N[i * 3 + 1] in range(100, 128) and any(max(abs(C[i * 3 + k] - c[k]) for k in range(3)) < 4 for c in cols): T[i] = 11 | 3 << 4
        a['osTrim'] = base64.b64encode(bytes(T)).decode()
    json.dump(d, open(f, 'w'), separators=(',', ':'))


def main():
    global G
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f in fns:
            G = None; lods = []
            for l in range(3):
                G = K.Mesh('g'); lods.append([f(l).obj()])
                if l == 0: g = G
            assets[f'jp_{f.__name__}'] = tuple(lods[2:] if f in FAR else lods[:1] if f in ONE or f in (zansetsu, sekkaku, sekkakuiri, toire, kokekabe, tozan) else (lods[0], lods[2]) if f in TWO or f in (fuketsu, sawa, dobajo, tachigare, shajo, osawa, unjo, hokora, kamoshika) else lods)      # (so light that one level serves all distances: one draw call in place of three)
            if f in TWO + ONE + FAR: continue
            if kit in ('fuji', 'shima') and f in (kei, keitora, kuruma, jihan, toro, yatai, todai, hokora, unjo, komitake): continue      # (by day their lamps are a speck: a draw call each, all along the route)
            if getattr(g, 'F', None) or getattr(g, 'faces', None) or getattr(g, 'f', None): assets[f'jp_{f.__name__}-glow'] = ([g.obj()],)
        G = None
        K.export_lods(f'models/nippon/{kit}.json', assets, scale=50, note=f'The Japan row ({kit}) — tools/blender/nippon/nippon.py')
        if kit == 'shima': floors('models/nippon/shima.json')


if __name__ == '__main__': main()

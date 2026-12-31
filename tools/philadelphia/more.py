"""What the owner's third look asked for: a proper trolley, rowers who row, better evergreens, a packing house to ride through, boxing murals on the college's wall, the press at work, signs of light, Broad Street's own landmarks, City Hall's gardens, a band. A front looks along -z at z 0, y 0 is the pavement; nobody and no firm that ever was. [philadelphia, 31 Dec 2026]"""
from .forms import *
from .market import WARM, FIRE, crate, carton
from .bake import bake
from .sights import GOLD, GOLD2, STONE, STONE2, MANS
from .houses import body
P_ = lambda *a: np.array(a, float)


def disc(m, x, y, z, rx, ry, col, glow=0, n=12, both=False):
    """a flat round on a front (looks along -z)"""
    n = min(n, 6) if getattr(m, 'lo', False) else n
    for i in range(0, n, 2): a, b, c = (2 * math.pi * k / n for k in (i, i + 1, i + 2)); m.quad((x, y, z), (x + rx * math.cos(a), y + ry * math.sin(a), z), (x + rx * math.cos(b), y + ry * math.sin(b), z), (x + rx * math.cos(c), y + ry * math.sin(c), z), col, glow, both=True)
def tri(m, a, b, c, col, glow=0, gloss=0):
    """three corners (a quad whose last corner is its first has no direction: it comes out as a white glare)"""
    a, b, c = P_(*a), P_(*b), P_(*c); m.quad(tuple(a), tuple(b), tuple(c), tuple((a + c) / 2), col, glow, gloss, both=True)
def tube(m, a, b, r, n, col):
    """a glass tube full of light"""
    a, b = P_(*a), P_(*b); d = b - a; L = np.linalg.norm(d); m.lathe(*a, [(r, 0), (r, L)], n, col, 1.0, 0, axis=d / L)
def slab(m, a, b, w0, w1, z, col, glow=0, round_=True):
    """a limb of a painted figure: from a to b, w0 and w1 wide there, its ends round"""
    a, b = P_(*a), P_(*b); d = b - a; d = d / (np.hypot(*d) + 1e-9); n = P_(-d[1], d[0]); q = lambda p, w, s: (*(p + n * w / 2 * s), z); m.quad(q(a, w0, 1), q(a, w0, -1), q(b, w1, -1), q(b, w1, 1), col, glow, both=True); round_ and (disc(m, *a, z, w0 / 2, w0 / 2, col, glow, 10), disc(m, *b, z, w1 / 2, w1 / 2, col, glow, 10))


# ---- the trolley: a loft of its true outline, windows with people behind them
@thing('ca_trolley', 3, 15, 1400, foot=0)
def trolley(far):
    """a streamlined trolley of 1947: green below, cream above, a maroon line between; sloping windscreen, standee windows under the roof, folding doors, lit within; it runs along -z"""
    m = V(6151); L, W = 14.2, 2.62; G, C, R_, K = '#2f6148', '#e4d9b8', '#8a2f26', '#24272a'; H = L / 2
    sec = [(.36, .93), (.62, 1.0), (1.18, 1.0), (1.30, 1.0), (1.42, 1.0), (2.18, .985), (2.30, .975), (2.52, .95), (2.74, .86), (2.90, .66), (2.98, .36), (3.0, 0)]      # (height, share of the half width)
    ends = [(-H, .60, .0), (-H + .16, .78, .10), (-H + .48, .92, .30), (-H + 1.05, 1, .0), (H - 1.05, 1, 0), (H - .48, .93, .0), (H - .14, .80, 0), (H, .64, 0)]
    if far: sec = [sec[i] for i in (0, 2, 4, 5, 7, 9, 11)]; ends = [ends[i] for i in (0, 2, 3, 4, 6, 7)]
    lean = lambda z, y: z + (max(0, y - 1.40) * .30 if z < -H + 1 else -max(0, y - 1.4) * .10 if z > H - 1 else 0)      # the screens slope
    X = lambda k, s: W / 2 * k * s
    for s in (-1, 1):
        for (z0, k0, _), (z1, k1, _) in zip(ends, ends[1:]):
            for (y0, a), (y1, b) in zip(sec, sec[1:]):
                c = G if y1 <= 1.19 else R_ if y1 <= 1.31 else C if y1 < 2.9 else '#b9b6a8'; m.quad((X(k0 * a, s), y0, lean(z0, y0)), (X(k1 * a, s), y0, lean(z1, y0)), (X(k1 * b, s), y1, lean(z1, y1)), (X(k0 * b, s), y1, lean(z0, y1)), c, 0, .35, both=True)
    for e, k in ((-1, .60), (1, .64)):
        for (y0, a), (y1, b) in zip(sec, sec[1:]): c = G if y1 <= 1.19 else R_ if y1 <= 1.31 else C; z = e * H; m.quad((X(k * a, -1), y0, lean(z, y0)), (X(k * a, 1), y0, lean(z, y0)), (X(k * b, 1), y1, lean(z, y1)), (X(k * b, -1), y1, lean(z, y1)), c, 0, .35, both=True)
    LIT_, SEAT = '#f2cf92', '#6d4a34'; U = m.R.uniform
    for s in (-1, 1):
        x = s * (W / 2 + .012); q = lambda a, b, c, d, col, g=0, o=0: m.quad((x + s * o, c, a), (x + s * o, c, b), (x + s * o * .9, d, b), (x + s * o * .9, d, a), col, g, 0, both=True)
        n = 9; w = 1.12; z0 = -H + 1.95 if s < 0 else -H + 2.75
        for i in range(n if s < 0 else n - 1):
            a = z0 + i * 1.235; b = a + 1.06
            if b > H - .9: break
            if s > 0 and 3 <= i <= 4: continue      # the middle doors
            q(a, b, 1.46, 2.12, LIT_, .52); q(a, b, 2.02, 2.12, '#fff0c8', .9, .002)
            if far: continue
            q(a, b, 1.46, 1.62, SEAT, .16, .003)
            for dz in (.30, .78):
                if U(0, 1) < .74:      # who rides in it
                    c = ['#3a3f4a', '#5a3a32', '#3f4a3a', '#6a5a48', '#2f3a52'][int(U(0, 4.99))]; h = ['#5a4030', '#c89a78', '#8a6248'][int(U(0, 2.99))]; zc = a + dz + U(-.05, .05); y = U(1.80, 1.88)
                    for r0, r1, yy, cc in ((.17, .13, 1.62, c), (.075, .085, y, h)):
                        for k in range(6): t, v = k / 6 * 6.283, (k + 1) / 6 * 6.283; tri(m, (x + s * .006, yy, zc), (x + s * .006, yy + r1 * math.sin(t), zc + r0 * math.cos(t)), (x + s * .006, yy + r1 * math.sin(v), zc + r0 * math.cos(v)), cc, .10)
                    if U(0, 1) < .6: q(zc - .09, zc + .09, y + .03, y + .10, ['#2a2d35', '#8a2f2a', '#c9b88a'][int(U(0, 2.99))], .12, .009)
            q(a - .03, a, 1.44, 2.15, '#c9c6ba', 0, .012); q(b, b + .03, 1.44, 2.15, '#c9c6ba', 0, .012); q(a, b, 1.80, 1.83, '#c9c6ba', 0, .012); q(a, b, 1.42, 1.46, '#c9c6ba', 0, .016); m.quad((s * W / 2 * .968 + s * .012, 2.33, a + .06), (s * W / 2 * .968 + s * .012, 2.33, b - .06), (s * W / 2 * .955 + s * .012, 2.49, b - .06), (s * W / 2 * .955 + s * .012, 2.49, a + .06), '#cfa66a', .34, 0, both=True)
        if s > 0:      # doors at the front and in the middle
            for a in (-H + 1.28, -H + 2.75 + 3 * 1.235 + .10):
                for d in (0, .62): q(a + d, a + d + .56, .46, 2.16, '#1f4736', 0, .010); q(a + d + .08, a + d + .48, .74, 2.06, LIT_, .45, .016)
        if not far: q(-H + 1.1, H - 1.1, .60, .635, '#8f948c', 0, .012); q(-H + 1.1, H - 1.1, 1.255, 1.275, '#d8c890', 0, .012)
    # the front: two sloping panes, the sign over them, one great lamp, a bumper; behind: a window, two red lamps
    zf = lambda y: lean(-H, y) - .02; pane = lambda x0, x1, y0, y1, col, g, o=0: m.quad((x1, y0, zf(y0) - o), (x0, y0, zf(y0) - o), (x0 * .96, y1, zf(y1) - o), (x1 * .96, y1, zf(y1) - o), col, g, .5, both=True)
    pane(-.74, -.03, 1.46, 2.22, '#d9b67c', .34); pane(.03, .74, 1.46, 2.22, '#d9b67c', .34); far or (pane(-.52, -.20, 1.46, 1.90, '#2c3340', .02, .01), disc(m, -.36, 1.98, zf(1.98) - .012, .09, .11, '#8a6248', .08, 8), pane(-.76, .76, 2.20, 2.24, K, 0, .012), pane(-.02, .02, 1.46, 2.22, K, 0, .012)); pane(-.62, .62, 2.34, 2.58, '#15181a', 0, .008)
    far or (write(m, 'GIRARD AVE', 0, 2.385, zf(2.46) - .03, .15, '#ffe2a4', .9, most=1.1), write(m, '1947', .52, .70, -H - .03, .13, '#e4d9b8', most=.3))
    m.lathe(0, .98, -H + .02, [(.19, -.10), (.19, .02), (.15, .05), (0, .06)], 8 if far else 16, '#c9ccce', 0, .5, axis=(0, 0, -1)); disc(m, 0, .98, -H - .062, .145, .145, '#fff6dc', 1.0, 8 if far else 14); m.box(0, .40, -H - .02, 1.5, .16, .16, '#9ba09e'); [m.quad((s * .72, .56, -H - .01), (s * .10, .72, -H - .01), (s * .10, .66, -H - .01), (s * .72, .50, -H - .01), C, both=True) for s in (-1, 1)]      # (cream wings beside the lamp)
    m.quad((-.60, 1.48, H + .012), (.60, 1.48, H + .012), (.56, 2.16, H - .05), (-.56, 2.16, H - .05), '#d9b67c', .34, both=True); [disc(m, s * .52, .82, H + .02, .07, .07, '#ff3a24', .9, 8) for s in (-1, 1)]
    for z in (-4.15, 4.15):      # its trucks
        m.box(0, .10, z, 2.1, .34, 2.5, K); [m.lathe(s * 1.02, .34, z + d, [(.33, -.06), (.33, .06), (.14, .07), (0, .08)], 7 if far else 14, '#4a4e50', 0, .3, axis=(s, 0, 0)) for s in (-1, 1) for d in (-.92, .92)]
    m.box(0, 2.99, 1.0, .9, .16, 3.2, '#8f8c80'); m.box(0, 3.12, 1.6, .5, .12, .9, K); m.rod((0, 3.2, 1.6), (0, 5.45, 6.3), .035, .024, 5, K); far or [m.box(x, 3.0, z, .22, .10, .34, '#a5a294') for x in (-.5, .5) for z in (-4.5, -2.4, 4.4)]; return m


# ---- the eight: six moments of one stroke, shown one after the other
def rower(m, z, side, k, far, shirt, skin, cap, ph):
    """one of the crew facing the stern (+z looks astern); k 0 at the catch (forward, legs bent), 1 at the finish (back, legs down); ph: his blade in (0) or out (1) of the water"""
    n = 5 if far else 7; seat = z + .30 - .62 * k; lean = .42 - .86 * k; hip = P_(0, .34, seat); sh = hip + P_(0, .50 * math.cos(lean), .50 * math.sin(lean)); foot = P_(0, .30, z + .92); knee = P_(0, .34 + .40 * (1 - k) + .05, (seat + foot[2]) / 2 + .02); hand = P_(side * .06, .60 + .04 * k, sh[2] + .60 - .40 * k)
    m.lathe(*hip, [(.13, -.04), (.155, .06), (.15, .26), (.195, .44), (.12, .54), (.05, .58)], n + 1, shirt, axis=sh - hip); m.ball(*(sh + P_(0, .24, .05 + .04 * math.sin(lean))), .112, skin, n + 1); far or m.rod(sh + P_(0, .05, 0), sh + P_(0, .17, .03), .05, .045, 5, skin)
    cap and m.lathe(*(sh + P_(0, .27, .05)), [(.118, 0), (.105, .07), (0, .11)], n + 1, cap)
    for s in (-1, 1):
        S_ = sh + P_(s * .19, -.02, 0); el = (S_ + hand) / 2 + P_(s * .10 * (.3 + k), -.10 * (.4 + k), 0); m.rod(S_, el, .052, .042, n, shirt); m.rod(el, hand + P_(s * .06, 0, 0), .040, .032, n, skin); hp = hip + P_(s * .09, .02, 0); kn = knee + P_(s * .08, 0, 0); m.rod(hp, kn, .078, .058, n, '#23262e'); m.rod(kn, foot + P_(s * .08, 0, 0), .054, .040, n, skin)
    return hand
def shell(fr):
    @thing(f'ro8_{fr}', 2, 18, 1100, foot=0)
    def f(far, fr=fr):
        """an eight on the river, rowed: long thin hull, riggers, eight with their backs to the bow, a small cox; it goes along -z"""
        m = V(6240); N = 7 if far else 15; Z = np.linspace(-9.1, 9.1, N); w = lambda z: .31 * max(.02, 1 - (abs(z) / 9.1) ** 2.6); c, c2 = '#a8743c', '#d9b27a'
        for a, b in zip(Z, Z[1:]):
            for s in (-1, 1): m.quad((s * w(a), .33, a), (s * w(b), .33, b), (s * w(b) * .72, .06, b), (s * w(a) * .72, .06, a), c, 0, .4, both=True); m.quad((s * w(a) * .72, .06, a), (s * w(b) * .72, .06, b), (0, -.06, b), (0, -.06, a), c, both=True); m.quad((s * w(a), .33, a), (s * w(b), .33, b), (s * w(b) * 1.03, .35, b), (s * w(a) * 1.03, .35, a), '#f0e6cc', both=True)
            abs(a + b) / 2 > 6.7 and m.quad((-w(a), .33, a), (w(a), .33, a), (w(b), .33, b), (-w(b), .33, b), c2, both=True)
        K, IN = [(0, 1), (.33, 1), (.70, 1), (1, 1), (.62, 0), (.22, 0)][fr]; sw = -.62 + 1.24 * K      # how far the legs are down; is the blade in the water; the oar's sweep
        for i in range(8):
            z = -5.5 + 1.34 * i; s = 1 if i % 2 else -1; h = rower(m, z, s, K, far, ['#7c2430', '#7c2430', '#e9e4d6'][0], ['#c89a78', '#5a3a28', '#b98464', '#8a6248'][(i * 3) % 4], [None, '#e9e4d6', '#7c2430', None][i % 4], 1 - IN)
            pin = P_(s * .84, .52, z + .42); far or [m.rod((s * .29, .33, z + d), pin - (0, .05, 0), .014, .014, 3, '#b4b9bd') for d in (.10, .74)]; far or m.rod((s * .29, .12, z + .42), pin, .012, .012, 3, '#b4b9bd')
            d = P_(s * math.cos(sw), 0, -math.sin(sw)) if False else P_(s * math.cos(sw), (-.175 if IN else -.055), math.sin(-sw)); d = d / np.linalg.norm(d); tip = pin + d * 2.62; m.rod(pin - d * .95, tip, .022, .020, 4 if far else 5, '#e8dcc0'); up = P_(0, 1, 0) if IN else P_(math.sin(sw) * .0, .12, 1.0); e = tip + d * .60; v = up / np.linalg.norm(up) * .125; m.quad(tuple(tip - v * .5), tuple(e - v), tuple(e + v), tuple(tip + v * .5), '#7c2430', 0, .3, both=True); m.quad(tuple(tip + d * .30 - v * .78), tuple(tip + d * .40 - v * .85), tuple(tip + d * .40 + v * .85), tuple(tip + d * .30 + v * .78), '#e9e4d6', both=True) if not far else None
            if not far: p = e if IN else tip + d * .4; r = .34 if IN else .20; m.quad((p[0] - r, .025, p[2] - r * .6), (p[0] + r, .025, p[2] - r * .6), (p[0] + r * .8, .03, p[2] + r * 1.5), (p[0] - r * .8, .03, p[2] + r * 1.5), '#c9d6e2', .04, both=True)      # (the ring it leaves)
        m.lathe(0, .30, 6.2, [(.13, 0), (.15, .30), (.10, .44), (.04, .48)], 6 if far else 8, '#e9e4d6'); m.ball(0, .92, 6.18, .105, '#c89a78', 7); m.lathe(0, .95, 6.18, [(.115, 0), (.09, .07), (0, .10)], 7, '#7c2430'); far or [m.rod((s * .13, .66, 6.15), (s * .24, .40, 5.8), .035, .03, 5, '#e9e4d6') for s in (-1, 1)]
        for s in (-1, 1): m.quad((s * .05, .02, -9.2), (s * .30, .02, -6), (s * 1.5, .01, 7), (s * 1.2, .01, 7), '#aebfd0', .03, both=True)
        return m
for _f in range(6): shell(_f)


# ---- evergreens: boughs in whorls, each hanging a little, snow on them; the far one has the same outline
def pine_(m, H, R0, whorls, boughs, far, seed):
    U = m.R.uniform; m.rod((0, 0, 0), (0, H * .9, 0), .24 * H / 14, .04, 5 if far else 7, '#4a3a2e'); m.lathe(0, H * .07, 0, [(R0 * .50, 0), (R0 * .34, H * .28), (R0 * .16, H * .60), (.05, H * .90)], 6 if far else 9, '#1f2f27')
    for i in range(whorls):
        t = (i + .5) / whorls; y = H * (.07 + .90 * t); r = R0 * (1 - t) ** .86 + .12; k = max(4, round(boughs * (1 - .45 * t))); drop = r * (.34 - .30 * t); th = H / whorls * 1.55
        for j in range(k):
            a = (j + .5 * (i % 2)) / k * 6.283 + (0 if far else U(-.10, .10)); q = r * (1 if far else U(.84, 1.10)); d = P_(math.cos(a), 0, math.sin(a)); n = P_(-d[2], 0, d[0]); w = 6.283 * r / k * (.66 if not far else .78); root = P_(0, y + th * .42, 0) + d * r * .10; mid = P_(0, y - drop * .30, 0) + d * q * .60; tip = P_(0, y - drop, 0) + d * q
            c = tint(['#2f4a39', '#38553f', '#2a4234'][(i + j) % 3], .92 if far else U(.82, 1.12)); m.quad(tuple(root), tuple(mid - n * w * .5 - (0, .05 * th, 0)), tuple(tip), tuple(mid + n * w * .5 - (0, .05 * th, 0)), c, both=True)
            low = mid - P_(0, th * .34, 0); far or m.quad(tuple(mid - n * w * .40), tuple(low - n * w * .22 + d * q * .16), tuple(low + n * w * .22 + d * q * .16), tuple(mid + n * w * .40), tint('#23382c', U(.8, 1.1)), both=True)      # twigs that hang from it
            if (i * 5 + j * 3) % (2 if far else 3) == 0: e = P_(0, .035, 0); m.quad(tuple(root * .35 + mid * .65 + e), tuple(mid - n * w * .26 + e), tuple(tip * .84 + mid * .16 + e), tuple(mid + n * w * .26 + e), '#d3dce6' if far else tint('#dfe6ee', U(.88, 1.04)), both=True)
    m.lathe(0, H * .94, 0, [(.16, 0), (.07, H * .04), (0, H * .075)], 5, '#33503c')
@thing('tr_pine', reach=2400, foot=1)
def pine(far): m = V(5010); pine_(m, 14.0, 3.7, 9 if far else 15, 7 if far else 10, far, 0); return m
@thing('tr_pine2', reach=2400, foot=1)
def pine2(far): m = V(5012); pine_(m, 11.0, 3.4, 8 if far else 12, 6 if far else 9, far, 1); return m


# ---- the packing house: 96 m of a cold hall, the ride goes through it
def beef(m, x, y, z, yaw, far, s=1.0):
    """half a carcass on its hook"""
    U = m.R.uniform; c = tint('#b99b84', U(.86, 1.08)); red = tint('#6e2a28', U(.85, 1.15)); m.rod((x, y + .34, z), (x, y, z), .012, .012, 3, '#a9adb0')
    def f():
        m.lathe(0, -2.05 * s, 0, [(.03, 0), (.13, .10), (.17, .34), (.27, .62), (.29, 1.0), (.23, 1.34), (.22, 1.58), (.13, 1.86), (.05, 2.05)] if s == 1 else [(.03, 0), (.12, .2), (.25, .8), (.2, 1.5), (.05, 2.05 * s)], 5 if far else 8, c)
        if far: return
        P = [(-1.98, .07, .10), (-1.70, .15, .19), (-1.42, .22, .27), (-1.05, .24, .30), (-.70, .19, .25), (-.44, .15, .23), (-.16, .06, .13)]
        for (y0, w0, z0), (y1, w1, z1) in zip(P, P[1:]): m.quad((w0, y0, -z0 - .012), (-w0, y0, -z0 - .012), (-w1, y1, -z1 - .012), (w1, y1, -z1 - .012), red, 0, .25, both=True)      # the cut face, its ribs
        [m.quad((-.17, -1.52 + .115 * i, -.305), (.17, -1.47 + .115 * i, -.305), (.17, -1.435 + .115 * i, -.312), (-.17, -1.485 + .115 * i, -.312), '#d9bfa8', both=True) for i in range(7)]; m.lathe(.02, -.52, 0, [(.236, 0), (.20, .22)], 8, tint('#7c3430', 1.0)); m.lathe(0, -1.86, 0, [(.155, 0), (.20, .14)], 8, tint('#7c3430', .9))
    m.turned(f, x, z, yaw, y)
for _i in range(3):
    @thing(f'pk_beef{_i}', .8, .8, 260, foot=0)
    def side_(far, i=_i): m = V(6490 + i); beef(m, 0, 0, 0, 0, far); return m
@thing('pk_bay', 22, 12, 700, foot=0, glow=[15, '#cfe0f4', .62, 5.4])
def bay(far):
    """12 m of it: white tiles and brick, a wet concrete floor beside the road, steel trusses, three rails a side hung with beef, cold lamps. z runs along the ride, x 0 its middle"""
    m = V(6500); L, W, H = 12.0, 10.6, 6.6; U = m.R.uniform; T, B, S_ = '#c9d0cf', '#6a3a30', '#4a5258'
    for s in (-1, 1):
        x = s * W; m.quad((x, 0, -L / 2), (x, 0, L / 2), (x, 3.0, L / 2), (x, 3.0, -L / 2), T, 0, .3, both=True); m.quad((x, 3.0, -L / 2), (x, 3.0, L / 2), (x, H, L / 2), (x, H, -L / 2), B, both=True); m.quad((s * 3.55, .25, -L / 2), (x, .25, -L / 2), (x, .25, L / 2), (s * 3.55, .25, L / 2), '#8c9294', 0, .5, both=True); m.quad((s * 3.55, -.1, -L / 2), (s * 3.55, -.1, L / 2), (s * 3.55, .25, L / 2), (s * 3.55, .25, -L / 2), '#767c7e', both=True)
        if not far:
            [m.quad((x - s * .01, y, -L / 2), (x - s * .01, y, L / 2), (x - s * .01, y + .02, L / 2), (x - s * .01, y + .02, -L / 2), '#9aa3a3', both=True) for y in np.arange(.5, 3, .5)]; [m.quad((x - s * .01, 0, z), (x - s * .01, 0, z + .02), (x - s * .01, 3, z + .02), (x - s * .01, 3, z), '#9aa3a3', both=True) for z in np.arange(-5.5, 6, 1.0)]; m.quad((s * 6.4, .26, -L / 2), (s * 6.7, .26, -L / 2), (s * 6.7, .26, L / 2), (s * 6.4, .26, L / 2), '#4f5557', 0, .6, both=True)
            for z in (-3, 3): m.quad((x - s * .02, 4.0, z - 1.3), (x - s * .02, 4.0, z + 1.3), (x - s * .02, 5.6, z + 1.3), (x - s * .02, 5.6, z - 1.3), '#5a7088', .10, .4, both=True); [m.quad((x - s * .03, 4.0, z + d), (x - s * .03, 4.0, z + d + .05), (x - s * .03, 5.6, z + d + .05), (x - s * .03, 5.6, z + d), S_, both=True) for d in (-1.3, -.45, .4, 1.25)]
        for r, xr in enumerate((4.5, 6.5, 8.6)):
            m.box(s * xr, 3.42, 0, .07, .12, L, S_)
        m.rod((s * 3.9, .1, -L / 2 + .2), (s * 3.9, H, -L / 2 + .2), .12, .12, 6, S_)
    m.quad((W, H, -L / 2), (-W, H, -L / 2), (-W, H, L / 2), (W, H, L / 2), '#3a3f43', both=True)
    for z in (-L / 2 + .2, 0):      # a truss
        m.box(0, 4.5, z, 2 * W, .16, .16, S_); m.box(0, H - .2, z, 2 * W, .16, .16, S_); far or [m.rod((x, 4.6, z), (x + 1.77, H - .2, z), .05, .05, 4, S_) or m.rod((x + 1.77, H - .2, z), (x + 3.53, 4.6, z), .05, .05, 4, S_) for x in np.arange(-W, W - 1, 3.533)]
    for x in (-5.5, 0, 5.5):
        m.rod((x, 4.5, 3), (x, 4.15, 3), .015, .015, 3, S_); m.lathe(x, 3.95, 3, [(.34, 0), (.10, .20), (.05, .26)], 7 if far else 12, '#dfe5e6'); m.ball(x, 3.95, 3, .12, '#f0f6ff', 6, 1.0)
    far or [m.box(s * 9.7, .25, z, 1.2, .86, 2.2, '#b9bfc0') or m.box(s * 9.7, 1.11, z, 1.3, .05, 2.3, '#dde2e2') for s, z in ((-1, -2.6), (1, 2.2))]; return bake(m, [(x, 3.9, 3, 3.2, .4, '#dce8f6') for x in (-5.5, 0, 5.5)], size=2.6 if far else 1.7, reach=11, k=.80, ao=False)
def front_(back):
    @thing('pk_back' if back else 'pk_front', 30, 3, 1300, foot=0, glow=[9, '#ffe0b0', .30, 4.8])
    def f(far):
        """its gable over the road: soot-black brick, the arch he rides through, letters across it, a loading dock on each side"""
        m = V(6503); W, H, w, h = 15.0, 10.2, 4.7, 4.35; B = '#6e3428'; brick = lambda x0, x1, y0, y1: m.F(x0, x1, y0, y1, 0, B); brick(-W, -w, 0, H); brick(w, W, 0, H); n = 6 if far else 14; A = [(w * math.cos(a), h + 1.35 * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]
        for p, q in zip(A, A[1:]): m.quad((p[0], p[1], 0), (q[0], q[1], 0), (q[0], H, 0), (p[0], H, 0), B, both=True); m.quad((p[0], p[1], -.06), (q[0], q[1], -.06), (q[0] * 1.07, q[1] + .42 * (q[1] - h) / 1.35 + .1, -.06), (p[0] * 1.07, p[1] + .42 * (p[1] - h) / 1.35 + .1, -.06), '#b5aa94', both=True); m.quad((p[0], p[1], 0), (q[0], q[1], 0), (q[0], q[1], .7), (p[0], p[1], .7), '#4a2a22', both=True)
        for s in (-1, 1): m.quad((s * w, 0, 0), (s * w, 0, .7), (s * w, h, .7), (s * w, h, 0), '#4a2a22', both=True); m.box(s * (w + .17), 0, -.08, .34, h, .2, '#b5aa94'); [m.quad((s * (w - .10 - .30 * i), h + .2, .5), (s * (w - .38 - .30 * i), h + .2, .5), (s * (w - .30 - .24 * i), .25, .62), (s * (w - .06 - .24 * i), .25, .62), tint('#8a9294', .8 + .08 * (i % 3)), .02, .5, both=True) for i in range(4)]      # (heavy strips, tied back)
        for x0, x1, k in ((-W, -7, 1.4), (-7, 7, 2.6), (7, W, 1.4)): m.F(x0, x1, H, H + k, 0, B); m.box((x0 + x1) / 2, H + k, 0, x1 - x0 + .3, .3, .7, '#b5aa94'); m.box((x0 + x1) / 2, H + k + .3, 0, x1 - x0, .07, .6, SNOW)
        m.quad((W, 0, 0), (W, 0, 12), (W, H, 12), (W, H, 0), B, both=True); m.quad((-W, 0, 0), (-W, 0, 12), (-W, H, 12), (-W, H, 0), B, both=True); m.F(-6.6, 6.6, 7.0, 9.6, -.04, '#e6dcc2'); write(m, 'PACKING HOUSE', 0, 8.35, -.07, .95, '#7a221c', most=12); far or write(m, 'BEEF  PORK  VEAL', 0, 7.25, -.07, .62, '#2a2d2f', most=10)
        for s in (-1, 1):
            m.F(*sorted((s * 6.4, s * 10.6)), 1.1, 4.4, -.03, '#3a4247'); far or [m.F(*sorted((s * 6.4, s * 10.6)), 1.2 + .32 * i, 1.24 + .32 * i, -.05, '#525c62') for i in range(10)]; m.box(s * 8.5, 0, -.8, 4.8, 1.05, 1.6, '#8c877c'); [m.F(s * 12.8 - .8, s * 12.8 + .8, y, y + 1.8, -.03, LIT if y > 5 and s > 0 else '#2c3840', .55 if y > 5 and s > 0 else 0, .4) for y in (1.6, 5.6)]; m.rod((s * 5.6, 6.1, 0), (s * 5.6, 6.3, -.9), .03, .03, 4, IRON); m.lathe(s * 5.6, 6.0, -.9, [(.30, 0), (.08, .22)], 7 if far else 11, '#3f5a4c'); m.ball(s * 5.6, 6.0, -.9, .12, '#fff0cc', 6, 1.0)
        far or [crate(m, 7.4 + .7 * i, 1.05, -.8, .6, .4, .45, 8 * i, far) for i in range(4)]; return m
front_(False); front_(True)
@thing('pk_block', reach=700, foot=0)
def block(far): m = V(6506); m.box(0, 0, 0, .7, .86, .7, '#a8875c'); m.lathe(0, .86, 0, [(.33, 0), (.33, .10), (0, .11)], 6 if far else 10, '#8e3a34'); m.rod((.2, .97, -.1), (.42, 1.02, -.3), .02, .02, 4, '#2a2420'); return m


# ---- boxing murals, 20 m by 4.6, for the college's wall
SK = ['#6b4230', '#b9805a', '#8a5a40', '#d9a47e', '#4f3024']
def boxer(m, x, y, k, z, J, skin, trunks, glove, boots='#e9e2d0', line='#1c1a22', hair='#1c1614', stripe=None, headguard=None, flip=1):
    """a painted fighter from his joints (in units of k m, x to the viewer's left, feet at y): drawn twice, a dark outline and then the colours"""
    q = lambda n: (x - flip * J[n][0] * k, y + J[n][1] * k); lt = tint(skin, 1.25)
    for o, dz in ((.055, 0), (0, -.006)):
        c = lambda a: line if o else a; w = lambda a: (a + 2 * o) * k
        for a, b, w0, w1, col in (('hipB', 'kneeB', .24, .17, skin), ('kneeB', 'footB', .17, .10, skin), ('hipA', 'kneeA', .25, .18, skin), ('kneeA', 'footA', .18, .10, skin)): slab(m, q(a), q(b), w(w0), w(w1), z + dz, c(col))
        for a in ('footB', 'footA'): p = q(a); slab(m, (p[0], p[1] + .16 * k), (p[0], p[1] + .02 * k), w(.13), w(.13), z + dz - .001, c(boots)); slab(m, (p[0], p[1] + .03 * k), (p[0] - flip * .17 * k, p[1] + .02 * k), w(.10), w(.08), z + dz - .001, c(boots))
        slab(m, q('shB'), q('elB'), w(.16), w(.13), z + dz - .002, c(tint(skin, .8))); slab(m, q('elB'), q('haB'), w(.13), w(.10), z + dz - .002, c(tint(skin, .8))); slab(m, q('haB'), (q('haB')[0] - flip * .02 * k, q('haB')[1] + .03 * k), w(.25), w(.24), z + dz - .003, c(tint(glove, .85)))
        hp, ch = P_(*q('hip')), P_(*q('chest')); slab(m, tuple(hp), tuple(ch), w(.30), w(.44), z + dz - .004, c(skin)); slab(m, (q('hip')[0], q('hip')[1] + .06 * k), ((q('kneeA')[0] + q('kneeB')[0]) / 2 * .35 + q('hip')[0] * .65, q('hip')[1] - .22 * k), w(.34), w(.44), z + dz - .005, c(trunks), round_=False)
        o or slab(m, (q('hip')[0] + .17 * k, q('hip')[1] + .07 * k), (q('hip')[0] - .17 * k, q('hip')[1] + .07 * k), .07 * k, .07 * k, z + dz - .006, stripe or '#f0e6cc', round_=False)
        hd = q('head'); slab(m, tuple(ch + (0, .16 * k)), (hd[0], hd[1] - .06 * k), w(.14), w(.12), z + dz - .005, c(skin)); disc(m, *hd, z + dz - .007, w(.21) / 2, w(.27) / 2, c(skin), 0, 14)
        if not o:
            slab(m, (ch[0] + flip * .02 * k, ch[1] + .06 * k), (ch[0] - flip * .13 * k, ch[1] + .05 * k), .13 * k, .10 * k, z - .0125, lt); slab(m, (hp[0] - flip * .03 * k, hp[1] + .16 * k), (hp[0] - flip * .04 * k, hp[1] + .32 * k), .10 * k, .12 * k, z - .0125, tint(skin, 1.12))      # chest and belly in the light
            if headguard: disc(m, hd[0] + flip * .02 * k, hd[1] + .04 * k, z - .0135, .135 * k, .135 * k, headguard, 0, 12); disc(m, hd[0] - flip * .045 * k, hd[1] - .02 * k, z - .014, .075 * k, .095 * k, skin, 0, 10)
            else: slab(m, (hd[0] + flip * .06 * k, hd[1] + .05 * k), (hd[0] - flip * .03 * k, hd[1] + .10 * k), .12 * k, .09 * k, z - .0135, hair)
            slab(m, (hd[0] - flip * .02 * k, hd[1] + .025 * k), (hd[0] - flip * .085 * k, hd[1] + .015 * k), .022 * k, .016 * k, z - .0145, line); slab(m, (hd[0] - flip * .03 * k, hd[1] - .070 * k), (hd[0] - flip * .080 * k, hd[1] - .068 * k), .018 * k, .012 * k, z - .0145, tint(skin, .55)); disc(m, hd[0] - flip * .105 * k, hd[1] - .015 * k, z - .0143, .022 * k, .030 * k, lt, 0, 6)
        slab(m, q('shA'), q('elA'), w(.17), w(.14), z + dz - .009, c(skin)); slab(m, q('elA'), q('haA'), w(.14), w(.11), z + dz - .009, c(skin)); slab(m, q('haA'), (q('haA')[0] - flip * .03 * k, q('haA')[1] + .03 * k), w(.28), w(.26), z + dz - .010, c(glove))
        o or (slab(m, (q('haA')[0] + flip * .02 * k, q('haA')[1] + .07 * k), (q('haA')[0] - flip * .08 * k, q('haA')[1] + .06 * k), .06 * k, .05 * k, z - .017, tint(glove, 1.4)), slab(m, q('shA'), q('elA'), .06 * k, .05 * k, z - .0165, lt))
GUARD = dict(footA=(.38, 0), footB=(-.42, .04), kneeA=(.26, .46), kneeB=(-.24, .46), hipA=(.06, .90), hipB=(-.08, .90), hip=(0, .92), chest=(.05, 1.30), shA=(.02, 1.42), shB=(.18, 1.40), elA=(.16, 1.14), haA=(.36, 1.46), elB=(.40, 1.18), haB=(.50, 1.56), head=(.14, 1.70))
JAB = {**GUARD, 'elB': (.52, 1.42), 'haB': (.92, 1.52), 'chest': (.10, 1.28), 'head': (.20, 1.67), 'footA': (.48, 0)}
HOOK = {**GUARD, 'elA': (.34, 1.42), 'haA': (.68, 1.50), 'chest': (.08, 1.28), 'elB': (.30, 1.16), 'haB': (.36, 1.44)}
WIN = {**GUARD, 'footA': (.22, 0), 'footB': (-.22, .0), 'kneeA': (.16, .46), 'kneeB': (-.16, .46), 'elB': (.34, 1.74), 'haB': (.26, 2.08), 'elA': (-.16, 1.16), 'haA': (-.02, .96), 'chest': (0, 1.30), 'head': (.02, 1.70)}
def mural(n, paint):
    @thing(f'mu_{n}', 20, .2, 1000, foot=0, glow=[11, '#fff0dc', .20, 3.6])
    def f(far):
        """a mural of 20 by 4.6 m on a rendered wall: flat strong colours of the time, its edges flaking"""
        m = V(6600 + n); m.lo = far; paint(m, far); far or [m.F(x, x + w, y, y + h, -.052, tint('#a59c8c', m.R.uniform(.85, 1.05))) for x, y, w, h in ((m.R.uniform(-9.9, 9.5), m.R.uniform(.35, .7) if i % 3 else m.R.uniform(4.5, 4.8), m.R.uniform(.1, .5), m.R.uniform(.04, .16)) for i in range(26))]
        for x in (-6.5, 0, 6.5): m.rod((x, 5.05, 0), (x, 5.25, -.9), .03, .03, 4, IRON); m.lathe(x, 5.12, -.95, [(.22, 0), (.06, .16)], 6 if far else 10, '#33454a'); m.ball(x, 5.12, -.95, .09, '#fff2d8', 6, 1.0)
        return m
def field_(m, col, y0=.35, y1=4.95): m.F(-10, 10, y0, y1, -.012, col); m.box(0, y1, -.01, 20.2, .10, .10, '#8f8676')
def rays(m, x, y, a, b, n=26, far=False):
    for i in range(n):
        if i % 2: continue
        t0, t1 = i / n * 6.283, (i + 1) / n * 6.283; P = []
        for t in (t0, t1): d = P_(math.cos(t), math.sin(t)); k = min((10 - x) / d[0] if d[0] > 1e-6 else (-10 - x) / d[0] if d[0] < -1e-6 else 1e9, (4.95 - y) / d[1] if d[1] > 1e-6 else (.35 - y) / d[1] if d[1] < -1e-6 else 1e9); P.append((x + d[0] * k, y + d[1] * k))
        tri(m, (x, y, -.015), (*P[0], -.015), (*P[1], -.015), a)
    disc(m, x, y, -.017, b, b, '#f2c14a', 0, 18)
def ropes(m, col='#f0e6cc'): [m.F(-10, 10, y, y + .07, -.0185, c) for y, c in ((1.35, col), (1.95, '#b8322a'), (2.55, col))]; m.F(-10, 10, .35, .95, -.0185, '#3f6a8a')
def houses_(m, y, col, lit):
    x = -10.0; R = m.R
    while x < 10: w = min(10 - x, R.uniform(1.0, 1.9)); h = R.uniform(1.2, 2.3); m.F(x, x + w, .35, y + h, -.016, tint(col, R.uniform(.85, 1.12))); [m.F(x + w * a - .13, x + w * a + .13, y + h - .8 - .75 * r, y + h - .4 - .75 * r, -.0175, lit) for a in (.3, .7) for r in range(int(h / .8)) if w > .7]; x += w
@lambda f: mural(0, f)
def _(m, far): field_(m, '#c8452e'); rays(m, 0, 2.0, '#e2682f', 1.9, far=far); ropes(m); boxer(m, 3.1, .62, 2.05, -.022, JAB, SK[0], '#f0e6cc', '#c0261e', stripe='#c0261e'); boxer(m, -3.1, .62, 2.05, -.022, GUARD, SK[1], '#23406a', '#2a6a4a', flip=-1); write(m, 'THE SWEET SCIENCE', 0, 4.2, -.05, .50, '#f6e6b8', most=8)
@lambda f: mural(1, f)
def _(m, far):
    field_(m, '#2f5f7a'); houses_(m, .9, '#7a3a2c', '#f0c260'); disc(m, 5.4, 3.5, -.0155, 1.0, 1.0, '#f2c14a', 0, 18); c = SK[2]; x = -2.2      # one great face behind his gloves
    for o, z in ((.09, -.024), (0, -.028)): q = lambda a: '#161320' if o else a; disc(m, x, 1.0, z, 2.6 + o, 1.25 + o, q('#c0261e'), 0, 18); slab(m, (x, 1.2), (x, 2.3), 1.1 + 2 * o, 1.0 + 2 * o, z - .001, q(c)); disc(m, x, 3.05, z - .002, 1.02 + o, 1.38 + o, q(c), 0, 20)
    slab(m, (x + .72, 3.95), (x - .72, 3.95), .62, .62, -.0315, '#1c1614'); [slab(m, (x + s * .22, 3.33), (x + s * .62, 3.40), .13, .09, -.032, '#1c1614') for s in (-1, 1)]; [(disc(m, x + s * .42, 3.10, -.0325, .19, .095, '#f0e6d8', 0, 10), disc(m, x + s * .40, 3.10, -.033, .085, .09, '#241a18', 0, 8)) for s in (-1, 1)]; slab(m, (x + .05, 3.05), (x + .10, 2.66), .16, .26, -.032, tint(c, 1.22)); slab(m, (x - .28, 2.30), (x + .28, 2.30), .11, .11, -.032, tint(c, .55)); slab(m, (x + .62, 2.95), (x + .52, 2.45), .22, .18, -.0315, tint(c, 1.2))
    for s in (-1, 1): [(slab(m, (x + s * 1.35, .75), (x + s * 1.02, 1.95), 1.2 + 2 * o, 1.15 + 2 * o, z, a), slab(m, (x + s * .62, 1.45), (x + s * .55, 1.95), .42 + 2 * o, .40 + 2 * o, z - .001, a)) for o, z, a in ((.09, -.036, '#161320'), (0, -.040, '#c0261e'))]; slab(m, (x + s * 1.35, 2.15), (x + s * 1.0, 2.35), .22, .20, -.0435, '#e8645a'); slab(m, (x + s * 1.75, .62), (x + s * 1.0, .55), .36, .36, -.0435, '#f0e6cc', round_=False)
    write(m, 'KEEP YOUR', -5.9, 3.3, -.05, .62, '#f6e6b8', most=3.8) if False else None; write(m, 'HANDS UP', 5.4, 2.05, -.05, .82, '#f6e6b8', most=5.6); write(m, 'HEART FIRST', 5.4, 1.15, -.05, .60, '#f2c14a', most=5.6)
@lambda f: mural(2, f)
def _(m, far):
    field_(m, '#e0b23f'); [m.F(-10, 10, y, y + .42, -.014, '#d79a2c') for y in (.9, 1.9, 2.9, 3.9)]; m.F(-10, 10, .35, .75, -.0165, '#7a4a2c')
    x = 1.0      # the heavy bag
    [slab(m, (x, 1.45), (x, 3.35), 1.0 + 2 * o, .96 + 2 * o, -.020 - .004 * (o == 0), c) for o, c in ((.07, '#1c1a22'), (0, '#8a3a28'))]; slab(m, (x, 3.8), (x, 4.95), .06, .06, -.02, '#1c1a22'); [m.F(x - .48, x + .48, y, y + .10, -.027, '#c98a4a') for y in (1.7, 2.4, 3.1)]
    boxer(m, 3.55, .55, 2.0, -.022, HOOK, SK[4], '#b8322a', '#1f3f6a', headguard=None); K = {**GUARD, 'footA': (.10, .16), 'footB': (-.12, .10), 'kneeA': (.18, .55), 'kneeB': (-.04, .52), 'elA': (-.18, 1.10), 'haA': (-.36, .98), 'elB': (.26, 1.10), 'haB': (.44, .98), 'chest': (.02, 1.30), 'head': (.04, 1.68)}
    boxer(m, -4.4, .75, 1.45, -.022, K, SK[3], '#2a6a4a', '#d8d0bc', hair='#6a3a1c', flip=-1); T = [(-4.4 + 1.55 * math.cos(a), 1.95 + 1.9 * math.sin(a)) for a in np.linspace(0, 6.283, 13 if far else 29)]; [slab(m, a, b, .05, .05, -.045, '#1c1a22', round_=False) for a, b in zip(T, T[1:])]      # a girl with a skipping rope
    boxer(m, -7.6, .55, 1.35, -.022, GUARD, SK[0], '#23406a', '#c0261e', headguard='#b8322a', flip=-1); write(m, 'EVERY MORNING', 7.4, 3.9, -.05, .52, '#7a221c', most=4.4); write(m, 'BEFORE SCHOOL', 7.4, 3.15, -.05, .52, '#7a221c', most=4.4)
@lambda f: mural(3, f)
def _(m, far):
    field_(m, '#20304f'); [m.F(x, x + .10, y, y + .10, -.0145, '#f0e6cc') for x, y in ((-9, 4.2), (-6.2, 3.9), (-3, 4.5), (2.2, 4.3), (6.6, 4.4), (8.8, 3.7), (4.6, 3.5), (-8, 3.1))]; houses_(m, .55, '#33476a', '#f0c260')
    for s, x in ((1, 1.45), (-1, -1.25)):      # a pair of gloves on their laces, as tall as a door
        for o, z in ((.09, -.024), (0, -.029)): c = '#12101a' if o else '#b8261e'; slab(m, (x, 1.75), (x + s * .12, 2.75), 1.75 + 2 * o, 1.35 + 2 * o, z, c); slab(m, (x - s * .95, 2.25), (x - s * .78, 2.85), .58 + 2 * o, .5 + 2 * o, z - .001, c); slab(m, (x + s * .10, 3.0), (x + s * .12, 3.7), 1.10 + 2 * o, 1.16 + 2 * o, z - .001, '#12101a' if o else '#e9dfc6', round_=False)
        slab(m, (x + s * .45, 1.6), (x + s * .5, 2.3), .30, .24, -.033, '#e8645a'); [slab(m, (x - .25 + s * .1, 3.1 + .17 * i), (x + .25 + s * .1, 3.18 + .17 * i), .05, .05, -.034, '#7a221c') for i in range(4)]; slab(m, (x + s * .1, 3.7), (.1, 4.95), .06, .06, -.03, '#f0e6cc')
    write(m, 'NORTH SIDE', 6.0, 3.0, -.05, .85, '#f2c14a', most=6); write(m, 'GYM', 6.0, 1.75, -.05, 1.05, '#f0e6cc', most=5); write(m, 'ALL', -5.6, 3.0, -.05, .85, '#f0e6cc', most=5); write(m, 'WELCOME', -5.9, 1.85, -.05, .85, '#f2c14a', most=6)
@lambda f: mural(4, f)
def _(m, far): field_(m, '#3b7a62'); rays(m, -1.0, 1.6, '#57967a', 1.7, far=far); ropes(m, '#e9dfc6'); boxer(m, 0, .62, 2.05, -.022, WIN, SK[2], '#e0b23f', '#b8261e', stripe='#1c1a22'); boxer(m, 5.4, .62, 1.85, -.021, GUARD, SK[3], '#b8322a', '#23406a', hair='#8a5a2c'); boxer(m, -5.6, .62, 1.85, -.021, HOOK, SK[0], '#23406a', '#e9dfc6', flip=-1); write(m, 'ONE MORE ROUND', 0, 4.28, -.05, .46, '#f6e6b8', most=6.4) if not far else None


# ---- the press at work, and signs of light over a sleeping street
@thing('nn_press', 26, 14, 1300, foot=0, glow=[13, '#ffe6bc', .85, 3.4])
def press(far):
    """a newspaper's works at four in the morning: behind tall windows the press runs, paper races over the rollers; bundles wait on the dock"""
    m = V(6700); W, D, H = 26.0, 14.0, 15.5; body(m, W, D, H, far); m.paint(lambda: [m.F(a, b, c, d, 0, '#ffffff') for a, b, c, d in ((-13, 13, 6.2, H), (-13, -12.2, 0, 6.2), (12.2, 13, 0, 6.2), (3.4, 4.4, 0, 6.2), (-13, 13, 5.6, 6.2))])
    for i in range(3 if far else 5):      # the hall behind the glass
        x0 = -12.2 + 15.6 * i / (3 if far else 5); x1 = -12.2 + 15.6 * (i + 1) / (3 if far else 5); m.F(x0, x1, .9, 5.6, 2.8, '#d9c090', .34); m.F(x0, x1 - .12, .0, .9, 0, '#3a4a44'); m.box(x1 - .06, .9, 0, .12, 4.7, .16, '#2f3a36'); m.F(x0, x1, 3.2, 3.28, -.02, '#2f3a36')
    m.quad((3.4, .92, 0), (-12.2, .92, 0), (-12.2, .92, 2.8), (3.4, .92, 2.8), '#8a7a5c', .10, both=True); m.quad((3.4, 5.6, 0), (-12.2, 5.6, 0), (-12.2, 5.6, 2.8), (3.4, 5.6, 2.8), '#f6e2b0', .6, both=True)
    for i in range(4):      # the press: green frames, steel rollers, the white web of paper up and over
        x = -10.6 + 3.9 * i; m.box(x, .92, 2.0, 2.9, 2.9, 1.0, '#2f5a4a'); m.box(x, 3.82, 2.0, 2.4, .5, .9, '#274a3e'); [m.lathe(x + a, b, 1.42, [(.34, -.12), (.34, .12), (0, .13)], 7 if far else 14, '#c9ced2', .12, .5, axis=(0, 0, -1)) for a, b in ((-.75, 1.9), (.1, 2.6), (.8, 1.8), (.1, 1.35))]; m.quad((x + 1.9, 4.55, 1.30), (x - 1.2, 4.35, 1.30), (x - 1.2, 4.20, 1.30), (x + 1.9, 4.40, 1.30), '#fbf6e6', .7, both=True); m.quad((x + .32, 2.6, 1.26), (x + .52, 2.6, 1.26), (x + 1.0, 4.4, 1.28), (x + .8, 4.4, 1.28), '#fbf6e6', .7, both=True); m.quad((x - .95, 1.9, 1.26), (x - .75, 1.9, 1.26), (x - .30, 4.3, 1.28), (x - .50, 4.3, 1.28), '#f2ecd8', .6, both=True)
    m.F(4.4, 12.2, 1.2, 5.0, 1.8, '#c9a870', .30); [m.box(x, 1.2, .1, .22, 3.9, .3, '#2f5a4a') for x in (6.35, 8.3, 10.25)]; [m.F(x - .75, x + .75, 1.2 + .5 * j, 1.62 + .5 * j, 1.74, tint('#8a7050', .8 + .1 * j), .16) for x in (5.4, 9.3) for j in range(4)]; m.quad((8.0, 4.7, 1.6), (6.7, 4.7, 1.6), (6.7, 1.3, .0), (8.0, 1.3, .0), '#8f979b', .10, .5, both=True)      # stacks inside, a chute
    [m.lathe(x, 4.3, .9, [(.30, 0), (.08, .2)], 7 if far else 11, '#2f5a4a') or m.ball(x, 4.3, .9, .11, '#fff2d0', 6, 1.0) for x in (5.4, 7.3, 9.3, 11.2)]; [(m.lathe(x, 1.2, .9, [(.17, 0), (.21, .9), (.24, 1.35), (.09, 1.5)], 7, c) or m.ball(x, 2.86, .88, .13, '#8a6248', 7)) for x, c in ((11.2, '#3a4a5a'), (7.6, '#6a5a44'))]; m.box(8.3, 0, -.9, 8.2, 1.2, 1.8, '#8c877c'); m.box(8.3, 1.2, .6, 8.0, .02, 2.4, '#6a6458'); m.quad((12.4, 5.1, 0), (4.2, 5.1, 0), (4.2, 4.6, -2.2), (12.4, 4.6, -2.2), '#5a6a66', both=True); m.quad((12.4, 5.14, 0), (4.2, 5.14, 0), (4.2, 4.64, -2.2), (12.4, 4.64, -2.2), SNOW, both=True); R = m.R
    for i in range(6 if far else 20): x = 4.9 + .62 * (i % 10) + R.uniform(-.05, .05); m.box(x, 1.2 + .30 * (i // 10), -1.1 + .5 * ((i * 7) % 3), .50, .28, .36, tint('#e6dfcc', R.uniform(.85, 1.05))); far or m.box(x, 1.2 + .30 * (i // 10), -1.1 + .5 * ((i * 7) % 3), .06, .285, .365, '#7a6a50')
    m.F(-12, 12, 6.7, 8.1, -.05, '#1c2a3a'); write(m, 'THE MORNING EDITION', 0, 6.98, -.10, .86, '#ffe2a4', .95, most=21); disc(m, 0, 11.9, -.12, 1.25, 1.25, '#fff2d0', .8, 10 if far else 20); m.lathe(0, 11.9, 0, [(1.5, 0), (1.5, .10), (1.26, .12)], 10 if far else 20, '#8a7a4a', 0, .4, axis=(0, 0, -1)); slab(m, (0, 11.9), (.42, 11.3), .10, .07, -.14, '#1c1a22'); slab(m, (0, 11.9), (-.05, 12.85), .08, .05, -.14, '#1c1a22')
    for x in (-10.5, -7.5, -4.5, 4.5, 7.5, 10.5): [sash(m, x, y, 1.5, 2.1, far, .6 if (x > 0) ^ (y > 11) else 0) for y in (8.9, 12.1)]
    cornice(m, W, H, far, '#4a5a50', big=.8); return m
def neon(n, W, H, seed, word, col, col2, sub, paint, base):
    @thing(f'nn_{n}', W, 10, 1200, foot=0, glow=[8.5, col, .80, 3.4])
    def f(far):
        """a house with a sign of light that stands out over the pavement: tubes round its edge, one letter over the other"""
        m = V(seed); body(m, W, 10, H, far); m.paint(lambda: m.F(-W / 2, W / 2, 3.6, H, 0, '#ffffff')); m.F(-W / 2, W / 2, 0, 3.6, 0, paint); m.box(0, 3.5, -.12, W, .24, .30, tint(paint, 1.3)); m.box(0, 3.74, -.12, W, .05, .28, SNOW); base(m, W, far)
        for q in range(int((H - 5) / 2.95)):
            for x in (-W * .28, W * .28 - (.0 if W > 7 else .1)): sash(m, x, 4.35 + 2.95 * q, .92, 1.65, far, .6 if (seed + q * 3 + (x > 0)) % 4 == 0 else 0)
        cornice(m, W, H, far, paint); h = .78 * len(word) + .5; x = W * .5 - .55 if seed % 2 else -W * .5 + .55; y0 = 4.0
        m.box(x, y0, -1.05, .26, h, 1.25, '#1b1e26'); [m.rod((x, y0 + a, -.4), (x, y0 + a + .3, .05), .03, .03, 4, IRON) for a in (.3, h - .3)]
        for s in (-1, 1):      # both faces, seen from up and down the street
            X = x + s * .15; e = [(y0 + .08, -1.62), (y0 + .08, -.50), (y0 + h - .08, -.50), (y0 + h - .08, -1.62)]; [tube(m, (X, *a), (X, *b), .028, 4 if far else 6, col) for a, b in zip(e, e[1:] + e[:1])]
            for i, ch in enumerate(word):
                def put_(ch=ch): write(m, ch, 0, 0, 0, .58, col2, 1.0, most=.8)
                m.turned(put_, X + s * .02, -1.06, -90 * s, y0 + h - .84 - .78 * i)
        sub and (m.box(0, 3.0, -.20, W * .66, .50, .10, '#14161c'), write(m, sub, 0, 3.10, -.27, .30, col, 1.0, most=W * .6)); return m
def lounge(m, W, far): m.F(-W * .40, W * .06, .8, 2.8, .02, '#8a3a4a', .42); far or [m.F(x, x + .10, .8, 2.8, 0, '#5a1f2c', .15) for x in np.arange(-W * .40, W * .06, .24)]; m.F(W * .16, W * .36, .1, 2.6, .03, '#f0b070', .62); m.F(W * .18, W * .34, .1, 1.5, .02, '#6a2f22', .2)
def lobby(m, W, far): m.F(-W * .44, W * .44, .5, 2.9, .03, '#f2cf92', .62); [m.box(x, 0, -.05, .16, 3.4, .22, '#c9b88a') for x in (-W * .44, -W * .16, W * .16, W * .44)]; m.F(-W * .13, W * .13, .1, 2.5, .0, '#7a4a2a', .25); m.quad((W * .2, 3.35, 0), (-W * .2, 3.35, 0), (-W * .2, 3.05, -2.2), (W * .2, 3.05, -2.2), '#7a221c', both=True); far or [m.lathe(x, .5, .0, [(.2, 0), (.26, .5), (.12, .62), (.30, 1.1)], 7, '#3f6a3a', .2) for x in (-W * .30, W * .30)]
def drugs(m, W, far):
    m.F(-W * .44, W * .20, .7, 2.85, .5, '#e8e6d0', .62); R = m.R; m.box(-W * .12, 0, -.02, W * .66, .7, .12, '#2f6a5a')
    for y in (.9, 1.5, 2.1): m.box(-W * .12, y, .34, W * .62, .03, .2, '#b8b4a0'); far or [m.box(-W * .42 + .27 * i, y + .03, .34, .13, R.uniform(.2, .38), .1, ['#c0392b', '#2a6a9a', '#e2b23c', '#3a8a5a', '#d8d0bc'][int(R.uniform(0, 4.99))], .25) for i in range(int(W * .6 / .27))]
    m.F(W * .26, W * .42, .1, 2.6, .02, '#f2e2b0', .6)
neon('hotel', 9.6, 15.6, 6711, 'HOTEL', '#ff4a3a', '#ffe0c0', 'ROOMS', '#4a3a44', lobby); neon('jazz', 7.2, 9.9, 6712, 'JAZZ', '#4ab8ff', '#e4f4ff', 'LAST SET 5 AM', '#2a2438', lounge); neon('drugs', 7.8, 12.6, 6713, 'DRUGS', '#3ae08a', '#eafff0', 'OPEN ALL NIGHT', '#2f4a46', drugs)
@thing('nn_chapel', 13, 22, 1500, foot=0, glow=[8, '#ffcf90', .5, 3])
def chapel(far):
    """a small brick church between the houses, candles behind its coloured glass"""
    m = V(6720); W, H = 12.0, 9.0; m.paint(lambda: (m.F(-6, 6, 0, H, 0, '#ffffff'), m.quad((-6, H, 0), (6, H, 0), (0, H + 7.0, 0), (0, H + 7.0, 0), '#ffffff', both=True), [m.quad((s * 6, -1, 0), (s * 6, -1, 22), (s * 6, H, 22), (s * 6, H, 0), '#f0f0f0', both=True) for s in (-1, 1)])); [m.quad((s * 6.4, H - .4, -.3), (0, H + 7.2, -.3), (0, H + 7.2, 22), (s * 6.4, H - .4, 22), SNOW, both=True) for s in (-1, 1)]; CG = ['#d8482e', '#2f6ac0', '#e8b23a', '#2f8a5a', '#8a3a9a']
    n = 8 if far else 16; m.lathe(0, 10.0, 0, [(1.9, 0), (1.9, .12), (1.55, .14)], n, MARBLE2, axis=(0, 0, -1))
    for i in range(n): a, b = i / n * 6.283, (i + 1) / n * 6.283; [m.quad((r0 * math.cos(a), 10 + r0 * math.sin(a), -.03), (r0 * math.cos(b), 10 + r0 * math.sin(b), -.03), (r1 * math.cos(b), 10 + r1 * math.sin(b), -.03), (r1 * math.cos(a), 10 + r1 * math.sin(a), -.03), CG[(i * k + j) % 5], .62, both=True) for j, (r0, r1, k) in enumerate(((.12, .7, 1), (.76, 1.5, 2)))]
    for x in (-4.0, 4.0): [m.F(x - .5 + .34 * i, x - .5 + .34 * i + .30, 2.4 + .62 * j, 2.4 + .62 * j + .56, -.03, CG[(i * 2 + j * 3 + (x > 0)) % 5], .55) for i in range(3) for j in range(1 if far else 6)]; m.box(x, 2.2, -.06, 1.3, .16, .2, MARBLE2)
    m.box(-1.5, 0, -.1, .4, 4.2, .4, MARBLE2); m.box(1.5, 0, -.1, .4, 4.2, .4, MARBLE2); m.F(-1.3, 1.3, .4, 4.0, -.02, '#7a2a22'); m.F(-.25, .25, .4, 3.4, -.04, '#ffd89a', .8); steps(m, 0, 4.0, 3, far); m.box(0, H + 7.0, 1.6, 1.8, 3.6, 1.8, '#d8d2c2'); m.lathe(0, H + 10.6, 1.6, [(1.35, 0), (0, 6.0)], 4 if far else 8, SLATE); m.rod((0, H + 16.4, 1.6), (0, H + 18, 1.6), .05, .05, 4, '#d8b04a'); m.rod((-.45, H + 17.3, 1.6), (.45, H + 17.3, 1.6), .05, .05, 4, '#d8b04a'); return m
@thing('ca_plow', 3, 8, 700, foot=0, glow=[8, '#ffb040', .75, 1.6])
def plow(far):
    """the city's plough at work: a dump truck, an orange light on its roof, salt in its bed, a wave of snow off its blade; it runs along -z"""
    m = V(6730); Y, K = '#c98a24', '#1d1f22'; m.box(0, .75, .2, 1.0, .25, 6.4, K); m.box(0, 1.0, -1.9, 2.2, 1.75, 1.7, Y); m.box(0, .95, -3.2, 1.9, .95, 1.1, Y); m.box(0, 2.75, -1.9, 2.0, .10, 1.6, SNOW); [m.quad((s * 1.11, 1.75, -2.6), (s * 1.11, 1.75, -1.3), (s * 1.05, 2.6, -1.3), (s * 1.05, 2.6, -2.45), '#2a3640', 0, .5, both=True) for s in (-1, 1)]; m.F(-.9, .9, 1.8, 2.6, -2.77, '#2a3640', 0, .5)
    for s in (-1, 1): m.quad((s * 1.15, 1.1, -.9), (s * 1.15, 1.1, 3.4), (s * 1.3, 2.3, 3.4), (s * 1.3, 2.3, -.9), tint(Y, .8), both=True); disc(m, s * .72, 1.35, -3.78, .14, .14, '#fff2cc', 1.0, 8); m.quad((s * .95 - .12, 1.0, 3.46), (s * .95 + .12, 1.0, 3.46), (s * .95 + .12, 1.16, 3.46), (s * .95 - .12, 1.16, 3.46), '#ff3420', .9, both=True); [m.lathe(s * 1.02, .5, z, [(.5, -.16), (.5, .16), (.26, .17), (0, .18)], 8 if far else 16, K, axis=(s, 0, 0)) for z in (-2.9, 1.5, 2.6)]
    m.quad((-1.3, 2.3, 3.4), (1.3, 2.3, 3.4), (1.15, 1.1, 3.4), (-1.15, 1.1, 3.4), tint(Y, .75), both=True); far or write(m, 'CITY STREETS', 0, 1.62, 3.44, .26, '#1c1a16', most=1.9) if False else None; m.lathe(0, 2.1, 1.2, [(1.15, 0), (.6, .5), (0, .7)], 7, '#cfd4da'); m.lathe(0, 2.85, -1.9, [(.17, 0), (.17, .16), (.08, .26)], 8, '#ffa01e', 1.0); m.rod((.9, 2.7, -1.0), (.9, 3.4, -1.0), .06, .06, 5, '#6a6e70')
    B = [(-1.75, -4.15), (1.75, -5.05)]; [m.quad((B[0][0], y0, B[0][1] + d0), (B[1][0], y0, B[1][1] + d0), (B[1][0], y1, B[1][1] + d1), (B[0][0], y1, B[0][1] + d1), tint('#b8541e', k), both=True) for y0, y1, d0, d1, k in ((.06, .45, 0, .16, 1), (.45, .95, .16, .05, 1.15))]
    R = m.R; [m.ball(-1.5 - .22 * i ** .8 + R.uniform(-.2, .2), .18 + .55 * math.sin(min(3.1, i * .22)) + R.uniform(-.1, .1), -4.2 + .26 * i, R.uniform(.12, .30), tint('#e6edf5', R.uniform(.85, 1.02)), 5) for i in range(5 if far else 15)]; return m


# ---- Broad Street: houses that differ
def grid(m, W, y0, fh, n, cols, far, wall, win='#2f3b44', lit=(), pier=None, z=0, ww=.52, hh=.62, x0=None):
    """floors of windows in a front of W: far away a floor is one band"""
    a = -W / 2 if x0 is None else x0
    for q in range(n):
        y = y0 + q * fh
        for i in range(cols): x = a + W * (i + .5) / cols; w = W / cols * ww; on = (q * 7 + i * 5) % 11 in lit; m.F(x - w / 2, x + w / 2, y + fh * .18, y + fh * (.18 + hh), z - .03, '#ffd08a' if on else win, .6 if on else 0, .45); far or (m.box(x, y + fh * .13, z - .05, w + .16, .12, .16, tint(wall, 1.15)), m.F(x - .025, x + .025, y + fh * .18, y + fh * (.18 + hh), z - .05, tint(wall, .8)))
    if pier:
        for i in range(cols + 1): m.box(a + W * i / cols, y0, z - .06, W / cols * .20, n * fh, .16, pier)
def shaft(m, W, D, y0, y1, col, z=0): m.quad((W / 2, y0, z), (-W / 2, y0, z), (-W / 2, y1, z), (W / 2, y1, z), col); [m.quad((s * W / 2, y0, z), (s * W / 2, y0, z + D), (s * W / 2, y1, z + D), (s * W / 2, y1, z), tint(col, .93), both=True) for s in (-1, 1)]; m.quad((W / 2, y1, z), (-W / 2, y1, z), (-W / 2, y1, z + D), (W / 2, y1, z + D), SNOW)
def column(m, x, z, y0, h, r, far, col): m.lathe(x, y0, z, [(r * 1.35, 0), (r * 1.35, r * .5), (r, r * .8), (r * .86, h - r * 1.6), (r * 1.3, h - r * .6), (r * 1.45, h - r * .5), (r * 1.45, h)], 7 if far else 14, col)
BD = {}
def grand(n, W, D, fn, glow=None):
    @thing(f'bd_{n}', W, D, 3000, foot=0, glow=glow)
    def f(far): m = V(6800 + len(BD) * 7); fn(m, W, D, far); return m
    BD[n] = W
def hotel(m, W, D, far):      # limestone below, brick above, a green roof
    L_, B = '#d2c8b2', '#8e5240'; shaft(m, W, D, 0, 9.5, L_); shaft(m, W, D, 9.5, 41, B); shaft(m, W, D, 41, 47, L_); grid(m, W, 9.5, 3.5, 9, 9, far, B, lit=(3,)); grid(m, W, 41, 5.4, 1, 9, far, L_, hh=.66); [m.box(0, y, -.3, W + .8, .5, .9, tint(L_, 1.06)) for y in (9.2, 40.8, 47)]; m.quad((W / 2 + .3, 47.5, -.5), (-W / 2 - .3, 47.5, -.5), (-W / 2 + 2, 52, 2.5), (W / 2 - 2, 52, 2.5), '#5f8f7e'); [m.box(x, 47.5, .6, 1.8, 2.8, 1.6, L_) for x in np.linspace(-W * .38, W * .38, 5)]
    for x in np.linspace(-W * .40, W * .40, 5): m.F(x - 1.3, x + 1.3, .6, 6.2, -.03, '#e8c890' if abs(x) > 1 else '#7a4a2a', .5); disc(m, x, 6.2, -.035, 1.3, 1.1, '#e8c890', .5, 10)
    m.box(0, 4.5, -2.3, 8, .5, 4.4, '#2f4a40'); m.box(0, 4.4, -2.3, 7.6, .08, 4.0, '#fff0c8', .9); write(m, 'GRAND HOTEL', 0, 4.58, -4.56, .34, '#ffe2a4', .9, most=7); [m.box(s * W * .36, 9.8, -1.0, .1, 6, .1, IRON) or m.quad((s * W * .36, 11, -1.0), (s * W * .36, 11, -3.2), (s * W * .36, 14.4, -3.0), (s * W * .36, 14.4, -1.0), ['#c8202c', '#2a4f9a'][s > 0], both=True) for s in (-1, 1)]
def bank(m, W, D, far):      # a temple with its money inside
    S = '#d9d2c0'; shaft(m, W, D, 0, 17, S, 3.4); m.box(0, 0, 1.2, W, 1.3, 4.6, tint(S, .92)); [m.box(0, 0, -1.0 - .5 * i, W * .6, 1.3 - .3 * (i + 1), .5, tint(S, .96)) for i in range(3)]; [column(m, x, .5, 1.3, 11.2, .75, far, S) for x in np.linspace(-W / 2 + 1.3, W / 2 - 1.3, 6)]; m.box(0, 12.5, 1.3, W + .4, 1.9, 4.0, tint(S, 1.04)); write(m, 'SAVINGS & TRUST', 0, 12.95, -.75, .85, '#6a6250', most=W * .8); m.quad((-W / 2 - .3, 14.4, -.75), (W / 2 + .3, 14.4, -.75), (0, 18.6, -.75), (0, 18.6, -.75), S, both=True); [m.quad((s * (W / 2 + .5), 14.4, -1.0), (0, 18.9, -1.0), (0, 18.9, 8), (s * (W / 2 + .5), 14.4, 8), SNOW, both=True) for s in (-1, 1)]; m.F(-2.0, 2.0, 1.3, 8.0, 3.36, '#5a4a2a', 0, .4); [m.F(x - 1.0, x + 1.0, 2.6, 9.4, 3.36, '#e2bd80', .35) for x in (-W * .28, W * .28)]; far or m.lathe(0, 16.0, -.8, [(.9, 0), (.8, .12), (0, .14)], 14, tint(S, .85), axis=(0, 0, -1))
def opera(m, W, D, far):      # white glazed tiles, one great arch, lamps by the hundred
    T = '#e9e3d2'; shaft(m, W, D, 0, 20, T); m.box(0, 20, -.3, W + .6, 1.0, 1.2, T); m.quad((-6, 21, -.4), (6, 21, -.4), (4.4, 24.4, -.4), (-4.4, 24.4, -.4), T, both=True); n = 8 if far else 18; A = [(5.6 * math.cos(a), 11 + 5.6 * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]
    [tri(m, (0, 11, -.04), (*p, -.04), (*q, -.04), '#f0c680', .55) for p, q in zip(A, A[1:])]; m.F(-5.6, 5.6, 7, 11, -.04, '#f0c680', .55); [m.quad((*p, -.2), (*q, -.2), (q[0] * 1.14, 11 + (q[1] - 11) * 1.14, -.2), (p[0] * 1.14, 11 + (p[1] - 11) * 1.14, -.2), '#3f8a86' if i % 2 else '#d8a83a', both=True) for i, (p, q) in enumerate(zip(A, A[1:]))]; [m.F(x - .09, x + .09, 7, 11 + math.sqrt(max(0, 5.6 ** 2 - x * x)), -.06, T) for x in np.linspace(-4.2, 4.2, 5)]; m.F(-5.6, 5.6, 10.9, 11.1, -.06, T)
    for s in (-1, 1): m.box(s * (W / 2 - 1.6), 0, -.25, 2.6, 21.5, .7, tint(T, 1.03)); m.lathe(s * (W / 2 - 1.6), 21.5, 0, [(1.3, 0), (1.2, 1.2), (.4, 2.0), (0, 2.6)], 6 if far else 12, '#3f8a86'); far or [m.F(*sorted((s * (W / 2 - 2.4), s * (W / 2 - .8))), 3 + 3 * i, 3.5 + 3 * i, -.62, ['#3f8a86', '#d8a83a'][i % 2]) for i in range(6)]
    m.box(0, 4.7, -2.0, W * .74, 1.5, 3.8, '#7a221c'); m.box(0, 4.6, -2.0, W * .74, .1, 3.8, '#fff0c8', 1.0); m.F(-W * .35, W * .35, 4.95, 5.95, -3.93, '#fff4dc', .8); write(m, 'OPERA HOUSE', 0, 5.12, -3.98, .62, '#7a221c', most=W * .62); [m.ball(x, 6.28, -3.86, .09, '#ffe2a8', 4 if far else 6, 1.0) for x in np.linspace(-W * .36, W * .36, 8 if far else 22)]; m.F(-W * .34, W * .34, .4, 4.2, -.03, '#e8bf80', .5); [m.box(x, 0, -.08, .3, 4.6, .3, '#5a2a22') for x in np.linspace(-W * .34, W * .34, 6)]
def deco(m, W, D, far):      # a tower that steps back, all upright lines
    C = '#b9a585'; K = [(1, 0, 34, 10), (.72, 2.4, 50, 7), (.44, 5.0, 60, 4)]; y = 6.5
    m.F(-W / 2, W / 2, 0, 6.5, 0, '#3a3431'); [m.quad((s * W / 2, 0, 0), (s * W / 2, 0, D), (s * W / 2, 6.5, D), (s * W / 2, 6.5, 0), '#3a3431', both=True) for s in (-1, 1)]
    for k, z, top, c in K: shaft(m, W * k, D - 2 * z, y, top, C, z); grid(m, W * k, y, 3.4, int((top - y) / 3.4), c, far, C, lit=(2,), pier=tint(C, 1.12), z=z, ww=.46); m.box(0, top - .2, z, W * k + .3, 1.2, .6, '#6f8f86'); far or [m.box(x, top + .9, z, .5, 1.8, .4, tint(C, 1.15)) for x in np.linspace(-W * k * .46, W * k * .46, c + 1)]; y = top
    m.lathe(0, 60, 5 + (D - 10) / 2, [(2.4, 0), (1.8, 4), (.6, 7), (0, 14)], 4 if far else 8, '#6f8f86'); [m.F(-W * .44 + W * .88 * i / 5 + .2, -W * .44 + W * .88 * (i + 1) / 5 - .2, .7, 4.2, -.03, '#f0c680', .5) for i in range(5)]; m.F(-W * .46, W * .46, 4.6, 6.0, -.05, '#c8a24a'); far or [m.quad((x - .7, 4.7, -.07), (x + .7, 4.7, -.07), (x, 5.9, -.07), (x, 5.9, -.07), '#3a3431', both=True) for x in np.linspace(-W * .4, W * .4, 7)]
def club(m, W, D, far):      # brownstone, two curved stairs, a lamp on every post
    B = '#7d4a3a'; shaft(m, W, D, 0, 15, B); m.quad((W / 2, 15, 0), (-W / 2, 15, 0), (-W / 2 + 1, 19.5, 2.4), (W / 2 - 1, 19.5, 2.4), MANS); m.box(0, 14.8, -.2, W + .5, .6, .9, tint(B, 1.2)); grid(m, W, 4.2, 5.2, 2, 7, far, B, lit=(4, 9), hh=.66); [m.box(x, 15.6, .4, 1.6, 2.4, 1.4, tint(B, 1.15)) for x in np.linspace(-W * .38, W * .38, 5)]; m.box(0, 0, -1.2, 5, 2.6, 2.4, tint(B, 1.1)); m.F(-1.1, 1.1, 2.6, 6.4, -.05, '#e8bf80', .5); m.box(0, 6.6, -.8, 4.6, .4, 1.7, tint(B, 1.25)); [column(m, s * 1.8, -1.3, 2.6, 4.0, .22, far, tint(B, 1.25)) for s in (-1, 1)]
    for s in (-1, 1):
        k = 4 if far else 11
        for i in range(k): a = i / k * 1.45; x, z = s * (2.5 + 3.4 * math.sin(a)), -1.2 - 2.6 * (1 - math.cos(a)); m.box(x, 0, z, .75, 2.6 * (1 - (i + 1) / (k + 1)), 1.9, tint(B, 1.15 - .03 * (i % 2)), yaw=-s * a * .6)
        m.rod((s * 6.0, 0, -4.0), (s * 6.0, 2.6, -4.0), .06, .05, 5, IRON); m.ball(s * 6.0, 2.8, -4.0, .22, '#fff0cc', 6, 1.0); m.rod((s * W * .33, 9.5, -.1), (s * W * .33, 12.4, -2.4), .05, .04, 4, '#c9c6bc'); m.quad((s * W * .33, 11.0, -1.3), (s * W * .33, 12.4, -2.4), (s * W * .33, 9.6, -2.6), (s * W * .33, 8.4, -1.5), '#2a3f7a', both=True)
def motors(m, W, D, far):      # four floors of glass and new cars
    T = '#dcd6c6'; shaft(m, W, D, 0, 19, T); m.F(-W / 2 + .6, W / 2 - .6, .4, 5.2, 1.6, '#f2dcae', .55); m.quad((W / 2 - .6, .4, 0), (-W / 2 + .6, .4, 0), (-W / 2 + .6, .4, 1.6), (W / 2 - .6, .4, 1.6), '#b8a888', .2, both=True); m.F(-W / 2 + .6, W / 2 - .6, .4, 5.2, -.02, '#f2dcae', .50)
    for i, (x, c) in enumerate(((-W * .30, '#a8322a'), (0, '#2f5a7a'), (W * .30, '#d8c9a4'))): m.box(x, .75, -.06, 4.6, .55, .05, c, .10); m.quad((x - 1.4, 1.3, -.09), (x + 1.4, 1.3, -.09), (x + .9, 1.85, -.09), (x - .9, 1.85, -.09), tint(c, .8), .08, both=True); [disc(m, x + s * 1.45, .75, -.10, .33, .33, '#1c1c1e', 0, 10) for s in (-1, 1)]
    [m.box(x, 0, -.1, .5, 5.8, .4, T) for x in np.linspace(-W / 2 + .3, W / 2 - .3, 4)]; m.box(0, 5.4, -.2, W, .9, .6, '#2f4a6a'); write(m, 'MOTOR CARS', 0, 5.55, -.55, .6, '#ffe2a4', .9, most=W * .7); grid(m, W, 6.6, 4.0, 3, 4, far, T, hh=.72, ww=.84); m.box(0, 18.8, -.3, W + .5, .8, 1.0, '#6f8f86'); far or [m.lathe(x, 17.4, -.1, [(.7, 0), (.6, .14), (.2, .2), (0, .2)], 10, '#3f8a86', axis=(0, 0, -1)) for x in np.linspace(-W * .38, W * .38, 4)]
def clock(m, W, D, far):      # an office with a clock over the corner
    B, S = '#6f3e30', '#cfc5ae'; shaft(m, W, D, 0, 7, S); shaft(m, W, D, 7, 30, B); grid(m, W, 7, 3.8, 6, 6, far, B, lit=(1, 6), ww=.5); m.box(0, 29.8, -.4, W + .8, .9, 1.4, S); x = W / 2 - 3.6; m.box(x, 30.7, 3.2, 6.4, 11, 6.4, B); m.box(x, 41.7, 3.2, 7.2, .7, 7.2, S); m.lathe(x, 42.4, 3.2, [(4.2, 0), (2.6, 3.2), (1.2, 4), (1.1, 6), (0, 9)], 4 if far else 8, '#5f8f7e')
    m.lathe(x, 37, -.02, [(2.3, 0), (2.3, .12), (2.0, .14)], 10 if far else 20, S, axis=(0, 0, -1)); disc(m, x, 37, -.18, 1.95, 1.95, '#fff2d0', .55, 10 if far else 20); slab(m, (x, 37), (x + .5, 36.1), .16, .10, -.21, '#1c1a22'); slab(m, (x, 37), (x - .2, 38.6), .12, .07, -.21, '#1c1a22')
    for i in range(3): a = -W / 2 + 1 + (W - 2) * i / 3; m.F(a + .3, a + (W - 2) / 3 - .3, .7, 4.8, -.03, '#e8c890', .5); m.quad((a + (W - 2) / 3 - .1, 5.4, 0), (a + .1, 5.4, 0), (a + .1, 4.6, -1.6), (a + (W - 2) / 3 - .1, 4.6, -1.6), ['#2f6a4a', '#8a2f2a', '#2f4a7a'][i], both=True)
for _n, _w, _d, _fn in (('hotel', 26, 18, hotel), ('bank', 19, 24, bank), ('opera', 25, 30, opera), ('deco', 21, 20, deco), ('club', 24, 20, club), ('motors', 22, 20, motors), ('clock', 18, 18, clock)): grand(_n, _w, _d, _fn)


# ---- gardens before City Hall, and what stands in them
@thing('ci_bed', 12, 4.4, 700, foot=0)
def bed(far):
    """a long bed in a granite kerb: clipped box round it, winter heather and red dogwood in rows, a cone of yew at each end"""
    m = V(6900); W, D = 12.0, 4.2; R = m.R; m.box(0, 0, 0, W, .42, D, '#b8b0a0'); m.box(0, .40, 0, W - .5, .06, D - .5, '#4a3a2c')
    for s in (-1, 1): m.box(0, .42, s * (D / 2 - .5), W - .9, .42, .42, '#3a5a3c'); m.box(s * (W / 2 - .55), .42, 0, .42, .42, D - 1.1, '#3a5a3c'); far or m.box(0, .84, s * (D / 2 - .5), W - 1.0, .03, .34, '#dfe6ee')
    for i in range(12 if far else 64): x, z = R.uniform(-W / 2 + 1.7, W / 2 - 1.7), R.uniform(-1.05, 1.05); c = ['#b0608a', '#8a4a9a', '#e8dcea'][0 if z < -.35 else 1 if z < .35 else 2]; cap(m, x, .50, z, R.uniform(.13, .22) * (1.6 if far else 1), tint(c, R.uniform(.85, 1.12)), n=5)
    far or [m.rod((x + R.uniform(-.1, .1), .45, z), (x + R.uniform(-.35, .35), R.uniform(1.0, 1.6), z + R.uniform(-.25, .25)), .012, .006, 3, '#b8321e') for x in np.arange(-3.4, 3.6, .32) for z in (-.1, .2)]
    for s in (-1, 1): m.lathe(s * (W / 2 - 1.25), .45, 0, [(.62, 0), (.58, .3), (.10, 2.3), (0, 2.45)], 7 if far else 11, '#2f4d36')
    return m
@thing('ci_urn', 1.6, 1.6, 600, foot=0)
def urn(far): m = V(6901); n = 8 if far else 14; m.box(0, 0, 0, 1.3, .9, 1.3, '#c2b8a4'); m.box(0, .9, 0, 1.45, .12, 1.45, '#d0c6b2'); m.lathe(0, 1.02, 0, [(.36, 0), (.20, .14), (.55, .50), (.72, .86), (.62, .90), (0, .86)], n, '#cfc6b4'); [cap(m, .46 * math.cos(a), 1.9, .46 * math.sin(a), .20, ['#c8426a', '#f0e6da'][i % 2], n=5) for i, a in enumerate(np.arange(8) * .785)]; m.lathe(0, 1.86, 0, [(.34, 0), (.30, .5), (0, 1.5)], n, '#2f4d36'); return m
@thing('ci_clock', 1, 1, 700, foot=0, glow=[5, '#fff0d0', .35, 3.6])
def post_clock(far):
    m = V(6902); K = '#26352f'; m.lathe(0, 0, 0, [(.42, 0), (.42, .3), (.20, .5), (.13, .9), (.10, 3.3), (.24, 3.5)], 7 if far else 12, K); m.lathe(0, 4.15, 0, [(.62, -.16), (.68, -.12), (.68, .12), (.62, .16)], 10 if far else 20, K, axis=(0, 0, -1))
    for s in (-1, 1): m.turned(lambda: (disc(m, 0, 4.15, -.17, .58, .58, '#fff6e0', .7, 10 if far else 18), slab(m, (0, 4.15), (.14, 3.86), .06, .04, -.185, '#1c1a22'), slab(m, (0, 4.15), (-.06, 4.62), .045, .03, -.185, '#1c1a22')), 0, 0, 0 if s < 0 else 180)
    m.lathe(0, 4.82, 0, [(.30, 0), (.12, .16), (0, .5)], 8, '#c8a24a'); return m
@thing('ci_founder', 5, 5, 1200, foot=0)
def founder(far):
    """a bronze figure in a long coat and a broad hat on a tall base, chains on posts round him"""
    m = V(6903); S, B = '#c2b8a4', '#4a5f52'; n = 7 if far else 12; [m.box(0, .35 * i, 0, 4.4 - .8 * i, .35, 4.4 - .8 * i, S) for i in range(3)]; m.box(0, 1.05, 0, 1.7, 2.7, 1.7, tint(S, 1.05)); m.box(0, 3.75, 0, 2.0, .22, 2.0, S); y = 3.97
    m.lathe(0, y, 0, [(.52, 0), (.42, .5), (.34, 1.2), (.42, 1.7), (.36, 2.0), (.12, 2.14)], n, B); m.ball(0, y + 2.32, -.03, .20, B, n); m.lathe(0, y + 2.40, 0, [(.42, 0), (.42, .05), (.19, .07), (.17, .28), (0, .30)], n, B); m.rod((.36, y + 1.85, 0), (.62, y + 1.45, -.45), .10, .08, 6, B); m.rod((-.36, y + 1.85, 0), (-.50, y + 1.15, -.2), .10, .08, 6, B); m.box(-.50, y + .95, -.34, .30, .40, .05, tint(B, 1.4), yaw=.3)
    for i in range(8): a, b = i * .785, (i + 1) * .785; p, q = P_(3.0 * math.cos(a), .8, 3.0 * math.sin(a)), P_(3.0 * math.cos(b), .8, 3.0 * math.sin(b)); m.rod((p[0], 0, p[2]), p, .07, .05, 5, IRON); far or [m.rod(u, v, .02, .02, 3, IRON) for u, v in ((p, (p + q) / 2 - (0, .25, 0)), ((p + q) / 2 - (0, .25, 0), q))]
    return m
@thing('ci_star', 30, 30, 900, foot=0)
def star(far):
    """a great star of three stones let into the pavement"""
    m = V(6904); n = 16; m.lathe(0, 0, 0, [(9.0, .02), (8.6, .025), (8.6, .025), (0, .025)], 14 if far else 32, '#8f8778'); C = ['#c9bfa8', '#6a5548']
    for i in range(n): a = i / n * 6.283; r = 8.2 if i % 2 == 0 else 5.2; b = 6.283 / n * .5; o, t = P_(0, .04, 0), P_(r * math.cos(a), .04, r * math.sin(a)); [tri(m, o, P_(2.4 * math.cos(a + s * b), .04, 2.4 * math.sin(a + s * b)), t, C[(i % 2 + (s > 0)) % 2]) for s in (-1, 1)]
    return m


# ---- the band on Fairmount Avenue, strings of flags
@thing('bn_flags', 14, 1, 900, foot=0)
def bunting(far):
    """a string of little flags from roof to roof, x across the street"""
    m = V(6910); W = 18.4; P = [P_(-W / 2 + W * t, 7.6 - 3.6 * t * (1 - t), 0) for t in np.linspace(0, 1, 13 if far else 37)]; [m.rod(a, b, .010, .010, 3, '#2a2a2c') for a, b in zip(P, P[1:])]; C = ['#c8202c', '#f0ece0', '#2a4f9a', '#e8b21e', '#1f7a4a']
    for i, (a, b) in enumerate(zip(P, P[1:])): w = m.R.uniform(-.12, .12); m.quad(tuple(a * .92 + b * .08), tuple(a * .08 + b * .92), tuple((a + b) / 2 - (0, .52, -w)), tuple((a + b) / 2 - (0, .52, -w)), C[i % 5], both=True)
    return m
@thing('bn_stand', 9, 9, 900, foot=0, glow=[7, '#ffe6bc', .4, 3.2])
def stand(far):
    """an iron bandstand with a green onion of a roof"""
    m = V(6911); n = 8; m.lathe(0, 0, 0, [(4.4, 0), (4.4, .8), (4.2, .85), (0, .86)], n, '#b8b0a0'); [m.rod((3.9 * math.cos(a), .85, 3.9 * math.sin(a)), (3.9 * math.cos(a), 4.3, 3.9 * math.sin(a)), .07, .07, 5, '#e4ddcc') for a in np.arange(8) * .785]; m.lathe(0, 4.3, 0, [(4.8, 0), (4.7, .25), (3.2, 1.0), (2.2, 2.0), (1.0, 2.7), (.35, 3.0), (0, 4.2)], n if far else 16, '#4f7a66'); m.lathe(0, 4.28, 0, [(4.6, 0), (0, .02)], n, '#e4ddcc', .15); far or [m.rod((3.9 * math.cos(a), 1.75, 3.9 * math.sin(a)), (3.9 * math.cos(a + .785), 1.75, 3.9 * math.sin(a + .785)), .035, .035, 4, '#e4ddcc') for a in np.arange(7) * .785 + 2.0]; m.ball(0, 3.9, 0, .22, '#fff0cc', 7, 1.0); return m
@thing('bn_drum', 1, 1, 300, foot=0)
def bigdrum(far): m = V(6912); m.lathe(0, 1.12, 0, [(.42, -.20), (.42, .20)], 8 if far else 16, '#b8322a', axis=(1, 0, 0)); [m.lathe(s * .20, 1.12, 0, [(.43, 0), (.43, .03), (.36, .035), (0, .036)], 8 if far else 16, '#f0ece0', axis=(s, 0, 0)) for s in (-1, 1)]; return m
@thing('bn_snare', 1, 1, 260, foot=0)
def snare(far): m = V(6913); m.lathe(0, .86, 0, [(.19, 0), (.19, .20), (0, .205)], 7 if far else 12, '#e8e2d2', 0, .3); m.lathe(0, .85, 0, [(.20, 0), (.20, .03)], 7 if far else 12, '#b8322a'); return m
@thing('bn_horn', 1, 1, 300, foot=0)
def horn(far): m = V(6914); B = '#d8a83a'; m.rod((0, 1.50, .02), (0, 1.50, -.42), .016, .02, 6, B); m.lathe(0, 1.50, -.42, [(.02, 0), (.035, .10), (.11, .20)], 7 if far else 12, B, 0, .5, axis=(0, 0, -1)); far or [m.rod((0, 1.42, -.05), (0, 1.42, -.30), .014, .014, 5, B), m.rod((0, 1.42, -.30), (0, 1.50, -.30), .014, .014, 5, B), *[m.rod((0, 1.40, -.12 - .05 * i), (0, 1.56, -.12 - .05 * i), .014, .014, 5, B) for i in range(3)]]; return m
@thing('bn_tuba', 1, 1, 320, foot=0)
def tuba(far): m = V(6915); B = '#d8a83a'; n = 6 if far else 14; T = [(.34 * math.cos(a), 1.22 + .40 * math.sin(a), .02 + .05 * math.sin(a * .5)) for a in np.linspace(.4, 5.6, n)]; [m.rod(a, b, .045, .055, 6, B) for a, b in zip(T, T[1:])]; m.lathe(.30, 1.45, -.02, [(.06, 0), (.10, .35), (.28, .62), (.30, .64)], 8 if far else 14, B, 0, .5, axis=(.15, 1, -.35)); return m
@thing('fl_slab', 64, 18, 5000, foot=0)
def apartments(far):
    """a pale block of flats of 1959, twenty floors of balconies"""
    m = V(6920); W, D, H = 62.0, 17.0, 60.0; C = '#cfcac0'
    for z, o in ((0, 1), (D, -1)):
        m.quad(*((W / 2 * s, y, z) for s, y in ((o, 0), (-o, 0), (-o, H), (o, H))), C)
        for q in range(20):
            y = 3 + q * 2.8; m.quad(*((W / 2 * s * .985, yy, z - o * .05) for s, yy in ((o, y), (-o, y), (-o, y + 1.5), (o, y + 1.5))), '#6d7a86', 0, .3)
            if not far: [m.box(x, y - .3, z - o * .75, 4.6, 1.0, 1.4, tint(C, 1.05)) for x in np.linspace(-W * .42, W * .42, 6)]
        for x in np.linspace(-W / 2, W / 2, 7 if far else 13): m.box(x, 0, z - o * .1, .7, H, .3, tint(C, .95))
    [m.quad((s * W / 2, 0, 0), (s * W / 2, 0, D), (s * W / 2, H, D), (s * W / 2, H, 0), tint(C, .9), both=True) for s in (-1, 1)]; m.quad((W / 2, H, 0), (-W / 2, H, 0), (-W / 2, H, D), (W / 2, H, D), SNOW); m.box(0, H, D / 2, 22, 5, 10, tint(C, .85)); return m
@thing('si_hedge', 30, 30, 900, foot=0)
def hedge(far):
    """a ring of clipped hedge and a grass bank round the monument"""
    m = V(6921); n = 14 if far else 30; m.lathe(0, 0, 0, [(10.4, .02), (9.6, .5), (0, .55)], n, '#a9b0a6'); m.lathe(0, 0, 0, [(9.7, .3), (9.7, 1.15), (9.0, 1.2), (8.9, .5)], n, '#3a4f3a'); m.lathe(0, 0, 0, [(9.6, 1.18), (9.1, 1.23)], n, '#dfe6ee'); return m
@thing('si_basin', 20, 20, 1200, foot=0)
def basin(far):
    """a round fountain of three bowls, frozen as it ran"""
    m = V(6922); n = 12 if far else 28; S = '#c9bfa8'; m.lathe(0, 0, 0, [(8.4, 0), (8.4, .8), (7.6, .85), (7.5, .5), (0, .5)], n, S); m.lathe(0, .5, 0, [(7.5, .06), (0, .08)], n, '#c3d6e4', 0, .5); m.lathe(0, .5, 0, [(1.4, 0), (.8, .5), (.7, 1.6), (3.0, 2.3), (3.2, 2.6), (.7, 2.5), (.5, 3.8), (1.7, 4.3), (1.8, 4.5), (.4, 4.45), (.25, 5.6), (0, 6.2)], n, S); R = m.R
    for r, y, k in ((3.15, 3.0, 9 if far else 30), (1.75, 4.9, 5 if far else 16)):
        for i in range(k): a = i / k * 6.283; h = R.uniform(.5, 1.6); m.lathe(r * math.cos(a), y - h, r * math.sin(a), [(0, 0), (.10, h * .8), (.13, h)], 4, '#dcebf6', .02, .5)
    return m
@thing('st_paper', reach=220, foot=0)
def papers(far):
    """sheets of a newspaper blown over the road"""
    m = V(6930); U = m.R.uniform; [m.quad(*[tuple(P_(x, .012, z) + P_(math.cos(a + k * 1.571), 0, math.sin(a + k * 1.571)) * .30 + (0, U(0, .05), 0)) for k in range(4)], tint('#d9d4c4', U(.8, 1.05)), both=True) for x, z, a in ((U(-1.2, 1.2), U(-1, 1), U(0, 3)) for _ in range(3 if far else 6))]; return m

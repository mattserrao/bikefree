"""The market on 9th Street before dawn: stalls along the kerb under tin and canvas, each lit by its own bulbs; fires in steel drums; what lies about between them; bulbs on wires from house to house. A stall looks along -z (over the road), stands with its front at the kerb (z 0) and is laid by its middle. [philadelphia, 30 Dec 2026]"""
from .forms import *
from .bake import bake
WARM, FIRE, COLD = '#ffe0bc', '#ff8432', '#cfe0ff'
ORANGE, LEMON, APPLE, GAPPLE, PEAR, TOM, PEP, YPEP, EGG, ONION, POT, CAB, LETT, CARROT = '#ee7f1a', '#f2cf2e', '#b3221f', '#86a83a', '#b8b04a', '#d4301e', '#2f7a34', '#e8b21e', '#3b2040', '#c98a3e', '#9a7448', '#9fbf7a', '#5f9a3a', '#e8782a'
CANVAS = [('#3a5046', '#a8a596'), ('#6a342e', '#a39c8c'), ('#7d6c4c', '#7d6c4c'), ('#3b4856', '#8f9290'), ('#6c7376', '#6c7376'), ('#525a48', '#525a48')]
CARD, CARD2, CARD3 = '#b08a5a', '#9a7648', '#c09a6a'


def tray(m, x0, x1, zf, yf, zb, yb, kind, far, col=ORANGE, r=.052, rows=None):
    """an open crate tilted to the road, heaped with one kind of goods. zf, yf: its near lower edge; zb, yb: its far upper edge"""
    lo = getattr(m, 'lo', False); r = r * (1.3 if lo else 1.06)      # (in a shop window goods are farther off: fewer, larger)
    w = x1 - x0; L = math.hypot(zb - zf, yb - yf); u = np.array((0, yb - yf, zb - zf)) / L; n = np.array((0, u[2], -u[1])); P = lambda a, b, h=0: np.array((x0 + a, yf, zf)) + u * b + n * h; q = lambda A, c, **k: m.quad(*A, c, **k)
    q((P(w, 0, -.10), P(0, 0, -.10), P(0, 0, .05), P(w, 0, .05)), WOOD); m.quad(P(0, 0, .05), P(0, L, .05), P(0, L, -.10), P(0, 0, -.10), tint(WOOD, .8), both=True); m.quad(P(w, 0, -.10), P(w, L, -.10), P(w, L, .05), P(w, 0, .05), tint(WOOD, .8), both=True)
    bed = {'ice': '#dfe9ee', 'green': '#4f7a34', 'straw': '#c8a860'}.get(kind if kind in ('ice',) else '', None); cols = col if isinstance(col, (list, tuple)) else [col]
    if far: q((P(w, 0, .03), P(0, 0, .03), P(0, L, .06), P(w, L, .06)), '#dfe9ee' if kind == 'fish' else tint(cols[0], .9)); return
    q((P(w, 0, .0), P(0, 0, .0), P(0, L, .0), P(w, L, .0)), '#e4edf2' if kind == 'fish' else tint(cols[0], .42)); U = m.R.uniform
    if kind == 'ball':
        nx = max(2, int(w / (r * 1.95))); ny = max(2, int(L / (r * 1.80)))
        for j in range(ny):
            for i in range(nx):
                a = w * (i + .5 + .5 * (j % 2)) / (nx + .5); p = P(a, L * (j + .5) / ny, r * .35 + (.03 if (i * 7 + j * 3) % 5 == 0 else 0)); cap(m, *p, r * U(.95, 1.10), tint(cols[(i + j * 3) % len(cols)] if len(cols) > 1 and U(0, 1) < .5 else cols[0], U(.86, 1.12)), up=n)
    elif kind == 'long':      # carrots, courgettes, celery, loaves: laid side by side across the crate
        nx = max(3, int(w / (r * 1.7)))
        for j in range(rows or 2):
            for i in range(nx): a = w * (i + .5) / nx; b0, b1 = L * j / (rows or 2) + .02, L * (j + 1) / (rows or 2) - .01; p0, p1 = P(a + U(-.01, .01), b0, r * .6), P(a + U(-.01, .01), b1, r * .6); m.rod(p0, p1, r * U(.55, .75), r * U(.85, 1.05), 5, tint(cols[(i + j) % len(cols)], U(.85, 1.12))); m.ball(*p1, r * .8, tint(cols[(i + j) % len(cols)], 1.05), 5)
    elif kind == 'leaf':      # heads of cabbage and lettuce
        nx = max(2, int(w / .19)); ny = max(2, int(L / .18))
        for j in range(ny):
            for i in range(nx):
                p = P(w * (i + .5) / nx, L * (j + .5) / ny, .03); cap(m, *p, .10 * U(.9, 1.1), tint(cols[(i + j) % len(cols)], U(.85, 1.1)), up=n, n=7)
                for k in range(3): a = k * 2.1 + i; e = np.array((math.cos(a), 0, 0)) + u * math.sin(a); g = np.cross(n, e); c = p + e * .085; m.quad(c - g * .06, c + g * .06, c + g * .05 + e * .05 + n * .055, c - g * .05 + e * .05 + n * .055, tint(cols[0], U(.65, .9)), both=True)
    elif kind == 'fish':      # whole fish on crushed ice
        nx = max(2, int(w / .155))
        for i in range(nx):
            a = w * (i + .5) / nx; c = cols[i % len(cols)]; s = U(.9, 1.1); b = L * U(.44, .54); d = N8(u + np.array((U(-.12, .12), 0, 0))); o = P(a, b, .035); sd = np.cross(d, n)
            K = [(-.24, .012, .03), (-.12, .055, .042), (.02, .068, .048), (.14, .05, .04), (.22, .018, .024)]; Q = []
            for t, wd, h in K: Q += [o + d * t * s - sd * wd * s, o + d * t * s + n * h * s, o + d * t * s + sd * wd * s]
            cc = np.array([rgb(tint(c, .72)), rgb(tint(c, 1.15)), rgb(tint(c, .72))] * 5); m.add(Q, [N8(-sd + n * .6), n, N8(sd + n * .6)] * 5, cc, [v for j in range(4) for e in (0, 1) for v in (j * 3 + e, j * 3 + e + 3, j * 3 + e + 1, j * 3 + e + 1, j * 3 + e + 3, j * 3 + e + 4)] , 0, .24); t = o - d * .24 * s; m.quad(t, t - d * .09 - sd * .055 + n * .01, t - d * .06 + n * .012, t - d * .09 + sd * .055 + n * .01, tint(c, .8), both=True); m.ball(*(o + d * .17 * s + n * .035 + sd * .012), .008, '#141414', 4)
        for _ in range(16): p = P(U(.02, w - .02), U(.02, L - .02), .012); m.box(*p, .035, .025, .035, tint('#eef5f8', U(.85, 1.05)), yaw=U(0, 3))
    elif kind == 'heap':      # clams, nuts, olives, beans: small things
        for _ in range(int(w * L * (62 if lo else 128))): p = P(U(.02, w - .02), U(.02, L - .02), .012); cap(m, *p, r * U(.8, 1.15), tint(cols[m.R.integers(len(cols))], U(.75, 1.15)), up=n, n=4)
    elif kind == 'loaf':
        nx = max(2, int(w / .17)); ny = max(1, int(L / .30))
        for j in range(ny):
            for i in range(nx): a, b = P(w * (i + .5) / nx, L * j / ny + .03, .05), P(w * (i + .5) / nx, L * (j + 1) / ny - .02, .05); loaf(m, a, b, .068 * U(.92, 1.08), tint(cols[(i + j) % len(cols)], U(.88, 1.1)))
def loaf(m, a, b, r, c):
    a, b = np.array(a), np.array(b); d = b - a; L = np.linalg.norm(d); m.lathe(*a, [(.01, 0), (r * .8, L * .10), (r, L * .3), (r, L * .7), (r * .8, L * .9), (.01, L)], 6, c, axis=d); u = d / L; s = N8(np.cross(u, (0, 1, 0))); up = np.cross(s, u)
    for k in (.3, .5, .7): p = a + d * k + up * r * 1.01; m.quad(p - s * r * .5 - u * .012, p + s * r * .5 + u * .012, p + s * r * .5 + u * .045, p - s * r * .5 + u * .02, tint(c, 1.45), both=True)
def crate(m, x, y, z, w=.52, h=.27, d=.36, yaw=0, far=False, fill=None, col=WOOD):
    def f():
        if far: m.box(0, 0, 0, w, h, d, col); return
        [m.box(sx * (w / 2 - .02), 0, sz * (d / 2 - .02), .04, h, .04, tint(col, .85)) for sx in (-1, 1) for sz in (-1, 1)]; m.box(0, 0, 0, w - .02, .03, d - .02, tint(col, .7))
        for i in range(3): yy = .02 + i * (h - .02) / 3; m.box(0, yy, -d / 2, w, h / 3 - .025, .015, tint(col, .95 + .07 * (i % 2))); m.box(0, yy, d / 2, w, h / 3 - .025, .015, col); [m.box(s * w / 2, yy, 0, .015, h / 3 - .025, d, tint(col, .9)) for s in (-1, 1)]
        if fill:
            r = .05; nx, nz = int((w - .04) / (r * 1.95)), int((d - .04) / (r * 1.9))
            for i in range(nx):
                for j in range(nz): cap(m, -w / 2 + .03 + (w - .06) * (i + .5) / nx, h - .03 + .02 * m.R.random(), -d / 2 + .03 + (d - .06) * (j + .5) / nz, r, tint(fill, .88 + .24 * m.R.random()))
    m.turned(f, x, z, yaw, y)
def card(m, x, y, z, text, far, col='#b99a6c', ink='#1c1714', w=.30, h=.20):
    m.quad((x + w / 2, y, z), (x - w / 2, y, z), (x - w / 2, y + h, z + .05), (x + w / 2, y + h, z + .05), col, both=True); far or write(m, text, x, y + h * .22, z - .012, h * .6, ink, most=w * .86)
def canopy(m, W, far, cloth, yb=2.92, yf=2.56, zb=1.30, zf=-1.22, val=.22, stripes=True, sag=.10, kind='canvas'):
    """old canvas or rusted tin over the stall, out over the road; patched, torn at its edge, snow on it"""
    n = 2 if far else 10; a, b = cloth; U = m.R.uniform; Y = lambda t, x: yb + (yf - yb) * t - sag * math.sin(math.pi * t) * (.6 + .4 * math.sin(x * 3)); Z = lambda t: zb + (zf - zb) * t; T = (0, 1) if far else (0, .35, .7, 1)
    for i in range(n):
        x0, x1 = -W / 2 + W * i / n, -W / 2 + W * (i + 1) / n; c = a if i % 2 == 0 or not stripes else b
        for t0, t1 in zip(T, T[1:]):
            A, B, C_, D = (x1, Y(t1, x1), Z(t1)), (x0, Y(t1, x0), Z(t1)), (x0, Y(t0, x0), Z(t0)), (x1, Y(t0, x1), Z(t0)); r = U(0, 1); e = '#7a4a34' if kind == 'tin' and r < .4 else tint(['#6f6a58', '#4c5458'][i % 2], 1) if not far and r < .13 else tint(c, U(.80, 1.08)); m.quad(A, B, C_, D, tint(SNOW, U(.78, .95)) if t0 < .7 else e); m.quad(B, A, D, C_, e)
        if not far and U(0, 1) > .22: v = val * U(.35, 1.15); w = val * U(.35, 1.15); m.quad((x1, Y(1, x1) - v, zf - .01), (x0, Y(1, x0) - w, zf - .01), (x0, Y(1, x0), zf), (x1, Y(1, x1), zf), tint(c, .85), both=True)
    far and m.quad((W / 2, yf - val * .7, zf), (-W / 2, yf - val * .7, zf), (-W / 2, yf, zf), (W / 2, yf, zf), a, both=True)
    [m.rod((s * (W / 2 - .06) + U(-.04, .04), 0, 1.22), (s * (W / 2 - .06), yb, 1.22), .026, .026, 4, '#4e463c') for s in (-1, 1)]; [m.rod((s * (W / 2 - .06) + U(-.05, .05), 0, .06), (s * (W / 2 - .06), yf + .14, .06), .026, .026, 4, '#4e463c') for s in (-1, 1)]
def carton(m, x, y, z, w=.46, h=.32, d=.36, yaw=0, far=False, open_=True, col=None, crush=0):
    """a cardboard box, its flaps up, its corners soft"""
    c = col or (CARD, CARD2, CARD3)[m.R.integers(3)]; U = m.R.uniform
    def f():
        if far: m.box(0, 0, 0, w, h, d, c); return
        q = lambda sx, sy, sz: np.array((sx * w / 2 + U(-1, 1) * .02, sy * h * (1 - crush * U(.1, .8)) if sy else 0, sz * d / 2 + U(-1, 1) * .02)); lo = [q(a, 0, b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hi = [q(a, 1, b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            j = (i + 1) % 4; m.quad(lo[j], lo[i], hi[i], hi[j], tint(c, U(.88, 1.05)), both=open_); o = np.array(((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0))[i], float)
            if open_: e = o * U(.08, .17) + (0, U(-.10, .10), 0); m.quad(hi[j], hi[i], hi[i] + e, hi[j] + e, tint(c, U(.95, 1.15)), both=True)
        if open_: m.quad(lo[0] + (0, h * .3, 0), lo[1] + (0, h * .3, 0), lo[2] + (0, h * .3, 0), lo[3] + (0, h * .3, 0), tint(c, .35), both=True)
        else: m.quad(hi[1], hi[0], hi[3], hi[2], tint(c, 1.05)); p = (hi[0] + hi[1]) / 2; r = (hi[2] + hi[3]) / 2; m.quad(p + (.03, .004, 0), p + (-.03, .004, 0), r + (-.03, .004, 0), r + (.03, .004, 0), tint(CARD3, 1.2))
        m.F(-w * .28, w * .22, h * .30, h * .55, -d / 2 - .026, tint(['#5a2a22', '#2a4a3a', '#2a3a5a'][m.R.integers(3)], .9))
    m.turned(f, x, z, yaw, y)
def bench(m, W, far, skirt='#4a5a48'):
    """the stand itself: tilted shelves on trestles, odd planks and bits of cardboard nailed along its front, boxes pushed under it"""
    U = m.R.uniform; m.box(0, .46, .55, W - .1, .05, 1.0, WOOD2)
    if far: m.F(-W / 2 + .05, W / 2 - .05, .10, .50, .03, '#5a4a38')
    else:
        x = -W / 2 + .05
        while x < W / 2 - .08:
            w = min(U(.16, .55), W / 2 - .05 - x); k = U(0, 1)
            if k > .16: m.quad((x + w - .012, .05 + U(0, .08), .03), (x, .05 + U(0, .08), .03), (x, .49, .035), (x + w - .012, .49, .035), tint(CARD if k > .74 else skirt if k > .52 else '#6a5038', U(.62, 1.0)))
            x += w
        for i in range(3): carton(m, -W * .32 + W * .32 * i, 0, .36, U(.35, .5), U(.22, .34), .34, U(-8, 8), False, open_=False)
    [m.quad((s * (W / 2 - .05), .08, .03), (s * (W / 2 - .05), .08, 1.1), (s * (W / 2 - .05), .95, 1.1), (s * (W / 2 - .05), .50, .03), '#4a3c2e', both=True) for s in (-1, 1)]; m.quad((-W / 2 + .05, .08, 1.12), (W / 2 - .05, .08, 1.12), (W / 2 - .05, 1.0, 1.12), (-W / 2 + .05, 1.0, 1.12), '#3f342a', both=True)
LAMPS = lambda W, y=2.12, z=.05: [(x, y, z) for x in (-W * .30, W * .30)]


STALLS = {}
def stall(name, W=2.5, cloth=0, seed=0, stripes=True, hang=None, board=None, signcol='#b9ad92', ink='#a8231c', kind='canvas', skirt='#4a5a48', light=WARM):
    def deco(fill):
        @thing(f'mk_{name}', W, 1.5, 560, foot=1, glow=[4.2, '#e9e6e4', .13, 2.0])
        def f(far):
            m = V(1000 + seed); canopy(m, W + .25, far, CANVAS[cloth], stripes=stripes, kind=kind); bench(m, W, far, skirt); fill(m, W, far)
            B = LAMPS(W)[seed % 2:] if seed % 3 == 0 else LAMPS(W)
            for x, y, z in B: bulb(m, x, y, z, far, shade=seed % 2 == 0)
            if board: m.box(0, 2.16, -.04, W * .72, .34, .04, signcol); far or write(m, board, 0, 2.21, -.075, .24, ink, most=W * .62)
            return bake(m, [(x, y - .02, z, 1.0, .20, light) for x, y, z in B], size=1.4 if far else .62, reach=3.0, k=.90)
        STALLS[f'mk_{name}'] = W; return fill
    return deco
def rack(m, W, far, lower, upper, r=.052):
    """crates side by side in two tiers"""
    for (zf, yf, zb, yb), row in (((.06, .54, .56, .74), lower), ((.60, .86, 1.08, 1.12), upper)):
        n = len(row); w = (W - .16) / n
        for i, q in enumerate(row): k, c, *o = q; tray(m, -W / 2 + .08 + w * i + .012, -W / 2 + .08 + w * (i + 1) - .012, zf, yf, zb, yb, k, far, c, *(o or [r]))


# ---- the first stretch: fruit and vegetables
@stall('citrus', 2.7, 0, 1, board='ORANGES')
def _(m, W, far): rack(m, W, far, [('ball', ORANGE), ('ball', ORANGE), ('ball', LEMON), ('ball', '#e8c23a')], [('ball', ORANGE), ('ball', '#f0a03a', .066), ('ball', LEMON), ('ball', '#7fae3a')]); card(m, -.62, .56, -.02, '6 / 49¢', far); card(m, .75, .56, -.02, '39¢', far)
@stall('apples', 2.6, 1, 2, board='APPLES & PEARS')
def _(m, W, far): rack(m, W, far, [('ball', APPLE), ('ball', GAPPLE), ('ball', [APPLE, '#c8602a'])], [('ball', PEAR), ('ball', '#c23a24'), ('ball', GAPPLE), ('heap', '#4a1f3a', .026)]); card(m, 0, .56, -.02, '3 LB 89¢', far, w=.36)
@stall('peppers', 2.6, 4, 3, stripes=False, kind='tin', board='PEPPERS')
def _(m, W, far): rack(m, W, far, [('ball', PEP), ('ball', [TOM, '#b8221a']), ('ball', TOM), ('ball', YPEP)], [('ball', EGG, .066), ('long', '#3f7a34', .035), ('ball', TOM), ('ball', PEP)]); card(m, .3, .56, -.02, '29¢ LB', far); strings(m, W, far, '#b0241c', 5)
@stall('greens', 2.8, 0, 4, stripes=False, board='GREENS', ink='#2a5a34')
def _(m, W, far): rack(m, W, far, [('leaf', [CAB, '#b8cf96']), ('leaf', LETT), ('long', CARROT, .034)], [('leaf', '#46753a'), ('long', '#b9cf8a', .04), ('leaf', [LETT, '#7a3a5a']), ('leaf', '#3f6a3a')]); card(m, -.9, .56, -.02, '2 / 35¢', far)
@stall('roots', 2.5, 5, 5, stripes=False)
def _(m, W, far): rack(m, W, far, [('ball', POT), ('ball', ONION), ('ball', '#8a3a3a')], [('ball', '#e6e0d2', .036), ('ball', POT), ('ball', '#d9b27a')]); strings(m, W, far, '#e8dfca', 4, .045); card(m, 0, .56, -.02, '10 LB 99¢', far, w=.40)
# ---- the second: fish and meat
@stall('fish', 2.8, 3, 6, board='FRESH FISH', ink='#1f4a7a', skirt='#c9d3d6', light='#e8f0ff')
def _(m, W, far): rack(m, W, far, [('fish', ['#8fa3ae', '#a9b8c0']), ('fish', ['#c97a6a', '#8fa3ae']), ('fish', ['#7f929c'])], [('fish', ['#9fb0b8']), ('heap', ['#8a8578', '#6f6a5e'], .030), ('fish', ['#b0675a', '#c98a78'])]); card(m, -.8, .56, -.02, '79¢ LB', far, ink='#1f4a7a'); card(m, .8, .56, -.02, '1.19', far, ink='#1f4a7a')
@stall('shell', 2.4, 3, 7, stripes=False, board='CLAMS', ink='#1f4a7a', skirt='#b9c5c9', light='#e8f0ff')
def _(m, W, far): rack(m, W, far, [('heap', ['#9a9484', '#7a7466'], .032), ('heap', ['#2f3038', '#3f4048'], .028), ('heap', ['#c85a3a', '#b04a30'], .040)], [('fish', ['#8fa3ae']), ('heap', ['#d8c8a8', '#bfae8c'], .034)]); card(m, 0, .56, -.02, '1.25 DOZ', far, ink='#1f4a7a', w=.36)
@stall('butcher', 2.6, 1, 8, stripes=False, board='MEATS', skirt='#e4ded2', light='#e8f0ff')
def _(m, W, far):
    rack(m, W, far, [('long', ['#9a3a34', '#a8483e'], .045), ('ball', ['#e8dcc6'], .044), ('long', ['#b05a4a'], .036)], [('long', ['#7a2a26'], .05), ('ball', ['#f0e6d2', '#d8b48c'], .042)])
    for i in range(3 if far else 9):      # what hangs on the rail: sausage in rings, salami, hams
        x = -W * .42 + W * .84 * i / (2 if far else 8); k = i % 3; c = ['#8a3228', '#a5584a', '#b8845e'][k]; m.rod((x, 2.40, .62), (x, 2.28, .62), .006, .006, 3, '#c8b890'); m.lathe(x, 2.28 - [.52, .40, .46][k], .62, [[(.01, 0), (.045, .05), (.05, .26), (.045, .48), (.01, .52)], [(.01, 0), (.04, .04), (.04, .36), (.01, .40)], [(.01, 0), (.11, .10), (.12, .22), (.05, .38), (.02, .46)]][k], 5 if far else 7, c, 0, .12)
    m.rod((-W / 2, 2.41, .62), (W / 2, 2.41, .62), .012, .012, 3, '#6a6a68'); card(m, .4, .56, -.02, '1.39 LB', far)
# ---- the third: bread and cheese
@stall('bread', 2.7, 2, 9, stripes=False, board='BREAD', skirt='#7a5a3a', ink='#5a2f16')
def _(m, W, far): rack(m, W, far, [('loaf', ['#c4853e', '#b0702e']), ('loaf', ['#b8762f']), ('ball', ['#c98a42', '#d89a52'], .058)], [('loaf', ['#a8662a', '#c4853e']), ('ball', ['#c07a34'], .085), ('loaf', ['#c88a44'])]); card(m, -.5, .56, -.02, 'WARM 45¢', far, w=.38)
@stall('cheese', 2.6, 0, 10, board='CHEESE', skirt='#e2d6b8', ink='#7a4a16')
def _(m, W, far):
    n = 6 if far else 14
    for i, (x, y, z, r, h, c) in enumerate(((-.95, .60, .42, .20, .12, '#e2b23c'), (-.50, .60, .40, .17, .16, '#d99a2e'), (-.05, .60, .42, .19, .11, '#ecd9a0'), (.42, .60, .40, .16, .14, '#c84a2a'), (.90, .60, .42, .20, .12, '#e6c25a'), (-.72, .98, .88, .24, .14, '#d8a53a'), (-.12, .98, .88, .21, .17, '#e9d69a'), (.50, .98, .88, .25, .13, '#cf8f2c'), (-.93, .72, .43, .16, .10, '#efd890'), (.88, .72, .43, .15, .10, '#d08f34'), (.50, 1.11, .88, .18, .11, '#ecd48a'))): m.lathe(x, y, z, [(r * .97, 0), (r, .015), (r, h - .015), (r * .97, h), (0, h + .002)], n, c, 0, .12)
    m.box(0, .53, .46, W - .12, .06, .72, '#d9cba8'); m.box(0, .90, .90, W - .12, .07, .44, '#d9cba8')
    for i in range(3 if far else 8): x = -W * .42 + W * .84 * i / (2 if far else 7); m.lathe(x, 1.72 - .12 * (i % 2), .60, [(.01, 0), (.07, .06), (.085, .24), (.05, .44), (.03, .50), (.045, .54), (.01, .58)], 5 if far else 8, tint('#e6c67a', .9 + .1 * (i % 3))); m.rod((x, 2.28 - .12 * (i % 2), .60), (x, 2.42, .60), .006, .006, 3, '#c8b890')
    m.rod((-W / 2, 2.42, .60), (W / 2, 2.42, .60), .012, .012, 3, '#6a6a68'); card(m, .15, .62, -.02, '1.89 LB', far, ink='#7a4a16')
@stall('olives', 2.4, 5, 11, stripes=False, board='OLIVES', skirt='#5a4a34', ink='#3f5a2a')
def _(m, W, far): rack(m, W, far, [('heap', ['#5a6a2e', '#6f7f3a'], .022), ('heap', ['#2f2330', '#3f2f3a'], .022), ('heap', ['#8a5a2e', '#a87440'], .024)], [('heap', ['#c8a060'], .030), ('ball', ['#b8342a'], .036), ('heap', ['#e6d8b0'], .024)]); card(m, .5, .56, -.02, '59¢ LB', far, ink='#3f5a2a'); [m.box(-W * .35 + .24 * i, 1.14, .98, .19, .30, .14, ['#c8a030', '#a8302a', '#2f6a4a'][i % 3], 0, 0, .2) for i in range(6)]
@stall('nuts', 2.2, 2, 12, board='CHESTNUTS', skirt='#6a3a2a', ink='#5a2f16')
def _(m, W, far): rack(m, W, far, [('heap', ['#5a2f1a', '#6f3a20'], .026), ('heap', ['#c89a5a', '#b88848'], .026)], [('heap', ['#a8743a'], .024), ('heap', ['#d8c090'], .020), ('heap', ['#7a4a2a'], .026)]); card(m, 0, .56, -.02, 'HOT 50¢', far, w=.36)
def strings(m, W, far, c, n, r=.032):      # braids of garlic and peppers under the canvas
    for i in range(2 if far else n):
        x = -W * .40 + W * .80 * i / max(1, (2 if far else n) - 1)
        if far: m.box(x, 1.70, .62, .08, .60, .08, c); continue
        for j in range(11): a = j * 2.4; cap(m, x + .035 * math.cos(a), 2.30 - .055 * j, .62 + .035 * math.sin(a), r, tint(c, .85 + .3 * m.R.random()), up=(math.cos(a), .3, math.sin(a)), n=5)


# ---- between the stalls
@thing('mk_drum', reach=520, foot=1, glow=[6.2, FIRE, .95, 1.4])
def drum(far):
    """a fire in a steel drum, holes knocked in its side, planks standing in it"""
    m = V(1040); n = 8 if far else 16; m.lathe(0, 0, 0, [(.29, 0), (.29, .28), (.305, .30), (.29, .32), (.29, .58), (.305, .60), (.29, .62), (.29, .88)], n, '#5a4034'); m.lathe(0, .78, 0, [(.27, 0), (0, .02)], n, '#ff7a22', .95); far or m.lathe(0, .60, 0, [(.27, .28), (.27, .18)], n, '#ff9a3a', .8)
    for i in range(4 if far else 10): a = i * .628 + .2; y = .18 + .22 * (i % 2); p = np.array((math.sin(a), 0, math.cos(a))); s = np.array((p[2], 0, -p[0])) * .032; c = p * .297 + (0, y, 0); m.quad(c + s, c - s, c - s + (0, .07, 0), c + s + (0, .07, 0), '#ff8a30', 1.0, both=True)
    if not far: [m.rod((.10 * math.cos(a), .55, .10 * math.sin(a)), (.24 * math.cos(a), 1.12 + .1 * (i % 2), .24 * math.sin(a)), .022, .018, 4, '#3a2418') for i, a in enumerate((.4, 2.2, 3.9, 5.3))]
    return bake(m, [(0, 1.15, 0, .55, .25, FIRE)], size=.5, reach=2, k=1)
@thing('mk_crates', reach=420, foot=1)
def crates(far): m = V(1041); crate(m, 0, 0, .3, far=far, fill=ORANGE, yaw=4); crate(m, .02, .28, .3, far=far, fill=ORANGE, yaw=-5); crate(m, .60, 0, .34, far=far, yaw=9, fill=GAPPLE); crate(m, -.58, 0, .32, .5, .5, .4, far=far, yaw=-12); return bake(m, [(.2, 2.0, -.9, .75, .4, WARM), (-1.6, 1.2, -.3, .45, .4, FIRE)], size=.4, reach=4, k=1)
@thing('mk_sacks', reach=420, foot=1)
def sacks(far):
    m = V(1042)
    for x, z, k, c in ((-.42, .25, 1, '#a88a5c'), (.08, .30, 1.1, '#b89a6a'), (.52, .22, .92, '#9a7c50')): m.lathe(x, 0, z, [(.20 * k, 0), (.26 * k, .12), (.27 * k, .40 * k), (.22 * k, .60 * k), (.25 * k, .66 * k), (.20 * k, .64 * k)], 6 if far else 11, c); far or [cap(m, x + .13 * k * math.cos(a), .60 * k, z + .13 * k * math.sin(a), .055, tint(POT, .8 + .3 * m.R.random())) for a in np.arange(7) * .9]
    return bake(m, [(0, 2.0, -.8, .75, .4, WARM)], size=.4, reach=4, k=1)
@thing('mk_truckle', reach=420, foot=1)
def handtruck(far): m = V(1043); [m.rod((s * .18, .06, .42), (s * .20, 1.25, .72), .018, .018, 4, '#8a2c24') for s in (-1, 1)]; [m.lathe(s * .26, .13, .50, [(.13, -.03), (.13, .03), (0, .031)], 6 if far else 11, '#1c1c1c', axis=(1, 0, 0)) for s in (-1, 1)]; [crate(m, 0, .06 + .29 * i, .20, .56, .28, .38, 3 * (i - 1), far, fill=(TOM if i == 2 else None)) for i in range(3)]; return bake(m, [(.4, 2.0, -.8, .75, .4, WARM)], size=.4, reach=4, k=1)
@thing('mk_bins', reach=420, foot=1)
def bins(far): m = V(1044); [(m.lathe(x, 0, z, [(.22, 0), (.27, .62), (.28, .64)], 7 if far else 13, '#8a9092', 0, .3), m.lathe(x, .64, z, [(.29, 0), (.20, .08), (.04, .12), (0, .15)], 7 if far else 13, '#7a8082', 0, .3), m.box(x, .70, z, .34, .05, .34, SNOW)) for x, z in ((-.3, .3), (.32, .36))]; return bake(m, [(0, 2.0, -.8, .75, .4, WARM)], size=.5, reach=4, k=1)
def bank(m, far, L=5.4, high=.10):
    """old snow in the gutter: a low soft bank that runs out at both ends"""
    n = 9 if far else 22; k = 3 if far else 7; U = m.R.uniform; X = np.linspace(-L / 2, L / 2, n); e = np.sin(np.linspace(0, math.pi, n)) ** .6; H = high * e * (.75 + .25 * np.sin(X * 2.1 + m.seed) + .3 * U(-1, 1, n)); D = .21 * (.25 + .75 * e) * (1 + .18 * np.sin(X * 3.3 + 1)); T = np.linspace(-1, 1, k)
    P = np.array([[(x, h * (1 - t * t) - .004, d * t) for t in T] for x, h, d in zip(X, H, D)]); gx, gz = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(gz, gx); N /= np.linalg.norm(N, axis=-1)[..., None] + 1e-9; N *= np.sign(N[..., 1:2] + 1e-9); C = np.array([rgb(tint(['#a3adbd', '#8d929c', '#77766f'][int(U(0, 2.99))], (.5 + .4 * (1 - abs(t))) * U(.8, 1.08))) for _ in X for t in T]); I = [v for i in range(n - 1) for j in range(k - 1) for v in (i * k + j, i * k + j + 1, (i + 1) * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)]
    q = P.reshape(-1, 3); m.add(q, N.reshape(-1, 3), C, I if np.cross(q[I[1]] - q[I[0]], q[I[2]] - q[I[0]])[1] > 0 else [I[i + j] for i in range(0, len(I), 3) for j in (0, 2, 1)])
@thing('mk_bank', reach=300, foot=0)
def mbank(far): m = V(1050); bank(m, far, high=.055); m.K = [(22, 0, *k[2:]) for k in m.K]; return m
@thing('st_drift', reach=300, foot=0)
def drift(far): m = V(1051); bank(m, far, 6.0, .13); return m
# ---- what nobody has swept up
L2 = [(-1.3, 2.1, -.5, 1.7, .5, '#f4ecdf'), (1.4, 2.1, -.5, 1.5, .5, '#f4ecdf'), (2.6, 1.2, -.3, .9, .4, FIRE)]
def flat(m, x, z, w, d, yaw, col, y=.014):
    """something flat on the wet stones, a corner of it lifted"""
    a = math.radians(yaw); u, v = np.array((math.cos(a), 0, math.sin(a))) * w / 2, np.array((-math.sin(a), 0, math.cos(a))) * d / 2; o = np.array((x, y, z)); e = np.array((0, m.R.uniform(0, .05), 0)); m.quad(o + u - v, o - u - v, o - u + v + e, o + u + v, col, both=True)
def scraps(m, W, D, n, far, y=.012):
    U = m.R.uniform
    for i in range(n // 4 if far else n): k = i % 6; x, z = U(-W / 2, W / 2), U(-D / 2, D / 2); flat(m, x, z, *[(.30, .22), (.14, .09), (.10, .08), (.36, .26), (.16, .05), (.09, .09)][k], U(0, 180), tint(['#6a675f', '#3f4d30', '#7d6a50', '#6b543a', '#7d6242', '#5d5a56'][k], U(.6, 1.05)), y + .002 * (i % 4))
@thing('mk_box1', reach=380, foot=1)
def box1(far):      # empty cartons thrown on a heap
    m = V(1061); U = m.R.uniform; [carton(m, x, y, z, w, h, d, a, far, o, None, c) for x, y, z, w, h, d, a, o, c in ((-.55, 0, .12, .52, .36, .40, 12, 1, 0), (.02, 0, .20, .46, .30, .38, -20, 1, .3), (.58, 0, .08, .56, .40, .42, 34, 0, .1), (-.24, .34, .16, .44, .30, .36, -28, 1, .2), (.34, .30, .16, .50, .28, .34, 8, 1, .5), (.05, .62, .2, .42, .26, .32, 41, 1, .3))]; scraps(m, 2.3, .8, 12, far); return bake(m, L2, size=.6, reach=4)
@thing('mk_box2', reach=380, foot=1)
def box2(far):      # flattened cardboard, tied and leaning; two boxes gone soft in the wet
    m = V(1062); U = m.R.uniform
    for i in range(3 if far else 9): z = .16 + .035 * i; w, h = U(.55, .8), U(.6, .95); x = U(-.08, .08); m.quad((x + w / 2, 0, z - .10), (x - w / 2, 0, z - .10), (x - w / 2 + U(-.05, .05), h, z + .10), (x + w / 2, h * U(.85, 1), z + .10), tint((CARD, CARD2, CARD3)[i % 3], U(.75, 1.05)), both=True)
    carton(m, .72, 0, .12, .5, .3, .4, 17, far, True, CARD2, .75); carton(m, -.74, 0, .16, .46, .34, .36, -14, far, True, CARD, .4); flat(m, .1, -.42, .9, .6, 12, tint(CARD2, .7)); scraps(m, 2.4, 1.0, 14, far); return bake(m, L2, size=.6, reach=4)
@thing('mk_box3', reach=420, foot=1)
def box3(far):      # a whole night's rubbish at a corner: cartons, sacks, broken crates, higher than a child
    m = V(1063); U = m.R.uniform
    for i in range(9 if far else 20): r = i / 20; x = U(-1.3, 1.3) * (1 - .45 * r); carton(m, x, .88 * r * (1 - abs(x) / 2.2), U(.0, .75), U(.38, .6), U(.25, .42), U(.3, .45), U(-60, 60), far, U(0, 1) < .7, None, U(0, .6))
    for x, z in ((-1.0, -.05), (.9, -.12)): m.lathe(x, 0, z, [(.24, 0), (.30, .14), (.26, .36), (.10, .50), (.13, .56)], 6 if far else 10, '#54524c')
    splinters(m, .1, -.2, 5, far); scraps(m, 3.2, 1.4, 22, far); return bake(m, L2, size=.7, reach=4)
def splinters(m, x, z, n, far):
    for i in range(2 if far else n): a = m.R.uniform(0, 6.28); L = m.R.uniform(.22, .30); u = np.array((math.cos(a), m.R.uniform(.05, .7), math.sin(a))) * L; o = np.array((x + m.R.uniform(-.5, .5), .05, z + m.R.uniform(-.2, .2))); s = np.array((-math.sin(a), 0, math.cos(a))) * .035; m.quad(o - s, o + s, o + s + u, o - s + u, tint(WOOD, m.R.uniform(.7, 1.05)), both=True)
@thing('mk_crush', reach=360, foot=1)
def crush(far): m = V(1064); crate(m, -.3, 0, .15, .52, .26, .36, 22, far, col='#6f543a'); m.turned(lambda: crate(m, 0, 0, 0, .52, .24, .36, 0, far, col='#7f6244'), .42, .10, -35, .02); splinters(m, .1, -.15, 12, far); m.box(-.95, 0, .35, .10, 1.05, .8, '#5f4a34', .15); scraps(m, 2.0, .8, 12, far); return bake(m, L2, size=.6, reach=4)
def slush(m, x, z, r, far):
    """trodden grey snow, thin, with a ragged rim"""
    n = 7 if far else 15; a = np.arange(n) / n * 6.283; k = r * (.62 + .38 * m.R.random(n)); P = [(x, .030, z)] + [(x + math.cos(b) * q * 1.6, .010, z + math.sin(b) * q) for b, q in zip(a, k)]; C = np.array([rgb('#8f97a4')] + [rgb(tint('#6d717a', m.R.uniform(.8, 1.1)))] * n); m.add(P, [(0, 1, 0)] * (n + 1), C, [j for i in range(n) for j in (0, 1 + (i + 1) % n, 1 + i)])
def crumple(m, x, z, r):
    """a carton trodden flat and soaked: bent planes, no straight edge"""
    U = m.R.uniform; a = U(0, 6.28); u, v = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a))); o = np.array((x, .016, z)); G = [[o + u * r * 2.4 * (i - 1) * U(.85, 1.1) + v * r * 1.7 * (j - .5) * U(.8, 1.15) + np.array((0, U(0, .055), 0)) for j in range(2)] for i in range(3)]
    [m.quad(tuple(G[i][0]), tuple(G[i + 1][0]), tuple(G[i + 1][1]), tuple(G[i][1]), tint(CARD2, U(.5, .82)), both=True) for i in range(2)]
for i in range(3):
    @thing(f'mk_litter{i}', reach=260, foot=0)
    def litter(far, i=i):      # trodden into the stones: paper, leaves, peel, a flattened box
        m = V(1066 + i); scraps(m, 3.6, 1.1, (26, 34, 20)[i], far); flat(m, (-.6, .8, .2)[i], .1, .78, .55, (20, -35, 70)[i], tint(CARD2, .72), .010); i and flat(m, -1.1 * (-1) ** i, -.2, .55, .5, 40, tint(CARD, .62), .011); [slush(m, m.R.uniform(-1.7, 1.7), m.R.uniform(-.5, .5), m.R.uniform(.22, .5), far) for _ in range(3)]; far or [crumple(m, m.R.uniform(-1.6, 1.6), m.R.uniform(-.45, .45), m.R.uniform(.10, .17)) for _ in range(3)]; return bake(m, [(x, 2.4, .2, 1.5, .6, '#eef0f4') for x in (-1.2, 1.2)], size=9, reach=5, ao=False, grit=.25)
@thing('mk_scale', reach=300, foot=1)
def scale(far): m = V(1045); m.rod((0, 0, .3), (0, 2.0, .3), .03, .03, 4, '#4a4a48'); m.box(0, 1.98, .12, .05, .05, .5, '#4a4a48'); m.lathe(0, 1.48, -.02, [(.17, -.03), (.17, .03), (0, .035)], 8 if far else 16, '#e8e2d2', axis=(0, 0, -1)); far or [m.rod((0, 1.48, -.06), (.08, 1.58, -.06), .008, .004, 3, '#a8231c')]; [m.rod((s * .16, 1.06, -.02), (0, 1.30, -.02), .005, .005, 3, '#8a8a88') for s in (-1, 1)]; m.lathe(0, 1.0, -.02, [(.06, 0), (.18, .04), (.21, .08)], 7 if far else 14, '#b8bcbc', 0, .5); return bake(m, [(.3, 2.0, -.6, .75, .4, WARM)], size=.5, reach=4, k=1)
@thing('mk_tarp', reach=620, glow=[5.0, WARM, .25, 3.6])
def tarp(far):
    """a great canvas slung right across the street on ropes, bulbs under it: one rides through beneath"""
    m = V(1047); W, L = 8.9, 5.2; n, k = (4, 2) if far else (16, 6); Y = lambda a, b: 4.75 - 1.0 * (1 - (2 * a - 1) ** 2) * .55 - .18 * math.sin(math.pi * b) - .10 * math.sin(7 * a + 3 * b)
    for i in range(n):
        for j in range(k): a, b, c, d = i / n, (i + 1) / n, j / k, (j + 1) / k; P = lambda u, v: (-W / 2 + W * u, Y(u, v), -L / 2 + L * v); C = '#6f6c60' if (i // (1 if far else 4)) % 2 else '#5b5a54'; m.quad(P(b, c), P(a, c), P(a, d), P(b, d), SNOW); m.quad(P(a, c), P(b, c), P(b, d), P(a, d), C)
    [m.rod((s * W / 2, Y((s + 1) / 2, (q + 1) / 2), q * L / 2), (s * 4.88, 5.4, q * L / 2 * 1.1), .012, .012, 3, '#c8b890') for s in (-1, 1) for q in (-1, 1)]; B = [(x, 3.35 + .06 * abs(x), z) for x in (-2.9, 0, 2.9) for z in (-1.1, 1.1)]; [bulb(m, *b, far, wire=.55) for b in B]
    return bake(m, [(x, y, z, .95, .3, WARM) for x, y, z in B], size=2 if far else 1.0, reach=5, k=.9)
@thing('mk_wire', reach=700, glow=[6.0, '#c9d8ff', .10, 4.6])
def wire(far):
    """bare bulbs on a wire from house to house"""
    m = V(1046); W = 9.75; P = [(-W / 2 + W * t, 5.35 - 2.6 * t * (1 - t), .05 * math.sin(9 * t)) for t in np.linspace(0, 1, 12)]; [m.rod(a, b, .012, .012, 3, '#17181a') for a, b in zip(P, P[1:])]; [bulb(m, p[0], p[1] - .13, p[2], far, shade=False, r=.07, wire=0) for p in P[1:-1]]; return m
# ---- setting up, and the big fire [31 Dec 2026]
@thing('mk_frame', 2.6, 1.5, 420, foot=1)
def bare(far):
    """a stall not yet up: its poles, the canvas rolled on the rail under snow, boards against it, crates waiting"""
    m = V(1090); U = m.R.uniform; W = 2.6; c = '#4e463c'; [m.rod((s * (W / 2 - .06) + U(-.04, .04), 0, z), (s * (W / 2 - .06), y, z), .028, .028, 4, c) for s in (-1, 1) for z, y in ((.06, 2.66), (1.22, 2.92))]; [m.rod((-W / 2, y, z), (W / 2, y, z), .026, .026, 4, c) for z, y in ((.06, 2.66), (1.22, 2.92))]
    m.rod((-W / 2 + .1, 2.96, 1.22), (W / 2 - .1, 2.90, 1.22), .13, .11, 5 if far else 8, '#5c6258'); m.box(0, 3.06, 1.22, W - .4, .05, .16, SNOW); far or [m.rod((x, 3.06, 1.10), (x, 2.74, 1.30), .012, .012, 3, '#b8a880') for x in (-.8, .1, .9)]
    [m.box(-.72 + .10 * i, .02, .72 + .07 * i, .24, 1.9 - .12 * i, .035, tint(WOOD2, .8 + .1 * i), 0, 0) for i in range(2 if far else 4)]; crate(m, .35, 0, .5, far=far, yaw=6, fill=None if far else GAPPLE); crate(m, .40, .28, .5, far=far, yaw=-8); crate(m, .92, 0, .44, far=far, yaw=14, col='#7f6244'); carton(m, -.2, 0, .3, .44, .30, .34, -20, far)
    return bake(m, [(1.6, 2.1, -.4, .5, .4, WARM)], size=.6, reach=4, k=.9)
@thing('mk_table', 2.5, 1.5, 460, foot=1, glow=[3.6, '#e9e2d6', .10, 1.6])
def table(far):
    """boards on trestles, the first crates on them, one lamp on a stick"""
    m = V(1091); W = 2.5; [m.rod((s * .85 + e * .24, 0, z), (s * .85, .78, z), .024, .024, 4, WOOD2) for s in (-1, 1) for e in (-1, 1) for z in (.2, .9)]; [m.box(0, .78, .14 + .22 * i, W, .035, .20, tint(WOOD, .85 + .06 * (i % 3))) for i in range(4)]
    crate(m, -.80, .82, .5, far=far, yaw=3, fill=ORANGE); crate(m, -.20, .82, .5, far=far, yaw=-4, fill='#d4301e'); carton(m, .46, .82, .5, .5, .3, .36, 12, far); crate(m, .5, 0, .5, far=far, yaw=-6, fill=CAB); crate(m, -.5, 0, .55, far=far, yaw=9)
    m.rod((1.12, .80, .9), (1.12, 2.15, .9), .018, .018, 4, '#4e463c'); m.rod((1.12, 2.12, .9), (.80, 2.12, .62), .014, .014, 3, '#4e463c'); bulb(m, .80, 1.98, .62, far, wire=0); return bake(m, [(.80, 1.94, .60, 1.0, .20, WARM)], size=1.2 if far else .6, reach=3, k=.9)
for i, (a, b, c, d) in enumerate((('ICE & COAL', 'DAILY', '#23405a', '#e6dcc2'), ('FRESH ROLLS', 'BAKED ALL NIGHT', '#6a2620', '#f0dca4'))):
    @thing(f'mk_wall{i}', reach=520, foot=0, glow=[6.5, '#ffe2b8', .42, 3.2])
    def wall_(far, i=i, a=a, b=b, c=c, d=d):
        """a sign painted on a gable long ago, flaking, three shaded bulbs over it"""
        m = V(1096 + i); U = m.R.uniform; W, H = 7.6, 3.3; y = 1.0; k = 4 if far else 26; n = 2 if far else 11
        for p in range(k):
            for q in range(n): far or U(0, 1) > .07 and m.F(-W / 2 + W * p / k, -W / 2 + W * (p + 1) / k, y + H * q / n, y + H * (q + 1) / n, -.03, tint(c, U(.86, 1.10))); far and m.F(-W / 2 + W * p / k, -W / 2 + W * (p + 1) / k, y + H * q / n, y + H * (q + 1) / n, -.03, c)
        for e in (.10, H - .22): m.F(-W / 2 + .15, W / 2 - .15, y + e, y + e + .10, -.036, d)
        write(m, a, 0, y + 1.42, -.05, 1.15, d, most=W * .86); far or write(m, b, 0, y + .52, -.05, .52, d, most=W * .7); X = (-2.4, 0, 2.4)
        for x in X: m.rod((x, y + H + .5, 0), (x, y + H + .62, -.62), .022, .022, 4, '#2a2c2d'); bulb(m, x, y + H + .42, -.66, far, wire=0)
        return bake(m, [(x, y + H + .38, -.70, 1.5, .3, WARM) for x in X], size=1.6 if far else .7, reach=5, k=.95)
@thing('mk_bonfire', reach=900, foot=0, glow=[19, FIRE, 1.15, 2.6])
def bonfire(far):
    """the big fire on the crossing: broken crates and pallets on end, embers under them, a ring of cobbles"""
    m = V(1092); U = m.R.uniform; n = 9 if far else 18
    for i in range(n): a = i / n * 6.283; m.box(1.18 * math.cos(a), 0, 1.18 * math.sin(a), .34, U(.13, .20), .24, tint('#5a5450', U(.7, 1.1)), yaw=-a + 1.57)
    m.lathe(0, 0, 0, [(1.02, .02), (.82, .12), (.5, .26), (.2, .34), (0, .36)], 8 if far else 16, '#ff6a1c', .85); far or [m.ball(.9 * U(.2, 1) * math.cos(a), U(.10, .24), .9 * U(.2, 1) * math.sin(a), U(.05, .10), '#ffb050', 5, 1.0) for a in np.arange(22) * .73]
    for i in range(7 if far else 15): a = i * 2.4; r0, r1 = U(.62, .95), U(.02, .22); p, q = (r0 * math.cos(a), .06, r0 * math.sin(a)), (r1 * math.cos(a + .5), U(1.05, 1.75), r1 * math.sin(a + .5)); m.rod(p, q, .055, .040, 4, tint('#2c1a12', U(.7, 1.3))); far or m.ball(*q, .05, '#ff7a22', 4, .9)
    for i in range(1 if far else 3): m.turned(lambda: crate(m, 0, 0, 0, .56, .34, .40, 0, far, col='#4a2f1c'), .34 * math.cos(i * 2.2), .34 * math.sin(i * 2.2), i * 40, .42 + .2 * i)
    return bake(m, [(0, 1.2, 0, 1.6, .5, FIRE)], size=.6, reach=4, k=1)

"""The market on 9th Street before dawn: stalls along the kerb under tin and canvas, each lit by its own bulbs; fires in steel drums; what lies about between them; bulbs on wires from house to house. A stall looks along -z (over the road), stands with its front at the kerb (z 0) and is laid by its middle. [philadelphia, 30 Dec 2026]"""
from .forms import *
from .bake import bake
WARM, FIRE, COLD = '#ffcf9a', '#ff8a3a', '#dfeaff'
ORANGE, LEMON, APPLE, GAPPLE, PEAR, TOM, PEP, YPEP, EGG, ONION, POT, CAB, LETT, CARROT = '#ee7f1a', '#f2cf2e', '#b3221f', '#86a83a', '#b8b04a', '#d4301e', '#2f7a34', '#e8b21e', '#3b2040', '#c98a3e', '#9a7448', '#9fbf7a', '#5f9a3a', '#e8782a'
CANVAS = [('#2f5d46', '#e6ddc8'), ('#8a2c24', '#e6ddc8'), ('#b98a3a', '#b98a3a'), ('#3c4f63', '#d9d6cb'), ('#7d8486', '#7d8486'), ('#5a6a4a', '#5a6a4a')]


def tray(m, x0, x1, zf, yf, zb, yb, kind, far, col=ORANGE, r=.052, rows=None):
    """an open crate tilted to the road, heaped with one kind of goods. zf, yf: its near lower edge; zb, yb: its far upper edge"""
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
        for _ in range(int(w * L * 250)): p = P(U(.02, w - .02), U(.02, L - .02), .012); cap(m, *p, r * U(.8, 1.15), tint(cols[m.R.integers(len(cols))], U(.75, 1.15)), up=n, n=4)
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
def card(m, x, y, z, text, far, col='#f4efe0', ink='#b0201a', w=.30, h=.20):
    m.quad((x + w / 2, y, z), (x - w / 2, y, z), (x - w / 2, y + h, z + .05), (x + w / 2, y + h, z + .05), col, both=True); far or write(m, text, x, y + h * .22, z - .012, h * .6, ink, most=w * .86)
def canopy(m, W, far, cloth, yb=3.02, yf=2.62, zb=1.45, zf=-1.85, val=.24, stripes=True, sag=.07, kind='canvas'):
    """canvas or tin over the stall, out over the edge of the road; snow lies on it"""
    n = 2 if far else 10; a, b = cloth; Y = lambda t, x: yb + (yf - yb) * t - sag * math.sin(math.pi * t) * (.6 + .4 * math.sin(x * 3)); Z = lambda t: zb + (zf - zb) * t; T = (0, 1) if far else (0, .35, .7, 1)
    for i in range(n):
        x0, x1 = -W / 2 + W * i / n, -W / 2 + W * (i + 1) / n; c = a if i % 2 == 0 or not stripes else b
        for t0, t1 in zip(T, T[1:]):
            A, B, C_, D = (x1, Y(t1, x1), Z(t1)), (x0, Y(t1, x0), Z(t1)), (x0, Y(t0, x0), Z(t0)), (x1, Y(t0, x1), Z(t0)); m.quad(A, B, C_, D, SNOW if t0 < .7 and kind != 'tin' else tint(c, 1.0)); m.quad(B, A, D, C_, tint(c, 1.05))
        if not far: v = val * (.8 + .2 * (i % 2)); m.quad((x1, Y(1, x1) - v, zf - .01), (x0, Y(1, x0) - v, zf - .01), (x0, Y(1, x0), zf), (x1, Y(1, x1), zf), c, both=True)
    far and m.quad((W / 2, yf - val, zf), (-W / 2, yf - val, zf), (-W / 2, yf, zf), (W / 2, yf, zf), a, both=True)
    [m.rod((s * (W / 2 - .06), 0, 1.35), (s * (W / 2 - .06), yb, 1.35), .028, .028, 4, '#5e5a52') for s in (-1, 1)]; [m.rod((s * (W / 2 - .06), 0, .06), (s * (W / 2 - .06), yf + .16, .06), .028, .028, 4, '#5e5a52') for s in (-1, 1)]
def bench(m, W, far, skirt='#4a5a48'):
    """the stand itself: two tilted shelves on trestles, a cloth down its front"""
    m.F(-W / 2 + .05, W / 2 - .05, .10, .50, .03, skirt); m.box(0, .46, .55, W - .1, .05, 1.0, WOOD2); [m.quad((s * (W / 2 - .05), .08, .03), (s * (W / 2 - .05), .08, 1.1), (s * (W / 2 - .05), .95, 1.1), (s * (W / 2 - .05), .50, .03), tint(skirt, .8), both=True) for s in (-1, 1)]; m.quad((-W / 2 + .05, .08, 1.12), (W / 2 - .05, .08, 1.12), (W / 2 - .05, 1.0, 1.12), (-W / 2 + .05, 1.0, 1.12), tint(skirt, .7), both=True)
LAMPS = lambda W, y=2.12, z=.05: [(x, y, z) for x in (-W * .30, W * .30)]


STALLS = {}
def stall(name, W=2.5, cloth=0, seed=0, stripes=True, hang=None, board=None, signcol='#f2ead4', ink='#a8231c', kind='canvas', skirt='#4a5a48', light=WARM):
    def deco(fill):
        @thing(f'mk_{name}', W, 1.5, 560, foot=1, glow=[4.6, '#ffdfbe', .20, 2.0])
        def f(far):
            m = V(1000 + seed); canopy(m, W + .25, far, CANVAS[cloth], stripes=stripes, kind=kind); bench(m, W, far, skirt); fill(m, W, far)
            for x, y, z in LAMPS(W): bulb(m, x, y, z, far)
            if board: m.box(0, 2.16, -.04, W * .72, .34, .04, signcol); far or write(m, board, 0, 2.21, -.075, .24, ink, most=W * .62)
            return bake(m, [(x, y - .02, z, 1.15, .22, light) for x, y, z in LAMPS(W)], size=1.2 if far else .46, reach=3.2, k=.92)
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
@stall('fish', 2.8, 3, 6, board='FRESH FISH', ink='#1f4a7a', skirt='#c9d3d6', light='#ffe0b4')
def _(m, W, far): rack(m, W, far, [('fish', ['#8fa3ae', '#a9b8c0']), ('fish', ['#c97a6a', '#8fa3ae']), ('fish', ['#7f929c'])], [('fish', ['#9fb0b8']), ('heap', ['#8a8578', '#6f6a5e'], .030), ('fish', ['#b0675a', '#c98a78'])]); card(m, -.8, .56, -.02, '79¢ LB', far, ink='#1f4a7a'); card(m, .8, .56, -.02, '1.19', far, ink='#1f4a7a')
@stall('shell', 2.4, 3, 7, stripes=False, board='CLAMS', ink='#1f4a7a', skirt='#b9c5c9', light='#ffe0b4')
def _(m, W, far): rack(m, W, far, [('heap', ['#9a9484', '#7a7466'], .032), ('heap', ['#2f3038', '#3f4048'], .028), ('heap', ['#c85a3a', '#b04a30'], .040)], [('fish', ['#8fa3ae']), ('heap', ['#d8c8a8', '#bfae8c'], .034)]); card(m, 0, .56, -.02, '1.25 DOZ', far, ink='#1f4a7a', w=.36)
@stall('butcher', 2.6, 1, 8, stripes=False, board='MEATS', skirt='#e4ded2', light='#ffe0b4')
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
@thing('mk_drum', reach=520, foot=1, glow=[8.0, FIRE, 1.25, 1.4])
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
    n = 9 if far else 22; k = 3 if far else 7; U = m.R.uniform; X = np.linspace(-L / 2, L / 2, n); e = np.sin(np.linspace(0, math.pi, n)) ** .6; H = high * e * (.75 + .25 * np.sin(X * 2.1 + m.seed) + .12 * U(-1, 1, n)); D = .21 * (.25 + .75 * e) * (1 + .18 * np.sin(X * 3.3 + 1)); T = np.linspace(-1, 1, k)
    P = np.array([[(x, h * (1 - t * t) - .004, d * t) for t in T] for x, h, d in zip(X, H, D)]); gx, gz = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(gz, gx); N /= np.linalg.norm(N, axis=-1)[..., None] + 1e-9; N *= np.sign(N[..., 1:2] + 1e-9); C = np.array([rgb(tint('#dfe5ee', (.62 + .38 * (1 - abs(t))) * U(.94, 1.04))) for _ in X for t in T]); I = [v for i in range(n - 1) for j in range(k - 1) for v in (i * k + j, i * k + j + 1, (i + 1) * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)]
    q = P.reshape(-1, 3); m.add(q, N.reshape(-1, 3), C, I if np.cross(q[I[1]] - q[I[0]], q[I[2]] - q[I[0]])[1] > 0 else [I[i + j] for i in range(0, len(I), 3) for j in (0, 2, 1)])
@thing('mk_bank', reach=300, foot=0)
def mbank(far): m = V(1050); bank(m, far, high=.075); return bake(m, [(x, 2.0, .3, 1.5, .5, '#fff0dc') for x in (-1.6, 1.6)], size=9, reach=5, k=1)
@thing('st_drift', reach=300, foot=0)
def drift(far): m = V(1051); bank(m, far, 6.0, .13); return m
@thing('mk_scale', reach=300, foot=1)
def scale(far): m = V(1045); m.rod((0, 0, .3), (0, 2.0, .3), .03, .03, 4, '#4a4a48'); m.box(0, 1.98, .12, .05, .05, .5, '#4a4a48'); m.lathe(0, 1.48, -.02, [(.17, -.03), (.17, .03), (0, .035)], 8 if far else 16, '#e8e2d2', axis=(0, 0, -1)); far or [m.rod((0, 1.48, -.06), (.08, 1.58, -.06), .008, .004, 3, '#a8231c')]; [m.rod((s * .16, 1.06, -.02), (0, 1.30, -.02), .005, .005, 3, '#8a8a88') for s in (-1, 1)]; m.lathe(0, 1.0, -.02, [(.06, 0), (.18, .04), (.21, .08)], 7 if far else 14, '#b8bcbc', 0, .5); return bake(m, [(.3, 2.0, -.6, .75, .4, WARM)], size=.5, reach=4, k=1)
@thing('mk_tarp', reach=620, glow=[5.0, WARM, .25, 3.6])
def tarp(far):
    """a great canvas slung right across the street on ropes, bulbs under it: one rides through beneath"""
    m = V(1047); W, L = 10.6, 5.2; n, k = (4, 2) if far else (16, 6); Y = lambda a, b: 4.75 - 1.0 * (1 - (2 * a - 1) ** 2) * .55 - .18 * math.sin(math.pi * b) - .10 * math.sin(7 * a + 3 * b)
    for i in range(n):
        for j in range(k): a, b, c, d = i / n, (i + 1) / n, j / k, (j + 1) / k; P = lambda u, v: (-W / 2 + W * u, Y(u, v), -L / 2 + L * v); C = '#a39a80' if (i // (1 if far else 4)) % 2 else '#8f8468'; m.quad(P(b, c), P(a, c), P(a, d), P(b, d), SNOW); m.quad(P(a, c), P(b, c), P(b, d), P(a, d), C)
    [m.rod((s * W / 2, Y((s + 1) / 2, (q + 1) / 2), q * L / 2), (s * 5.95, 5.4, q * L / 2 * 1.1), .012, .012, 3, '#c8b890') for s in (-1, 1) for q in (-1, 1)]; B = [(x, 3.35 + .06 * abs(x), z) for x in (-2.9, 0, 2.9) for z in (-1.1, 1.1)]; [bulb(m, *b, far, wire=.55) for b in B]
    return bake(m, [(x, y, z, .95, .3, WARM) for x, y, z in B], size=2 if far else 1.0, reach=5, k=.9)
@thing('mk_wire', reach=700, glow=[6.0, '#ffe2c4', .11, 4.6])
def wire(far):
    """bare bulbs on a wire from house to house"""
    m = V(1046); W = 11.8; P = [(-W / 2 + W * t, 5.35 - 2.6 * t * (1 - t), .05 * math.sin(9 * t)) for t in np.linspace(0, 1, 12)]; [m.rod(a, b, .012, .012, 3, '#17181a') for a, b in zip(P, P[1:])]; [bulb(m, p[0], p[1] - .13, p[2], far, shade=False, r=.07, wire=0) for p in P[1:-1]]; return m

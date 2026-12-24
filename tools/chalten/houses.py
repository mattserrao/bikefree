"""[chalten treatment, 24 Dec 2026] The houses of El Chaltén: iron and board in strong colours, steep iron roofs, fronts that say what they are, porches with benches and ropes, lit windows at breakfast time. No real names. Front −z, the door sill at y 0."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from silverton.kit import rgb
from paine.kit import blob, tube
TIN, WARM, WHITE, TRIM, GLASS = '#9a968c', '#f3cf96', '#efe8d8', '#e9dfc8', '#3c4a54'; FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
LET = {}


def letters(m, text, x, y, z, h, col, board=None):
    """A line of raised letters h high, its middle at x, its foot at y, read from the front; far off only the board."""
    if m.l == 2: return
    res = (11, 8)[m.l]; f = ImageFont.truetype(FONT, int(res * 1.37)); w = int(f.getlength(text)) + 2; im = Image.new('L', (w, res * 2), 0); ImageDraw.Draw(im).text((0, 0), text, fill=255, font=f); a = np.array(im) > 120; r = np.flatnonzero(a.any(1)); a = a[r[0]:r[-1] + 1]; p = h / a.shape[0]
    if board: m.box(x, y - h * .28, z + .06, a.shape[1] * p + h * .7, h * 1.56, .06, board)
    for j, row in enumerate(a):
        i = 0
        while i < len(row):
            if not row[i]: i += 1; continue
            k = i
            while k < len(row) and row[k]: k += 1
            u0, u1 = x + (len(row) / 2 - i) * p, x + (len(row) / 2 - k) * p; yy = y + (a.shape[0] - j - 1) * p; m.quad((u0, yy, z), (u0, yy + p, z), (u1, yy + p, z), (u1, yy, z), col, both=True); i = k


def tinwall(m, x0, x1, z, y0, y1, col, doors=(), step=.55):
    """A wall of upright iron sheets, every second a shade darker; doors [(from, to, head)] left open."""
    n = max(1, round((x1 - x0) / (step * (1, 2.2, 6)[m.l]))); X = sorted({*np.linspace(x0, x1, n + 1).round(3), *[q for d in doors for q in d[:2]]})
    for i, (a, b) in enumerate(zip(X, X[1:])):
        d = next((q for q in doors if q[0] - .01 <= a and b <= q[1] + .01), None); lo = d[2] if d else y0
        if lo < y1: m.quad((a, lo, z), (a, y1, z), (b, y1, z), (b, lo, z), rgb(col) * (.93 + .10 * (i % 2)), both=True)
def gable(m, x, z0, z1, y0, h, rise, col, s):
    """An end wall with its point, of upright sheets."""
    n = (18, 8, 4)[m.l]; Z = np.linspace(z0, z1, n + 1); mid, half = (z0 + z1) / 2, (z1 - z0) / 2; top = lambda z: h + rise * (1 - abs(z - mid) / half)
    for i, (a, b) in enumerate(zip(Z, Z[1:])): m.quad((x, y0, a), (x, top(a), a), (x, top(b), b), (x, y0, b), rgb(col) * (.92 + .09 * (i % 2)), both=True)


def window(m, x, y, z, w, h, lit=True, face=-1, frame=TRIM, shutter=None, bars=True, side=0):
    """In a front (side 0) or an end wall (side ±1: x and z change places)."""
    B = (lambda px, py, pz, a, b, c, col, **o: m.box(px, py, pz, a, b, c, col, **o)) if not side else (lambda px, py, pz, a, b, c, col, **o: m.box(z + (pz - z) * 1, py, x + (px - x), c, b, a, col, **o))
    f = face if not side else side; B(x, y, z + f * .03, w, h, .06, WARM if lit else GLASS, glow=.8 if lit else 0)
    if m.l == 2: return
    B(x, y - .12, z + f * .07, w + .26, .12, .18, frame); B(x, y + h, z + f * .06, w + .26, .12, .14, frame); [B(x + s * (w / 2 + .05), y, z + f * .06, .11, h, .12, frame) for s in (-1, 1)]
    if bars: B(x, y, z + f * .08, .06, h, .05, frame); B(x, y + h * .55, z + f * .08, w, .06, .05, frame)
    if shutter: [B(x + s * (w / 2 + .38), y - .05, z + f * .06, .5, h + .12, .06, shutter) for s in (-1, 1)]


def house(w, d, h, rise, wall, roof, *, front='eaves', base='#8b857b', board=False, wins=(), upper=(), door=0., doorc='#7a3b28', shop=None, sign=None, signc=('#f4ead2', '#5a3d2a'), porch=None, chimney=None, trim=TRIM, shutter=None, extra=None, sides=2):
    """One house: wall iron or board; wins the x of the windows below, upper those in the gable or loft; shop (from, to): a wide lit window; porch (from, to, deep): a roof on posts with a floor and steps."""
    def f(m):
        R = np.random.default_rng(int(w * 10 + d)); m.box(0, -1.4, d / 2, w + .16, 1.65, d + .16, base); y0 = .25; H = y0 + h
        if front == 'eaves':
            tinwall(m, -w / 2, w / 2, 0, y0, H, wall, step=.34 if board else .55); tinwall(m, -w / 2, w / 2, d, y0, H, rgb(wall) * .93, step=.34 if board else .55)
            for s in (-1, 1): gable(m, s * w / 2, 0, d, y0, H, rise, wall, s); m.roof(-w / 2 - .55, w / 2 + .55, *((-.7, d / 2) if s < 0 else (d + .7, d / 2)), H - rise * 1.4 / d, H + rise + .06, roof if s < 0 else rgb(roof) * .92, .55)
            for s in (-1, 1): [m.quad((s * (w / 2 + .56), H - rise * 1.4 / d - .16, z0), (s * (w / 2 + .56), H - rise * 1.4 / d + .10, z0), (s * (w / 2 + .56), H + rise + .14, d / 2), (s * (w / 2 + .56), H + rise - .14, d / 2), trim, both=True) for z0 in (-.7, d + .7)]
        else:      # (the gable to the street)
            for z, c in ((0, wall), (d, rgb(wall) * .93)):
                n = (round(w / (.34 if board else .55)), 8, 4)[m.l]; X = np.linspace(-w / 2, w / 2, n + 1); top = lambda x: H + rise * (1 - abs(x) / (w / 2))
                for i, (a, b) in enumerate(zip(X, X[1:])): m.quad((a, y0, z), (a, top(a), z), (b, top(b), z), (b, y0, z), rgb(c) * (.93 + .10 * (i % 2)), both=True)
            for s in (-1, 1):
                n = (round(d / .55), 7, 2)[m.l]; Z = np.linspace(0, d, n + 1); [m.quad((s * w / 2, y0, a), (s * w / 2, H, a), (s * w / 2, H, b), (s * w / 2, y0, b), rgb(wall) * (.92 + .09 * (i % 2)), both=True) for i, (a, b) in enumerate(zip(Z, Z[1:]))]; e = .7 * rise / (w / 2)
                Z = np.linspace(-.9, d + .6, n + 1); [m.quad((s * (w / 2 + .7), H - e, a), (0, H + rise + .06, a), (0, H + rise + .06, b), (s * (w / 2 + .7), H - e, b), rgb(roof) * (.92 + .11 * (i % 2)), both=True) for i, (a, b) in enumerate(zip(Z, Z[1:]))]; m.quad((s * (w / 2 + .7), H - e - .20, -.92), (s * (w / 2 + .7), H - e + .06, -.92), (0, H + rise + .10, -.92), (0, H + rise - .20, -.92), trim, both=True)
        [m.box(s * w / 2, y0, z, .16, h, .16, trim) for s in (-1, 1) for z in (0, d)] if m.l < 2 else None
        dz = -.02; m.box(door, y0, dz - .03, 1.02, 2.1, .08, doorc); m.l < 2 and (m.box(door, y0 + 2.1, dz - .05, 1.3, .14, .14, trim), [m.box(door + s * .58, y0, dz - .05, .13, 2.1, .12, trim) for s in (-1, 1)], m.box(door, y0 + 1.15, dz - .08, .55, .62, .04, WARM, glow=.8), m.box(door, -.55, -.62, 1.7, .62, 1.1, base), m.box(door, -.55, -1.35, 1.9, .40, .6, base))
        for i, x in enumerate(wins): window(m, x, y0 + .85, 0, 1.15, 1.25, (i * 5 + int(w)) % 3 != 1, shutter=shutter, frame=trim)
        for x, y in upper: window(m, x, y0 + y, 0, 1.0, 1.05, (int(x * 3) + 7) % 3 != 1, frame=trim)
        for s in (-1, 1)[:sides]:
            for i, z in enumerate(np.arange(1.9, d - 1.2, 2.7)): window(m, z, y0 + .9, s * w / 2, 1.0, 1.15, i % 2 == 0, side=s, frame=trim)
            if rise > 1.7 and front == 'eaves': window(m, d / 2, H - .1, s * w / 2, .9, .95, s > 0, side=s, frame=trim)
        if shop:
            a, b = shop; n = max(2, round((b - a) / 1.15)); m.box((a + b) / 2, y0 + .55, -.03, b - a, 1.75, .06, WARM, glow=.9)
            if m.l < 2: m.box((a + b) / 2, y0 + .38, -.10, b - a + .3, .17, .26, trim); m.box((a + b) / 2, y0 + 2.3, -.07, b - a + .3, .14, .16, trim); [m.box(a + (b - a) * i / n, y0 + .55, -.08, .13, 1.75, .12, trim) for i in range(n + 1)]; m.box((a + b) / 2, y0 + 1.72, -.08, b - a, .08, .10, trim); [m.box(a + (b - a) * (i + .5) / n + dx, y0 + .55, -.075, bw, bh, .03, c) for i in range(n) for dx, bw, bh, c in ((-.26, .30, .42 + .12 * (i % 3), ('#7a3f2c', '#3f5f6a', '#6a5a34')[i % 3]), (.16, .36, .30 + .16 * ((i + 1) % 2), ('#8f6a3a', '#5a3d4a', '#47624a')[i % 3]))]
        if sign: letters(m, sign, sum(shop) / 2 if shop and front == 'eaves' and not porch else 0 if front != 'eaves' or porch else 0, y0 + (h - .02 if front != 'eaves' else h - .62) + (0 if not porch else 0), -.16 if not porch else -porch[2] - .12, .46, *signc) if not (porch and front == 'eaves') else letters(m, sign, (porch[0] + porch[1]) / 2, y0 + 2.62, -porch[2] - .16, .44, *signc)
        if porch:
            a, b, q = porch; m.box((a + b) / 2, -.6, -q / 2, b - a, .78, q, '#9b8467'); m.roof(a - .25, b + .25, -q - .35, 0, y0 + 2.48, y0 + 3.05, roof, .55); n = max(2, round((b - a) / 2.4)); [m.box(a + .1 + (b - a - .2) * i / n, .15, -q + .12, .14, 2.5, .14, trim) for i in range(n + 1)]
            for i in range(n):
                x0, x1 = a + .1 + (b - a - .2) * i / n, a + .1 + (b - a - .2) * (i + 1) / n
                if x0 - .2 < door < x1 + .2: m.box(door, -.6, -q - .3, 1.8, .5, .7, '#8b7458'); continue
                m.l < 2 and [m.box((x0 + x1) / 2, y, -q + .12, x1 - x0, .07, .07, trim) for y in (.65, 1.05)]
        if chimney is not None: m.box(chimney, H + .2, d * .62, .7, rise + 1.1, .7, '#8f8375'); m.box(chimney, H + rise + 1.3, d * .62, .86, .14, .86, '#7a6f62')
        if extra: extra(m, y0, H)
    return f


def bench(m, x, z, w=1.7, col='#8f6f4c'): m.box(x, .60, z, w, .06, .42, col); m.box(x, .85, z + .2, w, .34, .05, col); [m.box(x + s * (w / 2 - .15), .15, z, .07, .46, .38, '#4a4038') for s in (-1, 1)]
def tub(m, x, z, y=.15, c='#c94f6d'): m.lathe(x, y, z, [(.01, 0), (.24, 0), (.30, .36), (.01, .37)], (10, 7, 5)[m.l], '#8a6a4a'); [blob(m, x + .15 * math.cos(k * 2.1), y + .52 + .05 * (k % 2), z + .15 * math.sin(k * 2.1), .14, .15, .14, (c, '#6f8a4a', '#8a6fc0')[k % 3], 7, 5, 0, .1, k) for k in range(5 if m.l < 2 else 2)]
def loaves(m, y0, H):      # the bakery's window, its blackboard, two small tables
    for i in range(9 if m.l < 2 else 0): blob(m, 1.35 + i * .42, y0 + .72 + .38 * (i % 2), -.10, .17, .09, .08, ('#c98a45', '#b5732f', '#d9a45c')[i % 3], 8, 5)
    m.box(-3.35, .02, -1.1, .62, .95, .06, '#2f3432', yaw=.2); [(m.lathe(x, .02, -2.5, [(.05, 0), (.05, .70), (.38, .70), (.38, .74), (.01, .74)], 10, '#d9d2c2'), [m.box(x + s * .62, .02, -2.5, .38, .44, .38, '#b8402c') for s in (-1, 1)]) for x in (1.6, 3.7)]; tub(m, -1.35, -.7, 0)
def ropes(m, y0, H):      # the gear shop: ropes and packs along the wall, skis by the door
    from chalten.small import coil, pack
    if m.l < 2:
        for i, c in enumerate(('#d6572f', '#4f9d8d', '#d8b43a', '#7a5fa8')): coil(m, -4.5 + i * .62, y0 + 1.75, -.14, c, .20)
        pack(m, -4.4, -.45, '#a8372b', .0); pack(m, -3.75, -.45, '#3b6f93', .0); [m.box(-2.55 + .14 * k, 0, -.28, .09, 2.05, .03, ('#e8e2d2', '#c94f3a')[k % 2]) for k in range(4)]
def terrace(m, y0, H): bench(m, -2.4, -1.0); bench(m, 2.7, -1.0); tub(m, -4.3, -1.3); tub(m, 4.3, -1.3, c='#e0b040')
def balcony(m, y0, H):      # the hosteria's upper floor
    m.box(0, y0 + 2.72, -.75, 11.4, .12, 1.5, '#8f6f4c'); n = 12
    for i in range(n + 1): m.box(-5.6 + 11.2 * i / n, y0 + 2.84, -1.42, .06, .92, .06, TRIM)
    m.box(0, y0 + 3.72, -1.42, 11.4, .09, .12, TRIM); [m.box(x, -.3, -1.38, .18, y0 + 3.02, .18, TRIM) for x in (-5.5, -2, 2, 5.5)]; bench(m, -3.7, -.7); bench(m, 3.7, -.7); tub(m, -1.4, -1.0); tub(m, 1.4, -1.0, c='#e0b040')
def mural(m, y0, H):      # the hostel's front carries the mountain at sunrise, painted
    from chalten.small import ridge
    m.quad((3.9, y0 + 2.55, -.05), (3.9, y0 + 4.3, -.05), (-3.9, y0 + 4.3, -.05), (-3.9, y0 + 2.55, -.05), '#2f5b78', both=True); ridge(m, 0, y0 + 2.62, -.08, 7.4, 1.5, '#e0764a'); ridge(m, .5, y0 + 2.60, -.10, 7.0, .62, '#f3ede0'); bench(m, 3.0, -.8)
def guides(m, y0, H):
    from chalten.small import pack
    m.box(-2.6, y0 + .75, -.08, 1.5, 1.5, .08, '#5a3d2a'); m.box(-2.6, y0 + .83, -.13, 1.34, 1.34, .04, '#d9cfae'); [m.box(-2.6 + dx, y0 + 1.0 + dy, -.16, .30, .30, .03, c) for dx, dy, c in ((-.42, .1, '#7f9a6a'), (.0, .62, '#c98a5a'), (.40, .2, '#6a8fa0'))]; bench(m, 2.6, -.75); pack(m, 3.8, -.6, '#d49a2c')
def wood(m, y0, H):      # split logs stacked under the eaves
    n = (9, 6, 3)[m.l]
    for i in range(n):
        for j in range((4, 3, 2)[m.l]): u = 9 / n; m.box(-3.6 + i * .29 * u, -.1 + j * .27 * 4 / (4, 3, 2)[m.l], -.45, .25 * u, .24 * 4 / (4, 3, 2)[m.l], .7, ('#a98a62', '#94764f', '#bb9c72')[(i + j) % 3])
    tub(m, 2.4, -.6)
def none(m, y0, H): tub(m, -1.3, -.6); tub(m, 1.3, -.6, c='#e0b040')


KIT = {
    'ch_panaderia': house(9.6, 7.6, 3.1, 2.5, '#d9a441', '#a03c2a', board=True, door=-2.2, shop=(1.0, 4.4), wins=(), upper=(), sign='PANADERÍA', signc=('#fff3d8', '#7a2f22'), chimney=3.0, extra=loaves),
    'ch_equipo': house(11.4, 8, 3.2, 2.1, '#2f6f86', '#c9c4b8', door=-1.55, shop=(.6, 5.1), sign='MONTAÑA', signc=('#f6efe0', '#1f3f4e'), extra=ropes),
    'ch_hosteria': house(13, 9, 5.6, 2.9, '#8a5a38', '#2f5a48', board=True, base='#9a9287', door=0, wins=(-4.6, -2.4, 2.4, 4.6), upper=((-4.4, 3.6), (-1.6, 3.6), (1.6, 3.6), (4.4, 3.6)), sign='HOSTERÍA', chimney=4.2, extra=balcony),
    'ch_albergue': house(9.6, 10, 4.6, 2.7, '#e8e0cc', '#b0452e', front='gable', door=1.9, doorc='#2f5b78', wins=(-2.6, -.6), sign='ALBERGUE', signc=('#fff3d8', '#2f5b78'), extra=mural),
    'ch_guias': house(8.6, 7, 2.9, 2.6, '#9c3f2c', '#d2cdc0', door=0, wins=(), sign='GUÍAS', signc=('#fff3d8', '#4a2a1e'), extra=guides, chimney=2.4),
    'ch_almacen': house(11, 8, 3.2, 2.2, '#5f7d4a', '#8f3a2c', board=True, door=0, shop=(1.6, 4.8), wins=(-3.4,), porch=(-5.2, 5.2, 2.0), sign='ALMACÉN', extra=terrace),
    'ch_casa': house(7.8, 7.4, 2.7, 3.0, '#c65f3a', '#4b5a60', front='gable', door=-1.7, doorc='#efe8d8', wins=(1.5,), upper=((0, 3.2),), chimney=1.8, extra=wood, shutter=None),
    'ch_casab': house(8.8, 6.6, 2.7, 2.4, '#3f7f8a', '#a8432e', door=-.4, doorc='#e0b040', wins=(-2.9, 2.4), chimney=-2.6, extra=none),
    'ch_casac': house(8.4, 7, 2.8, 2.8, '#e2c98f', '#3f5f50', board=True, front='gable', door=1.6, doorc='#3f5f50', wins=(-1.6,), upper=((0, 3.3),), chimney=-1.9, extra=none, shutter='#3f5f50'),
}

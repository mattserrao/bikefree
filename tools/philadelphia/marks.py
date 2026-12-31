"""What breaks up the long avenue, after the review: a picture house, a bank, an engine house, a steel diner, a coal yard, a school; the ground before the great steps; how a side street comes out over the pavement; cars of the time with snow on them. A front looks along -z at z 0, y 0 is the pavement. [philadelphia, 30 Dec 2026]"""
from .forms import *
from .houses import body, wall
from .east import inside


@thing('gi_cinema', 15, 34, 1600, foot=0, glow=[17, '#ffd9a0', .9, 4.4])
def cinema(far):
    """a neighbourhood picture house of the twenties: a pale tiled front, a lit canopy over the pavement, a tall upright sign"""
    m = V(6401); W, H = 15.0, 14.5; T, G = '#d9cdb0', '#3f6b5c'; body(m, W, 34, H, far); m.F(-7.5, 7.5, 0, H, 0, T); m.box(0, H, .4, 15.4, .8, 1.2, tint(T, 1.05)); m.poly([(-4, H + .8), (4, H + .8), (2.6, H + 2.6), (0, H + 3.4), (-2.6, H + 2.6)], .1, tint(T, 1.03)); m.box(0, H + .8, .5, 8, .1, .6, SNOW)
    m.poly(outline('r', 0, 6.6, 7.0, 5.0, 12), -.05, '#2f3a40', 0); far or [m.box(x, 6.6, -.12, .16, 5.2, .1, T) for x in (-1.2, 1.2)]; [m.box(s * 5.6, 5.2, -.12, .9, 8.4, .3, G) for s in (-1, 1)]; far or [m.F(s * 5.6 - .25, s * 5.6 + .25, 6 + 1.1 * i, 6.7 + 1.1 * i, -.29, '#e0b860') for s in (-1, 1) for i in range(7)]
    m.F(-6.6, 6.6, .1, 3.3, -.03, '#5a2420'); [m.F(x - .8, x + .8, .1, 2.9, -.05, '#f0c884', .72) for x in (-3.6, -1.2, 1.2, 3.6)]; far or [m.box(x, .1, -.08, .08, 2.9, .08, '#a88a4a') for x in (-4.4, -3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6, 4.4)]
    for s in (-1, 1): m.F(s * 5.8 - .55, s * 5.8 + .55, .8, 2.9, -.06, '#e8dcc0', .5); far or m.F(s * 5.8 - .4, s * 5.8 + .4, 1.0, 2.7, -.075, ['#7a3a34', '#34566a'][s > 0], .1)
    m.box(0, 3.5, -1.5, 11.5, 1.35, 3.1, '#4a2018'); m.F(-5.5, 5.5, 3.62, 4.72, -3.07, '#fff0cc', .85); m.box(0, 4.86, -1.5, 11.6, .14, 3.2, SNOW); far or (write(m, 'DOUBLE BILL', 0, 4.18, -3.10, .40, '#2a1a16', most=9.6), write(m, 'MATINEE TODAY', 0, 3.70, -3.10, .34, '#8a1f1a', most=9.6))
    for s in (-1, 1): q = [(s * 5.77, 3.62, -.2), (s * 5.77, 3.62, -3.0), (s * 5.77, 4.72, -3.0), (s * 5.77, 4.72, -.2)]; m.quad(*q, '#fff0cc', .85, both=True)
    far or [m.ball(-5.4 + .6 * i, 3.46, -2.9 + 1.2 * j, .07, '#fff2c8', 5, 1.0) for i in range(19) for j in range(3)]
    m.box(-6.3, 5.6, -1.0, .35, 7.4, 1.7, '#4a2018')      # the upright, read from the road
    for s in (-1, 1): m.quad((-6.3 + s * .19, 5.8, -1.75), (-6.3 + s * .19, 5.8, -.25), (-6.3 + s * .19, 12.8, -.25), (-6.3 + s * .19, 12.8, -1.75), '#7a2a20', .10, both=True); far or [m.ball(-6.3 + s * .2, 6.1 + .48 * i, z, .07, '#ffe8b0', 4, 1.0) for i in range(14) for z in (-1.72, -.28)]
    if not far:
        for i, c in enumerate('PALACE'):
            for s in (-1, 1):
                i0 = len(m.V); write(m, c, 0, 0, 0, .8, '#ffe2a0', most=1.0)
                for j in range(i0, len(m.V)): p = np.array(m.V[j]); m.V[j] = np.array((-6.3 + s * .22 + s * abs(p[2]), 11.6 + p[1] - 1.1 * i, -1.0 + s * p[0])); m.N[j] = np.array((float(s), 0, 0)); m.K[j] = (230, *m.K[j][1:])
    return m
@thing('gi_bank', 17, 24, 1600, foot=0)
def bank(far):
    """a savings bank like a small temple, four columns deep in shadow, a clock over the door"""
    m = V(6402); c, c2 = '#cfc6b0', '#b3a992'; W, H = 17.0, 12.5; body(m, W, 24, H, far); m.F(-8.5, 8.5, 0, H, .0, c2); m.box(0, 0, -.2, 17.4, 1.2, .8, tint(c, .92)); m.F(-6, 6, 1.2, 9.6, -.03, '#4a4a46'); m.box(0, 9.6, -.9, 17.6, 1.5, 2.2, c); m.add([(-8.8, 11.1, -1.9), (8.8, 11.1, -1.9), (0, 14.6, -1.9)], [(0, 0, -1)] * 3, rgb(c), [0, 2, 1])
    for s in (-1, 1): m.quad((s * 9.2, 10.9, -2.2), (0, 14.8, -2.2), (0, 14.8, 24), (s * 9.2, 10.9, 24), '#d8dfe8', both=True); m.box(s * 7.6, 1.2, -.9, 1.8, 8.4, 2.0, c)
    for x in (-5.2, -1.9, 1.9, 5.2): m.lathe(x, 1.2, -1.3, [(.80, 0), (.72, .3), (.60, .5), (.52, 7.6), (.78, 8.1), (.82, 8.4)], 8 if far else 18, tint(c, 1.06))
    [m.box(0, .4 * i, -2.1 - .4 * (2 - i), 11, .4, 1.6, tint(c, .97 + .02 * i)) for i in range(3)]; m.F(-1.1, 1.1, 1.2, 5.2, -.05, '#5a4a2a'); m.F(-1.0, 1.0, 5.5, 8.2, -.05, '#e8c080', .4); [m.F(x - .9, x + .9, 3.0, 8.0, -.05, '#38464e', 0, .4) for x in (-3.6, 3.6)]
    far or write(m, 'SAVINGS BANK', 0, 10.0, -2.06, .72, '#6a5c40', most=13); m.lathe(0, 12.6, -1.95, [(.95, -.1), (.95, .05), (.82, .08)], 24, '#8a7a4a', axis=(0, 0, -1)); m.lathe(0, 12.6, -1.95, [(.82, .07), (0, .08)], 24, '#fbeecb', .7, axis=(0, 0, -1)); far or [m.quad(*[(math.sin(a) * r + math.cos(a) * e, 12.6 + math.cos(a) * r - math.sin(a) * e, -2.05) for r, e in ((-.1, -.04), (L, -.03), (L, .03), (-.1, .04))], '#1a1816', both=True) for a, L in ((3.3, .45), (1.1, .68))]
    return m
@thing('gi_fire', 14, 24, 1500, foot=0, glow=[14, '#ffe0b0', .8, 3.4])
def engine_house(far):
    """an old engine house, one red door up: an engine stands lit inside, its nose out"""
    m = V(6403); W, H = 14.0, 11.5; body(m, W, 24, H, far); wall(m, -7, 7, 5.4, H); m.F(-7, 7, 0, 5.4, 0, '#b8ad98'); cornice(m, W, H, far, '#8a2a22', big=.7); R1, R2 = '#a8231c', '#c8a040'
    for s in (-1, 1):
        x = s * 3.3; m.poly(outline('r', x, .0, 4.4, 4.0, 10), -.05, '#f2c98a' if s > 0 else R1, .5 if s > 0 else 0)
        if s < 0 and not far: [m.F(x + a - .48, x + a + .48, .3 + 1.25 * j, 1.35 + 1.25 * j, -.08, tint(R1, 1.15 if j < 2 else .5)) for a in (-1.6, -.53, .53, 1.6) for j in range(3)]
        sash(m, s * 2.0, 6.6, 1.3, 2.4, far, lit=.5 if s > 0 else 0); sash(m, s * 5.0, 6.6, 1.3, 2.4, far)
    m.box(3.3, .55, -.6, 2.5, 1.35, 2.6, R1); m.box(3.3, 1.9, -.2, 2.4, .95, 1.8, R1); m.F(2.25, 4.35, 2.0, 2.75, -1.12, '#2c3840', 0, .6); m.box(3.3, .45, -1.98, 2.6, .30, .24, '#d8dcde'); [m.lathe(3.3 + e, 1.2, -1.9, [(.17, -.05), (.17, .06), (0, .08)], 10, '#fff0c8', .9, axis=(0, 0, -1)) for e in (-.95, .95)]; m.F(2.75, 3.85, .95, 1.6, -1.93, '#c8ccce'); m.ball(3.3, 3.0, -.7, .16, '#ff5a3a', 7, .6); [m.lathe(3.3 + e * 1.12, .48, -1.0, [(.48, -.14), (.48, .14), (0, .15)], 12, '#1b1b1c', axis=(e, 0, 0)) for e in (-1, 1)]
    far or write(m, 'ENGINE HOUSE', 0, 5.62, -.1, .55, R2, most=8); m.box(0, 5.3, -.12, 14, .24, .4, '#cfc4ac'); m.rod((6.4, 5.8, -.3), (6.4, 9.8, -2.2), .05, .04, 5, '#c8c4ba'); [m.quad((6.4, 9.6 - .32 * k, -2.1 + .15 * k), (6.4, 9.6 - .32 * k, -.9 + .15 * k), (6.4, 9.28 - .32 * k, -.8 + .15 * k), (6.4, 9.28 - .32 * k, -2.0 + .15 * k), ['#a8231c', '#e8e2d4'][k % 2], both=True) for k in range(6)]; return m
@thing('gi_diner', 19, 12, 1500, foot=0, glow=[17, '#ffe6bc', .95, 3.2])
def diner(far):
    """a dining car of ribbed steel on its own lot, every window lit, people on the stools"""
    m = V(6404); m.quad((9.5, .02, 0), (-9.5, .02, 0), (-9.5, .02, 12), (9.5, .02, 12), '#7e7c7a'); st, st2 = '#c9d0d4', '#a4adb3'; z = 2.6; m.box(0, .5, z + 2.4, 16.4, 2.9, 4.8, st); m.box(0, .02, z + 2.4, 15.8, .5, 4.4, '#6a5a50')
    far or [m.box(0, .62 + .13 * i, z - .03, 16.5, .05, .08, st2, gloss=.6) for i in range(6)]; m.F(-7.9, 7.9, 1.5, 2.75, z - .04, '#ffdf9e', .8); m.box(0, 2.78, z - .05, 16.5, .34, .1, '#a02a22'); far or [m.box(x, 1.45, z - .08, .12, 1.36, .08, st2) for x in np.arange(-7.9, 8, 1.58)]
    for i in range(0 if far else 7): x = -6.6 + 2.05 * i + (i % 3) * .2; m.poly([(x - .27, 1.5), (x + .27, 1.5), (x + .22, 2.05), (x - .22, 2.05)], z - .055, ['#4a3a34', '#34465a', '#5a4a30'][i % 3], .12); m.poly([(x + .13 * math.cos(a), 2.22 + .15 * math.sin(a)) for a in np.arange(8) * .785], z - .055, ['#8a5a40', '#c89a78', '#5a3a28'][i % 3], .15)
    P = [(math.cos(a), math.sin(a)) for a in np.linspace(0, math.pi, 7)]; [m.quad((8.2, 3.4 + .9 * p[1], z + 2.4 - 2.45 * p[0]), (-8.2, 3.4 + .9 * p[1], z + 2.4 - 2.45 * p[0]), (-8.2, 3.4 + .9 * q[1], z + 2.4 - 2.45 * q[0]), (8.2, 3.4 + .9 * q[1], z + 2.4 - 2.45 * q[0]), SNOW if 1 <= i <= 4 else st) for i, (p, q) in enumerate(zip(P, P[1:]))]
    for s in (-1, 1): m.add([(s * 8.2, 3.4 + .9 * p[1], z + 2.4 - 2.45 * p[0]) for p in P], [(s, 0, 0)] * 7, rgb(st), [v for i in range(1, 6) for v in ((0, i, i + 1) if s < 0 else (0, i + 1, i))]); m.quad((s * 8.23, 1.5, z + .5), (s * 8.23, 1.5, z + 4.3), (s * 8.23, 2.75, z + 4.3), (s * 8.23, 2.75, z + .5), '#ffdf9e', .8, both=True)
    m.box(0, 0, z - .6, 2.0, 3.3, 1.5, st); m.F(-.6, .6, .3, 2.6, z - 1.37, '#ffdf9e', .8); m.box(0, 3.3, z - .6, 2.2, .12, 1.7, SNOW); m.box(0, 4.35, z + .5, 6.4, 1.15, .22, '#8a1f1a'); far or write(m, 'DINER', 0, 4.52, z + .36, .85, '#ffd890', most=5.6); [m.rod((x, 3.6, z + .5), (x, 4.4, z + .5), .05, .05, 4, st2) for x in (-2.6, 2.6)]; m.lathe(6.8, 4.1, z + 3.6, [(.22, 0), (.18, 1.3), (.3, 1.35), (0, 1.6)], 8, st2); return m
@thing('gi_coal', 26, 22, 1500, foot=0, glow=[13, '#ffd9a0', .6, 5.0])
def coal(far):
    """a coal yard: tall timber bins on legs with their chutes, a heap under old snow, a lamp, a small office"""
    m = V(6405); w = '#6a5644'; m.quad((13, .02, 0), (-13, .02, 0), (-13, .02, 22), (13, .02, 22), '#5f5c5a')
    for i in range(4):
        x = -9 + 5.0 * i; [m.box(x + a, 0, 9 + b, .35, 5.2, .35, tint(w, .8)) for a in (-1.9, 1.9) for b in (-2, 2)]; m.box(x, 5.2, 9, 4.6, 6.6, 5, tint(w, (1, .9, 1.06, .95)[i])); far or [m.box(x, 5.6 + 1.5 * j, 6.44, 4.7, .22, .16, tint(w, .75)) for j in range(5)]; m.quad((x + .7, 5.4, 6.4), (x - .7, 5.4, 6.4), (x - .5, 3.0, 4.4), (x + .5, 3.0, 4.4), '#4a4c4e', both=True)
    m.quad((8.6, 11.8, 6), (-11.8, 11.8, 6), (-11.8, 13.4, 9), (8.6, 13.4, 9), SNOW, both=True); m.quad((8.6, 11.8, 12), (-11.8, 11.8, 12), (-11.8, 13.4, 9), (8.6, 13.4, 9), '#c9d2de', both=True); far or write(m, 'COAL · ICE', -1.5, 8.0, 6.30, 1.5, '#e6dcc0', most=13)
    for x, r, h in ((-8, 3.0, 1.9), (-3.4, 2.5, 1.5)): m.lathe(x, 0, 4.2, [(r, 0), (r * .72, h * .55), (r * .3, h * .95), (0, h)], 7 if far else 15, '#26262a'); m.lathe(x, .04, 4.2, [(r * .62, h * .66), (r * .3, h * .96), (0, h * 1.02)], 7 if far else 15, '#c3ccd8')
    m.box(9.6, 0, 3.6, 5, 3.1, 4.4, '#7a4a3c'); m.F(8.2, 9.6, 1.0, 2.3, 1.37, '#ffcf8a', .7); m.F(10.3, 11.3, .1, 2.3, 1.37, '#33443a'); m.box(9.6, 3.1, 3.6, 5.4, .16, 4.8, SNOW); m.rod((3.4, 0, 1.2), (3.4, 6.2, 1.2), .09, .07, 6, '#4a3f36'); m.lathe(3.4, 5.9, .7, [(.38, 0), (.1, .3)], 8, '#3f5a4c'); m.ball(3.4, 5.86, .7, .17, '#fff0cc', 6, 1.0)
    [m.box(x, 0, .2, .14, 1.7, .14, '#3a3a3a') for x in (-12.9, -9, 13)]; m.box(-10.9, .1, .2, 4.0, 1.5, .06, '#5a4a3c'); return m
@thing('gi_school', 40, 24, 1800, foot=0)
def school(far):
    """a public school of the twenties behind its yard: three floors of tall windows, a stone porch, a flag"""
    m = V(6406); H = 15.0; Z = 9.0
    def f():
        body(m, 38, 16, H, far); wall(m, -19, 19, 1.2, H); m.F(-19, 19, -.2, 1.2, -.03, '#b8ae98')
        for fl in range(3):
            for i in range(9): x = -16.4 + 4.1 * i; (abs(x) < 2 and fl == 0) or sash(m, x, 2.0 + 4.3 * fl, 2.7, 2.7, far, lit=.55 if (i * 3 + fl * 5) % 4 == 0 else 0, head_='#c9bfa8', blind=False)
        m.box(0, H, 0, 38.6, .9, 1.0, '#c9bfa8'); m.box(0, H + .9, .1, 38.6, .08, 1.1, SNOW); [m.box(s * 6.3, 1.2, -.15, 1.0, H - 1.2, .4, '#c4b9a2') for s in (-1, 1)]; m.box(0, 0, -.7, 5.4, 5.0, 1.7, '#cfc5ae'); m.poly(outline('r', 0, .4, 2.6, 2.6, 8), -1.58, '#3a2a22'); m.box(0, 5.0, -.7, 5.8, .1, 1.9, SNOW); far or write(m, 'PUBLIC SCHOOL', 0, 4.1, -1.60, .42, '#5a5140', most=4.6)
    m.turned(f, 0, Z, 0); m.quad((20, .02, 0), (-20, .02, 0), (-20, .02, Z), (20, .02, Z), '#8d8a88'); [m.box(s * 11.8, 0, .1, 16.4, .5, .3, '#a59b88') for s in (-1, 1)]; [m.box(x, .5, .1, .05, 1.5, .05, '#26282a') for x in (np.arange(-20, 20.1, 2.0 if far else .32)) if abs(x) > 3.6]; [m.box(s * 11.8, 1.86, .1, 16.4, .07, .07, '#26282a') for s in (-1, 1)]
    m.rod((8, 0, 4), (8, 13, 4), .08, .04, 6, '#d0ccc0'); return m


# ---- how a side street comes out: worn asphalt over the pavement, down to the road at the kerb, granite sets at its edges
MOUTHS = (2.5, 2.8, 3.0, 3.2, 3.4, 3.6)
for _w in MOUTHS:
    @thing(f'st_mouth{int(_w * 10)}', 9.6, _w, 700, foot=0)
    def mouth(far, w=_w):
        """z 0 is the pavement's back (the houses' side is +z), the road lies at -z; y 0 the pavement"""
        m = V(6420); C = '#3c3c40'; K = '#a8a49c'; z0, z1 = .06, -(w - .34); e = lambda t: 3.1 + 1.5 * max(0, t) ** 2      # it flares towards the road
        n = 2 if far else 7; T = np.linspace(0, 1, n + 1); Z = z0 + (z1 - z0) * T
        for a, b, p, q in zip(T, T[1:], Z, Z[1:]):
            m.quad((e(a), .034, p), (-e(a), .034, p), (-e(b), .034, q), (e(b), .034, q), C, 0, .12)
            for s in (-1, 1): Q = [(s * e(a), .036, p), (s * (e(a) + .24), .036, p), (s * (e(b) + .24), .036, q), (s * e(b), .036, q)]; m.quad(*(Q if s < 0 else Q[::-1]), K, both=True)
        m.quad((e(1) + .24, .036, z1), (-e(1) - .24, .036, z1), (-e(1) - .5, -.105, z1 - .62), (e(1) + .5, -.105, z1 - .62), C, 0, .12); m.quad((3.1, .034, .7), (-3.1, .034, .7), (-3.1, .034, .04), (3.1, .034, .04), C, 0, .12)
        for s in (-1, 1): Q = [(s * 3.4, .05, -.2), (s * 4.4, .05, -.5), (s * 4.2, .05, z1 * .7), (s * 3.3, .05, z1 * .5)]; m.quad(*(Q if s < 0 else Q[::-1]), '#aeb9c9', both=True)
        return m


# ---- snow somebody shovelled off the pavement, against the kerb and the house fronts
def heap(name, L, w, h, seed, col='#c2cde0'):
    @thing(name, reach=420, foot=0)
    def f(far):
        m = V(seed); n, k = (9, 4) if far else (34, 9); U = m.R.uniform; X = np.linspace(-L / 2, L / 2, n); e = np.sin(np.linspace(0, math.pi, n)) ** .55; a = m.R.random(6) * 6; H = h * e * (.62 + .30 * np.sin(X * 1.9 + a[0]) + .22 * np.sin(X * 4.7 + a[1])); W = w * (.35 + .65 * e) * (1 + .26 * np.sin(X * 2.6 + a[2])); T = np.linspace(-1, 1, k)
        P = np.array([[(x, max(0, hh * (1 - t * t) * (1 + .16 * math.sin(x * 5 + t * 6 + a[3]) + .10 * math.sin(x * 11 - t * 9))) - .006, ww * t) for t in T] for x, hh, ww in zip(X, H, W)]); gx, gz = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(gz, gx); N /= np.linalg.norm(N, axis=-1)[..., None] + 1e-9; N *= np.sign(N[..., 1:2] + 1e-9)
        C = np.array([rgb(tint(col, (.70 + .30 * (1 - abs(t))) * U(.96, 1.03) * (1 if U(0, 1) > .05 else .72))) for _ in X for t in T]); I = [v for i in range(n - 1) for j in range(k - 1) for v in (i * k + j, i * k + j + 1, (i + 1) * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)]; q = P.reshape(-1, 3)
        m.add(q, N.reshape(-1, 3), C, I if np.cross(q[I[1]] - q[I[0]], q[I[2]] - q[I[0]])[1] > 0 else [I[i + j] for i in range(0, len(I), 3) for j in (0, 2, 1)]); return m
heap('st_heap0', 5.8, .56, .34, 6431); heap('st_heap1', 4.2, .62, .46, 6432); heap('st_heap2', 6.8, .50, .24, 6433)


# ---- the ground before the steps and beside them: pale slabs, low walls, snow on the terraces
@thing('si_fore', 150, 80, 2500, foot=0)
def fore(far):
    """the great forecourt, both sides of the ride: z 0 is the first step, it reaches towards the city along -z; y 0 the plaza. The ride's own road keeps its gap"""
    from . import city, plan, rd; m = V(6440); a0 = city.FOOT_M; H = lambda z: min(0.0, rd.height(a0 + z) - plan.PLAZA) if z < 0 else 0.0; Z = np.arange(-62, .1, 6.2); c = '#b4ab98'; O = np.array(plan.FOOT, float); A = N8(np.subtract(plan.TOP, plan.FOOT)); B = np.array((-A[1], A[0]))
    from .road import half, walk; RAMP = rd.RAMP0 - 16 - a0
    inner = lambda z, s: (half(a0 + z) + walk(a0 + z, s) + .02) if z < RAMP else 5.36
    def edge(z, s): q = rd.off(a0 + z, -s * inner(z, -s)) - O; return s * abs(float(q @ B))
    for s in (-1, 1):
        for p, q in zip(Z, Z[1:]):
            X0, X1 = edge(p, s), edge(q, s); cuts = np.linspace(0, 1, 2 if far else 8)
            for u, v in zip(cuts, cuts[1:]):
                f = lambda e, k: e + (s * 62 - e) * k; Q = [(f(X0, u), H(p) + .05, p), (f(X0, v), H(p) + .05, p), (f(X1, v), H(q) + .05, q), (f(X1, u), H(q) + .05, q)]; m.quad(*(Q if s < 0 else Q[::-1]), tint(c, m.R.uniform(.93, 1.06)))
        q = s * 62; m.box(q, -2.4, -31, 1.4, 3.3, 63, '#c2b69c'); m.box(q, .9, -31, 1.8, .2, 63.4, '#d6ccb4'); m.box(q, 1.1, -31, 1.5, .08, 63, '#dfe6f0'); m.box(s * 38, -2.4, -62.3, 49, 2.2 + H(-62) + .6, 1.2, '#c2b69c'); m.box(s * 38, H(-62) + .4, -62.3, 49.4, .2, 1.6, '#d6ccb4')
        m.box(s * 48.4, -1, .4, 28.6, 2.0, 1.2, '#c2b69c'); m.box(s * 48.4, 1.0, .4, 28.9, .18, 1.5, '#d6ccb4')      # a low wall where the terrace begins beside the steps
        for z in (-54, -34, -14): x = s * 30; m.box(x, H(z), z, 7.5, .55, 7.5, '#c9bea6'); m.box(x, H(z) + .55, z, 6.7, .12, 6.7, '#dde5f0'); m.lathe(x, H(z) + .5, z, [(1.5, 0), (1.1, .3), (.35, .6), (.3, 1.5), (1.6, 2.1), (1.5, 2.3), (0, 2.25)], 8 if far else 18, '#c2b69c')
    return m


# ---- the cars: long, square, chromed, their corners rounded; snow lies on those that stood out all night
def auto(n, L, W, hood, boot, roof, seed, wagon=False, chrome='#c2c8cc'):
    for snow in (0, 1):
        @thing(f'cn_{n}{"s" if snow else ""}', L, 2, 420, foot=1)
        def f(far, snow=snow):
            """it lies along x, nose to +x; the body takes the paint it is given"""
            m = V(6460 + seed); h0, sill, belt = .24, .42, .90; F, B = L / 2, -L / 2; c0, c1 = F - hood, B + boot; g0, g1 = c0 - .78, c1 + (.18 if wagon else .62); w = W / 2
            def loft(S, col, gloss, cap=True):      # rings across the car: (x, [(half width, y), ...] from the sill up over to the middle)
                P = np.array([[(x, y, s * z) for s, seq in ((1, r), (-1, r[::-1])) for z, y in seq] for x, r in S]); a, b = P.shape[:2]; gx, gy = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(gy, gx); N /= np.linalg.norm(N, axis=-1)[..., None] + 1e-9; mid = P.mean(1, keepdims=True); N *= np.sign(((P - mid) * N).sum(-1, keepdims=True) + 1e-9)
                I = [v for i in range(a - 1) for j in range(b - 1) for v in (i * b + j, (i + 1) * b + j, i * b + j + 1, i * b + j + 1, (i + 1) * b + j, (i + 1) * b + j + 1)]; q = P.reshape(-1, 3); nn = N.reshape(-1, 3); J = np.array(I).reshape(-1, 3); t = np.cross(q[J[:, 1]] - q[J[:, 0]], q[J[:, 2]] - q[J[:, 0]]); I = I if (t * nn[J[:, 0]]).sum() > 0 else [I[i + j] for i in range(0, len(I), 3) for j in (0, 2, 1)]; m.add(q, nn, rgb(col), I, 0, gloss)
                if cap: [m.add(P[i], [(1.0 if i else -1.0, 0, 0)] * b, rgb(col), [v for j in range(1, b - 1) for v in (0, j, j + 1, 0, j + 1, j)], 0, gloss) for i in (0, -1)]
            ring = lambda k, top, bow=.05: [(w * k * .95, h0), (w * k, sill), (w * k, .68), (w * k * .985, belt - .10), (w * k * .93, top - .02), (w * k * .5, top + bow), (0.0, top + bow * 1.15)]
            X = [(B, ring(.93, belt - .10, .02)), (B + .10, ring(.985, belt - .03)), (c1, ring(1, belt + .02)), (0, ring(1, belt + .02)), (c0, ring(1, belt + .02)), (F - .5, ring(.99, belt - .06)), (F - .08, ring(.965, belt - .13, .02)), (F, ring(.92, belt - .18, .0))]
            m.paint(lambda: loft(X if not far else [X[i] for i in (0, 2, 4, 7)], '#ffffff', .42))
            gh = lambda k, y, t=.0: [(w * k, belt), (w * (k - .045), belt + (y - belt) * .5), (w * (k - .09), y - .05), (w * (k - .20), y + t), (w * .35, y + t + .03), (0.0, y + t + .035)]
            r0, r1 = roof - .02, roof; G = [(c1 - (.05 if wagon else .02), gh(.90, belt + .05)), (g1, gh(.90, r0)), ((g0 + g1) / 2, gh(.90, r1)), (g0, gh(.90, r0)), (c0 + .02, gh(.90, belt + .05))]; loft(G, '#20292f', .75, False)
            m.paint(lambda: loft([(g1 - .10, [(w * .82, roof - .06), (w * .72, roof + .015), (w * .35, roof + .05), (0.0, roof + .055)]), ((g0 + g1) / 2, [(w * .825, roof - .05), (w * .72, roof + .03), (w * .35, roof + .06), (0.0, roof + .065)]), (g0 + .10, [(w * .82, roof - .06), (w * .72, roof + .015), (w * .35, roof + .05), (0.0, roof + .055)])], '#ffffff', .42))
            def post(x0, y0, x1, y1, t=.07): [m.quad((x0 - t, y0, s * w * .915), (x0 + t, y0, s * w * .915), (x1 + t, y1, s * w * .83), (x1 - t, y1, s * w * .83), '#ffffff', 0, .4, both=True) for s in (-1, 1)]
            m.paint(lambda: [post(*p) for p in ((c1 + .02, belt, g1, roof - .06, .10), ((g0 + g1) / 2 - .1, belt, (g0 + g1) / 2 - .1, roof - .06, .05), (c0 - .02, belt, g0, roof - .06, .05), *(((g1 * .55 + g0 * .45 - .9, belt, g1 * .55 + g0 * .45 - .9, roof - .06, .06),) if wagon else ()))])
            wx = (B + .92 + .06 * boot, F - .92)
            for x in wx:
                for s in (-1, 1): m.lathe(x, .36, s * (w + .004), [(.43, -.05), (.43, .012), (0, .014)], 9 if far else 20, '#141517', axis=(0, 0, s)); m.lathe(x, .33, s * (w - .10), [(.33, -.10), (.335, .10), (.30, .125), (.21, .13)], 9 if far else 20, '#1b1b1c', axis=(0, 0, s)); m.lathe(x, .33, s * (w - .10), [(.21, .13), (.16, .10), (.07, .15), (0, .16)], 7 if far else 14, chrome, 0, .6, axis=(0, 0, s))
            for e, x in ((1, F), (-1, B)): m.box(x + e * .05, .36, 0, .16, .15, W * .97, chrome, gloss=.6); far or [m.box(x - e * .22, .36, s * W * .47, .5, .15, .07, chrome, gloss=.6) for s in (-1, 1)]
            m.quad((F + .012, .50, -w * .62), (F + .012, .50, w * .62), (F + .012, .70, w * .62), (F + .012, .70, -w * .62), '#3a3f43', 0, .4, both=True); far or [m.box(F + .015, .53 + .045 * i, 0, .02, .012, w * 1.22, chrome) for i in range(4)]
            for s in (-1, 1):
                [m.lathe(F, .60, s * (w * .76 + e), [(.095, -.02), (.09, .03), (0, .045)], 8 if far else 12, '#e9e6da', 0, .7, axis=(1, 0, 0)) for e in ((-.09, .10) if n != 'c' else (0,))]; m.box(B - .005, .52, s * w * .70, .03, .16, w * .42, '#8a1c18', gloss=.5); far or m.box(B - .02, .57, s * w * .52, .02, .06, .12, '#e8e2d4')
                far or [m.box(0, .60, s * (w + .004), L * .90, .035, .012, chrome), m.box(0, belt - .03, s * (w * .955), L * .62, .03, .03, chrome)]; far or [m.quad((x - .008, .36, s * (w + .006)), (x + .008, .36, s * (w + .006)), (x + .008, belt - .08, s * (w + .002)), (x - .008, belt - .08, s * (w + .002)), '#22262a', both=True) for x in ((c0 - .12, (g0 + g1) / 2 - .15) + ((g1 + .1,) if n != 'b' else ()))]; far or m.box((g0 + g1) / 2 + .05, .74, s * (w + .02), .16, .03, .03, chrome)
                far or m.box(c0 - .22, belt + .06, s * (w * .98), .10, .11, .16, chrome)
            if snow:
                S = '#dbe3ee'; slab = lambda x0, x1, k, y, h: loft([(x0, [(w * k * .9, y - .02), (w * k * .6, y + h * .25), (0.0, y + h * .3)]), (x0 + .10, [(w * k, y - .02), (w * k * .9, y + h * .75), (w * k * .5, y + h), (0.0, y + h * 1.05)][:3]), ((x0 + x1) / 2, [(w * k, y), (w * k * .9, y + h), (0.0, y + h * 1.12)]), (x1 - .10, [(w * k, y - .02), (w * k * .9, y + h * .75), (0.0, y + h)]), (x1, [(w * k * .9, y - .02), (w * k * .6, y + h * .25), (0.0, y + h * .3)])], S, 0, False)
                slab(g1 - .02, g0 + .02, .78, roof + .05, .11); slab(c0 + .10, F - .12, .86, belt - .02, .09); boot > .5 and slab(B + .10, c1 - .06, .84, belt - .02, .10)
            return m
auto('a', 5.4, 1.98, 1.50, 1.05, 1.40, 1); auto('b', 5.0, 1.90, 1.62, .95, 1.33, 2); auto('c', 5.35, 1.96, 1.45, .12, 1.45, 3, wagon=True); auto('d', 4.35, 1.72, 1.15, .75, 1.42, 4)

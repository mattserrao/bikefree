"""The Salar de Uyuni's second kit (models/andes/salar.json), beside andes.py's uyuni.json, which it leaves as it is. [route polish, 18 Dec 2026]

  Colchani     an_casasal (a house of salt blocks, tin roof held down with stones), an_casamural (its street wall painted), an_tienda (two shops), an_patio (a yard), an_taller (a salt mill's yard: open shed, heap, sacks, drying trays),
               an_mercado (a salt arcade of craft stalls), an_llamota (a llama of salt blocks, 5 m), an_tapial (14 m of adobe yard wall and its gate)
  the pampa    an_corral (a herder's stone pen, round hut and llamas), an_calvario (a wayside chapel and crosses), an_chatarra (a lorry's hulk)
  the shore    an_acopio (a loading yard: great heaps, loader, workers), an_palacio (a two-storey salt hotel with straw cones), an_letras (SALAR in salt)
  the salt     an_salineros (a raking crew), an_cantera (a pit where blocks are cut), an_fotos (tourists and a toy dinosaur), an_ojos (the salt's "eyes":
               springs that stay open), an_isla (an island of coral rock and giant cacti), an_cardones (three cacti on a rock), an_campamento (cyclists'
               tents), an_jeeps (a tour's three 4x4s), an_picnic (lunch at a salt table), an_tunupa (the volcano, small, placed far off and scaled up)

    python3 tools/blender/andes/salar.py      (a Python with the Blender module: pip install bpy)
"""
import math, random
from andes import K, SALT, SALT_D, SALT_S, ADOBE, ADOBE_D, WOOD, WOOD_D, ZINC, RUST, THATCH, AGUAYO, DARK, GLASS, WHITE, arch, bar, bx, camelid, cyl, dome, gable, hip, quad2, saltwall, seg, tyre, window

BLUE, TEAL = '#2f6f9a', '#3f8a86'


def tone(c, k):
    v = [max(0, min(255, round(int(c[i:i + 2], 16) * k))) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(v)


def blocks(M, x0, x1, y0, y1, z0, z1, lod, R, bw=1.15, bh=.55):
    """A wall or pile of cut salt: near, every block its own tone (with the brown band of a rainy year); far, one box."""
    if lod == 2: bx(M, x0, x1, y0, y1, z0, z1, SALT_D, skip=('b',)); return
    C = ['#f1eee6', '#e9e4d9', '#dcd5c7', '#efebe2', '#d2c8b6', '#e4ddcf']; k = 1 if lod == 0 else 2; rows = max(1, round((z1 - z0) / bh / k))
    for r in range(rows):
        a, b = z0 + (z1 - z0) * r / rows, z0 + (z1 - z0) * (r + 1) / rows; o = (r % 2) * .5
        for ax, u0, u1, f in (('x', x0, x1, y1), ('x', x0, x1, y0), ('y', y0, y1, x1), ('y', y0, y1, x0)):
            n = max(1, round((u1 - u0) / bw / k)); cuts = [u0] + [u0 + (u1 - u0) * (i + o) / n for i in range(1 - int(o > 0), n) if (i + o) / n > .02] + [u1]
            for p, q in zip(cuts, cuts[1:]):
                c = R.choice(C); hi = f in (y1, x1) and f == (y1 if ax == 'x' else x1)
                P = [(p, f, a), (q, f, a), (q, f, b), (p, f, b)] if ax == 'x' else [(f, p, a), (f, q, a), (f, q, b), (f, p, b)]
                M.face(P if (ax == 'x') != hi else P[::-1], c)
    bx(M, x0, x1, y0, y1, z1 - .01, z1, SALT, skip=('b', 's', 'n', 'e', 'w'))


def mudwall(M, x0, x1, y0, y1, z0, z1, lod, R, col=ADOBE, n=None):
    """An adobe wall, its long faces in worn patches: damp at the foot, washed at the top."""
    if lod == 2: bx(M, x0, x1, y0, y1, z0, z1, col, skip=('b',)); return
    bx(M, x0, x1, y0, y1, z0, z1, col, skip=('b', 's', 'n')); n = n or max(1, round((x1 - x0) / 1.5)); Z = [z0, z0 + (z1 - z0) * .3, z0 + (z1 - z0) * .75, z1]
    for i in range(n):
        for j in range(3):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; c = tone(col, (.8, 1, 1.1)[j] * R.uniform(.92, 1.07))
            M.quad((b, y1, Z[j]), (a, y1, Z[j]), (a, y1, Z[j + 1]), (b, y1, Z[j + 1]), c); M.quad((a, y0, Z[j]), (b, y0, Z[j]), (b, y0, Z[j + 1]), (a, y0, Z[j + 1]), c)


def heap(M, x, y, r, h, lod, R, col='#f7f5ef', n=None, deep=.05):
    """A heap of raked salt: not a clean cone, its foot ragged and its sides in two tones."""
    n = n or seg(lod, 13, 9, 6); P = [(math.cos(k / n * math.tau), math.sin(k / n * math.tau), R.uniform(.88, 1.1)) for k in range(n)]; L = [(1 + deep / h * .8, -deep / h), (.72, .34), (.34, .78), (0, 1)] if lod < 2 else [(1 + deep / h * .8, -deep / h), (.4, .7), (0, 1)]
    for (a, za), (b, zb) in zip(L, L[1:]):
        for k in range(n):
            (c, s, w), (c2, s2, w2) = P[k], P[(k + 1) % n]; t = tone(col, R.uniform(.93, 1.02)); A, B = (x + c * r * a * w, y + s * r * a * w, za * h), (x + c2 * r * a * w2, y + s2 * r * a * w2, za * h)
            if b: M.quad(A, B, (x + c2 * r * b * w2, y + s2 * r * b * w2, zb * h), (x + c * r * b * w, y + s * r * b * w, zb * h), t)
            else: M.face([A, B, (x, y, h)], t)


def person(M, x, y, a, lod, top, legs='#3a4658', pose='stand', hat='#8a6a48', skin='#a8704e', s=1.0, z=0.0):
    """A figure 1.7 m tall facing heading a: stand, up (arms up), rake (leaning on a tool), lie (on the ground with a camera)."""
    ca, sa = math.cos(a), math.sin(a); T = lambda u, v, w: (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s, z + w * s); n = 5 if lod == 0 else 4
    if lod == 2: bar(M, T(0, 0, 0), T(0, 0, .8), .13, legs, 3); bar(M, T(0, 0, .8), T(0, 0, 1.65), .19, top, 3); return
    if pose == 'lie':
        bar(M, T(0, -1.1, .12), T(0, -.2, .16), .12, legs, n); bar(M, T(0, -.2, .18), T(0, .45, .3), .19, top, n); dome(M, *T(0, .62, .3), [(.06, 0), (.12, .08), (.11, .2), (0, .28)], hat, 6); bar(M, T(.18, .3, .25), T(.1, .85, .2), .05, top, 3); bar(M, T(-.18, .3, .25), T(-.1, .85, .2), .05, top, 3); bx(M, x + (-sa) * .9 - .07, x + (-sa) * .9 + .07, y + ca * .9 - .07, y + ca * .9 + .07, .1, .24, DARK); return
    for u in (-.1, .1): bar(M, T(u, 0, 0), T(u * .8, 0, .85), .075, legs, n)
    bar(M, T(0, 0, .8), T(0, .03, 1.42), .17, top, n + 1); bar(M, T(0, .03, 1.42), T(0, .03, 1.52), .06, skin, 4); dome(M, *T(0, .03, 1.48), [(.05, 0), (.11, .07), (.1, .18), (0, .26)], skin, 6); dome(M, *T(0, .03, 1.65), [(.2, 0), (.2, .02), (.1, .04), (.08, .12), (0, .14)], hat, 7)
    if pose == 'up': E = ((-.2, .55, .1, 2.0), (.2, -.55, .1, 2.0)); [bar(M, T(q[0], .02, 1.38), T(q[0] * 2.4, .05, 1.95), .05, top, 4) for q in E]
    elif pose == 'rake':
        for u in (-.19, .19): bar(M, T(u, .02, 1.35), T(u * .4, .45, 1.0), .05, top, 4)
        bar(M, T(0, .25, 1.35), T(0, .95, .05), .022, WOOD, 3); p, q = T(-.3, .95, .03), T(.3, .95, .03); bar(M, p, q, .04, RUST, 4)
    elif pose == 'out': [bar(M, T(u, .02, 1.36), T(u * 4, .1, 1.3), .05, top, 4) for u in (-.18, .18)]
    else: [bar(M, T(u, .02, 1.38), T(u * 1.35, .06, .85), .05, top, 4) for u in (-.19, .19)]


def jeep(M, x, y, a, lod, col, load='#2f6fa8'):
    """A tour's 4x4 with its roof load, heading a (0: +Y)."""
    ca, sa = math.cos(a), math.sin(a); T = lambda u, v, w: (x + u * ca - v * sa, y + u * sa + v * ca, w); w = .92; n = seg(lod, 12, 8, 6)
    low = [(-2.3, .5), (-2.35, 1.2), (1.05, 1.24), (2.2, 1.1), (2.34, .85), (2.34, .5)]; cab = [(-2.3, 1.2), (-2.12, 1.86), (.35, 1.92), (1.05, 1.24)]
    for S, c, ww in ((low, col, w), (cab, tone(col, 1.06), w - .07)):
        for s in (-1, 1): q = [T(s * ww, u, v) for u, v in S]; M.face(q if s < 0 else q[::-1], c)
        for k, ((p, q), (r, t)) in enumerate(zip(S, S[1:])): M.quad(T(ww, p, q), T(ww, r, t), T(-ww, r, t), T(-ww, p, q), GLASS if S is cab and k != 1 else c)
    for s in (-1, 1):
        for u0, u1 in ((-2.0, -1.3), (-1.2, -.35), (-.25, .5)):
            q = [T(s * (w - .06), u0, 1.3), T(s * (w - .06), u1 + (.18 if u1 > 0 else 0), 1.3), T(s * (w - .06), u1 - (.1 if u1 > 0 else 0), 1.78), T(s * (w - .06), u0 + (.08 if u0 < -1.9 else 0), 1.76)]; M.face(q if s < 0 else q[::-1], GLASS)
        if lod < 2: q = [T(s * (w + .015), -2.2, .5), T(s * (w + .015), 2.2, .5), T(s * (w + .015), 2.2, .72), T(s * (w + .015), -2.2, .72)]; M.face(q if s < 0 else q[::-1], '#4c5248')
        for v in (-1.42, 1.45):
            c0, c1 = T(s * (w - .12), v, .4), T(s * (w + .06), v, .4); bar(M, c0, c1, .41, '#211f1e', n)
            f = [(c1[0] + (-sa * math.cos(k / n * math.tau) * .24), c1[1] + (ca * math.cos(k / n * math.tau) * .24), .4 + math.sin(k / n * math.tau) * .24) for k in range(n)]; f2 = [(p[0] + ca * s * .01, p[1] + sa * s * .01, p[2]) for p in f]; M.face(f2 if s > 0 else f2[::-1], '#b9b6ae'); g = [(p[0] + ca * s * .004, p[1] + sa * s * .004, p[2]) for p in [(c1[0] - sa * math.cos(k / n * math.tau) * .41, c1[1] + ca * math.cos(k / n * math.tau) * .41, .4 + math.sin(k / n * math.tau) * .41) for k in range(n)]]; M.face(g if s > 0 else g[::-1], '#2a2826')
        bar(M, T(s * .66, 2.3, .88), T(s * .66, 2.37, .88), .12, '#f4efd8', 6)
    bar(M, T(-.85, 2.38, .6), T(.85, 2.38, .6), .1, DARK, 4)
    if lod < 2:
        for u, v, h, c in ((-.35, -1.5, .34, load), (.4, -1.35, .42, '#c8652c'), (-.3, -.6, .46, load), (.38, -.5, .3, '#4a5a3a'), (0, .05, .36, '#b3322c')): bar(M, T(u - .32, v, 1.92 + h / 2), T(u + .32, v, 1.92 + h / 2), h * .62, c, 6)
        bar(M, T(-.8, .3, 2.0), T(.8, .3, 2.0), .03, DARK, 3)
    else: bar(M, T(0, -1.7, 2.1), T(0, .2, 2.1), .5, load, 4)


def stoned(M, x0, x1, y0, y1, z, rise, lod, R, col=ZINC, over=.35):
    """A low tin roof along x in sheets of their own rust, stones and a tyre on it against the wind."""
    m = (y0 + y1) / 2; n = (max(2, round((x1 - x0) / 1.1)), 3, 1)[lod]; C = [col, tone(col, .9), tone(col, 1.08), '#96705a', tone(col, .97)]
    for s, ye in ((-1, y0 - over), (1, y1 + over)):
        for k in range(n):
            a, b = x0 - over + (x1 - x0 + 2 * over) * k / n, x0 - over + (x1 - x0 + 2 * over) * (k + 1) / n; quad2(M, (a, ye, z - .06), (b, ye, z - .06), (b, m, z + rise), (a, m, z + rise), R.choice(C))
    for x in (x0, x1): M.face([(x, y0, z), (x, y1, z), (x, m, z + rise)], ADOBE); M.face([(x, y1, z), (x, y0, z), (x, m, z + rise)], ADOBE)
    if lod < 2:
        for k in range(7 if lod == 0 else 3): s = R.choice((-1, 1)); t = R.uniform(.25, .85); x = R.uniform(x0, x1); y = m + s * (y1 - m) * t; h = z + rise * (1 - t); cyl(M, x, y, h - .05, h + .22, .2, R.choice(['#8f8674', '#a39a88']), 5, .12)


# -------------------------------------------------------------------------------------------------- Colchani
def casasal(lod):
    M = K.Mesh(f'casasal-{lod}'); R = random.Random(81); w, d, h = 4.6, 5.2, 2.7
    blocks(M, -w, w, -d, 0, -3.2, h, lod, R); stoned(M, -w, w, -d, 0, h, 1.0, lod, R)
    bx(M, -.5, .5, 0, .06, 0, 2.05, BLUE); bx(M, -.62, .62, 0, .04, 2.05, 2.25, WOOD_D)
    for x in (-2.9, 2.9): window(M, x, 0, 1.05, 1.0, .95, lod, None, BLUE)
    bx(M, w, w + 3.4, -.7, 0, -3.2, 1.2, ADOBE, skip=('b',)); blocks(M, -4.2, -1.4, .7, 1.2, -.2, .45, lod, R, .7, .3); blocks(M, 1.6, 3.4, .6, 1.5, -.2, .9, lod, R, .6, .3)
    if lod < 2: person(M, -2.5, .95, 0, lod, '#b3325a', '#4a3550', hat='#5a4030', s=.8, z=.1); cyl(M, 3.9, 1.0, 0, .75, .3, TEAL, 8)
    return M


def taller(lod):
    """A salt mill's yard: an open shed of adobe and poles, the heap that came by lorry, trays drying over fires, sacks ready to go."""
    M = K.Mesh(f'taller-{lod}'); R = random.Random(82); x0, x1 = -8, 5
    mudwall(M, x0, x1, -7, -6.6, -3.2, 3.2, lod, R); bx(M, x0, x0 + .4, -7, 0, -3.2, 3.0, ADOBE_D, skip=('b',)); mudwall(M, 1.2, x1, -.4, 0, -3.2, 2.8, lod, R, '#e2d9c6'); bx(M, x1 - .4, x1, -7, 0, -3.2, 3.0, ADOBE_D, skip=('b',)); bx(M, 1.2, 1.6, -6.6, 0, -3.2, 2.8, ADOBE, skip=('b',))
    bx(M, x0 + .1, 1.4, -6.9, -.1, -3.2, -.06, '#b99a78', skip=('b',))
    stoned(M, x0, x1, -7, 0, 3.0, .9, lod, R, '#a2a5a3', .5); [bar(M, (x, -.2, -.6), (x, -.2, 2.95), .11, WOOD, 5) for x in (-7.8, -4.8, -1.8)]
    bx(M, 2.4, 3.7, 0, .05, 0, 2.2, '#3f7a5a'); bx(M, 1.6, 4.6, 0, .08, 2.3, 2.75, '#f1ead8')
    if lod < 2: [bx(M, 1.85 + k * .5, 2.15 + k * .5, .08, .1, 2.42, 2.64, '#b3322c') for k in range(5)]
    heap(M, -4.6, -3.6, 2.3, 1.9, lod, R); heap(M, 8.4, -3.4, 2.9, 2.2, lod, R); heap(M, 9.8, .2, 1.6, 1.15, lod, R)
    for k in range(3): bx(M, -7.4 + k * 2.1, -5.7 + k * 2.1, 1.2, 2.6, .5, .62, '#5c524a'); bx(M, -7.3 + k * 2.1, -5.8 + k * 2.1, 1.3, 2.5, .62, .7, '#f6f3ec', skip=('b',)); bx(M, -7.4 + k * 2.1, -5.7 + k * 2.1, 1.25, 1.45, -.2, .5, ADOBE_D); bx(M, -7.4 + k * 2.1, -5.7 + k * 2.1, 2.35, 2.55, -.2, .5, ADOBE_D)
    for j in range((4, 4, 1)[lod]):                                                   # sacks of a kilo in bales, the yard's ready stack
        z = j * .36
        for i in range(4 - j): bar(M, (-.6 + i * .95 + j * .47, 1.3, z + .18), (-.6 + i * .95 + j * .47, 2.5, z + .18), .22 if lod < 2 else .5, R.choice(['#f4f1e6', '#e6e9ee', '#f1ebd6']), 6)
    if lod < 2: person(M, -5.2, 3.2, math.pi, lod, '#3f7fa8', hat='#e8dfc8'); person(M, 6.2, .4, -1.2, lod, '#c8652c', pose='rake', hat='#b3322c')
    return M


def mercado(lod):
    """The craft market: a long arcade of salt blocks, every bay a stall under its own awning."""
    M = K.Mesh(f'mercado-{lod}'); R = random.Random(83); n = 6; W = 3.1; L = n * W / 2
    blocks(M, -L, L, -4.2, -3.8, -3.2, 3.0, lod, R, 1.8, .6); stoned(M, -L, L, -4.2, -.4, 3.0, .75, lod, R, '#a7795c', .3)
    for k in range(n + 1): x = -L + k * W; blocks(M, x - .28, x + .28, -.7, -.15, -3.2, 3.0, lod, R, .6, .6)
    A = ['#c8285a', '#2f6fa8', '#e8a21f', '#2f8f6a', '#e2552a', '#7a3a8f']
    for k in range(n):
        x = -L + (k + .5) * W; a = W / 2 - .12; m = (4, 2, 1)[lod]
        for j in range(m): quad2(M, (x - a + 2 * a * j / m, 1.55, 2.05), (x - a + 2 * a * (j + 1) / m, 1.55, 2.05), (x - a + 2 * a * (j + 1) / m, -.2, 2.75), (x - a + 2 * a * j / m, -.2, 2.75), A[k] if j % 2 == 0 else '#f1ead8')
        for s in (-1, 1): bar(M, (x + s * a, 1.5, -.3), (x + s * a, 1.5, 2.07), .035, WOOD, 4)
        bx(M, x - a + .1, x + a - .1, .1, 1.0, -.2, .82, SALT_D, skip=('b',)); quad2(M, (x - a + .1, 1.02, .1), (x + a - .1, 1.02, .1), (x + a - .1, 1.02, .82), (x - a + .1, 1.02, .82), AGUAYO[(k + 2) % 6])
        if lod == 2: continue
        for j in range(4): u = x - a + .35 + j * .65; bx(M, u, u + .5, .25, .8, .82, .95 + R.random() * .3, (AGUAYO + ['#f6f3ec', '#f6f3ec'])[R.randrange(8)])
        for j in range(4): u = x - a + .25 + j * .66; quad2(M, (u, -.75, 1.0), (u + .55, -.75, 1.0), (u + .55, -.75, 2.4), (u, -.75, 2.4), AGUAYO[(j + k) % 6])
        if k % 2 == 0: person(M, x + .5, -.2, 0, lod, AGUAYO[(k + 1) % 6], '#5a3550', hat='#4a3426')
    if lod < 2: person(M, -3, 2.6, math.pi, lod, '#e8a21f', hat='#d8d2c4'); person(M, 3.6, 2.4, 2.7, lod, '#3a6fa0', hat='#2a2c2e'); person(M, 4.5, 2.7, 3.5, lod, '#c8322c', hat='#efe8d6')
    return M


def llamota(lod):
    """A llama of salt blocks on a plinth, tassels in its ears."""
    M = K.Mesh(f'llamota-{lod}'); R = random.Random(84); B = lambda *q: blocks(M, *q, lod, R, .55, .4)
    blocks(M, -2.2, 2.2, -1.5, 1.5, -.4, .5, lod, R); blocks(M, -1.8, 1.8, -1.1, 1.1, .5, .9, lod, R)
    for x in (-1.15, 1.0):
        for y in (-.62, .3): B(x - .05, x + .4, y, y + .36, .9, 2.4)
    B(-1.4, 1.6, -.75, .75, 2.3, 3.5); B(1.0, 1.7, -.42, .42, 3.4, 4.9); B(.95, 2.45, -.38, .38, 4.6, 5.3); B(-1.7, -1.35, -.2, .2, 2.9, 3.5)
    for y in (-.3, .3): bar(M, (1.15, y, 5.25), (1.0, y * 1.2, 5.85), .12, SALT, 4); cyl(M, 1.0, y * 1.4, 5.0, 5.3, .12, '#c8285a', 5, .05)
    for k in range(5 if lod < 2 else 1): x0, x1 = (-.7 + k * .3, -.4 + k * .3) if lod < 2 else (-.7, .8); bx(M, x0, x1, -.79, .79, 2.75, 3.54, AGUAYO[k])
    return M


def tapial(lod):
    """14 m of adobe yard wall: a gate of tin sheets, salt blocks patched in where it fell."""
    M = K.Mesh(f'tapial-{lod}'); R = random.Random(85)
    for a, b, h in ((-7, -4.6, 2.0), (-4.6, -2.2, 2.25), (1.6, 4.4, 2.2), (4.4, 5.6, 1.5), (5.6, 7, 1.95)): mudwall(M, a, b, -.42, 0, -1.0, h, lod, R)
    blocks(M, 4.4, 5.7, -.46, .04, -1.0, .75, lod, R, .6, .35); [bx(M, x - .28, x + .28, -.5, .1, -1, 2.7, ADOBE_D, skip=('b',)) for x in (-2.0, 1.4)]; bx(M, -2.4, 1.8, -.6, .2, 2.7, 2.9, '#a8603f')
    for k in range(5): bx(M, -1.72 + k * .57, -1.17 + k * .57, -.25, -.2, .05, 2.3, [BLUE, tone(BLUE, .88), tone(BLUE, 1.1)][k % 3])
    if lod < 2:
        bar(M, (3.2, .5, 0), (2.9, .08, 1.5), .04, WOOD, 4)
    return M


def mural(M, x0, x1, z0, z1, y, lod):
    """A painted wall: sky, the volcano, the white salt, a llama in front; flat colours a little proud of the plaster."""
    W, H = x1 - x0, z1 - z0; F = lambda P, c, e: M.face([(x1 - u * W, y + (e - .01) * 2, z0 + v * H) for u, v in P], c)
    F([(0, 0), (1, 0), (1, 1), (0, 1)], '#5aa6c8', .02); F([(0, 0), (1, 0), (1, .34), (0, .34)], '#f4f1e8', .03); F([(.08, .34), (.62, .34), (.4, .82), (.3, .82)], '#b05a3c', .03); F([(.27, .68), (.43, .68), (.4, .82), (.3, .82)], '#f4f1e8', .04)
    F([(.8 + .075 * math.cos(k * .785), .78 + .14 * math.sin(k * .785)) for k in range(8)], '#f2c12e', .03)
    if lod < 2:
        for k, c in enumerate(AGUAYO): F([(k / 6, 0), ((k + 1) / 6, 0), ((k + 1) / 6, .08), (k / 6, .08)], c, .04)
        for P in ([(.6, .3), (.8, .3), (.8, .5), (.6, .5)], [(.6, .12), (.635, .12), (.635, .32), (.6, .32)], [(.765, .12), (.8, .12), (.8, .32), (.765, .32)], [(.765, .45), (.81, .45), (.81, .74), (.765, .74)], [(.765, .66), (.88, .66), (.88, .75), (.765, .75)]): F(P, '#6a4030', .05)
        F([(.64, .36), (.74, .36), (.74, .52), (.64, .52)], '#c8285a', .06)


def casamural(lod):
    """A plastered house of two rooms, its street wall painted from end to end, the shop's door open."""
    M = K.Mesh(f'casamural-{lod}'); R = random.Random(101); w, d, h = 5.4, 5, 3.0
    mudwall(M, -w, w, -d, 0, -3.2, h, lod, R, '#d9c7a6'); stoned(M, -w, w, -d, 0, h, 1.0, lod, R, '#a9664a'); mural(M, -w + .3, 1.6, .5, 2.8, 0, lod)
    bx(M, 2.3, 3.5, 0, .05, 0, 2.15, '#33261f'); bx(M, 3.5, 4.1, 0, .6, 0, 2.15, '#2f7a5a'); bx(M, 2.1, 3.7, 0, .07, 2.15, 2.4, '#2f7a5a'); quad2(M, (1.9, 1.5, 2.3), (4.9, 1.5, 2.3), (4.9, 0, 2.75), (1.9, 0, 2.75), '#e2552a'); [bar(M, (x, 1.45, -1), (x, 1.45, 2.3), .04, WOOD, 4) for x in (2.0, 4.8)]
    bx(M, -w - .05, w + .05, 0, .05, -.1, .45, '#a8603f')
    if lod < 2: [bx(M, 4.2 + (k % 2) * .05, 4.95, .3, 1.0, k * .32, k * .32 + .3, ['#c8322c', '#e8c23a', '#2f6fa8'][k]) for k in range(3)]; person(M, 1.5, 1.0, .3, lod, '#2f8f6a', '#4a3550', hat='#4a3426'); bx(M, -4.4, -2.2, .4, .85, .38, .46, WOOD); [bx(M, x, x + .12, .4, .85, -.3, .38, WOOD_D) for x in (-4.3, -2.45)]
    return M


def tienda(lod):
    """Two shops under one roof: salt block below, a painted front, sacks and salt llamas set out on the step."""
    M = K.Mesh(f'tienda-{lod}'); R = random.Random(102); w, d, h = 6.2, 5.5, 3.1
    blocks(M, -w, w, -d, 0, -3.2, h, lod, R, 1.1, .5); bx(M, -w, w, -.3, .25, h, h + .95, '#2f8a9a'); bx(M, -w + .3, w - .3, .25, .28, h + .15, h + .8, '#f4eed8'); stoned(M, -w, w, -d, -.3, h, .7, lod, R)
    bx(M, -w - .2, w + .2, 0, 1.6, -3.2, .16, SALT_D, skip=('b',)); C = ['#c8322c', '#2f6fa8']
    for s in (-1, 1):
        x = s * 2.9; bx(M, x - 1.0, x + 1.0, 0, .05, .16, 2.4, '#30241e'); [bx(M, x + t * 1.45 - .42, x + t * 1.45 + .42, 0, .12, .16, 2.4, C[s > 0]) for t in (-1, 1)]
        m = (6, 3, 1)[lod]; [quad2(M, (x - 2.2 + 4.4 * j / m, 1.5, 2.45), (x - 2.2 + 4.4 * (j + 1) / m, 1.5, 2.45), (x - 2.2 + 4.4 * (j + 1) / m, 0, 2.95), (x - 2.2 + 4.4 * j / m, 0, 2.95), C[s > 0] if j % 2 == 0 else '#f4eed8') for j in range(m)]
    if lod < 2:
        for k in range(9): u = 4.9 - k * 1.1; bx(M, u - .3, u + .3, .28, .31, h + .28, h + .66, ['#c8322c', '#30343a'][k % 2])
        for x in (-5.4, 0, 5.2): bar(M, (x, .7, .16), (x, .7, .75), .26, '#f4f1e6', 6); bar(M, (x + .5, 1.0, .16), (x + .5, 1.0, .65), .24, '#e6e2d2', 6)
        camelid(M, -.7, 1.1, 1.2, .42, '#f4f1ea', 1); person(M, 1.4, 1.0, .2, lod, '#7a3a8f', '#4a3550', hat='#4a3426'); person(M, -3.4, 2.6, math.pi, lod, '#e8a21f', hat='#efe8d6')
    return M


def patio(lod):
    """A yard open to the street: low salt wall, a clay oven, washing on the line, a heap, a cargo tricycle, two rooms behind."""
    M = K.Mesh(f'patio-{lod}'); R = random.Random(103)
    for a, b in ((-8, -2.2), (1.2, 8)): blocks(M, a, b, -.45, 0, -4.4, 1.0, lod, R, .8, .4)
    bx(M, -8, 8, -10.9, -.12, -4.6, -.04, '#c9a27a', skip=('b',)); mudwall(M, -8, 0, -11, -6.8, -4.8, 2.7, lod, R); stoned(M, -8, 0, -11, -6.8, 2.7, .8, lod, R); bx(M, -5.2, -4.2, -6.8, -6.74, 0, 2.0, TEAL); window(M, -2.2, -6.8, 1.0, .9, .9, lod, None, TEAL)
    blocks(M, 2, 8, -11, -7.2, -4.8, 2.4, lod, R); stoned(M, 2, 8, -11, -7.2, 2.4, .8, lod, R, '#a7795c'); bx(M, 4.4, 5.5, -7.2, -7.14, 0, 1.95, '#c8652c')
    dome(M, 5.8, -3.4, 0, [(1.15, 0), (1.1, .5), (.75, 1.0), (0, 1.25)], '#a8603f', seg(lod, 10, 7, 5)); bx(M, 5.5, 6.1, -2.4, -2.28, .05, .6, '#241a16'); heap(M, -5.6, -3, 1.6, 1.3, lod, R)
    for x in (-2.6, 3.4): bar(M, (x, -4.6, 0), (x, -4.6, 2.2), .05, WOOD, 4)
    for k in range(6 if lod < 2 else 3): x = -2.4 + k * .95; quad2(M, (x, -4.6, 1.15 + (k % 3) * .12), (x + .75, -4.6, 1.1 + (k % 3) * .12), (x + .75, -4.6, 2.1), (x, -4.6, 2.1), (AGUAYO + ['#f4f1ea'])[k * 3 % 7])
    if lod < 2:
        person(M, 2.2, -4.8, -.4, lod, '#c8285a', '#4a3550', hat='#4a3426'); x, y = -1.2, -2.0; bx(M, x - .6, x + .6, y, y + 1.1, .55, .95, '#2f6fa8'); [bar(M, (x + t - .04, y + .5, .36), (x + t + .04, y + .5, .36), .36, '#2c2a28', 10) for t in (-.66, .66)]; bar(M, (x - .03, y - 1.3, .36), (x + .03, y - 1.3, .36), .36, '#2c2a28', 10); bar(M, (x, y, .6), (x, y - 1.2, .75), .04, '#c8322c', 4); bx(M, x - .12, x + .12, y - 1.1, y - .8, .95, 1.03, DARK)
    return M



# -------------------------------------------------------------------------------------------------- the pampa
def ring(M, cx, cy, r, h, t, n, gap, lod, R, cols):
    for k in range(n):
        a, b = k / n * math.tau, (k + 1) / n * math.tau
        if gap[0] < (a + b) / 2 < gap[1]: continue
        q = h * R.uniform(.82, 1.12); p = lambda g, rr, z: (cx + math.cos(g) * rr, cy + math.sin(g) * rr, z); c = R.choice(cols)
        M.quad(p(a, r, -.7), p(b, r, -.7), p(b, r, q), p(a, r, q), c); M.quad(p(b, r - t, -.7), p(a, r - t, -.7), p(a, r - t, q), p(b, r - t, q), tone(c, .9)); M.quad(p(a, r, q), p(b, r, q), p(b, r - t, q), p(a, r - t, q), tone(c, 1.1))
        if lod == 0: M.quad(p(a, r, -.7), p(a, r - t, -.7), p(a, r - t, q), p(a, r, q), c); M.quad(p(b, r - t, -.7), p(b, r, -.7), p(b, r, q), p(b, r - t, q), c); s = R.uniform(.2, .7) * q; M.quad(p(a + .02, r + .02, s), p(b - .02, r + .02, s), p(b - .03, r + .02, s + .22), p(a + .03, r + .02, s + .22), tone(c, 1.16))


def corral(lod):
    M = K.Mesh(f'corral-{lod}'); R = random.Random(86); C = ['#8f8370', '#a39682', '#7f7464', '#b0a48e']
    ring(M, 0, 0, 8, 1.15, .5, seg(lod, 30, 22, 12), (1.3, 1.75), lod, R, C); ring(M, -12.5, -1, 2.6, 2.1, .5, seg(lod, 16, 10, 7), (1.35, 1.8), lod, R, [ADOBE, ADOBE_D, '#c49a72'])
    n = seg(lod, 14, 9, 6); dome(M, -12.5, -1, 2.0, [(3.1, 0), (2.5, .7), (1.5, 1.5), (.4, 2.15), (0, 2.3)], THATCH, n); mudwall(M, -19.5, -15.4, -3, .4, -.7, 2.1, lod, R); stoned(M, -19.5, -15.4, -3, .4, 2.1, .7, lod, R)
    bx(M, -17.9, -17.1, .4, .46, 0, 1.75, BLUE); cols = ['#ece4d4', '#8a5a3a', '#d8c3a0', '#5c4030', '#f1ebdf', '#b98a5c', '#e6d6bb', '#ece4d4']
    for k in range((6, 5, 4)[lod]):
        x, y = (R.uniform(-5, 5), R.uniform(-5, 5)) if k < 5 else (R.uniform(-4, 6), R.uniform(9.5, 12)); camelid(M, x, y, R.uniform(0, 6.28), R.uniform(.85, 1.05), cols[k % 8], 2 if lod or k % 3 else 1, k % 4 == 1, AGUAYO if k % 3 == 0 else None)
    if lod < 2: person(M, -8.8, 6.2, -.9, lod, '#b3325a', '#3a2a40', hat='#4a3426')
    return M


def calvario(lod):
    """A wayside chapel no bigger than a room, whitewashed, crosses with ribbons, cairns round it."""
    M = K.Mesh(f'calvario-{lod}'); R = random.Random(87); blocks(M, -2.6, 2.6, -4.4, .6, -.8, .3, lod, R, 1, .35); mudwall(M, -1.7, 1.7, -3.6, 0, .3, 2.9, lod, R, '#efe6d2'); gable(M, -1.7, 1.7, -3.6, 0, 2.9, 1.1, .25, '#a8603f', '#efe6d2')
    bx(M, -1.9, 1.9, 0, .5, .3, 3.1, '#f4eee0'); bx(M, -.75, .75, 0, .5, 3.1, 4.6, '#f4eee0'); M.face([(.9, .5, 4.6), (-.9, .5, 4.6), (0, .5, 5.4)], BLUE); quad2(M, (-.9, 0, 4.6), (-.9, .5, 4.6), (0, .5, 5.4), (0, 0, 5.4), BLUE); quad2(M, (.9, .5, 4.6), (.9, 0, 4.6), (0, 0, 5.4), (0, .5, 5.4), BLUE); arch(M, 0, .5, .3, 1.1, 2.0, '#5a3d28', lod, .05, BLUE); bx(M, -.3, .3, .5, .53, 3.5, 4.2, '#4a3a2a'); bar(M, (0, .25, 5.3), (0, .25, 6.2), .05, DARK, 4); bar(M, (-.28, .25, 5.9), (.28, .25, 5.9), .05, DARK, 4)
    for x, y, h in ((-4.6, -1, 2.6), (-5.6, .2, 2.0), (4.3, -.6, 2.9)):
        bar(M, (x, y, -.5), (x, y, h), .08, WOOD_D, 4); bar(M, (x - .65, y, h * .72), (x + .65, y, h * .72), .07, WOOD_D, 4)
        for j in range(3 if lod < 2 else 0): c = AGUAYO[j * 2]; quad2(M, (x - .5 + j * .4, y + .1, h * .72), (x - .25 + j * .4, y + .1, h * .72), (x - .1 + j * .4, y + .5, h * .4), (x - .35 + j * .4, y + .4, h * .36), c)
    for x, y, r in ((-5.2, 2.4, .9), (4.8, 1.8, .7), (6.2, .2, 1.0)):
        for j in range((5, 3, 1)[lod]): cyl(M, x + R.uniform(-.1, .1), y, j * r * .3 - .3, j * r * .3 + r * .3, r * (1 - j * .18), R.choice(['#9a9284', '#857c6f', '#aaa294']), 6, r * (.88 - j * .18))
    return M


def chatarra(lod):
    """An old lorry left to rust on its axles, the bed full of sand, a tyre heap: on the salt road nothing is ever hauled away."""
    M = K.Mesh(f'chatarra-{lod}'); R = random.Random(88); C = ['#9a4f32', '#7f4330', '#b0623c', '#86584a', '#a8744e']; w = 1.2
    bx(M, -.5, .5, -4.4, 3.2, .45, .7, '#5a3a2c'); bx(M, -w, w, -4.5, 1.2, .7, .84, C[1])
    for s in (-1, 1):
        for k in range(6): a = -4.5 + k * .95; q = .95 + (R.uniform(.3, .8) if k != 3 else .1); bx(M, *sorted((s * 1.15, s * w)), a, a + .9, .84, q + .3, R.choice(C))
    P = [(1.6, .6), (1.6, 2.5), (2.5, 2.5), (2.9, 1.7), (4.2, 1.5), (4.4, .6)]
    for s in (-1, 1): q = [(s * 1.05, y, z) for y, z in P]; M.face(q if s < 0 else q[::-1], '#5f8a94'); bx(M, *sorted((s * 1.05, s * 1.07)), 1.85, 2.5, 1.7, 2.3, '#2c2624')
    for k, ((a, b), (c, d)) in enumerate(zip(P, P[1:])): M.quad((1.05, a, b), (1.05, c, d), (-1.05, c, d), (-1.05, a, b), '#2c2624' if k == 2 else ['#6d7f80', '#8a5a42'][k % 2])
    for x, y in ((-.95, -3.2), (.95, -3.2), (.95, 3.1)): cyl(M, x, y, 0, .45, .34, '#4a342a', seg(lod, 8, 6, 4))
    heap(M, 0, -2.2, 1.1, .5 + .9, lod, R, '#c9ad80')
    for k in range((5, 3, 0)[lod]): a = k * .25; cyl(M, 2.9 + a, -2.6 + (k % 2) * .5, k * .22, k * .22 + .24, .5, '#262322', 9)
    return M


# -------------------------------------------------------------------------------------------------- the shore
def acopio(lod):
    """Where the lorries tip and load: two great heaps with the loader's bites, a low wall of sacks, workers."""
    M = K.Mesh(f'acopio-{lod}'); R = random.Random(89); heap(M, -9, -6, 7.2, 5.2, lod, R, n=seg(lod, 18, 12, 7), deep=2.4); heap(M, 2.5, -8, 6.0, 4.2, lod, R, n=seg(lod, 16, 11, 7), deep=2.4); heap(M, 10.5, -5, 4.4, 2.9, lod, R, deep=2.2); heap(M, -2.5, -1.2, 2.2, 1.1, lod, R)
    # the loader
    x, y = 8, 2.6; bx(M, x - 2.6, x + .6, y - 1, y + 1, .9, 1.9, '#e0a020'); bx(M, x - 1.2, x + .4, y - .8, y + .8, 1.9, 3.3, '#3a3f42'); bx(M, x - 1.3, x + .5, y - .9, y + .9, 3.3, 3.42, '#e0a020')
    for sx in (-1.9, .9):
        for s in (-1, 1): tyre2(M, x + sx, y + s * 1.05, .75, .35, lod)
    for s in (-1, 1): bar(M, (x + .4, y + s * .7, 1.6), (x + 2.7, y + s * .7, .8), .12, '#b57f18', 4)
    bx(M, x + 2.5, x + 3.7, y - 1.3, y + 1.3, .25, .4, '#4a4f52'); bx(M, x + 2.5, x + 2.65, y - 1.3, y + 1.3, .25, 1.2, '#4a4f52'); heap(M, x + 3.2, y, .9, 1.1, max(1, lod), R)
    for j in range((3, 3, 1)[lod]):
        for i in range(9): bar(M, (-17 + i * .95, 1.0, .2 + j * .4), (-17 + i * .95, 2.2, .2 + j * .4), .24 if lod < 2 else .55, R.choice(['#f4f1e6', '#e6e2d2', '#dfe4ea']), 6 if lod == 0 else 4)
    if lod < 2: person(M, -6.5, 1.4, 2.6, lod, '#c8652c', pose='rake'); person(M, -4.6, 2.4, 3.6, lod, '#2f6f9a', hat='#e8dfc8'); person(M, -13, 3.2, math.pi, lod, '#e8a21f', hat='#b3322c')
    return M


def tyre2(M, x, y, r, w, lod): n = seg(lod, 12, 8, 6); bar(M, (x, y - w / 2, r), (x, y + w / 2, r), r, '#25221f', n); bar(M, (x, y - w / 2 - .02, r), (x, y + w / 2 + .02, r), r * .5, '#d8a030', 6); [M.face([(x + math.cos(k / n * math.tau) * r * e, y + s * (w / 2 + (.02 if e < 1 else 0)), r + math.sin(k / n * math.tau) * r * e) for k in range(n)][::-s], c) for s in (-1, 1) for e, c in ((1, '#25221f'), (.5, '#d8a030'))]


def cone(M, x, y, z, r, h, lod, R):
    """A straw roof in courses."""
    n = seg(lod, 18, 11, 7); C = ['#b39a5c', '#a58b50', '#c2a968']; L = [(1.0, 0), (.7, .3), (.38, .64), (0, 1)] if lod < 2 else [(1, 0), (0, 1)]
    for k, ((a, p), (b, q)) in enumerate(zip(L, L[1:])): cyl(M, x, y, z + p * h - (.12 if k and lod == 0 else 0), z + q * h, r * a * (1.04 if k and lod == 0 else 1), C[k], n, r * b)


def palacio(lod):
    """A salt hotel: two wings of salt blocks on either side of a round hall, towers at the ends, every one under its straw cone."""
    M = K.Mesh(f'palacio-{lod}'); R = random.Random(90); C = ['#ece6da', '#e2dacb', '#f1ede4', '#d8cfbd']
    def drum(x, y, r, h):
        n = seg(lod, 16, 11, 7); rows = (5, 3, 1)[lod]
        for j in range(rows):
            for k in range(n): a, b = (k + (j % 2) * .5) / n * math.tau, (k + 1 + (j % 2) * .5) / n * math.tau; z0, z1 = -.8 + (h + .8) * j / rows, -.8 + (h + .8) * (j + 1) / rows; M.quad((x + math.cos(a) * r, y + math.sin(a) * r, z0), (x + math.cos(b) * r, y + math.sin(b) * r, z0), (x + math.cos(b) * r, y + math.sin(b) * r, z1), (x + math.cos(a) * r, y + math.sin(a) * r, z1), R.choice(C))
        cone(M, x, y, h - .25, r * 1.22, r * .95, lod, R)
    for s in (-1, 1):
        a, b = sorted((s * 5.5, s * 18)); blocks(M, a, b, -9, -1, -.8, 5.4, lod, R, 1.6, .7); gable(M, a, b, -9, -1, 5.4, 2.6, .8, '#b39a5c', '#e2dacb', along='x'); drum(s * 19.5, -4, 3.9, 6.0)
        for k in range(4):
            x = s * (7.2 + k * 2.9)
            for z in (.9, 3.5): window(M, x, -1, z, 1.15, 1.35, max(lod, 1), None, '#8f6f4a')
        if lod < 2: bx(M, a, b, -1, -.9, 2.75, 2.95, WOOD_D)
        for x in (s * 18.6, s * 20.4):
            for z in (1.0, 3.7): bx(M, x - .4, x + .4, -.25, -.05, z, z + 1.2, GLASS)
    drum(0, -4, 6.2, 7.0); blocks(M, -3.4, 3.4, 1.2, 4.4, -.6, 3.3, lod, R, 1, .5); hip(M, -3.4, 3.4, 1.2, 4.4, 3.3, 1.3, .6, '#b39a5c'); arch(M, 0, 4.4, 0, 2.2, 2.7, '#5a3a22', lod, .06, WOOD)
    for x in (-2.6, 2.6): window(M, x, 4.4, 1.0, .8, 1.3, lod, None, WOOD)
    for k in range(5 if lod < 2 else 0): a = math.pi * (.18 + k * .16); x, y = math.cos(a) * 6.28, -4 + math.sin(a) * 6.28; abs(x) > 3.6 or bar(M, (x, y, 4.4), (x, y, 6.0), .45, GLASS, 4)
    for x in (-8, 8): blocks(M, x - 2.5, x + 2.5, 5, 5.5, -.6, .6, lod, R)
    if lod < 2: jeep(M, -11, 4, 1.4, 1, '#e6e1d6'); jeep(M, 12, 4.4, -1.7, 1, '#8a2f2a'); person(M, 1.8, 6.4, .4, lod, '#e8a21f'); person(M, -1.4, 6.8, 2, lod, '#3a6fa0')
    return M


def letras(lod):
    """SALAR in letters of salt three metres tall on a plinth, a painted band round their feet."""
    M = K.Mesh(f'letras-{lod}'); R = random.Random(91); blocks(M, -8.6, 8.6, -1.0, 1.0, -.4, .6, lod, R, 1.1, .5)
    G = {'S': ['111', '100', '111', '001', '111'], 'A': ['010', '101', '111', '101', '101'], 'L': ['100', '100', '100', '100', '111'], 'R': ['110', '101', '110', '101', '101']}
    for i, ch in enumerate('SALAR'):
        x0 = 8.0 - i * 3.3 - .1                                       # (read from the front, +Y: the first letter on the viewer's left is at +X)
        for r, row in enumerate(G[ch]):
            z = .6 + (4 - r) * .72; c = 0
            while c < 3:
                if row[c] == '0': c += 1; continue
                e = c
                while e < 3 and row[e] == '1': e += 1
                blocks(M, x0 - e * .95, x0 - c * .95, -.42, .42, z, z + .72, lod, R, .95, .72); c = e
        bx(M, x0 - 2.85, x0, .43, .47, .62, .86, AGUAYO[i]) if lod < 2 else None
    if lod < 2: person(M, -1.6, 1.7, 0, lod, '#c8322c', pose='up'); person(M, 0, 1.8, 0, lod, '#e8a21f', pose='out', hat='#2a2c2e')
    return M


# -------------------------------------------------------------------------------------------------- the salt
def salineros(lod):
    """Three men raking the crust into cones, their bicycles lying by: the cut plots are darker and wet."""
    M = K.Mesh(f'salineros-{lod}'); R = random.Random(92)
    for x, y, r in ((-6, -2, 1.5), (-2.4, -4.4, 1.35), (1.6, -2.2, 1.55), (5.4, -4.2, 1.4), (8.6, -1.2, 1.3), (-9.4, -5, 1.45), (4.2, 1.4, .9)): heap(M, x, y, r, r * .86, lod, R)
    person(M, -4, .4, .5, lod, '#2f6f9a', pose='rake', hat='#e8dfc8'); person(M, 3.1, 1.9, -1.3, lod, '#b3322c', pose='rake', hat='#d8c8a0'); person(M, 6.9, .8, .3, lod, '#6f7a3a', pose='rake', hat='#3a3430')
    for k in range((7, 4, 0)[lod]): bx(M, -1.6 + (k % 4) * .5, -1.18 + (k % 4) * .5, 1.9 + (k // 4) * .5, 2.3 + (k // 4) * .5, 0, .34, R.choice(['#f1ebd6', '#e6e2d2']))
    if lod < 2:
        for y, c in ((3.3, '#b3322c'), (3.7, '#2f6f9a')): bar(M, (8.2, y, .35), (9.2, y, .35), .03, c, 3); bar(M, (8.45, y, .36), (8.75, y + .1, .8), .025, c, 3); bar(M, (9.2, y, .36), (9.05, y + .1, .85), .025, c, 3); bar(M, (8.45, y + .05, .7), (9.05, y + .08, .75), .025, c, 3); [bar(M, (x, y - .02, .34), (x, y + .02, .34), .34, '#3a3836', 10) for x in (8.2, 9.3)]
    return M


def cantera(lod):
    """Where the blocks come from: the crust lifted out in a chequer, the blocks stood on end to dry, a man with an axe."""
    M = K.Mesh(f'cantera-{lod}'); R = random.Random(93)
    for i in range(11):
        for j in range(4):
            if lod == 2 and (i + j) % 2: continue
            x, y = -7 + i * 1.15, -6 + j * 1.1
            if R.random() < .3: continue
            h = .34 * R.choice((1, 1, 2, 3)); C = R.choice(['#f1eee6', '#e4ddcf', '#d6ccb9']); bx(M, x, x + .85, y, y + .45, -.05, h, C, skip=('b',))
            if lod == 0: bx(M, x - .01, x + .86, y - .01, y + .46, h * .45, h * .56, '#b9a88c', skip=('b', 't'))
    blocks(M, 7.4, 10.4, -5.6, -4.4, -.05, 1.9, lod, R, .75, .38); blocks(M, 7.8, 10.0, -3.4, -2.4, -.05, 1.1, lod, R, .75, .38)
    person(M, -1.5, .5, 2.9, lod, '#c8652c', pose='rake', hat='#e8dfc8'); person(M, 6.2, -1.2, 1.4, lod, '#3f7a5a', hat='#3a3430'); return M


def fotos(lod):
    """The picture everybody takes out here: friends lined up far off, a toy dinosaur close to the lens, the photographer flat on the salt."""
    M = K.Mesh(f'fotos-{lod}'); jeep(M, -9, -1.5, .9, lod, '#b9bcb6'); jeep(M, 9.5, -2.5, -.7, lod, '#7d2f2a', '#3f7a5a')
    n = seg(lod, 8, 6, 4); G, g = '#4f9a3f', '#3f7f34'; x, y, s = 1.2, 1.0, 2.3                                       # the toy: an inflatable one, twice as tall as a man
    dome(M, x, y, .5 * s, [(.2 * s, 0), (.42 * s, .25 * s), (.45 * s, .6 * s), (.3 * s, 1.0 * s), (.18 * s, 1.2 * s), (0, 1.3 * s)], G, n); dome(M, x + .12 * s, y, 1.6 * s, [(.12 * s, 0), (.26 * s, .12 * s), (.24 * s, .34 * s), (0, .45 * s)], G, n); bar(M, (x + .2 * s, y, 1.83 * s), (x + .68 * s, y, 1.76 * s), .17 * s, G, 5); [bar(M, (x, y + t * s, .7 * s), (x + .05, y + t * 1.2 * s, 0), .13 * s, g, 5) for t in (-.25, .25)]; bar(M, (x - .3 * s, y, .7 * s), (x - 1.15 * s, y, .2), .2 * s, g, 5)
    if lod < 2: [bar(M, (x + .3 * s, y + t, 1.2 * s), (x + .62 * s, y + t, 1.12 * s), .05 * s, g, 3) for t in (-.4, .4)]; [cyl(M, x + (-.4 + k * .08) * s, y, (.8 + k * .24) * s, (1.0 + k * .24) * s, .1 * s, '#e8c23a', 4, 0) for k in range(4)]; [bar(M, (x + .3 * s, y + t * .5, 1.98 * s), (x + .34 * s, y + t * .62, 1.98 * s), .06 * s, WHITE, 5) for t in (-.4, .4)]
    for k, (u, c, p) in enumerate(((-5.2, '#c8322c', 'up'), (-4.0, '#e8a21f', 'out'), (-2.6, '#2f6fa8', 'up'), (4.0, '#7a3a8f', 'out'), (5.3, '#2f8f6a', 'up'))): person(M, u, 1.2 - (k % 2) * .6, 0, lod, c, pose=p, hat=['#2a2c2e', '#efe8d6', '#c8322c'][k % 3])
    person(M, 1.6, 4.6, math.pi, lod, '#e2552a', pose='lie', hat='#2a3f5a'); person(M, 3.6, 4.4, 2.2, lod, '#d8d2c4', '#5a4a3a', hat='#8a6a48'); return M


def ojos(lod):
    """Ojos de agua: holes in the crust where the brine below comes up cold and bubbling, rimmed with rust and ochre."""
    M = K.Mesh(f'ojos-{lod}'); R = random.Random(94); n = seg(lod, 22, 14, 8)
    for x, y, r in ((0, 0, 6.2), (9.6, -2.6, 3.2), (-8.6, 1.4, 2.4), (6.2, 3.4, 1.2), (13.4, .6, 1.1)):
        J = [R.uniform(.82, 1.16) for _ in range(n)]; P = lambda k, e, z: (x + math.cos(k / n * math.tau) * r * e * J[k % n], y + math.sin(k / n * math.tau) * r * .8 * e * J[k % n], z)
        for (e0, z0, _), (e1, z1, c) in zip((L := [(1.16, -.04, 0), (1.07, .13, '#f4f1ea'), (1.0, .14, '#e9d6b0'), (.955, .05, '#c07a45'), (.9, .045, '#9fd8d4'), (.7, .045, '#62b4c4')]), L[1:]):
            for k in range(n): M.quad(P(k, e0, z0), P(k + 1, e0, z0), P(k + 1, e1, z1), P(k, e1, z1), tone(c, R.uniform(.93, 1.06)))
        M.face([P(k, .7, .045) for k in range(n)], '#2f86a8')
        for k in range(int(r * 2) if lod == 0 else 0): a, d = R.uniform(0, 6.28), R.uniform(0, r * .4); cyl(M, x + math.cos(a) * d, y + math.sin(a) * d, .045, .1, .14, '#d8f0ee', 6, .05)
    return M


def cactus(M, x, y, z, h, lod, R, arms=None):
    """Trichocereus: a ribbed column as tall as a house, gold with spines where the sun comes through, some with arms."""
    n = (6, 4, 3)[lod]; C = ['#87864c', '#959057', '#767a45', '#8f844c']; r = .2 + h * .025
    def col(x, y, z0, h, r):
        c = R.choice(C); L = [(r * .85, 0), (r, h * .3), (r * .95, h * .85), (0, h)] if lod == 0 else [(r, 0), (r * .9, h * .88), (0, h)]
        for (a, p), (b, q) in zip(L, L[1:]):
            for k in range(n):
                u, v = k / n * math.tau, (k + 1) / n * math.tau; t = tone(c, 1.16 if k % 2 else .86); A, B = (x + math.cos(u) * a, y + math.sin(u) * a, z0 + p), (x + math.cos(v) * a, y + math.sin(v) * a, z0 + p)
                if b: M.quad(A, B, (x + math.cos(v) * b, y + math.sin(v) * b, z0 + q), (x + math.cos(u) * b, y + math.sin(u) * b, z0 + q), t)
                else: M.face([A, B, (x, y, z0 + q)], '#d8c070' if k % 2 else t)
    col(x, y, z - .3, h + .3, r)
    for _ in range(0 if lod == 2 else (R.choice((0, 0, 1, 2, 3)) if arms is None else arms)):
        a, e, t = R.uniform(0, 6.28), r + R.uniform(.35, .6), R.uniform(.35, .6); X, Y = x + math.cos(a) * e, y + math.sin(a) * e; bar(M, (x, y, z + h * t), (X, Y, z + h * t + .15), r * .6, '#82804a', 4); col(X, Y, z + h * t, h * R.uniform(.28, .5), r * .7)


def rock(M, x, y, z, r, R, lod, cols):
    """A lump of fossil coral: many-faced, pale on top, rust below."""
    n = (6, 4, 4)[lod]; L = [(1.0, -.5), (1.08, .12), (.8, .55), (.35, .82)]; J = [[R.uniform(.72, 1.2) for _ in range(n)] for _ in L]; P = lambda i, k: (x + math.cos((k + i * .4) / n * math.tau) * r * L[i][0] * J[i][k % n], y + math.sin((k + i * .4) / n * math.tau) * r * L[i][0] * J[i][k % n], z + L[i][1] * r)
    for i in range(len(L) - 1):
        for k in range(n): c = tone(R.choice(cols), (.78, .98, 1.14)[i]); M.face([P(i, k), P(i, k + 1), P(i + 1, k + 1)], c); M.face([P(i, k), P(i + 1, k + 1), P(i + 1, k)], tone(c, 1.07))
    M.face([P(len(L) - 1, k) for k in range(n)], tone(cols[0], 1.2))


CORAL = ['#a98462', '#b8946e', '#95705a', '#c2a37c', '#8c6a50']


def isla(lod):
    """An island in the salt: a hump of coral rock 150 m long, cactus all over it, a white beach line at its foot, a path and a herder's hut.
    Long side along X; the shore nearest the rider is +Y."""
    M = K.Mesh(f'isla-{lod}'); R = random.Random(95); A, B, H = 74, 30, 21; nx, ny = ((68, 32), (24, 12), (13, 8))[lod]
    hump = lambda u, v: max(0, 1 - u * u - v * v)
    wob = lambda x, y: math.sin(x * .13 + 1.2) * math.cos(y * .19) * .5 + math.sin(x * .31 + y * .23) * .28 + math.sin(x * .07 - y * .11 + 2) * .5
    def hgt(x, y):
        u, v = x / A, y / B; e = hump(u * (1 + .08 * math.sin(v * 5 + 1)), v * (1 + .16 * math.sin(u * 7)))
        if e <= 0: return -.6
        ridge = .62 + .38 * math.exp(-((u - .28) / .3) ** 2) - .3 * math.exp(-((u + .28) / .14) ** 2); s = e ** .62 * H * ridge + wob(x, y) * 1.5 * min(1, e * 4); st = 3.0
        return -.6 + s * .55 + (math.floor(s / st) + min(1, (s % st) / st * 2.2)) * st * .45 + .2      # (ledges: the old lake's shores)
    raw = hgt
    hgt = lambda x, y: max(.5 + .3 * math.sin(x * .7 + y), raw(x, y)) if hump(x / A, y / B) > .03 else raw(x, y)                  # (no hollow under the salt where the saddle is low)
    X = lambda i: -A * 1.02 + 2.04 * A * i / nx; Y = lambda j: -B * 1.22 + 2.44 * B * (1 - (1 - j / ny) ** 1.45 if lod == 0 else j / ny); J = {}
    def P(i, j):
        if (i, j) not in J: x, y = X(i) + (R.uniform(-.9, .9) if 0 < i < nx else 0), Y(j) + (R.uniform(-.8, .8) if 0 < j < ny else 0) * (.55 if lod == 0 else 1); z = hgt(x, y); J[i, j] = (x, y, z + (R.uniform(-.45, .55) if lod == 0 and z > 1 else 0))
        return J[i, j]
    y_near = lambda q: min(p[1] for p in q) > 9
    for i in range(nx):
        for j in range(ny):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
            if max(p[2] for p in q) <= -.55: continue
            T = [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            if lod == 0 and y_near(q):                                               # (a steep face near the rider in four, so that no plain facet is taller than a man)
                for _ in range(2):
                    U = []
                    for t in T:
                        if max(p[2] for p in t) - min(p[2] for p in t) < 2.2: U.append(t); continue
                        m = [tuple((t[k][c] + t[(k + 1) % 3][c]) / 2 for c in range(3)) for k in range(3)]; U += [(t[0], m[0], m[2]), (m[0], t[1], m[1]), (m[2], m[1], t[2]), (m[0], m[1], m[2])]
                    T = U
            for t in T:
                z = sum(p[2] for p in t) / 3; a, b = [t[1][k] - t[0][k] for k in range(3)], [t[2][k] - t[0][k] for k in range(3)]; N = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]); up = N[2] / (math.sqrt(sum(v * v for v in N)) or 1)
                c = R.choice(['#d2bf9c', '#c4ab86', '#dccdb0', '#b89a76']) if z < .9 else R.choice(CORAL[:3]) if up < .78 or (int(z / 1.5 + math.sin(t[0][0] * .2)) % 3 == 0) else R.choice(['#b39a68', '#a89060', '#bda672', '#a58a62']); M.face(list(t), tone(c, R.uniform(.9, 1.1)))
    S = random.Random(96)
    for k in range((46, 12, 5)[lod]):                                               # rocks: big ones at the foot, on the rider's side above all
        a = S.uniform(0, math.tau); e = S.choice((.97, .9, .7, .5)); x, y = math.cos(a) * A * e, (abs(math.sin(a)) if S.random() < .7 else math.sin(a)) * B * e; rock(M, x, y, max(0, hgt(x, y)), S.uniform(.8, 2.6) * (1.15 if lod else 1), S, max(lod, 1 if k % 3 else 0), CORAL)
    for k in range((34, 14, 0)[lod]):                                                # the shore the rider passes: boulders with smaller ones fallen from them, young cacti between
        u = -.9 + 1.8 * (k + S.uniform(-.3, .3)) / (33 if lod == 0 else 13); x = u * A; y = B * math.sqrt(max(.05, 1 - u * u)) / (1 + .16 * math.sin(u * 7)); r = S.uniform(1.0, 2.3)
        if 4 < x < 16: continue                                                      # (the hut's door)
        rock(M, x, y - .6, -.2, r, S, max(lod, k % 2), CORAL)
        if lod == 0: rock(M, x + S.choice((-1, 1)) * r * 1.2, y + S.uniform(-.2, .6), -.15, r * .42, S, 1, CORAL); rock(M, x + S.uniform(-2, 2), y - 3.4, max(0, hgt(x, y - 3.4)), r * .7, S, 1, CORAL)
        if lod == 0 and k % 2: cactus(M, x + 1.6, y - 1.9, max(0, hgt(x + 1.6, y - 1.9)), S.uniform(1.8, 4.6), 0 if k % 4 == 1 else 1, S)
    S = random.Random(97)
    for k in range((64, 46, 30)[lod]):
        a, e = S.uniform(0, math.tau), math.sqrt(S.random()) * .9; x, y = math.cos(a) * A * e, math.sin(a) * B * e * (1 if k % 3 else .9); z = hgt(x, y); z > .8 and cactus(M, x, y, z, S.uniform(3.5, 9.5), max(lod, 1 if (k % 6 or y < 4) else 0), S)
    if lod < 2:                                                                      # the steps up and the hut at their foot
        for k in range(26): x, y = -8 - k * .9 * (1 if k < 13 else -1) - (0 if k < 13 else 23.4), 31 - k * .95; z = hgt(x, y); bx(M, x - .9, x + .9, y - .5, y + .5, z - .5, z + .28, '#d8c8a8', skip=('b',))
    mudwall(M, 6, 12, 31, 35, -.4, 3.2, lod, random.Random(1), '#c9ab84'); gable(M, 6, 12, 31, 35, 3.2, 1.5, .6, THATCH, '#c9ab84', along='x'); bx(M, 8.4, 9.5, 35, 35.06, 0, 2.1, BLUE); bar(M, (13.6, 34, 0), (13.6, 34, 7), .06, '#b9bec0', 4); [quad2(M, (13.6, 34, 6.9 - j * .4), (15.6, 34, 6.8 - j * .4), (15.6, 34, 6.4 - j * .4), (13.6, 34, 6.5 - j * .4), ['#d52b1e', '#f9e300', '#007934'][j]) for j in range(3)]
    return M


def cardones(lod):
    """Giant cacti on a knuckle of coral rock standing in the salt."""
    M = K.Mesh(f'cardones-{lod}'); R = random.Random(98)
    for x, y, r in ((0, 0, 3.0), (-3.2, 1.2, 1.9), (3.0, -.8, 2.2), (1.2, 2.4, 1.3), (-1.4, -2.6, 1.7), (5.6, .9, .9), (-5.6, -.2, .8)): rock(M, x, y, -.1, r, R, lod, CORAL)
    cyl(M, 0, 0, -.1, .05, 7.4, '#e9e2d2', seg(lod, 14, 9, 6), 6.2)
    for x, y, z, h, a in ((-.4, .2, 2.2, 8.2, 3), (2.9, -.6, 1.6, 6.0, 1), (-3.1, 1.1, 1.3, 4.8, 2), (1.2, 2.3, .9, 3.0, 0), (-1.4, -2.5, 1.2, 5.6, 1)): cactus(M, x, y, z, h, lod, R, a)
    return M


def campamento(lod):
    """Two riders on their way across: tents, loaded bicycles, a stove behind a wall of bags."""
    M = K.Mesh(f'campamento-{lod}'); n = seg(lod, 10, 7, 5)
    for x, y, c, a in ((-3, -1.5, '#e2762a', .3), (2.6, -2.4, '#3a8a9a', -.2)):
        ca, sa = math.cos(a), math.sin(a); T = lambda u, v, z: (x + u * ca - v * sa, y + u * sa + v * ca, z); P = [(0, 1.75, .25), (.55, 1.1, .9), (1.2, 1.25, 1.3), (1.5, 1.2, 1.15), (2.4, .85, .5), (2.8, .6, .2)]; m = 6 if lod < 2 else 3
        rings = [[T(-w * math.cos(k / m * math.pi), u - 1.4, h * math.sin(k / m * math.pi)) for k in range(m + 1)] for u, w, h in P]
        for q, (A, B) in enumerate(zip(rings, rings[1:])):
            for k in range(m): quad2(M, A[k], A[k + 1], B[k + 1], B[k], tone(c, (1.0, .9, 1.08)[(k + q) % 3]))
        quad2(M, T(-.7, 1.42, .02), T(.7, 1.42, .02), T(.3, 1.3, .5), T(-.3, 1.3, .5), '#3a3430')
    for x, c in ((-.6, '#b3322c'), (.9, '#2a4a7a')):
        if lod == 2: continue
        y = 2.2; [bar(M, (x + s * .55, y - .02, .35), (x + s * .55, y + .02, .35), .35, '#2c2a28', n) for s in (-1, 1)]; bar(M, (x - .55, y, .35), (x - .1, y, .85), .03, c, 4); bar(M, (x - .1, y, .85), (x + .42, y, .88), .03, c, 4); bar(M, (x + .42, y, .95), (x + .55, y, .35), .03, c, 4); bar(M, (x - .05, y, .35), (x + .42, y, .85), .03, c, 4); bar(M, (x - .55, y, .35), (x - .05, y, .35), .03, c, 4); [bx(M, x - .8, x - .35, y + s * .08, y + s * .26, .3, .72, '#e8c23a') for s in (-1, 1)]; bx(M, x - .25, x + .02, y - .07, y + .07, .95, 1.02, DARK); bar(M, (x + .42, y - .25, 1.05), (x + .42, y + .25, 1.05), .025, DARK, 3)
    person(M, -.4, .3, .4, lod, '#e8c23a', '#2a2c2e', hat='#c8322c'); person(M, 4.6, 1.2, 1.3, lod, '#2f8f6a', '#3a4658', pose='up', hat='#2a4a7a'); return M


def jeeps(lod):
    """A tour's three cars in file, the last with its doors toward the light."""
    M = K.Mesh(f'jeeps-{lod}')
    for x, y, a, c, l in ((0, 9, .04, '#e9e6df', '#2f6fa8'), (1.6, -.5, -.05, '#8f2f28', '#4a5a3a'), (-.8, -10.5, .08, '#5f7a84', '#c8652c')): jeep(M, x, y, a, lod, c, l)
    return M


def picnic(lod):
    """Lunch on the salt: a long table and stools cut from blocks, a striped cloth, a sunshade, the guide's car behind."""
    M = K.Mesh(f'picnic-{lod}'); R = random.Random(104); jeep(M, -1.4, -3.9, 1.5, lod, '#3f7f8f', '#c8652c')
    for x in (-1.9, 1.9): blocks(M, x - .4, x + .4, -.45, .45, -.05, .78, lod, R, .4, .3)
    blocks(M, -2.7, 2.7, -.65, .65, .78, .95, lod, R, 1.1, .2)
    for k in range(6): bx(M, -2.5 + k * .84, -1.66 + k * .84, -.68, .68, .95, .975, AGUAYO[k])
    for x in (-1.9, -.6, .7, 2.0): blocks(M, x - .27, x + .27, 1.05, 1.55, -.05, .45, lod, R, .5, .25); blocks(M, x - .27, x + .27, -1.55, -1.05, -.05, .45, lod, R, .5, .25)
    n = (12, 8, 6)[lod]; bar(M, (0, 0, 0), (0, 0, 3.4), .05, WOOD, 4)
    for k in range(n): a, b = k / n * math.tau, (k + 1) / n * math.tau; p, q, t = (math.cos(a) * 2.5, math.sin(a) * 2.5, 2.7), (math.cos(b) * 2.5, math.sin(b) * 2.5, 2.7), (0, 0, 3.5); c = '#e2552a' if k % 2 else '#f4eed8'; M.face([p, q, t], c); M.face([q, p, t], c)
    if lod < 2:
        for x, z in ((-1.6, .3), (-.3, .22), (.8, .34), (1.9, .2)): cyl(M, x, .1, .97, .97 + z, .1, ['#2f8f6a', '#c8322c', '#e8c23a'][int(z * 20) % 3], 6)
        for x, y, a, c in ((-1.9, 1.3, math.pi, '#c8322c'), (.7, 1.3, math.pi, '#2f6fa8'), (2.0, -1.3, 0, '#e8a21f')): person(M, x, y, a, lod, c, pose='stand', hat='#efe8d6', s=.8, z=.06)
        person(M, 3.7, .6, 1.2, lod, '#2f8f6a', pose='out', hat='#8a6a48')
    return M


def tunupa(lod):
    """The volcano at the salt's north shore, 1:14, placed at scale 10: a worn red and ochre crown, snow in its gullies, long skirts down to the shore."""
    M = K.Mesh(f'tunupa-{lod}'); R = random.Random(99); n = (44, 44, 44)[lod]; m = 13; RR = 560; H = 96
    def hgt(a, e):
        x, y = math.cos(a) * e, math.sin(a) * e; rid = .5 + .5 * math.cos(a * 9 + 2 * math.sin(a * 2) + e * 3); p = math.exp(-((e / .33) ** 1.25)) * H * (.86 + .24 * rid * min(1, e * 5))
        p += 13 * math.exp(-(((x - .42) / .16) ** 2 + ((y - .02) / .2) ** 2)) + 17 * math.exp(-(((x + .36) / .13) ** 2 + ((y + .05) / .2) ** 2)) + 9 * math.exp(-(((x + .68) / .12) ** 2 + (y / .2) ** 2)); bite = 15 * math.exp(-(((x - .015) / .05) ** 2 + ((y - .02) / .09) ** 2))
        return p - bite + (R.uniform(-1.6, 1.6) * (1 - e) if e > .02 else 0) - 2.2 * (e > .97) * 2
    E = [(k / m) ** 1.5 for k in range(m + 1)]; G = [[(math.cos(i / n * math.tau) * e * RR, math.sin(i / n * math.tau) * e * RR, 0) for i in range(n)] for e in E]; Z = [[hgt(i / n * math.tau, e) for i in range(n)] for e in E]; top = sum(Z[0]) / n; Z[0] = [top] * n
    for j in range(m):
        for i in range(n):
            q = [(*G[a][b % n][:2], Z[a][b % n]) for a, b in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                if len({(round(p[0], 2), round(p[1], 2)) for p in t}) < 3: continue
                z = sum(p[2] for p in t) / 3 / H; c = '#eef0f2' if z > .62 and (i % 3) else R.choice(['#9a5a44', '#a86a4a', '#8a4f40']) if z > .42 else R.choice(['#a8805c', '#b08a62', '#9c7656']) if z > .2 else R.choice(['#a39066', '#978a62', '#b09c70']); M.face(list(t), tone(c, .92 + .12 * (i % 2)))
    return M


KIT = [casasal, casamural, tienda, patio, picnic, taller, mercado, llamota, tapial, corral, calvario, chatarra, acopio, palacio, letras, salineros, cantera, fotos, ojos, isla, cardones, campamento, jeeps, tunupa]
LEVELS = {'tunupa': (0,), 'isla': (0, 1, 2)}      # (two levels for the rest: near, and from 180 m)

PLAIN = {'an_isla', 'an_cardones', 'an_tunupa', 'an_jeeps', 'an_fotos', 'an_campamento'}


def main():
    assets = {f'an_{f.__name__}': tuple([f(l).obj()] for l in LEVELS.get(f.__name__, (0, 2))) for f in KIT}
    K.export_lods('models/andes/salar.json', assets, scale=50, note='Salar de Uyuni, the second kit — tools/blender/andes/salar.py')
    # rock, cars and tents are plain colour: guessed (city/kit-place.js autoTrim), some of their faces were drawn as masonry or tiles
    import base64, json, os
    f = os.path.join(K.ROOT, 'models/andes/salar.json'); d = json.load(open(f))
    for nm, a in d['assets'].items():
        if nm.split('-')[0] in PLAIN: a['osTrim'] = base64.b64encode(bytes(len(base64.b64decode(a['color'])) // 3)).decode()
    json.dump(d, open(f, 'w'), separators=(',', ':'))


import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()

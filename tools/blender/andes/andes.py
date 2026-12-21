"""The Peru and Bolivia row's Blender kits (models/andes/valle.json, machu.json, yungas.json, uyuni.json: a route loads only its own). [peru-bolivia, 15 Dec 2026]

Built on the Italy and France kits' helpers (kitlib: Z up, metres, real scale, vertex colours, three explicit LODs) and placed
by tools/andes_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y.

  The two ruins are drawn from OpenStreetMap's own walls, standing on the elevation model the game's ground comes from:
               an_ciudadela / an_ciudadelab / an_ciudadelac  Machu Picchu: its terraces, roofless gabled houses, the guardian's hut
               an_fortaleza  Ollantaytambo's great terraces and the six monoliths at the top      an_colcas  the storehouses across the valley
               (each writes its origin and base height to tools/blender/andes/ruins.json for the scenes; north is +Y)
  Sacred Valley  an_iglesia (an adobe church and its bell wall), an_muroinca (6 m of Inca wall), an_portada (a trapezoid gateway), an_mototaxi,
               an_tren (the valley's train: an invented livery), an_maiz / an_quinua / an_barbecho (24 m crop tiles), an_puesto (a textile
               stall), an_llamas / an_alpacas (small groups), an_apacheta (a cairn), an_adobes (bricks drying), an_chicha (a pole with
               its red bag: chicha sold here)
  Machu Picchu an_ingreso (the gate), an_bus, an_puente (the steel truss over the Urubamba)
  Death Road   an_choza (a roadside hut), an_mirador (a lookout's deck and rail), an_camion (a painted old lorry), an_minibus,
               an_tranca (a checkpoint's barrier), an_izquierda (the "keep left" board), an_piedras (a fallen-rock heap)
  Uyuni        an_monumento (a cyclist cut from salt blocks on a plinth: invented, no emblem), an_banderas (the flags' mound), an_hotelsal
               (a salt-block inn), an_montones (raked salt cones), an_camioneta (a loaded 4x4), an_camionsal (a salt lorry), an_mesasal (a salt
               table and stools), an_bloques (stacked salt bricks), an_flamencos (a few flamingos), an_vagon (an old railway carriage)

    python3 tools/blender/andes/andes.py [kit …]      (a Python with the Blender module: pip install bpy)
"""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'blender', 'france'), os.path.join(ROOT, 'tools')]
from france import K, arch, bar, bx, champ, cyl, dome, gable, hip, oblong, seg, tyre, wheel, window, DARK, GLASS, WHITE

GRAN, GRAN_D, GRAN_L, GRASS, GRASS_D = '#b5b0a4', '#8f8a7e', '#cbc6b8', '#7f9a4a', '#6d8840'     # Machu Picchu's white granite and its lawns
PINK, PINK_D, DRY, DRY_D = '#b0947e', '#8e7460', '#a39a5c', '#8f8650'                            # Ollantaytambo's rhyolite, dry-season grass
ADOBE, ADOBE_D, TEJA, TEJA_D, THATCH = '#b98d66', '#9c7250', '#a8603f', '#8c4d33', '#a08a56'
WOOD, WOOD_D, ZINC, RUST = '#7a5a3c', '#5c422b', '#9a9d9c', '#8a5a40'
SALT, SALT_D, SALT_S = '#efece4', '#d8d3c8', '#c2bbad'
AGUAYO = ['#c8285a', '#e8a21f', '#2f8f6a', '#3a4fa0', '#e2552a', '#7a3a8f']


def quad2(M, a, b, c, d, col): M.quad(a, b, c, d, col); M.quad(d, c, b, a, col)


# ---------------------------------------------------------------------------------------------- the ruins, from the map
class Ruin:
    def __init__(s, rid, lat, lon, name):
        from citylib import dem
        s.F = json.load(open(os.path.join(ROOT, 'tools', '.cache', f'osm-{rid}', 'features.json'))); s.D = dem.Sampler(14, nodata_fallback=True)
        s.lat, s.lon, s.k = lat, lon, math.cos(math.radians(lat)); s.H0 = round(s.D(lat, lon), 2); s.name = name
        p = os.path.join(HERE, 'ruins.json'); J = json.load(open(p)) if os.path.exists(p) else {}
        J[name] = {'lat': lat, 'lon': lon, 'yAbs': s.H0}; json.dump(J, open(p, 'w'), indent=1)

    def xy(s, la, lo): return (lo - s.lon) * 111320 * s.k, (la - s.lat) * 111320
    def z(s, x, y): return s.D(s.lat + y / 111320, s.lon + x / 111320 / s.k) - s.H0
    def up(s, x, y):
        """Unit vector uphill, and the slope."""
        e = 9; gx, gy = (s.z(x + e, y) - s.z(x - e, y)) / (2 * e), (s.z(x, y + e) - s.z(x, y - e)) / (2 * e); g = math.hypot(gx, gy) or 1e-6
        return gx / g, gy / g, g

    def lines(s, box, kinds=('retaining_wall', 'wall', 'city_wall')):
        for o in s.F['lines']:
            t = o['tags']; la, lo = o['pts'][len(o['pts']) // 2]
            if t.get('barrier') in kinds and box[0] < la < box[1] and box[2] < lo < box[3]: yield t['barrier'], [s.xy(*p) for p in o['pts']]

    def rings(s, box, pred):
        for o in s.F['buildings']:
            la, lo = o['ring'][0]
            if box[0] < la < box[1] and box[2] < lo < box[3] and pred(o['tags']): yield o['tags'], [s.xy(*p) for p in o['ring'][:-1]]


def resample(P, step):
    L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
    n = max(1, round(L[-1] / step)); out = []; j = 0
    for k in range(n + 1):
        d = L[-1] * k / n
        while j < len(P) - 2 and L[j + 1] < d: j += 1
        q = (d - L[j]) / max(1e-6, L[j + 1] - L[j]); out.append((P[j][0] + (P[j + 1][0] - P[j][0]) * q, P[j][1] + (P[j + 1][1] - P[j][1]) * q))
    return out


def terrace(M, G, P, lod, rise, cols, lawn, R, deep=4.0, maxw=7.0, lift=0.0):
    """A retaining wall on the hillside: its stone face downhill, a flat lawn behind it as far as the slope allows."""
    P = resample(P, (4, 9, 18)[lod])
    if len(P) < 2: return
    row = []
    for i, (x, y) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        ux, uy, g = G.up(x, y)
        row.append([x, y, nx, ny, G.z(x, y), g, nx * ux + ny * uy])
    sg = 1 if sum(r[6] for r in row) >= 0 else -1                                  # the side of the line that is uphill
    # the wall's top steps with the ground, but is level over ~12 m
    tops = [r[4] + rise + lift for r in row]
    for _ in range(3): tops = [(tops[max(0, i - 1)] + tops[i] * 2 + tops[min(len(tops) - 1, i + 1)]) / 4 for i in range(len(tops))]
    for i in range(len(row) - 1):
        A, B = row[i], row[i + 1]; w = min(maxw, max(1.4, (rise + lift) / max(.12, (A[5] + B[5]) / 2)))
        a0, b0 = (A[0], A[1]), (B[0], B[1]); a1, b1 = (A[0] + A[2] * sg * w, A[1] + A[3] * sg * w), (B[0] + B[2] * sg * w, B[1] + B[3] * sg * w); t, u = tops[i], tops[i + 1]
        n = 1 if lod else 2
        for k in range(n):
            l0, l1 = k / n, (k + 1) / n; hh = lambda top, l: top - (rise + deep) * (1 - l) if n == 1 else (top - rise - deep if k == 0 and l == 0 else top - rise * .5 if l == .5 else top)
            q = [(*a0, hh(t, l0)), (*b0, hh(u, l0)), (*b0, hh(u, l1)), (*a0, hh(t, l1))]
            M.quad(*(q if sg > 0 else q[::-1]), R.choice(cols))
        q = [(*a0, t), (*b0, u), (*b1, u + .15), (*a1, t + .15)]; M.quad(*(q if sg > 0 else q[::-1]), R.choice(lawn))
        for end, p0, p1, tt in ((0, a0, a1, t), (len(row) - 2, b0, b1, u)):
            if i == end: quad2(M, (*p0, tt - rise - deep), (*p1, tt - rise - deep), (*p1, tt + .15), (*p0, tt), cols[0])
        if lod == 0: c = R.choice(cols); q = [(*a0, t + .02), (*b0, u + .02), (b0[0] + (b1[0] - b0[0]) / w * .5, b0[1] + (b1[1] - b0[1]) / w * .5, u + .05), (a0[0] + (a1[0] - a0[0]) / w * .5, a0[1] + (a1[1] - a0[1]) / w * .5, t + .05)]; M.quad(*(q if sg > 0 else q[::-1]), c)


def wallrun(M, P, z0, z1, t, cols, R, lod, cap=None):
    """A free-standing wall along P (2D), `t` thick, from z0 to z1 (lists, one per point)."""
    for i in range(len(P) - 1):
        (ax, ay), (bx_, by) = P[i], P[i + 1]; L = math.dist(P[i], P[i + 1])
        if L < .05: continue
        nx, ny = -(by - ay) / L * t / 2, (bx_ - ax) / L * t / 2; c = R.choice(cols)
        A, B = [(ax + nx, ay + ny), (bx_ + nx, by + ny)], [(ax - nx, ay - ny), (bx_ - nx, by - ny)]
        M.quad((*B[0], z0[i]), (*B[1], z0[i + 1]), (*B[1], z1[i + 1]), (*B[0], z1[i]), c); M.quad((*A[1], z0[i + 1]), (*A[0], z0[i]), (*A[0], z1[i]), (*A[1], z1[i + 1]), R.choice(cols))
        M.quad((*B[0], z1[i]), (*B[1], z1[i + 1]), (*A[1], z1[i + 1]), (*A[0], z1[i]), cap or cols[-1])
        for (p, q, k) in ((A[0], B[0], i), (B[1], A[1], i + 1)): M.quad((*p, z0[k]), (*q, z0[k]), (*q, z1[k]), (*p, z1[k]), c)


def house(M, G, ring, lod, R, cols, roof=False, h=2.7):
    """A ruined house on its mapped outline: four thick walls, the two short ones rising to bare gables; a doorway in a long one."""
    A = sum(ring[i][0] * ring[(i + 1) % len(ring)][1] - ring[(i + 1) % len(ring)][0] * ring[i][1] for i in range(len(ring))) / 2
    if abs(A) < 8: return
    if A < 0: ring = ring[::-1]
    Z = [G.z(x, y) for x, y in ring]; base, top = min(Z) - 1.5, sum(Z) / len(Z) * .5 + max(Z) * .5 + h; n = len(ring)
    if n == 4:
        S = [math.dist(ring[i], ring[(i + 1) % 4]) for i in range(4)]; g = 0 if S[0] + S[2] < S[1] + S[3] else 1; gh = min(2.4, S[g] * .42)
        for i in range(4):
            a, b = ring[i], ring[(i + 1) % 4]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if i % 2 == g:
                wallrun(M, [a, m, b], [base] * 3, [top, top + gh, top], .8, cols, R, lod)
            elif lod == 0 and S[i] > 5:                                              # two doorways on the long side facing out: gaps with a lintel
                f = lambda q: (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q); d = .55 / S[i]
                C = [.3, .7] if S[i] > 8 else [.5]; q0 = 0; fl = max(Z) + .1
                for c in C:
                    wallrun(M, [f(q0), f(c - d)], [base] * 2, [top] * 2, .8, cols, R, lod); wallrun(M, [f(c - d), f(c + d)], [base] * 2, [fl] * 2, .8, cols, R, lod); wallrun(M, [f(c - d), f(c + d)], [top - .65] * 2, [top] * 2, .8, [GRAN_L], R, lod); q0 = c + d
                wallrun(M, [f(q0), b], [base] * 2, [top] * 2, .8, cols, R, lod)
            else: wallrun(M, [a, b], [base] * 2, [top] * 2, .8, cols, R, lod)
        M.face([(x, y, max(Z) + .08) for x, y in ring], '#8f9458')
        if roof:
            a, b, c, d = (ring + ring)[g:g + 4]; o = 1.18; cx, cy = sum(p[0] for p in ring) / 4, sum(p[1] for p in ring) / 4; e = lambda p, zz: (cx + (p[0] - cx) * o, cy + (p[1] - cy) * o, zz)
            m1, m2 = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), ((c[0] + d[0]) / 2, (c[1] + d[1]) / 2); r = top + gh + .5; E = top - .5
            quad2(M, e(b, E), e(c, E), e(m2, r), e(m1, r), THATCH); quad2(M, e(d, E), e(a, E), e(m1, r), e(m2, r), '#93804e')
    else:
        tp = [top - h * .25 + R.uniform(-.5, .4) for _ in ring]
        for i in range(n): wallrun(M, [ring[i], ring[(i + 1) % n]], [base] * 2, [tp[i], tp[(i + 1) % n]], .8, cols, R, lod)


CIT = (-13.16365, -72.54500)
MP = [None]
def citadel(lod, name, box):
    if not MP[0]: MP[0] = Ruin('machupicchu', *CIT, 'ciudadela')
    G = MP[0]; M = K.Mesh(f'{name}-{lod}'); lod = max(0, lod - 1)
    R = random.Random(11); cols = [GRAN, GRAN, GRAN_D, '#a8a397', '#9c978a', '#bfbaad']; lawn = [GRASS, GRASS, '#7a9547', '#839e4d']
    for kind, P in G.lines(box):
        if kind == 'retaining_wall': terrace(M, G, P, lod, 2.4, cols, lawn, R, maxw=9, lift=.4)
        else:
            Q = resample(P, (3, 7, 14)[lod]); Z = [G.z(*p) for p in Q]; wallrun(M, Q, [z - 1.5 for z in Z], [z + 2.0 for z in Z], .8, cols, R, lod)
    for t, ring in G.rings(box, lambda t: t.get('building') in ('ruins', 'yes')):
        house(M, G, ring, lod, R, cols, roof=t.get('building') == 'yes')
    return M


# in three pieces, so that each has its own distance for detail: the upper town and the farming terraces, the middle, the far side
def ciudadela(lod): return citadel(lod, 'ciudadela', (-13.16552, -13.16405, -72.5466, -72.5432))
def ciudadelab(lod): return citadel(lod, 'ciudadelab', (-13.16405, -13.1632, -72.5466, -72.5432))
def ciudadelac(lod): return citadel(lod, 'ciudadelac', (-13.1632, -13.1615, -72.5466, -72.5434))


FOR = (-13.2561, -72.26565)
OL = [None]
def fortaleza(lod):
    """Ollantaytambo: seventeen great terraces, the stair beside them, the wall of the six monoliths and the houses above."""
    if not OL[0]: OL[0] = Ruin('vallesagrado', *FOR, 'fortaleza')
    G = OL[0]; M = K.Mesh(f'fortaleza-{lod}'); lod = max(0, lod - 1)   # (seen whole from the line, 150 m off)
    R = random.Random(12); cols = ['#b39479', '#ae8f75', '#b8997e', '#aa8c72']; lawn = ['#8c8f4c', '#93904f', '#868c48', '#979253']
    for kind, P in G.lines((-13.2571, -13.2553, -72.2664, -72.2649)):
        if kind == 'retaining_wall': terrace(M, G, P, lod, 2.9, cols, lawn, R, maxw=13, lift=1.0)
        else: Q = resample(P, (3, 7, 14)[lod]); Z = [G.z(*p) for p in Q]; wallrun(M, Q, [z - 1.5 for z in Z], [z + 2.2 for z in Z], .9, cols, R, lod)
    # the long wall round the hill's foot, up to the Temple of the Sun
    for kind, P in G.lines((-13.2580, -13.2564, -72.2687, -72.2658)):
        if kind == 'retaining_wall': terrace(M, G, P, lod, 3.2, cols, lawn, R)
        else: Q = resample(P, (3, 7, 14)[lod]); Z = [G.z(*p) for p in Q]; wallrun(M, Q, [z - 1.5 for z in Z], [z + 2.4 for z in Z], .9, cols, R, lod)
    # the Temple of the Sun: six monoliths of rose rhyolite joined by slivers, on a platform at the spur's shoulder
    cx, cy = G.xy(-13.2567, -72.26655); ux, uy, _ = G.up(cx, cy); rx, ry = uy, -ux; z = G.z(cx, cy) + 2.2
    P = [(cx + rx * a, cy + ry * a) for a in (-16, -8, 0, 8, 16)]; terrace(M, G, P, min(lod, 1), 3.4, cols, lawn, R, maxw=14)
    for k in range(6):
        a = -6.6 + k * 2.45; h = (3.9, 4.1, 3.7, 4.0, 3.6, 3.4)[k]; q = (cx + ux * 5 + rx * a, cy + uy * 5 + ry * a)
        wallrun(M, [(q[0] - rx * 1.05, q[1] - ry * 1.05), (q[0] + rx * 1.05, q[1] + ry * 1.05)], [z - 3] * 2, [z + h] * 2, 1.1, ['#c49f8d', '#b98f7c', '#cba997'], R, lod)
    for a, b, s in ((-13, 9, 5.5), (12, 8, 5), (-11, 18, 6)):
        c = (cx + rx * a + ux * b, cy + ry * a + uy * b); house(M, G, [(c[0] + rx * i * s + ux * j * 3, c[1] + ry * i * s + uy * j * 3) for i, j in ((-.8, -1), (.8, -1), (.8, 1), (-.8, 1))], lod, R, cols)
    # the stair up beside the terraces
    a, b = G.xy(-13.25716, -72.26565), G.xy(-13.25665, -72.26630); n = (46, 20, 8)[lod]
    for k in range(n):
        p, q = [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) for u in (k / n, (k + 1) / n)]; h0, h = G.z(*p) + 1.3, G.z(*q) + 1.3; L = math.dist(p, q); nx, ny = -(q[1] - p[1]) / L * 1.8, (q[0] - p[0]) / L * 1.8
        M.quad((p[0] - nx, p[1] - ny, h0 + .12), (q[0] - nx, q[1] - ny, h), (q[0] + nx, q[1] + ny, h), (p[0] + nx, p[1] + ny, h0 + .12), ['#b39a82', '#a68d76'][k % 2])
        for s in (-1, 1): quad2(M, (p[0] + nx * s, p[1] + ny * s, h0 - 3.4), (q[0] + nx * s, q[1] + ny * s, h - 3.4), (q[0] + nx * s, q[1] + ny * s, h + .6), (p[0] + nx * s, p[1] + ny * s, h0 + .6), PINK)
    return M


CO = [None]
def colcas(lod):
    """Pinkuylluna's storehouses on the cliff across the village: tall gabled halls stepping down the rock."""
    if not CO[0]: CO[0] = Ruin('vallesagrado', -13.2563, -72.2611, 'colcas')
    G = CO[0]; M = K.Mesh(f'colcas-{lod}'); R = random.Random(13); cols = ['#b08a68', '#a57f5e', '#b99774', '#97724f']; lawn = [DRY, DRY_D]
    for s in range(6):
        for (cx, cy, w, l) in ((-14 + s * 5.2, 6 - s * 1.5, 2.1, 6.5),):
            x, y = cx, cy; ux, uy, g = G.up(x, y); rx, ry = uy, -ux
            house(M, G, [(x + rx * i * w + ux * j * l, y + ry * i * w + uy * j * l) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], lod, R, cols, h=3.6)
    for a in range(5):
        ux, uy, g = G.up(0, 0); rx, ry = uy, -ux; o = -12 - a * 7
        terrace(M, G, [(rx * t + ux * o, ry * t + uy * o) for t in (-26, -13, 0, 13, 26)], lod, 2.4, cols, lawn, R, maxw=5)
    return M


# ---------------------------------------------------------------------------------------------- the Sacred Valley
def iglesia(lod):
    M = K.Mesh(f'iglesia-{lod}'); w, d, h = 5.2, 22, 7.5
    bx(M, -w, w, -d, 0, -1.5, h, '#e9dfca', skip=('b', 't')); bx(M, -w - .12, w + .12, -d - .12, .12, -1.5, 1.3, ADOBE_D, skip=('b',)); gable(M, -w, w, -d, 0, h, 3.2, .7, TEJA, '#e9dfca')
    for s in (-1, 1):
        for k in range(3): bx(M, s * w, s * (w + .9), -4 - k * 6.5, -2.8 - k * 6.5, -1.5, 5.2, '#ddd2bb', skip=('b',))
    # the bell wall stands in front: two tiers of open arches, a cross
    bx(M, -w - .3, w + .3, 0, 1.3, -1.5, h + .6, '#f0e7d4', skip=('b',)); arch(M, 0, 1.3, 0, 2.6, 4.6, '#5a3d28', lod, .06, '#c9b48f'); bx(M, -w - .5, w + .5, -.05, 1.5, h + .6, h + 1, '#c9b48f')
    for x in (-3.4, -1.15, 1.15, 3.4): bx(M, x - .42, x + .42, .1, 1.2, h + 1, h + 4.2, '#f0e7d4')
    bx(M, -3.9, 3.9, 0, 1.3, h + 4.2, h + 4.9, '#f0e7d4')
    for x in (-.95, .95): bx(M, x - .4, x + .4, .1, 1.2, h + 4.9, h + 7.2, '#f0e7d4')
    M.face([(1.7, 1.2, h + 7.2), (-1.7, 1.2, h + 7.2), (0, 1.2, h + 8.5)], '#f0e7d4'); M.face([(-1.7, .1, h + 7.2), (1.7, .1, h + 7.2), (0, .1, h + 8.5)], '#f0e7d4'); quad2(M, (-1.7, .1, h + 7.2), (-1.7, 1.2, h + 7.2), (0, 1.2, h + 8.5), (0, .1, h + 8.5), TEJA); quad2(M, (1.7, 1.2, h + 7.2), (1.7, .1, h + 7.2), (0, .1, h + 8.5), (0, 1.2, h + 8.5), TEJA)
    bar(M, (0, .65, h + 8.5), (0, .65, h + 10.1), .07, DARK, 4); bar(M, (-.5, .65, h + 9.6), (.5, .65, h + 9.6), .07, DARK, 4)
    for x, z in ((-2.28, h + 2.4), (0, h + 2.4), (2.28, h + 2.4), (0, h + 5.7)): dome(M, x, .65, z, [(.55, 0), (.42, .55), (.16, .95), (0, 1)], '#7a6a3c', seg(lod, 10, 7, 5))
    if lod < 2:
        for s in (-1, 1): window(M, s * 3.4, 1.3, 3.2, .9, 1.6, lod, None, '#c9b48f')
    return M


def stones(M, x0, x1, z0, z1, y, lod, R, cols, lean=.0):
    """Fitted Inca masonry: courses of unequal blocks, joints shown by tone."""
    z = z0; n = 0
    if lod == 2: M.quad((x1, y, z0), (x0, y, z0), (x0, y - lean, z1), (x1, y - lean, z1), cols[0]); return
    while z < z1 - .05:
        h = min(z1 - z, R.uniform(.42, .72) * (1 - .35 * (z - z0) / max(.1, z1 - z0))); x = x0
        while x < x1 - .05:
            w = R.uniform(.5, 1.15); w = x1 - x if x1 - x - w < .4 else w; f = lambda a, b: (a, y - lean * (b - z0) / (z1 - z0) + (.05 if lod == 0 else 0), b); g = .035 if lod == 0 else 0
            M.quad(f(x + w - g, z + g), f(x + g, z + g), f(x + g, z + h - g), f(x + w - g, z + h - g), R.choice(cols)); x += w
        z += h
    if lod == 0: M.quad((x1, y - .02, z0), (x0, y - .02, z0), (x0, y - lean - .02, z1), (x1, y - lean - .02, z1), '#6f6254')


def muroinca(lod):
    M = K.Mesh(f'muroinca-{lod}'); R = random.Random(21); cols = [PINK, '#a5917f', '#bba895', '#98846f', '#ad9987']
    bx(M, -3.02, 3.02, -.9, -.05, -1.5, 2.5, '#97836f', skip=('b',)); stones(M, -3.02, 3.02, -.4, 2.5, .05, lod, R, cols, .12); bx(M, -3.02, 3.02, -.95, .0, 2.5, 2.62, '#8f9a56', skip=('b',)); return M


def portada(lod):
    """A gateway after Punku Punku: two tall walls, a trapezoid opening (4.4 m at the foot) beside the road."""
    M = K.Mesh(f'portada-{lod}'); R = random.Random(22); cols = [PINK, '#a5917f', '#bba895', '#98846f']
    for s in (-1, 1):
        bx(M, *sorted((s * 1.1, s * 4.2)), -1.1, -.1, -1.5, 4.6, '#97836f', skip=('b',)); stones(M, *sorted((s * 1.1, s * 4.2)), -.4, 4.6, .0, lod, R, cols, .1)
    bx(M, -1.5, 1.5, -1.1, .06, 3.9, 4.6, '#c2ae9b'); bx(M, -4.3, 4.3, -1.2, .1, 4.6, 5.5, ADOBE); hip(M, -4.3, 4.3, -1.2, .1, 5.5, .7, .35, TEJA); return M


def mototaxi(lod, col='#b3262e'):
    M = K.Mesh(f'mototaxi-{lod}'); n = seg(lod, 10, 8, 6)
    tyre(M, 0, 1.15, .27, .27, .06, n)
    for x in (-.55, .55): tyre(M, x, -.75, .27, .27, .07, n)
    bx(M, -.62, .62, -1.2, .1, .35, .85, col); bx(M, -.62, .62, -1.2, -1.14, .85, 1.75, '#1d2a44'); bx(M, -.66, .66, -1.25, .55, 1.72, 1.8, col)
    for s in (-1, 1): bar(M, (s * .6, .5, 1.72), (s * .45, .95, .7), .025, '#d5d8da', 4); bar(M, (s * .6, .08, .85), (s * .6, .08, 1.72), .025, '#d5d8da', 4); bx(M, s * .62, s * .64, -1.1, .05, .5, .7, '#f2c418')
    quad2(M, (-.55, .55, 1.7), (.55, .55, 1.7), (.4, .85, .95), (-.4, .85, .95), '#9fb6bd'); bar(M, (0, 1.15, .3), (0, .85, 1.05), .05, DARK, 5); bx(M, -.16, .16, .1, .7, .55, .8, DARK); cyl(M, 0, .98, .85, 1.0, .09, '#f4efd8', 6); return M


def tren(lod):
    """The valley's narrow-gauge train on its own track: a railcar and two coaches in blue and cream, an invented livery."""
    M = K.Mesh(f'tren-{lod}'); B, C = '#24508f', '#e9dfc2'; n = seg(lod, 10, 8, 6)
    bx(M, -32, 32, -1.7, 1.7, -1.2, .1, '#8a8378', skip=('b',))
    for s in (-1, 1): bx(M, -32, 32, s * .46 - .04, s * .46 + .04, .1, .28, '#6a5648', skip=('b',))
    if lod < 2:
        for k in range(64 if lod == 0 else 32): x = -31.5 + k * (1 if lod == 0 else 2); bx(M, x - .12, x + .12, -.95, .95, .1, .17, '#5a4a3c', skip=('b',))
    for i in range(3):
        a = -29 + i * 19.6; b = a + 18.8
        bx(M, a, b, -1.25, 1.25, .75, 1.75, B); bx(M, a, b, -1.25, 1.25, 1.75, 3.0, C); bx(M, a, b, -1.15, 1.15, 3.0, 3.25, '#c9ccca'); bx(M, a, b, -1.27, 1.27, 1.72, 1.82, '#d9a21f')
        for s in (-1, 1):
            if lod == 2: bx(M, a + .8, b - .8, *sorted((s * 1.25, s * 1.29)), 2.0, 2.8, GLASS)
            else:
                for k in range(8): x = a + 1.2 + k * 2.15; bx(M, x, x + 1.6, *sorted((s * 1.25, s * 1.29)), 2.0, 2.8, GLASS)
        for x in (a + 2.5, b - 2.5): bx(M, x - 1.2, x + 1.2, -.8, .8, .35, .75, DARK); [wheel(M, x + d, y, .55, .33, '#3a3836', n, .05, 'y') for d in (-.8, .8) for y in (-.5, .5)] if lod < 2 else None
    for x, s in ((-29, -1), (28.9, 1)): bx(M, *sorted((x, x + s * .05)), -1, 1, 1.95, 2.8, GLASS); [cyl(M, x + s * .1, y, 1.2, 1.4, .12, '#f4efd8', 6) for y in (-.8, .8)]
    return M


def maiz(lod):
    M = champ('maiz', lod, 1.9, ('#c2ac5e', '#b59d50', '#cdb868', '#a89a4e'), '#9a8848', 16, ('#dccb86', '#b8a458', '#8f9a4c'), 31); return M
def quinua(lod): return champ('quinua', lod, 1.15, ('#a83a4a', '#c2682f', '#d9a03a', '#b04a3c', '#8f9a44'), '#7f8a3c', 18, ('#d8566a', '#e8b040', '#c8403c'), 32)
def barbecho(lod): return champ('barbecho', lod, .22, ('#9a6a48', '#8d5f40', '#a67652'), '#7d5438', 26, None, 33)


def puesto(lod):
    """A roadside stall: poles, a bright canopy, striped cloth hung and stacked."""
    M = K.Mesh(f'puesto-{lod}'); R = random.Random(34)
    for x in (-2, 2):
        for y in (-.9, .9): bar(M, (x, y, -.2), (x, y, 2.3 if y > 0 else 2.0), .04, WOOD, 4)
    quad2(M, (-2.3, -1.2, 1.95), (2.3, -1.2, 1.95), (2.3, 1.2, 2.35), (-2.3, 1.2, 2.35), '#2f6fa8'); bx(M, -1.9, 1.9, .2, .85, 0, .8, '#c9bfa6')
    n = 10 if lod < 2 else 4
    for k in range(n):
        w = 3.8 / n; x = -1.9 + k * w; c = [AGUAYO[(k + j) % 6] for j in range(4)]
        for j in range(4 if lod == 0 else 2): s = 1.1 / (4 if lod == 0 else 2); quad2(M, (x, -.88, .75 + j * s), (x + w * .9, -.88, .75 + j * s), (x + w * .9, -.88, .75 + (j + 1) * s), (x, -.88, .75 + (j + 1) * s), c[j])
        if lod < 2: bx(M, x + .02, x + w * .85, .28, .78, .8, .8 + R.uniform(.12, .4), R.choice(AGUAYO))
    quad2(M, (-1.95, .87, .02), (1.95, .87, .02), (1.95, .87, .8), (-1.95, .87, .8), '#c8285a'); return M


def camelid(M, x, y, a, s, col, lod, down=False, cloth=None, R=None):
    """A llama or alpaca, `s` its scale, heading `a`."""
    ca, sa = math.cos(a), math.sin(a); T = lambda p: (x + (p[0] * ca - p[1] * sa) * s, y + (p[0] * sa + p[1] * ca) * s, p[2] * s); n = seg(lod, 8, 6, 4)
    def tube(P, r):
        rings = []
        for (c, rr) in zip(P, r): rings.append([T((c[0] + math.cos(k / n * math.tau) * rr, c[1] + (math.sin(k / n * math.tau) * rr if c[3] == 'z' else 0), c[2] + (math.sin(k / n * math.tau) * rr if c[3] == 'y' else 0))) for k in range(n)])
        for A, B in zip(rings, rings[1:]):
            for k in range(n): quad2(M, A[k], A[(k + 1) % n], B[(k + 1) % n], B[k], col)
        M.face(rings[0], col); M.face(rings[0][::-1], col); M.face(rings[-1], col); M.face(rings[-1][::-1], col)
    tube([(0, -.62, .98, 'y'), (0, -.45, .98, 'y'), (0, .1, .97, 'y'), (0, .5, 1.0, 'y'), (0, .62, 1.02, 'y')], [.16, .3, .31, .28, .14])
    for px in (-.16, .16):
        for py in (-.4, .42): bar(M, T((px, py, .82)), T((px, py, 0)), .075 * s, col, 4 if lod else 5)
    if down: neck = [(0, .5, 1.1, 'z'), (0, .85, .75, 'z'), (0, 1.0, .35, 'z')]; head = (0, 1.08, .2)
    else: neck = [(0, .5, 1.1, 'z'), (0, .62, 1.45, 'z'), (0, .68, 1.75, 'z')]; head = (0, .74, 1.8)
    tube(neck, [.17, .12, .11]); h = head
    tube([(0, h[1] - .1, h[2], 'y'), (0, h[1] + .05, h[2] + .02, 'y'), (0, h[1] + .28, h[2] - .05, 'y')], [.1, .115, .05])
    for e in (-.07, .07): bar(M, T((e, h[1] - .05, h[2] + .08)), T((e * 1.3, h[1] - .08, h[2] + .28)), .025 * s, col, 3)
    bar(M, T((0, -.6, 1.05)), T((0, -.78, .85)), .07 * s, col, 4)
    if cloth and lod < 2:
        for k in range(4): z = [T((px, -.3 + k * .15, pz)) for px, pz in ((-.34, .92), (-.22, 1.24), (.22, 1.24), (.34, .92))]; w = [T((px, -.3 + (k + 1) * .15, pz)) for px, pz in ((-.34, .92), (-.22, 1.24), (.22, 1.24), (.34, .92))]; [quad2(M, z[j], w[j], w[j + 1], z[j + 1], cloth[k % len(cloth)]) for j in range(3)]


def llamas(lod):
    M = K.Mesh(f'llamas-{lod}')
    for x, y, a, s, c, d, cl in ((-1.6, .2, .4, 1, '#ece4d4', False, AGUAYO), (.8, .9, -.9, .96, '#8a5a3a', True, None), (2.2, -1.1, 1.9, 1.02, '#d8c3a0', False, AGUAYO[3:]), (-.2, -2.1, 2.6, .7, '#f1ebdf', True, None)): camelid(M, x, y, a, s, c, lod, d, cl)
    return M
def alpacas(lod):
    M = K.Mesh(f'alpacas-{lod}')
    for x, y, a, s, c, d in ((-2.2, 0, .9, .82, '#f3eee2', True), (-.4, 1.6, -.4, .8, '#b98a5c', True), (1.5, .1, 2.4, .84, '#f3eee2', False), (2.9, 1.9, -1.6, .78, '#5c4030', True), (.4, -1.9, 3.0, .6, '#e6d6bb', True)): camelid(M, x, y, a, s, c, lod, d)
    return M


def apacheta(lod):
    M = K.Mesh(f'apacheta-{lod}'); R = random.Random(35)
    for r, z, n in ((1.1, 0, 9), (.8, .35, 7), (.5, .7, 5), (.28, 1.05, 3), (.0, 1.35, 1)):
        for k in range(n if lod < 2 else max(1, n // 2)): a = k / n * math.tau + z; s = .34 - z * .1; cyl(M, math.cos(a) * r, math.sin(a) * r, z - .25 if z == 0 else z - .05, z + s, s, R.choice(['#9a9284', '#857c6f', '#aaa294']), 5, s * .6)
    for k in range(5 if lod < 2 else 0): a = k * 1.3; quad2(M, (math.cos(a) * .5, math.sin(a) * .5, .9), (math.cos(a) * .6, math.sin(a) * .6, .5), (math.cos(a + .3) * .7, math.sin(a + .3) * .7, .5), (math.cos(a + .25) * .5, math.sin(a + .25) * .5, .9), AGUAYO[k])
    return M


def adobes(lod):
    M = K.Mesh(f'adobes-{lod}'); R = random.Random(36)
    for i in range(6):
        for j in range(4):
            if lod == 2: continue
            bx(M, -2.4 + i * .5, -2.0 + i * .5, -1.2 + j * .62, -.75 + j * .62, 0, .14, R.choice([ADOBE, ADOBE_D, '#c49a72']), skip=('b',))
    for z in range(5): bx(M, 1.1, 2.6, -1.1 + (z % 2) * .06, .9 - (z % 2) * .06, z * .16, z * .16 + .145, [ADOBE, ADOBE_D][z % 2], skip=('b',) if z == 0 else ())
    if lod == 2: bx(M, -2.4, .6, -1.2, 1.1, 0, .1, ADOBE_D, skip=('b',))
    return M


def chicha(lod):
    M = K.Mesh(f'chicha-{lod}'); bar(M, (0, 0, -.3), (.9, 0, 3.6), .04, WOOD, 4); dome(M, .92, 0, 3.35, [(.02, 0), (.24, .15), (.28, .35), (.12, .55), (0, .6)], '#d0262c', seg(lod, 8, 6, 5)); return M


# ---------------------------------------------------------------------------------------------- Machu Picchu's road
def ingreso(lod):
    """The entrance: a stone and timber pavilion with a deep roof, turnstiles under it, a low wall either side."""
    M = K.Mesh(f'ingreso-{lod}'); R = random.Random(41); cols = [GRAN, GRAN_D, '#bfbaad', '#a8a397']
    for s in (-1, 1):
        bx(M, *sorted((s * 5.2, s * 8.5)), -3, 0, -1.5, 3, '#9c978a', skip=('b',)); stones(M, *sorted((s * 5.2, s * 8.5)), -.3, 3, .05, lod, R, cols); bx(M, *sorted((s * 8.5, s * 15)), -1, -.4, -1.5, 1.1, GRAN_D, skip=('b',)); stones(M, *sorted((s * 8.5, s * 15)), -.3, 1.1, -.35, lod, R, cols)
        bar(M, (s * 1.8, -.4, 0), (s * 1.8, -.4, 3.1), .14, WOOD_D, 6); bar(M, (s * 1.8, -2.6, 0), (s * 1.8, -2.6, 3.1), .14, WOOD_D, 6)
    gable(M, -9.2, 9.2, -3.6, .7, 3.05, 2.1, .6, '#7d6a4a', WOOD, along='x'); bx(M, -5.2, 5.2, -.1, .1, 2.6, 3.05, WOOD_D); bx(M, -3.4, 3.4, .1, .16, 2.35, 3.0, '#3f5a3c')
    if lod < 2:
        for k in range(6): x = -4.2 + k * 1.68; bx(M, x - .12, x + .12, -2.1, -.9, 0, 1.05, '#b9bec0'); [bar(M, (x + .12, -1.5, .85), (x + .75, -1.5 + d, .85 + e), .025, '#d5d8da', 4) for d, e in ((0, 0), (.25, -.4), (-.25, -.4))]
    return M


def bus(lod):
    M = K.Mesh(f'bus-{lod}'); n = seg(lod, 12, 8, 6); w = 1.15
    bx(M, -w, w, -4.2, 4.0, .45, 1.35, '#3f7f4a'); bx(M, -w, w, -4.2, 4.0, 1.35, 2.75, '#f1ede2'); bx(M, -w + .05, w - .05, -4.1, 3.9, 2.75, 2.9, '#e4e0d4'); bx(M, -w - .01, w + .01, -4.21, 4.01, 1.28, 1.4, '#e2b21f')
    for s in (-1, 1):
        if lod == 2: bx(M, *sorted((s * w, s * (w + .03))), -3.9, 3.7, 1.6, 2.45, GLASS)
        else: [bx(M, *sorted((s * w, s * (w + .03))), -3.95 + k * 1.28, -2.85 + k * 1.28, 1.6, 2.45, GLASS) for k in range(6)]
        for y in (-2.6, 2.7): tyre(M, s * (w - .12), y, .46, .46, .14, n)
        bar(M, (s * w, 4.0, 2.2), (s * (w + .3), 4.25, 2.1), .03, DARK, 4); bx(M, *sorted((s * (w + .24), s * (w + .36))), 4.2, 4.28, 1.8, 2.15, DARK)
        cyl(M, s * .8, 3.95, .7, .92, .13, '#f4efd8', 6)
    bx(M, -w + .08, w - .08, 4.0, 4.04, 1.45, 2.55, GLASS); bx(M, -w + .15, w - .15, -4.24, -4.2, 1.7, 2.45, GLASS); bx(M, -w, w, 4.0, 4.12, .4, .6, DARK); bx(M, -w, w, -4.3, -4.2, .4, .6, DARK); return M


def puente(lod):
    """A steel through truss, 46 m long and 7.6 m clear: the road runs along Y through it."""
    M = K.Mesh(f'puente-{lod}'); c, r = '#7f2f28', .13; L, w, h = 23, 4.3, 5.6; n = 8; n4 = 4
    for s in (-1, 1):
        x = s * w; Y = [-L + k * 2 * L / n for k in range(n + 1)]
        bx(M, x - .16, x + .16, -L, L, -.55, -.1, c); bx(M, x - .16, x + .16, Y[1], Y[-2], h, h + .3, c)
        for k in range(n + 1):
            if 0 < k < n: bar(M, (x, Y[k], -.1), (x, Y[k], h), r, c, n4)
            if k < n: a, b = (0, h) if k % 2 == 0 else (h, 0); bar(M, (x, Y[k], a), (x, Y[k + 1], b), r * 1.15, c, n4)
        bx(M, *sorted((x - s * .35, x - s * .28)), -L, L, .5, .62, '#d5d8da'); bx(M, *sorted((x - s * .35, x - s * .28)), -L, L, .95, 1.07, '#d5d8da')
    for k in range(1, n):
        y = -L + k * 2 * L / n; bar(M, (-w, y, h + .15), (w, y, h + .15), r, c, n4)
        if lod < 2 and k < n - 1: bar(M, (-w, y, h + .15), (w, y + 2 * L / n, h + .15), .07, c, n4); bar(M, (w, y, h + .15), (-w, y + 2 * L / n, h + .15), .07, c, n4)
    for s in (-1, 1):                                                                # its abutments, below the road
        bx(M, -w - .9, w + .9, *sorted((s * (L - .4), s * (L + 2.2))), -7, -.62, '#a39d90', skip=('b',))
    return M


# ---------------------------------------------------------------------------------------------- the Death Road
def choza(lod):
    M = K.Mesh(f'choza-{lod}'); R = random.Random(51); w, d, h = 2.6, 3.4, 2.3
    for s in (-1, 1): [bar(M, (s * w, y, -2.5), (s * w, y, h), .09, WOOD_D, 5) for y in (-d, 0)]
    bx(M, -w, w, -d, 0, -.05, .1, WOOD_D)
    n = 13 if lod < 2 else 1
    for k in range(n): a = -w + k * 2 * w / n; bx(M, a, a + 2 * w / n - (.02 if n > 1 else 0), -.06, 0, .1, h, R.choice(['#8a6a48', '#7c5c3c', '#96764f', '#6f9aa0']), skip=('b', 't')) if not 4 <= k <= 6 or n == 1 else None
    if n > 1: bx(M, -w + 4 * 2 * w / n, -w + 7 * 2 * w / n, -.5, -.44, .1, h, '#2c241d')
    for s in (-1, 1): bx(M, *sorted((s * w, s * (w - .06))), -d, 0, .1, h, '#7c5c3c', skip=('b',))
    bx(M, -w, w, -d, -d + .06, .1, h, '#6f5236'); P = [(-w - .4, 1.2, h - .1), (w + .4, 1.2, h - .1), (w + .4, -d - .4, h + .75), (-w - .4, -d - .4, h + .75)]; quad2(M, *P, '#9a7a62')
    if lod == 0:
        for k in range(14): x = -w - .35 + k * .44; quad2(M, (x, 1.21, h - .07), (x + .18, 1.21, h - .07), (x + .18, -d - .41, h + .78), (x, -d - .41, h + .78), ['#8a5a40', '#a5a39c'][k % 3 == 0])
    for s in (-1, 1): bar(M, (s * w, 1.05, -.6), (s * w, 1.05, h - .05), .07, WOOD, 5)
    bx(M, -w + .2, -.5, .25, .8, 0, .75, '#8f6f4a')
    if lod < 2: [bx(M, -w + .3 + k * .42, -w + .62 + k * .42, .32, .72, .75, 1.0, c) for k, c in enumerate(('#e8a21f', '#6a9a3a', '#d0432c', '#e8c840'))]
    return M


def mirador(lod):
    """A lookout on the outer edge: a timber deck on posts over the drop, its rail, a bench. The drop is on +Y."""
    M = K.Mesh(f'mirador-{lod}'); w, d = 5, 4
    n = 16 if lod == 0 else 1
    for k in range(n): a = -w + k * 2 * w / n; bx(M, a + (.02 if n > 1 else 0), a + 2 * w / n, 0, d, -.12, .02, ['#8f7050', '#83654a', '#9a7b5a'][k % 3])
    for x in (-w + .2, 0, w - .2): bar(M, (x, d - .3, -7), (x, d - .3, -.1), .16, WOOD_D, 5); bar(M, (x, .4, -3), (x, d - .3, -.2), .1, WOOD_D, 4)
    R_ = [(-w + .1, .2), (-w + .1, d - .1), (w - .1, d - .1), (w - .1, .2)]
    for a, b in zip(R_, R_[1:]):
        m = max(1, round(math.dist(a, b) / 1.6))
        for k in range(m + 1): p = (a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m); bar(M, (*p, 0), (*p, 1.1), .06, WOOD, 4)
        for z in (.55, 1.1): bar(M, (*a, z), (*b, z), .055, '#a88a62', 4)
    bx(M, -1, 1, 1.2, 1.6, .42, .5, '#a88a62'); [bx(M, x - .08, x + .08, 1.25, 1.55, 0, .42, WOOD_D) for x in (-.8, .8)]; return M


def camion(lod):
    """An old round-nosed lorry with a painted timber body, as the Yungas have them."""
    M = K.Mesh(f'camion-{lod}'); n = seg(lod, 12, 9, 6); b = '#c8322c'; w = 1.15
    bx(M, -.45, .45, -4.2, 3.6, .65, .9, DARK)
    for s in (-1, 1): tyre(M, s * .95, 2.6, .5, .5, .13, n); tyre(M, s * .9, -2.4, .5, .5, .24, n); bx(M, *sorted((s * .62, s * 1.18)), 2.0, 3.2, .98, 1.1, '#2a5fa8'); cyl(M, s * .72, 3.5, 1.0, 1.28, .15, '#f4efd8', 7)
    bx(M, -.55, .55, 2.0, 3.65, .9, 1.65, b); bx(M, -.4, .4, 3.65, 3.7, .95, 1.55, '#d5d8da'); bx(M, -w, w, .55, 2.0, .8, 1.7, b); bx(M, -w + .06, w - .06, .6, 1.85, 1.7, 2.45, '#f2c418'); bx(M, -w - .05, w + .05, .5, 2.05, 2.45, 2.56, b)
    bx(M, -w + .15, w - .15, 1.85, 1.9, 1.78, 2.36, GLASS); [bx(M, *sorted((s * (w - .06), s * (w - .02))), .75, 1.7, 1.78, 2.34, GLASS) for s in (-1, 1)]
    bx(M, -1.25, 1.25, -4.3, .4, .95, 1.1, WOOD_D)
    C = ['#2a5fa8', '#f2c418', '#c8322c', '#2f8f5a', '#f1ede2']
    for k in range(5 if lod < 2 else 2):
        z = 1.1 + k * (.34 if lod < 2 else .85); zz = z + (.31 if lod < 2 else .85)
        for s in (-1, 1): bx(M, *sorted((s * 1.19, s * 1.26)), -4.3, .4, z, zz, C[k])
        bx(M, -1.25, 1.25, -4.3, -4.23, z, zz, C[(k + 1) % 5]); bx(M, -1.25, 1.25, .33, .4, z, zz, C[(k + 2) % 5])
    bx(M, -1.1, 1.1, -4.1, .2, 1.1, 2.5, '#6a8a3c'); hip(M, -1.1, 1.1, -4.1, .2, 2.5, .5, 0, '#7a9a44')      # green bananas, heaped
    return M


def minibus(lod, col='#e9e6df'):
    M = K.Mesh(f'minibus-{lod}'); w = .85; n = seg(lod, 12, 8, 6)
    side = [(-2.25, .35), (-2.3, 1.2), (-2.2, 1.95), (1.3, 2.0), (1.95, 1.2), (2.2, 1.0), (2.25, .35)]
    for s in (-1, 1):
        q = [(s * w, y, z) for y, z in side]; M.face(q if s < 0 else q[::-1], col)
        for a, b in ((-2.05, -1.15), (-1.05, -.15), (-.05, .75)): bx(M, *sorted((s * w, s * (w + .02))), a, b, 1.2, 1.78, GLASS)
        q = [(s * (w + .015), y, z) for y, z in ((.85, 1.2), (.85, 1.78), (1.3, 1.78), (1.75, 1.2))]; M.face(q if s < 0 else q[::-1], GLASS); bx(M, *sorted((s * w, s * (w + .015))), -2.2, 2.1, .75, .95, '#2f8f6a')
        for y in (-1.45, 1.45): tyre(M, s * (w - .08), y, .32, .32, .1, n)
        cyl(M, s * .6, 2.2, .62, .8, .12, '#f4efd8', 6)
    for k, ((a, b), (c, d)) in enumerate(zip(side, side[1:])): M.quad((w, a, b), (w, c, d), (-w, c, d), (-w, a, b), GLASS if k in (1, 3) else col)
    bx(M, -w, w, 2.24, 2.36, .35, .5, DARK); bx(M, -w + .1, w - .1, -2, .9, 2.02, 2.1, DARK); [bx(M, -.6 + k * .5, -.2 + k * .5, -1.6 + k * .7, -1.0 + k * .7, 2.1, 2.45, c) for k, c in enumerate(('#2f6fa8', '#c8322c', '#8a6a48'))]; return M


def tranca(lod):
    """A checkpoint: a hut, a raised red and white pole beside the road."""
    M = K.Mesh(f'tranca-{lod}'); bx(M, -1.2, 1.2, -2.4, 0, -.6, 2.5, '#e9dfca', skip=('b',)); bx(M, -1.22, 1.22, -2.42, .02, -.6, .9, '#2f8f6a', skip=('b', 't')); bx(M, -1.6, 1.6, -2.8, .5, 2.5, 2.62, ZINC); window(M, .3, 0, 1.1, 1.0, .9, lod, None, WHITE)
    bx(M, 1.75, 2.05, .6, .9, -.4, 1.2, '#d5d8da'); n = 7
    for k in range(n): a, b = k / n, (k + 1) / n; f = lambda t: (1.9 + t * 1.6, .75, 1.1 + t * 5.2); bar(M, f(a), f(b), .07, ['#c8322c', '#f1ede2'][k % 2], 5)
    bx(M, 1.6, 1.9, .62, .88, .6, 1.1, '#8a8d8f'); return M


def izquierda(lod):
    """The road's own rule, on a board: keep to the left (an arrow, no words needed)."""
    M = K.Mesh(f'izquierda-{lod}'); [bar(M, (x, 0, -.4), (x, 0, 2.5), .045, '#8a8d8f', 5) for x in (-.5, .5)]
    bx(M, -.8, .8, .04, .08, 1.3, 2.6, '#f2c418'); bx(M, -.74, .74, .08, .085, 1.36, 2.54, DARK); bx(M, -.7, .7, .085, .09, 1.4, 2.5, '#f2c418')
    # seen from +Y, +X is on the reader's left
    bx(M, -.45, .15, .09, .1, 1.87, 2.03, DARK); M.face([(.12, .1, 1.65), (.5, .1, 1.95), (.12, .1, 2.25)][::-1], DARK); M.face([(.12, .1, 1.65), (.5, .1, 1.95), (.12, .1, 2.25)], DARK); return M


def rock(M, x, y, r, R, n):
    """One broken block: a tilted, uneven prism with a chipped top."""
    a0 = R.uniform(0, 6); P = [(math.cos(a0 + k / n * math.tau) * r * R.uniform(.7, 1.15), math.sin(a0 + k / n * math.tau) * r * R.uniform(.7, 1.15)) for k in range(n)]; lx, ly = R.uniform(-.3, .3) * r, R.uniform(-.3, .3) * r; C = ['#8a8072', '#776d60', '#9a9080', '#6f6a58']
    H = [r * R.uniform(.55, 1.1) for _ in P]; top = (x + lx, y + ly, r * R.uniform(1.0, 1.3))
    for k in range(n):
        q = (k + 1) % n; a, b = P[k], P[q]; u = lambda p, h: (x + p[0] * .8 + lx * .6, y + p[1] * .8 + ly * .6, h)
        M.quad((x + a[0], y + a[1], -.4), (x + b[0], y + b[1], -.4), u(b, H[q]), u(a, H[k]), R.choice(C)); M.face([u(a, H[k]), u(b, H[q]), top], R.choice(C))


def piedras(lod):
    M = K.Mesh(f'piedras-{lod}'); R = random.Random(56)
    for k in range((16, 9, 4)[lod]): rock(M, R.uniform(-2.4, 2.4), R.uniform(-1.6, .7), R.uniform(.2, .75) * (1 - k * .03), R, 5)
    return M


def hanging(name, lod, seed, w, cols, flower=None):
    """Plants hanging on a cut's face: arching fronds fanned out of a few roots, the rock behind them on -Y (the front is +Y)."""
    M = K.Mesh(f'{name}-{lod}'); R = random.Random(seed)
    for r in range((7, 5, 3)[lod]):
        x0, z0 = R.uniform(-w, w), R.uniform(-.2, 2.2); y0 = -z0 * .42
        for k in range((9, 6, 4)[lod]):
            a = -1.35 + 2.7 * k / max(1, (9, 6, 4)[lod] - 1) + R.uniform(-.15, .15); L = R.uniform(.7, 1.35); wd = R.uniform(.11, .19) * (1 + lod * .5); c = R.choice(cols); n = 3 if lod == 0 else 2; prev = None
            for j in range(n + 1):
                t = j / n; u = math.sin(a) * L * t; q = (x0 + u, y0 + .12 + math.cos(a * .7) * L * .75 * t, z0 + .55 * math.sin(t * 2.3) * L - t * t * L * .95); ww = wd * (1 - t * .85); s = (math.cos(a) * ww, -math.sin(a) * ww * .5)
                cur = ((q[0] - s[0], q[1] - s[1], q[2]), (q[0] + s[0], q[1] + s[1], q[2]))
                if prev: quad2(M, prev[0], prev[1], cur[1], cur[0], c)
                prev = cur
        if flower and lod < 2: cyl(M, x0, y0 + .35, z0 + .1, z0 + .75, .05, flower, 4, .02)
    return M
def helechos(lod): return hanging('helechos', lod, 57, 1.5, ['#3f6a2c', '#4d7a34', '#345a28', '#5d8a3c'])
def bejucos(lod): return hanging('bejucos', lod, 58, 2.2, ['#2f5a2a', '#47702f', '#3a6330', '#6a8f3f'], '#c8404a')


# ---------------------------------------------------------------------------------------------- the Salar de Uyuni
def saltwall(M, x0, x1, y0, y1, z0, z1, lod, R, bw=.5, bh=.3):
    """A wall of cut salt blocks: each with its brown yearly bands by tone."""
    C = [SALT, SALT, SALT_D, '#e6e1d6', '#ddd5c6']
    if lod == 2: bx(M, x0, x1, y0, y1, z0, z1, SALT_D, skip=('b',)); return
    rows = max(1, round((z1 - z0) / bh / (1 if lod == 0 else 2)))
    for k in range(rows): a, b = z0 + (z1 - z0) * k / rows, z0 + (z1 - z0) * (k + 1) / rows; i = .02 if k % 2 else 0; bx(M, x0 + i, x1 - i, y0 + i, y1 - i, a, b, R.choice(C), skip=('b',) if k == 0 else ())


def monumento(lod):
    """A rider and bicycle cut from salt: stacked blocks on a stepped plinth, 6 m high. An invented monument."""
    M = K.Mesh(f'monumento-{lod}'); R = random.Random(61)
    for s, z in ((5.2, 0), (4.5, .4), (3.8, .8)): saltwall(M, -s, s, -s * .42, s * .42, z - (.3 if z == 0 else 0), z + .4, lod, R)
    saltwall(M, -3.2, 3.2, -1, 1, 1.2, 2.4, lod, R); n = seg(lod, 20, 12, 8)
    def ring(x, z, r, t, c):                                                         # a wheel: a thick ring facing +Y
        for k in range(n):
            a, b = k / n * math.tau, (k + 1) / n * math.tau; P = [(x + math.cos(q) * rr, z + math.sin(q) * rr) for q in (a, b) for rr in (r, r - t)]
            col = c[k % 2]
            for y, f in ((.28, 1), (-.28, -1)): q = [(P[0][0], y, P[0][1]), (P[2][0], y, P[2][1]), (P[3][0], y, P[3][1]), (P[1][0], y, P[1][1])]; M.face(q[::-1] if f > 0 else q, col)
            M.quad((P[0][0], .28, P[0][1]), (P[2][0], .28, P[2][1]), (P[2][0], -.28, P[2][1]), (P[0][0], -.28, P[0][1]), col); M.quad((P[3][0], .28, P[3][1]), (P[1][0], .28, P[1][1]), (P[1][0], -.28, P[1][1]), (P[3][0], -.28, P[3][1]), col)
    c = (SALT, SALT_D); ring(-1.75, 3.55, 1.15, .28, c); ring(1.75, 3.55, 1.15, .28, c)
    def beam(a, b, t, col=SALT):
        (x0, z0), (x1, z1) = a, b; L = math.hypot(x1 - x0, z1 - z0); u, v = -(z1 - z0) / L * t, (x1 - x0) / L * t; Q = [(x0 - u, z0 - v), (x1 - u, z1 - v), (x1 + u, z1 + v), (x0 + u, z0 + v)]
        M.face([(x, .24, z) for x, z in Q][::-1], col); M.face([(x, -.24, z) for x, z in Q], col)
        for p, q in zip(Q, Q[1:] + Q[:1]): M.quad((p[0], .24, p[1]), (q[0], .24, q[1]), (q[0], -.24, q[1]), (p[0], -.24, p[1]), SALT_D); M.quad((p[0], -.24, p[1]), (q[0], -.24, q[1]), (q[0], .24, q[1]), (p[0], .24, p[1]), SALT_D)
    for a, b, t in (((-1.75, 3.55), (-.25, 3.4), .13), ((-.25, 3.4), (-.75, 5.0), .13), ((-.75, 4.8), (1.2, 4.95), .13), ((-.25, 3.4), (1.2, 4.9), .14), ((1.75, 3.55), (1.15, 5.2), .13), ((-1.75, 3.55), (-.75, 4.8), .1), ((1.1, 5.2), (1.6, 5.25), .12)): beam(a, b, t)
    beam((-.75, 5.2), (.05, 6.5), .34); beam((.05, 6.35), (1.4, 5.35), .15); beam((-.7, 5.15), (.35, 4.6), .22); beam((.35, 4.6), (-.2, 3.3), .17, SALT_D); bx(M, .05, .62, -.3, .3, 6.6, 7.2, SALT); bx(M, -.0, .7, -.33, .33, 7.05, 7.35, SALT_D); return M


def banderas(lod):
    """The travellers' flags: thirty poles on a ring of salt, every one with its own colours (plain bands, all invented but a few simple ones)."""
    M = K.Mesh(f'banderas-{lod}'); R = random.Random(62); C = ['#c8322c', '#f2c418', '#2f8f5a', '#2a5fa8', '#f4f5f0', '#e2762a', '#7ab0d8', '#1d2a44', '#8a2f4a']
    cyl(M, 0, 0, -.3, .5, 6.5, SALT_D, seg(lod, 20, 14, 8), 5.6); cyl(M, 0, 0, .5, 1.0, 4.4, SALT, seg(lod, 18, 12, 8), 3.6)
    for k in range((30, 30, 16)[lod]):
        a = k * 2.39996; r = .8 + 4.6 * math.sqrt(k / 30); x, y = math.cos(a) * r, math.sin(a) * r; z = 1 if r < 3.7 else .5; h = R.uniform(4.2, 6.2); bar(M, (x, y, z - .2), (x, y, z + h), .03, '#b9bec0', 3); w = R.uniform(1.2, 1.6); t = z + h - .05; d = .9; c = R.sample(C, 3); hz = R.random() < .55; n = 3 if lod < 2 else 1
        if R.random() < .12: c = ['#c8322c', '#f2c418', '#2f8f5a']; hz = True     # Bolivia's own, here and there
        ax, ay = math.cos(.5 + R.uniform(-.2, .2)), math.sin(.5); wv = lambda u: math.sin(u * 5 + k) * .14
        for j in range(3):
            for i in range(n):
                u0, u1 = i / n, (i + 1) / n
                if hz: z0, z1, cc = t - d * (j + 1) / 3, t - d * j / 3, c[j]; p, q = u0, u1
                else:
                    if i: continue
                    z0, z1, cc = t - d, t, c[j]; p, q = j / 3, (j + 1) / 3
                P = [(x + ax * w * e - ay * wv(e), y + ay * w * e + ax * wv(e)) for e in (p, q)]; quad2(M, (*P[0], z0 - p * .1), (*P[1], z0 - q * .1), (*P[1], z1 - q * .1), (*P[0], z1 - p * .1), cc)
    return M


def hotelsal(lod):
    M = K.Mesh(f'hotelsal-{lod}'); R = random.Random(63); w, d, h = 11, 8, 3.1
    saltwall(M, -w, w, -d, 0, -.2, h, lod, R); bx(M, -3.2, 3.2, 0, 2.6, h - .35, h, WOOD_D); [saltwall(M, x - .3, x + .3, 2.0, 2.6, -.2, h - .35, lod, R) for x in (-2.8, 2.8)]
    gable(M, -w, w, -d, 0, h, 2.5, .7, THATCH, SALT_D, along='x'); quad2(M, (-3.6, 3.0, h), (3.6, 3.0, h), (3.6, -.6, h + .7), (-3.6, -.6, h + .7), THATCH)
    arch(M, 0, 0, 0, 1.5, 2.4, '#4a3322', lod, .06, SALT_S); [window(M, x, 0, 1.1, 1.2, 1.1, lod, None, '#8f6f4a') for x in (-8.6, -5.6, 5.6, 8.6)]
    if lod < 2:
        for x in (-7, 7): saltwall(M, x - .9, x + .9, 1.4, 1.9, 0, .45, lod, R)
    return M


def montones(lod):
    M = K.Mesh(f'montones-{lod}'); R = random.Random(64)
    for j in range(3):
        for i in range(4):
            x, y, r = -7.2 + i * 4.8 + R.uniform(-.3, .3), -4.4 + j * 4.4 + R.uniform(-.3, .3), R.uniform(1.15, 1.45); n = seg(lod, 12, 9, 6); cyl(M, x, y, -.1, r * .35, r, '#f6f4ee', n, r * .8); cyl(M, x, y, r * .35, r * 1.05, r * .8, '#fbfaf6', n, .12)
    return M


def camioneta(lod, col='#8f9a8a'):
    """A salt-flat 4x4: a long estate with its roof stacked with bags and fuel under a tarp."""
    M = K.Mesh(f'camioneta-{lod}'); w = .92; n = seg(lod, 12, 9, 6)
    side = [(-2.25, .55), (-2.3, 1.15), (-2.1, 1.85), (.55, 1.9), (1.0, 1.25), (2.2, 1.12), (2.3, .9), (2.3, .55)]
    for s in (-1, 1):
        q = [(s * w, y, z) for y, z in side]; M.face(q if s < 0 else q[::-1], col)
        for a, b in ((-2.0, -1.2), (-1.1, -.25), (-.15, .42)): bx(M, *sorted((s * w, s * (w + .015))), a, b, 1.25, 1.75, GLASS)
        bx(M, *sorted((s * w, s * (w + .02))), -2.2, 2.2, .62, .8, '#5c655a')
        for y in (-1.45, 1.5): tyre(M, s * (w - .06), y, .4, .4, .13, n)
        cyl(M, s * .66, 2.26, .88, 1.06, .12, '#f4efd8', 6)
    for k, ((a, b), (c, d)) in enumerate(zip(side, side[1:])): M.quad((w, a, b), (w, c, d), (-w, c, d), (-w, a, b), GLASS if k in (1, 3) else col)
    bx(M, -w, w, 2.3, 2.42, .55, .75, DARK); tyre(M, 0, -2.42, 1.05, .36, .1, n); bx(M, -w + .08, w - .08, -2.0, .4, 1.95, 2.0, DARK); bx(M, -w + .15, w - .15, -1.9, .1, 2.0, 2.45, '#2f6fa8'); [bx(M, x - .16, x + .16, .12, .36, 2.0, 2.42, '#c8322c') for x in (-.5, 0, .5)]; return M


def camionsal(lod):
    M = K.Mesh(f'camionsal-{lod}'); n = seg(lod, 12, 9, 6); w = 1.2
    bx(M, -.5, .5, -4.6, 3.4, .7, .95, DARK); bx(M, -w, w, 1.9, 3.6, .85, 2.6, '#3f7fa8'); bx(M, -w + .1, w - .1, 3.6, 3.64, 1.75, 2.5, GLASS); bx(M, -w, w, 3.6, 3.75, .6, .9, '#d5d8da')
    for s in (-1, 1):
        bx(M, *sorted((s * w, s * (w + .02))), 2.3, 3.4, 1.75, 2.45, GLASS); bx(M, *sorted((s * 1.22, s * 1.3)), -4.7, 1.6, 1.05, 1.95, '#8f6f4a'); cyl(M, s * .85, 3.62, 1.1, 1.3, .13, '#f4efd8', 6)
        for y in (-3.4, -2.3, 2.6): tyre(M, s * .98, y, .5, .5, .18, n)
    bx(M, -1.3, 1.3, -4.7, 1.6, .95, 1.05, WOOD_D); bx(M, -1.3, 1.3, -4.75, -4.67, 1.05, 1.95, '#8f6f4a'); bx(M, -1.22, 1.22, 1.55, 1.62, 1.05, 2.2, '#8f6f4a'); hip(M, -1.2, 1.2, -4.6, 1.5, 1.85, .85, 0, '#f6f4ee'); return M


def mesasal(lod):
    M = K.Mesh(f'mesasal-{lod}'); R = random.Random(66); saltwall(M, -.3, .3, -.3, .3, 0, .7, lod, R); bx(M, -.9, .9, -.55, .55, .7, .82, SALT)
    for x, y in ((-1.35, 0), (1.35, 0), (-.4, 1.0), (.5, 1.0), (0, -1.0)): saltwall(M, x - .24, x + .24, y - .24, y + .24, 0, .45, lod, R)
    if lod < 2: bx(M, -.88, .88, -.2, .2, .82, .835, AGUAYO[0]); bx(M, -.88, .88, -.08, .08, .835, .845, AGUAYO[1])
    return M


def bloques(lod):
    M = K.Mesh(f'bloques-{lod}'); R = random.Random(67)
    for x, y, a, b, h in ((-1.8, 0, .9, .6, 1.2), (.1, .2, .9, .6, .9), (1.9, -.1, .9, .6, 1.5)): saltwall(M, x - a, x + a, y - b, y + b, -.05, h, lod, R, .4, .3)
    return M


def flamencos(lod):
    M = K.Mesh(f'flamencos-{lod}'); R = random.Random(68); n = seg(lod, 7, 5, 4)
    for k in range(11 if lod < 2 else 7):
        x, y, a = R.uniform(-6, 6), R.uniform(-4, 4), R.uniform(0, math.tau); c = R.choice(['#f0a8a8', '#f4c2bd', '#ee9a9c']); ca, sa = math.cos(a), math.sin(a); f = lambda u, z: (x + ca * u, y + sa * u, z); h = R.uniform(.5, .62)
        bar(M, f(0, -.1), f(0, h), .014, '#d88a80', 3); bar(M, f(.05, -.1), f(.02, h), .014, '#d88a80', 3); dome(M, x, y, h - .02, [(.03, 0), (.15, .07), (.17, .16), (.09, .27), (0, .3)], c, n); bar(M, f(-.1, h + .16), f(-.32, h + .06), .05, '#2a2422' if k % 3 == 0 else c, 4)
        if k % 2: P = [f(.12, h + .15), f(.28, h + .4), f(.2, h + .62), f(.34, h + .66)]
        else: P = [f(.12, h + .15), f(.3, h + .28), f(.4, h - .1), f(.42, .06)]
        for p, q in zip(P, P[1:]): bar(M, p, q, .026, c, 4)
        bar(M, P[-1], (P[-1][0] + ca * .1, P[-1][1] + sa * .1, P[-1][2] - .07), .022, '#2a2422', 3)
    return M


def vagon(lod):
    """An old railway carriage left on a length of rusty track."""
    M = K.Mesh(f'vagon-{lod}'); n = seg(lod, 10, 8, 6); bx(M, -9, 9, -1.6, 1.6, -.4, .06, '#9a8c74', skip=('b',)); [bx(M, -9, 9, s * .5 - .04, s * .5 + .04, .06, .22, RUST) for s in (-1, 1)]
    bx(M, -7.5, 7.5, -1.25, 1.25, .85, 2.0, '#7f3f30'); bx(M, -7.5, 7.5, -1.25, 1.25, 2.0, 3.1, '#b98f62'); P = [(-1.4, 3.1), (-1.0, 3.45), (0, 3.6), (1.0, 3.45), (1.4, 3.1)]
    for (a, b), (c, d) in zip(P, P[1:]): quad2(M, (-7.8, a, b), (7.8, a, b), (7.8, c, d), (-7.8, c, d), '#8a6a56')
    for s in (-1, 1): [bx(M, -6.9 + k * 1.75, -5.9 + k * 1.75, *sorted((s * 1.25, s * 1.28)), 2.15, 2.9, GLASS) for k in range(8 if lod < 2 else 4)]
    for x in (-5, 5): [wheel(M, x + d, y, .55, .4, '#4a3a32', n, .05, 'y') for d in (-.9, .9) for y in (-.5, .5)]; bx(M, x - 1.4, x + 1.4, -.8, .8, .5, .85, '#3f332c')
    return M


PARKED = []
KITS = {
    'valle': [fortaleza, colcas, iglesia, muroinca, portada, mototaxi, tren, maiz, quinua, barbecho, puesto, llamas, alpacas, apacheta, adobes, chicha, minibus],
    'machu': [helechos, bejucos, ciudadela, ciudadelab, ciudadelac, ingreso, bus, puente, llamas, puesto, mototaxi, muroinca],
    'yungas': [helechos, bejucos, choza, mirador, camion, minibus, tranca, izquierda, apacheta, piedras],
    'uyuni': [monumento, banderas, hotelsal, montones, camioneta, camionsal, mesasal, bloques, flamencos, vagon, llamas, iglesia, puesto, adobes],
}


def main():
    for kit, fns in KITS.items():
        if len(sys.argv) > 1 and kit not in sys.argv[1:]: continue
        import re; only = os.environ.get('BIKEFREE_ONLY'); fns = [f for f in fns if not only or re.fullmatch(only, f'an_{f.__name__}')]   # ([vehicles plan V3] a vehicles-only rebuild need not draw the rest, nor fetch its map)
        if not fns: continue
        assets = {f'an_{f.__name__}': tuple([f(l).obj()] for l in range(3)) for f in fns}
        K.export_lods(f'models/andes/{kit}.json', assets, scale=50, note=f'The Peru and Bolivia row ({kit}) — tools/blender/andes/andes.py')


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()

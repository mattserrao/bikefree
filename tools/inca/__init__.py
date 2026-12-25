"""Inca building parts in numpy, for any route in the Andes: farming terraces laid over a height function, houses with gables (bare or thatched), storehouses, a round tower, walls of fitted blocks, stairs, a double-jamb gateway, a sun stone.
Everything stands in metres, y up, x east, z south; stone goes into one mesh (name it …_ashlar: the engine lays fitted stone on it), lawns into another (…_cesped: turf), thatch and wood into a third. [machupicchu treatment, 25 Dec 2026]
    from inca import terraces, house, qolqa, tower, blocks, stairs, gateway"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pittsburgh_kit import M, rgb
import shapely
from shapely.geometry import Polygon, MultiPolygon, LineString, box as sbox
mix = lambda a, b, k: rgb(a) * (1 - k) + rgb(b) * k; hx = lambda c: '#%02x%02x%02x' % tuple(int(v) for v in np.clip(c, 0, 255))
GRANITE, GRANITED, GRANITEL = '#837f76', '#686459', '#99948b'
LAWN = ('#5f7834', '#768c42', '#546c2e'); THATCH, THATCHD, WOOD = '#a88d57', '#7d6640', '#6a4f35'


def polys(g):
    if g.is_empty: return []
    return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 1.5]


def flat(m, p, y, cols, seed=0, cell=13.):
    """a level lawn over a shape, its green a little different from place to place"""
    x0, z0, x1, z1 = p.bounds; bits = [p] if cell is None else [q for i in range(int(x0 // cell), int(x1 // cell) + 1) for j in range(int(z0 // cell), int(z1 // cell) + 1) for q in polys(p.intersection(sbox(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)))]
    for q in bits:
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            v = np.array(t.exterior.coords)[:3]
            if (v[1][0] - v[0][0]) * (v[2][1] - v[0][1]) - (v[1][1] - v[0][1]) * (v[2][0] - v[0][0]) > 0: v = v[::-1]
            f = lambda a, b: .5 + .5 * math.sin(a / 21. + 1.7 * math.sin(b / 17. + seed)) * math.cos(b / 27. - a / 39.); c = [mix(cols[0], cols[1], f(a, b)) * (.93 + .10 * f(b * 2.3, a * 1.9)) for a, b in v]; m.add([(a, y, b) for a, b in v], [(0, 1, 0)] * 3, np.array(c), [0, 1, 2])


def face(m, a, b, lo, hi, col, g, foot=.70, course=None):
    """one stretch of wall between two places, its outside to the left of a → b seen from above (x east, z south); darker at the foot"""
    (ax, az), (bx, bz) = a, b; L = math.hypot(bx - ax, bz - az)
    if L < .05: return
    n = np.array([(bz - az) / L, 0, -(bx - ax) / L]); c = rgb(col) * (.95 + .09 * g.random()); y = [lo, hi]; k = [foot, 1.05]
    V, N, Cc, I = [], [], [], []
    for yy, kk in zip(y, k): V += [(ax, yy, az), (bx, yy, bz)]; N += [n, n]; Cc += [c * kk, c * kk]
    for j in range(len(y) - 1): o = 2 * j; I += [o, o + 2, o + 1, o + 1, o + 2, o + 3]
    m.add(V, N, np.array(Cc), I)


def rim(m, stone, p, y, low, cols, g, far, cap=.34, along=5.5, holes=True, raise_=.0):
    """the retaining wall round a lawn: stone down to low(x, z), a course of pale coping along its edge"""
    for ring in [p.exterior] + (list(p.interiors) if holes else []):
        R = np.array(LineString(ring.coords).segmentize(along).coords); ccw = shapely.is_ccw(ring) if ring is p.exterior else not shapely.is_ccw(ring)
        if (ring is p.exterior) == bool(shapely.is_ccw(ring)): R = R[::-1]      # (outside on the left)
        yield_ = [low(x, z) for x, z in R]
        for i in range(len(R) - 1):
            a, b = R[i], R[i + 1]; lo = min(yield_[i], yield_[i + 1])
            if lo > y - .25: continue
            face(stone, a, b, lo, y + raise_, cols[int(g.integers(len(cols)))], g)
            if far < 1 and cap:
                d = b - a; L = math.hypot(*d)
                if L < .4: continue
                q = np.array([-d[1], d[0]]) / L * cap; h = y + .13 + raise_; c = rgb(GRANITEL) * (.86 + .22 * g.random()); A, B, E, F = (a[0], h, a[1]), (b[0], h, b[1]), (b[0] + q[0], h, b[1] + q[1]), (a[0] + q[0], h, a[1] + q[1]); stone.quad(A, F, E, B, c); face(stone, a, b, y + raise_ - .02, h, GRANITEL, g, 1.0)


def terraces(lawn, stone, height, region, level, step, far, seed=1, cols=(GRANITE, '#89837a', '#969084'), green=LAWN, grid=1., low=None, drop=2.2, smooth=(.6, 1.1, 2.2), cell=13., skip=None):
    """Farming terraces over a hill: height(x, z) cut into level lawns `step` apart, every lawn's edge a wall. region: a shapely shape (x, z)."""
    import contourpy; g = np.random.default_rng(seed); x0, z0, x1, z1 = region.bounds; X, Z = np.arange(x0 - 3, x1 + 4, grid), np.arange(z0 - 3, z1 + 4, grid); H = height(*np.meshgrid(X, Z)); G = contourpy.contour_generator(X, Z, H, fill_type='OuterOffset'); ks = range(int(math.floor((H.min() - level) / step)), int(math.ceil((H.max() - level) / step)) + 1); out = []
    for k in ks:
        P, O = G.filled(level + k * step, level + (k + 1) * step); y = level + k * step
        for pts, off in zip(P, O):
            r = [pts[a:b] for a, b in zip(off, off[1:])]; s = Polygon(r[0], [q for q in r[1:] if len(q) > 3]).buffer(0).simplify(smooth[far]).buffer(0).intersection(region)
            for p in polys(s):
                if p.area < (9, 14, 60)[far] or (skip and skip(p, y)): continue
                out.append((p, y)); flat(lawn, p, y, green, seed + k, cell if far < 2 else None); rim(lawn, stone, p, y, low or (lambda x, z: y - step - drop), cols, g, far, along=(9, 18, 40)[far])
    return out


CROPS = {'maiz': (('#4f7d28', '#7ba338'), 1.9, '#d8bd62', 5), 'quinua': (('#7d8a34', '#a89a3c'), 1.15, '#dfa93a', 6), 'kiwicha': (('#6d5a34', '#8c5a3a'), 1.2, '#b23a34', 6), 'papa': (('#3f6d2c', '#5c8a3a'), .62, '#d9d0e6', 6)}      # maize, golden quinoa, red amaranth, potatoes in flower


def crop(kind, far, L=5.2, rows=2):
    """a strip of one crop, L long on x, `rows` rows deep: narrow leaves that arch, a plume or tassel on each stem"""
    m = M(4); (c0, c1), h, top, n = CROPS[kind]; g = np.random.default_rng(len(kind)); every = (.52, .95, 1.3)[far]
    for r in range(rows):
        for i in range(int(L / every)):
            x, z = -L / 2 + (i + .5) * every + g.normal(0, .05), (r - (rows - 1) / 2) * .75 + g.normal(0, .06); H = h * (.82 + .32 * g.random()); a0 = g.random() * 6.28; wide = (1.35, 1.9, 2.6)[far]
            if far == 2: a = a0 % 1.5 - .7; dx, dz = math.cos(a) * .55, math.sin(a) * .55; m.quad((x - dx, -.1, z - dz), (x + dx, -.1, z + dz), (x + dx * .7, H * .8, z + dz * .7), (x - dx * .7, H * .8, z - dz * .7), mix(c0, c1, g.random()), both=True); m.rod((x, H * .7, z), (x, H, z), .22, .05, 3, top); continue
            k = (n, 4)[far]; far or m.rod((x, -.1, z), (x, H * .8, z), .03 * wide, .02 * wide, 3, c0)
            for q in range(k):
                a = a0 + q * 2.4; y0 = H * (.10 + .62 * q / k); l = (.52 if kind == 'maiz' else .30) * (1.1 - .4 * q / k) * (.8 + .4 * g.random()); ca, sa = math.cos(a), math.sin(a); w = (.05 if kind == 'maiz' else .10) * wide; up = H * (.20 if kind == 'maiz' else .12); col = mix(c0, c1, .2 + .8 * g.random()); A, B, C = (x, y0, z), (x + ca * l * .55, y0 + up, z + sa * l * .55), (x + ca * l, y0 + up * (.35 if kind == 'maiz' else .9), z + sa * l)
                m.quad((A[0] - sa * w * .5, A[1], A[2] + ca * w * .5), (A[0] + sa * w * .5, A[1], A[2] - ca * w * .5), (B[0] + sa * w, B[1], B[2] - ca * w), (B[0] - sa * w, B[1], B[2] + ca * w), col, both=True); (far or kind != 'maiz') or m.quad((B[0] - sa * w, B[1], B[2] + ca * w), (B[0] + sa * w, B[1], B[2] - ca * w), (C[0] + sa * w * .15, C[1], C[2] - ca * w * .15), (C[0] - sa * w * .15, C[1], C[2] + ca * w * .15), col * 1.1, both=True)
            if kind == 'papa':
                if g.random() < .5: m.ball(x, H * .95, z, .08 * wide, top, 4, sy=.7)
            elif kind == 'maiz': [m.rod((x, H * .78, z), (x + .14 * math.cos(a0 + e * 2.1), H, z + .14 * math.sin(a0 + e * 2.1)), .02 * wide, .012 * wide, 3, top) for e in range(3 if far == 0 else 1)]; m.rod((x + .06, H * .42, z), (x + .13, H * .60, z + .03), .045, .025, 5, '#c9c26a')
            else: m.rod((x, H * .62, z), (x + .03, H * .86, z), .075 * wide, .10 * wide, 5, top); m.rod((x + .03, H * .86, z), (x + .06, H * 1.04, z), .10 * wide, .02, 5, hx(mix(top, '#ffffff', .12)))
    return m


def beds(region, height, level, step, near, reach, L=5.2, inset=1.6, grid=1.):
    """where strips of crops stand: along the wall's edge of every level lawn within `reach` of the road; near(x, z) = metres off it → (x, z, y, yaw in degrees for the engine, kind)"""
    out = []
    for p, y in terraces(M(3), M(3), height, region, level, step, 2, grid=grid, cell=None):
        for part in polys(p.buffer(-inset)):
            for ring in [part.exterior]:
                n = int(ring.length // (L * 1.04))
                for i in range(n):
                    a, b = ring.interpolate(i * L * 1.04), ring.interpolate(i * L * 1.04 + L); x, z = (a.x + b.x) / 2, (a.y + b.y) / 2; d = math.hypot(b.x - a.x, b.y - a.y); mid = ring.interpolate(i * L * 1.04 + L / 2)
                    if d < L * .93 or mid.distance(LineString([a, b])) > .5 or near(x, z) > reach: continue
                    out.append((x, z, y, math.degrees(math.atan2(-(b.y - a.y), b.x - a.x)), list(CROPS)[(int(round(y / step)) * 3 + int(x) // 45) % 4]))
    return out


def wallpiece(m, a, b, lo, hi, t, col, g, ends=True):      # a free wall t thick, both faces, top and ends
    (ax, az), (bx, bz) = a, b; L = math.hypot(bx - ax, bz - az)
    if L < .05: return
    nx, nz = (bz - az) / L * t / 2, -(bx - ax) / L * t / 2; lo0, lo1 = lo if hasattr(lo, '__len__') else (lo, lo); hi0, hi1 = hi if hasattr(hi, '__len__') else (hi, hi); c = rgb(col) * (.88 + .22 * g.random())
    A, B, C, D = (ax + nx, az + nz), (bx + nx, bz + nz), (bx - nx, bz - nz), (ax - nx, az - nz)
    for (p, q, l0, l1, h0, h1) in ((A, B, lo0, lo1, hi0, hi1), (C, D, lo1, lo0, hi1, hi0), (B, C, lo1, lo1, hi1, hi1), (D, A, lo0, lo0, hi0, hi0))[:4 if ends else 2]:
        L2 = math.hypot(q[0] - p[0], q[1] - p[1]) or 1; n = ((q[1] - p[1]) / L2, 0, -(q[0] - p[0]) / L2); m.add([(p[0], l0, p[1]), (q[0], l1, q[1]), (q[0], h1, q[1]), (p[0], h0, p[1])], [n] * 4, np.array([c * .72, c * .72, c, c]), [0, 2, 1, 0, 3, 2])
    m.quad((D[0], hi0, D[1]), (C[0], hi1, C[1]), (B[0], hi1, B[1]), (A[0], hi0, A[1]), rgb(GRANITEL) * (.92 + .1 * g.random()))


def house(soft, stone, x, z, y, w, d, yaw, g, far, roof=False, h=3.0, pitch=.95, t=.8, deep=1.6, doors=2, back=True, floor=True, wear=0.):
    """A house on the plan: w along its front, d deep, the front to local −z turned by yaw; steep gables at both ends, doorways in front, bare of its roof unless `roof`."""
    ca, sa = math.cos(yaw), math.sin(yaw); T = lambda a, b: (x + a * ca + b * sa, z - a * sa + b * ca); W, D = w / 2, d / 2; gh = D * pitch * 1.9; lo = y - deep; C = lambda: (GRANITE, '#878177', '#98927f')[int(g.integers(3))]
    worn = lambda: 1 - wear * g.random()
    for s in (-1, 1):      # the gables
        e = s * (W - t / 2); H = gh * (1 if roof else worn())
        if far < 2: [wallpiece(stone, T(e, a * D), T(e, 0), lo, (y + h, y + h + H), t, C(), g, False) for a in (-1, 1)]
        else: wallpiece(stone, T(e, -D), T(e, D), lo, y + h + H * .5, t, C(), g)
    if back: wallpiece(stone, T(-W, D - t / 2), T(W, D - t / 2), lo, y + h * worn(), t, C(), g, False)
    f = -D + t / 2
    if far == 0 and doors:
        q = -W; dw = .62
        for k in range(doors):
            c = -W + w * (k + 1) / (doors + 1) if doors > 1 else 0; wallpiece(stone, T(q, f), T(c - dw, f), lo, y + h, t, C(), g); wallpiece(stone, T(c - dw, f), T(c + dw, f), y + 2.05, y + h, t, GRANITEL, g); q = c + dw
        wallpiece(stone, T(q, f), T(W, f), lo, y + h, t, C(), g)
    else: wallpiece(stone, T(-W, f), T(W, f), lo, y + h * (1 if roof else .9), t, C(), g)
    if floor: a = [T(p * (W - .1), q * (D - .1)) for p, q in ((-1, -1), (-1, 1), (1, 1), (1, -1))]; soft.quad(*[(p[0], y + .06, p[1]) for p in a], '#7d8a45')
    if roof:
        ox, oz = .55, .85; e0 = h - oz * pitch * 1.9; top = h + gh + .35
        for s in (-1, 1):
            n = (4, 2, 1)[far]
            for k in range(n):
                k0, k1 = k / n, (k + 1) / n; z0, z1 = s * (D + oz) * (1 - k0), s * (D + oz) * (1 - k1); y0, y1 = y + e0 + (top - e0) * k0, y + e0 + (top - e0) * k1; lip = .13 if far < 2 and k else 0
                a, b, c, q = T(-W - ox, z0), T(W + ox, z0), T(W + ox, z1), T(-W - ox, z1); col = mix(THATCH, THATCHD, .15 + .5 * g.random()); V = [(a[0], y0 + lip, a[1]), (b[0], y0 + lip, b[1]), (c[0], y1 + .10, c[1]), (q[0], y1 + .10, q[1])]; soft.quad(*(V if s < 0 else V[::-1]), col); soft.quad(*(V[::-1] if s < 0 else V), rgb(THATCHD) * .55)
        if far < 2:
            for s in (-1, 1): p, q, r = T(s * (W + ox), -D - oz), T(s * (W + ox), D + oz), T(s * (W + ox), 0); soft.quad((p[0], y + e0, p[1]), (p[0], y + e0 - .28, p[1]), (r[0], y + top - .30, r[1]), (r[0], y + top + .1, r[1]), rgb(THATCHD) * .8, both=True); soft.quad((q[0], y + e0, q[1]), (q[0], y + e0 - .28, q[1]), (r[0], y + top - .30, r[1]), (r[0], y + top + .1, r[1]), rgb(THATCHD) * .8, both=True)
            p, q = T(-W - ox - .1, 0), T(W + ox + .1, 0); soft.rod((p[0], y + top + .1, p[1]), (q[0], y + top + .1, q[1]), .20, .20, 6, THATCHD)


def qolqa(soft, stone, x, z, y, yaw, g, far, w=8.5, d=6.2): house(soft, stone, x, z, y, w, d, yaw, g, far, True, h=4.9, pitch=.86, doors=3)


def tower(stone, x, z, y, r, h, g, far, open_=.9, yaw=0., t=1., deep=3.):
    """a curved wall of fine stone, open at the back"""
    n = (22, 14, 8)[far]
    for k in range(n): a0, a1 = [yaw + (-math.pi + open_ / 2) + (2 * math.pi - open_) * q / n for q in (k, k + 1)]; wallpiece(stone, (x + math.sin(a0) * r, z + math.cos(a0) * r), (x + math.sin(a1) * r, z + math.cos(a1) * r), y - deep, y + h, t, GRANITEL if k % 3 else '#9d978a', g)


def blocks(m, x0, x1, y0, y1, z, g, far, cols=(GRANITE, GRANITEL, '#857f74'), lean=.10, size=1.05, out=.10):
    """Fitted many-cornered blocks on a wall's face (front −z), each a cushion with a thin dark joint round it; the wall leans back a little."""
    rows = max(1, round((y1 - y0) / size)); back = lambda y: z + (y - y0) * lean
    m.quad((x0, y0, back(y0) + .03), (x0, y1, back(y1) + .03), (x1, y1, back(y1) + .03), (x1, y0, back(y0) + .03), rgb(GRANITED) * .55)
    if far == 2: m.quad((x0, y0, back(y0) - .02), (x0, y1, back(y1) - .02), (x1, y1, back(y1) - .02), (x1, y0, back(y0) - .02), rgb(cols[0]) * .92); return
    Y = [y0 + (y1 - y0) * k / rows for k in range(rows + 1)]; wob = lambda a, b: .16 * math.sin(a * 1.9 + b * 2.7)
    for j in range(rows):
        x = x0; k = 0
        while x < x1 - .05:
            w = size * (.85 + .95 * g.random()); x2 = x1 if x1 - x - w < size * .5 else x + w; e = .035; pts = []
            for a, b in ((x, Y[j]), (x, Y[j + 1]), (x2, Y[j + 1]), (x2, Y[j])):
                yy = b + (wob(a, b) if y0 + .1 < b < y1 - .1 else 0); pts.append([a + e * (1 if a == x else -1), yy + e * (1 if b == Y[j] else -1)])
            P = np.array(pts); c = P.mean(0); I = c + (P - c) * .80; o = out * (.7 + .6 * g.random()); col = rgb(cols[int(g.integers(len(cols)))]) * (.86 + .24 * g.random())
            F = [(p[0], p[1], back(p[1])) for p in P]; Q = [(p[0], p[1], back(p[1]) - o) for p in I]; m.quad(*Q, col)
            if far == 0: [m.quad(F[i], F[(i + 1) % 4], Q[(i + 1) % 4], Q[i], col * (1.08 if i == 1 else .74 if i == 3 else .9)) for i in range(4)]
            else: m.quad(*[(p[0], p[1], back(p[1]) - o * .5) for p in P], col * .9)
            x = x2; k += 1


def gateway(stone, soft, g, far, w=7.4, foot=6.6, h=6.2, thick=2.2, wing=5.):
    """The way in: a doorway that narrows upward, its jamb cut twice, a lintel of one stone, a wall of fitted blocks on both sides and a thatched watch-house on each. Its middle on the road, front −z."""
    top = foot * .86
    for s in (-1, 1):
        q = M(3); a, b = foot / 2, foot / 2 + wing; blocks(q, a, b, -1.2, h, -thick / 2, g, far); blocks(q, -b, -a, -1.2, h, -thick / 2, g, far) if False else None
        V, N = np.array(q.V), np.array(q.N); V[:, 0] = np.where(V[:, 0] <= a + .15, V[:, 0] - (V[:, 1] / h) * (foot - top) / 2, V[:, 0]); V[:, 0] *= s
        I = np.array(q.I).reshape(-1, 3); I = I if s > 0 else I[:, ::-1]; N[:, 0] *= s; stone.add(V, N, np.array(q.C), I.ravel().tolist())
        R = V * [-1, 1, -1]; NR = N * [-1, 1, -1]; stone.add(R, NR, np.array(q.C), I.ravel().tolist())
        ai = lambda y: s * (a - (y / h) * (foot - top) / 2); P = [(ai(-1.2), -1.2), (ai(h), h)]; T = thick / 2; quad = [(P[0][0], -1.2, -T), (P[1][0], h, -T + .1), (P[1][0], h, T - .1), (P[0][0], -1.2, T)]; stone.quad(*(quad if s < 0 else quad[::-1]), rgb(GRANITED) * .9)
        stone.box(s * b, -1.2, 0, .5, h + 1.2, thick, GRANITE); stone.box(s * (a + wing / 2), h - .02, 0, wing + .7, .45, thick + .5, GRANITEL)
        for f in (-1, 1): stone.box(s * (top / 2 + .75 + .1), -.6, f * (T + .16), .75, h + .5, .32, GRANITEL)
    stone.box(0, h - .1, 0, top + 3.6, 1.15, thick + .7, GRANITEL); stone.box(0, h + 1.05, 0, top + 2.4, .35, thick + .2, GRANITE)
    return h


def slim(asset, q=2):
    """a packed model with rounder numbers in it (normals, colours, places on a q/50 m grid): a tenth less to download, nothing to see"""
    import base64; r = lambda k, t, st, lo, hi: base64.b64encode(np.clip(np.round(np.frombuffer(base64.b64decode(asset[k]), t).astype(float) / st) * st, lo, hi).astype(t).tobytes()).decode()
    return {**asset, 'normal': r('normal', 'i1', 12, -127, 127), 'color': r('color', 'u1', 8, 0, 255), 'position': r('position', '<i2', q, -32768, 32767)}

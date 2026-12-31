"""The great things of Philadelphia, all older than 1931: the museum on its hill with the steps, the fountain at the circle, City Hall. Shapes only, no names. Heights over the sea where a thing stands on the hill (y 0 is the plaza there). A front looks along -z. [philadelphia, 30 Dec 2026]"""
from .forms import *
from . import plan
GOLD, GOLD2, GOLD3, ROOF, ROOF2, BRONZE = '#cdbd9c', '#bdac8b', '#d9ccb0', '#5f7f8c', '#4c6a76', '#5a7a68'
RISE = plan.SUMMIT - plan.PLAZA
# ---- the steps: five flights of 13 and one of 7, landings between them; [(m from the first step, height)]: each tread
def treads(L=53.0, tread=.38):
    land_ = (L - 72 * tread) / 5; o = []; x = 0.0; n = 0
    for f, k in enumerate((13, 13, 13, 13, 13, 7)):
        for i in range(k): n += 1; o.append((round(x, 2), round(RISE * n / 72, 3))); x += tread
        x += land_
    return o
TREADS = treads()


def column(m, x, z, y, h, r, far, col=GOLD3, fluted=True):
    n = 7 if far else 16; m.lathe(x, y, z, [(r * 1.28, 0), (r * 1.28, .10 * r), (r * 1.05, .3 * r), (r, .5 * r), (r * .97, h * .4), (r * .84, h - 1.9 * r), (r * .9, h - 1.8 * r), (r * 1.45, h - .5 * r), (r * 1.55, h - .3 * r)], n, col); m.box(x, y + h - .3 * r, z, r * 3.2, .3 * r, r * 3.2, col)
def temple(m, W, D, y, h, n, far, z=0, wall_=True, back=False, x=0):
    """a temple's front: steps, columns, a pediment; its body behind, tiled in blue"""
    r = W / n * .19; dz = r * 5.2; H = y + h
    def f():
        m.box(0, y - 1.2, D / 2, W + 2.4, 1.2, D + 2.4, GOLD2); far or [m.box(0, y - 1.2 - .4 * i, D / 2 - 0, W + 3.4 + i * 1.2, .4, D + 3.4 + i * 1.2, tint(GOLD2, 1 - .04 * i)) for i in range(3)]
        for i in range(n): column(m, -W / 2 + W * (i + .5) / n, r * 1.6, y, h, r, far)
        m.quad((W / 2 - r, y, dz), (-W / 2 + r, y, dz), (-W / 2 + r, H, dz), (W / 2 - r, H, dz), tint(GOLD, .74)); m.quad((W / 2 - r, H, 0), (-W / 2 + r, H, 0), (-W / 2 + r, H, dz), (W / 2 - r, H, dz), tint(GOLD, .6), both=True)
        for i in range(n - 1): x0 = -W / 2 + W * (i + 1) / n; m.F(x0 - W / n * .22, x0 + W / n * .22, y + .2, y + h * .72, dz - .05, '#6f8a96', 0, .5); far or [m.F(x0 - W / n * .22, x0 + W / n * .22, y + h * q, y + h * q + .16, dz - .07, BRONZE) for q in (.24, .48)]
        for s in (-1, 1): q = [(s * W / 2, y, dz), (s * W / 2, y, D), (s * W / 2, H, D), (s * W / 2, H, dz)]; m.quad(*(q if s < 0 else q[::-1]), tint(GOLD, .92), both=True)
        for s in (-1, 1): [m.box(s * W / 2, y, dz + (D - dz) * (i + .5) / 6, .5, h, 1.1, GOLD3) for i in range(6)]
        back and m.quad((-W / 2, y, D), (W / 2, y, D), (W / 2, H, D), (-W / 2, H, D), GOLD)
        e = h * .21; m.box(0, H, D / 2, W + r * 1.2, e * .42, D + r * 1.6, GOLD3); m.box(0, H + e * .42, D / 2, W + r * .6, e * .40, D + r * .9, '#b8885a' if not far else GOLD2); m.box(0, H + e * .82, D / 2, W + r * 2.6, e * .22, D + r * 3, GOLD3); t = H + e * 1.04; w = W / 2 + r * 1.3; p = w * .235; z0, z1 = -r * 1.5, D + r * 1.5
        m.add([(-w, t, z0 + .9), (w, t, z0 + .9), (0, t + p, z0 + .9)], [(0, 0, -1)] * 3, rgb('#8f6f58'), [0, 2, 1])
        for s in (-1, 1):
            q = [(s * w, t, z0), (0, t + p, z0), (0, t + p, z1), (s * w, t, z1)]; m.quad(*(q if s > 0 else q[::-1]), ROOF, both=True); u = np.array((-s * w, p, 0)) / math.hypot(w, p); a, b = np.array((s * w, t, z0)), np.array((0, t + p, z0)); up = np.array((0, .75, 0)); m.quad(a, b, b + up, a + up, GOLD3, both=True); far or [m.quad(np.array((s * w * (1 - k), t + p * k + .06, z0)), np.array((s * w * (1 - k), t + p * k + .06, z1)), np.array((s * w * (1 - k - .012), t + p * k + .10, z1)), np.array((s * w * (1 - k - .012), t + p * k + .10, z0)), ROOF2, both=True) for k in np.arange(.08, 1, .09)]
        if not far: [m.box(q * w * .97, t + (.7 if q else p + .6), z0 + .8, .9, 1.5, .9, GOLD3) for q in (-1, 0, 1)]; [m.lathe(q * w * .16, t + .1, z0 + .45, [(.42, 0), (.5, .9), (.3, 1.7 + (1 - abs(q) / 4) * p * .45), (.32, 2.0 + (1 - abs(q) / 4) * p * .5), (0, 2.4 + (1 - abs(q) / 4) * p * .52)], 6, ['#c8a060', '#8a4a3a', '#5a7a8a', '#d8c090'][abs(q) % 4]) for q in range(-3, 4)]
    m.turned(f, x, z, 0)
@thing('si_museum', 190, 130, 9000, foot=0)
def museum(far):
    """the museum, a third larger than life, round its court; its middle front stands 92 m behind the last step (z 0 is the last step, y 0 the terrace)"""
    m = V(4001); y = 3.6
    [m.quad((b, .0, z0), (a, .0, z0), (a, .0, z1), (b, .0, z1), '#bdb29c') for a, b, z0, z1 in ((-95, -26.3, 0, 44.4), (26.3, 95, 0, 44.4), (-95, 95, 44.4, 200))]; far or [m.quad((x + .12, .03, 44.5), (x - .12, .03, 44.5), (x - .12, .035, 90), (x + .12, .035, 90), '#b8ad96') for x in range(-30, 31, 6)]
    for s in (-1, 1):      # the two wings with their own temple fronts
        m.turned(lambda: temple(m, 30, 20, y, 13.5, 6, far), s * 62, 42); x0, x1 = sorted((s * 48, s * 76)); m.box((x0 + x1) / 2, 0, 92, 28, y + 15.8, 62, GOLD); m.box((x0 + x1) / 2, y + 15.8, 92, 29.4, .9, 63.4, GOLD3)
        X = s * 48
        for i in range(6): z = 66 + 9.4 * i; q = [(X - s * .1, y + 2, z - 1.7), (X - s * .1, y + 2, z + 1.7), (X - s * .1, y + 10, z + 1.7), (X - s * .1, y + 10, z - 1.7)]; m.quad(*q, '#6f8a96', 0, .5, both=True); far or [m.box(X - s * .25, y, z + e, .7, 13, .8, GOLD3) for e in (-3.2, 3.2)]
        for i in range(6): z = 66 + 9.4 * i; q = [(s * 76.1, y + 2, z - 1.7), (s * 76.1, y + 2, z + 1.7), (s * 76.1, y + 10, z + 1.7), (s * 76.1, y + 10, z - 1.7)]; m.quad(*q, '#6f8a96', 0, .5, both=True)
        w = 14.7; q = [((x0 + x1) / 2 + e * w, y + 16.7, z) for z in (61, 123.5) for e in (-1, 1)]; t = ((x0 + x1) / 2, y + 16.7 + 3.4); [m.quad((t[0] + e * w, y + 16.7, 61), (t[0], t[1], 61), (t[0], t[1], 123.5), (t[0] + e * w, y + 16.7, 123.5), ROOF, both=True) for e in (-1, 1)]
    m.turned(lambda: temple(m, 46, 34, y + .8, 17, 8, far), 0, 92); m.box(0, 0, 118, 100, y + 18.8, 24, GOLD); m.box(0, y + 18.8, 118, 101.6, 1.0, 25.6, GOLD3); [m.quad((e * 51, y + 19.8, 105), (0, y + 24, 118), (0, y + 24, 118), (e * 51, y + 19.8, 131), ROOF, both=True) for e in (-1, 1)]
    for e in (-1, 1):
        for i in range(3): x = e * (28 + 7.2 * i); m.F(x - 1.7, x + 1.7, y + 2, y + 11, 105.9, '#6f8a96', 0, .5)
    for i in range(3): m.box(0, 0, 84 - i * 1.5 + 4, 52, (y + .4) * (i + 1) / 3, 1.5 + 8, tint(GOLD2, .92 + .05 * i))      # the broad stair up to the middle front
    m.lathe(0, 0, 44, [(9, 0), (9, .7), (8.4, .7), (8.4, .45), (0, .45)], 14 if far else 36, '#d8ccb0'); m.lathe(0, .4, 44, [(1.4, 0), (1.1, 1.2), (3.0, 1.9), (2.8, 2.0), (0, 1.8)], 8 if far else 20, '#c8bca0')
    return m


@thing('si_steps', 70, 64, 2500, foot=0)
def steps_(far):
    """the great steps on both sides of the ride's ramp: z 0 is the first step, they rise along +z; y 0 the plaza"""
    m = V(4002); X = [(3.42, 33.5)]; T = TREADS; c, c2 = '#cfc6b2', '#b3a994'
    for s in (-1, 1):
        x0, x1 = sorted((s * 3.42, s * 33.5)); prev = 0
        for i, (z, y) in enumerate(T):
            z1 = T[i + 1][0] if i + 1 < len(T) else 56.0
            if far and i % 4: continue
            if far: z1 = T[min(len(T) - 1, i + 4)][0] if i + 4 < len(T) else 56.0
            m.F(x0, x1, prev, y, z, tint(c2, .92 + .10 * ((i * 7) % 5) / 4)); m.quad((x1, y, z), (x0, y, z), (x0, y, z1), (x1, y, z1), tint(c, .95 + .08 * ((i * 5) % 3) / 2)); prev = y
        for e in (s * 34.2,):      # the cheeks: a low wall that climbs with them
            w = .5 if abs(e) < 10 else 1.8; q = lambda z, up: (float(np.interp(z, [t[0] for t in T], [t[1] for t in T])) if z > 0 else 0) + up; Z = [-3, 0, 13, 26, 39, 53, 57]
            for a, b in zip(Z, Z[1:]):
                for d in (-w / 2, w / 2): m.quad((e + d, -1, a), (e + d, -1, b), (e + d, q(b, 1.35 if w > 1 else .95), b), (e + d, q(a, 1.35 if w > 1 else .95), a), tint(GOLD2, .95), both=True)
                m.quad((e + w / 2 + .1, q(a, 1.35 if w > 1 else .95), a), (e - w / 2 - .1, q(a, 1.35 if w > 1 else .95), a), (e - w / 2 - .1, q(b, 1.35 if w > 1 else .95), b), (e + w / 2 + .1, q(b, 1.35 if w > 1 else .95), b), GOLD3)
            m.F(e - w / 2, e + w / 2, -1, 1.35 if w > 1 else .95, -3, GOLD2); yt = q(57, 1.35 if w > 1 else .95); [m.box(e, (-1 if z < 0 else yt - 1.6), z, w + .34, (1 + q(z, 1.35 if w > 1 else .95) + .22) if z < 0 else 1.86, .8, GOLD3) for z in (-3, 57)]
        for z in (-3, 26, 57):      # great lamps on the outer cheek
            yy = (float(np.interp(z, [t[0] for t in T], [t[1] for t in T])) if z > 0 else 0) + 1.35; m.box(s * 34.2, yy, z, 1.6, 1.1, 1.6, GOLD3); m.lathe(s * 34.2, yy + 1.1, z, [(.3, 0), (.12, .4), (.10, 3.2), (.2, 3.3)], 5 if far else 10, BRONZE); m.ball(s * 34.2, yy + 4.8, z, .42, '#f2ead8', 5 if far else 10, .25)
    return m
RAMP_O = lambda: __import__('philadelphia.rd', fromlist=['rd']).RAMP0 - 16
@thing('si_ramp', 11, 110, 2500, foot=0)
def ramp(far):
    """the ride's own way up the middle: broad pale slabs laid over the road along its own line, joints across it. The origin is RAMP0 - 16, +z the axis of the steps, y 0 the plaza"""
    from . import rd; m = V(4005); a = RAMP_O(); L = round(rd.LASTSTEP + 1 - a); st = 4 if far else 2; H = lambda z: rd.height(min(rd.END, a + z)) - plan.PLAZA; A = N8(np.subtract(plan.TOP, plan.FOOT)); B = np.array((-A[1], A[0])); o = rd.at(a)      # (a front looks along -z; x runs to its own right, which is the road's left)
    def P(z, d, y): q = rd.off(a + z, d) - o; return (float(q @ B), y, float(q @ A))
    def q4(z0, z1, p, q, y0, y1, col): c = [P(z0, p, y0), P(z0, q, y0), P(z1, q, y1), P(z1, p, y1)]; n = np.cross(np.subtract(c[1], c[0]), np.subtract(c[3], c[0])); m.quad(*(c if n[1] > 0 else c[::-1]), col)
    for i in range(L // st):
        z0, z1 = i * st, (i + 1) * st; y0, y1 = H(z0) + .035, H(z1) + .06; X = (-2.75, 2.75) if far else (-2.75, -1.1 + .4 * (i % 2), .7 + .4 * (i % 2), 2.75)
        for j, (p, q) in enumerate(zip(X, X[1:])): q4(z0, z1, p, q, y0, y1, tint('#a59c8a', .94 + .10 * ((i * 5 + j * 3) % 7) / 6)); far or q4(z0 - .02, z0 + .02, p, q, y0 + .004, y0 + .004, '#6f695e')
        for s in (-1, 1): m.quad(P(z0, s * 3.42, y0 - 2.4), P(z1, s * 3.42, y1 - 2.4), P(z1, s * 3.42, y1 + .16), P(z0, s * 3.42, y0 + .16), '#a79d88', both=True)
        for s in (-1, 1): p, q = sorted((s * 2.75, s * 3.42)); q4(z0, z1, p, q, y0 + .16, y1 + .16, '#b5ab96'); m.quad(P(z0, s * 2.75, y0), P(z1, s * 2.75, y1), P(z1, s * 2.75, y1 + .16), P(z0, s * 2.75, y0 + .16), '#8f8776', both=True)
    for s in (-1, 1): m.box(*(lambda c: (c[0], c[1] - .3, c[2]))(P(L, s * 3.1, H(L))), 1.3, .62, .5, '#b5ab96'); m.box(*(lambda c: (c[0], c[1] - .3, c[2]))(P(0, s * 3.1, H(0))), 1.3, .5, .5, '#b5ab96')
    t0 = float((np.array(plan.TOP) - o) @ A); C = '#b5ab96'; Y = lambda z, x: max(rd.height(min(rd.END, rd.LASTSTEP + max(0, z - t0))) - plan.PLAZA + .05, plan.SUMMIT - plan.PLAZA + .02 if abs(x) > 6 else -9); n = 6 if far else 12; d, w = 56 / n, 5.5      # (it rises with the ride; the museum's own floor leaves its place free: two on one level would flicker)
    for i in range(n):      # the terrace he turns on
        for j in range(-6, 6): z0 = t0 - .4 + d * i; p, q = w * (j + 1), w * j; m.quad((p, Y(z0, p), z0), (q, Y(z0, q), z0), (q, Y(z0 + d, q), z0 + d), (p, Y(z0 + d, p), z0 + d), tint(C, .94 + .10 * ((i * 5 + j * 3) % 7) / 6))
    return m
@thing('si_swann', 46, 46, 2200, foot=0)
def swann(far):
    """the fountain in the circle, frozen: three great figures leaning back round a tall jet of ice, turtles left out"""
    m = V(4003); n = 18 if far else 48; m.lathe(0, 0, 0, [(21, 0), (21, .75), (19.8, .8), (19.8, .35), (0, .35)], n, '#cfc8b8'); m.lathe(0, .36, 0, [(19.7, 0), (0, .02)], n, '#c3d6e2', 0, .7); m.lathe(0, .3, 0, [(5, 0), (4.4, 1.0), (2.2, 1.5), (0, 1.6)], n // 2, '#8d968f')
    for i in range(3):
        a = i * 2.094 + .5; c, s = math.sin(a), math.cos(a); B = '#4f6b5d'; P = lambda r, y, t=0: (c * r + s * t, y, s * r - c * t)
        for p, q, r0, r1 in ((P(2.2, 1.7), P(3.4, 3.2), 1.0, .85), (P(3.4, 3.2), P(3.0, 4.2), .8, .35), (P(2.4, 1.7), P(5.2, 2.4, .9), .75, .5), (P(5.2, 2.4, .9), P(7.4, 1.0, 1.2), .5, .28), (P(2.4, 1.7), P(5.4, 1.5, -.8), .75, .5), (P(5.4, 1.5, -.8), P(8.0, .9, -.6), .5, .28), (P(3.3, 3.6, .8), P(2.4, 2.0, 2.3), .36, .26), (P(3.3, 3.6, -.8), P(4.6, 4.4, -1.6), .36, .26)): m.rod(p, q, r0, r1, 5 if far else 9, B)
        m.ball(*P(2.95, 4.75), .62, B, 6 if far else 10)
    for i in range(6 if far else 22): a = i * 2.4; r = .2 + .06 * i; m.rod((math.cos(a) * r, 1.4, math.sin(a) * r), (math.cos(a) * r * .5, 12.5 - i * .42, math.sin(a) * r * .5), .34, .05, 4, '#dfeef6')
    for i in range(0 if far else 40): a = i * .157; m.rod((math.cos(a) * 19, .5, math.sin(a) * 19), (math.cos(a) * 14, 1.6 + .5 * (i % 3), math.sin(a) * 14), .10, .03, 3, '#dcecf5')
    return m
@thing('si_rider', 12, 12, 1800, foot=0)
def monument(far):
    """the monument in the oval: a general on horseback over a tiered base"""
    m = V(4004); B = '#4a6a5c'; S = '#cbbfa8'
    for i in range(4): m.box(0, i * .8, 0, 13 - 2.4 * i, .8, 15 - 2.6 * i, tint(S, 1 - .03 * i))
    m.box(0, 3.2, 0, 3.6, 5.0, 5.6, S); m.box(0, 8.2, 0, 4.2, .5, 6.2, tint(S, 1.05)); y = 8.7
    m.rod((0, y + 2.2, 1.3), (0, y + 2.4, -1.2), .75, .8, 6 if far else 10, B); m.rod((0, y + 2.6, -1.2), (0, y + 4.0, -2.3), .55, .32, 6 if far else 9, B); m.rod((0, y + 4.0, -2.2), (0, y + 3.4, -3.1), .3, .18, 5 if far else 8, B)
    for x, z, k in ((-.4, 1.2, 0), (.4, 1.4, .2), (-.4, -1.3, 0), (.4, -1.5, .5)): m.rod((x, y + 2.0, z), (x, y + 1.0, z - .3 * k), .24, .15, 5, B); m.rod((x, y + 1.0, z - .3 * k), (x, y + k, z), .14, .12, 5, B)
    m.rod((0, y + 2.4, 2.0), (0, y + 1.0, 2.5), .2, .08, 5, B); m.rod((0, y + 3.0, 0), (0, y + 4.6, -.05), .5, .45, 6 if far else 9, B); m.ball(0, y + 5.1, -.1, .36, B, 6 if far else 9); m.box(0, y + 5.35, -.1, 1.1, .16, .55, B); [m.rod((s * .4, y + 3.1, -.1), (s * .8, y + 1.7, -.3), .24, .15, 5, B) for s in (-1, 1)]
    if not far: [m.rod((s * 5, 2.4, z), (s * 3.6, 4.6, z), .5, .3, 6, B) or m.ball(s * 3.4, 5.0, z, .42, B, 7) for s in (-1, 1) for z in (-3, 3)]
    return m
STONE, STONE2, MANS = '#c9c1b0', '#aea695', '#5a6266'
def storeys(m, x, z, w, y0, rows, far, both=False, n=None, zf=-.05):
    """rows of windows with their surrounds on a front that looks along -z"""
    k = n or max(2, int(w / 4.2))
    for (y, h, arch) in rows:
        for i in range(k):
            u = x - w / 2 + w * (i + .5) / k; m.F(u - .8, u + .8, y0 + y, y0 + y + h, z + zf, '#3c464c', 0, .45)
            if far: continue
            m.F(u - 1.15, u + 1.15, y0 + y - .5, y0 + y - .2, z + zf - .18, STONE); m.box(u, y0 + y + h + .1, z - .12, 2.5, .35, .5, tint(STONE, 1.08)); [m.box(u + s * 1.02, y0 + y, z - .10, .28, h, .3, tint(STONE, 1.04)) for s in (-1, 1)]
            if arch: m.poly([(u + .8 * math.cos(t), y0 + y + h + .8 * math.sin(t)) for t in np.linspace(0, math.pi, 7)], z + zf - .02, '#3c464c')
def mansard_(m, x, z, w, d, y, h, far, inset=2.4, col=MANS):
    a, b, c, e = x - w / 2, x + w / 2, z, z + d; A = [(a, c), (b, c), (b, e), (a, e)]; B = [(a + inset, c + inset), (b - inset, c + inset), (b - inset, e - inset), (a + inset, e - inset)]
    for i in range(4): j = (i + 1) % 4; m.quad((A[j][0], y, A[j][1]), (A[i][0], y, A[i][1]), (B[i][0], y + h, B[i][1]), (B[j][0], y + h, B[j][1]), tint(col, (1, .92, .86, .95)[i]), 0, .15)
    m.quad((B[1][0], y + h, B[1][1]), (B[0][0], y + h, B[0][1]), (B[3][0], y + h, B[3][1]), (B[2][0], y + h, B[2][1]), tint(col, 1.1)); far or m.box(x, y + h, z + d / 2, w - inset * 2, .5, d - inset * 2, tint(col, 1.15))
def pavilion(m, x, z, w, d, H, far, roof=9.0, out=0):
    """a tall corner or middle of the great building, doubled columns up its front, a steep roof with dormers"""
    m.box(x, 0, z + d / 2, w, H, d, STONE); storeys(m, x, z, w * .78, 0, ((2.2, 4.4, 1), (9.6, 4.6, 0), (17.6, 4.4, 1), (25.2, 3.4, 0)), far, n=max(2, int(w / 5)))
    for y in (8.2, 16.4, 24.4, H - .6): m.box(x, y, z + d / 2, w + 1.4, .7, d + 1.4, tint(STONE, 1.07))
    if not far: [m.lathe(x + s * (w / 2 - e), y, z - .55, [(.55, 0), (.44, .3), (.38, 6.4), (.6, 6.9), (.62, 7.3)], 8, tint(STONE, 1.05)) for s in (-1, 1) for e in (.7, 2.0) for y in (8.9, 17.1)]
    mansard_(m, x, z, w, d, H, roof, far, inset=min(w, d) * .24); m.box(x, H, z - .1, 3.2, 4.6, 1.4, STONE); m.F(x - .8, x + .8, H + .8, H + 3.6, z - .85, '#3c464c', 0, .4); m.box(x, H + 4.6, z + .1, 4.2, .6, 2.0, tint(STONE, 1.08))
@thing('si_hall', 150, 146, 12000, foot=0)
def cityhall(far):
    """City Hall: four long fronts round a court, a steep slate roof, and over the north door the great tower with its four clocks and a figure on top. z 0 is its north front"""
    m = V(4010); W, D, H = 146.0, 142.0, 30.0
    for k, (w, d) in enumerate(((W, D), (D, W), (W, D), (D, W))):      # one long front, four times round
        def side():
            z = 2.5; m.box(0, 0, z + 12, w - 20, H, 24, tint(STONE, .97))
            for s in (-1, 1): storeys(m, s * (w * .25 + 1), z, w * .36, 0, ((2.0, 4.6, 1), (9.4, 4.8, 0), (17.4, 4.6, 1), (25.0, 3.2, 0)), far)
            for y in (8.0, 16.2, 24.2, H - .5): m.box(0, y, z + 12, w - 20, .6, 25.2, tint(STONE, 1.06))
            mansard_(m, 0, z, w - 20, 24, H, 7.5, far, 5.0)
            for i in range(0 if far else 18): x = -w * .41 + w * .82 * i / 17; abs(x) > 13 and (m.box(x, H, z + .6, 2.0, 2.9, 2.2, STONE), m.F(x - .55, x + .55, H + .5, H + 2.3, z - .52, '#3c464c', 0, .4))
            pavilion(m, -w / 2 + 9, 0, 18, 26, 34, far); k and pavilion(m, 0, 0, 26, 28, 36, far, 12)
        i0 = len(m.V); side(); a = math.pi / 2 * k; c, s = math.cos(a), math.sin(a); cz = D / 2
        for j in range(i0, len(m.V)): p, q = np.array(m.V[j]), np.array(m.N[j]); p = p - (0, 0, d / 2); m.V[j] = np.array((p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c + cz)); m.N[j] = np.array((q[0] * c + q[2] * s, q[1], -q[0] * s + q[2] * c))
    t = 27.4; z = -1.5      # the tower
    m.box(0, 0, z + t / 2, t, 58, t, STONE); m.poly([(-4.6, 0), (4.6, 0), *[(4.6 * math.cos(a), 11 + 4.6 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]], z - .06, '#2a2c30'); [m.band(outline('r', 0, 0, 11, 9.2, 12), outline('r', 0, 0, 11, 9.2, 12, 1.2), z - .5, tint(STONE, 1.1))]
    def four(fn):
        for k in range(4): m.turned(fn, 0, z + t / 2, 90 * k)
    def stage(w, y0, y1, n, arch=True, cols=True):
        h = y1 - y0; zz = -w / 2
        for i in range(n): u = -w * .36 + w * .72 * (i + .5) / n; ww = w * .72 / n * .5; m.F(u - ww / 2, u + ww / 2, y0 + h * .16, y0 + h * .68, zz - .06, '#3a4349', 0, .3); arch and m.poly([(u + ww / 2 * math.cos(a), y0 + h * .68 + ww / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 7)], zz - .06, '#3a4349')
        if cols and not far: [m.lathe(s * w * .36 + w * .36 * 0 + s * e, y0 + h * .10, zz - .5, [(.8, 0), (.62, .4), (.54, h * .72), (.85, h * .78)], 8, tint(STONE, 1.06)) for s in (-1, 1) for e in (1.2, 3.2)]
        m.box(0, y1 - .9, zz + .2, w + 1.6, .9, 2.2, tint(STONE, 1.08))
    four(lambda: stage(t, 17, 31, 3)); four(lambda: stage(t, 31, 45, 3)); four(lambda: stage(t, 45, 58, 5)); m.box(0, 58, z + t / 2, t - 2.6, 26, t - 2.6, tint(STONE, .98)); four(lambda: stage(t - 2.6, 59, 84, 3)); m.box(0, 84, z + t / 2, t + 1.2, 1.6, t + 1.2, tint(STONE, 1.08)); m.box(0, 85.6, z + t / 2, t - 4, 5, t - 4, STONE)
    m.box(0, 90, z + t / 2, t - 6, 12.5, t - 6, tint(STONE, .96))      # the clocks
    def clock():
        zz = -(t - 6) / 2 - .9; m.box(0, 90, zz + .8, 12.4, 12.8, 1.8, tint(STONE, 1.05)); m.lathe(0, 96.6, zz - .1, [(5.6, -.3), (5.6, .1), (5.0, .14), (5.0, .02)], 16 if far else 40, tint(STONE2, .8), axis=(0, 0, -1)); m.lathe(0, 96.6, zz - .1, [(4.95, .03), (0, .05)], 16 if far else 40, '#f2e2b0', .55, axis=(0, 0, -1))
        far or [m.quad(*[(96.6 * 0 + math.sin(a) * r + math.cos(a) * w, 96.6 + math.cos(a) * r - math.sin(a) * w, zz - .2) for r, w in ((3.9, -.16), (4.7, -.16), (4.7, .16), (3.9, .16))], '#2a2622', both=True) for a in np.arange(12) * math.pi / 6]
        for a, L, w in ((3.35, 2.7, .26), (.55, 4.1, .18)): m.quad(*[(math.sin(a) * r + math.cos(a) * e, 96.6 + math.cos(a) * r - math.sin(a) * e, zz - .24) for r, e in ((-.6, -w), (L, -w * .5), (L, w * .5), (-.6, w))], '#1a1816', both=True)
        m.box(0, 102.8, zz + .9, 13.6, 1.0, 2.4, tint(STONE, 1.08)); m.add([(-6.4, 103.8, zz), (6.4, 103.8, zz), (0, 108.2, zz)], [(0, 0, -1)] * 3, rgb(STONE), [0, 2, 1])
    four(clock); G = '#7f9088'; n = 8 if far else 24; m.box(0, 102.5, z + t / 2, t - 5, 1.5, t - 5, tint(G, 1.05))
    m.lathe(0, 104, z + t / 2, [(10.6, 0), (10.4, 1.4), (9.6, 1.6), (9.4, 13), (10.2, 13.4), (10.2, 14.6), (9.2, 15), (8.8, 19), (7.6, 24.5), (5.8, 28.8), (4.2, 31), (4.4, 32), (3.5, 32.4), (3.3, 37.5), (4.0, 38), (3.8, 39), (2.6, 41.5), (1.7, 43.4), (1.8, 44.2), (1.5, 44.6)], n, G, 0, .25)
    far or [m.lathe(9.9 * math.cos(a), 105.8, z + t / 2 + 9.9 * math.sin(a), [(.6, 0), (.5, .4), (.42, 10), (.7, 10.8)], 6, tint(G, 1.12)) for a in np.arange(16) * math.pi / 8 + .2]; far or [m.F(-.1, .1, 0, .1, 0, G)]
    for s in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.lathe(s[0] * 11, 102, z + t / 2 + s[1] * 11, [(1.8, 0), (1.6, 3), (.9, 5), (1.0, 6.4), (.3, 9)], 6 if far else 10, tint(G, 1.05))
    y = 148.6; B = '#46554e'; m.lathe(0, y, z + t / 2, [(1.5, 0), (1.7, .6), (1.25, 4.6), (1.4, 6.2), (.9, 8.2), (.45, 8.7)], 7 if far else 12, B); m.ball(0, y + 9.6, z + t / 2, .85, B, 6 if far else 10); m.lathe(0, y + 10.1, z + t / 2, [(1.9, 0), (1.8, .15), (.8, .3), (.75, 1.1), (0, 1.2)], 7 if far else 12, B); m.rod((.9, y + 7.2, z + t / 2), (2.4, y + 5.6, z + t / 2 - .9), .4, .25, 5, B); return m      # the founder in his broad hat

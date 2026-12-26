"""The town: twelve merchants' houses, five teahouses, storehouses, garden walls; the roofs behind the streets and the town out to the hills."""
from .forms import *
G, GR = [8, '#ffc27c', .62, 1.7], [8, '#ff9a62', .66, 2.1]
B2 = lambda *f: (lambda m, W: [g(m, W) for g in f])
for n, W, a, g in (('ky_h0', 6.4, dict(bays='okd', up='m', seed=1, lamps='two', extra=ot.board), G), ('ky_h1', 5.2, dict(bays='lkg', up='b', seed=2, wall=OCHRE, lamps='one'), GR), ('ky_h2', 7.6, dict(bays='doow', up='m', seed=3, wall=CLAY2, lamps='row', extra=bowl), GR), ('ky_h3', 5.8, dict(bays='kdl', up='f', seed=4, wood='#4a2c1f', lamps='andon'), G),
                   ('ky_h4', 8.6, dict(bays='llgoo', up='b', seed=5, lamps='two', extra=sticks, h2=2.15), G), ('ky_h5', 4.8, dict(bays='od', up='m', seed=6, wall='#d8c8a4', lamps='row', extra=bowl), GR), ('ky_h6', 7.0, dict(bays='kkd', up='m', seed=7, wall=OCHRE, lamps='two'), G), ('ky_h7', 6.0, dict(bays='ooo', up='l', seed=8, lamps='row', extra=ot.wheels, h2=2.1), GR),
                   ('ky_h8', 9.2, dict(bays='ldookl', up='b', seed=9, wall=CLAY2, lamps='two', extra=ot.barrels, h2=2.2, rise=2.0), G), ('ky_h9', 5.4, dict(bays='wgw', up='m', seed=10, wall='#bfa070', lamps='andon'), G), ('ky_h10', 6.8, dict(bays='lolo', up='f', seed=11, wood='#54331f', lamps='one', extra=ot.bench), GR), ('ky_h11', 5.0, dict(bays='dk', up='m', seed=12, wall='#e0d2b0', lamps='two', h2=2.2), G)):
    thing(n, W, 8, 420, glow=g)(machiya(W, 8, **a))
# ---- Gion: red-brown lattice, reed blinds, a row of red lanterns under the eaves
for n, W, a in (('gi_t0', 7.4, dict(bays='kgkk', up='b', seed=21, h2=2.3)), ('gi_t1', 6.2, dict(bays='kkg', up='b', seed=22, wall='#b0502e', h2=2.3)), ('gi_t2', 8.8, dict(bays='kkgkk', up='b', seed=23, wall=OCHRE, h2=2.35, rise=1.9)), ('gi_t3', 5.4, dict(bays='gk', up='f', seed=24, wall='#c48a4a', h2=2.2)), ('gi_t4', 7.0, dict(bays='kdk', up='b', seed=25, wall='#a8482c', h2=2.3))):
    thing(n, W, 8, 420, glow=GR)(machiya(W, 8, wood=BENGARA, lamps='red', low=BENGARA, **a))


def kura(W, D, seed, H=5.4):      # a white storehouse, black tiles set in white joints at its foot
    def f(far):
        m = V(seed); ot.shell(m, W, D, H, WHITE, '#33383e'); footing(m, W, D); m.quad((W / 2, 0, 0), (-W / 2, 0, 0), (-W / 2, H, 0), (W / 2, H, 0), WHITE, .12); m.quad((W / 2, 0, -.015), (-W / 2, 0, -.015), (-W / 2, 1.7, -.015), (W / 2, 1.7, -.015), '#33383e', .04)
        if not far:
            n = round(W / .55)
            for i in range(n + 5):      # the white joints run slantwise
                for s in (-1, 1): a = -W / 2 + (i - 2) * W / n; x0, x1 = (a, a + 1.7) if s > 0 else (a + 1.7, a); p, q = max(-W / 2, min(W / 2, x0)), max(-W / 2, min(W / 2, x1)); y0, y1 = [1.7 * (v - x0) / (x1 - x0) for v in (p, q)]; abs(p - q) > .05 and m.quad((q, y1 - .035, -.03), (p, y0 - .035, -.03), (p, y0 + .035, -.03), (q, y1 + .035, -.03), '#e4ddcc', .1, both=True)
        m.box(0, 0, -.05, 1.5, 2.5, .16, '#2f2a26', glow=.04); m.quad((.5, .15, -.14), (-.5, .15, -.14), (-.5, 2.2, -.14), (.5, 2.2, -.14), '#ffbe74', .5); ot.up_small(m, W, 2.95, 4.9, far, 1)
        if not far: [m.box(s * 1.15, .1, -.12, .8, 2.4, .18, '#efe8d8', yaw=s * .4, glow=.1) for s in (-1, 1)]; [m.box(x, .15, -.16, .05, 2.05, .04, WOOD) for x in (-.25, 0, .25)]
        for z0, z1 in ((-.55, D / 2), (D + .55, D / 2)): tiles(m, W + .5, z0, H - .1, z1, H + 1.9, far or z0 > 0)
        ot.gables(m, W, D, H, 1.9, WHITE); ridge(m, W + .4, H + 1.9, D / 2, far); lantern(m, 1.9 if W > 5 else 1.2, 2.3, -.5, .17, LAMP, far); return m
    return f
thing('ky_kura', 6.0, 7.5, 420, glow=G)(kura(6.0, 7.5, 31)); thing('ky_kura2', 4.6, 7.5, 420, glow=G)(kura(4.6, 7.5, 32, 4.9))


def wall(W, kind, seed=40):      # what closes a gap: clay under tiles, boards, or a hedge behind bamboo
    def f(far):
        m = V(seed); H = 2.1
        if kind == 'clay': m.box(0, -1.2, .16, W, 1.5, .34, STONE); m.box(0, .3, .16, W, 1.75, .24, '#d3ae72', glow=.07); m.box(0, .3, .02, W, .06, .05, '#8a6a42'); [m.box(0, y, .03, W, .05, .03, WHITE, glow=.1) for y in (.8, 1.2, 1.6)] if not far else None
        else: m.box(0, -1.2, .16, W, 1.35, .3, STONE); m.box(0, .15, .16, W, 1.9, .1, '#4d3626', glow=.05); [m.box(x, .15, .08, .08, 1.95, .1, WOOD2, glow=.06) for x in np.arange(-W / 2 + .1, W / 2, .9 if not far else W)]
        tiles(m, W, -.32, H - .05, .16, H + .28, far); tiles(m, W, .64, H - .05, .16, H + .28, True); m.box(0, H + .25, .16, W, .13, .2, tint(TILE, 1.1), glow=.04); return m
    return f
for n, W, k in (('ky_wall', 5.0, 'clay'), ('ky_wall2', 1.8, 'clay'), ('ky_fence', 5.0, 'wood')): thing(n, W, .4, 260)(wall(W, k))
@thing('ky_gate', 4.2, 3.0, 300, glow=[8, '#ffc684', .6, 2.2])
def gate(far):      # a garden's roofed gate, a path of stones and a pine's crown behind it
    m = V(41); footing(m, 4.2, 3)
    for s in (-1, 1): m.box(s * 1.25, 0, .5, .26, 2.6, .26, WOOD2, glow=.06); m.box(s * 1.7, 0, .5, .8, 2.3, .16, '#cda96c', glow=.08)
    m.box(0, 2.45, .5, 3.4, .22, .3, WOOD2, glow=.07); m.quad((1.1, .05, 2.6), (-1.1, .05, 2.6), (-1.1, 2.4, 2.6), (1.1, 2.4, 2.6), '#ffc27a', .5); tiles(m, 4.4, -.5, 2.6, .5, 3.35, far); tiles(m, 4.4, 1.5, 2.6, .5, 3.35, True); ridge(m, 4.2, 3.35, .5, far); lantern(m, 0, 2.0, .3, .2, LAMP, far, 1.4)
    if not far: slats(m, -1.1, -.2, .2, 2.3, .55, far, .14, WOOD2, .5); [m.lathe(x, .0, z, [(.3, 0), (.28, .07), (.001, .08)], 8, '#8f8a80', .05) for x, z in ((.3, -.1), (.1, .9), (.45, 1.6), (.2, 2.2))]
    return m


# ---- the roofs behind the front row, seen over it and through its gaps
def back(seed, W, D):
    def f(far):
        m = V(seed); R = m.R; z = 0
        while z < D - 4:
            d = R.uniform(6.2, 8.4); x = -W / 2; turn = R.random() < .35
            while x < W / 2 - 3.5:
                w = min(R.uniform(5.5, 9.5), W / 2 - x); h = R.uniform(3.6, 5.6); c = [CLAY, CLAY2, '#a98c62', '#d8ccb0', '#8f7350'][R.integers(5)]; cx = x + w / 2; e = d - .5; r = R.uniform(1.3, 1.9)
                for a, b in (((cx + w / 2, z), (cx - w / 2, z)), ((cx - w / 2, z + e), (cx + w / 2, z + e))): m.quad((a[0], -1.5, a[1]), (b[0], -1.5, b[1]), (b[0], h, b[1]), (a[0], h, a[1]), c, .05); m.quad((a[0], -1.5, a[1] + (-.02 if a[1] == z else .02)), (b[0], -1.5, b[1] + (-.02 if a[1] == z else .02)), (b[0], 1.6, b[1] + (-.02 if a[1] == z else .02)), (a[0], 1.6, a[1] + (-.02 if a[1] == z else .02)), WOOD, .03)
                for s in (-1, 1): X = cx + s * w / 2; m.quad((X, -1.5, z if s > 0 else z + e), (X, -1.5, z + e if s > 0 else z), (X, h, z + e if s > 0 else z), (X, h, z if s > 0 else z + e), tint(c, .85), .04, both=True); m.add([(X, h, z), (X, h, z + e), (X, h + r, z + e / 2)], [(s, 0, 0)] * 3, rgb(tint(c, .85)), [0, 1, 2, 0, 2, 1], .04)
                for s in (-1, 1):      # (lit windows on the gable sides too)
                    if R.random() < .85: X = cx + s * (w / 2 + .03); g = .85 if R.random() < .75 else .1; y = R.choice([.8, h - 1.75]); zc = z + e / 2 + R.uniform(-.8, .8); m.quad((X, y, zc - .75), (X, y, zc + .75), (X, y + 1.2, zc + .75), (X, y + 1.2, zc - .75), '#ffc47a' if g > .3 else '#3c332c', g, both=True); far or [m.box(X, y, zc + k * .37, .06, 1.2, .07, WOOD) for k in (-1, 0, 1)]
                for z0 in (z - .7, z + e + .7): t = 1 if z0 < z + 1 else -1; m.quad(*[(cx + q * (w / 2 + .3) * t, y, zz) for q, y, zz in ((1, h - .25, z0), (-1, h - .25, z0), (-1, h + r, z + e / 2), (1, h + r, z + e / 2))], tint(TILE, .86 + .26 * R.random()), .025, .2)
                m.box(cx, h + r - .08, z + e / 2, w + .5, .26, .34, tint(TILE, 1.12), glow=.03)
                for zz, t in ((z - .03, 1), (z + e + .03, -1)):
                    for q in np.arange(cx - w / 2 + 1.1, cx + w / 2 - .7, 2.1):
                        if R.random() < .82: g = .85 if R.random() < .72 else .1; y = R.choice([.8, h - 1.75]); m.quad((q + .6 * t, y, zz), (q - .6 * t, y, zz), (q - .6 * t, y + 1.15, zz), (q + .6 * t, y + 1.15, zz), '#ffc47a' if g > .3 else '#3c332c', g); far or [m.quad((q + (k * .3 + .03) * t, y, zz - .02 * t), (q + (k * .3 - .03) * t, y, zz - .02 * t), (q + (k * .3 - .03) * t, y + 1.15, zz - .02 * t), (q + (k * .3 + .03) * t, y + 1.15, zz - .02 * t), WOOD, .05) for k in (-1, 0, 1)]
                x += w + R.uniform(.2, .7)
            z += d
        return m
    return f
for i, (W, D) in enumerate(((24, 16), (18, 22), (30, 15), (15, 15))): thing(f'ky_b{i}', W, D, 900)(back(50 + i, W, D))
def afar(seed, W=92, D=72):      # a quarter of the town far off: roofs in rows, a light here and there, a tree
    def f(far):
        m = V(seed); R = m.R
        for z in np.arange(-D / 2, D / 2 - 5, 9.2):
            x = -W / 2 + R.uniform(0, 4)
            while x < W / 2 - 6:
                w = R.uniform(7, 14); h = R.uniform(3.4, 5.4); r = R.uniform(1.4, 2.0); e = 7.2; c = tint(['#b89a6a', '#a98c62', '#8f7350', '#d0c2a2'][R.integers(4)], .9); t = tint(TILE, .84 + .3 * R.random()); g = R.random(); zz = z + R.uniform(-.6, .6)
                m.quad((x + w, -2, zz), (x, -2, zz), (x, h, zz), (x + w, h, zz), c, .05); m.quad((x, -2, zz + e), (x + w, -2, zz + e), (x + w, h, zz + e), (x, h, zz + e), c, .05)
                for z0, s in ((zz - .6, 1), (zz + e + .6, -1)): P = [(x + w + .3, h - .2, z0), (x - .3, h - .2, z0), (x - .3, h + r, zz + e / 2), (x + w + .3, h + r, zz + e / 2)]; m.quad(*(P if s > 0 else [P[1], P[0], P[3], P[2]]), t, .02, .2)
                for X, s in ((x, -1), (x + w, 1)): m.add([(X, 0, zz), (X, 0, zz + e), (X, h + r, zz + e / 2)], [(s, 0, 0)] * 3, rgb(tint(c, .82)), [0, 2, 1] if s > 0 else [0, 1, 2], .04) if far else m.add([(X, -2, zz), (X, -2, zz + e), (X, h, zz + e), (X, h + r, zz + e / 2), (X, h, zz)], [(s, 0, 0)] * 5, rgb(tint(c, .82)), [0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 2, 1, 0, 3, 2, 0, 4, 3], .04)
                for q, zf, s in ((x + w * .3, zz - .05, 1), (x + w * .7, zz + e + .05, -1)):
                    if g < .62 and (not far or s > 0) or far and g < .3: m.quad((q + .9 * s, 1.0, zf), (q - .9 * s, 1.0, zf), (q - .9 * s, 2.5, zf), (q + .9 * s, 2.5, zf), '#ffc071', .95)
                x += w + R.uniform(.8, 5)
        return m
    return f
for i in range(4): thing(f'ky_far{i}', 92, 72, 1900)(afar(60 + i))
from . import corners      # (what breaks the rows)

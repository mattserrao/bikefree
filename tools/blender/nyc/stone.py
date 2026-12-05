"""NYC — the stone kit (models/nyc/stone.json), user 5 Dec 2026 (item 5):
  nyc_parapet     3 m of the park bridges' Manhattan-schist parapet (Vaux's): three courses of rough blocks, a little proud or
                  sunk each (real relief), a brownstone coping — the course shade and the occlusion baked in the vertex colours
  nyc_pier        the parapet's pier: a squared schist post with a brownstone cap, stepped
  nyc_rock_a…e    Manhattan schist outcrops: bedding ledges, a leaning slab, a boulder cluster, a long stepped outcrop, a
                  glacially smoothed whaleback with striations (parallel scratches, NW–SE) — for the roadside
  nyc_belvedere   Belvedere Castle (Vaux and Mould, 1869) on its long axis +X: the granite-ashlar hall with its crenellated
                  parapet, string courses and quoins, the square tower with its lookout turret and slate cone, the round
                  turret, Gothic arched openings with voussoirs — its blocks' courses and trim baked in
  nyc_needle      Cleopatra's Needle: the 21 m red-granite obelisk on its stepped pedestal, hieroglyph columns, a gilded tip
    $BLENDER_PY tools/blender/nyc/stone.py
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
import bpy, bmesh
from mathutils import Vector, noise

SCHIST = '#78746c'; SCHIST_D = '#5e5a54'; BROWN = '#86624a'; GRANITE = '#9c978c'; GRANITE_D = '#7f7a70'; SLATE = '#4f5862'


class Soup:
    def __init__(self): self.d = {}
    def f(self, verts, tint):
        v, f = self.d.setdefault(tint, ([], [])); b = len(v); v.extend(verts); f.append(tuple(range(b, b + len(verts))))
    def box(self, c, s, tint, yaw=0.0):
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2; ca, sa = math.cos(yaw), math.sin(yaw)
        P = lambda x, y, z: (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + z)
        p = [P(-hx, -hy, -hz), P(hx, -hy, -hz), P(hx, hy, -hz), P(-hx, hy, -hz), P(-hx, -hy, hz), P(hx, -hy, hz), P(hx, hy, hz), P(-hx, hy, hz)]
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): self.f([p[i] for i in q], tint)
    def objs(self, prefix):
        out = []
        for i, (tint, (v, f)) in enumerate(self.d.items()):
            o = K.from_pydata(v, f, tint, f'{prefix}{i}'); o['flat'] = True; out.append(o)
        return out


def tone(h, k): c = K.rgb(h); return '#%02x%02x%02x' % tuple(max(0, min(255, round(v * k * 255))) for v in c)


PSTONE = '#8b8478'; COPING = '#b3a893'   # (the Olmsted-Vaux bridges' parapets: grey-brown schist, a sandstone coping — muted, never orange)


def parapet(L=3.0):
    S = Soup(); r = random.Random(5)
    for course, (z0, z1) in enumerate(((0.0, .3), (.3, .62), (.62, .88))):
        x = 0.0
        while x < L - .05:
            w = min(L - x, .55 + r.random() * .55); d = .5 + (r.random() - .5) * .12; y = -(r.random() - .5) * .09
            S.box((x + w / 2, y, (z0 + z1) / 2), (w - .02, d, z1 - z0 - .015), tone(PSTONE, .8 + r.random() * .36 - (.06 if course == 0 else 0)))
            x += w
    S.box((L / 2, 0, .94), (L + .04, .64, .12), tone(COPING, .96 + r.random() * .06))
    S.box((L / 2, 0, 1.02), (L + .04, .54, .04), tone(COPING, 1.06))
    return S.objs('par')


def pier():
    S = Soup(); r = random.Random(9)
    for k, (z0, z1) in enumerate(((0, .45), (.45, .9), (.9, 1.2))):
        S.box((0, 0, (z0 + z1) / 2), (.74 - k * .02, .74 - k * .02, z1 - z0 - .02), tone(PSTONE, .85 + r.random() * .25))
    S.box((0, 0, 1.27), (.9, .9, .12), tone(COPING, 1.0)); S.box((0, 0, 1.37), (.64, .64, .1), tone(COPING, 1.06))
    return S.objs('pier')


def rock(seed, size, squash, layers=5.0, tilt=0.0, strong=0.5, smooth=0.0, sub=4, stri=1.0):
    r = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        n = noise.noise(Vector((v.co.x * 1.3 + seed, v.co.y * 1.3, v.co.z * 1.3)))
        n2 = noise.noise(Vector((v.co.x * 3.7, v.co.y * 3.7 + seed, v.co.z * 3.7)))
        k = 1 + (n * .38 + n2 * .12) * (1 - smooth * .8)
        co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) * k
        # bedding: the strata step in layers (benches), more on the sides
        if layers and not smooth:
            z = co.z; q = round(z * layers / size[2]) * size[2] / layers
            co.z = z + (q - z) * strong * (1 - abs(v.co.z) * .5)
        if co.z < -size[2] * .35: co.z = -size[2] * .35 + (co.z + size[2] * .35) * .15   # (a flat foot: sits in the ground)
        v.co = co
    bm.normal_update()
    me = bpy.data.meshes.new(f'rock{seed}'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(f'rock{seed}', me); bpy.context.scene.collection.objects.link(o)
    o['tint'] = list(K.rgb(SCHIST)); o['flat'] = True
    if tilt: o.rotation_euler = (0, math.radians(tilt), 0); bpy.context.view_layer.update()
    ang = math.radians(-35)
    def col(co, n):
        base = K.rgb(SCHIST)
        t = noise.noise(Vector((co.x * .9 + seed, co.y * .9, co.z * .9)))
        c = [b * (.8 + t * .3) for b in base]
        u = (co.x * math.cos(ang) + co.y * math.sin(ang))
        if n.z > .35:   # the glacial scratches: parallel grooves on the up-facing faces, NW–SE
            s = abs(math.sin(u * 11 + noise.noise(Vector((co.x * 2, co.y * 2, seed))) * 2))
            if s > 1 - .22 * stri: c = [v * .68 for v in c]
            if noise.noise(Vector((co.x * 1.6, co.y * 1.6 + 5, co.z))) > .25: c = [c[0] * .96 + .05, c[1] * .98 + .055, c[2] * .9 + .02]   # (a little lichen and moss)
        rust = max(0.0, noise.noise(Vector((co.x * .6, co.y * .6, co.z * .6 + 9))) - .1)
        c = [c[0] * (1 + rust * .25), c[1] * (1 + rust * .06), c[2] * (1 - rust * .12)]
        if n.z < 0: c = [v * .75 for v in c]
        return c
    K.tint_by(o, col)
    return o


def merged(objs):
    return objs


def block_wall(S, p, q, z0, z1, tint, course=.42, r=None):
    """A granite-ashlar wall from p to q (xy), z0–z1: courses of blocks, each its own shade and a hair proud or sunk."""
    r = r or random.Random(2); L = math.hypot(q[0] - p[0], q[1] - p[1]); ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; nx, ny = uy, -ux
    z = z0; row = 0
    while z < z1 - .02:
        h = min(course, z1 - z); x = (row % 2) * .35
        while x < L:
            w = min(L - x, .55 + r.random() * .6)
            if x == 0 and row % 2: w = min(L, .35)
            off = (r.random() - .5) * .05
            a = (p[0] + ux * x + nx * off, p[1] + uy * x + ny * off); b = (p[0] + ux * (x + w) + nx * off, p[1] + uy * (x + w) + ny * off)
            S.f([(*a, z), (*b, z), (*b, z + h - .015), (*a, z + h - .015)], tone(tint, .86 + r.random() * .26 - row % 3 * .02))
            x += w
        z += h; row += 1


def belvedere():
    S = Soup(); r = random.Random(11)
    G = GRANITE
    L, W, H = 17.0, 8.2, 8.6    # the hall: along X
    pts = [(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)]
    for i in range(4):
        p, q = pts[i], pts[(i + 1) % 4]
        block_wall(S, p, q, 0.0, H, G, .45, r)
    S.f([(*p, H) for p in pts][::-1], '#6a665f'); S.f([(*p, H) for p in pts], '#6a665f')
    # string courses at 4.2 m and the cornice under the parapet
    for z, h, d in ((4.2, .28, .12), (H - .25, .5, .22)):
        for i in range(4):
            p, q = pts[i], pts[(i + 1) % 4]; Ln = math.hypot(q[0] - p[0], q[1] - p[1]); ux, uy = (q[0] - p[0]) / Ln, (q[1] - p[1]) / Ln; nx, ny = uy, -ux
            a = (p[0] + nx * d, p[1] + ny * d); b = (q[0] + nx * d, q[1] + ny * d)
            S.f([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], tone(G, 1.12)); S.f([(*p, z), (*q, z), (*b, z), (*a, z)][::-1], tone(G, .7))
    # crenellated parapet
    for i in range(4):
        p, q = pts[i], pts[(i + 1) % 4]; Ln = math.hypot(q[0] - p[0], q[1] - p[1]); ux, uy = (q[0] - p[0]) / Ln, (q[1] - p[1]) / Ln
        n = int(Ln / 1.3)
        for k in range(0, n, 2):
            t = (k + .5) / n * Ln; S.box((p[0] + ux * t, p[1] + uy * t, H + .45), (.9, .55, .9), tone(G, .95 + r.random() * .1), math.atan2(uy, ux))
    # quoins at the hall's corners (alternate long and short stones standing 4 cm proud)
    for (cx, cy) in pts:
        for k in range(int(H / .45)): S.box((cx, cy, k * .45 + .22), (.5 + (k % 2) * .25, .5 + ((k + 1) % 2) * .25, .43), tone(G, 1.08 - (k % 2) * .08))
    # Gothic arched openings: a dark recess with voussoir blocks round it, on both long faces
    for side in (-1, 1):
        for k in range(-3, 4):
            x = k * 2.3; y = side * (W / 2 + .03)
            for z0, z1 in ((.9, 3.2), (4.9, 7.3)):
                if k == 0 and z0 < 1: z1 = 3.6
                S.f([(x - .6, y, z0), (x + .6, y, z0), (x + .6, y, z1 - .4), (x, y, z1 + .2), (x - .6, y, z1 - .4)][::side] if side > 0 else [(x - .6, y, z0), (x + .6, y, z0), (x + .6, y, z1 - .4), (x, y, z1 + .2), (x - .6, y, z1 - .4)][::-1], '#25282b')
                for m in range(7):
                    a0 = math.pi * m / 7; a1 = math.pi * (m + 1) / 7; cxz = (x, z1 - .4)
                    pa = (cxz[0] + .6 * math.cos(a0), cxz[1] + .6 * math.sin(a0)); pb = (cxz[0] + .6 * math.cos(a1), cxz[1] + .6 * math.sin(a1))
                    pc = (cxz[0] + .9 * math.cos(a1), cxz[1] + .9 * math.sin(a1)); pd = (cxz[0] + .9 * math.cos(a0), cxz[1] + .9 * math.sin(a0))
                    S.f([(pa[0], y + .05 * side, pa[1]), (pb[0], y + .05 * side, pb[1]), (pc[0], y + .05 * side, pc[1]), (pd[0], y + .05 * side, pd[1])][::side] if side > 0 else [(pa[0], y + .05 * side, pa[1]), (pb[0], y + .05 * side, pb[1]), (pc[0], y + .05 * side, pc[1]), (pd[0], y + .05 * side, pd[1])][::-1], tone(G, 1.1 - (m % 2) * .12))
    # the tower: square, to 19 m, at the +X end; crenellated; the lookout turret on top with its slate cone
    tx, ty, tw = L / 2 - 2.4, 0.0, 6.0
    tp = [(tx - tw / 2, ty - tw / 2), (tx + tw / 2, ty - tw / 2), (tx + tw / 2, ty + tw / 2), (tx - tw / 2, ty + tw / 2)]
    for i in range(4): block_wall(S, tp[i], tp[(i + 1) % 4], H - .2, 17.5, G, .45, r)
    S.f([(*p, 17.5) for p in tp], '#6a665f')
    for i in range(4):
        p, q = tp[i], tp[(i + 1) % 4]; Ln = math.hypot(q[0] - p[0], q[1] - p[1]); ux, uy = (q[0] - p[0]) / Ln, (q[1] - p[1]) / Ln
        for k in range(0, int(Ln / 1.2), 2): S.box((p[0] + ux * (k + .5) * 1.2, p[1] + uy * (k + .5) * 1.2, 17.5 + .5), (.9, .6, 1.0), tone(G, 1.0), math.atan2(uy, ux))
    for (cx, cy) in tp:
        for k in range(int(17.5 / .45)): S.box((cx, cy, k * .45 + .22), (.5 + (k % 2) * .25, .5 + ((k + 1) % 2) * .25, .43), tone(G, 1.08 - (k % 2) * .08))
    S.box((tx, ty, 12.2), (tw + .3, tw + .3, .3), tone(G, 1.12))   # a string course
    for dx, dy, nx_, ny_ in ((0, -tw / 2 - .03, 0, -1), (0, tw / 2 + .03, 0, 1), (tw / 2 + .03, 0, 1, 0), (-tw / 2 - .03, 0, -1, 0)):
        pc = (tx + dx, ty + dy); ax, ay = (1, 0) if nx_ == 0 else (0, 1)
        S.f([(pc[0] - ax * .5, pc[1] - ay * .5, 14.4), (pc[0] + ax * .5, pc[1] + ay * .5, 14.4), (pc[0] + ax * .5, pc[1] + ay * .5, 16.4), (pc[0] - ax * .5, pc[1] - ay * .5, 16.4)][::(1 if (nx_ + ny_) < 0 else -1)], '#25282b')
    # the lookout turret: octagonal, with its slate cone and a weather mast
    S.f([(tx + 1.6 * math.cos(2 * math.pi * k / 8), ty + 1.6 * math.sin(2 * math.pi * k / 8), 18.1) for k in range(8)], tone(G, .8))
    for k in range(8):
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        S.f([(tx + 1.5 * math.cos(a0), ty + 1.5 * math.sin(a0), 18.0), (tx + 1.5 * math.cos(a1), ty + 1.5 * math.sin(a1), 18.0), (tx + 1.5 * math.cos(a1), ty + 1.5 * math.sin(a1), 21.2), (tx + 1.5 * math.cos(a0), ty + 1.5 * math.sin(a0), 21.2)][::-1], tone(G, .95 + r.random() * .1))
        S.f([(tx + 1.8 * math.cos(a0), ty + 1.8 * math.sin(a0), 21.2), (tx + 1.8 * math.cos(a1), ty + 1.8 * math.sin(a1), 21.2), (tx, ty, 25.6)][::-1], SLATE)
    S.box((tx, ty, 27.0), (.08, .08, 3.2), '#2c3033'); S.box((tx + .5, ty, 28.2), (1.0, .03, .6), '#c8c0b0')
    # the round turret at the -X end (r 2.4, to 14 m, conical roof)
    rx, ry = -L / 2 + .2, W / 2 - .6
    for k in range(14):
        a0, a1 = 2 * math.pi * k / 14, 2 * math.pi * (k + 1) / 14
        S.f([(rx + 2.4 * math.cos(a0), ry + 2.4 * math.sin(a0), 0), (rx + 2.4 * math.cos(a1), ry + 2.4 * math.sin(a1), 0), (rx + 2.4 * math.cos(a1), ry + 2.4 * math.sin(a1), 13.0), (rx + 2.4 * math.cos(a0), ry + 2.4 * math.sin(a0), 13.0)][::-1], tone(G, .88 + r.random() * .2))
        S.f([(rx + 2.7 * math.cos(a0), ry + 2.7 * math.sin(a0), 13.0), (rx + 2.7 * math.cos(a1), ry + 2.7 * math.sin(a1), 13.0), (rx, ry, 17.5)][::-1], SLATE)
    # the terrace: a low parapet round the hall's park-side half
    for k in range(-4, 5):
        S.box((k * 2.0, -W / 2 - 1.8, .5), (1.6, .35, 1.0), tone(G, .95))
    return S.objs('bel')


def needle():
    S = Soup(); r = random.Random(4)
    GR = '#9d9083'   # ([review] weathered: the Aswan rose granite gone grey-tan in the city's air — it read bright orange-red)
    S.box((0, 0, .35), (6.4, 6.4, .7), tone(GRANITE, .95)); S.box((0, 0, 1.0), (5.2, 5.2, .6), tone(GRANITE, 1.0)); S.box((0, 0, 1.8), (4.0, 4.0, 1.0), tone(GRANITE, 1.05))
    for sx in (-1, 1):
        for sy in (-1, 1): S.box((sx * 1.6, sy * 1.6, 2.5), (.7, .7, .5), '#4a5a4a')   # the bronze crabs
    # the shaft: 21 m, 2.3 m at the foot to 1.5 m at the top, four faces with columns of glyphs (dark and light blocks)
    z0, z1, w0, w1 = 2.3, 23.0, 2.3, 1.5; base = z0
    for i in range(4):
        a = i * math.pi / 2; c, s = math.cos(a), math.sin(a)
        P = lambda u, z, w: ((u * w / 2) * c - (w / 2) * s, (u * w / 2) * s + (w / 2) * c, z)
        n = 20
        for k in range(n):
            za, zb = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n; wa = w0 + (w1 - w0) * (za - z0) / (z1 - z0); wb = w0 + (w1 - w0) * (zb - z0) / (z1 - z0)
            t = tone(GR, .9 + r.random() * .2)
            S.f([P(-1, za, wa), P(1, za, wa), P(1, zb, wb), P(-1, zb, wb)][::-1], t)
            for col in (-.5, 0, .5):   # the glyph columns: a chain of darker small blocks
                if k > 1 and k < n - 1 and r.random() < .8:
                    u0, u1 = col - .12, col + .12; zz0, zz1 = za + .2, zb - .15; wm = (wa + wb) / 2
                    S.f([P(u0, zz0, wm + .02), P(u1, zz0, wm + .02), P(u1, zz1, wm + .02), P(u0, zz1, wm + .02)][::-1], tone(GR, .62))
    # the pyramidion, gilded
    tp = [(-.75, -.75), (.75, -.75), (.75, .75), (-.75, .75)]
    for i in range(4): S.f([(*tp[i], z1), (*tp[(i + 1) % 4], z1), (0, 0, z1 + 1.1)][::-1], tone(GR, .85))   # (the pyramidion: bare, worn)
    return S.objs('needle')


if __name__ == '__main__':
    K.reset()
    assets = {'nyc_parapet': parapet(), 'nyc_pier': pier()}
    for k, (seed, size, squash, kw) in enumerate([(1, (3.2, 1.8, .9), 1, dict(layers=4, strong=.6)), (2, (1.1, .8, 1.9), 1, dict(layers=6, tilt=12, strong=.4)), (3, (2.0, 1.5, .8), 1, dict(layers=3, strong=.5)),
                                                    (4, (4.5, 2.2, .7), 1, dict(layers=5, strong=.7)), (5, (2.8, 1.6, 1.0), 1, dict(smooth=1.0, layers=0, stri=1.5))]):
        assets[f'nyc_rock_{"abcde"[k]}'] = [rock(seed, size, squash, **kw)]
    K.export('models/nyc/stone.json', assets, lods=(1.0, .35, .1), scale=100, note='NYC stone kit: schist parapets, piers, outcrops (tools/blender/nyc/stone.py)')
    K.reset(); b = belvedere(); n = needle()
    K.export('models/nyc/monuments.json', {'nyc_belvedere': b, 'nyc_needle': n}, lods=(1.0, .5, .15), scale=100, note='NYC: Belvedere Castle and Cleopatra\'s Needle (tools/blender/nyc/stone.py)')

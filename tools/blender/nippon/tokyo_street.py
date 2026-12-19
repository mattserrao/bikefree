"""What stands in a Tokyo street, modelled at full detail: cars with curved bodies and glass, buses, bicycles, vending machines, planters, lamps, signals, stairs to the subway, rooftop plant,
gates and a fountain. [tokyo, second pass, 19 Dec 2026] (owner: "use blender, aim for a much higher quality product"; the second review: "Vehicles are crude", "Bare pavements")

    python3.11 tools/blender/nippon/tokyo_street.py            → models/nippon/tokyo-street.json
    python3.11 tools/blender/nippon/tokyo_street.py sheet      → models/nippon/tokyo-street.webp (its printed parts: machines' fronts, menus, maps, posters)

Axes: Blender's, the front +Y, the foot at z 0 (written out as three.js: x, z, −y). Each corner carries: position, smooth normal, colour with baked shade (48 rays a corner, the ground counted),
how much it glows, whether it takes the instance's paint, how glossy it is, and a place on the sheet. Two levels of detail (the second by Blender's decimate). Drawn by js/world/toolbox/city/tokyo-street.js.
"""
import base64, json, math, os, random, struct, sys, tempfile
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); tau = math.tau
rgb = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4))
# the sheet: name → x, y, w, h in px of 1024 (v down)
SHEET = {'jihan0': (8, 8, 190, 352), 'jihan1': (206, 8, 190, 352), 'jihan2': (404, 8, 190, 352), 'map': (602, 8, 200, 200), 'bus': (602, 216, 200, 60), 'busside': (602, 284, 414, 76), 'menu0': (810, 8, 100, 200), 'menu1': (918, 8, 98, 200), 'taxi': (810, 216, 100, 60), 'stop': (918, 216, 98, 60),
         'poster0': (8, 368, 130, 180), 'poster1': (146, 368, 130, 180), 'poster2': (284, 368, 130, 180), 'noren0': (422, 368, 240, 100), 'noren1': (422, 476, 240, 72), 'subway': (670, 368, 346, 84), 'plate': (670, 460, 120, 60), 'koban': (798, 460, 218, 60), 'parking': (8, 556, 100, 100), 'cross': (116, 556, 100, 100), 'post': (224, 556, 100, 100), 'time': (332, 556, 120, 160), 'street': (460, 556, 240, 64), 'chidori': (708, 556, 240, 84), 'bonbori': (8, 732, 140, 184)}


class P:
    """A model in parts: each a bmesh with one finish."""
    def __init__(s, name): s.name, s.parts = name, []
    def add(s, bm, col, gloss=0, glow=0, paint=0, uv=None, smooth=False, bevel=0, seg=1):
        if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6], offset=bevel, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
        s.parts.append((bm, rgb(col), gloss, glow, paint, uv, smooth or bool(bevel))); return bm
    def box(s, x0, x1, y0, y1, z0, z1, col, bevel=0, seg=1, **k):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), verts=bm.verts); bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts); return s.add(bm, col, bevel=bevel, seg=seg, **k)
    def cyl(s, a, b, r, col, n=12, r1=None, smooth=True, caps=True, **k):
        a, b = Vector(a), Vector(b); d = b - a; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, segments=n, radius1=r, radius2=r if r1 is None else max(r1, .0005), depth=d.length); bm.transform(Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); return s.add(bm, col, smooth=smooth, **k)
    def ball(s, c, r, col, sq=(1, 1, 1), n=2, noise=0, seed=0, **k):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=r); R = random.Random(seed)
        for v in bm.verts: f = 1 + R.uniform(-noise, noise); v.co = Vector((v.co.x * sq[0] * f + c[0], v.co.y * sq[1] * f + c[1], v.co.z * sq[2] * f + c[2]))
        return s.add(bm, col, smooth=True, **k)
    def quad(s, pts, col, uv=None, **k): bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in pts]); return s.add(bm, col, uv=uv, **k)
    def pic(s, x0, x1, z0, z1, y, name, glow=.5, flip=False, **k):
        """a picture from the sheet on an upright face looking +Y (flip: −Y)"""
        q = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]; u = [(0, 1), (1, 1), (1, 0), (0, 0)]
        if flip: q = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        X, Y, W, H = SHEET[name]; return s.quad(q, '#ffffff', uv=[((X + a * W) / 1024, (Y + b * H) / 1024) for a, b in u], glow=glow, **k)
    def mesh(s, fn_verts, faces, col, **k): bm = bmesh.new(); V = [bm.verts.new(v) for v in fn_verts]; [bm.faces.new([V[i] for i in f]) for f in faces if len(set(f)) == len(f)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return s.add(bm, col, **k)
    def turn(s, deg, at=(0, 0, 0), frm=0):
        M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(deg), 4, 'Z'); [p[0].transform(M) for p in s.parts[frm:]]
    def into(s, o, at=(0, 0, 0), deg=0, scale=1):
        M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Scale(scale, 4)
        for bm, *r in o.parts: b = bm.copy(); b.transform(M); s.parts.append((b, *r))


# ---------------------------------------------------------------------------------------------- vehicles: length along Y, the nose at +Y
GLASSC, BLACK, TYRE, CHROME, SILVER = '#10161c', '#16181a', '#1a1b1c', '#c8ccce', '#b9bec2'


def wheel(m, x, y, r, w=.2, rim='#b4b9bc', spokes=5):
    s = 1 if x > 0 else -1; m.cyl((x - s * w, y, r), (x, y, r), r, TYRE, 20, gloss=.05); m.cyl((x - s * .02, y, r), (x + s * .012, y, r), r * .66, '#2a2c2e', 18)
    for k in range(spokes): a = k / spokes * tau; m.mesh([(x + s * .02, y + math.cos(a + d) * q, r + math.sin(a + d) * q) for d, q in ((-.34, r * .16), (-.2, r * .62), (.2, r * .62), (.34, r * .16))], [(0, 1, 2, 3)], rim, gloss=.6)
    m.cyl((x, y, r), (x + s * .03, y, r), r * .18, rim, 10, gloss=.6); bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=20, radius=r * .66); bm.free(); m.cyl((x, y, r), (x + s * .015, y, r), r * .7, rim, 20, caps=False, gloss=.6)


def car(m, L, W, prof, belt, zs, wheels, r, paint=1, col='#ffffff', tumble=.2, pillars=(), glass=True, plan=.13, N=34, rim='#b4b9bc', round_=.09, side_glass=None):
    """A body lofted along its length. prof: [(y, top z)] from tail to nose; belt: [(y, z)] the waist line; pillars: y's where the side glass is cut by a post."""
    ip = lambda T, y: next((a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(T, T[1:]) if a[0] <= y <= b[0]), T[-1][1] if y > T[-1][0] else T[0][1])
    ys = sorted({round(-L / 2 + L * i / N, 3) for i in range(N + 1)} | {round(p[0], 3) for p in prof} | {round(p + d, 3) for p in pillars for d in (-.045, .045)}); V, F, G = [], [], []; K = 10
    for y in ys:
        e = abs(y) / (L / 2); w = W / 2 * (1 - plan * max(0, (e - .62) / .38) ** 2.2); t, b = ip(prof, y), min(ip(belt, y), ip(prof, y) - .02); gh = t - b; tw = w - tumble * min(1, gh / .55) * .75; rr = min(round_, gh * .45); z0 = zs + .1 * max(0, (e - .8) / .2)
        V += [(x, y, z) for x, z in ((0, z0), (w * .9, z0), (w * .985, z0 + .1), (w, z0 + .28 * (b - z0)), (w * .995, b - .08), (w * .965, b), (tw + rr * .55, t - rr * 1.1), (tw - rr * .2, t - rr * .3), (tw - rr * 1.6, t), (0, t + .015 * min(1, gh)))]
    n = len(ys); cls = {}
    for i in range(n - 1):
        ya, yb = ys[i], ys[i + 1]; ym = (ya + yb) / 2; ta, tb = ip(prof, ya), ip(prof, yb); gh = min(ta - ip(belt, ya), tb - ip(belt, yb)); slope = abs(tb - ta) / max(.01, yb - ya)
        for j in range(K - 1):
            k = 'b'
            if glass and j == 5 and gh > .22 and not any(abs(ym - p) < .05 for p in pillars) and (side_glass is None or side_glass[0] < ym < side_glass[1]): k = 'g'
            if glass and j >= 7 and ym < L * .43 and slope > .38 and max(ta, tb) - min(ip(belt, ya), ip(belt, yb)) > .16 and min(ta, tb) > ip(belt, ym) - .05: k = 'g'
            for s in (1, -1): cls.setdefault(k, []).append((i * K + j, (i + 1) * K + j, (i + 1) * K + j + 1, i * K + j + 1, s))
    for end in (0, n - 1): [cls.setdefault('b', []).append((end * K + j, end * K + j + 1, end * K + K - 1 - j if 0 else end * K + j + 1, end * K, s)) for j in range(1, K - 1) for s in (1, -1)]
    for k, fs in cls.items():
        bm = bmesh.new(); C = {}
        def vv(i, s):
            p = V[i]; q = (round(p[0] * s, 4), p[1], p[2]); return C.setdefault(q, None) or C.__setitem__(q, bm.verts.new(q)) or C[q]
        for a, b, c, d, s in fs:
            q = []; [q.append(v) for v in (vv(a, s), vv(b, s), vv(c, s), vv(d, s)) if v not in q]
            if len(q) > 2:
                try: bm.faces.new(q)
                except ValueError: pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # (open pieces: outward is away from the body's middle line)
        out = [f for f in bm.faces if f.normal.dot(f.calc_center_median() - Vector((0, max(-L * .3, min(L * .3, f.calc_center_median().y)), .7))) < 0]
        if out: bmesh.ops.reverse_faces(bm, faces=out)
        m.add(bm, GLASSC if k == 'g' else col, gloss=1 if k == 'g' else .75, paint=0 if k == 'g' else paint, smooth=True)
    for y in wheels:
        for s in (1, -1): m.cyl((s * (W / 2 - .2), y, r + .01), (s * (W / 2 + .004), y, r + .01), r + .055, '#0c0d0e', 24, smooth=False); wheel(m, s * (W / 2 + .012), y, r, rim=rim)
    m.box(-W * .42, W * .42, -L * .4, L * .4, zs - .06, zs + .12, '#0d0e0f'); return ip


def lights(m, L, W, zf, zr, ip, wide=.34, h=.12, red='#c01414', hf=.13):
    for s in (1, -1):
        a, b = sorted((s * (W / 2 - .06), s * (W / 2 - .06 - wide))); m.box(a, b, L / 2 - .22, L / 2 - .085, zf, zf + hf, '#eef2f4', gloss=1, glow=.12, bevel=.02); a, b = sorted((s * (W / 2 - .05), s * (W / 2 - .05 - wide * .7))); m.box(a, b, -L / 2 + .02, -L / 2 + .12, zr, zr + h * 1.5, red, gloss=.9, glow=.3, bevel=.02)
        a, b = sorted((s * (W / 2 + .16), s * (W / 2 - .04))); m.box(a, b, L * .155, L * .155 + .1, ip([(0, .98), (1, .98)], 0), 1.12, BLACK, bevel=.03, gloss=.6)
    m.box(-.26, .26, L / 2 - .01, L / 2 + .012, .42, .55, '#f4f5f2', glow=.02); m.box(-.2, .2, -L / 2 - .012, -L / 2 + .01, .62, .76, '#f4f5f2', glow=.02)


def sedan(m):
    L, W = 4.7, 1.8; ip = car(m, L, W, [(-2.35, .82), (-2.25, .98), (-1.62, 1.04), (-.95, 1.4), (-.3, 1.46), (.35, 1.42), (1.12, 1.0), (1.9, .9), (2.25, .78), (2.35, .6)], [(-2.35, .8), (-1.5, .96), (1.1, .9), (2.35, .58)], .2, (-1.38, 1.42), .33, pillars=(-1.28, -.12, .9)); lights(m, L, W, .62, .74, ip); m.box(-.5, .5, L / 2 - .07, L / 2 - .005, .52, .66, BLACK, gloss=.4); m.box(-.75, .75, L / 2 - .12, L / 2 - .01, .28, .42, BLACK)
def hatch(m):
    L, W = 3.95, 1.69; ip = car(m, L, W, [(-1.98, .7), (-1.94, 1.02), (-1.55, 1.42), (-.8, 1.52), (.1, 1.5), (.95, 1.04), (1.55, .94), (1.88, .8), (1.98, .6)], [(-1.98, .9), (-1.2, 1.0), (.95, .92), (1.98, .58)], .19, (-1.22, 1.25), .31, pillars=(-1.15, -.18, .78)); lights(m, L, W, .64, .86, ip, .3, .18); m.box(-.5, .5, L / 2 - .07, L / 2 - .005, .36, .56, BLACK, gloss=.4)
def suv(m):
    L, W = 4.55, 1.85; ip = car(m, L, W, [(-2.28, .8), (-2.22, 1.15), (-1.95, 1.58), (-1.0, 1.7), (.1, 1.68), (.85, 1.16), (1.75, 1.06), (2.18, .9), (2.28, .66)], [(-2.28, 1.0), (-1.4, 1.14), (.85, 1.04), (2.28, .64)], .27, (-1.4, 1.4), .37, pillars=(-1.5, -.3, .68)); lights(m, L, W, .78, .95, ip, .36, .14); m.box(-.6, .6, L / 2 - .07, L / 2 - .005, .55, .8, BLACK, gloss=.4); [m.box(s * .72 - .02, s * .72 + .02, -1.7, .0, 1.7, 1.75, SILVER, gloss=.6) for s in (1, -1)]
def taxi(m):
    """the tall town taxi: upright, deep windows, a sliding door, a lamp on the roof"""
    L, W = 4.4, 1.7; ip = car(m, L, W, [(-2.2, .8), (-2.14, 1.2), (-1.92, 1.66), (-1.2, 1.75), (.2, 1.74), (.98, 1.12), (1.65, 1.0), (2.1, .86), (2.2, .6)], [(-2.2, .95), (-1.2, 1.04), (.98, .98), (2.2, .58)], .19, (-1.35, 1.36), .31, pillars=(-1.45, -.35, .74), tumble=.15); lights(m, L, W, .66, .98, ip, .34, .26); m.box(-.55, .55, L / 2 - .07, L / 2 - .005, .34, .6, CHROME, gloss=.9); m.box(-.3, .3, .06, .22, 1.74, 1.9, '#fff4d4', glow=.9, bevel=.03); m.pic(-.22, .22, 1.76, 1.88, .225, 'taxi', 1); m.box(-.3, .3, .72, .74, 1.22, 1.31, '#ff5a2a', glow=.8); [m.box(*sorted((s * W / 2 - .0, s * (W / 2 + .006))), -1.2, .6, .6, .66, '#e0b23a', gloss=.4) for s in (1, -1)]
def kei(m):
    """a small white van, square as a box"""
    L, W = 3.39, 1.47; ip = car(m, L, W, [(-1.69, 1.5), (-1.6, 1.86), (-1.2, 1.9), (.75, 1.88), (1.4, 1.18), (1.62, 1.06), (1.69, .6)], [(-1.69, 1.05), (1.35, 1.06), (1.69, .58)], .2, (-1.05, 1.22), .27, pillars=(-1.4, -.5, .42, 1.0), tumble=.09, plan=.05, rim='#8b9092'); lights(m, L, W, .68, .72, ip, .24, .2); m.box(-.5, .5, L / 2 - .05, L / 2 - .002, .32, .5, '#2a2c2e'); [m.box(*sorted((s * W / 2, s * (W / 2 + .008))), -1.5, .4, 1.12, 1.15, '#8b9092') for s in (1, -1)]
def truck(m):
    """a two-tonne delivery lorry"""
    W = 1.9; c = '#f2f3f2'; m.box(-W / 2, W / 2, 1.0, 2.62, .52, 2.18, c, bevel=.12, seg=3, gloss=.6, paint=1); m.box(-W / 2 + .08, W / 2 - .08, 2.6, 2.65, 1.22, 2.0, GLASSC, gloss=1, bevel=.02); [m.box(*sorted((s * W / 2, s * (W / 2 + .012))), 1.45, 2.4, 1.28, 1.95, GLASSC, gloss=1) for s in (1, -1)]
    m.box(-W / 2 + .12, W / 2 - .12, 2.6, 2.65, .72, .95, '#2a2c2e'); m.box(-W / 2 - .02, W / 2 + .02, 2.5, 2.72, .38, .6, '#d9dcdc', bevel=.03); [m.box(*sorted((s * .62, s * .88)), 2.6, 2.67, .74, .92, '#f2f6f8', gloss=1, glow=.12) for s in (1, -1)]; m.box(-1.0, 1.0, -2.6, .92, .82, 2.95, '#eef0ee', bevel=.03, gloss=.35)
    for s in (1, -1): [m.box(*sorted((s * 1.0, s * 1.015)), -2.5 + k * .48, -2.47 + k * .48, .9, 2.88, '#c9cccb') for k in range(8)]; m.box(*sorted((s * 1.0, s * 1.018)), -2.1, .5, 1.75, 2.15, '#2f6f9f'); [wheel(m, s * .9, y, .37, .24, '#d9dcdc', 6) for y in (1.78, -1.7)]; m.box(*sorted((s * .98, s * .8)), -2.64, -2.58, .62, .78, '#c01414', glow=.3); m.box(*sorted((s * 1.15, s * 1.0)), 2.35, 2.45, 1.5, 1.95, BLACK, bevel=.03)
    m.box(-.9, .9, -2.5, 2.4, .5, .8, '#1d1f21'); [m.box(-.98, -.02, -2.62, -2.6, .9, 2.9, '#e4e6e4'), m.box(.02, .98, -2.62, -2.6, .9, 2.9, '#e4e6e4')]
def bus(m):
    """a city bus, green below cream, lit inside"""
    L, W = 10.4, 2.5; h = L / 2; m.box(-W / 2, W / 2, -h, h, .34, 2.98, '#f1ecd9', bevel=.16, seg=3, gloss=.6); m.box(-W / 2 - .006, W / 2 + .006, -h + .16, h - .16, .36, 1.12, '#3f8a5c', gloss=.6); m.box(-1.0, 1.0, -h + 1, h - 1.6, 2.98, 3.14, '#e2ddca', bevel=.05)
    for s in (1, -1):
        for k in range(7): a = -h + .55 + k * 1.28; m.box(*sorted((s * W / 2, s * (W / 2 + .012))), a, a + 1.18, 1.28, 2.42, '#f4e2b4', gloss=.9, glow=.36); m.box(*sorted((s * (W / 2 + .008), s * (W / 2 + .016))), a, a + 1.18, 1.98, 2.02, '#22262a')
        [wheel(m, s * (W / 2 - .02), y, .48, .3, '#c9cdce', 8) for y in (-2.7, 3.0)]; [m.cyl((s * (W / 2 - .3), y, .5), (s * (W / 2 + .004), y, .5), .6, '#0c0d0e', 20) for y in (-2.7, 3.0)]; m.box(*sorted((s * .75, s * 1.1)), h - .02, h + .02, .68, .88, '#f6f8f8', gloss=1, glow=.2); m.box(*sorted((s * .95, s * 1.15)), -h - .02, -h + .02, .9, 1.3, '#c01414', glow=.35)
    m.box(-W / 2 + .12, W / 2 - .12, h - .02, h + .03, 1.2, 2.42, GLASSC, gloss=1, bevel=.03); m.box(-.95, .95, h - .02, h + .035, 2.5, 2.86, '#15171a'); m.pic(-.9, .9, 2.52, 2.84, h + .04, 'bus', 1); m.box(-1, 1, -h - .03, -h + .02, 1.5, 2.4, GLASSC, gloss=1)
    X, Y, w, hh = SHEET['busside']; s = -1; m.quad([(s * (W / 2 + .012), -2.0, .48), (s * (W / 2 + .012), 1.9, .48), (s * (W / 2 + .012), 1.9, 1.06), (s * (W / 2 + .012), -2.0, 1.06)][::-1], '#ffffff', uv=[(q / 1024, v / 1024) for q, v in ((X + w, Y), (X, Y), (X, Y + hh), (X + w, Y + hh))], glow=.05)
def scooter(m):
    """a delivery scooter with its box"""
    for y in (-.6, .62): m.cyl((-.05, y, .23), (.05, y, .23), .23, TYRE, 16); m.cyl((-.055, y, .23), (.055, y, .23), .12, SILVER, 12, gloss=.6)
    c = '#f4f5f4'; m.box(-.14, .14, -.75, -.02, .34, .66, c, bevel=.06, seg=2, gloss=.6, paint=1); m.box(-.17, .17, -.02, .42, .28, .36, '#2a2c2e', bevel=.02); m.box(-.2, .2, .38, .5, .34, .95, c, bevel=.05, gloss=.6, paint=1); m.box(-.13, .13, -.62, .0, .66, .76, '#1d1f21', bevel=.04); m.cyl((0, .62, .25), (0, .42, .98), .03, SILVER, 8, gloss=.6); m.cyl((-.32, .4, 1.02), (.32, .4, 1.02), .018, BLACK, 8); m.ball((0, .5, .94), .09, '#f4f8fa', gloss=1, glow=.2); m.box(-.24, .24, -1.0, -.5, .8, 1.26, '#b3262e', bevel=.03, gloss=.4); [m.cyl((s * .3, .42, 1.02), (s * .36, .4, 1.18), .008, BLACK, 6) for s in (1, -1)]; [m.ball((s * .37, .4, 1.2), .05, BLACK, gloss=.5) for s in (1, -1)]
def bicycle(m, col='#3a6f8f', lean=0, basket=True):
    f0 = len(m.parts); r = .33
    for y in (-.52, .55):
        bm = bmesh.new(); V = [[bm.verts.new(((q), y + math.cos(a / 20 * tau) * (r + p), r + .02 + math.sin(a / 20 * tau) * (r + p))) for q, p in ((.014, 0), (0, .016), (-.014, 0), (0, -.014))] for a in range(20)]
        for a in range(20): [bm.faces.new((V[a][b], V[(a + 1) % 20][b], V[(a + 1) % 20][(b + 1) % 4], V[a][(b + 1) % 4])) for b in range(4)]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); m.add(bm, TYRE, smooth=True); m.cyl((-.03, y, r + .02), (.03, y, r + .02), .03, SILVER, 8); [m.cyl((0, y, r + .02), (0, y + math.cos(a) * r, r + .02 + math.sin(a) * r), .0035, '#c8ccce', 3) for a in [k / 10 * tau for k in range(10)]]
        m.mesh([(sx * .035, y + math.cos(a) * (r + .04), r + .02 + math.sin(a) * (r + .04)) for a in [k * .22 + .25 for k in range(11)] for sx in (-1, 1)], [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(10)], col, gloss=.5)
    t = lambda a, b, q=.016, c=col: m.cyl(a, b, q, c, 7, gloss=.5); t((0, -.1, .3), (0, .38, .62)); t((0, -.1, .3), (0, -.2, .78)); t((0, -.1, .3), (0, -.52, .35)); t((0, -.17, .62), (0, -.52, .35)); t((0, .36, .86), (0, .55, .35)); t((0, .38, .6), (0, .34, .98)); t((0, -.14, .42), (0, .4, .5)); m.cyl((-.27, .26, 1.02), (.27, .26, 1.02), .012, SILVER, 6, gloss=.6); m.cyl((0, .26, 1.02), (0, .35, .94), .014, SILVER, 6); m.box(-.09, .09, -.36, -.08, .8, .87, '#2b211b', bevel=.03); [m.box(*sorted((s * .03, s * .12)), -.14 + s * .1, -.04 + s * .1, .2 + s * .08, .23 + s * .08, BLACK) for s in (1, -1)]
    if basket:
        for z in (.72, .8, .9, .98): [m.cyl(a, b, .006, '#9aa0a2', 4) for a, b in (((-.16, .42, z), (.16, .42, z)), ((.16, .42, z), (.16, .68, z)), ((.16, .68, z), (-.16, .68, z)), ((-.16, .68, z), (-.16, .42, z)))]
        m.box(-.15, .15, .43, .67, .71, .72, '#9aa0a2')
    for p in m.parts[f0:]: p[0].transform(Matrix.Rotation(math.radians(lean), 4, 'Y'))


# ---------------------------------------------------------------------------------------------- the pavement
def jihan(m, k=0):
    c = ('#f2f4f3', '#c9262d', '#2b5fa8')[k]; m.box(-.5, .5, -.4, .36, .05, 1.83, c, bevel=.025, gloss=.4); m.box(-.46, .46, -.38, .3, 0, .06, '#2a2c2e'); m.pic(-.47, .47, .1, 1.8, .364, f'jihan{k}', .95)
def jihans(m): [m.into(M(lambda q, k=k: jihan(q, k)), at=(x, 0, 0)) for k, x in ((1, -1.05), (0, 0), (2, 1.05))]; m.box(1.65, 2.05, -.3, .1, 0, .9, '#4a5a64', bevel=.03); [m.cyl((1.85, .105, z), (1.85, .115, z), .08, '#15171a', 12) for z in (.7,)]
def M(f): q = P('t'); f(q); return q
def bikes(m):
    R = random.Random(4)
    for i, c in enumerate(('#3a6f8f', '#b9bec2', '#7a2f36', '#2b2d30', '#d9c9a0', '#4f7a5a')): m.into(M(lambda q: bicycle(q, c, R.uniform(-7, 5), i % 3 != 1)), at=(-1.4 + i * .56, R.uniform(-.06, .06), 0), deg=180 * (i % 4 == 2) + R.uniform(-5, 5))
    m.box(-1.9, 1.9, .3, .36, .02, .07, '#8b9092'); [m.cyl((-1.4 + i * .56 + s * .07, .33, .05), (-1.4 + i * .56 + s * .07, .33, .42), .012, '#8b9092', 5) for i in range(6) for s in (1, -1)]
def leaves(m, x0, x1, y0, y1, z0, z1, n, cols, seed=1, s=.16, flower=None, fl=0):
    """a clipped bush: small tufts over a solid core"""
    R = random.Random(seed); m.box(x0 + .05, x1 - .05, y0 + .05, y1 - .05, z0, z1 - .06, cols[0], bevel=.08)
    for i in range(n):
        f = R.random(); X, Y, Z = R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(z0, z1)
        if f < .4: Z = z1 - .05
        elif f < .72: Y = y1 - .05 if R.random() < .75 else y0 + .05
        else: X = R.choice((x0 + .05, x1 - .05))
        m.ball((X, Y, Z), R.uniform(.6, 1.15) * s, flower if flower and R.random() < fl else R.choice(cols), (1, 1, .75), 1, .25, i)
GREEN = ('#3f5f33', '#4d7340', '#37552f', '#5a7f47')
def planter(m): m.box(-.9, .9, -.28, .28, 0, .48, '#a59d90', bevel=.03); m.box(-.83, .83, -.21, .21, .4, .46, '#4a3a2c'); leaves(m, -.8, .8, -.2, .2, .42, .74, 60, GREEN, 2, .12, '#e86a92', .0); R = random.Random(5); [m.ball((R.uniform(-.8, .8), R.uniform(-.22, .24), R.uniform(.68, .82)), R.uniform(.035, .06), R.choice(('#f2a0bc', '#f7f1ea', '#e8527c', '#f2c84a')), (1, 1, .6), 1) for _ in range(54)]
def ikegaki(m): leaves(m, -1.5, 1.5, -.36, .36, 0, .95, 190, GREEN, 7, .15)      # 3 m of clipped hedge
def satsuki(m):                                                                     # a mound of azalea, in flower
    R = random.Random(8); m.ball((0, 0, .2), .74, '#3f5f33', (1.15, .95, .78), 2, .06, 3)
    for i in range(120): a, e = R.uniform(0, tau), math.asin(R.random() ** .8); x, y, z = math.cos(a) * math.cos(e) * .86, math.sin(a) * math.cos(e) * .71, .2 + math.sin(e) * .58; m.ball((x, y, z), R.uniform(.06, .11), R.choice(('#d8508a', '#e878a8', '#c93c78')) if R.random() < .42 else R.choice(GREEN), (1, 1, .7), 1, .2, i)
def ueki(m):                                                                        # a doorway's two potted olives
    for s in (1, -1):
        x = s * .9; m.cyl((x, 0, 0), (x, 0, .52), .2, '#8a8378', 16, .27); m.cyl((x, 0, .4), (x, 0, 1.05), .025, '#6b5a46', 7); R = random.Random(9 + s)
        for i in range(34): a, r = R.uniform(0, tau), R.uniform(.05, .34); m.ball((x + math.cos(a) * r, math.sin(a) * r, 1.3 + R.uniform(-.34, .44)), R.uniform(.08, .13), R.choice(('#5f7a52', '#76906a', '#4f6a46')), (1, 1, .7), 1, .25, i)
def bench(m): [m.box(-.85, .85, -.22 + k * .12, -.12 + k * .12, .42, .46, '#9a6f46', bevel=.01) for k in range(4)]; [m.box(-.85, .85, -.3 - k * .03, -.27 - k * .03, .56 + k * .14, .66 + k * .14, '#9a6f46', bevel=.01) for k in range(2)]; [(m.box(x - .03, x + .03, -.24, .24, 0, .42, '#33383a', bevel=.01), m.cyl((x, -.24, .4), (x, -.34, .84), .02, '#33383a', 6)) for x in (-.65, .65)]
def gardpipe(m):                                                                    # two metres of the white pipe rail along a kerb
    for x in (-1.5, 1.5): m.cyl((x, 0, 0), (x, 0, .82), .055, '#e9ebe9', 10, gloss=.4); m.ball((x, 0, .83), .058, '#e9ebe9', (1, 1, .6), 1)
    for z in (.34, .56, .76): m.cyl((-1.5, 0, z), (1.5, 0, z), .028, '#e9ebe9', 8, gloss=.4)
def bollard(m): m.cyl((0, 0, 0), (0, 0, .86), .09, '#b9b2a4', 14); m.cyl((0, 0, .86), (0, 0, .95), .09, '#b9b2a4', 14, .05); m.cyl((0, 0, .66), (0, 0, .72), .093, '#5f5a50', 14)
def post(m): m.box(-.28, .28, -.25, .25, .18, 1.28, '#d1262c', bevel=.045, seg=2, gloss=.5); m.box(-.22, .22, -.2, .2, 0, .2, '#3a3d3f'); m.box(-.2, .2, .25, .262, 1.0, 1.06, '#15171a'); m.box(-.2, .2, .25, .262, .86, .92, '#15171a'); m.pic(-.16, .16, .42, .74, .256, 'post', .05)
def board(m): [m.quad([(x1, s * .3, .05), (x0, s * .3, .05), (x0, s * .05, 1.05), (x1, s * .05, 1.05)] if s > 0 else [(x0, s * .3, .05), (x1, s * .3, .05), (x1, s * .05, 1.05), (x0, s * .05, 1.05)], '#5b3f2a') for s in (1, -1) for x0, x1 in ((-.32, .32),)]; X, Y, w, h = SHEET['menu0']; m.quad([(.28, .292, .12), (-.28, .292, .12), (-.28, .07, 1.0), (.28, .07, 1.0)], '#ffffff', uv=[(a / 1024, b / 1024) for a, b in ((X, Y + h), (X + w, Y + h), (X + w, Y), (X, Y))], glow=.18)
def annai(m): m.box(-.75, .75, -.06, .06, .55, 2.1, '#33464a', bevel=.02); m.pic(-.68, .68, .68, 2.02, .064, 'map', .75); m.pic(-.68, .68, .68, 2.02, -.064, 'map', .75, True); [m.box(x - .05, x + .05, -.05, .05, 0, .6, '#33464a') for x in (-.6, .6)]
def busstop(m):
    """a shelter: glass back and side, a lit advertising case, a bench, the stop's own post"""
    f = '#3a4448'; [m.cyl((x, y, 0), (x, y, 2.45), .045, f, 8) for x in (-2.0, 2.0) for y in (-.6,)]; m.box(-2.2, 2.2, -.75, .85, 2.42, 2.52, f, bevel=.02); m.box(-2.1, 2.1, -.7, .8, 2.39, 2.42, '#fff2d8', glow=.55); m.box(-2.0, .95, -.63, -.6, .35, 2.2, '#9fb4ba', gloss=1); m.box(1.0, 2.0, -.68, -.5, .3, 2.2, f, bevel=.02); m.pic(1.06, 1.94, .38, 2.12, -.495, 'poster0', .95)
    m.box(-1.7, .6, -.5, -.18, .42, .47, '#9a6f46', bevel=.01); [m.box(x - .03, x + .03, -.45, -.22, 0, .42, f) for x in (-1.4, .3)]; m.cyl((2.7, .6, 0), (2.7, .6, 2.6), .04, '#c9cdce', 8); m.cyl((2.7, .57, 2.5), (2.7, .63, 2.5), .3, '#f2f4f2', 24, smooth=False); m.pic(2.45, 2.95, 2.36, 2.64, .635, 'stop', .3); m.pic(2.5, 2.9, 1.1, 1.65, .645, 'time', .3); m.box(2.48, 2.92, .6, .64, 1.08, 1.67, '#c9cdce')
def chika(m):
    """stairs down to the subway: granite parapet, a glass and steel canopy, the lit blue sign, steps going down into the light"""
    g, f = '#c4bfb4', '#5a6468'; [m.box(*sorted((s * 1.35, s * 1.65)), -2.6, 2.2, 0, 1.05, g, bevel=.02) for s in (1, -1)]; m.box(-1.65, 1.65, -2.9, -2.6, 0, 1.05, g, bevel=.02); [m.box(*sorted((s * 1.3, s * 1.7)), -2.95, 2.25, 1.05, 1.13, '#d8d3c8', bevel=.015) for s in (1, -1)]; m.box(-1.7, 1.7, -2.95, -2.55, 1.05, 1.13, '#d8d3c8', bevel=.015)
    for k in range(9): m.box(-1.35, 1.35, 2.2 - (k + 1) * .52, 2.2 - k * .52, .0 - .001 * k, .012 + .0, ('#8f8a80', '#6f6a62', '#57534d', '#443f3b', '#35322f', '#2a2826', '#211f1e', '#1a1918', '#151414')[k]); m.box(-1.35, 1.35, 2.2 - k * .52 - .05, 2.2 - k * .52, .012, .02, '#d8b23a', glow=.12)
    [m.cyl((s * 1.5, y, 1.1), (s * 1.5, y, 2.75 if y < 0 else 2.95), .05, f, 8, gloss=.5) for s in (1, -1) for y in (-2.5, -.2, 2.1)]; m.mesh([(-1.95, -3.1, 2.75), (1.95, -3.1, 2.75), (1.95, 2.6, 3.05), (-1.95, 2.6, 3.05), (-1.95, -3.1, 2.83), (1.95, -3.1, 2.83), (1.95, 2.6, 3.13), (-1.95, 2.6, 3.13)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], '#7f8f94', gloss=.9)
    m.box(-1.8, 1.8, 2.45, 2.6, 2.6, 3.05, '#1d2a44', bevel=.015); m.pic(-1.74, 1.74, 2.63, 3.02, 2.605, 'subway', 1); m.box(-1.2, 1.2, -2.2, 1.4, 2.72, 2.75, '#fff4dc', glow=.8); [m.box(*sorted((s * 1.345, s * 1.36)), -2.5, 2.1, .1, 1.0, '#f4ead2', glow=.35) for s in (1, -1)]; m.cyl((-1.3, 2.1, .9), (-1.3, -1.6, .35), .025, SILVER, 6, gloss=.7)
def lamp(m):
    """the tall town lamp: a tapered post, a curved arm, a flat lit head over the road (−Y)… and a small one over the pavement"""
    c = '#39434a'; m.cyl((0, 0, 0), (0, 0, .5), .16, c, 12, .12); m.cyl((0, 0, .5), (0, 0, 7.6), .085, c, 10, .055); q = [(0, 0, 7.5), (0, .2, 7.9), (0, .6, 8.12), (0, 1.3, 8.2)]; [m.cyl(a, b, .045, c, 8) for a, b in zip(q, q[1:])]; m.box(-.16, .16, 1.15, 1.95, 8.14, 8.26, c, bevel=.03); m.box(-.13, .13, 1.2, 1.9, 8.11, 8.14, '#fff1d4', glow=1); m.cyl((0, 0, 4.3), (0, -.7, 4.45), .03, c, 7); m.box(-.1, .1, -1.0, -.55, 4.4, 4.48, c, bevel=.02); m.box(-.08, .08, -.97, -.58, 4.375, 4.4, '#ffe6bc', glow=1)
def gaslamp(m):
    """Ginza's and the palace's lamp: bronze, two glass lanterns"""
    c = '#33403c'; m.cyl((0, 0, 0), (0, 0, .18), .24, c, 12); m.cyl((0, 0, .18), (0, 0, .8), .15, c, 12, .1); m.cyl((0, 0, .8), (0, 0, 4.5), .07, c, 10, .05); m.ball((0, 0, .84), .13, c, (1, 1, .5), 2); m.ball((0, 0, 4.5), .09, c, (1, 1, 1), 2); [m.cyl(a, b, .03, c, 7) for s in (1, -1) for a, b in (((0, 0, 4.2), (s * .35, 0, 4.15)), ((s * .35, 0, 4.15), (s * .55, 0, 4.4)))]
    for s in (1, -1): m.cyl((s * .55, 0, 4.4), (s * .55, 0, 4.46), .13, c, 8); m.cyl((s * .55, 0, 4.46), (s * .55, 0, 4.88), .12, '#fff0cc', 8, .19, smooth=False, glow=1); m.cyl((s * .55, 0, 4.88), (s * .55, 0, 5.08), .24, c, 8, .04); m.ball((s * .55, 0, 5.1), .04, c, n=1); [m.cyl((s * .55 + math.cos(a) * .125, math.sin(a) * .125, 4.46), (s * .55 + math.cos(a) * .195, math.sin(a) * .195, 4.88), .011, c, 4) for a in [k / 4 * tau for k in range(4)]]
def signal(m):
    """a signal mast: the arm along −X over the lanes, three lamps across, the crossing's own lamp. The lit face looks +Y and −Y."""
    c = '#8f979b'; m.cyl((0, 0, 0), (0, 0, 6.5), .11, c, 12, .08); m.cyl((0, 0, 6.1), (-4.6, 0, 6.35), .06, c, 8, .04); m.cyl((0, 0, 5.2), (-1.6, 0, 6.2), .03, c, 6); m.box(-4.6, -3.2, -.14, .14, 5.85, 6.3, '#59636a', bevel=.06, seg=2)
    for s in (1, -1):
        for k, (q, g) in enumerate((('#36e0a0', 1), ('#3a3018', 0), ('#3a1614', 0))): x = -3.9 + s * (k - 1) * .44 * 1; m.cyl((x, s * .14, 6.08), (x, s * .16, 6.08), .15, q, 16, glow=g, gloss=.6); m.cyl((x, s * .14, 6.1), (x, s * .34, 6.12), .17, '#2c3236', 12, caps=False)
    m.box(-2.6, -1.1, -.02, .02, 5.35, 5.75, '#1d4f9c'); m.pic(-2.58, -1.12, 5.36, 5.74, .024, 'street', .4); m.pic(-2.58, -1.12, 5.36, 5.74, -.024, 'street', .4, True); m.box(-.16, .16, -.4, -.12, 2.3, 2.95, '#59636a', bevel=.03); m.box(-.11, .11, -.415, -.4, 2.36, 2.6, '#3ce0a4', glow=1); m.box(-.11, .11, -.415, -.4, 2.66, 2.9, '#2a1614'); m.box(-.1, .1, .1, .22, 1.0, 1.35, '#e8c23a', bevel=.02)
def shokasen(m): m.cyl((0, 0, 0), (0, 0, 2.9), .035, '#c9cdce', 8); m.cyl((0, -.02, 2.7), (0, .02, 2.7), .3, '#c9262d', 24, smooth=False, gloss=.4); m.pic(-.22, .22, 2.0, 2.35, .03, 'plate', .2)
def hako(m): m.box(-.45, .45, -.22, .22, .1, 1.45, '#8d9a8c', bevel=.02); m.box(-.48, .48, -.25, .25, 0, .12, '#a9a59b'); m.box(-.01, .01, .22, .226, .15, 1.4, '#5f6a60'); m.pic(-.36, -.1, .7, 1.06, .228, 'poster1', .02)
def koban(m):
    """a small police box on its corner: cream walls, a red lamp, a lit window"""
    m.box(-2, 2, -1.7, 1.7, 0, 3.0, '#e4dfd2', bevel=.03); m.box(-2.3, 2.3, -2, 2.3, 3.0, 3.25, '#4a5458', bevel=.03); m.box(-1.6, .2, 1.7, 1.72, .5, 2.4, '#ffe9bc', glow=.75, gloss=.8); m.box(.5, 1.5, 1.7, 1.72, .05, 2.4, '#f4e2b4', glow=.6, gloss=.8); [m.box(x - .03, x + .03, 1.72, 1.76, .05, 2.45, '#4a5458') for x in (-1.6, -.7, .2, .5, 1.5)]; m.pic(-1.6, 1.6, 2.5, 2.94, 1.71, 'koban', .8); m.ball((0, 2.05, 2.85), .16, '#ff3a2a', glow=1, gloss=1); m.box(-.06, .06, 1.7, 2.1, 2.9, 2.98, '#4a5458')
def cones(m): [(m.cyl((x, y, .03), (x, y, .7), .15, '#e8541e', 14, .03), m.cyl((x, y, .36), (x, y, .5), .094, '#f4f4f0', 14, .064), m.box(x - .19, x + .19, y - .19, y + .19, 0, .04, '#2a2a2a')) for x, y in ((-1.1, 0), (1.1, 0))]; [m.cyl((-1.1 + k * .275, 0, .66), (-1.1 + (k + 1) * .275, 0, .66), .022, '#e8c23a' if k % 2 else '#1d1d1d', 6) for k in range(8)]
def cafe(m):
    """a café's two tables on the pavement, chairs, an umbrella"""
    for x in (-.95, .95):
        m.cyl((x, 0, .7), (x, 0, .73), .34, '#d9d4c8', 20, gloss=.3); m.cyl((x, 0, 0), (x, 0, .7), .03, '#33383a', 8); m.cyl((x, 0, 0), (x, 0, .03), .22, '#33383a', 14); m.cyl((x + .1, .05, .73), (x + .1, .05, .8), .035, '#f4f1ea', 10); m.cyl((x - .08, -.04, .73), (x - .08, -.04, .86), .03, '#fff0cc', 8, glow=.7)
        for a in (90, 270): y = .68 * (1 if a == 90 else -1); m.box(x - .2, x + .2, y - .2, y + .2, .42, .45, '#a9774a', bevel=.01); s = 1 if y > 0 else -1; m.box(x - .2, x + .2, *sorted((y + s * .18, y + s * .2)), .5, .85, '#a9774a', bevel=.01); [m.cyl((x + i * .17, y + j * .17, 0), (x + i * .17, y + j * .17, .42 if j * s < 0 else .85), .013, '#33383a', 5) for i in (-1, 1) for j in (-1, 1)]
    m.cyl((0, 0, 0), (0, 0, 2.5), .03, '#d9d4c8', 8); m.mesh([(0, 0, 2.62)] + [(math.cos(k / 8 * tau) * 1.45, math.sin(k / 8 * tau) * 1.45, 2.14) for k in range(8)] + [(0, 0, 2.58)], [(0, k + 1, (k + 1) % 8 + 1) for k in range(8)], '#b8402f', smooth=False); m.mesh([(math.cos(k / 8 * tau) * 1.45, math.sin(k / 8 * tau) * 1.45, z) for k in range(8) for z in (2.14, 2.0)], [(k * 2, k * 2 + 1, ((k + 1) % 8) * 2 + 1, ((k + 1) % 8) * 2) for k in range(8)], '#f1e8d6')
def izaka(m):
    """outside a bar under the railway: beer crates for tables and stools, a red lantern, a menu stand"""
    for x in (-.9, .8):
        for z in (0, .34): m.box(x - .23, x + .23, -.19, .19, z, z + .32, ('#e0b22e', '#c9302a')[int(x > 0)], bevel=.015); [m.box(x - .18 + k * .13, x - .1 + k * .13, -.2, .2, z + .12, z + .24, '#4a3a20') for k in range(3)]
        m.box(x - .42, x + .42, -.3, .3, .68, .71, '#a9774a', bevel=.01); [m.cyl((x + i * .12, .05 * i, .71), (x + i * .12, .05 * i, .86), .04, '#e8a82c', 10, glow=.12, gloss=.8) for i in (-1, 1.4)]; m.cyl((x, -.12, .71), (x, -.12, .73), .09, '#f4f1ea', 12); [m.cyl((x + q[0], q[1], 0), (x + q[0], q[1], .44), .15, '#7a2f2a', 12) for q in ((-.55, .35), (.5, -.4))]
def chochins(m):
    """a row of red paper lanterns on a wire"""
    m.cyl((-2, 0, 2.95), (2, 0, 2.95), .012, '#151515', 4)
    for k in range(6): x = -1.75 + k * .7; m.ball((x, 0, 2.6), .17, '#ff5a3a' if k % 3 else '#fff0cc', (1, 1, 1.35), 2, glow=.85); m.cyl((x, 0, 2.8), (x, 0, 2.86), .09, '#151515', 10); m.cyl((x, 0, 2.34), (x, 0, 2.4), .09, '#151515', 10)


# ---------------------------------------------------------------------------------------------- gardens, gates, roofs
def saku(m):                                                                        # four metres of a ministry's iron fence on its stone
    m.box(-2, 2, -.16, .16, 0, .55, '#b5ad9d', bevel=.015); m.box(-2, 2, -.2, .2, .55, .63, '#c9c2b4', bevel=.015); [m.cyl((-1.9 + k * .2, 0, .6), (-1.9 + k * .2, 0, 1.85), .014, '#2b3533', 5) for k in range(20)]; [m.cyl((-1.9 + k * .2, 0, 1.85), (-1.9 + k * .2, 0, 1.97), .026, '#2b3533', 4, .001) for k in range(20)]; [m.box(-2, 2, -.02, .02, z, z + .04, '#2b3533') for z in (.78, 1.7)]; m.box(-2.02, -1.72, -.2, .2, 0, 2.05, '#b5ad9d', bevel=.02); m.box(-2.08, -1.66, -.26, .26, 2.05, 2.16, '#c9c2b4', bevel=.02)
def mon(m):                                                                          # a ministry's gate: four stone posts, lamps, iron leaves, a guard's box
    for s in (1, -1): m.box(*sorted((s * 3.2, s * 4.1)), -.45, .45, 0, 3.0, '#bdb5a5', bevel=.03); m.box(*sorted((s * 3.1, s * 4.2)), -.55, .55, 3.0, 3.2, '#cfc8b9', bevel=.03); m.ball((s * 3.65, 0, 3.5), .25, '#fff0cc', glow=1); m.cyl((s * 3.65, 0, 3.2), (s * 3.65, 0, 3.3), .12, '#2b3533', 10); [m.cyl((s * (.15 + k * .2), 0, .12), (s * (.15 + k * .2), 0, 2.2 + .35 * k / 15), .016, '#2b3533', 5) for k in range(16)]; [m.box(*sorted((0, s * 3.2)), -.025, .025, z, z + .06, '#2b3533') for z in (.2, 1.1, 2.0)]
    m.box(4.9, 6.4, -1.2, .4, 0, 2.6, '#d8d2c4', bevel=.02); m.box(4.7, 6.6, -1.4, .7, 2.6, 2.75, '#4a5458', bevel=.02); m.box(5.05, 6.25, .4, .42, 1.0, 2.2, '#ffe9bc', glow=.6, gloss=.8)
def toro(m):                                                                         # a stone lantern
    c = '#a39d90'; [m.cyl((0, 0, a), (0, 0, b), r, q, 6 if f else 14, r1, smooth=not f) for a, b, r, r1, f, q in ((0, .18, .42, .4, 1, c), (.18, .34, .3, .2, 1, c), (.34, 1.1, .13, .13, 0, c), (1.1, 1.26, .2, .34, 1, c), (1.62, 1.86, .52, .12, 1, '#8f897d'), (1.86, 2.02, .1, .02, 0, c))]; m.cyl((0, 0, 1.26), (0, 0, 1.62), .21, '#ffd592', 6, smooth=False, glow=.8); [m.cyl((math.cos(a) * .22, math.sin(a) * .22, 1.26), (math.cos(a) * .22, math.sin(a) * .22, 1.62), .035, c, 4) for a in [k / 6 * tau for k in range(6)]]
def iwa(m): [m.ball(c, r, q, sq, 2, .14, i) for i, (c, r, sq, q) in enumerate((((0, 0, .25), .7, (1.2, .8, .75), '#8a867c'), ((.95, .2, .12), .42, (1.1, .9, .7), '#9b968a'), ((-.8, .35, .1), .36, (1, 1.1, .7), '#7d796f')))]
def funsui(m):
    """the park's great fountain: a wide basin, a second tier, the water standing up, lit from below"""
    n = 48; st = '#c4bcac'; m.cyl((0, 0, 0), (0, 0, .62), 9.2, st, n, caps=False); m.cyl((0, 0, .62), (0, 0, .62001), 9.2, st, n); m.cyl((0, 0, .625), (0, 0, .63), 8.5, '#3f7f96', n, gloss=1, glow=.12); m.cyl((0, 0, .5), (0, 0, 1.5), 2.2, st, 24, 1.4); m.cyl((0, 0, 1.5), (0, 0, 1.75), 1.4, st, 24, 3.0); m.cyl((0, 0, 1.76), (0, 0, 1.77), 2.8, '#6fb4c8', 24, gloss=1, glow=.25); R = random.Random(2)
    W_ = '#dff2f8'; m.cyl((0, 0, 1.7), (0, 0, 8.2), .42, W_, 10, .05, glow=.42)
    for k in range(16): a = k / 16 * tau; q = [(6.2 - t * 5.2, .6 + 3.6 * 4 * t * (1 - t) * .8) for t in [i / 6 for i in range(7)]]; [m.cyl((math.cos(a) * r0, math.sin(a) * r0, z0), (math.cos(a) * r1, math.sin(a) * r1, z1), .07, W_, 5, glow=.36) for (r0, z0), (r1, z1) in zip(q, q[1:])]
    for k in range(70): a, r = R.uniform(0, tau), R.uniform(0, 1.1); m.ball((math.cos(a) * r, math.sin(a) * r, R.uniform(2, 8)), R.uniform(.08, .22), W_, (1, 1, 1.5), 1, glow=.4)
    [m.ball((math.cos(k / 12 * tau) * 7.6, math.sin(k / 12 * tau) * 7.6, .66), .16, '#bfeaff', (1, 1, .4), 1, glow=1) for k in range(12)]
def shitsugaiki(m):                                                                  # a roof's air-conditioning: four units on a frame, pipes
    for k in range(4): x = -2.1 + k * 1.4; m.box(x - .6, x + .6, -.45, .45, .25, 1.75, '#d4d6d2', bevel=.03); [m.cyl((x, .45, z), (x, .47, z), .32, '#4a5052', 14) for z in (.65, 1.3)]; m.cyl((x, 0, 1.75), (x, 0, 1.82), .36, '#4a5052', 14)
    [m.box(-2.9, 2.9, y - .06, y + .06, .12, .25, '#8b9092') for y in (-.35, .35)]; m.cyl((-2.9, -.6, .4), (2.9, -.6, .4), .08, '#b9bdbb', 8)
def suiso(m): m.cyl((0, 0, 1.1), (0, 0, 3.3), 1.15, '#d9dbd4', 20, gloss=.2); m.cyl((0, 0, 3.3), (0, 0, 3.55), 1.15, '#c9ccc5', 20, .3); [m.cyl((0, 0, z), (0, 0, z + .06), 1.18, '#b4b8b2', 20) for z in (1.4, 2.2, 3.0)]; [m.box(x - .07, x + .07, y - .07, y + .07, 0, 1.1, '#7f8587') for x in (-.7, .7) for y in (-.7, .7)]; [m.cyl((1.2, s * .18, .2), (1.2, s * .18, 3.4), .02, '#7f8587', 5) for s in (1, -1)]; [m.cyl((1.2, -.18, .4 + k * .3), (1.2, .18, .4 + k * .3), .014, '#7f8587', 4) for k in range(10)]
def antena(m): m.cyl((0, 0, 0), (0, 0, 9), .12, '#d8432f', 8, .04); [m.cyl((0, 0, z), (0, 0, z + 1.5), .124 - z * .009, '#f1f1ee', 8) for z in (1.5, 4.5, 7.5)]; [m.cyl((-.8, 0, z), (.8, 0, z), .025, '#c9cdce', 5) for z in (5.2, 6.4, 7.6)]; [m.cyl((.5 * s, .15, 4.0 + s * .4), (.5 * s, .32, 4.0 + s * .4), .42, '#eef0ee', 16) for s in (1, -1)]; m.ball((0, 0, 9.05), .14, '#ff3a2a', glow=1)
def kanbanhane(m): [m.cyl((x, -.9, 0), (x, 0, 4.6), .06, '#6f7679', 5) for x in (-3, -1, 1, 3)]; [m.cyl((x, 0, 0), (x, 0, 5), .06, '#6f7679', 5) for x in (-3, -1, 1, 3)]; [m.cyl((-3.2, 0, z), (3.2, 0, z), .05, '#6f7679', 5) for z in (.9, 2.9, 4.9)]
def motobike(m):
    """a race motorbike with its rider and a cameraman's seat empty: lamps lit"""
    for y in (-.75, .78): m.cyl((-.07, y, .32), (.07, y, .32), .32, TYRE, 20); m.cyl((-.075, y, .32), (.075, y, .32), .2, SILVER, 16, gloss=.6)
    m.box(-.2, .2, -.55, .5, .42, .78, '#2a2d30', bevel=.06); m.box(-.24, .24, -.1, .62, .7, 1.02, '#f4f5f4', bevel=.1, seg=3, gloss=.7, paint=1); m.box(-.17, .17, -.95, -.05, .78, .9, '#1b1c1e', bevel=.05, seg=2); m.box(-.22, .22, .5, .84, .78, 1.15, '#f4f5f4', bevel=.09, seg=3, gloss=.7, paint=1); m.mesh([(-.2, .62, 1.1), (.2, .62, 1.1), (.16, .42, 1.45), (-.16, .42, 1.45)], [(0, 1, 2, 3)], '#9fb4ba', gloss=1); m.box(-.12, .12, .83, .87, .88, 1.02, '#fff8e8', glow=1); m.box(-.1, .1, -1.0, -.95, .78, .86, '#ff2a1a', glow=.9); [m.box(*sorted((s * .22, s * .46)), -.95, -.4, .5, .86, '#d8dad8', bevel=.06, seg=2, gloss=.4) for s in (1, -1)]; m.cyl((-.36, .42, 1.12), (.36, .42, 1.12), .018, BLACK, 7)
    j = '#e8c23a'; m.cyl((0, -.22, .88), (0, -.02, 1.42), .19, j, 12, .23); m.ball((0, 0, 1.46), .22, j, (1, .8, .6), 2); m.ball((0, .06, 1.74), .155, '#f2f2f0', (1, 1.1, 1), 2, gloss=.8); m.box(-.11, .11, .16, .225, 1.7, 1.79, '#15171a', gloss=1, bevel=.02); [(m.cyl((s * .22, -.02, 1.42), (s * .34, .2, 1.18), .06, j, 8), m.cyl((s * .34, .2, 1.18), (s * .32, .42, 1.12), .05, j, 8), m.cyl((s * .14, -.2, .9), (s * .24, .2, .74), .085, '#23262c', 8), m.cyl((s * .24, .2, .74), (s * .24, -.05, .36), .065, '#23262c', 8), m.box(s * .24 - .05, s * .24 + .05, -.08, .18, .28, .36, '#15171a')) for s in (1, -1)]
def teamcar(m):
    """a team's estate with bicycles on its roof"""
    L, W = 4.75, 1.84; ip = car(m, L, W, [(-2.37, .78), (-2.3, 1.08), (-2.0, 1.46), (-1.0, 1.5), (.2, 1.46), (1.1, 1.0), (1.9, .92), (2.27, .78), (2.37, .6)], [(-2.37, .92), (-1.5, .98), (1.1, .92), (2.37, .58)], .19, (-1.4, 1.43), .34, pillars=(-1.45, -.25, .88)); lights(m, L, W, .62, .84, ip, .36, .14); m.box(-.6, .6, L / 2 - .07, L / 2 - .005, .36, .6, BLACK, gloss=.4); [m.box(*sorted((s * W / 2, s * (W / 2 + .008))), -1.9, 1.2, .46, .6, '#15171a', gloss=.4) for s in (1, -1)]
    [m.box(-.78, .78, y - .04, y + .04, 1.55, 1.6, '#2a2c2e') for y in (-1.2, .0)]
    for i, (x, c) in enumerate(((-.55, '#c9302a'), (-.18, '#f4f4f0'), (.2, '#c9302a'), (.56, '#15171a'))): m.into(M(lambda q: bicycle(q, c, 0, False)), at=(x, -.55 + .1 * (i % 2), 1.55), deg=180 * (i % 2), scale=.97)


# ---------------------------------------------------------------------------------------------- an evening under the cherries [tokyo's park, 19 Dec 2026]
def bonbori(m):
    """the festival's paper lamp on its red post, pink over white"""
    m.cyl((0, 0, 0), (0, 0, 2.15), .035, '#a3262c', 8); m.box(-.2, .2, -.2, .2, 2.1, 2.14, '#1d1512'); V = [(x * r, y * r, z) for z, r in ((2.14, .13), (2.62, .2)) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; X, Y, W, H = SHEET['bonbori']; [m.quad([V[a], V[b], V[b + 4], V[a + 4]], '#ffffff', uv=[((X + u * W) / 1024, (Y + v * H) / 1024) for u, v in ((.175, 1), (.825, 1), (1, 0), (0, 0))], glow=.9) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))]; m.mesh([(x, y, z + .001) for x, y, z in V[4:]], [(0, 1, 2, 3)], '#fff4ea', glow=1); m.box(-.23, .23, -.23, .23, 2.62, 2.66, '#1d1512')
def chochinretsu(m):
    """nine metres of lanterns strung between two slim posts, sagging"""
    [m.cyl((x, 0, 0), (x, 0, 3.3), .04, '#3a2a24', 8) for x in (-4.5, 4.5)]; z = lambda x: 3.2 - .42 * (1 - (x / 4.5) ** 2); q = [-4.5 + k * .75 for k in range(13)]; [m.cyl((a, 0, z(a)), (b, 0, z(b)), .01, '#151515', 4) for a, b in zip(q, q[1:])]
    for k, x in enumerate(q[1:-1]): m.ball((x, 0, z(x) - .27), .165, ('#ffb9c9', '#fff0e2')[k % 2], (1, 1, 1.28), 2, glow=1); m.cyl((x, 0, z(x) - .07), (x, 0, z(x) - .02), .08, '#151515', 10); m.cyl((x, 0, z(x) - .51), (x, 0, z(x) - .47), .08, '#151515', 10)
def hanami(m):
    """a picnic: the blue sheet, lunch boxes, bottles, a paper lamp, shoes in a row at its edge"""
    m.box(-1.5, 1.5, -1.2, 1.2, 0, .025, '#2f6fb8', gloss=.4); R = random.Random(3); m.box(-.42, .42, -.3, .3, .03, .2, '#a9774a', bevel=.01)
    for x, y in ((-.2, .05), (.16, -.08)): m.box(x - .14, x + .14, y - .1, y + .1, .2, .28, '#2a1512', bevel=.01); [m.ball((x - .1 + i * .065, y - .05 + j * .09, .29), .03, R.choice(('#f4f0e4', '#e8803a', '#7fae4a', '#d8406a', '#f0cf5a')), n=1) for i in range(4) for j in range(2)]
    [m.cyl((x, y, .03), (x, y, .27), .035, c, 8, gloss=.7) for x, y, c in ((.7, .2, '#3f7a4a'), (.78, .05, '#d9a23a'), (-.75, -.2, '#3f7a4a'))]; [m.cyl((x, y, .2), (x, y, .27), .03, '#f4f1ea', 8) for x, y in ((.36, .2), (-.36, -.2), (.3, -.22))]; m.ball((0, .55, .2), .13, '#fff0d2', (1, 1, 1.2), 2, glow=1); [m.box(-1.2 + k * .3, -1.1 + k * .3, 1.28, 1.52, 0, .08, R.choice(('#23262c', '#b3262e', '#f1efe8', '#6b5a46')), bevel=.02) for k in range(6)]; m.box(1.0, 1.35, -.95, -.65, .03, .33, '#c9302a', bevel=.03)
def demise(m):
    """a food stall: striped awning, a lit counter, skewers on the grill, hanging cloth"""
    m.box(-1.45, 1.45, -.1, .75, 0, .9, '#f1e8d6'); m.box(-1.5, 1.5, -.15, .85, .9, .96, '#a9774a', bevel=.01); m.pic(-1.4, 1.4, .16, .84, .755, 'noren1', .35); [m.cyl((x, y, 0), (x, y, 2.35 if y > 0 else 2.75), .03, '#c9cdce', 8) for x in (-1.45, 1.45) for y in (.8, -1.2)]
    n = 10
    for k in range(n): x0, x1 = -1.7 + k * .34, -1.7 + (k + 1) * .34; c = ('#c9262d', '#f7f1e4')[k % 2]; m.mesh([(x0, -1.35, 2.86), (x1, -1.35, 2.86), (x1, 1.15, 2.34), (x0, 1.15, 2.34)], [(0, 1, 2, 3)], c, glow=.22); m.mesh([(x0, -1.35, 2.85), (x1, -1.35, 2.85), (x1, 1.15, 2.33), (x0, 1.15, 2.33)], [(3, 2, 1, 0)], c, glow=.5); m.mesh([(x0, 1.15, 2.34), (x1, 1.15, 2.34), (x1, 1.17, 2.1), ((x0 + x1) / 2, 1.17, 2.03), (x0, 1.17, 2.1)], [(0, 1, 2, 3, 4)], c, glow=.35)
    m.box(-1.4, 1.4, -1.15, -1.12, .9, 2.6, '#ffe2ae', glow=.75); [m.ball((x, .95, 2.0), .12, '#ff5a3a', (1, 1, 1.3), 2, glow=1) for x in (-1.2, 0, 1.2)]; m.box(-.9, .3, .2, .7, .96, 1.08, '#2a2c2e'); m.box(-.85, .25, .25, .65, 1.08, 1.09, '#ff6a2a', glow=.9); [m.cyl((-.8 + k * .1, .22, 1.12), (-.8 + k * .1, .72, 1.12), .025, '#8a4a20', 6) for k in range(11)]; [m.cyl((.6 + k * .16, .45, .96), (.6 + k * .16, .45, 1.22), .05, c, 10, gloss=.5) for k, c in enumerate(('#c9262d', '#f0c24a', '#3f7a4a', '#f4f1ea'))]
def boathouse(m):
    """the rowing-boat landing: a low timber house on posts, its long window lit, a jetty (+Y, over the water), boats tied to it"""
    w, d = '#7a5a40', '#4a3628'; m.box(-5, 5, -2.2, 1.2, .0, .2, '#8a7050'); m.box(-4.6, 4.6, -2, .4, .2, 2.7, w); m.mesh([(-5.4, -2.7, 2.6), (5.4, -2.7, 2.6), (5.4, 1.5, 2.6), (-5.4, 1.5, 2.6), (-4.4, -.7, 3.9), (4.4, -.7, 3.9)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)], '#6c8272'); m.box(-4.2, 2.2, .4, .43, 1.0, 2.3, '#ffdfa4', glow=.85, gloss=.6); [m.box(x - .04, x + .04, .42, .47, .95, 2.35, d) for x in (-4.2, -3.13, -2.06, -1.0, .07, 1.13, 2.2)]; m.box(2.8, 3.9, .4, .43, .2, 2.3, '#ffd694', glow=.7); m.box(-4.3, 4.3, .42, .5, 2.36, 2.62, '#f4ecd8', glow=.25); [m.ball((x, 1.2, 2.2), .15, '#ffb9c9' if i % 2 else '#fff0e2', (1, 1, 1.3), 2, glow=1) for i, x in enumerate((-4.6, -3.1, -1.6, -.1, 1.4, 2.9, 4.4))]
    m.box(-1.1, 1.1, 1.2, 9, -.02, .14, '#9a7c58'); m.box(-6, 6, 8, 9.6, -.02, .14, '#9a7c58'); [m.cyl((x, y, -2.6), (x, y, .75), .09, d, 8) for x in (-6, -3, -1.1, 1.1, 3, 6) for y in ((8.1, 9.5) if abs(x) > 1.2 else (1.4, 5, 8.1))]; [m.cyl((x, 2.6, -2.6), (x, 1, .1), .11, d, 8) for x in (-4.8, -1.6, 1.6, 4.8)]
    for k, x in enumerate((-5, -3, 3, 5)): m.into(M(lambda q: rowboat(q, ('#f2f0e8', '#3f7fa8', '#c8505a', '#e2b04a')[k])), at=(x, 11.2, -.38), deg=0)
def rowboat(m, c='#f2f0e8', oars=False):
    n = 9; sec = []
    for i in range(n): t = i / (n - 1) * 2 - 1; b = .66 * (1 - max(0, t) ** 2.4 * .94) * (1 - max(0, -t) ** 4 * .25); sec.append((t * 1.85, b, .46 + .16 * t * t))
    for (a, u, h), (b, v, k) in zip(sec, sec[1:]):
        for s in (1, -1): m.mesh([(s * u, a, h), (s * u * .72, a, 0), (s * v * .72, b, 0), (s * v, b, k)], [(0, 1, 2, 3)], c, gloss=.5, smooth=True); m.mesh([(s * u * .97, a, h), (s * u * .7, a, .05), (s * v * .7, b, .05), (s * v * .97, b, k)], [(3, 2, 1, 0)], '#b0916a'); m.box(*sorted((s * (u + v) / 2 - .03, s * (u + v) / 2 + .03)), a, b, (h + k) / 2 - .02, (h + k) / 2 + .03, '#7a5a3a')
        m.mesh([(-u * .7, a, .06), (u * .7, a, .06), (v * .7, b, .06), (-v * .7, b, .06)], [(0, 1, 2, 3)], '#a58a64')
    m.box(-.5, .5, -1.86, -1.8, .02, .6, c); [m.box(-.56, .56, y - .13, y + .13, .34, .39, '#c9a878') for y in (-1.1, 0, .9)]
    if oars: [(m.cyl((s * .6, .1, .55), (s * 1.9, -.35, .06), .022, '#d9b98a', 6), m.box(s * 2.1 - .22, s * 2.1 + .22, -.47, -.33, .0, .03, '#d9b98a')) for s in (1, -1)]
def kobune(m): rowboat(m, '#f2f0e8', True)
def kobune2(m): rowboat(m, '#3f7fa8', True)
def uplight(m): m.cyl((0, 0, 0), (0, 0, .12), .1, '#2a2d30', 10); m.cyl((0, 0, .12), (0, .06, .3), .12, '#2a2d30', 12, .15); m.cyl((0, .06, .3), (0, .062, .306), .13, '#fff0d8', 12, glow=1)
def meihi(m): m.ball((0, 0, .75), .95, '#8f897d', (1.15, .34, 1.0), 2, .07, 4); m.ball((.9, .1, .1), .4, '#7d786d', (1.1, .8, .7), 1, .1, 5); m.ball((-.95, .15, .1), .34, '#989286', (1.1, .9, .7), 1, .1, 6); m.pic(-.62, .62, .62, 1.06, .37, 'chidori', .12)
def takegaki(m):                                                                     # three metres of low bamboo fence, tied with black cord
    [m.cyl((-1.5 + k * .5, -.03, 0), (-1.5 + k * .5, -.03, .62), .035, '#686760', 7) for k in range(7)]; [m.cyl((-1.55, 0, z), (1.55, 0, z), .03, '#7b7a72', 7) for z in (.3, .55)]; [m.box(-1.54 + k * .5, -1.46 + k * .5, -.07, .04, z - .03, z + .03, '#1d1a16') for k in range(7) for z in (.3, .55)]


ASSETS = [bonbori, chochinretsu, hanami, demise, boathouse, kobune, kobune2, uplight, meihi, takegaki, sedan, hatch, suv, taxi, kei, truck, bus, scooter, teamcar, motobike, jihans, bikes, planter, ikegaki, satsuki, ueki, bench, gardpipe, bollard, post, board, annai, busstop, chika, lamp, gaslamp, signal, shokasen, hako, koban, cones, cafe, izaka, chochins, saku, mon, toro, iwa, funsui, shitsugaiki, suiso, antena, kanbanhane]
LOD1 = {'ikegaki': .22, 'planter': .25, 'satsuki': .22, 'ueki': .3, 'bikes': .24, 'jihans': .45, 'lamp': .5, 'gaslamp': .4, 'signal': .45}


# ---------------------------------------------------------------------------------------------- out
def bake(p, ratio=1.0, shade=None):
    """→ corners [(pos, nrm, rgba, mat, uv)], triangles; shaded by 40 rays a corner"""
    V, T = [], []; R = random.Random(1)
    for bm, col, gloss, glow, paint, uv, smooth in p.parts:
        small = ratio < 1 and not uv and len(bm.faces) <= 20 and smooth and max((v.co - bm.verts[0].co).length for v in bm.verts) < .5 if (bm.verts.ensure_lookup_table() or 1) else 0
        if small and R.random() > ratio * 1.7: continue
        b = bm.copy()
        if small: c = sum((v.co for v in b.verts), Vector()) / len(b.verts); [setattr(v, 'co', c + (v.co - c) * 1.3) for v in b.verts]
        if ratio < 1 and not uv and len(b.faces) > 24:
            me = bpy.data.meshes.new('d'); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = max(ratio, 10 / len(b.faces)); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); b.free(); b = bmesh.new(); b.from_mesh(ev.to_mesh()); bpy.data.objects.remove(o)
        if not uv: bmesh.ops.triangulate(b, faces=b.faces)
        b.normal_update(); C = {}
        for f in b.faces:
            idx = []
            for k, l in enumerate(f.loops):
                n = Vector((0, 0, 0))
                if smooth:
                    for q in l.vert.link_faces:
                        if q.normal.dot(f.normal) > .62: n += q.normal * q.calc_area()
                    n = n.normalized() if n.length > 1e-9 else f.normal
                else: n = f.normal
                key = (tuple(round(c, 4) for c in l.vert.co), tuple(round(c, 2) for c in n), uv[k] if uv else 0)
                if key not in C: C[key] = len(V); V.append([l.vert.co.copy(), n.copy(), col, glow, (paint, gloss), uv[k] if uv else (0, 0)])
                idx.append(C[key])
            T += [(idx[0], idx[i], idx[i + 1]) for i in range(1, len(idx) - 1)]
        b.free()
    tree = shade or BVHTree.FromPolygons([v[0] for v in V], T)
    dirs = [Vector((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)) for i in range(40) for z, a in (((i + .5) / 40, i * 2.39996),)]
    for v in V:
        if v[3] >= .5: v.append(1.0); continue
        n = v[1]; q = n.to_track_quat('Z', 'Y') if n.length > .1 else Vector((0, 0, 1)).to_track_quat('Z', 'Y'); hit = 0; tot = 0
        for d in dirs:
            w = q @ d; c = d.z; tot += c; o = v[0] + n * .012
            if w.z < -.02 and o.z / -w.z < 2.5: hit += c * .55 * (1 - (o.z / -w.z) / 2.5)
            h = tree.ray_cast(o, w, 1.6)
            if h[0] is not None: hit += c * (1 - h[3] / 1.6) ** .6
        v.append(max(.2, 1 - .85 * min(1, hit / tot)))
    return V, T, tree


def pack(V, T):
    S = 400 if max(max(abs(c) for c in v[0]) for v in V) < 80 else 200; b = lambda f, xs: base64.b64encode(struct.pack(f'<{len(xs)}{f}', *xs)).decode(); cl = lambda x: max(0, min(255, round(x * 255))); P_, N_, C_, M_, U_ = [], [], [], [], []
    for co, n, col, glow, (paint, gloss), uv, ao in V: P_ += [round(co.x * S), round(co.z * S), round(-co.y * S), 0]; N_ += [round(n.x * 127), round(n.z * 127), round(-n.y * 127), 0]; C_ += [cl(c) for c in col] + [cl(ao)]; M_ += [cl(glow), cl(paint), cl(gloss), 0]; U_ += [round(uv[0] * 65535), round(uv[1] * 65535)]
    return {'s': S, 'n': len(V), 'p': b('h', P_), 'm': b('b', N_), 'c': b('B', C_), 'k': b('B', M_), 'u': b('H', U_) if any(U_) else '', 'i': b('H', [i for t in T for i in t])}


def models():
    out = {}; tot = 0; only = [a for a in sys.argv[1:] if a != 'models']
    for f in ASSETS:
        if only and f.__name__ not in only: continue
        p = P(f.__name__); f(p); V, T, tree = bake(p); V1, T1, _ = bake(p, LOD1.get(f.__name__, .3)); assert len(V) < 65536, f.__name__; out[f.__name__] = [pack(V, T), pack(V1, T1)]; xs = [v[0] for v in V]; tot += len(T); print(f'{f.__name__:12s} {len(T):6d} / {len(T1):5d} tris  {max(v.x for v in xs) - min(v.x for v in xs):.1f} × {max(v.y for v in xs) - min(v.y for v in xs):.1f} × {max(v.z for v in xs):.1f} m', flush=True)
    if only: json.dump(out, open(os.path.join(tempfile.gettempdir(), 'street-part.json'), 'w')); return
    F = os.path.join(ROOT, 'models/nippon/tokyo-street.json'); json.dump({'format': 'bikefree-street-1', 'note': 'Tokyo’s street: tools/blender/nippon/tokyo_street.py', 'sheet': 'models/nippon/tokyo-street.webp', 'assets': out}, open(F, 'w'), separators=(',', ':')); print(tot, 'triangles', os.path.getsize(F) // 1024, 'KB')


def sheet():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (1024, 1024), '#808080'); d = ImageDraw.Draw(im); B, S = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', '/usr/share/fonts/opentype/noto/NotoSerifCJK-Medium.ttc'; ft = lambda z, f=B: ImageFont.truetype(f, z); R = random.Random(6)
    d.rectangle((0, 0, 7, 7), fill='#ffffff')
    def cell(n, bg): x, y, w, h = SHEET[n]; d.rectangle((x - 3, y - 3, x + w + 2, y + h + 2), fill=bg); return x, y, w, h
    txt = lambda x, y, t, z, c, f=B, a='mm': d.text((x, y), t, font=ft(z, f), fill=c, anchor=a)
    for k, (bg, hd) in enumerate((('#f2f4f3', '#2f8a57'), ('#c9262d', '#ffffff'), ('#2b5fa8', '#ffffff'))):   # a machine's front: three lit shelves of bottles and cans, buttons, slot, flap
        x, y, w, h = cell(f'jihan{k}', bg); txt(x + w / 2, y + 16, ('おいしい水とお茶', 'つめた〜い あったか〜い', 'COFFEE & TEA')[k], (19, 15, 20)[k], hd); d.rectangle((x + 10, y + 32, x + w - 10, y + 214), fill='#eaf4fb')
        for r in range(3):
            Y = y + 34 + r * 60; d.rectangle((x + 10, Y + 44, x + w - 10, Y + 47), fill='#b9c8d2'); tall = r < 2
            for j in range(9):
                c = R.choice(('#2f8a57', '#c9262d', '#f1c232', '#2b5fa8', '#6b3a1f', '#f4f4f0', '#e8833a', '#15171a', '#8ac0d8')); X = x + 15 + j * 18; top = Y + (3 if tall else 14); d.rounded_rectangle((X, top + (6 if tall else 0), X + 13, Y + 43), 3, fill=c); tall and d.rectangle((X + 4, top, X + 9, top + 7), fill='#f4f4f0'); d.rectangle((X + 1, Y + 22, X + 12, Y + 33), fill=R.choice(('#ffffff', '#f7e9c0', c))); d.rectangle((X + 1, Y + 49, X + 12, Y + 54), fill='#2b5fa8' if r < 2 else '#c9262d')
        d.rectangle((x + 118, y + 224, x + w - 12, y + 290), fill='#d4d8d8'); d.rectangle((x + 126, y + 232, x + 160, y + 246), fill='#39e08a'); d.rectangle((x + 150, y + 256, x + 154, y + 270), fill='#15171a'); d.rectangle((x + 126, y + 256, x + 144, y + 280), fill='#2a2d30'); d.rectangle((x + 14, y + 224, x + 108, y + 290), fill='#ffffff' if k else '#2f8a57'); txt(x + 61, y + 256, ('お茶', '冷', '珈琲')[k], 36, '#ffffff' if not k else bg); d.rectangle((x + 14, y + 304, x + w - 14, y + 338), fill='#1d2022')
    x, y, w, h = cell('map', '#f1efe6'); [d.line((x + R.randint(0, w), y, x + R.randint(0, w), y + h), fill='#ffffff', width=R.choice((4, 7, 10))) for _ in range(9)]; [d.line((x, y + R.randint(0, h), x + w, y + R.randint(0, h)), fill='#ffffff', width=R.choice((4, 7))) for _ in range(8)]; d.ellipse((x + 24, y + 50, x + 110, y + 140), fill='#a9cf9a', outline='#7fb4d0', width=8); d.rectangle((x, y, x + w, y + 26), fill='#1d3f6f'); txt(x + w / 2, y + 13, '周辺案内図 Area Map', 15, '#ffffff'); txt(x + 66, y + 96, '皇居', 18, '#2f5a3c'); d.ellipse((x + 150, y + 140, x + 164, y + 154), fill='#d8262d')
    x, y, w, h = cell('bus', '#0d0e0e'); txt(x + w / 2, y + 30, '都05 東京駅', 32, '#ffa52a')
    x, y, w, h = cell('busside', '#f4d04a'); txt(x + 130, y + 38, '春のゆず茶', 44, '#b3262e'); d.ellipse((x + 290, y + 8, x + 350, y + 68), fill='#f0a42a'); d.ellipse((x + 342, y + 14, x + 396, y + 68), fill='#e8c23a')
    for n, bg, fg in (('menu0', '#1f2a24', '#f4efe0'), ('menu1', '#f4ecd8', '#3a2418')): x, y, w, h = cell(n, bg); txt(x + w / 2, y + 22, '本日の定食', 17, fg); [txt(x + 8, y + 52 + i * 24, t, 14, fg, B, 'lm') for i, t in enumerate(('さば味噌 900', '天ぷら 1200', '親子丼 850', 'おでん 600', '焼鳥 5本 800', 'ビール 500'))]
    x, y, w, h = cell('taxi', '#fff4d4'); txt(x + w / 2, y + 30, '東京', 38, '#1d1d1d'); x, y, w, h = cell('stop', '#f2f4f2'); txt(x + w / 2, y + 18, 'バス停', 20, '#1d5fa8'); txt(x + w / 2, y + 43, '日比谷', 20, '#1d1d1d')
    x, y, w, h = cell('poster0', '#f7c8d6'); [d.ellipse((a - r, b - r, a + r, b + r), fill=c) for a, b, r, c in [(x + R.randint(0, w), y + R.randint(0, 90), R.randint(8, 20), R.choice(('#fbe3ea', '#f29cb8', '#ffffff'))) for _ in range(30)]]; txt(x + w / 2, y + 118, '桜まつり', 30, '#b3264e'); txt(x + w / 2, y + 152, '千鳥ヶ淵 3.27–4.6', 14, '#6b2a3e')
    x, y, w, h = cell('poster1', '#1d3f6f'); d.polygon([(x, y + 130), (x + 66, y + 44), (x + w, y + 130)], fill='#dfe8f2'); d.ellipse((x + 84, y + 16, x + 116, y + 48), fill='#f4d04a'); txt(x + w / 2, y + 154, '風クリテリウム', 17, '#ffffff'); x, y, w, h = cell('poster2', '#e9e2cf'); d.ellipse((x + 22, y + 26, x + 108, y + 112), fill='#c9262d'); txt(x + w / 2, y + 144, '展覧会', 30, '#1d1d1d')
    x, y, w, h = cell('noren0', '#233a62'); [d.line((x + w * k / 4, y + 24, x + w * k / 4, y + h), fill='#0f1c33', width=3) for k in (1, 2, 3)]; [txt(x + w * (k + .5) / 4, y + 58, t, 40, '#f4efe0', S) for k, t in enumerate('お食事処')]; x, y, w, h = cell('noren1', '#a3262c'); [txt(x + w * (k + .5) / 4, y + 38, t, 40, '#f7ecd4', S) for k, t in enumerate('やきとり')]
    x, y, w, h = cell('subway', '#17439a'); d.ellipse((x + 10, y + 12, x + 70, y + 72), fill='#ffffff'); txt(x + 40, y + 41, '駅', 40, '#17439a'); txt(x + 208, y + 28, '地下鉄 のりば', 34, '#ffffff'); txt(x + 208, y + 65, 'Subway Entrance', 22, '#ffffff'); x, y, w, h = cell('plate', '#c9262d'); txt(x + w / 2, y + 29, '消火栓', 34, '#ffffff'); x, y, w, h = cell('koban', '#1d3f6f'); txt(x + w / 2, y + 29, '交番 KOBAN', 32, '#ffffff')
    x, y, w, h = cell('parking', '#1d5fa8'); txt(x + 50, y + 46, 'P', 82, '#ffffff'); x, y, w, h = cell('cross', '#1d5fa8'); txt(x + 50, y + 50, '歩', 60, '#ffffff'); x, y, w, h = cell('post', '#d1262c'); txt(x + 50, y + 44, '〒', 80, '#ffffff'); x, y, w, h = cell('time', '#fbfbf6'); d.rectangle((x, y, x + w, y + 22), fill='#3f8a5c'); [txt(x + 6, y + 34 + i * 12, f'{6 + i:>2}  ' + ' '.join(f'{(a * 13 + i * 5) % 60:02d}' for a in range(5)), 10, '#1d1d1d', B, 'lm') for i in range(11)]; x, y, w, h = cell('street', '#1d4f9c'); txt(x + w / 2, y + 22, '晴海通り', 34, '#ffffff'); txt(x + w / 2, y + 52, 'Harumi-dori', 18, '#ffffff')
    x, y, w, h = cell('bonbori', '#ffe9e6'); [d.rectangle((x, y + k * 4, x + w, y + k * 4 + 4), fill=(255, int(226 - 62 * max(0, 1 - k / 14)), int(228 - 40 * max(0, 1 - k / 14)))) for k in range(14)]; txt(x + w / 2, y + 62, '桜', 58, '#b81f4e', S); [txt(x + w / 2, y + 106 + 26 * k, t, 25, '#4a2430', S) for k, t in enumerate('まつり')]
    x, y, w, h = cell('chidori', '#6f6a60'); txt(x + w / 2, y + 32, '千鳥ヶ淵', 44, '#f4ecd8', S); txt(x + w / 2, y + 68, '緑道 Chidorigafuchi', 18, '#e4dcc8', S)
    im.save(os.path.join(ROOT, 'models/nippon/tokyo-street.webp'), quality=90)


if __name__ == '__main__': bpy.ops.wm.read_factory_settings(use_empty=True); sheet() if 'sheet' in sys.argv else models()

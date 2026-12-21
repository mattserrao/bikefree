"""The vehicle library: every region's vehicles built the same careful way. [vehicles and people plan, V1, 21 Dec 2026]
(owner: "cars, vehicles tend to be blocky and not well defined"; his choices: each region keeps its own vehicles, a clean stylised look —
real proportions, a rounded body, wheel arches, glass with depth, lights, bumpers and mirrors as shapes — up to ~3,000 triangles near, three levels)

A region's script describes its vehicles with these builders and gets back K.export_lods levels:

    import vehlib as V
    levels = V.build(lambda m, lod: V.sedan(m, lod, paint='#b8452f'))          → (lod0 objects, lod1, lod2) for K.export_lods
    V.export('models/vehicles/style.json', {'vx_sedan': levels, …})

Builders (all take m, lod and keyword parts): car (the lofted body, any profile), sedan, hatch, wagon, suv, pickup, van, minibus, taxi_sign,
bus (city bus or coach), truck (cab + flatbed, box or tipper), scooter, moto, mototaxi, ape. Axes: Blender's, Z up, metres, the nose at +Y,
the wheels' foot at z 0 (written out as three.js by kitlib: x, z, −y). The body is drawn smooth (shared corners, its own normals), the trim flat.
Ported from the Tokyo street cars (tools/blender/nippon/tokyo_street.py car(), the best vehicles the game had), with levels of detail.
"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'osnabrueck'))
import kitlib as K
import bpy, bmesh
from mathutils import Vector, Matrix
tau = math.tau
GLASS, BLACK, TYRE, RIM, CHROME, LAMP, RED, AMBER, PLATE, WELL = '#16202a', '#1b1d1f', '#202122', '#b9bec2', '#cfd3d5', '#eef3f6', '#b8221c', '#e0902a', '#eeeee6', '#0b0c0d'
# per level: body sections along the length, wheel sides, small parts drawn
LOD = [dict(N=17, ws=14, fine=True, mid=True), dict(N=9, ws=9, fine=False, mid=True), dict(N=4, ws=6, fine=False, mid=False)]


def rgb(h): return tuple(int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4))


class Parts:
    """A vehicle as parts: each a bmesh with one colour, smooth (a body: shared corners) or flat (trim)."""
    def __init__(s, name): s.name, s.parts, s.axle = name, [], None

    def add(s, bm, col, smooth=False):
        s.parts.append((bm, col, smooth, s.axle)); return bm

    def box(s, x0, x1, y0, y1, z0, z1, col, bevel=0, seg=1, smooth=False):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), verts=bm.verts); bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts)
        if bevel: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, abs(x1 - x0) * .45, abs(y1 - y0) * .45, abs(z1 - z0) * .45), segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
        return s.add(bm, col, smooth or (bevel and seg > 1))

    def cyl(s, a, b, r, col, n=12, r1=None, caps=True, smooth=True):
        a, b = Vector(a), Vector(b); d = b - a; bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=caps, segments=n, radius1=r, radius2=r if r1 is None else max(r1, .0005), depth=d.length)
        bm.transform(Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); return s.add(bm, col, smooth)

    def ball(s, c, r, col, sq=(1, 1, 1), sub=1):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        for v in bm.verts: v.co = Vector((v.co.x * sq[0] + c[0], v.co.y * sq[1] + c[1], v.co.z * sq[2] + c[2]))
        return s.add(bm, col, True)

    def mesh(s, verts, faces, col, smooth=False):
        bm = bmesh.new(); V = [bm.verts.new(v) for v in verts]
        for f in faces:
            if len(set(f)) == len(f):
                try: bm.faces.new([V[i] for i in f])
                except ValueError: pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return s.add(bm, col, smooth)

    def shift(s, frm, dx=0, dy=0, dz=0):
        M = Matrix.Translation((dx, dy, dz))
        for bm, *_ in s.parts[frm:]: bm.transform(M)
        s.parts[frm:] = [(b, c, sm, None if a is None else (a[0] + dz, a[1] + dy)) for b, c, sm, a in s.parts[frm:]]

    def objects(s):
        out = []
        for i, (bm, col, smooth, _a) in enumerate(s.parts):
            me = bpy.data.meshes.new(f'{s.name}{i}'); bm.to_mesh(me); bm.free()
            o = bpy.data.objects.new(f'{s.name}{i}', me); bpy.context.collection.objects.link(o)
            c = rgb(col) if isinstance(col, str) else col; o['tint'] = list(c); o['flat'] = not smooth
            if smooth:
                for p in me.polygons: p.use_smooth = True
            out.append(o)
        return out


def build(fn, name='veh'):
    """fn(m, lod) for the three levels → (lod0 objects, lod1, lod2)"""
    out = []
    for l in range(3): m = Parts(f'{name}-{l}'); fn(m, l); out.append(m.objects())
    return tuple(out)


def export(path, assets, note=''):
    return K.export_lods(path, assets, scale=100, note=note)


# --------------------------------------------------------------------------------------------- the wheels
def wheel(m, x, y, r, lod, w=.21, rim=RIM, spokes=5, well=True):
    """a tyre with its rim and hub on the side x (+ right, − left), its arch's dark well behind it"""
    L = LOD[lod]; s = 1 if x > 0 else -1; n = L['ws']
    m.axle = None
    if well and lod < 2: m.cyl((x - s * (w + .14), y, r + .055), (x - s * .02, y, r + .055), r + .055, WELL, n, caps=False, smooth=False)   # (its foot at the ground, not under it)
    m.axle = (r, y); m.cyl((x - s * w, y, r), (x, y, r), r, TYRE, n)
    if lod < 2:
        m.cyl((x - s * .03, y, r), (x + s * .008, y, r), r * .68, rim, n)
        if L['fine']: m.cyl((x, y, r), (x + s * .012, y, r), r * .5, '#5c6064' if rim != BLACK else '#2a2c2e', n)
        if L['fine']:
            for k in range(spokes):
                a = k / spokes * tau
                m.mesh([(x + s * .014, y + math.cos(a + d) * q, r + math.sin(a + d) * q) for d, q in ((-.3, r * .14), (-.16, r * .6), (.16, r * .6), (.3, r * .14))], [(0, 1, 2, 3)], rim)
            m.cyl((x + s * .01, y, r), (x + s * .03, y, r), r * .16, rim, 10)
    m.axle = None   # (the wheel's parts done: what follows doesn't turn)


def arch(m, x, y, r, lod, col, depth=.06):
    """a wheel-arch lip in the body colour round the top of the well (the line that makes a car read as a car)"""
    if lod == 2: return
    n = 9 if lod == 0 else 5; s = 1 if x > 0 else -1; R0, R1 = r + .07, r + .14
    V = []
    for k in range(n + 1):
        a = math.pi * (.06 + .88 * k / n); c, z = math.cos(a), math.sin(a)
        V += [(x + s * .005, y + c * R0, r + z * R0), (x + s * .005, y + c * R1, r + z * R1), (x - s * depth, y + c * R1, r + z * R1)]
    F = [(3 * k, 3 * k + 3, 3 * k + 4, 3 * k + 1) for k in range(n)] + [(3 * k + 1, 3 * k + 4, 3 * k + 5, 3 * k + 2) for k in range(n)]
    m.mesh(V, F, col)


# --------------------------------------------------------------------------------------------- the lofted body
def ip(T, y):
    for a, b in zip(T, T[1:]):
        if a[0] <= y <= b[0]: return a[1] + (b[1] - a[1]) * (y - a[0]) / ((b[0] - a[0]) or 1)
    return T[-1][1] if y > T[-1][0] else T[0][1]


def car(m, lod, L, W, prof, belt, zs, wheels, r, paint, tumble=.2, pillars=(), plan=.13, round_=.09, side_glass=None, rim=RIM, wheel_w=.21, sill=BLACK, glass=GLASS):
    """A body lofted along its length (the Tokyo cars' way). prof: [(y, roof/bonnet top z)] tail → nose; belt: [(y, z)] the waist (where the glass
    starts); zs: the sill's height; wheels: their y's; r: their radius; pillars: y's where the side glass is cut by a post; plan: how much the
    corners round in plan; tumble: how much the glass leans in."""
    N = LOD[lod]['N']; RING = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9) if lod < 2 else (0, 2, 3, 5, 7, 9); K_ = len(RING)
    ys = sorted(({round(-L / 2 + L * i / N, 3) for i in range(N + 1)} if lod < 2 else {round(-L / 2, 3), round(L / 2, 3)}) | {round(p[0], 3) for p in prof} | ({round(p + d, 3) for p in pillars for d in (-.045, .045)} if lod < 2 else set()))
    V = []
    for y in ys:
        e = abs(y) / (L / 2); w = W / 2 * (1 - plan * max(0, (e - .62) / .38) ** 2.2); t, b = ip(prof, y), min(ip(belt, y), ip(prof, y) - .02); gh = t - b
        tw = w - tumble * min(1, gh / .55) * .75; rr = min(round_, gh * .45); z0 = zs + .1 * max(0, (e - .8) / .2)
        ring = ((0, z0), (w * .9, z0), (w * .985, z0 + .1), (w, z0 + .28 * (b - z0)), (w * .995, b - .08), (w * .965, b), (tw + rr * .55, t - rr * 1.1), (tw - rr * .2, t - rr * .3), (tw - rr * 1.6, t), (0, t + .015 * min(1, gh)))
        V += [(ring[r][0], y, ring[r][1]) for r in RING]
    n = len(ys); cls = {}
    for i in range(n - 1):
        ya, yb = ys[i], ys[i + 1]; ym = (ya + yb) / 2; ta, tb = ip(prof, ya), ip(prof, yb); gh = min(ta - ip(belt, ya), tb - ip(belt, yb)); slope = abs(tb - ta) / max(.01, yb - ya)
        for j in range(K_ - 1):
            k = 'b'
            J = RING[j]
            if J == 5 and gh > .22 and not any(abs(ym - p) < .05 for p in pillars) and (side_glass is None or side_glass[0] < ym < side_glass[1]): k = 'g'
            if J >= 7 and slope > .38 and max(ta, tb) - min(ip(belt, ya), ip(belt, yb)) > .16 and min(ta, tb) > ip(belt, ym) - .05: k = 'g'
            if J == 0: k = 's'   # the underside: dark
            for sd in (1, -1): cls.setdefault(k, []).append((i * K_ + j, (i + 1) * K_ + j, (i + 1) * K_ + j + 1, i * K_ + j + 1, sd))
    # the two ends: a fan from the middle line
    for end in (0, n - 1):
        for j in range(1, K_ - 1):
            for sd in (1, -1): cls.setdefault('b', []).append((end * K_, end * K_ + j, end * K_ + j + 1, end * K_, sd))
    for k, fs in cls.items():
        bm = bmesh.new(); C = {}
        def vv(i, sd):
            p = V[i]; q = (round(p[0] * sd, 4), p[1], p[2])
            if q not in C: C[q] = bm.verts.new(q)
            return C[q]
        for a, b, c, d, sd in fs:
            q = []
            for v in (vv(a, sd), vv(b, sd), vv(c, sd), vv(d, sd)):
                if v not in q: q.append(v)
            if len(q) > 2:
                try: bm.faces.new(q)
                except ValueError: pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        out = [f for f in bm.faces if f.normal.dot(f.calc_center_median() - Vector((0, max(-L * .3, min(L * .3, f.calc_center_median().y)), .7))) < 0]
        if out: bmesh.ops.reverse_faces(bm, faces=out)
        m.add(bm, glass if k == 'g' else sill if k == 's' else paint, smooth=True)
    for y in wheels:
        for sd in (1, -1):
            wheel(m, sd * (W / 2 + .01), y, r, lod, wheel_w, rim); arch(m, sd * (W / 2 * .985 + .012), y, r, lod, paint)
    return lambda y: ip(prof, y)


def fittings(m, lod, L, W, zf, zr, top, wide=.32, h=.12, hr=None, mirror_y=None, mirror_z=1.0, grille=BLACK, bumper=BLACK, plate=True, rear_bar=True):
    """lamps, grille, bumpers, mirrors and plates on a lofted body: zf the headlamps' foot, zr the tail lamps'; top(y) the body's top there"""
    hr = hr or h * 1.4; fine = LOD[lod]['fine']
    if lod == 2: return
    for s in (1, -1):
        a, b = sorted((s * (W / 2 - .07), s * (W / 2 - .07 - wide)))
        m.box(a, b, L / 2 - .2, L / 2 - .07, zf, zf + h, LAMP, bevel=.025 if fine else 0, seg=2 if fine else 1)
        a, b = sorted((s * (W / 2 - .05), s * (W / 2 - .05 - wide * .75)))
        m.box(a, b, -L / 2 + .02, -L / 2 + .13, zr, zr + hr, RED, bevel=.02 if fine else 0)
        if lod < 2 and mirror_y is not None:
            a, b = sorted((s * (W / 2 + .14), s * (W / 2 - .03)))
            m.box(a, b, mirror_y, mirror_y + .1, mirror_z, mirror_z + .12, BLACK, bevel=.03 if fine else 0, seg=2 if fine else 1)
        if fine: a, b = sorted((s * (W / 2 - .02), s * (W / 2 - .02 - .08))); m.box(a, b, L / 2 - .1, L / 2 - .03, zf - .1, zf - .03, AMBER)
    if lod < 2:
        m.box(-W * .3, W * .3, L / 2 - .06, L / 2 + .005, zf - .02, zf + h * .95, grille, bevel=.02 if fine else 0)
        m.box(-W / 2 + .02, W / 2 - .02, L / 2 - .1, L / 2 + .04, zf - .32, zf - .12, bumper, bevel=.05 if fine else 0, seg=2 if fine else 1, smooth=fine)
        if rear_bar: m.box(-W / 2 + .02, W / 2 - .02, -L / 2 - .04, -L / 2 + .1, zr - .36, zr - .14, bumper, bevel=.05 if fine else 0, seg=2 if fine else 1, smooth=fine)
        if plate and fine:
            m.box(-.25, .25, L / 2 + .03, L / 2 + .05, zf - .3, zf - .17, PLATE); m.box(-.25, .25, -L / 2 - .06, -L / 2 - .04, zr - .02, zr + .1, PLATE)


# --------------------------------------------------------------------------------------------- cars
def sedan(m, lod, paint='#9a3b2e', L=4.6, W=1.78, rim=RIM, plate=True):
    """a four-door saloon"""
    k = L / 4.7
    top = car(m, lod, L, W, [(y * k, z) for y, z in ((-2.35, .82), (-2.25, .98), (-1.62, 1.04), (-.95, 1.4), (-.3, 1.46), (.35, 1.42), (1.12, 1.0), (1.9, .9), (2.25, .78), (2.35, .6))],
              [(y * k, z) for y, z in ((-2.35, .8), (-1.5, .96), (1.1, .9), (2.35, .58))], .2, (-1.38 * k, 1.42 * k), .32, paint, pillars=(-1.28 * k, -.12 * k, .9 * k), rim=rim)
    fittings(m, lod, L, W, .6, .74, top, mirror_y=.72 * k, mirror_z=.95, plate=plate)


def hatch(m, lod, paint='#3c6a8a', L=3.95, W=1.69, rim=RIM):
    """a small hatchback"""
    k = L / 3.95
    top = car(m, lod, L, W, [(y * k, z) for y, z in ((-1.98, .7), (-1.94, 1.02), (-1.55, 1.42), (-.8, 1.52), (.1, 1.5), (.95, 1.04), (1.55, .94), (1.88, .8), (1.98, .6))],
              [(y * k, z) for y, z in ((-1.98, .9), (-1.2, 1.0), (.95, .92), (1.98, .58))], .19, (-1.22 * k, 1.25 * k), .3, paint, pillars=(-1.15 * k, -.18 * k, .78 * k), rim=rim)
    fittings(m, lod, L, W, .62, .86, top, wide=.28, h=.12, hr=.2, mirror_y=.62 * k, mirror_z=.98)


def wagon(m, lod, paint='#6f7a5c', L=4.75, W=1.8, rim=RIM, rails=True):
    """an estate car, a long roof to the tail"""
    k = L / 4.75
    top = car(m, lod, L, W, [(y * k, z) for y, z in ((-2.37, .78), (-2.33, 1.12), (-2.15, 1.44), (-1.0, 1.48), (.35, 1.45), (1.12, 1.0), (1.9, .9), (2.27, .78), (2.37, .6))],
              [(y * k, z) for y, z in ((-2.37, .92), (-1.5, .97), (1.1, .9), (2.37, .58))], .2, (-1.42 * k, 1.42 * k), .32, paint, pillars=(-2.0 * k, -1.2 * k, -.1 * k, .92 * k), rim=rim)
    fittings(m, lod, L, W, .6, .84, top, hr=.22, mirror_y=.74 * k, mirror_z=.95)
    if rails and lod < 2:
        for s in (1, -1): m.box(*sorted((s * (W / 2 - .2), s * (W / 2 - .26))), -1.9 * k, .25 * k, 1.47, 1.53, BLACK)


def suv(m, lod, paint='#4a5a48', L=4.55, W=1.85, rim=RIM, spare=False, rack=False):
    """a tall four-by-four"""
    k = L / 4.55
    top = car(m, lod, L, W, [(y * k, z) for y, z in ((-2.28, .8), (-2.22, 1.15), (-1.95, 1.62), (-1.0, 1.72), (.1, 1.7), (.85, 1.18), (1.75, 1.08), (2.18, .92), (2.28, .66))],
              [(y * k, z) for y, z in ((-2.28, 1.0), (-1.4, 1.14), (.85, 1.06), (2.28, .64))], .3, (-1.4 * k, 1.4 * k), .37, paint, pillars=(-1.5 * k, -.3 * k, .68 * k), tumble=.16, rim=rim, wheel_w=.25)
    fittings(m, lod, L, W, .8, .98, top, wide=.34, h=.14, hr=.24, mirror_y=.58 * k, mirror_z=1.12)
    if spare and lod < 2: m.cyl((0, -L / 2 - .02, .95), (0, -L / 2 - .26, .95), .36, TYRE, LOD[lod]['ws']); m.cyl((0, -L / 2 - .25, .95), (0, -L / 2 - .28, .95), .25, paint, LOD[lod]['ws'])
    if rack and lod < 2:
        for s in (1, -1): m.box(*sorted((s * (W / 2 - .16), s * (W / 2 - .22))), -1.7 * k, .55 * k, 1.72, 1.8, BLACK)
        for y in (-1.4, -.6, .25): m.box(-W / 2 + .16, W / 2 - .16, y * k, y * k + .05, 1.78, 1.82, BLACK)


def pickup(m, lod, paint='#d8d9d6', L=5.3, W=1.86, rim=RIM, bed='#3a3c3e', double=False, load=None, bumper=BLACK, grille=BLACK, boxy=0):
    """a pickup ('ute', 'bakkie', 'camioneta'): a cab and an open load bed"""
    k = L / 5.3; cab_back = (-.35 if double else .15) * k
    top = car(m, lod, L, W, [(y * k, z) for y, z in ((-2.65, .78), (-2.6, 1.04), (cab_back / k - .06, 1.04), (cab_back / k + .02, 1.72), (.95, 1.78), (1.45, 1.22), (2.25, 1.08), (2.6, .92), (2.65, .66))],
              [(y * k, z) for y, z in ((-2.65, 1.02), (cab_back / k, 1.04), (cab_back / k + .05, 1.1), (1.45, 1.06), (2.65, .64))], .32, (-1.72 * k, 1.62 * k), .38, paint,
              pillars=(cab_back + .1, (.45 if double else .62) * k) if True else (), tumble=.12, rim=rim, wheel_w=.25, side_glass=(cab_back + .02, 1.5 * k))
    # the bed: its floor and the inner faces of its sides and gate (the loft is a closed shell: the bed is drawn over it, dark)
    if lod < 2:
        m.box(-W / 2 + .1, W / 2 - .1, -L / 2 + .12, cab_back - .1, 1.0, 1.06, bed)
        for s in (1, -1): m.box(*sorted((s * (W / 2 - .02), s * (W / 2 - .1))), -L / 2 + .06, cab_back - .05, 1.06, 1.12, paint)
    fittings(m, lod, L, W, .8, .82, top, wide=.34, h=.14, hr=.26, mirror_y=(cab_back / k + .75) * k, mirror_z=1.16, rear_bar=True, bumper=bumper, grille=grille)
    if load and lod < 2: load(m, lod, -L / 2 + .2, cab_back - .15, W - .3)


def van(m, lod, paint='#e8e8e4', L=4.9, W=1.9, rim=RIM, high=False, windows=True, stripe=None):
    """a panel van or people carrier (high: a tall roof)"""
    k = L / 4.9; H = 2.25 if high else 1.95
    top = car(m, lod, L, W, [(y * k, z) for y, z in ((-2.45, .7), (-2.42, H - .1), (-2.3, H), (1.0, H), (1.55, 1.36), (2.1, 1.08), (2.42, .82), (2.45, .62))],
              [(y * k, z) for y, z in ((-2.45, 1.08), (1.2, 1.08), (2.45, .62))], .22, (-1.55 * k, 1.6 * k), .33, paint, tumble=.09, plan=.06,
              pillars=(-1.75 * k, -.6 * k, .55 * k, 1.05 * k) if windows else (1.05 * k,), side_glass=None if windows else (.6 * k, 1.5 * k), rim=rim)
    fittings(m, lod, L, W, .7, .86, top, wide=.3, h=.14, hr=.3, mirror_y=1.12 * k, mirror_z=1.15)
    if stripe and lod < 2:
        for s in (1, -1): m.box(*sorted((s * (W / 2 - .005), s * (W / 2 + .01))), -L / 2 + .25, L / 2 - .9, .95, 1.05, stripe)


def taxi_sign(m, lod, y=-.25, z=1.46, col='#f4d23a', w=.5):
    if lod == 2: return
    m.box(-w / 2, w / 2, y - .14, y + .14, z, z + .13, col, bevel=.03 if LOD[lod]['fine'] else 0, seg=2)


# --------------------------------------------------------------------------------------------- big vehicles: buses and lorries
def bus(m, lod, body='#e6e2d6', band=None, L=11.5, W=2.5, H=3.1, coach=False, roof=None, windows_col=GLASS, door=BLACK, rim='#c9cdce', skirt=BLACK):
    """a city bus or a coach, lofted like the cars: rounded roof edges and corners, a window band cut by pillars, a deep windscreen, a door, wheels in arches"""
    fine = LOD[lod]['fine']; h = L / 2; belt = 1.25 if coach else 1.12
    nose = [(h - .55, H), (h - .12, H - .22), (h, H - .55), (h, .5)] if coach else [(h - .25, H), (h - .04, H - .12), (h, H - .3), (h, .5)]
    prof = [(-h, .5), (-h, H - .3), (-h + .1, H - .08), (-h + .35, H)] + nose
    span = 1.75 if coach else 1.5; n = max(4, int((L - 3.2) / span)); pil = tuple(-h + 1.2 + k * (L - 3.0) / n for k in range(n + 1))
    axles = (h - 2.35, -h + (2.9 if coach else 2.6)) + ((-h + 1.55,) if coach and L > 11 else ())
    top = car(m, lod, L, W, prof, [(-h, belt), (h, belt)], .34, axles, .5, body, tumble=.03, plan=.04, round_=.22, pillars=pil, rim=rim, wheel_w=.3, sill=skirt, glass=windows_col)
    if band and lod < 2:
        cuts = sorted((a - .7, a + .7) for a in axles); ys, y = [], -h + .25   # (broken at the wheel arches: across them it fought the arch for the same place)
        for a0, a1 in cuts: ys += [(y, a0)] if a0 > y + .1 else []; y = max(y, a1)
        ys += [(y, h - .25)]
        for sd in (1, -1):
            for y0, y1 in ys: m.box(*sorted((sd * (W / 2 - .004), sd * (W / 2 + .012))), y0, y1, .55, belt - .12, band)
    # the windscreen down the whole nose, the destination board above it, the rear window; the door on the kerb side (+x)
    m.box(-W / 2 + .12, W / 2 - .12, h - .01, h + .022, 1.0 if not coach else 1.15, H - .45 if not coach else H - .7, windows_col, bevel=.06 if fine else 0)
    if lod < 2:
        m.box(-W / 2 + .3, W / 2 - .3, h - .02, h + .025, H - .4 if not coach else H - .65, H - .12 if not coach else H - .45, '#1a1c1e'); fine and m.box(-W / 2 + .38, W / 2 - .38, h + .02, h + .03, H - .35 if not coach else H - .6, H - .18 if not coach else H - .5, '#f0b030')
        m.box(*sorted(((W / 2 - .01), (W / 2 + .018))), h - 1.55, h - .38, .45, H - .25, door)
        m.box(-W / 2 + .18, W / 2 - .18, -h - .025, -h + .01, belt + .25, H - .45, windows_col)
        for sd in (1, -1):
            m.box(*sorted((sd * (W / 2 - .14), sd * (W / 2 - .48))), h - .02, h + .035, .62, .8, LAMP); m.box(*sorted((sd * (W / 2 - .12), sd * (W / 2 - .3))), -h - .035, -h + .02, .7, 1.25, RED)
            if fine: m.cyl((sd * (W / 2 - .05), h - .25, 2.45), (sd * (W / 2 + .3), h + .05, 2.45), .025, BLACK, 5); m.box(*sorted((sd * (W / 2 + .22), sd * (W / 2 + .36))), h - .02, h + .1, 1.95, 2.42, BLACK, bevel=.03)
        m.box(-W / 2 + .03, W / 2 - .03, h - .06, h + .13, .3, .58, BLACK, bevel=.05 if fine else 0, seg=2 if fine else 1, smooth=fine); m.box(-W / 2 + .03, W / 2 - .03, -h - .13, -h + .06, .3, .58, BLACK, bevel=.05 if fine else 0)
        if roof: m.box(-W / 2 + .55, W / 2 - .55, -h * .45, h * .2, H - .02, H + .2, roof, bevel=.08 if fine else 0, seg=2 if fine else 1, smooth=fine)


def truck(m, lod, cab='#2f62a8', body='flat', body_col='#8b6a46', L=7.4, W=2.3, cab_h=2.7, rim='#d0d3d4', load=None):
    """a lorry: a lofted forward-control cab (its windscreen raked, its corners rounded), a chassis and a body (flat: a dropside flatbed, box, tipper)"""
    fine = LOD[lod]['fine']; h = L / 2; cl = 2.0
    k0 = len(m.parts)
    car(m, lod, cl, W, [(-cl / 2, .62), (-cl / 2, cab_h - .12), (-cl / 2 + .12, cab_h), (cl / 2 - .45, cab_h), (cl / 2 - .12, cab_h - .2), (cl / 2 - .02, 1.6), (cl / 2, .62)],
        [(-cl / 2, 1.55), (cl / 2, 1.5)], .62, (), .5, cab, tumble=.06, plan=.12, round_=.16, pillars=(-cl / 2 + .55,), rim=rim, sill=BLACK)
    m.shift(k0, dy=h - cl / 2)
    if lod < 2:
        m.box(-W * .32, W * .32, h - .03, h + .02, .9, 1.38, '#2e3134', bevel=.02 if fine else 0)                          # the grille
        m.box(-W / 2 + .02, W / 2 - .02, h - .1, h + .1, .42, .78, BLACK, bevel=.05 if fine else 0, seg=2 if fine else 1, smooth=fine)   # the bumper
        for sd in (1, -1):
            m.box(*sorted((sd * (W / 2 - .12), sd * (W / 2 - .44))), h - .03, h + .03, .85, 1.02, LAMP)
            fine and m.cyl((sd * (W / 2 - .05), h - .3, 2.1), (sd * (W / 2 + .28), h - .05, 2.1), .022, BLACK, 5)
            fine and m.box(*sorted((sd * (W / 2 + .2), sd * (W / 2 + .32))), h - .1, h, 1.75, 2.2, BLACK, bevel=.03)
            m.box(*sorted((sd * (W / 2 - .05), sd * (W / 2 + .06))), h - cl + .05, h - cl + .55, .35, .95, BLACK)        # the step and mudguard
    m.box(-.45, .45, -h + .2, h - cl + .1, .5, .78, BLACK)                                                                   # the chassis
    for y in (h - 1.0,) + ((-h + 1.55, -h + .6) if L > 7 else (-h + 1.4,)):
        for sd in (1, -1): wheel(m, sd * (W / 2 - .02), y, .5, lod, .32, rim, 6)
    y0, y1 = -h + .05, h - cl - .1
    if body == 'box': m.box(-W / 2 - .02, W / 2 + .02, y0, y1, .82, 3.2, body_col, bevel=.05 if lod < 2 else 0)
    elif body == 'tipper':
        m.box(-W / 2, W / 2, y0, y1, .82, .95, '#3a3c3e'); [m.box(*sorted((sd * W / 2, sd * (W / 2 - .1))), y0, y1, .95, 1.85, body_col) for sd in (1, -1)]; m.box(-W / 2, W / 2, y0, y0 + .1, .95, 1.85, body_col); m.box(-W / 2, W / 2, y1 - .1, y1, .95, 2.1, body_col)
    else:
        m.box(-W / 2, W / 2, y0, y1, .82, .98, '#3e3226')
        for sd in (1, -1): m.box(*sorted((sd * W / 2, sd * (W / 2 - .07))), y0, y1, .98, 1.55, body_col)
        m.box(-W / 2, W / 2, y0, y0 + .07, .98, 1.55, body_col); m.box(-W / 2, W / 2, y1 - .07, y1, .98, 1.75, body_col)
        if lod < 2:
            for sd in (1, -1):
                for z in (1.17, 1.36): m.box(*sorted((sd * (W / 2 + .002), sd * (W / 2 + .012))), y0 + .05, y1 - .05, z, z + .025, '#3a2e22')
    if load and lod < 2: load(m, lod, y0 + .1, y1 - .1, W - .2)


# --------------------------------------------------------------------------------------------- two and three wheels
def scooter(m, lod, paint='#7fb7a8', seat=BLACK, rider=False):
    """a step-through scooter, Vespa-style: the curved leg shield, the swelling side panels, the round headlamp"""
    fine = LOD[lod]['fine']; ws = max(8, LOD[lod]['ws'] - 4)
    for y in (-.55, .58): m.cyl((-.05, y, .2), (.05, y, .2), .2, TYRE, ws); (lod < 2) and m.cyl((-.055, y, .2), (.055, y, .2), .11, RIM, ws)
    # the body: the rear swell (a squashed ball), the floor, the leg shield (a curved sheet) and the front mudguard
    m.ball((0, -.38, .45), .3, paint, sq=(.85, 1.35, .78), sub=2 if fine else 1)
    m.box(-.15, .15, -.12, .36, .2, .3, paint, bevel=.04 if fine else 0)                                       # the floor
    # the leg shield: a curved panel 5 cm thick, from the floor's front edge up to the steering head
    n = 6 if fine else 3; V = []
    for k in range(n + 1):
        a = -.8 + 1.6 * k / n; x = math.sin(a) * .27; dy = (1 - math.cos(a)) * .09
        V += [(x, .36 + dy, .22), (x * .62, .47 + dy * .6, 1.0), (x * .95, .31 + dy, .22), (x * .58, .42 + dy * .6, 1.0)]   # outer foot, outer top, inner foot, inner top
    F = []
    for k in range(n):
        o = 4 * k; q = o + 4
        F += [(o, q, q + 1, o + 1), (o + 2, o + 3, q + 3, q + 2), (o + 1, q + 1, q + 3, o + 3), (o, o + 2, q + 2, q)]
    F += [(0, 1, 3, 2), (4 * n, 4 * n + 2, 4 * n + 3, 4 * n + 1)]
    m.mesh(V, [f[::-1] for f in F], paint, smooth=fine)
    m.box(-.09, .09, .5, .72, .2, .42, paint, bevel=.04 if fine else 0)                                        # the front mudguard
    m.cyl((0, .62, .3), (0, .48, .98), .03, '#2a2c2e', 6)                                                       # the fork and the steering column
    m.box(-.13, .13, -.62, -.1, .6, .7, seat, bevel=.05 if fine else 0, seg=2 if fine else 1, smooth=fine)     # the seat, on the body
    m.cyl((0, .44, .96), (0, .5, 1.1), .06, paint, 8)                                                          # the headset
    m.box(-.32, .32, .46, .56, 1.06, 1.12, '#2a2c2e')                                                           # the bars
    m.ball((0, .56, 1.08), .08, paint, sq=(1.2, .9, 1)); m.cyl((0, .6, 1.08), (0, .64, 1.08), .055, LAMP, 10)   # the headlamp in its cowl
    if fine: m.box(-.06, .06, -.8, -.74, .5, .57, RED); [m.ball((s * .32, .51, 1.09), .025, BLACK) for s in (1, -1)]


def moto(m, lod, paint='#b32a24', tank_col=None):
    """a road motorcycle: the tank, the engine block, the forks, the seat"""
    fine = LOD[lod]['fine']; ws = max(8, LOD[lod]['ws'] - 2)
    for y in (-.72, .74): m.cyl((-.07, y, .31), (.07, y, .31), .31, TYRE, ws); (lod < 2) and m.cyl((-.075, y, .31), (.075, y, .31), .2, '#4a4e52', ws)
    m.box(-.15, .15, -.2, .32, .28, .62, '#3a3d40', bevel=.04 if fine else 0)                    # the engine
    m.ball((0, .2, .86), .24, tank_col or paint, sq=(.75, 1.25, .62), sub=2 if fine else 1)            # the tank
    m.box(-.13, .13, -.62, .0, .78, .88, BLACK, bevel=.04 if fine else 0, seg=2 if fine else 1, smooth=fine)
    m.box(-.1, .1, -.82, -.5, .72, .8, paint, bevel=.03 if fine else 0)
    for s in (1, -1): m.cyl((s * .09, .74, .31), (s * .09, .5, 1.02), .028, CHROME, 6)
    m.box(-.36, .36, .46, .52, 1.06, 1.1, '#2a2c2e'); m.cyl((0, .58, .98), (0, .66, .98), .09, CHROME, 10); m.cyl((0, .66, .98), (0, .68, .98), .07, LAMP, 10)
    if fine: m.cyl((.16, -.1, .34), (.2, -.85, .44), .045, CHROME, 8); m.box(-.06, .06, -.86, -.82, .78, .84, RED)


def mototaxi(m, lod, paint='#c02a2a', canopy='#c02a2a', seat='#2a2c2e'):
    """a three-wheeled motorcycle taxi (Peru's mototaxi, Asia's tuk-tuk): the motorbike front, a bench for two behind, a canopy over all"""
    fine = LOD[lod]['fine']; ws = max(8, LOD[lod]['ws'] - 4)
    m.cyl((-.06, 1.0, .26), (.06, 1.0, .26), .26, TYRE, ws)
    for s in (1, -1): m.cyl((s * .62, -.45, .27), (s * .5, -.45, .27), .27, TYRE, ws); (lod < 2) and m.cyl((s * .63, -.45, .27), (s * .61, -.45, .27), .16, RIM, ws)
    m.box(-.2, .2, .25, .95, .3, .55, '#3a3d40', bevel=.04 if fine else 0); m.ball((0, .62, .72), .2, paint, sq=(.7, 1.2, .6))
    m.box(-.68, .68, -.95, .2, .38, .62, paint, bevel=.06 if fine else 0, seg=2 if fine else 1, smooth=fine)      # the cabin's tub
    m.box(-.62, .62, -.85, -.35, .62, .86, seat, bevel=.05 if fine else 0)                                       # the bench
    m.box(-.62, .62, -.95, -.8, .86, 1.3, seat)
    for s in (1, -1):
        for y in (-.9, .35): m.cyl((s * .62, y, .62), (s * .62, y, 1.82), .025, '#2a2c2e', 6)
    m.box(-.7, .7, -1.02, .5, 1.8, 1.9, canopy, bevel=.05 if fine else 0, seg=2 if fine else 1, smooth=fine)       # the canopy
    if lod < 2:
        for s in (1, -1): m.box(*sorted((s * .7, s * .69)), -.95, .2, 1.45, 1.8, canopy)                          # its side curtains, rolled half
    m.cyl((0, .98, .26), (0, .8, 1.15), .03, CHROME, 6); m.box(-.32, .32, .78, .84, 1.12, 1.16, '#2a2c2e'); m.cyl((0, .9, 1.0), (0, .96, 1.0), .07, LAMP, 10)


def ape(m, lod, paint='#4f7f9a', bed='#9c9a90'):
    """a three-wheeled Ape van: the rounded cab with one front wheel, a little dropside bed"""
    fine = LOD[lod]['fine']; ws = max(8, LOD[lod]['ws'] - 4)
    m.cyl((-.06, .92, .22), (.06, .92, .22), .22, TYRE, ws)
    for s in (1, -1): m.cyl((s * .62, -.8, .22), (s * .5, -.8, .22), .22, TYRE, ws)
    m.box(-.62, .62, .25, 1.12, .3, 1.62, paint, bevel=.24 if lod < 2 else .1, seg=3 if fine else 1, smooth=True)       # the cab
    m.box(-.5, .5, 1.1, 1.135, .98, 1.5, GLASS, bevel=.03 if fine else 0)
    for s in (1, -1): m.box(*sorted((s * .615, s * .63)), .45, .95, .98, 1.42, GLASS)
    m.box(-.62, .62, -1.35, .22, .45, .55, '#3a3c3e')                                                             # the bed's floor
    for s in (1, -1): m.box(*sorted((s * .62, s * .56)), -1.35, .22, .55, .95, bed)
    m.box(-.62, .62, -1.35, -1.29, .55, .95, bed)
    if lod < 2: m.ball((0, 1.08, .52), .1, LAMP, sq=(1.2, .5, 1)); m.box(-.12, .12, 1.12, 1.14, .3, .42, PLATE)


def tractor(m, lod, paint='#2f6fae', trim='#e8e4da', cab=True):
    """a farm tractor: the big treaded rear wheels under their mudguards, the small front pair, a long bonnet, the cab (or a roll bar), the stack"""
    fine = LOD[lod]['fine']; ws = LOD[lod]['ws'] + (4 if fine else 0)
    for s in (1, -1):
        m.cyl((s * .58, -.85, .78), (s * .95, -.85, .78), .78, TYRE, ws); (lod < 2) and m.cyl((s * .955, -.85, .78), (s * .96, -.85, .78), .3, trim, ws)
        if fine:   # the tread: lugs round the rear tyres
            for k in range(14):
                a = k / 14 * math.tau; y, z = -.85 + math.cos(a) * .79, .78 + math.sin(a) * .79
                m.box(*sorted((s * .6, s * .93)), y - .05, y + .05, z - .05, z + .05, TYRE) if False else m.cyl((s * .6, y, z), (s * .93, y, z), .05, TYRE, 4, smooth=False)
        m.cyl((s * .48, 1.3, .42), (s * .7, 1.3, .42), .42, TYRE, max(8, ws - 4)); (lod < 2) and m.cyl((s * .705, 1.3, .42), (s * .71, 1.3, .42), .22, trim, max(8, ws - 4))
        m.box(*sorted((s * .55, s * 1.0)), -1.55, -.2, 1.62, 1.68, paint, bevel=.03 if fine else 0)                        # the rear mudguards
    m.box(-.42, .42, -1.1, .2, .55, 1.15, '#3a3d40', bevel=.05 if fine else 0)                                           # the transmission
    m.box(-.36, .36, .1, 1.85, .7, 1.42, paint, bevel=.12 if fine else .04, seg=3 if fine else 1, smooth=fine)           # the bonnet
    m.box(-.32, .32, 1.85, 1.9, .78, 1.34, '#2a2c2e'); (lod < 2) and [m.cyl((s * .2, 1.9, 1.2), (s * .2, 1.93, 1.2), .07, LAMP, 10) for s in (1, -1)]
    m.cyl((.22, .9, 1.4), (.22, .9, 2.35), .045, '#2a2c2e', 8)                                                             # the stack
    m.box(-.3, .3, -1.05, -.6, 1.15, 1.5, '#2a2c2e', bevel=.04 if fine else 0)                                            # the seat
    if cab:
        for x in (-.62, .62):
            for y in (-1.45, -.1): m.cyl((x, y, 1.62), (x, y, 2.7), .035, '#2a2c2e', 6)
        m.box(-.6, .6, -1.43, -.12, 1.7, 2.65, GLASS); m.box(-.68, .68, -1.55, 0, 2.65, 2.78, trim, bevel=.04 if fine else 0)
        m.box(-.18, .18, -.25, -.12, 1.5, 1.95, '#2a2c2e')
    else:
        for s in (1, -1): m.cyl((s * .55, -1.4, 1.62), (s * .55, -1.4, 2.5), .04, '#2a2c2e', 6)
        m.cyl((-.55, -1.4, 2.5), (.55, -1.4, 2.5), .04, '#2a2c2e', 6); m.cyl((0, -.2, 1.45), (0, -.4, 1.75), .03, '#2a2c2e', 6); m.box(-.18, .18, -.45, -.38, 1.72, 1.78, '#2a2c2e')


# --------------------------------------------------------------------------------------------- the game's own vehicles (js/world/toolbox/life/figures/vehicle-data.js)
PAINT = '#fe01fe'   # the instance's paint: a build marks it with this colour, the export writes part 0 (white, tinted in the shader)
PART_OF = {PAINT: 0, GLASS: 2, LAMP: 10, RED: 11}


def mesh_data(m):
    """A Parts as one indexed mesh in the game's axes (Blender x, y, z → three −x, z, y: Y up, the nose +Z): positions, normals, sRGB colours,
    and per corner (part, wheel, axle height, axle z) as vehicles.js's aVeh"""
    P, N, C, A, I, seen = [], [], [], [], [], {}
    for bm, col, smooth, axle in m.parts:
        bm = bm.copy(); bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update()
        hexc = col.lower() if isinstance(col, str) else '#%02x%02x%02x' % tuple(int(v * 255) for v in col)
        part = PART_OF.get(hexc, 1); c = (255, 255, 255) if part == 0 else tuple(int(v * 255 + .5) for v in rgb(hexc)); a = (part, 1 if axle else 0, *(axle or (0, 0)))
        for f in bm.faces:
            for v in f.verts:
                n = v.normal if smooth else f.normal; q = (round(-v.co.x, 3), round(v.co.z, 3), round(v.co.y, 3)); nn = (round(-n.x, 2), round(n.z, 2), round(n.y, 2))
                k = (q, nn, c, a)
                if k not in seen: seen[k] = len(P); P.append(q); N.append(nn); C.append(c); A.append(a)
                I.append(seen[k])
        bm.free()
    return P, N, C, A, I


def write_js(path, models):
    """models: kind → (lod0 Parts, lod1, lod2). Positions int16 (mm), normals int8, colours uint8, aVeh as int16 (part, wheel, axle y mm, axle z mm), index uint16."""
    import base64, json, struct
    b64 = lambda fmt, vals: base64.b64encode(struct.pack('<%d%s' % (len(vals), fmt), *vals)).decode()
    out, stats = {}, {}
    for kind, levels in models.items():
        out[kind] = []
        for l, m in enumerate(levels):
            P, N, C, A, I = mesh_data(m)
            assert len(P) < 65535, f'{kind} {l}: {len(P)} corners'
            out[kind].append({'p': b64('h', [int(round(v * 1000)) for q in P for v in q]), 'n': b64('b', [max(-127, min(127, int(round(v * 127)))) for q in N for v in q]), 'c': b64('B', [v for q in C for v in q]),
                              'a': b64('h', [int(v) if i < 2 else int(round(v * 1000)) for q in A for i, v in enumerate(q)]), 'i': b64('H', I), 'tris': len(I) // 3})
            stats[f'{kind}-{l}'] = len(I) // 3
    full = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), path)
    with open(full, 'w') as f: f.write('// GENERATED by tools/blender/vehicles/shared.py: do not edit. The shared vehicles (vehicle library, plan V1/V2), three levels each: see cars.js, vehicles.js.\nexport const VEHICLE_DATA = ' + json.dumps(out, separators=(',', ':')) + ';\n')
    print(f'  {path}: ' + ', '.join(f'{k} {v}' for k, v in stats.items()) + f' tris · {os.path.getsize(full) / 1e6:.2f} MB')

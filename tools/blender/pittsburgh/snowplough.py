#!/usr/bin/env python3
"""[pittsburgh, 23 Dec 2026] The city's snow plough, modelled in Blender: a conventional-cab dump truck, its blade down and angled, a bed of salt, a spreader at its tail. It stands at the kerb (tools/pghoakland/life.py).
(owner: "find the snowplow model. Make these stationary. Use blender to improve the models")
Two levels of one shape, in the street kit's format (js/world/toolbox/city/tokyo-street.js): colour, glow, gloss a corner; the light that reaches a corner, cast in Blender, goes in the colour's alpha.
  python3 tools/blender/pittsburgh/snowplough.py [preview.png]      (or: blender --background --python …)      → models/pittsburgh/snowplough.json
Axes: Blender's, Z up, metres, the nose at +Y, the wheels' foot at z 0; written out as three.js (x, z, −y), so its front is −z."""
import base64, json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); sys.path.insert(0, os.path.join(ROOT, 'tools/blender/vehicles'))
import vehlib as V
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree
OUT = os.path.join(ROOT, 'models/pittsburgh/snowplough.json')
PAINT, DEEP, STEEL, BLACK, GLASS, CHROME, SNOW, SALT, BLADE, TYRE, RIM = '#e2741a', '#b4560f', '#4a525a', '#1c1f22', '#1b2833', '#c3c9ce', '#eef3fb', '#c9c3b6', '#e3b02c', '#1e2022', '#a9b0b6'
LAMP, AMBER, RED = '#fff3d6', '#ffa31f', '#ff3a2a'


class Parts(V.Parts):
    """vehlib's parts, each with a glow and a gloss too."""
    def __init__(s, name): super().__init__(name); s.mat = []
    def add(s, bm, col, smooth=False): s.mat.append((0, 0)); return super().add(bm, col, smooth)
    def on(s, glow=0, gloss=0, n=1):      # said of the last n parts
        for i in range(1, n + 1): s.mat[-i] = (glow, gloss)
        return s
    def loft(s, rings, col, cap=True):      # rings of as many points each, round the same way
        n = len(rings[0]); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
        if cap: f += [tuple(range(n)), tuple(range((len(rings) - 1) * n, len(rings) * n))]
        return s.mesh([p for r in rings for p in r], f, col, True)


def hood_ring(y, w, z0, z1, r, n):      # an outline across the truck with rounded shoulders
    p = [(-w, z0)]
    for sd, a0 in ((-1, math.pi), (1, math.pi / 2)):
        for k in range(n + 1): a = a0 - k / n * math.pi / 2; p.append((sd * (w - r) + math.cos(a) * r, z1 - r + math.sin(a) * r))
    return [(x, y, z) for x, z in p + [(w, z0)]]


def wheel(m, x, y, r, w, lod):
    s = 1 if x > 0 else -1; n = (18, 8)[lod]; e = (.045, 0)[lod]
    prof = [(x - s * w, r * .6), (x - s * w, r - e), (x - s * (w - e), r), (x - s * e, r), (x, r - e), (x, r * .62)] if not lod else [(x - s * w, r * .6), (x - s * w, r), (x, r), (x, r * .6)]
    m.loft([[(px, y + math.cos(a) * q, r + math.sin(a) * q) for a in (k / n * math.tau for k in range(n))] for px, q in prof], TYRE)
    m.loft([[(px, y + math.cos(a) * q, r + math.sin(a) * q) for a in (k / n * math.tau for k in range(n))] for px, q in ((x + s * .004, r * .63), (x + s * .012, r * .56), (x - s * .07, r * .48), (x - s * .06, r * .24), (x + s * .03, r * .2), (x + s * .035, r * .02))[::1 if not lod else 2]], RIM); m.on(0, .5)


def fender(m, x0, x1, y, zc, r, col, lod, a0=.02, a1=.98):      # a mudguard: a curved plate over a wheel, a lip along its outer edge
    n = (11, 5)[lod]; T = .045; A = [math.pi * (a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    m.loft([[(x0, y + math.cos(a) * r, zc + math.sin(a) * r), (x1, y + math.cos(a) * r, zc + math.sin(a) * r), (x1, y + math.cos(a) * (r + T), zc + math.sin(a) * (r + T)), (x0, y + math.cos(a) * (r + T), zc + math.sin(a) * (r + T))] for a in A], col); m.on(0, .6)


def drift(m, x0, x1, y0, y1, z, h, seed, lod, tilt=0):      # snow lying on a flat place: a soft pillow, thin at its edges, no two alike. tilt: how much higher at y1
    nx, ny = max(3, round((x1 - x0) / (.2, .6)[lod])), max(3, round((y1 - y0) / (.2, .6)[lod])); P, F = [], []; at = lambda i, j: i * (ny + 1) + j
    for i in range(nx + 1):
        for j in range(ny + 1):
            u, v = i / nx, j / ny; e = min(u, 1 - u) * (x1 - x0), min(v, 1 - v) * (y1 - y0); k = min(1, min(e) / .16); x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
            q = .035 * noise.noise(Vector((x * 1.7, y * 1.7, seed)))
            P.append((x, y, z + tilt * v - .012 + (h + q) * math.sqrt(k)))
    F = [(at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)) for i in range(nx) for j in range(ny)]; bm = bmesh.new(); W = [bm.verts.new(p) for p in P]; [bm.faces.new([W[i] for i in f]) for f in F]; m.add(bm, SNOW, True)


def blade(m, lod):
    """The mouldboard: a curl of steel 3.3 m wide, higher where it throws, on a cutting edge; ribs and two rams behind, a rubber flap along the top, a marker at each end. Turned to throw to the kerb."""
    k0 = len(m.parts); W = 1.65; nx, nz = (12, 7) if not lod else (3, 4)
    curl = lambda t: (.30 * (2 * t - 1) ** 2 + .10 * t, .11 + .95 * t)      # (how far forward, how high): its hollow faces ahead
    top = lambda x: 1 + .16 * (x + W) / (2 * W)
    for back, col in ((0, BLADE), (.035, STEEL)):
        P = [(-W + 2 * W * i / nx, curl(j / nz)[0] - back, curl(j / nz)[1] * top(-W + 2 * W * i / nx)) for i in range(nx + 1) for j in range(nz + 1)]; at = lambda i, j: i * (nz + 1) + j; bm = bmesh.new(); Q = [bm.verts.new(p) for p in P]
        for i in range(nx):
            for j in range(nz): f = [Q[at(i, j)], Q[at(i + 1, j)], Q[at(i + 1, j + 1)], Q[at(i, j + 1)]]; bm.faces.new(f[::-1] if not back else f)
        m.add(bm, col, True); m.on(0, .35)
        if not back: face = bm
    face.normal_update()
    if sum(f.normal.y for f in face.faces) < 0: bmesh.ops.reverse_faces(face, faces=face.faces[:])
    bk = m.parts[-1][0]; bk.normal_update()
    if sum(f.normal.y for f in bk.faces) > 0: bmesh.ops.reverse_faces(bk, faces=bk.faces[:])
    for x in (-W, W): k = top(x); n = 6 if not lod else 3; m.loft([[(x - .02, curl(t)[0] - .06, curl(t)[1] * k), (x + .02, curl(t)[0] - .06, curl(t)[1] * k), (x + .02, curl(t)[0] + .03, curl(t)[1] * k), (x - .02, curl(t)[0] + .03, curl(t)[1] * k)] for t in (j / n for j in range(n + 1))], DEEP)
    y, z = curl(0); m.box(-W, W, y - .03, y + .025, .012, z + .07, '#7d858c', bevel=.008 if not lod else 0); m.on(0, .5)
    y, z = curl(1); m.mesh([(-W, y - .02, z * top(-W)), (W, y - .02, z * top(W)), (W, y + .22, z * top(W) + .1), (-W, y + .22, z * top(-W) + .1), (-W, y - .02, z * top(-W) + .02), (W, y - .02, z * top(W) + .02), (W, y + .22, z * top(W) + .12), (-W, y + .22, z * top(-W) + .12)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], BLACK)
    if not lod:
        for x in (-1.35, -.8, -.27, .27, .8, 1.35):      # ribs
            k = top(x); m.loft([[(x - .022, curl(t)[0] - .035, curl(t)[1] * k), (x + .022, curl(t)[0] - .035, curl(t)[1] * k), (x + .022, curl(t)[0] - .15, curl(t)[1] * k), (x - .022, curl(t)[0] - .15, curl(t)[1] * k)] for t in (0, .25, .5, .75, 1)], STEEL)
        for z in (.34, .82): m.box(-W + .1, W - .1, curl((z - .11) / .95)[0] - .17, curl((z - .11) / .95)[0] - .09, z, z + .09, STEEL, bevel=.012)
        for i in range(9): x = -W + .2 + i * (2 * W - .4) / 8; m.cyl((x, curl(0)[0] + .02, .1), (x, curl(0)[0] + .04, .1), .022, BLACK, 6)
    for x in (-W + .05, W - .05): z = curl(1)[1] * top(x); m.cyl((x, .35, z), (x, .35, z + .62), .016, '#ff6a1a', 5 if not lod else 3); m.box(x - .06, x + .06, .34, .36, z + .5, z + .64, '#ff6a1a'); m.on(.25)
    R = Matrix.Translation((0, 4.05, 0)) @ Matrix.Rotation(-math.radians(24), 4, 'Z')      # (it throws to its own right: the kerb)
    for bm, *_ in m.parts[k0:]: bm.transform(R)


def bank(m, lod):      # the snow it was pushing when it stopped: a roll of lumps lying in the blade's hollow, longer towards the kerb
    nx, na = (22, 8) if not lod else (7, 4); C, S = math.cos(-math.radians(24)), math.sin(-math.radians(24)); P = []
    for i in range(nx + 1):
        u = i / nx; x = -1.35 + 3.45 * u; k = math.sin(math.pi * min(1, u * .98 + .01)) ** .5 * (.85 + .4 * u)
        for j in range(na + 1):
            a = math.pi * j / na; r = 1 + .3 * noise.noise(Vector((x * 2.2, a * 1.6, 3.1))) + .1 * noise.noise(Vector((x * 6, a * 4, 9.4))); yy = .56 - math.cos(a) * .5 * k * r; zz = math.sin(a) * .46 * k * r - .02
            P.append((x * C - yy * S, 4.05 + x * S + yy * C, zz))
    bm = bmesh.new(); Q = [bm.verts.new(p) for p in P]; at = lambda i, j: i * (na + 1) + j
    for i in range(nx):
        for j in range(na): bm.faces.new([Q[at(i, j)], Q[at(i + 1, j)], Q[at(i + 1, j + 1)], Q[at(i, j + 1)]])
    bm.normal_update()
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    m.add(bm, SNOW, True)
    if not lod:
        R = random.Random(5)
        for i in range(6): u = R.uniform(-1, 2.1); d = R.uniform(1.0, 1.3); r = R.uniform(.05, .1); m.ball((u * C + d * -S, 4.05 + u * S + d * C, r * .4), r, SNOW, (1.3, 1, .7), 2)


def truck(m, lod):
    f = lod == 0; B = lambda k: k if f else 0
    # ---- the frame, tanks, axles
    for x in (-.42, .42): m.box(x - .05, x + .05, -3.9, 3.35, .78, 1.02, BLACK)
    wheel(m, 1.2, 2.3, .52, .3, lod); wheel(m, -1.2, 2.3, .52, .3, lod)
    for y in (-1.75, -2.95):
        for s in (1, -1): wheel(m, s * 1.22, y, .52, .3 if f else .62, lod); f and wheel(m, s * .88, y, .52, .28, 1)
        m.cyl((-.9, y, .52), (.9, y, .52), .1, BLACK, 8 if f else 4)
    m.cyl((-1, 2.3, .52), (1, 2.3, .52), .07, BLACK, 8 if f else 4)
    for s in (1, -1):
        m.cyl((s * .92, -.05, .8), (s * .92, 1.1, .8), .27, CHROME, 16 if f else 6); m.on(0, .8)      # a tank under each door
        if f:
            for y in (.15, .85): m.cyl((s * .92, y - .03, .8), (s * .92, y + .03, .8), .28, STEEL, 16)
            for z in (.62, .88): m.box(min(s * .98, s * 1.24), max(s * .98, s * 1.24), .62, 1.12, z, z + .035, STEEL, bevel=.01)
    # ---- the bonnet: it falls and narrows to the grille
    n = 4 if f else 2; m.loft([hood_ring(y, w, 1.02, z, r, n) for y, w, z, r in ((1.62, .96, 2.02, .2), (2.2, .92, 1.98, .2), (2.85, .84, 1.88, .2), (3.22, .79, 1.78, .2), (3.36, .74, 1.68, .18))], PAINT); m.on(0, .75)
    m.box(-.6, .6, 3.34, 3.395, 1.12, 1.6, BLACK, bevel=B(.03)); m.box(-.66, .66, 3.33, 3.375, 1.06, 1.65, CHROME, bevel=B(.03)); m.on(0, .8)
    if f:
        for i in range(6): m.box(-.56, .56, 3.39, 3.41, 1.16 + i * .072, 1.185 + i * .072, CHROME); m.on(0, .8)
        for s in (1, -1): [m.box(min(s * .895, s * .93), max(s * .895, s * .93), 1.85 + i * .14, 1.92 + i * .14, 1.45, 1.72, BLACK) for i in range(3)]      # vents
        pass
    for s in (1, -1):
        x0, x1 = sorted((s * .78, s * 1.24)); fender(m, x0, x1, 2.3, .62, .62, PAINT, lod); m.box(x0, x1, 2.88, 3.2, .92, 1.2, PAINT, bevel=B(.05)); m.on(0, .7)
        m.box(*sorted((s * .84, s * 1.16)), 3.17, 3.24, .98, 1.16, LAMP, bevel=B(.03)); m.on(1); f and (m.box(*sorted((s * 1.17, s * 1.23)), 3.12, 3.225, 1.0, 1.14, AMBER), m.on(.8))
        # the plough's own lamps, on stalks over the bonnet where the blade can't hide them
        m.cyl((s * .86, 3.1, 1.2), (s * .92, 3.12, 2.12), .025, BLACK, 6 if f else 3); m.box(*sorted((s * .78, s * 1.06)), 3.04, 3.2, 2.1, 2.3, BLACK, bevel=B(.03)); m.box(*sorted((s * .81, s * 1.03)), 3.195, 3.215, 2.13, 2.27, LAMP); m.on(1)
    m.box(-1.2, 1.2, 3.38, 3.56, .62, .9, STEEL, bevel=B(.03)); m.on(0, .3)
    # ---- the cab: upright sides, a raked screen, rounded roof
    def ring(z, w, y0, y1, r, k=4 if f else 1):
        P = []
        for cx, cy, a0 in ((w - r, y1 - r, 0), (-(w - r), y1 - r, math.pi / 2), (-(w - r), y0 + r, math.pi), (w - r, y0 + r, 1.5 * math.pi)):
            for i in range(k + 1): a = a0 + i / k * math.pi / 2; P.append((cx + math.cos(a) * r, cy + math.sin(a) * r, z))
        return P
    m.loft([ring(z, w, y0, y1, r) for z, w, y0, y1, r in ((.98, 1.04, .2, 1.72, .08), (1.1, 1.08, .18, 1.74, .1), (1.98, 1.08, .18, 1.72, .1), (2.78, .97, .22, 1.40, .12), (2.9, .92, .27, 1.33, .13), (2.955, .78, .4, 1.18, .13))], PAINT); m.on(0, .75)
    # glass: laid a finger's breadth proud of the cab, its corners cut, a black seal round it
    def pane(P, col, k, cut, **o):
        c = sum((Vector(p) for p in P), Vector()) / len(P); q = []; P = [Vector(p) for p in P]; nrm = (P[1] - P[0]).cross(P[2] - P[1]).normalized()
        for i, p in enumerate(P):
            if not cut: q.append(p); continue
            a, b = P[i - 1], P[(i + 1) % len(P)]; q += [p + (a - p).normalized() * cut, p + (b - p).normalized() * cut]
        bm = bmesh.new(); bm.faces.new([bm.verts.new(c + (v - c) * k + nrm * o.get('out', 0)) for v in q]); m.add(bm, col, False)
    face = lambda z: 1.72 - (z - 1.98) / .8 * .32; side = lambda z: 1.08 - (z - 1.98) / .8 * .11; z0, z1 = 2.06, 2.70
    scr = [(-.93, face(z0), z0), (.93, face(z0), z0), (.84, face(z1), z1), (-.84, face(z1), z1)][::-1]; pane(scr, BLACK, 1.0, B(.07), out=.008); pane(scr, GLASS, .94, B(.07), out=.014); m.on(.0, 1)
    for s in (1, -1):
        w = [(s * side(z0), .42, z0), (s * side(z0), 1.52, z0), (s * side(z1), 1.24, z1), (s * side(z1), .42, z1)]; w = w if s > 0 else w[::-1]; pane(w, BLACK, 1.0, B(.05), out=.008); pane(w, GLASS, .9, B(.05), out=.014); m.on(0, 1)
        if f:
            x = s * 1.082
            for a, b in (((x, .36, 1.14), (x, .36, 2.0)), ((x, 1.6, 1.14), (x, 1.6, 2.0)), ((x, .36, 1.14), (x, 1.6, 1.14))): m.cyl(a, b, .008, DEEP, 4)      # the door's lines
            m.box(*sorted((s * 1.08, s * 1.11)), .45, .62, 1.82, 1.86, BLACK, bevel=.008); m.box(*sorted((s * 1.078, s * 1.09)), .5, 1.46, 1.32, 1.56, '#f3f1ea')      # its handle; a white panel where the city's name would be
            for z in (1.72, 2.5): m.cyl((s * 1.02, 1.52, z), (s * 1.36, 1.62, z), .014, BLACK, 5)
        m.box(*sorted((s * 1.27, s * 1.47)), 1.57, 1.66, 1.72, 2.5, BLACK, bevel=B(.03)); f and (m.box(*sorted((s * 1.29, s * 1.45)), 1.565, 1.572, 1.78, 2.44, '#8fa0ae'), m.on(0, 1))
        m.cyl((s * 1.02, .02, 1.0), (s * 1.02, .02, 3.12), .075, CHROME, 12 if f else 5); m.on(0, .9); f and m.cyl((s * 1.02, .02, 1.5), (s * 1.02, .02, 2.4), .11, STEEL, 12)      # stacks
    if f:
        for s in (.42, -.42): m.cyl((s, face(2.1) + .03, 2.1), (s - .3, face(2.5) + .03, 2.5), .012, BLACK, 4)      # wipers
        m.box(-.9, .9, 1.38, 1.52, 2.74, 2.79, BLACK, bevel=.015)      # visor
        for i in range(5): m.box(-.62 + i * .28, -.5 + i * .28, 1.24, 1.32, 2.9, 2.96, AMBER, bevel=.015); m.on(.9)
    m.box(-.55, .55, .62, .82, 2.95, 3.0, BLACK); [(m.box(*sorted((s * .16, s * .55)), .62, .82, 3.0, 3.14, AMBER, bevel=B(.04)), m.on(1)) for s in (1, -1)]
    # ---- the bed: sides leaning out, ribs, a rail; a shield over the cab's back; heaped with salt
    Y0, Y1 = -3.95, -.12; b = lambda y, w0, w1: [(-w0, y, 1.18), (w0, y, 1.18), (w1, y, 2.22), (-w1, y, 2.22)]; m.loft([b(Y0, 1.02, 1.2), b(Y1, 1.02, 1.2)], PAINT); m.on(0, .5)
    for s in (1, -1):
        m.box(*sorted((s * 1.13, s * 1.27)), Y0 - .02, Y1 + .02, 2.2, 2.32, PAINT, bevel=B(.02)); m.on(0, .5)
        if f:
            for i in range(7): y = Y0 + .12 + i * (Y1 - Y0 - .24) / 6; m.loft([[(s * 1.0, y + e, 1.2), (s * 1.09, y + e, 1.2), (s * 1.26, y + e, 2.21), (s * 1.16, y + e, 2.21)] for e in (-.05, .05)], DEEP); m.on(0, .4)
            m.box(*sorted((s * .98, s * 1.1)), Y0, Y1, 1.12, 1.24, DEEP, bevel=.015)
            for y in (-3.6, -.5): m.box(*sorted((s * 1.268, s * 1.28)), y - .07, y + .07, 2.235, 2.29, AMBER); m.on(.7)
        m.box(*sorted((s * .75, s * 1.22)), -3.75, -3.72, .2, .85, BLACK)      # mud flaps
    m.box(-1.24, 1.24, Y1 - .04, Y1 + .06, 1.18, 2.62, PAINT, bevel=B(.02)); m.on(0, .5); m.box(-1.0, 1.0, Y1, Y1 + .5, 2.6, 2.66, PAINT, bevel=B(.02)); m.on(0, .5)
    # the tail: a gate, the spreader's chute and its spinning plate, lamps, a barred board
    m.box(-1.2, 1.2, Y0 - .08, Y0, 1.2, 2.3, DEEP, bevel=B(.02)); m.on(0, .4); m.loft([[(-.5, Y0 - .1, 1.25), (.5, Y0 - .1, 1.25), (.5, Y0 - .5, 1.25), (-.5, Y0 - .5, 1.25)], [(-.22, Y0 - .18, .72), (.22, Y0 - .18, .72), (.22, Y0 - .5, .72), (-.22, Y0 - .5, .72)]], STEEL); m.cyl((0, Y0 - .36, .5), (0, Y0 - .36, .54), .3, STEEL, 14 if f else 6)
    for s in (1, -1): m.box(*sorted((s * .85, s * 1.15)), Y0 - .12, Y0 - .06, 1.0, 1.14, RED, bevel=B(.02)); m.on(.9); m.box(*sorted((s * 1.02, s * 1.18)), Y0 - .12, Y0 - .06, 2.1, 2.24, AMBER, bevel=B(.02)); m.on(1)
    if f:
        for i in range(8): x = -1.0 + i * .26; m.mesh([(x, Y0 - .092, 1.5), (x + .13, Y0 - .092, 1.5), (x + .28, Y0 - .092, 1.78), (x + .15, Y0 - .092, 1.78)], [(3, 2, 1, 0)], '#f4c02e' if i % 2 else '#b3202a'); m.on(.12)
    nx, ny = (10, 16) if f else (4, 5); P = []
    for i in range(nx + 1):
        for j in range(ny + 1): u, v = i / nx * 2 - 1, j / ny * 2 - 1; h = (1 - abs(u) ** 1.7) * (1 - abs(v) ** 2.6); P.append((u * 1.14, (Y0 + Y1) / 2 + v * (Y1 - Y0 - .1) / 2, 2.16 + .62 * h + .07 * noise.noise(Vector((u * 3, v * 5, 1.3))) * (h > .02)))
    bm = bmesh.new(); Q = [bm.verts.new(p) for p in P]; [bm.faces.new([Q[i * (ny + 1) + j], Q[(i + 1) * (ny + 1) + j], Q[(i + 1) * (ny + 1) + j + 1], Q[i * (ny + 1) + j + 1]]) for i in range(nx) for j in range(ny)]; m.add(bm, SALT, True)
    # ---- what holds the blade: an A of steel out from the bumper, a lifting arm, two rams
    for s in (1, -1): m.cyl((s * .42, 3.3, .72), (s * .16, 4.0, .42), .06, STEEL, 8 if f else 4); m.cyl((s * .62, 3.5, .74), (s * .85, 3.95 - s * .38, .62), .045, CHROME, 8 if f else 4); m.on(0, .8); m.box(*sorted((s * .5, s * .6)), 3.45, 3.62, .7, 1.12, STEEL)
    m.box(-.6, .6, 3.46, 3.6, 1.04, 1.16, STEEL, bevel=B(.02)); m.cyl((0, 3.56, 1.1), (0, 3.95, .8), .04, CHROME, 8 if f else 4)
    # ---- the snow that has settled on it
    drift(m, -.74, .74, .42, .60, 2.95, .07, 1, lod); drift(m, -.72, .72, .85, 1.16, 2.945, .07, 2, lod); drift(m, -.66, .66, 1.76, 2.95, 1.985, .1, 3, lod, tilt=-.115); drift(m, -.98, .98, Y1 + .02, Y1 + .5, 2.66, .1, 4, lod)
    for s in (1, -1): drift(m, *sorted((s * 1.14, s * 1.26)), Y0, Y1, 2.32, .05, 5 + s, lod); drift(m, *sorted((s * .8, s * 1.22)), 2.02, 2.56, 1.275, .05, 8 + s, lod) if f else None


def corners(parts, mats, lod):
    """Every corner of every face: place, normal (smooth over an angle of 40°, a big face counting for more), colour, glow, gloss."""
    VX, NX, CX, KX, IX = [], [], [], [], []
    for (bm, col, smooth, _), (glow, gloss) in zip(parts, mats):
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update(); base = [255 * v for v in (V.rgb(col))]; cs = math.cos(math.radians(40)); seen = {}
        for f in bm.faces:
            if f.calc_area() < 1e-7: continue
            ids = []
            for l in f.loops:
                n = sum((g.normal * g.calc_area() for g in l.vert.link_faces if g.normal.dot(f.normal) > cs), Vector()); n = n.normalized() if n.length > 1e-9 else f.normal
                p = l.vert.co; key = (round(p.x, 4), round(p.y, 4), round(p.z, 4), round(n.x, 2), round(n.y, 2), round(n.z, 2))
                if key not in seen:
                    seen[key] = len(VX); c = base
                    if not glow and p.z < 1.1 and col not in (SNOW, TYRE): t = .42 * (1 - max(0, p.z) / 1.1); c = [a + (b - a) * t for a, b in zip(base, (150, 148, 145))]      # (road salt dried on its lower parts)
                    VX.append(tuple(p)); NX.append(tuple(n)); CX.append(c); KX.append((round(255 * glow), 0, round(255 * gloss), 0))
                ids.append(seen[key])
            IX += [ids[0], ids[1], ids[2]] + ([ids[0], ids[2], ids[3]] if len(ids) == 4 else [])
    return [np.array(q) for q in (VX, NX, CX, KX, IX)]


def light(VX, NX, IX, rays=96):
    """How much of the sky each corner sees, over the snow it stands on: rays against the truck itself."""
    T = BVHTree.FromPolygons([tuple(v) for v in VX], [tuple(int(i) for i in t) for t in IX.reshape(-1, 3)]); g = math.pi * (3 - math.sqrt(5)); D = [Vector((math.sqrt(1 - z * z) * math.cos(i * g), math.sqrt(1 - z * z) * math.sin(i * g), z)) for i in range(rays) for z in [1 - 2 * (i + .5) / rays]]; out = np.zeros(len(VX))
    for k, (v, n) in enumerate(zip(VX, NX)):
        n = Vector(n); o = Vector(v) + n * .02; s = w = 0
        for d in D:
            c = n.dot(d)
            if c <= .05: continue
            hit = T.ray_cast(o, d, 2.2)[3]; w += c; s += c * ((1 if d.z > 0 else .55 + .45 * min(1, o.z / 1.2)) if hit is None else .25 * hit / 2.2)
        out[k] = s / max(w, 1e-6)
    return np.clip(.3 + .75 * out, 0, 1)


b64 = lambda a: base64.b64encode(a.tobytes()).decode()
def pack(VX, NX, CX, KX, IX, A):
    P, N = np.stack([VX[:, 0], VX[:, 2], -VX[:, 1]], 1), np.stack([NX[:, 0], NX[:, 2], -NX[:, 1]], 1); q = min(400, int(32000 / np.abs(P).max())); n = len(P); assert n < 65536
    pad = lambda a, v: np.concatenate([a, np.full((n, 1), v)], 1); A = np.where(KX[:, 0] > 60, 1, A)      # (a lamp is as bright in a corner)
    return {'s': q, 'n': n, 'p': b64(pad(np.round(P * q), 0).astype(np.int16)), 'm': b64(pad(np.round(N * 127), 0).astype(np.int8)), 'c': b64(np.concatenate([np.clip(CX, 0, 255), 255 * A[:, None]], 1).round().astype(np.uint8)), 'k': b64(KX.astype(np.uint8)), 'u': '', 'i': b64(IX.astype(np.uint16))}


def preview(L, path):
    """Two views in Cycles: from ahead as a rider meets it, and its tail."""
    VX, NX, CX, KX, IX, A = L; sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; me = bpy.data.meshes.new('p'); me.from_pydata([tuple(v) for v in VX], [], [tuple(int(i) for i in t) for t in IX.reshape(-1, 3)]); me.normals_split_custom_set_from_vertices([tuple(n) for n in NX])
    at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); [setattr(at.data[i], 'color', (*[(v / 255) ** 2.2 * A[i] for v in CX[i]], KX[i][0] / 255)) for i in range(len(VX))]; gl = me.attributes.new('g', 'FLOAT', 'POINT'); [setattr(gl.data[i], 'value', KX[i][2] / 255) for i in range(len(VX))]
    mt = bpy.data.materials.new('m'); mt.use_nodes = True; T = mt.node_tree; b = T.nodes['Principled BSDF']; a = T.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'c'; h = T.nodes.new('ShaderNodeAttribute'); h.attribute_name = 'g'; r = T.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value = .9; r.inputs[4].default_value = .25
    T.links.new(a.outputs['Color'], b.inputs['Base Color']); T.links.new(a.outputs['Color'], b.inputs['Emission Color']); T.links.new(a.outputs['Alpha'], b.inputs['Emission Strength']); T.links.new(h.outputs['Fac'], r.inputs[0]); T.links.new(r.outputs[0], b.inputs['Roughness']); me.materials.append(mt); sc.collection.objects.link(bpy.data.objects.new('p', me))
    bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.data.materials.new('g'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.25, .26, .28, 1); bpy.context.object.data.materials.append(g)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 2.4; s.data.angle = .1; s.rotation_euler = (.8, .1, 2.6); sc.collection.objects.link(s); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 38
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 960, 640; sc.view_settings.view_transform = 'Standard'
    for k, (e, t) in enumerate((((6.2, 10.2, 2.3), (0, .6, 1.3)), ((-7, -8.5, 3.2), (0, -.6, 1.2)))): cam.location = e; cam.rotation_euler = (Vector(t) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = path.replace('.png', f'-{k}.png'); bpy.ops.render.render(write_still=True)


def main():
    out = []
    for lod in (0, 1):
        m = Parts(f'snowplough-{lod}'); truck(m, lod); blade(m, lod); bank(m, lod); q = corners(m.parts, m.mat, lod); q.append(light(q[0], q[1], q[4])); out.append(q); print('level', lod, len(q[4]) // 3, 'triangles', len(q[0]), 'corners')
    json.dump({'format': 'street-kit-1', 'note': 'tools/blender/pittsburgh/snowplough.py', 'assets': {'snowplough': [pack(*q) for q in out]}, 'reach': {'snowplough': 300}}, open(OUT, 'w'), separators=(',', ':')); print(OUT, os.path.getsize(OUT) // 1024, 'KB')
    P = [a for a in sys.argv[1:] if a.endswith('.png')]
    if P: preview(out['--far' in sys.argv], P[0])


if __name__ == '__main__': main()

"""O'Shaughnessy Dam (Hetch Hetchy) for the route scene, built with Blender (bpy), exported as a vertex-colour kit.

    python3 tools/build_dam_assets.py            (bpy from pip: pip install bpy)
    blender --background --python tools/build_dam_assets.py

(user, 30 Nov 2026: "Hetch hetchy dam is unfinished, needs blender model to increase texture")

Model space: metres, Y up, X along the crest (−L/2 … L/2, south to north), +Z downstream. The crest walkway's top is
Y = 0 (the scene's crestM); the road the app draws runs down its middle. What's modelled:
  - the body: a vertical upstream face, a battered downstream face (0.72 : 1) under a cornice on arched corbels — the
    dam's 1920s classical trim — both faces split into pour blocks (16 m wide, 1.5 m lifts) whose colours vary block to
    block, with dark water stains running down from the crest's drains, a damp band low down, and the wet line at the
    reservoir's level on the upstream face;
  - the crest: a concrete balustrade each side (posts, balusters, rails, a plinth), end piers at both abutments, and
    lamp standards with lanterns;
  - below the ground and the water the body simply continues (the terrain hides it).
The app places it on the scene's crest line (js/world/toolbox/structures/dam.js, "dams": { "model": … }) and stretches
it along X to the line's length.
"""
import base64
import json
import math
import os
import random
import struct

import bpy  # noqa: E402  (bpy first: it puts bmesh on the path)
import bmesh  # noqa: E402
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
random.seed(1923)          # (the dam was finished in 1923)
L = 108.2                  # crest length (m): the straight the road takes over the crest, pier to pier (the scene's dam line)
W = 11.0                   # crest width: the walkway the road runs over, parapet to parapet
DEPTH = 125.0              # how far the body is built down (the gorge floor is ~100 m under the crest)
WATER = -8.8               # the reservoir's level under the crest (1153 m vs 1161.8 m)
BATTER = .72               # downstream face: metres out per metre down
BLOCK = 16.0               # pour blocks along the crest
LIFT = 1.5                 # pour lifts
CONCRETE = (205, 199, 186)
TRIM = (222, 217, 204)
LAMP = (60, 70, 64)
GLASS = (243, 231, 192)

objects = []   # (bmesh-made mesh, per-face colours)


def rgb(c, k=1.0):
    return tuple(max(0, min(255, round(v * k))) for v in c)


def add(bm, colours):
    mesh = bpy.data.meshes.new('dam-part')
    bm.to_mesh(mesh)
    bm.free()
    objects.append((mesh, colours))


def box(center, size, colour):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(tuple(center[i] + v.co[i] * size[i] for i in range(3)))
    add(bm, [colour] * len(bm.faces))


def cylinder(base, radius, height, colour, segments=8, radius_top=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius if radius_top is None else radius_top, depth=height)
    for v in bm.verts:
        v.co = Vector((base[0] + v.co[0], base[1] + v.co[2] + height / 2, base[2] + v.co[1]))
    add(bm, [colour] * len(bm.faces))


def noise(x, y, seed):
    """Smooth-ish value noise for the block colours (deterministic)."""
    def h(i, j):
        r = random.Random(i * 73856093 ^ j * 19349663 ^ seed)
        return r.random()
    i, j = math.floor(x), math.floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = h(i, j), h(i + 1, j), h(i, j + 1), h(i + 1, j + 1)
    return (a + (b - a) * fx) + ((c + (d - c) * fx) - (a + (b - a) * fx)) * fy


STAINS = [(-L / 2 + 5 + k * 8 + random.uniform(-2, 2), random.uniform(.5, 1.0)) for k in range(int(L / 8))]


def face_colour(x, y, upstream):
    """The concrete's colour at a cell: its pour block's tint, the lift lines, stains down from the drains, damp low."""
    blk = math.floor((x + L / 2) / BLOCK)
    tint = .9 + random.Random(blk * 31 + (7 if upstream else 0)).random() * .14
    lift = math.floor(-y / LIFT)
    tint *= .985 + random.Random(blk * 977 + lift).random() * .03
    tint *= .86 + .28 * noise(x * .08, y * .05, 5 if upstream else 6)
    if not upstream:
        for sx, strength in STAINS:
            d = abs(x - sx)
            if d < 1.8 and y < -2.5:
                fade = math.exp((y + 2.5) / 28.0)
                tint *= 1 - .34 * strength * (1 - d / 1.8) * fade
        tint *= 1 - .12 * max(0.0, min(1.0, (-y - 55) / 40))          # damp low down
        g = max(0.0, min(1.0, (-y - 80) / 30))                        # moss-green at the toe
        base = tuple(CONCRETE[i] * (1 - g * .25) + (95, 110, 80)[i] * g * .25 for i in range(3))
        return rgb(base, tint)
    # upstream: the wet line and the dark water-washed band below it, bleached above
    if y < WATER + 1.2:
        tint *= .72 if y < WATER else .82
    return rgb(CONCRETE, tint)


def grid_face(corner, du, dv, nu, nv, colour_at, flip=False):
    """A quad grid from corner along du (nu cells) and dv (nv cells); colour_at(u_index, v_index) per cell."""
    bm = bmesh.new()
    verts = [[bm.verts.new(Vector(tuple(corner[k] + du[k] * i + dv[k] * j for k in range(3)))) for j in range(nv + 1)] for i in range(nu + 1)]
    cols = []
    for i in range(nu):
        for j in range(nv):
            q = (verts[i][j], verts[i + 1][j], verts[i + 1][j + 1], verts[i][j + 1])
            bm.faces.new(q[::-1] if flip else q)
            cols.append(colour_at(i, j))
    add(bm, cols)


# ---- the body -------------------------------------------------------------------------------------------------
NU = int(L / 4)
CU = L / NU
# upstream face: vertical at z = −W/2, from the crest walkway down, 1.5 m cells (the lifts) near the top, coarser below
rows = [(0.0, -1.5 * k) for k in range(1, 9)] + [(0, -12.0 - 6 * k) for k in range(0, 20) if -12.0 - 6 * k > -DEPTH] + [(0, -DEPTH)]
ys = [0.0] + [r[1] for r in rows]
bm = bmesh.new()
cols = []
vs = [[bm.verts.new(Vector((-L / 2 + i * CU, y, -W / 2))) for y in ys] for i in range(NU + 1)]
for i in range(NU):
    for j in range(len(ys) - 1):
        bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))   # (facing upstream, −Z)
        cols.append(face_colour(-L / 2 + (i + .5) * CU, (ys[j] + ys[j + 1]) / 2, True))
add(bm, cols)

# the cornice on the downstream side: a band proud of the face, on corbels joined by small arches
CORN_TOP, CORN_BOT, CORN_OUT = 0.0, -1.4, .75
box((0, (CORN_TOP + CORN_BOT) / 2, W / 2 + CORN_OUT / 2), (L, CORN_TOP - CORN_BOT, CORN_OUT), rgb(TRIM, .97))
box((0, CORN_BOT - .12, W / 2 + CORN_OUT * .45), (L, .24, CORN_OUT * .9), rgb(TRIM, .9))       # its soffit moulding
bay = 2.5
for k in range(int(L / bay) + 1):
    x = -L / 2 + k * bay
    box((x, CORN_BOT - 1.0, W / 2 + .28), (.55, 1.8, .56), rgb(TRIM, .93))                      # corbel
    # a shallow arch between corbels (a flat segmental span, three facets)
    if k < int(L / bay):
        for s in range(3):
            a0, a1 = math.pi * s / 3, math.pi * (s + 1) / 3
            x0, x1 = x + bay / 2 - math.cos(a0) * bay / 2, x + bay / 2 - math.cos(a1) * bay / 2
            y0, y1 = CORN_BOT - 1.7 + math.sin(a0) * .55, CORN_BOT - 1.7 + math.sin(a1) * .55
            box(((x0 + x1) / 2, (y0 + y1) / 2 + .12, W / 2 + .14), (abs(x1 - x0) + .05, .26 + abs(y1 - y0), .28), rgb(TRIM, .88))

# downstream face: battered, from under the corbels down
TOP = CORN_BOT - 2.0
dys = [TOP - LIFT * k for k in range(0, 12)] + [TOP - 18 - 6 * k for k in range(0, 20) if TOP - 18 - 6 * k > -DEPTH] + [-DEPTH]
bm = bmesh.new()
cols = []
vs = [[bm.verts.new(Vector((-L / 2 + i * CU, y, W / 2 + (TOP - y) * BATTER))) for y in dys] for i in range(NU + 1)]
for i in range(NU):
    for j in range(len(dys) - 1):
        bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))   # (facing downstream, +Z)
        cols.append(face_colour(-L / 2 + (i + .5) * CU, (dys[j] + dys[j + 1]) / 2, False))
add(bm, cols)
# the vertical strip between the cornice and the batter's top (behind the corbels)
grid_face((-L / 2, TOP, W / 2), (CU, 0, 0), (0, CORN_BOT - TOP, 0), NU, 1, lambda i, j: rgb(CONCRETE, .86), flip=True)
# the block joints: shallow ribs down the downstream face every BLOCK metres
for k in range(1, int(L / BLOCK) + 1):
    x = -L / 2 + k * BLOCK
    if x >= L / 2 - .5:
        break
    for y0, y1 in ((TOP, TOP - 30), (TOP - 30, TOP - 70), (TOP - 70, -DEPTH)):
        zc0, zc1 = W / 2 + (TOP - y0) * BATTER, W / 2 + (TOP - y1) * BATTER
        bm = bmesh.new()
        p = [Vector((x - .25, y0, zc0 + .02)), Vector((x + .25, y0, zc0 + .02)), Vector((x + .25, y1, zc1 + .02)), Vector((x - .25, y1, zc1 + .02))]
        v = [bm.verts.new(q) for q in p]
        bm.faces.new(v[::-1])   # (facing downstream)
        add(bm, [rgb(CONCRETE, .74)])

# the crest walkway's edges (the road covers its middle): a curb strip each side
for side in (-1, 1):
    box((0, -.15, side * (W / 2 - .9)), (L, .3, 1.8), rgb(TRIM, .9))

# ---- the balustrade -------------------------------------------------------------------------------------------
def balustrade(z):
    n = int(L / bay)
    box((0, .14, z), (L, .28, .62), rgb(TRIM, .92))                     # plinth
    box((0, 1.12, z), (L, .2, .6), rgb(TRIM, 1.02))                     # top rail
    box((0, .98, z), (L, .1, .46), rgb(TRIM, .9))                       # under the rail
    for k in range(n + 1):
        x = -L / 2 + k * bay
        box((x, .62, z), (.46, 1.12, .46), rgb(TRIM, .97))              # post
        box((x, 1.26, z), (.56, .1, .56), rgb(TRIM, 1.04))              # post cap
        if k < n:
            for b in range(3):
                bx = x + bay * (b + 1) / 4
                box((bx, .62, z), (.17, .68, .17), rgb(TRIM, .95))         # baluster


for side in (-1, 1):
    balustrade(side * (W / 2 - .3))

# end piers at the abutments, and the lamp standards
for x in (-L / 2 - .6, L / 2 + .6):
    for side in (-1, 1):
        box((x, .9, side * (W / 2 - .3)), (1.3, 1.8, 1.3), rgb(TRIM, .95))
        box((x, 1.9, side * (W / 2 - .3)), (1.5, .2, 1.5), rgb(TRIM, 1.03))
for k, x in enumerate([-L / 2 + 9 + i * 24 for i in range(int((L - 12) / 24) + 1)]):
    side = 1 if k % 2 == 0 else -1
    z = side * (W / 2 - .3)
    box((x, 1.45, z), (.5, .3, .5), rgb(LAMP, 1.0))                     # base on the post line
    cylinder((x, 1.6, z), .09, 3.6, rgb(LAMP))                         # pole
    box((x, 5.35, z), (.42, .55, .42), rgb(GLASS))                      # lantern
    cylinder((x, 5.62, z), .3, .25, rgb(LAMP), segments=6, radius_top=.05)   # its hood


# ---- export ---------------------------------------------------------------------------------------------------
def packed(fmt, values):
    return base64.b64encode(struct.pack('<' + str(len(values)) + fmt, *values)).decode('ascii')


def export():
    positions, normals, colors = [], [], []
    for mesh, cols in objects:
        mesh.calc_loop_triangles()
        for tri in mesh.loop_triangles:
            n = tri.normal
            c = cols[tri.polygon_index]
            for index in tri.vertices:
                positions.extend(round(v * 100) for v in mesh.vertices[index].co)
                normals.extend(round(v * 127) for v in n)
                colors.extend(c)
        bpy.data.meshes.remove(mesh)
    objects.clear()
    return {'position': packed('h', positions), 'normal': packed('b', normals), 'color': packed('B', colors),
            'triangles': len(positions) // 9, 'lengthM': L, 'crestWidthM': W}


assets = {'dam-oshaughnessy': export()}
out = os.path.join(ROOT, 'models', 'scenery', 'dams.json')
with open(out, 'w') as f:
    json.dump({'format': 'bikefree-scenery-1', 'positionScale': 100, 'assets': assets}, f, separators=(',', ':'))
print(f"Dam kit: {assets['dam-oshaughnessy']['triangles']:,} triangles → {out} ({os.path.getsize(out) / 1024:.0f} KB)")

"""Skaneateles' own landmarks. [grid replacements, 24 Dec 2026] → models/fingerlakes/{skaneateles,erie}.json
Same helpers, axes and rules as ../nextregions/nextregions.py: +Y is the front; lettering is left blank; from the old grid map's shapes and general knowledge, not a survey.

  sk_inn      the lakeside tavern of 1807: three floors of blue boards, white trim, a porch of two storeys along the front, dormers
  sk_pier     Clift Park's long pier, 150 m along x from the shore (x 0) out into the lake: planks on piles, white rails, lamps, benches; y 0 is the deck
  sk_gazebo   the white gazebo on the lawn: eight posts, a bell roof
  er_aqueduct the stone aqueduct that carries the canal over the creek: four arches along x, 60 m, the timber trunk and its water on top; y 0 is the water
  er_store    the canal store: a long two-storey frame building, grey-white, with a deep porch toward the water
  er_sign     a trail kiosk: a roofed board on two posts
  er_bridge   an old iron truss footbridge over the canal, 22 m along x

    python3 tools/blender/fingerlakes/fingerlakes.py
"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'nextregions'))
from nextregions import *
from nextregions import K, tau, new, dim
from nextregions2 import L2
from nextregions_w2b import panes, panes_x
BLUE, SHADE, ROOF, PLANK, PLANK_D = '#6b8aa6', '#5a7690', '#3c4147', '#a39786', '#7d7264'


def inn(lod):
    M = new('inn', lod); X, Y, h = 17, 6.5, 3.3; H = .8 + 3 * h; b = L2(lod, 1, 0)
    bx(M, -X, X, -Y, Y, -2.5, .8, '#8d8577'); bx(M, -X, X, -Y, Y, .8, H, BLUE); bx(M, -X - .06, X + .06, -Y - .06, Y + .06, H - .6, H, WHITE); [bx(M, x - .17, x + .17, y - .17, y + .17, .8, H, WHITE) for x in (-X, X) for y in (-Y, Y)]
    if lod == 0: [bx(M, -X + .2, X - .2, *sorted((s * Y, s * (Y + .035))), .8 + .3 * k, .8 + .3 * k + .06, SHADE) for k in range(1, 30) for s in (-1, 1)]
    for f in range(3): z = .8 + f * h + .85; [panes(M, -X + .8, X - .8, s * Y, z, z + 1.7, 11, '#2f3d46', WHITE, s, .42, b, WHITE if lod < 2 else None) for s in (-1, 1)]; [panes_x(M, -Y + .6, Y - .6, s * X, z, z + 1.7, 4, '#2f3d46', WHITE, s, .42) for s in (-1, 1)]
    gable(M, -X, X, -Y, Y, H, 4.6, .6, ROOF, BLUE, 'x')
    for k in range(7):
        x = -13.2 + k * 4.4; bx(M, x - .85, x + .85, 2.2, 5.0, H + .5, H + 2.9, BLUE); gable(M, x - .85, x + .85, 2.0, 5.0, H + 2.9, .8, .2, ROOF, BLUE, 'y'); panes(M, x - .6, x + .6, 5.0, H + 1.3, H + 2.6, 1, '#2f3d46', WHITE, 1, .8, b)
    [bx(M, x - .5, x + .5, -.45, .45, H + 2, H + 6.2, '#8a4a3a') for x in (-9.5, 9.5)]
    for z, fl in ((.5, '#d8d3c8'), (.5 + h, '#d8d3c8')):      # the porch
        bx(M, -X + 1, X - 1, Y, Y + 3.2, z - .2, z, fl); [bx(M, x - .13, x + .13, Y + 2.85, Y + 3.1, z, z + h - .3, WHITE) for x in [-X + 1.3 + (2 * X - 2.6) * i / 9 for i in range(10)]]; bx(M, -X + 1, X - 1, Y + 2.95, Y + 3.05, z + .92, z + 1.0, WHITE)
        if lod == 0: [bx(M, x - .025, x + .025, Y + 2.97, Y + 3.03, z, z + .92, WHITE, ('b', 't')) for x in [-X + 1.2 + .34 * i for i in range(93)]]
    bx(M, -X + .7, X - .7, Y, Y + 3.5, .5 + 2 * h - .35, .5 + 2 * h, WHITE); M.quad((X - .5, Y, 1.1 + 2 * h), (X - .5, Y + 3.7, .5 + 2 * h), (-X + .5, Y + 3.7, .5 + 2 * h), (-X + .5, Y, 1.1 + 2 * h), ROOF)
    bx(M, -2.2, 2.2, Y + 3.2, Y + 4.4, -.6, .25, '#b0aa9c'); bx(M, 6, 9.6, Y + 3.55, Y + 3.65, 3.0, 3.7, '#2f4a64'); return M


def pier(lod):
    M = new('pier', lod); L, w = 150, 1.8; bx(M, -6, L, -w, w, -.3, 0, PLANK); [bx(M, -6, L, s * w - .08, s * w + .08, -.55, .06, PLANK_D) for s in (-1, 1)]
    if lod == 0: [bx(M, x, x + .05, -w, w, 0, .012, PLANK_D, ('b',)) for x in [-5 + 1.2 * i for i in range(129)]]
    st = L2(lod, 6, 12); [cyl(M, x, s * (w - .15), -7, 1.1 if lod == 0 else 0, .17, '#6a6054', 6) for x in range(0, L + 1, st) for s in (-1, 1)]
    for s in (-1, 1): [bx(M, 0, L, s * w - .04, s * w + .04, z, z + .07, WHITE) for z in (.5, 1.02)]; lod == 0 and [bx(M, x - .05, x + .05, s * w - .05, s * w + .05, 0, 1.05, WHITE, ('b',)) for x in range(0, L + 1, 3)]
    for k, x in enumerate(range(14, L, 27)): s = 1 if k % 2 else -1; bar(M, (x, s * w, 0), (x, s * w, 3.4), .05, '#2f3a34', 5); cyl(M, x, s * w, 3.4, 3.85, .17, '#ffe9bc', 6); bx(M, x + 5, x + 6.8, -s * (w - .5) - .2, -s * (w - .5) + .2, .4, .47, '#8a6a48'); [bx(M, x + q - .05, x + q + .05, -s * (w - .5) - .18, -s * (w - .5) + .18, 0, .4, '#3a3c3e') for q in (5.3, 6.5)]
    bx(M, L, L + 5, -4, 4, -.3, 0, PLANK); [cyl(M, x, y, -7, .7, .2, '#6a6054', 6) for x in (L + .3, L + 4.7) for y in (-3.8, 3.8)]; return M


def gazebo(lod):
    M = new('gazebo', lod); R, n = 3.6, 8; P = [(R * math.cos((k + .5) * tau / n), R * math.sin((k + .5) * tau / n)) for k in range(n)]; cyl(M, 0, 0, -1, .6, R + .4, '#d9d4c8', n)
    [bar(M, (x, y, .6), (x, y, 3.4), .13, WHITE, 8) for x, y in P]; [bar(M, (*P[k], z), (*P[(k + 1) % n], z), .05, WHITE, 4) for k in range(n) if k != 1 for z in (.9, 1.5)]
    if lod == 0: [bar(M, (P[k][0] + (P[(k + 1) % n][0] - P[k][0]) * t, P[k][1] + (P[(k + 1) % n][1] - P[k][1]) * t, .9), (P[k][0] + (P[(k + 1) % n][0] - P[k][0]) * t, P[k][1] + (P[(k + 1) % n][1] - P[k][1]) * t, 1.5), .03, WHITE, 3) for k in range(n) if k != 1 for t in [i / 8 for i in range(1, 8)]]
    cyl(M, 0, 0, 3.35, 3.75, R + .35, WHITE, n); dome(M, 0, 0, 3.75, [(R + .7, 0), (R * .72, 1.2), (R * .36, 2.1), (.45, 2.7)], '#5b6066', n); cyl(M, 0, 0, 6.4, 7.0, .42, WHITE, n); dome(M, 0, 0, 7.0, [(.5, 0), (.25, .7), (0, 1.5)], '#5b6066', n); return M


STONES = ('#a39a88', '#968d7c', '#b0a795', '#8b8373')


def aqueduct(lod):
    M = new('aqueduct', lod); n, w, sp, pier = 4, 5.6, 10.6, 2.6; X = (n * sp + (n + 1) * pier) / 2; top, spring, rise, foot = -1.5, -5.6, 3.2, -10
    k = L2(lod, 14, 6)
    for s in (-1, 1):
        Y = s * w
        for i in range(n + 1):      # the piers, their faces laid in courses
            a = -X + i * (sp + pier); h = (top - foot) / 9
            for c in range(9): q = [(a, Y, foot + c * h), (a + pier, Y, foot + c * h), (a + pier, Y, foot + (c + 1) * h), (a, Y, foot + (c + 1) * h)]; M.face(q if s < 0 else q[::-1], STONES[(i * 3 + c) % 4])
        for i in range(n):
            a = -X + pier + i * (sp + pier); P = [(a + sp * j / k, spring + rise * math.sqrt(max(0, 1 - (2 * j / k - 1) ** 2))) for j in range(k + 1)]
            for j, ((x0, z0), (x1, z1)) in enumerate(zip(P, P[1:])): q = [(x0, Y, z0), (x1, Y, z1), (x1, Y, top), (x0, Y, top)]; M.face(q if s < 0 else q[::-1], STONES[j % 4]); v = [(x0, Y + s * .06, z0), (x1, Y + s * .06, z1), (x1, Y + s * .06, z1 + .7), (x0, Y + s * .06, z0 + .7)]; M.face(v if s < 0 else v[::-1], STONES[(j * 2 + 1) % 4])
    for i in range(n):      # under the arches
        a = -X + pier + i * (sp + pier); P = [(a, foot)] + [(a + sp * j / k, spring + rise * math.sqrt(max(0, 1 - (2 * j / k - 1) ** 2))) for j in range(k + 1)] + [(a + sp, foot)]
        for (x0, z0), (x1, z1) in zip(P, P[1:]): M.quad((x0, w, z0), (x1, w, z1), (x1, -w, z1), (x0, -w, z0), '#7f7768')
    for i in range(1, n): a = -X + i * (sp + pier) + pier / 2; [bx(M, a - pier / 2, a + pier / 2, *sorted((s * w, s * (w + 1.6))), foot, -4.4, STONES[1]) for s in (-1, 1)]      # (cutwaters)
    bx(M, -X, X, -w - .25, w + .25, top, top + .28, '#bdb4a2'); [bx(M, -X, X, *sorted((s * 4.6, s * 4.95)), top + .28, .75, '#8a7458') for s in (-1, 1)]; bx(M, -X, X, -4.6, 4.6, -.35, 0, '#4f6660')
    for x in [-X + 1 + 2.4 * i for i in range(int((2 * X - 2) / 2.4) + 1)]: [bx(M, x - .13, x + .13, *sorted((s * 4.95, s * 5.25)), top + .28, .95, '#6e5a42') for s in (-1, 1)]
    [bx(M, -X, X, *sorted((s * 4.5, s * 5.3)), .75, .87, '#9a8464') for s in (-1, 1)]; return M


def store(lod):
    M = new('store', lod); X, Y, H, C = 9, 5, 5.8, '#e4e0d4'; b = L2(lod, 1, 0); bx(M, -X, X, -Y, Y, -1.6, .35, '#8d8577'); bx(M, -X, X, -Y, Y, .35, H, C)
    if lod == 0: [bx(M, -X, X, *sorted((s * Y, s * (Y + .03))), .35 + .26 * k, .4 + .26 * k, '#cfcabb') for k in range(1, 21) for s in (-1, 1)]
    for z in (1.1, 3.9): [panes(M, -X + .5, X - .5, s * Y, z, z + 1.35, 6, '#2f3d46', '#4a5f50', s, .45, b, WHITE if lod < 2 else None) for s in (-1, 1)]; [panes_x(M, -Y + .5, Y - .5, s * X, z, z + 1.35, 3, '#2f3d46', '#4a5f50', s, .45) for s in (-1, 1)]
    gable(M, -X, X, -Y, Y, H, 3.2, .5, '#6a5f56', C, 'x'); bx(M, -5.4, -4.6, -.4, .4, H + 1.8, H + 4.4, '#8a4a3a'); bx(M, -1.1, 1.1, Y, Y + .08, .35, 2.7, '#4a5f50')
    bx(M, -X, X, Y, Y + 3.2, .1, .3, '#9a8a70'); Q = [(-X - .3, Y, 3.6), (-X - .3, Y + 3.6, 2.8), (X + .3, Y + 3.6, 2.8), (X + .3, Y, 3.6)]; M.face(Q, '#8a7c6c'); M.face(Q[::-1], '#6a5f56'); [bx(M, x - .1, x + .1, Y + 3.0, Y + 3.2, .3, 2.9, WHITE) for x in (-8.7, -5.2, -1.7, 1.7, 5.2, 8.7)]
    for x, c in ((-7, '#8a6440'), (-6.1, '#7a5636'), (4.2, '#8a6440')): cyl(M, x, Y + 1, .3, 1.2, .36, c, 8)
    bx(M, 6.2, 7.6, Y + .5, Y + 1.3, .3, 1.0, '#a08054'); return M


def sign(lod): M = new('sign', lod); [bx(M, x - .09, x + .09, -.09, .09, -.5, 2.5, '#6a4e34') for x in (-1.2, 1.2)]; bx(M, -1.15, 1.15, -.05, .05, .8, 2.1, '#3f5f46'); bx(M, -1.0, 1.0, .05, .07, .9, 2.0, '#e6e0cc'); gable(M, -1.5, 1.5, -.6, .6, 2.5, .6, .1, '#5a4636', '#6a4e34', 'x'); return M


def ironbridge(lod):
    M = new('ironbridge', lod); X, w, C = 11, 1.5, '#4a5a52'; bx(M, -X, X, -w, w, 1.9, 2.1, '#8a7a62'); n = 8
    for s in (-1, 1):
        y = s * w; bar(M, (-X, y, 2.1), (X, y, 2.1), .11, C, 5); bar(M, (-X + 2.75, y, 4.5), (X - 2.75, y, 4.5), .11, C, 5); bar(M, (-X, y, 2.1), (-X + 2.75, y, 4.5), .11, C, 5); bar(M, (X, y, 2.1), (X - 2.75, y, 4.5), .11, C, 5)
        for i in range(1, n): x = -X + 2 * X * i / n; bar(M, (x, y, 2.1), (x, y, 4.5), .07, C, 4); i < n - 1 and bar(M, (x, y, 4.5 if i % 2 else 2.1), (x + 2 * X / n, y, 2.1 if i % 2 else 4.5), .05, C, 4)
        bar(M, (-X, y, 3.1), (X, y, 3.1), .04, C, 4)
    for s in (-1, 1): bx(M, *sorted((s * X, s * (X + 1.4))), -2, 2, -2.5, 1.95, '#8f8675'); M.quad(*((s * (X + 1.4), w, 1.95), (s * (X + 9), w, .3), (s * (X + 9), -w, .3), (s * (X + 1.4), -w, 1.95))[::-s], '#8a7f6c')
    return M


if __name__ == '__main__':
    K.export_lods('models/fingerlakes/erie.json', {n: tuple([f(l).obj()] for l in (0, 2)) for n, f in (('er_aqueduct', aqueduct), ('er_store', store), ('er_sign', sign), ('er_bridge', ironbridge))}, scale=50, note='The Erie Canal at Camillus: aqueduct, canal store, footbridge, trail board — tools/blender/fingerlakes/fingerlakes.py')
    F = 'models/fingerlakes/skaneateles.json'; K.export_lods(F, {f'sk_{f.__name__}': tuple([f(l).obj()] for l in (0, 2)) for f in (inn, pier, gazebo)}, scale=50, note='Skaneateles’ inn, pier and gazebo — tools/blender/fingerlakes/fingerlakes.py')

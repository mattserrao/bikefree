"""Skaneateles' own landmarks. [grid replacements, 24 Dec 2026] → models/fingerlakes/skaneateles.json
Same helpers, axes and rules as ../nextregions/nextregions.py: +Y is the front; lettering is left blank; from the old grid map's shapes and general knowledge, not a survey.

  sk_inn      the lakeside tavern of 1807: three floors of blue boards, white trim, a porch of two storeys along the front, dormers
  sk_pier     Clift Park's long pier, 150 m along x from the shore (x 0) out into the lake: planks on piles, white rails, lamps, benches; y 0 is the deck
  sk_gazebo   the white gazebo on the lawn: eight posts, a bell roof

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
    bx(M, -X + .7, X - .7, Y, Y + 3.5, .5 + 2 * h - .35, .5 + 2 * h, WHITE); M.quad((-X + .5, Y, 1.1 + 2 * h), (-X + .5, Y + 3.7, .5 + 2 * h), (X - .5, Y + 3.7, .5 + 2 * h), (X - .5, Y, 1.1 + 2 * h), ROOF)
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


if __name__ == '__main__':
    F = 'models/fingerlakes/skaneateles.json'; K.export_lods(F, {f'sk_{f.__name__}': tuple([f(l).obj()] for l in (0, 2)) for f in (inn, pier, gazebo)}, scale=50, note='Skaneateles’ inn, pier and gazebo — tools/blender/fingerlakes/fingerlakes.py')

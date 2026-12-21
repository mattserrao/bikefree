"""The new routes' own Blender kits [still rough, 21 Dec 2026] (models/newfive/romania.json, canada.json: a route loads its own and the kit it
was templated from). Built on the other rows' helpers (kitlib: Z up, metres, real scale, vertex colours); placed by tools/newfive_scenes.py.
Origin: the foot's centre on the ground; the front faces +Y. Two levels of detail. All invented, in the general look of the places.

  Romania  ro_troita (a wayside cross under its little shingle roof, painted), ro_capita (a haystack round its pole), ro_gard (6 m of plank
           fence), ro_poarta (a carved farm gate with its roof), ro_stana (a shepherd's timber hut), ro_caruta (a horse and cart), ro_taraba
           (a roadside stall: cheese, honey, a striped awning), ro_fantana (a roofed well)
  Canada   ca_semn (a park sign: brown board, cream letters' bands, stone foot), ca_scaune (two red park chairs on a deck), ca_masa (a picnic
           table), ca_cos (a bear-proof bin), ca_gard (6 m of log rail fence), ca_cabana (a log warden's cabin, green roof), ca_panou (a
           viewpoint's roofed panel), ca_canoe (two canoes on a rack)

    python3.11 tools/blender/newfive/newfive.py [kit]        (a Python with the Blender module)
"""
import math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('italia', 'france'): sys.path.insert(0, os.path.join(B, d))
from france import K, bar, bx, cyl, gable, dome, seg
from italia import wheel

WOOD, WOOD_D, WOOD_L, SHING, STONE, STONE_D, HAY, HAY_D = '#8a6a4a', '#5f4833', '#b08c62', '#5a4636', '#a39d94', '#86817a', '#c9a85a', '#a8873e'
BLUE, RED, WHITE, GRN, GRN_D, CREAM, BROWN, IRON = '#3f6a9a', '#b5322a', '#efe9dc', '#3f6a4c', '#2f5039', '#e8dcb4', '#6a4a2e', '#3a3a3a'


def new(n, lod): return K.Mesh(f'{n}-{lod}')


# ------------------------------------------------------------------ Romania
def troita(lod):
    M = new('troita', lod); bx(M, -.14, .14, -.14, .14, 0, 3.0, WOOD_D); bx(M, -.8, .8, -.11, .11, 1.9, 2.15, WOOD_D)
    bx(M, -.32, .32, -.16, -.14, 1.2, 2.6, BLUE); bx(M, -.06, .06, -.18, -.16, 1.5, 2.4, WHITE); bx(M, -.25, .25, -.18, -.16, 2.0, 2.1, WHITE)
    gable(M, -.95, .95, -.5, .5, 2.9, .55, .12, SHING, None, 'x'); bx(M, -.4, .4, -.4, .4, 0, .25, STONE)
    return M
def capita(lod):
    M = new('capita', lod); cyl(M, 0, 0, 0, 4.4, .06, WOOD_D, 5)
    dome(M, 0, 0, 0, [(1.55, 0), (1.7, .7), (1.5, 1.8), (1.0, 2.9), (.45, 3.6), (0, 3.95)], HAY, seg(lod, 10, 7, 5)); return M
def gard(lod):
    M = new('gard', lod); [bx(M, x - .08, x + .08, -.08, .08, 0, 1.45, WOOD_D) for x in (-3, 0, 3)]; bx(M, -3, 3, -.05, .05, .35, .45, WOOD); bx(M, -3, 3, -.05, .05, 1.1, 1.2, WOOD)
    n = (24, 12, 6)[lod]; [bx(M, -3 + 6 * k / n + .03, -3 + 6 * (k + 1) / n - .03, .05, .09, .05, 1.25 + .1 * (k % 2), random.Random(k).choice((WOOD, WOOD_L, WOOD))) for k in range(n)]; return M
def poarta(lod):
    M = new('poarta', lod); [bx(M, x - .2, x + .2, -.2, .2, 0, 3.4, WOOD_D) for x in (-2.4, -1.0, 2.4)]; bx(M, -2.6, 2.6, -.18, .18, 3.1, 3.4, WOOD)
    bx(M, -.9, 2.3, -.06, .06, .1, 2.6, WOOD); bx(M, -2.3, -1.1, -.06, .06, .1, 2.2, WOOD_L); [bx(M, x - .05, x + .05, .06, .09, .2, 2.4, WOOD_D) for x in (0, .7, 1.4)]
    gable(M, -2.9, 2.9, -.7, .7, 3.4, .8, .15, SHING, None, 'x'); return M
def stana(lod):
    M = new('stana', lod); bx(M, -2.6, 2.6, -2, 2, 0, .4, STONE_D); bx(M, -2.5, 2.5, -1.9, 1.9, .4, 2.4, WOOD); [bx(M, -2.52, 2.52, -1.92, 1.92, z, z + .05, WOOD_D) for z in (.9, 1.4, 1.9)]
    bx(M, -.45, .45, 1.9, 1.95, .4, 2.1, WOOD_D); gable(M, -2.9, 2.9, -2.3, 2.3, 2.4, 1.6, .35, SHING, WOOD); cyl(M, 1.6, -.8, 3.4, 4.2, .15, STONE_D, 6); return M
def caruta(lod):
    M = new('caruta', lod); bx(M, -1.0, 1.0, -1.5, 1.4, .65, .75, WOOD); [bx(M, s * 1.0 - .04, s * 1.0 + .04, -1.5, 1.4, .75, 1.15, WOOD_L) for s in (-1, 1)]
    [wheel(M, s * 1.05, y, .5, .5, WOOD_D, seg(lod, 12, 8, 6), .07) for s in (-1, 1) for y in (-1.0, .9)]; bar(M, (-.3, 1.4, .7), (-.35, 3.4, .9), .04, WOOD_D, 4); bar(M, (.3, 1.4, .7), (.35, 3.4, .9), .04, WOOD_D, 4)
    # the horse: body, neck and head, legs
    bar(M, (0, 2.1, 1.25), (0, 3.4, 1.3), .32, BROWN, seg(lod, 8, 6, 4)); bar(M, (0, 3.35, 1.4), (0, 3.85, 2.0), .17, BROWN, 6); bar(M, (0, 3.85, 2.0), (0, 4.2, 1.8), .13, BROWN, 5)
    [bar(M, (x, y, 1.1), (x, y, 0), .07, BROWN, 4) for x in (-.18, .18) for y in (2.2, 3.3)]; return M
def taraba(lod):
    M = new('taraba', lod); bx(M, -1.5, 1.5, -.5, .5, .85, .95, WOOD_L); [bx(M, x - .05, x + .05, y - .05, y + .05, 0, 2.3, WOOD_D) for x in (-1.45, 1.45) for y in (-.45, .45)]
    for k in range(6): bx(M, -1.6 + k * .55, -1.05 + k * .55, -.8, .65, 2.3, 2.38, RED if k % 2 else WHITE)
    R = random.Random(3); [cyl(M, -1.2 + k * .35, R.uniform(-.25, .25), .95, 1.12, .13, R.choice((CREAM, '#d9a632', '#f0e0b0')), 6) for k in range(8)]; return M
def fantana(lod):
    M = new('fantana', lod); cyl(M, 0, 0, 0, .9, .75, STONE, seg(lod, 10, 8, 6)); [bx(M, x - .08, x + .08, -.08, .08, .9, 2.4, WOOD_D) for x in (-.7, .7)]
    bar(M, (-.7, 0, 1.7), (.7, 0, 1.7), .07, WOOD, 5); gable(M, -1.0, 1.0, -.8, .8, 2.4, .7, .1, SHING, None, 'x'); bx(M, -.15, .15, -.15, .15, 1.0, 1.35, WOOD); return M


# ------------------------------------------------------------------ Canada
def semn(lod):
    M = new('semn', lod); bx(M, -2.2, 2.2, -.45, .45, 0, .6, STONE_D); [bx(M, x - .14, x + .14, -.14, .14, .6, 2.6, WOOD_D) for x in (-1.7, 1.7)]
    bx(M, -2.0, 2.0, -.07, .07, 1.1, 2.4, BROWN); [bx(M, -1.6, -1.6 + w, .07, .09, z, z + .16, CREAM) for w, z in ((3.0, 1.95), (2.2, 1.6), (1.4, 1.3))]
    gable(M, -2.3, 2.3, -.35, .35, 2.6, .35, .08, GRN_D, None, 'x'); return M
def scaune(lod):
    M = new('scaune', lod); bx(M, -2, 2, -1.3, 1.3, 0, .25, WOOD_L)
    for x in (-.8, .8):
        bx(M, x - .38, x + .38, -.35, .35, .55, .62, RED); bx(M, x - .38, x + .38, -.48, -.38, .62, 1.35, RED); [bx(M, x + s * .42 - .05, x + s * .42 + .05, -.4, .4, .25, .82, RED) for s in (-1, 1)]
    return M
def masa(lod):
    M = new('masa', lod); bx(M, -1, 1, -.42, .42, .72, .78, WOOD_L); [bx(M, -1, 1, s * .75 - .15, s * .75 + .15, .42, .47, WOOD_L) for s in (-1, 1)]
    [bar(M, (x, -.85, 0), (x, .85, .74), .045, WOOD_D, 4) for x in (-.8, .8)]; [bar(M, (x, .85, 0), (x, -.85, .74), .045, WOOD_D, 4) for x in (-.8, .8)]; return M
def cos(lod): M = new('cos', lod); bx(M, -.55, .55, -.45, .45, 0, 1.2, GRN); bx(M, -.58, .58, -.48, .48, 1.2, 1.3, GRN_D); bx(M, -.3, .3, .45, .47, .95, 1.05, IRON); return M
def gardca(lod):
    M = new('gard', lod); [cyl(M, x, 0, 0, 1.25, .1, WOOD_L, 6) for x in (-3, 0, 3)]
    [bar(M, (-3, 0, z), (3, 0, z + .05), .07, WOOD_L, 5) for z in (.45, 1.0)]; return M
def cabana(lod):
    M = new('cabana', lod); bx(M, -3.2, 3.2, -2.6, 2.6, 0, .4, STONE_D)
    for k in range((9, 5, 3)[lod]): z = .4 + k * 2.2 / (9, 5, 3)[lod]; bar(M, (-3.2, -2.6, z + .12), (3.2, -2.6, z + .12), .13, WOOD_L if k % 2 else WOOD, 5); bar(M, (-3.2, 2.6, z + .12), (3.2, 2.6, z + .12), .13, WOOD_L if k % 2 else WOOD, 5)
    bx(M, -3.1, 3.1, -2.5, 2.5, .4, 2.6, WOOD); bx(M, -.5, .5, 2.6, 2.65, .4, 2.4, '#7a2a22'); [bx(M, x - .5, x + .5, 2.6, 2.66, 1.2, 2.0, '#2c3a40') for x in (-1.9, 1.9)]
    gable(M, -3.6, 3.6, -3.1, 3.1, 2.6, 1.7, .4, GRN_D, WOOD, 'x'); cyl(M, 2.2, -1, 3.4, 4.6, .3, STONE_D, 6); return M
def panou(lod):
    M = new('panou', lod); [bx(M, x - .1, x + .1, -.1, .1, 0, 2.2, WOOD_D) for x in (-1.2, 1.2)]; bx(M, -1.15, 1.15, -.05, .05, .7, 1.7, BROWN); bx(M, -1.0, 1.0, .05, .07, .8, 1.6, '#b8c8c0')
    gable(M, -1.5, 1.5, -.55, .55, 2.2, .45, .08, GRN_D, None, 'x'); return M
def canoe(lod):
    M = new('canoe', lod); [bx(M, x - .07, x + .07, -.07, .07, 0, 1.1, WOOD_D) for x in (-1.6, 1.6)]; bx(M, -1.7, 1.7, -.6, .6, 1.05, 1.12, WOOD_D)
    for z, c in ((1.12, RED), (1.42, '#d9a632')): bar(M, (-2.4, 0, z + .2), (2.4, 0, z + .2), .38, c, seg(lod, 8, 6, 4))
    return M


KITS = {'romania': ('ro', [troita, capita, gard, poarta, stana, caruta, taraba, fantana]), 'canada': ('ca', [semn, scaune, masa, cos, gardca, cabana, panou, canoe])}


def main():
    for kit, (pre, fns) in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {}
        for f in fns:
            n = f.__name__.replace('gardca', 'gard')
            assets[f'{pre}_{n}'] = tuple([f(l).obj()] for l in (0, 2))
        K.export_lods(f'models/newfive/{kit}.json', assets, scale=50, note=f'The new routes ({kit}) — tools/blender/newfive/newfive.py')


if __name__ == '__main__': main()

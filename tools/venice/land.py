"""[venice, 24 Dec 2026] Land and water of the invented lagoon: the islands' outlines, the canals through them, and the quay's edge beside the road. Shapes in metres (plan.py). LAND is what stands in walls at the water; the ground file (ground.py) keeps 5 m inside
them, because the engine's land has cells of 2 m near the road and 8 m far from it: the walls are models."""
import numpy as np
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union
from .plan import BR, CROSS1, CROSS2, END, GARDEN, GLASS, L, S, at, find, off, way, beside

EDGE = 6.4      # from the road's middle to the water, where a quay runs beside it
GC = 22         # half the Grand Canal
def line(a, b, d=0, step=4): return LineString([tuple(off(m, d)) for m in np.arange(a, b, step)])
def strip(a, b, l, r):
    """a band beside the road, from l to r metres right of its middle"""
    m = np.arange(a, b + .1, 4); return Polygon([tuple(off(x, l)) for x in m] + [tuple(off(x, r)) for x in m[::-1]]).buffer(0)
RIALTO = next(b['m'] for b in BR if b['kind'] == 'rialto'); SALUTE = find(-330, -255, 2500, 4200); MOLO = find(-90, -150, 2500, 4400); LEAVE = find(1100, 418, 0, 9000); G0, G1 = find(1925, 800, 0, 9000), find(2560, 1215, 0, 9000); GI = find(3080, 1850, 0, 9500); BUR = find(3440, 2196, 0, 9500)
H_BUR = find(3440, 2790, 9500); H_GI = find(3080, 1850, 9500); H1, H0 = find(2560, 1215, 9500), find(1925, 800, 9500); BACK = find(1100, 418, 9500); FOND = find(800, 640, 9500); INLAND = find(330, 560, 9500); PIAZZA = find(-246, 62, 9500)
# ---- the Grand Canal: on the left as far as the Rialto, on the right after it, open to the basin past the Salute
c = off(RIALTO); u = way(RIALTO); n = np.array((-u[1], u[0]))      # n: up the canal
up = [tuple(p) for p in line(4, RIALTO - 105, -(EDGE + GC)).coords]; down = [tuple(p) for p in line(RIALTO + 118, SALUTE + 150, EDGE + GC).coords]
CANAL = LineString([tuple(np.array(up[0]) - 420 * way(4))] + up + [tuple(c + n * 46), tuple(c), tuple(c - n * 40)] + down)
GRAND = CANAL.buffer(GC).difference(Point(*c).buffer(34)).union(LineString([tuple(c + n * 50), tuple(c - n * 50)]).buffer(15.5, cap_style=2))
GRAND = GRAND.union(strip(0, RIALTO - 105, -EDGE - 12, -EDGE)).union(strip(RIALTO + 118, SALUTE + 60, EDGE, EDGE + 12))
# ---- the small canals under the bridges, and beside the road
def cross(b, back, fore, half=None): p, q = off(b['m'], -back), off(b['m'], fore); return LineString([tuple(p), tuple(q)]).buffer(half or b['gap'], cap_style=2)
by = {}
for b in BR: by.setdefault(b['name'], []).append(b)
RII = {'Ponte dei Frari': (36, 170), 'Ponte San Polo': (190, 40), 'Ponte dei Sospiri': (330, 40), 'Ponte della Riva': (150, 40), 'Ponte Corto': (260, 230), "Ponte dell'Arsenale": (240, 300), 'Ponte dei Colori': (330, 180), 'Ponte Pescheria': (120, 160), 'Ponte Terranova': (170, 160), 'Ponte del Merletto': (200, 170), 'Ponte Storto': (140, 170),
       'Ponte dei Mendicanti': (260, 60), 'Ponte Widmann': (140, 170), 'Ponte dei Bareteri': (110, 120)}
SMALL = [cross(by[k][0], *v) for k, v in RII.items()]
ALONG = [(4596, 4752, -1, 5.5), (4880, 5130, 1, 6), (8470, 8630, -1, 5.5), (8760, 9080, -1, 5.5), (9206, 9360, -1, 5.5), (9490, 9670, -1, 5.5), (9800, 9905, -1, 5.5), (10400, 10468, 1, 5), (14644, 14950, -1, 5.0)]      # from, to, side, half width: a canal beside the street
SIDE = [strip(a, b, *sorted((sd * EDGE, sd * (EDGE + 2 * w)))) for a, b, sd, w in ALONG]
# ---- the islands
def around(P, r): return LineString(P).buffer(r)
far = lambda P: Polygon(P).buffer(30).buffer(-30)
WEDGE = Polygon([tuple(off(m, -4.0)) for m in np.arange(LEAVE - 66, LEAVE + 72, 4)] + [tuple(off(m, -4.0)) for m in np.arange(BACK - 70, BACK + 96, 4)]).buffer(0)      # the green point between the way out and the way home
VENICE = unary_union([Polygon([(-2300, 250), (-2300, 1000), (-1700, 1180), (-900, 1260), (-250, 1120), (300, 830), tuple(off(INLAND + 40, EDGE)), *[tuple(off(m, EDGE)) for m in np.arange(INLAND, BACK + 60, -8)], tuple(off(BACK + 60, -4)), tuple(off(LEAVE - 60, -4)), tuple(off(LEAVE - 60, 9)),
                               (1090, 250), (900, 60), tuple(off(find(640, -92, 0, 5000) - 60, EDGE)), *[tuple(off(m, EDGE)) for m in np.arange(find(640, -92, 0, 5000) - 60, SALUTE + 130, -8)], tuple(off(SALUTE + 60, EDGE)), (-700, -260), (-1300, -100), (-1700, 60)]).buffer(0), strip(LEAVE - 70, LEAVE + 6, -5, EDGE), strip(BACK - 6, BACK + 70, -5, EDGE), WEDGE])
DORSO = Polygon([(-1500, -60), (-1260, -330), (-900, -560), (-560, -560), (-300, -430), (-236, -388), (-250, -350), (-420, -330), (-800, -400), (-1000, -250), (-1040, 60)]).buffer(0)
GIORGIO = Polygon([(150, -640), (180, -560), (330, -540), (430, -580), (440, -700), (300, -760), (180, -730)]).buffer(14)
MURANO = unary_union([strip(G0 - 4, G1 + 4, -EDGE, 95), strip(H1 - 4, H0 + 4, -EDGE, 100)]).buffer(24).buffer(-24)
GLASSRIO = LineString([tuple(np.array(p)) for p in [CROSS1[-1], *GLASS, CROSS2[0]]]).buffer(19 - EDGE).intersection(LineString([(1965, 822), *GLASS, (2520, 1180)]).buffer(19 - EDGE, cap_style=2)).difference(LineString(L).buffer(EDGE)).buffer(-1.6).buffer(1.6)      # (never under a road: the two draw together at its ends)
ISLA = unary_union([around([CROSS2[-1], *GARDEN], 64), Polygon([(3080, 1900), (3180, 1840), (3360, 1990), (3390, 2090), (3330, 2170), (3200, 2160), (3080, 2010)])]).buffer(18)
GAPS = [cross(by['Ponte Longo'][0], 90, 200, 15), cross(by['Ponte Longo'][1], 200, 60, 12.5)]
BURANO = Polygon([tuple(at(m)) for m in np.arange(BUR - 20, H_BUR + 480, 12)]).buffer(92).buffer(40).buffer(-40).union(Polygon([(3276, 2640), (3276, 2872), (3470, 2872), (3470, 2780), (3400, 2640)]))
ISLETS = [(1690, 1010, 34), (1560, 390, 26), (2560, 1600, 40), (3010, 1420, 30), (2350, 1980, 55), (2900, 2560, 46), (1350, 1010, 30)]      # low salt-marsh islets
MARSH = [Point(x, y).buffer(r).union(Point(x + r * .9, y + r * .35).buffer(r * .62)).union(Point(x - r * .7, y - r * .5).buffer(r * .5)) for x, y, r in ISLETS]
CAUSE = [LineString(CROSS1).buffer(11.4, cap_style=2), LineString(CROSS2).buffer(11.4, cap_style=2)] + [LineString([tuple(at(m)) for m in np.arange(a_ - 12, b_ + 12.1, 4)]).buffer(5.4, cap_style=2) for a_, b_ in ((LEAVE, G0), (G1, GI), (H_GI, H1), (H0, BACK))]      # (the last: each road's own edge, where the two draw apart)
ARCH = [LineString([tuple(off(b['m'], -26)), tuple(off(b['m'], 26))]).buffer(b['gap'], cap_style=2) for b in BR if b['kind'] == 'causeway']
WATER = unary_union([GRAND, *SMALL, *SIDE, GLASSRIO, *GAPS])
TOWNS = unary_union([VENICE, DORSO, GIORGIO, MURANO, ISLA, BURANO]).difference(WATER).buffer(-.6).buffer(.6)
LAND = unary_union([TOWNS, *[k.difference(unary_union(ARCH)) for k in CAUSE]])
LANDING = unary_union([strip(8278, 8364, -36, 36), strip(10594, 10700, -36, 36)])      # the hamlet at the garden island's two bridges: paved
CORNER = find(640, -92, 0, 5000)
QUAYS = [(0, RIALTO - 92, -1), (RIALTO + 92, CORNER - 40, 1), (G0 + 26, G1 - 26, -1), (H1 + 26, H0 - 26, -1), (BACK + 60, INLAND + 20, 1)] + [(a, b, sd) for a, b, sd, w in ALONG]      # where the water lies at the pavement's edge: from, to, side
def wet(m, sd): return any(a <= m <= b and s == sd for a, b, s in QUAYS)
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sys
    f, ax = plt.subplots(figsize=(17, 11)); ax.set_facecolor('#a9d3da')
    for g in getattr(LAND, 'geoms', [LAND]):
        ax.fill(*g.exterior.xy, color='#e8d8b4'); [ax.fill(*h.xy, color='#a9d3da') for h in g.interiors]
    for g in MARSH: ax.fill(*g.exterior.xy, color='#9fb06a')
    ax.plot(L[:, 0], L[:, 1], 'r', lw=1)
    for m in range(0, int(END), 500): p = at(m); ax.text(*p, str(m), fontsize=7)
    for b in BR: ax.plot(*at(b['m']), 'k.', ms=5)
    ax.plot(0, 0, 'b^'); ax.set_aspect('equal'); f.tight_layout(); f.savefig(sys.argv[1], dpi=75)

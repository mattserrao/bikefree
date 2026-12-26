"""[kyoto treatment] Land and water: the rivers, canals and ponds, each at its own level (plan.W_*), the hills, the woods and the fields. Shapes in metres (plan.py)."""
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from . import plan
from .plan import END, L, S, at, find, off, river, way

EDGE = 6.4      # from the road's middle to the water, where a canal runs beside it
ROAD = LineString(L)
def line(a, b, d=0, step=4): return [tuple(off(m, d)) for m in np.arange(a, b + .1, step)]
def smooth(P, r): return Polygon(P).buffer(r).buffer(-2 * r).buffer(r)
# ---- the Kamo: down from the north, close under the bank road, away to the south
_e = line(plan.BANK[0] - 6, plan.BANK[1] + 2, 7.4)                                       # its east bank beside the road
KAMO = Polygon([(420, 9400), (392, 6400), (372, 5600), (366, 5300)] + _e + [(303, 4990), (290, 4880), (232, 4500), (60, 3700), (-190, 2600), (-330, 900), (-380, -3000), (-480, -3000), (-430, 900), (-290, 2600), (-40, 3700), (134, 4500), (196, 4880), (212, 4985), (246, 5250), (262, 5600), (286, 6400), (310, 9400)]).buffer(0)
# ---- the willow canal in Gion: along the street's left side, under the road where it turns north
_a = off(plan.SHIRA[0], -11.4); _b = off(plan.SHIRA[1] - 30, -11.4); _u = way((plan.SHIRA[0] + plan.SHIRA[1]) / 2)
SHIRA = LineString([tuple(np.array(_a) - _u * 210), *line(plan.SHIRA[0], plan.SHIRA[1] - 30, -11.4), tuple(np.array(_b) + _u * 260)]).buffer(5, cap_style=2)
# ---- the cherry canal under the eastern hills
PATH0 = plan.PATH[0] + 62; _p = off(plan.PATH[1] - 10, -11.4); _q = way(plan.PATH[1] - 10)
PATH = LineString([*line(PATH0, plan.PATH[1] - 10, -11.4), tuple(np.array(_p) + _q * 90), tuple(np.array(_p) + _q * 90 + np.array((-20, 260)))]).buffer(5, cap_style=2)
# ---- the golden pavilion's pond; the pavilion stands at its north shore, on the line of the road that comes from the east
PAV = np.array((-2074.0, 6354.0))
KIN = smooth([(-2014, 6372), (-2040, 6398), (-2078, 6392), (-2082, 6366), (-2112, 6362), (-2150, 6386), (-2204, 6366), (-2222, 6300), (-2206, 6214), (-2176, 6150), (-2110, 6112), (-2044, 6106), *line(plan.KIN1 + 16, plan.KINB + 26, 8.2)[::-1][0:0], (-2016, 6122), (-2014, 6240)], 6)
KIN = KIN.difference(ROAD.buffer(8.0)); ISLES = [Point(-2098, 6262).buffer(9).union(Point(-2089, 6257).buffer(6)), Point(-2142, 6238).buffer(7), Point(-2066, 6190).buffer(6.5), Point(-2136, 6312).buffer(4)]
KIN = KIN.difference(unary_union(ISLES))
# ---- the moon's pond
POND = smooth([(-3268, 5250), (-3276, 5360), (-3236, 5470), (-3120, 5520), (-2980, 5500), (-2850, 5452), (-2752, 5360), (-2730, 5262), (-2780, 5190), *line(plan.POND[0] - 14, plan.POND[1] + 6, -8)[::-1], (-3222, 5160)], 14).difference(ROAD.buffer(7.6))
POND_ISLE = Point(-2960, 5345).buffer(15); POND = POND.difference(POND_ISLE)
# ---- the river at Arashiyama
OI = Polygon([river(u, v) for u, v in ((-2600, 160), (-1700, 70), (-1100, 28), (-620, 6), (-430, 4), (-20, 3), (200, 10), (700, -10), (1500, -260), (3300, -1500), (3200, -1800), (1450, -520), (700, -200), (200, -166), (0, -167), (-330, -169), (-620, -160), (-1100, -110), (-1700, -50), (-2600, 60))]).buffer(0)
BARS = [Polygon([river(u, v) for u, v in ((60, -60), (130, -78), (260, -76), (300, -62), (200, -44), (100, -44))]).buffer(3)]      # a gravel bank below the bridge
OI = OI.difference(unary_union(BARS))
STAIR = (off(11700, 13), (lambda u: (u * .62 + np.array((u[1], -u[0])) * .785))(way(11700)), 118)      # the red gates up the hillside at the pond: foot, direction, length
STEP = -1.15      # each field lies so much lower (−: higher) than the one nearer the road
_F = ((12836, 12944, -1), (13128, 13236, -1), (13246, 13336, -1), (13408, 13580, -1), (13000, 13092, 1), (13102, 13196, 1), (13272, 13380, 1), (13390, 13488, 1))      # the flooded fields beside the farm road, three terraces up from it
_T = [(a, b, sd, t, Polygon([*line(a, b, sd * (12 + 19 * t), 8), *line(a, b, sd * (23 + 19 * t), 8)[::-1]]).buffer(-2).buffer(2)) for a, b, sd in _F for t in range(3)]; PADDY = [q[4] for q in _T]
WATERS = [('Kamo', KAMO, plan.W_KAMO), ('Shirakawa', SHIRA, plan.W_SHIRA), ('Sosui', PATH, plan.W_PATH), ('Kyōko-chi', KIN, plan.W_KIN), ('Hirosawa', POND, plan.W_POND), ('Ōi', OI, plan.W_OI)] + [(f'Paddy {i}', q[4], round(min(plan.height(q[0]), plan.height(q[1])) - .85 - STEP * q[3], 2)) for i, q in enumerate(_T)]
KNOLL = (-1316.0, 5893.0, 13.0, 38.0, 10.5)      # where the tea house stands, on the line of the first straight through the tea: x, y, flat top, foot, height
WET = unary_union([w[1] for w in WATERS])
_c = lambda geom, half: geom.intersection(ROAD.buffer(half)).centroid      # where a canal goes under the road
CROSS = {'shira': find(*_c(SHIRA, .5).coords[0], plan.SHIRA[1] - 5, plan.HEIAN[0]), 'path': find(*_c(PATH, .5).coords[0], plan.PATH[1] - 20, plan.NIGHT[0])}
plan.BR += [dict(name='Tatsumi-bashi', kind='slab', m=round(CROSS['shira'], 1), half=13.5), dict(name='Sakura-bashi', kind='slab', m=round(CROSS['path'], 1), half=13.5)]; plan.BR.sort(key=lambda b: b['m'])
# ---- the hills [x, y, radius along x, along y, height, how pointed]; none on the road (ground.py keeps them off)
HILLS = [(640, 520, 540, 900, 170, 1.2), (1050, 1500, 640, 1100, 150, 1.1), (1500, 2700, 700, 1300, 170, 1.1), (1950, 4300, 760, 1500, 215, 1.1), (1980, 5900, 900, 1300, 260, 1.1), (1500, 7600, 1500, 1200, 280, 1.1),      # the eastern hills
         (-2230, 6890, 640, 420, 330, 1.15), (-1700, 7300, 900, 640, 210, 1.1), (-2900, 6780, 620, 480, 175, 1.1), (-3600, 7300, 1100, 900, 300, 1.1), (-200, 8200, 2000, 1000, 260, 1.1),      # the northern hills, one behind the golden pavilion
         (-3705, 5700, 450, 430, 265, 1.2), (-4250, 5900, 520, 480, 170, 1.1), (-4800, 5650, 800, 900, 260, 1.1), (-5300, 4700, 700, 620, 270, 1.1),      # the hill of the fire over the farms, the gorge's north side
         (*river(-560, -760), 800, 420, 285, 1.05), (*river(-1500, -900), 1000, 700, 330, 1.1), (*river(300, -980), 700, 380, 190, 1.1), (*river(170, -590), 460, 330, 135, 1.1)]      # Arashiyama over the last straight
FIRES = [(-3694, 5470), (-2262, 6700)]      # where the rings burn, by hill: seen from the finish at 14° and 34°
# ---- what grows where
FIELDS = Polygon([(-3440, 5060), (-2700, 5080), (-2560, 5200), (-2480, 4900), (-2700, 4640), (-3300, 4560), (-3780, 4500), (-3800, 4640), (-3560, 4980)]).buffer(20).union(Polygon([(-3460, 5640), (-3180, 5640), (-3240, 5080), (-3560, 4980), (-3640, 5200)])).union(Polygon([(-3260, 5560), (-2700, 5540), (-2620, 5120), (-2800, 5000), (-3200, 5060)]))
WOODS = [Polygon([tuple(off(m, l)) for m, l in ((92, -46), (300, -60), (560, -70), (640, -40), (640, 90), (300, 90), (92, 60))]).buffer(8),      # the shrine's wood round the gates
         Polygon([(-2290, 6010), (-2560, 6010), (-2740, 5930), (-2700, 5740), (-2520, 5830), (-2230, 5830), (-2120, 5960)]).buffer(12),      # the temples' cedars
         Polygon([*line(plan.BAMBOO[0] - 10, plan.BAMBOO[1] + 14, -80, 20), *line(plan.BAMBOO[0] - 10, plan.BAMBOO[1] + 14, 80, 20)[::-1]]).buffer(4),      # bamboo
         Polygon([(-2020, 6420), (-2230, 6410), (-2260, 6100), (-2100, 6050), (-2230, 6010), (-2330, 6120), (-2330, 6480), (-2020, 6500)]).buffer(5)]      # round the pond
TEAFIELD = Polygon([*line(plan.TEA[0] + 40, plan.TEA[1] - 60, -90, 30), *line(plan.TEA[0] + 40, plan.TEA[1] - 60, 120, 30)[::-1]]).buffer(1)
GREEN = unary_union([*WOODS, FIELDS, TEAFIELD, LineString([tuple(at(m)) for m in np.arange(plan.CHERRY[0] + 40, plan.BAMBOO[1], 20)]).buffer(150), LineString([tuple(at(m)) for m in np.arange(plan.TEA[0] + 40, plan.TEA[1] - 40, 20)]).buffer(110), LineString([tuple(at(m)) for m in np.arange(plan.KIN0 + 80, plan.NINNA - 60, 20)]).buffer(110), LineString([tuple(at(m)) for m in np.arange(plan.FARB[0] - 60, END, 20)]).buffer(200), LineString([tuple(off(m, 60)) for m in np.arange(plan.PATH[0] + 60, plan.PATH[1], 20)]).buffer(58)])      # where no town stands

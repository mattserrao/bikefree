"""Where everything stands on this road: one list for the ground (level seats), the fields, the models and the towers. Metres as the ride counts them; lat: metres from the road's middle; side −1 left, +1 right."""
import math, random
from . import way

W = {**{f'pho{k}': w for k, w in enumerate((7.8, 8.6, 7.2, 9.2, 8.0, 8.6))}, **{f'nha{k}': w for k, w in enumerate((10.5, 9., 11.5, 8.4, 10., 9.6, 8.8))}, **{f'ong{k}': w for k, w in enumerate((5.4, 6.2, 5.0, 5.8, 6.4, 5.2))}, 'cho': 38.6, 'quan': 9.}
DEEP = {'pho': 9., 'nha': 7., 'ong': 11., 'cho': 10., 'qua': 5.}
TOWN = [(0, 742, 34), (20400, way.END, 44)]      # the two towns: level ground this far to both sides
HOUSES = []      # (asset, metre, side, lat of its front, turned by, seat's width beyond its walls)


def rows(a, b, side, lat, order, gap=.25, first=0, holes=()):
    """houses wall to wall along one side, by the length of their own line"""
    m, k = a, first
    while True:
        h = order[k % len(order)]; w = W[h]; q = way.head(m + w / 2 + 4) - way.head(m + w / 2 - 4); q = (q + 180) % 360 - 180; stretch = 1 + math.radians(q) / 8 * -side * lat; step = (w + gap) / max(.55, min(1.6, stretch)); c = m + step / 2
        if m + step > b: return
        hole = next((h_ for h_ in holes if h_[0] < c + step / 2 and h_[1] > c - step / 2), None)
        if hole: m = hole[1]; continue
        HOUSES.append((h, round(c, 1), side, lat, 0, 0)); m += step; k += 1


# ---- Đồng Văn: the old street, the market hall halfway
P_ = ('pho1', 'pho4', 'pho0', 'pho3', 'pho5', 'pho2'); LANES = {-1: [(196, 203), (392, 399), (560, 566)], 1: [(118, 125), (292, 346), (470, 477), (610, 616)]}
rows(8, 706, -1, 8.7, P_, holes=LANES[-1]); rows(8, 706, 1, 8.7, P_, first=3, holes=LANES[1]); HOUSES.append(('cho', 319, 1, 15.5, 0, 1))
rows(70, 690, -1, 27.5, ('ong1', 'pho2', 'ong5', 'nha0', 'ong0', 'pho5'), gap=2.4); rows(60, 280, 1, 27.5, ('pho0', 'ong5', 'nha2', 'ong1'), gap=2.4); rows(360, 690, 1, 27.5, ('ong1', 'pho3', 'nha0', 'ong5'), gap=2.4)
# ---- the hamlets of the plateau
for a, q in {'Xóm Mới': [('nha0', 1330, -1, 13, 0), ('nha3', 1352, -1, 15, 8), ('nha2', 1364, 1, 13, -6), ('nha4', 1392, 1, 16, 5), ('nha1', 1400, -1, 14, -4)],
             'a': [('nha3', 2330, -1, 13, 0)], 'b': [('nha1', 3018, -1, 13, 5), ('nha3', 3040, -1, 15, -6)], 'c': [('nha0', 3985, -1, 14, 0), ('nha4', 4006, -1, 15, 9), ('nha3', 4010, 1, 13, 0)],
             'buckwheat': [('nha2', 4520, -1, 13, 0), ('nha1', 4545, -1, 16, 8), ('nha0', 4568, -1, 13, -4), ('nha3', 4590, -1, 18, 5), ('nha4', 4600, 1, 13, 0), ('nha2', 4632, 1, 15, -7), ('nha3', 4655, 1, 13, 4), ('nha0', 4690, 1, 19, 0), ('nha1', 4668, -1, 14, 0), ('nha4', 4692, -1, 13, 6), ('nha1', 4722, 1, 13, 0), ('nha3', 4560, -1, 31, 12), ('nha4', 4590, -1, 34, -10), ('nha0', 4650, 1, 33, 6)],
             'd': [('nha4', 5930, -1, 13, 0), ('nha3', 5952, -1, 15, 6)], 'e': [('nha0', 7140, -1, 14, 0)],
             # ---- the valley: Pả Vi, two rows up the slope; farms further on
             'Pả Vi': [('nha0', 16180, -1, 13, 0), ('nha1', 16200, -1, 16, 6), ('nha3', 16222, -1, 13, -5), ('nha2', 16246, -1, 15, 0), ('nha4', 16272, -1, 13, 4), ('nha0', 16300, -1, 17, -6), ('nha1', 16190, 1, 13, 0), ('nha4', 16214, 1, 15, -4), ('nha2', 16238, 1, 13, 5), ('nha3', 16262, 1, 16, 0), ('nha0', 16288, 1, 13, -5), ('nha1', 16312, 1, 14, 6), ('nha3', 16336, -1, 14, 0), ('nha2', 16198, -1, 34, 10), ('nha0', 16232, -1, 36, -8), ('nha4', 16268, -1, 33, 4), ('nha3', 16300, -1, 37, 0)],
             'f': [('nha4', 17030, 1, 13, 0), ('nha3', 17054, 1, 16, 6)], 'g': [('nha0', 17720, 1, 13, 0), ('nha1', 17742, 1, 17, -8), ('nha3', 17764, -1, 13, 0)], 'h': [('nha2', 18520, 1, 13, 0), ('nha4', 18546, 1, 15, 5), ('nha1', 18570, 1, 13, -4), ('nha3', 18590, 1, 18, 0)],
             'i': [('nha3', 19262, 1, 13, 0), ('nha0', 19286, 1, 16, 8)], 'j': [('nha1', 19880, 1, 13, 0), ('nha2', 19905, 1, 15, -6), ('nha4', 19932, 1, 13, 5), ('nha0', 19960, 1, 17, 0)]}.items():
    HOUSES += [(*h, 2) for h in q]
# ---- the last house before each town, and the first after it
HOUSES += [('nha3', 756, -1, 13, 6, 2), ('nha1', 770, 1, 13, -5, 2), ('nha0', 786, -1, 15, 0, 2), ('nha4', 20350, 1, 15, 5, 2), ('nha0', 20372, -1, 13, -4, 2), ('nha2', 20390, 1, 13, 0, 2), ('nha1', 20396, -1, 15, 6, 2)]
# (a stone house and one with a gallery among the earth ones)
_n = [i for i, h in enumerate(HOUSES) if h[0][:3] == 'nha' and h[3] < 20]
for j, i in enumerate(_n):
    if j % 5 == 2: HOUSES[i] = ('nha5', *HOUSES[i][1:])
    elif j % 5 == 4: HOUSES[i] = ('nha6', *HOUSES[i][1:])
# ---- lanes of worn concrete that leave the road between fields and houses: (metre, side, how far they turn, °), 60 m each, on ground that lies level enough
LANES = [(1156, 1, 28), (1418, 1, 28), (4670, 1, 28), (5918, -1, -12), (16108, -1, 28), (16500, -1, 28), (17024, -1, -28), (17706, 1, 12), (18536, 1, -12), (19240, 1, 12), (19860, -1, -28)]


def lane(m, sd, turn, step=4.):
    """its middle line on the map, one point every 4 m"""
    x, z = way.plan(m, sd * 3.7); h = math.radians(way.head(m) + 90 * sd); out = [(x, z)]
    for k in range(15): q = h + math.radians(turn) * k / 14; x += step * math.sin(q); z -= step * math.cos(q); out.append((x, z))
    return out


# ---- the tea house over the river, and one more before the last look
TEA = [(10872, -1), (12402, -1), (14236, -1)]
# ---- Mèo Vạc: painted new houses, then the street of the market
O_ = ('ong0', 'ong3', 'ong1', 'ong4', 'ong2', 'ong5'); rows(20440, 21150, -1, 9.6, O_, gap=.3, holes=[(20560, 20584), (20700, 20708), (20842, 20870), (20990, 20998)]); rows(20440, 21150, 1, 9.6, O_, gap=.3, first=3, holes=[(20500, 20508), (20640, 20668), (20770, 20778), (20930, 20956), (21060, 21068)])
rows(21156, 21652, -1, 11.4, P_, holes=[(21240, 21248), (21400, 21408), (21560, 21568)]); rows(21156, 21652, 1, 11.4, P_, first=2, holes=[(21300, 21308), (21450, 21458), (21600, 21608)])
for sd, k in ((-1, 0), (1, 2)):      # what stands behind the two streets
    rows(20470, 21140, sd, 29, ('ong1', 'nha3', 'ong4', 'ong5', 'nha0', 'ong0'), gap=3.2, first=k); rows(21170, 21650, sd, 30, ('pho2', 'ong5', 'nha2', 'pho4', 'ong1', 'nha3'), gap=2.6, first=k + 1); rows(21230, 21650, sd, 50, ('nha0', 'ong4', 'nha3', 'pho1', 'ong0'), gap=5.5, first=k + 2)

BIG = [('khoan', 8252, -1, 15.5, 7.)]      # (asset, metre, side, lat, half its seat)
# water that runs beside the road in the valley: (metre, lat) from its spring down; the wheels on it
STREAMS = {'Suối Pả Vi': [(17230, -46), (17120, -34), (17000, -29), (16880, -31), (16760, -27), (16640, -25), (16520, -27), (16420, -30), (16380, -50), (16340, -62), (16240, -66), (16140, -60), (16060, -40), (15980, -34), (15900, -46), (15850, -70)],
           'Suối Mèo Vạc': [(20330, -62), (20260, -44), (20140, -32), (20010, -28), (19880, -30), (19740, -27), (19600, -25), (19470, -28), (19340, -31), (19200, -27), (19060, -25), (18920, -28), (18790, -32), (18660, -28), (18540, -30), (18430, -44), (18380, -70)]}
WHEELS = [(16640, -25), (19060, -25), (19074, -25.6), (19600, -25)]


def seats():
    """level places for the ground: (metre, side, from, to: m off the road, half its length, over the road)"""
    out = []
    for a, m, sd, lat, rot, more in HOUSES:
        if any(p - 5 < m < q + 5 for p, q, _ in TOWN): continue
        out.append((m, sd, lat - 5.5, lat + DEEP[a[:3]] + 1.5, W[a] / 2 + 2.2, 0))
    return out + [(m, sd, lat - h, lat + h, h, 0) for _, m, sd, lat, h in BIG]


R = random.Random(1959)


def towers():
    """limestone towers beside the road: [{ atM, side (m, − left), h, w }], none nearer to any part of the road than its own foot and 6 m, none in a house, a stream or the gorge's views"""
    import numpy as np
    from . import ground
    out, keep = [], [way.plan(m, sd * (lat + 5)) for _, m, sd, lat, _, _ in HOUSES] + [way.plan(m, l) for L in STREAMS.values() for m, l in L] + [way.plan(m, sd * lat) for _, m, sd, lat, _ in BIG]
    fixed = [(7722, 23, 58, 24), (7716, -24, 66, 26), (2262, 26, 34, 20), (2660, -24, 30, 17), (3240, 24, 44, 22), (3420, -30, 26, 18), (3700, 27, 38, 20), (5120, -27, 40, 22), (5380, 26, 30, 18), (6080, -24, 36, 19), (6420, 27, 48, 24), (6900, -23, 28, 17), (7280, 25, 42, 21), (15640, 26, 46, 22), (15760, -30, 40, 22), (17330, -26, 52, 24), (17420, 27, 60, 26), (18080, -28, 46, 22), (18230, 29, 56, 26), (18960, 30, 44, 22), (19440, 28, 62, 27), (20120, 31, 54, 25)]

    def ok(m, lat, w, h):
        x, z = way.plan(m, lat); r = float(way.near(np.array([x]), np.array([z]))[0][0]); return r > w * .66 + 6 and all(math.hypot(x - a, z - b) > w * .62 + 10 for a, b in keep) and all(math.hypot(x - a, z - b) > (w + v) * .5 for a, b, v in [(*way.plan(q['atM'], q['side']), q['w']) for q in out])
    for m, lat, h, w in fixed:
        if ok(m, lat, w, h): out.append({'atM': m, 'side': lat, 'h': h, 'w': w})
        else: print('no room for a tower at', m, lat)
    for a, b, n, far in ((760, 2100, 8, 620), (2150, 7900, 34, 330), (15660, 20350, 32, 360)):
        k = tries = 0
        while k < n and tries < 4000:
            tries += 1; m = R.uniform(a, b); w = R.uniform(18, 44); h = w * R.uniform(1.4, 2.4); lat = R.choice((-1, 1)) * (w * .66 + 8 + (far - 40) * R.random() ** 1.7 + (90 if a < 800 else 0))
            if ok(m, lat, w, h): out.append({'atM': round(m), 'side': round(lat), 'h': round(h), 'w': round(w)}); k += 1
    return out


def rooted(T):
    """on a slope a tower stands on the lowest ground under it, and is so much taller: { …, y }"""
    from .land import Land
    G = Land(); out = []
    for t in T:
        x, z = way.plan(t['atM'], t['side']); r = t['w'] * .62; q = [float(G.h(x + r * math.cos(a * .5236), z + r * math.sin(a * .5236))[0]) for a in range(12)]; c = float(G.h(x, z)[0]); low = min(q + [c]) - 1.5
        if c - low < 34: out.append({**t, 'y': round(low), 'h': round(t['h'] + (c - low) * .8)})
    return out

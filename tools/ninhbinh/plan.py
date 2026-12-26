"""[ninhbinh treatment, 25 Dec 2026] The ground plan of the redrawn loop, by hand: x, y in metres east and north of the start line at Tam Cốc. The road, the water, the towers, the mountain with the river cave, the dragon's ridge. Everything else in this folder is built from this file.
The owner, 25 Dec 2026: a climb of 1.7 km at about 5.5 %, gold from the start with mist only low on the water, a cave of about 600 m with the river beside the road all the way."""
import math, os, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 20.217402, 105.944458; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0))
ll = lambda x, y: (LAT0 + np.asarray(y, float) / KY, LON0 + np.asarray(x, float) / KX)
xy = lambda la, lo: ((np.asarray(lo, float) - LON0) * KX, (np.asarray(la, float) - LAT0) * KY)

# corners of the road and the radius of the bend there
ROAD = [(0, 0, 0), (-95, 360, 420), (-250, 660, 420), (-560, 930, 420), (-960, 1120, 500), (-1420, 1250, 500), (-1830, 1490, 420), (-2140, 1850, 420), (-2380, 2330, 420), (-2740, 2730, 420), (-3200, 3000, 420), (-3610, 3330, 420), (-3880, 3780, 460),
        (-3990, 4300, 700), (-4130, 4720, 700), (-4170, 5180, 420), (-3960, 5640, 380), (-3540, 5900, 420), (-3060, 6060, 420), (-2650, 6350, 420), (-2360, 6780, 420), (-2130, 7250, 380), (-1730, 7590, 380), (-1240, 7700, 380), (-740, 7580, 380), (-360, 7270, 380),
        (-110, 6850, 380), (150, 6450, 380), (540, 6140, 380), (890, 5780, 340), (1030, 5310, 380), (940, 4810, 380), (690, 4370, 380), (570, 3980, 340), (640, 3640, 260), (846, 3203, 30), (904, 3228, 30), (758, 3576, 30), (818, 3601, 30), (1080, 3010, 300), (1140, 2780, 260), (1150, 2540, 220),
        (1010, 2230, 190), (760, 2070, 200), (500, 2060, 170), (330, 1880, 170), (300, 1620, 220), (500, 1360, 260), (690, 1050, 260), (650, 680, 320), (520, 360, 320), (440, 40, 260), (320, -210, 130), (170, -300, 110), (70, -210, 110), (0, 0, 0)]


def arcs(P):
    """corner points with radii → a line of points about 2 m apart (pattern: tools/venice/plan.py)"""
    out = [np.array(P[0][:2], float)]
    for (ax, ay, _), (bx, by, r), (cx, cy, _) in zip(P, P[1:], P[2:]):
        a, b, c = np.array((ax, ay), float), np.array((bx, by), float), np.array((cx, cy), float); u, v = (a - b) / np.hypot(*(a - b)), (c - b) / np.hypot(*(c - b)); half = math.acos(max(-1, min(1, float(u @ v)))) / 2
        if r <= 0 or half > math.pi / 2 - .004: out.append(b); continue
        t = min(r / math.tan(half), .49 * min(np.hypot(*(a - b)), np.hypot(*(c - b)))); r = t * math.tan(half); m = (u + v) / np.hypot(*(u + v)); o = b + m * r / math.sin(half); p, q = b + u * t - o, b + v * t - o
        a0 = math.atan2(p[1], p[0]); da = (math.atan2(q[1], q[0]) - a0 + math.pi) % (2 * math.pi) - math.pi; n = max(2, int(abs(da) * r / 2))
        out += [o + r * np.array((math.cos(a0 + da * i / n), math.sin(a0 + da * i / n))) for i in range(n + 1)]
    out.append(np.array(P[-1][:2], float)); return np.array(out)


def even(P, step=2.0):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, round(d[-1] / step)); s = np.linspace(0, d[-1], n + 1); return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], s


def soft(L, m=14):
    k = int(m / 2); w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); q = np.pad(L, ((k, k), (0, 0)), mode='reflect', reflect_type='odd'); return np.c_[np.convolve(q[:, 0], w, 'valid'), np.convolve(q[:, 1], w, 'valid')]


L, S = even(soft(soft(even(arcs(ROAD))[0]))); END = float(S[-1])
_u = np.gradient(L, axis=0); _u /= np.hypot(*_u.T)[:, None]
def _i(m): return int(np.clip(round(float(m) / S[1]), 0, len(S) - 1))
def at(m, right=0., on=0.): i = _i(m); u = _u[i]; return L[i] + right * np.array((u[1], -u[0])) + on * u
def way(m): return _u[_i(m)]
def head(m): u = way(m); return math.degrees(math.atan2(u[0], u[1])) % 360
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
FOOT, TOP = find(612, 3810), find(1092, 2985)      # the climb to the dragon
SWAP = find(-1640, 1370)                         # the little stone bridge where the river changes sides
CAVE = (find(-3985, 4270), find(-3985, 4270) + 610.)      # the river cave, its two mouths
BRIDGE = (find(-2940, 6130), find(-2700, 6300))  # the long low bridge over Tràng An's lake
HOA = find(-1240, 7690)                          # Hoa Lư: the brick court; its gates
GATE1, GATE2 = HOA - 330, HOA + 330
GROVES_AT = 7560                                 # the landing at Tràng An
CREST = (TOP, TOP + 330)                         # level along the ridge, under the dragon
DOWN = find(330, 1960)                           # the foot of the way down
WATER = 1.0                                      # every lake, river and paddy, m over the sea
# the road's height: (metre, height); between them straight, then eased
PROFILE = [(0, 2.9), (900, 2.9), (1300, 2.5), (SWAP - 70, 2.6), (SWAP, 4.3), (SWAP + 70, 2.6), (2600, 2.45), (CAVE[0] - 200, 2.45), (CAVE[0], 2.7), (CAVE[1], 2.7), (CAVE[1] + 250, 2.5), (BRIDGE[0] - 30, 2.6), ((BRIDGE[0] + BRIDGE[1]) / 2, 4.4), (BRIDGE[1] + 30, 2.6), (GATE1 - 150, 2.7), (HOA, 3.4), (GATE2 + 150, 2.8), (13300, 2.4), (FOOT - 260, 2.5), (FOOT, 3.4), (TOP, 98.0), (CREST[1], 98.6), (DOWN, 4.0), (DOWN + 160, 2.7), (END - 700, 2.7), (END - 270, 2.9), (END - 170, 3.7), (END - 70, 2.9), (END, 2.9)]


def height(m):
    k = np.array(PROFILE); s = np.arange(0, END + 1, 2.); z = np.interp(s, k[:, 0], k[:, 1]); q = np.r_[z[-91:-1], z, z[1:91]]; w = np.hanning(43)[1:-1]; w /= w.sum(); return np.interp(m, s, np.convolve(q, w, 'same')[90:-90])


# ---- the land round it: polygons (shapely) of water, and what stands in it
def strip(a, b, l, r, step=8):
    """a band beside the road from l to r metres right of its middle; l, r a number or a function of the metre"""
    f = lambda v, m: v(m) if callable(v) else v
    m = np.arange(a, b + .1, step); return Polygon([tuple(at(x, f(l, x))) for x in m] + [tuple(at(x, f(r, x))) for x in m[::-1]]).buffer(0)
def river(P, half): return LineString(P).buffer(half) if not isinstance(P[0], tuple) or len(P[0]) == 2 else unary_union([LineString([a[:2], b[:2]]).buffer((a[2] + b[2]) / 2) for a, b in zip(P, P[1:])])
def wave(m, a, *q): return a + sum(k * math.sin(m / L_ + p) for k, L_, p in q)
def curve(P, n=14):
    """a smooth line through the points (Catmull-Rom), every column"""
    P = np.array(P, float); out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.arange(n) / n: out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(P[-1])]


# Tam Cốc: the landing's basin between the last bend and the village street, the river out of it
QUAY = unary_union([strip(0, 460, -9.6, 0), strip(END - 64, END, -9.6, 0)])
PIER = strip(194, 232, -27, 0)                    # the boat station stands on it
BASIN = Polygon([(-9, -80), (-12, 30), (-26, 120), (-52, 210), (-130, 260), (-260, 235), (-330, 110), (-320, -60), (-230, -190), (-90, -240), (20, -225), (48, -190), (20, -130)]).buffer(14).buffer(-14)
RIVER1 = strip(150, SWAP + 8, lambda m: -wave(m, 46, (11, 90, 0), (8, 211, 1)), lambda m: -wave(m, 10.5, (2.0, 60, 2)) - 4 * max(0, 1 - abs(m - 700) / 200))
CROSS = LineString([tuple(at(SWAP, -40, -26)), tuple(at(SWAP, -16, -6)), tuple(at(SWAP, 16, 6)), tuple(at(SWAP, 40, 28))]).buffer(9.5)
RIVER2 = strip(SWAP - 4, 3380, lambda m: wave(m, 10.5, (2.0, 57, 1)), lambda m: wave(m, 48, (12, 97, 3), (9, 190, 0)))
# the causeway: flooded rice on both sides, out to where the towers stand
FLOOD = unary_union([strip(3280, CAVE[0] - 60, lambda m: -wave(m, 200, (46, 170, 1), (30, 71, 0)) * min(1, .2 + (m - 3280) / 500), -7.6), strip(3280, CAVE[0] - 50, 7.6, lambda m: wave(m, 230, (50, 150, 4), (28, 83, 2)) * min(1, .2 + (m - 3280) / 500))]).buffer(9).buffer(-9)
RIVER_IN = strip(CAVE[0] - 140, CAVE[0] + 4, -30, -7.6)
# Tràng An: two lakes with the road between them, the long bridge
LAKES = unary_union([strip(CAVE[1] - 4, 9650, lambda m: -wave(m, 230, (70, 140, 0), (34, 63, 1)) * min(1, .10 + (m - CAVE[1]) / 420), -7.8), strip(CAVE[1] + 110, 9950, 7.8, lambda m: wave(m, 210, (60, 160, 2), (30, 67, 4)) * min(1, .12 + (m - CAVE[1] - 110) / 380)), strip(BRIDGE[0], BRIDGE[1], -9, 9)]).buffer(12).buffer(-12)
GROVES = [strip(7560, 7790, 5, 60), strip(9080, 9260, -46, -5)]      # points of land with old trees
# Hoa Lư: the moat before its wall
MOAT = unary_union([strip(GATE1 - 250, GATE1 - 9, 9.5, 24), strip(GATE1 - 250, GATE1 - 9, -24, -9.5), strip(GATE2 + 9, GATE2 + 230, 9.5, 24), strip(GATE2 + 9, GATE2 + 230, -24, -9.5)])
# the lotus valley: ponds with dykes between them
LOTUS = [strip(a, b, *sorted((sd * 7.8, sd * w))) for a, b, sd, w in ((12960, 13260, -1, 80), (13000, 13400, 1, 96), (13290, 13640, -1, 110), (13430, 13800, 1, 84), (13670, 14020, -1, 92), (13830, 14160, 1, 120), (14050, 14420, -1, 120), (14300, 14640, 1, 104), (14450, 14800, -1, 86), (14670, 15020, 1, 90), (14840, 15190, -1, 120), (15050, 15420, 1, 116), (15220, 15560, -1, 96), (15450, 15760, 1, 86))]
# home: the river that winds under the dragon's ridge through ripe rice, down to the landing
RIVER3 = [(-650, 4100, 16), (-420, 3700, 18), (-560, 3300, 20), (-260, 2960, 24), (60, 3180, 30), (430, 3080, 36), (500, 2800, 40), (300, 2600, 40), (20, 2540, 38), (-120, 2260, 34), (90, 2050, 26), (140, 1760, 19), (60, 1480, 17), (270, 1270, 17), (440, 1010, 17), (560, 820, 17), (585, 640, 17), (460, 430, 17), (400, 220, 17), (330, 30, 18), (215, -105, 19), (110, -138, 12), (10, -170, 12)]
HOME = unary_union([LineString([a[:2], b[:2]]).buffer((a[2] + b[2]) / 2) for C in [curve(RIVER3)] for a, b in zip(C, C[1:])])
# fields under water in the valley, among the ripe ones: a chequer of mirrors for those who look down from the ridge
def _wet_fields():
    R = np.random.default_rng(12); c, s = math.cos(.38), math.sin(.38); out = []
    for i in range(-9, 9):
        for j in range(-14, 14):
            u, v = (i + .5) * 112., (j + .5) * 62.; x, y = -30 + c * u - s * v, 2480 + s * u + c * v; k = math.hypot((x + 30) / 520, (y - 2480) / 760)
            if k > 1 or x > 640 or R.random() > .50 - .22 * k: continue
            w, d = 112 / 2 - 3.5, 62 / 2 - 3.; q = Polygon([(x + c * a - s * b, y + s * a + c * b) for a, b in ((-w, -d), (w, -d), (w, d), (-w, d))])
            if q.distance(LineString(L)) > 60: out.append(q)
    return unary_union(out)
HOME = unary_union([HOME, _wet_fields().difference(HOME.buffer(7))])
LANE = LineString(L)
ZONES = [('Bến Tam Cốc', unary_union([BASIN, RIVER1, CROSS, RIVER2, FLOOD, RIVER_IN])), ('Hồ Tràng An', LAKES.difference(unary_union(GROVES))), ('Hào Hoa Lư', MOAT), ('Đầm sen', unary_union(LOTUS)), ('Sông Ngô Đồng', HOME)]
# where water may run under the road
OUTLET = find(48, -160, 22000)                   # the last bridge: the river comes home into the landing's basin
UNDER = [(SWAP - 9.5, SWAP + 9.5), (BRIDGE[0] + 4, BRIDGE[1] - 4), (OUTLET - 9, OUTLET + 9)]
# ground level with the road beside it: from, to, side, how far out
LEVEL = [(0, 260, 1, 30), (END - 220, END, 1, 30), (HOA - 60, HOA + 60, -1, 60), (HOA - 60, HOA + 60, 1, 34), (GATE1 - 20, GATE2 + 20, -1, 26), (GATE1 - 20, GATE2 + 20, 1, 26), (0, 452, -1, 9.4), (END - 60, END, -1, 9.4), (196, 230, -1, 25), (7560, 7780, 1, 40)]
# the ridge: its spine [x, y, height]
SPINE = [(1010, 4060, 12), (1060, 3860, 30), (1050, 3700, 56), (1090, 3520, 78), (1130, 3300, 97), (1165, 3120, 107), (1185, 2960, 114), (1212, 2800, 122), (1222, 2660, 116), (1230, 2520, 100), (1220, 2360, 76), (1170, 2220, 46), (1100, 2080, 18)]
DRAGON = tuple(float(v) for v in at(TOP + 128, -29))            # on its rock beside the crest, over the road
PEAK = (1207., 2768.)                            # the top of the ridge: the stairs lead up to it
TEMPLE = tuple(at(7010) + 300 * way(7010) + np.array((-26., 0.)))
# name, place on the plan, height, width
SIGHTS = [('The towers of the causeway', (-3000, 3300), 188, 300), ('The lake temple of Tràng An', TEMPLE, 24, 40), ('Hoa Lư', tuple(at(GATE1)), 16, 26), ('The stone dragon', DRAGON, 128, 60)]
def water():
    """[(name, polygon)]: the road's own bank kept dry"""
    dry = unary_union([LineString([tuple(at(m)) for m in np.arange(a, b + .1, 4)]).buffer(6.4) for a, b in ((0, UNDER[0][0]), (UNDER[0][1], UNDER[1][0]), (UNDER[1][1], UNDER[2][0]), (UNDER[2][1], END))]); out, had = [], None
    for n, g in ZONES: g = g.difference(dry).difference(PIER).difference(QUAY); g = g.difference(had) if had is not None else g; had = g if had is None else had.union(g); out.append((n, g.buffer(-2).buffer(2)))
    return out


if __name__ == '__main__':
    h = np.unwrap(np.arctan2(_u[:, 0], _u[:, 1])); k = np.abs(np.gradient(h)) / S[1]; z = height(S); print('length', round(END), 'tightest', round(1 / k.max(), 1), 'at', round(S[k.argmax()]), 'climb', round(FOOT), round(TOP), round(TOP - FOOT), 'steepest', round(float(np.abs(np.gradient(z, S)).max()) * 100, 1), '%')
    print({n: v if isinstance(v, tuple) else round(v) for n, v in dict(SWAP=SWAP, CAVE=CAVE, BRIDGE=BRIDGE, GATE1=GATE1, HOA=HOA, GATE2=GATE2, CREST=CREST, DOWN=DOWN).items()})
    if len(sys.argv) > 1:
        from PIL import Image, ImageDraw
        x0, x1, y0, y1, s = -4700, 1700, -500, 8000, .2; im = Image.new('RGB', (int((x1 - x0) * s), int((y1 - y0) * s)), '#b9c08a'); g = ImageDraw.Draw(im); p = lambda q: ((q[0] - x0) * s, (y1 - q[1]) * s)
        for (n, w), c in zip(water(), ('#7fb0c8', '#5fa0b0', '#4f7f9f', '#c080a0', '#80a0e0')):
            for q in getattr(w, 'geoms', [w]):
                if not q.is_empty: g.polygon([p(v) for v in q.exterior.coords], fill=c); [g.polygon([p(v) for v in r.coords], fill='#b9c08a') for r in q.interiors]
        from . import towers
        for t in towers.LIST: r = t['w'] * .5 * s; X, Y = p((t['x'], t['y'])); g.ellipse((X - r, Y - r, X + r, Y + r), fill='#666' if not t.get('hero') else '#222')
        g.line([p(q) for q in L], fill='red', width=2)
        for m in range(0, int(END), 500): g.text(p(at(m)), f'{m / 1000:g}', fill='black')
        im.save(sys.argv[1])

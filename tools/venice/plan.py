"""[venice, 24 Dec 2026] The ground plan of an invented Venice and Burano: the ridden line, the bridges, the canals and the islands. All in metres east (x) and north (y) of the bell tower of St Mark's.
(owner, 24 Dec: "It need not be accurate. Clean and beautiful beats correct. Sights may be larger, closer or moved." · "Is it possible to reduce the distance of water between islands?": two crossings of about 900 m, the glassmakers' island between them)

The line: straight pieces joined by true arcs. Out along the Grand Canal, over the Rialto, past St Mark's, over the lagoon to Burano, round it, and home beside the way out to finish before the domes.
  python3 tools/venice/plan.py            lengths, bridges, how near the two ways come to each other
  python3 tools/venice/plan.py write      the road into routes/catalog.json (routing by "line", heights by "ele_line")"""
import json, math, os, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 45.4339, 12.3389; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0))
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)
xy = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)
QUAY = 1.7      # a quay over the water, m

# x, y, radius of the bend there
OUT = [(-1840, 560, 0), (-1560, 640, 200), (-1230, 930, 160), (-800, 930, 220), (-470, 640, 200), (-392, 470, 30), (-262, 548, 30), (-196, 430, 60), (-330, 215, 90), (-600, 120, 120), (-880, 20, 90), (-930, -180, 90), (-700, -330, 120), (-330, -255, 160), (-90, -150, 120), (330, -128, 200),
       (640, -92, 60), (668, 170, 70), (820, 300, 50), (960, 330, 60)]
CROSS1 = [(1100, 418), (1540, 640), (1925, 800)]                     # the middle of the first causeway
GLASS = [(2060, 880), (2250, 1000), (2440, 1120)]                    # the glassmakers' canal
CROSS2 = [(2560, 1215), (2830, 1560), (3080, 1850)]
GARDEN = [(3200, 1980), (3330, 2120)]
BURANO = [(3440, 2196, 60), (3600, 2190, 60), (3700, 2110, 60), (3860, 2130, 60), (3960, 2270, 60), (3930, 2420, 50), (4040, 2520, 50), (4010, 2690, 60), (3870, 2770, 60), (3440, 2790, 60), (3380, 2640, 60), (3420, 2430, 60), (3318, 2262, 60)]
HOME = [(980, 478, 90), (800, 640, 90), (560, 690, 90), (330, 560, 50), (262, 420, 50), (120, 356, 45), (40, 250, 45), (-130, 236, 45), (-256, 150, 40), (-246, 62, 34), (-8, 62, 0)]


def arcs(P):
    """corner points with radii → a line of points about 2 m apart"""
    out = [np.array(P[0][:2], float)]
    for (ax, ay, _), (bx, by, r), (cx, cy, _) in zip(P, P[1:], P[2:]):
        a, b, c = np.array((ax, ay), float), np.array((bx, by), float), np.array((cx, cy), float); u, v = (a - b) / np.hypot(*(a - b)), (c - b) / np.hypot(*(c - b)); half = math.acos(max(-1, min(1, float(u @ v)))) / 2
        if r <= 0 or half > math.pi / 2 - .004: out.append(b); continue
        t = min(r / math.tan(half), .49 * min(np.hypot(*(a - b)), np.hypot(*(c - b)))); r = t * math.tan(half); m = (u + v) / np.hypot(*(u + v)); o = b + m * r / math.sin(half); p, q = b + u * t - o, b + v * t - o
        a0 = math.atan2(p[1], p[0]); da = (math.atan2(q[1], q[0]) - a0 + math.pi) % (2 * math.pi) - math.pi; n = max(2, int(abs(da) * r / 2))
        out += [o + r * np.array((math.cos(a0 + da * i / n), math.sin(a0 + da * i / n))) for i in range(n + 1)]
    out.append(np.array(P[-1][:2], float)); return np.array(out)
def beside(P, d):      # the corner points of a line d to the right of it
    P = np.array(P, float); o = []
    for i, p in enumerate(P):
        u = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; u /= np.hypot(*u); o.append(p + d * np.array((u[1], -u[0])))
    return o
def corners():
    r = lambda pts, k: [(*p, k) for p in pts]; a = r(beside(CROSS1, 6), 900); g = r(beside(GLASS, 19), 120); b = r(beside(CROSS2, 6), 700); n = r(beside(GARDEN, 6), 90)
    ha = r(beside(CROSS1, -6)[::-1], 900); hg = r(beside(GLASS, -19)[::-1], 120); hb = r(beside(CROSS2, -6)[::-1], 700); hn = r(beside(GARDEN, -6)[::-1], 90)
    return OUT + a + g + b + n + BURANO + hn + hb + hg + ha + HOME


def even(P, step=2.0):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, d[-1], step); return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], s
RAW = arcs(corners()); L, S = even(RAW); END = float(S[-1])
# (soft joins: a rider doesn't turn from straight to round in one stroke)
def soft(L, m=9):
    k = int(m / 2); w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); q = np.pad(L, ((k, k), (0, 0)), mode='reflect', reflect_type='odd'); return np.c_[np.convolve(q[:, 0], w, 'valid'), np.convolve(q[:, 1], w, 'valid')]
L, S = even(soft(soft(L))); END = float(S[-1])
at = lambda m: np.array([np.interp(m, S, L[:, 0]), np.interp(m, S, L[:, 1])])
def way(m): a, b = at(max(0, m - 2)), at(min(END, m + 2)); u = b - a; return u / np.hypot(*u)
def off(m, right=0, along=0): u = way(m); return at(m) + right * np.array((u[1], -u[0])) + along * u
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])



# ---- the bridges: what stands where, how wide the water under it (half), how high over the quays its road goes
def _c(P, k): P = np.array(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; return np.interp(k * d[-1], d, P[:, 0]), np.interp(k * d[-1], d, P[:, 1])
LAGOON = (find(1100, 418), find(1925, 800), find(2560, 1215), find(3080, 1850, 0, 9500)); BACK = [find(*p, find(3440, 2790)) for p in ((3080, 1850), (2560, 1215), (1925, 800), (1100, 418))]
def bridges():
    B = [('Ponte dei Frari', 'stone', find(-1180, 930), 6, 2.5), ('Rialto', 'rialto', find(-320, 516), 15, 4.6), ('Ponte San Polo', 'stone', find(-600, 120), 6, 2.5), ('Ponte dei Sospiri', 'stone', find(150, -140), 6.5, 2.6), ('Ponte della Riva', 'stone', find(470, -112), 7, 2.6),
         ('Ponte Corto', 'brick', find(655, 60), 5, 2.4), ("Ponte dell'Arsenale", 'wood', find(905, 318), 9, 2.8)]
    end = find(3440, 2790)
    for n, P, k, w in (('Ponte del Sole', CROSS1, .52, 13), ('Ponte dei Fenicotteri', CROSS2, .5, 13)):
        q = _c(P, k); B += [(n, 'causeway', find(*q, 0, end), w, 3.2), (n, 'causeway', find(*q, end), w, 3.2)]
    q = (3382, 2168); B += [('Ponte Longo', 'timber', find(3392, 2180, 0, end), 16, 2.6), ('Ponte Longo', 'timber', find(3362, 2300, end), 13, 2.6)]
    B += [('Ponte dei Colori', 'stone', find(3690, 2120, 0, end), 5, 2.3), ('Ponte Pescheria', 'wood', find(3952, 2380, 0, end), 5, 2.3), ('Ponte Terranova', 'stone', find(4030, 2620, 0, end), 5, 2.3), ('Ponte del Merletto', 'stone', find(3790, 2776, 0, end + 200), 5, 2.3), ('Ponte Storto', 'wood', find(3396, 2540, end), 5, 2.3)]
    B += [('Ponte dei Mendicanti', 'brick', find(700, 688, end), 6, 2.5), ('Ponte Widmann', 'stone', find(296, 480, end), 4.5, 2.3), ('Ponte dei Bareteri', 'brick', find(-40, 240, end), 4.5, 2.3)]
    return sorted([dict(name=n, kind=k, m=round(m, 1), gap=g, rise=r) for n, k, m, g, r in B], key=lambda b: b['m'])
STEEP = .062
def reach(b): return b['gap'] * .35 + b['rise'] / STEEP + 13      # from its middle to where its ramp has come down
BR = bridges()
def height(m):
    """the road over the water at a metre: the quays' level and each bridge's round back"""
    h = QUAY
    for b in BR:
        d = abs(m - b['m']); flat, L = b['gap'] * .35, b['rise'] / STEEP
        if d < flat + L + 16:      # (a straight ramp, its two ends rounded over 26 m)
            t = np.linspace(-13, 13, 27); w = np.cos(t / 13 * math.pi / 2) ** 2; r = np.clip(1 - (np.abs(m + t - b['m']) - flat) / L, 0, 1); h += b['rise'] * float((r * w).sum() / w.sum())
    return h


def write():
    """the road into routes/catalog.json, as text: nothing else in that file is touched"""
    f = os.path.join(ROOT, 'routes/catalog.json'); T = open(f).read(); pts = L[::3] if np.hypot(*(L[-1] - L[::3][-1])) < 1 else np.r_[L[::3], L[-1:]]; K = 6371008.8 / R      # (the road file counts its metres on the smaller earth)
    e = {'id': 'venice', 'name': 'Venice and Burano', 'park': 'Grand Canal \u2192 St Mark\u2019s \u2192 the lagoon \u2192 Burano \u2192 St Mark\u2019s Square, Venice, Italy', 'file': 'routes/parks/venice.gpx', 'outAndBack': False, 'oneWay': True, 'expectedKm': [14, 17], 'eleSmoothM': 14,
         'routing': {'profile': 'fastbike', 'expect_km': [14, 17], 'keepLoops': True, 'waypoints': [[round(v, 6) for v in ll(*L[0])], [round(v, 6) for v in ll(*L[-1])]], 'profile_opts': {}, 'jogDeg': 90, 'pois': {}, 'legs': [{'by': 'line', 'waypoints': [[round(v, 6) for v in ll(*p)] for p in pts]}],
                     'ele_line': [[i * 10, round(height(i * 10 / K), 2)] for i in range(int(END * K / 10) + 2)]}, 'scene': 'routes/scenes/venice.json'}
    t = '  ' + json.dumps(e, separators=(',', ':'), ensure_ascii=False); T = '\n'.join(q for q in T.split('\n') if not q.startswith('  {"id":"venice"')); k = T.index('"id": "ghisallo"'); n = T.index('\n  },\n', k) + 6; open(f, 'w').write(T[:n] + t + ',\n' + T[n:]); json.load(open(f)); print('written', len(t) // 1024, 'KB')


if __name__ == '__main__':
    print('length', round(END)); h = np.unwrap(np.arctan2(*(np.gradient(L, axis=0).T[::-1]))); c = np.abs(np.gradient(h)) / 2; print('tightest', [(int(S[i]), round(1 / c[i])) for i in range(5, len(S) - 5) if c[i] > 1 / 34 and c[i] == c[max(0, i - 20):i + 20].max()])
    for n, p in dict(rialto=(-330, 510), salute=(-560, -420), molo=(30, -140), arsenal=(960, 330), east=(1100, 418), glass0=(1925, 800), glass1=(2560, 1215), garden=(3080, 1850), burano=(3440, 2196)).items(): print(n, round(find(*p)))
    for n, p in dict(tower=(3440, 2700), garden2=(3080, 1850), g1=(2560, 1215), g0=(1925, 800), east2=(1100, 418), quay=(560, 690), piazza=(-246, 62)).items(): print('home', n, round(find(*p, 8500)))
    D = np.hypot(L[:, None, 0] - L[None, :, 0], L[:, None, 1] - L[None, :, 1]); D[np.abs(S[:, None] - S[None]) < 150] = 1e9; q = D.min(1)
    run = None
    for i, v in enumerate(q):
        if v < 40 and run is None: run = i
        if (v >= 40 or i == len(q) - 1) and run is not None: print(f'two ways near: {S[run]:.0f}-{S[i]:.0f}, nearest {q[run:i].min():.1f} m'); run = None
    print('lagoon', [round(q) for q in LAGOON], 'home', [round(q) for q in BACK])
    for b in BR: print(f"  {b['m']:8.0f}  {b['name']:22s} {b['kind']:9s} gap {b['gap']} rise {b['rise']}  ramp {b['m'] - reach(b):.0f}-{b['m'] + reach(b):.0f}  steepest {max(abs(height(m + 5) - height(m - 5)) / 10 for m in np.arange(b['m'] - 90, b['m'] + 90, 4)) * 100:.1f} %")
    h = [height(m) for m in np.arange(0, END, 5)]; print('climb', round(sum(max(0, b - a) for a, b in zip(h, h[1:]))))
    if 'write' in sys.argv: write()

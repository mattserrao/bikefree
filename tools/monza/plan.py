"""[monza, 28 Dec 2026] The ground plan of Monza: the old 10 km lap, first round the road circuit in the royal park, then round the banked oval; clockwise, no chicanes. All in metres east (x) and north (y) of a point in the middle of the lap.

  python3 tools/monza/plan.py            length, bends, heights, how near the legs come to each other, what the road can see
  python3 tools/monza/plan.py write      the road into routes/catalog.json (a closed lap, its heights by "ele_ring")"""
import json, math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 45.6205, 9.2865; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0)); RIDE = 6371008.8 / R
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)
xy = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)
LANE = 4.8      # the start straight is ridden twice a lap: out to the park on its left half, on to the oval on its right half; each round so far from the middle
_J = json.load(open(os.path.join(ROOT, 'tools/monza/line.json'))); _r, _o = (np.array([xy(b, a) for a, b in _J[k]]) for k in ('road', 'oval'))
# two chords that cut out today's chicanes leave kinks: the run to Lesmo becomes straight, and the old left bend at Vialone one corner where its two straights meet, rounded below
_c = [i for i, (a, b) in enumerate(_J['road']) if 45.6200 < b < 45.6223 and 9.2847 < a < 9.2855]; _k = {i for i, (a, b) in enumerate(_J['road']) if 9.2905 < a < 9.2922 and b > 45.63}
_r = np.array([p for i, p in enumerate(_r) if i not in _k and i not in _c[1:] and i not in _c[:1]] ); _o = _o[(np.arange(len(_o)) > 40) | (_o[:, 1] > xy(45.6235, 9.28)[1])]; _i = min(range(len(_r)), key=lambda i: np.hypot(*(_r[i] - xy(45.62273, 9.28595)))); VIALONE = np.array(xy(45.6222, 9.28515)); _r = np.insert(_r, _i + 1, VIALONE, 0)


def _even(P, step, closed=True):
    P = np.r_[P, P[:1]] if closed else P; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(8, round(d[-1] / step)); s = np.arange(n + (not closed)) * d[-1] / n
    return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], d[-1]
def _smooth(q, sg): return np.c_[gaussian_filter1d(q[:, 0], sg, mode='wrap'), gaussian_filter1d(q[:, 1], sg, mode='wrap')]
def _line():
    A = _even(_r, 1.0, False)[0]; q = np.r_[A, _even(np.r_[A[-1:], _o], 1.0, False)[0][1:-1]]; start = q[0].copy(); n = len(A)
    a, b, c = _smooth(q, 16.0), _smooth(q, 34.0), _smooth(q, 60.0); N = len(q); u = np.arange(N, dtype=float); soft = lambda lo, hi, e: np.clip(np.minimum((u - lo) / e, (hi - u) / e), 0, 1)[:, None]
    v = float(np.argmin(np.hypot(*(q - VIALONE).T))); k = soft(v - 190, v + 190, 70); q = a * (1 - k) + b * k; k = soft(n + 250, N - 330, 160); q = q * (1 - k) + c * k      # (the bankings are long even curves, Vialone one round bend)
    s = np.arange(N, dtype=float); t = np.roll(q, -3, 0) - np.roll(q, 3, 0); t /= np.hypot(*t.T)[:, None]; r = np.c_[t[:, 1], -t[:, 0]]
    # how far each round keeps from the middle of the straight (+ to the right): eased in and out over long stretches where the two tracks lie apart of themselves
    k = np.array(LANES(n, N)).T; w = gaussian_filter1d(np.interp(s, k[0], k[1]), 40, mode='wrap'); q = _even(q + r * w[:, None], 1.0)[0]
    q = np.roll(q, -int(np.argmin(np.hypot(*(q[:400] - start).T))), axis=0); return _even(_smooth(q, 5.0), 1.0)
LANES = lambda n, N: [(0, -LANE), (40, -LANE), (330, -LANE), (620, 0), (n - 620, 0), (n - 470, LANE + 1.1), (n - 60, LANE + 1.1), (n + 40, LANE), (n + 300, LANE), (n + 900, 0), (N - 900, 0), (N - 640, -LANE - 1.1), (N - 60, -LANE - 1.1), (N, -LANE)]
L, END = _line(); N = len(L); S = np.arange(N) * END / N
_X, _Y, _S = np.r_[L[:, 0], L[:1, 0]], np.r_[L[:, 1], L[:1, 1]], np.r_[S, END]
at = lambda m: np.array([np.interp(m % END, _S, _X), np.interp(m % END, _S, _Y)])
def way(m): u = at(m + 2) - at(m - 2); return u / np.hypot(*u)
def off(m, right=0, along=0): u = way(m); return at(m) + right * np.array((u[1], -u[0])) + along * u
heading = lambda m: math.degrees(math.atan2(*way(m))) % 360
def find(la, lo, a=0, b=1e9): x, y = xy(la, lo); k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
def bearing(m, p): v = np.array(p) - at(m); return (math.degrees(math.atan2(*v)) - heading(m) + 180) % 360 - 180


def crossing():      # where the oval goes over the road: its metre on the road below, its metre on the bridge above
    from shapely.geometry import LineString
    a, b = L[2700:3700], L[6400:7400]; p = LineString(a).intersection(LineString(b)); p = np.array((p.x, p.y)); return float(S[2700 + np.argmin(np.hypot(*(a - p).T))]), float(S[6400 + np.argmin(np.hypot(*(b - p).T))])
UNDER, OVER = crossing(); DIP, RISE = 2.7, 3.0      # the road dives, the banking climbs: 5.7 m from road to road


# ---- heights over the sea, by hand: the survey has the trees in it (179-197 m); its lowest ground falls evenly from about 190 m at the north curves to 180 m in the south
GROUND = lambda y: np.interp(y, [-1250, -800, 0, 650, 1250], [180.0, 180.4, 184.6, 189.4, 191.0])
_b = lambda c, w: np.exp(-.5 * ((S - c) / w) ** 2)
LAND = gaussian_filter1d(GROUND(L[:, 1]), 60, mode='wrap') - DIP * _b(UNDER, 74)      # what the park's ground does along the road: it goes down with the road, not up with the bridge
ELE = LAND + RISE * _b(OVER, 84); height = lambda m: float(np.interp(m % END, _S, np.r_[ELE, ELE[:1]]))


# ---- the two bankings (js/world/toolbox/core/road-bank.js): from, to, over how many metres they rise and sink; metres of this plan
BANKS = ((6010, 7235, 190), (8235, 9330, 190)); LOW, WIDE, SLOPE, CURVE = 3.6, 17.0, .23, .034      # the low edge right of the middle, the slab's width, its slope at the low edge, how much steeper each metre up
def bank(m):      # 0 level ... 1 the whole wall
    k = 0
    for a, b, e in BANKS: t = min(1, max(0, min(m - a, b - m) / e)); k = max(k, t * t * (3 - 2 * t))
    return k
# ---- the chapters, plan metres; two laps
GRANDE, WOOD, LESMO, SERRAGLIO, VIALONE, BACK, PARABOLICA, STANDS, NORTH, EAST, SOUTH, HOME = 850, 1450, 2100, 2620, 3560, 3760, 4700, 5300, 6010, 7235, 8235, 9330; LAPS = 2


def write():
    """the road into routes/catalog.json, as text: nothing else in that file is touched"""
    f = os.path.join(ROOT, 'routes/catalog.json'); T = open(f).read(); pts = [at(m) for m in np.arange(0, END - 3, 5)]; pts.append(L[0]); r6 = lambda p: [round(float(v), 6) for v in ll(*p)]; lap = END * RIDE
    e = {'id': 'monza', 'name': 'Monza', 'park': 'Curva Grande \u2192 Lesmo \u2192 the Parabolica \u2192 the north banking \u2192 the south banking, Monza park, Lombardy, Italy', 'file': 'routes/parks/monza.gpx', 'outAndBack': False, 'lapLoop': True, 'raceLaps': LAPS, 'expectedKm': [9.7, 10.1],
         'routing': {'profile': 'fastbike', 'expect_km': [9.7, 10.1], 'keepLoops': True, 'waypoints': [r6(L[0])] * 2, 'profile_opts': {}, 'jogDeg': 120, 'pois': {n: r6(at(m)) for n, m in (('Curva Grande', 1150), ('Lesmo', 2300), ('Parabolica', 4900), ('North banking', 6600), ('South banking', 8800))},
                     'legs': [{'by': 'line', 'waypoints': [[round(float(v), 7) for v in ll(*p)] for p in pts]}], 'ele_ring': [[i * 10, round(height(i * 10 / RIDE), 2)] for i in range(int(lap / 10) + 1)] + [[round(lap, 1), round(height(0), 2)]]}, 'scene': 'routes/scenes/monza.json'}
    T = '\n'.join(q for q in T.split('\n') if not q.startswith('  {"id":"monza"')); k = T.index('  {"id":"monaco"'); open(f, 'w').write(T[:k] + '  ' + json.dumps(e, separators=(',', ':'), ensure_ascii=False) + ',\n' + T[k:])


if __name__ == '__main__':
    print('lap', round(END, 1), 'plan m =', round(END * RIDE, 1), 'ride m;  start', [round(v, 5) for v in ll(*L[0])], 'heading', round(heading(0)), ' crossing: under', round(UNDER), 'over', round(OVER), 'gap', round(height(OVER) - height(UNDER), 2))
    h = np.unwrap(np.arctan2(*(np.roll(L, -2, 0) - np.roll(L, 2, 0)).T)); k = np.gradient(h); k[:3] = k[-3:] = 0; k = gaussian_filter1d(k, 6, mode='wrap'); c = np.abs(k)
    print('bends (m, radius, side):', [(int(S[i]), round(1 / c[i]), 'R' if k[i] > 0 else 'L') for i in range(N) if c[i] > 1 / 400 and c[i] == c[max(0, i - 60):i + 61].max()])
    print('heading every 100 m:', ' '.join(f'{m}:{heading(m):.0f}' for m in range(0, int(END), 100)))
    from scipy.spatial import cKDTree
    T = cKDTree(L); near = []
    for i in range(0, N, 40):
        j = [x for x in T.query_ball_point(L[i], 60) if min(abs(x - i), N - abs(x - i)) > 400]
        if j: q = min(j, key=lambda x: np.hypot(*(L[x] - L[i]))); near.append((i, q, round(float(np.hypot(*(L[q] - L[i]))), 1)))
    print('legs within 60 m of each other:', near)
    g = np.gradient(ELE) / (END / N); print('heights', ELE.min().round(1), ELE.max().round(1), 'climb a lap', round(np.maximum(0, np.diff(np.r_[ELE, ELE[:1]])).sum(), 1), 'steepest %', round(np.abs(g).max() * 100, 2), 'at', int(np.abs(g).argmax()), 'first/last', round(height(0), 2), round(height(END), 2))
    if 'write' in sys.argv: write()

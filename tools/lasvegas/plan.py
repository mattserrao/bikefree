"""[lasvegas, 28 Dec 2026] The ground plan of Las Vegas: the famous street circuit's own line, one lap counter-clockwise, and an invented city round it. All in metres east (x) and north (y) of a point in the middle of the lap.

  python3 tools/lasvegas/plan.py            length, bends, heights, how near the legs come to each other
  python3 tools/lasvegas/plan.py write      the road into routes/catalog.json (a closed lap, its heights by "ele_ring")"""
import json, math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 36.1165, -115.1665; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0)); RIDE = 6371008.8 / R
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)
xy = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)
LAP = 6201.0      # the circuit's official length, in the ride's own metres
CUT = 1.00102      # (the road file has a point every 10 m and cuts the bends a little: the plan is drawn that much larger, so the lap that is ridden has the official length)
_p = np.array([xy(b, a) for a, b in json.load(open(os.path.join(ROOT, 'tools/lasvegas/line.json')))['line']])


def _even(P, step):      # a closed line at even steps
    P = np.r_[P, P[:1]]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(8, round(d[-1] / step)); s = np.arange(n) * d[-1] / n
    return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], d[-1]
def _line():
    q, _ = _even(_p[:-1], 1.0); start = q[0].copy()
    for sg in (7.0, 5.0): q = np.c_[gaussian_filter1d(q[:, 0], sg, mode='wrap'), gaussian_filter1d(q[:, 1], sg, mode='wrap')]; q, _ = _even(q, 1.0)
    q = np.roll(q, -int(np.argmin(np.hypot(*(q - start).T))), axis=0)
    for _ in range(3): q = q * (LAP * CUT / RIDE / _even(q, 1.0)[1])
    return _even(q, 1.0)
L, END = _line(); N = len(L); S = np.arange(N) * END / N
_X, _Y, _S = np.r_[L[:, 0], L[:1, 0]], np.r_[L[:, 1], L[:1, 1]], np.r_[S, END]
at = lambda m: np.array([np.interp(m % END, _S, _X), np.interp(m % END, _S, _Y)])
def way(m): u = at(m + 2) - at(m - 2); return u / np.hypot(*u)
def off(m, right=0, along=0): u = way(m); return at(m) + right * np.array((u[1], -u[0])) + along * u
heading = lambda m: math.degrees(math.atan2(*way(m))) % 360
def find(la, lo, a=0, b=1e9): x, y = xy(la, lo); k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
def bearing(m, p): v = np.array(p) - at(m); return (math.degrees(math.atan2(*v)) - heading(m) + 180) % 360 - 180

# ---- the road's height over the sea, by hand after the survey's lowest ground beside it (the survey has the hotels in it): 632 m in the north-east, 646 m at the brightest corner, never steeper than about 1 %
KNOTS = [(0, 633.2), (250, 632.8), (560, 633.8), (1000, 634.2), (1420, 633.8), (1900, 631.6), (2150, 631.6), (2560, 633.4), (3080, 634.4), (3400, 637.4), (3800, 641.0), (4300, 643.0), (4800, 644.4), (5050, 645.4), (5250, 645.0), (5600, 641.8), (5950, 636.6), (6120, 634.0), (END, 633.2)]
def _ele(): m, h = np.array(KNOTS).T; return gaussian_filter1d(np.interp(S, m, h), 45, mode='wrap')
ELE = _ele(); height = lambda m: float(np.interp(m % END, _S, np.r_[ELE, ELE[:1]]))


# ---- the chapters, plan metres, and the great lantern's place
BACK, LIGHT, SANDS, STRIP, CORNER, HARMON, HOME = 550, 1415, 2120, 3066, 5030, 5135, 5930
GLOBE = (262.0, 430.0); LAPS = 3      # (straight ahead of the whole of Backstage, inside the road's loop)


def write():
    """the road into routes/catalog.json, as text: nothing else in that file is touched"""
    f = os.path.join(ROOT, 'routes/catalog.json'); T = open(f).read(); pts = [at(m) for m in np.arange(0, END - 2, 3)]; pts.append(L[0]); r6 = lambda p: [round(float(v), 6) for v in ll(*p)]
    e = {'id': 'lasvegas', 'name': 'Las Vegas', 'park': 'Backstage \u2192 the great lantern \u2192 Sands Avenue \u2192 the Strip \u2192 Harmon Avenue, Las Vegas, Nevada', 'file': 'routes/parks/lasvegas.gpx', 'outAndBack': False, 'lapLoop': True, 'raceLaps': LAPS, 'expectedKm': [6.0, 6.4],
         'routing': {'profile': 'fastbike', 'expect_km': [6.0, 6.4], 'keepLoops': True, 'waypoints': [r6(L[0])] * 2, 'profile_opts': {}, 'jogDeg': 120, 'pois': {n: r6(at(m)) for n, m in (('Backstage', BACK), ('The great lantern', 1950), ('The Strip', STRIP), ('Harmon Avenue', HARMON))},
                     'legs': [{'by': 'line', 'waypoints': [[round(float(v), 7) for v in ll(*p)] for p in pts]}], 'ele_ring': [[i * 10, round(height(i * 10 / RIDE), 2)] for i in range(int(LAP / 10) + 1)] + [[LAP, round(height(0), 2)]]}, 'scene': 'routes/scenes/lasvegas.json'}
    T = '\n'.join(q for q in T.split('\n') if not q.startswith('  {"id":"lasvegas"')); k = T.index('  {"id":"monaco"'); open(f, 'w').write(T[:k] + '  ' + json.dumps(e, separators=(',', ':'), ensure_ascii=False) + ',\n' + T[k:])


if __name__ == '__main__':
    print('lap', round(END, 1), 'plan m =', round(END * RIDE, 1), 'ride m;  start', [round(v, 5) for v in ll(*L[0])], 'heading', round(heading(0)))
    h = np.unwrap(np.arctan2(*(np.roll(L, -2, 0) - np.roll(L, 2, 0)).T)); k = np.gradient(h); c = np.abs(k); c[:3] = c[-3:] = 0
    print('bends (m, radius, side):', [(int(S[i]), round(1 / c[i]), 'R' if k[i] > 0 else 'L') for i in range(N) if c[i] > 1 / 90 and c[i] == c[max(0, i - 25):i + 26].max()])
    print('heading every 100 m:', ' '.join(f'{m}:{heading(m):.0f}' for m in range(0, int(END), 100)))
    from scipy.spatial import cKDTree
    T = cKDTree(L); near = []
    for i in range(0, N, 10):
        j = [x for x in T.query_ball_point(L[i], 60) if min(abs(x - i), N - abs(x - i)) > 200]
        if j: q = min(j, key=lambda x: np.hypot(*(L[x] - L[i]))); near.append((i, q, round(float(np.hypot(*(L[q] - L[i]))))))
    print('legs within 60 m of each other:', near[:12])
    g = np.gradient(ELE) / (END / N); print('heights', ELE.min().round(1), ELE.max().round(1), 'climb a lap', round(np.maximum(0, np.diff(np.r_[ELE, ELE[:1]])).sum(), 1), 'steepest %', round(np.abs(g).max() * 100, 2), 'first/last', round(height(0), 2), round(height(END), 2))
    if 'write' in sys.argv: write()

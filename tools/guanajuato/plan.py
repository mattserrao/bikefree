"""[guanajuato, 28 Dec 2026] The ground plan of Guanajuato: one closed lap through the silver town in its ravine, traced by hand over the real streets. All in metres east (x) and north (y) of the Jardín de la Unión.
(owner, 28 Dec: the lookout on an eased road, two laps · gold to sunset, then blue hour to candlelit night · procession, petals at the finish, a trail of petals that lights the way, fireworks over the ravine)
Real: Plaza de la Paz, Obregón and Sopeña past the Teatro Juárez, the Carretera Panorámica to the lookout and along the ridge, the Presa de la Olla, the Paseo de la Presa. Eased or invented: the underground street runs south of the theatre in place of under it, the link from the market to the Panorámica, a straighter way from the ridge to the dam, the last bend of the second tunnel into the square.

  python3 tools/guanajuato/plan.py            lengths, bends, heights, how near the legs come to each other
  python3 tools/guanajuato/plan.py write      the road into routes/catalog.json (a closed lap, its heights by "ele_ring")"""
import json, math, os, sys
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 21.0157, -101.2531; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0)); RIDE = 6371008.8 / R
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)
xy = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)
LAPS = 2
# the way round, by hand: a place, and the road's height there over the sea
WAY = [(-104, 104, 2020.0), (-66, 50, 2020.2), (-22, -20, 2020.6), (60, -64, 2020.8), (150, -108, 2020.6), (232, -170, 2019.6), (282, -254, 2017.8), (268, -334, 2015.6), (206, -352, 2014.2), (160, -296, 2012.8), (118, -222, 2011.4), (40, -160, 2010.0), (-60, -104, 2009.2), (-160, -36, 2008.6), (-250, 44, 2008.0), (-350, 112, 2007.4), (-460, 166, 2006.8), (-570, 226, 2006.4),
       (-690, 284, 2006.8), (-820, 312, 2008.2), (-930, 276, 2011.6), (-990, 184, 2017.0), (-990, 82, 2022.6), (-930, 8, 2028.8), (-830, -10, 2035.4), (-710, 18, 2043.2), (-620, 0, 2049.6), (-520, -62, 2057.6), (-410, -118, 2065.8), (-290, -128, 2074.0), (-180, -122, 2081.4), (-138, -176, 2085.6), (-160, -262, 2090.0), (-172, -346, 2093.0), (-104, -404, 2094.6), (-20, -446, 2094.8), (34, -540, 2094.4), (56, -690, 2095.2), (116, -850, 2096.0), (146, -990, 2096.0), (190, -1110, 2094.6), (262, -1220, 2092.4),
       (380, -1310, 2090.8), (560, -1380, 2091.0), (780, -1446, 2092.4), (1010, -1512, 2093.0), (1220, -1590, 2093.2), (1390, -1602, 2093.2), (1480, -1530, 2093.0), (1484, -1430, 2092.4), (1400, -1372, 2090.6), (1250, -1384, 2087.0), (1090, -1366, 2082.6), (930, -1310, 2077.4), (750, -1256, 2071.2), (590, -1200, 2065.4), (450, -1100, 2059.0), (366, -960, 2053.2), (348, -800, 2048.0), (384, -640, 2043.4), (424, -480, 2039.6), (440, -320, 2036.8), (412, -160, 2034.4), (350, -10, 2032.2), (290, 130, 2030.0), (200, 244, 2027.0), (76, 314, 2023.8), (-70, 340, 2021.0), (-178, 316, 2019.2), (-240, 262, 2018.8), (-228, 204, 2019.0), (-168, 162, 2019.6)]

WAY = [(560 + (x - 560) * .62 if x > 560 and y < -1000 else x, y, h) for x, y, h in WAY]      # (the dam and its park lie 350 m nearer to the town than in life)

START = (-180, 169)      # the line: just out of the second tunnel's mouth, the square and the basilica ahead


def _even(P, step): P = np.r_[P, P[:1]]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; n = max(8, round(d[-1] / step)); s = np.arange(n) * d[-1] / n; return np.c_[tuple(np.interp(s, d, P[:, k]) for k in range(P.shape[1]))], d[-1]
def _line():
    W = np.array(WAY, float); Q = np.r_[W, W[:1]]; t = np.r_[0, np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T) ** .5)]; c = CubicSpline(t, Q, bc_type='periodic'); P, _ = _even(c(np.linspace(0, t[-1], 9000)[:-1]), 1.0)
    P = np.c_[tuple(gaussian_filter1d(P[:, k], (9, 9, 26)[k], mode='wrap') for k in range(3))]; P, _ = _even(P, 1.0); k = int(np.argmin(np.hypot(P[:, 0] - START[0], P[:, 1] - START[1]))); return _even(np.roll(P, -k, axis=0), 1.0)
_P, END = _line(); L, ELE = _P[:, :2], _P[:, 2]; N = len(L); S = np.arange(N) * END / N
_X, _Y, _S, _H = np.r_[L[:, 0], L[:1, 0]], np.r_[L[:, 1], L[:1, 1]], np.r_[S, END], np.r_[ELE, ELE[:1]]
at = lambda m: np.array([np.interp(m % END, _S, _X), np.interp(m % END, _S, _Y)])
def way(m): a, b = at(m - 2), at(m + 2); u = b - a; return u / np.hypot(*u)
def off(m, right=0, along=0): u = way(m); return at(m) + right * np.array((u[1], -u[0])) + along * u
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
height = lambda m: float(np.interp(m % END, _S, _H))
# ---- the chapters, plan metres
THEATRE = find(-22, -20); UNDER0 = find(150, -278); MID0, MID1 = find(-250, 44), find(-300, 80); UNDER1 = find(-520, 198); MARKET = find(-640, 262); RAVINE = find(-990, 130); LOOKOUT = find(-150, -140); RIDGE = find(40, -600); DAM = find(1130, -1500); PASEO = find(890, -1366); GARDENS = find(366, -960); CANDLE0 = find(270, 160); CANDLE1 = find(-212, 189)


def write():
    """the road into routes/catalog.json, as text: nothing else in that file is touched"""
    f = os.path.join(ROOT, 'routes/catalog.json'); T = open(f).read(); pts = [at(m) for m in np.arange(0, END - 2, 3)]; pts.append(L[0]); lap = END * RIDE; km = [round(lap / 1000 - .15, 2), round(lap / 1000 + .15, 2)]
    e = {'id': 'guanajuato', 'name': 'Guanajuato', 'park': 'Plaza de la Paz \u2192 the underground street \u2192 the lookout \u2192 the old dam \u2192 Plaza de la Paz, Mexico', 'file': 'routes/parks/guanajuato.gpx', 'outAndBack': False, 'lapLoop': True, 'raceLaps': LAPS, 'expectedKm': km,
         'routing': {'profile': 'fastbike', 'expect_km': km, 'keepLoops': True, 'waypoints': [[round(v, 6) for v in ll(*L[0])]] * 2, 'profile_opts': {}, 'jogDeg': 120, 'pois': {n: [round(v, 6) for v in ll(*at(m))] for n, m in (('Teatro Ju\u00e1rez', THEATRE), ('The market', MARKET), ('The lookout', LOOKOUT), ('Presa de la Olla', DAM), ('Paseo de la Presa', GARDENS))},
                     'legs': [{'by': 'line', 'waypoints': [[round(v, 7) for v in ll(*p)] for p in pts]}], 'ele_ring': [[i * 10, round(height(i * 10 / RIDE), 2)] for i in range(int(lap / 10) + 1)] + [[round(lap, 1), round(height(0), 2)]]}, 'scene': 'routes/scenes/guanajuato.json'}
    t = '  ' + json.dumps(e, separators=(',', ':'), ensure_ascii=False); T = '\n'.join(q for q in T.split('\n') if not q.startswith('  {"id":"guanajuato"')); k = T.index('  {"id":"monaco"'); open(f, 'w').write(T[:k] + t + ',\n' + T[k:]); json.load(open(f)); print('written', len(t) // 1024, 'KB')


if __name__ == '__main__':
    print('lap', round(END, 1), 'plan m =', round(END * RIDE, 1), 'ride m')
    for n in 'THEATRE UNDER0 MID0 MID1 UNDER1 MARKET RAVINE LOOKOUT RIDGE DAM PASEO GARDENS CANDLE0 CANDLE1'.split(): m = globals()[n]; print(f'  {n:9s} {m:7.0f}  h {height(m):6.1f}  at {at(m).round()}')
    u = np.gradient(np.r_[L[-3:], L, L[:3]], axis=0)[3:-3]; h = np.unwrap(np.arctan2(u[:, 1], u[:, 0])); c = np.abs(np.gradient(gaussian_filter1d(h, 2))); print('tightest', [(int(S[i]), round(1 / c[i], 1)) for i in range(20, N - 20) if c[i] > 1 / 45 and c[i] == c[max(0, i - 15):i + 15].max()])
    g = np.gradient(_H)[:-1] / (END / N); print('steepest', round(g.max() * 100, 1), 'at', int(S[g.argmax()]), round(g.min() * 100, 1), 'at', int(S[g.argmin()]), 'climb', round(np.maximum(0, np.diff(_H)).sum(), 1), 'range', ELE.min().round(1), ELE.max().round(1))
    from scipy.spatial import cKDTree
    Q = L[::5]; m = S[::5]; D = np.hypot(Q[:, None, 0] - Q[None, :, 0], Q[:, None, 1] - Q[None, :, 1]); a = np.abs(m[:, None] - m[None]); a = np.minimum(a, END - a); D[a < 260] = 1e9; i, j = np.unravel_index(D.argmin(), D.shape); print('nearest legs', round(D.min(), 1), 'm at', int(m[i]), int(m[j]))
    if 'write' in sys.argv: write()

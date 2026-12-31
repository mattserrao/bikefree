"""[philadelphia, 30 Dec 2026] The ground plan of Philadelphia, "First Light": one winter morning in 1976 from a dark street of rowhouses through the market, along the river, under the elevated railway and over the hill
into the sunrise, round City Hall and up the museum steps. The streets are the real ones (traced on OpenStreetMap, corner by corner); the link down to the river, the sweep round City Hall and the ramp on the steps are ours.

  python3 tools/philadelphia/plan.py          length, marks, bends, heights, and what the road can see: the sun, the museum, the tower
  python3 tools/philadelphia/plan.py write    the road into routes/catalog.json"""
import json, math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 39.95, -75.165; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0)); RIDE = 6371008.8 / R      # (the app counts a ride on an earth of 6,371 km and lays it out on one of 6,378)
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)
xy = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)

SWANN, LOGAN_R = (-477.0, 884.0), 58.0      # the fountain at Logan Circle, and how far out the ride goes round it (it keeps right: the fountain is on the left)
CITYHALL, TOWER = (117.0, 265.0), (123.0, 330.0)      # the middle of City Hall; its tower stands over the north door, on the axis of Broad Street
FOOT, TOP = (-1267.0, 1644.0), (-1307.0, 1683.0)      # the first step and the last
MUSEUM = (-1365.0, 1737.0)

# [31 Dec 2026, the owner: the houses and the market went on too long] The ride begins 1,019 m further up 9th Street than it did, and Girard Avenue is 950 m shorter: everything before Broad Street stands that much further west than on the map.
EAST = (-960.0, 40.0)
e = lambda x, y, r=0: (x + EAST[0], y + EAST[1], r); exy = lambda la, lo: tuple(np.add(xy(la, lo), EAST))      # a place of the first half of the ride: on the map -> here
BEGIN = (487.9, -1961.2)      # on the map: 9th Street, where the first house stands
# (x, y, radius of the bend there)
CORNERS = [e(*q) for q in [(*BEGIN, 0), (812, -20, 15), (1923, -203, 24), (2033, -214, 20), (2113, 227, 500), (2243, 730, 400), (2316, 893, 300), (2462, 1405, 160), (2500, 1467, 160), (2618, 1610, 22), (2609, 2085, 15), (2452, 2106, 15), (2617, 2783, 15), (2424, 2891, 60), (2178, 2933, 15), (2103, 2462, 160), (2166, 2174, 15)]] + [
           (479, 2390, 500), (-505, 2555, 300), (-966, 2486, 60), (-1092, 2506, 22), (-1097, 2655, 24), (-1904, 2790, 200), (-1990, 2813, 200),
           (-2118, 2834, 40), (-2146, 2932, 42), (-2300, 2915, 60), (-2322, 2872, 34), (-2209, 2689, 200), (-2133, 2500, 150), (-2127, 2440, 120), (-2141, 2350, 80), (-2095, 2238, 70), (-1787, 2181, 400), (-1667, 2147, 220), (-1544, 2077, 260), (-1405, 1947, 60),
           (-957, 1933, 900), (391, 1903, 16), (133, 397, 46), (8, 419, 90)]
# ---- 9th Street is dead straight; the ride is not: between the houses' fronts it swings from side to side, round the trucks and the stalls that stand out. (metres along the street from the first house, metres right of its middle)
MARKET, SQUARE, LASTBULB = 300, (640, 682), 950      # where the market begins, its square, where it ends
SWING = [(0, 0), (318, 0), (342, 1.7), (386, -1.7), (428, 1.6), (452, .1), (484, -2.3), (512, 2.4), (541, -2.5), (570, 2.5), (600, -2.3), (626, .9), (661, 3.6), (692, .3), (716, -2.2), (745, 2.2), (774, -2.2), (803, 1.6), (842, -1.0), (882, .4), (912, 0)]
LAST = [(-905, 1257, 900), (*FOOT, 900)]
TAIL = -0.268      # (so much further that the metres before the steps stay as they were: the line is cut into even pieces)
def _terrace():
    """[31 Dec 2026, the owner: arms up, before the city] past the last step the ride swings out to the left, turns right about and comes to stand over the great steps, its face to City Hall"""
    t = np.array(TOP, float); u = t - FOOT; u /= np.hypot(*u); r = np.array((u[1], -u[0])); P = [(0, 0), (6, 0)] + [(6 + 17 * k, 7.5 * k * k * (3 - 2 * k)) for k in np.linspace(.1, 1, 10)]; q = np.arange(0, 26.01, .25); k = np.minimum(1, np.minimum(q, 26 - q) / 8); a = np.cumsum(k) * math.pi / k.sum(); X, Y = np.cumsum(np.cos(a)) * .25, -np.cumsum(np.sin(a)) * .25      # (into the turn and out of it little by little, as a wheel is turned)
    g = 17.5 / -Y[-1]; P += [(23 + g * x, 7.5 + g * y) for x, y in zip(X[8::8], Y[8::8])]; e = 23 + g * X[-1]; P += [(v, -10) for v in np.arange(e - 3, -2, -5)] + [(-2 - TAIL, -10)]
    return [tuple(t + u * p - r * d) for p, d in P]
LAG = 11.0      # the game's heights come so many metres after their places at the end of the ride (measured in ridden.json)


def _fillet(P):
    o = [P[0][:2]]
    for (ax, ay, _), (bx, by, r), (cx, cy, _) in zip(P, P[1:], P[2:]):
        u = np.array((ax - bx, ay - by), float); v = np.array((cx - bx, cy - by), float); lu, lv = np.hypot(*u), np.hypot(*v); u /= lu; v /= lv; turn = math.pi - math.acos(max(-1, min(1, float(u @ v))))
        if r <= 0 or turn < .004: o.append((bx, by)); continue
        t = min(r * math.tan(turn / 2), lu * .48, lv * .48); r = t / math.tan(turn / 2); a = np.array((bx, by)) + u * t; b = np.array((bx, by)) + v * t; m = u + v; m /= np.hypot(*m); c = np.array((bx, by)) + m * r / math.cos(turn / 2)
        a0 = math.atan2(*(a - c)[::-1]); a1 = math.atan2(*(b - c)[::-1]); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; n = max(2, int(abs(da) * r / 1.5)); o += [tuple(c + r * np.array((math.cos(a0 + da * k / n), math.sin(a0 + da * k / n)))) for k in range(n + 1)]
    return o + [P[-1][:2]]


def _even(P, st):
    P = np.array(P, float); P = P[np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 1e-6]]; D = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.linspace(0, D[-1], round(D[-1] / st) + 1); return np.c_[np.interp(s, D, P[:, 0]), np.interp(s, D, P[:, 1])]


def _line():
    N9 = np.array(CORNERS[1][:2]) - CORNERS[0][:2]; N9 /= np.hypot(*N9); R9 = np.array((N9[1], -N9[0])); O9 = np.array(CORNERS[0][:2])
    fx, fy = SWANN; w = math.radians(312); d = np.array((math.sin(w), math.cos(w))); r = np.array((d[1], -d[0])); c = np.array(SWANN)
    ring = [c + LOGAN_R * (math.sin(a) * r - math.cos(a) * d) for a in np.radians(np.arange(38, 144, 2))]      # round by the right
    a = _fillet(CORNERS + [(*(c - 150 * d), 0)]); p0 = np.array(a[-1]); p1 = np.array(LAST[0][:2]); q0 = c + 150 * d
    ease = lambda p, u, q, v: [tuple((1 - k) ** 3 * p + 3 * (1 - k) ** 2 * k * (p + u) + 3 * (1 - k) * k * k * (q - v) + k ** 3 * q) for k in np.linspace(0, 1, 60)]
    t0 = ring[1] - ring[0]; t0 /= np.hypot(*t0); t1 = ring[-1] - ring[-2]; t1 /= np.hypot(*t1); out = np.array(p1) - q0; out /= np.hypot(*out)
    q = a + ease(p0, 48 * d, ring[0], 42 * t0)[1:] + [tuple(v) for v in ring] + ease(ring[-1], 42 * t1, q0, 48 * out)[1:] + _fillet([(*q0, 0)] + LAST + [(*TOP, 0)])[1:] + _terrace()[1:]
    q = _even(q, 1.0); d9 = (q - O9) @ N9; w9 = gaussian_filter1d(np.interp(np.arange(0, 1300.0), *np.array(SWING, float).T), 7, mode='nearest'); near = (np.abs((q - O9) @ R9) < 1) & (d9 < 1100); q[near] += (np.interp(d9[near], np.arange(0, 1300.0), w9) * 1.12)[:, None] * R9
    q = np.c_[gaussian_filter1d(q[:, 0], 3, mode='nearest'), gaussian_filter1d(q[:, 1], 3, mode='nearest')]; return _even(q, 1.0)


L = _line(); S = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; END = float(S[-1]); N = len(L)
at = lambda m: np.array([np.interp(m, S, L[:, 0]), np.interp(m, S, L[:, 1])])
def way(m): u = at(min(END, m + 2)) - at(max(0, m - 2)); return u / np.hypot(*u)
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.hypot(L[k, 0] - x, L[k, 1] - y))]])
def off(m, right=0, along=0): u = way(m); return at(m) + right * np.array((u[1], -u[0])) + along * u
heading = lambda m: math.degrees(math.atan2(*way(m))) % 360

# ---- places on the line, in this file's metres
_o9 = np.array(CORNERS[0][:2]); _n9 = np.array(CORNERS[1][:2]) - _o9; _n9 /= np.hypot(*_n9); STREET9 = (_o9, _n9)      # 9th Street: its first point, its way
on9 = lambda a, d=0: _o9 + _n9 * a + d * np.array((_n9[1], -_n9[0]))      # a metres along it, d right of its middle -> the map
fe = lambda x, y, *k: find(*e(x, y)[:2], *k)
MORRIS = find(*on9(MARKET)); FITZWATER = find(*on9(LASTBULB)); CHESTNUT = fe(812, -20); HALL6 = find(*exy(39.94924, -75.15076)); FRONT1 = fe(1923, -203); DELAWARE = fe(2033, -214); BFB = fe(2150, 370, DELAWARE); GARDEN = find(*exy(39.96018, -75.13708)); FRANKFORD = fe(2618, 1610)
ELIN = fe(2452, 2106); ELOUT = fe(2617, 2783); AMERICAN = fe(2178, 2933); GIRARD = fe(2166, 2174, AMERICAN); BROAD1 = find(479, 2390); COLLEGE = find(-505, 2555); COLLEGE2 = find(-1097, 2580); BREWERY = find(-2118, 2834); KELLY = find(-2322, 2872); BOATS = find(-2095, 2238); SEDGLEY = find(-1787, 2181) ; FAIRMOUNT = find(-1405, 1947)
CREST = find(-290, 1918, FAIRMOUNT); BROAD2 = find(391, 1903, FAIRMOUNT); HALLIN = find(133, 440, BROAD2); HALLOUT = find(-30, 455, HALLIN); PARKWAY = find(-141, 554, HALLIN); LOGANIN = find(-430, 822, PARKWAY); LOGANOUT = find(-520, 940, PARKWAY); OVAL = find(-1060, 1424, PARKWAY); FIRST = find(*FOOT, PARKWAY); LASTSTEP = find(*TOP, PARKWAY)
RAMP0 = FIRST - 24
MARKS = 'MORRIS FITZWATER CHESTNUT HALL6 FRONT1 DELAWARE BFB GARDEN FRANKFORD ELIN ELOUT AMERICAN GIRARD BROAD1 COLLEGE COLLEGE2 BREWERY KELLY BOATS SEDGLEY FAIRMOUNT CREST BROAD2 HALLIN HALLOUT PARKWAY LOGANIN LOGANOUT OVAL RAMP0 FIRST LASTSTEP'.split()

# a metre of the ride as it was first built (30 Dec 2026) -> the same place now; between two named places in proportion
_WAS = {'FITZWATER': 1971, 'CHESTNUT': 2989, 'HALL6': 3394, 'FRONT1': 4111, 'DELAWARE': 4218, 'BFB': 4810, 'GARDEN': 5610, 'FRANKFORD': 6150, 'ELIN': 6774, 'ELOUT': 7465, 'AMERICAN': 7930, 'GIRARD': 8690, 'BROAD1': 10385, 'COLLEGE': 11382, 'COLLEGE2': 12043, 'BREWERY': 13146, 'KELLY': 13430, 'BOATS': 14115, 'SEDGLEY': 14425, 'FAIRMOUNT': 14880, 'CREST': 15994, 'BROAD2': 16670, 'HALLIN': 18151, 'HALLOUT': 18351, 'PARKWAY': 18499, 'LOGANIN': 18887, 'LOGANOUT': 19073, 'OVAL': 19800, 'RAMP0': 20079, 'LASTSTEP': 20158}
was = lambda m: float(np.interp(m, [1019, *_WAS.values()], [0, *(globals()[n] for n in _WAS)]))

# ---- heights over the sea (0 is the tide in both rivers), by hand from the survey
PLAZA, SUMMIT = 17.3, 25.0
KNOTS = [(0, 8.3), (MORRIS, 8.9), (FITZWATER, 10.3), (was(2400), 10.8), (CHESTNUT, 9.8), (was(3700), 8.0), (FRONT1 - 60, 7.4), (DELAWARE + 40, 3.6), (was(4900), 3.0), (GARDEN, 3.0), (FRANKFORD, 3.8), (ELIN, 4.6), (was(7250), 6.6), (ELOUT, 6.8), (AMERICAN, 9.4), (was(8300), 9.4), (GIRARD, 6.8), (GIRARD + 60, 6.9), (GIRARD + 200, 9.8), (GIRARD + 420, 17.0), (BROAD1 - 60, 25.0), (was(10800), 29.2), (COLLEGE - 60, 32.0), (was(11900), 27.0),
         (was(12500), 29.0), (was(12950), 23.4), (BREWERY - 20, 21.0), (KELLY - 30, 6.4), (KELLY + 90, 5.2), (was(14100), 5.0), (BOATS + 300, 5.4), (SEDGLEY + 60, 7.4), (FAIRMOUNT, 12.6), (was(15450), 21.0), (was(15800), 25.4), (CREST, 27.0), (was(16500), 24.4), (BROAD2, 21.0), (was(17300), 16.6), (was(17800), 13.6), (HALLIN - 60, 12.0), (HALLOUT, 11.4), (LOGANIN, 8.9), (LOGANOUT, 8.7), (OVAL - 330, 9.4), (OVAL - 120, 12.0)]
def _ele():
    k = KNOTS + [(RAMP0 - 90, PLAZA - .5), (RAMP0 - 30, PLAZA), (RAMP0, PLAZA)]; m, h = np.array(k, float).T; assert np.all(np.diff(m) > 0), [(i, k[i]) for i in np.flatnonzero(np.diff(m) <= 0)]
    e = gaussian_filter1d(np.interp(S, m, h), 22, mode='nearest'); e[S > RAMP0 - 60] = np.minimum(e[S > RAMP0 - 60], PLAZA); e = gaussian_filter1d(e, 4, mode='nearest')
    r0 = RAMP0 - LAG; span = LASTSTEP + 1 - RAMP0; ease = 13.0; g = (SUMMIT - PLAZA) / (span - ease); t = np.clip(S - r0, 0, span); f = np.interp(t, [0, ease, span - ease, span], [0, g, g, 0]); return e + np.r_[0, np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(S))]
ELE = _ele(); height = lambda m: float(np.interp(m, S, ELE))
km = lambda m: round(m * RIDE / 1000, 2)

# ---- the sun, 28 February, at 39.96 N 75.17 W: tied to the ride, not to a clock. (ride metre, azimuth, height)
def sun(m):
    k = [(0, 88, -12), (FITZWATER, 91, -9), (DELAWARE, 94, -6), (ELIN, 96, -4), (GIRARD, 97, -2.6), (BREWERY, 98, -.8), (FAIRMOUNT, 97, .9), (CREST, 97, 3.2), (BROAD2, 99, 4.2), (HALLIN, 103, 5.4), (END, 107, 7.4)]; a, b, c = np.array(k, float).T; return float(np.interp(m, a, b)), float(np.interp(m, a, c))


def write():
    """the road into routes/catalog.json, as text: nothing else in that file is touched"""
    f = os.path.join(ROOT, 'routes/catalog.json'); T = open(f).read(); pts = L[::3] if np.hypot(*(L[-1] - L[::3][-1])) < 1 else np.r_[L[::3], L[-1:]]
    e = {'id': 'philadelphia', 'name': 'Philadelphia', 'park': 'South 9th Street → the market → Independence Hall → Delaware Avenue → under the elevated railway → Girard Avenue → the Schuylkill → Fairmount Avenue → Broad Street → the Parkway → the museum steps, Philadelphia, United States', 'file': 'routes/parks/philadelphia.gpx', 'outAndBack': False, 'oneWay': True, 'expectedKm': [17.8, 18.8], 'eleSmoothM': 10,
         'routing': {'profile': 'fastbike', 'expect_km': [17.8, 18.8], 'keepLoops': True, 'waypoints': [[round(v, 6) for v in ll(*L[0])], [round(v, 6) for v in ll(*L[-1])]], 'profile_opts': {}, 'jogDeg': 100, 'pois': {}, 'legs': [{'by': 'line', 'waypoints': [[round(v, 6) for v in ll(*p)] for p in pts]}], 'ele_line': [[i * 10, round(height(i * 10 / RIDE), 2)] for i in range(int(END * RIDE / 10) + 2)]}, 'scene': 'routes/scenes/philadelphia.json'}
    t = '  ' + json.dumps(e, separators=(',', ':'), ensure_ascii=False); T = '\n'.join(q for q in T.split('\n') if not q.startswith('  {"id":"philadelphia"')); k = T.index('  {"id":"chicago"'); T = T[:k] + t + ',\n' + T[k:]; json.loads(T); open(f, 'w').write(T); print('wrote the road', len(pts), 'points')


if __name__ == '__main__':
    G = globals(); print('ride', km(END), 'km'); print('  '.join(f'{n} {km(G[n])}' for n in MARKS))
    g = np.gradient(ELE, S); up = np.maximum(0, np.diff(ELE)).sum(); print('climbing', round(up), 'm; steepest', [(km(S[i]), round(g[i] * 100, 1)) for i in (g[S < RAMP0].argmax(), g.argmin(), g.argmax())], 'ramp rise', round(height(END) - height(RAMP0), 2))
    h = np.unwrap(np.arctan2(*np.gradient(L, axis=0).T)); c = np.abs(np.gradient(h, S)); print('tight bends', [(km(S[i]), round(1 / c[i], 1)) for i in range(N) if c[i] > 1 / 24 and c[i] == c[max(0, i - 15):i + 16].max()])
    for i in range(0, N, 4):
        d = np.hypot(*(L - L[i]).T); d[max(0, i - 160):i + 161] = 1e9; j = int(d.argmin())
        if d[j] < 12 and i < j: print('  meets itself', km(S[i]), km(S[j]), ELE[i].round(1), ELE[j].round(1))
    print('headings', {n: round(heading(G[n] + 60)) for n in MARKS[:-1]})
    if 'write' in sys.argv: write()

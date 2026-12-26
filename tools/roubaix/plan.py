#!/usr/bin/env python3
"""[roubaix treatment, 25 Dec 2026] The ground plan of an invented day to Roubaix: the ridden line, its heights, the lands beside it. Metres east (x) and north (y) of the middle of the velodrome.
(owner, 25 Dec: "You may reinvent freely … on a road you may redraw"; the names of the sectors are real places)
Straight pieces joined by true arcs, worked out backwards from the velodrome's gate; then one whole lap of the track, the finish line just short of where the gate's road came in.
  python3 tools/roubaix/plan.py            lengths, bends, climbing
  python3 tools/roubaix/plan.py write      the road into routes/catalog.json (routing by "line", heights by "ele_line")"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 50.678, 3.2054; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0)); RIDE = 6371008.8 / R      # (the app counts the ride's metres on the smaller earth)
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)
xy = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)
H = lambda deg: np.array((math.sin(math.radians(deg)), math.cos(math.radians(deg))))

# ---- the track: 500 m round where it is ridden, two straights north and south, ridden with the left hand inside; the home straight is the east one, ridden north into the bend
RB, LS = 41.0, (500 - 2 * math.pi * 41.0) / 2      # the bends' radius, a straight's length
TRACK_Y = 25.6                                      # its height over the sea: the plain round Roubaix
LINE_Y = -LS / 2 + 88                               # the finish line, up the home straight; the gate's road is on the track 46 m before it: over the line, the bell, one whole lap
GATE_DEG, GATE_R = 322, 46                          # how the gate's road comes in: its heading, the bend on to the track
def track(m, out=0):
    """a place m metres round the track from the south end of the home straight, `out` metres outside the ridden line → (x, y), heading"""
    m = m % (2 * LS + 2 * math.pi * RB); r = RB + out; b = math.pi * RB
    if m < LS: return np.array((r, -LS / 2 + m)), 0.0
    m -= LS
    if m < b: a = m / RB; return np.array((r * math.cos(a), LS / 2 + r * math.sin(a))), -math.degrees(a)
    m -= b
    if m < LS: return np.array((-r, LS / 2 - m)), 180.0
    m -= LS; a = m / RB; return np.array((-r * math.cos(a), -LS / 2 - r * math.sin(a))), 180 - math.degrees(a)

# ---- the way there: heading (degrees from north), metres to the next corner, the radius of the bend there
LEGS = [
    # the pit town: Wallers-Arenberg
    (18, 520, 60), (352, 640, 60), (28, 560, 70), (4, 420, 90),
    # under the slag heaps: the sector of Haveluy
    (336, 900, 120), (8, 820, 90),
    # the forest: the Trouée d'Arenberg, dead straight
    (344, 3060, 260),
    # the open fields: Mons-en-Pévèle, corners between the plots
    (12, 820, 90), (328, 1150, 160), (296, 760, 70), (350, 820, 90), (318, 640, 80),
    # the village: Camphin-en-Pévèle
    (346, 760, 60), (322, 520, 60), (352, 760, 90),
    # the crossroads: the Carrefour de l'Arbre, two sharp farm corners
    (300, 760, 24), (24, 620, 26), (322, 920, 110),
    # gold and dust: the sector of Hem
    (296, 1040, 120), (336, 1180, 90),
    # the canal and the mills
    (304, 760, 80), (326, 1060, 60), (8, 760, 70),
    # into Roubaix: the boulevard, straight at the gate
    (346, 640, 120), (GATE_DEG, 760, 0),
]
MEET = np.array((RB, LINE_Y - 46.0))      # where the gate's road has come round on to the track


def _bend(p, h0, h1, r, step=1.0):      # an arc from p, heading h0 to h1
    d = (h1 - h0 + 180) % 360 - 180; n = max(2, int(math.radians(abs(d)) * r / step)); s = math.copysign(1, d); c = p + r * s * np.array((H(h0)[1], -H(h0)[0])); out = []
    for i in range(1, n + 1): h = h0 + d * i / n; out.append(c - r * s * np.array((H(h)[1], -H(h)[0])))
    return out
def _raw():
    P, p = [np.zeros(2)], np.zeros(2); cut = 0
    for (h, L, r), nx in zip(LEGS, LEGS[1:] + [None]):
        t = r * math.tan(math.radians(abs((nx[0] - h + 180) % 360 - 180)) / 2) if nx else 0; p = p + H(h) * (L - cut - t); P.append(p); cut = t
        if nx: P += _bend(p, h, nx[0], r); p = P[-1]
    P += _bend(p, GATE_DEG, 360, GATE_R); P = np.array(P); P += MEET - P[-1]; a = LINE_Y - 46 + LS / 2; n = int(46 + 500 + 48); return np.r_[P, [track(a + m)[0] for m in range(1, n + 1)]]
def even(P, step=2.0):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = np.r_[True, np.diff(d) > 1e-6]; s = np.arange(0, d[-1], step); return np.c_[np.interp(s, d[k], P[k, 0]), np.interp(s, d[k], P[k, 1])], s
def soft(L, m=16):      # (soft joins: a rider doesn't turn from straight to round in one stroke)
    k = int(m / 2); w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); q = np.pad(L, ((k, k), (0, 0)), mode='reflect', reflect_type='odd'); return np.c_[np.convolve(q[:, 0], w, 'valid'), np.convolve(q[:, 1], w, 'valid')]
L, S = even(soft(even(_raw())[0])); END = float(S[-1])
at = lambda m: np.array([np.interp(m, S, L[:, 0]), np.interp(m, S, L[:, 1])])
def way(m): a, b = at(max(0, m - 2)), at(min(END, m + 2)); u = b - a; return u / np.hypot(*u)
def off(m, right=0, along=0): u = way(m); return at(m) + right * np.array((u[1], -u[0])) + along * u
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
FIN = find(RB, LINE_Y, END - 120); IN = find(*MEET, END - 640, END - 530)      # IN: on to the track
_c = np.cumsum([0] + [q[1] for q in LEGS])


def leg(i): return find(*(_CORNER[i]))      # the metre of a corner
def _corners():
    p = np.zeros(2); C = [p]
    for h, d, r in LEGS: p = p + H(h) * d; C.append(p)
    C = np.array(C); q = _raw(); return C + (q[0] - C[0])
_CORNER = _corners(); C = [leg(i) for i in range(len(LEGS) + 1)]
# the chapters: name → from, to (metres of the plan)
CH = {'pit': (0, C[4]), 'heaps': (C[4], C[6]), 'forest': (C[6], C[7]), 'fields': (C[7], C[12]), 'village': (C[12], C[15]), 'cross': (C[15], C[18]), 'gold': (C[18], C[20]), 'canal': (C[20], C[23]), 'town': (C[23], IN - 60), 'track': (IN - 60, END)}
# the cobbled sectors
SECT = {'haveluy': (C[4] + 120, C[6] - 260), 'arenberg': (C[6] + 330, C[7] - 330), 'mons': (C[8] - 250, C[11] - 60), 'arbre': (C[15] + 60, C[18] - 90), 'hem': (C[18] + 260, C[20] - 240)}
CANAL_M = C[22] + 300      # where the road crosses the canal


# ---- heights: a long gentle swell, a hump of a bridge over the canal
KNOTS = [(0, 34), (900, 36), (1900, 33), (C[5], 40), (C[6], 36), (C[6] + 1100, 30), (C[7] - 300, 37), (C[8], 44), (C[9] - 200, 39), (C[10], 47), (C[11] - 200, 42), (C[12] + 200, 46), (C[13] + 200, 41), (C[15] - 100, 38), (C[16], 41), (C[17] + 200, 36), (C[18] + 100, 34), (C[19] - 200, 39), (C[20], 30), (C[21], 25.4), (CANAL_M - 150, 25), (CANAL_M + 160, 25), (C[24], 28.5), (IN - 260, 27), (IN - 90, TRACK_Y), (END + 50, TRACK_Y)]
_m = np.arange(-400, END + 400, 2.0); _h = np.interp(_m, *np.array(KNOTS).T); _w = np.hanning(181); _w /= _w.sum(); _s = np.convolve(np.pad(_h, 90, mode='edge'), _w, 'valid'); _k = np.clip((IN - 70 - _m) / 60, 0, 1); _s = _s * _k + TRACK_Y * (1 - _k)
_d = np.abs(_m - CANAL_M); _b = np.where(_d < 14, 1, np.clip(1 - (_d - 14) / 92, 0, 1)); _b = np.convolve(np.pad(_b, 14, mode='edge'), np.hanning(29) / np.hanning(29).sum(), 'valid'); BRIDGE = 4.6; _s = _s + BRIDGE * _b
def height(m): return float(np.interp(m, _m, _s))

def rode(m):
    """the road's own height in the running game (line.sh), 0 its asphalt: what lies on it asks this"""
    global _rode
    if _rode is None: f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'line.json'); _rode = np.array(json.load(open(f))) if os.path.exists(f) else np.array([height(i * 5 / RIDE) + .12 for i in range(4437)])
    return float(np.interp(m * RIDE, np.arange(len(_rode)) * 5.0, _rode))
_rode = None
from scipy.spatial import cKDTree
ROADT = cKDTree(L)
GATE_M = IN - 56.0      # the gatehouse (arena.gate_at)


def write():
    """the road into routes/catalog.json, as text: nothing else in that file is touched"""
    f = os.path.join(ROOT, 'routes/catalog.json'); T = open(f).read(); D = json.loads(T); i = next(k for k, q in enumerate(D) if q['id'] == 'roubaix'); e = D[i]
    pts = np.r_[L[::3], L[-1:]] if np.hypot(*(L[-1] - L[::3][-1])) > 1 else L[::3]
    e['park'] = 'Wallers \u2192 Trou\u00e9e d\u2019Arenberg \u2192 Mons-en-P\u00e9v\u00e8le \u2192 Carrefour de l\u2019Arbre \u2192 Hem \u2192 Roubaix velodrome, Nord, France'; e['expectedKm'] = [21, 25]
    e['routing'] = {'profile': 'fastbike', 'expect_km': [21, 25], 'keepLoops': True, 'waypoints': [[round(v, 6) for v in ll(*L[0])], [round(v, 6) for v in ll(*L[-1])]], 'profile_opts': {}, 'jogDeg': 90, 'pois': {}, 'legs': [{'by': 'line', 'waypoints': [[round(v, 6) for v in ll(*p)] for p in pts]}],
                    'ele_line': [[k * 10, round(height(k * 10 / RIDE), 2)] for k in range(int(END * RIDE / 10) + 2)]}
    a = T.rfind('{', 0, T.find('"roubaix"')); q = json.JSONDecoder().raw_decode(T[a:]); assert q[0]['id'] == 'roubaix'
    open(f, 'w').write(T[:a] + json.dumps(e, separators=(',', ':'), ensure_ascii=False) + T[a + q[1]:]); D2 = json.load(open(f)); assert len(D2) == len(D) and all(x == y for x, y in zip(D, D2)); print('written')


if __name__ == '__main__':
    print('length', round(END), 'line', round(FIN), 'on to the track', round(IN), 'start', [round(v) for v in L[0]])
    h = np.unwrap(np.arctan2(*(np.gradient(L, axis=0).T[::-1]))); c = np.abs(np.gradient(h)) / 2; print('tightest', [(int(S[i]), round(1 / c[i])) for i in range(5, len(S) - 5) if c[i] > 1 / 60 and c[i] == c[max(0, i - 20):i + 20].max()][:12])
    for n, (a, b) in CH.items(): print(f'  {n:8s} {a:7.0f} {b:7.0f}  {b - a:5.0f}')
    for n, (a, b) in SECT.items(): print(f'  sector {n:9s} {a:7.0f} {b:7.0f}  {b - a:5.0f}')
    print('canal', round(CANAL_M), 'corners', [round(v) for v in C]); q = [height(m) for m in np.arange(0, END, 5)]; print('climb', round(sum(max(0, b - a) for a, b in zip(q, q[1:]))), 'steepest', round(max(abs(b - a) for a, b in zip(q, q[1:])) / 5 * 100, 1), '%')
    if 'write' in sys.argv: write()

"""[kyoto treatment, 25 Dec 2026] The ground plan of an old Kyoto on one evening in cherry week: the ridden line, its heights, its waters. The great sights stand about where they stand in life; the streets between them are invented.
(owner, 25 Dec: "Old Kyoto only" · "Shorten to about 16 km" · the sun sets at Gion · lanterns and moon, fires on the hills and fireworks at the finish) All in metres east (x) and north (y) of Fushimi Inari's station.
  python3 tools/kyoto/plan.py             lengths, bends, grades, how near two legs come to each other
  python3 tools/kyoto/plan.py write       the road into routes/catalog.json (routing by "line", heights by "ele_line")
Method: tools/venice/plan.py (straight pieces joined by true arcs)."""
import json, math, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 34.96745, 135.77055; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0))
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)
xy = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)

# ---- the river at Arashiyama has its own axes: u down the stream (compass 65°), v to its north bank; the timber bridge goes over at u 0
UB = 65.0; BO = np.array((-4020.0, 4255.0)); UU = np.array((math.sin(math.radians(UB)), math.cos(math.radians(UB)))); VV = np.array((-UU[1], UU[0]))
river = lambda u, v: tuple(BO + UU * u + VV * v)
uv = lambda x, y: (float((np.array((x, y)) - BO) @ UU), float((np.array((x, y)) - BO) @ VV))

# x, y, radius of the bend there
P = [(0, 0, 0), (0, 290, 260), (92, 540, 240), (92, 740, 150), (30, 920, 170), (44, 1120, 150),                         # the gates; the market lane
     (216, 1300, 110), (226, 1760, 130), (376, 1960, 110),                                                              # the long hall
     (384, 2100, 150), (494, 2700, 26), (396, 2793, 40),                                                                # the pagoda lane, dead straight; its bend at the pagoda's foot
     (444, 3200, 24), (764, 3285, 50), (824, 3410, 90),                                                                 # Gion; the willow canal
     (844, 4060, 24), (1104, 4072, 50), (1165, 4210, 110), (1225, 4420, 150), (1135, 4690, 150), (1195, 4930, 120), (1140, 5110, 60),      # the great torii; the canal path
     (1000, 5190, 60), (360, 5255, 26), (328, 4995, 22),                                                                # the lantern market, the bank of the Kamo
     (-660, 5050, 28), (-770, 5560, 90), (-890, 5740, 100),                                                             # its bridge, the palace wall, the weavers' street
     (-1230, 5870, 150), (-1500, 6110, 130), (-1590, 6330, 60),                                                         # up through the tea gardens
     (-2000, 6346, 24), (-2008, 6076, 80), (-2210, 5930, 120), (-2520, 5920, 200), (-2760, 5830, 200), (-3100, 5780, 150),      # the golden pavilion; the temple road
     (-3290, 5620, 100), (-3300, 5230, 75), (-3180, 5110, 80), (-2790, 5160, 52), (-2776, 4990, 52), (-3260, 4930, 160), (-3520, 4830, 200),      # down to the pond, along it towards the moon, back among the farms
     (-3790, 4690, 240), (-4060, 4680, 240), (-4330, 4540, 110)]                                                        # the bamboo
P += [(*river(-452, 118), 60), (*river(-430, 15), 34), (*river(0, 13), 20), (*river(0, -178), 20), (*river(-392, -181), 23), (*river(-392, -227), 23), (*river(-96, -227), 0)]      # the bank, the bridge, the far bank, the last straight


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
def even(P, step=2.0):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, d[-1], step); return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], s
def soft(L, m=9):      # (a rider doesn't turn from straight to round in one stroke)
    k = int(m / 2); w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); q = np.pad(L, ((k, k), (0, 0)), mode='reflect', reflect_type='odd'); return np.c_[np.convolve(q[:, 0], w, 'valid'), np.convolve(q[:, 1], w, 'valid')]
L, S = even(arcs(P)); L, S = even(soft(soft(L))); END = float(S[-1])
_W = np.gradient(L, axis=0); _W /= np.hypot(*_W.T)[:, None]
def at(m): return np.array([np.interp(m, S, L[:, 0]), np.interp(m, S, L[:, 1])])
def way(m): a, b = at(max(0, m - 2)), at(min(END, m + 2)); u = b - a; return u / np.hypot(*u)
def off(m, right=0, along=0): u = way(m); return at(m) + right * np.array((u[1], -u[0])) + along * u
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
def head(m): u = way(m); return math.degrees(math.atan2(u[0], u[1])) % 360

# ---- where the chapters lie (metres of this file)
GATES = (100, 536); MARKET0 = (610, 1150); HALL = (find(218, 1400), find(224, 1650)); LANE = (find(390, 2135), find(489, 2672)); BENDP = find(494, 2700); GION = (find(396, 2806, 2500, 4500), find(442, 3183, 2500, 4500)); SHIRA = (find(464, 3207), find(744, 3280))
HEIAN = (find(828, 3500), find(843, 4042)); TORII = find(834, 3740); PATH = (find(1130, 4120), find(1165, 5050)); NIGHT = (find(975, 5194), find(400, 5250)); BANK = (find(355, 5222), find(331, 5025)); KAMO = find(258, 4999); PALACE = (find(50, 5012), find(-636, 5048)); WEAVE = (find(-664, 5073), find(-764, 5540))
TEA = (find(-890, 5740), find(-1578, 6300)); KIN0 = find(-1615, 6331); KINB = find(-2000, 6346); KIN1 = find(-2008, 6120); CEDAR = (find(-2190, 5945), find(-2560, 5905)); STONE = find(-2500, 5915); NINNA = find(-2900, 5809); CHERRY = (find(-2950, 5803), find(-3270, 5640))
POND = (find(-3170, 5111), find(-2830, 5155)); FARMS = (find(-2830, 4983, POND[1]), find(-3700, 4737)); BAMBOO = (find(-3780, 4695), find(-4290, 4560)); END_U = lambda u, v: find(*river(u, v), 12500)
QUAY = (END_U(-405, 14), END_U(-26, 13)); TOGE = END_U(0, -84); FARB = (END_U(-25, -179), END_U(-372, -181)); LAST = (END_U(-352, -227), END)
FIN = END - 74      # the line

# ---- the road's height: [metre, height]; the waters' levels
W_KAMO, W_KIN, W_POND, W_OI, W_SHIRA, W_PATH = 41.6, 90.1, 60.4, 45.0, 49.3, 57.2
_H = [(0, 40), (90, 40.3), (320, 48), (520, 56), (610, 57), (830, 50), (1080, 44.8), (1300, 44), (HALL[1], 44.4), (LANE[0] - 60, 45.4), (LANE[0], 46.2), (BENDP, 61), (BENDP + 100, 61.4), (GION[1], 52), (SHIRA[0] + 10, 51.4), (SHIRA[1], 51.6), (HEIAN[0], 51.8), (HEIAN[1], 52.4), (PATH[0], 57.6), (PATH[0] + 60, 59.2), (PATH[1], 59.6), (NIGHT[0], 58.6), (NIGHT[1], 47.8), (BANK[0], 46.6), (BANK[1], 46.2), (KAMO - 60, 46.6), (KAMO, 48.4), (KAMO + 70, 46.8), (PALACE[0], 46.8), (PALACE[1], 48.6),
      (WEAVE[0], 48.9), (WEAVE[1], 54), (TEA[0], 58), (find(-1230, 5870), 71), (find(-1500, 6110), 87), (TEA[1], 92.6), (KIN0, 93.2), (KINB, 92.2), (KIN1, 92.0), (CEDAR[0], 95), (CEDAR[1], 98), (NINNA, 92), (CHERRY[1], 82), (find(-3300, 5260), 63.6), (POND[0], 62.2), (POND[1], 62.0), (FARMS[0], 62.4), (FARMS[1], 60), (BAMBOO[0], 60.6), (find(-4060, 4680), 69.5), (BAMBOO[1], 67.5), (END_U(-452, 118), 52.8), (QUAY[0], 48.2), (QUAY[1] - 20, 48.0), (TOGE - 78, 48.2), (TOGE, 50.6), (TOGE + 78, 48.4), (FARB[0], 48.2), (FARB[1] - 40, 48.6), (END_U(-392, -204), 51.6), (LAST[0], 53.8), (LAST[0] + 80, 55.0), (END + 1, 55.4)]
_f = PchipInterpolator(*zip(*sorted(_H))); _hs = np.arange(-100, END + 101, 2.0); _hv = _f(np.clip(_hs, 0, END)); _w = np.hanning(33)[1:-1]; _hv = np.convolve(np.pad(_hv, 15, mode='edge'), _w / _w.sum(), 'valid')
def height(m): return float(np.interp(m, _hs, _hv))
# ---- the bridges
BR = [dict(name='Kamo-Ōhashi', kind='stone', m=round(KAMO - 2, 1), half=54), dict(name='Togetsukyō', kind='timber', m=round(TOGE - 2, 1), half=85)]


def write():
    """the road into routes/catalog.json, as text: nothing else in that file is touched"""
    f = os.path.join(ROOT, 'routes/catalog.json'); T = open(f).read(); pts = np.r_[L[::3], L[-1:]] if np.hypot(*(L[-1] - L[::3][-1])) > 1 else L[::3]; K = 6371008.8 / R      # (the road file counts its metres on the smaller earth)
    old = next(q for q in json.loads(T) if q['id'] == 'kyoto') if T.lstrip()[0] == '[' else next(q for q in json.loads(T)['routes'] if q['id'] == 'kyoto'); q6 = lambda p: [round(v, 6) for v in ll(*p)]
    e = {**{k: v for k, v in old.items() if k not in ('routing',)}, 'park': 'Fushimi Inari → Gion → Kinkaku-ji → Arashiyama, Kyoto, Japan', 'expectedKm': [15.4, 16.8], 'eleSmoothM': 14}
    e['routing'] = {'profile': 'fastbike', 'expect_km': [15.4, 16.8], 'keepLoops': True, 'waypoints': [q6(L[0]), q6(L[-1])], 'profile_opts': {}, 'jogDeg': 90, 'pois': {}, 'legs': [{'by': 'line', 'waypoints': [q6(p) for p in pts]}], 'ele_line': [[i * 10, round(height(i * 10 / K), 2)] for i in range(int(END * K / 10) + 2)]}
    sc = e.pop('scene'); e['scene'] = sc; a = T.rindex('\n  {', 0, T.index('"id": "kyoto"') if '"id": "kyoto"' in T else T.index('"id":"kyoto"')); d, i = 0, T.index('{', a); st = i; instr = False
    while True:
        c = T[i]
        if instr: i += 2 if c == '\\' else 1; instr = c != '"' ; continue
        if c == '"': instr = True
        elif c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: break
        i += 1
    T = T[:st] + json.dumps(e, separators=(',', ':'), ensure_ascii=False) + T[i + 1:]; json.loads(T); open(f, 'w').write(T); print('written')


if __name__ == '__main__':
    print('length', round(END)); h = np.unwrap(np.arctan2(*(np.gradient(L, axis=0).T[::-1]))); c = np.abs(np.gradient(h)) / 2; print('tightest', [(int(S[i]), round(1 / c[i])) for i in range(5, len(S) - 5) if c[i] > 1 / 34 and c[i] == c[max(0, i - 20):i + 20].max()])
    for n in 'GATES MARKET0 HALL LANE BENDP GION SHIRA HEIAN TORII PATH NIGHT BANK KAMO PALACE WEAVE TEA KIN0 KINB KIN1 CEDAR STONE NINNA CHERRY POND FARMS BAMBOO QUAY TOGE FARB LAST FIN'.split(): v = globals()[n]; print(f'{n:8s}', [round(q) for q in v] if isinstance(v, tuple) else round(v), 'head', round(head(v[0] if isinstance(v, tuple) else v)))
    g = [(m, (height(m + 10) - height(m - 10)) / 20 * 100) for m in range(10, int(END) - 10, 20)]; print('steepest', max(g, key=lambda q: q[1]), min(g, key=lambda q: q[1])); q = [height(m) for m in range(0, int(END), 10)]; print('climb', round(sum(max(0, b - a) for a, b in zip(q, q[1:]))), 'down', round(sum(max(0, a - b) for a, b in zip(q, q[1:]))))
    Q = L[::4]; T_ = S[::4]; D = np.hypot(Q[:, None, 0] - Q[None, :, 0], Q[:, None, 1] - Q[None, :, 1]); D[np.abs(T_[:, None] - T_[None]) < 170] = 1e9; q = D.min(1); run = None
    for i, v in enumerate(q):
        if v < 70 and run is None: run = i
        if (v >= 70 or i == len(q) - 1) and run is not None: print(f'two legs near: {T_[run]:.0f}-{T_[i]:.0f}, nearest {q[run:i].min():.0f} m'); run = None
    if 'write' in sys.argv: write()

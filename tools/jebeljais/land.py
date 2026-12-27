"""The open land: the stream and its green strip, cut rock and fallen blocks in the colours of each part of the climb, goats and camels, what grows."""
import json
import numpy as np
from . import plan as P, way as W
#        up to the metre: the colours of cut rock, height of its beds, which blocks lie at its foot
PARTS = ((9000, ('#8b867d', '#a59d8f'), 1.9, 'hasa'), (13500, ('#9c8058', '#ba9d74'), 1.3, 'ochre'), (17400, ('#998c79', '#bcae96'), 2.4, 'hasa'), (20700, ('#8f7a5e', '#ab9675'), 1.6, 'ochre'), (23400, ('#6f675f', '#8b7f73'), 2.8, 'hasa'), (99999, ('#a0957f', '#c0b59e'), 1.2, 'hasa'))
def part(m): return next(q for q in PARTS if m < q[0])


def apply(S, api):
    R, row, it = api['R'], api['row'], api['it']
    S.pop('relief', None); S.pop('sites', None); S['kits'] = ['models/jebeljais/place.json']; S['keepClear'] = True; S['places'].update(none=[[25.92, 56.137, 60000]], lanes=False); S['homes'] = {'set': 'hajar', 'map': False, 'seed': 61}
    S['streams'] = [{'name': n, 'path': [W.ll7(q[0], q[1]) for q in r[::-1]], 'widthM': w, 'minRoadM': 0, 'roadKeepM': 11, 'belowRoadM': 1, 'bedM': .5, 'color': '#477a70', 'bank': False, 'beck': b} for n, r, w, b in zip(('Wadi Bih', 'Wadi Jib'), P.rivers(), (7.6, 6.4), (.22, .5))]
    # ---- rock cut by the road
    S['rockCuts'] = [{'fromM': a, 'toM': b, 'side': s, 'footM': 7.2, 'maxM': (7, 10, 8, 12, 6)[k % 5], 'minM': 1.4, 'backM': 8, 'bedM': part(a)[2], 'jointM': (9, 13, 7)[k % 3], 'deepM': .8, 'color': part(a)[1][0], 'color2': part(a)[1][1], 'wet': 0, 'phone': .12, 'seed': k, **({'plain': True} if not k else {})} for k, (a, b, s) in enumerate(P.CUTS)]
    flat = lambda m, s, e=8: any(a - e < m < b + e and q == s for a, b, q, *_ in P.BENCHES)
    foot = lambda a, b, s, lat, big=.75: [R.random() < .6 and it(f'{part(m)[3]}{R.randrange(3)}', m + R.uniform(-6, 6), s, lat(m) + R.uniform(-.2, .7), scale=round(R.uniform(.3, big), 2), rot=R.randrange(360), up=-.12) for m in np.arange(a, b, 15)]
    for a, b, s in P.CUTS: foot(a, b, s, lambda m: 6.6)
    for n, s, kd, t in P.WALLS: foot(t[1][0], t[-2][0], s, lambda m: float(P.side(m, t, 1)) - 1.5, 1.0)
    # great blocks that came down: thick at the balcony, a few everywhere on the mountain's side
    for m in np.arange(13800, 17300, 34):
        s = W.uphill(m); g_ = 1 if s == 'right' else -1; flat(m, s) or (lambda h: max(h) - min(h) > 3.4)([W.beside(m + a_, l_ * g_) + W.ele(m + a_) for a_ in (-7, 0, 7) for l_ in (11, 17)]) or any(a - 12 < m < b + 12 and q == s for a, b, q in P.CUTS) or any(t[0][0] < m < t[-1][0] and q == s for _, q, _, t in P.WALLS) or R.random() < .78 and S['place'].append(api['put'](f"jais_grigia{R.choice('abe')}_vrachosbeds", int(m), s, round(R.uniform(11.5, 21), 1), rot=R.randrange(360), scale=round(R.uniform(.24, .52), 2), clearM=2, unlessBuilt=0))
    for m in np.arange(5500, 25800, 88):
        s = W.uphill(m); flat(m, s) or 13800 < m < 17300 or R.random() < .5 and it(f'{part(m)[3]}{R.randrange(3)}', m, s, R.uniform(9, 20), scale=round(R.uniform(.6, 1.2), 2), rot=R.randrange(360), up=-.3)
    for m, s in ((14330, 'right'), (17060, 'left')): W.beside(m, 16 * (1 if s == 'right' else -1)) < 3.5 and S['place'].append(api['put']('jais_grigiab_vrachosbeds', m, s, 13, rot=20, scale=.6, clearM=2, unlessBuilt=0))
    # beds of limestone that break out of the mountain's side, and on the valley's slopes
    near_ = lambda m, s: flat(m, s, 16) or any(a - 24 < m < b + 24 and q == s for a, b, q in P.CUTS) or any(t[0][0] - 10 < m < t[-1][0] + 10 and q == s for _, q, _, t in P.WALLS)
    for m in range(280, 26050, 52):
        s = W.uphill(m)
        if near_(m, s) or min(abs(m - t) for t in W.TIPS) < 45: continue
        for _ in range(14):      # (where the hill lets one sit: level along its length, clear of every other leg)
            k, c, lat = R.choice('abd'), round(R.uniform(.8, 1.45), 2), round(R.uniform(15, 27), 1); half = {'a': 8.5, 'b': 12.5, 'd': 14.5}[k] * c; sg = 1 if s == 'right' else -1; h = [W.beside(m + q, sg * lat) + W.ele(m + q) for q in (-half, -half / 2, 0, half / 2, half)]; far_ = min(float(W.near(*W.pos(m + q, sg * lat))[0]) for q in (-half, 0, half))
            f = [W.beside(m + q, sg * (lat - 5.5 * c)) + W.ele(m + q) for q in (-half, 0, half)]
            if max(h) - min(h) < 1.9 and min(f) > h[2] - 2.6 and far_ > lat - 1.5 and not (10650 < m < 10800) and not (20480 < m < 20540) and m < 25800: S['place'].append(api['put'](f"jais_{'ocra' if part(m)[3] == 'ochre' else 'grigia'}{k}_vrachosbeds", m, s, lat, scale=c, clearM=4, unlessBuilt=0)); break
    S['placeReachM'] = {f'jais_{t}{k}_vrachosbeds': 1600 for t in ('grigia', 'ocra') for k in 'abde'}
    # stones along the water
    for r in P.rivers():
        mm = W.near(r[:, 0], r[:, 1])[1]
        for k in range(0, len(r) - 1, 2):
            x, y, half, lev = r[k]; t = r[k + 1, :2] - r[k, :2]; n = np.array([t[1], -t[0]]) / (np.hypot(*t) or 1); e = R.choice((-1, 1)) * (half + R.uniform(-.6, 3.4)); X, Y = x + n[0] * e, y + n[1] * e
            if R.random() < .7 and float(W.near(X, Y)[0]) > 9: it(f'hasa{R.randrange(3)}', mm[k], 'right', 30, ll=W.ll7(X, Y), yaw=R.randrange(360), scale=round(R.uniform(.3, 1.2), 2), up=-.22)
    # ---- what grows: palms and ghaf by the water, acacias on the gravel; above the first bends a thorn here and there
    PALM, GHAF, THORN = ('dattier0', 'dattier1'), ('genevrier0', 'genevrier1'), ('tamaris0', 'tamaris1'); q = lambda m: float(np.interp(m, [z[0] for z in P.LOWER], [z[1] for z in P.LOWER])); T = S['treeRows'] = []
    for a, b in ((60, 420), (470, 900), (980, 1380), (1460, 1860), (1900, 2200)):
        l = q((a + b) / 2); T += [row(a, b, round(l + 9, 1), 'right', PALM, 11, scale=.95, gap=.2), row(a + 20, b, round(l + 18, 1), 'right', GHAF, 23, scale=1.0, gap=.25), row(a + 30, b - 20, round(max(9.2, l - 10.5), 1), 'right', PALM, 27, scale=.8, gap=.3)]
    for a, b in ((340, 425), (770, 920), (1050, 1170), (1570, 1670), (2060, 2125)): T += [row(a, b, 11, 'left', GHAF, 26, scale=.95, gap=.2), row(a + 8, b, 21, 'left', THORN, 30, scale=1.05, gap=.2)]
    T += [row(4060, 4600, 31, 'right', PALM, 13, scale=.95, gap=.2), row(4240, 4390, 11, 'left', GHAF, 24, scale=.95), row(4500, 4640, 11, 'left', THORN, 27, scale=1.), row(4620, 5150, 34, 'right', GHAF, 25, scale=.9, gap=.25), row(4740, 4850, 10.5, 'left', THORN, 28, scale=1.)]
    for a, b, s, *_ in P.BENCHES:
        if b < 4950: T += [row(a + 4, b - 2, 27 if b - a > 80 else 22, s, PALM, 8.5, scale=1.0), row(a + 6, b - 4, 33 if b - a > 80 else 28, s, PALM, 10, scale=1.05)]
    T += [row(11165, 11318, 34, 'left', THORN, 34, scale=1.), row(11180, 11300, 9.4, 'left', ('dattier1',), 58, scale=.85)]
    for m in range(5700, 26000, 440): s = W.uphill(m); flat(m, s, 20) or any(t[0][0] - 70 < m < t[-1][0] + 10 and q == s for _, q, _, t in P.WALLS) or T.append(row(m, m + 60, 12 + m % 7, s, THORN, 40, scale=.8, gap=.2))
    V = S['vegetation']; V['zones'].update(town={'dattier': 1}, broadleaf={'genevrier': 1}, bands=[{'mix': {'tamaris': 1}}], conifer={'tamaris': 1}); V.update(forestDensity=0, vergeDensity=.12); V['zones'] = json.loads(json.dumps(V['zones']).replace('"gres0"', '"seche"').replace('"gres1"', '"alfa"'))      # (the pack's stones are red sandstone: orange balls on grey rock. This road's stones are the scrub's)
    S['farLand']['tone'] = '#8f8a82'; S['treeTileM'] = 640
    S['life'] = {k: v for k, v in S['life'].items() if k not in ('goats', 'moments', 'movers')}; S['noHerds'] = True
    for m, l in ((720, 14), (1610, 13), (2300, 12), (6300, 12), (8070, 13), (10380, 13), (12900, 12), (15480, 12), (18460, 12), (20060, 13), (23850, 12)):
        s = W.uphill(m); [it(f'maiz{R.randrange(3)}', m + R.uniform(-9, 9), s, l + R.uniform(-3, 4), rot=R.randrange(360), scale=1.15) for _ in range(5)]
    S['herdSpots'] = [{'atM': m, 'side': s, 'lat': 15, 'kind': ['dromedary'], 'count': n, 'spreadM': 13, 'walk': .25, 'scale': 1.05} for m, s, n in ((860, 'left', 4), (2420, 'left', 3))]
    S['verge']['debris'] = []; S['scrub'] = {'kinds': {'thorn': 2, 'sage': 2}, 'perHa': 18, 'stones': 1.5, 'stoneColor': '#8d8679', 'tufts': .05, 'tuftTint': [.84, .78, .55]}
